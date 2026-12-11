"""The owner's age groups as written (his rulings of 2026-12-11): a column the table writes as groups of ages, only one of which holds the ages of 90 or more, keeps every group as the table writes it.

His words: "If the dataset already gives us ranges, that is fine and already
deidentified, we just need to keep what is done by the original file. If this
dataset had real ages, in the twin I would like to see 90+." And: "exact ages
keep being written as the number 90 meaning '90 or older'."

The public diabetes table writes its oldest patients `[90-100)` beside
`[80-90)`, and release 40f wrote that group `90+` in the description, its
summary and the twin, so code selecting `[90-100)` found nobody in the twin.
Now every group of such a column is kept as written (`taxonomy.age_groups_kept`):
`[90-100)`, `[95-100)`, `>= 95`, `90-99 years`, `Age 90-99`. Each case below
pins one part of the rule:
- kept: one group holding the ages of 90 or more, in any spelling, in the
  description, the summary (whose sentence says so), the questions file
  (whose sentence says so) and the twin;
- still written as one group `90+`, as before, until the owner says otherwise:
  two or more groups holding ages of 90 or more (`[90-95)` and `[95-100)`;
  `90-94` and `95+`; `85-94` and `95-99`; `65+` beside `[90-100)`), and a
  column holding real ages (an exact age such as `93` beside the groups, ages
  written as numbers, `90-999`, which the group reader reads as no group);
- exact ages past 89 are still written 90, and the twin's report now says
  what 90 means there;
- a kept group fewer rows than the floor hold is written as the one group
  `90+`, as before, so a kept group's label is always published.

THE MUTANTS, each run once when the cases were written, each turning the cases
it names red:
- the exception switched off (`age_groups_kept` False whatever the cells):
  every kept case, the labels case and the few-rows case;
- the exception widened to keep two groups too (its second group no longer
  ends it): every two-groups case;
- the labels read without the kept form (`age_groups_kept_in_labels` reading
  `90+` as kept): the two-groups end-to-end cases (their summary) and the
  labels case;
- the floor step dropped (`top_category_pooled` keeping a kept group of any
  size): the few-rows case;
- the words check reading the kept group (`keep_groups` ignored): its case.
Every table is invented and seeded here; none is committed.
"""

from __future__ import annotations

import collections
import csv
import json
import pathlib
import random

import pytest

from synthtwin import cli, rendering, results, taxonomy

_LOWER = ["[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)", "[50-60)", "[60-70)", "[70-80)", "[80-90)"]
# The diabetes table's shares of its age groups, oldest last (counts of 101,766 stays, rounded).
_WEIGHTS = [2, 7, 16, 37, 95, 170, 221, 256, 169]
_KEPT_SENTENCE = "only one group holds the ages of 90 or more, so every group is kept as your table writes it"
_POOLED_SENTENCE = "every band past 89, and a band holding 90, is read as one band written from 90"
_CAPPED_LINE = 'no age over 89 is written as it is: 90 means "90 or older".'


def _age_groups_table(folder: pathlib.Path, tops: "list[str]", rows: int, people: int) -> "tuple[pathlib.Path, collections.Counter[str]]":
    """A table of patients' stays: `patient_nbr`, `age` written as groups (the lower ones, then ``tops``) and a score; its path and its age counts."""
    draw = random.Random(20261211)
    labels = _LOWER + tops
    weights = _WEIGHTS + [27] * len(tops)
    lines = ["patient_nbr,age,score"]
    counted: "collections.Counter[str]" = collections.Counter()
    for row in range(rows):
        age = draw.choices(labels, weights)[0]
        counted[age] += 1
        lines += [f"P{100000 + row % people},{age},{draw.randrange(0, 50)}"]
    folder.mkdir(parents=True, exist_ok=True)
    table = folder / "stays.csv"
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return table, counted


def _twin(table: pathlib.Path) -> pathlib.Path:
    """`synthtwin twin` on the table with nobody at the keyboard (every question left open: the age read as ages); its folder, after a run that passed its own check."""
    out = table.parent / "out"
    out.mkdir()
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}", "--out-dir", f"{out}"], screen=screen)
    assert result.verdict == results.NO_MISS, "".join(text for _stream, text in screen)[-3000:]
    return out


