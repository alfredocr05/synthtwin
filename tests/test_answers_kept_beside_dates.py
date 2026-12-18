"""Gate file of lane VALUES, item 4: a long question-and-answer table holds only what could name a person when some answers are dates.

THE DEFECT (release 40c's catalogue, kind `key_value_answers`, 20,000 rows on
the shipped route). A long questionnaire (record, question, answer) whose
answer column holds a few answers written as day counts or epoch seconds is
asked whether those values are dates, and the truthful `yes` held every
block of labels with them (K8, LANE KV RULINGS 3 (2): a town or a surname
under a coded question key passes every screen of a level). The yes/no
questions written 1 and 0 were made up as record numbers -- "22" and "16",
"yes" on 0 % of their rows where the table has 67 % -- and the severity and
disposition answers (none, mild, moderate, severe, home, facility, declined)
as made-up words. Every prevalence of an answer, and every model on one, was
lost on the twin.

THE FIX (`profile._answers_alone`, `_listed_by_the_answer`): a block of labels
whose every published level, every way it is written, is a plain number of at
most three figures or one of a closed list of generic answers (`ANSWER_WORDS`)
names no town, surname or date, so the `yes` keeps it described, as it keeps
a block of numbers. One other level keeps the whole block held, as before. The
date answers stay held, and so do free-text answers (their words are made up;
their lengths and how often each repeats are what can be carried).

WHAT IT HOLDS, each case red on its mutant (the lane's report lists each run):

* a level is an answer only as a number of one to three figures or a listed
  word (folded, its spaces closed up); a year, a ZIP-shaped number, a town or
  a surname is not (mutant: any number read as an answer);
* a block of answers is not held by the `yes`; a block holding one town among
  its answers, a block of free text and a key named as an identifier element
  are (mutants: one answer level enough; the key's name not read first);
* through the commands at 20,000 rows (the table floor) answered as the zoo answers (`yes` to the
  dated values): the yes/no questions keep their 1 and 0 and their share, the
  word answers are the table's own words, and no date answer and no free-text
  answer of the table reaches the twin.
"""

from __future__ import annotations

import collections
import csv
import pathlib

import dates_in_disguise as forms
from synthtwin import profile, taxonomy


def _block(role: str, *levels: str) -> "dict[str, object]":
    return {"role": role, "levels": [{"label": level, "count": 20, "variants": {level: 20}} for level in levels]}


def test_a_level_is_an_answer_only_as_a_short_number_or_a_listed_word() -> None:
    """Numbers of one to three figures and listed words are answers; a year, a ZIP-shaped number, a town, a surname
    and a free answer are not (mutant: any number read as an answer)."""
    for level in ("1", "0", "-2", "3.5", "10", "999", "Yes", " strongly  AGREE ", "N/A", "none", "home"):
        assert profile._an_answer_level(level), level
    for level in ("1000", "1956", "02139", "Boston", "Smith", "Elm Street", "1/0", "", "3.", ".5", "1e3", "yes please"):
        assert not profile._an_answer_level(level), level


def test_a_block_of_answers_is_not_held_by_the_dates_yes() -> None:
    """A yes/no block written 1/0, a score of 1 to 5 and a block of severity words are kept described; a block with
    one town among its answers, a block of free text, a single-figure block under a key named as a person's name, and
    a number block as before (mutants: one answer level enough; the key's name not read first)."""
    assert not profile._listed_by_the_answer(_block(taxonomy.ROLE_BINARY, "1", "0"), "Q1001")
    assert not profile._listed_by_the_answer(_block(taxonomy.ROLE_CATEGORICAL, "1", "2", "3", "4", "5"), "Q1002")
    assert not profile._listed_by_the_answer(
        _block(taxonomy.ROLE_CATEGORICAL, "none", "mild", "moderate", "severe", "home"), "Q3001")
    assert profile._listed_by_the_answer(_block(taxonomy.ROLE_CATEGORICAL, "none", "mild", "Boston"), "Q3002")
    assert profile._listed_by_the_answer({"role": taxonomy.ROLE_TEXT, "levels": []}, "Q2001")
    assert profile._listed_by_the_answer(_block(taxonomy.ROLE_BINARY, "1", "0"), "family_name")
    assert not profile._listed_by_the_answer({"role": taxonomy.ROLE_COUNT}, "Q4001")
    spelled = _block(taxonomy.ROLE_BINARY, "1", "0")
    spelled["levels"][0]["variants"] = {"1": 10, "Smith": 10}  # type: ignore[index]
    assert profile._listed_by_the_answer(spelled, "Q1003")


def test_through_the_commands_the_answers_are_kept_and_no_date_or_free_text_reaches_the_twin(
    tmp_path: pathlib.Path,
) -> None:
    """20,000 rows (the table floor) answered as the zoo answers (`yes` to the dated values): yes/no answers 1 and 0 at their share, word
    answers the table's own, no date answer and no free-text answer of the table in the twin (mutant: the answers'
    blocks listed again)."""
    table = forms.table_named("answers_long")
    result = forms.run_form(table, tmp_path, 20000, answered=True)
    assert all(code == 0 for code in result["steps"].values()), result["steps"]  # type: ignore[attr-defined]
    assert "generate" in result["steps"], result["steps"]  # type: ignore[operator]

    def read(path: pathlib.Path) -> "list[dict[str, str]]":
        with open(path, encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))

    real = read(tmp_path / "answers_long.csv")
    twin = read(tmp_path / "answers_long-twin.csv")

    def by(rows: "list[dict[str, str]]", prefix: str) -> "collections.Counter[str]":
        return collections.Counter(row["answer_value"] for row in rows if row["question_code"].startswith(prefix))

    real_yes, twin_yes = by(real, "Q1"), by(twin, "Q1")
    assert set(twin_yes) <= {"0", "1"}, twin_yes
    share = twin_yes["1"] / max(1, twin_yes["1"] + twin_yes["0"])
    assert abs(share - real_yes["1"] / max(1, real_yes["1"] + real_yes["0"])) < 0.02
    assert set(by(twin, "Q3")) <= set(by(real, "Q3")), by(twin, "Q3")
    dated = {row["answer_value"] for row in real if row["question_code"][:2] in ("Q5", "Q6")}
    texts = {row["answer_value"] for row in real if row["question_code"].startswith("Q2")}
    for row in twin:
        if row["question_code"][:2] in ("Q5", "Q6"):
            assert row["answer_value"] not in dated
        if row["question_code"].startswith("Q2"):
            assert row["answer_value"] not in texts
