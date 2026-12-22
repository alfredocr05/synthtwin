"""Rows within groups: a generated sweep of layouts and a dose table, each with its rules (lane ROWS-1).

`tests/across_rows_zoo.py` (lane COVER) holds one table of visit lines
(`grouped_lines`) and one of stays pointing to the stay before
(`stay_pointers`). A rule across rows has many layouts in real exports,
so a fix that closes one table could miss its siblings. This module
GENERATES the siblings: `LAYOUTS` names each by what it varies --

* where the groups sit: a second key nested inside the person (a visit's
  lines), or the person itself (a subject's rows);
* the one flagged row a group: its spellings (`Y`/`N`, `1`/`0`,
  `TRUE`/`FALSE`, a word or an empty cell), on the group's first line or
  on any line, a code drawn by the flag (a principal code is not a
  secondary one);
* the line numbers within a group: from 1 or from 0, in row order or not;
* how many rows a group holds and how many groups a person;
* a pointer to another row's key: the person's previous, next or first
  stay, to a row's own key or to a group's, written with letters or as
  plain figures, the pointer before or after its key;

-- and `dose_events` is a dosing table (one dose row a subject, its
amount written only there, then the subject's samples after it).

Every table is a `health_zoo.Table`, built from this module's makers and
a seed, generic names, no value of any real table, so
`health_zoo.run_table` drives it as the zoo drives its catalogue. `RULES`
names each table's rules, each read by a function of the whole file
returning (rows breaking it, rows it reads); every rule holds on every
row of the real table. `statistics` reads the numbers an analysis of the
groups reads (rows a group, groups a person, the principal code's share,
a number's mean on the flagged row), so a fix is held to the relations
as well as the rules. THE TABLES ARE NOT IN THE CATALOGUE: their twins are
read at the floor (20,000 rows) by whoever drives them.
"""

from __future__ import annotations

import dataclasses
import math
import random
from typing import Callable

from health_zoo import Table, _csv_reader, csv_bytes

SEED = 20261202
PRINCIPAL = ("I10", "E11.9", "J18.9", "I50.9", "N17.9", "K35.80", "S72.001A", "A41.9")
SECONDARY = ("E78.5", "N18.3", "F32.9", "K21.9", "E66.9", "D64.9", "E87.1", "M54.5", "G47.33", "E03.9", "Z79.4",
             "I48.91", "J44.9", "Z87.891")


def _write(header: "list[str]", rows: "list[list[str]]") -> bytes:
    return csv_bytes(header, rows)


@dataclasses.dataclass(frozen=True)
class Layout:
    """One layout of rows within groups."""

    name: str
    # "nested": a visit key inside the person; "person": the person's rows are the group.
    groups: str = "nested"
    # The flag's two spellings (flagged, not), or () for no flag column.
    flag: "tuple[str, str]" = ("Y", "N")
    # "first": the flag on the group's first line; "any": on a line drawn among the group's.
    flag_at: str = "first"
    # The share of groups holding a flagged row (1.0: every group holds exactly one; below: at most one).
    flag_share: float = 1.0
    # The line numbers' first value (1 or 0), or -1 for no line column.
    start: int = 1
    # Whether a group's lines stand in their order in the file.
    in_order: bool = True
    # The choices of a group's number of rows, and of a person's number of groups.
    sizes: "tuple[int, ...]" = (1, 2, 2, 3, 3, 4, 5, 6)
    visits: "tuple[int, ...]" = (1, 1, 2, 3)
    # A pointer: "" none, "previous", "next" or "first" (the person's first group); to a "group" key or a "row" key.
    pointer: str = ""
    pointer_to: str = "group"
    # Keys written with a letter in front, or as plain figures.
    lettered: bool = True
    # Whether the pointer column stands before the key it points to.
    pointer_first: bool = False
    # The spread of a person's own level of the severity (0: none), so a row's content carries its person.
    person_spread: float = 0.0


