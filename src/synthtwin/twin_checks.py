"""The five twin-versus-real checks a twin passes before it leaves the protected computer.

WHERE THIS RUNS. Inside the protected computer, where the real table and
its twin both exist: `python -m synthtwin.twin_checks REAL TWIN`. Both
files are read through the product's own reader (`reading.read_table`,
in groups of columns), so a twin is read the way its source was. The
checks compare the two tables and print COUNTS, RATES and a verdict:
never a cell of either table, never a row's place in a file and never a
person's key. Counts under 11 may be printed: the report is read inside
the protected computer and carries no value (the owner's ruling of
2026-11-18, question 3).

THE FIVE CHECKS.

- C1, exact row copy: twin rows equal to a real row on every column but
  the identifiers (a twin's identifiers are made up, and C4 reads them)
  once every cell is written in one normal spelling (a number at its own
  places, a date as year, month, day and clock, a label trimmed and
  folded, every spelling of "no value" one code). A row that is an entry
  of a list, a code and its name, copies nobody and is not measured; a row
  with a value few people share is judged by itself (`_check_rows`).
- C2, nearest-record distance, read on two columns or more: for up to
  `QUERY_ROWS` twin rows, the
  distance to the nearest row of one real half (numbers and dates in
  standard units, a label a mismatch of one, a missing value against a
  present one a mismatch of one), against up to `QUERY_ROWS` real rows'
  distances to the nearest row of the other half. At the fresh
  distances' 0.1st, 1st and 5th percentiles, the share of the twin's
  distances at or under each may pass the fresh share by no more than
  chance allows (`_closer_share`), each figure the average over
  `DISTANCE_SPLITS` splits of the real table in two (lane C2NAME); the
  percentiles themselves are printed beside it.
- C3, patient copy: twin patients of five rows or more whose readings,
  or whose dates, are a real patient's (each patient's rows taken as a
  set, so a copy in another order, or with its rows written twice,
  still counts), against the halves and against what chance makes of
  the real table's own rows dealt again among its patients
  (`_dealt_again`); and, in each column by itself that changes within a
  person -- codes, names, readings, dates --, twin patients, or stays,
  whose whole list of three different values or more is a real one's,
  against the real people who share one, and none allowed whose list no
  other person would come to by chance (`_check_lists`).
- C4, identifiers and dates: a twin cell of an identifier column equal
  to a real one of that column, read as one key (`parsing.merged_key`),
  a short list of persons' names among them (`a_listed_detail`) -- but
  a placeholder more than ten people share (a minus sign and at most
  three figures, a data warehouse's `-1`: the owner's ruling of
  2026-11-28, `_placeholders`), whose twin cells are counted apart; an
  age past 90 in a column named as an age; a text cell holding a
  person's details (the product's readers of names, telephone numbers,
  record numbers and addresses) equal to a real cell that 1 to 10
  people hold (a whole value eleven people share is what a description
  may publish: release 37), or holding one of the names or numbers of
  any such real cell in other words (`elements`); and rare real dates
  (held by 1 to 10 people) written into the twin more often than a
  fresh draw writes them (a made-up day landing on a real calendar day
  by chance is the fresh draw's too), a date read at its calendar day
  wherever the real cell has no clock.
- C5, rare combination: twin rows that hold a combination of the
  quasi-identifier columns (every label column, every column of numbers
  of few levels, the whole year of an age, the first three characters
  of a place) that only one real person holds; in a table of several rows
  a person, of the columns that say something of the person (`_alike`).

THE PERSON'S ANSWERS (lane CHECK, plans P4-D680 to P4-D683). `Lactated
Ringers` has the form of a person's name, and a check that refused every
twin of a table of medicines would soon be read by nobody. So C4 believes
three things together: what the person answered of a column, in the
questions file bound to this very table (`answers_about`); whether its
name-like values hold common given names, titles, degrees or initials
(`_names_persons`); and how many people hold a value. A column of persons
is an identifier whatever was answered, and so is one whose values are one
person's each; no answer frees a postal code. In a column of names of
things the contacts, the long numbers, the relatives, the given names and
the dates are still sought, cell by cell (`_things_held`), and the report
names the column and asks for one more look (`things_said`).

THE YARDSTICK IS A FRESH HALF, NEVER A CONSTANT. Chance makes copies:
two people share a common combination, a round number, a calendar day.
So C1, C3, C5 and the dates of C4 compare the twin with the real table
split in two halves by person (`seed`): each half plays a fresh draw
against the other. The twin's matches against each half are counted
beside each half's matches against the other, rate for rate, so a
reference of the same size stands behind both numbers; a copied row
lies in one half and is counted there. The allowance over the fresh
rate is 1 per 10,000 rows plus three standard errors of the two rates;
C1 drops the 1 per 10,000 where a column of numbers is written with
more than two decimals, as a table of measurements is, where chance
makes no exact copy. C3 allows no more than the halves' own rate and
its spread, or, where it is wider, what chance makes of the real
table's own rows dealt again among its patients (`_dealt_again`,
release 37's lane PRIVACY: a FRESH REAL SAMPLE of the type battery's
clinical and flowsheet tables, drawn again from their grammar at six
other seeds and read as the twin, failed the halves' rule alone 8 times
in 12 -- a patient's five common readings, `59 %` to `72 %`, are
another's by chance, and the halves, each against a reference of half
the table, see too few pairs to meet one). C2's yardstick is the real
table itself: each real row's nearest other real row. A date column that
fails at the one split is read against nine readings of the fresh halves
(`_dates_moved`, plan P4-D688): one split rests on few people's dates.
C4's identifiers, ages and details allow none.

THE SEAM FOR THE INSIDE RECORD. Which column is the person, which are
identifiers, dates, ages and places is a `Plan`. `run_checks` reads one
from the real table with the product's readers of names and cells; a
caller that already holds the decisions (a record of the description)
hands it a plan made by `plan_from_roles` instead, and nothing else
changes.

THE QUARANTINE (`release`). A twin that fails is moved into a
quarantine folder the person names, never into the folder it would
have been released to, with its check report beside it; a twin that
passes is moved into the release folder. Up to `REDRAWS_MOST` redraws
are asked of a caller's `Redraw`, each new twin checked again. The
command line offers the quarantine; a redraw of only the failing rows
or patients needs the generator and is not built here.

ZONE AND REACH. A module of zone D: it reads the person's files only
through `reading`, writes only its report and moves only the twin it
was given, imports no random source (the halves and the rows it reads
come from a fixed integer mix of the seed, `_mix`), and every number it
prints is a count, a quotient of counts or a distance computed in an
order written out.
"""

import argparse
import dataclasses
import json
import math
import os
import pathlib
import sys

from synthtwin import asking, date_counts, errors, given_names, inside_text, parsing, reading, taxonomy
from synthtwin.paths import PathValidationError, validate_local_path

# The kinds a column is read as.
KIND_IDENTIFIER = "identifier"
KIND_DATE = "date"
KIND_NUMBER = "number"
KIND_LABEL = "label"
KIND_TEXT = "text"
KINDS = (KIND_IDENTIFIER, KIND_DATE, KIND_NUMBER, KIND_LABEL, KIND_TEXT)
# Two more roles a caller may give: a column of numbers named as an age,
# and an identifier column holding a place; and the person's answer that
# a column is no identifier.
ROLE_AGE = "age"
ROLE_PLACE = "place"
ROLE_NOT_IDENTIFIER = "not identifier"
ROLES = KINDS + (ROLE_AGE, ROLE_PLACE, ROLE_NOT_IDENTIFIER)

# A column of at most this many different present values is a label
# column: compared in C2 as equal or not, and part of C5's combination.
LABEL_LEVELS_MOST = 100
# The share, in thousandths, of the cells read that must read as dates,
# or as numbers, for a column to be read so.
READING_SHARE = 900
# The present cells read to decide a kind, spread evenly over the rows.
KIND_SAMPLE = 2000
# A text column whose different values cover this share of its present
# cells, in thousandths, is read as keys.
KEY_LIKE_SHARE = 900
# The share, in thousandths, of the different present cells read that
# must hold a person's details for a text column to be read as an
# identifier, and how many different cells are read.
DETAILS_SHARE = 500
DETAILS_SAMPLE = 400
# C3 reads patients of at least this many rows.
PATIENT_ROWS_LEAST = 5
# C3's chance yardstick (`_dealt_again`, release 37): the rounds in which the
# real patients' rows are dealt again among them, and the salt of the mix.
SHUFFLE_ROUNDS = 8
_SHUFFLE_SALT = 0x5C3A11D
# The one-sided tail a chance count is read at (`_chance_count_at_most`): the
# normal law's past `NOISE_ERRORS` standard errors, and a bound on the count.
_CHANCE_TAIL = 0.00135
_CHANCE_POISSON_MOST = 100.0
_CHANCE_TERMS_MOST = 1000
# C4: an age above this, in a column named as an age, is past the top
# code (the product writes an age past 89 as 90).
AGE_TOP = 90
# C4: a real date held by at most this many people is a rare one.
RARE_HOLDERS_MOST = 10
# ...and a day this many of the twin's own people hold is judged once, not
# once a person: five times as many as may hold a rare one (`_crowded_days`,
# plan P4-D739).
CROWDED_PEOPLE = 5 * RARE_HOLDERS_MOST
# C4: A PLACEHOLDER OF AN IDENTIFIER COLUMN (lane CAT-D, the owner's ruling of 2026-11-28): a cell written as a minus
# sign and one to `PLACEHOLDER_FIGURES` figures (a data warehouse's `-1` unknown) that more than `RARE_HOLDERS_MOST`
# people hold -- rows, in the person's own column and where none names one -- names no person; the twin may write it
# as written, and C4 counts its cells apart, never as a real identifier. A column writing more than
# `PLACEHOLDERS_MOST` such values holds none.
PLACEHOLDER_FIGURES = 3
PLACEHOLDERS_MOST = 5
# C2: the twin rows, and the real rows, whose nearest record is sought.
QUERY_ROWS = 20000
# C2: the rows read on each side of a row's place in one sorted probe,
# and the probes, each a sorted order of the real rows.
PROBE_WINDOW = 10
PROBES = 5
# C2: the percentiles of the fresh half's distances, in thousandths, at
# which the twin's distances are read.
DISTANCE_POINTS = (1, 10, 50)
# C2: the splits of the real table in two by person its readings are averaged over (lane C2NAME): one split's own
# realization moved the fresh share by about as much as the twin's own sampling did.
DISTANCE_SPLITS = 3
# The allowance over a fresh half's rate: one row in this many.
MARGIN_ROWS = 10000
# Standard errors of the two rates added to the allowance.
NOISE_ERRORS = 3
# A column of numbers written with more than this many decimals, in at
# least half of its numbers, is one where chance makes no exact copy.
CHANCE_DECIMALS = 2
# C4's elements of a text cell (`elements`): the most words of a run of
# capitalised words read as one element, the marks set aside around a
# word, the marks that may part the figures of one number and how many of
# them may stand together.
ELEMENT_WORDS_MOST = 4
_WORD_MARKS = ".,;:!?()[]{}<>\"'`*|/\\"
_FIGURE_MARKS = " -./()+"
_FIGURE_GAP_MOST = 2
# What a text typed in a column of values stands among (`_among`), as a line of C4 names it.
AMONG_NUMBERS = "numbers"
AMONG_DATES = "dates"
AMONG_TIMES = "times"
# ...and one cell in how many may be a text in a column of nothing but values (the share the describing step reads
# numbers and dates by, `minimum_parse_rate`).
TEXTS_ONE_IN = 100
# The units a result of seven figures or more is counted in (`_a_long_result`), a slash and what it is counted by after
# them or not (`copies/mL`). `cell` is none: it is a telephone's word.
_COUNTED_IN = frozenset({"u", "iu", "miu", "ui", "unit", "units", "cells", "copies", "cfu"})
# The marks an amount takes before its number and behind it (`_an_amount`).
_BEFORE_AN_AMOUNT = "<>=\u2264\u2265~\u2248\u00b1$\u20ac\u00a3\u00a5 "
_BEHIND_AN_AMOUNT = "%*+ "
# The words that say whose a number is, however short it is, and the figures of one that says so behind any word, since
# each hospital, ward and study has an abbreviation of its own (`_says_whose`; plans P4-D741 and P4-D743).
_WHOSE_NUMBER = frozenset({
    "chart", "record", "ssn", "acct", "account", "id", "case", "visit", "encounter", "accession", "specimen", "sample", "serial",
    "policy", "member", "subscriber", "license", "licence", "plate", "patient", "pt", "subject", "participant",
})
_FIGURES_OF_A_KEY = 4
# What an e-mail address is written with beside letters and figures, and how long a social security number with its marks
# is (`_contacts_in`).
_ADDRESS_MARKS = "._%+-"
_SOCIAL_SECURITY_LONG = 11
# C2: an exponent of two past which a twin's value is read as off the
# real column's scale altogether (`_encoded`).
_SCALED_MOST = 1000
# The most redraws `release` asks for.
REDRAWS_MOST = 3
# The seed of the halves when none is given.
DEFAULT_SEED = 1

# NAMES OF THINGS (lane CHECK, plan P4-D681): the different values of a
# column read, at most, to tell names of persons from names of things.
NAMES_READ_MOST = 2000
# A column names persons where three of its name-like values or more hold a
# common given name (`given_names`) and they are one in twenty of those
# values, or stand on half of their rows; or where most of its values look
# like names and one in ten of them holds one, be it one alone. MEASURED on
# the public tables: of 40 columns of names of things (medicines, routes,
# diagnoses, operations, lines, tests, makers) none holds one in more than
# 25 of a thousand, 35 hold none.
GIVEN_NAMES_LEAST = 3
GIVEN_NAMES_ONE_IN = 20
GIVEN_NAMES_ONE_IN_A_LIST = 10
# ...or where this many names or more are read and most of their rows stand
# on a name one person alone holds, as a list of patients does.
NAMES_ALONE_LEAST = 20
_DEGREES = ("md", "do", "rn", "np", "pa", "phd", "crna", "aprn", "dds", "dmd", "dpm", "fnp", "cnm", "mbbs", "pharmd")
# A KEY'S NAME THAT SAYS A CATALOGUE'S ENTRY (plan P4-D682): the words, in
# several languages, that name what a published list numbers -- medicines,
# diagnoses, procedures, tests, coding systems, genes, organisms, vaccines,
# foods, a form's questions, routes and language -- and never a person, a
# place, a device, an account, a record or a visit; a word is read without
# its closing `s` too. A column named as a key and answered a code is freed
# only where every word of its name is one of these, a key's suffix or a
# code's kind (`taxonomy`), AND its values are shared as a list's are
# (`_shared_as_codes`). A word on no list keeps the column an identifier, as
# before.
CATALOGUE_WORDS = frozenset({
    "medication", "med", "medicine", "medicament", "medicamento", "medikament", "medikamente", "farmaco", "farmaci",
    "drug", "ingredient", "generic", "formulary", "ndc", "atc", "rxnorm", "rxcui", "vaccine", "vacuna", "vacina",
    "impfstoff", "cvx", "diagnosis", "diagnoses", "diag", "diagnostic", "diagnostico", "diagnose", "diagnosen", "dx", "icd",
    "snomed", "mesh", "concept", "condition", "symptom", "finding", "procedure", "procedimiento", "procedimento",
    "prozedur", "proc", "px", "hcpcs", "opcs", "drg", "test", "lab", "analyte", "component", "loinc", "assay", "examen",
    "exame", "esame", "prueba", "item", "itemid", "measurement", "observation", "gene", "geneid", "snp", "rsid", "ensembl",
    "entrez", "allele", "phenotype", "hpo", "omim", "orpha", "mondo", "organism", "taxon", "species", "antibiotic",
    "allergen", "allergy", "food", "nutrient", "question", "answer", "scale", "route", "frequency", "freq", "form",
    "strength", "severity", "stage", "grade", "outcome", "ethnicity", "gender", "language", "marital", "specialty",
})
# C4: a name that says a postal code, and the share, in thousandths, of its
# different values that must be written as one (`_holds_postal_codes`).
POSTAL_WORDS = frozenset({"zip", "zips", "zipcode", "zipcodes", "zcta", "postal", "postalcode", "postcode", "postcodes",
                          "plz", "cep"})
POSTAL_SHARE = 500
# A column answered a measurement whose cells hold two whole numbers (an
# Apgar score `8/9`, the nodes `2/13`): figures a number has at most, and
# what shows a calendar instead -- the share of such cells, in thousandths,
# that can be a month and a day in one order, and the share each of the days
# 1 to 28 holds at least (`_two_numbers_a_cell`).
PAIR_FIGURES_MOST = 4
CALENDAR_SHARE = 980
CALENDAR_DAYS_EACH = 28
CALENDAR_DAY_SHARE = 10
# A value written as a serial number or as a long number is a code where
# this many times as many of the column's values, as long as it, are
# written as neither (47 of 1,930 procedure codes of seven characters).
CODES_A_SERIAL = 9
# C1: a row of a table is an entry of a list (a code and its name) where
# half of the fresh rows or more are made of values the other half holds,
# and this share of them, in thousandths, are whole rows of it.
ENTRY_SHARE = 900
# C2 is read on this many columns or more: one column is not a row.
DISTANCE_COLUMNS_LEAST = 2
# C3's whole lists: the least different items a list holds, and the most a
# short one does, which chance and a routine make in two people; a list is
# one person's own where chance would make a list so improbable in fewer
# twins than this, one in a thousand (`_lists_of_one`); and how many lists
# are asked that, at most.
LIST_ITEMS_LEAST = 3
LIST_ITEMS_SHORT = 4
LIST_CHANCE = 0.001
# ...the share of the values of a column, in thousandths, that follow from
# the one on the person's row before where it only counts rows.
COUNTED_NEXT = 980
LISTS_ASKED_MOST = 100
# ...and the columns read, at most, as numbering a person's stays.
STAY_COLUMNS_MOST = 2
# C3, C5: how much more alike the rows of one person are than rows of two,
# in thousandths, for a column to say something of the person, read on
# about this many people, this many rows each at most.
OF_THE_PERSON_SHARE = 250
ALIKE_PEOPLE = 2000
ALIKE_ROWS = 50
# C5: the rows a person, on average, from which a table is a list of rows
# about each person and its columns are told apart so.
LISTED_ROWS_LEAST = 5
# C5: the splits of the people a table of several rows a person is read at
# again where one split fails the twin.
COMBINATION_SPLITS = 5
# C4: the most words a person's name has, and the fewest characters a record
# number, to be sought in the twin's columns that do not hold them.
ELSEWHERE_WORDS_MOST = 8
ELSEWHERE_FIGURES_LEAST = 6
# C4: the weeks a date is moved by, back and on, to read what chance makes
# of dates like it: a column's (`_dates_moved`), a text's (`_dated_met`).
WEEKS_MOVED = 4
TEXT_WEEKS_MOVED = 12
# ...and how many times as many must meet a real text on the same day of other
# months or years for a column's dates to be one calendar's (`_calendars`).
CALENDAR_TIMES = 3

# C2's encoding: a value in standard units times `_SCALE`, around the
# middle of an unsigned 16-bit range; its top is "no value".
_SCALE = 2048
_MIDDLE = 32768
_TOP = 65534
_NO_VALUE = 65535
# C2's label codes in one byte: an unseen label of the twin, no value.
_UNSEEN_LABEL = 254
_NO_LABEL = 255
# C2's probe keys: a block of labels above a place on a projection.
_BLOCK_MASK = (1 << 31) - 1
_PLACE_BITS = 24
_PLACE_MIDDLE = 1 << 23
_PLACE_TOP = (1 << 24) - 1
_WEIGHT_TOP = 1024
_PLACE_SHIFT = 13
# C2's distances are summed in whole numbers, one mismatch the square of
# `_SCALE`; a query no candidate was measured against yet stands past any.
_MISMATCH = _SCALE * _SCALE
_FAR = 1 << 62
# C2: a row's key in a probe above its own number, one whole number sorted.
_ROW_BITS = 40
_ROW_MASK = (1 << _ROW_BITS) - 1
_MASK = (1 << 64) - 1
_NOT_TEXT = "a cell must be text"
# One code for every spelling of "no value".
_MISSING = "\x00no value"
# The money marks `read_number` reads off in front of an amount's figures:
# the dollar, the euro, the pound and the yen.
_MONEY_MARKS = ("$", "€", "£", "¥")
_SECONDS_A_DAY = 86400
# A memo's largest size: a column of many different values is not held
# twice.
_MEMO_MOST = 200000
# THE REPORT'S NAME, the twin's own stem, `-checks` and a text ending,
# joined where it is written: the report is no file of the three
# commands' run (profile, generate, validate), whose files the claim
# inventory counts from the constants that name them, as the private
# report's name is joined in `cli`.
_CHECKS_WORD = "checks"


def report_name(twin_name: str) -> str:
    """The name of the checks' report beside a twin of this name: its stem, `-checks`, a text ending.

    Guarantees: a fixed function of the name. Raises TypeError for a
    name that is not text. No I/O.
    """
    if not isinstance(twin_name, str):
        raise TypeError(_NOT_TEXT)
    return pathlib.Path(twin_name).stem + "-" + _CHECKS_WORD + "." + "txt"

# C2: a query no candidate was measured against yet.
_NONE_FOUND = -1.0
# C5: a combination more than one person holds.
_SEVERAL = -1
# The rows of a column read at a time (`_read_cells`).
_ROWS_AT_A_TIME = 50000
# The salt of the mix the people read for `_alike` are chosen by.
_ALIKE_SALT = 5
# C2: added to the seed for the half each twin person reads.
_TWIN_SALT = 0x5DEECE66D


def _digest(text: str) -> int:
    """A fixed whole number for a text: the same text gives the same number in every run.

    Python's own hash of a text changes from one run to the next, so the
    text's UTF-8 bytes are hashed as a tuple of small whole numbers,
    whose hash is fixed. Two different texts give two different numbers
    except by a chance of about one in 2 ** 64 a pair.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return hash(tuple(bytes(text, "utf-8")))


_MISSING_DIGEST = _digest(_MISSING)


def _mix(value: int) -> int:
    """The 64-bit SplitMix64 finaliser of a whole number: a fixed, well-spread function, no random source."""
    mixed = (value + 0x9E3779B97F4A7C15) & _MASK
    mixed = ((mixed ^ (mixed >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    mixed = ((mixed ^ (mixed >> 27)) * 0x94D049BB133111EB) & _MASK
    return mixed ^ (mixed >> 31)


def _half_of(seed: int, unit: int) -> int:
    """Which half, 0 or 1, the person or row numbered `unit` falls in under `seed`."""
    return _mix(((seed * 0x100000001B3) & _MASK) ^ unit) >> 63


def _day_number(year: int, month: int, day: int) -> int:
    """Days from 1970-01-01 to a date of the proleptic Gregorian calendar."""
    shifted = year - 1 if month <= 2 else year
    era = shifted // 400
    year_of_era = shifted - era * 400
    month_place = (month + 9) % 12
    day_of_year = (153 * month_place + 2) // 5 + day - 1
    day_of_era = year_of_era * 365 + year_of_era // 4 - year_of_era // 100 + day_of_year
    return era * 146097 + day_of_era - 719468


def _all_figures(text: str) -> bool:
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not text:
        return False
    for character in text:
        if not "0" <= character <= "9":
            return False
    return True


def _pieces(text: str, mark: str) -> "list[str]":
    """The text cut at every `mark`."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(mark, str):
        raise TypeError(_NOT_TEXT)
    return text.split(mark)


def _clock_seconds(text: str) -> "int | None":
    """Seconds past midnight of a clock `9:15`, `09:15:30`, `09:15:30.250`, `9:15 PM` or `09:15Z`, or None."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = parsing.folded(text)
    meridiem = ""
    if body[-2:] in ("am", "pm"):
        meridiem = body[-2:]
        body = parsing.trimmed(body[:-2])
    elif body[-1:] == "z":
        body = body[:-1]
    parts = _pieces(body, ":")
    if len(parts) < 2 or len(parts) > 3:
        return None
    if len(parts) == 3:
        parts = [parts[0], parts[1], _pieces(parts[2], ".")[0]]
    for part in parts:
        if not _all_figures(part) or len(part) > 2:
            return None
    hour = int(parts[0])
    minute = int(parts[1])
    second = int(parts[2]) if len(parts) == 3 else 0
    if meridiem:
        if not 1 <= hour <= 12:
            return None
        hour = hour % 12 + (12 if meridiem == "pm" else 0)
    if hour > 23 or minute > 59 or second > 59:
        return None
    return hour * 3600 + minute * 60 + second


@dataclasses.dataclass(frozen=True)
class DateRead:
    """A date cell read: its normal spelling, its day (from 1970-01-01) and its second of the day, -1 with no clock."""

    spelling: str
    day: int
    second: int


_TWO_FIGURE_MEMBERS = (
    "two-digit-month-first-date",
    "two-digit-day-first-date",
    "dotted-two-digit-month-first-date",
    "dotted-two-digit-day-first-date",
)


def _two_figure_date(body: str) -> "tuple[int, int, int] | None":
    """A date written with a two-figure year (`3/14/21`, `14/03/21`, `14.03.21`) as its year, month and day, read by
    the first of the product's two-figure members that reads it (`parsing.parse_datetime`, in their own window), or
    None (lane FIXF1)."""
    for member in _TWO_FIGURE_MEMBERS:
        found = parsing.parse_datetime(body, member)
        if found is not None and len(found[0]) >= 10:
            return int(found[0][0:4]), int(found[0][5:7]), int(found[0][8:10])
    return None


def read_date(text: str) -> "DateRead | None":
    """A date, or a date with its clock, read into one normal spelling; None for any other cell.

    Dates are the forms `parsing.date_parts` reads (`2031-03-14`,
    `2031/03/14`, `03/14/2031`, `03-14-2031`) and, since lane FIXF1, a
    date written with a two-figure year (`3/14/21 7:05`, `14.03.21`),
    read by the product's two-figure members (`_two_figure_date`) alike
    on both sides: before, a perioperative record's stamps written so
    were read as identifiers, so a made-up stamp equal to a real one by
    chance failed C4 as a real identifier does; a clock after a space or
    a `T` or none (`_clock_seconds`). MIDNIGHT IS THE DAY ITSELF (the
    batch 4w Codex review, item 5): a clock of `00:00` or `00:00:00`
    reads as no clock, so `2031-03-14 00:00:00` and `2031-03-14` are one
    date (a twin repeating real days with midnight added was read as
    holding none of them). Guarantees: a fixed function of the text.
    Raises TypeError for a cell that is not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    body = parsing.trimmed(text)
    clock = ""
    for place in range(len(body)):
        if body[place] == " " or (body[place] == "T" and place == 10):
            clock = parsing.trimmed(body[place + 1:])
            body = body[:place]
            break
    parts = parsing.date_parts(body)
    if parts is None:
        two_figure = _two_figure_date(body)
        if two_figure is None:
            return None
        parts = ("", two_figure[0], two_figure[1], two_figure[2])
    year = parts[1]
    month = parts[2]
    day = parts[3]
    second = -1
    if clock:
        found = _clock_seconds(clock)
        if found is None:
            return None
        second = found if found > 0 else -1
    spelling = f"{year:04d}-{month:02d}-{day:02d}"
    if second >= 0:
        spelling = spelling + f" {second}"
    return DateRead(spelling, _day_number(year, month, day), second)


@dataclasses.dataclass(frozen=True)
class NumberRead:
    """A number cell read: its normal spelling, its value and the decimals it was written with."""

    spelling: str
    value: float
    decimals: int


def read_number(text: str) -> "NumberRead | None":
    """A number in figures, read into one normal spelling at its own places; None for any other cell.

    The cell's core (`parsing.number_core`: brackets, minus signs and
    group marks read) must be a sign or none, figures, a point and
    figures or none, and an exponent or none. The normal spelling drops
    a plus sign, the zeros that open the whole part and the zeros that
    close the fraction, so `007.50` and `7.5` are one number. AN
    EXPONENT IS WRITTEN OUT (the batch 4w Codex review, item 18): its
    figures with the point moved by it (`_point_moved`), so `1e3`,
    `1.0E+03` and `1000` are one spelling, `1000`, and `1.999e-6` is
    `0.000001999`, its decimals the written-out fraction's. AN AMOUNT AND
    A SHARE ARE NUMBERS (lane ZOO-X): one money mark of `_MONEY_MARKS`
    after the sign and one percent sign at the end are read off, so
    `$1,234.56`, `($45.00)` and `45.5%` read as 1234.56, -45 and 45.5.
    Guarantees: a fixed function of the text. Raises TypeError for a
    cell that is not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    core = parsing.number_core(text)
    sign = ""
    if core[:1] in ("+", "-"):
        sign = core[:1]
        core = core[1:]
    # Read as anything but numbers, a column of charges -- nearly every
    # cell different -- was read as keys, and C4 counted every amount a
    # twin happened to share with the real column as a copied identifier:
    # 3,857 of 20,000 cells on a charges column, the twin quarantined.
    if core[:1] in _MONEY_MARKS:
        core = core[1:]
    if core[len(core) - 1 : len(core)] == "%":
        core = core[: len(core) - 1]
    mantissa = core
    exponent = ""
    for mark in ("e", "E"):
        pieces = _pieces(mantissa, mark)
        if len(pieces) == 2:
            mantissa = pieces[0]
            exponent = pieces[1]
        elif len(pieces) > 2:
            return None
    if exponent:
        figures = exponent[1:] if exponent[:1] in ("+", "-") else exponent
        if not _all_figures(figures):
            return None
    pieces = _pieces(mantissa, ".")
    if len(pieces) > 2:
        return None
    whole = pieces[0]
    fraction = pieces[1] if len(pieces) == 2 else ""
    if not whole and not fraction:
        return None
    if (whole and not _all_figures(whole)) or (fraction and not _all_figures(fraction)):
        return None
    written = (whole or "0") + "." + (fraction or "0") + ("e" + exponent if exponent else "")
    value = float(written)
    if not math.isfinite(value):
        return None
    if sign == "-":
        value = -value
    kept_whole = whole
    kept_fraction = fraction
    if exponent:
        kept_whole, kept_fraction = _point_moved(whole, fraction, exponent, value)
    decimals = len(kept_fraction)
    kept_whole = _without_opening_zeros(kept_whole)
    kept_fraction = _without_closing_zeros(kept_fraction)
    spelling = (kept_whole or "0") + ("." + kept_fraction if kept_fraction else "")
    if sign == "-" and spelling != "0":
        spelling = "-" + spelling
    return NumberRead(spelling, value, decimals)


def _point_moved(whole: str, fraction: str, exponent: str, value: float) -> "tuple[str, str]":
    """A number written with an exponent written out without one: its whole part's figures and its fraction's, the point moved by the exponent (`1.5`, `e3`: `1500` and none; `2`, `e-3`: `0` and `002`).

    A value that reads as zero is `0` and no fraction, whatever its
    exponent (so `0e999999` builds no long text). Any other finite value
    moves the point at most about 330 places past its figures, so the
    text built is short. Raises TypeError for a part that is not text.
    No I/O.
    """
    if not isinstance(whole, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(fraction, str):
        raise TypeError(_NOT_TEXT)
    if not isinstance(exponent, str):
        raise TypeError(_NOT_TEXT)
    if value == 0.0:
        return "0", ""
    figures = whole + fraction
    point = len(whole) + int(exponent)
    if point <= 0:
        return "0", "0" * (-point) + figures
    if point >= len(figures):
        return figures + "0" * (point - len(figures)), ""
    return figures[:point], figures[point:]


def _without_opening_zeros(figures: str) -> str:
    """Figures without the zeros that open them, one figure kept at the least (`007` is `7`, `000` is `0`)."""
    if not isinstance(figures, str):
        raise TypeError(_NOT_TEXT)
    start = 0
    while start < len(figures) - 1 and figures[start] == "0":
        start += 1
    return figures[start:]


def _without_closing_zeros(figures: str) -> str:
    """Figures without the zeros that close them (`500` is `5`, `000` is none)."""
    if not isinstance(figures, str):
        raise TypeError(_NOT_TEXT)
    end = len(figures)
    while end > 0 and figures[end - 1] == "0":
        end -= 1
    return figures[:end]


def a_persons_detail(text: str) -> bool:
    """Whether a cell holds a person's details by the product's readers.

    A person's name written whole (`taxonomy.a_persons_name`), identifier
    words inside it (`taxonomy.identifier_words_form`: a telephone
    number, a record number, a date beside words, an address), a social
    security number, a network address, a device's identifier or a
    serial number. Guarantees: a fixed function of the text. Raises
    TypeError for a cell that is not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return bool(
        taxonomy.a_persons_name(text)
        or taxonomy.identifier_words_form(text)
        or taxonomy.social_security_form(text)
        or taxonomy.a_network_address(text)
        or taxonomy.a_device_identifier(text)
        or taxonomy.a_serial_number(text)
    )


