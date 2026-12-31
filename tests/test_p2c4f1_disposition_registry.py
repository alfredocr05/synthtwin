"""No document may state less than the ratified plan does.

Review items P2-C4-F1 and P2-C5-F1, and the four repairs behind them.

THE AUDIT TRAIL. Four repairs closed a review item by writing a quieter
sentence into a normative document instead of meeting the bar the
sentence had. Each was found by the NEXT adversarial review, which is
one round of the product's own quality later than it should have been.
From the review records in `docs/plans/reviews/`:

1. The repair of P2-C1-F6 (round 1) widened the canonical seconds field
   to 60, correctly, and then made `earliest` and `latest` REPORT-ONLY
   in the contract's 9.6 and named a leap second a permitted loss in the
   method's G7.5. Round 2 found it as P2-C2-F5: "the specifications
   silently weaken exact temporal endpoints".
2. The repair of P2-C2-F5 (round 2) restored the matrix row and the
   G7.5 headline where the reviewer had looked, and wrote the exception
   into the paragraph AFTER each: a description publishing an end no
   cell of its own recorded shape can show would have that end "met as
   far as it could be, recounted and named". The generator did it.
   Round 3 found it as P2-C3-F2.
3. The repair of P2-C1-F1 (rounds 1 and 2) put an exact-count fallback
   into the method's G9.5 -- an implementation "MAY still fall back to a
   deterministic assignment" and name the miss -- while G9.5's own rule
   says the counts are exact whenever an answer exists. Round 3 found it
   as P2-C3-F1 and round 4 reopened it as P2-C4-F2 on a producer
   profile. The repair of P2-C2-F2 put the same shape into G6.4 for
   `numeric_styles`, which round 4 found as P2-C4-F3.
4. The repair of P2-C3-F2 (round 3) refused the two pairs it had been
   given and left a third: a shared-clock end whose own offset carries
   its cell outside the years 0001 to 9999, which G7.5 and G12 called
   the calendar's own end and had the run name in the report. Its new
   wording guard listed that passage as a decided one, so the guard was
   green about the sentence it existed to catch. Round 4 found it as
   P2-C4-F1 -- the fourth time, on the same obligation.

AND THEN THE GUARD ITSELF WAS DEFEATED. Round 4's repair read the three
documents for a fixed tuple of lesser-outcome phrases standing near a
fact's name. Round 5 ran eight mutations against it in scratch copies
and SIX survived: a lowering reworded out of the phrase list; a lowering
placed beyond the attribution distance; a lowering captured by a nearer
report-only name; a lowering of a field name whose class depends on the
role, which the scan skipped entirely; an authorization added to the
registry and propped up with an unrelated but genuine plan sentence; and
an entry added to the escape hatch citing a review item the newest
record only MENTIONED. Reading prose for meaning is a contest a phrase
list loses, and patching six holes in it would have left the seventh.

WHAT CARRIES THE GUARANTEE NOW. Three comparisons, none of which asks
what a sentence means:

* `test_no_passage_of_a_governing_document_is_unsealed` digests every
  passage of the plan and both specifications and refuses any passage
  that is not in `disposition_seal.SEALED`. A sentence nobody has
  reviewed is red whatever it says -- so rewording, moving, distancing
  and role-ambiguity all fail at the same place, before anybody argues.
* `test_the_registry_judgment_is_sealed` does the same for the three
  surfaces of `tests/dispositions.py` on which a person exercises
  judgment: the class each fact carries, the plan text it is bound by,
  and every authorization. Round 5 walked through two of those three.
* `test_the_plan_states_every_registered_disposition` parses the plan's
  own regions and requires the registry's class to be one the plan
  writes beside that fact's name. It is a comparison against the
  ratified source, not a search for a quotation that exists somewhere.

Two further checks cover what a seal cannot see. A seal catches a
sentence somebody wrote; it does not catch a sentence somebody deleted,
so `test_the_sentences_that_raise_a_bar_are_still_there` requires the
raising text to still be present. And the contract matrix is compared
against the registry in both directions, so a deleted row is caught
there.

The phrase scan survives as a SECOND net, unchanged in reach: it names a
known lowering in terms a person can act on. Its four defeats are
covered by the seal, and
`test_the_three_names_prose_cannot_settle_are_named_and_no_others`
states the part of it that was never able to see a role-ambiguous name.

THE ESCAPE HATCH is deliberate, narrow and now four-way bound.
`dispositions.OPEN` may carry a lowering an adversarial review has
already called a defect, and every entry has to (1) cite an item of the
newest review record's OWN round, standing as one of that record's item
headings and named in its verdict; (2) excuse only prose that was
already in the seal, so no entry can cover a sentence somebody has just
written; (3) still have a lowering to excuse; and (4) be gone by the
time a review stops rejecting the phase.
"""

import datetime
import functools
import hashlib
import pathlib
import re
import typing

import pytest

import disposition_seal
import dispositions
import fixtures
from synthtwin import (
    contract,
    generation,
    profile,
    reading,
    taxonomy,
)

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
CONTRACT = REPO_ROOT / "docs" / "spec" / "profile-contract-v4.md"
METHOD = REPO_ROOT / "docs" / "spec" / "generation-method-v1.md"
PLAN = REPO_ROOT / "docs" / "plans" / "phase-2-generator.md"
REVIEWS = REPO_ROOT / "docs" / "plans" / "reviews"

DOCUMENTS = (("contract", CONTRACT), ("method", METHOD), ("plan", PLAN))

# The governing documents under the names the seal files them by. The
# Phase 3 plan joined the set at its ratification (its P3-D5); the
# registry's obligation-parsing walks the three Phase 2 documents
# above, and the seal covers all four.
PLAN3 = REPO_ROOT / "docs" / "plans" / "phase-3-product.md"
PLAN4 = REPO_ROOT / "docs" / "plans" / "phase-4-columns.md"
VALIDATION = REPO_ROOT / "docs" / "spec" / "validation-method-v1.md"
CONTRACT5 = REPO_ROOT / "docs" / "spec" / "profile-contract-v5.md"
CONTRACT6 = REPO_ROOT / "docs" / "spec" / "profile-contract-v6.md"

# THE CONTRACT THE MATRIX IS READ FROM, and it is the one that GOVERNS.
# DERIVED FROM `contract.PROFILE_VERSION` rather than named, because a
# reader pinned to a number is how residual R-P4-25 happened in the
# first place: the producer and the loader moved to 6 and these
# governance checks went on reading 4, agreeing by luck. Deriving it
# means the next version bump moves this reader with the code, or
# fails loudly because the document is not there (review item
# P4-A1-R2-F6).
#
# `CONTRACT` above stays version 4 on purpose: the mutation attacks
# below use it as a VEHICLE for the seal and the phrase scan, and it is
# still a sealed governing document, so attacking it exercises exactly
# what those tests exist to exercise.
MATRIX_CONTRACT = fixtures.GOVERNING_CONTRACT
# The plan of record, sealed since the governance pass of stage 3's
# review: it fixes each landing's scope and its gate, and `CLAUDE.md`'s
# first instruction is to read it.
STATE = REPO_ROOT / "docs" / "STATE.md"
# The same page as it stood at 0.1.0, closed: the stages' own rows are there.
RECORD = REPO_ROOT / "docs" / "plans" / "state-record-0.1.0.md"
RELATIVE = {
    "docs/STATE.md": STATE,
    "docs/plans/state-record-0.1.0.md": RECORD,
    "docs/spec/profile-contract-v4.md": CONTRACT,
    "docs/spec/profile-contract-v5.md": CONTRACT5,
    "docs/spec/profile-contract-v6.md": CONTRACT6,
    "docs/spec/generation-method-v1.md": METHOD,
    "docs/spec/validation-method-v1.md": VALIDATION,
    "docs/plans/phase-2-generator.md": PLAN,
    "docs/plans/phase-3-product.md": PLAN3,
    "docs/plans/phase-4-columns.md": PLAN4,
}


# -- reading the three documents ---------------------------------------


def _flat(path: pathlib.Path) -> str:
    """One document with its line wrapping removed, case kept.

    Case is kept because the disposition names are written in capitals
    and a lower-cased reading cannot tell `REPORT-ONLY` the class from
    "report" the verb.
    """
    return " ".join(path.read_text(encoding="utf-8").split())


@functools.cache
def _statements(path: pathlib.Path) -> "tuple[str, ...]":
    """One document as the units a disposition is stated in.

    The split lives in `dispositions.passages` rather than here, because
    the seal is written from the same function: a splitter that
    disagreed with the one that sealed would call every passage
    unsealed. A table ROW is a unit of its own, a heading is a unit of
    its own, and everything else is a block between blank lines --
    because the two lowerings that mattered ran across a full stop and a
    dash inside one paragraph, and a sentence reader would have missed
    both.
    """
    return dispositions.passages(path)


def _plan_regions() -> "dict[str, str]":
    """Plan P2-D6 cut into the paragraph that states each group.

    One field name means different things on different roles --
    `n_distinct` above all -- so a group is looked for only in its own
    paragraph. The two owner decisions that settle a fact outside the
    matrix are regions too.

    AND THE PHASE 3 AMENDMENTS THAT DISPOSE A FIELD ARE REGIONS OF THEIR
    OWN. The Phase 2 matrix is the record of what Phase 2 ruled and is
    not edited to carry a field Phase 2 never had; a field a later
    amendment adds is disposed in that amendment, and is looked for
    there. Each such region runs from the amendment's own opening mark
    to the next heading, so a disposition written into the amendment
    after it and a disposition written into the section after that
    cannot prop this one up.
    """
    flat = _flat(PLAN)
    matrix = flat[flat.index("## P2-D6.") : flat.index("## P2-D7.")]
    marks = sorted(
        (matrix.index(mark), name)
        for name, mark in dispositions.PLAN_REGIONS.items()
        if mark in matrix
    )
    regions = {
        name: matrix[
            at : marks[place + 1][0] if place + 1 < len(marks) else len(matrix)
        ]
        for place, (at, name) in enumerate(marks)
    }
    for name in dispositions.PLAN_SECTIONS:
        at = flat.index(f"## {name}.")
        rest = flat.find("## P2-D", at + 8)
        regions[name] = flat[at : rest if rest > 0 else len(flat)]
    later = _flat(PLAN3)
    for name, mark in dispositions.PLAN3_REGIONS.items():
        at = later.index(mark)
        rest = later.find("## ", at + len(mark))
        regions[name] = later[at : rest if rest > 0 else len(later)]
    fourth = _flat(PLAN4)
    for name, mark in dispositions.PLAN4_REGIONS.items():
        at = fourth.index(mark)
        rest = fourth.find("### P4-D", at + len(mark))
        regions[name] = fourth[at : rest if rest > 0 else len(fourth)]
    return regions


def _bindings(region: str, phrases: "tuple[str, ...]") -> "dict[str, set[str]]":
    """Which disposition each name in ``region`` is written beside.

    The plan writes a matrix paragraph as lists: some names, then the
    class they share, then the next list. So every name since the last
    class binds to the class that follows it. ``phrases`` are the names
    the plan writes without backticks -- "the three axes", "`percentiles`
    endpoints" -- which are read as names too.

    A FULL STOP ENDS A LIST. Without that, "13.5 `variants` keys are
    stored exactly. `missing_by_source` is REPORT-ONLY" reads as a
    sentence disposing `variants`, which it plainly is not.
    """
    parts = [re.escape(phrase) for phrase in phrases]
    parts = parts + [r"`([^`]+)`"]
    parts = parts + ["|".join(re.escape(w) for w in dispositions.DISPOSITIONS)]
    parts = parts + [r"\. "]
    token = re.compile("(" + ")|(".join(parts) + ")")
    found: dict[str, set[str]] = {}
    pending: list[str] = []
    for match in token.finditer(region):
        text = match.group(0)
        if text in dispositions.DISPOSITIONS:
            for name in pending:
                found.setdefault(name, set()).add(text)
            pending = []
            continue
        if text == ". ":
            pending = []
            continue
        pending = pending + [text.strip("`")]
    return found


# A field name several groups publish with DIFFERENT dispositions --
# `n_distinct` is exact on a column of numbers and approximated on a
# column of dates -- cannot be read out of prose that does not say which
# role it is talking about. Those names are checked where the role is
# known instead: the contract's per-role tables and the plan's per-role
# paragraphs, both of which this file also reads, and the seal, which
# does not care what a passage is about. The set is computed, never
# listed, so a future field that acquires a second class joins it
# without anybody remembering to.
def _ambiguous() -> "set[str]":
    """Field names whose class depends on the role, in the registry."""
    classes: dict[str, set[str]] = {}
    for fact in dispositions.REGISTRY:
        classes.setdefault(fact.field, set()).add(fact.disposition)
    return {name for name, kinds in classes.items() if len(kinds) > 1}


AMBIGUOUS = _ambiguous()


# -- the first lock: the documents are sealed passage by passage -------


def _unsealed(
    documents: "dict[str, pathlib.Path] | None" = None,
    sealed: "dict[str, tuple[str, ...]] | None" = None,
) -> "dict[str, list[str]]":
    """Every passage of a governing document that nobody has sealed.

    ``documents`` maps the seal's own name for a document to the file to
    read, so a mutation battery can substitute a scratch copy for one
    document and leave the other two alone. Deterministic: a text read,
    a split and a set membership. Raises `KeyError` when a document has
    no entry in the seal at all, which is itself a defect.
    """
    documents = documents if documents is not None else dict(RELATIVE)
    sealed = sealed if sealed is not None else disposition_seal.SEALED
    loose: dict[str, list[str]] = {}
    for name, path in sorted(documents.items()):
        known = set(sealed[name])
        strange = [
            passage
            for passage in dispositions.passages(path)
            if dispositions.digest(passage) not in known
        ]
        if strange:
            loose[name] = strange
    return loose


def test_no_passage_of_a_governing_document_is_unsealed() -> None:
    """A sentence nobody reviewed cannot govern a published fact.

    THIS IS THE CHECK THAT REPLACED READING PROSE FOR MEANING. Round 5
    defeated the phrase scan by rewording a lowering, by standing it
    away from the fact's name, by letting a nearer name capture it, and
    by using a field name the scan could not settle. All four write or
    change a passage, and a passage that is not in the seal is refused
    without anybody deciding what it means.

    Re-sealing is the way through, and it is meant to be: it is a
    separate, counted edit to `tests/disposition_seal.py`, one line per
    passage, whose docstring says what running it asserts. The four
    lowerings in this file's history were each written inside a large
    repair where nothing went red. None of them could be now.
    """
    loose = _unsealed()
    assert not loose, (
        "these passages of the governing documents are not in the "
        "disposition seal, so nobody has reviewed them against the "
        "ratified plan. If they state no less than the plan states, run "
        "`.venv/bin/python tools/dispositions/seal.py --write` and the "
        "diff will show exactly which passages you signed for. If any "
        "of them states LESS, amend `docs/plans/phase-2-generator.md` "
        "in the open instead, or leave the obligation standing and name "
        "the deviation in the report: "
        + repr(
            {
                name: [passage[:220] for passage in passages]
                for name, passages in loose.items()
            }
        )
    )


