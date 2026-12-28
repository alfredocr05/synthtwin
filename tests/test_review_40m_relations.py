"""The outside review of release 40m, items 5 and 10: the relations zone's repeats and stays.

ITEM 5 (lane FIXJ1's repeats on the spill draw). A label the description publishes nothing of is drawn by its fit and
settled on the record's counts; lane FIXJ1 then copied, inside each twin person, an earlier row's class onto a later
row at the chance that brings the share of repeats to the record's, and settled the other rows again around the
copies. The copies read neither the census nor the fit: on 20,000 rows of 1,000 persons, a sequence 1 to 20 and a label
`start` on each person's first row (its fit reading the sequence: a chance of 1.0 at the first row and of nought
after), the twin held 1,000 `start` rows with the repeats off and 17,498 with them on, and the settle after the copies
gave up (a class filled past its count). Now a copy is taken only while its class keeps room in the settled census
and, where the fit holds its counts, only where the row's own fitted chance of the class reaches the class's floor
(`inside_relations.CopyRoom`, `COPIES_ADMITTED`); the settle after the copies settles a copy past its class's count as
any other row, and never gives up.

ITEM 10 (lane FIXH1's stays). The measure of how closely a patient's stays share a number copied a patient's list of
values at every stay and summed the patient's mean again for every value, twice: one patient going from 1,000 to 2,000
stays on the same 20,000 rows took the sums' element visits from about 2.2 to 8.2 million. Each list now grows in place
and each mean is summed once (`inside_relations.stay_fact` since lane SAME): work linear in the rows.

Every table is drawn from a seed at run time; nothing is committed. Each clause is red on its mutant.
"""

from __future__ import annotations

import json
import math
import random

import pytest

from synthtwin import inside_relations as R

# -- item 5: the copies take only what the census and the fit admit --------------------------------------------------

PERSONS, SIZE = 1000, 20


def _sequence_case() -> "tuple[dict[str, object], dict[str, R.Frame], list[str], list[list[int]], bytearray]":
    """The reviewer's table through the zone's own encoding and fit: 1,000 persons of 20 rows, a sequence 1 to 20, a
    label `start` on each person's first row and `item{person % 19}` on the other nineteen; the label's fit reads the
    sequence. Returns the label's entry, the fit's frames, the sequence's cells, each person's rows and the words."""
    people = [f"P{p}" for p in range(PERSONS) for _row in range(SIZE)]
    sequence = [f"{k + 1}" for _p in range(PERSONS) for k in range(SIZE)]
    label = ["start" if k == 0 else f"item{p % 19}" for p in range(PERSONS) for k in range(SIZE)]
    rows = len(people)
    persons = R.persons_of(people)
    numbered = R.encode(R.ColumnSpec("seq", 1, R.NUMBER, 0, (), ""), sequence, list(range(rows)), persons)
    labelled = R.encode(R.ColumnSpec("kind", 2, R.LABEL, 0, tuple(sorted(set(label))), ""), label, list(range(rows)),
                        persons)
    assert numbered is not None and labelled is not None
    frames: "dict[str, R.Frame]" = {}
    zone = R.fit_zone([numbered, labelled], rows, rows, persons.person, "patient", frames)
    entry = json.loads(json.dumps([each for each in zone["columns"] if each["name"] == "kind"][0]))  # type: ignore[union-attr]
    assert ["z", "seq"] in entry["value"]["terms"] and R.REPEAT_KEY in entry
    rows_of = [list(range(p * SIZE, (p + 1) * SIZE)) for p in range(PERSONS)]
    draw = random.Random(7)
    words = bytearray(draw.randrange(256) for _at in range(8 * rows))
    return entry, frames, sequence, rows_of, words


def _counts(cells: "list[str | None]", levels: "list[str]") -> "list[int]":
    held: "dict[str, int]" = {}
    for cell in cells:
        if cell is not None:
            held[cell] = held.get(cell, 0) + 1
    return [held.get(level, 0) for level in levels]


