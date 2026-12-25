"""One column names the medicine or the test, another holds its number (plan P4-D670 to P4-D679, lane TYPED).

Two faults of release 0.1.0, each held here by an invented table: a second number that is blank for some items stood
beside any item (the minutes of an infusion beside a tablet), and the numbers of an item written as whole numbers of
four or five figures were made up, with nothing at the keyboard to say what they are.
"""

import dataclasses
import math
import random
import types

import pytest

from synthtwin import generation, inside_keyed, inside_trajectories, twinstore

ROWS = 4000
# An invented list of medicines given: how many minutes each takes, None where its column is blank.
FORMS = ("TABLET", "SYRUP", "PUSH", "DRIP", "PUMP", "PATCH")
MINUTES = {
    "TABLET": lambda r: "", "SYRUP": lambda r: "", "PUSH": lambda r: "5",
    "DRIP": lambda r: str(30 + r.randrange(0, 90)), "PUMP": lambda r: str(300 + 10 * r.randrange(0, 60)),
    "PATCH": lambda r: "" if r.random() < 0.4 else str(600 + r.randrange(0, 200)),
}


def given_table(rows: int = ROWS, seed: int = 1, forms: "tuple[str, ...]" = FORMS) -> "dict[str, list[str]]":
    """Medicines given, several rows a patient: which, how much, and for how many minutes (blank for some)."""
    r = random.Random(f"given-{seed}")
    out: "dict[str, list[str]]" = {"patient": [], "medicine": [], "amount": [], "minutes": []}
    person = 0
    while len(out["patient"]) < rows:
        person += 1
        for _each in range(r.randint(2, 12)):
            form = r.choice(forms)
            out["patient"] += [f"P{100000 + person}"]
            out["medicine"] += [form]
            out["amount"] += [f"{r.lognormvariate(1.0 + 0.7 * forms.index(form), 0.3):.1f}"]
            out["minutes"] += [MINUTES[form](r)]
    return {name: cells[:rows] for name, cells in out.items()}


def described_twin(table: "dict[str, list[str]]", seed: int = 5) -> "dict[str, list[str]]":
    """A stand-in for the description's twin as the private record's zone receives it: the amount permuted inside each
    medicine, the minutes over the whole table, apart from the medicine."""
    r = random.Random(seed)
    cells = {name: list(values) for name, values in table.items()}
    for form in sorted(set(table["medicine"])):
        rows = [row for row in range(len(table["medicine"])) if table["medicine"][row] == form]
        values = [table["amount"][row] for row in rows]
        r.shuffle(values)
        for row, value in zip(rows, values):
            cells["amount"][row] = value
    r.shuffle(cells["minutes"])
    return cells


def drawn(table: "dict[str, list[str]]", stand: "dict[str, list[str]]", seed: int = 0) -> "dict[str, list[str]]":
    """The twin with the private record's keyed zone written over it, both steps."""
    zone = inside_keyed.build_zone(table, "patient", typed={"amount": "medicine"})
    assert zone is not None and zone["key"] == "medicine"
    cells = {name: list(values) for name, values in stand.items()}
    cells.update(inside_keyed.persons_and_labels(zone, cells, seed))
    cells.update(inside_keyed.numbers_and_rules(zone, cells, seed))
    return cells


def by_form(cells: "dict[str, list[str]]") -> "dict[str, list[str]]":
    found: "dict[str, list[str]]" = {}
    for form, minutes in zip(cells["medicine"], cells["minutes"]):
        found.setdefault(form, []).append(minutes)
    return found