def a_listed_detail(text: str) -> bool:
    """Whether a value of a short category list holds a person's details (the batch 4w Codex review, item 3).

    A column of at most `LABEL_LEVELS_MOST` different values was read as
    labels before its values were looked at, so three persons' names
    cycled over 20,000 rows under a neutral heading went out unchanged
    with C4 not measured. Its values are read by the readers
    `a_persons_detail` reads a text cell with, two of them narrowed to a
    list's own words: the identifier words read without a month and a
    day (`taxonomy.identifier_words_form` with its dates set aside: a
    list of days is the dates' to read), and a name written whole
    (`taxonomy.a_persons_name`) only where none of its words is a role, a
    service, a source or a flag of the product's closed lists
    (`taxonomy.an_ordinary_family_name`): `Talvo Brisk` is a name;
    `Intensive Care`, `Day Unit`, `Not Recorded` and `Never Smoker` are
    labels. A STATED FALSE ALARM: two capitalised words that none of
    those lists holds (`Left Arm`, `Blue Cross`) read as a name too; the
    person's answer that the column is no identifier
    (`--not-identifier`) sets it aside. Guarantees: a fixed function of
    the text. Raises TypeError for a value that is not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return bool(
        taxonomy.identifier_words_form(text, False)
        or taxonomy.social_security_form(text)
        or taxonomy.a_network_address(text)
        or taxonomy.a_device_identifier(text)
        or taxonomy.a_serial_number(text)
        or (taxonomy.a_persons_name(text) and taxonomy.an_ordinary_family_name(text))
    )


# WHAT ONE VALUE OF A COLUMN THE PERSON RELEASED SHOWS (`_shown_by`).
_SHOWS_NOTHING = ""
_SHOWS_A_NAME = "a name by its form alone"
_SHOWS_INITIALS = "a name's initials"
_SHOWS_A_GIVEN_NAME = "a common given name"
_SHOWS_A_DAY = "a month and a day"
_SHOWS_FIGURES = "a serial number or a long number"
_SHOWS_A_DETAIL = "a person's detail"
_SHOWN_NAMES = (_SHOWS_A_NAME, _SHOWS_INITIALS, _SHOWS_A_GIVEN_NAME)
_INITIALS_FORMS = (taxonomy.WORDS_INITIALS, taxonomy.WORDS_FAMILY_AND_INITIAL)
_NAME_FORMS = _INITIALS_FORMS + (taxonomy.WORDS_TITLE, taxonomy.WORDS_FAMILY_AND_GIVEN)
# The last letter of the Latin alphabet's own blocks (`_holds_a_given_name`).
_LAST_LATIN_LETTER = "\u024f"
_FORMS_BEHIND_A_NAME = (taxonomy.WORDS_RELATIVE_NAME, taxonomy.WORDS_AGE_PAST_89)
# ...and the forms its numbers make, which point to one person whatever the words around them (`_points_at_one`).
_FORMS_OF_NUMBERS = (taxonomy.WORDS_MONTH_AND_DAY, taxonomy.WORDS_TELEPHONE, taxonomy.WORDS_FIGURES, taxonomy.WORDS_NETWORK_ADDRESS,
                     taxonomy.WORDS_COORDINATE_PAIR, taxonomy.WORDS_AGE_PAST_89)
# What stands beside the figures of a date and never of a fraction alone; a
# hyphen does too, where a figure stands beyond it (`_beside_a_date`).
_BESIDE_A_DATE = "0123456789/."


def _shown_by(text: str) -> str:
    """What one value of a column the person released shows, a name's form told apart from a person's name (lane CHECK, plan P4-D681).

    A person's detail: a contact, a number inside words, an address, a
    relative's name, an age past 89, a title that a name follows
    (`_a_title_believed`). A serial number or a long number alone. A
    common given name inside a name. A month and a day among words. A
    name by its form alone, or by its initials: two capitalised words, a
    comma between them, which `Heart Rate`, `Lactated Ringers` and
    `Anemia, Unspecified` have as much as a person. THE FORM HIDES
    NOTHING: `taxonomy.identifier_words_form` names the first form it
    meets, a name's before a relative's and an old age's, so a value
    read so is read again without the marks of a name. Guarantees: a
    fixed function of the text. Raises TypeError for a value that is not
    text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if taxonomy.social_security_form(text) or taxonomy.a_network_address(text) or taxonomy.a_device_identifier(text):
        return _SHOWS_A_DETAIL
    form = taxonomy.identifier_words_form(text, False)
    if taxonomy.a_serial_number(text) or (form == taxonomy.WORDS_FIGURES and _all_figures(text.strip())):
        return _SHOWS_FIGURES
    if form and form not in _NAME_FORMS:
        return _SHOWS_A_DETAIL
    if form and (
        _a_titled_name(text)
        or taxonomy.identifier_words_form(_without_name_marks(text), False) in _FORMS_BEHIND_A_NAME
    ):
        return _SHOWS_A_DETAIL
    if taxonomy.reads_as_a_given_name(text) or (form and _holds_a_given_name(text)):
        return _SHOWS_A_GIVEN_NAME
    if taxonomy.identifier_words_form(text) == taxonomy.WORDS_MONTH_AND_DAY:
        return _SHOWS_A_DAY
    if form in _INITIALS_FORMS:
        return _SHOWS_INITIALS
    if taxonomy.a_persons_name(text):
        return _SHOWS_INITIALS if _opens_with_an_initial(text) else _SHOWS_A_NAME
    return _SHOWS_A_NAME if form else _SHOWS_NOTHING


def _opens_with_an_initial(text: str) -> bool:
    """Whether a text's first word is one letter and its point (`T. Brisk`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    words = text.split()
    return bool(words) and len(words[0]) == 2 and words[0][1] == "." and _a_cased_letter(words[0][0])


def _a_fraction_alone(text: str) -> bool:
    """Whether the only month and day a text shows is a proper fraction of two single figures (`Laceration 2/3 of the depth`, `Dextrose 5%-1/2 saline`): a figure, a slash and a greater one, no figure and no mark of a date beside them."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    written = "  " + text + "  "
    kept = ""
    at = 0
    while at < len(written):
        if ("1" <= written[at] <= "9" and written[at + 1] == "/" and written[at] < written[at + 2] <= "9"
                and not _beside_a_date(written[at - 1], written[at - 2])
                and not _beside_a_date(written[at + 3], written[at + 4])):
            kept = kept + " "
            at += 3
            continue
        kept = kept + written[at]
        at += 1
    return kept != written and taxonomy.identifier_words_form(kept) != taxonomy.WORDS_MONTH_AND_DAY


def _beside_a_date(beside: str, beyond: str) -> bool:
    """Whether the character beside a fraction, and the one beyond it, may be a date's: a figure, a slash or a point, or a hyphen before a figure (`3-1/2`, and neither `5%-1/2` nor `1/2-inch`)."""
    return beside in _BESIDE_A_DATE or (beside == "-" and "0" <= beyond <= "9")


def _a_words_date(word: str) -> "DateRead | None":
    """A date standing as one word of a text: one `read_date` reads, or three numbers parted by one mark, the year of four figures, first or last (`3/14/2031`, `14.3.2031`, `2031-3-4`), the month before the day wherever it may be; None for any other word."""
    found = read_date(word)
    if found is not None:
        return found
    for mark in ("/", ".", "-"):
        parts = _pieces(word, mark)
        if len(parts) != 3 or not all(_all_figures(part) and len(part) <= 4 for part in parts):
            continue
        year, month, day = (parts[0], parts[1], parts[2]) if len(parts[0]) == 4 else (parts[2], parts[0], parts[1])
        if len(parts[0]) != 4 and int(month) > 12:
            month, day = day, month
        return read_date(f"{int(year):04d}-{int(month):02d}-{int(day):02d}") if len(year) == 4 else None
    return None


