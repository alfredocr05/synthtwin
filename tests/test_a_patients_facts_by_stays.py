"""Gate file of lane SAME (plan decisions P4-D660 to P4-D664): what is one patient's is one thing on all its stays, and
goes with how many stays the patient has only as it does in the real table.

Release 0.1.0 laid the twin's patients over whole stays, the patients of most stays first, each from the LARGEST group
of stays sharing the patient's facts, its first stays in the order of its numbers. So the rarer value of a fact, and the
high end of a number, were left to the patients of one stay (who died, among patients of 1, 2 and 3 stays: real .157,
.160, .152; twin .500, .013, .000), a number one a patient broke the groups into single stays, so a patient's gender and
age changed from stay to stay, and an age held with a last category (`> 89`) was drawn stay by stay. Here, on invented
tables of known truth:

* THE FACTS BY THE NUMBER OF STAYS. A fact that has nothing to do with the number of stays has nothing to do with it on
  the twin; one that has (frailty here, and the nights of a stay) keeps it.
* ONE VALUE A PATIENT on every fact that has one; a weight that varies between a patient's stays varies as much, and a
  unit that is often, not always, the same is the same as often.
* THE DEALING ITSELF on tables of other shapes: fifty stays a patient, rows without a stay number, a fact blank in some
  stays, very many facts, a patient number missing.
* A table with no fact of the patient is written as release 0.1.0 wrote it, byte for byte.
* WHAT FOLLOWS A PATIENT'S NUMBERS (the outside review of version 0.1.1, plan decision P4-D667): a result of the row and
  a score of the stay go with them as in the real table, however many numbers the patient has.

Every table is drawn by the standard library's `random` from a seed, at run time; nothing is committed. """

from __future__ import annotations

import collections
import hashlib
import json
import math
import random
import sys
import typing

import pytest

import test_stays_and_keys as stays

from synthtwin import generation, inside, inside_relations as R, twinstore

# -- a table of stays through the commands -----------------------------------------------------------------------------


def _ward(patients: int, seed: int) -> "dict[str, list[str]]":
    """Readings of stays of patients. Of the patient: gender, who died, where the patient comes from (five values, two
    of them rare), age (90 and over written `> 89`; one more at a later stay of one patient in five), frailty. Frail
    patients have more stays; nothing else of the patient goes with the number of stays. Of the stay: the unit (the
    patient's usual one three times in four), a weight about the patient's own (at two later stays in five the one of
    the stay before), the nights (more where the patient has more stays). Then four numbers more of the patient, that
    have nothing to do with one another, after a score of the stay that follows the last of them; and a result of the
    row that follows the last two."""
    r = random.Random(f"same-ward-{seed}")
    more = random.Random(f"same-ward-more-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("order", "pid", "stay", "gender", "died", "origin", "frail",
                                                         "age", "weight", "unit", "nights", "item", "value", "acuity",
                                                         "stature", "iron", "kidney", "sugar", "result")}
    order, stay = 3000000, 800000
    for k in range(patients):
        count = r.choices((1, 2, 3, 4), (0.6, 0.22, 0.1, 0.08))[0]
        gender = "F" if r.random() < 0.55 else "M"
        died = "Yes" if r.random() < 0.16 else "No"
        origin = r.choices(("valley", "coast", "hills", "plain", "island"), (0.64, 0.13, 0.11, 0.07, 0.05))[0]
        frail = "Yes" if r.random() < {1: 0.12, 2: 0.3}.get(count, 0.55) else "No"
        age = max(19, min(97, int(r.gauss(63.0, 17.0))))
        older = r.random() < 0.2
        mass = r.gauss(70.0 if gender == "F" else 84.0, 13.0)
        usual = r.choice(("north", "south", "east", "west"))
        stature, iron = f"{more.gauss(170.0, 9.0):.1f}", f"{more.gauss(13.6, 1.5):.1f}"
        kidney, sugar = more.gauss(0.0, 1.0), more.gauss(0.0, 1.0)
        weight = 0.0
        for visit in range(count):
            stay += 1
            years = age + (1 if older and visit > 0 else 0)
            if visit == 0 or r.random() < 0.6:
                weight = max(35.0, mass + r.gauss(0.0, 2.5))
            unit = usual if r.random() < 0.75 else r.choice(("north", "south", "east", "west"))
            nights = max(1, round(math.exp(r.gauss(0.6 + 0.35 * count, 0.7))))
            acuity = round(50.0 + 7.0 * sugar + more.gauss(0.0, 7.0))
            for _reading in range(r.randint(6, 13)):
                order += 1
                item = r.choice(("pulse", "breaths", "warmth", "oxygen"))
                out["order"] += [f"{order}"]
                out["pid"] += [f"P{100000 + k}"]
                out["stay"] += [f"{stay}"]
                out["gender"] += [gender]
                out["died"] += [died]
                out["origin"] += [origin]
                out["frail"] += [frail]
                out["age"] += [f"{years}" if years < 90 else "> 89"]
                out["weight"] += [f"{weight:.1f}"]
                out["unit"] += [unit]
                out["nights"] += [f"{nights}"]
                out["item"] += [item]
                out["value"] += [f"{r.gauss(80.0 if item == 'pulse' else 40.0, 9.0):.1f}"]
                out["acuity"] += [f"{acuity}"]
                out["stature"] += [stature]
                out["iron"] += [iron]
                out["kidney"] += [f"{82.0 + 19.0 * kidney:.1f}"]
                out["sugar"] += [f"{6.4 + 1.1 * sugar:.2f}"]
                out["result"] += [f"{20.0 - 2.2 * kidney + 1.8 * sugar + more.gauss(0.0, 1.0):.2f}"]
    return out


