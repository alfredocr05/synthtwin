"""Gate file of lane POLISH-1, item 4: three counts and one word the reports said wrongly.

* THE QUALITY REPORT SAID "it closed over -5 obligation(s)" on a twin of the
  visits table drawn from the inside record. The count was the census's
  withheld obligations less the between-columns lines "not judged", which
  assumed the census holds the chain's lines; a drawn twin's census is
  counted again from the description's obligations alone
  (`cli._outcome_of_a_drawn_twin`), so the five lines not judged were taken
  from a census of none. Now it is counted from the obligations and the
  chain's own census (`quality._withheld_by_the_rule`): the same number
  wherever the census holds the chain's lines, never fewer than none, and the
  sentence beside lines not judged says none reads WITHHELD by the rule
  (it said "no line of this report reads WITHHELD" above "5 more ... read
  WITHHELD").
* THE CHECKS' REPORT SAID "26084 of 20000 twin cells' matches ... match":
  each twin cell is read against each half of the real table, so the
  matches can number up to twice the cells. The line now says what was read,
  how many matched in each half and that one matching in both counts twice.
* A REFUSAL SAID "is a Arrow (Feather) file": the article follows the name.
"""

from __future__ import annotations

import itertools
import types

import pytest

from synthtwin import errors, nativereading, quality, twin_checks, validation


def _outcome(checks_withheld: int, chain_withheld: int, not_judged: int, census_holds_the_chain: bool,
             other_checks: int = 3) -> "types.SimpleNamespace":
    """An outcome with the counts the report reads: its checks' verdicts, its census and its chain's census."""
    checks = [types.SimpleNamespace(verdict=validation.WITHHELD) for _one in range(checks_withheld)]
    checks += [types.SimpleNamespace(verdict=validation.HELD) for _one in range(other_checks)]
    withheld = checks_withheld + (chain_withheld if census_holds_the_chain else 0)
    census = types.SimpleNamespace(withheld=withheld)
    chain = types.SimpleNamespace(withheld=chain_withheld, not_judged=not_judged)
    return types.SimpleNamespace(checks=checks, census=census, chain=chain)


@pytest.mark.parametrize("checks_withheld, chain_withheld, not_judged", [
    (w, c, n) for w, c, n in itertools.product(range(4), range(7), range(7)) if n <= c
])
def test_the_rule_s_count_is_never_below_none_and_unchanged_where_the_census_holds_the_chain(
    checks_withheld: int, chain_withheld: int, not_judged: int,
) -> None:
    holding = _outcome(checks_withheld, chain_withheld, not_judged, True)
    assert quality._withheld_by_the_rule(holding) == holding.census.withheld - not_judged
    drawn = _outcome(checks_withheld, chain_withheld, not_judged, False)
    assert quality._withheld_by_the_rule(drawn) == checks_withheld + chain_withheld - not_judged >= 0
    without = types.SimpleNamespace(checks=drawn.checks, census=drawn.census, chain=None)
    assert quality._withheld_by_the_rule(without) == checks_withheld


def test_the_visits_case_says_the_rule_closed_over_nothing_beside_five_lines_not_judged() -> None:
    """The measured case: no obligation withheld, five chain lines not judged, a census without them."""
    drawn = _outcome(0, 5, 5, False)
    count = quality._withheld_by_the_rule(drawn)
    assert count == 0
    lines = quality._withheld_census_lines(count, 5)
    said = " ".join(lines)
    assert "-5" not in said and "closed over nothing" in said
    assert "reads WITHHELD by it" in said and "no line of this report reads WITHHELD," not in said
    assert "5 more between-columns family line(s) read WITHHELD for another" in said
    # ...and where nothing is not judged, the words are those every report without the chain's lines keeps.
    assert quality._withheld_census_lines(0, 0)[0] == "On this file the rule closed over nothing: no line of this"
    assert quality._withheld_census_lines(0, 0)[1].startswith("report reads WITHHELD, so every obligation")


@pytest.mark.parametrize("first, second, total", [(13000, 12984, 20000), (1, 0, 20000), (0, 0, 2551),
                                                  (20000, 20000, 20000), (7, 9, 12)])
def test_the_checks_say_each_half_s_matches_and_never_a_count_above_what_it_counts(
    first: int, second: int, total: int,
) -> None:
    tally = twin_checks._Tally(twin_in_first=first, twin_in_second=second, twin_total=total, first_in_second=3,
                               first_total=total, second_in_first=4, second_total=total)
    for noun, matched in (("rows", "an equal row"), ("cells", "a date 1 to 10 people hold")):
        _passed, lines = twin_checks._rate_check(noun, matched, tally, False)
        said = lines[0]
        assert said.startswith(f"The twin's {total} {noun}, each read against each half of the real table: ")
        assert f"{first + second} match(es) with {matched}, {first} in the first half and {second} in the second" in said
        assert "one matching in both halves counts twice" in said
        assert f" of {total} twin" not in said
    for chance in ((0, 0), (3, 700)):
        _passed, lines = twin_checks._patient_rate_check("a patient holding the same dates", tally, chance)
        assert lines[0].startswith(f"The twin's {total} patients, each read against each half of the real table: "
                                   f"{first + second} match(es) with a patient holding the same dates, {first} in the "
                                   f"first half and {second} in the second (")


@pytest.mark.parametrize("name", sorted(set(nativereading.SYSTEM_WORDS.values())))
def test_a_file_kind_s_name_takes_its_own_article(name: str) -> None:
    article = "an" if name[:1] in "AEIOU" else "a"
    assert f" is {article} {name} file, which" in errors.native_without_a_reader("/data/t.x", name)
    assert f" begins like {article} {name} file but" in errors.native_unreadable("/data/t.x", name)
    assert " a A" not in errors.native_without_a_reader("/data/t.x", name)
    assert " a O" not in errors.native_without_a_reader("/data/t.x", name)


def test_the_arrow_file_s_refusal_as_it_was_seen() -> None:
    said = errors.native_without_a_reader("/data/t.feather", "Arrow (Feather)")
    assert "is an Arrow (Feather) file" in said and "is a Arrow" not in said
    assert "is an ORC file" in errors.native_without_a_reader("/data/t.orc", "ORC")
    assert "is a Parquet file" in errors.native_without_a_reader("/data/t.x", "Parquet")
