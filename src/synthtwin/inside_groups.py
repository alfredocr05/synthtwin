"""THE INSIDE RECORD'S GROUPS ZONE (lane ROWS-1): rows within groups, as rules kept on the protected computer.

WHAT WAS LOST, MEASURED (invented tables of 20,000 rows on the shipped
route, release 39). A table of several rows a person often groups them
again under a second key and writes rules inside each group that no
single column shows: the lines of a visit numbered 1, 2, 3 with exactly
one marked primary; one dose row a subject; a stay naming the same
person's previous stay. The twin kept each column on its own and the
person's number of rows, but a visit's key was spread over three or four
persons (one primary line a visit on 44 % of visits, real 100 %; lines
numbered 1..k on 8 %), 655 of 1,819 subjects lost their one dose row,
and a previous stay's pointer found a stay of the same person on no row
(any stay on 25 %, by chance). Code that keeps the primary line, takes
each visit's first line, keeps the baseline row or joins a stay to the
one before then found none or two on the twin.

WHAT THE ZONE KEEPS, measured inside at describe time on the rows of
whole persons (`Finder`, `see`, `finished`), only where the real table
keeps the rule on at least `RULE_SHARE` of its groups or rows (and, for
a rule chance alone could keep, where chance would break it: `_beats_chance`):

* `group`: a record-number column NESTED inside the person (each of its
  values one person's) that repeats -- a visit inside a patient; of
  several, the one whose groups hold the most rules (an order inside a
  visit) -- with the census of how a person's rows stand in its groups
  (`shapes`: for each number of rows a person holds, how many persons
  part them into groups of which sizes, the rarest pooled past
  `SHAPES_MOST`) and of the groups' sizes (`sizes`);
* `sequences`: a whole-number column that numbers each group's rows
  (or each person's) from 0 or from 1 -- a visit's line numbers;
* `flags`: a column one of whose spellings stands on EXACTLY ONE row of
  each group (a dose row a subject) or on AT MOST ONE (a primary line a
  visit may lack), and whether that row is the group's first;
* `distinct`: a column holding each value once in a group (a visit's
  codes);
* `constant`: a column holding one value on every row of a group and not
  of a person (a visit's department or day, an order's status);
* `pointers`: a record-number column whose cells are the same person's
  previous, next or first key of another record-number column -- a
  previous stay -- with how often it is written where such a key exists
  and where none does.

No row, no person, no record number, no value but a flag's spelling:
column names, counts of shapes and sizes, shares. Its size follows the
columns and the shapes kept, never the rows.

WHAT THE TWIN DOES WITH IT (`plan_of`, then `finishing`), after every
zone that moves a person's rows (`cli._twin_drawn`). (1) Each twin
person's rows, in the order they stand, are parted into groups by a
shape dealt from the census for its number of rows -- the one its own
rows' line numbers fill most -- and the twin's own values of the group
column (made up, never a real one), sorted, are dealt one a group in the
order the groups stand; where the description publishes how many values
hold each number of rows, the groups are cut from those sizes exactly.
(2) The ROWS' CONTENTS -- every column but the person, the group, the
pointers, a column the twin holds once a person, a date or clock column
and (where groups are nested) the columns the rows are sorted by --
move as a whole, so every relation inside a row stands: inside each
person, each group's rows take the person's contents matched to their
line numbers (the numbers then written from the rows' places); each
group gets at most (or exactly) one flagged content, on its first row
where the real one was first, and its values once each, by trades inside
the person first and then, only where the person cannot, with the person
nearest in its own level of the measurements that carry their person
(`levels_of`); a column held once a group is written once a group. (3)
Where contents crossed persons with no nested group, the rows are sorted
again as the record's order says. (4) A sequence of a person's rows in
row order is written as each row's place, and each pointer as the key of
the same person's previous, next or first group -- a made-up key the twin
already holds -- on as many rows as the twin held filled.

Guarantees: Python integers and the standard library alone; the one
seeded choice is a SplitMix64 hash of the seed (`inside_relations.mixed`),
no random source; every function a fixed function of its arguments; no
I/O; nothing printed. A zone this version did not write is read as none
(`read_zone`).
"""

import dataclasses
import math

from synthtwin import inside_order, inside_relations

