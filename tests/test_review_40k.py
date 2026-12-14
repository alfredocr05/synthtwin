"""Landing 40k: the outside review's seven items, each fixed with a case red on the merged head's own code (`6c21f753`).

The one outside review of release 40k (gpt-6-astra, ultra; the merged head of lanes FIX-A1, FIX-C1 and FIXB1 on
release 40j's sealed head) returned REJECT, seven items, every one inside the lanes:

1. A patient key written with a space between its letter and its figures (`P 1000`) passed the word screen's net
   and was read as naming nobody, so the column offered as the patient counted in rows and a label five patients hold
   was published with its 80 rows (`profile._could_name_a_person`).
2. A pool made with no answer published real city names under a neutral column name: a word of letters alone has no
   shape the net can judge (`profile._ordinary_levels`, `_letters_named_unasked`).
3. A day count declared as dates, consecutive within each patient, was read as a count running from each patient's
   own start, and the twin's dates were written again from the real first days (`cli._offsets_read_on`).
4. The words said where a line handed in held no answer named a list's whole answer `1` where a column of the list
   was named `1` and the prompt allotted [2] (`cli._list_whole_key`).
5. A count running from each person's own start was dealt its starts with no regard to the person's rows, so long
   persons took late starts and wrote past the real largest value (`inside_groups.offset_starts`).
6. The mask that keeps two dates apart ranked rows the dealing leaves empty, so the second date was dealt onto rows
   the first one filled (`inside_missing._filled_by_rank`).
7. A blank handed in at a later round's checklist entry stopped the run but listed no question
   (`cli._unanswered_listed`, `_Session.entries_pending`).

Each case is red on the merged head's own code. Every table is invented here, at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import io
import json
import pathlib
import random

import pytest

import test_inside_missing as missing_helpers
import test_levels_few_people_hold as pl
from synthtwin import asking, cli, inside, inside_groups, inside_missing, installation, profile, results, taxonomy

_HELD = taxonomy.ROLE_IDENTIFIER


def _described(columns: "dict[str, list[str]]", subject: str) -> "dict[str, object]":
    """The description under the command's rules, ``subject`` only offered as the patient (its question open)."""
    return profile.build_document(  # type: ignore[no-any-return]
        pl._pool_table(columns), taxonomy.Settings(), [], subjects=[subject], unanswered=[subject], top_code=True
    )


def _labels(block: "dict[str, object]") -> "list[str]":
    levels = block["levels"] if "levels" in block else []
    assert isinstance(levels, list)
    return sorted(f"{entry['label']}" for entry in levels)


# -- item 1: a key written with a space counts its patients --------------------------------------------------------------


def _visits(key_of: "list[str]", common: "list[str]", name: str = "item") -> "dict[str, list[str]]":
    """1,250 patients of 16 rows each, keyed by ``key_of``; five patients hold `zeta` on all their rows, the rest
    one of ``common`` in turn: 20,000 rows."""
    entry: "list[str]" = []
    item: "list[str]" = []
    for who in range(1250):
        for row in range(16):
            entry += [key_of[who]]
            item += ["zeta" if who < 5 else common[(who + row) % len(common)]]
    return {"entry": entry, name: item}


@pytest.mark.parametrize("written", ["P {}", "REC {}", "P/{}", "{}.10"])
def test_a_key_written_with_a_space_or_a_mark_still_counts_its_patients(written: str) -> None:
    """Keys `P 1000`, `REC 1000`, `P/1000` or `01000.10` (padded, a point), the patient question open: the item that
    five patients hold on 80 rows is never named -- counted in the patients, it is pooled.

    RED on the merged head for each of the four (the net let each through as naming nobody, or a point read it as a
    measurement; the item counted in rows and `zeta` published with its 80 rows). MUTANT: `profile._reads_as_words`
    reading every text as words -- red."""
    keys = [written.format(f"{1000 + who:05d}" if "." in written else f"{1000 + who}") for who in range(1250)]
    block = pl._block_of(_described(_visits(keys, ["kind 1", "kind 2", "kind 3", "kind 4", "kind 5"]), "entry"),
                         "item")
    assert "zeta" not in json.dumps(block), block


