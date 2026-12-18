"""Gate file of lane STATREV-1: four ways the inside record's relations zone lost a relation on a table of several rows
a person, measured on the public diabetes table (101,766 stays of 71,518 patients) and mended here.

THE CLASS. The owner's own trial of 2026-12-10 described the table with the patient named and built its twin from the
inside record; four of its losses were each complete after the relations zone's draw, on five seeds alike:

* A COLUMN CONSTANT ON MOST PERSONS BY CHANCE WAS HELD ONCE A PERSON. `level_of` held a column once a person where
  95 % of the persons of two rows or more hold one value; a glucose test 'None' on 94.7 % of the stays is one value on
  95.2 % of such patients though rows drawn apart give 84.2 %, so it was fitted on the patient-level columns alone and
  its relation with the admission type (Cramer's V 0.34) came back 0.008. Now the persons must keep one value past
  chance (`CHANCE_CORRECTED`).
* THE CONDITIONAL PASS RANKED ITS CANDIDATES BY A PLAIN SUM OF SQUARED SCORES, which grows with a block's terms, so
  labels of 29 indicators took its six exact reads and a three-level direct effect (the glycated haemoglobin's result
  on the 30-day readmission, exact statistic 50.1 on 6 degrees of freedom given the screen's twelve) never entered.
  Now the plain score is read per degree of freedom (`CONDITIONAL_PER_FREEDOM`).
* A FEW-VALUED NUMBER'S LATENT REFIT WAS MADE ONLY WITHOUT A PERSON COLUMN (`_tied_refit`), so on the patients' table
  the stay's length on its diagnoses read 0.082 to 0.092 a diagnosis on five twins against a real 0.109. Now it is
  made there too, the person's and the row's shares read off the least-squares residuals and scaled to the latent
  spread (`TIED_WITH_PERSONS`).
* A LABEL THE DESCRIPTION PUBLISHES NOTHING OF KEPT THE DRAW'S OWN COUNTS: the diabetes medicine flag 'Yes' on 77,178
  to 77,483 stays of five twins against 78,363. Now the draw is settled on the record's counts (`SPILL_SETTLED`).

Each test below is red on its mutant (the setting off). Every table is drawn here by the standard library's `random`
from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import random

import pytest

from synthtwin import inside_relations as R


# -- a column held once a person only past chance -------------------------------------------------------------------


def _persons_table(persons: int, seed: int) -> "dict[str, list[str]]":
    """Persons of one to four rows: a gender fixed a person, and a flag drawn row by row, 'N' on 98.5 % of the rows."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {"pid": [], "gender": [], "flag": []}
    for p in range(persons):
        gender = "F" if r.random() < 0.55 else "M"
        for _row in range(1 + r.randrange(4)):
            out["pid"] += [f"P{100000 + p}"]
            out["gender"] += [gender]
            out["flag"] += ["Y" if r.random() < 0.015 else "N"]
    return out


def _level(table: "dict[str, list[str]]", name: str) -> str:
    persons = R.persons_of(table["pid"])
    spec = R.ColumnSpec(name, 1, R.LABEL, 0, tuple(sorted(set(table[name]))), "")
    return R.level_of(spec, table[name], persons)


def test_a_flag_constant_on_most_persons_by_chance_is_read_by_row() -> None:
    """A flag drawn row by row is one value on more than 95 % of the persons of two rows or more, yet varies by row:
    it is read by row; a gender fixed a person stays held once a person."""
    table = _persons_table(3000, 11)
    persons = R.persons_of(table["pid"])
    several = len([held for held in persons.rows_of if held >= 2])
    by_owner: "dict[int, set[str]]" = {}
    for row, cell in enumerate(table["flag"]):
        by_owner.setdefault(persons.person[row], set()).add(cell)
    constant = len([owner for owner, cells in by_owner.items() if persons.rows_of[owner] >= 2 and len(cells) == 1])
    assert constant >= R.PATIENT_SHARE * several, (constant, several)
    assert _level(table, "flag") == R.ROW
    assert _level(table, "gender") == R.PATIENT


