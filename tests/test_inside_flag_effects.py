"""Gate file of lane STATS-H: a yes/no column's direct effect on a later number is carried into the twin.

THE CLASS. A regression of a later number on a yes/no column (given the numbers before it) came back with the wrong
size on the twin, by two ways (and a third case of the first way's mechanism, a patient's own level, below):

* A KEYED LONG TABLE'S ROW CONTENT dealt across the patient's fixed labels. The trajectories zone deals a keyed long
  table's row content among rows of one key level by the level's trajectory; only the value column's trajectory read
  the patient's fixed labels, so every other number of the row lost what such a label moves in it. On an invented
  table of 24 chained numbers whose five-level labels make it a keyed table, a yes/no held once a patient moved the
  sixth number by 5.59 (given the two before it) in the real table and by 0.96 over five twins, where the relations
  zone's own draw held 5.83. Now the content moves only among rows whose patients hold the same fixed labels
  (`inside_trajectories.KEYED_BY_FIXED_LABELS`).
* A FULL SCREEN. The relations zone screens each earlier column against the intercept alone and keeps the strongest
  `PARENT_CAP`; on a chain of numbers all twelve are earlier numbers, and the conditional pass, which reads the left-out
  columns again given the chosen ones, did not run once twelve were chosen. A yes/no that moves a later number directly
  reads weaker against the intercept alone than the chain's numbers do, so it was left out: on the same table a row's
  yes/no on the 17th number 5.50 real, 0.52 over five twins. Now a full screen is read again too, and up to
  `inside_relations.PARENT_LATE` parents enter past the cap where their statistics given the chosen ones pass the gate.

WHAT IT HOLDS, each red on its mutant:

* On an invented keyed long table, a number of the row content that a patient's fixed yes/no moves keeps, key level by
  key level and yes/no by yes/no, the very cells it held, and so the yes/no's effect on it, while the key's values
  still follow their trajectory (mutant: `KEYED_BY_FIXED_LABELS` off).
* A number held once a patient (a score at entry) that moves the row content keeps its slope to within a tenth of the patients
  (mutant: `KEYED_BY_FIXED_NUMBER_BANDS` nought: 0.30 real, 0.00 after the dealing).
* A table of no fixed label is dealt as before: the row content's cells move among the key level's rows (no mutant:
  the setting only adds a group key).
* A label of three levels or more that fixes no other label (a ward) is no key: the row content stays where the
  relations zone drew it, and with it a patient's own level of a number (mutant: `KEYED_ONLY_WHERE_THE_KEY_FIXES`
  off: an invented intensive-care table's creatinine, intraclass correlation 0.64 real, came back 0.00 on release 39).
* On a chain of fourteen numbers whose twelve strongest fill the screen, the last number's model holds the yes/no
  that moves it directly, and no model holds more than `PARENT_CAP` and `PARENT_LATE` parents (mutant:
  `PARENT_LATE` nought).
* With `PARENT_LATE` nought the conditional pass reads nothing past a full screen (the old rule, kept as the mutant's
  own check that the test can fail).
* A number that moves a later one directly but reads weaker against it alone than the chain's twelve enters past
  them too, and a parent entering past the twelve is offered its curve and its products with the labels, not its
  products with the numbers (mutant: those products offered; an invented 20,000 x 100 table's relations fit took
  twice release 39's time with them, 1.4 times without).
* A number's refinement, which makes its own sums, is handed no design of the conditional pass, so one design is held
  at a time, with the fits kept between rounds and without, and the zone is the same (mutant: the design handed on).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import json
import math
import random
import statistics

import pytest

from synthtwin import inside_relations as R, inside_trajectories as I

PERSON = "pid"


def _keyed_with_a_fixed_flag(patients: int, seed: int) -> "dict[str, list[str]]":
    """An invented keyed long table: an item key (A, B, C) that fixes its unit, a yes/no held once a patient (`arm`),
    and the row content `value` (item A: a patient level and noise), its `unit` and `dose`, which the arm moves by 5 on
    every item."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in (PERSON, "arm", "item", "value", "unit", "dose", "taken_on")}
    for p in range(patients):
        arm = r.random() < 0.45
        level = r.gauss(0.0, 10.0)
        day = 18000 + r.randrange(700)
        for _k in range(2 + int(r.expovariate(1 / 6.0))):
            day += 1 + r.randrange(9)
            item = r.choice("AAABC")
            value = (80.0 + level if item == "A" else 40.0 if item == "B" else 10.0) + r.gauss(0.0, 8.0)
            dose = 50.0 + 5.0 * arm + 0.2 * (value - 50.0) + r.gauss(0.0, 6.0)
            year, month, date = I.civil_from_days(day)
            for name, cell in ((PERSON, f"Q{7000 + p}"), ("arm", "Y" if arm else "N"), ("item", item),
                               ("value", f"{value:.1f}"), ("unit", {"A": "mmHg", "B": "mmol/L", "C": "score"}[item]),
                               ("dose", f"{dose:.1f}"),
                               ("taken_on", f"{year:04d}-{month:02d}-{date:02d}")):
                out[name] += [cell]
    return out


