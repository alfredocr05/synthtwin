"""The KPI ledger's honesty guard.

A ledger that names a test nobody runs is a board that shows green over
nothing. So every rule `tests/kpi/ledger.json` depends on is checked
here, in the ordinary suite, by `kpi_rules.integrity_problems` -- the same
function `tools/measurements/kpi_run.py` refuses to run without:

(a) every PINNED node exists: the named file is parsed and the function
    found, or the check names the node that is gone;
(b) every KPI measured by a test of its own has exactly one
    `test_k_<id>` in `tests/test_kpi_ledger.py`, and that file has no
    `test_k_` function the ledger does not name;
(c) every driver the ledger names exists under `tools/measurements/` and
    has a row in that folder's README;
(d) ids are unique and well formed, and every closed field holds one of
    its members;
(e) every phase or stage and every category has a headline, and the
    board holds 20 to 30 of them;
(f) every entry with pinned nodes in the fast tier names how many of
    their cases must be collected AND RUN (`nodes_min_collected`), so a
    parametrize list that shrinks is seen.

Whether a pinned node is COLLECTED, and not merely defined, is what the
runner checks when it runs: it exits 2 on a node pytest did not collect,
on fewer cases run than the entry's floor, and on a pinned case that was
SKIPPED -- a skip measures nothing, so a headline measured only by
pinned nodes could otherwise stay green over a regression. The runner's
judging is a pure function (`kpi_run.judge_rows`), and the tests at the
bottom feed it made-up pytest outcomes to prove each of those can fail,
beside the mutation tests of the ledger checks.
"""

from __future__ import annotations

import ast
import copy
import importlib.util
import json
import pathlib
import re
import shutil

import pytest

import kpi_rules

LEDGER = kpi_rules.load_ledger()
ENTRIES = kpi_rules.entries_by_id(LEDGER)


