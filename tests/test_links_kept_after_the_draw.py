"""Gate file of lane FIXJ1: what the relations zone draws is not undone by the steps after it.

Lane FIXH1 took a false key off the public operations table (one row an operation, about 1.66 rows a patient); the
keyed zone had been dealing most of its columns again, and the patient layer then modelled the table. Its links came
back (weakened pairs 27 to 14 of 56) but its conclusions fell (56 to 49 of 69): measured step by step on the table and
on a part of it of 20,500 rows, three steps after the relations zone's draw undid what that draw held, each general,
each hidden before by the false key's own dealing:

* A LABEL THE DESCRIPTION PUBLISHES NOTHING OF, DRAWN FROM A FIT THAT RAN AWAY (`inside_relations.SPILL_TRUSTED`).
  The patient layer empties the blocks of the columns it holds (the operation's name, the class's group, the
  disposition); the record's fit draws them and the settle brings their counts to the record's, moving no row its
  parents "decide" (lane STATREV-2's floor). The fit of the operation's name ran away (coefficients past 3,000 on the
  log odds), so on the twin's parents it "decided" every row -- on a part of the table of 20,500 rows, one name on
  0.81 of the rows and the rest class on 0.03 of them against 0.72 -- and no row could move: every share of a kind of
  operation lost. A fit that holds its counts on the twin's rows keeps the floor; one that does not is settled with none.
* A TIE'S DEPENDENT THE GAP BARELY MOVES (`inside_dates.DEPENDENTS_SMALL_LEFT`). The dates zone deals a column after a
  tied chain again by its own small fit on the twin's gap (lane STATS-B), and so every relation the column holds with
  the rest of the row comes from that fit alone. The age at the operation was placed by the stay's length at 0.09 of
  its spread and dealt twice: its tie with the anaesthesia class went from 0.35 to 0.02, women's age from a year below
  men's to above it. A dependent whose gap effect is under a small effect is left as drawn.
* A KEPT LABEL AND THE CONTENT DEALT BESIDE IT (`inside_trajectories.KEYED_BY_KEPT_LABELS`). The trajectories zone
  of a keyed long table deals a row's content by the key's latent scores and keeps on its row each label the dates
  zone's clocks are drawn by; the name of the admission's class stayed while its group moved (one group a name on 1.000 of the
  real rows, 0.632 of the twin's). The content now moves only among rows holding the same kept labels.

Every table here is drawn by `random` from a seed at run time; nothing is committed. Each clause is red on its mutant.
"""

from __future__ import annotations

import json
import math
import random

import pytest

from synthtwin import inside_dates as D, inside_relations as R, inside_trajectories as I

PERSON = "person"


# -- a label the description publishes nothing of, drawn from a fit that ran away -------------------------------------


