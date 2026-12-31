"""The trajectories zone of the inside record (lane IN-3, plan P4-D498): gate files on invented tables of known truth.

Each case builds a table of several rows a patient from a generator whose
truth it states, describes it into the zone (`zone_from_columns`), and reads
the zone back or applies it to a twin whose structure was taken away. The
mutant each case is red on is named in its docstring; the lane's mutant
runner patches a scratch copy of the module and runs the case.
"""

import hashlib
import json
import math
import os
import pathlib
import random
import statistics

import typing

import pytest

from synthtwin import inside, inside_trajectories as I

PERSON = "patient_id"


def _visits(patients: int, seed: int, *, patient_sd: float = 0.9, row_term: float = 0.5, slope_sd: float = 0.6,
            level_shape: str = "normal", gap_days: "tuple[int, int]" = (25, 31), long_tail: bool = False) -> "dict[str, list[str]]":
    """An invented visits table: an arm, an age, a visit number, a visit date, a pressure with a random level and slope,
    and a yes/no outcome on a latent threshold with a patient term and a term on the row's pressure."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in (PERSON, "arm", "age", "visit", "visit_date", "sbp", "event")}
    for p in range(patients):
        visits = 1 + min(59 if long_tail else 20, int(r.expovariate(1 / (9.0 if long_tail else 5.0))))
        arm = r.random() < 0.5
        age = r.randint(30, 80)
        if level_shape == "skewed":
            level = 12.0 * (r.expovariate(1.0) - 1.0)
        else:
            level = r.gauss(0.0, 12.0)
        slope = r.gauss(0.0, slope_sd)
        u = r.gauss(0.0, patient_sd)
        day = 18000 + r.randrange(800)
        noise = r.gauss(0.0, 8.0)
        for k in range(visits):
            if k:
                day += r.randint(*gap_days)
                noise = 0.5 * noise + r.gauss(0.0, 8.0 * math.sqrt(0.75))
            sbp = 138.0 + level + (-0.4 - 0.8 * arm + slope) * k + 0.15 * (age - 60) + noise
            latent = -1.2 + row_term * (sbp - 138.0) / 10.0 + 0.5 * (not arm) + u + r.gauss(0.0, 1.0)
            year, month, date = I.civil_from_days(day)
            for name, value in ((PERSON, f"P{100000 + p}"), ("arm", "B" if arm else "A"), ("age", f"{age}"),
                                ("visit", f"{k + 1}"), ("visit_date", f"{year:04d}-{month:02d}-{date:02d}"),
                                ("sbp", f"{int(round(sbp))}"), ("event", "Y" if latent > 0 else "N")):
                out[name] += [value]
    return out


def _shuffled_within_column(columns: "dict[str, list[str]]", names: "tuple[str, ...]", seed: int) -> "dict[str, list[str]]":
    """A stand-in for a twin that lost these columns' structure: each column's cells permuted over the rows on its own."""
    r = random.Random(seed)
    out = {name: list(cells) for name, cells in columns.items()}
    for name in names:
        cells = list(out[name])
        r.shuffle(cells)
        out[name] = cells
    return out


def _pairs_agreement(columns: "dict[str, list[str]]", name: str, yes: str) -> float:
    """The correlation of a yes/no outcome between neighbouring rows of one patient (phi over consecutive pairs)."""
    first: "list[float]" = []
    second: "list[float]" = []
    keys = columns[PERSON]
    cells = columns[name]
    for row in range(1, len(keys)):
        if keys[row] == keys[row - 1]:
            first += [1.0 if cells[row - 1] == yes else 0.0]
            second += [1.0 if cells[row] == yes else 0.0]
    return statistics.correlation(first, second)


def _apply(zone: "dict[str, object]", columns: "dict[str, list[str]]", seed: int = 0) -> "dict[str, list[str]]":
    names = list(columns)
    got = I.applied(json.loads(json.dumps(zone)), names, columns, seed)
    out = {name: list(cells) for name, cells in columns.items()}
    if got.order is not None:
        for name in out:
            out[name] = [columns[name][row] for row in got.order]
    for name, cells in got.columns.items():
        out[name] = cells
    return out


@pytest.fixture(scope="module")
def visits() -> "dict[str, list[str]]":
    return _visits(900, 11)


@pytest.fixture(scope="module")
def zone(visits: "dict[str, list[str]]") -> "dict[str, object]":
    made = I.zone_from_columns(visits, PERSON, (PERSON,))
    assert made is not None
    return made


def test_the_zone_is_a_model_whose_size_does_not_follow_the_rows(visits: "dict[str, list[str]]", zone: "dict[str, object]") -> None:
    """No key, no row, and twice the rows move the zone's size by under 5 per cent (mutant: the zone keeps each patient's key)."""
    text = json.dumps(zone, sort_keys=True)
    assert not any(key in text for key in set(visits[PERSON]))
    bigger = I.zone_from_columns(_visits(1800, 11), PERSON, (PERSON,))
    assert bigger is not None
    grown = len(json.dumps(bigger, sort_keys=True)) / len(text)
    assert grown < 1.05, grown


def test_a_yes_no_outcome_keeps_its_patient_and_its_row_number(visits: "dict[str, list[str]]", zone: "dict[str, object]") -> None:
    """The latent within-patient correlation and the term on the row's pressure are read, and a twin that lost them gets them back with its yes count unchanged (mutant: the patient's shared draw left out)."""
    binaries = {entry["column"]: entry for entry in zone["binaries"]}
    entry = binaries["event"]
    truth = 0.81 / (0.81 + 1.0)
    assert abs(entry["latent_corr"] - truth) < 0.12, entry["latent_corr"]
    terms = dict(zip(entry["terms"], entry["coefficients"]))
    assert terms["row:sbp"] > 0.15
    lost = _shuffled_within_column(visits, ("event",), 5)
    twin = _apply(zone, lost)
    assert sorted(twin["event"]) == sorted(lost["event"])
    real = _pairs_agreement(visits, "event", "Y")
    assert abs(_pairs_agreement(lost, "event", "Y")) < 0.06
    assert _pairs_agreement(twin, "event", "Y") > 0.6 * real, (real, _pairs_agreement(twin, "event", "Y"))
    both = [(float(s), 1.0 if e == "Y" else 0.0) for s, e in zip(twin["sbp"], twin["event"])]
    assert statistics.correlation([a for a, _b in both], [b for _a, b in both]) > 0.1


def test_the_gaps_take_the_real_shape_and_the_first_dates_the_real_calendar(zone: "dict[str, object]") -> None:
    """A twin whose gaps are 1 to 120 days gets the real 25 to 31 days back (each patient's gaps scaled to the pace it draws and the dates set to the real calendar, so a few stand some days past them), and each patient's first date is the real calendar's (mutant: the gaps not read off the zone's quantile function)."""
    other = _visits(900, 11, gap_days=(1, 120))
    twin = _apply(zone, other)
    firsts: "dict[str, str]" = {}
    gaps: "list[int]" = []
    previous: "dict[str, int]" = {}
    for key, cell in zip(twin[PERSON], twin["visit_date"]):
        moment = I.moment_of(cell)
        assert moment is not None and moment.kind == I.KIND_DATE
        day = moment.seconds // I.SECONDS_A_DAY
        if key in previous:
            gaps += [day - previous[key]]
        else:
            firsts[key] = cell
        previous[key] = day
    ordered = sorted(gaps)
    assert ordered[len(ordered) // 10] >= 25 and ordered[(9 * len(ordered)) // 10] <= 31
    assert 27 <= ordered[len(ordered) // 2] <= 29 and ordered[0] >= 15 and ordered[-1] <= 45
    real = _visits(900, 11)
    real_firsts: "dict[str, str]" = {}
    for key, cell in zip(real[PERSON], real["visit_date"]):
        if key not in real_firsts:
            real_firsts[key] = cell
    mine = sorted(firsts.values())
    theirs = sorted(real_firsts.values())
    for share in (0.25, 0.5, 0.75):
        a = I.moment_of(mine[int(share * len(mine))])
        b = I.moment_of(theirs[int(share * len(theirs))])
        assert a is not None and b is not None and abs(a.seconds - b.seconds) <= 30 * I.SECONDS_A_DAY


def test_the_long_patients_take_the_census() -> None:
    """A twin whose top patients were flattened to even lengths takes the real census of rows a patient back, each patient's fixed cells one value (mutant: no row moves)."""
    real = _visits(700, 3, long_tail=True)
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None
    counts: "dict[str, int]" = {}
    for key in real[PERSON]:
        counts[key] = counts[key] + 1 if key in counts else 1
    flat = _visits(700, 3, long_tail=True)
    keys = flat[PERSON]
    lengths: "dict[str, int]" = {}
    for key in keys:
        lengths[key] = lengths[key] + 1 if key in lengths else 1
    # The stand-in twin: the same rows, its long patients' rows handed round so none holds over 15.
    order = sorted(lengths, key=lambda key: -lengths[key])
    assert max(lengths.values()) > 30
    twin = _apply(made, _flattened(flat, 15))
    got: "dict[str, int]" = {}
    for key in twin[PERSON]:
        got[key] = got[key] + 1 if key in got else 1
    assert sorted(got.values()) == sorted(counts.values())
    for name in ("arm", "age"):
        per: "dict[str, set[str]]" = {}
        for key, cell in zip(twin[PERSON], twin[name]):
            per.setdefault(key, set()).add(cell)
        assert all(len(values) == 1 for values in per.values())
    assert order