def test_free_text_in_words_still_counts_nobody() -> None:
    """Lane FIXB1's reading stands for free text in words (`12 MG BID`): it names nobody, the item is counted in rows
    and `zeta` on 80 rows is published with its count. MUTANT: every text read as could name a person -- `zeta`
    held."""
    notes = [f"{who % 40 + 1} MG {('QD', 'BID', 'TID', 'QID')[who % 4]}" for who in range(1250)]
    block = pl._block_of(_described(_visits(notes, ["kind 1", "kind 2", "kind 3", "kind 4", "kind 5"]), "entry"),
                         "item")
    assert block["role"] != _HELD, block
    assert [entry["count"] for entry in block["levels"] if entry["label"] == "zeta"] == [80], block  # type: ignore[union-attr]


# -- item 2: no city named by a pool made with no answer --------------------------------------------------------------


# Invented place names of letters alone, as a town or a county is written; no real place is meant.
_CITIES = ["north fork", "east haven", "lake view", "pine ridge", "stone bridge"]


def _grouped(common: "list[str]", name: str) -> "dict[str, list[str]]":
    keys = [f"G{100000 + who}" for who in range(1250)]
    return _visits(keys, common, name)


def test_a_neutral_column_of_place_names_is_never_named_by_a_pool_made_with_no_answer() -> None:
    """Repeating group keys `G100000` to `G101249`, their patient question open, and a column `item` of five place
    names, `zeta` five patients': no place is published (the column held, as before lane FIXB1), never with its count.

    RED on the merged head (each city published with its 3,984 rows, and written in the twin). MUTANT:
    `profile._letters_named_unasked` true for every name -- the cities published."""
    block = pl._block_of(_described(_grouped(_CITIES, "item"), "entry"), "item")
    said = json.dumps(block)
    assert not [city for city in _CITIES if city in said], block
    assert "zeta" not in said


def test_a_clinical_label_s_words_are_still_pooled_with_no_answer() -> None:
    """The same keys and a column named `route` of five routes written in letters alone, `zeta` five patients': lane
    FIXB1's pool stands -- the routes named with their counts, `zeta` pooled, never named. MUTANT: no name allowed
    (`_letters_named_unasked` false) -- the column held whole."""
    routes = ["oral", "intravenous", "subcutaneous", "topical", "inhaled"]
    block = pl._block_of(_described(_grouped(routes, "route"), "entry"), "route")
    assert block["role"] != _HELD, block
    assert _labels(block) == sorted(routes) and "zeta" not in json.dumps(block)


def test_a_coded_level_is_still_judged_by_the_net_under_any_name() -> None:
    """Levels holding a figure (`kind 1`) under the neutral name `item`: the pool stands, as lane FIXB1 made it."""
    block = pl._block_of(_described(_grouped(["kind 1", "kind 2", "kind 3", "kind 4", "kind 5"], "item"), "entry"),
                         "item")
    assert block["role"] != _HELD and "zeta" not in json.dumps(block), block