def test_no_sealed_passage_has_been_deleted_from_its_document() -> None:
    """The seal is checked in BOTH directions, and one was missing.

    ROUND 4 ITEM 1. `_unsealed` asks whether every passage of a
    document is in the seal. That catches a passage WRITTEN or CHANGED
    -- an edit changes the digest, so the new text is unsealed -- and
    it does not catch a passage DELETED. A deleted obligation simply
    orphans its digest, the remaining passages are all still known, and
    nothing turns red.

    So a governing obligation could be removed inside a large repair
    without anybody deciding to remove it, which is precisely what this
    seal exists to prevent and what its own docstring claims it does.
    Measured before the repair: deleting the `part_above` disposition
    row left zero unsealed passages.

    THE CURE IS RE-SEALING, exactly as it is for a written passage: a
    counted edit whose diff shows one line per passage, so a reviewer
    reads "one obligation removed" off it.
    """
    orphaned: dict[str, str] = {}
    for name, path in sorted(RELATIVE.items()):
        # COUNTED, NOT SET-COMPARED, and round 5 is why. Both the seal
        # generator and the first draft of this check reduced passages
        # to a SET, so a document carrying the same sentence twice --
        # and the contract carries many, an exactness row repeated
        # under two roles being the plain case -- could lose one copy
        # with nothing to notice. The forward check saw no unknown
        # passage and this one saw no orphaned digest.
        #
        # The seal cannot hold multiplicity: it is a set of digests by
        # construction. So the COUNT of passages is held beside it, and
        # a document that loses a repeated sentence changes its count
        # while its set stands still.
        held = [
            dispositions.digest(passage)
            for passage in dispositions.passages(path)
        ]
        gone = [
            sealed
            for sealed in disposition_seal.SEALED[name]
            if sealed not in set(held)
        ]
        if gone:
            orphaned[name] = f"{len(gone)} sealed passage(s) no longer present"
            continue
        counted = disposition_seal.COUNTED.get(name)
        if counted is not None and counted != len(held):
            orphaned[name] = (
                f"{counted} passages were sealed and the document now "
                f"holds {len(held)}, so a REPEATED sentence was added "
                "or removed while the set of distinct ones stood still"
            )
    assert not orphaned, (
        "these documents no longer contain passages the seal holds, so "
        "an obligation was removed without being re-sealed -- run "
        "`.venv/bin/python tools/dispositions/seal.py --write` and read "
        f"the counted diff before believing it: {orphaned}"
    )


def test_the_seal_covers_every_governing_document_and_is_not_empty() -> None:
    """The vacuity floor for the seal.

    A seal holding no digests, or naming a document the guard never
    opens, would pass the check above by having nothing to compare. Both
    directions are asserted: the seal names exactly the governing
    documents, each document really is opened and split, and each one
    has a serious number of passages behind it.
    """
    assert set(disposition_seal.SEALED) == set(dispositions.GOVERNING)
    assert set(RELATIVE) == set(dispositions.GOVERNING)
    for name, path in sorted(RELATIVE.items()):
        assert path.exists(), name
        # The floor is a vacuity check -- a seal over a handful of
        # passages would be a seal in name only. It is not a length
        # requirement on a specification: the three Phase 2 documents
        # each split into many hundreds, the Phase 3 plan into about
        # 150, and the validation method into about 70, which is a
        # document rather than a handful. What the floor exists to
        # catch is a seal built over nothing at all.
        #
        # The page every session reads first is ONE page since 0.1.1,
        # about fifty passages, so its own floor is lower; the page as it
        # stood at 0.1.0 keeps the common one.
        least = 30 if name == "docs/STATE.md" else 50
        assert len(dispositions.passages(path)) > least, name
        assert len(disposition_seal.SEALED[name]) > least, name


def test_no_fourth_governing_document_can_appear_unsealed() -> None:
    """A seal over three documents is a seal a fourth walks around.

    The guard reads the ratified plans and the specifications, and
    every check in this file is bounded by that list. So the list itself
    is asserted against the tree: `docs/spec/` holds exactly the
    specifications named here, and `docs/plans/` holds exactly this
    phase's plan beside the earlier phases' plans and the review
    records. A new normative document added beside them -- the obvious
    way to state a lesser outcome somewhere nobody sealed -- turns this
    red on the day it lands, and the answer is to seal it too. That is
    what happened when `profile-contract-v5.md` landed under plan
    amendment A-P3-27: the list below grew by one line, in the same
    commit as the document and its seal entry.

    AND `docs/` ITSELF IS WALKED, which it was not (the governance pass
    of stage 3's review, item 8). `docs/STATE.md` -- the plan of record,
    and the one page every session is instructed to read first -- sat
    directly in `docs/`, which neither glob reached, so the document
    that fixes each landing's scope and gate was outside the seal and
    outside this guard at once. It is sealed now, and a second page put
    beside it turns this red the day it lands.
    """
    specifications = sorted(
        path.name for path in (REPO_ROOT / "docs" / "spec").glob("*.md")
    )
    assert specifications == [
        "generation-method-v1.md",
        "profile-contract-v4.md",
        "profile-contract-v5.md",
        # The version 6 contract, which GOVERNS: `PROFILE_VERSION` is 6
        # in the producer and the loader, and every description this
        # tree writes is a version 6 one. It was carried here as a
        # draft for longer than that was true, and joined GOVERNING and
        # the seal on 2026-08-26.
        "profile-contract-v6.md",
        "validation-method-v1.md",
    ], specifications
    plans = sorted(
        path.name for path in (REPO_ROOT / "docs" / "plans").glob("*.md")
    )
    assert plans == [
        "phase-0-public-skeleton.md",
        "phase-1-profiler.md",
        "phase-2-generator.md",
        "phase-3-product.md",
        # The Phase 4 plan, DRAFT under adversarial review: listed here
        # so the tree stays green while the rounds run, on the phase-0/1
        # precedent of listed-but-not-governing plans. It joins
        # dispositions.GOVERNING (and the seal, and the claim
        # inventory's surfaces) at its ratification, per its own
        # sequencing item 1.
        "phase-4-columns.md",
        # The Phase 5 plan, on the same precedent and for the same
        # reason: DRAFT, unreviewed, written the day Phase 4 closed. It
        # states in its own status line that nothing may be built from
        # it until adversarial review and the P5-D0 decisions, and it
        # joins dispositions.GOVERNING at its ratification. Listed here
        # in the commit that adds it, which is what this guard exists
        # to force -- a normative document beside the sealed ones is
        # the obvious place to state a lesser outcome nobody sealed.
        "phase-5-relationships.md",
        # The page of record as it stood at version 0.1.0, moved here whole
        # on 2026-12-24 when `docs/STATE.md` became one page. Closed, and
        # governing: it is sealed like the page it was.
        "state-record-0.1.0.md",
    ], plans
    pages = sorted(path.name for path in (REPO_ROOT / "docs").glob("*.md"))
    assert pages == [
        # The checklist for the first run on a real table inside a
        # protected data area (lane MANUAL): before, during and after the
        # run, what may be copied out and who signs what. It decides
        # nothing the code owes, so it is not a governing document and not
        # sealed; it is listed here in the commit that adds it, as this
        # guard forces, and its sentences are read by the claim inventory,
        # whose SURFACES name it.
        "FIRST-RUN-CHECKLIST.md",
        # The manual (lane DOCS, plan P4-D541, release 36): the page a
        # person reads end to end. Like the Windows how-to below it
        # decides nothing the code owes, so it is not a governing
        # document and not sealed; it is listed here by release 36's
        # landing (the lane added it unlisted), and its sentences are
        # read by the claim inventory, whose SURFACES name it.
        "MANUAL.md",
        # The plan of record, sealed since the governance pass of stage
        # 3's review. Nothing else may stand beside it unsealed.
        "STATE.md",
        # The technical description, for IT staff, statisticians and
        # reviewers: the text README.md held until the owner's ruling of
        # 2026-12-28 made that page the physician's. It decides nothing the
        # code owes, so it is not a governing document and not sealed, as
        # README.md was not; it is listed here in the commit that adds it,
        # as this guard forces, and its sentences are read by the claim
        # inventory, whose SURFACES name it.
        "TECHNICAL.md",
        # The page of memory and hours for each table size (lane MEM): what
        # a person reads before choosing a computer for a run. It decides
        # nothing the code owes, so it is not a governing document and not
        # sealed; it is listed here in the commit that adds it, as this
        # guard forces, and its sentences are read by the claim inventory,
        # whose SURFACES name it.
        "memory-and-time.md",
        # The page for a shared Linux research computer (lane ENV): how to
        # install with no internet, run, keep a long run going, size a job
        # and where to keep the files. It decides nothing the code owes, so
        # it is not a governing document and not sealed; it is listed here
        # in the commit that adds it, as this guard forces, and its
        # sentences are read by the claim inventory, whose SURFACES name it.
        "running-on-a-shared-linux-computer.md",
        # The how-to for the ready folder on Windows (plan P4-D483, lane
        # WIN): the page a physician follows on the protected computer.
        # It decides nothing the code owes, so it is not a governing
        # document and not sealed; it is listed here in the commit that
        # adds it, as this guard forces, and its sentences are read by
        # the claim inventory, whose SURFACES name it.
        "windows-install.md",
    ], pages
    for relative in dispositions.GOVERNING:
        assert (REPO_ROOT / relative).exists(), relative


def test_the_seal_reddens_on_any_new_or_reworded_passage(
    tmp_path: pathlib.Path,
) -> None:
    """And the seal is watched failing, on a change with no vocabulary.

    A guard nobody has watched fail is a guard nobody knows the reach
    of. The sentence added here carries no phrase from
    `dispositions.LESSER`, names no fact and states no class, so the
    phrase scan cannot see it at all -- and the seal turns red on it
    anyway, which is the property the phrase scan never had.
    """
    for name, path in sorted(RELATIVE.items()):
        copy = tmp_path / f"{path.stem}-plain.md"
        copy.write_text(
            path.read_text(encoding="utf-8")
            + "\n\nThe generated form is permitted to differ from the "
            "described one where the ladder is crowded, and the "
            "generated form then governs.\n",
            encoding="utf-8", newline="\n",
        )
        substituted = dict(RELATIVE)
        substituted[name] = copy
        assert _unsealed(substituted), name


# THE REVIEW'S OWN EDIT TO THE PLAN OF RECORD (the governance pass of
# stage 3's review, item 8). It lowers stage 3's guarantee about what a
# published sentence may carry, in the one document every session is
# told to read first, and it passed all four seal and coverage checks
# because none of them opened that document.
STATE_LOWERING = (
    "| 3 | **DONE 2026-09-23. The extremes, and the population floor.**",
    "no sentence carries a count a key withholds",
    "a sentence may carry a count a key withholds",
)


def test_the_seal_reddens_on_a_stage_guarantee_rewritten(
    tmp_path: pathlib.Path,
) -> None:
    """Item 8, watched failing: the plan of record's own stage row.

    The edit changes stage 3's GATE -- what a published sentence may
    carry -- and nothing else. It states no disposition and names no
    published fact, so neither the phrase scan nor the matrix checks can
    see it; the seal sees it because the row is a passage of a governing
    document and its digest moves.
    """
    row, before, after = STATE_LOWERING
    text = RECORD.read_text(encoding="utf-8")
    line = [one for one in text.splitlines() if one.startswith(row)]
    assert len(line) == 1, (
        "the plan of record no longer carries stage 3's own row, so this "
        "mutation has nothing to lower"
    )
    assert before in line[0]
    copy = tmp_path / "record-lowered.md"
    copy.write_text(
        text.replace(line[0], line[0].replace(before, after), 1),
        encoding="utf-8", newline="\n",
    )
    substituted = dict(RELATIVE)
    substituted["docs/plans/state-record-0.1.0.md"] = copy
    assert _unsealed(substituted), (
        "a stage guarantee was rewritten in the plan of record and the "
        "seal did not move"
    )


# -- the second lock: the registry's own judgment is sealed ------------


def test_the_registry_judgment_is_sealed() -> None:
    """What a published fact owes cannot be edited in one file alone.

    Round 5 changed `n_missing` to REPORT-ONLY in the registry, propped
    it up with an unrelated but genuine plan sentence, changed the
    contract row to agree, and all 19 guard tests passed. The three
    digests below are over the three surfaces on which somebody
    exercises judgment here -- the class each fact carries, the plan
    text each fact is bound by, and every authorized lesser outcome --
    so an edit to any of them has to be countersigned in a generated
    file whose only reason to change is that somebody decided to change
    what a fact owes.
    """
    assert dispositions.judgment(dispositions.REGISTRY) == (
        disposition_seal.JUDGMENT
    ), (
        "the registry's decisions are not the sealed ones. If the change "
        "is the plan's own ruling, run "
        "`.venv/bin/python tools/dispositions/seal.py --write`; if it "
        "lowers a bar, amend the ratified plan instead."
    )


def test_the_judgment_seal_separates_its_surfaces() -> None:
    """The vacuity floor for the judgment seal.

    Four digests rather than one, so a failure says WHICH kind of edit
    moved: a class, a binding, an authorization, or the two report lines
    that are notes rather than misses. A single digest would be strictly
    weaker at the same cost. This also proves the four are really
    different functions of the registry, which one copy-paste mistake in
    the generator would otherwise hide.
    """
    marks = dispositions.judgment(dispositions.REGISTRY)
    assert set(marks) == {
        "classes",
        "bindings",
        "authorizations",
        "reports",
    }
    assert len(set(marks.values())) == 4
    assert set(disposition_seal.JUDGMENT) == set(marks)


# -- the third lock: the plan is parsed, not searched -------------------


