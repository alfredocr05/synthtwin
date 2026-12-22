"""Lane HIPAAFIX-2: a key of two runs or more that the twin writes in its real layout from the inside record holds no
real ZIP code and no real record number inside it.

THE LEAK (HIPAA; measured on release 40h's shipped route, K-S3-64's driver with its data folder outside every
temporary root, the same on release 40g). The inside record's text zone writes a column the description holds as
record numbers in its real layout (lane CAT-C): each place of a key drawn from the characters the real keys write
there, the key kept off every real key AS A WHOLE by a filter of the real keys (`inside_text.may_be_real`). A key of
two runs was off the real as a whole while a run inside it was a real one:

* `zipplus4_30` (ZIP codes, three in ten written ZIP+4): the twin's ZIP+4 cells drew their five figures from the real
  places (`5`, `2`, four figures, any, any: 400 ZIP codes, 40 of them real), so 564 of its 6,039 ZIP+4 cells opened
  with a real ZIP code, in each of its three runs (unanswered, `keep`, `code`); the twin's plain ZIP codes, kept off
  the real as whole keys, held none.
* `zipplus4_all` (every cell ZIP+4): 1,947 twin cells opened with a real ZIP code (all 40 codes), which K-S3-64's
  driver read as chance, its chance control being the real table itself (fixed beside this file).
* `reglistR` and `reglistmixR` (one to three record numbers a cell): 3 and 2 twin cells held a real record number as
  a member.
* lane SH2's device identifiers (GS1 UDIs, `udi_lot`, `udi_spaced`, `udi_bare_spaced`, `dev_mixed`, `dev_ndc`,
  `dev_70`): 58 twin fragments, each a real device's lot (`LOT` and three figures) held by one real device.

The description's own twin (the inside record refused) holds none of them, and at 600 rows, under the table floor,
no record is written: the suite's runs never met it.

THE FIX (`inside_text`): a column one of whose templates holds a run another key may be read in (`_runs_exposed`:
two runs or more, one of `OPENING_RUN` figures or wider, or one of `OPENING_RUN` letters and figures holding a
figure) keeps beside its filter a filter of every such run its real cells hold (`run_readings`, the filter's `runs`);
no key the twin writes holds one (`may_be_real`, and `_fresh` for a key kept off its layout). A record written before
the fix keeps no such filter: such a column keeps the description's own cells.

WHAT THIS FILE HOLDS: each leak's case on the library path (red on its mutant: the runs not read), the other
direction (the layout, the forms and the members a cell are kept; a column of one run a key keeps no such filter, so
its twin is written as before), a record without the runs (an earlier release's) writing nothing from such a column,
and the shapes on the shipped route at 20,000 rows counted by K-S3-64's own counters.
"""

from __future__ import annotations

import collections
import contextlib
import io
import pathlib
import random
import re
import typing

import pytest

import fixtures
import unanswered_identifier_shapes as shapes
from synthtwin import cli, inside, inside_text, installation, parsing

ROWS = 20000
FLOOR = 11
ZIP_SHAPE = "zipplus4_30"
LIST_SHAPE = "reglistR"


def _zip_cells() -> "tuple[list[str], set[str]]":
    """K-S3-64's `zipplus4_30` cells, as its table writes them (`unanswered_identifier_shapes`), and its real ZIPs."""
    draw = random.Random(shapes.SEED + shapes._kind_length(ZIP_SHAPE))
    cells, real = shapes._zip_cells(ZIP_SHAPE, ROWS, draw)
    return cells, set(real)


def _list_cells() -> "tuple[list[str], set[str]]":
    """A register list in a crowded room: 40 record numbers `R` and five figures from 10000 to 10999 (each place's real
    characters leave 1,000 keys, 40 of them real), one to three a cell, `;` between them; and its real record numbers."""
    draw = random.Random(4352)
    keys = sorted({f"R{draw.randint(10000, 10999)}" for _ in range(60)})[:40]
    cells = [";".join(draw.sample(keys, draw.randint(1, 3))) for _row in range(ROWS)]
    return cells, set(keys)


