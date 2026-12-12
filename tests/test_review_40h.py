"""Release 40h's outside review (gpt-6-astra, ultra; one pass, REJECT, five items), each fixed with a case here.

Plan P4-D591. Every table is invented at run time; nothing is committed. Each case is red on the mutant its docstring
names (the fix taken back), and the other direction stands beside it where there is one.

1. HIPAA: twenty typing slips of `115` among 19,980 ages took a neutral column of ages out of the age reach, and its
   twin wrote 3,200 real ages from 91 to 104. Lane PUBFIX-1's rule now asks one in a hundred of the column's numbers
   from 111 to 125, on seven different numbers at least (`taxonomy.safe_harbor_reach`); weights and mean arterial
   pressures still leave the reach.
2. HIPAA: ten real ZIP codes ending in nought, each on 2,000 rows of a neutral column answered `code`, were freed by
   lane PUBFIX-1's multiples of ten and written in the twin at their real counts. The signal is gone: a ZIP code's
   reach is freed by a name alone (`taxonomy.named_as_no_zip`).
3. HIPAA: a plain list of codes' pool released beside an open ID-number question (lane STATREV-2's `cli._pools_wait`)
   on a table whose only key was a padded patient number: the description held back a value 5 people hold on 50
   rows, and the inside record's text zone, counting the tail in rows, wrote it again on all 50 twin rows. Beside a
   subject the record does not read, a label's tail is not written from the real cells
   (`cli._inside_record_written(counted_in_others=)`).
4. The floored settle (`inside_relations._settled`, lane STATREV-2) released its rows once, and a released row whose
   only allowed class had filled stayed while rows that could fill the short class stood unread: counts one short of
   attainable targets. The rows of a class still over its target are read again.
5. Work: the chance test (`inside_relations._mixed_by_chance`) raised every value to every person size, superlinear
   for a second identifier (one value a person). Each count's power is taken once, and nothing is reckoned where no
   person is mixed.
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
import unanswered_identifier_shapes as shapes
from synthtwin import cli, inside, inside_relations, installation, taxonomy

ROWS = 20000
FLOOR = 11


def _reach(cells: "list[str]", **said: bool) -> str:
    return taxonomy.safe_harbor_reach(cells, False, frozenset({""}), FLOOR, **said)


# -- 1. a few typing slips past 110 free no column of ages ------------------------------------------------------------


def _ages_with_slips(slips: "list[str]") -> "list[str]":
    """Codex's ages: 18 to 104 in turn on every other row, the slips last."""
    return [f"{18 + row % 87}" for row in range(ROWS - len(slips))] + slips


def test_twenty_slips_of_one_value_keep_a_column_of_ages_in_the_reach() -> None:
    """Codex's case: ages 18 to 104 on 19,980 rows beside `115` on 20 (one row in a thousand) under a neutral name.

    MUTANT: the share at one in a thousand (lane PUBFIX-1's `_BEYOND_LIVES_PARTS` 1000) and seven values not asked:
    the column reads no ages, and its twin wrote 3,200 real ages from 91 to 104."""
    assert _reach(_ages_with_slips(["115"] * 20)) == taxonomy.SAFE_HARBOR_AGES


def test_slips_on_one_row_in_two_hundred_over_every_value_keep_their_reach() -> None:
    """Typing slips spread over 111 to 125, on one row in two hundred: still ages (one in a hundred is asked).

    MUTANT: the share at one in a thousand: the column reads no ages."""
    draw = random.Random(1102)
    assert _reach(_ages_with_slips([f"{draw.randint(111, 125)}" for _slip in range(100)])) == taxonomy.SAFE_HARBOR_AGES


