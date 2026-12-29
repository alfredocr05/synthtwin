"""Each date belongs to the patient, the stay or the row (lane DATES, plan P4-D640).

WHAT WAS LOST, MEASURED ON 0.1.0. A table of several rows a patient holds dates of three kinds: one a patient (a birth,
a death), one a stay (an admission, a discharge), one a row (a test, an operation). The dates zone (`inside_dates`) gave
the order in time to the first date of the file whether it moves within a patient or not, and drew every other date a
row at a time. With the birth date first, as most hospital tables have it, an invented table of operations came back
with 313 days between two operations of a patient against 53, one death date in a thousand dead patients against every
one, and, with the stay named, no stay of one admission date.

WHAT IS READ ON THE REAL TABLE (`levels_of`, `levels_by_key`, `zone_of`). The level of each date column: `PATIENT`
where at least `SHARE` of the patients of two dated rows or more hold one moment, `STAY` where the stays do, else `ROW`.
The stay is the column the person named; else the record number `inside_groups` finds nested in the patient, where a
date is that number's own; else the patient itself, where one of its dates stands among its rows (one operation, tests
before and after it: `_among_the_rows`). The dates zone then draws the dates that move within a patient first, so the
order in time stands on one of them. And, for the dates of a patient or a stay, one more zone of the dates zone's own
kind, read on a table of ONE LINE A PATIENT (or one a stay): the first and the last moment of the unit's rows, then the
unit's own dates, each kept as its distance from the one it stands beside (a birth before the first row, a death after
the last), or its own calendar, and tied to the other columns of that line and to how many rows the unit holds. With a
stay, the timeline of the patient is read over the stays, and the rows of a stay by how they follow each other
(`inside_dates.unit_line`): from its admission to its discharge where every row stands between two dates of the stay,
about its operation where they stand on both its sides. Last, each yes or no the days between two dates decide
(`inside_dates.cuts_of`: a death within thirty days), and, for a date some units lack or such a yes or no reads, what the
other columns of the unit's row beside it tell of who holds it and on which side of each cut it falls (`_told`, plan
P4-D648: the age and the urgency of a patient's last operation). What is kept is what the dates zone keeps, a model over
many patients -- quantile functions
(of a patient's or a stay's distances the means of eleven, `inside_dates._over_units`), shares, coefficients -- and
never a date, a patient or a row; the zone stands in the private record beside the other zones under its own version,
and the description knows nothing of it.

HOW THE TWIN IS WRITTEN (`write_dates_held` at the draw, `last_written` on the finished twin). The stays of a patient
first, one line each; their rows between; every other date of the row as before; then the patient's own dates, one line
a patient, drawn from the first and the last moment of the twin's own rows, and each written on all the rows of its
patient. A date some patients lack (a death) goes to those whose outcome says so (`inside_dates.filled_by`), and with no
such column to as many as in the real table (`_held_by_size`), those the columns of their row ask first; and each date
is put on the side of every cut those columns ask for (`_on_its_side`), so the yes or no that follows the dates goes with
the age as in the real table. A stay nobody named is dealt to the rows after the draw,
so its dates are drawn once more then (`rows_to_date`). On the finished twin the patients' dates are written from the
rows as every step left them, and the numbers that store the days between two dates, and the yes or no those days
decide, follow the dates. No real date is read: a patient of the twin is born a drawn distance before a made-up first
row. A shift of a real patient's dates is never made: the record holds none to shift.

A record without this zone (written by 0.1.0), or a table with no date of a patient or a stay, is drawn as before, byte
for byte. Zone G, as `inside_dates`: whole numbers and binary64 in a fixed order, no random source, no I/O.
"""

import dataclasses
import typing

from synthtwin import chain_walk, inside_dates, inside_relations, twinstore

ZONE = "date_levels"
VERSION = 1
PATIENT, STAY, ROW = "patient", "stay", "row"
# A date is a unit's where this share of the units of two dated rows or more hold one moment (the row-structure study's
# own share): one patient in fifty may write a birth date corrected on a later visit. Read on fewer units than `LEAST`
# (a transplant of twenty patients), each of them holds one, at least `FEW` of them.
SHARE = 0.98
LEAST = 30
FEW = 5
# A date column filled on fewer rows than this share of the fullest one does not head the patient's time; a date of a
# patient or of a stay that fewer of them hold is drawn after their others.
FILLED_ENOUGH = 0.5
# A twin's rows are written in time where a date rises on this share of a patient's neighbouring rows (`rows_to_date`).
IN_TIME = 0.9
# A patient's next row never begins before a date of the row before it (an operation before the last discharge) where the
# real rows do so on fewer than one pair in five hundred (`_rows_apart`).
APART = 0.998
# The step from one unit's draw to the next, a golden section of the whole (`_in_turn`).
EVEN = 0.6180339887498949
# How many times the units' dates are gone through to bring as many rows inside a cut as its label says (`_rows_as_labelled`).
ROUNDS = 8
# A label says who holds a date on the twin where it names as many units as hold the date in the real table, a fifth more
# or fewer (`_own_lines`).
NAMED_NEAR = 0.2
ABSENT = inside_dates.ABSENT
# The names a unit's own numbers go by among the columns a tie reads: no column of a table can take them.
_MARK = "\x00"
_ROWS_HELD = _MARK + "rows"
# A column of one value on all the rows of a unit (`_told`).
_WHOLE = "unit"


class LevelsError(ValueError):
    """A levels zone that cannot be read, in plain words naming no value."""


def end_name(name: str, side: int) -> str:
    """The name the first (-1) or the last (1) date of a unit's rows goes by in a level's zone."""
    return f"{_MARK}{'first' if side < 0 else 'last'} {name}"


def _gap_name(name: str) -> str:
    """The name the distance of a stay's date from the one it is chained to goes by among the columns a tie reads."""
    return f"{_MARK}gap {name}"


def _held_name(name: str) -> str:
    """The name the holding of one date goes by among the columns that tell who holds another (`_told`)."""
    return f"{_MARK}held {name}"


# -- the record read back --------------------------------------------------------------------------------------------


def _object(value: object) -> "dict[str, object]":
    if not isinstance(value, dict):
        raise LevelsError("The inside record's date levels hold an entry where they do not.")
    return typing.cast("dict[str, object]", value)


def _word(value: object) -> str:
    if not isinstance(value, str):
        raise LevelsError("The inside record's date levels hold a word where they do not.")
    return value


def _words(value: object) -> "list[str]":
    if not isinstance(value, list):
        raise LevelsError("The inside record's date levels hold a list where they do not.")
    return [_word(each) for each in value]


def zone_of_record(record: object) -> "dict[str, object] | None":
    """The levels zone of a loaded inside record; None where the record holds none (a record of 0.1.0, a table with no
    date of a patient or a stay) or one of another version, whose twin's dates are then drawn as before."""
    zones = record["zones"] if isinstance(record, dict) and "zones" in record else None
    if not isinstance(zones, dict) or ZONE not in zones or "dates" not in zones:
        return None
    zone = zones[ZONE]
    if not isinstance(zone, dict) or "version" not in zone or zone["version"] != VERSION:
        return None
    return typing.cast("dict[str, object]", zone)


def spread_of(zones: object) -> "dict[str, int]":
    """For each date of a patient or a stay, how many times (in thousandths) the variance of a count of the twin's rows
    is that of a draw made a row at a time (`_spread`, plan P4-D644): one birth stands on all of its patient's rows, so
    the rows of a weekday move by whole patients. {} for a record without the levels."""
    zone = zone_of_record({"zones": zones})
    wide = zone["spread"] if zone is not None and "spread" in zone else None
    return {name: wide[name] for name in wide if isinstance(wide[name], int)} if isinstance(wide, dict) else {}


def _spread(days: "list[int]", units: "list[int]", count: int) -> int:
    """The rows a date holds in each of `count` units, squared and summed, over all the rows it holds, in thousandths: a
    thousand where every unit holds it on one row."""
    held = [0] * count
    for row in range(len(units)):
        if days[row] != ABSENT:
            held[units[row]] += 1
    return (1000 * sum([many * many for many in held]) + sum(held) - 1) // max(1, sum(held))


def rows_to_date(record: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]", rows: int) -> "list[int] | None":
    """The order in which a twin's rows, as they stand once every zone that moves a patient's rows is done, are taken to
    draw the dates of its stays on them; None where the twin keeps the dates it has.

    Where the stays are dealt after the twin's draw (`levels_by_key`): the rows' own order where a patient's rows follow
    each other in time, by one of the dates written then, on `IN_TIME` of the pairs of neighbours (a file written as
    things happened); on a table sorted otherwise each patient's stays by the first of their dates, and each stay's rows
    by theirs, so what the draw dealt by time keeps its place in it. None where the twin does not hold the real table's
    number of stays (its rows were not dealt to them). Where the draw wrote the stays, the rows' own order if a stay now
    holds two of one of its dates (rows given to another patient since), else None."""
    zone = zone_of_record(record)
    if zone is None or zone["stays"] is None:
        return None
    dates = _object(_object(record["zones"])["dates"])
    owners, _held = _numbered(_cells(held, _word(zone["patient"]), rows))
    units, sizes = _numbered(_cells(held, _word(zone["stay"]), rows))
    units, count = _within(units, len(sizes), owners, 2)
    if zone["dealt"] is not True:
        for name in names_at(zone, STAY):
            days, ticks = inside_dates.moments_of_column(dates, name, _cells(held, name, rows))
            if _split(days, ticks, units, count)[1]:
                return list(range(rows))
        return None
    real = _object(zone["stays"])["rows"]
    if not isinstance(real, int) or abs(count - real) > (1.0 - SHARE) * real:
        return None
    timed: "tuple[list[int], list[int]] | None" = None
    for name in [_word(zone["anchor"])] + names_at(zone, STAY):
        if not name:
            continue
        moments = inside_dates.moments_of_column(dates, name, _cells(held, name, rows))
        pairs, rising = _rising(moments, owners)
        if pairs and rising >= IN_TIME * pairs:
            return list(range(rows))
        timed = moments if timed is None else timed
    return _by_time(timed, owners, units, count) if timed is not None else None


def _by_time(moments: "tuple[list[int], list[int]]", owners: "list[int]", units: "list[int]", count: int) -> "list[int]":
    """Rows patient by patient, a patient's stays by the first date of a column they hold and a stay's rows by theirs, a
    row of no date after the others."""
    late = (1, 0, 0)
    places = [(0, day, tick) if day != ABSENT else late for day, tick in zip(moments[0], moments[1])]
    first = [late] * count
    for row, unit in enumerate(units):
        first[unit] = min(first[unit], places[row])
    return [each[-1] for each in sorted((owners[row], first[units[row]], units[row], places[row], row)
                                        for row in range(len(units)))]


def _rising(moments: "tuple[list[int], list[int]]", owners: "list[int]") -> "tuple[int, int]":
    """The pairs of dated rows that follow each other within a patient, and those of them that do not go back in time."""
    last: "dict[int, tuple[int, int]]" = {}
    pairs = rising = 0
    for row, moment in enumerate(zip(moments[0], moments[1])):
        if moment[0] == ABSENT:
            continue
        if owners[row] in last:
            pairs += 1
            rising += 1 if moment >= last[owners[row]] else 0
        last[owners[row]] = moment
    return pairs, rising


def names_at(zone: "dict[str, object]", level: str) -> "list[str]":
    """The date columns of one level (`PATIENT`, `STAY`, `ROW`), in the order the dates zone draws them."""
    levels = _object(zone["levels"])
    return [name for name in levels if levels[name] == level]


def rows_zone(record: "dict[str, object]", dealt: bool = True) -> "dict[str, object] | None":
    """The dates zone the steps after the draw read a twin's rows by: without the dates of the patient, which
    `patients_written` writes last, and with the dates of the stay, and the one its rows are placed by, handed to it (a
    step may read them and never move them). ``dealt`` False asks for the one a step reads before the stays that are
    dealt after the draw are: their dates are rows' dates still. The record's own dates zone where it holds no levels;
    None where it holds no dates zone."""
    zones = record["zones"] if "zones" in record else None
    dates = zones["dates"] if isinstance(zones, dict) and "dates" in zones else None
    if not isinstance(dates, dict):
        return None
    zone = zone_of_record(record)
    if zone is None:
        return typing.cast("dict[str, object]", dates)
    if zone["dealt"] is True and not dealt:
        return _without(typing.cast("dict[str, object]", dates), names_at(zone, PATIENT))
    return _rows_view(zone, typing.cast("dict[str, object]", dates))


def _rows_view(zone: "dict[str, object]", dates: "dict[str, object]") -> "dict[str, object]":
    """`rows_zone` of a levels zone and the dates zone beside it."""
    away = frozenset(names_at(zone, PATIENT))
    handed = [name for name in _held_by_stay(zone) if name not in away]
    view = _without(dates, away)
    if handed:
        view["given"] = handed
        view["timeline"] = None
    return view


def _held_by_stay(zone: "dict[str, object]") -> "list[str]":
    """The date columns `stays_written` writes: the stay's own, and the one its rows are placed by."""
    if zone["stays"] is None:
        return []
    anchor = _word(zone["anchor"])
    return names_at(zone, STAY) + ([anchor] if anchor else [])


def _without(dates: "dict[str, object]", away: "typing.Collection[str]") -> "dict[str, object]":
    """A dates zone with every trace of the columns `away` taken out: a column chained or linked to one stands alone."""
    if not away:
        return dict(dates)
    view = dict(dates)
    view["order"] = [name for name in _words(dates["order"]) if name not in away]
    entries = _object(dates["columns"])
    kept: "dict[str, object]" = {}
    for name in _words(view["order"]):
        entry = dict(_object(entries[name]))
        for key in ("chain", "link", "alone"):
            held = entry[key] if key in entry else None
            if isinstance(held, dict) and held["reference"] in away:
                entry[key] = None
        kept[name] = entry
    view["columns"] = kept
    for key in ("orders", "orders_near"):
        if key in dates:
            view[key] = [pair for pair in typing.cast("list[list[str]]", dates[key])
                         if pair[0] not in away and pair[1] not in away]
    if "clock_links" in dates:
        links: "list[object]" = []
        for link in typing.cast("list[list[object]]", dates["clock_links"]):
            partners = [pair for pair in typing.cast("list[list[object]]", link[1]) if pair[0] not in away]
            bounds = [pair for pair in typing.cast("list[list[object]]", link[2]) if pair[0] not in away]
            if link[0] not in away and partners:
                links += [[link[0], partners, bounds] + link[3:]]
        view["clock_links"] = links
    if "durations" in dates:
        view["durations"] = [rule for rule in typing.cast("list[dict[str, object]]", dates["durations"])
                             if not [name for name in [rule["start"], rule["end"]]
                                     + typing.cast("list[object]", rule["path"]) if name in away]]
    line = dates["timeline"]
    if isinstance(line, dict) and line["column"] in away:
        view["timeline"] = None
    return view


# -- the units: patients and stays -----------------------------------------------------------------------------------


def _numbered(cells: "list[str]") -> "tuple[list[int], list[int]]":
    """Each row's unit, a number from nought in the order first met, and the rows each holds: the relations zone's own
    reading of a person or a stay (`inside_relations.persons_of`: the cell as written, trimmed; a blank one a unit of
    its own)."""
    found = inside_relations.persons_of(cells)
    return found.person, found.rows_of


def _sizes(units: "list[int]", count: int) -> "list[int]":
    sizes = [0] * count
    for unit in units:
        sizes[unit] += 1
    return sizes


