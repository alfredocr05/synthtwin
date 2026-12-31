"""The heaviest made-up patient does not hold the heaviest real one's weights (version 0.1.1, plan P4-D915).

THE FAULT. A column's own numbers are dealt out by rank, so the heaviest patient of the twin takes the heaviest numbers
of the table. Where one real patient stands alone at the end of the scale -- five visits of 134.6 to 141.1 kg, the next
patient at 131 -- three twins of four, of version 0.1.0 too, gave all five to one made-up patient: a real patient's
weights whole, in another order, and the last check refused the twin for it.

Now each number that such a patient holds is written as one that nobody holds, half of the way to the next number at
most: the order of the cells, the column's lowest and highest number, its average, its spread and the way it is typed
stay. Where nobody stands alone not one cell changes.

Every case checks VALUES. The tables are invented here from their seeds at run time; nothing is committed.
"""

from __future__ import annotations

import collections
import copy
import dataclasses
import math
import pathlib
import random
import statistics
import types
import typing

import pytest

import fixtures
import rare_values_shapes as S
from synthtwin import cli, contract, generation, inside, inside_relations, inside_text, inside_trajectories, twinstore

VISITS = 5
ALONE = (134.6, 135.4, 137.8, 140.2, 141.1)


def _clinic(people: int, seed: int, top: "tuple[float, ...]" = ALONE) -> "list[list[float]]":
    """Each patient's weights at five visits, one patient alone at the top; the others stand among each other, from
    about 50 to about 131 kg."""
    draw = random.Random(seed)
    made: "list[list[float]]" = [[*top]]
    while len(made) < people:
        own = draw.uniform(54.0, 126.0)
        made += [[min(round(own + draw.gauss(0.0, 1.5), 1), 131.0) for _visit in range(VISITS)]]
    return made


def _moved(made: "list[list[float]]", places: int = 1, **more: typing.Any) -> "tuple[list[str], list[str] | None]":
    cells = [f"{number:.{places}f}" for weights in made for number in weights]
    owners = [person for person in range(len(made)) for _number in made[person]]
    return cells, inside_trajectories.lonely_numbers_moved(cells, owners, 7, **more)


# -- the numbers of a patient who stands alone ------------------------------------------------------------------------


def test_the_patient_who_stands_alone_gets_numbers_nobody_has() -> None:
    """Mutants: the numbers left as they stand; every number of the column moved; a number moved past its next one; the
    highest number moved too; a number taken twice."""
    made = _clinic(1200, 1)
    cells, moved = _moved(made)
    assert moved is not None
    assert [at for at in range(len(cells)) if cells[at] != moved[at]] == [0, 1, 2, 3]
    assert moved[4] == "141.1"
    fresh = moved[:4]
    assert not {*fresh} & {*cells}
    assert len({*fresh}) == 4
    for number, old, low, high in zip(fresh, ALONE, (131.0, *ALONE), ALONE[1:]):
        assert low < float(number) < high, (number, old)
        nearest = min(abs(other - old) for other in ALONE if other != old)
        assert 0.1 - 1e-9 <= abs(float(number) - old) <= max(0.3, nearest / 2) + 1e-9
    assert abs(statistics.fmean(float(cell) for cell in fresh) - statistics.fmean(ALONE[:4])) <= 0.3
    # ...the order of the cells: nobody changes places with anybody.
    before = sorted(range(len(cells)), key=[float(cell) for cell in cells].__getitem__)
    after = sorted(range(len(moved)), key=[float(cell) for cell in moved].__getitem__)
    assert before == after


def test_the_lightest_patient_too() -> None:
    """Alone at the low end: the lowest number stays, the other four move. Mutant: only the upper end read."""
    low = [36.1, 37.0, 39.4, 41.8, 42.6]
    cells, moved = _moved([low, *_clinic(1200, 18)[1:]])
    assert moved is not None and [at for at in range(len(cells)) if cells[at] != moved[at]] == [1, 2, 3, 4]