def _flattened(columns: "dict[str, list[str]]", most: int) -> "dict[str, list[str]]":
    """The rows of patients over `most` rows handed one by one to the patients under `most`, as a flattened top band would make them."""
    keys = columns[PERSON]
    rows_of: "dict[str, list[int]]" = {}
    for row, key in enumerate(keys):
        rows_of.setdefault(key, []).append(row)
    extra: "list[int]" = []
    for key in rows_of:
        while len(rows_of[key]) > most:
            extra += [rows_of[key].pop()]
    for key in sorted(rows_of, key=lambda key: len(rows_of[key])):
        while extra and len(rows_of[key]) < most:
            rows_of[key] += [extra.pop()]
    out: "dict[str, list[str]]" = {name: [] for name in columns}
    for key in rows_of:
        first = rows_of[key][0]
        for place, row in enumerate(rows_of[key]):
            for name in columns:
                if name in (PERSON, "arm", "age"):
                    out[name] += [columns[name][first]]
                elif name == "visit":
                    out[name] += [f"{place + 1}"]
                else:
                    out[name] += [columns[name][row]]
    return out


def _levels(patients: int, seed: int, kind: str) -> "dict[str, list[str]]":
    """An invented visits table with no date: a bimodal random level (two groups of patients 30 apart) and a small noise,
    or a normal level with a random slope of 1.0 a visit; no arm effect on the slope."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in (PERSON, "arm", "visit", "sbp")}
    for p in range(patients):
        visits = 2 + min(18, int(r.expovariate(1 / 6.0)))
        arm = r.random() < 0.5
        if kind == "bimodal":
            level, slope, noise_sd = (15.0 if r.random() < 0.5 else -15.0) + r.gauss(0.0, 3.0), 0.0, 4.0
        else:
            level, slope, noise_sd = r.gauss(0.0, 12.0), r.gauss(0.0, 1.0), 8.0
        noise = r.gauss(0.0, noise_sd)
        for k in range(visits):
            if k:
                noise = 0.5 * noise + r.gauss(0.0, noise_sd * math.sqrt(0.75))
            for name, cell in ((PERSON, f"P{200000 + p}"), ("arm", "B" if arm else "A"), ("visit", f"{k + 1}"),
                               ("sbp", f"{138.0 + level + slope * k + noise:.0f}")):
                out[name] += [cell]
    return out


def _within_spread(columns: "dict[str, list[str]]") -> float:
    groups: "dict[str, list[float]]" = {}
    for key, cell in zip(columns[PERSON], columns["sbp"]):
        groups.setdefault(key, []).append(float(cell))
    squares = sum(sum((value - statistics.fmean(values)) ** 2 for value in values) for values in groups.values())
    return math.sqrt(squares / sum(len(values) - 1 for values in groups.values()))


def test_the_random_level_is_a_distribution_not_a_normal_spread() -> None:
    """A bimodal random level is kept as its shape, so a twin's patients stay in their own group: the spread within a patient within a quarter of the real (mutant: the shape read as the normal one, 5.0 against 3.6)."""
    real = _levels(1200, 3, "bimodal")
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None
    shape = {e["column"]: e for e in made["numbers"]}["sbp"]["level_shape"]
    assert shape[55] - shape[45] > 0.6
    twin = _apply(made, _shuffled_within_column(real, ("sbp",), 9))
    assert _within_spread(twin) < 1.25 * _within_spread(real), (_within_spread(real), _within_spread(twin))


def test_the_random_slope_is_read_with_each_patients_noise() -> None:
    """A slope spread of 1.0 a visit is read within 0.2 of it, weighing each patient's line by its noise (mutant: the lines read as if they held no noise)."""
    real = _levels(1500, 33, "slope")
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None
    entry = {e["column"]: e for e in made["numbers"]}["sbp"]
    assert entry["axis"] == I.AXIS_POSITION and entry["scale"] == I.SCALE_LINEAR
    per_visit = entry["slope_sd"] / entry["time_spread"] * entry["spread"]
    assert abs(per_visit - 1.0) < 0.2, per_visit


def test_every_dealt_column_keeps_its_own_cells(visits: "dict[str, list[str]]", zone: "dict[str, object]") -> None:
    """The repeated columns are dealt, never written: each keeps its multiset of cells (mutant: a dealt cell written from its latent score)."""
    lost = _shuffled_within_column(visits, ("sbp", "event"), 13)
    twin = _apply(zone, lost)
    for name in ("sbp", "event"):
        assert sorted(twin[name]) == sorted(lost[name])
    assert twin["sbp"] != lost["sbp"]


