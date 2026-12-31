"""The final check still refuses every built leak (lane CHECK, plans P4-D680 to P4-D688).

WHY. The rules of `test_check_passes_good_twins` loosen the last privacy
gate before a twin leaves the computer. So for every rule loosened the leak
it was there to stop is built here, on invented tables (`check_tables`), and
refused: real rows, a real patient's rows under a new number, real record
numbers, names of patients and of surgeons in a column the person answered
names nobody, names inside remarks, rare real dates, ages past 90, postal
codes and serial numbers answered codes, and answers about another table.

Each leak is put into a twin that passes without it (`_base`, asked first),
so what turns the check red is the leak. "0.1.0 too" says the old rule
refused it at the same size; "0.1.0 let it pass" that it did not.
"""

from __future__ import annotations

import pathlib
import random
import typing

import check_tables as made
import pytest

from synthtwin import twin_checks

ONE_IN_300 = 300


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    """C2 seeks 400 rows' nearest records, not 20,000: these cases are of the other checks, but where one says so."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


def _copied(rows: made.Rows) -> made.Rows:
    return [list(row) for row in rows]


def _beside(rows: made.Rows, values: "list[str]") -> made.Rows:
    """The rows with one more column."""
    return [row + [value] for row, value in zip(rows, values)]


def _each(rows: made.Rows, make: "typing.Callable[[], str]") -> "list[str]":
    """One value a person, on each of their rows."""
    held: "dict[str, str]" = {}
    out = []
    for row in rows:
        if row[0] not in held:
            held[row[0]] = make()
        out += [held[row[0]]]
    return out


# -- rows and patients -------------------------------------------------------


def test_one_real_row_in_300_is_refused(tmp_path: pathlib.Path) -> None:
    """Medicines: one twin row in 300 is a real row under the twin's own patient. C1, 0.1.0 too."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    for at in range(0, len(twin), ONE_IN_300):
        twin[at] = [twin[at][0]] + real[(at * 7) % len(real)][1:]
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert "C1" in made.failed(outcome), made.lines_of(outcome, "C1")


@pytest.mark.parametrize("kind", ["medicines", "signs", "labs", "diagnoses"])
def test_one_real_patient_under_a_new_number_is_refused(tmp_path: pathlib.Path, kind: str) -> None:
    """One real patient's rows, whole, under a made-up number (and made-up stays): C3. 0.1.0 too, but for the diagnoses: a table of codes had no reading of a patient's whole list."""
    make, head = made.KINDS[kind]
    real = make(1, "P")
    twin = made.published(real, 5, "T") if kind == "diagnoses" else make(2, "T")
    chosen = next(row[0] for row in real if sum(1 for other in real if other[0] == row[0]) >= 9)
    rows = [row for row in real if row[0] == chosen]
    hidden = {row[1]: f"99{at:04d}" for at, row in enumerate(rows)} if kind == "diagnoses" else {}
    twin += [["T99999", hidden[row[1]], *row[2:]] if hidden else ["T99999", *row[1:]] for row in rows]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS[kind])
    assert "C3" in made.failed(outcome), made.lines_of(outcome, "C3")


def test_one_real_stay_s_whole_list_is_refused(tmp_path: pathlib.Path) -> None:
    """One stay's nine diagnoses, none of the patient's other stays, under a made-up stay of a twin patient who has others: C3 reads stays as well as patients. 0.1.0 let it pass."""
    real = made.diagnoses(1, "P")
    twin = made.published(real, 5, "T")
    sizes: "dict[str, int]" = {}
    for row in real:
        sizes[row[1]] = sizes.get(row[1], 0) + 1
    stay = next(name for name in sorted(sizes) if sizes[name] >= 8)
    twin += [[twin[0][0], "990001", *row[2:]] for row in real if row[1] == stay]
    outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, twin, made.ANSWERS["diagnoses"])
    assert "C3" in made.failed(outcome), made.lines_of(outcome, "C3")


@pytest.mark.parametrize("key, column", [(0, 2), (0, 3), (0, 4), (0, 5), (1, 2), (1, 3)], ids=[
    "patient-medicines", "patient-diagnoses", "patient-pulses", "patient-breaths", "stay-medicines", "stay-diagnoses"])
def test_one_real_list_in_any_column_is_refused(tmp_path: pathlib.Path, key: int, column: int) -> None:
    """One real patient's, or one stay's, whole list of medicines, of diagnoses, of pulses or of breathing rates, every other column of those rows drawn anew: each column that can hold a history is read by itself. C3, by that column alone; 0.1.0 let every one pass, and so did a check that read the lists of one column, the medicines."""
    real, twin = made.two_lists(1, "P"), made.two_lists(2, "T")
    sizes: "dict[str, int]" = {}
    for row in real:
        sizes[row[key]] = sizes.get(row[key], 0) + 1
    whose = max(sorted(sizes), key=lambda name: sizes[name])
    copied = [row[column] for row in real if row[key] == whose]
    for at, value in enumerate(copied):
        twin += [["T99999", "T99999", *twin[7 * at][2:]]]
        twin[-1][column] = value
    outcome = made.checked(tmp_path, made.TWO_LISTS_HEAD, real, twin, made.ANSWERS["two_lists"])
    assert made.failed(outcome) == ["C3"], made.lines_of(outcome, "C3")
    said = [line for line in made.lines_of(outcome, "C3").split("\n") if "a list that is a few real people's own" in line]
    assert said and all(f"values of {made.TWO_LISTS_HEAD[column]} or more" in line for line in said), said


def test_one_patient_s_own_list_is_refused_beside_usual_ones(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Where patients of one operation share its usual diagnoses, a twin holds a dozen real lists by chance, and one real patient's own list among them is still refused, in each of five twins: nobody else in the real table comes near it, and it is asked first where only three lists are asked. C3; 0.1.0 refused the twins without it as well."""
    monkeypatch.setattr(twin_checks, "LISTS_ASKED_MOST", 3)
    real = made.usual_sets(28, "P")
    for seed in range(5001, 5006):
        twin = made.usual_sets(seed, "T")
        assert "C3" not in made.failed(made.checked(tmp_path, made.DIAGNOSES_HEAD, real, twin, made.ANSWERS["diagnoses"]))
        own = next(name for name in sorted({row[0] for row in real})[seed % 100:] if _own_list(real, name) >= 6)
        twin += [["T99999", "T990001", *row[2:]] for row in real if row[0] == own]
        outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, twin, made.ANSWERS["diagnoses"])
        assert made.failed(outcome) == ["C3"], made.lines_of(outcome, "C3")


def _own_list(rows: made.Rows, name: str) -> int:
    """How many diagnoses a patient holds, where half of them are no other patient's; 0 for a usual list."""
    mine = {row[2] for row in rows if row[0] == name}
    held = [row[2] for row in rows]
    return len(mine) if 2 * sum(1 for code in mine if held.count(code) <= 3) >= len(mine) else 0


def test_a_number_answered_an_identifier_hides_no_copied_patient(tmp_path: pathlib.Path) -> None:
    """A bed's number, answered an identifier, whose name does not say one: made up anew in the twin, it hid a copied patient's readings. C3; 0.1.0 let it pass."""
    rng = random.Random(8)
    head = made.SIGNS_HEAD + ["bed"]
    real, twin = made.signs(1, "P"), made.signs(2, "T")
    for row in twin:
        row[3] = made.stamp(rng)
    rows = [["T99999", *row[1:3], made.stamp(rng)] for row in real if row[0] == real[-1][0]]
    real = _beside(real, [str(rng.randrange(10**5)) for _ in real])
    twin = _beside(twin + rows, [str(10**5 + rng.randrange(10**5)) for _ in range(len(twin) + len(rows))])
    outcome = made.checked(tmp_path, head, real, twin, {**made.ANSWERS["signs"], "bed": "identifier"})
    assert "C3" in made.failed(outcome), made.lines_of(outcome, "C3")


