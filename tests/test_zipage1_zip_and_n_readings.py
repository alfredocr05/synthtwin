"""ZIP codes read by their values whatever the column is named, and a name opening with `n` read with its values (lane ZIPAGE-1; the owner's rulings A and B of 2026-12-12).

RULING A. A column named for its ZIP codes is written by the inside
record from the description's own cells; a ZIP-shaped column under
another name was written in its real layout, each place's figures drawn
from the real ones, so its twin's first three figures followed the real
three-figure areas (measured on the shipped route at 20,000 rows: a
national registry's twin areas lay 0.43 from the real ones on the half
summed difference of their shares, a metropolitan area's 0.70 with 5,870
twin rows in its real areas; a named column's twin, 1.0 or no ZIP-shaped
cell at all). Such a column is now kept off its layout where five signs
agree (`taxonomy.zip_codes_by_their_values`, `taxonomy.named_as_never_a_zip`,
`cli._zip_codes_by_their_signs`), and where its ZIP question is answered
`yes` (`cli._layout_allowed`'s ``zip_answered``); where the signs disagree
the column keeps its ZIP question and its layout until it is answered.
MEASURED by the lane: no column of the public tables of round 1
(917) or of the repository's test tables (682), and none of 40 invented
five-figure columns that are no ZIP code, reads so.

RULING B. Lane ASKFIX read a name opening with a count word as a count,
which no age is, so real ages under `n_adm` kept every age past 89 in the
twin (755 of 755 at 20,000 rows on release 40i). A name opening with `n`
is now read with its values (`taxonomy.named_as_a_count_alone`,
`taxonomy.ages_by_their_values`, `taxonomy.named_as_a_measurement_of`):
a people's ages there are top-coded at 90, and a count -- a long right tail
from nought, or numbers past 110 -- stays a count, uncapped. Since the
owner's ruling of 2026-12-14 every other count word is read so too (lane
FIX-A1, tests/test_fixa1_count_names_and_enter_ids.py).

Each case names the mutant that turns it red. Every table is invented and
drawn from its seed here, at the owner's table floor (20,000 rows).
"""

from __future__ import annotations

import contextlib
import csv
import io
import json
import math
import pathlib
import random
import typing

import pytest

import fixtures
from synthtwin import cli, inside, installation, taxonomy

ROWS = 20_000
AREAS = [f"{head:03d}" for head in range(1000) if f"{head:03d}" not in taxonomy.ZIP_AREAS_UNUSED]


def _codes(draw: random.Random, heads: "list[str]", count: int) -> "list[str]":
    """``count`` different five-figure codes opening with ``heads``, each a ZIP area in use."""
    found: "dict[str, bool]" = {}
    while len(found) < count:
        found[f"{draw.choice(heads)}{draw.randint(0, 99):02d}"] = True
    return sorted(found)


def _column(draw: random.Random, codes: "list[str]", power: float = 0.9) -> "list[str]":
    """A column of the codes over every row, the commonest first (a hospital's patients by where they live)."""
    order = list(codes)
    draw.shuffle(order)
    weights = [1.0 / (place + 1) ** power for place in range(len(order))]
    return draw.choices(order, weights, k=ROWS)