def test_one_code_past_110_on_many_rows_keeps_its_reach() -> None:
    """One value of the range, `120`, on one row in fifty beside ages (a code such as 'not known'): still ages, since
    a measurement's numbers past 110 run over many different values.

    MUTANT: the seven different values not asked (`_BEYOND_LIVES_VALUES` 1): the column reads no ages."""
    assert _reach(_ages_with_slips(["120"] * 400)) == taxonomy.SAFE_HARBOR_AGES


def test_measurements_far_past_110_still_leave_the_reach() -> None:
    """The other direction: weights in kilograms (a sixteenth of them from 111 to 125 kg) and mean arterial pressures
    (about one in forty) under neutral names read no ages, as lane PUBFIX-1 left them; diastolic pressures, one in
    five hundred, keep their age question again (the price, P4-D591)."""
    draw = random.Random(1104)
    weights = [f"{min(242.6, max(3.1, draw.gauss(80.0, 22.0))):.1f}" for _row in range(ROWS)]
    pressures = [f"{min(299, max(20, round(draw.gauss(80.0, 16.0))))}" for _row in range(ROWS)]
    diastolic = [f"{2 * round(min(140.0, max(0.0, draw.gauss(71.0, 13.5))) / 2)}" for _row in range(ROWS)]
    assert _reach(weights) == ""
    assert _reach(pressures) == ""
    assert _reach(diastolic) == taxonomy.SAFE_HARBOR_AGES


# -- 2. ZIP codes ending in nought stay ZIP codes ---------------------------------------------------------------------

_ZIPS_ENDING_IN_NOUGHT = ("90010", "90020", "90040", "90210", "90220", "90230", "90240", "90250", "90260", "90270")


