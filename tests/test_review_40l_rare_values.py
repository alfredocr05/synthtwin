"""The outside review of landing 40l, items 10, 11 and 13: lane FIXG1's stand-ins kept apart, kept off every published
level, and made in time that grows with the rows (plan P4-D602's rules (3) and (4)).

* ITEM 10: the spellings of one level differ in their case (`AB0`, `Ab0`, `aB0`, `ab0`), and `inside_text.worn_as`
  gave a made-up spelling of another length the case all of a spelling's letters share, or none: the four were
  written `AB01`, `AB01`, `AB01` and `ab01`, two spellings where the description counts four. Now every spelling of
  a level keeps a made-up spelling of its own (`inside_text.worn_apart`), in the named pool's stand-ins
  (`generation._names_stood_in`) and in the last guard (`inside_text.rare_values_replaced`).
* ITEM 11: where a rare value's walk, count and endings were all taken, the last stand-in (`held-back-N`, `rare-N`)
  was written unchecked and could be a published level, whose count then rose by the rows it took. Now it never
  folds onto a taken spelling, never is one the filter holds, and keeps a number's class where it can.
* ITEM 13: each level copied the growing set of taken spellings and walked again over every stand-in made before it;
  folds grew with the square of a rare tail of consecutive codes (800 codes: 374,737). Now one set and one memory of
  the runs of taken spellings serve every walk (`parsing.stand_ins_from`'s ``skips``), and every stand-in is the one
  the walk gave before.

Every table is invented at run time; counts only.
"""

from __future__ import annotations

import collections
import pathlib
import random

import pytest

import rare_values_shapes as S
from synthtwin import cli, generation, inside_text, parsing

_CASES = ("AB0", "Ab0", "aB0", "ab0")


def _guard(cells: "list[str]", published: "list[str]", name: str = "group") -> "dict[str, object]":
    """The rare zone of one column whose every cell is its own person's."""
    entry = inside_text.rare_values_entry(cells, published, list(range(len(cells))), 11)
    return inside_text.rare_zone_of({name: entry})


# -- item 10: every spelling of a level keeps a stand-in of its own --------------------------------------------------


def test_a_named_pool_s_spellings_of_one_level_keep_stand_ins_of_their_own() -> None:
    """MUTANT: `inside_text.worn_apart` giving `worn_as` alone -- `AB0`, `Ab0` and `aB0` share `AB01`."""
    stood = generation._names_stood_in(_CASES, ["common"], False)
    assert len(set(stood.values())) == len(_CASES), stood
    assert len({parsing.folded(made) for made in stood.values()}) == 1
    assert parsing.folded(stood["AB0"]) not in {"common"} | {parsing.folded(each) for each in _CASES}
    # ...each in its own case where it can be: the letters of the stand-in in the case of the name's own.
    assert stood == {"AB0": "AB01", "Ab0": "Ab01", "aB0": "aB01", "ab0": "ab01"}


def test_the_last_guard_keeps_the_spellings_of_one_level_apart() -> None:
    cells = ["common"] * 200 + list(_CASES)
    written = inside_text.rare_values_replaced(_guard(cells, ["common"]), "group", ["common", *_CASES], ["common"])
    assert written is not None and written[0] == "common"
    assert len(set(written[1:])) == len(_CASES), written
    assert len({parsing.folded(each) for each in written[1:]}) == 1
    assert not {parsing.folded(each) for each in written[1:]} & ({"common"} | {parsing.folded(each) for each in _CASES})


@pytest.mark.parametrize("spellings", [
    ("ab", "aB", "Ab", "AB"),
    ("É", "é"),
    ("x1", "X1", " x1", "x1 "),
])
def test_every_level_s_spellings_stay_apart_whatever_their_letters(spellings: "tuple[str, ...]") -> None:
    """Four case patterns over two letters; a letter outside English, whose case `worn_as` never turns (the stand-in
    then takes a letter after it); spellings apart by their outer spaces too."""
    stood = generation._names_stood_in(spellings, ["common"], False)
    assert len(set(stood.values())) == len(spellings), stood
    assert len({parsing.folded(made) for made in stood.values()}) == 1
    cells = ["common"] * 200 + list(spellings)
    written = inside_text.rare_values_replaced(_guard(cells, ["common"]), "group", list(spellings), ["common"])
    assert written is not None and len(set(written)) == len(spellings), written


def _one_row_table(
    column: "list[str]", code: bool = False
) -> "tuple[list[str], list[list[str]], dict[str, object]]":
    """20,000 rows, one a person, an age and the column `group`, released at its Safe Harbor question (``code``: typed
    `--code group` first)."""
    draw = random.Random(20261215)
    rows = [[str(draw.randint(18, 89)), column[row]] for row in range(len(column))]
    declared = ["--code", "group"] if code else []
    return ["age_in_years", "group"], rows, {"declared": declared, "kinds": {"group": S.CODE if code else S.LABEL},
                                             "person": None}


def _spellings(result: "dict[str, object]", name: str) -> "collections.Counter[str]":
    twin = result["twin"]
    assert isinstance(twin, list)
    place = twin[0].index(name)
    return collections.Counter(f"{row[place]}" for row in twin[1:])