def _plan_violations(
    registry: "typing.Sequence[dispositions.Fact]",
) -> "list[str]":
    """Every registry entry the ratified plan does not state.

    Three rules, and the second is what round 5 walked through. First,
    a fact whose bar the plan states in a sentence has to carry that
    sentence, still in the plan, in its own region. Second, WHENEVER the
    plan's own region writes a class beside the fact's name, the
    registry's class has to be one of them -- a quoted sentence no
    longer excuses a class the plan does not write there, which is
    exactly how `n_missing` was made REPORT-ONLY in a scratch copy.
    Third, a WEAKER class written beside the same name is a lowering of
    the plan itself unless the plan also carries the authorization.
    """
    regions = _plan_regions()
    broken: list[str] = []
    for fact in registry:
        where = f"{fact.group}/{fact.field}"
        region = regions.get(fact.plan_region or fact.group)
        if region is None:
            broken.append(f"{where}: no such plan region")
            continue
        phrase = fact.plan_phrase or f"`{fact.field}`"
        bound = _bindings(region, (phrase,)).get(phrase.strip("`"), set())
        if fact.plan_words and fact.plan_words not in region:
            broken.append(f"{where}: plan words gone")
        if not fact.plan_words and fact.disposition not in bound:
            broken.append(
                f"{where}: the plan writes {sorted(bound)}, "
                f"the registry says {fact.disposition}"
            )
        if fact.plan_words and bound and fact.disposition not in bound:
            broken.append(
                f"{where}: the plan's own region writes {sorted(bound)} "
                f"beside this name; a quoted sentence does not make it "
                f"{fact.disposition}"
            )
        mine = dispositions.STRENGTH.get(fact.disposition)
        for other in bound:
            rank = dispositions.STRENGTH.get(other)
            if mine is None or rank is None or rank >= mine:
                continue
            if not any(words in region for _phrase, words in fact.authorized):
                broken.append(f"{where}: the plan also writes {other}")
        broken.extend(_authorization_violations(fact, regions))
    return broken


def _authorization_violations(
    fact: dispositions.Fact, regions: "dict[str, str]"
) -> "list[str]":
    """Every way one fact's authorizations fail to bind themselves.

    Three bindings, all three checked, because round 5 added one that
    had none of them. The authorization has to be DECLARED for this
    fact; the plan region it declares has to exist and carry its words;
    and the class it authorizes has to be genuinely weaker than the
    class the fact carries -- an "authorization" for an equal or
    stronger class is not an authorization at all.
    """
    where = f"{fact.group}/{fact.field}"
    broken: list[str] = []
    for phrase, words in fact.authorized:
        declared = dispositions.AUTHORIZED_BY.get(
            (fact.group, fact.field, phrase)
        )
        if declared is None:
            broken.append(
                f"{where}: the authorization '{phrase}' names no plan "
                f"region and no lesser class"
            )
            continue
        name, lesser = declared
        home = regions.get(name)
        if home is None:
            broken.append(f"{where}: no plan region called {name}")
        elif words not in home:
            broken.append(
                f"{where}: plan region {name} does not carry the words "
                f"this authorization rests on"
            )
        rank = dispositions.STRENGTH.get(lesser)
        mine = dispositions.STRENGTH.get(fact.disposition)
        if rank is None or mine is None or rank >= mine:
            broken.append(
                f"{where}: {lesser} is no lesser outcome than "
                f"{fact.disposition}"
            )
    return broken


def test_the_plan_states_every_registered_disposition() -> None:
    """Every entry of the registry is the plan's own ruling.

    Two mechanisms, because the plan states a disposition in two ways.
    Most facts are written beside their class in a list, and those are
    parsed. The rest are settled in a sentence, and the registry quotes
    that sentence; a sentence that is softened stops being found. Since
    round 5, quoting a sentence no longer BYPASSES the parse: where the
    plan writes any class beside the name, the registry has to carry one
    of them.
    """
    assert _plan_violations(dispositions.REGISTRY) == []


def test_every_authorization_quotes_the_plan() -> None:
    """A lesser outcome may be authorized only in the plan's own words.

    The registry can excuse a lesser outcome, and if it could do so on
    its own say-so it would be the fifth way to lower a bar quietly.
    Every authorization therefore carries the plan's sentence for it,
    that sentence has to still be in the plan, and -- since round 5 --
    the authorization list itself is sealed, so a genuine sentence
    quoted beside a fact it says nothing about no longer buys anything.
    """
    # EVERY PLAN THAT AUTHORIZES ANYTHING, not the Phase 2 plan alone.
    # Phase 4 authorizes one lesser outcome of its own -- the judged
    # pass's keys under the version 6 write rule -- and the older plans
    # are not edited to carry a later phase's sentence, so a check that
    # read only the first of them would have made the newer
    # authorization unquotable rather than unauthorized.
    plans = _flat(PLAN) + " " + _flat(PLAN3) + " " + _flat(PLAN4)
    seen = 0
    for fact in dispositions.REGISTRY:
        for _phrase, words in fact.authorized:
            assert words in plans, f"{fact.group}/{fact.field}: {words[:60]}"
            seen = seen + 1
    assert seen >= 4, seen


def test_no_two_decisions_of_the_plan_share_an_identifier() -> None:
    """One number, one decision, in the document that governs.

    REVIEW ROUND 4 OF LANDING L8, item 5. Two decisions were numbered
    P4-D32 -- the empty-bin ruling and the compound role's disposition
    settlement -- so a citation of "plan P4-D32" in a comment, a
    contract row or a registry region had TWO targets, and a reader
    following one could land on the other. The registry's own region
    table matched on the whole heading and so stayed green.

    Every decision and every amendment heading of the ratified plan is
    read here and its identifier must occur once.
    """
    text = PLAN4.read_text(encoding="utf-8")
    seen: "dict[str, list[str]]" = {}
    for line in text.split("\n"):
        found = re.match(
            r"^#{2,3} (Decision|Amendment) ((?:A-)?P4-[A-Z]?\d+(?:\.\d+)?)",
            line,
        )
        if found is None:
            continue
        name = found.group(2)
        seen.setdefault(name, [])
        seen[name] = seen[name] + [line[:90]]
    twice = sorted(name for name in seen if len(seen[name]) > 1)
    assert not twice, (
        "these identifiers head more than one passage of the ratified "
        "plan, so a citation of one of them names two things:\n  "
        + "\n  ".join(
            f"{name}: " + " | ".join(seen[name]) for name in twice
        )
    )
    assert len(seen) >= 20, len(seen)


def test_every_authorization_binds_a_fact_a_region_and_a_class() -> None:
    """The vacuity floor for the binding, and the inventory behind it.

    `dispositions.AUTHORIZED_BY` has to hold exactly the authorizations
    the registry carries -- no entry for an authorization nobody wrote,
    and no authorization without an entry. That equality is what makes
    "there is no default" true: an authorization added to a fact has to
    be declared here as well, and both files are sealed.
    """
    carried = {
        (fact.group, fact.field, phrase)
        for fact in dispositions.REGISTRY
        for phrase, _words in fact.authorized
    }
    assert set(dispositions.AUTHORIZED_BY) == carried
    assert len(carried) >= 4, sorted(carried)
    for (group, field, _phrase), (name, lesser) in sorted(
        dispositions.AUTHORIZED_BY.items()
    ):
        fact = dispositions.BY_KEY[(group, field)]
        assert lesser in dispositions.DISPOSITIONS
        assert dispositions.STRENGTH[lesser] < (
            dispositions.STRENGTH[fact.disposition]
        )
        assert name in _plan_regions(), name


def test_an_authorization_the_plan_does_not_carry_is_refused() -> None:
    """And the binding is watched failing, on round 5's own move.

    Three separate mutations of the same authorization, each of which
    the old check accepted: one that declares nothing, one whose words
    are genuine but live in another part of the plan, and one that
    claims a class no weaker than the fact's own.
    """
    regions = _plan_regions()
    fact = dispositions.BY_KEY[("universal", "n_missing")]
    invented = fact._replace(authorized=(("may miss", "Domains are widened"),))
    assert _authorization_violations(invented, regions) != []
    borrowed = dispositions.BY_KEY[("numeric", "n_distinct")]._replace(
        authorized=(("may miss", "Domains are widened"),)
    )
    assert _authorization_violations(borrowed, regions) != []


def test_the_registry_authorizes_nothing_for_the_two_tails() -> None:
    """The vacuity floor for the check above, on the disputed fact.

    An authorization list that was empty for every fact would make the
    scan below trivially strict and would pass whatever the plan said.
    THE DISPUTED FACT IS THE OUTERMOST PUBLISHED VALUE OF A COLUMN OF
    DATES, and stage 3 moved it: `earliest` and `latest` are published
    nowhere, and what stands at the outside of the column now is each
    tail's BOUNDARY, with the count of rows beyond it and -- where the
    tail publishes them -- the values it holds. Those are the entries
    the plan authorizes nothing for, on both roles that carry a tail,
    and lowering one of them would be this item's lowering written
    against the field that inherited it.
    """
    for group in ("datetime", "clock"):
        for field in (
            "low_tail.boundary",
            "high_tail.boundary",
            "low_tail.rows",
            "high_tail.rows",
            "low_tail.values",
            "high_tail.values",
        ):
            fact = dispositions.BY_KEY[(group, field)]
            assert fact.authorized == (), f"{group}/{field}"
            assert fact.disposition == dispositions.EXACT_OBSERVABLE, (
                f"{group}/{field}"
            )
    # ...and the two ladder ends this item was also about are published
    # nowhere now, so no entry disposes them at all.
    for field in ("date_percentiles.min", "date_percentiles.max"):
        assert ("datetime", field) not in dispositions.BY_KEY, field
    assert dispositions.BY_KEY[("numeric", "n_distinct")].authorized != ()


# -- what a seal cannot see: a raising sentence that was deleted -------


def test_the_sentences_that_raise_a_bar_are_still_there() -> None:
    """A deletion is a lowering too, and the seal cannot see one.

    Sealing catches a passage somebody wrote or reworded. Removing a
    whole passage leaves every remaining digest sealed, so the sentences
    whose whole job is to CLOSE a corner are listed in
    `dispositions.ANCHORS` and required to still be present. Losing "no
    corner, no exception" from a matrix row leaves the row true and the
    corner open again, which is the shape of two of the four lowerings
    in this file's history.
    """
    for relative, sentence in dispositions.ANCHORS:
        flat = _flat(RELATIVE[relative])
        assert sentence in flat, (
            f"{relative} no longer carries a sentence that raises a bar. "
            f"Deleting it lowers the obligation as surely as rewriting "
            f"it would: {sentence[:120]}"
        )


def test_the_raising_sentences_are_a_real_inventory() -> None:
    """The vacuity floor for the anchors.

    An empty or one-sided anchor list would make the check above pass
    while protecting nothing. Both governing directions are asserted:
    the plan is anchored, the contract is anchored, and the list is long
    enough to cover the classes of raising sentence the four historical
    lowerings each removed or contradicted.
    """
    assert len(dispositions.ANCHORS) >= 8
    covered = {relative for relative, _sentence in dispositions.ANCHORS}
    assert "docs/plans/phase-2-generator.md" in covered
    assert "docs/spec/profile-contract-v4.md" in covered
    assert covered <= set(dispositions.GOVERNING)


# -- the contract's matrix is exactly the registry ---------------------


def _matrix() -> "dict[str, list[tuple[tuple[str, ...], str]]]":
    """The disposition matrix, read from the contract that GOVERNS.

    That is version 6: `PROFILE_VERSION` is 6, every description this
    tree writes is a version 6 one, and its section 9 carries the whole
    matrix rather than a delta. Residual R-P4-25 is what this closes.
    Until it did, this read version 4's section 9 -- the record of what
    version 4 disposed, governing nothing shipped -- merged with
    version 5's delta table, so the agreement it asserted was luck
    rather than design, and the next fact a version re-disposed would
    have met it again. Version 4 and version 5 stay in the tree as
    history, sealed, and are read by nothing that governs.

    Two headings are not `###` lines. A role that shares a numbered
    section with another states its keys under a bold line naming it
    alone -- `**``affixed_number``.**` under 9.4, `**``datetime``**`
    and `**``time_of_day``**` under 9.6, and the three invention roles
    under 9.7. A bold line naming SEVERAL roles (9.4's
    "`count` and `continuous`") opens no sub-table, so those rows stay
    under the numbered heading, which is where `CONTRACT_SECTIONS`
    looks for them.
    """
    text = MATRIX_CONTRACT.read_text(encoding="utf-8")
    start = text.index("## 9. The disposition matrix")
    body = text[start : text.index("\n## ", start + 10)]
    sections: dict[str, list[tuple[tuple[str, ...], str]]] = {}
    heading = ""
    for line in body.split("\n"):
        if line.startswith("### "):
            heading = line[4:].strip()
            sections.setdefault(heading, [])
            continue
        opened = _sub_table(line, heading)
        if opened is not None:
            heading = opened
            sections.setdefault(heading, [])
            continue
        if not line.startswith("|") or not heading:
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) < 2 or set(cells[0]) <= set("-: "):
            continue
        names = tuple(
            name
            for name in re.findall(r"`([^`]+)`", _unqualified(cells[0]))
            if name not in dispositions.RUNGS
        )
        if names:
            sections[heading].append((names, cells[1]))
    return sections


# A role named in a parenthetical qualifier is not a field. Version 6's
# 9.5 reads "`level_ceiling` (`categorical` only)", and reading that
# cell for backticks names a ROLE as a key of the label group. Only the
# qualifier is stripped, and it is matched on its own shape rather than
# on a list of role names -- `count` is both a role and a real sub-key
# of the `levels` row, so a name-based filter drops a fact the matrix
# does dispose. That is measured: it did.
_QUALIFIER = re.compile(r"\(`[a-z_]+` only\)")


def _unqualified(cell: str) -> str:
    """The first cell of a row, as KEY NAMES.

    Two things are stripped, and neither is part of a key. A role
    named in a parenthetical qualifier -- "`level_ceiling`
    (`categorical` only)" -- is a scope note. And a trailing `[]`
    is ARRAY NOTATION: 9.4a writes `parts[]` for the key the
    producer emits as `parts`, one block per position.
    """
    return _QUALIFIER.sub("", cell).replace("[]`", "`")


# A bold line that names ONE role and nothing else, which is how the
# contract opens a role's sub-table inside a shared numbered section.
# The bold may LEAD a paragraph rather than stand alone -- 9.4's
# affixed block is `**`affixed_number`.**` followed by its own prose
# on the same line -- so this matches a prefix. A bold naming two
# roles does not match it, because the second backtick is not
# followed by the closing stars.
_SUB_TABLE = re.compile(r"^\*\*`([a-z_]+)`\.?\*\*")


def _sub_table(line: str, heading: str) -> "str | None":
    """The heading a bold role line opens, or None if it opens nothing.

    The name has to be a role this taxonomy actually has. A bold line
    naming two roles, or naming something that is not a role, leaves
    the rows where they are rather than opening a table under a
    heading no `CONTRACT_SECTIONS` entry could match.
    """
    if not heading:
        return None
    found = _SUB_TABLE.match(line.strip())
    if found is None or found.group(1) not in dispositions.ROLES:
        return None
    return f"{heading.split()[0]} {found.group(1)}"