def test_the_twin_is_one_at_a_seed_and_another_at_another(visits: "dict[str, list[str]]", zone: "dict[str, object]") -> None:
    """The same zone, twin and seed give the same cells; another seed other cells (mutant: the stream seeded without the twin's seed)."""
    lost = _shuffled_within_column(visits, ("sbp", "event"), 13)
    assert _apply(zone, lost, 4) == _apply(zone, lost, 4)
    assert _apply(zone, lost, 4)["sbp"] != _apply(zone, lost, 5)["sbp"]


def _keyed(patients: int, seed: int) -> "dict[str, list[str]]":
    """An invented charting table: an item key; item A a value with a patient level and a trend over the hours, written
    in two units (on a few rows in tenths) with a copy of the value beside it; item B a value of its own; item C words."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in (PERSON, "item", "value", "copy", "unit", "taken_at")}
    for p in range(patients):
        level = r.gauss(0.0, 10.0)
        start = 18000 * 1440 + r.randrange(500 * 1440)
        moments = sorted(r.randrange(72 * 60) for _k in range(1 + int(r.expovariate(1 / 12.0))))
        for minutes in moments:
            item = r.choice("AAABC")
            if item == "A":
                value = 80.0 + level - 0.08 * minutes / 60.0 + r.gauss(0.0, 8.0)
                tenths = r.random() < 0.08
                text = f"{value / 10.0:.1f}" if tenths else f"{value:.0f}"
                unit = "per ten" if tenths else "per one"
            elif item == "B":
                text, unit = f"{r.gauss(17.0, 3.0):.0f}", "per minute"
            else:
                text, unit = r.choice(("alert", "voice", "pain")), ""
            moment = start + minutes
            year, month, date = I.civil_from_days(moment // 1440)
            for name, cell in ((PERSON, f"Q{5000 + p}"), ("item", item), ("value", text), ("copy", text), ("unit", unit),
                               ("taken_at", f"{year:04d}-{month:02d}-{date:02d} {(moment % 1440) // 60:02d}:{moment % 60:02d}")):
                out[name] += [cell]
    return out


def _icc(columns: "dict[str, list[str]]") -> float:
    """One-way intraclass correlation of item A's values, each written back to one unit."""
    groups: "dict[str, list[float]]" = {}
    for key, item, value, unit in zip(columns[PERSON], columns["item"], columns["value"], columns["unit"]):
        if item == "A":
            groups.setdefault(key, []).append(float(value) * (10.0 if unit == "per ten" else 1.0))
    kept = [values for values in groups.values() if len(values) >= 2]
    grand = statistics.fmean([value for values in kept for value in values])
    within = sum(sum((value - statistics.fmean(values)) ** 2 for value in values) for values in kept)
    within_df = sum(len(values) - 1 for values in kept)
    n0 = statistics.fmean([len(values) for values in kept])
    between = sum(len(values) * (statistics.fmean(values) - grand) ** 2 for values in kept) / (len(kept) - 1)
    mw = within / within_df
    return max(0.0, (between - mw) / n0) / (max(0.0, (between - mw) / n0) + mw)


def test_a_keyed_tables_values_follow_their_keys_trajectory() -> None:
    """Item A's patient level comes back on a twin that lost it, each value with its unit and its copy on its row (mutant: the value dealt alone, not its row's content)."""
    real = _keyed(800, 41)
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None and made["key"] == "item"
    entries = {entry["level"]: entry for entry in made["keys"]}
    assert "A" in entries and entries["A"]["unit"] == "unit"
    lost = dict(real)
    rows_a = [row for row, item in enumerate(real["item"]) if item == "A"]
    shuffled = list(rows_a)
    random.Random(2).shuffle(shuffled)
    for name in ("value", "copy", "unit"):
        cells = list(real[name])
        for row, source in zip(rows_a, shuffled):
            cells[row] = real[name][source]
        lost[name] = cells
    assert _icc(lost) < 0.1 < _icc(real)
    twin = _apply(made, lost)
    assert twin["value"] == twin["copy"]

    def contents(columns: "dict[str, list[str]]") -> "list[tuple[str, str, str]]":
        return sorted((v, u, i) for v, u, i in zip(columns["value"], columns["unit"], columns["item"]))

    assert contents(twin) == contents(lost)
    assert twin["value"] != lost["value"]
    assert _icc(twin) > 0.6 * _icc(real), (_icc(real), _icc(twin))


def test_the_record_holds_the_zone_inside_and_refuses_another_tables(tmp_path: pathlib.Path, zone: "dict[str, object]", visits: "dict[str, list[str]]") -> None:
    """The zone is written into the inside record (marker first, owner-only) and read back for the same table only (mutant: the table's columns and rows not checked on reading)."""
    private = tmp_path / "private"
    places = inside.Places(private, (), (), "posix")
    names = list(visits)
    written = I.write_zone(zone, "visits", len(visits[PERSON]), names, places)
    assert written is not None and inside.carries_marker(written.path)
    assert I.zone_of_record("visits", names, len(visits[PERSON]), places) == json.loads(json.dumps(zone))
    assert I.zone_of_record("visits", names[:-1], len(visits[PERSON]), places) is None
    assert I.zone_of_record("visits", names, len(visits[PERSON]) + 1, places) is None
    assert I.zone_of_record("clinic", names, len(visits[PERSON]), places) is None


def test_a_twin_without_its_patients_is_left_as_made(zone: "dict[str, object]", visits: "dict[str, list[str]]") -> None:
    """A twin with a row naming no patient, or without the zone's person column, is not touched (mutant: the empty key read as a patient)."""
    blank = {name: list(cells) for name, cells in visits.items()}
    blank[PERSON][3] = ""
    got = I.applied(zone, list(blank), blank, 0)
    assert got.columns == {} and got.order is None
    other = {name: cells for name, cells in visits.items() if name != PERSON}
    assert I.applied(zone, list(other), other, 0).columns == {}


def test_the_commands_write_the_zone_inside_and_the_twin_follows_it(tmp_path: pathlib.Path, monkeypatch: "pytest.MonkeyPatch") -> None:
    """Route S on an invented visits table with the patient layer on: `profile` writes the zone into the inside record
    (marker first, owner-only, nothing of it in the description) and `generate` makes the twin's patients take the real
    census of rows a patient, which the walk alone flattens (mutant: generate's hook left out)."""
    import reliability_battery as B
    import reliability_tables as T

    from synthtwin import cli, installation

    def places() -> inside.Places:
        return inside.Places(pathlib.Path(installation.data_folder(), inside.FOLDER), (), (), installation.system_name())

    monkeypatch.setattr(cli, "_PATIENT_LAYER_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", places)
    text = T.text("T2", 20000, 2)
    product = B.make_twins(pathlib.Path(f"{tmp_path}"), "T2", text, (0,), True)
    assert product.errors == {}
    # The zone joins the record bound to the description's place and bytes (Codex's review of batch 4w, item 14).
    record = cli._inside_record_at(pathlib.Path(f"{tmp_path}", "out", "visits-profile.json"),
                                   pathlib.Path(f"{tmp_path}", "installation", "synthtwin", inside.FOLDER))
    assert inside.carries_marker(record) and I.ZONE in inside.load_record(record)["zones"]  # type: ignore[operator]
    if os.name != "nt":
        assert record.stat().st_mode & 0o077 == 0
    description = pathlib.Path(f"{tmp_path}", "out", "visits-profile.json").read_text(encoding="utf-8")
    assert I.ZONE not in json.loads(description) and inside.MARKER not in description

    def census(body: str) -> "list[int]":
        counts: "dict[str, int]" = {}
        for line in body.splitlines()[1:]:
            key = line.split(",")[0]
            counts[key] = counts[key] + 1 if key in counts else 1
        return sorted(counts.values())

    assert census(product.twins[0]) == census(text)