def _applied(zone: "dict[str, object]", columns: "dict[str, list[str]]", seed: int = 3) -> "dict[str, list[str]]":
    got = I.applied(json.loads(json.dumps(zone)), list(columns), {name: list(cells) for name, cells in columns.items()},
                    seed)
    out = {name: list(cells) for name, cells in columns.items()}
    if got.order is not None:
        for name in out:
            out[name] = [columns[name][row] for row in got.order]
    for name, cells in got.columns.items():
        out[name] = cells
    return out


def _arm_on_dose(columns: "dict[str, list[str]]") -> float:
    """The mean dose of the arm's rows minus the others' (the arm's effect, every item)."""
    yes = [float(d) for d, a in zip(columns["dose"], columns["arm"]) if a == "Y"]
    no = [float(d) for d, a in zip(columns["dose"], columns["arm"]) if a == "N"]
    return statistics.fmean(yes) - statistics.fmean(no)


def _cells_by_group(columns: "dict[str, list[str]]", name: str) -> "dict[tuple[str, str], list[str]]":
    groups: "dict[tuple[str, str], list[str]]" = {}
    for item, arm, cell in zip(columns["item"], columns["arm"], columns[name]):
        groups.setdefault((item, arm), []).append(cell)
    return {key: sorted(cells) for key, cells in groups.items()}


@pytest.fixture(scope="module")
def keyed() -> "dict[str, list[str]]":
    return _keyed_with_a_fixed_flag(900, 5)


@pytest.fixture(scope="module")
def keyed_zone(keyed: "dict[str, list[str]]") -> "dict[str, object]":
    made = I.zone_from_columns(keyed, PERSON, (PERSON,))
    assert made is not None and made["key"] == "item" and made["fixed"] == ["arm"]
    assert "dose" in made["bundle"]  # type: ignore[operator]
    return made


def test_a_keyed_tables_row_content_keeps_the_patients_fixed_label(keyed: "dict[str, list[str]]",
                                                                    keyed_zone: "dict[str, object]") -> None:
    """The dose the arm moves keeps its cells arm by arm and item by item, so the arm's effect stands exactly, while
    item A's values are dealt anew by their trajectory (mutant: the content dealt across the arms)."""
    twin = _applied(keyed_zone, keyed)
    assert twin["value"] != keyed["value"]
    assert _cells_by_group(twin, "dose") == _cells_by_group(keyed, "dose")
    real = _arm_on_dose(keyed)
    assert real > 4.0
    assert abs(_arm_on_dose(twin) - real) < 1e-9, (real, _arm_on_dose(twin))


def test_a_table_of_no_fixed_label_is_dealt_as_before(keyed: "dict[str, list[str]]") -> None:
    """Without a fixed label the row content moves among every row of its key level, as before the setting."""
    plain = {name: cells for name, cells in keyed.items() if name != "arm"}
    made = I.zone_from_columns(plain, PERSON, (PERSON,))
    assert made is not None and made["key"] == "item" and made["fixed"] == []
    twin = _applied(made, plain)
    assert twin["dose"] != plain["dose"]

    def by_item(columns: "dict[str, list[str]]") -> "dict[str, list[str]]":
        groups: "dict[str, list[str]]" = {}
        for item, cell in zip(columns["item"], columns["dose"]):
            groups.setdefault(item, []).append(cell)
        return {key: sorted(cells) for key, cells in groups.items()}

    assert by_item(twin) == by_item(plain)


