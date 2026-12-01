"""Gate file of lane WIDE-3: a wide table's working copies held as their values, every number made from them the same bits.

WHERE THE MEMORY WENT. Describing a table holds, through the relations
fit, every modelled column's values on the fit's rows (up to 200,000) and
every modelled column's cells on the ties' rows (up to 200,000), all at
once: a Python list of a pointer a row and a float or a text a different
value. At 200,000 rows that was about 60 bytes a row a column for the fit
and, for the ties, a pointer a row and a text a different spelling (about
60 bytes a row for a column of six-decimal readings, 140 for one of 73
characters a cell): a table of 300 columns could not be described on a
computer of 8 GB.

WHAT IS HELD NOW, and what each reader is handed back:
- the ties' sources (`inside_dates.TieHeld`): a number's plain value as
  binary64 bytes and a byte a row saying it holds one, a label's bare
  spelling as a code of a byte or two a row -- exactly what a tie reads of
  a cell, so every tie and every dependent is the as-built one;
- the fit's columns (`inside_relations.HeldNumbers`, `fit_frame`): a
  number's places and scores as their different values in binary64 bytes
  and each row's place among them in one or two bytes (the values
  themselves, 8 bytes a row, past 65,536 different ones), its states and
  a label's codes a byte a row. Every reader is handed the plain list
  (`_numbers_of`), each value the one held, bit for bit (a minus nought
  too), so the zone, every fit and every key of the fits kept between
  rounds are the as-built ones;
- a count and a time are read again when a pair reads them
  (`exposures_first`), rather than held for every number at once.

THE PROOF, here: the zone of three invented tables (a health-like mix of
codes, chains, counts and skewed measures held once a person; a dense
table of labels and chained numbers; a cohort whose count is moved after
its time, whose count is drawn by its own model and whose time is fitted
apart on its event's rows), and the fits kept between rounds, made from
the columns held compactly and from the same columns as plain lists,
byte for byte; the ties of a table of chained dates read from the texts
and from the values held, byte for byte; every held column given back
bit for bit on numpy's path and on the plain path; and how many bytes a
row each now costs. Every table is drawn by the standard library's
`random` from a seed at run time; nothing is committed.
"""

from __future__ import annotations

import copy
import datetime
import json
import math
import random
import struct

import pytest

from synthtwin import arrays, inside_dates, inside_missing, inside_relations as R


def _hexes(values: "list[float]") -> "list[str]":
    return [float(value).hex() for value in values]