def _runaway_case(rows: int, seed: int) -> "tuple[dict[str, object], dict[str, R.Frame], bytearray]":
    """A label of four levels the record counts 60 %, 20 %, 15 % and 5 %, its fit run away on a parent level half the
    twin's rows hold: there the fourth level's log odds stand 40 above every other's, so the draw puts the fourth on
    about half the rows -- ten times its count -- and the floor lets no such row move."""
    r = random.Random(seed)
    parent = [1 if r.random() < 0.5 else 0 for _row in range(rows)]
    frame = R.fit_frame(R.LABEL, [], [], parent)
    counts = [60 * rows // 100, 20 * rows // 100, 15 * rows // 100]
    counts += [rows - sum(counts)]
    entry: "dict[str, object]" = {
        "name": "kind", "kind": R.LABEL, "levels": ["a", "b", "c", "d"], "counts": counts, "rest": 0, "level": R.ROW,
        "value": {"terms": [["one"], ["level", "p", 1]],
                  "coefficients": [None, [-1.1, 0.0], [-1.4, 0.0], [-2.5, 40.0]]},
    }
    words = bytearray(8 * rows)
    for at in range(8 * rows):
        words[at] = r.randrange(256)
    return entry, {"p": frame}, words


def _counts(cells: "list[str | None]", levels: "list[str]") -> "list[int]":
    return [len([cell for cell in cells if cell == level]) for level in levels]


def test_a_label_drawn_from_a_runaway_fit_is_settled_on_the_records_counts(monkeypatch: pytest.MonkeyPatch) -> None:
    """The draw puts the fourth level on about half the rows; settled, each level holds exactly the record's count,
    and the fit is read as holding no rule on these rows (`spill_fit_holds`).

    MUTANT: `inside_relations.SPILL_TRUSTED` off -- the floor binds the runaway fit, no row of the parent's level moves,
    and the fourth level keeps about half the rows (the public operations table's name of the operation: one name on 0.81 of
    the rows)."""
    rows = 6000
    entry, frames, words = _runaway_case(rows, 11)
    levels = ["a", "b", "c", "d"]
    record = [int(count) for count in entry["counts"]]  # type: ignore[union-attr]
    monkeypatch.setattr(R, "SPILL_SETTLED", False)
    drawn = R.draw_label(entry, frames, rows, words, set(levels), None, spill=True)
    assert _counts(drawn.cells, levels)[3] > 8 * record[3], _counts(drawn.cells, levels)
    codes = [levels.index(cell) for cell in drawn.cells if isinstance(cell, str)]
    assert not R.spill_fit_holds(codes, list(range(rows)), record)
    monkeypatch.setattr(R, "SPILL_SETTLED", True)
    settled = R.draw_label(entry, frames, rows, words, set(levels), None, spill=True)
    assert _counts(settled.cells, levels) == record
    monkeypatch.setattr(R, "SPILL_TRUSTED", False)
    floored = R.draw_label(entry, frames, rows, words, set(levels), None, spill=True)
    assert _counts(floored.cells, levels)[3] > 8 * record[3], _counts(floored.cells, levels)
    with pytest.raises(AssertionError):
        assert _counts(floored.cells, levels) == record


def test_a_fit_that_holds_its_counts_keeps_its_floor() -> None:
    """A draw near the record's counts (the diabetes medicines' flag, drawn on 0.98 of its count) reads as holding;
    one class four times short or over of a class of at least 5 % of the rows does not; a class too small to read
    (under 5 % of the rows in the record and in the draw) decides nothing."""
    members = list(range(1000))
    assert R.spill_fit_holds([0] * 700 + [1] * 300, members, [720, 280])
    assert not R.spill_fit_holds([0] * 960 + [1] * 40, members, [720, 280])
    assert not R.spill_fit_holds([0] * 600 + [1] * 400, members, [920, 80])
    assert R.spill_fit_holds([0] * 990 + [1] * 2 + [2] * 8, members, [985, 10, 5])


# -- a tie's dependent the gap barely moves ---------------------------------------------------------------------------


def _dependent(column: str, kind: str, coefficient: float) -> "dict[str, object]":
    """A dependent of a tied chain on the gap's value alone (lane STATS-B's form): a number on its normal scores with a
    residual, or a two-level label on the log odds."""
    entry: "dict[str, object]" = {"column": column, "kind": kind, "terms": [["", D._GAP_VALUE, 10.0, 4.0]],
                                  "coefficients": [0.0, coefficient]}
    if kind == "number":
        entry["residual"] = math.sqrt(max(0.0, 1.0 - coefficient * coefficient))
        entry["grid"] = []
    else:
        entry["yes"] = "Y"
        entry["no"] = "N"
    return entry


def _rows_with_a_tie(rows: int, seed: int) -> "tuple[dict[int, int], dict[int, str], dict[str, list[str]]]":
    """A twin's gaps, and two columns the relations zone drew tied to each other (an age and a class rising with it)
    but not to the gap."""
    r = random.Random(f"fixj1-dependent-{seed}")
    gaps: "dict[int, int]" = {}
    keys: "dict[int, str]" = {}
    age: "list[str]" = []
    klass: "list[str]" = []
    flag: "list[str]" = []
    for row in range(rows):
        gaps[row] = max(0, int(r.gauss(10.0, 4.0)))
        keys[row] = ""
        years = int(min(90.0, max(18.0, r.gauss(55.0, 17.0))))
        age += [f"{years}"]
        klass += [f"{1 + min(4, max(0, int((years - 18) / 15 + r.gauss(0.0, 0.8))))}"]
        flag += ["Y" if r.random() < 0.4 else "N"]
    return gaps, keys, {"age": age, "klass": klass, "flag": flag}


def _rank_tie(first: "list[str]", second: "list[str]") -> float:
    a = [float(cell) for cell in first]
    b = [float(cell) for cell in second]

    def ranks(values: "list[float]") -> "list[float]":
        order = sorted(range(len(values)), key=lambda at: values[at])
        out = [0.0] * len(values)
        start = 0
        while start < len(order):
            end = start
            while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
                end += 1
            for at in range(start, end + 1):
                out[order[at]] = (start + end) / 2.0
            start = end + 1
        return out

    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    sab = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return sab / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))