def test_the_old_rule_held_the_flag_once_a_person(monkeypatch: "pytest.MonkeyPatch") -> None:
    """Mutant: with `CHANCE_CORRECTED` off the flag is held once a person, as before the lane."""
    monkeypatch.setattr(R, "CHANCE_CORRECTED", False)
    assert _level(_persons_table(3000, 11), "flag") == R.PATIENT


def test_a_column_the_description_publishes_fixed_stays_held_once_a_person() -> None:
    """Lane STATREV-2: the same flag, published fixed per patient by the description (`ColumnSpec.fixed`), is held once
    a person by the share alone, as the description reads it, so the twin keeps the block the description publishes
    over each patient's first row; unpublished, it is read by row as above.

    MUTANT: `level_of` reading the chance test whatever `spec.fixed` says -- the flag is read by row."""
    table = _persons_table(3000, 11)
    persons = R.persons_of(table["pid"])
    spec = R.ColumnSpec("flag", 1, R.LABEL, 0, tuple(sorted(set(table["flag"]))), "", fixed=True)
    assert R.level_of(spec, table["flag"], persons) == R.PATIENT
    assert _level(table, "flag") == R.ROW


def test_the_specs_read_the_columns_the_description_publishes_fixed() -> None:
    """`specs_of` marks exactly the columns of the grain's class `patient_fixed`.

    MUTANT: `fixed_by_the_description` giving nothing -- no column marked."""
    document = {
        "settings": {"person_columns": ["pid"]},
        "columns": [{"name": name, "role": "categorical", "structural_role": "data", "levels": []}
                    for name in ("pid", "flag", "gender", "visit_kind")],
        "relationships": {"grain": {"classes": [
            {"class": "person", "column": "pid"}, {"class": "patient_fixed", "column": "gender"},
            {"class": "patient_fixed", "column": "flag"}, {"class": "repeated", "column": "visit_kind"},
        ]}},
    }
    assert [spec.name for spec in R.specs_of(document) if spec.fixed] == ["flag", "gender"]
    document["relationships"] = {}
    assert [spec.name for spec in R.specs_of(document) if spec.fixed] == []


def test_the_mixed_persons_by_chance_are_counted_size_by_size() -> None:
    """Two persons of two rows and one of three, a column of shares 1/2 and 1/2 on their rows: by chance 2 * (1/2) of
    the twos and 3/4 of the three are mixed."""
    persons = R.persons_of(["a", "a", "b", "b", "c", "c", "c", "d"])
    cells = ["x", "y", "x", "y", "x", "y", "x", "y"]
    shares = {"x": 4 / 7, "y": 3 / 7}
    expected = 2 * (1 - shares["x"] ** 2 - shares["y"] ** 2) + (1 - shares["x"] ** 3 - shares["y"] ** 3)
    assert abs(R._mixed_by_chance(cells, persons) - expected) < 1e-12
    assert R._power(0.5, 10) == 0.0009765625 and R._power(3.0, 0) == 1.0


# -- the conditional pass read per degree of freedom ----------------------------------------------------------------


def _crowded(rows: int, seed: int) -> "dict[str, list[str]]":
    """Fourteen chained numbers that fill the screen, six labels of thirty levels each moving `y` a little, and a
    yes/no `f` moving it more: given the chain, every label reads a larger plain score than `f` (29 terms against one)
    and a smaller one per degree of freedom."""
    r = random.Random(seed)
    names = [f"x{k:02d}" for k in range(1, 15)] + [f"g{k}" for k in range(1, 7)] + ["f", "y"]
    out: "dict[str, list[str]]" = {name: [] for name in names}
    effects = [[r.gauss(0.0, 0.07) for _level in range(30)] for _label in range(6)]
    for _row in range(rows):
        x = r.gauss(0.0, 1.0)
        for k in range(1, 15):
            x = 0.95 * x + 0.3 * r.gauss(0.0, 1.0) if k > 1 else x
            out[f"x{k:02d}"] += [f"{x:.4f}"]
        shift = 0.0
        for label in range(6):
            level = r.randrange(30)
            out[f"g{label + 1}"] += [f"L{level:02d}"]
            shift += effects[label][level]
        flag = r.random() < 0.5
        out["f"] += ["Y" if flag else "N"]
        out["y"] += [f"{x + shift + 0.12 * flag + 0.5 * r.gauss(0.0, 1.0):.4f}"]
    return out