def test_numbers_side_by_side_and_evenly_spaced() -> None:
    """Four of his five one step apart: the two with room move, three steps at most. Five evenly spaced: no two become one
    number. Mutants: half of the way to his own nearest number alone; a number given twice."""
    others = _clinic(1200, 19)[1:]
    cells, moved = _moved([[140.1, 140.2, 140.3, 140.4, 143.0], *others])
    assert moved is not None and moved[1:3] == cells[1:3] and moved[4] == cells[4]
    assert 139.8 <= float(moved[0]) <= 140.0 and 140.5 <= float(moved[3]) <= 140.7
    even = [f"{number:.1f}" for weights in ([134.1, 134.9, 135.7, 136.5, 137.3], *others) for number in weights]
    owners = [person for person in range(1200) for _visit in range(VISITS)]
    for seed in range(40):
        spaced = inside_trajectories.lonely_numbers_moved(even, owners, seed)
        assert spaced is not None and len({*spaced[:VISITS]} - {*even}) == 4


def test_the_numbers_move_up_and_down_in_turn() -> None:
    """His average stands, and no number is one the column would write without its place after the point (`135` for 135.0).
    Mutants: every number moved to one side; a last figure of nought."""
    drifts: "list[float]" = []
    for seed in range(40):
        made = _clinic(300, seed)
        moved = _moved([[*ALONE], *made[1:]])[1]
        assert moved is not None
        cells = [f"{number:.1f}" for number in ALONE]
        again = inside_trajectories.lonely_numbers_moved(
            [*cells, *_moved(made)[0][VISITS:]], [person for person in range(300) for _visit in range(VISITS)], seed)
        assert again is not None
        assert not [cell for cell in again[:VISITS] if cell.endswith("0")]
        drifts += [math.fsum(float(cell) for cell in again[:VISITS]) - math.fsum(ALONE)]
    assert max(abs(drift) for drift in drifts) <= 1.3
    assert abs(statistics.fmean(drifts)) <= 0.3


def test_no_number_moves_by_more_than_a_twentieth_of_itself() -> None:
    """A tumour marker of 3,000 to 21,000 beside clinics' 1 to 900: half of the way to the next would take thousands off
    it, and the spread of the column hangs on such numbers. Mutant: no bound but the half of the way."""
    draw = random.Random(16)
    others = [[float(round(draw.uniform(1.0, 900.0))) for _visit in range(VISITS)] for _person in range(1500)]
    far = [3000.0, 5200.0, 9100.0, 14000.0, 21000.0]
    for seed in range(20):
        cells = [f"{number:.0f}" for numbers in (far, *others) for number in numbers]
        owners = [person for person in range(1501) for _visit in range(VISITS)]
        moved = inside_trajectories.lonely_numbers_moved(cells, owners, seed)
        assert moved is not None and moved[4:] == cells[4:]
        shares = [abs(float(moved[at]) / far[at] - 1.0) for at in range(4)]
        assert 0.0 < min(shares) and 0.01 < max(shares) <= 0.05, shares


def test_nothing_moves_where_nobody_stands_alone() -> None:
    """Not one cell: a column of a clinic without him, one row a patient, one number a patient, whole numbers with many
    equal values, and a patient with as many cells of others between his own as he has himself."""
    others = _clinic(1200, 2)[1:]
    ladder = [[60.0 + 0.1 * (at + 25 * visit) for visit in range(VISITS)] for at in range(500)]
    assert _moved(ladder)[1] is None
    assert _moved([[weights[0]] for weights in _clinic(3000, 3)])[1] is None
    assert _moved([[weights[0]] * VISITS for weights in _clinic(1200, 4)])[1] is None
    draw = random.Random(5)
    assert _moved([[float(round(72 + draw.gauss(0.0, 9.0))) for _visit in range(VISITS)] for _person in range(4000)], 0)[1] is None
    # ...two patients whose weights stand among each other's, above everybody else.
    pair = [[140.0, 142.0, 144.0, 146.0, 148.0], [141.0, 143.0, 145.0, 147.0, 149.0]]
    cells = [f"{number:.1f}" for weights in (*pair, *others) for number in weights]
    owners = [person for person in range(len(others) + 2) for _visit in range(VISITS)]
    alone = inside_trajectories.lonely_numbers_moved(cells, owners, 7)
    assert alone is None or alone[:4] != cells[:4]