def test_the_repeats_keep_the_settled_census_and_the_rows_the_fit_decides(monkeypatch: pytest.MonkeyPatch) -> None:
    """With the repeats on, the label holds the record's counts exactly, `start` stands on the first rows alone (where
    the sequence puts it), and each person's later rows still repeat their item. MUTANT: `COPIES_ADMITTED` off (lane
    FIXJ1's copies) -- `start` copied down the persons (17,498 rows against 1,000) and the counts lost; MUTANT: the
    fit's floor not read by a copy -- `start` copied onto rows the sequence gives it no chance on."""
    entry, frames, sequence, rows_of, words = _sequence_case()
    rows = len(sequence)
    levels = [f"{level}" for level in entry["levels"]]  # type: ignore[union-attr]
    record = [int(count) for count in entry["counts"]]  # type: ignore[union-attr]
    monkeypatch.setattr(R, "SPILL_REPEATS", False)
    alone = R.draw_label(entry, frames, rows, words, set(levels), None, spill=True, persons_rows=rows_of)
    assert _counts(alone.cells, levels) == record
    monkeypatch.setattr(R, "SPILL_REPEATS", True)
    drawn = R.draw_label(entry, frames, rows, words, set(levels), None, spill=True, persons_rows=rows_of)
    assert _counts(drawn.cells, levels) == record, _counts(drawn.cells, levels)
    assert all(sequence[row] == "1" for row in range(rows) if drawn.cells[row] == "start")
    # ...and the later rows still repeat their items far more often than the draw alone gives (each class's copies
    # bounded by its count, so the record's share is reached only as far as the room allows): measured 14,745 of the
    # 18,000 rows after a person's second against 6,863.
    assert _repeated(drawn.cells, rows_of) >= _repeated(alone.cells, rows_of) + 0.3 * PERSONS * (SIZE - 2), (
        _repeated(drawn.cells, rows_of), _repeated(alone.cells, rows_of))


def _repeated(cells: "list[str | None]", rows_of: "list[list[int]]") -> int:
    """Rows after a person's second that repeat an item an earlier row of the person past the first holds."""
    return sum(1 for rows_ in rows_of for at in range(2, len(rows_))
               if cells[rows_[at]] in [cells[earlier] for earlier in rows_[1:at]])


def test_a_copy_never_fills_a_class_past_its_settled_count() -> None:
    """Every person's first row holds class 0 (1,000 rows, its whole count) and the later rows other classes; the
    repeats would copy class 0 down nearly every person. With the room, the copies of class 0 stay within its count,
    whatever the share asked. MUTANT: the room's count not read -- class 0 copied onto thousands of rows."""
    draw = random.Random("review-40m-room")
    levels = []
    for _p in range(PERSONS):
        levels += [0] + [1 + draw.randrange(19) for _row in range(SIZE - 1)]
    rows_of = [list(range(p * SIZE, (p + 1) * SIZE)) for p in range(PERSONS)]
    room = R.CopyRoom(list(levels), [levels.count(kind) for kind in range(20)])
    source = R.repeated_sources(levels, rows_of, 0.95, 12345, None, room)
    copied = [row for row in range(len(levels)) if source[row] != row]
    assert copied, "the repeats copied nothing"
    for kind in range(20):
        assert sum(1 for row in copied if levels[source[row]] == kind) <= room.room[kind], kind
    unbounded = R.repeated_sources(levels, rows_of, 0.95, 12345, None, None)
    assert sum(1 for row in range(len(levels)) if unbounded[row] != row and levels[unbounded[row]] == 0) > 3 * PERSONS


def test_the_settle_after_the_copies_never_gives_up() -> None:
    """Copies that hold a class past its count are settled as any other row: the counts come to the record's. MUTANT:
    the settle giving up where a class is past its count (release 40l's lane FIXJ1) -- nothing moves and the copies'
    counts stand."""
    rows = 2000
    entry: "dict[str, object]" = {
        "name": "kind", "kind": R.LABEL, "levels": ["a", "b"], "counts": [1000, 1000], "rest": 0, "level": R.ROW,
        "value": {"terms": [["one"]], "coefficients": [None, [0.0]]},
    }
    codes = [0] * 1500 + [1] * 500
    copies = [row - 1 if 1 <= row < 1500 else row for row in range(rows)]
    floor = R._spill_settled(entry, {}, rows, bytearray(8 * rows), 2, codes, None, None, copies, 0.0)
    assert floor == 0.0
    assert [codes.count(0), codes.count(1)] == [1000, 1000]