def _flagged(rows: int, seed: int) -> "dict[str, list[str]]":
    """Fourteen chained numbers that fill the screen and seven yes/no columns f1..f7, each moving `y` directly by the
    same amount: given the chain, each passes the gate, and one reading of six leaves the seventh out."""
    r = random.Random(seed)
    names = [f"x{k:02d}" for k in range(1, 15)] + [f"f{k}" for k in range(1, 8)] + ["y"]
    out: "dict[str, list[str]]" = {name: [] for name in names}
    for _row in range(rows):
        x = r.gauss(0.0, 1.0)
        for k in range(1, 15):
            x = 0.95 * x + 0.3 * r.gauss(0.0, 1.0) if k > 1 else x
            out[f"x{k:02d}"] += [f"{x:.4f}"]
        shift = 0.0
        for k in range(1, 8):
            flag = r.random() < 0.5
            out[f"f{k}"] += ["Y" if flag else "N"]
            shift += 0.15 * flag
        out["y"] += [f"{x + shift + 0.5 * r.gauss(0.0, 1.0):.4f}"]
    return out


def _fitted(columns: "dict[str, list[str]]") -> "dict[str, dict[str, object]]":
    rows = len(columns["y"])
    sample = R.sample_rows(rows)
    encoded = []
    for place, name in enumerate(columns):
        kind = R.LABEL if name[0] in ("f", "g") else R.NUMBER
        spellings = tuple(sorted(set(columns[name]))) if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 0, spellings, ""), columns[name], sample, None)
        assert found is not None
        encoded.append(found)
    # ...only y is fitted with every candidate: the earlier columns' fits are not what this gate reads.
    zone = R.fit_zone(encoded, len(sample), rows)
    return {str(entry["name"]): entry for entry in zone["columns"]}  # type: ignore[union-attr]


def _parents(entry: "dict[str, object]") -> "list[str]":
    model = entry["value"]
    assert isinstance(model, dict)
    names: "list[str]" = []
    for term in model["terms"]:
        if isinstance(term, list) and term and term[0] in ("z", "level") and str(term[1]) not in names:
            names += [str(term[1])]
    return names


@pytest.fixture(scope="module")
def crowded() -> "dict[str, list[str]]":
    return _crowded(4000, 29)


def test_a_small_direct_effect_enters_beside_labels_of_many_terms(crowded: "dict[str, list[str]]") -> None:
    """y's model holds the yes/no that moves it directly, past a full screen and beside the labels."""
    parents = _parents(_fitted(crowded)["y"])
    assert len([name for name in parents if name[0] == "x"]) >= R.PARENT_CAP - 1, parents
    assert "f" in parents, parents


def _one_round_of_six(monkeypatch: "pytest.MonkeyPatch") -> None:
    monkeypatch.setattr(R, "CONDITIONAL_ROUNDS", False)
    monkeypatch.setattr(R, "PARENT_LATE", 6)


def test_the_plain_score_left_the_yes_no_out(crowded: "dict[str, list[str]]",
                                             monkeypatch: "pytest.MonkeyPatch") -> None:
    """Mutant: the rule before the lane (the plain score, one round, six places): the labels take the exact reads and
    the room, and f is left out."""
    _one_round_of_six(monkeypatch)
    monkeypatch.setattr(R, "CONDITIONAL_PER_FREEDOM", False)
    assert "f" not in _parents(_fitted(crowded)["y"])


