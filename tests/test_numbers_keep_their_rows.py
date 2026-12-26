"""A number column its description joins the rare numbers of keeps how many rows hold each number (plan P4-D756)."""

import collections
import random

import pytest

from synthtwin import cli, inside_text

ROWS = 4_000


def _entry(cells: "list[str]") -> "dict[str, object]":
    entry = inside_text.entry_of(cells, inside_text.MODE_CENSUS, [""], None, 1)
    assert entry is not None
    entry[inside_text.CENSUS_JOINED] = True
    return entry


def _real(seed: int) -> "list[str]":
    draw = random.Random(seed)
    return [draw.choices(["0.21", "0.4", "0.5", "0.6", "1"], [5, 35, 32, 18, 10])[0] for _ in range(ROWS)]


def _stairs() -> "list[str]":
    return [f"0.{30 + row * 30 // ROWS}" for row in range(ROWS)]


def _dealt(cells: "list[str]", persons: "list[int] | None", owners: "list[int] | None") -> "list[str] | None":
    zone = inside_text.zone_of({"FIO2": _entry(_real(1))})
    return inside_text.write_column(zone, "FIO2", cells, 0, persons, None, owners)


def test_the_common_numbers_stand_on_their_share_of_the_rows() -> None:
    written = _dealt(_stairs(), None, None)
    assert written is not None
    real, twin = collections.Counter(_real(1)), collections.Counter(written)
    assert set(twin) == set(real)
    for number in real:
        assert abs(twin[number] - real[number]) <= 1


def test_the_order_of_the_rows_stands() -> None:
    written = _dealt(_stairs(), None, None)
    assert written is not None
    assert [float(each) for each in written] == sorted(float(each) for each in written)


def test_a_column_that_is_near_is_left_to_the_byte() -> None:
    assert _dealt(_real(2), None, None) is None


def test_one_persons_cells_of_one_number_stay_alike() -> None:
    """Every number keeps its rows to the cell, and no more persons are parted than there are steps between two numbers."""
    cells = _stairs()
    owners = [row // 7 for row in range(ROWS)]
    written = _dealt(cells, None, owners)
    assert written is not None
    assert collections.Counter(written) == collections.Counter(_real(1))
    held: "dict[tuple[int, str], set[str]]" = collections.defaultdict(set)
    for row in range(ROWS):
        held[(owners[row], cells[row])].add(written[row])
    assert sum(1 for each in held.values() if len(each) > 1) <= 4


def test_a_number_on_one_row_keeps_it() -> None:
    """A person's nine cells would pass it by; one person of a single cell takes it."""
    real = ["1"] * 1_803 + ["2"] + ["3"] * 2_196
    zone = inside_text.zone_of({"X": _entry(real)})
    owners = [10_000 + row if 1_890 <= row < 1_935 else row // 9 for row in range(ROWS)]
    written = inside_text.write_column(zone, "X", ["5"] * ROWS, 0, None, None, owners)
    assert written is not None and collections.Counter(written) == collections.Counter(real)
    held: "dict[int, set[str]]" = collections.defaultdict(set)
    for row in range(ROWS):
        held[owners[row]].add(written[row])
    assert all(len(each) == 1 for each in held.values())


def test_a_column_of_one_number_a_person_keeps_one() -> None:
    persons = [row // 7 for row in range(ROWS)]
    written = _dealt([f"0.{30 + row % 7}" for row in range(ROWS)], persons, persons)
    assert written is not None
    held: "dict[int, set[str]]" = collections.defaultdict(set)
    for row in range(ROWS):
        held[persons[row]].add(written[row])
    assert all(len(each) == 1 for each in held.values())


@pytest.mark.parametrize("blank", ["", "  "])
def test_blank_cells_stay_blank(blank: str) -> None:
    cells = _stairs()
    for row in range(0, ROWS, 9):
        cells[row] = blank
    written = _dealt(cells, None, None)
    assert written is not None
    assert [row for row in range(ROWS) if written[row] == blank] == list(range(0, ROWS, 9))


BLOCK = {"name": "FIO2", "role": "continuous", "missing_by_source": {"": 3}}


def test_the_record_counts_the_column_as_its_description_joins_it() -> None:
    entry = cli._joined_census_of(BLOCK, "FIO2", _real(1) + ["", "", ""])
    assert entry is not None and inside_text.CENSUS_JOINED in entry
    assert sorted(str(each[0]) for each in entry["census"]) == ["0.21", "0.4", "0.5", "0.6", "1"]  # type: ignore[attr-defined]


@pytest.mark.parametrize("name, cells", [
    ("AGE", [f"{40 + row % 30}" for row in range(ROWS)]), ("PATIENT_ID", _real(1)), ("ACCOUNT_NUMBER", _real(1)), ("ZIP", _real(1)),
    ("SCORE", [f"{row % 1500}.5" for row in range(ROWS)]), ("NUMBER", [f"{row % 99}" for row in range(ROWS)])])
def test_no_age_no_record_number_and_no_long_list_is_counted(name: str, cells: "list[str]") -> None:
    assert cli._joined_census_of({**BLOCK, "name": name}, name, cells) is None


def test_a_heap_on_one_number_alone_is_seen() -> None:
    """The share of the rows up to each number stays near while one of them holds too many."""
    real = [f"{row % 100}.5" for row in range(ROWS)]
    heaped = [cell if not 46 <= float(cell) < 54 else "50.5" for cell in real]
    zone = inside_text.zone_of({"X": _entry(real)})
    assert inside_text.write_column(zone, "X", heaped, 0) is not None


def test_a_column_that_drifts_with_no_heap_is_seen() -> None:
    """No number holds many rows too many, and the tenth of the rows that should stand lowest is gone."""
    real = [f"{row % 100}.5" for row in range(ROWS)]
    zone = inside_text.zone_of({"X": _entry(real)})
    assert inside_text.write_column(zone, "X", [f"{10 + row % 100}.5" for row in range(ROWS)], 0) is not None