Cells = typing.Dict[str, typing.List[str]]


@pytest.fixture(scope="module")
def ward(tmp_path_factory: pytest.TempPathFactory) -> "tuple[Cells, Cells]":
    """The invented table and its twin by `synthtwin twin`, the stay answered `record` and the patient named."""
    real = _ward(1500, 11)
    assert len(real["order"]) >= 20000
    with pytest.MonkeyPatch.context() as patch:
        # ...the age's own question answered as a careful person answers it: ages in years, 90 and over one category.
        patch.setitem(stays._CAREFUL, "age", ("years",))
        folder = tmp_path_factory.mktemp("ward")
        twin = stays._twin_of_stays(folder, patch, real)
        records = sorted(stays._places(folder).private.glob(f"*{inside.SUFFIX}"))
        relations = inside.load_record(records[0])["zones"]["relations"]
    assert relations["person"] == "stay" and relations[R.OUTER_KEY]["column"] == "pid"
    return real, twin


def _stays_of(cells: Cells) -> "dict[str, list[int]]":
    """Each patient's stays, by the first row of each."""
    seen: "set[str]" = set()
    out: "dict[str, list[int]]" = {}
    for row, stay in enumerate(cells["stay"]):
        if stay and stay not in seen:
            seen.add(stay)
            if cells["pid"][row]:
                out.setdefault(cells["pid"][row], []).append(row)
    return out


def _by_stays(cells: Cells, value: "typing.Callable[[int], float | None]") -> "list[tuple[float, float]]":
    """Among the patients of 1, of 2 and of 3 stays or more: the mean of each patient's mean, and its variance."""
    out: "list[tuple[float, float]]" = []
    held = _stays_of(cells)
    for size in (1, 2, 3):
        means: "list[float]" = []
        for rows in held.values():
            if min(3, len(rows)) == size:
                found = [each for each in (value(row) for row in rows) if each is not None]
                if found:
                    means += [sum(found) / len(found)]
        mean = sum(means) / len(means)
        out += [(mean, sum((each - mean) ** 2 for each in means) / (len(means) - 1) / len(means))]
    return out


def _far(real: Cells, twin: Cells,
         of: "typing.Callable[[Cells], typing.Callable[[int], float | None]]") -> "list[float]":
    """How far the twin's three means lie from the real table's, in the standard errors of both."""
    pairs = zip(_by_stays(real, of(real)), _by_stays(twin, of(twin)))
    return [(b[0] - a[0]) / math.sqrt(a[1] + b[1] + 1e-12) for a, b in pairs]


def _level(name: str, level: str) -> "typing.Callable[[Cells], typing.Callable[[int], float | None]]":
    return lambda cells: lambda row: (float(cells[name][row] == level) if cells[name][row] else None)


def _number(name: str) -> "typing.Callable[[Cells], typing.Callable[[int], float | None]]":
    def of(cells: Cells) -> "typing.Callable[[int], float | None]":
        return lambda row: (None if not cells[name][row] else 90.0 if cells[name][row][0] == ">"
                            else float(cells[name][row]))
    return of


def _one_value(cells: Cells, name: str) -> float:
    """The share of the patients of several stays whose stays all hold one value (blank stays set aside)."""
    kept = [{cells[name][row] for row in rows if cells[name][row]} for rows in _stays_of(cells).values()
            if len(rows) > 1]
    kept = [found for found in kept if found]
    return sum(1 for found in kept if len(found) == 1) / len(kept)


def _apart(cells: Cells, name: str) -> "list[float]":
    """How far apart a number is over the stays of each patient of several, smallest first."""
    out: "list[float]" = []
    of = _number(name)(cells)
    for rows in _stays_of(cells).values():
        found = [each for each in (of(row) for row in rows) if each is not None]
        if len(found) > 1:
            out += [max(found) - min(found)]
    return sorted(out)