def test_fewer_cells_of_others_than_his_own_leave_him_alone() -> None:
    """One weight of another patient among his five: still the real patient's five but one. Five: he stands among others.
    Mutant: only an unbroken block read."""
    made = _clinic(1200, 6)
    for among, touched in ((1, True), (4, True), (5, False)):
        more = [[134.9 + 1.2 * at] + [90.0 + at + 0.1 * visit for visit in range(4)] for at in range(among)]
        cells, moved = _moved([*made, *more])
        changed = [] if moved is None else [at for at in range(VISITS) if cells[at] != moved[at]]
        assert bool(changed) == touched, (among, changed)


def test_a_number_he_shares_moves_with_every_cell_that_holds_it() -> None:
    """Two numbers of his that another patient's cells hold too: equal cells stay equal. Mutants: his cell alone moved;
    a shared number left; a number another cell writes without its place after the point moved between two whole ones."""
    made = _clinic(1200, 17)
    cells, moved = _moved([*made, [137.8, 90.0, 91.0, 92.0, 93.0], [140.2, 90.0, 91.0, 92.0, 93.0]])
    assert moved is not None
    for his, other in ((2, 6000), (3, 6005)):
        assert cells[his] == cells[other] and cells[his] != moved[his] == moved[other]
    assert [at for at in range(len(cells)) if cells[at] != moved[at]] == [0, 1, 2, 3, 6000, 6005]
    owners = [person for person in range(1201) for _visit in range(VISITS)]
    for his, other in (("135.0", "135"), ("135", "135.0")):
        whole = ["134.6", his, "137.8", "140.2", "141.1", *cells[VISITS:6000], other, "90.0", "91.0", "92.0", "93.0"]
        again = inside_trajectories.lonely_numbers_moved(whole, owners, 7)
        assert again is not None and (again[1], again[6000]) == (his, other) and again[2] != whole[2]


def test_a_clock_is_left_as_it_runs() -> None:
    """Minutes since a study began: every operation has its own stretch of them, and the time from one row to the next
    is what is read there. Up to ten patients alone are a scale's, eleven of two hundred a clock's, whoever else has one
    number alone, and twelve of twelve hundred a scale's again. Mutants: no limit; ten in any clinic; the share taken of
    all patients."""
    draw = random.Random(14)
    clock: "list[list[float]]" = []
    for _operation in range(1000):
        begun = draw.randrange(525_600)
        clock += [[float(begun + 9 * row + draw.randrange(5)) for row in range(VISITS)]]
    assert _moved(clock, 0)[1] is None
    crowd = [[round(80.0 + draw.uniform(-9.0, 9.0), 1) for _visit in range(VISITS)] for _person in range(190)]
    for alone in (10, 11):
        far = [[200.0 + 20 * person + 2.5 * visit for visit in range(VISITS)] for person in range(alone)]
        assert (_moved([*far, *crowd])[1] is None) == (alone == 11)
        assert (_moved([*far, *crowd, *[[60.0 + 0.1 * (person % 400)] for person in range(3000)]])[1] is None) == (alone == 11)
    far = [[200.0 + 20 * person + 2.5 * visit for visit in range(VISITS)] for person in range(12)]
    assert _moved([*far, *_clinic(1200, 15)[1:]])[1] is not None


# -- the scale ---------------------------------------------------------------------------------------------------------


def test_whole_numbers_that_follow_each_other_stay() -> None:
    """No number stands between 221 and 222, so nothing can move there; where there is room the next number moves."""
    draw = random.Random(8)
    others = [[float(round(130 + draw.gauss(0.0, 12.0))) for _visit in range(VISITS)] for _person in range(2000)]
    others = [[min(number, 200.0) for number in weights] for weights in others]
    cells, moved = _moved([[220.0, 221.0, 222.0, 223.0, 224.0], *others], 0)
    assert moved is not None and moved[1:5] == cells[1:5]
    assert 200 < int(moved[0]) < 220