def test_a_copied_row_with_a_rare_value_is_no_entry_of_a_list(tmp_path: pathlib.Path) -> None:
    """Diagnoses beside the hour they were made: the rows repeat as a list's do, but a real hour few people share stands on the copied ones, one row in 100. C1, 0.1.0 too."""
    rng = random.Random(3)
    head = made.DIAGNOSES_HEAD + ["hour"]
    hours = ["morning"] * 40 + ["noon"] * 40 + ["night"] * 19
    real = [row + [rng.choice(hours) if rng.random() < 0.97 else f"at {rng.randrange(10**4)}"] for row in made.diagnoses(1, "P")]
    twin = [row + [rng.choice(hours)] for row in made.published(made.diagnoses(1, "P"), 5, "T")]
    answers = made.ANSWERS["diagnoses"]
    assert "C1" not in made.failed(made.checked(tmp_path, head, real, twin, answers))
    rare = [row for row in real if row[4][:2] == "at"]
    for at in range(0, len(twin), 100):
        twin[at] = twin[at][:2] + rare[(at // 100) % len(rare)][2:]
    outcome = made.checked(tmp_path, head, real, twin, answers)
    assert "C1" in made.failed(outcome), made.lines_of(outcome, "C1")


def test_two_columns_are_still_measured_for_nearness(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A reading and its stamp, two columns: one twin row in ten is a real row a minute and a tenth away. C2, 0.1.0 too."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 20000)
    rng = random.Random(4)

    def two(seed: int, prefix: str) -> made.Rows:
        return [[row[0], row[2], row[3]] for row in made.signs(seed, prefix, 700)]

    head = ["patient_no", "reading", "taken_at"]
    real, twin = two(1, "P"), two(2, "T")
    assert made.failed(made.checked(tmp_path, head, real, twin)) == []
    for at in range(0, len(twin), 10):
        source = real[rng.randrange(len(real))]
        twin[at][1:] = [f"{float(source[1]) + 0.1:.1f}", source[2][:-1] + str((int(source[2][-1]) + 1) % 10)]
    outcome = made.checked(tmp_path, head, real, twin)
    assert outcome.checks[1].measured and "C2" in made.failed(outcome), made.lines_of(outcome, "C2")


# -- numbers that name a person ----------------------------------------------


def test_twenty_real_record_numbers_are_refused(tmp_path: pathlib.Path) -> None:
    """Twenty real stays' numbers among the twin's. C4, 0.1.0 too."""
    real = made.diagnoses(1, "P")
    twin = made.published(real, 5, "T")
    for at in range(20):
        twin[at * 90][1] = real[at * 80][1]
    outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, twin, made.ANSWERS["diagnoses"])
    assert "Identifier column stay_id: 20 twin cells equal a real one." in made.lines_of(outcome, "C4")


@pytest.mark.parametrize("name", ["medicine_id", "medicine_code"])
def test_a_record_number_under_a_catalogue_s_name_is_refused(tmp_path: pathlib.Path, name: str) -> None:
    """A column named as a medicine's number, or its code, and answered a code, but holding one number a patient: its values say a record number, whatever its name and the answer say. C4; 0.1.0 too where the name says a key."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    for rows, first in ((real, 100000), (twin, 500000)):
        numbers = iter(range(first, first + 9000, 7))
        for row, value in zip(rows, _each(rows, lambda: str(next(numbers)))):
            row[1] = value
    twin[5][1] = real[5][1]
    head = [made.MEDICINES_HEAD[0], name, *made.MEDICINES_HEAD[2:]]
    outcome = made.checked(tmp_path, head, real, twin, {**made.ANSWERS["medicines"], name: "code"})
    assert f"Identifier column {name}: 1 twin cells equal a real one." in made.lines_of(outcome, "C4")
    assert made.failed(outcome) == ["C4"]


@pytest.mark.parametrize("name, make", [
    ("pump_serial", lambda rng: f"SN-{rng.randrange(10**5):05d}-{rng.randrange(100):02d}"),
    ("pump", lambda rng: f"SN-{rng.randrange(10**5):05d}-{rng.randrange(100):02d}"),
    ("device_id", lambda rng: str(rng.randrange(10**5))),
])
def test_a_device_s_serial_number_answered_a_code_is_refused(
    tmp_path: pathlib.Path, name: str, make: "typing.Callable[[random.Random], str]"
) -> None:
    """A device's serial number, one a patient, answered a code: refused by the column's name, or by its values where the name says nothing. C4, 0.1.0 too."""
    rng = random.Random(6)
    real, twin = made.operations(1, "P"), made.operations(2, "T")
    numbers = [make(rng) for _ in real]
    real, twin = _beside(real, numbers), _beside(twin, [make(rng) + "7" for _ in twin])
    twin[40][-1] = real[70][-1]
    outcome = made.checked(tmp_path, made.OPERATIONS_HEAD + [name], real, twin, {**made.ANSWERS["operations"], name: "code"})
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("make", [
    lambda rng: f"{rng.randrange(10000, 99999)}", lambda rng: f"{rng.randrange(1000, 9999)}",
    lambda rng: f"{rng.randrange(10000, 99999)}-{rng.randrange(1000, 9999)}",
], ids=["five figures", "a zero lost", "nine figures"])
def test_a_postal_code_answered_a_code_is_refused(tmp_path: pathlib.Path, make: "typing.Callable[[random.Random], str]") -> None:
    """`zip_code` answered a code: the answer frees no postal code. C4; 0.1.0 let it pass."""
    rng = random.Random(9)
    places = [make(rng) for _ in range(300)]
    real = _beside(made.operations(1, "P"), [rng.choice(places) for _ in range(2600)])
    twin = _beside(made.operations(2, "T"), [rng.choice(places) for _ in range(2600)])
    outcome = made.checked(tmp_path, made.OPERATIONS_HEAD + ["zip_code"], real, twin,
                           {**made.ANSWERS["operations"], "zip_code": "code"})
    assert "Identifier column zip_code: 2600 twin cells equal a real one." in made.lines_of(outcome, "C4")


# -- names of persons --------------------------------------------------------

FORMS: "dict[str, typing.Callable[[str, str], str]]" = {
    "given name first": lambda given, family: f"{given} {family}",
    "family name first, a comma": lambda given, family: f"{family}, {given}",
    "family name first": lambda given, family: f"{family} {given}",
    "in capitals": lambda given, family: f"{family.upper()}, {given.upper()}",
    "a title": lambda given, family: f"Dr. {given} {family}",
    "a title in capitals": lambda given, family: f"DR {family.upper()}",
    "an initial first": lambda given, family: f"{given[:1]}. {family}",
    "an initial last": lambda given, family: f"{family}, {given[:1]}",
    "a degree": lambda given, family: f"{given} {family}, MD",
}


@pytest.mark.parametrize("form", FORMS)
def test_names_of_patients_answered_no_are_refused(tmp_path: pathlib.Path, form: str) -> None:
    """Each patient's name under a neutral heading, answered that it names no person; one given name in ten is on no list; twenty real names in the twin. C4, 0.1.0 too."""
    rng = random.Random(11)
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    real = _beside(real, _each(real, lambda: FORMS[form](*made.person_name(rng, 0.9))))
    twin = _beside(twin, [f"thing {at % 60}" for at in range(len(twin))])
    for at in range(20):
        twin[at * 50][-1] = real[at * 60][-1]
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD + ["about"], real, twin, {**made.ANSWERS["medicines"], "about": "no"})
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")
    assert outcome.persons == ("about",)


@pytest.mark.parametrize("form", FORMS)
def test_names_of_surgeons_answered_no_are_refused(tmp_path: pathlib.Path, form: str) -> None:
    """Thirty surgeons, each on many patients' rows, answered that the column names no person; one given name in ten is on no list. How many patients share a name frees it from nothing. C4, 0.1.0 too."""
    rng = random.Random(12)
    staff = [FORMS[form](*made.person_name(rng, 0.9)) for _ in range(30)]
    real = _beside(made.operations(1, "P"), [rng.choice(staff) for _ in range(2600)])
    twin = _beside(made.operations(2, "T"), [rng.choice(staff) for _ in range(2600)])
    outcome = made.checked(tmp_path, made.OPERATIONS_HEAD + ["done_with"], real, twin,
                           {**made.ANSWERS["operations"], "done_with": "no"})
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("typed, written", [
    ("{given} {family}", "{given} {family}"), ("{family}, {given}", "seen with {given} {family}"),
    ("Dr. {family} {given}", "Dr. {family} {given}"), ("{given[0]}. {family}", "{given[0]}. {family}"),
    ("daughter {family} {given} called", "told daughter {family} {given}"), ("call 319-555-0142", "ring 319-555-0142"),
    ("chart no 48213377", "see chart no 48213377"), ("seen again 3/14", "seen again 3/14"),
])
def test_one_patient_s_name_typed_among_names_of_things_is_refused(tmp_path: pathlib.Path, typed: str, written: str) -> None:
    """A person's name, contact, number or day typed once in the column of medicines, and standing in the twin, whole or in other words. The column stays one of names of things, and this one cell is refused. C4, 0.1.0 too."""
    given, family = made.GIVEN[3], made.FAMILY[8]
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    real[17][2] = typed.format(given=given, family=family)
    assert made.failed(made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])) == []
    twin[41][2] = written.format(given=given, family=family)
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("rows, typed", [
    (2, "seen again sep 14"), (1, "seen again sep 14"), (1, "3/4"), (2, "seen again 3/4"), (1, "seen again 3/4"),
    (1, "Nasal ulcer, rupture sep 14"), (1, "Nasal ulcer, 3/4 rupture"),
])
def test_a_day_typed_where_a_code_s_name_stands_is_refused(tmp_path: pathlib.Path, rows: int, typed: str) -> None:
    """`seen again sep 14` typed instead of the name of a code that two rows hold, or one alone. On half of a code's rows it is no name of the code's; and beside a code one patient alone holds nothing says whose it is, be it written in the list's own words. C4, 0.1.0 too. Red here where half of a code's rows made a name its own (two rows), and where the names of the other codes freed this one's too (one row)."""
    real = made.diagnoses(1, "P")
    twin = made.published(real, 5, "T")
    held = [row[2] for row in real]
    code = next(code for code in sorted(set(held)) if held.count(code) == rows)
    real[held.index(code)][3] = typed
    assert made.failed(made.checked(tmp_path, made.DIAGNOSES_HEAD, real, twin, made.ANSWERS["diagnoses"])) == []
    twin[41][3] = typed
    outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, twin, made.ANSWERS["diagnoses"])
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