@pytest.mark.parametrize("name, level", [("died", "Yes"), ("origin", "coast"), ("origin", "hills"), ("origin", "plain"),
                                         ("origin", "island"), ("gender", "F")])
def test_a_fact_has_nothing_to_do_with_the_number_of_stays_where_it_has_not(ward: "tuple[Cells, Cells]", name: str,
                                                                            level: str) -> None:
    """The share of each value of a patient's fact among the patients of 1, 2 and 3 stays or more, within chance of the
    real table's.

    MUTANT: each patient's stays taken from the largest group left (release 0.1.0) -- the rarer value goes to patients
    of one stay."""
    far = _far(*ward, _level(name, level))
    assert max(abs(each) for each in far) < 3.0, (name, level, far)


@pytest.mark.parametrize("name", ["age", "weight"])
def test_a_number_of_the_patient_does_not_order_the_patients_by_their_stays(ward: "tuple[Cells, Cells]",
                                                                            name: str) -> None:
    """The mean age and weight among the patients of 1, 2 and 3 stays or more, within chance of the real table's.

    MUTANT: a group's stays taken from its first on (release 0.1.0) -- the low end goes to the patients of most
    stays."""
    assert max(abs(each) for each in _far(*ward, _number(name))) < 3.0, (name, _far(*ward, _number(name)))


def test_what_does_go_with_the_number_of_stays_still_does(ward: "tuple[Cells, Cells]") -> None:
    """Frailty, and the nights of a stay, rise with the number of stays in the real table and as much on the twin.

    MUTANT: no value kept by the number of stays (`inside_relations.stay_fact` without its shares) -- both come out
    level."""
    real, twin = ward
    frail = [mean for mean, _variance in _by_stays(real, _level("frail", "Yes")(real))]
    nights = [mean for mean, _variance in _by_stays(real, _number("nights")(real))]
    assert frail[2] > 3.0 * frail[0] and nights[2] > 2.0 * nights[0], (frail, nights)
    for of in (_level("frail", "Yes"), _number("nights")):
        assert max(abs(each) for each in _far(real, twin, of)) < 3.0, _by_stays(twin, of(twin))


def test_a_patient_s_fact_is_one_value_on_all_its_stays(ward: "tuple[Cells, Cells]") -> None:
    """Gender, who died, origin and frailty: one value on all the stays of every patient, as in the real table.

    MUTANT: the group's value not written on a stay taken from another group (`inside_relations._once_a_patient`)."""
    for name in ("gender", "died", "origin", "frail"):
        assert _one_value(ward[0], name) == 1.0
        assert _one_value(ward[1], name) == 1.0, (name, _one_value(ward[1], name))


def test_what_varies_between_a_patient_s_stays_varies_as_much(ward: "tuple[Cells, Cells]") -> None:
    """An age held with a last category, one more at some later stays; a weight about the patient's own, at some stays
    the one of the stay before; a unit that is often, not always, the patient's usual one: as far apart, and as often
    the same, as in the real table.

    MUTANTS: a label of numbers not read as numbers when the record is written (`inside_relations.reads_as_numbers`
    False) -- ages twenty years apart; the stays of a patient not brought as near as the real ones
    (`inside_relations._brought_near` giving its cells back) -- weights apart; every label that varies read as the
    patient's -- the unit always the same."""
    real, twin = ward
    for name, most in (("age", 1.0), ("weight", 0.0)):
        a, b = _apart(real, name), _apart(twin, name)
        for share in (0.5, 0.9):
            x, y = a[int(share * len(a))], b[int(share * len(b))]
            assert abs(y - x) <= max(most, 0.35 * x), (name, share, x, y)
    for name, off in (("age", 0.12), ("unit", 0.1), ("weight", 0.08)):
        assert abs(_one_value(twin, name) - _one_value(real, name)) < off, (name, _one_value(real, name),
                                                                            _one_value(twin, name))
    assert 0.3 < _one_value(real, "unit") < 0.8


def _tie(cells: Cells, one: str, other: str, rows: "typing.Iterable[int]") -> float:
    """The correlation of two numbers over some rows."""
    pairs = [(float(cells[one][row]), float(cells[other][row])) for row in rows]
    x, y = (sum(pair[at] for pair in pairs) / len(pairs) for at in (0, 1))
    return (sum((a - x) * (b - y) for a, b in pairs)
            / math.sqrt(sum((a - x) ** 2 for a, _b in pairs) * sum((b - y) ** 2 for _a, b in pairs)))