def test_a_step_of_the_scale_is_kept() -> None:
    """A weight written by five grams, but for one cell in fifty, stays one of five grams. Mutants: the last figure drawn
    whatever the column writes; every cell asked to be of five."""
    draw = random.Random(9)
    births = [[float(5 * round((3300 + own + draw.gauss(0.0, 60.0)) / 5)) for _visit in range(VISITS)]
              for own in (draw.gauss(0.0, 420.0) for _person in range(2000))]
    births = [[min(max(number, 1900.0), 4900.0) + (draw.random() < 0.02) for number in weights] for weights in births]
    cells, moved = _moved([[5220.0, 5305.0, 5360.0, 5475.0, 5530.0], *births], 0)
    assert moved is not None and all(moved[at] != cells[at] for at in range(4))
    assert all(int(cell) % 5 == 0 for cell in moved[:VISITS])
    # ...and one with no place of five grams free beside it stays, though there are grams between. Mutant: a finer step.
    cells, moved = _moved([[5220.0, 5225.0, 5230.0, 5235.0, 5530.0], *births], 0)
    assert moved is not None and [at for at in range(VISITS) if cells[at] != moved[at]] == [0, 3]


def test_a_round_number_stays_round() -> None:
    """Fluid charted to 50 ml by most and to the millilitre by some; weights typed to the kilogram among weights to the
    hundred grams: a number of his typed to 50 becomes one of 50, one typed `.0` one typed `.0`, one to the millilitre
    any. Mutant: every number moved by the step of the scale."""
    draw = random.Random(25)
    others = [[float(50 * draw.randrange(10, 70) if draw.random() < 0.7 else draw.randrange(500, 3500)) for _visit in range(VISITS)]
              for _person in range(600)]
    owners = [person for person in range(601) for _visit in range(VISITS)]
    cells = [f"{number:.0f}" for numbers in ([5250.0, 5700.0, 6150.0, 6643.0, 7100.0], *others) for number in numbers]
    any_step = 0
    for seed in range(20):
        moved = inside_trajectories.lonely_numbers_moved(cells, owners, seed)
        assert moved is not None and [int(cell) % 50 for cell in moved[:3]] == [0, 0, 0] and moved[4:] == cells[4:]
        assert all(moved[at] != cells[at] for at in range(4))
        any_step += int(moved[3]) % 10 != 0
    assert any_step >= 10
    whole = [[float(round(number)) if draw.random() < 0.5 else number for number in weights] for weights in _clinic(1200, 26)[1:]]
    cells, moved = _moved([[134.0, 137.0, 140.0, 143.4, 147.1], *whole])
    assert moved is not None and [at for at in range(len(cells)) if cells[at] != moved[at]] == [0, 1, 2, 3]
    assert [cell[-2:] for cell in moved[:3]] == [".0", ".0", ".0"] and moved[3][-2:] != ".0"


def test_a_scale_with_one_common_number_is_a_scale() -> None:
    """Six in ten cells at the least an assay can read, the others spread: his numbers move. Mutant: the common number's
    cells counted among those that ought to spread."""
    draw = random.Random(23)
    others = [[5.0 if draw.random() < 0.6 else round(draw.uniform(5.0, 990.0), 1) for _visit in range(VISITS)] for _person in range(400)]
    cells, moved = _moved([[1200.2, 1317.7, 1439.9, 1561.1, 1684.4], *others])
    assert moved is not None and [at for at in range(len(cells)) if cells[at] != moved[at]] == [0, 1, 2, 3]