def test_a_dependent_the_gap_barely_moves_keeps_its_ties_with_the_row(monkeypatch: pytest.MonkeyPatch) -> None:
    """A number the gap moves by 0.05 of its spread, and a yes/no it moves by 0.05 on the log odds, are left as the
    relations zone drew them: the age keeps its tie with the class. A number the gap moves by 0.6 of its spread, and a
    yes/no it moves by 1.5 on the log odds (0.64 on the standard scale), are still dealt (lane STATS-B's case).

    MUTANT: `inside_dates.DEPENDENTS_SMALL_LEFT` off -- the age and the flag are dealt on the gap at random, and the
    age's tie with the class falls to near nought (the public operations table's age: 0.35 to 0.02 with the class)."""
    gaps, keys, cells = _rows_with_a_tie(4000, 3)
    before = _rank_tie(cells["age"], cells["klass"])
    assert before > 0.6
    weak = [_dependent("age", "number", 0.05), _dependent("flag", "label", 0.05)]
    assert D.dependent_effect(weak[0]) < D.DEPENDENT_LEAST_EFFECT and D.dependent_effect(weak[1]) < 0.03
    out: "dict[str, list[str]]" = {}
    D._dependents_dealt(weak, gaps, keys, {name: list(column) for name, column in cells.items()}, (), 5, "end", out)
    assert out == {}
    strong = [_dependent("age", "number", 0.6), _dependent("flag", "label", 1.5)]
    assert D.dependent_effect(strong[1]) > 0.4
    dealt: "dict[str, list[str]]" = {}
    D._dependents_dealt(strong, gaps, keys, {name: list(column) for name, column in cells.items()}, (), 5, "end", dealt)
    assert set(dealt) == {"age", "flag"} and sorted(dealt["age"]) == sorted(cells["age"])
    monkeypatch.setattr(D, "DEPENDENTS_SMALL_LEFT", False)
    undone: "dict[str, list[str]]" = {}
    D._dependents_dealt(weak, gaps, keys, {name: list(column) for name, column in cells.items()}, (), 5, "end", undone)
    assert set(undone) == {"age", "flag"}
    assert abs(_rank_tie(undone["age"], cells["klass"])) < 0.2 * before, _rank_tie(undone["age"], cells["klass"])


# -- a kept label and the content dealt beside it ---------------------------------------------------------------------


def _charting(patients: int, seed: int) -> "dict[str, list[str]]":
    """An invented charting table keyed by item (the item fixes its unit), a device flag beside each row and the site
    the device stands for (a monitor where the device is on, a hand reading where it is off): the site is the device's
    own name, one site a device on every row."""
    r = random.Random(f"fixj1-charting-{seed}")
    names = (PERSON, "item", "value", "unit", "device", "site", "taken_at")
    out: "dict[str, list[str]]" = {name: [] for name in names}
    for p in range(patients):
        level = r.gauss(0.0, 10.0)
        for k in range(2 + int(r.expovariate(1 / 10.0))):
            item = r.choice("AAABC")
            if item == "A":
                text, unit = f"{80.0 + level - 0.5 * k + r.gauss(0.0, 8.0):.0f}", "per one"
            elif item == "B":
                text, unit = f"{r.gauss(17.0, 3.0):.0f}", "per minute"
            else:
                text, unit = f"{r.gauss(36.8, 0.5):.1f}", "degrees"
            device = r.choice("YN")
            for name, cell in ((PERSON, f"Q{5000 + p}"), ("item", item), ("value", text), ("unit", unit),
                               ("device", device), ("site", "monitor" if device == "Y" else "by hand"),
                               ("taken_at", f"2024-01-{1 + k % 28:02d} 08:00")):
                out[name] += [cell]
    return out