def test_from_the_description_alone_the_case_spellings_are_written_apart(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The review's own case: `common` on 19,996 rows, `AB0`, `Ab0`, `aB0` and `ab0` once each, the column released;
    the twin of the description alone writes five spellings, as the description counts, none of them a held-back
    name (release 40l's merged head wrote three)."""
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", False)
    column = ["common"] * 19_996 + list(_CASES)
    result = S.run(tmp_path / "cases", _one_row_table(column))
    assert set(result["exits"]) <= {0, 3}, result["exits"]  # type: ignore[arg-type]
    written = _spellings(result, "group")
    assert written["common"] == 19_996 and not set(written) & set(_CASES)
    assert len(written) == 5, written


# -- item 11: the last stand-in is never a published level ------------------------------------------------------------


def test_the_last_stand_in_of_a_named_pool_is_never_a_published_level() -> None:
    """`AB0`'s walk has no room, and `AB01` to `AB0999` and `held-back-1` are published: the stand-in folds onto
    none of them. MUTANT: `held-back-N` unchecked (release 40l's merged head) -- `HELD-BACK-1`, a published level."""
    published = [f"AB0{k}" for k in range(1, 1000)] + ["held-back-1"]
    taken = {parsing.folded(each) for each in published} | {"ab0"}
    stood = generation._names_stood_in(("AB0",), published, False)
    assert parsing.folded(stood["AB0"]) not in taken, stood
    # ...and a code of figures keeps its class: `5` whose every neighbour and ending is published.
    codes = [str(k) for k in range(10) if k != 5] + [f"5{k}" for k in range(1, 1000)] + ["held-back-1"]
    made = generation._names_stood_in(("5",), codes, False)["5"]
    assert parsing.classify_number(made) == parsing.NUMBER and made not in codes, made


def test_the_last_guard_s_last_stand_in_is_never_a_published_or_held_value() -> None:
    """The same in the rare zone: `rare-1` published, the rare `AB0` written as no published level."""
    published = ["common"] + [f"AB0{k}" for k in range(1, 1000)] + ["rare-1"]
    cells = ["common"] * 500 + ["AB0"]
    written = inside_text.rare_values_replaced(_guard(cells, published, "code"), "code", ["common", "AB0"], published)
    assert written is not None
    assert parsing.folded(written[1]) not in {parsing.folded(each) for each in published} | {"ab0"}, written


def test_from_the_description_alone_no_held_back_code_joins_a_published_level(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The review's own case: `AB01` to `AB0999` and `held-back-1` eleven rows each, a rare `AB0` once, `common`
    on the rest, declared codes and released: the description names the pool `AB0`, and the twin of the description
    alone writes `held-back-1` on its own eleven rows, no more, and every level apart (release 40l's merged head wrote
    it on twelve, `AB0`'s row with them: 1,001 levels where the description counts 1,002)."""
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", False)
    column: "list[str]" = []
    for k in range(1, 1000):
        column += [f"AB0{k}"] * 11
    column += ["held-back-1"] * 11 + ["AB0"]
    column += ["common"] * (20_000 - len(column))
    result = S.run(tmp_path / "fallback", _one_row_table(column, code=True))
    assert set(result["exits"]) <= {0, 3}, result["exits"]  # type: ignore[arg-type]
    profile = result["profile"]
    assert isinstance(profile, dict)
    block = [each for each in profile["columns"] if each["name"] == "group"][0]
    assert block["held_back_names"] == ["AB0"], block.get("held_back_names")
    written = _spellings(result, "group")
    counts = collections.Counter(parsing.folded(each) for each in written.elements())
    assert counts["held-back-1"] == 11 and counts["ab0"] == 0, (counts["held-back-1"], counts["ab0"])
    assert len(counts) == 1_002, len(counts)


# -- item 13: folds grow with the rows ---------------------------------------------------------------------------------


def _folds(count: int, monkeypatch: pytest.MonkeyPatch) -> "tuple[int, dict[str, str], list[str]]":
    names = tuple(f"{100000 + k}" for k in range(count))
    cells = ["999999"] * 19_000 + list(names)
    zone = _guard(cells, ["999999"], "code")
    calls = [0]
    real = parsing.folded

    def counted(text: str) -> str:
        calls[0] += 1
        return real(text)

    monkeypatch.setattr(parsing, "folded", counted)
    stood = generation._names_stood_in(names, ["999999"], False)
    written = inside_text.rare_values_replaced(zone, "code", ["999999"] * 10 + list(names), ["999999"])
    monkeypatch.setattr(parsing, "folded", real)
    assert written is not None
    return calls[0], stood, written


def test_the_stand_ins_of_a_long_rare_tail_cost_folds_that_grow_with_it(monkeypatch: pytest.MonkeyPatch) -> None:
    """Consecutive rare six-figure codes, 200 then 800: the folds of both writers grow four times, not sixteen
    (release 40l's merged head: 67,284 and 749,484, measured by the landing), and every stand-in is the one the walk
    gave before (`100000` counts up past the codes taken; the others count down onto the free ones).
    MUTANT: the walks started again each time (`skips` handed to no walk) -- the folds grow with the square."""
    small, stood, written = _folds(200, monkeypatch)
    large, _stood, _written = _folds(800, monkeypatch)
    assert large < 6 * small, (small, large)
    assert len(set(stood.values())) == 200 and not set(stood.values()) & {f"{100000 + k}" for k in range(200)}
    assert len(set(written[10:])) == 200 and written[:10] == ["999999"] * 10


def test_a_walk_with_its_jumps_gives_the_walk_without_them() -> None:
    """`parsing.stand_ins_from` with a memory of the runs of taken spellings, over one growing set, gives exactly
    the spellings of the walk without it, start after start (codes, words, clocks)."""
    for starts in ([f"{100000 + k}" for k in range(60)], [f"AB{k:02d}" for k in range(60)],
                   [f"07:{k:02d}" for k in range(60)]):
        taken: "set[str]" = {parsing.folded(each) for each in starts}
        skips: "dict[tuple[str, str, str], str]" = {}
        for start in starts:
            plain = parsing.stand_ins_from(start, 8, frozenset(taken))
            jumped = parsing.stand_ins_from(start, 8, taken, skips)
            assert jumped == plain, (start, jumped, plain)
            if plain:
                taken |= {parsing.folded(plain[0])}
