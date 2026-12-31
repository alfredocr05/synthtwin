"""THE TRAJECTORIES ZONE OF THE INSIDE RECORD: a patient's visits as a model kept on the protected computer (lane IN-3, plan P4-D498).

WHAT IT IS. A table of several rows a patient holds, beside each
patient's fixed columns (an arm, an age, a clinic), the patient's visits:
how many rows each patient has, how far apart its dated rows lie, and how
each repeated number and each repeated yes/no outcome moves within the
patient. The strict description could only publish these as rounded
spreads over bands of at least the floor of patients, so the twin's long
patients were cut short, its visit gaps took no shape, its yes/no outcomes
carried no patient at all and its random effects were normal by
construction. The inside record stays on the computer the real table is
on (`inside`, plan P4-D495), so this zone carries them as a MODEL at full
resolution, never as data:

* `census`: how many patients hold each number of rows (exact; the long
  patients included), never a patient or a row;
* `gaps`: the anchor date column's gaps between a patient's consecutive
  rows as a quantile function of `GAP_GRID` points, the share of a gap's
  normal score a patient keeps (its pace), the gaps' serial correlation,
  and the pace's correlation with the patient's number of rows;
* `numbers`: for each repeated number column, on its scale (standardized
  where its skew is small, or where what a first fit of its fixed part
  leaves is -- lane STATS-C --, else the normal scores of its mid-ranks) and
  its time axis (positions, or years since the patient's first dated row,
  whichever each patient's own line leaves less on), the fixed part by
  least squares with errors robust to the patients, each term but the
  intercept and the time kept where its z reaches `GATE_Z` once the weaker
  ones are set aside, one at a time (time, its
  square, every patient-fixed column, the time and its square by every
  patient-fixed label of at most `BY_LEVELS` levels, the patient's number
  of rows); the random level and slope as DISTRIBUTIONS: their spreads and
  correlation by EM with each patient's line read with the noise its
  rows' times and the AR(1) noise give (maximum likelihood), their shapes
  as quantile functions of `SHAPE_GRID` points of the standardized
  predictions of the patients read reliably; the noise and its lag-one
  coefficient (calibrated for short series on the patients' own times);
  and the correlations between columns within a row and between patients'
  levels, and, in a table that is not keyed, INSIDE a patient, each row
  taken off its patient's mean (plan P4-D914): one number for each two
  columns, over at least `PATIENTS_AT_LEAST` patients with two rows or
  more that hold both, nought where fewer do; no value and no patient;
* `binaries`: for each repeated yes/no column, a LATENT THRESHOLD: a
  probit on the same patient-fixed columns, time and the patient's rows,
  with a term on each repeated number column of the same row, one on the
  patient's average of it (plan P4-D914), and two on
  each earlier yes/no column it goes with (`COMPANIONS_MOST`: the row's
  own answer, and how often the patient's rows hold its yes), the pairs of
  answers no row holds together, and the
  latent within-patient correlation from the pairs of one patient's rows
  (the bivariate normal by its Hermite series, so a pair's joint chance
  needs no special function);
* `keys`, on a KEYED LONG TABLE (a label of three levels or more moving
  within patients, the one that fixes the most other labels, and at least
  one: an item, a test): each key level's value column (the first of the row's content
  numeric on nine tenths of the level's cells), the label that sets its
  scale where one does (a unit: groups whose typical values stand
  `SCALE_RATIO` times apart), and the same two-level model read on the
  level's rows alone, on the normal scores within each unit;
* `laid`, for a table of visits that a cell of two numbers (a blood
  pressure written `120/80`) made read as a keyed one: each number's change
  over time as it is laid on the twin's values (plan P4-D713).

A test holds the zone's size to the columns, levels and grid points:
doubling the rows of an invented table moves it by a few per cent.

HOW THE TWIN READS IT (`applied`, after the generator's patient walk made
the patients, their fixed columns and their rows), in two steps, the
second reading the time axis the first leaves (the dates zone, lane IN-5,
may run its own between them at the merge): (1) the long patients: each
twin patient's number of rows is set by rank to the census, rows moving
from a patient of too many to one of too few, inside the same
patient-fixed labels first (the moved rows take the receiving patient's
key and fixed cells); (2) the position column written 1, 2, ... again;
(3) the anchor, a date or a clock, timed again from each patient's first
moment by the gap model, every other date column of the row moved with
it (never in the generate step, `twin_with_zone`, which times no date:
there every date column moves with its rows and the dates zone writes
its own again over the patients the rows form, every day of the month
made up; Codex's review of batch 4w, item 2); then (4) each repeated number column's present cells DEALT to the
rows in the order of their latent scores (so the column's values stand
exactly as the generator wrote them, and only their arrangement carries
the model); (5) each yes/no column's present cells dealt the same way by
the latent threshold, on the twin's own (dealt) numbers and yes/no
columns before it; (6) on a keyed
table, each key level's rows' content (the value and every cell standing
with it: its unit, its copy, its flag) dealt by the level's latent
scores inside each unit. Every random quantity comes from SplitMix64
words seeded by the twin's seed; every operation is binary64 `+ - * /`
and `sqrt` in the order written, with the shared module's logarithm,
exponential and normal quantile, so a twin is the same on every machine.

WHY IT NEEDS THE PATIENT LAYER. The zone carries trajectories, not the
skeleton they ride on: the patients, their fixed columns and the order of
their rows are the patient walk's (`patient_walk`), which runs where the
description's `grain` stands. The layer's sub-switch guarded what a SHARED
description publishes in patients; the inside record is never shared, so
nothing the switch guarded applies to it, but without the walk a twin has
no patients to give a trajectory to: `profile` writes the zone only where
the layer stands and `generate` applies it only where `grain` does.

NOTHING HERE PRINTS A VALUE. The producer returns the zone, the generator
returns cells; neither writes a line.
"""

import dataclasses
import math
import typing

from synthtwin import chain_walk, parsing

ZONE = "trajectories"
ZONE_VERSION = 1
# The grids: a gap's quantile function, a random effect's shape.
GAP_GRID = 1001
SHAPE_GRID = 101
# A census of rows a patient keeps every number it holds up to this many
# different numbers of rows, else a quantile function of `GAP_GRID` points.
CENSUS_CAP = 1000
# A label column of the patient enters a fixed part as one indicator a level
# but its commonest, where it has at most this many levels; past it, not at all.
LEVELS_AT_MOST = 30
# ...and the time by its levels where it has at most this many.
BY_LEVELS = 4
# A term of a fixed part whose robust z is under this is set to nought, the
# weakest first and one at a time (`_kept_terms`), the intercept and the
# time's own term apart.
GATE_Z = 1.96
# A zone stands only where at least this many patients hold two rows or more.
PATIENTS_AT_LEAST = 50
# A label sets a key's scale (a unit) where its groups' typical values stand this many times apart.
SCALE_RATIO = 3.0
# A keyed long table's row content is dealt among rows whose patients hold the same fixed labels (lane STATS-H). Dealt
# across them, only the key's value column carried a fixed label, through its trajectory: on an invented keyed table
# (an item key that fixes its unit), a yes/no held once a patient moved a row's dose by 4.85 real and by 0.04 after
# the dealing across the yes/no.
KEYED_BY_FIXED_LABELS = True
# ...and each number held once a patient by the tenth of the patients its value stands in: on an invented keyed table,
# a patient's score at entry moved a row's dose by 0.30 a point real and by 0.00 after the dealing across scores.
KEYED_BY_FIXED_NUMBER_BANDS = 10
# A key is a label that fixes another (an item its unit, a test its reference range, a drug its route); a label of
# three levels or more that fixes none (a ward, a department) is no key, and the table's row content stays where the
# relations zone drew it (lane STATS-H). Read as a key, such a label had each row's content dealt among its level's
# rows by the first content number's trajectory alone, across patients: on an invented intensive-care table keyed so
# by its ward, a patient's own creatinine level (one-way intraclass correlation 0.64 real, 0.63 on the relations
# zone's draw) came back 0.00, and bilirubin's 0.34 came back 0.00.
KEYED_ONLY_WHERE_THE_KEY_FIXES = True
# The rounds that set a date anchor's gaps to their shape and its moments to the real calendar in turn.
CALENDAR_ROUNDS = 4
# The fits of a table read at most this many rows, of whole patients.
FIT_ROWS = 200000
# A COURSE NEEDS THREE TIMES (lane FEW, plan P4-D704). A patient's own level, slope and noise are told apart from three
# rows at different times or more. Where most patients of several rows hold two, or rows of one day -- the two eyes of
# one examination, a mother's two births -- a number's fit fails or reads chance, and each yes/no column was still
# dealt again by its patient, its time and the numbers that had a fit: on 12,500 invented patients examined in both
# eyes the pressure, 3.06 higher in the eyes with glaucoma, was drawn 3.10 higher and stood 0.03 higher once the
# yes/no columns had been dealt again. There the repeated columns now keep what the relations' draw wrote, a
# patient's own share of each included, and this zone keeps its census and its gaps. The share is of the patients of
# two rows or more, three different first dates (or rows, where no date moves) or more held. Nought: as before.
COURSE_SHARE = 0.5
COURSE_TIMES = 3
# A random effect's shape is read from the patients whose own line holds at least this share of its spread.
RELIABLE = 0.8
# The rows of a patient its yes/no pairs read (the first ones, in order).
PAIR_ROWS = 8
# The Hermite series' terms.
HERMITE_TERMS = 40
# THE YES/NO COLUMNS OF ONE ROW GO TOGETHER (plan P4-D730). Each is dealt along the patient by its own model, and that
# model read the row's numbers alone: on an invented table of visits a cough went with a fever by a log odds of 1.50, in
# the twin by 0.03. A later one's model now reads the earlier ones it goes with, the closest first, at most this many...
COMPANIONS_MOST = 4
# ...each this many standard errors from chance, its rows read as independent (`gated_fit` then judges it by patients).
COMPANION_Z = 4.0
# ...the rows of an answer written as one whole number this many at a time (`_rows_as_bits`).
_BITS_AT_ONCE = 1024
# Two answers no real row holds together (a resistant germ where no culture was taken) are never dealt together, where
# chance alone would put this many of the rows read, or more, on that pair.
NEVER_EXPECTED = 20.0
# ...what a row that may not take an answer adds to its score, or takes from it: past any score a model gives.
NEVER_SCORE = 1000.0
# The most a correlation or a lag-one coefficient is held to.
CORR_MOST = 0.95
LAG_MOST = 0.95
LAG_LEAST = -0.5
# A year in seconds (365.25 days).
SECONDS_A_YEAR = 31557600
SECONDS_A_DAY = 86400
# The kinds of a date column's cells.
KIND_DATE = "date"
KIND_MINUTE = "minute"
KIND_SECOND = "second"
KINDS = (KIND_DATE, KIND_MINUTE, KIND_SECOND)
AXIS_POSITION = "position"
AXIS_YEARS = "years"
SCALE_LINEAR = "linear"
SCALE_NORMAL = "normal"
# A number column is read on the linear scale where its skew is under this.
SKEW_CUT = 0.2
# THE TIES OF A VISIT'S NUMBERS (plan P4-D914). The draw gives each patient a level and a slope and each row a noise of its
# own. The record kept how the patients' levels go together and how the rows do, each a mixture of what stands between
# patients and what stands inside them, and every version drew the levels and the noise by them as they are, the slopes
# each for itself. Two numbers high in the same patients that move against each other from visit to visit (-.70) so
# moved together (+.28); a heart's pumping and its hormone, -.87 over the patients' averages, stood at -.76 in 0.1.0 and
# at -.53 since plan P4-D732. The record now holds the tie INSIDE a patient as well (`_inside_correlation`). What the
# draw gives is worked out beforehand on the twin's own times (`_spread_of`), and each patient's averages, then its rows
# off them, are mixed so that every two numbers go together as kept over the rows and inside a patient, and so over the
# averages too (`_put_right`). The times are read on this many patients spread over the twin...
TIES_READ_ON = 400
# ...no tie is held to more than this (two readings of one course go together wholly, but no draw has a tie of 1)...
TIE_MOST = 0.99
# ...and the slopes go as the levels do, all the way where the tie inside a patient is this share of theirs or more.
SLOPES_AS_LEVELS = 0.25
# A number whose averages, or whose rows off them, are drawn with less spread than this (of scores whose own is about 1)
# is mixed with no other there: nothing is divided by next to nothing.
SPREAD_LEAST = 1e-6
# A repeated number whose one commonest value holds at least this share of its present cells (an atom, such as an
# amount that is nought on most rows) is not dealt by the zone (lane W5-PL): read on one scale, its two parts (whether
# a row holds the atom, and how large the rest are) lose what the columns before it in the relations zone carry, an
# arm's effect on a blood loss's amount halved on the battery's visits table (-0.15 against -0.31), so its cells stay
# where the relations zone dealt them.
ATOM_SHARE = 0.3
# A COLUMN FILLED FOR ONE VALUE OF A YES/NO AND NOT FOR THE OTHER GOES WITH IT (plan P4-D671). A repeated two-valued
# column is dealt again along the patient, and the rest of its row stayed where it stood: on an invented table of two
# medicines the minutes of an infusion, blank for every tablet, stood on 0.50 of the rows of either, and on an invented
# visits table a pain score stood on 0.35 of the visits with no pain. The cells of such a column now go where the value
# goes (`_cells_moved_beside`), so blank or filled, and the numbers under each value, are as the relations zone drew
# them; held where it stood instead, the yes/no lost its own course along the patient (its log odds a visit -0.064
# against the real -0.085 and -0.080 dealt). ONE VALUE DECIDES a column's blanks where its rows hold at most a tenth of
# the filled cells, or of the blank ones, that they would hold were the two values alike, and would hold this many of
# them or more (`_one_value_decides`).
BESIDE_SHARE = 10
BESIDE_ROWS = 30
# Cells read as no value whatever the column.
NO_VALUE = ("", "na", "n/a", "nan", "null", "none", ".", "-")
_MASK = (1 << 64) - 1
_TWO_53 = 9007199254740992.0
_ROOT_TWO_PI = 2.5066282746310002
_ZONE_KEYS = ("binaries", "census", "fixed", "gaps", "numbers", "order", "person", "position", "rows", "version")


# -- text, read under the offline audit's exact type checks ------------------------------------------