def test_a_day_typed_twice_beside_a_usual_code_is_refused(tmp_path: pathlib.Path) -> None:
    """`seen again sep 14` on the rows of two patients, beside a code many hold under its own name: two people hold the code with it, and it is still no name of the code's. C4, 0.1.0 too. Red where a name need not stand on more than half of its code's rows (`_own_values`)."""
    real = made.diagnoses(1, "P")
    twin = made.published(real, 5, "T")
    held = [row[2] for row in real]
    code = next(code for code in sorted(set(held)) if held.count(code) >= 12)
    rows = {row[0]: row for row in real if row[2] == code}
    for name in sorted(rows)[:2]:
        rows[name][3] = "seen again sep 14"
    twin[41][3] = "seen again sep 14"
    outcome = made.checked(tmp_path, made.DIAGNOSES_HEAD, real, twin, made.ANSWERS["diagnoses"])
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("every", [4, 1], ids=["one patient in four", "every patient"])
def test_short_lists_copied_by_the_hundred_are_refused(tmp_path: pathlib.Path, every: int) -> None:
    """Three or four exercises of thirty: chance makes any one such list, so none is one patient's own, but not hundreds. C3 by the rate alone, with the twin's own sharing as a yardstick beside the real table's; so too where every patient is a real one drawn again, some twice or more. 0.1.0 read no list."""
    head = ["patient_no", "exercise", "seen_at"]
    real, twin = made.short_lists(1, "P"), made.short_lists(2, "T")
    assert made.failed(made.checked(tmp_path, head, real, twin, {})) == []
    held: "dict[str, list[str]]" = {}
    for name, exercise, _seen in real:
        held.setdefault(name, []).append(exercise)
    rng = random.Random(6)
    names = sorted({row[0] for row in twin})
    copied = {name: held[rng.choice(sorted(held))] for name in names[::every]}
    leaking = [row for row in twin if row[0] not in copied]
    leaking += [[name, exercise, made.stamp(rng)] for name in copied for exercise in copied[name]]
    outcome = made.checked(tmp_path, head, real, leaking, {})
    assert made.failed(outcome) == ["C3"], made.lines_of(outcome, "C3")


@pytest.mark.parametrize("listed", [1.0, 0.0], ids=["common given names", "no name on the list"])
@pytest.mark.parametrize("column, written", [
    (10, "seen {given} {family}"), (10, "{family}, {given} again"), (10, "told by {given} {family}, room 4"), (9, "{given} {family}"),
    (10, "see chart {chart}"),
])
def test_a_name_or_a_number_moved_to_another_column_is_refused(
    tmp_path: pathlib.Path, column: int, written: str, listed: float
) -> None:
    """One real patient's whole name, or chart number, in a remark or a clinic of the twin, where the real remarks and clinics name nobody: C4 seeks the whole names and numbers of the columns that hold them in every column of words. 0.1.0 let every one pass, and so did a check that held each column to its own real values."""
    clinics = ["north clinic", "south clinic", "Anna Berg"]
    real = made.with_names(made.operations(1, "P"), 1, listed, clinics)
    twin = made.with_names(made.operations(2, "T"), 2, 0.0, clinics)
    for at, row in enumerate(twin):
        # ...the twin's own names and numbers are made up.
        row[7:9] = [f"Vor{at} Tam", f"9{at:07d}"]
    real[7][7] = real[7][7] if not listed else f"Dr. {real[7][7]}"
    assert made.failed(made.checked(tmp_path, made.NAMED_HEAD, real, twin, made.NAMED_ANSWERS)) == []
    given, family = real[7][7].replace("Dr. ", "").split()
    twin[41][column] = written.format(given=given, family=family, chart=real[7][8])
    outcome = made.checked(tmp_path, made.NAMED_HEAD, real, twin, made.NAMED_ANSWERS)
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")
    said = "1 different whole numbers of the twin stand" if "{chart}" in written else "1 twin cells hold a person's whole name"
    assert f"Text column {made.NAMED_HEAD[column]}: {said} " in made.lines_of(outcome, "C4")


@pytest.mark.parametrize(("letters", "copied"), [(False, 1), (True, 1), (False, 12)], ids=["numbers", "seven characters", "twelve of a row of numbers"])
def test_a_chart_number_among_codes_is_refused(tmp_path: pathlib.Path, letters: bool, copied: int) -> None:
    """One patient's chart number typed once where a code of the same length belongs, and copied by the twin: no shape tells it from a code, but it stands in the column of the chart numbers.
    So are twelve of them where the numbers run in a row: that a met number's neighbours are patients' too is no sign of chance. C4."""
    rng = random.Random(31)
    codes = ["".join(rng.choice(some) for some in ("0", "BCDFGHJK", "BDHNQRST", "0123456789", "0ABCD", "0123456789", "XYZ"))
             if letters else f"{rng.randrange(10**6, 10**7)}" for _ in range(100)]
    head = made.OPERATIONS_HEAD + ["chart_no", "supply"]
    real = [row + [f"{rng.randrange(10**6, 10**7) if copied == 1 else 4 * 10**6 + at}", rng.choice(codes)] for at, row in enumerate(made.operations(1, "P"))]
    twin = [row + [f"9{at:07d}", rng.choice(codes)] for at, row in enumerate(made.operations(2, "T"))]
    typed = range(17, 17 + 200 * copied, 200)
    for at in typed:
        real[at][8] = real[at][7]
    answers = {**made.ANSWERS["operations"], "chart_no": "identifier", "supply": "code"}
    assert made.failed(made.checked(tmp_path, head, real, twin, answers)) == []
    for at in typed:
        twin[at + 24][8] = real[at][7]
    outcome = made.checked(tmp_path, head, real, twin, answers)
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("common", [False, True], ids=["beside nothing", "beside the usual five"])
@pytest.mark.parametrize("shared", [False, True], ids=["codes of one patient", "codes others hold too"])
def test_one_own_list_in_a_column_that_counts_is_refused(tmp_path: pathlib.Path, common: bool, shared: bool) -> None:
    """999 patients have the codes 1 to 5 in turn, and one a list of twenty others, or of all: that the column counts for the rest frees no list that does not. C3."""
    head = ["patient_no", "code", "seen_at"]
    own = (["1", "2", "3", "4", "5"] if common else []) + [f"{at}" for at in range(100, 120)]
    rng = random.Random(12)
    sides: "list[made.Rows]" = []
    for prefix in ("P", "T"):
        lists = [["1", "2", "3", "4", "5"] + ([f"{rng.randrange(100, 120)}"] if shared and person < 60 else []) for person in range(999)] + [own]
        sides += [[[f"{prefix}{person:05d}", said, made.stamp(rng)] for person in range(1000) for said in (lists[person] * 5)[:25]]]
    real, twin = sides
    usual = [row if row[0] != "T00999" else [row[0], f"{at % 5 + 1}", row[2]] for at, row in enumerate(twin)]
    assert made.failed(made.checked(tmp_path, head, real, usual, {"code": "code"})) == []
    outcome = made.checked(tmp_path, head, real, twin, {"code": "code"})
    assert made.failed(outcome) == ["C3"], made.lines_of(outcome, "C3")


CARED_HEAD = ["patient_no", "patient_name", "chart_no", "carer_name", "carer_no", "remark", "medicine", "seen_at"]
CARED_ANSWERS = {"patient_no": "identifier", "patient_name": "identifier", "chart_no": "identifier", "carer_name": "identifier",
                 "carer_no": "identifier", "remark": "no", "medicine": "code"}


def _cared_for(seed: int, first: int, letters: str) -> made.Rows:
    """Twenty rows a patient of 1,000: a name of two to five words and a chart number, a carer's, a remark and a medicine's number; five patients have the medicine 100010."""
    rng = random.Random(seed)
    some = ["".join(rng.choice(letters) for _ in range(6)).capitalize() for _ in range(400)]
    out: made.Rows = []
    for person in range(1000):
        name = f"{some[person % 400]} {some[(7 * person + person // 400) % 400]}"
        if person % 10 == 3:
            name = f"{some[person % 400]} {some[(3 * person) % 400]} {some[person // 10]} de la {some[(11 * person) % 400]}"
        carer = f"{some[(5 * person + 1) % 400]} van {some[(9 * person + 2) % 400]}"
        for _ in range(20):
            drug = "100010" if 40 <= person < 45 and rng.random() < 0.2 else f"{300000 + rng.randrange(20)}"
            out += [[f"{first + person}", name, f"{first + 5 * 10**6 + 13 * person}", carer, f"{first + 7 * 10**6 + 11 * person}",
                     rng.choice(("clear", "stable", "slept well")), drug, made.stamp(rng)]]
    return out


