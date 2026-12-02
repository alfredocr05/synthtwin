"""Gate file of lane GATE-1: skip logic and bounds between two numbers, in the inside record's relations zone.

THE CLASS. A form asks a follow-up only after a gate answer -- packs a day
only after "smokes: yes", the details of a pain only where its score is
above nought -- so the follow-up is empty on every row its gate does not
ask and filled on every row it does; and two numbers of a row keep an
order -- no one has smoked longer than their age less twelve, no stay in
intensive care is longer than the stay. On invented forms of 20,000 rows
(`tests/skip_logic_zoo.py`, lane COVER's `gated_answers`) the twin broke
both: a number of too few values for a grid (packs written 0.5, 1, 1.5 or
2; an item scored 0 to 3; a status exported as its code 1, 2 or 3) was
kept on the description's twin with no regard to its gate, and no gate of
that kind was read by its follow-ups; and every number was drawn by its
fit with nothing holding it on the side of an earlier number that the
real table never crosses.

WHAT IT HOLDS, each clause red on its mutant (lane GATE-1's report):

* A number of too few values for a grid is encoded as a label of its own
  spellings that are numbers, an empty cell among its levels; a number of
  many values stays a number; a column top-coded under Safe Harbor stays
  kept (mutant: `few_valued_spec` returns None).
* `bounds_of` reads a limit the real rows sit on -- an offset (the age
  less twelve), an order equal on many rows (positive tests and tests
  done) -- and nothing where no row sits on the limit: an order two
  columns merely keep (the lower pressure under the upper; a stay in days
  never past the age in years, its largest difference one row's), two
  numbers that cross, two whose ranges do not meet, a column and its copy
  (mutants: the rows on the limit not counted; an order no row sits on
  read; the ranges not read; a band held both ways recorded).
* `held_in_bounds` trades cells within the column until every row keeps
  its bounds, its cells, states and scores moved whole, the column the
  same multiset, and trades first among the rows whose earlier columns
  hold a number where the breaking row's do, so the numbers of a gate's
  level stay that level's (mutants: no trade; every row a donor alike).
* The relations draw holds a bound as its later column is drawn, and the
  same draw without it breaks it (mutant: the draw's hold not made).
* Through the commands at the owner's floor (20,000 rows, an invented
  form): every gated column empty exactly where its gate does not ask it,
  a gate written as a label and as a four-valued score asked past a cut,
  follow-ups of three, four and many values (a code 1 to 3 among them)
  before and after their gate; years smoked never past
  the age less twelve; the empty share within each gate level and each
  column's cells as the description's twin holds them; no identifier of
  the real table in the twin (mutants: the bounds not read at describe
  time; the finished twin's hold not made; the few values kept as
  before).

Every table here is drawn by the standard library's `random` from a seed,
at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import pathlib
import random

import pytest

import health_zoo as zoo
import skip_logic_zoo as layouts
from synthtwin import inside, inside_relations as R, installation, twinstore
from test_inside_event_times import _profile

FLOOR_ROWS = 20000


# -- a number of few values is a label of its spellings --------------------------------------------------------


def test_a_number_of_four_values_is_encoded_as_a_label_of_its_spellings_and_one_of_many_values_stays_a_number() -> None:
    draw = random.Random(5)
    packs = [f"{draw.choice((0.5, 1, 1, 1.5, 2)):g}" if draw.random() < 0.3 else "" for _ in range(3000)]
    sample = list(range(len(packs)))
    found = R.encode(R.ColumnSpec("packs", 0, R.NUMBER, 0, (), ""), packs, sample)
    assert found is not None and found.entry["kind"] == R.LABEL
    assert set(found.entry["levels"]) == {"", "0.5", "1", "1.5", "2"}  # type: ignore[arg-type]
    assert sum(found.entry["counts"]) == len(packs)  # type: ignore[arg-type]
    codes = list(found.codes)
    levels = list(found.entry["levels"])  # type: ignore[call-overload]
    assert [levels[code] for code in codes] == packs
    years = [str(draw.randint(1, 60)) if draw.random() < 0.3 else "" for _ in range(3000)]
    kept = R.encode(R.ColumnSpec("years", 1, R.NUMBER, 0, (), ""), years, sample)
    assert kept is not None and kept.entry["kind"] == R.NUMBER


def test_a_few_valued_number_top_coded_under_safe_harbor_stays_kept() -> None:
    ages = [draw for draw in ("90", "89", "88") for _ in range(400)]
    assert R.few_valued_spec(R.ColumnSpec("age", 0, R.NUMBER, 90, (), ""), ages) is None
    assert R.encode(R.ColumnSpec("age", 0, R.NUMBER, 90, (), ""), ages, list(range(len(ages)))) is None
    spec = R.few_valued_spec(R.ColumnSpec("code", 0, R.NUMBER, 0, (), ""), ["1", "2", "", "x", "1", "3"])
    assert spec is not None and spec.kind == R.LABEL and spec.spellings == ("1", "2", "3")


# -- bounds between two numbers of a row ------------------------------------------------------------------------


def _zone(names: "list[str]", parents: "dict[str, list[str]]") -> "dict[str, object]":
    columns: "list[object]" = []
    for name in names:
        terms: "list[object]" = [["one"]] + [["z", parent] for parent in parents.get(name, [])]
        columns += [{"name": name, "kind": R.NUMBER, "level": "row", "atoms": [], "value": {"terms": terms}}]
    return {"columns": columns}


def _form(rows: int, seed: int) -> "dict[str, list[str]]":
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = collections.defaultdict(list)
    for _ in range(rows):
        age = int(draw.uniform(18, 86))
        smokes = draw.random() < 0.3
        out["years"] += [str(max(1, min(age - 12, int(draw.gauss(18, 10))))) if smokes else ""]
        out["age"] += [str(age)]
        upper = max(85, int(draw.gauss(132, 18)))
        out["upper"] += [str(upper)]
        out["lower"] += [str(min(upper - 12, max(40, int(0.55 * upper + draw.gauss(8, 7)))))]
        weight = f"{draw.gauss(80, 14):.1f}"
        out["weight"] += [weight]
        out["weight_copy"] += [weight]
        out["albumin"] += [f"{draw.uniform(3.0, 5.0):.1f}"]
        out["haemoglobin"] += [f"{draw.uniform(8.0, 17.0):.1f}"]
        done = max(1, int(draw.lognormvariate(1.2, 0.7)))
        out["done"] += [str(done)]
        out["positive"] += [str(min(done, int(draw.expovariate(0.6))))]
        stay = 1 + int(draw.expovariate(0.15))
        while stay >= age:
            stay = 1 + int(draw.expovariate(0.15))
        out["stay"] += [str(stay)]
        out["low_code"] += [str(draw.choice((3, 4)))]
        out["high_code"] += ["4" if draw.random() < 0.25 else f"{draw.uniform(4.0, 20.0):.1f}"]
    return out


def test_bounds_of_reads_an_offset_rows_sit_on_an_order_none_sits_on_and_nothing_where_two_numbers_cross() -> None:
    form = _form(6000, 1)
    names = ["years", "age", "upper", "lower", "weight", "weight_copy", "albumin", "haemoglobin", "done", "positive",
             "stay", "low_code", "high_code"]
    values = {name: [R.number_of(cell) for cell in form[name]] for name in names}
    zone = _zone(names, {"age": ["years"], "lower": ["upper"], "weight": ["age"], "weight_copy": ["weight"],
                         "haemoglobin": ["albumin"], "positive": ["done"], "stay": ["age"],
                         "high_code": ["low_code"]})
    found = {(lower, upper): offset for lower, upper, offset in R.bounds_of(zone, values)}  # type: ignore[misc]
    # the limits the real rows sit on: years smoked at the age less twelve, as many positive tests as were done
    assert found == {("years", "age"): -12.0, ("positive", "done"): 0.0}
    # the orders no row sits on are not held: the lower pressure never reaches the upper (12 at the least), and a stay
    # in days never passes the age in years only because the two do not meet but on one row
    stays = [s - a for s, a in zip(values["stay"], values["age"])]
    assert max(stays) <= 0.0 and sum(1 for gap in stays if gap == max(stays)) < 20  # type: ignore[type-var]
    assert ("lower", "upper") not in found and ("stay", "age") not in found
    # age and weight cross; a column and its copy are held both ways (a computed column's); an albumin is under a
    # haemoglobin by their ranges alone, and so is a code of 3 or 4 never above a reading of 4 or more, though a quarter
    # of the rows sit on the limit (a code 4 beside a reading 4)
    assert ("weight", "weight_copy") not in found and ("albumin", "haemoglobin") not in found
    assert ("low_code", "high_code") not in found
    # with no fit reading the other column, no pair is read
    assert R.bounds_of(_zone(names, {}), values) == []
    # a column written with a wrapper, or held once a person, takes no bound
    wrapped = _zone(names, {"age": ["years"]})
    typing_entry = wrapped["columns"][1]  # type: ignore[index]
    typing_entry["wrapper"] = ["", " y"]
    assert R.bounds_of(wrapped, values) == []


def test_held_in_bounds_trades_cells_until_every_row_keeps_its_bounds_and_the_column_is_the_same_multiset() -> None:
    draw = random.Random(4)
    years = [str(draw.randint(1, 50)) if draw.random() < 0.3 else "" for _ in range(5000)]
    ages = [str(draw.randint(18, 85)) for _ in range(5000)]
    states = [R.PRESENT] * len(ages)
    positions = [float(age) for age in ages]
    scores = R.normal_scores(states, positions)
    drawn = R.Drawn([age for age in ages], R.Frame(R.NUMBER, list(scores), list(states), []))
    before = sum(1 for y, a in zip(years, ages) if y and float(y) - float(a) > -12.0)
    assert before > 100
    left = R.held_in_bounds(drawn, [(years, False, -12.0)])
    after = [typing_cell for typing_cell in drawn.cells]
    assert left == 0
    assert sum(1 for y, a in zip(years, after) if y and a is not None and float(y) - float(a) > -12.0) == 0
    assert collections.Counter(after) == collections.Counter(ages)
    # the ages of the rows with years smoked are traded among themselves: their own ages, so their mean stands
    assert (collections.Counter(a for y, a in zip(years, after) if y)
            == collections.Counter(a for y, a in zip(years, ages) if y))
    by_value = {age: score for age, score in zip(ages, scores)}
    assert all(score == by_value[cell] for cell, score in zip(after, drawn.frame.scores))  # type: ignore[arg-type]


def _broken(lower: "list[str]", upper: "list[str]", offset: float) -> int:
    pairs = [(R.number_of(a), R.number_of(b)) for a, b in zip(lower, upper)]
    return sum(1 for a, b in pairs if a is not None and b is not None and a - b > offset)


def test_the_draw_holds_a_bound_as_its_later_column_is_drawn_and_breaks_it_without() -> None:
    form = _form(8000, 2)
    columns = {"years": form["years"], "age": form["age"]}
    sample = R.sample_rows(8000)
    encoded = []
    for place, name in enumerate(columns):
        found = R.encode(R.ColumnSpec(name, place, R.NUMBER, 0, (), ""), columns[name], sample)
        assert found is not None
        encoded.append(found)
    zone = R.fit_zone(encoded, len(sample), len(sample))
    values = {name: [R.number_of(cell) for cell in cells] for name, cells in columns.items()}
    zone["bounds"] = R.bounds_of(zone, values)
    assert zone["bounds"] == [["years", "age", -12.0]]
    shuffle = random.Random("gate-1-draw")
    held = {}
    for name, cells in columns.items():
        mixed = list(cells)
        shuffle.shuffle(mixed)
        held[name] = twinstore.held_column(mixed)
    drawn = R.draw_columns(zone, _profile(columns), held, 0)  # type: ignore[arg-type]
    years, ages = twinstore.column_cells(drawn["years"]), twinstore.column_cells(drawn["age"])
    assert _broken(years, ages, -12.0) == 0
    assert collections.Counter(ages) == collections.Counter(columns["age"])
    del zone["bounds"]
    loose = R.draw_columns(zone, _profile(columns), held, 0)  # type: ignore[arg-type]
    assert _broken(twinstore.column_cells(loose["years"]), twinstore.column_cells(loose["age"]), -12.0) > 50


def test_the_later_column_of_a_bound_holds_it_in_the_zone_s_order() -> None:
    zone = {"columns": [{"name": "years"}, {"name": "age"}], "bounds": [["years", "age", -12.0]]}
    assert R.bounded_partners(zone) == {"age": [("years", False, -12.0)]}
    zone = {"columns": [{"name": "age"}, {"name": "years"}], "bounds": [["years", "age", -12.0]]}
    assert R.bounded_partners(zone) == {"years": [("age", True, -12.0)]}
    with pytest.raises(R.RelationsError):
        R.bounded_partners({"columns": [{"name": "age"}], "bounds": [["years", "age", -12.0]]})


# -- through the commands at the owner's floor ------------------------------------------------------------------


@pytest.fixture(scope="module")
def walked(tmp_path_factory: pytest.TempPathFactory) -> "tuple[dict, dict]":
    """The compact form walked as the zoo walks its catalogue, the record written as on a person's computer: in the
    run's own private folder (`inside.default_places` replaced, as lane IN-7's gate file replaces it), so the twin is
    drawn from it."""
    folder = tmp_path_factory.mktemp("skip-logic")
    table = layouts.table_of(layouts.layout_named("compact_form"))
    private = pathlib.Path(folder, "installation", "synthtwin", "inside")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", lambda: inside.Places(private, (), (), installation.system_name(), ()))
        run = zoo.run_table(table, folder / "walk", FLOOR_ROWS, layouts.SEED, private_beside=folder / "beside")
    real = folder / "walk" / "compact_form.csv"
    twin = folder / "walk" / "compact_form-twin.csv"
    assert twin.is_file(), run.get("steps")
    return run, layouts.measure("compact_form", pathlib.Path(real), pathlib.Path(twin))


def test_at_the_floor_every_gated_column_is_empty_exactly_where_its_gate_does_not_ask_it(walked) -> None:  # type: ignore[no-untyped-def]
    run, measured = walked
    assert run["inside_record"] is True
    assert run["steps"]["generate"]["exit"] == 0
    rules = measured["rules"]
    gated = {key: shares for key, shares in rules.items() if " at most " not in key}
    assert gated and all(shares["real"] == 0.0 for shares in gated.values())
    assert {key: shares["twin"] for key, shares in gated.items() if shares["twin"]} == {}
    for column, sides in measured["empty_by_level"].items():
        for level, share in sides["real"].items():
            assert abs(sides["twin"][level] - share) <= 0.01, (column, level)


def test_at_the_floor_years_smoked_never_pass_the_age_less_twelve(walked) -> None:  # type: ignore[no-untyped-def]
    _run, measured = walked
    bound = measured["rules"]["years_smoked at most age -12"]
    assert bound["real"] == 0.0 and bound["twin"] == 0.0
    largest, gap = layouts.worst(measured)
    assert largest == 0.0 and gap <= 0.1


def test_at_the_floor_no_identifier_of_the_real_table_reaches_the_twin(walked) -> None:  # type: ignore[no-untyped-def]
    run, _measured = walked
    leaks = run.get("leaks") or {}
    for entry in leaks.values() if isinstance(leaks, dict) else []:
        if isinstance(entry, dict):
            assert not entry.get("twin"), entry