def _within(units: "list[int]", count: int, owners: "list[int]", shared: int = 1) -> "tuple[list[int], int]":
    """Each row's stay, never the stay of more than ``shared`` patients (`owners`, a number a row): a number more of them
    hold is a stay of each (a key left blank by a spelling of its own, a key typed wrong). A twin's stay may run from one
    patient into the next (`inside_groups`: the published number of rows a stay stands exactly), one stay still: two
    patients there. Numbered again in the order first met, or as given where none is parted."""
    holders: "list[set[int]]" = [set() for _unit in range(count)]
    for unit, owner in zip(units, owners):
        if len(holders[unit]) <= shared:
            holders[unit] = holders[unit] | {owner}
    if not [held for held in holders if len(held) > shared]:
        return units, count
    numbers: "dict[tuple[int, int], int]" = {}
    out: "list[int]" = []
    for unit, owner in zip(units, owners):
        pair = unit, owner if len(holders[unit]) > shared else -1
        if pair not in numbers:
            numbers[pair] = len(numbers)
        out += [numbers[pair]]
    return out, len(numbers)


def _first_rows(units: "list[int]", count: int) -> "list[int]":
    """Each unit's first row."""
    first = [-1] * count
    for row in range(len(units)):
        if first[units[row]] < 0:
            first[units[row]] = row
    return first


def _ends(days: "list[int]", ticks: "list[int]", units: "list[int]", count: int) -> "tuple[list[int], list[int]]":
    """Each unit's row holding its first date of a column and the one holding its last (-1 where it holds none)."""
    first, last = [-1] * count, [-1] * count
    for row in range(len(days)):
        if days[row] == ABSENT:
            continue
        unit, moment = units[row], (days[row], ticks[row])
        at = first[unit]
        if at < 0 or moment < (days[at], ticks[at]):
            first[unit] = row
        at = last[unit]
        if at < 0 or moment >= (days[at], ticks[at]):
            last[unit] = row
    return first, last


def _split(days: "list[int]", ticks: "list[int]", units: "list[int]", count: int) -> "tuple[int, int]":
    """How many units hold two dates of a column or more, and how many of them different ones."""
    first = [-1] * count
    state = [0] * count
    for row in range(len(days)):
        if days[row] == ABSENT:
            continue
        unit = units[row]
        if first[unit] < 0:
            first[unit] = row
        elif state[unit] < 2:
            state[unit] = 1 if (days[row], ticks[row]) == (days[first[unit]], ticks[first[unit]]) else 2
    return sum(1 for held in state if held), sum(1 for held in state if held == 2)


def _one_each(split: "tuple[int, int]") -> bool:
    """Whether a date is one a unit, from the units of two dates and those of them holding different ones (`_split`)."""
    several, mixed = split
    return several - mixed >= SHARE * several if several >= LEAST else several >= FEW and mixed == 0


@dataclasses.dataclass(frozen=True)
class Levels:
    """What `levels_of` reads: each row's patient and stay (numbers from nought; none where no date is a stay's), each
    date column's level in the order the dates zone draws them, the date the rows of a stay are placed by ("" where none
    is), the stay's own date those rows stand on both sides of ("" where none is), whether the patient itself
    stands as its one stay (`levels_of`), and whether the table holds a birth of the patient the description keeps
    hidden, which the dates zone writes by a part of its own."""

    patients: "list[int]"
    patients_count: int
    stays: "list[int]"
    stays_count: int
    of: "dict[str, str]"
    anchor: str
    marked: str = ""
    by_patient: bool = False
    births: bool = False


def levels_of(gathered: inside_dates.Census, stays: "list[int] | None" = None) -> "Levels | None":
    """The level of each date column of a census every column was taken into, or None where the table has fewer than two
    date columns (a hidden birth is one), no person column, or no date of a patient or a stay: such a table is described
    and drawn as before.

    ``stays`` gives each row's stay where the person named one nested in the patient. A date one a stay is the
    patient's where the patients of two dated stays hold one too, the stay's otherwise. Where no date is a stay's and a
    date of the patient stands among its rows (an operation, tests before and after it: `_among_the_rows`), the patient
    stands as its own one stay: that date is drawn first and the rows about it. Where a level is found the census is told
    the order the zone draws its dates in (`Census.drawn_in`): the stay's own, the date the rows of a stay are placed by,
    the other dates that move within a patient (in the table's order, those filled on fewer than `FILLED_ENOUGH` of the
    fullest one's rows after the others), and the patient's own last; of a stay's and of a patient's own, those most of
    them lack after the others (`_most_hold_first`). A fixed function of the census; no I/O.
    """
    order = [name for name in gathered.names if name in gathered.read]
    if gathered.keys is None or not order or len(order) + len(gathered.birth_days) < 2:
        return None
    patients, held = _numbered(gathered.keys)
    patients_count = len(held)
    births = bool([name for name in gathered.birth_days if _one_each(_split(
        gathered.birth_days[name], gathered.birth_seconds[name], patients, patients_count))])
    stays, stays_count = _within(stays, max(stays) + 1, patients) if stays else ([], 0)
    patient_of = [patients[row] for row in _first_rows(stays, stays_count)] if stays else []
    of: "dict[str, str]" = {}
    filled: "dict[str, int]" = {}
    for name in order:
        days, ticks = gathered.days_of[name], gathered.seconds_of[name]
        filled[name] = sum(1 for day in days if day != ABSENT)
        of[name] = PATIENT if _one_each(_split(days, ticks, patients, patients_count)) else ROW
        if stays and _one_each(_split(days, ticks, stays, stays_count)):
            first, _last = _ends(days, ticks, stays, stays_count)
            several, mixed = _split([days[row] if row >= 0 else ABSENT for row in first],
                                    [ticks[row] if row >= 0 else -1 for row in first], patient_of, patients_count)
            of[name] = PATIENT if (several - mixed >= SHARE * several if several >= LEAST else mixed == 0) else STAY
    of_patient = [name for name in order if of[name] == PATIENT]
    of_stay = [name for name in order if of[name] == STAY]
    if not of_patient and not of_stay and not births:
        return None
    moving = [name for name in order if of[name] == ROW]
    most = max([filled[name] for name in moving], default=0)
    moving = ([name for name in moving if filled[name] >= FILLED_ENOUGH * most]
              + [name for name in moving if filled[name] < FILLED_ENOUGH * most])
    units, count = (stays, stays_count) if stays and of_stay else ([], 0)
    among = _among_the_rows(gathered, units, count, of_stay, moving[0]) if units and moving else []
    by_patient = False
    if not units and of_patient and moving:
        among = _among_the_rows(gathered, patients, patients_count, of_patient, moving[0])
        if among:
            units, count, by_patient = patients, patients_count, True
            of_stay = [name for name in of_patient if name in among]
            of_patient = [name for name in of_patient if name not in among]
            for name in of_stay:
                of[name] = STAY
    of_stay = _most_hold_first(gathered, of_stay, units, count)
    of_patient = _most_hold_first(gathered, of_patient, patients, patients_count)
    drawn = of_stay + moving + of_patient
    gathered.drawn_in = tuple(drawn)
    return Levels(patients, patients_count, units, count, {name: of[name] for name in drawn},
                  moving[0] if units and moving else "", among[0] if among else "", by_patient, births)


def _most_hold_first(gathered: inside_dates.Census, names: "list[str]", units: "list[int]", count: int) -> "list[str]":
    """The dates ``names`` of a unit in the table's order, those that fewer than `FILLED_ENOUGH` of the units hold after
    the others: a death is drawn from the last contact every patient has, wherever the table writes the two, and never
    a last contact from the death (plan P4-D744; `_drawn_after` writes the same dates last on the finished twin)."""
    many = {name: len({unit for unit, day in zip(units, gathered.days_of[name]) if day != ABSENT}) for name in names}
    return ([name for name in names if many[name] >= FILLED_ENOUGH * count]
            + [name for name in names if many[name] < FILLED_ENOUGH * count])


def levels_by_key(gathered: inside_dates.Census, rows: "list[int]", keys: "list[tuple[str, list[str]]]",
                  ) -> "tuple[inside_dates.Census, Levels, str] | None":
    """The levels of the dates by a stay nobody named: the first of ``keys`` (record-number columns nested in the
    patient, as `inside_groups` finds them; each a name and its cells on `rows`, whole patients) that holds one date of
    its own, with the census of those rows and the column's name. None where no key holds one.

    On the twin such a key is grouped only once the rows within groups are dealt, so those dates are drawn then
    (`zone_of`'s ``dealt``). The census given is told the order its dates are drawn in, as `levels_of` tells it, but for
    the date the rows of a stay are placed by, which stands first: a patient's rows follow each other by it from the
    first draw on, so what is dealt by time between the two draws keeps its place."""
    for name, cells in keys:
        taken = gathered if len(rows) == gathered.rows else inside_dates.census_at(gathered, rows)
        stays, _held = _numbered(cells)
        levels = levels_of(taken, stays)
        if levels is not None and levels.stays and not levels.by_patient:
            gathered.drawn_in = tuple([each for each in taken.drawn_in if each == levels.anchor]
                                      + [each for each in taken.drawn_in if each != levels.anchor])
            return taken, levels, name
    gathered.drawn_in = ()
    return None


def _earlier(first: "tuple[int, int]", second: "tuple[int, int]") -> bool:
    """Whether a moment stands before another: by the day, and within a day by the time where both write one."""
    return first[0] < second[0] or (first[0] == second[0] and 0 <= first[1] < second[1])