def test_a_second_number_blank_for_some_items_stays_blank_for_them() -> None:
    table = given_table()
    twin = drawn(table, described_twin(table))
    real, made = by_form(table), by_form(twin)
    for form in FORMS:
        blank_real = sum(1 for cell in real[form] if not cell)
        blank_made = sum(1 for cell in made[form] if not cell)
        assert blank_made == blank_real, (form, blank_real, blank_made)
    # ...an item that always takes the same minutes takes them in the twin, and no other item's stand on its rows.
    assert set(made["PUSH"]) == {"5"}
    middle = {form: sorted(float(cell) for cell in made[form] if cell) for form in ("DRIP", "PUMP", "PATCH")}
    assert 30 <= middle["DRIP"][0] and middle["DRIP"][-1] < 120
    assert 300 <= middle["PUMP"][0] and middle["PUMP"][-1] < 900
    assert 600 <= middle["PATCH"][0] and middle["PATCH"][-1] < 800


def test_items_the_twin_names_otherwise_take_the_cells_left() -> None:
    """A medicine few patients take has a made-up name in the twin, which the private record does not know: its rows take
    what the others leave, so the others' rows still hold exactly their own blanks."""
    table = given_table()
    stand = described_twin(table)
    stand["medicine"] = ["MED-01" if cell == "PATCH" else cell for cell in stand["medicine"]]
    twin = drawn(table, stand)
    real, made = by_form(table), by_form(twin)
    for form in FORMS[:-1]:
        assert sum(1 for cell in made[form] if not cell) == sum(1 for cell in real[form] if not cell), form
    assert set(made["PUSH"]) == {"5"}
    assert sum(1 for cell in made["MED-01"] if not cell) == sum(1 for cell in real["PATCH"] if not cell)


def test_a_table_with_no_such_column_is_dealt_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every item holds a number of minutes: the added rows are none, and the twin is the same with the step off."""
    table = given_table(forms=("DRIP", "PUMP", "PATCH"))
    stand = described_twin(table)
    with_the_step = drawn(table, stand)
    monkeypatch.setattr(inside_keyed, "_wants_beside_numbers", lambda *given: None)
    assert drawn(table, stand) == with_the_step


# -- two names only: the name is dealt again along the patient, and what it decides goes with it ----------------------


@dataclasses.dataclass(frozen=True)
class DrawnTwin:
    """The parts of a drawn twin the visits' step reads and writes."""

    names: "tuple[str, ...]"
    held_columns: "tuple[twinstore.HeldColumn, ...]"
    outcomes: "tuple[object, ...]"
    n_rows: int


def two_names(patients: int = 500, seed: int = 3) -> "dict[str, list[str]]":
    """Orders of two names, each patient leaning to one: minutes and a start only where the row is an infusion, a ward
    only where it is a tablet, and a weight, blank at times, that has nothing to do with the name."""
    r = random.Random(f"two-{seed}")
    out: "dict[str, list[str]]" = {name: [] for name in ("patient", "medicine", "age", "minutes", "ward", "started", "weight")}
    for p in range(patients):
        lean, age, weight = r.gauss(0.0, 1.0), r.randint(20, 88), r.gauss(75.0, 12.0)
        for k in range(r.randint(3, 14)):
            infusion = lean - 0.05 * k + r.gauss(0.0, 1.0) > 0
            minutes = math.exp(4.0 + 0.01 * age + r.gauss(0.0, 0.4))
            for name, cell in (("patient", f"P{1000 + p}"), ("medicine", "INFUSION" if infusion else "TABLET"), ("age", f"{age}"),
                               ("minutes", f"{minutes:.0f}" if infusion else ""), ("ward", "" if infusion else r.choice("AB")),
                               ("started", f"2024-{1 + k % 12:02d}-{1 + p % 28:02d}" if infusion else ""),
                               ("weight", "" if r.random() < 0.1 else f"{weight + r.gauss(0.0, 1.0):.1f}")):
                out[name] += [cell]
    return out


def dealt_along(columns: "dict[str, list[str]]", monkeypatch: pytest.MonkeyPatch, seed: int = 0, label: str = "medicine",
                ) -> "dict[str, list[str]]":
    """The twin the visits' step writes from rows drawn as the real ones stand."""
    monkeypatch.setattr(generation, "every_hole_spelling", lambda _profile: ())
    zone = inside_trajectories.zone_from_columns(columns, "patient", ("patient",))
    assert zone is not None and label in [entry["column"] for entry in zone["binaries"]]  # type: ignore[union-attr, index]
    names = tuple(columns)
    twin = DrawnTwin(names, tuple(twinstore.held_column(columns[name]) for name in names), (), len(columns["patient"]))
    made = inside_trajectories.twin_with_zone(twin, types.SimpleNamespace(columns=[]), zone, seed)
    return {name: twinstore.column_cells(made.held_columns[at]) for at, name in enumerate(names)}