def test_the_fits_read_whole_patients_up_to_their_bound(visits: "dict[str, list[str]]", monkeypatch: "pytest.MonkeyPatch") -> None:
    """Past `FIT_ROWS` rows the fits read whole patients up to the bound, the same ones every time, and still read the yes/no outcome's patient (mutant: every patient read whatever the bound)."""
    rows_of: "dict[str, list[int]]" = {}
    for row, key in enumerate(visits[PERSON]):
        rows_of.setdefault(key, []).append(row)
    ordered = list(rows_of.values())
    monkeypatch.setattr(I, "FIT_ROWS", 2000)
    sample = I._fit_sample(ordered)
    assert sample == I._fit_sample(ordered)
    assert all(kept == whole or kept == [] for kept, whole in zip(sample, ordered))
    assert 1800 <= sum(len(kept) for kept in sample) <= 2000
    made = I.zone_from_columns(visits, PERSON, (PERSON,))
    assert made is not None
    entry = {e["column"]: e for e in made["binaries"]}["event"]
    assert abs(entry["latent_corr"] - 0.81 / 1.81) < 0.2


def test_the_two_steps_compose_to_the_whole(visits: "dict[str, list[str]]", zone: "dict[str, object]") -> None:
    """The timing step, then the dealing step on its twin, give the cells of both at once, so another zone's step may stand between them (mutant: the dealing step run within the timing step)."""
    lost = _shuffled_within_column(visits, ("sbp", "event", "visit_date"), 17)
    names = list(lost)
    first = I.applied(json.loads(json.dumps(zone)), names, lost, 6, dealing=False)
    middle = {name: list(cells) for name, cells in first.columns.items()}
    assert sorted(middle["sbp"]) == sorted(lost["sbp"]) and middle["sbp"] != _apply(zone, lost, 6)["sbp"]
    second = I.applied(json.loads(json.dumps(zone)), names, middle, 6, timing=False)
    whole = I.applied(json.loads(json.dumps(zone)), names, lost, 6)
    assert second.columns == whole.columns


def test_a_zone_that_cannot_be_read_leaves_the_commands_whole(tmp_path: pathlib.Path, monkeypatch: "pytest.MonkeyPatch") -> None:
    """A producer that raises on a table leaves `profile` and `generate` to finish as before, with no record written (mutant: the producer's error let through)."""
    import reliability_battery as B
    import reliability_tables as T

    from synthtwin import cli, installation

    def places() -> inside.Places:
        return inside.Places(pathlib.Path(installation.data_folder(), inside.FOLDER), (), (), installation.system_name())

    def broken(columns: "dict[str, list[str]]", person: str, identifiers: "tuple[str, ...]" = ()) -> "dict[str, object] | None":
        raise ValueError("an invented failure of the producer")

    monkeypatch.setattr(cli, "_PATIENT_LAYER_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", places)
    monkeypatch.setattr(I, "zone_from_columns", broken)
    product = B.make_twins(pathlib.Path(f"{tmp_path}"), "T2", T.text("T2", 20000, 4), (0,), True)
    assert product.errors == {} and 0 in product.twins
    # No zone joins the record bound to the description (Codex's review of batch 4w, item 14).
    record = cli._inside_record_at(pathlib.Path(f"{tmp_path}", "out", "visits-profile.json"),
                                   pathlib.Path(f"{tmp_path}", "installation", "synthtwin", inside.FOLDER))
    assert not inside.carries_marker(record) or I.ZONE not in inside.load_record(record)["zones"]  # type: ignore[operator]


@pytest.fixture(scope="module", autouse=True)
def _inside_record_switched_on() -> "typing.Iterator[None]":
    """The inside record's sub-switch is on for this file (`cli._inside_record_switched_on`)."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("synthtwin.cli._INSIDE_RECORD_SHIPPED", True)
        yield


def _skew_of(values: "list[float]") -> float:
    centre = statistics.fmean(values)
    spread = statistics.pstdev(values)
    return statistics.fmean([((value - centre) / spread) ** 3 for value in values])


def _first_two_correlation(columns: "dict[str, list[str]]") -> float:
    first: "dict[str, float]" = {}
    second: "dict[str, float]" = {}
    for key, visit, cell in zip(columns[PERSON], columns["visit"], columns["sbp"]):
        if visit == "1":
            first[key] = float(cell)
        elif visit == "2":
            second[key] = float(cell)
    both = [key for key in first if key in second]
    return statistics.correlation([first[key] for key in both], [second[key] for key in both])


def test_a_number_skewed_only_by_its_trends_is_read_on_its_linear_scale() -> None:
    """Lane STATS-C. A pressure whose one arm falls over many visits is skewed as a column (past `SKEW_CUT`) while what
    the trends leave is not: it is read on its linear scale, and the twin keeps the first two visits' correlation and
    the spread of a patient's change between them (mutant: the scale read on the column's own skew, the normal
    scores pressing the long patients' late values together)."""
    real = _visits(1400, 21, long_tail=True)
    assert abs(_skew_of([float(cell) for cell in real["sbp"]])) >= I.SKEW_CUT
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None
    entry = {e["column"]: e for e in made["numbers"]}["sbp"]
    assert entry["scale"] == I.SCALE_LINEAR, entry["scale"]
    twin = _apply(made, _shuffled_within_column(real, ("sbp", "event"), 13))
    assert abs(_first_two_correlation(twin) - _first_two_correlation(real)) < 0.03, (
        _first_two_correlation(twin), _first_two_correlation(real))


def _of_patients(columns: "dict[str, list[str]]", name: str) -> "list[float]":
    """Each patient's mean of a number, the patients in the order the rows bring them."""
    sums: "dict[str, list[float]]" = {}
    for key, cell in zip(columns[PERSON], columns[name]):
        held = sums.setdefault(key, [0.0, 0.0])
        held[0] += float(cell)
        held[1] += 1.0
    return [total / count for total, count in sums.values()]