def _among_the_rows(gathered: inside_dates.Census, units: "list[int]", count: int, names: "list[str]",
                    anchor: str) -> "list[str]":
    """The units' own dates (`names`) that stand after the first date of their rows and before the last on more units
    than `SHARE` lets go (at least `LEAST`), the one the rows keep closest to first: an operation among the tests about
    it, never a birth, an admission, a discharge or a death."""
    days, ticks = gathered.days_of[anchor], gathered.seconds_of[anchor]
    first, last = _ends(days, ticks, units, count)
    found: "list[tuple[int, int, str]]" = []
    for at, name in enumerate(names):
        own, _last = _ends(gathered.days_of[name], gathered.seconds_of[name], units, count)
        both = among = 0
        for unit in range(count):
            if own[unit] < 0 or first[unit] < 0:
                continue
            moment = gathered.days_of[name][own[unit]], gathered.seconds_of[name][own[unit]]
            begun, ended = (days[first[unit]], ticks[first[unit]]), (days[last[unit]], ticks[last[unit]])
            both += 1 if _earlier(begun, ended) else 0
            among += 1 if _earlier(begun, moment) and _earlier(moment, ended) else 0
        if among < LEAST or among <= (1.0 - SHARE) * both:
            continue
        gaps = sorted(days[row] - gathered.days_of[name][own[units[row]]] for row in range(len(days))
                      if days[row] != ABSENT and own[units[row]] >= 0)
        found += [(gaps[(3 * (len(gaps) - 1)) // 4] - gaps[(len(gaps) - 1) // 4], at, name)]
    return [name for _spread, _at_, name in sorted(found)]


def axis_first(levels: "Levels | None", order: "typing.Sequence[str]") -> "tuple[str, ...]":
    """The dates zone's columns with those that move within a stay first, for a reader of the time inside a unit (the
    keyed zone's axis, the first of them filled on nine rows in ten): the order itself where no stay's date stands."""
    if levels is None or not levels.stays:
        return tuple(order)
    return tuple([name for name in order if levels.of[name] == ROW] + [name for name in order if levels.of[name] != ROW])


# -- the zone, read on the real table --------------------------------------------------------------------------------


def _column_added(table: inside_dates.Census, gathered: inside_dates.Census, name: str, source: str,
                  rows: "list[int]") -> None:
    """A date column of a table of units: `source`'s date on each unit's row (`rows`; none where under nought)."""
    days, ticks = gathered.days_of[source], gathered.seconds_of[source]
    table.names += [name]
    table.read[name] = gathered.read[source]
    table.spelled[name] = gathered.spelled[source]
    table.days_of[name] = [days[row] if row >= 0 else ABSENT for row in rows]
    table.seconds_of[name] = [ticks[row] if row >= 0 else -1 for row in rows]
    if source in gathered.offsets_of:
        offsets = gathered.offsets_of[source]
        table.offsets_of[name] = [offsets[row] if row >= 0 else 0 for row in rows]
    if source == name and source in gathered.held_dated:
        table.held_dated += [name]


@dataclasses.dataclass
class _Units:
    """A table of units under way: its census, each row's unit, the units' sizes, and the row each unit's other columns
    are read on beside its first moment and beside its last."""

    table: inside_dates.Census
    units: "list[int]"
    sizes: "list[int]"
    begun: "list[int]"
    ended: "list[int]"


def _units_of(gathered: inside_dates.Census, units: "list[int]", count: int, own: "list[str]", moving: "list[str]",
              handed: bool) -> _Units:
    """The census of a table of one line a unit: the first and the last date of its rows of each column of `moving`,
    then the unit's own dates (`own`: the first one its rows hold). ``handed``: the ends stand first, handed to the
    writer (a patient's, whose rows are written); else after the unit's own (a stay's, whose rows are not yet)."""
    begun, ended = _first_rows(units, count), _first_rows(units, count)
    soonest: "list[tuple[int, int] | None]" = [None] * count
    latest: "list[tuple[int, int] | None]" = [None] * count
    ends: "list[tuple[str, str, list[int]]]" = []
    for name in moving:
        days, ticks = gathered.days_of[name], gathered.seconds_of[name]
        first, last = _ends(days, ticks, units, count)
        ends += [(end_name(name, -1), name, first), (end_name(name, 1), name, last)]
        for unit in range(count):
            if first[unit] < 0:
                continue
            sooner, later = soonest[unit], latest[unit]
            here, there = (days[first[unit]], ticks[first[unit]]), (days[last[unit]], ticks[last[unit]])
            if sooner is None or here < sooner:
                soonest[unit], begun[unit] = here, first[unit]
            if later is None or there >= later:
                latest[unit], ended[unit] = there, last[unit]
    table = inside_dates.Census("", {}, ())
    table.rows, table.floor, table.absent, table.cache = count, gathered.floor, gathered.absent, gathered.cache
    table.of_units = True
    table.labels = inside_dates.labels_at(gathered.labels, ended if handed else begun)
    if handed:
        for end, name, rows in ends:
            _column_added(table, gathered, end, name, rows)
            table.given[end] = -1 if end == end_name(name, -1) else 1
    for name in own:
        first, _last = _ends(gathered.days_of[name], gathered.seconds_of[name], units, count)
        _column_added(table, gathered, name, name, first)
    if not handed:
        for end, name, rows in ends:
            _column_added(table, gathered, end, name, rows)
    return _Units(table, units, _sizes(units, count), begun, ended)


def _tied(zone: "dict[str, object]", found: _Units, names: "list[str]", beside: "list[int]", tie_at: "list[int]",
          sources: "list[inside_dates.TieSource]", more: "dict[str, list[float | None]] | None" = None) -> None:
    """The distances of the columns `names` of a table of units tied to the other columns of the unit's row `beside` it
    (the sampled row nearest to it where the ties read a sample), to how many rows the unit holds, and to the numbers of
    ``more``, a value a unit (`inside_dates.tie_chains`: the terms past its gate, or no tie)."""
    chained = [name for name in names if isinstance(_object(_object(zone["columns"])[name])["chain"], dict)]
    if not chained:
        return
    places = [-1] * len(found.sizes)
    for place in range(len(tie_at)):
        unit = found.units[tie_at[place]]
        if places[unit] < 0 or tie_at[place] == beside[unit]:
            places[unit] = place
    used = [unit for unit in range(len(places)) if places[unit] >= 0]
    held = inside_dates.tie_sources_at(sources, [places[unit] for unit in used])
    held += [inside_dates.number_source(_ROWS_HELD, [float(found.sizes[unit]) for unit in used])]
    for name in more if more is not None else {}:
        values = typing.cast("dict[str, list[float | None]]", more)[name]
        held += [inside_dates.number_source(name, [values[unit] for unit in used])]
    view = dict(zone)
    view["order"] = chained
    inside_dates.tie_chains(view, found.table, used, held)
    for name in chained:
        chain = _object(_object(_object(zone["columns"])[name])["chain"])
        if "tie" in chain:
            _object(chain["tie"])["dependents"] = []


def _filled_whole(days: "list[int]", units: "list[int]", sizes: "list[int]") -> bool:
    """Whether a unit's date stands on all of its rows or on none, on `SHARE` of the units of two rows or more."""
    held = [0] * len(sizes)
    for row in range(len(days)):
        if days[row] != ABSENT:
            held[units[row]] += 1
    several = [unit for unit in range(len(sizes)) if sizes[unit] > 1]
    return sum(1 for unit in several if held[unit] in (0, sizes[unit])) >= SHARE * len(several)


def _held_by_size(days: "list[int]", units: "list[int]", sizes: "list[int]") -> "list[list[int]]":
    """How many units hold a date the others lack, by how many rows they have: for each run of sizes, its largest, its
    units, those holding the date, and the rows of these. Sizes are joined from the smallest until `LEAST` units of the
    run hold it and as many lack it, what is left with the last run; [] where all sizes together do not."""
    held = [False] * len(sizes)
    for row in range(len(units)):
        held[units[row]] = held[units[row]] or days[row] != ABSENT
    of_size: "dict[int, list[int]]" = {}
    for unit in range(len(sizes)):
        if sizes[unit] not in of_size:
            of_size[sizes[unit]] = [0, 0]
        of_size[sizes[unit]][1 if held[unit] else 0] += 1
    out: "list[list[int]]" = []
    run = [0, 0, 0, 0]
    for size in sorted(of_size):
        lacking, holding = of_size[size]
        run = [size, run[1] + lacking + holding, run[2] + holding, run[3] + size * holding]
        if min(run[2], run[1] - run[2]) >= LEAST:
            out, run = out + [run], [0, 0, 0, 0]
    if run[1] and out:
        out[-1] = [run[0]] + [out[-1][at] + run[at] for at in (1, 2, 3)]
    return out


def _moments_on(gathered: inside_dates.Census, name: str, rows: "list[int]") -> "tuple[list[int], list[int]]":
    """A date column's days and ticks on each unit's row (none where under nought)."""
    days, ticks = gathered.days_of[name], gathered.seconds_of[name]
    return [days[row] if row >= 0 else ABSENT for row in rows], [ticks[row] if row >= 0 else -1 for row in rows]


def _cuts_on(name: str, cuts: "list[dict[str, object]]") -> "list[tuple[dict[str, object], str, bool]]":
    """The yes or noes decided by the days between a date and another (`inside_dates.cuts_of`): each rule, the other date,
    and whether the days are counted to this one (a death within thirty days of an operation) or from it."""
    return [(rule, _word(rule["first" if rule["second"] == name else "second"]), rule["second"] == name)
            for rule in cuts if name in (rule["first"], rule["second"])]


def _told(gathered: inside_dates.Census, found: _Units, name: str, beside: "list[int]", tie_at: "list[int]",
          sources: "list[inside_dates.TieSource]", cuts: "list[dict[str, object]]", earlier: "list[str]",
          away: "list[str]", stays: "list[int]") -> "dict[str, object] | None":
    """What the other columns of a unit's row ``beside`` one of its own dates tell of it (`inside_dates.lines_told`, plan
    P4-D648): which units hold it, and on which it stands inside each cut a yes or no of the rows is decided by, counted
    from the last of the unit's other dates (or to the first), the cut most units stand inside first.

    Read on the units whose row the ties read, at least `inside_dates.TIE_LEAST_ROWS` of them, their size and which of
    the ``earlier`` dates they hold among the columns; never by a column of ``away`` (a number counted to the date) or a
    yes or no the date itself decides (`cuts`: `inside_dates.cuts_written` writes it from the dates). ``held`` counts the
    units that hold the date, then those inside each cut; ``sizes`` the latter by how many rows they have
    (`_held_by_size`); ``rows`` how alike the rows of a unit are in each term, or those of a stay (``stays``, each row's,
    for a patient's date) where they are not one value a patient: `_told_values`. None where nothing is told."""
    place_of = {tie_at[place]: place for place in range(len(tie_at))}
    used = [unit for unit in range(len(beside)) if beside[unit] in place_of]
    if len(used) < inside_dates.TIE_LEAST_ROWS:
        return None
    count = len(beside)
    own = _moments_on(gathered, name, _ends(gathered.days_of[name], gathered.seconds_of[name], found.units, count)[0])
    ruled: "list[tuple[int, str, dict[str, object], list[bool]]]" = []
    for rule, other, after in _cuts_on(name, cuts):
        ends = _ends(gathered.days_of[other], gathered.seconds_of[other], found.units, count)
        near = _moments_on(gathered, other, ends[1 if after else 0])
        within = inside_dates.within_cut(rule, near, own) if after else inside_dates.within_cut(rule, own, near)
        ruled += [(-sum(within), _word(rule["column"]), rule, within)]
    ruled = [ruled[at] for _many, _column, at in sorted((each[0], each[1], at) for at, each in enumerate(ruled))]
    held = [day != ABSENT for day in own[0]]
    decided = {column for _many, column, _rule, _within_ in ruled} | set(away)
    told_by = inside_dates.tie_sources_at([source for source in sources if source.name not in decided],
                                          [place_of[beside[unit]] for unit in used])
    told_by += [inside_dates.number_source(_ROWS_HELD, [float(found.sizes[unit]) for unit in used])]
    for each in earlier:
        days = _moments_on(gathered, each, _ends(gathered.days_of[each], gathered.seconds_of[each], found.units, count)[0])[0]
        told_by += [inside_dates.number_source(_held_name(each), [1.0 if days[unit] != ABSENT else None for unit in used])]
    told = inside_dates.lines_told(told_by, [held[unit] for unit in used],
                                   [[within[unit] for unit in used] for _many, _column, _rule, within in ruled])
    if told is None:
        return None
    whole = inside_dates.told_alike(told, sources, [found.units[row] for row in tie_at], LEAST)
    inside = inside_dates.told_alike(told, sources, [stays[row] for row in tie_at], LEAST) if stays else [None for _like in whole]
    rows = [[STAY, near] if near is not None and (like is None or like < SHARE) else [_WHOLE, like]
            for like, near in zip(whole, inside)]
    return {**told, "rows": rows, "cuts": [rule for _many, _column, rule, _within_ in ruled],
            "held": [sum(held)] + [-many for many, _column, _rule, _within_ in ruled],
            "sizes": [_held_by_size([0 if within[unit] else ABSENT for unit in found.units], found.units, found.sizes)
                      for _many, _column, _rule, within in ruled]}


def _chained_to(zone: "dict[str, object]", name: str, other: str) -> bool:
    """Whether a date of a unit stands at a distance from another, or from one that does: it moves where that one moves."""
    at: "str | None" = name
    while at is not None:
        chain = _object(_object(zone["columns"])[at])["chain"]
        at = _word(chain["reference"]) if isinstance(chain, dict) else None
        if at == other:
            return True
    return False


def _kept_by(rule: "dict[str, object]", zone: "dict[str, object]", own: "list[str]", holders: "dict[str, int]") -> str:
    """The one of a unit's own dates that is put on its side of a cut: of two, the one chained to the other, which that
    one would take along; else the one fewer units hold (a death, not the operation every patient has: the units that
    lack it need no move), else the one drawn last."""
    pair = [name for name in own if name in (rule["first"], rule["second"])]
    if len(pair) < 2:
        return pair[0] if pair else ""
    for name, other in ((pair[0], pair[1]), (pair[1], pair[0])):
        if _chained_to(zone, name, other):
            return name
    return pair[0] if holders[pair[0]] < holders[pair[1]] else pair[1]


def _in_their_turn(zone: "dict[str, object]", told: "dict[str, object]", own: "list[str]") -> "list[str]":
    """The dates a cut is told of, each after the ones its cuts are counted from and the one it is chained to: those
    stand where they will stay before the date is put on its side."""
    left = [name for name in own if name in told]
    out: "list[str]" = []
    while left:
        ready = [name for name in left if not [
            other for other in left if other != name and (_chained_to(zone, name, other) or other in [
                partner for _rule, partner, _after in _cuts_on(name, [
                    _object(rule) for rule in typing.cast("list[object]", _object(told[name])["cuts"])])])]]
        out += ready[:1] if ready else left[:1]
        left = [name for name in left if name not in out]
    return out


def _all_told(gathered: inside_dates.Census, found: _Units, zone: "dict[str, object]", own: "list[str]",
              before: "list[str]", tie_at: "list[int]", sources: "list[inside_dates.TieSource]",
              cuts: "list[dict[str, object]]", dates: "dict[str, object] | None",
              stays: "list[int] | None" = None) -> "dict[str, object]":
    """`_told` of each of a unit's own dates (`own`, those of ``before`` read beside its first row, the others beside its
    last) that some units lack or that keeps a cut a yes or no is decided by (`_kept_by`, whatever the order of the
    columns). An addition: a date whose reading stops is left out, and its holders are drawn as before."""
    out: "dict[str, object]" = {}
    earlier: "list[str]" = []
    holders = {name: len(set([unit for unit, day in zip(found.units, gathered.days_of[name]) if day != ABSENT])) for name in own}
    keeper = [_kept_by(rule, zone, own, holders) for rule in cuts]
    for name in own:
        ruled = [rule for rule, keeps in zip(cuts, keeper) if keeps == name]
        lacked = holders[name] < len(found.sizes)
        if not lacked and not ruled:
            continue
        try:
            told = _told(gathered, found, name, found.begun if name in before else found.ended, tie_at, sources, ruled,
                         earlier, inside_dates.numbers_counted(dates, [name]) if dates is not None else [],
                         stays if stays is not None else [])
        except (ValueError, ArithmeticError, IndexError, KeyError, TypeError):
            told = None
        if told is not None:
            out[name] = told
        earlier += [name] if lacked else []
    return out


def _pruned(zone: "dict[str, object]", own: "list[str]") -> "dict[str, object]":
    """A patient's zone with the ends of the rows its own dates are read against, no other: an order past a last date
    says the one past the first, and an end nothing reads is let go."""
    orders = typing.cast("list[list[str]]", zone["orders"])
    kept: "list[list[str]]" = []
    for first, second in orders:
        if first in own and second in own:
            kept += [[first, second]]
        elif second in own and first[:len(end_name("", -1))] == end_name("", -1):
            if [end_name(first[len(end_name("", -1)):], 1), second] not in orders:
                kept += [[first, second]]
        elif first in own and second[:len(end_name("", 1))] == end_name("", 1):
            if [first, end_name(second[len(end_name("", 1)):], -1)] not in orders:
                kept += [[first, second]]
        else:
            kept += [[first, second]]
    zone["orders"] = kept
    read = [name for pair in kept + typing.cast("list[list[str]]", zone["orders_near"] if "orders_near" in zone else [])
            for name in pair]
    entries = _object(zone["columns"])
    for name in own:
        for key in ("chain", "link", "alone"):
            held = _object(entries[name])[key] if key in _object(entries[name]) else None
            if isinstance(held, dict):
                read += [_word(held["reference"])]
    for link in typing.cast("list[list[object]]", zone["clock_links"] if "clock_links" in zone else []):
        read += [_word(pair[0]) for pair in typing.cast("list[list[object]]", link[1])
                 + typing.cast("list[list[object]]", link[2])]
    zone["order"] = [name for name in _words(zone["order"]) if name in own or name in read]
    zone["columns"] = {name: entries[name] for name in _words(zone["order"])}
    zone["given"] = [name for name in _words(zone["given"]) if name in read] if "given" in zone else []
    return zone


def _gaps_of(table: inside_dates.Census, zone: "dict[str, object]", names: "list[str]") -> "dict[str, list[float | None]]":
    """Each chained date's distance from the date it is chained to, in days, a value a unit (a stay's length)."""
    out: "dict[str, list[float | None]]" = {}
    for name in names:
        chain = _object(_object(zone["columns"])[name])["chain"]
        if isinstance(chain, dict):
            other = _word(chain["reference"])
            out[_gap_name(name)] = _days_between(
                (table.days_of[other], table.seconds_of[other]), (table.days_of[name], table.seconds_of[name]))
    return out


def _days_between(first: "tuple[list[int], list[int]]", second: "tuple[list[int], list[int]]") -> "list[float | None]":
    """The days from a first column's date to a second's, a value a line, with the part of a day where both write a clock."""
    out: "list[float | None]" = []
    for at in range(len(first[0])):
        if first[0][at] == ABSENT or second[0][at] == ABSENT:
            out += [None]
            continue
        days = float(second[0][at] - first[0][at])
        if first[1][at] >= 0 and second[1][at] >= 0:
            days += (second[1][at] - first[1][at]) / inside_dates.DAY_TICKS
        out += [days]
    return out


def _spans(moments: "dict[str, tuple[list[int], list[int]]]", names: "list[str]", count: int,
           ) -> "list[tuple[tuple[int, int], tuple[int, int]] | None]":
    """Each unit's first and last moment over its own dates (`names`), None where it holds none."""
    out: "list[tuple[tuple[int, int], tuple[int, int]] | None]" = [None] * count
    for name in names:
        days, ticks = moments[name]
        for unit in range(count):
            if days[unit] == ABSENT:
                continue
            moment, held = (days[unit], ticks[unit]), out[unit]
            out[unit] = (moment, moment) if held is None else (min(held[0], moment), max(held[1], moment))
    return out


def _stand_apart(table: inside_dates.Census, names: "list[str]", owners: "list[int]") -> bool:
    """Whether a patient's next stay begins at or after the end of the one before it, on `SHARE` of the stays that follow
    another (at least `LEAST`)."""
    spans = _spans({name: (table.days_of[name], table.seconds_of[name]) for name in names}, names, len(owners))
    held: "dict[int, list[tuple[tuple[int, int], tuple[int, int]]]]" = {}
    for unit in range(len(owners)):
        span = spans[unit]
        if span is None:
            continue
        if owners[unit] not in held:
            held[owners[unit]] = []
        held[owners[unit]] += [span]
    pairs = apart = 0
    for owner in held:
        ordered = sorted(held[owner])
        for at in range(1, len(ordered)):
            pairs += 1
            apart += 1 if ordered[at][0][0] >= ordered[at - 1][1][0] else 0
    return pairs >= LEAST and apart >= SHARE * pairs


def _rows_apart(gathered: inside_dates.Census, levels: Levels) -> "list[str]":
    """The dates of the row between which no other row of its patient begins or ends (more than one of them, in a table
    with no stay): an operation and its discharge, where every operation of the patient stands after the last one's
    discharge, the date a patient's time is read on first. Each date joins them where, by the day, a patient's next row
    still begins no sooner than the row before ends on `APART` of the pairs of neighbouring rows (at least `LEAST`)."""
    moving = [name for name in levels.of if levels.of[name] == ROW]
    if levels.stays or len(moving) < 2:
        return []
    ordered = _rows_in_time((gathered.days_of[moving[0]], gathered.seconds_of[moving[0]]), levels.patients)
    pairs = [(before, row) for before, row in zip(ordered, ordered[1:]) if levels.patients[before] == levels.patients[row]]
    out: "list[str]" = [moving[0]]
    for name in moving[1:]:
        both = apart = 0
        for before, row in pairs:
            if gathered.days_of[name][before] == ABSENT and gathered.days_of[name][row] == ABSENT:
                continue
            both += 1
            apart += 1 if _span_of_row(gathered.days_of, out + [name], before)[1] <= _span_of_row(
                gathered.days_of, out + [name], row)[0] else 0
        out += [name] if both >= LEAST and apart >= APART * both else []
    return out if len(out) > 1 else []


def _span_of_row(days_of: "typing.Mapping[str, list[int]]", names: "list[str]", row: int) -> "tuple[int, int]":
    """The first and the last day a row holds among some date columns, the first of which dates it."""
    days = [days_of[name][row] for name in names if days_of[name][row] != ABSENT]
    return min(days), max(days)


def _rows_in_time(moments: "tuple[list[int], list[int]]", owners: "list[int]") -> "list[int]":
    """The rows a date column dates, patient by patient, each patient's in the order of their moments."""
    return [row for _owner, _day, _tick, row in sorted((owners[row], moments[0][row], moments[1][row], row)
                                                       for row in range(len(owners)) if moments[0][row] != ABSENT)]


def zone_of(gathered: inside_dates.Census, levels: Levels, stay: str, tie_at: "list[int]",
            sources: "list[inside_dates.TieSource]", rows: "list[int] | None" = None,
            dealt: bool = False, dates: "dict[str, object] | None" = None) -> "dict[str, object]":
    """The levels zone of a table: each date column's level, and the zones its patients' and its stays' own dates are
    drawn by (the module's opening text). `gathered` is the census the dates zone was built from, `levels` what
    `levels_of` read on it, `stay` the stay's column where there is one, `tie_at` and `sources` the ties' rows and
    columns (`inside_dates.tie_chains`), ``rows`` the census's rows among the table's where it holds only some, ``dealt``
    whether the twin's stays are dealt after its dates are first drawn (`levels_by_key`), ``dates`` the dates zone, for
    the numbers it holds as the days between two dates (plan P4-D643). ``spread`` is what the check of a twin reads of
    each date drawn once a patient or a stay (`spread_of`, plan P4-D644), ``filled_by`` the label that says who holds a
    date (`inside_dates.filled_by`, plan P4-D647) and ``held`` how many do, by how many rows they have
    (`_held_by_size`). A fixed function of its inputs, linear in the rows. Raises what the census's lists raise on a
    mismatch (the caller then writes the record without the zone)."""
    if rows is not None:
        at_of = {row: at for at, row in enumerate(rows)}
        places = [place for place in range(len(tie_at)) if tie_at[place] in at_of]
        tie_at, sources = [at_of[tie_at[place]] for place in places], inside_dates.tie_sources_at(sources, places)
    own = [name for name in levels.of if levels.of[name] == PATIENT]
    of_stay = [name for name in levels.of if levels.of[name] == STAY]
    whole: "list[str]" = []
    held_in: "dict[str, tuple[list[int], list[int]]]" = {}
    built: "dict[str, object]" = {"version": VERSION, "patient": gathered.person,
                                  "stay": gathered.person if levels.by_patient else stay if levels.stays else "",
                                  "levels": levels.of, "whole": whole, "anchor": levels.anchor, "marked": levels.marked,
                                  "dealt": dealt, "patients": None, "stays": None, "inside": None, "apart": False,
                                  "within": [], "rows_apart": _rows_apart(gathered, levels), "births": levels.births,
                                  "ages": inside_dates.ages_beside(gathered, own, [name for name in levels.of if name not in own],
                                                                   tie_at, sources),
                                  "cuts": inside_dates.cuts_of(gathered, own + of_stay, tie_at, sources),
                                  "spread": {**{name: _spread(gathered.days_of[name], levels.patients, levels.patients_count)
                                                for name in own},
                                             **{name: _spread(gathered.days_of[name], levels.stays, levels.stays_count)
                                                for name in of_stay}},
                                  "beside": inside_dates.numbers_beside(dates, gathered, own + of_stay, tie_at, sources)
                                  if dates is not None else [], "filled_by": {}, "held": {}, "told": {}}
    told = _object(built["told"])
    # ...a yes or no of a birth the ages beside it place (65 and over) goes by those ages, and is left to them.
    aged = [_object(rule)["from"] for rule in typing.cast("list[object]", built["ages"])]
    cuts = [_object(rule) for rule in typing.cast("list[object]", built["cuts"])]
    cuts = [rule for rule in cuts if rule["first"] not in aged and rule["second"] not in aged]
    built["cuts"] = cuts
    if own:
        found = _units_of(gathered, levels.patients, levels.patients_count, own,
                          [name for name in levels.of if levels.of[name] != PATIENT], True)
        zone = _pruned(inside_dates.zone_of(found.table), own)
        before = [name for name in own if _beside_the_first(zone, name)]
        _tied(zone, found, before, found.begun, tie_at, sources)
        _tied(zone, found, [name for name in own if name not in before], found.ended, tie_at, sources)
        whole += [name for name in own if _filled_whole(gathered.days_of[name], found.units, found.sizes)]
        held_in[PATIENT] = found.units, found.sizes
        built["patients"] = zone
        told_of = _all_told(gathered, found, zone, [name for name in own if name in whole], before, tie_at, sources, cuts,
                            dates, levels.stays)
        for name in told_of:
            told[name] = told_of[name]
    if of_stay:
        found = _units_of(gathered, levels.stays, levels.stays_count, of_stay, [levels.anchor] if levels.anchor else [],
                          False)
        begins = _first_rows(levels.stays, levels.stays_count)
        owners = [levels.patients[row] for row in begins]
        found.table.person = gathered.person
        found.table.keys = [f"{owner}" for owner in owners]
        # ...the months of its stays counted in the people the patient's other numbers say (`Census.people`, plan P4-D775).
        found.table.people = [gathered.people[row] for row in begins] if gathered.people is not None else None
        zone = inside_dates.zone_of(found.table)
        _tied(zone, found, of_stay, found.begun, tie_at, sources)
        ends = [end_name(levels.anchor, -1), end_name(levels.anchor, 1)] if levels.anchor else []
        _tied(zone, found, ends, found.begun, tie_at, sources, _gaps_of(found.table, zone, of_stay))
        whole += [name for name in of_stay if _filled_whole(gathered.days_of[name], found.units, found.sizes)]
        held_in[STAY] = found.units, found.sizes
        built["stays"] = zone
        told_of = _all_told(gathered, found, zone, [name for name in of_stay if name in whole], of_stay, tie_at, sources, [
            rule for rule in cuts if rule["first"] in of_stay and rule["second"] in of_stay], dates)
        for name in told_of:
            told[name] = told_of[name]
        built["apart"] = _stand_apart(found.table, of_stay, owners)
        if levels.anchor:
            within = _within_two(zone, of_stay, ends)
            built["within"] = within
            moments = {name: (found.table.days_of[name], found.table.seconds_of[name]) for name in of_stay}
            built["inside"] = inside_dates.unit_line(levels.stays, gathered.days_of[levels.anchor],
                                                     gathered.seconds_of[levels.anchor],
                                                     moments[levels.marked] if levels.marked else None,
                                                     (moments[within[0]], moments[within[1]]) if within else None)
    built["filled_by"] = inside_dates.filled_by(gathered, whole, tie_at, sources)
    built["held"] = {name: _held_by_size(gathered.days_of[name], *held_in[levels.of[name]]) for name in whole}
    forms = [name for name in own + of_stay if _in_several_forms(
        gathered, name, *((levels.patients, levels.patients_count) if name in own else (levels.stays, levels.stays_count)))]
    return {**built, "forms": forms} if forms else built


def _in_several_forms(gathered: inside_dates.Census, name: str, units: "list[int]", count: int) -> bool:
    """Whether a unit's rows write its one date in several forms (`2020-03-01 00:00`, `2020-03-01T00:00:00Z`), on more
    units than hold two dates of a column that is one a unit (`_one_each`)."""
    if name not in gathered.texts_of:
        return False
    texts = [ABSENT if day == ABSENT else text for day, text in zip(gathered.days_of[name], gathered.texts_of[name])]
    return not _one_each(_split(texts, texts, units, count))


def _within_two(zone: "dict[str, object]", own: "list[str]", ends: "list[str]") -> "list[str]":
    """The two dates of its own every stay's rows stand between -- the one the first of its rows is read against, never
    after it, and the one the last is, never before it: an admission and a discharge -- none where there are no such
    two."""
    entries = _object(zone["columns"])
    orders = typing.cast("list[list[str]]", zone["orders"])
    chains = [_object(entries[end])["chain"] for end in ends]
    found = [_word(chain["reference"]) for chain in chains if isinstance(chain, dict)]
    if len(found) == 2 and found[0] != found[1] and [found[0], ends[0]] in orders and [ends[1], found[1]] in orders:
        return found if found[0] in own and found[1] in own else []
    return []


def _beside_the_first(zone: "dict[str, object]", name: str) -> bool:
    """Whether a patient's date is read against the first date of its rows, so the first row's columns place it."""
    chain = _object(_object(zone["columns"])[name])["chain"]
    head = end_name("", -1)
    return isinstance(chain, dict) and _word(chain["reference"])[:len(head)] == head


# -- the twin's dates ------------------------------------------------------------------------------------------------


def _labels_in(value: object) -> "set[str]":
    """Every label column a zone's clocks and gaps are kept by (its texts under a key `by`)."""
    found: "set[str]" = set()
    if isinstance(value, dict):
        for key in value:
            held = value[key]
            if key == "by" and isinstance(held, str):
                found = found | ({held} if held else set())
            else:
                found = found | _labels_in(held)
    elif isinstance(value, list) and value and not isinstance(value[0], (int, float)):
        for held in value:
            found = found | _labels_in(held)
    return found


def _cells(held: "dict[str, twinstore.HeldColumn]", name: str, rows: int) -> "list[str]":
    """A column's twin cells; LevelsError where the twin holds none so."""
    if name not in held:
        raise LevelsError("The inside record's date levels name a column this twin does not hold.")
    cells = twinstore.column_cells(held[name])
    if len(cells) != rows:
        raise LevelsError("The inside record's date levels were read for a twin of another size.")
    return cells


def _at(held: "dict[str, twinstore.HeldColumn]", names: "typing.Iterable[str]", picked: "list[int]",
        rows: int) -> "dict[str, list[str]]":
    """The cells of the twin's columns `names` on each unit's row (`picked`), a column at a time."""
    out: "dict[str, list[str]]" = {}
    for name in names:
        if name in held:
            cells = _cells(held, name, rows)
            out[name] = [cells[row] for row in picked]
    return out


def _filled_units(dated: "list[bool]", units: "list[int]", sizes: "list[int]", whole: bool, seed: int,
                  name: str, runs: "list[list[int]] | None" = None, turn: "list[int] | None" = None) -> "list[bool]":
    """The units that hold the date. Where it stands on all of a unit's rows or on none in the real table (``whole``): as
    many units of each number of rows as there (``runs``, `_held_by_size`: `_chosen_by_size`), so as many patients die on
    the twin, in the order of ``turn`` (`_in_turn`: whom the other columns of their row ask first), else those whose rows
    hold it now first, in the order of a draw; with no such count, a unit the twin fills in part takes it or loses it as
    one row of it drawn at random would, and as many rows are filled as the twin fills (the last of them by a unit taken
    for another of fewer rows). Else every unit one of whose rows holds it."""
    filled = [0] * len(sizes)
    for row in range(len(dated)):
        if dated[row]:
            filled[units[row]] += 1
    if not whole:
        return [held > 0 for held in filled]
    state = inside_dates.stream_of(seed, name, "whole")
    if runs:
        return _chosen_by_size(turn if turn is not None else [unit for _share, _drawn, unit in sorted(
            (-filled[unit] / sizes[unit], inside_dates.uniform_of(state), unit) for unit in range(len(sizes)))], sizes, runs)
    chosen = [held == size for held, size in zip(filled, sizes)]
    parts = [unit for unit in range(len(sizes)) if 0 < filled[unit] < sizes[unit]]
    left = sum(filled[unit] for unit in parts)
    for _score, unit in sorted((inside_dates.uniform_of(state) - filled[unit] / sizes[unit], unit) for unit in parts):
        if sizes[unit] <= left:
            chosen[unit] = True
            left -= sizes[unit]
    out_of = {sizes[unit]: unit for unit in parts if not chosen[unit]}
    for unit in parts if left else []:
        if chosen[unit] and sizes[unit] + left in out_of:
            chosen[unit], chosen[out_of[sizes[unit] + left]] = False, True
            break
    return chosen


def _in_turn(units: "list[int]", odds: "list[float]", groups: "list[int]", state: "list[int]") -> "list[int]":
    """``units`` in the order they take a place, so that the first so many of them hold each as often as its log odds
    (``odds``, a value a unit) ask: by the log odds and a logistic draw. The draws are spread evenly along the units of a
    group (``groups``) from the lowest odds to the highest, each a golden section past the last (`EVEN`), so as many are
    taken at each odds as they ask, not as many as luck gives: a twin's estimate then lies nearer the real one."""
    ordered = sorted((groups[unit], odds[unit], inside_dates.uniform_of(state), unit) for unit in units)
    start = inside_dates.uniform_of(state)
    ranked: "list[tuple[float, int]]" = []
    for at, (_group, own, _drawn, unit) in enumerate(ordered):
        even = min(max((start + at * EVEN) % 1.0, 1e-9), 1.0 - 1e-9)
        ranked += [(-own - chain_walk.natural_log(even / (1.0 - even)), unit)]
    return [unit for _score, unit in sorted(ranked)]


def _chosen_by_size(ranked: "list[int]", sizes: "list[int]", runs: "list[list[int]]") -> "list[bool]":
    """The units that hold a date: as many as in the real table, shared among its runs of sizes (`_held_by_size`) as there,
    the first of each run in the order ``ranked``; then some of them changed for others until they have as many rows as
    the real ones (a run joins several sizes, and a twin's stays can lie otherwise on its patients). Counts read on some
    of the table's patients (`levels_by_key`) are taken up to the twin's."""
    at_size: "dict[int, int]" = {}
    for size in sorted(set(sizes)):
        above = [at for at in range(len(runs)) if size <= runs[at][0]]
        at_size[size] = above[0] if above else len(runs) - 1
    members: "list[list[int]]" = [[] for _run in runs]
    for unit in ranked:
        members[at_size[sizes[unit]]] += [unit]
    shares = [len(found) * run[2] / run[1] for run, found in zip(runs, members)]
    read = sum([run[1] for run in runs])
    scale = sum([run[2] for run in runs]) * len(sizes) / (read * sum(shares))
    chosen = [False] * len(sizes)
    upto, given = 0.0, 0
    for share, found in zip(shares, members):
        upto += share * scale
        wanted = found[:max(0, int(upto + 0.5) - given)]
        given += len(wanted)
        for unit in wanted:
            chosen[unit] = True
    # ...by size, the units that hold it, the last in rank first, and those that lack it, the first in rank first.
    kept: "dict[int, list[int]]" = {}
    spare: "dict[int, list[int]]" = {}
    for side, listed in ((kept, [unit for unit in ranked[::-1] if chosen[unit]]),
                         (spare, [unit for unit in ranked if not chosen[unit]])):
        for unit in listed:
            if sizes[unit] not in side:
                side[sizes[unit]] = []
            side[sizes[unit]] += [unit]
    left = int(sum([run[3] for run in runs]) * len(sizes) / read + 0.5) - sum(
        [sizes[unit] for unit in range(len(sizes)) if chosen[unit]])
    held, free = sorted(kept), sorted(spare)
    changed = {size: 0 for size in held}, {size: 0 for size in free}
    while left:
        step, less, more = _widest_step(held, free, left)
        if not step:
            break
        at, to = changed[0][less], changed[1][more]
        times = min(abs(left) // step, len(kept[less]) - at, len(spare[more]) - to)
        for gone, taken in zip(kept[less][at:at + times], spare[more][to:to + times]):
            chosen[gone], chosen[taken] = False, True
        changed[0][less], changed[1][more] = at + times, to + times
        held = held if at + times < len(kept[less]) else [size for size in held if size != less]
        free = free if to + times < len(spare[more]) else [size for size in free if size != more]
        left -= times * (more - less)
    return chosen


def _widest_step(held: "list[int]", free: "list[int]", left: int) -> "tuple[int, int, int]":
    """The exchange of a unit of ``held`` rows for one of ``free`` rows that brings the most of the rows ``left`` to gain
    (or to lose, under nought) and never more: that many rows, then the two sizes, the largest one given up first where
    several bring as many; nought where none brings any. Both lists stand in order, so each is gone through once: there
    are never more sizes than twice the root of the rows, and a size leaves its list when its units are used up, so all
    of a table's exchanges take a time that grows with its rows."""
    best = 0, 0, 0
    at = 0
    for less in held:
        while at < len(free) and (free[at] <= less + left if left > 0 else free[at] < less + left):
            at += 1
        near = at - 1 if left > 0 else at
        if 0 <= near < len(free) and (free[near] - less) * left > 0:
            best = max(best, (abs(free[near] - less), less, free[near]))
    return best


def _unit_cells(cells: "list[str]", dated: "list[bool]", chosen: "list[bool]", units: "list[int]") -> "list[str]":
    """A date column's cell a unit: one of its own dates where it holds the date, else a cell of its rows holding none
    (the column's first such cell where every row of it holds one). A unit that is to hold the date and has none on its
    rows takes one of the column's, spread evenly over it: the date is drawn anew, the cell gives its spelling."""
    out: "list[str | None]" = [None] * len(chosen)
    blank = ""
    seen = False
    for row in range(len(cells)):
        unit = units[row]
        if not dated[row] and not seen:
            blank, seen = cells[row], True
        if out[unit] is None and dated[row] == chosen[unit]:
            out[unit] = cells[row]
    wanting = [unit for unit in range(len(chosen)) if chosen[unit] and out[unit] is None]
    dates = [row for row in range(len(cells)) if dated[row]] if wanting else []
    for at, unit in enumerate(wanting if dates else []):
        out[unit] = cells[dates[(at * len(dates)) // len(wanting)]]
    return [cell if cell is not None else blank for cell in out]


def _said_to_fill(zone: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]", rows: int) -> "dict[str, list[bool]]":
    """For each date a label decides (`inside_dates.filled_by`), the twin's rows its words say hold it; none for a label
    this twin does not hold, or a record written without the rule."""
    out: "dict[str, list[bool]]" = {}
    rules = _object(zone["filled_by"]) if "filled_by" in zone else {}
    for name in rules:
        rule = _object(rules[name])
        if _word(rule["column"]) in held:
            out[name] = inside_dates.words_among(_cells(held, _word(rule["column"]), rows), _words(rule["levels"]))
    return out


def _rows_beside(units: "list[int]", stays: "list[int]", beside: "list[int]") -> "dict[str, list[int]]":
    """Each row's unit, by the rows a term is read on (`_told`'s ``rows``): all those of the unit, and those of the stay of
    its row ``beside`` a date, a row of another stay under nought."""
    out = {_WHOLE: units}
    if stays:
        out[STAY] = [unit if stays[row] == stays[beside[unit]] else -1 for row, unit in enumerate(units)]
    return out


def _told_values(told: "dict[str, object]", terms: "list[list[object]]", held: "dict[str, twinstore.HeldColumn]",
                 beside: "list[int]", rows_of: "dict[str, list[int]]", sizes: "list[int]",
                 chosen_of: "dict[str, list[bool]]") -> "list[list[float]]":
    """The value of each of ``terms`` a unit (`inside_dates.told_values`), the intercept's ones first: the twin's own on
    the row ``beside`` the date, how many rows the unit holds and which of its earlier dates (`_told`); none for a
    column this twin does not hold. The other rows of the unit, or of the stay, are read too (``rows_of``,
    `_rows_beside`), for a twin's may be less alike than the real ones (`inside_dates.told_over`). One of the twin's
    columns in memory at a time."""
    count, rows, head = len(sizes), len(rows_of[_WHOLE]), _held_name("")
    likes = [typing.cast("list[object]", like) for like in typing.cast("list[object]", told["rows"])] if "rows" in told else []
    values: "list[list[float]]" = [[1.0] * count] + [[] for _term in terms]
    for name in inside_dates.told_columns({"terms": terms, "alike": []}):
        places = [at for at, term in enumerate(terms) if inside_dates.told_column(term) == name]
        like_of = {at: likes[at] for at in places if at < len(likes) and likes[at][1] is not None and _word(likes[at][0]) in rows_of}
        every = name in held and len(like_of) > 0
        if name == _ROWS_HELD:
            cells = [f"{size}" for size in sizes]
        elif name[:len(head)] == head and name[len(head):] in chosen_of:
            cells = ["1" if yes else "" for yes in chosen_of[name[len(head):]]]
        elif name in held:
            cells = _cells(held, name, rows)
            cells = cells if every else [cells[row] for row in beside]
        else:
            cells = [""] * count
        found = inside_dates.told_values([terms[at] for at in places], {name: cells}, len(cells))
        for at, own in zip(places, found[1:]):
            if at in like_of and every:
                own = inside_dates.told_over(own, rows_of[_word(like_of[at][0])], beside, float(typing.cast(float, like_of[at][1])))
            elif every:
                own = [own[row] for row in beside]
            values[at + 1] = own
    return values


def _told_first(told: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]", beside: "list[int]",
                rows_of: "dict[str, list[int]]", sizes: "list[int]", chosen_of: "dict[str, list[bool]]", seed: int,
                name: str) -> "list[int] | None":
    """The units in the order they come to hold a date (`_in_turn`) by the log odds the columns of their row give
    (`_told`); None where these tell nothing of it."""
    if told["holds"] is None:
        return None
    terms = typing.cast("list[list[object]]", told["terms"]) + typing.cast("list[list[object]]", told["alike"])
    values = _told_values(told, terms, held, beside, rows_of, sizes, chosen_of)
    return _in_turn(list(range(len(sizes))), inside_dates.told_scores(values, typing.cast("list[float]", told["holds"])),
                    sizes, inside_dates.stream_of(seed, name, "told"))


def _first_at(ordered: "list[int]", value: int) -> int:
    """How many of the ordered numbers stand under a value."""
    low, high = 0, len(ordered)
    while low < high:
        middle = (low + high) // 2
        low, high = (middle + 1, high) if ordered[middle] < value else (low, middle)
    return low


def _own_lines(part: "dict[str, object]", own: "list[str]", held: "dict[str, twinstore.HeldColumn]", units: "list[int]",
               sizes: "list[int]", whole: "list[str]", seed: int, holes: "dict[str, tuple[str, ...]] | None",
               present: "dict[str, list[bool]]", said: "dict[str, list[bool]]", counted: "dict[str, object]",
               told: "dict[str, object]", beside: "dict[str, list[int]]", stays: "list[int]",
               ) -> "tuple[dict[str, list[str]], dict[str, list[bool]]]":
    """A unit's cell of each of its own dates as the twin's rows now hold them (`_unit_cells`), and the units that hold
    the date: those of the rows a label names (``said``, `_said_to_fill`) where the twin's label names about as many as
    hold it in the real table (`NAMED_NEAR`: a label this twin leaves blank or writes in other words names none), else as
    many as there (``counted``, the zone's `held`: `_filled_units`), those the other columns of their row ``beside`` the
    date, or of that row's stay (``stays``), ask first (``told``, the zone's own: `_told_first`); of a column of
    ``present`` no cell, and every unit one of whose rows is to hold it."""
    lines: "dict[str, list[str]]" = {}
    chosen_of: "dict[str, list[bool]]" = {}
    for name in own:
        if name in present:
            chosen_of[name] = _filled_units(present[name], units, sizes, False, seed, name)
            continue
        cells = _cells(held, name, len(units))
        days, _ticks = inside_dates.moments_of_column(part, name, cells, holes[name] if holes and name in holes else ())
        dated = [day != ABSENT for day in days]
        runs = typing.cast("list[list[int]] | None", counted[name] if name in counted else None)
        turn = _told_first(_object(told[name]), held, beside[name], _rows_beside(units, stays, beside[name]), sizes,
                           chosen_of, seed, name) if name in told else None
        chosen_of[name] = _filled_units(dated, units, sizes, name in whole, seed, name, runs, turn)
        if name in said and True in dated:
            named, asked = _filled_units(said[name], units, sizes, False, seed, name), sum(chosen_of[name])
            if True in named and abs(sum(named) - asked) <= max(FEW, NAMED_NEAR * asked):
                chosen_of[name] = named
        lines[name] = _unit_cells(cells, dated, chosen_of[name], units)
    return lines, chosen_of


def _on_rows(zone: "dict[str, object]", part: "dict[str, object]", name: str, cells: "list[str]", line: "list[str]",
             chosen: "list[bool]", units: "list[int]", whole: bool, seed: int, spelled: "tuple[str, ...]") -> "list[str]":
    """A unit's date written on its rows: on every row of the units that hold it where the date stands whole, else on the
    rows the twin fills; any other row keeps its own cell, a date taken from it left blank as its unit's line is. One
    cell a unit, or, where the real rows of a unit write its date in several forms (the zone's `forms`), each row the
    date in its own form (that of the unit's cell where its own cannot write the time the unit's cell shows)."""
    days, _ticks = inside_dates.moments_of_column(part, name, cells, spelled)
    there = [chosen[units[row]] and (whole or days[row] != ABSENT) for row in range(len(cells))]
    out = [line[units[row]] if there[row] or days[row] != ABSENT else cells[row] for row in range(len(cells))]
    if "forms" not in zone or name not in _words(zone["forms"]):
        return out
    dates, ticks = inside_dates.moments_of_column(part, name, line, spelled)
    moments = ([dates[unit] if yes else ABSENT for unit, yes in zip(units, there)],
               [ticks[unit] if yes else -1 for unit, yes in zip(units, there)])
    written = inside_dates.cells_of_moments(part, name, moments, cells, seed, spelled, True)
    read = inside_dates.moments_of_column(part, name, written, spelled)
    return [written[row] if there[row] and (read[0][row], read[1][row]) == (moments[0][row], moments[1][row]) else out[row]
            for row in range(len(cells))]


def _drawn_again(zone: "dict[str, object]", names: "list[str]", lines: "dict[str, list[str]]",
                 beside: "dict[str, list[str]]", seed: int, windows: "dict[str, tuple[int, int]] | None",
                 holes: "dict[str, tuple[str, ...]] | None") -> None:
    """The distances of the columns `names` dealt again among the units by their ties (`inside_dates.tied_again`), in
    `lines`, the units' dates; `beside` holds the other columns' cells on each unit's row."""
    view = dict(zone)
    view["order"] = [name for name in _words(zone["order"]) if name in names or name in _words(
        zone["given"] if "given" in zone else [])]
    if not inside_dates.tied(view):
        return
    cells = dict(beside)
    for name in lines:
        cells[name] = lines[name]
    count = len(lines[names[0]])
    moved = inside_dates.tied_again(view, cells, count, seed, (), windows, holes)
    for name in names:
        if name in moved:
            lines[name] = moved[name]


def _times_linked(part: "dict[str, object]", lines: "dict[str, list[str]]", count: int, seed: int,
                  holes: "dict[str, tuple[str, ...]] | None") -> None:
    """The times of two dates of a unit that fall on one day set apart by a real interval (`inside_dates.clocks_linked`), in
    `lines`, after every step that moves a date, as the rows' own dates are on the finished twin.

    WHY HERE TOO (plan P4-D744). The step of the finished twin reads the rows' own dates alone; once a stay's dates were
    written a stay at a time it no longer saw them, and one operation in four of a public table began before the hour of
    its admission (3 in 100 in version 0.1.0, 2 in 10,000 in the table)."""
    names = [name for name in inside_dates.clock_link_columns(part) if name in lines]
    if not names:
        return
    moved = inside_dates.clocks_linked(part, {name: lines[name] for name in names}, count, seed, holes)
    for name in moved:
        lines[name] = moved[name]


def _near_dates(dates: "dict[str, object]", part: "dict[str, object]", name: str, last: bool,
                held: "dict[str, twinstore.HeldColumn]", lines: "dict[str, list[str]]", units: "list[int]", count: int,
                holes: "dict[str, tuple[str, ...]]") -> "tuple[list[int], list[int]]":
    """Each unit's last (or first) date of a column: its own where the column is one of its dates, else its rows'."""
    spelled = holes[name] if name in holes else ()
    if name in lines:
        return inside_dates.moments_of_column(part, name, lines[name], spelled)
    days, ticks = inside_dates.moments_of_column(dates, name, _cells(held, name, len(units)), spelled)
    picked = _ends(days, ticks, units, count)[1 if last else 0]
    return [days[row] if row >= 0 else ABSENT for row in picked], [ticks[row] if row >= 0 else -1 for row in picked]


def _room_in_order(part: "dict[str, object]", name: str, ticks: "list[int]", lines: "dict[str, list[str]]",
                   room: "tuple[int, int]", holes: "dict[str, tuple[str, ...]]") -> "tuple[list[int], list[int]]":
    """The first and the last day each unit's date may stand on: inside its column's days (``room``), never past an order
    the real dates keep with another date of the line."""
    low, high = [room[0]] * len(ticks), [room[1]] * len(ticks)
    for pair in typing.cast("list[list[str]]", part["orders"]) + typing.cast(
            "list[list[str]]", part["orders_near"] if "orders_near" in part else []):
        if name not in pair or pair[0] not in lines or pair[1] not in lines:
            continue
        other = pair[0] if pair[1] == name else pair[1]
        days, clocks = inside_dates.moments_of_column(part, other, lines[other], holes[other] if other in holes else ())
        for unit, day in enumerate(days):
            if day != ABSENT and pair[1] == name:
                low[unit] = max(low[unit], day + (1 if 0 <= ticks[unit] < clocks[unit] else 0))
            elif day != ABSENT:
                high[unit] = min(high[unit], day - (1 if 0 <= clocks[unit] < ticks[unit] else 0))
    return low, high


def _on_its_side(part: "dict[str, object]", dates: "dict[str, object]", name: str, told: "dict[str, object]",
                 held: "dict[str, twinstore.HeldColumn]", beside: "list[int]", units: "list[int]", sizes: "list[int]",
                 stays: "list[int]", chosen_of: "dict[str, list[bool]]", lines: "dict[str, list[str]]", seed: int,
                 windows: "dict[str, tuple[int, int]] | None", holes: "dict[str, tuple[str, ...]]") -> None:
    """A unit's date put, in `lines`, on the side of each cut (`inside_dates.cuts_of`) the other columns of its row
    ``beside`` it ask for (plan P4-D648): a death within thirty days of the last operation for as many of the dead as in
    the real table, those first the record's fit asks first (``told``, `_told`: the oldest, the ones operated on in an
    emergency).

    The cut most units stand inside comes first, each later one parts the units it still can; of two units alike in those
    columns the one more of this twin's distances would put inside comes first (`inside_dates.told_with`: a short stay
    after the operation). A unit on the wrong side of a cut takes the distance of a unit of this twin on the right side
    (`_on_the_right_days`), then a few move by some days
    more until as many rows stand inside each cut as its label says (`_rows_as_labelled`). Every date keeps its clock and
    stands past no order the real dates keep; the unit's dates chained to it move with it. Nothing where no cut is told
    of."""
    rules = _cuts_on(name, [_object(rule) for rule in typing.cast("list[object]", told["cuts"])])
    if not rules:
        return
    count, spelled = len(sizes), holes[name] if name in holes else ()
    days, ticks = inside_dates.moments_of_column(part, name, lines[name], spelled)
    near = [_near_dates(dates, part, other, after, held, lines, units, count, holes) for _rule, other, after in rules]
    chain = _object(_object(part["columns"])[name])["chain"]
    begins = _word(chain["reference"]) if isinstance(chain, dict) else ""
    base = _near_dates(dates, part, begins, True, held, lines, units, count, holes)[0] if begins in lines else near[0][0]
    low, high = _room_in_order(part, name, ticks, lines, inside_dates.days_of_column(part, name, windows), holes)
    pools: "list[list[int]]" = [[] for _day in range(inside_dates.WEEK + 1)]
    for unit in range(count):
        if days[unit] != ABSENT and base[unit] != ABSENT:
            pools[inside_dates.weekday(base[unit])] += [days[unit] - base[unit]]
            pools[inside_dates.WEEK] += [days[unit] - base[unit]]
    pools = [sorted(pool) for pool in pools]
    values = _told_values(told, typing.cast("list[list[object]]", told["terms"]), held, beside,
                          _rows_beside(units, stays, beside), sizes, chosen_of)
    asked = typing.cast("list[int]", told["held"])
    state = inside_dates.stream_of(seed, name, "cuts")
    sides: "list[list[bool]]" = [[] for _unit in range(count)]
    wrong = [False] * count
    follow: "list[tuple[int, list[list[int]], int]]" = []
    for at, (rule, other, after) in enumerate(rules):
        edges = inside_dates.cut_days(rule, near[at], ticks, after)
        now = inside_dates.within_cut(rule, *((near[at], (days, ticks)) if after else ((days, ticks), near[at])))
        ways: "list[list[tuple[int, int]]]" = [[] for _unit in range(count)]
        can: "list[list[int]]" = [[], []]
        for unit, edge in enumerate(edges):
            if days[unit] != ABSENT and base[unit] != ABSENT and edge != ABSENT:
                ways[unit] = [(low[unit], min(high[unit], edge)), (max(low[unit], edge + 1), high[unit])] if after else [
                    (max(low[unit], edge), high[unit]), (low[unit], min(high[unit], edge - 1))]
            for side in (0, 1):
                can[side] += [_many_in(pools[inside_dates.WEEK], ways[unit][side], base[unit]) if ways[unit] else 0]
        able = [unit for unit in range(count) if can[0][unit] and can[1][unit]]
        inside = [can[0][unit] > 0 and not can[1][unit] for unit in range(count)]
        fit = typing.cast("list[list[float] | None]", told["within"])[at]
        odds = [0.0] * count
        if fit is not None and able:
            may = [1.0 if can[0][unit] and can[1][unit] else 0.0 for unit in range(count)]
            odds = inside_dates.told_among(inside_dates.told_scores(values, fit),
                                           inside_dates.told_fit(values, may, list(range(count))))
        if able:
            odds = inside_dates.told_with(odds, values, [can[0][unit] / max(1, can[0][unit] + can[1][unit])
                                                         for unit in range(count)], able)
        ranked = [unit for unit in range(count) if inside[unit]] + _in_turn(able, odds, sizes, state)
        runs = typing.cast("list[list[list[int]]]", told["sizes"])[at]
        first = frozenset(ranked[:int(asked[at + 1] * len(pools[inside_dates.WEEK]) / asked[0] + 0.5)])
        chosen = _chosen_by_size(ranked + [unit for unit in range(count) if not can[0][unit]], sizes, runs) if runs else [
            unit in first for unit in range(count)]
        if _word(rule["column"]) in held:
            follow += [_labelled_rows(dates, part, rule, other, after, held, lines, units, (days, ticks), holes)]
        for unit in able:
            inside[unit] = chosen[unit]
        for unit in range(count):
            if can[0][unit] or can[1][unit]:
                low[unit], high[unit] = ways[unit][0 if inside[unit] else 1]
                sides[unit] += [inside[unit]]
                wrong[unit] = wrong[unit] or now[unit] is not inside[unit]
    there = _on_the_right_days([unit for unit in range(count) if wrong[unit]], sides, days, base, pools, (low, high),
                               inside_dates.stream_of(seed, name, "sides"))
    _rows_as_labelled(there, (low, high), follow)
    _moved_with(part, name, there, lines, seed, windows, holes)


def _many_in(ordered: "list[int]", window: "tuple[int, int]", base: int) -> int:
    """How many of the ordered distances, counted from a day, end in a window of days."""
    return max(0, _first_at(ordered, window[1] - base + 1) - _first_at(ordered, window[0] - base))


def _on_the_right_days(wrong: "list[int]", sides: "list[list[bool]]", days: "list[int]", base: "list[int]",
                       pools: "list[list[int]]", room: "tuple[list[int], list[int]]", state: "list[int]") -> "list[int]":
    """The units' ``days``, those of the units on the ``wrong`` side of a cut taken anew: one of the twin's own distances
    that ends in the unit's ``room``, counted from its ``base`` (``pools``: the distances counted from its weekday, then
    every one), the units of one side of every cut (``sides``) sharing them out in the order of their own."""
    out = list(days)
    alike: "dict[tuple[bool, ...], list[tuple[int, float, int]]]" = {}
    for unit in wrong:
        side = tuple(sides[unit])
        if side not in alike:
            alike[side] = []
        alike[side] += [(days[unit] - base[unit], inside_dates.uniform_of(state), unit)]
    for side in alike:
        for at, (_gap, _drawn, unit) in enumerate(sorted(alike[side])):
            for pool in (pools[inside_dates.weekday(base[unit])], pools[inside_dates.WEEK]):
                begin = _first_at(pool, room[0][unit] - base[unit])
                end = _first_at(pool, room[1][unit] - base[unit] + 1)
                if begin < end:
                    out[unit] = base[unit] + pool[begin + int((at + 0.5) * (end - begin) / len(alike[side]))]
                    break
    return out


def _labelled_rows(dates: "dict[str, object]", part: "dict[str, object]", rule: "dict[str, object]", other: str, after: bool,
                   held: "dict[str, twinstore.HeldColumn]", lines: "dict[str, list[str]]", units: "list[int]",
                   own: "tuple[list[int], list[int]]", holes: "dict[str, tuple[str, ...]]",
                   ) -> "tuple[int, list[list[int]], int]":
    """What `_rows_as_labelled` reads of a label that follows a unit's date (``own``, a moment a unit): the way the days
    count (1 where the rule counts to the date, -1 where it counts from it), for each unit the last such day (`-1`: times
    minus one) each of its rows stands inside the cut on, and how many rows the twin's label says are (those that lack
    a date keep to the level such real rows hold)."""
    if other in lines:
        days, ticks = inside_dates.moments_of_column(part, other, lines[other], holes[other] if other in holes else ())
        days, ticks = [days[unit] for unit in units], [ticks[unit] for unit in units]
    else:
        days, ticks = inside_dates.moments_of_column(dates, other, _cells(held, other, len(units)),
                                                     holes[other] if other in holes else ())
    edges = inside_dates.cut_days(rule, (days, ticks), [own[1][unit] for unit in units], after)
    cells, levels = _cells(held, _word(rule["column"]), len(units)), _words(rule["levels"])
    near, far = inside_dates.words_among(cells, levels[:1]), inside_dates.words_among(cells, levels[1:])
    out: "list[list[int]]" = [[] for _unit in own[0]]
    asked = 0
    for row, unit in enumerate(units):
        if not near[row] and not far[row]:
            continue
        if edges[row] != ABSENT and own[0][unit] != ABSENT:
            out[unit] += [edges[row] if after else -edges[row]]
            asked += 1 if near[row] else 0
        elif rule["blank"]:
            asked += (1 if near[row] else 0) - (1 if rule["blank"] == levels[0] else 0)
    return 1 if after else -1, out, asked


def _rows_as_labelled(days: "list[int]", room: "tuple[list[int], list[int]]",
                      follow: "list[tuple[int, list[list[int]], int]]") -> None:
    """Some of the units' ``days`` moved until as many rows stand inside each cut as its label says (``follow``,
    `_labelled_rows`), those first a move of the fewest days brings one more row inside, or one fewer: never the unit's
    nearest row, out of its ``room`` or past another cut. What the label's count and the dates' then agree on, every row
    says: `inside_dates.cuts_written` deals the label by the days."""
    for at, (way, edges, asked) in enumerate(follow):
        for _round in range(ROUNDS):
            inside = [_rows_inside(edges[unit], way * day) if day != ABSENT else 0 for unit, day in enumerate(days)]
            left = asked - sum(inside)
            steps: "list[tuple[int, int, int, int]]" = []
            for unit, many in enumerate(inside if left else []):
                here = way * days[unit]
                ends = [edge for edge in edges[unit] if (edge < here if left > 0 else edge >= here)] if many else []
                if not ends:
                    continue
                there = max(ends) if left > 0 else min(ends) + 1
                more = _rows_inside(edges[unit], there) - many
                if many + more and room[0][unit] <= way * there <= room[1][unit] and not [
                        1 for each, (sign, others, _asked) in enumerate(follow) if each != at and _rows_inside(
                            others[unit], sign * way * there) != _rows_inside(others[unit], sign * days[unit])]:
                    steps += [(abs(there - here), unit, way * there, more)]
            moved = False
            for _far, unit, day, more in sorted(steps):
                if abs(left - more) < abs(left):
                    days[unit], left, moved = day, left - more, True
            if not moved:
                break


def _rows_inside(edges: "list[int]", here: int) -> int:
    """How many of a unit's rows stand inside a cut with its date on a day (`_labelled_rows`)."""
    return sum([1 for edge in edges if here <= edge])


def _moved_with(part: "dict[str, object]", name: str, days: "list[int]", lines: "dict[str, list[str]]", seed: int,
                windows: "dict[str, tuple[int, int]] | None", holes: "dict[str, tuple[str, ...]]") -> None:
    """A date of the units written, in `lines`, on the ``days`` it is moved to, the unit's dates chained to it moved by as
    many days; none of a unit's where one of these would leave its column's days or an order the real dates keep."""
    before, ticks = inside_dates.moments_of_column(part, name, lines[name], holes[name] if name in holes else ())
    moved = {name: (days, ticks)}
    kept: "set[int]" = set()
    for other in _words(part["order"]):
        chain = _object(_object(part["columns"])[other])["chain"]
        if other in moved or other not in lines or not isinstance(chain, dict) or chain["reference"] not in moved:
            continue
        own, clocks = inside_dates.moments_of_column(part, other, lines[other], holes[other] if other in holes else ())
        there = [day if day == ABSENT or before[unit] == ABSENT else day + days[unit] - before[unit]
                 for unit, day in enumerate(own)]
        low, high = _room_in_order(part, other, clocks, {each: lines[each] for each in lines if each not in moved},
                                   inside_dates.days_of_column(part, other, windows), holes)
        kept |= {unit for unit, day in enumerate(there) if day != own[unit] and not low[unit] <= day <= high[unit]}
        moved[other] = there, clocks
    for other in moved:
        spelled = holes[other] if other in holes else ()
        own = inside_dates.moments_of_column(part, other, lines[other], spelled)[0]
        there = [own[unit] if unit in kept else day for unit, day in enumerate(moved[other][0])]
        if there != own:
            lines[other] = inside_dates.cells_of_moments(part, other, (there, moved[other][1]), lines[other], seed, spelled)


def patients_written(zone: "dict[str, object]", dates: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]",
                     rows: int, seed: int, windows: "dict[str, tuple[int, int]] | None" = None,
                     holes: "dict[str, tuple[str, ...]] | None" = None,
                     present: "dict[str, list[bool]] | None" = None) -> "dict[str, list[str]]":
    """The twin's cells of every date of the patient, one a patient, written on its rows (`_units_written`)."""
    return _units_written(zone, PATIENT, names_at(zone, PATIENT), dates, held, rows, seed, windows, holes, present)


def _stays_on(zone: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]", owners: "list[int]",
              holes: "dict[str, tuple[str, ...]] | None") -> "tuple[list[int], int]":
    """The stay of each of the twin's rows, a number, and how many there are (`_within` the patients, `owners`); none
    where the record knows no stay or this twin holds no column of it."""
    name = _word(zone["stay"])
    if name not in held:
        return [], 0
    units, sizes = _numbered(inside_dates.holes_blanked(_cells(held, name, len(owners)),
                                                        holes[name] if holes and name in holes else ()))
    return _within(units, len(sizes), owners, 2)


def _units_written(zone: "dict[str, object]", level: str, names: "list[str]", dates: "dict[str, object]",
                   held: "dict[str, twinstore.HeldColumn]", rows: int, seed: int,
                   windows: "dict[str, tuple[int, int]] | None", holes: "dict[str, tuple[str, ...]] | None",
                   present: "dict[str, list[bool]] | None" = None, left: "typing.Collection[str]" = (),
                   ) -> "dict[str, list[str]]":
    """The twin's cells of the dates ``names`` of the patient, or of the stay (``level``), one a unit, written on its rows;
    nothing is read of its dates still ``left`` to be written.

    `held` holds the twin's columns (its dates as they now stand, the person column, and the columns the ties and the
    clocks read); a unit holds the date where its outcome says so (`inside_dates.filled_by`: a death for every patient
    who died and no other), else as many as in the real table, those their row's columns ask first (`_own_lines`); each
    date is drawn from the first or the last moment of the unit's own rows, or from another date of the unit as it now
    stands, tied to that row's columns, never past an order no real unit breaks; a birth beside an age then moved to where
    the ages of the patient's rows put it (`_born_by_the_ages`, which reads the rows' dates as the dates zone `dates`
    does), a date a yes or no reads to its side of the cut (`_on_its_side`). `windows` and `holes` as
    `inside_dates.write_dates` reads them, ``present`` as `write_dates_held` below does. {} where the zone holds no such
    date. Same zone, twin and seed, same cells; one or two of the twin's columns in memory at a time. Raises LevelsError
    or DatesError on a zone that does not fit the twin."""
    found = zone["patients" if level == PATIENT else "stays"]
    if found is None or not names:
        return {}
    part = _without(_object(found), left)
    handed = [name for name in _words(part["order"]) if name not in names]
    part["given"], part["timeline"] = handed, None
    owners, sizes = _numbered(_cells(held, _word(zone["patient"]), rows))
    stays, stays_count = _stays_on(zone, held, owners, holes)
    units = owners if level == PATIENT else stays
    sizes = sizes if level == PATIENT else _sizes(stays, stays_count)
    count = len(sizes)
    begun, ended = _first_rows(units, count), _first_rows(units, count)
    soonest: "list[tuple[int, int] | None]" = [None] * count
    latest: "list[tuple[int, int] | None]" = [None] * count
    lines: "dict[str, list[str]]" = {}
    for name in [each for each in _object(zone["levels"]) if end_name(each, -1) in handed or end_name(each, 1) in handed]:
        cells = _cells(held, name, rows)
        some = end_name(name, -1) if end_name(name, -1) in handed else end_name(name, 1)
        days, ticks = inside_dates.moments_of_column(part, some, cells, holes[name] if holes and name in holes else ())
        first, last = _ends(days, ticks, units, count)
        for side, picked in ((-1, first), (1, last)):
            if end_name(name, side) in handed:
                lines[end_name(name, side)] = [cells[row] if row >= 0 else "" for row in picked]
        for unit in range(count):
            if first[unit] < 0:
                continue
            sooner, later = soonest[unit], latest[unit]
            here, there = (days[first[unit]], ticks[first[unit]]), (days[last[unit]], ticks[last[unit]])
            if sooner is None or here < sooner:
                soonest[unit], begun[unit] = here, first[unit]
            if later is None or there >= later:
                latest[unit], ended[unit] = there, last[unit]
        del cells, days, ticks
    for name in [each for each in names_at(zone, level) if each in handed]:
        cells = _cells(held, name, rows)
        dated = [day != ABSENT for day in inside_dates.moments_of_column(
            part, name, cells, holes[name] if holes and name in holes else ())[0]]
        lines[name] = _unit_cells(cells, dated, _filled_units(dated, units, sizes, False, seed, name), units)
    to_fill = present if present is not None else {}
    whole = _words(zone["whole"]) + [name for name in to_fill]
    before = [name for name in names if level == STAY or _beside_the_first(part, name)]
    beside_of = {name: begun if name in before else ended for name in names}
    told = _object(zone["told"]) if "told" in zone else {}
    own_lines, chosen_of = _own_lines(part, names, held, units, sizes, whole, seed, holes, to_fill,
                                      _said_to_fill(zone, held, rows), _object(zone["held"]) if "held" in zone else {}, told,
                                      beside_of, stays if level == PATIENT else [])
    for name in own_lines:
        lines[name] = own_lines[name]
    given = _at(held, sorted(_labels_in(part)), begun if level == STAY else ended, rows)
    drawn = inside_dates.write_dates(part, count, None, given, None, {name: chosen_of[name] for name in names if name in to_fill},
                                     seed, lines, frozenset(), windows, holes)
    for name in drawn:
        lines[name] = drawn[name]
    for near, picked in ((before, begun), ([name for name in names if name not in before], ended)):
        if near:
            beside = _at(held, inside_dates.tie_columns(part), picked, rows)
            beside[_ROWS_HELD] = [f"{size}" for size in sizes]
            _drawn_again(part, near, lines, beside, seed, windows, holes)
    for rule in [_object(rule) for rule in typing.cast("list[object]", zone["ages"])]:
        if rule["from"] in names:
            _born_by_the_ages(rule, part, dates, held, lines, units, soonest, seed, windows, holes)
    for name in _in_their_turn(part, told, names):
        _on_its_side(part, dates, name, _object(told[name]), held, beside_of[name], units, sizes,
                     stays if level == PATIENT else [], chosen_of, lines, seed, windows, holes if holes is not None else {})
    _times_linked(part, lines, count, seed, holes)
    out: "dict[str, list[str]]" = {}
    for name in names:
        out[name] = _on_rows(zone, part, name, _cells(held, name, rows), lines[name], chosen_of[name], units, name in whole,
                             seed, holes[name] if holes and name in holes else ())
    return out


def _born_by_the_ages(rule: "dict[str, object]", part: "dict[str, object]", dates: "dict[str, object]",
                      held: "dict[str, twinstore.HeldColumn]", lines: "dict[str, list[str]]", units: "list[int]",
                      soonest: "list[tuple[int, int] | None]", seed: int,
                      windows: "dict[str, tuple[int, int]] | None", holes: "dict[str, tuple[str, ...]] | None") -> None:
    """A patient's date the rows write the whole years from (`inside_dates.ages_beside`: a birth beside an age) moved, in
    `lines`, to a day on which those years are right on the patient's first row and on every other that can be right
    with it (`inside_dates.days_born`), never past the patient's first date nor out of its column's days (a patient whose
    age no birth of the column gives keeps the birth drawn)."""
    name, column, event = _word(rule["from"]), _word(rule["column"]), _word(rule["to"])
    if column not in held:
        return
    holed = holes if holes is not None else {}
    events, _ticks = inside_dates.moments_of_column(dates, event, _cells(held, event, len(units)),
                                                    holed[event] if event in holed else ())
    born = inside_dates.days_born(units, len(soonest), _cells(held, column, len(units)), events)
    spelled = holed[name] if name in holed else ()
    days, ticks = inside_dates.moments_of_column(part, name, lines[name], spelled)
    room = inside_dates.days_of_column(part, name, windows)
    by_week = inside_dates.follows_the_week(days)
    moved = list(days)
    for unit, window in enumerate(born):
        first = soonest[unit]
        if window is None or first is None or days[unit] == ABSENT:
            continue
        low, high = max(window[0], room[0]), min(window[1], first[0], room[1])
        moved[unit] = inside_dates.born_within(days[unit], (low, high), by_week) if low <= high else days[unit]
    if moved != days:
        lines[name] = inside_dates.cells_of_moments(part, name, (moved, ticks), lines[name], seed, spelled)


def _kept_apart(zone: "dict[str, object]", names: "list[str]", lines: "dict[str, list[str]]", owners: "list[int]",
                seed: int, holes: "dict[str, tuple[str, ...]] | None") -> None:
    """The stays of a patient that would begin before the end of the one before moved after it, by whole weeks, every
    later stay of the patient with them (`_stand_apart`), in `lines`."""
    moments: "dict[str, tuple[list[int], list[int]]]" = {}
    for name in names:
        moments[name] = inside_dates.moments_of_column(zone, name, lines[name], holes[name] if holes and name in holes else ())
    spans = _spans(moments, names, len(owners))
    moved = [0] * len(owners)
    ended: "dict[int, int]" = {}
    pushed: "dict[int, int]" = {}
    for unit in range(len(owners)):
        span, owner = spans[unit], owners[unit]
        if span is None:
            continue
        weeks = pushed[owner] if owner in pushed else 0
        if owner in ended and span[0][0] + weeks < ended[owner]:
            weeks += inside_dates.WEEK * ((ended[owner] - span[0][0] - weeks + inside_dates.WEEK - 1) // inside_dates.WEEK)
        moved[unit], pushed[owner], ended[owner] = weeks, weeks, span[1][0] + weeks
    if not [weeks for weeks in moved if weeks]:
        return
    for name in names:
        days, ticks = moments[name]
        lines[name] = inside_dates.cells_of_moments(
            zone, name, ([day if day == ABSENT else day + weeks for day, weeks in zip(days, moved)], ticks), lines[name],
            seed, holes[name] if holes and name in holes else ())


def stays_written(zone: "dict[str, object]", dates: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]",
                  rows: int, seed: int, windows: "dict[str, tuple[int, int]] | None" = None,
                  holes: "dict[str, tuple[str, ...]] | None" = None,
                  present: "dict[str, list[bool]] | None" = None) -> "dict[str, list[str]]":
    """The twin's cells of the stays' own dates, one a stay, and of the date their rows are placed by, inside them.

    The stays of a patient, in the order of their first rows, are drawn as a patient's rows are (`inside_dates.write_dates`
    over a table of one line a stay: the first dates' calendar, the days to the next stay, each other date from the one
    it is chained to), the months held to the stays' own calendar (a winter's admissions stay a winter's), their
    distances tied to the stay's first row and to how many rows it holds, and kept apart where the real ones are; then
    the first and the last date of the stay's rows, from the stay's own dates and its length; then the rows between the
    two (`inside_dates.rows_between`). `held`, `windows`, `holes` and ``present`` as `patients_written` reads them. Same
    inputs, same cells."""
    part = _object(zone["stays"])
    own, anchor = names_at(zone, STAY), _word(zone["anchor"])
    every, _patients = _numbered(_cells(held, _word(zone["patient"]), rows))
    units, count = _stays_on(zone, held, every, holes)
    sizes = _sizes(units, count)
    begun = _first_rows(units, count)
    people = _at(held, [_word(zone["patient"])], begun, rows)[_word(zone["patient"])]
    owners = [every[row] for row in begun]
    to_fill = present if present is not None else {}
    whole = _words(zone["whole"]) + [name for name in to_fill]
    told = _object(zone["told"]) if "told" in zone else {}
    lines, chosen_of = _own_lines(part, own, held, units, sizes, whole, seed, holes, to_fill,
                                  _said_to_fill(zone, held, rows), _object(zone["held"]) if "held" in zone else {}, told,
                                  {name: begun for name in own}, [])
    ends = [end_name(anchor, -1), end_name(anchor, 1)] if anchor else []
    given = _at(held, sorted(_labels_in(part)), begun, rows)
    beside = _at(held, [name for name in inside_dates.tie_columns(part) if name[:1] != _MARK], begun, rows)
    beside[_ROWS_HELD] = [f"{size}" for size in sizes]
    first = _without(part, ends)
    drawn = inside_dates.write_dates(first, count, people, given, None, {name: chosen_of[name] for name in own if name in to_fill},
                                     seed, lines, frozenset(), windows, holes, frozenset({inside_dates.timeline_held(first)}))
    for name in drawn:
        lines[name] = drawn[name]
    _drawn_again(first, own, lines, beside, seed, windows, holes)
    placing = _numbers_that_place(dates, own, held, lines)
    _placed_by_numbers(first, placing, own, held, begun, lines, rows, seed, windows, holes)
    for name in _in_their_turn(first, told, own):
        _on_its_side(first, dates, name, _object(told[name]), held, begun, units, sizes, [], chosen_of, lines, seed, windows,
                     holes if holes is not None else {})
    if zone["apart"] is True:
        _kept_apart(first, own, lines, owners, seed, holes)
    # ...two times whose distance the table stores in hours are left as that number placed them.
    fine = [rule for rule in placing if inside_dates.finer_than_a_day(rule)]
    _times_linked({**first, "durations": fine} if fine else first, lines, count, seed, holes)
    out: "dict[str, list[str]]" = {}
    for name in own:
        out[name] = _on_rows(zone, part, name, _cells(held, name, rows), lines[name], chosen_of[name], units, name in whole,
                             seed, holes[name] if holes and name in holes else ())
    if not anchor:
        return out
    # ...the first and the last date of the stay's rows, from the stay's own dates as they now stand.
    cells = _cells(held, anchor, rows)
    days, _ticks = inside_dates.moments_of_column(part, ends[0], cells, holes[anchor] if holes and anchor in holes else ())
    dated = to_fill[anchor] if anchor in to_fill else [day != ABSENT for day in days]
    dated_units = _filled_units(dated, units, sizes, False, seed, anchor)
    second = dict(part)
    second["given"] = own
    second["timeline"] = None
    window = {end: windows[anchor] for end in ends} if windows and anchor in windows else {}
    moments: "dict[str, tuple[list[int], list[int]]]" = {}
    for name in own:
        moments[name] = inside_dates.moments_of_column(part, name, lines[name], holes[name] if holes and name in holes else ())
        chain = _object(_object(part["columns"])[name])["chain"]
        if isinstance(chain, dict) and _word(chain["reference"]) in moments:
            beside[_gap_name(name)] = ["" if days_ is None else f"{days_!r}" for days_ in _days_between(
                moments[_word(chain["reference"])], moments[name])]
    drawn = inside_dates.write_dates(second, count, None, given, None, {end: dated_units for end in ends}, seed, lines,
                                     frozenset(), window, holes)
    for name in drawn:
        lines[name] = drawn[name]
    _drawn_again(second, ends, lines, beside, seed, window, holes)
    edges = [inside_dates.moments_of_column(part, end, lines[end]) for end in ends]
    begins, finals = _inside_the_stay(part, own, ends, moments, edges, sizes)
    marked, within = _word(zone["marked"]), _words(zone["within"])
    column = _object(_object(dates["columns"])[anchor])
    placed = inside_dates.rows_between(_object(zone["inside"]), column,
                                       [unit if there else -1 for unit, there in zip(units, dated)], begins, finals,
                                       moments[marked] if marked else None,
                                       _at_rows(held, sorted(_labels_in(column["clock"])), rows), seed, anchor,
                                       (moments[within[0]], moments[within[1]]) if within else None)
    out[anchor] = inside_dates.cells_of_moments(dates, anchor, placed, cells, seed,
                                                holes[anchor] if holes and anchor in holes else ())
    return out


def _numbers_that_place(dates: "dict[str, object]", own: "list[str]", held: "dict[str, twinstore.HeldColumn]",
                        lines: "dict[str, list[str]]") -> "list[dict[str, object]]":
    """The rules (`durations`) of the numbers the real table stores as the days or the hours between two of the stays' own
    dates (`own`, written in `lines`), a number of weeks, months or years aside."""
    rules: "list[dict[str, object]]" = []
    for rule in [_object(each) for each in typing.cast("list[object]", dates["durations"])] if "durations" in dates else []:
        ends = [_word(rule["start"]), _word(rule["end"])] + _words(rule["path"])
        if not inside_dates.is_long(rule) and _word(rule["column"]) in held and not [
                name for name in ends if name not in own or name not in lines]:
            rules += [rule]
    return rules


def _placed_by_numbers(part: "dict[str, object]", rules: "list[dict[str, object]]", own: "list[str]",
                       held: "dict[str, twinstore.HeldColumn]", begun: "list[int]", lines: "dict[str, list[str]]", rows: int,
                       seed: int, windows: "dict[str, tuple[int, int]] | None",
                       holes: "dict[str, tuple[str, ...]] | None") -> None:
    """The dates of the stays, a line a stay (`lines`), placed by the numbers the real table stores as the days between two of
    them (`rules`: `_numbers_that_place`), read on the stay's first row (`begun`): the later date where the number puts
    it, a date in its way inside the room left, as `inside_dates.durations_held` places the dates of a row. In place.

    WHY THE NUMBER LEADS (plan P4-D744). The number is drawn with the values the description publishes and with its ties to
    the row's other columns; the days between two dates drawn apart are not: in a public table of 65,728 operations the
    operation's date, drawn from the admission by itself, moved the discharge behind it, and the median stay of the twin
    was 4 days for 2 -- the number then followed the dates. A number of weeks, months or years is left to them."""
    if not rules:
        return
    cells = _at(held, [_word(rule["column"]) for rule in rules], begun, rows)
    for name in own:
        if name in lines:
            cells[name] = lines[name]
    placed = inside_dates.durations_held({**part, "durations": rules}, cells, len(begun), seed, windows, holes)
    for name in placed:
        lines[name] = placed[name]


def _at_rows(held: "dict[str, twinstore.HeldColumn]", names: "list[str]", rows: int) -> "dict[str, list[str]]":
    """The twin's cells of the label columns `names`, whole."""
    return {name: _cells(held, name, rows) for name in names if name in held}


def _inside_the_stay(part: "dict[str, object]", own: "list[str]", ends: "list[str]",
                     moments: "dict[str, tuple[list[int], list[int]]]", edges: "list[tuple[list[int], list[int]]]",
                     sizes: "list[int]") -> "tuple[list[tuple[int, int]], list[tuple[int, int]]]":
    """Each stay's first and last moment of its rows, the last never before the first, both on the side of the stay's own
    dates every real row stands on; a stay of one row has one moment."""
    after = [first for first, second in typing.cast("list[list[str]]", part["orders"]) if first in own and second == ends[0]]
    until = [second for first, second in typing.cast("list[list[str]]", part["orders"]) if first == ends[1] and second in own]
    begins: "list[tuple[int, int]]" = []
    finals: "list[tuple[int, int]]" = []
    for unit in range(len(sizes)):
        begin = (edges[0][0][unit], edges[0][1][unit])
        final = (edges[1][0][unit], edges[1][1][unit]) if sizes[unit] > 1 else begin
        if begin[0] == ABSENT or final[0] == ABSENT:
            begins += [(ABSENT, -1)]
            finals += [(ABSENT, -1)]
            continue
        low = [(moments[name][0][unit], moments[name][1][unit]) for name in after if moments[name][0][unit] != ABSENT]
        high = [(moments[name][0][unit], moments[name][1][unit]) for name in until if moments[name][0][unit] != ABSENT]
        for bound in high:
            begin, final = _not_past(begin, bound, 1), _not_past(final, bound, 1)
        for bound in low:
            begin, final = _not_past(begin, bound, -1), _not_past(final, bound, -1)
        begins += [begin]
        finals += [max(begin, final)]
    return begins, finals


def _not_past(moment: "tuple[int, int]", bound: "tuple[int, int]", side: int) -> "tuple[int, int]":
    """A moment held at or before a bound (``side`` 1) or at or after it (-1); a bound written as a day alone bounds the
    day, and a moment written so keeps no clock."""
    if side * (moment[0] - bound[0]) < 0 or (moment[0] == bound[0] and (moment[1] < 0 or bound[1] < 0)):
        return moment
    if moment[0] != bound[0]:
        return bound[0], bound[1] if moment[1] >= 0 and bound[1] >= 0 else moment[1]
    return moment if side * (moment[1] - bound[1]) <= 0 else bound


def write_dates_held(zone: "dict[str, object]", dates: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]",
                     rows: int, people: "list[str] | None", given: "dict[str, list[str]]", seed: int,
                     months: "dict[str, list[str]]", months_held: "frozenset[str]",
                     windows: "dict[str, tuple[int, int]] | None" = None,
                     holes: "dict[str, tuple[str, ...]] | None" = None,
                     months_calendar: "frozenset[str]" = frozenset(), again: "list[int] | None" = None,
                     present: "dict[str, list[bool]] | None" = None) -> "dict[str, twinstore.HeldColumn]":
    """`inside_dates.write_dates_held` for a record that holds the dates' levels: the cells of every date column of the
    dates zone `dates`, the stays' own dates first where there is a stay, then the rows', then the patients'.

    `held` holds the twin's other columns (the patient, the stay, the columns the ties read); the other arguments as the
    dates zone's writer reads them. Where the twin's stays are dealt later (the zone's `dealt`), the first draw writes
    every date of a stay as a row's, and the draw made once they are dealt writes them all, the rows taken in the order
    ``again`` gives (`rows_to_date`). ``present`` names the rows to fill of a column `months` leaves out because the
    description's twin holds it blank: its dates, their months and their spellings are the record's, and a date of the
    stay or of the patient stands on every row of a unit one of whose rows is named. Same inputs, same cells. Raises
    LevelsError or DatesError on a zone that does not fit the twin (the caller then keeps the description's own dates)."""
    if again is not None and again != list(range(rows)):
        return _put_back(write_dates_held(
            zone, dates, _taken(zone, dates, held, again), rows, [people[row] for row in again] if people is not None else None,
            {name: [given[name][row] for row in again] for name in given}, seed,
            {name: [months[name][row] for row in again] for name in months}, months_held, windows, holes, months_calendar,
            list(range(rows)), {name: [present[name][row] for row in again] for name in present} if present else None), again)
    now = dict(held)
    for name in months:
        now[name] = twinstore.held_column(months[name])
    to_fill = {name: present[name] for name in present if name not in months} if present else {}
    for name in to_fill:
        now[name] = twinstore.held_column([""] * rows)
    own = names_at(zone, PATIENT)
    by_stay = zone["stays"] is not None and (again is not None or zone["dealt"] is not True)
    view = _rows_view(zone, dates) if by_stay else _without(dates, own)
    out: "dict[str, twinstore.HeldColumn]" = {}
    cells = {name: months[name] for name in months if name not in own}
    if by_stay:
        placed = stays_written(zone, dates, now, rows, seed, windows, holes, to_fill)
        for name in placed:
            cells[name] = placed[name]
            out[name] = twinstore.held_column(placed[name])
    written = inside_dates.write_dates_held(view, rows, people, given, None, to_fill, seed, cells,
                                            months_held - frozenset(out), windows, holes,
                                            frozenset() if by_stay else months_calendar)
    for name in written:
        out[name] = written[name]
    del cells
    for name in out:
        now[name] = out[name]
    last = patients_written(zone, dates, now, rows, seed, windows, holes, to_fill)
    for name in last:
        out[name] = twinstore.held_column(last[name])
    return out


def _taken(zone: "dict[str, object]", dates: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]",
           order: "list[int]") -> "dict[str, twinstore.HeldColumn]":
    """The columns the writer of a twin's dates reads (its dates, the patient, the stay, the columns the ties and the
    clocks read), their rows in the order `order` takes them."""
    names = {_word(zone["patient"]), _word(zone["stay"])} | set(_words(dates["order"])) | _labels_in(zone) | _labels_in(dates)
    told = _object(zone["told"]) if "told" in zone else {}
    for name in told:
        names |= set(inside_dates.told_columns(_object(told[name]))) | {
            _word(_object(rule)["column"]) for rule in typing.cast("list[object]", _object(told[name])["cuts"])}
    said = _object(zone["filled_by"]) if "filled_by" in zone else {}
    names |= {_word(_object(said[name])["column"]) for name in said}
    for part in (zone["patients"], zone["stays"]):
        names |= set(inside_dates.tie_columns(_object(part))) if part is not None else set()
    out: "dict[str, twinstore.HeldColumn]" = {}
    for name in sorted(names):
        if name in held:
            cells = _cells(held, name, len(order))
            out[name] = twinstore.held_column([cells[row] for row in order])
    return out


def _put_back(written: "dict[str, twinstore.HeldColumn]", order: "list[int]") -> "dict[str, twinstore.HeldColumn]":
    """Columns written on rows taken in the order `order`, each cell on its own row."""
    out: "dict[str, twinstore.HeldColumn]" = {}
    for name in written:
        cells = [""] * len(order)
        for row, cell in zip(order, twinstore.column_cells(written[name])):
            cells[row] = cell
        out[name] = twinstore.held_column(cells)
    return out


def rows_kept_apart(zone: "dict[str, object]", dates: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]",
                    rows: int, seed: int, windows: "dict[str, tuple[int, int]] | None" = None,
                    holes: "dict[str, tuple[str, ...]] | None" = None) -> "dict[str, list[str]]":
    """The twin's dates of the row where a row of a patient would begin before the row before it ends and no real one does
    (the zone's `rows_apart`): that row and the patient's later ones moved after it, by whole weeks, all their dates with
    them, and all the patient's rows back by whole weeks where the last would pass its column's window and the first stays
    in its own. Only the columns that change; {} where the zone names no such dates. `windows` and `holes` as
    `patients_written` reads them."""
    names = _words(zone["rows_apart"])
    if not names:
        return {}
    moments: "dict[str, tuple[list[int], list[int]]]" = {}
    for name in names_at(zone, ROW):
        moments[name] = inside_dates.moments_of_column(dates, name, _cells(held, name, rows),
                                                       holes[name] if holes and name in holes else ())
    owners, _held = _numbered(_cells(held, _word(zone["patient"]), rows))
    ordered = _rows_in_time(moments[names[0]], owners)
    days_of = {name: moments[name][0] for name in moments}
    moved = [0] * rows
    week = inside_dates.WEEK
    room = {name: windows[name] for name in moments if windows and name in windows}
    at = 0
    while at < len(ordered):
        last = at + 1
        while last < len(ordered) and owners[ordered[last]] == owners[ordered[at]]:
            last += 1
        weeks, ended = 0, ABSENT
        for row in ordered[at:last]:
            begins, ends = _span_of_row(days_of, names, row)
            if ended != ABSENT and begins + weeks < ended:
                weeks += week * ((ended - begins - weeks + week - 1) // week)
            moved[row], ended = weeks, max(ended, ends + weeks)
        if weeks and room:
            past = max([days_of[name][row] + moved[row] - room[name][1] for row in ordered[at:last] for name in room
                        if days_of[name][row] != ABSENT] + [0])
            left = min([days_of[name][row] + moved[row] - room[name][0] for row in ordered[at:last] for name in room
                        if days_of[name][row] != ABSENT] + [past + week])
            back = week * ((past + week - 1) // week)
            for row in ordered[at:last] if 0 < back <= left else []:
                moved[row] -= back
        at = last
    if not [weeks for weeks in moved if weeks]:
        return {}
    out: "dict[str, list[str]]" = {}
    for name in moments:
        days, ticks = moments[name]
        out[name] = inside_dates.cells_of_moments(
            dates, name, ([day if day == ABSENT else day + weeks for day, weeks in zip(days, moved)], ticks),
            _cells(held, name, rows), seed, holes[name] if holes and name in holes else ())
    return out


def _drawn_from(part: "dict[str, object]", names: "list[str]") -> "set[str]":
    """The dates a zone draws its columns other than ``names`` from."""
    entries = _object(part["columns"])
    out: "set[str]" = set()
    for name in entries:
        for key in ("chain", "link", "alone") if name not in names else ():
            held = _object(entries[name])[key] if key in _object(entries[name]) else None
            if isinstance(held, dict):
                out |= {_word(held["reference"])}
    return out


def _drawn_after(zone: "dict[str, object]", dates: "dict[str, object]", level: str) -> "list[str]":
    """The dates most units lack and the other columns of their rows, or a label, say which hold (a death, a transfer to
    another ward): written on the finished twin after the unit's other dates and all these decide, so what says it
    stands. None that another date is drawn from, nor, of a stay, one its rows stand about or between.

    A DATE MOST UNITS HOLD KEEPS ITS TURN (`FILLED_ENOUGH`, plan P4-D744). In a public table of 65,728 operations 14 had
    no discharge: written after the operation's date, which no real one follows, the discharge was moved to it, and the
    median stay of the twin was 4 days for 2."""
    found = zone["patients" if level == PATIENT else "stays"]
    if found is None:
        return []
    said, told = (_object(zone[key]) if key in zone else {} for key in ("filled_by", "told"))
    kept = [_word(zone["anchor"]), _word(zone["marked"])] + _words(zone["within"]) if level == STAY else []
    entries, units = _object(_object(found)["columns"]), int(typing.cast(int, _object(found)["rows"]))
    out = [name for name in names_at(zone, level) if name not in kept
           and int(typing.cast(int, _object(entries[name])["present"])) < FILLED_ENOUGH * units
           and (name in said or (name in told and _object(told[name])["holds"] is not None))]
    while out:
        read = _drawn_from(_object(found), out) | (_drawn_from(dates, out) if level == STAY else set())
        if not [name for name in out if name in read]:
            break
        out = [name for name in out if name not in read]
    return out


def _told_by(zone: "dict[str, object]", names: "list[str]", held: "dict[str, twinstore.HeldColumn]", rows: int,
             holes: "dict[str, tuple[str, ...]] | None") -> "frozenset[str]":
    """The columns of one value a patient or a stay some of the dates ``names`` were placed by (`_told`'s ``rows``); those
    of one value a stay on this twin where the record could not tell (a table so long that the ties read few stays twice)."""
    told = _object(zone["told"]) if "told" in zone else {}
    out: "set[str]" = set()
    unsure: "set[str]" = set()
    for found in [_object(told[name]) for name in names if name in told]:
        terms = typing.cast("list[list[object]]", found["terms"]) + typing.cast("list[list[object]]", found["alike"])
        for term, like in zip(terms, typing.cast("list[list[object]]", found["rows"]) if "rows" in found else []):
            if like[1] is None:
                unsure |= {inside_dates.told_column(term)}
            elif float(typing.cast(float, like[1])) >= SHARE:
                out |= {inside_dates.told_column(term)}
    unsure = {name for name in unsure if name in held and name not in out}
    if unsure:
        owners, sizes = _numbered(_cells(held, _word(zone["patient"]), rows))
        stays, count = _stays_on(zone, held, owners, holes)
        for name in unsure:
            number: "dict[str, int]" = {}
            for cell in _cells(held, name, rows):
                if cell not in number:
                    number[cell] = len(number)
            value = [number[cell] for cell in _cells(held, name, rows)]
            if _one_each(_split(value, value, stays if stays else owners, count if stays else len(sizes))):
                out |= {name}
    return frozenset(out)


def last_written(zone: "dict[str, object]", dates: "dict[str, object]", held: "dict[str, twinstore.HeldColumn]",
                 rows: int, seed: int, windows: "dict[str, tuple[int, int]] | None" = None,
                 holes: "dict[str, tuple[str, ...]] | None" = None, placed_elsewhere: "typing.Collection[str]" = (),
                 no_number_of_its_own: "typing.Collection[str]" = (),
                 decided_elsewhere: "typing.Collection[str]" = ()) -> "dict[str, list[str]]":
    """The columns of a finished twin the dates' levels change, their cells: a patient's rows kept apart where the real
    ones are (`rows_kept_apart`); then what the stays' dates decide; the patients' dates every patient holds, from the
    rows as every step before left them (`_units_written`), and what these decide; then the dates some stays lack
    (`_drawn_after`: a transfer goes by the severity the twin ends with), and what these decide; last those some patients
    lack (a death goes by the age and the days in hospital the twin ends with), and what these decide.

    What a date decides is each number the real table stores as the days between it and another
    (`inside_dates.durations_written`), for one date a patient cannot be placed by a number that differs from row to row,
    on the rows that hold both dates where the real table has it so; then each yes or no the days between two dates
    decide (a death within thirty days: `inside_dates.cuts_written`); then every other column of the row a gap to it
    places (a result after an operation: `inside_dates.placed_by_dates`), but for one that placed the date itself (the
    severity of a stay, `_told_by`; the age beside a birth).

    `held`, `windows` and `holes` as `patients_written` reads them. A column of `placed_elsewhere` (one another zone
    writes by its own rule) is never dealt again by a gap, one of `decided_elsewhere` never by the days it stores or
    that decide it, and one of `no_number_of_its_own` (an age the description top-codes) never written as a number.
    Only the columns that change; same inputs, same cells. Raises as `patients_written`."""
    now = dict(held)
    out: "dict[str, list[str]]" = rows_kept_apart(zone, dates, now, rows, seed, windows, holes)
    for name in out:
        now[name] = twinstore.held_column(out[name])
    rules = [_object(rule) for rule in typing.cast("list[object]", zone["cuts"])]
    after = {level: _drawn_after(zone, dates, level) for level in (STAY, PATIENT)}
    steps = [("", [name for name in _held_by_stay(zone) if name not in after[STAY]]),
             (PATIENT, [name for name in names_at(zone, PATIENT) if name not in after[PATIENT]]),
             (STAY, after[STAY]), (PATIENT, after[PATIENT])]
    aged = [_object(rule)["from"] for rule in typing.cast("list[object]", zone["ages"])]
    decided = {_word(rule["column"]) for rule in rules} | set(
        inside_dates.numbers_counted(dates, _held_by_stay(zone) + names_at(zone, PATIENT)))
    for at, (level, names) in enumerate(steps):
        left = [name for _level, others in steps[at + 1:] for name in others]
        part = _without(dates, left)
        written = _units_written(zone, level, names, dates, now, rows, seed, windows, holes, None, left) if level else {}
        for name in written:
            if written[name] != twinstore.column_cells(now[name]):
                out[name] = written[name]
                now[name] = twinstore.held_column(written[name])
        del written
        ruled = [rule for rule in rules if (rule["first"] in names or rule["second"] in names) and rule[
            "first"] not in left and rule["second"] not in left]
        for way in ("stored", "decided", "placed") if names else ():
            read = inside_dates.cut_columns(ruled) if way == "decided" else inside_dates.level_columns(part, names)
            cells = {name: _cells(now, name, rows) for name in read if name in now}
            if way == "placed":
                moved = inside_dates.placed_by_dates(
                    part, [name for name in names if name not in aged], cells, rows, seed,
                    frozenset(placed_elsewhere) | decided | _told_by(zone, names, now, rows, holes), holes)
            elif way == "stored":
                moved = inside_dates.durations_written(part, names, cells, rows, seed, frozenset(decided_elsewhere) | frozenset(
                    no_number_of_its_own), holes, _words(zone["beside"]))
            else:
                people = _cells(now, _word(zone["patient"]), rows) if ruled else []
                moved = inside_dates.cuts_written(dates, ruled, cells, people, decided_elsewhere, holes,
                                                  _object(zone["told"]) if "told" in zone else {})
            del cells
            for name in moved:
                out[name] = moved[name]
                now[name] = twinstore.held_column(moved[name])
    return out