def _dealt(zone: "dict[str, object]", columns: "dict[str, list[str]]", kept: "tuple[str, ...]",
           grouping: "tuple[str, ...]") -> "dict[str, list[str]]":
    names = list(columns)
    got = I.applied(json.loads(json.dumps(zone)), names, {name: list(cells) for name, cells in columns.items()}, 7,
                    timing=False, kept=kept, grouping=grouping)
    out = {name: list(cells) for name, cells in columns.items()}
    for name, cells in got.columns.items():
        out[name] = cells
    return out


def test_a_kept_label_keeps_the_content_beside_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """The device kept on its row, the values dealt within each item: every row still holds the device's own site, and
    the values are dealt (`grouping` names the device).

    MUTANT: `inside_trajectories.KEYED_BY_KEPT_LABELS` off -- the site moves with the values while the device stays, and
    a device stands beside the other's site on about half the rows (the public operations table's class of admission: one
    group a name on 0.632 of the twin's rows against 1.000)."""
    real = _charting(700, 5)
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None and zone["key"] == "item"
    assert "device" in zone["bundle"] and "site" in zone["bundle"]  # type: ignore[operator]
    lost = {name: list(cells) for name, cells in real.items()}
    random.Random(9).shuffle(lost["value"])
    twin = _dealt(zone, lost, ("device",), ("device",))
    assert twin["device"] == lost["device"] and twin["value"] != lost["value"]
    assert all((device == "Y") == (site == "monitor") for device, site in zip(twin["device"], twin["site"]))
    monkeypatch.setattr(I, "KEYED_BY_KEPT_LABELS", False)
    apart = _dealt(zone, lost, ("device",), ("device",))
    wrong = len([at for at in range(len(apart["site"])) if (apart["device"][at] == "Y") != (apart["site"][at] == "monitor")])
    assert wrong > 0.3 * len(apart["site"]), wrong


def test_the_generate_step_hands_the_kept_labels_to_the_dealing(monkeypatch: pytest.MonkeyPatch) -> None:
    """`twin_with_zone` (the generate step's trajectories zone after the dates zone) keeps on their rows the dates the
    dates zone wrote and each label its clocks are drawn by, and hands those labels to the dealing as its groups.

    MUTANT: the labels not handed (`grouping` left out of the call) -- the dealing keeps them on their rows but moves
    the content beside them across them, as the generate step did on the public operations table."""
    import types

    from synthtwin import generation, twinstore

    real = _charting(300, 2)
    zone = I.zone_from_columns(real, PERSON, (PERSON,))
    assert zone is not None
    names = list(real)
    twin = types.SimpleNamespace(names=tuple(names), held_columns=tuple(twinstore.held_column(real[name]) for name in names),
                                 outcomes=(), n_rows=len(real[PERSON]))
    calls: "list[dict[str, object]]" = []

    def recorder(zone_given: object, handed: "list[str]", cells_of: "dict[str, list[str]]", seed: int,
                 **options: object) -> I.Applied:
        calls.append(dict(options))
        if options.get("dealing") is False:
            return I.Applied({name: list(cells_of[name]) for name in handed}, None, [])
        return I.Applied({}, None, [])

    monkeypatch.setattr(I, "applied", recorder)
    monkeypatch.setattr(I, "_dates_written_again", lambda *_args, **_options: {})
    monkeypatch.setattr(generation, "every_hole_spelling", lambda _profile: ())
    monkeypatch.setattr(generation, "months_calendar_named", lambda *_args: frozenset())
    profile = types.SimpleNamespace(columns=[])
    dates = {"columns": {"taken_at": {"chain": {"reference": "", "by": "device"}}}}
    out = I.twin_with_zone(twin, profile, zone, 3, dates=dates, written=["taken_at"])
    assert out is twin and len(calls) == 2
    assert calls[1]["kept"] == ["taken_at", "device"] and list(calls[1]["grouping"]) == ["device"]  # type: ignore[call-overload]


