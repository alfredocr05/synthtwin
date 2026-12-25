"""A column a person released is not made up whole for want of a made-up name (version 0.1.1, plan P4-D652).

A column of labels in a table of several rows a patient keeps the names many patients share and writes the rare ones as
made-up names. Version 0.1.0 took those from the widest shared name's own form, counting its figures down, and where
the table's own runs of figures left none of them free it gave the whole column up: on the public drug safety reports
the 591 shared names of the active ingredient, on 82 in 100 rows, were all made up although the person had answered
`no` at the page of names, places and dates.

Now one more kind of name is tried last: for words, letters alone; for numbers, an opening no real run of figures has,
at the width the real codes have. A column that had a start keeps it, byte for byte.
"""

from __future__ import annotations

import collections
import pathlib
import random
import typing

import pytest

import fixtures
from synthtwin import contract, generation, parsing, profile, reading, taxonomy

ROWS = 20_000
PEOPLE = 4_000
FLOOR = 11
SETTINGS = taxonomy.Settings()


def _starts(published: "list[str]", classes: "tuple[int, int]", openings: "dict[int, str] | None",
            least: int = 0) -> "dict[str, str] | None":
    folded = [parsing.folded(each) for each in published]
    return taxonomy.pool_stand_in_starts(folded, published, classes, SETTINGS, frozenset(), False, openings, least)


def test_words_take_letters_alone_where_no_figure_is_free() -> None:
    """Mutant: `_starts_tried_last` answering nothing -- 0.1.0's None, and the column goes."""
    published = ["AMOXICILLIN", "INSULIN GLARGINE 1000 UNITS", "SODIUM CHLORIDE 0.9 %"]
    found = _starts(published, (0, 5_000), {4: ""})
    assert found is not None
    walked = parsing.stand_ins_from(found["word_from"], 5_000, frozenset(parsing.folded(each) for each in published))
    assert len(set(walked)) == 5_000
    for name in walked:
        # No figure, so nobody's number; three letters no word opens with, so nobody's name.
        assert not any(character.isdigit() for character in name) and name[:3] == "ZZZ", name
        assert parsing.classify_number(name) == parsing.NOT_A_NUMBER


def test_numbers_take_an_opening_no_real_code_has() -> None:
    """At the width the real codes have; where no such width is named, the widest number's figures without the mark that
    groups them.

    Mutants: that number tried first -- `8888888` where the openings name `9` first; not tried -- a column whose shared numbers are
    all grouped goes."""
    for published, openings, start in ((["36620", "99213", "1,234"], {4: "999", 5: "7"}, "9998"),
                                       (["218,457"], {7: "9|8|7"}, "9888888"), (["218,457"], {}, "8888888")):
        found = _starts(published, (5, 0), openings)
        assert found is not None and found["number_from"] == start, published


def test_a_column_that_had_a_start_keeps_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """2,000 random columns: wherever the first kinds of start give one, it is the one taken.

    Mutant: the new kind tried before them -- most columns get another start and another twin."""
    draw = random.Random(20261224)
    given = 0
    late = 0
    for _case in range(2_000):
        published = []
        for _each in range(draw.randint(1, 6)):
            kind = draw.choice(("word", "code", "number", "mixed", "grouped"))
            figures = "".join(draw.choice("0123456789") for _at in range(draw.randint(1, 6)))
            published += [{"word": draw.choice(("ORAL", "Tablet", "nasal spray")), "code": f"J{figures}", "number": figures,
                           "mixed": f"TABLET {figures} MG", "grouped": f"{draw.randint(1, 99)},{draw.randint(100, 999)}"}[kind]]
        openings = {width: "|".join(sorted(draw.sample("123456789", draw.randint(0, 9)), reverse=True))
                    for width in range(4, draw.randint(4, 6) + 1)}
        asked = (published, (draw.choice((0, 30, 700)), draw.choice((0, 30, 700))), draw.choice((None, openings)), draw.choice((0, 4)))
        with monkeypatch.context() as patch:
            patch.setattr(taxonomy, "_starts_tried_last", lambda *_given: [])
            before = _starts(*asked)
        after = _starts(*asked)
        if before is not None:
            assert after == before, asked
            given += 1
        elif after is not None:
            late += 1
    assert given > 500 and late > 200, (given, late)


def _orders(folder: pathlib.Path) -> "tuple[pathlib.Path, list[tuple[str, str]]]":
    """Orders of an invented pharmacy: 60 products many patients take, 700 that one patient takes, 100 of them on 12 rows.

    Every rare product names a lot of four figures, so no opening of four figures is free, and the widest shared
    name holds four figures of its own."""
    draw = random.Random(11)
    shared = [f"PRODUCT {chr(65 + at // 26)}{chr(65 + at % 26)}" for at in range(59)] + ["MIXTURE OF SALTS 1000 ML BAG"]
    rows: "list[tuple[str, str]]" = []
    for _row in range(ROWS - 2_400):
        rows += [(f"{400000 + 7 * draw.randrange(PEOPLE)}", draw.choice(shared))]
    for rare in range(700):
        for _time in range(12 if rare < 100 else 2):
            rows += [(f"{400000 + 7 * ((rare * 5) % PEOPLE)}", f"ITEM {1000 + (rare * 13) % 9000} GEL")]
    draw.shuffle(rows)
    path = folder / "orders.csv"
    path.write_text("patient,product\n" + "\n".join(f"{who},{what}" for who, what in rows) + "\n",
                    encoding="utf-8", newline="\n")
    return path, rows


def test_a_released_column_keeps_its_shared_names(tmp_path: pathlib.Path) -> None:
    """Described with its patient column and `no` answered; drawn from the description alone.

    Mutant: `_starts_tried_last` answering nothing -- the column is held and every name of the twin is made up."""
    path, rows = _orders(tmp_path)
    document = profile.build_document(
        reading.read_table(f"{path}"), SETTINGS, ["patient"], subjects=["patient"], safe_harbor_no=["product"],
    )
    block = typing.cast("dict[str, typing.Any]", document["columns"][1])  # type: ignore[index]
    assert "pool_in_people" in block and block["pool_in_people"]["word_from"][:3] == "ZZZ"
    written = fixtures.write_profile(tmp_path, "orders-profile.json", document)
    twin = generation.generate(contract.load_profile(f"{written}"), 0)
    cells = [cell for cell in twin.columns[twin.names.index("product")] if cell]
    people: "dict[str, set[str]]" = collections.defaultdict(set)
    for who, what in rows:
        people[what].add(who)
    shared = {what for what in people if len(people[what]) >= FLOOR}
    rare = {what for what in people if what not in shared}
    assert not [cell for cell in cells if cell in rare]
    kept = sum(1 for cell in cells if cell in shared) / len(cells)
    real = sum(1 for _who, what in rows if what in shared) / len(rows)
    assert abs(kept - real) < 0.01, (kept, real)