def test_a_keyed_tables_row_content_keeps_a_fixed_numbers_tenth() -> None:
    """A number held once a patient (a score at entry) that moves the row content's dose keeps its slope to within a tenth of
    the patients (mutant: KEYED_BY_FIXED_NUMBER_BANDS nought, the content dealt across the scores)."""
    r = random.Random(11)
    columns: "dict[str, list[str]]" = {name: [] for name in (PERSON, "entry_score", "item", "value", "unit", "dose", "taken_on")}
    for p in range(900):
        entry = r.randint(150, 199)
        level = r.gauss(0.0, 10.0)
        day = 18000 + r.randrange(700)
        for _k in range(2 + int(r.expovariate(1 / 6.0))):
            day += 1 + r.randrange(9)
            item = r.choice("AAABC")
            value = (80.0 + level if item == "A" else 40.0 if item == "B" else 10.0) + r.gauss(0.0, 8.0)
            dose = 50.0 + 0.3 * (entry - 175) + 0.2 * (value - 50.0) + r.gauss(0.0, 6.0)
            year, month, date = I.civil_from_days(day)
            for name, cell in ((PERSON, f"H{p}"), ("entry_score", f"{entry}"), ("item", item), ("value", f"{value:.1f}"),
                               ("unit", {"A": "mmHg", "B": "mmol/L", "C": "score"}[item]), ("dose", f"{dose:.1f}"),
                               ("taken_on", f"{year:04d}-{month:02d}-{date:02d}")):
                columns[name] += [cell]
    made = I.zone_from_columns(columns, PERSON, (PERSON,))
    assert made is not None and made["key"] == "item" and made["fixed"] == ["entry_score"]
    twin = _applied(made, columns)
    assert twin["value"] != columns["value"]

    def slope(cells: "dict[str, list[str]]") -> float:
        x = [float(cell) for cell in cells["entry_score"]]
        y = [float(cell) for cell in cells["dose"]]
        return statistics.covariance(x, y) / statistics.variance(x)

    real = slope(columns)
    assert real > 0.25
    assert abs(slope(twin) - real) < 0.05 * real, (real, slope(twin))