# -- a label the layer holds repeats its spellings inside its persons -------------------------------------------------


def _diagnoses(persons: int, seed: int) -> "tuple[list[str], list[str]]":
    """A long table of diagnoses: each person holds two to ten rows, and most of a person's rows repeat a name the
    person already holds (a condition coded at every visit); two common names and a long tail of rare ones, so the
    names the zone models hold a fifth of the rows and the rest the others (the visits table's: 0.89)."""
    r = random.Random(f"fixj1-diagnoses-{seed}")
    tail = [f"condition {k:04d}" for k in range(3000)]
    weights = [1.0 for _k in range(len(tail))]
    people: "list[str]" = []
    names: "list[str]" = []
    for p in range(persons):
        own = r.choices(["common one", "common two"] + tail, [400.0, 300.0] + weights, k=3)
        for _row in range(r.randint(2, 10)):
            people += [f"P{1000 + p}"]
            names += [r.choice(own) if r.random() < 0.85 else r.choices(tail, weights)[0]]
    return people, names


def _spelt_share(people: "list[str]", cells: "list[str | None]") -> float:
    seen: "dict[str, set[str]]" = {}
    after = 0
    repeated = 0
    for who, cell in zip(people, cells):
        text = cell if cell is not None else ""
        if who in seen:
            after += 1
            repeated += 1 if text in seen[who] else 0
            seen[who] |= {text}
        else:
            seen[who] = {text}
    return repeated / after


def test_a_label_the_layer_holds_repeats_its_spellings_inside_its_persons(monkeypatch: pytest.MonkeyPatch) -> None:
    """The record keeps how often a person's rows repeat an earlier row's spelling (`spelling_repeat_share`) beside the
    level-wise share; the spill draw of the label (the layer empties its block) repeats the spellings inside the twin's
    persons near that share, its counts settled on the record's.

    MUTANT: `inside_relations.SPILL_REPEATS` off -- the draw repeats nothing, and a person's rows hold a new name about
    as often as chance gives (the public visits table: 1.18 rows a diabetic patient against 2.27, the share of
    patients with diabetes doubled)."""
    people, names = _diagnoses(1200, 4)
    rows = len(people)
    persons = R.persons_of(people)
    spellings = tuple(sorted(set(names)))
    spec = R.ColumnSpec("diagnosis", 1, R.LABEL, 0, spellings, "", carried=True)
    found = R.encode(spec, names, list(range(rows)), persons)
    assert found is not None
    entry = json.loads(json.dumps(found.entry))
    real = _spelt_share(people, names)
    assert abs(float(entry[R.REPEAT_SPELT_KEY]) - real) < 1e-9 and real > 0.45
    # ...the level-wise share, as the zone's fit writes it (`fit_zone`), counts the rest's names as one level.
    entry[R.REPEAT_KEY] = R.repeat_share(list(found.codes), persons.person, list(range(rows)))
    assert float(entry[R.REPEAT_KEY]) > real
    # ...a fit holding the record's shares (each class's log odds against the first level's), so the draw stands near
    # the counts and the settle moves few rows.
    shares = [int(each) for each in entry["counts"]] + [int(entry["rest"])]
    entry["value"] = {"terms": [["one"]],
                      "coefficients": [None] + [[math.log(share / shares[0])] for share in shares[1:]]}
    rows_of = [[row for row in range(rows) if persons.person[row] == p] for p in range(len(persons.rows_of))]
    rows_of = [each for each in rows_of if each]
    r = random.Random(5)
    words = bytearray(r.randrange(256) for _at in range(8 * rows))
    drawn = R.draw_label(entry, {}, rows, words, set(entry["levels"]), None, spill=True, persons_rows=rows_of)
    twin = _spelt_share(people, drawn.cells)
    assert abs(twin - real) < 0.05, (twin, real)
    counts = [len([cell for cell in drawn.cells if cell == level]) for level in entry["levels"]]
    assert counts == entry["counts"]
    monkeypatch.setattr(R, "SPILL_REPEATS", False)
    alone = R.draw_label(entry, {}, rows, words, set(entry["levels"]), None, spill=True, persons_rows=rows_of)
    assert _spelt_share(people, alone.cells) < real - 0.2, _spelt_share(people, alone.cells)