def test_what_follows_a_patient_s_numbers_follows_them_however_many_they_are(ward: "tuple[Cells, Cells]") -> None:
    """Six numbers of the patient: each one value on all its stays; a result of the row goes with the last two, and a
    score of the stay, which stands before them in the table, with the last, as in the real table.

    MUTANT: the row's columns left as drawn on the values the patient's numbers had before they were written once a
    patient (`generation.generate_inside`) -- the result's tie to the kidney value -0.48 for -0.73."""
    for name in ("stature", "iron", "kidney", "sugar"):
        assert _one_value(ward[1], name) == 1.0, (name, _one_value(ward[1], name))
    found = [[round(_tie(cells, "result", "kidney", range(len(cells["pid"]))), 3),
              round(_tie(cells, "result", "sugar", range(len(cells["pid"]))), 3),
              round(_tie(cells, "acuity", "sugar", [rows[0] for rows in _stays_of(cells).values()]), 3)]
             for cells in ward]
    assert max(abs(a - b) for a, b in zip(*found)) < 0.06, found
    assert min(abs(each) for each in found[0]) > 0.5, found[0]


def test_the_patients_hold_as_many_stays_as_the_real_ones(ward: "tuple[Cells, Cells]") -> None:
    """As many patients of 1, 2, 3 and 4 stays as the real table, and each stay under one patient (as release 0.1.0
    held)."""
    counts = []
    for cells in ward:
        sizes = [len(rows) for rows in _stays_of(cells).values()]
        counts += [[sizes.count(size) for size in (1, 2, 3, 4)]]
        under: "dict[str, str]" = {}
        assert all(under.setdefault(stay, patient) == patient for stay, patient in zip(cells["stay"], cells["pid"]))
    assert counts[0] == counts[1], counts


# -- the dealing itself, on tables of other shapes --------------------------------------------------------------------

Stay = typing.Tuple[str, str, typing.Dict[str, str], int]
FIVE = ("clot", "stature", "iron", "kidney", "sugar")
NUMBERS = ("weight", "nights", "score", "burden", "bill", *FIVE)


def _shape(case: str, patients: int, seed: int = 1) -> "list[Stay]":
    """The stays of some patients: of each its patient, its number, its cells and its rows. Of the patient: gender, who
    died, origin, frailty (rises with the number of stays), age (`> 89` past 89), a weight about its own; of the stay:
    unit and nights; a score half the patient's, half the stay's. `one`: one stay a patient; `fifty`: half the patients
    have 50; `nostay`: rows without a stay number, beside a patient's stays or alone; `blank`: origin, age and weight
    blank on some stays; `many`: forty more labels of the patient; `nameless`: seven stays that name no patient;
    `turns`: the age one more at the later stays of two patients in five, and half the weights the one of the stay
    before; `paired`: a burden that goes with the score; `billed`: a bill, partly the patient's, with a long end;
    `long`: 400 stays a patient; `numbers`: five numbers of the patient, tied to one another."""
    r = random.Random(f"same-shape-{case}-{seed}")
    out: "list[Stay]" = []
    for k in range(patients):
        count = 1 if case == "one" else r.choices((1, 2, 3, 4, 7), (0.6, 0.2, 0.1, 0.06, 0.04))[0]
        if case == "fifty":
            count = 50 if r.random() < 0.5 else r.choice((1, 2, 5, 20, 45, 60))
        if case == "long":
            count = 400
        bare = r.choice((1, 2, 5, 30)) if case == "nostay" and r.random() < 0.3 else 0
        if case == "nostay" and r.random() < 0.15:
            count, bare = 0, max(3, bare)
        gender, died = "F" if r.random() < 0.55 else "M", "Yes" if r.random() < 0.15 else "No"
        origin = r.choices(("valley", "coast", "hills", "plain", "island"), (0.7, 0.13, 0.09, 0.05, 0.03))[0]
        frail = "Yes" if r.random() < {0: 0.1, 1: 0.1, 2: 0.3}.get(count, 0.6) else "No"
        age, mass = max(18, int(r.gauss(63.0, 16.0))), r.gauss(70.0 if gender == "F" else 84.0, 13.0)
        ill = r.gauss(40.0, 8.0)
        more = {f"fact{at}": r.choice("abcd"[:2 + at % 3]) for at in range(40)} if case == "many" else {}
        older = case == "turns" and r.random() < 0.4
        dear = r.gauss(5.0, 1.1) if case == "billed" else 0.0
        burden = r.gauss(0.0, 1.0) if case == "numbers" else 0.0
        five = {name: f"{100.0 + 10.0 * (load * burden + math.sqrt(1.0 - load * load) * r.gauss(0.0, 1.0)):.1f}"
                for name, load in zip(FIVE, (0.8, -0.3, -0.6, 0.7, 0.5))} if case == "numbers" else {}
        for visit in range(count + bare):
            cells = {"gender": gender, "died": died, "origin": origin, "frail": frail,
                     "age": f"{age}" if age < 90 else "> 89", "weight": f"{mass + r.gauss(0.0, 2.5):.1f}",
                     "unit": r.choice(("north", "south", "east")),
                     "nights": f"{math.exp(r.gauss(0.5 + 0.25 * min(count, 6), 0.8)):.1f}",
                     "score": f"{ill + r.gauss(0.0, 8.0):.0f}", **more}
            if older and visit > 0:
                cells["age"] = f"{age + 1}" if age < 89 else "> 89"
            if case == "turns" and visit > 0 and r.random() < 0.5:
                cells["weight"] = out[len(out) - 1][2]["weight"]
            if case == "paired":
                cells["burden"] = f"{2.0 * float(cells['score']) + r.gauss(0.0, 8.0):.0f}"
            if case == "billed":
                cells["bill"] = f"{math.exp(dear + r.gauss(0.0, 0.8)):.0f}"
            cells.update(five)
            for name, share in (("origin", 0.3), ("age", 0.3), ("weight", 0.4)) if case == "blank" else ():
                cells[name] = "" if r.random() < share else cells[name]
            named = visit < count
            nameless = case == "nameless" and k < 7
            out += [("" if nameless else f"P{k}", f"S{len(out)}" if named else "", cells,
                     1 if nameless or not named else r.randint(1, 8))]
            if nameless:
                break
    return out