@pytest.mark.parametrize("amounts", [(325.0, 500.0, 650.0, 1000.0), (8.0, 16.0, 32.0, 64.0, 128.0, 256.0)])
def test_tablets_and_titres_are_no_scale(amounts: "tuple[float, ...]") -> None:
    """The one patient on the two highest: no number between them is one that can be. Mutant: every number a scale."""
    draw = random.Random(10)
    others = [[draw.choice(amounts) for _visit in range(VISITS)] for _person in range(1500)]
    top = amounts[-1]
    assert _moved([[4 * top, 2 * top, 4 * top, 2 * top, 2 * top], *others], 0)[1] is None


def test_the_form_of_the_cell_is_kept() -> None:
    """A decimal comma, a unit beside the number, an empty cell and a code for one: each as it was written."""
    made = _clinic(800, 11)
    plain, moved = _moved(made)
    assert moved is not None
    owners = [person for person in range(len(made)) for _number in made[person]]
    again = inside_trajectories.lonely_numbers_moved([f"{cell} kg" for cell in plain], owners, 7)
    assert again == [f"{cell} kg" for cell in moved]
    comma = inside_trajectories.lonely_numbers_moved([cell.replace(".", ",") for cell in plain], owners, 7, True)
    assert comma == [cell.replace(".", ",") for cell in moved]
    # ...`999` for an empty cell is no weight, so 141.1 stays the highest number and does not move towards it.
    cells = [*plain, *["999" for _row in range(60)], "", "refused"]
    whose = [*owners, *[person % 800 for person in range(62)]]
    coded = inside_trajectories.lonely_numbers_moved(cells, whose, 7, codes=("999",))
    assert coded is not None and coded[4] == "141.1" and coded[len(plain):] == cells[len(plain):]
    assert all(coded[at] != cells[at] for at in range(4))


def test_numbers_below_nought() -> None:
    """A base excess of -19.6 to -12.9, alone below everybody's -9 to 25: each number stays on its side of nought.
    Mutants: the sign not read (-15.8 among the 15.8 of others); a number moved past nought, or onto it."""
    draw = random.Random(24)
    others = [[round(draw.uniform(-9.0, 25.0), 1) for _visit in range(VISITS)] for _person in range(1000)]
    cells, moved = _moved([[-19.6, -17.3, -15.8, -14.1, -12.9], *others])
    assert moved is not None and [at for at in range(len(cells)) if cells[at] != moved[at]] == [1, 2, 3, 4]
    assert all(cell[0] == "-" for cell in moved[:VISITS])
    far = [[abs(number) + 5.0 for number in numbers] for numbers in others]
    cells = [f"{number:.1f}" for numbers in ([-4.0, 0.1, 1.9, 3.0, 4.1], *far) for number in numbers]
    owners = [person for person in range(1001) for _visit in range(VISITS)]
    beside: "set[str]" = set()
    for seed in range(40):
        near = inside_trajectories.lonely_numbers_moved(cells, owners, seed)
        assert near is not None
        beside |= {near[1]}
    assert beside <= {"0.2", "0.3", "0.4"}


def test_what_stands_for_no_number_is_none() -> None:
    """`text-1` stands for a typed remark and `>500` for a result past the end of the assay: neither is read as 1 or 500,
    and neither changes. Mutant: any cell with figures in it read as their number."""
    made = _clinic(800, 12)
    cells = [f"{number:.1f}" for weights in made for number in weights]
    owners = [person for person in range(len(made)) for _visit in range(VISITS)]
    cells[3:4], cells[40:43] = ["text-2"], ["text-1", ">500", "95.0/70.0"]
    moved = inside_trajectories.lonely_numbers_moved(cells, owners, 7)
    assert moved is not None and [at for at in range(len(cells)) if cells[at] != moved[at]] == [0, 1, 2]


# -- through the shipped commands --------------------------------------------------------------------------------------