def test_the_score_per_degree_of_freedom_alone_lets_the_yes_no_in(crowded: "dict[str, list[str]]",
                                                                  monkeypatch: "pytest.MonkeyPatch") -> None:
    """One round of six places, the score read per degree of freedom: f is read first, and enters."""
    _one_round_of_six(monkeypatch)
    assert "f" in _parents(_fitted(crowded)["y"])


@pytest.fixture(scope="module")
def flagged() -> "dict[str, list[str]]":
    return _flagged(4000, 31)


def test_rounds_let_every_direct_effect_in(flagged: "dict[str, list[str]]") -> None:
    """Seven yes/no columns each moving y directly all enter past the screen's twelve."""
    parents = _parents(_fitted(flagged)["y"])
    assert all(f"f{k}" in parents for k in range(1, 8)), parents
    assert len(parents) <= R.PARENT_CAP + R.PARENT_LATE


def test_one_round_of_six_left_a_direct_effect_out(flagged: "dict[str, list[str]]",
                                                    monkeypatch: "pytest.MonkeyPatch") -> None:
    """Mutant: one round of six (`CONDITIONAL_ROUNDS` off, `PARENT_LATE` 6): one of the seven stays out."""
    _one_round_of_six(monkeypatch)
    parents = _parents(_fitted(flagged)["y"])
    assert len([k for k in range(1, 8) if f"f{k}" in parents]) <= 6, parents


# -- a few-valued number on its latent scale where persons repeat ---------------------------------------------------