@pytest.mark.parametrize("column, written", [
    (3, "{name}"), (3, "{chart}"), (4, "{chart}"), (5, "seen {name}"), (5, "{family}, {given} again"), (0, "{chart}"),
], ids=["a name as a carer's", "a chart number as a carer's name", "as a carer's number", "in a remark", "family name first", "as a patient's number"])
def test_a_long_name_or_a_number_in_any_other_column_is_refused(tmp_path: pathlib.Path, column: int, written: str) -> None:
    """One patient's name of six words, or their chart number, in one cell of the twin: among the carers' names and numbers, in a remark, or as a patient's number. C4. The twin that keeps the rare medicine 100010, which is also the number of a patient, passes."""
    real, twin = _cared_for(1, 100000, "bcdaeiou"), _cared_for(2, 900000, "fghkaeio")
    assert made.failed(made.checked(tmp_path, CARED_HEAD, real, twin, CARED_ANSWERS)) == []
    one = real[20 * 13]
    assert len(one[1].split()) == 6
    rows = range(4000, 4020) if column == 0 else (4000,)
    for row in rows:
        words = one[1].split()
        twin[row][column] = written.format(name=one[1], chart=one[2], given=" ".join(words[:3]), family=" ".join(words[3:]))
    outcome = made.checked(tmp_path, CARED_HEAD, real, twin, CARED_ANSWERS)
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


def test_a_patient_s_number_on_their_own_rows_alone_is_no_code(tmp_path: pathlib.Path) -> None:
    """The number of patient 100500 typed once as a medicine on that patient's row, and copied by the twin: nobody else holds it, so it is no medicine's. C4."""
    real, twin = _cared_for(1, 100000, "bcdaeiou"), _cared_for(2, 900000, "fghkaeio")
    real[20 * 500][6] = twin[4000][6] = "100500"
    outcome = made.checked(tmp_path, CARED_HEAD, real, twin, CARED_ANSWERS)
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


# ...among numbers, dates and times every text of a few is theirs; in a short list, whose rare labels may be ordinary words, what says something of a person.
@pytest.mark.parametrize("column, typed", [
    (column, typed) for column in ("given_on", "dose", "given_at", "status") for typed in (
        "{name}", "see {number}", "held, call 319-555-0142", "daughter Maria Brisk called", "bed 4 Smith", "hemolyzed",
    )[: 4 if column == "status" else 6]
] + [("given_on", "3195550142"), ("given_at", "3195550142"), ("given_at", "1934-03-17"), ("given_at", "Mar 20 1937"), ("dose", "*1234567*"), ("status", "1234567 chart")])
def test_a_text_of_one_patient_among_numbers_dates_times_or_labels_is_refused(tmp_path: pathlib.Path, column: str, typed: str) -> None:
    """One cell of the twin's dose, of its day, of its hour, or of a short list nobody answered about: a real patient's name, their chart number behind a word (which is somebody else's dose too), or what one real cell of that column holds, a telephone, a relative, a bed, an ordinary word. C4, and the line names the column. 0.1.0 wrote such cells and let every one pass."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    at = made.INFUSIONS_HEAD.index(column)
    real[2001][3] = real[40][0]
    text = typed.format(name=real[40][1], number=real[40][0])
    if "{" not in typed:
        real[17][at] = text
    twin[33][at] = text
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")
    assert any(f"olumn {column}" in line and ": 1 " in line for line in made.lines_of(outcome, "C4").splitlines())
    assert outcome.noted == (column,)


@pytest.mark.parametrize("typed", ["bed 4 Smith", "hemolyzed"])
@pytest.mark.parametrize("way", sorted(made.WRITINGS))
def test_however_a_column_writes_its_numbers_a_text_of_one_patient_is_refused(tmp_path: pathlib.Path, way: str, typed: str) -> None:
    """The amounts written beside a unit, two a cell (`120/75`), with a comma, as money, with a percent sign, as a time of the day, or beside words many write: the perfect twin passes, and with one real patient's bed and name, or their ordinary word, copied it fails C4, whose line names the column. Red with such a column read as a list of labels."""
    real, twin = made.written(made.infusions(1, 100000, "bcdaeiou"), way), made.written(made.infusions(2, 900000, "fghkaeio"), way, 6)
    assert made.failed(made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)) == []
    real[17][3] = twin[33][3] = typed
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == ["C4"] and outcome.noted == ("dose",), made.lines_of(outcome, "C4")
    assert ": 1 twin cells hold a text that 1 to 10 real people have" in made.lines_of(outcome, "C4")


def test_an_age_past_89_beside_its_unit_is_refused(tmp_path: pathlib.Path) -> None:
    """A column of ages written `41 years`, under a name that says no age; one real patient is `95 years` old and one of the twin too. C4, though so the column writes all its values; ages up to 89 pass. Red with the column's own form never looked into."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    for rows in (real, twin):
        for at, row in enumerate(rows):
            row[3] = f"{20 + at // 4 % 70} years"
    assert made.failed(made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)) == []
    real[16][3] = twin[32][3] = "95 years"
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == ["C4"] and outcome.noted == ("dose",)


def test_a_name_out_of_a_note_among_numbers_is_refused_in_other_words(tmp_path: pathlib.Path) -> None:
    """One real dose reads `daughter Maria Brisk called`; the twin holds `Maria Brisk phoned` among its days' amounts. C4: no cell is copied, and one holds a name out of a real one. Red with the names of a note not sought."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    real[17][3], twin[33][3] = "daughter Maria Brisk called", "Maria Brisk phoned"
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == ["C4"] and outcome.noted == ("dose",)
    assert ": 0 twin cells hold a text that 1 to 10 real people have, and 1 a name or a number out of one" in made.lines_of(outcome, "C4")


def test_a_twin_as_version_0_1_0_wrote_it_is_refused(tmp_path: pathlib.Path) -> None:
    """Version 0.1.0 dealt a column of few different numbers back spelling by spelling, whoever wrote them, and its check let the twin leave: here is such a twin of an invented table of falls, with two remarks of one patient each and a third patient's on every one of their thirteen days. C4 counts all fifteen cells and names the column; with `text-1` in their place the same twin passes."""
    real, twin = made.falls(), made.falls_dealt_back()
    assert sum(1 for row in twin if row[1] in made.FALLS_REMARKS) == 15
    outcome = made.checked(tmp_path, made.FALLS_HEAD, real, twin, {"falls": "measurement"})
    assert made.failed(outcome) == ["C4"] and outcome.noted == ("falls",)
    assert "Column falls, the texts among its numbers: 15 twin cells hold a text" in made.lines_of(outcome, "C4")
    mended = [[row[0], "text-1" if row[1] in made.FALLS_REMARKS else row[1]] for row in twin]
    assert made.failed(made.checked(tmp_path, made.FALLS_HEAD, real, mended, {"falls": "measurement"})) == []


DETAILS_IN_SHARED_WORDS = (
    "call 319-555-01{0}", "319 555 01{0}", "319-555-01{0}", "+131955501{0}", "31955501{0} daughter", "12345{0} chart", "123 45 67{0}",
    "192.0.2.{0}", "3/{0}/2022", "approx 3/{0}/2022", "drawn Mar {0} 2021", "9{0} years", "age 9{0}",
    "chart 1{0}", "#{0}", "room 12{0}", "ref: 902{0}", "abc12{0}", "called to RN 08{0}", "3/20{0}", "14.03.20{0}", "555-01{0}", "52240-12{0}",
)


def test_what_says_who_among_numbers_is_refused_though_many_write_so(tmp_path: pathlib.Path) -> None:
    """Twelve patients of the real table have each their own telephone, record number, network address, day or age past 89 among the amounts, all written in the same words; one of each is copied. Every one is counted, though eleven others write such words. Red with a text judged by its words alone, and with any one word behind a long number read as its unit."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    for place, words in enumerate(DETAILS_IN_SHARED_WORDS):
        for at in range(12):
            real[4 * (12 * place + at)][3] = words.format(10 + at if "9{0}" not in words else at % 9)
        twin[8 * place][3] = real[4 * (12 * place)][3]
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == ["C4"]
    assert f"numbers: {len(DETAILS_IN_SHARED_WORDS)} twin cells hold a text" in made.lines_of(outcome, "C4"), made.lines_of(outcome, "C4")


def test_a_telephone_typed_as_one_number_is_refused_however_often_a_patient_has_it(tmp_path: pathlib.Path) -> None:
    """One patient's `+13195550112` on twelve days among the amounts, which the description reads as a number, and among the days ten figures of twelve patients, each their own: one of each in the twin is refused. Red with the rows counted for the people, and with a long number among dates read as an amount."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    for at in range(12):
        real[at][0], real[at][3] = real[0][0], "+13195550112"
        real[80 + 4 * at][2] = f"31955501{10 + at}"
    assert made.failed(made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)) == []
    twin[40][3], twin[80][2] = real[0][3], real[80][2]
    outcome = made.checked(tmp_path, made.INFUSIONS_HEAD, real, twin)
    assert made.failed(outcome) == ["C4"]
    told = made.lines_of(outcome, "C4")
    assert "numbers: 1 twin cells hold a text" in told and "dates: 1 twin cells hold a text" in told, told