# -- item 3: no date written again from a census of real first days ---------------------------------------------------


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def test_a_day_count_declared_as_dates_is_never_written_from_its_real_first_days(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """1,000 declared patients of 20 consecutive day numbers each, declared days from 1970, half from 20000 and half
    from 20100: through `synthtwin twin` with the inside record written, the record keeps no count running from each
    patient's own start on that column, and the twin's days are not every patient's run of 20 from a real first day.

    RED on the merged head (the record kept the 40 real first days' census and every twin cell was written from it).
    MUTANT: `cli._offsets_read_on` true for every column, and the twin's filter of the zone taken out -- red."""
    rows: "list[str]" = []
    for who in range(1000):
        start = 20000 if who < 500 else 20100
        for day in range(20):
            rows += [f"P{10000 + who},{start + day},{(who * 7 + day) % 13}"]
    table = tmp_path / "days.csv"
    table.write_text("patient_key,day_number,score\n" + "\n".join(rows) + "\n", encoding="utf-8", newline="\n")
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "1", "--person", "patient_key",
                     "--date-count", "day_number", "days-since-1970"], small_tables_refused=True)
    assert code in (0, 3), code
    twin = list(csv.DictReader(io.StringIO((out / "days-twin.csv").read_text(encoding="utf-8"))))
    runs: "dict[str, list[str]]" = {}
    for row in twin:
        runs.setdefault(row["patient_key"], []).append(row["day_number"])
    rebuilt = 0
    firsts: "set[str]" = set()
    for cells in runs.values():
        if not cells or not cells[0].isdigit():
            continue
        firsts.add(cells[0])
        first = int(cells[0])
        if first in (20000, 20100) and cells == [f"{first + day}" for day in range(len(cells))]:
            rebuilt += len(cells)
    # ...not every patient's run written again from a real first day (the merged head: all 20,000 cells, from the 40
    # real days). Release 40j's own twin of this table writes each patient's days in a run near the real ones (about
    # half from a real first day, the rest two days off): carried with its owner, plan P4-D601.
    assert rebuilt < len(twin) and firsts - {"20000", "20100"}, (rebuilt, sorted(firsts)[:8])


def test_the_groups_zone_reads_an_offset_only_where_the_caller_allows_it() -> None:
    """The finder reads a count running from each person's own start only on a column `see` was told it may read one
    on: the same consecutive day numbers give no rule unless allowed. MUTANT: the offsets read on every column."""
    owners = [who for who in range(200) for _day in range(20)]
    days = [f"{(20000 if who < 100 else 20100) + day}" for who in range(200) for day in range(20)]
    for allowed, expected in ((False, 0), (True, 1)):
        found = inside_groups.finder("patient", owners)
        inside_groups.see(found, "patient", [f"P{one}" for one in owners], list(range(len(owners))), True)
        inside_groups.see(found, "day_number", days, list(range(len(owners))), False, frozenset(), allowed)
        zone = inside_groups.finished(found)
        rules = [] if zone is None else [rule for rule in inside_groups.typing_list(zone["sequences"])
                                         if rule["column"] == "day_number" and "starts" in rule]
        assert len(rules) == expected, (allowed, rules)
    assert not cli._offsets_read_on({"role": "datetime"})
    assert not cli._offsets_read_on({"role": "count", "top_coded": 90})
    assert cli._offsets_read_on({"role": "count"})


# -- item 5: starts dealt within the persons' rows --------------------------------------------------------------------


def test_starts_are_dealt_so_no_person_runs_past_the_largest_value() -> None:
    """500 persons of 30 rows from 1001 and 500 of 10 rows from 1100 (largest real value 1109): through `finishing`,
    the twin's column keeps the real mean 1037.75 and writes nothing past 1109.

    RED on the merged head (mean 1062.4, 4,980 cells past 1109 at seed 1). MUTANT: `offset_starts` handed no
    lengths -- the starts dealt independently of the rows."""
    rule = {"column": "hour", "level": inside_groups.PERSON, "start": -1, "in_order": True,
            "starts": [[1001, 500], [1100, 500]]}
    zone: "dict[str, object]" = {"person": "patient", "sequences": [rule], "pointers": []}
    owners = [who for who in range(1000) for _row in range(30 if who < 500 else 10)]
    drawn = [f"{1001 + (place * 37) % 109}" for place in range(len(owners))]
    for seed in (1, 2, 3):
        last = inside_groups.finishing(zone, {"patient": [f"P{one}" for one in owners], "hour": drawn}, seed)
        written = [int(cell) for cell in last["hour"]]
        assert max(written) <= 1109, (seed, max(written))
        assert abs(sum(written) / len(written) - 1037.75) < 1e-9, (seed, sum(written) / len(written))