def _text(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell


def _bare(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.strip()


def _absent(cell: object) -> bool:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.strip().lower() in NO_VALUE


def _digits(text: str) -> bool:
    if not text:
        return False
    for character in text:
        if character < "0" or character > "9":
            return False
    return True


def _number(cell: object) -> "float | None":
    """A cell written as a plain decimal number (a sign, figures, one point, an exponent), else None."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    text = cell.strip()
    if not text or text.lower() in ("nan", "inf", "-inf", "+inf", "infinity", "-infinity"):
        return None
    for character in text:
        if character not in "0123456789+-.eE":
            return None
    try:
        value = float(text)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def floor_of(value: float) -> int:
    """The greatest whole number at or below `value` (`int` cuts toward nought)."""
    whole = int(value)
    return whole - 1 if whole > value else whole


def _whole(value: float) -> bool:
    return value == float(floor_of(value))


# -- the calendar, in whole numbers ------------------------------------------------------------------


def days_from_civil(year: int, month: int, day: int) -> int:
    """Days since 1970-01-01 of a day of the proleptic Gregorian calendar (H. Hinnant's algorithm)."""
    shifted = year - 1 if month <= 2 else year
    era = (shifted if shifted >= 0 else shifted - 399) // 400
    of_era = shifted - era * 400
    of_year = (153 * (month + (-3 if month > 2 else 9)) + 2) // 5 + day - 1
    of_cycle = of_era * 365 + of_era // 4 - of_era // 100 + of_year
    return era * 146097 + of_cycle - 719468


def civil_from_days(days: int) -> "tuple[int, int, int]":
    """The year, month and day of a count of days since 1970-01-01."""
    shifted = days + 719468
    era = (shifted if shifted >= 0 else shifted - 146096) // 146097
    of_era = shifted - era * 146097
    of_cycle = (of_era - of_era // 1460 + of_era // 36524 - of_era // 146096) // 365
    year = of_cycle + era * 400
    of_year = of_era - (365 * of_cycle + of_cycle // 4 - of_cycle // 100)
    point = (5 * of_year + 2) // 153
    day = of_year - (153 * point + 2) // 5 + 1
    month = point + (3 if point < 10 else -9)
    return (year + 1 if month <= 2 else year), month, day


@dataclasses.dataclass(frozen=True)
class Moment:
    """A date cell read: seconds since 1970-01-01, its kind, and the character between its day and its clock."""

    seconds: int
    kind: str
    joint: str


def moment_of(cell: object) -> "Moment | None":
    """A cell written YYYY-MM-DD, optionally a space or a T and HH:MM or HH:MM:SS; else None."""
    text = _bare(cell)
    if len(text) < 10 or text[4] != "-" or text[7] != "-":
        return None
    if not _digits(text[:4]) or not _digits(text[5:7]) or not _digits(text[8:10]):
        return None
    year, month, day = int(text[:4]), int(text[5:7]), int(text[8:10])
    if month < 1 or month > 12 or day < 1 or day > 31:
        return None
    days = days_from_civil(year, month, day)
    if civil_from_days(days) != (year, month, day):
        return None
    rest = text[10:]
    if not rest:
        return Moment(days * SECONDS_A_DAY, KIND_DATE, " ")
    joint = rest[0]
    clock = rest[1:]
    if joint not in (" ", "T") or len(clock) not in (5, 8) or clock[2] != ":":
        return None
    if not _digits(clock[:2]) or not _digits(clock[3:5]):
        return None
    hours, minutes = int(clock[:2]), int(clock[3:5])
    seconds = 0
    kind = KIND_MINUTE
    if len(clock) == 8:
        if clock[5] != ":" or not _digits(clock[6:8]):
            return None
        seconds = int(clock[6:8])
        kind = KIND_SECOND
    if hours > 23 or minutes > 59 or seconds > 59:
        return None
    return Moment(days * SECONDS_A_DAY + hours * 3600 + minutes * 60 + seconds, kind, joint)


def moment_text(seconds: int, kind: str, joint: str) -> str:
    """A moment written back in its column's form."""
    days = seconds // SECONDS_A_DAY
    left = seconds - days * SECONDS_A_DAY
    year, month, day = civil_from_days(days)
    out = f"{year:04d}-{month:02d}-{day:02d}"
    if kind == KIND_DATE:
        return out
    clock = f"{left // 3600:02d}:{(left % 3600) // 60:02d}"
    if kind == KIND_SECOND:
        clock = clock + f":{left % 60:02d}"
    return out + joint + clock


# -- the random stream -----------------------------------------------------------------------------


def _mixed(value: int) -> int:
    mixed = (value + 0x9E3779B97F4A7C15) & _MASK
    mixed = ((mixed ^ (mixed >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    mixed = ((mixed ^ (mixed >> 27)) * 0x94D049BB133111EB) & _MASK
    return mixed ^ (mixed >> 31)


def name_salt(name: object) -> int:
    """A fixed whole number of a column's name (FNV-1a over its characters' code points), the same on every machine."""
    if not isinstance(name, str):
        raise TypeError("synthtwin reads a column's name as text only.")
    total = 0xCBF29CE484222325
    for character in name:
        total = ((total ^ ord(character)) * 0x100000001B3) & _MASK
    return total


def stream_of(seed: int, salt: int) -> "list[int]":
    """A SplitMix64 stream's state (one word in a list) from a seed and a salt."""
    return [_mixed(((seed & _MASK) * 0x9E3779B97F4A7C15 + (salt & _MASK)) & _MASK)]


def next_word(state: "list[int]") -> int:
    state[0] = (state[0] + 0x9E3779B97F4A7C15) & _MASK
    return _mixed(state[0])


def next_uniform(state: "list[int]") -> float:
    """A share strictly between nought and one from the stream's next word."""
    return ((next_word(state) >> 11) + 0.5) / _TWO_53


def next_normal(state: "list[int]") -> float:
    """A normal score from the stream's next word (the shared module's quantile)."""
    return chain_walk.normal_score(next_uniform(state))


# -- small arithmetic ---------------------------------------------------------------------------------


def _mean(values: "list[float]") -> float:
    total = 0.0
    for value in values:
        total = total + value
    return total / len(values) if values else 0.0


def _spread(values: "list[float]") -> float:
    if len(values) < 2:
        return 0.0
    centre = _mean(values)
    total = 0.0
    for value in values:
        total = total + (value - centre) * (value - centre)
    return math.sqrt(total / (len(values) - 1))


def _skew(values: "list[float]") -> float:
    if len(values) < 3:
        return 0.0
    centre = _mean(values)
    second = 0.0
    third = 0.0
    for value in values:
        d = value - centre
        second = second + d * d
        third = third + d * d * d
    second = second / len(values)
    third = third / len(values)
    if second <= 0.0:
        return 0.0
    return third / (second * math.sqrt(second))


def _corr(first: "list[float]", second: "list[float]") -> float:
    if len(first) < 3:
        return 0.0
    a = _mean(first)
    b = _mean(second)
    sab = 0.0
    saa = 0.0
    sbb = 0.0
    for at in range(len(first)):
        x = first[at] - a
        y = second[at] - b
        sab = sab + x * y
        saa = saa + x * x
        sbb = sbb + y * y
    if saa <= 0.0 or sbb <= 0.0:
        return 0.0
    return sab / math.sqrt(saa * sbb)


def _bounded(value: float, least: float, most: float) -> float:
    return least if value < least else (most if value > most else value)


def _density(z: float) -> float:
    return chain_walk.exponential(-0.5 * z * z) / _ROOT_TWO_PI


def fast_cdf(z: float) -> float:
    """The normal distribution function by Abramowitz and Stegun 26.2.17 (error under 7.5e-8), for the producer's fits."""
    if z < -8.0:
        return 0.0
    if z > 8.0:
        return 1.0
    x = -z if z < 0.0 else z
    t = 1.0 / (1.0 + 0.2316419 * x)
    poly = ((((1.330274429 * t - 1.821255978) * t + 1.781477937) * t - 0.356563782) * t + 0.319381530) * t
    upper = _density(x) * poly
    return upper if z < 0.0 else 1.0 - upper


def _quantile_grid(values: "list[float]", points: int) -> "list[float]":
    """The quantile function on `points` points, each an observed value (the lower order statistic)."""
    ordered = sorted(values)
    last = len(ordered) - 1
    out: "list[float]" = []
    for k in range(points):
        out += [ordered[(k * last) // (points - 1)]]
    return out


def _from_grid(grid: "list[float]", u: float) -> float:
    """A value of a quantile function on an even grid at the share `u`, linear between its points."""
    last = len(grid) - 1
    place = u * last
    below = int(place)
    if below >= last:
        return grid[last]
    if below < 0:
        return grid[0]
    part = place - below
    return grid[below] + (grid[below + 1] - grid[below]) * part


def _share_on_grid(grid: "list[float]", value: float) -> float:
    """The share at which an even quantile grid reaches `value` (the middle of a run of equal points), in (0, 1)."""
    last = len(grid) - 1
    low = 0
    high = last + 1
    while low < high:
        middle = (low + high) // 2
        if grid[middle] < value:
            low = middle + 1
        else:
            high = middle
    first = low
    low = first
    high = last + 1
    while low < high:
        middle = (low + high) // 2
        if grid[middle] <= value:
            low = middle + 1
        else:
            high = middle
    after = low
    if first >= after:
        if first == 0:
            return 0.5 / (last + 1)
        if first > last:
            return 1.0 - 0.5 / (last + 1)
        below = grid[first - 1]
        above = grid[first]
        part = (value - below) / (above - below) if above > below else 0.5
        return _bounded((first - 1 + part) / last, 0.5 / (last + 1), 1.0 - 0.5 / (last + 1))
    middle_point = 0.5 * (first + after - 1)
    return _bounded(middle_point / last, 0.5 / (last + 1), 1.0 - 0.5 / (last + 1))


def mid_scores(values: "list[float]") -> "list[float]":
    """Each value's normal score at its mid-rank (ties share one)."""
    count = len(values)
    order = [at for _value, at in sorted((values[at], at) for at in range(count))]
    out = [0.0 for _value in values]
    start = 0
    while start < count:
        end = start
        while end + 1 < count and values[order[end + 1]] == values[order[start]]:
            end += 1
        score = chain_walk.normal_score((0.5 * (start + end) + 0.5) / count)
        for place in range(start, end + 1):
            out[order[place]] = score
        start = end + 1
    return out


# -- linear algebra, small and exact in its order --------------------------------------------------


def cholesky(matrix: "list[list[float]]", ridge: float = 1e-10) -> "list[list[float]] | None":
    """The lower Cholesky factor of a symmetric matrix (a ridge on the diagonal), None where it is not positive."""
    size = len(matrix)
    lower = [[0.0 for _column in range(size)] for _row in range(size)]
    for row in range(size):
        for column in range(row + 1):
            total = matrix[row][column]
            if row == column:
                total = total + ridge * (1.0 + abs(matrix[row][row]))
            for k in range(column):
                total = total - lower[row][k] * lower[column][k]
            if row == column:
                if not total > 0.0:
                    return None
                lower[row][column] = math.sqrt(total)
            else:
                lower[row][column] = total / lower[column][column]
    return lower


def _solved(lower: "list[list[float]]", right: "list[float]") -> "list[float]":
    size = len(lower)
    forward = [0.0 for _k in range(size)]
    for row in range(size):
        total = right[row]
        for k in range(row):
            total = total - lower[row][k] * forward[k]
        forward[row] = total / lower[row][row]
    back = [0.0 for _k in range(size)]
    for row in range(size - 1, -1, -1):
        total = forward[row]
        for k in range(row + 1, size):
            total = total - lower[k][row] * back[k]
        back[row] = total / lower[row][row]
    return back


def _inverse(lower: "list[list[float]]") -> "list[list[float]]":
    size = len(lower)
    columns: "list[list[float]]" = []
    for k in range(size):
        unit = [1.0 if row == k else 0.0 for row in range(size)]
        columns += [_solved(lower, unit)]
    return [[columns[column][row] for column in range(size)] for row in range(size)]


def _slopes_with_levels(joint: "list[list[float]]") -> "list[list[float]]":
    """The patients' draws of several numbers -- their levels, then their slopes -- as one possible table of correlations.

    The record keeps the levels' correlations and each number's own level with
    its slope, and says nothing of a slope and another number's level or slope;
    taken as nought, these can make the table one no draw has: two numbers that
    rise together with the visits (a study week, the months since enrolment),
    each with a slope tied to its level. `positive_correlation` then shrank
    EVERY correlation, so a pressure that goes with the age at .575 came out at
    .351 (0.1.0 the same; plan P4-D732). Where the table as kept is possible it
    stands, byte for byte; else each slope goes with the other numbers by its
    own level alone, which is possible whenever the levels' table is. Since plan
    P4-D914 only a record without the ties inside a patient is drawn so.
    """
    if cholesky(joint, 1e-9) is not None:
        return joint
    size = len(joint) // 2
    out = [[value for value in line] for line in joint]
    for a in range(size):
        for b in range(size):
            if a != b:
                out[a][size + b] = joint[a][b] * joint[b][size + b]
                out[size + b][a] = out[a][size + b]
                out[size + a][size + b] = joint[a][size + a] * joint[a][b] * joint[b][size + b]
    return out


def _lines_together(levels: "list[list[float]]", rests: "list[list[float]]", own: "list[float]") -> "list[list[float]]":
    """The table of the levels and slopes of patients (plan P4-D914): the levels go together by ``levels``, each slope with its own level by ``own``, and what the slopes hold beyond their levels by ``rests``."""
    size = len(own)
    out = [[1.0 if a == b else 0.0 for b in range(2 * size)] for a in range(2 * size)]
    for a in range(size):
        out[a][size + a] = own[a]
        out[size + a][a] = own[a]
        for b in range(size):
            if a != b:
                out[a][b] = levels[a][b]
                out[a][size + b] = levels[a][b] * own[b]
                out[size + b][a] = out[a][size + b]
                rest = math.sqrt(max(0.0, 1.0 - own[a] * own[a]) * max(0.0, 1.0 - own[b] * own[b]))
                out[size + a][size + b] = levels[a][b] * own[a] * own[b] + rests[a][b] * rest
    return out


def positive_correlation(matrix: "list[list[float]]") -> "list[list[float]]":
    """A correlation matrix shrunk toward the identity until it factors (each pass keeps nine tenths of every off-diagonal)."""
    size = len(matrix)
    work = [[matrix[row][column] for column in range(size)] for row in range(size)]
    for _pass in range(60):
        if cholesky(work, 1e-9) is not None:
            return work
        for row in range(size):
            for column in range(size):
                if row != column:
                    work[row][column] = work[row][column] * 0.9
    return [[1.0 if row == column else 0.0 for column in range(size)] for row in range(size)]


# -- the fits ---------------------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Fit:
    """A fixed part: the terms' names, their coefficients and robust z, and the residuals of the rows it read."""

    terms: "tuple[str, ...]"
    coefficients: "tuple[float, ...]"
    z: "tuple[float, ...]"


def _cross(design: "list[list[float]]", weights: "list[float] | None") -> "list[list[float]]":
    width = len(design[0]) if design else 0
    out = [[0.0 for _column in range(width)] for _row in range(width)]
    for at in range(len(design)):
        row = design[at]
        weight = weights[at] if weights is not None else 1.0
        for a in range(width):
            xa = row[a] * weight
            if xa == 0.0:
                continue
            target = out[a]
            for b in range(a, width):
                target[b] = target[b] + xa * row[b]
    for a in range(width):
        for b in range(a):
            out[a][b] = out[b][a]
    return out


def least_squares(design: "list[list[float]]", response: "list[float]", clusters: "list[int]") -> "_Fitted | None":
    """Least squares with standard errors robust to the clusters (each patient one); None where the design is singular."""
    width = len(design[0]) if design else 0
    if width == 0 or len(design) <= width:
        return None
    lower = cholesky(_cross(design, None))
    if lower is None:
        return None
    right = [0.0 for _k in range(width)]
    for at in range(len(design)):
        row = design[at]
        y = response[at]
        for a in range(width):
            right[a] = right[a] + row[a] * y
    beta = _solved(lower, right)
    scores: "dict[int, list[float]]" = {}
    for at in range(len(design)):
        row = design[at]
        fitted = 0.0
        for a in range(width):
            fitted = fitted + row[a] * beta[a]
        residual = response[at] - fitted
        group = clusters[at]
        if group not in scores:
            scores[group] = [0.0 for _k in range(width)]
        held = scores[group]
        for a in range(width):
            held[a] = held[a] + row[a] * residual
    return _fitted(beta, lower, scores)


@dataclasses.dataclass(frozen=True)
class _Fitted:
    """A fit's coefficients and their errors, robust to the patients; the inverse of its own table of squares, and the coefficients' covariances the errors are read from."""

    beta: "list[float]"
    errors: "list[float]"
    inverse: "list[list[float]]"
    spread: "list[list[float]]"


def _fitted(beta: "list[float]", lower: "list[list[float]]", scores: "dict[int, list[float]]") -> _Fitted:
    """A fit with its errors: ``lower``, the triangle of its table of squares; ``scores``, each patient's."""
    width = len(beta)
    inverse = _inverse(lower)
    meat = [[0.0 for _column in range(width)] for _row in range(width)]
    for group in sorted(scores):
        held = scores[group]
        for a in range(width):
            if held[a] == 0.0:
                continue
            for b in range(width):
                meat[a][b] = meat[a][b] + held[a] * held[b]
    spread = _product(_product(inverse, meat), inverse)
    return _Fitted(beta, [math.sqrt(max(0.0, spread[a][a])) for a in range(width)], inverse, spread)


def _kept_terms(names: "list[str]", fitted: _Fitted) -> "list[int]":
    """The terms of a fit that stay: the intercept, the time, and those that reach `GATE_Z` once the others are gone, the weakest set aside first and one at a time (plan P4-D926).

    Two terms that say nearly the same hide each other: the time and its square
    in one arm of a trial, a visit's body mass index and the patient's usual
    one, the weight beside it. Set aside all at once, a treatment's effect on
    the change over the visits that was plain in the patients (z 5) left no
    trace in the twin. With a term gone the others are what a fit without it
    gives, a yes/no's to the first order.
    """
    beta = list(fitted.beta)
    inverse, spread = ([list(line) for line in table] for table in (fitted.inverse, fitted.spread))
    kept = list(range(len(names)))
    while True:
        weakest, least = -1, GATE_Z
        for a in kept:
            strength = abs(beta[a]) / math.sqrt(spread[a][a]) if spread[a][a] > 0.0 else 0.0
            if strength < least and names[a] not in ("intercept", "t"):
                weakest, least = a, strength
        if weakest < 0:
            return kept
        kept = [a for a in kept if a != weakest]
        gone, across, own = inverse[weakest], spread[weakest], max(inverse[weakest][weakest], 1e-300)
        pull = [value / own for value in gone]
        for a in kept:
            beta[a] = beta[a] - pull[a] * beta[weakest]
            for b in kept:
                inverse[a][b] = inverse[a][b] - pull[a] * gone[b]
                spread[a][b] = spread[a][b] - pull[a] * across[b] - pull[b] * across[a] + pull[a] * pull[b] * across[weakest]


def probit(design: "list[list[float]]", outcome: "list[int]", clusters: "list[int]") -> "_Fitted | None":
    """A marginal probit by Newton's method (iteratively reweighted), standard errors robust to the clusters."""
    width = len(design[0]) if design else 0
    if width == 0 or len(design) <= width:
        return None
    share = _mean([float(y) for y in outcome])
    if share <= 0.0 or share >= 1.0:
        return None
    beta = [0.0 for _k in range(width)]
    beta[0] = chain_walk.normal_score(share)
    lower: "list[list[float]] | None" = None
    for _step in range(30):
        weights: "list[float]" = []
        working: "list[float]" = []
        for at in range(len(design)):
            row = design[at]
            eta = 0.0
            for a in range(width):
                eta = eta + row[a] * beta[a]
            eta = _bounded(eta, -7.0, 7.0)
            p = _bounded(fast_cdf(eta), 1e-10, 1.0 - 1e-10)
            phi = max(_density(eta), 1e-300)
            weights += [phi * phi / (p * (1.0 - p))]
            working += [eta + (outcome[at] - p) / phi]
        lower = cholesky(_cross(design, weights))
        if lower is None:
            return None
        right = [0.0 for _k in range(width)]
        for at in range(len(design)):
            row = design[at]
            wz = weights[at] * working[at]
            for a in range(width):
                right[a] = right[a] + row[a] * wz
        moved = _solved(lower, right)
        change = 0.0
        for a in range(width):
            change = max(change, abs(moved[a] - beta[a]))
        beta = moved
        if change < 1e-9:
            break
    if lower is None:
        return None
    scores: "dict[int, list[float]]" = {}
    for at in range(len(design)):
        row = design[at]
        eta = 0.0
        for a in range(width):
            eta = eta + row[a] * beta[a]
        eta = _bounded(eta, -7.0, 7.0)
        p = _bounded(fast_cdf(eta), 1e-10, 1.0 - 1e-10)
        factor = _density(eta) * (outcome[at] - p) / (p * (1.0 - p))
        group = clusters[at]
        if group not in scores:
            scores[group] = [0.0 for _k in range(width)]
        held = scores[group]
        for a in range(width):
            held[a] = held[a] + row[a] * factor
    return _fitted(beta, lower, scores)


def hermite_terms(h: float, k: float, terms: int = HERMITE_TERMS) -> "list[float]":
    """`phi(h) phi(k) He_{n-1}(h) He_{n-1}(k) / n!` for n = 1 .. terms: the Hermite series of the bivariate normal's excess over independence."""
    base = _density(h) * _density(k)
    out: "list[float]" = []
    he_h_prev = 0.0
    he_h = 1.0
    he_k_prev = 0.0
    he_k = 1.0
    factorial = 1.0
    for n in range(1, terms + 1):
        factorial = factorial * n
        out += [base * he_h * he_k / factorial]
        next_h = h * he_h - (n - 1) * he_h_prev
        next_k = k * he_k - (n - 1) * he_k_prev
        he_h_prev, he_h = he_h, next_h
        he_k_prev, he_k = he_k, next_k
    return out


def series_value(sums: "list[float]", rho: float) -> float:
    total = 0.0
    power = 1.0
    for term in sums:
        power = power * rho
        total = total + term * power
    return total


def latent_correlation(sums: "list[float]", observed: float) -> float:
    """The latent correlation at which the series' sum meets the observed cross-products (bisection on [0, CORR_MOST])."""
    if observed <= 0.0:
        return 0.0
    if series_value(sums, CORR_MOST) <= observed:
        return CORR_MOST
    low = 0.0
    high = CORR_MOST
    for _step in range(60):
        middle = 0.5 * (low + high)
        if series_value(sums, middle) < observed:
            low = middle
        else:
            high = middle
    return 0.5 * (low + high)


# -- AR(1) arithmetic in one pass --------------------------------------------------------------------


def ar_quadratic(first: "list[float]", second: "list[float]", rho: float) -> float:
    """sum over j, k of first_j second_k rho^|j - k| in one forward and one backward pass."""
    count = len(first)
    total = 0.0
    carried = 0.0
    for j in range(count):
        if j:
            carried = rho * (carried + second[j - 1])
        total = total + first[j] * (second[j] + carried)
    carried = 0.0
    for j in range(count - 2, -1, -1):
        carried = rho * (carried + second[j + 1])
        total = total + first[j] * carried
    return total


def _line(times: "list[float]", values: "list[float]") -> "tuple[float, float, list[float]] | None":
    """Each patient's own least-squares line through (time, value): its level at time 0, its slope and its residuals."""
    count = len(times)
    if count < 3:
        return None
    mt = _mean(times)
    mv = _mean(values)
    sxx = 0.0
    sxy = 0.0
    for at in range(count):
        dt = times[at] - mt
        sxx = sxx + dt * dt
        sxy = sxy + dt * (values[at] - mv)
    if sxx <= 1e-12:
        return None
    slope = sxy / sxx
    level = mv - slope * mt
    residuals = [values[at] - level - slope * times[at] for at in range(count)]
    return level, slope, residuals


def _through(times: "list[float]", values: "list[float]") -> "tuple[float, float] | None":
    """The least-squares line through two points or more: its level at time 0 and its slope; None where the times do not move."""
    count = len(times)
    if count < 2:
        return None
    mt = _mean(times)
    mv = _mean(values)
    sxx = 0.0
    sxy = 0.0
    for at in range(count):
        dt = times[at] - mt
        sxx = sxx + dt * dt
        sxy = sxy + dt * (values[at] - mv)
    if sxx <= 1e-12:
        return None
    slope = sxy / sxx
    return mv - slope * mt, slope


def _line_noise(times: "list[float]", rho: float) -> "tuple[float, float, float]":
    """The noise covariance of a line's (level at 0, slope) per unit noise variance under AR(1) noise of coefficient `rho`."""
    count = len(times)
    ones = [1.0 for _t in times]
    s0 = float(count)
    s1 = 0.0
    s2 = 0.0
    for t in times:
        s1 = s1 + t
        s2 = s2 + t * t
    det = s0 * s2 - s1 * s1
    if det <= 1e-12:
        return 0.0, 0.0, 0.0
    # (X'X)^-1 = [[s2, -s1], [-s1, s0]] / det; X' Omega X by the one-pass sums.
    o00 = ar_quadratic(ones, ones, rho)
    o01 = ar_quadratic(ones, times, rho)
    o11 = ar_quadratic(times, times, rho)
    i00, i01, i11 = s2 / det, -s1 / det, s0 / det
    a00 = i00 * o00 + i01 * o01
    a01 = i00 * o01 + i01 * o11
    a10 = i01 * o00 + i11 * o01
    a11 = i01 * o01 + i11 * o11
    v00 = a00 * i00 + a01 * i01
    v01 = a00 * i01 + a01 * i11
    v11 = a10 * i01 + a11 * i11
    return v00, v01, v11


def _line_trace(times: "list[float]", rho: float) -> float:
    """tr((X'X)^-1 X' Omega X) of a line through (1, time) under AR(1) noise of coefficient `rho`."""
    count = len(times)
    ones = [1.0 for _t in times]
    s1 = 0.0
    s2 = 0.0
    for t in times:
        s1 = s1 + t
        s2 = s2 + t * t
    det = count * s2 - s1 * s1
    if det <= 1e-12:
        return 1.0
    o00 = ar_quadratic(ones, ones, rho)
    o01 = ar_quadratic(ones, times, rho)
    o11 = ar_quadratic(times, times, rho)
    return (s2 * o00 - 2.0 * s1 * o01 + count * o11) / det


@dataclasses.dataclass(frozen=True)
class Seen:
    """One patient's line through its residuals: its level at time 0 and slope (or its level alone) and their noise covariance."""

    patient: int
    level: float
    slope: "float | None"
    v00: float
    v01: float
    v11: float


def random_part(seen: "list[Seen]", steps: int = 400) -> "tuple[float, float, float, dict[int, float], dict[int, float]]":
    """The random level's and slope's variances and covariance by EM with each patient's noise known (maximum likelihood), and each patient's predictions.

    Each patient's (level, slope) is its own line's, read with noise of the
    covariance its rows' times and the AR(1) noise give; a patient of one
    row reads its level alone. The E step takes each patient's posterior
    mean and covariance under the current spread; the M step the mean and
    spread of those. The predictions returned are the last E step's
    posterior means, the shape `_shape` keeps.
    """
    levels = [one.level for one in seen]
    s00 = max(1e-6, 0.5 * _spread(levels) * _spread(levels))
    slopes = [one.slope for one in seen if one.slope is not None]
    s11 = max(1e-8, 0.5 * _spread(slopes) * _spread(slopes)) if len(slopes) >= 2 else 1e-8
    s01 = 0.0
    mu0 = _mean(levels)
    mu1 = _mean(slopes) if slopes else 0.0
    predicted_level: "dict[int, float]" = {}
    predicted_slope: "dict[int, float]" = {}
    for _step in range(steps):
        t00 = 0.0
        t01 = 0.0
        t11 = 0.0
        m0 = 0.0
        m1 = 0.0
        means: "list[tuple[int, float, float, float, float, float]]" = []
        for one in seen:
            if one.slope is None:
                total = s00 + one.v00
                k0 = s00 / total
                k1 = s01 / total
                d0 = one.level - mu0
                p0 = mu0 + k0 * d0
                p1 = mu1 + k1 * d0
                c00 = s00 - s00 * s00 / total
                c01 = s01 - s00 * s01 / total
                c11 = s11 - s01 * s01 / total
            else:
                a00 = s00 + one.v00
                a01 = s01 + one.v01
                a11 = s11 + one.v11
                det = a00 * a11 - a01 * a01
                if det <= 1e-300:
                    continue
                i00, i01, i11 = a11 / det, -a01 / det, a00 / det
                # K = S P^-1
                k00 = s00 * i00 + s01 * i01
                k01 = s00 * i01 + s01 * i11
                k10 = s01 * i00 + s11 * i01
                k11 = s01 * i01 + s11 * i11
                d0 = one.level - mu0
                d1 = one.slope - mu1
                p0 = mu0 + k00 * d0 + k01 * d1
                p1 = mu1 + k10 * d0 + k11 * d1
                # C = S - K S
                c00 = s00 - (k00 * s00 + k01 * s01)
                c01 = s01 - (k00 * s01 + k01 * s11)
                c11 = s11 - (k10 * s01 + k11 * s11)
            means += [(one.patient, p0, p1, c00, c01, c11)]
            m0 = m0 + p0
            m1 = m1 + p1
        if not means:
            break
        count = float(len(means))
        mu0_new = m0 / count
        mu1_new = m1 / count
        for _patient, p0, p1, c00, c01, c11 in means:
            d0 = p0 - mu0_new
            d1 = p1 - mu1_new
            t00 = t00 + d0 * d0 + c00
            t01 = t01 + d0 * d1 + c01
            t11 = t11 + d1 * d1 + c11
        new00 = max(1e-10, t00 / count)
        new11 = max(1e-12, t11 / count)
        new01 = _bounded(t01 / count, -CORR_MOST * math.sqrt(new00 * new11), CORR_MOST * math.sqrt(new00 * new11))
        moved = abs(new00 - s00) + abs(new11 - s11) + abs(new01 - s01) + abs(mu0_new - mu0) + abs(mu1_new - mu1)
        s00, s01, s11, mu0, mu1 = new00, new01, new11, mu0_new, mu1_new
        for patient, p0, p1, _c00, _c01, _c11 in means:
            predicted_level[patient] = p0 - mu0
            predicted_slope[patient] = p1 - mu1
        if moved < 1e-12 * (1.0 + s00):
            break
    return s00, s01, s11, predicted_level, predicted_slope


def _ar_inverse_rows(rows: "list[list[float]]", rho: float) -> "list[list[float]]":
    """Each row of `Omega^-1 X` for a patient's rows `X` in order, Omega the stationary AR(1) correlation (tridiagonal inverse, one pass)."""
    count = len(rows)
    if count == 0:
        return []
    width = len(rows[0])
    if count == 1:
        return [list(rows[0])]
    scale = 1.0 / (1.0 - rho * rho)
    out: "list[list[float]]" = []
    for j in range(count):
        diagonal = 1.0 if j == 0 or j == count - 1 else 1.0 + rho * rho
        line = [diagonal * rows[j][a] for a in range(width)]
        if j > 0:
            for a in range(width):
                line[a] = line[a] - rho * rows[j - 1][a]
        if j < count - 1:
            for a in range(width):
                line[a] = line[a] - rho * rows[j + 1][a]
        out += [[value * scale for value in line]]
    return out


def _small_inverse(matrix: "list[list[float]]") -> "list[list[float]] | None":
    lower = cholesky(matrix, 0.0)
    return _inverse(lower) if lower is not None else None


def gls_fit(design: "list[list[float]]", response: "list[float]", groups: "list[list[int]]", unit_times: "list[float]",
            names: "list[str]", level_var: float, cov01: float, slope_var: float, noise_var: float, lag: float) -> "Fit | None":
    """The fixed part by generalised least squares under the random level and slope and the AR(1) noise, errors robust to the patients, the terms under `GATE_Z` set aside (`_kept_terms`) and the rest fitted again.

    Each patient's covariance is `noise_var Omega + Z S Z'` (Z its rows' (1,
    time), S the random part); its inverse is taken by the push-through
    identity, so S needs no inverse (a slope spread of nought stands).
    """
    keep = list(range(len(names)))
    found: "_Fitted | None" = None
    for _pass in range(2):
        found = _gls_once([[row[a] for a in keep] for row in design], response, groups, unit_times, level_var, cov01,
                          slope_var, noise_var, lag)
        if found is None:
            return None
        kept_now = [keep[place] for place in _kept_terms([names[a] for a in keep], found)]
        if kept_now == keep:
            break
        keep = kept_now
        found = None
    if found is None:
        found = _gls_once([[row[a] for a in keep] for row in design], response, groups, unit_times, level_var, cov01,
                          slope_var, noise_var, lag)
        if found is None:
            return None
    beta, errors = found.beta, found.errors
    coefficients = [0.0 for _name in names]
    zs = [0.0 for _name in names]
    for place in range(len(keep)):
        coefficients[keep[place]] = beta[place]
        zs[keep[place]] = beta[place] / errors[place] if errors[place] > 0.0 else 0.0
    return Fit(tuple(names), tuple(coefficients), tuple(zs))


def _gls_once(design: "list[list[float]]", response: "list[float]", groups: "list[list[int]]", unit_times: "list[float]",
              level_var: float, cov01: float, slope_var: float, noise_var: float, lag: float) -> "_Fitted | None":
    width = len(design[0]) if design else 0
    if width == 0:
        return None
    s2 = max(noise_var, 1e-12)
    sigma = [[level_var, cov01], [cov01, slope_var]]
    cross = [[0.0 for _b in range(width)] for _a in range(width)]
    right = [0.0 for _a in range(width)]
    held: "list[tuple[list[int], list[list[float]], list[list[float]], list[list[float]], list[list[float]]]]" = []
    for rows in groups:
        if not rows:
            continue
        x = [design[at] for at in rows]
        z = [[1.0, unit_times[at]] for at in rows]
        w = _ar_inverse_rows(x, lag)
        u = _ar_inverse_rows(z, lag)
        # A = Z' O^-1 Z, B = Z' O^-1 X; H = S (I + A S / s2)^-1.
        a = [[0.0, 0.0], [0.0, 0.0]]
        b = [[0.0 for _k in range(width)] for _r in range(2)]
        for j in range(len(rows)):
            for r in range(2):
                for c in range(2):
                    a[r][c] = a[r][c] + z[j][r] * u[j][c]
                for k in range(width):
                    b[r][k] = b[r][k] + z[j][r] * w[j][k]
        g = [[(1.0 if r == c else 0.0) + (a[r][0] * sigma[0][c] + a[r][1] * sigma[1][c]) / s2 for c in range(2)] for r in range(2)]
        det = g[0][0] * g[1][1] - g[0][1] * g[1][0]
        if abs(det) <= 1e-300:
            return None
        gi = [[g[1][1] / det, -g[0][1] / det], [-g[1][0] / det, g[0][0] / det]]
        h = [[sigma[r][0] * gi[0][c] + sigma[r][1] * gi[1][c] for c in range(2)] for r in range(2)]
        for j in range(len(rows)):
            xj = x[j]
            wj = w[j]
            yj = response[rows[j]]
            for k in range(width):
                if wj[k] == 0.0:
                    continue
                target = cross[k]
                for m in range(width):
                    target[m] = target[m] + wj[k] * xj[m] / s2
                right[k] = right[k] + wj[k] * yj / s2
        # minus B' H B / s2^2 and B' H c / s2^2 (c = Z' O^-1 y).
        zy = [0.0, 0.0]
        for j in range(len(rows)):
            for r in range(2):
                zy[r] = zy[r] + u[j][r] * response[rows[j]]
        hb = [[h[r][0] * b[0][k] + h[r][1] * b[1][k] for k in range(width)] for r in range(2)]
        hc = [h[r][0] * zy[0] + h[r][1] * zy[1] for r in range(2)]
        for k in range(width):
            for m in range(width):
                cross[k][m] = cross[k][m] - (b[0][k] * hb[0][m] + b[1][k] * hb[1][m]) / (s2 * s2)
            right[k] = right[k] - (b[0][k] * hc[0] + b[1][k] * hc[1]) / (s2 * s2)
        held += [(rows, x, z, w, [[h[0][0], h[0][1]], [h[1][0], h[1][1]]])]
    for k in range(width):
        for m in range(k):
            middle = 0.5 * (cross[k][m] + cross[m][k])
            cross[k][m] = middle
            cross[m][k] = middle
    lower = cholesky(cross)
    if lower is None:
        return None
    beta = _solved(lower, right)
    # Robust errors: each patient's score X' V^-1 r.
    scores: "dict[int, list[float]]" = {}
    for place in range(len(held)):
        rows, x, z, w, h = held[place]
        residual = [response[rows[j]] - fitted_value(tuple(beta), x[j]) for j in range(len(rows))]
        omega_r = _ar_inverse_rows([[value] for value in residual], lag)
        xr = [0.0 for _k in range(width)]
        zr = [0.0, 0.0]
        bz = [[0.0 for _k in range(width)] for _r in range(2)]
        for j in range(len(rows)):
            for k in range(width):
                xr[k] = xr[k] + x[j][k] * omega_r[j][0]
                for r in range(2):
                    bz[r][k] = bz[r][k] + z[j][r] * w[j][k]
            for r in range(2):
                zr[r] = zr[r] + z[j][r] * omega_r[j][0]
        hz = [h[r][0] * zr[0] + h[r][1] * zr[1] for r in range(2)]
        scores[place] = [xr[k] / s2 - (bz[0][k] * hz[0] + bz[1][k] * hz[1]) / (s2 * s2) for k in range(width)]
    return _fitted(beta, lower, scores)


def _reliable(rated: "list[tuple[float, float]]", whole: bool = False) -> "list[float]":
    """The predictions of the patients read with a reliability of `RELIABLE` or more where `PATIENTS_AT_LEAST` such stand, else of the more reliable half.

    With ``whole``, every patient read as well as the least of that half is
    in it (plan P4-D914). Where all patients hold as many visits they are read
    equally well, and the half was then the half with the HIGHER levels: no
    patient of the twin stood far below the others.
    """
    sure = [value for reliability, value in rated if reliability >= RELIABLE]
    if len(sure) >= PATIENTS_AT_LEAST:
        return sure
    ranked = sorted(rated)
    if whole and ranked:
        return [value for reliability, value in rated if reliability >= ranked[len(ranked) // 2][0]]
    return [value for _reliability, value in ranked[len(ranked) // 2:]]


def _residual_lag(series: "list[list[float]]") -> float:
    num = 0.0
    den = 0.0
    for values in series:
        for at in range(len(values)):
            den = den + values[at] * values[at]
            if at:
                num = num + values[at] * values[at - 1]
    return num / den if den > 0.0 else 0.0


def calibrated_lag(observed: float, times_sample: "list[list[float]]", detrended: bool) -> float:
    """The AR(1) coefficient whose short detrended series read the observed pooled lag-one correlation (simulated on the patients' own times)."""
    if not times_sample:
        return _bounded(observed, LAG_LEAST, LAG_MOST)
    grid: "list[float]" = []
    seen: "list[float]" = []
    stream = stream_of(12345, 678)
    steps = 30
    for step in range(steps + 1):
        rho = LAG_LEAST + (LAG_MOST - LAG_LEAST) * step / steps
        series: "list[list[float]]" = []
        scale = math.sqrt(max(1e-12, 1.0 - rho * rho))
        for times in times_sample:
            draws: "list[float]" = []
            last = 0.0
            for at in range(len(times)):
                shock = next_normal(stream)
                last = shock if at == 0 else rho * last + scale * shock
                draws += [last]
            if detrended:
                found = _line(times, draws)
                if found is None:
                    continue
                series += [found[2]]
            else:
                centre = _mean(draws)
                series += [[value - centre for value in draws]]
        grid += [rho]
        seen += [_residual_lag(series)]
    # The seen values rise with rho; read the observed one off the curve.
    if observed <= seen[0]:
        return grid[0]
    for at in range(1, len(seen)):
        if observed <= seen[at]:
            below = seen[at - 1]
            above = seen[at]
            part = (observed - below) / (above - below) if above > below else 0.5
            return grid[at - 1] + (grid[at] - grid[at - 1]) * part
    return grid[-1]


# -- reading the table ------------------------------------------------------------------------------


@dataclasses.dataclass
class _Table:
    names: "list[str]"
    rows: int
    person: str
    patient: "list[int]"
    patients: int
    members: "list[list[int]]"


def _patients_of(cells: "list[str]") -> "tuple[list[int], list[list[int]]]":
    """Each row's patient (-1 where the person cell is empty or a word for no number, `parsing.is_missing_text`) and each patient's rows in table order."""
    code: "dict[str, int]" = {}
    patient: "list[int]" = []
    members: "list[list[int]]" = []
    for row in range(len(cells)):
        key = _bare(cells[row])
        if not key or (key not in code and parsing.is_missing_text(key)):
            patient += [-1]
            continue
        if key not in code:
            code[key] = len(members)
            members += [[]]
        at = code[key]
        patient += [at]
        members[at] += [row]
    return patient, members


def _constant_within(cells: "list[str]", members: "list[list[int]]") -> bool:
    """A column every patient of two present cells or more holds one value in (99 per cent of them), with two values or more over the patients."""
    checked = 0
    constant = 0
    seen: "dict[str, int]" = {}
    for rows in members:
        values = [_bare(cells[row]) for row in rows if not _absent(cells[row])]
        if values:
            seen[values[0]] = 1
        if len(values) < 2:
            continue
        checked += 1
        first = values[0]
        if all(value == first for value in values):
            constant += 1
    return checked > 0 and constant >= 0.99 * checked and len(seen) >= 2


def _ordered_rows(members: "list[list[int]]", anchor: "list[int | None] | None", position: "list[float | None] | None") -> "list[list[int]]":
    """Each patient's rows in time order: the anchor's moment, then the position, then the table's order."""
    out: "list[list[int]]" = []
    for rows in members:
        keyed: "list[tuple[int, float, int]]" = []
        for row in rows:
            moment = anchor[row] if anchor is not None else None
            place = position[row] if position is not None else None
            keyed += [(moment if moment is not None else 0, place if place is not None else 0.0, row)]
        out += [[row for _moment, _place, row in sorted(keyed)]]
    return out


def _is_position(values: "list[float | None]", ordered: "list[list[int]]") -> bool:
    """A whole-number column that rises within 95 per cent of the patients of two rows or more, in their time order."""
    checked = 0
    rising = 0
    for rows in ordered:
        if len(rows) < 2:
            continue
        got = [values[row] for row in rows]
        known: "list[float]" = []
        for value in got:
            if value is not None:
                known += [value]
        if len(known) != len(got):
            return False
        checked += 1
        if all(_whole(value) for value in known) and all(known[at] < known[at + 1] for at in range(len(known) - 1)):
            rising += 1
    return checked > 0 and rising >= 0.95 * checked


def _counting_from_one(values: "list[float | None]", ordered: "list[list[int]]") -> bool:
    """Whether the position column reads 1, 2, ... within 99 per cent of the patients."""
    good = 0
    for rows in ordered:
        if all(values[rows[at]] == float(at + 1) for at in range(len(rows))):
            good += 1
    return good >= 0.99 * len(ordered)


def _census(lengths: "list[int]") -> "dict[str, object]":
    counts: "dict[int, int]" = {}
    for length in lengths:
        counts[length] = (counts[length] if length in counts else 0) + 1
    if len(counts) <= CENSUS_CAP:
        return {"counts": [[length, counts[length]] for length in sorted(counts)]}
    return {"quantiles": _quantile_grid([float(length) for length in lengths], GAP_GRID), "patients": len(lengths)}


def census_lengths(census: "dict[str, object]", patients: int) -> "list[int]":
    """`patients` numbers of rows, sorted, read off a census at even shares."""
    listed: "list[int]" = []
    if "counts" in census:
        pairs = census["counts"]
        if isinstance(pairs, list):
            for pair in pairs:
                if isinstance(pair, list) and len(pair) == 2 and isinstance(pair[0], int) and isinstance(pair[1], int):
                    listed += [pair[0] for _k in range(pair[1])]
    elif "quantiles" in census:
        grid = census["quantiles"]
        if isinstance(grid, list):
            values = [float(value) for value in grid if isinstance(value, (int, float))]
            if values:
                listed = [floor_of(_from_grid(values, (k + 0.5) / patients) + 0.5) for k in range(patients)]
    if not listed or patients <= 0:
        return []
    listed = sorted(listed)
    if len(listed) == patients:
        return listed
    return [listed[min(len(listed) - 1, ((2 * k + 1) * len(listed)) // (2 * patients))] for k in range(patients)]


# -- the columns of the patient a fixed part reads --------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class PatientColumn:
    """A patient-fixed column as a fixed part reads it: a label's levels (each but the reference an indicator) or a number's centre and spread."""

    column: str
    kind: str
    levels: "tuple[str, ...]"
    centre: float
    spread: float


def _patient_columns_read(columns: "dict[str, list[str]]", fixed: "list[str]", members: "list[list[int]]") -> "list[PatientColumn]":
    out: "list[PatientColumn]" = []
    for name in fixed:
        cells = columns[name]
        firsts: "list[str]" = []
        for rows in members:
            found = ""
            for row in rows:
                if not _absent(cells[row]):
                    found = _bare(cells[row])
                    break
            firsts += [found]
        present = [cell for cell in firsts if cell]
        numbers = [_number(cell) for cell in present]
        known = [value for value in numbers if value is not None]
        counts: "dict[str, int]" = {}
        for cell in present:
            counts[cell] = (counts[cell] if cell in counts else 0) + 1
        if len(known) >= 0.95 * len(present) and len(counts) > LEVELS_AT_MOST:
            out += [PatientColumn(name, "number", (), _mean(known), max(_spread(known), 1e-9))]
            continue
        if 2 <= len(counts) <= LEVELS_AT_MOST:
            ranked = [level for _many, level in sorted((-counts[level], level) for level in counts)]
            out += [PatientColumn(name, "label", tuple(ranked), 0.0, 1.0)]
    return out


def patient_values(patient_column: PatientColumn, cell: str) -> "list[float]":
    """A patient's fixed column as the design's numbers: a label's indicators (none for its reference), or a number standardized (0 where absent)."""
    text = _bare(cell)
    if patient_column.kind == "number":
        value = _number(text)
        return [0.0 if value is None else (value - patient_column.centre) / patient_column.spread]
    return [1.0 if text == level else 0.0 for level in patient_column.levels[1:]]


def _term_names(patient_columns: "list[PatientColumn]", by_time: bool) -> "list[str]":
    names = ["intercept", "t", "t2", "rows"]
    for patient_column in patient_columns:
        if patient_column.kind == "number":
            names += [f"{patient_column.column}"]
        else:
            names += [f"{patient_column.column}={level}" for level in patient_column.levels[1:]]
    if by_time:
        for patient_column in patient_columns:
            if patient_column.kind == "label" and len(patient_column.levels) <= BY_LEVELS:
                names += [f"t*{patient_column.column}={level}" for level in patient_column.levels[1:]]
                names += [f"t2*{patient_column.column}={level}" for level in patient_column.levels[1:]]
    return names


def design_row(patient_columns: "list[PatientColumn]", patient_cells: "list[str]", t: float, rows_score: float, by_time: bool) -> "list[float]":
    """One row of a fixed part's design: intercept, time, its square, the patient's rows, its fixed columns, the time by small labels."""
    out = [1.0, t, t * t, rows_score]
    labels: "list[tuple[PatientColumn, list[float]]]" = []
    for at in range(len(patient_columns)):
        values = patient_values(patient_columns[at], patient_cells[at])
        out += values
        labels += [(patient_columns[at], values)]
    if by_time:
        for patient_column, values in labels:
            if patient_column.kind == "label" and len(patient_column.levels) <= BY_LEVELS:
                out += [t * value for value in values]
                out += [t * t * value for value in values]
    return out


def gated_fit(design: "list[list[float]]", response: "list[float]", clusters: "list[int]", names: "list[str]", binary: bool) -> "Fit | None":
    """The fixed part: fitted, the terms under `GATE_Z` set aside (`_kept_terms`), fitted again on the rest."""
    first = probit(design, [int(y) for y in response], clusters) if binary else least_squares(design, response, clusters)
    if first is None:
        return None
    keep = _kept_terms(names, first)
    narrowed = [[row[a] for a in keep] for row in design]
    second = probit(narrowed, [int(y) for y in response], clusters) if binary else least_squares(narrowed, response, clusters)
    if second is None:
        return None
    beta2, errors2 = second.beta, second.errors
    coefficients = [0.0 for _name in names]
    zs = [0.0 for _name in names]
    for place in range(len(keep)):
        coefficients[keep[place]] = beta2[place]
        zs[keep[place]] = beta2[place] / errors2[place] if errors2[place] > 0.0 else 0.0
    return Fit(tuple(names), tuple(coefficients), tuple(zs))


def fitted_value(coefficients: "tuple[float, ...]", row: "list[float]") -> float:
    total = 0.0
    for a in range(len(row)):
        total = total + coefficients[a] * row[a]
    return total


def _floats(value: object) -> "tuple[float, ...]":
    if not isinstance(value, list):
        raise TypeError("an inside record's numbers are written as a list")
    out: "list[float]" = []
    for one in value:
        if isinstance(one, bool) or not isinstance(one, (int, float)):
            raise TypeError("an inside record's numbers are numbers")
        out += [float(one)]
    return tuple(out)


# -- the producer ----------------------------------------------------------------------------------


def _time_axes(ordered: "list[list[int]]", anchor: "list[int | None] | None") -> "tuple[list[float], list[float] | None]":
    total_rows = max([row for rows in ordered for row in rows] + [-1]) + 1
    positions = [0.0 for _row in range(total_rows)]
    years: "list[float] | None" = [0.0 for _row in range(total_rows)] if anchor is not None else None
    for rows in ordered:
        start: "int | None" = None
        for place in range(len(rows)):
            row = rows[place]
            positions[row] = float(place)
            if years is not None and anchor is not None:
                moment = anchor[row]
                if moment is not None and start is None:
                    start = moment
                years[row] = (moment - start) / SECONDS_A_YEAR if moment is not None and start is not None else 0.0
    return positions, years


def _axis_choice(values: "list[float | None]", ordered: "list[list[int]]", positions: "list[float]", years: "list[float] | None") -> str:
    """Positions or years: the axis on which each patient's own line leaves the smaller pooled share of its spread."""
    if years is None:
        return AXIS_POSITION
    left = {AXIS_POSITION: 0.0, AXIS_YEARS: 0.0}
    for rows in ordered:
        kept = [row for row in rows if values[row] is not None]
        if len(kept) < 3:
            continue
        readings = [typing.cast(float, values[row]) for row in kept]
        for axis, times in ((AXIS_POSITION, positions), (AXIS_YEARS, years)):
            found = _line([times[row] for row in kept], readings)
            if found is None:
                continue
            for residual in found[2]:
                left[axis] = left[axis] + residual * residual
    return AXIS_YEARS if left[AXIS_YEARS] < left[AXIS_POSITION] else AXIS_POSITION


def _scaled(values: "list[float | None]", linear: bool = False) -> "tuple[list[float | None], str, float, float, list[float]]":
    """A column's readings on its scale, the scale's name, the centre and spread, and its quantile grid (the linear
    scale where its skew is under `SKEW_CUT` or ``linear`` asks for it)."""
    known = [value for value in values if value is not None]
    centre = _mean(known)
    spread = max(_spread(known), 1e-12)
    grid = _quantile_grid(known, SHAPE_GRID)
    out: "list[float | None]" = [None for _value in values]
    if linear or abs(_skew(known)) < SKEW_CUT:
        for row in range(len(values)):
            value = values[row]
            if value is not None:
                out[row] = (value - centre) / spread
        return out, SCALE_LINEAR, centre, spread, grid
    places = [row for row in range(len(values)) if values[row] is not None]
    scores = mid_scores([typing.cast(float, values[row]) for row in places])
    for at in range(len(places)):
        out[places[at]] = scores[at]
    return out, SCALE_NORMAL, centre, spread, grid


def score_of(entry: "dict[str, object]", cell: str) -> "float | None":
    """A cell of a repeated number column on its entry's scale (the twin's own cells read as the real ones were)."""
    value = _number(cell)
    if value is None:
        return None
    scale = entry["scale"]
    centre = typing.cast(float, entry["centre"])
    spread = typing.cast(float, entry["spread"])
    if scale == SCALE_LINEAR:
        return (value - centre) / spread
    grid = list(_floats(entry["grid"]))
    return chain_walk.normal_score(_share_on_grid(grid, value))


def _shape(values: "list[float]") -> "list[float]":
    """The standardized quantile function of a random effect's predictions on `SHAPE_GRID` points."""
    if len(values) < 3:
        return [chain_walk.normal_score((k + 0.5) / SHAPE_GRID) for k in range(SHAPE_GRID)]
    centre = _mean(values)
    spread = _spread(values)
    if spread <= 0.0:
        return [chain_walk.normal_score((k + 0.5) / SHAPE_GRID) for k in range(SHAPE_GRID)]
    standard = [(value - centre) / spread for value in values]
    ordered = sorted(standard)
    out: "list[float]" = []
    for k in range(SHAPE_GRID):
        place = (k + 0.5) / SHAPE_GRID * len(ordered) - 0.5
        below = floor_of(place)
        part = place - below
        low = ordered[max(0, min(len(ordered) - 1, below))]
        high = ordered[max(0, min(len(ordered) - 1, below + 1))]
        out += [low + (high - low) * part]
    return out


def _residuals(design: "list[list[float]]", response: "list[float]", rows_read: "list[int]",
               coefficients: "tuple[float, ...]") -> "dict[int, float]":
    out: "dict[int, float]" = {}
    for at in range(len(rows_read)):
        out[rows_read[at]] = response[at] - fitted_value(coefficients, design[at])
    return out


@dataclasses.dataclass(frozen=True)
class RandomRead:
    """The random part read from a fixed part's residuals: the noise and its lag-one term, the level's and slope's spread and covariance, each patient's predictions."""

    residual: "dict[int, float]"
    seen: "list[Seen]"
    lag: float
    noise_var: float
    level_var: float
    cov01: float
    slope_var: float
    predicted: "dict[int, float]"
    predicted_slopes: "dict[int, float]"


def _random_read(ordered: "list[list[int]]", residual: "dict[int, float]", times: "list[float]", spread_t: float) -> "RandomRead | None":
    """Each patient's own line through its residuals; the noise and its AR(1) term from the lines of three rows or more; the random level and slope by EM with each patient's noise known."""
    lines: "list[tuple[int, float, float, list[float], list[float]]]" = []
    for patient in range(len(ordered)):
        kept = [row for row in ordered[patient] if row in residual]
        if len(kept) < 3:
            continue
        own_times = [times[row] / spread_t for row in kept]
        found = _line(own_times, [residual[row] for row in kept])
        if found is not None:
            lines += [(patient, found[0], found[1], found[2], own_times)]
    if len(lines) < PATIENTS_AT_LEAST:
        return None
    dof = 0.0
    sse = 0.0
    for _patient, _level, _slope, residuals, _times in lines:
        dof = dof + len(residuals) - 2
        for value in residuals:
            sse = sse + value * value
    observed_lag = _residual_lag([residuals for _p, _l, _s, residuals, _t in lines])
    sample = [own_times for _p, _l, _s, _r, own_times in lines[: min(len(lines), 400)]]
    lag = calibrated_lag(observed_lag, sample, True)
    # The noise variance with each line's effective degrees of freedom under AR(1): E sse = s2 sum (n - tr((X'X)^-1 X' Omega X)).
    effective = 0.0
    for _patient, _level, _slope, residuals, own_times in lines:
        effective = effective + max(0.5, len(residuals) - _line_trace(own_times, lag))
    noise_var = sse / max(1.0, effective) if effective > 0.0 else sse / max(1.0, dof)
    seen: "list[Seen]" = []
    for patient in range(len(ordered)):
        kept = [row for row in ordered[patient] if row in residual]
        if not kept:
            continue
        own_times = [times[row] / spread_t for row in kept]
        left = [residual[row] for row in kept]
        if len(kept) >= 2:
            through = _through(own_times, left)
            if through is not None:
                v00, v01, v11 = _line_noise(own_times, lag)
                seen += [Seen(patient, through[0], through[1], v00 * noise_var, v01 * noise_var, v11 * noise_var)]
                continue
        ones = [1.0 for _v in left]
        seen += [Seen(patient, _mean(left), None, noise_var * ar_quadratic(ones, ones, lag) / (len(left) * len(left)), 0.0, 0.0)]
    level_var, cov01, slope_var, predicted, predicted_slopes = random_part(seen)
    return RandomRead(residual, seen, lag, noise_var, level_var, cov01, slope_var, predicted, predicted_slopes)


def _number_entry(
    name: str,
    values: "list[float | None]",
    ordered: "list[list[int]]",
    positions: "list[float]",
    years: "list[float] | None",
    patient_columns: "list[PatientColumn]",
    patient_cells: "list[list[str]]",
    rows_scores: "list[float]",
    whole: bool = False,
) -> "tuple[dict[str, object], dict[int, float], dict[int, float]] | None":
    """One repeated number column's entry, with each row's residual and each patient's predicted level (for the cross-column parts)."""
    scaled, scale, centre, spread, grid = _scaled(values)
    axis = _axis_choice(values, ordered, positions, years)
    times = years if axis == AXIS_YEARS and years is not None else positions
    spread_t = _spread([times[row] for rows in ordered for row in rows]) or 1.0
    names = _term_names(patient_columns, True)
    design: "list[list[float]]" = []
    response: "list[float]" = []
    clusters: "list[int]" = []
    rows_read: "list[int]" = []
    for patient in range(len(ordered)):
        for row in ordered[patient]:
            value = scaled[row]
            if value is None:
                continue
            design += [design_row(patient_columns, patient_cells[patient], times[row] / spread_t, rows_scores[patient], True)]
            response += [value]
            clusters += [patient]
            rows_read += [row]
    if len(response) < 3 * len(names):
        return None
    if scale == SCALE_NORMAL:
        # THE SCALE READ ON WHAT IS LEFT OF THE FIXED PART (lane STATS-C). A column skewed only by its trends -- the
        # visits table's pressure, skewed to -0.36 by one arm's long patients falling over their visits, its
        # residuals 0.02 -- was read on its normal scores, which press the long patients' late values together: the
        # twin's random slopes came back 8 per cent short in spread, its levels 2 per cent wide, its first two visits'
        # correlation 0.867 against 0.856 and its intraclass correlation 0.741 against 0.723. The linear scale is
        # kept where the residuals of a first fit of the fixed part on it are skewed under `SKEW_CUT`.
        linear = _scaled(values, True)[0]
        trial = [typing.cast(float, linear[row]) for row in rows_read]
        first = least_squares(design, trial, clusters)
        if first is not None:
            left = [trial[at] - fitted_value(tuple(first.beta), design[at]) for at in range(len(design))]
            if abs(_skew(left)) < SKEW_CUT:
                scale, response = SCALE_LINEAR, trial
    fit = gated_fit(design, response, clusters, names, False)
    if fit is None:
        return None
    unit_times = [times[row] / spread_t for row in rows_read]
    groups: "list[list[int]]" = []
    at = 0
    while at < len(rows_read):
        end = at
        while end < len(rows_read) and clusters[end] == clusters[at]:
            end += 1
        groups += [list(range(at, end))]
        at = end
    # The fixed part by least squares first, then by generalised least squares under the random part read from its
    # residuals (twice): rows of a long patient no longer outweigh the patients, so a trend by group is the
    # patients' own (on an invented visits table the arm's change a visit read -0.61 by rows against -0.81 by a
    # mixed model).
    read = _random_read(ordered, _residuals(design, response, rows_read, fit.coefficients), times, spread_t)
    if read is None:
        return None
    for _round in range(2):
        refit = gls_fit(design, response, groups, unit_times, names, read.level_var, read.cov01, read.slope_var,
                        read.noise_var, read.lag)
        if refit is None:
            break
        again = _random_read(ordered, _residuals(design, response, rows_read, refit.coefficients), times, spread_t)
        if again is None:
            break
        fit = refit
        read = again
    residual = read.residual
    seen = read.seen
    level_var, cov01, slope_var = read.level_var, read.cov01, read.slope_var
    predicted, predicted_slopes = read.predicted, read.predicted_slopes
    noise_var, lag = read.noise_var, read.lag
    corr = 0.0
    if level_var > 1e-9 and slope_var > 1e-11:
        corr = _bounded(cov01 / math.sqrt(level_var * slope_var), -CORR_MOST, CORR_MOST)
    if slope_var <= 1e-11:
        slope_var = 0.0
    # The predictions' standardized shapes, each from the patients whose own line reads it reliably (the share of
    # its spread that is the patient's, not the noise, at least `RELIABLE`; else the more reliable half): a short
    # patient's prediction is shrunk to the centre and carries the noise's normal shape, which would hide the shape.
    level_predictions = _reliable([(level_var / (level_var + one.v00), predicted[one.patient]) for one in seen
                                   if one.slope is not None and one.patient in predicted and level_var + one.v00 > 0.0], whole)
    slope_predictions = _reliable([(slope_var / (slope_var + one.v11), predicted_slopes[one.patient]) for one in seen
                                   if one.slope is not None and one.patient in predicted_slopes
                                   and slope_var + one.v11 > 0.0], whole)
    predicted_levels: "dict[int, float]" = {}
    for patient in sorted(predicted):
        predicted_levels[patient] = predicted[patient]
    entry: "dict[str, object]" = {
        "column": name,
        "scale": scale,
        "centre": centre,
        "spread": spread,
        "grid": grid,
        "axis": axis,
        "time_spread": spread_t,
        "terms": list(fit.terms),
        "coefficients": list(fit.coefficients),
        "level_sd": math.sqrt(level_var),
        "slope_sd": math.sqrt(slope_var),
        "corr": corr,
        "noise_sd": math.sqrt(max(noise_var, 1e-12)),
        "lag1": lag,
        "level_shape": _shape(level_predictions),
        "slope_shape": _shape(slope_predictions),
    }
    return entry, residual, predicted_levels


@dataclasses.dataclass(frozen=True)
class _Companion:
    """A yes/no column as a later one's model reads it (`COMPANIONS_MOST`): each fitted row's answer, in the order the fits read the rows (0 no value, 1 its yes, 2 its no), its share of yes, and the rows of its yes and of its no as the bits of two whole numbers."""

    column: str
    marks: bytes
    share: float
    yes: int
    no: int


def _companion(column: str, cells: "list[str]", yes: str, ordered: "list[list[int]]") -> _Companion:
    """A yes/no column read once for the models of the later ones."""
    marks = bytes(_answers_read(cells, yes, [row for rows in ordered for row in rows]))
    said = [sum([1 for mark in marks if mark == answer]) for answer in (1, 2)]
    return _Companion(column, marks, said[0] / (said[0] + said[1]) if said[0] + said[1] else 0.0,
                      _rows_as_bits(marks, 1), _rows_as_bits(marks, 2))


def _rows_as_bits(marks: bytes, answer: int) -> int:
    """The rows that hold an answer as the bits of one whole number, written `_BITS_AT_ONCE` rows at a time."""
    whole = 0
    for start in range(0, len(marks), _BITS_AT_ONCE):
        part, stretch = 0, marks[start:start + _BITS_AT_ONCE]
        for mark in stretch:
            part = part * 2 + (1 if mark == answer else 0)
        whole = whole * 2 ** len(stretch) + part
    return whole


def _answers_read(cells: "list[str]", yes: str, rows: "typing.Iterable[int]") -> "list[int]":
    """A yes/no column's answers on ``rows``: 0 no value, 1 its yes, 2 its no; each spelling read once."""
    said: "dict[str, int]" = {}
    marks: "list[int]" = []
    for row in rows:
        cell = cells[row]
        if cell not in said:
            said[cell] = 0 if _absent(cell) else 1 if _bare(cell) == yes else 2
        marks += [said[cell]]
    return marks


def _leaning(mark: int, share: float) -> float:
    """An answer as a model reads it: 1 for yes and 0 for no, less the column's share of yes; 0 where there is no value."""
    return 0.0 if mark == 0 else (1.0 - share if mark == 1 else -share)


def _how_often(marks: "typing.Sequence[int]", share: float) -> float:
    """The mean of a patient's answers as a model reads them (`_leaning`), over the rows that hold one; 0 where none does."""
    said = [_leaning(mark, share) for mark in marks if mark]
    return _mean(said)


def _companions_of(own: _Companion, earlier: "list[_Companion]") -> "tuple[list[_Companion], list[tuple[_Companion, int, int]]]":
    """The earlier yes/no columns a column's model reads, the closest first (`COMPANIONS_MOST`, `COMPANION_Z`), and the
    pairs of answers no row read holds together (`NEVER_EXPECTED`): the earlier column, its answer and this one's. A
    column with such a pair is no term: where its answer decides nothing it says one thing alone."""
    close: "list[tuple[float, int]]" = []
    never: "list[tuple[_Companion, int, int]]" = []
    for at in range(len(earlier)):
        one = earlier[at]
        counts = [[format(mine & theirs, "b").count("1") for theirs in (own.yes, own.no)] for mine in (one.yes, one.no)]
        rows = sum(counts[0]) + sum(counts[1])
        first = [sum(counts[0]), sum(counts[1])]
        second = [counts[0][0] + counts[1][0], counts[0][1] + counts[1][1]]
        if not rows or 0 in first or 0 in second:
            continue
        empty = [(one, a + 1, b + 1) for a in (0, 1) for b in (0, 1)
                 if not counts[a][b] and first[a] * second[b] >= NEVER_EXPECTED * rows]
        never += empty
        together = (counts[0][0] * rows - first[0] * second[0]) / math.sqrt(float(first[0] * first[1] * second[0] * second[1]))
        if not empty and abs(together) * math.sqrt(rows) >= COMPANION_Z:
            close += [(-abs(together), at)]
    return [earlier[at] for _together, at in sorted(close)[:COMPANIONS_MOST]], never


def _binary_entry(
    name: str,
    cells: "list[str]",
    ordered: "list[list[int]]",
    times: "list[float]",
    time_spread: float,
    patient_columns: "list[PatientColumn]",
    patient_cells: "list[list[str]]",
    rows_scores: "list[float]",
    numbers: "list[tuple[dict[str, object], list[float | None]]]",
    earlier: "list[_Companion]",
) -> "dict[str, object] | None":
    """One repeated yes/no column's latent threshold: the marginal probit and the latent correlation within a patient; ``earlier``, the yes/no columns before it that have a threshold of their own (`_companions_of`), read by the fit where it stands with them, else set aside."""
    counts: "dict[str, int]" = {}
    for cell in cells:
        if not _absent(cell):
            text = _bare(cell)
            counts[text] = (counts[text] if text in counts else 0) + 1
    if len(counts) != 2:
        return None
    pair = sorted(counts)
    yes = _yes_of(pair[0], pair[1], counts)
    beside, never = _companions_of(_companion(name, cells, yes, ordered), earlier) if earlier else ([], [])
    fit: "Fit | None" = None
    while True:
        names = _term_names(patient_columns, False) + [f"row:{_text(entry['column'])}" for entry, _scores in numbers]
        names += [f"usual:{_text(entry['column'])}" for entry, _scores in numbers]
        names += [f"{part}:{one.column}" for one in beside for part in ("yes", "often")]
        design: "list[list[float]]" = []
        outcome: "list[float]" = []
        clusters: "list[int]" = []
        rows_read: "list[int]" = []
        at = 0
        for patient in range(len(ordered)):
            often = [_how_often(one.marks[at: at + len(ordered[patient])], one.share) for one in beside]
            usual = [_usual([scores[row] for row in ordered[patient]]) for _entry, scores in numbers]
            for row in ordered[patient]:
                at += 1
                # ...a row whose answer another column's decides says nothing of the model.
                if _absent(cells[row]) or any(one.marks[at - 1] == answer for one, answer, _own in never):
                    continue
                line = design_row(patient_columns, patient_cells[patient], times[row] / time_spread, rows_scores[patient], False)
                for _entry, scores in numbers:
                    score = scores[row]
                    line += [0.0 if score is None else score]
                line += usual
                for one, mean in zip(beside, often):
                    line += [_leaning(one.marks[at - 1], one.share), mean]
                design += [line]
                outcome += [1.0 if _bare(cells[row]) == yes else 0.0]
                clusters += [patient]
                rows_read += [row]
        fit = gated_fit(design, outcome, clusters, names, True) if len(outcome) >= 5 * len(names) else None
        if fit is not None or not beside:
            break
        beside = []
    if fit is None and not never:
        return None
    if fit is None:
        # ...where the other columns decide nearly every answer nothing is left to fit: their rule alone is kept.
        fit = Fit(tuple(names), tuple([0.0 for _name in names]), tuple([0.0 for _name in names]))
    eta: "dict[int, float]" = {}
    shares: "dict[int, float]" = {}
    seen: "dict[int, float]" = {}
    for at in range(len(rows_read)):
        value = _bounded(fitted_value(fit.coefficients, design[at]), -7.0, 7.0)
        eta[rows_read[at]] = value
        shares[rows_read[at]] = fast_cdf(value)
        seen[rows_read[at]] = outcome[at]
    sums = [0.0 for _k in range(HERMITE_TERMS)]
    observed = 0.0
    pairs = 0
    for rows in ordered:
        kept = [row for row in rows if row in eta][:PAIR_ROWS]
        for a in range(len(kept)):
            for b in range(a + 1, len(kept)):
                first, second = kept[a], kept[b]
                terms = hermite_terms(eta[first], eta[second])
                for k in range(HERMITE_TERMS):
                    sums[k] = sums[k] + terms[k]
                # ...HOW OFTEN BOTH SAY YES, OVER WHAT THE MODEL GIVES BOTH APART (plan P4-D731): the twin draws a row's
                # answer from its own row, so its two answers go together as the two rows' models do and by the share
                # drawn here. Read as the product of what the model leaves on each row, the share missed what one
                # row's numbers say of the patient's other rows: a fever at two visits, .69 in the log of the odds on
                # an invented table, .34 in its twin.
                observed = observed + (seen[first] * seen[second] - shares[first] * shares[second])
                pairs += 1
    if pairs < PATIENTS_AT_LEAST and not never:
        return None
    rho = latent_correlation(sums, observed) if pairs >= PATIENTS_AT_LEAST else 0.0
    entry: "dict[str, object]" = {
        "column": name,
        "yes": yes,
        "no": pair[1] if pair[0] == yes else pair[0],
        "terms": list(fit.terms),
        "coefficients": list(fit.coefficients),
        "latent_corr": rho,
    }
    if beside:
        entry["companions"] = [[one.column, one.share] for one in beside]
    if never:
        entry["never"] = [[one.column, answer, own] for one, answer, own in never]
    return entry


def _usual(scores: "list[float | None]") -> float:
    """A patient's average of a number over the rows that hold one, as a yes/no's model reads it (plan P4-D914); nought where none does."""
    held = [score for score in scores if score is not None]
    return _mean(held) if held else 0.0


def _yes_of(first: str, second: str, counts: "dict[str, int]") -> str:
    """Which of two spellings is the event: Y, yes, true, 1, positive by name, else the rarer."""
    if not isinstance(first, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    if not isinstance(second, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    low_first = first.lower()
    low_second = second.lower()
    for word in ("y", "yes", "true", "1", "positive", "pos", "t"):
        if low_first == word:
            return first
        if low_second == word:
            return second
    return first if counts[first] <= counts[second] else second


def _gap_entry(anchor: "list[int | None]", ordered: "list[list[int]]", lengths: "list[int]") -> "dict[str, object] | None":
    """The anchor's gaps between a patient's consecutive rows: their quantile function, the pace a patient keeps, the serial term, the pace by the rows."""
    gaps: "list[float]" = []
    owner: "list[int]" = []
    for patient in range(len(ordered)):
        moments = [anchor[row] for row in ordered[patient]]
        for place in range(1, len(moments)):
            before = moments[place - 1]
            after = moments[place]
            if before is None or after is None:
                continue
            gaps += [float(after - before)]
            owner += [patient]
    if len(gaps) < 3 * PATIENTS_AT_LEAST:
        return None
    scores = mid_scores(gaps)
    # THE ROWS TERM: a patient of many rows has shorter gaps where a follow-up stops at a fixed length; the gap's score
    # on the patient's rows score by least squares, and the pace read on what is left.
    rows_scores = mid_scores([float(length) for length in lengths])
    sxy = 0.0
    sxx = 0.0
    for at in range(len(gaps)):
        own = rows_scores[owner[at]]
        sxy = sxy + own * scores[at]
        sxx = sxx + own * own
    rows_term = _bounded(sxy / sxx if sxx > 0.0 else 0.0, -CORR_MOST, CORR_MOST)
    scores = [scores[at] - rows_term * rows_scores[owner[at]] for at in range(len(gaps))]
    by_patient: "dict[int, list[float]]" = {}
    for at in range(len(gaps)):
        patient = owner[at]
        if patient not in by_patient:
            by_patient[patient] = []
        by_patient[patient] += [scores[at]]
    # One-way moments: the share of a gap's score a patient keeps. EACH PATIENT'S MEAN IS TAKEN ONCE (Codex's review of
    # batch 4w, item 15) and read again below for the deviations and the paces: a patient of a million rows costs a
    # million steps here, never a million times a million.
    patients = sorted(by_patient)
    within = 0.0
    within_dof = 0.0
    means: "list[float]" = []
    sizes: "list[float]" = []
    for patient in patients:
        values = by_patient[patient]
        centre = _mean(values)
        means += [centre]
        sizes += [float(len(values))]
        for value in values:
            within = within + (value - centre) * (value - centre)
        within_dof = within_dof + len(values) - 1
    within_var = within / within_dof if within_dof > 0.0 else 1.0
    grand = _mean(scores)
    between = 0.0
    weight = 0.0
    weight2 = 0.0
    for at in range(len(means)):
        between = between + sizes[at] * (means[at] - grand) * (means[at] - grand)
        weight = weight + sizes[at]
        weight2 = weight2 + sizes[at] * sizes[at]
    groups = float(len(means))
    n0 = (weight - weight2 / weight) / (groups - 1.0) if groups > 1.0 else 1.0
    between_ms = between / (groups - 1.0) if groups > 1.0 else 0.0
    pace_var = max(0.0, (between_ms - within_var) / n0) if n0 > 0.0 else 0.0
    pace_share = _bounded(pace_var / (pace_var + within_var) if pace_var + within_var > 0.0 else 0.0, 0.0, CORR_MOST)
    deviations = [[value - means[at] for value in by_patient[patients[at]]] for at in range(len(patients))]
    observed_lag = _residual_lag(deviations)
    sample = [[float(k) for k in range(len(by_patient[patient]))] for patient in patients[:400]]
    lag = calibrated_lag(observed_lag, sample, False)
    paces = means
    pace_rows = _corr(paces, [rows_scores[patient] for patient in patients]) if len(paces) >= 3 else 0.0
    return {
        "quantiles": _quantile_grid(gaps, GAP_GRID),
        "pace_share": pace_share,
        "lag1": _bounded(lag, LAG_LEAST, LAG_MOST),
        "pace_rows": _bounded(pace_rows, -CORR_MOST, CORR_MOST),
        "rows_term": rows_term,
    }


def _fit_sample(ordered: "list[list[int]]", most: "int | None" = None) -> "list[list[int]]":
    """The patients the fits read: every one where the table holds at most `FIT_ROWS` rows (or ``most``); else whole patients in a fixed order of their places (SplitMix64 of each place) until that many rows are read, the others' rows left empty."""
    bound = FIT_ROWS if most is None else most
    total = sum(len(rows_of) for rows_of in ordered)
    if total <= bound:
        return ordered
    ranked = [place for _word, place in sorted((_mixed(place), place) for place in range(len(ordered)))]
    chosen = [False for _rows_of in ordered]
    held = 0
    for place in ranked:
        if held + len(ordered[place]) > bound:
            continue
        chosen[place] = True
        held += len(ordered[place])
    return [ordered[place] if chosen[place] else [] for place in range(len(ordered))]


def _holds_a_course(ordered: "list[list[int]]", anchor: "list[int | None] | None") -> bool:
    """Whether enough patients of several rows hold enough different times for a course (`COURSE_SHARE`); counts only."""
    several = 0
    long = 0
    for rows_of in ordered:
        if len(rows_of) < 2:
            continue
        several += 1
        if anchor is None:
            times = len(rows_of)
        else:
            times = len({anchor[row] for row in rows_of if anchor[row] is not None})
        if times >= COURSE_TIMES:
            long += 1
    return long >= COURSE_SHARE * several


def _cells_of_patients(columns: "dict[str, list[str]]", patient_columns: "list[PatientColumn]", ordered: "list[list[int]]") -> "list[list[str]]":
    out: "list[list[str]]" = []
    for rows_of in ordered:
        line: "list[str]" = []
        for patient_column in patient_columns:
            found = ""
            for row in rows_of:
                if not _absent(columns[patient_column.column][row]):
                    found = _bare(columns[patient_column.column][row])
                    break
            line += [found]
        out += [line]
    return out


def _key_column(columns: "dict[str, list[str]]", candidates: "list[str]") -> str:
    """The key of a keyed long table: the label of 3 to 100 levels that fixes the most other labels (each other label equal to its commonest value within the key's level on 90 per cent of the rows); the first in the table's order on a tie; '' where no label fixes another (`KEYED_ONLY_WHERE_THE_KEY_FIXES`)."""
    labels: "list[str]" = []
    level_count: "dict[str, int]" = {}
    for name in candidates:
        seen: "dict[str, int]" = {}
        for cell in columns[name]:
            seen[_bare(cell)] = 1
        level_count[name] = len(seen)
        if 2 <= len(seen) <= 100:
            labels += [name]
    best = ""
    best_fixed = -1
    for key in labels:
        if level_count[key] < 3:
            continue
        keys = [_bare(cell) for cell in columns[key]]
        fixed = 0
        for other in labels:
            if other == key:
                continue
            counts: "dict[tuple[str, str], int]" = {}
            for row in range(len(keys)):
                pair = (keys[row], _bare(columns[other][row]))
                counts[pair] = (counts[pair] if pair in counts else 0) + 1
            commonest: "dict[str, int]" = {}
            for pair in counts:
                if pair[0] not in commonest or counts[pair] > commonest[pair[0]]:
                    commonest[pair[0]] = counts[pair]
            held = 0
            for level in commonest:
                held += commonest[level]
            if held >= 0.9 * len(keys):
                fixed += 1
        if fixed > best_fixed:
            best_fixed = fixed
            best = key
    if KEYED_ONLY_WHERE_THE_KEY_FIXES and best_fixed < 1:
        return ""
    return best


def _key_entries(
    columns: "dict[str, list[str]]",
    key: str,
    content: "list[str]",
    ordered: "list[list[int]]",
    years: "list[float] | None",
    patient_columns: "list[PatientColumn]",
    patient_cells: "list[list[str]]",
    rows_scores: "list[float]",
) -> "list[dict[str, object]]":
    """Each key level's trajectory: its value column (the first of the row's content numeric on 90 per cent of the level's cells), the label that sets the value's scale (a unit) where one does, and the two-level model on the level's rows alone."""
    keys = [_bare(cell) for cell in columns[key]]
    counts: "dict[str, int]" = {}
    for level in keys:
        counts[level] = (counts[level] if level in counts else 0) + 1
    out: "list[dict[str, object]]" = []
    for _many, level in sorted((-counts[level], level) for level in counts):
        ordered_k = [[row for row in rows_of if keys[row] == level] for rows_of in ordered]
        if sum(1 for rows_of in ordered_k if len(rows_of) >= 2) < PATIENTS_AT_LEAST:
            continue
        rows_k = [row for rows_of in ordered_k for row in rows_of]
        value_name = ""
        for name in content:
            filled = [columns[name][row] for row in rows_k if not _absent(columns[name][row])]
            numeric = [value for value in (_number(cell) for cell in filled) if value is not None]
            distinct: "dict[float, int]" = {}
            for value in numeric:
                distinct[value] = 1
            if filled and len(numeric) >= 0.9 * len(filled) and len(distinct) >= 3:
                value_name = name
                break
        if not value_name:
            continue
        readings = [_number(columns[value_name][row]) for row in rows_k]
        unit = _scale_label(columns, content, value_name, rows_k, readings)
        groups: "dict[str, list[int]]" = {}
        for at in range(len(rows_k)):
            if readings[at] is None:
                continue
            group = _bare(columns[unit][rows_k[at]]) if unit else ""
            if group not in groups:
                groups[group] = []
            groups[group] += [at]
        values: "list[float | None]" = [None for _row in columns[key]]
        for group in sorted(groups):
            places = groups[group]
            scores = mid_scores([typing.cast(float, readings[at]) for at in places])
            for k in range(len(places)):
                values[rows_k[places[k]]] = scores[k]
        positions = [0.0 for _row in columns[key]]
        for rows_of in ordered_k:
            for place in range(len(rows_of)):
                positions[rows_of[place]] = float(place)
        built = _number_entry(value_name, values, ordered_k, positions, years, patient_columns, patient_cells, rows_scores)
        if built is None:
            continue
        entry = built[0]
        entry["key"] = key
        entry["level"] = level
        entry["unit"] = unit
        out += [entry]
    return out


def _scale_label(columns: "dict[str, list[str]]", content: "list[str]", value_name: str, rows_k: "list[int]",
                 readings: "list[float | None]") -> str:
    """The label among the row's content (2 to 10 levels on the key's rows) whose groups' typical values stand `SCALE_RATIO` times apart or more (a unit), else ''; the widest such."""
    best = ""
    best_ratio = SCALE_RATIO
    for name in content:
        if name == value_name:
            continue
        groups: "dict[str, list[float]]" = {}
        for at in range(len(rows_k)):
            value = readings[at]
            if value is None:
                continue
            group = _bare(columns[name][rows_k[at]])
            if group not in groups:
                groups[group] = []
            groups[group] += [abs(value)]
        if not 2 <= len(groups) <= 10:
            continue
        middles: "list[float]" = []
        for group in sorted(groups):
            if len(groups[group]) >= 3:
                ordered = sorted(groups[group])
                middles += [ordered[len(ordered) // 2]]
        if len(middles) < 2 or min(middles) <= 0.0:
            continue
        ratio = max(middles) / min(middles)
        if ratio >= best_ratio:
            best_ratio = ratio
            best = name
    return best


def zone_from_columns(columns: "dict[str, list[str]]", person: str, identifiers: "tuple[str, ...]" = ()) -> "dict[str, object] | None":
    """The trajectories zone of a table of several rows a patient, or None where the table holds no such patients.

    `columns` maps each column's name to its cells as read; `person` names
    the column of the patient's key; `identifiers` the columns read as
    record numbers (never read here). Only the zone's model is returned:
    no row, no patient, no key.
    """
    if person not in columns:
        return None
    names = [name for name in columns]
    rows = len(columns[person])
    patient, members = _patients_of(columns[person])
    several = sum(1 for rows_of in members if len(rows_of) >= 2)
    if several < PATIENTS_AT_LEAST or rows < 2 * len(members) * 0.6:
        return None
    usable = [name for name in names if name != person and name not in identifiers]
    # The anchor: the date column that moves within the most patients.
    anchor_name = ""
    anchor: "list[int | None] | None" = None
    kinds: "dict[str, str]" = {}
    best = 0
    dates: "list[str]" = []
    for name in usable:
        cells = columns[name]
        read = [None if _absent(cell) else moment_of(cell) for cell in cells]
        present = sum(1 for cell in cells if not _absent(cell))
        known = [moment for moment in read if moment is not None]
        if present == 0 or len(known) < 0.95 * present:
            continue
        dates += [name]
        kinds[name] = known[0].kind
        moving = 0
        for rows_of in members:
            seen = {read[row].seconds for row in rows_of if read[row] is not None}  # type: ignore[union-attr]
            if len(seen) >= 2:
                moving += 1
        if moving > best:
            best = moving
            anchor_name = name
            anchor = [moment.seconds if moment is not None else None for moment in read]
    # THE NUMBERS ARE READ ONE COLUMN AT A TIME (lane IN-8, plan P4-D502): which columns are numbers is
    # kept, and a column's readings are made again where they are used, so no list of every number column's
    # readings is held at once.
    numbers_of: "dict[str, bool]" = {}
    for name in usable:
        if name in dates:
            continue
        cells = columns[name]
        filled = sum(1 for cell in cells if not _absent(cell))
        numeric = sum(1 for cell in cells if _number(cell) is not None)
        if filled and numeric >= 0.9 * filled:
            numbers_of[name] = True
    # The position: a whole-number column rising within the patients in the anchor's order.
    first_order = _ordered_rows(members, anchor, None)
    position_name = ""
    position_readings: "list[float | None]" = []
    for name in usable:
        if name in numbers_of:
            readings = [_number(cell) for cell in columns[name]]
            if _is_position(readings, first_order):
                position_name = name
                position_readings = readings
                break
            del readings
    ordered = _ordered_rows(members, anchor, position_readings if position_name else None)
    fixed = [name for name in usable if name not in dates and name != position_name and _constant_within(columns[name], members)]
    # A label of three levels or more that moves within patients makes the table a keyed long table: its
    # per-key trajectories wait for the keyed rows' own zone, so no entry is written for it here.
    keyed = False
    repeated_numbers: "list[str]" = []
    repeated_binaries: "list[str]" = []
    for name in usable:
        if name in dates or name == position_name or name in fixed:
            continue
        cells = columns[name]
        levels: "dict[str, int]" = {}
        for cell in cells:
            if not _absent(cell):
                levels[_bare(cell)] = 1
        if len(levels) == 2:
            repeated_binaries += [name]
        elif name in numbers_of and len(levels) >= 3:
            repeated_numbers += [name]
        elif len(levels) >= 3:
            keyed = True
    lengths = [len(rows_of) for rows_of in members]
    zone: "dict[str, object]" = {
        "version": ZONE_VERSION,
        "person": person,
        "rows": rows,
        "census": _census(lengths),
        "order": {"anchor": anchor_name, "kind": kinds[anchor_name] if anchor_name else "", "dates": dates},
        "position": {"column": position_name,
                     "from_one": bool(position_name) and _counting_from_one(position_readings, ordered)},
        "fixed": fixed,
        "gaps": None,
        "numbers": [],
        "binaries": [],
        "keyed": keyed,
    }
    if anchor is not None:
        gaps = _gap_entry(anchor, ordered, lengths)
        if gaps is not None:
            span = [moment for moment in anchor if moment is not None]
            gaps["first"] = min(span)
            gaps["last"] = max(span)
            # The longest span a patient holds: a follow-up the real table stops at (a study's years) is never passed.
            longest = 0
            for rows_of in ordered:
                held_moments = [anchor[row] for row in rows_of if anchor[row] is not None]
                stamped = [typing.cast(int, moment) for moment in held_moments]
                if len(stamped) >= 2:
                    longest = max(longest, max(stamped) - min(stamped))
            gaps["span_most"] = longest
            # THE PACES: each patient's mean gap (its span over its gaps, patients of two rows or more) as a quantile
            # function, and its normal score's correlation with the patient's rows; a twin patient draws its pace, and
            # its span is its pace times its gaps, so where visits come at a fixed interval every patient keeps it.
            paces: "list[float]" = []
            pace_tie: "list[float]" = []
            rows_by_patient = mid_scores([float(length) for length in lengths])
            for place in range(len(ordered)):
                stamped_span = typing.cast("list[int]", [anchor[row] for row in ordered[place] if anchor[row] is not None])
                if len(stamped_span) >= 2:
                    paces += [float(max(stamped_span) - min(stamped_span)) / (len(stamped_span) - 1)]
                    pace_tie += [rows_by_patient[place]]
            if len(paces) >= PATIENTS_AT_LEAST:
                gaps["paces"] = _quantile_grid(paces, GAP_GRID)
                gaps["pace_tie"] = _bounded(_corr(mid_scores(paces), pace_tie), -CORR_MOST, CORR_MOST)
            # THE FIRST MOMENTS: each patient's first anchor as a quantile function (as the marginals keep a date),
            # and its normal score's correlation with the patient's rows (a late entrant has fewer visits where a
            # table stops on a day), so a date anchor's calendar is the real one once the gaps are drawn.
            firsts: "list[float]" = []
            first_rows: "list[float]" = []
            rows_scored = mid_scores([float(length) for length in lengths])
            for place in range(len(ordered)):
                stamped_first = [anchor[row] for row in ordered[place] if anchor[row] is not None]
                if stamped_first:
                    firsts += [float(min(typing.cast("list[int]", stamped_first)))]
                    first_rows += [rows_scored[place]]
            gaps["starts"] = _quantile_grid(firsts, GAP_GRID)
            gaps["calendar"] = _quantile_grid([float(moment) for moment in anchor if moment is not None], GAP_GRID)
            gaps["start_rows"] = _bounded(_corr(mid_scores(firsts), first_rows), -CORR_MOST, CORR_MOST)
            zone["gaps"] = gaps
    patient_columns = _patient_columns_read(columns, fixed, ordered)
    # THE FITS READ AT MOST `FIT_ROWS` ROWS, OF WHOLE PATIENTS (a fixed choice, the same for the same table): the
    # two-level models of a 2,000,000-row table are read from 200,000 of its rows, as the relations' pair structure
    # is; the census, the first days, the paces and the gaps read every patient.
    fitted = _fit_sample(ordered)
    zone["patient_columns"] = [{"column": c.column, "kind": c.kind, "levels": list(c.levels), "centre": c.centre,
                                "spread": c.spread} for c in patient_columns]
    if keyed:
        # A KEYED LONG TABLE (a label of three levels or more moving within patients: an item, a test): each key's
        # values follow a trajectory of their own, read on the key's rows alone (`_key_entries`); the table's other
        # repeated columns move with the key's value as one row's content, so whatever a row's cells hold together
        # (a unit, a range, a flag, a copy of the value) stays together.
        bundle = [name for name in usable if name not in dates and name != position_name and name not in fixed]
        key = _key_column(columns, bundle)
        if key:
            content = [name for name in bundle if name != key]
            patient_cells_k = _cells_of_patients(columns, patient_columns, ordered)
            rows_scores_k = mid_scores([float(length) for length in lengths])
            positions_all, years_all = _time_axes(ordered, anchor)
            zone["keys"] = _key_entries(columns, key, content, fitted, years_all, patient_columns, patient_cells_k,
                                        rows_scores_k)
            zone["key"] = key
            zone["bundle"] = content
            del positions_all
        if COURSES_LAID:
            # ...and a table with a cell of two numbers whose numbers hang on no key is one of visits (plan P4-D713).
            # An addition: a reading that stops leaves the zone as it was built.
            try:
                laid = _laid_read(columns, zone, key, bundle, repeated_numbers, repeated_binaries, members)
            except (ArithmeticError, IndexError, KeyError, TypeError, ValueError):
                laid = None
            if laid is not None:
                zone[LAID] = laid
        return zone
    if not _holds_a_course(ordered, anchor):
        return zone
    patient_cells: "list[list[str]]" = []
    for rows_of in ordered:
        line: "list[str]" = []
        for patient_column in patient_columns:
            found = ""
            for row in rows_of:
                if not _absent(columns[patient_column.column][row]):
                    found = _bare(columns[patient_column.column][row])
                    break
            line += [found]
        patient_cells += [line]
    rows_scores = mid_scores([float(length) for length in lengths])
    positions, years = _time_axes(ordered, anchor)
    number_entries: "list[dict[str, object]]" = []
    residuals: "list[dict[int, float]]" = []
    levels_of: "list[dict[int, float]]" = []
    position_readings = []
    for name in repeated_numbers:
        built = _number_entry(name, [_number(cell) for cell in columns[name]], fitted, positions, years, patient_columns,
                              patient_cells, rows_scores, True)
        if built is None:
            continue
        number_entries += [built[0]]
        residuals += [built[1]]
        levels_of += [built[2]]
    zone["numbers"] = number_entries
    zone["within_corr"] = _cross_correlation(residuals, TIE_MOST)
    zone["level_corr"] = _cross_correlation(levels_of)
    zone["inside_corr"] = _inside_correlation(residuals, fitted)
    _levels_apart(zone, levels_of)
    axis = AXIS_YEARS if any(entry["axis"] == AXIS_YEARS for entry in number_entries) else AXIS_POSITION
    times = years if axis == AXIS_YEARS and years is not None else positions
    time_spread = _spread([times[row] for rows_of in ordered for row in rows_of]) or 1.0
    # A repeated number's scores are read by the yes/no fits on the fitted rows alone, so they are made there
    # (lane IN-8): every other row holds None, a pointer, and no score.
    scored: "list[tuple[dict[str, object], list[float | None]]]" = []
    for entry in number_entries:
        column = _text(entry["column"])
        cells = columns[column]
        at_fitted: "list[float | None]" = [None] * len(cells)
        for rows_of in fitted:
            for row in rows_of:
                at_fitted[row] = score_of(entry, cells[row])
        scored += [(entry, at_fitted)]
        del cells
    binary_entries: "list[dict[str, object]]" = []
    earlier: "list[_Companion]" = []
    for name in repeated_binaries:
        built_binary = _binary_entry(name, columns[name], fitted, times, time_spread, patient_columns, patient_cells,
                                     rows_scores, scored, earlier)
        if built_binary is not None:
            built_binary["axis"] = axis
            built_binary["time_spread"] = time_spread
            binary_entries += [built_binary]
            earlier += [_companion(name, columns[name], _text(built_binary["yes"]), fitted)]
    zone["binaries"] = binary_entries
    return zone


def _cross_correlation(by_row: "list[dict[int, float]]", most: float = CORR_MOST) -> "list[list[float]]":
    """Pairwise correlations of keyed values (rows' residuals, patients' levels) over the keys both hold."""
    size = len(by_row)
    out = [[1.0 if a == b else 0.0 for b in range(size)] for a in range(size)]
    for a in range(size):
        for b in range(a + 1, size):
            shared = [key for key in by_row[a] if key in by_row[b]]
            if len(shared) < PATIENTS_AT_LEAST:
                continue
            value = _bounded(_corr([by_row[a][key] for key in shared], [by_row[b][key] for key in shared]), -most, most)
            out[a][b] = value
            out[b][a] = value
    return out


def _inside_correlation(by_row: "list[dict[int, float]]", patients: "list[list[int]]") -> "list[list[float]]":
    """How each two numbers go together INSIDE a patient (plan P4-D914): the correlation of their residuals off the patient's means, over the rows that hold both; nought where fewer than `PATIENTS_AT_LEAST` patients hold two such rows.

    Two numbers that stand on the same rows are read off their means taken
    once, so a wide table costs a multiplication a row and pair.
    """
    size = len(by_row)
    out = [[1.0 if a == b else 0.0 for b in range(size)] for a in range(size)]
    held = [[[row for row in rows if row in one] for rows in patients] for one in by_row]
    alone = [_off_their_means(by_row[a], held[a]) for a in range(size)]
    for a in range(size):
        for b in range(a + 1, size):
            if held[a] == held[b]:
                (people, first), (_same, second) = alone[a], alone[b]
            else:
                both = [[row for row in rows if row in by_row[b]] for rows in held[a]]
                (people, first), (_same, second) = _off_their_means(by_row[a], both), _off_their_means(by_row[b], both)
            spread = math.sqrt(math.fsum([x * x for x in first]) * math.fsum([y * y for y in second]))
            if people >= PATIENTS_AT_LEAST and spread > 0.0:
                tie = math.fsum([x * y for x, y in zip(first, second, strict=True)]) / spread
                out[a][b] = out[b][a] = _bounded(tie, -TIE_MOST, TIE_MOST)
    return out


def _levels_apart(zone: "dict[str, object]", levels_of: "list[dict[int, float]]") -> None:
    """Of two numbers whose tie inside a patient is not known, the tie of the patients' levels as they are, not as they are read (plan P4-D925).

    A level read from few rows is drawn to the middle and carries their noise,
    so two such readings go together less than the levels do. Of numbers that
    stand on the same rows of many patients the rows put that right
    (`_put_right`); here the levels alone say how the averages go together.
    """
    entries = typing.cast("list[dict[str, object]]", zone["numbers"])
    levels, inside = (typing.cast("list[list[float]]", zone[key]) for key in ("level_corr", "inside_corr"))
    for a in range(len(entries)):
        for b in range(a):
            if levels[a][b] == 0.0 or inside[a][b] != 0.0:
                continue
            shared = [patient for patient in levels_of[a] if patient in levels_of[b]]
            read = _spread([levels_of[a][patient] for patient in shared]) * _spread([levels_of[b][patient] for patient in shared])
            whole = float(typing.cast(float, entries[a]["level_sd"])) * float(typing.cast(float, entries[b]["level_sd"]))
            if read > 0.0:
                levels[a][b] = levels[b][a] = _bounded(levels[a][b] * max(1.0, whole / read), -CORR_MOST, CORR_MOST)


def _off_their_means(values: "dict[int, float]", patients: "list[list[int]]") -> "tuple[int, list[float]]":
    """How many patients hold two of the rows given or more, and those rows' values, each off its patient's mean."""
    people = 0
    out: "list[float]" = []
    for rows in patients:
        if len(rows) > 1:
            people += 1
            centre = _mean([values[row] for row in rows])
            out += [values[row] - centre for row in rows]
    return people, out


# -- a course laid on the values that stand (lane PAIRS, plan P4-D713) -------------------------------------------------
#
# THE DEFECT. A blood pressure written `120/80` is no plain number, so this zone read its column as a label of three
# levels or more that moves within patients: the table counted as a keyed long table, and NO number of it kept its
# change over time. On an invented table of visits a sugar that falls by 14 a year on one arm fell by 0 in the twin; on
# the invented diabetes clinic's, whose column of medicines moves within patients too, HbA1c fell by 0.31 a year and in
# the twin by 0.00, and the weight inside a patient was spread over 2.0 kg for 1.3.
#
# WHAT THE ZONE CARRIES (`LAID`), beside what it carried. Each repeated number of such a table, a cell's numbers among
# them (`inside_relations.part_name`), with two fits on its scale: WITHIN the patients, how a row's value leaves its
# patient's own mean with the time, the time by each fixed column, and the labels that move with the time (a medicine
# begun, and the time under it); BETWEEN them, how the patients' means go with their fixed columns and with the means of
# the same terms; and what each fit leaves over. No row, no patient, no value.
#
# WHAT THE TWIN WRITES (`_courses_laid`). The relations zone has drawn every value beside the other columns of its row,
# and nothing is drawn again here: the same two fits are made on the twin's own rows, and each value is moved by what
# the table's fits hold and the twin's do not, what is left over kept in its place and set to the table's spread. Then
# the column's own cells go to the rows in the order of the values so moved (`_laid_places`; a cell of two numbers whole,
# `_split_places`), and a column a number's cell says (the same in another unit, a mark of its high values) goes where
# that cell goes, with the columns whose blanks such a mark decides (`_gone_along`); no blank of it moves (`_blank_alike`).
# A number a label says, a code beside its name, stays. No draw is made.
#
# WHERE. Only a table whose private record holds a column of joined numbers (`zone_by_role`), whose rows have a time, and
# whose key (`_key_column`), if it has one, is no name its numbers hang on: a medicine beside its code, or a number (HbA1c
# in per cent, which says the same in the other unit), never the test of a long table's value (`_typed`). Any other table
# keeps the zone it had.
COURSES_LAID = True
LAID = "laid"
# The fits read whole patients of at most this many rows, and a label's levels that at least this many patients hold, at
# most this many of them; the terms by time stop at `LAID_TERMS`.
LAID_ROWS = 60000
LAID_PATIENTS = 50
LAID_LEVELS = 12
LAID_TERMS = 80
# A label of more different cells than this is no term (`_laid_terms`); and a column goes with a number whose cell says
# its own but for this share of what stands without it (`_settles`).
LAID_TEXTS = 1000
LAID_TIED = 0.1
# A label is a number's own mark where this many cuts of the number's values say it, read on about this many rows
# (`_told`); and a number is worked out from another, or from the numbers of a cell, where a straight line leaves this
# share of its spread or less (`_in_line`).
LAID_CUTS = 11
LAID_READ = 6000
LAID_STEP = 0.005
# A number stays too where a label of three levels or more says at least this much of how it is spread (a dose by its
# medicine); a table whose key says it of half of its numbers is a long one (`_typed`).
LAID_TYPED = 0.5
# A number is read in its own units, so that a change a year is one, but for a skew past this: then by its places.
LAID_SKEW = 1.0
# How far what is left over may be stretched or pressed.
LAID_STRETCH = 4.0
# A number FOLLOWS others on its row, whatever the form of it, where a line of theirs, or of their logarithms, leaves
# `LAID_TIED` or less of how it moves inside the patients (`_ties_read`): a body mass index its weight, a filtration rate its
# creatinine, a ratio the two numbers it is made of. At most this many of them, and as few as leave no more than twice what
# that many leave. The line may bend at `LAID_BENDS` values of each that part its rows in even shares, where that leaves
# clearly less. Two numbers that only go together, a weight and a sugar, leave far more.
LAID_FOLLOWED = 3
LAID_BENDS = 5
# ...and only where the numbers it follows, each by its slope, are spread over all rows at most this many times as wide, in
# squares, as it is itself (`_carried`). What a session takes off is the weight before it less the one after; worked out from
# those two, every kilogram a patient's weight is moved by stands in it, and it is two litres.
LAID_CARRIED = 4.0
LAID_LOG = "log"
_LAID_RIDGE = 1e-6
_LAID_FIRM = 1e-3
_JOINED_CHARACTERS = "0123456789.;:|/_- "


def _joined_form(cells: "list[str]") -> "tuple[str, int] | None":
    """What stands between the numbers of a column's cells and how many a cell holds, where nine filled cells in ten, as a
    number column is told, hold the same count of two or more joined by one of the description's marks; None for any
    other column, dates and times of day among them. Each different cell is split once."""
    from synthtwin import inside_order, taxonomy

    seen: "dict[str, int]" = {}
    odd = 0
    for cell in cells:
        text = _bare(cell)
        if text in seen:
            seen[text] += 1
        elif _absent(text):
            continue
        elif all(character in _JOINED_CHARACTERS for character in text):
            seen[text] = 1
        else:
            odd += 1
            if 10 * odd > len(cells):
                return None
    filled = sum(seen[text] for text in seen) + odd
    texts = [text for text in seen]
    for mark in taxonomy.JOINED_SEPARATORS:
        for at in range(len(taxonomy.JOINED_SPACINGS)):
            separator = f"{taxonomy.JOINED_SPACINGS[at]}{mark}{taxonomy.JOINED_TAILINGS[at]}"
            if 2 * sum(1 for text in texts[:200] if taxonomy.splits_into_numbers(text, separator) is not None) < len(texts[:200]):
                continue
            held: "dict[int, int]" = {}
            timed = 0
            for text in texts:
                found = taxonomy.splits_into_numbers(text, separator)
                if found is None:
                    continue
                held[len(found)] = (held[len(found)] if len(found) in held else 0) + seen[text]
                if inside_order.date_key(text) is not None or inside_order.date_key(f"2000-01-01 {text}") is not None:
                    timed += seen[text]
            for count in sorted(held):
                if 10 * held[count] >= 9 * filled:
                    return (separator, count) if timed < held[count] else None
    return None


def _any_moment(cell: str) -> "int | None":
    """A date cell's seconds since the first of January 1970, in any of the forms `moment_of` or `inside_order.date_key`
    reads; None for any other cell."""
    from synthtwin import inside_order

    moment = moment_of(cell)
    if moment is not None:
        return moment.seconds
    found = inside_order.date_key(_bare(cell))
    return None if found is None else days_from_civil(found[0], found[1], found[2]) * SECONDS_A_DAY + max(0, found[3])


def _moments_read(cells: "list[str]") -> "list[int | None]":
    """Every cell's moment (`_any_moment`), each different cell read once."""
    seen: "dict[str, int | None]" = {}
    out: "list[int | None]" = []
    for cell in cells:
        if cell not in seen:
            seen[cell] = None if _absent(cell) else _any_moment(cell)
        out += [seen[cell]]
    return out


@dataclasses.dataclass(frozen=True)
class _LaidTerms:
    """What a table's courses are read by: the column of the time (a date, else a whole number that rises), the time's
    spread, the patient's fixed columns and the labels that move, each one's levels with the commonest first."""

    dated: str
    placed: str
    spread: float
    owned: "list[PatientColumn]"
    moving: "list[tuple[str, tuple[str, ...]]]"


@dataclasses.dataclass(frozen=True)
class _LaidRows:
    """A table's rows as the courses read them: each patient's rows that have a time, each row's time, each moving label's
    level on every row (0 its commonest or any level not named), each patient's own cells and its number of rows' score."""

    rows: "list[list[int]]"
    times: "list[float]"
    codes: "list[list[int]]"
    cells: "list[list[str]]"
    many: "list[float]"


@dataclasses.dataclass(frozen=True)
class _LaidFit:
    """A number's two fits: the terms' coefficients within the patients and between them, what each leaves over, and the
    products of the terms the two were read from (their lower halves); and the fit within the patients on the terms of
    the time alone (``course``), whatever the labels that move do meanwhile."""

    within: "list[float]"
    course: "list[float]"
    between: "list[float]"
    left_within: float
    left_between: float
    inner: "list[list[float]]"
    outer: "list[list[float]]"


def _laid_blocks(terms: _LaidTerms) -> "tuple[list[int], list[int], int, int]":
    """Where each fixed column's terms by time and each moving label's terms begin among a fit's terms by time, how many
    terms by time there are, and how many of the patient's own stand before them in the fit between the patients."""
    at = 2
    by_time: "list[int]" = []
    own = 2
    for column in terms.owned:
        width = 1 if column.kind == "number" else len(column.levels) - 1
        own += width
        by_time += [at]
        at += width
    moving: "list[int]" = []
    for _name, levels in terms.moving:
        moving += [at]
        at += 2 * (len(levels) - 1)
    return by_time, moving, at, own


def _laid_rows(terms: _LaidTerms, columns: "dict[str, list[str]]", members: "list[list[int]]") -> "_LaidRows | None":
    """The rows of a table (the real one or a twin) as the courses read them; None where it has no column of the time."""
    name = terms.dated or terms.placed
    if name not in columns:
        return None
    read = [None if one is None else float(one) for one in _moments_read(columns[name])] if terms.dated else [
        _number(cell) for cell in columns[name]]
    unit = SECONDS_A_YEAR * terms.spread if terms.dated else terms.spread
    times = [0.0 for _cell in read]
    rows: "list[list[int]]" = []
    for rows_of in members:
        timed = [(typing.cast(float, read[row]), row) for row in rows_of if read[row] is not None]
        first = min(timed)[0] if timed else 0.0
        for moment, row in timed:
            times[row] = (moment - first) / unit
        rows += [[row for _moment, row in sorted(timed)]]
    codes: "list[list[int]]" = []
    for label, levels in terms.moving:
        place = {levels[at]: at for at in range(len(levels))}
        texts = {cell: _bare(cell) for cell in {cell for cell in columns[label]}} if label in columns else {}
        codes += [[place[texts[cell]] if texts[cell] in place else 0 for cell in columns[label]] if label in columns
                  else [0 for _cell in read]]
    return _LaidRows(rows, times, codes, _patient_cells(terms.owned, columns, members),
                     mid_scores([float(len(rows_of)) for rows_of in members]))


def _laid_fits(terms: _LaidTerms, table: _LaidRows, patients: "list[int]", scores: "list[dict[int, float]]") -> "list[_LaidFit | None]":
    """Each number's two fits (`_LaidFit`) over the ``patients`` named, by least squares: a row's value less its patient's
    mean on the terms by time less theirs, and the patients' means, each weighted by its rows, on the patient's own terms
    and the means of the terms by time. ``scores`` holds each number's value on its scale by row. Numbers that stand on
    the same rows share the terms' products. A fixed function of its arguments."""
    by_time, moving, width, own = _laid_blocks(terms)
    alike: "dict[tuple[int, ...], list[int]]" = {}
    listed = [row for patient in patients for row in table.rows[patient]]
    for at in range(len(scores)):
        blank = tuple([row for row in listed if row not in scores[at]])
        if blank not in alike:
            alike[blank] = []
        alike[blank] += [at]
    out: "list[_LaidFit | None]" = [None for _one in scores]
    for blank in sorted(alike):
        chosen = alike[blank]
        missing = {row for row in blank}
        size = own + width
        inner = [[0.0 for _b in range(a + 1)] for a in range(width)]
        outer = [[0.0 for _b in range(a + 1)] for a in range(size)]
        inner_right = [[0.0 for _a in range(width)] for _one in chosen]
        outer_right = [[0.0 for _a in range(size)] for _one in chosen]
        inner_square = [0.0 for _one in chosen]
        outer_square = [0.0 for _one in chosen]
        rows_read = 0
        read_patients = 0
        for patient in patients:
            rows = [row for row in table.rows[patient] if row not in missing] if missing else table.rows[patient]
            if not rows:
                continue
            count = float(len(rows))
            rows_read += len(rows)
            read_patients += 1
            whole = [(0, 1.0), (1, table.many[patient])]
            tilts: "list[tuple[int, float]]" = [(0, 1.0)]
            place = 2
            for at in range(len(terms.owned)):
                values = patient_values(terms.owned[at], table.cells[patient][at])
                for k in range(len(values)):
                    if values[k] != 0.0:
                        whole += [(place + k, values[k])]
                        tilts += [(by_time[at] + k, values[k])]
                place += len(values)
            sums: "dict[int, float]" = {}
            totals = [0.0 for _one in chosen]
            several = len(rows) > 1
            for row in rows:
                line = _laid_line(terms, table, moving, tilts, row)
                for a, value in line:
                    sums[a] = (sums[a] if a in sums else 0.0) + value
                    if several:
                        inner_a = inner[a]
                        for b, other in line:
                            if b <= a:
                                inner_a[b] += value * other
                for k in range(len(chosen)):
                    score = scores[chosen[k]][row]
                    totals[k] += score
                    if several:
                        inner_square[k] += score * score
                        right = inner_right[k]
                        for a, value in line:
                            right[a] += value * score
            means = [(a, sums[a] / count) for a in sorted(sums)]
            if several:
                for a, value in means:
                    inner_a = inner[a]
                    for b, other in means:
                        if b <= a:
                            inner_a[b] -= count * value * other
            whole += [(own + a, value) for a, value in means]
            for a, value in whole:
                outer_a = outer[a]
                for b, other in whole:
                    if b <= a:
                        outer_a[b] += count * value * other
            for k in range(len(chosen)):
                mean = totals[k] / count
                if several:
                    inner_square[k] -= count * mean * mean
                    for a, value in means:
                        inner_right[k][a] -= count * value * mean
                outer_square[k] += count * mean * mean
                for a, value in whole:
                    outer_right[k][a] += count * value * mean
        if rows_read <= read_patients or read_patients < PATIENTS_AT_LEAST:
            continue
        lower_in, lower_out = cholesky(_mirrored(inner), _LAID_RIDGE), cholesky(_mirrored(outer), _LAID_RIDGE)
        first = moving[0] if moving else width
        lower_time = cholesky(_mirrored(inner[:first]), _LAID_RIDGE)
        if lower_in is None or lower_out is None or lower_time is None:
            continue
        for k in range(len(chosen)):
            within, between = _solved(lower_in, inner_right[k]), _solved(lower_out, outer_right[k])
            left_in = inner_square[k] - math.fsum(within[a] * inner_right[k][a] for a in range(width))
            left_out = outer_square[k] - math.fsum(between[a] * outer_right[k][a] for a in range(size))
            out[chosen[k]] = _LaidFit(within, _solved(lower_time, inner_right[k][:first]), between,
                                      max(0.0, left_in) / (rows_read - read_patients), max(0.0, left_out) / rows_read,
                                      inner, outer)
    return out


def _mirrored(half: "list[list[float]]") -> "list[list[float]]":
    """A symmetric matrix from its lower half."""
    return [[half[a][b] if b <= a else half[b][a] for b in range(len(half))] for a in range(len(half))]


def _laid_line(terms: _LaidTerms, table: _LaidRows, moving: "list[int]", tilts: "list[tuple[int, float]]",
               row: int) -> "list[tuple[int, float]]":
    """A row's terms by time that are not nought, each with its place: the time, its square, the time by the patient's own
    terms (``tilts``), and each moving label's level and the time under it."""
    time = table.times[row]
    line = [(at, time * value) for at, value in tilts] + [(1, time * time)]
    for at in range(len(moving)):
        code = table.codes[at][row]
        if code:
            line += [(moving[at] + code - 1, 1.0), (moving[at] + len(terms.moving[at][1]) + code - 2, time)]
    return line


def _dated_label(cells: "list[str]") -> "list[int | None] | None":
    """Every cell's moment where the column reads as a date in any form (`_any_moment`) on 95 filled cells in 100."""
    filled = [cell for cell in cells if not _absent(cell)]
    if any(_any_moment(cell) is None for cell in filled[:20]):
        return None
    moments = _moments_read(cells)
    return moments if sum(1 for moment in moments if moment is not None) >= 0.95 * len(filled) else None


def _clock_label(cells: "list[str]") -> bool:
    """Whether a column's first cells all read as a time of day."""
    from synthtwin import inside_order

    filled = [_bare(cell) for cell in cells if not _absent(cell)][:20]
    return all(inside_order.date_key(f"2000-01-01 {text}") is not None for text in filled)


def _laid_terms(columns: "dict[str, list[str]]", zone: "dict[str, object]", dated: str, labels: "list[str]",
                members: "list[list[int]]") -> "_LaidTerms | None":
    """What the courses of a table are read by (`_LaidTerms`, its time's spread still 1): the date column ``dated``, else
    the zone's position; the patient's fixed columns; and of the ``labels`` that move the levels enough patients hold.
    None without a time."""
    position = typing.cast("dict[str, object]", zone["position"])["column"]
    if not dated and not position:
        return None
    owned: "list[PatientColumn]" = []
    width = 2
    for column in _patient_columns_of(zone):
        terms = 1 if column.kind == "number" else len(column.levels) - 1
        if width + terms <= LAID_TERMS and terms < LAID_LEVELS:
            owned += [column]
            width += terms
    moving: "list[tuple[str, tuple[str, ...]]]" = []
    for name in labels:
        held: "dict[str, int]" = {}
        texts = {cell: _bare(cell) for cell in {cell for cell in columns[name]}}
        if len(texts) > LAID_TEXTS:
            continue
        for rows_of in members:
            for text in sorted({texts[columns[name][row]] for row in rows_of}):
                held[text] = (held[text] if text in held else 0) + 1
        levels = [text for _many, text in sorted((-held[text], text) for text in held if held[text] >= LAID_PATIENTS)][:LAID_LEVELS]
        if len(levels) >= 2 and width + 2 * (len(levels) - 1) <= LAID_TERMS:
            moving += [(name, tuple(levels))]
            width += 2 * (len(levels) - 1)
    return _LaidTerms(dated, "" if dated else _text(position), 1.0, owned, moving)


def _settles(first: "list[str]", second: "list[str]", rows: "list[int]") -> bool:
    """Whether a column's cell says what another holds on its row: over the ``rows`` whose cell of the first comes on five
    rows or more, the second's commonest cell beside it leaves at most `LAID_TIED` of what its commonest cell over all
    those rows leaves. Where such rows are fewer than half, the first is too fine to tell. A few rows are read before all."""
    for read in (rows[:3000], rows) if len(rows) > 6000 else (rows,):
        beside: "dict[str, dict[str, int]]" = {}
        for row in read:
            cell = first[row]
            if cell not in beside:
                beside[cell] = {}
            held = beside[cell]
            held[second[row]] = (held[second[row]] if second[row] in held else 0) + 1
        filled = 0
        counted = 0
        missed = 0
        over: "dict[str, int]" = {}
        for cell in beside:
            if _absent(cell):
                continue
            many = sum(beside[cell][other] for other in beside[cell])
            filled += many
            if many < 5:
                continue
            counted += many
            missed += many - max(beside[cell][other] for other in beside[cell])
            for other in beside[cell]:
                over[other] = (over[other] if other in over else 0) + beside[cell][other]
        if 2 * counted < filled or not counted:
            return False
        if missed > (LAID_TIED if len(read) == len(rows) else 2 * LAID_TIED) * (counted - max(over[other] for other in over)):
            return False
        if counted == max(over[other] for other in over):
            return False
    return True


def _in_line(first: "list[list[float | None]]", second: "list[float | None]") -> bool:
    """Whether a number is worked out from the numbers of a cell (``first``, one list for each) in a straight line: a weight
    in grams and in pounds, a mean pressure or a pulse pressure beside `120/80`. On the rows holding all of them, nine in
    ten of those holding any, the line leaves `LAID_STEP` or less of the number's spread. A few rows are read before all."""
    for read, most in ((300, 4.0 * LAID_STEP), (len(second), LAID_STEP)):
        held: "list[list[float]]" = []
        some = 0
        for row in range(min(read, len(second))):
            values = [value for value in [*[each[row] for each in first], second[row]] if value is not None]
            some += 1 if values else 0
            if len(values) == len(first) + 1:
                held += [values]
        if len(held) < PATIENTS_AT_LEAST or 10 * len(held) < 9 * some:
            return False
        means = [math.fsum(values[at] for values in held) / len(held) for at in range(len(first) + 1)]
        products = [[math.fsum((values[a] - means[a]) * (values[b] - means[b]) for values in held) for b in range(len(first) + 1)]
                    for a in range(len(first) + 1)]
        lower = cholesky([line[:-1] for line in products[:-1]], _LAID_RIDGE)
        if lower is None or products[-1][-1] <= 0.0:
            return False
        line = _solved(lower, [each[-1] for each in products[:-1]])
        left = products[-1][-1] - math.fsum(line[at] * products[at][-1] for at in range(len(first)))
        if left > most * products[-1][-1]:
            return False
    return True


def _in_line_inside(first: "list[list[str]]", second: "list[str]", sample: "list[list[int]]") -> bool:
    """Whether the straight line of `_in_line` tells how the number moves INSIDE the patients of the ``sample`` too: it leaves
    `LAID_TIED` of that or less, or the number does not move there. A weight before a session and the one after it are one
    number from patient to patient, and inside a patient two: what was taken off is all that parts them."""
    size = len(first) + 1
    products = [[0.0 for _b in range(size)] for _a in range(size)]
    seen: "dict[str, float | None]" = {}
    for rows_of in sample:
        held: "list[list[float]]" = []
        for row in rows_of:
            values: "list[float]" = []
            for cells in [*first, second]:
                cell = cells[row]
                if cell not in seen:
                    seen[cell] = _number(cell)
                value = seen[cell]
                if value is not None:
                    values += [value]
            if len(values) == size:
                held += [values]
        if len(held) < 2:
            continue
        means = [math.fsum(values[a] for values in held) / len(held) for a in range(size)]
        for values in held:
            for a in range(size):
                for b in range(size):
                    products[a][b] += (values[a] - means[a]) * (values[b] - means[b])
    if products[-1][-1] <= 0.0:
        return True
    lower = cholesky([line[:-1] for line in products[:-1]], 1e-9)
    if lower is None:
        return False
    line = _solved(lower, [each[-1] for each in products[:-1]])
    left = products[-1][-1] - math.fsum(line[at] * products[at][-1] for at in range(size - 1))
    return left <= LAID_TIED * products[-1][-1]


def _told(numbers: "list[list[float | None]]", label: "list[str]") -> bool:
    """Whether the numbers of a cell (``numbers``, one list for each) say a label of few levels (a mark of a high pressure,
    a class of it): the rows, cut in two again and again where a value parts the levels the most, `LAID_CUTS` cuts at most,
    leave `LAID_TIED` or less of what the label's commonest level over them all leaves. A few rows are read before all.
    Fewer than `PATIENTS_AT_LEAST` rows with the numbers say nothing, nor do cuts that set right fewer than three rows each:
    as many can part a handful of rows by chance."""
    codes: "dict[str, int]" = {}
    held: "list[tuple[list[float], int]]" = []
    for row in range(len(label)):
        values = [value for value in [read[row] for read in numbers] if value is not None]
        if len(values) == len(numbers):
            if label[row] not in codes:
                codes[label[row]] = len(codes)
                if len(codes) > LAID_LEVELS:
                    return False
            held += [(values, codes[label[row]])]
    if len(codes) < 2 or len(held) < PATIENTS_AT_LEAST:
        return False
    for read, tied in ((held[::6], 2.0 * LAID_TIED), (held, LAID_TIED)) if len(held) > 3000 else ((held, LAID_TIED),):
        whole = _cut_most(read, len(codes))
        leaves = [whole]
        missed = most = whole.missed
        # ...a label the first cut hardly parts is told by none.
        if not most or whole.gain < 0.1 * whole.mixed:
            return False
        for _cut in range(LAID_CUTS):
            _gain, place = max((leaves[at].gain, -at) for at in range(len(leaves)))
            leaf = leaves[-place]
            if missed <= tied * most or not leaf.high:
                break
            low, high = _cut_most(leaf.low, len(codes)), _cut_most(leaf.high, len(codes))
            missed += low.missed + high.missed - leaf.missed
            leaves[-place] = low
            leaves += [high]
        if missed > tied * most or most - missed < 3 * (len(leaves) - 1):
            return False
    return True


@dataclasses.dataclass(frozen=True)
class _Leaf:
    """Some rows of a number's values and a label's level, and the cut of them that parts the levels the most: its two
    sides (none where nothing parts them), what it gains of how mixed the levels are, and the rows off their commonest."""

    low: "list[tuple[list[float], int]]"
    high: "list[tuple[list[float], int]]"
    gain: float
    mixed: float
    missed: int


def _cut_most(held: "list[tuple[list[float], int]]", levels: int) -> _Leaf:
    """The cut of the rows ``held`` by one of their numbers that parts the label's levels the most (`_Leaf`)."""
    total = [0 for _level in range(levels)]
    for _values, level in held:
        total[level] += 1
    whole = sum(many * many for many in total) / len(held)
    best, side, place = 0.0, 0, len(held)
    for number in range(len(held[0][0])):
        order = sorted((values[number], level) for values, level in held)
        low, high = [0 for _level in total], [many for many in total]
        below, above = 0, sum(many * many for many in total)
        for at in range(len(order) - 1):
            level = order[at][1]
            below += 2 * low[level] + 1
            above -= 2 * high[level] - 1
            low[level] += 1
            high[level] -= 1
            if order[at + 1][0] != order[at][0]:
                gain = below / (at + 1) + above / (len(order) - at - 1) - whole
                if gain > best:
                    best, side, place = gain, number, at + 1
    ordered = sorted((values[side], at) for at, (values, _level) in enumerate(held))
    return _Leaf([held[at] for _value, at in ordered[:place]], [held[at] for _value, at in ordered[place:]], best,
                 len(held) - whole, len(held) - max(total))


def _typed(numbers: "dict[str, list[list[float | None]]]", labels: "dict[str, list[str]]") -> "dict[str, list[str]]":
    """For each of the ``labels`` (its cells), the columns of ``numbers`` (on the same rows) one of whose numbers it types:
    its levels, of ten rows or more in the mean, say `LAID_TYPED` of how the number is spread, by the numbers' places. A
    row where the label is blank is not read."""
    out: "dict[str, list[str]]" = {label: [] for label in labels}
    for name in numbers:
        for read in numbers[name]:
            held = [(value, row) for row, value in enumerate(read) if value is not None]
            scores = mid_scores([value for value, _row in held])
            for label in labels:
                many: "dict[str, int]" = {}
                total: "dict[str, float]" = {}
                texts = labels[label]
                square = 0.0
                for at in range(len(held)):
                    text = texts[held[at][1]]
                    if text not in many:
                        many[text], total[text] = 0, 0.0
                    many[text] += 1
                    total[text] += scores[at]
                    square += 0.0 if _absent(text) else scores[at] * scores[at]
                levels = [text for text in many if not _absent(text)]
                rows = sum(many[text] for text in levels)
                if rows < PATIENTS_AT_LEAST or 10 * len(levels) > rows or name in out[label]:
                    continue
                mean = math.fsum(total[text] for text in levels) / rows
                gaps = [(many[text], total[text] / many[text] - mean) for text in levels]
                between = math.fsum(count * gap * gap for count, gap in gaps)
                if between >= LAID_TYPED * (square - rows * mean * mean) > 0.0:
                    out[label] += [name]
    return out


def _laid_leaders(columns: "dict[str, list[str]]", numbers: "dict[str, list[list[str]]]", labels: "list[str]",
                  others: "list[str]", key: str, rows: "list[int]", sample: "list[list[int]]"
                  ) -> "tuple[dict[str, list[str]], list[list[object]]]":
    """The columns of ``numbers`` (each with the numbers of its cells) a course is laid on, each with the columns that go
    with it because its cell says theirs (`_settles`, `_told`; `_in_line`, and inside the patients of the ``sample`` too,
    `_in_line_inside`): the same number in another unit, the first
    number of a pressure written once more, a mark of its high values; and what hangs on such marks among the ``others``
    (`_laid_hanging`). A number a label says (a code beside its name) or types (`_typed`) is none: it stays, and what goes
    with it. None at all where the table's ``key``, no mark of a cell of several numbers, types half of the columns or
    more."""
    names = [name for name in numbers]
    fine = [name for _many, _place, name in sorted((-len({columns[names[at]][row] for row in rows}), at, names[at])
                                                   for at in range(len(names)))]
    few = rows[::max(1, len(rows) // LAID_READ)]
    read = {name: [[_number(cells[row]) for row in few] for cells in numbers[name]] for name in names}
    valued: "list[str]" = []
    if key in labels and not any(len(read[name]) > 1 and _told(read[name], [columns[key][row] for row in few]) for name in names):
        # ...a number the key says to the cell (its own code) is none of its values.
        single = {name: read[name] for name in names if len(read[name]) == 1 and not _settles(columns[key], columns[name], rows)}
        valued = _typed(single, {key: [columns[key][row] for row in few]})[key]
        if 2 * len(valued) >= len(single) + sum(1 for name in names if len(read[name]) > 1):
            return {}, []
    leaders: "dict[str, list[str]]" = {}
    for name in fine:
        found = [leader for leader in leaders if _settles(columns[leader], columns[name], rows)
                 or (len(read[name]) == 1 and _in_line(read[leader], read[name][0])
                     and _in_line_inside(numbers[leader], numbers[name][0], sample))]
        if found:
            leaders[found[0]] += [name]
        else:
            leaders[name] = []
    named = [name for name in leaders if any(_settles(columns[label], columns[one], rows)
                                             for label in labels for one in [name, *leaders[name]])]
    out = {name: leaders[name] for name in leaders
           if name not in named and not any(one in valued for one in [name, *leaders[name]])}
    # ...a label a number says goes with it, and so does its code.
    for label in labels + [one for name in named for one in [name, *leaders[name]]]:
        texts = [columns[label][row] for row in few]
        found = [leader for leader in out if _told(read[leader], texts)]
        if found:
            out[found[0]] += [label]
    hanging = _laid_hanging(columns, out, labels, others, rows)
    going = [name for name in out for name in out[name]] + [
        one for _label, listed in typing.cast("list[tuple[str, list[str]]]", hanging) for one in listed]
    typed = _typed({name: read[name] for name in out},
                   {label: [columns[label][row] for row in few] for label in labels if label not in going})
    out = {name: out[name] for name in out if not any(name in typed[label] for label in typed)}
    beside = [name for leader in out for name in out[leader]]
    return out, [each for each in hanging if each[0] in beside]


def _laid_hanging(columns: "dict[str, list[str]]", leaders: "dict[str, list[str]]", labels: "list[str]", others: "list[str]",
                  rows: "list[int]") -> "list[list[object]]":
    """Each of the ``labels`` that goes with a number and decides, by its cell, which cells of other columns are blank
    (a treatment named where the pressure is marked high), with those of the ``others`` it does and the ones whose blanks
    these decide in turn."""
    if not any(label in labels for leader in leaders for label in leaders[leader]):
        return []
    marks: "dict[str, list[str]]" = {}
    for name in others:
        blank = ["" if _absent(columns[name][row]) else "1" for row in rows]
        if 0 < sum(1 for mark in blank if mark) < len(blank):
            marks[name] = blank
    places = list(range(len(rows)))
    out: "list[list[object]]" = []
    for leader in leaders:
        for label in leaders[leader]:
            if label not in labels:
                continue
            going = [label]
            for one in going:
                texts = [columns[one][row] for row in rows]
                going += [name for name in marks if name != leader and name not in leaders[leader] and name not in going
                          and _settles(texts, marks[name], places)]
            if len(going) > 1:
                out += [[label, going[1:]]]
    return out


# A NUMBER THAT FOLLOWS OTHERS ON ITS ROW (plan P4-D714). A body mass index is its weight over the square of how tall the
# patient is, another line for every patient; a filtration rate is a curve of the creatinine; a ratio is the quotient of two
# numbers. Moved each to a course of its own, such numbers part from one another on the row. So a number that follows others
# is not moved by its own fits: they are moved, and it goes where the tie between them says (`_tie_scores`), its own cells
# dealt by that order. A tie is read INSIDE the patients, so what stands once a patient (how tall, how old) needs no naming:
# it is the patient's own level.
def _tie_values(cells: "list[str]", scale: str) -> "list[float | None]":
    """Every cell's number on a tie's scale, each different cell read once; None where it holds none, or none above nought
    for its logarithm."""
    seen: "dict[str, float | None]" = {}
    out: "list[float | None]" = []
    for cell in cells:
        if cell not in seen:
            value = _number(cell)
            if value is not None and scale == LAID_LOG:
                value = chain_walk.natural_log(value) if value > 0.0 else None
            seen[cell] = value
        out += [seen[cell]]
    return out


def _shared(held: "dict[str, list[float]]", found: "dict[tuple[str, str], float]", one: str, other: str) -> float:
    """The sum of the products of two numbers' values less their patients' means (``held``), each pair made once (``found``)."""
    pair = (one, other) if one <= other else (other, one)
    if pair not in found:
        first, second = held[pair[0]], held[pair[1]]
        found[pair] = math.fsum(first[at] * second[at] for at in range(len(first)))
    return found[pair]


def _left_by(held: "dict[str, list[float]]", found: "dict[tuple[str, str], float]", name: str, others: "list[str]") -> float:
    """The share of how a number moves inside the patients that a line of the ``others`` leaves."""
    whole = _shared(held, found, name, name)
    lower = cholesky([[_shared(held, found, a, b) for b in others] for a in others], 1e-9)
    if lower is None or whole <= 0.0:
        return 1.0
    right = [_shared(held, found, name, one) for one in others]
    line = _solved(lower, right)
    return 1.0 - math.fsum(line[at] * right[at] for at in range(len(others))) / whole


def _carried(held: "dict[str, list[float]]", found: "dict[tuple[str, str], float]", wide: "dict[str, float]", name: str,
             others: "list[str]") -> float:
    """How far the numbers a tie follows are spread over all rows (``wide``, squares), each by its slope inside the patients,
    beside the number itself: what an error of theirs comes to in it."""
    lower = cholesky([[_shared(held, found, a, b) for b in others] for a in others], 1e-9)
    if lower is None or wide[name] <= 0.0:
        return 0.0
    line = _solved(lower, [_shared(held, found, name, one) for one in others])
    return math.fsum(line[at] * line[at] * wide[others[at]] for at in range(len(others))) / wide[name]


def _followed(held: "dict[str, list[float]]", found: "dict[tuple[str, str], float]", name: str,
              others: "list[str]") -> "tuple[list[str], float]":
    """The `LAID_FOLLOWED` of the ``others`` or fewer whose line leaves the least of how a number moves inside the patients, each
    taken for what it leaves with those before it, and the share they leave: as few as leave no more than twice what all of
    them do."""
    chosen: "list[str]" = []
    lefts: "list[float]" = []
    for _step in range(LAID_FOLLOWED):
        each = [(_left_by(held, found, name, chosen + [others[at]]), at) for at in range(len(others))
                if others[at] in held and others[at] not in chosen]
        if not each:
            break
        left, place = min(each)
        chosen += [others[place]]
        lefts += [left]
    if not lefts:
        return [], 1.0
    few = min(at for at in range(len(lefts)) if lefts[at] <= max(2.0 * lefts[-1], 0.1 * LAID_TIED))
    return chosen[: few + 1], lefts[few]


def _tie_cuts(read: "list[float | None]") -> "list[float]":
    """The `LAID_BENDS` values that part a number's rows in even shares, each once: where a tie on it may bend."""
    held = sorted(value for value in read if value is not None)
    cuts = {held[len(held) * (at + 1) // (LAID_BENDS + 1)] for at in range(LAID_BENDS)} if held else set()
    return sorted(cut for cut in cuts if held[0] < cut < held[-1])


def _tie_written(read: "list[float | None]") -> float:
    """What writing a number in steps adds to the square of its spread: a twelfth of the square of the usual step from one of
    its values to the next."""
    held = [value for value in read if value is not None]
    each = sorted({value for value in held})
    if len(each) < 2:
        return 0.0
    step = {each[at]: (each[min(at + 1, len(each) - 1)] - each[max(at - 1, 0)]) / (min(at + 1, len(each) - 1) - max(at - 1, 0))
            for at in range(len(each))}
    usual = sorted(step[value] for value in held)[len(held) // 2]
    return usual * usual / 12.0


def _tie_fitted(values: "dict[str, list[float | None]]", name: str, others: "list[str]", spans: "list[tuple[int, int]]",
                cuts: "list[list[float]]") -> "tuple[float, dict[str, object]] | None":
    """A number's line on ``others``, bent at each one's ``cuts``, by least squares inside the patients, on the rows that hold
    them all: the share it leaves and the tie as the zone holds it, with what is left beyond what writing the number in steps
    leaves by itself (it is written so again), and how far the patients' levels beside the tie are spread (`_levels_spread`),
    None where they are spread wider than the patients' own means: such a tie holds inside the patients alone. None on fewer
    than `PATIENTS_AT_LEAST` patients."""
    every = [name, *others]
    rows = [[at for at in range(start, end) if all(values[one][at] is not None for one in every)] for start, end in spans]
    rows = [rows_of for rows_of in rows if len(rows_of) > 1]
    many = sum(len(rows_of) for rows_of in rows)
    terms = [(k, cut) for k in range(len(others)) for cut in [None, *cuts[k]]]
    width = len(terms)
    if len(rows) < PATIENTS_AT_LEAST or many - len(rows) <= 10 * width:
        return None
    inner = [[0.0 for _b in range(width + 1)] for _a in range(width + 1)]
    centres: "list[list[float]]" = []
    for rows_of in rows:
        lines: "list[list[float]]" = []
        for at in rows_of:
            held = [typing.cast(float, values[one][at]) for one in others]
            lines += [[held[k] if cut is None else max(0.0, held[k] - cut) for k, cut in terms]
                      + [typing.cast(float, values[name][at])]]
        means = [math.fsum(line[a] for line in lines) / len(lines) for a in range(width + 1)]
        centres += [means]
        for line in lines:
            less = [line[a] - means[a] for a in range(width + 1)]
            for a in range(width + 1):
                for b in range(a + 1):
                    inner[a][b] += less[a] * less[b]
    whole = inner[width][width]
    lower = cholesky(_mirrored([inner[a][: a + 1] for a in range(width)]), 1e-9)
    if lower is None or whole <= 0.0:
        return None
    slopes = _solved(lower, inner[width][:width])
    left = max(0.0, whole - math.fsum(slopes[a] * inner[width][a] for a in range(width)))
    counts = [len(rows_of) for rows_of in rows]
    between = _levels_spread([means[width] - math.fsum(slopes[a] * means[a] for a in range(width)) for means in centres], counts)
    return left / whole, {"column": name, "left": max(0.0, left / (many - len(rows) - width) - _tie_written(values[name])),
                          "between": between if between < _levels_spread([means[width] for means in centres], counts) else None,
                          "by": [[others[k], [[cut, slopes[at]] for at, (one, cut) in enumerate(terms) if one == k]]
                                 for k in range(len(others))]}


def _levels_spread(levels: "list[float]", counts: "list[int]") -> float:
    """How far the patients' ``levels``, each on its ``counts`` rows, are spread over the rows, in squares."""
    centre = math.fsum(level * count for level, count in zip(levels, counts, strict=True)) / sum(counts)
    return math.fsum((level - centre) * (level - centre) * count for level, count in zip(levels, counts, strict=True)) / sum(counts)


def _ties_read(columns: "dict[str, list[str]]", split: "dict[str, list[list[str]]]", leaders: "dict[str, list[str]]",
               staying: "list[str]", sample: "list[list[int]]") -> "list[dict[str, object]]":
    """The numbers of ``leaders`` that follow others on their row (`LAID_FOLLOWED`), each with what it follows and how, in
    the order they are to be moved. What a number may follow: the numbers of a cell of several, the ones that stay on their
    rows (``staying``, or one value held by `ATOM_SHARE` of the rows), then the rest from the one of most values on, for what
    is written more finely says what is written less so. Read on the ``sample``'s patients of two rows or more."""
    from synthtwin import inside_relations

    listed = [rows_of for rows_of in sample if len(rows_of) > 1]
    flat = [row for rows_of in listed for row in rows_of]
    spans: "list[tuple[int, int]]" = []
    for rows_of in listed:
        start = spans[-1][1] if spans else 0
        spans += [(start, start + len(rows_of))]
    cells = {inside_relations.part_name(name, at): [split[name][at][row] for row in flat]
             for name in split for at in range(len(split[name]))}
    earlier = [part for part in cells]
    free = [name for name in leaders if name not in split]
    stay = staying + [name for name in free if _with_an_atom(columns[name])]
    for name in stay + free:
        cells[name] = [columns[name][row] for row in flat]
    earlier += stay
    values: "dict[str, dict[str, list[float | None]]]" = {scale: {} for scale in (SCALE_LINEAR, LAID_LOG)}
    held: "dict[str, dict[str, list[float]]]" = {scale: {} for scale in values}
    wide: "dict[str, dict[str, float]]" = {scale: {} for scale in values}
    for scale in values:
        for name in cells:
            read = _tie_values(cells[name], scale)
            if scale == LAID_LOG and any(read[at] is None and values[SCALE_LINEAR][name][at] is not None for at in range(len(read))):
                continue
            values[scale][name] = read
            spread = _spread([value for value in read if value is not None])
            wide[scale][name] = spread * spread
            less: "list[float]" = []
            for start, end in spans:
                some = [value for value in read[start:end] if value is not None]
                mean = math.fsum(some) / len(some) if some else 0.0
                less += [0.0 if value is None else value - mean for value in read[start:end]]
            held[scale][name] = less
    shared: "dict[str, dict[tuple[str, str], float]]" = {scale: {} for scale in values}
    # ...a number made of several others, a quotient of two, varies more than each of them that could be made of the rest: it
    # comes after them all.
    free = [name for name in free if name not in stay]
    made: "list[str]" = []
    for name in free:
        for scale in values:
            if name in held[scale] and name not in made:
                others, left = _followed(held[scale], shared[scale], name, [one for one in earlier + free if one != name])
                if (len(others) > 1 and left <= LAID_TIED
                        and _carried(held[scale], shared[scale], wide[scale], name, others) <= LAID_CARRIED
                        and all(_shared(held[scale], shared[scale], name, name) > _shared(held[scale], shared[scale], one, one)
                                or _carried(held[scale], shared[scale], wide[scale], one,
                                            [name, *[each for each in others if each != one]]) > LAID_CARRIED for one in others)):
                    made += [name]
    out: "list[dict[str, object]]" = []
    for _made, _many, _place, name in sorted((free[at] in made, -len({cell for cell in cells[free[at]]}), at, free[at])
                                             for at in range(len(free))):
        best: "tuple[float, dict[str, object]] | None" = None
        for scale in values:
            if name not in held[scale]:
                continue
            others, left = _followed(held[scale], shared[scale], name, earlier)
            if left > 3.0 * LAID_TIED or _carried(held[scale], shared[scale], wide[scale], name, others) > LAID_CARRIED:
                continue
            line = _tie_fitted(values[scale], name, others, spans, [[] for _one in others])
            # ...a line that leaves next to nothing needs no bend.
            bent = _tie_fitted(values[scale], name, others, spans, [_tie_cuts(values[scale][one]) for one in others]
                               ) if line is not None and line[0] > 0.1 * LAID_TIED else None
            for one in (line, bent if line is not None and bent is not None and bent[0] < 0.8 * line[0] else None):
                if one is not None and one[0] <= LAID_TIED and (best is None or one[0] < best[0]):
                    best = (one[0], {**one[1], "scale": scale})
        if best is not None:
            out += [best[1]]
        earlier += [name]
    return out


def _laid_read(columns: "dict[str, list[str]]", zone: "dict[str, object]", key: str, bundle: "list[str]", numbers: "list[str]",
               binaries: "list[str]", members: "list[list[int]]") -> "dict[str, object] | None":
    """The courses of a table that holds a column of joined numbers, as the zone holds them (`LAID`): None for any other
    table, for one without a time, for one whose ``key`` types half of its numbers or more, and where no number has a fit."""
    from synthtwin import inside_relations

    keying = [name for name in bundle if name not in numbers and name not in binaries
              and len({_bare(cell) for cell in {cell for cell in columns[name]}} - {""}) >= 3]
    forms: "dict[str, tuple[str, int]]" = {}
    for name in keying:
        form = _joined_form(columns[name])
        if form is not None:
            forms[name] = form
    if not forms:
        return None
    dated = _text(typing.cast("dict[str, object]", zone["order"])["anchor"])
    most = -1 if dated else 0
    labels = [name for name in binaries]
    for name in keying:
        moments = _dated_label(columns[name]) if name not in forms else None
        if moments is not None:
            changing = sum(1 for rows_of in members if len({moments[row] for row in rows_of} - {None}) > 1)
            if 0 <= most < changing:
                most, dated = changing, name
        elif name not in forms and not _clock_label(columns[name]):
            labels += [name]
    terms = _laid_terms(columns, zone, dated, [], members)
    table = _laid_rows(terms, columns, members) if terms is not None else None
    if table is None or not _holds_a_course(table.rows, [int(time * SECONDS_A_YEAR) for time in table.times]):
        return None
    sample = _fit_sample(table.rows, LAID_ROWS)
    patients = [patient for patient in range(len(sample)) if sample[patient]]
    listed = [row for patient in patients for row in table.rows[patient]]
    split = {name: inside_relations.part_cells(columns[name], forms[name][0], forms[name][1]) for name in forms}
    leaders, hanging = _laid_leaders(
        columns, {**split, **{name: [columns[name]] for name in numbers}}, labels, [name for name in bundle] + [
            name for name in typing.cast("list[str]", typing.cast("dict[str, object]", zone["order"])["dates"])], key, listed,
        _fit_sample(table.rows, LAID_READ))
    if not leaders:
        return None
    # ...what follows other numbers on its row is moved as they are.
    along = [name for leader in leaders for name in leaders[leader]]
    ties = _ties_read(columns, {name: split[name] for name in split if name in leaders}, leaders,
                      [name for name in numbers if name not in leaders and name not in along], _fit_sample(table.rows, LAID_READ))
    # ...no term by what goes with a number: it says what the number does, not what moves it.
    following = [name for leader in leaders for name in leaders[leader]] + [
        one for _label, each in typing.cast("list[tuple[str, list[str]]]", hanging) for one in each]
    terms = _laid_terms(columns, zone, dated, [name for name in labels if name not in following], members)
    table = _laid_rows(terms, columns, members) if terms is not None else None
    if terms is None or table is None:
        return None
    spread = _spread([table.times[row] for row in listed]) or 1.0
    terms = dataclasses.replace(terms, spread=spread)
    table = dataclasses.replace(table, times=[time / spread for time in table.times])
    entries: "list[dict[str, object]]" = []
    scores: "list[dict[int, float]]" = []
    read: "list[tuple[str, list[str]]]" = []
    for name in leaders:
        if name in forms:
            read += [(inside_relations.part_name(name, at), split[name][at]) for at in range(len(split[name]))]
        else:
            read += [(name, columns[name])]
    for name, cells in read:
        held = [value for value in [_number(cell) for cell in cells] if value is not None]
        if len({value for value in held}) < 3:
            continue
        entry: "dict[str, object]" = {"column": name, "scale": SCALE_LINEAR if abs(_skew(held)) < LAID_SKEW else SCALE_NORMAL,
                                      "centre": _mean(held), "spread": max(_spread(held), 1e-12)}
        entries += [entry]
        scores += [_laid_scores(_laid_scale(entry, cells), cells, listed)]
    fits = _laid_fits(terms, table, patients, scores)
    kept: "list[dict[str, object]]" = []
    for at in range(len(entries)):
        fit = fits[at]
        if fit is not None:
            kept += [{**entries[at], "within": fit.within, "course": fit.course, "between": fit.between,
                      "left_within": fit.left_within, "left_between": fit.left_between}]
    if not kept:
        return None
    return {"pairs": [[name, forms[name][0], forms[name][1]] for name in forms], "dated": terms.dated,
            "placed": terms.placed, "spread": terms.spread,
            "owned": [{"column": one.column, "kind": one.kind, "levels": list(one.levels), "centre": one.centre,
                       "spread": one.spread} for one in terms.owned],
            "moving": [[name, list(levels)] for name, levels in terms.moving], "numbers": kept,
            "beside": [[leader, leaders[leader]] for leader in leaders if leaders[leader]], "hanging": hanging, "ties": ties}


def _laid_scale(entry: "dict[str, object]", cells: "list[str]") -> "dict[str, float]":
    """Each different cell that holds a number, with its value on the entry's scale: standardized by the table's centre and
    spread, or the normal score of its middle place among the column's own numbers. A fixed function of its arguments."""
    held: "dict[str, int]" = {}
    for cell in cells:
        held[cell] = (held[cell] if cell in held else 0) + 1
    numbers = [(value, cell) for value, cell in ((_number(cell), cell) for cell in held) if value is not None]
    if entry["scale"] == SCALE_LINEAR:
        centre, spread = (float(typing.cast(float, entry[key])) for key in ("centre", "spread"))
        return {cell: (value - centre) / spread for value, cell in numbers}
    total = sum(held[cell] for _value, cell in numbers)
    out: "dict[str, float]" = {}
    alike: "list[str]" = []
    under = 0
    numbers = sorted(numbers)
    for at in range(len(numbers)):
        alike += [numbers[at][1]]
        if at + 1 == len(numbers) or numbers[at + 1][0] != numbers[at][0]:
            many = sum(held[cell] for cell in alike)
            score = chain_walk.normal_score((under + 0.5 * many) / total)
            for cell in alike:
                out[cell] = score
            under += many
            alike = []
    return out


def _laid_scores(scale: "dict[str, float]", cells: "list[str]", rows: "list[int]") -> "dict[int, float]":
    """The ``rows`` that hold a number, each with its value on its scale (`_laid_scale`)."""
    return {row: scale[cells[row]] for row in rows if cells[row] in scale}


def zone_by_role(zone: "dict[str, object]", zones: "dict[str, object]") -> "dict[str, object]":
    """The zone as a record keeps it: its courses to lay (`LAID`) only where the record's relations zone, among ``zones``,
    holds each column read number by number as joined numbers, by the same mark and count, as the description read it;
    a number the zone took for the table's key is then none."""
    from synthtwin import inside_relations

    if LAID not in zone:
        return zone
    laid = zone[LAID]
    relations = zones[inside_relations.ZONE] if inside_relations.ZONE in zones else None
    listed = relations["columns"] if isinstance(relations, dict) and "columns" in relations else None
    held = [[entry["name"], entry["separator"], entry["of"]] for entry in listed
            if isinstance(entry, dict) and "kind" in entry and entry["kind"] == inside_relations.PAIR
            ] if isinstance(listed, list) else []
    kept = isinstance(laid, dict) and all(one in held for one in typing.cast("list[object]", laid["pairs"]))
    return {key: zone[key] for key in zone if key not in (("key", "keys", "bundle") if kept else (LAID,))}


@dataclasses.dataclass(frozen=True)
class _Tie:
    """What a number follows on its row (`_ties_read`): the scale the tie is read on, each number it follows with its slopes
    (the first for all its values, each other one more from its cut on), what the tie leaves over inside a patient, and
    between the patients: None where it holds inside them alone."""

    scale: str
    by: "list[tuple[str, list[tuple[float | None, float]]]]"
    left: float
    between: "float | None"


@dataclasses.dataclass(frozen=True)
class _Laid:
    """A zone's courses to lay, read: what they are read by, each number's entry, each column of joined numbers with its mark
    and its numbers' names, the columns that go with a number, those whose blanks such a column decides, and the numbers that
    follow others on their row, in the order they are moved."""

    terms: _LaidTerms
    numbers: "list[dict[str, object]]"
    pairs: "dict[str, tuple[str, list[str]]]"
    beside: "dict[str, list[str]]"
    hanging: "dict[str, list[str]]"
    ties: "dict[str, _Tie]"


def _laid_of(zone: "dict[str, object]") -> "_Laid | None":
    """A zone's courses to lay (`_Laid`); None in a zone without them."""
    from synthtwin import inside_relations

    laid = zone[LAID] if LAID in zone else None
    if not isinstance(laid, dict):
        return None
    moving = [(_text(name), tuple(_text(level) for level in levels))
              for name, levels in typing.cast("list[list[typing.Any]]", laid["moving"])]
    terms = _LaidTerms(_text(laid["dated"]), _text(laid["placed"]), float(typing.cast(float, laid["spread"])),
                       _patient_columns_of({"patient_columns": laid["owned"]}), moving)
    beside, hanging = ({_text(name): [_text(one) for one in others]
                        for name, others in typing.cast("list[list[typing.Any]]", laid[key])} for key in ("beside", "hanging"))
    return _Laid(terms, typing.cast("list[dict[str, object]]", laid["numbers"]),
                 {_text(name): (_text(mark), [inside_relations.part_name(_text(name), at) for at in range(int(count))])
                  for name, mark, count in typing.cast("list[list[typing.Any]]", laid["pairs"])},
                 beside, hanging,
                 {_text(tie["column"]): _Tie(_text(tie["scale"]), [
                     (_text(name), [(None if cut is None else float(cut), float(slope)) for cut, slope in slopes])
                     for name, slopes in tie["by"]], float(tie["left"]), None if tie["between"] is None else float(tie["between"]))
                  for tie in typing.cast("list[dict[str, typing.Any]]", laid["ties"] if "ties" in laid else [])})


def _laid_columns(zone: "dict[str, object]") -> "list[str]":
    """The columns of the twin a zone's courses to lay read or write."""
    found = _laid_of(zone)
    if found is None:
        return []
    parts = {part for name in found.pairs for part in found.pairs[name][1]}
    return ([found.terms.dated or found.terms.placed] + [column.column for column in found.terms.owned]
            + [name for name, _levels in found.terms.moving] + [name for name in found.pairs]
            + [_text(entry["column"]) for entry in found.numbers if entry["column"] not in parts]
            + [one for name in found.ties for one, _slopes in found.ties[name].by if one not in parts]
            + [name for listed in (found.beside, found.hanging) for leader in listed for name in listed[leader]])


def _courses_laid(zone: "dict[str, object]", work: "dict[str, list[str]]", members: "list[list[int]]", seed: int,
                  held: "frozenset[str]" = frozenset()) -> None:
    """A twin's repeated numbers moved to the courses its zone holds (`LAID`), each column's own cells dealt again: see
    the section's text. A column the twin lacks, one ``held`` names (or a column that goes with it), one a value of which
    holds `ATOM_SHARE` of its rows and one no fit can be made for stays as it stands. The numbers whose mark decides the
    blanks of other columns first, one after another, so that these stand on their rows when their own turn comes; and a
    number that follows others on its row (`_ties_read`) last, moved as they were. One that must stay keeps what it follows.
    A fixed function of its arguments."""
    laid = _laid_of(zone)
    table = _laid_rows(laid.terms, work, members) if laid is not None else None
    if laid is None or table is None:
        return
    order = typing.cast("dict[str, object]", zone["order"])
    still = held | {laid.terms.dated, laid.terms.placed, *(_text(name) for name in typing.cast("list[object]", order["dates"]))}
    free = {name: [name] + [one for one in (laid.beside[name] if name in laid.beside else []) if one in work] for name in work}
    chosen = {name: free[name] for name in free if not any(one in held for one in free[name])}
    cell_of = {part: name for name in laid.pairs for part in laid.pairs[name][1]}
    follows = {name: [cell_of[one] if one in cell_of else one for one, _slopes in laid.ties[name].by]
               for name in laid.ties if name in work}
    follows = {name: follows[name] for name in follows if all(one in work for one in follows[name])}
    for name in reversed([name for name in follows]):
        if name not in chosen:
            chosen = {one: chosen[one] for one in chosen if one not in follows[name]}
    waiting = [name for name in chosen if name not in follows and any(one in laid.hanging for one in chosen[name][1:])]
    others = {name: chosen[name] for name in chosen if name not in waiting and name not in follows}
    # ...each number's cells as they stood before its own turn.
    before: "dict[str, list[str]]" = {}
    while waiting:
        hanging = {one for name in waiting for label in chosen[name][1:] if label in laid.hanging for one in laid.hanging[label]}
        name = ([name for name in waiting if name not in hanging] or waiting)[0]
        waiting = [one for one in waiting if one != name]
        before[name] = work[name]
        _courses_moved(laid, table, work, members, seed, {name: chosen[name]}, still)
    for name in work:
        if name not in before:
            before[name] = work[name]
    _courses_moved(laid, table, work, members, seed, others, still)
    grouped = _fixed_groups(laid.terms.owned, table.cells) if any(name in laid.hanging for name in work) else []
    for name in follows:
        if name in chosen:
            before[name] = work[name]
            scores = _tie_scores(laid, name, work, before, cell_of, members)
            _column_moved(laid, work, chosen[name], [], {name: scores}, members, grouped, seed, still)


def _courses_moved(laid: _Laid, table: _LaidRows, work: "dict[str, list[str]]", members: "list[list[int]]", seed: int,
                   chosen: "dict[str, list[str]]", still: "frozenset[str]") -> None:
    """The courses of the ``chosen`` columns laid (`_courses_laid`), each with the columns that go with it; the columns
    ``still`` names stay on their rows."""
    split = {name: laid.pairs[name] for name in laid.pairs if name in chosen}
    column_of = {name: name for name in chosen}
    for name in split:
        _split_laid(work, name, split[name][0], split[name][1])
        for part in split[name][1]:
            column_of[part] = name
    entries = [entry for entry in laid.numbers if _text(entry["column"]) in column_of
               and not _with_an_atom(work[_text(entry["column"])])]
    sample = _fit_sample(table.rows, LAID_ROWS)
    patients = [patient for patient in range(len(sample)) if sample[patient]]
    listed = [row for patient in patients for row in table.rows[patient]]
    scales = [_laid_scale(entry, work[_text(entry["column"])]) for entry in entries]
    fits = _laid_fits(laid.terms, table, patients, [_laid_scores(scales[at], work[_text(entries[at]["column"])], listed)
                                                    for at in range(len(entries))]) if entries else []
    changes: "dict[str, _LaidChange]" = {}
    scale_of: "dict[str, dict[str, float]]" = {}
    for at in range(len(entries)):
        fit = fits[at]
        change = _laid_change(laid.terms, entries[at], fit) if fit is not None else None
        if change is not None:
            changes[_text(entries[at]["column"])] = change
            scale_of[_text(entries[at]["column"])] = scales[at]
    grouped = _fixed_groups(laid.terms.owned, table.cells) if any(name in laid.hanging for name in work) else []
    for name in chosen:
        moved = {part: _laid_moved(laid.terms, table, scale_of[part], work[part], changes[part])
                 for part in (split[name][1] if name in split else [name]) if part in changes}
        if moved:
            _column_moved(laid, work, chosen[name], split[name][1] if name in split else [], moved, members, grouped, seed, still)
    for name in split:
        for part in split[name][1]:
            del work[part]


def _column_moved(laid: _Laid, work: "dict[str, list[str]]", chosen: "list[str]", parts: "list[str]",
                  moved: "dict[str, list[float | None]]", members: "list[list[int]]", grouped: "list[tuple[str, ...]]",
                  seed: int, still: "frozenset[str]") -> None:
    """A column's own cells dealt by the order of its values as ``moved`` (a cell of several numbers, its ``parts``, whole),
    with the columns that go with it (``chosen``, the column first) and what hangs on those."""
    name = chosen[0]
    # ...a cell goes only among rows where what goes with it, and what stays and hangs on that, is blank alike.
    hanging = [one for label in chosen if label in laid.hanging for one in laid.hanging[label] if one in work]
    # ...the row each row takes its cells from.
    given: "dict[int, int]" = {}
    for rows in _blank_alike([work[one] for one in chosen[1:] + [one for one in hanging if one in still]],
                             [row for row in range(len(work[name])) if any(moved[part][row] is not None for part in moved)]):
        if parts:
            _split_places(work, name, parts, moved, rows, seed, given)
        else:
            _laid_places(work[name], moved[name], rows, given)
    for one in chosen:
        cells = work[one]
        work[one] = [cells[given[row]] if row in given else cells[row] for row in range(len(cells))]
        if one in laid.hanging:
            _gone_along(work, [each for each in laid.hanging[one] if each in work and each not in still], cells, work[one],
                        members, grouped)


def _tie_says(laid: _Laid, tie: _Tie, work: "dict[str, list[str]]", cell_of: "dict[str, str]") -> "list[float | None]":
    """What a tie says of a number on every row by the cells of ``work``, but for its patient's own level; None on a row that
    lacks one of the numbers it follows."""
    from synthtwin import inside_relations

    out: "list[float | None]" = []
    for name, slopes in tie.by:
        cells = work[name] if name not in cell_of else []
        if name in cell_of:
            mark, parts = laid.pairs[cell_of[name]]
            split = inside_relations.part_cells(work[cell_of[name]], mark, len(parts))
            cells = [split[at] for at in range(len(parts)) if parts[at] == name][0]
        said: "dict[float, float]" = {}
        values = _tie_values(cells, tie.scale)
        for value in values:
            if value is not None and value not in said:
                said[value] = math.fsum(slope * (value if cut is None else max(0.0, value - cut)) for cut, slope in slopes)
        steps = [None if value is None else said[value] for value in values]
        out = steps if not out else [None if one is None or step is None else one + step for one, step in zip(out, steps)]
    return out


def _tie_scores(laid: _Laid, name: str, work: "dict[str, list[str]]", before: "dict[str, list[str]]",
                cell_of: "dict[str, str]", members: "list[list[int]]") -> "list[float | None]":
    """A number's value on every row, on its tie's scale, moved as the numbers it follows were: what the tie says of the cells
    they hold now, the patient's level beside it, and what stood beside the tie on the cells ``before``, both pressed to what
    the table leaves where they were more. Where the tie holds inside the patients alone, the patient keeps the number's own
    mean. A row that lacks one of those numbers keeps its value."""
    tie = laid.ties[name]
    out = _tie_values(work[name], tie.scale)
    stood, stands = _tie_says(laid, tie, before, cell_of), _tie_says(laid, tie, work, cell_of)
    beside: "list[tuple[int, int, float]]" = []
    levels: "list[float]" = []
    counts: "list[int]" = []
    for rows_of in members:
        gaps = [(row, typing.cast(float, out[row]) - typing.cast(float, stood[row])) for row in rows_of
                if out[row] is not None and stood[row] is not None and stands[row] is not None]
        if gaps:
            level = math.fsum(gap for _row, gap in gaps) / len(gaps)
            beside += [(row, len(levels), gap - level) for row, gap in gaps]
            counts += [len(gaps)]
            levels += [level if tie.between is not None else level + math.fsum(
                typing.cast(float, stood[row]) - typing.cast(float, stands[row]) for row, _gap in gaps) / len(gaps)]
    if tie.between is not None and levels:
        apart = _levels_spread(levels, counts)
        if apart > tie.between:
            centre, kept = math.fsum(level * count for level, count in zip(levels, counts, strict=True)) / sum(counts), math.sqrt(tie.between / apart)
            levels = [centre + kept * (level - centre) for level in levels]
    spread = math.fsum(gap * gap for _row, _patient, gap in beside) / max(1, len(beside) - len(levels))
    press = min(1.0, math.sqrt(tie.left / spread)) if spread > 0.0 else 1.0
    for row, patient, gap in beside:
        out[row] = typing.cast(float, stands[row]) + levels[patient] + press * gap
    return out


def _blank_alike(columns: "list[list[str]]", rows: "list[int]") -> "list[list[int]]":
    """The ``rows`` in groups, those of a group blank in the same ones of the ``columns``."""
    groups: "dict[tuple[bool, ...], list[int]]" = {}
    for row in rows:
        blank = tuple([_absent(cells[row]) for cells in columns])
        if blank not in groups:
            groups[blank] = []
        groups[blank] += [row]
    return [groups[blank] for blank in sorted(groups)]


def _gone_along(work: "dict[str, list[str]]", going: "list[str]", before: "list[str]", after: "list[str]",
                members: "list[list[int]]", groups: "list[tuple[str, ...]]") -> None:
    """The cells of the ``going`` columns, whose blanks a label decides, gone where the label's cells went: each row the
    label changed on takes them from a row that held its new cell ``before``, of a patient of the same fixed columns first."""
    left: "dict[str, list[tuple[tuple[str, ...], int]]]" = {}
    came: "dict[str, list[tuple[tuple[str, ...], int]]]" = {}
    for patient in range(len(members)):
        for row in members[patient]:
            if before[row] != after[row]:
                for texts, text in ((left, before[row]), (came, after[row])):
                    if text not in texts:
                        texts[text] = []
                    texts[text] += [(groups[patient], row)]
    pairs = [(source, taker) for text in sorted(came)
             for (_from, source), (_to, taker) in zip(sorted(left[text]), sorted(came[text]), strict=True)]
    for name in going:
        cells = work[name]
        moved = list(cells)
        for source, taker in pairs:
            moved[taker] = cells[source]
        work[name] = moved


def _laid_places(cells: "list[str]", scores: "list[float | None]", rows: "list[int]", given: "dict[int, int]") -> None:
    """The row each of the ``rows`` takes its cell from (``given``) where a column's numbers are dealt in the order of
    ``scores``, of the values that stand where two are the same: a column nothing moves keeps every cell."""
    held = sorted((typing.cast(float, _number(cells[row])), row) for row in rows)
    takers = sorted((typing.cast(float, scores[row]), value, row) for value, row in held)
    for at in range(len(held)):
        given[takers[at][2]] = held[at][1]


@dataclasses.dataclass(frozen=True)
class _LaidChange:
    """How a number's values are moved, linear in what a row holds: its own value and its patient's mean, its terms by time
    and their patient's means, and the patient's own terms."""

    value: float
    mean: float
    by_row: "list[float]"
    by_mean: "list[float]"
    whole: "list[float]"


def _laid_change(terms: _LaidTerms, entry: "dict[str, object]", twin: _LaidFit) -> "_LaidChange | None":
    """What moves a number from the twin's two fits (``twin``) to the table's, the ones its entry holds.

    WITHIN THE PATIENTS every term is set to the table's: what a moving label adds when it changes, and the time so that
    the number's whole course is the table's (``course``) with the labels as they stand on the twin's rows: where a label
    keeps its own course there, the time's own part is the table's too. Between them the terms of the time are, and what
    the fits leave over is stretched to the table's spread. But what the patient's own columns and the labels that move
    say of a number OVER ALL THE ROWS is the relations zone's work and stays as it drew it: the change's own regression
    on them is taken off again, by the patients' means.
    """
    _by_time, moving, width, own = _laid_blocks(terms)
    labels = [place for at in range(len(moving)) for place in range(moving[at], moving[at] + len(terms.moving[at][1]) - 1)]
    within, between = list(_floats(entry["within"])), _floats(entry["between"])
    first = moving[0] if moving else width
    lower_time = cholesky(_mirrored(twin.inner[:first]), _LAID_RIDGE)
    if lower_time is None:
        return None
    by_label = _solved(lower_time, [math.fsum(twin.inner[a][place] * within[a] for a in range(first, width)) for place in range(first)])
    course = _floats(entry["course"])
    within[:first] = [course[place] - by_label[place] for place in range(first)]
    lefts = [float(typing.cast(float, entry[key])) for key in ("left_within", "left_between")]
    inner, outer = [_bounded(math.sqrt(more / less), 0.0, LAID_STRETCH) if less > 1e-12 else 1.0
                    for more, less in ((lefts[0], twin.left_within), (lefts[1], twin.left_between))]
    in_row = [within[place] - twin.within[place] for place in range(width)]
    in_mean = [0.0 if place in labels else between[own + place] - twin.between[own + place] for place in range(width)]
    steady = list(range(own)) + [own + place for place in labels]
    right: "list[float]" = []
    for place in steady:
        total = math.fsum(_half(twin.outer, place, own + a) * in_mean[a] for a in range(width))
        if place >= own:
            total += math.fsum(_half(twin.inner, place - own, a) * in_row[a] for a in range(width))
        right += [total]
    lower = cholesky([[_half(twin.outer, a, b) for b in steady] for a in steady], _LAID_FIRM)
    if lower is None:
        return None
    taken = _solved(lower, right)
    by_row = [in_row[place] - (inner - 1.0) * twin.within[place] for place in range(width)]
    by_mean = [in_mean[place] - by_row[place] - (outer - 1.0) * twin.between[own + place] for place in range(width)]
    for at in range(len(labels)):
        by_mean[labels[at]] -= taken[own + at]
    return _LaidChange(inner, outer - inner, by_row, by_mean,
                       [-(outer - 1.0) * twin.between[place] - taken[place] for place in range(own)])


def _half(lower: "list[list[float]]", a: int, b: int) -> float:
    """An entry of a symmetric matrix held as its lower half."""
    return lower[a][b] if b <= a else lower[b][a]


def _laid_moved(terms: _LaidTerms, table: _LaidRows, scale: "dict[str, float]", cells: "list[str]",
                change: _LaidChange) -> "list[float | None]":
    """Each row's value on its scale, moved (`_laid_change`); None on a row that holds no number or has no time."""
    by_time, moving, _width, _own = _laid_blocks(terms)
    out: "list[float | None]" = [None for _cell in cells]
    for patient in range(len(table.rows)):
        rows = [row for row in table.rows[patient] if cells[row] in scale]
        if not rows:
            continue
        values = [scale[cells[row]] for row in rows]
        base = change.whole[0] + change.whole[1] * table.many[patient]
        tilt, mean_tilt = change.by_row[0], change.by_mean[0]
        place = 2
        for at in range(len(terms.owned)):
            read = patient_values(terms.owned[at], table.cells[patient][at])
            for k in range(len(read)):
                if read[k] != 0.0:
                    base += change.whole[place + k] * read[k]
                    tilt += change.by_row[by_time[at] + k] * read[k]
                    mean_tilt += change.by_mean[by_time[at] + k] * read[k]
            place += len(read)
        over = 0.0
        moves: "list[float]" = []
        for row in rows:
            time = table.times[row]
            step = time * (tilt + time * change.by_row[1])
            over += time * (mean_tilt + time * change.by_mean[1])
            for at in range(len(moving)):
                code = table.codes[at][row]
                if code:
                    first, second = moving[at] + code - 1, moving[at] + len(terms.moving[at][1]) + code - 2
                    step += change.by_row[first] + time * change.by_row[second]
                    over += change.by_mean[first] + time * change.by_mean[second]
            moves += [step]
        base += (over + change.mean * math.fsum(values)) / len(rows)
        for at in range(len(rows)):
            out[rows[at]] = base + change.value * values[at] + moves[at]
    return out


def _split_laid(work: "dict[str, list[str]]", name: str, separator: str, parts: "list[str]") -> None:
    """Each number of a column's cells as a column of its own beside it (``parts``)."""
    from synthtwin import inside_relations

    read = inside_relations.part_cells(work[name], separator, len(parts))
    for at in range(len(parts)):
        work[parts[at]] = once_a_value(read[at])


def _split_places(work: "dict[str, list[str]]", name: str, parts: "list[str]", scores: "dict[str, list[float | None]]",
                  rows: "list[int]", seed: int, given: "dict[int, int]") -> None:
    """The row each of the ``rows`` takes its cell from (``given``) where a column's cells of two numbers or more are dealt
    whole, in the order of each number's ``scores`` in turn (`inside_relations.cells_matched`); none where a number that
    varies has no scores."""
    from synthtwin import inside_relations

    ranks: "list[list[int]]" = []
    spots: "list[list[float]]" = []
    for part in parts:
        if part not in scores:
            if len({_number(cell) for cell in {cell for cell in work[part]}} - {None}) > 1:
                return
            continue
        numbers = [0.0 for _cell in work[name]]
        rank = [0 for _cell in work[name]]
        for row in rows:
            numbers[row] = typing.cast(float, _number(work[part][row]))
        place = 0
        for _score, _value, row in sorted((typing.cast(float, scores[part][row]), numbers[row], row) for row in rows):
            rank[row] = place
            place += 1
        ranks += [rank]
        spots += [numbers]
    if ranks:
        inside_relations.cells_matched(rows, None, rows, ranks, spots, 0, _mixed(seed ^ name_salt(name)), given)


# -- the zone checked --------------------------------------------------------------------------------


def checked_zone(zone: object) -> "dict[str, object] | None":
    """The zone where it holds the keys and kinds this version writes, else None (a twin is then made without it)."""
    if not isinstance(zone, dict):
        return None
    for key in _ZONE_KEYS:
        if key not in zone:
            return None
    if zone["version"] != ZONE_VERSION or not isinstance(zone["person"], str):
        return None
    if not isinstance(zone["numbers"], list) or not isinstance(zone["binaries"], list):
        return None
    if not isinstance(zone["census"], dict) or not isinstance(zone["order"], dict) or not isinstance(zone["position"], dict):
        return None
    for entry in list(zone["numbers"]) + list(zone["binaries"]):
        if not isinstance(entry, dict) or "column" not in entry or "coefficients" not in entry or "terms" not in entry:
            return None
        try:
            if len(_floats(entry["coefficients"])) != len(typing.cast("list[str]", entry["terms"])):
                return None
        except TypeError:
            return None
    return typing.cast("dict[str, object]", zone)


# -- the generator ---------------------------------------------------------------------------------


@dataclasses.dataclass
class Applied:
    """What `applied` changed: the columns it read, each in the twin's new row order, and that order (None where no row moved)."""

    columns: "dict[str, list[str]]"
    order: "list[int] | None"
    notes: "list[str]"


def needed_columns(zone_given: object) -> "list[str]":
    """The columns of the twin a zone reads and writes: the person's, the fixed ones, the position, the dates, the repeated numbers and yes/no outcomes."""
    zone = checked_zone(zone_given)
    if zone is None:
        return []
    out = [_text(zone["person"])]
    for name in typing.cast("list[object]", zone["fixed"]):
        if isinstance(name, str) and name not in out:
            out += [name]
    position = typing.cast("dict[str, object]", zone["position"])
    order = typing.cast("dict[str, object]", zone["order"])
    listed: "list[object]" = [position["column"]]
    dates = order["dates"]
    if isinstance(dates, list):
        listed += dates
    for entry in list(typing.cast("list[object]", zone["numbers"])) + list(typing.cast("list[object]", zone["binaries"])):
        if isinstance(entry, dict):
            listed += [entry["column"]]
    listed += _laid_columns(zone)
    if "key" in zone and "bundle" in zone:
        listed += [zone["key"]]
        bundle = zone["bundle"]
        if isinstance(bundle, list):
            listed += bundle
    for name in listed:
        if isinstance(name, str) and name and name not in out:
            out += [name]
    return out


def applied(zone_given: object, names: "list[str]", cells_of: "dict[str, list[str]]", seed: int, *,
            timing: bool = True, dealing: bool = True, dates_kept: bool = False,
            kept: "typing.Collection[str]" = (), taken: bool = False,
            grouping: "typing.Collection[str]" = (),
            beside: "Beside | None" = None) -> Applied:
    """The twin's columns rewritten by a trajectories zone (see the module's text).

    `cells_of` holds at least the columns `needed_columns` names, in the
    twin's row order; `names` are the columns handed; `seed` the twin's
    seed. Every handed column comes back in the new row order, written again
    where the zone writes it; `order` gives, for each new row, the old row
    it came from, so the caller moves every other column the same way. A
    zone this version cannot read, or a twin without the zone's person
    column, comes back untouched (no columns, no order). `timing` and
    `dealing` run the two steps apart (the patients' rows and their timing;
    the values dealt on the time axis the twin then holds), so the dates
    zone's census may run between them at the merge; both, the default,
    are the whole. With `dates_kept` the timing step sets the patients'
    rows and positions only and times no date: every date column keeps its
    cells, moved with their rows (the generate step's setting,
    `twin_with_zone`: the twin's dates are the dates zone's, with the day of
    the month made up, never the real calendar's days this zone holds).
    The dealing step deals no column `kept` names (lane W5-PL): each such
    cell stays on its row, with the row's dates; and a row's content moves
    only among rows holding the same cells of each label `grouping` names
    that the zone reads (lane FIXJ1, `KEYED_BY_KEPT_LABELS`: the labels kept
    on their rows), so a kept label and the content beside it stay as the
    relations zone drew them. ``beside`` names the columns whose blanks a
    yes/no decides (`_columns_beside`, plan P4-D671): their cells go with its
    values.

    THE CELLS TAKEN (lane W5-2M): with `taken`, each handed column's list
    is taken out of `cells_of` (its name removed from it) and worked on in
    place rather than copied, so a column is held once while the zone
    writes it, never twice; the caller keeps no list it handed. Without
    it, `cells_of` is left as it was. The columns that come back are the
    same either way.
    """
    zone = checked_zone(zone_given)
    if zone is None:
        return Applied({}, None, ["the trajectories zone could not be read, so the twin was made without it"])
    person = _text(zone["person"])
    if person not in cells_of:
        return Applied({}, None, ["the twin has no column of the zone's patients"])
    work: "dict[str, list[str]]" = {}
    for name in names:
        if name not in work:
            work[name] = cells_of[name] if taken else list(cells_of[name])
            if taken:
                del cells_of[name]
    patient, members = _patients_of(work[person])
    if any(code < 0 for code in patient) or not members:
        return Applied({}, None, ["a row of the twin names no patient, so its trajectories were left as made"])
    position = typing.cast("dict[str, object]", zone["position"])
    position_name = _text(position["column"]) if isinstance(position["column"], str) else ""
    order = typing.cast("dict[str, object]", zone["order"])
    anchor_name = _text(order["anchor"]) if isinstance(order["anchor"], str) else ""
    fixed = [name for name in typing.cast("list[str]", zone["fixed"]) if isinstance(name, str) and name in work]
    # THE TWO STEPS (the merge with the dates zone, lane IN-5, may run its own between them): the patients' rows and
    # their timing first, then the values dealt on the time axis the twin then holds.
    layout: "list[int] | None" = None
    if timing:
        # (1) the long patients.
        cut = _recut(zone, work, members, person, fixed)
        if cut is None:
            return Applied({}, None, ["the twin's rows could not be set to the census"])
        members, layout = cut
        # (2) the positions.
        if position_name in work and position["from_one"] is True:
            for rows_of in members:
                for place in range(len(rows_of)):
                    work[position_name][rows_of[place]] = f"{place + 1}"
    # (3) THE ANCHOR TIMED AGAIN FROM ITS GAPS, a date or a clock: each patient keeps its first moment and its later
    # rows stand the real gaps apart, so a patient's span, the hours of a stay and the time since a first visit hold
    # as in the real table; every other date of a row moves with its anchor, so the row's own intervals stand. What a
    # clock says beyond that (rows at night, minutes heaped on five-minute marks, a weekday) is the dates zone's
    # census (lane IN-5).
    gaps = zone["gaps"]
    if timing and not dates_kept and anchor_name in work and isinstance(gaps, dict):
        _dates_again(gaps, typing.cast("list[str]", order["dates"]), anchor_name, work, members, seed)
    if dealing:
        held = frozenset(kept)
        # (4) and (5) the repeated numbers and the yes/no outcomes; a number that goes with a yes/no is dealt after it,
        # on the rows that then hold one (plan P4-D671).
        with_it = beside if beside is not None else Beside({}, {})
        waiting: "dict[str, LatentStore | None]" = {}
        for label in with_it.moves:
            for name in with_it.moves[label]:
                waiting[name] = None
        _numbers_dealt(zone, work, members, fixed, anchor_name, seed, held, waiting)
        _binaries_dealt(zone, work, members, anchor_name, seed, held, with_it, waiting)
        # ...or the courses laid on the numbers as they stand, a cell of two numbers whole (plan P4-D713); an addition: a
        # twin they cannot be laid on keeps its numbers.
        stood = {name: work[name] for name in work} if LAID in zone else {}
        try:
            _courses_laid(zone, work, members, seed, held)
        except (ArithmeticError, IndexError, KeyError, TypeError, ValueError):
            work = stood
        stood = {}
        # (6) each key's values, with the content of their rows, on a keyed long table.
        _keys_dealt(zone, work, members, anchor_name, seed, held, tuple(sorted(set(grouping))))
    return Applied(work, layout, [])


# A ROW'S CONTENT MOVES ONLY AMONG ROWS HOLDING ITS KEPT LABELS (lane FIXJ1). The dealing keeps on its row each label the
# dates zone's clocks are drawn by (lane W5-PL) and moves the rest of the row's content with the key's value, so every
# relation between such a label and the content was dealt apart: on the public operations table, keyed by the
# disposition's code (which fixes its words), the name of the admission's class stayed on its row while its group moved
# (one name one group on 1.000 of the real rows, 0.632 on the twin's), and the intensive-care flag stayed while the
# anaesthesia moved (the flag's share 0.46 under general anaesthesia and 0.35 under the others, 0.43 and 0.46 dealt:
# the anaesthesia's effect on the stay lost). The content now moves only among rows holding the same cells of each
# kept label the zone reads, as it moves only among rows of the same patient's fixed labels (`KEYED_BY_FIXED_LABELS`):
# the key level's trajectory still decides which of those rows holds which content. With `KEYED_BY_KEPT_LABELS` off,
# the kept labels group nothing, as before.
KEYED_BY_KEPT_LABELS = True


def _keys_dealt(zone: "dict[str, object]", work: "dict[str, list[str]]", members: "list[list[int]]", anchor_name: str,
                seed: int, held: "frozenset[str]" = frozenset(), grouping: "tuple[str, ...]" = ()) -> None:
    """Each key level's rows: their latent scores under the level's trajectory, and the rows' content (the value and every cell that stands with it) dealt to them in that order, inside each group of the level's scale label, of the patient's fixed labels and of the kept labels ``grouping`` names (lane FIXJ1, `KEYED_BY_KEPT_LABELS`).

    THE PATIENT'S FIXED COLUMNS (lane STATS-H, `KEYED_BY_FIXED_LABELS`): a
    row's content moves only among rows whose patients hold the same fixed
    labels (an arm, a yes/no held once a patient) and whose fixed numbers
    (a score at entry) stand in the same tenth of the patients
    (`KEYED_BY_FIXED_NUMBER_BANDS`), so every relation the relations zone
    drew between such a column and the row's content stands as drawn, to
    within a tenth for a number; the key level's trajectory still decides
    which patient of those columns holds which content.

    A column `held` names stays on its row (lane W5-PL): a date the dates
    zone wrote, or a label its clocks are drawn by (on a charting table, the
    device whose rows are entered as they are charted and on the minute),
    keeps its row's dates; a level whose value column is held is not dealt.
    """
    if "keys" not in zone or "key" not in zone or "bundle" not in zone:
        return
    entries = zone["keys"]
    key = zone["key"]
    bundle = zone["bundle"]
    if not isinstance(entries, list) or not isinstance(key, str) or not isinstance(bundle, list) or key not in work:
        return
    content = [name for name in bundle if isinstance(name, str) and name in work and name not in held]
    # ...and each kept label the zone reads groups the rows a content moves among (lane FIXJ1, `KEYED_BY_KEPT_LABELS`).
    kept_labels = [label for label in grouping if label in work] if KEYED_BY_KEPT_LABELS else []
    patient_columns = _patient_columns_of(zone)
    patient_cells = _patient_cells(patient_columns, work, members)
    rows_scores = mid_scores([float(len(rows_of)) for rows_of in members])
    fixed_groups = _fixed_groups(patient_columns, patient_cells) if KEYED_BY_FIXED_LABELS else [() for _p in members]
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        level = _text(entry["level"])
        value_name = _text(entry["column"])
        unit = _text(entry["unit"])
        if value_name not in work or (unit and unit not in work) or value_name in held:
            continue
        read = _read_entry(entry)
        pair_lower = cholesky([[1.0, read.corr], [read.corr, 1.0]], 1e-9)
        stream = stream_of(seed, name_salt(f"{key}={level}"))
        latent: "dict[int, float]" = {}
        for p in range(len(members)):
            rows_of = [row for row in members[p] if _bare(work[key][row]) == level]
            if not rows_of:
                continue
            mixed = _times_lower(pair_lower, [next_normal(stream), next_normal(stream)])
            level_draw = _shaped(read.level_shape, mixed[0]) * read.level_sd
            slope_draw = _shaped(read.slope_shape, mixed[1]) * read.slope_sd
            noise = 0.0
            first_moment = _first_moment(work, members[p], anchor_name)
            for place in range(len(rows_of)):
                row = rows_of[place]
                shock = next_normal(stream)
                noise = shock if place == 0 else read.lag * noise + math.sqrt(max(0.0, 1.0 - read.lag * read.lag)) * shock
                if _number(work[value_name][row]) is None:
                    continue
                t = _key_time(entry, work, first_moment, rows_of, place, anchor_name)
                line = design_row(patient_columns, patient_cells[p], t, rows_scores[p], True)
                latent[row] = fitted_value(read.coefficients, line) + level_draw + slope_draw * t + read.noise_sd * noise
        # ...dealt inside each group of the scale label and of the patient's fixed columns (`KEYED_BY_FIXED_LABELS`).
        groups: "dict[tuple[str, ...], list[int]]" = {}
        for p in range(len(members)):
            for row in members[p]:
                if row not in latent:
                    continue
                group = tuple([_bare(work[unit][row]) if unit else ""] + list(fixed_groups[p])
                              + [work[label][row] for label in kept_labels])
                if group not in groups:
                    groups[group] = []
                groups[group] += [row]
        moved: "dict[str, list[str]]" = {}
        for name in content:
            moved[name] = list(work[name])
        for group in sorted(groups):
            rows = groups[group]
            sources = [row for _value, row in sorted((typing.cast(float, _number(work[value_name][row])), row) for row in rows)]
            takers = [row for _score, row in sorted((latent[row], row) for row in rows)]
            for rank in range(len(rows)):
                for name in content:
                    moved[name][takers[rank]] = work[name][sources[rank]]
        for name in content:
            work[name] = moved[name]


def _fixed_groups(patient_columns: "list[PatientColumn]", patient_cells: "list[list[str]]") -> "list[tuple[str, ...]]":
    """Each patient's group of fixed columns (lane STATS-H): each fixed label as written, and each fixed number the tenth
    of the patients its value stands in (`KEYED_BY_FIXED_NUMBER_BANDS` of them, by rank, ties by the patients' order;
    '' where it holds none). A fixed function of the cells."""
    count = len(patient_cells)
    parts: "list[list[str]]" = [[] for _p in range(count)]
    for at in range(len(patient_columns)):
        if patient_columns[at].kind == "label":
            for p in range(count):
                parts[p] += [patient_cells[p][at]]
            continue
        if KEYED_BY_FIXED_NUMBER_BANDS <= 0:
            continue
        valued: "list[tuple[float, int]]" = []
        for p in range(count):
            value = _number(patient_cells[p][at])
            if value is not None:
                valued += [(value, p)]
        valued = sorted(valued)
        band = ["" for _p in range(count)]
        for rank in range(len(valued)):
            band[valued[rank][1]] = f"{rank * KEYED_BY_FIXED_NUMBER_BANDS // len(valued)}"
        for p in range(count):
            parts[p] += [band[p]]
    return [tuple(part) for part in parts]


def _first_moment(work: "dict[str, list[str]]", rows_all: "list[int]", anchor_name: str) -> "int | None":
    """A patient's earliest anchor moment, None where it holds none (or the table has no anchor)."""
    if anchor_name not in work:
        return None
    first: "int | None" = None
    for row in rows_all:
        cell = work[anchor_name][row]
        moment = moment_of(cell) if not _absent(cell) else None
        if moment is not None and (first is None or moment.seconds < first):
            first = moment.seconds
    return first


def _key_time(entry: "dict[str, object]", work: "dict[str, list[str]]", first: "int | None", rows_of: "list[int]",
              place: int, anchor_name: str) -> float:
    """A key's row on its entry's time axis: its place among the patient's rows of the key, or the years since the patient's first dated row."""
    spread = float(typing.cast(float, entry["time_spread"]))
    if entry["axis"] == AXIS_YEARS and anchor_name in work:
        here_cell = work[anchor_name][rows_of[place]]
        here = moment_of(here_cell) if not _absent(here_cell) else None
        if first is None or here is None:
            return 0.0
        return (here.seconds - first) / SECONDS_A_YEAR / spread
    return float(place) / spread


def recut_in_place(zone_given: object, cells_of: "dict[str, list[str]]") -> bool:
    """The twin's persons set to the zone's census of rows where their rows stand (lane FIXE1): True where a row moved.

    The first step of `applied` (`_recut`: each patient's number of rows
    set by rank to the census, rows moving to patients of too few with the
    receiving patient's key and fixed cells) read on ``cells_of`` -- the
    person column and the zone's fixed columns of a twin, as they stand --
    and written back in place in the twin's own row order (no row is laid
    out anew), so the generate step may set the persons' numbers of rows
    before the relations zone draws the persons' columns given them
    (`inside_relations.SIZES`); the zone's own step then finds every patient
    at its census and moves no row. A zone this version cannot read, a
    twin missing a column it names, a row naming no patient, or a census
    the rows cannot meet leaves ``cells_of`` as it was and gives False. A
    fixed function of its inputs; raises nothing.
    """
    zone = checked_zone(zone_given)
    if zone is None:
        return False
    fixed_listed = zone["fixed"]
    if not isinstance(fixed_listed, list):
        return False
    return _recut_cells(zone, _text(zone["person"]),
                        [name for name in fixed_listed if isinstance(name, str)], cells_of)


def recut_to_census(census: object, person: str, fixed: "list[str]", cells_of: "dict[str, list[str]]") -> bool:
    """The twin's persons set to a census of rows (``census``: `{"counts": [[rows, persons], ...]}`, the form the zone
    keeps) where their rows stand, as `recut_in_place` sets them, the ``fixed`` columns' cells of the receiving person
    written on the rows it takes (lane FIXE1: a keyed table the patient layer leaves alone, whose relations zone keeps
    the census, `inside_relations.CENSUS_KEY`). True where a row moved; ``cells_of`` as it was otherwise. A fixed
    function of its inputs; raises nothing."""
    if not isinstance(census, dict) or not isinstance(person, str):
        return False
    return _recut_cells({"census": census}, person, [name for name in fixed if isinstance(name, str)], cells_of)


def _recut_cells(zone: "dict[str, object]", person: str, fixed_named: "list[str]",
                 cells_of: "dict[str, list[str]]") -> bool:
    """`_recut` on ``cells_of``'s person column and fixed columns, written back in the twin's own row order."""
    if person not in cells_of:
        return False
    fixed = [name for name in fixed_named if name in cells_of and name != person]
    work: "dict[str, list[str]]" = {}
    for name in [person] + fixed:
        work[name] = list(cells_of[name])
    rows = len(work[person])
    patient, members = _patients_of(work[person])
    if any(code < 0 for code in patient) or not members:
        return False
    try:
        cut = _recut(zone, work, members, person, fixed)
    except (ValueError, ArithmeticError, IndexError, KeyError, TypeError):
        return False
    if cut is None or cut[1] is None:
        return False
    layout = cut[1]
    for name in work:
        back = ["" for _row in range(rows)]
        laid = work[name]
        for at in range(rows):
            back[layout[at]] = laid[at]
        cells_of[name] = back
    return True


def _row_order(members: "list[list[int]]", rows: int) -> "list[int]":
    out: "list[int]" = []
    for rows_of in members:
        out += rows_of
    if len(out) != rows:
        raise ValueError("the patients' rows do not cover the twin")
    return out


def _recut(zone: "dict[str, object]", work: "dict[str, list[str]]", members: "list[list[int]]", person: str,
           fixed: "list[str]") -> "tuple[list[list[int]], list[int] | None] | None":
    """Each twin patient's number of rows set by rank to the census; rows move to patients of too few, the patient's fixed cells written on them; the rows then laid out patient by patient.

    Returns the patients' rows in the new order and, where a row moved,
    the layout (each new row's old row); None where the census cannot be
    met (the twin is then left as made). The rows that move are
    `_moves`'s, each taking its new patient's first row's person and fixed
    cells.
    """
    keys = [tuple(work[name][members[p][0]] for name in fixed) for p in range(len(members))]
    moves = _moves(zone, len(work[person]), members, keys)
    if moves is None:
        return None
    if not moves:
        return members, None
    rows = len(work[person])
    for row, p in moves:
        first = members[p][0]
        work[person][row] = work[person][first]
        for name in fixed:
            work[name][row] = work[name][first]
    # The rows laid out patient by patient, each patient's own rows first.
    layout = _row_order(members, rows)
    for name in work:
        column = work[name]
        work[name] = [column[row] for row in layout]
    out: "list[list[int]]" = []
    at = 0
    for rows_of in members:
        out += [list(range(at, at + len(rows_of)))]
        at += len(rows_of)
    return out, layout


def _moves(zone: "dict[str, object]", rows: int, members: "list[list[int]]",
           keys: "list[tuple[str, ...]]") -> "list[tuple[int, int]] | None":
    """The rows the re-cut moves (`_recut`), each as `(row, the patient it moves to)`, in the order they are taken.

    ``members`` (each patient's rows, its first row first) is set to the
    patients' rows after the moves: a patient of too many keeps its first
    rows, one of too few takes the rows after its own. ``keys`` holds each
    patient's fixed cells at its first row, which no move touches, so the
    donors of the same fixed cells are taken first. Empty where every
    patient already holds its number of rows (or the zone holds no
    census, or one the patients cannot be read on); None where the census
    cannot be met. Split from `_recut` (the outside review of release
    40l, item 12) so the generate step reads the moves off the person
    column and each fixed column's first cells alone
    (`recut_moves`), never every fixed column whole at once. A fixed
    function of its inputs.
    """
    census = zone["census"]
    if not isinstance(census, dict):
        return []
    count = len(members)
    targets = census_lengths(typing.cast("dict[str, object]", census), count)
    if len(targets) != count:
        return []
    total = sum(targets)
    # The total held to the twin's rows: one row more or fewer on the longest patients.
    place = count - 1
    guard = 0
    while total != rows and guard < 4 * rows + 4 * count:
        step = 1 if total < rows else -1
        if targets[place] + step >= 1:
            targets[place] += step
            total += step
        place = place - 1 if place > 0 else count - 1
        guard += 1
    if total != rows:
        return None
    ranked = [p for _length, p in sorted((len(members[p]), p) for p in range(count))]
    target_of = [0 for _p in range(count)]
    for rank in range(count):
        target_of[ranked[rank]] = targets[rank]
    if all(target_of[p] == len(members[p]) for p in range(count)):
        return []
    spare: "dict[tuple[str, ...], list[int]]" = {}
    for p in range(count):
        extra = len(members[p]) - target_of[p]
        if extra > 0:
            key = keys[p]
            if key not in spare:
                spare[key] = []
            spare[key] += members[p][len(members[p]) - extra:]
            members[p] = members[p][: len(members[p]) - extra]
    pool_keys = sorted(spare)
    used: "dict[tuple[str, ...], int]" = {}
    for source in pool_keys:
        used[source] = 0
    moves: "list[tuple[int, int]]" = []
    # THE DONORS AS ONE QUEUE (Codex's review of batch 4w, item 16): a patient short of rows takes from the donors of
    # its own fixed cells first, then from the pool in the keys' order, starting at the first donor not yet spent; a
    # donor spent is passed once for all, so every patient short of rows reads only the donors it takes from, never
    # the whole pool again (the rows taken, and their order, are those the full walk through the pool took).
    cursor = 0
    for p in range(count):
        need = target_of[p] - len(members[p])
        if need <= 0:
            continue
        key = keys[p]
        taken: "list[int]" = []
        if key in spare:
            while need > 0 and used[key] < len(spare[key]):
                taken += [spare[key][len(spare[key]) - 1 - used[key]]]
                used[key] += 1
                need -= 1
        while need > 0 and cursor < len(pool_keys):
            source = pool_keys[cursor]
            while need > 0 and used[source] < len(spare[source]):
                taken += [spare[source][len(spare[source]) - 1 - used[source]]]
                used[source] += 1
                need -= 1
            if used[source] >= len(spare[source]):
                cursor += 1
        for row in taken:
            moves += [(row, p)]
        members[p] = members[p] + taken
    if any(used[key] < len(spare[key]) for key in spare):
        return None
    return moves


def recut_moves(zone: "dict[str, object]", people: "list[str]", fixed: "list[str]",
                firsts_of: "dict[str, list[str]]") -> "tuple[list[int], list[tuple[int, int]]] | None":
    """The re-cut of `recut_in_place` and `recut_to_census` read on the person column and each fixed column's cells at
    each patient's first row alone (the outside review of release 40l, item 12): each patient's first row, in the
    order the patients are first met, and the rows that move, each as `(row, the patient it moves to)`.

    ``zone`` holds the census (`{"census": ...}`, or the trajectories
    zone); ``firsts_of`` maps each name of ``fixed`` to its cells at the
    patients' first rows (`first_rows`), in the patients' order. A moved
    row takes its new patient's first row's person and fixed cells -- the
    same cells, row for row, `recut_to_census` writes on the whole
    columns. None where a row names no patient, nothing moves, or the
    census cannot be met (the twin is then left as made). A fixed function
    of its inputs; raises nothing.
    """
    patient, members = _patients_of(people)
    if any(code < 0 for code in patient) or not members:
        return None
    firsts = [rows_of[0] for rows_of in members]
    named = [name for name in fixed if name in firsts_of and len(firsts_of[name]) == len(members)]
    if len(named) != len(fixed):
        return None
    keys = [tuple(firsts_of[name][p] for name in named) for p in range(len(members))]
    try:
        moves = _moves(zone, len(people), members, keys)
    except (ValueError, ArithmeticError, IndexError, KeyError, TypeError):
        return None
    if not moves:
        return None
    return firsts, moves


def first_rows(people: "list[str]") -> "list[int] | None":
    """Each patient's first row of a twin's person column, in the order the patients are first met (`recut_moves`'s
    order); None where a row names no patient. A fixed function of the cells; raises nothing."""
    patient, members = _patients_of(people)
    if any(code < 0 for code in patient) or not members:
        return None
    return [rows_of[0] for rows_of in members]


def _dates_again(gaps: "dict[str, object]", dates: "list[str]", anchor_name: str, work: "dict[str, list[str]]",
                 members: "list[list[int]]", seed: int) -> None:
    """Each patient's anchor dates drawn again from its first one by the gap model; the row's other dates moved with it."""
    grid = list(_floats(gaps["quantiles"]))
    pace_share = float(typing.cast(float, gaps["pace_share"]))
    lag = float(typing.cast(float, gaps["lag1"]))
    pace_rows = float(typing.cast(float, gaps["pace_rows"]))
    last_allowed = int(typing.cast(int, gaps["last"]))
    first_allowed = int(typing.cast(int, gaps["first"]))
    span_most = int(typing.cast(int, gaps["span_most"])) if "span_most" in gaps else 0
    stream = stream_of(seed, name_salt(anchor_name) ^ 0x6761707300000000)
    lengths = [float(len(rows_of)) for rows_of in members]
    rows_scores = mid_scores(lengths)
    latent: "list[float]" = []
    owners: "list[tuple[int, int]]" = []
    keep = math.sqrt(max(0.0, 1.0 - pace_share))
    rows_term = float(typing.cast(float, gaps["rows_term"])) if "rows_term" in gaps else 0.0
    for p in range(len(members)):
        mixed = pace_rows * rows_scores[p] + math.sqrt(max(0.0, 1.0 - pace_rows * pace_rows)) * next_normal(stream)
        pace = rows_term * rows_scores[p] + math.sqrt(pace_share) * mixed
        noise = 0.0
        for place in range(1, len(members[p])):
            shock = next_normal(stream)
            noise = shock if place == 1 else lag * noise + math.sqrt(max(0.0, 1.0 - lag * lag)) * shock
            latent += [pace + keep * noise]
            owners += [(p, place)]
    if not latent:
        return
    order = [at for _score, at in sorted((latent[at], at) for at in range(len(latent)))]
    drawn = [0.0 for _at in latent]
    last_point = len(grid) - 1
    for rank in range(len(order)):
        # The nearest point of the gaps' quantile function: every gap drawn is a gap the real table holds.
        drawn[order[rank]] = grid[min(last_point, int((rank + 0.5) / len(order) * last_point + 0.5))]
    gap_of: "dict[tuple[int, int], int]" = {}
    for at in range(len(owners)):
        gap_of[owners[at]] = floor_of(drawn[at] + 0.5)
    span_of = _spans_drawn(gaps, members, rows_scores, seed, anchor_name)
    anchor_cells = work[anchor_name]
    others = [name for name in dates if name != anchor_name and name in work]
    starts = _first_days(gaps, anchor_cells, members, rows_scores, seed, anchor_name)
    firsts: "dict[int, Moment]" = {}
    planned: "dict[int, list[int]]" = {}
    for p in range(len(members)):
        rows_of = members[p]
        found_first = moment_of(anchor_cells[rows_of[0]]) if not _absent(anchor_cells[rows_of[0]]) else None
        if found_first is None:
            continue
        firsts[p] = Moment(starts[p], found_first.kind, found_first.joint) if p in starts else found_first
        steps = [gap_of[(p, place)] for place in range(1, len(rows_of))]
        total = sum(steps)
        if p in span_of and total > 0:
            # The patient's gaps scaled to the pace it drew (its span its pace times its gaps), the gaps' shape within
            # the patient kept.
            target = span_of[p] * len(steps)
            steps = [(step * target) // total for step in steps]
        planned[p] = steps
    # THE GAPS' OWN SHAPE AGAIN: every scaled gap set by its rank among all of them to the real gaps' quantile function
    # (the nearest point), so the gaps hold the real shape exactly while each patient keeps its pace by rank.
    ranked = sorted((planned[p][k], p, k) for p in sorted(planned) for k in range(len(planned[p])))
    for rank in range(len(ranked)):
        _value, p, k = ranked[rank]
        planned[p][k] = floor_of(grid[min(last_point, int((rank + 0.5) / len(ranked) * last_point + 0.5))] + 0.5)
    if span_most > 0:
        _within_spans(planned, span_most)
    moments_of: "dict[int, list[int]]" = {}
    for p in sorted(planned):
        first = firsts[p]
        steps = planned[p]
        total = sum(steps)
        if span_most > 0 and total > span_most:
            # Still past the longest span a real patient holds where no swap could take it in: its gaps drawn closer,
            # in proportion.
            steps = [(step * span_most) // total for step in steps]
        if first.kind == KIND_DATE:
            steps = [floor_of(step / SECONDS_A_DAY + 0.5) * SECONDS_A_DAY for step in steps]
        moments = [first.seconds]
        for step in steps:
            moments += [moments[-1] + step]
        overshoot = moments[-1] - last_allowed
        if overshoot > 0:
            # Past the real table's last date: the whole series moved earlier, never before its first date.
            shift = min(overshoot, max(0, moments[0] - first_allowed))
            if first.kind == KIND_DATE:
                shift = (shift // SECONDS_A_DAY) * SECONDS_A_DAY
            moments = [moment - shift for moment in moments]
        moments_of[p] = moments
    # THE REAL CALENDAR: a date anchor's moments set, by their rank among all of them, to the real moments' quantile
    # function (whole days between its points), so the visits a day, a month and a year are the real ones; within a
    # patient the order stands and a gap moves only by the calendar's local stretch.
    if "calendar" in gaps and all(firsts[p].kind == KIND_DATE for p in moments_of):
        calendar = list(_floats(gaps["calendar"]))
        for round_ in range(CALENDAR_ROUNDS):
            if round_:
                # The gaps the calendar left set back to their exact shape by rank, each patient from its first day.
                _gaps_by_rank(moments_of, grid)
            flat = sorted((moments_of[p][k], p, k) for p in sorted(moments_of) for k in range(len(moments_of[p])))
            for rank in range(len(flat)):
                _moment, p, k = flat[rank]
                value = _from_grid(calendar, (rank + 0.5) / len(flat))
                moments_of[p][k] = floor_of(value / SECONDS_A_DAY + 0.5) * SECONDS_A_DAY
    for p in sorted(moments_of):
        rows_of = members[p]
        first = firsts[p]
        moments = moments_of[p]
        for place in range(len(rows_of)):
            row = rows_of[place]
            old = moment_of(anchor_cells[row]) if not _absent(anchor_cells[row]) else None
            if first.kind == KIND_DATE:
                moments[place] = (moments[place] // SECONDS_A_DAY) * SECONDS_A_DAY
            new_text = moment_text(moments[place], first.kind, first.joint)
            if old is not None:
                moved = moments[place] - old.seconds
                for name in others:
                    cell = work[name][row]
                    other = moment_of(cell) if not _absent(cell) else None
                    if other is not None:
                        work[name][row] = moment_text(other.seconds + moved, other.kind, other.joint)
            anchor_cells[row] = new_text


def _gaps_by_rank(moments_of: "dict[int, list[int]]", grid: "list[float]") -> None:
    """Every patient's gaps set by their rank among all to the real gaps' quantile function (whole days), each patient's moments rebuilt from its first."""
    last_point = len(grid) - 1
    ranked = sorted((moments_of[p][k + 1] - moments_of[p][k], p, k) for p in sorted(moments_of)
                    for k in range(len(moments_of[p]) - 1))
    steps: "dict[int, list[int]]" = {}
    for p in moments_of:
        steps[p] = [0 for _k in range(len(moments_of[p]) - 1)]
    for rank in range(len(ranked)):
        _gap, p, k = ranked[rank]
        value = grid[min(last_point, int((rank + 0.5) / len(ranked) * last_point + 0.5))]
        steps[p][k] = floor_of(value / SECONDS_A_DAY + 0.5) * SECONDS_A_DAY
    for p in moments_of:
        rebuilt = [moments_of[p][0]]
        for step in steps[p]:
            rebuilt += [rebuilt[-1] + step]
        moments_of[p] = rebuilt


def _heap_up(heap: "list[tuple[int, int, int]]", at: int) -> None:
    while at > 0:
        parent = (at - 1) // 2
        if heap[parent] <= heap[at]:
            return
        heap[parent], heap[at] = heap[at], heap[parent]
        at = parent


def _heap_down(heap: "list[tuple[int, int, int]]", size: int) -> None:
    at = 0
    while True:
        left = 2 * at + 1
        right = left + 1
        least = at
        if left < size and heap[left] < heap[least]:
            least = left
        if right < size and heap[right] < heap[least]:
            least = right
        if least == at:
            return
        heap[least], heap[at] = heap[at], heap[least]
        at = least


def _heap_push(heap: "list[tuple[int, int, int]]", size: int, entry: "tuple[int, int, int]") -> int:
    """`entry` put into the heap of `size` entries (the list kept, grown only where it is full); the new size."""
    if size < len(heap):
        heap[size] = entry
    else:
        heap += [entry]
    _heap_up(heap, size)
    return size + 1


def _within_spans(planned: "dict[int, list[int]]", span_most: int) -> None:
    """Each patient past the longest real span gives its largest gap, in turn, for the smallest gap of the patient with the most room that can take it (the smallest place among equal room): the gaps stay the same cells (their shape exact) and the spans come within the real longest.

    The patients with room stand in a binary heap of (minus their room,
    their place, a version), a patient's older entries passed over once
    its room moves, so each swap reads a few entries, not every patient.
    """
    spans: "dict[int, int]" = {}
    smallest: "dict[int, tuple[int, int]]" = {}
    version: "dict[int, int]" = {}
    heap: "list[tuple[int, int, int]]" = []
    size = 0
    for q in planned:
        spans[q] = sum(planned[q])
        version[q] = 0
        if planned[q]:
            smallest[q] = min((planned[q][k], k) for k in range(len(planned[q])))
    for q in sorted(planned):
        if planned[q] and spans[q] < span_most:
            size = _heap_push(heap, size, (spans[q] - span_most, q, 0))

    over = [p for _span, p in sorted((-spans[p], p) for p in planned if spans[p] > span_most)]
    for p in over:
        tries = 0
        while spans[p] > span_most and tries < 4 * len(planned[p]) + 4:
            tries += 1
            large = max((planned[p][k], k) for k in range(len(planned[p])))
            held: "list[tuple[int, int, int]]" = []
            found: "tuple[int, int] | None" = None
            while size > 0:
                top = heap[0]
                size -= 1
                heap[0] = heap[size]
                _heap_down(heap, size)
                _negative, q, seen = top
                if seen != version[q]:
                    continue
                small = smallest[q]
                if q != p and small[0] < large[0] and spans[q] - small[0] + large[0] <= span_most:
                    found = (q, small[1])
                    break
                held += [top]
            for entry in held:
                size = _heap_push(heap, size, entry)
            if found is None:
                break
            q, k = found
            given = planned[p][large[1]]
            taken = planned[q][k]
            planned[p][large[1]] = taken
            planned[q][k] = given
            spans[p] += taken - given
            spans[q] += given - taken
            smallest[q] = min((planned[q][j], j) for j in range(len(planned[q])))
            smallest[p] = min((planned[p][j], j) for j in range(len(planned[p])))
            for moved in (q, p):
                version[moved] += 1
                if planned[moved] and spans[moved] < span_most:
                    size = _heap_push(heap, size, (spans[moved] - span_most, moved, version[moved]))


def _spans_drawn(gaps: "dict[str, object]", members: "list[list[int]]", rows_scores: "list[float]", seed: int,
                 anchor_name: str) -> "dict[int, int]":
    """Each patient of two rows or more's pace (its mean gap): drawn by rank from the real paces, tied to the patient's rows as the real ones are."""
    if "paces" not in gaps or "pace_tie" not in gaps:
        return {}
    grid = list(_floats(gaps["paces"]))
    tie = _bounded(float(typing.cast(float, gaps["pace_tie"])), -CORR_MOST, CORR_MOST)
    stream = stream_of(seed, name_salt(anchor_name) ^ 0x7370616E73000000)
    several = [p for p in range(len(members)) if len(members[p]) >= 2]
    latent = [tie * rows_scores[p] + math.sqrt(max(0.0, 1.0 - tie * tie)) * next_normal(stream) for p in several]
    order = [several[at] for _score, at in sorted((latent[at], at) for at in range(len(several)))]
    out: "dict[int, int]" = {}
    for rank in range(len(order)):
        out[order[rank]] = floor_of(_from_grid(grid, (rank + 0.5) / len(order)) + 0.5)
    return out


def _first_days(gaps: "dict[str, object]", anchor_cells: "list[str]", members: "list[list[int]]",
                rows_scores: "list[float]", seed: int, anchor_name: str) -> "dict[int, int]":
    """Each patient's first day where the anchor is a date of days: drawn by rank from the real first days (between the quantile function's points, whole days), tied to the patient's rows as the real ones are; {} for a clock, whose moments stay the walk's."""
    if "starts" not in gaps or "start_rows" not in gaps:
        return {}
    kinds: "list[str]" = []
    for rows_of in members:
        cell = anchor_cells[rows_of[0]]
        moment = moment_of(cell) if not _absent(cell) else None
        if moment is not None:
            kinds += [moment.kind]
    if not kinds or any(kind != KIND_DATE for kind in kinds):
        return {}
    grid = list(_floats(gaps["starts"]))
    tie = _bounded(float(typing.cast(float, gaps["start_rows"])), -CORR_MOST, CORR_MOST)
    stream = stream_of(seed, name_salt(anchor_name) ^ 0x6669727374730000)
    latent = [tie * rows_scores[p] + math.sqrt(max(0.0, 1.0 - tie * tie)) * next_normal(stream) for p in range(len(members))]
    order = [p for _score, p in sorted((latent[p], p) for p in range(len(members)))]
    out: "dict[int, int]" = {}
    for rank in range(len(order)):
        value = _from_grid(grid, (rank + 0.5) / len(order))
        out[order[rank]] = floor_of(value / SECONDS_A_DAY + 0.5) * SECONDS_A_DAY
    return out


def _times_of(axis: str, time_spread: float, work: "dict[str, list[str]]", members: "list[list[int]]",
              anchor_name: str, rows: int) -> "list[float]":
    times = [0.0 for _row in range(rows)]
    for rows_of in members:
        start: "int | None" = None
        for place in range(len(rows_of)):
            row = rows_of[place]
            if axis == AXIS_YEARS and anchor_name in work:
                cell = work[anchor_name][row]
                moment = moment_of(cell) if not _absent(cell) else None
                if moment is not None and start is None:
                    start = moment.seconds
                value = (moment.seconds - start) / SECONDS_A_YEAR if moment is not None and start is not None else 0.0
            else:
                value = float(place)
            times[row] = value / time_spread
    return times


def _patient_columns_of(zone: "dict[str, object]") -> "list[PatientColumn]":
    out: "list[PatientColumn]" = []
    listed = zone["patient_columns"] if "patient_columns" in zone else []
    if not isinstance(listed, list):
        return out
    for one in listed:
        if not isinstance(one, dict):
            continue
        levels = one["levels"]
        out += [PatientColumn(_text(one["column"]), _text(one["kind"]),
                          tuple(_text(level) for level in (levels if isinstance(levels, list) else [])),
                          float(typing.cast(float, one["centre"])), float(typing.cast(float, one["spread"])))]
    return out


def _patient_cells(patient_columns: "list[PatientColumn]", work: "dict[str, list[str]]", members: "list[list[int]]") -> "list[list[str]]":
    out: "list[list[str]]" = []
    for rows_of in members:
        line: "list[str]" = []
        for patient_column in patient_columns:
            found = ""
            if patient_column.column in work:
                for row in rows_of:
                    if not _absent(work[patient_column.column][row]):
                        found = _bare(work[patient_column.column][row])
                        break
            line += [found]
        out += [line]
    return out


def _shaped(shape: "list[float]", normal: float) -> float:
    """A random effect's standardized value at a normal draw: its shape read at the shares the shape holds its points
    at, `(k + 1/2) / SHAPE_GRID` (`_shape`), and past the shape's two ends its end point plus the draw's distance
    past that end's own normal score (lane STATS-B).

    The shape had been read as an even grid from 0 to 1 (`_from_grid`): every draw then fell between the shape's
    first and last points, the 0.5 per cent tails of the predictions on each side were never drawn and the middle
    was spread over the whole range, so a standard normal shape was drawn with a variance of 0.925, every patient's
    level and slope about 4 per cent short in spread: the clinic visits' twin held an intraclass correlation of
    0.742 to 0.749 against the real 0.756 to 0.761 (K-BC-14, family F11), as a variance short by 7.5 per cent gives.
    """
    count = len(shape)
    if count < 2:
        return shape[0] if shape else normal
    place = chain_walk.normal_cdf(normal) * count - 0.5
    if place <= 0.0:
        return shape[0] + min(0.0, normal - chain_walk.normal_score(0.5 / count))
    if place >= count - 1:
        return shape[count - 1] + max(0.0, normal - chain_walk.normal_score(1.0 - 0.5 / count))
    below = int(place)
    part = place - below
    return shape[below] + (shape[below + 1] - shape[below]) * part


def once_a_value(cells: "list[str]") -> "list[str]":
    """The same cells, each different text held once (lane W5-2M): a list of pointers to one object a value.

    A twin column read back from its held form (`twinstore.column_cells`)
    is a new text object a cell, about fifty bytes beside its characters;
    held this way a column of 2,000,000 rows costs its pointers, eight
    bytes a row, and one object for each different value. Equal cells stay
    equal and every cell reads as it did, so nothing that reads the list by
    value can tell the two apart. A fixed function of the cells; raises
    nothing.
    """
    first: "dict[str, str]" = {}
    out: "list[str]" = []
    for cell in cells:
        if cell not in first:
            first[cell] = cell
        out += [first[cell]]
    return out


@dataclasses.dataclass
class LatentStore:
    """A number column's latent scores, a row each, held as their binary64 bits (lane W5-2M): eight bytes and one a row.

    The repeated numbers are dealt by latent scores drawn for every column
    at once, each patient's levels and each row's shocks correlated across
    the columns, so every column's scores stand together until the last
    is drawn. Held as a dictionary of floats a column (about eighty-five
    bytes a row), the scores of 27 columns at 2,000,000 rows took about
    4.6 GB; held here, about 490 MB. `latent_put` keeps a score exactly
    (its sign, exponent and fraction, by exact arithmetic, -0.0 apart from
    0.0; an infinity or a value that is not a number kept beside, as it
    is); `latent_scores` gives back the dictionary the dealing reads, every
    row that holds one with the very value put, in rising row order.
    """

    bits: bytearray
    present: bytearray
    odd: "dict[int, float]"


def latent_store(rows: int) -> LatentStore:
    """An empty store of ``rows`` rows. Raises nothing for rows of nought or more."""
    return LatentStore(bytearray(8 * rows), bytearray(rows), {})


_FRACTION_BITS = (1 << 52) - 1


def _bits_of(value: float) -> int:
    """A finite binary64 value's 64 bits (sign, exponent, fraction) by exact arithmetic; the sign read off its spelling."""
    sign = 1 if value < 0.0 or (value == 0.0 and repr(value)[0] == "-") else 0
    magnitude = -value if sign else value
    if magnitude == 0.0:
        return sign << 63
    fraction, exponent = math.frexp(magnitude)
    if exponent >= -1021:
        return (sign << 63) | ((exponent + 1022) << 52) | (int(fraction * _TWO_53) - (1 << 52))
    return (sign << 63) | int(math.ldexp(fraction, exponent + 1074))


def _float_of(bits: int) -> float:
    """The finite binary64 value of 64 bits `_bits_of` wrote, by exact arithmetic."""
    sign = -1.0 if bits >> 63 else 1.0
    exponent = (bits >> 52) & 2047
    fraction = bits & _FRACTION_BITS
    if exponent == 0:
        return sign * math.ldexp(float(fraction), -1074)
    return sign * math.ldexp(float(fraction + (1 << 52)), exponent - 1075)


def latent_put(store: LatentStore, row: int, value: float) -> None:
    """Keep ``value`` as row ``row``'s score (a later put replaces an earlier). Raises IndexError for a row outside the store."""
    if not math.isfinite(value):
        store.odd[row] = value
        store.present[row] = 2
        return
    bits = _bits_of(value)
    at = 8 * row
    for place in range(8):
        store.bits[at + place] = (bits >> (8 * place)) & 255
    store.present[row] = 1
    if row in store.odd:
        del store.odd[row]


def latent_scores(store: LatentStore) -> "dict[int, float]":
    """Every row's score that was put, as a dictionary in rising row order, each the value put; the store is emptied."""
    out: "dict[int, float]" = {}
    bits = store.bits
    present = store.present
    for row in range(len(present)):
        if present[row] == 1:
            at = 8 * row
            out[row] = _float_of(bits[at] | (bits[at + 1] << 8) | (bits[at + 2] << 16) | (bits[at + 3] << 24)
                                 | (bits[at + 4] << 32) | (bits[at + 5] << 40) | (bits[at + 6] << 48)
                                 | (bits[at + 7] << 56))
        elif present[row] == 2:
            out[row] = store.odd[row]
    store.bits = bytearray()
    store.present = bytearray()
    store.odd = {}
    return out


def _deal(cells: "list[str]", latent: "dict[int, float]") -> "list[str]":
    """The column's numeric cells dealt to its numeric rows in the order of the rows' latent scores (the cells themselves kept)."""
    rows = sorted(latent)
    values = [row for _value, row in sorted((typing.cast(float, _number(cells[row])), row) for row in rows)]
    takers = [row for _score, row in sorted((latent[row], row) for row in rows)]
    out = list(cells)
    for rank in range(len(rows)):
        out[takers[rank]] = cells[values[rank]]
    return out


# -- a patient who stands alone on a scale (plan P4-D915) --------------------------------------------

# The steps a scale's numbers may be written in, in units of their last place, and the share of its cells on one.
ALONE_STEPS = (1000, 500, 250, 200, 100, 50, 25, 20, 10, 5, 2)
ALONE_ON_STEP = 0.95
# ...the most places after the decimal mark; how far a number may move, as a part of itself (one in twenty, as two readings
# of one day differ) and the steps it may move however small it is; and how many places are tried for it.
ALONE_PLACES = 4
ALONE_OF_ITSELF = 20
ALONE_STEPS_NEAR = 3
ALONE_TRIED = 200
# A column on which more patients than this stand alone, and more than one in so many, is no scale of measurements.
ALONE_FEW = 10
ALONE_ONE_IN = 20


def lonely_numbers_moved(
    cells: "list[str]", owners: "list[int]", seed: int, comma: bool = False, codes: "typing.Collection[str]" = (),
) -> "list[str] | None":
    """A finished column of numbers with the numbers of each patient who stands alone on its scale written as numbers
    nobody has (plan P4-D915); None where nobody does, or none of his can move.

    WHY. A column's own cells are dealt out by rank (`_deal`), so the heaviest made-up patient takes the heaviest
    weights. Where one real patient stands alone at the end of the scale -- five weights of 134.6 to 141.1, the next
    patient's at 131 -- all five went to one made-up patient in three twins of four: a real patient's weights, whole.

    WHO. ``owners`` holds each row's patient. A patient of two different numbers or more, between whose lowest and
    highest stand fewer cells of others than of his own. WHAT. Each number that he holds becomes, on every
    cell that holds it, one that nobody holds, up to half of the way to the next number of the column and to the nearest
    of his own, and by one twentieth of itself at most (`_numbers_beside`). So no two cells change their order, every
    rank and every tie by rank stands, and a change from one visit to the next stays of its size. The column's lowest and
    highest number stay, and so does a number with no free place beside it, as among whole numbers that follow each
    other. Every other cell stands as it is.

    WHERE MANY STAND ALONE -- more than `ALONE_FEW` patients and more than one in `ALONE_ONE_IN` -- nothing moves: the
    numbers are a clock's (the minutes since a study began) or a running number's, each patient's own stretch of it,
    and the time from one row to the next is what a study reads; or fewer than a hundred patients hold any.

    ``codes`` are the spellings that stand for an empty cell. A number is read with the unit behind it (`_scale_cell`) and
    written in its own form. Guarantees: a fixed function of the arguments; a few readings of the cells, one sort of the
    different numbers. Raises TypeError for a cell that is not text. No I/O.
    """
    mark = "," if comma else "."
    read: "dict[str, tuple[int, int, int, int] | None]" = {}
    rows: "list[int]" = []
    numbers: "list[tuple[int, int, int, int]]" = []
    last = 0
    for row in range(len(cells)):
        cell = cells[row]
        if cell not in read:
            read[cell] = _scale_cell(cell, mark, codes)
        number = read[cell]
        if number is not None:
            rows += [row]
            numbers += [number]
            last = max(last, number[1])
    endings = [10 ** (last - number[1]) for number in numbers]
    # ...one stream for every column, so a column copied into a second one stays its copy.
    moved = _numbers_beside([numbers[at][0] * endings[at] for at in range(len(numbers))], endings, 10 ** last,
                            [owners[row] for row in rows], stream_of(seed, name_salt("a patient alone")))
    if not moved:
        return None
    out = list(cells)
    for at in range(len(numbers)):
        figures, places, begins, ends = numbers[at]
        unit = figures * endings[at]
        if unit not in moved:
            continue
        written = f"{abs(moved[unit]) // endings[at]:0{places + 1}d}"
        if places:
            written = f"{written[:-places]}{mark}{written[-places:]}"
        out[rows[at]] = f"{cells[rows[at]][:begins]}{written}{cells[rows[at]][ends:]}"
    return out


def _scale_cell(cell: str, mark: str, codes: "typing.Collection[str]") -> "tuple[int, int, int, int] | None":
    """A cell that begins with one number and holds no second one, bare or with a unit behind it: its figures as one
    signed whole number, its places after the decimal ``mark``, and where its figures begin and end in the cell. None for
    any other text (`text-1`, `>500`), one of the ``codes`` and a number of more than `ALONE_PLACES` places."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    if cell.strip() in codes:
        return None
    begins, ends = 0, len(cell)
    while begins < ends and not "0" <= cell[begins] <= "9":
        begins += 1
    while ends > begins and not "0" <= cell[ends - 1] <= "9":
        ends -= 1
    middle = ends
    for at in range(begins, ends):
        if cell[at] == mark and middle == ends:
            middle = at
        elif not "0" <= cell[at] <= "9":
            return None
    sign, whole, rest = cell[:begins].strip(), cell[begins:middle], cell[middle + 1:ends]
    if sign not in ("", "-") or not whole or (len(whole) > 1 and whole[0] == "0") or len(rest) > ALONE_PLACES:
        return None
    figures = -int(whole + rest) if sign else int(whole + rest)
    return figures, len(rest), begins, ends


def _scale_step(ordered: "list[int]", counts: "dict[int, int]") -> int:
    """The step a scale's numbers are written in, in units of their last place, read of its different numbers, lowest
    first, and each one's cells; 0 where they are a few numbers far apart -- tablets of 325 and 500 mg, titres, codes -- and
    no scale: a number between two of them would be one that cannot be.

    A SCALE holds, between the tenth and the ninetieth percentile of its cells but the commonest number's, at least half
    of the places that as many cells would hold were they dealt to them at random."""
    total = 0
    commonest = ordered[0]
    for unit in ordered:
        total += counts[unit]
        if counts[unit] > counts[commonest]:
            commonest = unit
    step = 1
    for each in ALONE_STEPS:
        on = 0
        for unit in ordered:
            if unit % each == 0:
                on += counts[unit]
        if on >= ALONE_ON_STEP * total:
            step = each
            break
    others = total - counts[commonest]
    passed = cells = 0
    held: "list[int]" = []
    for unit in ordered:
        if unit == commonest:
            continue
        before = passed
        passed += counts[unit]
        if 10 * passed >= others and 10 * before <= 9 * others:
            cells += counts[unit]
            held += [unit]
    if not held:
        return 0
    places = (held[-1] - held[0]) // step + 1
    return step if 2 * len(held) * (cells + places) >= cells * places else 0


def _numbers_beside(units: "list[int]", endings: "list[int]", whole: int, owners: "list[int]",
                    state: "list[int]") -> "dict[int, int]":
    """What each number of the patients who stand alone becomes (`lonely_numbers_moved`), in units of the scale's last
    place, ``whole`` of them to one: ``endings`` holds the units of the last place each cell is written to."""
    counts: "dict[int, int]" = {}
    coarsest: "dict[int, int]" = {}
    spans: "dict[int, list[int]]" = {}
    for at in range(len(units)):
        unit = units[at]
        if unit not in counts:
            counts[unit] = coarsest[unit] = 0
        counts[unit] += 1
        coarsest[unit] = max(coarsest[unit], endings[at])
        if owners[at] not in spans:
            spans[owners[at]] = [0, unit, unit]
        his = spans[owners[at]]
        his[0] += 1
        his[1] = min(his[1], unit)
        his[2] = max(his[2], unit)
    ordered = sorted(counts)
    place: "dict[int, int]" = {}
    before = [0]
    for at in range(len(ordered)):
        place[ordered[at]] = at
        before += [before[at] + counts[ordered[at]]]
    own: "dict[int, dict[int, int]]" = {}
    for owner in spans:
        cells, lowest, highest = spans[owner]
        if lowest < highest and before[place[highest] + 1] - before[place[lowest]] < 2 * cells:
            own[owner] = {}
    several = sum(1 for owner in spans if spans[owner][1] < spans[owner][2])
    step = _scale_step(ordered, counts) if own and len(own) <= max(ALONE_FEW, several // ALONE_ONE_IN) else 0
    if not step:
        return {}
    for at in range(len(units)):
        if owners[at] in own:
            numbers = own[owners[at]]
            numbers[units[at]] = numbers[units[at]] + 1 if units[at] in numbers else 1
    moved: "dict[int, int]" = {}
    taken: "set[int]" = set()
    for owner in own:
        numbers = own[owner]
        listed = sorted(numbers)
        drift = 0
        for at in range(len(listed)):
            unit = listed[at]
            ending = coarsest[unit]
            if unit in (ordered[0], ordered[-1]):
                continue
            nearest = min(abs(listed[other] - unit) for other in (at - 1, at + 1) if 0 <= other < len(listed))
            # ...up and down in turn, so that his average stands.
            first = 1 if drift < 0 or (drift == 0 and next_uniform(state) < 0.5) else -1
            for side in (first, -first):
                way = abs(ordered[place[unit] + side] - unit) // 2
                most = min(way, max(ALONE_STEPS_NEAR * step, min(nearest // 2, abs(unit) // ALONE_OF_ITSELF)))
                free: "list[int]" = []
                # ...by the coarsest step the number itself stands on: 1,500 becomes 1,450 and not 1,447.
                for each in (*ALONE_STEPS, 1):
                    if free or each % step or unit % each:
                        continue
                    steps = most // each
                    begin = steps - int(next_uniform(state) * ((steps + 1) // 2))
                    offers = [unit + side * each * many for many in (*range(begin, max(0, begin - ALONE_TRIED), -1),
                                                                     *range(begin + 1, min(steps, begin + ALONE_TRIED) + 1))]
                    # ...and none that ends in a nought its column would leave out (`135` for 135.0).
                    free = [offer for offer in offers if offer not in taken and offer % ending == 0 and offer * unit > 0
                            and (ending == whole or offer // ending % 10 or not unit // ending % 10)]
                if free:
                    moved[unit] = free[0]
                    taken |= {free[0]}
                    drift += (free[0] - unit) * numbers[unit]
                    break
    return moved


def _with_an_atom(cells: "list[str]") -> bool:
    """Whether one value holds at least `ATOM_SHARE` of a number column's present cells (lane W5-PL); a fixed function of the cells."""
    counts: "dict[str, int]" = {}
    present = 0
    for cell in cells:
        if _absent(cell):
            continue
        value = _number(cell)
        text = f"{value}" if value is not None else _bare(cell)
        counts[text] = counts[text] + 1 if text in counts else 1
        present += 1
    if not present:
        return False
    most = 0
    for text in counts:
        most = max(most, counts[text])
    return most >= ATOM_SHARE * present


def _numbers_dealt(zone: "dict[str, object]", work: "dict[str, list[str]]", members: "list[list[int]]",
                   fixed: "list[str]", anchor_name: str, seed: int, held: "frozenset[str]" = frozenset(),
                   waiting: "dict[str, LatentStore | None] | None" = None) -> None:
    """The repeated numbers dealt along the patient; each one ``waiting`` names is left as it stands and its scores are put there, one for every row: it goes with a yes/no not dealt yet (plan P4-D671)."""
    later: "dict[str, LatentStore | None]" = waiting if waiting is not None else {}
    entries = [entry for entry in typing.cast("list[dict[str, object]]", zone["numbers"])
               if isinstance(entry, dict) and _text(entry["column"]) in work and _text(entry["column"]) not in held
               and not _with_an_atom(work[_text(entry["column"])])]
    if not entries:
        return
    patient_columns = _patient_columns_of(zone)
    patient_cells = _patient_cells(patient_columns, work, members)
    rows_scores = mid_scores([float(len(rows_of)) for rows_of in members])
    size = len(entries)
    within = typing.cast("list[list[float]]", zone["within_corr"]) if "within_corr" in zone else []
    levels = typing.cast("list[list[float]]", zone["level_corr"]) if "level_corr" in zone else []
    # The patient draws: each column's level and slope, the levels correlated across columns.
    joint = [[0.0 for _b in range(2 * size)] for _a in range(2 * size)]
    for a in range(2 * size):
        joint[a][a] = 1.0
    listed = typing.cast("list[dict[str, object]]", zone["numbers"])
    places = [at for entry in entries for at in range(len(listed)) if listed[at] is entry]
    for a in range(size):
        corr = float(typing.cast(float, entries[a]["corr"]))
        joint[a][size + a] = corr
        joint[size + a][a] = corr
        for b in range(a + 1, size):
            value = levels[places[a]][places[b]] if len(levels) > max(places[a], places[b]) else 0.0
            joint[a][b] = value
            joint[b][a] = value
    rows_ties = [[1.0 if a == b else (within[places[a]][places[b]] if len(within) > max(places[a], places[b]) else 0.0)
                  for b in range(size)] for a in range(size)]
    read = [_read_entry(entry) for entry in entries]
    stream = stream_of(seed, 0x6E756D6265727300)
    # THE SCORES HELD AS BITS (lane W5-2M): every column's scores stand until the last is drawn, each column's in a
    # store of eight bytes a row, given back as the dictionary `_deal` reads one column at a time.
    latent = [latent_store(len(work[entry_read.column])) for entry_read in read]
    # ...AND THE COLUMNS DEALT HELD COMPACTLY WHILE THEY ARE DRAWN (lane W5-2M): the draw reads of a dealt column
    # only which rows hold a number, a byte a row here, so each is held as the twin holds its columns
    # (`twinstore.held_column`) until it is dealt, and read back then, each value once. The anchor, which the draw
    # reads, stays as it is.
    from synthtwin import twinstore

    present: "dict[str, bytearray]" = {}
    packed: "dict[str, twinstore.HeldColumn]" = {}
    for entry_read in read:
        name = entry_read.column
        if name not in present:
            present[name] = bytearray(0 if _number(cell) is None and name not in later else 1 for cell in work[name])
            if name != anchor_name:
                packed[name] = twinstore.held_column(work[name])
                work[name] = []
    inner = rows_ties
    mixing: "tuple[list[list[float]], list[list[float]]] | None" = None
    if size > 1 and "inside_corr" in zone:
        kept = typing.cast("list[list[float]]", zone["inside_corr"])
        inside = [[1.0 if a == b else kept[places[a]][places[b]] for b in range(size)] for a in range(size)]
        times = _times_read(read, entries, work, members, anchor_name)
        joint, inner = _ties_worked_out(read, times, [line[:size] for line in joint[:size]], inside)
        joint, inner = positive_correlation(joint), positive_correlation(inner)
        mixing = _put_right(_spread_of(read, times, joint, inner, False), _spread_of(read, times, joint, inner, True),
                            rows_ties, inside)
    else:
        joint = _slopes_with_levels(joint)
    joint_lower = cholesky(positive_correlation(joint), 1e-9)
    inner_lower = cholesky(positive_correlation(inner), 1e-9)
    noises = [0.0 for _entry in entries]
    kinds = [_text(entry["axis"]) for entry in entries]
    spreads = [float(typing.cast(float, entry["time_spread"])) for entry in entries]
    for p in range(len(members)):
        mixed = _times_lower(joint_lower, [next_normal(stream) for _k in range(2 * size)])
        level = [_shaped(read[a].level_shape, mixed[a]) * read[a].level_sd for a in range(size)]
        slope = [_shaped(read[a].slope_shape, mixed[size + a]) * read[a].slope_sd for a in range(size)]
        times_of: "list[list[float]]" = []
        parts: "list[list[float]]" = []
        for place in range(len(members[p])):
            shocks = _times_lower(inner_lower, [next_normal(stream) for _k in range(size)])
            for a in range(size):
                lag = read[a].lag
                noises[a] = shocks[a] if place == 0 else lag * noises[a] + math.sqrt(max(0.0, 1.0 - lag * lag)) * shocks[a]
            here = {axis: _row_time(axis, work, members[p], place, anchor_name) for axis in set(kinds)}
            times_here = [here[kinds[a]] / spreads[a] for a in range(size)]
            times_of += [times_here]
            parts += [[level[a] + slope[a] * times_here[a] + read[a].noise_sd * noises[a] for a in range(size)]]
        if mixing is not None:
            parts = _patient_put_right(mixing, parts)
        for place in range(len(members[p])):
            row = members[p][place]
            for a in range(size):
                if not present[read[a].column][row]:
                    continue
                line = design_row(patient_columns, patient_cells[p], times_of[place][a], rows_scores[p], True)
                total = 0.0
                for k in range(len(line)):
                    total = total + read[a].coefficients[k] * line[k]
                latent_put(latent[a], row, total + parts[place][a])
    for a in range(size):
        name = read[a].column
        if name in packed:
            work[name] = once_a_value(twinstore.column_cells(packed[name]))
            del packed[name]
        if name in later:
            later[name] = latent[a]
            continue
        work[name] = _deal(work[name], latent_scores(latent[a]))


@dataclasses.dataclass(frozen=True)
class _ReadEntry:
    """A number entry's parts the generator reads on every row, read once."""

    column: str
    coefficients: "tuple[float, ...]"
    level_shape: "list[float]"
    slope_shape: "list[float]"
    level_sd: float
    slope_sd: float
    noise_sd: float
    lag: float
    corr: float


def _read_entry(entry: "dict[str, object]") -> _ReadEntry:
    return _ReadEntry(
            _text(entry["column"]), _floats(entry["coefficients"]), list(_floats(entry["level_shape"])),
            list(_floats(entry["slope_shape"])), float(typing.cast(float, entry["level_sd"])),
            float(typing.cast(float, entry["slope_sd"])), float(typing.cast(float, entry["noise_sd"])),
            _bounded(float(typing.cast(float, entry["lag1"])), LAG_LEAST, LAG_MOST),
            _bounded(float(typing.cast(float, entry["corr"])), -CORR_MOST, CORR_MOST),
        )


def _times_lower(lower: "list[list[float]] | None", draws: "list[float]") -> "list[float]":
    if lower is None:
        return draws
    out: "list[float]" = []
    for row in range(len(lower)):
        total = 0.0
        for k in range(row + 1):
            total = total + lower[row][k] * draws[k]
        out += [total]
    return out


@dataclasses.dataclass(frozen=True)
class _Times:
    """The twin's rows, as the ties are worked out on them (plan P4-D914): of each number its times' mean; of each two the mean of their times multiplied, of the times off their patient's mean multiplied, and what two noises whose shocks go together wholly share over the rows and off their patient's mean."""

    first: "list[float]"
    both: "list[list[float]]"
    inside: "list[list[float]]"
    noise: "list[list[float]]"
    noise_inside: "list[list[float]]"


def _times_read(read: "list[_ReadEntry]", entries: "list[dict[str, object]]", work: "dict[str, list[str]]",
                members: "list[list[int]]", anchor_name: str) -> _Times:
    """The twin's times on `TIES_READ_ON` patients spread over it, a row read once an axis, and its noises over every patient's number of rows."""
    size = len(read)
    spreads = [float(typing.cast(float, entry["time_spread"])) for entry in entries]
    kinds = [_text(entry["axis"]) for entry in entries]
    axes = sorted(set(kinds))
    held = 0.0
    sums = {axis: 0.0 for axis in axes}
    both = {(one, other): 0.0 for one in axes for other in axes}
    inside = {(one, other): 0.0 for one in axes for other in axes}
    for p in range(0, len(members), max(1, len(members) // TIES_READ_ON)):
        rows = members[p]
        count = float(max(1, len(rows)))
        held = held + count
        times = {axis: [_row_time(axis, work, rows, place, anchor_name) for place in range(len(rows))] for axis in axes}
        for one in axes:
            sums[one] = sums[one] + math.fsum(times[one])
            for other in axes:
                product = math.fsum([times[one][at] * times[other][at] for at in range(len(rows))])
                both[one, other] = both[one, other] + product
                inside[one, other] = inside[one, other] + product - math.fsum(times[one]) * math.fsum(times[other]) / count
    held = max(1.0, held)
    visits = [0 for _count in range(1 + max([len(rows) for rows in members]))]
    for rows in members:
        visits[len(rows)] += 1
    noises = [[_noises_together(read[a].lag, read[b].lag, visits) for b in range(size)] for a in range(size)]
    return _Times([sums[kinds[a]] / held / spreads[a] for a in range(size)],
                  [[both[kinds[a], kinds[b]] / held / spreads[a] / spreads[b] for b in range(size)] for a in range(size)],
                  [[inside[kinds[a], kinds[b]] / held / spreads[a] / spreads[b] for b in range(size)] for a in range(size)],
                  [[over for over, _off in line] for line in noises], [[off for _over, off in line] for line in noises])


def _noises_together(first: float, second: float, visits: "list[int]") -> "tuple[float, float]":
    """What two noises of these lags whose shocks go together wholly share over the rows, and over the rows off their patient's mean, where ``visits`` counts the patients of each number of rows."""
    step = math.sqrt((1.0 - first * first) * (1.0 - second * second))
    now, earlier, later = 1.0, 0.0, 0.0
    on_rows, on_all, rows, over, means = 0.0, 0.0, 0.0, 0.0, 0.0
    for count in range(1, len(visits)):
        if count > 1:
            earlier, later = second * (earlier + now), first * (later + now)
            now = first * second * now + step
        on_rows = on_rows + now
        on_all = on_all + now + earlier + later
        rows = rows + visits[count] * count
        over = over + visits[count] * on_rows
        means = means + visits[count] * on_all / count
    return over / max(1.0, rows), (over - means) / max(1.0, rows)


def _spread_of(read: "list[_ReadEntry]", times: _Times, joint: "list[list[float]]", noise: "list[list[float]]",
               inside: bool) -> "list[list[float]]":
    """The covariances of what the draw adds to each number's fixed part, its levels and slopes drawn by ``joint`` and its noise by ``noise``: over the rows, or, ``inside``, over the rows off their patient's mean."""
    size = len(read)
    out = [[0.0 for _b in range(size)] for _a in range(size)]
    for a in range(size):
        for b in range(size):
            x, y = read[a], read[b]
            slopes, noises = joint[size + a][size + b] * x.slope_sd * y.slope_sd, noise[a][b] * x.noise_sd * y.noise_sd
            if inside:
                out[a][b] = slopes * times.inside[a][b] + noises * times.noise_inside[a][b]
            else:
                out[a][b] = (joint[a][b] * x.level_sd * y.level_sd + joint[a][size + b] * x.level_sd * y.slope_sd * times.first[b]
                             + joint[size + a][b] * x.slope_sd * y.level_sd * times.first[a]
                             + slopes * times.both[a][b] + noises * times.noise[a][b])
    return out


def _ties_worked_out(read: "list[_ReadEntry]", times: _Times, levels: "list[list[float]]",
                     inside: "list[list[float]]") -> "tuple[list[list[float]], list[list[float]]]":
    """The table the patients' levels and slopes are drawn by, and the noises' (plan P4-D914).

    Inside a patient stand the slopes and the noises, and they go together
    alike there, unless the levels do so more strongly and the same way: two
    measures of one illness rise and fall together, so their slopes then go as
    their levels do and the noises take what is left.
    """
    size = len(read)
    own = [one.corr for one in read]
    nought, alike = ([[value for _b in range(size)] for _a in range(size)] for value in (0.0, 1.0))
    with_levels = _spread_of(read, times, _lines_together(alike, nought, own), nought, True)
    slopes = _spread_of(read, times, _lines_together(alike, alike, own), nought, True)
    noises = _spread_of(read, times, [line + line for line in nought + nought], alike, True)
    rests, left = ([[value for value in line] for line in inside] for _table in range(2))
    for a in range(size):
        for b in range(a):
            level, tie = levels[a][b], inside[a][b]
            if level * tie > 0.0 and abs(level) > abs(tie):
                rests[a][b] = tie + (level - tie) * min(1.0, tie / level / SLOPES_AS_LEVELS)
                rests[b][a] = rests[a][b]
    rests = _as_far_as_possible(inside, rests)
    for a in range(size):
        for b in range(a):
            over = math.sqrt((slopes[a][a] + noises[a][a]) * (slopes[b][b] + noises[b][b]))
            if noises[a][b] > 0.02 * over:
                rest = inside[a][b] * over - with_levels[a][b] * levels[a][b] - (slopes[a][b] - with_levels[a][b]) * rests[a][b]
                left[a][b] = left[b][a] = _bounded(rest / noises[a][b], -TIE_MOST, TIE_MOST)
    return _lines_together(levels, rests, own), _as_far_as_possible(inside, left)


def _as_far_as_possible(start: "list[list[float]]", aim: "list[list[float]]") -> "list[list[float]]":
    """The table of correlations nearest ``aim`` on the straight way from ``start`` that a draw has, in tenths of the way; ``start`` where none is."""
    for tenths in range(10, 0, -1):
        part = tenths / 10.0
        table = [[start[a][b] + part * (aim[a][b] - start[a][b]) for b in range(len(start))] for a in range(len(start))]
        if cholesky(table, 1e-9) is not None:
            return table
    return start


def _put_right(over: "list[list[float]]", inner: "list[list[float]]", rows: "list[list[float]]",
               inside: "list[list[float]]") -> "tuple[list[list[float]], list[list[float]]]":
    """What a patient's averages are multiplied by, and what its rows off them are (two lower triangles), so that numbers of the covariances ``over`` the rows and ``inner`` a patient go together by ``rows`` and ``inside`` there (plan P4-D914).

    The averages' ties are what the two leave. Two readings of one blood sample
    may be read as patients who differ for one and as visits that do for the
    other, and no averages that go together wholly then give the rows theirs:
    what is left is put right on both alike.

    A tie of exactly nought is one that is not known: hardly a row, or hardly a
    patient twice, holds both numbers, such as an ejection fraction and a BNP
    of other days (plan P4-D925). Their averages stay as the levels were drawn,
    what the rows' tie holds beyond that stands inside a patient, and where no
    row's tie is known none is asked for.
    """
    size = len(over)
    between = [[over[a][b] - inner[a][b] for b in range(size)] for a in range(size)]
    sd_over, sd_inner, sd_between = ([math.sqrt(max(0.0, table[a][a])) for a in range(size)] for table in (over, inner, between))
    aim, visit = ([[1.0 if a == b else table[a][b] for b in range(size)] for a in range(size)]
                  for table in ([[0.0 for _b in range(size)] for _a in range(size)], inside))
    for a in range(size):
        for b in range(size):
            if a != b and sd_between[a] > SPREAD_LEAST and sd_between[b] > SPREAD_LEAST:
                left = rows[a][b] * sd_over[a] * sd_over[b] - inside[a][b] * sd_inner[a] * sd_inner[b]
                if inside[a][b] == 0.0:
                    if rows[a][b] != 0.0 and sd_inner[a] > SPREAD_LEAST and sd_inner[b] > SPREAD_LEAST:
                        visit[a][b] = _bounded((left - between[a][b]) / sd_inner[a] / sd_inner[b], -TIE_MOST, TIE_MOST)
                    left = between[a][b]
                aim[a][b] = _bounded(left / sd_between[a] / sd_between[b], -TIE_MOST, TIE_MOST)
    averages, visits = _triangle_to(between, aim), _triangle_to(inner, visit)
    first, second = _seen_through(averages, between), _seen_through(visits, inner)
    whole = [[first[a][b] + second[a][b] for b in range(size)] for a in range(size)]
    sd_whole = [math.sqrt(max(0.0, whole[a][a])) for a in range(size)]
    asked = [[whole[a][b] / sd_whole[a] / sd_whole[b]
              if a != b and rows[a][b] == 0.0 and sd_whole[a] > SPREAD_LEAST and sd_whole[b] > SPREAD_LEAST else rows[a][b]
              for b in range(size)] for a in range(size)]
    last = _triangle_to(whole, asked)
    return _product(last, averages), _product(last, visits)


def _triangle_to(spread: "list[list[float]]", ties: "list[list[float]]") -> "list[list[float]]":
    """What numbers of the covariances ``spread`` are multiplied by (a lower triangle) so that each keeps its own spread and every two go together by ``ties``, or as near them as a draw has them all; one that hardly moves is left as it is."""
    size = len(spread)
    sd = [math.sqrt(max(0.0, spread[a][a])) for a in range(size)]
    alone = [[1.0 if a == b else 0.0 for b in range(size)] for a in range(size)]
    drawn, aim = ([[value for value in line] for line in alone] for _table in range(2))
    for a in range(size):
        for b in range(size):
            if a != b and sd[a] > SPREAD_LEAST and sd[b] > SPREAD_LEAST:
                drawn[a][b], aim[a][b] = spread[a][b] / sd[a] / sd[b], ties[a][b]
    drawn = positive_correlation(drawn)
    lower, aim_lower = cholesky(drawn, 1e-9), cholesky(_as_far_as_possible(drawn, aim), 1e-9)
    if lower is None or aim_lower is None:
        return alone
    out = [[0.0 for _b in range(size)] for _a in range(size)]
    for a in range(size):
        for b in range(a, -1, -1):
            total = aim_lower[a][b]
            for k in range(b + 1, a + 1):
                total = total - out[a][k] * lower[k][b]
            out[a][b] = total / lower[b][b]
    return [[alone[a][b] if a == b and not sd[a] > SPREAD_LEAST else out[a][b] * sd[a] / max(sd[b], SPREAD_LEAST)
             for b in range(size)] for a in range(size)]


def _product(first: "list[list[float]]", second: "list[list[float]]") -> "list[list[float]]":
    size = len(first)
    return [[math.fsum([first[a][k] * second[k][b] for k in range(size)]) for b in range(size)] for a in range(size)]


def _seen_through(triangle: "list[list[float]]", spread: "list[list[float]]") -> "list[list[float]]":
    """The covariances of numbers of the covariances ``spread`` once multiplied by ``triangle``."""
    size = len(spread)
    return _product(_product(triangle, spread), [[triangle[b][a] for b in range(size)] for a in range(size)])


def _patient_put_right(mixing: "tuple[list[list[float]], list[list[float]]]", parts: "list[list[float]]") -> "list[list[float]]":
    """A patient's rows, their averages multiplied by the first of ``mixing`` and each row off them by the second."""
    size = len(mixing[0])
    mean = [math.fsum([line[a] for line in parts]) / len(parts) for a in range(size)]
    averages = _times_lower(mixing[0], mean)
    out: "list[list[float]]" = []
    for line in parts:
        off = _times_lower(mixing[1], [line[a] - mean[a] for a in range(size)])
        out += [[averages[a] + off[a] for a in range(size)]]
    return out


def _row_time(axis: str, work: "dict[str, list[str]]", rows_of: "list[int]", place: int, anchor_name: str) -> float:
    """A row's time on an axis, before an entry's own spread: the years since the patient's first row, or its place."""
    if axis == AXIS_YEARS and anchor_name in work:
        first_cell = work[anchor_name][rows_of[0]]
        here_cell = work[anchor_name][rows_of[place]]
        first = moment_of(first_cell) if not _absent(first_cell) else None
        here = moment_of(here_cell) if not _absent(here_cell) else None
        if first is None or here is None:
            return 0.0
        return (here.seconds - first.seconds) / SECONDS_A_YEAR
    return float(place)


def _entry_time(entry: "dict[str, object]", work: "dict[str, list[str]]", rows_of: "list[int]", place: int, anchor_name: str) -> float:
    return _row_time(_text(entry["axis"]), work, rows_of, place, anchor_name) / float(typing.cast(float, entry["time_spread"]))


def _waiting_dealt(work: "dict[str, list[str]]", waiting: "dict[str, LatentStore | None]", names: "typing.Iterable[str]") -> None:
    """The numbers ``names`` that waited for the yes/no they go with (plan P4-D671), dealt by their own scores on the rows
    that now hold one, and waiting no more."""
    for name in sorted(names):
        scores = waiting[name] if name in waiting else None
        if scores is None:
            continue
        for row in range(len(work[name])):
            if _number(work[name][row]) is None:
                scores.present[row] = 0
        work[name] = _deal(work[name], latent_scores(scores))
        waiting[name] = None


def _in_their_order(entries: "list[dict[str, object]]", moves: "dict[str, tuple[str, ...]]") -> "list[dict[str, object]]":
    """The yes/no columns in the order their models were read in, a later one reading the ones before it (plan P4-D730),
    each put off until the yes/no its own cells go with is dealt (plan P4-D671), and the yes/no a number its model
    reads goes with: that number is dealt by then, and is not dealt again under it. Where these wait for one another
    in a round, the first of them goes."""
    names = [_text(entry["column"]) for entry in entries]
    label_of: "dict[str, str]" = {}
    for label in moves:
        for name in moves[label]:
            if label in names:
                label_of[name] = label
    after: "dict[str, set[str]]" = {}
    for entry in entries:
        column = _text(entry["column"])
        read = [term[4:] for term in typing.cast("list[object]", entry["terms"]) if isinstance(term, str) and term[:4] == "row:"]
        read += [term[6:] for term in typing.cast("list[object]", entry["terms"]) if isinstance(term, str) and term[:6] == "usual:"]
        after[column] = {label_of[name] for name in [column, *read] if name in label_of} - {column}
    left = [entry for entry in entries]
    out: "list[dict[str, object]]" = []
    while left:
        dealt = {_text(entry["column"]) for entry in out}
        free = [at for at in range(len(left)) if after[_text(left[at]["column"])] <= dealt]
        out += [left[free[0] if free else 0]]
        left = [entry for entry in left if entry is not out[len(out) - 1]]
    return out


def _companions_read(entry: "dict[str, object]", zone: "dict[str, object]", work: "dict[str, list[str]]",
                     waiting: "typing.Collection[str]") -> "tuple[list[tuple[list[int], float]], list[tuple[list[int], int, int]]]":
    """What a yes/no's model reads of the yes/no columns before it (plan P4-D730), off the twin's rows as they stand: each companion's answers and its share of yes, and each pair of answers never held together, the other column's answers, its answer and this one's. A column the twin lacks, or one still to be dealt (``waiting``), says nothing on any row. Nothing in a record written before version 0.1.1."""
    yes_of = {_text(one["column"]): _text(one["yes"]) for one in typing.cast("list[dict[str, object]]", zone["binaries"])}
    read: "dict[str, list[int]]" = {}

    def answers(name: str) -> "list[int]":
        if name not in read:
            rows = len(work[_text(entry["column"])])
            known = name in work and name in yes_of and name not in waiting
            read[name] = _answers_read(work[name], yes_of[name], range(rows)) if known else [0] * rows
        return read[name]

    companions = typing.cast("list[list[object]]", entry["companions"]) if "companions" in entry else []
    never = [list(rule) for rule in typing.cast("list[list[object]]", entry["never"])] if "never" in entry else []
    # ...and each pair a later column's model names with this one, where that one is dealt first (`_in_their_order`).
    for other in typing.cast("list[dict[str, object]]", zone["binaries"]):
        for name, answer, mine in typing.cast("list[list[object]]", other["never"]) if "never" in other else []:
            if name == entry["column"]:
                never += [[other["column"], mine, answer]]
    return ([(answers(_text(name)), float(typing.cast(float, share))) for name, share in companions],
            [(answers(_text(name)), int(typing.cast(int, answer)), int(typing.cast(int, mine))) for name, answer, mine in never])


def _binaries_dealt(zone: "dict[str, object]", work: "dict[str, list[str]]", members: "list[list[int]]",
                    anchor_name: str, seed: int, held: "frozenset[str]" = frozenset(),
                    beside: "Beside | None" = None, numbers_waiting: "dict[str, LatentStore | None] | None" = None) -> None:
    """The yes/no columns dealt along the patient, and the cells of the columns that go with one (``beside``, plan P4-D671).

    A number that waits for the yes/no it goes with (``numbers_waiting``,
    `_numbers_dealt`) is dealt as soon as that one is, so a yes/no whose
    model reads it reads what the row will hold; one whose yes/no is not
    dealt here is dealt first.
    """
    entries = [entry for entry in typing.cast("list[dict[str, object]]", zone["binaries"])
               if isinstance(entry, dict) and _text(entry["column"]) in work and _text(entry["column"]) not in held]
    later = numbers_waiting if numbers_waiting is not None else {}
    if beside is not None and beside.moves:
        dealt = [_text(entry["column"]) for entry in entries]
        going = [name for label in beside.moves if label in dealt for name in beside.moves[label]]
        _waiting_dealt(work, later, [name for name in later if name not in going])
        entries = _in_their_order(entries, beside.moves)
    if not entries:
        return
    patient_columns = _patient_columns_of(zone)
    patient_cells = _patient_cells(patient_columns, work, members)
    rows_scores = mid_scores([float(len(rows_of)) for rows_of in members])
    numbers = [entry for entry in typing.cast("list[dict[str, object]]", zone["numbers"]) if isinstance(entry, dict)]
    waiting = {_text(entry["column"]) for entry in entries}
    for entry in entries:
        column = _text(entry["column"])
        yes = _text(entry["yes"])
        companions, never = _companions_read(entry, zone, work, waiting)
        waiting = waiting - {column}
        rho = _bounded(float(typing.cast(float, entry["latent_corr"])), 0.0, CORR_MOST)
        stream = stream_of(seed, name_salt(column))
        latent: "dict[int, float]" = {}
        terms = typing.cast("list[str]", entry["terms"])
        row_terms = [term[4:] for term in terms if isinstance(term, str) and term[:4] == "row:"]
        usual_terms = [term[6:] for term in terms if isinstance(term, str) and term[:6] == "usual:"]
        number_of = {_text(one["column"]): one for one in numbers}
        coefficients = _floats(entry["coefficients"])
        for p in range(len(members)):
            shared = math.sqrt(rho) * next_normal(stream)
            often = [_how_often([marks[row] for row in members[p]], share) for marks, share in companions]
            usual = [_usual([score_of(number_of[name], work[name][row]) for row in members[p]])
                     if name in number_of and name in work else 0.0 for name in usual_terms]
            for place in range(len(members[p])):
                row = members[p][place]
                own = math.sqrt(1.0 - rho) * next_normal(stream)
                if _absent(work[column][row]):
                    continue
                for marks, answer, mine in never:
                    if marks[row] == answer:
                        own += -NEVER_SCORE if mine == 1 else NEVER_SCORE
                t = _entry_time(entry, work, members[p], place, anchor_name)
                line = design_row(patient_columns, patient_cells[p], t, rows_scores[p], False)
                for name in row_terms:
                    score = score_of(number_of[name], work[name][row]) if name in number_of and name in work else None
                    line += [0.0 if score is None else score]
                line += usual
                for (marks, share), mean in zip(companions, often):
                    line += [_leaning(marks[row], share), mean]
                latent[row] = fitted_value(coefficients, line) + shared + own
        if beside is None or column not in beside.moves:
            work[column] = _dealt_binary(work[column], latent, yes)
            continue
        # ...only among rows where the columns that stay on their row and hang on it are blank alike.
        before = work[column]
        alike: "dict[tuple[bool, ...], dict[int, float]]" = {}
        for row in latent:
            blank = tuple([_absent(work[name][row]) for name in beside.stays[column]])
            if blank not in alike:
                alike[blank] = {}
            alike[blank][row] = latent[row]
        for blank in sorted(alike):
            work[column] = _dealt_binary(work[column], alike[blank], yes)
        _cells_moved_beside(work, beside.moves[column], before, work[column], yes, members,
                            _fixed_groups(patient_columns, patient_cells))
        _waiting_dealt(work, later, beside.moves[column])


def _cells_moved_beside(work: "dict[str, list[str]]", moving: "tuple[str, ...]", before: "list[str]", after: "list[str]",
                        yes: str, members: "list[list[int]]", groups: "list[tuple[str, ...]]") -> None:
    """The cells of the ``moving`` columns gone where a yes/no's values went (plan P4-D671): each row that turned to yes changes them with one that turned from it, as many of the one as of the other, the rows of patients of the same fixed columns first."""
    turned: "list[list[tuple[tuple[str, ...], int]]]" = [[], []]
    for patient in range(len(members)):
        for row in members[patient]:
            was = not _absent(before[row]) and _bare(before[row]) == yes
            now = not _absent(after[row]) and _bare(after[row]) == yes
            if was != now:
                turned[1 if now else 0] += [(groups[patient], row)]
    pairs = list(zip([row for _group, row in sorted(turned[0])], [row for _group, row in sorted(turned[1])], strict=True))
    for name in moving:
        cells = list(work[name])
        for first, second in pairs:
            cells[first], cells[second] = cells[second], cells[first]
        work[name] = cells


def _dealt_binary(cells: "list[str]", latent: "dict[int, float]", yes: str) -> "list[str]":
    """The column's yes cells dealt to the rows of the highest latent scores, its other cells to the rest (each cell kept)."""
    rows = sorted(latent)
    ones = [row for row in rows if _bare(cells[row]) == yes]
    others = [row for row in rows if _bare(cells[row]) != yes]
    takers = [row for _score, row in sorted((-latent[row], row) for row in rows)]
    out = list(cells)
    for rank in range(len(takers)):
        source = ones[rank] if rank < len(ones) else others[rank - len(ones)]
        out[takers[rank]] = cells[source]
    return out


# -- the record: the zone written and read where the inside record lives -------------------------------


def write_zone(zone: "dict[str, object]", stem: str, rows: int, columns: "list[str]",
               places: "typing.Any" = None, *, at: "typing.Any" = None,
               description: "dict[str, object] | None" = None) -> "typing.Any":
    """The zone written into the table's inside record (`inside.record_path`), the record's other zones of the same table kept.

    Returns the `inside.Written` record, or None where the inside zone's
    guard refuses the place (a temporary, synchronised, shared or version-
    controlled folder, or any folder but the private one): the description
    is then made exactly as before and nothing is written. A record of
    another table at that name (other columns or rows) is written anew.

    BOUND TO ITS DESCRIPTION (Codex's review of batch 4w, item 14), the way
    the generate step reads it: with `at`, the record's own place (the
    description's, `cli._inside_record_at`, in place of the stem's), and
    `description`, the digest and size of the description's bytes as the
    relations zone's record names them, the zone joins the record written
    beside that very description (the same columns, rows and description)
    and keeps its other zones; where no such record stands there (none, or
    one of another table or of another version of the description), nothing
    is written and None is returned.
    """
    from synthtwin import inside

    here = places if places is not None else inside.default_places()
    path = at if at is not None else inside.record_path(stem, here)
    if inside.place_refusal(path, here):
        return None
    table: "dict[str, object]" = {"rows": rows, "columns": [f"{name}" for name in columns]}
    if description is not None:
        table["description"] = description
    zones: "dict[str, object]" = {}
    try:
        if inside.carries_marker(path):
            existing = inside.load_record(path)
            kept = existing["zones"]
            if existing["table"] == table and isinstance(kept, dict):
                for key in sorted(kept):
                    if key != ZONE:
                        zones[f"{key}"] = kept[key]
            elif description is not None:
                return None
        elif description is not None:
            return None
    except (inside.InsideError, OSError, ValueError):
        if description is not None:
            return None
        zones = {}
    zones[ZONE] = zone_by_role(zone, zones)
    record: "dict[str, object]" = {"format": inside.FORMAT, "version": inside.VERSION, "mode": inside.MODE,
                                   "table": table, "zones": zones}
    return inside.write_record(record, path, here)


def zone_of_record(stem: str, names: "list[str]", rows: int, places: "typing.Any" = None, *, at: "typing.Any" = None,
                   description: "dict[str, object] | None" = None) -> "dict[str, object] | None":
    """The trajectories zone of the table's inside record where one stands for a table of these columns and rows, else None.

    With `at` and `description` (Codex's review of batch 4w, item 14): the
    record at the description's own place, read only where it names these
    very bytes (the digest and size of the description handed), as the
    relations zone is read; a record of another table of the same columns
    and rows, or of another version of the description, gives None.
    """
    from synthtwin import inside

    here = places if places is not None else inside.default_places()
    try:
        path = at if at is not None else inside.record_path(stem, here)
        if not inside.carries_marker(path):
            return None
        record = inside.load_record(path)
    except (inside.InsideError, OSError, ValueError):
        return None
    table = record["table"]
    zones = record["zones"]
    if not isinstance(table, dict) or not isinstance(zones, dict):
        return None
    if "columns" not in table or "rows" not in table or table["columns"] != list(names) or table["rows"] != rows:
        return None
    if description is not None and ("description" not in table or table["description"] != description):
        return None
    return checked_zone(zones[ZONE] if ZONE in zones else None)


def _dates_labels(found: object) -> "list[str]":
    """Every label column a dates zone's clocks and gaps are drawn by: the texts it holds under a key `by`, once each, in order."""
    out: "list[str]" = []
    queue: "list[object]" = [found]
    at = 0
    while at < len(queue):
        item = queue[at]
        at += 1
        if isinstance(item, dict):
            for key in item:
                value = item[key]
                if key == "by" and isinstance(value, str):
                    if value and value not in out:
                        out += [value]
                else:
                    queue += [value]
        elif isinstance(item, list):
            queue += item
    return sorted(out)


def _dates_written_again(twin: "typing.Any", place_of: "dict[str, int]", first: Applied, dates: "dict[str, object]",
                         rewritten: "list[str]", person: str, seed: int,
                         holes: "dict[str, tuple[str, ...]] | None" = None,
                         calendar: "frozenset[str]" = frozenset()) -> "dict[str, list[str]]":
    """The date columns the dates zone wrote, written by it again over the twin's rows as the timing step laid them out (each patient's rows together, the census met): every day of the month made up, each patient one timeline.

    `calendar` names the persons' timeline whose months the generate step held to the zone's own calendar (lane
    MONTHS, `generation.months_calendar_named`): written again, it is held so again, over the patients as they now
    stand, never to the first writing's months by the hold that reads them (`inside_dates._held_months`)."""
    from synthtwin import inside_dates, twinstore

    def laid_out(name: str) -> "list[str]":
        if name in first.columns:
            return first.columns[name]
        cells = twinstore.column_cells(twin.held_columns[place_of[name]])
        return cells if first.order is None else [cells[row] for row in first.order]

    people = laid_out(person) if person in place_of else None
    given: "dict[str, list[str]]" = {}
    for label in _dates_labels(dates):
        if label in place_of:
            given[label] = laid_out(label)
    rows = len(people) if people is not None else int(twin.n_rows)
    # Written again with the first writing's cells (lane IN-2b): their dates, blanks and spellings, and their
    # months, are the description's twin's, so they stand over the rows as now laid out.
    months: "dict[str, list[str]]" = {}
    for name in rewritten:
        if name in place_of:
            months[name] = laid_out(name)
    made = inside_dates.write_dates(dates, rows, people, given, None, None,
                                    next_word(stream_of(seed, name_salt(ZONE))), months, holes=holes,
                                    months_calendar=calendar if calendar and people is not None else None)
    del months
    out: "dict[str, list[str]]" = {}
    for name in rewritten:
        if name in made:
            out[name] = made[name]
    return out


@dataclasses.dataclass(frozen=True)
class Beside:
    """The columns whose blanks a yes/no decides (plan P4-D671), a yes/no that goes with another after it.

    ``moves``: for each such yes/no, the columns whose cells go with its
    values; ``stays``: those that stay on their row (a date, a label the
    dates are drawn by), so the yes/no is dealt only among rows where they
    are blank alike.
    """

    moves: "dict[str, tuple[str, ...]]"
    stays: "dict[str, tuple[str, ...]]"


def _columns_beside(twin: "typing.Any", zone: "dict[str, object]", place_of: "dict[str, int]", kept: "list[str]") -> Beside:
    """The columns whose blanks one value of a yes/no the zone deals again decides (`BESIDE_SHARE`, plan P4-D671), read on the twin's rows as drawn.

    A column that moves goes with ONE yes/no, the one its blanks follow the
    closest, and with whatever that one goes with. ``kept`` the columns the
    dealing leaves on their rows. One pass over each column that holds blank
    and filled cells; only counts of rows are compared, in whole numbers.
    Raises nothing. A fixed function of its inputs.
    """
    from synthtwin import twinstore

    # Each yes/no's rows: 0 no value, 1 the one value, 2 the other; and how many of each. The fuller first.
    sides: "dict[str, bytes]" = {}
    rows: "dict[str, list[int]]" = {}
    for entry in typing.cast("list[dict[str, object]]", zone["binaries"]):
        name = _text(entry["column"])
        yes = _text(entry["yes"])
        if name not in place_of or name in kept:
            continue
        said: "dict[str, int]" = {}
        marks: "list[int]" = []
        counts = [0, 0, 0]
        for cell in twinstore.column_cells(twin.held_columns[place_of[name]]):
            if cell not in said:
                said[cell] = 0 if _absent(cell) else 1 if _bare(cell) == yes else 2
            marks += [said[cell]]
            counts[said[cell]] += 1
        sides[name] = bytes(marks)
        rows[name] = counts
    order = [name for _blank, _at, name in sorted((rows[name][0], place_of[name], name) for name in rows)]
    still = [name for name in kept]
    for listed in (zone["fixed"], typing.cast("dict[str, object]", zone["order"])["dates"]):
        still += [name for name in listed if isinstance(name, str)] if isinstance(listed, list) else []
    still += [_text(typing.cast("dict[str, object]", zone["position"])["column"])]
    after: "dict[str, str]" = {}
    stays: "dict[str, tuple[str, ...]]" = {}
    for column in sorted(place_of) if order else []:
        at = place_of[column]
        if column == zone["person"] or (at < len(twin.outcomes) and not twin.outcomes[at].n_missing):
            continue
        filled: "dict[str, bool]" = {}
        held = {name: [0, 0, 0] for name in order}
        row = 0
        for cell in twinstore.column_cells(twin.held_columns[at]):
            if cell not in filled:
                filled[cell] = not _absent(cell)
            if filled[cell]:
                for name in order:
                    held[name][sides[name][row]] += 1
            row += 1
        closest: "list[tuple[int, int, str]]" = []
        for place in range(len(order)):
            name = order[place]
            if name == column:
                break
            if not _one_value_decides(rows[name][1:], held[name][1:]):
                continue
            if column in still:
                stays[name] = (stays[name] if name in stays else ()) + (column,)
            apart = held[name][1] + rows[name][2] - held[name][2]
            closest += [(min(apart, rows[name][1] + rows[name][2] - apart), place, name)]
        if closest and column not in still:
            after[column] = min(closest)[2]
    moves: "dict[str, tuple[str, ...]]" = {}
    for name in order:
        going: "list[str]" = []
        for column in sorted(after):
            over = after[column]
            while over != name and over in after:
                over = after[over]
            going += [column] if over == name else []
        if going or name in stays:
            moves[name] = tuple(going)
    return Beside(moves, {name: stays[name] if name in stays else () for name in moves})


def _one_value_decides(rows: "list[int]", held: "list[int]") -> bool:
    """Whether one of two values, on ``rows`` rows each with ``held`` of them filled, holds next to no filled cell or next to no blank one of a column (`BESIDE_SHARE`, `BESIDE_ROWS`)."""
    every = sum(rows)
    for counts in (held, [rows[0] - held[0], rows[1] - held[1]]):
        for side in (0, 1):
            alike = sum(counts) * rows[side]
            if alike >= BESIDE_ROWS * every > 0 and BESIDE_SHARE * counts[side] * every <= alike:
                return True
    return False


def twin_with_zone(twin: "typing.Any", profile: "typing.Any", zone: "dict[str, object]", seed: int, *,
                   dates: "dict[str, object] | None" = None, written: "typing.Sequence[str]" = (),
                   standing: "typing.Collection[str]" = ()) -> "typing.Any":
    """The twin of the patient walk with a trajectories zone applied: the columns the zone writes held again, every other column moved with its rows, each changed column's counts taken again from its cells.

    THE ZONE TIMES NO DATE HERE (Codex's review of batch 4w, item 2): it
    sets each patient's rows and positions and deals the values (`applied`
    with `dates_kept`), and every date column moves with its rows, so no
    twin date is set from the real calendar's or the real first days'
    quantile points this zone holds. Where the dates zone wrote the twin's
    date columns (`written`, by the dates zone `dates`, as
    `generation.generate_inside` does), it writes them again over the
    patients the rows now form, so each patient's dates are one timeline in
    its rows' order with every day of the month made up; the values are
    then dealt on that time axis. Raises what the dates zone's writer
    raises (the caller then keeps the twin as it was). ``standing`` names
    the columns whose cells already stand a patient at a time (a schedule,
    a sequence of the record; lane FEW, plan P4-D703): none is dealt.

    THE MEMORY (lane W5-2M): the columns the zone reads are read back
    from the twin's held columns once each, each different text held once
    (`once_a_value`), and handed to `applied` to be worked on in place
    (`taken`), so a column is held once, as pointers, while the zone writes
    it; each is held compactly again as soon as it is written, and a
    column the zone left as it was is told by its cells against the
    twin's own. At 2,000,000 rows the columns had been held three times
    over, each cell its own text object (about 6 GB for a table of 50
    columns before the scores, more than the 8 GB a process is given with
    them). The twin is the same, cell for cell.
    """
    from synthtwin import generation, twinstore

    if twin.held_columns is None:
        return twin
    names = list(twin.names)
    needed = [name for name in needed_columns(zone) if name in names]
    cells_of: "dict[str, list[str]]" = {}
    place_of: "dict[str, int]" = {}
    for at in range(len(names)):
        place_of[names[at]] = at
    rewritten = [name for name in written if isinstance(name, str) and name in place_of] if dates is not None else []
    # THE ROW'S DATES AND WHAT THEY ARE DRAWN BY STAY TOGETHER (lane W5-PL): the dealing moves no date column
    # the dates zone wrote, nor any label its clocks and gaps are drawn by, from its row. Dealt with a key's
    # values, a charting table's device flag left the rows it is entered at once and charted on the minute
    # (rows entered at once 1.0 to 0.66, the five-minute difference 0.63 to 0.18 against the real 1.0 and
    # 0.63), and a universal clock left its local one (six hours apart on every row to 52 in 100).
    labels = [label for label in _dates_labels(dates) if label in place_of] if rewritten else []
    # ...and a column whose cells are settled already stays on its row too (lane FEW, plan P4-D704).
    stay = list(rewritten) + labels + [name for name in standing if name not in labels and name not in rewritten]
    # ...and the columns whose blanks a yes/no it deals decides, which go with it (plan P4-D671).
    beside = _columns_beside(twin, zone, place_of, stay)
    for listed in (beside.moves, beside.stays):
        needed += [name for name in names if name not in needed and any(name in listed[label] for label in listed)]
    for name in needed:
        cells_of[name] = once_a_value(twinstore.column_cells(twin.held_columns[place_of[name]]))
    if not rewritten:
        got = applied(zone, needed, cells_of, seed, dates_kept=True, taken=True, kept=tuple(stay), beside=beside)
        dated: "dict[str, list[str]]" = {}
    else:
        first = applied(zone, needed, cells_of, seed, dealing=False, dates_kept=True, taken=True)
        if not first.columns:
            return twin
        # ...each rewritten column's hole spellings read as no date, as at the first writing (lane CAT-B).
        holes_everywhere = generation.every_hole_spelling(profile)
        holes_of: "dict[str, tuple[str, ...]]" = {}
        for column in profile.columns:
            if f"{column.name}" in rewritten:
                holes_of[f"{column.name}"] = generation.holes_reserved(column, holes_everywhere)
        dated = _dates_written_again(twin, place_of, first, typing.cast("dict[str, object]", dates), rewritten,
                                     _text(zone["person"]), seed, holes_of,
                                     generation.months_calendar_named(profile, typing.cast("dict[str, object]", dates),
                                                                      rewritten))
        middle: "dict[str, list[str]]" = {}
        for name in needed:
            middle[name] = dated[name] if name in dated else first.columns[name]
        first_order = first.order
        # ...the first step's lists are the dealing's now (`taken`): no other name holds them.
        first.columns = {}
        # ...and the content moves only among rows holding those labels' own cells (lane FIXJ1, `KEYED_BY_KEPT_LABELS`).
        got = Applied(applied(zone, needed, middle, seed, timing=False, kept=stay, taken=True, grouping=labels,
                              beside=beside).columns, first_order, [])
    if not got.columns:
        return twin
    every_hole = generation.every_hole_spelling(profile)
    blocks: "dict[str, typing.Any]" = {}
    for column in profile.columns:
        blocks[f"{column.name}"] = column
    held = list(twin.held_columns)
    outcomes = list(twin.outcomes)
    for at in range(len(names)):
        name = names[at]
        if name in got.columns:
            # ...each written column let go once it is held again.
            cells = got.columns[name]
            del got.columns[name]
            if name in dated:
                del dated[name]
            if got.order is None and cells == twinstore.column_cells(twin.held_columns[at]):
                continue
        elif name in dated:
            cells = dated[name]
        elif got.order is not None:
            before = twinstore.column_cells(held[at])
            cells = [before[row] for row in got.order]
        else:
            continue
        held[at] = twinstore.held_column(cells)
        if name in blocks and at < len(outcomes):
            counted = generation.recounted(
                cells, tuple(generation.holes_reserved(blocks[name], every_hole)),
                generation.declared_a_decimal_comma(blocks[name], profile),
            )
            outcomes[at] = dataclasses.replace(outcomes[at], n_present=counted[0], n_missing=counted[1],
                                               n_distinct=counted[2], n_distinct_folded=counted[3])
    return dataclasses.replace(twin, held_columns=tuple(held), outcomes=tuple(outcomes))
