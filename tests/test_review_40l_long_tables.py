"""The outside review of release 40l, its items on lane FIXE1's long tables (landing 40l, plan P4-D607).

Each case was red on the landing's merged code (`a416f0d8`) and is green on the fix:

* ITEM 5: the census of the persons' numbers of rows the relations zone keeps (`inside_relations.CENSUS_KEY`) is the
  WHOLE table's, not the fit's sample's. The fit reads at most `SAMPLE_CAP` rows, whole persons hashed under the cap,
  and the census was counted on them, so on a table past the cap the generate step set the twin's persons to a
  census of a few of them, read at even shares (`inside_trajectories.census_lengths`) over all of them -- on the
  reviewer's table of 329,960 rows, 240 persons of 319 rows, 250 of 320 and 510 of 340 where every person held 20, 40
  or 300,000. Measured here with the fit's cap lowered, so a table at the owner's floor reads a sample.
* ITEM 6: a number column of few values read as a label (`inside_relations.few_valued_spec`) keeps the description's
  word that its counts stand beside the persons' numbers of rows (`ColumnSpec.sized`), so it is dealt number of rows
  by number of rows (`DEALT_SIZES`) and its count over rows stands exactly -- the conversion dropped it and dealt it by
  persons, the reviewer's 28,000 rows of `1` coming out 28,080, 28,020 and 28,160.
* ITEM 12: setting the persons to the census before the draw (`generation._persons_recut_first`) holds one column's
  text at a time: it held every column one cell a person as text at once, and copied them again in the re-cut (the
  reviewer measured 133,673,359 bytes more at 20,000 rows, 1,000 persons and 100 such columns). The twin is the same
  bytes.

Every table is invented at run time by the standard library's `random` from a seed; counts only.
"""

from __future__ import annotations

import random
import tracemalloc
import types

import pytest

import test_long_tables_tied as fixe1
from synthtwin import generation, inside, inside_relations as R, inside_trajectories, twinstore

# -- item 5: the census is the whole table's --------------------------------------------------------------------------


def test_the_census_of_rows_is_the_whole_table_s_where_the_fit_reads_a_sample(
    tmp_path: "object", monkeypatch: pytest.MonkeyPatch
) -> None:
    """Lane FIXE1's keyed table whose sicker stays hold many more rows, through `synthtwin twin`, the relations fit's
    cap lowered to 6,000 rows (it reads whole stays hashed under it): the twin's stays hold the real table's census of
    rows exactly, as below the cap.

    RED on the merged code: the census was the sampled stays', read at even shares over all of them. MUTANT: the census
    counted on the fit's sample again (`census_owners` not handed on, `e-census-of-the-sample`) -- red."""
    real_sample_rows = R.sample_rows

    def smaller(rows: int, cap: "int | None" = None, persons: "R.Persons | None" = None) -> "list[int]":
        return real_sample_rows(rows, 6_000 if cap is None else cap, persons)

    monkeypatch.setattr(R, "sample_rows", smaller)
    real = fixe1._sized_labs(1100, 13)
    assert len(real["pid"]) >= 20000
    twin = fixe1._twin_through_the_commands(tmp_path, monkeypatch, real, "sized")  # type: ignore[arg-type]
    records = sorted(fixe1._places(tmp_path).private.glob(f"*{inside.SUFFIX}"))  # type: ignore[arg-type]
    zone = inside.load_record(records[0])["zones"]["relations"]
    assert zone["sample_rows"] < zone["rows"], (zone["sample_rows"], zone["rows"])
    assert R.CENSUS_KEY in zone
    real_sizes = sorted(len(rows) for rows in fixe1._persons(real, "pid").values())
    twin_sizes = sorted(len(rows) for rows in fixe1._persons(twin, "pid").values())
    assert twin_sizes == real_sizes