# -- item 6: the mask keeps the rows the dealing leaves empty aside ---------------------------------------------------


def test_two_dates_kept_apart_stay_apart_beside_all_empty_records() -> None:
    """21,000 records: 10,000 holding only the first end date, 10,000 only the second, 1,000 holding nothing (the
    description's twin's all-empty records, which take no part in the dealing): the twin deals the two dates onto no
    row together.

    RED on the merged head (the mask ranked the empty records too: 261 records held both at seed 1). MUTANT:
    `inside_missing.draw` handed no ``kept`` rows -- red."""
    rows = 21000
    group = [1 if row % 3 == 0 else 0 for row in range(rows)]
    first = [0 if row < 10000 else 1 for row in range(rows)]
    second = [0 if 10000 <= row < 20000 else 1 for row in range(rows)]
    draw = random.Random(7)
    order = list(range(rows))
    draw.shuffle(order)
    first = [first[at] for at in order]
    second = [second[at] for at in order]
    group = [group[at] for at in order]
    zone = inside_missing.fit_zone([missing_helpers._kept("end_a", 1, first), missing_helpers._kept("end_b", 2, second)],
                                   missing_helpers._frames(group), set(), rows, rows)
    assert inside_missing.entry_of(zone, "end_b")["apart_from"] == ["end_a"]
    kept = [one == 1 and two == 1 for one, two in zip(first, second)]
    cells_a = ["" if flag else "2024-01-02" for flag in first]
    cells_b = ["" if flag else "2024-01-03" for flag in second]
    filled = {"end_a": inside_missing.filled_count(cells_a, kept)}
    for seed in (1, 2):
        latent = inside_missing.draw(zone, missing_helpers._frames(group), rows, seed, None, kept, filled)
        ends_a = inside_missing.dealt(cells_a, latent["end_a"], kept)
        ends_b = inside_missing.dealt(cells_b, latent["end_b"], kept)
        assert sum(1 for one, two in zip(ends_a, ends_b) if one and two) == 0, seed
        assert sum(1 for one in ends_a if one) == 10000 and sum(1 for two in ends_b if two) == 10000


# -- item 4: the refusal's words name the keys the prompts allot ------------------------------------------------------


def _offer(answer: str, means: str) -> results.Offer:
    return results.Offer(answer, means, "what the summary publishes")


def test_the_refusal_names_the_key_each_list_s_prompt_allots() -> None:
    """A column named `1` on the list of ages, of Safe Harbor columns, of dates and of rare values: where a line
    handed in held no answer, the words say the key the list's own prompt allots ([2]), never `1`, which answers that
    column `no` and releases its ages; with no column so named, [1] as before.

    RED on the merged head (each list said `1`). MUTANT: `cli._list_answered_said` saying `1` again."""
    harbor = (_offer(asking.ANSWER_SAFE_HARBOR_NO, "none of these"), _offer(asking.ANSWER_SAFE_HARBOR_YES, "yes"))
    reasons = {
        cli._KIND_AGES: (asking.BECAUSE_SAFE_HARBOR_AGES, asking.SAFE_HARBOR_TOP_CODED),
        cli._KIND_HARBOR: (asking.BECAUSE_SAFE_HARBOR_ZIPS, asking.ANSWER_IDENTIFIER),
        cli._KIND_DATED: (asking.BECAUSE_SAFE_HARBOR_DATED_VALUES, ""),
        cli._KIND_MORE: (asking.BECAUSE_SAFE_HARBOR_FEW_VALUES, ""),
    }
    for kind, (reason, now) in reasons.items():
        for names, key in ((("1", "age_b"), "2"), (("age_a", "age_b"), "1")):
            records = [
                results.Asked(results.SECTION_ASKED, place + 1, name, "continuous", reason, "a shape.", now, harbor,
                              False, name)
                for place, name in enumerate(names)
            ]
            assert {cli._round_kind(record) for record in records} == {kind}
            screen: "list[tuple[str, str]]" = []
            session = cli._Session(screen, [""])
            session.questions = list(records)
            cli._OPEN.sessions += [session]
            try:
                cli._put_one_prompt(kind, records, 1, 1)
                allotted = session.options_now
                said = " ".join(cli._unanswered_listed(False))
            finally:
                del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
            assert f"[{key}]" in allotted, (kind, names, allotted[:600])
            opening = said[said.index(": ", said.index("at the list")) + 2:]
            assert opening.startswith(f"{key} "), (kind, names, said[:400])