def _device_cells() -> "tuple[list[str], set[str]]":
    """GS1 device identifiers in lane SH2's layout, `(01)`, fourteen figures, `(17)`, an expiry, `(10)LOT` and three
    figures: 400 devices whose lots fill a crowded room (900 lots), over every row; and their real lots."""
    draw = random.Random(4354)
    devices = [f"(01){draw.randrange(10**13, 10**14)}(17){draw.randrange(250101, 271231)}(10)LOT{draw.randrange(100, 999)}"
               for _device in range(400)]
    cells = [draw.choice(devices) for _row in range(ROWS)]
    return cells, {device[device.index("LOT"):] for device in devices}


def _stand_in(cells: "list[str]") -> "list[str]":
    """A stand-in for the description's twin: each different value written as a made-up one in the same form, every
    run of figures opening with a `9` no real run opens with (as the description keeps its record numbers off the
    real), the rows sharing one as the real's do."""
    names: "dict[str, str]" = {}
    out: "list[str]" = []
    for cell in cells:
        if cell not in names:
            count = len(names)

            def made_up(found: "re.Match[str]", count: int = count) -> str:
                width = len(found.group(0))
                return "9" + f"{(count * 7 + found.start()) % 10 ** (width - 1):0{width - 1}d}"

            names[cell] = re.sub(r"[0-9]+", made_up, cell)
        out += [names[cell]]
    return out


def _zone_entry(cells: "list[str]") -> "dict[str, object]":
    entry = inside_text.entry_of(cells, inside_text.MODE_IDENTIFIER, [], list(range(len(cells))), FLOOR)
    assert entry is not None and "filter" in entry
    return entry


def _written(entry: "dict[str, object]", cells: "list[str]", seed: int = 5) -> "list[str]":
    twin = inside_text.write_column(inside_text.zone_of({"c": entry}), "c", _stand_in(cells), seed)
    assert twin is not None
    return twin


def _real_zips_held(twin: "list[str]", zips: "set[str]") -> int:
    """Twin cells holding a real ZIP code as a run of five figures (K-S3-64 counts a ZIP+4 cell opening with one)."""
    return sum(1 for cell in twin if any(run in zips for run in re.findall(r"(?<![0-9])[0-9]{5}(?![0-9])", cell)))


def _members(cell: str) -> "list[str]":
    return [member for member in cell.split(";") if member]


def _real_members_held(twin: "list[str]", keys: "set[str]") -> int:
    """Twin cells one of whose members is a real record number, as written or by its merged key (K-S3-64's reading)."""
    merged = {parsing.merged_key(key) for key in keys}
    return sum(1 for cell in twin if any(member in keys or parsing.merged_key(member) in merged
                                         for member in _members(cell)))


@pytest.fixture(scope="module")
def zips() -> "dict[str, typing.Any]":
    cells, real = _zip_cells()
    entry = _zone_entry(cells)
    return {"cells": cells, "real": real, "entry": entry, "twin": _written(entry, cells)}


@pytest.fixture(scope="module")
def lists() -> "dict[str, typing.Any]":
    cells, real = _list_cells()
    entry = _zone_entry(cells)
    return {"cells": cells, "real": real, "entry": entry, "twin": _written(entry, cells)}


@pytest.fixture(scope="module")
def devices() -> "dict[str, typing.Any]":
    cells, real = _device_cells()
    entry = _zone_entry(cells)
    return {"cells": cells, "real": real, "entry": entry, "twin": _written(entry, cells)}


def _real_lots_held(twin: "list[str]", lots: "set[str]") -> int:
    """Twin cells whose lot is a real device's (K-S3-64 counts the run `LOT` and three figures as a fragment)."""
    return sum(1 for cell in twin if set(re.findall(r"LOT[0-9]{3}", cell)) & lots)