def test_ten_zip_codes_ending_in_nought_keep_their_reach() -> None:
    """Codex's case: ten ZIP codes, every one a multiple of ten, each on 2,000 rows. A name saying an amount frees
    them (the other direction); their numbers do not.

    MUTANT: lane PUBFIX-1's multiples of ten put back: the column reads no ZIP codes."""
    cells = [code for code in _ZIPS_ENDING_IN_NOUGHT for _row in range(ROWS // 10)]
    assert _reach(cells) == taxonomy.SAFE_HARBOR_ZIPS
    assert _reach(cells, zip_free=True) == ""


def test_zip_codes_ending_in_nought_answered_code_reach_no_twin(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Through the commands, nobody at the keyboard: the neutral column of those ZIP codes declared a code
    (`--code c9`, a truthful answer to its fixed-width question) is still held by its Safe Harbor question, and no
    twin cell is a real ZIP code.

    MUTANT: as above: the twin wrote all 20,000 real ZIP codes at their real counts."""
    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: False)
    draw = random.Random(1105)
    source = tmp_path / "z.csv"
    with open(source, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["pid", "c9", "visits"])
        for row in range(ROWS):
            writer.writerow([f"{300001 + row}", _ZIPS_ENDING_IN_NOUGHT[row % 10], f"{draw.randint(0, 30)}"])
    screen = io.StringIO()
    twin_folder = tmp_path / "twin"
    twin_folder.mkdir()
    with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
        assert cli.main(["profile", f"{source}", "--code", "c9", "--out-dir", f"{tmp_path}", "--replace"]) == 0, \
            screen.getvalue()[-2000:]
        assert cli.main(["generate", f"{tmp_path / 'z-profile.json'}", "--out-dir", f"{twin_folder}", "--seed", "0",
                         "--replace"]) == 0, screen.getvalue()[-2000:]
    with open(twin_folder / "z-twin.csv", encoding="utf-8", newline="") as handle:
        twin = [row["c9"] for row in csv.DictReader(handle)]
    assert len(twin) == ROWS
    assert not [cell for cell in twin if cell in _ZIPS_ENDING_IN_NOUGHT]


# -- 3. a pool released beside an open ID-number question writes no rare value from the record ------------------------


def _places(folder: pathlib.Path) -> inside.Places:
    """The run's own private folder, outside every temporary root, as on a person's computer."""
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


@contextlib.contextmanager
def _on_a_computer_of_its_own(folder: pathlib.Path) -> "typing.Iterator[None]":
    """The inside record switched on, its private folder the run's own, nobody at the keyboard, the screen kept."""
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, fixtures.another_installation(folder / "installation"), \
            shapes.nobody_at_the_keyboard(), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: _places(folder))
        yield


def test_a_pool_beside_a_padded_patient_number_writes_no_rare_value(tmp_path: pathlib.Path) -> None:
    """Codex's case: 2,000 people of ten rows, their only key a padded number (`col_007`, put the padded-number
    question and left open), and a drug column `Steady` on the first five people's 50 rows, `No` and `Yes` in turn
    elsewhere. Described with nobody at the keyboard and generated, the inside record written: the
    description keeps `No` and `Yes` and holds back the value five people hold, and the twin writes it nowhere.

    MUTANT: `counted_in_others` not read (the tail counted in rows as lane STATREV-2 left it): the twin wrote it on 50
    rows."""
    (tmp_path / "table").mkdir()
    table = tmp_path / "table" / "medicines.csv"
    lines = ["col_007,drug_col"] + [
        f"{100000 + row // 10:08d},{'Steady' if row < 50 else ('No' if row % 2 else 'Yes')}" for row in range(ROWS)
    ]
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    out = tmp_path / "out"
    out.mkdir()
    with _on_a_computer_of_its_own(tmp_path):
        assert cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace"]) == 0
        assert sorted(_places(tmp_path).private.glob(f"*{inside.SUFFIX}")), "no inside record was written"
        assert cli.main(["generate", f"{out / 'medicines-profile.json'}", "--out-dir", f"{out}", "--seed", "0",
                         "--replace"]) == 0
    document = (out / "medicines-profile.json").read_text(encoding="utf-8")
    assert "Steady" not in document and '"steady"' not in document
    block = [each for each in json.loads(document)["columns"] if each["name"] == "drug_col"][0]
    assert sorted(f"{level['label']}" for level in block["levels"]) == ["no", "yes"], block
    assert block["suppressed_levels"] == 1
    with open(out / "medicines-twin.csv", encoding="utf-8", newline="") as handle:
        twin = [row["drug_col"] for row in csv.DictReader(handle)]
    assert len(twin) == ROWS
    assert "Steady" not in twin


# -- 4. the floored settle reads the rows again --------------------------------------------------------------------------


def _settle_case() -> "tuple[list[int], list[int], list[list[float]]]":
    """Three classes: 50 rows of the first that only the second may take, 50 that only the third may take (the other's
    fitted chance far under the floor), 40 rows of each of the others; the first is 20 over its target, the other two 10
    under each."""
    codes = [0] * 100 + [1] * 40 + [2] * 40
    second = [0.0] * 50 + [-30.0] * 50 + [0.0] * 80
    third = [-30.0] * 50 + [0.0] * 50 + [0.0] * 80
    return codes, [80, 50, 50], [[0.0] * 180, second, third]


def test_the_floored_settle_reaches_targets_its_rows_allow() -> None:
    """Every row of the first class may go to one of the short classes, so every target is met, each row moved only
    into a class it has at least the floor's chance at. Salts 1 to 40, each a different order of release.

    MUTANT: the rows of a class still over its target not read again: a class is left short under most salts."""
    for salt in range(1, 41):
        codes, targets, etas = _settle_case()
        moved = inside_relations._settled(codes, list(range(180)), targets, etas, [0.0, 0.0, 0.0], salt, 0.05)
        assert [codes.count(kind) for kind in range(3)] == targets, salt
        assert moved == 20
        assert all(codes[row] in (0, 1) for row in range(50)) and all(codes[row] in (0, 2) for row in range(50, 100))


def test_the_settle_with_no_floor_is_as_it_was() -> None:
    """At nought (every other caller's), one reading moves exactly the surplus, as before byte for byte: the same
    codes as the first pass alone gives."""
    for salt in (1, 7, 23):
        codes, targets, etas = _settle_case()
        moved = inside_relations._settled(codes, list(range(180)), targets, etas, [0.0, 0.0, 0.0], salt, 0.0)
        assert moved == 20 and [codes.count(kind) for kind in range(3)] == targets


# -- 5. the chance test grows with the rows ----------------------------------------------------------------------------


def _second_identifier(rows: int, largest: int) -> "tuple[list[str], list[str]]":
    """Codex's construction: persons of 2 to `largest` rows once each, then persons of two rows to `rows`; a second
    identifier one value a person, but for one person of two rows who holds two (so the chance is reckoned)."""
    person: "list[str]" = []
    for size in range(2, largest + 1):
        person += [f"P{size}"] * size
    who = 0
    while len(person) < rows:
        person += [f"Q{who}"] * 2
        who += 1
    second = [f"S{key}" for key in person]
    second[len(second) - 1] = "S-other"
    return person[:rows], second[:rows]


def _powers(rows: int, largest: int, monkeypatch: pytest.MonkeyPatch) -> int:
    calls = [0]
    real = inside_relations._power

    def counted(base: float, exponent: int) -> float:
        calls[0] += 1
        return real(base, exponent)

    monkeypatch.setattr(inside_relations, "_power", counted)
    person, second = _second_identifier(rows, largest)
    inside_relations._mixed_by_chance(second, inside_relations.persons_of(person))
    monkeypatch.setattr(inside_relations, "_power", real)
    return calls[0]


def test_the_chance_test_grows_with_the_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    """Four times the rows, at most about four times the powers (Codex's construction: 750,800 and 6,006,600 before).

    MUTANT: every value raised to every size again: the second count is about eight times the first."""
    first = _powers(20000, 101, monkeypatch)
    second = _powers(80000, 201, monkeypatch)
    assert first <= 2 * 101 * 101 and second <= 4.5 * first, (first, second)


def test_the_chance_is_the_same_quantity() -> None:
    """The other direction: on a mixed column the chance is the sum over every value, as before (to the last places)."""
    draw = random.Random(1106)
    person = [f"P{who}" for who in range(400) for _row in range(1 + who % 5)]
    cells = [draw.choice(("a", "a", "a", "b", "c", "d")) for _row in person]
    persons = inside_relations.persons_of(person)
    tally: "dict[str, int]" = {}
    total = 0
    for row in range(len(cells)):
        if persons.rows_of[persons.person[row]] >= 2:
            tally[cells[row]] = tally.get(cells[row], 0) + 1
            total += 1
    sizes: "dict[int, int]" = {}
    for held in persons.rows_of:
        if held >= 2:
            sizes[held] = sizes.get(held, 0) + 1
    before = sum(sizes.values()) - math.fsum(
        [sizes[size] * math.fsum([inside_relations._power(tally[cell] / total, size) for cell in sorted(tally)])
         for size in sorted(sizes)])
    assert math.isclose(inside_relations._mixed_by_chance(cells, persons), before, rel_tol=1e-12)


def test_nothing_is_reckoned_where_no_person_is_mixed(monkeypatch: pytest.MonkeyPatch) -> None:
    """A column one value a person throughout is held once a person with no chance reckoned.

    MUTANT: the chance reckoned whatever (`mixed` not asked first): the stand-in below raises."""
    person, second = _second_identifier(2000, 21)
    second[len(second) - 1] = second[len(second) - 2]

    def refused(*_args: object) -> float:
        raise AssertionError("the chance was reckoned")

    monkeypatch.setattr(inside_relations, "_mixed_by_chance", refused)
    spec = inside_relations.ColumnSpec("second", 1, inside_relations.LABEL, 0, (), "")
    assert inside_relations.level_of(spec, second, inside_relations.persons_of(person)) == inside_relations.PATIENT