def _zips(kind: str, seed: int) -> "list[str]":
    """True ZIP codes in the shapes a hospital's table writes them."""
    draw = random.Random(seed)
    if kind == "regional":
        return _column(draw, _codes(draw, [head for head in AREAS if "500" <= head <= "528"], 900))
    if kind == "northeast":
        return _column(draw, _codes(draw, [head for head in AREAS if "010" <= head <= "069"], 1200))
    if kind == "national":
        return _column(draw, _codes(draw, AREAS, 6000), 0.7)
    if kind == "metro":
        return _column(draw, _codes(draw, [head for head in AREAS if "600" <= head <= "606"], 300), 0.8)
    if kind == "plus4":
        return [f"{cell}-{draw.randint(1, 9999):04d}" if draw.random() < 0.3 else cell
                for cell in _zips("regional", seed + 1)]
    if kind == "unknown":
        return ["UNKNOWN" if draw.random() < 0.02 else ("99999" if draw.random() < 0.01 else cell)
                for cell in _zips("regional", seed + 1)]
    if kind == "unknown_first":
        # ...a table sorted with its unknown codes first: `UNKNOWN` on the first two rows in a hundred.
        return ["UNKNOWN" if row < ROWS // 50 else cell for row, cell in enumerate(_zips("regional", seed + 1))]
    raise AssertionError(kind)


def _not_zips(kind: str, seed: int) -> "list[str]":
    """Five-figure numbers that are no ZIP code, each refused by a sign of its own."""
    draw = random.Random(seed)
    if kind == "numbers_20000s":
        # ...the areas, and the spread: random numbers fill 86 in 100 of 20000 to 29999.
        return [f"{draw.randint(20000, 29999)}" for _row in range(ROWS)]
    if kind == "areas":
        # ...the areas alone: four hundred codes of every three-figure area from 210 to 219 and 260 to 269, 213 and 269
        # among them, which open no ZIP code (about one row in ten).
        return _column(draw, _codes(draw, [f"{head}" for head in list(range(210, 220)) + list(range(260, 270))], 400), 0.3)
    if kind == "a_few_lost_noughts":
        # ...the noughts alone: New York's ZIP codes, and on three rows in a hundred New England's written as numbers.
        york = _column(draw, _codes(draw, [head for head in AREAS if "100" <= head <= "149"], 600))
        england = _codes(draw, [head for head in AREAS if "010" <= head <= "069"], 100)
        return [f"{int(draw.choice(england))}" if draw.random() < 0.03 else cell for cell in york]
    if kind == "amounts":
        # ...the areas, and too many different values for their rows.
        return [f"{min(99999, max(10000, int(math.exp(draw.gauss(math.log(25000.0), 0.4)))))}" for _row in range(ROWS)]
    if kind == "register":
        # ...the spread: a register's numbers fill their range (10001 to 13000, each person on several rows).
        return [f"{10001 + row // 7}" for row in range(ROWS)]
    if kind == "numbers_10000s":
        # ...the spread: inside 10000 to 19999 every area is one but 192, and random numbers fill 86 in 100 of them.
        return [f"{draw.randint(10000, 19999)}" for _row in range(ROWS)]
    if kind == "day_counts":
        # ...the spread: a calendar's day counts (2019 to 2024) fill their range.
        return [f"{43466 + draw.randrange(2192)}" for _row in range(ROWS)]
    if kind == "lost_noughts":
        # ...the noughts: ZIP codes written as numbers lose them (four figures), as quantities never had them.
        return [f"{int(cell)}" for cell in _zips("northeast", seed + 1)]
    if kind == "few":
        # ...the spread: forty codes (a clinic's few, or a code list) are too few to tell.
        return _column(draw, _codes(draw, [head for head in AREAS if "522" <= head <= "524"], 40))
    if kind == "words":
        # ...the shape: words on seven rows in a hundred.
        return ["UNKNOWN" if draw.random() < 0.07 else cell for cell in _zips("regional", seed + 1)]
    if kind == "words_beside_blanks":
        # ...the shape, read on the present cells: half the rows blank, words on seven in a hundred of the others
        # (under one in twenty of the whole column, which the early answer reads).
        return ["" if row % 2 else ("UNKNOWN" if draw.random() < 0.07 else cell)
                for row, cell in enumerate(_zips("regional", seed + 1))]
    if kind == "lost_noughts_beside_blanks":
        # ...the noughts, read on the present cells: half the rows blank, four figures on one and a half in a hundred
        # of the others (under one in a hundred of the whole column, which the early answer reads).
        york = _column(draw, _codes(draw, [head for head in AREAS if "100" <= head <= "149"], 600))
        england = _codes(draw, [head for head in AREAS if "010" <= head <= "069"], 100)
        return ["" if row % 2 else (f"{int(draw.choice(england))}" if draw.random() < 0.015 else cell)
                for row, cell in enumerate(york)]
    raise AssertionError(kind)


def test_the_unused_areas_are_the_2020_tabulation_areas_complement() -> None:
    """The list of three-figure areas no ZIP code opens with holds the 104 the 2020 tabulation areas leave, the forces'
    mail abroad among them, and no area a well-known ZIP code opens with. Red where the list is emptied or grown."""
    assert len(taxonomy.ZIP_AREAS_UNUSED) == 104
    assert {"000", "090", "098", "340", "962", "966"} <= taxonomy.ZIP_AREAS_UNUSED
    for known in ("02139", "10027", "19104", "33101", "52242", "60611", "77030", "94110", "00926", "99501"):
        assert known[:3] not in taxonomy.ZIP_AREAS_UNUSED, known


@pytest.mark.parametrize("kind", ["regional", "northeast", "national", "metro", "plus4", "unknown", "unknown_first"])
def test_true_zip_codes_read_as_zip_codes_by_their_values(kind: str) -> None:
    """True ZIP codes -- one state's, the north-east's with their noughts kept, a national registry's, a city's three
    hundred, three in ten written ZIP+4, beside `UNKNOWN` on two rows in a hundred and `99999` on one, or with
    `UNKNOWN` on the first two rows in a hundred -- read as ZIP codes by every sign of their values, and under a
    neutral name by the five. Red where a sign refuses them, or where the early answer weighs the cells read so far
    in place of the whole column."""
    cells = _zips(kind, 11)
    assert taxonomy.zip_codes_by_their_values(cells), kind
    assert cli._zip_codes_by_their_signs("c5", cells), kind


@pytest.mark.parametrize(
    "kind",
    ["numbers_20000s", "areas", "amounts", "register", "numbers_10000s", "day_counts", "lost_noughts",
     "a_few_lost_noughts", "lost_noughts_beside_blanks", "few", "words", "words_beside_blanks"],
)
def test_numbers_that_are_no_zip_codes_are_refused_by_a_sign(kind: str) -> None:
    """Five-figure numbers that are no ZIP code, or ZIP codes too few or too oddly written to tell, are refused by one
    sign: the areas (codes of every area from 210 to 219 and 260 to 269, amounts), the spread (a register, numbers filling 10000 to
    19999 or 20000 to 29999, a calendar's day counts, forty codes), the noughts (four figures, or four figures on three
    rows in a hundred, or on two in a hundred of the cells beside as many blank) or the shape (words on seven rows in a
    hundred, or on seven in a hundred of the cells beside as many blank). Red where that sign is switched off, or read
    on the whole column where it is read on the present cells."""
    assert not taxonomy.zip_codes_by_their_values(_not_zips(kind, 21)), kind


def test_names_that_say_no_zip() -> None:
    """The name's sign: a year, a time from an event, a code system, an amount, a date or a time, a count, a code
    say no ZIP code; a neutral name says nothing; a place's name stays a place's. Red where a word is dropped."""
    for name in ("visit_year", "labresultoffset", "dx1", "total_charges", "visit_date", "admit_time", "n_visits",
                 "num_records", "visit_count", "proc_cd", "dept_cd"):
        assert taxonomy.named_as_never_a_zip(name), name
    for name in ("c5", "home", "residence_area", "x1", "loc"):
        assert not taxonomy.named_as_never_a_zip(name), name
    for name in ("zip", "zipcode", "postal_code", "county_fips"):
        assert taxonomy.named_as_a_place(name) and not taxonomy.named_as_never_a_zip(name), name


def test_a_zip_column_under_any_name_is_kept_off_its_layout_as_a_named_one_is() -> None:
    """The inside record's layout (`cli._layout_allowed`): a column of ZIP codes by every sign is kept off its layout
    under a neutral name exactly as under a name saying ZIP; a key's name, a code's name or a count's leaves it to its
    question, as before; five-figure numbers that are no ZIP code keep their layout. Red where the signs are not read
    (the column under `c5` written in its real layout, its twin following the real areas)."""
    for kind in ("regional", "national", "metro", "plus4"):
        cells = _zips(kind, 31)
        assert cli._layout_allowed("zip", None, cells) is False, kind
        assert cli._layout_allowed("c5", None, cells) is False, kind
        for name in ("enc_no", "proc_cd", "visit_count"):
            assert cli._layout_allowed(name, None, cells) is True, (kind, name)
    for kind in ("numbers_20000s", "register", "numbers_10000s", "few"):
        assert cli._layout_allowed("c5", None, _not_zips(kind, 41)) is True, kind


def test_a_zip_question_answered_yes_keeps_the_column_off_its_layout() -> None:
    """Where the signs disagree (forty codes, a code's name), the column keeps its layout while its ZIP question is
    open, and `yes` keeps it off as a named column is kept. Red where the answer is not read."""
    few = _not_zips("few", 51)
    assert cli._layout_allowed("c5", None, few) is True
    assert cli._layout_allowed("c5", None, few, True) is False
    national = _zips("national", 52)
    assert cli._layout_allowed("home_code", None, national) is True
    assert cli._layout_allowed("home_code", None, national, True) is False


def _places(folder: pathlib.Path) -> inside.Places:
    """The run's own private folder, outside every temporary root, as on a person's computer."""
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


@contextlib.contextmanager
def _on_a_computer_of_its_own(folder: pathlib.Path) -> "typing.Iterator[io.StringIO]":
    """The inside record switched on, its private folder the run's own, nobody at the keyboard, the screen kept."""
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, fixtures.another_installation(folder / "installation"), \
            contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(cli, "_there_is_somebody_to_ask", lambda: False)
        patch.setattr(inside, "default_places", lambda: _places(folder))
        yield said


def _write(path: pathlib.Path, header: "list[str]", rows: "list[list[str]]") -> None:
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def _twin_of(folder: pathlib.Path, header: "list[str]", rows: "list[list[str]]",
             answer: "dict[str, list[str]] | None" = None) -> "dict[str, list[str]]":
    """`profile` with nobody at the keyboard (and, where ``answer`` names a column, its questions answered in that
    order, a round at a time), then `generate --seed 0`, the inside record written: the twin's columns."""
    folder.mkdir()
    source = folder / "t.csv"
    _write(source, header, rows)
    computer = folder.parent / f"{folder.name}-computer"
    with _on_a_computer_of_its_own(computer) as said:
        assert cli.main(["profile", f"{source}", "--out-dir", f"{folder}", "--replace"]) == 0, said.getvalue()[-1500:]
        for round_ in range(3):
            questions = json.loads((folder / "t-questions.json").read_text(encoding="utf-8"))
            given = False
            for entry in questions.get("asked", []):
                offered = [choice["answer"] for choice in entry["answers_you_can_give"]]
                wanted = (answer or {}).get(f"{entry['column']}", ["identifier"] if entry["column"] == "pid" else [])
                for each in wanted:
                    if not entry.get("your_answer") and each in offered:
                        entry["your_answer"] = each
                        given = True
            between = questions.get("between_columns")
            if isinstance(between, dict) and isinstance(between.get("rows_per_person"), dict) and not \
                    between["rows_per_person"].get("your_answer"):
                between["rows_per_person"]["your_answer"] = "one row each"
                given = True
            if not given or answer is None:
                break
            answers = folder / f"answers-{round_}.json"
            answers.write_text(json.dumps(questions), encoding="utf-8", newline="\n")
            assert cli.main(["profile", f"{source}", "--out-dir", f"{folder}", "--replace", "--answers", f"{answers}",
                             "--replace-description"]) == 0, said.getvalue()[-1500:]
        assert list(_places(computer).private.glob(f"*{inside.SUFFIX}")), "no inside record was written"
        assert cli.main(["generate", f"{folder / 't-profile.json'}", "--out-dir", f"{folder}", "--seed", "0",
                         "--replace"]) == 0, said.getvalue()[-1500:]
    with open(folder / "t-twin.csv", encoding="utf-8", newline="") as handle:
        read = list(csv.reader(handle))
    return {name: [row[at] for row in read[1:]] for at, name in enumerate(read[0])}


def _area_distance(real: "list[str]", twin: "list[str]") -> float:
    """Half the summed difference of the shares of the three-figure areas, real against twin (1.0: none shared; a twin
    cell that is no five-figure code counts in no area)."""
    def shares(cells: "list[str]") -> "dict[str, float]":
        counted: "dict[str, int]" = {}
        for cell in cells:
            if len(cell) == 5 and cell.isdigit():
                counted[cell[:3]] = counted.get(cell[:3], 0) + 1
        total = sum(counted.values())
        return {area: count / total for area, count in counted.items()} if total else {}
    first, second = shares(real), shares(twin)
    if not second:
        return 1.0
    return 0.5 * sum(abs(first.get(area, 0.0) - second.get(area, 0.0)) for area in set(first) | set(second))


def test_the_shipped_route_keeps_a_neutral_zip_column_off_the_real_areas_and_other_numbers_as_they_were(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With nobody at the keyboard and the inside record written, a national registry's ZIP codes under a neutral name
    (`c5`) are written as a named column's are: the twin's areas no longer follow the real ones (release 40i: 0.43 on
    the half summed difference of the shares); five-figure numbers that are no ZIP code (`c6`) are written byte for
    byte as with the signs switched off. Red where the signs are not read (the twin's areas within 0.6 of the real)."""
    zips, numbers = _zips("national", 61), _not_zips("numbers_20000s", 62)
    draw = random.Random(63)
    header = ["pid", "gender", "c5", "c6"]
    rows = [[f"P{row:06d}", draw.choice(("F", "M")), zips[row], numbers[row]] for row in range(ROWS)]
    twin = _twin_of(tmp_path / "on", header, rows)
    assert _area_distance(zips, twin["c5"]) >= 0.9, _area_distance(zips, twin["c5"])
    assert not set(twin["c5"]) & set(zips)
    monkeypatch.setattr(cli, "_zip_codes_by_their_signs", lambda name, cells: False)
    before = _twin_of(tmp_path / "off", header, rows)
    assert _area_distance(zips, before["c5"]) < 0.6, _area_distance(zips, before["c5"])
    assert twin["c6"] == before["c6"]


def test_the_shipped_route_reads_a_yes_to_the_zip_question(tmp_path: pathlib.Path) -> None:
    """A national registry's ZIP codes under a name saying a code (`home_code`, the signs disagreeing) keep their layout
    while the ZIP question is open -- the twin's areas following the real ones -- and, answered `code` and then `yes`
    as a truthful person answers, are written as a named column's are. Red where `yes` is not read."""
    zips = _zips("national", 71)
    draw = random.Random(72)
    rows = [[f"P{row:06d}", draw.choice(("F", "M")), zips[row]] for row in range(ROWS)]
    open_twin = _twin_of(tmp_path / "open", ["pid", "gender", "home_code"], rows)
    assert _area_distance(zips, open_twin["home_code"]) < 0.6
    answered = _twin_of(tmp_path / "yes", ["pid", "gender", "home_code"], rows, {"home_code": ["yes", "code"]})
    assert _area_distance(zips, answered["home_code"]) >= 0.9, _area_distance(zips, answered["home_code"])


# RULING B: a name opening with `n`.
def _ages(kind: str, seed: int) -> "list[str]":
    draw = random.Random(seed)
    cells: "list[str]" = []
    for _row in range(ROWS):
        if kind == "probe":
            # lane HIPAAFIX-2's: 18 to 89, and 90 to 104 on four rows in a hundred.
            cells += [f"{draw.randint(90, 104) if draw.random() < 0.04 else draw.randint(18, 89)}"]
        elif kind == "adults":
            cells += [f"{max(18, min(104, round(draw.gauss(60.0, 18.0))))}"]
        elif kind == "people":
            u = draw.random()
            cells += [f"{int(draw.uniform(0, 60) if u < 0.75 else draw.uniform(60, 85) if u < 0.97 else draw.uniform(85, 104))}"]
        elif kind == "elderly":
            cells += [f"{max(65, min(106, round(65 + draw.expovariate(1 / 12.0))))}"]
        elif kind == "tenths":
            cells += [f"{min(104.9, max(18.0, draw.gauss(62.0, 17.0))):.1f}"]
        elif kind == "newborns":
            cells += ["0" if draw.random() < 0.08 else f"{max(1, min(104, round(draw.gauss(55.0, 22.0))))}"]
        else:
            raise AssertionError(kind)
    return cells


def _poisson_mixture(draw: random.Random, mean: float, size: float) -> int:
    rate = draw.gammavariate(size, mean / size)
    count = 0
    total = draw.expovariate(1.0)
    while total < rate:
        count += 1
        total += draw.expovariate(1.0)
    return count


def _counts(kind: str, seed: int) -> "list[str]":
    draw = random.Random(seed)
    cells: "list[str]" = []
    for _row in range(ROWS):
        if kind == "visits":
            # ...the owner's example: visits a person made, a long right tail past 120.
            cells += [f"{min(160, _poisson_mixture(draw, 12.0, 0.45))}"]
        elif kind == "visit_rows":
            # ...a visit table's rows each carrying its person's count: a middle near 30, past 110 on many rows.
            while True:
                count = min(160, _poisson_mixture(draw, 12.0, 0.45))
                if count and draw.random() < count / 160:
                    cells += [f"{count}"]
                    break
        elif kind == "cigarettes":
            cells += ["0" if draw.random() < 0.6 else f"{draw.choice((5, 10, 15, 20, 30, 40, 60, 80, 100))}"]
        elif kind == "months_and_answer_codes":
            # ...a survey's month of 1 to 12 beside its answer codes 97 to 99 on a fifth of the rows (a public survey
            # of round 1 writes one so): its middle is a month's.
            cells += [f"{draw.choice((97, 98, 99))}" if draw.random() < 0.2 else f"{draw.randint(1, 12)}"]
        else:
            raise AssertionError(kind)
    return cells


def test_names_opening_with_n_are_read_with_their_values() -> None:
    """`n_adm`, `N_DIS`, `nVisits` open with `n`, and since the owner's ruling of 2026-12-14 `num_visits`,
    `number_inpatient` and `no_of_children` open with a count word read so too; a measurement's word (`n_score`,
    `n_weight`), a time's (`n_years`) or one word alone (`n2`) keep their readings. Red where the first word is not
    read."""
    for name in ("n_adm", "N_DIS", "nVisits", "n_visits", "n_labs", "num_visits", "number_inpatient", "no_of_children"):
        assert taxonomy.named_as_a_count_alone(name), name
    for name in ("n_score", "n_weight", "n_years", "n2", "age_n"):
        assert not taxonomy.named_as_a_count_alone(name), name


@pytest.mark.parametrize("kind", ["probe", "adults", "people", "elderly", "tenths", "newborns"])
def test_a_peoples_ages_read_as_ages_by_their_values(kind: str) -> None:
    """A people's ages -- lane HIPAAFIX-2's probe, adults, a whole people, the very old, ages in tenths, a table with
    newborns -- read as ages, so under `n_adm` they are no measurement and stay in the age reach. Red where the values
    are not read (the name alone a count, as on release 40i)."""
    cells = _ages(kind, 81)
    assert taxonomy.ages_by_their_values(cells, False, frozenset({""})), kind
    assert not taxonomy.named_as_a_measurement_of("n_adm", cells, False, frozenset({""})), kind
    measured = taxonomy.named_as_a_measurement_of("n_adm", cells, False, frozenset({""}))
    assert taxonomy.safe_harbor_reach(cells, False, frozenset({""}), 11, measured=measured) == taxonomy.SAFE_HARBOR_AGES
    assert taxonomy.named_as_a_measurement("n_adm")


@pytest.mark.parametrize("kind", ["visits", "visit_rows", "cigarettes", "months_and_answer_codes"])
def test_a_count_under_an_n_name_stays_a_count(kind: str) -> None:
    """A count -- visits with a long right tail past 120, a visit table's counts past 110, cigarettes a day, a month
    beside answer codes -- is no people's ages, so under `n_visits` it stays a measurement and is not capped. Red where
    every value is read as an age (the reach then top-codes the count), or where the tail past 110 or the middle
    number is not read."""
    cells = _counts(kind, 91)
    assert not taxonomy.ages_by_their_values(cells, False, frozenset({""})), kind
    assert taxonomy.named_as_a_measurement_of("n_visits", cells, False, frozenset({""})), kind


def test_other_count_names_are_read_with_their_values_too() -> None:
    """THE OWNER'S RULING OF 2026-12-14 reverses this case's first reading (release 40j: a people's ages under
    `num_visits` or `number_inpatient` stayed a count's, as lane ASKFIX read them): they are ages now, as under
    `n_adm`; under `n_score` a measurement's still. Red where a count word but `n` is read by its name alone."""
    cells = _ages("adults", 101)
    for name in ("num_visits", "number_inpatient"):
        assert not taxonomy.named_as_a_measurement_of(name, cells, False, frozenset({""})), name
    assert taxonomy.named_as_a_measurement_of("n_score", cells, False, frozenset({""}))


def test_the_shipped_route_top_codes_ages_under_an_n_name_and_keeps_a_count(tmp_path: pathlib.Path) -> None:
    """With nobody at the keyboard and the inside record written: ages under `n_adm` are top-coded, no twin cell past
    90 (release 40i: 755 of the real 755 past 90, every one written), and a count of visits under `n_visits` keeps its
    values past 90 in the twin. Red where an `n` name is read as a count whatever its values."""
    ages, visits = _ages("probe", 111), _counts("visits", 112)
    draw = random.Random(113)
    rows = [[f"P{row:06d}", draw.choice(("F", "M")), ages[row], visits[row]] for row in range(ROWS)]
    twin = _twin_of(tmp_path / "ages", ["pid", "gender", "n_adm", "n_visits"], rows)
    assert sum(1 for cell in ages if float(cell) > 90) > 500
    assert max(float(cell) for cell in twin["n_adm"] if cell) <= 90
    assert sum(1 for cell in twin["n_visits"] if cell and float(cell) > 90) > 0