def _as_table(held: "list[Stay]") -> Cells:
    out: Cells = {name: [] for name in ("pid", "stay", *held[0][2])}
    for patient, stay, cells, rows in held:
        for name, cell in (("pid", patient), ("stay", stay), *cells.items()):
            out[name] += [cell] * rows
    return out


def _entry(name: str, cells: "list[str]") -> "dict[str, object]":
    """A modelled column's entry as the relations zone writes it: a number, or a label and its levels."""
    if name in NUMBERS:
        return {"name": name, "kind": "number"}
    known = sorted({cell for cell in cells if cell}, key=lambda cell: (-cells.count(cell), cell))
    return {"name": name, "kind": "label", "levels": known[:30], "others": [[cell, 1] for cell in known[30:]]}


def _dealt(case: str, patients: int, before: bool = False, seed: int = 1) -> "tuple[Cells, Cells]":
    """A shape's table, and the same stays in another order naming no patient, as a perfect draw would give them, with
    the patients the dealing lays over them by the record of the first (``before``: as release 0.1.0 wrote it)."""
    held = _shape(case, patients, seed)
    real = _as_table(held)
    nested = R.stays_under(real["stay"], R.persons_of(real["pid"]).person)
    entries = {name: _entry(name, real[name]) for name in held[0][2]}
    outer: "dict[str, object]" = {"column": "pid", "census": {"counts": [
        [size, patients] for size, _bare, patients in nested.census if size]}}
    if before:
        outer.update({"fixed": ["gender", "died", "origin", "frail"], "close": ["weight", "age"]})
    else:
        outer[R.STAYS_KEY] = {"from": nested.starts, "held": nested.census,
                              "facts": [R.stay_fact(entries[name], real[name], nested) for name in entries]}
    zone = json.loads(json.dumps({"columns": list(entries.values()), R.OUTER_KEY: outer}))
    random.Random(f"same-order-{case}").shuffle(held)
    twin = _as_table(held)
    given = sorted(twin["pid"], key=lambda cell: hashlib.sha256(cell.encode()).hexdigest())
    rows = R.stay_rows(twin["stay"])
    read = R.outer_of(zone)
    assert read is not None
    laid = R.nested_over(rows, read, {fact.name: [twin[fact.name][row] for row in rows.first] for fact in read.facts},
                         given)
    assert laid is not None
    twin["pid"] = laid.patients
    for name in laid.sources:
        twin[name] = [twin[name][row] for row in R.rows_again(twin[name], laid.sources[name], rows)]
    return real, twin


def _census(cells: Cells) -> "list[tuple[int, int]]":
    """The patients' numbers of stays and of rows without a stay number, in order."""
    stays_of: "dict[str, set[str]]" = {}
    without: "dict[str, int]" = {}
    for patient, stay in zip(cells["pid"], cells["stay"]):
        stays_of.setdefault(patient, set()).update({stay} - {""})
        without[patient] = without.get(patient, 0) + (stay == "")
    return sorted((len(stays_of[patient]), without[patient]) for patient in stays_of if patient)


def _moved(real: Cells, twin: Cells, name: str) -> float:
    """How far a column's distribution over rows moved: the most, over its values in order, of the cells up to it."""
    left = collections.Counter(real[name])
    left.subtract(twin[name])
    number = _number(name) if name in ("age", *NUMBERS) else None
    order: "dict[str, float]" = {}
    for cells in (real, twin):
        read = number(cells) if number is not None else None
        for row, cell in enumerate(cells[name]):
            if cell not in order:
                place = read(row) if read is not None else 0.0
                order[cell] = place if place is not None else -1.0
    run = 0
    most = 0
    for cell in sorted(order, key=lambda cell: (order[cell], cell)):
        run = run + left[cell] if number is not None else left[cell]
        most = max(most, abs(run))
    return most / len(real[name])