def _ages_of(out: pathlib.Path) -> "tuple[dict[str, object], str, collections.Counter[str]]":
    """The description's block of `age`, the summary's text and the twin's age counts."""
    document = json.loads((out / "stays-profile.json").read_text(encoding="utf-8"))
    block = [one for one in document["columns"] if one["name"] == "age"][0]
    summary = (out / "stays-profile.txt").read_text(encoding="utf-8")
    with open(out / "stays-twin.csv", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    place = rows[0].index("age")
    return block, summary, collections.Counter(row[place] for row in rows[1:])


def _labels(block: "dict[str, object]") -> "dict[str, object]":
    """Each published level of a block with its count."""
    levels = block["levels"]
    assert isinstance(levels, list)
    return {f"{level['label']}": level["count"] for level in levels}


def _age_question(out: pathlib.Path) -> "dict[str, object]":
    """The questions file's question about `age`."""
    questions = json.loads((out / "stays-questions.json").read_text(encoding="utf-8"))
    found = [entry for entry in questions["asked"] if entry.get("column") == "age"]
    assert len(found) == 1, found
    entry = found[0]
    assert isinstance(entry, dict)
    return entry


def _report_block(out: pathlib.Path, name: str) -> str:
    """The twin report's block about one column in its section COLUMN BY COLUMN, from its heading to the blank line after it."""
    text = (out / "stays-twin-report.txt").read_text(encoding="utf-8")
    start = text.index(f"\n'{name}' -- ", text.index("COLUMN BY COLUMN"))
    return text[start: text.index("\n\n", start + 1)]


def test_the_owner_s_case_keeps_every_group_in_every_file(tmp_path: pathlib.Path) -> None:
    """The owner's case at the table floor (20,000 stays of 4,000 patients): `[90-100)`, the only group holding the
    ages of 90 or more, is published, summarised and written in the twin as the table writes it, on as many rows; no
    `90+` is made; the summary and the questions file say the groups are kept, and neither says they are pooled; the
    question about ages over 89 is still asked; the twin report names no cap for the column; the twin passes its own
    check. RED on the mutant switching the exception off (every file says `90+`)."""
    table, counted = _age_groups_table(tmp_path / "one", ["[90-100)"], 20_000, 4_000)
    out = _twin(table)
    block, summary, twin = _ages_of(out)
    labels = _labels(block)
    assert labels.get("[90-100)") == counted["[90-100)"] and "90+" not in labels, labels
    assert block["top_coded"] == 90 and block.get("top_coded_bands") is True, block
    assert taxonomy.age_groups_kept_in_block(block)
    assert f"[90-100) ({counted['[90-100)']})" in summary and "90+ (" not in summary
    assert _KEPT_SENTENCE in summary and _POOLED_SENTENCE not in summary
    assert twin["[90-100)"] == counted["[90-100)"] and "90+" not in twin, twin
    entry = _age_question(out)
    assert entry["read_as_now"] == "top-coded"
    assert "every group is kept as your table writes it" in f"{entry['what_synthtwin_saw']}"
    assert "read as one band written from" not in f"{entry['what_synthtwin_saw']}"
    assert "90 or older" not in _report_block(out, "age")


@pytest.mark.parametrize("tops", [["[90-95)", "[95-100)"], ["90-94", "95+"]])
def test_two_groups_past_89_are_still_written_as_one(tmp_path: pathlib.Path, tops: "list[str]") -> None:
    """Two groups holding ages of 90 or more are still merged into the one group the Safe Harbor rule allows, written
    `90+`, in the description and the twin, and the summary says so; neither label of the table is published or
    written. RED on the mutant widening the exception to two groups, and on the mutant reading the labels without the
    kept form (the summary would say `90+` is kept)."""
    table, counted = _age_groups_table(tmp_path / "two", tops, 20_000, 4_000)
    out = _twin(table)
    block, summary, twin = _ages_of(out)
    labels = _labels(block)
    merged = counted[tops[0]] + counted[tops[1]]
    assert labels.get("90+") == merged and not [top for top in tops if top in labels], labels
    assert twin["90+"] == merged and not [top for top in tops if top in twin], twin
    assert _POOLED_SENTENCE in summary and _KEPT_SENTENCE not in summary
    assert not taxonomy.age_groups_kept_in_block(block)


def test_exact_ages_past_89_are_still_written_90_and_the_report_says_what_90_means(tmp_path: pathlib.Path) -> None:
    """Exact ages are untouched: 91, 95 and 101, beside ages 18 to 89, are written 90 in the twin, no twin age is past
    90, and the twin report says, in the age column's block alone, that 90 means "90 or older"."""
    draw = random.Random(20261212)
    lines = ["patient_nbr,age,score"]
    for row in range(2_000):
        age = draw.choice([91, 95, 101]) if row % 10 == 0 else draw.randrange(18, 90)
        lines += [f"P{100000 + row},{age},{draw.randrange(0, 50)}"]
    folder = tmp_path / "exact"
    folder.mkdir()
    table = folder / "stays.csv"
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    out = _twin(table)
    block, _summary, twin = _ages_of(out)
    assert block["top_coded"] == 90 and not taxonomy.age_groups_kept_in_block(block), block
    written = [int(age) for age in twin if age]
    assert max(written) == 90 and not [age for age in written if age > 90], sorted(written)[-5:]
    assert _CAPPED_LINE in _report_block(out, "age")
    assert "90 or older" not in _report_block(out, "score")


@pytest.mark.parametrize(("lower", "top"), [
    (_LOWER, "[90-100)"), (_LOWER, "90-99"), (_LOWER, "90 to 99"), (_LOWER, "[90, 100)"), (_LOWER, "(89, 99]"),
    (_LOWER, "90-125"), (_LOWER, "[95-100)"), (_LOWER, ">= 95"),
    (["0-9 years", "10-89 years"], "90-99 years"), (["Age 0-9", "Age 10-89"], "Age 90-99"),
    (["0-9 años", "10-89 años"], "90-99 años"),
])
def test_one_group_of_90_or_more_is_kept_in_any_spelling(lower: "list[str]", top: str) -> None:
    """The top-code alone: a column of groups only one of which holds the ages of 90 or more keeps every group as
    written -- a group starting at 90 or past it, closed or open, with a word or a unit word -- and its labels read so.
    RED on the mutant switching the exception off."""
    cells = (lower + [top]) * 20
    assert taxonomy.age_groups_kept(cells, frozenset())
    assert taxonomy.top_coded_cells(cells) == cells
    assert taxonomy.age_groups_kept_in_labels(sorted(set(cells)))


@pytest.mark.parametrize(("cells", "written"), [
    (_LOWER + ["[90-95)", "[95-100)"], ["90+"]),
    (_LOWER + ["90-94", "95+"], ["90+"]),
    (["[0-45)", "[45-65)", "[65-85)", "85-94", "95-99"], ["85+"]),
    (["[0-65)", "65+", "[90-100)"], ["90+"]),
    (_LOWER + ["[90-100)", "93"], ["90+"]),
    (_LOWER + ["90-999"], ["90+"]),
    ([f"{age}" for age in range(18, 90)] + ["90-99"], ["90+"]),
    # ...one group by its unit too: `95+ years` and `95+ months` are two (Codex's review of release 40g, item 5).
    (["18-44 years", "45-89 years", "95+ years", "95+ months"], ["90+ years"]),
])
def test_two_groups_or_real_ages_are_written_as_before(cells: "list[str]", written: "list[str]") -> None:
    """Two or more groups holding ages of 90 or more (one starting below 90 among them, closed or open), and a column
    of real ages (an exact age beside the groups, ages written as numbers, a top the group reader reads as no group)
    are written as before: the groups of 90 or more as one group. RED on the mutant widening the exception to two
    groups (the first four), and on the mutant reading a group without its unit (the last)."""
    many = cells * 20
    assert not taxonomy.age_groups_kept(many, frozenset())
    changed = sorted({coded for coded, cell in zip(taxonomy.top_coded_cells(many), many) if coded != cell})
    assert changed == written, changed


def test_the_labels_tell_a_kept_group_from_the_one_group_the_top_code_writes() -> None:
    """What reads a description alone (the summary, the questions file, the screens): a closed group, or one open from
    past 90, is a kept group; the one group the top-code writes (`90+`, `>= 90 yrs`, `75+`) is not; nor is a column
    showing a number. RED on the mutant reading the labels without the kept form."""
    assert taxonomy.age_groups_kept_in_labels(_LOWER + ["[90-100)"])
    assert taxonomy.age_groups_kept_in_labels(_LOWER + [">= 95"])
    assert not taxonomy.age_groups_kept_in_labels(_LOWER + ["90+"])
    assert not taxonomy.age_groups_kept_in_labels(["18-44 yrs", "45-89 yrs", ">= 90 yrs"])
    assert not taxonomy.age_groups_kept_in_labels(["[0-75)", "75+"])
    assert not taxonomy.age_groups_kept_in_labels(_LOWER + ["[90-100)", "45"])
    assert not taxonomy.age_groups_kept_in_labels(_LOWER)


def test_a_kept_group_fewer_rows_than_the_floor_hold_is_written_as_before() -> None:
    """A kept group held by fewer rows than the floor is written as the one group `90+`, as before (so the
    description never names it); held by the floor's rows, it stands; floor 0 pools nothing. RED on the mutant
    dropping the floor step."""
    few = _LOWER * 20 + ["[95-100)"] * 10
    assert taxonomy.top_category_pooled(few, False, frozenset(), 11)[-10:] == ["90+"] * 10
    enough = _LOWER * 20 + ["[95-100)"] * 11
    assert taxonomy.top_category_pooled(enough, False, frozenset(), 11) == enough
    assert taxonomy.top_category_pooled(few, False, frozenset(), 0) == few


def test_the_words_check_reads_the_one_group_as_the_top_code_writes_it() -> None:
    """The check of an age left in a level's words after the top-code reads the one group as before (`90+ years`), so
    a kept `90-99 years` is no age left and no column is held for it. RED on the mutant reading the kept group
    there."""
    cells = ["0-9 years", "10-89 years", "90-99 years"] * 20
    assert not taxonomy._ages_left_after_the_top_code(cells, frozenset(), 11)


def test_the_report_line_says_what_the_cap_means_in_each_unit() -> None:
    """The twin report's line for a column of ages written with the cap, in years and in the other units."""
    assert rendering._capped_age_line(90) == "  In this column " + _CAPPED_LINE
    assert rendering._capped_age_line(1080) == (
        '  In this column no age of 90 years or more is written as it is: 1080, counted in months, means "90 years or '
        'older".'
    )


def test_the_block_helper_reads_what_the_screens_hold() -> None:
    """The helper for a reader holding a description's block and not the table (the screens): a top-coded block
    recording its band reading whose labels show a kept group is kept; one showing the one group `90+`, one without
    its band reading, one not top-coded, and anything that is no block are not."""
    def block(labels: "list[str]", **keys: object) -> "dict[str, object]":
        return {"levels": [{"label": label, "count": 100} for label in labels], **keys}

    assert taxonomy.age_groups_kept_in_block(block(_LOWER + ["[90-100)"], top_coded=90, top_coded_bands=True))
    assert not taxonomy.age_groups_kept_in_block(block(_LOWER + ["90+"], top_coded=90, top_coded_bands=True))
    assert not taxonomy.age_groups_kept_in_block(block(_LOWER + ["[90-100)"], top_coded=90))
    assert not taxonomy.age_groups_kept_in_block(block(_LOWER + ["[90-100)"]))
    assert not taxonomy.age_groups_kept_in_block("age")


def test_kept_groups_beside_words_or_under_a_name_in_months_are_said_kept(tmp_path: pathlib.Path) -> None:
    """Codex's review of release 40g, item 6: a column of groups beside words (`pending`, `unavailable` on two rows in
    five) kept its groups in the description and the twin, while its summary and its question said every value above
    89 is written 90; and a column named `age_in_months` whose groups are written in years kept `90-99 years` while its
    question said every value from 1,080 months is written 1,080. Both are read from the description's own groups now.

    MUTANT: the summary and the question reading the groups only where two in three labels are groups, the months
    first: red.
    """
    draw = random.Random(20261213)
    labels = ["0-17", "18-89", "[90-100)", "pending", "unavailable"]
    years = ["0-17 years", "18-89 years", "90-99 years"]
    lines = ["patient_nbr,age,age_in_months,score"]
    for row in range(20_000):
        lines += [f"P{100000 + row % 4_000},{labels[row % 5]},{years[draw.randrange(3)]},{draw.randrange(0, 50)}"]
    folder = tmp_path / "words"
    folder.mkdir()
    table = folder / "stays.csv"
    table.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    out = _twin(table)
    block, summary, twin = _ages_of(out)
    assert taxonomy.age_groups_kept_in_block(block), block
    assert twin["[90-100)"] == 4_000 and "90+" not in twin, twin
    assert summary.count(_KEPT_SENTENCE) == 2, summary
    assert "every value above 89 is read as" not in summary and "every value from 1080 is read as" not in summary
    assert "every group is kept as your table writes it" in f"{_age_question(out)['what_synthtwin_saw']}"
    questions = json.loads((out / "stays-questions.json").read_text(encoding="utf-8"))
    months = [entry for entry in questions["asked"] if entry.get("column") == "age_in_months"]
    assert len(months) == 1 and "every group is kept as your table writes it" in f"{months[0]['what_synthtwin_saw']}"
    assert "1080" not in f"{months[0]['what_synthtwin_saw']}", months[0]
    with open(out / "stays-twin.csv", encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    written = collections.Counter(row[rows[0].index("age_in_months")] for row in rows[1:])
    assert written["90-99 years"] > 6_000 and "90-89 years" not in written, written


@pytest.mark.parametrize("groups", [
    ["Age 0-9", "Age 10-89", "Age 90-99"], ["0-9 years", "10-89 years", "90-99 years"], ["[0-10)", "[10-90)", "[90-100)"],
])
def test_the_twin_writes_a_kept_group_as_written_where_its_ages_have_words(groups: "list[str]") -> None:
    """The twin's bound at the top code (`taxonomy.at_most_the_top_code`, method G7.14) leaves a kept group as written
    where the description records age words beside its numbers (`top_coded_words`): it read `Age 90-99` and
    `90-99 years` as ages and wrote `Age 90-89` and `90-89 years` on every row of the group, labels the table never writes,
    and the twin missed its own description (landing 40g, on the review's item 6). RED on the mutant dropping the
    exception there (the first two)."""
    cells = groups * 20
    for mark in (90, 1080):
        assert taxonomy.at_most_the_top_code(cells, frozenset(), mark, False, None, True, True, False) == cells