def test_a_zip_plus_4_cell_opens_with_no_real_zip(zips: "dict[str, typing.Any]") -> None:
    assert _real_zips_held(zips["twin"], zips["real"]) == 0
    assert not set(zips["twin"]) & set(zips["cells"])


def test_a_list_holds_no_real_record_number_as_a_member(lists: "dict[str, typing.Any]") -> None:
    assert _real_members_held(lists["twin"], lists["real"]) == 0
    assert not set(lists["twin"]) & set(lists["cells"])


def test_a_device_identifier_holds_no_real_lot(devices: "dict[str, typing.Any]") -> None:
    assert _real_lots_held(devices["twin"], devices["real"]) == 0
    assert not set(devices["twin"]) & set(devices["cells"])
    # ...and it keeps its layout: the same issuer's form on every row, as many different devices.
    assert all(re.fullmatch(r"\(01\)[0-9]{14}\(17\)[0-9]{6}\(10\)LOT[0-9]{3}", cell) for cell in devices["twin"])
    assert len(set(devices["twin"])) == len(set(devices["cells"]))


def test_the_column_keeps_its_layout_its_forms_and_its_members(zips: "dict[str, typing.Any]",
                                                               lists: "dict[str, typing.Any]") -> None:
    # THE OTHER DIRECTION: the twin still wears the real layout (each place's real characters: every ZIP code of the
    # column opens `5` and a ZIP+4 code `52` -- the plain codes, owing more different keys than their 400 real
    # spellings leave, are widened past their second figure, as before -- a key `R1`), each form on as many rows as
    # the real column, as many different values, and each cell as many members.
    forms = collections.Counter(re.sub(r"[0-9]", "9", cell) for cell in zips["twin"])
    assert forms == collections.Counter(re.sub(r"[0-9]", "9", cell) for cell in zips["cells"]), forms
    assert all(cell[:1] == "5" for cell in zips["twin"])
    assert all(cell[:2] == "52" for cell in zips["twin"] if "-" in cell)
    assert len(set(zips["twin"])) == len(set(zips["cells"]))
    assert [len(_members(cell)) for cell in lists["twin"]] == [len(_members(cell)) for cell in lists["cells"]]
    assert all(re.fullmatch(r"R1[0-9]{4}", member) for cell in lists["twin"] for member in _members(cell))


def test_only_a_column_of_two_runs_or_more_keeps_its_runs(zips: "dict[str, typing.Any]") -> None:
    # The filter of real runs stands beside the filter where a template holds a run another key may be read in, and
    # holds every real ZIP code; a column of one run a key keeps none, so `may_be_real` reads it as before.
    held = typing.cast("dict[str, object]", zips["entry"]["filter"])
    assert "runs" in held
    assert all(inside_text.may_be_real(held, f"{five}-0001") for five in zips["real"])
    plain = _zone_entry([f"R{100000 + 7 * row}" for row in range(ROWS)])
    assert "runs" not in typing.cast("dict[str, object]", plain["filter"])
    assert inside_text.run_readings("A012345;77;0002345678-9") == ["12345", "a12345", "2345678"]
    assert inside_text.run_readings("(01)00884838000254(17)250101(10)LOT123") == ["884838000254", "250101", "lot123"]
    assert inside_text._runs_exposed(inside_text._run_key(inside_text.run_tokens("52240-1234", "plain"), set())[0])
    assert not inside_text._runs_exposed(inside_text._run_key(inside_text.run_tokens("R123456", "plain"), {"R"})[0])
    assert inside_text._runs_exposed(inside_text._run_key(inside_text.run_tokens("LOT123;LOT456", "plain"), {"LOT"})[0])


def test_a_record_written_before_the_runs_keeps_the_description_s_cells(
        zips: "dict[str, typing.Any]", lists: "dict[str, typing.Any]", devices: "dict[str, typing.Any]") -> None:
    # A record of release 40h or earlier, still on a person's computer, keeps no filter of the real runs: the twin
    # writes nothing from it for such a column (the description's own cells stand, off the real by construction).
    for made in (zips, lists, devices):
        older = dict(made["entry"])
        older["filter"] = {key: value for key, value in typing.cast("dict[str, object]", older["filter"]).items()
                           if key != "runs"}
        assert inside_text.write_column(inside_text.zone_of({"c": older}), "c", _stand_in(made["cells"]), 5) is None