def _inside(cells: Cells, name: str) -> float:
    """The share of a number's variance that lies inside the patients of several stays."""
    of = _number(name)(cells)
    held = [[each for each in (of(row) for row in rows) if each is not None] for rows in _stays_of(cells).values()]
    held = [found for found in held if len(found) > 1]
    every = [each for found in held for each in found]
    mean = sum(every) / len(every)
    inside = sum((each - sum(found) / len(found)) ** 2 for found in held for each in found) / (len(every) - len(held))
    return inside / (sum((each - mean) ** 2 for each in every) / (len(every) - 1))


def _some_blank(cells: Cells, name: str) -> float:
    """The share of the patients of several stays who hold a fact written on some of them and blank on others."""
    kept = [{cells[name][row] == "" for row in rows} for rows in _stays_of(cells).values() if len(rows) > 1]
    return sum(1 for found in kept if len(found) == 2) / len(kept)


@pytest.mark.parametrize("case, patients", [("plain", 1500), ("fifty", 1000), ("nostay", 1500), ("blank", 1500),
                                            ("many", 1000), ("nameless", 1500), ("turns", 1500), ("paired", 1500),
                                            ("billed", 1500)])
def test_the_dealing_holds_on_other_shapes(case: str, patients: int) -> None:
    """On each shape: as many patients of each number of stays and of rows without one; a patient's fact one value on
    all its rows, blank on some of them as often; every value's share, and the mean of each number, by the number of
    stays as in the real table; an age and a weight one value as often, and as far apart where they are not; a score,
    and a burden that goes with it, as alike; each column's own cells over its rows, the blank ones among them.

    MUTANTS: a patient's rows without a stay number given one weight together (`nostay`: the weights of its rows 1.5
    per cent off); a blank cell read as a value of the fact (`blank`: `StayFact.blanks` False); a number asked for the
    stays that name no patient (`nameless`: release 0.1.0 left the patients unlaid); every stay's chances of the
    classes alike (frailty and nights level); a number alike in part left out of the dealing (the score as far apart in
    a patient as between two); each number's own likeness taken for the share of the patients along its line (`paired`:
    both numbers too alike)."""
    real, twin = _dealt(case, patients)
    assert _census(real) == _census(twin)
    assert real["pid"].count("") == twin["pid"].count("")
    under: "dict[str, str]" = {}
    assert all(under.setdefault(stay, patient) == patient for stay, patient in zip(twin["stay"], twin["pid"]) if stay)
    own = [name for name in real if name not in ("pid", "stay", "age", "unit", *NUMBERS)]
    for name in own + ([] if case == "turns" else ["age"]):
        held: "dict[str, set[str]]" = {}
        for patient, cell in zip(twin["pid"], twin[name]):
            held.setdefault(patient, set()).update({cell} - {""})
        assert max(len(held[patient]) for patient in held if patient) == 1, name
    for name in real:
        if name not in ("pid", "stay"):
            assert _moved(real, twin, name) < 0.003, (name, _moved(real, twin, name))
            assert real[name].count("") == twin[name].count(""), name
    of = [_level("gender", "F"), _level("died", "Yes"), _level("origin", "hills"), _level("frail", "Yes"),
          _level("unit", "north"), _number("age"), _number("weight"), _number("nights"), _number("score")]
    far = [[round(each, 1) for each in _far(real, twin, measure)] for measure in of]
    assert max(abs(each) for found in far for each in found) < 3.0, far
    # ...the stays are the real ones, so a fact the groups hold apart lies nearer than chance alone would leave it.
    assert max(abs(each) for each in far[3]) < 1.3 or case == "many", far[3]
    for name in ("age", "weight"):
        assert abs(_one_value(twin, name) - _one_value(real, name)) < 0.05, (name, _one_value(twin, name))
        a, b = _apart(real, name), _apart(twin, name)
        for share in (0.5, 0.9):
            x, y = a[int(share * len(a))], b[int(share * len(b))]
            assert abs(y - x) <= max(0.3, 0.15 * x), (name, share, x, y)
    for name in ("score", "burden"):
        if name in real and case not in ("many", "billed"):
            assert abs(_inside(twin, name) - _inside(real, name)) < 0.1, (name, _inside(real, name),
                                                                          _inside(twin, name))
    assert abs(_some_blank(twin, "origin") - _some_blank(real, "origin")) < 0.1