def test_the_zone_counts_its_census_on_the_owners_it_is_handed() -> None:
    """`fit_zone` counts the census on ``census_owners`` where it is handed the whole table's (the command hands it),
    else on the fit's own rows, as before."""
    persons = 300
    cells = {"pid": [], "severity": []}
    draw = random.Random(5)
    for k in range(persons):
        severity = draw.gauss(0.0, 1.0)
        for _row in range(2 + int(6 * (severity + 3.0))):
            cells["pid"] += [f"P{k}"]
            cells["severity"] += [f"{40.0 + 10.0 * severity:.1f}"]
    found = R.persons_of(cells["pid"])
    rows = len(cells["pid"])
    sample = [row for row in range(rows) if found.person[row] % 3 == 0]
    owners = [found.person[row] for row in sample]
    spec = R.ColumnSpec("severity", 1, R.NUMBER, 0, (), "", fixed=True)
    encoded = R.encode(spec, cells["severity"], sample, found)
    assert encoded is not None
    zone = R.fit_zone([encoded], len(sample), rows, owners, "pid", census_owners=list(found.person))
    assert R.reads_sizes(zone)
    assert zone[R.CENSUS_KEY] == R.census_of(list(found.person))
    assert zone[R.CENSUS_KEY] != R.census_of(owners)
    encoded = R.encode(spec, cells["severity"], sample, found)
    assert encoded is not None
    assert R.fit_zone([encoded], len(sample), rows, owners, "pid")[R.CENSUS_KEY] == R.census_of(owners)


# -- item 6: a few-valued number read as a label keeps its word that it is sized --------------------------------------


def _flagged(seed: int) -> "dict[str, list[str]]":
    """The reviewer's table: 2,000 persons, half of ten rows and half of thirty; a flag held once a person, `1` on 100
    of the short persons and 900 of the long ones (28,000 rows), `0` on the rest."""
    draw = random.Random(f"landing-40l-flag-{seed}")
    short = [f"P{k:05d}" for k in range(1000)]
    long = [f"P{k:05d}" for k in range(1000, 2000)]
    flagged = set(draw.sample(short, 100)) | set(draw.sample(long, 900))
    out: "dict[str, list[str]]" = {"pid": [], "flag": []}
    for key in short + long:
        for _row in range(10 if key in short else 30):
            out["pid"] += [key]
            out["flag"] += ["1" if key in flagged else "0"]
    return out


def _flag_zone(real: "dict[str, list[str]]") -> "dict[str, object]":
    rows = len(real["pid"])
    persons = R.persons_of(real["pid"])
    sample = R.sample_rows(rows, persons=persons)
    spec = R.ColumnSpec("flag", 1, R.NUMBER, 0, (), "", fixed=True, sized=True)
    encoded = R.encode(spec, real["flag"], sample, persons)
    assert encoded is not None
    return R.fit_zone([encoded], len(sample), rows, [persons.person[row] for row in sample], "pid")


def _shuffled_within_sizes(real: "dict[str, list[str]]", seed: int) -> "dict[str, list[str]]":
    """A stand-in for the description's twin of a flag published beside the persons' numbers of rows: the persons
    renamed, each flag dealt to another person of the same number of rows -- every count over rows the published one."""
    draw = random.Random(f"landing-40l-stand-{seed}")
    by = fixe1._persons(real, "pid")
    out = {"pid": ["T" + key[1:] for key in real["pid"]], "flag": list(real["flag"])}
    for size in sorted({len(rows) for rows in by.values()}):
        keys = [key for key in by if len(by[key]) == size]
        donors = list(keys)
        draw.shuffle(donors)
        for key, donor in zip(keys, donors):
            for row in by[key]:
                out["flag"][row] = real["flag"][by[donor][0]]
    return out


def test_a_few_valued_number_read_as_a_label_keeps_its_rows_count_dealt_by_sizes() -> None:
    """The flag (`0`/`1`, a number of too few values for a grid) published beside the persons' numbers of rows: the
    zone deals it number of rows by number of rows (`DEALT_SIZES`), and its 28,000 rows of `1` stand exactly at three
    seeds.

    RED on the merged code: `DEALT_PERSONS`, the rows of `1` 28,080, 28,020 and 28,160 at the three seeds. MUTANT:
    `few_valued_spec` dropping `sized` again (`e-sized-dropped`) -- red."""
    real = _flagged(1)
    assert real["flag"].count("1") == 28000
    zone = _flag_zone(real)
    entry = [one for one in zone["columns"] if one["name"] == "flag"][0]  # type: ignore[union-attr, index]
    assert R.reads_sizes(zone)
    assert entry[R.DEALT] == R.DEALT_SIZES, entry.get(R.DEALT)  # type: ignore[index, union-attr]
    stand = _shuffled_within_sizes(real, 2)
    assert stand["flag"].count("1") == 28000
    for seed in (0, 1, 7):
        twin = fixe1._drawn(zone, stand, seed)
        assert twin["flag"].count("1") == 28000, (seed, twin["flag"].count("1"))