def _tied_persons(persons: int, seed: int) -> "dict[str, list[str]]":
    """Persons of two to four rows: a number `x` by row, and `y`, a latent 0.8 x plus a person's level and noise cut
    into five values, the middle one on about 45 % of the rows."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {"pid": [], "x": [], "y": []}
    for p in range(persons):
        level = r.gauss(0.0, 0.5)
        for _row in range(2 + r.randrange(3)):
            x = r.gauss(0.0, 1.0)
            latent = 0.8 * x + level + r.gauss(0.0, 0.7)
            value = 0 if latent < -1.6 else 1 if latent < -0.5 else 2 if latent < 0.6 else 3 if latent < 1.7 else 4
            out["pid"] += [f"P{200000 + p}"]
            out["x"] += [f"{x:.4f}"]
            out["y"] += [str(value)]
    return out


def _number_fit(table: "dict[str, list[str]]") -> "dict[str, object]":
    rows = len(table["y"])
    persons = R.persons_of(table["pid"])
    sample = R.sample_rows(rows, persons=persons)
    encoded = []
    for place, name in enumerate(("x", "y")):
        found = R.encode(R.ColumnSpec(name, place, R.NUMBER, 0, (), ""), table[name], sample, persons)
        assert found is not None
        encoded.append(found)
    owners = [persons.person[row] for row in sample]
    zone = R.fit_zone(encoded, len(sample), rows, owners, "pid")
    entry = [each for each in zone["columns"] if each["name"] == "y"][0]  # type: ignore[union-attr, index]
    model = entry["value"]
    assert isinstance(model, dict)
    return model


def _slope(model: "dict[str, object]") -> float:
    terms = model["terms"]
    coefficients = model["coefficients"]
    assert isinstance(terms, list) and isinstance(coefficients, list)
    return float(coefficients[terms.index(["z", "x"])])


@pytest.fixture(scope="module")
def tied() -> "dict[str, list[str]]":
    return _tied_persons(1500, 41)


def test_a_few_valued_number_is_fitted_on_its_latent_scale_beside_persons(tied: "dict[str, list[str]]",
                                                                          monkeypatch: "pytest.MonkeyPatch") -> None:
    """With persons, y's slope on x is the latent fit's (steeper than least squares on its tied scores), and its
    person's and row's spreads add up, in squares, to the latent spread (mutant: `TIED_WITH_PERSONS` off)."""
    latent = _number_fit(tied)
    monkeypatch.setattr(R, "TIED_WITH_PERSONS", False)
    least = _number_fit(tied)
    assert _slope(latent) > 1.05 * _slope(least), (_slope(latent), _slope(least))
    between = float(latent["person_spread"])  # type: ignore[arg-type]
    within = float(latent["row_spread"])  # type: ignore[arg-type]
    spread = float(latent["spread"])  # type: ignore[arg-type]
    assert between > 0.0 and abs(between * between + within * within - spread * spread) < 1e-9


def test_a_list_of_codes_read_as_numbers_keeps_its_least_squares_fit(tied: "dict[str, list[str]]",
                                                                       monkeypatch: "pytest.MonkeyPatch") -> None:
    """The same table with y's five values written as a survey's codes (-8, -1, 1, 2, 95): no order a latent scale
    could stand for, so beside persons its model is the least-squares one, as with the setting off."""
    codes = {"0": "-8", "1": "-1", "2": "1", "3": "2", "4": "95"}
    coded = {"pid": tied["pid"], "x": tied["x"], "y": [codes[cell] for cell in tied["y"]]}
    kept = _number_fit(coded)
    monkeypatch.setattr(R, "TIED_WITH_PERSONS", False)
    assert kept == _number_fit(coded)


def test_the_guard_is_what_keeps_the_codes_out(tied: "dict[str, list[str]]", monkeypatch: "pytest.MonkeyPatch") -> None:
    """Mutant: every number read as whole from nought, the coded y is refitted on its latent scale (another model)."""
    codes = {"0": "-8", "1": "-1", "2": "1", "3": "2", "4": "95"}
    coded = {"pid": tied["pid"], "x": tied["x"], "y": [codes[cell] for cell in tied["y"]]}
    kept = _number_fit(coded)
    monkeypatch.setattr(R, "_whole_from_nought", lambda positions, present: True)
    assert kept != _number_fit(coded)


# -- a label the description publishes nothing of keeps the record's counts ------------------------------------------


def _spill_case(rows: int, seed: int) -> "tuple[dict[str, object], dict[str, R.Frame], bytearray]":
    """A yes/no fitted on one number parent (log odds 0.6 + 1.2 z), its record counts 70 % 'Yes', and a twin's frame
    of the parent shifted down half a spread: the draw alone falls short of the counts."""
    r = random.Random(seed)
    scores = [r.gauss(-0.5, 1.0) for _row in range(rows)]
    frame = R.fit_frame(R.NUMBER, scores, [R.PRESENT for _row in range(rows)], [])
    entry: "dict[str, object]" = {
        "name": "flag", "kind": R.LABEL, "levels": ["Yes", "No"], "counts": [7 * rows // 10, rows - 7 * rows // 10],
        "rest": 0, "level": R.ROW,
        "value": {"terms": [["one"], ["z", "x"]], "coefficients": [None, [-0.6, -1.2]]},
    }
    words = bytearray(8 * rows)
    for at in range(8 * rows):
        words[at] = r.randrange(256)
    return entry, {"x": frame}, words


def _yes(drawn: "R.Drawn") -> int:
    return len([cell for cell in drawn.cells if cell == "Yes"])


def test_a_label_the_description_publishes_nothing_of_keeps_the_records_counts(
        monkeypatch: "pytest.MonkeyPatch") -> None:
    """The settled draw holds the record's 'Yes' count exactly where no row's parents decide it (the floor binds no row
    here); with `SPILL_SETTLED` off (mutant) the draw's own count, short of it, stands."""
    rows = 5000
    entry, frames, words = _spill_case(rows, 7)
    monkeypatch.setattr(R, "SPILL_SETTLED", True)
    settled = R.draw_label(entry, frames, rows, words, {"Yes", "No"}, None, spill=True)
    assert _yes(settled) == 7 * rows // 10
    monkeypatch.setattr(R, "SPILL_SETTLED", False)
    drawn = R.draw_label(entry, frames, rows, words, {"Yes", "No"}, None, spill=True)
    assert _yes(drawn) < 7 * rows // 10 - 100, _yes(drawn)
    moved = len([row for row in range(rows) if settled.cells[row] != drawn.cells[row]])
    assert moved == 7 * rows // 10 - _yes(drawn)