ZONE = "groups"
VERSION = 1
# The share of a real table's groups (or rows) that must keep a rule for the zone to keep it.
RULE_SHARE = 0.95
# Groups of two rows or more a rule is read on, at least.
GROUPS_LEAST = 20
# A column's spellings read at most (a line number up to this many lines; a flag's are fewer).
CODES_MOST = 4096
FLAG_SPELLINGS_MOST = 12
# A rule a column may hold by chance (each value once in a group, a flag at most once) is the table's only where
# values dealt at random by the column's own shares would break it on at least this share of the groups of two
# rows or more (a distinct measurement of many values, a rare spelling), and the table breaks it on at most a
# `CHANCE_RATIO`-th of that share.
DISTINCT_CHANCE_LEAST = 0.01
FLAG_CHANCE_LEAST = 0.05
CHANCE_RATIO = 4
# The groups holding no flagged row a flagged content crossing persons is offered, at most (the nearest person taken).
NEAR_TRIES = 32
# The candidates a repeated value is offered for a trade, at most.
DISTINCT_TRIES = 256
# The nested keys whose groups' rules are read to choose the group, at most (the first ones, in the table's order).
NESTED_READ_MOST = 4
# The shapes of persons kept, at most; the rest are made from the groups' sizes.
SHAPES_MOST = 4096
# A line number of at most this many figures.
FIGURES_MOST = 6
GROUP = "group"
PERSON = "person"
LEVELS = (GROUP, PERSON)
PREVIOUS = "previous"
NEXT = "next"
FIRST = "first"
HOWS = (PREVIOUS, NEXT, FIRST)
_MASK64 = (1 << 64) - 1
_NOT_TEXT = "synthtwin reads a table's cells as text only."
_LETTERS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _bare(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError(_NOT_TEXT)
    return cell.strip()


def _whole(text: str) -> "int | None":
    """A cell's whole number where it is written in figures alone (at most `FIGURES_MOST`), else None."""
    if not text or len(text) > FIGURES_MOST:
        return None
    for character in text:
        if character not in "0123456789":
            return None
    return int(text)


def _hash(seed: int, salt: int, index: int) -> int:
    """A fixed whole-number hash of the seed, a salt and an index (SplitMix64's finaliser)."""
    return inside_relations.mixed((seed * 0x9E3779B97F4A7C15 + salt * 0xD1B54A32D192ED03 + index) & _MASK64)


# -- what the real table shows, read at describe time ---------------------------------------------------------------


@dataclasses.dataclass
class Finder:
    """The columns read so far on the rows of whole persons (`see`), for `finished`.

    ``owners`` is each read row's person (its place among the persons);
    ``keys`` holds each record-number column's cells on those rows, trimmed;
    ``coded`` each other column's cells as two-byte codes of its spellings
    (a column of more than `CODES_MOST` spellings is let go); ``offsets``
    the columns a count running from a person's own start may be read on
    (`see`'s ``offsets``; landing 40k).
    """

    person: str
    owners: "list[int]"
    keys: "dict[str, list[str]]" = dataclasses.field(default_factory=dict)
    coded: "dict[str, tuple[bytearray, list[str]]]" = dataclasses.field(default_factory=dict)
    names: "list[str]" = dataclasses.field(default_factory=list)
    offsets: "list[str]" = dataclasses.field(default_factory=list)


def finder(person: str, owners: "list[int]") -> Finder:
    """A finder for a table whose person column ``person`` names each read row's person in ``owners``."""
    return Finder(person, [owner for owner in owners])


def see(found: Finder, name: str, cells: "list[str]", rows: "list[int]", record_number: bool,
        holes: "frozenset[str] | set[str]" = frozenset(), offsets: bool = False) -> None:
    """Read one more column's cells on the finder's rows (``rows``: their places in the table, in order).

    A record-number column (``record_number``) keeps its trimmed cells, a
    cell its description counts absent (``holes``: a `.` for no key) read
    as blank, so a missing key is no group; any other keeps its spellings'
    codes while it has at most `CODES_MOST`. The person column itself is
    passed over. ``offsets``: a count running one by one from each person's
    own start may be read on this column (`_offset_sequence`) -- the caller
    says so only of a column of plain counts or measurements the twin
    writes as numbers, never of dates, clocks, ages, identifiers or a
    column a Safe Harbor rule holds (landing 40k: the census of starts
    holds real first values, and a day count's starts are real dates).
    Raises TypeError for a cell that is not text.
    """
    if name == found.person:
        return
    if offsets and name not in found.offsets:
        found.offsets += [name]
    if record_number:
        found.keys[name] = [_bare(cells[row]) if _bare(cells[row]) not in holes and cells[row] not in holes else ""
                            for row in rows]
        found.names += [name]
        return
    codes = bytearray(2 * len(rows))
    seen: "dict[str, int]" = {}
    spellings: "list[str]" = []
    at = 0
    for row in rows:
        cell = _bare(cells[row])
        if cell in seen:
            code = seen[cell]
        else:
            if len(spellings) >= CODES_MOST:
                return
            code = len(spellings)
            seen[cell] = code
            spellings += [cell]
        codes[at] = code & 255
        codes[at + 1] = code >> 8
        at += 2
    found.coded[name] = (codes, spellings)
    found.names += [name]


def hole_spellings(block: object) -> "frozenset[str]":
    """The spellings a published column block counts absent by their source (`missing_by_source`'s keys, a `.` for
    no key), read by subscript and type checks alone; none where it publishes none."""
    found: "set[str]" = set()
    spelled = block["missing_by_source"] if isinstance(block, dict) and "missing_by_source" in block else None
    if isinstance(spelled, dict):
        for each in spelled:
            if isinstance(each, str) and each:
                found |= {each}
    return frozenset(found)


def _code(codes: bytearray, place: int) -> int:
    return codes[2 * place] | (codes[2 * place + 1] << 8)


def _runs(owners: "list[int]", values: "list[str]") -> "tuple[list[int], dict[int, list[str]]]":
    """Each row's run among its person's rows (a run: consecutive rows of one value, blanks none) and each
    person's runs' values in row order. A blank cell's run is -1."""
    run_of: "list[int]" = []
    runs: "dict[int, list[str]]" = {}
    last: "dict[int, str]" = {}
    for place in range(len(owners)):
        owner = owners[place]
        value = values[place]
        if not value:
            run_of += [-1]
            continue
        if owner not in runs:
            runs[owner] = []
        if owner not in last or last[owner] != value:
            runs[owner] += [value]
            last[owner] = value
        run_of += [len(runs[owner]) - 1]
    return run_of, runs


def _pointer_rule(owners: "list[int]", pointer: "list[str]", key: "list[str]") -> "dict[str, object] | None":
    """How ``pointer`` names ``key``'s values: the same person's previous, next or first run of them, or None."""
    filled = [place for place in range(len(pointer)) if pointer[place]]
    if len(filled) < GROUPS_LEAST:
        return None
    run_of, runs = _runs(owners, key)
    whose: "dict[str, int]" = {}
    for place in range(len(key)):
        if key[place] and key[place] not in whose:
            whose[key[place]] = owners[place]
    hits = {PREVIOUS: 0, NEXT: 0, FIRST: 0}
    for place in filled:
        value = pointer[place]
        owner = owners[place]
        at = run_of[place]
        if value not in whose or whose[value] != owner or at < 0:
            continue
        held = runs[owner]
        if at > 0 and held[at - 1] == value:
            hits[PREVIOUS] += 1
        if at + 1 < len(held) and held[at + 1] == value:
            hits[NEXT] += 1
        if at > 0 and held[0] == value:
            hits[FIRST] += 1
    best = ""
    for how in HOWS:
        if hits[how] >= RULE_SHARE * len(filled) and (not best or hits[how] > hits[best]):
            best = how
    if not best:
        return None
    with_target = [0, 0]
    without_target = [0, 0]
    for place in range(len(pointer)):
        at = run_of[place]
        if at < 0:
            continue
        count = len(runs[owners[place]])
        has = at > 0 if best != NEXT else at + 1 < count
        tally = with_target if has else without_target
        tally[0] += 1
        tally[1] += 1 if pointer[place] else 0
    return {
        "how": best,
        "with_target": with_target[1] / with_target[0] if with_target[0] else 0.0,
        "without_target": without_target[1] / without_target[0] if without_target[0] else 0.0,
    }


def _partition(owners: "list[int]", values: "list[str] | None") -> "list[list[int]]":
    """The read rows in groups, each in row order: by ``values`` (blank cells in none), or by person."""
    groups: "dict[object, list[int]]" = {}
    order: "list[object]" = []
    for place in range(len(owners)):
        if values is None:
            key: object = owners[place]
        else:
            if not values[place]:
                continue
            key = values[place]
        if key not in groups:
            groups[key] = []
            order += [key]
        groups[key] += [place]
    return [groups[key] for key in order]


def _kept(ok: int, groups: int, big_ok: int, big: int) -> bool:
    return groups > 0 and big >= GROUPS_LEAST and ok >= RULE_SHARE * groups and big_ok >= RULE_SHARE * big


def _sequence_rule(codes: bytearray, spellings: "list[str]", groups: "list[list[int]]",
                   offsets: bool = False) -> "dict[str, object] | None":
    """Whether a column numbers each group's rows from 0 or from 1: its start and whether in row order, or None.

    ``offsets`` (a person's rows; lane FIXB1): where no such start is kept, whether the column numbers each person's
    rows in row order from a start of the person's own (`_offset_sequence`)."""
    found = _sequence_from_nought_or_one(codes, spellings, groups)
    if found is None and offsets:
        found = _offset_sequence(codes, spellings, groups)
    return found


# THE STARTS OF A COUNT THAT RUNS FROM A PERSON'S OWN START (lane FIXB1): an hour counter since admission whose first
# written hour is the person's own (1 for 61 per cent of an intensive care unit's patients, 2 to 300 for the rest), kept as how many
# persons start at each value, the rarest past this many values counted into the commonest.
OFFSET_STARTS_MOST = 64
# The salt of the seed's order the starts are dealt in (`offset_starts`), apart from the zone's other salts (1 to 4).
_OFFSET_SALT = 5


def _offset_sequence(codes: bytearray, spellings: "list[str]", groups: "list[list[int]]") -> "dict[str, object] | None":
    """Whether a column numbers each group's rows one by one in row order from a start of the group's own (lane FIXB1).

    ROUND 2 OF THE PUBLIC-DATA TRIALS: an intensive care unit's hourly table writes each
    patient's hours since admission one by one with no gap (1,500 of 1,500
    patients), from 1 for 916 of them and from a later hour for the rest;
    no start of 0 or 1 is the rule's (`_sequence_from_nought_or_one`), so
    the twin drew the hours one row at a time and the count ran without a
    gap for 0.1 % of its patients. Where at least `RULE_SHARE` of the
    groups, and of those of two rows or more, are written so, the rule is
    kept with `start` -1, `in_order` True and `starts`, the census of each
    group's first value as [value, groups] pairs rising (at most
    `OFFSET_STARTS_MOST`, the rest counted into the commonest): a census of
    the column's own first values, never a row or a person. None otherwise.
    A fixed function of the three; raises nothing.
    """
    numbers = [_whole(spelling) for spelling in spellings]
    ok = big = big_ok = 0
    starts: "dict[int, int]" = {}
    for group in groups:
        values: "list[int]" = []
        for place in group:
            value = numbers[_code(codes, place)]
            if value is None:
                values = []
                break
            values += [value]
        good = bool(values) and values == list(range(values[0], values[0] + len(values)))
        if good:
            ok += 1
            starts[values[0]] = (starts[values[0]] if values[0] in starts else 0) + 1
        if len(group) >= 2:
            big += 1
            big_ok += 1 if good else 0
    if not _kept(ok, len(groups), big_ok, big) or not starts:
        return None
    ranked = sorted((-starts[value], value) for value in starts)
    kept = {value: starts[value] for _negative, value in ranked[:OFFSET_STARTS_MOST]}
    commonest = ranked[0][1]
    for _negative, value in ranked[OFFSET_STARTS_MOST:]:
        kept[commonest] += starts[value]
    return {"start": -1, "in_order": True, "starts": [[value, kept[value]] for value in sorted(kept)]}


def offset_starts(rule: "dict[str, object]", persons: int, seed: int, lengths: "list[int] | None" = None,
                  most: "int | None" = None) -> "list[int]":
    """Each twin person's start of an offset sequence (`_offset_sequence`), in the persons' order (lane FIXB1).

    The census's starts dealt to ``persons`` persons in proportion to its
    counts (largest remainders, ties to the smaller start), then in an order
    of the seed (`_hash`). WITH ``lengths`` AND ``most`` (each person's
    number of rows, and the largest number the column may write: the
    twin's own drawn values' largest; landing 40k, the outside review's item
    5) the starts are dealt so no person's count runs past ``most``: the
    persons with the most rows first (ties in the seed's order), each taking,
    of the starts its rows fit after (start + rows - 1 at most ``most``),
    the one with the most persons left to take it (ties to the smaller
    start); a person no start with persons left fits takes the largest start
    that fits, or, where none fits, the smallest. Dealt independently of
    the rows, 500 persons of 30 rows from 1001 and 500 of 10 rows from
    1100 wrote a twin of mean 1062.4 for 1037.75 and 4,980 cells past the
    real largest, 1109; dealt so, the long persons take 1001 and the short
    1100. A fixed function of its arguments; raises ValueError for a census
    that is not one.
    """
    census = rule["starts"] if "starts" in rule else None
    if not isinstance(census, list):
        raise ValueError("internal check: an offset sequence holds its census of starts")
    pairs: "list[tuple[int, int]]" = []
    for item in census:
        if not isinstance(item, list) or len(item) != 2:
            raise ValueError("internal check: an offset sequence's census is pairs of numbers")
        pairs += [(_int(item[0]), _int(item[1]))]
    total = sum(count for _value, count in pairs)
    if total <= 0 or persons <= 0:
        return []
    given = [(count * persons) // total for _value, count in pairs]
    left = persons - sum(given)
    order = [at for _remainder, _value, at in sorted(
        (-((pairs[at][1] * persons) % total), pairs[at][0], at) for at in range(len(pairs)))]
    for at in order[:left]:
        given[at] += 1
    places = [place for _mark, place in sorted((_hash(seed, _OFFSET_SALT, place), place) for place in range(persons))]
    out = [0 for _place in range(persons)]
    if lengths is None or most is None or len(lengths) != persons:
        dealt: "list[int]" = []
        for at in range(len(pairs)):
            dealt += [pairs[at][0]] * given[at]
        for at in range(persons):
            out[places[at]] = dealt[at]
        return out
    rank = [0 for _place in range(persons)]
    for at in range(persons):
        rank[places[at]] = at
    for _negative, _rank, person in sorted((-lengths[one], rank[one], one) for one in range(persons)):
        rows = max(1, lengths[person])
        fits = [at for at in range(len(pairs)) if pairs[at][0] + rows - 1 <= most]
        open_fits = sorted((-given[at], pairs[at][0], at) for at in fits if given[at] > 0)
        if open_fits:
            chosen = open_fits[0][2]
            given[chosen] -= 1
        elif fits:
            chosen = sorted((-pairs[at][0], at) for at in fits)[0][1]
        else:
            chosen = sorted((pairs[at][0], at) for at in range(len(pairs)))[0][1]
        out[person] = pairs[chosen][0]
    return out


def _sequence_from_nought_or_one(codes: bytearray, spellings: "list[str]", groups: "list[list[int]]"
                                 ) -> "dict[str, object] | None":
    """Whether a column numbers each group's rows from 0 or from 1: its start and whether in row order, or None."""
    numbers = [_whole(spelling) for spelling in spellings]
    starts = [0, 0]
    for group in groups:
        least = -1
        for place in group:
            value = numbers[_code(codes, place)]
            if value is None:
                least = -1
                break
            least = value if least < 0 else min(least, value)
        if least in (0, 1):
            starts[least] += 1
    start = 1 if starts[1] >= starts[0] else 0
    ok = big = big_ok = ordered = 0
    for group in groups:
        values: "list[int]" = []
        for place in group:
            value = numbers[_code(codes, place)]
            if value is None:
                values = []
                break
            values += [value]
        good = bool(values) and sorted(values) == list(range(start, start + len(group)))
        ok += 1 if good else 0
        ordered += 1 if good and values == sorted(values) else 0
        if len(group) >= 2:
            big += 1
            big_ok += 1 if good else 0
    if not _kept(ok, len(groups), big_ok, big):
        return None
    return {"start": start, "in_order": ordered >= RULE_SHARE * len(groups)}


def _beats_chance(broken: int, by_chance: float, groups: int, least: float) -> bool:
    """Whether a rule is the table's and not chance's: dealt at random the column would break it on at least
    ``least`` of the ``groups`` (``by_chance`` groups expected), and the table breaks it on at most a
    `CHANCE_RATIO`-th of those."""
    return groups > 0 and by_chance >= least * groups and broken * CHANCE_RATIO <= by_chance


def _flag_rule(codes: bytearray, spellings: "list[str]", groups: "list[list[int]]") -> "dict[str, object] | None":
    """The spelling of a column standing on at most one row of each group (a primary flag a visit may lack), or on
    exactly one (a dose row a subject): its spelling, `least` (1 where every group holds one, else 0) and whether the
    flagged row is the group's first.

    EXACTLY ONE where at least `RULE_SHARE` of the groups, and of those of
    two rows or more, hold the spelling once. AT MOST ONE where at least
    that share hold it once or not at all, at least `GROUPS_LEAST` of
    those of two rows or more hold it once, and dealt at random by its own
    share the spelling would break the rule on at least `FLAG_CHANCE_LEAST`
    of those groups (the rule is the table's: a rare spelling stands once in a
    group by chance: `_beats_chance`). How many groups hold it is not a rule: the twin keeps
    the description's count of the spelling, so as many groups hold it as
    the real table's do.
    """
    if len(spellings) > FLAG_SPELLINGS_MOST or len(spellings) < 2:
        return None
    # One pass: each group's size, first spelling and how many rows hold each spelling.
    sizes: "list[int]" = []
    heads: "list[int]" = []
    tallies: "list[dict[int, int]]" = []
    flagged = [0 for _spelling in spellings]
    rows = 0
    for group in groups:
        tally: "dict[int, int]" = {}
        for place in group:
            code = _code(codes, place)
            tally[code] = (tally[code] if code in tally else 0) + 1
            flagged[code] += 1
        rows += len(group)
        sizes += [len(group)]
        heads += [_code(codes, group[0])]
        tallies += [tally]
    for _spelling, code in sorted([(spellings[each], each) for each in range(len(spellings))]):
        ok = big = big_ok = first = held = at_most = big_most = big_one = 0
        chance = 0.0
        share = flagged[code] / rows if rows else 0.0
        powers: "dict[int, float]" = {}
        for index in range(len(sizes)):
            count = tallies[index][code] if code in tallies[index] else 0
            size = sizes[index]
            ok += 1 if count == 1 else 0
            held += 1 if count == 1 else 0
            at_most += 1 if count <= 1 else 0
            first += 1 if count == 1 and heads[index] == code else 0
            if size >= 2:
                big += 1
                big_ok += 1 if count == 1 else 0
                big_most += 1 if count <= 1 else 0
                big_one += 1 if count == 1 else 0
                if size not in powers:
                    none = 1.0
                    for _row in range(size):
                        none *= 1.0 - share
                    powers[size] = none + size * share * (none / (1.0 - share) if share < 1.0 else 0.0)
                chance += powers[size]
        if _kept(ok, len(groups), big_ok, big):
            return {"spelling": spellings[code], "least": 1, "first": first >= RULE_SHARE * held}
        if (big_one >= GROUPS_LEAST and at_most >= RULE_SHARE * len(groups) and big_most >= RULE_SHARE * big
                and _beats_chance(big - big_most, big - chance, big, FLAG_CHANCE_LEAST)):
            return {"spelling": spellings[code], "least": 0, "first": first >= RULE_SHARE * held}
    return None


def _distinct_rule(codes: bytearray, spellings: "list[str]", groups: "list[list[int]]") -> bool:
    """Whether a column never holds one value twice in a group (a visit's codes) where chance would: at least
    `RULE_SHARE` of the groups of two rows or more hold their filled values once each, while values dealt at random by
    the column's own shares would break it on at least `DISTINCT_CHANCE_LEAST` of them, and the table on at most a
    `CHANCE_RATIO`-th of those (`_beats_chance`: a measurement of many values is distinct by chance and is not read
    as a rule)."""
    tally = [0 for _spelling in spellings]
    filled = 0
    for group in groups:
        for place in group:
            code = _code(codes, place)
            if spellings[code]:
                tally[code] += 1
                filled += 1
    if filled == 0:
        return False
    square = sum(count * count for count in tally) / (filled * filled)
    big = big_ok = 0
    chance = 0.0
    for group in groups:
        if len(group) < 2:
            continue
        values = [_code(codes, place) for place in group if spellings[_code(codes, place)]]
        big += 1
        big_ok += 1 if len(set(values)) == len(values) else 0
        alone = 1.0
        for count in range(1, len(values)):
            alone *= max(0.0, 1.0 - count * square)
        chance += alone
    return (big >= GROUPS_LEAST and big_ok >= RULE_SHARE * big
            and _beats_chance(big - big_ok, big - chance, big, DISTINCT_CHANCE_LEAST))


def _rules_at(found: Finder, levels: "dict[str, list[list[int]]]"
              ) -> "tuple[list[dict[str, object]], list[dict[str, object]], list[dict[str, object]]]":
    """Each coded column's sequence, else flag, else rule of distinct values, at the group's level before the
    person's (`levels` holds the partitions read)."""
    sequences: "list[dict[str, object]]" = []
    flags: "list[dict[str, object]]" = []
    distinct: "list[dict[str, object]]" = []
    for name in found.names:
        if name not in found.coded:
            continue
        codes, spellings = found.coded[name]
        found_one = False
        for level in LEVELS:
            if level not in levels or found_one:
                continue
            rule = _sequence_rule(codes, spellings, levels[level], level == PERSON and name in found.offsets)
            if rule is not None:
                rule["column"] = name
                rule["level"] = level
                sequences += [rule]
                found_one = True
        for level in LEVELS:
            if level not in levels or found_one:
                continue
            rule = _flag_rule(codes, spellings, levels[level])
            if rule is not None:
                rule["column"] = name
                rule["level"] = level
                flags += [rule]
                found_one = True
        for level in LEVELS:
            if level not in levels or found_one:
                continue
            if _distinct_rule(codes, spellings, levels[level]):
                distinct += [{"column": name, "level": level}]
                found_one = True
    return sequences, flags, distinct


def _constant_rule(codes: bytearray, spellings: "list[str]", groups: "list[list[int]]",
                   persons: "list[list[int]]") -> bool:
    """Whether a column holds one value on every row of a group (a visit's department, an order's status, a day) and
    not on every row of a person: at least `RULE_SHARE` of the groups of two rows or more hold one value, values dealt
    at random by the column's own shares would break it on at least `FLAG_CHANCE_LEAST` of them and the table breaks
    it on at most a `CHANCE_RATIO`-th of those (`_beats_chance`), and fewer than `RULE_SHARE` of the persons of two
    groups or more hold one value (a column held once a person is the person's, and stays on its rows)."""
    tally = [0 for _spelling in spellings]
    rows = 0
    for group in groups:
        for place in group:
            tally[_code(codes, place)] += 1
            rows += 1
    if rows == 0:
        return False
    shares = [count / rows for count in tally]
    big = big_ok = 0
    chance = 0.0
    powers: "dict[int, float]" = {}
    for group in groups:
        if len(group) < 2:
            continue
        big += 1
        head = _code(codes, group[0])
        big_ok += 1 if all(_code(codes, place) == head for place in group) else 0
        if len(group) not in powers:
            alike = 0.0
            for share in shares:
                power = 1.0
                for _row in range(len(group)):
                    power *= share
                alike += power
            powers[len(group)] = alike
        chance += powers[len(group)]
    if big < GROUPS_LEAST or big_ok < RULE_SHARE * big or not _beats_chance(big - big_ok, big - chance, big,
                                                                           FLAG_CHANCE_LEAST):
        return False
    several = alike_persons = 0
    for person in persons:
        if len(person) < 2:
            continue
        several += 1
        head = _code(codes, person[0])
        alike_persons += 1 if all(_code(codes, place) == head for place in person) else 0
    return several > 0 and alike_persons < RULE_SHARE * several


def _shape_census(units: "list[list[int]]", values: "list[str]", owners: "list[int]"
                  ) -> "tuple[list[list[object]], list[list[int]]]":
    """How the read rows of each unit (a person, or a group of a coarser key) stand in the groups ``values`` names,
    as the census of shapes (`[rows, [sizes in order], how many units]`, the rarest pooled past `SHAPES_MOST`) and the
    census of the groups' sizes (`[size, how many groups]`)."""
    del owners
    shapes: "dict[tuple[int, ...], int]" = {}
    sizes: "dict[int, int]" = {}
    for unit in units:
        held: "dict[str, int]" = {}
        order: "list[str]" = []
        for place in unit:
            value = values[place]
            if not value:
                continue
            if value not in held:
                held[value] = 0
                order += [value]
            held[value] += 1
        if not order:
            continue
        shape = tuple(held[value] for value in order)
        shapes[shape] = (shapes[shape] if shape in shapes else 0) + 1
        for size in shape:
            sizes[size] = (sizes[size] if size in sizes else 0) + 1
    ranked = [shape for _count, _rows, shape in sorted([(-shapes[shape], sum(shape), shape) for shape in shapes])]
    kept_shapes: "list[tuple[int, list[int], int]]" = [
        (sum(shape), [size for size in shape], shapes[shape]) for shape in ranked[:SHAPES_MOST]]
    pooled: "dict[int, int]" = {}
    for shape in ranked[SHAPES_MOST:]:
        pooled[sum(shape)] = (pooled[sum(shape)] if sum(shape) in pooled else 0) + shapes[shape]
    every_shape = kept_shapes + [(rows, [], pooled[rows]) for rows in pooled]
    census: "list[list[object]]" = [[rows, sizes_of, count] for rows, _less, sizes_of, count in
                                    sorted([(rows, -count, sizes_of, count) for rows, sizes_of, count in every_shape])]
    return census, [[size, sizes[size]] for size in sorted(sizes)]


def _parent_of(found: Finder, nested: "list[str]", group: str) -> str:
    """The first other nested key whose values each hold the rows of several of the group's values, every group's
    rows inside one of its values on at least `RULE_SHARE` of the groups: the key the group stands inside, or ""."""
    child = found.keys[group]
    for name in nested:
        if name == group:
            continue
        coarse = found.keys[name]
        inside: "dict[str, str]" = {}
        crossing = 0
        children_of: "dict[str, set[str]]" = {}
        for place in range(len(child)):
            value, outer = child[place], coarse[place]
            if not value or not outer:
                continue
            if value in inside:
                if inside[value] != outer and inside[value]:
                    inside[value] = ""
                    crossing += 1
            else:
                inside[value] = outer
            if outer not in children_of:
                children_of[outer] = set()
            children_of[outer] |= {value}
        if not inside or crossing > (1.0 - RULE_SHARE) * len(inside):
            continue
        if len(children_of) < len(inside) and any(len(children_of[outer]) >= 2 for outer in children_of):
            return name
    return ""


def finished(found: Finder) -> "dict[str, object] | None":
    """The groups zone the columns read say, or None where they hold no rule.

    Pointers first (a column naming another's values is no group of its
    own); then the first record-number column nested inside the person
    that repeats, with its shapes and sizes; then each other column's
    sequence or flag, at the group's level before the person's.
    """
    owners = found.owners
    if not owners:
        return None
    pointers: "list[dict[str, object]]" = []
    pointing: "set[str]" = set()
    for name in found.names:
        if name not in found.keys:
            continue
        best: "dict[str, object] | None" = None
        for other in found.names:
            if other == name or other not in found.keys:
                continue
            rule = _pointer_rule(owners, found.keys[name], found.keys[other])
            if rule is not None and best is None:
                best = rule
                best["column"] = name
                best["key"] = other
        if best is not None:
            pointers += [best]
            pointing = pointing | {name}
    nested: "list[str]" = []
    for name in found.names:
        if name not in found.keys or name in pointing:
            continue
        cells = found.keys[name]
        owner_of: "dict[str, int]" = {}
        count_of: "dict[str, int]" = {}
        crossing = 0
        for place in range(len(cells)):
            value = cells[place]
            if not value:
                continue
            if value in owner_of:
                count_of[value] += 1
                if owner_of[value] != owners[place] and owner_of[value] >= 0:
                    owner_of[value] = -1
                    crossing += 1
            else:
                owner_of[value] = owners[place]
                count_of[value] = 1
        if not count_of or max(count_of[value] for value in count_of) < 2:
            continue
        if crossing <= (1.0 - RULE_SHARE) * len(count_of):
            nested += [name]
    # ...THE NESTED KEY THE RULES STAND ON: of several (a visit and an order inside it), the one whose groups hold the
    # most rules (a result's line numbers are the order's), the one of more groups on a tie, the first where none
    # holds a rule (a key naming the person again is nested all the same).
    group = nested[0] if nested else ""
    leading = (-1, 0)
    for name in nested[:NESTED_READ_MOST] if len(nested) > 1 else []:
        partition = _partition(owners, found.keys[name])
        held = _rules_at(found, {GROUP: partition})
        score = (sum(len(rules) for rules in held), len(partition))
        if score[0] > 0 and score > leading:
            leading = score
            group = name
    zone: "dict[str, object]" = {"version": VERSION, "person": found.person, "group": group, "parent": ""}
    levels: "dict[str, list[list[int]]]" = {PERSON: _partition(owners, None)}
    if group:
        levels[GROUP] = _partition(owners, found.keys[group])
        # ...AND THE KEY THE GROUP STANDS INSIDE, where another nested key holds several of its groups (an order inside
        # a visit inside the person): the groups are then dealt inside its groups, each of those inside its person.
        parent = _parent_of(found, nested, group)
        if parent:
            zone["parent"] = parent
            parents = _partition(owners, found.keys[parent])
            zone["parent_shapes"], zone["parent_sizes"] = _shape_census(levels[PERSON], found.keys[parent], owners)
            zone["shapes"], zone["sizes"] = _shape_census(parents, found.keys[group], owners)
        else:
            zone["shapes"], zone["sizes"] = _shape_census(levels[PERSON], found.keys[group], owners)
    sequences, flags, distinct = _rules_at(found, levels)
    # ...and each other column holding one value a group (a visit's department, an order's status), where its person
    # holds more than one: written once a group in the twin.
    ruled = {f"{rule['column']}" for rule in sequences + flags + distinct}
    constant: "list[dict[str, object]]" = []
    if group:
        for name in found.names:
            if name in found.coded and name not in ruled:
                codes, spellings = found.coded[name]
                if _constant_rule(codes, spellings, levels[GROUP], levels[PERSON]):
                    constant += [{"column": name}]
    zone["sequences"] = sequences
    zone["distinct"] = distinct
    zone["flags"] = flags
    zone["constant"] = constant
    zone["pointers"] = pointers
    if not group and not sequences and not flags and not distinct and not pointers:
        return None
    return zone


def nested_keys(zone: object, found: Finder) -> "list[tuple[str, list[str]]]":
    """The record-number columns `finished` found nested inside the person, each with its cells on the finder's rows: the
    one that holds the other's groups first (a visit), then the groups' own (an order inside it). None without a group."""
    if not isinstance(zone, dict):
        return []
    names = [f"{zone[key]}" for key in ("parent", "group") if key in zone and zone[key]]
    return [(name, found.keys[name]) for name in names if name in found.keys]


# -- the zone read back ----------------------------------------------------------------------------------------------


def read_zone(zone: object, names: "list[str]") -> "dict[str, object] | None":
    """The zone as the twin reads it, or None where it is not one this version wrote about these columns."""
    if not isinstance(zone, dict) or "version" not in zone or zone["version"] != VERSION:
        return None
    for field in ("person", "group", "sequences", "flags", "distinct", "constant", "pointers"):
        if field not in zone:
            return None
    person, group = zone["person"], zone["group"]
    if not isinstance(person, str) or person not in names or not isinstance(group, str):
        return None
    if group and (group not in names or "shapes" not in zone or "sizes" not in zone):
        return None
    parent = zone["parent"] if "parent" in zone else None
    if not isinstance(parent, str) or (parent and (not group or parent not in names or "parent_shapes" not in zone
                                                   or "parent_sizes" not in zone)):
        return None
    for field in ("sequences", "flags", "distinct", "constant", "pointers"):
        if not isinstance(zone[field], list):
            return None
    for rule in zone["sequences"] + zone["flags"] + zone["distinct"] + zone["constant"]:
        if not isinstance(rule, dict) or "column" not in rule or rule["column"] not in names:
            return None
    for rule in zone["sequences"] + zone["flags"] + zone["distinct"]:
        if "level" not in rule or rule["level"] not in LEVELS or (rule["level"] == GROUP and not group):
            return None
    for rule in zone["flags"]:
        if "least" not in rule or rule["least"] not in (0, 1) or isinstance(rule["least"], bool):
            return None
    # ...an offset sequence's census of starts (lane FIXB1): pairs of whole numbers, on a person's rows in row order.
    for rule in zone["sequences"]:
        if "starts" not in rule:
            continue
        census = rule["starts"]
        if (rule["level"] != PERSON or "in_order" not in rule or rule["in_order"] is not True
                or not isinstance(census, list) or not census):
            return None
        for item in census:
            if (not isinstance(item, list) or len(item) != 2 or isinstance(item[0], bool) or isinstance(item[1], bool)
                    or not isinstance(item[0], int) or not isinstance(item[1], int) or item[1] < 1):
                return None
    if zone["constant"] and not group:
        return None
    for rule in zone["pointers"]:
        if not isinstance(rule, dict) or "column" not in rule or "key" not in rule or "how" not in rule:
            return None
        if rule["column"] not in names or rule["key"] not in names or rule["how"] not in HOWS:
            return None
    return zone


def columns_read(zone: "dict[str, object]") -> "list[str]":
    """The columns `plan_of` reads: the person, the group, each sequence and flag column, and a pointer to the
    group's own key (its count of filled cells sets how many rows stand after a person's first group)."""
    out = [f"{zone['person']}"]
    if zone["group"]:
        out += [f"{zone['group']}"]
    if "parent" in zone and zone["parent"] and f"{zone['parent']}" not in out:
        out += [f"{zone['parent']}"]
    for rule in typing_list(zone["pointers"]):
        if zone["group"] and rule["key"] == zone["group"] and f"{rule['column']}" not in out:
            out += [f"{rule['column']}"]
    for rule in (typing_list(zone["sequences"]) + typing_list(zone["flags"]) + typing_list(zone["distinct"])
                 + typing_list(zone["constant"])):
        name = f"{rule['column']}"
        if name not in out:
            out += [name]
    return out


def typing_list(value: object) -> "list[dict[str, object]]":
    """A zone's list of rules, each an object (the reader checked them)."""
    out: "list[dict[str, object]]" = []
    if isinstance(value, list):
        for each in value:
            if isinstance(each, dict):
                out += [each]
    return out




# -- the twin ---------------------------------------------------------------------------------------------------------


@dataclasses.dataclass
class Plan:
    """What `plan_of` decides.

    ``source``: for each row, the row whose content it takes (the cells of
    every moving column); ``group_cells``: the group column written again
    (None without a nested group); ``written``: for a sequence column, the
    rows whose cell is written anew after the move (a row no content of the
    right number reached); and what it cost: contents moved within a
    person, across persons, sequence cells written anew, groups left
    without their one flagged row or with more than one.
    """

    source: "list[int]"
    group_cells: "list[str] | None"
    written: "dict[str, dict[int, str]]"
    # The key the group stands inside, written again (None without one).
    parent_cells: "list[str] | None" = None
    within: int = 0
    across: int = 0
    rewritten: int = 0
    unmet: int = 0
    # Each row's person's own level of its measurements (`levels_of`), or [] where none is known.
    nearness: "list[float]" = dataclasses.field(default_factory=list)


def _persons(cells: "list[str]") -> "tuple[list[int], list[list[int]]]":
    """Each row's person (-1 for a blank key) and each person's rows in row order."""
    seen: "dict[str, int]" = {}
    owner_of: "list[int]" = []
    rows_of: "list[list[int]]" = []
    for row in range(len(cells)):
        key = _bare(cells[row])
        if not key:
            owner_of += [-1]
            continue
        if key not in seen:
            seen[key] = len(rows_of)
            rows_of += [[]]
        owner_of += [seen[key]]
        rows_of[seen[key]] += [row]
    return owner_of, rows_of


def _int(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("The inside record's groups zone holds a whole number where it does not.")
    return value


def _entries(value: object) -> "list[list[object]]":
    out: "list[list[object]]" = []
    if not isinstance(value, list):
        raise ValueError("The inside record's groups zone holds a list where it does not.")
    for each in value:
        if not isinstance(each, list):
            raise ValueError("The inside record's groups zone holds a list where it does not.")
        out += [each]
    return out


def _sizes_of(value: object) -> "list[int]":
    if not isinstance(value, list):
        raise ValueError("The inside record's groups zone holds a list where it does not.")
    return [_int(each) for each in value]


def _composed(rows: int, census: "list[tuple[int, int]]", total: int, seed: int, person: int) -> "list[int]":
    """Groups' sizes drawn from the census of sizes until they hold ``rows`` rows, the last cut to fit."""
    out: "list[int]" = []
    left = rows
    turn = 0
    while left > 0:
        size = 1
        if total > 0:
            mark = _hash(seed, 2, person * 1_000_003 + turn) % total
            running = 0
            for each, count in census:
                running += count
                if mark < running:
                    size = each
                    break
        size = max(1, min(size, left))
        out += [size]
        left -= size
        turn += 1
    return out


def _shapes_for(zone: "dict[str, object]", persons_of_rows: "dict[int, list[int]]", seed: int,
                fits: "dict[int, list[int]] | None" = None) -> "dict[int, list[int]]":
    """Each twin person's groups' sizes (by the person's place), dealt from the census for its number of rows:
    the shapes in their real proportions (largest remainders), each person's turn a fixed hash of the seed; a
    person whose number of rows the census pools or lacks takes sizes drawn from the census of sizes.

    THE SHAPE THAT FITS THE PERSON'S OWN ROWS. Where ``fits`` gives each
    person how many of its rows hold each line number (from the start), the
    person takes, among the shapes its number of rows has left, the one
    whose lines its own rows fill most (a shape of groups of 3 and 1 asks two
    first lines, one second and one third), so its rows' contents stay with
    it and fewer move to another person, the proportions standing."""
    by_rows: "dict[int, list[tuple[list[int], int]]]" = {}
    for entry in _entries(zone["shapes"]):
        rows = _int(entry[0])
        if rows not in by_rows:
            by_rows[rows] = []
        by_rows[rows] += [(_sizes_of(entry[1]), _int(entry[2]))]
    census = [(_int(entry[0]), _int(entry[1])) for entry in _entries(zone["sizes"])]
    total_sizes = sum(count for _size, count in census)
    out: "dict[int, list[int]]" = {}
    for rows in sorted(persons_of_rows):
        persons = persons_of_rows[rows]
        ordered = [person for _mark, person in sorted([(_hash(seed, 1, person), person) for person in persons])]
        dealt: "list[list[int]]" = []
        if rows in by_rows:
            entries = by_rows[rows]
            total = sum(count for _sizes, count in entries)
            if total > 0:
                quotas = [count * len(persons) // total for _sizes, count in entries]
                remainders = [at for _left, at in
                              sorted([(-(entries[at][1] * len(persons) % total), at) for at in range(len(entries))])]
                for at in remainders[: len(persons) - sum(quotas)]:
                    quotas[at] += 1
                for at in range(len(entries)):
                    dealt += [entries[at][0]] * quotas[at]
        if fits is not None and dealt:
            dealt = _fitted_shapes(dealt, ordered, fits)
        for place in range(len(ordered)):
            person = ordered[place]
            shape = dealt[place] if place < len(dealt) else []
            if not shape or sum(shape) != rows:
                shape = _composed(rows, census, total_sizes, seed, person)
            out[person] = [size for size in shape]
    return out


def _fitted_shapes(dealt: "list[list[int]]", ordered: "list[int]", fits: "dict[int, list[int]]"
                   ) -> "list[list[int]]":
    """The dealt shapes given again to the persons in their turn, each the left shape its own rows' line numbers
    fill most (the first such on a tie): the same shapes, so the same proportions."""
    kinds: "list[list[int]]" = []
    left: "list[int]" = []
    for shape in dealt:
        if kinds and kinds[-1] == shape:
            left[-1] += 1
        else:
            kinds += [shape]
            left += [1]
    asks: "list[list[int]]" = []
    for shape in kinds:
        wanted = [0 for _line in range(max(shape))]
        for size in shape:
            for line in range(size):
                wanted[line] += 1
        asks += [wanted]
    out: "list[list[int]]" = []
    for place in range(len(dealt)):
        person = ordered[place]
        held = fits[person] if person in fits else []
        best = -1
        score = -1
        for kind in range(len(kinds)):
            if left[kind] <= 0:
                continue
            wanted = asks[kind]
            filled = 0
            for line in range(min(len(wanted), len(held))):
                filled += min(wanted[line], held[line])
            if filled > score:
                best, score = kind, filled
        left[best] -= 1
        out += [kinds[best]]
    return out


def _value_order(values: "list[str]") -> "list[str]":
    """Different values in sorted order: as numbers where each is one, else as text."""
    numbers: "list[tuple[float, str]]" = []
    for value in values:
        number = inside_relations.number_of(value)
        if number is None:
            return sorted(values)
        numbers += [(number, value)]
    return [value for _number, value in sorted(numbers)]


def _combination(available: "dict[int, int]", total: int) -> "list[int]":
    """Sizes taken from ``available`` (size -> how many) adding up to ``total`` exactly, the fewest groups first (a
    bounded knapsack over whole numbers, each sum's best reached by a pointer back); where none adds up, those
    adding up to the most rows under ``total``."""
    if total <= 0:
        return []
    groups_at: "list[int]" = [-1 for _total in range(total + 1)]
    back: "list[tuple[int, int]]" = [(-1, 0) for _total in range(total + 1)]
    groups_at[0] = 0
    for size in sorted(available, reverse=True):
        if size <= 0 or size > total:
            continue
        for _copy in range(min(available[size], total // size)):
            for reach in range(total, size - 1, -1):
                before = groups_at[reach - size]
                if before >= 0 and (groups_at[reach] < 0 or before + 1 < groups_at[reach]):
                    groups_at[reach] = before + 1
                    back[reach] = (reach - size, size)
    for reach in range(total, -1, -1):
        if groups_at[reach] >= 0:
            out: "list[int]" = []
            used: "dict[int, int]" = {}
            while reach > 0:
                reach, size = back[reach]
                out += [size]
                used[size] = (used[size] if size in used else 0) + 1
            # ...a path whose pointers were moved by a later copy may take a size more often than it is left: then
            # none is taken (the caller pours the rows instead).
            return out if all(used[size] <= available[size] for size in used) else []
    return []


def _fitted(shapes: "dict[int, list[int]]", wanted: int, seed: int) -> None:
    """The shapes changed in place until they hold ``wanted`` groups -- two neighbouring groups merged, or the
    largest split -- a person at a time in a fixed order, so every value of the twin's group column is used once."""
    have = sum(len(shapes[person]) for person in shapes)
    order = [person for _mark, person in sorted([(_hash(seed, 3, person), person) for person in shapes])]
    turn = 0
    bound = 4 * len(order) + 4 * abs(have - wanted) + 8
    while have != wanted and order and turn < bound:
        person = order[turn % len(order)]
        turn += 1
        shape = shapes[person]
        if have > wanted and len(shape) >= 2:
            at = min([(shape[each] + shape[each + 1], each) for each in range(len(shape) - 1)])[1]
            shapes[person] = shape[:at] + [shape[at] + shape[at + 1]] + shape[at + 2 :]
            have -= 1
        elif have < wanted and max(shape) >= 2:
            at = -max([(shape[each], -each) for each in range(len(shape))])[1]
            half = shape[at] // 2
            shapes[person] = shape[:at] + [shape[at] - half, half] + shape[at + 1 :]
            have += 1


def _layout(value: str) -> str:
    """A value's layout: each figure read as `9`, each Latin letter as `a`, every other character as itself."""
    if not isinstance(value, str):
        raise TypeError(_NOT_TEXT)
    out = ""
    for character in value:
        out = out + ("9" if character in "0123456789" else "a" if character in _LETTERS else character)
    return out


def _nested(zone: "dict[str, object]", rows_of: "list[list[int]]", cells: "list[str]", seed: int,
            published: bool, fits: "dict[int, list[int]] | None" = None, aim: "tuple[str, int] | None" = None,
            holes: "frozenset[str]" = frozenset()) -> "tuple[list[str], list[list[int]]]":
    """The group column written again and the groups' rows.

    Each person's rows holding a value, in the order they stand, are parted
    into groups by the shape dealt from the real census for its number of
    rows, and the twin's own values (made up, never a real one), sorted,
    are dealt one a group in the order the groups stand, so a table sorted
    by the person, then the group, stays sorted, and as many values stand
    as the twin held. Which value holds how many rows is the twin's to
    choose; how many values hold each number of rows is a published fact
    where the description publishes it (``published``):

    * PUBLISHED: as many groups of each size as the twin's values hold that
      many rows (they hold what the description publishes). A group no size
      is left for, and its person's other such groups, are made again of the
      sizes left that add up to the same rows (the fewest groups); rows no
      sizes left add up to exactly take the sizes left over once every
      person had its turn, poured in turn, so a few groups may run from one
      person into the next (the census then stands exactly, a group's
      nesting gives way for those few).
    * NOT PUBLISHED (held back by the floor): the shapes as dealt, merged
      or split a person at a time until they hold as many groups as the
      twin's values -- unless the values are written in more than one
      layout, whose rows the description publishes: then each value keeps
      its own number of rows, as where the census is published.

    A cell the description counts absent (``holes``: a `.` for no key) is
    no value and stays where it stands. Where a blank person holds a value,
    the column is left as it stands.
    """
    count_of: "dict[str, int]" = {}
    held = [bool(_bare(cell)) and cell not in holes and _bare(cell) not in holes for cell in cells]
    for row in range(len(cells)):
        if held[row]:
            count_of[cells[row]] = (count_of[cells[row]] if cells[row] in count_of else 0) + 1
    filled: "list[list[int]]" = [[row for row in rows if held[row]] for rows in rows_of]
    if sum(len(rows) for rows in filled) != sum(count_of[value] for value in count_of):
        return [cell for cell in cells], []
    persons_of_rows: "dict[int, list[int]]" = {}
    for person in range(len(filled)):
        count = len(filled[person])
        if count:
            if count not in persons_of_rows:
                persons_of_rows[count] = []
            persons_of_rows[count] += [person]
    shapes = _shapes_for(zone, persons_of_rows, seed, fits)
    # Each person's pieces in the order they stand: (rows, group), a group's pieces adding up to its size.
    pieces: "dict[int, list[tuple[int, int]]]" = {}
    made = 0
    # ...a column whose values are written in more than one layout (four figures and five) keeps each value's own
    # number of rows, as where the census is published: the description publishes how many rows each layout holds.
    layouts = len({_layout(value) for value in count_of}) > 1
    if not published and layouts:
        published = True
    if not published:
        _fitted(shapes, len(count_of), seed)
        for person in shapes:
            pieces[person] = []
            for size in shapes[person]:
                pieces[person] += [(size, made)]
                made += 1
    else:
        left: "dict[int, int]" = {}
        for value in count_of:
            left[count_of[value]] = (left[count_of[value]] if count_of[value] in left else 0) + 1
        short: "dict[int, int]" = {}
        order = [person for _mark, person in sorted([(_hash(seed, 3, person), person) for person in shapes])]
        for person in order:
            pieces[person] = []
            for size in shapes[person]:
                if size in left and left[size] > 0:
                    pieces[person] += [(size, made)]
                    made += 1
                    left[size] -= 1
                else:
                    short[person] = (short[person] if person in short else 0) + size
        pending: "list[tuple[int, int]]" = []
        for _rows, person in sorted([(-short[person], person) for person in short]):
            combination = _combination({size: left[size] for size in left if left[size] > 0}, short[person])
            if sum(combination) != short[person]:
                pending += [(person, short[person])]
                continue
            for size in combination:
                pieces[person] += [(size, made)]
                made += 1
                left[size] -= 1
        pending = [(person, rows) for _mark, person, rows in
                   sorted([(_hash(seed, 4, person), person, rows) for person, rows in pending])]
        at = 0
        room = pending[0][1] if pending else 0
        for size in sorted([size for size in left for _copy in range(left[size])], reverse=True):
            remaining = size
            while remaining > 0 and at < len(pending):
                take = min(remaining, room)
                pieces[pending[at][0]] += [(take, made)]
                remaining -= take
                room -= take
                if room == 0:
                    at += 1
                    room = pending[at][1] if at < len(pending) else 0
            made += 1
    if aim is not None:
        _ends_fitted(pieces, aim, seed)
    rows_of_group: "list[list[int]]" = [[] for _group in range(made)]
    first_seen: "list[tuple[int, int]]" = []
    for person in range(len(filled)):
        if person not in pieces:
            continue
        at = 0
        for rows, group in pieces[person]:
            if not rows_of_group[group]:
                first_seen += [(filled[person][at] if at < len(filled[person]) else len(cells), group)]
            rows_of_group[group] += filled[person][at : at + rows]
            at += rows
    ordered = _value_order([value for value in count_of])
    # ...where the values stand in more than one layout, each group takes a value holding exactly its rows (the
    # sorted values of that size in the order the groups stand), so each value, and each layout, keeps its rows.
    by_size: "dict[int, list[str]]" = {}
    if layouts:
        for value in ordered:
            if count_of[value] not in by_size:
                by_size[count_of[value]] = []
            by_size[count_of[value]] += [value]
    taken_of: "dict[int, int]" = {}
    written = [cell for cell in cells]
    groups: "list[list[int]]" = []
    for _first, group in sorted(first_seen):
        members = rows_of_group[group]
        if not members:
            continue
        size = len(members)
        at = taken_of[size] if size in taken_of else 0
        if layouts and size in by_size and at < len(by_size[size]):
            value = by_size[size][at]
            taken_of[size] = at + 1
        else:
            value = ordered[len(groups)] if len(groups) < len(ordered) else ordered[-1]
        for row in members:
            written[row] = value
        groups += [members]
    return written, groups


def _number_at(cells: "list[str]", row: int) -> "int | None":
    return _whole(_bare(cells[row]))


def _spellings_of(cells: "list[str]") -> "dict[int, str]":
    """Each whole number's commonest spelling among the cells (the first met on a tie)."""
    tally: "dict[str, int]" = {}
    order: "list[str]" = []
    for cell in cells:
        if cell not in tally:
            tally[cell] = 0
            order += [cell]
        tally[cell] += 1
    out: "dict[int, str]" = {}
    best: "dict[int, int]" = {}
    for cell in order:
        number = _whole(_bare(cell))
        if number is not None and (number not in best or tally[cell] > best[number]):
            best[number] = tally[cell]
            out[number] = cell
    return out


def _sequence_dealt(plan: Plan, groups: "list[list[int]]", owner_of: "list[int]", cells: "list[str]", start: int,
                    name: str, seed: int) -> None:
    """Each group's rows given contents of its own person whose number runs from ``start`` in row order: a row keeps
    its own content where it holds the right number, then takes one of its person's that does; a row no such
    content reaches takes one of its person's left over, its number written anew at the end (`_sequence_written`).
    NO CONTENT LEAVES ITS PERSON here: a line number is the group's, so a content's other cells -- a person's own
    level of a measurement, its codes -- stay with the person, and only the number is written anew where the
    person's own rows do not hold it."""
    source = plan.source
    del seed
    wanted: "dict[int, int]" = {}
    slots: "list[int]" = []
    for group in groups:
        for place in range(len(group)):
            wanted[group[place]] = start + place
            slots += [group[place]]
    open_slots: "dict[int, dict[int, list[int]]]" = {}
    spare: "dict[int, dict[int, list[int]]]" = {}
    taken: "dict[int, int]" = {}
    for slot in slots:
        content = source[slot]
        value = _number_at(cells, content)
        if value == wanted[slot]:
            taken[slot] = content
            continue
        person = owner_of[slot]
        if person not in open_slots:
            open_slots[person] = {}
            spare[person] = {}
        if wanted[slot] not in open_slots[person]:
            open_slots[person][wanted[slot]] = []
        open_slots[person][wanted[slot]] += [slot]
        key = -1 if value is None else value
        if key not in spare[person]:
            spare[person][key] = []
        spare[person][key] += [content]
    for person in sorted(open_slots):
        still: "list[int]" = []
        for value in sorted(open_slots[person]):
            places = open_slots[person][value]
            mine = spare[person][value] if value in spare[person] else []
            for at in range(len(places)):
                if at < len(mine):
                    taken[places[at]] = mine[at]
                    plan.within += 1
                else:
                    still += [places[at]]
            if value in spare[person]:
                spare[person][value] = mine[len(places):]
        rest: "list[int]" = []
        for value in sorted(spare[person]):
            rest += spare[person][value]
        for at in range(min(len(still), len(rest))):
            taken[still[at]] = rest[at]
            plan.within += 1
    for slot in taken:
        source[slot] = taken[slot]
    if name not in plan.written:
        plan.written[name] = {}


def _sequence_written(plan: Plan, groups: "list[list[int]]", cells: "list[str]", start: int, name: str) -> None:
    """Each group's rows' numbers, once every content stands where it goes: a row whose content holds another number
    than its place in the group has its number written anew (`Plan.written`, counted in `Plan.rewritten`), so the
    lines run from ``start`` in row order on every group."""
    spelled = _spellings_of(cells)
    written: "dict[int, str]" = {}
    for group in groups:
        for place in range(len(group)):
            slot = group[place]
            number = start + place
            if _number_at(cells, plan.source[slot]) != number:
                written[slot] = spelled[number] if number in spelled else f"{number}"
    plan.written[name] = written
    plan.rewritten += len(written)


def _flag_first(plan: Plan, groups: "list[list[int]]", cells: "list[str]", spelling: str) -> None:
    """Each group's one flagged content brought to the group's first row, by a trade inside the group, where the real
    flagged row was the first (its line number then follows its place)."""
    source = plan.source
    for group in groups:
        for slot in group[1:]:
            if _bare(cells[source[slot]]) == spelling and _bare(cells[source[group[0]]]) != spelling:
                source[slot], source[group[0]] = source[group[0]], source[slot]
                break


# Marks, in what a trade must keep (`_content_key`), a column kept as it is written.
_AS_WRITTEN = "\x00as written"


def _content_key(plan: Plan, held: "list[tuple[str, list[str], bool, str]]", slot: int
                 ) -> "tuple[object, ...] | None":
    """What a trade must keep at a row: each sequence column's number, each flag dealt before's flagged state and the
    cell of each column a person's rows hold in an order of their own (`plan_of`'s ``coursed``), of
    the content the row holds; None for a row whose sequence number the plan writes anew (it is not traded)."""
    out: "list[object]" = []
    for name, column, is_flag, spelling in held:
        if name in plan.written and slot in plan.written[name]:
            return None
        cell = column[plan.source[slot]]
        out += [_bare(cell) if spelling == _AS_WRITTEN else _bare(cell) == spelling if is_flag
                else _number_at(column, plan.source[slot])]
    return tuple(out)


def _flag_dealt(plan: Plan, groups: "list[list[int]]", owner_of: "list[int]", cells: "list[str]", spelling: str,
                first: bool, held: "list[tuple[str, list[str], bool, str]]", least: int, seed: int) -> None:
    """Each group given at most one flagged row (exactly one where ``least`` is 1, as many groups as the twin's own
    flagged contents reach where it is 0, groups taking them in a fixed hashed order of the seed so no part of the
    file is favoured): a flagged content beyond a group's one traded for an unflagged
    content of a group holding none -- the same person's first, then any person's -- that holds the same number in
    every sequence column and the same state of every flag dealt before (``held``), into the group's first row
    where the real flagged row was the first. The flagged content a group keeps is its first row's there, else the
    one fewest rows could take; the contents fewest rows could take are traded first (a line 6 fits only a group of
    six lines or more, a line 1 any group). Groups the trade cannot reach are counted (`Plan.unmet`)."""
    source = plan.source
    needy: "list[int]" = []
    surplus: "list[tuple[int, list[int]]]" = []
    for index in range(len(groups)):
        group = groups[index]
        flagged = [slot for slot in group if _bare(cells[source[slot]]) == spelling]
        if not flagged:
            needy += [index]
        elif len(flagged) >= 2:
            surplus += [(group[0], flagged)]
    if not needy or not surplus:
        plan.unmet += (len(needy) if least else 0) + sum(len(flagged) - 1 for _head, flagged in surplus)
        return
    needy = [index for _mark, index in sorted([(_hash(seed, 21, index), index) for index in needy])]
    # The rows of the groups holding none, by what a trade must keep (a group's first row before its others where
    # the flagged row was the first: a flagged content of another line number, which no first row can take
    # without its line number running wrong, then stands on its own line in the group), the same person's apart.
    mine: "dict[tuple[object, ...], list[tuple[int, int]]]" = {}
    anyone: "dict[tuple[object, ...], list[tuple[int, int]]]" = {}
    offered: "list[tuple[int, int]]" = []
    for index in needy:
        offered += [(index, groups[index][0])]
    for index in needy:
        offered += [(index, slot) for slot in groups[index][1:]]
    for index, slot in offered:
        key = _content_key(plan, held, slot)
        if key is None:
            continue
        personal = (owner_of[slot],) + key
        if personal not in mine:
            mine[personal] = []
        mine[personal] += [(index, slot)]
        if key not in anyone:
            anyone[key] = []
        anyone[key] += [(index, slot)]
    extras: "list[tuple[int, int]]" = []
    for head, flagged in surplus:
        ranked: "list[tuple[int, int]]" = []
        for slot in flagged:
            key = _content_key(plan, held, slot)
            ranked += [(len(anyone[key]) if key is not None and key in anyone else 0, slot)]
        ranked = sorted(ranked)
        keep = head if first and head in flagged else ranked[0][1]
        extras += [(room, slot) for room, slot in ranked if slot != keep]
    served: "set[int]" = set()
    cursor: "dict[tuple[object, ...], int]" = {}
    for _room, extra in sorted(extras):
        key = _content_key(plan, held, extra)
        if key is None:
            plan.unmet += 1
            continue
        found: "tuple[int, int] | None" = None
        personal = (owner_of[extra],) + key
        if personal in mine:
            for index, slot in mine[personal]:
                if index not in served:
                    found = (index, slot)
                    break
        if found is None and key in anyone:
            listed = anyone[key]
            at = cursor[key] if key in cursor else 0
            while at < len(listed) and listed[at][0] in served:
                at += 1
            cursor[key] = at
            # ...of the next `NEAR_TRIES` groups holding none, the one whose person stands nearest the giving one
            # (`Plan.nearness`: a person's own level of its measurements), so a content crossing persons carries the
            # least of one person's level into another's.
            nearest = -1.0
            looked = 0
            step = at
            while step < len(listed) and looked < NEAR_TRIES:
                if listed[step][0] not in served:
                    looked += 1
                    gap = abs(plan.nearness[listed[step][1]] - plan.nearness[extra]) if plan.nearness else 0.0
                    if found is None or gap < nearest:
                        found, nearest = listed[step], gap
                step += 1
        if found is None:
            plan.unmet += 1
            continue
        index, slot = found
        moved = source[extra]
        source[extra] = source[slot]
        source[slot] = moved
        if owner_of[slot] == owner_of[extra]:
            plan.within += 1
        else:
            plan.across += 1
        served |= {index}
    if least:
        plan.unmet += len([index for index in needy if index not in served])


def _distinct_dealt(plan: Plan, groups: "list[list[int]]", owner_of: "list[int]", cells: "list[str]",
                    held: "list[tuple[str, list[str], bool, str]]") -> None:
    """Each group's filled values held once: a content repeating a value of its group traded for a content of
    another group -- the same person's first, then any person's -- that holds the same number in every sequence column
    and the same state of every flag (``held``), whose value the first group lacks and which lacks the moved one.
    Repeats no trade reaches within `DISTINCT_TRIES` candidates are counted (`Plan.unmet`)."""
    source = plan.source
    group_of: "dict[int, int]" = {}
    counts: "list[dict[str, int]]" = []
    for index in range(len(groups)):
        tally: "dict[str, int]" = {}
        for slot in groups[index]:
            group_of[slot] = index
            value = _bare(cells[source[slot]])
            if value:
                tally[value] = (tally[value] if value in tally else 0) + 1
        counts += [tally]
    by_key: "dict[tuple[object, ...], list[int]]" = {}
    mine: "dict[tuple[object, ...], list[int]]" = {}
    for group in groups:
        for slot in group:
            key = _content_key(plan, held, slot)
            if key is None:
                continue
            if key not in by_key:
                by_key[key] = []
            by_key[key] += [slot]
            personal = (owner_of[slot],) + key
            if personal not in mine:
                mine[personal] = []
            mine[personal] += [slot]
    cursor: "dict[tuple[object, ...], int]" = {}
    for index in range(len(groups)):
        for slot in groups[index]:
            value = _bare(cells[source[slot]])
            if not value or counts[index][value] < 2:
                continue
            key = _content_key(plan, held, slot)
            if key is None:
                plan.unmet += 1
                continue
            personal = (owner_of[slot],) + key
            # ...the same person's first, at most as many as are looked at (release 40's outside review, item 12: the
            # whole list had been made for every repeat, a square of a long person's rows).
            candidates: "list[int]" = []
            for each in mine[personal] if personal in mine else []:
                if group_of[each] != index:
                    candidates += [each]
                    if len(candidates) >= 2 * DISTINCT_TRIES:
                        break
            if key in by_key:
                listed = by_key[key]
                at = cursor[key] if key in cursor else 0
                for step in range(min(DISTINCT_TRIES, len(listed))):
                    candidates += [listed[(at + step) % len(listed)]]
                cursor[key] = (at + DISTINCT_TRIES) % max(1, len(listed))
            traded = False
            valid: "list[tuple[float, int, int]]" = []
            for place, other in enumerate(candidates[: 2 * DISTINCT_TRIES]):
                there = group_of[other]
                if there == index:
                    continue
                theirs = _bare(cells[source[other]])
                if (theirs and theirs in counts[index]) or value in counts[there]:
                    continue
                # ...the same person's first, then the person nearest the giving one (`Plan.nearness`).
                same = owner_of[other] == owner_of[slot]
                gap = 0.0 if same or not plan.nearness else abs(plan.nearness[other] - plan.nearness[slot])
                valid += [(gap, place, other)]
            for _gap, _place, other in sorted(valid)[:1]:
                there = group_of[other]
                theirs = _bare(cells[source[other]])
                moved = source[slot]
                source[slot] = source[other]
                source[other] = moved
                counts[index][value] -= 1
                counts[there][value] = 1
                if theirs:
                    counts[there][theirs] -= 1
                    if counts[there][theirs] == 0:
                        del counts[there][theirs]
                    counts[index][theirs] = 1
                if owner_of[other] == owner_of[slot]:
                    plan.within += 1
                else:
                    plan.across += 1
                traded = True
                break
            if not traded:
                plan.unmet += 1


def _line_fits(zone: "dict[str, object]", rows_of: "list[list[int]]", cells: "dict[str, list[str]]"
               ) -> "dict[int, list[int]] | None":
    """For the first sequence column numbering the group's rows: each person's count of rows holding each line
    number from the start (rows holding a group value only), or None where there is none."""
    group = f"{zone['group']}"
    for rule in typing_list(zone["sequences"]):
        name = f"{rule['column']}"
        if rule["level"] != GROUP or name not in cells or group not in cells:
            continue
        start = _int(rule["start"])
        out: "dict[int, list[int]]" = {}
        for person in range(len(rows_of)):
            counts: "list[int]" = []
            for row in rows_of[person]:
                number = _number_at(cells[name], row)
                if number is None or number < start or not _bare(cells[group][row]):
                    continue
                while len(counts) <= number - start:
                    counts += [0]
                counts[number - start] += 1
            out[person] = counts
        return out
    return None


def _pointer_aim(zone: "dict[str, object]", cells: "dict[str, list[str]]") -> "tuple[str, int] | None":
    """A pointer to the group's own key written on every row that has a group to name (the real share at or above
    `RULE_SHARE`, none where there is none): how it names one, and the twin's own count of filled pointer cells,
    which the rows standing after (or before) a person's first (or last) group should number."""
    group = f"{zone['group']}"
    for rule in typing_list(zone["pointers"]):
        name = f"{rule['column']}"
        if (not group or rule["key"] != group or name not in cells
                or float(f"{rule['with_target']}") < RULE_SHARE or float(f"{rule['without_target']}") >= 0.5):
            continue
        count = 0
        for cell in cells[name]:
            count += 1 if _bare(cell) else 0
        return f"{rule['how']}", count
    return None


def _ends_fitted(pieces: "dict[int, list[tuple[int, int]]]", aim: "tuple[str, int]", seed: int) -> None:
    """Each person's groups put in another order, in place, until the rows after its first group (before its last,
    for a pointer to the next) add up to the pointer's count: a larger or smaller group brought to the end it
    stands at, a person at a time in a fixed hashed order, persons holding a group that runs into another person
    left as they stand. The sizes and their census stand; only which group stands first moves."""
    how, wanted = aim
    last = how == NEXT
    whole: "dict[int, bool]" = {}
    seen: "dict[int, int]" = {}
    for person in pieces:
        for _rows, group in pieces[person]:
            seen[group] = (seen[group] if group in seen else 0) + 1
    for person in pieces:
        whole[person] = all(seen[group] == 1 for _rows, group in pieces[person])
    have = 0
    for person in pieces:
        if pieces[person]:
            end = pieces[person][-1] if last else pieces[person][0]
            have += sum(rows for rows, _group in pieces[person]) - end[0]
    order = [person for _mark, person in sorted([(_hash(seed, 5, person), person) for person in pieces])]
    for person in order:
        if have == wanted:
            break
        held = pieces[person]
        if not whole[person] or len(held) < 2:
            continue
        at_end = len(held) - 1 if last else 0
        # Bringing a group of `rows` to the end changes the count by the end's rows less its own.
        best = -1
        for place in range(len(held)):
            change = held[at_end][0] - held[place][0]
            if place == at_end or change == 0:
                continue
            if abs(have + change - wanted) < abs(have - wanted) and (
                    best < 0 or abs(have + change - wanted) < abs(have + held[at_end][0] - held[best][0] - wanted)):
                best = place
        if best >= 0:
            have += held[at_end][0] - held[best][0]
            held[at_end], held[best] = held[best], held[at_end]


def _first_of_each_group(plan: Plan, groups: "list[list[int]]", cells: "list[str]", name: str) -> None:
    """A date or clock column the real table holds once a group, which stays on its rows (a person's timeline): each
    group's rows written with its first row's cell, so a visit's lines share its day and, the groups standing in the
    timeline's order, the days still run in order."""
    written: "dict[int, str]" = {}
    for group in groups:
        for slot in group[1:]:
            if cells[slot] != cells[group[0]]:
                written[slot] = cells[group[0]]
    plan.written[name] = written


def _constant_dealt(plan: Plan, groups: "list[list[int]]", cells: "list[str]", name: str, seed: int) -> None:
    """Each group's rows given one value of a column the real table holds once a group: the value most of its
    contents hold (a tie by a fixed hash of the seed); then groups whose value stands on more rows than the column's
    own count of it take a value standing on fewer, the one most of their other contents hold first, the least sure
    groups first, so every value keeps its count of rows; rows no whole group can make up take the value they lack on
    as few groups as can be (counted in `Plan.unmet`). The cells are written anew (`Plan.written`); the rows' other
    cells stay."""
    source = plan.source
    wanted: "dict[str, int]" = {}
    chosen: "list[str]" = []
    tallies: "list[dict[str, int]]" = []
    for index in range(len(groups)):
        tally: "dict[str, int]" = {}
        for slot in groups[index]:
            value = cells[source[slot]]
            tally[value] = (tally[value] if value in tally else 0) + 1
            wanted[value] = (wanted[value] if value in wanted else 0) + 1
        best = max([(tally[value], -(_hash(seed, 51, index) ^ len(value)), value) for value in tally])
        chosen += [best[2]]
        tallies += [tally]
    have: "dict[str, int]" = {}
    for index in range(len(groups)):
        have[chosen[index]] = (have[chosen[index]] if chosen[index] in have else 0) + len(groups[index])
    # The least sure groups first: the smallest share of their rows holding the chosen value.
    order = [index for _share, _mark, index in sorted(
        [(tallies[index][chosen[index]] / len(groups[index]), _hash(seed, 52, index), index)
         for index in range(len(groups))])]
    for index in order:
        value = chosen[index]
        size = len(groups[index])
        if (have[value] if value in have else 0) - size < wanted[value]:
            continue
        lacking = [(-(tallies[index][other] if other in tallies[index] else 0), other) for other in wanted
                   if wanted[other] - (have[other] if other in have else 0) >= size]
        if not lacking:
            continue
        other = min(lacking)[1]
        have[value] -= size
        have[other] = (have[other] if other in have else 0) + size
        chosen[index] = other
    # ...the rows left over: a group of a value standing on too many rows gives them, row by row, to values lacking.
    lacking_values = [value for value in sorted(wanted) if wanted[value] - (have[value] if value in have else 0) > 0]
    lacking_rows = [wanted[value] - (have[value] if value in have else 0) for value in lacking_values]
    at = 0
    written: "dict[int, str]" = {}
    for index in order:
        value = chosen[index]
        extra = (have[value] if value in have else 0) - wanted[value]
        if extra <= 0 or at >= len(lacking_values):
            continue
        given = 0
        for slot in groups[index][::-1]:
            if given >= extra or at >= len(lacking_values):
                break
            written[slot] = lacking_values[at]
            lacking_rows[at] -= 1
            if lacking_rows[at] <= 0:
                at += 1
            given += 1
        have[value] -= given
        plan.unmet += 1
    for index in range(len(groups)):
        for slot in groups[index]:
            if slot not in written and cells[source[slot]] != chosen[index]:
                written[slot] = chosen[index]
    plan.written[name] = written


def plan_of(zone: "dict[str, object]", cells: "dict[str, list[str]]", seed: int, published: bool = True,
            nearness: "list[float] | None" = None, dated: "frozenset[str] | set[str]" = frozenset(),
            parent_published: bool = True, holes: "dict[str, frozenset[str]] | None" = None,
            coursed: "list[str] | tuple[str, ...]" = ()) -> Plan:
    """The groups made and the rows' contents dealt (see the module's account), read off the twin's own cells.

    ``cells`` holds the twin's cells of `columns_read`'s columns, every
    column of one length; ``published`` says whether the description
    publishes how many values of the group column hold each number of
    rows (`_nested`); ``nearness`` gives each row its person's own level of
    its measurements (`levels_of`), so a content crossing persons goes to the
    nearest; ``dated`` names the date and clock columns, which stay on their
    rows (a column of them held once a group takes its group's first day);
    ``holes`` gives the group's and its parent's spellings the description
    counts absent (no value, staying where they stand); ``coursed`` names the
    columns each person's rows hold in an order of their own (the number of a
    birth, the treatments of a crossover): contents change persons only where
    they hold the same cells of these, and the caller leaves these columns on
    their rows (`staying_columns`), so that order stands (plan P4-D703).
    Returns the plan; moves nothing itself. A fixed
    function of the zone, the cells and the seed. Raises ValueError on a
    zone that does not fit the cells.
    """
    person = f"{zone['person']}"
    if person not in cells:
        raise ValueError("The inside record's groups zone names a person column the twin does not hold.")
    rows = len(cells[person])
    owner_of, rows_of = _persons(cells[person])
    plan = Plan([row for row in range(rows)], None, {}, nearness=[value for value in nearness] if nearness else [])
    levels: "dict[str, list[list[int]]]" = {PERSON: rows_of}
    group = f"{zone['group']}"
    if group:
        if group not in cells:
            raise ValueError("The inside record's groups zone names a group column the twin does not hold.")
        units = rows_of
        parent = f"{zone['parent']}"
        if parent and parent in cells:
            # ...the key the group stands inside dealt first, its groups inside each person, then the group's inside
            # each of those (`parent_published`: its census of rows per value published, as `published` the group's).
            plan.parent_cells, units = _nested({"shapes": zone["parent_shapes"], "sizes": zone["parent_sizes"]},
                                               rows_of, cells[parent], seed, parent_published, None, None,
                                               holes[parent] if holes and parent in holes else frozenset())
        plan.group_cells, levels[GROUP] = _nested(zone, units, cells[group], seed, published,
                                                  _line_fits(zone, units, cells),
                                                  _pointer_aim(zone, cells) if units is rows_of else None,
                                                  holes[group] if holes and group in holes else frozenset())
    held: "list[tuple[str, list[str], bool, str]]" = [
        (name, cells[name], False, _AS_WRITTEN) for name in sorted(coursed) if name in cells]
    sequenced: "list[tuple[str, str, int]]" = []
    # A rule on a date or clock column is none here: those stay on their rows (a person's timeline), so no content
    # moved could keep it (a column of them held once a group takes its group's first day, below).
    for rule in typing_list(zone["sequences"]):
        name, level = f"{rule['column']}", f"{rule['level']}"
        if name not in cells or level not in levels or name in dated:
            continue
        if level == PERSON and rule["in_order"] is True:
            continue
        _sequence_dealt(plan, levels[level], owner_of, cells[name], _int(rule["start"]), name, seed)
        sequenced += [(name, level, _int(rule["start"]))]
    for rule in typing_list(zone["flags"]):
        name, level = f"{rule['column']}", f"{rule['level']}"
        if name not in cells or level not in levels or name in dated:
            continue
        _flag_dealt(plan, levels[level], owner_of, cells[name], f"{rule['spelling']}", rule["first"] is True, held,
                    _int(rule["least"]), seed)
        # ...one a person's own order holds stands where that order put it.
        if rule["first"] is True and name not in coursed:
            _flag_first(plan, levels[level], cells[name], f"{rule['spelling']}")
        held += [(name, cells[name], True, f"{rule['spelling']}")]
    for rule in typing_list(zone["distinct"]):
        name, level = f"{rule['column']}", f"{rule['level']}"
        if name not in cells or level not in levels or name in dated:
            continue
        _distinct_dealt(plan, levels[level], owner_of, cells[name], held)
    for rule in typing_list(zone["constant"]):
        name = f"{rule['column']}"
        if name in cells and GROUP in levels:
            if name in dated:
                _first_of_each_group(plan, levels[GROUP], cells[name], name)
            else:
                _constant_dealt(plan, levels[GROUP], cells[name], name, seed)
    # ...and each group's line numbers written last, from its place, wherever the content standing there holds another.
    for name, level, start in sequenced:
        _sequence_written(plan, levels[level], cells[name], start, name)
    return plan


def crossed(plan: Plan) -> bool:
    """Whether any content moved to another person's row."""
    return plan.across > 0


def finishing_columns(zone: "dict[str, object]") -> "list[str]":
    """The columns `finishing` reads: the person, each sequence of a person's rows in row order, each pointer and
    its key."""
    out = [f"{zone['person']}"]
    for rule in typing_list(zone["sequences"]):
        if rule["level"] == PERSON and rule["in_order"] is True and f"{rule['column']}" not in out:
            out += [f"{rule['column']}"]
    for rule in typing_list(zone["pointers"]):
        for field in ("key", "column"):
            if f"{rule[field]}" not in out:
                out += [f"{rule[field]}"]
    return out


def finishing(zone: "dict[str, object]", cells: "dict[str, list[str]]", seed: int) -> "dict[str, list[str]]":
    """The columns written last, once the rows stand in their final order: each sequence of a person's rows in row
    order written as the row's place among them, and each pointer as the key of the same person's previous, next
    or first run of its key column (`_pointers_written`: as many filled cells as the twin held, written by whole
    runs, as often as the real table wrote one) -- a key the twin already holds, never a real one. Returns only the
    columns that change. A fixed function of the zone, the cells and the seed."""
    person = f"{zone['person']}"
    owner_of, rows_of = _persons(cells[person])
    out: "dict[str, list[str]]" = {}
    for rule in typing_list(zone["sequences"]):
        name = f"{rule['column']}"
        if rule["level"] != PERSON or rule["in_order"] is not True or name not in cells:
            continue
        start = _int(rule["start"])
        # ...each person's own start where the count runs from one (lane FIXB1, `_offset_sequence`), dealt so no
        # person's count runs past the largest number the twin drew in the column (landing 40k, the outside review's
        # item 5: dealt independently of the persons' rows, long persons took late starts and wrote past it).
        drawn = [number for number in (_whole(_bare(cell)) for cell in cells[name]) if number is not None]
        starts = (offset_starts(rule, len(rows_of), seed, [len(rows) for rows in rows_of],
                                max(drawn) if drawn else None) if "starts" in rule else [])
        written = [cell for cell in cells[name]]
        spelled = _spellings_of(cells[name])
        for at, rows in enumerate(rows_of):
            for place in range(len(rows)):
                number = (starts[at] if starts else start) + place
                written[rows[place]] = spelled[number] if number in spelled else f"{number}"
        if written != cells[name]:
            out[name] = written
    for index, rule in enumerate(typing_list(zone["pointers"])):
        name, key = f"{rule['column']}", f"{rule['key']}"
        if name in cells and key in cells:
            written = _pointers_written(rule, owner_of, cells[key], cells[name], seed, index)
            if written != cells[name]:
                out[name] = written
    del rows_of
    return out


def _pointers_written(rule: "dict[str, object]", owner_of: "list[int]", keys: "list[str]", pointers: "list[str]",
                      seed: int, index: int) -> "list[str]":
    """One pointer column written from the rows as they stand (see `finishing`).

    The twin holds as many filled pointer cells as the description
    publishes (the description's twin's own count): a run of rows sharing
    a key -- a visit's lines, or one stay's row -- is written whole, the
    runs with a previous, next or first run of the same person taking that
    run's key, as many as the real share of them written allows and the
    count holds, in a fixed hashed order of the seed; a run with no such
    run takes one where the real table wrote one there (a pointer to a row
    outside the table), the twin's own pointer cell that names no key of
    the twin; every other row is left blank. A count the runs cannot meet
    exactly is met as nearly as whole runs allow, never with a pointer to
    the wrong row.
    """
    how = f"{rule['how']}"
    with_target = float(f"{rule['with_target']}")
    without_target = float(f"{rule['without_target']}")
    runs: "dict[int, list[str]]" = {}
    members: "list[list[int]]" = []
    target_of: "list[str]" = []
    last: "dict[int, int]" = {}
    run_index: "dict[tuple[int, int], int]" = {}
    for row in range(len(keys)):
        owner = owner_of[row]
        value = keys[row]
        if owner < 0 or not _bare(value):
            continue
        if owner not in runs:
            runs[owner] = []
        if owner not in last or runs[owner][-1] != value:
            runs[owner] += [value]
            run_index[(owner, len(runs[owner]) - 1)] = len(members)
            members += [[]]
            target_of += [""]
            last[owner] = len(members) - 1
        members[last[owner]] += [row]
    for owner in runs:
        held = runs[owner]
        for at in range(len(held)):
            target = at - 1 if how == PREVIOUS else (at + 1 if how == NEXT else (0 if at > 0 else -1))
            if 0 <= target < len(held):
                target_of[run_index[(owner, at)]] = held[target]
    count = 0
    for cell in pointers:
        count += 1 if _bare(cell) else 0
    targeted = [run for run in range(len(members)) if target_of[run]]
    rows_targeted = sum(len(members[run]) for run in targeted)
    wanted = rows_targeted if with_target >= RULE_SHARE else int(with_target * rows_targeted + 0.5)
    chosen = _whole_runs(members, targeted, min(count, wanted), seed, 31 + index)
    written = ["" for _cell in pointers]
    filled = 0
    for run in chosen:
        for row in members[run]:
            written[row] = target_of[run]
        filled += len(members[run])
    if without_target > 0.0 and filled < count:
        others = [run for run in range(len(members)) if not target_of[run]]
        rows_others = sum(len(members[run]) for run in others)
        known = {_bare(value) for value in keys}
        pool = [cell for cell in pointers if _bare(cell) and _bare(cell) not in known]
        orphans = _whole_runs(members, others, min(count - filled, int(without_target * rows_others + 0.5)),
                              seed, 41 + index)
        for place in range(min(len(orphans), len(pool))):
            for row in members[orphans[place]]:
                written[row] = pool[place]
    return written


def _whole_runs(members: "list[list[int]]", runs: "list[int]", rows: int, seed: int, salt: int) -> "list[int]":
    """Runs in a fixed hashed order of the seed holding ``rows`` rows in all, whole runs only: those that fit in
    turn, then the smaller ones that still fit."""
    order = [run for _mark, run in sorted([(_hash(seed, salt, run), run) for run in runs])]
    chosen: "list[int]" = []
    left = rows
    later: "list[int]" = []
    for run in order:
        if left <= 0:
            break
        if len(members[run]) <= left:
            chosen += [run]
            left -= len(members[run])
        else:
            later += [run]
    for run in later:
        if left <= 0:
            break
        if len(members[run]) <= left:
            chosen += [run]
            left -= len(members[run])
    return chosen


def owners_of(cells: "list[str]") -> "list[int]":
    """Each row's person, by the person column's cells (-1 for a blank key)."""
    return _persons(cells)[0]


def rule_columns(zone: "dict[str, object]") -> "set[str]":
    """The columns the zone's rules deal: each sequence, flag and column held once a group (their contents move
    whole, never anchored to a person)."""
    return {f"{rule['column']}" for rule in typing_list(zone["sequences"]) + typing_list(zone["flags"])
            + typing_list(zone["distinct"]) + typing_list(zone["constant"])}


def staying_columns(zone: "dict[str, object]", dated: "set[str]", sorted_by: "list[str]",
                    coursed: "list[str] | tuple[str, ...]" = ()) -> "set[str]":
    """The columns whose cells stay on their rows when contents move: the person, the nested group and each pointer
    (written again from the rows as they then stand), every date or clock column ``dated`` names (a person's
    timeline stays in its order), every column a person's rows hold in an order of their own (``coursed``, plan
    P4-D703: a flag brought to a stay's first row had turned the treatments A, B, C into B, A, C), and, where a
    group is nested, the columns the rows are sorted by (``sorted_by``). Every other column -- a record-number
    column too: an order's number, a column the description holds as record numbers -- is part of its row's content
    and moves with it."""
    out = {f"{zone['person']}"} | set(dated) | set(coursed)
    if zone["group"]:
        out |= {f"{zone['group']}"} | set(sorted_by)
    if "parent" in zone and zone["parent"]:
        out |= {f"{zone['parent']}"}
    for rule in typing_list(zone["pointers"]):
        out |= {f"{rule['column']}"}
    return out


# A column carries its person where at least this share of its variance lies between the twin's persons.
ANCHOR_SHARE = 0.25


def carries_its_person(cells: "list[str]", owners: "list[int]") -> bool:
    """Whether a column's cells carry their person in the twin: every named person's cell a number (or the column two
    spellings, read as 0 and 1, with no empty cell), and at least `ANCHOR_SHARE` of their variance between persons of
    two rows or more (a one-way analysis of variance; fewer than two such persons carry none). A column with an
    empty cell or a word follows its rows: whether a cell holds a number may stand with the row's other cells (a dose
    row's concentration, not measured). A person's own level of a measurement written on every row carries it."""
    spellings: "dict[str, int]" = {}
    for cell in cells:
        if len(spellings) <= 2:
            spellings[_bare(cell)] = 0
    as_two = len(spellings) == 2 and "" not in spellings
    order = sorted(spellings)
    groups: "dict[int, list[float]]" = {}
    for row in range(len(cells)):
        owner = owners[row]
        if owner < 0:
            continue
        bare = _bare(cells[row])
        value = (1.0 if bare == order[1] else 0.0) if as_two else inside_relations.number_of(bare)
        if value is None:
            # ...a cell that is no number (an empty cell, a word): its presence may stand with the row's other cells
            # (a dose row's concentration not measured), so the column follows its rows.
            return False
        if owner not in groups:
            groups[owner] = []
        groups[owner] += [value]
    kept = [groups[owner] for owner in groups if len(groups[owner]) >= 2]
    count = sum(len(values) for values in kept)
    if len(kept) < 2 or count <= len(kept):
        return False
    mean = sum(sum(values) for values in kept) / count
    within = 0.0
    between = 0.0
    squares = 0
    for values in kept:
        middle = sum(values) / len(values)
        for value in values:
            within += (value - middle) * (value - middle)
        between += len(values) * (middle - mean) * (middle - mean)
        squares += len(values) * len(values)
    within = within / (count - len(kept))
    between = between / (len(kept) - 1)
    size = (count - squares / count) / (len(kept) - 1)
    spread = (between - within) / size if size > 0 else 0.0
    if spread <= 0.0 or spread + within <= 0.0:
        return False
    return spread / (spread + within) >= ANCHOR_SHARE


def level_added(levels: "list[float]", cells: "list[str]", owners: "list[int]") -> bool:
    """Add one column's persons' own levels to ``levels`` (a row's person's mean, in units of the spread of persons'
    means), where the column carries its person (`carries_its_person`); whether it did. One column at a time, so a
    caller holds one column's cells at once."""
    if not carries_its_person(cells, owners):
        return False
    sums: "dict[int, list[float]]" = {}
    spellings = sorted({_bare(cell) for cell in cells})
    for row in range(len(cells)):
        owner = owners[row]
        if owner < 0:
            continue
        bare = _bare(cells[row])
        value = (1.0 if bare == spellings[-1] else 0.0) if len(spellings) == 2 else inside_relations.number_of(bare)
        if value is None:
            continue
        if owner not in sums:
            sums[owner] = [0.0, 0.0]
        sums[owner][0] += value
        sums[owner][1] += 1.0
    means = {owner: sums[owner][0] / sums[owner][1] for owner in sums}
    if len(means) < 2:
        return False
    centre = sum(means[owner] for owner in means) / len(means)
    spread = math.sqrt(sum((means[owner] - centre) * (means[owner] - centre) for owner in means) / len(means))
    if spread <= 0.0:
        return False
    for row in range(len(owners)):
        if owners[row] in means:
            levels[row] += (means[owners[row]] - centre) / spread
    return True


def levels_of(columns: "list[list[str]]", owners: "list[int]") -> "list[float]":
    """Each row's person's own level of the measurements that carry their person (`level_added`, summed over the
    columns); [] where no column carries its person. A content that must cross persons goes to the nearest person."""
    out = [0.0 for _row in range(len(owners))]
    used = False
    for cells in columns:
        used = level_added(out, cells, owners) or used
    return out if used else []


def crosses_persons(zone: "dict[str, object]") -> bool:
    """Whether the zone holds a rule whose trades may cross persons (a flag, values once a group): only then is a
    person's level read."""
    return bool(typing_list(zone["flags"]) or typing_list(zone["distinct"]))


def moved_cells(plan: Plan, name: str, cells: "list[str]", owners: "list[int]") -> "list[str] | None":
    """One moving column's cells after the plan (each row takes its source row's cell, a sequence's cells written
    anew where the plan says), or None where the column holds one cell a person (it stays) or nothing changes."""
    if held_once_a_person(cells, owners):
        return None
    out = [cells[plan.source[row]] for row in range(len(cells))]
    if name in plan.written:
        for row in plan.written[name]:
            out[row] = plan.written[name][row]
    return out if out != cells else None


def resorted(order: "dict[str, object]", keyed: "dict[str, list[str]]", owners: "list[int]"
             ) -> "tuple[list[int], list[int]]":
    """The rows of a named person, and the same rows in the record's order (`inside_order.permutation`, read off the
    twin's own cells ``keyed``); a row of a blank person stays where it stands."""
    free = [row for row in range(len(owners)) if owners[row] >= 0]
    return free, inside_order.permutation(order, keyed, free)


def held_once_a_person(cells: "list[str]", owners: "list[int]") -> bool:
    """Whether a column holds one cell on every row of each person (a person's arm, age at entry): it stays."""
    first: "dict[int, str]" = {}
    several = False
    for row in range(len(cells)):
        owner = owners[row]
        if owner < 0:
            continue
        if owner in first:
            several = True
            if first[owner] != cells[row]:
                return False
        else:
            first[owner] = cells[row]
    return several