def test_the_numbers_of_a_patient_go_with_one_another_as_the_real_ones() -> None:
    """Five numbers of each of 6,000 patients, tied to one another: written once a patient, their ten ties lie on the
    mean within 0.02 of the real ones (0.009).

    MUTANT: a patient set at the middle of its stays, not at the stay that speaks for it
    (`inside_relations._brought_near`) -- the ties too strong, 0.034 on the mean."""
    real, twin = _dealt("numbers", 6000)
    held = [[rows[0] for rows in _stays_of(cells).values()] for cells in (real, twin)]
    far = {(one, other): round(_tie(twin, one, other, held[1]) - _tie(real, one, other, held[0]), 3)
           for one in FIVE for other in FIVE if one < other}
    assert sum(abs(each) for each in far.values()) / len(far) < 0.02, far


def test_a_number_with_a_long_end_is_nearer_in_a_patient_as_it_is_written() -> None:
    """A bill, partly the patient's, whose few largest hold most of its spread: the share of the spread that lies inside
    the patients, as the bills are written, about the real one (0.51), over five tables, for a few bills weigh much.

    MUTANT: the bands at the long end joined with the ones beside them (`inside_relations._joined_bands`) -- 0.81."""
    spread = [[_inside(cells, "bill") for cells in _dealt("billed", 1500, seed=seed)] for seed in range(1, 6)]
    real, twin = (sum(each[at] for each in spread) / len(spread) for at in (0, 1))
    assert abs(twin - real) < 0.15, spread


def test_a_tie_to_the_number_of_stays_is_not_watered_down_on_a_large_table() -> None:
    """Of 6,000 patients, where chance hides little, the nights of a stay among the patients of 1, 2 and 3 stays or
    more: within one standard error and a half of the real table's.

    MUTANT: a stay's claim read without the stays the lines before have taken (`inside_relations._stays_dealt`: the
    patients of one stay more than two standard errors long)."""
    far = _far(*_dealt("plain", 6000), _number("nights"))
    assert max(abs(each) for each in far) < 1.5, far


def test_a_table_of_one_stay_a_patient_keeps_every_cell() -> None:
    """One stay a patient: every stay has a patient of its own and every cell stands."""
    real, twin = _dealt("one", 1200)
    assert _census(real) == _census(twin) == [(1, 0)] * 1200
    for name in real:
        if name != "pid":
            assert sorted(zip(real["stay"], real[name])) == sorted(zip(twin["stay"], twin[name])), name


def test_a_record_of_release_0_1_0_is_dealt_as_well() -> None:
    """A record release 0.1.0 wrote names the patient's facts and its close numbers and keeps no share of them: its
    patients still hold one value of each fact, and no fact goes with their number of stays that does not (release
    0.1.0's own dealing of this table lies 4 to 13 standard errors off in each).

    MUTANT: each patient's stays taken from the largest group left (release 0.1.0)."""
    real, twin = _dealt("plain", 1500, before=True)
    assert _census(real) == _census(twin)
    for name in ("gender", "died", "origin", "frail"):
        assert _one_value(twin, name) == 1.0, name
    far = [_far(real, twin, measure) for measure in (_level("died", "Yes"), _level("origin", "hills"), _number("age"),
                                                     _number("weight"))]
    assert max(abs(each) for found in far for each in found) < 4.0, far


def _lines_run(work: "typing.Callable[[], object]") -> int:
    """How many lines of `inside_relations` some work runs."""
    run = [0]

    def each(_frame: object, event: str, _found: object) -> object:
        run[0] += event == "line"
        return each

    def call(frame: "typing.Any", _event: str, _found: object) -> object:
        return each if frame.f_code.co_filename == R.__file__ else None

    before = sys.gettrace()
    sys.settrace(call)
    try:
        work()
    finally:
        sys.settrace(before)
    return run[0]


def test_the_work_grows_with_the_rows() -> None:
    """Four times the patients, about four times the lines run (a count, so the computer's load does not matter); and
    400 stays asked for beside the same 20,000 already dealt walk past those once.

    MUTANT: the places passed not linked to the free one found (`inside_relations._free_from`)."""
    few, many = (_lines_run(lambda: _dealt("plain", patients)) for patients in (400, 1600))
    assert many < 5.5 * few, (few, many)
    line = R._Line(list(range(20000)), [(0, 20000)], [at + 1 for at in range(20000)], [at - 1 for at in range(20000)])
    taken = [True] * 20000
    walks = _lines_run(lambda: [R._free_from(line, taken, 10000, step) for step in (1, -1) * 200])
    assert walks < 10 * 20000, walks