def _on(path: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Take numpy's path ("numpy") or the plain-Python path ("plain", a big-endian computer)."""
    if path == "plain":
        monkeypatch.setattr(arrays.sys, "byteorder", "big")
    assert arrays._fast() == (path == "numpy")


PATHS = ("numpy", "plain")


def _drawn_values(draw: random.Random, count: int, distinct: int) -> "list[float]":
    pool = [0.0, -0.0, 5e-324, -5e-324, 2.2250738585072014e-308, 1.7976931348623157e308, -1.7976931348623157e308,
            0.1, -2.5, 1e-300, 123456.789]
    while len(pool) < distinct:
        pool += [draw.gauss(0.0, 10.0) * 10.0 ** draw.randrange(-30, 30)]
    pool = pool[:distinct]
    return [pool[draw.randrange(distinct)] for _row in range(count)]


# -- the audited helper's gather ----------------------------------------------------------------------------------


@pytest.mark.parametrize("path", PATHS)
def test_a_held_column_is_given_back_bit_for_bit_at_every_width(path: str, monkeypatch: pytest.MonkeyPatch) -> None:
    _on(path, monkeypatch)
    draw = random.Random("wide3-gather")
    for width, distinct in ((1, 11), (1, 256), (2, 300), (2, 65536), (4, 70000)):
        table = _drawn_values(draw, distinct, distinct) if distinct <= 11 else (
            [float(value) for value in range(distinct - 11)] + _drawn_values(draw, 11, 11))
        rows = [draw.randrange(distinct) for _row in range(3000)] + [0, distinct - 1]
        places = bytearray(width * len(rows))
        for at, place in enumerate(rows):
            places[width * at:width * (at + 1)] = place.to_bytes(width, "little")
        held = arrays.value_table(table)
        assert _hexes(arrays.held_values(held, bytes(places), width)) == _hexes([table[place] for place in rows])
    column = _drawn_values(draw, 2000, 11)
    assert _hexes(arrays.held_values(arrays.value_table(column), b"", 0)) == _hexes(column)
    assert arrays.held_values(b"", b"", 0) == [] and arrays.held_values(arrays.value_table([1.0]), b"", 1) == []


@pytest.mark.parametrize("path", PATHS)
def test_the_gather_refuses_what_it_cannot_read_on_both_paths(path: str, monkeypatch: pytest.MonkeyPatch) -> None:
    _on(path, monkeypatch)
    table = arrays.value_table([1.0, 2.0])
    for case in ((bytes(7), b"", 0), (struct.pack("<2d", 1.0, math.inf), b"\x00", 1),
                 (struct.pack("<2d", 1.0, math.nan), b"", 0), (table, b"\x00\x00\x00", 3), (table, b"\x00", 0),
                 (table, b"\x02", 1), (table, b"\x00\x00\x00", 2), (table, "ab", 1), (table, b"\x00", True)):
        with pytest.raises(ValueError):
            arrays.held_values(*case)  # type: ignore[arg-type]


# -- the fit's columns held compactly -----------------------------------------------------------------------------


def test_held_numbers_give_every_value_back_and_cost_a_place_a_row() -> None:
    draw = random.Random("wide3-held-numbers")
    few = _drawn_values(draw, 5000, 11)
    held = R.held_numbers(few)
    assert isinstance(held, R.HeldNumbers) and held.width == 1 and len(held.places) == 5000
    assert len(held.table) == 8 * len(set(few)) + 8  # 0.0 and -0.0 apart: one more than Python's set counts
    assert _hexes(R._numbers_of(held)) == _hexes(few)
    # ...each different value read back as one float, every row holding it pointing to it (a pointer a row, as
    # `normal_scores` makes its list), never a float a row.
    back = R._numbers_of(held)
    assert len({id(value) for value in back}) == len(held.table) // 8
    over = [float(value % 257) for value in range(3000)]
    held = R.held_numbers(over)
    assert isinstance(held, R.HeldNumbers) and held.width == 2 and len(held.places) == 2 * len(over)
    assert len(held.table) == 8 * 257 and _hexes(R._numbers_of(held)) == _hexes(over)
    assert len({id(value) for value in R._numbers_of(held)}) == 257
    signed = over + [-0.0, 0.0]
    assert _hexes(R._numbers_of(R.held_numbers(signed))) == _hexes(signed)
    exactly = [float(value % 256) for value in range(3000)]
    held = R.held_numbers(exactly)
    assert isinstance(held, R.HeldNumbers) and held.width == 1
    many = [value + 0.5 for value in range(R.NUMBERS_TABLE_MOST + 3)] + [-0.0, 0.5]
    held = R.held_numbers(many)
    assert isinstance(held, R.HeldNumbers) and held.width == 0 and not held.places
    assert len(held.table) == 8 * len(many) and _hexes(R._numbers_of(held)) == _hexes(many)
    for broken in ([1.0, math.inf, 2.0], [math.nan], [2.0] * 3 + [-math.inf]):
        assert R.held_numbers(broken) is broken
    assert R.held_numbers([]) == R.HeldNumbers(0, bytearray(), b"", 1)
    assert R._small_codes([0, 255, 7]) == bytes([0, 255, 7])
    assert R._small_codes([0, 256]) == [0, 256] and R._small_codes([-1, 2]) == [-1, 2]


# -- invented tables ----------------------------------------------------------------------------------------------


def _mix_table(rows: int, columns: int) -> "tuple[list[str], list[str], list[list[str]]]":
    """Letters, codes of 3 to 15 levels, chains moved by a letter and a code, counts, sparse numbers and codes, a
    skewed measure with a detection limit, a person's constant arm and a visit's number within its person."""
    families = ("flag", "code", "code", "chain", "chain", "chain", "count", "sparse_n", "sparse_c", "skewed")
    body = [families[k % len(families)] for k in range(columns - 4)]
    names = ["pid", "arm", "visit"] + [f"c{k:03d}" for k in range(len(body))] + ["rec"]
    kinds = ["person", "label", "number"] + ["label" if f in ("flag", "code", "sparse_c") else "number" for f in body]
    kinds += ["kept"]
    draw = random.Random(f"wide3-mix-{rows}-{columns}")
    levels = [3 + draw.randrange(13) for _family in body]
    out: "list[list[str]]" = []
    person, left, visit, arm = 0, 0, 0, "A"
    for row in range(rows):
        if left == 0:
            person += 1
            left = 1 + min(7, int(draw.expovariate(1.0 / 2.5)))
            visit = 0
            arm = draw.choice("AB")
        left -= 1
        visit += 1
        cells = [f"P{1_000_000 + 7 * person}", arm, str(visit)]
        flag, code, chain = 0.0, 0, 0.0
        for k, family in enumerate(body):
            if family == "flag":
                flag = 1.0 if draw.random() < 0.3 + 0.3 * flag + 0.1 * (arm == "A") else 0.0
                cells += ["Y" if flag else "N"]
            elif family in ("code", "sparse_c"):
                if family == "sparse_c" and draw.random() >= 0.1 + 0.2 * flag:
                    cells += [""]
                    continue
                u = draw.random()
                code = (code + int(flag)) % levels[k] if u < 0.35 else min(levels[k] - 1, int(levels[k] * u * u))
                cells += [f"K{k % 7}{code:02d}"]
            elif family == "chain":
                chain = max(-40.0, min(40.0, 0.6 * chain + 3.0 * flag + 1.5 * (code == 0) + draw.gauss(0.0, 6.0)))
                cells += ["" if draw.random() < 0.02 else f"{50.0 + chain:.1f}"]
            elif family == "count":
                cells += [str(int(draw.expovariate(1.0 / (2.0 + 2.0 * flag))))]
            elif family == "sparse_n":
                cells += [f"{draw.gauss(20.0 + 0.3 * chain, 5.0):.6f}" if draw.random() < 0.3 + 0.2 * flag else ""]
            else:
                value = 1.5 * math.exp(draw.gauss(0.0, 0.8) + 0.02 * chain)
                cells += ["<0.10" if value < 0.10 else f"{value:.2f}"]
        out += [cells + [f"R{50_000_000 + 13 * row}"]]
    return names, kinds, out


def _dense_table(rows: int, columns: int) -> "tuple[list[str], list[str], list[list[str]]]":
    """Letters, five-level labels moved by them and numbers each a curve of the two before it, held in range."""
    labels = (columns - 7) * 2 // 5
    numbers = columns - 7 - labels
    names = ["pid"] + [f"f{k}" for k in range(5)] + [f"g{k:02d}" for k in range(labels)] + [
        f"n{k:02d}" for k in range(numbers)] + ["code"]
    kinds = ["person"] + ["label"] * (5 + labels) + ["number"] * numbers + ["kept"]
    draw = random.Random(f"wide3-dense-{rows}-{columns}")
    out: "list[list[str]]" = []
    person, left, f0, share = 0, 0, False, 0.0
    for row in range(rows):
        if left == 0:
            person += 1
            left = 1 + min(19, int(draw.expovariate(0.25)))
            f0 = draw.random() < 0.45
            share = draw.gauss(0.0, 4.0)
        left -= 1
        f = [f0] + [draw.random() < 0.2 + 0.1 * k for k in range(1, 5)]
        g: "list[str]" = []
        for k in range(labels):
            u = draw.random() - (0.25 if f[k % 5] else 0.0)
            g += ["A" if u < 0.15 else "B" if u < 0.45 else "C" if u < 0.7 else "D" if u < 0.9 else "E"]
        n: "list[float]" = []
        for k in range(numbers):
            prev = n[k - 1] - 50.0 if k else 0.0
            prev2 = max(-30.0, min(30.0, n[k - 2] - 50.0 if k > 1 else 0.0))
            n += [50.0 + 0.5 * prev + 4.0 * f[k % 5] + 0.02 * prev2 * prev2 + 3.0 * (g[k % labels] == "A")
                  + (share if k % 3 == 0 else 0.0) + draw.gauss(0.0, 8.0)]
        cells = [f"P{1000000 + 7 * person}"] + ["Y" if x else "N" for x in f] + g
        cells += ["" if draw.random() < 0.02 else f"{x:.1f}" for x in n] + [f"C{100000 + 13 * row}"]
        out += [cells]
    return names, kinds, out


def _cohort_table(rows: int) -> "tuple[list[str], list[str], list[list[str]]]":
    """A row a person: a count of visits over its days of exposure (a rate, so the time is fitted before its count and
    the count drawn by its own model), and the days followed shortened by a death written after them (the time
    fitted apart on the event's rows)."""
    draw = random.Random(f"wide3-cohort-{rows}")
    names = ["age", "arm", "treat", "visits", "exposure", "crp", "followed", "died", "grade", "rec"]
    kinds = ["number", "label", "label", "number", "number", "number", "number", "label", "label", "kept"]
    out: "list[list[str]]" = []
    for row in range(rows):
        age = draw.gauss(55.0, 12.0)
        arm = draw.choice("AB")
        treat = draw.random() < 1.0 / (1.0 + math.exp(-(age - 55.0) / 10.0))
        death = draw.expovariate(0.0006 * math.exp(0.03 * (age - 55.0) - 0.5 * treat))
        censor = 30 + draw.randrange(1800)
        followed = max(1, int(min(death, censor)))
        died = death < censor
        exposure = 20 + draw.randrange(1500)
        limit, visits, chance = math.exp(-0.004 * exposure * (1.6 if treat else 1.0)), 0, 1.0
        while True:
            chance *= draw.random()
            if chance <= limit:
                break
            visits += 1
        crp = math.exp(draw.gauss(1.0 + 0.4 * died, 0.7))
        u = draw.random()
        grade = "A" if u < 0.3 + 0.2 * died else "B" if u < 0.6 else "C" if u < 0.85 else "D"
        out += [[f"{age:.1f}", arm, "Y" if treat else "N", str(visits), str(exposure),
                 "" if draw.random() < 0.03 else f"{crp:.2f}", str(followed), "Y" if died else "N", grade,
                 f"R{900000 + 7 * row}"]]
    return names, kinds, out


def _encoded(names: "list[str]", kinds: "list[str]",
             table: "list[list[str]]") -> "tuple[list[R.Encoded], int, int, list[int] | None, str]":
    rows = len(table)
    columns = [[line[place] for line in table] for place in range(len(names))]
    persons = R.persons_of(columns[kinds.index("person")]) if "person" in kinds else None
    person = names[kinds.index("person")] if persons is not None else ""
    sample = R.sample_rows(rows, persons=persons)
    encoded: "list[R.Encoded]" = []
    for place, kind in enumerate(kinds):
        if kind == "number":
            spec = R.ColumnSpec(names[place], place, R.NUMBER, 0, (), "")
        elif kind == "label":
            spec = R.ColumnSpec(names[place], place, R.LABEL, 0, tuple(sorted(set(c for c in columns[place] if c))), "")
        else:
            continue
        found = R.encode(spec, columns[place], sample, persons)
        if found is not None:
            encoded += [found]
    owners = [persons.person[row] for row in sample] if persons is not None else None
    return encoded, len(sample), rows, owners, person


def _listed(encoded: "list[R.Encoded]") -> "list[R.Encoded]":
    """The same columns as plain lists: how they were held before this lane."""
    return [R.Encoded(copy.deepcopy(column.entry), list(column.states), list(R._numbers_of(column.positions)),
                      list(column.codes)) for column in encoded]


def _zone_and_kept(encoded: "list[R.Encoded]", sample: int, rows: int, owners: "list[int] | None",
                   person: str, monkeypatch: "pytest.MonkeyPatch | None" = None) -> "tuple[str, str, dict[str, R.Frame]]":
    """The zone, the fits kept and the frames; with ``monkeypatch``, every frame the fit makes held as plain lists, as
    before this lane (the columns handed in are then lists too: `_listed`)."""
    kept = R.KeptFits()
    frames: "dict[str, R.Frame]" = {}
    if monkeypatch is not None:
        with monkeypatch.context() as patched:
            patched.setattr(R, "fit_frame", lambda kind, scores, states, codes: R.Frame(kind, scores, states, codes))
            zone = R.fit_zone(encoded, sample, rows, owners, person, frames, kept)
    else:
        zone = R.fit_zone(encoded, sample, rows, owners, person, frames, kept)
    fits = json.dumps([kept.made_stats, kept.made_models], sort_keys=True, separators=(",", ":"), allow_nan=False)
    return json.dumps(zone, sort_keys=True, separators=(",", ":"), allow_nan=False), fits, frames


TABLES = {
    "mix": lambda: _mix_table(2500, 40),
    "dense": lambda: _dense_table(2500, 36),
    "cohort": lambda: _cohort_table(4000),
}


@pytest.mark.parametrize("name", sorted(TABLES))
def test_the_zone_and_the_fits_kept_are_the_same_bytes_from_the_columns_held_compactly(
        name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """The fit's columns and frames as this lane holds them, and the same columns and frames as plain lists (how they
    were held before it), give one zone, one set of fits kept between rounds (each keyed by every value a fit reads)
    and one frame of each column, byte for byte."""
    encoded, sample, rows, owners, person = _encoded(*TABLES[name]())
    numbers = [column for column in encoded if column.entry["kind"] == R.NUMBER]
    labels = [column for column in encoded if column.entry["kind"] == R.LABEL]
    assert numbers and labels
    assert all(isinstance(column.states, bytes) and isinstance(column.positions, R.HeldNumbers) for column in numbers)
    assert all(isinstance(column.codes, bytes) for column in labels)
    listed = _listed(encoded)
    keys = [R._column_key("base", column) for column in encoded]
    assert keys == [R._column_key("base", column) for column in listed]
    held_zone, held_fits, held_frames = _zone_and_kept(encoded, sample, rows, owners, person)
    listed_zone, listed_fits, listed_frames = _zone_and_kept(listed, sample, rows, owners, person, monkeypatch)
    assert held_zone == listed_zone
    assert held_fits == listed_fits
    assert sorted(held_frames) == sorted(listed_frames)
    for frame_name in held_frames:
        held, plain = held_frames[frame_name], listed_frames[frame_name]
        assert _hexes(R._numbers_of(held.scores)) == _hexes(R._numbers_of(plain.scores))
        assert list(held.states) == list(plain.states) and list(held.codes) == list(plain.codes)
        assert held.distinct == len(set(R._numbers_of(plain.scores))) and plain.distinct == -1
        assert isinstance(plain.scores, list) and isinstance(plain.states, list) and isinstance(plain.codes, list)
        if held.kind == R.NUMBER:
            assert isinstance(held.scores, R.HeldNumbers) and isinstance(held.states, bytes)
        else:
            assert isinstance(held.codes, bytes)
    zone = json.loads(held_zone)
    if name == "cohort":
        order = [entry["name"] for entry in zone["columns"]]
        assert order.index("exposure") < order.index("visits") and order.index("died") < order.index("followed")
        by_name = {entry["name"]: entry for entry in zone["columns"]}
        assert "count" in by_name["visits"]["value"] and "value_event" in by_name["followed"]
    if name == "mix":
        assert {entry["level"] for entry in zone["columns"]} >= {"row", "patient", "sequence"}


def test_the_missing_values_zone_reads_a_kept_column_s_emptiness_held_a_byte_a_row(monkeypatch: pytest.MonkeyPatch) -> None:
    """A kept column's emptiness is held a byte a fit row (`inside_missing.Kept.codes`), each the row's own, and the
    zone fitted on it is the zone fitted on the same codes as a list, byte for byte."""
    names, kinds, table = _mix_table(2500, 30)
    encoded, sample, rows, owners, person = _encoded(names, kinds, table)
    persons = R.persons_of([line[0] for line in table])
    rows_of = R.sample_rows(rows, persons=persons)
    draw = random.Random("wide3-kept")
    note = ["" if draw.random() < 0.3 + 0.2 * (line[3] == "Y") else f"note {draw.randrange(9)}" for line in table]
    spec = R.ColumnSpec("note", len(names), "", 0, (), "")
    kept = inside_missing.kept_column(spec, {"role": "free_text"}, note, rows_of, persons)
    assert kept is not None and isinstance(kept.codes, bytes)
    assert list(kept.codes) == [inside_missing.EMPTY if not note[row] else inside_missing.FILLED for row in rows_of]
    frames: "dict[str, R.Frame]" = {}
    R.fit_zone(encoded, sample, rows, owners, person, frames)
    listed = copy.deepcopy(kept)
    listed.codes = list(kept.codes)
    once = {name for name in frames if name == "arm"}
    held = inside_missing.fit_zone([kept], dict(frames), once, sample, rows, owners)
    plain = inside_missing.fit_zone([listed], dict(frames), once, sample, rows, owners)
    assert json.dumps(held, sort_keys=True) == json.dumps(plain, sort_keys=True)
    assert held["columns"][0]["presence"]["terms"], "the emptiness was fitted on nothing"


def test_a_count_and_its_time_read_again_a_pair_are_the_pair_read_once() -> None:
    """The order the zone fits a cohort in is the one made from counts and times held for every number at once."""
    encoded, _sample, _rows, _owners, _person = _encoded(*_cohort_table(4000))
    order = [str(column.entry["name"]) for column in R.exposures_first(encoded)]
    counts = {place: R._counted(column) for place, column in enumerate(encoded)
              if column.entry["kind"] == R.NUMBER and R._counted(column) is not None}
    times = {place: R._timed(column) for place, column in enumerate(encoded)
             if column.entry["kind"] == R.NUMBER and R._timed(column) is not None}
    assert order != [str(column.entry["name"]) for column in encoded]
    first = [place for place in counts if any(later > place for later in times)][0]
    later = [place for place in sorted(times) if place > first][0]
    read = R.exposure_power(counts[first], times[later])  # type: ignore[arg-type]
    assert read is not None and R.EXPOSURE_POWER[0] <= read[0] <= R.EXPOSURE_POWER[1]


# -- the ties held as values --------------------------------------------------------------------------------------

EPOCH = datetime.datetime(2022, 3, 1, 7, 30)


def _cases(rows: int) -> "tuple[list[str], dict[str, list[str]]]":
    """Operations: an incision and its close, whose minutes the service, the urgency, a weight and a lactate move; a
    surgeon of 600 names; a critical-care stay and a recovery after the close, which the minutes move. The numbers
    are written as tables write them: blank, a word, a unit after the number, an exponent, a minus nought, spaces."""
    draw = random.Random(f"wide3-cases-{rows}")
    names = ["service", "emergency", "surgeon", "weight", "lactate", "creatinine", "g0", "g1", "g2", "g3",
             "incision", "close", "critical", "recovery"]
    out: "dict[str, list[str]]" = {name: [] for name in names}
    for _row in range(rows):
        service = draw.choice(("GEN", "ORTHO", "CARD"))
        emergency = draw.random() < 0.2
        weight = draw.gauss(78.0, 14.0)
        lactate = max(0.0, draw.gauss(1.4 + 0.8 * emergency, 0.6))
        minutes = math.exp(draw.gauss({"GEN": 4.2, "ORTHO": 4.5, "CARD": 5.1}[service] + 0.5 * emergency
                                      + 0.006 * (weight - 78.0) + 0.1 * lactate, 0.35))
        start = EPOCH + datetime.timedelta(days=draw.randrange(300), minutes=15 * draw.randrange(30))
        close = start + datetime.timedelta(minutes=max(5, int(round(minutes))))
        critical = draw.random() < 1.0 / (1.0 + math.exp(-(-4.0 + 0.6 * minutes / 60.0)))
        spelled = {"GEN": draw.choice(("GEN", " GEN", "GEN ")), "ORTHO": "ORTHO", "CARD": draw.choice(("CARD", "CARD  "))}
        out["service"] += [spelled[service]]
        out["emergency"] += ["Y" if emergency else "N"]
        out["surgeon"] += [f"S{draw.randrange(600):03d}"]
        u = draw.random()
        out["weight"] += ["" if u < 0.03 else "NA" if u < 0.05 else f"{weight:.1f} kg" if u < 0.07 else f"{weight:.1f}"]
        u = draw.random()
        out["lactate"] += ["-0" if lactate == 0.0 or u < 0.01 else f" {lactate:.2f} " if u < 0.1 else
                           f"{lactate:.3e}" if u < 0.2 else f"{lactate:.6f}"]
        out["creatinine"] += [f"{draw.gauss(1.0, 0.25):.2f}" if draw.random() < 0.7 else ""]
        for k in range(4):
            u = draw.random() + (0.2 if emergency and k == 0 else 0.0)
            out[f"g{k}"] += ["A" if u < 0.2 else "B" if u < 0.45 else "C" if u < 0.7 else "D" if u < 0.9 else "E"]
        out["incision"] += [start.strftime("%Y-%m-%d %H:%M")]
        out["close"] += ["" if draw.random() < 0.04 else close.strftime("%Y-%m-%d %H:%M")]
        out["critical"] += ["Y" if critical else "N"]
        out["recovery"] += [f"{30.0 + 0.4 * minutes + draw.gauss(0.0, 10.0):.1f}"]
    return names, out


def _levels(cells: "list[str]") -> "list[str]":
    counts: "dict[str, int]" = {}
    for cell in cells:
        if cell.strip():
            counts[cell] = counts.get(cell, 0) + 1
    return [cell for _count, cell in sorted((-count, cell) for cell, count in counts.items())][:R.LEVEL_CAP]


def _grid(cells: "list[str]") -> "list[float]":
    values = sorted(value for value in (inside_dates._plain_value(cell) for cell in cells) if value is not None)
    return inside_dates.tie_grid([values[(k * (len(values) - 1)) // (R.GRID - 1)] for k in range(R.GRID)])


def _tied_zone(names: "list[str]", table: "dict[str, list[str]]", held: bool) -> str:
    rows = len(table[names[0]])
    gathered = inside_dates.census("", {}, (), False)
    for name in names:
        inside_dates.take_column(gathered, name, table[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(rows)
    sources: "list[inside_dates.TieSource]" = []
    for place, name in enumerate(names):
        if name in ("incision", "close"):
            continue
        kind = "number" if name in ("weight", "lactate", "creatinine", "recovery") else "label"
        cells: "list[str] | inside_dates.TieHeld" = (inside_dates.tie_held(table[name], at, kind) if held
                                                     else inside_dates.tie_cells(table[name], at))
        sources += [inside_dates.TieSource(name, kind, cells, _grid(table[name]) if kind == "number" else [],
                                           _levels(table[name]) if kind == "label" else [], place)]
    assert inside_dates.tie_chains(zone, gathered, at, sources) >= 1
    return json.dumps(zone, sort_keys=True, separators=(",", ":"), allow_nan=False)


@pytest.mark.parametrize("screened", [False, True])
def test_the_ties_read_from_the_values_held_are_the_ties_read_from_the_texts(screened: bool,
                                                                             monkeypatch: pytest.MonkeyPatch) -> None:
    """A chained gap's tie and its dependents, read from each source's cells as texts and as `TieHeld` holds them,
    byte for byte; with the candidates screened on a spread of the rows first (a wide table's) and without."""
    if screened:
        monkeypatch.setattr(inside_dates, "TIE_SCREEN_ROWS", 400)
        monkeypatch.setattr(inside_dates, "TIE_CANDIDATES_MOST", 6)
    names, table = _cases(2500)
    texts = _tied_zone(names, table, False)
    held = _tied_zone(names, table, True)
    assert texts == held
    tie = json.loads(held)["columns"]["close"]["chain"]["tie"]
    read = {term[0] for term in tie["terms"]}
    assert read & {"weight", "lactate"} and read & {"emergency", "service"}, tie["terms"]
    assert {entry["column"] for entry in tie["dependents"]} >= {"critical", "recovery"}


def test_a_tie_s_source_holds_what_a_tie_reads_of_each_cell_in_a_few_bytes_a_row() -> None:
    _names, table = _cases(1200)
    rows = list(range(0, 1200, 3))
    for name in ("weight", "lactate", "creatinine"):
        held = inside_dates.tie_held(table[name], rows, "number")
        assert len(held.values) == 8 * len(rows) and len(held.present) == len(rows) and not held.spellings
        read = inside_dates.tie_values(held, list(range(len(rows))))
        plain = [inside_dates._plain_value(table[name][row]) for row in rows]
        assert [None if value is None else value.hex() for value in read] == [
            None if value is None else value.hex() for value in plain]
        assert (None in read) == (name != "lactate") and any(value is not None for value in read)
    assert inside_dates.tie_values(inside_dates.tie_held(["-0", "0", " -0.0 "], [0, 1, 2], "number"), [0, 1, 2]) == [
        -0.0, 0.0, -0.0] and str(inside_dates.tie_values(inside_dates.tie_held(["-0"], [0], "number"), [0])[0]) == "-0.0"
    for name, width in (("service", 1), ("surgeon", 2)):
        held = inside_dates.tie_held(table[name], rows, "label")
        assert held.codes.width == width and len(held.codes.data) == width * len(rows) and not held.values
        assert inside_dates.tie_spellings(held, list(range(len(rows)))) == [table[name][row].strip() for row in rows]
        source = inside_dates.TieSource(name, "label", held, [], [], 0)
        assert inside_dates.tie_words(source) == [table[name][row].strip() for row in rows]
    assert len(set(inside_dates.tie_held(table["service"], rows, "label").spellings)) == 3
    with pytest.raises(ValueError):
        inside_dates.tie_spellings(inside_dates.tie_held(table["weight"], rows, "number"), [0])
    with pytest.raises(ValueError):
        inside_dates.tie_values(inside_dates.tie_held(table["service"], rows, "label"), [0])


# -- the dates census's words held a byte a row ------------------------------------------------------------------


def _census_zone(names: "list[str]", table: "dict[str, list[str]]", monkeypatch: pytest.MonkeyPatch,
                 listed: bool) -> str:
    """The dates zone of the cases with their ties, the census's words held a byte a row (`CensusWords`) or, with
    ``listed``, as texts each held once (how they were held before this lane)."""
    with monkeypatch.context() as patched:
        if listed:
            patched.setattr(inside_dates, "census_words", inside_dates._shared_texts)
        rows = len(table[names[0]])
        gathered = inside_dates.census("", {}, (), False)
        for name in names:
            inside_dates.take_column(gathered, name, table[name])
        held = [gathered.labels[name] for name in sorted(gathered.labels)]
        assert held and all(isinstance(each, list) if listed else isinstance(each, inside_dates.CensusWords)
                            for each in held)
        zone = inside_dates.zone_of(gathered)
        at = inside_dates.tie_rows(rows)
        sources = [inside_dates.TieSource(name, "label", inside_dates.tie_held(table[name], at, "label"), [],
                                          _levels(table[name]), place)
                   for place, name in enumerate(names) if name in ("service", "emergency", "g0", "critical")]
        inside_dates.tie_chains(zone, gathered, at, sources)
    return json.dumps(zone, sort_keys=True, separators=(",", ":"), allow_nan=False)


def test_the_dates_zone_read_from_the_census_words_held_a_byte_a_row_is_the_zone_read_from_the_texts(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """The dates census holds each column of two to ten words a byte a row (`inside_dates.CensusWords`); the zone it
    builds -- the gap kept by the label that moves it, the clock by its label, the ties reading the gap's label -- is
    the zone built from the same words as texts, byte for byte, padded spellings and all."""
    names, table = _cases(2500)
    held = _census_zone(names, table, monkeypatch, False)
    assert held == _census_zone(names, table, monkeypatch, True)
    chain = json.loads(held)["columns"]["close"]["chain"]
    assert chain["scale"] == "minute" and chain["by"] == "service" and "tie" in chain
    words = inside_dates.census_words(table["service"])
    assert isinstance(words, inside_dates.CensusWords) and len(words.codes) == 2500 and len(words.spellings) == 3
    assert inside_dates._label_words({"s": words}, "s", [0, 7, 2499]) == [table["service"][row].strip()
                                                                          for row in (0, 7, 2499)]
    many = [f"w{k}" for k in range(300)]
    assert inside_dates.census_words(many) == many