def _ward_table(patients: int, seed: int) -> "dict[str, list[str]]":
    """An invented intensive-care table: a ward of three levels moving within each patient that fixes no other label,
    then the day's creatinine, which a patient's own level moves on every day, and its lactate."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in (PERSON, "day", "ward", "creatinine", "lactate")}
    for p in range(patients):
        own = r.gauss(0.0, 0.35)
        day = 18000 + r.randrange(700)
        for _k in range(2 + int(r.expovariate(1 / 4.0))):
            day += 1
            ward = r.choice(("critical", "critical", "step_down", "general"))
            year, month, date = I.civil_from_days(day)
            for name, cell in ((PERSON, f"W{3000 + p}"), ("day", f"{year:04d}-{month:02d}-{date:02d}"), ("ward", ward),
                               ("creatinine", f"{max(0.3, 1.0 + own + r.gauss(0.0, 0.25)):.2f}"),
                               ("lactate", f"{max(0.3, 1.4 + 0.3 * (ward == 'critical') + r.gauss(0.0, 0.6)):.1f}")):
                out[name] += [cell]
    return out


def _icc(columns: "dict[str, list[str]]", name: str) -> float:
    """One-way intraclass correlation of a number over patients of two rows or more."""
    groups: "dict[str, list[float]]" = {}
    for key, cell in zip(columns[PERSON], columns[name]):
        groups.setdefault(key, []).append(float(cell))
    kept = [values for values in groups.values() if len(values) >= 2]
    grand = statistics.fmean([value for values in kept for value in values])
    within = sum(sum((value - statistics.fmean(values)) ** 2 for value in values) for values in kept)
    mw = within / sum(len(values) - 1 for values in kept)
    n0 = statistics.fmean([len(values) for values in kept])
    between = sum(len(values) * (statistics.fmean(values) - grand) ** 2 for values in kept) / (len(kept) - 1)
    share = max(0.0, (between - mw) / n0)
    return share / (share + mw)


def test_a_label_that_fixes_no_other_is_no_key() -> None:
    """A ward that fixes no other label makes no key: the row content stays on its rows, and a patient's own level of
    creatinine stands as the relations zone drew it (mutant: KEYED_ONLY_WHERE_THE_KEY_FIXES off, the ward read as a key
    and the content dealt across patients by the first number's trajectory)."""
    real = _ward_table(900, 9)
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None and made["keyed"] is True and "key" not in made
    twin = _applied(made, real)
    assert twin["creatinine"] == real["creatinine"] and twin["lactate"] == real["lactate"]
    assert _icc(real, "creatinine") > 0.5


def test_the_old_reading_dealt_the_ward_tables_content(monkeypatch: "pytest.MonkeyPatch") -> None:
    """With the setting off the ward is a key and the patient's level is lost: the case can fail."""
    monkeypatch.setattr(I, "KEYED_ONLY_WHERE_THE_KEY_FIXES", False)
    real = _ward_table(900, 9)
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None and made["key"] == "ward"
    assert _icc(_applied(made, real), "creatinine") < 0.5 * _icc(real, "creatinine")


def _chain(rows: int, seed: int) -> "dict[str, list[str]]":
    """An invented table: a yes/no `f`, fourteen numbers x01..x14 each 0.95 of the one before and a little noise,
    then `y`: x14, 0.25 more where f, and noise -- so given x14 the yes/no moves y, and every earlier number reads
    stronger against y alone than the yes/no does."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in ["f"] + [f"x{k:02d}" for k in range(1, 15)] + ["y"]}
    for _row in range(rows):
        flag = r.random() < 0.5
        x = r.gauss(0.0, 1.0)
        out["f"] += ["Y" if flag else "N"]
        for k in range(1, 15):
            x = 0.95 * x + 0.3 * r.gauss(0.0, 1.0) if k > 1 else x
            out[f"x{k:02d}"] += [f"{x:.4f}"]
        out["y"] += [f"{x + 0.25 * flag + 0.5 * r.gauss(0.0, 1.0):.4f}"]
    return out


def _fitted(columns: "dict[str, list[str]]", kept: "R.KeptFits | None" = None) -> "dict[str, dict[str, object]]":
    rows = len(columns["y"])
    sample = R.sample_rows(rows)
    encoded = []
    for place, name in enumerate(columns):
        kind = R.LABEL if name == "f" else R.NUMBER
        spellings = ("N", "Y") if kind == R.LABEL else ()
        found = R.encode(R.ColumnSpec(name, place, kind, 0, spellings, ""), columns[name], sample, None)
        assert found is not None
        encoded.append(found)
    zone = R.fit_zone(encoded, len(sample), rows, kept=kept)
    return {str(entry["name"]): entry for entry in zone["columns"]}  # type: ignore[union-attr]


def _parents(entry: "dict[str, object]") -> "list[str]":
    model = entry["value"]
    assert isinstance(model, dict)
    names: "list[str]" = []
    for term in model["terms"]:
        if isinstance(term, list) and term and term[0] in ("z", "level"):
            if str(term[1]) not in names:
                names += [str(term[1])]
    return names


@pytest.fixture(scope="module")
def chain() -> "dict[str, list[str]]":
    return _chain(4000, 17)


def test_a_full_screen_reads_a_masked_yes_no_again(chain: "dict[str, list[str]]") -> None:
    """The last number's model holds the yes/no beside the twelve numbers its screen chose (mutant: PARENT_LATE 0)."""
    models = _fitted(chain)
    parents = _parents(models["y"])
    numbers = [name for name in parents if name[0] == "x"]
    assert len(numbers) >= R.PARENT_CAP, parents
    assert "f" in parents, parents
    model = models["y"]["value"]
    assert isinstance(model, dict)
    at = [k for k, term in enumerate(model["terms"]) if term == ["level", "f", 1]]
    assert at and float(model["coefficients"][at[0]]) > 0.0  # type: ignore[index]
    for entry in models.values():
        if isinstance(entry.get("value"), dict):
            assert len(_parents(entry)) <= R.PARENT_CAP + R.PARENT_LATE


def test_the_old_rule_left_the_yes_no_out(chain: "dict[str, list[str]]", monkeypatch: "pytest.MonkeyPatch") -> None:
    """With PARENT_LATE nought (the rule before lane STATS-H) the yes/no is left out: the case can fail."""
    monkeypatch.setattr(R, "PARENT_LATE", 0)
    assert "f" not in _parents(_fitted(chain)["y"])


def test_the_screen_alone_reads_the_yes_no_weaker_than_the_chain(chain: "dict[str, list[str]]") -> None:
    """The case is the class's: against y alone every earlier number reads stronger than the yes/no."""
    y = [float(cell) for cell in chain["y"]]
    flag = [1.0 if cell == "Y" else 0.0 for cell in chain["f"]]
    weakest = min(abs(statistics.correlation([float(c) for c in chain[f"x{k:02d}"]], y)) for k in range(1, 15))
    assert abs(statistics.correlation(flag, y)) < weakest
    assert not math.isnan(weakest)


def test_a_numbers_refinement_holds_one_design(chain: "dict[str, list[str]]", monkeypatch: "pytest.MonkeyPatch") -> None:
    """A number's refinement makes its own sums, so the conditional pass's design is let go before it, with the fits
    kept between rounds and without; the zone is the same either way (mutant: the pass's design handed on)."""
    seen: "list[bool]" = []
    refine = R._refine

    def spied(target, chosen, frames, rows, design, fits, given=()):  # type: ignore[no-untyped-def]
        if target.kind == R.NUMBER:
            seen.append(design is None and fits is None)
        return refine(target, chosen, frames, rows, design, fits, given)

    monkeypatch.setattr(R, "_refine", spied)
    plain = _fitted(chain)
    count = len(seen)
    again = _fitted(chain, R.KeptFits())
    assert count > 0 and len(seen) > count and all(seen), seen
    assert json.dumps(plain, sort_keys=True) == json.dumps(again, sort_keys=True)


def _masked(rows: int, seed: int) -> "dict[str, list[str]]":
    """The chain of `_chain` with an independent number `w` before it: y moves 0.25 with w and with f, given x14."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in ["w", "f"] + [f"x{k:02d}" for k in range(1, 15)] + ["y"]}
    for _row in range(rows):
        w = r.gauss(0.0, 1.0)
        flag = r.random() < 0.5
        x = r.gauss(0.0, 1.0)
        out["w"] += [f"{w:.4f}"]
        out["f"] += ["Y" if flag else "N"]
        for k in range(1, 15):
            x = 0.95 * x + 0.3 * r.gauss(0.0, 1.0) if k > 1 else x
            out[f"x{k:02d}"] += [f"{x:.4f}"]
        out["y"] += [f"{x + 0.25 * w + 0.25 * flag + 0.5 * r.gauss(0.0, 1.0):.4f}"]
    return out


def test_a_masked_number_enters_too_and_a_late_parent_takes_no_product_with_a_number(
        monkeypatch: "pytest.MonkeyPatch") -> None:
    """A number that moves y directly but reads weaker against y alone than the chain's twelve enters past them as the
    yes/no does; a parent entering past the twelve is offered its products with the labels, not with the numbers
    (mutant: the late parents' products with the numbers offered)."""
    offered: "list[tuple[str, str]]" = []
    interactions = R._interactions

    def spied(first, second, frames):  # type: ignore[no-untyped-def]
        # ...y's own refinement alone (lane STATREV-1): y is the one target fitted after x14, so its frames hold x14; an
        # earlier number's refinement offers products of its own early parents (x02 by x01 for x03), which may be late
        # parents of y now that the conditional pass reads in rounds.
        if "x14" in frames:
            offered.append((first.parent, second.parent))
        return interactions(first, second, frames)

    monkeypatch.setattr(R, "_interactions", spied)
    models = _fitted(_masked(4000, 23))
    parents = _parents(models["y"])
    assert "w" in parents and "f" in parents and parents.index("w") >= R.PARENT_CAP, parents
    late = set(parents[R.PARENT_CAP:])
    numbers = {name for name in parents if name != "f"}
    for first, second in offered:
        if first in late or second in late:
            assert first not in numbers and second not in numbers, (first, second)