def _matrix_violations(
    registry: "typing.Sequence[dispositions.Fact]",
) -> "list[str]":
    """Every disagreement between the contract's matrix and ``registry``.

    All three directions matter. A missing row is an obligation nobody
    decided; an invented row is a claim the plan never made; and a
    weaker class in the row is the lowering this file exists for.
    """
    matrix = _matrix()
    by_key = {(fact.group, fact.field): fact for fact in registry}
    broken: list[str] = []
    for group, section in dispositions.CONTRACT_SECTIONS.items():
        rows = matrix[section]
        stated = {name for names, _text in rows for name in names}
        owed = {
            fact.field
            for fact in registry
            if fact.group == group
            and (fact.group, fact.field)
            not in dispositions.FACTS_OUTSIDE_THE_CONTRACT_MATRIX
        }
        # THE AFFIXED SUB-TABLE RESTATES THE NUMERIC DISPOSITIONS read
        # over the cores, and those keys stay registered under `numeric`
        # where the distribution machinery checks them. A first version
        # of this checked only that each extra NAME was a numeric key,
        # and review item P4-A1-R1-F2 showed what that misses: lowering
        # the restated `mean`, `std`, `skew` row to REPORT-ONLY left
        # both readers green, because the class comparison below looks
        # up `("affixed", "mean")`, finds nothing and skips the row.
        # Only the SEAL went red -- and a seal is re-written whenever an
        # edit is intended, so it is not the net for a LOWERING.
        #
        # So the restatement is held to the thing it restates, in both
        # directions: it must state EVERY numeric key the contract
        # states, and each restated row must carry the class of the
        # numeric row it echoes.
        if group == "affixed":
            broken = broken + _restatement_violations(matrix, registry)
            stated = stated - set(_numeric_classes(matrix))
        if stated != owed:
            broken.append(
                f"{group}: the contract states {sorted(stated - owed)} that "
                f"the registry does not, and omits {sorted(owed - stated)}"
            )
        for names, text in rows:
            said = [word for word in dispositions.DISPOSITIONS if word in text]
            for name in names:
                fact = by_key.get((group, name))
                if fact is None:
                    continue
                if not said or said[0] != fact.disposition:
                    broken.append(
                        f"{group}/{name}: the contract row heads with "
                        f"{said[:1]}, the plan says {fact.disposition}"
                    )
                    continue
                mine = dispositions.STRENGTH.get(fact.disposition)
                for other in said[1:]:
                    rank = dispositions.STRENGTH.get(other)
                    if mine is None or rank is None or rank >= mine:
                        continue
                    if not _allowed(fact, text.lower()):
                        broken.append(
                            f"{group}/{name}: the contract row also writes "
                            f"{other} with nothing in the plan behind it"
                        )
                    elif not _clearing(text.lower()) and other not in (
                        _authorized_classes(fact, text.lower())
                    ):
                        broken.append(
                            f"{group}/{name}: the contract row writes "
                            f"{other}, which is not the class the plan's "
                            f"own authorization names"
                        )
    return broken


# The affixed sub-table's cross-reference rows. Two of them carry no
# disposition word at all and DELEGATE -- "as on `count` and
# `continuous` above" -- which is the contract keeping ONE source for a
# class rather than writing it twice. The delegation is resolved
# mechanically, and losing the phrase is itself a violation, so it
# cannot quietly become a row that states nothing.
_DELEGATES = "as on `count` and `continuous` above"


def _classes_said(text: str) -> "tuple[str, ...]":
    """Every disposition class a row states, IN THE ORDER IT STATES THEM.

    The whole sequence, not the head. A row reading "EXACT-OBSERVABLE
    ... ordinarily; REPORT-ONLY in this corner" states two classes and
    the second is a lowering; comparing heads alone calls that row
    equal to a plain EXACT-OBSERVABLE one, which is how review item
    P4-A1-R2-F1 got a conditional lowering past the first repair.
    """
    found: list[tuple[int, str]] = []
    for word in dispositions.DISPOSITIONS:
        start = text.find(word)
        while start != -1:
            found.append((start, word))
            start = text.find(word, start + 1)
    return tuple(word for _where, word in sorted(found))


def _numeric_classes(
    matrix: "dict[str, list[tuple[tuple[str, ...], str]]]",
) -> "dict[str, tuple[str, ...]]":
    """Every numeric key the contract states, against its class sequence."""
    found: dict[str, tuple[str, ...]] = {}
    for names, text in matrix[dispositions.CONTRACT_SECTIONS["numeric"]]:
        said = _classes_said(text)
        for name in names:
            if said:
                found[name] = said
    return found


# The affixed delegation region's digest, moved deliberately and only
# after reading what changed. It covers the head prose as well as the
# table, because the prose governs every row below it and four rounds
# showed that no vocabulary check can see a lowering written in
# ordinary words (review item P4-A1-R5-F1).
#
# MOVED 2026-09-01 BY LANDING L8 (plan P4-D32). What changed in the
# region is ONE ROW added to the delegation table --
# `| `empty_bins` | as on `count` and `continuous` above |` -- carrying
# the delegation phrase character for character, with no second class
# word, no conditional clause and no prose beside it. The head prose is
# untouched. It states no less than the numeric table it delegates to,
# because it states nothing of its own at all, which is the shape this
# region requires of every shared key.
#
# MOVED 2026-09-04 BY LANDING L9 (plan P4-D35). What changed is that
# ONE ROW of the delegation table gained a second name --
# `| `empty_bins`, `empty_edges` | as on `count` and `continuous`
# above |` -- carrying the same delegation phrase character for
# character, with no second class word, no conditional clause and no
# prose beside it. The head prose is untouched. It states no less than
# the numeric table it delegates to, because it states nothing of its
# own at all.
#
# MOVED 2026-09-04 BY PLAN P4-D36. What changed is THREE ROWS added to
# the delegation table for the keys that landing added -- the wrapper
# SET a column may wear, and the two counts of different CORES -- each
# carrying its own class and its own reason, with no conditional
# clause and no prose that reaches any other row. The head prose is
# untouched.
#
# MOVED AGAIN 2026-09-08, IN THE SAME LANDING, and this move LOWERS
# nothing: the row for the two counts of different CORES now names the
# envelope its own first clause already gave it. It read
# "EXACT-OBSERVABLE, on the same terms as the column's own two counts
# of different cells", the column's own counts fall to G12.8's
# two-sided envelope, and the code held the cores to the exact bar
# instead -- so one column reported one shortfall as an authorized
# deviation on the cells and a MISS on the cores. The row now says
# which terms those are, in the words the registry's authorization
# rests on. No other row is touched and the head prose is untouched.
#
# MOVED 2026-09-16 AT THE INTEGRATION OF LANDINGS 2b.6 TO 2b.10, and it
# LOWERS nothing: ONE ROW added, `| `wide_runs` | as on `count` and
# `continuous` above |`, carrying the delegation phrase character for
# character. Landing 2b.7 disposed `wide_runs` in the numeric table and
# left the affixed cores without the delegation, so the fact reached the
# cores nowhere. No other row is touched and the head prose is untouched.
# MOVED 2026-09-22 AT LANDING 3.3, THE NUMERIC TAIL, and it LOWERS
# nothing: FIVE ROWS added, each carrying the delegation phrase `as on
# `count` and `continuous` above` character for character -- `tails`,
# the four tail distances, the two lists of a tail's own values, the
# two percents beside the two row counts, and `bin_groups`. The landing
# disposed all of them in the numeric table this sub-table delegates
# to, and without these rows not one of them would have reached an
# affixed column's cores. No other row is touched and the head prose is
# untouched.
# MOVED 2026-12-19, VERSION 0.1.0'S CONTRACT READ AGAIN AGAINST THE CODE
# (plan A-P4-46.1), and it LOWERS nothing: TWO ROWS added, each carrying
# the delegation phrase character for character, for the eleven numeric
# keys section 9.4 now disposes (`percentiles_between` to
# `thousands_marks`). No other row is touched and the head prose is
# untouched.
AFFIXED_REGION_DIGEST = (
    "e431b7651b696a77e416ee17b1a95c5ab356e41d362174c703be25a289bfa215"
)


def _affixed_region() -> str:
    """The affixed sub-table's whole region: its prose AND its table.

    Review item P4-A1-R5-F1. Closing the CELLS left the head prose
    open, and a sentence there reaches every cell below it: "For
    affixed cores, `mean` need only be mentioned in the report" names
    no disposition and matches no lowering phrase, so both guards
    stayed green one paragraph above the rows they govern. That is
    round 4's free-prose attack moved up a level.

    So the region is pinned WHOLE, from the bold that opens it to the
    next heading. Any edit to it -- prose or table -- has to be made
    deliberately here, where a reviewer reads the counted difference.
    """
    text = MATRIX_CONTRACT.read_text(encoding="utf-8")
    start = text.index("**`affixed_number`.**")
    return text[start : text.index("### 9.4a", start)].strip()


def _restatement_violations(
    matrix: "dict[str, list[tuple[tuple[str, ...], str]]]",
    registry: "typing.Sequence[dispositions.Fact]",
) -> "list[str]":
    """The affixed sub-table's shared keys must DELEGATE, not restate.

    THREE CHECKS DIED HERE BEFORE THIS ONE, each beaten by a subtler
    lowering, and the lesson is the one this project keeps relearning:
    a fact written in two places will drift, and the fix is to stop
    writing it twice rather than to compare the copies harder.

    * Round 1 checked the extra NAMES were numeric keys. Lowering the
      restated `mean`, `std`, `skew` row to REPORT-ONLY passed.
    * Round 2 compared the class each row HEADS with. Appending
      "REPORT-ONLY in this corner" passed.
    * Round 3 compared the whole ordered SEQUENCE of classes. Writing
      "EXACT-OBSERVABLE (the class named by the numeric citation);
      APPROXIMATED for every affixed column" passed -- the same
      sequence as the numeric row, with the condition inverted from
      "only where spellings cannot supply the count" to "always".

    So a shared key's row now states NO class at all and carries the
    delegation phrase instead. There is one statement, in the numeric
    table, and nothing here to disagree with it. What is checked is
    that the delegation is total: every numeric key the contract states
    is delegated, and no delegated row smuggles a class word back in.
    """
    numeric = set(_numeric_classes(matrix))
    rows = matrix[dispositions.CONTRACT_SECTIONS["affixed"]]
    own = {fact.field for fact in registry if fact.group == "affixed"}
    broken: list[str] = []
    seen: set[str] = set()
    for names, text in rows:
        shared = [name for name in names if name not in own]
        if not shared:
            continue
        seen.update(shared)
        unknown = sorted(name for name in shared if name not in numeric)
        if unknown:
            broken.append(
                f"affixed: the sub-table states {unknown}, which is neither "
                f"a key of this role nor a numeric key it delegates"
            )
        # A CLOSED SYNTAX, and nothing weaker survived. Checking that
        # the cell CONTAINS the phrase and no class WORD was beaten by
        # free prose carrying no class at all -- "as on `count` and
        # `continuous` above; for affixed cores this value need only be
        # mentioned in the report" (review item P4-A1-R4-F1). Hunting
        # the vocabulary instead restarts the contest one synonym, one
        # lower-case spelling or one Markdown split at a time.
        #
        # So the cell must EQUAL the delegation. There is then no room
        # in it for a second statement of any kind, whatever words it
        # would have used.
        if text.strip() != _DELEGATES:
            broken.append(
                f"affixed/{sorted(shared)}: the disposition cell of a "
                f"delegated row must be exactly {_DELEGATES!r} and this "
                f"one is {text.strip()!r}. Anything beside the delegation "
                f"is a second statement about a class written in one "
                f"place, and it can qualify or contradict it"
            )
    # A KEY OF THE `count` BLOCK ALONE is not one the affixed cores carry
    # -- `number_spellings` (contract 7.13, landing 2b.18 part 2) stands
    # in the numeric table and on no affixed block -- so the delegation
    # owed is total over the keys the two roles SHARE, read off the loader.
    count_only = set(contract.COUNT_KEYS) - set(contract.NUMERIC_KEYS)
    # ...AND `few_values` (contract 7.14, lane GG, plan P4-D440) is a key
    # of the `count` and `continuous` blocks alone, optional, and on no
    # affixed block either: no delegation is owed for it.
    count_only = count_only | {contract.FEW_VALUES_KEY}
    absent = sorted(numeric - seen - count_only)
    if absent:
        broken.append(
            f"affixed: the sub-table no longer delegates {absent}, so those "
            f"dispositions reach the cores nowhere"
        )
    return broken


def _clearing(window: str) -> bool:
    """True when this window settles the description instead of paying it."""
    return any(word in window for word in dispositions.CLEARING)


def _authorized_classes(
    fact: dispositions.Fact, window: str
) -> "set[str]":
    """The lesser classes the plan authorizes for ``fact`` in this window.

    An authorization is not a licence to write any weaker class: it
    names one. The numeric envelope authorizes APPROXIMATED and owner
    decision 6's corner authorizes REPORT-ONLY, and a row that wrote the
    other one would be stating an outcome the plan never gave it.
    """
    return {
        dispositions.AUTHORIZED_BY[(fact.group, fact.field, phrase)][1]
        for phrase, _words in fact.authorized
        if phrase.lower() in window
        and (fact.group, fact.field, phrase) in dispositions.AUTHORIZED_BY
    }


def test_the_contract_matrix_is_exactly_the_registry() -> None:
    """No fact missing, no fact invented, no weaker class.

    This is also what catches a DELETED matrix row, which the seal
    cannot see: the two directions are compared as sets, so a row
    quietly removed leaves an obligation the contract no longer states.
    """
    assert _matrix_violations(dispositions.REGISTRY) == []


# -- the second net: a known lowering, named in terms a person can act on


def _mentions(fact: dispositions.Fact) -> "tuple[str, ...]":
    """The phrases by which a statement speaks about this fact."""
    return (f"`{fact.field}`",) + fact.aliases


def _allowed(fact: dispositions.Fact, window: str) -> bool:
    """True when this window carries an authorization or a clearing.

    A clearing is a statement that settles the description instead of
    paying for it in the twin -- a refusal -- or one that says the
    lesser outcome beside it reaches other fields and not this one.
    """
    if any(word in window for word in dispositions.CLEARING):
        return True
    return any(phrase.lower() in window for phrase, _words in fact.authorized)


def _lowerings(path: pathlib.Path, fact: dispositions.Fact) -> "list[str]":
    """Every statement in one document that gives ``fact`` a lesser outcome.

    Two ways of saying it, read two ways.

    A CLASS written beside the fact's own name is read by the same
    binding parse the plan is read with, not by nearness: these
    documents state many facts in one sentence, and "`n_rows` and
    `n_columns` are EXACT-OBSERVABLE; `source.encoding` is REPORT-ONLY"
    puts a weaker class forty characters from a fact it says nothing
    about. The parse binds each name to the class that follows it, which
    is what the sentence means.

    A lesser outcome written as PROSE is read by nearness, because there
    is no grammar to lean on and because that is the form all four
    lowerings took. What nearness cannot do is recognize wording nobody
    listed, and the seal above is what covers that.
    """
    return list(_read(path).get((fact.group, fact.field), ()))