def test_the_refusal_names_the_id_list_s_keys_as_its_prompt_allots_them() -> None:
    """The list of ID numbers with a column named `1`: the words where a line handed in held no answer give the
    list's [2] and [3], as its prompt allots them. RED on the merged head (it said 1 and 2)."""
    listed = [
        asking.Question(name=name, role="identifier", reason=asking.BECAUSE_EACH_ON_ONE_ROW,
                        shape="every value written in figures", taken=asking.ANSWER_IDENTIFIER,
                        choices=[asking.Choice(asking.ANSWER_MEASUREMENT, "measurements", "p"),
                                 asking.Choice(asking.ANSWER_CODE, "codes", "p"),
                                 asking.Choice(asking.ANSWER_IDENTIFIER, "ID numbers", "p")])
        for name in ("1", "claim_no")
    ]
    screen: "list[tuple[str, str]]" = []
    session = cli._Session(screen, [""])
    session.first_questions = list(listed)
    session.first_listed = ["1", "claim_no"]
    cli._OPEN.sessions += [session]
    try:
        cli._put_the_record_numbers(listed)
        allotted = session.options_now
        said = " ".join(cli._unanswered_listed(False))
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    assert "[2] each column as synthtwin reads it" in allotted and "[3] hide every one" in allotted, allotted[:800]
    assert "): 2 takes each column as its line reads it; 3 hides every one as an ID number" in said, said[:600]


# -- item 7: a later round's refusal lists its own entries ------------------------------------------------------------


def test_a_blank_handed_in_at_a_later_round_lists_the_entry_it_stopped_at() -> None:
    """A later round putting a checklist entry and the subject question, its first line blank: the run is marked
    refused and the words list both, each with its answers. RED on the merged head (`_open_records` left out the
    checklist and the subject entries: the list was empty)."""
    checklist = results.Asked(
        results.SECTION_CHECKLIST, 1, "lab_value", "continuous", asking.BECAUSE_LISTED, "a shape.",
        asking.ANSWER_MEASUREMENT, (_offer(asking.ANSWER_MEASUREMENT, "measurements"), _offer(asking.ANSWER_CODE, "codes")),
        False, "lab_value",
    )
    subject = results.Asked(
        asking.BETWEEN_COLUMNS, 1, "", "", asking.ROWS_PER_PERSON, "nobody said", "",
        (_offer(asking.ANSWER_ONE_ROW_EACH, "one row each"),
         _offer(asking.ANSWER_NO_PERSON_COLUMN, "several rows, no column says whose")),
        False, asking.ROWS_PER_PERSON,
    )
    screen: "list[tuple[str, str]]" = []
    session = cli._Session(screen, [""])
    session.questions = [checklist, subject]
    session.subject_columns = ("lab_value",)
    cli._OPEN.sessions += [session]
    try:
        given, ended = cli._put_the_entries([checklist, subject])
        said = " ".join(cli._unanswered_listed(True))
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    assert ended and session.blank_refused and not given
    assert "'lab_value'" in said and "measurements" in said, said
    assert "one row each" in said, said