LAYOUTS: "tuple[Layout, ...]" = (
    Layout("lines_y_first"),
    Layout("lines_at_most_one", flag=("Y", "N"), flag_share=0.6),
    Layout("lines_at_most_one_any", flag=("1", "0"), flag_at="any", flag_share=0.35, sizes=(1, 2, 3, 4, 5, 6, 7, 8)),
    Layout("lines_10_any", flag=("1", "0"), flag_at="any"),
    Layout("lines_word_empty", flag=("principal", ""), start=0),
    Layout("lines_shuffled", flag=("TRUE", "FALSE"), in_order=False, sizes=(1, 2, 3, 4, 6, 8, 10, 12)),
    Layout("lines_person_level", flag=("Y", "N"), flag_share=0.5, person_spread=1.5, visits=(1, 2, 3, 4)),
    Layout("subject_rows", groups="person", flag=("Y", "N"), flag_at="first", visits=(1,),
           sizes=(2, 3, 4, 5, 6, 8, 10, 12)),
    Layout("subject_rows_any", groups="person", flag=("1", "0"), flag_at="any", start=-1, visits=(1,),
           sizes=(1, 2, 3, 4, 6, 9)),
    Layout("visit_pointer_previous", pointer="previous", visits=(1, 2, 2, 3, 4, 5)),
    Layout("visit_pointer_next_plain", pointer="next", lettered=False, flag=(), visits=(1, 2, 3, 3, 4)),
    Layout("row_pointer_first", pointer="first", pointer_to="row", flag=("Y", ""), visits=(1, 2, 3, 4),
           pointer_first=True),
)


def _key(prefix: str, number: int, lettered: bool) -> str:
    return f"{prefix}{number}" if lettered else f"{number}"


