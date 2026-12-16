"""THE INSIDE RECORD'S RELATIONS ZONE (lane IN-2, plan P4-D496): fitted responses, and the twin drawn from them.

WHAT IT CARRIES. The joint structure of a real table at fine resolution,
as FITTED RESPONSES: each modelled column, in the table's own order (but a
count's observed time, fitted just before its count: `exposures_first`,
lane STATS-C), is a response fitted on the real table inside the
protected computer to the modelled columns before it. A number is fitted on its normal score (its
rank among the column's numbers, read through the normal quantile) by
least squares, with a residual shape of `RESIDUAL_POINTS` quantiles (a number of few values, its terms fitted
again by maximum likelihood on the latent scale its ties stand for, its residual normal: `_tied_refit`; and an
event's time on its cumulative hazard's logarithm: `event_times`, lane STATS-D); a
label, and a number's presence (a number, an empty cell, another word),
by one logistic fit a level against the commonest level (baseline-category
log odds fitted level by level). The terms a fit may use are each earlier
column's main block (a number's score and its presence states; a label's
levels), a CURVE block (a restricted cubic spline of a number's score,
knots at `KNOTS`), for a label's fit a number's STEPS (whether it stands
at or above each of its tenths, lane STATS-C) and INTERACTION blocks (a
label's levels times a number's score or another label's levels; two
numbers' scores), so an
interaction such as one yes/no column changing another's effect, a curved
effect, and a step at a class's cut point are carried as they stand, not
folded into inflated main effects as a Gaussian copula folds them. A block
enters only where its score statistic passes the chi-square quantile of
`GATE_LEVEL` (at most `PARENT_CAP` parents a response, then at most
`EXTRA_CAP` curve or interaction blocks), so the twin adds no relation the
table does not show. Where a person column repeats (lane FIXE1), the
columns held once a person are fitted first (`PATIENTS_FIRST`), and every
fit is offered the persons' numbers of rows as a parent too (`SIZES`), read
at the draw off the twin's own persons. Where the person names a stay of
the patient (lane FIXH1, `EPISODES`: a visit, an admission, an operation),
the stay is the zone's person, and the zone keeps how many patients hold
each number of stays (`OUTER_KEY`), by which the twin's patients are laid
over whole stays (`nested_over`).

WHAT IT HOLDS AND WHAT IT NEVER HOLDS. Each modelled number's quantile
function on `GRID` points over ALL its rows (its exact shape), its written
decimals, its censoring atoms (`<x`, `>x`) and its Safe Harbor top code;
each modelled label's published spellings and their counts over all rows;
and each fit's terms and coefficients, fitted on at most `SAMPLE_CAP` rows.
No row, no person's values, no record number: its size depends on the
columns, the levels and the grids, never on the rows.

WHICH COLUMNS. A number (`count`, `continuous`, `affixed_number`,
`numbers_with_labels`) or a label (`binary`, `categorical`,
`long_tail_labels`) that the description reads as data, top-coded at 90 or
not at all, typed by no key and computed by no rule. Every other column --
identifiers, dates, clocks, free text, joined numbers, keyed values, the
rarer Safe Harbor codes -- is KEPT: its cells are the description's own
twin's, made by every rule that twin keeps (made-up identifiers never
equal to a real one, held columns, dates and the rest). So are a label's
cells outside its published spellings and a number column's words: they
are drawn from the same column of the description's twin, never from the
record.

ZONES. The fit runs at describe time, the draw at generate time; both are
Python integers and binary64 `+ - * /` and `math.sqrt` in the order
written, sums by `math.fsum`, the exponential, logarithm and normal
quantile written out in `chain_walk`, and the one seeded stream: the
generator imports this module, so it is zone G, and the same record and
seed give the same twin on every computer.
"""

import dataclasses
import math
import typing

import numpy.random

from synthtwin import arrays, chain_walk, contract, parsing, progress, twinstore

ZONE = "relations"
ZONE_VERSION = 1
# The fit's rows: every row up to this many, else a fixed hashed choice of about this many.
SAMPLE_CAP = 200_000
# A number's quantile function: points over all its rows.
GRID = 1001
# A response's residual shape: standardised residual quantiles at shares (k + 1/2) / RESIDUAL_POINTS. 201 since lane
# STATS-E (41 before; a record's shape is read at its own length, `_residual`): the outer points at shares 1/402 and
# 401/402, so the residual's own tails, light or heavy, are read from the fit to 2.8 spreads and only the last half per
# cent of each side goes on as a normal's (on the methods table's two pressures, drawn with 41 points and a normal's
# tails past them, the standard deviation of their differences read 6.25 to 6.33 against a real 6.23 to 6.24).
RESIDUAL_POINTS = 201
# Restricted cubic spline knots on a normal score: its 5th, 30th, 70th and 95th percentiles.
KNOTS = (-1.644854, -0.524401, 0.524401, 1.644854)
# The level a block's score statistic must pass: chi-square quantiles at 0.999, degrees of freedom 1 to 40.
GATE_LEVEL = 0.001
_CHI_SQUARE_999 = (
    10.8276, 13.8155, 16.2662, 18.4668, 20.515, 22.4577, 24.3219, 26.1245, 27.8772, 29.5883,
    31.2641, 32.9095, 34.5282, 36.1233, 37.6973, 39.2524, 40.7902, 42.3124, 43.8202, 45.3147,
    46.797, 48.2679, 49.7282, 51.1786, 52.6197, 54.052, 55.476, 56.8923, 58.3012, 59.7031,
    61.0983, 62.4872, 63.8701, 65.2472, 66.6188, 67.9852, 69.3465, 70.7029, 72.0547, 73.402,
)
# The normal quantile at 0.999, for the Wilson-Hilferty form past 40 degrees of freedom.
_Z_999 = 3.090232
PARENT_CAP = 12
# THE PARENTS A FULL SCREEN MASKS (lane STATS-H): past the screen's `PARENT_CAP`, at most this many more parents enter
# by the conditional pass, each only where its statistic given the chosen ones passes the gate. On a chain of numbers
# the screen's twelve are all earlier numbers, each read against the intercept alone: a yes/no that moves a later
# number directly reads weaker than they do and was left out with no second reading, so the twin lost its effect (an
# invented table of 24 chained numbers: a row's flag on the 17th number 5.50 real, 0.44 twin, given the two before it).
# Twelve since lane STATREV-1 (`CONDITIONAL_ROUNDS`).
PARENT_LATE = 12
EXTRA_CAP = 4
# The candidates `select`'s conditional pass reads exactly, the strongest by their residuals' plain score (lane STATS-B).
CONDITIONAL_EXACT = 6
# ...THE PLAIN SCORE READ PER DEGREE OF FREEDOM (lane STATREV-1). A plain score is the sum of a block's squared scores,
# so a block of many terms reads large where nothing moves the target (its mean is the number of terms): a label of
# 29 indicators, read on two fits, starts at 58. On the public diabetes table the 30-day readmission's conditional pass,
# given the twelve its screen chose, read the specialty (58 terms, 397), the weight band, the payer, the admission
# type, the age band and the ethnic group first, and left the glycated haemoglobin's result eighth (6 terms, 42.7) though its
# exact statistic, 50.1 on 6 degrees of freedom, passes the gate; it never entered, and the twin's chi-square of the
# two came back 3 to 19 against a real 70. Read as the screen reads (`_standardised`, the terms times the live fits),
# a block competes on what it adds a degree of freedom. With it off, the plain score, as before.
CONDITIONAL_PER_FREEDOM = True
# ...AND READ IN ROUNDS, WITH ROOM FOR TWELVE (lane STATREV-1). One reading of six candidates given the screen's twelve,
# six entering at most, left a wide table's later columns short of their direct parents whatever their strength: on the
# public diabetes table the readmission's six places went to the specialty, the weight band, the payer, the admission
# type, the age band and the ethnic group, and the glycated haemoglobin's result (50.1 on 6 degrees of freedom given the
# twelve, past the gate) stayed out; insulin's eighteen held no metformin, and the twin's stays with no
# diabetes medicine came back 856 too many. Now the pass reads the next strongest again given every parent chosen so
# far, round after round, while a round adds one and `PARENT_LATE` (twelve; six before) leaves room. A round that adds
# none costs nothing more than the one reading before: its design is the one the last addition made. With
# `CONDITIONAL_ROUNDS` off, one round, as before.
CONDITIONAL_ROUNDS = True
# A label's modelled spellings, its commonest published ones; and the rows a level, state or term needs.
LEVEL_CAP = 30
MIN_ROWS = 20
# A carried label's rest spellings kept with their counts (lane IN-7), the marginals zone's own cap.
OTHERS_CAP = 1000
# A label parent's indicator terms at most; an interaction's degrees of freedom at most. Every modelled level but the
# commonest takes one (lane STATS-D): at 24, a label of 30 modelled levels -- the battery's operations table's thirty
# surgeons -- folded its five rarest into the commonest, and the twin's spread of the surgeons' effects on an
# operation's minutes came back 13.6 to 13.8 against a real 14.5 (a fresh sample's 14.3 to 14.6), the lost spread
# moved into the residual (25.4 to 25.7 against 25.1).
INDICATOR_CAP = LEVEL_CAP - 1
INTERACTION_DF_CAP = 8
# A label response fits its levels' interactions only up to this many levels.
EXTRA_LEVELS_CAP = 6
_PIVOT = 1e-9
_RIDGE = 1e-8
_ITERATIONS = 30
_CHANGE = 1e-7
_ETA_CAP = 35.0
_WORD_CEILING = 18446744073709551615
_TWO_53 = 9007199254740992.0
_MASK64 = (1 << 64) - 1
_INFINITY = float("inf")

NUMBER = "number"
LABEL = "label"
NUMBER_ROLES = (contract.ROLE_COUNT, contract.ROLE_CONTINUOUS, contract.ROLE_AFFIXED, contract.ROLE_COMPOUND)
LABEL_ROLES = (contract.ROLE_BINARY, contract.ROLE_CATEGORICAL, contract.ROLE_LONG_TAIL)
# A number's presence states: a number, an empty cell, another word, and its lowest or highest value where
# that one value holds at least `SPIKE_SHARE` of the numbers (a zero most rows hold, a floor or a ceiling):
# a SPIKE is a state of its own, so a two-part relation (whether, then how much) is fitted as one.
PRESENT, EMPTY, WORD, LOW, HIGH = 0, 1, 2, 3, 4
STATES = 5
NUMBER_STATES = (PRESENT, LOW, HIGH)
SPIKE_SHARE = 0.05
# A column block's keys that keep a column on the description's twin whatever its role. An age's ends and
# bands pooled in people (`top_coded_ends`, `top_coded_bands`) are the floor's, not Safe Harbor's: the 90 of
# `top_coded` is kept on every drawn age.
KEPT_KEYS = (
    "keyed", "keyed_by", "key_blocks", "computed_from", "top_coded_year", "top_coded_words",
    "present_count_withheld", "withheld_words_from",
)


class RelationsError(ValueError):
    """A relations zone that cannot be read or drawn from, in plain words naming no value."""


# -- words, read under the offline audit's exact type checks ---------------------------------------


def _bare(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.strip()


def _starts(text: object, prefix: str) -> bool:
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return text[: len(prefix)] == prefix


def _number(text: object) -> "float | None":
    """A cell's number where the whole cell is one (finite), else None."""
    bare = _bare(text)
    if not bare:
        return None
    try:
        value = float(bare)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def _decimals(text: object) -> int:
    """The places after the point a number cell needs written in fixed point: its own, or its exponent's scale.

    `1.234e-6` needs nine (its mantissa's three, moved six places by its
    exponent), `1.5e2` none: an exponent's spelling read as nought places
    wrote a column of millionths as zeroes.
    """
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    bare = text.strip()
    if "e" in bare or "E" in bare:
        form = _exponent_form(bare)
        if form is not None:
            return max(0, form[0] - form[4])
    pieces = bare.split(".")
    return len(pieces[1]) if len(pieces) == 2 else 0


def _exponent_form(text: object) -> "tuple[int, str, bool, int, int] | None":
    """How a number cell writes an exponent: its mantissa's places, its mark, a plus shown, the power's figures and the power.

    `1.234e-6` is (3, "e", False, 1, -6) and `-2.50E+03` (2, "E", True, 2,
    3); None for a cell written in fixed point (or that is no number).
    """
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    bare = text.strip()
    # A number holds one mark at most: found from its lower or its upper case, with no loop over the cell.
    at = bare.find("e")
    if at < 0:
        at = bare.find("E")
    if at < 1 or _number(bare) is None:
        return None
    mantissa = bare[:at]
    power = bare[at + 1:]
    plus = _starts(power, "+")
    figures = power[1:] if (plus or _starts(power, "-")) else power
    if not figures or figures.strip("0123456789"):
        return None
    pieces = mantissa.split(".")
    places = len(pieces[1]) if len(pieces) == 2 else 0
    return places, bare[at], plus, len(figures), int(power)


def _atom(text: object) -> "tuple[float, str] | None":
    """A censoring atom `<x`, `<=x`, `>x`, `>=x`: its place just below or above `x`, and its text; else None."""
    bare = _bare(text)
    for mark, below in (("<=", True), (">=", False), ("<", True), (">", False)):
        if _starts(bare, mark):
            value = _number(bare[len(mark):])
            if value is None:
                return None
            step = abs(value) * 1e-9 + 1e-12
            return (value - step if below else value + step), bare
    return None


def _fnv(data: bytes) -> str:
    """The 64-bit FNV-1a digest of `data`, as 16 hex figures (whole numbers only)."""
    value = 14695981039346656037
    for byte in data:
        value = ((value ^ byte) * 1099511628211) & _MASK64
    return f"{value:016x}"


def digest_of(data: bytes) -> str:
    """The digest that binds a record to the description it was written beside (FNV-1a, 64 bits)."""
    if not isinstance(data, bytes):
        raise TypeError("synthtwin digests bytes only.")
    return _fnv(data)


def _mix(value: int) -> int:
    """SplitMix64's finaliser: a fixed whole-number hash of a row's place."""
    z = (value + 0x9E3779B97F4A7C15) & _MASK64
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK64
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK64
    return z ^ (z >> 31)


@dataclasses.dataclass(frozen=True)
class Persons:
    """Who each row is about, where a person column names several rows a person: each row's person and its place among them."""

    person: "list[int]"
    first: "list[bool]"
    sequence: "list[int]"
    repeats: bool
    rows_of: "list[int]" = dataclasses.field(default_factory=list)


def persons_of(cells: "list[str]") -> Persons:
    """Each row's person (its key as written, trimmed; a blank key a person of its own), first rows and places in row order."""
    seen: "dict[str, int]" = {}
    person: "list[int]" = []
    first: "list[bool]" = []
    sequence: "list[int]" = []
    held: "list[int]" = []
    for row in range(len(cells)):
        key = _bare(cells[row])
        if not key:
            key = "\x00" + f"{row}"
        if key in seen:
            index = seen[key]
            held[index] += 1
            first += [False]
        else:
            index = len(held)
            seen[key] = index
            held += [1]
            first += [True]
        person += [index]
        sequence += [held[index]]
    return Persons(person, first, sequence, len(held) < len(cells), held)


# A column is held once a person where at least this share of the persons with two rows or more hold one value
# (a patient's arm, an age at entry); a number counts a person's rows (1, 2, 3 in row order) where this share of
# its rows do.
PATIENT_SHARE = 0.95
# ...AND ONLY WHERE THE PERSONS KEEP ONE VALUE WELL PAST WHAT CHANCE ALONE GIVES (lane STATREV-1). A column one value
# of which most rows hold is held by one value on most persons' rows whatever their person: on the public diabetes
# table a glucose test result 'None' on 94.7 % of the stays was one value on 95.2 % of the 16,773 patients of two
# stays or more, and so was read as held once a patient, though rows drawn apart by the column's own shares are one
# value on 84.2 % of them. Held once a patient, it was fitted on the patient-level columns before it alone and drawn
# once a patient, so every relation it has with a stay's own columns was cut: with the admission type, Cramer's V 0.34
# real, 0.008 on the twin; with the admission source 0.33 against 0.010; nine medicines read the same way (a rare
# 'Steady' beside 'No' on 98.5 % of the stays) lost theirs. Now at most `1 - PATIENT_SHARE` of the persons chance
# alone would leave mixed may be mixed (`_mixed_by_chance`): a patient's gender and ethnic group pass as before (3 mixed
# against 10,389 by chance; 249 against 8,336), the test result (798 against 2,643), the weight band (128 against 628)
# and the medicines (431 against 864 for the commonest) no longer do. With `CHANCE_CORRECTED` off the rule is the
# share alone, as before.
# ...BUT NEVER A COLUMN THE DESCRIPTION PUBLISHES FIXED PER PATIENT (lane STATREV-2; `ColumnSpec.fixed`). The patient
# layer reads a column fixed per patient by the share alone (its grain's class `patient_fixed`), publishes its block
# over each patient's first row, and the twin is checked against that block: drawn by row from the record, eight such
# columns of the public diabetes table (the weight band and seven medicines) missed their published counts of patients
# and stopped being one value a patient (glipizide-metformin's pool, once a patient in the description: 17 made-up
# patients' first stays holding its held-back value against 7, and four counts missed). Such a column is held once a
# person by the share alone, as before; the chance test reads every other column.
CHANCE_CORRECTED = True
ROW, PATIENT, SEQUENCE = "row", "patient", "sequence"
# The level of a number counting each person's rows, as a name other modules read (lane STATS-B).
SEQUENCE_LEVEL = SEQUENCE
# ...and of a column held once a person (lane FIXH1).
PATIENT_LEVEL = PATIENT


def _power(base: float, exponent: int) -> float:
    """``base`` to a whole ``exponent`` of nought or more, by squaring: binary64 products in a fixed order, no `**`."""
    result = 1.0
    factor = base
    left = exponent
    while left > 0:
        if left & 1:
            result = result * factor
        factor = factor * factor
        left >>= 1
    return result


def _mixed_by_chance(cells: "list[str]", persons: Persons) -> float:
    """How many persons of two rows or more would hold two values or more were each row's cell drawn apart, by the
    column's own shares on those persons' rows: the persons less the sum, size by size, of each size's persons times
    the chance that so many draws all fall on one value (the sum of each value's share to that power). A fixed
    function of the cells and the persons (sums by `math.fsum`, powers by `_power`). Raises nothing.

    THE VALUES ARE TAKEN BY THEIR COUNT (Codex's review of release 40h, item 5): values held on as many rows have one
    share, so each count's power is taken once and weighed by how many values hold it. A column of a second
    identifier, one value a person, has about as many values as persons, and every value was raised to every size:
    750,800 powers on 20,000 rows and 6,006,600 on 80,000, eight times the work for four times the rows. Different
    counts and different sizes each number under the square root of twice the rows (their sums are the rows), so the
    work grows with the rows."""
    tally: "dict[str, int]" = {}
    total = 0
    for row in range(len(cells)):
        if persons.rows_of[persons.person[row]] >= 2:
            tally[cells[row]] = (tally[cells[row]] if cells[row] in tally else 0) + 1
            total += 1
    if total == 0:
        return 0.0
    holding: "dict[int, int]" = {}
    for cell in tally:
        holding[tally[cell]] = (holding[tally[cell]] if tally[cell] in holding else 0) + 1
    counts = sorted(holding)
    sizes: "dict[int, int]" = {}
    for held in persons.rows_of:
        if held >= 2:
            sizes[held] = (sizes[held] if held in sizes else 0) + 1
    several = 0
    constant: "list[float]" = []
    for size in sorted(sizes):
        several += sizes[size]
        constant += [sizes[size] * math.fsum([holding[count] * _power(count / total, size) for count in counts])]
    return several - math.fsum(constant)


def level_of(spec: "ColumnSpec", cells: "list[str]", persons: "Persons | None") -> str:
    """Whether a column varies by row, is held once a person, or counts each person's rows in row order.

    Held once a person where at least `PATIENT_SHARE` of the persons of two
    rows or more hold one value AND (with `CHANCE_CORRECTED`) at most
    `1 - PATIENT_SHARE` of the mixed persons chance alone would give are
    mixed (`_mixed_by_chance`), so a column one common value makes constant
    on most persons is read by row -- but a column the description
    publishes fixed per patient (``spec.fixed``) by the share alone, as
    the description itself reads it. A fixed function of its arguments;
    raises nothing.
    """
    if persons is None or not persons.repeats:
        return ROW
    if spec.kind == NUMBER:
        hits = 0
        for row in range(len(cells)):
            value = _number(cells[row])
            if value is not None and value == float(persons.sequence[row]):
                hits += 1
        if hits >= PATIENT_SHARE * len(cells):
            return SEQUENCE
    value_of: "dict[int, str]" = {}
    mixed: "dict[int, bool]" = {}
    for row in range(len(cells)):
        owner = persons.person[row]
        if owner in value_of:
            if value_of[owner] != cells[row]:
                mixed[owner] = True
        else:
            value_of[owner] = cells[row]
    several = len([held for held in persons.rows_of if held >= 2])
    constant = several - len(mixed)
    if several < MIN_ROWS or constant < PATIENT_SHARE * several:
        return ROW
    # ...the chance read only where a person is mixed: where none is, no share of what chance gives is exceeded
    # (Codex's review of release 40h, item 5).
    if CHANCE_CORRECTED and not spec.fixed and mixed and len(mixed) > (1.0 - PATIENT_SHARE) * _mixed_by_chance(
            cells, persons):
        return ROW
    return PATIENT


def sample_rows(rows: int, cap: int = SAMPLE_CAP, persons: "Persons | None" = None) -> "list[int]":
    """The rows a fit reads: every row up to `cap`, else the rows (by person, where persons repeat) whose fixed hash falls under `cap / rows`."""
    if rows <= cap:
        return [row for row in range(rows)]
    bound = (cap << 64) // rows
    if persons is not None and persons.repeats:
        return [row for row in range(rows) if _mix(persons.person[row]) < bound]
    return [row for row in range(rows) if _mix(row) < bound]


# -- the record read back, its values never quoted ---------------------------------------------------


def _get(mapping: object, key: str) -> object:
    if not isinstance(mapping, dict) or key not in mapping:
        raise RelationsError(f"The inside record's relations zone lacks its {key!r} entry; describe the table again.")
    return mapping[key]


def _list(value: object) -> "list[object]":
    if not isinstance(value, list):
        raise RelationsError("The inside record's relations zone holds a list where it does not; describe the table again.")
    return value


def _int(value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise RelationsError("The inside record's relations zone holds a whole number where it does not.")
    return value


def _float(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise RelationsError("The inside record's relations zone holds a number where it does not.")
    return float(value)


def _text(value: object) -> str:
    if not isinstance(value, str):
        raise RelationsError("The inside record's relations zone holds a word where it does not.")
    return value


def _floats(value: object) -> "list[float]":
    return [_float(each) for each in _list(value)]


def _dict(value: object) -> "dict[str, object]":
    if not isinstance(value, dict):
        raise RelationsError("The inside record's relations zone holds an entry where it does not; describe the table again.")
    return typing.cast("dict[str, object]", value)


# -- which columns are modelled (from the description's own blocks) ---------------------------------


# Why a column is kept: it names the person, or it is an identifier (both record numbers, of which the
# marginals zone keeps no value).
NAMES_THE_PERSON = "names the person"
AN_IDENTIFIER = "an identifier"
RECORD_NUMBERS = (NAMES_THE_PERSON, AN_IDENTIFIER)


@dataclasses.dataclass(frozen=True)
class ColumnSpec:
    """One column as the relations zone reads it: its kind (`number`, `label` or '' kept), its top code, its spellings."""

    name: str
    place: int
    kind: str
    top: int
    spellings: "tuple[str, ...]"
    why_kept: str
    # Lane IN-7 (`inside_holds.carried_spec`): the spellings are the column's real ones the readers let through,
    # each written as it is, the rest drawn from their real counts.
    carried: bool = False
    # The description publishes the column fixed per patient (its grain's class `patient_fixed`, read by `specs_of`):
    # the twin then holds it once a person whatever chance says (`level_of`, lane STATREV-2).
    fixed: bool = False
    # The description publishes the column's counts beside the persons' numbers of rows (a chain family holding the
    # rows per patient, or the patient layer's census of its rows; `sized_by_the_description`, lane FIXE1).
    sized: bool = False


def number_of(text: object) -> "float | None":
    """A cell's number where the whole cell is one (finite), else None."""
    return _number(text)


def _block_spellings(block: "dict[str, object]") -> "tuple[str, ...]":
    """A label block's published spellings: every level's variants (the cells as written)."""
    levels = block["levels"] if "levels" in block else None
    out: "list[str]" = []
    if not isinstance(levels, list):
        return ()
    for level in levels:
        if not isinstance(level, dict):
            continue
        variants = level["variants"] if "variants" in level else None
        if isinstance(variants, dict):
            for spelling in variants:
                if isinstance(spelling, str):
                    out += [spelling]
    return tuple(out)


def column_spec(block: object, place: int, persons: "tuple[str, ...]") -> ColumnSpec:
    """How the relations zone reads one column block of a description written (a dict as `profile.serialize` holds it)."""
    if not isinstance(block, dict):
        return ColumnSpec("", place, "", 0, (), "not a column block")
    name = block["name"] if "name" in block and isinstance(block["name"], str) else ""
    role = block["role"] if "role" in block and isinstance(block["role"], str) else ""
    structural = block["structural_role"] if "structural_role" in block else ""
    top = block["top_coded"] if "top_coded" in block and isinstance(block["top_coded"], int) else 0
    why = ""
    if name in persons:
        why = NAMES_THE_PERSON
    elif structural == "identifier":
        why = AN_IDENTIFIER
    elif top not in (0, 90):
        why = "a Safe Harbor top code other than an age's"
    else:
        for key in KEPT_KEYS:
            if key in block and block[key]:
                why = f"carries {key}"
                break
    if not why and role in NUMBER_ROLES:
        return ColumnSpec(name, place, NUMBER, top, (), "")
    if not why and role in LABEL_ROLES:
        return ColumnSpec(name, place, LABEL, 0, _block_spellings(block), "")
    return ColumnSpec(name, place, "", top, (), why or f"its kind ({role}) is drawn by the description")


def record_document(document: object, rows_described: object) -> object:
    """The description the inside record reads its columns' holds from: `document`, each column the patient layer
    holds read as the rows' description wrote it (batch 4y's fix round, Codex's review of the batch, item 1).

    The patient layer empties the block of a repeated column no row family
    carries (contract 4.6c.5, S30: no key but its name, place and role), so
    its age top code, its year cut, its identifier reading and every other
    hold were lost to the record, and the twin's writer drew it from the
    record's model uncapped (981 ages past 90 on a table of ages fixed but
    once a person). `rows_described` is the description of the same run
    before the layer (its `columns` blocks, one a column, the rows' own);
    each column `document`'s `grain` classes `held` takes that block, so
    the record keeps it as the rows' description held it. A document with
    no `grain`, or no `rows_described`, comes back as it is. Raises
    nothing; reads the documents alone; no I/O.
    """
    if not isinstance(document, dict) or not isinstance(rows_described, dict):
        return document
    relationships = document["relationships"] if "relationships" in document else None
    grain = relationships["grain"] if isinstance(relationships, dict) and "grain" in relationships else None
    classes = grain["classes"] if isinstance(grain, dict) and "classes" in grain else None
    held: "set[str]" = set()
    if isinstance(classes, list):
        for entry in classes:
            if not isinstance(entry, dict) or "class" not in entry or "column" not in entry:
                continue
            if entry["class"] == "held" and isinstance(entry["column"], str):
                held = held | {entry["column"]}
    columns = document["columns"] if "columns" in document else None
    rows_columns = rows_described["columns"] if "columns" in rows_described else None
    if not held or not isinstance(columns, list) or not isinstance(rows_columns, list):
        return document
    by_name: "dict[str, object]" = {}
    for block in rows_columns:
        if isinstance(block, dict) and "name" in block and isinstance(block["name"], str):
            by_name[block["name"]] = block
    read: "list[object]" = []
    for block in columns:
        name = block["name"] if isinstance(block, dict) and "name" in block else None
        read += [by_name[name] if isinstance(name, str) and name in held and name in by_name else block]
    out: "dict[str, object]" = {}
    for key in document:
        out[key] = read if key == "columns" else document[key]
    return out


def fixed_by_the_description(document: object) -> "frozenset[str]":
    """The columns a description publishes fixed per patient: its `grain`'s class `patient_fixed` (none without one)."""
    relationships = document["relationships"] if isinstance(document, dict) and "relationships" in document else None
    grain = relationships["grain"] if isinstance(relationships, dict) and "grain" in relationships else None
    classes = grain["classes"] if isinstance(grain, dict) and "classes" in grain else None
    fixed: "set[str]" = set()
    if isinstance(classes, list):
        for entry in classes:
            if isinstance(entry, dict) and "class" in entry and "column" in entry:
                if entry["class"] == "patient_fixed" and isinstance(entry["column"], str):
                    fixed = fixed | {entry["column"]}
    return frozenset(fixed)


def sized_by_the_description(document: object) -> "frozenset[str]":
    """The columns whose counts a description publishes beside the persons' numbers of rows (lane FIXE1): each column
    of a chain family holding `ROWS_PER_PATIENT`, child or parent, and each patient-fixed column whose rows the
    patient layer counts (its grain's `fixed_rows`); none without them. Reads the document alone; raises nothing."""
    relationships = document["relationships"] if isinstance(document, dict) and "relationships" in document else None
    if not isinstance(relationships, dict):
        return frozenset()
    found: "set[str]" = set()
    grain = relationships["grain"] if "grain" in relationships else None
    counted = grain["fixed_rows"] if isinstance(grain, dict) and "fixed_rows" in grain else None
    if isinstance(counted, list):
        for entry in counted:
            if isinstance(entry, dict) and "column" in entry and isinstance(entry["column"], str):
                found = found | {entry["column"]}
    statistical = relationships["statistical"] if "statistical" in relationships else None
    chain = statistical["chain"] if isinstance(statistical, dict) and "chain" in statistical else None
    if isinstance(chain, list):
        for family in chain:
            if not isinstance(family, dict):
                continue
            names: "list[str]" = []
            child = family["child"] if "child" in family else None
            if isinstance(child, str):
                names += [child]
            parents = family["parents"] if "parents" in family else None
            if isinstance(parents, list):
                for parent in parents:
                    if isinstance(parent, dict) and "column" in parent and isinstance(parent["column"], str):
                        names += [parent["column"]]
            if ROWS_PER_PATIENT in names:
                found = found | set(name for name in names if name != ROWS_PER_PATIENT)
    return frozenset(found)


def specs_of(document: object) -> "list[ColumnSpec]":
    """Every column of a description written, read by `column_spec`, with the persons its settings name; each column
    the description publishes fixed per patient marked so (`fixed_by_the_description`, lane STATREV-2), and each whose
    counts it publishes beside the persons' numbers of rows (`sized_by_the_description`, lane FIXE1)."""
    columns = document["columns"] if isinstance(document, dict) and "columns" in document else None
    settings = document["settings"] if isinstance(document, dict) and "settings" in document else None
    persons: "list[str]" = []
    named = settings["person_columns"] if isinstance(settings, dict) and "person_columns" in settings else None
    if isinstance(named, list):
        for each in named:
            if isinstance(each, str):
                persons += [each]
    fixed = fixed_by_the_description(document)
    sized = sized_by_the_description(document)
    out: "list[ColumnSpec]" = []
    if isinstance(columns, list):
        for place in range(len(columns)):
            spec = column_spec(columns[place], place, tuple(persons))
            if spec.name and spec.name in fixed:
                spec = dataclasses.replace(spec, fixed=True)
            if spec.name and spec.name in sized:
                spec = dataclasses.replace(spec, sized=True)
            out += [spec]
    return out


# -- one column encoded: its marginal over all rows, its sample's values ----------------------------


# THE FIT'S COLUMNS HELD COMPACTLY (lane WIDE-3). Each modelled column's values on the fit's rows stand in memory from
# the moment it is read until the fit ends, every column at once, and a Python list held a pointer a row and a Python
# float a different value: about 40 bytes a fit row for a number before its turn (its states and its places) and 16 to
# 40 after it (its frame's scores), 8 for a label -- about 60 bytes a fit row a modelled column with the rest of the
# fit, 11.7 GB of a table of 1,000 columns at the fit's 200,000 rows. They are now held as their values alone: a
# state and a label's code a byte a row (`bytes`, every code below `LEVEL_CAP` + 1), and a number's places and
# scores as `HeldNumbers` -- its different values as binary64 bytes and each row's place among them in one or two
# bytes, or the values themselves, 8 bytes a row, where they are many. A reader is handed the plain list
# (`_numbers_of`), each value the one held, bit for bit; so the zone, its fits and every key of the fits kept are the
# as-built ones, and the column costs 2 to 10 bytes a fit row, not 8 to 40.
NUMBERS_TABLE_MOST = 65_536


@dataclasses.dataclass(frozen=True)
class HeldNumbers:
    """A column of finite binary64 values held compactly (lane WIDE-3): its different values (`table`, 8 bytes each,
    little-endian, in the order first met; a nought keyed by its sign, so -0.0 is held apart from 0.0) and each row's
    place among them (`places`, `width` bytes a row, little-endian); or, where it holds more than `NUMBERS_TABLE_MOST`
    different values, the values themselves (`table`, a value a row; no places, `width` 0). `rows` is its length."""

    rows: int
    table: "bytes | bytearray"
    places: bytes
    width: int


def held_numbers(values: "list[float]") -> "HeldNumbers | list[float]":
    """`values` held as `HeldNumbers`, or the list itself where one of them is not finite (binary64 bytes hold every
    finite value exactly, and nothing here reads another as one). `_numbers_of` gives back the same values, bit for
    bit, in order. A fixed function of its argument."""
    for value in values:
        if not math.isfinite(value):
            return values
    index: "dict[object, int]" = {}
    table: "list[float]" = []
    places: "list[int]" = []
    for value in values:
        key: object = value if value != 0.0 else f"{value}"
        if key not in index:
            if len(table) >= NUMBERS_TABLE_MOST:
                return HeldNumbers(len(values), arrays.value_table(values), b"", 0)
            index[key] = len(table)
            table += [value]
        places += [index[key]]
    width = 1 if len(table) <= 256 else 2
    packed = bytearray(width * len(places))
    for byte in range(width):
        packed[byte::width] = bytes([(place >> (8 * byte)) & 255 for place in places])
    return HeldNumbers(len(values), arrays.value_table(table), bytes(packed), width)


def _numbers_of(values: "HeldNumbers | list[float]") -> "list[float]":
    """The plain list of a column held by `held_numbers` (a new list), or the list itself where it was not held.

    Each different value is one float object, every row holding it pointing to it (as `normal_scores` makes its
    list: one score a tie), so a list read back holds a pointer a row and a float a different value, not a float a
    row: a design that reads a few-valued parent's scores costs what it cost before."""
    if isinstance(values, list):
        return values
    table = arrays.held_values(values.table, b"", 0)
    if values.width == 0:
        return table
    places = values.places
    if values.width == 1:
        return [table[place] for place in places]
    return [table[low | (high << 8)] for low, high in zip(places[0::2], places[1::2])]


def _small_codes(codes: "list[int]") -> "bytes | list[int]":
    """Whole numbers from nought held a byte each where every one is below 256 (a state, a label's code), else the list."""
    for code in codes:
        if code < 0 or code > 255:
            return codes
    return bytes(codes)


@dataclasses.dataclass
class Encoded:
    """One modelled column: its zone entry (marginal over all rows) and its values on the fit's rows (lane WIDE-3:
    its states and codes a byte a row, its places held as `HeldNumbers`; a list where built so)."""

    entry: "dict[str, object]"
    states: "bytes | list[int]"
    positions: "HeldNumbers | list[float]"
    codes: "bytes | list[int]"
    # The description publishes the column over its persons (`ColumnSpec.fixed`), and beside the persons' numbers of rows
    # (`ColumnSpec.sized`): lane FIXE1, `DEALT`.
    fixed: bool = False
    sized: bool = False


def _grid_of(ordered: "list[float]") -> "list[float]":
    last = len(ordered) - 1
    return [ordered[(k * last) // (GRID - 1)] for k in range(GRID)]


def _place_of(cell: str) -> "float | None":
    """A cell's place on the number line: its number, or a censoring atom's place; None for anything else."""
    value = _number(cell)
    if value is not None:
        return value
    atom = _atom(cell)
    return atom[0] if atom is not None else None


# A number written inside a wrapper (`72.5 kg`, `$12.00`, `45 years`) is read as its number where at least this
# share of a column's cells that are not bare numbers wear one wrapper (lane IN-7: the column is modelled, its
# number drawn and written back inside the wrapper; a cell wearing another wrapper is a word of the column).
WRAPPER_SHARE = 0.95
_FIGURES = "0123456789"


def wrapped(text: object) -> "tuple[str, str, str] | None":
    """A cell written as one number inside a wrapper: its prefix, its number as written, its suffix; None for any other cell.

    The number is the first run of figures with at most one point (a
    point just before the run joins it, a minus sign at the cell's start
    too); a wrapper holds no figure, and a bare number has none.
    """
    bare = _bare(text)
    start = -1
    for place in range(len(bare)):
        if bare[place] in _FIGURES:
            start = place
            break
    if start < 0:
        return None
    if start > 0 and bare[start - 1] == ".":
        start -= 1
    if start == 1 and bare[0] == "-":
        start = 0
    end = start + 1 if bare[start] in "-." else start
    pointed = bare[start] == "."
    while end < len(bare) and (bare[end] in _FIGURES or (bare[end] == "." and not pointed)):
        if bare[end] == ".":
            pointed = True
        end += 1
    prefix, core, suffix = bare[:start], bare[start:end], bare[end:]
    if not prefix and not suffix:
        return None
    for character in prefix + suffix:
        if character in _FIGURES:
            return None
    if _number(core) is None:
        return None
    return prefix, core, suffix


def common_wrapper(cells: "list[str]") -> "tuple[str, str] | None":
    """The one wrapper a number column's cells wear, where `WRAPPER_SHARE` of its cells that are not bare numbers wear it."""
    tallies: "dict[tuple[str, str], int]" = {}
    others = 0
    for cell in cells:
        bare = _bare(cell)
        if not bare or _number(bare) is not None or _atom(bare) is not None:
            continue
        others += 1
        found = wrapped(bare)
        if found is not None:
            key = (found[0], found[2])
            tallies[key] = (tallies[key] if key in tallies else 0) + 1
    ranked = sorted((-tallies[key], key) for key in tallies)
    if not ranked or -ranked[0][0] < MIN_ROWS or -ranked[0][0] < WRAPPER_SHARE * others:
        return None
    return ranked[0][1]


def _place_in(cell: str, wrapper: "tuple[str, str] | None") -> "float | None":
    """A cell's place on the number line, a number inside the column's wrapper read as its number."""
    if wrapper is not None:
        found = wrapped(cell)
        if found is not None and (found[0], found[2]) == wrapper:
            return _number(found[1])
    return _place_of(cell)


def _spike_text(cells: "list[str]", place: float, wrapper: "tuple[str, str] | None" = None) -> str:
    """The commonest spelling of the cells at one place (a spike's text)."""
    spellings: "dict[str, int]" = {}
    for cell in cells:
        bare = _bare(cell)
        if bare and _place_in(bare, wrapper) == place:
            spellings[bare] = (spellings[bare] if bare in spellings else 0) + 1
    ranked = sorted((-spellings[text], text) for text in spellings)
    return ranked[0][1] if ranked else ""


def encode_number(spec: ColumnSpec, cells: "list[str]", rows: "list[int]") -> "Encoded | None":
    """A number column's entry (grid over all rows, decimals, atoms, spikes, states) and its fit rows' states and places."""
    positions: "list[float]" = []
    decimals: "dict[int, int]" = {}
    atoms: "dict[str, tuple[float, int]]" = {}
    counts = [0 for _state in range(STATES)]
    # How the numbers are written: in fixed point, or with an exponent (each exponent's form counted).
    fixed_cells = 0
    exponent_cells = 0
    forms: "dict[tuple[int, str, bool, int], int]" = {}
    wrapper = common_wrapper(cells)
    fractional = False
    shaped: "dict[str, int]" = {}
    for cell in cells:
        bare = _bare(cell)
        if not bare:
            counts[EMPTY] += 1
            continue
        value = _number(bare)
        if value is not None:
            positions += [value]
            fractional = fractional or value != int(value)
            if FILLERS_KEPT and parsing.filler_figures(bare):
                shaped[bare] = (shaped[bare] if bare in shaped else 0) + 1
            places = _decimals(bare)
            decimals[places] = (decimals[places] if places in decimals else 0) + 1
            written = _exponent_form(bare) if ("e" in bare or "E" in bare) else None
            if written is None:
                fixed_cells += 1
            else:
                exponent_cells += 1
                key = (written[0], written[1], written[2], written[3])
                forms[key] = (forms[key] if key in forms else 0) + 1
            continue
        atom = _atom(bare)
        if atom is not None:
            positions += [atom[0]]
            atoms[atom[1]] = (atom[0], (atoms[atom[1]][1] if atom[1] in atoms else 0) + 1)
            continue
        found = wrapped(bare) if wrapper is not None else None
        if found is not None and (found[0], found[2]) == wrapper:
            inner = _number(found[1])
            if inner is not None:
                positions += [inner]
                fractional = fractional or inner != int(inner)
                places = _decimals(found[1])
                decimals[places] = (decimals[places] if places in decimals else 0) + 1
                continue
        counts[WORD] += 1
    if len(positions) < MIN_ROWS or len(set(positions)) < 3:
        return None
    ordered = sorted(positions)
    del positions
    # ...its fillers set apart (`FILLERS_KEPT`): out of its quantile function, kept as spellings where enough rows hold
    # them, their rows present either way.
    fill, filled = _fillers_of(shaped, ordered)
    if filled:
        ordered = [place for place in ordered if place not in filled]
        if len(ordered) < MIN_ROWS or len(set(ordered)) < 3:
            return None
    spikes: "list[object]" = [None, None]
    low_end, high_end = ordered[0], ordered[len(ordered) - 1]
    at_low = len([place for place in ordered if place == low_end])
    at_high = len([place for place in ordered if place == high_end])
    rest = len(ordered)
    for side, place, held in ((0, low_end, at_low), (1, high_end, at_high)):
        if held >= MIN_ROWS and held >= SPIKE_SHARE * len(ordered) and rest - held >= MIN_ROWS:
            spikes[side] = [place, _spike_text(cells, place, wrapper)]
            rest = rest - held
    lowest = spikes[0][0] if isinstance(spikes[0], list) else None
    highest = spikes[1][0] if isinstance(spikes[1], list) else None
    middle = [place for place in ordered if place != lowest and place != highest]
    del ordered
    counts[LOW] = at_low if lowest is not None else 0
    counts[HIGH] = at_high if highest is not None else 0
    counts[PRESENT] = len(middle) + sum(shaped[cell] for cell in shaped if _number(cell) in filled)
    if len(set(middle)) < 3:
        return None
    kept_atoms: "list[list[object]]" = []
    for text in sorted(atoms):
        if atoms[text][1] >= MIN_ROWS:
            kept_atoms += [[atoms[text][0], text]]
    places_mode = 0
    best = -1
    for places in sorted(decimals):
        if decimals[places] > best:
            best, places_mode = decimals[places], places
    entry: "dict[str, object]" = {
        "name": spec.name, "place": spec.place, "kind": NUMBER, "grid": _grid_of(middle),
        "decimals": places_mode, "atoms": kept_atoms, "spikes": spikes, "top": spec.top, "states": counts,
    }
    # ...and where every number it writes is whole, whatever its decimals (`2.0`, a count a program wrote as a float):
    # its drawn numbers are written whole too (`WHOLE_KEPT`). Written only where so, so another column's entry stands.
    if WHOLE_KEPT and not fractional:
        entry[WHOLE] = True
    if fill:
        entry[FILL] = fill
    if exponent_cells > fixed_cells:
        # A column most of whose numbers are written with an exponent writes its twin so: its commonest form
        # (the mantissa's places, the mark, a plus shown, the power's figures), so `1.234e-6` stays `1.234e-6`.
        ranked = sorted((-forms[key], key) for key in forms)
        chosen = ranked[0][1]
        entry["exponent"] = [chosen[0], chosen[1], chosen[2], chosen[3]]
    if wrapper is not None:
        entry["wrapper"] = [wrapper[0], wrapper[1]]
    del middle
    states: "list[int]" = []
    places_of: "list[float]" = []
    for row in rows:
        bare = _bare(cells[row])
        spot = _place_in(bare, wrapper) if bare else None
        if not bare:
            states += [EMPTY]
            places_of += [0.0]
        elif spot is None:
            states += [WORD]
            places_of += [0.0]
        else:
            states += [LOW if spot == lowest else (HIGH if spot == highest else PRESENT)]
            places_of += [spot]
    return Encoded(entry, _small_codes(states), held_numbers(places_of), [])


def encode_label(spec: ColumnSpec, cells: "list[str]", rows: "list[int]") -> "Encoded | None":
    """A label column's entry (its modelled published spellings and their counts over all rows) and its fit rows' codes."""
    allowed = set(spec.spellings)
    counts: "dict[str, int]" = {}
    for cell in cells:
        if not isinstance(cell, str):
            raise TypeError("synthtwin reads a table's cells as text only.")
        counts[cell] = (counts[cell] if cell in counts else 0) + 1
    ranked = sorted((-counts[cell], cell) for cell in counts if (cell in allowed or not _bare(cell)))
    levels: "list[str]" = []
    level_counts: "list[int]" = []
    for negative, cell in ranked:
        if len(levels) < LEVEL_CAP and -negative >= MIN_ROWS:
            levels += [cell]
            level_counts += [-negative]
    if len(levels) < 1:
        return None
    rest_rows = len(cells) - sum(level_counts)
    if len(levels) + (1 if rest_rows > 0 else 0) < 2:
        return None
    code_of: "dict[str, int]" = {}
    for code in range(len(levels)):
        code_of[levels[code]] = code
    rest_code = len(levels)
    codes = _small_codes([code_of[cells[row]] if cells[row] in code_of else rest_code for row in rows])
    entry: "dict[str, object]" = {
        "name": spec.name, "place": spec.place, "kind": LABEL, "levels": levels, "counts": level_counts,
        "rest": rest_rows,
    }
    if spec.carried:
        # The rest's own spellings with their real counts (lane IN-7): a rest row of the twin is drawn among them,
        # the rows of a spelling the readers hold filled from the description's twin as before.
        others = sorted((-counts[cell], cell) for cell in counts if cell in allowed and cell not in code_of
                        and _bare(cell))
        entry["carried"] = True
        entry["others"] = [[cell, -negative] for negative, cell in others[:OTHERS_CAP]]
    return Encoded(entry, [], [], codes)


def encode(spec: ColumnSpec, cells: "list[str]", rows: "list[int]", persons: "Persons | None" = None) -> "Encoded | None":
    """One column encoded for the zone, or None where it is kept on the description's twin.

    Where a person column repeats (`persons`), a column held once a person
    is described over each person's first row (its shape a person, not a
    row), and a number counting each person's rows in row order is a
    sequence the twin writes as its own rows' places, with no fit.
    """
    if spec.kind not in (NUMBER, LABEL):
        return None
    level = level_of(spec, cells, persons)
    if level == SEQUENCE:
        states: "list[int]" = []
        places: "list[float]" = []
        for row in rows:
            value = _number(cells[row])
            states += [PRESENT if value is not None else EMPTY]
            places += [value if value is not None else 0.0]
        entry: "dict[str, object]" = {"name": spec.name, "place": spec.place, "kind": NUMBER, "level": SEQUENCE}
        return Encoded(entry, _small_codes(states), held_numbers(places), [])
    if level == PATIENT and persons is not None:
        described = [cells[row] for row in range(len(cells)) if persons.first[row]]
        mapped = [0 for _row in range(len(cells))]
        firsts: "dict[int, int]" = {}
        for row in range(len(cells)):
            if persons.first[row]:
                firsts[persons.person[row]] = len(firsts)
        for row in range(len(cells)):
            mapped[row] = firsts[persons.person[row]]
        found = (encode_number(spec, described, [mapped[row] for row in rows]) if spec.kind == NUMBER
                 else encode_label(spec, described, [mapped[row] for row in rows]))
    else:
        found = encode_number(spec, cells, rows) if spec.kind == NUMBER else encode_label(spec, cells, rows)
    if found is None and spec.kind == NUMBER:
        # ...a number of too few values for a grid is read as a label of its spellings (lane GATE-1).
        few = few_valued_spec(spec, cells)
        return encode(few, cells, rows, persons) if few is not None else None
    if found is not None:
        found.entry["level"] = level
        found.fixed = spec.fixed and level == PATIENT
        found.sized = spec.sized
        # ...and, for a carried label of the rows, how often a person's rows repeat an earlier row's SPELLING (lane
        # FIXJ1, `REPEAT_SPELT_KEY`): the level-wise share counts the rest's many spellings as one level.
        if (REPEATS and SPILL_REPEATS and spec.kind == LABEL and level == ROW and persons is not None
                and persons.repeats and "others" in found.entry):
            spelt = spelling_repeat_share(cells, persons.person, rows)
            if spelt is not None:
                found.entry[REPEAT_SPELT_KEY] = spelt
    return found


def spelling_repeat_share(cells: "list[str]", owners: "list[int]", rows: "list[int]") -> "float | None":
    """The share of the given rows, each after the first of its person, whose spelling an earlier given row of the
    same person writes (lane FIXJ1, `REPEAT_SPELT_KEY`); None where fewer than `MIN_ROWS` rows follow a person's first.
    Counts only -- a share, never a spelling; a fixed function of its arguments; raises nothing."""
    number_of: "dict[str, int]" = {}
    spelt: "list[int]" = [0 for _row in range(len(cells))]
    for row in rows:
        cell = cells[row]
        if cell not in number_of:
            number_of[cell] = len(number_of)
        spelt[row] = number_of[cell]
    return repeat_share(spelt, owners, sorted(rows))


# A FEW-VALUED NUMBER READ AS A LABEL OF ITS SPELLINGS (lane GATE-1). A number column holding fewer than three values
# besides its spikes -- packs a day written 0.5, 1, 1.5 or 2; an item scored 0 to 3; a form's answer exported as its
# code 1, 2 or 3 -- has no grid a score can be ranked onto, so `encode_number` declines it, and it was KEPT: its cells
# the description's twin's, laid on rows with no regard to any other column. So neither its presence nor its values
# followed the answer that asks it, and no column after it could follow it: on invented forms of 20,000 rows, packs a
# day filled after "smokes: no" on 3,448 rows (22 % of them) and empty after "yes" on 3,448 (77 %); a smoking status
# exported as 1, 2 or 3 left the cigarettes a day of its current smokers empty on 82 % of them; a pain item scored 0 to
# 3 left its site and its minutes empty on half the rows that scored a pain (49.5 %). Such a column is now encoded as a
# label whose levels are its own spellings that are numbers (each at least `MIN_ROWS` rows, an empty cell among them):
# its presence and its values are fitted on the columns before it, the columns after it read its levels, and its twin
# is written with the description's twin's own cells for it (`redeal_label`), so every cell and every count of that
# twin stands. A column top-coded under Safe Harbor stays kept.


def few_valued_spec(spec: ColumnSpec, cells: "list[str]") -> "ColumnSpec | None":
    """A number column `encode_number` declines, read as a label of its own spellings that are numbers; None where it is
    top-coded (its cells are kept on the description's twin).

    Accepts a number column's spec and its cells (text); a fixed function
    of them, in the order each spelling is first met. Reads no other column.
    """
    if spec.kind != NUMBER or spec.top:
        return None
    met: "dict[str, bool]" = {}
    spellings: "list[str]" = []
    for cell in cells:
        if cell not in met:
            met[cell] = True
            if _number(cell) is not None:
                spellings += [cell]
    # ...keeping the description's word that its counts stand beside the persons' numbers of rows (`sized`, lane
    # FIXE1): the outside review of release 40l, item 6, measured a flag published so dealt person by person once
    # converted, its 28,000 rows of `1` written 28,080, 28,020 and 28,160 at three seeds.
    return ColumnSpec(spec.name, spec.place, LABEL, 0, tuple(spellings), "", fixed=spec.fixed, sized=spec.sized)


# -- a count and the time it was counted over (lane STATS-C) -------------------------------------------

# THE COUNTS OVER AN OBSERVED TIME. Each column is fitted on the columns before it, so a count written before the
# time it was counted over (admissions, then the days each patient was followed) was fitted without that time and the
# time was fitted on the count: the twin's admissions a year fell with the time followed (0.99 on the fifth followed
# shortest, 0.59 on the middle fifth, against a real 0.65 to 0.68 on every fifth) and the treatment's rate ratio was
# short (-0.22 against -0.31 on the battery's methods table). A number is read as a count's OBSERVED TIME where the
# count is a count of events -- whole numbers from nought, nought among them -- the time is above nought on every row
# both hold a number, and the count grows as a power of the time within `EXPOSURE_POWER` (a Poisson fit of the count
# on the logarithm of the time, its robust z at least `EXPOSURE_Z`): the count of a rate. Such a time is fitted just
# before its count, so the count is fitted on it. Two readings of one measure (a pressure by two methods, whole
# numbers, one about the other's size) grow as the power one too, but take no nought: they keep their order.
EXPOSURE_POWER = (0.7, 1.3)
EXPOSURE_Z = 3.29
EXPOSURE_ROWS = 200
# The rows a pair is read on, spread over the fit's rows: a first look at most `EXPOSURE_SCREEN` (the correlation of
# the count with the time's logarithm, which must reach `EXPOSURE_Z`), then the fit on at most `EXPOSURE_FIT`.
EXPOSURE_SCREEN = 2_000
EXPOSURE_FIT = 20_000
_EXPOSURE_STEPS = 25
_NUMBERED = (PRESENT, LOW, HIGH)


def _counted(column: Encoded, positions: "list[float] | None" = None) -> "list[float | None] | None":
    """A count's values on the fit rows (None on a row holding no number), or None where it is not whole numbers of
    nought or more, nought among them, taking three values or more. `positions`, where given, are the column's places
    already read (`_numbers_of`)."""
    places = positions if positions is not None else _numbers_of(column.positions)
    out: "list[float | None]" = []
    seen: "dict[float, bool]" = {}
    for row in range(len(column.states)):
        if column.states[row] not in _NUMBERED:
            out += [None]
            continue
        value = places[row]
        if value < 0.0 or value != float(int(value)):
            return None
        seen[value] = True
        out += [value]
    return out if len(seen) >= 3 and 0.0 in seen else None


@dataclasses.dataclass
class _Time:
    """A time's values on the fit rows (None on a row holding no number), its logarithms made once a row as read."""

    values: "list[float | None]"
    logs: "dict[int, float]"


def _timed(column: Encoded) -> "_Time | None":
    """A time's values on the fit rows, or None where a number is nought or less."""
    places = _numbers_of(column.positions)
    out: "list[float | None]" = []
    for row in range(len(column.states)):
        if column.states[row] not in _NUMBERED:
            out += [None]
            continue
        value = places[row]
        if value <= 0.0:
            return None
        out += [value]
    return _Time(out, {})


def _log_at(time: _Time, row: int) -> float:
    if row not in time.logs:
        time.logs[row] = chain_walk.natural_log(typing.cast(float, time.values[row]))
    return time.logs[row]


def _spread_rows(rows: "list[int]", most: int) -> "list[int]":
    """At most ``most`` of ``rows``, spread evenly over them (every row where they are fewer)."""
    if len(rows) <= most:
        return rows
    return [rows[(at * len(rows)) // most] for at in range(most)]


def _poisson_sums(shifted: "list[float]", alpha: float,
                  beta: float) -> "tuple[list[float], float, float, float]":
    rates = [chain_walk.exponential(min(_ETA_CAP, alpha + beta * x)) for x in shifted]
    s0 = math.fsum(rates)
    s1 = math.fsum([rate * x for rate, x in zip(rates, shifted)])
    s2 = math.fsum([rate * x * x for rate, x in zip(rates, shifted)])
    return rates, s0, s1, s2


def exposure_power(counts_of: "list[float | None]", time: _Time) -> "tuple[float, float] | None":
    """The power of a time a count grows by, and its robust z: a Poisson fit of the count on 1 and the time's
    logarithm (`_counted`'s and `_timed`'s readings of two encodings).

    Read on the fit rows where both hold a number, at most `EXPOSURE_FIT` of them spread over the rest, after a first
    look on at most `EXPOSURE_SCREEN`: None where fewer than `EXPOSURE_ROWS` rows stand, where the count's
    correlation with the logarithm does not reach `EXPOSURE_Z` there, or where the fit does not settle. A fixed
    function of its arguments: binary64 arithmetic in the order written, `chain_walk`'s logarithm and exponential,
    sums by `math.fsum`.
    """
    both = [row for row in range(min(len(counts_of), len(time.values)))
            if counts_of[row] is not None and time.values[row] is not None]
    if len(both) < EXPOSURE_ROWS:
        return None
    look = _spread_rows(both, EXPOSURE_SCREEN)
    first = [typing.cast(float, counts_of[row]) for row in look]
    second = [_log_at(time, row) for row in look]
    m1 = math.fsum(first) / len(first)
    m2 = math.fsum(second) / len(second)
    sxy = math.fsum([(a - m1) * (b - m2) for a, b in zip(first, second)])
    sxx = math.fsum([(a - m1) * (a - m1) for a in first])
    syy = math.fsum([(b - m2) * (b - m2) for b in second])
    if sxx <= 0.0 or syy <= 0.0 or sxy / math.sqrt(sxx * syy) * math.sqrt(len(look)) < EXPOSURE_Z:
        return None
    fitted = _spread_rows(both, EXPOSURE_FIT)
    counts = [typing.cast(float, counts_of[row]) for row in fitted]
    logs = [_log_at(time, row) for row in fitted]
    mean = math.fsum(counts) / len(counts)
    if mean <= 0.0:
        return None
    centre = math.fsum(logs) / len(logs)
    shifted = [value - centre for value in logs]
    alpha, beta = chain_walk.natural_log(mean), 0.0
    for _step in range(_EXPOSURE_STEPS):
        rates, s0, s1, s2 = _poisson_sums(shifted, alpha, beta)
        g0 = math.fsum([y - rate for y, rate in zip(counts, rates)])
        g1 = math.fsum([(y - rate) * x for y, rate, x in zip(counts, rates, shifted)])
        det = s0 * s2 - s1 * s1
        if det <= 0.0:
            return None
        step0 = (s2 * g0 - s1 * g1) / det
        step1 = (s0 * g1 - s1 * g0) / det
        alpha, beta = alpha + step0, beta + step1
        if abs(step0) + abs(step1) < 1e-10:
            break
    rates, s0, s1, s2 = _poisson_sums(shifted, alpha, beta)
    det = s0 * s2 - s1 * s1
    if det <= 0.0:
        return None
    # The robust variance of the power: A^-1 B A^-1, B the sum of the rows' scores' outer products.
    b00 = math.fsum([(y - rate) * (y - rate) for y, rate in zip(counts, rates)])
    b01 = math.fsum([(y - rate) * (y - rate) * x for y, rate, x in zip(counts, rates, shifted)])
    b11 = math.fsum([(y - rate) * (y - rate) * x * x for y, rate, x in zip(counts, rates, shifted)])
    i10, i11 = -s1 / det, s0 / det
    variance = i10 * (b00 * i10 + b01 * i11) + i11 * (b01 * i10 + b11 * i11)
    if variance <= 0.0:
        return None
    return beta, beta / math.sqrt(variance)


def _level_of_entry(column: Encoded) -> str:
    return _text(column.entry["level"]) if "level" in column.entry else ROW


def exposures_first(encoded: "list[Encoded]") -> "list[Encoded]":
    """The columns in the order the zone fits them: the table's, each count's observed time moved to just before it.

    A number after a count, of the count's level (row, or once a person), is the count's observed time where
    `exposure_power` reads its power within `EXPOSURE_POWER` and its z at least `EXPOSURE_Z`; of several, the one
    whose power is nearest one. Each count takes at most one time and a time moves once, before the first count it
    is the time of. Every other column keeps its place. A fixed function of the encodings.
    """
    # Which numbers are counts and which are times, read first; each one's values are read again when a pair reads
    # them (lane WIDE-3): held for every number at once, they were a pointer a fit row a number beside the columns
    # (and each time's logarithms as read), and they are the same values read twice.
    counts: "set[int]" = set()
    times: "set[int]" = set()
    for place in range(len(encoded)):
        column = encoded[place]
        if _text(column.entry["kind"]) != NUMBER or _level_of_entry(column) == SEQUENCE:
            continue
        if _counted(column) is not None:
            counts = counts | {place}
        if _timed(column) is not None:
            times = times | {place}
    before: "dict[int, int]" = {}
    taken: "dict[int, bool]" = {}
    for first in range(len(encoded)):
        if first in taken or first not in counts:
            continue
        counted_first = typing.cast("list[float | None]", _counted(encoded[first]))
        best_distance = 0.0
        best = -1
        for later in range(first + 1, len(encoded)):
            if later in taken or later not in times or _level_of_entry(encoded[later]) != _level_of_entry(encoded[first]):
                continue
            read = exposure_power(counted_first, typing.cast("_Time", _timed(encoded[later])))
            if read is None:
                continue
            power, z = read
            if EXPOSURE_POWER[0] <= power <= EXPOSURE_POWER[1] and z >= EXPOSURE_Z:
                distance = abs(power - 1.0)
                if best < 0 or distance < best_distance:
                    best_distance, best = distance, later
        if best >= 0:
            taken[best] = True
            before[first] = best
    order: "list[Encoded]" = []
    for place in range(len(encoded)):
        if place in taken:
            continue
        if place in before:
            order += [encoded[before[place]]]
        order += [encoded[place]]
    return order


# -- an event and the time it was followed to (lane STATS-D) ----------------------------------------------------------

# THE TIME OF AN EVENT, READ ON ITS HAZARD'S SCALE. A table writes an event and the time each patient was followed to
# (died and the days followed: the death's day where it happened, the last day seen where it did not). Each number is
# fitted on its normal scores by a shift of the linear predictor and one residual shape, and a shift of a normal score
# cannot carry a hazard ratio: on the battery's cohort, keeping the real table's own outcomes and columns and drawing
# only the days followed again from such a fit read the complication's log hazard ratio 0.635 (0.664 with the
# residuals of each event's rows apart) against 0.767, and every twin read it 0.06 to 0.07 short. Drawn again from the
# same fit on the LOGARITHM OF THE CUMULATIVE HAZARD of the times, log(-log(1 - share)) -- the scale on which a shift is
# a proportional change of hazard -- it read 0.736. A number of whole units above nought on every row, of at least
# `EVENT_VALUES` different values (a count of days, hours or minutes followed), is read as an EVENT'S TIME where a
# two-level label of its level stands next to it in the order the zone fits them and that label's event rows hold
# lower logarithms of it by `EVENT_Z` or more (the event cuts its follow-up short); its event level is the spelling a
# yes reads as, else the rarer. Such a number's response is its hazard scores; as a parent of later columns it is read
# by its normal scores as every number is, and its draw ranks onto its grid as before, so every published fact stands.
EVENT_Z = 3.29
EVENT_SCREEN = 2_000
EVENT_VALUES = 30
# ...AND A STATUS OF THREE OR FOUR LEVELS WRITTEN AFTER ITS TIME (lane STATS-F): a readmission, a death that competes
# with it and a patient censored, beside the days to whichever came first. Read on normal scores and fitted before
# its status, the time carried each cause's effects short: on the battery's methods table the cause-specific Cox
# model's age term of the readmission 0.265 to 0.278 against a real 0.289 (an error of 0.006) and the Fine-Gray model's
# 0.218 to 0.233 against 0.245, on three draws of the zone alone at 100,000 rows. Such a status is the time's event
# label (`statuses_shorten`): its time is read on its hazard's scale, the status is fitted before it
# (`events_first`) and the time apart on each event level's rows and the others' (`_strata`; the level followed
# longest, `_censoring_level`, the others').
EVENT_STATUSES = True
EVENT_LEVELS = 4
# A status names an end of follow-up or an event in one of its levels (one of these words, its case aside); a label of
# three or four levels that names none is no status, whatever times its levels hold. On the battery's methods table at
# seeds 2 and 3 the grade of the first pressure (none, mild, moderate, severe), written just after the cuff pressure,
# held lower pressures on its lower grades past the event z, was read as the pressure's status, and the twin's two
# pressures lost their agreement (the spread of their differences 7.13 and 7.17 against a real 6.23).
_STATUS_WORDS = ("censored", "censor", "alive", "died", "dead", "death", "deceased", "lost", "lost to follow-up",
                 "withdrawn", "readmitted", "readmission", "event", "relapse", "recurrence", "transplant", "transferred",
                 "end of follow-up")
_EVENT_WORDS = ("y", "yes", "true", "1", "positive", "pos", "t", "dead", "died", "death", "event")


def _strata(name: str, event_of: "dict[str, str]", frames: "dict[str, Frame]", encoded: "list[Encoded]",
            present: "list[int]", by_person: bool) -> "tuple[str, list[int], list[tuple[int, list[int]]]] | None":
    """An event's time's kinds of fit rows (`EVENT_STRATA`): its label, the rows of the others among ``present``, and
    each event level's code with its rows (one for a two-level label; every level but the one followed longest for a
    status of `EVENT_LEVELS`, lane STATS-F); None where the time has no event label fitted before it, its rows repeat
    by person (``by_person``), or any kind holds fewer than `STRATUM_LEAST` rows."""
    if not EVENT_STRATA or by_person or name not in event_of or event_of[name] not in frames:
        return None
    label_name = event_of[name]
    label = _column_named(encoded, label_name)
    codes = frames[label_name].codes
    if len(typing.cast("list[str]", label.entry["levels"])) == 2:
        wanted = [_event_level(label)]
    else:
        timed = _timed(_column_named(encoded, name))
        if timed is None:
            return None
        followed = _censoring_level(label, timed)
        wanted = [code for code in range(len(typing.cast("list[str]", label.entry["levels"]))) if code != followed]
    kinds: "list[tuple[int, list[int]]]" = []
    for code in wanted:
        rows = [row for row in present if row < len(codes) and codes[row] == code]
        if len(rows) < STRATUM_LEAST:
            return None
        kinds += [(code, rows)]
    others = [row for row in present if not (row < len(codes) and codes[row] in wanted)]
    if len(others) < STRATUM_LEAST:
        return None
    return label_name, others, kinds


def _column_named(encoded: "list[Encoded]", name: str) -> Encoded:
    for column in encoded:
        if _text(column.entry["name"]) == name:
            return column
    raise RelationsError("synthtwin internal check: an event's label is not among the zone's columns.")


def _censoring_level(label: Encoded, time: _Time) -> int:
    """A status's level followed longest: the code whose rows hold the highest mean logarithm of the time, on at most
    `EVENT_SCREEN` fit rows spread over those holding both (the lowest code among equals). A fixed function of its
    arguments."""
    levels = len(typing.cast("list[str]", label.entry["levels"]))
    both = [row for row in range(min(len(label.codes), len(time.values)))
            if 0 <= label.codes[row] < levels and time.values[row] is not None]
    sides: "list[list[float]]" = [[] for _code in range(levels)]
    for row in _spread_rows(both, EVENT_SCREEN):
        sides[label.codes[row]] += [_log_at(time, row)]
    best, longest = -_INFINITY, 0
    for code in range(levels):
        if sides[code]:
            mean = math.fsum(sides[code]) / len(sides[code])
            if mean > best:
                best, longest = mean, code
    return longest


def statuses_shorten(label: Encoded, time: _Time) -> bool:
    """Whether a status of three to `EVENT_LEVELS` levels (lane STATS-F; a readmission, a death, a patient censored)
    is a time's event label: next to it, no rest, and the rows of at least one of its levels holding
    lower logarithms of the time than those of its level followed longest (`_censoring_level`) by `EVENT_Z` or more, on
    the rows `event_shortens` reads. A fixed function of its arguments."""
    levels = typing.cast("list[str]", label.entry["levels"])
    if not 3 <= len(levels) <= EVENT_LEVELS or _int(label.entry["rest"]) > 0:
        return False
    # ...and a status by its words (`_STATUS_WORDS`): a grade of a pressure written beside it (none, mild, moderate,
    # severe) holds lower pressures on its lower levels too, and read as a status it broke the pressure's relations.
    if not [level for level in levels if f"{_bare(level)}".lower() in _STATUS_WORDS]:
        return False
    followed = _censoring_level(label, time)
    both = [row for row in range(min(len(label.codes), len(time.values)))
            if 0 <= label.codes[row] < len(levels) and time.values[row] is not None]
    sides: "list[list[float]]" = [[] for _code in range(len(levels))]
    for row in _spread_rows(both, EVENT_SCREEN):
        sides[label.codes[row]] += [_log_at(time, row)]
    if len(sides[followed]) < MIN_ROWS:
        return False
    means = [math.fsum(side) / len(side) if side else 0.0 for side in sides]
    spreads = [math.fsum([(value - means[k]) * (value - means[k]) for value in sides[k]]) / (len(sides[k]) - 1)
               if len(sides[k]) > 1 else 0.0 for k in range(len(levels))]
    for code in range(len(levels)):
        if code == followed or len(sides[code]) < MIN_ROWS:
            continue
        error = math.sqrt(spreads[code] / len(sides[code]) + spreads[followed] / len(sides[followed]))
        if error > 0.0 and (means[code] - means[followed]) / error <= -EVENT_Z:
            return True
    return False


def _event_level(column: Encoded) -> int:
    """A two-level label's event level: its code whose spelling a yes reads as, else the rarer's."""
    levels = [f"{_bare(level)}".lower() for level in typing.cast("list[str]", column.entry["levels"])]
    for code in range(len(levels)):
        if levels[code] in _EVENT_WORDS:
            return code
    counts = typing.cast("list[int]", column.entry["counts"])
    return 0 if counts[0] < counts[1] else 1


def event_shortens(label: Encoded, time: _Time) -> bool:
    """Whether a two-level label's event rows hold lower logarithms of a time than its other rows, by `EVENT_Z` or more,
    on at most `EVENT_SCREEN` fit rows spread over those holding both (a fixed function of its arguments: binary64
    arithmetic in the order written, `chain_walk`'s logarithm, sums by `math.fsum`)."""
    levels = typing.cast("list[str]", label.entry["levels"])
    if len(levels) != 2 or _int(label.entry["rest"]) > 0:
        return False
    event = _event_level(label)
    both = [row for row in range(min(len(label.codes), len(time.values)))
            if label.codes[row] in (0, 1) and time.values[row] is not None]
    look = _spread_rows(both, EVENT_SCREEN)
    sides: "list[list[float]]" = [[], []]
    for row in look:
        sides[1 if label.codes[row] == event else 0] += [_log_at(time, row)]
    if len(sides[0]) < MIN_ROWS or len(sides[1]) < MIN_ROWS:
        return False
    means = [math.fsum(side) / len(side) for side in sides]
    spreads = [math.fsum([(value - means[k]) * (value - means[k]) for value in sides[k]]) / (len(sides[k]) - 1)
               for k in (0, 1)]
    error = math.sqrt(spreads[0] / len(sides[0]) + spreads[1] / len(sides[1]))
    return error > 0.0 and (means[1] - means[0]) / error <= -EVENT_Z


def events_first(encoded: "list[Encoded]") -> "list[Encoded]":
    """The columns in the order the zone fits them, each event's label written just after its time moved to just
    before it (`EVENTS_FIRST`), so the time is fitted apart on the event's rows and the others' (`EVENT_STRATA`); every
    other column keeps its place. A fixed function of the encodings."""
    if not EVENTS_FIRST:
        return encoded
    pairs = event_pairs(encoded)
    order = list(encoded)
    place = 0
    while place + 1 < len(order):
        name = _text(order[place].entry["name"])
        if name in pairs and _text(order[place + 1].entry["name"]) == pairs[name]:
            order[place], order[place + 1] = order[place + 1], order[place]
            place += 2
            continue
        place += 1
    return order


def event_times(encoded: "list[Encoded]") -> "set[str]":
    """The numbers of the zone, in the order it fits them, that are an event's time: whole units above nought, of at
    least `EVENT_VALUES` values, and shortened by the event of a two-level label next to the number on either side
    (`event_shortens`), both at the row's level. A fixed function of the encodings."""
    found: "set[str]" = set()
    for name in event_pairs(encoded):
        found = found | {name}
    return found


def event_pairs(encoded: "list[Encoded]") -> "dict[str, str]":
    """Each event's time of `event_times` with the two-level label whose event shortens it (the nearer, the earlier
    first). A fixed function of the encodings."""
    found: "dict[str, str]" = {}
    for place in range(len(encoded)):
        number = encoded[place]
        if _text(number.entry["kind"]) != NUMBER or _level_of_entry(number) != ROW:
            continue
        timed = _timed(number)
        if timed is None:
            continue
        values = [value for value in timed.values if value is not None]
        if len(set(values)) < EVENT_VALUES or any(value != float(int(value)) for value in values):
            continue
        for near in (place - 1, place + 1):
            if not 0 <= near < len(encoded):
                continue
            label = encoded[near]
            if _text(label.entry["kind"]) != LABEL or _level_of_entry(label) != ROW:
                continue
            if event_shortens(label, timed) or (EVENT_STATUSES and statuses_shorten(label, timed)):
                found[_text(number.entry["name"])] = _text(label.entry["name"])
                break
    return found


# AN EVENT'S TIME, FITTED APART FOR THE EVENT'S ROWS AND THE OTHERS' (lane STATS-E). A time beside its event holds two
# kinds of rows: the event's, whose time is when it happened, and the others', whose time is when they were last seen
# -- two distributions that the row's other columns move differently (a death comes sooner with age; the day a patient
# was last seen hardly moves with it). One fit of both, the event a term among the others and at most `EXTRA_CAP`
# interactions, gave both kinds the same effects: on the battery's cohort the twins' patients died early (the median day
# of death 513 and 516 against a real 532 without a complication, 352 and 360 against 378 with one) and the share alive
# at a year read 0.927 and 0.928 against 0.931 without a complication, 0.747 and 0.756 against 0.760 with one, on both
# twins at 100,000 and at 250,000 rows (outside the bar each time; a fresh sample inside). Where the event's label is
# fitted before its time and each kind holds `STRATUM_LEAST` fit rows, the time is fitted twice on the same scale (its
# hazard scores over all its rows): on the event's rows (`entry["value_event"]`) and on the others' (`entry["value"]`),
# every other parent offered to each; the draw reads each row's model by the event label it was drawn
# (`_value_scores`). A record without the second model is drawn as before.
EVENT_STRATA = True
STRATUM_LEAST = 200
# ...EACH KIND OF ROWS TAKING THE PARENTS A FIT OF THE TIME ON EVERY ROW CHOOSES (lane STATS-F). Each kind's own
# screen reads fewer rows, and a parent that moves the time through the event's chance as well as its timing can stay
# under the gate in both: at 20,000 rows the operations table's event rows' time took the complication and age alone,
# and the twin's frailty model read the emergency's effect 0.17 to 0.26 against a real 0.275 (its bar 0.08). The time
# is first fitted on every row (its label a candidate beside the others, `entry` holds none of it) and each kind's fit
# also takes the parents that fit chose (`fit_number`'s `forced`), the label aside: a relation the table shows on
# every row is drawn on both kinds of rows.
STRATA_POOLED_PARENTS = True
# ...and the products its label's own model holds, taken before its own extras are weighed (lane STATS-G): on the
# battery's methods table the event's rows' log days fell with the treatment by age at -0.052 a decade (error 0.013) in
# the real table, -0.014 to -0.030 in the twins, whose event times took the treatment and the age but not their product.
STRATA_LABEL_PRODUCTS = True
# ...AND AN EVENT'S LABEL WRITTEN AFTER ITS TIME FITTED BEFORE IT (lane STATS-F; `events_first`). A table that
# writes the time first (the battery's operations table: the days followed, then whether the patient was readmitted)
# fitted the label on the time instead, by a logistic model of its score and curve, and the twin's readmissions came
# at the wrong times: on four draws of the zone alone at 100,000 rows the frailty model's Weibull shape 1.021 to 1.029
# against a real 1.000 (an error of 0.005) and Cox's complication 0.59 to 0.63 against 0.57; fitted before its time,
# 1.000 to 1.003 and 0.56 to 0.58. The label is then fitted on the columns before the time, the time apart on its
# two kinds of rows; the zone's columns stand in the order they are fitted and drawn, as `exposures_first`'s do.
EVENTS_FIRST = True


# A COUNT OF FEW VALUES, DRAWN BY ITS OWN LOG-LINEAR MODEL (lane STATS-E). A count's latent fit (`_tied_refit`) reads
# it as a normal latent cut at its values: one shift a row and one spread. A count of events grows by a factor (its
# log-rate is linear in its parents) and its spread grows with its mean, which one shift and one spread do not carry:
# on the battery's cohort at 20,000 rows, the relations zone alone (four draws) read the medicines' Poisson age term
# 0.113 against a real 0.118, the hypertension's 0.235 against 0.259, the diabetes' 0.337 against 0.363. Where a number
# is a count (`_counted`: whole numbers from nought, nought among them) whose present rows are few-valued
# (`TIED_SHARE`), fitted on every row once and no event's time, the zone also fits a NEGATIVE BINOMIAL log-linear model
# of it on its latent model's terms (`_count_model`: a Poisson fit by iteratively reweighted least squares on every fit
# row holding a number, its shape by the moments of the residuals) and keeps it where the model bears out the count's
# noughts and the count spreads at least as a Poisson's does; the draw then orders the count's present rows by a count
# drawn from that model (`_count_drawn`: its distribution inverted at the row's own word, from the least value the
# present rows hold), ties parted by a second word. The draw deals the column's own cells as before, so every
# published count stands.
COUNT_DRAWS = True
_COUNT_STEPS = 25
_COUNT_SETTLED = 1e-8
_COUNT_MOST = 100_000
_COUNT_MEAN_MOST = 1e6


def _count_model(column: Encoded, model: "dict[str, object]", frames: "dict[str, Frame]", fitted: "list[int]",
                 present: "list[int]", sample: int, positions: "list[float] | None" = None) -> "dict[str, object] | None":
    """A few-valued count's negative binomial log-linear model on its latent model's terms (`COUNT_DRAWS`): its
    coefficients, its shape (nought for a Poisson's) and the least value its present rows hold; None where the column
    is no count, its present rows are not few-valued, a spike other than nought stands, the fit does not settle, or
    the model's own noughts are not the count's and no model of two parts is borne out either.

    ITS NOUGHTS BORNE OUT (`_noughts_borne_out`): fitted on every fit row holding a number, the negative binomial's
    noughts within three standard errors of the count's. A count with noughts past them -- patients who never come
    beside those who might and did not -- was drawn as one count of events once, and the visits after discharge on the
    battery's operations table read the count part's complication 0.41 to 0.57 against 0.57 to 0.69 on its twins. Such
    a count whose nought is its low spike is now drawn in TWO PARTS (`COUNT_TWO_PARTS`, lane STATS-F): its presence
    model holds whether a row is nought, and the rows above nought are ordered by a model fitted on them alone,
    truncated below their least value (`_above_model`); any other keeps its latent fit. ITS SPREAD BORNE OUT
    (`_spread_borne_out`): a score or a grade of a few steps from its mean spreads less than a count of events and
    keeps its latent fit too; so drawn, the methods table's risk score of nought to ten lost its area under the curve,
    0.631 to 0.641 against a real 0.649. `positions`, where given, are the column's places already read."""
    places = positions if positions is not None else _numbers_of(column.positions)
    counted = _counted(column, places)
    if counted is None:
        return None
    rows = [row for row in fitted if counted[row] is not None]
    if len(rows) < MIN_ROWS or len(present) < MIN_ROWS:
        return None
    for row in rows:
        state = column.states[row]
        if state == HIGH or (state == LOW and counted[row] != 0.0):
            return None
    tally: "dict[float, int]" = {}
    for row in present:
        value = places[row]
        tally[value] = (tally[value] if value in tally else 0) + 1
    commonest = 0
    least = places[present[0]]
    for value in tally:
        commonest = max(commonest, tally[value])
        least = min(least, value)
    if len(tally) < 2 or commonest < TIED_SHARE * len(present):
        return None
    terms = _list(model["terms"]) if "terms" in model else []
    if not terms:
        return None
    whole = [term_values(term, frames, sample) for term in terms]
    columns = [[values[row] for row in rows] for values in whole]
    outcome = [float(typing.cast(float, counted[row])) for row in rows]
    beta = poisson_fit(columns, outcome)
    if beta is None:
        return None
    means = [chain_walk.exponential(min(_ETA_CAP, value)) for value in _predictor(columns, beta, len(rows))]
    shape = _count_shape(means, outcome)
    # ...but never a model a fit row's chance of nought underflows in (release 38's outside review, item 6): its draw
    # would read the least value for every share (`_count_drawn_far` keeps the rare row past the fit rows right).
    if _far_count(means, shape):
        return None
    if _noughts_borne_out(means, shape, outcome):
        if not _spread_borne_out(means, outcome):
            return None
        return {"coefficients": beta, "shape": shape, "least": least}
    # ...and a count whose noughts are past its negative binomial's, drawn in two parts (`COUNT_TWO_PARTS`).
    if not COUNT_TWO_PARTS or least < 1.0 or not _noughts_in_excess(means, shape, outcome):
        return None
    if not any(column.states[row] == LOW for row in rows):
        return None
    above = [row for row in present if counted[row] is not None]
    if len(above) < MIN_ROWS:
        return None
    above_columns = [[values[row] for row in above] for values in whole]
    found = _above_model(above_columns, [float(typing.cast(float, counted[row])) for row in above], least)
    if found is not None:
        above_beta = typing.cast("list[float]", found["coefficients"])
        above_means = [chain_walk.exponential(min(_ETA_CAP, value))
                       for value in _predictor(above_columns, above_beta, len(above))]
        if _far_count(above_means, float(typing.cast(float, found["shape"]))):
            return None
    return found


def _far_count(means: "list[float]", shape: float) -> bool:
    """Whether a negative binomial of `means` and `shape` (a Poisson's where `shape` is nought) holds a row whose
    chance of nought is under `_COUNT_TINY`, as `_count_drawn` reads it: that chance falls as the mean grows, so the
    largest mean is read."""
    if not means:
        return False
    bounded = min(_COUNT_MEAN_MOST, max(1e-12, max(means)))
    start = shape * chain_walk.natural_log(shape / (shape + bounded)) if shape > 0.0 else -bounded
    return chain_walk.exponential(start) < _COUNT_TINY


def _spread_borne_out(means: "list[float]", outcome: "list[float]") -> bool:
    """Whether a count spreads about its Poisson fit's means at least as a Poisson's count does, within three standard
    errors: the squares of its residuals past the means, against a Poisson's spread of that sum (each row's mean and
    twice its square). A score of a few steps a row from its mean spreads less, and a count drawn for it would carry
    its parents' share of it short: the methods table's risk score of nought to ten (its noughts a Poisson's) read
    34.4 standard errors short at 20,000 rows; so drawn, its area under the curve read 0.639 to 0.641 against 0.649
    on the zone alone (three draws) and 0.641 and 0.636 against 0.651 on both twins at 100,000 rows."""
    over = math.fsum([(outcome[at] - means[at]) * (outcome[at] - means[at]) - means[at] for at in range(len(outcome))])
    spread = math.sqrt(max(1.0, math.fsum([mean + 2.0 * mean * mean for mean in means])))
    return over >= -3.0 * spread


def _count_shape(means: "list[float]", outcome: "list[float]") -> float:
    """A negative binomial's shape by the moments of a Poisson fit's residuals (their squares past the means, against
    the means squared); nought, a Poisson's, where they hold no excess."""
    over = math.fsum([(outcome[at] - means[at]) * (outcome[at] - means[at]) - means[at] for at in range(len(outcome))])
    return math.fsum([mean * mean for mean in means]) / over if over > 0.0 else 0.0


def _noughts_borne_out(means: "list[float]", shape: float, outcome: "list[float]") -> bool:
    """Whether a negative binomial of `means` and `shape` holds as many noughts as `outcome` does, within three
    standard errors of a count of them."""
    chances: "list[float]" = []
    for mean in means:
        bounded = min(_COUNT_MEAN_MOST, max(1e-12, mean))
        if shape > 0.0:
            chances += [chain_walk.exponential(shape * chain_walk.natural_log(shape / (shape + bounded)))]
        else:
            chances += [chain_walk.exponential(-bounded)]
    expected = math.fsum(chances)
    spread = math.sqrt(max(1.0, math.fsum([chance * (1.0 - chance) for chance in chances])))
    noughts = sum(1 for value in outcome if value == 0.0)
    return abs(noughts - expected) <= 3.0 * spread


def poisson_fit(columns: "list[list[float]]", outcome: "list[float]") -> "list[float] | None":
    """A Poisson log-linear fit by iteratively reweighted least squares (row 0 of `columns` the intercept); None where
    it does not settle in `_COUNT_STEPS` steps or a step cannot be solved. Binary64 arithmetic in the order written,
    sums by `math.fsum`, `chain_walk`'s exponential and logarithm: a fixed function of its arguments."""
    rows = len(outcome)
    mean_outcome = math.fsum(outcome) / rows if rows else 0.0
    if mean_outcome <= 0.0:
        return None
    beta = [0.0 for _column in columns]
    beta[0] = chain_walk.natural_log(mean_outcome)
    for _step in range(_COUNT_STEPS):
        eta = _predictor(columns, beta, rows)
        means = [chain_walk.exponential(min(_ETA_CAP, value)) for value in eta]
        working = [eta[at] + (outcome[at] - means[at]) / means[at] for at in range(rows)]
        lower, dropped = _cholesky(_ridged(_gram(columns, means)))
        right = [0.0 if dropped[k] else math.fsum([w * x * z for w, x, z in zip(means, columns[k], working)])
                 for k in range(len(columns))]
        moved = _solve(lower, dropped, right)
        change = 0.0
        for k in range(len(beta)):
            if not math.isfinite(moved[k]):
                return None
            change = max(change, abs(moved[k] - beta[k]))
        beta = moved
        if change < _COUNT_SETTLED:
            return beta
    return None


def _count_drawn(mean: float, shape: float, least: float, share: float) -> float:
    """The count a negative binomial of `mean` and `shape` (a Poisson's where `shape` is nought) gives at `share` of
    its distribution from `least` on (the values under it left out)."""
    mean = min(_COUNT_MEAN_MOST, max(1e-12, mean))
    if shape > 0.0:
        odds = mean / (shape + mean)
        start = shape * chain_walk.natural_log(shape / (shape + mean))
    else:
        odds = 0.0
        start = -mean
    chance = chain_walk.exponential(start)
    if chance < _COUNT_TINY:
        return _count_drawn_far(mean, shape, odds, start, least, share)
    below = 0.0
    value = 0
    while value < least and value < _COUNT_MOST:
        below += chance
        chance = chance * (value + shape) / (value + 1) * odds if shape > 0.0 else chance * mean / (value + 1)
        value += 1
    target = below + share * max(0.0, 1.0 - below)
    total = below + chance
    while total < target and value < _COUNT_MOST and chance > 0.0:
        chance = chance * (value + shape) / (value + 1) * odds if shape > 0.0 else chance * mean / (value + 1)
        value += 1
        total += chance
    return float(value)


# A COUNT WHOSE CHANCE OF NOUGHT IS PAST A DOUBLE'S REACH (release 38's outside review, item 6): `_count_drawn` walks
# the chances up from nought's, and where that chance is under `_COUNT_TINY` (a Poisson's mean past about 690) it
# underflowed to nought, the walk stayed at nought and every share drew the least value -- a group of mean 1,000 drawn
# as ones, its association with the group reversed while every published count stood. Such a count walks its chances
# on the scale of their logarithms (`_count_drawn_far`); every other count draws as before, byte for byte.
_COUNT_TINY = 1e-300


def _count_drawn_far(mean: float, shape: float, odds: float, start: float, least: float, share: float) -> float:
    """`_count_drawn` for a count whose chance of nought is under `_COUNT_TINY`: each value's chance read from its
    logarithm (`start` the logarithm of nought's), the values under `least` left out, the walk ended past the mean
    once a chance reads nought."""
    step_odds = chain_walk.natural_log(odds) if shape > 0.0 else 0.0
    step_mean = chain_walk.natural_log(mean)
    logged = start
    below = 0.0
    value = 0
    while value < least and value < _COUNT_MOST:
        below += chain_walk.exponential(logged)
        logged += (chain_walk.natural_log((value + shape) / (value + 1)) + step_odds if shape > 0.0
                   else step_mean - chain_walk.natural_log(float(value + 1)))
        value += 1
    target = below + share * max(0.0, 1.0 - below)
    chance = chain_walk.exponential(logged)
    total = below + chance
    while total < target and value < _COUNT_MOST and (chance > 0.0 or value <= mean):
        logged += (chain_walk.natural_log((value + shape) / (value + 1)) + step_odds if shape > 0.0
                   else step_mean - chain_walk.natural_log(float(value + 1)))
        value += 1
        chance = chain_walk.exponential(logged)
        total += chance
    return float(value)


# A COUNT WHOSE NOUGHTS ARE PAST ITS NEGATIVE BINOMIAL'S, DRAWN IN TWO PARTS (lane STATS-F). Patients who never come
# back beside those who might and did not: the battery's operations table's visits after discharge, about six rows in
# seven nought, three in four of them patients who never come. A negative binomial fitted on every row holds too few
# noughts for it (`_noughts_borne_out`), so it kept its latent fit (one shift a row and one spread for the rows above
# nought), and the twin read the hurdle model's count part (a zero-truncated Poisson of the patients with a visit) short:
# its complication 0.50 against a real 0.58 at 100,000 rows on both twins (an error of 0.02), the zero-inflated model's
# 0.62 against 0.68. Such a count is drawn in two parts already: its nought is its low spike, so whether a row holds it
# is the presence model's (the spike a state beside the others, fitted on the row's parents), and only the rows above
# it are ordered by the value's model. Where its noughts are past the negative binomial's and nought is its spike, the
# zone now fits that second part by a model of its own: a NEGATIVE BINOMIAL LOG-LINEAR MODEL OF THE ROWS ABOVE NOUGHT,
# TRUNCATED BELOW THEIR LEAST VALUE (`truncated_fit`: the latent model's terms, its coefficients by scoring with step
# halving, its shape by the profile of its likelihood, a Poisson's where that holds better), kept where it bears out the
# rows at that least value and the rows spread at least as a truncated Poisson's do (`_above_model`). The draw is
# `_count_drawn`'s, which reads the count from the least value the present rows hold on: the same draw as a count of
# one part, so the record's form does not change. Every published count stands: the cells are dealt as before.
COUNT_TWO_PARTS = True
# The profile's search over the shape: its logarithm between those of `_SHAPE_RANGE`, by golden sections.
_SHAPE_RANGE = (0.02, 1000.0)
_SHAPE_SECTIONS = 24
_GOLDEN = 0.6180339887498949
# A count above `_ABOVE_MOST` is not fitted so (its terms summed value by value).
_ABOVE_MOST = 10_000


def _noughts_in_excess(means: "list[float]", shape: float, outcome: "list[float]") -> bool:
    """Whether `outcome` holds more noughts than a negative binomial of `means` and `shape` does, by more than three
    standard errors of a count of them (`_noughts_borne_out`'s reading, on its upper side only)."""
    chances: "list[float]" = []
    for mean in means:
        bounded = min(_COUNT_MEAN_MOST, max(1e-12, mean))
        if shape > 0.0:
            chances += [chain_walk.exponential(shape * chain_walk.natural_log(shape / (shape + bounded)))]
        else:
            chances += [chain_walk.exponential(-bounded)]
    expected = math.fsum(chances)
    spread = math.sqrt(max(1.0, math.fsum([chance * (1.0 - chance) for chance in chances])))
    noughts = sum(1 for value in outcome if value == 0.0)
    return noughts - expected > 3.0 * spread


def _below(mean: float, shape: float, least: float) -> "tuple[float, float, float, float, float]":
    """Under a negative binomial of `mean` and `shape` (a Poisson's where `shape` is nought), with ``j`` its values
    under `least`: the chance of them, its slope in the log-mean, the sums of ``j`` and ``j * j`` times each one's
    chance, and the chance of `least` itself."""
    mean = min(_COUNT_MEAN_MOST, max(1e-12, mean))
    if shape > 0.0:
        odds = mean / (shape + mean)
        factor = shape / (shape + mean)
        chance = chain_walk.exponential(shape * chain_walk.natural_log(shape / (shape + mean)))
    else:
        odds = 0.0
        factor = 1.0
        chance = chain_walk.exponential(-mean)
    mass, slope, first, second = 0.0, 0.0, 0.0, 0.0
    value = 0
    while value < least:
        mass += chance
        slope += chance * (value - mean)
        first += chance * value
        second += chance * value * value
        chance = chance * (value + shape) / (value + 1) * odds if shape > 0.0 else chance * mean / (value + 1)
        value += 1
    return mass, slope * factor, first, second, chance


def _rising_logs(shape: float, most: int) -> "list[float]":
    """``out[y]`` the sum of log(shape + j) over j under y, for y from nought to `most` (a negative binomial's
    log Gamma(y + shape) - log Gamma(shape), summed in order)."""
    out = [0.0]
    total = 0.0
    for j in range(most):
        total += chain_walk.natural_log(shape + j)
        out += [total]
    return out


def _truncated_rows(eta: "list[float]", outcome: "list[float]", shape: float, least: float,
                    rising: "list[float]") -> "tuple[float, list[tuple[float, float, float, float]]]":
    """The log-likelihood of `outcome` under a negative binomial of log-means `eta` and `shape` (a Poisson's at
    nought) truncated below `least`, each value's own constant left out (minus infinity where a row's chance of
    `least` or more is nought), and each row's mean with, of its values under `least`, their chance and its slope
    and curvature in the log-mean (what a step of `_truncated_beta` reads)."""
    log_shape = chain_walk.natural_log(shape) if shape > 0.0 else 0.0
    terms: "list[float]" = []
    found: "list[tuple[float, float, float, float]]" = []
    for at in range(len(outcome)):
        log_mean = min(_ETA_CAP, eta[at])
        mean = chain_walk.exponential(log_mean)
        if mean > _COUNT_MEAN_MOST or mean < 1e-12:
            mean = min(_COUNT_MEAN_MOST, max(1e-12, mean))
            log_mean = chain_walk.natural_log(mean)
        if shape > 0.0:
            log_total = chain_walk.natural_log(shape + mean)
            nought = shape * (log_shape - log_total)
            factor = shape / (shape + mean)
            odds = mean / (shape + mean)
        else:
            log_total = 0.0
            nought = -mean
            factor = 1.0
            odds = 0.0
        chance = chain_walk.exponential(nought)
        mass, slope, curve = 0.0, 0.0, 0.0
        value = 0
        while value < least:
            gap = value - mean
            mass += chance
            slope += chance * gap * factor
            curve += chance * (gap * gap * factor * factor - mean * factor - gap * factor * (1.0 - factor))
            chance = chance * (value + shape) / (value + 1) * odds if shape > 0.0 else chance * mean / (value + 1)
            value += 1
        if not mass < 1.0:
            return -_INFINITY, []
        y = outcome[at]
        terms += [(rising[int(y)] if shape > 0.0 else 0.0) + nought + y * (log_mean - log_total)
                  - chain_walk.natural_log(1.0 - mass)]
        found += [(mean, mass, slope, curve)]
    return math.fsum(terms), found


def _truncated_beta(columns: "list[list[float]]", outcome: "list[float]", shape: float, least: float,
                    start: "list[float]") -> "tuple[list[float], float] | None":
    """The coefficients of a truncated negative binomial (or Poisson) log-linear model at a fixed `shape`, and its
    log-likelihood: Newton's steps from `start` (each the weighted least squares of a working response, a row's
    weight the truncated likelihood's curvature in its log-mean where that is above nought and the negative
    binomial's own weight where it is not), a step that lowers the likelihood halved (`_HALVINGS`); None where it
    does not settle in `_COUNT_STEPS` steps."""
    rows = len(outcome)
    rising = _rising_logs(shape, int(max(outcome)) + 1) if shape > 0.0 else []
    beta = list(start)
    likelihood, held = _truncated_rows(_predictor(columns, beta, rows), outcome, shape, least, rising)
    if not math.isfinite(likelihood):
        return None
    eta = _predictor(columns, beta, rows)
    for _step in range(_COUNT_STEPS):
        weights: "list[float]" = []
        working: "list[float]" = []
        for at in range(rows):
            mean, mass, slope, curve = held[at]
            factor = shape / (shape + mean) if shape > 0.0 else 1.0
            survive = 1.0 - mass
            gap = outcome[at] - mean
            score = factor * gap + slope / survive
            bend = factor * (1.0 - factor) * gap + factor * mean - curve / survive - (slope / survive) * (slope / survive)
            weight = bend if bend > 1e-12 else max(1e-12, mean * factor)
            weights += [weight]
            working += [eta[at] + score / weight]
        lower, dropped = _cholesky(_ridged(_gram(columns, weights)))
        right = [0.0 if dropped[k] else math.fsum([w * x * z for w, x, z in zip(weights, columns[k], working)])
                 for k in range(len(columns))]
        moved = _solve(lower, dropped, right)
        if not all(math.isfinite(value) for value in moved):
            return None
        trial = moved
        found, rows_found = _truncated_rows(_predictor(columns, trial, rows), outcome, shape, least, rising)
        halvings = 0
        while not found >= likelihood and halvings < _HALVINGS:
            trial = [0.5 * (old + new) for old, new in zip(beta, trial)]
            found, rows_found = _truncated_rows(_predictor(columns, trial, rows), outcome, shape, least, rising)
            halvings += 1
        if not found >= likelihood:
            return beta, likelihood
        change = max([abs(new - old) for old, new in zip(beta, trial)])
        beta, likelihood, held = trial, found, rows_found
        if change < _COUNT_SETTLED:
            return beta, likelihood
        eta = _predictor(columns, beta, rows)
    return None


def truncated_fit(columns: "list[list[float]]", outcome: "list[float]",
                  least: float) -> "tuple[list[float], float, list[float]] | None":
    """A count's log-linear model truncated below `least` (row 0 of `columns` the intercept; every value at least
    `least`): its coefficients, its shape (nought for a Poisson's) and the coefficients of the Poisson's own fit; None
    where a fit does not settle or a value passes `_ABOVE_MOST`.

    THE SHAPE BY ITS PROFILE: the coefficients fitted at each shape tried (`_truncated_beta`, each from the last
    one's), the shape's logarithm searched between those of `_SHAPE_RANGE` by `_SHAPE_SECTIONS` golden sections of
    its profile likelihood, and a Poisson's (shape nought) kept where its likelihood is the higher. Binary64
    arithmetic in the order written, sums by `math.fsum`, `chain_walk`'s exponential and logarithm: a fixed function
    of its arguments."""
    rows = len(outcome)
    if rows == 0 or max(outcome) > _ABOVE_MOST or min(outcome) < least:
        return None
    start = [0.0 for _column in columns]
    start[0] = chain_walk.natural_log(max(1e-6, math.fsum(outcome) / rows))
    poisson = _truncated_beta(columns, outcome, 0.0, least, start)
    if poisson is None:
        return None
    low = chain_walk.natural_log(_SHAPE_RANGE[0])
    high = chain_walk.natural_log(_SHAPE_RANGE[1])
    found: "dict[float, tuple[list[float], float]]" = {}
    last = [poisson[0]]

    def profile(place: float) -> float:
        if place not in found:
            fitted = _truncated_beta(columns, outcome, chain_walk.exponential(place), least, last[0])
            found[place] = fitted if fitted is not None else (last[0], -_INFINITY)
            if fitted is not None:
                last[0] = fitted[0]
        return found[place][1]

    left = high - _GOLDEN * (high - low)
    right = low + _GOLDEN * (high - low)
    for _section in range(_SHAPE_SECTIONS):
        if profile(left) >= profile(right):
            high, right = right, left
            left = high - _GOLDEN * (high - low)
        else:
            low, left = left, right
            right = low + _GOLDEN * (high - low)
    best = left if profile(left) >= profile(right) else right
    if not math.isfinite(found[best][1]) or poisson[1] >= found[best][1]:
        return poisson[0], 0.0, poisson[0]
    return found[best][0], chain_walk.exponential(best), poisson[0]


def _above_model(columns: "list[list[float]]", outcome: "list[float]",
                 least: float) -> "dict[str, object] | None":
    """The second part of a count drawn in two parts (`COUNT_TWO_PARTS`): `truncated_fit` of its rows above nought, in
    the form `_count_model` keeps; None where the fit is not made, where its rows at `least` are not borne out
    (the model's expected count of them within three standard errors), or where they spread less about the
    truncated Poisson's means than its own count does (a score or a grade, within three standard errors)."""
    fitted = truncated_fit(columns, outcome, least)
    if fitted is None:
        return None
    beta, shape, plain = fitted
    rows = len(outcome)
    if not _least_borne_out(_predictor(columns, beta, rows), shape, outcome, least):
        return None
    if not _above_spread_borne_out(_predictor(columns, plain, rows), outcome, least):
        return None
    return {"coefficients": beta, "shape": shape, "least": least}


def _least_borne_out(eta: "list[float]", shape: float, outcome: "list[float]", least: float) -> bool:
    """Whether a truncated negative binomial of log-means `eta` and `shape` holds as many rows at `least` as
    `outcome` does, within three standard errors of a count of them."""
    chances: "list[float]" = []
    for value in eta:
        mass, _slope, _first, _second, at_least = _below(chain_walk.exponential(min(_ETA_CAP, value)), shape, least)
        chances += [at_least / (1.0 - mass)]
    expected = math.fsum(chances)
    spread = math.sqrt(max(1.0, math.fsum([chance * (1.0 - chance) for chance in chances])))
    return abs(sum(1 for value in outcome if value == least) - expected) <= 3.0 * spread


def _above_spread_borne_out(eta: "list[float]", outcome: "list[float]", least: float) -> bool:
    """Whether `outcome` spreads about a truncated Poisson's means (log-means `eta`, truncated below `least`) at least
    as its count does, within three standard errors (`_spread_borne_out`'s reading, each row's mean and variance the
    truncated distribution's)."""
    over: "list[float]" = []
    noise: "list[float]" = []
    for at in range(len(outcome)):
        mean = min(_COUNT_MEAN_MOST, chain_walk.exponential(min(_ETA_CAP, eta[at])))
        mass, _slope, first, second, _at_least = _below(mean, 0.0, least)
        held = (mean - first) / (1.0 - mass)
        variance = max(0.0, (mean + mean * mean - second) / (1.0 - mass) - held * held)
        over += [(outcome[at] - held) * (outcome[at] - held) - variance]
        noise += [variance + 2.0 * variance * variance]
    return math.fsum(over) >= -3.0 * math.sqrt(max(1.0, math.fsum(noise)))


def hazard_scores(states: "bytes | list[int]", positions: "list[float] | HeldNumbers") -> "list[float]":
    """Each present row's score on its column's cumulative hazard scale, log(-log(1 - share)) at its mid-rank share
    among the present rows (ties one score); 0.0 on every other row. (Places held compactly are read back first.)"""
    positions = _numbers_of(positions)
    present = sorted((positions[row], row) for row in range(len(states)) if states[row] == PRESENT)
    out = [0.0 for _row in range(len(states))]
    count = len(present)
    start = 0
    while start < count:
        end = start
        while end + 1 < count and present[end + 1][0] == present[start][0]:
            end += 1
        share = (start + end + 1) / (2 * count)
        score = chain_walk.natural_log(-chain_walk.natural_log(1.0 - share))
        for at in range(start, end + 1):
            out[present[at][1]] = score
        start = end + 1
    return out


# -- normal scores and terms -------------------------------------------------------------------------


def normal_scores(states: "bytes | list[int]", positions: "list[float] | HeldNumbers",
                  counted: "tuple[int, ...]" = NUMBER_STATES) -> "list[float]":
    """Each row's normal score among the rows whose state is `counted` (mid-ranks for ties); 0.0 on every other row.
    (Places held compactly, lane WIDE-3, are read back first: the same values.)"""
    positions = _numbers_of(positions)
    present = sorted((positions[row], row) for row in range(len(states)) if states[row] in counted)
    out = [0.0 for _row in range(len(states))]
    count = len(present)
    start = 0
    while start < count:
        end = start
        while end + 1 < count and present[end + 1][0] == present[start][0]:
            end += 1
        score = chain_walk.normal_score((start + end + 1) / (2 * count))
        for at in range(start, end + 1):
            out[present[at][1]] = score
        start = end + 1
    return out


def _cube(value: float) -> float:
    return value * value * value if value > 0.0 else 0.0


def spline(score: float, which: int) -> float:
    """Restricted cubic spline term `which` (0 or 1) of a normal score, knots `KNOTS`, scaled by the outer knots' span squared."""
    knot = KNOTS[which]
    inner, outer = KNOTS[2], KNOTS[3]
    value = (_cube(score - knot) - _cube(score - inner) * (outer - knot) / (outer - inner)
             + _cube(score - outer) * (inner - knot) / (outer - inner))
    span = KNOTS[3] - KNOTS[0]
    return value / (span * span)


@dataclasses.dataclass(frozen=True)
class HeldFrame:
    """A drawn column's frame held compactly while later columns read it (lane IN-8, plan P4-D502).

    A number's scores as each row's place in `table`, its different scores
    in the order first met (`places`, the fewest bytes a row that hold the
    count), and its states a byte a row; a label's codes the fewest bytes a
    row. `frame_rows` gives a block of rows back as the lists a term reads,
    each value the one held: a score of -0.0 is held apart from 0.0.
    """

    rows: int
    table: "list[float]"
    places: chain_walk.Packed
    states: bytes
    codes: chain_walk.Packed


@dataclasses.dataclass
class Frame:
    """The values a term reads: for a number its scores and states, for a label its codes.

    A frame of the draw that a later column reads is held compactly
    (`held_frame`): its lists are then empty and `held` holds them. A
    frame of the fit is held compactly too (lane WIDE-3): its scores as
    `HeldNumbers` (read through `_numbers_of`), its states and codes a
    byte a row, and `distinct` its count of different scores as
    `len(set(scores))` counts them (-1 where it was not counted).
    """

    kind: str
    scores: "list[float] | HeldNumbers"
    states: "bytes | list[int]"
    codes: "bytes | list[int]"
    held: "HeldFrame | None" = None
    # The frame's rows grouped by value for the screen (lane WIDE, `_grouped_values`), made the first time a
    # response screens it and read by every later one; None until then.
    grouped: "Grouped | None" = None
    distinct: int = -1


def fit_frame(kind: str, scores: "list[float]", states: "bytes | list[int]", codes: "bytes | list[int]") -> Frame:
    """A frame of the fit, held compactly (lane WIDE-3): its scores as `HeldNumbers`, their count of different values
    counted once (`Frame.distinct`), its states and codes a byte a row; every value the one handed in."""
    return Frame(kind, held_numbers(scores) if scores else scores, _codes_held(states), _codes_held(codes),
                 distinct=len(set(scores)))


def _codes_held(codes: "bytes | list[int]") -> "bytes | list[int]":
    """Codes a byte a row (`_small_codes`), kept as they are where they are bytes already."""
    return codes if isinstance(codes, bytes) else _small_codes(codes)


def _distinct_scores(frame: Frame) -> int:
    """A frame's count of different scores, `len(set(scores))`: counted once where the fit held it (`fit_frame`)."""
    if frame.distinct >= 0:
        return frame.distinct
    return len(set(_numbers_of(frame.scores)))


def held_frame(frame: Frame, rows: int) -> Frame:
    """The frame of `rows` rows held compactly (`HeldFrame`), its values unchanged."""
    if frame.held is not None:
        return frame
    table: "list[float]" = []
    index: "dict[object, int]" = {}
    places: "list[int]" = []
    for score in _numbers_of(frame.scores):
        # A zero is keyed by its spelling, so -0.0 is held apart from 0.0 (equal as numbers, not as signs).
        key: object = score if score != 0.0 else f"{score}"
        if key not in index:
            index[key] = len(table)
            table += [score]
        places += [index[key]]
    packed_places = chain_walk.packed(len(places), chain_walk.width_for(max(0, len(table) - 1)))
    for row in range(len(places)):
        chain_walk.put(packed_places, row, places[row])
    del places
    states = bytes([state for state in frame.states])
    top = 0
    for code in frame.codes:
        if code > top:
            top = code
    codes = chain_walk.packed(len(frame.codes), chain_walk.width_for(top))
    for row in range(len(frame.codes)):
        chain_walk.put(codes, row, frame.codes[row])
    return Frame(frame.kind, [], [], [], HeldFrame(rows, table, packed_places, states, codes))


def frame_rows(frame: Frame, start: int, stop: int) -> Frame:
    """Rows `start` to `stop` of a frame, as the lists a term reads (a held frame's values given back)."""
    held = frame.held
    if held is None:
        return Frame(frame.kind, _numbers_of(frame.scores)[start:stop], frame.states[start:stop], frame.codes[start:stop])
    scores: "list[float]" = []
    states: "list[int]" = []
    codes: "list[int]" = []
    if held.table:
        table = held.table
        data, width = held.places.data, held.places.width
        scores = [table[chain_walk.read_code(data, width, row)] for row in range(start, min(stop, held.rows))]
    if held.states:
        states = [state for state in held.states[start:stop]]
    if chain_walk.size_of(held.codes):
        data, width = held.codes.data, held.codes.width
        codes = [chain_walk.read_code(data, width, row) for row in range(start, min(stop, held.rows))]
    return Frame(frame.kind, scores, states, codes)


def term_values(term: object, frames: "dict[str, Frame]", rows: int) -> "list[float]":
    """One term's value on every row of `frames` (the fit's rows or the twin's)."""
    parts = _list(term)
    head = _text(parts[0])
    if head == "one":
        return [1.0 for _row in range(rows)]
    if head == "prod":
        first = term_values(parts[1], frames, rows)
        second = term_values(parts[2], frames, rows)
        return [a * b for a, b in zip(first, second)]
    name = _text(parts[1])
    if name not in frames:
        raise RelationsError("The inside record's relations zone names a parent it does not model.")
    frame = frames[name]
    if head == "z":
        scores = frame.scores
        return [each for each in scores] if isinstance(scores, list) else _numbers_of(scores)
    if head == "s":
        which = _int(parts[2])
        return [spline(score, which) if state in NUMBER_STATES else 0.0
                for score, state in zip(_numbers_of(frame.scores), frame.states)]
    if head == "band":
        cut = _band_cut(_int(parts[2]))
        return [1.0 if state in NUMBER_STATES and score >= cut else 0.0
                for score, state in zip(_numbers_of(frame.scores), frame.states)]
    if head == "state":
        wanted = _int(parts[2])
        return [1.0 if state == wanted else 0.0 for state in frame.states]
    if head == "level":
        wanted = _int(parts[2])
        return [1.0 if code == wanted else 0.0 for code in frame.codes]
    raise RelationsError("The inside record's relations zone names a term of a kind it does not draw.")


# -- linear algebra in the order written ------------------------------------------------------------


def _dot(first: "list[float]", second: "list[float]") -> float:
    return math.fsum([a * b for a, b in zip(first, second)])


_NOUGHT_AND_ONE = frozenset([0.0, 1.0])


def _finite(values: "list[float]") -> bool:
    """Whether every value is finite: their exact sum is (an infinity or a value that is not a number carries through)."""
    try:
        return math.isfinite(math.fsum(values))
    except (OverflowError, ValueError):
        return False


@dataclasses.dataclass(frozen=True)
class DesignFacts:
    """What a Gram matrix's sums may skip (lane SPEED-2M): each column's rows holding a one where it holds noughts and
    ones alone (None for any other), and whether each column is finite; and (lane WIDE) each finite column's rows
    holding anything but a nought where at most `_SPARSE_SHARE` of its rows do (None for any other column)."""

    ones: "tuple[list[int] | None, ...]"
    finite: "tuple[bool, ...]"
    nonzero: "tuple[list[int] | None, ...]" = ()


def _nonzero_of(column: "list[float]") -> "list[int] | None":
    """A finite column's rows holding anything but a nought (a minus nought is a nought), rising; None where more
    than `_SPARSE_SHARE` of its rows do, where it is not finite, or where it holds no row (lane WIDE)."""
    if not column or not _finite(column):
        return None
    nonzero = [row for row, value in enumerate(column) if value != 0.0]
    return nonzero if len(nonzero) <= _SPARSE_SHARE * len(column) else None


def design_facts(columns: "list[list[float]]") -> DesignFacts:
    """The facts `_gram` reads of a design's columns, read once for the fits that share the columns."""
    ones: "list[list[int] | None]" = []
    finite: "list[bool]" = []
    nonzero: "list[list[int] | None]" = []
    for column in columns:
        if set(column) <= _NOUGHT_AND_ONE:
            ones += [[row for row, value in enumerate(column) if value == 1.0]]
            finite += [True]
        else:
            ones += [None]
            finite += [_finite(column)]
        nonzero += [_nonzero_of(column) if finite[len(finite) - 1] else None]
    return DesignFacts(tuple(ones), tuple(finite), tuple(nonzero))


# THE SUMS OVER THE ROWS THAT ADD, EVERY COLUMN (lane WIDE). A wide table's
# label targets fit designs of many parents' levels, their interactions and
# their states, each a column that is a nought on most rows, and every sum
# of a fit, a score or an information read all its rows. `math.fsum`
# returns the exact sum of what it is handed, rounded once, so a product
# that is a nought (a finite value times a nought, of either sign) changes
# nothing a sum returns: a sum over the rows where both sides hold anything
# but a nought is the same bits as the sum over every row. Where the exact
# sum is itself a nought, `math.fsum` returns +0.0 whatever noughts it is
# handed and in whatever number (it keeps no nought among its partial sums
# and starts from +0.0; measured on CPython 3.10, 3.11, 3.12, 3.13 and 3.14
# for no value, one or two minus noughts, a plus and a minus nought, and an
# exact cancellation), so the two agree there too. Each product is the same
# expression, `first[row] * second[row]`, so each is the same rounding of
# the same values.


def _sparse_dot(first: "list[float]", first_rows: "list[int] | None", second: "list[float]",
                second_rows: "list[int] | None", second_ones: "list[int] | None" = None) -> "float | None":
    """`_dot(first, second)`, the same bits, summed over the shortest list of rows given; None where none is given.

    ``first_rows`` (``second_rows``), where given, are the rows off which
    ``first`` (``second``) holds noughts alone; ``second_ones``, where
    given, the rows on which ``second`` holds a one and off which a
    nought, so each product there is ``first``'s value (a value times one
    is that value). Both sides must be finite wherever a list is given
    (a nought times an infinity is not a nought): the caller reads it. A
    fixed function of its arguments; raises nothing.
    """
    shortest: "list[int] | None" = None
    by_ones = False
    for rows, ones in ((second_ones, True), (first_rows, False), (second_rows, False)):
        if rows is not None and (shortest is None or len(rows) < len(shortest)):
            shortest, by_ones = rows, ones
    if shortest is None:
        return None
    if by_ones:
        return math.fsum([first[row] for row in shortest])
    return math.fsum([first[row] * second[row] for row in shortest])


def _gram(columns: "list[list[float]]", weights: "list[float] | None",
          facts: "DesignFacts | None" = None) -> "list[list[float]]":
    """The (weighted) Gram matrix: each entry `math.fsum` of a weighted column's products with a column, in row order.

    THE SAME SUMS, OVER THE ROWS THAT ADD (lane SPEED-2M). Where the
    column ``b`` holds noughts and ones alone, its product with a finite
    value is that value on a one and a nought on a nought, and
    `math.fsum` gives the same correctly rounded sum without the noughts
    (and +0.0 for a sum of noughts alone): the sum over the rows holding
    a one. Where the weighted column ``a`` comes of such a column with
    finite weights of at most one in size, it is a nought off its ones
    and its products are summed over them. Only finite values are so
    read (`DesignFacts.finite`, and the weights read here); any other
    entry is summed over every row as written.
    """
    size = len(columns)
    weighted = columns if weights is None else [[x * w for x, w in zip(column, weights)] for column in columns]
    known = facts if facts is not None else design_facts(columns)
    bounded = weights is None or (_finite(weights) and (not weights or (max(weights) <= 1.0 and min(weights) >= -1.0)))
    # ...each column's rows holding anything but a nought (lane WIDE), where the facts read them.
    nonzero = known.nonzero if len(known.nonzero) == size else tuple([None for _a in range(size)])
    out = [[0.0 for _b in range(size)] for _a in range(size)]
    for a in range(size):
        # ...a weighted column is finite where its column is and the weights are finite and bounded by one.
        finite_a = bounded and known.finite[a]
        for b in range(a + 1):
            # ...over the rows where both hold anything but a nought (`_sparse_dot`), where both sides are finite;
            # a pair with no list to sum over is summed as written.
            found = (_sparse_dot(weighted[a], nonzero[a], columns[b], nonzero[b], known.ones[b])
                     if finite_a and known.finite[b] else None)
            value = found if found is not None else _summed(
                weighted[a], columns[b], known.ones[a] if bounded else None, known.ones[b], finite_a, known.finite[b])
            out[a][b] = value
            out[b][a] = value
    return out


def _summed(first: "list[float]", second: "list[float]", first_ones: "list[int] | None",
            second_ones: "list[int] | None", first_finite: bool, second_finite: bool) -> float:
    """`_dot(first, second)`, the same bits, summed over the rows that add where one side is noughts off a list of rows.

    ``second_ones``, where given, are the rows on which ``second`` is one,
    and it is nought on every other: with ``first`` finite, each product is
    ``first``'s value on those rows and a nought elsewhere. ``first_ones``,
    where given, are rows off which ``first`` is nought: with ``second``
    finite, every product off them is a nought. `math.fsum` passes over a
    nought (+0.0 for a sum of noughts alone), so the sum over those rows is
    the sum over all. Anything else is `_dot` as written.
    """
    if second_ones is not None and first_finite:
        return math.fsum([first[row] for row in second_ones])
    if first_ones is not None and second_finite:
        return math.fsum([first[row] * second[row] for row in first_ones])
    return _dot(first, second)


def _cholesky(matrix: "list[list[float]]") -> "tuple[list[list[float]], list[bool]]":
    """The lower factor; a term whose pivot falls under `_PIVOT` of its diagonal is dropped (a unit row)."""
    size = len(matrix)
    lower = [[0.0 for _b in range(size)] for _a in range(size)]
    dropped = [False for _a in range(size)]
    for j in range(size):
        diagonal = matrix[j][j]
        total = diagonal - math.fsum([lower[j][k] * lower[j][k] for k in range(j)])
        if not diagonal > 0.0 or total <= _PIVOT * diagonal:
            dropped[j] = True
            lower[j][j] = 1.0
            continue
        root = math.sqrt(total)
        lower[j][j] = root
        for i in range(j + 1, size):
            lower[i][j] = (matrix[i][j] - math.fsum([lower[i][k] * lower[j][k] for k in range(j)])) / root
    return lower, dropped


def _solve(lower: "list[list[float]]", dropped: "list[bool]", rhs: "list[float]") -> "list[float]":
    size = len(rhs)
    middle = [0.0 for _a in range(size)]
    for j in range(size):
        if dropped[j]:
            continue
        middle[j] = (rhs[j] - math.fsum([lower[j][k] * middle[k] for k in range(j)])) / lower[j][j]
    out = [0.0 for _a in range(size)]
    for j in range(size - 1, -1, -1):
        if dropped[j]:
            continue
        out[j] = (middle[j] - math.fsum([lower[i][j] * out[i] for i in range(j + 1, size)])) / lower[j][j]
    return out


def _ridged(matrix: "list[list[float]]") -> "list[list[float]]":
    for j in range(len(matrix)):
        matrix[j][j] = matrix[j][j] * (1.0 + _RIDGE)
    return matrix


# A column is added to the predictor over its rows holding anything but a nought where at most this share of its
# rows do (lane WIDE): past it the pass over every row is quicker.
_PREDICTOR_SHARE = 0.3


def _predictor(columns: "list[list[float]]", beta: "list[float]", rows: int,
               facts: "DesignFacts | None" = None) -> "list[float]":
    """The linear predictor, the terms added in their order.

    THE SAME VALUES OVER THE ROWS THAT ADD (lane WIDE). With ``facts``, a
    finite column a nought on all but `_PREDICTOR_SHARE` of its rows, times
    a finite coefficient, is added on the rows where it is not a nought
    alone: on every other row the as-built sum adds a nought (of either
    sign) to the row's predictor, which leaves it as it is, for the
    predictor starts at +0.0 and a sum of binary64 values is -0.0 only where
    both are -0.0, so no row's predictor is ever -0.0 (the one value a
    nought would change). Each row's sum is the as-built expression,
    `e + weight * x`, in the terms' order.
    """
    eta = [0.0 for _row in range(rows)]
    for place in range(len(columns)):
        weight = beta[place]
        if weight == 0.0:
            continue
        nonzero = (facts.nonzero[place] if facts is not None and place < len(facts.nonzero) and facts.finite[place]
                   and math.isfinite(weight) else None)
        if nonzero is not None and len(nonzero) <= _PREDICTOR_SHARE * rows:
            column = columns[place]
            for row in nonzero:
                eta[row] = eta[row] + weight * column[row]
            continue
        eta = [e + weight * x for e, x in zip(eta, columns[place])]
    return eta


def expit(eta: float) -> float:
    """The logistic function, written out (`chain_walk.exponential`), its argument capped at `_ETA_CAP`."""
    capped = min(_ETA_CAP, max(-_ETA_CAP, eta))
    if capped >= 0.0:
        return 1.0 / (1.0 + chain_walk.exponential(-capped))
    lifted = chain_walk.exponential(capped)
    return lifted / (1.0 + lifted)


def _log_odds(share: float) -> float:
    bounded = min(1.0 - 1e-9, max(1e-9, share))
    return chain_walk.natural_log(bounded / (1.0 - bounded))


@dataclasses.dataclass
class Fit:
    """A fitted response: coefficients, the working weights and residuals, and the information's factor."""

    beta: "list[float]"
    weights: "list[float]"
    residuals: "list[float]"
    lower: "list[list[float]]"
    dropped: "list[bool]"
    scale: float
    # The facts of the design the fit was made on (lane WIDE), where the fit read them: `score_statistic` sums over
    # the rows where a design column and a block's term both hold anything but a nought.
    facts: "DesignFacts | None" = None


def least_squares(columns: "list[list[float]]", response: "list[float]") -> Fit:
    """Ordinary least squares in the order written; `scale` is the residual variance."""
    rows = len(response)
    facts = design_facts(columns)
    lower, dropped = _cholesky(_ridged(_gram(columns, None, facts)))
    response_finite = _finite(response)
    beta = _solve(lower, dropped, [0.0 if dropped[a] else _column_dot(columns[a], facts, a, response, response_finite)
                                   for a in range(len(columns))])
    eta = _predictor(columns, beta, rows, facts)
    residuals = [y - e for y, e in zip(response, eta)]
    kept = len([flag for flag in dropped if not flag])
    scale = math.fsum([r * r for r in residuals]) / max(1, rows - kept)
    return Fit(beta, [1.0 for _row in range(rows)], residuals, lower, dropped, max(scale, 1e-12), facts)


def _column_dot(column: "list[float]", facts: DesignFacts, place: int, other: "list[float]", other_finite: bool) -> float:
    """`_dot(column, other)`, the same bits (lane WIDE): over the design column's rows holding anything but a nought
    (`_sparse_dot`) where it and ``other`` are finite and it is a nought on most rows, else as written."""
    rows = facts.nonzero[place] if place < len(facts.nonzero) and facts.finite[place] and other_finite else None
    found = _sparse_dot(column, rows, other, None) if rows is not None else None
    return found if found is not None else _dot(column, other)


def _deviance(response: "list[float]", eta: "list[float]") -> float:
    """A logistic fit's deviance at a linear predictor (its probabilities kept off nought and one)."""
    return _scored(response, eta)[0]


# A predictor holding at most this share of different values a row has its logistic function and logarithms read
# once a value (lane SPEED-2M): a fit on labels alone holds one a combination of their levels.
_FEW_VALUES_SHARE = 0.25


def _expits(eta: "list[float]") -> "list[float]":
    """`expit` of each row's predictor, each different value worked out once where few are (the same values).

    `expit` is a fixed function of its argument's value, and of nought
    and minus nought alike (both give one half), so a table of the
    different values gives every row the value its own call gives.
    """
    different = set(eta)
    if len(different) > _FEW_VALUES_SHARE * len(eta):
        return [expit(e) for e in eta]
    table = {e: expit(e) for e in different}
    return [table[e] for e in eta]


def _scored(response: "list[float]", eta: "list[float]") -> "tuple[float, list[float]]":
    """The deviance at a predictor and each row's `expit` of it (lane SPEED-2M: the next step reads them, made once).

    THE SAME DEVIANCE, ONE LOGARITHM A ROW. A row's term is
    `y ln(m) + (1 - y) ln(1 - m)`, its mean `m` kept within 1e-15 of
    nought and one, so both logarithms are negative: where `y` is one
    the term is `ln(m) + 0 ln(1 - m)`, `ln(m)` plus a minus nought, which
    is `ln(m)` exactly; where `y` is nought it is `ln(1 - m)` exactly. So
    such a row's term is its one logarithm, the value written out gives;
    any other `y` is worked out as written. Each different predictor's
    terms are worked out once where few are (`_FEW_VALUES_SHARE`). The
    terms are summed by `math.fsum` in row order as before.
    """
    means = _expits(eta)
    high = 1.0 - 1e-15
    if len(set(eta)) <= _FEW_VALUES_SHARE * len(eta):
        hits: "dict[float, float]" = {}
        misses: "dict[float, float]" = {}
        terms: "list[float]" = []
        for y, e, m in zip(response, eta, means):
            if y == 1.0:
                if e not in hits:
                    hits[e] = chain_walk.natural_log(min(high, max(1e-15, m)))
                terms += [hits[e]]
            elif y == 0.0:
                if e not in misses:
                    misses[e] = chain_walk.natural_log(1.0 - min(high, max(1e-15, m)))
                terms += [misses[e]]
            else:
                mean = min(high, max(1e-15, m))
                terms += [y * chain_walk.natural_log(mean) + (1.0 - y) * chain_walk.natural_log(1.0 - mean)]
        return -2.0 * math.fsum(terms), means
    clamped = [min(high, max(1e-15, m)) for m in means]
    return -2.0 * math.fsum([chain_walk.natural_log(mean) if y == 1.0 else (
        chain_walk.natural_log(1.0 - mean) if y == 0.0 else
        y * chain_walk.natural_log(mean) + (1.0 - y) * chain_walk.natural_log(1.0 - mean))
        for y, mean in zip(response, clamped)]), means


# A Newton step that raises a logistic fit's deviance is halved up to this many times (lane IN-7: a fit near
# separation, a label level no row of some parent's level holds, took a step to coefficients of 1e9 and drew its
# label at a share far from the table's; a step that lowers the deviance is taken whole, so a fit that settles
# as before keeps every byte).
_HALVINGS = 60


def logistic(columns: "list[list[float]]", response: "list[float]") -> Fit:
    """A logistic fit by iteratively reweighted least squares (the first term the intercept), ridged; its predictor capped at the draw.

    A step that raises the deviance is halved until it does not (at most
    `_HALVINGS` times), so a fit near separation walks its coefficients
    out slowly instead of jumping to a meaningless point.
    """
    rows = len(response)
    size = len(columns)
    share = math.fsum(response) / max(1, rows)
    beta = [0.0 for _a in range(size)]
    beta[0] = _log_odds(share)
    lower: "list[list[float]]" = []
    dropped: "list[bool]" = []
    weights: "list[float]" = []
    means: "list[float]" = []
    # THE PREDICTOR AND ITS MEANS MADE ONCE A STEP (lane SPEED-2M): the deviance of the coefficients taken reads the
    # predictor and each row's mean the next step reads, so the step takes them (the same lists) instead of making
    # them again.
    facts = design_facts(columns)
    eta_now = _predictor(columns, beta, rows, facts)
    deviance, means_now = _scored(response, eta_now)
    for _step in range(_ITERATIONS):
        eta = eta_now
        means = means_now
        weights = [max(m * (1.0 - m), 1e-10) for m in means]
        working = [e + (y - m) / w for e, y, m, w in zip(eta, response, means, weights)]
        lower, dropped = _cholesky(_ridged(_gram(columns, weights, facts)))
        weighted = [w * z for w, z in zip(weights, working)]
        finite_weighted = _finite(weighted)
        moved = _solve(lower, dropped, [0.0 if dropped[a] else _rhs(columns[a], weighted, facts, a, finite_weighted)
                                        for a in range(size)])
        if not all([math.isfinite(value) for value in moved]):
            beta = moved
            break
        eta_moved = _predictor(columns, moved, rows, facts)
        reached, means_moved = _scored(response, eta_moved)
        halved = 0
        while not reached <= deviance + 1e-9 * (1.0 + abs(deviance)) and halved < _HALVINGS:
            moved = [(a + b) / 2.0 for a, b in zip(moved, beta)]
            eta_moved = _predictor(columns, moved, rows, facts)
            reached, means_moved = _scored(response, eta_moved)
            halved += 1
        change = max([abs(a - b) for a, b in zip(moved, beta)]) if size else 0.0
        beta = moved
        deviance = reached
        eta_now = eta_moved
        means_now = means_moved
        if change < _CHANGE:
            break
    if not all([math.isfinite(value) for value in beta]):
        # A fit that leaves the numbers binary64 holds draws the level at its share alone.
        beta = [0.0 for _a in range(size)]
        beta[0] = _log_odds(share)
        eta_now = _predictor(columns, beta, rows, facts)
        means_now = _expits(eta_now)
    means = means_now
    weights = [max(m * (1.0 - m), 1e-10) for m in means]
    lower, dropped = _cholesky(_ridged(_gram(columns, weights, facts)))
    return Fit(beta, weights, [y - m for y, m in zip(response, means)], lower, dropped, 1.0, facts)


def _rhs(column: "list[float]", weighted: "list[float]", facts: DesignFacts, place: int, finite_weighted: bool) -> float:
    """A logistic step's right-hand side for one design column: `_summed` as it stood, the same bits, summed over the
    column's rows holding anything but a nought where it is a nought on most rows (lane WIDE, `_sparse_dot`)."""
    rows = facts.nonzero[place] if place < len(facts.nonzero) and facts.finite[place] and finite_weighted else None
    found = _sparse_dot(column, rows, weighted, None) if rows is not None else None
    if found is not None:
        return found
    return _summed(column, weighted, facts.ones[place], None, facts.finite[place], finite_weighted)


def _term_dot(first: "list[float]", first_rows: "list[int] | None", second: "list[float]",
              second_rows: "list[int] | None", second_ones: "list[int] | None", finite: bool) -> float:
    """`_dot(first, second)`, the same bits (lane WIDE): over the shortest list of rows `_sparse_dot` is given where
    ``finite`` says both sides are finite, else as written. ``first_rows`` are the rows off which ``first`` holds
    noughts alone (a weighted term's: its term's, the weights finite), ``second_rows`` and ``second_ones``
    ``second``'s, as `_sparse_dot` reads them."""
    if finite:
        found = _sparse_dot(first, first_rows, second, second_rows, second_ones)
        if found is not None:
            return found
    return _dot(first, second)


def critical(freedom: int) -> float:
    """The chi-square quantile at 1 - `GATE_LEVEL`: written to 40 degrees of freedom, Wilson-Hilferty past them."""
    if freedom <= 0:
        return _INFINITY
    if freedom <= len(_CHI_SQUARE_999):
        return _CHI_SQUARE_999[freedom - 1]
    ninth = 2.0 / (9.0 * freedom)
    root = 1.0 - ninth + _Z_999 * math.sqrt(ninth)
    return freedom * root * root * root


def score_statistic(fit: Fit, columns: "list[list[float]]", block: "list[list[float]]") -> float:
    """The score statistic for adding `block` to `fit` (the variance of a least-squares fit read from `scale`)."""
    size = len(columns)
    width = len(block)
    if width == 0:
        return 0.0
    weighted_block = [[b * w for b, w in zip(term, fit.weights)] for term in block]
    # THE SAME SUMS OVER THE ROWS THAT ADD (lane WIDE, `_sparse_dot`): each term's and design column's rows holding
    # anything but a nought, where it is a nought on most rows and every side is finite (the weights bounded by one,
    # so a weighted term is a nought wherever its term is and finite wherever it is); each sum that gives a nought,
    # and every other, made as written.
    design = fit.facts if fit.facts is not None and len(fit.facts.nonzero) == size else design_facts(columns)
    bounded = _finite(fit.weights) and (not fit.weights or (max(fit.weights) <= 1.0 and min(fit.weights) >= -1.0))
    terms = [_facts_of(term) for term in block]
    residuals_finite = _finite(fit.residuals)
    score = [_term_dot(block[k], terms[k][0], fit.residuals, None, None, terms[k][1] and residuals_finite)
             for k in range(width)]
    cross = [[0.0 if fit.dropped[a] else _term_dot(weighted_block[k], terms[k][0], columns[a], design.nonzero[a],
                                                    design.ones[a], bounded and terms[k][1] and design.finite[a])
              for a in range(size)] for k in range(width)]
    solved = [_solve(fit.lower, fit.dropped, cross[k]) for k in range(width)]
    variance = [[0.0 for _b in range(width)] for _a in range(width)]
    for k in range(width):
        for m in range(k + 1):
            value = (_term_dot(weighted_block[k], terms[k][0], block[m], terms[m][0], terms[m][2],
                               bounded and terms[k][1] and terms[m][1])
                     - _dot(cross[k], solved[m]))
            variance[k][m] = value
            variance[m][k] = value
    lower, dropped = _cholesky(variance)
    if all(dropped):
        return 0.0
    solved_score = _solve(lower, dropped, [0.0 if dropped[k] else score[k] for k in range(width)])
    statistic = _dot(score, solved_score) / fit.scale
    return statistic if statistic > 0.0 else 0.0


# -- one response: blocks, selection and the final fit ----------------------------------------------


@dataclasses.dataclass(frozen=True)
class Block:
    """A named group of terms that enters a fit together."""

    terms: "tuple[object, ...]"
    parent: str
    kind: str


def _main_block(name: str, frame: Frame) -> "Block | None":
    terms: "list[object]" = []
    if frame.kind == NUMBER:
        terms += [["z", name]]
        for state in (EMPTY, WORD, LOW, HIGH):
            if len([s for s in frame.states if s == state]) >= MIN_ROWS:
                terms += [["state", name, state]]
    else:
        tallies: "dict[int, int]" = {}
        for code in frame.codes:
            tallies[code] = (tallies[code] if code in tallies else 0) + 1
        ranked = sorted((-tallies[code], code) for code in tallies)
        for negative, code in ranked[1: 1 + INDICATOR_CAP]:
            if -negative >= MIN_ROWS:
                terms += [["level", name, code]]
    return Block(tuple(terms), name, "main") if terms else None


def main_block(name: str, frame: Frame) -> "Block | None":
    """A parent's main block: a number's score and its states held by `MIN_ROWS` rows, a label's levels but the commonest (lane IN-7 reads it too)."""
    return _main_block(name, frame)


def _curve_block(name: str, frame: Frame) -> "Block | None":
    if frame.kind != NUMBER or _distinct_scores(frame) < 10:
        return None
    return Block((["s", name, 0], ["s", name, 1]), name, "curve")


# THE STEPS OF A NUMBER (lane STATS-C). A label that changes at a threshold of a number -- more patients dying past
# 65, a complication above a creatinine of 1.3 -- was offered only the number's straight score and its smooth
# curve, whose knots stand at fixed shares: the twin of K-S6-01's table drew the old-young difference in dying
# 0.37 to 0.38 against the real 0.49 on the shipped route. A label's fit is offered, beside each number parent's
# curve, its STEPS: whether the number stands at or above each of its tenths (`BANDS` - 1 indicators of its normal
# score at the cut of each tenth), a curve that may break anywhere a tenth begins. It enters as any extra does, by its
# score statistic at the gate.
BANDS = 10


def _band_cut(which: int) -> float:
    """The normal score at which the `which`-th tenth of a number begins (1 to `BANDS` - 1)."""
    return chain_walk.normal_score(which / BANDS)


def _band_block(name: str, frame: Frame) -> "Block | None":
    if frame.kind != NUMBER or _distinct_scores(frame) < 2 * BANDS:
        return None
    return Block(tuple(["band", name, which] for which in range(1, BANDS)), name, "steps")


def _interactions(first: Block, second: Block, frames: "dict[str, Frame]") -> "Block | None":
    """The interaction of two main blocks: label indicators times a number's score or another label's indicators."""
    left = [term for term in first.terms if _text(_list(term)[0]) in ("z", "level")]
    right = [term for term in second.terms if _text(_list(term)[0]) in ("z", "level")]
    if not left or not right or len(left) * len(right) > INTERACTION_DF_CAP:
        return None
    terms: "list[object]" = []
    for a in left:
        for b in right:
            terms += [["prod", a, b]]
    return Block(tuple(terms), first.parent + "\x00" + second.parent, "interaction")


# THE OTHER PARENTS' SLOPES WHERE A NUMBER IS EMPTY (lane STATS-F; lane STATS-D's finding 1k). A number missing on some
# rows enters a later column's fit by its score and its empty state: one shift where it is empty. But the later
# column still depends on the number's unseen value there, and the parents correlated with it stand in for it on those
# rows alone: on the battery's operations table albumin is missing more after a complication, its markers share two
# factors, and one slope a marker over every row read the complication's C-reactive protein and lactate high where
# albumin was written (the twins' complete-case terms at 100,000 rows: 0.90 and 0.91 against a real 0.77 for the
# protein, the lasso's 0.455 and 0.466 against 0.380, albumin's -0.98 against -1.06). Each chosen number parent
# with an empty state now offers, beside the curves and the interactions, the block of that state times every other
# chosen number parent's score (at most `INTERACTION_DF_CAP` of them, in the order chosen): their slopes where it is
# empty, apart from where it is written. It enters as any extra does, by its score statistic at the gate.
ABSENT_SLOPES = True


def _absent_blocks(chosen: "list[Block]", frames: "dict[str, Frame]") -> "list[Block]":
    """The empty-state slopes' blocks of `ABSENT_SLOPES` among the chosen blocks, in their order."""
    if not ABSENT_SLOPES:
        return []
    out: "list[Block]" = []
    for block in chosen:
        if frames[block.parent].kind != NUMBER:
            continue
        empty = [term for term in block.terms if _text(_list(term)[0]) == "state" and _int(_list(term)[2]) == EMPTY]
        if not empty:
            continue
        scores: "list[object]" = []
        for other in chosen:
            if other.parent == block.parent or frames[other.parent].kind != NUMBER:
                continue
            if ["z", other.parent] in [_list(term) for term in other.terms]:
                scores += [["z", other.parent]]
        terms: "list[object]" = [["prod", empty[0], score] for score in scores[:INTERACTION_DF_CAP]]
        if terms:
            out += [Block(tuple(terms), block.parent + "\x00empty", "empty slopes")]
    return out


def _evaluated(block: Block, frames: "dict[str, Frame]", rows: int, keep: "list[int] | None") -> "list[list[float]]":
    out: "list[list[float]]" = []
    for term in block.terms:
        values = term_values(term, frames, rows)
        out += [values if keep is None else [values[row] for row in keep]]
    return out


@dataclasses.dataclass
class Target:
    """A response as the fits read it: a number's score on its present rows, or a label's codes."""

    kind: str
    response: "list[float]"
    rows: "list[int]"
    codes: "bytes | list[int]"
    levels: int
    # Each level's fit rows, made once (lane WIDE, `_label_rows`).
    levels_rows: "dict[int, list[int]]" = dataclasses.field(default_factory=dict)
    # Its codes and rows a byte a row for the screen's counts (lane WIDE, `_packed_target`), made once; and a number
    # response's screen fit with its residuals as binary64 bytes (`arrays.gathered_sums`), made once a fit.
    packed: "tuple[bytes | None, bytes | None] | None" = None
    residual_table: "tuple[Fit, bytearray | None] | None" = None
    # A number response whose present values are whole and none negative (a count, a score, a scale's grade): the
    # latent refit's own class where a person column repeats (lane STATREV-1, `TIED_WITH_PERSONS`).
    ordinal: bool = True


def _fits(target: Target, columns_of: "LevelDesigns") -> "list[Fit | None]":
    """The fits of a target: one least-squares fit, or one logistic fit a non-reference level (None where too few rows)."""
    if target.kind == NUMBER:
        return [least_squares(_level_design(columns_of, 0), target.response)]
    out: "list[Fit | None]" = []
    for level in range(1, target.levels):
        columns = _level_design(columns_of, level)
        if not columns or len(columns[0]) == 0:
            out += [None]
            continue
        response = [1.0 if target.codes[row] == level else 0.0 for row in _label_rows(target, level)]
        if len([y for y in response if y > 0.5]) < MIN_ROWS or len([y for y in response if y < 0.5]) < MIN_ROWS:
            out += [None]
            continue
        out += [logistic(columns, response)]
    return out


def _label_rows(target: Target, level: int) -> "list[int]":
    """The rows of a baseline-category fit of `level`: those holding it or the reference level (code 0).

    Made once a target and level (lane WIDE: the screen, the conditional
    pass and each refit read them again): the list is the target's, and
    no caller changes it.
    """
    if level not in target.levels_rows:
        target.levels_rows[level] = [row for row in target.rows if target.codes[row] == level or target.codes[row] == 0]
    return target.levels_rows[level]


@dataclasses.dataclass
class LevelDesigns:
    """The design of each fit of a target, a label target's levels each made from the whole design when read (lane FIXB1).

    THE WIDE TABLE'S MEMORY (round 2 of the public-data trials): a label
    target's baseline-category fits each read the rows of their level and
    of the reference level, and every level's design was made at once, the
    reference level's rows copied into each: a discharge table of 282,569
    rows and 33 columns, its careful answers modelling 31, grew to 7,984 MB
    at the private model's 16th column and was stopped. Here a label
    target's whole design (``whole``, a list a term over the fit's rows) is
    held once, and a level's design -- the same lists of the same values --
    is made from it when it is read (`_level_design`) and let go when
    another level is read: one level's design stands at a time (``held``,
    of level ``held_at``). ``keeps`` are each level's rows (`_label_rows`),
    the reference level (place 0) none. A number target's one design is
    made at once and held (``number``; ``whole`` and ``keeps`` empty), as
    before. A label target of at most `EXTRA_LEVELS_CAP` levels has every
    level's design made at once (``every``, its reference level's empty;
    ``whole`` empty), as before: its extras read every level for each block
    they try, and a few copies of the reference rows are what it held.
    Every value read is the one `_design` made before, so every fit and
    every statistic is the same bits.
    """

    whole: "list[list[float]]"
    keeps: "list[list[int]]"
    held_at: int = -1
    held: "list[list[float]]" = dataclasses.field(default_factory=list)
    number: bool = False
    every: "list[list[list[float]]]" = dataclasses.field(default_factory=list)


def _level_design(design: LevelDesigns, level: int) -> "list[list[float]]":
    """One fit's design (`LevelDesigns`): a label target's level, made now and held until another is read (or each made at once for a target of few levels); a number's own."""
    if design.number or level == design.held_at:
        return design.held
    if design.every:
        return design.every[level]
    if level == 0:
        return []
    design.held = []
    keep = design.keeps[level]
    design.held = [[column[row] for row in keep] for column in design.whole]
    design.held_at = level
    return design.held


def _design_width(design: LevelDesigns, level: int) -> int:
    """The columns of one fit's design, read without making it: none for a label's reference level."""
    if design.number:
        return len(design.held)
    if design.every:
        return len(design.every[level])
    return 0 if level == 0 else len(design.whole)


def _design(target: Target, blocks: "list[Block]", frames: "dict[str, Frame]", rows: int) -> LevelDesigns:
    """The design of each fit of a target: the intercept and every block's terms, on that fit's rows.

    A label target's designs are made a level at a time from the whole
    design (`LevelDesigns`, lane FIXB1): the same values, one level's held
    at once.
    """
    whole: "list[list[float]]" = [[1.0 for _row in range(rows)]]
    for block in blocks:
        whole += _evaluated(block, frames, rows, None)
    if target.kind == NUMBER:
        return LevelDesigns([], [], 0, [[column[row] for row in target.rows] for column in whole], True)
    keeps: "list[list[int]]" = [[]]
    for level in range(1, target.levels):
        keeps += [_label_rows(target, level)]
    if target.levels <= EXTRA_LEVELS_CAP:
        # ...a target of few levels: every level's design made now, and the whole design let go (`LevelDesigns`).
        every: "list[list[list[float]]]" = [[]]
        for level in range(1, target.levels):
            every += [[[column[row] for row in keeps[level]] for column in whole]]
        return LevelDesigns([], keeps, -1, [], False, every)
    return LevelDesigns(whole, keeps)


def _indicators_of(block: Block, frames: "dict[str, Frame]", rows: int) -> "tuple[bytes | list[int], list[int]] | None":
    """Where every term of `block` is a level of one label parent, each level once: the parent's codes and each term's level."""
    parent = ""
    wanted: "list[int]" = []
    for term in block.terms:
        parts = _list(term)
        if _text(parts[0]) != "level":
            return None
        name = _text(parts[1])
        if parent and name != parent:
            return None
        parent = name
        wanted += [_int(parts[2])]
    if not parent or parent not in frames or len(set(wanted)) != len(wanted):
        return None
    codes = frames[parent].codes
    if frames[parent].kind != LABEL or len(codes) != rows:
        return None
    return codes, wanted


def indicator_statistic(fit: Fit, codes: "bytes | list[int]", wanted: "list[int]", used: "list[int]") -> float:
    """`score_statistic` of the fit of the intercept alone and a block of level indicators, read from sums a level.

    THE SAME NUMBER, MADE IN ONE PASS (lane W5-302). The block's terms
    are a label parent's levels `wanted` (each once) on the fit's rows
    `used` (row `used[i]` holds `codes[used[i]]`), and the fit's design
    is its intercept alone, as every screen of `select` reads a parent.
    Each product `score_statistic` sums is then a weight or a residual
    of a row at one level, or a zero, and `math.fsum` gives the same
    correctly rounded sum without the zeros (it returns +0.0 for any sum
    of zeros): the score of a level is the sum of its rows' residuals,
    the cross product with the intercept and the diagonal of the block's
    information the sum of its rows' weights, two levels' product
    nought. So the statistic is the one `score_statistic` returns, bit
    for bit, in one pass over the rows in place of one a pair of levels
    (24 levels: 348 sums over every row, now 48 over a row each). A
    fixed function of its arguments; raises nothing.
    """
    width = len(wanted)
    place: "dict[int, int]" = {}
    for k in range(width):
        place[wanted[k]] = k
    weights_at: "list[list[float]]" = [[] for _k in range(width)]
    residuals_at: "list[list[float]]" = [[] for _k in range(width)]
    for i in range(len(used)):
        code = codes[used[i]]
        if code in place:
            k = place[code]
            weights_at[k] += [fit.weights[i]]
            residuals_at[k] += [fit.residuals[i]]
    score = [math.fsum(residuals_at[k]) for k in range(width)]
    weight_sums = [math.fsum(weights_at[k]) for k in range(width)]
    cross = [[0.0 if fit.dropped[0] else weight_sums[k]] for k in range(width)]
    solved = [_solve(fit.lower, fit.dropped, cross[k]) for k in range(width)]
    variance = [[0.0 for _b in range(width)] for _a in range(width)]
    for k in range(width):
        for m in range(k + 1):
            value = (weight_sums[k] if k == m else 0.0) - _dot(cross[k], solved[m])
            variance[k][m] = value
            variance[m][k] = value
    lower, dropped = _cholesky(variance)
    if all(dropped):
        return 0.0
    solved_score = _solve(lower, dropped, [0.0 if dropped[k] else score[k] for k in range(width)])
    statistic = _dot(score, solved_score) / fit.scale
    return statistic if statistic > 0.0 else 0.0


def _block_statistic(target: Target, fits: "list[Fit | None]", design: "LevelDesigns",
                     block: Block, frames: "dict[str, Frame]", rows: int) -> "tuple[float, int]":
    """The summed score statistic of a block over a target's fits, and its degrees of freedom.

    A label parent's levels screened against a fit of the intercept alone
    are read from sums a level (`indicator_statistic`, lane W5-302): the
    same statistic, in one pass over the rows.
    """
    indicators = _indicators_of(block, frames, rows)
    if indicators is not None:
        codes, wanted = indicators
        if target.kind == NUMBER:
            fit = fits[0]
            if fit is None:
                return 0.0, 0
            if _design_width(design, 0) == 1:
                return indicator_statistic(fit, codes, wanted, target.rows), len(wanted)
        elif all(_design_width(design, level) == 1 for level in range(1, target.levels) if fits[level - 1] is not None):
            total = 0.0
            freedom = 0
            for level in range(1, target.levels):
                fit = fits[level - 1]
                if fit is None:
                    continue
                total += indicator_statistic(fit, codes, wanted, _label_rows(target, level))
                freedom += len(wanted)
            return total, freedom
    values = _evaluated(block, frames, rows, None)
    total = 0.0
    freedom = 0
    if target.kind == NUMBER:
        fit = fits[0]
        if fit is None:
            return 0.0, 0
        return score_statistic(fit, _level_design(design, 0), [[column[row] for row in target.rows] for column in values]), len(values)
    for level in range(1, target.levels):
        fit = fits[level - 1]
        if fit is None:
            continue
        keep = _label_rows(target, level)
        total += score_statistic(fit, _level_design(design, level), [[column[row] for row in keep] for column in values])
        freedom += len(values)
    return total, freedom


# THE SCREEN FROM COUNTS (lane WIDE). The screen reads every parent before
# a response against the response's fits on the intercept alone, so a
# table's screen grows as the square of its columns, and each read made
# every term of the parent again on every row and summed its products a
# level at a time: on a table of 150 columns most of a round. Every term a
# screen reads is a function of ONE parent's value on the row (a number's
# score and state, a label's level), and an intercept's fit gives every
# row of a level one weight and one residual (the level's) and every row
# of the reference another: so each row's product is a function of the
# parent's value and the row's level alone, and each sum is the multiset
# of those products, each taken as many times as the rows holding that
# value and level. `arrays.counted_sums` sums such a multiset exactly,
# rounded once -- the value `math.fsum` returns over the rows -- so the
# statistic is the as-built one bit for bit, from one count of the rows a
# pair instead of a pass a sum, and each parent's terms made once a value
# for every response (`Grouped`, held on its frame). A number response's
# fit gives each row its own residual, so its score is still summed a row
# at a time; its other sums are counted. A fit this does not hold to (a
# weight or a residual that is not its level's) is read as built.


# A number parent is grouped by value only where it holds at most this many different values and at most this share
# of its rows (past them a row's own pass is as quick), its value codes held in one byte a row, two where needed.
GROUPED_MOST = 65_536
GROUPED_SHARE = 0.5


@dataclasses.dataclass(frozen=True)
class Grouped:
    """A frame's rows grouped by value for the screen (lane WIDE): each sample row's value code, its low byte in
    `packed` (a label's own code) and, past 256 values, its high byte in `high`, as `arrays.value_counts` reads them;
    each code's term values as binary64 bytes (`tables`, one a term named by `terms`); `distinct` -1 where the frame
    is not grouped (too many different values)."""

    terms: str
    packed: bytes
    high: bytes
    distinct: int
    tables: "list[bytes | bytearray]"


def _grouped_values(block: Block, frame: Frame) -> "Grouped | None":
    """The screen block's terms of one parent a value at a time, made once a frame; None where a term reads another
    frame, the frame is held compactly or it holds too many different values (`GROUPED_MOST`, `GROUPED_SHARE`)."""
    terms = repr([term for term in block.terms])
    if frame.grouped is not None and frame.grouped.terms == terms:
        return frame.grouped if frame.grouped.distinct >= 0 else None
    if frame.held is not None:
        return None
    for term in block.terms:
        parts = _list(term)
        if len(parts) < 2 or _text(parts[0]) not in ("z", "s", "state", "level") or _text(parts[1]) != block.parent:
            return None
    high = b""
    if frame.kind == NUMBER:
        code_of: "dict[object, int]" = {}
        listed: "list[int]" = []
        scores: "list[float]" = []
        states: "list[int]" = []
        frame_scores = _numbers_of(frame.scores)
        most = min(GROUPED_MOST, int(GROUPED_SHARE * len(frame_scores)))
        for score, state in zip(frame_scores, frame.states):
            # ...a nought keyed by its spelling, so a minus nought is a value of its own (as `held_frame` keys it).
            key: object = (score if score != 0.0 else f"{score}", state)
            if key not in code_of:
                if len(scores) >= most:
                    frame.grouped = Grouped(terms, b"", b"", -1, [])
                    return None
                code_of[key] = len(scores)
                scores += [score]
                states += [state]
            listed += [code_of[key]]
        each = Frame(NUMBER, scores, states, [])
        distinct = len(scores)
        packed = bytes([code & 255 for code in listed])
        if distinct > 256:
            high = bytes([code >> 8 for code in listed])
        del listed
    else:
        top = -1
        for code in frame.codes:
            if code > top:
                top = code
        distinct = top + 1
        # ...a label's codes a byte a row (a label holds at most `LEVEL_CAP` levels and its rest).
        if distinct > 256:
            return None
        packed = bytes(frame.codes)
        each = Frame(LABEL, [], [], [code for code in range(distinct)])
    tables: "list[bytes | bytearray]" = [arrays.value_table(term_values(term, {block.parent: each}, distinct))
                                         for term in block.terms]
    found = Grouped(terms, packed, high, distinct, tables)
    frame.grouped = found
    return found


def _level_fits(target: Target, fits: "list[Fit | None]") -> "list[tuple[int, float, float, float]] | None":
    """Each level fit of a label response on the intercept alone as (level, weight, its level's residual, the
    reference's), or None where a fit gives two rows of one kind another weight or residual (lane WIDE)."""
    out: "list[tuple[int, float, float, float]]" = []
    for level in range(1, target.levels):
        fit = fits[level - 1]
        if fit is None:
            continue
        used = _label_rows(target, level)
        if len(used) != len(fit.residuals) or not used or len(set(fit.weights)) != 1:
            return None
        own: "set[float]" = set()
        other: "set[float]" = set()
        for i in range(len(used)):
            if target.codes[used[i]] == level:
                own = own | {fit.residuals[i]}
            else:
                other = other | {fit.residuals[i]}
        if len(own) > 1 or len(other) > 1:
            return None
        # ...a level with no row of one kind has no residual of that kind to read; any value serves, for it is
        # taken no time.
        out += [(level, fit.weights[0], min(own) if own else 0.0, min(other) if other else 0.0)]
    return out


def _counted_statistic(fit: Fit, score: "list[float]", sums: "list[float]", width: int) -> float:
    """`score_statistic` of a fit on the intercept alone, from its block's score and the counted sums of the cross
    products (`arrays.counted_sums`' order: each term's with the weights, then each pair's), the same steps."""
    cross = [[0.0 if fit.dropped[0] else sums[k]] for k in range(width)]
    solved = [_solve(fit.lower, fit.dropped, cross[k]) for k in range(width)]
    variance = [[0.0 for _b in range(width)] for _a in range(width)]
    at = width
    for k in range(width):
        for m in range(k + 1):
            value = sums[at] - _dot(cross[k], solved[m])
            variance[k][m] = value
            variance[m][k] = value
            at += 1
    lower, dropped = _cholesky(variance)
    if all(dropped):
        return 0.0
    solved_score = _solve(lower, dropped, [0.0 if dropped[k] else score[k] for k in range(width)])
    statistic = _dot(score, solved_score) / fit.scale
    return statistic if statistic > 0.0 else 0.0


def _packed_target(target: Target, rows: int) -> "tuple[bytes | None, bytes | None]":
    """A target's codes a byte a row (a label's; None for a number) and which of the fit's ``rows`` rows it reads, a
    byte a row (None where it reads every one), as `arrays.value_counts` reads them."""
    held: "bytes | None" = None
    if len(target.rows) != rows:
        marks = bytearray(rows)
        for row in target.rows:
            marks[row] = 1
        held = bytes(marks)
    return (bytes(target.codes) if target.kind == LABEL else None), held


def _counted_block(target: Target, fits: "list[Fit | None]", block: Block, frame: Frame,
                   levels: "list[tuple[int, float, float, float]] | None") -> "tuple[float, int] | None":
    """`_block_statistic` of a screen (every fit on the intercept alone) from counts by the parent's value, the
    same bits; None where it does not apply (the caller reads it as built)."""
    width = len(block.terms)
    grouped = _grouped_values(block, frame) if width else None
    if grouped is None:
        return None
    if target.kind == LABEL:
        if levels is None:
            return None
        kinds = target.levels
        # ...the rows counted by value and level in one pass (`arrays.value_counts`), the target's codes and rows
        # held a byte a row once a target.
        if target.packed is None:
            target.packed = _packed_target(target, len(grouped.packed))
        counts = arrays.value_counts(grouped.packed, grouped.high, target.packed[0], target.packed[1],
                                     grouped.distinct, kinds)
        total = 0.0
        freedom = 0
        indicators = _indicators_of(block, {block.parent: frame}, len(frame.codes)) if frame.kind == LABEL else None
        if indicators is not None:
            # ...a label parent's levels as `indicator_statistic` reads them: each level's score the residuals of its
            # rows, its information their weights, two levels' product a nought; here from the counts.
            wanted = indicators[1]
            for level, weight, own, other in levels:
                fit = fits[level - 1]
                if fit is None:
                    continue
                firsts = [counts[code * kinds + level] for code in wanted]
                seconds = [counts[code * kinds] for code in wanted]
                score = [arrays.exact_sum([firsts[k], seconds[k]], [own, other]) for k in range(width)]
                weight_sums = [arrays.exact_sum([firsts[k] + seconds[k]], [weight]) for k in range(width)]
                sums = weight_sums + [weight_sums[k] if k == m else 0.0 for k in range(width) for m in range(k + 1)]
                total += _counted_statistic(fit, score, sums, width)
                freedom += width
            return total, freedom
        made = arrays.counted_sums(grouped.tables, counts, kinds,
                                   [(level, 0, weight, (own, other)) for level, weight, own, other in levels])
        for place in range(len(levels)):
            fit = fits[levels[place][0] - 1]
            if fit is None:
                continue
            sums = made[place]
            total += _counted_statistic(fit, sums[:width], sums[width:], width)
            freedom += width
        return total, freedom
    fit = fits[0]
    if fit is None:
        return None
    # ...the fit read once a fit: least squares (every weight one) with a finite residual a row, its residuals held as
    # binary64 bytes for the score (None where it is not such a fit: read as built).
    if target.residual_table is None or target.residual_table[0] is not fit:
        held = (arrays.value_table(fit.residuals) if len(fit.residuals) == len(target.rows)
                and set(fit.weights) == {1.0} and _finite(fit.residuals) else None)
        target.residual_table = (fit, held)
    residuals = target.residual_table[1]
    if residuals is None:
        return None
    if target.packed is None:
        target.packed = _packed_target(target, len(grouped.packed))
    counts = arrays.value_counts(grouped.packed, grouped.high, None, target.packed[1], grouped.distinct, 1)
    sums = arrays.counted_sums(grouped.tables, counts, 1, [(0, -1, 1.0, None)])[0]
    # ...the score a row at a time, each row's residual its own: a table value times the row's residual, summed by
    # `math.fsum` in one array pass a term (`arrays.gathered_sums`).
    score = arrays.gathered_sums(grouped.tables, grouped.packed, grouped.high, target.packed[1], residuals)
    return _counted_statistic(fit, score, sums, width), width


def _residual_score(target: Target, fits: "list[Fit | None]", block: Block, frames: "dict[str, Frame]",
                    rows: int) -> float:
    """A block's plain score against a target's fits: for each of its terms and each fit, the squared sum of the
    term times the fit's residuals over the sum of the term squared times the fit's weights, summed (lane STATS-B).

    The exact statistic (`_block_statistic`) projects the block on the fit's
    own design first, which only lowers the information it divides by, so
    this never reads more than the exact one does for a single term; it
    orders the candidates of `select`'s conditional pass. A fixed function
    of its arguments; raises nothing. A block of one label parent's levels
    is read in one pass a fit (lane WIDE, `_indicator_residual_score`).
    """
    indicators = _indicators_of(block, frames, rows)
    if indicators is not None:
        return _indicator_residual_score(target, fits, indicators[0], indicators[1])
    values = _evaluated(block, frames, rows, None)
    total = 0.0
    for level in range(len(fits)):
        fit = fits[level]
        if fit is None or fit.scale <= 0.0:
            continue
        keep = target.rows if target.kind == NUMBER else _label_rows(target, level + 1)
        # ...each sum over the term's rows holding anything but a nought where both sides are finite (lane WIDE: the
        # same bits, as `_sparse_dot` sums), else as written.
        sides_finite = _finite(fit.weights) and _finite(fit.residuals)
        for column in values:
            term = [column[row] for row in keep]
            if len(term) != len(fit.residuals):
                continue
            rows_of, term_finite, _ones = _facts_of(term)
            sparse = rows_of if term_finite and sides_finite else None
            information = (math.fsum([term[row] * term[row] * fit.weights[row] for row in sparse])
                           if sparse is not None else math.fsum([x * x * w for x, w in zip(term, fit.weights)]))
            if information <= 0.0:
                continue
            score = (math.fsum([term[row] * fit.residuals[row] for row in sparse]) if sparse is not None
                     else math.fsum([x * r for x, r in zip(term, fit.residuals)]))
            total += score * score / (information * fit.scale)
    return total


def _indicator_residual_score(target: Target, fits: "list[Fit | None]", codes: "bytes | list[int]",
                              wanted: "list[int]") -> float:
    """`_residual_score` of a block of one label parent's levels `wanted` (its codes `codes`), the same bits, in one
    pass over a fit's rows for all its levels (lane WIDE).

    A level's term is one on the rows of that level and a nought on every
    other, so its products are the row's weight (one times one times the
    weight) and residual on its rows and noughts elsewhere: each sum is
    `math.fsum` of the weights or residuals of its level's rows, the same
    multiset with the noughts left out (an exact sum, rounded once; a sum
    of noughts alone is a nought on every Python measured, 3.10 to 3.14,
    as is `math.fsum` of no value). Weights or residuals not finite are
    read as built (a nought times an infinity is not a nought). The terms
    are added up in the same order.
    """
    place: "dict[int, int]" = {}
    for k in range(len(wanted)):
        place[wanted[k]] = k
    total = 0.0
    for level in range(len(fits)):
        fit = fits[level]
        if fit is None or fit.scale <= 0.0:
            continue
        keep = target.rows if target.kind == NUMBER else _label_rows(target, level + 1)
        if len(keep) != len(fit.residuals):
            continue
        if not (_finite(fit.weights) and _finite(fit.residuals)):
            for k in range(len(wanted)):
                term = [1.0 if codes[row] == wanted[k] else 0.0 for row in keep]
                information = math.fsum([x * x * w for x, w in zip(term, fit.weights)])
                if information <= 0.0:
                    continue
                score = math.fsum([x * r for x, r in zip(term, fit.residuals)])
                total += score * score / (information * fit.scale)
            continue
        weights_at: "list[list[float]]" = [[] for _k in range(len(wanted))]
        residuals_at: "list[list[float]]" = [[] for _k in range(len(wanted))]
        for i in range(len(keep)):
            code = codes[keep[i]]
            if code in place:
                k = place[code]
                weights_at[k] += [fit.weights[i]]
                residuals_at[k] += [fit.residuals[i]]
        for k in range(len(wanted)):
            information = math.fsum(weights_at[k])
            if information <= 0.0:
                continue
            score = math.fsum(residuals_at[k])
            total += score * score / (information * fit.scale)
    return total


def _standardised(statistic: float, freedom: int) -> float:
    """How far a statistic stands past its gate, comparable across degrees of freedom."""
    if freedom <= 0:
        return -_INFINITY
    return (statistic - critical(freedom)) / math.sqrt(2.0 * freedom)


def select(target: Target, candidates: "list[Block]", frames: "dict[str, Frame]",
           rows: int) -> "tuple[list[Block], list[Fit | None]]":
    """Parents by their score statistics against the intercept alone, then those the chosen ones mask, then curves and
    interactions given them.

    A number parent is screened on its main block and its curve block
    together, so a relation with no straight part (a U shape) still
    brings its parent in; the curve then enters as an extra by its own
    statistic given the main blocks. Each parent the screen leaves out is
    read again given the chosen ones (lane STATS-B), so a relation that
    confounding hides from the screen enters too. The three steps are
    `_screen`, `_conditional` and `_refine` (lane SPEED-2M: the fits kept
    between rounds read each apart); this is the three in their order.
    """
    chosen, design, fits = _screen(target, candidates, frames, rows, None, "", {})
    chosen, design, fits = _conditional(target, candidates, chosen, frames, rows, design, fits, None, "", {})
    if target.kind == NUMBER:
        # ...a number's refinement makes its own sums (`_refine_number`), so the pass's design is let go before it
        # (lane STATS-H): the same model, one design held at a time.
        design, fits = None, None
    return _refine(target, chosen, frames, rows, design, fits)


def _conditional(target: Target, candidates: "list[Block]", chosen: "list[Block]", frames: "dict[str, Frame]",
                 rows: int, design: "LevelDesigns | None", fits: "list[Fit | None] | None",
                 kept: "KeptFits | None", target_key: str,
                 keys: "dict[str, str]") -> "tuple[list[Block], LevelDesigns | None, list[Fit | None] | None]":
    """`select`'s second step: the parents ``chosen`` by the screen, and after them those the chosen ones mask.

    THE CONDITIONAL PASS (lane STATS-B): a parent whose relation the chosen
    ones mask -- a treatment given to the older and sicker, which lowers
    the outcome's odds while its own patients' odds stand near the
    others' -- reads as nothing against the intercept alone, so the screen
    leaves it out and the twin lost the treatment's effect (the battery's
    methods table: -0.56 real, -0.06 twin, and with it the effect's change
    with age, the matched difference and the Cox model's). Each candidate
    the screen left out is read again given the chosen parents, by the
    same gate, and the strongest enter up to `PARENT_CAP` in all, or
    `PARENT_LATE` past it (lane STATS-H): a full screen is read again too,
    so a direct effect its twelve mask enters beside them.

    ``design`` and ``fits`` are the intercept alone's (None where the
    screen made none); the design and fits returned are those of the
    parents returned where this step made them, the intercept alone's
    where no parent was chosen, and None otherwise (`_refine` then makes
    them). With ``kept`` (lane SPEED-2M), the parents this step adds are
    held under a digest of ``target_key`` and every candidate's key in
    ``keys`` in their order -- everything the step reads, since the
    screen's choice is itself a fixed function of them -- and taken where
    held; they are not counted among the statistics and models taken or
    made. A fixed function of its arguments; raises what `_fits` raises.
    """
    chosen = [block for block in chosen]
    if not chosen:
        return chosen, design, fits
    room = _room(len(chosen))
    if room <= 0:
        return chosen, None, None
    taken = [any(candidates[place] is block for block in chosen) for place in range(len(candidates))]
    key = _key_of(["conditional", target_key] + [keys[block.parent] for block in candidates]) if kept is not None else ""
    if kept is not None:
        held = _kept_added(kept, key, taken, room)
        if held is not None:
            return chosen + [candidates[place] for place in held], None, None
    design = _design(target, chosen, frames, rows)
    fits = _fits(target, design)
    every: "list[int]" = []
    while True:
        again: "list[tuple[float, int]]" = []
        # ...each read first by its residuals' plain score (one pass over the rows, no projection on the chosen
        # parents, so it never reads more than the exact statistic does), and the exact statistic made only for the
        # strongest `CONDITIONAL_EXACT` of them: a table of hundreds of columns reads each candidate once, cheaply.
        # ...the strongest per degree of freedom (`CONDITIONAL_PER_FREEDOM`, lane STATREV-1), as the screen ranks.
        live = len([fit for fit in fits if fit is not None])
        cheap: "list[tuple[float, int]]" = []
        for place in range(len(candidates)):
            if not taken[place]:
                score = _residual_score(target, fits, candidates[place], frames, rows)
                if CONDITIONAL_PER_FREEDOM:
                    score = _standardised(score, len(candidates[place].terms) * live)
                cheap += [(-score, place)]
        for _negative, place in sorted(cheap)[:CONDITIONAL_EXACT]:
            statistic, freedom = _block_statistic(target, fits, design, candidates[place], frames, rows)
            if freedom > 0 and statistic >= critical(freedom):
                again += [(-_standardised(statistic, freedom), place)]
        added = [place for _negative, place in sorted(again)[:room]]
        if added:
            chosen += [candidates[place] for place in added]
            for place in added:
                taken[place] = True
            every += added
            room = room - len(added)
            design, fits = None, None
            design = _design(target, chosen, frames, rows)
            fits = _fits(target, design)
        # ...IN ROUNDS (`CONDITIONAL_ROUNDS`, lane STATREV-1): the next strongest read again given every parent chosen
        # so far, while a round adds one and the room lasts; the last round's design is the one returned.
        if not added or room <= 0 or not CONDITIONAL_ROUNDS:
            break
    if kept is not None:
        kept.made_models[key] = {"added": [place for place in every]}
    return chosen, design, fits


def _room(chosen: int) -> int:
    """How many parents `_conditional` may add to ``chosen`` the screen took: up to `PARENT_CAP` and `PARENT_LATE`
    more in all (lane STATS-H; with `PARENT_LATE` nought, a full screen's twelve are read no further)."""
    return PARENT_CAP + PARENT_LATE - chosen


def _kept_added(kept: "KeptFits", key: str, taken: "list[bool]", room: int) -> "list[int] | None":
    """The places `_conditional` added under ``key`` (this round's first, then the last round's), kept again for the
    file; None where none is held or what is held could not be this step's answer (a place out of range, taken by
    the screen, repeated, or more than ``room``)."""
    found = kept.made_models[key] if key in kept.made_models else (
        kept.held_models[key] if key in kept.held_models else None)
    if not isinstance(found, dict) or sorted(found) != ["added"] or not isinstance(found["added"], list):
        return None
    places: "list[int]" = []
    for place in found["added"]:
        if not isinstance(place, int) or isinstance(place, bool) or not 0 <= place < len(taken):
            return None
        if taken[place] or place in places:
            return None
        places += [place]
    if len(places) > room:
        return None
    kept.made_models[key] = {"added": [place for place in places]}
    return places


def _screen(target: Target, candidates: "list[Block]", frames: "dict[str, Frame]", rows: int,
            kept: "KeptFits | None", target_key: str,
            keys: "dict[str, str]") -> "tuple[list[Block], LevelDesigns | None, list[Fit | None] | None]":
    """`select`'s first half: the parents a target takes, by each one's score statistic against the intercept alone.

    Returns the parents chosen, in their rank, and the design and fits of
    the intercept alone the screen made (None where every statistic was
    taken from ``kept``, the fits kept from the last description of this
    table, so none was made). With ``kept``, each parent's statistic is
    looked up by `_stat_key` of ``target_key`` and the parent's
    own key in ``keys`` and made only where it is not held: the same
    statistic, for it is a fixed function of the target and the parent's
    frame, both of which the two keys digest. A fixed function of its
    arguments; raises what `_fits` raises.
    """
    design: "LevelDesigns | None" = None
    fits: "list[Fit | None] | None" = None
    levels: "list[tuple[int, float, float, float]] | None" = None
    if kept is None:
        design = _design(target, [], frames, rows)
        fits = _fits(target, design)
        levels = _level_fits(target, fits) if target.kind == LABEL else None
    ranked: "list[tuple[float, int]]" = []
    for place in range(len(candidates)):
        screened = candidates[place]
        key = _stat_key(target_key, keys[screened.parent]) if kept is not None else ""
        held = _kept_stat(kept, key) if kept is not None else None
        if held is not None:
            statistic, freedom = held
        else:
            if design is None or fits is None:
                design = _design(target, [], frames, rows)
                fits = _fits(target, design)
                levels = _level_fits(target, fits) if target.kind == LABEL else None
            curve = _curve_block(screened.parent, frames[screened.parent])
            if curve is not None:
                screened = Block(screened.terms + curve.terms, screened.parent, "screen")
            # ...from counts by the parent's value (lane WIDE, `_counted_block`: the same statistic), where it applies.
            parent = frames[screened.parent]
            counted = (_counted_block(target, fits, screened, parent, levels)
                       if target.kind == LABEL or parent.kind == NUMBER else None)
            statistic, freedom = (counted if counted is not None
                                  else _block_statistic(target, fits, design, screened, frames, rows))
            if kept is not None:
                _keep_stat(kept, key, statistic, freedom)
        if freedom > 0 and statistic >= critical(freedom):
            ranked += [(-_standardised(statistic, freedom), place)]
    chosen: "list[Block]" = []
    for _negative, place in sorted(ranked)[:PARENT_CAP]:
        chosen += [candidates[place]]
    return chosen, design, fits


# THE EXTRAS OF A NUMBER GROWN, NOT REMADE (lane SPEED-2M). A number's
# response is fitted by least squares, whose weights are one on every row,
# and each step of `_refine` adds a block's columns at the end of its
# design: every column of the design before stays as it was, and so does
# every sum of products of it with an extra's terms, with the response, or
# with another column of the design. A step reads those sums from the step
# before (`Grown`) and makes the new ones alone; the Cholesky factor's
# leading part reads the same matrix, so the fit and every statistic are
# the as-built ones, bit for bit. Each sum is made by `_summed` (the rows
# that add, where a side is noughts off a list of rows).


@dataclasses.dataclass
class Grown:
    """The sums of one number target's steps (lane SPEED-2M), each made once: keyed by the design's column places."""

    design: "list[list[float]]"
    facts: "list[tuple[list[int] | None, bool, list[int] | None]]"
    gram: "dict[tuple[int, int], float]" = dataclasses.field(default_factory=dict)
    rhs: "dict[int, float]" = dataclasses.field(default_factory=dict)
    values: "dict[int, list[list[float]]]" = dataclasses.field(default_factory=dict)
    value_facts: "dict[int, list[tuple[list[int] | None, bool, list[int] | None]]]" = dataclasses.field(
        default_factory=dict)
    crossed: "dict[tuple[int, int, int], float]" = dataclasses.field(default_factory=dict)
    selves: "dict[tuple[int, int, int], float]" = dataclasses.field(default_factory=dict)
    # Whether the last fit's residuals are finite, read once a fit.
    residuals_finite: bool = True
    # How many values `values` holds (kept to `_GROWN_CELLS_MOST`).
    cells: int = 0


# A column is summed over its nonzero rows where these are at most this share of its rows.
_SPARSE_SHARE = 0.5
# The extras' values a target's steps keep at most (about 32 bytes a value as a list of floats: 256 MB); an extra
# past it is worked out again at each step, as before, its sums with the design still made once.
_GROWN_CELLS_MOST = 8_000_000


def _facts_of(column: "list[float]") -> "tuple[list[int] | None, bool, list[int] | None]":
    """A column's nonzero rows (None where more than `_SPARSE_SHARE` of its rows are), whether it is finite, and its
    rows holding a one where every other holds a nought (None for any other column); read once a column."""
    if not _finite(column):
        return None, False, None
    nonzero = [row for row, value in enumerate(column) if value != 0.0]
    ones = nonzero if all([column[row] == 1.0 for row in nonzero]) else None
    return (nonzero if len(nonzero) <= _SPARSE_SHARE * len(column) else None), True, ones


def _grown_sum(first: "list[float]", first_facts: "tuple[list[int] | None, bool, list[int] | None]", second: "list[float]", second_facts: "tuple[list[int] | None, bool, list[int] | None]") -> float:
    """`_dot(first, second)`, the same bits, summed over the rows that add.

    Each product is one rounding of the exact product, whichever side
    comes first; a product of a finite value with a nought is a nought,
    with a one the value itself; and `math.fsum` passes over a nought
    (+0.0 for a sum of noughts alone). So, both sides finite, the sum over
    one side's ones is that sum of the other side's values, and the sum
    over one side's nonzero rows is the sum over every row. Anything else
    is `_dot` as written.
    """
    first_rows, first_finite, first_ones = first_facts
    second_rows, second_finite, second_ones = second_facts
    if not first_finite or not second_finite:
        return _dot(first, second)
    if second_ones is not None and (first_ones is None or len(second_ones) <= len(first_ones)):
        return math.fsum([first[row] for row in second_ones])
    if first_ones is not None:
        return math.fsum([second[row] for row in first_ones])
    if first_rows is not None and (second_rows is None or len(first_rows) <= len(second_rows)):
        return math.fsum([first[row] * second[row] for row in first_rows])
    if second_rows is not None:
        return math.fsum([first[row] * second[row] for row in second_rows])
    return _dot(first, second)


def _grown_least_squares(grown: Grown, response: "list[float]") -> Fit:
    """`least_squares(grown.design, response)`, the same bits, each sum of a column pair and with the response made once."""
    columns = grown.design
    size = len(columns)
    rows = len(response)
    response_facts: "tuple[list[int] | None, bool, list[int] | None]" = (None, _finite(response), None)
    matrix = [[0.0 for _b in range(size)] for _a in range(size)]
    for a in range(size):
        for b in range(a + 1):
            if (a, b) not in grown.gram:
                grown.gram[(a, b)] = _grown_sum(columns[a], grown.facts[a], columns[b], grown.facts[b])
            value = grown.gram[(a, b)]
            matrix[a][b] = value
            matrix[b][a] = value
    lower, dropped = _cholesky(_ridged(matrix))
    for a in range(size):
        if not dropped[a] and a not in grown.rhs:
            grown.rhs[a] = _grown_sum(columns[a], grown.facts[a], response, response_facts)
    beta = _solve(lower, dropped, [0.0 if dropped[a] else grown.rhs[a] for a in range(size)])
    eta = _predictor(columns, beta, rows)
    residuals = [y - e for y, e in zip(response, eta)]
    kept = len([flag for flag in dropped if not flag])
    scale = math.fsum([r * r for r in residuals]) / max(1, rows - kept)
    grown.residuals_finite = _finite(residuals)
    return Fit(beta, [1.0 for _row in range(rows)], residuals, lower, dropped, max(scale, 1e-12))


def _grown_values(grown: Grown, target: Target, key: int, block: Block, frames: "dict[str, Frame]", rows: int
                  ) -> "tuple[list[list[float]], list[tuple[list[int] | None, bool, list[int] | None]]]":
    """A block's terms on the target's rows and their facts (`_evaluated` restricted as `_block_statistic` and
    `_design` do), kept for the next step while `_GROWN_CELLS_MOST` allows.

    ``key`` is the block's place among the target's extras, which the steps keep.
    """
    if key in grown.values:
        return grown.values[key], grown.value_facts[key]
    values = _evaluated(block, frames, rows, None)
    restricted = [[column[row] for row in target.rows] for column in values]
    facts = [_facts_of(column) for column in restricted]
    size = len(restricted) * len(target.rows)
    if grown.cells + size <= _GROWN_CELLS_MOST:
        grown.values[key] = restricted
        grown.value_facts[key] = facts
        grown.cells += size
    return restricted, facts


def _grown_statistic(grown: Grown, fit: Fit, target: Target, key: int, block: Block, frames: "dict[str, Frame]",
                     rows: int) -> "tuple[float, int]":
    """`_block_statistic` of a number target's extra block (`score_statistic` on its rows), the same bits.

    The fit is a least-squares fit, its weights one on every row, so the
    weighted block is the block (a value times one is that value) and its
    sums with a design column and with itself are the same at every step:
    each is made once.
    """
    block_values, facts = _grown_values(grown, target, key, block, frames, rows)
    width = len(block_values)
    if width == 0:
        return 0.0, 0
    columns = grown.design
    size = len(columns)
    residual_facts: "tuple[list[int] | None, bool, list[int] | None]" = (None, grown.residuals_finite, None)
    score = [_grown_sum(term, term_facts, fit.residuals, residual_facts) for term, term_facts in zip(block_values, facts)]
    cross: "list[list[float]]" = []
    for k in range(width):
        row_of: "list[float]" = []
        for a in range(size):
            if fit.dropped[a]:
                row_of += [0.0]
                continue
            if (key, k, a) not in grown.crossed:
                grown.crossed[(key, k, a)] = _grown_sum(block_values[k], facts[k], columns[a], grown.facts[a])
            row_of += [grown.crossed[(key, k, a)]]
        cross += [row_of]
    solved = [_solve(fit.lower, fit.dropped, cross[k]) for k in range(width)]
    variance = [[0.0 for _b in range(width)] for _a in range(width)]
    for k in range(width):
        for m in range(k + 1):
            if (key, k, m) not in grown.selves:
                grown.selves[(key, k, m)] = _grown_sum(block_values[k], facts[k], block_values[m], facts[m])
            value = grown.selves[(key, k, m)] - _dot(cross[k], solved[m])
            variance[k][m] = value
            variance[m][k] = value
    lower, dropped = _cholesky(variance)
    if all(dropped):
        return 0.0, width
    solved_score = _solve(lower, dropped, [0.0 if dropped[k] else score[k] for k in range(width)])
    statistic = _dot(score, solved_score) / fit.scale
    return (statistic if statistic > 0.0 else 0.0), width


def _refine_number(target: Target, chosen: "list[Block]", frames: "dict[str, Frame]",
                   rows: int, given: "tuple[Block, ...]" = ()) -> "tuple[list[Block], list[Fit | None]]":
    """`_refine` of a number target, the same blocks and fit bit for bit, its sums grown step by step (`Grown`).

    ``given`` (lane STATS-G): extra blocks the model takes before its own extras are weighed (an event's time's kinds
    of rows take the products its label's model holds, `STRATA_LABEL_PRODUCTS`); none, the same bits as before."""
    chosen = [block for block in chosen]
    mains = [block for block in chosen]
    for block in given:
        chosen += [block]
    grown = Grown([], [])
    for column in _level_design(_design(target, chosen, frames, rows), 0):
        grown.design += [column]
        grown.facts += [_facts_of(column)]
    fit = _grown_least_squares(grown, target.response)
    extras: "list[Block]" = []
    for block in mains:
        curve = _curve_block(block.parent, frames[block.parent])
        if curve is not None:
            extras += [curve]
    for a in range(len(mains)):
        for b in range(a + 1, len(mains)):
            first, second = mains[a], mains[b]
            if _late_pair_left(b, first, second, frames):
                continue
            if frames[first.parent].kind == NUMBER and frames[second.parent].kind == LABEL:
                first, second = second, first
            joined = _interactions(first, second, frames)
            if joined is not None and joined.parent not in [block.parent for block in given]:
                extras += [joined]
    extras += _absent_blocks(mains[:PARENT_CAP], frames)
    # Each extra's place among them as first made: the key of its sums while the steps go on.
    numbers = [place for place in range(len(extras))]
    for _step in range(EXTRA_CAP):
        best = -_INFINITY
        best_place = -1
        for place in range(len(extras)):
            statistic, freedom = _grown_statistic(grown, fit, target, numbers[place], extras[place], frames, rows)
            if freedom > 0 and statistic >= critical(freedom) and _standardised(statistic, freedom) > best:
                best = _standardised(statistic, freedom)
                best_place = place
        if best_place < 0:
            break
        taken = extras[best_place]
        number = numbers[best_place]
        chosen += [taken]
        extras = [extras[place] for place in range(len(extras)) if place != best_place]
        numbers = [numbers[place] for place in range(len(numbers)) if place != best_place]
        # ...the design grows by the block's columns at its end, as `_design` writes them.
        added, added_facts = _grown_values(grown, target, number, taken, frames, rows)
        for k in range(len(added)):
            grown.design += [added[k]]
            grown.facts += [added_facts[k]]
        fit = _grown_least_squares(grown, target.response)
    return chosen, [fit]


def _refine(target: Target, chosen: "list[Block]", frames: "dict[str, Frame]", rows: int,
            design: "LevelDesigns | None",
            fits: "list[Fit | None] | None", given: "tuple[Block, ...]" = ()) -> "tuple[list[Block], list[Fit | None]]":
    """`select`'s last step: the fits on the parents ``chosen``, then the curves and interactions given them.

    ``design`` and ``fits`` are those of ``chosen`` where `_conditional`
    made them (None where it did not: they are then made here, the same
    values). A fixed function of the target and the chosen parents'
    frames; raises what `_fits` raises.
    """
    if target.kind == NUMBER:
        return _refine_number(target, chosen, frames, rows, given)
    chosen = [block for block in chosen]
    if design is None or fits is None:
        design = _design(target, chosen, frames, rows)
        fits = _fits(target, design)
    extras: "list[Block]" = []
    for block in chosen:
        curve = _curve_block(block.parent, frames[block.parent])
        if curve is not None:
            extras += [curve]
        steps = _band_block(block.parent, frames[block.parent]) if target.kind == LABEL else None
        if steps is not None:
            extras += [steps]
    if target.kind == LABEL and target.levels > EXTRA_LEVELS_CAP:
        return chosen, fits
    for a in range(len(chosen)):
        for b in range(a + 1, len(chosen)):
            first, second = chosen[a], chosen[b]
            if _late_pair_left(b, first, second, frames):
                continue
            if frames[first.parent].kind == NUMBER and frames[second.parent].kind == LABEL:
                first, second = second, first
            joined = _interactions(first, second, frames)
            if joined is not None:
                extras += [joined]
    extras += _absent_blocks(chosen[:PARENT_CAP], frames)
    for _step in range(EXTRA_CAP):
        best = -_INFINITY
        best_place = -1
        for place in range(len(extras)):
            statistic, freedom = _block_statistic(target, fits, design, extras[place], frames, rows)
            if freedom > 0 and statistic >= critical(freedom) and _standardised(statistic, freedom) > best:
                best = _standardised(statistic, freedom)
                best_place = place
        if best_place < 0:
            break
        chosen += [extras[best_place]]
        extras = [extras[place] for place in range(len(extras)) if place != best_place]
        design = _design(target, chosen, frames, rows)
        fits = _fits(target, design)
    return chosen, fits


def _late_pair_left(later: int, first: Block, second: Block, frames: "dict[str, Frame]") -> bool:
    """Whether a pair of main blocks is left out of the refinement's interactions (lane STATS-H): the later of them
    entered past `PARENT_CAP` (by `PARENT_LATE`) and one of the two is a number. A parent that enters past the screen's
    twelve is offered its curve and its products with the labels, not its products with the numbers or its empty-state
    slopes (`_absent_blocks` reads the first `PARENT_CAP` parents): offered whole, the refinement weighed every such
    product at each of its steps and the relations fit of an invented 20,000 x 100 table took twice its time."""
    return later >= PARENT_CAP and (frames[first.parent].kind == NUMBER or frames[second.parent].kind == NUMBER)


def _residual_shape(fit: Fit) -> "list[float]":
    spread = math.sqrt(fit.scale)
    ordered = sorted(r / spread for r in fit.residuals)
    count = len(ordered)
    if count == 0:
        return [0.0 for _k in range(RESIDUAL_POINTS)]
    out: "list[float]" = []
    for k in range(RESIDUAL_POINTS):
        at = (2 * k + 1) * count / (2 * RESIDUAL_POINTS) - 0.5
        low = int(at) if at > 0.0 else 0
        high = min(count - 1, low + 1)
        frac = at - low if at > 0.0 else 0.0
        out += [ordered[low] + frac * (ordered[high] - ordered[low])]
    return out


def _terms_of(blocks: "list[Block]") -> "list[object]":
    terms: "list[object]" = [["one"]]
    for block in blocks:
        for term in block.terms:
            terms += [term]
    return terms


def _intercepts_only(codes: "list[int]", levels: int) -> "list[list[float] | None]":
    tallies = [0 for _level in range(levels)]
    for code in codes:
        tallies[code] += 1
    reference = max(1, tallies[0])
    out: "list[list[float] | None]" = [None]
    for level in range(1, levels):
        out += [[chain_walk.natural_log(tallies[level] / reference)] if tallies[level] > 0 else [-_ETA_CAP]]
    return out


def fit_label(target: Target, candidates: "list[Block]", frames: "dict[str, Frame]", rows: int,
              kept: "KeptFits | None" = None, target_key: str = "",
              keys: "dict[str, str] | None" = None) -> "dict[str, object]":
    """A label response's model: its terms and, for each non-reference level, its coefficients (intercept only where too rare).

    With ``kept`` (lane SPEED-2M), the screen's statistics and the model
    are taken where the fits kept from the last description of this table
    hold them under the same keys (``target_key`` the target's, ``keys``
    each candidate parent's), and made otherwise: the same model either way.
    """
    if kept is None or keys is None:
        chosen, fits = select(target, candidates, frames, rows)
        return _label_model(target, chosen, fits)
    picked, design, screen_fits = _screen(target, candidates, frames, rows, kept, target_key, keys)
    picked, design, screen_fits = _conditional(target, candidates, picked, frames, rows, design, screen_fits, kept,
                                               target_key, keys)
    key = _model_key(target_key, [keys[block.parent] for block in picked])
    held = _kept_model(kept, key)
    if held is not None:
        return held
    chosen, fits = _refine(target, picked, frames, rows, design, screen_fits)
    model = _label_model(target, chosen, fits)
    _keep_model(kept, key, model)
    return model


def _label_model(target: Target, chosen: "list[Block]", fits: "list[Fit | None]") -> "dict[str, object]":
    """A label response's model from its chosen blocks and its fits (`fit_label`'s last step)."""
    terms = _terms_of(chosen)
    fallback = _intercepts_only([target.codes[row] for row in target.rows], target.levels)
    coefficients: "list[object]" = [None]
    for level in range(1, target.levels):
        fit = fits[level - 1] if level - 1 < len(fits) else None
        if fit is None:
            only = fallback[level]
            coefficients += [[(only[0] if only is not None else -_ETA_CAP)] + [0.0 for _t in range(len(terms) - 1)]]
        else:
            coefficients += [[value for value in fit.beta]]
    return {"terms": terms, "coefficients": coefficients}


def person_split(residuals: "list[float]", owners: "list[int]") -> "tuple[float, float]":
    """The residual variance split into a person's share and a row's (one-way moments): the two spreads.

    Between persons `(MSB - MSW) / n0`, nought where negative; within,
    `MSW`; `n0 = (N - sum n_i ** 2 / N) / (k - 1)`. Where fewer than two
    persons or no person holds two rows, everything is within.
    """
    totals: "dict[int, list[float]]" = {}
    for residual, owner in zip(residuals, owners):
        if owner in totals:
            totals[owner] += [residual]
        else:
            totals[owner] = [residual]
    count = len(residuals)
    groups = len(totals)
    if groups < 2 or groups >= count:
        spread = math.sqrt(math.fsum([r * r for r in residuals]) / max(1, count))
        return 0.0, spread
    grand = math.fsum(residuals) / count
    means: "dict[int, float]" = {}
    for owner in totals:
        means[owner] = math.fsum(totals[owner]) / len(totals[owner])
    within = math.fsum([(r - means[owner]) * (r - means[owner]) for r, owner in zip(residuals, owners)]) / (count - groups)
    between = math.fsum([len(totals[owner]) * (means[owner] - grand) * (means[owner] - grand) for owner in totals]) / (groups - 1)
    squares = math.fsum([float(len(totals[owner]) * len(totals[owner])) for owner in totals])
    typical = (count - squares / count) / (groups - 1)
    share = (between - within) / typical if typical > 0.0 else 0.0
    return (math.sqrt(share) if share > 0.0 else 0.0), math.sqrt(max(within, 1e-12))


def fit_number(target: Target, candidates: "list[Block]", frames: "dict[str, Frame]", rows: int,
               owners: "list[int] | None" = None, kept: "KeptFits | None" = None, target_key: str = "",
               keys: "dict[str, str] | None" = None, forced: "tuple[Block, ...]" = (),
               taken: "tuple[Block, ...]" = ()) -> "dict[str, object]":
    """A number response's model: its terms, coefficients, residual spread and residual shape.

    With `owners` (each fit row's person, where a person column repeats),
    the residual is split into a person's share and a row's
    (`person_split`), which the draw gives each twin person and each row.
    With ``kept`` (lane SPEED-2M), as `fit_label`: ``target_key`` names the
    target and whether `owners` is read, so a model made with them is never
    taken for one made without. ``forced`` (lane STATS-F): main blocks
    the model takes beside those its own screen chooses (`_with_forced`;
    an event's time's kinds of rows take its pooled fit's parents). ``taken`` (lane STATS-G): extra blocks it takes
    before weighing its own extras (`_refine_number`), each of whose parents the model holds.
    """
    if kept is None or keys is None:
        if not forced:
            chosen, fits = select(target, candidates, frames, rows)
        else:
            picked, design, screen_fits = _screen(target, candidates, frames, rows, None, "", {})
            picked, design, screen_fits = _conditional(target, candidates, picked, frames, rows, design, screen_fits,
                                                       None, "", {})
            picked = _with_forced(picked, forced)
            design, screen_fits = None, None
            chosen, fits = _refine(target, picked, frames, rows, None, None, _held_products(taken, picked))
        return _number_model(target, chosen, _tied_refit(target, chosen, fits, frames, rows, owners), owners, fits)
    picked, design, screen_fits = _screen(target, candidates, frames, rows, kept, target_key, keys)
    picked, design, screen_fits = _conditional(target, candidates, picked, frames, rows, design, screen_fits, kept,
                                               target_key, keys)
    if forced:
        picked, design, screen_fits = _with_forced(picked, forced), None, None
    products = _held_products(taken, picked)
    product_keys: "list[str]" = []
    for block in products:
        joined = ""
        for name in _block_names(block):
            joined = keys[name] if not joined else joined + "*" + keys[name]
        product_keys += [joined]
    key = _model_key(target_key, [keys[block.parent] for block in picked] + product_keys)
    held = _kept_model(kept, key)
    if held is not None:
        return held
    # ...the refinement makes its own sums (`_refine_number`): the pass's design let go first (lane STATS-H).
    design, screen_fits = None, None
    chosen, fits = _refine(target, picked, frames, rows, None, None, products)
    model = _number_model(target, chosen, _tied_refit(target, chosen, fits, frames, rows, owners), owners, fits)
    _keep_model(kept, key, model)
    return model


def _held_products(taken: "tuple[Block, ...]", picked: "list[Block]") -> "tuple[Block, ...]":
    """The product blocks of ``taken`` every one of whose parents is among the blocks ``picked`` (lane STATS-G)."""
    parents = [block.parent for block in picked]
    out: "list[Block]" = []
    for block in taken:
        names = _block_names(block)
        if names and all([name in parents for name in names]):
            out += [block]
    return tuple(out)


def _label_products(model: "dict[str, object]", label: str, main_of: "dict[str, Block | None]",
                    frames: "dict[str, Frame]") -> "tuple[Block, ...]":
    """The interaction blocks (`_interactions`) of each pair of columns a product term of an event's label's model reads
    (lane STATS-G): the treatment's effect that changes with age in the label's chance changes the event's timing too."""
    pairs: "list[list[str]]" = []
    for term in _list(model["terms"]) if "terms" in model else []:
        parts = _list(term)
        if not parts or _text(parts[0]) != "prod":
            continue
        # ...a product of two main terms alone (a label's level or a number's score, as `_interactions` makes them):
        # an empty state's slope (`ABSENT_SLOPES`, `prod(state(x, empty), z(y))`) acts where x is missing, and the
        # block rebuilt from the two columns would act where it is written (release 39's outside review, item 11).
        if [operand for operand in parts[1:] if _text(_list(operand)[0]) not in ("z", "level")]:
            continue
        names = _names_in(term)
        if len(names) == 2 and label not in names and names not in pairs:
            pairs += [names]
    out: "list[Block]" = []
    for names in pairs:
        first = main_of[names[0]] if names[0] in main_of else None
        second = main_of[names[1]] if names[1] in main_of else None
        if first is None or second is None:
            continue
        if frames[first.parent].kind == NUMBER and frames[second.parent].kind == LABEL:
            first, second = second, first
        joined = _interactions(first, second, frames)
        if joined is not None:
            out += [joined]
    return tuple(out)


def _block_names(block: Block) -> "list[str]":
    """The columns a block's terms read, in the order its terms first read them."""
    out: "list[str]" = []
    for term in block.terms:
        for name in _names_in(term):
            if name not in out:
                out += [name]
    return out


def _with_forced(picked: "list[Block]", forced: "tuple[Block, ...]") -> "list[Block]":
    """The blocks a screen picked, then each forced block whose parent it did not pick, in their order, while the
    parents number under `PARENT_CAP`."""
    out = list(picked)
    have: "set[str]" = set()
    for block in out:
        have |= {block.parent}
    for block in forced:
        if block.parent not in have and len(out) < PARENT_CAP:
            out += [block]
            have |= {block.parent}
    return out


def _parents_of(model: "dict[str, object]") -> "list[str]":
    """The parents a model's terms read, in the order its terms first read them."""
    out: "list[str]" = []
    for term in _list(model["terms"]) if "terms" in model else []:
        for name in _names_in(term):
            if name not in out:
                out += [name]
    return out


# A FEW-VALUED NUMBER READ ON ITS LATENT SCALE (lane STATS-D). A number fitted on its normal scores by least squares
# reads every tie as one score: a count of admissions whose ones are half its rows, a score of nought to ten. Least
# squares on such coarse scores reads each parent's relation short, by the share of the latent spread the ties hide,
# and the twin, drawn on those slopes and the residuals' lumpy shape, flattened it: on the battery's methods table the
# admissions of the patients with any grew with the days they were followed 1.47 to 2.09 (by fifth of the days)
# against a real 1.30 to 2.17, so the counts after a short follow-up ran high. Where a number's commonest present
# value holds `TIED_SHARE` of its present rows or more (and it takes three values or more), its chosen terms are
# fitted again by MAXIMUM LIKELIHOOD on the scale its ties stand for: each row's latent normal score lies somewhere in
# its value's band (the normal quantiles of the shares of the rows below and through it), the latent a linear
# predictor plus a normal residual; the fit by expectation and maximisation (`interval_fit`, on at most
# `INTERVAL_ROWS` rows spread over the target's, `INTERVAL_STEPS` steps), the residual's shape the normal's. The draw
# is unchanged: it ranks the drawn scores onto the column's grid, so every published count stands.
TIED_SHARE = 0.10
# ...on every fit row (lane STATS-E: the zone's own `SAMPLE_CAP`; it was 20,000). Fitted on 20,000 rows, the latent
# fit carried that sample's error into every twin alike, and at 100,000 rows and more the analyses' standard errors
# are smaller than it: the cohort's medicines' age term read 0.1145 against a real 0.1216 (error 0.002) on one twin at
# 100,000 rows and 0.129 and 0.128 against 0.123 (error 0.0013) on both at 250,000; the complication's risk class (a
# few-valued number too) 0.429 against 0.459 (error 0.0105) on one twin at 100,000; the methods table's mild grade's
# age term 0.186 against 0.197 (error 0.004) on one twin at 250,000.
INTERVAL_ROWS = SAMPLE_CAP
INTERVAL_STEPS = 40
INTERVAL_SETTLED = 1e-7
_INTERVAL_EDGE = 8.0
_ROOT_TWO_PI = 2.5066282746310002


def _cdf(z: float) -> float:
    """The normal distribution function by Abramowitz and Stegun 26.2.17 (error under 7.5e-8); 0 and 1 past 8."""
    if z <= -_INTERVAL_EDGE:
        return 0.0
    if z >= _INTERVAL_EDGE:
        return 1.0
    x = -z if z < 0.0 else z
    t = 1.0 / (1.0 + 0.2316419 * x)
    poly = ((((1.330274429 * t - 1.821255978) * t + 1.781477937) * t - 0.356563782) * t + 0.319381530) * t
    upper = _pdf(x) * poly
    return upper if z < 0.0 else 1.0 - upper


def _pdf(z: float) -> float:
    if z <= -_INTERVAL_EDGE or z >= _INTERVAL_EDGE:
        return 0.0
    return chain_walk.exponential(-0.5 * z * z) / _ROOT_TWO_PI


def tied_bands(response: "list[float]") -> "list[tuple[float, float]] | None":
    """Each row's band of latent normal scores where its value is one of few (`TIED_SHARE`), else None.

    ``response`` holds the rows' normal scores at mid-ranks, so equal values share a score: the bands are the normal
    quantiles of the shares of the rows below and through each value, the outer ends -8 and 8 (where the fit's normal
    function is nought or one). A fixed function of its argument.
    """
    count = len(response)
    if count == 0:
        return None
    tally: "dict[float, int]" = {}
    for score in response:
        tally[score] = (tally[score] if score in tally else 0) + 1
    if len(tally) < 3 or max([tally[score] for score in tally]) < TIED_SHARE * count:
        return None
    band_of: "dict[float, tuple[float, float]]" = {}
    below = 0
    for score in sorted(tally):
        through = below + tally[score]
        low = -_INTERVAL_EDGE if below == 0 else max(-_INTERVAL_EDGE, chain_walk.normal_score(below / count))
        high = _INTERVAL_EDGE if through == count else min(_INTERVAL_EDGE, chain_walk.normal_score(through / count))
        band_of[score] = (low, high)
        below = through
    return [band_of[score] for score in response]


def interval_fit(columns: "list[list[float]]", bands: "list[tuple[float, float]]", start: "list[float]",
                 spread: float) -> "tuple[list[float], float]":
    """A linear predictor and a normal residual's spread for latent scores known to lie in their bands, by maximum
    likelihood (expectation and maximisation from ``start`` and ``spread``): each step reads every row's expected
    latent and its variance given its band, then solves the least-squares equations on the expected latents (the Gram
    matrix's factor made once) and reads the spread from the variances and the misfit. At most `INTERVAL_STEPS`
    steps, stopping where nothing moves by `INTERVAL_SETTLED`. Binary64 arithmetic in the order written, sums by
    `math.fsum`, `chain_walk`'s exponential: a fixed function of its arguments."""
    rows = len(bands)
    lower, dropped = _cholesky(_ridged(_gram(columns, None)))
    beta = list(start)
    sigma = max(spread, 1e-6)
    for _step in range(INTERVAL_STEPS):
        eta = _predictor(columns, beta, rows)
        expected: "list[float]" = []
        spreads: "list[float]" = []
        for row in range(rows):
            low, high = bands[row]
            mean = eta[row]
            a = (low - mean) / sigma
            b = (high - mean) / sigma
            mass = _cdf(b) - _cdf(a)
            if mass < 1e-12:
                middle = 0.5 * (low + high)
                expected += [middle]
                spreads += [0.0]
                continue
            pa = _pdf(a)
            pb = _pdf(b)
            ratio = (pa - pb) / mass
            expected += [mean + sigma * ratio]
            spreads += [sigma * sigma * max(0.0, 1.0 + (a * pa - b * pb) / mass - ratio * ratio)]
        moved = _solve(lower, dropped, [0.0 if dropped[k] else _dot(columns[k], expected) for k in range(len(columns))])
        fitted = _predictor(columns, moved, rows)
        variance = math.fsum([spreads[row] + (expected[row] - fitted[row]) * (expected[row] - fitted[row])
                              for row in range(rows)]) / max(1, rows)
        new_sigma = math.sqrt(max(variance, 1e-12))
        change = abs(new_sigma - sigma)
        for k in range(len(beta)):
            change = max(change, abs(moved[k] - beta[k]))
        beta, sigma = moved, new_sigma
        if change < INTERVAL_SETTLED:
            break
    return beta, sigma


def _normal_shape() -> "list[float]":
    """The standard normal's quantiles at shares (k + 1/2) / `RESIDUAL_POINTS`: a latent residual's shape."""
    return [chain_walk.normal_score((2 * k + 1) / (2 * RESIDUAL_POINTS)) for k in range(RESIDUAL_POINTS)]


# ...AND WHERE A PERSON COLUMN REPEATS (lane STATREV-1). The latent refit was made only where every row is a person of
# its own, so on a table of several rows a person every few-valued number kept the least-squares slopes the refit was
# made to mend: on the public diabetes table (101,766 stays of 71,518 patients) the stay's length regressed on its
# diagnoses (with its procedures, the laboratory tests, the medicines and the age) read 0.109 a diagnosis on the real
# table and 0.082 to 0.092 on five twins; with the refit made there, 0.101 to 0.111 on three (the procedures' slope, a
# count with 46 % noughts drawn in two parts, stays high either way). Now it is made there too, and the person's share
# of the residual and the row's are read off the least-squares residuals' split as before (`person_split`), the two
# scaled together to the latent fit's own spread (`_number_model`), so a patient's level keeps its share. With
# `TIED_WITH_PERSONS` off, the least-squares fit stands there, as before.
TIED_WITH_PERSONS = True
# ...ONLY ON WHOLE NUMBERS FROM NOUGHT (a count, a score, a grade), the class the refit was made for: a list of codes
# read as numbers (a survey's -8, -7, -1 beside 1, 2 and 95) has no order its latent scale could stand for, and on the
# public MEPS office visits (41,182 visits of 4,245 persons, its codes left read as numbers) the refit moved their
# relations further off on 40 pairs of columns and nearer on 14 (`_whole_from_nought`).


def _whole_from_nought(positions: "list[float]", present: "list[int]") -> bool:
    """Whether every present value of a number column is a whole number of nought or more. A fixed function of its
    arguments; raises nothing."""
    for row in present:
        value = positions[row]
        if not value >= 0.0 or value != float(int(value)):
            return False
    return True


def _tied_refit(target: Target, chosen: "list[Block]", fits: "list[Fit | None]", frames: "dict[str, Frame]",
                rows: int, owners: "list[int] | None") -> "list[Fit | None]":
    """The fits of a number response, its chosen terms fitted again on its latent scale where its values are few
    (`tied_bands`); as they were elsewhere. Where a person column repeats (`owners`) the refit is made only with
    `TIED_WITH_PERSONS`, and the person's share is read from the least-squares residuals by `_number_model`, which is
    handed both fits."""
    fit = fits[0] if fits else None
    if fit is None or (owners is not None and not (TIED_WITH_PERSONS and target.ordinal)) or target.kind != NUMBER:
        return fits
    bands = tied_bands(target.response)
    if bands is None:
        return fits
    places = _spread_rows(list(range(len(target.rows))), INTERVAL_ROWS)
    design = _level_design(_design(target, chosen, frames, rows), 0)
    columns = [[column[at] for at in places] for column in design]
    beta, sigma = interval_fit(columns, [bands[at] for at in places], fit.beta, math.sqrt(fit.scale))
    shape = _normal_shape()
    return [Fit(beta, [], [sigma * value for value in shape], fit.lower, fit.dropped, sigma * sigma)]


def _number_model(target: Target, chosen: "list[Block]", fits: "list[Fit | None]",
                  owners: "list[int] | None", least: "list[Fit | None] | None" = None) -> "dict[str, object]":
    """A number response's model from its chosen blocks and its fit (`fit_number`'s last step).

    Where a person column repeats (`owners`), the residual is split into a
    person's share and a row's (`person_split`) on the least-squares fit's
    residuals: ``least``'s where it is handed and the fit is its latent
    refit (lane STATREV-1), the two spreads then scaled together so their
    squares add up to the latent fit's variance; ``fits``' own otherwise.
    """
    fit = fits[0]
    if fit is None:
        raise RelationsError("synthtwin internal check: a number's fit was not made.")
    model: "dict[str, object]" = {"terms": _terms_of(chosen), "coefficients": [value for value in fit.beta],
                                  "spread": math.sqrt(fit.scale), "residuals": _residual_shape(fit)}
    if owners is not None:
        fitted = least[0] if least and least[0] is not None else fit
        between, within = person_split(fitted.residuals, [owners[row] for row in target.rows])
        if fitted is not fit:
            whole = math.sqrt(between * between + within * within)
            if whole > 0.0:
                between = between * (math.sqrt(fit.scale) / whole)
                within = within * (math.sqrt(fit.scale) / whole)
        model["person_spread"] = between
        model["row_spread"] = within
    return model


# THE FITS KEPT BETWEEN ROUNDS (lane SPEED-2M). A person who answers the
# questions file describes the table again, and every round refitted the
# whole relations zone: about an hour a round at the fit's 200,000 rows,
# 2,300 seconds at 20,000 rows of 302 columns. Each round's screen
# statistics and models are now kept beside the record (`KeptFits`, written
# by the command in the private folder, never in the description), each
# under a digest of everything it was made from: a statistic under its
# target's key and its parent's, a model under its target's key and the
# keys of the parents its screen and the conditional pass chose, and the
# parents the conditional pass adds (lane STATS-B's, merged in batch 4zz)
# under its target's key and every candidate's, since it reads them all.
# A column's key digests its entry and its values on the fit's rows; a
# target's adds which fit it is, the fit's rows and persons
# (`_fits_base`). So a later round takes a fit only where every input is
# the same and makes the rest: the zone is the same bytes as a round that
# kept nothing. The keys are FNV-1a digests of the inputs' exact
# spellings (`repr` of each float, which reads back to the same
# binary64). Version 2: the conditional pass entered every model. Version 3 (lane STATS-C): a label's fit may take a
# number's steps, and a count's observed time is fitted before it. Version 4 (lane STATS-D): a few-valued number's
# terms are fitted again on its latent scale (`_tied_refit`). Version 5 (lane STATS-D): an event's time read on its
# hazard's scale (`event_times`).
# Version 6 (lane STATS-E): an event's time fitted apart on the event's rows and the others' (`EVENT_STRATA`), and a
# few-valued number's latent fit made on every fit row (`INTERVAL_ROWS`). Version 7 (lane STATS-E): a residual's shape
# of `RESIDUAL_POINTS` 201 points, and a count's own model beside its latent fit (`COUNT_DRAWS`). Version 8 (lane
# STATS-E): that model only where the count's spread is borne out too (`_spread_borne_out`). Version 9 (lane STATS-F):
# a count whose noughts are past its negative binomial's drawn in two parts (`COUNT_TWO_PARTS`). Version 10 (lane
# STATS-F): an event's label written after its time fitted before it (`EVENTS_FIRST`), and a number's empty state
# offered times the other number parents' scores (`ABSENT_SLOPES`). Version 11 (lane STATS-F): a status of three or
# four levels beside its time fitted as its event label (`EVENT_STATUSES`). Version 12 (lane STATS-F): an event's
# time's kinds of rows take the parents of its fit on every row (`STRATA_POOLED_PARENTS`). Version 13 (lane STATS-F):
# a status read by its words (`_STATUS_WORDS`). Version 14 (lane STATS-F): an event's time's kinds of rows take the
# parents of the event's label's own model too. Version 15 (lane STATS-G): and the products that model holds. Version
# 16 (lane STATS-H): the conditional pass reads a full screen too, `PARENT_LATE` parents past `PARENT_CAP`. Version 17
# (lane STATREV-1): the conditional pass ranks per degree of freedom (`CONDITIONAL_PER_FREEDOM`), a few-valued number
# is fitted on its latent scale where a person column repeats too (`TIED_WITH_PERSONS`), and a column is held once a
# person only past chance (`CHANCE_CORRECTED`; a column the description publishes fixed per patient aside, lane
# STATREV-2), and the conditional pass reads in rounds with twelve places (`CONDITIONAL_ROUNDS`, `PARENT_LATE`).
# Version 18 (lane FIXE1): a person's number of rows offered as a parent (`SIZES`), and the columns held once a person
# fitted first (`PATIENTS_FIRST`).
FITS_VERSION = 18


@dataclasses.dataclass
class KeptFits:
    """The fits of the last description of a table (``held_*``) and of this one (``made_*``), by their keys (lane SPEED-2M).

    ``taken`` counts the statistics and models found held, ``fitted`` those
    made. Plain values only: a statistic is ``[statistic, freedom]``, a
    model the dict a zone entry holds.
    """

    held_stats: "dict[str, list[object]]" = dataclasses.field(default_factory=dict)
    held_models: "dict[str, dict[str, object]]" = dataclasses.field(default_factory=dict)
    made_stats: "dict[str, list[object]]" = dataclasses.field(default_factory=dict)
    made_models: "dict[str, dict[str, object]]" = dataclasses.field(default_factory=dict)
    taken: int = 0
    fitted: int = 0


def _fnv_more(value: int, data: bytes) -> int:
    """FNV-1a's state after `data`, from the state `value` (whole numbers only)."""
    for byte in data:
        value = ((value ^ byte) * 1099511628211) & _MASK64
    return value


def _key_of_bytes(parts: "list[bytes]") -> str:
    """The FNV-1a digest of the parts, each after its length (so no two lists of parts read alike), as 16 hex figures."""
    value = 14695981039346656037
    for part in parts:
        if not isinstance(part, bytes):
            raise TypeError("synthtwin digests bytes only.")
        value = _fnv_more(value, bytes(f"{len(part)}:", "ascii"))
        value = _fnv_more(value, part)
    return f"{value:016x}"


def _key_of(parts: "list[str]") -> str:
    """`_key_of_bytes` of the parts' exact spellings."""
    return _key_of_bytes([bytes(f"{part}", "utf-8", "surrogatepass") for part in parts])


def _stat_key(target_key: str, parent_key: str) -> str:
    return _key_of(["stat", target_key, parent_key])


def _model_key(target_key: str, parent_keys: "list[str]") -> str:
    return _key_of(["model", target_key] + parent_keys)


def _kept_stat(kept: KeptFits, key: str) -> "tuple[float, int] | None":
    """A statistic held under ``key`` (this round's first, then the last round's), counted as taken; None where none is."""
    found = kept.made_stats[key] if key in kept.made_stats else (kept.held_stats[key] if key in kept.held_stats else None)
    if not isinstance(found, list) or len(found) != 2:
        return None
    statistic, freedom = found[0], found[1]
    if not isinstance(statistic, float) or not isinstance(freedom, int) or isinstance(freedom, bool):
        return None
    kept.made_stats[key] = [statistic, freedom]
    kept.taken += 1
    return statistic, freedom


def _keep_stat(kept: KeptFits, key: str, statistic: float, freedom: int) -> None:
    kept.made_stats[key] = [float(statistic), int(freedom)]
    kept.fitted += 1


def _kept_model(kept: KeptFits, key: str) -> "dict[str, object] | None":
    """A model held under ``key``, counted as taken; None where none is."""
    found = kept.made_models[key] if key in kept.made_models else (
        kept.held_models[key] if key in kept.held_models else None)
    if not isinstance(found, dict):
        return None
    kept.made_models[key] = found
    kept.taken += 1
    return found


def _keep_model(kept: KeptFits, key: str, model: "dict[str, object]") -> None:
    kept.made_models[key] = model
    kept.fitted += 1


def _fits_base(sample: int, owners: "list[int] | None") -> str:
    """The part of every key a fit shares: the versions, the fit's rows and each row's person."""
    return _key_of([f"{FITS_VERSION}", f"{ZONE_VERSION}", f"{sample}", repr(owners) if owners is not None else "-"])


def _column_key(base: str, column: Encoded) -> str:
    """A modelled column's key: its entry as encoded (before its fit) and its values on the fit's rows."""
    entry = column.entry
    listed = [(key, entry[key]) for key in sorted(entry)]
    top = 0
    for code in column.codes:
        if code > top:
            top = code
    codes = (b"b" + bytes(column.codes)) if top < 256 else (b"r" + bytes(repr(column.codes), "ascii"))
    return _key_of_bytes([bytes(base, "ascii"), bytes(repr(listed), "utf-8", "surrogatepass"), bytes(column.states),
                          bytes(repr(_numbers_of(column.positions)), "ascii"), codes])


# THE PERSON'S NUMBER OF ROWS, A PARENT OF THE COLUMNS AFTER IT (lane FIXE1, STATDIAG-1's class 3). Where a person
# column repeats, the twin's persons hold the description's census of rows a person, and every column held once a
# person was fitted and drawn apart from it: on the public visit table older and diabetic persons hold more visits
# (age and visits 0.31 real, 0.00 twin), and a person's own value came out as if every row were a person (a stay's
# mean severity score 14.98 real against 15.94 over rows and 15.96 on the twin; a stay in intensive care 2.5 days
# real, 4.9 twin).
# The fit is now offered, beside the columns before it, each row's normal score of its person's number of rows
# (`size_scores`, mid-ranks over the rows, as every number parent is read), under the name `SIZES_NAME`, which no
# column of a table holds (a table that holds it is offered none); it enters a response as any parent does, by its
# score statistic at the gate. The twin reads the same score off its own persons (`draw_columns`), whose numbers of
# rows are the description's census, so a person's values are drawn given how many rows the person holds; where a
# person's columns are dealt whole persons at a time, the counts the description publishes stand (`Dealing.apart`).
# The zone names it (`SIZES_KEY`) only where a fit reads it, so every other zone keeps its bytes. With `SIZES` off,
# none is offered, as before.
SIZES = True
SIZES_NAME = "\x1f(rows of the person)"
SIZES_KEY = "sizes"
# How the draw deals a column held once a person in a zone that reads `SIZES_NAME` (`Dealing.apart`), named in its
# entry: a column the description publishes over its persons (the patient layer's `patient_fixed`, `ColumnSpec.fixed`)
# is `DEALT_PERSONS`, its counts over persons the published ones, or `DEALT_SIZES` where the description publishes its
# counts beside the persons' numbers of rows too (a chain family holding the rows per patient, or its rows' census:
# `ColumnSpec.sized`), each number of rows keeping them as before; any other column's counts over rows are the
# published ones (no name).
DEALT = "dealt"
DEALT_PERSONS = "persons"
DEALT_SIZES = "sizes"
# The column the description's chain and the patient layer name for the persons' numbers of rows.
ROWS_PER_PATIENT = "(rows per patient)"
# ...AND THE PERSONS' OWN NUMBERS OF ROWS (lane FIXE1). Where no patient layer sets the twin's persons' rows to their
# census (a keyed table, which the layer leaves alone), the twin's persons hold the description's census, whose bands
# can be coarse (the public intensive-care table of 1,100 stays: rows a stay real SD 45, median 118, largest 311;
# the twin's SD 21, median 127, its 90th centile 128), and a person's values tied to its number of rows have little
# room to act.
# Where a fit reads `SIZES_NAME`, the zone keeps the census of the fit's persons (`CENSUS_KEY`: how many persons hold
# each number of rows -- counts only, as the trajectories zone's own census), and the generate step sets the twin's
# persons' rows to it before the draw where no patient layer does (`generation._persons_recut_first`).
CENSUS_KEY = "census"
# ...AND THE COLUMNS HELD ONCE A PERSON FITTED FIRST (lane FIXE1, STATDIAG-1's class 8). A column held once a person
# is fitted on the person's first rows and on the columns before it held once a person too, and a column varying by
# row only on the columns before it: on the public visit table the person's age, gender, insurance and health stand
# after the visit's columns, so no visit column could lean on them (the uninsured spend less a visit, log -0.33 real,
# +0.12 on the twin). Where a person column repeats, the columns held once a person are now fitted (and drawn) first,
# each in the table's order, then every other column in the table's order, so a row's columns may lean on its
# person's. With `PATIENTS_FIRST` off, the table's order, as before.
PATIENTS_FIRST = True


# THE PATIENTS LAID OVER THEIR STAYS (lane FIXH1, STATDIAG-1's class 2). A table of medication orders holds rows of a
# stay of a patient: each stay's facts (its unit, its admission weight, its severity score, its outcome) on every row
# of the stay, the orders varying, and a patient holding one stay or several (the public intensive-care orders table:
# 1,372 patients, 1,857 stays, 311 patients of two stays or more, 1 to 314 orders a stay). Read by the patient, a
# stay's facts change between a patient's stays, so they were read as row columns (drawn on every row apart, and a
# stay's rows disagreed on its outcome) and the census of rows was a patient's, not a stay's. Where the person names a
# stay column (`record`: a stay, a visit, an operation of the patient) nested in the patient, the record writer reads
# the stays as the zone's persons (`cli._episode_of`) and keeps here, under `OUTER_KEY`, the patient column, how many
# patients hold each number of stays (`census`, counts only) and the modelled columns one value a patient (`fixed`);
# the generate step then lays the twin's patients over whole stays (`nested_over`). With `EPISODES` off, the
# patient as before.
EPISODES = True
OUTER_KEY = "outer"
# A record column is read as a stay of its patient only where at most this share of its values stand under two
# patients or more (a key nested in the person) ...
EPISODE_MIXED_SHARE = 0.01
# ...and where at least this many patients hold two of its values or more (else a stay is its patient).
EPISODE_SEVERAL_LEAST = 20
# The groups of stays sharing the cells of the columns one value a patient, at most (the twin's patients are laid
# over the stays of one group): past it the last such columns are let go, so the dealing grows with the stays.
EPISODE_GROUPS_MOST = 4096


# A PERSON'S LABEL REPEATED ON ITS ROWS (lane FIXH1). A label written on every row of a stay -- an order's drug, a
# result's test -- repeats inside the stay far more than draws made row by row apart repeat it: on the public
# intensive-care orders table 61.7 per cent of a stay's orders name a medicine an earlier order of the stay named
# (15.6 medicines a stay), against 41.2 per cent on release 40l's twin (23.9 medicines a stay), so the twin's stays
# held most medicines more often (insulin on 45 per cent of the stays, real 28). The zone keeps, for a label varying by row where persons
# repeat, the share of a person's rows after its first that repeat a level an earlier row of the person holds
# (`REPEAT_KEY`, a share of the fit's rows); the draw then writes, on each row after a person's first, the level of
# one of the person's earlier rows at the chance that brings the twin's share to the kept one (`_repeated`), the
# other rows as the fit draws them. A label whose fit reads another label varying by row (a drug that follows its
# order's mixture) copies only an earlier row of the person holding the same cells of those labels, so what the fit
# drew on them stands. With `REPEATS` off, as before.
REPEATS = True
REPEAT_KEY = "repeat"
# The chance of a row's copy, at most (a share a fit cannot meet by copying is left short of it).
REPEAT_CHANCE_MOST = 0.95
_LANE_REPEAT, _LANE_REPEAT_PICK = 5, 6


def repeat_share(codes: "bytes | list[int]", owners: "list[int]", rows: "list[int]") -> "float | None":
    """The share of the given rows, each after the first of its person, whose level an earlier given row of the same
    person holds (``rows`` in table order; ``owners`` each row's person); None where fewer than `MIN_ROWS` rows follow
    a person's first. Counts only; a fixed function of its arguments; raises nothing."""
    seen: "dict[int, set[int]]" = {}
    after = 0
    repeated = 0
    for row in rows:
        owner = owners[row]
        code = codes[row]
        if owner in seen:
            after += 1
            if code in seen[owner]:
                repeated += 1
            seen[owner] |= {code}
        else:
            seen[owner] = {code}
    if after < MIN_ROWS:
        return None
    return repeated / after


def _repeats_of(codes: "list[int]", rows_of: "list[list[int]]") -> "tuple[int, int]":
    """How many rows after their person's first hold a level an earlier row of the person holds, and how many rows
    follow a person's first. A fixed function of its arguments; raises nothing."""
    after = 0
    repeated = 0
    for rows in rows_of:
        seen: "set[int]" = set()
        for at in range(len(rows)):
            if at > 0:
                after += 1
                if codes[rows[at]] in seen:
                    repeated += 1
            seen |= {codes[rows[at]]}
    return repeated, after


def _copied(codes: "list[int]", rows_of: "list[list[int]]", chance: float, salt: int,
            context: "list[int] | None") -> "list[int]":
    """The codes, each row after its person's first taking, at ``chance`` by a fixed hash of the salt and the row, the
    level of one of the person's earlier rows of its own ``context`` class (`_repeated`). A fixed function of its
    arguments; raises nothing."""
    out = [code for code in codes]
    for rows in rows_of:
        earlier_of: "dict[int, list[int]]" = {}
        for row in rows:
            kind = context[row] if context is not None else 0
            if kind not in earlier_of:
                earlier_of[kind] = [row]
                continue
            earlier = earlier_of[kind]
            if _salted(salt, row, _LANE_REPEAT) < chance:
                out[row] = out[earlier[min(len(earlier) - 1, int(_salted(salt, row, _LANE_REPEAT_PICK) * len(earlier)))]]
            earlier += [row]
    return out


# How many times the chance of a copy is set again from the share the copies reached (`_repeated`): the rows left as
# drawn repeat less often among copies than among draws, so the first chance falls short of the share.
REPEAT_ROUNDS = 3


def _repeated(codes: "list[int]", rows_of: "list[list[int]]", share: float, salt: int,
              context: "list[int] | None" = None) -> "list[int]":
    """Each row after its person's first takes the level of one of the person's earlier rows, by a fixed hash of the
    column's salt and the row, at the chance that brings the share of such rows repeating an earlier level to
    ``share`` from the share the codes hold (`REPEAT_CHANCE_MOST` at most), the chance set again from the share each
    round of copies reached (`REPEAT_ROUNDS`); the codes as they stand where they already repeat as often.
    ``context`` (each row's class of the labels varying by row the fit reads): a row copies only an earlier row of
    its own class, and keeps its drawn level where the person holds none. A fixed function of its arguments; raises
    nothing."""
    repeated, after = _repeats_of(codes, rows_of)
    if after == 0 or repeated >= share * after or repeated >= after:
        return codes
    held = repeated / after
    chance = min(REPEAT_CHANCE_MOST, (share - held) / (1.0 - held))
    out = _copied(codes, rows_of, chance, salt, context)
    for _round in range(REPEAT_ROUNDS):
        now = _repeats_of(out, rows_of)[0] / after
        if abs(now - share) < 0.005 or (now < share and chance >= REPEAT_CHANCE_MOST):
            break
        # ...the rows left as drawn repeat, among the copies, at `left`; the chance that brings the share to `share`.
        left = min(share, max(0.0, (now - chance) / (1.0 - chance)))
        chance = min(REPEAT_CHANCE_MOST, max(0.0, (share - left) / (1.0 - left)))
        out = _copied(codes, rows_of, chance, salt, context)
    return out


# A LABEL THE DESCRIPTION PUBLISHES NOTHING OF REPEATS INSIDE ITS PERSONS TOO (lane FIXJ1). The patient layer empties
# the blocks of the labels it holds, so the relations zone draws them row by row from the record's fit (`draw_label`'s
# spill) and no person's rows repeated a level or a spelling: on the public visits table (5.3 rows a patient) the
# diagnosis's name, settled on the record's counts, held its diabetes rows on 1.18 rows a diabetic patient against 2.27
# real, so 7.4 % of the twin's patients had diabetes against 3.4 %. The spill draw now repeats a person's earlier rows
# as lane FIXH1's `REPEATS` repeats a described label's, at the record's own share (`REPEAT_KEY`), a row copying an
# earlier row of its person holding the same labels its fit reads -- its level and, in the rest, the place that names
# its spelling, so a copied rest row writes the same spelling -- once the counts are settled, the other rows settled
# again around the copies. With `SPILL_REPEATS` off, the spill draw repeats nothing, as before.
SPILL_REPEATS = True
# ...a carried label repeating its SPELLINGS: the level-wise share (`REPEAT_KEY`) counts the rest's many spellings as
# one level (on the visits table the rest held 0.89 of the rows), so it was met by the rest alone and nothing was
# copied; the record also keeps, for a carried label of the rows, how often a person's rows repeat an earlier row's
# spelling (`spelling_repeat_share`: 0.54 on the visits table's diagnosis names), and the spill draw copies to reach it.
REPEAT_SPELT_KEY = "repeat_spelt"


# THE COPIES TAKE ONLY WHAT THE CENSUS AND THE FIT ADMIT (Codex's review of release 40m, item 5). The spill draw's
# repeats copied an earlier row of the person whatever its class and whatever the row's own parents said, and the
# settle that followed kept the copies and gave up where they had filled a class past its count. Measured on 20,000
# rows of 1,000 persons, a sequence 1 to 20 and a label `start` on each person's first row (its fit reading the
# sequence, the chance of `start` 1.0 at the first row and nought after): 1,000 `start` rows with the repeats off,
# 17,498 with them on -- the opening label copied down every person, the census lost. Now a row copies an earlier
# row's class only while that class's copies stay within its settled count (`CopyRoom.room`), and, where the fit holds
# its counts (the settle's floor above nought), only where its own fitted chance of that class reaches the class's
# floor (`spill_floors`), as the settle lets a row into a class: a numeric parent the fit reads (the sequence, a time,
# a dose) constrains a copy as it constrains the settle. A fit read as holding no rule (`SPILL_TRUSTED`, settled with
# no floor) constrains no copy. With `COPIES_ADMITTED` off, every copy is taken, as release 40l's lane FIXJ1 took them.
COPIES_ADMITTED = True


@dataclasses.dataclass
class CopyRoom:
    """What the spill draw's copies may take (Codex's review of release 40m, item 5): each row's settled class
    (``levels``), each class's settled count (``room``: the census the settle after the copies keeps), and, where the
    fit holds its counts, each class's log odds at every row (``etas``, `_etas`) with each class's floor (``floors``,
    `spill_floors`); ``etas`` None constrains no copy by the fit."""

    levels: "list[int]"
    room: "list[int]"
    etas: "list[list[float]] | None" = None
    floors: "list[float] | None" = None


def _chance_of(etas: "list[list[float]]", row: int, kind: int, classes: int,
               totals: "dict[int, tuple[float, float]]") -> float:
    """A class's fitted chance at a row, `_chances_at`'s own arithmetic for one class, each row's top and total kept
    in ``totals`` as they are first read. A fixed function of its arguments; raises nothing."""
    if row in totals:
        top, total = totals[row]
    else:
        ups = [_share_at(etas, [], row, other) for other in range(classes)]
        top = max(ups)
        total = math.fsum([chain_walk.exponential(max(_FAR, up - top)) for up in ups])
        totals[row] = (top, total)
    return chain_walk.exponential(max(_FAR, _share_at(etas, [], row, kind) - top)) / total


def _copy_admitted(room: CopyRoom, taken: "list[int]", row: int, picked: int,
                   totals: "dict[int, tuple[float, float]]") -> bool:
    """Whether a row may copy the class of row ``picked`` (`CopyRoom`): the class's copies so far (``taken``) under its
    settled count, and, where the room keeps the fit's log odds, the row's chance of the class at its floor or above;
    an admitted copy is counted. A fixed function of its arguments; raises nothing."""
    kind = room.levels[picked]
    if not 0 <= kind < len(room.room) or taken[kind] >= room.room[kind]:
        return False
    if room.etas is not None and room.floors is not None and kind < len(room.floors):
        if _chance_of(room.etas, row, kind, len(room.room), totals) < room.floors[kind]:
            return False
    taken[kind] += 1
    return True


def _copied_sources(codes: "list[int]", rows_of: "list[list[int]]", chance: float, salt: int,
                    context: "list[int] | None", room: "CopyRoom | None" = None,
                    totals: "dict[int, tuple[float, float]] | None" = None) -> "list[int]":
    """Each row's source row under `_copied`'s draws (itself where it copies nothing; a copy of a copy reads the first
    row): `_copied`'s codes are ``[codes[source[row]] ...]``. With ``room`` (`COPIES_ADMITTED`), a drawn copy the
    census or the fit does not admit (`_copy_admitted`) is not taken, and the row stays itself. A fixed function of
    its arguments; raises nothing."""
    source = list(range(len(codes)))
    taken = [0 for _class in room.room] if room is not None else []
    seen: "dict[int, tuple[float, float]]" = totals if totals is not None else {}
    for rows in rows_of:
        earlier_of: "dict[int, list[int]]" = {}
        for row in rows:
            kind = context[row] if context is not None else 0
            if kind not in earlier_of:
                earlier_of[kind] = [row]
                continue
            earlier = earlier_of[kind]
            if _salted(salt, row, _LANE_REPEAT) < chance:
                picked = source[earlier[min(len(earlier) - 1, int(_salted(salt, row, _LANE_REPEAT_PICK) * len(earlier)))]]
                if room is None or _copy_admitted(room, taken, row, picked, seen):
                    source[row] = picked
            earlier += [row]
    return source


def repeated_sources(codes: "list[int]", rows_of: "list[list[int]]", share: float, salt: int,
                     context: "list[int] | None" = None, room: "CopyRoom | None" = None) -> "list[int]":
    """`_repeated`'s copies as each row's source row (lane FIXJ1, `SPILL_REPEATS`): the same chance, rounds and rows, so
    ``[codes[source[row]] ...]`` are `_repeated`'s codes, and a caller copies anything else of the row (a rest row's
    place) from the same source. The identity where the codes already repeat as often. ``room`` (Codex's review of
    release 40m, item 5): only the copies the settled census and the fit admit are taken (`CopyRoom`), so a share the
    admitted copies cannot reach is left short of it. A fixed function of its arguments; raises nothing."""
    rows = len(codes)
    repeated, after = _repeats_of(codes, rows_of)
    if after == 0 or repeated >= share * after or repeated >= after:
        return list(range(rows))
    held = repeated / after
    chance = min(REPEAT_CHANCE_MOST, (share - held) / (1.0 - held))
    totals: "dict[int, tuple[float, float]]" = {}
    source = _copied_sources(codes, rows_of, chance, salt, context, room, totals)
    for _round in range(REPEAT_ROUNDS):
        now = _repeats_of([codes[source[row]] for row in range(rows)], rows_of)[0] / after
        if abs(now - share) < 0.005 or (now < share and chance >= REPEAT_CHANCE_MOST):
            break
        left = min(share, max(0.0, (now - chance) / (1.0 - chance)))
        chance = min(REPEAT_CHANCE_MOST, max(0.0, (share - left) / (1.0 - left)))
        source = _copied_sources(codes, rows_of, chance, salt, context, room, totals)
    return source


def _contexts(columns: "list[twinstore.HeldColumn]", rows: int) -> "list[int]":
    """Each row's class of the given drawn columns' cells (the rows of one class hold the same cell in each): a number
    a row. One column's cells read back at a time (`twinstore.column_cells`), each different cell numbered as it is
    first met and folded into the row's class. A fixed function of its arguments; raises nothing."""
    out = [0 for _row in range(rows)]
    for column in columns:
        cells = twinstore.column_cells(column)
        number_of: "dict[str, int]" = {}
        for row in range(min(rows, len(cells))):
            if cells[row] not in number_of:
                number_of[cells[row]] = len(number_of)
        width = len(number_of) + 1
        for row in range(min(rows, len(cells))):
            out[row] = out[row] * width + number_of[cells[row]]
        del cells
    return out


def nested_census(units: "list[int]", owners: "list[int]") -> "tuple[dict[str, object], int] | None":
    """How many persons hold each number of units, where ``units`` (each row's unit) nests inside ``owners`` (each
    row's person): `({"counts": [[units, persons], ...]}, the persons of two units or more)`, units ascending -- the
    form `census_of` keeps; None where more than `EPISODE_MIXED_SHARE` of the units stand under two persons or more.
    A unit counts under the person of its first row. Counts only; a fixed function of its arguments; raises nothing."""
    first_owner: "dict[int, int]" = {}
    mixed: "dict[int, bool]" = {}
    for row in range(len(units)):
        unit = units[row]
        if unit in first_owner:
            if first_owner[unit] != owners[row]:
                mixed[unit] = True
        else:
            first_owner[unit] = owners[row]
    if not first_owner or len(mixed) > EPISODE_MIXED_SHARE * len(first_owner):
        return None
    held: "dict[int, int]" = {}
    for unit in first_owner:
        owner = first_owner[unit]
        held[owner] = (held[owner] if owner in held else 0) + 1
    sizes: "dict[int, int]" = {}
    for owner in held:
        sizes[held[owner]] = (sizes[held[owner]] if held[owner] in sizes else 0) + 1
    several = len([owner for owner in held if held[owner] >= 2])
    return {"counts": [[size, sizes[size]] for size in sorted(sizes)]}, several


# A number of the stay whose values a patient's stays share closely -- its spread inside the patients at most this
# share of its whole spread, over the patients of two stays or more (an age at admission) -- orders the stays the twin
# lays one patient over, so a patient's stays stand near each other in it (`OUTER_KEY`'s `close`).
EPISODE_CLOSE_SHARE = 0.1


def close_share(cells: "list[str]", units: "list[int]", owners: "list[int]") -> "float | None":
    """The share of a number's spread over the stays (one value a stay, its first row's) that lies inside the patients,
    over the patients of two stays or more; None where fewer than `MIN_ROWS` such patients hold a number. Model
    results only; a fixed function of its arguments (sums by `math.fsum`); raises nothing."""
    first: "dict[int, int]" = {}
    for row in range(len(units)):
        if units[row] not in first:
            first[units[row]] = row
    by: "dict[int, list[float]]" = {}
    for unit in first:
        value = _number(cells[first[unit]])
        if value is not None and math.isfinite(value):
            owner = owners[first[unit]]
            # ...each stay's value added to its patient's list in place (Codex's review of release 40m, item 10: the
            # list copied at every stay, and each patient's mean summed again for every value twice, made the work grow
            # with the square of a patient's stays).
            if owner in by:
                by[owner] += [value]
            else:
                by[owner] = [value]
    groups = [by[owner] for owner in by if len(by[owner]) >= 2]
    if len(groups) < MIN_ROWS:
        return None
    every = [value for values in groups for value in values]
    mean = math.fsum(every) / len(every)
    whole = math.fsum([(value - mean) * (value - mean) for value in every])
    if whole <= 0.0:
        return None
    spreads: "list[float]" = []
    for values in groups:
        own = math.fsum(values) / len(values)
        spreads += [math.fsum([(value - own) * (value - own) for value in values])]
    inside = math.fsum(spreads)
    return inside / whole


def outer_of(zone: "dict[str, object]") -> "tuple[str, list[list[int]], list[str], list[str]] | None":
    """The patients laid over the zone's stays (`OUTER_KEY`): the patient column, the census of stays a patient as
    `[[stays, patients], ...]`, the modelled columns one value a patient and the numbers a patient's stays share
    closely (`close`, `EPISODE_CLOSE_SHARE`); None where the zone holds none or one this version cannot read. A fixed
    function of the zone; raises nothing."""
    entry = zone[OUTER_KEY] if OUTER_KEY in zone else None
    if not isinstance(entry, dict) or "column" not in entry or "census" not in entry:
        return None
    column = entry["column"]
    census = entry["census"]
    counts = census["counts"] if isinstance(census, dict) and "counts" in census else None
    fixed = entry["fixed"] if "fixed" in entry else []
    if not isinstance(column, str) or not column or not isinstance(counts, list) or not isinstance(fixed, list):
        return None
    close = entry["close"] if "close" in entry else []
    if not isinstance(close, list):
        return None
    pairs: "list[list[int]]" = []
    for pair in counts:
        if (not isinstance(pair, list) or len(pair) != 2 or not all(isinstance(one, int) and not isinstance(one, bool)
                                                                   for one in pair) or pair[0] < 1 or pair[1] < 0):
            return None
        pairs += [[pair[0], pair[1]]]
    return column, pairs, [name for name in fixed if isinstance(name, str)], [name for name in close
                                                                               if isinstance(name, str)]


def nested_over(units: "list[str]", census: "list[list[int]]", fixed: "list[list[str]]",
                given: "list[str]", close: "list[list[str]] | None" = None) -> "list[str] | None":
    """The twin's patient column laid over its stays (`OUTER_KEY`): each twin patient holds whole stays, as many as
    ``census`` deals (`[[stays, patients], ...]`, scaled to the twin's stays by largest remainders where the counts
    differ), the stays of one patient sharing the cells of every column of ``fixed`` (each column's cells, a row a
    cell) where the twin's stays allow it; each patient takes one value of ``given`` (the description's twin's own
    patient numbers, made up, in the order they first stand), every row of its stays written with it. ``units``
    holds each row's stay as the twin writes it (a blank one a stay of its own row). Returns None where the twin holds
    fewer different patient numbers than the census deals patients (the patient column is then left as drawn). Deterministic:
    a fixed function of its arguments, no draw; raises nothing.

    THE STAYS DEALT TO PATIENTS. The patients' numbers of stays, largest
    first, each taken from the group of stays sharing one cell of every
    ``fixed`` column that holds the most stays not yet dealt (the first such
    group on a tie), its stays in the order of the numbers of ``close``
    (each column's cells; a stay's first row's number, the first column
    first, a stay holding none last) and then in the order they stand, so
    one patient's stays stand near each other in them; where no group holds
    enough, the patient takes the stays of the largest groups in turn.
    """
    first: "dict[str, int]" = {}
    order: "list[str]" = []
    keys_of: "list[str]" = []
    for row in range(len(units)):
        # ...a blank stay a stay of its own row, as `persons_of` reads it.
        unit_key = units[row] if _bare(units[row]) else "\x00" + f"{row}"
        keys_of += [unit_key]
        if unit_key not in first:
            first[unit_key] = row
            order += [unit_key]
    stays = len(order)
    wanted = [[pair[0], pair[1]] for pair in census if pair[1] > 0]
    total = sum([pair[0] * pair[1] for pair in wanted])
    if stays == 0 or total == 0:
        return None
    if total != stays:
        # ...scaled to the twin's stays: each size's patients by largest remainders of size x patients x stays / total,
        # the rest of the stays as patients of one stay each.
        shares = [pair[0] * pair[1] * stays for pair in wanted]
        held = [share // total for share in shares]
        left = stays - sum(held)
        remainders = [place for _rest, place in sorted((-(shares[place] % total), place) for place in range(len(wanted)))]
        for place in remainders:
            if left <= 0:
                break
            held[place] += 1
            left -= 1
        wanted = [[wanted[place][0], held[place] // wanted[place][0]] for place in range(len(wanted))]
        dealt = sum([pair[0] * pair[1] for pair in wanted])
        if dealt < stays:
            wanted = [[1, stays - dealt]] + wanted
    sizes: "list[int]" = []
    for _negative, size, patients in sorted((-pair[0], pair[0], pair[1]) for pair in wanted):
        sizes += [size for _patient in range(patients)]
    values: "list[str]" = []
    seen: "dict[str, bool]" = {}
    for cell in given:
        if _bare(cell) and cell not in seen:
            seen[cell] = True
            values += [cell]
    if len(values) < len(sizes):
        return None
    groups: "dict[tuple[str, ...], list[str]]" = {}
    keys: "list[tuple[str, ...]]" = []
    reading = len(fixed)
    while True:
        groups, keys = {}, []
        for stay in order:
            key = tuple(column[first[stay]] for column in fixed[:reading])
            if key not in groups:
                groups[key] = []
                keys += [key]
            groups[key] += [stay]
        # ...at most `EPISODE_GROUPS_MOST` groups: the last fixed columns let go first.
        if len(keys) <= EPISODE_GROUPS_MOST or reading == 0:
            break
        reading -= 1
    if close:
        place_of: "dict[str, int]" = {}
        for place, stay in enumerate(order):
            place_of[stay] = place
        for key in keys:
            placed: "list[tuple[tuple[float, ...], int, str]]" = []
            for stay in groups[key]:
                numbers: "list[float]" = []
                for column in close:
                    value = _number(column[first[stay]])
                    numbers += [value if value is not None and math.isfinite(value) else _INFINITY]
                placed += [(tuple(numbers), place_of[stay], stay)]
            groups[key] = [stay for _numbers, _place, stay in sorted(placed)]
    taken: "dict[tuple[str, ...], int]" = {}
    for key in keys:
        taken[key] = 0
    patient_of: "dict[str, int]" = {}
    patient = 0
    while patient < len(sizes) and sizes[patient] >= 2:
        need = sizes[patient]
        while need > 0:
            best: "tuple[str, ...] | None" = None
            for key in keys:
                left = len(groups[key]) - taken[key]
                if left >= need and (best is None or left > len(groups[best]) - taken[best]):
                    best = key
            if best is None:
                for key in keys:
                    left = len(groups[key]) - taken[key]
                    if left > 0 and (best is None or left > len(groups[best]) - taken[best]):
                        best = key
            if best is None:
                return None
            while need > 0 and taken[best] < len(groups[best]):
                patient_of[groups[best][taken[best]]] = patient
                taken[best] += 1
                need -= 1
        patient += 1
    # ...and each patient of one stay the next stay not yet dealt, in the order the stays stand: no column to agree.
    for stay in order:
        if stay not in patient_of:
            if patient >= len(sizes):
                return None
            patient_of[stay] = patient
            patient += 1
    if len(patient_of) != stays:
        return None
    return [values[patient_of[keys_of[row]]] for row in range(len(units))]


def size_scores(owners: "list[int]") -> "list[float]":
    """Each row's normal score of its person's number of rows (`owners` gives each row's person), mid-ranks over the
    rows as `normal_scores` reads a number: a fixed function of `owners`; raises nothing."""
    held: "dict[int, int]" = {}
    for owner in owners:
        held[owner] = (held[owner] if owner in held else 0) + 1
    return normal_scores(bytes(len(owners)), [float(held[owner]) for owner in owners])


def sizes_frame(owners: "list[int]") -> Frame:
    """The frame a fit and a draw read for the persons' numbers of rows (`SIZES_NAME`): each row's `size_scores`
    score, every row a number. A fixed function of `owners`."""
    return Frame(NUMBER, size_scores(owners), bytes(len(owners)), [])


def patients_first(encoded: "list[Encoded]") -> "list[Encoded]":
    """The columns held once a person, in their order, then every other column in its order (`PATIENTS_FIRST`)."""
    return ([column for column in encoded if _level_of_entry(column) == PATIENT]
            + [column for column in encoded if _level_of_entry(column) != PATIENT])


def reads_sizes(zone: "dict[str, object]") -> bool:
    """Whether a zone's fits read the persons' numbers of rows (`SIZES_KEY`, written by `fit_zone` where one does)."""
    return SIZES_KEY in zone and zone[SIZES_KEY] == 1


def fit_zone(encoded: "list[Encoded]", sample: int, rows: int, owners: "list[int] | None" = None,
             person: str = "", frames_out: "dict[str, Frame] | None" = None,
             kept: "KeptFits | None" = None, census_owners: "list[int] | None" = None) -> "dict[str, object]":
    """The relations zone: each encoded column, in order, fitted on the columns before it (`sample` rows read).

    ``census_owners`` (the outside review of release 40l, item 5), where
    given, is every row's person of the WHOLE table: the census of the
    persons' numbers of rows (`CENSUS_KEY`) is counted on it, never on the
    fit's sample of whole persons, which the twin's persons are set to
    before the draw; without it the census is the fit rows' (`owners`),
    the same where the fit reads every row.

    `owners` gives each fit row's person (None where every row is a
    person of its own; the fit rows hold each person's rows whole) and
    `person` names the person column: a column held once a person is
    fitted on each person's first row alone, on the columns before it
    that are held once a person too; a number varying by row splits its
    residual into a person's share and a row's; a sequence is fitted on
    nothing and read by the columns after it. Each number column's
    `positions` are emptied once its frame holds their scores (lane
    W5-302): `encoded` is the fit's own. `frames_out`, where given,
    gains every modelled column's frame on the fit's rows (the
    missing-values zone of lane IN-7 fits on them); the zone's bytes do
    not depend on it. ``kept`` (lane SPEED-2M), where given, holds the
    fits of the last description of this table and gains this one's: each
    statistic and model is taken from it where its key is held (the same
    value, for the key digests every input of it) and made otherwise, so
    the zone's bytes do not depend on it either.

    THE ORDER (lane STATS-C): the table's, but each count's observed time
    fitted just before its count (`exposures_first`), so a rate's count is
    fitted on the time it was counted over, and (lane STATS-F) each
    event's label written just after its time fitted just before it
    (`events_first`), so the time is fitted apart on the event's rows and
    the others'; the zone's columns stand in the order they are fitted,
    which is the order the twin draws them in.

    THE PERSONS FIRST (lane FIXE1): where `owners` names persons, the
    columns held once a person are fitted before every other column
    (`PATIENTS_FIRST`), and every fit is offered the persons' numbers of
    rows as a parent (`SIZES`, `SIZES_NAME`); the zone holds `SIZES_KEY`
    where a fit reads it, which the draw reads off the twin's own persons.
    """
    if PATIENTS_FIRST and owners is not None:
        encoded = patients_first(encoded)
    encoded = events_first(exposures_first(encoded))
    event_of = event_pairs(encoded)
    timed_events = event_times(encoded)
    first: "list[bool] | None" = None
    if owners is not None:
        seen: "dict[int, bool]" = {}
        first = []
        for owner in owners:
            first += [owner not in seen]
            seen[owner] = True
    frames: "dict[str, Frame]" = {}
    once: "set[str]" = set()
    columns: "list[object]" = []
    # Each parent's main block, made once as its frame is made (lane W5-302): a frame never changes once made, so
    # the block every later response screens is the one `_main_block` gives it, read once and not once a response.
    main_of: "dict[str, Block | None]" = {}
    # Each modelled column's key (lane SPEED-2M), made before its fit reads it: its frame is a fixed function of it.
    base = _fits_base(sample, owners) if kept is not None else ""
    keys: "dict[str, str]" = {}
    # THE PERSONS' NUMBERS OF ROWS (lane FIXE1): a parent of every column after it, read once a person by the columns
    # held once a person; never a column's own name.
    if SIZES and owners is not None and len(owners) == sample and SIZES_NAME not in [
            _text(column.entry["name"]) for column in encoded]:
        frames[SIZES_NAME] = fit_frame(NUMBER, size_scores(owners), bytes(len(owners)), [])
        main_of[SIZES_NAME] = _main_block(SIZES_NAME, frames[SIZES_NAME])
        once = once | {SIZES_NAME}
        keys[SIZES_NAME] = _key_of([base, "sizes"]) if kept is not None else ""
    for place, column in enumerate(encoded):
        # ...the column reached, at a terminal alone (lane ASKFIX, lane PUBDATA's D19: hours with nothing shown).
        progress.fitted(place + 1, len(encoded))
        entry = column.entry
        name = _text(entry["name"])
        level = _text(entry["level"]) if "level" in entry else ROW
        own = _column_key(base, column) if kept is not None else ""
        keys[name] = own
        if level == SEQUENCE:
            frames[name] = fit_frame(NUMBER, normal_scores(column.states, _numbers_of(column.positions)), column.states,
                                     [])
            main_of[name] = _main_block(name, frames[name])
            column.positions = []
            columns += [entry]
            continue
        held_once = level == PATIENT and first is not None
        candidates: "list[Block]" = []
        for parent in frames:
            if held_once and parent not in once:
                continue
            block = main_of[parent]
            if block is not None:
                candidates += [block]
        fitted = [row for row in range(sample) if first is None or not held_once or first[row]]
        # ...each target's key: its column's, which fit it is, and whether its rows are each person's first alone.
        held_word = "once" if held_once else "rows"
        kept_keys = keys if kept is not None else None
        if _text(entry["kind"]) == NUMBER:
            states = column.states
            # ...its places read back while it is fitted (lane WIDE-3: held compactly until its turn).
            positions = _numbers_of(column.positions)
            presence = Target(LABEL, [], fitted, states, STATES)
            entry["presence"] = (fit_label(presence, candidates, frames, sample, kept,
                                           _key_of(["presence", held_word, own]), kept_keys)
                                 if len([row for row in fitted if states[row] != PRESENT]) >= MIN_ROWS else None)
            keep = [False for _row in range(sample)]
            for row in fitted:
                keep[row] = True
            masked = [states[row] if keep[row] else EMPTY for row in range(sample)]
            middle = (hazard_scores(masked, positions) if name in timed_events
                      else normal_scores(masked, positions, (PRESENT,)))
            present = [row for row in fitted if states[row] == PRESENT]
            strata = _strata(name, event_of, frames, encoded, present, held_once or owners is not None)
            if strata is None:
                value = Target(NUMBER, [middle[row] for row in present], present, [], 0,
                               ordinal=_whole_from_nought(positions, present))
                # ...its key names the scale its response is read on (the outside review of release 37, item 8): an
                # event's time is fitted on hazard scores, and a round that holds or lets go the event label beside it
                # changes the scale while the column stays the same, so a fit kept under the other scale is never taken.
                scale = ["hazard"] if name in timed_events else []
                entry["value"] = fit_number(value, candidates, frames, sample, None if held_once else owners, kept,
                                            _key_of(["value", held_word] + scale + [own]), kept_keys)
                # ...a count of few values drawn by its own log-linear model (`COUNT_DRAWS`).
                if COUNT_DRAWS and not held_once and owners is None and name not in timed_events:
                    counted = _count_model(column, _dict(entry["value"]), frames, fitted, present, sample, positions)
                    if counted is not None:
                        _dict(entry["value"])["count"] = counted
            else:
                label_name, others, kinds = strata
                offered = [block for block in candidates if block.parent != label_name]
                # ...each kind of rows taking the parents a fit on every row chooses (`STRATA_POOLED_PARENTS`).
                forced: "tuple[Block, ...]" = ()
                products: "tuple[Block, ...]" = ()
                if STRATA_POOLED_PARENTS:
                    pooled = fit_number(Target(NUMBER, [middle[row] for row in present], present, [], 0), candidates,
                                        frames, sample, None, kept,
                                        _key_of(["value", held_word, "hazard", own, "pooled", label_name]), kept_keys)
                    # ...and the parents of the event's label's own model: what moves an event's chance moves its
                    # timing too, and a confounded parent left out of the time (a treatment given to the older) reads
                    # through the others (lane STATS-F, K-RU-01 on the methods table's exit).
                    label_model: "dict[str, object]" = {}
                    for each in typing.cast("list[dict[str, object]]", columns):
                        if _text(each["name"]) == label_name and "value" in each and isinstance(each["value"], dict):
                            label_model = _dict(each["value"])
                            break
                    named = _parents_of(label_model) + [parent for parent in _parents_of(pooled)
                                                        if parent not in _parents_of(label_model)]
                    forced_blocks: "list[Block]" = []
                    for parent in named:
                        if parent != label_name and parent in main_of:
                            forced_block = main_of[parent]
                            if forced_block is not None:
                                forced_blocks += [forced_block]
                    forced = tuple(forced_blocks)
                    # ...and the products the event's label's own model holds (`STRATA_LABEL_PRODUCTS`, lane STATS-G).
                    if STRATA_LABEL_PRODUCTS:
                        products = _label_products(label_model, label_name, main_of, frames)
                entry["value"] = fit_number(Target(NUMBER, [middle[row] for row in others], others, [], 0), offered,
                                            frames, sample, None, kept,
                                            _key_of(["value", held_word, "hazard", own, "others of", label_name]), kept_keys,
                                            forced, products)
                if len(kinds) == 1:
                    code, events = kinds[0]
                    entry["value_event"] = {"column": label_name, "code": code,
                                            "model": fit_number(Target(NUMBER, [middle[row] for row in events], events,
                                                                       [], 0), offered, frames, sample, None, kept,
                                                                _key_of(["value", held_word, "hazard", own, "event of",
                                                                         label_name]), kept_keys, forced, products)}
                else:
                    # ...a status's every event level its own model (`EVENT_STATUSES`).
                    entry["value_events"] = {"column": label_name, "models": [
                        {"code": code, "model": fit_number(Target(NUMBER, [middle[row] for row in events], events, [], 0),
                                                           offered, frames, sample, None, kept,
                                                           _key_of(["value", held_word, "hazard", own, "event of",
                                                                    label_name, f"{code}"]), kept_keys, forced, products)}
                        for code, events in kinds]}
            frames[name] = fit_frame(NUMBER, normal_scores(states, positions), states, [])
            # ...and the column's numbers let go once its frame holds their scores (lane W5-302): nothing reads them
            # again, and a wide table held them all through its whole fit (8 bytes a row and a float each).
            column.positions = []
            del positions
        else:
            levels = len(_list(entry["levels"])) + (1 if _int(entry["rest"]) > 0 else 0)
            target = Target(LABEL, [], fitted, column.codes, levels)
            entry["value"] = fit_label(target, candidates, frames, sample, kept, _key_of(["label", held_word, own]),
                                       kept_keys)
            # ...and how often a person's rows repeat a level of the person's earlier rows (lane FIXH1, `REPEATS`).
            if REPEATS and owners is not None and not held_once:
                repeated = repeat_share(column.codes, owners, fitted)
                if repeated is not None:
                    entry[REPEAT_KEY] = repeated
            frames[name] = fit_frame(LABEL, [], [], column.codes)
        main_of[name] = _main_block(name, frames[name])
        if held_once:
            once = once | set([name])
        columns += [entry]
    if frames_out is not None:
        for name in frames:
            if name != SIZES_NAME:
                frames_out[name] = frames[name]
    zone: "dict[str, object]" = {"version": ZONE_VERSION, "rows": rows, "sample_rows": sample, "person": person,
                                 "columns": columns}
    # ...named only where a fit reads it (lane FIXE1), so every other zone keeps its bytes; and then each column the
    # description publishes over its persons marked so, which the draw deals person by person (`Dealing.apart`).
    if SIZES_NAME in _last_reads(columns):
        zone[SIZES_KEY] = 1
        for column in encoded:
            if column.fixed:
                column.entry[DEALT] = DEALT_SIZES if column.sized else DEALT_PERSONS
        # ...the WHOLE table's census where the command hands it (the outside review of release 40l, item 5: a census
        # of the sampled persons alone, read at even shares over all of them, set a 329,960-row table's persons of 20,
        # 40 and 300,000 rows to 319, 320 and 340).
        if census_owners is not None:
            zone[CENSUS_KEY] = census_of(census_owners)
        elif owners is not None:
            zone[CENSUS_KEY] = census_of(owners)
    return zone


def census_of(owners: "list[int]") -> "dict[str, object]":
    """How many persons hold each number of rows among the rows ``owners`` names (`CENSUS_KEY`; the whole table's
    where the command hands them, `fit_zone`'s ``census_owners``): `{"counts": [[rows, persons], ...]}`, rows
    ascending, the form the trajectories zone keeps. Counts only; a fixed function of ``owners``."""
    held: "dict[int, int]" = {}
    for owner in owners:
        held[owner] = (held[owner] if owner in held else 0) + 1
    sizes: "dict[int, int]" = {}
    for owner in held:
        size = held[owner]
        sizes[size] = (sizes[size] if size in sizes else 0) + 1
    return {"counts": [[size, sizes[size]] for size in sorted(sizes)]}


# -- the twin drawn from the zone -------------------------------------------------------------------


def _uniform(word: int) -> float:
    """A share strictly between nought and one from a 64-bit word (its top 53 bits and a half)."""
    return ((word >> 11) + 0.5) / _TWO_53


# A RESIDUAL'S TAILS (lane STATS-E). A residual is drawn by its shape's `RESIDUAL_POINTS` quantiles, read between the
# two around its share; past the outer two (the shares under 1/82 and over 81/82) it was held at them, so no residual
# fell further out than 2.25 of the fit's spreads: drawn from a normal's shape its variance was 0.966 of the fit's.
# Every drawn number then stood a little nearer its predictor than the real ones do, and every relation the zone
# carries read a little strong once a large table's errors were small: on the methods table at 250,000 rows the two
# pressures' standard deviation of differences 6.17 against 6.24 (error 0.009) on both twins, at 100,000 6.21 and 6.20
# against 6.26 (0.014). A residual is now read between its two points on the normal's scale (the normal quantiles of
# the points' shares, `_SHAPE_SCORES`), and past the outer points it goes on as the normal's quantiles go on, so a
# normal's shape is drawn as the normal itself; read between the points by the share it was 1.0095 of the variance.
_SHAPE_SCORES: "dict[int, list[float]]" = {}


def _shape_scores(points: int) -> "list[float]":
    """The normal quantiles of a shape's shares (k + 1/2) / `points`, made once a length."""
    if points not in _SHAPE_SCORES:
        _SHAPE_SCORES[points] = [chain_walk.normal_score((2 * k + 1) / (2 * points)) for k in range(points)]
    return _SHAPE_SCORES[points]


def _residual(shape: "list[float]", share: float) -> float:
    points = len(shape)
    scores = _shape_scores(points)
    score = chain_walk.normal_score(share)
    at = share * points - 0.5
    if at <= 0.0:
        return shape[0] + score - scores[0]
    if at >= points - 1:
        return shape[points - 1] + score - scores[points - 1]
    low = min(int(at), points - 2)
    span = scores[low + 1] - scores[low]
    part = min(1.0, max(0.0, (score - scores[low]) / span))
    return shape[low] + part * (shape[low + 1] - shape[low])


def _grid_value(grid: "list[float]", share: float) -> float:
    at = share * (GRID - 1)
    low = int(at)
    if low >= GRID - 1:
        return grid[GRID - 1]
    return grid[low] + (at - low) * (grid[low + 1] - grid[low])


# A COLUMN OF WHOLE NUMBERS STAYS WHOLE (lane FIXI1; the perioperative record's stays). A number is drawn from its
# quantile function by reading between two of its points (`_grid_value`), so where the points stand more than one apart
# -- a stay's long tail, 30 days and more -- the draw fell between two whole numbers and was written at the column's
# decimals: a stay the source writes `34.0` on every row came back `34.6` on 54 per cent of the twin's stays of 30 days
# or more (5.7 per cent of all), so code that counts days or reads a stay against its dates met numbers the real column
# never holds, and a stored stay could not be placed on its dates. A number entry whose every number is whole says so
# (`WHOLE`, `encode_number`), and its drawn numbers are rounded to the nearest whole one before they are written (a
# censoring atom first keeps its spelling). Off, or an entry written before it, as release 40l.
WHOLE_KEPT = True
WHOLE = "whole"
# A FILLER NUMBER IS KEPT AS IT IS WRITTEN (lane FIXI1), as the keyed zone keeps it (`inside_keyed.FILLERS_KEPT`, its
# account of the defect): a number written as `parsing.filler_figures` reads it and standing at least `FILLER_IQRS`
# interquartile ranges past the quartiles of the column's other numbers, and past all of them, is a filler -- out of
# the quantile function, its rows present, and written as its own spelling on its share of the present rows, rows
# taken by a hash of their places (no draw: a filler says nothing of the row's number) where at least
# `FILLER_ROWS_LEAST` rows hold it, numbers drawn on its rows otherwise. A filler at the column's end that rows enough
# hold to be a spike stays a spike, written on the rows the presence model draws, as before. Off, as release 40l.
FILLERS_KEPT = True
FILLER_IQRS = 20.0
FILLER_ROWS_LEAST = 11
FILL = "fill"


def _fillers_of(shaped: "dict[str, int]", ordered: "list[float]") -> "tuple[list[list[object]], set[float]]":
    """The fillers among `shaped` (spellings `parsing.filler_figures` reads, with their counts) of a number column whose
    every number is `ordered` (sorted): the kept ones as `[spelling, count]` (at least `FILLER_ROWS_LEAST` rows, in
    the order of their numbers) and the numbers of all of them. A filler stands at least `FILLER_IQRS` interquartile
    ranges past the quartiles of the column's other numbers (four or more) and past every one of them; one at the
    column's end that would be a spike (`SPIKE_SHARE`) is left a number. A fixed function of its inputs."""
    if not FILLERS_KEPT or not shaped:
        return [], set()
    values: "dict[str, float]" = {}
    for cell in sorted(shaped):
        value = _number(cell)
        if value is not None:
            values[cell] = value
    shaped_values: "set[float]" = set()
    for cell in sorted(values):
        shaped_values = shaped_values | {values[cell]}
    others = [place for place in ordered if place not in shaped_values]
    if len(others) < 4:
        return [], set()
    lower = others[len(others) // 4]
    upper = others[(3 * len(others)) // 4]
    reach = FILLER_IQRS * max(upper - lower, 0.0)
    low_end, high_end = ordered[0], ordered[len(ordered) - 1]
    held_at: "dict[float, int]" = {}
    for cell in sorted(values):
        held_at[values[cell]] = (held_at[values[cell]] if values[cell] in held_at else 0) + shaped[cell]
    filled: "set[float]" = set()
    for cell in sorted(values):
        value = values[cell]
        if not ((value > upper + reach and value > others[len(others) - 1])
                or (value < lower - reach and value < others[0])):
            continue
        if (value == low_end or value == high_end) and held_at[value] >= MIN_ROWS \
                and held_at[value] >= SPIKE_SHARE * len(ordered):
            continue
        filled = filled | {value}
    kept: "list[list[object]]" = []
    for _value, cell in sorted((values[cell], cell) for cell in values):
        if values[cell] in filled and shaped[cell] >= FILLER_ROWS_LEAST:
            kept += [[cell, shaped[cell]]]
    return kept, filled


def _fills_written(entry: "dict[str, object]", cells: "list[str | None]", positions: "list[float]",
                   present: "list[int]", counted: int, salt: int) -> None:
    """Each kept filler of a number entry (`FILL`) written as its spelling on its share of the drawn present rows (its
    count over `counted`, the present rows the record counted), rows taken in the order of a hash of their places and
    `salt` (`_mix`: no draw), its place its number. In place.

    UNDER A TOP CODE (the outside review of release 40m, item 11): a column the description top-codes (an age's 90,
    the entry's `top`) writes no value past its mark, a filler included -- the description read `7777` in an age
    column as 90 -- so a filler past the mark is written as the mark, in the column's own decimals and wrapper (what
    `draw_number` writes for any value past it), its place the mark."""
    if not FILLERS_KEPT or FILL not in entry or not present or counted <= 0:
        return
    fills = [(_text(_list(pair)[0]), _int(_list(pair)[1])) for pair in _list(entry[FILL])]
    taken = [row for _key, row in sorted((_mix(row ^ salt), row) for row in present)]
    top = _int(_get(entry, "top"))
    at = 0
    for spelling, count in fills:
        wanted = (count * len(present) + counted // 2) // counted
        value = _number(spelling)
        if top > 0 and value is not None and value > top - 1:
            worn = _list(entry["wrapper"]) if "wrapper" in entry else ["", ""]
            spelling = _text(worn[0]) + _written(float(top), _int(_get(entry, "decimals")), top,
                                                 _exponent_of(entry)) + _text(worn[1])
            value = float(top)
        for row in taken[at:at + wanted]:
            cells[row] = spelling
            positions[row] = value if value is not None else positions[row]
        at += wanted


def _kept_whole(entry: "dict[str, object]", place: float) -> float:
    """A drawn number on its column's whole numbers where its entry holds only whole ones (`WHOLE_KEPT`), else as
    drawn."""
    if WHOLE_KEPT and WHOLE in entry and entry[WHOLE] is True:
        return float(int(place + 0.5)) if place >= 0.0 else -float(int(0.5 - place))
    return place


def _written(value: float, places: int, top: int, form: "list[object] | None" = None) -> str:
    """A drawn number as the column writes it: its decimals (or its exponent's form), and above 89 the top code where one stands."""
    if top > 0 and value > top - 1:
        value = float(top)
    text = _with_exponent(value, form) if form is not None else f"{value:.{places}f}"
    if _starts(text, "-") and _number(text) == 0.0:
        text = text[1:]
    return text


def _exponent_of(entry: "dict[str, object]") -> "list[object] | None":
    """A number entry's exponent form (`encode_number`), checked, or None where the column writes fixed point."""
    found = entry["exponent"] if "exponent" in entry else None
    if found is None:
        return None
    form = _list(found)
    if (len(form) != 4 or not isinstance(form[0], int) or isinstance(form[0], bool) or form[1] not in ("e", "E")
            or not isinstance(form[2], bool) or not isinstance(form[3], int) or isinstance(form[3], bool)):
        raise RelationsError("The inside record's relations zone writes a number's exponent another way; describe the "
                             "table again.")
    return form


def _with_exponent(value: float, form: "list[object]") -> str:
    """A number in a column's exponent form: `1.234e-6` for its mantissa's three places, mark `e`, no plus, one figure."""
    places = _int(form[0])
    mark = _text(form[1])
    plus = form[2] is True
    width = _int(form[3])
    text = f"{value:.{places}e}"
    at = len(text) - 1
    while at > 0 and text[at] != "e":
        at -= 1
    power = int(text[at + 1:])
    figures = f"{abs(power)}"
    if len(figures) < width:
        figures = "0" * (width - len(figures)) + figures
    sign = "-" if power < 0 else ("+" if plus else "")
    return f"{text[:at]}{mark}{sign}{figures}"


def _censored_age(text: str, top: int) -> str:
    """A censoring spelling of a top-coded age column as the twin writes it (Safe Harbor binds the twin).

    One that names only ages past the top category (`>95`, `>=97`, `> 120`)
    is written as that category in the column's censored form, `>89`, as
    the description writes it; every other one stands (`>89`, `>=90` are
    the category itself, `<95` names no age past it).
    """
    for mark, last in ((">=", top), (">", top - 1)):
        if _starts(text, mark):
            value = _number(text[len(mark):])
            return f">{top - 1}" if value is not None and value > last else text
    return text


def _aged(text: str, places: int, top: int) -> str:
    """A drawn atom's or spike's cell under the column's top code: a number above 89 written as the top code, a censoring
    spelling past the top category written as it (`_censored_age`); every cell as it stands where no top code does."""
    if top <= 0:
        return text
    value = _number(text)
    if value is not None:
        return _written(value, places, top) if value > top - 1 else text
    return _censored_age(text, top) if _atom(text) is not None else text


# THE DRAW'S BLOCK OF ROWS (lane IN-8, plan P4-D502): a term's values and a
# predictor are made for this many rows at a time, from the parents' frames
# read back a block at a time (`frame_rows`), so what a column's draw holds
# beside its own cells is one block of its terms, not the table. Each row's
# arithmetic is the same in the same order, so the twin is the same bytes
# whatever the block (a gate case draws one twin with blocks of 7 rows).
DRAW_BLOCK = 65_536


def _block_frames(frames: "dict[str, Frame]", terms: "list[object]", start: int, stop: int) -> "dict[str, Frame]":
    """The frames the terms read, rows `start` to `stop`, as lists; RelationsError where a term reads no frame."""
    out: "dict[str, Frame]" = {}
    for term in terms:
        for name in _names_in(term):
            if name not in frames:
                raise RelationsError("The inside record's relations zone names a parent it does not model.")
            if name not in out:
                out[name] = frame_rows(frames[name], start, stop)
    return out


# A COLUMN'S DRAW WORDS (lane W5-2M): each column draws its `2 n` or `3 n` words at once; held as a list they
# were whole numbers of the interpreter's own and a pointer each, about 44 bytes a word (about 260 MB for one
# number column of 2,000,000 rows of several rows a person), and `draw_columns` now holds them as eight bytes
# each, little-endian, in one bytearray. Every reader takes a word through `_word`, which reads either form
# as the number drawn.
def _word(words: "list[int] | bytearray", at: int) -> int:
    """The ``at``-th word of a column's draw, held as a list or as eight bytes a word."""
    if isinstance(words, bytearray):
        place = 8 * at
        return (words[place] | (words[place + 1] << 8) | (words[place + 2] << 16) | (words[place + 3] << 24)
                | (words[place + 4] << 32) | (words[place + 5] << 40) | (words[place + 6] << 48)
                | (words[place + 7] << 56))
    return words[at]


def _word_count(words: "list[int] | bytearray") -> int:
    """How many words a column's draw holds."""
    return len(words) // 8 if isinstance(words, bytearray) else len(words)


def _draw_label(model: "dict[str, object]", frames: "dict[str, Frame]", rows: int, words: "list[int] | bytearray",
                levels: int, residuals: "list[float] | None" = None) -> "list[int]":
    """Each row's level by its fitted log odds; `residuals`, where given, gains each row's place inside its level's share (0 to 1)."""
    terms = _list(_get(model, "terms"))
    coefficients = _list(_get(model, "coefficients"))
    _block_frames(frames, terms, 0, 0)
    block = max(1, DRAW_BLOCK)
    codes: "list[int]" = []
    for start in range(0, rows, block):
        stop = min(rows, start + block)
        held = _block_frames(frames, terms, start, stop)
        columns = [term_values(term, held, stop - start) for term in terms]
        etas: "list[list[float]]" = [[0.0 for _row in range(stop - start)]]
        for level in range(1, levels):
            etas += [_predictor(columns, _floats(coefficients[level]), stop - start)]
        del columns
        for at in range(stop - start):
            top = max([etas[level][at] for level in range(levels)])
            lifted = [chain_walk.exponential(max(-700.0, etas[level][at] - top)) for level in range(levels)]
            total = math.fsum(lifted)
            share = _uniform(_word(words, start + at)) * total
            running = 0.0
            code = levels - 1
            for level in range(levels):
                running += lifted[level]
                if share < running:
                    code = level
                    break
            codes += [code]
            if residuals is not None:
                width = lifted[code]
                inside = (share - (running - width)) / width if width > 0.0 else 0.5
                residuals += [min(1.0 - 1e-12, max(0.0, inside))]
    return codes


def _etas(model: "dict[str, object]", frames: "dict[str, Frame]", rows: int, levels: int) -> "list[list[float]]":
    """Each level's fitted log odds against the first on every row (the first level's are nought).

    Made `DRAW_BLOCK` rows at a time from the parents' frames read back a
    block at a time (lane IN-8): each row's arithmetic is the same in the
    same order, so the log odds are the same whatever the block.
    """
    terms = _list(_get(model, "terms"))
    coefficients = _list(_get(model, "coefficients"))
    _block_frames(frames, terms, 0, 0)
    block = max(1, DRAW_BLOCK)
    etas: "list[list[float]]" = [[0.0 for _row in range(rows)]]
    for _level in range(1, levels):
        etas += [[]]
    for start in range(0, rows, block):
        stop = min(rows, start + block)
        held = _block_frames(frames, terms, start, stop)
        columns = [term_values(term, held, stop - start) for term in terms]
        for level in range(1, levels):
            etas[level] += _predictor(columns, _floats(coefficients[level]), stop - start)
        del columns
    return etas


def _codes_of(etas: "list[list[float]]", rows: int, words: "list[int] | bytearray") -> "list[int]":
    """Each row's level drawn by its log odds (`etas`) from its own word."""
    levels = len(etas)
    codes: "list[int]" = []
    for row in range(rows):
        top = max([etas[level][row] for level in range(levels)])
        lifted = [chain_walk.exponential(max(-700.0, etas[level][row] - top)) for level in range(levels)]
        total = math.fsum(lifted)
        share = _uniform(_word(words, row)) * total
        running = 0.0
        code = levels - 1
        for level in range(levels):
            running += lifted[level]
            if share < running:
                code = level
                break
        codes += [code]
    return codes


def _scores_drawn(model: "dict[str, object]", frames: "dict[str, Frame]", rows: int, present: "list[int]",
                  words: "list[int] | bytearray", owners: "list[int] | None" = None,
                  person_words: "list[int] | bytearray | None" = None, word_at: int = 0,
                  person_at: int = 0) -> "list[float]":
    """Each present row's drawn score: its fitted predictor and a residual, a person's share added where one was fitted.

    `present` is in rising order; the predictor is made a block of rows at a
    time. A row's residual word is `words[word_at + row]` and a person's
    share's `person_words[person_at + first row]`: the column's one list of
    words is read in place, never copied into slices (lane IN-8).
    """
    terms = _list(_get(model, "terms"))
    beta = _floats(_get(model, "coefficients"))
    spread = _float(_get(model, "spread"))
    shape = _floats(_get(model, "residuals"))
    # A few-valued count draws its rows' order by its own log-linear model (`COUNT_DRAWS`).
    count_beta: "list[float] | None" = None
    count_shape, count_least = 0.0, 0.0
    if "count" in model and not ("person_spread" in model and owners is not None):
        counted_model = _dict(model["count"])
        count_beta = _floats(_get(counted_model, "coefficients"))
        count_shape = _float(_get(counted_model, "shape"))
        count_least = _float(_get(counted_model, "least"))
        if len(count_beta) != len(terms):
            raise RelationsError("The inside record's relations zone holds a count's model another way; describe the "
                                 "table again.")
    _block_frames(frames, terms, 0, 0)
    block = max(1, DRAW_BLOCK)
    split = "person_spread" in model and owners is not None and person_words is not None
    between, scale = 0.0, 0.0
    if split:
        between = _float(model["person_spread"])
        within = _float(_get(model, "row_spread"))
        scale = within / spread if spread > 0.0 else 0.0
    out: "list[float]" = []
    at = 0
    for start in range(0, rows, block):
        stop = min(rows, start + block)
        end = at
        while end < len(present) and present[end] < stop:
            end += 1
        if end == at:
            continue
        held = _block_frames(frames, terms, start, stop)
        columns = [term_values(term, held, stop - start) for term in terms]
        eta = _predictor(columns, beta, stop - start)
        counted = _predictor(columns, count_beta, stop - start) if count_beta is not None else []
        del columns
        if split and owners is not None and person_words is not None:
            out += [eta[row - start] + between * chain_walk.normal_score(_uniform(_word(person_words, person_at + owners[row])))
                    + scale * spread * _residual(shape, _uniform(_word(words, word_at + row))) for row in present[at:end]]
        elif count_beta is not None:
            out += [_count_drawn(chain_walk.exponential(min(_ETA_CAP, counted[row - start])), count_shape, count_least,
                                 _uniform(_word(words, word_at + row)))
                    + 0.5 * _uniform(_mix(_word(words, word_at + row))) for row in present[at:end]]
        else:
            out += [eta[row - start] + spread * _residual(shape, _uniform(_word(words, word_at + row))) for row in present[at:end]]
        at = end
    return out


def _value_scores(entry: "dict[str, object]", frames: "dict[str, Frame]", rows: int, present: "list[int]",
                  words: "list[int] | bytearray", owners: "list[int] | None" = None,
                  person_words: "list[int] | bytearray | None" = None, word_at: int = 0,
                  person_at: int = 0) -> "list[float]":
    """Each present row's drawn score (`_scores_drawn`), an event's time's rows read by the model of their kind
    (`EVENT_STRATA`: `entry["value_event"]` on the rows drawn the event, `entry["value"]` on the others); in the order of
    ``present``. Each row's residual word is the one `_scores_drawn` reads for it either way."""
    stratum = entry["value_event"] if "value_event" in entry else None
    statuses = entry["value_events"] if "value_events" in entry else None
    if not isinstance(stratum, dict) and not isinstance(statuses, dict):
        return _scores_drawn(_dict(_get(entry, "value")), frames, rows, present, words, owners, person_words, word_at,
                             person_at)
    # ...a status's every event level by its own model (`EVENT_STATUSES`), a two-level label's event by its one.
    held = _dict(stratum) if isinstance(stratum, dict) else _dict(statuses)
    label_name = _text(_get(held, "column"))
    if label_name not in frames:
        raise RelationsError("The inside record's relations zone draws an event's time before its event; describe the "
                             "table again.")
    models_of: "list[tuple[int, dict[str, object]]]" = (
        [(_int(_get(held, "code")), _dict(_get(held, "model")))] if isinstance(stratum, dict)
        else [(_int(_get(_dict(each), "code")), _dict(_get(_dict(each), "model"))) for each in _list(_get(held, "models"))])
    wanted = [code for code, _model in models_of]
    # ...read through `frame_rows`: a drawn column's frame is held compactly, its codes not a list.
    codes = frame_rows(frames[label_name], 0, rows).codes
    others = [row for row in present if not (row < len(codes) and codes[row] in wanted)]
    parts: "list[tuple[dict[str, object], list[int]]]" = [(_dict(_get(entry, "value")), others)]
    for code, model in models_of:
        parts += [(model, [row for row in present if row < len(codes) and codes[row] == code])]
    scored: "dict[int, float]" = {}
    for model, rows_of in parts:
        drawn = _scores_drawn(model, frames, rows, rows_of, words, owners, person_words, word_at, person_at)
        for at in range(len(rows_of)):
            scored[rows_of[at]] = drawn[at]
    return [scored[row] for row in present]


@dataclasses.dataclass
class Drawn:
    """One modelled column of the twin: its cells (None where a cell is filled from the description's twin) and its frame."""

    cells: "list[str | None]"
    frame: Frame


def _owners(persons: "Persons | None", rows: int) -> "list[int]":
    """Each row's person's first row (each row its own where no person column repeats)."""
    if persons is None:
        return [row for row in range(rows)]
    first_of: "dict[int, int]" = {}
    for row in range(rows):
        if persons.first[row]:
            first_of[persons.person[row]] = row
    return [first_of[persons.person[row]] for row in range(rows)]


def draw_sequence(persons: "Persons | None", rows: int) -> Drawn:
    """A sequence column: each row's place among its person's rows, in row order (1, 2, 3...)."""
    places = [float(persons.sequence[row]) if persons is not None else 1.0 for row in range(rows)]
    states = [PRESENT for _row in range(rows)]
    cells: "list[str | None]" = [f"{int(place)}" for place in places]
    return Drawn(cells, Frame(NUMBER, normal_scores(states, places), states, []))


def draw_number(entry: "dict[str, object]", frames: "dict[str, Frame]", rows: int, words: "list[int] | bytearray",
                owners: "list[int] | None" = None, persons_of_rows: "list[int] | None" = None) -> Drawn:
    """A number column: its presence states (spikes among them), then its present rows' scores, mapped by rank onto its grid.

    `owners` (each row's person's first row) draws a column held once a
    person: each person's first row is drawn and its cell written on every
    row of the person.
    """
    presence = entry["presence"] if "presence" in entry else None
    counts = [_int(each) for each in _list(_get(entry, "states"))]
    if len(counts) != STATES:
        raise RelationsError("The inside record's relations zone counts a number's states another way; describe the table again.")
    if isinstance(presence, dict):
        states = _draw_label(_dict(presence), frames, rows, words, STATES)
    else:
        total = max(1, sum(counts))
        states = []
        for row in range(rows):
            share = _uniform(_word(words, row)) * total
            running = 0
            state = PRESENT
            for each in range(STATES):
                running += counts[each]
                if share < running:
                    state = each
                    break
            states += [state]
    if owners is not None:
        states = [states[owners[row]] for row in range(rows)]
    spikes = _list(_get(entry, "spikes"))
    if len(spikes) != 2:
        raise RelationsError("The inside record's relations zone holds a number's spikes another way; describe the table again.")
    present = [row for row in range(rows) if states[row] == PRESENT and (owners is None or owners[row] == row)]
    drawn = _value_scores(entry, frames, rows, present, words,
                          persons_of_rows, words if _word_count(words) >= 3 * rows else None, rows, 2 * rows)
    order = sorted((drawn[k], present[k]) for k in range(len(present)))
    # What is dead is let go at once (lane IN-8): the scores and rows once in order, the order once mapped.
    del drawn, present
    grid = _floats(_get(entry, "grid"))
    places = _int(_get(entry, "decimals"))
    top = _int(_get(entry, "top"))
    form = _exponent_of(entry)
    atoms: "dict[float, str]" = {}
    for pair in _list(_get(entry, "atoms")):
        atoms[_float(_list(pair)[0])] = _text(_list(pair)[1])
    # A number written inside a wrapper is written back inside it (lane IN-7); a column without one keeps its bytes.
    worn = _list(entry["wrapper"]) if "wrapper" in entry else ["", ""]
    prefix, suffix = _text(worn[0]), _text(worn[1])
    cells: "list[str | None]" = [None for _row in range(rows)]
    positions = [0.0 for _row in range(rows)]
    count = len(order)
    for rank in range(count):
        row = order[rank][1]
        place = _grid_value(grid, (rank + 0.5) / count)
        if place in atoms:
            # A censoring atom keeps its spelling, under the age rule where the column is top-coded (`>95` is `>89`).
            cells[row] = _aged(atoms[place], places, top)
            positions[row] = place
            continue
        place = _kept_whole(entry, place)
        text = _written(place, places, top, form)
        cells[row] = prefix + text + suffix if prefix or suffix else text
        value = _number(text)
        positions[row] = value if value is not None else place
    # ...and its fillers (`FILLERS_KEPT`) on their share of those rows, as the source spells them.
    if FILLERS_KEPT and FILL in entry:
        _fills_written(entry, cells, positions, [order[rank][1] for rank in range(count)], counts[PRESENT],
                       _mix(_int(_get(entry, "place"))))
    del order
    for row in range(rows):
        if states[row] == EMPTY:
            cells[row] = ""
        elif states[row] in (LOW, HIGH):
            spike = spikes[0] if states[row] == LOW else spikes[1]
            # A spike the zone does not hold (its count nought, its odds e ** -35) writes its grid's end.
            end = grid[0] if states[row] == LOW else grid[GRID - 1]
            place = _float(_list(spike)[0]) if isinstance(spike, list) else end
            positions[row] = place
            spelled = (_text(_list(spike)[1]) if isinstance(spike, list)
                       else prefix + _written(end, places, top, form) + suffix)
            # ...a number above 89 written as the top code, a censoring spelling past the top category as it, and a
            # number inside the column's wrapper capped inside it (lane IN-7).
            inner = wrapped(spelled) if prefix or suffix else None
            if inner is not None:
                cells[row] = inner[0] + _aged(inner[1], places, top) + inner[2]
            else:
                cells[row] = _aged(spelled, places, top)
    if owners is not None:
        cells = [cells[owners[row]] for row in range(rows)]
        positions = [positions[owners[row]] for row in range(rows)]
    return Drawn(cells, Frame(NUMBER, normal_scores(states, positions), states, []))


# A LABEL THE DESCRIPTION PUBLISHES NOTHING OF, SETTLED ON THE RECORD'S OWN COUNTS (lane STATREV-1). Such a column
# (`draw_columns`' spill: the patient layer empties the block of a column repeated within persons) was drawn row by
# row from its fitted log odds and kept whatever counts the draw gave, so its counts were off by the draw's noise and by
# every way the twin's parents stand apart from the real ones: on the public diabetes table the diabetes medicine flag
# read 'Yes' on 77,178 to 77,483 stays of five twins against 78,363 real, the medicine change 46,162 to 46,578 against
# 47,011. The record holds each modelled level's real count over the rows the fit read (`encode_label`) and the rest's,
# so the drawn codes are settled on them (`_settled`: the fewest rows moved, each moved where the fitted odds of the
# under-filled levels stand highest), a person's first row alone for a column held once a person. With `SPILL_SETTLED`
# off the draw's own counts stand, as before.
SPILL_SETTLED = True
# ...NEVER MOVING A ROW ITS PARENTS ALL BUT DECIDE (lane STATREV-2). Settled with no floor, the flag 'Yes' was written
# on stays the twin gave no diabetes medicine -- a rule every real stay but two keeps ('No' exactly where no medicine
# is given) broken on 809 to 923 stays of five twins against 470 to 516 unsettled -- because the twin still held about
# 500 stays too many with no medicine, and the only rows the settle could move were those. Now a row moves only into a
# class its own fitted chance puts at one in twenty or more (`_settled`'s floor): the rows such a rule decides stay,
# and the counts come as near the record's as the other rows allow. Measured on one twin of that table (seed 0, the
# record of lane STATREV-1): a floor of one in a thousand still broke the rule on 593 stays against 384 unsettled, one
# in a hundred on 424, one in twenty on 377; the readmission's three counts came exact at each.
SPILL_FLOOR = 0.05
# ...BUT ONLY WHERE THE FIT HOLDS ITS COUNTS ON THE TWIN'S ROWS (lane FIXJ1). The floor trusts the fit's chances to say
# which rows a rule decides; a fit whose coefficients ran away (a label of many levels with parents that separate some
# of them: the public operations table's name of the operation, its coefficients past 3,000 on the log odds) decides
# every row on the twin's parents. On a part of that table of 20,500 rows the draw put one modelled name on 0.81 of
# the rows where the record counts 0.02 and the rest class on 0.03 where it counts 0.72, and no row could move; on the
# whole table the twin's operations held one name on 0.54 of the rows and 620 names where the table holds 1,769,
# operations through a scope or by robot on 0.69 of the rows against 0.14, of the spine on 0.002 against 0.041 (every
# share of a kind of operation lost), and its disposition 5 words where the table holds 37, none of them 'Expired'
# (those who died and the death model lost). Where the draw puts a class the record or the draw holds on at least
# `SPILL_TRUST_CLASS` of the rows under `SPILL_TRUST_RATIO` of its count or over that many times it, the fit is read as
# holding no rule on these rows and the column is settled with no floor, as a column the description publishes is
# (`redeal_label`). The diabetes medicines' flag, drawn on 0.98 of its count, keeps its floor. With `SPILL_TRUSTED`
# off, the floor binds every column, as before.
SPILL_TRUSTED = True
SPILL_TRUST_CLASS = 0.05
SPILL_TRUST_RATIO = 4.0


def spill_floors(targets: "list[int]", floor: float) -> "list[float]":
    """Each class's floor in the spill settle (lane FIXJ1): ``floor`` (`SPILL_FLOOR`), or half the class's own share of
    the counts where that is smaller. A class of a label of many levels holds a fitted chance under one in twenty on
    every row however well its fit holds (a calibrated fit gives each row about the class's share), so the floor alone
    let no row into it and its count stayed as drawn; a row now moves into such a class where its chance is at least
    half the class's share -- where its parents do not make it far less likely than the average row. A class of a tenth
    of the rows or more (a two-level flag's) keeps the floor of one in twenty. A fixed function of its arguments;
    raises nothing."""
    total = float(max(1, sum(targets)))
    return [min(floor, 0.5 * target / total) for target in targets]


def spill_fit_holds(codes: "list[int]", members: "list[int]", targets: "list[int]") -> bool:
    """Whether a drawn label's codes stand near enough the record's counts for its fit to decide rows (lane FIXJ1,
    `SPILL_TRUSTED`): False where a class held on at least `SPILL_TRUST_CLASS` of ``members`` by the record or by the
    draw is drawn under its count over `SPILL_TRUST_RATIO` or over that many times it. Counts only; a fixed function
    of its arguments; raises nothing."""
    drawn = [0 for _class in range(len(targets))]
    for row in members:
        if 0 <= codes[row] < len(drawn):
            drawn[codes[row]] += 1
    least = SPILL_TRUST_CLASS * max(1, len(members))
    for kind in range(len(targets)):
        if targets[kind] < least and drawn[kind] < least:
            continue
        if drawn[kind] * SPILL_TRUST_RATIO < targets[kind] or drawn[kind] > SPILL_TRUST_RATIO * targets[kind]:
            return False
    return True


def _spill_settled(entry: "dict[str, object]", frames: "dict[str, Frame]", rows: int, words: "list[int] | bytearray",
                   count: int, codes: "list[int]", places: "list[float] | None", owners: "list[int] | None",
                   copies: "list[int] | None" = None, least_given: "float | None" = None) -> float:
    """The drawn codes of a label the description publishes nothing of, settled in place on the record's counts.

    The targets are the entry's `counts` and, where it holds a rest, its
    `rest`, over the rows the draw writes (each person's first row where
    `owners` holds a column once a person); where they do not add up to
    those rows (a record of another size), or the entry holds no counts,
    nothing moves. A row moves only
    into a class its fitted chance puts at `SPILL_FLOOR` or more, so the
    counts may stay short of their targets where the other rows cannot
    make them up -- where the fit holds its counts on these rows
    (`spill_fit_holds`); a fit that does not is settled with no floor, so
    the counts are the record's (lane FIXJ1, `SPILL_TRUSTED`). A row moved
    into the rest takes a place for its spelling from a fixed hash of the
    column's first word and the row (`_salted`). A fixed function of its
    arguments; the draws are hashes, no word of the stream is read anew.

    THE SETTLE AGAIN AFTER THE REPEATS (lane FIXJ1, `SPILL_REPEATS`):
    ``copies`` names the rows a person's repeats copied (each row a copy
    of an earlier row, or itself): those rows stay, and the others are
    settled on the counts the copies leave, at ``least_given`` (the first
    settle's). Returns the floor the settle ran at (nought where nothing
    was settled).
    """
    # ...AN ENTRY WITH NO COUNTS IS DRAWN AS BEFORE (lane STATREV-2): lane LEDGER's own cases hand `draw_label` a
    # carried label of levels and a rest alone, and the settle raised the record's "describe the table again" there.
    if "counts" not in entry or "rest" not in entry:
        return 0.0
    counts = [_int(each) for each in _list(_get(entry, "counts"))]
    rest = _int(_get(entry, "rest"))
    targets = counts + ([rest] if rest > 0 else [])
    members = [row for row in range(rows) if owners is None or owners[row] == row]
    if len(targets) != count or sum(targets) != len(members):
        return 0.0
    if copies is not None:
        # ...the copied rows stand while their class keeps room; the others take the counts the copies leave. A copy
        # past its class's count is settled as any other row (Codex's review of release 40m, item 5: the settle gave
        # up where copies filled a class past its count, and the twin kept the copies' counts).
        left = list(targets)
        free: "list[int]" = []
        for row in members:
            if copies[row] != row and 0 <= codes[row] < len(left) and left[codes[row]] > 0:
                left[codes[row]] -= 1
            else:
                free += [row]
        targets = left
        members = free
    etas = _etas(_dict(_get(entry, "value")), frames, rows, count)
    salt = _word(words, 0) if _word_count(words) else 0
    before = [codes[row] for row in members] if places is not None else []
    if least_given is not None:
        floor = least_given
    else:
        floor = SPILL_FLOOR if not SPILL_TRUSTED or spill_fit_holds(codes, members, targets) else 0.0
    _settled(codes, members, targets, etas, [], salt, floor,
             spill_floors(targets, floor) if SPILL_TRUSTED and floor > 0.0 else None)
    if places is not None:
        for at in range(len(members)):
            row = members[at]
            if codes[row] != before[at] and codes[row] == len(counts):
                places[row] = _salted(salt, row, _LANE_PICK)
    return floor


def _copy_room(entry: "dict[str, object]", frames: "dict[str, Frame]", rows: int, count: int, codes: "list[int]",
               floor: float) -> "CopyRoom | None":
    """The room the spill draw's copies may take (`CopyRoom`, `COPIES_ADMITTED`): the settled codes and the record's
    counts over every row, and, where the first settle ran at a floor (the fit holds its counts), the fit's log odds
    and each class's floor as the settle reads them; None where the switch is off or the entry keeps no census of these
    rows (nothing is settled there). A fixed function of its arguments; raises nothing of its own."""
    if not COPIES_ADMITTED or "counts" not in entry or "rest" not in entry:
        return None
    rest = _int(_get(entry, "rest"))
    targets = [_int(each) for each in _list(_get(entry, "counts"))] + ([rest] if rest > 0 else [])
    if len(targets) != count or sum(targets) != rows or len(codes) != rows:
        return None
    if floor <= 0.0:
        return CopyRoom(list(codes), targets)
    floors = spill_floors(targets, floor) if SPILL_TRUSTED else [floor for _class in targets]
    return CopyRoom(list(codes), targets, _etas(_dict(_get(entry, "value")), frames, rows, count), floors)


def draw_label(entry: "dict[str, object]", frames: "dict[str, Frame]", rows: int, words: "list[int] | bytearray",
               allowed: "set[str]", owners: "list[int] | None" = None, spill: bool = False,
               persons_rows: "list[list[int]] | None" = None, context: "list[int] | None" = None) -> Drawn:
    """A label column: each row's level by its fitted log odds; a level the description does not publish, and the rest, filled later.

    `owners` draws a column held once a person, as `draw_number` does.
    `spill` (a column the description publishes nothing of, whose rows
    nothing fills later; lane LEDGER) writes a rest row past the listed
    spellings as one of them, the overflow spread over the listed rows by
    their counts, so no such row is left empty where the real column held
    a value; without it such a row is None (filled later), as before.
    ``persons_rows`` with `spill` (lane FIXJ1, `SPILL_REPEATS`): each twin
    person's rows, for a column varying by row whose entry keeps how often
    a person's rows repeat a level (`REPEAT_KEY`): the drawn rows repeat
    inside the persons as often, a row copying an earlier row of its
    ``context`` with its place in the rest (`repeated_sources`), before the
    counts are settled.
    """
    levels = _list(_get(entry, "levels"))
    rest = _int(_get(entry, "rest"))
    count = len(levels) + (1 if rest > 0 else 0)
    # A carried label (lane IN-7) writes every modelled level as it is, and draws a rest row among the rest's real
    # spellings by their counts (the rows of the spellings it does not list are filled as before).
    carried = "carried" in entry and entry["carried"] is True
    others: "list[tuple[str, int]]" = []
    listed = 0
    if carried and "others" in entry:
        for pair in _list(entry["others"]):
            others += [(_text(_list(pair)[0]), _int(_list(pair)[1]))]
            listed += _int(_list(pair)[1])
    places: "list[float] | None" = [] if others else None
    codes = _draw_label(_dict(_get(entry, "value")), frames, rows, words, count, places)
    floor = _spill_settled(entry, frames, rows, words, count, codes, places, owners) if spill and SPILL_SETTLED else 0.0
    if (spill and REPEATS and SPILL_REPEATS and persons_rows is not None and owners is None
            and REPEAT_KEY in entry):
        # ...each row's spelling where the record keeps the spelling-wise share (a modelled level, or the rest spelling
        # its place names), else its level; the repeats copied once the counts are settled, the copies standing while
        # the other rows are settled again on the counts they leave (copied before the settle, a runaway fit's rows
        # were nearly all moved by it, and every copy with them: the visits table's names repeated 0.12 of a person's
        # later rows by their spelling against 0.54 real, 0.40 now).
        spelt = places is not None and REPEAT_SPELT_KEY in entry
        keys = _spelling_keys(codes, places, len(levels), others, rest, listed) if spelt and places is not None else codes
        source = repeated_sources(keys, persons_rows, _float(entry[REPEAT_SPELT_KEY if spelt else REPEAT_KEY]),
                                  _word(words, 0) if _word_count(words) else 0, context,
                                  _copy_room(entry, frames, rows, count, codes, floor) if spill and SPILL_SETTLED
                                  else None)
        del keys
        codes = [codes[source[row]] for row in range(len(codes))]
        if places is not None:
            places = [places[source[row]] for row in range(len(places))]
        if spill and SPILL_SETTLED:
            _spill_settled(entry, frames, rows, words, count, codes, places, owners, source, floor)
        del source
    if owners is not None:
        codes = [codes[owners[row]] for row in range(rows)]
        if places is not None:
            places = [places[owners[row]] for row in range(rows)]
    cells: "list[str | None]" = []
    for row in range(len(codes)):
        code = codes[row]
        if code < len(levels):
            text = _text(levels[code])
            cells += [text if (carried or text in allowed or not _bare(text)) else None]
        elif places is not None:
            found = _other_of(others, rest, places[row])
            if found is None and spill and 0 < listed < rest:
                # PAST THE LISTED SPELLINGS ON A COLUMN NOTHING FILLS LATER (lane LEDGER): the rows of the rest's
                # unlisted spellings (each held by fewer rows than the floor, or past `OTHERS_CAP`) were written
                # empty, so a twin of a column the real table never leaves empty held thousands of empty cells
                # (the data-type zoo's clinical table at 20,000 rows: 4,940 of a blood pressure written with its
                # unit, 896 of an ISO duration, 233 of a coma score's parts, 28 of a gestational age). Such a row's
                # place in the overflow is spread over the listed rows, so each listed spelling takes its share.
                over = (places[row] * rest - listed) / (rest - listed)
                found = _other_of(others, listed, min(max(over, 0.0), 1.0 - 1e-12))
            cells += [found]
        else:
            cells += [None]
    return Drawn(cells, Frame(LABEL, [], [], codes))


def _spelling_keys(codes: "list[int]", places: "list[float]", levels: int, others: "list[tuple[str, int]]",
                   rest: int, listed: int) -> "list[int]":
    """Each drawn row's spelling as a number (lane FIXJ1, `REPEAT_SPELT_KEY`): a modelled level's code; past them the
    rest spelling the row's place names, as `draw_label` writes it (`_other_of`; the overflow spread over the listed
    rows); the rest itself where no listed spelling is named. The listed spelling found by halving over the running
    counts, so a row costs the logarithm of the listed spellings. A fixed function of its arguments; raises nothing."""
    running: "list[int]" = []
    total = 0
    for _text, held in others:
        total += held
        running += [total]

    def first_over(at: float) -> int:
        low, high = 0, len(running)
        while low < high:
            middle = (low + high) // 2
            if at < running[middle]:
                high = middle
            else:
                low = middle + 1
        return low if low < len(running) else -1

    out: "list[int]" = []
    for row in range(len(codes)):
        code = codes[row]
        if code < levels:
            out += [code]
            continue
        found = first_over(places[row] * max(1, rest))
        if found < 0 and 0 < listed < rest:
            over = (places[row] * rest - listed) / (rest - listed)
            found = first_over(min(max(over, 0.0), 1.0 - 1e-12) * max(1, listed))
        out += [levels + 1 + found if found >= 0 else levels]
    return out


def _other_of(others: "list[tuple[str, int]]", rest: int, share: float) -> "str | None":
    """A rest row's spelling: the listed spelling its place among the rest's rows falls on; None past them (filled as before)."""
    at = share * max(1, rest)
    running = 0
    for text, held in others:
        running += held
        if at < running:
            return text
    return None


def _filled(cells: "list[str | None]", pool: "list[str]") -> "list[str]":
    """The drawn cells with each unfilled one taken, in turn, from `pool` (the description's twin's own cells)."""
    out: "list[str]" = []
    taken = 0
    for cell in cells:
        if cell is not None:
            out += [cell]
            continue
        out += [pool[taken % len(pool)] if pool else ""]
        taken += 1
    return out


# -- THE DESCRIPTION'S WRITTEN FORMS KEPT (lane IN-2b): a drawn column dealt inside its own twin's cells ----------
#
# A drawn column is written with the description's twin's own cells for that column: every spelling, decimal
# place, sign, affix, missing-value spelling, label spelling and exact count the description publishes stands as
# that twin writes it, and the draw decides only WHICH ROW holds WHICH cell. The classes of cells (a number, its
# low or high spike, an empty cell, another word; a label's modelled spellings and the rest) are drawn with
# exactly the counts that twin holds (the draw's own result, the fewest rows moved where it holds other counts),
# a number's cells are dealt by the rank of the drawn scores, and a column held once a person deals whole
# persons' cells among persons of the same number of rows, so every count over rows stands too.

_FAR = -700.0
_LANE_RELEASE, _LANE_ORDER, _LANE_PICK, _LANE_TIE = 0, 1, 2, 3


def _salted(salt: int, row: int, lane: int) -> float:
    """A share strictly between nought and one: a fixed hash of a column's salt, a row's place and a lane."""
    return _uniform(_mix((salt + _mix((row << 3) + lane)) & _MASK64))


def _share_at(etas: "list[list[float]] | None", constant: "list[float]", row: int, kind: int) -> float:
    """A class's log odds at a row against the row's first class: its fitted predictor, or its constant share's log."""
    if etas is not None:
        return etas[kind][row] if kind < len(etas) else _FAR
    return constant[kind] if kind < len(constant) else _FAR


def _constant_shares(counts: "list[int]") -> "list[float]":
    """Each class's share, as a logarithm (a class the counts never hold weighs half a row)."""
    total = float(max(1, sum(counts)))
    return [chain_walk.natural_log(max(float(count), 0.5) / total) for count in counts]


def _chances_at(etas: "list[list[float]] | None", constant: "list[float]", row: int, classes: int) -> "list[float]":
    """Each class's fitted chance at a row (its share of the lifted odds of every class), in class order."""
    ups = [_share_at(etas, constant, row, kind) for kind in range(classes)]
    top = max(ups)
    lifted = [chain_walk.exponential(max(_FAR, up - top)) for up in ups]
    total = math.fsum(lifted)
    return [each / total for each in lifted]


def _settled(codes: "list[int]", members: "list[int]", targets: "list[int]", etas: "list[list[float]] | None",
             constant: "list[float]", salt: int, least_chance: float = 0.0,
             least_chances: "list[float] | None" = None) -> int:
    """Move the fewest of `members`' codes so each class holds exactly its target; the number of rows moved.

    A class holding more members than its target releases its surplus,
    drawn without replacement, each member weighted by how much likelier
    the under-filled classes are than its own at its row (Efraimidis and
    Spirakis' keys, in logarithms); each released member then takes an
    under-filled class with room, drawn by those classes' shares at its
    row. `targets` add up to the members. A fixed function of its inputs:
    the draws are hashes of `salt` and the row, no word of the stream.

    With a ``least_chance`` above nought (`SPILL_FLOOR`, lane STATREV-2) a row is
    released only where an under-filled class has at least that fitted
    chance at it (`_chances_at`), and takes only such a class with room, so
    a row whose parents leave its class all but certain -- no diabetes
    medicine, and so no 'Yes' to "any diabetes medicine" -- never moves.
    A released row that finds every class it may take full stays; then the
    rows of each class still over its target are read again in the order
    they were released in, each taking an under-filled class with room and
    at least that least chance at it (Codex's review of release 40h, item
    4: on a fitted record of 20,000 rows one pass left the counts at 4,201,
    8,400 and 7,399 against 4,200, 8,400 and 7,400, where rows that could
    take the short class stood unread). The counts then come as near their
    targets as such rows allow, and the number of rows moved may be fewer
    than the surplus. At nought, as before, byte for byte. ``least_chances``, where
    given with a ``least_chance`` above nought, is each class's own floor in
    its place (lane FIXJ1, `spill_floors`).
    """
    classes = len(targets)
    by_class: "list[list[int]]" = [[] for _class in range(classes)]
    for row in members:
        by_class[codes[row]] += [row]
    surplus = [len(by_class[kind]) - targets[kind] for kind in range(classes)]
    under = [kind for kind in range(classes) if surplus[kind] < 0]
    if not under:
        return 0
    released: "list[int]" = []
    ranked_of: "list[list[int]]" = [[] for _class in range(classes)]
    for kind in range(classes):
        if surplus[kind] <= 0:
            continue
        keyed: "list[tuple[float, int]]" = []
        for row in by_class[kind]:
            if least_chance > 0.0:
                chances = _chances_at(etas, constant, row, classes)
                if not [other for other in under
                        if chances[other] >= (least_chances[other] if least_chances is not None else least_chance)]:
                    continue
            ups = [_share_at(etas, constant, row, other) for other in under]
            top = max(ups)
            gain = top + chain_walk.natural_log(math.fsum([chain_walk.exponential(max(_FAR, up - top)) for up in ups]))
            weight = min(-_FAR, max(_FAR, gain - _share_at(etas, constant, row, kind)))
            keyed += [(chain_walk.natural_log(_salted(salt, row, _LANE_RELEASE)) * chain_walk.exponential(-weight), row)]
        ranked = sorted(keyed, reverse=True)
        released += [row for _key, row in ranked[:surplus[kind]]]
        if least_chance > 0.0:
            ranked_of[kind] = [row for _key, row in ranked]
    room = [-surplus[kind] if surplus[kind] < 0 else 0 for kind in range(classes)]
    left = [surplus[kind] if surplus[kind] > 0 else 0 for kind in range(classes)]
    moved = 0
    for _share, row in sorted((_salted(salt, row, _LANE_ORDER), row) for row in released):
        chosen = _settled_class(row, under, room, etas, constant, salt, least_chance, classes, least_chances)
        if chosen < 0:
            continue
        left[codes[row]] -= 1
        codes[row] = chosen
        room[chosen] -= 1
        moved += 1
    if least_chance > 0.0:
        # ...AND THE ROWS OF A CLASS STILL OVER ITS TARGET READ AGAIN (Codex's review of release 40h, item 4), in the
        # order they were released in, while an under-filled class has room.
        for kind in range(classes):
            for row in ranked_of[kind]:
                if left[kind] <= 0 or not [other for other in under if room[other] > 0]:
                    break
                if codes[row] != kind:
                    continue
                chosen = _settled_class(row, under, room, etas, constant, salt, least_chance, classes, least_chances)
                if chosen < 0:
                    continue
                left[kind] -= 1
                codes[row] = chosen
                room[chosen] -= 1
                moved += 1
    return moved


def _settled_class(row: int, under: "list[int]", room: "list[int]", etas: "list[list[float]] | None",
                   constant: "list[float]", salt: int, least_chance: float, classes: int,
                   least_chances: "list[float] | None" = None) -> int:
    """The under-filled class with room a released row takes (`_settled`), drawn by those classes' shares at its row;
    with a ``least_chance`` above nought only a class with at least that fitted chance at it; -1 where none may take it. A
    fixed function of its inputs (a hash of `salt` and the row). Raises nothing."""
    open_classes = [kind for kind in under if room[kind] > 0]
    if least_chance > 0.0:
        chances = _chances_at(etas, constant, row, classes)
        open_classes = [kind for kind in open_classes
                        if chances[kind] >= (least_chances[kind] if least_chances is not None else least_chance)]
    if not open_classes:
        return -1
    ups = [_share_at(etas, constant, row, kind) for kind in open_classes]
    top = max(ups)
    lifted = [chain_walk.exponential(max(_FAR, up - top)) for up in ups]
    pick = _salted(salt, row, _LANE_PICK) * math.fsum(lifted)
    chosen = open_classes[len(open_classes) - 1]
    running = 0.0
    for at in range(len(open_classes)):
        running += lifted[at]
        if pick < running:
            chosen = open_classes[at]
            break
    return chosen


def _number_class(cell: str, low: "float | None", high: "float | None",
                  wrapper: "tuple[str, str] | None" = None) -> "tuple[int, float]":
    """A number column's cell as the draw's states read it: its class (a number, a spike, empty, a word) and place.

    A number worn inside the column's wrapper (lane IN-7, `common_wrapper`) is read as its number.
    """
    bare = _bare(cell)
    if not bare:
        return EMPTY, 0.0
    place = _place_in(bare, wrapper)
    if place is None:
        return WORD, 0.0
    if low is not None and place == low:
        return LOW, place
    if high is not None and place == high:
        return HIGH, place
    return PRESENT, place


@dataclasses.dataclass
class Dealing:
    """How a drawn column's cells are dealt: row by row (`rows_of` None), or person by person where the column is held
    once a person (`rows_of` lists each person's rows in row order).

    `kept` names rows left as the description's twin holds them (its
    all-empty records).

    `apart` (lane FIXE1): the zone's fits read the persons' numbers of rows
    (`SIZES`), so a person's drawn value goes with its number of rows, and a
    count is held number of rows by number of rows only where the
    description publishes it so: a column published over its persons alone
    (`DEALT_PERSONS`) keeps that twin's count of persons of each class over
    every number of rows together, its numbers dealt one a person from that
    twin's own persons' values (its counts over persons stand, its rows
    follow the draw); one published beside the persons' numbers of rows too
    (`DEALT_SIZES`) keeps them number of rows by number of rows as before;
    every other column keeps its counts over rows, by moving whole persons,
    its numbers dealt by the rows each person covers (its counts over rows
    stand, its persons follow the draw).
    """

    rows: int
    kept: "list[bool] | None" = None
    rows_of: "list[list[int]] | None" = None
    apart: bool = False


def _free_rows(dealing: Dealing) -> "list[int]":
    """The rows a row-by-row dealing deals: every row not kept."""
    kept = dealing.kept
    return [row for row in range(dealing.rows) if kept is None or not kept[row]]


def _free_persons(dealing: Dealing) -> "list[int]":
    """The persons a person-by-person dealing deals: every person whose first row is not kept."""
    kept = dealing.kept
    rows_of = dealing.rows_of if dealing.rows_of is not None else []
    return [person for person in range(len(rows_of)) if kept is None or not kept[rows_of[person][0]]]


def _hashed(units: "list[int]", lead: "list[int]", salt: int, lane: int) -> "list[int]":
    """Units in a fixed hashed order (each read at its row in `lead`)."""
    return [unit for _key, unit in sorted((_salted(salt, lead[at], lane), units[at]) for at in range(len(units)))]


def _put(bucket: "dict[int, list[int]]", size: int, person: int) -> None:
    """A person put on top of its size's pile."""
    if size in bucket:
        bucket[size] += [person]
    else:
        bucket[size] = [person]


def _taken(bucket: "dict[int, list[int]]", size: int) -> int:
    """The person on top of a size's pile, taken off it."""
    pile = bucket[size]
    person = pile[len(pile) - 1]
    del pile[len(pile) - 1]
    return person


def _persons_dealt_settled(codes: "list[int]", rows_of: "list[list[int]]", persons: "list[int]", kinds: "list[int]",
                           classes: int, etas: "list[list[float]] | None", constant: "list[float]", salt: int,
                           apart: bool = False, dealt: str = "") -> None:
    """The person-by-person settle: where the description's twin holds the column one value a person, each number of
    rows keeps that twin's count of persons of each class (`_settled` on the persons of each size), so the counts
    over persons and over rows stand at once; elsewhere the counts over rows, by moving whole persons
    (`_person_settled`). ``apart`` (lane FIXE1, `Dealing.apart`: the draw reads the persons' numbers of rows), by the
    column's `DEALT` (``dealt``): published over its persons alone (`DEALT_PERSONS`), every number of rows together
    keeps that twin's count of persons of each class; published beside the persons' numbers of rows too
    (`DEALT_SIZES`), each number of rows keeps them as before; published over rows (no name), its counts over rows by
    moving whole persons; so the classes follow the persons' numbers of rows as drawn wherever the description
    publishes no count that holds them. `kinds` is each row's class in that twin; `codes` is read and written at
    first rows."""
    one_a_person = True
    for person in persons:
        rows = rows_of[person]
        first = kinds[rows[0]]
        for row in rows:
            if kinds[row] != first:
                one_a_person = False
                break
        if not one_a_person:
            break
    if not one_a_person or (apart and not dealt):
        targets = [0 for _class in range(classes)]
        for person in persons:
            for row in rows_of[person]:
                targets[kinds[row]] += 1
        _person_settled(codes, rows_of, persons, targets, salt)
        return
    if apart and dealt == DEALT_PERSONS:
        targets = [0 for _class in range(classes)]
        for person in persons:
            targets[kinds[rows_of[person][0]]] += 1
        _settled(codes, [rows_of[person][0] for person in persons], targets, etas, constant, salt)
        return
    by_size: "dict[int, list[int]]" = {}
    for person in persons:
        size = len(rows_of[person])
        if size in by_size:
            by_size[size] += [person]
        else:
            by_size[size] = [person]
    for size in sorted(by_size):
        group = by_size[size]
        targets = [0 for _class in range(classes)]
        for person in group:
            targets[kinds[rows_of[person][0]]] += 1
        _settled(codes, [rows_of[person][0] for person in group], targets, etas, constant, salt)


def _person_settled(codes: "list[int]", rows_of: "list[list[int]]", persons: "list[int]", targets: "list[int]",
                    salt: int) -> int:
    """Move the fewest whole persons between classes so each class holds exactly `targets` rows; the persons moved.

    `codes` is read and written at each person's first row. Persons move
    in a fixed hashed order, the largest gap between a class of too many
    and one of too few first: the largest person that does not overshoot
    the gap, else an exchange of two persons whose sizes differ by it; a
    pair no move closes gives way to the next. Where no move closes any
    gap the rest is left (a table whose persons cannot make the count; the
    count is then off by under the largest person's rows).
    """
    classes = len(targets)
    held = [0 for _class in range(classes)]
    buckets: "list[dict[int, list[int]]]" = [{} for _class in range(classes)]
    for person in _hashed(persons, [rows_of[person][0] for person in persons], salt, _LANE_RELEASE):
        kind = codes[rows_of[person][0]]
        size = len(rows_of[person])
        held[kind] += size
        _put(buckets[kind], size, person)
    surplus = [held[kind] - targets[kind] for kind in range(classes)]
    moved = 0
    while True:
        over = sorted((-surplus[kind], kind) for kind in range(classes) if surplus[kind] > 0)
        under = sorted((surplus[kind], kind) for kind in range(classes) if surplus[kind] < 0)
        if not over or not under:
            return moved
        step = None
        # The largest gap first; a pair no move closes gives way to the next, so one class whose gap no person fits
        # leaves the others' gaps to close.
        for _over, fullest in over:
            for _under, emptiest in under:
                need = min(surplus[fullest], -surplus[emptiest])
                fits = [size for size in buckets[fullest] if size <= need and buckets[fullest][size]]
                if fits:
                    step = (fullest, emptiest, max(fits), 0)
                    break
                for size in sorted(buckets[fullest]):
                    back = size - need
                    if size > need and buckets[fullest][size] and back in buckets[emptiest] and buckets[emptiest][back]:
                        step = (fullest, emptiest, size, back)
                        break
                if step is not None:
                    break
            if step is not None:
                break
        if step is None:
            return moved
        fullest, emptiest, size, back = step
        going = _taken(buckets[fullest], size)
        _put(buckets[emptiest], size, going)
        codes[rows_of[going][0]] = emptiest
        surplus[fullest] -= size
        surplus[emptiest] += size
        moved += 1
        if back:
            coming = _taken(buckets[emptiest], back)
            _put(buckets[fullest], back, coming)
            codes[rows_of[coming][0]] = fullest
            surplus[fullest] += back
            surplus[emptiest] -= back
            moved += 1


def _persons_valued(entry: "dict[str, object]", cells: "list[str | None]", rows_of: "list[list[int]]",
                    persons: "list[int]", pool: "list[str]", wrapper: "tuple[str, str] | None" = None,
                    once: bool = False) -> None:
    """Each person drawn as a number, in the order of its drawn score, writes on all its rows the description's twin's
    cell in the middle of the block of that twin's sorted numbers (`pool`) its rows cover in turn: a quantile over
    persons WEIGHTED BY THEIR ROWS (batch 4x's outside review, item 4), so a person holds one value and the rows
    follow that twin's numbers -- its distribution over rows, its mean among them, stands as nearly as one value a
    person allows, however the persons' sizes go with their values -- and every value written is one of that twin's
    cells, its spelling, places and unit wrapper with it (item 3: a number worn inside the column's wrapper keeps it).
    A column written with an exponent writes that cell's number in its own exponent form, inside the wrapper where
    it wears one. Where that twin holds no number for the column, the zone's quantile function over persons is read
    as before (a censoring atom keeps its spelling, the top code holds). ``once`` (lane FIXE1, `Dealing.apart`): the
    pool holds that twin's persons' values one a person, and each person takes the one at its rank, so the values
    over persons stand as that twin's whatever the persons' sizes."""
    grid = _floats(_get(entry, "grid"))
    places = _int(_get(entry, "decimals"))
    top = _int(_get(entry, "top"))
    form = _exponent_of(entry)
    prefix, suffix = wrapper if wrapper is not None else ("", "")
    atoms: "dict[float, str]" = {}
    for pair in _list(_get(entry, "atoms")):
        atoms[_float(_list(pair)[0])] = _text(_list(pair)[1])
    count = len(persons)
    taken = 0
    for rank in range(count):
        person = persons[rank]
        size = len(rows_of[person])
        if pool:
            block = pool[min(len(pool) - 1, rank if once else taken + (size - 1) // 2)]
            text = block
            value = _place_in(_bare(block), wrapper) if form is not None and _atom(block) is None else None
            if value is not None:
                text = prefix + _written(value, places, top, form) + suffix
        else:
            place = _grid_value(grid, (rank + 0.5) / count)
            if place in atoms:
                text = _aged(atoms[place], places, top)
            else:
                text = prefix + _written(_kept_whole(entry, place), places, top, form) + suffix
        for row in rows_of[person]:
            cells[row] = text
        taken += size


def _dealt(entry: "dict[str, object]") -> str:
    """A column's `DEALT` (lane FIXE1): '' where its entry names none."""
    return _text(entry[DEALT]) if DEALT in entry else ""


def _one_a_person(strict: "list[str]", rows_of: "list[list[int]]", persons: "list[int]") -> bool:
    """Whether the description's twin's cells hold one cell a person on every one of ``persons`` (lane FIXE1)."""
    for person in persons:
        rows = rows_of[person]
        first = strict[rows[0]]
        for row in rows:
            if strict[row] != first:
                return False
    return True


def _rows_valued(entry: "dict[str, object]", cells: "list[str | None]", rows: "list[int]") -> None:
    """Each row drawn as a number, in the order given (its drawn score's), takes its value from the zone's quantile
    function and writes it as `draw_number` does (a censoring atom keeps its spelling, the top code holds, an
    exponent column writes its own exponent form)."""
    grid = _floats(_get(entry, "grid"))
    places = _int(_get(entry, "decimals"))
    top = _int(_get(entry, "top"))
    form = _exponent_of(entry)
    atoms: "dict[float, str]" = {}
    for pair in _list(_get(entry, "atoms")):
        atoms[_float(_list(pair)[0])] = _text(_list(pair)[1])
    count = len(rows)
    for rank in range(count):
        place = _grid_value(grid, (rank + 0.5) / count)
        cells[rows[rank]] = (_aged(atoms[place], places, top) if place in atoms
                             else _written(_kept_whole(entry, place), places, top, form))


def _spellings_dealt(cells: "list[str | None]", rows_of: "list[list[int]]", persons: "list[int]",
                     pool: "list[str]", salt: int) -> None:
    """The persons of one class, each writing one spelling of that class on all its rows: first the cell at the head of
    the block of `pool` (that class's cells in the description's twin, in a fixed hashed order) its rows cover in
    turn, then the spellings' counts over rows settled by moving whole persons between them (`_person_settled`), so
    a class holding several spellings (the rest of a label, a number's words) keeps each spelling's count as nearly
    as whole persons allow."""
    if not persons or not pool:
        return
    spellings = sorted(set(pool))
    index: "dict[str, int]" = {}
    for at in range(len(spellings)):
        index[spellings[at]] = at
    targets = [0 for _spelling in spellings]
    for cell in pool:
        targets[index[cell]] += 1
    marks: "dict[int, int]" = {}
    taken = 0
    for person in persons:
        marks[rows_of[person][0]] = index[pool[min(len(pool) - 1, taken)]]
        taken += len(rows_of[person])
    if len(spellings) > 1:
        codes = [0 for _row in range(max(marks) + 1)]
        for row in marks:
            codes[row] = marks[row]
        _person_settled(codes, rows_of, persons, targets, salt)
        for row in marks:
            marks[row] = codes[row]
    for person in persons:
        text = spellings[marks[rows_of[person][0]]]
        for row in rows_of[person]:
            cells[row] = text


def _capped(text: str, places: int, top: int, wrapper: "tuple[str, str] | None" = None) -> str:
    """A cell of a top-coded column as the twin may write it: a number past the top code written as it, a censoring
    spelling past the top category written as that category (`_censored_age`); every other cell as it stands. A
    number worn inside the column's wrapper (lane IN-7) is capped inside it."""
    if top <= 0 or not _bare(text):
        return text
    if wrapper is not None:
        found = wrapped(text)
        if found is not None and (found[0], found[2]) == wrapper:
            inner = _capped(found[1], places, top)
            return text if inner == found[1] else found[0] + inner + found[2]
    value = _number(text)
    if value is not None:
        return _written(float(top), places, top) if value > top else text
    return _censored_age(text, top) if _atom(text) is not None else text


def _number_states(entry: "dict[str, object]", frames: "dict[str, Frame]", rows: int,
                   words: "list[int] | bytearray") -> "tuple[list[int], list[list[float]] | None, list[float]]":
    """A number column's presence states drawn as `draw_number` draws them, and the log odds they were drawn by."""
    counts = [_int(each) for each in _list(_get(entry, "states"))]
    if len(counts) != STATES:
        raise RelationsError("The inside record's relations zone counts a number's states another way; describe the table again.")
    presence = entry["presence"] if "presence" in entry else None
    if isinstance(presence, dict):
        etas = _etas(_dict(presence), frames, rows, STATES)
        return _codes_of(etas, rows, words), etas, []
    total = max(1, sum(counts))
    states: "list[int]" = []
    for row in range(rows):
        share = _uniform(_word(words, row)) * total
        running = 0
        state = PRESENT
        for each in range(STATES):
            running += counts[each]
            if share < running:
                state = each
                break
        states += [state]
    return states, None, _constant_shares(counts)


def redeal_number(entry: "dict[str, object]", frames: "dict[str, Frame]", words: "list[int] | bytearray", strict: "list[str]",
                  dealing: Dealing, persons_of_rows: "list[int] | None" = None) -> Drawn:
    """A number column drawn from the zone and written with the description's twin's own cells for it.

    ROW BY ROW: the presence states (a number, the low or high spike, an
    empty cell, a word) are drawn as `draw_number` draws them, then
    settled on the counts of those classes among the description's twin's
    cells (`_settled`); the rows drawn as numbers take that twin's numbers
    in the order of their drawn scores, every other row a cell of its
    class in a fixed hashed order: the column's cells ARE that twin's.
    PERSON BY PERSON (a column held once a person): the states are drawn
    at each person's first row and settled on those counts over rows by
    moving whole persons (`_person_settled`); the persons drawn as numbers
    take, in the order of their scores, the middle cell of the block of
    that twin's sorted numbers their rows cover, so each person holds one
    value and the rows follow that twin's numbers. A top-coded column
    keeps its top code on every cell.
    """
    rows = dealing.rows
    top = _int(_get(entry, "top"))
    places = _int(_get(entry, "decimals"))
    spikes = _list(_get(entry, "spikes"))
    if len(spikes) != 2:
        raise RelationsError("The inside record's relations zone holds a number's spikes another way; describe the table again.")
    if len(strict) != rows:
        raise RelationsError("The description's twin holds another number of rows than the inside record draws.")
    low = _float(_list(spikes[0])[0]) if isinstance(spikes[0], list) else None
    high = _float(_list(spikes[1])[0]) if isinstance(spikes[1], list) else None
    # A number column worn inside one common wrapper (lane IN-7) is read and capped inside it, so its numbers are
    # dealt by their drawn scores as a bare column's are.
    worn = _list(entry["wrapper"]) if "wrapper" in entry else None
    wrapper = (_text(worn[0]), _text(worn[1])) if worn is not None and len(worn) == 2 else None
    kinds: "list[int]" = []
    spots: "list[float]" = []
    for cell in strict:
        kind, spot = _number_class(_capped(cell, places, top, wrapper), low, high, wrapper)
        kinds += [kind]
        spots += [spot]
    states, etas, constant = _number_states(entry, frames, rows, words)
    salt = _word(words, 0) if _word_count(words) else 0
    cells: "list[str | None]" = [None for _row in range(rows)]
    rows_of = dealing.rows_of
    if rows_of is None:
        free = _free_rows(dealing)
        targets = [0 for _class in range(STATES)]
        for row in free:
            targets[kinds[row]] += 1
        _settled(states, free, targets, etas, constant, salt)
        etas = None
        lead = [row for row in free if states[row] == PRESENT]
    else:
        free = _free_persons(dealing)
        _persons_dealt_settled(states, rows_of, free, kinds, STATES, etas, constant, salt, dealing.apart,
                               _dealt(entry))
        etas = None
        lead = [rows_of[person][0] for person in free if states[rows_of[person][0]] == PRESENT]
    drawn = _value_scores(entry, frames, rows, lead, words,
                          persons_of_rows, words if _word_count(words) >= 3 * rows else None, rows, 2 * rows)
    order = [row for _score, row in sorted((drawn[at], lead[at]) for at in range(len(lead)))]
    del drawn, lead
    if rows_of is None:
        givers: "list[list[int]]" = [[] for _class in range(STATES)]
        takers: "list[list[int]]" = [[] for _class in range(STATES)]
        for row in free:
            givers[kinds[row]] += [row]
            takers[states[row]] += [row]
        takers[PRESENT] = order
        for kind in range(STATES):
            if kind == PRESENT and _exponent_of(entry) is not None:
                # A column written with an exponent: the description's twin does not write that form, so its numbers
                # are the zone's, in the column's own exponent form (the classes' counts stand as dealt).
                _rows_valued(entry, cells, takers[kind])
                continue
            if kind == PRESENT:
                ranked = [row for _spot, _tie, row in sorted((spots[row], _salted(salt, row, _LANE_TIE), row)
                                                             for row in givers[kind])]
            else:
                ranked = _hashed(givers[kind], givers[kind], salt, _LANE_TIE + 1 + kind)
            for at in range(len(takers[kind])):
                cells[takers[kind][at]] = strict[ranked[at]]
    else:
        pools: "list[list[int]]" = [[] for _class in range(STATES)]
        for person in free:
            for row in rows_of[person]:
                pools[kinds[row]] += [row]
        by_state: "list[list[int]]" = [[] for _class in range(STATES)]
        for person in free:
            by_state[states[rows_of[person][0]]] += [person]
        firsts: "dict[int, int]" = {}
        for person in free:
            firsts[rows_of[person][0]] = person
        by_state[PRESENT] = [firsts[row] for row in order]
        # ...one value a person from that twin's own persons where the description publishes the column over its persons
        # and that twin holds it so (lane FIXE1, `Dealing.apart`): its counts over persons stand.
        once = dealing.apart and _dealt(entry) == DEALT_PERSONS and _one_a_person(strict, rows_of, free)
        for kind in range(STATES):
            if kind == PRESENT:
                pool = [strict[row] for _spot, _tie, row in sorted(
                    (spots[row], _salted(salt, row, _LANE_TIE), row)
                    for row in (pools[kind] if not once else
                                [rows_of[person][0] for person in free if kinds[rows_of[person][0]] == kind]))]
                _persons_valued(entry, cells, rows_of, by_state[kind], pool, wrapper, once)
            else:
                pool = [strict[row] for row in _hashed(pools[kind], pools[kind], salt, _LANE_TIE + 1 + kind)]
                persons = by_state[kind]
                _spellings_dealt(cells, rows_of, _hashed(persons, [rows_of[person][0] for person in persons], salt,
                                                         _LANE_ORDER), pool, salt)
    del order, kinds, spots, states
    written = [_capped(cell if cell is not None else strict[row], places, top, wrapper) for row, cell in enumerate(cells)]
    del cells
    final: "list[int]" = []
    positions: "list[float]" = []
    for text in written:
        kind, spot = _number_class(text, low, high, wrapper)
        final += [kind]
        positions += [spot]
    return Drawn([text for text in written], Frame(NUMBER, normal_scores(final, positions), final, []))


def redeal_label(entry: "dict[str, object]", frames: "dict[str, Frame]", words: "list[int] | bytearray", strict: "list[str]",
                 dealing: Dealing, persons_rows: "list[list[int]] | None" = None,
                 context: "list[int] | None" = None) -> Drawn:
    """A label column drawn from the zone and written with the description's twin's own cells for it.

    Each row's level is drawn by its fitted log odds as `draw_label` draws
    it, then the levels are settled on the counts of the zone's modelled
    spellings and of the rest among the description's twin's cells
    (`_settled`), and each row takes a cell of its class in a fixed hashed
    order: the column's cells ARE that twin's. A column held once a person
    draws at each person's first row and settles by moving whole persons
    (`_person_settled`); a person of a modelled spelling writes it on all
    its rows, one of the rest a cell of the rest, so the modelled
    spellings' counts over rows stand exactly. ``persons_rows`` (lane
    FIXH1, `REPEATS`): each twin person's rows, for a column varying by
    row whose entry keeps how often a person's rows repeat a level
    (`REPEAT_KEY`): the drawn levels repeat inside the persons as often
    (`_repeated`, a row copying an earlier row of its ``context``) before
    they are settled on the counts.
    """
    rows = dealing.rows
    if len(strict) != rows:
        raise RelationsError("The description's twin holds another number of rows than the inside record draws.")
    levels = [_text(each) for each in _list(_get(entry, "levels"))]
    modelled = len(levels) + (1 if _int(_get(entry, "rest")) > 0 else 0)
    rest = len(levels)
    code_of: "dict[str, int]" = {}
    for code in range(len(levels)):
        code_of[levels[code]] = code
    kinds = [code_of[cell] if cell in code_of else rest for cell in strict]
    etas = _etas(_dict(_get(entry, "value")), frames, rows, modelled)
    codes = _codes_of(etas, rows, words)
    salt = _word(words, 0) if _word_count(words) else 0
    if REPEATS and persons_rows is not None and dealing.rows_of is None and REPEAT_KEY in entry:
        codes = _repeated(codes, persons_rows, _float(entry[REPEAT_KEY]), salt, context)
    cells: "list[str | None]" = [None for _row in range(rows)]
    rows_of = dealing.rows_of
    targets = [0 for _class in range(rest + 1)]
    if rows_of is None:
        free = _free_rows(dealing)
        for row in free:
            targets[kinds[row]] += 1
        _settled(codes, free, targets, etas, [], salt)
        del etas
        givers: "list[list[int]]" = [[] for _class in range(rest + 1)]
        takers: "list[list[int]]" = [[] for _class in range(rest + 1)]
        for row in free:
            givers[kinds[row]] += [row]
            takers[codes[row]] += [row]
        for kind in range(rest + 1):
            ranked = _hashed(givers[kind], givers[kind], salt, _LANE_TIE)
            for at in range(len(takers[kind])):
                cells[takers[kind][at]] = strict[ranked[at]]
    else:
        free = _free_persons(dealing)
        pools: "list[list[int]]" = [[] for _class in range(rest + 1)]
        for person in free:
            for row in rows_of[person]:
                pools[kinds[row]] += [row]
        _persons_dealt_settled(codes, rows_of, free, kinds, rest + 1, etas, [], salt, dealing.apart,
                               _dealt(entry))
        del etas
        by_code: "list[list[int]]" = [[] for _class in range(rest + 1)]
        for person in _hashed(free, [rows_of[person][0] for person in free], salt, _LANE_ORDER):
            by_code[codes[rows_of[person][0]]] += [person]
        for kind in range(rest + 1):
            pool = [strict[row] for row in _hashed(pools[kind], pools[kind], salt, _LANE_TIE)]
            _spellings_dealt(cells, rows_of, by_code[kind], pool, salt)
    del codes, kinds
    written = [cell if cell is not None else strict[row] for row, cell in enumerate(cells)]
    del cells
    final = [code_of[cell] if cell in code_of else rest for cell in written]
    return Drawn([text for text in written], Frame(LABEL, [], [], final))


def zone_of(record: object) -> "dict[str, object]":
    """The relations zone of a loaded inside record, checked for its version."""
    zone = _dict(_get(_get(record, "zones"), ZONE))
    if _int(_get(zone, "version")) != ZONE_VERSION:
        raise RelationsError("The inside record's relations zone is of another version; describe the table again.")
    return zone


def modelled_names(zone: "dict[str, object]") -> "list[str]":
    """The columns a zone draws, in its order."""
    return [_text(_get(entry, "name")) for entry in _list(_get(zone, "columns"))]


def person_of(zone: "dict[str, object]") -> str:
    """The person column a zone reads the twin's persons from ('' where every row is a person of its own)."""
    return _text(zone["person"]) if "person" in zone else ""


def published_spellings(column: contract.ColumnBlock) -> "set[str]":
    """Every spelling a loaded description publishes for a label column: its levels' variants."""
    facts = column.facts
    found: "list[str]" = []
    if isinstance(facts, contract.LabelFacts):
        for level in facts.levels:
            for spelling in level.variants:
                found += [spelling]
    return set(found)


def _names_in(term: object) -> "list[str]":
    """The columns a term reads."""
    parts = _list(term)
    head = _text(parts[0])
    if head == "one":
        return []
    if head == "prod":
        return _names_in(parts[1]) + _names_in(parts[2])
    return [_text(parts[1])]


def _last_reads(columns: "list[object]") -> "dict[str, int]":
    """For each column a later fit reads, the place of the last column whose fit reads it."""
    last: "dict[str, int]" = {}
    for place in range(len(columns)):
        entry = _dict(columns[place])
        models: "list[object]" = [entry[key] for key in ("value", "presence") if key in entry]
        # ...and an event's time's second model, with its event label, which its draw reads (lane STATS-E).
        stratum = entry["value_event"] if "value_event" in entry else None
        if isinstance(stratum, dict):
            models += [stratum["model"] if "model" in stratum else None]
            if "column" in stratum:
                last[_text(stratum["column"])] = place
        # ...and a status's models (lane STATS-F).
        statuses = entry["value_events"] if "value_events" in entry else None
        if isinstance(statuses, dict):
            for each in _list(statuses["models"]) if "models" in statuses else []:
                models += [_dict(each)["model"] if "model" in _dict(each) else None]
            if "column" in statuses:
                last[_text(statuses["column"])] = place
        for model in models:
            if isinstance(model, dict) and "terms" in model:
                for term in _list(model["terms"]):
                    for name in _names_in(term):
                        last[name] = place
    return last


def draw_columns(zone: "dict[str, object]", profile: contract.Profile, held: "dict[str, twinstore.HeldColumn]",
                 seed: int, keep: "frozenset[str] | set[str]" = frozenset(),
                 frames_out: "dict[str, Frame] | None" = None,
                 kept: "list[bool] | None" = None) -> "dict[str, twinstore.HeldColumn]":
    """Every modelled column of a twin of `profile.n_rows` rows, drawn from the zone and the seed, each held at once.

    Guarantees: a fixed function of the zone, the description, the
    description's twin's held columns of the modelled columns and of the
    person column the zone names (`held`: each drawn column is WRITTEN WITH
    ITS OWN CELLS there, `redeal_number` and `redeal_label`, and the person
    column names the twin's persons), the rows `kept` as that twin holds
    them (its all-empty records) and the seed. Each column draws exactly
    `2 n` words (a number: its presence, then its scores; `3 n` where
    persons repeat and it varies by row: a person's share read at each
    person's first row), `n` (a label) or none (a sequence), in the zone's
    order. A column held once a person is drawn on each twin person's
    first row and deals whole persons' cells among persons of one number of
    rows; a sequence is each row's place among its person's rows. So every
    cell of a drawn column is a cell of the same column of the description's
    twin, and every spelling and count over rows that twin holds stands
    (a sequence aside). THE MEMORY: one column of the description's twin is
    read back at a time, each drawn column is held compactly
    (`twinstore.held_column`) as soon as it is drawn, a column's terms and
    predictors are made `DRAW_BLOCK` rows at a time (lane IN-8), and a
    column's scores, states or codes are held compactly (`held_frame`:
    bytes a row, not Python objects) until the last fit that reads them,
    then let go, except the columns `keep` names (the missing-values zone's
    parents, lane IN-7), whose frames `frames_out` gains once every column
    is drawn. Raises RelationsError
    where the zone does not fit the description (another number of rows,
    a column it does not hold).
    """
    rows = profile.n_rows
    if _int(_get(zone, "rows")) != rows:
        raise RelationsError("The inside record was written for a table of another size than this description's.")
    blocks: "dict[str, contract.ColumnBlock]" = {}
    for column in profile.columns:
        blocks[column.name] = column
    person = _text(_get(zone, "person")) if "person" in zone else ""
    persons: "Persons | None" = None
    if person:
        if person not in held:
            raise RelationsError("The inside record's relations zone names a person column this description does not hold.")
        persons = persons_of(twinstore.column_cells(held[person]))
    owners = _owners(persons, rows)
    # THE DEALING (lane IN-2b): every drawn column is written with the description's twin's own cells for it; a
    # column held once a person deals whole persons among persons of one number of rows; the twin's all-empty
    # records (`kept`) stay as that twin holds them.
    by_row = Dealing(rows, kept)
    by_person = by_row
    entries = _list(_get(zone, "columns"))
    last = _last_reads(entries)
    # THE PERSONS' NUMBERS OF ROWS (lane FIXE1), read off the twin's own persons where the zone's fits read them: the
    # persons' columns then dealt so the counts the description publishes stand (`Dealing.apart`).
    sized = reads_sizes(zone) and SIZES_NAME in last
    if persons is not None and persons.repeats:
        rows_of: "list[list[int]]" = [[] for _person in range(len(persons.rows_of))]
        for row in range(rows):
            rows_of[persons.person[row]] += [row]
        by_person = Dealing(rows, kept, rows_of, sized)
    # The bounds between two numbers of a row (lane GATE-1), each held as its later column is drawn.
    partners_of = bounded_partners(zone)
    frames: "dict[str, Frame]" = {}
    if sized:
        # ...each row its own person where the twin's persons do not repeat: every score the same, nought.
        frames[SIZES_NAME] = held_frame(sizes_frame(owners), rows)
    out: "dict[str, twinstore.HeldColumn]" = {}
    generator = numpy.random.default_rng(seed)
    for place in range(len(entries)):
        entry = _dict(entries[place])
        name = _text(_get(entry, "name"))
        if name not in blocks or name not in held:
            raise RelationsError("The inside record's relations zone names a column this description does not hold.")
        kind = _text(_get(entry, "kind"))
        level = _text(entry["level"]) if "level" in entry else ROW
        if level == SEQUENCE:
            drawn = draw_sequence(persons, rows)
            out[name] = twinstore.held_column(_filled(drawn.cells, []))
        else:
            held_once = level == PATIENT and persons is not None
            split = persons is not None and not held_once and kind == NUMBER
            need = (3 * rows if split else 2 * rows) if kind == NUMBER else rows
            words = bytearray(8 * need) if need > 0 else bytearray()
            if need > 0:
                byte_at = 0
                for word in generator.integers(0, _WORD_CEILING, size=int(need), dtype="uint64", endpoint=True):
                    value = int(word)
                    for shift in range(0, 64, 8):
                        words[byte_at] = (value >> shift) & 255
                        byte_at += 1
            # ...and the description's twin's cells for the column read back each value once (lane W5-2M): a
            # pointer a row, not a text object a row, while the column is drawn.
            strict = _cells_once(twinstore.column_cells(held[name]))
            dealing = by_person if held_once else by_row
            if not _holds_a_cell(strict):
                # A COLUMN THE DESCRIPTION PUBLISHES NOTHING OF (lane W5-PL): the patient layer empties the block of a
                # repeated column no row family carries (contract 4.6c.5, S30), so the description's twin writes it
                # blank on every row and there is no written form to keep; the zone's own writer draws it from the
                # record's model, every modelled level written as the record holds it, rather than a blank column
                # (two of the battery's orders table's eight columns, every analysis of a dose or an action stopped).
                if kind == NUMBER:
                    drawn = draw_number(entry, frames, rows, words, owners if held_once else None,
                                        owners if split else None)
                else:
                    allowed: "set[str]" = set()
                    for modelled in _list(_get(entry, "levels")):
                        allowed = allowed | {_text(modelled)}
                    # ...repeated inside the twin's persons as a described label is (lane FIXJ1, `SPILL_REPEATS`).
                    spilled = _repeat_rows(entry, entries, by_person) if not held_once else None
                    spilled_context = (_contexts([out[parent] for parent in spilled[1] if parent in out], rows)
                                       if spilled is not None and spilled[1] else None)
                    drawn = draw_label(entry, frames, rows, words, allowed, owners if held_once else None, spill=True,
                                       persons_rows=spilled[0] if spilled is not None else None,
                                       context=spilled_context)
                    del spilled_context
            elif kind == NUMBER:
                drawn = redeal_number(entry, frames, words, strict, dealing, owners if split else None)
            else:
                # ...a label varying by row repeated inside the twin's persons as the real persons repeat it (lane
                # FIXH1, `REPEATS`), each row copying only an earlier row holding the same labels its fit reads.
                repeat = _repeat_rows(entry, entries, by_person) if not held_once else None
                context = (_contexts([out[parent] for parent in repeat[1] if parent in out], rows)
                           if repeat is not None and repeat[1] else None)
                drawn = redeal_label(entry, frames, words, strict, dealing, repeat[0] if repeat is not None else None,
                                     context)
                del context
            del strict
            del words
            if kind == NUMBER and not held_once and name in partners_of:
                # ...each bound with an earlier number held by trading cells within the column (lane GATE-1).
                held_in_bounds(drawn, [(twinstore.column_cells(out[earlier]), lower, offset)
                                       for earlier, lower, offset in partners_of[name] if earlier in out])
            out[name] = twinstore.held_column(_filled(drawn.cells, []))
            drawn.cells = []
        if (name in last and last[name] > place) or name in keep:
            # A frame later columns read is held compactly until its last reader (lane IN-8, plan P4-D502); the
            # missing-values zone's parents (lane IN-7) are held to the end.
            frames[name] = held_frame(drawn.frame, rows)
        for gone in [each for each in frames if each not in keep and last[each] <= place]:
            del frames[gone]
    if frames_out is not None:
        for name in frames:
            if name in keep:
                # Given back as the lists a term reads (`term_values` reads no held frame).
                frames_out[name] = frame_rows(frames[name], 0, rows)
    return out


def _repeat_rows(entry: "dict[str, object]", entries: "list[object]",
                 dealing: "Dealing | None") -> "tuple[list[list[int]], list[str]] | None":
    """The twin's persons' rows for a label's repeats (lane FIXH1, `REPEATS`), with the labels varying by row its fit
    reads (a row copies only an earlier row of the person holding the same cells of them, `_repeated`'s context), or
    None: where the entry keeps no share (`REPEAT_KEY`) or the twin's persons do not repeat. A fixed function of its
    arguments; raises nothing."""
    if not REPEATS or REPEAT_KEY not in entry or dealing is None or dealing.rows_of is None:
        return None
    model = entry["value"] if "value" in entry and isinstance(entry["value"], dict) else {}
    parents = set(_parents_of(model))
    read: "list[str]" = []
    for other in entries:
        if (isinstance(other, dict) and "name" in other and other["name"] in parents and "kind" in other
                and other["kind"] == LABEL and ("level" not in other or other["level"] == ROW)):
            read += [_text(other["name"])]
    return dealing.rows_of, read


def _cells_once(cells: "list[str]") -> "list[str]":
    """The same cells, each different text one object (lane W5-2M). A fixed function of the cells."""
    first: "dict[str, str]" = {}
    out: "list[str]" = []
    for cell in cells:
        if cell not in first:
            first[cell] = cell
        out += [first[cell]]
    return out


def _holds_a_cell(cells: "list[str]") -> bool:
    """Whether any cell holds more than blanks (lane W5-PL). Raises nothing."""
    for cell in cells:
        if _bare(cell):
            return True
    return False


def held_cells(column: twinstore.HeldColumn) -> "list[str]":
    """A held column's cells (the description's twin), as a list."""
    return twinstore.column_cells(column)


# -- bounds between two numbers of a row (lane GATE-1) ----------------------------------------------------------------

# THE ORDER BETWEEN TWO NUMBERS OF A ROW (lane GATE-1). Each number is drawn from its fit on the columns before it, a
# predictor and a residual, and nothing held it on the side of an earlier number that the real table never crosses: on
# invented tables of 20,000 rows the twin's years smoked passed the age less twelve on 13 % of its smokers (542 rows),
# its age at diagnosis passed the age on 7.5 %, its days in intensive care passed the stay on 17 %, its positive tests
# passed the tests done on 1.4 % -- every one 0 in the real table. Where the real table keeps `lower - upper <= offset`
# on every row both hold a number AND ROWS SIT ON THE LIMIT -- at least `MIN_ROWS` rows and `BOUND_ON_SHARE` of the rows
# read hold the largest difference itself, the offset -- the zone records the bound (`bounds_of`) and the draw holds it
# (`held_in_bounds`): years smoked at the age less twelve on 895 of 4,452 smokers, a diagnosis in the year of the age, a
# first reading that is the lowest (on 1.6 to 2.9 % of the cases of a monitored series). A difference whose largest
# value one row holds is the extreme of two columns that happen not to cross, not a rule: on the battery's cohort a stay
# in days never passed the age in years (its largest difference, -1.2, held by 1 row of 20,000), nor the medicines the
# age (1 row), and holding such an order truncates a tail an analysis reads (the owner's decision of 2026-12-01: an
# order is held only where the real table's rows sit on the limit). A bound is read between a modelled number and each
# modelled number its fits read (`_parents_of`), both varying by row and written plainly (no wrapper, no exponent, no
# censoring atom kept). The difference is first read on at most `BOUND_SCREEN` rows spread over the rows both hold a
# number, and on every such row only where that look leaves the bound possible, so the cost grows with the rows and the
# fits' parents, never with the square of the columns. Two numbers whose ranges do not meet keep their order by their
# ranges alone, and two held within a band each way (a column and its copy) are a computed column's (lane RD's):
# neither is recorded.
BOUND_ON_SHARE = 0.005
BOUND_SCREEN = 2_000
# A row breaking its bounds looks for a row to trade its number with among at most this many of the column's numbers
# nearest the value its bounds ask (`held_in_bounds`), and a column's mending reads at most `BOUND_BUDGET` numbers in
# all; a row no trade mends keeps its number.
BOUND_LOOK = 4_000
BOUND_BUDGET = 4_000_000


def bound_columns(zone: "dict[str, object]") -> "list[str]":
    """The zone's numbers a bound may read, in its order: modelled numbers varying by row, written plainly (no wrapper,
    no exponent, no censoring atom kept), so a cell's number is its plain value at describe time and at draw time."""
    found: "list[str]" = []
    for entry_object in _list(_get(zone, "columns")):
        entry = _dict(entry_object)
        if _text(_get(entry, "kind")) != NUMBER or ("level" in entry and entry["level"] != ROW):
            continue
        if "wrapper" in entry or "exponent" in entry or ("atoms" in entry and _list(entry["atoms"])):
            continue
        found += [_text(_get(entry, "name"))]
    return found


def _bound_read(lower: "list[float | None]", upper: "list[float | None]", rows: "list[int]") -> "tuple[float, int, int]":
    """The largest `lower - upper` over ``rows`` where both hold a number, the rows on it and the rows read."""
    largest = -_INFINITY
    on = 0
    read = 0
    for row in rows:
        a = lower[row]
        b = upper[row]
        if a is None or b is None:
            continue
        read += 1
        gap = a - b
        if gap > largest:
            largest, on = gap, 1
        elif gap == largest:
            on += 1
    return largest, on, read


def _bound_offset(largest: float, on: int, read: int, share: float = BOUND_ON_SHARE,
                  least: int = MIN_ROWS) -> "float | None":
    """The offset a read difference keeps -- the largest difference itself, where at least ``least`` rows and ``share``
    of the rows read sit on it -- or None (a difference only its extreme rows reach is no rule). The first look reads
    it with half the share and two rows (`bounds_of`)."""
    if read < least:
        return None
    if on >= least and on >= share * read:
        return largest
    return None


def _ranges_meet(lower: "list[float | None]", upper: "list[float | None]", rows: "list[int]", offset: float) -> bool:
    """Whether the lower column's largest number over ``rows`` passes the upper's smallest by more than the offset: the
    bound is then the two columns' own, not their ranges'."""
    most = -_INFINITY
    least = _INFINITY
    for row in rows:
        a = lower[row]
        b = upper[row]
        if a is not None and a > most:
            most = a
        if b is not None and b < least:
            least = b
    return most - least > offset


def bound_pairs(zone: "dict[str, object]") -> "list[tuple[str, list[str]]]":
    """Each `bound_columns` number of the zone, in its order, with the bound columns its fits read as parents (presence
    or value): the pairs `pair_bounds` reads, both directions (release 40: the reading of each column's values is the
    caller's, one column at a time, so no reader function is handed to this module)."""
    eligible = set(bound_columns(zone))
    out: "list[tuple[str, list[str]]]" = []
    for entry_object in _list(_get(zone, "columns")):
        entry = _dict(entry_object)
        name = _text(_get(entry, "name"))
        if name not in eligible:
            continue
        parents: "list[str]" = []
        for key in ("presence", "value"):
            model = entry[key] if key in entry else None
            if isinstance(model, dict):
                for parent in _parents_of(model):
                    if parent in eligible and parent != name and parent not in parents:
                        parents += [parent]
        if parents:
            out += [(name, parents)]
    return out


def pair_bounds(name: str, mine: "list[float | None]", parent: str,
                theirs: "list[float | None]") -> "list[list[object]]":
    """The bound one pair keeps on every row read, `[[lower, upper, offset]]`, or [] (see `bounds_of`): read both ways,
    first on `BOUND_SCREEN` spread rows, then on every row holding both; one way only (a band held both ways is a
    computed column's)."""
    if len(theirs) != len(mine):
        return []
    both = [row for row in range(len(mine)) if mine[row] is not None and theirs[row] is not None]
    look = _spread_rows(both, BOUND_SCREEN)
    kept: "list[list[object]]" = []
    for lower, upper, first, second in ((parent, name, theirs, mine), (name, parent, mine, theirs)):
        largest, on, read = _bound_read(first, second, look)
        possible = _bound_offset(largest, on, read, 0.5 * BOUND_ON_SHARE, 2) is not None
        if not possible:
            continue
        largest, on, read = _bound_read(first, second, both)
        offset = _bound_offset(largest, on, read)
        if offset is not None and _ranges_meet(first, second, both, offset):
            kept += [[lower, upper, offset]]
    return kept if len(kept) == 1 else []


def bounds_of(zone: "dict[str, object]", columns: "dict[str, list[float | None]]") -> "list[list[object]]":
    """Every bound between two numbers of a row the real table keeps on each row read: `[lower, upper, offset]`.

    Accepts the zone `fit_zone` made and each of its `bound_columns`'
    plain values on one fixed set of the table's rows (None where a row
    holds none; the ties' rows, `inside_dates.tie_rows`: every row up to
    200,000), by name; a column missing from ``columns`` is read as none.
    The describe step reads them one column at a time through
    `bound_pairs` and `pair_bounds` (`cli`), so no more than two columns'
    values stand at once; this composes the two over a mapping. A pair is
    read only where one of the two is a parent of the other's fits, both
    directions. A fixed function of them: binary64 subtraction and
    comparison, pairs in the zone's order. Holds no row and no value but
    the offset, the largest difference of the two columns where enough rows
    sit on it; an order no row sits on (two columns that merely do not
    cross) is not recorded.
    """
    found: "list[list[object]]" = []
    for name, parents in bound_pairs(zone):
        mine = columns[name] if name in columns else None
        if mine is None:
            continue
        for parent in parents:
            theirs = columns[parent] if parent in columns else None
            if theirs is not None:
                found += pair_bounds(name, mine, parent, theirs)
    return found


def _keeps(value: float, row: int, partners: "list[tuple[list[float | None], bool, float]]") -> bool:
    """Whether a number on a row keeps every bound with the earlier columns (`lower - upper <= offset`)."""
    for others, lower, offset in partners:
        other = others[row]
        if other is None:
            continue
        if (value - other if lower else other - value) > offset:
            return False
    return True


def _side(value: float, row: int, partners: "list[tuple[list[float | None], bool, float]]") -> "tuple[int, float]":
    """Which way a number breaks its bounds and the value it must reach: (-1, the floor) below a floor the earlier
    columns set, (1, the ceiling) above a ceiling, (0, the value) where it breaks both ways or none."""
    low = high = False
    floor, ceiling = -_INFINITY, _INFINITY
    for others, lower, offset in partners:
        other = others[row]
        if other is None:
            continue
        if lower:
            ceiling = min(ceiling, other + offset)
            high = high or value - other > offset
        else:
            floor = max(floor, other - offset)
            low = low or other - value > offset
    if low and not high:
        return -1, floor
    if high and not low:
        return 1, ceiling
    return 0, value


def _first_at_least(ordered: "list[float]", value: float) -> int:
    """The first place in a rising list holding at least ``value`` (its length where none does): a binary search."""
    low, high = 0, len(ordered)
    while low < high:
        middle = (low + high) // 2
        if ordered[middle] < value:
            low = middle + 1
        else:
            high = middle
    return low


def _ranked(rows: "list[int]", values: "list[float | None]",
            slot: "list[int]") -> "tuple[list[int], list[float], list[int]]":
    """Rows (in rising row order) ranked by their numbers for `held_in_bounds`: (the row holding each place, the
    numbers in rising order, each row's place in a list of the column's length that every list of the column shares --
    each row is in one list a kind). The (value, row) pairs are sorted, so ties stand in row order."""
    pairs = sorted([(typing.cast(float, values[row]), row) for row in rows])
    holder = [row for _value, row in pairs]
    ordered = [value for value, _row in pairs]
    for at in range(len(holder)):
        slot[holder[at]] = at
    return holder, ordered, slot


def _traded(ranked: "tuple[list[int], list[float], list[int]]", row: int, other: int) -> None:
    """Two rows of a ranked list trade their numbers: each place's number stands, its holder changes."""
    holder, _ordered, slot = ranked
    first, second = slot[row], slot[other]
    holder[first], holder[second] = other, row
    slot[row], slot[other] = second, first


def _look(ranked: "tuple[list[int], list[float], list[int]]", row: int, value: float, side: int, reach: float,
          bounds: "list[tuple[list[float | None], bool, float]]", budget: "list[int]") -> int:
    """The row whose number, nearest the floor (``side`` -1) or the ceiling (1) at ``reach``, keeps ``row``'s bounds
    and with whose own bounds ``row``'s number keeps (-1 for none within `BOUND_LOOK` places and the budget)."""
    holder, ordered, _slot = ranked
    if not ordered:
        return -1
    step = 1 if side < 0 else -1
    near = _first_at_least(ordered, reach)
    # ...from a place or two before the floor or past the ceiling, so a sum rounded the other way is still read.
    at = max(0, near - 2) if side < 0 else min(len(ordered) - 1, near + 1)
    looked = 0
    while 0 <= at < len(ordered) and looked < BOUND_LOOK and budget[0] > 0:
        other = holder[at]
        if other != row and _keeps(ordered[at], row, bounds) and _keeps(value, other, bounds):
            return other
        at += step
        looked += 1
        budget[0] -= 1
    return -1


def held_in_bounds(drawn: Drawn, partners: "list[tuple[list[str], bool, float]]") -> int:
    """A drawn number column whose rows break a bound with an earlier column traded numbers until each keeps it.

    `partners` holds each bound with an earlier column of the twin: that
    column's cells, whether this column is the bound's lower number, and
    the offset. A row breaking a bound takes, of the rows whose number
    keeps the first row's bounds and which keep their own with the first
    row's number, the one whose number is nearest the floor or ceiling the
    bounds set -- looked for first among the rows whose earlier columns
    hold a number where the first row's do (the smokers, where years smoked
    bound an age: so the numbers within each gate's level stay that level's
    and its mean stands), then among every row. The two rows trade their
    cells, their states and their scores whole, so the column's cells,
    spikes and counts are the same multiset and every row that kept its
    bounds keeps them. Rows are mended in row order, each looking among at
    most `BOUND_LOOK` numbers a list and the column among at most
    `BOUND_BUDGET`. Returns the rows left breaking (none found to trade
    with). A fixed function of the cells; binary64 subtraction and
    comparison; no random source.
    """
    cells = drawn.cells
    rows = len(cells)
    values: "list[float | None]" = [_number(cell) if cell is not None else None for cell in cells]
    bounds: "list[tuple[list[float | None], bool, float]]" = []
    for others, lower, offset in partners:
        if len(others) != rows:
            raise RelationsError("The inside record's relations zone holds a bound between columns of another size.")
        bounds += [([_number(cell) for cell in others], lower, offset)]
    breaking = [row for row in range(rows) if values[row] is not None
                and not _keeps(typing.cast(float, values[row]), row, bounds)]
    if not breaking:
        return 0
    # Each row's pattern: which of its earlier columns hold a number (a bit a bound).
    pattern = [0 for _row in range(rows)]
    for bit in range(len(bounds)):
        read = bounds[bit][0]
        for row in range(rows):
            if read[row] is not None:
                pattern[row] = pattern[row] | (1 << bit)
    numbered = [row for row in range(rows) if values[row] is not None]
    every = _ranked(numbered, values, [0 for _row in range(rows)])
    grouped: "dict[int, list[int]]" = {}
    for row in numbered:
        if pattern[row] not in grouped:
            grouped[pattern[row]] = []
        grouped[pattern[row]] += [row]
    del numbered
    shared = [0 for _row in range(rows)]
    groups: "dict[int, tuple[list[int], list[float], list[int]]]" = {}
    for key in sorted(grouped):
        groups[key] = _ranked(grouped[key], values, shared)
    del grouped
    # A pattern's list stands until one of its rows trades with a row of another pattern; it is then read no more.
    stale: "set[int]" = set()
    frame = drawn.frame
    # ...a frame's scores and states traded with the cells where it holds them (a finished twin's column has none).
    scores = frame.scores if isinstance(frame.scores, list) and len(frame.scores) == rows else None
    states = frame.states if isinstance(frame.states, list) and len(frame.states) == rows else None
    left = 0
    budget = [BOUND_BUDGET]
    for row in breaking:
        value = typing.cast(float, values[row])
        if _keeps(value, row, bounds):
            continue
        side, reach = _side(value, row, bounds)
        if side == 0:
            left += 1
            continue
        mine = pattern[row]
        other = _look(groups[mine], row, value, side, reach, bounds, budget) if mine not in stale else -1
        if other < 0:
            other = _look(every, row, value, side, reach, bounds, budget)
        if other < 0:
            left += 1
            continue
        cells[row], cells[other] = cells[other], cells[row]
        values[row], values[other] = values[other], values[row]
        _traded(every, row, other)
        if pattern[other] == mine:
            if mine not in stale:
                _traded(groups[mine], row, other)
        else:
            stale = stale | {mine, pattern[other]}
        if scores is not None:
            scores[row], scores[other] = scores[other], scores[row]
        if states is not None:
            states[row], states[other] = states[other], states[row]
    return left


def bounded_partners(zone: "dict[str, object]") -> "dict[str, list[tuple[str, bool, float]]]":
    """For each column a bound holds as the later of its two in the zone's order: (the earlier column, whether this
    column is the lower number, the offset)."""
    found: "dict[str, list[tuple[str, bool, float]]]" = {}
    if "bounds" not in zone:
        return found
    place_of: "dict[str, int]" = {}
    entries = _list(_get(zone, "columns"))
    for place in range(len(entries)):
        place_of[_text(_get(_dict(entries[place]), "name"))] = place
    for bound in _list(zone["bounds"]):
        parts = _list(bound)
        if len(parts) != 3:
            raise RelationsError("The inside record's relations zone holds a bound another way; describe the table again.")
        lower, upper, offset = _text(parts[0]), _text(parts[1]), _float(parts[2])
        if lower not in place_of or upper not in place_of or lower == upper:
            raise RelationsError("The inside record's relations zone holds a bound on a column it does not draw.")
        later, earlier = (lower, upper) if place_of[lower] > place_of[upper] else (upper, lower)
        if later not in found:
            found[later] = []
        found[later] += [(earlier, later == lower, offset)]
    return found


# -- the fitting helpers another zone fits with (lane W5-F14's links zone) -------------------------------------------


def predictor(columns: "list[list[float]]", beta: "list[float]", rows: int) -> "list[float]":
    """The linear predictor of ``columns`` at ``beta`` over ``rows`` rows, the terms added in their order."""
    return _predictor(columns, beta, rows)


def information(columns: "list[list[float]]", weights: "list[float]") -> "tuple[list[list[float]], list[bool]]":
    """The ridged weighted information's lower factor and its dropped terms (a pivot under `_PIVOT` of its diagonal)."""
    return _cholesky(_ridged(_gram(columns, weights)))


def solved(lower: "list[list[float]]", dropped: "list[bool]", rhs: "list[float]") -> "list[float]":
    """The system of a lower factor solved for ``rhs``, a dropped term at nought."""
    return _solve(lower, dropped, rhs)


def dot(first: "list[float]", second: "list[float]") -> float:
    """The sum of the products, by `math.fsum`."""
    return _dot(first, second)


def mixed(value: int) -> int:
    """SplitMix64's finaliser of a whole number (`_mix`)."""
    return _mix(value)


def share_of(word: int) -> float:
    """A share strictly between nought and one from a 64-bit word (`_uniform`)."""
    return _uniform(word)


# -- THE IDENTITIES (lane STATS-B): one record-number column equal to another on the rows of some levels -------------
#
# WHAT IT CARRIES. Two columns the description holds as record numbers (made up in the twin, never a real one) can
# be one number on some rows of the real table: a policy's subscriber IS the patient exactly where the relationship
# is `Self`. Made up apart, the twin's two columns never met (the battery's accounts table: `self_subscriber_is_the_
# patient` 1.0 real, 0.0 twin, 0 of 9 runs). An IDENTITY is that rule as a model: the column, the one it equals,
# and the levels of one label column on whose rows it does -- every one of them on the fit's rows, and none of the
# other levels' rows -- or, where it holds on every row both hold a number, no label at all. No value: column names
# and the label's level spellings (the relations zone's own). HOW THE TWIN READS IT (`identities_held`, after every
# zone): on those rows the column is written as the other column's twin cell, a made-up number already, so the
# twin's cells stay made up and its two columns meet exactly where the real table's do.

IDENTITIES = "identities"
IDENTITY_LEAST_ROWS = 50
IDENTITY_LEVELS_MOST = 30


def identities_of(numbers: "dict[str, list[str]]", labels: "dict[str, list[str]]",
                  kept: "tuple[str, ...]" = ()) -> "list[dict[str, object]]":
    """The identities between the record-number columns `numbers` (their cells on the fit's rows, in the table's
    order), each by the label column of `labels` (cells on the same rows) whose levels part its rows exactly.

    A pair is an identity where its two cells are one text (both written) on at least `IDENTITY_LEAST_ROWS` rows,
    and either on every row where both are written (no label) or, for one label of at most
    `IDENTITY_LEVELS_MOST` levels, on every row of some of its levels and on none of the others'. The column the
    twin writes is the later of the two, unless it is one of `kept` (the column naming the person, which the twin
    never writes from another): then the earlier, and a pair of two kept columns is none. Each column equals at most
    one other. Deterministic. Raises nothing of its own.
    """
    names = [name for name in numbers]
    out: "list[dict[str, object]]" = []
    taken: "set[str]" = set()
    pairs: "list[tuple[str, str]]" = []
    for later in range(len(names)):
        for earlier in range(later):
            first, second = names[earlier], names[later]
            if second not in kept:
                pairs += [(second, first)]
            elif first not in kept:
                pairs += [(first, second)]
    for column, other in pairs:
        if column in taken or other in taken:
            continue
        own, theirs = numbers[column], numbers[other]
        both: "list[int]" = []
        equal: "list[bool]" = []
        for row in range(min(len(own), len(theirs))):
            if _bare(own[row]) and _bare(theirs[row]):
                both += [row]
                equal += [_bare(own[row]) == _bare(theirs[row])]
        met = sum(1 for each in equal if each)
        if met < IDENTITY_LEAST_ROWS:
            continue
        if met == len(both):
            out += [{"column": column, "equals": other, "by": "", "levels": []}]
            taken = taken | {column}
            continue
        found: "dict[str, object] | None" = None
        for label in labels:
            if label in (column, other):
                continue
            cells = labels[label]
            seen: "dict[str, list[int]]" = {}
            for at in range(len(both)):
                level = _bare(cells[both[at]]) if both[at] < len(cells) else ""
                if level not in seen:
                    seen[level] = [0, 0]
                seen[level][0] += 1
                seen[level][1] += 1 if equal[at] else 0
            if len(seen) > IDENTITY_LEVELS_MOST or len(seen) < 2:
                continue
            if all(seen[level][1] == 0 or seen[level][1] == seen[level][0] for level in seen):
                levels = sorted(level for level in seen if seen[level][1] > 0)
                if levels:
                    found = {"column": column, "equals": other, "by": label, "levels": levels}
                    break
        if found is not None:
            out += [found]
            taken = taken | {column}
    return out


def identities_held(rules: object, cells: "dict[str, list[str]]") -> "dict[str, list[str]]":
    """Each identity's column written as its other column's cell on the rows of its levels (every row both are
    written, where it names no label); only the columns that change. A rule naming a column `cells` does not hold is
    left out. Same rules and cells, same columns. Raises RelationsError on a damaged rule."""
    out: "dict[str, list[str]]" = {}
    for rule in _list(rules):
        entry = _dict(rule)
        column, other, label = _text(entry["column"]), _text(entry["equals"]), _text(entry["by"])
        levels = {_text(level) for level in _list(entry["levels"])}
        if column not in cells or other not in cells or (label and label not in cells):
            continue
        own = out[column] if column in out else cells[column]
        theirs = out[other] if other in out else cells[other]
        written = list(own)
        changed = False
        for row in range(min(len(own), len(theirs))):
            if label:
                if _bare(cells[label][row]) not in levels or not _bare(theirs[row]):
                    continue
            elif not (_bare(own[row]) and _bare(theirs[row])):
                continue
            if written[row] != theirs[row]:
                written[row] = theirs[row]
                changed = True
        if changed:
            out[column] = written
    return out