def test_a_patient_of_many_stays_is_read_once_a_stay(monkeypatch: pytest.MonkeyPatch) -> None:
    """60 patients of 400 stays: the smallest and the largest of a patient's numbers are found once a patient, so the
    values read for them are a few a stay, not one a stay for every stay of the patient.

    MUTANT: the two ends found again for every stay (`inside_relations._brought_near`) -- 800 values a stay."""
    read = [0]

    def counted(of: "typing.Callable[..., typing.Any]") -> "typing.Callable[..., typing.Any]":
        def each(*given: "typing.Any", **named: "typing.Any") -> "typing.Any":
            read[0] += len(given[0]) if len(given) == 1 else len(given)
            return of(*given, **named)
        return each

    monkeypatch.setattr(R, "min", counted(min), raising=False)
    monkeypatch.setattr(R, "max", counted(max), raising=False)
    _real, twin = _dealt("long", 60)
    assert read[0] < 60 * len(set(twin["stay"])), read[0] / len(set(twin["stay"]))


def test_a_value_two_stays_of_a_patient_share_is_one_spelling() -> None:
    """The unit the twin's spellings are dealt to: the stays of one patient that hold one value together, a stay of
    another value, or that names no patient, by itself, and never a part of a stay.

    MUTANT: the unit read row by row -- the rows of a stay that names no patient dealt a spelling each."""
    cells = {"pid": ["a", "a", "a", "a", "", "", "b", "b"], "stay": ["1", "1", "2", "3", "4", "4", "5", "5"],
             "weight": ["70.1", "70.1", "70.1", "71.0", "70.1", "70.1", "70.1", "70.1"]}
    places = {name: at for at, name in enumerate(cells)}
    finished = [twinstore.held_column(cells[name]) for name in cells]
    zone: "dict[str, object]" = {
        "person": "stay", "columns": [{"name": "weight", "kind": "number", "level": R.PATIENT_LEVEL}],
        R.OUTER_KEY: {"column": "pid", "census": {"counts": [[1, 1], [3, 1]]},
                      R.STAYS_KEY: {"from": [1], "held": [[1, 0, 1], [3, 0, 1]], "facts": [
                          {"column": "weight", "kind": "number", "alike": 0.97, "same": 0.5, "apart": [], "cuts": []}]}}}
    units = generation._persons_of_once(zone, "weight", finished, places)
    assert units is not None and [units.index(unit) for unit in units] == [0, 0, 0, 3, 4, 4, 6, 6]
    del zone[R.OUTER_KEY]
    units = generation._persons_of_once(zone, "weight", finished, places)
    assert units is not None and [units.index(unit) for unit in units] == [0, 0, 2, 3, 4, 4, 6, 6]


def test_two_stays_read_one_stay_s_words_only_where_all_a_fact_is_drawn_on_is_the_same() -> None:
    """The stays of a patient that held one value of a fact are drawn again by one stay's words, so it stays one value,
    but only where what the fact is drawn on is one thing on both: the nights of two stays in two units keep their own
    words, which bring each nearest to what it was. A fact that follows the number of rows of a stay asks for the same
    number; a stay that names no patient lends nothing.

    MUTANTS: words lent by the fact's own cell alone (`inside_relations.words_lent`); the number of rows not asked."""
    zone: "dict[str, object]" = {"columns": [
        {"name": "unit", "value": {"terms": [["one"], ["z", R.SIZES_NAME]]}},
        {"name": "nights", "value": {"terms": [["one"], ["z", "unit"]]}}]}
    cells = {"unit": ["north", "north", "south", "north", "north"], "nights": ["2", "2", "2", "2", "2"]}
    lent = R.words_lent(zone, cells, ["p", "p", "p", "p", "p", "", ""], R.stay_rows(["1", "1", "2", "3", "4", "5", "5"]))
    assert lent == {"unit": {4: 2}, "nights": {2: 0, 4: 0}}


# -- a table with no fact of the patient ------------------------------------------------------------------------------


def test_a_table_with_no_fact_of_the_patient_is_dealt_as_release_0_1_0_dealt_it() -> None:
    """`nested_over` with no fact of the patient: the patient column release 0.1.0 wrote, byte for byte (its digest was
    taken on that release's own code).

    MUTANT: the stays without a fact dealt evenly along their order too -- another digest."""
    r = random.Random("same-no-fact")
    units: "list[str]" = []
    for stay in range(900):
        units += [f"S{stay}" if r.random() < 0.95 else ""] * r.randint(1, 6)
    given = [f"P{number}" for number in range(2000)]
    named = len({unit for unit in units if unit}) + sum(1 for unit in units if not unit)
    laid = stays._over(units, [[1, named - 2 * 150 - 3 * 40 - 11], [2, 150], [3, 40], [11, 1]], given)
    assert laid is not None and not laid.sources
    assert (hashlib.sha256("\n".join(laid.patients).encode()).hexdigest()
            == "9e331608b7df27cd3638555a12261442646e2a70132bd0a66e9facc42fbbcd41")