def test_two_numbers_that_rise_together_take_nothing_from_a_pressure_and_a_weight() -> None:
    """Plan P4-D732. A study week and the months since enrolment rise together with every visit, each with a slope tied to
    its own level: with a slope and another number's level taken as unrelated, no draw has that table of correlations, and
    every one of them was shrunk until one did, the pressure's with the weight too (in 0.1.0 as well: an invented table's
    age against pressure .575 came out at .35)."""
    r = random.Random(4)
    real = _visits(1000, 17, slope_sd=0.2)
    real["weight"], real["week"], real["months"] = [], [], []
    start: "dict[str, tuple[int, float, float, int]]" = {}
    for key, date, visit, pressure in zip(real[PERSON], real["visit_date"], real["visit"], real["sbp"]):
        moment = I.moment_of(date)
        assert moment is not None
        day = int(moment.seconds // 86400)
        if key not in start:
            start[key] = (day, 80.0 + 0.55 * (float(pressure) - 138.0) + r.gauss(0.0, 8.0), r.gauss(0.0, 0.05), r.randrange(0, 400))
        opened, weight, gaining, late = start[key]
        real["weight"] += [f"{weight + gaining * int(visit) + r.gauss(0.0, 1.0):.1f}"]
        # ...a patient enrolled later is seen more often: the weeks' levels and their slopes go together.
        week = (day - opened) / 7.0 * (1.0 + late / 400.0) + late / 10.0
        real["week"] += [f"{week:.1f}"]
        real["months"] += [f"{week / 4.345 + r.gauss(0.0, 0.05):.2f}"]
    made = I.zone_from_columns(real, PERSON, (PERSON,))
    assert made is not None
    names = [entry["column"] for entry in made["numbers"]]
    assert {"sbp", "weight", "week", "months"} <= set(names)
    twin = _apply(made, _shuffled_within_column(real, ("sbp", "weight", "week", "months", "event"), 13))
    truth = statistics.correlation(_of_patients(real, "sbp"), _of_patients(real, "weight"))
    kept = statistics.correlation(_of_patients(twin, "sbp"), _of_patients(twin, "weight"))
    assert truth > 0.45
    # Break: `_ties_worked_out` left out of `_numbers_dealt`, and `_slopes_with_levels` with it.
    assert kept > 0.85 * truth, (kept, truth)


def test_a_possible_table_of_levels_and_slopes_stands_as_it_is() -> None:
    """The table of the levels and the slopes is changed only where no draw has it, and never in its levels (a record
    without the ties inside a patient, written before plan P4-D914)."""
    levels = [[1.0, 0.575, 0.02, 0.02], [0.575, 1.0, 0.03, 0.03], [0.02, 0.03, 1.0, 0.99], [0.02, 0.03, 0.99, 1.0]]

    def joint(own: "list[float]") -> "list[list[float]]":
        size = len(own)
        out = [[1.0 if a == b else 0.0 for b in range(2 * size)] for a in range(2 * size)]
        for a in range(size):
            out[a][size + a] = out[size + a][a] = own[a]
            for b in range(size):
                out[a][b] = levels[a][b]
        return out

    possible, impossible = joint([0.0, -0.3, 0.05, 0.05]), joint([0.0, -0.3, 0.8, 0.8])
    assert I.cholesky(possible, 1e-9) is not None and I.cholesky(impossible, 1e-9) is None
    assert I._slopes_with_levels(possible) is possible
    assert I.positive_correlation(impossible)[0][1] < 0.5
    mended = I._slopes_with_levels(impossible)
    kept = I.positive_correlation(mended)
    assert kept == mended
    assert [[kept[a][b] for b in range(4)] for a in range(4)] == levels
    assert [round(kept[a][4 + a], 9) for a in range(4)] == [0.0, -0.3, 0.8, 0.8]


def test_lines_that_go_together_are_a_table_a_draw_has() -> None:
    """Plan P4-D914. The levels go together as asked, each slope with its own level as kept, and what the slopes hold
    beyond their levels as asked: possible where the table with noughts in those places is not (plan P4-D732's case)."""
    levels = [[1.0, 0.575, 0.02, 0.02], [0.575, 1.0, 0.03, 0.03], [0.02, 0.03, 1.0, 0.99], [0.02, 0.03, 0.99, 1.0]]
    own = [0.0, -0.3, 0.8, 0.8]
    drawn = I._lines_together(levels, levels, own)
    assert I.positive_correlation(drawn) == drawn
    assert [line[:4] for line in drawn[:4]] == levels
    assert [round(drawn[a][4 + a], 9) for a in range(4)] == own
    assert abs(drawn[6][7] - 0.99) < 1e-9 and abs(drawn[2][7] - 0.99 * 0.8) < 1e-9
    against = [[1.0 if a == b else -value for b, value in enumerate(line)] for a, line in enumerate(levels)]
    assert I._lines_together(levels, against, own)[4][5] < -0.5


def _measures(patients: int, visits: int, seed: int) -> "dict[str, list[str]]":
    """An invented clinic: a heart's ejection fraction and its hormone read one illness, which comes and goes from visit
    to visit; hemoglobin and hematocrit one blood sample; the weight is the patient's own."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in (
        PERSON, "visit_date", "ejection", "hormone", "hemoglobin", "hematocrit", "weight")}
    for p in range(patients):
        ill, blood, weight, day = r.gauss(0.0, 1.0), r.gauss(0.0, 1.0), r.gauss(80.0, 14.0), 17900 + r.randrange(900)
        for visit in range(visits):
            if visit:
                ill = 0.8 * ill + r.gauss(0.0, 0.6)
                blood = 0.8 * blood + r.gauss(0.0, 0.6)
            day += r.randrange(20, 60)
            year, month, date = I.civil_from_days(day)
            sample = 12.6 + 1.7 * blood
            for name, cell in ((PERSON, f"P{100000 + p}"), ("visit_date", f"{year:04d}-{month:02d}-{date:02d}"),
                               ("ejection", f"{round(48.0 - 8.0 * ill + r.gauss(0.0, 6.0))}"),
                               ("hormone", f"{6.0 + 0.7 * ill + r.gauss(0.0, 0.5):.2f}"),
                               ("hemoglobin", f"{sample + r.gauss(0.0, 0.15):.1f}"),
                               ("hematocrit", f"{3.0 * sample + r.gauss(0.0, 1.0):.1f}"),
                               ("weight", f"{weight + r.gauss(0.0, 2.0):.1f}")):
                out[name] += [cell]
    return out


MEASURES = ("ejection", "hormone", "hemoglobin", "hematocrit", "weight")
SIGNS = ("pressure", "pulse", "sugar", "insulin", "temperature", "breaths")


def _signs(patients: int, visits: "tuple[int, int]", seed: int, blank: float = 0.0) -> "dict[str, list[str]]":
    """An invented ward: a pressure and a pulse high in the same patients (.8) that move against each other from visit to
    visit (-.7); a sugar and an insulin that go together between patients alone (.8); a temperature and a breathing rate
    that do so from visit to visit alone (.8). Some of the cells ``blank``."""
    r = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in (PERSON, "visit_date", *SIGNS)}
    scale = {"pressure": (134.0, 13.0, 9.0), "pulse": (76.0, 9.0, 7.0), "sugar": (152.0, 26.0, 21.0),
             "insulin": (32.0, 9.0, 7.0), "temperature": (98.4, 0.5, 0.6), "breaths": (18.0, 2.6, 2.4)}
    pairs = (("pressure", "pulse", 0.8, -0.7), ("sugar", "insulin", 0.8, 0.0), ("temperature", "breaths", 0.0, 0.8))
    for p in range(patients):
        day, level = 17900 + r.randrange(900), {}
        for first, second, between, _inside in pairs:
            level[first] = r.gauss(0.0, 1.0)
            level[second] = between * level[first] + math.sqrt(1.0 - between * between) * r.gauss(0.0, 1.0)
        for _visit in range(r.randint(*visits)):
            day += r.randrange(20, 60)
            year, month, date = I.civil_from_days(day)
            out[PERSON] += [f"P{100000 + p}"]
            out["visit_date"] += [f"{year:04d}-{month:02d}-{date:02d}"]
            for first, second, _between, within in pairs:
                now = r.gauss(0.0, 1.0)
                beside = within * now + math.sqrt(1.0 - within * within) * r.gauss(0.0, 1.0)
                for name, part in ((first, now), (second, beside)):
                    centre, own, moves = scale[name]
                    out[name] += ["" if r.random() < blank else f"{centre + own * level[name] + moves * part:.1f}"]
    return out


def _change(columns: "dict[str, list[str]]", first: str, second: str) -> float:
    """The correlation of what two numbers gained from a patient's first visit to the last."""
    by_patient: "dict[str, list[tuple[float, float]]]" = {}
    for key, x, y in zip(columns[PERSON], columns[first], columns[second]):
        by_patient.setdefault(key, []).append((float(x), float(y)))
    gained = [(line[-1][0] - line[0][0], line[-1][1] - line[0][1]) for line in by_patient.values()]
    return statistics.correlation([x for x, _y in gained], [y for _x, y in gained])


def _ties(columns: "dict[str, list[str]]", first: str, second: str) -> "tuple[float, float, float]":
    """Two numbers' correlation over the rows, over the patients' averages and inside a patient, on the rows holding both."""
    by_patient: "dict[str, list[tuple[float, float]]]" = {}
    for key, x, y in zip(columns[PERSON], columns[first], columns[second]):
        if x and y:
            by_patient.setdefault(key, []).append((float(x), float(y)))
    lines = [line for line in by_patient.values() if len(line) > 1]
    means = [(statistics.fmean(x for x, _y in line), statistics.fmean(y for _x, y in line)) for line in lines]
    off = [(x - mean_x, y - mean_y) for line, (mean_x, mean_y) in zip(lines, means) for x, y in line]
    rows = [pair for line in by_patient.values() for pair in line]
    over, between, inside = (statistics.correlation([x for x, _y in pairs], [y for _x, y in pairs]) for pairs in (rows, means, off))
    return over, between, inside


@pytest.fixture(scope="module")
def measured() -> "tuple[dict[str, list[str]], dict[str, list[str]]]":
    """Such a clinic of five visits a patient, and its twin."""
    real = _measures(1200, 5, 3)
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None and {entry["column"] for entry in zone["numbers"]} == set(MEASURES)
    return real, _apply(zone, _shuffled_within_column(real, MEASURES, 13), 1)


def test_two_measures_of_one_illness_go_together(measured: "tuple[dict[str, list[str]], dict[str, list[str]]]") -> None:
    """Plan P4-D914. The real ties are about -.65 over the visits, -.87 over the patients' averages and -.39 inside a
    patient; 0.1.0 wrote about -.67, -.76 and -.55, and since plan P4-D732 -.55, -.53 and -.57. (Break: `_put_right`
    left out of `_numbers_dealt`; its averages mixed as its visits are.)"""
    real, twin = measured
    truth, kept = _ties(real, "ejection", "hormone"), _ties(twin, "ejection", "hormone")
    assert truth[0] < -0.6 and truth[1] < -0.8 and truth[2] > -0.45
    assert abs(kept[0] - truth[0]) < 0.03, (kept, truth)
    assert abs(kept[1] - truth[1]) < 0.04, (kept, truth)
    assert abs(kept[2] - truth[2]) < 0.04, (kept, truth)
    assert abs(_change(twin, "ejection", "hormone") - _change(real, "ejection", "hormone")) < 0.08


def test_two_readings_of_one_blood_sample_stay_together(
        measured: "tuple[dict[str, list[str]], dict[str, list[str]]]") -> None:
    """Plan P4-D914. Hemoglobin and hematocrit go together at .98; one read as patients who differ and the other as visits
    that do, they came out at .6 to .8 in 0.1.0 too. The weight still goes with neither. (Break: `TIE_MOST` not handed
    to `_cross_correlation`.)"""
    real, twin = measured
    for truth, kept in zip(_ties(real, "hemoglobin", "hematocrit"), _ties(twin, "hemoglobin", "hematocrit")):
        assert truth > 0.92 and abs(kept - truth) < 0.025, (kept, truth)
    for name in ("ejection", "hormone", "hemoglobin", "hematocrit"):
        assert abs(_ties(twin, name, "weight")[0]) < 0.08


@pytest.mark.parametrize(("visits", "blank"), [((5, 5), 0.0), ((1, 12), 1.0 / 3.0)])
def test_numbers_move_together_inside_a_patient_as_they_do_in_the_table(visits: "tuple[int, int]", blank: float) -> None:
    """Plan P4-D914. A pressure and a pulse high in the same patients that move AGAINST each other from visit to visit
    moved together in every version before (+.3 for -.7), and a tie between patients alone, or from visit to visit alone,
    stood at half in both. (Break: the inside tie left out of `_put_right`.)"""
    real = _signs(1500, visits, 4, blank)
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None and {entry["column"] for entry in zone["numbers"]} == set(SIGNS)
    twin = _apply(zone, _shuffled_within_column(real, SIGNS, 13), 1)
    for first, second, within in (("pressure", "pulse", -0.7), ("sugar", "insulin", 0.0), ("temperature", "breaths", 0.8),
                                  ("pressure", "sugar", 0.0)):
        truth, kept = _ties(real, first, second), _ties(twin, first, second)
        assert abs(truth[2] - within) < 0.05
        assert abs(kept[2] - truth[2]) < 0.08, (first, second, kept, truth)
        assert abs(kept[0] - truth[0]) < 0.07, (first, second, kept, truth)


def test_ties_that_contradict_each_other_are_all_weakened_and_none_turned() -> None:
    """Plan P4-D914. Three numbers of which every patient has two alone: the first goes with the second (.9), the second
    with the third (.9) and the first AGAINST the third (-.9), which no numbers read together can do. The draw has one
    table for all, so all three ties are made weaker by the same share until they fit; each keeps its sign."""
    r = random.Random(6)
    real: "dict[str, list[str]]" = {name: [] for name in (PERSON, "visit_date", "first", "second", "third")}
    for p in range(1500):
        day, own, sign = 17900 + r.randrange(900), r.gauss(0.0, 1.0), -1.0 if p % 3 == 2 else 1.0
        held = (("first", "second"), ("second", "third"), ("first", "third"))[p % 3]
        for _visit in range(5):
            day += r.randrange(20, 60)
            year, month, date = I.civil_from_days(day)
            now = own + r.gauss(0.0, 0.8)
            cells = {held[0]: f"{50.0 + 10.0 * now + r.gauss(0.0, 2.0):.1f}", held[1]: f"{50.0 + sign * 10.0 * now + r.gauss(0.0, 2.0):.1f}"}
            real[PERSON] += [f"P{100000 + p}"]
            real["visit_date"] += [f"{year:04d}-{month:02d}-{date:02d}"]
            for name in ("first", "second", "third"):
                real[name] += [cells[name] if name in cells else ""]
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None
    kept_ties = typing.cast("list[list[float]]", zone["inside_corr"])
    assert I.cholesky(kept_ties, 1e-9) is None and kept_ties[0][1] > 0.85 and kept_ties[0][2] < -0.85
    twin = _apply(zone, {name: list(cells) for name, cells in real.items()}, 1)
    for first, second, sign in (("first", "second", 1.0), ("second", "third", 1.0), ("first", "third", -1.0)):
        for tie in _ties(twin, first, second):
            assert 0.2 < sign * tie < 0.85, (first, second, _ties(twin, first, second))


def test_ties_no_draw_has_are_neared_as_far_as_one_goes() -> None:
    """Plan P4-D914. Ties that a draw has are taken as they are; of ties that contradict each other the drawing goes half the
    way (.45 for .9 here) with every sign kept, and does not leave the numbers as they were drawn. (Break: the ties aimed at
    handed on by `_as_far_as_possible` though no draw has them.)"""
    drawn = [[1.0 if a == b else 0.0 for b in range(3)] for a in range(3)]
    possible = [[1.0, 0.9, 0.8], [0.9, 1.0, 0.7], [0.8, 0.7, 1.0]]
    against = [[1.0, 0.9, 0.9], [0.9, 1.0, -0.9], [0.9, -0.9, 1.0]]
    for asked, share in ((possible, 1.0), (against, 0.5)):
        near, made = I._as_far_as_possible(drawn, asked), I._seen_through(I._triangle_to(drawn, asked), drawn)
        for a in range(3):
            for b in range(3):
                assert abs(near[a][b] - (1.0 if a == b else share * asked[a][b])) < 1e-9
                assert abs(made[a][b] - near[a][b]) < 1e-6


def test_the_record_keeps_one_number_a_pair_inside_a_patient_and_only_over_enough_of_them() -> None:
    """Plan P4-D914. `inside_corr` holds one correlation for each two numbers, over the rows that hold both of patients with
    two such rows or more; nought where fewer than `PATIENTS_AT_LEAST` patients have them; no patient, no row, no value.
    A keyed table's record holds none."""
    few = [{row: float(row % 7) for row in range(4 * I.PATIENTS_AT_LEAST - 4)}, {row: float(row % 7) for row in range(4 * I.PATIENTS_AT_LEAST)}]
    patients = [[4 * p + k for k in range(4)] for p in range(I.PATIENTS_AT_LEAST)]
    assert I._inside_correlation(few, patients) == [[1.0, 0.0], [0.0, 1.0]]
    few[0].update({row: float(row % 7) for row in range(4 * I.PATIENTS_AT_LEAST)})
    assert I._inside_correlation(few, patients)[0][1] == I.TIE_MOST
    alone = [{4 * p: float(p) for p in range(200)}, {4 * p: float(p) for p in range(200)}]
    assert I._inside_correlation(alone, [[4 * p + k for k in range(4)] for p in range(200)])[0][1] == 0.0
    real = _signs(300, (4, 4), 9)
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None
    held = typing.cast("list[list[float]]", zone["inside_corr"])
    assert len(held) == len(typing.cast("list[object]", zone["numbers"])) and all(len(line) == len(held) for line in held)
    assert all(held[a][b] == held[b][a] and abs(held[a][b]) <= I.TIE_MOST or a == b for a in range(len(held)) for b in range(len(held)))
    second = random.Random(2)
    real["place"] = [second.choice(("clinic", "phone", "home")) for _cell in real["pulse"]]
    keyed = I.zone_from_columns(real, PERSON, (PERSON,))
    assert keyed is not None and keyed["keyed"] and "inside_corr" not in keyed


def test_a_record_written_before_is_drawn_as_it_was(
        measured: "tuple[dict[str, list[str]], dict[str, list[str]]]", monkeypatch: pytest.MonkeyPatch) -> None:
    """Plan P4-D914. A record without the ties inside a patient is still read, and its twin is the one it had, cell for
    cell."""
    real, twin = measured
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None
    del zone["inside_corr"]
    ties = typing.cast("list[list[float]]", zone["within_corr"])
    zone["within_corr"] = [[value if a == b else max(-I.CORR_MOST, min(I.CORR_MOST, value)) for b, value in enumerate(line)]
                           for a, line in enumerate(ties)]

    def never(*_given: object) -> typing.NoReturn:
        raise AssertionError("nothing is worked out where the record holds no tie inside a patient")

    monkeypatch.setattr(I, "_ties_worked_out", never)
    before = _apply(zone, _shuffled_within_column(real, MEASURES, 13), 1)
    said = "".join(f"{cell}\n" for name in MEASURES for cell in before[name])
    assert hashlib.sha256(said.encode("utf-8")).hexdigest()[:16] == "0abc9bc934ad3c73"
    assert before["hormone"] != twin["hormone"]


def test_the_averages_of_patients_seen_equally_often_do_not_lean(
        measured: "tuple[dict[str, list[str]], dict[str, list[str]]]") -> None:
    """Plan P4-D914. Where every patient holds as many visits, each is read as well as the next, and the shape of the
    levels was read on the half with the HIGHER ones: the patients' averages leaned (a skew of about .3 for 0) and none
    stood far below. (Break: `whole` not handed to `_reliable`.)"""
    alike = [(0.6, float(k)) for k in range(200)]
    assert I._reliable(alike, True) == [value for _reliability, value in alike]
    assert I._reliable(alike) == [value for _reliability, value in alike[100:]]
    better = [(0.5 + k / 1000.0, float(-k)) for k in range(200)]
    assert I._reliable(better, True) == I._reliable(better) == [value for _reliability, value in better[100:]]
    real, twin = measured
    assert abs(_skew_of(_of_patients(real, "ejection"))) < 0.15
    assert abs(_skew_of(_of_patients(twin, "ejection"))) < 0.17


@pytest.mark.parametrize(("first", "second"), [(0.0, 0.0), (0.6, 0.6), (0.9, 0.2), (-0.3, 0.7)])
def test_what_two_noises_share_is_counted_as_they_are_drawn(first: float, second: float) -> None:
    """Plan P4-D914. Two noises of one shock a row, each remembering its own: what they share over the rows, and over the
    rows off their patient's mean, against the draw's own recursion written out as a table a patient. (Break: the shares
    of a noise that had always run, `now` begun at `step / (1 - first * second)`.)"""
    visits = [0, 5, 0, 3, 0, 0, 2]
    over = means = rows = 0.0
    for count in range(1, len(visits)):
        weights = [[(1.0 if s == 0 else math.sqrt(1.0 - lag * lag)) * lag ** (t - s) if s <= t else 0.0 for s in range(count)]
                   for lag in (first, second) for t in range(count)]
        shared = [[math.fsum([x * y for x, y in zip(weights[t], weights[count + u])]) for u in range(count)] for t in range(count)]
        rows += visits[count] * count
        over += visits[count] * math.fsum([shared[t][t] for t in range(count)])
        means += visits[count] * math.fsum([value for line in shared for value in line]) / count
    got = I._noises_together(first, second, visits)
    assert abs(got[0] - over / rows) < 1e-12 and abs(got[1] - (over - means) / rows) < 1e-12


def test_averages_and_the_rows_off_them_are_put_right_apart() -> None:
    """Plan P4-D914. Numbers whose averages go together one way and whose rows off them do another, each brought to the tie
    asked for with its spread as it was; one that never moves inside a patient is mixed with no other there. And two
    readings of one blood sample, one read as patients who differ and the other as visits that do: averages that go
    together wholly leave the rows at .58, and what is missing is put right on both alike. (Break: `SPREAD_LEAST` not
    asked, which divides by next to nothing; `_put_right` without its last triangle.)"""
    over = [[1.0, 0.3, 0.2], [0.3, 1.0, 0.1], [0.2, 0.1, 1.0]]
    inner = [[0.5, 0.25, 0.0], [0.25, 0.4, 0.0], [0.0, 0.0, 1e-18]]
    rows = [[1.0, 0.1, 0.3], [0.1, 1.0, -0.2], [0.3, -0.2, 1.0]]
    inside = [[1.0, -0.6, 0.4], [-0.6, 1.0, 0.4], [0.4, 0.4, 1.0]]
    averages, visits = I._put_right(over, inner, rows, inside)
    between = [[over[a][b] - inner[a][b] for b in range(3)] for a in range(3)]
    first, second = I._seen_through(averages, between), I._seen_through(visits, inner)
    for a in range(3):
        for b in range(3):
            assert abs(first[a][b] + second[a][b] - rows[a][b]) < 1e-6
    assert abs(second[0][1] / math.sqrt(second[0][0] * second[1][1]) + 0.6) < 1e-6
    assert visits[2] == [0.0, 0.0, 1.0] or max(abs(visits[2][0]), abs(visits[2][1])) < 1e-6
    for order in ((0, 1, 2), (2, 1, 0)):
        _over, still = I._put_right(*[[[table[a][b] for b in order] for a in order] for table in (over, inner, rows, inside)])
        assert max(abs(value) for line in still for value in line) < 5.0
    alone, moves = [[1.0, 0.0], [0.0, 1.0]], [[0.9, 0.0], [0.0, 0.1]]
    averages, visits = I._put_right(alone, moves, [[1.0, 0.98], [0.98, 1.0]], [[1.0, 0.94], [0.94, 1.0]])
    first, second = I._seen_through(averages, [[0.1, 0.0], [0.0, 0.9]]), I._seen_through(visits, moves)
    assert abs(first[0][1] + second[0][1] - 0.98) < 1e-6
    assert all(abs(first[a][a] + second[a][a] - 1.0) < 1e-6 for a in range(2))


def test_a_swelling_goes_with_what_the_patient_usually_has() -> None:
    """Plan P4-D914. A hormone read at one visit says less of a patient's illness than its average does, and a sign that
    comes with the illness goes with the average (about .8): with a term on the visit's number alone the yes/no kept .55 of
    it. (Break: the `usual` terms left out of the yes/no's fit, or of its draw.)"""
    r = random.Random(8)
    real: "dict[str, list[str]]" = {name: [] for name in (PERSON, "visit_date", "hormone", "swelling")}
    for p in range(700):
        own, ill, day = r.gauss(0.0, 1.0), r.gauss(0.0, 0.6), 17900 + r.randrange(900)
        for _visit in range(12):
            ill = 0.6 * ill + r.gauss(0.0, 0.5)
            day += r.randrange(20, 60)
            year, month, date = I.civil_from_days(day)
            real[PERSON] += [f"P{100000 + p}"]
            real["visit_date"] += [f"{year:04d}-{month:02d}-{date:02d}"]
            real["hormone"] += [f"{6.0 + 0.7 * (own + ill) + r.gauss(0.0, 0.8):.2f}"]
            real["swelling"] += ["yes" if r.random() < 1.0 / (1.0 + math.exp(0.8 - 1.6 * (own + ill))) else "no"]
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None
    fitted = typing.cast("list[dict[str, object]]", zone["binaries"])
    assert "usual:hormone" in typing.cast("list[str]", fitted[0]["terms"])
    twin = _apply(zone, _shuffled_within_column(real, ("hormone", "swelling"), 5), 3)
    truth, kept = (_ties({**table, "sign": ["1" if cell == "yes" else "0" for cell in table["swelling"]]}, "hormone", "sign")
                   for table in (real, twin))
    assert truth[1] > 0.7
    for i, most in ((0, 0.05), (1, 0.08), (2, 0.05)):
        assert abs(kept[i] - truth[i]) < most, (kept, truth)


def test_two_courses_of_one_illness_rise_and_fall_together_and_the_visits_take_the_rest() -> None:
    """Plan P4-D914. Where the levels of two numbers go together more strongly than the visits do, and the same way, so do
    their slopes, and the rows' noises take what is left, so that inside a patient the two parts make the tie kept; where
    the signs are opposed slopes and noises go alike. (Break: the slopes' rests left at the tie inside a patient; the
    noises too.)"""
    read = [I._ReadEntry(name, (), [], [], 0.7, 0.3, 0.5, 0.2, 0.0) for name in ("first", "second")]
    members = [[5 * p + k for k in range(5)] for p in range(80)]
    entries: "list[dict[str, object]]" = [{"axis": I.AXIS_POSITION, "time_spread": 1.4} for _name in read]
    times = I._times_read(read, entries, {}, members, "")
    for level, tie, slopes_least, slopes_most in ((-0.9, -0.4, -0.91, -0.89), (-0.9, -0.1, -0.5, -0.4), (0.8, -0.7, -0.71, -0.69)):
        levels, inside = ([[1.0, value], [value, 1.0]] for value in (level, tie))
        joint, noises = I._ties_worked_out(read, times, levels, inside)
        assert joint[0][1] == level and slopes_least < joint[2][3] < slopes_most, (level, tie, joint[2][3])
        made = I._spread_of(read, times, joint, noises, True)
        assert abs(made[0][1] / math.sqrt(made[0][0] * made[1][1]) - tie) < 1e-6
        if level * tie < 0.0:
            assert abs(noises[0][1] - tie) < 1e-6