def layout_rows(layout: Layout) -> "Callable[[int, int], tuple[list[str], list[list[str]]]]":
    """The maker of one layout's table: (header, rows) for a number of rows and a seed."""

    def build(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
        draw = random.Random(seed)
        header = ["person_ref"]
        nested = layout.groups == "nested"
        if nested:
            header += ["visit_ref"]
        if layout.pointer and layout.pointer_to == "row":
            header += ["prior_row_ref", "row_ref"] if layout.pointer_first else ["row_ref", "prior_row_ref"]
        elif layout.pointer:
            at = header.index("visit_ref")
            header = header[:at] + (["prior_visit_ref", "visit_ref"] if layout.pointer_first
                                    else ["visit_ref", "prior_visit_ref"]) + header[at + 1:]
        if layout.start >= 0:
            header += ["line_no"]
        header += ["code", "severity"]
        if layout.flag:
            header += ["primary_flag"]
        rows: "list[list[str]]" = []
        person = visit = row_number = 0
        while len(rows) < n:
            person += 1
            counts = [draw.choice(layout.sizes) for _visit in range(draw.choice(layout.visits))]
            # The last person fills the table exactly, in groups no larger than the layout's largest, so no group
            # is cut short and every rule holds on every row.
            if len(rows) + sum(counts) > n:
                left, counts = n - len(rows), []
                while left > 0:
                    counts.append(left if not nested else min(left, max(layout.sizes)))
                    left -= counts[-1]
            laid: "list[dict[str, str]]" = []
            level = draw.gauss(0.0, layout.person_spread) if layout.person_spread > 0 else 0.0
            for count in counts:
                visit += 1
                flagged = 0 if layout.flag_at == "first" else draw.randrange(count)
                if layout.flag_share < 1.0 and draw.random() >= layout.flag_share:
                    flagged = -1
                chosen = draw.sample(SECONDARY, min(count - (flagged >= 0), len(SECONDARY)))
                lines = []
                for line in range(count):
                    principal = line == flagged
                    code = draw.choice(PRINCIPAL) if principal else chosen[
                        (line - (0 <= flagged < line)) % len(chosen)]
                    severity = level + draw.gauss(6.0 if principal else 3.0, 1.0)
                    lines.append({"visit_ref": _key("V", 3_000_000 + visit, layout.lettered),
                                  "line_no": str(line + max(0, layout.start)), "code": code,
                                  "severity": f"{severity:.1f}",
                                  "primary_flag": (layout.flag[0] if principal else layout.flag[1]) if layout.flag
                                  else ""})
                if not layout.in_order:
                    draw.shuffle(lines)
                for line_cells in lines:
                    row_number += 1
                    line_cells["row_ref"] = _key("R", 8_000_000 + row_number, layout.lettered)
                laid += lines
            # The pointer: to the person's previous, next or first group (a group is a visit, or a row).
            unit = "visit_ref" if layout.pointer_to == "group" else "row_ref"
            runs: "list[str]" = []
            for line_cells in laid:
                if not runs or runs[-1] != line_cells[unit]:
                    runs.append(line_cells[unit])
            for line_cells in laid:
                at = runs.index(line_cells[unit])
                if layout.pointer == "previous":
                    target = at - 1
                elif layout.pointer == "next":
                    target = at + 1 if at + 1 < len(runs) else -1
                else:
                    target = 0 if at > 0 else -1
                line_cells["prior_visit_ref" if unit == "visit_ref" else "prior_row_ref"] = (
                    runs[target] if target >= 0 else "")
                line_cells["person_ref"] = _key("P", 500_000 + person, layout.lettered)
                rows.append([line_cells[column] for column in header])
        return header, rows

    return build


def dose_events(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """A dosing table: each subject's one dose row at time 0 (its amount written only there), then its samples."""
    draw = random.Random(seed)
    header = ["ID", "TIME", "AMT", "DV", "EVID", "MDV", "BLQ"]
    rows: "list[list[str]]" = []
    subject = 0
    while len(rows) < n:
        subject += 1
        clearance, volume = math.exp(draw.gauss(math.log(5), 0.3)), math.exp(draw.gauss(math.log(40), 0.2))
        dose = draw.choice((100, 200, 400))
        rows.append([str(subject), "0", str(dose), ".", "1", "1", "0"])
        for time in (0.5, 1, 2, 4, 6, 8, 12, 24, 36, 48):
            level = dose / volume * math.exp(-clearance / volume * time) * math.exp(draw.gauss(0, 0.15))
            low = level < 0.5
            rows.append([str(subject), f"{time:g}", ".", "." if low else f"{level:.3f}", "0", "1" if low else "0",
                         "1" if low else "0"])
    return header, rows[:n]


def _table(name: str, build: "Callable[[int, int], tuple[list[str], list[list[str]]]]", knows: "dict[str, str]",
           person: str) -> Table:
    header, _rows = build(40, 1)
    return Table(name, ".csv", build, _write, {name: tuple(header)}, knows, _csv_reader(), (), person=person)


def _knows(layout: Layout) -> "dict[str, str]":
    header, _rows = layout_rows(layout)(40, 1)
    return {column: "identifier" for column in header if column.endswith("_ref")} | {"code": "code"}


# -- CARRIED SIBLINGS (lane ROWS-1's stopping rule): layouts of the same family the zone does not close, kept to be
# measured with a number -- a visit's date and department (one a visit), an order nested in a visit nested in the
# person, a newborn's row naming the mother's row (another person's), and visit lines with no person column.


def visit_attributes(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Visit lines whose visit date and department are the visit's: one of each a visit."""
    draw = random.Random(seed)
    header = ["person_ref", "visit_ref", "visit_date", "department", "line_no", "code"]
    rows: "list[list[str]]" = []
    person = visit = 0
    while len(rows) < n:
        person += 1
        day = 18000 + draw.randrange(1500)
        for _visit in range(draw.choice((1, 1, 2, 3))):
            visit += 1
            day += draw.randrange(1, 90)
            date = f"20{(day // 365) % 100:02d}-{1 + (day // 31) % 12:02d}-{1 + day % 28:02d}"
            department = draw.choice(("MED", "SURG", "CARD", "ORTH", "ONC"))
            count = min(draw.choice((1, 2, 3, 4, 5)), n - len(rows))
            for line, code in enumerate(draw.sample(SECONDARY, count), start=1):
                rows.append([f"P{500000 + person}", f"V{3000000 + visit}", date, department, str(line), code])
            if len(rows) >= n:
                break
    return header, rows[:n]


def nested_orders(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Result lines of an order, the order nested in a visit, the visit in the person."""
    draw = random.Random(seed)
    header = ["person_ref", "visit_ref", "order_ref", "line_no", "component"]
    rows: "list[list[str]]" = []
    person = visit = order = 0
    components = ("NA", "K", "CL", "CO2", "BUN", "CREAT", "GLU", "CA")
    while len(rows) < n:
        person += 1
        for _visit in range(draw.choice((1, 2))):
            visit += 1
            for _order in range(draw.choice((1, 1, 2, 3))):
                order += 1
                count = min(draw.choice((1, 3, 4, 8)), n - len(rows))
                for line, component in enumerate(draw.sample(components, count), start=1):
                    rows.append([f"P{500000 + person}", f"V{3000000 + visit}", f"O{7000000 + order}", str(line),
                                 component])
    return header, rows[:n]


def mother_and_baby(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Delivery stays: a newborn's row names its mother's stay (another person's row in the table)."""
    draw = random.Random(seed)
    header = ["person_ref", "stay_ref", "mother_stay_ref", "kind", "weight_g"]
    rows: "list[list[str]]" = []
    person = stay = 0
    while len(rows) < n:
        person += 1
        stay += 1
        mother = f"S{7000000 + stay}"
        rows.append([f"Q{400000 + person}", mother, "", "mother", ""])
        for _baby in range(1 if draw.random() < 0.97 else 2):
            if len(rows) >= n:
                break
            person += 1
            stay += 1
            rows.append([f"Q{400000 + person}", f"S{7000000 + stay}", mother, "newborn",
                         str(int(draw.gauss(3300, 450)))])
    return header, rows[:n]


def lines_without_person(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
    """Visit lines with no person column: the visit is the only key."""
    draw = random.Random(seed)
    header = ["visit_ref", "line_no", "code", "primary_flag"]
    rows: "list[list[str]]" = []
    visit = 0
    while len(rows) < n:
        visit += 1
        count = min(draw.choice((1, 2, 3, 4, 5, 6)), n - len(rows))
        for line, code in enumerate(draw.sample(SECONDARY, count), start=1):
            rows.append([f"V{3000000 + visit}", str(line), code, "Y" if line == 1 else "N"])
    return header, rows[:n]


def one_value_a_visit(column: str) -> "Callable[[object], tuple[int, int]]":
    def reader(frame: object) -> "tuple[int, int]":
        held: "dict[str, set[str]]" = {}
        for visit, cell in zip(frame["visit_ref"], frame[column]):  # type: ignore[index]
            held.setdefault(visit, set()).add(cell)
        return sum(len(cells) != 1 for cells in held.values()), len(held)

    return reader


def order_in_one_visit(frame: object) -> "tuple[int, int]":
    held: "dict[str, set[str]]" = {}
    for order, visit in zip(frame["order_ref"], frame["visit_ref"]):  # type: ignore[index]
        held.setdefault(order, set()).add(visit)
    return sum(len(cells) != 1 for cells in held.values()), len(held)


def order_lines_numbered(frame: object) -> "tuple[int, int]":
    lines = list(frame["line_no"])  # type: ignore[index]
    groups = _groups(frame, "order_ref")
    broken = 0
    for rows in groups.values():
        numbers = sorted(int(lines[place]) if lines[place].isdigit() else -9 for place in rows)
        broken += numbers != list(range(1, len(rows) + 1))
    return broken, len(groups)


def mother_found(frame: object) -> "tuple[int, int]":
    stays = dict(zip(frame["stay_ref"], frame["kind"]))  # type: ignore[index]
    cells = [cell for cell in frame["mother_stay_ref"] if cell.strip()]  # type: ignore[index]
    return sum(stays.get(cell) != "mother" for cell in cells), len(cells)


def visit_lines_numbered(frame: object) -> "tuple[int, int]":
    return lines_numbered(frame, 1)


SIBLINGS: "dict[str, tuple[Callable[[int, int], tuple[list[str], list[list[str]]]], str, tuple[tuple[str, Callable[[object], tuple[int, int]]], ...]]]" = {
    "visit_attributes": (visit_attributes, "person_ref", (("one date a visit", one_value_a_visit("visit_date")),
                                                          ("one department a visit", one_value_a_visit("department")),
                                                          ("lines numbered from the start", visit_lines_numbered))),
    "nested_orders": (nested_orders, "person_ref", (("each order in one visit", order_in_one_visit),
                                                    ("order lines numbered from 1", order_lines_numbered))),
    "mother_and_baby": (mother_and_baby, "person_ref", (("the mother's stay found", mother_found),)),
    "lines_without_person": (lines_without_person, "", (("lines numbered from the start", visit_lines_numbered),
                                                        ("one flagged row a group", lambda frame: one_flag_a_group(
                                                            frame, "Y")))),
}


TABLES: "tuple[Table, ...]" = tuple(
    [_table(layout.name, layout_rows(layout), _knows(layout), "person_ref") for layout in LAYOUTS]
    + [_table("dose_events", dose_events, {"ID": "identifier"}, "ID")]
    + [_table(name, build, {column: "identifier" for column in build(40, 1)[0] if column.endswith("_ref")}
              | {"code": "code", "component": "code"}, person) for name, (build, person, _rules) in SIBLINGS.items()]
)


def table_named(name: str) -> Table:
    for table in TABLES:
        if table.name == name:
            return table
    raise KeyError(name)


def layout_named(name: str) -> Layout:
    for layout in LAYOUTS:
        if layout.name == name:
            return layout
    raise KeyError(name)


# -- the rules: each reads the whole file as text and returns (rows breaking it, rows it reads) ----------------------


def _groups(frame: object, key: str) -> "dict[str, list[int]]":
    groups: "dict[str, list[int]]" = {}
    for place, value in enumerate(frame[key]):  # type: ignore[index]
        groups.setdefault(value, []).append(place)
    return groups


def _group_key(frame: object) -> str:
    return "visit_ref" if "visit_ref" in frame.columns else "person_ref"  # type: ignore[attr-defined]


def one_flag_a_group(frame: object, flagged: str) -> "tuple[int, int]":
    flags = list(frame["primary_flag"])  # type: ignore[index]
    groups = _groups(frame, _group_key(frame))
    return sum(sum(flags[place] == flagged for place in rows) != 1 for rows in groups.values()), len(groups)


def at_most_one_flag_a_group(frame: object, flagged: str) -> "tuple[int, int]":
    flags = list(frame["primary_flag"])  # type: ignore[index]
    groups = _groups(frame, _group_key(frame))
    return sum(sum(flags[place] == flagged for place in rows) > 1 for rows in groups.values()), len(groups)


def lines_numbered(frame: object, start: int) -> "tuple[int, int]":
    lines = list(frame["line_no"])  # type: ignore[index]
    groups = _groups(frame, _group_key(frame))
    broken = 0
    for rows in groups.values():
        numbers = sorted(int(lines[place]) if lines[place].isdigit() else -9 for place in rows)
        broken += numbers != list(range(start, start + len(rows)))
    return broken, len(groups)


def no_code_twice_a_group(frame: object) -> "tuple[int, int]":
    codes = list(frame["code"])  # type: ignore[index]
    groups = _groups(frame, _group_key(frame))
    return sum(len({codes[place] for place in rows}) != len(rows) for rows in groups.values()), len(groups)


def nested_in_the_person(frame: object) -> "tuple[int, int]":
    owners: "dict[str, set[str]]" = {}
    for visit, person in zip(frame["visit_ref"], frame["person_ref"]):  # type: ignore[index]
        owners.setdefault(visit, set()).add(person)
    return sum(len(held) != 1 for held in owners.values()), len(owners)


def _pointer_columns(frame: object) -> "tuple[str, str]":
    if "prior_row_ref" in frame.columns:  # type: ignore[attr-defined]
        return "prior_row_ref", "row_ref"
    return "prior_visit_ref", "visit_ref"


def pointer_found(frame: object) -> "tuple[int, int]":
    pointer, key = _pointer_columns(frame)
    keys = set(frame[key])  # type: ignore[index]
    cells = [cell for cell in frame[pointer] if cell.strip()]  # type: ignore[index]
    return sum(cell not in keys for cell in cells), len(cells)


def pointer_same_person(frame: object) -> "tuple[int, int]":
    pointer, key = _pointer_columns(frame)
    owner = dict(zip(frame[key], frame["person_ref"]))  # type: ignore[index]
    pairs = [(cell, person) for cell, person in zip(frame[pointer], frame["person_ref"]) if cell.strip()]  # type: ignore[index]
    return sum(owner.get(cell) != person for cell, person in pairs), len(pairs)


def pointer_as_written(frame: object, how: str) -> "tuple[int, int]":
    """Every row's pointer is its person's previous, next or first group's key (empty where there is none)."""
    pointer, key = _pointer_columns(frame)
    persons = list(frame["person_ref"])  # type: ignore[index]
    keys = list(frame[key])  # type: ignore[index]
    cells = list(frame[pointer])  # type: ignore[index]
    order: "dict[str, list[str]]" = {}
    for person, value in zip(persons, keys):
        runs = order.setdefault(person, [])
        if not runs or runs[-1] != value:
            runs.append(value)
    broken = 0
    for person, value, cell in zip(persons, keys, cells):
        runs = order[person]
        at = runs.index(value)
        if how == "previous":
            wanted = runs[at - 1] if at > 0 else ""
        elif how == "next":
            wanted = runs[at + 1] if at + 1 < len(runs) else ""
        else:
            wanted = runs[0] if at > 0 else ""
        broken += cell != wanted
    return broken, len(cells)


def one_dose_row_a_subject(frame: object) -> "tuple[int, int]":
    groups = _groups(frame, "ID")
    evid = list(frame["EVID"])  # type: ignore[index]
    return sum(sum(evid[place].strip() == "1" for place in rows) != 1 for rows in groups.values()), len(groups)


def dose_rule(frame: object) -> "tuple[int, int]":
    broken = 0
    for amount, value, evid in zip(frame["AMT"], frame["DV"], frame["EVID"]):  # type: ignore[index]
        dose = evid.strip() == "1"
        broken += (dose and (amount.strip() == "." or value.strip() != ".")) or (not dose and amount.strip() != ".")
    return broken, len(frame)  # type: ignore[arg-type]


def dose_first(frame: object) -> "tuple[int, int]":
    """The dose row is the subject's first row in the file."""
    seen: "set[str]" = set()
    broken = read = 0
    for subject, evid in zip(frame["ID"], frame["EVID"]):  # type: ignore[index]
        if subject not in seen:
            seen.add(subject)
            read += 1
            broken += evid.strip() != "1"
    return broken, read


def _rules_of(layout: Layout) -> "tuple[tuple[str, Callable[[object], tuple[int, int]]], ...]":
    out: "list[tuple[str, Callable[[object], tuple[int, int]]]]" = []
    if layout.flag and layout.flag_share >= 1.0:
        flagged = layout.flag[0]
        out.append(("one flagged row a group", lambda frame: one_flag_a_group(frame, flagged)))
    elif layout.flag:
        flagged = layout.flag[0]
        out.append(("at most one flagged row a group", lambda frame: at_most_one_flag_a_group(frame, flagged)))
    if layout.start >= 0:
        start = layout.start
        out.append(("lines numbered from the start", lambda frame: lines_numbered(frame, start)))
    out.append(("no code twice in a group", no_code_twice_a_group))
    if layout.groups == "nested":
        out.append(("each group one person's", nested_in_the_person))
    if layout.pointer:
        how = layout.pointer
        out += [("pointer found in the table", pointer_found), ("pointer to the same person", pointer_same_person),
                (f"pointer to the {how} group", lambda frame: pointer_as_written(frame, how))]
    return tuple(out)


RULES: "dict[str, tuple[tuple[str, Callable[[object], tuple[int, int]]], ...]]" = {
    layout.name: _rules_of(layout) for layout in LAYOUTS
}
for _name, (_build, _person, _rules) in SIBLINGS.items():
    RULES[_name] = _rules
RULES["dose_events"] = (("one dose row a subject", one_dose_row_a_subject), ("amount only on the dose row", dose_rule),
                        ("the dose row first", dose_first))


def _between_share(persons: "dict[str, list[int]]", frame: object) -> float:
    """The share of the severity's variance between persons (one-way analysis of variance, persons of two rows or
    more): how much of a row's value its person carries."""
    values = [float(cell) if cell.strip() else float("nan") for cell in frame["severity"]]  # type: ignore[index]
    groups = [[values[place] for place in rows if values[place] == values[place]] for rows in persons.values()]
    groups = [group for group in groups if len(group) >= 2]
    every = [value for group in groups for value in group]
    if not groups or len(every) <= len(groups):
        return float("nan")
    mean = sum(every) / len(every)
    within = sum((value - sum(group) / len(group)) ** 2 for group in groups for value in group) / (len(every) - len(groups))
    between = sum(len(group) * (sum(group) / len(group) - mean) ** 2 for group in groups) / (len(groups) - 1)
    size = (len(every) - sum(len(group) ** 2 for group in groups) / len(every)) / (len(groups) - 1)
    spread = max(0.0, (between - within) / size)
    return spread / (spread + within)


def statistics(name: str, frame: object) -> "dict[str, float]":
    """What an analysis of the groups reads: rows a group, groups a person, and the flag's link to the row's cells."""
    out: "dict[str, float]" = {}
    if name in SIBLINGS:
        return out
    if name == "dose_events":
        groups = _groups(frame, "ID")
        out["rows a subject"] = len(frame) / len(groups)  # type: ignore[arg-type]
        numbers = [float(cell) for cell in frame["DV"] if cell.strip() not in ("", ".")]  # type: ignore[index]
        out["mean level"] = sum(numbers) / len(numbers) if numbers else float("nan")
        return out
    layout = layout_named(name)
    key = _group_key(frame)
    groups = _groups(frame, key)
    sizes = [len(rows) for rows in groups.values()]
    out["rows a group"] = sum(sizes) / len(sizes)
    out["groups of one row"] = sum(size == 1 for size in sizes) / len(sizes)
    persons = _groups(frame, "person_ref")
    if key != "person_ref":
        visits = {person: len({frame[key].iat[place] for place in rows}) for person, rows in persons.items()}  # type: ignore[index]
        out["groups a person"] = sum(visits.values()) / len(visits)
    out["severity's share of variance between persons"] = _between_share(persons, frame)
    if layout.flag:
        flagged = [place for place, cell in enumerate(frame["primary_flag"]) if cell == layout.flag[0]]  # type: ignore[index]
        codes = list(frame["code"])  # type: ignore[index]
        severity = [float(cell) if cell.strip() else float("nan") for cell in frame["severity"]]  # type: ignore[index]
        flags_of = list(frame["primary_flag"])  # type: ignore[index]
        out["groups holding a flagged row"] = sum(
            any(flags_of[place] == layout.flag[0] for place in rows) for rows in groups.values()) / len(groups)
        if flagged:
            out["principal code on the flagged row"] = sum(codes[place] in PRINCIPAL for place in flagged) / len(flagged)
            values = [severity[place] for place in flagged if severity[place] == severity[place]]
            out["severity on the flagged row"] = sum(values) / len(values) if values else float("nan")
    return out