def test_a_rest_of_many_spellings_repeats_by_its_spellings_not_its_level(monkeypatch: pytest.MonkeyPatch) -> None:
    """A carried label whose rest holds 0.98 of the rows (the level-wise share then counts nearly every later row as a
    repeat, met by the draw alone): the spill draw reads each row's spelling (`_spelling_keys`, a rest row's spelling
    named by its place) and copies earlier rows of the person until the spelling-wise share stands.

    MUTANT: the spelling keys not read (the level-wise share used) -- the draw copies nothing and a person's rows
    repeat a spelling about as often as chance gives."""
    r = random.Random("fixj1-rest-spellings")
    persons = 1500
    rows_of: "list[list[int]]" = []
    at = 0
    for _p in range(persons):
        size = r.randint(3, 8)
        rows_of += [list(range(at, at + size))]
        at += size
    rows = at
    people = ["" for _row in range(rows)]
    for p in range(persons):
        for row in rows_of[p]:
            people[row] = f"P{p}"
    others = [[f"name {k:04d}", 12] for k in range(400)]
    rest = rows - 2 * (rows // 100)
    entry: "dict[str, object]" = {
        "name": "diagnosis", "kind": R.LABEL, "levels": ["common"], "counts": [rows - rest], "rest": rest,
        "level": R.ROW, "carried": True, "others": others, R.REPEAT_KEY: 0.9, R.REPEAT_SPELT_KEY: 0.6,
        "value": {"terms": [["one"]], "coefficients": [None, [math.log(rest / (rows - rest))]]},
    }
    words = bytearray(r.randrange(256) for _at in range(8 * rows))
    drawn = R.draw_label(entry, {}, rows, words, {"common"}, None, spill=True, persons_rows=rows_of)
    assert abs(_spelt_share(people, drawn.cells) - 0.6) < 0.05, _spelt_share(people, drawn.cells)
    monkeypatch.setattr(R, "REPEAT_SPELT_KEY", "a key no record holds")
    by_level = R.draw_label(entry, {}, rows, words, {"common"}, None, spill=True, persons_rows=rows_of)
    assert _spelt_share(people, by_level.cells) < 0.3, _spelt_share(people, by_level.cells)


def test_a_calibrated_fit_of_many_small_levels_reaches_its_counts(monkeypatch: pytest.MonkeyPatch) -> None:
    """Twenty-five levels of 4 % each and a fit holding their shares (a chance of 0.04 at every row, under the floor of
    one in twenty): the draw's counts stand off the record's by chance alone, and the settle brings each to its count,
    each class's floor half its share (`spill_floors`).

    MUTANT: the classes' own floors off (the floor of one in twenty for every class) -- no row may move into any
    level, and the counts stay as drawn."""
    r = random.Random("fixj1-small-levels")
    rows = 5000
    levels = [f"kind {k:02d}" for k in range(25)]
    entry: "dict[str, object]" = {
        "name": "kind", "kind": R.LABEL, "levels": levels, "counts": [200 for _level in levels], "rest": 0,
        "level": R.ROW, "value": {"terms": [["one"]], "coefficients": [None] + [[0.0] for _level in levels[1:]]},
    }
    words = bytearray(r.randrange(256) for _at in range(8 * rows))
    assert R.spill_floors([200 for _level in levels], R.SPILL_FLOOR) == [0.02 for _level in levels]
    settled = R.draw_label(entry, {}, rows, words, set(levels), None, spill=True)
    assert _counts(settled.cells, levels) == [200 for _level in levels]
    monkeypatch.setattr(R, "spill_floors", lambda targets, floor: [floor for _target in targets])
    floored = R.draw_label(entry, {}, rows, words, set(levels), None, spill=True)
    assert _counts(floored.cells, levels) != [200 for _level in levels]