def _described(folder: pathlib.Path, places: int) -> "dict[str, typing.Any]":
    """A clinic of 20,000 rows described by the command, its weights to the hundred grams with one patient alone at the
    top, how tall he is and the body mass index worked out from the two (``places`` 1), or to the kilogram without him (0);
    its private record in the test's own folder, and one twin."""
    made = _clinic(4000, 21, ALONE if places else (92.0, 91.0, 90.0, 93.0, 92.0))
    draw = random.Random(22)
    names = ["patient", "kilos", "pulse", "tall", "mass_index"][:5 if places else 3]
    rows: "list[list[str]]" = []
    for person in range(len(made)):
        tall = round(draw.gauss(169.0, 9.0))
        for kilos in made[person]:
            rows += [[f"P{100000 + 7 * person}", f"{kilos:.{places}f}", f"{round(draw.gauss(80.0, 9.0))}", f"{tall}",
                      f"{kilos / (tall / 100) ** 2:.1f}"][:len(names)]]
    asked = {"person": "patient", "declared": ["--person", "patient"], "kinds": {name: S.VALUE for name in names[1:]}}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: S.places(folder))
        found = typing.cast("dict[str, typing.Any]",
                            S.run(folder, (names, rows, asked)))
        found["record"] = inside.load_record(sorted(S.places(folder).private.glob(f"*{inside.SUFFIX}"))[0])
    # ...the file that the loader is given is the fixture's, byte for byte the one that the command wrote.
    found["path"] = f"{fixtures.write_profile(folder, 'sweep-profile.json', found['profile'])}"
    assert pathlib.Path(found["path"]).read_bytes() == (folder / "out" / "sweep-profile.json").read_bytes()
    return found


def _drawn(found: "dict[str, typing.Any]", record: object, seed: int) -> "dict[str, list[str]]":
    twin = S.twin_drawn(found["path"], record, seed)
    return {name: twinstore.column_cells(twin.held_columns[at]) for at, name in enumerate(twin.names)}


def _only_the_columns_and_the_patients_of_the_record(found: "dict[str, typing.Any]", monkeypatch: pytest.MonkeyPatch) -> None:
    """The step reads the columns whose cells are the real column's own numbers, by the patients of the record, and none
    that another rule settles. Mutants: each condition left out; the stay read as the patient."""
    profile = contract.load_profile(found["path"])
    rows = 5 * 4000
    whose = [f"P{row // 5}" for row in range(rows)]
    kilos = [f"{number:.1f}" for weights in _clinic(4000, 21) for number in weights]
    held = tuple(twinstore.held_column(cells) for cells in (whose, kilos, [f"{row}" for row in range(rows)]))

    def written(record: object, coded: "typing.Collection[str]" = (), described: "contract.Profile" = profile,
                moved: "dict[str, list[str]] | None" = None) -> "dict[str, list[str]]":
        return generation.lonely_numbers_moved(described, record, held, ["patient", "kilos", "pulse"],
                                               {} if moved is None else moved, set(coded), 0)

    def as_described(**more: typing.Any) -> contract.Profile:
        return dataclasses.replace(profile, columns=tuple(
            dataclasses.replace(column, **more) if column.name == "kilos" else column for column in profile.columns))

    def with_entry(**more: object) -> object:
        record = copy.deepcopy(found["record"])
        record["zones"]["text"]["columns"]["kilos"].update(more)
        return record

    every = written(found["record"])
    assert [*every] == ["kilos"] and [at for at in range(rows) if every["kilos"][at] != kilos[at]] == [0, 1, 2, 3]
    assert not written(found["record"], {"kilos"})
    assert not written(with_entry(mode=inside_text.MODE_FREE)) and not written(with_entry(**{inside_text.CENSUS_JOINED: True}))
    assert not written(found["record"], described=as_described(computed_from="pulse"))
    # ...the cells another step wrote before it, and a number that stands for an empty cell.
    assert not written(found["record"], moved={"kilos": kilos[5:10] + kilos[5:]})
    assert written(found["record"], described=as_described(missing_by_source={"141.1": 1}))["kilos"][3] == "140.2"
    for zone, columns in ((inside_text.BANDS_ZONE, "banded_columns"), (inside_text.FEW_ZONE, "few_columns")):
        record = copy.deepcopy(found["record"])
        record["zones"][zone] = {}
        with monkeypatch.context() as patch:
            patch.setattr(inside_text, columns, lambda _zone: ("kilos",))
            assert not written(record)
    with monkeypatch.context() as patch:
        patch.setattr(contract, "position_like", lambda _grain: ("kilos",))
        assert not written(found["record"])
    with monkeypatch.context() as patch:
        patch.setattr(generation, "_declared_a_decimal_comma", lambda *_column: True)
        assert not written(found["record"])
    # ...a stay on each row, five of them one patient's.
    by_stay = copy.deepcopy(found["record"])
    by_stay["zones"]["relations"]["person"] = "pulse"
    assert not written(by_stay)
    with monkeypatch.context() as patch:
        patch.setattr(inside_relations, "outer_of", lambda _zone: types.SimpleNamespace(column="patient"))
        assert [*written(by_stay)] == ["kilos"]