def _runner() -> object:
    """tools/measurements/kpi_run.py loaded as a module (it runs nothing on import)."""
    spec = importlib.util.spec_from_file_location(
        "kpi_run_under_test", kpi_rules.MEASUREMENTS / "kpi_run.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RUNNER = _runner()


def test_the_ledger_passes_its_own_integrity_check() -> None:
    problems = kpi_rules.integrity_problems(LEDGER)
    assert problems == [], "\n".join(problems)


def test_the_ledger_is_the_size_and_shape_it_was_built_to() -> None:
    """The board's counts, stated where a change to them is seen."""
    entries = LEDGER["entries"]
    assert len(entries) >= 143, len(entries)
    headlines = [e["id"] for e in entries if e["headline"]]
    assert kpi_rules.HEADLINES_AT_LEAST <= len(headlines) <= kpi_rules.HEADLINES_AT_MOST
    for entry in entries:
        if entry["status"] == "OPEN":
            assert entry.get("target") is not None, f"{entry['id']}: an OPEN entry names its target"
        assert entry["value_at"]["commit"], entry["id"]


def test_every_document_binding_of_the_oracle_is_pinned_by_the_ledger() -> None:
    """Round-2 ledger item 3: coverage read off the binding registry, not a case count.

    K-P2-01 promises every frozen case and K-2B-39 each document
    binding, and neither pinned `written_form_classes`,
    `withheld_line_marks` or `delimiter_reading`. MEASURED at 05e7d89:
    `dialect.cell_class("NaT")` moved from absent to text left all 103
    pinned cases of those two entries green -- 98 column cases, four
    workbook cases, the case-count checks and the three document pins --
    while the unpinned `written_form_classes` binding failed at once.
    The set the ledger must pin is `DOCUMENT_BINDINGS`, so a transform
    added with no pin is red here rather than silently uncovered.
    """
    import test_generation_reference as reference

    pinned = {node for entry in LEDGER["entries"] for node in entry.get("nodes", [])}
    unpinned = sorted(
        f"{case} -> {node}"
        for case, node in reference.DOCUMENT_BINDINGS.items()
        if node not in pinned
    )
    assert unpinned == [], (
        "these whole-document transforms of the oracle are bound by a test that no "
        "ledger entry pins, so the binding can be withdrawn with every KPI green: "
        + "; ".join(unpinned)
    )


def test_every_entry_s_expected_value_is_judged_true_of_itself() -> None:
    """A bound that its own recorded value breaks is a ledger that lies about today.

    Every entry whose recorded value is a keyed number is judged against
    its own rule; a GREEN entry's recorded value may be RED only where the
    ledger says, in `evidence`, that the value is red on its base commit.
    """
    for entry in LEDGER["entries"]:
        value = entry["value_at"]["value"]
        if not isinstance(value, dict):
            continue
        # Seconds are judged too: every recorded value was taken on the
        # reference machine, so one that breaks its seconds rule -- even
        # under load -- must say RED in its evidence, not pass unseen.
        verdict = kpi_rules.judge(entry, value, seconds_count=True, partial=True)
        if verdict.is_drop:
            assert "RED" in entry.get("evidence", ""), (
                f"{entry['id']}: its recorded value {value!r} fails its own rule "
                f"({verdict.message}) and the ledger does not say it is red"
            )


# -- the fields the ledger states ABOUT its own numbers ------------------
#
# Repair pass of the round-2 ledger, points 2 and 4 of it: three fields were
# written in this pass and read by nothing -- `report_only`,
# `coverage_elsewhere`, and the `measurement_note` sentence that names
# which entries were re-measured off the base commit. A field no code
# reads can go on saying something untrue with every KPI green, and one
# of them already did: K-2B-47 carried six keys its stamped commit's
# driver could not emit, while the note written in the same commit said
# that entry had been re-stamped.


def _report_only_bounds() -> "list[tuple[str, str, object, object]]":
    """(entry id, key, its bound, its recorded value) for every report-only key."""
    out = []
    for entry in LEDGER["entries"]:
        for key in entry.get("report_only", []):
            out.append(
                (
                    entry["id"],
                    key,
                    entry["expected"].get(key, _ABSENT),
                    entry["value_at"]["value"].get(key, _ABSENT),
                )
            )
    return out


_ABSENT = object()


def test_a_report_only_key_is_a_bound_its_own_shape_already_saturates() -> None:
    """Finding 4: `report_only` is a claim about a number, so it is checked like one.

    An entry says a key is REPORT-ONLY when its shape cannot produce a
    larger value, so the bound records a ceiling rather than leaving
    room to fall: `fortran_d_cells_respelled` is 1,200 of 1,200 cells,
    and `read_floor_unchecked` was `int(a != b)` against at most 1 until
    landing 3.1's guard refused the document that made it 1 (plan
    P4-D320) -- at 0 it is a measured bound like any other, and it is
    not declared report-only any more. Such a key is named in `expected`
    AND recorded AT its bound. A key whose bound leaves slack can turn
    red and is a measured bound, not a report-only indicator, and saying
    otherwise in the ledger is what this fails on.
    """
    listed = _report_only_bounds()
    assert listed, "no entry declares a report-only key; this guard has nothing to hold"
    wrong = []
    for entry_id, key, bound, recorded in listed:
        if bound is _ABSENT:
            wrong.append(f"{entry_id}: {key} is declared report-only and its rule does not bound it")
        elif recorded is _ABSENT:
            wrong.append(f"{entry_id}: {key} is declared report-only and no value is recorded for it")
        elif recorded != bound:
            wrong.append(
                f"{entry_id}: {key} is declared report-only but its bound {bound!r} leaves room "
                f"above the recorded {recorded!r}, so it CAN turn red and is a measured bound"
            )
    assert wrong == [], "; ".join(wrong)


def test_a_coverage_elsewhere_field_names_a_live_entry_and_a_key_it_measures() -> None:
    """Finding 4: an entry that hands coverage to another names one that carries it.

    K-2B-47 says the two unmirrored generator passes are counted by
    `K-P4-23 (uncovered)`. If that entry were deleted, renamed, or
    stopped measuring `uncovered`, the sentence would go on standing
    while nothing measured the thing at all.
    """
    named = [
        (entry["id"], what, where)
        for entry in LEDGER["entries"]
        for what, where in entry.get("coverage_elsewhere", {}).items()
    ]
    assert named, "no entry hands coverage elsewhere; this guard has nothing to hold"
    wrong = []
    for entry_id, what, where in named:
        holder = sorted(other for other in ENTRIES if other in where)
        if not holder:
            wrong.append(f"{entry_id}: {where!r} for {what!r} names no entry of this ledger")
            continue
        for other in holder:
            keys = [key for key in ENTRIES[other]["expected"] if key in where]
            if not keys:
                wrong.append(
                    f"{entry_id}: {where!r} names {other}, which measures "
                    f"{sorted(ENTRIES[other]['expected'])} and not the key named there"
                )
    assert wrong == [], "; ".join(wrong)


def _ids_named_in(sentence: str) -> "set[str]":
    """The entry ids this ledger's prose names."""
    return {entry_id for entry_id in ENTRIES if entry_id in sentence}


def test_the_measurement_note_names_exactly_the_entries_measured_off_the_base_commit() -> None:
    """Finding 2: a value_at re-stamped, or not re-stamped, is what the note says it is.

    Every value_at was taken on `base_commit` except the ones a later
    pass re-measured, and the note names those. MEASURED on the tree of
    the round-2 ledger pass: the note named four entries and only three
    carried another commit -- K-2B-47 still stamped caf3079 while its
    value had gained six keys (fortran_d_*, read_floor_facts_differing)
    that caf3079's driver could not emit. Nothing read the note, so
    nothing said so.

    WHAT IT CAUGHT ON THE TREE THAT ADDED IT, recorded here because the
    ledger's own cap left no room for it: the note ended 'every other
    value_at is still caf3079's', and that was already untrue when it
    was written -- K-2B-42 stood at 40cadbc, off the base commit and
    unnamed. The sentence now says which entries stand off the base and
    why, and this guard is what holds it to that. A later pass rewrote
    the note's K-2B-42 sentence and the record of this went with it;
    it lives here now, where nothing counts the bytes.
    """
    base = LEDGER["base_commit"]
    off_base = {
        entry["id"]: entry["value_at"]["commit"]
        for entry in LEDGER["entries"]
        if entry["value_at"]["commit"] != base
    }
    note = LEDGER["measurement_note"]
    assert base in note, "the note does not name the commit every other value was taken on"
    named = _ids_named_in(note)
    assert named == set(off_base), (
        "the measurement note names "
        + (", ".join(sorted(named)) or "no entry")
        + " and the entries whose value_at is not "
        + base
        + " are "
        + (", ".join(sorted(off_base)) or "none")
    )
    # AND THE NOTE'S OWN COUNT OF THEM (the second skeptic of plan
    # P4-D352): it said 38 over 39 entries, then 39 over 40, while the
    # set above held -- nothing read the numeral. Mutation, run: the
    # numeral one short, and one over -- red both ways.
    head, stands, _rest = note.partition(" ENTRIES STAND OFF")
    assert stands, "the note does not say how many entries stand off the base commit"
    said = head.rsplit(" ", 1)[-1]
    assert said == str(len(off_base)), (
        f"the note says {said} entries stand off {base} and {len(off_base)} do"
    )
    for entry_id, commit in sorted(off_base.items()):
        assert commit in note, f"{entry_id} was measured on {commit}, which the note does not name"
        # A re-measured entry says which driver or run took it, so a
        # value carrying keys an older driver could not emit is visible.
        assert ENTRIES[entry_id]["value_at"].get("measured_by"), (
            f"{entry_id}: re-measured off {base} and does not say what measured it"
        )


_NOTE_UNITS = (
    "ZERO ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE "
    "THIRTEEN FOURTEEN FIFTEEN SIXTEEN SEVENTEEN EIGHTEEN NINETEEN"
).split()
_NOTE_TENS = "TWENTY THIRTY FORTY FIFTY SIXTY SEVENTY EIGHTY NINETY".split()


def _note_word(count: int) -> str:
    """A count under a hundred as the measurement note writes it: TWENTY-THREE."""
    if count < 20:
        return _NOTE_UNITS[count]
    tens = _NOTE_TENS[count // 10 - 2]
    return tens if count % 10 == 0 else f"{tens}-{_NOTE_UNITS[count % 10]}"


def test_each_group_the_measurement_note_counts_holds_that_many_entries() -> None:
    """Every count the note gives beside a commit is the number of entries stamped on it.

    The guard above reads the total and the set, and neither reads the
    counts per commit: 'AND ONE STANDS OFF f934876' written TWO,
    'TWENTY-THREE OF THEM ARE THESE' written TWENTY-FOUR and 'AND TWO
    STAND OFF 2bc1418' written THREE each left this file green (the
    skeptic of plan P4-D352 (5)), and the second skeptic had already had
    to move f934876's THREE to ONE by hand. So each 'AND <count> [MORE]
    STAND(S) OFF <commit>' clause is held to the entries whose value_at
    is that commit, the first group's count to the entries on the trees
    its sentence names, and the groups to every commit off the base, each
    once. Mutation, run: each of the three edits above turns this red.
    """
    note = LEDGER["measurement_note"]
    stamped: "dict[str, int]" = {}
    for entry in LEDGER["entries"]:
        commit = entry["value_at"]["commit"]
        if commit != LEDGER["base_commit"]:
            stamped[commit] = stamped.get(commit, 0) + 1
    word = r"[A-Z]+(?:-[A-Z]+)?"
    clause = rf"AND ({word}) (?:MORE )?STANDS? OFF ([0-9a-f]{{7}})\b"
    first = re.search(rf"({word}) OF THEM ARE THESE", note)
    assert first, "the note does not say how many entries its first group holds"
    opening = re.split(clause, note[first.end():], maxsplit=1)[0]
    trees = re.findall(r" on ([0-9a-f]{7})\b", opening)
    assert trees, "the note's first group names no tree"
    held = sum(stamped.get(tree, 0) for tree in trees)
    assert first.group(1) == _note_word(held), (
        f"the note's first group says {first.group(1)} and its trees hold {held}"
    )
    counted = list(trees)
    for said, commit in re.findall(clause, note):
        assert said == _note_word(stamped.get(commit, 0)), (
            f"the note says {said} stand off {commit} and "
            f"{stamped.get(commit, 0)} entries are stamped on it"
        )
        counted += [commit]
    assert sorted(counted) == sorted(stamped), (
        f"the note counts the trees {sorted(counted)} and entries are stamped "
        f"off the base on {sorted(stamped)}"
    )


_ENTRY_ID = r"\bK-[0-9A-Z]{2}-[0-9]{2}[a-z]?\b"


def _note_clauses() -> "list[tuple[str, str]]":
    """The measurement note's clauses, each with the one commit it names.

    Each part of the first group, split at its semicolons, and each 'AND
    <count> [MORE] STAND(S) OFF <commit>' clause after it.
    """
    note = LEDGER["measurement_note"]
    word = r"[A-Z]+(?:-[A-Z]+)?"
    first = re.search(rf"{word} OF THEM ARE THESE", note)
    assert first, "the note does not say how many entries its first group holds"
    parts = re.split(
        rf"AND {word} (?:MORE )?STANDS? OFF ([0-9a-f]{{7}})\b", note[first.end():]
    )
    clauses: "list[tuple[str, str]]" = []
    for piece in parts[0].split(";"):
        trees = re.findall(r" on ([0-9a-f]{7})\b", piece)
        assert len(trees) == 1, f"a part of the note's first group names {trees}: {piece!r}"
        clauses += [(trees[0], piece)]
    for place in range(1, len(parts), 2):
        clauses += [(parts[place], parts[place + 1])]
    return clauses


def test_each_clause_of_the_measurement_note_names_the_entries_stamped_on_its_commit() -> None:
    """Every clause names exactly the entries whose value_at is its commit.

    The two guards above read the set of ids and the count beside each
    commit, and neither reads WHICH ids a clause names: K-S1-05 and
    K-S3-16 swapped between the 1c9e767 and f934876 clauses, and K-P0-05
    and K-2B-19 swapped between their trees in the first group, each left
    this file green (the second skeptic of plan P4-D352 (6)). So each part
    of the first group, split at its semicolons, and each 'AND <count>
    [MORE] STAND(S) OFF <commit>' clause is held to the entries stamped on
    its one commit, and every commit off the base is named once.
    Mutation, run: each swap turns this red.
    """
    stamped: "dict[str, set[str]]" = {}
    for entry in LEDGER["entries"]:
        commit = entry["value_at"]["commit"]
        if commit != LEDGER["base_commit"]:
            stamped[commit] = stamped.get(commit, set()) | {entry["id"]}
    clauses = _note_clauses()
    for commit, text in clauses:
        named = set(re.findall(_ENTRY_ID, text))
        assert named == stamped.get(commit, set()), (
            f"the note names {sorted(named)} on {commit} and the entries stamped "
            f"on it are {sorted(stamped.get(commit, set()))}"
        )
    commits = [commit for commit, _text in clauses]
    assert sorted(commits) == sorted(stamped), (
        f"the note's clauses name the trees {sorted(commits)} and entries are "
        f"stamped off the base on {sorted(stamped)}"
    )


def _numbers_held(value: object) -> "list[float]":
    """Every number a value_at's value holds, however deep; a flag is none."""
    if isinstance(value, bool):
        return []
    if isinstance(value, (int, float)):
        return [float(value)]
    held: "list[float]" = []
    if isinstance(value, dict):
        for part in value.values():
            held += _numbers_held(part)
    if isinstance(value, list):
        for part in value:
            held += _numbers_held(part)
    return held


# A numeral standing alone, or glued to a unit that is a run of letters no
# figure follows: never one inside an id, the month or day of a date, or a
# commit's seven hex figures, even where its letters all follow its figures.
_NUMERAL = (
    r"(?<![\w.\-])(?!(?=[0-9a-f]{7}\b)\d*[a-f])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?"
    r"(?:(?!\w)|(?=[^\W\d_]+(?!\w)))"
)
# What the reader must make of units of every case and length and of such a
# commit (the second skeptic of plan P4-D352 (7)).
_READ_WHOLE = ("23.8s, 23.8sec, 540MB, 161.3\u00b5s and 4,883cells on 27eecbe",
               ["23.8", "23.8", "540", "161.3", "4,883"])


def test_no_clause_of_the_measurement_note_restates_a_value_its_entries_hold() -> None:
    """One fact, one place: a value is read from value_at, never from the note.

    The note restated what its trees measured -- 132 cases, 176 of 481,
    0, 0 and 0 of 40 twins -- and nothing read those numbers against
    value_at: 132 written 131, or 0, 0 and 0 written 0, 1 and 0, left
    this file green (the skeptic of plan P4-D352 (6), round 3). So a
    clause names its entries, their tree and what took them, and holds
    no number of two figures or more, or with a fraction, that a value of
    an entry it names holds; a single figure is let stand, because the
    note numbers stages, landings and items with them. A numeral glued to
    a unit is read whole, whatever the unit's case or length: read up to
    a word character, `23.8s` fell back to `23` (the skeptic of the same
    round's landing), and read up to one or two lowercase letters,
    `23.8sec` still fell back to `23`, `4,883cells` to `4`, `161.3µs` to
    `161` and `540MB` to nothing, none of which a value holds (the
    second skeptic of plan P4-D352 (7)). A commit's seven hex figures are
    no numeral, `27eecbe` included. Two limits stand by design: a value
    written in words, and a value restated in a clause that names no
    entry holding it. Mutations, run: each of those values written back
    into its clause, with or without a space before its unit, turns this
    red, and so does either half of the reader taken back.
    """
    assert re.findall(_NUMERAL, _READ_WHOLE[0]) == _READ_WHOLE[1]
    for commit, text in _note_clauses():
        held: "set[float]" = set()
        for entry_id in set(re.findall(_ENTRY_ID, text)):
            held |= set(_numbers_held(ENTRIES[entry_id]["value_at"].get("value")))
        said = {float(numeral.replace(",", "")) for numeral in re.findall(_NUMERAL, text)}
        restated = sorted(
            number for number in said & held if abs(number) >= 10 or number != int(number)
        )
        assert restated == [], (
            f"the note's clause on {commit} restates {restated}, which its entries' "
            "value_at holds"
        )


# The numbers the measurement note writes in words: one to nineteen, the
# tens, and a ten joined to a unit by a hyphen (TWENTY-THREE). Read here,
# where the guards above WRITE a count as a word from `_NOTE_UNITS` and
# `_NOTE_TENS`; the tens are named apart so neither table shadows the other.
_NOTE_NUMBERS = {
    "ONE": 1, "TWO": 2, "THREE": 3, "FOUR": 4, "FIVE": 5, "SIX": 6, "SEVEN": 7,
    "EIGHT": 8, "NINE": 9, "TEN": 10, "ELEVEN": 11, "TWELVE": 12,
    "THIRTEEN": 13, "FOURTEEN": 14, "FIFTEEN": 15, "SIXTEEN": 16,
    "SEVENTEEN": 17, "EIGHTEEN": 18, "NINETEEN": 19,
}
_NOTE_TEN_WORDS = {
    "TWENTY": 20, "THIRTY": 30, "FORTY": 40, "FIFTY": 50, "SIXTY": 60,
    "SEVENTY": 70, "EIGHTY": 80, "NINETY": 90,
}


def _note_number(said: str) -> int:
    """The count a numeral of the note states, in figures or in words."""
    if said.isdigit():
        return int(said)
    if said in _NOTE_NUMBERS:
        return _NOTE_NUMBERS[said]
    tens, _, unit = said.partition("-")
    return _NOTE_TEN_WORDS[tens] + (_NOTE_NUMBERS[unit] if unit else 0)



def test_the_measurement_note_counts_what_it_names() -> None:
    """The note's numerals are the counts they state.

    The test above holds the entries the note NAMES to the entries off
    the base commit; nothing held the numbers it writes beside them.
    MEASURED on landing 3b.0 (its second skeptic, 2026-09-26): the note
    said "40 ENTRIES STAND OFF THE BASE COMMIT" over 41 such entries, one
    short since 69bb7f1, and every landing since restated it. So the
    total is read and counted, and so is each "AND <n> STAND(S) OFF
    <commit>": as many entries carry that commit as the words say.

    AND THE FIRST BLOCK, AND EVERY GROUP (the third skeptic of landing
    3b.0, 2026-09-26). The guard read neither "TWENTY-THREE OF THEM ARE
    THESE" nor a group worded outside its pattern: the block's word made
    TWENTY-FOUR, and "AND SIX STAND OFF a7bbc21" made "AND SEVEN MORE
    ENTRIES STAND OFF a7bbc21", each passed. So the block is counted too
    -- its entries are those whose commit no group names -- every "STAND
    OFF" of the note must be the total's or a group this reads, and the
    block and the groups must add up to the total.
    """
    base = LEDGER["base_commit"]
    note = LEDGER["measurement_note"]
    off_base = [
        entry["value_at"]["commit"]
        for entry in LEDGER["entries"]
        if entry["value_at"]["commit"] != base
    ]
    total = re.findall(r"(\d+) ENTRIES STAND OFF THE BASE COMMIT", note)
    assert total == [str(len(off_base))], (
        f"the note says {total} entries stand off {base}; {len(off_base)} do"
    )
    # A group of more than twenty is written as the first block's count is,
    # a ten joined to a unit by a hyphen (`AND TWENTY-EIGHT STAND OFF`,
    # batch 4q's seal, 2026-11-08), and `_note_number` reads it; a count
    # written in any other form still fails the count of STAND OFF below.
    groups = re.findall(r"AND ([A-Z]+(?:-[A-Z]+)?|\d+) (?:MORE )?STANDS? OFF ([0-9a-f]{7})", note)
    assert groups, "the note no longer counts its groups as this test reads them"
    assert len(re.findall(r"STANDS? OFF", note)) == len(groups) + 1, (
        "the note counts a group in words this test does not read"
    )
    for said, commit in groups:
        stated = _note_number(said)
        assert stated == off_base.count(commit), (
            f"the note says {said} stand off {commit}; {off_base.count(commit)} do"
        )
    named = [commit for _said, commit in groups]
    block = re.findall(r"([A-Z]+(?:-[A-Z]+)?) OF THEM ARE THESE", note)
    assert len(block) == 1, "the note no longer counts its first block as this test reads it"
    first = len([commit for commit in off_base if commit not in named])
    assert _note_number(block[0]) == first, (
        f"the note says {block[0]} of them are its first block; {first} are"
    )
    assert first + sum(_note_number(said) for said, _commit in groups) == int(total[0]), (
        "the note's first block and its groups do not add up to its total"
    )


def test_a_re_measured_entry_records_every_key_its_rule_bounds() -> None:
    """Finding 2, the other half: a stamp is only as good as the value under it.

    A value_at that has gained keys since it was stamped is a value
    taken by a driver that did not exist at that commit. Every key the
    rule bounds must be one the recorded value carries, so a rule
    extended without a re-measurement is red here.

    AND `pinned_nodes_failing` IS ONE OF THEM (the governance pass of
    stage 3's review, item 9). It was excused here, on the reading that
    the runner merges it rather than the test measuring it -- so a
    record could bound the key and carry no answer for it, and judging
    such a record returns "pinned_nodes_failing: not measured" while
    this file reported no problem at all. MEASURED on the tree that
    found it: K-S3-01 and K-S3-02 were both in that state and both are
    GREEN, so nothing else said so either. An entry that pins tests
    bounds their failure (the test below) and must now RECORD it, which
    closes the pair.
    """
    missing = []
    for entry in LEDGER["entries"]:
        expected = entry["expected"]
        value = entry["value_at"]["value"]
        if not isinstance(expected, dict) or not isinstance(value, dict):
            continue
        gone = sorted(k for k in expected if k not in value)
        if gone:
            missing.append(f"{entry['id']}: {', '.join(gone)}")
    assert missing == [], (
        "these entries bound a key their recorded value does not carry, so the rule was "
        "extended and the value was not re-measured: " + "; ".join(missing)
    )


def test_an_incomplete_record_is_judged_as_not_measured() -> None:
    """...and the judgment behind that: a missing key is a FAILURE.

    The check above is what makes a record complete; this is why an
    incomplete one matters. `kpi_rules.judge` returns "not measured" for
    a bounded key the value does not carry, and that verdict is a drop
    -- so an entry whose record omits `pinned_nodes_failing` would be
    called broken the moment anybody judged its recorded value, while
    ledger integrity reported nothing. Watched here on the two entries
    that were in exactly that state.
    """
    for entry_id in ("K-S3-01", "K-S3-02"):
        entry = ENTRIES[entry_id]
        recorded = dict(entry["value_at"]["value"])
        assert "pinned_nodes_failing" in recorded, entry_id
        assert not kpi_rules.judge(entry, recorded).is_drop, entry_id
        thinner = {
            key: value
            for key, value in recorded.items()
            if key != "pinned_nodes_failing"
        }
        verdict = kpi_rules.judge(entry, thinner)
        assert verdict.is_drop, (entry_id, verdict)
        assert "pinned_nodes_failing: not measured" in verdict.message, (
            entry_id,
            verdict.message,
        )



def test_a_carried_shape_measured_over_fewer_runs_is_a_drop() -> None:
    """Finding 3: a ceiling held over less evidence is not the same ceiling.

    K-2B-47's Fortran D shape is 400 cells over seeds 4, 0 and 1.
    MEASURED: cutting the driver's loop to one seed leaves
    `fortran_d_missed_checks` at 0 (inside at most 0) and
    `fortran_d_cells_respelled` at 400 (inside at most 1,200), so the
    entry stayed green over a third of the runs and two thirds of the
    chances to see a miss vanished -- K-2B-50 and K-2B-51 bound their
    run counts and this one did not. The run and cell counts are
    at_least bounds now, so the same cut is a drop.
    """
    entry = ENTRIES["K-2B-47"]
    recorded = dict(entry["value_at"]["value"])
    assert not kpi_rules.judge(entry, recorded).is_drop, recorded
    one_seed = dict(
        recorded,
        fortran_d_runs=1,
        fortran_d_cells_respelled=400,
        fortran_d_missed_checks=0,
    )
    verdict = kpi_rules.judge(entry, one_seed)
    assert verdict.is_drop and "fortran_d_runs" in verdict.message, verdict
    shorter = dict(recorded, fortran_d_cells=399)
    verdict = kpi_rules.judge(entry, shorter)
    assert verdict.is_drop and "fortran_d_cells" in verdict.message, verdict


def test_every_entry_with_pinned_nodes_bounds_how_many_may_fail() -> None:
    """Repair pass: a pin the rule does not bound is decoration.

    `kpi_run.judge_rows` merges `pinned_nodes_failing` into an entry's
    value, and `kpi_rules.judge` judges only the keys the rule names --
    so an entry that pins tests and does not bound that key reads held
    while a pinned test fails. MEASURED on the tree of the round-2
    ledger pass: 127 entries carried pinned nodes, 124 bound them, and
    the three that did not were exactly the three that pass touched
    (K-2B-47 and the two new ceilings K-2B-50 and K-2B-51), whose pins
    were therefore measuring nothing.
    """
    loose = [
        entry["id"]
        for entry in LEDGER["entries"]
        if entry.get("nodes")
        and isinstance(entry["expected"], dict)
        and "pinned_nodes_failing" not in entry["expected"]
    ]
    assert loose == [], (
        "these entries pin tests whose failure their rule does not judge: " + ", ".join(loose)
    )
    for entry_id in ("K-2B-47", "K-2B-50", "K-2B-51"):
        entry = ENTRIES[entry_id]
        recorded = dict(entry["value_at"]["value"])
        assert not kpi_rules.judge(entry, recorded).is_drop, entry_id
        verdict = kpi_rules.judge(entry, dict(recorded, pinned_nodes_failing=1))
        assert verdict.is_drop and "pinned_nodes_failing" in verdict.message, (entry_id, verdict)


# -- the checks can fail -------------------------------------------------


def _problems_after(change: "object") -> "list[str]":
    ledger = copy.deepcopy(LEDGER)
    change(ledger)  # type: ignore[operator]
    return kpi_rules.integrity_problems(ledger)


def _first_with(field: str, ledger: "dict") -> "dict":
    return next(e for e in ledger["entries"] if e.get(field))


def test_a_renamed_pinned_node_is_named() -> None:
    """(a) can fail: one node renamed in a copy of the ledger is reported."""

    def rename(ledger: "dict") -> None:
        entry = _first_with("nodes", ledger)
        entry["nodes"][0] = entry["nodes"][0] + "_renamed_away"

    problems = _problems_after(rename)
    assert any("pinned node" in p and "_renamed_away" in p for p in problems), problems


def test_a_rule_stating_another_count_of_pinned_nodes_is_named() -> None:
    """(a) can fail: a rule's 'the nine pinned nodes' is held to the nodes it pins.

    K-S3-39 said 'the seven pinned nodes' while it pinned sixteen, and no
    check read the word (the final review of landing 3b.0). Nor did one
    read a ten past forty: K-S3-49 said 'the sixty pinned nodes' while it
    pinned sixty-seven (the verification of landing 3b.5's review).
    """
    stated = (
        "the nine pinned nodes; twenty-one pinned nodes, 16 pinned nodes, its pinned nodes, "
        "the sixty pinned nodes, the sixty-nine pinned nodes, ninety-nine pinned nodes"
    )
    assert kpi_rules.pinned_counts_named(stated) == [9, 21, 16, 60, 69, 99]

    def miscount(ledger: "dict") -> None:
        entry = _first_with("nodes", ledger)
        entry["rule"] = f"the {len(entry['nodes']) + 1} pinned nodes pass"

    assert any("pinned nodes and it pins" in p for p in _problems_after(miscount))


def test_a_pinned_file_that_is_gone_is_named() -> None:
    def move(ledger: "dict") -> None:
        entry = _first_with("nodes", ledger)
        entry["nodes"][0] = "tests/test_no_such_file.py::test_anything"

    assert any("does not exist" in p for p in _problems_after(move))


def test_a_kpi_test_the_ledger_does_not_name_is_named() -> None:
    """(b) can fail both ways: a test with no entry, and an entry with no test."""

    def orphan(ledger: "dict") -> None:
        entry = _first_with("test", ledger)
        entry["test"] = None
        entry["nodes"] = entry.get("nodes") or ["tests/test_socket_guard.py::test_socket_creation_is_blocked"]

    problems = _problems_after(orphan)
    assert any("no ledger entry names" in p for p in problems), problems

    def missing(ledger: "dict") -> None:
        entry = _first_with("test", ledger)
        entry["id"] = entry["id"][:-2] + "99"
        entry["test"] = "tests/test_kpi_ledger.py::" + kpi_rules.owned_test_name(entry["id"])

    problems = _problems_after(missing)
    assert any("not defined" in p for p in problems), problems


def test_a_driver_with_no_readme_row_or_no_file_is_named() -> None:
    """(c) can fail."""

    def gone(ledger: "dict") -> None:
        _first_with("driver", ledger)["driver"] = "tools/measurements/kpi_not_there.py --kpi"

    assert any("does not exist" in p for p in _problems_after(gone))

    def outside(ledger: "dict") -> None:
        _first_with("driver", ledger)["driver"] = "tools/reference/make_generation_reference_vectors.py"

    assert any("not under tools/measurements" in p for p in _problems_after(outside))


def test_ids_and_closed_fields_are_held() -> None:
    """(d) can fail: a duplicate id, a malformed id and an unknown category."""

    def duplicate(ledger: "dict") -> None:
        ledger["entries"][1]["id"] = ledger["entries"][0]["id"]

    assert any("more than once" in p for p in _problems_after(duplicate))

    def malformed(ledger: "dict") -> None:
        ledger["entries"][0]["id"] = "KPI-7"

    assert any("not K-<phase or stage>-nn" in p for p in _problems_after(malformed))

    def category(ledger: "dict") -> None:
        ledger["entries"][0]["category"] = "MISC"

    assert any("category 'MISC'" in p for p in _problems_after(category))


def test_the_headline_board_is_held() -> None:
    """(e) can fail: too many headlines, and a phase left with none."""

    def everything(ledger: "dict") -> None:
        for entry in ledger["entries"]:
            entry["headline"] = True

    assert any("headlines: the board holds" in p for p in _problems_after(everything))

    def lose_phase_zero(ledger: "dict") -> None:
        for entry in ledger["entries"]:
            if entry["id"].startswith("K-P0-"):
                entry["headline"] = False

    assert any("phase or stage P0 has no headline" in p for p in _problems_after(lose_phase_zero))


def test_the_rules_judge_a_value_the_way_the_ledger_states() -> None:
    """The verdict words, on a made-up entry of each status."""
    entry = {"rule_kind": "at_most", "expected": {"n": 4}, "status": "GREEN"}
    assert kpi_rules.judge(entry, {"n": 4}).word == kpi_rules.PASS
    assert kpi_rules.judge(entry, {"n": 5}).word == kpi_rules.FAIL
    assert kpi_rules.judge(entry, {}).word == kpi_rules.FAIL
    assert kpi_rules.judge(entry, {}, partial=True).word == kpi_rules.PASS
    held = dict(entry, status="OPEN", target={"n": 0})
    assert kpi_rules.judge(held, {"n": 3}).word == kpi_rules.OPEN_HELD
    assert kpi_rules.judge(held, {"n": 5}).word == kpi_rules.OPEN_WORSE
    assert kpi_rules.judge(held, {"n": 0}).word == kpi_rules.IMPROVED
    accepted = dict(entry, status="ACCEPTED_LIMIT")
    assert kpi_rules.judge(accepted, {"n": 5}).word == kpi_rules.ACCEPTED_WORSE
    timed = {"rule_kind": "seconds_below", "expected": {"s": 1.0}, "status": "GREEN"}
    assert kpi_rules.judge(timed, {"s": 9.0}, seconds_count=True).word == kpi_rules.FAIL
    assert kpi_rules.judge(timed, {"s": 9.0}, seconds_count=False).word == kpi_rules.PASS
    drifting = dict(entry, drift={"rule_kind": "at_least", "expected": {"exact": 2}})
    assert kpi_rules.judge(drifting, {"n": 1, "exact": 1}).word == kpi_rules.PASS_DRIFT


def test_the_ledger_file_is_canonical_json() -> None:
    """One key per member, UTF-8, and a trailing newline, so a diff shows one change."""
    text = kpi_rules.LEDGER_PATH.read_text(encoding="utf-8")
    assert text.endswith("\n")
    assert json.loads(text) == LEDGER
    # 1,550,000 from 1,500,000, FOR VERSION 0.1.1 (lane LIST, plan P4-D624,
    # 2026-12-24), for whoever joins the lanes to settle beside the others':
    # fourteen new entries, K-RU-02 to K-RU-15 (what a clinician checks first
    # in a twin), the key `twin` on every entry that judges one, the spread
    # beside each raised minimum, and the note's clauses for version 0.1.0.
    # A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 1,500,000 from 1,450,000, AT RELEASE 40J'S LANDING (2026-12-13), the
    # landing's call, kept by the owner on 2026-12-14, made ONCE for the release:
    # release 40i's seal left the ledger at 1,449,701 bytes, and release
    # 40j's re-stamps of K-S3-64, K-S3-65, K-HZ-14, K-HZ-16 and K-HZ-20 on
    # its final product head, each sentence beside the stamps before it,
    # and their clause of the note took it past (plan P4-D597). A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 1,450,000 from 1,300,000, AT THE INTEGRATION OF BATCH 4T (2026-11-13),
    # the orchestrator's recorded call D16 (the owner may veto), made ONCE
    # for the batch and in advance: lanes EZ-a, WIN and HB3-b's part a
    # merged under the old bound (1,290,937 bytes at lane EZ-a's merge and
    # at lane WIN's, 1,297,294 at lane HB3-b part a's), then lane CZ-G's
    # `K-HZ-41`, new, with its clause of the note, took the merged ledger
    # past it (1,303,285 bytes at lane CZ-G's merge), every entry kept by
    # id and the note merged clause by clause. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 1,300,000 from 1,200,000, AT THE INTEGRATION OF BATCH 4S (2026-11-11),
    # the orchestrator's recorded call D15 (the owner may veto), made ONCE
    # for the batch: lanes LM1, TR and DST merged under the old bound
    # (1,184,561 bytes at lane LM1's merge, 1,189,602 at lane TR's and
    # 1,194,040 at lane DST's), then lane CODES-2's `K-HZ-23` and
    # `K-HZ-24`, new, with their clause of the note, took the merged ledger
    # past it (1,211,857 bytes at lane CODES-2's merge), every entry kept
    # by id and the note merged clause by clause. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 1,200,000 from 1,100,000, AT THE INTEGRATION OF BATCH 4Q (2026-11-07),
    # the orchestrator's recorded call D15 (the owner may veto), made ONCE
    # for the batch: lanes ARR-a, TT and RO merged under the old bound
    # (1,097,411 bytes), then lane ST's `K-BC-11` and `K-S6-04`, restated
    # to its two reports, took the merged ledger past it (1,110,710 bytes at
    # lane ST's merge); then lane ID-ROOM2's `K-HZ-06` restated, lane CZ-A's
    # `K-HZ-14` new, batch 4p's records round's readings (`K-HZ-16`,
    # `K-HZ-17`, `K-HZ-19`, `K-HZ-20` and `K-S3-65`), lane CHs's `K-S6-15`
    # new and lane SPD2's `K-HZ-21` new with `K-P0-10` restated, every entry
    # kept by id and the note merged clause by clause (1,150,990 bytes with
    # every lane of the batch merged); then the records' stamps on the merged
    # head. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 1,100,000 from 1,050,000, AT THE INTEGRATION OF BATCH 4P (2026-11-06),
    # the orchestrator's recorded call D15 (the owner may veto), made ONCE
    # for the batch and set before the batch began:
    # lanes BT2's `K-S6-02` and `K-S6-03`, CHa2's and GRa's `K-S6-08`
    # (RULE ONE_BAND's keys and the patient layer's cases) and MPg's new
    # `K-S6-12` and `K-S6-13` with `K-S6-01` restated, every entry kept by
    # id and the note merged clause by clause (1,049,789 bytes after lane
    # MPg's merge), then batch 4o's sealed head with its two fix rounds'
    # stamps merged entry by entry (1,065,410 bytes as merged); then the
    # records' stamps on the merged head. A MEASUREMENT IS NEVER TRIMMED
    # TO FIT.
    #
    # 1,050,000 from 950,000, AT THE INTEGRATION OF BATCH 4O (2026-11-04),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, a round figure the merged ledger and the batch's
    # records fit under: lane PL's `K-HZ-19` and lane SH3's `K-HZ-20`
    # (merged under 950,000 at 944,595 bytes), then lane CZ-D's
    # `K-HZ-17` (954,065 bytes as merged), lane CZ-H's `K-HZ-16` (about
    # 43,000 bytes on its branch) and lane MPp's `K-S6-14` with `K-S6-08`
    # restated (about 16,000), every entry kept by id and the note merged
    # clause by clause; then the records' stamps on the merged head. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT. CONFIRMED by the orchestrator
    # the same day; with batch 4n's final seal merged the ledger reads
    # 1,015,882 bytes before the batch's stamps, 34,118 under the bound.
    #
    # 950,000 from 870,000, AT THE INTEGRATION OF BATCH 4M (2026-10-29),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, a round figure the merged ledger and the batch's
    # records fit under: lane UN-1a's `K-HZ-08` and `K-HZ-09`, lane
    # CODES-1's `K-HZ-10` and `K-HZ-11`, lane GG's `K-HZ-12` (the three
    # branches raised their own caps to 787,000, 792,000 and 792,000,
    # below) and lane CHb's chain entries, every entry kept by id and
    # the note merged clause by clause (875,296 bytes after lane GG's
    # merge); then the records' stamps on the merged head and night
    # 1030's readings. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 792,000 from 791,000 (lane CODES-1's repair 2, plan P4-D439,
    # 2026-10-29), the least round figure the repair's ledger fits under:
    # `K-HZ-10` gains the dense scales' two keys and `K-HZ-11` its
    # pathological stages, 791,609 bytes. The batch integrator settles
    # this beside the other lanes' raises.
    #
    # 791,000 from 789,000 (lane CODES-1's repair 1, plan P4-D439,
    # 2026-10-28), the least round figure the repair's ledger fits under:
    # `K-HZ-10` gains rule A3's widths and range, `K-HZ-11` the lockstep
    # key and the three registry rules no pattern reads, 790,769 bytes. The
    # batch integrator settles this beside the other lanes' raises.
    #
    # 789,000 from 785,000 (lane CODES-1, plan P4-D439, 2026-10-27), the
    # least round figure the lane's ledger fits under: `K-HZ-10` and
    # `K-HZ-11` new, `K-HZ-01` and `K-HZ-02` restated where the tumour
    # registry's kind moved, with their note clauses, 788,546 bytes. The
    # batch integrator settles this beside the other lanes' raises. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 870,000 KEPT AT BATCH 4L PART B (2026-10-29), the cap set once for
    # the batch: lanes HX5 (its branch's 768,000), ID-ROOM and S5b merged
    # entry by entry, then part b's stamps on the merged code (K-S3-64,
    # K-HZ-06, K-S5-01, K-S5-02, K-HZ-01 and K-HZ-02) and the night's
    # K-BC-12, 851,454 bytes at its records: the zoo's smaller values left
    # the room. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 870,000 from 785,000, AT THE INTEGRATION OF BATCH 4L (2026-10-27),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, a round figure the merged ledger and the batch's
    # records fit under: lane PS2's `K-HZ-07` (its branch raised its own
    # cap to 770,000, below), lane E0c's `K-HZ-05` with `K-HZ-01` to
    # `K-HZ-03` restated, lane S5a's `K-S5-01` and `K-S5-02` and lane
    # BT's `K-S6-02`, every entry kept by id and the note merged clause
    # by clause; then the records' stamps on the merged head. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 785,000 from 764,000, AT THE INTEGRATION OF BATCH 4K (2026-10-26),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch (its integrator's record 3), a round figure the merged
    # ledger and the batch's records fit under: lane SH's `K-S3-64`,
    # `K-S3-66` and `K-HZ-02` restated (its branch raised its own cap to
    # 749,000, below) and lane CHv's `K-S6-04`, `K-S6-05` and `K-S6-10`
    # with their note clause (its branch raised its own to 771,000), every
    # entry kept by id and the note merged clause by clause: 767,618 bytes
    # with lane SH merged and 778,554 with lane CHv; then the records:
    # `K-S3-66`, `K-HZ-02`, `K-S6-04`, `K-S6-05` and `K-S6-10` stamped on
    # the merged code, `K-S3-66`'s evidence corrected and the night
    # windows' points written into `K-S4-09`'s and `K-S4-12`'s, 781,460
    # bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 770,000 from 768,000, AT LANE PS2'S REPAIR ROUND 1 (2026-10-25): K-HZ-07
    # re-stamped over 54 tables with its dense digests (`dense_moved`) and
    # repair round 1's shapes named in its rule, 769,274 bytes. The
    # integrator sets the cap for the batch as a whole. Its repair round 2
    # (2026-10-26) re-stamps K-HZ-07 over 60 tables, 769,953 bytes, under
    # the same cap.
    #
    # 768,000 from 764,000, ON LANE PS2'S BRANCH (2026-10-25, plan P4-D433),
    # the least round figure the lane's ledger fits under: `K-HZ-07` (real
    # dates one to ten people or rows hold, published) with its note
    # clause, 767,998 bytes. The integrator sets the cap for the batch as a
    # whole. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 768,000 from 767,000 (lane HX5's repair 2, plan P4-D436, 2026-10-27),
    # the least round figure its ledger fits under: K-S3-64 re-stamped with
    # the three shapes the repair adds and their chance counts, 767,101
    # bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 767,000 from 766,000 (lane HX5's repair 1, plan P4-D436, 2026-10-27),
    # the least round figure its ledger fits under: K-S3-64 re-stamped with
    # the six shapes the repair adds and their chance counts, 766,369
    # bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 766,000 from 764,000 (lane HX5, plan P4-D436, 2026-10-26), the least
    # round figure the lane's ledger fits under: K-S3-64 re-stamped with the
    # seven one-a-row shapes and their three chance counts, and K-HZ-01 and
    # K-HZ-02 moved by one kind with the reason, 765,415 bytes. The batch
    # integrator settles this beside the other lanes' raises. A MEASUREMENT
    # IS NEVER TRIMMED TO FIT.
    #
    # 764,000 from 760,000, AT THE INTEGRATION OF BATCH 4J (2026-10-24),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, the least round figure the merged ledger and the
    # batch's records fit under: lane CODES-3's `K-HZ-04` with its note
    # clause (its branch raised its own cap to 757,000, below; lane H3
    # adds no entry), every entry kept by id and the note merged clause
    # by clause, 762,416 bytes as merged; then the records: `K-S4-09`'s
    # evidence given the night of 2026-10-24's two 2,000,000-row points
    # on lane H3's head, and `K-HZ-04` stamped from its re-run on the
    # merged head, 763,347 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    # 785,000 from 776,000 ON LANE E0c'S BRANCH, ITS REPAIR 3 (plan P4-D431,
    # 2026-10-26), the least round figure the ledger fits under, 784,842
    # bytes: K-HZ-01 and K-HZ-02 re-stamped after the twin was read
    # strictly (the orchestrator's LANE E0c RULINGS 2 (1)), K-HZ-02's value
    # naming each of the 34,282 real values' entries (its per-entry sum),
    # repair 2's figures kept as history; 784,928 bytes after K-HZ-05's
    # re-stamp at 3e96fe5 (verify 3). The batch integrator settles this
    # beside the other lanes' raises.
    #
    # 776,000 from 774,000 ON LANE E0c'S BRANCH, ITS REPAIR 2 (plan P4-D431,
    # 2026-10-25), the least round figure the ledger fits under, 775,608
    # bytes: K-HZ-01, K-HZ-02, K-HZ-03 and K-HZ-05 re-stamped after the leak
    # scan's control was read past the real range only, each with repair
    # 1's figures kept as history. The batch integrator settles this beside
    # the other lanes' raises.
    #
    # 774,000 from 767,000 ON LANE E0c'S BRANCH, ITS REPAIR 1 (plan P4-D431,
    # 2026-10-25), the least round figure the repaired ledger fits under,
    # 773,307 bytes: K-HZ-01, K-HZ-02 and K-HZ-03 restated for the widened
    # leak scan, each with the figures before the repair kept as history,
    # K-HZ-05 with its own. The batch integrator settles this beside the
    # other lanes' raises.
    #
    # 767,000 from 760,000 ON LANE E0c'S BRANCH (plan P4-D431, 2026-10-24),
    # the least round figure the lane's ledger fits under, 766,824 bytes:
    # the health data zoo's K-HZ-01, K-HZ-02 and K-HZ-03 restated for the
    # widened catalogue of ninety-three kinds and the new pass rule at the
    # owner's table floor (K-HZ-02 records each kind's step and owners at
    # both sizes), K-HZ-05 new, one note clause; the old entries' long
    # status notes shortened to their figures as history. The batch
    # integrator settles this beside the other lanes' raises.
    #
    # 760,000 from 754,000, AT THE INTEGRATION OF BATCH 4H (2026-10-23),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, the least round figure the merged ledger and the
    # batch's records fit under: lane HX4's `K-S3-64` stamp with its note
    # clause (no raise on its branch: 740,776 bytes under its base's
    # 741,000) and lane SG's `K-S4-12` with its note clause and the
    # generate part of `K-S4-09`'s evidence (its branch raised its own cap
    # to 720,000, below), every entry kept by id and the note merged clause
    # by clause, 757,959 bytes as merged; then the records: `K-S3-64`
    # stamped from its re-run on the merged head, `K-S4-12`'s evidence
    # given its load and its pairs' sources, and what ran beside the night
    # window's six time entries named in their stamps and in the note,
    # 759,465 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 768,000 from 767,000, ON LANE HB'S BRANCH (repair 2, 2026-10-30, plan
    # P4-D442), the least round figure its ledger fits under: `K-HZ-13`'s rule
    # names the shapes recorded apart and the second carrier of limit (l),
    # restamped from repair 2's run.
    #
    # 767,000 from 765,000, ON LANE HB'S BRANCH (repair 1, 2026-10-29, plan
    # P4-D442), the least round figure its ledger fits under: `K-HZ-13`'s rule
    # names its new keys and bounds -- the list cells carrying a real key
    # among them (LANE HB RULINGS 3) -- restamped from repair 1's run.
    #
    # 765,000 from 760,000, ON LANE HB'S BRANCH (2026-10-28, plan P4-D442),
    # the least round figure the lane's ledger fits under: `K-HZ-13` (held
    # and unanswered columns written in their own valid layouts) with its
    # note clause. The integrator sets the cap for the batch as a whole. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 760,000 from 757,000, ON LANE ID-ROOM'S BRANCH (2026-10-25, plan
    # P4-D432), the least round figure the lane's ledger fits under:
    # `K-HZ-06` (twin identifier cells spelled as a real one) with its note
    # clause, 759,992 bytes. The integrator sets the cap for the batch as
    # a whole. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 757,000 from 754,000, ON LANE CODES-3'S BRANCH (2026-10-23, plan
    # P4-D428), the least round figure the lane's ledger fits under:
    # `K-HZ-04` (the zoo's identifier cells out of pattern) with its note
    # clause, 756,690 bytes (756,824 with its repair round 2's evidence,
    # 756,894 with its repair round 3's, 2026-10-24). The integrator sets
    # the cap for the batch as a whole. A MEASUREMENT IS NEVER TRIMMED TO
    # FIT.
    #
    # 754,000 from 745,000, AT THE INTEGRATION OF BATCH 4G (2026-10-23),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, the least round figure the merged ledger fits under:
    # lane CHa's `K-S6-08` with its note clause (its branch raised its own
    # cap to 743,000, below; lanes CHo and ZR-a add no entry), every entry
    # kept by id and the note merged clause by clause; then the records:
    # the six time entries stamped from the night window of 2026-10-23,
    # `K-S4-09` and `K-S4-11` re-owned to lane H3 with night 1022's figure
    # and lane SR-A's percentage corrected, and `K-S3-64`, `K-S3-65`,
    # `K-P4-06` and `K-S6-08` stamped from their re-runs on the merged
    # head, 753,943 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 756,500 from 755,500, ON LANE SH2'S BRANCH (2026-10-29, plan P4-D434,
    # close round 2): `K-S3-66` restated back (the zoo's clinical classes
    # taken by the age reach again, the orchestrator's LANE SH2 RULINGS 4
    # (1)), its evidence and the note's clauses, 755,532 bytes. The batch
    # integrator settles this beside the other lanes' raises.
    #
    # 755,500 from 754,500, ON LANE SH2'S BRANCH (2026-10-29, plan P4-D434,
    # close round): `K-S3-64` restamped over 334 shapes and `K-S3-66`
    # restated (the zoo's clinical classes no longer taken by the age
    # reach), their evidence and the note's clauses, 754,800 bytes. The
    # batch integrator settles this beside the other lanes' raises.
    #
    # 754,500 from 752,500, ON LANE SH2'S BRANCH (2026-10-26, plan P4-D434,
    # repair round 1): `K-S3-64` restamped over 300 shapes and `K-S3-60`
    # restated to the Safe Harbor holds of numbers that are dates, their
    # rules, evidence and the note's clauses, 753,608 bytes. The batch
    # integrator settles this beside the other lanes' raises.
    #
    # 752,500 from 749,000, ON LANE SH2'S BRANCH (2026-10-25, plan P4-D434):
    # `K-S3-64` restamped over lane SH2's eight shapes, `K-HZ-01`, `K-HZ-02`
    # and `K-S3-66` restated to the HIPAA price the lane measured, their
    # rules, evidence and the note's clauses, 752,034 bytes. The batch
    # integrator settles this beside the other lanes' raises.
    #
    # 749,000 from 746,500, ON LANE SH'S BRANCH (2026-10-25, plan P4-D427,
    # repair round 3): `K-S3-64` restamped over 246 shapes, `K-S3-66` and
    # `K-HZ-02` restated to the Safe Harbor question's second round (the
    # orchestrator's ruling R1), their rules, evidence and notes, 748,726
    # bytes. The batch integrator settles this beside the other lanes'
    # raises.
    #
    # 746,500 from 746,000, ON LANE SH'S BRANCH (2026-10-24, plan P4-D427,
    # repair round 2): `K-S3-64` restamped over 230 shapes, its rule,
    # evidence and note sentences, 746,195 bytes. The batch integrator
    # settles this beside the other lanes' raises.
    #
    # 746,000 from 745,500, ON LANE SH'S BRANCH (2026-10-23, plan P4-D427,
    # repair round 1): `K-S3-64` restamped over the 41 Safe Harbor number
    # shapes, its rule and evidence sentences, 745,712 bytes. The batch
    # integrator settles this beside the other lanes' raises.
    #
    # 745,500 from 745,000, ON LANE SH'S BRANCH (2026-10-23, plan P4-D427):
    # `K-S3-64` restamped over the eight Safe Harbor number shapes, its rule,
    # evidence and note sentence, 745,093 bytes. The batch integrator
    # settles this beside the other lanes' raises.
    #
    # 745,000 from 741,000, AT THE INTEGRATION OF BATCH 4F (2026-10-22),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, the least round figure the merged ledger fits under:
    # lane SR-A's `K-S4-09` and `K-S4-11` evidence beside batch 4e's (its
    # branch raised its own cap to 717,000, below), lane HX3's `K-S3-66`
    # and `K-HZ-02` clauses (no raise of its own), lane PS's `K-HZ-01`,
    # `K-HZ-02` and `K-S3-65` notes (738,500 on its branch, below), lane
    # DEP-2 adding no entry, every entry kept by id and the note merged
    # clause by clause; then `K-P4-06`'s ceiling commit and `K-HZ-01` and
    # `K-HZ-02` restamped from a real run on the merged code with their
    # notes, 744,640 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 741,000 from 737,500, AT BATCH 4E'S RECORDS (2026-10-21; push critic
    # 11's MINOR 6), raised once, the least round figure the ledger fits
    # under: `K-S4-09` and `K-S4-11` stamped from the night window of
    # 2026-10-21 with their evidence and lane SR-A's limits, `K-P4-06`
    # restamped, `K-HZ-01` and `K-HZ-02` recorded as kept by the
    # orchestrator and the zoo's 'needs owner' line re-owned, the note's
    # clauses moved with the stamps: 740,527 bytes. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 738,500 from 737,500 ON LANE PS'S BRANCH (2026-10-21), the least round
    # figure its ledger fits under, for the batch's integrator to reconcile
    # and the orchestrator's call D15 to keep: `K-HZ-01`, `K-HZ-02` and
    # `K-S3-65` restamped with their note clauses, 737,568 bytes.
    #
    # 737,500 from 716,000, AT THE INTEGRATION OF BATCH 4E (2026-10-21),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, the least round figure the merged ledger fits under:
    # lane G2T's `K-S4-20` and `K-S4-21` (its branch raised its own cap to
    # 627,500, below) and lane HX2's `K-S3-65` with its `K-S3-64` (635,000
    # on its branch, below), with their note clauses, every entry kept by
    # id and the note merged clause by clause, 729,293 bytes as merged;
    # then `K-HZ-01`'s and `K-HZ-02`'s bounds moved to what lane HX2's
    # count in people costs the health data zoo, with their notes; then
    # the batch's records: the night window's six stamps, `K-P0-09`,
    # `K-HZ-02` and lane G2T's spread entries restamped with their two
    # clauses, `K-S3-14`'s note on the product's path, 736,701 bytes; then
    # `K-HZ-01` restamped on the records' own commit with its clause,
    # 737,181 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 717,000 from 716,000, ON LANE SR-A'S BRANCH (2026-10-21; the batch
    # integrator sets the batch's cap, the orchestrator's call D15):
    # K-S4-09 and K-S4-11 re-stamped from the night window of 2026-10-21
    # on 8a02faa, whose run measures the mixed table at four sizes and
    # three seeds, their evidence naming what the measured rise was,
    # 716,477 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 720,000 from 716,000 ON LANE SG'S BRANCH (plan P4-D415, 2026-10-22):
    # its `K-S4-12` with its note clause and the named generate part in
    # `K-S4-09`'s evidence, 719,382 bytes; its repair 1 restates both on
    # the floor's figures, the prose shortened, 719,916 bytes; its repair
    # 2 gives `K-S4-12` the CPU pairs against 8a02faa3, the prose
    # shortened again, 719,985 bytes; the integrator sets the cap for the
    # batch. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 716,000 from 711,000, AT LANE AQ'S MERGE INTO BATCH 4D (2026-10-20),
    # set once, the least round figure the merged ledger fits under: lane
    # AQ's `K-S3-66` kept by id (its branch raised its own cap to 631,000,
    # below) with its note clause, the count of entries off the base 124,
    # then `K-HZ-02`'s status note naming why its bound stays 101 after
    # the merge, 715,960 bytes. Every cap raise is the orchestrator's
    # recorded call D15 (the owner may veto). A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 711,000 from 649,000, AT THE INTEGRATION OF BATCH 4D (2026-10-20),
    # the orchestrator's recorded call D15 (the owner may veto), set once
    # for the batch, the least round figure the merged ledger fits under:
    # lane E0b's `K-BC-01` to `K-BC-13` (its branch raised its own cap to
    # 656,000, below), lane HX's `K-S3-64` (626,000 on its branch,
    # below), lane SR's `K-S4-09` and `K-S4-11` (630,000 on its branch,
    # below) and lane XW's `K-S4-22` (653,000 on its branch, below), with
    # their note clauses, beside batch 4c's entries, every entry kept by
    # id and the note merged clause by clause; then `K-HZ-02`'s moved
    # bound and its status note; 710,487 bytes as merged; then the
    # batch's records, `K-S3-41` and `K-S3-62` restamped with their
    # clause and `K-P0-09` naming the four libraries, 710,683 bytes. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 653,000 from 649,000, LANE XW (2026-10-19, plan P4-D411), the
    # least round figure the lane's ledger fits under: K-S4-22 new, the
    # workbook twin written as a stream, with its note clause, 651,886
    # bytes, 652,445 at its repair 1 (the zlib-ng reading and the
    # memory split skeptic 1 asked for) and 652,532 at its repair 2.
    # The integrator of the batch sets the batch's own figure.
    # A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 649,000 from 638,000 (lane E0a), 626,000 (lane H1) and 627,000
    # (lane H2), AT THE INTEGRATION OF BATCH 4C (2026-10-19), set once for
    # the batch, the least round figure the ledger fits under: every entry
    # of the three lanes kept by id and the measurement note merged clause
    # by clause, 646,550 bytes as merged; then the batch's records (push
    # critic 8): six drifted fast entries restamped with their clause,
    # `K-2B-42`'s count bound replaced by a share bound, and the owners
    # of `K-2B-47`'s date remainder and `K-S3-44`'s miss, 648,567 bytes;
    # then Codex's merge review and push critic 9: `K-2B-42`'s rule names
    # its change of policy, and `K-HZ-01` and `K-HZ-02` the owners of the
    # zoo's 'needs owner' line, 648,948 bytes, the new prose written to
    # fit the cap. Every cap raise is the orchestrator's recorded call D15
    # (the owner may veto). A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 638,000 from 635,000, LANE E0A'S REPAIR 2 (2026-10-16, plan P4-D399),
    # the least round figure the lane's ledger fits under: the three K-HZ
    # entries restated for forty kinds over twenty-five exports and the
    # zoo-fix track's owners, 637,073 bytes. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 635,000 from 622,000, LANE E0A OF THE DECEMBER PLAN (2026-10-16, plan
    # P4-D399, at its repair 1), the least round figure the lane's ledger
    # fits under: the health data zoo's three entries, `K-HZ-01` (its
    # headline, with the failing kinds named at both sizes), `K-HZ-02`
    # with each of thirty-six kinds' step and owners, and `K-HZ-03`, with
    # their note clause, 634,217 bytes (630,776 before the repair widened
    # the zoo). The integrator sets the cap for the batch as a whole. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 626,000 from 622,000, AT LANE H1 (2026-10-16, plan P4-D402), the
    # least round figure the ledger fits under: the two ids the December
    # plan's lane spec gives it, `K-S4-16` and `K-S4-17`, made lean first,
    # with their note clauses, 625,357 bytes. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 627,000 from 622,000, AT LANE H2 OF THE DECEMBER PLAN (2026-10-17),
    # the least round figure the ledger fits under: `K-S4-18` and
    # `K-S4-19`, the packing walk reading the counts of one margin
    # together (plan P4-D403), with their note clause, 626,773 bytes on
    # the lane's branch. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 631,000 from 630,000, LANE AQ'S THIRD ROUND (2026-10-20, plan P4-D408,
    # Codex's review of the lane): `K-S3-66` with the clause that a twin is
    # compared only where both routes wrote one, its new count of twins
    # refused on both routes and its twelve cases, 630,391 bytes; the least
    # round figure the lane's ledger fits under.
    #
    # 630,000 from 626,000, LANE AQ OF THE DECEMBER PLAN (2026-10-19, plan
    # P4-D408), the least round figure the lane's ledger fits under:
    # `K-S3-66`, answers lost between rounds of the questions file and what
    # several rounds write against one, with its note clause, 629,268
    # bytes. The integrator sets the cap for the batch as a whole. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 635,000 from 633,000, LANE HX2'S THIRD REPAIR (2026-10-20, plan
    # P4-D406), the least round figure the lane's ledger fits under:
    # `K-S3-64` over its visit-date shape and `K-S3-65` judging its
    # coverage (`not_counted`, `skipped`, `coverage_short`). A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 633,000 from 632,000, LANE HX2'S SECOND REPAIR (2026-10-20, plan
    # P4-D406), the least round figure the lane's ledger fits under:
    # `K-S3-64` and `K-S3-65` restated over every held key, the merged
    # spellings and the layouts' pool. A MEASUREMENT IS NEVER TRIMMED TO
    # FIT.
    #
    # 632,000 from 631,000, LANE HX2'S FIRST REPAIR (2026-10-20, plan
    # P4-D406), the least round figure the lane's ledger fits under:
    # `K-S3-65` and `K-S3-64` restated over the repair's wider count,
    # 631,713 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 631,000 from 626,000, LANE HX2 OF THE DECEMBER PLAN (2026-10-19, plan
    # P4-D406), the least round figure the lane's ledger fits under:
    # `K-S3-65`, published values fewer than eleven people hold, and
    # `K-S3-64` restated over its counted shapes. The integrator sets the
    # cap for the batch as a whole. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 626,000 from 625,000, LANE HX'S REPAIR ROUND (2026-10-16, plan
    # P4-D401), the least round figure the lane's ledger fits under:
    # `K-S3-64` restated over the 32 shapes its reviews measured, with
    # their base counts, 625,246 bytes. A MEASUREMENT IS NEVER TRIMMED TO
    # FIT.
    #
    # 625,000 from 622,000, LANE HX OF THE DECEMBER PLAN (2026-10-16, plan
    # P4-D401), the least round figure the lane's ledger fits under:
    # `K-S3-64`, real identifier values an unanswered long table
    # publishes, with its note clause, 624,807 bytes. The integrator sets
    # the cap for the batch as a whole. A MEASUREMENT IS NEVER TRIMMED TO
    # FIT.
    #
    # 630,000 from 629,000, LANE SR'S REPAIR 1 (2026-10-19, plan P4-D400):
    # `K-S4-09`'s rule states skeptic 1's bound of 17.7 traced bytes a cell
    # and the sizes the repaired driver measures, and its evidence says its
    # describe part is RED and why, 629,251 bytes. The integrator sets the
    # cap for the batch as a whole. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 629,000 from 622,000, LANE SR OF THE DECEMBER PLAN (2026-10-18, plan
    # P4-D400), the least round figure the lane's ledger fits under:
    # `K-S4-09` (describe's part of the big table's peak, OPEN) and
    # `K-S4-11` (recorded), with their note clause, 628,575 bytes. The
    # integrator sets the cap for the batch as a whole. A MEASUREMENT IS
    # NEVER TRIMMED TO FIT.
    #
    # 622,000 from 619,000, AT BATCH 4B'S RECORDS (2026-10-16), the least
    # round figure the ledger fits under: `K-S4-15` (entered as `K-S4-13`
    # and moved to the id the December plan gives it by Codex's review of
    # batch 4b's integration fixes), lane S4b-num's work counts, given a
    # KPI by the orchestrator's decision on push critic 7's item 4, with
    # its note clause, 621,251 bytes; 621,793 once moved, its ratios
    # judged unrounded beside their counts. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 619,000 from 613,000, AT THE INTEGRATION OF BATCH 4B'S THIRD MERGE
    # (lane TI, 2026-10-16), the least round figure the merged ledger fits
    # under: lane TI's `K-S8-01` and `K-S8-04` with their note clause (its
    # branch raised its own cap to 616,000, below), beside lane S4d's
    # `K-S4-08`, 618,138 bytes as merged. A MEASUREMENT IS NEVER TRIMMED
    # TO FIT.
    #
    # 613,000 from 610,000, AT THE INTEGRATION OF BATCH 4B'S FIRST MERGE
    # (lane S4d, 2026-10-16), the least round figure the merged ledger fits
    # under: lane S4d's `K-S4-08` with its note clause (its branch raised
    # its own cap to 595,000), 612,604 bytes as merged. A MEASUREMENT IS
    # NEVER TRIMMED TO FIT.
    #
    # 616,000 from 615,000, LANE TI'S REPAIR 1 (2026-10-15, plan P4-D397):
    # K-S8-01's and K-S8-04's rules now say what their measures count --
    # the unstated environment, the run with answers, CI as configured --
    # 615,258 bytes after their evidence was trimmed. The integrator sets
    # the cap for the batch as a whole.
    #
    # 615,000 from 610,000, LANE TI OF THE DECEMBER PLAN (2026-10-15, plan
    # P4-D397), the least round figure the lane's ledger fits under: the
    # terminal's first two entries, `K-S8-01` (its headline) and
    # `K-S8-04`, with their note clause, 614,873 bytes. The integrator sets
    # the cap for the batch as a whole. A MEASUREMENT IS
    # NEVER TRIMMED TO FIT.
    #
    # 656,000 from 655,000, ON LANE E0b'S BRANCH AFTER ITS REVIEW (plan
    # P4-D398, 2026-10-19), for the integrator to settle the same way: the
    # review's rules (controls by family, margins left out, McNemar's z, the
    # replicate's own counts beside the twin's), five more pinned nodes on
    # `K-BC-13` and the note's second clause, 655,649 bytes.
    #
    # 655,000 from 610,000, ON LANE E0b'S BRANCH (the analyst battery, plan
    # P4-D398, 2026-10-16), the least round figure that fits, for the
    # integrator to settle with the integration branch's cap: the lane adds
    # `K-BC-01` to `K-BC-13` -- thirteen entries, each rule stated against
    # the fresh replicate and the shuffled twin of the same run, fourteen
    # pinned nodes on `K-BC-13` -- and its note clause, from 609,724 to
    # 653,661 bytes. The battery's shared description is written once,
    # in P4-D398, and pointed to rather than restated thirteen times. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 610,000 from 605,000, AT THE INTEGRATION OF BATCH 4A'S FIRST MERGE
    # (lanes S4b-num and S4c, 2026-10-15), the least round figure the merged
    # ledger fits under: lane S4c's `K-S4-06` and `K-S4-07` with their note
    # clause, 609,480 bytes as merged. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 605,000 from 604,000, AT THE CODEX FIX STREAM OF THAT INTEGRATION
    # (landing I3b2d, 2026-10-15), the least round figure the ledger fits
    # under: `K-S3-48` restamped with its minute censuses 13 to 11 as M3
    # asks the fine table (P4-D374's stated limit), its rule and two
    # pinned nodes beside it, `K-S3-38` and `K-S3-42` restamped, and the
    # note's clauses moved, 604,388 bytes. The ledger stood 12 bytes under
    # the old cap. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 604,000 from 602,000, AT THE SAME INTEGRATION'S MERGE OF LANE C2
    # (fix-C2, landing 3b.5's second step, 2026-10-14), the least round figure
    # the merged ledger fits under: lane C2 restamps `K-S3-48` and `K-S3-49`
    # with their rules and pinned nodes and its note clause, 603,317 bytes as
    # merged. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 602,000 from 595,000, AT THE INTEGRATION OF BATCH 3B'S PART 2D
    # (lane J2 merged, carrying landing 3b.4 and its Codex fixes, 2026-10-14),
    # the least round figure the merged ledger fits under: lane J2 brings
    # `K-S3-42`, restamps `K-S3-41` and `K-S3-62` on its own tree, and its
    # note clause, 601,233 bytes as merged. A MEASUREMENT IS NEVER TRIMMED
    # TO FIT.
    #
    # 595,000 from 588,000, AT THE INTEGRATION OF BATCH 3B'S PART 2B
    # (landing 3b.7 merged, 2026-10-14), the least round figure the merged
    # ledger fits under: landing 3b.7 adds `K-S3-53` (thirty-one pinned
    # nodes, its rule and evidence) and its note clause, 6,108 bytes over
    # the old cap as merged (594,108 bytes). Its evidence was already
    # written short on its branch (its cap 582,000) and holds only figures
    # and their sources; A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # ON LANE S4c'S BRANCH, 592,000 from 588,000 (2026-10-14), the least
    # round figure that fits: `K-S4-06` (validate's report in pieces) and
    # `K-S4-07` (a dense tail's mean distance), each with its value and
    # its clause of the measurement note, from 587,268 to 591,455 bytes;
    # nothing pinned is trimmed. The integration branch
    # holds its own cap, and the integrator settles the two.
    #
    # 588,000 from 587,000, AT THE CODEX REVIEW OF THAT INTEGRATION
    # (landing I3b1, 2026-10-13), the least round figure that fits:
    # `K-S3-36` re-measured over its thirty-seven nodes on the merged tree
    # (the review's condition) and `K-S3-45` pinning the tail-date node,
    # with their note clause, from 586,946 to 587,268 bytes; nothing
    # pinned is trimmed.
    #
    # 587,000 from 576,000, AT THE INTEGRATION OF BATCH 3B'S FIRST PART
    # (2026-10-13), the integrator's call under the orchestrator's rule:
    # the least round figure the merged ledger fits under. Lane D4 adds
    # `K-S3-45` (thirty-eight pinned nodes), `K-S3-46` and `K-S3-47`, its
    # three note clauses and lane D4s's clauses of `K-S3-36` and `K-S3-59`,
    # from 574,683 to 587,306 bytes as merged; the D4s clause of `K-S3-36`'s
    # evidence and the note's history of `K-S3-59` were trimmed first,
    # every figure and its source kept, to 586,690 (586,946 once lane D4s's
    # Codex fix joined). The lane's own entries
    # were written short on its branch (its cap 460,000); the rest is
    # their rules and pinned nodes, which are not trimmed.
    #
    # 582,000 from 576,000, AT LANE J2'S MERGE OF LANDING 3b.4 (2026-10-13,
    # plan P4-D391): the least round figure the merged ledger fits under.
    # Lane T3 brings `K-S3-42` and widens `K-S3-41` (3,415 bytes on its own
    # branch, below), and the three entries are restamped on the merged
    # tree, their note clauses folded into one: 580,926 bytes. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 576,000 from 574,000, AT THE CODEX REVIEW OF THAT INTEGRATION
    # (2026-10-13): `K-S3-58` gains the four nodes of its two items and an
    # evidence clause, and its note clause is restated on the commit it was
    # measured on; the ledger stood 61 bytes under the old cap. A
    # MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 582,000 from 580,000, the Codex fix of landing 3b.7 (plan P4-D378,
    # 2026-10-13): `K-S3-53`'s nodes for every case its rule names, the
    # three columns of the review in its rule and evidence, and its note
    # clause, the figure the ledger fits under.
    #
    # 580,000 from 579,000, the second repair of landing 3b.7 (plan
    # P4-D378, 2026-10-13): `K-S3-53`'s node for the cap at hour 0 and its
    # sentence, the figure the ledger fits under.
    #
    # 579,000 from 574,000, LANDING 3b.7 (plan P4-D378, 2026-10-13), the
    # least round figure the ledger fits under once the landing adds
    # `K-S3-53` (the calendar on two offsets and the joint member) and its
    # note clause, 3,904 bytes over 573,939, and its repair's nodes,
    # sentence and note clause, 966 more; its evidence was written short
    # first, every figure and its source kept, and no other entry's prose
    # is the landing's.
    #
    # 574,000 from 550,000, AT THE INTEGRATION OF BATCH 3'S FIRST PART
    # (2026-10-13), the integrator's call under the orchestrator's rule: the
    # least round figure the merged ledger fits under, raised to 554,000
    # with lane J, 564,000 with lane D3, 568,000 with lane R2b and 574,000
    # with lane R2c. Lane J adds `K-S3-62`, its note clause and a clause
    # of `K-S3-40`'s rule, 3,887 bytes over 549,650; lane D3 adds
    # `K-S3-43` and `K-S3-44` (the day-of-month census, plan P4-D368), a
    # clause of `K-S3-31`'s rule and its note clause, 9,902 bytes; lane
    # R2b adds `K-S3-58`'s six nodes of its Codex round and the clock
    # half's evidence, its note clause replacing R2a's, 4,177 bytes; lane
    # R2c adds `K-S3-58`'s fifty-four nodes of partial dates and the day
    # of the year, its evidence and its note clause, 6,601 bytes.
    # The evidence of `K-S3-62`, `K-S3-44` and `K-S3-58` was trimmed
    # first, every figure and its source kept (855 to 784, 1,486 to 1,305,
    # and R2b's and R2c's clauses of it 411 to 360 and 1,457 to 1,351
    # characters), and the note clauses keep only the figures of the trees
    # they were read on, to 553,466, 563,187, 567,364 and 573,965 bytes,
    # and 573,939 once `K-S3-58` was stamped on the merged tree; the rest
    # is the entries' own rules and pinned nodes, which are not trimmed.
    #
    # 550,000 from 531,000, AT THE INTEGRATION OF BATCH 2B'S SECOND PART
    # (2026-10-12), the integrator's call, as the orchestrator asked: the
    # least round figure the merged ledger fits under. Lane R4 adds
    # `K-S3-60` with its note clause, the entry 18,444 bytes as the lane
    # wrote it, of which 8,923 are its ninety-one pinned nodes and 2,101
    # its rule: from 530,107 to 550,080. Its evidence prose and its note
    # clause were trimmed first, every figure and its source kept (4,620
    # to 4,370 and 1,174 to 995 characters), to 549,650 bytes; the rest is
    # the entry's own rule and nodes, which are not trimmed.
    #
    # 534,000 from 531,000, LANE J OF STAGE 3B (2026-10-12, plan P4-D379):
    # the least round figure the ledger fits under once lane J adds
    # `K-S3-62` and its note clause, about 2,900 bytes, to the 530,107 the
    # integration left; the entry's own rule and evidence were written short
    # first, every figure kept, and no other entry's prose is the lane's.
    #
    # 531,000 from 520,000, AT THE INTEGRATION OF BATCH 2B'S FIRST PART
    # (2026-10-12), the integrator's call, as the orchestrator asked: the
    # least round figure the merged ledger fits under, raised to 526,000
    # with lane D2 and to 531,000 with lane S4a. Lane D2 adds `K-S3-36`
    # and `K-S3-37` and lane S4a `K-S4-05`, each with its note clause; the
    # records pass had left the ledger at 509,897 bytes, D2's entries took
    # it to 525,883 and S4a's on to about 530,200. The three entries'
    # evidence prose was trimmed first, every figure and its source kept,
    # to 525,444 and then 530,107; the rest is the entries' own rules and
    # nodes, which are not trimmed.
    #
    # 524,000 from 520,000, FOR LANDING 3b.4 (lane T3, plan P4-D372), on its
    # branch and for the integrator to fold: the lane adds `K-S3-42` and
    # widens `K-S3-41` to minutes and seconds, each stamped with its note
    # clause, its prose trimmed first; the ledger stood 3,415 bytes under
    # the cap. A MEASUREMENT IS NEVER TRIMMED TO FIT: the cap moves, and
    # the prose is trimmed before it moves again.
    #
    # 520,000 from 460,000, AT THE INTEGRATION OF WAVE 2'S BATCH 2A
    # (2026-10-09), the integrator's call, as the orchestrator asked: raised
    # only as far as the merged ledger needs. Landing R2a adds `K-S3-58`
    # and landing 3b.2-H `K-S3-38`, `K-S3-40` and `K-S3-41`, each with its
    # note clause; lane D1b's second round re-measures `K-S3-59` and lane
    # C1's `K-S3-49`, each with a longer clause; the merged ledger stood
    # at 514,153 bytes once the batch joined. Every entry is its lane's
    # and the note's clauses are the lanes' records, so no trim was
    # trivial.
    #
    # 460,000 from 450,000, AT THE INTEGRATION OF WAVE 2'S FIRST BATCH
    # (2026-10-08), the integrator's call, put to the orchestrator: the
    # batch's lanes add `K-S3-48`, `K-S3-49`, `K-S3-59`, `K-S4-02` and
    # `K-S4-04` and stamp their reviews' re-measurements, which the raise
    # below did not count for stage 4, and the merged ledger stood at
    # 453,548 bytes once lane S3 joined it. Every entry is its lane's, so
    # none is trimmed here. A MEASUREMENT IS NEVER TRIMMED TO FIT: the cap
    # moves, and the prose is trimmed before it moves again.
    #
    # 460,000 from 450,000, ON LANE D4'S BRANCH (landing 3b.6, plan
    # P4-D369), FOR THE ORCHESTRATOR TO CONFIRM AT ITS MERGE as the raise
    # of stage 4's first entry was: the ledger stood at 447,905 bytes, 2,095
    # under the cap, and the lane's three ids -- `K-S3-45` (twenty pinned
    # nodes), `K-S3-46` and `K-S3-47` -- grow it by about 7,000 with their
    # prose trimmed first. A MEASUREMENT IS NEVER TRIMMED TO FIT: the cap
    # moves, and the prose is trimmed before it moves again.
    #
    # 450,000 from 362,000, AUTHORIZED BY THE ORCHESTRATOR (2026-10-01,
    # plan P4-D364) ONCE, FOR THE REST OF STAGE 3B: the ledger stood at
    # 361,385 bytes, and the stage's entries `K-S3-35` to `K-S3-53`
    # average about 3,170 bytes on disk (the plan's skeptic, minor 1), so
    # the eighteen new ids alone reach about 418,000 before any re-base or
    # stamp. Raised once here rather than by every landing. A MEASUREMENT
    # IS NEVER TRIMMED TO FIT: the cap moves, and the prose is trimmed
    # before it moves again.
    #
    # 364,000 from 362,000, FOR STAGE 4'S FIRST ENTRY (2026-10-01), a raise
    # made on that landing's branch beside the one above and folded into
    # it when both were merged (2026-10-02):
    # `K-S4-03`, the growth ratios of the stage's first tier (plan
    # P4-D385), the entry the orchestrator assigned that landing. The
    # ledger stood 615 bytes under the cap and grows 1,796 with the entry,
    # its prose trimmed first; recording it against the commit that
    # measures it adds a clause to the measurement note. A MEASUREMENT IS
    # NEVER TRIMMED TO FIT: the cap moves, and the prose is trimmed before
    # it moves again.
    #
    # 362,000 from 360,000, AUTHORIZED BY THE ORCHESTRATOR (2026-09-30)
    # FOR THE ENTRIES THE MERGED LANDINGS ADDED: `K-S3-34`, the owner's
    # accepted limit (plan P4-D359, "Accept as a limit"), an entry of
    # 1,736 bytes the ruling asks for. The ledger stood 395 bytes under the cap;
    # the prose this landing touched -- the measurement note's driver
    # paths and three of its clauses, `K-S3-33`'s evidence -- was trimmed
    # first, never a figure (587 bytes went), and the ledger still stood
    # at 360,754 before `K-S3-33` and `K-S3-34` are stamped. A MEASUREMENT
    # IS NEVER TRIMMED TO FIT: the cap moves, and the prose is trimmed
    # before it moves again.
    #
    # 360,000 from 350,000, AUTHORIZED BY THE ORCHESTRATOR (2026-09-28)
    # FOR THE FOUR LANDINGS OF ONE INTEGRATION: follow-up B, follow-up A,
    # landing 3b.0 and landing 3b.1. 3b.1's entries -- `K-S3-31` to
    # `K-S3-33` -- were made lean first, prose only and never a figure, as
    # the other three landings' were (3,783 bytes went over the four), and
    # the merged ledger still stood at 353,196 bytes. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT: the cap moves, and the prose is trimmed before it
    # moves again.
    #
    # 350,000 from 330,000, AUTHORIZED BY THE ORCHESTRATOR (2026-09-28)
    # FOR THE INTEGRATION OF FOLLOW-UP B, FOLLOW-UP A AND LANDING 3b.0,
    # with landing 3b.1 to follow. The entries they added -- `K-S3-16` to
    # `K-S3-25`, `K-S3-30` and `K-S3-39` -- were made lean first, prose
    # only and never a figure (3,181 bytes went), and the merged ledger
    # still stood at 341,663 bytes. A MEASUREMENT IS NEVER TRIMMED TO FIT:
    # the cap moves, and the prose is trimmed before it moves again.
    #
    # 330,000 from 300,000, AUTHORIZED BY THE ORCHESTRATOR (2026-09-25)
    # FOR THE TWO STAGE-3 FOLLOW-UPS AND STAGE 3B, each of which adds
    # entries. The ledger stood at 299,706 bytes with 294 to spare, and
    # follow-up B's `K-S3-16` -- a census of marks that is only a pool,
    # written, named and checked (plan P4-D352) -- does not fit beside
    # it. A MEASUREMENT IS NEVER TRIMMED TO FIT: the cap moves, and the
    # prose is trimmed before it moves again.
    #
    # 300,000 from 275,000, AUTHORIZED BY THE ORCHESTRATOR FOR STAGE 3'S
    # GATE (2026-09-23). The ledger stood at 274,933 bytes with 67 to
    # spare, and what spent the last raise is stage 3's TWELVE entries --
    # `K-S3-01` to `K-S3-12`: the default floor and the floor holes, the
    # population floor and the person rule, the numeric tail, the date
    # and clock tails, the sentences and the counts of one to ten left
    # standing. The two this landing adds are `K-S3-13`, the gate
    # itself, and `K-S3-14`, the owner's accepted limit that the
    # disclosure floor counts ROWS and not people (plan P4-D348). A
    # MEASUREMENT IS NEVER TRIMMED TO FIT: the cap moves, and the prose
    # is trimmed before it moves again.
    #
    # 275,000 from 250,000, authorized for stage 3 (landing 3.1, 2026-09-22).
    # The ledger stood at 249,792 bytes when the stage began, 208 under the
    # old cap, and stage 3 adds its gate entries -- the extremes, the
    # population floor, the calendar facts of 3b -- beside re-measurements
    # of the entries its floor moves. Landing 3.1 itself added no entry:
    # its bytes are K-P4-20's new value and the notes of the ceilings and
    # re-measurements its repair pass recorded. The cap is still a cap; the
    # prose is trimmed before it is raised again.
    #
    # 627,500 from 622,000 (stage 4 lane G2T, plan P4-D405): the ledger
    # stood at 621,793 bytes, 207 under the cap, and the lane adds two
    # entries, K-S4-20 (the number tail's range and spread over the gate's
    # fixtures) and K-S4-21 (G2's dense tail at 1,000,000 rows). The batch
    # integrator settles this beside the other lanes' raises.
    #
    # 743,000 from 737,500 (lane CHa, plan P4-D418, 2026-10-21), the least
    # round figure the lane's ledger fits under: K-S6-08 new, the chain's
    # tables part, with its note clause. The batch integrator settles this
    # beside the other lanes' raises.
    #
    # 769,000 from 760,000 (lane CHv, plan P4-D430, 2026-10-24), the least
    # round figure the lane's ledger fits under: K-S6-04, K-S6-05 and
    # K-S6-10 new, with their note clause. The batch integrator settles
    # this beside the other lanes' raises.
    #
    # 771,000 from 769,000 (lane CHv's repair 1, 2026-10-24): the three
    # entries' evidence gains the 20,000-row leg and the repair's mutants.
    #
    # 774,000 from 764,000 (lane S5a, plan P4-D437, 2026-10-26), the least
    # round figure the lane's ledger fits under: K-S5-01 (stage 5's
    # headline) and K-S5-02, new, each carrying plan P4-D395's
    # measurement text as its rule, with their note clause, 773,198
    # bytes. The batch integrator settles this beside the other lanes'
    # raises. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 775,000 from 774,000 (lane S5a's repair 1, plan P4-D437,
    # 2026-10-26), the least round figure it fits under: K-S5-01's rule
    # gains the checker's strengthened clauses and twelve corruptions,
    # both entries restamped on the repaired head, 774,719 bytes.
    #
    # 776,000 from 775,000 (lane S5a's repair 2, plan P4-D437,
    # 2026-10-27), the least round figure it fits under: K-S5-01's rule
    # gains the approximate mark, the carried windows and two
    # corruptions, both entries restamped on ca9645b, 775,406 bytes.
    #
    # 780,000 from 778,000 (lane BT's repair 2, plan P4-D429, 2026-10-26),
    # the least round figure the lane's ledger fits under: K-S6-02 restamped
    # on a battery grown by the gate's former 20,000-row checks (codes,
    # sparse columns, a laboratory value, a workbook with dates and clocks),
    # its values made up named beside it, 779,608 bytes. The batch
    # integrator settles this beside the other lanes' raises. A MEASUREMENT
    # IS NEVER TRIMMED TO FIT.
    #
    # 778,000 from 766,000 (lane BT's repair 1, plan P4-D429, 2026-10-25),
    # the least round figure the lane's ledger fits under: K-S6-02 restated
    # after its two skeptics -- seven clauses, the zoo's 25 exports, a ward
    # with records holding nothing and a workbook in its battery, each
    # residual named in its value -- and restamped, with its note clause,
    # 777,024 bytes. The batch integrator settles this beside the other
    # lanes' raises. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 766,000 from 760,000 (lane BT, plan P4-D429, 2026-10-24), the least
    # round figure the lane's ledger fits under: K-S6-02 new, layer L0's
    # band totals, with its note clause. The batch integrator settles this
    # beside the other lanes' raises. A MEASUREMENT IS NEVER TRIMMED TO FIT.
    #
    # 777,000 from 776,000 (lane S5b, plan P4-D441, 2026-10-27), the
    # least round figure it fits under: K-S5-01's rule gains clause (k)
    # and seven corruptions, both entries restamped on 067aedda,
    # 776,237 bytes.
    #
    # 787,000 from 785,000 (lane UN-1a, plan P4-D438, 2026-10-27), the
    # least round figure the lane's ledger fits under: K-HZ-08 and K-HZ-09
    # new, K-HZ-01 and K-HZ-02 re-stamped, with their note clause. The
    # batch integrator settles this beside the other lanes' raises.
    #
    # 788,000 from 785,000 (lane GG, plan P4-D440, 2026-10-27), the least
    # round figure the lane's ledger fits under: K-HZ-12 new, K-HZ-01 and
    # K-HZ-02 restamped with their bounds' reasons, and the note's clause
    # (787,644 bytes). The batch integrator settles this beside the other
    # lanes' raises.
    #
    # 791,000 from 788,000 (lane GG's repair 1, 2026-10-28): K-HZ-12's rule
    # and evidence gain the laboratory shapes, the share measure and the
    # three-figure keys, and the note's clause names its new tree.
    # (790,295 bytes.)
    #
    # 792,000 from 791,000 (lane GG's repair 2, 2026-10-29): K-HZ-12's rule
    # and evidence gain the one-cell edges and the keys beside -99 and
    # beside -1 on 40 % of rows, and K-HZ-01's evidence the one question
    # more. (791,899 bytes.) The batch integrator settles this beside the
    # other lanes' raises.
    #
    # 793,000 from 778,000 (lane CHb, plan P4-D435, 2026-10-26), the least
    # round figure the lane's ledger fits under: K-S6-03 and K-S6-05 new
    # (the chain's generator: rates and odds ratios at every family's
    # published levels; whole real rows beside a fresh real sample),
    # K-S6-01 restated at the owner's table floor, K-S6-02 restamped with
    # its clause (viii), and their note clauses. The batch integrator
    # settles this beside the other lanes' raises. A MEASUREMENT IS NEVER
    # TRIMMED TO FIT.
    #
    # 797,000 from 793,000 (lane CHb's first repair, plan P4-D435,
    # 2026-10-27), the least round figure the lane's ledger fits under:
    # K-S6-03 judging every moved family at its size, K-S6-05's rare rows,
    # their evidence and their note clause. The batch integrator settles
    # this beside the other lanes' raises. A MEASUREMENT IS NEVER TRIMMED
    # TO FIT.
    assert pathlib.Path(kpi_rules.LEDGER_PATH).stat().st_size < 1_550_000


def test_a_fast_pinned_entry_with_no_collection_floor_is_named() -> None:
    """(f) can fail: an entry that drops its floor, or allows a skip of a node it does not pin."""

    def drop(ledger: "dict") -> None:
        for entry in ledger["entries"]:
            if entry["id"] == "K-P0-01":
                del entry["nodes_min_collected"]

    assert any("K-P0-01: nodes_min_collected" in p for p in _problems_after(drop))

    def stray(ledger: "dict") -> None:
        for entry in ledger["entries"]:
            if entry["id"] == "K-P0-01":
                entry["allowed_skips"] = ["tests/test_socket_guard.py::test_not_pinned_here"]

    assert any("allowed skip" in p for p in _problems_after(stray))


# -- the runner's judging can fail (kpi_run.judge_rows, fed made-up outcomes) --


def _cases(entry: "dict", outcome: str, per_node: int = 1) -> "dict[str, list[dict]]":
    return {node: [{"outcome": outcome, "kpi": None}] * per_node for node in entry["nodes"]}


def _row(entry: "dict", cases: "dict[str, list[dict]]") -> "dict":
    rows = RUNNER.judge_rows(  # type: ignore[attr-defined]
        [entry], LEDGER, False, cases, {}, False
    )
    assert len(rows) == 1
    return rows[0]


def test_a_skipped_pinned_case_never_reads_as_a_pass() -> None:
    """The skeptic's reproduction: K-P0-01's only pinned test skipped over a real regression.

    K-P0-01 is a headline measured only by pinned nodes. With every case
    passing it is PASS; with its cases SKIPPED it must be an integrity
    fault (exit 2), never PASS -- and a skip the entry allows by name is
    left out of the count, which still has to reach the entry's floor.
    """
    entry = ENTRIES["K-P0-01"]
    floor = entry["nodes_min_collected"]
    passed = _row(entry, _cases(entry, "passed", floor))
    assert passed["verdict"] == kpi_rules.PASS and passed["pass"]
    skipped = _row(entry, _cases(entry, "skipped", floor))
    assert skipped["verdict"] == "INTEGRITY" and not skipped["pass"], skipped
    assert "SKIPPED" in skipped["message"]
    one_skip = _cases(entry, "passed", floor)
    first = entry["nodes"][0]
    one_skip[first] = one_skip[first] + [{"outcome": "skipped", "kpi": None}]
    assert _row(entry, one_skip)["verdict"] == "INTEGRITY"
    allowed = dict(entry, allowed_skips=[first])
    assert _row(allowed, one_skip)["verdict"] == kpi_rules.PASS
    only_skips = {node: [{"outcome": "skipped", "kpi": None}] for node in entry["nodes"]}
    assert _row(dict(entry, allowed_skips=list(entry["nodes"])), only_skips)["verdict"] == "INTEGRITY"


def test_a_shrinking_parametrize_list_is_an_integrity_fault() -> None:
    """Fewer pinned cases collected and run than the entry's floor: exit 2, never PASS.

    K-S2-01 pins one parametrized node over the stage-2 shapes; the
    same node with one shape fewer is the shrinking list.
    """
    entry = ENTRIES["K-S2-01"]
    floor = entry["nodes_min_collected"]
    assert len(entry["nodes"]) == 1 and floor >= 19
    node = entry["nodes"][0]
    recorded = {"id": "K-S2-01", "value": {"shapes": 19}, "detail": ""}
    full = {node: [{"outcome": "passed", "kpi": None}] * floor,
            entry["test"]: [{"outcome": "passed", "kpi": recorded}]}
    assert _row(entry, full)["verdict"] == kpi_rules.PASS
    shrunk = dict(full, **{node: full[node][1:]})
    row = _row(entry, shrunk)
    assert row["verdict"] == "INTEGRITY" and "fewer than" in row["message"], row


def test_a_kpi_test_that_fails_before_recording_is_a_drop() -> None:
    """A product exception or an assertion before the value is recorded: FAIL (exit 1), not INTEGRITY.

    K-P4-23 stands in as an OPEN entry its own KPI test measures (K-2B-46,
    which stood here first, turned GREEN with the g-sentinel repair, and
    K-2B-28, which stood here next, became an accepted limit in batch 4zy).
    """
    entry = ENTRIES["K-P4-23"]
    assert entry["status"] == "OPEN" and entry["test"], entry["status"]
    row = _row(entry, {entry["test"]: [{"outcome": "failed", "kpi": None}]})
    assert row["verdict"] == kpi_rules.FAIL and not row["pass"], row
    recorded = {"id": "K-P4-23", "value": entry["value_at"]["value"], "detail": ""}
    row = _row(entry, {entry["test"]: [{"outcome": "failed", "kpi": recorded}]})
    assert row["verdict"] == kpi_rules.FAIL, row
    row = _row(entry, {entry["test"]: [{"outcome": "passed", "kpi": recorded}]})
    assert row["verdict"] == kpi_rules.OPEN_HELD, row


def test_a_driver_that_died_after_printing_its_value_is_a_drop() -> None:
    """The round-2 ledger item 5, reproduced: K-2B-14's record beside exit 1.

    `_run_drivers` printed the driver's exit status and threw it away, so
    a driver that emitted a valid KPI line and then failed an assertion
    produced verdict PASS, pass True, partial False -- the runner green
    over a measurement that never finished. The status is carried beside
    the records now: the same records with exit 0 still PASS, and with
    exit 1 the entry FAILS and names the status.
    """
    entry = ENTRIES["K-2B-14"]
    records = {entry["id"]: [{"id": entry["id"], "value": entry["value_at"]["value"],
                              "detail": ""}]}

    def row(exits: "dict[str, int]") -> "dict":
        rows = RUNNER.judge_rows(  # type: ignore[attr-defined]
            [entry], LEDGER, True, {}, records, True, exits
        )
        return rows[0]

    finished = row({entry["driver"]: 0})
    assert finished["verdict"] == kpi_rules.PASS and finished["pass"], finished
    died = row({entry["driver"]: 1})
    assert died["verdict"] == kpi_rules.FAIL and not died["pass"], died
    assert "exited 1" in died["message"], died
    # A command nobody ran here says nothing about the entry.
    assert row({})["verdict"] == kpi_rules.PASS


def test_a_driver_that_died_without_a_value_is_a_drop_and_not_an_entry_nobody_measured() -> None:
    """A program that ends with an error before its KPI line FAILS its entry (exit 1); one that ends well and names no value is the list's own fault (exit 2).

    Four entries of the largest tables could not be measured from version
    0.1.0 on, their programs' tables getting no description, and read
    INTEGRITY, which a person takes for "nobody measured it". Red on: the
    exit asked about only where the program had printed a value.
    """
    entry = ENTRIES["K-S4-11"]
    assert entry["driver"] and not entry["test"] and not entry["nodes"]

    def row(code: int) -> "dict":
        return RUNNER.judge_rows([entry], LEDGER, True, {}, {}, True, {entry["driver"]: code})[0]  # type: ignore[attr-defined]

    died = row(1)
    assert died["verdict"] == kpi_rules.FAIL and died["verdict"] in kpi_rules.DROPS and not died["pass"], died
    assert "exited 1" in died["message"] and "there is no value" in died["message"] and died["value_now"] is None, died
    silent = row(0)
    assert silent["verdict"] == "INTEGRITY" and not silent["pass"] and "printed no value" in silent["message"], silent


def test_an_unread_column_that_was_not_described_turns_k_s3_55_red() -> None:
    """The Codex review of 3b-R0, item 3: a failed 10,000-row run is red with seconds judged or not.

    The driver wrote `described_unread_10k` only where the unread column
    failed, under a key the rule did not bound, and the judge leaves an
    unbounded key alone: a run that failed at once, in a fraction of a
    second, read PASS. The flag is bounded at exactly 1 now and written on
    both roads, so the failed run FAILS, the finished one PASSES, and a
    driver that stops writing the flag is red too. Mutation: the bound
    dropped from the ledger (110cb46) reads the failed run as PASS.
    """
    entry = ENTRIES["K-S3-55"]
    recorded = {"id": entry["id"], "value": {"different_texts": 1000, "split_calls": 1000}, "detail": ""}
    cases = _cases(entry, "passed", entry["nodes_min_collected"])
    cases[entry["test"]] = [{"outcome": "passed", "kpi": recorded}]

    def row(unread: "dict", seconds_count: bool) -> "dict":
        records = {entry["id"]: [{"id": entry["id"], "value": unread, "detail": ""}]}
        rows = RUNNER.judge_rows(  # type: ignore[attr-defined]
            [entry], LEDGER, True, cases, records, seconds_count, {entry["driver"]: 0}
        )
        return rows[0]

    for seconds_count in (True, False):
        failed = row({"seconds_unread_10k": 0.4, "described_unread_10k": 0}, seconds_count)
        assert failed["verdict"] == kpi_rules.FAIL and not failed["pass"], failed
        assert "described_unread_10k" in failed["message"], failed
        finished = row({"seconds_unread_10k": 9.3, "described_unread_10k": 1}, seconds_count)
        assert finished["verdict"] == kpi_rules.PASS and finished["pass"], finished
        silent = row({"seconds_unread_10k": 9.3}, seconds_count)
        assert silent["verdict"] == kpi_rules.FAIL and "not measured" in silent["message"], silent


def test_the_runner_carries_every_driver_s_exit_status() -> None:
    """`_run_drivers` returns the status beside the records, for two drivers at once."""

    class Done:
        def __init__(self, stdout: str, code: int) -> None:
            self.stdout = stdout
            self.stderr = ""
            self.returncode = code

    answers = {
        "tools/measurements/one.py --kpi": Done(
            'KPI {"id": "K-2B-14", "value": {"a": 1}, "detail": ""}\n', 0),
        "tools/measurements/two.py --kpi": Done(
            'KPI {"id": "K-2B-47", "value": {"b": 2}, "detail": ""}\nboom\n', 1),
    }
    commands = sorted(answers)
    calls: "list[str]" = []

    def fake_run(argv: "list[str]", **_rest: object) -> object:
        command = " ".join(argv[1:])
        calls.append(command)
        return answers[command]

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(RUNNER.subprocess, "run", fake_run)  # type: ignore[attr-defined]
        found, exits = RUNNER._run_drivers(commands)  # type: ignore[attr-defined]
    assert calls == commands
    assert sorted(found) == ["K-2B-14", "K-2B-47"]
    assert exits == {commands[0]: 0, commands[1]: 1}


def test_an_open_seconds_target_is_never_improved_where_seconds_are_not_judged() -> None:
    """K-BC-13: its target is in seconds; off the quiet reference machine it can fail, never improve.

    K-S1-06 stood here until batch 4zy made it an accepted limit on the
    owner's own hours; K-BC-13 is an OPEN entry whose target is stated in
    seconds and peak memory.
    """
    entry = ENTRIES["K-BC-13"]
    assert entry["status"] == "OPEN" and "seconds_per_table_200k" in entry["target"], entry["status"]
    met = {"fast_part_seconds": 20.0, "controls_failing": 0, "pinned_nodes_failing": 0,
           "seconds_per_table_200k": 1000.0, "peak_mb_200k": 900.0, "tables_200k": 6,
           "controls_failing_200k": 0}
    assert kpi_rules.judge(entry, met, seconds_count=False).word == kpi_rules.OPEN_HELD
    assert kpi_rules.judge(entry, met, seconds_count=True).word == kpi_rules.IMPROVED
    worse = dict(met, controls_failing=1)
    assert kpi_rules.judge(entry, worse, seconds_count=False).word == kpi_rules.OPEN_WORSE
    slow = dict(met, seconds_per_table_200k=4000.0)
    assert kpi_rules.judge(entry, slow, seconds_count=True).word == kpi_rules.OPEN_WORSE
    assert kpi_rules.judge(entry, slow, seconds_count=False).word == kpi_rules.OPEN_HELD


# A reference machine that is nobody's: an architecture no vendor
# ships and a core count that is not this machine's. Every case below
# is decided against THIS ledger rather than against the committed one,
# so the answers are the same on every cell of the matrix.
MADE_UP_LEDGER = {
    "reference_machine": {
        "name": "a made-up machine, 4 cores",
        "platform_machine": "madeup64",
        "cores": 4,
        "quiet_load_average_below": 3.0,
    }
}


def _standing_on(
    monkeypatch: pytest.MonkeyPatch,
    *,
    runner: bool,
    architecture: str,
    cores: int,
    load: float,
) -> None:
    """Make this process look like the machine described, for the policy alone.

    The three things the policy reads are set at their source, not
    mocked one layer up: the environment a continuous-integration
    service sets, the architecture and core count `on_reference_machine`
    compares, and the one-minute load average. So `on_a_runner` and
    `on_reference_machine` are under test here too, rather than being
    replaced by their answers.
    """
    for name in kpi_rules.CI_ENVIRONMENT:
        monkeypatch.delenv(name, raising=False)
    if runner:
        monkeypatch.setenv(kpi_rules.CI_ENVIRONMENT[0], "true")
    monkeypatch.setattr(kpi_rules.platform, "machine", lambda: architecture)
    monkeypatch.setattr(kpi_rules.os, "cpu_count", lambda: cores)
    monkeypatch.setattr(kpi_rules, "load_average", lambda: load)


def test_seconds_are_judged_only_on_the_quiet_reference_machine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The POLICY, on four made-up machines, with the same answer on every cell.

    WHY THE MACHINES ARE MADE UP. The first version of this test
    asserted the answer for WHICHEVER MACHINE IT RAN ON: it patched
    `on_reference_machine` to True and expected `(True, "")`. That is
    the right answer on the owner's quiet machine and the wrong one
    everywhere else, because `seconds_judged_here` asks whether this is
    a runner BEFORE it asks anything else -- so the test went red on all
    eleven cells of the matrix, including the two, Ubuntu 3.13 and macOS
    3.14, where nothing else was wrong. A test of a policy that only
    holds on one machine is not a test of the policy.

    The policy itself is not weakened by a line of this: a number the
    machine decides is still judged ONLY on the quiet reference machine,
    and a runner is still never that machine however it reports its own
    architecture. What changed is that the inputs are constructed, so
    the four answers below are facts about the rule rather than facts
    about the hardware the suite happens to be on.
    """
    wanted = MADE_UP_LEDGER["reference_machine"]

    # 1. The reference machine, quiet, off CI: the one place seconds count.
    _standing_on(monkeypatch, runner=False, architecture="madeup64", cores=4, load=0.5)
    assert kpi_rules.on_reference_machine(MADE_UP_LEDGER) is True
    assert kpi_rules.seconds_judged_here(MADE_UP_LEDGER) == (True, "")

    # 2. The same machine under load: the number is the load's as much
    #    as the code's, so it is reported and never failed.
    _standing_on(monkeypatch, runner=False, architecture="madeup64", cores=4, load=18.0)
    judged, why = kpi_rules.seconds_judged_here(MADE_UP_LEDGER)
    assert not judged and "loaded" in why and "18.0" in why
    assert f"{wanted['quiet_load_average_below']}" in why

    # 3. A RUNNER reporting the reference machine's own architecture and
    #    core count, and quiet with it. It is still never that machine:
    #    this is the case the first CI run proved, where a bound of 600
    #    MB met 703 on a runner and 539 here with no change in the code.
    _standing_on(monkeypatch, runner=True, architecture="madeup64", cores=4, load=0.5)
    assert kpi_rules.on_a_runner() is True
    assert kpi_rules.on_reference_machine(MADE_UP_LEDGER) is False
    judged, why = kpi_rules.seconds_judged_here(MADE_UP_LEDGER)
    assert not judged and "continuous-integration runner" in why
    assert wanted["name"] in why

    # 4. Neither: some other machine, off CI, quiet.
    _standing_on(monkeypatch, runner=False, architecture="other32", cores=2, load=0.5)
    judged, why = kpi_rules.seconds_judged_here(MADE_UP_LEDGER)
    assert not judged and "not the reference machine" in why

    # 5. The architecture alone is not enough, and neither is the core
    #    count alone: both have to match.
    _standing_on(monkeypatch, runner=False, architecture="madeup64", cores=2, load=0.5)
    assert kpi_rules.seconds_judged_here(MADE_UP_LEDGER)[0] is False
    _standing_on(monkeypatch, runner=False, architecture="other32", cores=4, load=0.5)
    assert kpi_rules.seconds_judged_here(MADE_UP_LEDGER)[0] is False

    # 6. The runner rule comes FIRST: a loaded runner is refused for
    #    being a runner, not for being loaded, so the reason a reader
    #    sees names the thing that cannot be fixed by waiting.
    _standing_on(monkeypatch, runner=True, architecture="other32", cores=2, load=18.0)
    assert "continuous-integration runner" in kpi_rules.seconds_judged_here(MADE_UP_LEDGER)[1]


def test_every_environment_a_runner_sets_is_read_and_an_off_value_is_not_one(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`on_a_runner`, one variable at a time, and the values that mean "no"."""
    for name in kpi_rules.CI_ENVIRONMENT:
        for value in ("", "0", "false", "False"):
            _standing_on(
                monkeypatch, runner=False, architecture="madeup64", cores=4, load=0.5
            )
            monkeypatch.setenv(name, value)
            assert kpi_rules.on_a_runner() is False, (name, value)
        for value in ("1", "true", "TRUE", "yes"):
            _standing_on(
                monkeypatch, runner=False, architecture="madeup64", cores=4, load=0.5
            )
            monkeypatch.setenv(name, value)
            assert kpi_rules.on_a_runner() is True, (name, value)
            assert kpi_rules.seconds_judged_here(MADE_UP_LEDGER)[0] is False


@pytest.mark.skipif(
    not kpi_rules.on_reference_machine(LEDGER),
    reason="this is not the quiet reference machine the ledger's seconds were stated for",
)
def test_the_real_reference_machine_agrees_with_its_own_load_average(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The one assertion about THIS machine, and it runs nowhere else.

    The four cases above are the policy; this is the policy meeting the
    hardware. It is kept because the committed ledger's
    `reference_machine` block is a claim about a real machine, and a
    block that drifted from it -- a core count changed, a quiet
    threshold set to a number no machine is ever under -- would leave
    every `seconds_below` rule silently unjudged everywhere with nothing
    saying so. Off that machine there is nothing here to check, so this
    is skipped rather than weakened.

    ONE SAMPLE, JUDGED TWICE. The load average used to be read inside
    `seconds_judged_here` and again on the line below it, and the two
    readings were then asserted to agree about being quiet. They are
    two different moments. A machine that crosses the threshold
    between them -- another suite starting, an editor indexing --
    turned this red with nothing wrong, on the one machine it is not
    skipped on, and a red test nobody can reproduce is worse than no
    test. THIS machine's load is still what is read, and read from the
    real `os.getloadavg`; it is read ONCE, and the policy is then made
    to judge that same number, so the two judgements cannot disagree
    about anything but the rule they apply.
    """
    sample = kpi_rules.load_average()
    monkeypatch.setattr(kpi_rules, "load_average", lambda: sample)
    judged, why = kpi_rules.seconds_judged_here(LEDGER)
    quiet = sample < LEDGER["reference_machine"]["quiet_load_average_below"]
    assert judged is quiet, (judged, why, sample)
    if not judged:
        assert "loaded" in why


def test_a_kpi_test_judges_every_key_it_measures() -> None:
    """A key the test stops recording fails in the suite, not only in the runner (K-P4-11)."""
    entry = kpi_rules.test_part(ENTRIES["K-P4-11"])
    assert "pinned_nodes_failing" not in entry["expected"]
    value = {k: v for k, v in ENTRIES["K-P4-11"]["value_at"]["value"].items()
             if k != "pinned_nodes_failing"}
    assert kpi_rules.judge(entry, value, partial=False).word == kpi_rules.PASS
    lost = {k: v for k, v in value.items() if k != "shapes_equal"}
    verdict = kpi_rules.judge(entry, lost, partial=False)
    assert verdict.word == kpi_rules.FAIL and "shapes_equal: not measured" in verdict.message
    assert kpi_rules.judge(entry, dict(value, shapes_equal=17), partial=False).word == kpi_rules.FAIL


def _tree_holding(folder: pathlib.Path, body: str) -> pathlib.Path:
    """A stand-in checkout whose `src/synthtwin/__init__.py` holds ``body``."""
    package = folder / "src" / "synthtwin"
    package.mkdir(parents=True, exist_ok=True)
    (package / "__init__.py").write_text(body, encoding="utf-8", newline="\n")
    return folder


def test_a_run_against_another_checkout_refuses_with_exit_2(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path,
) -> None:
    """Both guards refuse with the integrity exit code, 2, not the drop code, 1.

    THE CASE THE GUARD IS FOR: a tree that HAS a `src/synthtwin` while
    the synthtwin that was imported is some other code -- the worktree
    with no virtualenv of its own, borrowing the shared one and
    measuring the main checkout's editable install. The stand-in tree
    below holds one module of its own, which the imported package
    cannot match however this suite was arranged, so this refuses under
    the source arrangement and under the installed-wheel arrangement
    alike. A tmp_path with no `src` at all would not: that is the third
    accepted case, and `test_the_guard_accepts_the_installed_package_of_this_tree`
    below is what holds the difference.
    """
    monkeypatch.setattr(kpi_rules, "REPO_ROOT", _tree_holding(tmp_path, "# not this code\n"))
    with pytest.raises(SystemExit) as refused:
        kpi_rules.guard_this_tree()
    assert refused.value.code == kpi_rules.REFUSED_EXIT == 2
    monkeypatch.setattr(RUNNER, "SOURCE", tmp_path / "src")
    with pytest.raises(SystemExit) as refused:
        RUNNER._refuse_unless_this_tree()  # type: ignore[attr-defined]
    assert refused.value.code == 2


def test_the_guard_accepts_the_installed_package_of_this_tree(
    monkeypatch: pytest.MonkeyPatch, tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str],
) -> None:
    """The arrangement CI creates: the wheel of THIS commit, installed, is the code under test.

    CI installs the wheel built from this commit and runs the suite
    against it on purpose, so `synthtwin` resolves in site-packages
    while the checkout's `src/synthtwin` sits there unimported. Under
    the old rule -- "the module's path is under this tree's src" --
    every driver a test drove exited 2 and every test cell of the first
    CI run went red. What is required instead is that the imported
    package BE this tree's code:

    * a stand-in tree whose `src/synthtwin` is byte-identical to the
      imported package is accepted, and says so;
    * one file of it changed by a single byte is refused, and names the
      file -- so the acceptance is not a guard that cannot fail;
    * a tree with no `src/synthtwin` is accepted, because there is
      nothing there to measure the installed package against.

    AND IT SAYS WHICH OF THE TWO IT ACCEPTED (finding 4 of this
    landing's review). Byte-identity accepts an INSTALL, which no git
    operation can change under a run, and it also accepts another
    checkout's live working tree, which one can -- the shared venv's
    editable install of the main checkout is exactly that. The line
    printed names it as what it is, and both wordings are asserted here
    whichever arrangement this suite is running in.
    """
    import synthtwin

    package = pathlib.Path(synthtwin.__file__).resolve().parent
    same = tmp_path / "same"
    (same / "src").mkdir(parents=True)
    shutil.copytree(package, same / "src" / "synthtwin")
    shutil.rmtree(same / "src" / "synthtwin" / "__pycache__", ignore_errors=True)
    monkeypatch.setattr(kpi_rules, "REPO_ROOT", same)
    assert kpi_rules.guard_this_tree() == str(pathlib.Path(synthtwin.__file__).resolve())
    said = capsys.readouterr().out
    assert "byte-identical" in said, said
    assert ("the same code, installed" in said) is kpi_rules.is_an_installed_package(
        package
    ), (said, str(package))

    # Both wordings, each forced, so neither is a branch no run reaches.
    monkeypatch.setattr(kpi_rules, "is_an_installed_package", lambda folder: True)
    assert kpi_rules.guard_this_tree() == str(pathlib.Path(synthtwin.__file__).resolve())
    assert "the same code, installed" in capsys.readouterr().out
    monkeypatch.setattr(kpi_rules, "is_an_installed_package", lambda folder: False)
    assert kpi_rules.guard_this_tree() == str(pathlib.Path(synthtwin.__file__).resolve())
    assert "NOT AN INSTALL" in capsys.readouterr().out
    monkeypatch.undo()
    monkeypatch.setattr(kpi_rules, "REPO_ROOT", same)

    changed = same / "src" / "synthtwin" / "taxonomy.py"
    changed.write_bytes(changed.read_bytes() + b"\n# one byte more\n")
    with pytest.raises(SystemExit) as refused:
        kpi_rules.guard_this_tree()
    assert refused.value.code == 2
    assert "taxonomy.py" in capsys.readouterr().out

    monkeypatch.setattr(kpi_rules, "REPO_ROOT", tmp_path / "no-source")
    assert kpi_rules.guard_this_tree() == str(pathlib.Path(synthtwin.__file__).resolve())
    assert "this tree has no" in capsys.readouterr().out


def test_an_install_and_a_checkouts_source_are_told_apart() -> None:
    """`is_an_installed_package`: the folder an install sits in, on either platform."""
    assert kpi_rules.is_an_installed_package(
        pathlib.Path("/x/.venv/lib/python3.13/site-packages/synthtwin")
    )
    assert kpi_rules.is_an_installed_package(
        pathlib.Path("/usr/lib/python3/dist-packages/synthtwin")
    )
    assert not kpi_rules.is_an_installed_package(
        pathlib.Path("/Users/owner/Desktop/synthtwin/src/synthtwin")
    )
    assert not kpi_rules.is_an_installed_package(pathlib.Path("/tmp/wt/ci-fixes/src/synthtwin"))


def test_a_continuous_integration_runner_is_never_the_reference_machine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A runner says so in its own environment, whatever it reports about itself.

    THE ARCHITECTURE AND THE CORE COUNT WERE THE WHOLE TEST until this
    landing, and this landing hung `peak_memory_below` on the same test
    as `seconds_below` (finding 7 of its review). A ten-core arm64
    runner would have been taken for the reference machine, its load
    average during a pytest run sits under the ledger's quiet bound, and
    K-2B-38 would fail on peak memory exactly as the first CI run did --
    703 MB against 600 -- with no change in the code. No GitHub-hosted
    image is one today; this closes it before one is.

    The machine is forced to match below, so what this measures is the
    environment and nothing else.
    """
    wanted = LEDGER["reference_machine"]
    monkeypatch.setattr(kpi_rules.platform, "machine", lambda: wanted["platform_machine"])
    monkeypatch.setattr(kpi_rules.os, "cpu_count", lambda: wanted["cores"])
    monkeypatch.setattr(kpi_rules, "load_average", lambda: 0.5)
    for name in kpi_rules.CI_ENVIRONMENT:
        monkeypatch.delenv(name, raising=False)
    assert kpi_rules.on_reference_machine(LEDGER)
    assert kpi_rules.seconds_judged_here(LEDGER) == (True, "")
    for name in kpi_rules.CI_ENVIRONMENT:
        monkeypatch.setenv(name, "true")
        assert kpi_rules.on_a_runner(), name
        assert not kpi_rules.on_reference_machine(LEDGER), name
        judged, why = kpi_rules.seconds_judged_here(LEDGER)
        assert not judged and "continuous-integration runner" in why, (name, why)
        monkeypatch.delenv(name)
    # A variable set to nothing, or to a plain false, is not a runner.
    monkeypatch.setenv("CI", "")
    assert kpi_rules.on_reference_machine(LEDGER)
    monkeypatch.setenv("CI", "false")
    assert kpi_rules.on_reference_machine(LEDGER)


# -- a KPI that does not measure what it names (files review 2026-09-18, item 5) --
#
# K-2B-31 says "exit 0/0 on EVERY shape" and its evidence names 38
# exporter shapes, UTF-16 Unicode Text among them. It pinned four nodes,
# and none of them read a UTF-16 file: replacing only UTF-16 decoding
# with a refusal left all four passing, the judging function returning
# PASS with zero failures, and the board green over a withdrawn shape.
# Every shape the rule names is pinned now, one node each, and the test
# below is the measurement -- it withdraws UTF-16 decoding and requires
# a node this entry pins to go red.


_EXPORTER = "tests/test_file_dialect_round_trip.py::"
_UTF16_NODE = _EXPORTER + "test_excel_unicode_text"
# The four that stood alone until the review, kept by name because the
# finding is exactly that they are insensitive to this withdrawal.
_NODES_BEFORE = (
    _EXPORTER + "test_excel_csv_utf8_on_windows",
    _EXPORTER + "test_european_excel_semicolon_with_a_separator_line",
    _EXPORTER + "test_sas_padded_latin1_export",
    _EXPORTER + "test_line_endings_that_change_kind_past_the_cap",
)


def _without_utf16(monkeypatch: "pytest.MonkeyPatch") -> None:
    """Withdraw UTF-16 decoding and nothing else: the file is refused.

    Read whole (`dialect.decoded`) and read a line at a time
    (`reading._file_facts`, the reading `synthtwin profile` makes and,
    since lane SV (plan P4-D476), `synthtwin validate` of a file past
    25.6 MiB, its bytes ten times over past `reading.GROUP_BYTES`).
    """
    from synthtwin import dialect, errors, reading

    reads = dialect.decoded

    def refusing(data: bytes, shown: str) -> "tuple[str, str, bool]":
        if data[:2] == b"\xff\xfe" or data[:2] == b"\xfe\xff":
            raise errors.ProfileError(errors.looks_like_utf16(shown))
        return reads(data, shown)

    monkeypatch.setattr(dialect, "decoded", refusing)
    facts = reading._file_facts

    def refusing_facts(table_path: pathlib.Path, shown: str, encoding: str) -> object:
        if pathlib.Path(table_path).read_bytes()[:2] in (b"\xff\xfe", b"\xfe\xff"):
            raise errors.ProfileError(errors.looks_like_utf16(shown))
        return facts(table_path, shown, encoding)

    monkeypatch.setattr(reading, "_file_facts", refusing_facts)


def _outcome(node: str, folder: pathlib.Path) -> str:
    """Run one pinned node in this process and say whether it passed."""
    import importlib

    where, name = kpi_rules.split_node(node)
    module = importlib.import_module(
        where.replace("/", ".").removesuffix(".py")
    )
    folder.mkdir(parents=True, exist_ok=True)
    try:
        getattr(module, name)(folder)
    except BaseException:
        return "failed"
    return "passed"


def test_the_exporter_kpi_goes_red_when_utf16_support_is_withdrawn(
    tmp_path: pathlib.Path, monkeypatch: "pytest.MonkeyPatch"
) -> None:
    """The KPI measures every shape it names, UTF-16 included.

    Withdrawing UTF-16 decoding must fail a node K-2B-31 pins, and the
    judging function must then call the entry a drop. The four nodes
    that stood here before the review are run under the same withdrawal
    and still pass, which is why the entry was green over it.
    """
    entry = ENTRIES["K-2B-31"]
    assert _UTF16_NODE in entry["nodes"]
    for node in _NODES_BEFORE:
        assert node in entry["nodes"]
    _without_utf16(monkeypatch)
    assert _outcome(_UTF16_NODE, tmp_path / "utf16") == "failed"
    for node in _NODES_BEFORE:
        assert _outcome(node, tmp_path / kpi_rules.split_node(node)[1]) == (
            "passed"
        ), node
    failing = {"pinned_nodes_failing": 1}
    assert kpi_rules.judge(entry, failing).is_drop


# -- and the 28 shapes that were named but not pinned (repair pass 2026-09-19) --
#
# Pinning ten of the 38 narrowed the hole rather than closing it: the
# rule still read "exit 0/0 on EVERY shape" while 28 shapes had no pin.
# **Measured** on the ten-node entry: withdrawing the DOS end-of-file
# mark -- refusing any file holding 0x1A, one of the 38 shapes, with a
# node of its own -- failed that node and left `pinned_nodes_failing`
# at 0 and `judge` at PASS, is_drop False. So the pin set is now the
# file's own measured set: every node that asks `_held` is pinned, the
# floor counts them all, and the two tests below hold the list equal to
# the file and measure the DOS withdrawal that used to pass.


_HELD = "_held("


def _shapes_the_file_measures() -> "list[str]":
    """Every node of the exporter file that asks `_held` of its twin.

    That question -- the twin's form and encoding against the source's,
    and `validate` at exit 0 on both files -- IS K-2B-31's rule, so the
    set of nodes asking it is the set of shapes the rule covers. Read
    out of the file's own source rather than listed here, so a shape
    added to the file with no pin behind it turns this red.
    """
    source = (
        kpi_rules.REPO_ROOT / "tests" / "test_file_dialect_round_trip.py"
    ).read_text(encoding="utf-8")
    found: "list[str]" = []
    name = ""
    body = ""
    for line in source.split("\n") + ["def test_end_of_file("]:
        if line.startswith("def test_"):
            if name != "" and _HELD in body:
                found += [name]
            name = line[4:].partition("(")[0]
            body = ""
        body = body + line + "\n"
    return found


def test_every_exporter_shape_the_file_measures_is_pinned() -> None:
    """The pin set IS the measured set: 38 shapes, 38 nodes, one each.

    Stated as well as measured, so a shape the file round-trips with no
    pin behind it is seen -- which is what let the DOS end-of-file mark
    be withdrawn under a green entry. The entry's collection floor
    counts one case per pinned node.
    """
    entry = ENTRIES["K-2B-31"]
    measured = [_EXPORTER + shape for shape in _shapes_the_file_measures()]
    assert len(measured) == 38, len(measured)
    assert sorted(entry["nodes"]) == sorted(measured)
    assert len(set(entry["nodes"])) == len(entry["nodes"]) == 38
    # 39 cases, not 38: `test_a_double_spaced_export` is parametrized
    # twice, and the floor counts CASES, so a parametrize list that
    # shrinks is seen as well as a node that disappears.
    assert entry["nodes_min_collected"] == 39
    # The ten the review of 2026-09-18 pinned are still among them, and
    # so is the shape the repair pass withdrew.
    for shape in (
        "test_excel_csv_utf8_on_windows",
        "test_european_excel_semicolon_with_a_separator_line",
        "test_excel_unicode_text",
        "test_old_macintosh_excel_writes_carriage_returns",
        "test_r_write_csv_with_row_names",
        "test_pandas_to_csv_with_its_index",
        "test_sas_padded_latin1_export",
        "test_redcap_export_sorted_by_record_id",
        "test_qualtrics_metadata_rows",
        "test_line_endings_that_change_kind_past_the_cap",
        "test_a_dos_end_of_file_mark_and_mixed_endings",
    ):
        assert _EXPORTER + shape in entry["nodes"], shape
    assert kpi_rules.integrity_problems(LEDGER) == []


def test_the_exporter_kpi_goes_red_when_the_dos_mark_is_withdrawn(
    tmp_path: pathlib.Path, monkeypatch: "pytest.MonkeyPatch"
) -> None:
    """A shape that was named but not pinned, measured the same way.

    Refusing every file that holds a DOS end-of-file mark withdraws one
    of the 38 shapes and nothing else. Its own node fails; under the
    ten-node pin set the four that stood here before it all passed and
    the entry stayed green, so the node is pinned now and the judging
    function calls the entry a drop.
    """
    from synthtwin import dialect, errors

    entry = ENTRIES["K-2B-31"]
    node = _EXPORTER + "test_a_dos_end_of_file_mark_and_mixed_endings"
    assert node in entry["nodes"]
    reads = dialect.decoded

    def refusing(data: bytes, shown: str) -> "tuple[str, str, bool]":
        for byte in data:
            if byte == 26:
                raise errors.ProfileError(
                    errors.unreadable_as_csv(
                        shown, "a DOS end-of-file mark"
                    )
                )
        return reads(data, shown)

    monkeypatch.setattr(dialect, "decoded", refusing)
    # ...and read a line at a time, as `synthtwin profile` reads it and, since
    # lane SV (plan P4-D476), `synthtwin validate` reads a file past 25.6 MiB,
    # its bytes ten times over past `reading.GROUP_BYTES` (`reading._file_facts`).
    from synthtwin import reading

    facts = reading._file_facts

    def refusing_facts(table_path: pathlib.Path, shown: str, encoding: str) -> object:
        if b"\x1a" in pathlib.Path(table_path).read_bytes():
            raise errors.ProfileError(errors.unreadable_as_csv(shown, "a DOS end-of-file mark"))
        return facts(table_path, shown, encoding)

    monkeypatch.setattr(reading, "_file_facts", refusing_facts)
    assert _outcome(node, tmp_path / "dos") == "failed"
    for older in _NODES_BEFORE:
        assert _outcome(
            older, tmp_path / kpi_rules.split_node(older)[1]
        ) == "passed", older
    assert kpi_rules.judge(entry, {"pinned_nodes_failing": 1}).is_drop


# -- a KPI is never lost to a missing development convenience -----------

# The cross-check reader (`tests/crosscheck.py`) wraps openpyxl, which
# is TEST-ONLY and absent from CI's `minimums` cell. Three of its entry
# points never skip -- `present`, which answers whether the reader is
# here; `read_excel_present`, the workbook read for a caller that has
# already asked; and `part_not_measured`, which reports at the end --
# and a KPI test may use only those: a headline that skips is a
# headline nobody measured.
CROSSCHECK_ASKS_THAT_NEVER_SKIP = frozenset(
    {"present", "read_excel_present", "part_not_measured"}
)


def _crosscheck_calls(path: pathlib.Path) -> "list[tuple[str, str, int]]":
    """(function, crosscheck entry point, line) for each ask in a file."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.FunctionDef):
            continue
        for inner in ast.walk(node):
            if (
                isinstance(inner, ast.Call)
                and isinstance(inner.func, ast.Attribute)
                and isinstance(inner.func.value, ast.Name)
                and inner.func.value.id == "crosscheck"
            ):
                found.append((node.name, inner.func.attr, inner.lineno))
    return found


def _kpi_call_lines(path: pathlib.Path, function: str) -> "list[int]":
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == function:
            return [
                inner.lineno
                for inner in ast.walk(node)
                if isinstance(inner, ast.Call)
                and isinstance(inner.func, ast.Name)
                and inner.func.id == "_kpi"
            ]
    raise AssertionError(f"{function} is not defined in {path.name}")


def test_no_workbook_read_in_the_suite_goes_around_the_cross_check_reader() -> None:
    """LANE E0A'S FIRST REVIEW (skeptic 1, item 1; Codex, item 8), and the guard it widened.

    The health data zoo (`tests/health_zoo.py`), which K-HZ-01 and
    K-HZ-02 run, read its survey workbook with `pandas.read_excel`
    directly, so CI's `minimums` cell, which has no openpyxl, would have
    failed four cases and the two KPIs rather than skipping one part.
    The guard below only read `tests/test_kpi_ledger.py`, so it could
    not see a helper module a KPI test calls. So: no file of the suite
    but `tests/crosscheck.py` calls `read_excel` on anything but
    `crosscheck`, and the zoo asks the cross-check reader only in the
    ways that never skip.
    """
    tests = kpi_rules.REPO_ROOT / "tests"
    direct = []
    for path in sorted(tests.glob("*.py")):
        text = path.read_text(encoding="utf-8")
        if path.name == "crosscheck.py" or "read_excel(" not in text:
            continue
        for node in ast.walk(ast.parse(text)):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr == "read_excel"
                and not (isinstance(node.func.value, ast.Name) and node.func.value.id == "crosscheck")
            ):
                direct += [f"{path.name}:{node.lineno}"]
    assert not direct, (
        f"a workbook read goes around tests/crosscheck.py: {direct}; pandas opens an "
        ".xlsx through openpyxl, which CI's minimums cell lacks"
    )
    asks = _crosscheck_calls(tests / "health_zoo.py")
    assert asks, "the zoo reads its workbook through the cross-check reader"
    skipping = [f"{function}: {name}" for function, name, _line in asks if name not in CROSSCHECK_ASKS_THAT_NEVER_SKIP]
    assert not skipping, f"the zoo, which KPI tests run, would skip them: {skipping}"


def test_no_kpi_test_can_be_skipped_by_the_absent_cross_check_reader() -> None:
    """THE REVIEW OF 2026-09-21, and the one thing it must not repeat.

    `test_k_2b_46` carries the headline "code runs unchanged", which is
    the owner's first-stated goal. Half of it is `pandas.read_csv` over
    the every-role table and needs no second reader at all. The ask for
    the cross-check reader sat INSIDE the eight-shapes loop, which
    yields `csv, xlsx` per family, so where openpyxl was absent the
    skip fired on the second run, the CSV key was computed and thrown
    away, and `_kpi` -- the only assertion in the test -- was never
    reached. A dtype regression in that half was RED locally and a
    green skip on `minimums`.

    A skip is the right answer for a test that is nothing but a
    cross-check. It is never the right answer for a KPI test, which is
    why this file may only ask in the two ways that do not skip:
    `crosscheck.present()` to decide, and `crosscheck.part_not_measured()`
    to report -- and that report must come AFTER the entry has been
    recorded and judged on what could be measured.
    """
    path = kpi_rules.REPO_ROOT / kpi_rules.LEDGER_TEST_FILE
    asks = _crosscheck_calls(path)
    skipping = [
        f"{function} asks crosscheck.{name} at line {line}"
        for function, name, line in asks
        if name not in CROSSCHECK_ASKS_THAT_NEVER_SKIP
    ]
    assert not skipping, (
        "a KPI test would skip where the cross-check reader is absent, "
        f"measuring nothing: {skipping}. Ask with crosscheck.present(), "
        "measure every key that does not need the reader, record and judge "
        "them, and report the rest with crosscheck.part_not_measured()."
    )
    for function, name, line in asks:
        if name != "part_not_measured":
            continue
        recorded = [at for at in _kpi_call_lines(path, function) if at < line]
        assert recorded, (
            f"{function} reports an unmeasured part at line {line} without "
            "having recorded the entry first, so nothing of it is judged. "
            "part_not_measured is the LAST statement of such a test, not a "
            "way out of it."
        )