def _calendar_day(number: int) -> "tuple[int, int, int]":
    """The year, the month and the day of a day's number: `_day_number` read backwards."""
    shifted = number + 719468
    era = shifted // 146097
    of_era = shifted - era * 146097
    year = (of_era - of_era // 1460 + of_era // 36524 - of_era // 146096) // 365
    of_year = of_era - (365 * year + year // 4 - year // 100)
    place = (5 * of_year + 2) // 153
    month = place + 3 if place < 10 else place - 9
    return year + era * 400 + (1 if month <= 2 else 0), month, of_year - (153 * place + 2) // 5 + 1


def _days_moved(day: int, by: str) -> "list[int]":
    """A day moved one to `TEXT_WEEKS_MOVED` weeks, months or years (``by``), back and on: a month or a year away it is the same day of the month."""
    steps = [step for step in range(-TEXT_WEEKS_MOVED, TEXT_WEEKS_MOVED + 1) if step]
    if by == "weeks":
        return [day + 7 * step for step in steps]
    year, month, of_month = _calendar_day(day)
    months = [12 * year + month - 1 + (step if by == "months" else 12 * step) for step in steps]
    return [_day_number(at // 12, at % 12 + 1, of_month) for at in months]


def _dates_set_apart(text: str) -> "tuple[str, str, int] | None":
    """A text's words without its dates, those dates by their place and their distance from the first, and the first one's day (`Drain placed 03/14/2031, left side`); None where no word of it is a date with a year, or where what is left still shows a month and a day."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    left = ""
    apart = ""
    first: "int | None" = None
    place = 0
    for word in text.split():
        date = _a_words_date(_small_word(word))
        if date is None:
            left = left + " " + word
        else:
            first = date.day if first is None else first
            apart = apart + f" {place}:{date.day - first}:{date.second}"
        place += 1
    if first is None or taxonomy.identifier_words_form(left) == taxonomy.WORDS_MONTH_AND_DAY:
        return None
    return left, apart, first


def _holds_a_given_name(text: str) -> bool:
    """Whether a word of a text is a common given name (`given_names.GIVEN_NAMES`), or may be one the list cannot know: it is written in Latin letters alone, and a name in another alphabet (`Иван Петров`) is held as one."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if any(character > _LAST_LATIN_LETTER and _a_cased_letter(character) for character in text):
        return True
    for word in text.replace(",", " ").split():
        if given_names.fold(_small_word(word)) in given_names.GIVEN_NAMES:
            return True
    return False


def _a_cased_letter(character: str) -> bool:
    """Whether a character is a letter with a capital and a small form, as a name's are read by."""
    if not isinstance(character, str):
        raise TypeError(_NOT_TEXT)
    return character.lower() != character.upper()


def _without_name_marks(text: str) -> str:
    """A text with its titles left out and its commas and points read as spaces, so a name's form hides no other."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    kept = ""
    for word in text.replace(",", " ").replace(".", " ").split():
        if _small_word(word) not in taxonomy.NAME_TITLES:
            kept = word if not kept else kept + " " + word
    return kept


def _a_titled_name(text: str) -> bool:
    """Whether a text holds a title and a name after it (`_a_title_believed`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    words = text.split()
    for at in range(len(words) - 1):
        if _a_title_believed(words[at], words[at + 1]):
            return True
    return False


def _a_title_believed(word: str, after: str) -> bool:
    """Whether a word is a person's title before the word after it, and no abbreviation in a thing's name.

    `Doctor`, `Professor`, `Mrs`, `Miss` and `Mx` before a capitalised word;
    `Dr`, `Mr` and `Ms` so, but in capitals only with their point (`MS
    CONTIN` is a tablet); `Prof.` with its point; and any title of
    `taxonomy.NAME_TITLES` before a common given name (`fr` is a catheter's
    size, `SR` a slow tablet, `Nurse Visit` a visit). Raises TypeError for a
    word that is not text.
    """
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    title = _small_word(word)
    name = _capital_word(after)
    if title not in taxonomy.NAME_TITLES or not name:
        return False
    if _holds_a_given_name(name) or title in ("doctor", "professor", "mrs", "miss", "mx"):
        return True
    if title in ("dr", "mr", "ms"):
        return "." in word or word != word.upper()
    return title == "prof" and "." in word


def _marked_as_a_persons(text: str) -> bool:
    """Whether a title opens a text of two words or more, a capitalised word after it, or a name opens with an initial or closes with a degree (`DR BRISK`, `T. Brisk`, `Brisk, MD`): a mark of a person where half of a column's values carry one, believed or not in one alone (`_a_title_believed`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    words = text.replace(",", " ").replace(".", " ").split()
    if len(words) < 2:
        return False
    if _small_word(words[0]) in taxonomy.NAME_TITLES and _capital_word(words[1]):
        return True
    closing = _small_word(words[-2] + words[-1])
    return taxonomy.a_persons_name(text) and (len(words[0]) == 1 or _small_word(words[-1]) in _DEGREES or closing in _DEGREES)


def _names_persons(shown: "dict[str, str]", cells: "list[str]", units: "list[int] | None") -> bool:
    """Whether a column's values name persons, whatever the person answered of it (lane CHECK, plan P4-D681).

    ``shown``: what each different value read shows (`_shown_by`);
    ``units``: each row's person, or None where each row is its own. A
    person's name and a thing's have one form, so the COLUMN tells them
    apart: common given names among its name-like values
    (`GIVEN_NAMES_LEAST` and its siblings say how many), a title, a degree
    or initials on half of its values, or many names most of whose rows
    stand on one that one person alone holds, as a list of patients has.
    Reads what it is given; raises nothing.
    """
    named = 0
    given = 0
    marked = 0
    for value in shown:
        named += 1 if shown[value] in _SHOWN_NAMES else 0
        given += 1 if shown[value] == _SHOWS_A_GIVEN_NAME else 0
        marked += 1 if shown[value] == _SHOWS_INITIALS or _marked_as_a_persons(value) else 0
    if marked and 2 * marked >= len(shown):
        return True
    if given and given * GIVEN_NAMES_ONE_IN_A_LIST >= named and 2 * named >= len(shown):
        return True
    if given < GIVEN_NAMES_LEAST and named < NAMES_ALONE_LEAST:
        return False
    rows: "dict[str, int]" = {}
    holder: "dict[str, int]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        if cell in shown and shown[cell] in _SHOWN_NAMES:
            unit = units[row] if units is not None else row
            if cell not in rows:
                rows[cell] = 1
                holder[cell] = unit
            else:
                rows[cell] += 1
                holder[cell] = unit if holder[cell] == unit else -1
    whole = sum(rows[cell] for cell in rows)
    listed = sum(rows[cell] for cell in rows if shown[cell] == _SHOWS_A_GIVEN_NAME)
    if given >= GIVEN_NAMES_LEAST and (given * GIVEN_NAMES_ONE_IN > named or 2 * listed >= whole):
        return True
    return named >= NAMES_ALONE_LEAST and 2 * sum(rows[cell] for cell in rows if holder[cell] >= 0) > whole


def _lengths_of_codes(shown: "dict[str, str]") -> "tuple[int, ...]":
    """The lengths at which a column's one-word values are codes though a few read as a serial or a long number: `CODES_A_SERIAL` times as many of that length read as neither (a billing code of six figures and a letter among 1,900 others)."""
    plain: "dict[int, int]" = {}
    figured: "dict[int, int]" = {}
    for value in shown:
        size = _one_words_length(value)
        if size:
            _count_in(figured if shown[value] == _SHOWS_FIGURES else plain, size, 1)
    return tuple(size for size in sorted(figured) if size in plain and plain[size] >= CODES_A_SERIAL * figured[size])


def _form_of(text: str) -> str:
    """How a value is written: each figure `9`, each letter `A` or `a`, every other mark itself (`Q012345` is `A999999`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    written = ""
    for character in parsing.trimmed(text):
        written = written + ("9" if "0" <= character <= "9" else "A" if "A" <= character <= "Z" else "a" if "a" <= character <= "z" else character)
    return written


def _forms_of_codes(shown: "dict[str, str]", cells: "list[str]", units: "list[int] | None") -> "tuple[str, ...]":
    """The forms (`_form_of`) in which the values of a column answered a code are a list's entries though each reads as a serial or a long number: `Q012345`, on some 26 patients' rows (plan P4-D738).

    Of the rows on values of one form, half or more stand on a value more
    than the floor of people hold, and fewer than a quarter on one that one
    person alone holds (`_shared_as_codes`): no record number is written so
    often. A number of another form typed among them stays one.
    """
    forms = {_form_of(value) for value in shown if shown[value] == _SHOWS_FIGURES}
    if not forms:
        return ()
    form = {cell: _form_of(cell) for cell in set(cells)}
    found: "list[str]" = []
    for written in sorted(forms):
        rows = [row for row in range(len(cells)) if form[cells[row]] == written]
        if _shared_as_codes([cells[row] for row in rows], rows if units is None else [units[row] for row in rows]):
            found += [written]
    return tuple(found)


def _one_words_length(text: str) -> int:
    """How many characters a value of one word holds; 0 for a value of more words, or none."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    words = text.split()
    return len(words[0]) if len(words) == 1 else 0


def _spread_values(cells: "list[str]") -> "list[str]":
    """Up to `NAMES_READ_MOST` of a column's different present values, spread evenly over them in their own order."""
    different = sorted({cell: True for cell in cells if not parsing.is_missing_text(cell)})
    return [different[at] for at in _spread_places(len(different), NAMES_READ_MOST)]


def _small_word(word: str) -> str:
    """A word in small letters, the marks around it set aside (`_WORD_MARKS`)."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    return word.strip(_WORD_MARKS).lower()


def _capital_word(word: str) -> str:
    """A word written with a capital first, in small letters, the marks around it set aside; '' for a word of one character or one that opens with no capital."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    bare = word.strip(_WORD_MARKS)
    first = bare[:1]
    if len(bare) < 2 or first == first.lower():
        return ""
    return bare.lower()


def _stretches(run: "list[str]") -> "set[str]":
    """Every stretch of one to `ELEMENT_WORDS_MOST` words one after another inside a run, a space between them."""
    found: "set[str]" = set()
    for start in range(len(run)):
        stretch = ""
        for end in range(start, min(start + ELEMENT_WORDS_MOST, len(run))):
            stretch = run[end] if end == start else stretch + " " + run[end]
            found |= {stretch}
    return found


def _given_first(run: "list[str]") -> str:
    """A run written family name first, a comma after it (`brisk`, `talvo`), its given names put first (`talvo brisk`), at most `ELEMENT_WORDS_MOST` words."""
    out = ""
    for word in run[1:ELEMENT_WORDS_MOST]:
        out = word if not out else out + " " + word
    return out + " " + run[0]


def _names_from(run: "list[str]", first: int) -> "set[str]":
    """The names a run holds from its word `first` on: every stretch of two to `ELEMENT_WORDS_MOST` words opening there (`talvo brisk`, `talvo brisk monday`)."""
    found: "set[str]" = set()
    stretch = ""
    for end in range(first, min(first + ELEMENT_WORDS_MOST, len(run))):
        stretch = run[end] if end == first else stretch + " " + run[end]
        if end > first:
            found |= {stretch}
    return found


def _figure_runs(text: str) -> "list[str]":
    """The numbers of `taxonomy.IDENTIFIER_WORD_FIGURES` figures or more a text holds, each its figures alone: figures parted by at most `_FIGURE_GAP_MOST` marks of `_FIGURE_MARKS` are one number (`(319) 555-0142` is `3195550142`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    runs: "list[str]" = []
    current = ""
    gap = 0
    for character in text + "x":
        if "0" <= character <= "9":
            current = current + character
            gap = 0
        elif current and gap < _FIGURE_GAP_MOST and character in _FIGURE_MARKS:
            gap += 1
        else:
            if len(current) >= taxonomy.IDENTIFIER_WORD_FIGURES:
                runs += [current]
            current = ""
            gap = 0
    return runs


def elements(text: str, held: bool, things: bool = False) -> "frozenset[str]":
    """THE IDENTIFIER ELEMENTS OF A TEXT CELL, read apart from the words around them (the batch 4w Codex review, item 4).

    C4 compared whole cells, so a real relative's name kept inside a
    remark worded another way was read as no copy. A capitalised word is
    one of two characters or more, once the marks around it are set
    aside, whose first is a capital; a run is a stretch of them one after
    another; every element is in small letters, a space between words.
    ``held`` (a real cell holding a person's details, `a_persons_detail`):
    the names of a run that follows a word naming a relative or a title,
    or opens with one (`taxonomy.RELATIVE_WORDS`, `taxonomy.NAME_TITLES`:
    `son Talvo Brisk` and `Son Talvo Brisk` give `talvo brisk`); of a run
    whose first word is closed by a comma (`Brisk, Talvo` gives `brisk
    talvo`, and `talvo brisk` too, `_given_first`); of the cell's runs
    where the whole cell is a person's name (`taxonomy.a_persons_name`)
    -- each name two to `ELEMENT_WORDS_MOST` words opening the run
    (`_names_from`); and every number of `taxonomy.IDENTIFIER_WORD_FIGURES`
    figures or more (`_figure_runs`). Not ``held`` (a cell looked up: the
    twin's): every stretch of one to `ELEMENT_WORDS_MOST` words inside a
    run (`_stretches`), a run whose first word is closed by a comma also
    given names first, and the same numbers. So the held elements are the
    names and numbers the readers
    found, never a capitalised phrase beside them (`Blood Bank`), and a
    cell looked up meets them wherever its own words put them. A STATED
    LIMIT: a person named by one word alone (`wife Mara`, `Dr. Okafor`)
    is no element (one capitalised word the twin writes anywhere would
    meet it by chance); such a remark is compared whole, as before.
    Numbers are written `#` and their figures. ``things`` (a held cell of a
    column the person released whose names are names of things, `_shown_by`):
    a title opens a run only where it is believed (`_a_title_believed`), and
    a comma or a whole name only where a word of the run is a common given
    name, so `Lactated Ringers` and `Anemia, Unspecified` give no name and
    `Brisk, Maria` does. Guarantees: a fixed function of the three. Raises
    TypeError for a text that is not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    found: "set[str]" = set()
    words = text.split()
    whole_name = held and taxonomy.a_persons_name(text)
    at = 0
    while at < len(words):
        if not _capital_word(words[at]):
            at += 1
            continue
        start = at
        run: "list[str]" = []
        while at < len(words) and _capital_word(words[at]):
            run += [_capital_word(words[at])]
            at += 1
        comma = len(run) > 1 and words[start][-1:] == ","
        given = things and any(_holds_a_given_name(word) for word in run)
        if comma and (given or not things):
            found |= {_given_first(run)}
        if not held:
            found |= _stretches(run)
            continue
        before = _small_word(words[start - 1]) if start > 0 else ""
        opened = before in taxonomy.RELATIVE_WORDS or before in taxonomy.NAME_TITLES or whole_name or comma
        if things:
            titled = start > 0 and _a_title_believed(words[start - 1], words[start])
            opened = before in taxonomy.RELATIVE_WORDS or titled or ((whole_name or comma) and given)
        first = 0
        while first < len(run) - 1 and (run[first] in taxonomy.RELATIVE_WORDS or run[first] in taxonomy.NAME_TITLES):
            if not things or run[first] in taxonomy.RELATIVE_WORDS or _a_title_believed(words[start + first],
                                                                                      words[start + first + 1]):
                opened = True
            first += 1
        if opened:
            found |= _names_from(run, first)
    for figures in _figure_runs(text):
        found |= {"#" + figures}
    return frozenset(found)


def named_as_an_identifier(name: str) -> bool:
    """Whether a column's name says it holds an identifier element, by the product's readers of column names.

    A key or a person (`asking.named_as_a_key`, `asking.names_a_person`),
    persons' names, a line of an address, a place smaller than a state,
    a coordinate, or a device's numbers. Guarantees: a fixed function of
    the name. Raises TypeError for a name that is not text. No I/O.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    return bool(
        asking.named_as_a_key(name)
        or asking.names_a_person(name)
        or taxonomy.named_as_persons_names(name)
        or taxonomy.named_as_an_address_part(name)
        or taxonomy.named_as_a_place(name)
        or taxonomy.named_as_a_coordinate(name)
        or taxonomy.named_as_device_numbers(name)
    )


@dataclasses.dataclass(frozen=True)
class ColumnPlan:
    """How the checks read one column.

    ``released``: the person answered, about this very table, that the
    column names no person (`answers_about`); ``coded``: that its values are
    codes; ``measured``: that they are measurements. What the check then made of its values: ``pairs``, two numbers in one
    cell, which show no day (`_two_numbers_a_cell`); ``things``, names of
    things (`_released_kind`), and ``code_lengths``, the lengths at which its
    one-word values are codes though a few read as serial numbers
    (`_lengths_of_codes`), and ``code_forms``, the forms all of which do and
    many people share (`_forms_of_codes`). ``fact``: the column says something of the person
    (`_alike`), so C5 reads it; ``fine``: it is a number of many values and
    does, a weight or a score, so C5's whole facts read it (`_whole_facts`);
    ``typed``: what its cells are where they are values and read as labels or
    texts, `numbers` or `times`, and ``form``, the form half of them wear
    (`_typed_values`), so a text among them is read as one among numbers is.

    ``kind`` is one of `KINDS`, or empty where the column is to be read
    from its cells. ``age`` marks a column of numbers named as an age;
    ``place`` an identifier column holding a place (C5 reads its first
    three characters); ``not_identifier`` a column the person answered
    is no identifier, which no reader of names or cells makes one, a
    column of postal codes and a key of one person's each apart
    (`_kind_of`);
    ``days`` a date column whose real cells hold no clock (midnight
    read as none): every cell of either table is then read at its
    calendar day, so a clock the twin adds hides no real day (the batch
    4w Codex review, item 5).
    """

    name: str
    kind: str = ""
    age: bool = False
    place: bool = False
    not_identifier: bool = False
    days: bool = False
    released: bool = False
    coded: bool = False
    measured: bool = False
    pairs: bool = False
    things: bool = False
    code_lengths: "tuple[int, ...]" = ()
    code_forms: "tuple[str, ...]" = ()
    fact: bool = True
    fine: bool = False
    typed: str = ""
    form: str = ""


@dataclasses.dataclass(frozen=True)
class Plan:
    """The checks' reading of a table: one `ColumnPlan` a column, the person column's place (-1 for none), and where the reading came from."""

    columns: "tuple[ColumnPlan, ...]"
    person: int
    source: str


def plan_from_roles(names: "list[str]", roles: "dict[str, str]", person: str = "") -> Plan:
    """A plan from decisions a caller already holds: THE SEAM for a record of the description.

    ``roles`` maps a column's name to one of `ROLES`; a column it does
    not name is read from its cells as `run_checks` reads it.
    ``person`` names the person column, or is empty for a table whose
    rows are its people (no person column is then looked for).
    Guarantees: a fixed function of the three. Raises ValueError, in
    words, for a role that is not one of `ROLES` or a person column the
    names do not hold. No I/O.
    """
    for name in sorted(roles):
        if roles[name] not in ROLES:
            raise ValueError(
                "A role given for a column is not one of: identifier, date, number, label, text, age, place, "
                "not identifier."
            )
    place = -1
    if person:
        for at in range(len(names)):
            if names[at] == person:
                place = at
        if place < 0:
            raise ValueError("The person column named is not a column of the table.")
    columns: "list[ColumnPlan]" = []
    for at in range(len(names)):
        name = names[at]
        role = roles[name] if name in roles else ""
        if at == place:
            role = KIND_IDENTIFIER
        if role == ROLE_AGE:
            columns += [ColumnPlan(name, KIND_NUMBER, age=True)]
        elif role == ROLE_PLACE:
            columns += [ColumnPlan(name, KIND_IDENTIFIER, place=True)]
        elif role == ROLE_NOT_IDENTIFIER:
            columns += [ColumnPlan(name, not_identifier=True)]
        else:
            columns += [ColumnPlan(name, role)]
    return Plan(tuple(columns), place, "given")


@dataclasses.dataclass(frozen=True)
class Check:
    """One check's result: its code, its title, whether it was measured and passed, and its lines (counts and rates only)."""

    code: str
    title: str
    measured: bool
    passed: bool
    lines: "tuple[str, ...]"


@dataclasses.dataclass(frozen=True)
class Outcome:
    """The five checks of one twin against one real table, and what they were measured on."""

    checks: "tuple[Check, ...]"
    real_rows: int
    twin_rows: int
    real_people: int
    twin_people: int
    person_column: str
    kinds: "tuple[str, ...]"
    seed: int
    # The columns whose names were read as names of things on the person's
    # answer: how many of its different values look like a name, and how
    # many hold a common given name (`things_said`).
    things: "tuple[tuple[str, int, int], ...]" = ()
    # Where C4 failed: the columns nobody answered about whose names read as
    # names of things alone, and the columns answered no person's that read
    # as persons' all the same.
    unanswered: "tuple[str, ...]" = ()
    persons: "tuple[str, ...]" = ()
    # The columns of numbers, dates, times or labels in which the twin holds a
    # text of a few real people (`_notes_held`, `_met_elsewhere`; plan P4-D741).
    noted: "tuple[str, ...]" = ()

    @property
    def passed(self) -> bool:
        """True when every check passed (a check not measured passes)."""
        return all(check.passed for check in self.checks)


def _kind_of(column: ColumnPlan, cells: "list[str]", units: "list[int] | None" = None) -> ColumnPlan:
    """A column's kind, read from its name and its present cells where the plan does not give it; ``units``, each row's person, where another column names one.

    A COLUMN THE PERSON RELEASED (`ColumnPlan.released`) is read by the same
    order, but that a key-named one answered a code is no identifier by its
    name where the name and its values say a catalogue's entry
    (`_a_catalogues_number`) or a member of the staff
    (`_a_staffs_code`), and its texts are read by `_released_kind`.

    In this order: an identifier by its name (unless answered no
    identifier); dates, then numbers, on `READING_SHARE` of the present
    cells read (`KIND_SAMPLE` of them, spread evenly; a column of
    numbers named as an age is an age); labels of at most
    `LABEL_LEVELS_MOST` different values, save an identifier where
    `DETAILS_SHARE` of them hold a person's details (`a_listed_detail`;
    unless answered no identifier); an identifier where
    `DETAILS_SHARE` of the different present cells read hold a person's
    details, or where the different values cover `KEY_LIKE_SHARE` of the
    present cells (both unless answered no identifier); text otherwise. A
    column answered a code whose values are one person's each is an
    identifier before all this (`_one_persons_each`).
    """
    name = column.name
    if column.kind:
        return column
    place = taxonomy.named_as_a_place(name)
    # ...NO WORD OF THE PERSON'S FREES A POSTAL CODE (lane CHECK, plan P4-D683; HIPAA) OR, UNDER A KEY'S NAME, A NUMBER
    # EACH PERSON HOLDS ALONE: typed with the run or saved in the questions file, one rule (the review of 0.1.1, item 6).
    free = (not column.not_identifier or (place and _holds_postal_codes(name, cells))
            or (named_as_an_identifier(name) and _one_persons_each(cells, units)))
    if free and named_as_an_identifier(name) and not (
        (column.coded and _a_catalogues_number(name, cells, units)) or (column.released and _a_staffs_code(name, cells, units))
    ):
        return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)
    present = [cell for cell in cells if not parsing.is_missing_text(cell)]
    if not present:
        return dataclasses.replace(column, kind=KIND_LABEL)
    if column.coded and _one_persons_each(cells, units):
        # ...A CODE EVERY PATIENT HOLDS ALONE NUMBERS THE PATIENT, whatever its name and the answer say.
        return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)
    read = [present[at] for at in _spread_places(len(present), KIND_SAMPLE)]
    dates = 0
    numbers = 0
    for cell in read:
        if read_date(cell) is not None:
            dates += 1
        elif read_number(cell) is not None:
            numbers += 1
    if dates * 1000 >= READING_SHARE * len(read):
        return dataclasses.replace(column, kind=KIND_DATE)
    if numbers * 1000 >= READING_SHARE * len(read):
        age = taxonomy.named_as_an_age(name) and not taxonomy.named_as_a_measurement(name)
        return dataclasses.replace(column, kind=KIND_NUMBER, age=age)
    column = _typed_values(column, read)
    if column.measured and _two_numbers_a_cell(present):
        column = dataclasses.replace(column, pairs=True)
    if column.released:
        released = _released_kind(column, present, cells, units)
        if released is not None:
            return dataclasses.replace(released, place=place and released.kind == KIND_IDENTIFIER)
    different: "dict[str, int]" = {}
    for cell in present:
        if cell not in different:
            different[cell] = len(different)
            if len(different) > DETAILS_SAMPLE:
                break
    if len(different) <= LABEL_LEVELS_MOST:
        # ...A SHORT LIST OF PERSONS' DETAILS IS NO LABEL (the batch 4w
        # Codex review, item 3): its different values are read before the
        # list is accepted, and where `DETAILS_SHARE` of them hold a
        # person's details (`a_listed_detail`) the column is an identifier,
        # which C4 reads (unless answered no identifier).
        if free:
            listed = sorted(different)
            details = sum(1 for cell in listed if a_listed_detail(cell))
            if details * 1000 >= DETAILS_SHARE * len(listed):
                return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)
        return dataclasses.replace(column, kind=KIND_LABEL)
    if free:
        shown = sorted(different)[:DETAILS_SAMPLE]
        details = sum(1 for cell in shown if a_persons_detail(cell))
        if details * 1000 >= DETAILS_SHARE * len(shown):
            return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)
        if len(set(present)) * 1000 >= KEY_LIKE_SHARE * len(present):
            return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)
    return dataclasses.replace(column, kind=KIND_TEXT)


def _typed_values(column: ColumnPlan, read: "list[str]") -> ColumnPlan:
    """A column whose cells are mostly neither plain numbers nor dates, with what they are where they are values all the same (`ColumnPlan.typed`, ``form``; plan P4-D741).

    Times of the day; numbers in one form (`inside_text.typed_form`), beside a unit, two a
    cell or with a mark (`78 kg`, `128/76`), where `READING_SHARE` of the
    cells read wear it and no letter stands before its first number (`e11.9`
    is a code), or half of them do and the person answered a measurement; or
    plain numbers, half of the cells or more and more of them than a list has
    values, beside a short list of words (`not detected`). Guarantees: linear;
    a fixed function of the two. No I/O.
    """
    if sum(1 for cell in read if _clock_seconds(cell) is not None) * 1000 >= READING_SHARE * len(read):
        return dataclasses.replace(column, typed=AMONG_TIMES)
    worn: "dict[str, int]" = {}
    for cell in read:
        form = inside_text.typed_form(cell)
        worn[form] = (worn[form] if form in worn else 0) + 1
    for form in worn:
        if "0" not in form or 2 * worn[form] < len(read):
            continue
        values = worn[form] * 1000 >= READING_SHARE * len(read) and not _holds_a_letter(_pieces(form, "0")[0])
        if form == "0" and len(set(read)) > LABEL_LEVELS_MOST:
            values = sum(1 for cell in set(read) if not _an_amount(cell)) <= LABEL_LEVELS_MOST
        return dataclasses.replace(column, form=form, typed=AMONG_NUMBERS if values or column.measured else "")
    return column


def _released_kind(
    column: ColumnPlan, present: "list[str]", cells: "list[str]", units: "list[int] | None"
) -> "ColumnPlan | None":
    """The kind of a column of texts the person released, its names of things told apart from names of persons; None where it names persons on fewer than half of its values, which today's reading then judges (lane CHECK, plan P4-D681).

    THE PERSON'S ANSWER IS BELIEVED ONLY AS FAR AS THE VALUES BEAR IT OUT.
    A column of persons (`_names_persons`) is an identifier whatever was
    answered. In any other, a value that looks like a name only by its form
    is a name of a thing (`things`), and what else a value shows is judged as
    in any column: an identifier where `DETAILS_SHARE` of the values hold a
    person's detail or a serial number (`_lengths_of_codes` and `_forms_of_codes` aside), or where
    nearly every row holds a value of one person's alone in a column of more
    than `LABEL_LEVELS_MOST` values; else a label or a text, whose cells C4 reads one by one
    (`_things_held`). A fixed function of the four. No I/O.
    """
    values = _spread_values(present)
    shown = {value: _shown_by(value) for value in values}
    if _names_persons(shown, cells, units):
        named = sum(1 for value in shown if shown[value] in _SHOWN_NAMES or _marked_as_a_persons(value))
        return dataclasses.replace(column, kind=KIND_IDENTIFIER) if 2 * named >= len(shown) else None
    lengths = _lengths_of_codes(shown)
    forms = _forms_of_codes(shown, cells, units) if column.coded else ()
    strong = 0
    for value in shown:
        if shown[value] == _SHOWS_FIGURES and (_one_words_length(value) in lengths or _form_of(value) in forms):
            continue
        strong += 1 if shown[value] in (_SHOWS_FIGURES, _SHOWS_A_DETAIL) else 0
    if strong * 1000 >= DETAILS_SHARE * len(shown):
        return dataclasses.replace(column, kind=KIND_IDENTIFIER)
    short = len(shown) <= LABEL_LEVELS_MOST
    if not short and _one_persons_each(cells, units):
        return dataclasses.replace(column, kind=KIND_IDENTIFIER)
    return dataclasses.replace(
        column, kind=KIND_LABEL if short else KIND_TEXT, things=True, code_lengths=lengths, code_forms=forms
    )


def _a_catalogues_word(word: str) -> bool:
    """Whether a word of a column's name says what a catalogue lists, one of them or several (`CATALOGUE_WORDS`)."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    return word in CATALOGUE_WORDS or word.removesuffix("s") in CATALOGUE_WORDS


def _a_catalogues_number(name: str, cells: "list[str]", units: "list[int] | None") -> bool:
    """Whether a column named as a key and answered a code numbers a catalogue's entries: every word of its name a catalogue's (`CATALOGUE_WORDS`), a key's suffix or a code's kind, none that says a person, a record, a device or a place, and its values shared as a list's are (`_shared_as_codes`; lane CHECK, plan P4-D682)."""
    catalogued = False
    for word in taxonomy.name_words(name):
        if _a_catalogues_word(word):
            catalogued = True
        elif not (word in taxonomy.CODE_LIST_KEY_SUFFIXES or word in taxonomy.CODE_LIST_MODIFIERS
                  or word in taxonomy.OWNERS_WORD_FORMS):
            return False
    if not catalogued or taxonomy.identifying_name_word(name, False) or taxonomy.named_as_a_place(name):
        return False
    return _shared_as_codes(cells, units)


def _a_staffs_code(name: str, cells: "list[str]", units: "list[int] | None") -> bool:
    """Whether a column named for a member of the staff holds codes of theirs, each shared by many patients (`THERAPIST`: `PT03`; `SURGEON_ID`: `1207`; plan P4-D738).

    The one who treats is none of the persons Safe Harbor's list speaks of
    (the patient, relatives, employers, household), and a code more people
    share than the floor is no patient's number. Read so only where the
    person said the column names nobody, its name says a member of the staff
    alone (`taxonomy.named_for_the_staff`), every value is one word with a
    figure in it that shows no person's detail (`_shown_by`), and the values
    are shared as a list's are (`_shared_as_codes`): a surgeon's NAME stays
    refused, and so does a number of each patient's own.
    """
    if not taxonomy.named_for_the_staff(name):
        return False
    values = {parsing.trimmed(cell) for cell in cells if not parsing.is_missing_text(cell)}
    if not all(value and " " not in value and any("0" <= character <= "9" for character in value)
               and _shown_by(value) == _SHOWS_NOTHING for value in values):
        return False
    return _shared_as_codes(cells, units)


def _two_numbers(text: str) -> "tuple[int, int] | None":
    """The two whole numbers of a cell that is nothing else (`8/9`, `2-13`, `38+4`); None for any other. Raises TypeError for a cell that is not text."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    cell = parsing.trimmed(text)
    at = 0
    while at < len(cell) and "0" <= cell[at] <= "9":
        at += 1
    first, second = cell[:at], cell[at + 1:]
    if at == len(cell) or "a" <= cell[at] <= "z" or "A" <= cell[at] <= "Z" or not (_all_figures(first) and _all_figures(second)):
        return None
    return (int(first), int(second)) if max(len(first), len(second)) <= PAIR_FIGURES_MOST else None


def _two_numbers_a_cell(present: "list[str]") -> bool:
    """Whether a column the person said holds measurements holds two whole numbers in each cell, and no days of a calendar (plan P4-D738).

    `8/9` is an Apgar score, `2/13` two nodes of thirteen, `3/5` a muscle's
    strength: the readers of a person's details take each for a month and a
    day, and the twin, which holds the table's own pairs (plan P4-D711), was
    refused for the rare ones. `READING_SHARE` of the present cells must be
    such a pair. THE ANSWER IS BELIEVED ONLY AS FAR AS THE VALUES BEAR IT
    OUT: where `CALENDAR_SHARE` of the pairs can be a month and a day in one
    order, and each of the days 1 to `CALENDAR_DAYS_EACH` stands on
    `CALENDAR_DAY_SHARE` of them, they are days without a year, and stay
    read as such. Linear; a fixed function of the cells; no I/O.
    """
    pairs = 0
    held = ([0] * 32, [0] * 32)
    fits = [0, 0]
    for cell in present:
        both = _two_numbers(cell)
        if both is None:
            continue
        pairs += 1
        for order in (0, 1):
            month, day = both[order], both[1 - order]
            if 1 <= month <= 12 and 1 <= day <= 31:
                fits[order] += 1
                held[order][day] += 1
    if not pairs or pairs * 1000 < READING_SHARE * len(present):
        return False
    return not any(
        fits[order] * 1000 >= CALENDAR_SHARE * pairs
        and all(held[order][day] * 1000 >= CALENDAR_DAY_SHARE * pairs for day in range(1, CALENDAR_DAYS_EACH + 1))
        for order in (0, 1)
    )


def _shared_as_codes(cells: "list[str]", units: "list[int] | None") -> bool:
    """Whether a column's values are shared between people as a list's entries are: half of its rows or more stand on a value more than `RARE_HOLDERS_MOST` people hold and fewer than a quarter on one that one person alone holds (`_rows_held`). MEASURED on a medicine's catalogue number: 928 of 1,000 rows and 10; on a record number, 0 and 1,000."""
    whole, shared, alone = _rows_held(cells, units)
    return whole > 0 and 2 * shared >= whole and 4 * alone < whole


def _one_persons_each(cells: "list[str]", units: "list[int] | None") -> bool:
    """Whether a column holds one person's own values, as a second record number does under a name that says nothing: `KEY_LIKE_SHARE` of its rows or more stand on a value one person alone holds (`_rows_held`)."""
    whole, _shared, alone = _rows_held(cells, units)
    return whole > 0 and alone * 1000 >= KEY_LIKE_SHARE * whole


def _rows_held(cells: "list[str]", units: "list[int] | None") -> "tuple[int, int, int]":
    """A column's present rows, those on a value more than `RARE_HOLDERS_MOST` people hold and those on one that one person alone holds, the commonest value set aside (three quarters of a column of record numbers may be one `0`); each row its own person where ``units`` is None."""
    rows: "dict[str, int]" = {}
    holder: "dict[str, int]" = {}
    several: "dict[str, list[int]]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        unit = units[row] if units is not None else row
        if cell not in rows:
            rows[cell] = 1
            holder[cell] = unit
            continue
        rows[cell] += 1
        if cell not in several:
            if holder[cell] == unit:
                continue
            several[cell] = [holder[cell]]
        known = several[cell]
        if len(known) <= RARE_HOLDERS_MOST and unit not in known:
            known += [unit]
    commonest: "str | None" = None
    whole = 0
    shared = 0
    alone = 0
    for cell in rows:
        if parsing.is_missing_text(cell):
            continue
        whole += rows[cell]
        shared += rows[cell] if cell in several and len(several[cell]) > RARE_HOLDERS_MOST else 0
        alone += 0 if cell in several else rows[cell]
        commonest = cell if commonest is None or rows[cell] > rows[commonest] else commonest
    if commonest is not None:
        whole -= rows[commonest]
        shared -= rows[commonest] if commonest in several and len(several[commonest]) > RARE_HOLDERS_MOST else 0
        alone -= 0 if commonest in several else rows[commonest]
    return whole, shared, alone


def _holds_postal_codes(name: str, cells: "list[str]") -> bool:
    """Whether a column named as a place holds postal codes, which no answer frees (lane CHECK, plan P4-D683; HIPAA's Safe Harbor lets out three figures of one at most).

    `POSTAL_SHARE` of its different values or more (`_spread_values`) are
    written as five figures, nine, or five and four after a dash; or, where
    its name says a postal code (`POSTAL_WORDS`), hold a figure and four
    characters or more (`2139`, `K1A 0B1`). A fixed function of the two.
    """
    values = _spread_values(cells)
    said = any(word in POSTAL_WORDS for word in taxonomy.name_words(name))
    written = 0
    for value in values:
        bare = parsing.trimmed(value)
        figures = bare[:5] + bare[6:] if bare[5:6] == "-" and len(bare) == 10 else bare
        figured = [character for character in bare if "0" <= character <= "9"]
        if (_all_figures(figures) and len(figures) in (5, 9)) or (said and figured and len(bare) >= 4):
            written += 1
    return bool(values) and written * 1000 >= POSTAL_SHARE * len(values)


def reads_as_an_identifier(name: str, cells: "list[str]") -> bool:
    """Whether C4 reads a column of this name and these cells as an identifier column (`_kind_of`, the one reading).

    Lane IN-4c (plan P4-D514): a long table's key block -- one
    measurement's cells -- is released by its own question's answer only
    where the checks would NOT read it as an identifier column: its name
    names no identifier element, its different values cover less than
    `KEY_LIKE_SHARE` of its present cells, and fewer than `DETAILS_SHARE`
    of them hold a person's details. Guarantees: a fixed function of the
    two. Raises TypeError for a name or a cell that is not text. No I/O.
    """
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    for cell in cells:
        if not isinstance(cell, str):
            raise TypeError(_NOT_TEXT)
    return _kind_of(ColumnPlan(name), cells).kind == KIND_IDENTIFIER


def _spread_places(count: int, wanted: int) -> "list[int]":
    """Up to `wanted` places spread evenly over `count` (every place when there are fewer)."""
    if count <= wanted:
        return list(range(count))
    return [at * count // wanted for at in range(wanted)]


def _chosen_rows(rows: int, wanted: int, seed: int, salt: int) -> "list[int]":
    """About `wanted` rows chosen by a fixed mix of the seed (every row when there are fewer)."""
    if rows <= wanted:
        return list(range(rows))
    cut = (wanted << 32) // rows
    base = (seed * 0x9E3779B1 + salt) & _MASK
    return [row for row in range(rows) if _mix(base ^ (row << 8)) >> 32 < cut]


@dataclasses.dataclass
class _Cells:
    """One column as a walk read it: each row's digest and value, its normal spellings where asked, and a date column's calendar days and clocked cells."""

    digests: "list[int]"
    values: "list[float | None]"
    spellings: "list[str]"
    numbers: int
    many_decimals: int
    # A date column's: each row's calendar day as a digest (the digest of
    # its day written alone, `_MISSING_DIGEST` for none; empty for any
    # other column), and how many of its cells hold a clock (midnight
    # read as none).
    days: "list[int]"
    clocked: int


def _cell_read(column: ColumnPlan, cell: str) -> "tuple[int, float | None, str, int, int]":
    """One cell's digest in its normal spelling, its value (a number, or a date in seconds), its normal spelling, its decimals (a date's: 1 where it holds a clock) and a date's calendar day as a digest."""
    if parsing.is_missing_text(cell):
        return _MISSING_DIGEST, None, _MISSING, 0, _MISSING_DIGEST
    if column.kind == KIND_NUMBER:
        number = read_number(cell)
        if number is not None:
            return _digest("n" + number.spelling), number.value, number.spelling, number.decimals, _MISSING_DIGEST
    elif column.kind == KIND_DATE:
        date = read_date(cell)
        if date is not None:
            # ...the day written alone, its first ten characters
            # (`read_date`'s spelling opens with it): a column read at its
            # calendar day (``days``) reads every cell so.
            day = date.spelling[:10]
            day_digest = _digest("d" + day)
            if column.days or date.second < 0:
                return day_digest, float(date.day * _SECONDS_A_DAY), day, 0, day_digest
            seconds = float(date.day * _SECONDS_A_DAY + date.second)
            return _digest("d" + date.spelling), seconds, date.spelling, 1, day_digest
    elif column.kind == KIND_IDENTIFIER:
        key = parsing.merged_key(cell)
        return _digest("k" + key), None, key, 0, _MISSING_DIGEST
    folded = parsing.folded(cell)
    return _digest("t" + folded), None, folded, 0, _MISSING_DIGEST


def _read_cells(column: ColumnPlan, cells: "list[str]", keep_spellings: bool) -> _Cells:
    """Every cell of a column read once, a memo for repeated cells: digests, values and, where asked, normal spellings; a date column's calendar days and clocked cells too."""
    memo: "dict[str, tuple[int, float | None, str, int, int]]" = {}
    digests: "list[int]" = []
    values: "list[float | None]" = []
    spellings: "list[str]" = []
    days: "list[int]" = []
    numbers = 0
    many = 0
    clocked = 0
    for start in range(0, len(cells), _ROWS_AT_A_TIME):
        part = cells[start: start + _ROWS_AT_A_TIME]
        if len(memo) > _MEMO_MOST:
            memo = {}
        for cell in part:
            if cell not in memo:
                memo[cell] = _cell_read(column, cell)
        read = [memo[cell] for cell in part]
        digests += [found[0] for found in read]
        values += [found[1] for found in read]
        if keep_spellings:
            spellings += [found[2] for found in read]
        if column.kind == KIND_NUMBER:
            numbers += sum(1 for found in read if found[1] is not None)
            many += sum(1 for found in read if found[1] is not None and found[3] > CHANCE_DECIMALS)
        if column.kind == KIND_DATE:
            days += [found[4] for found in read]
            clocked += sum(found[3] for found in read)
    return _Cells(digests, values, spellings, numbers, many, days, clocked)


def _standard_units(values: "list[float | None]") -> "tuple[int, float, float]":
    """The present values' mean and spread (sample standard deviation; 1 where it is 0), each in units of 2 ** exponent, with that exponent, by `math.fsum`.

    SCALED MOMENTS (the batch 4w Codex review, item 17): every value is
    first divided by the power of two at or above the largest size
    present (`math.frexp`, `math.ldexp`), so the sum, the mean and the
    squared deviations stay within 2 and 4 times the count: repeated
    finite `1e308` values no longer overflow the sum, and values about
    plus or minus `1e200` no longer overflow the squares into an
    infinite spread that put every value on one code. A division by a
    power of two is exact, so on every column that did not overflow the
    codes are the ones the unscaled moments gave. A column whose spread
    is 0, or of one value, has a spread of 1 in its own units, as
    before (2 ** -exponent in the scale's).
    """
    present = [value for value in values if value is not None]
    if not present:
        return 0, 0.0, 1.0
    largest = max(abs(value) for value in present)
    exponent = math.frexp(largest)[1] if largest > 0.0 else 0
    scaled = [math.ldexp(value, -exponent) for value in present]
    mean = math.fsum(scaled) / len(scaled)
    unit = math.ldexp(1.0, -exponent) if exponent > -_SCALED_MOST else math.ldexp(1.0, _SCALED_MOST)
    if len(scaled) < 2:
        return exponent, mean, unit
    squares = math.fsum((value - mean) * (value - mean) for value in scaled)
    spread = math.sqrt(squares / (len(scaled) - 1))
    return exponent, mean, spread if spread > 0.0 else unit


def _encoded(value: "float | None", units: "tuple[int, float, float]") -> int:
    """C2's code of one value: its standard units (`_standard_units`, read in the column's scale) times `_SCALE` around `_MIDDLE`, held to 0 and `_TOP`; `_NO_VALUE` for none.

    A value more than 2 ** `_SCALED_MOST` times the column's scale, or
    whose standard units overflow, is off the scale altogether: 0 or
    `_TOP` by its sign, never an overflow.
    """
    if value is None:
        return _NO_VALUE
    exponent, mean, spread = units
    if value != 0.0 and math.frexp(value)[1] - exponent > _SCALED_MOST:
        return _TOP if value > 0.0 else 0
    standard = (math.ldexp(value, -exponent) - mean) / spread * _SCALE
    if not math.isfinite(standard):
        return _TOP if standard > 0.0 else 0
    code = round(standard) + _MIDDLE
    return min(max(code, 0), _TOP)


# THE RUNNING DIGESTS HELD AS WORDS ONCE A WALK ENDS (lane W5-2M): each row's running digest of a walk (C1's row,
# C3's readings and dates, C5's combination) is a list of whole numbers while the walk folds its columns in, and
# as soon as the walk ends each is held as its eight bytes, the 64-bit two's complement, low byte first, in one
# bytearray a digest (`_side_held`), not as a whole number of the interpreter's own and a pointer to it (about 44
# bytes a row each): at 2,000,000 rows the real table's four digests took about 350 MB while the twin was walked,
# 64 MB as words. Each is read back as the very number written.
_WORD_MASK = (1 << 64) - 1


def _word(words: "list[int] | bytes | bytearray", row: int) -> int:
    """Row ``row``'s digest of a store of words: its eight bytes, low byte first, read as a 64-bit two's complement."""
    if isinstance(words, list):
        return words[row]
    at = 8 * row
    value = (words[at] | (words[at + 1] << 8) | (words[at + 2] << 16) | (words[at + 3] << 24) | (words[at + 4] << 32)
             | (words[at + 5] << 40) | (words[at + 6] << 48) | (words[at + 7] << 56))
    return value - (1 << 64) if value >> 63 else value


def _words_listed(words: "list[int] | bytes | bytearray") -> "list[int]":
    """Every row's digest of a store of words, in row order."""
    if isinstance(words, list):
        return words
    return [_word(words, row) for row in range(len(words) // 8)]


def _words_held(values: "list[int]") -> bytearray:
    """Digests (each a hash, within 64 bits signed) held as a store of words: each its 64-bit two's complement."""
    out = bytearray(8 * len(values))
    for row in range(len(values)):
        value = values[row] & _WORD_MASK
        at = 8 * row
        for place in range(8):
            out[at + place] = (value >> (8 * place)) & 255
    return out


def _fold_in(running: "list[int]", column: "list[int]") -> "list[int]":
    """Each row's running digest with one more column's digest folded in."""
    return [hash((before, digest)) for before, digest in zip(running, column)]


def _present_flags(flags: bytearray, digests: "list[int]") -> bytearray:
    """The flags with every row whose digest is a present value's set."""
    return bytearray(1 if flag or digest != _MISSING_DIGEST else 0 for flag, digest in zip(flags, digests))


@dataclasses.dataclass
class _Tally:
    """Counts a rate rule reads: the twin's matches against each half, and each half's against the other."""

    twin_in_first: int = 0
    twin_in_second: int = 0
    twin_in_both: int = 0
    twin_total: int = 0
    first_in_second: int = 0
    first_total: int = 0
    second_in_first: int = 0
    second_total: int = 0
    # How much wider the fresh halves' matches spread than independent
    # rows would, measured over the real table's people (`_design_effect`).
    design: float = 1.0
    # How many matches a person who matches at all brings at once: the half
    # match added to a half that met nobody (`_chance_spread`) is half of it.
    block: float = 1.0


def _design_effect(matched: "dict[int, int]", rows: "dict[int, int]") -> float:
    """How much wider a share spreads over people than over independent rows: 1 at the least.

    ``matched`` and ``rows`` count, a person at a time, the fresh rows
    that matched and the fresh rows read. A person's rows are alike (one
    age, one ward, one level of a reading), so they match together, and
    a share's spread read as if every row were drawn alone is too
    narrow. The spread over people (the variance of a ratio of sums over
    clusters) over the spread over rows is the design effect; a rate's
    allowance is widened by it. Read on the real table's fresh halves
    alone, so a twin's own matches never widen its allowance.
    """
    total = 0
    hits = 0
    for unit in rows:
        total += rows[unit]
        hits += matched[unit] if unit in matched else 0
    if total == 0 or hits == 0 or hits == total:
        return 1.0
    share = hits / total
    spread = math.fsum(
        ((matched[unit] if unit in matched else 0) - share * rows[unit])
        * ((matched[unit] if unit in matched else 0) - share * rows[unit])
        for unit in rows
    )
    return max(1.0, spread / (share * (1.0 - share) * total))


def _count_in(counts: "dict[int, int]", unit: int, step: int) -> None:
    """Add a step to a person's count."""
    counts[unit] = counts[unit] + step if unit in counts else step


@dataclasses.dataclass
class _Side:
    """What one table's walk gathers, a list a row: digests for C1, C3 and C5, flags of present readings and dates, the person; and C2's encoded columns."""

    rows: int
    # A list while the walk folds its columns in, words once it ends (`_side_held`).
    row_digest: "list[int] | bytearray"
    reading_digest: "list[int] | bytearray"
    reading_present: bytearray
    date_digest: "list[int] | bytearray"
    date_present: bytearray
    combination: "list[int] | bytearray"
    combined: int
    unit: "list[int]"
    held: bytearray
    numbers: "list[tuple[bytes, bytes]]"
    labels: "list[bytes]"
    # Each row's flag for either half: every value of it is one that half
    # holds and that names nobody (`_open_values`); empty where C1 needs none.
    open_to: "tuple[bytearray, ...]" = ()
    # C3's whole lists: each row's item in each column of `_Real.items_at`
    # (`_items_held`), and each row's stay in each column that numbers them.
    items: "list[tuple[bytes, bytes, bytes]]" = dataclasses.field(default_factory=list)
    stays: "list[list[int]]" = dataclasses.field(default_factory=list)
    # C5's whole facts: each row's digest of the `ColumnPlan.fine` columns, and how many there are.
    fine: "list[int] | bytearray" = dataclasses.field(default_factory=list)
    fined: int = 0


def _new_side(rows: int) -> _Side:
    """An empty walk of a table of `rows` rows: every row its own person until a person column numbers them."""
    return _Side(
        rows,
        [0] * rows,
        [0] * rows,
        bytearray(rows),
        [0] * rows,
        bytearray(rows),
        [0] * rows,
        0,
        list(range(rows)),
        bytearray(rows),
        [],
        [],
    )


@dataclasses.dataclass
class _Real:
    """What the real table's walk keeps for the twin's: the plan read, the halves, and the sets each check looks up."""

    plan: Plan
    halves: bytearray
    people: int
    columns_units: "dict[int, tuple[int, float, float]]"
    label_codes: "dict[int, dict[int, int]]"
    identifier_sets: "dict[int, set[int]]"
    detail_sets: "dict[int, set[int]]"
    date_rare: "dict[int, tuple[set[int], set[int]]]"
    date_fresh: "dict[int, _Tally]"
    chance_free: bool
    # A text column's identifier elements of its cells holding a
    # person's details, as digests (`elements`, held).
    element_sets: "dict[int, set[int]]"
    # An identifier column's placeholders more than `RARE_HOLDERS_MOST` people hold, as written (`_placeholders`).
    placeholder_sets: "dict[int, set[str]]" = dataclasses.field(default_factory=dict)
    # The columns whose names were taken as names of things on the person's
    # answer, with `_things_held`'s two counts.
    things: "list[tuple[str, int, int]]" = dataclasses.field(default_factory=list)
    # Of a column of names of things, its few people's texts with a date
    # (`_Things.dated`).
    dated_sets: "dict[int, tuple[dict[int, set[int]], set[int]]]" = dataclasses.field(default_factory=dict)
    # Of a date column looked at again, the fresh halves' tallies with their
    # own dates moved by whole weeks (`_dates_moved`).
    date_moved: "dict[int, list[_Tally]]" = dataclasses.field(default_factory=dict)
    # The columns that hold persons' names, those names' words, as keys the
    # names written with a title or a degree, without it, and how many words
    # the names have (`_elsewhere`).
    names_at: "list[int]" = dataclasses.field(default_factory=list)
    name_words: "set[int]" = dataclasses.field(default_factory=set)
    names_bare: "set[int]" = dataclasses.field(default_factory=set)
    name_lengths: "set[int]" = dataclasses.field(default_factory=set)
    # Where the real table's rows repeat, each column's open values of either
    # half (`_open_values`); empty elsewhere.
    open_sets: "dict[int, tuple[set[int], set[int]]]" = dataclasses.field(default_factory=dict)
    # C3's whole lists: the columns whose values make them, and the columns
    # that number a person's stays.
    items_at: "list[int]" = dataclasses.field(default_factory=list)
    # ...of those that hold numbers or dates, what number each item stands for (`_item_numbers`).
    item_numbers: "dict[int, dict[int, float]]" = dataclasses.field(default_factory=dict)
    stays_at: "list[int]" = dataclasses.field(default_factory=list)
    # Of each column of numbers, dates, times or unanswered labels with a text of a few people typed in it, those texts and
    # the names and numbers in them, as digests (`_notes_held`).
    notes: "dict[int, tuple[set[int], set[int]]]" = dataclasses.field(default_factory=dict)
    # Of each column with one, the addresses and social security numbers few people hold, as digests (`_contacts_held`).
    contacts: "dict[int, set[int]]" = dataclasses.field(default_factory=dict)


@dataclasses.dataclass
class _Twin:
    """C4's counts and C2's chosen rows, gathered on the twin's walk."""

    people: int
    identifiers: "list[tuple[str, int]]"
    details: "list[tuple[str, int]]"
    ages: "list[tuple[str, int]]"
    dates: "list[tuple[str, _Tally]]"
    numbers: "list[list[int]]"
    labels: "list[list[int]]"
    # Each text column's twin cells holding an element a real cell
    # holding a person's details holds (`elements`).
    elements: "list[tuple[str, int]]"
    # Each identifier column's twin cells holding one of its real placeholders (`_placeholders`), counted apart.
    placeholders: "list[tuple[str, int]]" = dataclasses.field(default_factory=list)
    # Each column of names of things: its texts with a date that are a real one few people hold, and how many are with
    # that date moved, those whose words many people share and the others apart (`_dated_met`).
    dated: "list[tuple[str, bool, int, int]]" = dataclasses.field(default_factory=list)
    # Of each column of labels, texts, codes or identifiers, by its place: the whole names and the whole numbers of the
    # real table's other identifier columns that stand in it, each with its cells, and how many numbers do with their
    # last figure changed.
    # Of names among identifiers, how many with their last letter changed (`_met_elsewhere`).
    elsewhere: "dict[int, tuple[dict[int, int], dict[int, int], int, int]]" = dataclasses.field(default_factory=dict)
    # Of each date column, by its place: the days many of the twin's people share, those of them that are a day few real
    # people hold, and how many are when moved by weeks (`_crowded_met`).
    crowds: "dict[int, tuple[int, int, int]]" = dataclasses.field(default_factory=dict)
    # Of each column of `_Real.notes`, by its place: the twin's cells that equal such a text, and those that hold a name or
    # a number of one. Kept where there is any.
    notes: "dict[int, tuple[int, int]]" = dataclasses.field(default_factory=dict)
    # Of each column of `_Real.contacts`, by its place: the twin's cells that hold one of them, where any does.
    contacts: "dict[int, int]" = dataclasses.field(default_factory=dict)


def _name_parts(text: str) -> "list[str]":
    """A text's words in small letters, the marks around them set aside, a comma parting two."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return [part for part in [_small_word(word) for word in text.replace(",", " ").split()] if part]


def _figured(text: str) -> bool:
    """Whether a text holds a figure."""
    return any("0" <= character <= "9" for character in text)


def _names_key(words: "list[str]") -> int:
    """The key an identifier's cell of these words has: `parsing.merged_key` sets the spaces and the marks aside, so a name's is its words' in turn."""
    key = "k"
    for word in words:
        key = key + parsing.merged_key(word)
    return _digest(key)


def _keep_names(real: _Real, at: int, name: str, cells: "list[str]", units: "list[int]") -> None:
    """Of an identifier column that holds persons' names -- it is named so, or its values say so (`_names_persons`) --, what `_elsewhere` seeks them by: the words of its names of two to `ELSEWHERE_WORDS_MOST` words, kept in ``real`` as hashes."""
    if not taxonomy.named_as_persons_names(name):
        values = _spread_values([cell for cell in cells if not parsing.is_missing_text(cell)])
        if not _names_persons({value: _shown_by(value) for value in values}, cells, units):
            return
    real.names_at += [at]
    for cell in set(cells):
        words = _name_parts(cell)
        if not 2 <= len(words) <= ELSEWHERE_WORDS_MOST + 1 or _figured(cell):
            continue
        real.name_words |= {hash(word) for word in words}
        real.name_lengths |= {len(words)}
        bare = [word for word in words if word not in taxonomy.NAME_TITLES and word not in _DEGREES]
        if 2 <= len(bare) < len(words):
            real.names_bare |= {_names_key(bare)}
            real.name_lengths |= {len(bare)}


def _elsewhere(text: str, real: _Real, names: "list[set[int]]", numbers: "list[set[int]]") -> "tuple[list[int], list[int]]":
    """The whole names (two words or more, as many as the table's own names have, in their turn or begun at any of them: `de la Cruz, Maria Elena`) and the whole numbers of the real table's identifier columns, ``names`` and ``numbers`` as keys, that stand in a text (lane CHECK, plan P4-D689)."""
    words = _name_parts(text)
    named: "list[int]" = []
    numbered: "list[int]" = []
    for at in range(len(words)):
        if len(words[at]) >= ELSEWHERE_FIGURES_LEAST and _figured(words[at]):
            key = parsing.merged_key(words[at])
            if len(key) >= ELSEWHERE_FIGURES_LEAST and any(_digest("k" + key) in held for held in numbers):
                numbered += [_digest("k" + key)] if _a_words_date(words[at]) is None else []
        end = at
        while end < min(len(words), at + ELSEWHERE_WORDS_MOST) and hash(words[end]) in real.name_words:
            end += 1
        for size in [size for size in range(2, end - at + 1) if size in real.name_lengths]:
            part = words[at: at + size]
            for turn in range(size):
                digest = _names_key(part[turn:] + part[:turn])
                if digest in real.names_bare or any(digest in held for held in names):
                    named += [digest]
                    break
    return named, numbered


def _sought_elsewhere(real: _Real, place: int) -> "tuple[list[set[int]], list[set[int]]]":
    """The names and the numbers of the real table's identifier columns, as keys, but those of the column ``place`` itself: its own are counted as an identifier's."""
    return (
        [real.identifier_sets[at] for at in real.names_at if at != place],
        [real.identifier_sets[at] for at in real.identifier_sets if at != place],
    )


def _met_elsewhere(cells: "list[str]", real: _Real, place: int) -> "tuple[dict[int, int], dict[int, int], int, int]":
    """Of the twin's column ``place``, of labels, texts, codes or identifiers, the whole names and numbers of the real table's OTHER identifier columns it holds, each with its cells (`_elsewhere`), and how many of its different numbers, and of a column of identifiers' different names, meet one with their last figure, or letter, changed, each of nine ways, or 25 (plan P4-D689).

    A NAME IN ANOTHER COLUMN IS THE SAME NAME (the outside review of 0.1.1,
    item 5): C4 held each column to its own real values, so `seen Maria
    Brisk` in the twin's remarks met nothing where the real remarks named
    nobody and she stood in `patient_name`. A chart number among a list's
    codes is met so too (item 3), be they written in figures. Whole names and
    whole numbers alone: a single word may be a colour, a month or a bell. A
    name is never made by chance; a number may be, as often as the same
    numbers do with another last figure: different numbers, not cells, none on
    more rows than `RARE_HOLDERS_MOST` (a list's own code), and none of the
    met ones themselves, whose neighbours are numbers of people too. A
    COLUMN OF IDENTIFIERS IS SUCH A PLACE TOO (the reading of area E, item
    2): a patient's name stood in the twin's `carer_name`, and that column
    was held to its own names alone. There a name is made up of letters, and
    `Maria Ry` may be somebody by chance: it is held to that as a number is.
    """
    names, numbers = _sought_elsewhere(real, place)
    made_up = real.plan.columns[place].kind == KIND_IDENTIFIER
    listed = len(cells) if made_up else RARE_HOLDERS_MOST
    memo: "dict[str, tuple[list[int], list[int]]]" = {}
    named: "dict[int, int]" = {}
    numbered: "dict[int, int]" = {}
    for cell in cells:
        if cell not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            memo[cell] = _elsewhere(cell, real, names, numbers)
        for digest in memo[cell][0]:
            _count_in(named, digest, 1)
        for digest in memo[cell][1]:
            _count_in(numbered, digest, 1)
    moved = 0
    if numbered:
        held: "dict[str, int]" = {}
        for cell in cells:
            held[cell] = held[cell] + 1 if cell in held else 1
        rows: "dict[int, int]" = {}
        for cell in held:
            for word in _name_parts(cell):
                if len(word) >= ELSEWHERE_FIGURES_LEAST and _figured(word):
                    _count_in(rows, hash(word), held[cell])
        for cell in held:
            for word in _name_parts(cell):
                code = hash(word)
                if code in rows and 0 < rows[code] <= listed:
                    rows[code] = 0
                    moved += _changed_met(word, numbers, made_up)
    renamed = sum(_renamed_met(cell, real, names) for cell in set(cells)) if named and made_up else 0
    return named, numbered, moved, renamed


def _renamed_met(cell: str, real: _Real, names: "list[set[int]]") -> int:
    """How many of the 25 names a cell's whole name becomes with its last letter changed are one of ``names``; 0 for one that is one itself, and for a cell that holds no name of two words."""
    words = _name_parts(cell)
    if len(words) not in real.name_lengths or _figured(cell) or _elsewhere(cell, real, names, [])[0]:
        return 0
    others = [words[:-1] + [words[-1][:-1] + letter] for letter in "abcdefghijklmnopqrstuvwxyz" if letter != words[-1][-1:]]
    return sum(1 for other in others if any(_names_key(other) in held for held in names))


def _changed_met(word: str, numbers: "list[set[int]]", made_up: bool) -> int:
    """How many of the nine numbers a word becomes with its last figure changed are one of ``numbers``; 0 for one that is no whole number, for a date, and for a word that is one itself, but among identifiers (``made_up``): new patients' numbers may run on into the stays' own."""
    key = parsing.merged_key(word)
    if len(key) < ELSEWHERE_FIGURES_LEAST or not _figured(key) or _a_words_date(word) is not None:
        return 0
    if not made_up and any(_digest("k" + key) in held for held in numbers):
        return 0
    last = max(at for at in range(len(key)) if "0" <= key[at] <= "9")
    others = [key[:last] + figure + key[last + 1:] for figure in "0123456789" if figure != key[last]]
    return sum(1 for other in others if any(_digest("k" + other) in held for held in numbers))


def _leave_common_out(table: reading.Table, real: _Real, twin: _Twin, units: "list[int]") -> None:
    """Of what the twin's columns hold of another column's names and numbers (``twin.elsewhere``), what is that very column's own in the real table left out. Read only where a twin holds any.

    What more than `RARE_HOLDERS_MOST` people hold there is: a clinic named
    after a person, a code both columns write. So is A NUMBER THAT STANDS
    THERE ON THE ROWS OF SOMEBODY ELSE than the one whose number it is: the
    medicine 100010 of five patients is no less a medicine's because a sixth
    is patient 100010 (the reading of area E, item 8; a rare code is no
    identifier, the owner's ruling of 2026-12-18). On that patient's rows
    alone it stays their number, typed where a code belongs.
    """
    whose: "dict[int, set[int]]" = {digest: set() for at in twin.elsewhere for digest in twin.elsewhere[at][1]}
    for at in real.identifier_sets if whose else ():
        digests = _read_cells(real.plan.columns[at], reading.column_values(table, at), False).digests
        for row in range(len(digests)):
            if digests[row] in whose:
                whose[digests[row]] |= {units[row]}
    for at in list(twin.elsewhere):
        named, numbered, moved, renamed = twin.elsewhere[at]
        names, numbers = _sought_elsewhere(real, at)
        column = real.plan.columns[at]
        cells = reading.column_values(table, at)
        cells = _texts_among(column, cells, _read_cells(column, cells, False))
        holders: "dict[int, set[int]]" = {}
        own: "set[int]" = set()
        for row in range(len(cells)):
            for found in _elsewhere(cells[row], real, names, numbers):
                for digest in found:
                    if digest not in holders:
                        holders[digest] = set()
                    if len(holders[digest]) <= RARE_HOLDERS_MOST:
                        holders[digest] |= {units[row]}
                    if digest in whose and units[row] not in whose[digest]:
                        own |= {digest}
        own |= {digest for digest in holders if len(holders[digest]) > RARE_HOLDERS_MOST}
        twin.elsewhere[at] = (
            {digest: named[digest] for digest in named if digest not in own},
            {digest: numbered[digest] for digest in numbered if digest not in own},
            moved,
            renamed,
        )


def _placeholders(cells: "list[str]", units: "list[int] | None") -> "set[str]":
    """An identifier column's placeholders, as written: each cell written as a minus sign and one to
    `PLACEHOLDER_FIGURES` figures that more than `RARE_HOLDERS_MOST` people hold (``units``, each row's person, where
    another column names the person; each row its own where it is None); none where the column writes more than
    `PLACEHOLDERS_MOST` such values (its keys are then negative numbers). Every row is read. Only a twin cell written
    exactly so is counted apart; another spelling of the same key (`-0001` beside `-1`) is an identifier as before
    (release 39's outside review, item 9)."""
    holders: "dict[str, list[int]]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        if not isinstance(cell, str):
            raise TypeError(_NOT_TEXT)
        if len(cell) < 2 or len(cell) > PLACEHOLDER_FIGURES + 1 or cell[:1] != "-" \
                or [character for character in cell[1:] if not "0" <= character <= "9"]:
            continue
        if cell not in holders:
            if len(holders) >= PLACEHOLDERS_MOST:
                return set()
            holders[cell] = []
        person = units[row] if units is not None and row < len(units) else row
        known = holders[cell]
        if len(known) <= RARE_HOLDERS_MOST and person not in known:
            holders[cell] = known + [person]
    return {cell for cell in holders if len(holders[cell]) > RARE_HOLDERS_MOST}


def _names_nobody(cells: "list[str]", units: "list[int]") -> "set[int]":
    """Of a column the person released that reads as an identifier by its values, the digests of the ones that name nobody all the same: more than `RARE_HOLDERS_MOST` people hold them and they show nothing of a person (`_shown_by`): `none`, `not recorded`, `slept well` among a hundred telephone numbers."""
    holders: "dict[str, set[int]]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        if parsing.is_missing_text(cell):
            continue
        if cell not in holders:
            holders[cell] = set()
        if len(holders[cell]) <= RARE_HOLDERS_MOST:
            holders[cell] |= {units[row]}
    return {
        _digest("k" + parsing.merged_key(cell)) for cell in holders
        if len(holders[cell]) > RARE_HOLDERS_MOST and _shown_by(cell) == _SHOWS_NOTHING
    }


def _number_people(side: _Side, cells: "list[str]") -> int:
    """Number each row's person in the order the table first holds them (keys read by `parsing.merged_key`); return how many."""
    codes: "dict[str, int]" = {}
    units: "list[int]" = []
    for cell in cells:
        key = _MISSING if parsing.is_missing_text(cell) else parsing.merged_key(cell)
        if key not in codes:
            codes[key] = len(codes)
        units += [codes[key]]
    side.unit = units
    return len(codes)


def _person_place(table: reading.Table, person: str, plan: "Plan | None") -> int:
    """The person column's place: the plan's; the one named; else the first column named as a key or a person whose keys repeat; -1 for none."""
    names = table.column_names
    if plan is not None:
        return plan.person
    if person:
        for at in range(len(names)):
            if names[at] == person:
                return at
        raise errors.ProfileError(
            "The person column named with --person is not a column of the real table. Give its name as the "
            "header row writes it."
        )
    for at in range(len(names)):
        name = names[at]
        if not (asking.named_as_a_key(name) or asking.names_a_person(name)):
            continue
        cells = reading.column_values(table, at)
        keys = [parsing.merged_key(cell) for cell in cells if not parsing.is_missing_text(cell)]
        if keys and len(set(keys)) < len(keys):
            return at
    return -1


def _rare_in_halves(cells: _Cells, units: "list[int]", halves: bytearray) -> "tuple[set[int], set[int]]":
    """The values each half holds for 1 to `RARE_HOLDERS_MOST` people (a person counted once a value)."""
    held: "list[set[tuple[int, int]]]" = [set(), set()]
    for row in range(len(cells.digests)):
        digest = cells.digests[row]
        if digest != _MISSING_DIGEST:
            held[halves[row]] |= {(units[row], digest)}
    rare: "list[set[int]]" = []
    for half in (0, 1):
        holders: "dict[int, int]" = {}
        for pair in held[half]:
            holders[pair[1]] = holders[pair[1]] + 1 if pair[1] in holders else 1
        rare += [set(digest for digest in holders if holders[digest] <= RARE_HOLDERS_MOST)]
    return rare[0], rare[1]


def _fresh_dates(
    cells: _Cells, units: "list[int]", halves: bytearray, rare: "tuple[set[int], set[int]]",
    aside: "bytearray | None" = None,
) -> _Tally:
    """Each half's present cells holding a value rare in the other half, each half's present cells, and the design effect over people.

    A cell meets a rare value by its own spelling or by its calendar day
    (`_Cells.days`): a clocked cell on a day that 1 to 10 people's cells
    written as the day alone hold meets that day (the batch 4w Codex
    review, item 5), as the twin's cells are read (`_walk_twin`). A row
    ``aside`` flags meets none (`_dates_moved`).
    """
    tally = _Tally()
    matched: "dict[int, int]" = {}
    read: "dict[int, int]" = {}
    for row in range(len(cells.digests)):
        digest = cells.digests[row]
        if digest == _MISSING_DIGEST:
            continue
        other = rare[1 - halves[row]]
        hit = not (aside is not None and aside[row]) and (digest in other or cells.days[row] in other)
        if halves[row] == 0:
            tally.first_total += 1
            tally.first_in_second += 1 if hit else 0
        else:
            tally.second_total += 1
            tally.second_in_first += 1 if hit else 0
        _count_in(read, units[row], 1)
        _count_in(matched, units[row], 1 if hit else 0)
    tally.design = _design_effect(matched, read)
    return tally


def _crowded_days(cells: _Cells, units: "list[int]") -> "set[int]":
    """The calendar days that `CROWDED_PEOPLE` or more people hold in cells written as the day alone, as digests (plan P4-D739).

    A registry closes on one day, and a third of its patients were last seen
    on it. No twin writes a real date, so that peak comes out spread over the
    days of its month, 300 patients on each, and most of those days 1 to 10
    real people hold: every one of the 300 was counted as a copy. Such a day
    is one event, not 300: C4 reads each ONCE (`_crowded_met`).

    AN EXACT TIME IS NEVER SET ASIDE. Every day of a busy table is crowded,
    and a real `2031-03-14 08:23:11` copied into the twin is a copy whoever
    else came that day: only a cell that is the day alone counts for a crowd.
    """
    holders: "dict[int, set[int]]" = {}
    for row in range(len(cells.days)):
        day = cells.days[row]
        if day != _MISSING_DIGEST and cells.digests[row] == day:
            if day not in holders:
                holders[day] = set()
            if len(holders[day]) < CROWDED_PEOPLE:
                holders[day] |= {units[row]}
    return {day for day in holders if len(holders[day]) >= CROWDED_PEOPLE}


def _a_rare_day(number: int, rare: "tuple[set[int], set[int]]") -> bool:
    """Whether a day, by its number, is one that 1 to `RARE_HOLDERS_MOST` people of either half hold, written as the day alone (`_rare_in_halves`)."""
    year, month, day = _calendar_day(number)
    digest = _digest(f"d{year:04d}-{month:02d}-{day:02d}")
    return digest in rare[0] or digest in rare[1]


def _crowded_met(cells: _Cells, crowded: "set[int]", rare: "tuple[set[int], set[int]]") -> "tuple[int, int]":
    """Of the days many of the twin's people share (`_crowded_days`), each counted once: how many are a day 1 to `RARE_HOLDERS_MOST` real people hold, and how many are when moved by 1 to `TEXT_WEEKS_MOVED` weeks, all of them together, back or on, whichever are more (plan P4-D739).

    A twin that gives ONE real patient's day of a rare event to sixty of its
    own copies that patient, and no day a week or a month away is anybody's.
    Where a registry closes, the days before are rare real days as often as
    the peak's own; there is none after, so the two ways are read apart.
    """
    numbers: "dict[int, int]" = {}
    for row in range(len(cells.digests)):
        value = cells.values[row]
        if value is not None and cells.digests[row] in crowded:
            numbers[cells.digests[row]] = int(value) // _SECONDS_A_DAY
    met = sum(1 for digest in numbers if digest in rare[0] or digest in rare[1])
    weeks = range(1, TEXT_WEEKS_MOVED + 1)
    back = sum(1 for digest in numbers for week in weeks if _a_rare_day(numbers[digest] - 7 * week, rare))
    on = sum(1 for digest in numbers for week in weeks if _a_rare_day(numbers[digest] + 7 * week, rare))
    return met, max(back, on)


def _dates_moved(cells: _Cells, units: "list[int]", halves: bytearray) -> "list[_Tally]":
    """THE FRESH HALVES READ NINE TIMES (lane CHECK, plan P4-D688): `_fresh_dates` with the fresh cells' own dates moved by `WEEKS_MOVED` weeks back to as many on, a week at a time, against the other half's rare dates where they stand.

    A column few people hold a date in (a date of death: 155 patients of
    1,660) shows, at one split, as few as two people of one half on a day of
    the other, and that one draw was the twin's whole yardstick: 173 per
    10,000 at the checks' own split, 575 over the nine moves, and 18 perfect
    twins in 20 were refused. Each move meets other pairs of the same
    people, so nine tell how often a date lands on another's by chance; the
    day of the week stays. The real table's own cells alone are moved: a
    twin that copied a patient seen every week would meet them again a week
    away, so nothing of the twin's widens what it is allowed. A PEAK IS NOT
    MOVED ONTO RARE DAYS: the day a registry closes, which a third of its
    patients hold, met one rare day whole at every move, and let a twin with
    one real date in four go (`_crowded_days`, plan P4-D739).
    """
    week = 7 * _SECONDS_A_DAY
    seconds = [digest if value is None else int(value) for digest, value in zip(cells.digests, cells.values)]
    dated = [value is not None for value in cells.values]
    days = [second - second % _SECONDS_A_DAY if has else second for second, has in zip(seconds, dated)]
    plain = dataclasses.replace(cells, digests=seconds, days=days)
    rare = _rare_in_halves(plain, units, halves)
    crowded = _crowded_days(plain, units)
    aside = bytearray(1 if second in crowded else 0 for second in seconds)
    found: "list[_Tally]" = []
    for weeks in range(-WEEKS_MOVED, WEEKS_MOVED + 1):
        moved = dataclasses.replace(
            cells, digests=[second + weeks * week if has else second for second, has in zip(seconds, dated)],
            days=[day + weeks * week if has else day for day, has in zip(days, dated)],
        )
        found += [_fresh_dates(moved, units, halves, rare, aside)]
    return found


def _details_held(cells: "list[str]", read: _Cells, units: "list[int]") -> "tuple[set[int], set[int]]":
    """The digests of the different text cells that hold a person's details, and of those that 1 to `RARE_HOLDERS_MOST` people hold (a person counted once a value; each row its own person where no column names one).

    A TWIN CELL EQUAL TO A REAL ONE IS COUNTED ONLY WHERE FEW PEOPLE HOLD IT
    (release 37, lane PRIVACY): a whole cell eleven people or more share is
    a value the description may publish and the twin write, as the floor of
    every other reading has it. The type battery's clinical table holds 36
    months of a year with the day unknown (`UNK-03-2022`), each on about 120
    patients' rows, which the readers of a person's details read as one; C4
    counted the twin's 3,994 such cells as copies and failed the twin. The
    names and numbers inside a real cell (`elements`) are still read from
    every cell holding a person's details, however many share it: a
    relative's name in other words is counted wherever it stands (the batch
    4w review's item 4).
    """
    seen: "dict[int, bool]" = {}
    holders: "dict[int, set[int]]" = {}
    for row in range(len(cells)):
        digest = read.digests[row]
        if digest == _MISSING_DIGEST:
            continue
        if digest not in seen:
            seen[digest] = a_persons_detail(cells[row])
        if seen[digest]:
            if digest not in holders:
                holders[digest] = set()
            if len(holders[digest]) <= RARE_HOLDERS_MOST:
                holders[digest] |= {units[row]}
    every = set(holders)
    return every, {digest for digest in every if len(holders[digest]) <= RARE_HOLDERS_MOST}


@dataclasses.dataclass(frozen=True)
class _Things:
    """What a column of names of things still holds of persons (`_things_held`).

    Digests of its cells that 1 to `RARE_HOLDERS_MOST` people hold: ``rare``,
    those that show a person's detail, a given name or a serial number;
    ``days``, a month and a day with no year; ``fractions``, those of them
    that may be a fraction (`_a_fraction_alone`), each beside the words it is
    written with (`_figured_words`); ``dated``, those with a date, each as
    its words and its day (`_dated_key`) beside the people who hold it, and
    ``common``, the words with a date (`_dated_words`) that more people share.
    ``sought``, the elements C4 looks for in the twin's cells. ``named`` and ``given``: how many of its
    different values look like a name, and hold a common given name.
    """

    rare: "set[int]"
    days: "dict[int, int]"
    fractions: "dict[int, int]"
    dated: "dict[int, set[int]]"
    common: "set[int]"
    sought: "set[int]"
    named: int
    given: int


def _texts_among(column: ColumnPlan, cells: "list[str]", read: _Cells) -> "list[str]":
    """A column's cells to be read as texts: every one of labels, texts, codes and identifiers; of numbers or of dates those that are neither, '' in every other's place (plan P4-D741). Among numbers also what reads as one and is not written so (`_figures_apart`)."""
    if column.kind not in (KIND_NUMBER, KIND_DATE) or column.coded:
        return cells
    numbers = column.kind == KIND_NUMBER
    return [
        cell if digest != _MISSING_DIGEST and (
            value is None or (numbers and (" " in cell or cell[:1] == "+") and _figures_apart(cell))
        ) else ""
        for cell, value, digest in zip(cells, read.values, read.digests)
    ]


def _figures_apart(cell: str) -> bool:
    """Whether a cell of figures is written as a telephone or a social security number is and no number: in groups, one after the first of other than three figures (`319 555 0142`, `123 45 6789`), or a plus before seven figures or more (`+13195550142`)."""
    if not isinstance(cell, str):
        raise TypeError(_NOT_TEXT)
    if cell[:1] == "+":
        return bool(_figure_runs(cell))
    groups = [group for group in _pieces(_pieces(_pieces(cell, ".")[0], ",")[0], " ") if group]
    return bool(groups) and _all_figures(groups[0]) and any(_all_figures(group) and len(group) != 3 for group in groups[1:])


def _an_amount(text: str) -> bool:
    """Whether a text is one number and nothing else but the marks an amount takes (`<0.15`, `>= 10`, `~5`, `40 %`, `12500*`, `2+`), points between its thousands and a decimal comma read too (`1.250.000,50`); no figures set apart (`_figures_apart`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    for cell in (text, text.strip().lstrip(_BEFORE_AN_AMOUNT).rstrip(_BEHIND_AN_AMOUNT)):
        if read_number(cell) is not None and not _figures_apart(cell):
            return True
        halves = _pieces(cell, ",")
        groups = _pieces(halves[0][1:] if halves[0][:1] == "-" else halves[0], ".")
        if len(halves) == 2 and _all_figures(halves[1]) and _all_figures(groups[0]) and all(
            _all_figures(group) and len(group) == 3 for group in groups[1:]
        ):
            return True
    return False


def _a_long_result(text: str) -> bool:
    """Whether a text is one number of seven figures or more with a sign of comparison before it or a unit of `_COUNTED_IN` behind it (`>10000000`, `1200000 IU/mL`): a result. ANY OTHER WORD BEHIND IT MAY SAY WHOSE IT IS (`3195550142 daughter`, `1234567 chart`), and alone it may be a telephone (`319.555.0142`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    bare = text.strip()
    after = bare.lstrip("<>= \u2264\u2265")
    at = 0
    while at < len(after) and ("0" <= after[at] <= "9" or after[at] in ".,"):
        at += 1
    unit = after[at:].strip().lower()
    counted = unit.split("/")[0] in _COUNTED_IN and len(unit.split()) == 1
    return len(_figure_runs(after[:at].replace(",", ""))) == 1 and (counted or (not unit and bare[:1] != after[:1]))


def _says_who(column: ColumnPlan, text: str) -> bool:
    """Whether a text typed among a column's numbers, dates or labels says something of a person (plan P4-D741; `_shown_by`).

    A contact, a number inside words, a relative or a title before a name, an
    age past 89 (but the one group of them Safe Harbor allows, `90 years or
    older`); a name with a common given name, or written with its initials.
    A long number too, but not a result (`_a_long_result`), nor a mark with
    fewer figures than a record's number (`UNK-03-2022`, `4.5x10^9/L`), nor
    among codes one with a letter (`40152789A`).
    AMONG NUMBERS OR DATES ALSO A GIVEN NAME BESIDE ANOTHER CAPITALISED WORD
    inside a sentence (`ask Maria Brisk (daughter)`), which the readers of a
    whole name do not see; a list's labels often hold one of their own
    (`repair with Graham Patch`). A name by its form alone (`Not Detected`)
    is none.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    shown = _shown_by(text)
    ages = taxonomy.a_band_cell(text) if shown == _SHOWS_A_DETAIL else None
    if ages is not None and ages.end < 0 and ages.start <= taxonomy.TOP_CODE:
        return False
    if shown == _SHOWS_FIGURES and column.coded:
        return False
    if shown in (_SHOWS_A_DETAIL, _SHOWS_FIGURES):
        return not _a_long_result(text) and (shown == _SHOWS_A_DETAIL or bool(_figure_runs(text)))
    if shown == _SHOWS_A_GIVEN_NAME or (shown == _SHOWS_INITIALS and taxonomy.a_persons_name(text)):
        return True
    if column.kind == KIND_LABEL:
        return False
    words = text.split()
    for at in range(len(words) - 1):
        beside = words[at] + " " + words[at + 1]
        if _capital_word(words[at]) and _capital_word(words[at + 1]) and _holds_a_given_name(beside):
            return True
    return False


def _holds_a_letter(text: str) -> bool:
    """Whether a text holds a letter: one that has a capital form, or one of an alphabet that has none (past the Latin letters, and none of the marks and signs of U+2000 to U+303F)."""
    return any(_a_cased_letter(character) or "\u0370" <= character < "\u2000" or character >= "\u3040" for character in text)


def _a_moment(text: str, among: str) -> bool:
    """Whether a text is a time of the day, or among dates a date, in any of the product's formats and nothing else (`10:35 PM`, `4-Mar-2031`). A DAY TYPED AMONG HOURS is none: it is the date of the one who has it, and no rule of dates reads it there."""
    if _clock_seconds(text) is not None:
        return True
    return among == AMONG_DATES and (
        read_date(text) is not None or any(parsing.parse_datetime(text, name) is not None for name in parsing.DATE_FORMATS)
    )


def _figures_of(text: str) -> int:
    """How many figures a text holds in all, however they are set apart."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    small = text.count("0") + text.count("1") + text.count("2") + text.count("3") + text.count("4")
    return small + text.count("5") + text.count("6") + text.count("7") + text.count("8") + text.count("9")


def _says_whose(text: str) -> bool:
    """Whether a number in a text says whose it is: beside a hash sign or a word of `_WHOSE_NUMBER` (`#12`, `pt 12`), or a whole number of `_FIGURES_OF_A_KEY` figures or more next behind any word (`room 1204`, `ref: 90210`, `abc1234`); no amount before its unit (`1200 ml`)."""
    if not _figures_of(text):
        return False
    spaced = ""
    for character in parsing.folded(text):
        spaced = spaced + (character if _holds_a_letter(character) or "0" <= character <= "9" or character in ".,#" else " ")
    behind = False
    for part in _pieces(spaced, " "):
        word = _small_word(part)
        start = len(word)
        while start and "0" <= word[start - 1] <= "9":
            start -= 1
        opens = word[:start]
        after_a_word = _holds_a_letter(opens) and not _figures_of(opens) if opens else behind
        if "#" in word or (after_a_word and len(word) - start >= _FIGURES_OF_A_KEY) or any(
            letters in _WHOSE_NUMBER for letters in _pieces(inside_text.typed_form(word), "0")
        ):
            return True
        behind = _holds_a_letter(word) or (behind and not word)
    return False


def _points_at_one(text: str) -> bool:
    """Whether the numbers in a text point to one person, whatever its words and whoever shares them.

    Seven figures or more in a row, or in several numbers however they are set
    apart (`555-0142`, `3/14/2022`); a day, with its month or its year; a
    telephone number, a network address, a place on the map, an age past 89; a
    number that says whose it is (`_says_whose`). An amount does not, nor one
    number with its decimals (`100.1234 kg`), nor two bare numbers of fewer
    figures (`5/10` is a score as often). THE DESCRIBING STEP READS EACH TEXT
    SO TOO (plan P4-D743, `inside_text._tells_by_its_numbers`), and a test
    holds the two readings equal: no twin of this version is refused for a
    text it may hold, and a mistake of one shows in the other.
    """
    if _an_amount(text):
        return False
    numbers = len(_pieces(inside_text.typed_form(text), "0")) - 1
    if (numbers > 1 and _figures_of(text) >= taxonomy.IDENTIFIER_WORD_FIGURES) or date_counts.a_date_alone(text) or _says_whose(text):
        return True
    said = taxonomy.identifier_words_form(text)
    return said in _FORMS_OF_NUMBERS and (said != taxonomy.WORDS_MONTH_AND_DAY or numbers > 2 or _holds_a_letter(text))


def _says_ages(form: str) -> bool:
    """Whether the words of a form (`inside_text.typed_form`) make an age of its number: `95 years` does, for `0 years`."""
    if not isinstance(form, str):
        raise TypeError(_NOT_TEXT)
    return taxonomy.identifier_words_form(form.replace("0", "95")) == taxonomy.WORDS_AGE_PAST_89


def _among(column: ColumnPlan) -> str:
    """What a text of a column stands among, `AMONG_NUMBERS`, `AMONG_DATES` or `AMONG_TIMES`; '' for any other column, and for codes, whose rare ones are no identifier."""
    if column.coded or column.kind == KIND_IDENTIFIER:
        return ""
    return column.typed or (AMONG_NUMBERS if column.kind == KIND_NUMBER else AMONG_DATES if column.kind == KIND_DATE else "")


def _notes_held(column: ColumnPlan, texts: "list[str]", read: _Cells, units: "list[int]") -> "tuple[set[int], set[int]]":
    """Of a column of numbers, dates or times, or of labels nobody answered about, the texts typed in it that are somebody's, and the names and numbers in them (`elements`), as digests.

    A TEXT AMONG NUMBERS WAS READ BY NOTHING (plan P4-D741; HIPAA first):
    version 0.1.0 wrote a real `bed 4 Smith` or `clotted, daughter called`
    among a twin's results word for word, and its check let it pass.
    AMONG NUMBERS, DATES AND TIMES EVERY TEXT WHOSE WORDS 1 TO
    `RARE_HOLDERS_MOST` PEOPLE WRITE IS THEIRS, WHATEVER IT SAYS
    (`hemolyzed` too), each number in it read as one mark
    (`inside_text.typed_form`). Where more write `0 kg` or `not detected`, the
    words are the column's own, and a text of theirs is somebody's only where
    its numbers point to one person (`call 319-555-0142`, `drawn Mar 4`,
    `chart 1234`; `_points_at_one`) and so few hold that very text.
    NEVER ONE: a number, and an amount with its marks (`_an_amount`: `<0.15`,
    `>10000000`, `2+`), but one of seven figures or more among dates or times,
    which may be a telephone's; a time of the day there, and a date among
    dates (`_a_moment`); a cell in the form half of the column's wear, but an
    age past 89; any other text without a letter (`5-10`), unless its numbers
    point to one person or may be a day; and, where more than one cell in
    `TEXTS_ONE_IN` is a text, so that the column is a list too, a rare text
    whose every word more people write in it (`pt refused` beside `pt asleep`
    and `refused`).
    IN A SHORT LIST, whose rare labels may be ordinary words, and among codes,
    whose rare ones are no identifier, only what says something of a person
    (`_says_who`) in a text so few hold. Each different text is judged once. A
    fixed function of the four.
    """
    among = _among(column)
    written: "dict[int, int]" = {}
    # ...each text to judge, with what the people who write it are counted by: itself, its words together, each word.
    counted: "dict[int, tuple[int, ...]]" = {}
    of_word: "dict[str, int]" = {}
    aged = _says_ages(column.form)
    for row, digest in enumerate(read.digests):
        if not texts[row] or digest == _MISSING_DIGEST or digest in written:
            continue
        written[digest] = row
        text = texts[row]
        if column.coded and read.values[row] is not None:
            continue
        amount = bool(among) and _an_amount(text)
        if amount and (among == AMONG_NUMBERS or _figures_of(text) < taxonomy.IDENTIFIER_WORD_FIGURES):
            continue
        if among and not amount:
            if among != AMONG_NUMBERS and _a_moment(text, among):
                continue
            words = inside_text.typed_form(text)
            if words == column.form and not (aged and taxonomy.identifier_words_form(text) == taxonomy.WORDS_AGE_PAST_89):
                continue
            lettered = [word for word in _pieces(words, " ") if _holds_a_letter(word)]
            for word in lettered:
                if word not in of_word:
                    of_word[word] = _digest("v" + _small_word(word))
            counted[digest] = (digest, _digest("w" + words)) + tuple(of_word[word] for word in lettered)
        else:
            counted[digest] = (digest,)
    # ...`RARE_HOLDERS_MOST` and one people at most a text, its words and a word.
    people: "dict[int, set[int]]" = {key: set() for digest in counted for key in counted[digest]}
    present = 0
    held = 0
    for row in range(len(texts)) if counted else ():
        digest = read.digests[row]
        present += digest != _MISSING_DIGEST
        if digest not in counted:
            continue
        held += 1
        for key in counted[digest]:
            if len(people[key]) <= RARE_HOLDERS_MOST:
                people[key] |= {units[row]}
    few = {key for key in people if len(people[key]) <= RARE_HOLDERS_MOST}
    a_list = TEXTS_ONE_IN * held > present
    rare: "set[int]" = set()
    sought: "set[int]" = set()
    shared: "set[int]" = set()
    memo: "dict[str, frozenset[int]]" = {}
    for digest in counted:
        text = texts[written[digest]]
        keys = counted[digest]
        if digest not in few:
            theirs = False
        elif len(keys) == 1:
            theirs = _says_who(column, text)
        elif keys[1] not in few:
            theirs = _points_at_one(text)
        elif len(keys) > 2 and (not a_list or any(key in few for key in keys[2:])):
            theirs = True
        else:
            theirs = _says_who(column, text) or _points_at_one(text) or _shown_by(text) == _SHOWS_A_DAY
        if theirs:
            rare |= {digest}
            sought |= _element_digests(text, True, memo, True)
        else:
            shared |= {_digest("e" + element) for element in elements(text, False)}
    return rare, sought - shared


def _of_an_address(character: str) -> bool:
    """Whether a letter, a figure or a mark may stand in an e-mail address beside its `@`."""
    return _holds_a_letter(character) or "0" <= character <= "9" or character in _ADDRESS_MARKS


def _contacts_in(text: str) -> "frozenset[str]":
    """The e-mail addresses, web addresses and social security numbers that stand in a text, alone or among its words, in small letters (plan P4-D742).

    NO CHECK READ THEM INSIDE A SENTENCE, in 0.1.0 neither: one real `send
    results to maria.brisk@site.org` copied passed all five. An e-mail
    address is letters, figures and `_ADDRESS_MARKS` on both sides of an `@`,
    two letters or more behind its last point (no `5mg@8.30`); a web address a
    word with `://` or `www.` in it, kept without them (`site.org/brisk`); a
    social security number nine figures in groups of three, two and four
    (`taxonomy.social_security_form`), kept as its figures. Guarantees:
    linear; a fixed function of the text. Raises TypeError for a cell that is
    not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    small = text.lower()
    found: "set[str]" = set()
    for at in range(len(small)) if "@" in small else ():
        if small[at] != "@":
            continue
        start, end = at, at + 1
        while start > 0 and _of_an_address(small[start - 1]):
            start -= 1
        while end < len(small) and _of_an_address(small[end]):
            end += 1
        while small[end - 1] in _ADDRESS_MARKS:
            end -= 1
        last = _pieces(small[at + 1:end], ".")[-1]
        if start < at and len(last) > 1 and len(last) < end - at - 1 and not _figures_of(last):
            found |= {small[start:end]}
    for word in text.split() if "://" in small or "www." in small else ():
        opened = _pieces(_small_word(word), "://")
        rest = _pieces(opened[-1], "www.")
        if (len(opened) > 1 or len(rest) > 1) and rest[-1]:
            found |= {rest[-1]}
    if _figures_of(small) >= 9:
        written = " " + small + " "
        for at in range(1, len(written) - _SOCIAL_SECURITY_LONG):
            number = written[at:at + _SOCIAL_SECURITY_LONG]
            if number[3] != number[6] or _figures_of(number) != 9 or _figures_of(written[at - 1] + written[at + _SOCIAL_SECURITY_LONG]):
                continue
            if taxonomy.social_security_form(number) == "separated":
                found |= {number[:3] + number[4:6] + number[7:]}
    return frozenset(found)


def _contacts_held(texts: "list[str]", read: _Cells, units: "list[int]", things: bool) -> "tuple[set[int], set[int]]":
    """The contacts (`_contacts_in`) in a column's texts, as digests: those that 1 to `RARE_HOLDERS_MOST` people hold, in whatever words, and those that more do.

    Who holds the ADDRESS is counted, not who holds the sentence: a
    laboratory's mailbox stands in a hundred remarks of one patient each and
    is nobody's. In a column of names of ``things`` or of codes a web address
    is left out: a catalogue names its entries by them.
    """
    holders: "dict[int, set[int]]" = {}
    memo: "dict[int, frozenset[int]]" = {}
    for row, digest in enumerate(read.digests):
        if not texts[row] or digest == _MISSING_DIGEST:
            continue
        if digest not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            memo[digest] = frozenset(
                _digest("c" + contact) for contact in _contacts_in(texts[row]) if not things or "@" in contact or _all_figures(contact)
            )
        for contact in memo[digest]:
            people = holders[contact] if contact in holders else set()
            holders[contact] = people | {units[row]} if len(people) <= RARE_HOLDERS_MOST else people
    few = {contact for contact in holders if len(holders[contact]) <= RARE_HOLDERS_MOST}
    return few, set(holders) - few


def _contacts_met(texts: "list[str]", read: _Cells, held: "set[int]") -> int:
    """How many of a column's twin cells hold one of ``held``, in whatever words (`_contacts_held`)."""
    memo: "dict[int, bool]" = {}
    met = 0
    for row, digest in enumerate(read.digests):
        if not texts[row] or digest == _MISSING_DIGEST:
            continue
        if digest not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            memo[digest] = any(_digest("c" + contact) in held for contact in _contacts_in(texts[row]))
        met += memo[digest]
    return met


def _things_held(column: ColumnPlan, cells: "list[str]", read: _Cells, units: "list[int]") -> _Things:
    """What a column of names of things (`ColumnPlan.things`) still holds of persons (lane CHECK, plan P4-D681).

    What stays as in any text column (`_details_held`, `_held_elements`): a
    contact, a long number, a relative's or a titled person's name is sought
    whoever holds it, and a whole cell counts where 1 to `RARE_HOLDERS_MOST`
    people hold it. What the person's answer changes: a value that looks
    like a name by its form alone is a thing's and is not counted (initials
    are, where the whole cell is a name written so); and one that holds a
    common given name or a day is sought only where few people hold it.
    """
    shown: "dict[str, tuple[str, int]]" = {}
    holders: "dict[int, set[int]]" = {}
    for row in range(len(cells)):
        digest = read.digests[row]
        if digest == _MISSING_DIGEST:
            continue
        cell = cells[row]
        if cell not in shown:
            what = _shown_by(cell)
            coded = (what == _SHOWS_FIGURES and (
                _one_words_length(cell) in column.code_lengths or _form_of(cell) in column.code_forms
            )) or (what == _SHOWS_A_DAY and column.pairs and _two_numbers(cell) is not None)
            if what == _SHOWS_INITIALS and not taxonomy.a_persons_name(cell):
                what = _SHOWS_A_NAME
            shown[cell] = (_SHOWS_NOTHING if coded else what, digest)
        if shown[cell][0] in (_SHOWS_NOTHING, _SHOWS_A_NAME):
            continue
        if digest not in holders:
            holders[digest] = set()
        if len(holders[digest]) <= RARE_HOLDERS_MOST:
            holders[digest] |= {units[row]}
    few = {digest for digest in holders if len(holders[digest]) <= RARE_HOLDERS_MOST}
    rare: "set[int]" = set()
    days: "dict[int, int]" = {}
    fractions: "dict[int, int]" = {}
    dated: "dict[int, set[int]]" = {}
    worded: "dict[int, set[int]]" = {}
    sought: "set[int]" = set()
    memo: "dict[str, frozenset[int]]" = {}
    named = 0
    given = 0
    for cell in shown:
        what, digest = shown[cell]
        named += 1 if what in _SHOWN_NAMES else 0
        given += 1 if what == _SHOWS_A_GIVEN_NAME else 0
        if what in (_SHOWS_NOTHING, _SHOWS_A_NAME):
            continue
        words = cell
        apart = _dates_set_apart(cell) if what == _SHOWS_A_DAY else None
        if apart is not None:
            said = _dated_words(apart)
            people = worded[said] if said in worded else set()
            worded[said] = people | holders[digest] if len(people) <= RARE_HOLDERS_MOST else people
        if what == _SHOWS_A_DAY and digest in few:
            if apart is not None:
                # ...a date is no part of the numbers beside it (`03/14/2031 18 G`): it is judged as a date.
                key = _dated_key(apart, 0)
                dated[key] = dated[key] | holders[digest] if key in dated else holders[digest]
                words = apart[0]
            elif _a_fraction_alone(cell):
                fractions[digest] = _figured_words(cell)
            else:
                days[digest] = _figured_words(cell)
        elif digest in few:
            rare |= {digest}
        if what in (_SHOWS_A_DETAIL, _SHOWS_FIGURES) or (what in (_SHOWS_A_GIVEN_NAME, _SHOWS_A_DAY) and digest in few):
            sought |= _element_digests(words, True, memo, True)
    common = {said for said in worded if len(worded[said]) > RARE_HOLDERS_MOST}
    return _Things(rare, days, fractions, dated, common, sought, named, given)


def _figured_words(text: str) -> int:
    """The words of a text that hold a figure, each with the word before it and the one after, as one number: what the names of one code write alike whatever else tells them apart (`SEP 3 FRAG; (LEFT SIDE)`, `Sep 3 frag; (right side)`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    words = [_small_word(word) for word in text.split()]
    figured = [any("0" <= character <= "9" for character in word) for word in words]
    kept = ""
    for at in range(len(words)):
        if any(figured[max(at - 1, 0): at + 2]):
            kept = kept + " " + words[at]
    return _digest("d" + kept)


def _dated_words(apart: "tuple[str, str, int]") -> int:
    """A text with a date (`_dates_set_apart`) without it, as one number: its words, and where its dates stand."""
    return _digest(parsing.folded(apart[0]) + apart[1])


def _dated_key(apart: "tuple[str, str, int]", weeks: int) -> int:
    """A text with a date (`_dates_set_apart`) as one number, the date moved by ``weeks`` weeks."""
    return hash((_dated_words(apart), apart[2] + 7 * weeks))


def _dated_met(
    cells: "list[str]", units: "list[int]", held: "dict[int, set[int]]", common: "set[int]", by: str = "weeks"
) -> "tuple[tuple[int, int], tuple[int, int]]":
    """WHAT CHANCE MAKES OF TEXTS WITH A DATE (lane CHECK, plan P4-D688): how many of the twin's texts with a date, each counted once a person, are one of ``held`` (`_Things.dated`), and how many are with their dates moved by one to `TEXT_WEEKS_MOVED` weeks (``by``: weeks, months or years), back and on, over all those moves; first of the texts whose words many people share (``common``), then of the others.

    A twin that writes `Drain placed 03/14/2031, left side` with a made-up
    date meets a real one as often as it does with the date a week or three
    away; a twin that copies real texts meets them on their own dates alone.
    APART, for a hundred chance matches of a sentence every patient has would
    hide the one whose words are a single patient's. AND A PATIENT SEEN EVERY
    WEEK, whose texts, copied, are met again a week away, hides nothing: a
    moved text that only the people who hold the unmoved one hold is no
    chance and is not counted.
    """
    apart: "dict[str, tuple[str, str, int] | None]" = {}
    seen: "set[int]" = set()
    nobody: "set[int]" = set()
    met = [0, 0]
    moved = [0, 0]
    for row in range(len(cells)):
        cell = cells[row]
        if cell not in apart:
            if len(apart) >= _MEMO_MOST:
                apart = {}
            apart[cell] = None if parsing.is_missing_text(cell) else _dates_set_apart(cell)
        dated = apart[cell]
        if dated is None:
            continue
        key = _dated_key(dated, 0)
        once = hash((units[row], key))
        if once in seen:
            continue
        seen |= {once}
        said = _dated_words(dated)
        which = 0 if said in common else 1
        people = held[key] if key in held else nobody
        met[which] += 1 if people else 0
        for day in _days_moved(dated[2], by):
            away = hash((said, day))
            moved[which] += 1 if away in held and held[away] - people else 0
    return (met[0], moved[0]), (met[1], moved[1])


def _calendars(weeks: int, same_day: int) -> int:
    """How many moved texts met a real one (`_dated_met`): by the weeks, or by the same day of other months or years where these met `CALENDAR_TIMES` as many and more, as dates of one calendar do and others do not. The larger of three counts, taken always, let nine of one real patient's weekly texts go."""
    return same_day if same_day >= CALENDAR_TIMES * (weeks + 2) else weeks


def _own_values(keys: "list[int]", values: "list[int]", units: "list[int]") -> "set[int]":
    """The values of one column that are another's own, as names are their codes' in a list, both given as digests: each the value of more than half of some key's rows, on rows of two people or more; none at all where the two columns do not go together so (lane CHECK, plan P4-D681).

    They do where each key two people or more hold stands beside one value in
    19 of 20 of its rows, such rows half of the rows or more. A value on
    nearly every row goes with any key, so a column where two rows in two
    hold the same value as often as not says nothing. A remark typed where
    a code's name should stand is no key's own value, NOR IS ONE BESIDE A
    CODE ONE PERSON ALONE HOLDS: that the others' codes have their names says
    nothing of it (the review of 0.1.1, item 4). A column of more than
    `_MEMO_MOST` different keys, or of one in two rows, is no list of codes.
    """
    if len(set(keys)) > min(_MEMO_MOST, len(keys) // 2):
        return set()
    rows: "dict[int, dict[int, int]]" = {}
    whole: "dict[int, int]" = {}
    first: "dict[int, int]" = {}
    shared: "set[int]" = set()
    every = 0
    for key, value, unit in zip(keys, values, units):
        if key == _MISSING_DIGEST or value == _MISSING_DIGEST:
            continue
        every += 1
        # ...the key and the pair, each with the first person who holds it, and those a second person holds.
        for one in (key, hash((key, value))):
            if one not in first:
                first[one] = unit
            elif first[one] != unit:
                shared |= {one}
        if key not in rows:
            rows[key] = {}
        _count_in(rows[key], value, 1)
        _count_in(whole, value, 1)
    size = {key: sum(rows[key][value] for value in rows[key]) for key in rows}
    read = sum(size[key] for key in rows if key in shared)
    same = sum(max(rows[key][value] for value in rows[key]) for key in rows if key in shared)
    alike = sum(whole[value] * whole[value] for value in whole)
    if 2 * read < every or 20 * same < 19 * read or 2 * alike > every * every:
        return set()
    return {
        value for key in rows for value in rows[key]
        if 2 * rows[key][value] > size[key] and hash((key, value)) in shared
    }


def _element_digests(
    cell: str, held: bool, memo: "dict[str, frozenset[int]]", things: bool = False
) -> "frozenset[int]":
    """A cell's identifier elements (`elements`) as digests, a memo for repeated cells."""
    if cell in memo:
        return memo[cell]
    found = frozenset(_digest("e" + element) for element in elements(cell, held, things))
    if len(memo) < _MEMO_MOST:
        memo[cell] = found
    return found


def _held_elements(cells: "list[str]", read: _Cells, details: "set[int]") -> "set[int]":
    """The identifier elements (`elements`, held) of a text column's real cells that hold a person's details (`_details_held`), as digests."""
    found: "set[int]" = set()
    memo: "dict[str, frozenset[int]]" = {}
    for row in range(len(cells)):
        if read.digests[row] in details:
            found |= _element_digests(cells[row], True, memo)
    return found


def _cells_meeting(cells: "list[str]", read: _Cells, held: "set[int]") -> int:
    """A text column's twin cells any of whose elements (`elements`, looked up) is one of ``held``; 0 without reading a cell where none is held."""
    if not held:
        return 0
    memo: "dict[str, frozenset[int]]" = {}
    met = 0
    for row in range(len(cells)):
        if read.digests[row] == _MISSING_DIGEST:
            continue
        if any(element in held for element in _element_digests(cells[row], False, memo)):
            met += 1
    return met


def _label_codes(digests: "list[int]") -> "dict[int, int]":
    """A label column's code for each different present digest, in the order the column first holds them."""
    codes: "dict[int, int]" = {}
    for digest in digests:
        if digest != _MISSING_DIGEST and digest not in codes:
            codes[digest] = min(len(codes), _UNSEEN_LABEL)
    return codes


def _label_code(codes: "dict[int, int]", digest: int) -> int:
    if digest == _MISSING_DIGEST:
        return _NO_LABEL
    return codes[digest] if digest in codes else _UNSEEN_LABEL


def _whole_years(value: float) -> int:
    """The whole number at or below a value: an age's whole years."""
    whole = int(value)
    return whole - 1 if whole > value else whole


def _combination_part(column: ColumnPlan, read: _Cells) -> "list[int] | None":
    """C5's part of a column: a label or a column of numbers of few levels as written, an age's whole year, a place's first three characters; None for no part, and for a column that says nothing of the person (`ColumnPlan.fact`)."""
    if not column.fact:
        return None
    if column.kind == KIND_LABEL:
        return read.digests
    if column.kind == KIND_NUMBER and column.age:
        return [_MISSING_DIGEST if value is None else _digest(f"a{_whole_years(value)}") for value in read.values]
    if column.kind == KIND_NUMBER and len(set(read.digests)) <= LABEL_LEVELS_MOST + 1:
        return read.digests
    if column.kind == KIND_IDENTIFIER and column.place:
        return [
            _MISSING_DIGEST if spelling == _MISSING else _digest("p" + spelling[:3])
            for spelling in read.spellings
        ]
    return None


def _people_read(units: "list[int]", people: int) -> "list[list[int]]":
    """The rows of about `ALIKE_PEOPLE` people of two rows or more, at most `ALIKE_ROWS` each, chosen by a fixed mix of their number: what `_alike` reads."""
    cut = (ALIKE_PEOPLE << 32) // max(people, 1)
    rows: "dict[int, list[int]]" = {unit: [] for unit in range(people) if _mix(unit ^ _ALIKE_SALT) >> 32 < cut}
    for row in range(len(units)):
        if units[row] in rows and len(rows[units[row]]) < ALIKE_ROWS:
            rows[units[row]] += [row]
    return [rows[unit] for unit in rows if len(rows[unit]) > 1]


def _numbered(digests: "list[int]", units: "list[int] | None") -> "list[int]":
    """Each row's key as a number, in the order the column first holds them, -1 for no value; no number at all where a key is two people's (``units``, each row's person): such a column numbers no person's stays."""
    numbers: "dict[int, int]" = {}
    owners: "list[int]" = []
    out: "list[int]" = []
    for row in range(len(digests)):
        digest = digests[row]
        if digest == _MISSING_DIGEST:
            out += [-1]
            continue
        if digest not in numbers:
            numbers[digest] = len(numbers)
            owners += [units[row] if units is not None else 0]
        elif units is not None and owners[numbers[digest]] != units[row]:
            return []
        out += [numbers[digest]]
    return out


def _alike(digests: "list[int]", people: "list[list[int]]") -> bool:
    """Whether a column says something of the person: two rows of one person are more alike in it than two rows of two people are, by `OF_THE_PERSON_SHARE` of the way to always (lane CHECK, plan P4-D686).

    An age, a gender, a ward or an insurance stays with a person from row to
    row; the name, the unit and the normal range of a laboratory test, or a
    diagnosis and its name, go with the test and the diagnosis. MEASURED on
    nine public and invented tables: facts of a person or of a stay .30 to
    1.0, columns of a catalogue .21 or less. Each person read weighs one.
    """
    if not people:
        return True
    same = 0.0
    shares: "dict[int, float]" = {}
    for rows in people:
        held: "dict[int, int]" = {}
        for row in rows:
            _count_in(held, digests[row], 1)
        size = len(rows)
        same += sum(held[value] * (held[value] - 1) for value in held) / (size * (size - 1))
        for value in held:
            shares[value] = (shares[value] if value in shares else 0.0) + held[value] / size
    chance = math.fsum((shares[value] / len(people)) * (shares[value] / len(people)) for value in shares)
    return (same / len(people) - chance) * 1000 >= OF_THE_PERSON_SHARE * (1.0 - chance)


def _rows_repeat(digests: "list[int]") -> bool:
    """Whether a table's rows repeat: at most three different rows in four, read on the digests of one residue in eight (so at an eighth of the memory)."""
    read = [digest for digest in digests if digest & 7 == 0]
    return 4 * len(set(read)) <= 3 * len(read)


def _open_values(
    column: ColumnPlan, digests: "list[int]", units: "list[int]", halves: bytearray
) -> "tuple[set[int], set[int], set[int]]":
    """The values of a column each half holds and that name nobody: every one of a column the person released, else the ones more than `RARE_HOLDERS_MOST` people hold ("no value" is read as any other); and, last, those of them held by one person more than that and no other.

    ...which are open to a twin's row and not to a real one: a row's own
    person is no other person who holds its value. Read as if they were, the
    real rows were open more often than the rows of a second real sample, and
    perfect twins of a table of results of two decimals failed.
    """
    edge: "set[int]" = set()
    if column.released:
        named: "set[int]" = set(digests)
    else:
        rows: "dict[int, int]" = {}
        for digest in digests:
            rows[digest] = rows[digest] + 1 if digest in rows else 1
        people: "dict[int, set[int]]" = {digest: set() for digest in rows if rows[digest] > RARE_HOLDERS_MOST}
        for row in range(len(digests)):
            digest = digests[row]
            if digest in people and len(people[digest]) <= RARE_HOLDERS_MOST + 1:
                people[digest] |= {units[row]}
        named = {digest for digest in people if len(people[digest]) > RARE_HOLDERS_MOST}
        edge = {digest for digest in named if len(people[digest]) == RARE_HOLDERS_MOST + 1}
    first = {digest for digest, half in zip(digests, halves) if half == 0 and digest in named}
    second = {digest for digest, half in zip(digests, halves) if half == 1 and digest in named}
    return first, second, edge


def _fold_open(side: _Side, digests: "list[int]", first: "set[int]", second: "set[int]") -> None:
    """Each row's two flags (`_Side.open_to`) with one more column's values read: a row stays open to a half while every value of it is one of that half's open ones."""
    if not side.open_to:
        side.open_to = (bytearray(b"\x01") * side.rows, bytearray(b"\x01") * side.rows)
    side.open_to = (
        bytearray(1 if flag and digest in first else 0 for flag, digest in zip(side.open_to[0], digests)),
        bytearray(1 if flag and digest in second else 0 for flag, digest in zip(side.open_to[1], digests)),
    )


def _held_words(digests: "list[int] | bytearray") -> bytearray:
    """A walk's running digests as words (a list made words, words kept as they are)."""
    return digests if isinstance(digests, bytearray) else _words_held(digests)


def _items_held(digests: "list[int]") -> "tuple[bytes, bytes, bytes]":
    """A column's digests cut to 24 bits, 0 for no value, a run of bytes for each eight of them: three bytes a row, so C3's whole lists may read every column. Two different values in 16 million meet, and a whole list only where all of its values do."""
    cut = [0 if digest == _MISSING_DIGEST else digest % 0xFFFFFF + 1 for digest in digests]
    return bytes(item & 255 for item in cut), bytes(item >> 8 & 255 for item in cut), bytes(item >> 16 for item in cut)


def _items_listed(held: "tuple[bytes, bytes, bytes]") -> "list[int]":
    """Every row's item of a column held so (`_items_held`), in row order."""
    return [low | middle << 8 | high << 16 for low, middle, high in zip(held[0], held[1], held[2])]


def _item_numbers(held: "tuple[bytes, bytes, bytes]", values: "list[float | None]") -> "dict[int, float]":
    """The number each item of a column of numbers or dates stands for (`_items_held`)."""
    found: "dict[int, float]" = {}
    for item, value in zip(_items_listed(held), values):
        if value is not None and item not in found:
            found[item] = value
    return found


def _side_held(side: _Side) -> None:
    """The walk's four running digests held as words, as soon as the walk ends (lane W5-2M)."""
    side.row_digest = _held_words(side.row_digest)
    side.reading_digest = _held_words(side.reading_digest)
    side.date_digest = _held_words(side.date_digest)
    side.combination = _held_words(side.combination)
    side.fine = _held_words(side.fine)


def _take_common(side: _Side, column: ColumnPlan, read: _Cells) -> None:
    """The digests every walk folds in: the row's (C1, every column but the identifiers, which C4 reads), the readings' and the dates' (C3), the combination's (C5)."""
    if column.kind != KIND_IDENTIFIER:
        side.row_digest = _fold_in(_words_listed(side.row_digest), read.digests)
    side.held = _present_flags(side.held, read.digests)
    if column.kind == KIND_NUMBER:
        side.reading_digest = _fold_in(_words_listed(side.reading_digest), read.digests)
        side.reading_present = _present_flags(side.reading_present, read.digests)
    if column.kind == KIND_DATE:
        side.date_digest = _fold_in(_words_listed(side.date_digest), read.digests)
        side.date_present = _present_flags(side.date_present, read.digests)
    part = _combination_part(column, read)
    if part is not None:
        side.combination = _fold_in(_words_listed(side.combination), part)
        side.combined += 1
    if column.fine:
        side.fine = _fold_in(_words_listed(side.fine) if side.fined else [0] * side.rows, read.digests)
        side.fined += 1


def _walk_real(table: reading.Table, plan: "Plan | None", person: str, seed: int) -> "tuple[_Side, _Real]":
    """The real table's walk, group by group: its plan (given or read), its halves and every set the checks look up."""
    names = table.column_names
    side = _new_side(table.n_rows)
    person_at = _person_place(table, person, plan)
    people = table.n_rows
    if person_at >= 0:
        people = _number_people(side, reading.column_values(table, person_at))
    halves = bytearray(_half_of(seed, unit) for unit in side.unit)
    real = _Real(
        Plan((), person_at, plan.source if plan is not None else "read"), halves, people, {}, {}, {}, {}, {}, {}, False,
        {},
    )
    columns: "list[ColumnPlan]" = []
    many_hold: "set[int]" = set()
    # ...some people of several rows, and, of A TABLE THAT LISTS ROWS ABOUT EACH PERSON, the same: its columns that
    # say nothing of the person are no part of C5.
    several = _people_read(side.unit, people) if people < side.rows else []
    day_like: "dict[int, tuple[list[int], dict[int, int], dict[int, int]]]" = {}
    listed = several if side.rows >= LISTED_ROWS_LEAST * people else []
    for start, end in reading.column_groups(table):
        for at in range(start, end):
            cells = reading.column_values(table, at)
            given = plan.columns[at] if plan is not None else ColumnPlan(names[at])
            if at == person_at:
                given = dataclasses.replace(given, kind=KIND_IDENTIFIER)
            column = _kind_of(given, cells, side.unit if person_at >= 0 else None)
            read = _read_cells(column, cells, column.kind == KIND_IDENTIFIER and column.place)
            if column.kind == KIND_DATE and read.clocked == 0:
                # ...a date column whose real cells hold no clock is read
                # at its calendar day in the twin too (`ColumnPlan.days`);
                # its real cells already are.
                column = dataclasses.replace(column, days=True)
            if (listed and column.kind in (KIND_LABEL, KIND_NUMBER) and not column.age
                    and _combination_part(column, read) is not None and not _alike(read.digests, listed)):
                column = dataclasses.replace(column, fact=False)
            elif (several and column.kind == KIND_NUMBER and not (column.age or column.coded)
                    and _combination_part(column, read) is None and _alike(read.digests, several)):
                column = dataclasses.replace(column, fine=True)
            _take_common(side, column, read)
            if column.kind == KIND_NUMBER and read.numbers and read.many_decimals * 2 >= read.numbers:
                real.chance_free = True
            if column.kind in (KIND_NUMBER, KIND_DATE):
                units = _standard_units(read.values)
                real.columns_units[at] = units
                codes = [_encoded(value, units) for value in read.values]
                side.numbers += [(bytes(code & 255 for code in codes), bytes(code >> 8 for code in codes))]
            if column.kind == KIND_LABEL:
                label_codes = _label_codes(read.digests)
                real.label_codes[at] = label_codes
                side.labels += [bytes(_label_code(label_codes, digest) for digest in read.digests)]
            if column.kind == KIND_DATE:
                rare = _rare_in_halves(read, side.unit, halves)
                real.date_rare[at] = rare
                real.date_fresh[at] = _fresh_dates(read, side.unit, halves, rare)
            if column.kind == KIND_IDENTIFIER:
                real.placeholder_sets[at] = _placeholders(cells, None if at == person_at else side.unit)
                real.identifier_sets[at] = set(digest for digest in read.digests if digest != _MISSING_DIGEST)
                if column.released and not named_as_an_identifier(column.name):
                    real.identifier_sets[at] -= _names_nobody(cells, side.unit)
                _keep_names(real, at, column.name, cells, side.unit)
                if several and at != person_at and len(side.stays) < STAY_COLUMNS_MOST:
                    stays = _numbered(read.digests, side.unit)
                    if people < len(set(stays)) and 10 * len(set(stays)) <= 9 * side.rows:
                        side.stays += [stays]
                        real.stays_at += [at]
            if several and column.kind != KIND_IDENTIFIER:
                # ...EVERY COLUMN THAT CAN HOLD A PATIENT'S HISTORY, not one of them (the review of 0.1.1, item 8): it
                # changes within a person, and its different values make more lists than the table has people.
                different = len(set(read.digests))
                if (different > 60 or 1 << different > people) and not _alike(read.digests, several):
                    side.items += [_items_held(read.digests)]
                    real.items_at += [at]
                    if column.kind in (KIND_NUMBER, KIND_DATE) and different <= _MEMO_MOST:
                        real.item_numbers[at] = _item_numbers(side.items[-1], read.values)
            if column.things:
                things = _things_held(column, cells, read, side.unit)
                real.detail_sets[at] = things.rare
                real.element_sets[at] = things.sought
                if things.named:
                    real.things += [(column.name, things.named, things.given)]
                if things.dated:
                    real.dated_sets[at] = (things.dated, things.common)
                if things.days or things.fractions:
                    day_like[at] = (read.digests, things.days, things.fractions)
            elif column.kind == KIND_TEXT or (column.released and column.kind == KIND_LABEL):
                # ...a list of labels too where the person released it and it names some persons (`_released_kind`).
                every_detail, rare_details = _details_held(cells, read, side.unit)
                real.detail_sets[at] = rare_details
                real.element_sets[at] = _held_elements(cells, read, every_detail)
            texts = _texts_among(column, cells, read)
            if _among(column) or (column.kind in (KIND_NUMBER, KIND_DATE, KIND_LABEL) and at not in real.element_sets):
                notes = _notes_held(column, texts, read, side.unit)
                if notes[0]:
                    real.notes[at] = notes
            if column.kind != KIND_IDENTIFIER:
                few, many = _contacts_held(texts, read, side.unit, column.things or column.coded)
                many_hold |= many
                if few:
                    real.contacts[at] = few
            columns += [column]
    real.plan = Plan(tuple(columns), person_at, real.plan.source)
    # ...an address many people hold in one column is nobody's in another.
    real.contacts = {at: real.contacts[at] - many_hold for at in real.contacts if not real.contacts[at] <= many_hold}
    repeat = not real.chance_free and _rows_repeat(_words_listed(side.row_digest))
    _side_held(side)
    for other in range(len(columns)) if day_like else ():
        # ...`Laceration 2/3 of the depth` and `Radiologic examination, MAR 3 view` read as a month and a day. In a remark
        # that is a date of the patient's; in the name a list gives its code it is the list's own words. Where each code
        # has its one name, a name that two people hold beside its code is freed, a side or a case apart
        # (`_figured_words`); where each name has its one code, a fraction alone.
        listing = columns[other].kind in (KIND_LABEL, KIND_TEXT) or (columns[other].coded and columns[other].kind == KIND_NUMBER)
        if not (columns[other].released and listing):
            continue
        beside = _read_cells(columns[other], reading.column_values(table, other), False).digests
        for at in day_like:
            names_read, days, fractions = day_like[at]
            if other == at or not (days or fractions):
                continue
            written = {**days, **fractions}
            own = _own_values(beside, [written[name] if name in written else name for name in names_read], side.unit)
            if own:
                days = {name: days[name] for name in days if days[name] not in own}
                fractions = {name: fractions[name] for name in fractions if fractions[name] not in own}
            elif fractions:
                pairs = [hash((name, code)) for name, code in zip(names_read, beside)]
                own = _own_values(names_read, pairs, side.unit)
                told = {name for name, pair in zip(names_read, pairs) if pair in own}
                fractions = {name: fractions[name] for name in fractions if name not in told}
            day_like[at] = (names_read, days, fractions)
    for at in day_like:
        real.detail_sets[at] |= set(day_like[at][1]) | set(day_like[at][2])
    if repeat:
        # ...THE ROWS OF THIS TABLE REPEAT: C1 has to know which of them are made of a list's entries (`_check_rows`),
        # so its columns are read once more, against what each half holds of them.
        for start, end in reading.column_groups(table):
            for at in range(start, end):
                if columns[at].kind != KIND_IDENTIFIER:
                    digests = _read_cells(columns[at], reading.column_values(table, at), False).digests
                    first, second, edge = _open_values(columns[at], digests, side.unit, halves)
                    real.open_sets[at] = (first, second)
                    _fold_open(side, digests, first - edge, second - edge)
    return side, real


def _walk_twin(table: reading.Table, real: _Real, chosen: "list[int]") -> "tuple[_Side, _Twin]":
    """The twin's walk, read by the real table's plan: its digests, C4's counts, and C2's codes of the chosen rows."""
    plan = real.plan
    side = _new_side(table.n_rows)
    people = table.n_rows
    if plan.person >= 0:
        people = _number_people(side, reading.column_values(table, plan.person))
    found = _Twin(people, [], [], [], [], [], [], [])
    for start, end in reading.column_groups(table):
        for at in range(start, end):
            column = plan.columns[at]
            cells = reading.column_values(table, at)
            read = _read_cells(column, cells, column.kind == KIND_IDENTIFIER and column.place)
            _take_common(side, column, read)
            if at in real.open_sets:
                _fold_open(side, read.digests, *real.open_sets[at])
            if column.kind == KIND_NUMBER and column.age:
                over = sum(1 for value in read.values if value is not None and value > AGE_TOP)
                found.ages += [(column.name, over)]
            if column.kind == KIND_DATE:
                rare = real.date_rare[at]
                tally = dataclasses.replace(real.date_fresh[at])
                crowded = _crowded_days(read, side.unit)
                for row in range(len(read.digests)):
                    digest = read.digests[row]
                    if digest != _MISSING_DIGEST:
                        # ...its spelling or its calendar day (`_fresh_dates`); a crowd's day is read once, below.
                        day = read.days[row]
                        first = digest not in crowded and (digest in rare[0] or day in rare[0])
                        second = digest not in crowded and (digest in rare[1] or day in rare[1])
                        tally.twin_total += 1
                        tally.twin_in_first += 1 if first else 0
                        tally.twin_in_second += 1 if second else 0
                        tally.twin_in_both += 1 if first and second else 0
                found.dates += [(column.name, tally)]
                if crowded:
                    found.crowds[at] = (len(crowded), *_crowded_met(read, crowded, rare))
            if at in real.items_at:
                side.items += [_items_held(read.digests)]
            if at in real.stays_at:
                side.stays += [_numbered(read.digests, None)]
            texts = _texts_among(column, cells, read)
            if any(texts):
                met = _met_elsewhere(texts, real, at)
                if met[0] or met[1]:
                    found.elsewhere[at] = met
            if at in real.contacts:
                told = _contacts_met(texts, read, real.contacts[at])
                if told:
                    found.contacts[at] = told
            if at in real.notes:
                rare_notes, said_in_them = real.notes[at]
                copied = sum(1 for digest in read.digests if digest in rare_notes)
                retold = _cells_meeting(texts, read, said_in_them)
                if copied or retold:
                    found.notes[at] = (copied, retold)
            if column.kind == KIND_IDENTIFIER:
                held = real.identifier_sets[at]
                kept = real.placeholder_sets[at] if at in real.placeholder_sets else set()
                # ...a twin cell written exactly as a placeholder the floor of people share is counted apart; every
                # other cell whose key a real cell holds is an identifier met (release 39's outside review, item 9).
                equal = sum(1 for row in range(len(read.digests)) if read.digests[row] != _MISSING_DIGEST
                            and read.digests[row] in held and not (kept and cells[row] in kept))
                found.identifiers += [(column.name, equal)]
                if kept:
                    found.placeholders += [(column.name, sum(1 for cell in cells if cell in kept))]
            if at in real.detail_sets:
                held = real.detail_sets[at]
                equal = sum(1 for digest in read.digests if digest != _MISSING_DIGEST and digest in held)
                found.details += [(column.name, equal)]
                found.elements += [(column.name, _cells_meeting(cells, read, real.element_sets[at]))]
            if at in real.dated_sets:
                shared, others = _dated_met(cells, side.unit, *real.dated_sets[at])
                for by in ("months", "years"):
                    # ...DATES OF ONE CALENDAR, the first of a month or every 7 January, have none a week away: moved to
                    # the same day of another month or year too, and what meets so is what chance makes, but only where
                    # a calendar shows (`_calendars`; the review of 0.1.1, item 11).
                    if shared[0] > _dated_allowed(shared[1]) or others[0] > _dated_allowed(others[1]):
                        again = _dated_met(cells, side.unit, *real.dated_sets[at], by)
                        shared = (shared[0], _calendars(shared[1], again[0][1]))
                        others = (others[0], _calendars(others[1], again[1][1]))
                found.dated += [(column.name, True, *shared), (column.name, False, *others)]
            if column.kind in (KIND_NUMBER, KIND_DATE):
                units = real.columns_units[at]
                found.numbers += [[_encoded(read.values[row], units) for row in chosen]]
            if column.kind == KIND_LABEL:
                label_codes = real.label_codes[at]
                found.labels += [[_label_code(label_codes, read.digests[row]) for row in chosen]]
    _side_held(side)
    return side, found


def _allowed_rate(tally: _Tally, strict: bool) -> "tuple[float, float, float]":
    """The twin's rate, the fresh halves' rate and the rate allowed, each a quotient of the tally's counts.

    Each half against the other is a fresh draw against a reference of
    half the real table, and so is the twin against each half: the
    twin's rate is (its matches in the first half + its matches in the
    second) over its count, and the fresh rate the sum of the two
    halves' rates.

    A twin row is read against both halves, and a common value is
    likely in both, so the twin's two matches of a row move together:
    their covariance, read on the twin's rows matched in both halves, is
    added to the twin's spread (it is no copy: a copied row lies in one
    half). Every spread is widened by the fresh halves' design effect
    over the real table's people (`_design_effect`).

    STRICT (C1 where a column of numbers is written with more than two
    decimals, and C3, beside its own yardstick `_dealt_again`): the
    allowance is the fresh rate and
    `NOISE_ERRORS` standard errors of the fresh halves' own rates, and
    nothing for the twin's: where no fresh half matches the other, no
    twin match is allowed. OTHERWISE (C1 of other tables, the dates of
    C4, C5): the fresh rate, one in `MARGIN_ROWS`, and `NOISE_ERRORS`
    standard errors of the difference as chance alone would spread it:
    the twin's rate and each half's read at the fresh halves' rates,
    each with half a match added (so a half that matched nothing by
    chance at a small size still carries a spread), as binomial shares.
    The twin's own matches never widen its allowance.
    """
    if tally.twin_total == 0 or tally.first_total == 0 or tally.second_total == 0:
        return 0.0, 0.0, 0.0
    first = tally.first_in_second / tally.first_total
    second = tally.second_in_first / tally.second_total
    fresh = first + second
    twin = (tally.twin_in_first + tally.twin_in_second) / tally.twin_total
    if strict:
        variance = first * (1.0 - first) / tally.first_total + second * (1.0 - second) / tally.second_total
        return twin, fresh, fresh + NOISE_ERRORS * math.sqrt(variance * tally.design)
    of_the_twin, of_the_first, of_the_second = _chance_spread(tally)
    variance = of_the_twin + of_the_first + of_the_second
    return twin, fresh, fresh + 1.0 / MARGIN_ROWS + NOISE_ERRORS * math.sqrt(variance * tally.design)


def _chance_spread(tally: _Tally) -> "tuple[float, float, float]":
    """The variance chance gives the twin's rate, the first half's and the second's, over independent rows (`_allowed_rate`, not strict)."""
    smooth_first = (tally.first_in_second + 0.5 * tally.block) / (tally.first_total + 1)
    smooth_second = (tally.second_in_first + 0.5 * tally.block) / (tally.second_total + 1)
    shares = smooth_first * (1.0 - smooth_first) + smooth_second * (1.0 - smooth_second)
    both = tally.twin_in_both / tally.twin_total
    together = both - (tally.twin_in_first / tally.twin_total) * (tally.twin_in_second / tally.twin_total)
    return (
        (shares + 2.0 * max(together, 0.0)) / tally.twin_total,
        smooth_first * (1.0 - smooth_first) / tally.first_total,
        smooth_second * (1.0 - smooth_second) / tally.second_total,
    )


def _ten_thousandths(rate: float) -> str:
    return f"{rate * MARGIN_ROWS:.2f}"


def _matches_said(noun: str, matched: str, tally: _Tally, rate: float) -> str:
    """The twin's matches in words: what was read, against what, how many matched in each half, and the rate.

    Each twin row (cell, patient) is read against EACH half of the real
    table, so the matches can number up to twice the rows; the line says
    so, where it said "26084 of 20000 twin cells' matches ... match", a
    count above the count it was of (lane POLISH-1).
    """
    return (
        f"The twin's {tally.twin_total} {noun}, each read against each half of the real table: "
        f"{tally.twin_in_first + tally.twin_in_second} match(es) with {matched}, {tally.twin_in_first} in the first "
        f"half and {tally.twin_in_second} in the second ({_ten_thousandths(rate)} per 10,000 {noun}; one matching in "
        f"both halves counts twice)."
    )


def _rate_check(
    noun: str, matched: str, tally: _Tally, strict: bool, more: float = 0.0
) -> "tuple[bool, tuple[str, ...]]":
    """Whether a tally passes its rate rule, ``more`` added to the allowance, and its two lines: the twin's count and rate, and the fresh rate beside the allowance."""
    twin, fresh, allowed = _allowed_rate(tally, strict)
    allowed = allowed + more
    lines = (
        _matches_said(noun, matched, tally, twin),
        f"A fresh half of the real table against the other: {_ten_thousandths(fresh)} per 10,000; "
        f"allowed up to {_ten_thousandths(allowed)} per 10,000.",
    )
    return twin <= allowed, lines


def _halves_sets(digests: "list[int] | bytearray", halves: bytearray, rows: "list[int]") -> "tuple[set[int], set[int]]":
    """The digests of the given rows of each half."""
    first: "set[int]" = set()
    second: "set[int]" = set()
    for row in rows:
        if halves[row] == 0:
            first |= {_word(digests, row)}
        else:
            second |= {_word(digests, row)}
    return first, second


def _check_rows(real_side: _Side, real: _Real, twin_side: _Side) -> Check:
    """C1: twin rows equal to a real row, against each half's rows equal to the other's.

    A ROW THAT IS AN ENTRY OF A LIST (lane CHECK, plan P4-D684). A twin draws
    its codes from the real table's own list; a second real sample brings
    codes the first has not. So of a table whose row is a code and its name
    every twin row equals a real one and only the fresh rows whose code the
    other half holds do, and a twin that copies nobody failed. Where the
    rows repeat, the rows OPEN to a half are read (`_open_values`: every
    value of them one that half holds, in a column the person released or
    held by more than `RARE_HOLDERS_MOST` people): where half of the fresh
    rows or more are open and `ENTRY_SHARE` of those equal a row of the
    other half, an equal row says nothing of anybody: "not measured".
    Elsewhere the allowance is widened by what the twin's larger share of
    open rows makes by itself: that share over the fresh one, times how
    often an open fresh row equals a row (read at its lower side). Either
    way the rows that are NOT open are judged by themselves too: a copied
    row with a value few people share in a column nobody released is open to
    no half, widens nothing and is hidden by none of the others. No table of
    measurements repeats its rows, so its rule is the one before.
    """
    if all(column.kind == KIND_IDENTIFIER for column in real.plan.columns):
        return Check("C1", "exact row copy", False, True, ("Every column is an identifier, which C4 reads.",))
    every = list(range(real_side.rows))
    first, second = _halves_sets(real_side.row_digest, real.halves, every)
    tally = _Tally()
    opened = bool(real_side.open_to and twin_side.open_to)
    # ...of either half: the fresh and the twin rows open to it, and those of them equal to a row of it.
    fresh_open, fresh_equal, twin_open, twin_equal = [0, 0], [0, 0], [0, 0], [0, 0]
    matched: "dict[int, int]" = {}
    apart: "dict[int, int]" = {}
    read: "dict[int, int]" = {}
    for row in every:
        digest = _word(real_side.row_digest, row)
        hit = digest in (second if real.halves[row] == 0 else first)
        if real.halves[row] == 0:
            tally.first_total += 1
            tally.first_in_second += 1 if hit else 0
        else:
            tally.second_total += 1
            tally.second_in_first += 1 if hit else 0
        if opened and real_side.open_to[1 - real.halves[row]][row]:
            fresh_open[1 - real.halves[row]] += 1
            fresh_equal[1 - real.halves[row]] += 1 if hit else 0
        elif opened and hit:
            _count_in(apart, real_side.unit[row], 1)
        _count_in(read, real_side.unit[row], 1)
        _count_in(matched, real_side.unit[row], 1 if hit else 0)
    tally.design = _design_effect(matched, read)
    either = 0
    both_open = 0
    at = 0
    for digest in _words_listed(twin_side.row_digest):
        tally.twin_total += 1
        inside_first = digest in first
        inside_second = digest in second
        tally.twin_in_first += 1 if inside_first else 0
        tally.twin_in_second += 1 if inside_second else 0
        tally.twin_in_both += 1 if inside_first and inside_second else 0
        either += 1 if inside_first or inside_second else 0
        if opened:
            for half, inside in ((0, inside_first), (1, inside_second)):
                twin_open[half] += twin_side.open_to[half][at]
                twin_equal[half] += 1 if inside and twin_side.open_to[half][at] else 0
            both_open += 1 if inside_first and inside_second and (twin_side.open_to[0][at] or twin_side.open_to[1][at]) else 0
        at += 1
    head = f"{either} of {twin_side.rows} twin rows equal a real row on every column but the identifiers."
    fresh = tally.first_total + tally.second_total
    shut = dataclasses.replace(
        tally, twin_in_first=tally.twin_in_first - twin_equal[0], twin_in_second=tally.twin_in_second - twin_equal[1],
        twin_in_both=tally.twin_in_both - both_open, first_in_second=tally.first_in_second - fresh_equal[1],
        second_in_first=tally.second_in_first - fresh_equal[0], design=_design_effect(apart, read),
    )
    held, said_apart = _rate_check("rows", "an equal row holding a value few people share", shut, False)
    if opened and not held:
        return Check("C1", "exact row copy", True, False, tuple([head] + list(said_apart)))
    if 2 * sum(fresh_open) >= fresh and sum(fresh_equal) * 1000 >= ENTRY_SHARE * max(sum(fresh_open), 1):
        said = (f"Not measured: a row of this table is an entry of a list, as a code and its name are. "
                f"{sum(fresh_equal)} of the {sum(fresh_open)} fresh rows made of values the other half holds are whole "
                "rows of it, so an equal row says nothing of anybody.")
        return Check("C1", "exact row copy", False, True, (head, said))
    more = _open_rows_more(tally, fresh_open, fresh_equal, twin_open)
    passed, lines = _rate_check("rows", "an equal row", tally, real.chance_free, more)
    rule = (
        "A column of numbers is written with more than two decimals: no allowance beyond chance."
        if real.chance_free
        else "Allowance: 1 row in 10,000 and three standard errors over chance."
    )
    said_more = [f"The allowance holds {_ten_thousandths(more)} per 10,000 for the twin's larger share of rows made of "
                 "values every half holds."] if more > 0.0 else []
    return Check("C1", "exact row copy", True, passed, tuple([head] + list(lines) + said_more + [rule]))


def _open_rows_more(
    tally: _Tally, fresh_open: "list[int]", fresh_equal: "list[int]", twin_open: "list[int]"
) -> float:
    """What a twin's larger share of open rows adds to C1's allowance (`_check_rows`): over the halves, that share past the fresh one times how often an open fresh row equals a row, `NOISE_ERRORS` standard errors under what was read."""
    more = 0.0
    for half, total in ((0, tally.second_total), (1, tally.first_total)):
        if not fresh_open[half] or not tally.twin_total:
            continue
        equal = fresh_equal[half] / fresh_open[half]
        low = equal - NOISE_ERRORS * math.sqrt(equal * (1.0 - equal) * tally.design / fresh_open[half])
        larger = twin_open[half] / tally.twin_total - fresh_open[half] / total
        more += max(low, 0.0) * max(larger, 0.0)
    return more


def _patients(side: _Side, words: "list[int] | bytearray", present: bytearray) -> "dict[int, int]":
    """Each person of at least `PATIENT_ROWS_LEAST` rows with a present value: the digest of their rows' digests taken as a set.

    A SET, its repeats read once (the batch 4w Codex review, item 6): a
    twin person holding a real person's whole history twice, or with
    some visits repeated, holds the same set as the real person; the
    sorted list read before kept the repeats, and C3 counted no copy.
    """
    rows_of: "dict[int, list[int]]" = {}
    shown: "set[int]" = set()
    digests = _words_listed(words)
    for row in range(side.rows):
        unit = side.unit[row]
        if unit in rows_of:
            rows_of[unit] += [digests[row]]
        else:
            rows_of[unit] = [digests[row]]
        if present[row]:
            shown |= {unit}
    return {
        unit: hash(tuple(sorted(set(rows_of[unit]))))
        for unit in rows_of
        if len(rows_of[unit]) >= PATIENT_ROWS_LEAST and unit in shown
    }


def _patient_tally(real_side: _Side, real: _Real, twin_side: _Side, readings: bool) -> "tuple[_Tally, list[set[int]]]":
    """C3's counts on readings or on dates: twin patients equal to a patient of each half, and each half's against the other; and the sets of each half's patients."""
    real_digests = real_side.reading_digest if readings else real_side.date_digest
    real_present = real_side.reading_present if readings else real_side.date_present
    twin_digests = twin_side.reading_digest if readings else twin_side.date_digest
    twin_present = twin_side.reading_present if readings else twin_side.date_present
    real_patients = _patients(real_side, real_digests, real_present)
    half_of_unit: "dict[int, int]" = {}
    for row in range(real_side.rows):
        half_of_unit[real_side.unit[row]] = real.halves[row]
    sets: "list[set[int]]" = [set(), set()]
    for unit in real_patients:
        sets[half_of_unit[unit]] |= {real_patients[unit]}
    tally = _Tally()
    for unit in real_patients:
        signature = real_patients[unit]
        if half_of_unit[unit] == 0:
            tally.first_total += 1
            tally.first_in_second += 1 if signature in sets[1] else 0
        else:
            tally.second_total += 1
            tally.second_in_first += 1 if signature in sets[0] else 0
    twin_patients = _patients(twin_side, twin_digests, twin_present)
    for unit in twin_patients:
        signature = twin_patients[unit]
        tally.twin_total += 1
        tally.twin_in_first += 1 if signature in sets[0] else 0
        tally.twin_in_second += 1 if signature in sets[1] else 0
    return tally, sets


def _dealt_again(real_side: _Side, readings: bool, sets: "list[set[int]]", seed: int) -> "tuple[int, int]":
    """C3'S CHANCE YARDSTICK AT THE TWIN'S OWN SIZE (release 37, lane PRIVACY): the rows of the real patients C3 reads (`PATIENT_ROWS_LEAST` rows or more, a value present) dealt again among them at random -- a fixed mix of the seed (`_mix`), `SHUFFLE_ROUNDS` rounds -- each pseudo-patient keeping a real patient's number of rows; returns how many of the pseudo-patients' sets are a real patient's of each half (summed, as the twin's are) and how many pseudo-patients were dealt.

    A pseudo-patient is no person: its rows are the real table's, one
    person's history broken up, so a set it holds that a real patient
    holds is one CHANCE makes from the values the table holds. Where the
    values are few and coarse -- five saturations of a common range -- it
    makes some; where a history is a long list of exact values or dates,
    none. The halves alone, each half the table against the other, see
    too few pairs to tell the two apart.
    """
    digests = _words_listed(real_side.reading_digest if readings else real_side.date_digest)
    present = real_side.reading_present if readings else real_side.date_present
    rows_of: "dict[int, list[int]]" = {}
    shown: "set[int]" = set()
    for row in range(real_side.rows):
        unit = real_side.unit[row]
        if unit in rows_of:
            rows_of[unit] += [row]
        else:
            rows_of[unit] = [row]
        if present[row]:
            shown |= {unit}
    units = [unit for unit in sorted(rows_of) if len(rows_of[unit]) >= PATIENT_ROWS_LEAST and unit in shown]
    pool = [digests[row] for unit in units for row in rows_of[unit]]
    matched = 0
    dealt = 0
    for round_ in range(SHUFFLE_ROUNDS):
        # ...dealt by a Fisher-Yates walk whose draws are a fixed mix of the seed and the round.
        salt = _mix(seed * SHUFFLE_ROUNDS + round_ + _SHUFFLE_SALT)
        for place in range(len(pool) - 1, 0, -1):
            other = _mix(salt + place) % (place + 1)
            pool[place], pool[other] = pool[other], pool[place]
        at = 0
        for unit in units:
            size = len(rows_of[unit])
            signature = hash(tuple(sorted(set(pool[at:at + size]))))
            at += size
            dealt += 1
            matched += (1 if signature in sets[0] else 0) + (1 if signature in sets[1] else 0)
    return matched, dealt


def _chance_count_at_most(expected: float) -> int:
    """The most matches a count with this expectation reaches by chance: the least whole number a Poisson count of that mean passes with a probability no greater than `_CHANCE_TAIL`, the one-sided tail past `NOISE_ERRORS` standard errors -- its terms summed in turn and read against their whole sum (no exponential function), or, past a mean of `_CHANCE_POISSON_MOST`, the normal law's `NOISE_ERRORS` standard errors over the mean. Raises nothing."""
    if expected > _CHANCE_POISSON_MOST:
        return int(expected + NOISE_ERRORS * math.sqrt(expected)) + 1
    terms = [1.0]
    while len(terms) < _CHANCE_TERMS_MOST and (len(terms) <= expected or terms[-1] > terms[0] * 1e-18):
        terms += [terms[-1] * expected / len(terms)]
    whole = math.fsum(terms)
    below = 0.0
    for count in range(len(terms)):
        below = below + terms[count]
        if 1.0 - below / whole <= _CHANCE_TAIL:
            return count
    return len(terms)


def _patient_rate_check(
    holding: str, tally: _Tally, chance: "tuple[int, int]", noun: str = "patients"
) -> "tuple[bool, tuple[str, ...]]":
    """C3's rule: the STRICT allowance of the fresh halves (`_allowed_rate`), or, where it is wider and the real table's own rows dealt again among its patients (`_dealt_again`) met a real patient's set at all, the most matches a twin of its size reaches by chance at that yardstick's rate read one match high (its count plus one over the pseudo-patients dealt: a rate read from a few matches is read at its upper side; `_chance_count_at_most`); its two lines. Where the dealt rows met no real patient's set, the halves' strict allowance stands: no chance copy was seen, so none is allowed."""
    twin, fresh, allowed = _allowed_rate(tally, True)
    matched, dealt = chance
    shuffled = matched / dealt if dealt else 0.0
    if matched and dealt and tally.twin_total:
        expected = (matched + 1) / dealt * tally.twin_total
        allowed = max(allowed, _chance_count_at_most(expected) / tally.twin_total)
    lines = (
        _matches_said(noun, holding, tally, twin),
        f"A fresh half of the real table against the other: {_ten_thousandths(fresh)} per 10,000; the real "
        f"table's own rows dealt again among its patients: {_ten_thousandths(shuffled)} per 10,000; allowed up to "
        f"{_ten_thousandths(allowed)} per 10,000.",
    )
    return twin <= allowed, lines


def _lists(units: "list[int]", items: "list[int]") -> "dict[int, tuple[int, int]]":
    """Each patient's, or stay's, whole list of `LIST_ITEMS_LEAST` different items or more: how many items it holds and the digest of them taken as a set. An item of 0 is no value (`_items_held`)."""
    held: "dict[int, set[int]]" = {}
    for unit, item in zip(units, items):
        if unit >= 0 and item:
            if unit in held:
                held[unit] |= {item}
            else:
                held[unit] = {item}
    return {
        unit: (len(held[unit]), hash(tuple(sorted(held[unit])))) for unit in held if len(held[unit]) >= LIST_ITEMS_LEAST
    }


def _people_listed(held: "dict[int, tuple[int, int]]", units: "list[int]", people: "list[int]") -> "dict[int, int]":
    """Whose each list of `_lists` is."""
    person: "dict[int, int]" = {}
    for row in range(len(units)):
        if units[row] in held:
            person[units[row]] = people[row]
    return person


def _who_holds(held: "dict[int, tuple[int, int]]", person: "dict[int, int]") -> "tuple[dict[int, set[int]], dict[int, int]]":
    """Of each different list of `_lists`: the people who hold it, counted no further than one past `RARE_HOLDERS_MOST`, and how many patients, or stays, do."""
    holders: "dict[int, set[int]]" = {}
    block: "dict[int, int]" = {}
    for unit in held:
        signature = held[unit][1]
        if signature not in holders:
            holders[signature] = set()
        if len(holders[signature]) <= RARE_HOLDERS_MOST:
            holders[signature] |= {person[unit]}
        _count_in(block, signature, 1)
    return holders, block


def _doublings(share: float) -> float:
    """How surprising a value is that this share of people hold, in doublings, to a tenth of one: 1 for one person in two, 10 for one in a thousand."""
    part, whole = math.frexp(share)
    return 2.0 - 2.0 * part - whole


def _halvings(steps: float) -> float:
    """One halved so many times: the share `_doublings` reads as so many."""
    whole = int(steps)
    return math.ldexp(1.0 - (steps - whole) / 2.0, -whole)


def _lists_that_count(
    steps: "tuple[list[int], list[int], list[int]]", own: "dict[int, set[int]]", held_by: "dict[int, int]",
    person: "dict[int, int]", asked: "set[int]", numbers: "dict[int, float]",
) -> "set[int]":
    """Of the patients or stays ``asked``, those whose list says no more than how many rows they have, or where these begin: two people of one first row and as many rows hold one list (`_lists_of_one`).

    A COLUMN COUNTS, AND THE LIST DOES, each read by itself (the reading of
    area E of 0.1.1, item 1): where 999 patients held the codes 1 to 5 in
    turn, the twenty codes one patient alone held were freed with theirs.
    From one on: half of the lists or more are the commonest values of all
    down to some place, and so is this one, no more than two values longer
    than another person's. From wherever it begins, as the hours of a stay
    are: `COUNTED_NEXT` of the values are followed on the person's rows by
    the one that mostly follows them, and every one of this list's is, as on
    another person's rows. THE LONGEST STAY goes on where no other does, and
    a twin's may be as long: numbers a step apart from end to end (``numbers``,
    by item), that begin as another person's do, count too. ``steps``, for
    each value a list has not yet: whose it is, the value on the row before,
    and the value.
    """
    evenly = {unit for unit in asked if _evenly_spaced([numbers[item] for item in own[unit] if item in numbers], len(own[unit]))}
    commonest = sorted((-held_by[item], item) for item in held_by)
    place = {commonest[at][1]: at for at in range(len(commonest))}
    longest: "dict[int, int]" = {}
    nested: "set[int]" = set()
    for unit in own:
        if max(place[item] for item in own[unit]) < len(own[unit]):
            nested |= {unit}
            longest[person[unit]] = max(longest[person[unit]] if person[unit] in longest else 0, len(own[unit]))
    if 2 * len(nested) < len(own):
        nested = set()
    ordered = sorted(longest[one] for one in longest)[-2:]
    counting: "set[int]" = set()
    for unit in nested & asked:
        others = ordered[:1] if longest[person[unit]] == ordered[-1] else ordered
        if unit in evenly or (len(ordered) == 2 and others[-1] >= len(own[unit]) - (LIST_ITEMS_LEAST - 1)):
            counting |= {unit}
    usual: "dict[int, int]" = {}
    votes: "dict[int, int]" = {}
    for before, item in zip(steps[1], steps[2]):
        # ...the value that follows on most of the rows, found by a running vote.
        if before not in votes or votes[before] == 0:
            usual[before] = item
            votes[before] = 1
        else:
            votes[before] += 1 if usual[before] == item else -1
    maker: "dict[int, int]" = {}
    twice: "set[int]" = set()
    foretold = -len(usual)
    for unit, before, item in zip(*steps):
        if usual[before] == item:
            foretold += 1
            if before not in maker:
                maker[before] = person[unit]
            elif maker[before] != person[unit]:
                twice |= {before}
    followed = len(steps[0]) - len(usual)
    if followed < 4 * len(usual) or not foretold * 1000 >= COUNTED_NEXT * followed > 0:
        return counting
    broken: "set[int]" = set()
    begun: "set[int]" = set()
    for unit, before, item in zip(*steps):
        if unit in asked:
            if (usual[before] != item or before not in twice) and not (unit in evenly and unit in begun):
                broken |= {unit}
            begun |= {unit}
    return counting | (asked - broken)


def _evenly_spaced(values: "list[float]", wanted: int) -> bool:
    """Whether these are as many numbers as ``wanted``, each as far from the next as the first two are."""
    ordered = sorted(values)
    if len(ordered) != wanted or wanted < 2:
        return False
    step = ordered[1] - ordered[0]
    return all(abs(ordered[at + 1] - ordered[at] - step) <= 1e-9 * abs(step) for at in range(wanted - 1))


def _lists_of_one(
    units: "list[int]", items: "list[int]", held: "dict[int, tuple[int, int]]", person: "dict[int, int]",
    holders: "dict[int, set[int]]", sought: "set[int]", numbers: "dict[int, float]",
) -> "set[int]":
    """Of the real lists ``sought`` (their digests, `_lists`), those no other person would come to by chance (lane CHECK, plan P4-D687).

    WHAT CHANCE MAKES is read from the other people's own lists. Each is a
    beginning: every value it lacks is written in at the share of people who
    hold that value, every value it has too many left out one time in two;
    and one beginning is empty. The usual diagnoses of an operation, or its
    medicines, are a step or two from many such beginnings; a person's own
    history is many rare steps from all of them. A list is one person's own
    where, over all the lists one person holds, fewer than `LIST_CHANCE`
    like it would be met so. MEASURED on thirteen public and invented
    tables, every column, twenty second samples each of the same people: of
    some 5,700 lists chance made in two people the median is met a thousand
    times over; no more than one second sample in twenty held a list read
    as one person's own, but on one table (seven), whose pairs of people
    with one long list stand in the source itself. Of real people's own
    lists of diagnoses, billing codes and readings nearly all lie under it.

    ``held``: each patient's or stay's list; ``person``: whose it is;
    ``holders``: the people who hold each. At most `LISTS_ASKED_MOST` lists
    are asked, the most improbable first. None is that only counts a person's
    rows (`_lists_that_count`). Passes over the rows made only where a twin
    holds a list one real person holds.
    """
    source = {held[unit][1]: unit for unit in held if held[unit][1] in sought}
    own: "dict[int, set[int]]" = {}
    held_by: "dict[int, int]" = {}
    last: "dict[int, int]" = {}
    whose: "list[int]" = []
    before: "list[int]" = []
    new: "list[int]" = []
    for unit, item in zip(units, items):
        if unit in held and item:
            if unit not in own:
                own[unit] = set()
            if item not in own[unit]:
                own[unit] |= {item}
                _count_in(held_by, item, 1)
                if unit in last:
                    whose += [unit]
                    before += [last[unit]]
                    new += [item]
            last[unit] = item
    counting = _lists_that_count((whose, before, new), own, held_by, person, {source[said] for said in source}, numbers)
    source = {said: source[said] for said in source if source[said] not in counting}
    if not source:
        return set()
    step = {item: _doublings(held_by[item] / len(own)) for item in held_by}
    whole = {said: math.fsum(step[item] for item in own[source[said]]) for said in source}
    asked = {said for _whole, said in sorted((-whole[said], said) for said in source)[:LISTS_ASKED_MOST]}
    most = LIST_CHANCE / max(1, sum(1 for said in holders if len(holders[said]) == 1))
    chance = {said: len(own) * _halvings(whole[said]) for said in asked}
    beside: "dict[int, set[int]]" = {}
    for said in asked:
        for item in own[source[said]]:
            beside[item] = beside[item] | {said} if item in beside else {said}
    for unit in held:
        shared: "dict[int, float]" = {}
        for item in own[unit]:
            for said in beside[item] if item in beside else ():
                # ...the step no longer needed, and the half no longer paid for an item too many.
                shared[said] = (shared[said] if said in shared else 0.0) + step[item] + 1.0
        for said in shared:
            if person[unit] not in holders[said]:
                chance[said] += _halvings(whole[said] + held[unit][0] - shared[said])
                if chance[said] >= most:
                    for item in own[source[said]]:
                        beside[item] -= {said}
    return {said for said in asked if chance[said] < most}


def _check_lists(
    noun: str, name: str, real: "tuple[list[int], list[int], list[int]]", twin: "tuple[list[int], list[int], list[int]]",
    numbers: "dict[int, float]",
) -> "tuple[bool, tuple[str, ...]]":
    """C3's whole lists (lane CHECK, plan P4-D687): twin patients, or stays (``noun``), whose list of different values of the column ``name`` is a real one's; whether they pass, and the lines (none where no list is long enough on either side).

    C3 read each row's numbers together and its dates together, so a table
    of codes -- a patient, a stay, a diagnosis and its name -- had no check
    that asked whether a patient's whole list was copied, and neither had
    one column of readings beside another drawn anew. ``real`` is each real
    row's patient or stay, its item and its person; ``twin`` each twin row's.
    A list more than `RARE_HOLDERS_MOST` people hold is a routine and copies
    nobody.

    THE YARDSTICK is how many real patients' lists another real person holds
    too: all the pairs of the real table, which one split of it in halves
    meets or misses by luck. Lists of `LIST_ITEMS_SHORT` items or fewer are
    read apart from the longer, each with one in `MARGIN_ROWS` more and
    `NOISE_ERRORS` standard errors, the people who share a list counted as one
    block, one pair more than were seen. A TWIN MAY FALL MORE OFTEN ON LISTS
    FEW REAL PEOPLE HOLD and copy nobody: of an eye chart's dozen lines a real
    patient reads neighbouring ones, the twin's jump a line. So how many of
    its own patients share such a list with another of them is a yardstick
    too, and the larger holds: a copied list, one twin patient's, moves
    neither. AND NO TWIN MAY HOLD a list that is
    one real person's own (`_lists_of_one`), but as many as chance makes where
    two real people share such a one.
    """
    units, items, people = real
    held = _lists(units, items)
    person = _people_listed(held, units, people)
    holders, block = _who_holds(held, person)
    made = _lists(twin[0], twin[1])
    owners, blocks = _who_holds(made, _people_listed(made, twin[0], twin[2]))
    if not held or not made:
        return True, ()
    shared = {signature for signature in holders if 2 <= len(holders[signature]) <= RARE_HOLDERS_MOST}
    again = {signature for signature in owners if len(owners[signature]) > 1
             and not (signature in holders and len(holders[signature]) > RARE_HOLDERS_MOST)}
    met = [made[unit] for unit in made if made[unit][1] in holders and len(holders[made[unit][1]]) <= RARE_HOLDERS_MOST]
    passed = True
    lines: "list[str]" = []
    for long_ in (False, True):
        mine = [held[unit][1] for unit in held if (held[unit][0] > LIST_ITEMS_SHORT) == long_]
        theirs = [made[unit][1] for unit in made if (made[unit][0] > LIST_ITEMS_SHORT) == long_]
        if not mine or not theirs:
            continue
        noise = 1 / len(theirs) + 1 / len(mine)
        allowed = 0.0
        fresh: "list[int]" = []
        for lists, counted, whose in ((shared & set(mine), block, mine), (again & set(theirs), blocks, theirs)):
            fresh += [sum(counted[signature] for signature in lists)]
            spread = (4 + sum(counted[signature] * counted[signature] for signature in lists)) / len(whose)
            allowed = max(allowed, fresh[-1] / len(whose) + 1.0 / MARGIN_ROWS + NOISE_ERRORS * math.sqrt(spread * noise))
        equal = sum(1 for size, _signature in met if (size > LIST_ITEMS_SHORT) == long_)
        passed = passed and equal / len(theirs) <= allowed
        size_said = f"more than {LIST_ITEMS_SHORT}" if long_ else f"{LIST_ITEMS_LEAST} to {LIST_ITEMS_SHORT}"
        lines += [
            f"On whole lists of {size_said} different values of {name}: {equal} of the twin's {len(theirs)} {noun} hold a "
            f"real one's ({_ten_thousandths(equal / len(theirs))} per 10,000); {fresh[0]} of the real table's {len(mine)} "
            f"hold another person's ({_ten_thousandths(fresh[0] / len(mine))} per 10,000), and {fresh[1]} of the twin's "
            f"another of its own ({_ten_thousandths(fresh[1] / len(theirs))} per 10,000); allowed up to "
            f"{_ten_thousandths(allowed)} per 10,000."
        ]
    single = {signature for _size, signature in met if len(holders[signature]) == 1}
    alone = _lists_of_one(units, items, held, person, holders, single, numbers) if single else set()
    copied = sum(1 for _size, signature in met if signature in alone)
    most = 0
    if copied:
        both = {signature for signature in shared if len(holders[signature]) == 2}
        pairs = len(_lists_of_one(units, items, held, person, holders, both, numbers)) if both else 0
        most = _chance_count_at_most(2.0 * (pairs + 1) * len(made) / len(held)) if pairs else 0
    lines += [
        f"On whole lists of {LIST_ITEMS_LEAST} different values of {name} or more: {copied} of the twin's {noun} hold a list "
        f"that is one real person's own, which no other person would come to by chance; allowed up to {most}."
    ]
    if passed and copied <= most:
        return True, (
            f"On whole lists of {name}: {len(met)} of the twin's {len(made)} {noun} hold a real one's, and "
            f"{sum(block[signature] for signature in shared)} of the real table's {len(held)} another person's; no more "
            "than chance makes.",
        )
    return False, tuple(lines)


def _check_patients(real_side: _Side, real: _Real, twin_side: _Side, seed: int = DEFAULT_SEED) -> Check:
    """C3: twin patients holding a real patient's readings, or dates, against each half's patients against the other's, and against the real table's own rows dealt again among its patients (`_dealt_again`, release 37); and twin patients, and stays, holding a real one's whole list of values of one column, each column that changes within a person by itself (`_check_lists`)."""
    if real.plan.person < 0:
        return Check("C3", "patient copy", False, True, ("No person column: the rows are the people, and C1 and C2 read them.",))
    lines: "list[str]" = []
    passed = True
    measured = False
    numbers = [column for column in real.plan.columns if column.kind == KIND_NUMBER]
    for readings, what in ((True, "readings"), (False, "dates")):
        if readings and real.items_at and numbers and all(column.coded for column in numbers):
            # ...`250.01` answered a code is a diagnosis: such a table holds no reading, and its whole lists are read below.
            lines += ["On readings: every column of numbers was answered a code; read as whole lists below."]
            continue
        tally, sets = _patient_tally(real_side, real, twin_side, readings)
        if tally.first_total == 0 or tally.second_total == 0 or tally.twin_total == 0:
            lines += [f"On {what}: no patient of {PATIENT_ROWS_LEAST} rows or more holds any; not measured."]
            continue
        measured = True
        one, said = _patient_rate_check(f"a patient holding the same {what}", tally,
                                        _dealt_again(real_side, readings, sets, seed))
        passed = passed and one
        lines += [f"On {what}: {line}" for line in said]
    if measured:
        lines += ["Allowance: what chance gives, read on the real table's own rows dealt again among its patients "
                  "and on its halves; none where neither meets a real patient's set."]
    keyed = [("patients", real_side.unit, twin_side.unit)]
    for at in range(len(real.stays_at)):
        stay = real.plan.columns[real.stays_at[at]].name
        keyed += [(f"stays ({stay})", real_side.stays[at], twin_side.stays[at])]
    for at in range(len(real.items_at)):
        items = _items_listed(real_side.items[at])
        made = _items_listed(twin_side.items[at])
        for noun, mine, theirs in keyed:
            one, listed = _check_lists(
                noun, real.plan.columns[real.items_at[at]].name, (mine, items, real_side.unit), (theirs, made, twin_side.unit),
                real.item_numbers[real.items_at[at]] if real.items_at[at] in real.item_numbers else {},
            )
            passed = passed and one
            measured = measured or bool(listed)
            lines += list(listed)
    return Check("C3", "patient copy", measured, passed, tuple(lines))


def _dated_allowed(moved: int) -> int:
    """The most texts with a date a twin may share with the real table by chance (`_dated_met`): none where no moved one met a real text, else what chance reaches at their average read one match high, as C3 reads its own (`_chance_count_at_most`)."""
    return _chance_count_at_most((moved + 1) / (2 * TEXT_WEEKS_MOVED)) if moved else 0


def _moved_check(tally: _Tally, moved: "list[_Tally]") -> "tuple[bool, tuple[str, ...]]":
    """Whether a date column passes against its fresh halves read nine times (`_dates_moved`), and the line that says so.

    The rule of one split (`_allowed_rate`), its fresh rate, its spread and
    its design effect each the mean of the nine readings; the fresh halves'
    own part of the spread falls with them, counted twice, as two people who
    meet are counted from both sides. MEASURED on nine invented tables of
    40,000 rows, twenty perfect twins each: refused at one split 41 times in
    180, on two of the tables nearly always; with this second look once. Of
    twins with one date of death in five copied from real patients 168 in 180
    are refused, as many as at one split; of three in ten, every one.
    """
    twin = (tally.twin_in_first + tally.twin_in_second) / tally.twin_total
    fresh = 0.0
    spread = 0.0
    design = 0.0
    for one in moved:
        read = dataclasses.replace(
            one, twin_total=tally.twin_total, twin_in_first=tally.twin_in_first, twin_in_second=tally.twin_in_second,
            twin_in_both=tally.twin_in_both,
        )
        of_the_twin, of_the_first, of_the_second = _chance_spread(read)
        fresh += (one.first_in_second / one.first_total + one.second_in_first / one.second_total) / len(moved)
        spread += (of_the_twin + 2.0 * (of_the_first + of_the_second) / len(moved)) / len(moved)
        design += one.design / len(moved)
    allowed = fresh + 1.0 / MARGIN_ROWS + NOISE_ERRORS * math.sqrt(spread * design)
    line = (
        f"One split rests on few people's dates, so the fresh halves are read {len(moved)} times, their own dates moved by "
        f"up to {WEEKS_MOVED} weeks: {_ten_thousandths(fresh)} per 10,000 on average; allowed up to "
        f"{_ten_thousandths(allowed)} per 10,000."
    )
    return twin <= allowed, (line,)


def _met_by_chance(changed: int, ways: int) -> int:
    """The most names or numbers of another column a twin's column may hold by chance (`_met_elsewhere`): none where none was met with its last letter or figure changed, else what chance reaches at their average over the ``ways``, read one match high."""
    return _chance_count_at_most((changed + 1) / ways) if changed else 0


def _place_said(column: ColumnPlan) -> str:
    """How a line of C4 names the column a name, a number or a text of a person was met in."""
    if _among(column):
        return f"Column {column.name}, the texts among its {_among(column)}"
    return f"{'Identifier' if column.kind == KIND_IDENTIFIER else 'Text'} column {column.name}"


def _noted(real: _Real, twin: _Twin) -> "tuple[str, ...]":
    """The columns of numbers, dates, times or labels in which C4 refuses a text of a few real people, or another column's name or number beyond chance (plan P4-D741)."""
    places = set(twin.notes) | {
        at for at in twin.contacts if _among(real.plan.columns[at]) or real.plan.columns[at].kind in (KIND_NUMBER, KIND_DATE, KIND_LABEL)
    }
    for at in twin.elsewhere:
        named, numbered, moved, _renamed = twin.elsewhere[at]
        column = real.plan.columns[at]
        if (_among(column) or column.kind in (KIND_NUMBER, KIND_DATE, KIND_LABEL)) and (named or len(numbered) > _met_by_chance(moved, 9)):
            places |= {at}
    return tuple(real.plan.columns[at].name for at in sorted(places))


def _in_doubt(real: _Real, twin: _Twin, settled: "frozenset[str]") -> "list[int]":
    """The places of the columns C4 fails that a second look at the real table may say more of (`_look_again`): a date column whose twin passes no single split's allowance, and a column nobody answered about (``settled``: the ones somebody did) that is an identifier or a text by its cells alone."""
    counted = {name for name, equal in twin.identifiers + twin.details + twin.elements if equal}
    dates = [tally for _name, tally in twin.dates]
    doubted: "list[int]" = []
    for at in range(len(real.plan.columns)):
        column = real.plan.columns[at]
        if column.kind == KIND_DATE:
            mine, _fresh, allowed = _allowed_rate(dates[0], False)
            dates = dates[1:]
            doubted += [at] if mine > allowed else []
        elif (column.name in counted and column.name not in settled and at != real.plan.person
                and not named_as_an_identifier(column.name)):
            doubted += [at]
    return doubted


def _look_again(table: reading.Table, real: _Real, units: "list[int]", places: "list[int]") -> "tuple[str, ...]":
    """The real table's columns at ``places`` (`_in_doubt`) read once more, so a twin that passes costs nothing more: a date column's fresh halves nine times (`_dates_moved`, kept in ``real``); returned, the names of the others whose values read as names of things (`_released_kind`) and hold nothing else of a person: the ones an answer would free, and no column of remarks (`_things_held`)."""
    unanswered: "list[str]" = []
    for at in places:
        column = real.plan.columns[at]
        cells = reading.column_values(table, at)
        if column.kind == KIND_DATE:
            real.date_moved[at] = _dates_moved(_read_cells(column, cells, False), units, real.halves)
            continue
        present = [cell for cell in cells if not parsing.is_missing_text(cell)]
        asked = _released_kind(ColumnPlan(column.name), present, cells, units if real.plan.person >= 0 else None)
        if asked is not None and asked.things:
            held = _things_held(asked, cells, _read_cells(asked, cells, False), units)
            if held.named and not (held.rare or held.sought or held.days or held.dated):
                unanswered += [column.name]
    return tuple(unanswered)


def _check_identifiers(real: _Real, twin: _Twin) -> Check:
    """C4: identifier cells, text cells holding a person's details and ages past the top code (none allowed), and rare real dates (a rate rule each)."""
    lines: "list[str]" = []
    passed = True
    measured = False
    for name, equal in twin.identifiers:
        measured = True
        passed = passed and equal == 0
        lines += [f"Identifier column {name}: {equal} twin cells equal a real one."]
    for name, kept in twin.placeholders:
        # ...apart, and judged by no bound: a placeholder more than `RARE_HOLDERS_MOST` people share names nobody.
        lines += [f"Identifier column {name}: {kept} twin cells hold a placeholder (a minus sign and at most "
                  f"{PLACEHOLDER_FIGURES} figures) that more than {RARE_HOLDERS_MOST} people share in the real "
                  f"column; it names no person and is not counted above."]
    for name, equal in twin.details:
        measured = True
        passed = passed and equal == 0
        lines += [f"Text column {name}: {equal} twin cells equal a real cell holding a person's details."]
    for name, met in twin.elements:
        # ...and the names and numbers of those real cells, in whatever
        # words the twin's cells put them (`elements`; none allowed).
        passed = passed and met == 0
        lines += [
            f"Text column {name}: {met} twin cells hold a name or a number of a real cell holding a person's details."
        ]
    for at in sorted(twin.notes):
        measured = True
        passed = False
        copied, retold = twin.notes[at]
        lines += [
            f"{_place_said(real.plan.columns[at])}: {copied} twin cells hold a text that 1 to {RARE_HOLDERS_MOST} real people "
            f"have, and {retold} a name or a number out of one; none is allowed."
        ]
    for at in sorted(twin.contacts):
        measured = True
        passed = False
        lines += [
            f"{_place_said(real.plan.columns[at])}: {twin.contacts[at]} twin cells hold an e-mail address, a web address or a social "
            f"security number that 1 to {RARE_HOLDERS_MOST} real people have; none is allowed."
        ]
    for at in sorted(twin.elsewhere):
        named, numbered, moved, renamed = twin.elsewhere[at]
        what = _place_said(real.plan.columns[at])
        if named:
            allowed = _met_by_chance(renamed, 25)
            passed = passed and len(named) <= allowed
            lines += [
                f"{what}: {sum(named[digest] for digest in named)} twin cells hold a person's whole name that "
                "stands in another column of the real table; " + (
                    f"{len(named)} different ones, and with the last letter changed {renamed / 25:.2f} do on average, by "
                    f"chance; allowed up to {allowed}." if renamed else "none is allowed.")
            ]
        if numbered:
            allowed = _met_by_chance(moved, 9)
            passed = passed and len(numbered) <= allowed
            lines += [
                f"{what}: {len(numbered)} different whole numbers of the twin stand in an identifier column of "
                f"the real table; with their last figure changed {moved / 9:.2f} do on average, by chance; allowed up to "
                f"{allowed}."
            ]
    for name, over in twin.ages:
        measured = True
        passed = passed and over == 0
        lines += [f"Age column {name}: {over} twin cells past {AGE_TOP}."]
    for name, shared, met, moved in twin.dated:
        measured = True
        allowed = _dated_allowed(moved)
        passed = passed and met <= allowed
        lines += [
            f"Text column {name}: {met} twin texts with a date, in words {'many' if shared else 'few'} people share, equal a "
            f"real one 1 to {RARE_HOLDERS_MOST} people hold; with their date moved by 1 to {TEXT_WEEKS_MOVED} weeks, or "
            f"months or years where more do, {moved / (2 * TEXT_WEEKS_MOVED):.2f} do on average, by chance; allowed up to "
            f"{allowed}."
        ]
    places = [at for at in range(len(real.plan.columns)) if real.plan.columns[at].kind == KIND_DATE]
    for at, (name, tally) in zip(places, twin.dates):
        if tally.first_total == 0 or tally.second_total == 0 or tally.twin_total == 0:
            lines += [f"Date column {name}: no present date on one side; not measured."]
            continue
        measured = True
        one, said = _rate_check("cells", "a date 1 to 10 people hold", tally, False)
        if not one and at in real.date_moved:
            one, again = _moved_check(tally, real.date_moved[at])
            said = said + again
        passed = passed and one
        lines += [f"Date column {name}: {line}" for line in said]
        shared_days, met, moved = twin.crowds[at] if at in twin.crowds else (0, 0, 0)
        if met:
            # ...one neighbour in a dozen weeks is no measure of chance: none is allowed there.
            allowed = _chance_count_at_most((moved + 1) / TEXT_WEEKS_MOVED) if moved > 1 else 0
            passed = passed and met <= allowed
            lines += [
                f"Date column {name}: {met} of the {shared_days} days that {CROWDED_PEOPLE} or more of the twin's people "
                f"share are a day 1 to {RARE_HOLDERS_MOST} real people hold, each counted once; moved by 1 to "
                f"{TEXT_WEEKS_MOVED} weeks {moved / TEXT_WEEKS_MOVED:.2f} do on average, by chance; allowed up to {allowed}."
            ]
    if not measured:
        lines += ["No identifier, age, text or date column was read."]
    return Check("C4", "identifiers and dates", measured, passed, tuple(lines))


def _once_a_person(units: "list[int]", digests: "list[int]") -> "tuple[list[int], list[int]]":
    """Every different combination a person holds, once: its person and its digest."""
    seen: "set[int]" = set()
    who: "list[int]" = []
    what: "list[int]" = []
    for unit, digest in zip(units, digests):
        once = hash((unit, digest))
        if once not in seen:
            seen |= {once}
            who += [unit]
            what += [digest]
    return who, what


def _combination_tally(real: "tuple[list[int], list[int]]", twin: "list[int]", seed: int) -> _Tally:
    """C5's counts at the split of the people under ``seed``: ``real``, each combination's person and digest, and ``twin``, each twin one's digest, against the combinations one person of a half holds."""
    counts: "list[dict[int, int]]" = [{}, {}]
    halves = bytearray(_half_of(seed, unit) for unit in real[0])
    for unit, digest, half in zip(real[0], real[1], halves):
        held = counts[half]
        held[digest] = unit if digest not in held or held[digest] == unit else _SEVERAL
    tally = _Tally()
    matched: "dict[int, int]" = {}
    read: "dict[int, int]" = {}
    for unit, digest, half in zip(real[0], real[1], halves):
        other = counts[1 - half]
        hit = digest in other and other[digest] != _SEVERAL
        if half == 0:
            tally.first_total += 1
            tally.first_in_second += 1 if hit else 0
        else:
            tally.second_total += 1
            tally.second_in_first += 1 if hit else 0
        _count_in(read, unit, 1)
        _count_in(matched, unit, 1 if hit else 0)
    # ...a person's combinations meet another's together: so many at once, weighed by how many each person holds.
    tally.block = sum(read[unit] * read[unit] for unit in read) / max(len(real[0]), 1)
    tally.design = _design_effect(matched, read)
    if sum(1 for unit in matched if matched[unit]) <= RARE_HOLDERS_MOST:
        tally.design = max(tally.design, tally.block)
    for digest in twin:
        tally.twin_total += 1
        unique_first = digest in counts[0] and counts[0][digest] != _SEVERAL
        unique_second = digest in counts[1] and counts[1][digest] != _SEVERAL
        tally.twin_in_first += 1 if unique_first else 0
        tally.twin_in_second += 1 if unique_second else 0
        tally.twin_in_both += 1 if unique_first and unique_second else 0
    return tally


def _halves_met(combinations: "tuple[list[int], list[int]]", seed: int) -> float:
    """How often the combinations of a table's people (each its person and its digest) are one person's of the table's other half, the rates of both halves summed, as a fresh rate is (`_allowed_rate`); 0 where a half holds nobody."""
    tally = _combination_tally(combinations, [], seed)
    if tally.first_total == 0 or tally.second_total == 0:
        return 0.0
    return tally.first_in_second / tally.first_total + tally.second_in_first / tally.second_total


def _whole_facts(real_side: _Side, twin_side: _Side) -> "tuple[bool, str]":
    """C5's second count: twin people who hold EVERY fact of one real person, the numbers of many values that stay with a person among them (a weight, a score: `ColumnPlan.fine`), against what chance makes (lane CHECK, plan P4-D686).

    An age, a gender and a ward are another person's by chance in one person
    of fifty, and that hides a few copied ones; with the weight beside them
    they are hardly ever. How many chance makes is read on the real table: its
    pairs of people alike in the columns of few values, times how often two of
    its people agree on the rest, or its pairs alike in both where they are
    more (the rest may follow from the first). MEASURED on a public table of
    1,200 patients: 2.5 expected so, 3 held by either good twin of it.
    """
    real_parts = (_words_listed(real_side.combination), _words_listed(real_side.fine))
    twin_parts = (_words_listed(twin_side.combination), _words_listed(twin_side.fine))
    part = {hash(both): both for both in zip(real_parts[0], real_parts[1])}
    people, whole = _once_a_person(real_side.unit, [hash(both) for both in zip(real_parts[0], real_parts[1])])
    theirs = _once_a_person(twin_side.unit, [hash(both) for both in zip(twin_parts[0], twin_parts[1])])[1]
    holder: "dict[int, int]" = {}
    for unit, digest in zip(people, whole):
        holder[digest] = _SEVERAL if digest in holder else unit
    met = sum(1 for digest in theirs if digest in holder and holder[digest] != _SEVERAL)
    pairs = max(_people_alike(people, [0] * len(people)), 1)
    few = _people_alike(people, [part[digest][0] for digest in whole])
    fine = _people_alike(people, [part[digest][1] for digest in whole])
    chance = max(float(_people_alike(people, whole)), few * fine / pairs)
    expected = 2.0 * chance * len(theirs) / len(whole)
    allowed = _chance_count_at_most(expected)
    return met <= allowed, (
        f"With the {real_side.fined} column(s) of numbers of many values that stay with a person beside them: {met} of the "
        f"twin's {len(theirs)} people's combinations are all of one real person's; chance makes about {expected:.2f}; "
        f"allowed up to {allowed}."
    )


def _people_alike(units: "list[int]", digests: "list[int]") -> int:
    """How many pairs of entries hold one digest and are two different people's."""
    every: "dict[int, int]" = {}
    own: "dict[int, int]" = {}
    for unit, digest in zip(units, digests):
        _count_in(every, digest, 1)
        _count_in(own, hash((unit, digest)), 1)
    alike = sum(every[digest] * (every[digest] - 1) for digest in every)
    return (alike - sum(own[one] * (own[one] - 1) for one in own)) // 2


def _check_combinations(real_side: _Side, real: _Real, twin_side: _Side, seed: int = DEFAULT_SEED) -> Check:
    """C5: twin people holding a combination one real person holds, against each half's people holding one that one person of the other half holds.

    COUNTED BY PEOPLE, NOT BY ROWS, AND ON WHAT SAYS SOMETHING OF THEM (lane
    CHECK, plan P4-D686). A combination one person holds on twenty rows is as
    much theirs as one held on a single row, and was not counted; now it is,
    once a person on either side, for a person's rows meet another's all
    together and their number is no more evidence than one. The entry of a
    laboratory's catalogue (a code, a name, a unit, a range and a flag) is
    nobody's, and was counted: `haemoglobin, G/DL, 13.5-16.9, H`, two real
    rows, 193 of the twin's. In a table of `LISTED_ROWS_LEAST` rows a person
    or more only an age, a place and the columns `_alike` finds are read; in
    any other every label is, as before.

    A SECOND COUNT, where people have several rows, reads every fact of a
    person at once (`_whole_facts`).

    A SECOND LOOK where people have several rows and the one split fails the
    twin: two people alike meet in several combinations at once or in none,
    so one split may meet nobody by luck. The twin's rate, the fresh one and
    the allowance are then each the average over `COMBINATION_SPLITS` splits
    of the people, as C2's are.

    ...AND A TWIN WHOSE PEOPLE ARE MORE ALIKE THAN THE REAL ONES, for it
    writes no rare age and no rare ward, meets a real one more often by that
    alone. Two populations meet by chance no more often than the root of how
    often the people of the one meet each other, times the same of the other;
    so the allowance grows by that root over the fresh rate. The twin's own
    people are met as the real ones are, one half's by one person alone of
    the other half: one real person's facts written on sixty twin people make
    them alike and add nothing. MEASURED on an invented table of 2,000
    patients: a twin that copied nobody met 1.6 times as often as a fresh
    half, its people's likeness allowing 1.8; of 40 twins of another such
    table 8 were refused without this and none with it, and all 40 where one
    person in thirty was copied.
    """
    aside = sum(1 for column in real.plan.columns if not column.fact)
    if real_side.combined == 0:
        said = "No label, age, place or few-valued number column was read."
        if aside:
            said = (f"None of the {aside} column(s) of few values says anything of the person: each goes with what its "
                    "row is about, as a test's name and unit do.")
        return Check("C5", "rare combination", False, True, (said,))
    repeated = real.people < real_side.rows
    combined = _words_listed(real_side.combination)
    mine = _once_a_person(real_side.unit, combined) if repeated else (real_side.unit, combined)
    whole: "dict[int, int]" = {}
    for unit, digest in zip(mine[0], mine[1]):
        whole[digest] = unit if digest not in whole or whole[digest] == unit else _SEVERAL
    alone = {digest for digest in whole if whole[digest] != _SEVERAL}
    del combined, whole
    written = _words_listed(twin_side.combination)
    holding = sum(1 for digest in written if digest in alone)
    theirs = _once_a_person(twin_side.unit, written) if repeated else (twin_side.unit, written)
    del written
    noun = "people's combinations" if repeated else "rows"
    passed, lines = _rate_check(noun, "a combination one person of the half holds", _combination_tally(mine, theirs[1], seed), False)
    if repeated and not passed:
        rates = [_allowed_rate(_combination_tally(mine, theirs[1], seed + split), False) for split in range(COMBINATION_SPLITS)]
        twin, fresh, allowed = (math.fsum(rate[at] for rate in rates) / len(rates) for at in range(3))
        # ...the twin's own halves, read at the real table's size: how often its people meet each other.
        alike = math.fsum(_halves_met(theirs, seed + split) for split in range(COMBINATION_SPLITS)) / COMBINATION_SPLITS
        alike = alike * len(mine[1]) / len(theirs[1])
        allowed = allowed + max(math.sqrt(fresh * alike) - fresh, 0.0)
        passed = twin <= allowed
        lines = (
            *lines,
            f"One split may meet nobody by luck, so the real table is split in two by person {COMBINATION_SPLITS} ways: on "
            f"average the twin's {_ten_thousandths(twin)} per 10,000 against a fresh half's {_ten_thousandths(fresh)}; the "
            f"twin's own halves meet each other's at {_ten_thousandths(alike)}, and people more alike meet more often by "
            f"chance; allowed up to {_ten_thousandths(allowed)}.",
        )
    if repeated and real_side.fined:
        one, said = _whole_facts(real_side, twin_side)
        passed = passed and one
        lines = (*lines, said)
    left = f" ({aside} more say nothing of the person and are not read)" if aside else ""
    head = (
        f"{len(alone)} combinations of {real_side.combined} columns{left} are held by one real person; "
        f"{holding} twin rows hold one of them."
    )
    return Check("C5", "rare combination", True, passed, tuple([head] + list(lines)))


def _row_codes(side: _Side, row: int) -> "tuple[list[int], list[int]]":
    """One real row's C2 codes: its numbers' and its labels'."""
    numbers = [low[row] | (high[row] << 8) for low, high in side.numbers]
    labels = [codes[row] for codes in side.labels]
    return numbers, labels


@dataclasses.dataclass(frozen=True)
class _Probe:
    """One probe: the label columns its block reads, and a weight a column of numbers (0 for one it does not read)."""

    labels: "tuple[int, ...]"
    weights: "tuple[int, ...]"


def _probes(seed: int, numbers: int, labels: int) -> "list[_Probe]":
    """`PROBES` probes: two read every label, one none, two half each; each reads about half the columns of numbers, by a fixed mix of the seed."""
    every = tuple(range(labels))
    readings = (every, every, (), every[0::2], every[1::2])
    made: "list[_Probe]" = []
    for probe in range(PROBES):
        weights: "list[int]" = []
        for at in range(numbers):
            mixed = _mix((seed << 20) ^ (probe << 12) ^ at)
            read = (mixed >> 63) == 1 or numbers <= 2
            weight = int((mixed >> 20) % (2 * _WEIGHT_TOP + 1)) - _WEIGHT_TOP
            weights += [weight if read and weight else (1 if read else 0)]
        made += [_Probe(readings[probe % len(readings)], tuple(weights))]
    return made


def _key(probe: _Probe, numbers: "list[int]", labels: "list[int]") -> int:
    """A row's place in a probe: its labels' block above its projection on the probe's weights."""
    block = hash(tuple(labels[at] for at in probe.labels)) & _BLOCK_MASK if probe.labels else 0
    total = 0
    for at in range(len(numbers)):
        weight = probe.weights[at]
        if weight and numbers[at] != _NO_VALUE:
            total += weight * (numbers[at] - _MIDDLE)
    place = min(max((total >> _PLACE_SHIFT) + _PLACE_MIDDLE, 0), _PLACE_TOP)
    return (block << _PLACE_BITS) + place


def _all_keys(probe: _Probe, side: _Side) -> "list[int]":
    """Every real row's key in a probe, a column at a time."""
    if probe.labels:
        columns = [side.labels[at] for at in probe.labels]
        blocks = [hash(codes) & _BLOCK_MASK for codes in zip(*columns)]
    else:
        blocks = [0] * side.rows
    totals = [0] * side.rows
    for at in range(len(side.numbers)):
        weight = probe.weights[at]
        if not weight:
            continue
        low, high = side.numbers[at]
        totals = [
            total if (lo | (hi << 8)) == _NO_VALUE else total + weight * ((lo | (hi << 8)) - _MIDDLE)
            for total, lo, hi in zip(totals, low, high)
        ]
    return [
        (block << _PLACE_BITS) + min(max((total >> _PLACE_SHIFT) + _PLACE_MIDDLE, 0), _PLACE_TOP)
        for block, total in zip(blocks, totals)
    ]


def _first_at_least(ordered: "list[int]", key: int) -> int:
    """The first place in an ascending list holding `key` or more (its length when none does)."""
    low = 0
    high = len(ordered)
    while low < high:
        middle = (low + high) // 2
        if ordered[middle] < key:
            low = middle + 1
        else:
            high = middle
    return low


@dataclasses.dataclass(frozen=True)
class _Query:
    """A row whose nearest record is sought: its codes, its own key place among the real rows (-1 for a twin row), and the half it is sought in."""

    numbers: "list[int]"
    labels: "list[int]"
    own: int
    half: int


def _nearer(query: _Query, side: _Side, rows: "list[int]", least: int) -> int:
    """The least squared distance of a query's codes to any of these real rows, or ``least`` where none is nearer: standard units squared times `_MISMATCH`, one `_MISMATCH` a mismatch.

    The labels of every row are read first, a column at a time, and a row
    already as far as ``least`` is read no further: a sum of squares and
    mismatches only grows, so the least is the one every row read whole gives.
    """
    apart = [0] * len(rows)
    for codes, mine in zip(side.labels, query.labels):
        apart = [so_far if codes[row] == mine else so_far + _MISMATCH for so_far, row in zip(apart, rows)]
    for row, far in zip(rows, apart):
        if far >= least:
            continue
        for (low, high), mine in zip(side.numbers, query.numbers):
            value = low[row] | (high[row] << 8)
            if value == mine:
                continue
            if value == _NO_VALUE or mine == _NO_VALUE:
                far += _MISMATCH
            else:
                far += (value - mine) * (value - mine)
            if far >= least:
                break
        least = min(least, far)
    return least


def _nearest(side: _Side, probes: "list[_Probe]", halves: bytearray, queries: "list[_Query]") -> "list[float]":
    """Each query's squared distance to its nearest real row of the half it names, over every probe's window."""
    best = [_FAR] * len(queries)
    for probe in probes:
        keys = _all_keys(probe, side)
        ordered = [
            sorted((keys[row] << _ROW_BITS) + row for row in range(side.rows) if halves[row] == half) for half in (0, 1)
        ]
        for at in range(len(queries)):
            query = queries[at]
            key = keys[query.own] if query.own >= 0 else _key(probe, query.numbers, query.labels)
            near = ordered[query.half]
            place = _first_at_least(near, key << _ROW_BITS)
            rows = [pair & _ROW_MASK for pair in near[max(place - PROBE_WINDOW, 0): place + PROBE_WINDOW]]
            best[at] = _nearer(query, side, rows, best[at])
    return [_NONE_FOUND if least == _FAR else least / _MISMATCH for least in best]


def _point(ordered: "list[float]", thousandths: int) -> float:
    """The value at a percentile, in thousandths, of an ascending list (the lower of two neighbours)."""
    return ordered[(len(ordered) - 1) * thousandths // 1000]


def _closer_share(
    twin_gaps: "list[float]", real_gaps: "list[float]", real_units: "list[int]", cut: float
) -> "tuple[bool, float, float, float]":
    """Whether the twin's distances fall at or under a fresh half's percentile no more often than chance allows.

    The share of the twin's distances at or under ``cut`` (a percentile
    of the fresh half's distances) against the fresh half's own share
    there: allowed one in `MARGIN_ROWS` and `NOISE_ERRORS` standard
    errors over it, the spread read at the fresh share with half a
    distance added, as binomial shares of both counts, widened by the
    design effect of the fresh distances over the real table's people
    (``real_units``, a person a fresh distance; `_design_effect`). Read at the
    percentile, a twin whose rows sit on real rows shows as a share far
    over the fresh one, while two percentiles estimated from a few
    thousand rows each, compared as values, differ by more than five
    per cent by chance alone.
    """
    twin_under = sum(1 for gap in twin_gaps if gap <= cut)
    real_under = sum(1 for gap in real_gaps if gap <= cut)
    matched: "dict[int, int]" = {}
    read: "dict[int, int]" = {}
    for at in range(len(real_gaps)):
        _count_in(read, real_units[at], 1)
        _count_in(matched, real_units[at], 1 if real_gaps[at] <= cut else 0)
    design = _design_effect(matched, read)
    twin_share = twin_under / len(twin_gaps)
    fresh_share = real_under / len(real_gaps)
    smooth = (real_under + 0.5) / (len(real_gaps) + 1)
    spread = smooth * (1.0 - smooth) * (1.0 / len(twin_gaps) + 1.0 / len(real_gaps)) * design
    allowed = fresh_share + 1.0 / MARGIN_ROWS + NOISE_ERRORS * math.sqrt(spread)
    return twin_share <= allowed, twin_share, fresh_share, allowed


def _check_distances(
    real_side: _Side, real: _Real, twin_side: _Side, twin: _Twin, chosen: "list[int]", seed: int
) -> Check:
    """C2: the twin rows' distances to their nearest row of one real half, against the real rows' distances to their nearest row of the other half.

    LIKE FOR LIKE: each real person's rows read the half the person is
    not in, and each twin person's rows read one half, chosen by a fixed
    mix of the seed and the twin person's number, so every distance on
    either side is one person's row against half the real table. A twin
    row read against both halves gave two distances that move together,
    and the twin's low percentiles sat under the fresh ones by chance
    alone (a clean twin failed the 5th percentile in 1 of 30 runs).

    THE REAL TABLE SPLIT `DISTANCE_SPLITS` WAYS, EVERY FIGURE AVERAGED
    (lane C2NAME). Every real row is sought in the half it is not in, so
    two real rows of the two halves lying close are each the other's
    nearest and show one closeness twice (on the invented visits table
    of 20,000 rows every real distance under the 0.1st percentile's cut
    was one of such a pair, 22 of 22, and 618 of 1,000 under the 5th):
    which people one split happens to put in which half moved the fresh
    share by about as much as the twin's own sampling did, and every twin
    was read against that one split. On that table at the checks' own
    split, second real samples of the same population -- perfect twins
    -- failed C2 19 times in 59, its twins 30 times in 90 whatever their
    file names, and at two other splits none of the 90 failed. So C2 is
    read at `DISTANCE_SPLITS` splits -- the checks' own halves and the
    people dealt again under each next seed, each split with its own
    probes, its own deal of the twin's people and its own real rows
    sought -- and every figure of the report is the average over them:
    the two distances, the twin's share, the fresh share and the
    allowance, each split's allowance read as before. Over 11 invented
    tables, 12 perfect twins each, the average's spread stayed under the
    standard error the allowance reads at all three percentiles (2.7,
    9.2 and 18.2 per 10,000 against 3.3, 10.6 and 25.9), and 0 of 132
    perfect twins failed (9 of 396 single splits before). A copied or
    nearly copied real row is read near at a split where its twin person
    is sought in the half holding its source -- about one split in two,
    the twin's people dealt again at each, by probes of their own -- so
    the average reads a copy as often as one split does, without that
    split's luck: a quarter per cent of exact copies that the checks' own
    split alone missed fails at the average. WHAT IT LOOSENS (release
    40c's outside review, item 3): a twin whose closeness sits just under
    the allowance, which one split's luck failed as it failed perfect
    twins, now passes -- each row of a second sample pulled 5 or 10 per
    cent of the way toward its nearest real row, caught in 5 and 6 of 22
    cases at one split, 0 and 2 averaged; 80 rows of 20,000 copied with a
    unit and a day added, failed at the checks' own split and passed at
    the average -- and so does a twin copying one of two real people whose
    rows are the same, where a split that parts the two raises the
    allowance; the allowance itself is not widened (owner decision O1 of
    lane C2NAME: a narrower allowance for the average).
    """
    width = len(real_side.numbers) + len(real_side.labels)
    if width == 0 or not chosen or real_side.rows < 2:
        return Check("C2", "nearest-record distance", False, True, ("No column of numbers, dates or labels was read.",))
    if width < DISTANCE_COLUMNS_LEAST:
        # ...ONE COLUMN IS NOT A ROW (lane CHECK, plan P4-D685): a twin's value lies on a real one wherever the real
        # table's values repeat, and a table of diagnosis codes failed for holding real codes.
        said = (f"Only {width} column of numbers, dates or labels was read. One value alone lies on a real one by "
                f"nature: nearness means something from {DISTANCE_COLUMNS_LEAST} columns.")
        return Check("C2", "nearest-record distance", False, True, (said,))
    readings: "list[list[tuple[float, float, float, float, float]]]" = []
    counted = (0, 0)
    for split in range(DISTANCE_SPLITS):
        split_seed = seed + split
        halves = real.halves if split == 0 else bytearray(_half_of(split_seed, unit) for unit in real_side.unit)
        sizes = (real_side.rows - sum(halves), sum(halves))
        if sizes[0] == 0 or sizes[1] == 0:
            return Check("C2", "nearest-record distance", False, True, ("One real half holds no row.",))
        found = _split_reading(real_side, halves, twin_side, twin, chosen, split_seed, width)
        if found is None:
            return Check("C2", "nearest-record distance", False, True, ("No nearest record was found.",))
        readings += [found[0]]
        counted = found[1]
    passed = True
    lines: "list[str]" = [
        f"{counted[0]} twin rows against one real half each, and {counted[1]} real rows against the other half, "
        f"over {width} columns; the real table split in two by person {DISTANCE_SPLITS} ways, each figure below "
        f"the average of the {DISTANCE_SPLITS} splits.",
    ]
    for at in range(len(DISTANCE_POINTS)):
        theirs, mine, twin_share, fresh_share, allowed = (
            math.fsum(reading[at][k] for reading in readings) / len(readings) for k in range(5)
        )
        passed = passed and twin_share <= allowed
        lines += [
            f"Percentile {DISTANCE_POINTS[at] / 10:g}: a fresh half's distance {theirs:.4f}, the twin's {mine:.4f}; "
            f"{_ten_thousandths(twin_share)} per 10,000 of the twin's distances are at or under the fresh one, "
            f"against {_ten_thousandths(fresh_share)} of the fresh half's; allowed up to {_ten_thousandths(allowed)}.",
        ]
    return Check("C2", "nearest-record distance", True, passed, tuple(lines))


def _split_reading(
    real_side: _Side, halves: bytearray, twin_side: _Side, twin: _Twin, chosen: "list[int]", seed: int, width: int
) -> "tuple[list[tuple[float, float, float, float, float]], tuple[int, int]] | None":
    """C2 read at one split of the real table (``halves``, its people dealt under ``seed``).

    At each of `DISTANCE_POINTS`: the fresh half's distance, the twin's,
    the twin's share at or under the first, the fresh half's share there
    and the share allowed (`_closer_share`); with the counts of twin rows
    and real rows read. The probes, the twin people's halves and the real
    rows sought come from ``seed`` by a fixed mix. None where no nearest
    record was found on a side. Reads only what it is handed; raises
    nothing of its own.
    """
    probes = _probes(seed, len(real_side.numbers), len(real_side.labels))
    twin_queries: "list[_Query]" = []
    for at in range(len(chosen)):
        numbers = [codes[at] for codes in twin.numbers]
        labels = [codes[at] for codes in twin.labels]
        half = _half_of((seed + _TWIN_SALT) & _MASK, twin_side.unit[chosen[at]])
        twin_queries += [_Query(numbers, labels, -1, half)]
    real_queries: "list[_Query]" = []
    for row in _chosen_rows(real_side.rows, QUERY_ROWS, seed, 3):
        numbers, labels = _row_codes(real_side, row)
        real_queries += [_Query(numbers, labels, row, 1 - halves[row])]
    # ...the twin's rows and the real ones sought together: the real rows are put in order once a probe.
    best = _nearest(real_side, probes, halves, twin_queries + real_queries)
    twin_best = best[:len(twin_queries)]
    real_best = best[len(twin_queries):]
    twin_gaps = sorted(math.sqrt(gap / width) for gap in twin_best if gap != _NONE_FOUND)
    real_found = [at for at in range(len(real_best)) if real_best[at] != _NONE_FOUND]
    real_gaps = [math.sqrt(real_best[at] / width) for at in real_found]
    real_units = [real_side.unit[real_queries[at].own] for at in real_found]
    if not twin_gaps or not real_gaps:
        return None
    ordered = sorted(real_gaps)
    points: "list[tuple[float, float, float, float, float]]" = []
    for point in DISTANCE_POINTS:
        theirs = _point(ordered, point)
        _holds, twin_share, fresh_share, allowed = _closer_share(twin_gaps, real_gaps, real_units, theirs)
        points += [(theirs, _point(twin_gaps, point), twin_share, fresh_share, allowed)]
    return points, (len(chosen), len(real_gaps))


def _read(raw_path: str, first_row: str, sheet: str = "", workbook_cells: int = 0, sheet_number: int = 0) -> reading.Table:
    """A table read through the product's reader, in groups, refusals naming positions and never a value.

    ``sheet`` is the workbook sheet the table's description was read from,
    where it names one (`sheet_described`); "" reads the sheet the reader
    settles on, the visible one holding the most cells; ``sheet_number``,
    where ``sheet`` names none, reads the sheet at that place in workbook
    order (`sheet_number_described`).
    """
    return reading.read_table(
        raw_path,
        first_row=first_row,
        refusals=reading.REFUSALS_NAME_POSITIONS,
        small_cell_floor=parsing.DEFAULT_SMALL_CELL_FLOOR,
        in_groups=True,
        sheet=sheet,
        workbook_cells=workbook_cells,
        sheet_number=sheet_number if not sheet else 0,
    )


def sheet_number_described(description: str) -> int:
    """Where in workbook order the sheet a description was read from stands, where the description withholds its name; else 0.

    THE CHECKS READ THE REAL SHEET THE DESCRIPTION READ EVEN WHERE ITS
    NAME IS WITHHELD (release 40c's outside review, item 4). A sheet whose
    name the description does not publish was read as "" by
    `sheet_described`, so the real file was read at the sheet holding the
    most cells: described with `--sheet Visits` beside a larger `Data`
    sheet, the twin of `Visits` was checked against `Data` -- refused
    where the two sheets' columns differ, and compared with the wrong
    people where they are the same. The description keeps the sheet's
    place (`source.workbook.sheet_position`), which is read here where
    its name is withheld; 0 where the name is published (the checks read
    it by name), where the description is not synthtwin's own, or where
    it holds no workbook block. Guarantees: reads that one file at most,
    writes nothing, raises nothing; returns a count, never a value of the
    table.
    """
    if sheet_described(description):
        return 0
    described = _own_file(description)
    source = described["source"] if described is not None and "source" in described else None
    book = source["workbook"] if isinstance(source, dict) and "workbook" in source else None
    if not isinstance(book, dict):
        return 0
    position = book["sheet_position"] if "sheet_position" in book else None
    count = book["sheet_count"] if "sheet_count" in book else None
    if isinstance(position, bool) or not isinstance(position, int) or isinstance(count, bool) or not isinstance(count, int):
        return 0
    if count < 2 or position < 1 or position > count:
        return 0
    return position


def sheet_described(description: str) -> str:
    """The name of the workbook sheet a twin's description was read from, or "" (lane FORMATS-1).

    THE CHECKS READ THE SHEET THE DESCRIPTION READ. A workbook whose notes
    sheet or codebook stands beside the table is read from the sheet the
    description names (`source.workbook.sheet_position`, its name where
    `source.workbook.sheet_names` publishes it), so the real table and its
    twin are compared sheet for sheet even where `--sheet` chose a sheet
    that is not the one holding the most cells. "" where the description
    is not synthtwin's own, holds no workbook block, or withholds the
    sheet's name: the reader then takes the visible sheet holding the most
    cells, as `synthtwin profile` does without `--sheet`.
    Guarantees: reads that one file at most, writes nothing, raises
    nothing; returns a sheet NAME, never a value of the table.
    """
    described = _own_file(description)
    source = described["source"] if described is not None and "source" in described else None
    book = source["workbook"] if isinstance(source, dict) and "workbook" in source else None
    if not isinstance(book, dict):
        return ""
    position = book["sheet_position"] if "sheet_position" in book else None
    names = book["sheet_names"] if "sheet_names" in book else None
    if isinstance(position, bool) or not isinstance(position, int) or not isinstance(names, list):
        return ""
    if position < 1 or position > len(names):
        return ""
    name = names[position - 1]
    return f"{name}" if isinstance(name, str) and name else ""


QUESTIONS_SUFFIX = "-questions.json"


def _answers_beside(real_path: str, questions: str) -> "tuple[dict[str, object], asking.Answers] | None":
    """The questions file beside the real table, or the one ``questions`` names, and the answers it holds; None where it is not there, is not synthtwin's own, names another table or cannot be read (`place_names_answered`, `answers_about`)."""
    beside = pathlib.Path(f"{real_path}")
    target = f"{questions}" if questions else f"{pathlib.Path(f'{beside.parent}', f'{beside.stem}{QUESTIONS_SUFFIX}')}"
    document = _own_file(target)
    if document is None or "table" not in document or document["table"] != beside.name:
        return None
    try:
        return document, asking.answers_in(document, target)
    except ValueError:
        return None


@dataclasses.dataclass(frozen=True)
class Answered:
    """What a questions file says of a table's columns: those that name no person (``released``), of them the ones that hold codes (``coded``) and the ones that hold measurements (``measured``), those that number a person or a record (``identifiers``), and every one it answers (``said``)."""

    released: "frozenset[str]" = frozenset()
    coded: "frozenset[str]" = frozenset()
    measured: "frozenset[str]" = frozenset()
    identifiers: "frozenset[str]" = frozenset()
    said: "frozenset[str]" = frozenset()


def answers_about(real_path: str, questions: str, description: str, bound: "tuple[int, int]") -> Answered:
    """The person's answers about this very table's columns, for C4 to weigh against their values (lane CHECK, plan P4-D680).

    RELEASED: a column answered a code, a measurement or Safe Harbor `no`,
    and never an identifier or Safe Harbor `yes`; and the column that names
    the kinds of a keyed measurement (`Heart Rate` beside its value), which
    the question of the value named and the person confirmed: the questions
    file keeps the value's column, the description beside it, written by the
    same run, the kinds' (`keyed`). Only from a file BOUND TO THIS VERY
    TABLE (``bound``, its size and fingerprint, as `place_names_answered`
    holds a key-named column): a file about another table, or about this one
    before it changed, frees nothing, and one that binds nothing frees
    nothing here.

    IDENTIFIERS: a column answered an identifier, by a file bound to this
    table or to none. Its name may not say so (`stay_no`), and read by its
    name and its cells it was a column of numbers: a real number standing in
    the twin was not counted, and as the numbers differ in a twin they hid a
    copied row from C1 and a copied patient from C3.

    Guarantees: reads those two files at most, writes nothing, raises
    nothing; returns column names, never a value of the table.
    """
    read = _answers_beside(real_path, questions)
    if read is None:
        return Answered()
    document, answers = read
    binding = _binding_of(document)
    identifiers = frozenset(answers.identifiers)
    if binding is None:
        return Answered(identifiers=identifiers, said=identifiers)
    if binding != bound:
        return Answered()
    released = frozenset(answers.codes) | frozenset(answers.measurements) | frozenset(answers.safe_harbor_no)
    described = _own_file(description) if answers.values_keyed and description else None
    blocks = described["columns"] if described is not None and "columns" in described else None
    for block in blocks if isinstance(blocks, list) else []:
        if isinstance(block, dict) and "keyed" in block and "name" in block and block["keyed"] in answers.values_keyed:
            released |= {f"{block['name']}"}
    held = identifiers | frozenset(answers.safe_harbor_yes)
    return Answered(
        released - held, frozenset(answers.codes) - held, frozenset(answers.measurements) - held, identifiers,
        released | held,
    )


def place_names_answered(
    real_path: str, names: "list[str]", questions: str = "", bound: "tuple[int, int] | None" = None,
) -> "tuple[str, ...]":
    """The columns named as places, or as keys alone, that the questions file beside the real table answers a code, a measurement or `no`.

    ...A KEY-NAMED COLUMN TOO (lane ASKFIX, `_named_only_as_a_key`): the
    careful user's admission and discharge code columns, `*_id` by name,
    answered codes, failed C4 for being the published codes they are. Only
    from a file BOUND TO THIS VERY TABLE (the final review's item 5): the
    sentence a twin's questions file binds its answers with (its size and
    fingerprint, `cli._binding_sentence`) must name ``bound``, this real
    file's; a file that binds nothing frees no key-named column, and one
    bound to another file frees nothing at all -- another folder's
    `encounters.csv` is no answer about this one.

    The questions file `synthtwin profile` writes beside the table
    (`<stem>-questions.json`, contract 4.6b) holds the person's answers,
    each under its column, and no value of the table. A column whose name
    reads as a place smaller than a state (`taxonomy.named_as_a_place`) is
    returned where the file answers it a code, a measurement or Safe
    Harbor `no` and never an identifier or Safe Harbor `yes`: the
    description then publishes its values as codes or measurements, as no
    place is published. Where the file is not there, cannot be read or
    holds no such answer, nothing is returned and the column is read by its
    name as before.

    ONLY SYNTHTWIN'S OWN FILE, ABOUT THIS TABLE, AND ONLY A LOCAL ONE
    (batch 4z's fix round; the outside review's items 4 and 5). The file
    is read the way `synthtwin profile --answers` reads it
    (`asking.answers_in`: a questions file of synthtwin's own shape, each
    answer one its entry offered), its `table` must name this table's
    file, and its path is checked as every path the checks open is
    (`validate_local_path`) before anything looks at it. Measured before
    this: a file beside the table holding only
    `{"arbitrary": [{"column": "zip_code", "your_answer": "no"}]}` turned
    C4 green on a twin holding the real table's 20,000 ZIP codes. A file
    that is not synthtwin's, names another table, or cannot be checked
    frees nothing. ``questions``, where given, is the questions file to
    read in place of the one beside the table: `synthtwin check` hands the
    one `synthtwin twin` wrote into the twin's own folder (lane TOOLS),
    held to the same rules. Guarantees: reads that one file, writes
    nothing, raises nothing.
    """
    read = _answers_beside(real_path, questions)
    if read is None:
        return ()
    document, answers = read
    publishing = set(answers.codes) | set(answers.measurements) | set(answers.safe_harbor_no)
    holding = set(answers.identifiers) | set(answers.safe_harbor_yes)
    binding = _binding_of(document)
    if binding is not None and bound is not None and binding != bound:
        return ()
    keys_free = binding is not None and binding == bound
    found: "list[str]" = []
    for name in names:
        if name not in publishing or name in holding:
            continue
        if taxonomy.named_as_a_place(name) or (keys_free and _named_only_as_a_key(name)):
            found += [name]
    return tuple(found)


# The sentence a twin's questions file binds its answers with (`cli._binding_sentence`), read for its size and
# fingerprint alone (lane ASKFIX): the words are the command's, kept here as they are written there.
_BINDING_HEAD = "synthtwin twin hands these answers back by itself only to the file they were given about"
_BINDING_SIZE = ": a file of "
_BINDING_FOLD = " bytes whose fingerprint is "


def _figures_after(text: str, marker: str) -> "int | None":
    """The whole number standing right after ``marker`` in ``text``, or None (read a slice at a time)."""
    place = 0
    while place + len(marker) <= len(text):
        if text[place : place + len(marker)] == marker:
            start = place + len(marker)
            end = start
            while end < len(text) and "0" <= text[end] <= "9":
                end += 1
            return int(text[start:end]) if end > start else None
        place += 1
    return None


def _binding_of(document: "dict[str, object]") -> "tuple[int, int] | None":
    """The size and fingerprint a twin's questions file binds its answers to; None where it binds them to nothing (lane ASKFIX)."""
    said = document["about_your_table"] if "about_your_table" in document else []
    for sentence in said if isinstance(said, list) else []:
        if isinstance(sentence, str) and sentence[: len(_BINDING_HEAD)] == _BINDING_HEAD:
            size = _figures_after(sentence, _BINDING_SIZE)
            fold = _figures_after(sentence, _BINDING_FOLD)
            if size is not None and fold is not None:
                return size, fold
    return None


def _few_valued(cells: "list[str]") -> bool:
    """Whether a column holds at most `LABEL_LEVELS_MOST` different values, as a short list of codes does (lane ASKFIX). Raises nothing."""
    seen: "dict[str, bool]" = {}
    for cell in cells:
        if cell not in seen:
            seen[cell] = True
            if len(seen) > LABEL_LEVELS_MOST:
                return False
    return True


def _named_only_as_a_key(name: str) -> bool:
    """Whether a column's name says a key and no other identifier element (lane ASKFIX; lane PUBDATA's D15).

    A KEY-NAMED COLUMN THE PERSON ANSWERED A CODE IS NO IDENTIFIER, as a
    place-named one is not (lane ZOO-Y, plan P4-D517). MEASURED on the
    public diabetes table: the careful user answered the admission type,
    discharge disposition and admission source -- `*_id` columns of 8, 26
    and 17 codes -- "codes of a coding system", the description published
    them so, and C4 read each by its name as an identifier and counted
    101,750 to 101,766 twin cells as copies, every one the published code
    the person confirmed: the twin that answered rightly could never leave
    the computer, the Enter user's passed. Freed only where the name says a
    key (`asking.named_as_a_key`) and nothing else C4 holds by a name -- a
    person, persons' names, an address part, a place, a coordinate, a
    device's numbers: a patient number, a name or a serial answered `code`
    stays an identifier to C4 whatever the answer says. NOR ANY OTHER WORD
    THAT SAYS WHAT A VALUE MAY NAME (lane FIX-A, the outside review I40F's
    item 1): a device, an account, a record, a member, a plan, ... -- read
    as a short list of codes named as a key reads its name
    (`taxonomy.identifying_name_word` with ``keys`` False: as written, as a
    plural and joined to a key word), so `devices_id`, `accounts_no` or
    `record_no` answered `code` stays an identifier to C4, as `device_key`
    is never read as codes at Enter. AND ONLY UNDER THE OWNER'S OWN WORDS,
    EVERY WORD OF THE NAME ON THE OWNER'S LIST (lane FIX-A, the fifth and
    sixth outside reviews' item 1, the coordinator's rule): the list Enter
    reads as codes (`taxonomy.names_an_owners_code_list`) -- `devices_current_id`,
    `ward_SNs_id` and `ward_HRRs_id` were freed, their real values counted
    as no copy. A fixed function of the name. Raises TypeError for a name
    that is not text. No I/O.
    """
    return bool(asking.named_as_a_key(name) and taxonomy.names_an_owners_code_list(name))


def _own_file(path: str) -> "dict[str, object] | None":
    """A JSON document at a local path, or None where it is not there, cannot be read, or is no document."""
    try:
        checked = validate_local_path(path, purpose="questions file")
        if not os.path.isfile(f"{checked}"):
            return None
        document = json.loads(pathlib.Path(f"{checked}").read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    if not isinstance(document, dict):
        return None
    return document


def person_answered(questions: str, description: str, table_name: str) -> str:
    """The person column the twin of a table was built with, read from the files `synthtwin twin` left in its folder (lane TOOLS).

    THE TWO FILES ARE TRUSTED ONLY TOGETHER AND ONLY ABOUT THIS TABLE.
    The questions file must be synthtwin's own about the table named
    ``table_name`` (its `table` names that file); then the description
    written beside it by the same run gives the person column its
    settings were written under (`settings.person_columns`, a typed
    `--person` or an answer), where it names exactly one; else the
    questions file's answer to who each row is about
    (`asking.rows_per_person_answer`), where that names a column. "" where
    neither says, where the questions file is another table's or is not
    there, or where a file cannot be read: the checks then read the person
    column from the names and the cells, as they always did.
    Guarantees: reads those two files at most, writes nothing, raises
    nothing; returns a column NAME, never a value of the table.
    """
    document = _own_file(questions)
    if document is None or "table" not in document or document["table"] != table_name:
        return ""
    described = _own_file(description)
    settings = described["settings"] if described is not None and "settings" in described else None
    persons = settings["person_columns"] if isinstance(settings, dict) and "person_columns" in settings else None
    if isinstance(persons, list) and len(persons) == 1 and isinstance(persons[0], str) and persons[0]:
        return f"{persons[0]}"
    answer, column = asking.rows_per_person_answer(document)
    return f"{column}" if answer and column else ""


def ages_capped_open(questions: str, description: str, table_name: str) -> "tuple[str, ...]":
    """The columns a twin's description writes with the age top code while nobody has said whether they hold ages (lane C2W).

    WHY C2 CAN FAIL ON A TWIN THAT COPIES NOBODY. A column of numbers from 0
    to 125, some past 89, whose name names no measurement, is read as a
    possible age until its Safe Harbor question is answered, and the
    description and its twin write every value from 90 up as 90. Where a
    third of a column's values are 90 or more, so many cells on one figure
    draw the twin's rows toward the middle of the real rows, and C2 reads
    that as nearness. Measured on the scale harness's invented tables of
    20,000 rows: 100 columns so read failed C2 at 40.00 per 10,000 against
    21.33 allowed, the same table answered `no` passed at 2.00, and a fresh
    draw that never met the table failed as soon as it was written with the
    same top code; another seed writes the same 90s. This names those
    columns so the command can say so. It changes no check and no verdict.

    THE TWO FILES ARE TRUSTED ONLY TOGETHER AND ONLY ABOUT THIS TABLE, as in
    `person_answered`: the questions file must be synthtwin's own about the
    table named ``table_name``. A column is returned where the description
    publishes `top_coded` for it, its groups of ages not kept as the table
    writes them (`taxonomy.age_groups_kept_in_block`), the questions file asks its Safe Harbor
    question with the column read top-coded (`asking.SAFE_HARBOR_TOP_CODED`),
    and no Safe Harbor answer of the file names it -- not `no`, not `yes`, not
    a unit of age -- in this round or kept from one before (`answered_before`).
    A reading declared for the column (`--measurement`, a code) is no answer to
    whether it holds ages, and the description still writes it top-coded, so
    it is named. Guarantees: reads
    those two files at most, writes nothing, raises nothing; returns column
    NAMES in the description's order, never a value of the table, and ()
    where a file is not there, is another table's or cannot be read.
    """
    document = _own_file(questions)
    if document is None or "table" not in document or document["table"] != table_name:
        return ()
    described = _own_file(description)
    blocks = described["columns"] if described is not None and "columns" in described else None
    if not isinstance(blocks, list):
        return ()
    try:
        answers = asking.answers_in(document, questions)
    except ValueError:
        return ()
    said = set(answers.safe_harbor_no) | set(answers.safe_harbor_yes)
    asked = document["asked"] if "asked" in document else None
    open_now: "set[str]" = set()
    for entry in asked if isinstance(asked, list) else []:
        if (isinstance(entry, dict) and "column" in entry and isinstance(entry["column"], str)
                and "read_as_now" in entry and entry["read_as_now"] == asking.SAFE_HARBOR_TOP_CODED
                and not ("your_answer" in entry and entry["your_answer"])):
            open_now |= {f"{entry['column']}"}
    capped: "list[str]" = []
    for block in blocks:
        if isinstance(block, dict) and "top_coded" in block and "name" in block and isinstance(block["name"], str):
            name = f"{block['name']}"
            # ...a column of age groups kept as the table writes them writes no 90 in place of an age (the owner's
            # rulings of 2026-12-11; Codex's review of release 40g, item 6), so it is not named.
            if name in open_now and name not in said and not taxonomy.age_groups_kept_in_block(block):
                capped += [name]
    return tuple(capped)


def run_checks(
    real_path: str,
    twin_path: str,
    *,
    person: str = "",
    identifiers: "tuple[str, ...]" = (),
    not_identifiers: "tuple[str, ...]" = (),
    seed: int = DEFAULT_SEED,
    plan: "Plan | None" = None,
    first_row: str = reading.FIRST_ROW_NAMES,
    small_tables_refused: bool = True,
    questions: str = "",
    description: str = "",
    sheet: str = "",
    workbook_cells: int = 0,
    sheet_number: int = 0,
) -> Outcome:
    """The five checks of a twin against its real table.

    ``person`` names the person column (else the first column named as a
    key or a person whose keys repeat is read as one); ``identifiers``
    and ``not_identifiers`` are the person's answers about columns;
    ``plan``, where given, is a reading a caller already holds
    (`plan_from_roles`), and the three before it are then not read.
    ``seed`` fixes the halves and the rows C2 reads. ``first_row`` is
    how the real table's first row is read (`reading.FIRST_ROW_NAMES`
    or `reading.FIRST_ROW_DATA`); the twin's is always its names.
    ``sheet`` is the workbook sheet both are read from where the
    description names one (`sheet_described`; lane FORMATS-1), else the
    sheet the reader settles on. ``workbook_cells`` is how many cells of a
    workbook this computer's memory holds (`sizing.workbook_cells_most`).
    ``sheet_number``, where ``sheet`` names none, is the place in workbook
    order of the REAL table's sheet, where its description withholds the
    sheet's name (`sheet_number_described`; release 40c's outside review,
    item 4); the twin, whose other sheets are written empty, is read at
    the sheet its reader settles on.

    - ``small_tables_refused``, keyword only and INTERNAL: True, the
      default and the only value the command runs with, refuses a real
      table under `parsing.TABLE_ROW_FLOOR` rows that hold a value or,
      where its person column repeats, under `parsing.TABLE_PEOPLE_FLOOR`
      people, as `synthtwin profile` does. False is for the gate files'
      small invented tables alone.

    Guarantees: the same two files, options and seed give the same
    outcome, every line a count, a rate or a distance and never a cell,
    a row's place or a person's key. Raises errors.ProfileError, in
    words, for a file the reader refuses, a twin whose columns are not
    the real table's, a person column the real table does not hold, or
    a table under the floor; PathValidationError for a path that is not
    a local file. Reads the two files, and where no ``plan`` is given the
    questions file beside the real table -- or the one ``questions``
    names, where given (lane TOOLS: `synthtwin check` names the one in the
    twin's folder) -- whose answers free a column named as a place that
    the person answered a code and that no answer of this run names
    (`place_names_answered`); writes nothing.
    """
    names: "dict[str, str]" = {}
    for name in identifiers:
        names[name] = KIND_IDENTIFIER
    for name in not_identifiers:
        names[name] = ROLE_NOT_IDENTIFIER
    settled = frozenset(names)
    real_table = _read(real_path, first_row, sheet, workbook_cells, sheet_number)
    # A COLUMN NAMED AS A PLACE THAT THE PERSON ANSWERED A CODE IS NO PLACE
    # (lane ZOO-Y, plan P4-D517): the questions file beside the real table
    # holds the person's answers, so a first run of the checks reads them
    # as the description did. Measured on a claims table of 20,000 rows: a
    # column of two-figure codes named `place_code`, answered `code` in the
    # questions file, was read by its name as a place, and C4 counted each
    # of its 20,000 twin codes as a copied identifier, every one the
    # published code it is.
    if plan is None:
        for name in place_names_answered(
            real_path, real_table.column_names, questions, (real_table.file_bytes, real_table.fingerprint)
        ):
            # ...A KEY-NAMED COLUMN ONLY WHERE ITS REAL VALUES ARE A SHORT LIST (lane
            # ASKFIX, the final review's item 5): `visit_key` answered `code` but
            # holding a number a row stays an identifier to C4, which would
            # otherwise pass a twin that copied every real record number.
            at = -1
            for place in range(len(real_table.column_names)):
                if real_table.column_names[place] == name:
                    at = place
            cells = reading.column_values(real_table, at) if at >= 0 else []
            if not taxonomy.named_as_a_place(name) and (at < 0 or not _few_valued(cells)):
                continue
            if name not in names:
                names[name] = ROLE_NOT_IDENTIFIER
        # ...AND EVERY OTHER ANSWER ABOUT THIS VERY TABLE (`answers_about`, plan P4-D680), an answer typed with this
        # run standing before it.
        answered = answers_about(real_path, questions, description, (real_table.file_bytes, real_table.fingerprint))
        typed = settled
        settled = settled | answered.said
        for name in real_table.column_names:
            if name in answered.identifiers and name not in names:
                names[name] = KIND_IDENTIFIER
        if names or answered.released:
            found = _person_place(real_table, person, None)
            columns = [
                dataclasses.replace(column, released=column.name in answered.released and column.name not in typed,
                                    coded=column.name in answered.coded and column.name not in typed,
                                    measured=column.name in answered.measured and column.name not in typed)
                for column in plan_from_roles(real_table.column_names, names).columns
            ]
            if found >= 0:
                columns[found] = ColumnPlan(columns[found].name, KIND_IDENTIFIER)
            plan = Plan(tuple(columns), found, "answered")
    if plan is not None and len(plan.columns) != len(real_table.column_names):
        raise errors.ProfileError("The plan given does not name every column of the real table, one for one.")
    if small_tables_refused and real_table.n_rows < parsing.TABLE_ROW_FLOOR:
        raise _under_the_floor()
    real_side, real = _walk_real(real_table, plan, person, seed)
    # The real table's held columns go before the twin is read: what the
    # checks keep of it is its digests and codes (`_Side`, `_Real`).
    real_names = real_table.column_names
    del real_table
    held_rows = sum(real_side.held)
    if small_tables_refused and held_rows < parsing.TABLE_ROW_FLOOR:
        raise _under_the_floor()
    repeats = real.plan.person >= 0 and real.people < real_side.rows
    if small_tables_refused and repeats and real.people < parsing.TABLE_PEOPLE_FLOOR:
        raise _under_the_floor()
    twin_table = _read(twin_path, reading.FIRST_ROW_NAMES, sheet, workbook_cells)
    if twin_table.column_names != real_names:
        raise errors.ProfileError(
            f"The twin's columns are not the real table's: the twin has {len(twin_table.column_names)} columns, the "
            f"real table {len(real_names)}, and their names must be the same, in the same order. Check "
            "that the twin was made from this table's description."
        )
    chosen = _chosen_rows(twin_table.n_rows, QUERY_ROWS, seed, 2)
    twin_side, twin = _walk_twin(twin_table, real, chosen)
    del twin_table
    doubted = _in_doubt(real, twin, settled)
    unanswered: "tuple[str, ...]" = ()
    if doubted or twin.elsewhere:
        real_table = _read(real_path, first_row, sheet, workbook_cells, sheet_number)
        unanswered = _look_again(real_table, real, real_side.unit, doubted)
        _leave_common_out(real_table, real, twin, real_side.unit)
        del real_table
    counted = {name for name, equal in twin.identifiers + twin.details + twin.elements if equal}
    persons = tuple(
        column.name for column in real.plan.columns
        if column.released and column.kind == KIND_IDENTIFIER and column.name in counted
    )
    checks = (
        _check_rows(real_side, real, twin_side),
        _check_distances(real_side, real, twin_side, twin, chosen, seed),
        _check_patients(real_side, real, twin_side, seed),
        _check_identifiers(real, twin),
        _check_combinations(real_side, real, twin_side, seed),
    )
    person_column = real_names[real.plan.person] if real.plan.person >= 0 else ""
    kinds = tuple(column.kind for column in real.plan.columns)
    return Outcome(
        checks, real_side.rows, twin_side.rows, real.people, twin.people, person_column, kinds, seed,
        tuple(real.things), unanswered, persons, _noted(real, twin),
    )


def _under_the_floor() -> errors.ProfileError:
    return errors.ProfileError(
        f"The real table is under the table floor: synthtwin makes and checks twins of tables of at least "
        f"{parsing.TABLE_ROW_FLOOR:,} rows that hold a value and, where one person has several rows, at least "
        f"{parsing.TABLE_PEOPLE_FLOOR:,} people. Nothing was checked."
    )


def things_said(outcome: Outcome, most: int = 0) -> str:
    """The one line that names the columns whose names were taken as names of things on the person's answer, and asks for one more look (lane CHECK, plan P4-D681); before it, the columns of numbers, dates, times or labels in which the twin holds a text of a few real people, and what to do (plan P4-D741); '' where there is neither.

    ``most`` columns are named, then how many more; 0 names every one.
    Guarantees: a fixed function of the two; column names and counts, never
    a value. No I/O.
    """
    noted = ""
    for name in outcome.noted[:most] if most else outcome.noted:
        noted = noted + ", " + name if noted else name
    if noted:
        more = len(outcome.noted) - most if most and len(outcome.noted) > most else 0
        noted = (
            f"Look at column(s) {noted}{f' and {more} more' if more else ''}: among the numbers, dates, times or labels the twin "
            "holds a text that only a few real people have (a name, a telephone, an address, a record number, a note, a rare word). Version "
            "0.1.0 wrote such texts: make the twin again with this version. If this line comes back, empty such texts in a copy "
            "of your table and make the twin from that copy."
        )
    named = ""
    shown = outcome.things[:most] if most else outcome.things
    for name, alike, given in shown:
        held = f"{name} ({alike} different value(s) look like a name"
        held = held + (f", {given} with a common given name)" if given else ")")
        named = named + ", " + held if named else held
    if not named:
        return noted
    if len(shown) < len(outcome.things):
        named = f"{named} and {len(outcome.things) - len(shown)} more"
    return (noted + " " if noted else "") + (
        f"You answered that these columns name no person: {named}. The checks read them as names of things. Look once "
        "more before the twin leaves."
    )


def report_lines(outcome: Outcome) -> "tuple[str, ...]":
    """The checks' block for a twin's report: counts, rates, distances and verdicts, never a value.

    Guarantees: a fixed function of the outcome. Counts under 11 are
    printed (the report stays inside the protected computer). No I/O.
    """
    person = f" (person column: {outcome.person_column})" if outcome.person_column else " (no person column)"
    kinds = ""
    for wanted in KINDS:
        counted = sum(1 for kind in outcome.kinds if kind == wanted)
        kinds = kinds + (", " if kinds else "") + f"{counted} {wanted}"
    lines: "list[str]" = [
        "The twin checked against the real table, inside the protected computer.",
        f"Real table: {outcome.real_rows} rows, {outcome.real_people} people{person}. "
        f"Twin: {outcome.twin_rows} rows, {outcome.twin_people} people.",
        f"Columns read as: {kinds}.",
        f"The fresh halves: the real table split in two by person under seed {outcome.seed}.",
    ]
    for check in outcome.checks:
        verdict = "PASS" if check.passed else "FAIL"
        if not check.measured:
            verdict = "NOT MEASURED"
        lines += [f"{check.code} {check.title}: {verdict}"]
        lines += ["  " + line for line in check.lines]
    failed = ""
    for check in outcome.checks:
        if not check.passed:
            failed = failed + (", " if failed else "") + check.code
    look = things_said(outcome)
    if look:
        lines += [look]
    if failed:
        lines += [f"VERDICT: FAIL ({failed}). The twin is not released."]
    else:
        lines += ["VERDICT: PASS. Every check passed; the twin may be released."]
    return tuple(lines)


def report_text(outcome: Outcome) -> str:
    """The checks' report as text, a line each, ending with a line break."""
    return "\n".join(report_lines(outcome)) + "\n"


@dataclasses.dataclass(frozen=True)
class Released:
    """What one `release` did: the released twin's path ('' for none), the quarantined twin's path ('' for none), whether a redraw may follow, and the checks' outcome."""

    released: str
    quarantined: str
    redraw_allowed: bool
    outcome: Outcome


def quarantine_name(twin_name: str, attempt: int) -> str:
    """The name a failing twin takes in the quarantine folder: its own, marked with the attempt.

    Guarantees: a fixed function of the two; a name with no folder in
    it. Raises TypeError for a name that is not text. No I/O.
    """
    if not isinstance(twin_name, str):
        raise TypeError(_NOT_TEXT)
    stem = pathlib.Path(twin_name).stem
    suffix = pathlib.Path(twin_name).suffix
    return stem + f"-attempt-{attempt}" + suffix


def _write_report(folder: str, twin_name: str, outcome: Outcome) -> str:
    """The checks' report written beside a moved twin; its path."""
    report = pathlib.Path(folder, report_name(twin_name))
    report.write_text(report_text(outcome), encoding="utf-8", newline="\n")
    return str(report)


def _one_file(first: pathlib.Path, second: pathlib.Path) -> bool:
    """Whether two validated paths name one file: the same resolved path, or, both standing, one file by the file system's identity (a link, or another spelling a case-blind volume reads as the same)."""
    here = pathlib.Path(f"{first}")
    there = pathlib.Path(f"{second}")
    if f"{here}" == f"{there}":
        return True
    return here.exists() and there.exists() and here.samefile(there)


def _refuse_an_input(target: pathlib.Path, real_path: str, twin_path: str) -> None:
    """Refuse a report place that is the real table or the twin, or a link to either: the report never writes over what it read (the batch 4w Codex review, item 9)."""
    for given, what in ((real_path, "the real table"), (twin_path, "the twin")):
        if _one_file(target, validate_local_path(given, purpose="input")):
            raise ValueError(
                f"The checks' report would be written over {what} ({target}): name another file for the report."
            )


def report_place(real_path: str, twin_path: str, report: str = "") -> pathlib.Path:
    """Where `main` writes the checks' report, validated before anything is read (the batch 4w Codex review, item 9).

    ``report``, or else beside the twin under `report_name`. The place
    passes the locality gate first (`validate_local_path`: a web,
    network or Windows device form is refused before any file system
    call), then is refused where it is the real table or the twin, or a
    link to either (`_refuse_an_input`). Raises PathValidationError for a
    place or an input the gate refuses, ValueError for a place that is an
    input. Reads only whether the paths stand.
    """
    twin = pathlib.Path(twin_path)
    wanted = report if report else str(pathlib.Path(str(twin.parent), report_name(twin.name)))
    target = validate_local_path(wanted, purpose="report")
    _refuse_an_input(target, real_path, twin_path)
    return target


def _move(source: str, target: str) -> None:
    """Move a file to a new name, refusing to move over a file already there."""
    if pathlib.Path(target).exists():
        raise ValueError(
            f"A file is already at {target}: nothing is moved over another file. Move it away, then run again."
        )
    pathlib.Path(source).replace(target)


def release(
    real_path: str,
    twin_path: str,
    release_folder: str,
    quarantine_folder: str,
    *,
    attempt: int = 0,
    person: str = "",
    identifiers: "tuple[str, ...]" = (),
    not_identifiers: "tuple[str, ...]" = (),
    seed: int = DEFAULT_SEED,
    plan: "Plan | None" = None,
    first_row: str = reading.FIRST_ROW_NAMES,
    small_tables_refused: bool = True,
) -> Released:
    """Check a twin, then move it: into the release folder when every check passes, into the quarantine folder when one fails.

    THE QUARANTINE AND THE REDRAWS. A twin that fails is moved into
    ``quarantine_folder`` under `quarantine_name` (its name marked with
    ``attempt``), its check report beside it, and never into
    ``release_folder``. ``redraw_allowed`` says whether the caller may
    draw a new twin and call again with the next attempt: while
    ``attempt`` is under `REDRAWS_MOST`, so a run makes at most
    `REDRAWS_MOST` redraws before it stops. A twin that passes is moved
    into ``release_folder`` under its own name, its report beside it.
    The two folders are made, readable by their owner alone, where they
    do not exist. The other arguments are `run_checks`'s.

    Guarantees: a twin that failed a check is never moved into the
    release folder, and nothing is moved before its checks finish. THE
    PLACES FIRST (the batch 4w Codex review, item 9): both folders pass
    the locality gate before any file system call is made on them, and
    neither report the run may write is the real table or the twin.
    Raises ValueError, in words, when the two folders are one, when
    ``attempt`` is past `REDRAWS_MOST` or under 0, when a report would be
    written over an input, or when a file is already at a name a move
    would take; errors.ProfileError and PathValidationError as
    `run_checks` does; OSError where a move or a write fails.
    """
    if attempt < 0 or attempt > REDRAWS_MOST:
        raise ValueError(f"A run makes at most {REDRAWS_MOST} redraws; attempt {attempt} is not one of them.")
    released = validate_local_path(release_folder, purpose="release folder")
    quarantined = validate_local_path(quarantine_folder, purpose="quarantine folder")
    if _one_file(released, quarantined):
        raise ValueError("The release folder and the quarantine folder are one folder. Name two different folders.")
    name = pathlib.Path(twin_path).name
    for folder, written in ((released, name), (quarantined, quarantine_name(name, attempt))):
        _refuse_an_input(pathlib.Path(f"{folder}", report_name(written)), real_path, twin_path)
    outcome = run_checks(
        real_path,
        twin_path,
        person=person,
        identifiers=identifiers,
        not_identifiers=not_identifiers,
        seed=seed,
        plan=plan,
        first_row=first_row,
        small_tables_refused=small_tables_refused,
    )
    if outcome.passed:
        pathlib.Path(release_folder).mkdir(mode=0o700, parents=True, exist_ok=True)
        target = str(pathlib.Path(release_folder, name))
        _move(twin_path, target)
        _write_report(release_folder, name, outcome)
        return Released(target, "", False, outcome)
    pathlib.Path(quarantine_folder).mkdir(mode=0o700, parents=True, exist_ok=True)
    held = quarantine_name(name, attempt)
    target = str(pathlib.Path(quarantine_folder, held))
    _move(twin_path, target)
    _write_report(quarantine_folder, held, outcome)
    return Released("", target, attempt < REDRAWS_MOST, outcome)


def main(argv: "list[str] | None" = None, *, small_tables_refused: bool = True) -> int:
    """Run the checks from the command line; return 0 when every check passed, 3 when one failed, 1 when a file could not be read or written, 2 for options that cannot be used.

    ``small_tables_refused``, keyword only and INTERNAL, is
    `run_checks`'s: True, the default and the only value a typed command
    runs with; no option or environment variable sets it.

    Guarantees: prints the report and writes it (beside the twin, or at
    ``--report``; beside the moved twin with ``--release-to`` and
    ``--quarantine``); never prints a value of either table; the
    report's place is validated before either table is read
    (`report_place`), and a place that the locality gate refuses or
    that is the real table or the twin is an option that cannot be used
    (2), nothing read or written.
    """
    parser = argparse.ArgumentParser(
        prog="python -m synthtwin.twin_checks",
        description=(
            "Check a twin against its real table, inside the protected computer, before the twin is shared: "
            "exact row copies, nearest-record distances, copied patients, identifiers and dates, and rare "
            "combinations. Prints counts, rates and a verdict, never a value of either table."
        ),
    )
    parser.add_argument("real", help="the real table's file (CSV or workbook)")
    parser.add_argument("twin", help="the twin's file")
    parser.add_argument("--person", default="", help="the real table's person column, by name")
    parser.add_argument(
        "--identifier", action="append", default=[], help="a column that is an identifier (may be given more than once)"
    )
    parser.add_argument(
        "--not-identifier",
        action="append",
        default=[],
        help="a column you answered is no identifier (may be given more than once)",
    )
    parser.add_argument("--seed", default=str(DEFAULT_SEED), help="the whole number that splits the real table in halves")
    parser.add_argument(
        "--first-row", default="names", choices=["names", "data"], help="how the real table's first row reads"
    )
    parser.add_argument("--report", default="", help="where to write the report (default: beside the twin)")
    parser.add_argument("--release-to", default="", help="move a twin that passes into this folder")
    parser.add_argument("--quarantine", default="", help="move a twin that fails into this folder")
    options = parser.parse_args(argv)
    seed_text = f"{options.seed}"
    if not _all_figures(seed_text):
        print("The seed must be a whole number in figures, such as 1.", file=sys.stderr)
        return 2
    if bool(options.release_to) != bool(options.quarantine):
        print("Give --release-to and --quarantine together, or neither.", file=sys.stderr)
        return 2
    first_row = reading.FIRST_ROW_NAMES if options.first_row == "names" else reading.FIRST_ROW_DATA
    seed = int(seed_text)
    identifiers = tuple(f"{name}" for name in options.identifier)
    not_identifiers = tuple(f"{name}" for name in options.not_identifier)
    try:
        if options.release_to:
            done = release(
                f"{options.real}",
                f"{options.twin}",
                f"{options.release_to}",
                f"{options.quarantine}",
                person=f"{options.person}",
                identifiers=identifiers,
                not_identifiers=not_identifiers,
                seed=seed,
                first_row=first_row,
                small_tables_refused=small_tables_refused,
            )
            print(report_text(done.outcome), end="")
            print(("Released: " + done.released) if done.released else ("Quarantined: " + done.quarantined))
            return 0 if done.outcome.passed else 3
        try:
            target = report_place(f"{options.real}", f"{options.twin}", f"{options.report}")
        except ValueError as refused:
            print(f"{refused}", file=sys.stderr)
            return 2
        outcome = run_checks(
            f"{options.real}",
            f"{options.twin}",
            person=f"{options.person}",
            identifiers=identifiers,
            not_identifiers=not_identifiers,
            seed=seed,
            first_row=first_row,
            small_tables_refused=small_tables_refused,
        )
        text = report_text(outcome)
        pathlib.Path(f"{target}").write_text(text, encoding="utf-8", newline="\n")
        print(text, end="")
        print(f"The report: {target}")
        return 0 if outcome.passed else 3
    except (errors.ProfileError, PathValidationError, ValueError, OSError) as failed:
        print(f"{failed}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