@pytest.mark.parametrize("column", ["dose", "status", "asked", "remark"])
@pytest.mark.parametrize("held, told", [
    ("send results to maria.brisk@site.org", "send results to maria.brisk@site.org"),
    ("send results to maria.brisk@site.org", "asked MARIA.BRISK@site.org again"),
    ("photos at https://www.site.org/brisk", "photos at https://www.site.org/brisk"),
    ("number 123-45-6789 on file", "number 123-45-6789 on file"),
    ("number 123-45-6789 on file", "gave 123-45-6789 twice"),
])
def test_an_address_or_a_social_security_number_in_words_is_refused(tmp_path: pathlib.Path, column: str, held: str, told: str) -> None:
    """One real cell with an e-mail address, a web address or a social security number in its words, and a twin's cell that holds it, in the same words or in others: among the amounts, in a short list nobody answered about, in one answered `no`, in a remark. C4; 0.1.0 let every one pass, and a telephone in a remark alone refused. In the list answered `no` a web address is a catalogue's own, and passes."""
    real, twin = made.asked_infusions(1, 100000, "bcdaeiou"), made.asked_infusions(2, 900000, "fghkaeio")
    at = made.ASKED_HEAD.index(column)
    real[17][at], twin[33][at] = held, told
    outcome = made.checked(tmp_path, made.ASKED_HEAD, real, twin, {"asked": "no"})
    refused = [] if column == "asked" and "www" in held else ["C4"]
    assert made.failed(outcome) == refused, made.lines_of(outcome, "C4")
    assert ("1 twin cells hold an e-mail address" in made.lines_of(outcome, "C4")) == bool(refused), made.lines_of(outcome, "C4")


def test_addresses_that_differ_by_their_figures_are_refused_though_many_write_so(tmp_path: pathlib.Path) -> None:
    """Twelve patients of the real table with an address of their own among the amounts, `ward10@site.org` to `ward21@site.org`: one in the twin is refused, though eleven others write the same letters. C4."""
    real, twin = made.asked_infusions(1, 100000, "bcdaeiou"), made.asked_infusions(2, 900000, "fghkaeio")
    for at in range(12):
        real[4 * at][3] = f"ward{10 + at}@site.org"
    twin[33][3] = real[0][3]
    outcome = made.checked(tmp_path, made.ASKED_HEAD, real, twin, {"asked": "no"})
    assert made.failed(outcome) == ["C4"] and "1 twin cells hold an e-mail address" in made.lines_of(outcome, "C4")


@pytest.mark.parametrize("name", ["zip_code", "visit_key"])
def test_what_no_saved_answer_frees_no_typed_one_does(tmp_path: pathlib.Path, name: str) -> None:
    """`--not-identifier zip_code`, typed with the checks: it frees postal codes no more than the saved answer does, nor a key each patient holds alone. C4; 0.1.0 let both pass."""
    rng = random.Random(9)
    held = [f"{rng.randrange(10000, 99999)}" for _ in range(300)] if name == "zip_code" else [f"{7 * at + 40211}" for at in range(2600)]
    real = _beside(made.operations(1, "P"), [held[at % len(held)] for at in range(2600)])
    twin = _beside(made.operations(2, "T"), [held[at % len(held)] for at in range(2600)])
    paths = [made.write(tmp_path / f"{which}.csv", made.OPERATIONS_HEAD + [name], rows) for which, rows in (("real", real), ("twin", twin))]
    outcome = twin_checks.run_checks(*paths, person="patient_no", not_identifiers=(name, "operation"), small_tables_refused=False)
    assert f"Identifier column {name}: 2600 twin cells equal a real one." in made.lines_of(outcome, "C4")


def test_a_day_typed_among_a_maker_s_names_is_refused(tmp_path: pathlib.Path) -> None:
    """Where a medicine's number has several names, `1/2-inch Barium Oxide` is a name with a fraction in it, which several patients hold, and `seen again 3/4` a day somebody typed for one. C4, 0.1.0 too."""
    real = made.makers(1, "P")
    twin = made.without_lone_names(made.makers(2, "T"), real)
    real[17][2] = "seen again 3/4"
    assert made.failed(made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])) == []
    twin[41][2] = "seen again 3/4"
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


def _remarks(rows: made.Rows, seed: int, listed: float = 0.9) -> "list[str]":
    """A remark a row: most of a short list, one in twelve naming a relative, a telephone or a day."""
    rng = random.Random(seed)
    plain = ["no complaints", "slept well", "walked with help", "asked for water", "family visited", "ate half of lunch"]
    out = []
    for _ in rows:
        given, family = made.person_name(rng, listed)
        out += [rng.choice(plain) if rng.random() > 1 / 12 else rng.choice((
            f"daughter {given} {family} was told", f"ring 319-555-{rng.randrange(10**4):04d} at night",
            f"fell at home {rng.randint(1, 12)}/{rng.randint(13, 28)}, no harm"))]
    return out


@pytest.mark.parametrize("kind", ["signs", "medicines"])
def test_details_in_remarks_answered_no_are_refused(tmp_path: pathlib.Path, kind: str) -> None:
    """Remarks answered that they name no person: five real ones, with a relative, a telephone or a day, stand in the twin, one in 600 rows. Every sentence many patients share passes; a column of codes beside them (medicines) frees no day, for no code has its one remark. C4, 0.1.0 too."""
    make, head = made.KINDS[kind]
    real, twin = make(1, "P"), make(2, "T")
    real = _beside(real, _remarks(real, 21))
    plain = [text for text in _remarks(twin, 22) if not any("0" <= letter <= "9" for letter in text) and "daughter" not in text]
    twin = _beside(twin, (plain + plain)[: len(twin)])
    answers = {**made.ANSWERS[kind], "remark": "no"}
    assert made.failed(made.checked(tmp_path, head + ["remark"], real, twin, answers)) == []
    for at, word in enumerate(("at home", "at home", "daughter", "daughter", "ring")):
        twin[at * 70][-1] = [row[-1] for row in real if word in row[-1]][at]
    outcome = made.checked(tmp_path, head + ["remark"], real, twin, answers)
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


# -- dates and ages ----------------------------------------------------------


def test_real_stamps_are_refused(tmp_path: pathlib.Path) -> None:
    """One twin stamp in 50 is a real patient's, to the minute. C4, 0.1.0 too."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    for at in range(0, len(twin), 50):
        twin[at][-1] = real[at][-1]
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


def test_real_dates_of_death_are_refused(tmp_path: pathlib.Path) -> None:
    """The table whose dates one split says nothing of (`test_dates_of_few_people_are_not_judged_by_one_split`): one twin patient's date of death in three is a real one's, on every row of theirs. C4 refuses each of five such twins, and with half of the dates copied where the split did meet. 0.1.0 too."""
    for real_seed, one_in in ((2, 3), (1, 2)):
        real = made.death_days(real_seed, "P")
        days = sorted({row[0]: row[3] for row in real if row[3]}.values())
        for seed in range(100, 105):
            rng = random.Random(seed)
            twin = made.death_days(seed, "T")
            copied = {name: rng.choice(days) for name in sorted({row[0] for row in twin if row[3]})[::one_in]}
            twin = [row[:3] + [copied.get(row[0], row[3])] for row in twin]
            outcome = made.checked(tmp_path, made.DEATH_HEAD, real, twin)
            assert "C4" in made.failed(outcome), made.lines_of(outcome, "C4")


def test_real_texts_with_their_dates_are_refused(tmp_path: pathlib.Path) -> None:
    """Twenty real lines with the day they were placed, among the twin's own: more than its dates meet by chance, moved by some weeks. C4, 0.1.0 too."""
    real, twin = made.lines(1, "P"), made.lines(2, "T")
    held = [row[1] for row in real if "placed" in row[1]]
    for at in range(20):
        twin[at * 130][1] = held[at * 5]
    outcome = made.checked(tmp_path, made.LINES_HEAD, real, twin, made.ANSWERS["lines"])
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