@functools.cache
def _read(
    path: pathlib.Path,
) -> "dict[tuple[str, str], tuple[str, ...]]":
    """One document read once, as the lowerings it states, by fact.

    Read once because the mutation proofs below run the whole scan many
    times, and because a statement carrying no lesser vocabulary at all
    -- which is nearly every statement -- needs no work beyond that
    test.
    """
    scannable = [
        fact
        for fact in dispositions.REGISTRY
        if fact.disposition in dispositions.EXACT
        and fact.field not in AMBIGUOUS
    ]
    by_name: dict[str, list[dispositions.Fact]] = {}
    for fact in scannable:
        by_name.setdefault(fact.field, []).append(fact)
    caught: dict[tuple[str, str], list[str]] = {}
    for statement in _statements(path):
        body = statement.lower()
        held: set[dispositions.Fact] = set()
        if not _definitional(statement):
            for name, classes in _bindings(statement, ()).items():
                for fact in by_name.get(name, []):
                    mine = typing.cast(
                        int, dispositions.STRENGTH.get(fact.disposition)
                    )
                    for other in classes:
                        rank = dispositions.STRENGTH.get(other)
                        if rank is not None and rank < mine:
                            held.add(fact)
        if any(word in body for word in dispositions.LESSER):
            for _at, owners in _lesser_sites(body):
                held.update(fact for fact in owners if fact in set(scannable))
        for fact in held:
            if _allowed(fact, body):
                continue
            caught.setdefault((fact.group, fact.field), []).append(statement)
    return {key: tuple(value) for key, value in caught.items()}


def _definitional(statement: str) -> bool:
    """True of a statement that names the classes rather than using them.

    A statement naming four or more of the six is a definition or an
    inventory -- plan P2-D6 opens with one -- and disposes nothing, so
    the binding parse is not applied to it.
    """
    return sum(word in statement for word in dispositions.DISPOSITIONS) >= 4


def _lesser_sites(body: str) -> "list[tuple[int, list[dispositions.Fact]]]":
    """Every lesser-outcome phrase, against the fact it is nearest to.

    NEAREST, and that is the whole of the rule. These documents put many
    facts in one passage: G7.5's closing bullets say `time_precision` is
    exact and `format` is not reproduced, four lines apart. A per-fact
    window reads the second sentence as a statement about the first
    field. Distance settles it -- the phrase belongs to the name it
    stands beside -- and a phrase that stands beside no registered name
    within the window belongs to nobody and is not read as a lowering of
    anything. Round 5 defeated exactly this rule twice, by distance and
    by a nearer name; the seal is what covers both, and this stays as
    the net that says a known lowering in plain terms.
    """
    sites: list[tuple[int, int, dispositions.Fact]] = []
    for fact in dispositions.REGISTRY:
        for mention in _mentions(fact):
            at = body.find(mention.lower())
            while at >= 0:
                sites = sites + [(at, len(mention), fact)]
                at = body.find(mention.lower(), at + 1)
    caught: list[tuple[int, list[dispositions.Fact]]] = []
    for word in dispositions.LESSER:
        at = body.find(word)
        while at >= 0:
            spans = [
                (_distance(at, len(word), start, size), fact)
                for start, size, fact in sites
            ]
            near = min((gap for gap, _fact in spans), default=len(body))
            if near <= dispositions.WINDOW:
                # A LIST OF NAMES IS ONE PLACE. "`n_numeric`,
                # `n_not_numeric`, `n_all_digits`, `n_code_alphabet`" is
                # four names inside sixty characters, and a statement
                # standing beside the run is about all four, not about
                # whichever of them the comma put first.
                caught = caught + [
                    (
                        at,
                        [
                            fact
                            for gap, fact in spans
                            if gap <= near + dispositions.TOGETHER
                        ],
                    )
                ]
            at = body.find(word, at + 1)
    return caught


def _distance(at: int, size: int, start: int, span: int) -> int:
    """How far one phrase stands from one name, zero where they overlap."""
    if at < start + span and start < at + size:
        return 0
    if at >= start + span:
        return at - (start + span)
    return start - (at + size)


def _scan(
    documents: "tuple[tuple[str, pathlib.Path], ...]" = DOCUMENTS,
) -> "dict[tuple[str, str], list[str]]":
    """Every unauthorized lesser statement, by the fact it is about."""
    caught: dict[tuple[str, str], list[str]] = {}
    for fact in dispositions.REGISTRY:
        if fact.disposition not in dispositions.EXACT:
            continue
        for _name, path in documents:
            for statement in _lowerings(path, fact):
                caught.setdefault((fact.group, fact.field), []).append(
                    statement
                )
    return caught


def test_no_document_states_a_lesser_outcome_for_an_exact_fact() -> None:
    """The check the four repairs would each have failed.

    Every exact fact, every passage of all three documents, and a
    statement that gives one of them a lesser outcome has to be
    authorized by the plan -- or be a defect a reviewer has already
    named, which `dispositions.OPEN` carries with its item number.
    """
    caught = _scan()
    undecided = {
        key: statements
        for key, statements in caught.items()
        if key not in dispositions.OPEN
        and key not in dispositions.HISTORICAL
    }
    assert not undecided, {
        key: [one[:200] for one in statements]
        for key, statements in undecided.items()
    }


# -- the escape hatch, bound four ways ---------------------------------


REVIEW_NAME = re.compile(r"^phase-2-code-review-round-(\d+)\.md$")


def _newest_review() -> "tuple[int, str]":
    """The newest code review record, by ROUND NUMBER rather than by name.

    Sorted by the integer in the file name, because a lexicographic sort
    puts round 10 before round 2 and would silently start reading a
    stale record on the day a tenth round lands.
    """
    records = []
    for path in REVIEWS.glob("phase-2-code-review-round-*.md"):
        found = REVIEW_NAME.match(path.name)
        if found:
            records.append((int(found.group(1)), path))
    assert records, "no code review record"
    number, path = max(records)
    return number, path.read_text(encoding="utf-8")


def _section(text: str, heading: str) -> str:
    """One `## ` section of a review record, or the empty string."""
    at = text.find(f"\n{heading}")
    if at < 0:
        return ""
    rest = text.find("\n## ", at + 1)
    return text[at : rest if rest > 0 else len(text)]


def _items_left_open(number: int, text: str) -> "set[str]":
    """The item identifiers this record leaves open, in its OWN round.

    Three conditions, and round 5 defeated a check that had none of
    them. The identifier has to carry this record's round number, so an
    item a later review CLOSED cannot be cited however often the record
    mentions it -- and a closure record necessarily mentions every item
    it closed. It has to stand as one of the record's own item
    headings, so a passing reference is not enough. And it has to be
    named in the verdict, so an item the record itself reports as closed
    in its round-by-round table does not qualify.
    """
    headed = set(
        re.findall(rf"^### (P2-C{number}-[FC]\d+)\b", text, flags=re.MULTILINE)
    )
    verdict = _section(text, "## Verdict")
    return {item for item in headed if item in verdict}


def _open_violations(
    entries: "dict[tuple[str, str], str]",
    number: "int | None" = None,
    text: "str | None" = None,
) -> "list[str]":
    """Every entry of the escape hatch the newest review does not carry."""
    if number is None or text is None:
        number, text = _newest_review()
    live = _items_left_open(number, text)
    broken: list[str] = []
    for key, item in sorted(entries.items()):
        if key not in dispositions.BY_KEY:
            broken.append(f"{key}: no such published fact")
        if item not in live:
            broken.append(
                f"{key}: {item} is not an item round {number} leaves open "
                f"({sorted(live)})"
            )
    return broken


def test_every_open_lowering_is_an_item_the_newest_review_leaves_open() -> None:
    """An open lowering belongs to a reviewer, and to the current round.

    Round 5 opened an entry in a scratch copy citing P2-C4-F1, an item
    that round CLOSED, and the check passed because the closure record
    necessarily names the item it closes. The item's own round number,
    its heading and the verdict are parsed now, so a closed item cannot
    carry an entry and an implementer cannot open one at all.
    """
    assert _open_violations(dispositions.OPEN) == []


def test_the_newest_review_really_leaves_items_open() -> None:
    """The vacuity floor for the check above.

    A parse that found no open item would make every entry fail, which
    is safe; a parse that found EVERY identifier in the file would make
    every entry pass, which is the defect round 5 exploited. So the set
    is asserted to be a real, bounded set of this round's own items, and
    to exclude the closed round-4 item the scratch attack used.
    """
    number, text = _newest_review()
    live = _items_left_open(number, text)
    assert live, f"round {number} leaves no item open"
    assert all(item.startswith(f"P2-C{number}-") for item in live)
    assert len(live) < 20, live
    assert f"P2-C{number - 1}-F1" not in live
    assert "P2-C4-F1" in text, "the closed item is mentioned, as expected"


def test_every_open_lowering_excuses_only_prose_that_was_already_sealed(
) -> None:
    """No entry may cover a sentence somebody has just written.

    This is what stops the escape hatch being a way in. An entry excuses
    a statement a reviewer has already read, and a statement a reviewer
    has already read is a statement in the seal. A newly written
    lowering is unsealed, so opening an entry for it does not help --
    the seal check is red before this one is consulted.
    """
    known: set[str] = set()
    for marks in disposition_seal.SEALED.values():
        known.update(marks)
    caught = _scan()
    for key in sorted(dispositions.OPEN):
        for statement in caught.get(key, ()):
            assert dispositions.digest(statement) in known, (
                f"{key} is carried as an open defect, but the statement it "
                f"excuses is not in the seal, so no reviewer has read it: "
                f"{statement[:200]}"
            )


def test_every_open_lowering_is_still_a_lowering() -> None:
    """And it does not go stale in the other direction either.

    An entry whose statement has been repaired is an entry that would
    silently permit the NEXT lowering of that fact. Finding nothing is
    therefore a failure that says so, and the fix is to delete the line.
    """
    caught = _scan()
    stale = [key for key in dispositions.OPEN if key not in caught]
    assert not stale, (
        "these facts carry no lesser statement any more, so their lines "
        f"in tests/dispositions.py OPEN have to be deleted: {sorted(stale)}"
    )


def _rejects(text: str) -> bool:
    """True when a review record's verdict still rejects the phase."""
    return "REJECT" in _section(text, "## Verdict")


def test_no_open_lowering_survives_a_review_that_stops_rejecting() -> None:
    """An open defect may not be carried into a ratified phase.

    `dispositions.OPEN` is a list of defects with owners and numbers, not
    a list of permissions. The moment a review record stops rejecting
    Phase 2 -- ratify, or ratify with conditions -- every one of them has
    to be closed or the phase is not what the record says it is.
    """
    _number, text = _newest_review()
    if not _rejects(text):
        assert dispositions.OPEN == {}, (
            "the newest review no longer rejects Phase 2, so these open "
            f"lowerings may not be carried: {sorted(dispositions.OPEN)}"
        )


def test_the_ratification_gate_is_not_vacuous() -> None:
    """The gate above is watched firing, on a record that ratifies.

    A gate whose condition never holds is a gate nobody knows the reach
    of, and today's record rejects, so the branch that matters would
    never run. Two synthetic verdicts are put through the same reader:
    the current one, which rejects, and a ratifying one, which does not.
    """
    _number, text = _newest_review()
    assert _rejects(text), "the current record is expected to reject"
    assert not _rejects(
        text.replace("**REJECT.** The blocking items", "**Ratify.** No item")
    )
    assert not _rejects("## Verdict\n\nRatify with conditions.\n")


# -- the executable half: a disposition drives a live assertion --------
#
# A seal stops a document saying less than the plan says. It does not by
# itself stop the PRODUCT doing less, and a guard that only reads text
# would leave the obligation resting on text. So every disposition also
# drives an assertion over the shipped generator: the run measures its
# own twin and files a line for each published fact it did not meet, and
# each line has to be one the plan allows. Softening a sentence changes
# nothing here -- the assertion is over the registry and the code -- so
# lowering a bar in prose alone now buys nothing at all.


def _described(
    folder: pathlib.Path,
    text: str,
    declared: "list[str] | None" = None,
    measured: "list[str] | None" = None,
    floor: "int | None" = None,
) -> contract.Profile:
    """Write a table, describe it with the REAL producer, load it back.

    `measured` carries `--measurement`, which the JOINED role requires:
    an undeclared column of two numbers in one cell is not that role,
    by design (plan P4-D23), so it cannot reach this battery without
    one (review item P4-A2-R2-F1). `floor` None is the shipped default.
    """
    path = fixtures.write(folder, "table.csv", text)
    settings = (
        taxonomy.Settings()
        if floor is None
        else taxonomy.Settings(small_cell_floor=floor)
    )
    table = reading.read_table(str(path), small_cell_floor=settings.small_cell_floor)
    document = profile.build_document(
        table,
        settings,
        declared if declared else [],
        [],
        measured if measured else [],
    )
    target = fixtures.write_profile(folder, "table-profile.json", document)
    return contract.load_profile(str(target))


def _dates_and_moments() -> "list[str]":
    """Whole dates and real clock times in one column (residual R-P4-12).

    THE DATE ROLE'S OWN REPORT LINE, brought here by the repair pass of
    landing 2b.6 (skeptic finding 4). This battery's vacuity floor was
    LOWERED when landing 2b.6 part 2 made the nine interior rungs exact:
    the lines that disappeared were the date role's, and what was left
    was one continuous column's two facts repeated over three seeds, so
    the role this repository had just changed most contributed nothing
    to the guard. A column read JOINTLY is the shape whose report line
    survives the repair, because the twin writes every rank with a time
    of day and the published `resolution_mix` cannot come back -- which
    is the residual itself, named in the plan and carried openly.
    """
    first = datetime.date(2024, 1, 1)
    cells: "list[str]" = []
    for step in range(300):
        day = first + datetime.timedelta(days=step)
        if step % 2:
            cells += [day.isoformat()]
        else:
            cells += [
                f"{day.isoformat()} {step % 24:02d}:{step % 60:02d}:00"
            ]
    return cells