# -- ...but never a row its parents all but decide (lane STATREV-2) ---------------------------------------------------


def _rule_case(rows: int, seed: int) -> "tuple[dict[str, object], dict[str, R.Frame], bytearray, list[int]]":
    """A yes/no its parent all but decides, as 'any diabetes medicine' follows the medicines: 'No' on a row whose
    parent says none (log odds of 'No' +20), 'Yes' where it says some (-20), either where it is unclear (0). The twin's
    frame holds none on 30 % of its rows (too many: the record counts 'Yes' on 72 %), some on 50 %, unclear on 20 %:
    the draw writes about 60 % 'Yes', and only the unclear rows drawn 'No' (about 10 %) may move."""
    r = random.Random(seed)
    parent = [0 if at < 0.3 else 1 if at < 0.8 else 2 for at in [r.random() for _row in range(rows)]]
    frame = R.fit_frame(R.LABEL, [], [], parent)
    entry: "dict[str, object]" = {
        "name": "flag", "kind": R.LABEL, "levels": ["Yes", "No"], "counts": [72 * rows // 100, rows - 72 * rows // 100],
        "rest": 0, "level": R.ROW,
        "value": {"terms": [["one"], ["level", "med", 1], ["level", "med", 2]], "coefficients": [None, [20.0, -40.0, -20.0]]},
    }
    words = bytearray(8 * rows)
    for at in range(8 * rows):
        words[at] = r.randrange(256)
    return entry, {"med": frame}, words, parent


def test_the_settle_never_moves_a_row_its_parents_decide(monkeypatch: "pytest.MonkeyPatch") -> None:
    """Settled with the floor, every row whose parent says none keeps 'No' (the rule every real stay but two keeps),
    and the count comes as near the record's as the unclear rows allow: each unclear row drawn 'No' moves, no other.

    MUTANT: `SPILL_FLOOR` at nought (the settle as lane STATREV-1 built it): the count is exact, and 'Yes' is written
    on rows whose parent says none."""
    rows = 5000
    entry, frames, words, parent = _rule_case(rows, 13)
    monkeypatch.setattr(R, "SPILL_SETTLED", False)
    drawn = R.draw_label(entry, frames, rows, words, {"Yes", "No"}, None, spill=True)
    unclear_no = len([row for row in range(rows) if parent[row] == 2 and drawn.cells[row] == "No"])
    assert _yes(drawn) + unclear_no < 72 * rows // 100, (_yes(drawn), unclear_no)
    assert not [row for row in range(rows) if parent[row] == 0 and drawn.cells[row] == "Yes"]
    monkeypatch.setattr(R, "SPILL_SETTLED", True)
    settled = R.draw_label(entry, frames, rows, words, {"Yes", "No"}, None, spill=True)
    assert not [row for row in range(rows) if parent[row] == 0 and settled.cells[row] == "Yes"]
    assert _yes(settled) == _yes(drawn) + unclear_no
    monkeypatch.setattr(R, "SPILL_FLOOR", 0.0)
    unfloored = R.draw_label(entry, frames, rows, words, {"Yes", "No"}, None, spill=True)
    assert _yes(unfloored) == 72 * rows // 100
    broken = len([row for row in range(rows) if parent[row] == 0 and unfloored.cells[row] == "Yes"])
    assert broken == 72 * rows // 100 - _yes(drawn) - unclear_no, broken


def test_the_settle_is_on_with_its_floor_by_default() -> None:
    """As shipped (no switch touched): the rule case's draw is settled with the floor -- every row whose parent says
    none keeps 'No', and each unclear row drawn 'No' moves to 'Yes' -- at a floor of one in twenty.

    MUTANT: `SPILL_SETTLED` False by default -- the draw's own count stands, short by the unclear rows."""
    assert R.SPILL_FLOOR == 0.05
    rows = 5000
    entry, frames, words, parent = _rule_case(rows, 13)
    settled = R.draw_label(entry, frames, rows, words, {"Yes", "No"}, None, spill=True)
    unsettled = R.draw_label(entry, frames, rows, words, {"Yes", "No"}, None, spill=False)
    unclear_no = len([row for row in range(rows) if parent[row] == 2 and unsettled.cells[row] == "No"])
    assert not [row for row in range(rows) if parent[row] == 0 and settled.cells[row] == "Yes"]
    assert _yes(settled) == _yes(unsettled) + unclear_no > _yes(unsettled)


def test_the_settle_function_keeps_its_word_with_and_without_a_floor() -> None:
    """`_settled` at nought (its default, every other caller's): every class at its target, the surplus moved. With a
    floor: no row moved into a class of a smaller fitted chance, and the rows moved fewer than the surplus where such
    rows alone could make it up. (Every 'Yes' written on the some rows, 'No' elsewhere: 50 % 'Yes' against 72 %.)

    MUTANT: the floor read nowhere in `_settled` -- the second half fails."""
    rows = 5000
    entry, frames, _words, parent = _rule_case(rows, 13)
    codes = [0 if code == 1 else 1 for code in parent]
    targets = [72 * rows // 100, rows - 72 * rows // 100]
    etas = R._etas(entry["value"], frames, rows, 2)  # type: ignore[arg-type]
    plain = list(codes)
    assert R._settled(plain, list(range(rows)), targets, etas, [], 5) == targets[0] - codes.count(0)
    assert plain.count(0) == targets[0]
    floored = list(codes)
    moved = R._settled(floored, list(range(rows)), targets, etas, [], 5, 0.001)
    assert moved == len([row for row in range(rows) if parent[row] == 2]) < targets[0] - codes.count(0)
    assert not [row for row in range(rows) if parent[row] == 0 and floored[row] == 0]


def test_a_row_under_the_floor_takes_no_place_a_row_over_it_could_take() -> None:
    """1,000 'No' rows whose chance of 'Yes' is 0.0011 and 1,000 whose chance is 0.0009, 500 to move: the 500 moved are
    all of the first thousand, so the count is met; none of the second moves.

    MUTANT: a row released whatever its chance (the floor read only where a released row takes its class): rows under
    the floor take release places and stay, and the count falls short."""
    rows = 3000
    over = chain_log(0.9989 / 0.0011)
    under = chain_log(0.9991 / 0.0009)
    etas = [[0.0] * rows, [-5.0] * 1000 + [over] * 1000 + [under] * 1000]
    codes = [0] * 1000 + [1] * 2000
    moved = R._settled(codes, list(range(rows)), [1500, 1500], etas, [], 17, 0.001)
    assert moved == 500 and codes.count(0) == 1500
    assert codes[2000:] == [1] * 1000


def test_a_released_row_takes_no_class_under_the_floor() -> None:
    """Three classes: 200 surplus rows of the first, each with an even chance of the second and none of the third; the
    second wants 100 more, the third 100 more. 100 rows move into the second and none into the third, which stays short.

    MUTANT: a released row takes any under-filled class with room, whatever its chance there: 100 rows go to the
    third class, each with a chance of about one in five hundred million."""
    rows = 1000
    etas = [[0.0] * rows, [0.0] * 600 + [5.0] * 400, [-20.0] * 600 + [0.0] * 300 + [5.0] * 100]
    codes = [0] * 600 + [1] * 300 + [2] * 100
    moved = R._settled(codes, list(range(rows)), [400, 400, 200], etas, [], 23, 0.001)
    assert moved == 100 and codes.count(1) == 400 and codes.count(2) == 100 and codes.count(0) == 500


def chain_log(value: float) -> float:
    """A natural logarithm, as the product takes it (`chain_walk.natural_log`)."""
    from synthtwin import chain_walk

    return chain_walk.natural_log(value)