def test_one_real_text_with_its_date_is_refused(tmp_path: pathlib.Path) -> None:
    """One remark with a day, typed among the names of medicines, stands in the twin: no moved date meets a real text, so none is allowed. C4, 0.1.0 too."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    real[17][2] = "given late on 03/14/2031, asked twice"
    twin[41][2] = "Given late on 3/14/2031, asked twice"
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


def test_the_weekly_texts_of_one_real_patient_are_refused(tmp_path: pathlib.Path) -> None:
    """Forty patients' dressings are changed once a week and the day stands in the text, among the lines of the others. One real patient's eight texts, under a new number: moved by a week each meets its neighbour, the same patient's own, which is no chance, and the lines everybody has, which a twin meets by chance, hide no words that are one patient's. C4, 0.1.0 too, and C3, for the eight texts together are a whole list nobody else comes near. Red here with every moved text counted, or with all texts counted together."""
    rng = random.Random(14)

    def weekly(prefix: str) -> made.Rows:
        rows = made.lines(1 if prefix == "P" else 2, prefix)
        for person in range(900, 940):
            first, depth = rng.randrange(900), rng.randint(2, 60)
            for at in range(first, first + 56, 7):
                day = f"{at % 336 // 28 + 1:02d}/{at % 28 + 1:02d}/{2031 + at // 336}"
                rows += [[f"{prefix}{person:05d}", f"dressing of {depth} mm changed {day}", f"{rng.gauss(14, 4):.1f}", made.stamp(rng)]]
        return rows

    real, twin = weekly("P"), weekly("T")
    assert made.failed(made.checked(tmp_path, made.LINES_HEAD, real, twin, made.ANSWERS["lines"])) == []
    twin += [["T99999", row[1], f"{rng.gauss(14, 4):.1f}", made.stamp(rng)] for row in real if row[0] == "P00907"]
    outcome = made.checked(tmp_path, made.LINES_HEAD, real, twin, made.ANSWERS["lines"])
    assert made.failed(outcome) == ["C3", "C4"], made.lines_of(outcome, "C4")
    assert "values of line or more: 1 of the twin's patients hold a list that is a few real people's own" in made.lines_of(outcome, "C3")


def test_a_real_person_s_rare_combination_on_many_rows_is_refused(tmp_path: pathlib.Path) -> None:
    """Signs beside five facts of the patient: one twin patient in fifteen holds a real one's age, gender, ward, insurer and language. C5 counts people; 0.1.0 counted rows, found none of these combinations on one row alone, and let it pass."""
    head = made.SIGNS_HEAD + made.FACTS_HEAD
    real, twin = made.with_facts(made.signs(1, "P"), 31), made.with_facts(made.signs(2, "T"), 32)
    assert made.failed(made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])) == []
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    twin = [row[:4] + (facts[names[int(row[0][1:])]] if int(row[0][1:]) % 15 == 0 else row[4:]) for row in twin]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


@pytest.mark.parametrize("copied", ["one in twenty a real one's", "one real one's sixty times"])
def test_real_facts_are_refused_in_a_twin_without_the_rare_levels(tmp_path: pathlib.Path, copied: str) -> None:
    """The twin whose patients are more alike than the real ones (`test_a_twin_without_the_rare_levels_meets_real_people_more_often`): one patient in twenty holds a real one's age, gender, ward and insurer; or a single real one's stand on sixty, which make the twin's patients alike and earn it nothing. C5; 0.1.0 let it pass."""
    head = made.SIGNS_HEAD + made.TAILS_HEAD
    real = made.with_tails(made.signs(1, "P", 2000), 41)
    twin = made.with_tails(made.signs(50, "T", 2000), 350, real)
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    held = [tuple(facts[name]) for name in names]
    alone = next(at for at in range(len(held)) if held.count(held[at]) == 1)
    one_in = 20 if copied.startswith("one in twenty") else 33
    twin = [row[:4] + (facts[names[int(row[0][1:]) if one_in == 20 else alone]] if int(row[0][1:]) % one_in == 0 else row[4:]) for row in twin]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