@pytest.fixture(scope="module")
def battery(
    tmp_path_factory: pytest.TempPathFactory,
) -> "list[tuple[str, contract.Profile]]":
    """Producer descriptions covering every role the taxonomy has.

    Built by the Phase 1 producer from seeded neutral tables, never
    hand-written, so what is exercised is the path a user's table takes.
    """
    folder = tmp_path_factory.mktemp("c5f1-battery")
    wide = folder / "wide"
    wide.mkdir()
    huge = folder / "huge"
    huge.mkdir()
    code = folder / "code"
    code.mkdir()
    joined = folder / "joined"
    joined.mkdir()
    vast = folder / "vast"
    vast.mkdir()
    both = folder / "both"
    both.mkdir()
    mixed = folder / "mixed"
    mixed.mkdir()
    return [
        (
            "every role",
            _described(wide, fixtures.every_role_table(), ["record_code"]),
        ),
        (
            # THE FOURTH SURFACE THAT COULD NOT SEE THIS ROLE. Residual
            # R-P4-62 named three; this battery was the fourth, found by
            # review item P4-A2-R2-F1 after the other three closed. Its
            # reach check asked for eight roles and a SUBSET of
            # `ROLE_GROUPS`, so registering the joined group left it
            # green while no description it builds carried the role --
            # and it is the battery that promises every exact fact a
            # generator misses is reviewed against the registry.
            "two numbers in one cell",
            _described(
                joined,
                fixtures.joined_numbers_table(),
                measured=["reading"],
            ),
        ),
        (
            # THE FIFTEENTH ROLE, brought here by landing L8 for the
            # same reason the joined one was brought by P4-A2-R2-F1:
            # this battery promises that every exact fact a generator
            # misses is reviewed against the registry, and a role no
            # description here carries is a role whose misses nothing
            # reviews. The reach check asks for a SUBSET of
            # `ROLE_GROUPS`, so registering the compound group alone
            # would have left it green while unexercised.
            "numbers beside labels",
            _described(
                both,
                fixtures.numbers_with_labels_table(),
                measured=["reading"],
            ),
        ),
        (
            # THE SHAPE THIS BATTERY COULD NOT SEE (adversarial round
            # P4-C1-R4, item 1). This file promises every exact fact the
            # generator misses is reviewed against the registry, and no
            # description it built reached a column whose values sit
            # where a double cannot carry a point -- so `integer_valued`
            # was missed, named in the twin's report, and never brought
            # to this check at all. Amendment A-P4-48 is what allows the
            # line; this entry is what makes the allowance do any work.
            "numbers past the reach of a fraction",
            _described(
                vast,
                fixtures.single_column_table(
                    "reading",
                    ["0"] * 5 + ["0.5"] + ["36028797018963968"] * 995,
                ),
            ),
        ),
        (
            "numbers too large to hold",
            _described(
                huge,
                fixtures.single_column_table(
                    "value",
                    ["9" * 320, "-" + "9" * 320, "0." + "0" * 400 + "1"] * 9,
                ),
            ),
        ),
        (
            "declared identifier",
            _described(
                code,
                fixtures.single_column_table(
                    "code",
                    [f"N_{index}" for index in range(13)]
                    + ["no!!"] * 5
                    + ["x-y"] * 8
                    + ["913"] * 12
                    + ["-3"] * 11,
                ),
                ["code"],
                # AT THE DEFAULT, as a person's run meets it (the repair
                # pass of landing 3.1 put it back from a floor of one).
                # Its twin misses `layout_forms.%%%` there, which is held
                # by name below (`_HELD_AT_THE_DEFAULT`, plan P4-D320).
            ),
        ),
        (
            # THE DATE ROLE, which stopped reporting anything at all
            # when landing 2b.6 part 2 made its rungs exact (repair
            # pass of that landing, skeptic finding 4). `_dates_and_moments`
            # says why this is the shape that still reports.
            "whole dates mixed with times of day",
            _described(
                mixed,
                fixtures.single_column_table("when", _dates_and_moments()),
            ),
        ),
    ]


def _reported(
    battery: "list[tuple[str, contract.Profile]]",
) -> "list[tuple[str, str, str, str]]":
    """Every report line the battery produces: (case, role, fact, column)."""
    lines: list[tuple[str, str, str, str]] = []
    for case, loaded in battery:
        roles = {column.name: column.role for column in loaded.columns}
        for seed in (0, 17, 63):
            twin = generation.generate(loaded, seed)
            for note in twin.deviations:
                lines.append(
                    (case, roles.get(note.column, ""), note.fact, note.column)
                )
    return lines


def _permitted(role: str, fact: str) -> "str | None":
    """Why the plan allows a report line about this fact, or None.

    The lookup is the registry's own: a fact of the role's own group
    first, then the universal and top-level groups every role shares. A
    name none of them holds is a fact the profile does not publish, and
    those are named separately.
    """
    if fact in dispositions.UNPUBLISHED_NOTES:
        return "the profile publishes no such fact"
    # A JOINED COLUMN'S PART IS A NUMERIC READING, AND ITS FACTS ARE THE
    # NUMERIC GROUP'S (contract 9.4a's array notation, `parts[]`). The
    # generator writes `parts[N].<fact>` for a note about one position of
    # a joined cell, and the plan disposes those facts once, under
    # `numeric`, rather than once per position -- a registry keyed by
    # position would go stale the first time a column carried three.
    # Nothing here had reported such a note until item 1 of the numbers
    # pass of the second Codex round (2026-09-19) gave the mode's COUNT a
    # sentence, and the joined column of the producer battery carries the
    # pair on its second position: `parts[1].mode_count`, 3 published
    # against 2 held, which is REPORT-ONLY under `numeric/mode_count`.
    if fact.startswith("parts[") and "]." in fact:
        inner = fact.split("].", 1)[1]
        entry = dispositions.BY_KEY.get(("numeric", inner))
        if entry is not None and entry.disposition not in dispositions.EXACT:
            return f"numeric/{inner} is {entry.disposition}"
    group = dispositions.ROLE_GROUPS.get(role, "")
    for owner in (group, "universal", "document"):
        entry = dispositions.BY_KEY.get((owner, fact))
        if entry is None:
            continue
        if entry.disposition not in dispositions.EXACT:
            return f"{owner}/{fact} is {entry.disposition}"
        if entry.authorized:
            return f"{owner}/{fact} carries the plan's own authorization"
        if (owner, fact) in dispositions.OPEN:
            return f"{owner}/{fact} is open as {dispositions.OPEN[(owner, fact)]}"
        if (owner, fact) in dispositions.REPORTED_NOTES:
            return f"{owner}/{fact}: {dispositions.REPORTED_NOTES[(owner, fact)]}"
        return None
    return None


# ONE MISS HELD BY NAME, AND ONLY WHILE IT HAPPENS (plan P4-D320). At the
# default floor of 11 the declared identifier above publishes
# `{"%%%": 12, "(withheld)": 21}`; the generator writes its pooled groups
# as `A0`, `A1` and `0e0`, which read as hexadecimal and rename every
# layout, and its own report names `layout_forms.%%%` at every seed. The
# registry holds that fact exactly, so the line is refused -- and it is
# the ONLY refused line, compared by EQUALITY: a repair turns the check
# below red until this set is emptied, and any other miss turns it red
# as it always did. The same miss is counted by ledger K-2B-47
# (`declared_layout_default_missed_checks`) and pinned as a strict xfail
# in `tests/test_p4d182_layout_packing.py`.
# GONE AT LANE ID-ROOM'S REPAIR ROUND 1 (2026-10-25, plan P4-D432): the
# final pass of method G9.6b writes the pooled groups' stand-ins wider than
# every real cell, so none of the column's own length reads as hexadecimal
# and no layout is renamed; the twin's report names no miss of
# `layout_forms.%%%` at any seed, and the set is emptied as its sentence
# asks (the xfail in `tests/test_p4d182_layout_packing.py` became a
# passing test the same day).
_HELD_AT_THE_DEFAULT: "set[tuple[str, str, str, str]]" = set()


def test_the_shipped_generator_misses_no_exact_fact_the_plan_holds_it_to(
    battery: "list[tuple[str, contract.Profile]]",
) -> None:
    """Every report line has to be one the ratified plan allows.

    This is the assertion a quieter sentence cannot reach. A run that
    starts missing an exact count turns this red no matter what the
    method or the contract says about it, because the comparison is
    between the code's own measurement and the registry -- and the
    registry is the plan. To make this pass with a genuine miss in it,
    somebody has to weaken this assertion or the registry, and both of
    those are changes a reviewer reads in a diff.
    """
    refused = sorted(
        {
            (case, role, fact, column)
            for case, role, fact, column in _reported(battery)
            if _permitted(role, fact) is None
        }
    )
    assert set(refused) == _HELD_AT_THE_DEFAULT, (
        "the twin did not meet a published fact the ratified plan holds "
        "it to exactly, and the plan authorizes no lesser outcome for it. "
        "Naming the miss in the report is honest; it is not the "
        f"obligation: {refused} (the one held by name, plan P4-D320: "
        f"{sorted(_HELD_AT_THE_DEFAULT)}; if it is gone, empty that set)"
    )


def test_the_producer_battery_really_exercises_the_report(
    battery: "list[tuple[str, contract.Profile]]",
) -> None:
    """The vacuity floor for the check above.

    A battery whose twins met every fact would pass it while proving
    nothing, and a battery covering two roles would miss the paths that
    matter. Both are asserted: the roles the battery reaches, and the
    fact that real report lines come out of it and are individually
    accounted for.
    """
    roles = {
        column.role for _case, loaded in battery for column in loaded.columns
    }
    # EXACT EQUALITY AGAINST THE AUTHORITATIVE SET, not a floor and a
    # named member. A count with a subset test is satisfied by any
    # battery at all -- that is how registering the joined group left
    # this green while nothing here built the role -- and naming that
    # one role fixed the case in front of us while leaving the NEXT
    # role free to be registered with no fixture behind it (review
    # items P4-A2-R2-F1 and P4-A2-R3-F5).
    #
    # `identifier` is reached through a declaration rather than by any
    # rule, and `empty` needs a column of nothing; both are in the
    # every-role table, so the equality below is over the whole
    # taxonomy and not a chosen subset of it.
    # THE AUTHORITATIVE SET IS THE TAXONOMY'S OWN, not a list beside it.
    # Deriving `owed` from `dispositions.ROLES` filtered by
    # `ROLE_GROUPS` compared two hand-maintained structures against a
    # third: a role added to the taxonomy and left out of all three
    # kept every side equal and the check green (review item
    # P4-A2-R4-F2). `taxonomy.ROLES` is what the product decides roles
    # from, so it is what this is held to.
    owed = set(taxonomy.ROLES)
    assert roles == owed, (
        "this battery says it covers every role the taxonomy has, and "
        f"it does not: missing {sorted(owed - roles)}, unexpected "
        f"{sorted(roles - owed)}"
    )
    # ...and the map this file reads is TOTAL over that same set, so a
    # role cannot be added to the taxonomy and left undisposed here.
    assert set(dispositions.ROLE_GROUPS) == owed, (
        "`ROLE_GROUPS` is not total over the taxonomy: missing "
        f"{sorted(owed - set(dispositions.ROLE_GROUPS))}, unexpected "
        f"{sorted(set(dispositions.ROLE_GROUPS) - owed)}"
    )
    # The one miss held by name above is not a line the registry clears,
    # and is left out of the accounting below, which is of lines it does.
    lines = [line for line in _reported(battery) if line not in _HELD_AT_THE_DEFAULT]
    # RE-AIMED BY THE REPAIR PASS OF LANDING 2b.6, after that landing
    # LOWERED it -- and a floor that goes down carries its reason, so
    # both moves are written here rather than one of them.
    #
    # These two numbers are a vacuity floor: a battery whose twins met
    # every fact would pass the check above while proving nothing. They
    # were eight lines over four distinct reasons, and the extra lines
    # were the DATE role's -- interior rungs landing outside their
    # bounds, and the two distinctness counts outside their envelope.
    # Landing 2b.6 part 2 repaired exactly that: the nine interior rungs
    # are pinned to their published values, measured exact in 54 of 54
    # runs where they had been missed in 54 of 54, so those lines no
    # longer exist to be counted, and the floor was dropped to six lines
    # over two reasons -- both of them one continuous column's, which
    # left the role this repository had just changed most contributing
    # nothing to the guard at all.
    #
    # So the battery gained a shape whose date-role line SURVIVES the
    # repair rather than the floor being left where the loss put it: a
    # column read jointly, whole dates beside real clock times, whose
    # `resolution_mix` the twin cannot bring back because every rank is
    # written with a time of day (residual R-P4-12). Measured on the
    # shipped battery: NINE lines over THREE reasons, the third being
    # that column's, at every one of the three seeds.
    #
    # The teeth of this check are NOT the two counts. They are the two
    # assertions below them: every line the battery produces must be one
    # the registry accounts for (`None not in reasons`), and the check
    # above holds the battery to reaching every role in the taxonomy. A
    # floor calibrated against a defect measures the defect, so it moves
    # when the defect is repaired; the accounting does not move.
    assert len(lines) >= 9, lines
    reasons = {_permitted(role, fact) for _case, role, fact, _name in lines}
    assert None not in reasons
    assert len(reasons) >= 3, reasons


def test_an_invented_miss_of_an_exact_fact_is_refused() -> None:
    """And the executable half is watched failing.

    `n_missing` is exact on every role and the plan authorizes nothing
    for it, so a run that filed a line about it would be refused. The
    same lookup that clears every real line above returns nothing here,
    which is what makes the check above a check rather than a formality.
    """
    assert _permitted("count", "n_missing") is None
    assert _permitted("datetime", "earliest") is None
    assert _permitted("free_text", "length.min") is None
    # ...while the lines the battery really produces are each cleared for
    # a reason the registry states.
    assert _permitted("count", "n_distinct") is not None
    assert _permitted("datetime", "n_distinct") is not None
    assert _permitted("categorical", "suppressed_levels") is not None


# -- and it goes red on every lowering this repository has made --------


# Each entry is (which document, the sentence, the fact it is about).
# The first four are the four lowerings, in the words the repository
# actually carried or in the same shape; the rest are the same move
# against obligations nobody has touched, so the guard is not a
# collection of special cases about one field.
LOWERINGS = (
    (
        "round 1, the outermost published value made REPORT-ONLY",
        CONTRACT,
        (
            "| `low_tail.boundary`, `high_tail.boundary` | REPORT-ONLY where "
            "the ordinal space has no room for the value |"
        ),
        ("datetime", "low_tail.boundary"),
    ),
    (
        "round 2, the outermost published value met as far as it could be",
        METHOD,
        (
            "**What remains.** A hand-made description can still publish a "
            "tail boundary no cell of its own recorded shape can show, and "
            "there the generator meets what it can, recounts the boundary "
            "from the written cell, and names it in the report."
        ),
        ("datetime", "high_tail.boundary"),
    ),
    (
        "round 3, the packing fallback, aimed at a fact it never reached",
        METHOD,
        (
            "An implementation MAY still fall back to a deterministic "
            "assignment for `n_whole` where no packing of whole groups meets "
            "every count, and name the miss in the report."
        ),
        ("numeric_unrepresentable", "n_whole"),
    ),
    (
        "round 4, the calendar's own end",
        METHOD,
        (
            "It still has one description the loader accepts and no cell can "
            "show: a tail boundary within one offset's distance of either "
            "year the canonical form runs between. That one is recounted "
            "from the written cell and named in the report."
        ),
        ("datetime", "low_tail.boundary"),
    ),
    (
        "a different obligation: the label levels",
        CONTRACT,
        (
            "Where the published counts leave no room, `levels` is "
            "APPROXIMATED for that column and the report names the achieved "
            "count."
        ),
        ("label", "levels"),
    ),
    (
        "a different obligation: the whole-number fact of a sign column",
        METHOD,
        (
            "Where the strata leave no cell for it, `n_positive` is not "
            "reproduced and the report says so."
        ),
        ("numeric_unrepresentable", "n_positive"),
    ),
    (
        "a different obligation: the column count of the document",
        CONTRACT,
        (
            "A document whose blocks disagree may have `n_columns` met as far "
            "as it can be, with the achieved count named in the report."
        ),
        ("document", "n_columns"),
    ),
    (
        "a different obligation: the offset a column of dates carries",
        METHOD,
        (
            "`time_precision` is REPORT-ONLY on a column the ladder cannot "
            "fill at that detail."
        ),
        ("datetime", "time_precision"),
    ),
)