# -- item 10: the stays' closeness, in work linear in the rows -------------------------------------------------------


def _stays(stays_of_one: int) -> "tuple[list[str], list[int], list[int]]":
    """20,000 rows of 1,000 patients: patient 0 holds ``stays_of_one`` stays of one row, the others share the rest of the
    rows, two stays each; one number a stay."""
    draw = random.Random(f"review-40m-close-{stays_of_one}")
    units: "list[int]" = []
    owners: "list[int]" = []
    cells: "list[str]" = []
    for stay in range(stays_of_one):
        units += [stay]
        owners += [0]
        cells += [f"{draw.gauss(50.0, 10.0):.1f}"]
    left = 20_000 - stays_of_one
    unit = stays_of_one
    for patient in range(1, 1000):
        share = left // 999 + (1 if patient <= left % 999 else 0)
        base = draw.gauss(50.0, 10.0)
        for row in range(share):
            if row in (0, share // 2):
                unit += 1
                value = f"{base + draw.gauss(0.0, 2.0):.1f}"
            units += [unit]
            owners += [patient]
            cells += [value]
    return cells, units, owners


def _counted(monkeypatch: pytest.MonkeyPatch) -> "list[int]":
    seen = [0]
    real = math.fsum

    def counting(values: "list[float]") -> float:
        listed = list(values)
        seen[0] += len(listed)
        return real(listed)

    monkeypatch.setattr(R.math, "fsum", counting)
    return seen


def test_the_stays_closeness_is_linear_in_the_rows(monkeypatch: pytest.MonkeyPatch) -> None:
    """One patient's stays doubled on the same 20,000 rows: the sums' element visits stay within a few for each stay
    (linear in the stays, so in the rows), and the share is its definition's, on the stays' normal scores (lane SAME: the
    share a dealing reads is `inside_relations.stay_fact`'s; release 0.1.0 read the raw numbers, `close_share`). MUTANT:
    each patient's mean summed again for every value (release 40l's lane FIXH1) -- the visits grow with the square of the
    patient's stays (about 2.2 and 8.2 million)."""
    entry: "dict[str, object]" = {"name": "value", "kind": R.NUMBER}
    small, large = _stays(1000), _stays(2000)
    under = [R.stays_under([f"{unit}" for unit in units], owners) for _cells, units, owners in (small, large)]
    seen = _counted(monkeypatch)
    first = R.stay_fact(entry, small[0], under[0])
    at_small = seen[0]
    seen[0] = 0
    R.stay_fact(entry, large[0], under[1])
    at_large = seen[0]
    monkeypatch.undo()
    assert at_small <= 8 * (1000 + 2 * 999) and at_large <= 8 * (2000 + 2 * 999), (at_small, at_large)
    # ...the definition: the spread inside the patients of two stays or more over their whole spread, each about its mean.
    scores = R._stay_scores([float(small[0][row]) for row in under[0].rows])
    by: "dict[int, list[float]]" = {}
    for stay, owner in enumerate(under[0].owner):
        by.setdefault(owner, []).append(scores[stay])
    groups = [values for values in by.values() if len(values) >= 2]
    every = [value for values in groups for value in values]
    mean = math.fsum(every) / len(every)
    whole = math.fsum([(value - mean) * (value - mean) for value in every]) / (len(every) - 1)
    within = math.fsum([(value - math.fsum(values) / len(values)) * (value - math.fsum(values) / len(values))
                        for values in groups for value in values]) / sum([len(values) - 1 for values in groups])
    alike = first["alike"]
    assert isinstance(alike, float) and abs(alike - (1.0 - within / whole)) < 1e-9