def test_the_conversion_keeps_every_word_of_the_spec_it_reads() -> None:
    """`few_valued_spec` keeps `fixed` and `sized` (each read by the dealing) as it makes the label's spec."""
    spec = R.ColumnSpec("flag", 3, R.NUMBER, 0, (), "", fixed=True, sized=True)
    found = R.few_valued_spec(spec, ["0", "1", "1", ""])
    assert found is not None and found.kind == R.LABEL and found.fixed and found.sized
    assert found.spellings == ("0", "1")


# -- item 12: the re-cut before the draw holds one column's text at a time ---------------------------------------------

_FIELDS = 60


def _wide_twin(seed: int) -> "tuple[dict[str, list[str]], dict[str, object]]":
    """A description's twin of 20,000 rows of 1,000 persons with 60 columns one six-figure value a person, and a
    relations zone whose census sets the persons' rows otherwise (half of the persons 10 rows, half 30)."""
    draw = random.Random(f"landing-40l-wide-{seed}")
    sizes = [draw.randint(5, 35) for _k in range(1000)]
    while sum(sizes) != 20000:
        k = draw.randrange(1000)
        step = 1 if sum(sizes) < 20000 else -1
        if 1 <= sizes[k] + step <= 60:
            sizes[k] += step
    cells: "dict[str, list[str]]" = {"pid": []}
    values = [[f"{draw.randint(100000, 999999)}" for _k in range(1000)] for _field in range(_FIELDS)]
    for field in range(_FIELDS):
        cells[f"f{field:03d}"] = []
    order = [k for k in range(1000) for _row in range(sizes[k])]
    draw.shuffle(order)
    for k in order:
        cells["pid"] += [f"P{k:05d}"]
        for field in range(_FIELDS):
            cells[f"f{field:03d}"] += [values[field][k]]
    zone: "dict[str, object]" = {"person": "pid", R.SIZES_KEY: 1,
                                 R.CENSUS_KEY: {"counts": [[10, 500], [30, 500]]}}
    return cells, zone


def _recut_by_the_whole_columns(cells: "dict[str, list[str]]", zone: "dict[str, object]") -> "dict[str, list[str]]":
    """The re-cut as the merged code made it: every column one cell a person expanded at once and handed to
    `inside_trajectories.recut_to_census`."""
    work = {name: list(values) for name, values in cells.items()}
    steady = [name for name in cells if name != "pid"]
    assert inside_trajectories.recut_to_census(zone[R.CENSUS_KEY], "pid", steady, work)
    return work


def test_the_recut_before_the_draw_holds_one_column_at_a_time_and_writes_the_same_cells() -> None:
    """`generation._persons_recut_first` on a twin of 20,000 rows, 1,000 persons and 60 columns one value a person:
    the same cells as the re-cut over the whole columns at once, its peak of Python allocation under twenty columns'
    text (measured: 10.4 MB here; 16.0 MB at the reviewer's 100 columns, where the merged code held 132.7 MB).

    RED on the merged code: every steady column held as text at once, then copied twice (80.8 MB at its peak here).
    MUTANT: each column's text kept until the moves are written (`e-recut-held-whole`) -- red on the peak."""
    cells, zone = _wide_twin(3)
    expected = _recut_by_the_whole_columns(cells, zone)
    names = list(cells)
    held = tuple(twinstore.held_column(cells[name]) for name in names)
    places = {name: place for place, name in enumerate(names)}
    profile = types.SimpleNamespace(relationships=types.SimpleNamespace(grain=None),
                                    columns=[types.SimpleNamespace(name=name) for name in names])
    del cells
    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        before = tracemalloc.get_traced_memory()[0]
        out = generation._persons_recut_first(profile, {"zones": {}}, zone, held, places)  # type: ignore[arg-type]
        peak = tracemalloc.get_traced_memory()[1] - before
    finally:
        tracemalloc.stop()
    for name in names:
        assert twinstore.column_cells(out[places[name]]) == expected[name], name
    one_column = 20000 * 64
    assert peak < 20 * one_column, (peak, one_column)