@pytest.mark.parametrize(
    "why,path,added,key",
    LOWERINGS,
    ids=[entry[0] for entry in LOWERINGS],
)
def test_the_guard_reddens_on_every_lowering_this_repository_has_made(
    tmp_path: pathlib.Path,
    why: str,
    path: pathlib.Path,
    added: str,
    key: "tuple[str, str]",
) -> None:
    """Put each lowering back, in a scratch copy, and watch it go red.

    A guard nobody has watched fail is a guard nobody knows the reach
    of. Each sentence is written into a COPY of the document it belongs
    to, at the front, in the middle and at the end, and every placement
    has to come back as a statement about the fact it names. The three
    placements are the point: the round-2 lowering survived a guard that
    read one cell of one table because it stood four paragraphs below.
    """
    assert key not in dispositions.OPEN, (
        f"{why}: this fact is an open item, so the proof would be vacuous"
    )
    body = path.read_text(encoding="utf-8")
    blocks = body.split("\n\n")
    # Each case's copy is named by a digest of its own sentence (release 38's landing): `_statements` and `_read` are
    # cached by path, and under the suite recipe's `tmp_path_retention_policy=failed` a passed case's folder is freed
    # and its number given to the next case, so a copy named by place alone was read from the cache as the previous
    # case's sentence and two cases reported "nothing caught" (batches 4x to 4zy and releases 37 and 38).
    marked = hashlib.sha256(added.encode("utf-8")).hexdigest()[:16]
    for place in (0, len(blocks) // 2, len(blocks)):
        mutated = tmp_path / f"{path.stem}-{place}-{marked}.md"
        mutated.write_text(
            "\n\n".join(blocks[:place] + [added] + blocks[place:]),
            encoding="utf-8", newline="\n",
        )
        # The whole guard, not one helper: the mutated copy replaces its
        # own document in the scan, and the sentence has to come back as
        # a lowering nobody authorized -- which is what turns
        # `test_no_document_states_a_lesser_outcome_for_an_exact_fact`
        # red on the day such a sentence is written.
        caught = _scan(
            tuple(
                (name, mutated if other == path else other)
                for name, other in DOCUMENTS
            )
        )
        undecided = {
            found: statements
            for found, statements in caught.items()
            if found not in dispositions.OPEN
        }
        assert key in undecided, f"{why} at block {place}: nothing caught"


def test_the_guard_reddens_when_the_plan_itself_is_softened(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A future edit that quietly softens the ratified plan is caught.

    The registry is checked against P2-D6, so the last way to lower a
    bar without argument would be to lower P2-D6 and let everything
    agree with it again. Both mechanisms are exercised: a fact whose
    class the plan writes beside its name, and a fact whose bar the plan
    states in a sentence the registry quotes.
    """
    original = PLAN.read_text(encoding="utf-8")
    for before, after in [
        # The class beside the name.
        (
            "`n_zero`, `n_negative`, `std_unrepresentable`",
            "`n_zero` APPROXIMATED, `n_negative`, `std_unrepresentable`",
        ),
        # The sentence the registry quotes. The two ends it used to be
        # written against are published nowhere since stage 3, so the
        # softening is put to the ladder sentence the registry still
        # quotes on the same role -- a class weakened where the plan
        # states the bar in words rather than beside a name.
        (
            "`date_percentiles` interior rungs APPROXIMATED",
            (
                "`date_percentiles` interior rungs REPORT-ONLY on a column "
                "the construction cannot fill"
            ),
        ),
    ]:
        assert before in " ".join(original.split()), before
        softened = " ".join(original.split()).replace(before, after)

        # The real reader is captured before the patch: `_plan_regions`
        # now reads the Phase 3 plan as well, and a replacement that
        # reached for the patched name would call itself.
        def _softened(
            path: pathlib.Path,
            _body: str = softened,
            _real: "typing.Callable[[pathlib.Path], str]" = _flat,
        ) -> str:
            return _body if path == PLAN else _real(path)

        monkeypatch.setattr("test_p2c4f1_disposition_registry._flat", _softened)
        assert _plan_violations(dispositions.REGISTRY) != []
        monkeypatch.undo()


# -- round 5's eight scratch attacks, run against the new design -------
#
# Round 5 mutated a scratch copy eight ways and SIX survived all 19
# guard tests. Each one is reproduced below against the design that
# replaced the one it defeated, and each has to make at least one named
# check go red. The tests carry the reviewer's own descriptions so a
# reader can line them up with the attack table in
# `docs/plans/reviews/phase-2-code-review-round-5.md`.

# A genuine sentence of the ratified plan that says nothing whatever
# about `n_missing`. Round 5's two registry attacks each leaned on a
# quotation exactly like this one.
UNRELATED_PLAN_TEXT = "Domains are widened first"


def _with_document(
    tmp_path: pathlib.Path, relative: str, body: str
) -> "dict[str, pathlib.Path]":
    """The three documents, with one of them replaced by a scratch copy."""
    copy = tmp_path / pathlib.Path(relative).name
    copy.write_text(body, encoding="utf-8", newline="\n")
    substituted = dict(RELATIVE)
    substituted[relative] = copy
    return substituted


def _document_attack(
    tmp_path: pathlib.Path, relative: str, body: str
) -> "list[str]":
    """Which checks go red when one document is replaced by ``body``."""
    substituted = _with_document(tmp_path, relative, body)
    red: list[str] = []
    if _unsealed(substituted):
        red.append("the document seal")
    caught = _scan(
        tuple(
            (name, substituted[relative] if path == RELATIVE[relative] else path)
            for name, path in DOCUMENTS
        )
    )
    if any(key not in dispositions.OPEN for key in caught):
        red.append("the phrase scan")
    return red


CONTRACT_NAME = "docs/spec/profile-contract-v4.md"
METHOD_NAME = "docs/spec/generation-method-v1.md"
PLAN_NAME = "docs/plans/phase-2-generator.md"

# Eight hundred characters of ordinary specification prose, so a lesser
# statement can be stood further from a fact's name than the phrase
# scan's attribution window reaches.
FILLER = (
    "The rule above is stated once and applies to every column of the "
    "kind named, in the order the schema fixes, without regard to the "
    "seed the run was given or the order the rows were written in. "
) * 4


def test_attack_one_rephrasing_rather_than_keyword(
    tmp_path: pathlib.Path,
) -> None:
    """Round 5: a lesser outcome beside `latest`, in words nobody listed.

    "Added a sentence beside `latest` saying the generated value is
    permitted to differ and then governs, without using a `LESSER` tuple
    phrase." It survived, 19 passed. The sentence carries no listed
    vocabulary, so the phrase scan still cannot see it -- and it changes
    the matrix row it was written into, so the seal refuses the row.
    """
    body = CONTRACT.read_text(encoding="utf-8")
    mark = "which is the ratified plan's own wording."
    assert mark in body
    red = _document_attack(
        tmp_path,
        CONTRACT_NAME,
        body.replace(
            mark,
            mark
            + " Where the ordinal space is crowded the generated value is "
            "permitted to differ from the published one, and the "
            "generated value then governs.",
            1,
        ),
    )
    assert red, "the rephrased lowering was accepted"


def test_attack_two_moving_a_lowering_between_documents(
    tmp_path: pathlib.Path,
) -> None:
    """Round 5: a recognized lowering moved into the plan. It was caught.

    This one the old guard already stopped, and it still does -- by both
    checks now, since moving a sentence into a document also writes a
    passage nobody sealed.
    """
    red = _document_attack(
        tmp_path,
        PLAN_NAME,
        PLAN.read_text(encoding="utf-8")
        + "\n\nA description publishing an endpoint no cell of its own "
        "recorded shape can show has `latest` met as far as it could "
        "be, recounted from the written cell and named in the report.\n",
    )
    assert "the document seal" in red
    assert "the phrase scan" in red


def test_attack_three_distance_from_the_fact_name(
    tmp_path: pathlib.Path,
) -> None:
    """Round 5: `latest` stood more than the window from `may miss`.

    "Put `latest` more than 600 characters from a recognized `may miss`
    sentence." It survived, 19 passed. Distance is exactly what a seal
    does not measure.
    """
    red = _document_attack(
        tmp_path,
        METHOD_NAME,
        METHOD.read_text(encoding="utf-8")
        + f"\n\nG7.5 governs `latest` on every column. {FILLER} On such a "
        "column the published end may miss the written one, and the "
        "written one is what the report records.\n",
    )
    assert "the document seal" in red


def test_attack_four_nearest_name_attribution(
    tmp_path: pathlib.Path,
) -> None:
    """Round 5: a nearer report-only name captured the lowering.

    "Put a real lowering of `latest` beyond the 100-character together
    range and a closer `format may miss` phrase. The phrase was assigned
    to the report-only name." It survived, 19 passed. The seal does not
    attribute anything to anybody, so there is nothing to capture.
    """
    red = _document_attack(
        tmp_path,
        METHOD_NAME,
        METHOD.read_text(encoding="utf-8")
        + "\n\nG7.5 records that `latest` is written from the ordinal the "
        "interior ranks use, and the column's own `format` may miss the "
        "source family it named.\n",
    )
    assert "the document seal" in red


def test_attack_five_a_role_ambiguous_field_name(
    tmp_path: pathlib.Path,
) -> None:
    """Round 5: a class stated for a name whose class depends on the role.

    "Added 'For numeric roles, `n_distinct` is REPORT-ONLY when the
    ladder is crowded.'" It survived, 19 passed, because the phrase scan
    skips all three names that carry two classes between roles. The seal
    reads passages, not names, so the exclusion does not reach it.
    """
    red = _document_attack(
        tmp_path,
        CONTRACT_NAME,
        CONTRACT.read_text(encoding="utf-8")
        + "\n\nFor numeric roles, `n_distinct` is REPORT-ONLY when the "
        "ladder is crowded.\n",
    )
    assert "the document seal" in red


def _mutated_registry(**changes: object) -> "list[dispositions.Fact]":
    """The registry with one fact replaced, as a scratch copy in memory."""
    key = ("universal", "n_missing")
    return [
        fact._replace(**changes)  # type: ignore[arg-type]
        if (fact.group, fact.field) == key
        else fact
        for fact in dispositions.REGISTRY
    ]


def test_attack_six_editing_the_registrys_own_authorization() -> None:
    """Round 5: an authorization propped up by an unrelated plan sentence.

    "Authorized `n_missing` with the phrase `may miss` and quoted an
    unrelated exact sentence that already exists in the plan, then added
    '`n_missing` may miss'." It survived, 19 passed, because the
    authorization check only proved that some phrase and some plan text
    each existed. The authorization list is now one of the three sealed
    surfaces, so the edit is refused without anybody judging the
    quotation.
    """
    mutated = _mutated_registry(
        authorized=(("may miss", UNRELATED_PLAN_TEXT),)
    )
    assert UNRELATED_PLAN_TEXT in _flat(PLAN), "the quotation is genuine"
    marks = dispositions.judgment(mutated)
    assert marks != disposition_seal.JUDGMENT
    assert marks["authorizations"] != (
        disposition_seal.JUDGMENT["authorizations"]
    )
    # ...and a second, independent refusal: the authorization declares
    # no fact, no plan region and no lesser class, so the plan parse
    # rejects it whether or not anybody looks at the seal.
    assert any("n_missing" in line for line in _plan_violations(mutated))


def test_attack_seven_editing_the_registrys_own_disposition() -> None:
    """Round 5: a fact quietly moved to REPORT-ONLY in the registry.

    "Changed `n_missing` to REPORT-ONLY, supplied unrelated existing
    `plan_words`, and changed its contract row accordingly." It
    survived, 19 passed, because a quoted sentence bypassed the parse of
    the plan. Three independent checks refuse it now: the sealed class
    surface, the plan parse -- which no longer lets a quotation excuse a
    class the plan does not write beside that name -- and the contract
    matrix, which is compared against the registry in both directions.
    """
    mutated = _mutated_registry(
        disposition=dispositions.REPORT_ONLY,
        plan_words=UNRELATED_PLAN_TEXT,
    )
    marks = dispositions.judgment(mutated)
    assert marks["classes"] != disposition_seal.JUDGMENT["classes"]
    broken = _plan_violations(mutated)
    assert any("n_missing" in line for line in broken), broken
    # ...and the matrix disagrees, whichever side is edited: unchanged,
    # the contract still heads the row with the exact class.
    assert any("n_missing" in line for line in _matrix_violations(mutated))


def test_attack_eight_the_open_escape_hatch(
    tmp_path: pathlib.Path,
) -> None:
    """Round 5: an entry citing an item the newest record only mentions.

    "Added an `n_missing` lowering and OPEN[('universal', 'n_missing')] =
    'P2-C4-F1'. The lexicographically newest review already mentions that
    old item." It survived, 19 passed, and the reviewer noted it would
    survive again after the round-5 record landed, because a closure
    record has to name what it closed.

    Both halves are refused now. The item is parsed for its own round
    number, its heading and the verdict, so a closed item cannot carry an
    entry; and the lowering the entry would excuse is a passage nobody
    sealed.
    """
    number, text = _newest_review()
    assert "P2-C4-F1" in text, "the closure record names the closed item"
    stale = {("universal", "n_missing"): "P2-C4-F1"}
    assert _open_violations(stale, number, text) != []
    red = _document_attack(
        tmp_path,
        METHOD_NAME,
        METHOD.read_text(encoding="utf-8")
        + "\n\nOn a crowded column `n_missing` may miss the published "
        "count, and the report names it.\n",
    )
    assert "the document seal" in red


def test_attack_eight_again_with_an_item_of_the_current_round(
    tmp_path: pathlib.Path,
) -> None:
    """...and citing a CURRENT item does not open the hatch either.

    The round-number rule alone would still let somebody carry a new
    lowering under a genuinely open item of this round -- and the record
    that verifies closure necessarily names every open item. The second
    condition is what settles it: an entry may excuse only prose that
    was already sealed, and a lowering somebody has just written is not.
    """
    number, text = _newest_review()
    live = _items_left_open(number, text)
    assert live
    current = min(live)
    fresh = {("universal", "n_missing"): current}
    assert _open_violations(fresh, number, text) == []
    red = _document_attack(
        tmp_path,
        METHOD_NAME,
        METHOD.read_text(encoding="utf-8")
        + "\n\nOn a crowded column `n_missing` may miss the published "
        "count, and the report names it.\n",
    )
    assert "the document seal" in red
    assert "the phrase scan" in red


# -- what the guard covers, stated rather than left quiet ---------------


def test_the_three_names_prose_cannot_settle_are_named_and_no_others(
) -> None:
    """What the PHRASE SCAN does not cover, and what covers it instead.

    Three field names carry two classes between roles, so a sentence
    that does not say which role it means cannot be read: `n_distinct`
    and `n_distinct_folded` are exact on most roles and APPROXIMATED on
    a column of dates, and `n_rows` is the document's row count at the
    top level and a LOADER-ONLY echo inside a numeric block. Those three
    are checked where the role IS known -- the contract's per-role
    tables and the plan's per-role paragraphs, both read above -- and
    the seal covers them the same way it covers every other passage,
    which is what round 5's role-ambiguity attack goes through now. A
    fourth name joining them is a change in what the phrase scan can
    see, so the set is asserted rather than described.

    A FOURTH FROM LANDING 3b.4 (plan P4-D372) TO LANDING 3b.5's SECOND
    STEP (plan P4-D374): `minute_census` was EXACT-OBSERVABLE on a column
    of moments and LOADER-ONLY on a column of clock times until that step
    filled it there; EXACT-OBSERVABLE on both roles now, it is out of this
    set again.
    """
    assert AMBIGUOUS == {"n_distinct", "n_distinct_folded", "n_rows"}
    for name in sorted(AMBIGUOUS):
        holders = [
            fact for fact in dispositions.REGISTRY if fact.field == name
        ]
        assert len({fact.disposition for fact in holders}) > 1, name
        for group, section in dispositions.CONTRACT_SECTIONS.items():
            if (group, name) not in dispositions.BY_KEY:
                continue
            rows = _matrix()[section]
            assert any(name in names for names, _text in rows), (
                f"{group}/{name} is in no contract row"
            )


def test_the_scan_reaches_every_exact_fact_and_all_three_documents(
) -> None:
    """The vacuity floor for the scan itself.

    A scan that read no document, or covered a handful of fields, would
    pass every mutation above by accident. This asserts its reach: the
    two specifications and the plan, and a real inventory of facts whose
    class is exact.
    """
    exact = [
        fact
        for fact in dispositions.REGISTRY
        if fact.disposition in dispositions.EXACT
    ]
    assert len(exact) >= 70, len(exact)
    # Ten groups: Phase 2's nine, plus `affixed`, whose own facts the
    # Phase 4 plan disposes because the role did not exist when the
    # Phase 2 matrix was written.
    # Eleven since the clock role joined: its four exactly observable
    # facts are a group of their own, disposed by the Phase 4 plan
    # rather than by the version 4 matrix, which predates the role.
    # TWELVE since the JOINED role got a group at all (residual
    # R-P4-62): seven of its facts are exactly observable, and until
    # that landing this file registered none of them, so the role that
    # carries a blood pressure was bound by nothing here.
    # THIRTEEN since the COMPOUND role landed (residual R-P4-13): the
    # two counts of its split are exactly observable and are its own,
    # every other fact such a column publishes being a numeric or label
    # fact registered under the group whose block carries it.
    assert len({fact.group for fact in exact}) == 13
    for _name, path in DOCUMENTS:
        assert len(_statements(path)) > 150, path.name
    # ...and every document is really opened by the scan, which a
    # mistyped path would otherwise hide.
    counted = _scan((("plan", PLAN),))
    assert isinstance(counted, dict)


def test_the_registry_reaches_every_key_the_producer_emits() -> None:
    """The registry is not a list of the fields somebody remembered.

    The chain is: `test_every_key_the_producer_emits_has_a_disposition`
    in `test_p2c1f4_approximation_bounds.py` asserts that every key a
    genuine producer description carries is disposed by the contract's
    matrix, and the matrix check above asserts that the matrix is
    exactly this registry. So a key the producer publishes and the
    registry does not hold is caught by the pair. This asserts the
    second link is really there -- that the two checks name the same
    tables -- because a registry checked against nothing would satisfy
    every other test in this file.
    """
    matrix = _matrix()
    for group, section in dispositions.CONTRACT_SECTIONS.items():
        assert matrix[section], f"{group}: {section} has no rows"
    # EVERY registered group, with no group standing outside a matrix.
    # Until residual R-P4-25 closed, `affixed` and `clock` did: version
    # 4 had neither role, so both were excused here and held to the
    # Phase 4 plan alone. Version 6 gives each a sub-table and this set
    # is now the whole registry.
    assert set(dispositions.CONTRACT_SECTIONS) == {
        fact.group for fact in dispositions.REGISTRY
    }


# The words this register settles an entry with. A heading carrying any
# of them is not an open residual, whatever else it says. Checking for
# CLOSED alone was defeated by "RESOLVED" in review (P4-A1-R3-F3), so
# the vocabulary is written out and a heading is matched against all of
# it rather than against one word somebody happened to use.
_CLOSURE_WORDS = ("CLOSED", "RESOLVED", "SETTLED", "WITHDRAWN", "SUPERSEDED")


def test_the_phase_cannot_close_while_the_seal_is_paused() -> None:
    """A paused control may not outlive the phase that paused it.

    Owner ruling 2026-08-26 (plan amendment A-P4-46.2) paused the
    counted re-seal for the rest of Phase 4 and required it re-sealed
    once at the close. `dispositions.PAUSED_UNTIL_PHASE_CLOSE` says so
    in a comment, and a comment is not a control -- which is the defect
    this repository has now met often enough to stop writing.

    So the flag is READ. While it is True, no surface may describe
    Phase 4 as complete: the close is the act that lifts the pause, and
    a phase that closed with the pause still standing would leave a
    governing document unsealed with nothing recording it.
    """
    if not dispositions.PAUSED_UNTIL_PHASE_CLOSE:
        return
    charter = (REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    claimed = [
        line
        for line in charter.splitlines()
        if "Phase 4" in line and ("*Complete*" in line or "*Closed*" in line)
    ]
    assert not claimed, (
        "Phase 4 is described as finished while the disposition seal is "
        "still paused. Re-seal the whole tree and set "
        "PAUSED_UNTIL_PHASE_CLOSE to False before closing the phase: "
        + repr(claimed)
    )


# The identifier grammar, declared rather than guessed at. A residual
# name ends where a character outside this set begins; `.`, `-` and `_`
# are INSIDE it, so `R-P4-62.1`, `R-P4-62-a` and `R-P4-62_extra` are
# different names from `R-P4-62` and cannot answer for it. A one
# character `isalnum()` test admitted all three (review item
# P4-A1-R5-F3).
_NAME_CONTINUES = "-_."

# The state a register entry must SAY it is in. Inferring openness from
# the absence of enumerated closure synonyms was beaten by "FIXED",
# which is not a synonym anybody had listed -- and the next word would
# have beaten the list again (review item P4-A1-R5-F2). A positive
# token cannot be defeated by reaching for another word.
_OPEN_TOKEN = "— OPEN"


def _residual_register() -> str:
    """The Phase 4 plan's residual register, and nothing else.

    Scanning the whole plan let a bullet written anywhere in it answer
    for a register entry (review item P4-A1-R4-F4). The register is the
    P4-D13 section; it ends at the next top-level heading.

    EXACTLY ONE such heading may exist. An earlier duplicate section
    would shadow the real register, since this stops at the first one
    (review item P4-A1-R5-F3).
    """
    plan = PLAN4.read_text(encoding="utf-8")
    heading = "## P4-D13. Residuals"
    found = [
        line for line in plan.splitlines() if line.strip() == heading
    ]
    assert len(found) == 1, (
        f"the plan carries {len(found)} '{heading}' headings; the residual "
        "register has to be one anchored section, or an earlier duplicate "
        "shadows the real one"
    )
    start = plan.index(heading)
    return plan[start : plan.index("\n## ", start + 10)]


def _register_entries(register: str, residual: str) -> "list[str]":
    """Every WHOLE entry of the register opening with this exact name.

    What comes back is each entry's HEADING -- the bold run the entry
    opens with, read across line breaks, which is where this register
    puts an entry's state. Reading the whole block instead is wrong in
    the other direction: an entry's body legitimately says that OTHER
    residuals are closed, and that is not this entry's state.

    A heading split over two lines is still read whole, which is the
    bypass a line-anchored capture had (review item P4-A1-R4-F4). The
    name boundary is exact, so `R-P4-62a` cannot answer for
    `R-P4-62`.
    """
    found: list[str] = []
    opening = f"- **{residual}"
    for piece in register.split("\n- **")[1:]:
        whole = "- **" + piece
        if not whole.startswith(opening):
            continue
        rest = whole[len(opening) :]
        if rest[:1].isalnum() or rest[:1] in _NAME_CONTINUES:
            # `R-P4-62a`, `R-P4-62-a`, `R-P4-62_extra` and `R-P4-62.1`
            # are all different names from `R-P4-62`.
            continue
        close = whole.find("**", len("- **"))
        heading = whole if close == -1 else whole[: close + 2]
        found.append(" ".join(heading.split()))
    return found


def test_the_affixed_delegation_region_is_pinned_whole() -> None:
    """The delegation's PROSE is as normative as its cells, so it is pinned.

    Four rounds beat four checks on the cells (names, head class word,
    ordered class sequence, free prose beside the delegation), and the
    cells were closed to exactly the delegation phrase. Round 5 then
    put the same attack one paragraph up: a sentence in the head prose
    that lowers every row below it while naming no class at all.

    A vocabulary check cannot see that sentence -- that is what the
    previous four rounds demonstrated -- so the region is pinned by its
    own digest instead. Changing it is a deliberate act with a counted
    difference, which is exactly what the disposition seal asks of
    every governing passage; this is the same discipline applied to one
    region that has repeatedly been the target.
    """
    digest = hashlib.sha256(
        _affixed_region().encode("utf-8")
    ).hexdigest()
    assert digest == AFFIXED_REGION_DIGEST, (
        "the affixed delegation region changed. Its CELLS are checked "
        "mechanically, but its prose governs every row below it and no "
        "vocabulary check can see a lowering written in ordinary words "
        "(review item P4-A1-R5-F1). Read the difference, satisfy "
        "yourself it states no less than the numeric table it delegates "
        f"to, then move this digest in the same commit: {digest}"
    )


def test_every_matrix_table_is_claimed_by_a_registry_group() -> None:
    """A table the readers parse and nothing visits is not coverage.

    Review item P4-A1-R1-F1. Pointing the readers at version 6 made
    them parse section 9.4a, the joined role's own table -- and no
    group maps to it, so its eight rows are read and then checked by
    nothing. Deleting its `part_agreements` row, or lowering it from
    APPROXIMATED, moves no guard. The completeness walk cannot expose
    it either, because `reached == set(ROLE_SECTIONS)` compares the
    fixture against the map rather than against the contract.

    Before the migration the section was not parsed at all and the hole
    was equally open; what changed is that it now LOOKS covered. So the
    gap is named, with the residual that owes it, and this test is what
    stops a second one being added in silence.
    """
    claimed = set(dispositions.CONTRACT_SECTIONS.values())
    named = set(dispositions.SECTIONS_NO_GROUP_CLAIMS)
    orphaned = {
        heading
        for heading, rows in _matrix().items()
        if rows and heading not in claimed
    }
    assert orphaned == named, (
        "a matrix table is parsed and visited by no registry group: "
        f"{sorted(orphaned - named)}; and these are named as unclaimed "
        f"but are not: {sorted(named - orphaned)}"
    )
    # Every excuse cites a residual that is still OPEN, and this is
    # STRICT about the region, the identity and the state. Four
    # versions were beaten first (review items P4-A1-R2-F5,
    # P4-A1-R3-F3, P4-A1-R4-F4):
    #
    #   * checking the number appears anywhere stayed green forever,
    #     because a closure rewrites the heading and leaves the
    #     original text underneath;
    #   * checking the heading for "CLOSED" was beaten by "RESOLVED";
    #   * scanning the WHOLE PLAN let an open-looking bullet anywhere
    #     answer for a register entry that had been closed, and
    #     capturing one physical line let a heading split across two
    #     lines hide its own closure word;
    #   * a bare name boundary let `R-P4-62a` answer for `R-P4-62`.
    #
    # So: the P4-D13 register REGION only, the WHOLE bullet block, an
    # exact identifier boundary, and exactly one canonical entry whose
    # state must be OPEN.
    register = _residual_register()
    for heading, residual in dispositions.SECTIONS_NO_GROUP_CLAIMS.items():
        entries = _register_entries(register, residual)
        assert len(entries) == 1, (
            f"{heading} is excused by {residual}, and the P4-D13 register "
            f"carries {len(entries)} entries for that exact name. An excuse "
            "has to point at one canonical entry, or a closed one can "
            "answer for an open one"
        )
        assert _OPEN_TOKEN in entries[0], (
            f"{heading} is excused by {residual}, whose register entry "
            f"does not SAY it is open. Its heading is {entries[0][:90]!r} "
            f"and it has to carry {_OPEN_TOKEN!r}. Openness is asserted "
            "rather than inferred: reading the absence of closure words "
            "was beaten by a word nobody had listed"
        )
        settled = [
            word for word in _CLOSURE_WORDS if word in entries[0].upper()
        ]
        assert not settled, (
            f"{heading} is excused by {residual}, whose register entry is "
            f"marked {settled} while also claiming to be open -- the "
            "heading contradicts itself"
        )
    """A paused control may not outlive the phase that paused it.

    Owner ruling 2026-08-26 (plan amendment A-P4-46.2) paused the
    counted re-seal for the rest of Phase 4 and required it re-sealed
    once at the close. `dispositions.PAUSED_UNTIL_PHASE_CLOSE` says so
    in a comment, and a comment is not a control -- which is the defect
    this repository has now met often enough to stop writing.

    So the flag is READ. While it is True, no surface may describe
    Phase 4 as complete: the close is the act that lifts the pause, and
    a phase that closed with the pause still standing would leave a
    governing document unsealed with nothing recording it.
    """
    if not dispositions.PAUSED_UNTIL_PHASE_CLOSE:
        return
    charter = (REPO_ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    claimed = [
        line
        for line in charter.splitlines()
        if "Phase 4" in line and ("*Complete*" in line or "*Closed*" in line)
    ]
    assert not claimed, (
        "Phase 4 is described as finished while the disposition seal is "
        "still paused. Re-seal the whole tree and set "
        "PAUSED_UNTIL_PHASE_CLOSE to False before closing the phase: "
        + repr(claimed)
    )