def test_what_one_of_two_names_leaves_blank_goes_with_the_name(monkeypatch: pytest.MonkeyPatch) -> None:
    table = {name: cells for name, cells in two_names().items() if name != "started"}
    twin = dealt_along(table, monkeypatch)
    # The name is dealt again along the patient, as before...
    assert twin["medicine"] != table["medicine"] and sorted(twin["medicine"]) == sorted(table["medicine"])
    # ...and the minutes stand on the infusions alone, on every one of them, and the ward on the tablets.
    for medicine, minutes, ward in zip(twin["medicine"], twin["minutes"], twin["ward"]):
        assert (medicine == "INFUSION") == (minutes != "") == (ward == ""), (medicine, minutes, ward)
    for name in ("minutes", "ward", "weight"):
        assert sorted(twin[name]) == sorted(table[name]), name


def test_a_date_stays_on_its_row_and_the_name_with_it(monkeypatch: pytest.MonkeyPatch) -> None:
    table = two_names()
    twin = dealt_along(table, monkeypatch)
    assert twin["started"] == table["started"]
    for medicine, minutes, started in zip(twin["medicine"], twin["minutes"], twin["started"]):
        assert (medicine == "INFUSION") == (minutes != "") == (started != "")


def test_a_yes_no_that_hangs_on_another_takes_its_own_columns_with_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """Pain or none; its side only where there is pain; a score only on one side: three columns, each blank by the one before."""
    r = random.Random("nested")
    table: "dict[str, list[str]]" = {name: [] for name in ("patient", "score", "side", "pain")}
    for p in range(600):
        lean, left = r.gauss(0.0, 1.0), r.random()
        for k in range(r.randint(3, 12)):
            pain = lean + r.gauss(0.0, 1.0) > 0
            side = "" if not pain else "left" if r.random() < 0.2 + 0.6 * left else "right"
            for name, cell in (("patient", f"P{1000 + p}"), ("pain", "Yes" if pain else "No"), ("side", side),
                               ("score", f"{r.randint(1, 40)}" if side == "left" else "")):
                table[name] += [cell]
    twin = dealt_along(table, monkeypatch, label="pain")
    assert twin["pain"] != table["pain"] and twin["side"] != table["side"]
    for pain, side, score in zip(twin["pain"], twin["side"], twin["score"]):
        assert (pain == "Yes") == (side != "") and (side == "left") == (score != ""), (pain, side, score)


def test_a_column_no_name_decides_is_dealt_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    table = {name: cells for name, cells in two_names().items() if name not in ("minutes", "ward", "started")}
    with_the_step = dealt_along(table, monkeypatch)
    monkeypatch.setattr(inside_trajectories, "_columns_beside", lambda *_given: inside_trajectories.Beside({}, {}))
    assert dealt_along(table, monkeypatch) == with_the_step


def test_which_blanks_a_name_decides() -> None:
    decides = inside_trajectories._one_value_decides
    assert decides([1000, 1000], [0, 1000]) and decides([1000, 1000], [1000, 0])
    assert decides([1000, 1000], [40, 970]), "a few rows entered otherwise"
    assert decides([5000, 5000], [0, 100]), "a detail few of the rows hold, and none of the other name's"
    assert decides([1000, 1000], [1000, 600]), "never blank under one name, often under the other"
    assert not decides([1000, 1000], [300, 700]) and not decides([1000, 1000], [900, 900])
    assert not decides([1000, 1000], [0, 20]) and not decides([1000, 0], [0, 0]) and not decides([0, 0], [0, 0])