def test_mutant_the_runs_not_read_writes_real_zip_codes_record_numbers_and_lots(
        monkeypatch: pytest.MonkeyPatch, zips: "dict[str, typing.Any]", lists: "dict[str, typing.Any]",
        devices: "dict[str, typing.Any]") -> None:
    # The leak reproduced on the library path: the record's runs not read, the twin writes real ZIP codes as ZIP+4
    # cells' five figures, real record numbers as members and real lots in device identifiers, as release 40h did.
    monkeypatch.setattr(inside_text, "run_readings", lambda text, zip_heads=False: [])
    assert _real_zips_held(_written(zips["entry"], zips["cells"]), zips["real"]) > 0
    assert _real_members_held(_written(lists["entry"], lists["cells"]), lists["real"]) > 0
    assert _real_lots_held(_written(devices["entry"], devices["cells"]), devices["real"]) > 0


def _places(folder: pathlib.Path) -> inside.Places:
    """The run's own private folder, outside every temporary root, as on a person's computer."""
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


@contextlib.contextmanager
def _on_a_computer_of_its_own(folder: pathlib.Path) -> "typing.Iterator[None]":
    """The inside record switched on, its private folder the run's own, nobody at the keyboard, the screen kept."""
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, fixtures.another_installation(folder / "installation"), \
            contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        patch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
        patch.setattr(inside, "default_places", lambda: _places(folder))
        yield


def test_the_shipped_route_writes_no_real_zip_key_or_lot(tmp_path: pathlib.Path) -> None:
    # K-S3-64's own shapes and counters at 20,000 rows, the inside record written and the twin drawn from it: release
    # 40h wrote 564 twin cells opening with a real ZIP code (and 39 real ZIP codes among them), 1,947 where every cell
    # is written ZIP+4 (all 40 codes; the driver's chance control then read them as chance), and 3 cells holding a
    # real record number as a member.
    for kind in (ZIP_SHAPE, "zipplus4_all"):
        zip_folder = tmp_path / kind
        zip_folder.mkdir()
        with _on_a_computer_of_its_own(tmp_path / f"{kind}-computer"):
            found = shapes.run_safe_harbor(zip_folder, kind, ROWS)
        assert list(_places(tmp_path / f"{kind}-computer").private.glob(f"*{inside.SUFFIX}")), "no inside record"
        counted_zips = (found["generate_exit"], found["twin_cells"], found["twin_fragments"],
                        found.get("twin_cells_by_chance", 0))
        assert counted_zips == (0, 0, 0, 0), (kind, counted_zips)
    list_folder = tmp_path / "list"
    list_folder.mkdir()
    with _on_a_computer_of_its_own(tmp_path / "list-computer"):
        seen = shapes.run(list_folder, LIST_SHAPE, ROWS)
    assert list(_places(tmp_path / "list-computer").private.glob(f"*{inside.SUFFIX}")), "no inside record was written"
    counted = (seen["generate_exit"], seen["twin_cells"], seen["twin_fragments"], seen["twin_members_equal"],
               seen["twin_members_merging"])
    assert counted == (0, 0, 0, 0, 0), counted
    # ...and lane SH2's GS1 device identifiers, whose twin wrote 11 real devices' lots on release 40h.
    device_folder = tmp_path / "devices"
    device_folder.mkdir()
    with _on_a_computer_of_its_own(tmp_path / "devices-computer"):
        devices = shapes.run_sh2(device_folder, "udi_lot", ROWS)
    assert list(_places(tmp_path / "devices-computer").private.glob(f"*{inside.SUFFIX}")), "no inside record"
    assert (devices["generate_exit"], devices["twin_cells"], devices["twin_fragments"]) == (0, 0, 0), devices