def _apart(twin: "dict[str, list[str]]") -> "list[float]":
    """Each row's body mass index less the one that its two parts give."""
    return [float(index) - float(kilos) / (float(tall) / 100) ** 2
            for index, kilos, tall in zip(twin["mass_index"], twin["kilos"], twin["tall"])]


def test_no_twin_gives_one_patient_his_weights(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Four of the draws in which, with the step left out, one patient of the twin holds nothing but his weights (five of
    the first twenty); with it nobody does. The lowest and the highest weight, the average and the spread stand, the body
    mass index is as near to its two parts as without the step, on all rows and on those it touched, and the report
    says why."""
    found = _described(tmp_path, 1)
    top = {f"{number:.1f}" for number in ALONE}
    real = [float(row[1]) for row in found["real"]]

    def held_whole(twins: "list[dict[str, list[str]]]") -> "list[int]":
        counted: "list[int]" = []
        for twin in twins:
            held: "dict[str, set[str]]" = collections.defaultdict(set)
            for person, cell in zip(twin["patient"], twin["kilos"]):
                held[person] |= {cell}
            counted += [sum(1 for person in held if len(held[person]) > 1 and held[person] <= top)]
            numbers = [float(cell) for cell in twin["kilos"]]
            assert (min(numbers), max(numbers)) == (min(real), 141.1)
            assert statistics.fmean(numbers) == pytest.approx(statistics.fmean(real), abs=0.02)
            assert statistics.pstdev(numbers) == pytest.approx(statistics.pstdev(real), rel=0.002)
        return counted

    moved = [_drawn(found, found["record"], seed) for seed in (6, 12, 14, 15)]
    assert held_whole(moved) == [0, 0, 0, 0]
    assert " ".join(generation.LONELY_NUMBERS_NOTE.split()) in " ".join(found["report"].split())
    _only_the_columns_and_the_patients_of_the_record(found, monkeypatch)
    monkeypatch.setattr(generation, "lonely_numbers_moved", lambda *_given: {})
    left = [_drawn(found, found["record"], seed) for seed in (6, 12, 14, 15)]
    assert held_whole(left) == [1, 1, 1, 1]
    for now, before in zip(moved, left):
        apart, was = _apart(now), _apart(before)
        assert statistics.pstdev(apart) == pytest.approx(statistics.pstdev(was), abs=0.002)
        touched = [row for row in range(len(apart)) if (now["kilos"][row], now["mass_index"][row]) != (before["kilos"][row], before["mass_index"][row])]
        assert 0 < len(touched) < 60
        assert statistics.fmean(abs(apart[row]) for row in touched) <= statistics.fmean(abs(was[row]) for row in touched) + 0.2


def test_a_clinic_where_nobody_stands_alone_is_written_as_before(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Weights to the kilogram, many patients on each: the same twins with the step and without it, and nothing said."""
    found = _described(tmp_path, 0)
    with_it = [_drawn(found, found["record"], seed) for seed in range(2)]
    monkeypatch.setattr(generation, "lonely_numbers_moved", lambda *_given: {})
    assert with_it == [_drawn(found, found["record"], seed) for seed in range(2)]
    assert generation.LONELY_NUMBERS_NOTE[:40] not in " ".join(found["report"].split())