@pytest.mark.parametrize("leak", ["one real child's facts on sixty", "one in thirty a real child's, the ward and insurer too"])
def test_real_facts_are_refused_in_a_twin_that_mixes_them_freely(tmp_path: pathlib.Path, leak: str) -> None:
    """The twin that passes though it writes the feeding without the age (`test_a_twin_that_mixes_the_facts_more_freely_copies_nobody`): one real child's rare facts on sixty of its children are far above what its own facts make; one child in thirty with a real one's, beside a ward and an insurer most of which are rare, are combinations its own facts hardly make. C5 refuses both. Red here on the first without the third question of `_mixed_freely`, on the second without the first two."""
    many = leak.startswith("one real child")
    head = made.SIGNS_HEAD + ([] if many else made.TAILS_HEAD) + made.FEEDING_HEAD[:2] + ([] if not many else made.FEEDING_HEAD[2:])

    def table(seed: int, prefix: str, freely: bool) -> made.Rows:
        rows = made.few_rows(made.signs(seed, prefix, 3000))
        rows = rows if many else made.with_tails(rows, seed + 600)
        rows = made.with_feeding(rows, seed + 300, freely)
        return rows if many else [row[:-1] for row in rows]

    real, twin = table(1, "P", False), table(50, "T", True)
    assert "C5" not in made.failed(made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"]))
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    held = [tuple(facts[name]) for name in names]
    alone = next(at for at in range(len(held)) if held.count(held[at]) == 1)
    one_in = 50 if many else 30
    twin = [row[:4] + (facts[names[alone if many else int(row[0][1:])]] if int(row[0][1:]) % one_in == 0 else row[4:]) for row in twin]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


def test_a_twin_of_real_children_s_facts_once_each_is_refused(tmp_path: pathlib.Path) -> None:
    """Every child of the twin has one real child's age, feeding and gender. No such combination stands on more children than common facts make, so only one thing tells: the twin holds none that nobody had, where another sample does."""
    head = made.SIGNS_HEAD + made.FEEDING_HEAD
    real = made.with_feeding(made.few_rows(made.signs(1, "P", 3000)), 41, months=36, odd=0.03)
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    others = made.few_rows(made.signs(50, "T", 3000))
    another = made.checked(tmp_path, head, real, made.with_feeding(others, 341, months=36, odd=0.03), made.ANSWERS["signs"])
    assert made.failed(another) == [], made.lines_of(another, "C5")
    outcome = made.checked(tmp_path, head, real, [row + facts[names[int(row[0][1:])]] for row in others], made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


@pytest.mark.parametrize("others", ["another sample's", "real ones, once each"])
def test_one_child_s_facts_are_not_hidden_by_the_few_who_are_mixed(tmp_path: pathlib.Path, others: str) -> None:
    """One child in twenty of the twin has the age, the feeding and the gender mixed freely, and sixty of 3,000 have those of one real child whom no other real one is like. The mixing explained the sixty as long as it was not asked how much is mixed (outside reading H): facts dealt apart give many children such a combination. Red here with `_above_the_mixing` left out and all together allowed what facts dealt apart make."""
    head = made.SIGNS_HEAD + made.FEEDING_HEAD
    real = made.with_feeding(made.few_rows(made.signs(1, "P", 3000)), 41, months=36, odd=0.03)
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    held = [tuple(facts[name]) for name in names]
    alone = facts[names[next(at for at in range(len(held)) if held.count(held[at]) == 1)]]
    rows = made.few_rows(made.signs(50, "T", 3000))
    kept = {row[0]: row[4:] for row in made.with_feeding(rows, 341, months=36, odd=0.03)}
    if others.startswith("real"):
        kept = {name: facts[names[int(name[1:])]] for name in kept}
    mixed = {row[0]: row[4:] for row in made.with_feeding(rows, 342, True, months=36)}
    good = [row + (mixed if int(row[0][1:]) % 20 == 3 else kept)[row[0]] for row in rows]
    if not others.startswith("real"):
        outcome = made.checked(tmp_path, head, real, good, made.ANSWERS["signs"])
        assert made.failed(outcome) == [], made.lines_of(outcome, "C5")
    twin = [row[:4] + (alone if int(row[0][1:]) % 50 == 7 else row[4:]) for row in good]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


def test_forty_children_s_facts_on_five_each_are_refused_though_no_one_s_stand_out(tmp_path: pathlib.Path) -> None:
    """One child in twenty mixed freely, and 200 of the twin's 3,000 with the facts of forty real ones, each on five: chance and that much mixing give any ONE of them five, and together they are too many. C5. Red here with the first of the three questions of `_mixed_freely` left out."""
    head = made.SIGNS_HEAD + made.FEEDING_HEAD
    real = made.with_feeding(made.few_rows(made.signs(1, "P", 3000)), 41, months=36, odd=0.03)
    held = [tuple(facts) for facts in {row[0]: row[4:] for row in real}.values()]
    alone = sorted(facts for facts in set(held) if held.count(facts) == 1)[:40]
    rows = made.few_rows(made.signs(50, "T", 3000))
    kept = {row[0]: row[4:] for row in made.with_feeding(rows, 341, months=36, odd=0.03)}
    mixed = {row[0]: row[4:] for row in made.with_feeding(rows, 342, True, months=36)}
    good = [row + (mixed if int(row[0][1:]) % 20 == 3 else kept)[row[0]] for row in rows]
    copied = {name: alone[at // 5] for at, name in enumerate(sorted(kept)[7::13][: 5 * len(alone)])}
    assert len(alone) == 40 and len(copied) == 200
    twin = [row[:4] + list(copied[row[0]]) if row[0] in copied else row for row in good]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


def test_children_of_rare_wards_are_counted_alone_in_a_twin_that_mixes_freely(tmp_path: pathlib.Path) -> None:
    """A twin that writes the feeding without the age, and one child in fifty of a ward few are in: it passes, and is refused where one child in thirty has the facts of a real one of such a ward. Among all it meets by its mixing they are few; its own facts, dealt apart, would make none of them. C5. Red here with the second of the three questions of `_mixed_freely` left out."""
    head = made.SIGNS_HEAD + made.FEEDING_HEAD + ["ward"]

    def table(seed: int, prefix: str, freely: bool) -> made.Rows:
        rng = random.Random(seed + 900)
        rows = made.with_feeding(made.few_rows(made.signs(seed, prefix, 3000), 2), seed + 300, freely)
        ward: "dict[str, str]" = {}
        for row in rows:
            if row[0] not in ward:
                ward[row[0]] = f"ward {rng.randrange(60)}" if rng.random() < 0.02 else "north"
        return [row + [ward[row[0]]] for row in rows]

    real, twin = table(1, "P", False), table(50, "T", True)
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C5")
    facts = {row[0]: row[4:] for row in real}
    few = sorted(name for name in facts if facts[name][-1] != "north")
    twin = [row[:4] + (facts[few[int(row[0][1:]) // 30 % len(few)]] if int(row[0][1:]) % 30 == 7 else row[4:]) for row in twin]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


def test_one_person_s_facts_on_sixty_are_refused_where_each_has_one_row(tmp_path: pathlib.Path) -> None:
    """20,000 people of one row each, their feeding tied to their age, and a second sample of them: the combinations common facts make by chance do not cover sixty of the twin's with those of one real person (outside reading H). Red here as the test above."""
    head = ["patient_no", *made.FEEDING_HEAD, "weight"]

    def people(seed: int, prefix: str) -> made.Rows:
        rng = random.Random(seed)
        rows = made.with_feeding([[f"{prefix}{person:05d}"] for person in range(20000)], seed + 300, months=72)
        return [row + [f"{rng.gauss(12, 3):.2f}"] for row in rows]

    real, twin = people(1, "P"), people(50, "T")
    outcome = made.checked(tmp_path, head, real, twin)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C5")
    held = [tuple(row[1:4]) for row in real]
    alone = next(at for at in range(len(held)) if held.count(held[at]) == 1)
    twin = [row[:1] + (real[alone][1:4] if at % 333 == 5 else row[1:4]) + row[4:] for at, row in enumerate(twin)]
    outcome = made.checked(tmp_path, head, real, twin)
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


def _clinic(seed: int) -> "tuple[made.Rows, made.Rows, dict[str, list[list[str]]]]":
    """A clinic of `check_tables.accesses`, the twin that writes 42 for everybody younger than 49 and passes (`test_the_youngest_patients_written_as_one_age_are_copies_of_nobody`), and each real patient's facts, visit by visit."""
    real, twin = made.accesses(seed, 100000), made.accesses(seed + 100, 900000, together=42)
    facts: "dict[str, list[list[str]]]" = {}
    for row in real:
        facts.setdefault(row[0], []).append(row[1:4])
    return real, twin, facts


@pytest.mark.parametrize("many", [45, 60])
def test_one_of_the_youngest_patients_facts_on_many_are_refused(tmp_path: pathlib.Path, many: int) -> None:
    """Three patients younger than 49, each a man with a fistula, as half of the others of these ages are, and the only one with his age beside that: one's facts on so many of the twin's people are refused. The youngest real patients are read as of the age that stands in their place in the twin, the copied one, and half of them share his other facts; but where every one of the twin's of that age does, no such half is there. C5. Red here with the copies taken for a count of their own (`_most_uncopied`)."""
    real, twin, facts = _clinic(3)
    young = [person for person in made.of_their_own(real, 3) if int(facts[person][0][0]) < 49 and all(visit[1:] == ["M", "fistula"] for visit in facts[person])]
    assert len(young) >= 3
    for person in young[:3]:
        outcome = made.checked(tmp_path, made.ACCESS_HEAD, real, made.with_one_s_facts(twin, real, person, many, 3, 3), {"patient_no": "identifier"})
        assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


@pytest.mark.parametrize("age", ["the patient's", "the twin's"])
def test_a_young_patient_s_rare_fact_on_many_is_refused_under_either_age(tmp_path: pathlib.Path, age: str) -> None:
    """The same clinic with a fourth fact: 33 of its patients are treated at home, four of them younger than 49. One's facts on forty-five of the twin's people are refused, with the age they have and with the 42 the twin writes for everybody of these ages. C5. Red here on the second with only those combinations asked that the real table writes."""
    def placed(rows: made.Rows, seed: int) -> made.Rows:
        rng = random.Random(seed)
        home = _each(rows, lambda: "home" if rng.random() < 0.02 else "centre")
        return [row[:4] + [place] + row[4:] for row, place in zip(rows, home)]

    real, twin, facts = _clinic(2)
    real, twin = placed(real, 9), placed(twin, 10)
    head = made.ACCESS_HEAD[:4] + ["treated", "pressure"]
    outcome = made.checked(tmp_path, head, real, twin, {"patient_no": "identifier"})
    assert made.failed(outcome) == [], made.lines_of(outcome, "C5")
    one = next(row[0] for row in real if row[4] == "home" and int(row[1]) < 49)
    source = [[row[0], "42", *row[2:]] if age == "the twin's" else row for row in real]
    outcome = made.checked(tmp_path, head, real, made.with_one_s_facts(twin, source, one, 45, 2, 4), {"patient_no": "identifier"})
    assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


def test_a_copied_patient_s_own_visits_are_nobody_beside_them(tmp_path: pathlib.Path) -> None:
    """One patient seen with a fistula and with a catheter, on sixty of the twin's people: each of the two combinations has the other beside it, on the same sixty people. C5. Red here with a person's other rows counted among those who hold every fact of a combination but one (`_by_others`)."""
    real, twin, facts = _clinic(1)
    changed = [person for person in made.of_their_own(real, 3) if facts[person][0] != facts[person][2]]
    for person in changed[:2]:
        outcome = made.checked(tmp_path, made.ACCESS_HEAD, real, made.with_one_s_facts(twin, real, person, 60, 1, 3), {"patient_no": "identifier"})
        assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


def test_one_patient_s_facts_with_the_gender_drawn_anew_are_refused(tmp_path: pathlib.Path) -> None:
    """One young patient's facts on 120 of the twin's people, the gender of each drawn anew: women stand beside the men, but nobody of that age with another access. C5. Red here with the real ages that the twin writes nowhere left as they are, or read as the nearest one it writes (`_as_the_twin_writes`)."""
    real, twin, facts = _clinic(2)
    young = [person for person in made.of_their_own(real, 3) if int(facts[person][0][0]) < 49]
    for person in young[:2]:
        rng = random.Random(2)
        copied = made.with_one_s_facts(twin, real, person, 120, 2, 3)
        anew = _each(copied, lambda: rng.choice("FM"))
        copied = [row[:2] + [gender] + row[3:] if row[1] == facts[person][0][0] else row for row, gender in zip(copied, anew)]
        outcome = made.checked(tmp_path, made.ACCESS_HEAD, real, copied, {"patient_no": "identifier"})
        assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


@pytest.mark.parametrize("facts", ["age gender", "age gender access"])
def test_one_patient_s_age_on_everybody_is_refused(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, facts: str) -> None:
    """A twin that writes one patient's age for all of its people: every real age stands at that one's place, and whoever is beside a combination has it too, so nobody beside is asked. C5. Red here with the real ages read so however few of them the twin writes (`UNWRITTEN_ONE_IN`), and with those people asked all the same."""
    def nobody_is_asked(*_tables: object) -> "dict[int, float]":
        raise AssertionError("those beside a combination were asked")

    monkeypatch.setattr(twin_checks, "_all_but_one", nobody_is_asked)
    real, twin, _facts = _clinic(2)
    kept = [0, *(made.ACCESS_HEAD.index(name) for name in facts.split()), 4]
    ages = [row[1] for row in real[::3]]
    one = min((age for age in ages if ages.count(age) <= 3), key=int)
    outcome = made.checked(tmp_path, [made.ACCESS_HEAD[at] for at in kept], [[row[at] for at in kept] for row in real],
                           [[one if at == 1 else row[at] for at in kept] for row in twin], {"patient_no": "identifier"})
    assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


@pytest.mark.parametrize("facts", ["age_months feeding", "age_months feeding gender born"])
def test_one_child_s_two_facts_that_seldom_meet_on_sixty_of_many_are_refused(tmp_path: pathlib.Path, facts: str) -> None:
    """20,000 children of one row each. One is breast-fed at a late month, as three in two thousand are; the month alone and the breast alone are common, and by each of them some forty to a hundred of the twin's children would hold both. That one child's facts on sixty of them are refused, with these two facts alone and with two more beside them. C5. Red here with those beside a combination taken at their word (`_all_but_one`)."""
    kept = [0, *(made.INFANTS_HEAD.index(name) for name in facts.split()), 5]
    head = [made.INFANTS_HEAD[at] for at in kept]
    real, twin = ([[row[at] for at in kept] for row in made.infants(seed, first)] for seed, first in ((1, 100000), (51, 900000)))
    assert made.failed(made.checked(tmp_path, head, real, twin, {"patient_no": "identifier"})) == []
    held: "dict[tuple[str, ...], int]" = {}
    for row in real:
        held[tuple(row[1:-1])] = held.get(tuple(row[1:-1]), 0) + 1
    one = next(row for row in real if row[2] == "breast" and int(row[1]) > 12 and held[tuple(row[1:-1])] == 1)
    chosen = set(random.Random(1).sample(range(len(twin)), 60))
    copied = [[row[0], *one[1:-1], row[-1]] if at in chosen else row for at, row in enumerate(twin)]
    outcome = made.checked(tmp_path, head, real, copied, {"patient_no": "identifier"})
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


def test_more_usual_facts_hide_no_copies_in_a_table_of_one_row_a_patient(tmp_path: pathlib.Path) -> None:
    """One row a patient beside the age, the gender, the ward and the insurer. A twin with somewhat more middle ages, usual wards and usual insurers passes; with a real patient's facts on one of its patients in twenty-five it is refused. C5. Red here with the real people weighed by the twin's facts in such a table too, which no good twin needed (`_weighed`)."""
    head = made.SIGNS_HEAD + made.TAILS_HEAD
    real = made.with_tails(made.few_rows(made.signs(101, "P", 3000), 1), 42)
    twin = made.with_tails(made.few_rows(made.signs(150, "T", 3000), 1), 351, usual=1.1)
    assert made.failed(made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])) == []
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    copied = [row[:4] + (facts[names[int(row[0][1:])]] if int(row[0][1:]) % 25 == 5 else row[4:]) for row in twin]
    outcome = made.checked(tmp_path, head, real, copied, made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


@pytest.mark.parametrize("end", ["youngest", "oldest"])
def test_a_patient_s_facts_beside_the_one_age_of_the_youngest_are_refused(tmp_path: pathlib.Path, end: str) -> None:
    """2,000 patients of one row: an age, a gender, a ward, an insurer. The twin writes one age for everybody younger than 36 and one for everybody older than 84, as the program does, and passes. The gender, ward and insurer of one real patient so young, or so old, on sixty of its people beside that one age, which nobody real has with them: refused, in three twins. C5. Red here with the ages read at their place only where the twin is refused without it (`_crowded_at_their_place`)."""
    head = ["patient_no", *made.TAILS_HEAD, "weight"]

    def patients(seed: int, first: int) -> made.Rows:
        rng = random.Random(seed)
        return [row + [f"{rng.gauss(80, 12):.7f}"] for row in made.with_tails([[f"{first + at}"] for at in range(2000)], seed)]

    def at_the_end(row: "list[str]") -> bool:
        return int(row[1]) < 36 if end == "youngest" else int(row[1]) > 84

    for seed in range(3):
        real, twin = patients(42 + seed, 100000), made.with_one_age_at_either_end(patients(351 + seed, 900000), 1, 36, 84)
        assert made.failed(made.checked(tmp_path, head, real, twin, {"patient_no": "identifier"})) == []
        age = next(row[1] for row in twin if at_the_end(row))
        one = next(row for row in real if at_the_end(row) and [age, *row[2:5]] not in [other[1:5] for other in real])
        chosen = set(random.Random(seed).sample(range(len(twin)), 60))
        copied = [[row[0], age, *one[2:5], row[5]] if at in chosen else row for at, row in enumerate(twin)]
        outcome = made.checked(tmp_path, head, real, copied, {"patient_no": "identifier"})
        assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


@pytest.mark.parametrize("shared", [True, False])
def test_an_age_is_put_at_its_place_only_beside_the_same_columns(shared: bool) -> None:
    """Two thousand people a table: the twin writes 37 for everybody younger than 41 and gives sixty-six of these the ward of a real patient of 30, who alone has it: on too many. Where the real table's grade is no column of the twin's combinations, a person's age and ward without it are nobody's combination, and nothing is asked. Red with the columns not compared (`_crowded_at_their_place`)."""
    ages = {twin_checks._digest(f"a{age}"): float(age) for age in range(30, 80)}
    real, twin = twin_checks._new_side(2000), twin_checks._new_side(2000)
    written = [37 if age < 41 else age for age in (30 + at % 50 for at in range(2000))]
    for side, years, wards in ((real, [30 + at % 50 for at in range(2000)], [1 if at == 0 else 2 + at % 40 for at in range(2000)]),
                               (twin, written, [1 if at % 50 < 11 and at < 280 else 2 + at % 40 for at in range(2000)])):
        side.unnumbered = twin_checks._words_held([twin_checks._digest(f"ward {ward}") for ward in wards])
        side.numbered = [twin_checks._words_held([twin_checks._digest(f"a{age}") for age in years])]
        side.behind = [{digest: ages[digest] for digest in ages if int(ages[digest]) in set(years)}]
    if not shared:
        real.numbered += [twin_checks._words_held([twin_checks._digest("grade 1")] * 2000)]
        real.behind += [{twin_checks._digest("grade 1"): 1.0}]
    assert twin_checks._crowded_at_their_place(real, twin) == ((1, 66) if shared else (0, 0))


def test_one_child_between_the_planned_months_on_sixty_is_refused(tmp_path: pathlib.Path) -> None:
    """The twin that passes though it writes the months between the planned ones three times as often (`test_a_fact_the_twin_writes_more_often_copies_nobody`): the facts of one real child's visit, which no other child has, on a visit of sixty of its children are far above what those beside them tell. C5. Red here with ten times as many allowed as they tell (`BESIDE_TIMES`)."""
    real, twin = made.planned_months(1, 100000, 0.03), made.planned_months(101, 900000, 0.1)
    held: "dict[tuple[str, ...], set[str]]" = {}
    for row in real:
        held.setdefault(tuple(row[1:4]), set()).add(row[0])
    rng = random.Random(1)
    for one in rng.sample(sorted(facts for facts in held if len(held[facts]) == 1), 3):
        chosen = set(rng.sample(sorted({row[0] for row in twin}), 60))
        copied: made.Rows = []
        for row in twin:
            copied += [[row[0], *one, row[4]] if row[0] in chosen else row]
            chosen.discard(row[0])
        outcome = made.checked(tmp_path, made.MONTHS_HEAD, real, copied, {"patient_no": "identifier"})
        assert "C5" in made.failed(outcome), made.lines_of(outcome, "C5")


def test_the_whole_facts_of_a_few_real_people_are_refused(tmp_path: pathlib.Path) -> None:
    """One twin patient in 140, three of 420, holds every fact of a real one, the weight too: too few for a rate of combinations, and enough for the whole ones, which hardly two people share. C5; 0.1.0 let it pass. Red here with `_whole_facts` left out."""
    head = made.SIGNS_HEAD + made.FACTS_HEAD + ["weight"]
    real = made.with_weight(made.with_facts(made.signs(1, "P"), 31), 33)
    twin = made.with_weight(made.with_facts(made.signs(2, "T"), 32), 34)
    assert made.failed(made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])) == []
    facts = {row[0]: row[4:] for row in real}
    names = sorted(facts)
    twin = [row[:4] + (facts[names[int(row[0][1:])]] if int(row[0][1:]) % 140 == 7 else row[4:]) for row in twin]
    outcome = made.checked(tmp_path, head, real, twin, made.ANSWERS["signs"])
    assert made.failed(outcome) == ["C5"], made.lines_of(outcome, "C5")


def test_an_age_past_90_is_refused(tmp_path: pathlib.Path) -> None:
    """One age of 97 in the twin. C4, 0.1.0 too."""
    real, twin = made.operations(1, "P"), made.operations(2, "T")
    twin[9][2] = "97"
    outcome = made.checked(tmp_path, made.OPERATIONS_HEAD, real, twin, made.ANSWERS["operations"])
    assert "Age column age: 1 twin cells past 90." in made.lines_of(outcome, "C4") and "C4" in made.failed(outcome)


# -- answers that free nothing -----------------------------------------------


@pytest.mark.parametrize("bound", [
    {"bound": (1, 1)}, {"about": "other.csv"}, None,
], ids=["about the table before it changed", "about another table", "no answer at all"])
def test_answers_about_another_table_free_nothing(tmp_path: pathlib.Path, bound: "dict[str, typing.Any] | None") -> None:
    """The very answers that let the medicines pass, bound to another file, named for one, or not given: C4 reads the column as before, and says which answer is missing. 0.1.0 refused the twin whatever was answered."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    answers = None if bound is None else made.ANSWERS["medicines"]
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, answers, **(bound or {}))
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")
    assert outcome.things == () and set(outcome.unanswered) == {"medicine", "route"}
