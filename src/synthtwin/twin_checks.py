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
  other person would come to by chance, or not in that order, each
  different value of a person drawn once (`_check_lists`, `_drawn_once`,
  plan P4-D787).
- C4, identifiers and dates: a twin cell of an identifier column equal
  to a real one of that column, read as one key (`parsing.merged_key`),
  a short list of persons' names among them (`a_listed_detail`) -- but
  a placeholder more than ten people share (a minus sign and at most
  three figures, a data warehouse's `-1`: the owner's ruling of
  2026-11-28, `_placeholders`), whose twin cells are counted apart; in a
  column answered an identifier, or described as record numbers, whose
  cells are words, a long number that stands among the words of a real
  one, a postal code, a lot or a latitude, however many people share it
  (`_runs_held`, plan P4-D759); in any other column, whatever was
  answered of it, a postal code or a pair of coordinates that a real
  cell writes as one, however many people share it, and five figures
  whose form may be a postal code's or another code's (`Briarford,
  93171`, `LIPID PANEL, 80061`), unless the person said that the column
  holds codes (`_places_held`, plan P4-D760); an
  age past 90 in a column named as an age; a text cell holding a
  person's details (the product's readers of names, telephone numbers,
  record numbers and addresses) equal to a real cell that 1 to 10
  people hold (a whole value eleven people share is what a description
  may publish: release 37), or holding one of the names or numbers of
  any such real cell in other words (`elements`); in a column of words,
  two of them beside each other that 1 to 10 people write near each
  other, though more write each (`Maria` and `Brisk`; `_pairs_of_few`,
  plan P4-D755), in a column of lists item by item, but for two words
  of a catalogue's own entries (`_own_words`, plan P4-D781); a street
  address, read whole and in whatever words, that 1 to 10 people have,
  more often than chance makes one in a town as full as the real one
  (`_homes_met`, plan P4-D782); and rare real dates
  (held by 1 to 10 people) written into the twin more often than a
  fresh draw writes them (a made-up day landing on a real calendar day
  by chance is the fresh draw's too), a date read at its calendar day
  wherever the real cell has no clock, and in both tables where none of
  the twin's cells has one (`_hour_left_out`, plan P4-D777).
- C5, rare combination: twin rows that hold a combination of the
  quasi-identifier columns (every label column, every column of numbers
  of few levels, the whole year of an age, the first three characters
  of a place) that only one real person holds; in a table of several rows
  a person, of the columns that say something of the person (`_alike`)
  and stay with them from row to row (`_comes_and_goes`, plan P4-D778).
  Which columns these are is settled once, on the real table.

A COLUMN THAT THE TWIN LEAVES EMPTY OR WRITES OTHERWISE, `85 kg` for
`85`, is no reason to find nobody (`_written_otherwise`, plan P4-D777):
C1, C2 and C5 are then asked once more without it, and the twin is
refused where either look refuses.

AN AGE OF 90 OR MORE IS `90` IN THE TWIN, an age or a number that few
people hold the one its description gives in its place. So C1, C2, C3 and
C5 read both tables as the twin writes them, by the describing step's own
readers (`_read_as_written`, plan P4-D780): a real patient of 97 written
again as `90` is an equal row, and `90`, which one real patient has as it
stands, is no rare age because every old patient of the twin has it. C4
looks for what the table itself holds and reads its cells as they stand.

THE PERSON'S ANSWERS (lane CHECK, plans P4-D680 to P4-D683). `Lactated
Ringers` has the form of a person's name, and a check that refused every
twin of a table of medicines would soon be read by nobody. So C4 believes
three things together: what the person answered of a column, in the
questions file bound to this very table (`answers_about`); whether its
name-like values hold common given names, titles, degrees or initials
(`_names_persons`); and how many people hold a value. A column of persons
is an identifier whatever was answered, and so is one whose values are one
person's each; no answer frees a postal code that its form tells, in a
column of its own or in a text, and the answer `code` alone frees five
figures that may be one or another code (`_places_in`). In a column of names of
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
C4's identifiers, ages and details allow none; of the long numbers among
a record number's words and of the places of any other column, one made
from the description alone may meet as many as chance makes
(`_by_chance`).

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
import typing

from synthtwin import asking, chain, date_counts, errors, given_names, inside_text, parsing, reading, taxonomy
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
# ...and how many of them say which formats of a day are worth trying (`_written_days`).
_OPENING = 30
# What a column of dates is written in where each cell is a month alone (`_a_month_alone`).
_MONTHS_ALONE = "months alone"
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
# From this many of a hundred people on whose rows would have to change, the report says that the twin's rows a person are
# not the real table's (`rows_said`, plan P4-D772): no verdict, a line beside the two tables' people. The good twins of 25
# tables measured had 13 at most; the two that had lost their patients' rows, 58 and 65.
ROWS_APART_SAID = 30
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
# ...and those between the groups of a telephone number in a remark, a stroke none of them (`_numbers_of_one`).
_MARKS_OF_A_TELEPHONE = " -.()"
# What a text typed in a column of values stands among (`_among`), as a line of C4 names it.
AMONG_NUMBERS = "numbers"
AMONG_DATES = "dates"
AMONG_TIMES = "times"
# ...and one cell in how many may be a text in a column of nothing but values (the share the describing step reads
# numbers and dates by, `minimum_parse_rate`).
TEXTS_ONE_IN = 100
# A column of short numbers (`_long_numbers_among_short`): so many of 1,000 of its cells have so many figures at most.
SHORT_SHARE = 995
_SHORT_FIGURES = 5
# A column of remarks (`_in_sentences`): half of its values have so many words or more; and past how many words the longer
# ones are judged together (`_remarks_by_chance`).
REMARK_WORDS = 4
REMARK_WORDS_MOST = 40
# Two words of a remark that few people write near each other (`_pairs_of_few`): how many letters each has at least, for a
# made-up word of one or two is a real one by chance; the letters and the stops of a plain word (`_words_placed`).
BESIDE_LETTERS = 3
# A column of lists may be a catalogue of names of things (`Radial Fracture, type 1`), and which words are its own (`_own_words`):
# one in so many of its entries holds no word but those of entries that more than `RARE_HOLDERS_MOST` people have, and an
# entry that so many people have is no patient's own.
OWN_ENTRIES_ONE_IN = 4
ENTRY_PEOPLE_LEAST = 3
# More words than any cell has: in a column none of whose cells was read for two words before it was known as one of lists.
_EVERY_CELL = 1 << 30
_SMALL_LETTERS = "abcdefghijklmnopqrstuvwxyz"
_ENDS_A_WORD = ".,;:!?"
# The places a real column's words are counted in before its twin is read, a power of two (`_often_written`), and how many
# different pairs of a twin's column are held at once: a column with more is marked in a map of bits, and sought in the real
# one again (`_pairs_marked`, `_marked_of_few`, plans P4-D768 and P4-D769).
_BESIDE_PLACES = 1 << 22
BESIDE_SOUGHT_MOST = 1000000
_BESIDE_BITS = 1 << 28
_BESIDE_COUNTED_MOST = 1 << 25
_BESIDE_SHARES_MOST = 4
_BESIDE_MIXED = 0x9E3779B97F4A7C15
# The rows whose different cells are held at once while a column is read for that.
_ROWS_AT_ONCE = 200000
# The units a result of seven figures or more is counted in (`_a_long_result`), a slash and what it is counted by after
# them or not (`copies/mL`). `cell` is none: it is a telephone's word.
_COUNTED_IN = frozenset({"u", "iu", "miu", "ui", "unit", "units", "cells", "copies", "cfu"})
# The marks that open or close a text and say nothing of it (`_marks_off`): `(+13195550142)`, `1.250.000,50.`.
_OPENS_A_TEXT = " ([{\"'"
_CLOSES_A_TEXT = " .,;:!?)]}\"'"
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
# A number and a word of years that are a whole cell and may count a length of time (`_years_and_no_more`).
_A_LENGTH_OF_TIME = frozenset({"0y", "0yr", "0yrs", "0year", "0years"})
# How many figures a number has at least that is sought in the columns beside its own (`_marks_of`): a telephone with its area.
_TOLD_FIGURES = 10
# The figures of a number the report prints exactly that is one person's where so few have it (`_printed_of_few`).
EXACT_FIGURES = 12
# THE LINES OF A TWIN'S REPORT THAT SAY HOW IT WAS MADE (`rendering.report`), each whole, `#` for every number in it: what stands there is nobody's (`_of_the_run`).
_LINES_OF_THE_RUN = frozenset({
    "Seed: #.",
    "has # row(s) and # column(s), in the description's own",
    "Your table holds # record(s) with nothing in them",
    "This twin has # such cell(s), in these columns:",
    "  The twin holds # value(s) and # cell(s) with no value, counted from its own",
    "  cells; the description records # and #.",
    "  synthtwin MADE UP all # of this column's present value(s).",
    "  synthtwin MADE UP # of this column's # present value(s):",
    "  synthtwin wrote # of this column's # present value(s) from the record",
    "  table's own rarer values. The other # are value(s) your",
    "  their counts instead. The other # are value(s) your",
    "  place. The other # were built from the facts your",
    "  The twin WRITES # of these cells the way your table",
    "  # as empty cells; which is which",
    "  The two groups below are two groupings of the same # cell(s) --",
    "    # cell(s) with nothing written in them",
    "    # cell(s) whose spelling is not named here:",
    "    # cell(s) whose reason is not named here:",
    "    nothing was written there: # cell(s)",
    "    a value you named with --missing-value: # cell(s)",
    "    a number this column used as a stand-in for 'no value': # cell(s)",
    "    a code such as NA that reads as 'no value': # cell(s)",
    "    a date this column used as a stand-in for 'no value': # cell(s)",
})
# ...and its two lines that open with a spelling of the table, which is not the run's: what stands between it and the count, and behind the count to the line's end.
_COUNTS_BEHIND_A_VALUE = {
    ": ": frozenset({" cell(s) -- the twin writes this spelling in all of them"}),
    " in ": frozenset(
        f" row(s): {decision}, because {reason}"
        for decision in ("counted as 'no value'", "kept as a number")
        for reason in (
            "far outside the rest of the column, and in enough rows to be a convention rather than a reading",
            "inside the range the rest of the column covers, so it reads as an ordinary value",
            "in too few rows to be a convention, and removing it would throw away a real reading",
            "there are too few other values in this column to judge it against",
            "you named it with --keep-value",
        )
    ),
}
# ...how long such a line may be, and how far from a number the quotes of a column's name are sought.
_LINE_OF_THE_RUN_MOST = 400
_NAME_WITHIN = 400
# How a web address may open in a column of them, its marks set aside (`_told_here`).
_OPENED = ("", "https", "http", "www", "httpswww", "httpwww")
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
# C4: the words of a key's name that say a family, an employer or what one person gave, bore or received, besides those
# the product's own lists of persons hold: a number under one of them stays an identifier however many people share it
# (`_named_as_a_number_alone`), for Safe Harbor's list speaks of relatives, employers and household members too.
KEPT_NUMBER_WORDS = frozenset({
    "familia", "famille", "familie", "pedigree", "kindred", "kinship", "couple", "donor", "recipient", "carer", "company",
    "workplace", "school", "implant",
})
# How many of the numbers many people share have to be written alike before one that few people hold is one of theirs
# (`_shared_numbers`): one such number, a `999999` for nothing, makes no other of six figures one.
SHARED_ALIKE = 3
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
# its few people's own where chance would make a list so improbable in fewer
# twins than this, one in a thousand (`_lists_of_one`); and how many lists
# are asked that, at most.
LIST_ITEMS_LEAST = 3
LIST_ITEMS_SHORT = 4
LIST_CHANCE = 0.001
# ...and where chance makes it only because each different value of a patient is drawn once, however often it stands, it is
# a copy all the same if his values come in the same order and chance would make fewer pairs than this of the real people
# themselves share so long an order (`_drawn_once`, plan P4-D787): one in 40, and a twin of as many people meets one in 20.
# How often chance does is counted as far as so many pairs of them part at a place (`_parted`).
RUN_CHANCE = 0.025
RUN_PAIRS_LEAST = 10
# The longest round that is looked for in a course whose values come back (`_ln_of_the_rest`), in values; and how many must
# come back as one foretells for it to be one.
ROUND_MOST = 100
ROUND_LEAST = 2
# ...how freely a person comes to a value that nobody like them has
# (`_from_people_alike`): at the share of all people who hold it, at a quarter
# of that or at a sixteenth, one as likely as another; how many people nearest
# to a list are asked so, and among how many of all people those like each of
# them are sought; how small a part of that line all the people may add
# together whose chance is read no closer, one in a hundred; and the
# logarithms of 2 and of twice pi.
WRITTEN_RATES = (1.0, 0.25, 0.0625)
# ...and by how many of a column's steps, up or down, a real person's list of
# numbers is moved to read how often two people's meet (`_a_step_on`).
LIST_STEPS_MOVED = 12
LIST_NEAR_MOST = 32
LIST_ALIKE_AMONG = 2000
LIST_CHANCE_SLIGHT = 100
_LN_2 = 0.6931471805599453
_LN_2_PI = 1.8378770664093453
# ...the share of the values of a column, in thousandths, that follow from
# the one on the person's row before where it only counts rows.
COUNTED_NEXT = 980
LISTS_ASKED_MOST = 100
# ...and the columns read, at most, as numbering a person's stays: more than a
# hospital's table has, and past them the ones of the longest lists stay,
# whatever place they stand in (plan P4-D780: the third of three was not read).
STAY_COLUMNS_MOST = 6
# ...of whose numbers one in so many may stand on two people's rows.
STAYS_SHARED_ONE_IN = 10
# C3, C5: how much more alike the rows of one person are than rows of two,
# in thousandths, for a column to say something of the person, read on
# every person of two rows or more and all of their rows.
OF_THE_PERSON_SHARE = 250
# C5: the rows a person, on average, from which a table is a list of rows
# about each person and its columns are told apart so.
LISTED_ROWS_LEAST = 5
# C3, C4: a date column whose real cells hold an hour, one in so many of them or more, and whose twin's cells hold none is
# read at its calendar day in both tables (`_hour_left_out`).
HOURS_ONE_IN = 100
# C1, C2, C5: a column in which fewer than one cell in so many of the twin's are what the real table's are, value for value, is
# written otherwise there (`_written_otherwise`).
ALIKE_ONE_IN = 2
# C2: how many bits of a number's code make the place at which that is asked of it, an eighth of a standard unit (`_codes_otherwise`).
_PLACE_CODE_BITS = 8
# C5: the splits of the people a table of several rows a person is read at
# again where one split fails the twin.
COMBINATION_SPLITS = 5
# ...and its last look (`_mixed_freely`): how many times what a twin's own
# mixing makes its people may hold such combinations beyond a fresh half's,
# all of them together, and any one; and how seldom chance passes the count
# allowed any of them. MEASURED on 20 honest twins of four invented clinics:
# at most 1.7 times all together, chance's part in it, and no one combination
# above one time and a half.
MIXED_ALL_TIMES = 2.0
MIXED_ONE_TIMES = 1.5
MIXED_ONE_TAIL = 0.0001
# ...and how many times as many as those of its people tell who hold every fact of a combination but one (`_all_but_one`). MEASURED on 175 honest twins of nineteen invented tables: twice as many are enough for 172; the three others, up to 2.3 times, are refused.
BESIDE_TIMES = 2.0
# C5's second look reads a number the twin writes nowhere as one it writes, in a column where such numbers stand on one real row in this many at most (`_as_the_twin_writes`). MEASURED on the same twins: on one row in five at most.
UNWRITTEN_ONE_IN = 2
# ...and sets each column's shares right so many times over where it counts the real people as often as the twin writes their facts (`_weighed`); measured: after five rounds the rate is that of thirty.
WEIGHED_ROUNDS = 5
# C4: the most words a person's name has, and the fewest characters a record
# number, to be sought in the twin's columns that do not hold them.
ELSEWHERE_WORDS_MOST = 8
ELSEWHERE_FIGURES_LEAST = 6
# C4: the weeks a date is moved by, back and on, to read what chance makes
# of dates like it: a column's (`_dates_moved`), a text's (`_dated_met`).
WEEKS_MOVED = 4
TEXT_WEEKS_MOVED = 12
# ...and a whole patient's dates (C3, `_a_week_on`), a year of weeks, for the rarer a course the fewer meet; and how
# seldom chance passes the count allowed there, read at some ten numbers of patients who share a course.
SET_WEEKS_MOVED = 52
SET_TAIL = 0.005
# ...and what stands for a date that a row lacks, among days counted from a person's first (`_courses`).
_NO_DAY = -1.0
# ...and how many times as many must meet a real text on the same day of other
# months or years for a column's dates to be one calendar's (`_calendars`).
CALENDAR_TIMES = 3

# C4: how many times as often as at the houses next door chance may give a twin's people a street address of a few real people, and
# how many of its addresses are read for that (`_homes_met`). MEASURED on some 3,000 second samples of twenty invented towns, dense
# and scattered, families and single houses: none refused, but where a few large houses stand alone, one in fifteen.
HOMES_TIMES = 3.0
_HOMES_READ = 20000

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


def _day_in(text: str, name: str) -> "DateRead | None":
    """A cell read in one of the formats the product reads and writes (`parsing.parse_datetime`: `29/06/2022`, `06-NOV-22`, `20220629140500`), as `read_date` spells it; None where it is not written so, or says no day."""
    found = parsing.parse_datetime(text, name)
    return read_date(found[0]) if found is not None and len(found[0]) >= 10 else None


def _formats_of(cells: "list[str]", asked: bool = False) -> "list[str]":
    """The names of the product's formats that may read the cells: every layout one of the cells may be written in (`parsing.layouts_of`; first, since a layout also says how its days are cut short, `_cut_short`), then those with a name of their own; where the person was ``asked`` and answered dates, the day of the year too (`2023-076`), which nothing tells from a record number."""
    names: "list[str]" = []
    for cell in cells:
        for layout in parsing.layouts_of(cell) + (parsing.ask_first_layouts_of(cell) if asked else ()):
            name = parsing.layout_format(layout)
            if name not in names:
                names += [name]
    return names + [name for name in parsing.DATE_FORMATS if name not in names]


def _written_days(read: "list[str]", asked: bool = False) -> str:
    """The format in which `READING_SHARE` of a column's cells are days, the one that reads the most of them; '' where none does.

    `read_date` knows a day as this country and the standard write it. A
    column of `29/06/2022`, `03.08.2022` or `06-NOV-22` was read as one of
    texts, and no rule of dates ever saw a real patient's day copied into it.
    One format for the whole column, as the describing step reads it:
    `_OPENING` cells spread over it say which are worth trying on the rest.
    """
    opening = [read[at] for at in _spread_places(len(read), _OPENING)]
    best = ""
    most = 0
    for name in _formats_of(opening, asked):
        if 2 * sum(1 for cell in opening if _day_in(cell, name) is not None) < len(opening):
            continue
        days = sum(1 for cell in read if _day_in(cell, name) is not None)
        if days > most:
            best, most = name, days
    return best if most * 1000 >= READING_SHARE * len(read) else ""


def _a_month_alone(text: str) -> "DateRead | None":
    """A month with its year and no day, or a quarter, read as the first day of it and spelled without one: `2019-03`, `03/2019`, `Mar 2019`, `2019-Q1`, the day said to be unknown (`UN-MAR-2019`, `UNK-03-2019`) or not; None for any other cell."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    parts = _pieces(text.strip().replace("/", "-").replace(".", "-").replace(" ", "-"), "-")
    if parts and parts[0] in parsing.LAYOUT_UNKNOWN_MARKERS:
        parts = parts[1:]
    if len(parts) != 2:
        return None
    year, month = (parts[0], parts[1]) if len(parts[0]) == 4 and _all_figures(parts[0]) else (parts[1], parts[0])
    if len(year) != 4 or not _all_figures(year) or not parsing.LAYOUT_FIRST_YEAR <= int(year) <= parsing.LAYOUT_LAST_YEAR:
        return None
    if len(month) == 2 and month[:1] in ("Q", "q") and "1" <= month[1:] <= "4":
        number = 3 * int(month[1:]) - 2
    elif len(month) < 3 and _all_figures(month):
        number = int(month)
    else:
        named = parsing.month_of_name(month)
        number = int(named) if named is not None else 0
    if not 1 <= number <= 12:
        return None
    return DateRead(f"{int(year):04d}-{number:02d}", _day_number(int(year), number, 1), -1)


def _cut_short(cell: str, written: str) -> str:
    """What a cell says of its day where it is written as the column's layout is (``written``), cut after a field or with the day marked as unknown (`parsing.layout_truncations`: `2022062914` among `20220629140500`, `UN-MAR-2019` among `17-MAR-2019`): `2022-06-29 14`, `2019-03`; '' where it is no such cell."""
    for name in parsing.layout_truncations(written) if written else ():
        items = parsing.partial_items(name)
        said = parsing.layout_partial_reading(cell, items) if items is not None else None
        if said is not None:
            return said
    return ""


def _date_among(cell: str, written: str) -> "DateRead | None":
    """A cell of a column of dates: a day in the column's own format (``written``; a month alone where that is `_MONTHS_ALONE`), as `read_date` reads one, in another format that has a name (`4 Mar 2031`), or in the column's layout cut after the day. None for a text, and for a month among days (`_a_day_in_part`)."""
    found = _a_month_alone(cell) if written == _MONTHS_ALONE else _day_in(cell, written) if written else None
    if found is None:
        found = read_date(cell)
    for name in parsing.DATE_FORMATS:
        if found is not None:
            return found
        found = _day_in(cell, name)
    if found is None:
        said = _cut_short(cell, written)
        return read_date(said[:10]) if len(said) >= 10 else None
    return found


def _a_day_in_part(text: str, written: str) -> bool:
    """Whether a text among a column's days is a month alone, as the step that writes the twin makes them up where more than `RARE_HOLDERS_MOST` people write one so: `03/2019`, `3-2019`, or the column's layout without its day (`_cut_short`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    bare = text.strip()
    a_month = bare[-5:-4] in ("/", "-") and _all_figures(bare[:-5]) and _a_month_alone(bare) is not None
    return a_month or len(_cut_short(text, written)) == 7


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
            left = left + (" " + word)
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
            kept = kept + (" " + word)
    return kept[1:]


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
    codes; ``measured``: that they are measurements; ``dated``: that they are
    dates. What the check then made of its values: ``pairs``, two numbers in one
    cell, which show no day (`_two_numbers_a_cell`); ``things``, names of
    things (`_released_kind`), and ``code_lengths``, the lengths at which its
    one-word values are codes though a few read as serial numbers
    (`_lengths_of_codes`), and ``code_forms``, the forms all of which do and
    many people share (`_forms_of_codes`). ``part``: C5's combinations read the column, IN EITHER TABLE, settled once
    on the real one (`_of_the_combination`); ``fact``: false where it would and says nothing of the person
    (`_alike`), or, ``passing``, comes and goes on their rows (`_comes_and_goes`); ``fine``: it is a number of many values and
    does, a weight or a score, so C5's whole facts read it (`_whole_facts`);
    ``typed``: what its cells are where they are values and read as labels or
    texts, `numbers` or `times`, and ``form``, the form half of them wear
    (`_typed_values`), so a text among them is read as one among numbers is;
    ``remarks``: an identifier by its values alone, nearly each row one
    person's own, whose values are sentences (`_in_sentences`), and
    ``sentences``, the same of a column nobody was asked about;
    ``written``: the format a column of dates is written in, where
    `read_date` does not read it (`_written_days`).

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
    part: bool = False
    fact: bool = True
    passing: bool = False
    fine: bool = False
    typed: str = ""
    form: str = ""
    remarks: bool = False
    sentences: bool = False
    dated: bool = False
    written: str = ""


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
    # Where C4 failed: the columns of remarks or other words nobody answered
    # about in which the twin holds a real one (`_look_again`; plan P4-D748).
    remarked: "tuple[str, ...]" = ()
    # Where C4 failed: the columns in which the twin writes a real postal code
    # or a real pair of coordinates (`_places_met`; plan P4-D760).
    placed: "tuple[str, ...]" = ()
    # ...and those in which it writes numbers that may be postal codes and no more, which the answer `code` frees.
    perhaps: "tuple[str, ...]" = ()
    # How far the twin's people are from the real ones in their numbers of rows (`_rows_apart`; plan P4-D772).
    rows_apart: "tuple[int, int, int]" = (0, 0, 0)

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
    identifier); dates, however they are written (`_written_days`), then numbers,
    on `READING_SHARE` of the present
    cells read (`KIND_SAMPLE` of them, spread evenly; a column of
    numbers named as an age is an age); labels of at most
    `LABEL_LEVELS_MOST` different values, save an identifier where
    `DETAILS_SHARE` of them hold a person's details (`a_listed_detail`;
    unless answered no identifier); an identifier where
    `DETAILS_SHARE` of the different present cells read hold a person's
    details (dates where they are months alone, `_of_details`), or where the different values cover `KEY_LIKE_SHARE` of the
    present cells (both unless answered no identifier); text otherwise. A
    column answered a code whose values are one person's each is an
    identifier before all this (`_one_persons_each`).
    """
    name = column.name
    if column.kind:
        return column
    place = taxonomy.named_as_a_place(name)
    present = [cell for cell in cells if not parsing.is_missing_text(cell)]
    read = [present[at] for at in _spread_places(len(present), KIND_SAMPLE)]
    written = _written_days(read, True) if column.dated else ""
    if written:
        return dataclasses.replace(column, kind=KIND_DATE, written=written)
    # ...NO WORD OF THE PERSON'S FREES A POSTAL CODE (lane CHECK, plan P4-D683; HIPAA) OR, UNDER A KEY'S NAME, A NUMBER
    # EACH PERSON HOLDS ALONE: typed with the run or saved in the questions file, one rule (the review of 0.1.1, item 6).
    free = (not column.not_identifier or (place and _holds_postal_codes(name, cells))
            or (named_as_an_identifier(name) and _one_persons_each(cells, units)))
    if free and named_as_an_identifier(name) and not (
        (column.coded and _a_catalogues_number(name, cells, units)) or (column.released and _a_staffs_code(name, cells, units))
    ):
        return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)
    if not present:
        return dataclasses.replace(column, kind=KIND_LABEL)
    if column.coded and _one_persons_each(cells, units):
        # ...A CODE EVERY PATIENT HOLDS ALONE NUMBERS THE PATIENT, whatever its name and the answer say.
        return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)
    dates = 0
    numbers = 0
    for cell in read:
        if read_date(cell) is not None:
            dates += 1
        elif read_number(cell) is not None:
            numbers += 1
    if dates * 1000 >= READING_SHARE * len(read):
        return dataclasses.replace(column, kind=KIND_DATE)
    written = _written_days(read)
    if written:
        return dataclasses.replace(column, kind=KIND_DATE, written=written)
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
    # ...what settles whether the column names persons is read from all over it (plan P4-D780): the first 400 different
    # values were other words where a table's oldest rows held them, and its names were compared with nobody's.
    different = [*{cell: True for cell in present}]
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
                return _of_details(column, read, place)
        return dataclasses.replace(column, kind=KIND_LABEL)
    if free:
        shown = [different[at] for at in _spread_places(len(different), DETAILS_SAMPLE)]
        details = sum(1 for cell in shown if a_persons_detail(cell))
        if details * 1000 >= DETAILS_SHARE * len(shown):
            return _of_details(column, read, place)
        if len(different) * 1000 >= KEY_LIKE_SHARE * len(present):
            # ...remarks nobody has said anything about, under no key's name (`_shared_remarks`).
            asked = column.released or column.coded or column.measured or column.dated or named_as_an_identifier(name)
            return dataclasses.replace(
                column, kind=KIND_IDENTIFIER, place=place, sentences=not asked and _in_sentences({cell: _shown_by(cell) for cell in shown}))
    return dataclasses.replace(column, kind=KIND_TEXT)


def _of_details(column: ColumnPlan, read: "list[str]", place: bool) -> ColumnPlan:
    """A column whose cells read as persons' details: an identifier, but dates where `READING_SHARE` of the cells are a month alone, its day said to be unknown or not (`UNK-03-2022`; `_a_month_alone`), which many a patient shares."""
    if sum(1 for cell in read if _a_month_alone(cell) is not None) * 1000 >= READING_SHARE * len(read):
        return dataclasses.replace(column, kind=KIND_DATE, written=_MONTHS_ALONE)
    return dataclasses.replace(column, kind=KIND_IDENTIFIER, place=place)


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
        return dataclasses.replace(column, kind=KIND_IDENTIFIER, remarks=_in_sentences(shown))
    return dataclasses.replace(
        column, kind=KIND_LABEL if short else KIND_TEXT, things=True, code_lengths=lengths, code_forms=forms
    )


def _in_sentences(shown: "dict[str, str]") -> bool:
    """Whether a column's values, each with what it shows (`_shown_by`), are remarks and no names or numbers: half of them or more have `REMARK_WORDS` words with a letter, and fewer than one in ten looks like a person's name."""
    long = sum(1 for value in shown if sum(1 for word in _name_parts(value) if _holds_a_letter(word)) >= REMARK_WORDS)
    named = sum(1 for value in shown if shown[value] in _SHOWN_NAMES)
    return 2 * long >= len(shown) and 10 * named < len(shown)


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


def postal_codes_named(name: str, cells: "list[str]") -> bool:
    """Whether a column's name says a place and its cells hold postal codes, whose every real number C4 refuses whatever was answered of it
    (`_kind_of`, `_holds_postal_codes`): asked before its twin is written (plan P4-D784). Raises TypeError for what is not text. No I/O."""
    if not isinstance(name, str):
        raise TypeError(_NOT_TEXT)
    return taxonomy.named_as_a_place(name) and _holds_postal_codes(name, cells)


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
        date = _date_among(cell, column.written)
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


# WHAT A COLUMN'S DESCRIPTION SAYS OF HOW ITS AGES AND ITS YEARS OF BIRTH STAND IN THE TWIN, and nothing else of it: a day it held
# back, or a column it counts as empty, would be blank here to checks that are to see it.
_AGES_SAID = (
    "name", "top_coded", "top_coded_words", "top_coded_bands", "top_coded_ends", "top_coded_band_values", "top_coded_common",
    "top_coded_year", "top_category_pooled", "top_category_people",
)
_POOLED = "top_category_pooled"


@dataclasses.dataclass
class _Written:
    """How one column of numbers stands in the twin where the table has it otherwise (`_written_described`, `_read_as_written`): ages, years of birth, and numbers few people have.

    ``said``: what its description says of its ages or its years of birth
    (`_AGES_SAID`), read with its decimal comma (``declared``) and the
    ``settings`` it was written under; ``joined``: its description whole and
    how the numbers few people have are joined with their neighbours in it
    (`profile.banding_of`), None where none are. Once a table is read, each
    of its spellings that stands otherwise in a twin, and how: the real
    table's (``ours``), those again by their digest, for a twin may spell 97
    as 97.0 (``numbers``), and the twin's (``theirs``); ``settled``, what the
    number of the real table's people decided of cells written by the cell
    alone. ``born``: of a column of dates some of which show an age of 90
    or more (`_born_early`), the spelling that all such dates stand as.
    """

    said: "dict[str, object]"
    declared: "dict[str, bool]"
    settings: taxonomy.Settings
    joined: "tuple[dict[str, object], tuple[bool, bool, int]] | None" = None
    ours: "dict[str, str]" = dataclasses.field(default_factory=dict)
    numbers: "dict[int, str]" = dataclasses.field(default_factory=dict)
    theirs: "dict[str, str]" = dataclasses.field(default_factory=dict)
    settled: "dict[str, str]" = dataclasses.field(default_factory=dict)
    born: str = ""


def _written_described(description: str, names: "list[str]", absent: "frozenset[str]" = frozenset()) -> "dict[int, _Written] | None":
    """Of each column (``names``) that its description writes with its ages of 90 or more as 90, its early years of birth as one year, or its numbers of few people as their neighbours', how they stand in the twin, by its place; ``absent``, the words declared to stand for nothing (`_words_for_nothing`); None where no description of this table is there (`_blocks_described`)."""
    from synthtwin import profile

    described = _blocks_described(description, names)
    if described is None:
        return None
    blocks, document = described
    said = document["settings"] if "settings" in document else None
    settings = said if isinstance(said, dict) else {}
    floor = settings["small_cell_floor"] if "small_cell_floor" in settings else None
    persons = settings["person_columns"] if "person_columns" in settings else None
    read_under = taxonomy.Settings(
        small_cell_floor=floor if isinstance(floor, int) and not isinstance(floor, bool) else parsing.DEFAULT_SMALL_CELL_FLOOR,
        declared_missing_values=tuple(sorted(absent)),
        person_columns=tuple(name for name in persons if isinstance(name, str)) if isinstance(persons, list) else (),
    )
    codes, measurements, commas = chain.declarations_read(document, None, None, None)
    found: "dict[int, _Written]" = {}
    for at, name in enumerate(names):
        block = blocks[name]
        banding = profile.banding_of(block, settings)
        if "top_coded" in block or "top_coded_year" in block or banding is not None:
            found[at] = _Written(
                {key: block[key] for key in _AGES_SAID if key in block},
                {"code": name in codes, "measurement": name in measurements, "decimal_comma": name in commas}, read_under,
                None if banding is None else (block, banding),
            )
    return found


def _age_undescribed(name: str) -> _Written:
    """A column of ages by its ``name`` where no description says how the twin writes them: every one of 90 or more, in its unit (`taxonomy.age_mark_named`), as 90."""
    said: "dict[str, object]" = {"name": name, "top_coded": taxonomy.age_mark_named(name) or taxonomy.TOP_CODE, _POOLED: 0}
    return _Written(said, {"code": False, "measurement": False, "decimal_comma": False}, taxonomy.Settings())


# The years of birth that show an age of 90 or more end here (`taxonomy.year_cutoff`, this release's 1937), in seconds: a twin writes
# whoever is born earlier as born in the last of them, the month and the day made up.
_BORN_LATER = _day_number(taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR) + 1, 1, 1) * _SECONDS_A_DAY


def _born_early(cells: "list[str]", read: _Cells) -> "_Written | None":
    """How a real column of dates stands in the twin where some of them show an age of 90 or more (`_BORN_LATER`): they are one birth to C1, C2 and C3, the latest of them, as every such age is 90; None where there is none."""
    latest = ""
    value = 0.0
    for cell, found in zip(cells, read.values):
        if found is not None and found < _BORN_LATER and (not latest or found > value):
            latest, value = cell, found
    return dataclasses.replace(_age_undescribed(""), said={}, born=latest) if latest else None


def _counted_in(table: reading.Table, written: "dict[int, _Written]") -> "tuple[list[str], list[list[str]], list[bool]] | None":
    """The real table's person columns as its description counted people in them (`profile.person_subjects`); None where no column needs them."""
    from synthtwin import profile

    needing = [written[at].settings for at in written if written[at].joined is not None]
    return profile.person_subjects(table, needing[0]) if needing else None


def _read_as_written(
    table: reading.Table, at: int, written: _Written, read: _Cells, ours: bool,
    counted_in: "tuple[list[str], list[list[str]], list[bool]] | None" = None,
) -> "list[str]":
    """A column's cells as the twin writes them: every age of 90 or more as 90, an age or another number few people have as its group's, a birth or a year of birth that shows 90 or more as one of that year (plan P4-D780).

    A TWIN WRITES EVERY PATIENT OF 90 OR OLDER AS 90, AND THE REAL TABLE HAS
    THEM AT 90, 91 AND SO ON TO 103. MEASURED on an invented clinic of 4,000
    patients, 197 of them of 90 or older and 25 of exactly 90: read as it is
    written, the real 90 was an age few people have, all of the twin's oldest
    stood on it, and C1 refused a twin that had copied nobody. And a real
    patient of 97 whose rows stood in the twin with the age 90 was no equal
    row to C1, no nearest record to C2, no course to C3 and no combination
    to C5. The same of an age of 45 or a weight of 131 that the twin writes
    as 46 or 130, because too few people have it. So these four read both
    tables so; C4, which looks for an age above 90, reads the cells as they
    are.

    ONE READER, the one that recounts a column as its description read it
    (`chain.described_cells`, `profile.banded_as_described`), and no second
    rule: ages in months, in words or in groups follow. A date of birth has
    no such reader, for its description names no day: whoever is born before
    `_BORN_LATER`. ``read``: the cells as they stand (`_read_cells`).
    ``ours``: the real table, which goes first, with its person columns
    (``counted_in``, `_counted_in`): whether a number is of too few people is
    counted there alone, and a cell of the twin that the real table holds
    stands as the real one, however it is spelled. Guarantees: the very list
    where no cell stands otherwise.
    Reads the column, and of the real table the columns its people are
    counted in.
    """
    cells = reading.column_values(table, at)
    if written.born:
        early = {cell: written.born for cell, value in zip(cells, read.values) if value is not None and value < _BORN_LATER}
        written.ours, written.theirs = (early, written.theirs) if ours else (written.ours, early)
        return _standing(cells, early)
    few = written.said[_POOLED] if _POOLED in written.said else 0
    counted = isinstance(few, int) and few > 0
    said = {**written.said, _POOLED: 0} if counted else written.said
    alone = chain.described_cells(table, at, said, written.settings, written.declared, "")
    if ours:
        whole = chain.described_cells(table, at, written.said, written.settings, written.declared, "") if counted else alone
        if written.joined is not None and counted_in is not None:
            from synthtwin import profile

            block, banding = written.joined
            joined = profile.banded_as_described(
                whole, block, table.column_names[at], banding, counted_in, (), written.settings.small_cell_floor, written.settings)
            whole = whole if joined is None else joined
        written.ours = {cell: shown for cell, shown in zip(cells, whole) if cell != shown}
        written.numbers = {digest: shown for digest, cell, shown in zip(read.digests, cells, whole) if cell != shown}
        written.settled = {one: shown for one, shown in zip(alone, whole) if one != shown}
        return _standing(cells, written.ours)
    written.theirs = {}
    for cell, digest, one in zip(cells, read.digests, alone):
        if cell in written.ours:
            one = written.ours[cell]
        elif digest in written.numbers:
            one = written.numbers[digest]
        elif one in written.settled:
            one = written.settled[one]
        if one != cell:
            written.theirs[cell] = one
    return _standing(cells, written.theirs)


def _as_it_stands(table: reading.Table, at: int, written: "dict[int, _Written]", ours: bool) -> "list[str]":
    """A column's cells as C1, C2, C3 and C5 read them, once the walks have read both tables' columns (`_read_as_written`); ``ours``: it is the real table."""
    cells = reading.column_values(table, at)
    return _standing(cells, written[at].ours if ours else written[at].theirs) if at in written else cells


def _standing(cells: "list[str]", written: "dict[str, str]") -> "list[str]":
    """The cells, each spelling that stands otherwise (``written``) as it stands; the very list where there is none."""
    return [written[cell] if cell in written else cell for cell in cells] if written else cells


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


@dataclasses.dataclass(frozen=True)
class _Whose:
    """What tells whose each row of the real table is, for the twin's rows to be told by the same (`_join_the_twin`, plan P4-D772): the words that name nobody (`_words_for_nothing`); where two or more of the patient's columns do, their places, the widest first; whether a key of any of them names a patient; and how many different keys of each one patient has at most."""

    absent: "frozenset[str]" = frozenset()
    places: "tuple[int, ...]" = ()
    every: bool = False
    most: "tuple[int, ...]" = ()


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
    # C5's combinations again, for a number read at its place (`_crowded_at_their_place`): what each row's facts but the
    # numbers fold to; each column of numbers' part, as words; and the number behind each of its digests.
    unnumbered: "list[int] | bytearray" = dataclasses.field(default_factory=list)
    numbered: "list[bytearray]" = dataclasses.field(default_factory=list)
    behind: "list[dict[int, float]]" = dataclasses.field(default_factory=list)
    # The number, in `unit`, of the one unknown person whose rows name nobody, where they are too many for one (`_nobody`); -1 for none, and in a twin.
    nobody: int = -1
    whose: _Whose = _Whose()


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
class _Homes:
    """The street addresses of one kind in a column of the real table (`_homes_held`): each, as a digest, and whether 1 to `RARE_HOLDERS_MOST` people have it; of the people whose address no more than ten others have, what share has it with one or more, read one house higher; how many have it together there, on average; and how many addresses 1 to `RARE_HOLDERS_MOST` people have, by the lengths of their words."""

    held: "dict[int, bool]"
    share: float
    together: float
    few: "dict[tuple[int, ...], int]"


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
    # Of an identifier column by its name alone that the person released, the numbers many people share (`_shared_numbers`).
    shared_sets: "dict[int, set[int]]" = dataclasses.field(default_factory=dict)
    # Of a column of numbers, the telephones and record numbers of few people typed among its short ones, by the key an identifier has (`_typed_key`).
    typed_sets: "dict[int, set[int]]" = dataclasses.field(default_factory=dict)
    # The columns whose names were taken as names of things on the person's
    # answer, with `_things_held`'s two counts.
    things: "list[tuple[str, int, int]]" = dataclasses.field(default_factory=list)
    # Of a column of names of things, its few people's texts with a date
    # (`_Things.dated`).
    dated_sets: "dict[int, tuple[dict[int, set[int]], set[int]]]" = dataclasses.field(default_factory=dict)
    # Of a date column looked at again, the fresh halves' tallies with their
    # own dates moved by whole weeks (`_dates_moved`).
    date_moved: "dict[int, list[_Tally]]" = dataclasses.field(default_factory=dict)
    # A patient of the twin holds a real one's dates, so each real patient's course is asked for (`_a_week_on`); and the courses.
    sets_doubted: bool = False
    courses: "dict[int, tuple[int, float, float]]" = dataclasses.field(default_factory=dict)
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
    # Of each column read for them, the exact ages above 89 its texts say as only an age is said, and the years of birth that show
    # one (`_old_ages_in`); most have none.
    old_ages: "dict[int, frozenset[int]]" = dataclasses.field(default_factory=dict)
    # The mark of each column of lists (`_a_list`).
    listed: "dict[int, str]" = dataclasses.field(default_factory=dict)
    # Of each column of remarks nearly each its own, the telephones and the record numbers few people have (`_numbers_told`).
    long_numbers: "dict[int, set[int]]" = dataclasses.field(default_factory=dict)
    # The numbers the report beside the twin prints that 1 to `RARE_HOLDERS_MOST` people have (`_printed_of_few`).
    printed: "set[float]" = dataclasses.field(default_factory=set)
    # Of such a column of numbers, how many figures its ordinary numbers have (`_ordinary_sizes`).
    ordinary: "dict[int, frozenset[int]]" = dataclasses.field(default_factory=dict)
    # Of each column with one, the addresses and social security numbers few people hold, as digests (`_contacts_held`).
    contacts: "dict[int, set[int]]" = dataclasses.field(default_factory=dict)
    # Of each column with one, the street addresses in its texts, by kind (`_homes_held`).
    homes: "dict[int, list[_Homes]]" = dataclasses.field(default_factory=dict)
    # Of each column where a number beside its words is mostly one person's own, those forms (`inside_text.own_forms`), the
    # numbers (`_homes_held`; plan P4-D784), and whether the twin draws the column's cells as record numbers (`_parts_met`).
    own_said: "dict[int, tuple[frozenset[str], list[_Homes], bool]]" = dataclasses.field(default_factory=dict)
    # Of each column with one, what every OTHER column of the twin is held to: the texts of few people that say who, and the
    # names and numbers in them (`_told_here`); and the identifier columns that hold addresses.
    told: "dict[int, tuple[set[int], set[int]]]" = dataclasses.field(default_factory=dict)
    addressed: "list[int]" = dataclasses.field(default_factory=list)
    # Of each column of words (`_in_words`), the places of the words that may stand in many of its rows (`_often_written`).
    often: "dict[int, set[int]]" = dataclasses.field(default_factory=dict)
    # Of each of them that holds names of things (`ColumnPlan.things`) or labels, what its cells are judged whole by and not by two
    # of their words (`_judged_whole`): how many words a text of its own has at least, the names its codes answer for, and the
    # own words of a column of lists.
    named: "dict[int, tuple[int, set[int], dict[int, int]]]" = dataclasses.field(default_factory=dict)
    # Of each column answered an identifier or described as record numbers, the long numbers that stand among the words of its
    # cells, as hashes (`_runs_held`); without a description, the names of the other columns that have some; and the columns
    # that the report beside the twin says were drawn from the inside record (`_drawn_from_the_record`), None without one.
    runs: "dict[int, set[int]]" = dataclasses.field(default_factory=dict)
    untold: "list[str]" = dataclasses.field(default_factory=list)
    drawn: "frozenset[str] | None" = None
    # Of each other column, the postal codes and the pairs of coordinates its cells write, as hashes, and apart the numbers that
    # may be postal codes (`_places_held`).
    places: "dict[int, tuple[set[int], set[int]]]" = dataclasses.field(default_factory=dict)
    # Of each column of C5's combinations (`ColumnPlan.part`), how many rows hold each of its values as those read them, and of a column
    # of texts how many hold one and how many none (`_counted`).
    facts: "dict[int, dict[int, int]]" = dataclasses.field(default_factory=dict)
    # The date columns whose cells hold an hour, one in `HOURS_ONE_IN` or more.
    hours: "set[int]" = dataclasses.field(default_factory=set)
    # Of each column of ages, of years of birth or of numbers joined with their neighbours, how they stand in the twin (`_Written`):
    # C1, C2, C3 and C5 read both tables so.
    written: "dict[int, _Written]" = dataclasses.field(default_factory=dict)
    whose: _Whose = _Whose()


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
    # ...and of every cell of the columns that ``numbers`` and ``labels`` hold the chosen rows of: how many have each code, a
    # number's at the eighth of a standard unit it lies in (`_codes_otherwise`).
    numbers_counted: "list[dict[int, int]]" = dataclasses.field(default_factory=list)
    labels_counted: "list[dict[int, int]]" = dataclasses.field(default_factory=list)
    # Each identifier column's twin cells holding one of its real placeholders (`_placeholders`), counted apart.
    placeholders: "list[tuple[str, int]]" = dataclasses.field(default_factory=list)
    # ...and its twin cells holding one of `_Real.shared_sets`, counted apart too.
    shared: "list[tuple[str, int]]" = dataclasses.field(default_factory=list)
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
    # Of each column of `_Real.contacts`, by its place: the twin's cells that hold one of them, by what they hold.
    contacts: "dict[int, dict[frozenset[int], int]]" = dataclasses.field(default_factory=dict)
    # Of each column of `_Real.homes`, by its place, where one of the twin's people has a street address of a few real people: how
    # many of theirs are one, and how many may be by chance (`_homes_met`).
    homes: "dict[int, tuple[int, int]]" = dataclasses.field(default_factory=dict)
    # ...and the same of each column of `_Real.own_said` for a number of one's own beside its words.
    own_said: "dict[int, tuple[int, int]]" = dataclasses.field(default_factory=dict)
    # Of each column, by its place: the twin's cells that hold what tells a person in ANOTHER column of the real table, by
    # what they hold (`_told_here`).
    told: "dict[int, dict[frozenset[int], int]]" = dataclasses.field(default_factory=dict)
    # Of each column of `_Real.old_ages`, by its place: the twin's cells that say such an age, one of the real column's or not.
    old_ages: "dict[int, int]" = dataclasses.field(default_factory=dict)
    # ...and of each of `_Real.long_numbers`, those that hold one of those numbers.
    long_numbers: "dict[int, int]" = dataclasses.field(default_factory=dict)
    # Of each column of remarks (`ColumnPlan.remarks`), by its place, where the twin holds a real one: its cells that do, by
    # their text, and how many of its cells have so many words; and, once the real table is read again, how many of those
    # cells chance makes, and how many it might (`_remarks_by_chance`).
    remarks: "dict[int, tuple[dict[str, int], dict[int, int]]]" = dataclasses.field(default_factory=dict)
    chance: "dict[int, tuple[int, int]]" = dataclasses.field(default_factory=dict)
    # Of each column of `_Real.often`, by its place: the twin's words that stand near each other, two and two, with how many
    # times they do (`_pairs_written`); once the real table is read again, those alone that few people write so (`_pairs_of_few`).
    beside: "dict[int, dict[int, int]]" = dataclasses.field(default_factory=dict)
    # ...and the columns with more such pairs than are held at once: a map of bits, and how many of them stand (`_pairs_marked`).
    marked: "dict[int, tuple[bytearray, int]]" = dataclasses.field(default_factory=dict)
    # Of each column of `_Real.runs`, by its place: how many of the twin's cells hold one of those numbers, how many different
    # ones they hold, how many chance would make, and in how many cells at most (`_runs_met`).
    runs: "dict[int, tuple[int, int, float, int]]" = dataclasses.field(default_factory=dict)
    # ...and of each column of `_Real.places`, the same of the places it writes, and of the numbers that may be one (`_places_met`).
    places: "dict[int, tuple[tuple[int, int, float, int], tuple[int, int, float, int]]]" = dataclasses.field(default_factory=dict)
    # The columns of `_Real.facts` that the twin leaves empty or writes otherwise (`_written_otherwise`).
    otherwise: "list[int]" = dataclasses.field(default_factory=list)
    # The date columns the twin writes without the hour the real one's cells hold (`_hour_left_out`).
    by_day: "list[int]" = dataclasses.field(default_factory=list)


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


def _typed_key(cell: str) -> int:
    """The key an identifier's cell of a plain long number (`_a_plain_long_number`) has: `2125550142.0` is 2125550142."""
    return _digest("k" + parsing.merged_key(_pieces(_marks_off(cell), ".")[0]))


def _sought_elsewhere(real: _Real, place: int) -> "tuple[list[set[int]], list[set[int]]]":
    """The names and the numbers of the real table's identifier columns, and the telephones typed among its columns' short numbers (`_Real.typed_sets`; the outside review of 0.1.1), as keys, but those of the column ``place`` itself: its own are counted there."""
    typed: "set[int]" = set()
    for at in real.typed_sets:
        if at != place:
            typed |= real.typed_sets[at]
    return (
        [real.identifier_sets[at] for at in real.names_at if at != place],
        [real.identifier_sets[at] for at in real.identifier_sets if at != place] + ([typed] if typed else []),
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
    for at in real.typed_sets if whose else ():
        for row, cell in enumerate(reading.column_values(table, at)):
            if len(cell) >= taxonomy.IDENTIFIER_WORD_FIGURES and _a_plain_long_number(cell) and _typed_key(cell) in whose:
                whose[_typed_key(cell)] |= {units[row]}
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


def _may_name_somebody(text: str) -> bool:
    """Whether a remark may hold a person's name that the readers of a whole name do not see: a common given name, however it is written (`asked maria brisk`); a word with a capital that opens neither the remark nor a sentence (`seen by Harghart`; `Pt.` ends none), where not all of it is in capitals; a letter that is not Latin, whose names no reader here knows."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    spaced = ""
    for character in text:
        spaced = spaced + (character if _holds_a_letter(character) else " ")
    if _holds_a_given_name(spaced) or any(character > _LAST_LATIN_LETTER for character in spaced):
        return True
    words = text.split()
    return text != text.upper() and any(
        _capital_word(words[at]) and not (len(words[at - 1]) > 4 and words[at - 1][-1:] in (".", "!", "?")) for at in range(1, len(words))
    )


def _shared_remarks(cells: "list[str]", digests: "list[int]", units: "list[int]") -> "set[int]":
    """Of a column of remarks nobody was asked about (`ColumnPlan.sentences`), the ``digests`` of those that name nobody: more than `RARE_HOLDERS_MOST` people have the remark, and none of its spellings says anything of a person (`_says_nobody`) or may name one (`_may_name_somebody`).

    A TABLE OF NOTES HAS ITS USUAL ONES. The program writes a remark that many
    patients share as it stands, and an honest twin of 20,000 notes was refused
    for 1,600 cells of them. What ten people or fewer have stays theirs, and so
    does a shared remark with a name, a day, a telephone or an address in it.
    All digests are put in order once; no I/O.
    """
    ordered = sorted(digests)
    often = {
        ordered[at] for at in range(RARE_HOLDERS_MOST, len(ordered))
        if ordered[at] == ordered[at - RARE_HOLDERS_MOST] and ordered[at] != _MISSING_DIGEST
    }
    del ordered
    holders: "dict[int, set[int]]" = {digest: set() for digest in often}
    spelled: "dict[int, set[str]]" = {digest: set() for digest in often}
    for row, digest in enumerate(digests):
        if digest in often:
            spelled[digest] |= {cells[row]}
            if len(holders[digest]) <= RARE_HOLDERS_MOST:
                holders[digest] |= {units[row]}
    return {
        digest for digest in often
        if len(holders[digest]) > RARE_HOLDERS_MOST and all(_says_nobody(text) and not _may_name_somebody(text) for text in spelled[digest])
    }


def _named_as_a_number_alone(name: str) -> bool:
    """Whether a column is named as a key (`VISIT_NO`, `site_id`, `bed_id`) and as nothing else C4 holds by its name: no person, relative, employer or staff, no address, place, device, account, record or member."""
    if not asking.named_as_a_key(name) or taxonomy.identifying_name_word(name, False) or (
        asking.names_a_person(name) or taxonomy.named_as_persons_names(name) or taxonomy.named_for_the_staff(name)
        or taxonomy.named_as_an_address_part(name) or taxonomy.named_as_a_place(name) or taxonomy.named_as_a_coordinate(name)
        or taxonomy.named_as_device_numbers(name)
    ):
        return False
    # ...`mother_id`, `family_id`, `contact_id`: a word that says a person where `name` follows it says one before `id` too.
    return not any(
        word in KEPT_NUMBER_WORDS or word in taxonomy.RELATIVE_WORDS or taxonomy.named_as_persons_names(f"{word}_name")
        for word in taxonomy.name_words(name)
    )


def _shared_numbers(cells: "list[str]", units: "list[int]") -> "set[int]":
    """Of a column the person released and that is named as a key alone (`_named_as_a_number_alone`), the digests of the numbers that are nobody's, where nearly every row holds one that many people share: a visit's number, 1, 2, 3 ... within each person, a site's, a bed's (plan P4-D748).

    THE COLUMN'S NAME ALONE MADE EACH OF THEM A RECORD NUMBER, whatever was
    answered, and every honest twin of a table of repeated visits was refused
    for holding a visit 1. Where `KEY_LIKE_SHARE` of the present rows stand on
    a value of one word with a figure in it, showing nothing of a person, that
    more than `RARE_HOLDERS_MOST` people hold, those values are nobody's; so
    is one that fewer reach (visit 28, 29, 30), a whole number of
    `PLACEHOLDER_FIGURES` figures at most or written as `SHARED_ALIKE` of the
    shared ones or more are (`_form_of`). ANY OTHER VALUE OF FEW PEOPLE STAYS
    SOMEBODY'S: a record number typed among the visits' has more figures.

    AND ONE OF FEW PEOPLE, one to `RARE_HOLDERS_MOST`, that has more figures
    than that MAY BE A RECORD NUMBER however it is written: 54321 among the
    beds 40001, 40002 and 40003 (the outside reviews of 0.1.1). It is a bed's
    only where it goes on a run of the shared ones, one number after the
    other (`_goes_on_a_run`): bed 4072 behind 4001 to 4071. Whether it is
    somebody's own number in another column is asked later (`_own_numbers`).
    Every row is read. Linear; a fixed function of the two. No I/O.
    """
    holders: "dict[str, list[int]]" = {}
    rows: "dict[str, int]" = {}
    for row, cell in enumerate(cells):
        if cell not in rows:
            if 5 * len(rows) > len(cells):
                # ...too many different values for eleven people to a value on nine rows in ten.
                return set()
            rows[cell] = 0
            holders[cell] = []
        rows[cell] += 1
        known = holders[cell]
        if len(known) <= RARE_HOLDERS_MOST and units[row] not in known:
            holders[cell] = known + [units[row]]
    form = {cell: _form_of(cell) for cell in rows if not parsing.is_missing_text(cell)}
    shared = {
        cell for cell in form
        if len(holders[cell]) > RARE_HOLDERS_MOST and "9" in form[cell] and _one_words_length(cell) and _shown_by(cell) == _SHOWS_NOTHING
    }
    if not shared or sum(rows[cell] for cell in shared) * 1000 < KEY_LIKE_SHARE * sum(rows[cell] for cell in form):
        return set()
    worn: "dict[str, int]" = {"9" * figures: SHARED_ALIKE for figures in range(1, PLACEHOLDER_FIGURES + 1)}
    for cell in shared:
        worn[form[cell]] = worn[form[cell]] + 1 if form[cell] in worn else 1
    alike = [cell for cell in form if cell in shared or (form[cell] in worn and worn[form[cell]] >= SHARED_ALIKE)]
    few = {cell for cell in alike if cell not in shared and _figures_of(cell) > PLACEHOLDER_FIGURES}
    few -= _goes_on_a_run(few, [cell for cell in alike if cell in shared])
    return {_digest("k" + parsing.merged_key(cell)) for cell in alike if cell not in few}


def _goes_on_a_run(few: "set[str]", shared: "list[str]") -> "set[str]":
    """Of the numbers one to `RARE_HOLDERS_MOST` people have (``few``), those that stand in a run of numbers one after the other, written alike but for their last figures, of which `SHARED_ALIKE` or more, and half or more, are ones that more people share (``shared``)."""
    runs: "dict[tuple[str, str, int], dict[int, str]]" = {}
    for cell in [*sorted(few), *shared]:
        written = f"{parsing.trimmed(cell)}"
        end = len(written)
        while end and not "0" <= written[end - 1] <= "9":
            end -= 1
        start = end
        while start and "0" <= written[start - 1] <= "9":
            start -= 1
        key = (written[:start], written[end:], end - start)
        if key not in runs:
            runs[key] = {}
        runs[key][int(written[start:end])] = cell
    found: "set[str]" = set()
    for key in runs:
        run: "list[str]" = []
        for number in [*sorted(runs[key]), -1]:
            if run and number - 1 not in runs[key]:
                rare = {cell for cell in run if cell in few}
                if len(run) - len(rare) >= max(SHARED_ALIKE, len(rare)):
                    found |= rare
                run = []
            run += [runs[key][number]] if number >= 0 else []
    return found


def _own_numbers(table: reading.Table, real: _Real, columns: "list[ColumnPlan]", units: "list[int]") -> None:
    """Of the numbers taken for a visit's, a site's or a bed's (`_shared_numbers`), one that one to `RARE_HOLDERS_MOST` people have and that is on one of their rows that patient's own number of another column, the person's, a stay's or any other identifier's: theirs again (the outside reviews of 0.1.1). Only the columns that hold such a number are read once more."""
    for other in real.identifier_sets if real.shared_sets else ():
        sought = [at for at in real.shared_sets if at != other and real.shared_sets[at] & real.identifier_sets[other]]
        if not sought:
            continue
        beside = _read_cells(columns[other], reading.column_values(table, other), False).digests
        for at in sought:
            cells = reading.column_values(table, at)
            holders: "dict[int, set[int]]" = {}
            own: "set[int]" = set()
            for row, digest in enumerate(_read_cells(columns[at], cells, False).digests):
                if digest not in real.shared_sets[at] or _figures_of(cells[row]) <= PLACEHOLDER_FIGURES:
                    continue
                people = holders[digest] if digest in holders else set()
                holders[digest] = people | {units[row]} if len(people) <= RARE_HOLDERS_MOST else people
                own |= {digest} if digest == beside[row] else set()
            theirs = {digest for digest in own if len(holders[digest]) <= RARE_HOLDERS_MOST}
            real.shared_sets[at] -= theirs
            real.identifier_sets[at] |= theirs


def _words_for_nothing(table: reading.Table, persons: "tuple[str, ...]", description: str) -> "frozenset[str]":
    """The words this table was described with as no value (`--missing-value`), folded, as far as its description and its own cells tell them together (plan P4-D772).

    WHY. A thousand patients whose second number is `-99` were one patient to the check, whose list held every value of a column, as the
    twin's rows without a number did: every honest twin was refused, whatever the seed. OF A COLUMN OF NUMBERS NO FILE BESIDE A TWIN
    SPELLS THE WORD: the description says how many were declared, and how many cells of the column they are. So, in ``persons`` and in
    the columns it holds as record numbers, a text is one of them where as many of the column's other texts, those on the most rows,
    could not make up that count without it: with one word declared, the only text on exactly so many rows. NEVER A GUESS: where the
    count can be made up in another way nothing is taken, and a patient's number never is, whatever its rows. Reads that file and each
    such column once."""
    described = _own_file(description) if description else None
    settings = described["settings"] if described is not None and "settings" in described else None
    said = settings["declared_missing_values"] if isinstance(settings, dict) and "declared_missing_values" in settings else None
    declared = said["n_declared"] if isinstance(said, dict) and "n_declared" in said else 0
    blocks = described["columns"] if described is not None and "columns" in described else None
    found: "set[str]" = set()
    if not isinstance(declared, int) or declared < 1 or not isinstance(blocks, list):
        return frozenset()
    rows_of: "dict[str, int]" = {}
    for block in blocks:
        counts = block["missing_by_class"] if isinstance(block, dict) and "missing_by_class" in block else None
        rows = counts[parsing.MISSING_DECLARED] if isinstance(counts, dict) and parsing.MISSING_DECLARED in counts else 0
        if isinstance(rows, int) and rows > 0 and "name" in block:
            if block["name"] in persons or ("role" in block and block["role"] == _HELD_ROLE):
                rows_of[f"{block['name']}"] = rows
    for at in range(len(table.column_names)):
        if table.column_names[at] not in rows_of:
            continue
        rows = rows_of[f"{table.column_names[at]}"]
        held: "dict[str, int]" = {}
        for cell in reading.column_values(table, at):
            word = parsing.folded(cell)
            if word:
                held[word] = held[word] + 1 if word in held else 1
        largest = sorted(((held[word], word) for word in held if held[word] <= rows), reverse=True)[:declared + 1]
        whole = sum(size for size, _word in largest)
        if sum(size for size, _word in largest[:declared]) >= rows:
            found |= {word for size, word in largest if whole - size < rows}
    return frozenset(found)


def _keys_of(cells: "list[str]", absent: "frozenset[str]") -> "list[str]":
    """The person each cell names, by its key (`parsing.merged_key`); '' for a cell that names nobody: blank, a spelling of no value, or one of the words ``absent``, as `profile.subject_keys` reads them."""
    return ["" if parsing.is_missing_text(cell) or (absent and parsing.folded(cell) in absent) else parsing.merged_key(cell)
            for cell in cells]


def _number_people(side: _Side, cells: "list[str]", absent: "frozenset[str]" = frozenset()) -> int:
    """Number each row's person in the order the table first holds them (`_keys_of`), those that name nobody one unknown person (`_Side.nobody`); return how many."""
    codes: "dict[str, int]" = {}
    units: "list[int]" = []
    for key in _keys_of(cells, absent):
        if key not in codes:
            codes[key] = len(codes)
        units += [codes[key]]
    side.unit = units
    side.nobody = codes[""] if "" in codes else -1
    return len(codes)


def _persons_keyed(
    table: reading.Table, persons: "tuple[str, ...]", absent: "frozenset[str]" = frozenset(),
) -> "tuple[list[int], list[list[str]], list[int]]":
    """The columns of ``table`` answered to name the person: their places, the keys of their cells (`_keys_of`), and which of them say whose each row is, by the one rule the twin's writer keeps (`asking.patients_columns`, plan P4-D768)."""
    names = table.column_names
    places = [at for at in range(len(names)) if names[at] in persons]
    keyed = [_keys_of(reading.column_values(table, at), absent) for at in places]
    return places, keyed, asking.patients_columns([f"{names[at]}" for at in places], keyed)


def _join_people(
    side: _Side, table: reading.Table, person_at: int, persons: "tuple[str, ...]", people: int,
    absent: "frozenset[str]" = frozenset(),
) -> int:
    """The rows that a key of ANY of the patient's columns joins are one person's (plan P4-D767), as the writer of the twin counts them (`cli._people_of`; the columns: `_persons_keyed`). Numbers `_Side.unit` again in the order the table first holds each person, and keeps in `_Side.whose` what joined them; returns how many. Without a second such column nothing changes.

    WHY. The check counted by the one column that joins the most rows. A patient written under thirteen numbers there, and under one in the
    patient's other column, was thirteen people: their full name, on 26 real rows, stood in a twin that all five checks let go."""
    names = table.column_names
    places, keyed, held = _persons_keyed(table, persons, absent)
    side.whose = _Whose(absent)
    own = [each for each in held if places[each] == person_at]
    if not own or len(held) < 2:
        return people
    joined = asking.people_joined([f"{names[at]}" for at in places], keyed, held)
    first = asking.the_widest(keyed, held)
    order = [first, *[each for each in held if each != first]]
    side.whose = _Whose(
        absent, tuple(places[each] for each in order), asking.all_number_a_patient([f"{names[places[each]]}" for each in held]),
        tuple(max((many[one] for one in many if one != len(joined)), default=1)
              for many in (_different_keys(joined, keyed[each]) for each in order)),
    )
    return _number_again(side, joined, len(joined))


def _nobody(units: "list[int]", unknown: int) -> int:
    """The unknown person's number where their rows are more than any one patient has, so more patients' than one; -1 where they may be one patient's, whose course is looked for like another's (plan P4-D772)."""
    rows: "dict[int, int]" = {}
    for unit in units:
        _count_in(rows, unit, 1)
    return unknown if unknown in rows and rows[unknown] > max((rows[unit] for unit in rows if unit != unknown), default=0) else -1


def _different_keys(people: "list[int]", keys: "list[str]") -> "dict[int, int]":
    """How many different keys of one column each person has; every row of a key is one person's (`asking.joined_people`)."""
    owner = {key: person for person, key in zip(people, keys) if key}
    many: "dict[int, int]" = {}
    for key in owner:
        _count_in(many, owner[key], 1)
    return many


def _number_again(side: _Side, people: "list[int]", nobody: int) -> int:
    """`_Side.unit` numbered by ``people``, each row's person, in the order the table first holds them; ``nobody``, the unknown one's number there. Returns how many."""
    codes: "dict[int, int]" = {}
    units: "list[int]" = []
    for each in people:
        if each not in codes:
            codes[each] = len(codes)
        units += [codes[each]]
    side.unit = units
    side.nobody = codes[nobody] if nobody in codes else -1
    return len(codes)


def _join_the_twin(side: _Side, table: reading.Table, whose: _Whose, people: int) -> int:
    """The twin's rows, numbered by the person column (`_number_people`), joined by the columns that join the real table's (``whose``, plan P4-D772); returns how many people they are.

    WHY. Of a table whose patients have the one number or the other, the twin's half with the second alone was one patient to the
    check, and ten real courses copied there, or one patient's facts on sixty, were let go. NEVER INTO MORE THAN A REAL PATIENT IS: a
    twin whose second number follows no first is one patient when joined, and no copy in it is found. So rows joined into a person of
    more different keys of a column than any real one has are told by the person column alone, as they were."""
    if len(whose.places) < 2:
        return people
    keyed = [_keys_of(reading.column_values(table, at), whose.absent) for at in whose.places]
    rows = table.n_rows
    joined = asking.joined_people(keyed[0], keyed[1:], whose.every)
    apart: "set[int]" = set()
    for keys, most in zip(keyed, whose.most):
        many = _different_keys(joined, keys)
        apart |= {one for one in many if many[one] > most and one != rows}
    # ...past every number of a joined person, so that neither is taken for the other; the unknown one is one.
    own = [rows if each == side.nobody else rows + 1 + each for each in side.unit]
    return _number_again(side, [own[row] if joined[row] in apart else joined[row] for row in range(rows)], rows)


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


def _widest_person(table: reading.Table, persons: "tuple[str, ...]", absent: "frozenset[str]" = frozenset()) -> str:
    """Of several columns answered to name the person, the one that joins the most rows (the earliest of equals) among those that say whose each row is (`_persons_keyed`); where none does, among them all; "" where the table holds none with a key.

    WHY (plan P4-D763). A stay's number and a patient's, both answered an identifier, left the checks to the first column
    named like a key. Where that is the stay, eleven stays of ONE patient counted as eleven people, so the patient's own
    words, codes and days on them were nobody's to C3, C4 and C5. The twin's writer counts by the same rule (plan
    P4-D764, `cli._people_of`): a clinician's column of two hundred numbers is no patient's, nor is one of fifteen hundred beside the patient's own.
    A ROW WITHOUT A NUMBER IS ONE UNKNOWN PATIENT'S IN THE RULE TOO (plan P4-D768): 999 numbered patients and one unknown
    one left the patient's column under the floor here alone, and the check counted stays."""
    places, keyed, held = _persons_keyed(table, persons, absent)
    widest = ""
    best = -1
    for each in held if held else range(len(places)):
        filled = [key for key in keyed[each] if key]
        joined = len(filled) - len(set(filled))
        if filled and joined > best:
            widest, best = f"{table.column_names[places[each]]}", joined
    return widest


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
        cell if digest != _MISSING_DIGEST and (value is None or (numbers and _figures_apart(cell))) else ""
        for cell, value, digest in zip(cells, read.values, read.digests)
    ]


def _evened(text: str) -> str:
    """A text with each white space in it, a nonbreaking or a thin one too, one plain space."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    evened = ""
    for word in text.split():
        evened = evened + (" " + word)
    return evened[1:]


def _marks_off(text: str) -> str:
    """A text evened (`_evened`), without the brackets, the quotes and the stops around it."""
    return f"{_evened(text)}".lstrip(_OPENS_A_TEXT).rstrip(_CLOSES_A_TEXT)


def _figures_apart(cell: str) -> bool:
    """Whether a cell of figures is written as a telephone or a social security number is and no number, whatever marks and spaces stand around it (`_marks_off`): in groups, one after the first of other than three figures (`212 555 0142`, `123 45 6789`), or a plus before seven figures or more (`+13195550142`, `(+1 212 555 0142)`)."""
    if not isinstance(cell, str):
        raise TypeError(_NOT_TEXT)
    if "+" not in cell and len(cell.split()) < 2:
        return False
    bare = f"{_marks_off(cell)}".lstrip("-\u2212<>=\u2264\u2265~\u2248\u00b1$\u20ac\u00a3\u00a5 ")
    if bare[:1] == "+":
        return bool(_figure_runs(bare))
    groups = [group for group in _pieces(_pieces(_pieces(bare, ".")[0], ",")[0], " ") if group]
    return bool(groups) and _all_figures(groups[0]) and any(_all_figures(group) and len(group) != 3 for group in groups[1:])


def _an_amount(text: str) -> bool:
    """Whether a text is one number and nothing else but the marks an amount takes (`<0.15`, `>= 10`, `~5`, `40 %`, `12500*`, `2+`) and those around any text (`_marks_off`), points between its thousands and a decimal comma read too (`1.250.000,50`); no figures set apart (`_figures_apart`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    bare = f"{_marks_off(text)}"
    for cell in (bare, bare.lstrip(_BEFORE_AN_AMOUNT).rstrip(_BEHIND_AN_AMOUNT)):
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
    """Whether a text is a time of the day, or among dates a day or a month in a format with a name (`10:35 PM`, `4-Mar-2031`, `2031-03`), and nothing else: the rule of dates reads the days (`_date_among`). A DAY TYPED AMONG HOURS is none: it is the date of the one who has it, and no rule of dates reads it there."""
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


def _points_at_one(text: str, timed: bool = False) -> bool:
    """Whether the numbers in a text point to one person, whatever its words and whoever shares them.

    Seven figures or more in a row, or in several numbers however they are set
    apart (`555-0142`, `3/14/2022`); a day, with its month or its year; a
    telephone number, a network address, a place on the map, an age past 89; a
    number that says whose it is (`_says_whose`). An amount does not, but one
    of seven figures or more among dates or times (``timed``), where a
    telephone is written so; nor does one number with its decimals
    (`100.1234 kg`), nor two bare numbers of fewer figures (`5/10` is a score
    as often). THE DESCRIBING STEP READS EACH TEXT
    SO TOO (plan P4-D743, `inside_text._tells_by_its_numbers`), and a test
    holds the two readings equal: no twin of this version is refused for a
    text it may hold, and a mistake of one shows in the other.
    """
    text = _marks_off(text)
    if _an_amount(text):
        return timed and _figures_of(text) >= taxonomy.IDENTIFIER_WORD_FIGURES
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


def _old_ages_in(text: str) -> "frozenset[int]":
    """The exact ages of 90 to 125 a text says of one person (`95 yo`, `aged 95`, `95F with chest pain`, `she is 95`), in words and in another alphabet's figures too (`aged ninety-five`), and the years of birth in it that show such an age (`born in 1926`, `D.O.B. 3/4/1926`), each as the year.

    THE WRITER OF MADE-UP TEXTS ASKS THE SAME TWO READERS (plan P4-D771;
    `taxonomy.old_ages_said`, `taxonomy.old_years_of_birth`): this check read
    fewer ways than the writer and no year of birth, the writer missed what
    this check refused. NO COUNT OF PEOPLE FREES ONE (HIPAA's Safe Harbor lets
    out one group, 90 or older): eleven people of 95 are eleven exact ages
    above 89. A plain 90 is that group as a table writes it and is none; 90
    and a part of a year is one, and so is ninety written out, which no twin
    of this version holds (the outside review of 0.1.1). A cell that is `95
    years` and no more may be a length of time, as a plain `95` may be
    anything: it follows the person's answer, and is judged as before
    (`_years_and_no_more`). Guarantees: linear; a fixed function of the text.
    Raises TypeError for a cell that is not text. No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    plain = f"{taxonomy.ages_in_figures(text)}"
    said = taxonomy.old_ages_said(plain)
    ages = {age for age, word in said if age > AGE_TOP or plain != text or _ninety_and_a_part(word)}
    if ages and _years_and_no_more(plain):
        ages = set()
    return frozenset(ages | set(taxonomy.old_years_of_birth(plain)))


def _years_and_no_more(text: str) -> bool:
    """Whether a cell is a number and a bare word of years, the marks around them set aside: `95 years`, `95yrs.`; not `95 years old`, `95 years, lives alone`."""
    return f"{inside_text.typed_form(_marks_off(text))}".replace("-", "").replace(" ", "").rstrip(".").lower() in _A_LENGTH_OF_TIME


def _ninety_and_a_part(word: str) -> bool:
    """Whether a word holds 90 and a part of a year behind a point or a comma: `90.5`, `90,25-year-old`; not `90.0`."""
    for at in range(len(word) - 3):
        if word[at:at + 3] in ("90.", "90,") and not (at and "0" <= word[at - 1] <= "9") and "0" <= word[at + 3] <= "9":
            return bool(set(_pieces(_figures_alone(word[at + 3:]), " ")[0]) - {"0"})
    return False


def _figures_alone(word: str) -> str:
    """A word's figures, one space in the place of anything else."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    alone = ""
    for character in word:
        opens = alone[-1:] != " " and alone != ""
        alone = alone + (character if "0" <= character <= "9" else " " if opens else "")
    return alone


def _old_ages_met(texts: "list[str]", read: _Cells, mark: str) -> "dict[int, int]":
    """The exact ages above 89 that a column's texts say (`_old_ages_in`), each with its cells; of a column of lists (their ``mark``) with the marks opened, as the writer of the twin reads them (`inside_text.marks_opened`): `cough;age;95` is one, and `97 F;92 %;HR 74` a temperature, as `97 F, 92 %` is in a remark."""
    memo: "dict[int, frozenset[int]]" = {}
    found: "dict[int, int]" = {}
    for row, digest in enumerate(read.digests):
        if not texts[row] or digest == _MISSING_DIGEST:
            continue
        if digest not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            memo[digest] = _old_ages_in(inside_text.marks_opened(texts[row], mark) if mark else texts[row])
        for age in memo[digest]:
            _count_in(found, age, 1)
    return found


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
    its numbers point to one person (`call 212-555-0142`, `drawn Mar 4`,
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
        if among and among != AMONG_NUMBERS and _a_moment(text, among):
            continue
        if among and not amount:
            words = inside_text.typed_form(text)
            if words == column.form and not (aged and taxonomy.identifier_words_form(text) == taxonomy.WORDS_AGE_PAST_89):
                continue
            if among == AMONG_DATES and _a_day_in_part(text, column.written):
                words = "0"  # ...whichever month it names: `UN-NOV-2014` is written as `UN-MAR-2019` is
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
            theirs = _points_at_one(text, True) if among else _says_who(column, text)
        elif keys[1] not in few:
            theirs = _points_at_one(text) and not (among == AMONG_DATES and _a_day_in_part(text, column.written))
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


def _size_of(value: "float | None") -> int:
    """How many figures a number has before its point."""
    return len(f"{abs(value):.0f}") if value is not None else 0


def _ordinary_sizes(column: ColumnPlan, texts: "list[str]", read: _Cells) -> "frozenset[int]":
    """How many figures the ordinary numbers of a column have before their point: as many as one in `TEXTS_ONE_IN` of its numbers or more.

    A TWIN'S NUMBER OF SUCH A SIZE IS NO COPY OF A TELEPHONE typed among them with the same figures (`+1200000000`
    beside `1200000000` copies; the outside review of 0.1.1, item 9); where the column's numbers are shorter, it is.
    """
    if column.kind != KIND_NUMBER:
        return frozenset()
    sizes: "dict[int, int]" = {}
    for row, value in enumerate(read.values):
        if value is not None and not texts[row]:
            _count_in(sizes, _size_of(value), 1)
    every = sum(sizes[size] for size in sizes)
    return frozenset(size for size in sizes if sizes[size] * TEXTS_ONE_IN >= every)


def _a_plain_long_number(cell: str) -> bool:
    """Whether a cell is a whole number of `taxonomy.IDENTIFIER_WORD_FIGURES` figures or more and nothing else, marks around it (`_marks_off`) and noughts behind its point aside: `3195550142`, `[3195550142]`, `3195550142.0`. Not one that ends in three noughts, an amount (penicillin, `5000000`), nor one figure repeated, a stand-in for nothing (`9999999`)."""
    halves = _pieces(_marks_off(cell), ".")
    whole, behind = halves[0], halves[1] if len(halves) == 2 else ""
    if len(halves) > 2 or set(behind) - {"0"} or len(whole) < taxonomy.IDENTIFIER_WORD_FIGURES or not _all_figures(whole):
        return False
    return whole[-3:] != "000" and len(set(whole)) > 1


def _long_numbers_among_short(column: ColumnPlan, cells: "list[str]", read: _Cells, units: "list[int]") -> "set[int]":
    """The digests of the plain long numbers (`_a_plain_long_number`) that 1 to `RARE_HOLDERS_MOST` people have in a column of numbers whose cells have `_SHORT_FIGURES` figures at most, but for `SHORT_SHARE` of 1,000.

    A TELEPHONE OR A RECORD NUMBER TYPED AS A PLAIN NUMBER among counts or
    results (`3195550142` beside `12`): no reader of texts sees it, and 0.1.0
    wrote it as it stands. The step that writes the twin gives it other last
    figures. A column answered `code` has none. No I/O.
    """
    if column.kind != KIND_NUMBER or column.coded:
        return set()
    holders: "dict[int, set[int]]" = {}
    least = 10 ** (taxonomy.IDENTIFIER_WORD_FIGURES - 1)
    for row, cell in enumerate(cells):
        value = read.values[row]
        if (value is None or abs(value) >= least) and len(cell) >= taxonomy.IDENTIFIER_WORD_FIGURES and _a_plain_long_number(cell):
            people = holders[read.digests[row]] if read.digests[row] in holders else set()
            holders[read.digests[row]] = people | {units[row]} if len(people) <= RARE_HOLDERS_MOST else people
    if not holders:
        return set()
    present = sum(1 for digest in read.digests if digest != _MISSING_DIGEST)
    short = sum(1 for cell, digest in zip(cells, read.digests) if digest != _MISSING_DIGEST and _figures_of(cell) <= _SHORT_FIGURES)
    if short * 1000 < SHORT_SHARE * present:
        return set()
    return {digest for digest in holders if len(holders[digest]) <= RARE_HOLDERS_MOST}


def _power_at(text: str, at: int) -> str:
    """The exponent that opens at a place of a text, behind a number's figures: `e9`, `E+09`; '' for none."""
    if text[at:at + 1] not in ("e", "E"):
        return ""
    start = at + 2 if text[at + 1:at + 2] in ("+", "-") else at + 1
    end = start
    while end < len(text) and "0" <= text[end] <= "9":
        end += 1
    return text[at:end] if 0 < end - start < 4 else ""


def _long_numbers_at(text: str) -> "list[tuple[int, int, float, int]]":
    """The numbers of seven figures or more in a text, in their order: where each opens and ends, its size without its sign, and how many figures it has, the noughts that open and end it aside: one written by its size alone (`3000000000`) is none. Its exponent is part of it: `2.125550142e9` is 2125550142 (the outside review of 0.1.1)."""
    found: "list[tuple[int, int, float, int]]" = []
    run = ""
    mark = ""
    figures = 0
    told = 0
    past = 0
    for at, character in enumerate(text + " "):
        if at < past:
            continue
        if "0" <= character <= "9":
            run = run + mark + character
            mark = ""
            figures += 1 if figures or character != "0" else 0
            told = figures if character != "0" else told
        elif run and not mark and character in ".,":
            mark = character
        elif run:
            power = "" if mark else _power_at(text, at)
            past = at + len(power)
            read = read_number(run + power) if told >= taxonomy.IDENTIFIER_WORD_FIGURES else None
            if read is not None:
                found += [(at - len(mark) - len(run), at - len(mark), abs(read.value), told)]
            run, mark, figures, told = "", "", 0, 0
    return found


def _shape_of(line: str) -> str:
    """A line of a report with `#` for every number in it, its figures and the points and commas among them (`_LINES_OF_THE_RUN`)."""
    shape = ""
    of_a_number = False
    for at, character in enumerate(line):
        if "0" <= character <= "9":
            shape = shape if of_a_number else f"{shape}#"
            of_a_number = True
        elif not (of_a_number and character in ".," and "0" <= line[at + 1:at + 2] <= "9"):
            shape = f"{shape}{character}"
            of_a_number = False
    return shape


def _of_the_run(line: str, start: int, end: int, names: "frozenset[str]") -> bool:
    """Whether a number of the twin's report, from ``start`` to ``end`` of its line, tells how the twin was made and nothing of a patient (the outside reviews of 0.1.1).

    ONLY ON ONE OF THE REPORT'S OWN LINES, READ WHOLE: the seed, the counts of
    rows, cells and values (`_LINES_OF_THE_RUN`); and the count behind a
    spelling of the table (`_COUNTS_BEHIND_A_VALUE`), where the spelling itself
    counts. As long as a few words beside the number were enough, `The contact
    number is 2125550142 of this patient.` was read as a count. And the
    figures of a column's own name (``names``), in the quotes the report
    writes it in: the twin's first line holds them too. ANY OTHER NUMBER
    COUNTS, whatever line it stands on: a report may be an older one, or
    changed. Takes the same time whatever the line's length. No I/O.
    """
    if len(line) <= _LINE_OF_THE_RUN_MOST:
        if _shape_of(line) in _LINES_OF_THE_RUN:
            return True
        for ahead in _COUNTS_BEHIND_A_VALUE:
            if line[:4] == "    " and line[max(0, start - len(ahead)):start] == ahead and line[end:] in _COUNTS_BEHIND_A_VALUE[ahead]:
                return True
    left = [at for at in range(start - 1, max(-1, start - _NAME_WITHIN), -1) if line[at] == "'"][:3] if names else []
    right = [at for at in range(end, min(len(line), end + _NAME_WITHIN)) if line[at] == "'"][:3] if left else []
    return any(line[first + 1:last] in names for first in left for last in right)


def _numbers_said(report: str, names: "tuple[str, ...]") -> "dict[float, int]":
    """The long numbers (`_long_numbers_at`) that a twin's report says of the table's values, each with how many figures it has: all but those that say how the twin was made (`_of_the_run`); ``names``, the table's columns."""
    shown = [parsing.visible(f"{name}") for name in names]
    figured = frozenset(name for name in shown if _long_numbers_at(name))
    found: "dict[float, int]" = {}
    for line in _pieces(report, "\n"):
        for start, end, size, figures in _long_numbers_at(line):
            if not _of_the_run(line, start, end, figured):
                found[size] = max(figures, found[size]) if size in found else figures
    return found


# The letters and marks that stand around a number in a part of a text and are none of it (`_long_numbers_of`).
_AROUND_A_NUMBER = ".,;:!?()[]{}<>\"'`*|/\\-+_#=&abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
# THE PLACES OF ANY COLUMN (`_places_in`, plan P4-D760): the first three figures of each state's postal codes, from and to, as the
# postal service gives them out (its public list), so that `OR 25000`, `CT 10234` or `ID 20231` is no state's.
_AREAS_OF_A_STATE = {
    "AL": ((350, 369),), "AK": ((995, 999),), "AZ": ((850, 865),), "AR": ((716, 729),), "CA": ((900, 961),), "CO": ((800, 816),),
    "CT": ((60, 69),), "DE": ((197, 199),), "DC": ((200, 205), (569, 569)), "FL": ((320, 349),), "GA": ((300, 319), (398, 399)),
    "HI": ((967, 968),), "ID": ((832, 838),), "IL": ((600, 629),), "IN": ((460, 479),), "IA": ((500, 528),), "KS": ((660, 679),),
    "KY": ((400, 427),), "LA": ((700, 714),), "ME": ((39, 49),), "MD": ((206, 219),), "MA": ((10, 27), (55, 55)), "MI": ((480, 499),),
    "MN": ((550, 567),), "MS": ((386, 397),), "MO": ((630, 658),), "MT": ((590, 599),), "NE": ((680, 693),), "NV": ((889, 898),),
    "NH": ((30, 38),), "NJ": ((70, 89),), "NM": ((870, 884),), "NY": ((5, 5), (63, 63), (100, 149)), "NC": ((270, 289),),
    "ND": ((580, 588),), "OH": ((430, 459),), "OK": ((730, 749),), "OR": ((970, 979),), "PA": ((150, 196),), "RI": ((28, 29),),
    "SC": ((290, 299),), "SD": ((570, 577),), "TN": ((370, 385),), "TX": ((733, 733), (750, 799), (885, 885)), "UT": ((840, 847),),
    "VT": ((50, 59),), "VA": ((201, 201), (220, 246)), "WA": ((980, 994),), "WV": ((247, 268),), "WI": ((530, 549),),
    "WY": ((820, 831),), "PR": ((6, 7), (9, 9)), "VI": ((8, 8),), "GU": ((969, 969),), "AS": ((967, 967),), "MP": ((969, 969),),
    # ...and the forces' mail abroad (`APO AE 09012`).
    "AA": ((340, 340),), "AE": ((90, 98),), "AP": ((962, 966),),
}
# ...each state by its name (`Oldford, Minnesota 55801`), and the letters that are a word of a sentence too, a state's in capitals or
# in a text without any.
_STATES_BY_NAME = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO", "connecticut": "CT",
    "delaware": "DE", "district of columbia": "DC", "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID", "illinois": "IL",
    "indiana": "IN", "iowa": "IA", "kansas": "KS", "kentucky": "KY", "louisiana": "LA", "maine": "ME", "maryland": "MD",
    "massachusetts": "MA", "michigan": "MI", "minnesota": "MN", "mississippi": "MS", "missouri": "MO", "montana": "MT",
    "nebraska": "NE", "nevada": "NV", "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY",
    "north carolina": "NC", "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA",
    "puerto rico": "PR", "rhode island": "RI", "south carolina": "SC", "south dakota": "SD", "tennessee": "TN", "texas": "TX",
    "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA", "west virginia": "WV", "wisconsin": "WI", "wyoming": "WY",
}
_STATES_NAMES = frozenset(_STATES_BY_NAME)
_STATES_THAT_ARE_WORDS = frozenset({"OR", "IN", "ME", "AS", "HI", "OK", "OH", "ID"})
# ...and those that are an abbreviation of medicine or of a hospital's accounts too: calcium, an operating room, an arterial line, a
# scan, a treatment, no charge (`_letters_say_so`). `MN`, `NY` or `WI` are none.
_STATES_IN_MEDICINE = _STATES_THAT_ARE_WORDS | frozenset({
    "AL", "AP", "AR", "CA", "CO", "CT", "DC", "DE", "FL", "GA", "GU", "IA", "IL", "LA", "MA", "MD", "MI", "MO", "MP", "MS", "MT", "NC", "ND",
    "NE", "NM", "NV", "PA", "PR", "SC", "SD", "TN", "TX", "UT", "VA", "VI", "VT",
})
# ...and any state's right against a number (`MN55801`), a key's as often, marked in small letters (`_placed`).
_AGAINST_A_NUMBER = frozenset(_small_word(letters) for letters in _AREAS_OF_A_STATE)
# The words before a number that say which number it is (the product's own that say no postal code among them), and those behind one
# that say what it counts or measures: no postal code. A word without a vowel is an abbreviation and no town's (`_may_be_a_town`).
_SAYS_WHICH_NUMBER = frozenset({
    "id", "ids", "no", "nr", "nos", "nbr", "num", "number", "numbers", "study", "trial", "protocol", "grant", "site", "patient", "pt",
    "subject", "participant", "person", "case", "record", "chart", "file", "visit", "encounter", "admission", "order", "accession",
    "acc", "specimen", "sample", "lot", "batch", "serial", "sn", "model", "device", "kit", "tube", "vial", "ref", "reference",
    "catalog", "catalogue", "claim", "invoice", "bill", "policy", "licence", "license", "account", "acct", "room", "rm", "bed", "ward",
    "tel", "telephone", "phone", "fax", "ext", "extension", "pager", "code", "codes", "icd9", "icd10", "nda", "snomed", "rxnorm",
    "form", "version", "test", "box", "unit", "suite", "ste", "apt", "apartment", "floor", "fl", "hwy", "highway", "route", "rte", "rt",
    "item", "items", "sku", "part", "product", "payer", "payor", "plan", "group", "member", "provider", "npi", "dept", "department",
}) | taxonomy.NO_ZIP_NAME_WORDS
_SAYS_AN_AMOUNT = frozenset({
    "unit", "units", "u", "iu", "ius", "miu", "ku", "usp", "mg", "mcg", "ug", "\u00b5g", "\u03bcg", "g", "gm", "kg", "ng", "pg", "ml",
    "mls", "l", "dl", "ul", "\u00b5l", "\u03bcl", "cc", "mm", "mm3", "cm", "km", "feet", "miles", "metres", "meters", "mmol", "umol",
    "nmol", "pmol", "mol", "meq", "mosm", "cells", "copies", "colonies", "cfu", "platelets", "leucocytes", "leukocytes", "wbc", "rbc",
    "plt", "plts", "hpf", "lpf", "steps", "beats", "bpm", "percent", "seconds", "sec", "minutes", "min", "mins", "hours", "hrs", "days", "weeks",
    "months", "years", "yrs", "patients", "people", "participants", "subjects", "tablets", "tabs", "capsules", "drops", "puffs",
    "dollars", "usd", "eur", "euros", "gbp", "cents", "kcal", "calories", "gy", "cgy", "mci", "mbq", "bq", "bp", "kb", "reads",
})
# The words that close a street's name behind a house's number, those a number follows (`PO Box 123`), and the short ones whose
# point ends no sentence (`12 Mill Rd. Oldford`, `St. Oldford`).
_STREETS = frozenset({
    "st", "street", "ave", "av", "avenue", "rd", "road", "ln", "lane", "blvd", "boulevard", "dr", "drive", "way", "ct", "court",
    "pl", "place", "plz", "plaza", "ter", "terr", "terrace", "pkwy", "parkway", "cir", "circle", "cres", "crescent", "trl", "trail",
    "loop", "sq", "square", "pike", "aly", "alley", "hwy", "highway", "fwy", "freeway", "expy", "expressway", "xing", "crossing", "cove",
    "ridge", "rdg", "row", "hill", "landing", "lndg",
})
# ...of them those that are a word of medicine too: a scan, a slow release, under the skin, a drain in place. They close a street's
# name for sure only behind a number that opens the text, a part of it or, behind one of these words, an address (`_opens_a_line`)...
_STREETS_IN_MEDICINE = frozenset({"st", "dr", "ct", "sq", "pl", "way", "place", "drive", "loop", "trail", "circle", "square", "ridge", "row", "hill", "landing"})
_LEADS_TO_AN_ADDRESS = frozenset({
    "at", "to", "from", "near", "is", "address", "addr", "home", "house", "residence", "lives", "living", "resides", "located", "location",
})
# ...and not where the number counts or gives a medicine's strength (`64 slice CT`, `2 veins CT`, `40 syringe SQ`); nor does any behind
# the words of `_BEFORE_NO_STREET` (`2 drains in place`).
_COUNTED = frozenset({
    "syringe", "syringes", "prefilled", "vial", "vials", "tablet", "tab", "capsule", "ampule", "injection", "inj",
    "view", "views", "vw", "vws", "slice", "slices", "phase", "phases", "lead", "leads", "level", "levels", "channel", "channels", "way",
    "ways", "vessel", "vessels", "vein", "veins", "artery", "arteries", "lumen", "core", "cores", "site", "sites", "stent", "stents",
    "drain", "drains", "screw", "screws", "lesion", "lesions", "visit", "visits", "time", "times", "second", "minute", "hour", "hr", "day",
    "week", "month", "year", "fr", "ga", "gauge", "x", "%", "fold", "or", "and", "to", "of", "with", "without",
})
_BEFORE_NO_STREET = frozenset({
    "in", "the", "an", "of", "to", "by", "at", "and", "or", "for", "on", "with", "this", "that", "any", "no", "each", "per", "all",
    "same", "his", "her", "their", "my", "our", "own",
})
# A post box by the word before it (`PO Box 12`, `RR 2 Box 40`): `GLOVES BOX 100` is none.
_BOXES = frozenset({"po", "p.o", "o", "office", "rr", "rural", "route", "rte", "rt", "hc", "star", "psc", "cmr", "unit"})
# How surely a street's line stands before a number (`_behind_a_street`).
_NO_STREET, _MAYBE_A_STREET, _A_STREET = 0, 1, 2
_SHORT_WORDS = _STREETS | frozenset({"n", "s", "e", "w", "ne", "nw", "se", "sw", "apt", "ste", "fl", "mt", "ft", "no", "po", "p.o", "u.s"})
_LONG_STREETS = frozenset({"street", "avenue", "road", "lane", "boulevard", "drive", "way", "court", "place", "terrace", "parkway",
                           "circle", "crescent", "trail", "loop", "square", "plaza", "pike", "alley", "highway", "freeway", "expressway",
                           "crossing", "cove"})
# How many characters are read before a number, how many words a street's name has at most, how many may stand between it and the
# code, and how many a town's.
_READ_BEFORE = 100
_STREETS_NAME = 5
_BEHIND_A_STREET = 8
_TOWNS_NAME = 3
# Two numbers of one figure alone are nobody's postal code: they are typed for none. Of a word with as many different numbers of another
# length behind it as of five figures, and at least so many, they are measures (`Leucocytes, 9800`).
_NO_CODES = frozenset({"00000", "99999"})
MEASURES_LEAST = 3
# Five figures, a hyphen and four are written by the makers of medicines too: so many different ones, and more than one in so many of
# the column's, that open with an area no postal code has say that such codes stand there (`_fours_say_so`).
STRAYS_LEAST = 2
STRAYS_PARTS = 33
# The marks that part the pieces of a line and may stand against a code (`Briarford-93171`, `Briarford/MN/55801`, a message's
# `Briarford^MN^55801`), and every dash a machine or a person writes.
_DASHES = "-\u2010\u2011\u2012\u2013\u2014\u2212"
_PARTS_A_LINE = _DASHES + "/_~^*.)]"
_BESIDE_ITS_END = ("/", "*", ".", ",", "_", "#", "-", "\u2013", "\u2014")
# The words that may stand between one that says a postal code and the code (`zip code of residence is 93171`), and a country's letters
# between a state's and its code (`MN, USA 55801`).
_BEHIND_A_POSTAL_WORD = frozenset({
    "code", "codes", "area", "areas", "number", "no", "is", "was", "now", "of", "in", "the", "home", "residence", "patient", "patients",
    "address", "birth", "work", "new", "old", "current", "and", "or",
    "for", "pt", "pts", "per", "on", "file", "listed", "given", "recorded", "reported", "as", "changed", "updated", "to", "last", "known",
})
_POSTAL_WORD_WITHIN = 6
_COUNTRYS_LETTERS = frozenset({"us", "usa", "u.s", "u.s.a"})
# What may stand between a latitude and its longitude besides marks, and what is read around the two.
_BETWEEN_THE_TWO = frozenset({"n", "s", "e", "w", "lat", "latitude", "lon", "long", "lng", "longitude"} | {
    "north", "south", "east", "west", "deg", "degs", "degree", "degrees"})
# ...and what joins the two where one of those stands beside it, or a sign before the second (`lat 40.75113 and lon -73.98712`).
_JOINS_THE_TWO = frozenset({"and", "by", "of", "x", "y"})
_BETWEEN_MOST = 32
_LATITUDE_MOST = 90.0
_LONGITUDE_MOST = 180.0
# How many columns a line of C4 names that this check could not tell about without the description (`_Real.untold`).
_UNTOLD_NAMED = 5
# How the second line of a report's head says which columns were drawn from the inside record, and how much of a report is read for it.
_DRAWN_TITLE = "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD"
_DRAWN_SAID = " column(s) were drawn from it: "
_REPORT_HEAD_MOST = 1_000_000
# ...and the second line of one written of a twin made from the description alone (`rendering`).
REPORT_TITLE = "synthtwin: your synthetic twin, and what it carries"


def _report_beside(stem: str) -> str:
    """What the report beside a twin is called, by the twin's own name without its ending: `visits-twin`, `visits-twin-report.txt`."""
    return f"{stem}-report.txt"


def _numbers_printed(twin_path: str, names: "tuple[str, ...]" = ()) -> "dict[float, int] | None":
    """The long numbers that the report beside the twin says of the table's values (`_numbers_said`); None where no report stands there or it cannot be read. ``names``: the table's columns.

    THE REPORT LEAVES WITH THE TWIN, and no check read it: version 0.1.0
    printed there a column's largest value, which may be a telephone number
    somebody typed, and the exact scores of one patient. Guarantees: reads
    that one file at most, linear in its length; raises nothing.
    """
    text = _report_read(twin_path)
    return None if text is None else _numbers_said(text, names)


def _report_read(twin_path: str) -> "str | None":
    """The report beside the twin (`_report_beside`); None where none stands there or it cannot be read."""
    named = pathlib.Path(f"{twin_path}")
    try:
        checked = validate_local_path(f"{pathlib.Path(f'{named.parent}', _report_beside(f'{named.stem}'))}", purpose="twin's report")
        if not os.path.isfile(f"{checked}"):
            return None
        return pathlib.Path(f"{checked}").read_text(encoding="utf-8", errors="replace")
    except (OSError, ValueError):
        return None


def _drawn_from_the_record(twin_path: str, names: "tuple[str, ...]") -> "frozenset[str] | None":
    """Of the table's columns, those that the report beside the twin says were drawn from the inside record, in the second line of its head (`cli._inside_report_head`); None where no report stands there, or where its declaration is not whole (`_drawn_listed`)."""
    text = _report_read(twin_path)
    if text is None:
        return None
    lines = _pieces(text[:_REPORT_HEAD_MOST], "\n")
    if len(lines) > 1 and lines[1] == REPORT_TITLE:
        return frozenset()
    if len(lines) < 3 or lines[0][:len(_DRAWN_TITLE)] != _DRAWN_TITLE:
        # ...an empty report, or one cut short, says nothing of how the twin was made (plan P4-D767): a line with none
        # after it may be a part of one.
        return None
    return _drawn_listed(lines[1], names)


def _drawn_listed(line: str, names: "tuple[str, ...]") -> "frozenset[str] | None":
    """The columns that `These N column(s) were drawn from it: a, b.` lists; None where the line is not made, end to end, of N of the table's columns.

    A REPORT CUT INSIDE A NAME WITH A POINT IN IT STILL ENDED WITH ONE (plan P4-D768): `lab.` of `lab.value, address` was a list of no
    column of the table, and `address` passed for one made from the description alone. The list is read from its start, a
    whole column's name at a time, and the number stated must be the number read. Where names with a comma let it be
    read in several ways, every column of any of them counts as drawn, which only makes the check stricter."""
    at = _place_of(line, _DRAWN_SAID)
    stated = line[len("These "):at] if at > 0 and line[:len("These ")] == "These " else ""
    if not stated or len(stated) > 6 or any(figure not in "0123456789" for figure in stated) or line[-1:] != ".":
        return None
    listed = line[at + len(_DRAWN_SAID):-1]
    shown = [(f"{name}", parsing.visible(f"{name}")) for name in names]
    # ...how many names were read up to a place, each with the columns of every way there.
    reached: "dict[tuple[int, int], set[str]]" = {(0, 0): set()}
    waiting = [(0, 0)]
    whole: "set[str] | None" = None
    while waiting:
        waiting = sorted(waiting)
        place, count = waiting[0]
        waiting = waiting[1:]
        for name, seen in shown:
            after = place + len(seen)
            if not seen or listed[place:after] != seen or count >= int(stated):
                continue
            ways = reached[(place, count)] | {name}
            if after == len(listed):
                whole = ways | (whole if whole is not None else set()) if count + 1 == int(stated) else whole
            elif listed[after:after + 2] == ", ":
                spot = (after + 2, count + 1)
                if spot not in reached:
                    reached[spot] = set()
                    waiting += [spot]
                reached[spot] |= ways
    return None if whole is None else frozenset(whole)


def _place_of(text: str, sought: str) -> int:
    """Where a text first holds another; -1 where it does not."""
    for at in range(len(text) - len(sought) + 1):
        if text[at:at + len(sought)] == sought:
            return at
    return -1


def _printed_of_few(read: _Cells, units: "list[int]", printed: "dict[float, int]", plain: "set[int]") -> "set[float]":
    """Of the numbers the report prints (`_numbers_printed`), those that 1 to `RARE_HOLDERS_MOST` people have in a column of numbers: one of `EXACT_FIGURES` figures or more, and a telephone or a record number typed as a plain number among short ones (``plain``, `_long_numbers_among_short`)."""
    holders: "dict[float, set[int]]" = {}
    for row, value in enumerate(read.values):
        if value is None or abs(value) not in printed:
            continue
        if printed[abs(value)] >= EXACT_FIGURES or read.digests[row] in plain:
            people = holders[abs(value)] if abs(value) in holders else set()
            holders[abs(value)] = people | {units[row]} if len(people) <= RARE_HOLDERS_MOST else people
    return {value for value in holders if len(holders[value]) <= RARE_HOLDERS_MOST}


def _of_an_address(character: str) -> bool:
    """Whether a letter, a figure or a mark may stand in an e-mail address beside its `@`."""
    return _holds_a_letter(character) or "0" <= character <= "9" or character in _ADDRESS_MARKS


def _web_addresses(word: str) -> "set[str]":
    """Every web address in a word in small letters, without `://` and `www.`: `https://a.org/x,https://b.org` holds `a.org/x` and `b.org`. Commas, semicolons, bars, quotes and brackets part two of them; what stands behind the last mark is kept whole as well, for an address may hold a comma."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    found: "set[str]" = set()
    whole = f"{_small_word(word)}".replace("://", "www.")
    if "www." in whole:
        found |= {_pieces(whole, "www.")[-1]}
    parted = word.replace(",", " ").replace(";", " ").replace("|", " ").replace("\"", " ").replace("'", " ").replace("<", " ").replace(">", " ")
    parted = parted.replace("(", " ").replace(")", " ").replace("[", " ").replace("]", " ")
    for part in parted.replace("https://", " www.").replace("http://", " www.").replace("://", " www.").split():
        found |= {_small_word(address) for address in _pieces(part, "www.")[1:]}
    return found - {""}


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
    for word in small.split() if "://" in small or "www." in small else ():
        found |= _web_addresses(word)
    if _figures_of(small) >= 9:
        written = " " + small + " "
        for at in range(1, len(written) - _SOCIAL_SECURITY_LONG):
            number = written[at:at + _SOCIAL_SECURITY_LONG]
            if number[3] != number[6] or _figures_of(number) != 9 or _figures_of(written[at - 1] + written[at + _SOCIAL_SECURITY_LONG]):
                continue
            if taxonomy.social_security_form(number) == "separated":
                found |= {number[:3] + number[4:6] + number[7:]}
    return frozenset(found)


def _numbers_of_one(text: str) -> "frozenset[str]":
    """The telephone numbers in a remark (`319-555-0142`, `(319) 555 0142`, `555-0142`) and its whole numbers of `taxonomy.IDENTIFIER_WORD_FIGURES` figures or more (a record's), each its figures alone (plan P4-D771).

    NO DAY AND NO TIME (`3/14/2031 10:35`, `HR 100 2031-03-14`), which a
    twin's remarks have of their own: a telephone's figures stand in groups of
    three, three and four, whatever number follows them (`319-555-0142 98 F`),
    or of three and four that a hyphen or a point joins. Guarantees: linear; a
    fixed function of the text. Raises TypeError for a cell that is not text.
    No I/O.
    """
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    if _figures_of(text) < taxonomy.IDENTIFIER_WORD_FIGURES:
        return frozenset()
    found: "set[str]" = set()
    groups: "list[str]" = []
    joints: "list[str]" = []  # ...the marks before each group
    gap = ""
    for character in text + "x":
        if "0" <= character <= "9":
            if groups and not gap:
                groups[len(groups) - 1] += character
            else:
                groups += [character]
                joints += [gap]
            gap = ""
        elif groups and len(gap) < _FIGURE_GAP_MOST and character in _MARKS_OF_A_TELEPHONE:
            gap += character
        elif groups:
            sizes = [len(group) for group in groups]
            for at in range(len(groups)):
                if sizes[at] >= taxonomy.IDENTIFIER_WORD_FIGURES:
                    found |= {groups[at]}
                elif sizes[at:at + 3] == [3, 3, 4]:
                    found |= {groups[at] + groups[at + 1] + groups[at + 2]}
                elif sizes[at:at + 2] == [3, 4] and joints[at + 1] in ("-", ".") and sizes[max(at - 1, 0):at] != [3]:
                    found |= {groups[at] + groups[at + 1]}
            groups, joints, gap = [], [], ""
    return frozenset(found)


def _numbers_told(texts: "list[str]", read: _Cells, units: "list[int]") -> "set[int]":
    """Of a column of remarks, the telephones and the record numbers in them (`_numbers_of_one`) that 1 to `RARE_HOLDERS_MOST` people have, in whatever words, as digests."""
    holders: "dict[int, set[int]]" = {}
    for row, digest in enumerate(read.digests):
        if not texts[row] or digest == _MISSING_DIGEST:
            continue
        for number in _numbers_of_one(texts[row]):
            key = _digest("n" + number)
            people = holders[key] if key in holders else set()
            holders[key] = people | {units[row]} if len(people) <= RARE_HOLDERS_MOST else people
    return {key for key in holders if len(holders[key]) <= RARE_HOLDERS_MOST}


def _numbers_told_again(texts: "list[str]", held: "set[int]") -> int:
    """How many of a column's twin cells hold one of ``held`` (`_numbers_told`), in whatever words."""
    return sum(1 for text in texts if text and any(_digest("n" + number) in held for number in _numbers_of_one(text)))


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


def _contacts_met(texts: "list[str]", read: _Cells, held: "set[int]") -> "dict[frozenset[int], int]":
    """How many of a column's twin cells hold some of ``held``, in whatever words, by which of them (`_contacts_held`)."""
    memo: "dict[int, frozenset[int]]" = {}
    met: "dict[frozenset[int], int]" = {}
    for row, digest in enumerate(read.digests):
        if not texts[row] or digest == _MISSING_DIGEST:
            continue
        if digest not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            memo[digest] = frozenset(_digest("c" + contact) for contact in _contacts_in(texts[row])) & held
        if memo[digest]:
            met[memo[digest]] = met[memo[digest]] + 1 if memo[digest] in met else 1
    return met


def _homes_of(texts: "list[str]", read: _Cells, own: "frozenset[str] | None" = None, parts: "bool | None" = None) -> "typing.Iterator[tuple[int, list[tuple[int, int, str]]]]":
    """Each row of a column whose text holds a street address, and those it holds, in whatever words, as the writer of the twin reads them: the kind of each, its digest, and the address, `oak lane 28` or `oak lane 28 22`, its town once beside it (`inside_text.addresses_said`); or, where the forms in which a number of the real column is one person's ``own`` are given, those numbers instead, by how each is read, with a word, `kvb 401`, or with another number, `12 104` (`inside_text.own_said`, plan P4-D784); of these, where ``parts`` is given, those alone that hold a part of their text's figures, `call 0142`, or those alone that hold them all."""
    memo: "dict[str, list[tuple[int, int, str]]]" = {}
    for row, digest in enumerate(read.digests):
        text = texts[row]
        if not text or digest == _MISSING_DIGEST:
            continue
        if text not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            said_here = inside_text.addresses_said(text) if own is None else inside_text.own_said(text, own)
            if parts is not None and said_here:
                figures = _figures_of(text)
                said_here = [(said, kind) for said, kind in said_here if (_figures_of(said) < figures) == parts]
            memo[text] = [(kind, _digest("h" + said), said) for said, kind in said_here]
        if memo[text]:
            yield row, memo[text]


def _homes_held(texts: "list[str]", read: _Cells, units: "list[int]", own: "frozenset[str] | None" = None) -> "list[_Homes]":
    """The street addresses in a column's texts (or its numbers of one's ``own``, `_homes_of`) by how many people have them, whatever the rest of the text says, one `_Homes` for each kind; [] where there is none.

    NO CHECK READ ONE, in 0.1.0 neither (plan P4-D782): every number in it is many people's and so is the street, and 9,000 of 9,000 made-up remarks with a real patient's home passed all five.
    """
    alone: "list[dict[int, int]]" = [{} for _kind in range(8)]
    others: "dict[int, set[int]]" = {}
    few: "list[dict[tuple[int, ...], int]]" = [{} for _kind in alone]
    for row, homes in _homes_of(texts, read, own):
        for kind, home, said in homes:
            more = 0
            if home not in alone[kind]:
                alone[kind][home] = units[row]
                more = 1
            elif alone[kind][home] != units[row]:
                people = others[home] if home in others else set()
                others[home] = people | {units[row]} if len(people) <= RARE_HOLDERS_MOST else people
                more = -1 if len(people) < RARE_HOLDERS_MOST == len(others[home]) else 0
            if more:
                lengths = _lengths(said)
                few[kind][lengths] = more + (few[kind][lengths] if lengths in few[kind] else 0)
    found: "list[_Homes]" = []
    for kind, first in enumerate(alone if any(alone) else ()):
        people_at = [1 + len(others[home]) for home in first if home in others]
        shared = [people for people in people_at if people <= RARE_HOLDERS_MOST + 1]
        together = sum(people * people for people in shared) / sum(shared) if shared else 1.0
        told = len(first) - len(people_at) + sum(shared)
        held = {home: home not in others or len(others[home]) < RARE_HOLDERS_MOST for home in first}
        found += [_Homes(held, (sum(shared) + together) / told if told else 0.0, together, few[kind])]
    return found


def _lengths(said: str) -> "tuple[int, ...]":
    """How long each word of an address, or of a number of one's own, is: `call 9321` is (4, 4), `319 9321` is (3, 4)."""
    return tuple([len(piece) for piece in _pieces(said, " ")])


def _homes_met(texts: "list[str]", read: _Cells, units: "list[int]", homes: "list[_Homes]", own: "frozenset[str] | None" = None, parts: "bool | None" = None) -> "tuple[int, int]":
    """How many of the street addresses (or numbers of one's ``own``) that the twin's people have are one that 1 to `RARE_HOLDERS_MOST` real people have, and how many may be, by chance: of the kind of address (`_homes_held`) that passes its number by most. (0, 0) where none is.

    IN A TOWN AS FULL AS THE REAL ONE a made-up house is somebody's now and
    then, and so is one of an honest second sample. Two readings say how
    often, and the lower holds: how many real people have their address with
    one to ten others, families among them; and `HOMES_TIMES` as many as are
    a real one's of the houses next door to the twin's (another last figure)
    and of its streets' houses under its other addresses' numbers. Where
    neither meets one, none is allowed. The tool's own twins hold none
    (`inside_text._another_house`), so nothing more is read of them.
    """
    met: "list[set[tuple[int, int]]]" = [set() for _kind in homes]
    for row, said in _homes_of(texts, read, own, parts):
        for kind, home, _address in said:
            if home in homes[kind].held and homes[kind].held[home]:
                met[kind] |= {(units[row], home)}
    if not any(met):
        return 0, 0
    lived: "list[dict[tuple[int, int], str]]" = [{} for _kind in homes]
    for row, said in _homes_of(texts, read, own, parts):
        for kind, home, address in said:
            if home not in homes[kind].held or homes[kind].held[home]:
                lived[kind][(units[row], home)] = address
    found: "list[tuple[int, int, int]]" = []
    for kind in range(len(homes)):
        if not met[kind]:
            continue
        addresses = [lived[kind][one] for one in lived[kind]]
        numbers = [_pieces(address, " ")[-1] for address in addresses]
        near = [0, 0]
        ways = [0, 0]
        for at in _spread_places(len(addresses), _HOMES_READ):
            street = addresses[at][:len(addresses[at]) - len(numbers[at])]
            next_door = [numbers[at][:-1] + figure for figure in "0123456789" if figure != numbers[at][-1:]]
            for way, tried in enumerate((next_door, [numbers[(at + 7 * step) % len(numbers)] for step in range(1, 10)])):
                for number in tried:
                    home = _digest("h" + street + number)
                    if home not in homes[kind].held or homes[kind].held[home]:
                        ways[way] += 1
                        near[way] += 1 if home in homes[kind].held else 0
        often = max((near[way] + 1) / ways[way] if near[way] else 0.0 for way in (0, 1))
        by_chance = min(HOMES_TIMES * often, homes[kind].share) * len(addresses)
        # ...those of one family, and of one person at several visits, are met together.
        spread = 2.0 * homes[kind].together * len(addresses) / len({unit for unit, _home in lived[kind]})
        allowed = int(spread * _chance_count_at_most(by_chance / spread)) if by_chance else 0
        found += [(len(met[kind]) - allowed, len(met[kind]), allowed)]
    _past, most, allowed = max(found)
    return most, allowed


def _parts_met(texts: "list[str]", read: _Cells, homes: "list[_Homes]", own: "frozenset[str]") -> "tuple[int, int]":
    """In a column of record numbers, how many DIFFERENT numbers of one's ``own`` (`_homes_held`) that are a part of the twin's cells, the last four figures behind `call`, are one that 1 to `RARE_HOLDERS_MOST` real people have, and how many may be, by chance; of the numbers of one kind and one length (`call 9321`, `ext 042`, `319 9321`) that pass their number by most.

    A RECORD NUMBER'S PARTS ARE DRAWN, its whole alone is kept off the real
    ones: 10,000 telephone numbers have nearly every ending there is, and
    the tool's own twins of them were refused, for 9,900 endings that were
    somebody's. Of the DIFFERENT numbers that a twin has, as many are real as
    of those one figure away from them (`_next_door`), where nobody looked;
    in a copy more are, however many it has. How many a twin has is counted,
    not reckoned: the tool deals them out evenly, 3,700 endings to 4,000
    patients where figures drawn at random take 3,300, and its own twins were
    refused for that as well. Where nearly all there are are somebody's, as
    many of a twin's are, give or take a few; where all are, any twin's are,
    and a number of them says nothing of anybody.
    """
    # Of each kind, every different number of the twin that nobody or 1 to `RARE_HOLDERS_MOST` real people have...
    seen: "list[set[int]]" = [set() for _kind in homes]
    # ...by their lengths how many, and how many of them are a real one's...
    count: "list[dict[tuple[int, ...], list[int]]]" = [{} for _kind in homes]
    # ...and `_HOMES_READ` of them at most, every second, fourth or eighth, chosen by what they are.
    some: "list[dict[tuple[int, ...], dict[int, str]]]" = [{} for _kind in homes]
    for _row, said in _homes_of(texts, read, own, True):
        for kind, home, number in said:
            real = home in homes[kind].held
            if home in seen[kind] or real and not homes[kind].held[home]:
                continue
            seen[kind] |= {home}
            lengths = _lengths(number)
            if lengths not in count[kind]:
                count[kind][lengths], some[kind][lengths] = [0, 0, 1], {}
            told = count[kind][lengths]
            told[0] += 1
            told[1] += 1 if real else 0
            if home % told[2] == 0:
                some[kind][lengths][home] = number
            if len(some[kind][lengths]) > _HOMES_READ:
                told[2] = 2 * told[2]
                some[kind][lengths] = {one: some[kind][lengths][one] for one in some[kind][lengths] if one % told[2] == 0}
    found: "list[tuple[int, int, int]]" = []
    for kind in range(len(homes)):
        for lengths in count[kind]:
            different, met, every = count[kind][lengths]
            if not met or not some[kind][lengths]:
                continue
            near = _next_door([some[kind][lengths][home] for home in some[kind][lengths]], homes[kind])
            by_chance = near * different
            allowed = _chance_count_at_most(by_chance)
            if by_chance > _CHANCE_POISSON_MOST:
                # ...a count that strays the less, the more of all there are the twin has; and the nine next door stray with it.
                strays = by_chance * (1.0 - near) * (max(0.0, 1.0 - by_chance / homes[kind].few[lengths]) * 100.0 / 81 + every - 1)
                allowed = int(by_chance + (NOISE_ERRORS + 1) * math.sqrt(strays)) + 1
            found += [(met - allowed, met, allowed)]
    _past, most, allowed = max(found) if found else (0, 0, 0)
    return most, allowed


def _next_door(numbers: "list[str]", homes: _Homes) -> float:
    """What share of a twin's ``numbers``, all of the same lengths, would be a real person's had nobody looked: as many as of those one figure away from them are, those of many people left out.

    They are changed at the figure where most are somebody's: some keep one
    figure of theirs, or a whole piece (`ext 4500`, the 319 of `319 9321`).
    """
    near = [0] * len(numbers[0])
    ways = [0] * len(near)
    for number in numbers:
        for place, was in enumerate(number):
            for figure in "0123456789" if was in "0123456789" else "":
                home = _digest("h" + number[:place] + figure + number[place + 1:]) if figure != was else 0
                if home and (home not in homes.held or homes.held[home]):
                    ways[place] += 1
                    near[place] += 1 if home in homes.held else 0
    # ...a place where fewer than half of them have a figure says nothing of the others.
    told = [near[place] / ways[place] for place in range(len(ways)) if ways[place] and 2 * ways[place] >= max(ways)]
    return min(1.0, max(told, default=0.0) + 1.0 / 9 / len(numbers))


def _told_texts(column: ColumnPlan, texts: "list[str]", read: _Cells, few: "set[int]") -> "set[int]":
    """Of a column's texts of few people (``few``, digests), those that say who whatever column they stand in, as digests of a text: a name, a relative, a contact, a number that points to one person; a day too where they were typed among values. A plain word, rare here and common in the remarks (`hemolyzed`), says nothing of anybody.

    In a column of texts a day alone, or a number of fewer than `_TOLD_FIGURES`
    figures, is none: the twin's other remarks have days and numbers of their
    own, and one of them is somebody's by chance.
    """
    found: "set[int]" = set()
    judged: "set[int]" = set()
    typed = bool(_among(column))
    for row, digest in enumerate(read.digests):
        if digest not in few or digest in judged or not texts[row]:
            continue
        judged |= {digest}
        text = texts[row]
        shown = _shown_by(text)
        if typed:
            says = _says_who(column, text) or _points_at_one(text) or shown == _SHOWS_A_DAY
        else:
            says = shown not in (_SHOWS_NOTHING, _SHOWS_A_NAME, _SHOWS_A_DAY) and (
                not _figures_of(text) or _figures_of(text) >= _TOLD_FIGURES)
        if says:
            found |= {_digest("t" + parsing.folded(text))}
    return found


def _holds_addresses(cells: "list[str]") -> bool:
    """Whether an identifier column is one of e-mail addresses, web addresses or social security numbers: one in ten of its values read is (`_contacts_in`)."""
    values = _spread_values([cell for cell in cells if not parsing.is_missing_text(cell)])
    return bool(values) and 10 * sum(1 for value in values if _contacts_in(value)) >= len(values)


def _marks_of(text: str, named: bool) -> "frozenset[int]":
    """What a text may tell of a person, as digests: itself, the addresses in it (`_contacts_in`) and, where asked (``named``), its names of two words or more and its numbers of `_TOLD_FIGURES` figures or more (`elements`)."""
    found = {_digest("t" + parsing.folded(text))} | {_digest("c" + contact) for contact in _contacts_in(text)}
    if named:
        found |= {_digest("e" + element) for element in elements(text, False) if element[:1] != "#" or len(element) > _TOLD_FIGURES}
    return frozenset(found)


def _told_here(real: _Real, at: int, texts: "list[str]", read: _Cells) -> "dict[frozenset[int], int]":
    """How many cells of the twin's column ``at`` hold what tells a person in ANOTHER column of the real table, by what they hold (the outside review of 0.1.1, item 2).

    EACH COLUMN WAS HELD TO ITS OWN REAL TEXTS ALONE: one patient's `daughter
    Maria Brisk called`, typed among the amounts, stood in the twin's remarks
    and met nothing, and so did an e-mail address. Sought here are the texts
    of few people that say who (`_told_texts`), the names and long numbers in
    them, and the addresses few people have, those of a column of addresses
    too. In a column of identifiers, whose names and numbers the twin makes
    up and `_met_elsewhere` judges, only whole texts and addresses. What more
    people hold over the whole table, and what this very column holds in the
    real one, is left out afterwards, by a second reading, only where the twin
    holds any (`_leave_held_out`).
    """
    told = [real.told[other] for other in real.told if other != at]
    addresses = [real.contacts[other] for other in real.contacts if other != at]
    keys = [real.identifier_sets[other] for other in real.addressed if other != at]
    if not (told or addresses or keys):
        return {}
    named = real.plan.columns[at].kind != KIND_IDENTIFIER and any(inside for _whole, inside in told)
    memo: "dict[str, frozenset[int]]" = {}
    met: "dict[frozenset[int], int]" = {}
    for text, digest in zip(texts, read.digests):
        if not text or digest == _MISSING_DIGEST:
            continue
        if text not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            held = {
                mark for mark in _marks_of(text, named)
                if any(mark in whole or mark in inside for whole, inside in told) or any(mark in few for few in addresses)
            }
            if keys:
                held |= {
                    _digest("c" + contact) for contact in _contacts_in(text)
                    if any(_digest("k" + opened + parsing.merged_key(contact)) in column for column in keys for opened in _OPENED)
                }
            memo[text] = frozenset(held)
        if memo[text]:
            met[memo[text]] = met[memo[text]] + 1 if memo[text] in met else 1
    return met


def _leave_held_out(table: reading.Table, real: _Real, twin: _Twin, units: "list[int]") -> None:
    """Of what the twin's columns hold of other columns' texts, names and addresses (``twin.told``), and of their own addresses, what more than `RARE_HOLDERS_MOST` people hold over the whole real table left out; of the first also what that very column holds itself, which its own rules have judged. Read only where a twin holds any."""
    people: "dict[int, set[int]]" = {
        mark: set() for held in (twin.told, twin.contacts) for at in held for marks in held[at] for mark in marks
    }
    own: "dict[int, set[int]]" = {at: set() for at in twin.told}
    for at in range(len(real.plan.columns)) if people else ():
        if at == real.plan.person:
            continue
        column = real.plan.columns[at]
        cells = reading.column_values(table, at)
        texts = _texts_among(column, cells, _read_cells(column, cells, False))
        memo: "dict[str, frozenset[int]]" = {}
        for row, text in enumerate(texts):
            if not text:
                continue
            if text not in memo:
                if len(memo) >= _MEMO_MOST:
                    memo = {}
                memo[text] = frozenset(mark for mark in _marks_of(text, True) if mark in people)
            for mark in memo[text]:
                if len(people[mark]) <= RARE_HOLDERS_MOST:
                    people[mark] |= {units[row]}
                if at in own:
                    own[at] |= {mark}
    many = {mark for mark in people if len(people[mark]) > RARE_HOLDERS_MOST}
    for at in list(twin.told):
        left = {marks: twin.told[at][marks] for marks in twin.told[at] if marks - many - own[at]}
        twin.told = {place: left if place == at else twin.told[place] for place in twin.told if left or place != at}
    for at in list(twin.contacts):
        left = {marks: twin.contacts[at][marks] for marks in twin.contacts[at] if marks - many}
        twin.contacts = {place: left if place == at else twin.contacts[place] for place in twin.contacts if left or place != at}


def _words_of(text: str) -> "list[str]":
    """A remark's words in small letters, without the marks around them."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return [word for word in [_small_word(part) for part in text.split()] if word]


def _remarks_met(cells: "list[str]", read: _Cells, held: "set[int]") -> "tuple[dict[str, int], dict[int, int]]":
    """The twin's remarks that equal a real one, each text with its cells, and how many of the twin's remarks have so many words."""
    met: "dict[str, int]" = {}
    long: "dict[int, int]" = {}
    for cell, digest in zip(cells, read.digests):
        if digest == _MISSING_DIGEST:
            continue
        _count_in(long, len(_words_of(cell)), 1)
        if digest in held:
            met[cell] = met[cell] + 1 if cell in met else 1
    return met, long


def _says_nobody(text: str) -> bool:
    """Whether a remark says nothing that points to a person: no name, contact, age past 89, day or address (`_shown_by`, `taxonomy.passes_the_word_screen`), no number that does (`_points_at_one`)."""
    return (_shown_by(text) == _SHOWS_NOTHING and taxonomy.passes_the_word_screen(text, False) and not _points_at_one(text)
            and not _contacts_in(text))


def _remarks_by_chance(table: reading.Table, real: _Real, twin: _Twin, units: "list[int]") -> None:
    """Of the twin's remarks that equal a real one (``twin.remarks``), those that chance makes, no longer counted as copied (``twin.identifiers``) and kept apart (``twin.chance``).

    A COLUMN OF REMARKS IS READ AS AN IDENTIFIER, for nearly each row holds
    one patient's own words, and one cell that equals a real one refused the
    twin. But short remarks made of words that everybody writes meet: two
    halves of the real patients do so more often than a good twin, whose
    remarks are made up from those very words, meets the real ones.

    CHANCE MAKES ONLY a remark each of whose words more than
    `RARE_HOLDERS_MOST` people write in the column, and that says nothing of
    a person (`_says_nobody`): any other counts, one is enough. It is judged
    by its number of words, for a remark of three words meets often and one
    of twelve never: at each, up to what one half of the real people gives
    against the other (`_allowed_rate`), and none where the halves never meet.
    EVERY SPELLING OF A REMARK SPEAKS FOR IT, the real table's and the twin's
    (the outside review of 0.1.1): `Dr Ai` is a person, be it written `dr ai`
    in the twin, and a remark with `!` behind it is one more of the same.
    Read only where a twin holds any. No I/O but the table's own reading.
    """
    for at in twin.remarks:
        met, written = twin.remarks[at]
        column = real.plan.columns[at]
        cells = reading.column_values(table, at)
        digests = _read_cells(column, cells, False).digests
        sides: "list[set[int]]" = [set(), set()]
        for row, digest in enumerate(digests):
            if digest != _MISSING_DIGEST:
                sides[real.halves[row]] |= {digest}
        both = sides[0] & sides[1]
        known = list(met)
        texts = _read_cells(column, known, False).digests
        # ...each of those remarks as the real table writes it and, one the twin holds, as the twin does.
        spelled: "dict[int, set[str]]" = {digest: set() for digest in both | set(texts)}
        for row, digest in enumerate(digests):
            if digest in spelled:
                spelled[digest] |= {cells[row]}
        said: "dict[int, set[str]]" = {digest: set() for digest in texts}
        for text, digest in zip(known, texts):
            said[digest] |= {text}
        # ...who writes each of them, and each of their words.
        people: "dict[int, set[int]]" = {digest: set() for digest in spelled}
        writers: "dict[str, set[int]]" = {
            word: set() for held in (spelled, said) for digest in held for text in held[digest] for word in _words_of(text)
        }
        long = bytearray(len(cells))
        for row, digest in enumerate(digests):
            if digest == _MISSING_DIGEST:
                continue
            words = _words_of(cells[row])
            long[row] = min(len(words), REMARK_WORDS_MOST)
            if digest in people and len(people[digest]) <= RARE_HOLDERS_MOST:
                people[digest] |= {units[row]}
            for word in words:
                if word in writers and len(writers[word]) <= RARE_HOLDERS_MOST:
                    writers[word] |= {units[row]}
        common = {word for word in writers if len(writers[word]) > RARE_HOLDERS_MOST}
        ordinary = {
            digest for digest in spelled
            if 0 < len(people[digest]) <= RARE_HOLDERS_MOST and all(_says_nobody(text) for text in spelled[digest])
            and all(_says_nobody(text) and set(_words_of(text)) <= common for text in (said[digest] if digest in said else ()))
            and any(set(_words_of(text)) <= common for text in spelled[digest])
        }
        tallies: "dict[int, _Tally]" = {}
        matched: "dict[int, int]" = {}
        rows: "dict[int, int]" = {}
        for row, digest in enumerate(digests):
            if digest == _MISSING_DIGEST:
                continue
            tally = tallies[long[row]] if long[row] in tallies else _Tally()
            tallies[long[row]] = tally
            hit = 1 if digest in both and digest in ordinary else 0
            if real.halves[row] == 0:
                tally.first_total += 1
                tally.first_in_second += hit
            else:
                tally.second_total += 1
                tally.second_in_first += hit
            _count_in(rows, units[row], 1)
            _count_in(matched, units[row], hit)
        design = _design_effect(matched, rows)
        for words_long in written:
            size = min(words_long, REMARK_WORDS_MOST)
            if size in tallies:
                tallies[size].twin_total += written[words_long]
                tallies[size].design = design
        cells_of: "dict[int, int]" = {}
        for text, digest in zip(known, texts):
            size = min(len(_words_of(text)), REMARK_WORDS_MOST)
            if digest not in ordinary or size not in tallies:
                continue
            copies = met[text]
            first, second = digest in sides[0], digest in sides[1]
            tallies[size].twin_in_first += copies if first else 0
            tallies[size].twin_in_second += copies if second else 0
            tallies[size].twin_in_both += copies if first and second else 0
            _count_in(cells_of, size, copies)
        by_chance = 0
        most = 0
        for size in cells_of:
            tally = tallies[size]
            if not (tally.first_in_second + tally.second_in_first and tally.first_total and tally.second_total):
                continue
            rate, _fresh, allowed = _allowed_rate(tally, False)
            most += int(allowed * tally.twin_total)
            if rate <= allowed:
                by_chance += cells_of[size]
        twin.chance[at] = (by_chance, most)
        twin.identifiers = [
            (name, equal - by_chance if name == column.name else equal) for name, equal in twin.identifiers
        ]


def _in_words(column: ColumnPlan, cells: "list[str]") -> bool:
    """Whether a column is read for two words that few people write near each other (`_pairs_of_few`): one of texts, or one of identifiers by its values alone, no key's name on it, half of whose values have `REMARK_WORDS` words with a letter or more: remarks, those that name somebody in every second row too, and no column of keys, telephones or names. One of lists (`_a_list`) is read however few words a list has, and where the column has few different ones (plan P4-D781)."""
    if column.kind == KIND_TEXT:
        return True
    if column.kind not in (KIND_IDENTIFIER, KIND_LABEL) or named_as_an_identifier(column.name):
        return False
    present = [cell for cell in cells if not parsing.is_missing_text(cell)]
    if _a_list(present):
        return True
    read = [present[at] for at in _spread_places(len(present), KIND_SAMPLE)] if column.kind == KIND_IDENTIFIER else []
    long = sum(1 for cell in read if sum(1 for word in _name_parts(cell) if _holds_a_letter(word)) >= REMARK_WORDS)
    return bool(read) and 2 * long >= len(read)


def _a_whole_word(part: str) -> bool:
    """Whether a part of a text is a word, the marks around it set aside (`_WORD_MARKS`): it opens with a letter and ends with another, and no figure stands in it (`MEADOW`, `O'NEILL`; not `A942871`, `B`)."""
    if not isinstance(part, str):
        raise TypeError(_NOT_TEXT)
    bare = part.strip(_WORD_MARKS)
    return (len(bare) > 1 and _holds_a_letter(bare[:1]) and _holds_a_letter(bare[-1:])
            and not any("0" <= character <= "9" for character in bare))


def _said_in_words(text: str) -> bool:
    """Whether a record number's cell is a text in words and no key: it has a space inside, and one of its parts is a word (`4958 MEADOW LANE, BRIARFORD 93171`, `SCREW A942871`; not `P0001234-03`, `942 871 550`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    parts = text.split()
    return len(parts) > 1 and any(_a_whole_word(part) for part in parts)


def _words_joined(text: str) -> str:
    """The words before the first long number of a text whose words marks part and no space does (`HIP-STEM` of `HIP-STEM-94287150`), in small letters; "" where it has a space, no such number, or no word before it. What stands against the number is the number's own letter (`A942871`)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    at = _next_place(_noughts(text), 0, False)
    if at <= 0 or len(text.split()) != 1:
        return ""
    said = word = ""
    for character in text[:at]:
        if _holds_a_letter(character) or "0" <= character <= "9" or character in "'\u2019":
            word = word + character
            continue
        said = f"{said} {_small_word(word)}" if _a_whole_word(word) else said
        word = ""
    return said


def _long_numbers_in(text: str, points: bool = True) -> "list[str]":
    """The numbers in a text that the writer of the twin keeps off the real ones where words stand around them, read as it reads them (`_long_numbers_of`; plans P4-D758 and P4-D759)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    return [number for part in text.split() for number in _long_numbers_of(part, points)]


def _long_numbers_of(part: str, points: bool) -> "list[str]":
    """The long numbers in one part of a text, no space inside.

    A run of `inside_text.OPENING_RUN` figures or more, whatever letter or
    mark stands beside it (`93171` in `93171-4009`, `942871` in `A942871`;
    `inside_text._openings`); and with ``points`` a number with
    `inside_text.FRACTION_RUN` figures or more behind its point, whole and
    without its sign (`40.75113`, a latitude; `inside_text._fractions_in`):
    the figures behind a point alone are anybody's by chance. Linear.
    Raises TypeError for a part that is not text. No I/O.
    """
    if not isinstance(part, str):
        raise TypeError(_NOT_TEXT)
    found: "list[str]" = []
    # ...the letters and the marks around it are no part of a number: a word leaves nothing.
    held = part.strip(_AROUND_A_NUMBER)
    if len(held) < inside_text.OPENING_RUN:
        return found
    start = point = -1
    for at, character in enumerate(held + " "):
        if "0" <= character <= "9":
            start = at if start < 0 else start
        elif character == "." and start >= 0 and point < 0 and "0" <= held[at + 1:at + 2] <= "9":
            point = at
        elif start >= 0:
            whole = at if point < 0 else point
            if whole - start >= inside_text.OPENING_RUN:
                found += [held[start:whole]]
            if points and point >= 0 and at - point > inside_text.FRACTION_RUN:
                found += [held[start:at]]
            start = point = -1
    return found


def _runs_held(cells: "list[str]") -> "set[int]":
    """The long numbers (`_long_numbers_in`) that stand among the words of a column of record numbers (`_said_in_words`), as hashes; none for a column of keys (plan P4-D759).

    A RECORD NUMBER'S CELL WAS COMPARED WHOLE. In a column of addresses or
    of implants the street or the name was made up and the postal code or
    the lot behind it was a real one, on 22,681 of 27,216 cells, wherever
    eleven patients or more share it, and every check passed. Safe Harbor
    lets out three figures of a postal code, and no serial number.

    A number behind a point is read where the writer writes the column as
    words (`inside_text.wordy`). Beside one word alone (`OAK 40.751`) it is
    a key's, drawn figure by figure: 3,628 of 21,000 twin cells held a real
    one where chance makes 3,650.

    WORDS THAT MARKS PART ARE WORDS TOO (plan P4-D773): `HIP-STEM-94287150`
    was a key, compared whole, and the same serial behind `KNEE-TRAY-` was
    met by nothing, in every cell of a twin. Read so where the words are of
    two kinds or more: behind one opening (`PAT-0012345`) the whole cell
    says it already.
    """
    held: "set[int]" = set()
    joined: "set[int]" = set()
    kinds: "set[str]" = set()
    points = inside_text.wordy(cells)
    before = ""
    for cell in cells:
        if cell == before:
            continue
        before = cell
        if _said_in_words(cell):
            held |= {hash(run) for run in _long_numbers_in(cell, points)}
            continue
        words = _words_joined(cell)
        if words:
            kinds |= {words}
            joined |= {hash(run) for run in _long_numbers_in(cell, False)}
    return held | joined if len(kinds) > 1 else held


def _runs_met(cells: "list[str]", held: "set[int]") -> "tuple[int, int, float, int]":
    """How many of a twin column's cells hold a long number of the real column's words (``held``, `_runs_held`), however many people share it; how many different ones; and how many chance would make, in how many cells at most (`_by_chance`)."""
    memo: "dict[str, list[int]]" = {}
    met = 0
    different: "set[int]" = set()
    for cell in cells:
        if cell not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            memo[cell] = [run for run in [hash(run) for run in _long_numbers_in(cell)] if run in held]
        if memo[cell]:
            met += 1
            different |= set(memo[cell])
    if not met:
        return 0, 0, 0.0, 0
    others: "dict[str, int]" = {}
    for cell in cells:
        for run in _long_numbers_in(cell):
            if hash(run) not in held:
                others[run] = others[run] + 1 if run in others else 1
    return (met, len(different), *_by_chance(others, held, len(different), met))


def _by_chance(others: "dict[str, int]", held: "set[int]", different: int, met: int) -> "tuple[float, int]":
    """How many of a twin column's different numbers chance would make real ones (``held``, hashes), and in how many of its cells at most.

    BY CHANCE: of the twin's ``others``, each with the cells it stands in,
    the share that become a real one with their last figure changed, each of
    nine ways, taken of all its different numbers, the ``different`` real
    ones among them. Read of the others alone, so that numbers copied side
    by side do not answer for each other.

    AND NO REAL ONE STANDS MORE OFTEN THAN THE MADE-UP ONES DO: 81 real codes
    were no more different ones than chance makes among 18,000 made up, but
    they stood in 2,302 cells and those in one each. In cells, then: that
    share of them all, `NOISE_ERRORS` standard errors of cells drawn number
    by number, and the most that one made-up number stands in. (0.0, 0) where
    there is no other number, or none that is near a real one.
    """
    changed = sum(1 for run in others for figure in "0123456789" if figure != run[-1:] and hash(run[:-1] + figure) in held)
    if not changed:
        return 0.0, 0
    share = changed / (9 * len(others))
    stand = sum(others[run] for run in others)
    spread = math.sqrt(share * sum(others[run] * others[run] for run in others))
    return share * (different + len(others)), int(share * (met + stand) + NOISE_ERRORS * spread) + max(others[run] for run in others)


def _noughts(text: str) -> str:
    """A text with each figure written as a nought, as long as it was."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    low = text.replace("1", "0").replace("2", "0").replace("3", "0").replace("4", "0").replace("5", "0")
    return low.replace("6", "0").replace("7", "0").replace("8", "0").replace("9", "0")


def _words_before(text: str) -> "tuple[list[str], list[str], list[str]]":
    """The words of what stands before a number: each in small letters without its marks, the mark that closes it (a comma, a sentence's end or none), and each as it is written. A semicolon, a bar, a new line and the marks of a message's fields (`Briarford^MN`) close a word as a comma does."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    spaced = text.replace(",", ", ").replace(";", ", ").replace("|", ", ").replace("\n", ", ").replace(":", " ").replace("=", " ")
    spaced = spaced.replace("^", ", ").replace("~", ", ").replace("\\", ", ").replace("_", " ").replace("#", " ")
    spaced = spaced.replace("(", " ").replace(")", " ").replace("[", " ").replace("]", " ").replace('"', " ")
    small: "list[str]" = []
    closed: "list[str]" = []
    written: "list[str]" = []
    for word in spaced.split():
        bare = f"{_small_word(word)}".rstrip(_DASHES)
        if not bare:
            if closed and "," in word:
                closed[-1] = ","
            continue
        last = word[-1:]
        small += [bare]
        # ...a point ends a sentence, but behind an abbreviation (`Rd.`, `D.C.`).
        ends = last in ".!?" and "." not in bare and (bare not in _SHORT_WORDS or bare in _LONG_STREETS)
        closed += ["," if last == "," else "." if ends else ""]
        written += [_unmarked(word)]
    return small, closed, written


def _unmarked(word: str) -> str:
    """A word without the marks around it (`_WORD_MARKS`), as it is written."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    return word.strip(_WORD_MARKS)


def _in_its_state(letters: str, code: str) -> bool:
    """Whether a postal code is one of the state's with these letters, in capitals (`_AREAS_OF_A_STATE`)."""
    area = int(code[:3])
    return letters in _AREAS_OF_A_STATE and any(first <= area <= last for first, last in _AREAS_OF_A_STATE[letters])


def _bare_letters(word: str) -> str:
    """A word without its points and a dash at its end: `D.C` and `MN-` are a state's letters."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    return word.replace(".", "").rstrip(_DASHES)


def _behind_a_street(small: "list[str]", closed: "list[str]") -> int:
    """How surely a street's line stands before a number (`_words_before`; `_A_STREET`, `_MAYBE_A_STREET`, `_NO_STREET`): a house's number (`_a_houses_number`) and up to `_STREETS_NAME` words on a word that closes a street's name (`_STREETS`), or a highway's or a post box's (`_a_numbered_line`); then `_BEHIND_A_STREET` words at most, a town's, and no sentence's end.

    MAYBE ONE where the closing word is medicine's too and the number stands
    behind another word: `METHOTREXATE 25 PEN SQ 43547` is written as
    `Northside Clinic 12 Mill Ct 93171` is.
    """
    found = _NO_STREET
    for at in range(len(small) - 1, max(-1, len(small) - 2 - _BEHIND_A_STREET), -1):
        if closed[at] == ".":
            break
        if small[at] in _STREETS:
            for back in range(max(0, at - _STREETS_NAME), at):
                if _a_houses_number(small, closed, back, at):
                    sure = small[at] not in _STREETS_IN_MEDICINE or _opens_a_line(small, closed, back)
                    found = max(found, _A_STREET if sure else _MAYBE_A_STREET)
        if at > 0 and "0" <= small[at][:1] <= "9":
            found = max(found, _a_numbered_line(small, closed, at))
    return found


def _opens_a_line(small: "list[str]", closed: "list[str]", at: int) -> bool:
    """Whether the word at ``at`` opens a text, a part of it, or an address in a sentence (`lives at 12 Mill Ct`)."""
    return at == 0 or closed[at - 1] != "" or small[at - 1] in _LEADS_TO_AN_ADDRESS


def _numbers_a_house(word: str) -> bool:
    """Whether a word in small letters is written as a house's number: figures, and a letter or a second number behind them or none (`12`, `12b`, `12-14`). Not `20mg`, `0.5` or `3d`."""
    if not isinstance(word, str):
        raise TypeError(_NOT_TEXT)
    bare = word[:-1] if word[-1:] in ("a", "b", "c") else word
    parts = bare.replace("/", "-").split("-")
    return len(parts) < 3 and all(_all_figures(part) for part in parts)


def _a_houses_number(small: "list[str]", closed: "list[str]", back: int, at: int) -> bool:
    """Whether the word at ``back`` is a house's number before the street that the one at ``at`` closes: a name stands between (`12 Mill Road`), or it is an ordinal right before it (`3rd St`). Not a number that a comma closes, nor `2 drains in place`; and before a word of medicine none that counts or measures (`3 way`, `64 slice CT`, `5000 units SQ`, `3 D CT`)."""
    if back + 1 == at:
        return small[back][-2:] in ("st", "nd", "rd", "th") and _all_figures(small[back][:-2])
    before = small[at - 1]
    if not _numbers_a_house(small[back]) or closed[back] == "," or before in _BEFORE_NO_STREET:
        return False
    if small[at] not in _STREETS_IN_MEDICINE:
        return True
    behind = _pieces(small[back + 1], "/")[0]
    if behind in ("a", "d", "g", "l", "u") or before == "a":
        # ...a letter that is a unit or a dimension (`5000 U SQ`, `3 D CT`): a street's name before `St` alone (`40 D St`).
        return small[at] == "st"
    return not (behind in _COUNTED or behind in _SAYS_AN_AMOUNT or before in _SAYS_AN_AMOUNT or _all_figures(before))


def _a_numbered_line(small: "list[str]", closed: "list[str]", at: int) -> int:
    """How surely the number at ``at`` is a highway's or a post box's (`_behind_a_street`). Surely, behind `Highway` or `POB`, or behind a box after a post office's word or a route's number (`PO Box 12`, `RR 2 Box 40`). Behind `Route`, or a box that opens the text or a part of it with a town behind its number, surely where a comma closes the number or a house's stands before (`Box 12, Oldford`, `88 Route 6`), and maybe otherwise (`ROUTE 2 IV`, `BOX 12 GLOVES`). `GLOVES, BOX 100` is none."""
    word = small[at - 1]
    if word in ("hwy", "highway", "pob", "pobox"):
        return _A_STREET
    if word == "box":
        if at > 1 and (small[at - 2] in _BOXES or (at > 2 and "0" <= small[at - 2][:1] <= "9" and small[at - 3] in _BOXES)):
            return _A_STREET
        if at + 1 == len(small) or not _opens_a_line(small, closed, at - 1):
            return _NO_STREET
    elif word not in ("route", "rte"):
        return _NO_STREET
    return _A_STREET if closed[at] == "," or (at > 1 and _numbers_a_house(small[at - 2])) else _MAYBE_A_STREET


def _behind_a_states_name(small: "list[str]", code: str) -> str:
    """The state's name right before five figures, with an equals sign before it where they are one of its postal codes (`Oldford, Minnesota 55801`) and a tilde where they are none (`Health Plan of Texas 43547`); '' for no state's name."""
    name = found = ""
    for word in small[:-4:-1]:
        name = f"{word} {name}" if name else word
        if name in _STATES_BY_NAME:
            if _in_its_state(_STATES_BY_NAME[name], code):
                return f"={name}"
            found = f"~{name}"
    return found


def _behind_a_town(small: "list[str]", closed: "list[str]", name: str) -> bool:
    """Whether a word that can be a town's and a comma stand before the state's ``name``, the last words before a number: `Oldford, Texas 75185`, not `Health Plan of Texas 75185`."""
    at = len(small) - len(_pieces(name, " ")) - 1
    return at >= 0 and closed[at] == "," and _may_be_a_town(small[at]) and not any("0" <= character <= "9" for character in small[at])


def _states_letters(small: "list[str]", written: "list[str]", street: bool, low: bool) -> str:
    """The two letters of a state right before a number, in capitals, or '' for none; ``street``: a street's line stands before them, ``low``: they are written small behind a capital.

    None: letters behind a number (`97140 OR 97110`), but behind a street;
    `or`, `in` and the like in small letters behind a capital; and `ID`
    behind a word that says which number it is, or behind none.
    """
    capitals = f"{_bare_letters(written[-1])}".upper()
    if capitals not in _AREAS_OF_A_STATE:
        return ""
    before = small[-2] if len(small) > 1 else ""
    if capitals == "ID" and (not before or before in _SAYS_WHICH_NUMBER):
        return ""
    if street:
        return capitals
    if "0" <= before[:1] <= "9" or (capitals in _STATES_THAT_ARE_WORDS and low):
        return ""
    return capitals


def _opens_a_street(after: str) -> bool:
    """Whether what follows a number at the start of a cell makes it a house's (`12345 Meadow Lane`)."""
    small, _closed, _written = _words_before(after[:_READ_BEFORE])
    return any(word in _STREETS for word in small[:_STREETS_NAME])


def _placed(before: str, code: str, after: str, named: bool) -> "str | None":
    """How five figures stand in a text, what stands ``before`` them and ``after`` them given: '' where they stand as a postal code does, a comma and the word before them where only a word and a comma do (`_towns_say_so`), a hyphen and that word where only their last four do (`_fours_say_so`), a plus and the letters where a state's do and an exclamation mark and the letters where they are no code of that state, the letters small where they stand against the number, an equals sign or a tilde and the state's name in the same way (`_letters_say_so`), a question mark where what stands before may be a street's line (`_behind_a_street`), None where they do not (`_places_in`)."""
    if not isinstance(before, str):
        raise TypeError(_NOT_TEXT)
    if code in _NO_CODES:
        return None
    # ...BEHIND THE CODE: its last four figures (`93171-4009`; not `12345-6`, a laboratory's code), no other figure, letter, share or
    # fraction, and no word that says what the number counts (`25000 units`, `10000/mm3`).
    four = len(after) > 4 and after[0] in _DASHES and _all_figures(after[1:5]) and not _goes_on(after[5:7])
    rest = after[5:] if four else after
    if _goes_on(rest[:2]) or rest[:1] in ("%", "$", "\u20ac", "\u00a3", "+"):
        return None
    # ...a mark and then a word or, behind a comma, a number right against it (`MN 55801/home`, `Oldford,MN,55801,1234`).
    beside = rest[:1] in _BESIDE_ITS_END and parsing.trimmed(rest[1:2]) != ""
    behind, _closed, _written = _words_before(rest[1:_BETWEEN_MOST]) if beside or not parsing.trimmed(rest[:1]) else ([], [], [])
    if behind and _pieces(behind[0], "/")[0] in _SAYS_AN_AMOUNT:
        return None
    small, closed, written = _words_before(before[-_READ_BEFORE:])
    if len(small) > 1 and small[-1] in _COUNTRYS_LETTERS and (small[-2] in _STATES_BY_NAME or f"{_bare_letters(written[-2])}".upper() in _AREAS_OF_A_STATE):
        small, closed, written = small[:-1], closed[:-1], written[:-1]
    stuck = parsing.trimmed(before[-1:])
    # ...AGAINST THE CODE a letter, a figure or a mark: `MN55001`, `ZIP-93171` or `Briarford/MN/55001` is one by what stands before it;
    # not `A93171`, `12-93171`, `$12500`, `0.12500`, nor what only may be one.
    apart = stuck in ",;:=([|\"'"
    loose = apart and not beside
    if not small or (not apart and "0" <= small[-1][-1:] <= "9"):
        # ...the whole cell, or its first number: a postal code by the column's name, and no house's number, or by its last four.
        return None if not loose else "" if named and not _opens_a_street(rest) else "-" if four else None
    said = small[-1]
    if _says_a_postal_code(small) or (behind and behind[0] in POSTAL_WORDS):
        return ""
    parted = apart or stuck in _PARTS_A_LINE
    named = named and parted
    street = _behind_a_street(small, closed)
    # ...a word written small though a capital stands before it: a thing's (`Hernia repair, inguinal`), seldom a town's.
    low = written[-1] == said and before.lower() != before
    shut, dashed = stuck in ("(", "["), parsing.trimmed(before)[-1:] in _DASHES
    letters, state = _states_letters(small, written, street == _A_STREET, low), _behind_a_states_name(small, code)
    within = letters != "" and _in_its_state(letters, code)
    # ...TWO SIGNS OF AN ADDRESS IN ONE TEXT are no word of medicine: a state and one of its own codes, and a street's line before it,
    # its last four behind it or, before a state's name, a town. The column's other texts have no say in it (`_letters_say_so`).
    if (within and (street or four)) or (state[:1] == "=" and (street or four or _behind_a_town(small, closed, state[1:]))):
        return ""
    if letters and not parted:
        # ...`MN55801`: a key opens so, too.
        return f"{'+' if within else '!'}{_small_word(letters)}"
    if within or state[:1] == "=":
        return "" if named else f"+{letters}" if within else state
    street = street if parted else _NO_STREET
    if letters and not (named or street or four):
        return f"!{letters}"
    if said in _SAYS_WHICH_NUMBER or said in _SAYS_AN_AMOUNT:
        return None
    if named or street == _A_STREET or (street and four and code[:3] not in taxonomy.ZIP_AREAS_UNUSED):
        return ""
    if not loose:
        return state or None
    if street and not four:
        # ...`METHOTREXATE 25 PEN SQ 43547` or `Northside Clinic 12 Mill Ct 93171`.
        return None if code[:3] in taxonomy.ZIP_AREAS_UNUSED else f"?{said}"
    if not (_may_be_a_town(said) or (four and (letters or code[:3] in taxonomy.ZIP_AREAS_UNUSED))):
        return None
    if four:
        # ...a medicine's as well, and one with an area no postal code has, behind `INJ SQ` or any other word, says so of the others.
        return f"-{said}"
    # ...A WORD, A COMMA AND FIVE FIGURES, NOTHING ELSE: `Briarford, 93171` or `Lipid Panel, 80061`. What says a code or a count says it
    # of itself alone, never of the column's others: brackets of its own, a hyphen before it, a word written small behind a capital, an
    # area no postal code has, two noughts at the end.
    if low or shut or dashed or code[:3] in taxonomy.ZIP_AREAS_UNUSED or code[3:] == "00" or len(said) < 3 or not _behind_a_comma(small, closed):
        return state or None
    return f",{state[1:] or said}"


def _says_a_postal_code(small: "list[str]") -> bool:
    """Whether the words before a number say that it is a postal code: `ZIP`, `post code`, `zip code of residence is`, or `zip codes 93171 and` before a second one."""
    for back in range(1, min(len(small), _POSTAL_WORD_WITHIN) + 1):
        word = small[-back]
        if word in POSTAL_WORDS or _pieces(word, "-")[0] in POSTAL_WORDS or (word in ("code", "codes") and small[-back - 1:-back] == ["post"]):
            return True
        if word not in _BEHIND_A_POSTAL_WORD and not _five_figures(word):
            return False
    return False


def _may_be_a_town(word: str) -> bool:
    """Whether a word in small letters can be a town's or a sentence's own and no abbreviation (`WBC`, `PLT`): it has a vowel, or a letter beyond the plain ones."""
    return any(character in "aeiouy" or character > "~" for character in word)


def _goes_on(after: str) -> bool:
    """Whether a number goes on behind its last figure: a figure or a letter stands against it, or a point, a dash, a stroke or another such mark and then a figure."""
    first, second = after[:1], after[1:2]
    if not first:
        return False
    if "0" <= first <= "9" or _holds_a_letter(first):
        return True
    return (first in _DASHES or first in "._#/*") and "0" <= second <= "9"


def _behind_a_comma(small: "list[str]", closed: "list[str]") -> bool:
    """Whether a number stands as a postal code does behind a town with a comma: `Briarford, 93171`, or up to `_TOWNS_NAME` words between the comma and the number (`12 Broadway, Old Briarford 93171`), words of letters alone."""
    for back in range(1, min(len(small), _TOWNS_NAME + 1) + 1):
        word = small[-back]
        if back > 1 and closed[-back] == ",":
            return True
        if back > 1 and closed[-back] == ".":
            return False
        if len(word) < 2 or any("0" <= character <= "9" for character in word):
            return False
        if closed[-back] == ",":
            return True
    return False


def _next_place(marks: str, start: int, point: bool) -> int:
    """Where the next five noughts, or a point and four (``point``), stand from ``start`` on in a text of noughts (`_noughts`); -1 for none."""
    if not isinstance(marks, str):
        raise TypeError(_NOT_TEXT)
    ahead = marks[start:]
    at = ahead.find(".0000") if point else ahead.find("00000")
    return start + at if at >= 0 else -1


def _pairs_in(text: str) -> "list[str]":
    """The pairs of coordinates a text writes: two numbers with four figures or more behind the point side by side, marks, a compass's letters or a coordinate's words alone between them, one within a latitude's reach and the other within a longitude's, whatever their order; each as its two numbers, without their signs. No pair: two that are alike, both within 1 of nought (two shares) or both ending in two noughts (results written to a width: `120.5000, 80.2500`), two that a stroke parts without a sign or a compass's letter (a pressure), and three or more side by side (a list of results)."""
    if not isinstance(text, str):
        raise TypeError(_NOT_TEXT)
    marks = _noughts(text)
    met: "list[tuple[int, int]]" = []
    at = _next_place(marks, 0, True)
    while at >= 0:
        start, end = at, at + 5
        while start > 0 and marks[start - 1] == "0":
            start -= 1
        while marks[end:end + 1] == "0":
            end += 1
        if 0 < at - start <= 3 and marks[end:end + 2] != ".0" and marks[max(0, start - 1):start] != ".":
            met += [(start, end)]
        at = _next_place(marks, end, True)
    pairs: "list[str]" = []
    first = 0
    for place in range(1, len(met) + 1):
        if place < len(met) and _side_by_side(text[met[place - 1][1]:met[place][0]]):
            continue
        if place - first == 2:
            one, other = (text[start:end] for start, end in met[first:place])
            parted = text[met[first][1]:met[first + 1][0]]
            if _on_the_globe(one, other) and ("/" not in parted or parsing.trimmed(parted) != "/" or text[max(0, met[first][0] - 1):met[first][0]] == "-"):
                pairs += [f"{one} {other}"]
        first = place
    return pairs


def _side_by_side(between: str) -> bool:
    """Whether nothing but marks, a compass's letters and a coordinate's words stands between two numbers (`_pairs_in`)."""
    if not isinstance(between, str):
        raise TypeError(_NOT_TEXT)
    if len(between) > _BETWEEN_MOST:
        return False
    bare = between.replace(",", " ").replace(";", " ").replace(":", " ").replace("=", " ").replace("/", " ").replace("|", " ")
    bare = bare.replace("(", " ").replace(")", " ").replace("[", " ").replace("]", " ").replace("\\", " ").replace("\u00b0", " ")
    bare = bare.replace("+", " ").replace("_", " ").replace("&", " ").replace(".", " ").replace("\u00ba", " ")
    bare = bare.replace('"', " ").replace("'", " ").replace("{", " ").replace("}", " ").replace("<", " ").replace(">", " ")
    bare = bare.replace("-", " ").replace("\u2010", " ").replace("\u2011", " ").replace("\u2012", " ")
    bare = bare.replace("\u2013", " ").replace("\u2014", " ").replace("\u2212", " ")
    words = bare.lower().split()
    if not all(word in _BETWEEN_THE_TWO or word in _JOINS_THE_TWO for word in words):
        return False
    joins = sum(1 for word in words if word in _JOINS_THE_TWO)
    return not joins or joins < len(words) or between[-1:] in _DASHES


def _on_the_globe(one: str, other: str) -> bool:
    """Whether two numbers without their signs can be a latitude and a longitude, in either order (`_pairs_in`)."""
    first, second = float(one), float(other)
    if first == second or max(first, second) <= 1.0 or one[-2:] == other[-2:] == "00":
        return False
    return min(first, second) <= _LATITUDE_MOST and max(first, second) <= _LONGITUDE_MOST


def _places_in(text: str, named: bool) -> "tuple[list[str], list[tuple[str, str]]]":
    """The places a text writes that are smaller than a state: its postal codes and pairs of coordinates, and apart its five-figure numbers that the column has to speak of, each with a mark and the word before it (`_placed`; plan P4-D760).

    THE FORM DECIDES, NEVER THE NUMBER ALONE: `25000 units`, `WBC 12500`,
    `lot 94287` and `Study 20231` are written as no place is. Five figures by
    themselves are a postal code (`_placed`) behind a street's line, behind
    a state's two letters or its name where the state has such codes, behind
    a word that says so (`ZIP 93171`), whatever mark stands between, or in a
    column ``named`` for a place; a pair of coordinates is `_pairs_in`'s.
    Linear in the text; what stands `_READ_BEFORE` characters before a number
    is read once more for each. Raises TypeError for what is not text. No I/O.
    """
    marks = _noughts(text)
    sure: "list[str]" = _pairs_in(text) if ".0000" in marks else []
    towns: "list[tuple[str, str]]" = []
    at = _next_place(marks, 0, False)
    while at >= 0:
        end = at + 5
        while marks[end:end + 1] == "0":
            end += 1
        code, last = text[at:at + 5], text[at + 5:end]
        if len(last) in (0, 4):
            # ...a code and its last four without a hyphen (`MN 558014009`) only by what stands before it: nine figures are anybody's.
            how = _placed(text[max(0, at - _READ_BEFORE):at], code, (f"-{last}" if last else "") + text[end:end + _READ_BEFORE], named and not last)
            if how and not last:
                towns += [(code, how)]
            elif how == "":
                sure += [code]
        at = _next_place(marks, end, False)
    return sure, towns


def _named_for_a_place(name: str) -> bool:
    """Whether a column's name says a place smaller than a state or its postal code (`taxonomy.named_as_a_place`, `POSTAL_WORDS`)."""
    return taxonomy.named_as_a_place(name) or any(word in POSTAL_WORDS for word in taxonomy.name_words(name))


def _places_held(
    texts: "list[str]", named: bool, coded: bool = False, pairs_alone: bool = False, whole: bool = False
) -> "tuple[set[int], set[int]]":
    """The places a real column's texts write (`_places_in`), as hashes, however many people share them, and apart the numbers that may be postal codes and may be codes of another kind. Where the column is ``coded``, named for codes of another kind (`ndc`), none of those that open their cell with their last four behind them; with ``pairs_alone`` its pairs of coordinates and no code, and where its cells are compared ``whole``, so of each that is no text in words (`_said_in_words`).

    ELEVEN PEOPLE FREE NO PLACE (plan P4-D760). HIPAA's Safe Harbor names the
    street, the postal code beyond three figures and the geocode whatever
    number of people live there; the description publishes every label that
    eleven people share, whole, and no line of C4 spoke of 19,866 of 21,000
    cells with a clinic's street and its real postal code. The answer to the
    column's question frees none, nor does no question.

    WHAT MAY BE ONE is `Briarford, 93171` beside `Lipid Panel, 80061`: the
    form does not tell. Refused too, till the person says that the column
    holds codes (`ColumnPlan.coded`; the caller's).
    """
    sure: "set[int]" = set()
    seen: "dict[str, dict[str, set[str]]]" = {",": {}, "-": {}, "+": {}, "!": {}, "=": {}, "~": {}, "?": {}}
    memo: "dict[str, bool]" = {}
    for text in texts:
        if len(text) < 5 or text in memo:
            continue
        if len(memo) >= _MEMO_MOST:
            memo = {}
        memo[text] = True
        places, behind = (_pairs_in(text), []) if pairs_alone or (whole and not _said_in_words(text)) else _places_in(text, named)
        sure |= {hash(place) for place in places}
        for code, how in behind:
            if how != "-" or not coded:
                codes = seen[how[:1]]
                # (in place: a copy a word made the time grow with the square of the words behind one code, plan P4-D770)
                if code not in codes:
                    codes[code] = set()
                codes[code] |= {how[1:]}
    # ...the column's other texts tell only where they are not places themselves.
    shown = len(sure)
    fours, among_others = _fours_say_so(set(seen["-"]), shown)
    states, words = _letters_say_so(seen["+"], seen["!"], _STATES_IN_MEDICINE, shown)
    apart, keys = _letters_say_so(seen["+"], seen["!"], _AGAINST_A_NUMBER, shown)
    # ...a state's name before a comma, too, says whether the codes behind such names are theirs (`Health Plan of Texas, 43547`).
    others = {**seen["~"], **{code: seen[","][code] for code in seen[","] if seen[","][code] & _STATES_NAMES}}
    by_name, plans = _letters_say_so(seen["="], others, _STATES_NAMES, shown)
    sure |= {hash(code) for code in fours | (states & apart) | by_name}
    return sure, {hash(code) for code in among_others | words | keys | plans | set(seen["?"]) | _towns_say_so(texts, seen[","])} - sure


def places_written(name: str, cells: "list[str]") -> bool:
    """Whether a column's cells write a place smaller than a state, a postal code or a pair of coordinates, as C4 is sure of one (`_places_held`): asked before a twin of a column of lists is learned, whose items stand in it as they are (plan P4-D781)."""
    return bool(_places_held(cells, _named_for_a_place(name), taxonomy.named_as_no_zip(name))[0])


def _towns_say_so(texts: "list[str]", towns: "dict[str, set[str]]") -> "set[str]":
    """Of the five-figure numbers behind a word and a comma (``towns``, each with those words), the ones that may be postal codes: all but those behind a word that a measure stands behind, too (`Leucocytes, 12510` beside `Leucocytes, 9800`).

    THE WORD'S OWN NUMBERS TELL, NEVER THE COLUMN'S: one address among a
    hundred results is still one. A measure's word has behind it as many
    different numbers of another length, of three figures or more, as of
    five, and `MEASURES_LEAST` at least.
    """
    if not towns:
        return set()
    seen: "dict[str, set[str]]" = {word: set() for code in towns for word in towns[code]}
    for text in _spread_values(texts):
        for word, number in _numbers_behind_a_comma(text):
            if word in seen and len(number) > 2:
                seen[word] |= {number}
    measures: "set[str]" = set()
    for word in seen:
        others = sum(1 for number in seen[word] if not _five_figures(number))
        if others >= MEASURES_LEAST and 2 * others >= len(seen[word]):
            measures |= {word}
    return {code for code in towns if towns[code] - measures}


def _letters_say_so(own: "dict[str, set[str]]", others: "dict[str, set[str]]", doubtful: "frozenset[str]", shown: int) -> "tuple[set[str], set[str]]":
    """Of the five figures behind a state's two letters or its name, no other sign of an address beside them, that are one of its postal codes (``own``, each with the letters or the name), those that are, and those that may be a code of another kind; ``others``: the ones there that no code of that state is; ``doubtful``: the letters, or the names, that say another thing too; ``shown``: how many places the column's texts show by themselves.

    THE LETTERS ARE WORDS OF MEDICINE, TOO (`_STATES_IN_MEDICINE`). `Panel,
    CA 82310`, `MRI, MS 70551` and `Exam, OR 99213` are no address: no code
    of those states opens so. `Echo, CA 93306` could be one, two in a hundred
    are by chance. So are those behind an insurer's name, `Health Plan of
    Texas 75185`, and any letters against a number, a scan's or an item's
    own (`MN12345`). Where such letters, or such names, stand in the column
    before `MEASURES_LEAST` different codes that are not their state's, and
    before more of them than there are of theirs and of the column's places,
    they say another thing there, and what follows them may be a postal code
    or not. Everywhere else, and behind any other state's letters (`MN
    55801`), it is one; so it is beside a second sign (`_placed`).
    """
    doubted = {code for code in own if not own[code] - doubtful}
    strange = sum(1 for code in others if others[code] & doubtful)
    if strange < MEASURES_LEAST or strange <= len(doubted) + shown:
        return set(own), set()
    return set(own) - doubted, doubted


def _fours_say_so(fours: "set[str]", shown: int) -> "tuple[set[str], set[str]]":
    """Of the five figures with four more behind a hyphen that nothing else shows to be a postal code (``fours``), those that are, and those that may be a medicine's product code as well; ``shown``: how many places the column's texts show by themselves.

    A MEDICINE'S CODE IS WRITTEN SO, TOO (`00093-7146`), and many of its
    makers' numbers open with an area no postal code has, which is none by
    itself. Where they do, `STRAYS_LEAST` different ones and more than one in
    `STRAYS_PARTS` of the column's, its places among them, the others may be
    medicines' or not.
    """
    strays = {code for code in fours if code[:3] in taxonomy.ZIP_AREAS_UNUSED}
    if len(strays) >= STRAYS_LEAST and STRAYS_PARTS * len(strays) > len(fours) + shown:
        return set(), fours - strays
    return fours - strays, set()


def _five_figures(number: str) -> bool:
    """Whether a number is written with five figures, or five, a hyphen and four."""
    return _all_figures(number[:5]) and (len(number) == 5 or (len(number) == 10 and number[5] == "-" and _all_figures(number[6:])))


def _numbers_behind_a_comma(text: str) -> "list[tuple[str, str]]":
    """Each number of a text, however long, that stands behind a word and a comma as `_behind_a_comma` reads them, and that word."""
    small, closed, written = _words_before(text)
    return [
        (small[at - 1], written[at]) for at in range(1, len(small))
        if "0" <= written[at][:1] <= "9" and _behind_a_comma(small[max(0, at - _TOWNS_NAME - 1):at], closed[max(0, at - _TOWNS_NAME - 1):at])
    ]


def _places_met(
    texts: "list[str]", held: "tuple[set[int], set[int]]", named: bool
) -> "tuple[tuple[int, int, float, int], tuple[int, int, float, int]]":
    """How many of a twin column's cells write a place of the real column (``held``, `_places_held`), however many people share it; how many different ones; and how many chance would make of its other postal codes, in how many cells at most (`_by_chance`). Then the same of the numbers that may be postal codes."""
    memo: "dict[str, tuple[list[list[int]], list[str]]]" = {}
    met = [0, 0]
    different: "list[set[int]]" = [set(), set()]
    # ...five figures make 100,000 different ones at most.
    others: "dict[str, int]" = {}
    for text in texts:
        if len(text) < 5:
            continue
        if text not in memo:
            if len(memo) >= _MEMO_MOST:
                memo = {}
            sure, behind = _places_in(text, named)
            written = sure + [code for code, how in behind if how[:1] != "!"]
            hashed = [hash(place) for place in written]
            memo[text] = [[each for each in hashed if each in real] for real in held], [
                place for place, each in zip(written, hashed) if len(place) == 5 and each not in held[0] and each not in held[1]
            ]
        real, made_up = memo[text]
        for kind in range(2):
            if real[kind]:
                met[kind] += 1
                different[kind] |= set(real[kind])
        for place in made_up:
            others[place] = others[place] + 1 if place in others else 1
    first, second = (
        (met[kind], len(different[kind]), *_by_chance(others, held[kind], len(different[kind]), met[kind])) if met[kind] else (0, 0, 0.0, 0)
        for kind in range(2)
    )
    return first, second


def _words_placed(text: str) -> "list[tuple[int, int, int]]":
    """A text's words, capitals or none: the hash of each, its letters, and its place among the text's pieces, a word, a number, a run of white space or a mark each one (`inside_text.word_tokens`). Linear. Raises TypeError for what is not text. No I/O."""
    found: "list[tuple[int, int, int]]" = []
    at = 0
    for part in f"{parsing.folded(text)}".split():
        # ...a plain word, a stop or a comma behind it or none: nearly every piece of a remark.
        rest = str(part).lstrip(_SMALL_LETTERS)
        if len(rest) < 2 and rest in _ENDS_A_WORD:
            if len(part) > len(rest):
                word = part[:len(part) - len(rest)]
                found += [(hash(word) & _MASK, len(word), at)]
                at += 1
            at += len(rest) + 1
            continue
        for kind, written in inside_text.word_tokens(part):
            if kind == "w":
                found += [(hash(written) & _MASK, len(written), at)]
            at += 1
        at += 1
    return found


def _a_list(cells: "list[str]") -> str:
    """The mark between the items of a real column of lists (`cough;fever`, `given;family;stable`), '' for any other: one of `inside_text.LIST_MARKS` parts half of the different values (`_spread_values`) of ten times `KIND_SAMPLE` rows or more, and nine in ten of their items stand in a second value too. Remarks with commas are none: what stands between two of theirs is each remark's own."""
    values = _spread_values([cells[at] for at in _spread_places(len(cells), 10 * KIND_SAMPLE)])
    for mark in inside_text.LIST_MARKS:
        lists = [_pieces(value, mark) for value in values if mark in value]
        if lists and 2 * len(lists) >= len(values):
            met: "dict[str, int]" = {}
            for items in lists:
                for item in set(items):
                    met[item] = met[item] + 1 if item in met else 1
            return mark if 10 * sum(met[item] for item in met if met[item] > 1) >= 9 * sum(met[item] for item in met) else ""
    return ""


def _words_listed_in(text: str, mark: str) -> "list[tuple[int, int, int]]":
    """The words of a text (`_words_placed`); in a list (its ``mark``, else '') one of two letters that is an item by itself, as a given name may be (`Lu;Valbe;stable`), counts as one of `BESIDE_LETTERS`. In a remark a word so short is made up as often as not, and a real one by chance; the items of a list are the real column's own (plan P4-D781)."""
    words = _words_placed(text)
    if not mark:
        return words
    items = {parsing.trimmed(item) for item in _pieces(f"{parsing.folded(text)}", mark)}
    alone = {hash(item) & _MASK for item in items if len(item) == 2 and _a_whole_word(item)}
    return [(word, BESIDE_LETTERS if letters == 2 and word in alone else letters, at) for word, letters, at in words]


def _two_words(one: int, other: int) -> int:
    """Two words' hashes in one number, the same whichever comes first."""
    return (one << 64) | other if one < other else (other << 64) | one


def _rows_of_words(cells: "list[str]") -> "list[range]":
    """The rows of a real column, `_ROWS_AT_ONCE` at a time: every one is read for its words (plan P4-D767)."""
    rows = range(len(cells))
    return [rows[start:start + _ROWS_AT_ONCE] for start in range(0, len(rows), _ROWS_AT_ONCE)]


def _rows_of_each(cells: "list[str]", rows: range) -> "dict[str, int]":
    """The different present cells of these rows, each with how many of them hold it."""
    held: "dict[str, int]" = {}
    for row in rows:
        cell = cells[row]
        if not parsing.is_missing_text(cell):
            held[cell] = (held[cell] if cell in held else 0) + 1
    return held


def _some_people(known: "list[int]", more: "list[int]") -> "list[int]":
    """The different people of two short lists, up to one more than `RARE_HOLDERS_MOST`: ``known`` itself, longer."""
    for person in more:
        if len(known) > RARE_HOLDERS_MOST:
            break
        if person not in known:
            known += [person]
    return known


def _people_of_each(cells: "list[str]", units: "list[int]", rows: range) -> "dict[str, list[int]]":
    """The different present cells of these rows, each with the people who have it (`_some_people`)."""
    held: "dict[str, list[int]]" = {}
    for row in rows:
        cell = cells[row]
        if not parsing.is_missing_text(cell):
            held[cell] = _some_people(held[cell], [units[row]]) if cell in held else [units[row]]
    return held


def _often_written(cells: "list[str]") -> "set[int]":
    """The places, among `_BESIDE_PLACES`, that the hashes give the words that stand in more than `RARE_HOLDERS_MOST` rows of a real column: every such word's, and another's where two words share a place. The rows are counted in fixed memory, however many words a column has: a byte a place, so up to 254; the people of each word are counted after (`_pairs_of_few`)."""
    counted = bytearray(_BESIDE_PLACES)
    most = min(RARE_HOLDERS_MOST, 254)
    often: "set[int]" = set()
    for rows in _rows_of_words(cells):
        held = _rows_of_each(cells, rows)
        for cell in held:
            for word, _letters, _at in _words_placed(cell):
                place = word & (_BESIDE_PLACES - 1)
                if counted[place] <= most:
                    counted[place] = min(counted[place] + held[cell], most + 1)
                    often |= {place} if counted[place] > most else set()
    return often


def _pairs_near(words: "list[tuple[int, int, int]]", made: bool) -> "list[int]":
    """Every two words of a text (`_words_placed`) that stand near each other, both of `BESIDE_LETTERS` letters or more, as the writer of the twin reads them (`inside_text.words_near`): in a real text two at most `inside_text.WORDS_NEAR` words apart; in one a twin ``made`` up, a word and the one before it, and past words of at most `inside_text.WORD_PASSED` letters the ones before those (`Maria J Brisk`, `Maria de la Brisk`), whatever marks stand between (`Maria ( J. ) Brisk`, plan P4-D770)."""
    found: "list[int]" = []
    if not made:
        for last in range(1, len(words)):
            for first in range(max(0, last - inside_text.WORDS_NEAR), last):
                if words[first][1] >= BESIDE_LETTERS and words[last][1] >= BESIDE_LETTERS:
                    found += [_two_words(words[first][0], words[last][0])]
        return found
    lately: "list[tuple[int, int]]" = []
    for word, letters, _at in words:
        if letters >= BESIDE_LETTERS:
            found += [_two_words(one, word) for one, long in lately if long >= BESIDE_LETTERS]
        lately = [(word, letters)] + (lately[:inside_text.WORDS_NEAR - 1] if letters <= inside_text.WORD_PASSED else [])
    return found


def _own_words(cells: "list[str]", units: "list[int]", values: "list[str]", mark: str) -> "dict[int, int]":
    """The words that are a column of lists' own and no patient's, as hashes: 2 for one that stands in a whole entry (a cell) which more than `RARE_HOLDERS_MOST` people have; and, where one in `OWN_ENTRIES_ONE_IN` of its different entries parted by ``mark`` (``values``, `_spread_values`) has no word but those, 1 for one that stands in an entry which `ENTRY_PEOPLE_LEAST` people have. An entry with a common given name (`_holds_a_given_name`) makes none.

    A CATALOGUE'S ENTRIES RECUR WHOLE IN PEOPLE; a patient's name is his
    own, though it stands on all of his rows, and though each of its two
    words is in many patients' names: no entry that holds one is many
    people's. So a name typed into a catalogue is judged as well. Counted
    in people, on the real table alone: a twin changes nothing of it. A
    STATED LIMIT: two words that are each in many people's entries and in
    one patient's together, in a column answered as nobody's names, where
    the given name is on no list. Guarantees: a fixed function of the four;
    two readings of the column; holds the entries that `ENTRY_PEOPLE_LEAST`
    rows or more have. No I/O.
    """
    counted = bytearray(_BESIDE_PLACES)
    for rows in _rows_of_words(cells):
        held = _rows_of_each(cells, rows)
        for cell in held:
            place = hash(cell) & (_BESIDE_PLACES - 1)
            counted[place] = min(counted[place] + held[cell], ENTRY_PEOPLE_LEAST)
    people: "dict[str, list[int]]" = {}
    for rows in _rows_of_words(cells):
        who = _people_of_each(cells, units, rows)
        for cell in who:
            if counted[hash(cell) & (_BESIDE_PLACES - 1)] >= ENTRY_PEOPLE_LEAST:
                people[cell] = _some_people(people[cell], who[cell]) if cell in people else who[cell]
    own: "dict[int, int]" = {}
    for cell in people:
        if len(people[cell]) < ENTRY_PEOPLE_LEAST or _holds_a_given_name(inside_text.marks_opened(cell, mark)):
            continue
        for word, _letters, _at in _words_placed(cell):
            if len(people[cell]) > RARE_HOLDERS_MOST:
                own[word] = 2
            elif word not in own:
                own[word] = 1
    entries = [value for value in values if mark in value]
    whole = sum(1 for value in entries if all(word in own and own[word] == 2 for word, _letters, _at in _words_placed(value)))
    return own if OWN_ENTRIES_ONE_IN * whole >= len(entries) else {word: 2 for word in own if own[word] == 2}


def _judged_whole(
    column: ColumnPlan, cells: "list[str]", units: "list[int]", coded: "dict[int, int]"
) -> "tuple[int, set[int], dict[int, int]]":
    """Which cells of a column of names of things (`ColumnPlan.things`) or of labels are no text of a person's own: how many words such a text has at least, the names judged beside their codes, ``coded`` (`_things_held`), and the own words of a column of lists (`_own_words`).

    `Barium Oxide` IS TWO WORDS OF MANY PEOPLE THAT FEW HAVE TOGETHER, as a
    full name is, and an honest twin holds it. Where more than half of the
    different values have fewer than `REMARK_WORDS` words, a cell of so few
    is a name of the list. A LONGER ONE IS READ, a whole real one too: a
    column of remarks that patients share, answered no person's, is one of
    names of things here, and one patient's `asked quillon brisk today`
    stands in it (plan P4-D755). A STATED LIMIT: `quillon brisk` alone, in a
    column of names as short.

    A LIST IS NO ONE NAME, however short (`Lu;Valbe;stable`), and `Radial
    Fracture, type 1` is one for all its comma (plan P4-D781): in a column of
    lists (`_a_list`) a shorter cell is read as well, but not for two of the
    column's own words (`_pairs_asked`). Labels are read for being lists
    alone (`_in_words`), so each of their cells is such a one.
    """
    values = _spread_values(cells)
    short = sum(1 for value in values if len(_words_placed(value)) < REMARK_WORDS)
    least = _EVERY_CELL if column.kind == KIND_LABEL else REMARK_WORDS if 2 * short > len(values) else 0
    mark = _a_list(cells) if least else ""
    return least, set(coded), _own_words(cells, units, values, mark) if mark else {}


def _pairs_asked(cell: str, mark: str, least: int, own: "dict[int, int]") -> "list[int]":
    """The words of a twin's cell that stand near each other, two and two, that the real column is asked about: all of them (`_pairs_near`) in a cell of ``least`` words or more; none in a shorter one, but in a column of lists, by its ``mark``, those that are not both its own (``own``, `_own_words`: one of them 2, the other 1 or 2)."""
    words = _words_listed_in(cell, mark)
    if len(words) >= least:
        return _pairs_near(words, True)
    if not mark:
        return []
    known = {word: own[word] if word in own else 0 for word, _letters, _at in words}
    return [pair for pair in _pairs_near(words, True) if known[pair >> 64] * known[pair & _MASK] < 2]


def _pairs_written(
    cells: "list[str]", often: "set[int]", least: int = 0, only: "set[int] | None" = None, mark: str = "",
    own: "dict[int, int] | None" = None,
) -> "dict[int, int] | None":
    """The twin's words that stand near each other, two and two (`_pairs_near`), with how many times they do: only two that the real column may write in more than `RARE_HOLDERS_MOST` rows each (``often``, `_often_written`), so a made-up word costs nothing; only those a cell is asked about (`_pairs_asked`, by ``least``, ``mark`` and ``own``); and of ``only`` where given. None where there are more than `BESIDE_SOUGHT_MOST` different ones (`_pairs_marked`)."""
    found: "dict[int, int]" = {}
    for start in range(0, len(cells), _ROWS_AT_ONCE):
        held = _rows_of_each(cells, range(start, min(start + _ROWS_AT_ONCE, len(cells))))
        for cell in held:
            for pair in _pairs_asked(cell, mark, least, own or {}):
                if pair in found:
                    found[pair] += held[cell]
                elif _often_both(pair, often) and (only is None or pair in only):
                    if len(found) >= BESIDE_SOUGHT_MOST and only is None:
                        return None
                    found[pair] = held[cell]
    return found


def _often_both(pair: int, often: "set[int]") -> bool:
    """Whether the real column may write each of a pair's two words in more than `RARE_HOLDERS_MOST` rows (`_often_written`)."""
    return (pair >> 64) & (_BESIDE_PLACES - 1) in often and pair & (_BESIDE_PLACES - 1) in often


def _bit_of(pair: int) -> int:
    """The place of a pair in a map of `_BESIDE_BITS` bits."""
    mixed = ((pair >> 64) * _BESIDE_MIXED ^ (pair & _MASK)) & _MASK
    return (mixed ^ (mixed >> 32)) & (_BESIDE_BITS - 1)


def _pairs_marked(
    cells: "list[str]", often: "set[int]", least: int = 0, mark: str = "", own: "dict[int, int] | None" = None
) -> "tuple[bytearray, int]":
    """The pairs of `_pairs_written`, however many, each marked in a map of `_BESIDE_BITS` bits, and how many bits stand.

    WHY (plan P4-D768). The first million pairs filled the list, and the ones a twin wrote after them were sought by nothing: a
    patient's name there left with the twin. The memory is fixed, 32 MB a column; two pairs with one bit cost a second look."""
    marks = bytearray(_BESIDE_BITS >> 3)
    standing = 0
    for start in range(0, len(cells), _ROWS_AT_ONCE):
        for cell in _rows_of_each(cells, range(start, min(start + _ROWS_AT_ONCE, len(cells)))):
            for pair in _pairs_asked(cell, mark, least, own or {}):
                bit = _bit_of(pair)
                if not marks[bit >> 3] & (1 << (bit & 7)) and _often_both(pair, often):
                    marks[bit >> 3] |= 1 << (bit & 7)
                    standing += 1
    return marks, standing


def _marked_of_few(table: reading.Table, real: _Real, twin: _Twin, units: "list[int]") -> "dict[int, set[int]]":
    """Of each column with more pairs than are held at once (``twin.marked``), those that 1 to `RARE_HOLDERS_MOST` real people write near each other though more write each word, as `_pairs_of_few` finds them. A pair here may still be another with its bit; `_count_marked` tells.

    ONE READING of the real column, a person's rows together, so that a pair costs one count and its time grows as the
    rows do; past `_BESIDE_COUNTED_MOST` marked bits a share of the pairs at a time, `_BESIDE_SHARES_MOST` readings at
    most however long the table is (plan P4-D769; a reading for each million grew faster than the rows)."""
    sought: "dict[int, set[int]]" = {}
    for at in list(twin.marked):
        marks, standing = twin.marked[at]
        often = real.often[at]
        cells = reading.column_values(table, at)
        mark = _a_list(cells)
        rows = max(1, len(cells))
        order = [each % rows for each in sorted([units[row] * rows + row for row in range(len(cells))])]
        shares = min(_BESIDE_SHARES_MOST, 1 + standing // _BESIDE_COUNTED_MOST)
        few: "set[int]" = set()
        for share in range(shares):
            people: "dict[int, int]" = {}
            mine: "set[int]" = set()
            owner = -1
            for row in order + [-1]:
                if row < 0 or units[row] != owner:
                    for pair in mine:
                        many = people[pair] if pair in people else 0
                        if many <= RARE_HOLDERS_MOST:
                            people[pair] = many + 1
                    mine = set()
                    if row < 0:
                        break
                    owner = units[row]
                if parsing.is_missing_text(cells[row]):
                    continue
                for pair in _pairs_near(_words_listed_in(cells[row], mark), False):
                    bit = _bit_of(pair)
                    if marks[bit >> 3] & (1 << (bit & 7)) and bit % shares == share and _often_both(pair, often):
                        mine |= {pair}
            few |= {pair for pair in people if people[pair] <= RARE_HOLDERS_MOST}
        few = _of_common_words(cells, units, few)
        if few:
            sought[at] = few
    twin.marked = {}
    return sought


def _count_marked(table: reading.Table, real: _Real, twin: _Twin, sought: "dict[int, set[int]]") -> None:
    """How many times the twin writes each pair of ``sought`` (`_marked_of_few`), read again from the twin itself, into ``twin.beside``."""
    for at in sorted(sought):
        cells = reading.column_values(table, at)
        least, whole, own = real.named[at] if at in real.named else (0, set(), {})
        if whole:
            digests = _read_cells(real.plan.columns[at], cells, False).digests
            cells = ["" if digest in whole else cells[row] for row, digest in enumerate(digests)]
        written = _pairs_written(cells, real.often[at], least, sought[at], real.listed[at], own)
        if written:
            twin.beside = {**twin.beside, at: written}


def _of_common_words(cells: "list[str]", units: "list[int]", few: "set[int]") -> "set[int]":
    """The pairs of ``few`` whose two words each stand in more than `RARE_HOLDERS_MOST` people's texts."""
    people: "dict[int, list[int]]" = {word: [] for pair in few for word in (pair >> 64, pair & _MASK)}
    for rows in _rows_of_words(cells) if few else ():
        held = _people_of_each(cells, units, rows)
        for cell in held:
            for word, _letters, _place in _words_placed(cell):
                if word in people:
                    people[word] = _some_people(people[word], held[cell])
    return {pair for pair in few if len(people[pair >> 64]) > RARE_HOLDERS_MOST and len(people[pair & _MASK]) > RARE_HOLDERS_MOST}


def _pairs_of_few(table: reading.Table, real: _Real, twin: _Twin, units: "list[int]") -> None:
    """Of the twin's words that stand near each other (``twin.beside``), those left that 1 to `RARE_HOLDERS_MOST` real people write near each other in that column, whichever comes first, though more write each of the two (`_pairs_near`).

    A PERSON'S NAME IS TWO WORDS, AND EACH OF THEM MAY BE MANY PEOPLE'S (plan
    P4-D755). `Maria` stands in the remarks of forty patients and `Brisk` in
    those of fifty, so a twin made of the words that many write holds both;
    `Maria Brisk` stands in one patient's. The twins of version 0.1.0 wrote the
    two side by side again, and the check, which held a remark to whole
    remarks and to the names it can tell by a title or by a relative's word
    before them, let them leave.

    Two words no real person writes near each other are made up; a word that
    few write is judged with the whole cell (`_details_held`,
    `_remarks_by_chance`). Read only where a twin has a column of words. No
    I/O but the table's own reading.
    """
    for at in list(twin.beside):
        written = twin.beside[at]
        cells = reading.column_values(table, at)
        mark = _a_list(cells)
        people: "dict[int, list[int]]" = {pair: [] for pair in written}
        for rows in _rows_of_words(cells):
            held = _people_of_each(cells, units, rows)
            for cell in held:
                for pair in _pairs_near(_words_listed_in(cell, mark), False):
                    if pair in people:
                        people[pair] = _some_people(people[pair], held[cell])
        few = {pair for pair in people if 0 < len(people[pair]) <= RARE_HOLDERS_MOST}
        left = {pair: written[pair] for pair in _of_common_words(cells, units, few)}
        twin.beside = {place: left if place == at else twin.beside[place] for place in twin.beside if left or place != at}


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
            kept = kept + (" " + words[at])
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


def _of_the_combination(column: ColumnPlan, read: _Cells) -> bool:
    """Whether a column of the real table, as read, is of those C5's combinations are made of (`ColumnPlan.part`): a label, an age, a place, a column of numbers of few different values.

    SETTLED ONCE, ON THE REAL TABLE (plan P4-D777). Each table's own values were counted, and a weight in whole kilos
    or a pressure has about a hundred: 102 in the real table and 101 in the twin put it in the one's combinations and
    not in the other's, no two people were alike any more, and 400 of 2,000 people copied with every fact passed.
    """
    if column.kind == KIND_NUMBER and not column.age:
        return len(set(read.digests)) <= LABEL_LEVELS_MOST + 1
    return column.kind in (KIND_LABEL, KIND_NUMBER) or (column.kind == KIND_IDENTIFIER and column.place)


def _combination_part(column: ColumnPlan, read: _Cells) -> "list[int] | None":
    """C5's part of a column of either table: a label or a column of numbers as written, an age's whole year, a place's first three characters; None for a column that the real table did not put among them (`ColumnPlan.part`)."""
    if not column.part:
        return None
    if column.kind == KIND_NUMBER and column.age:
        return [_MISSING_DIGEST if value is None else _digest(f"a{_whole_years(value)}") for value in read.values]
    if column.kind == KIND_IDENTIFIER:
        return [
            _MISSING_DIGEST if spelling == _MISSING else _digest("p" + spelling[:3])
            for spelling in read.spellings
        ]
    return read.digests


def _people_read(units: "list[int]", people: int) -> "list[list[int]]":
    """All the rows of every person of two rows or more: what `_alike` and `_comes_and_goes` read.

    NOBODY AND NO ROW IS LEFT OUT (plan P4-D780). The first fifty rows of about 2,000 people were read. Of patients with
    26 rows in the ward that took them in and 74 in the ward where they stayed, the second ward was on 24 rows of 50, and so
    no fact of theirs: 60 made-up people with the age, the gender and the ward of one real patient passed.
    """
    rows: "list[list[int]]" = [[] for _unit in range(people)]
    for row, unit in enumerate(units):
        rows[unit] += [row]
    return [held for held in rows if len(held) > 1]


def _numbered(digests: "list[int]", units: "list[int] | None") -> "list[int]":
    """Each row's key as a number, in the order the column first holds them, -1 for no value. With each row's person (``units``) a key on two people's rows is a number for each of them; and no number at all where more than one key in `STAYS_SHARED_ONE_IN` is two people's: such a column numbers no person's stays.

    ONE NUMBER ON TWO PEOPLE IS A MOTHER'S AND HER CHILD'S, OR A SLIP (plan P4-D780). It took the whole column out, and
    with it every whole list of a stay: three real stays copied into the twin passed for one number of thousands.
    """
    owners: "dict[int, int]" = {}
    shared: "set[int]" = set()
    for digest, unit in zip(digests, units if units is not None else ()):
        if digest == _MISSING_DIGEST:
            continue
        if digest not in owners:
            owners[digest] = unit
        elif owners[digest] != unit:
            shared |= {digest}
    if STAYS_SHARED_ONE_IN * len(shared) > len(owners):
        return []
    numbers: "dict[int, int]" = {}
    apart: "dict[tuple[int, int], int]" = {}
    out: "list[int]" = []
    for row in range(len(digests)):
        digest = digests[row]
        if digest == _MISSING_DIGEST:
            out += [-1]
        elif units is not None and digest in shared:
            key = (digest, units[row])
            if key not in apart:
                apart[key] = len(numbers) + len(apart)
            out += [apart[key]]
        else:
            if digest not in numbers:
                numbers[digest] = len(numbers) + len(apart)
            out += [numbers[digest]]
    return out


def _but_the_words(digests: "list[int]", cells: "list[str]", absent: "frozenset[str]") -> "list[int]":
    """A column's digests, a cell that is one of the words ``absent`` (`_words_for_nothing`) read as no value."""
    if not absent:
        return digests
    return [_MISSING_DIGEST if parsing.folded(cell) in absent else digest for digest, cell in zip(digests, cells)]


def _alike(digests: "list[int]", people: "list[list[int]]", different: int = 0) -> bool:
    """Whether a column says something of the person: two rows of one person are more alike in it than two rows of two people are, by `OF_THE_PERSON_SHARE` of the way to always (lane CHECK, plan P4-D686).

    An age, a gender, a ward or an insurance stays with a person from row to
    row; the name, the unit and the normal range of a laboratory test, or a
    diagnosis and its name, go with the test and the diagnosis. MEASURED on
    nine public and invented tables: facts of a person or of a stay .30 to
    1.0, columns of a catalogue .21 or less. Each person read weighs one.
    Of a column with more than `_MEMO_MOST` ``different`` values the shares
    are added up by what is left of a value's digest divided by so many, so
    that no more are held at once: two of its values in 200,000 are read as
    one.
    """
    if not people:
        return True
    same = 0.0
    shares: "dict[int, float]" = {}
    for rows in people:
        held = _held_on(digests, rows)
        size = len(rows)
        same += sum(held[value] * (held[value] - 1) for value in held) / (size * (size - 1))
        for value in held:
            kept = value % _MEMO_MOST if different > _MEMO_MOST else value
            shares[kept] = (shares[kept] if kept in shares else 0.0) + held[value] / size
    chance = math.fsum((shares[value] / len(people)) * (shares[value] / len(people)) for value in shares)
    return (same / len(people) - chance) * 1000 >= OF_THE_PERSON_SHARE * (1.0 - chance)


def _held_on(digests: "list[int]", rows: "list[int]") -> "dict[int, int]":
    """How many of one person's ``rows`` hold each value of a column."""
    held: "dict[int, int]" = {}
    for row in rows:
        value = digests[row]
        held[value] = held[value] + 1 if value in held else 1
    return held


def _comes_and_goes(digests: "list[int]", people: "list[list[int]]") -> bool:
    """Whether a column in which a person's rows are alike (`_alike`) is a mark of the row all the same: of the people who hold a less usual value of it, fewer than half hold one on half of their rows or more, by three standard errors of so many people: a few of them take no column out.

    WHOEVER HAS A FACT HAS IT ON MOST ROWS, WHOEVER HAS A MARK ON A FEW (plan P4-D778). An order cancelled is a sick
    person's more often than another's, and still no fact of them. MEASURED on a public table of 1,372 patients and
    75,604 orders: a unit, an age and the end of a stay were on most rows of 82 to 100 in 100 of those who had a less
    usual one, two such marks of 18 and 11. A twin deals them out more evenly, so its people held 3,900 combinations
    where the real ones held 2,721, and the check refused seven of the tool's own ten twins, which had copied nobody.
    "No value" is held by nobody, and may be the usual one.
    WHO HOLDS SEVERAL IS ONE PERSON (plan P4-D780): nine patients of five wards each counted as 45, and their ward was a mark.
    """
    shares: "dict[int, float]" = {}
    for rows in people:
        held = _held_on(digests, rows)
        for value in held:
            shares[value] = (shares[value] if value in shares else 0.0) + held[value] / len(rows)
    most = max((shares[value] for value in shares), default=0.0)
    usual = [value for value in shares if shares[value] == most][:1] + [_MISSING_DIGEST]
    holders = mostly = 0
    for rows in people:
        held = _held_on(digests, rows)
        theirs = max((held[value] for value in held if value not in usual), default=0)
        if theirs:
            holders += 1
            mostly += 1 if 2 * theirs >= len(rows) else 0
    fewer = holders - 2 * mostly
    return fewer > 0 and fewer * fewer > NOISE_ERRORS * NOISE_ERRORS * holders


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
    side.unnumbered = _held_words(side.unnumbered)


def _take_combined(side: _Side, column: ColumnPlan, read: _Cells) -> "list[int]":
    """A column of C5's combinations folded into each row's (`_combination_part`), and its part given back; nothing for any other column."""
    part = _combination_part(column, read)
    if part is None:
        return []
    side.combination = _fold_in(_words_listed(side.combination), part)
    side.combined += 1
    if column.kind == KIND_NUMBER:
        side.numbered += [_words_held(part)]
        side.behind += [_numbers_behind(column, part, read)]
    else:
        side.unnumbered = _fold_in(_words_listed(side.unnumbered) if side.unnumbered else [0] * side.rows, part)
    return part


def _counted(values: "list[int] | bytes | bytearray") -> "dict[int, int]":
    """How many rows hold each value, "no value" being one."""
    held: "dict[int, int]" = {}
    for value in values:
        _count_in(held, value, 1)
    return held


def _written_otherwise(ours: "dict[int, int]", theirs: "dict[int, int]") -> bool:
    """Whether fewer than one in `ALIKE_ONE_IN` of a column's cells in the twin (``theirs``, `_counted`) are what the real table's (``ours``) are: of each value, "no value" too, the smaller of the two tables' shares, added up.

    ONE SUCH COLUMN HIDES EVERYBODY (plan P4-D777). Left empty, `85 kg` for `85`, pounds, other words, or one ward for
    all: it is never what a real person has beside the other facts, no row of the twin is a real one, and each lies a
    whole mismatch away from every one. 200 of 700 people copied with all their other facts passed, and 200 whole rows
    of 20,500. C1, C2 and C5 are asked once more without it (`run_checks`), and not in its place: a row copied with
    that column too is found with it.
    """
    rows, others = sum(ours[value] for value in ours), sum(theirs[value] for value in theirs)
    alike = sum(min(ours[value] * others, theirs[value] * rows) for value in theirs if value in ours)
    return ALIKE_ONE_IN * alike < rows * others


def _codes_otherwise(side: _Side, twin: _Twin) -> "tuple[list[int], list[int]]":
    """The columns C2 reads that the twin leaves empty or writes otherwise (`_written_otherwise`), by their places among the real table's codes (``side``): of numbers, a date being one, each read at the eighth of a standard unit it lies in, and of labels.

    EVERY CELL OF THE TWIN IS COUNTED (``twin.numbers_counted``, ``twin.labels_counted``; plan P4-D780), for C1 reads every row
    and is asked again without these columns. Counted in the rows C2 draws, 59,860 of 80,000 weights written with `kg` and none
    of them drawn hid 1,000 real records.
    """
    numbers = [at for at, counted in enumerate(twin.numbers_counted) if _written_otherwise(_counted(side.numbers[at][1]), counted)]
    return numbers, [at for at, counted in enumerate(twin.labels_counted) if _written_otherwise(_counted(side.labels[at]), counted)]


def _folded_again(side: _Side, table: reading.Table, real: _Real, without: "frozenset[int]", facts: bool, ours: bool) -> None:
    """A table's rows (C1) made anew from every column but the identifiers and those ``without``, where there are any, with what C1 reads beside them; and where ``facts``, its combinations (C5) from the columns the plan now puts in them (`ColumnPlan.part`). ``ours``: it is the real table, which goes first."""
    if without:
        side.row_digest, side.open_to = [0] * side.rows, ()
    if facts:
        side.combination, side.combined, side.unnumbered, side.numbered, side.behind = [0] * side.rows, 0, [], [], []
    free = False
    for start, end in reading.column_groups(table):
        for at in range(start, end):
            column = real.plan.columns[at]
            in_rows = len(without) > 0 and column.kind != KIND_IDENTIFIER and at not in without
            if in_rows or (facts and column.part):
                read = _read_cells(column, _as_it_stands(table, at, real.written, ours), column.kind == KIND_IDENTIFIER)
                if in_rows:
                    side.row_digest = _fold_in(_words_listed(side.row_digest), read.digests)
                    free = free or (column.kind == KIND_NUMBER and _of_many_decimals(read))
                if facts:
                    _take_combined(side, column, read)
    if without and ours:
        real.chance_free, real.open_sets = free, {}
        if not free and _rows_repeat(_words_listed(side.row_digest)):
            _read_open(side, table, real, without)
    elif without:
        for at in sorted(real.open_sets):
            _fold_open(side, _read_cells(real.plan.columns[at], _as_it_stands(table, at, real.written, ours), False).digests, *real.open_sets[at])
    side.row_digest = _held_words(side.row_digest)
    side.combination = _held_words(side.combination)
    side.unnumbered = _held_words(side.unnumbered)


def _of_many_decimals(read: _Cells) -> bool:
    """Whether a column of numbers is written with more decimals than chance meets twice (`CHANCE_DECIMALS`), one cell in two or more."""
    return read.numbers > 0 and read.many_decimals * 2 >= read.numbers


def _read_open(side: _Side, table: reading.Table, real: _Real, without: "frozenset[int]" = frozenset()) -> None:
    """THE ROWS OF THIS TABLE REPEAT: C1 has to know which of them are made of a list's entries (`_check_rows`), so the real table's columns, but those ``without``, are read once more, against what each half holds of them."""
    for start, end in reading.column_groups(table):
        for at in range(start, end):
            column = real.plan.columns[at]
            if column.kind != KIND_IDENTIFIER and at not in without:
                digests = _read_cells(column, _as_it_stands(table, at, real.written, True), False).digests
                first, second, edge = _open_values(column, digests, side.unit, real.halves)
                real.open_sets[at] = (first, second)
                _fold_open(side, digests, first - edge, second - edge)


def _once_more(first: Check, again: Check, without: int) -> Check:
    """A check asked twice, the second time without so many columns that the twin leaves empty or writes otherwise: refused where either refuses, and all that both say."""
    return dataclasses.replace(
        first, measured=again.measured or not first.passed, passed=first.passed and again.passed,
        lines=(*first.lines, f"Read once more without {without} column(s) that the twin leaves empty or writes otherwise:", *again.lines),
    )


def _take_common(side: _Side, column: ColumnPlan, read: _Cells) -> "list[int]":
    """The digests every walk folds in: the row's (C1, every column but the identifiers, which C4 reads), the readings' and the dates' (C3), the combination's (C5), whose part is given back (`_take_combined`)."""
    if column.kind != KIND_IDENTIFIER:
        side.row_digest = _fold_in(_words_listed(side.row_digest), read.digests)
    side.held = _present_flags(side.held, read.digests)
    if column.kind == KIND_NUMBER:
        side.reading_digest = _fold_in(_words_listed(side.reading_digest), read.digests)
        side.reading_present = _present_flags(side.reading_present, read.digests)
    if column.kind == KIND_DATE:
        side.date_digest = _fold_in(_words_listed(side.date_digest), read.digests)
        side.date_present = _present_flags(side.date_present, read.digests)
    if column.fine:
        side.fine = _fold_in(_words_listed(side.fine) if side.fined else [0] * side.rows, read.digests)
        side.fined += 1
    return _take_combined(side, column, read)


def _walk_real(
    table: reading.Table, plan: "Plan | None", person: str, seed: int, printed: "dict[float, int] | None" = None,
    described: "frozenset[str] | None" = None, persons: "tuple[str, ...]" = (), absent: "frozenset[str]" = frozenset(),
    by_day: "frozenset[int]" = frozenset(), as_written: "dict[int, _Written] | None" = None,
) -> "tuple[_Side, _Real]":
    """The real table's walk, group by group: its plan (given or read), its halves and every set the checks look up; ``printed``, the long numbers of the report beside the twin (`_numbers_printed`); ``described``, the columns its description holds as record numbers (`_held_as_numbers`); ``by_day``, the date columns read at their day for the twin's sake (`_hour_left_out`); ``as_written``, how the description writes the ages and the numbers of few people (`_written_described`), None where there is none: a column named as an age is then read at 90 from there on."""
    names = table.column_names
    side = _new_side(table.n_rows)
    person_at = _person_place(table, person, plan)
    people = table.n_rows
    if person_at >= 0:
        people = _number_people(side, reading.column_values(table, person_at), absent)
        people = _join_people(side, table, person_at, persons, people, absent)
        side.nobody = _nobody(side.unit, side.nobody)
    halves = bytearray(_half_of(seed, unit) for unit in side.unit)
    real = _Real(
        Plan((), person_at, plan.source if plan is not None else "read"), halves, people, {}, {}, {}, {}, {}, {}, False,
        {}, whose=side.whose, written=dict(as_written) if as_written is not None else {},
    )
    counted_in = _counted_in(table, real.written)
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
            elif column.kind == KIND_DATE and at in by_day:
                column = dataclasses.replace(column, days=True)
                read = _read_cells(column, cells, False)
            elif column.kind == KIND_DATE and HOURS_ONE_IN * read.clocked >= sum(1 for value in read.values if value is not None):
                real.hours |= {at}
            if as_written is None and column.kind == KIND_NUMBER and column.age:
                real.written[at] = _age_undescribed(column.name)
            born = _born_early(cells, read) if column.kind == KIND_DATE else None
            if born is not None:
                real.written[at] = born
            # ...WHAT IS COMPARED WHOLE STANDS AS THE TWIN WRITES IT (`_read_as_written`), what C4 looks for as the table has it.
            standing = _read_as_written(table, at, real.written[at], read, True, counted_in) if at in real.written else cells
            seen = read if standing is cells else _read_cells(column, standing, column.kind == KIND_IDENTIFIER and column.place)
            column = dataclasses.replace(column, part=_of_the_combination(column, seen))
            # ...whether a person's rows are alike in it, read once a column, where one of the three below asks.
            different = len(set(seen.digests)) if several and column.kind != KIND_IDENTIFIER else 0
            stays_with = bool(listed) and column.part and column.kind in (KIND_LABEL, KIND_NUMBER) and not column.age
            measured = bool(several) and column.kind == KIND_NUMBER and not (column.part or column.age or column.coded)
            history = different > 60 or 1 << different > people
            alike = _alike(seen.digests, several, different) if stays_with or measured or history else False
            if stays_with and (not alike or _comes_and_goes(seen.digests, listed)):
                column = dataclasses.replace(column, part=False, fact=False, passing=alike)
            elif measured and alike:
                column = dataclasses.replace(column, fine=True)
            part = _take_common(side, column, seen)
            if column.part or column.kind == KIND_TEXT:
                real.facts[at] = _counted(part if column.part else _present_flags(bytearray(side.rows), seen.digests))
            if column.kind == KIND_NUMBER and _of_many_decimals(read):
                real.chance_free = True
            if column.kind in (KIND_NUMBER, KIND_DATE):
                units = _standard_units(seen.values)
                real.columns_units[at] = units
                codes = [_encoded(value, units) for value in seen.values]
                side.numbers += [(bytes(code & 255 for code in codes), bytes(code >> 8 for code in codes))]
            if column.kind == KIND_LABEL:
                label_codes = _label_codes(seen.digests)
                real.label_codes[at] = label_codes
                side.labels += [bytes(_label_code(label_codes, digest) for digest in seen.digests)]
            if column.kind == KIND_DATE:
                rare = _rare_in_halves(read, side.unit, halves)
                real.date_rare[at] = rare
                real.date_fresh[at] = _fresh_dates(read, side.unit, halves, rare)
            if column.kind == KIND_IDENTIFIER:
                real.placeholder_sets[at] = _placeholders(cells, None if at == person_at else side.unit)
                real.identifier_sets[at] = set(digest for digest in read.digests if digest != _MISSING_DIGEST)
                if column.released and not named_as_an_identifier(column.name):
                    real.identifier_sets[at] -= _names_nobody(cells, side.unit)
                elif column.released and person_at >= 0 and _named_as_a_number_alone(column.name):
                    real.shared_sets[at] = _shared_numbers(cells, side.unit)
                    real.identifier_sets[at] -= real.shared_sets[at]
                elif column.sentences and person_at >= 0:
                    real.shared_sets[at] = _shared_remarks(cells, read.digests, side.unit)
                    real.identifier_sets[at] -= real.shared_sets[at]
                _keep_names(real, at, column.name, cells, side.unit)
                if several and at != person_at:
                    stays = _numbered(_but_the_words(read.digests, cells, absent), side.unit)
                    if people < len(set(stays)) and 10 * len(set(stays)) <= 9 * side.rows:
                        side.stays += [stays]
                        real.stays_at += [at]
                    if len(side.stays) > STAY_COLUMNS_MOST:
                        finest = max((max(numbers), place) for place, numbers in enumerate(side.stays))[1]
                        side.stays = side.stays[:finest] + side.stays[finest + 1:]
                        real.stays_at = real.stays_at[:finest] + real.stays_at[finest + 1:]
            held = given.kind == KIND_IDENTIFIER or (described is not None and column.name in described)
            if held or described is None:
                # ...THE LONG NUMBERS AMONG THE WORDS OF A COLUMN ANSWERED AN IDENTIFIER, OR DESCRIBED AS RECORD NUMBERS
                # WHATEVER WAS ANSWERED (plan P4-D759): `keep` left the postal codes of addresses out of this look. Not of
                # one this check alone reads as an identifier: a remark's `25000 units` is a dose the twin may write.
                runs = _runs_held(cells)
                if runs and (given.kind == KIND_IDENTIFIER or described is not None):
                    real.runs[at] = runs
                elif runs:
                    real.untold += [column.name]
            if history and not alike:
                # ...EVERY COLUMN THAT CAN HOLD A PATIENT'S HISTORY, not one of them (the review of 0.1.1, item 8): it
                # changes within a person, and its different values make more lists than the table has people.
                side.items += [_items_held(seen.digests)]
                real.items_at += [at]
                if column.kind in (KIND_NUMBER, KIND_DATE) and different <= _MEMO_MOST:
                    real.item_numbers[at] = _item_numbers(side.items[-1], seen.values)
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
            if at != person_at and _in_words(column, cells):
                real.often[at] = _often_written(cells)
                if column.things or column.kind == KIND_LABEL:
                    real.named[at] = _judged_whole(column, cells, side.unit, {**things.days, **things.fractions} if column.things else {})
            texts = _texts_among(column, cells, read)
            real.listed[at] = _a_list(cells) if column.kind in (KIND_TEXT, KIND_LABEL, KIND_IDENTIFIER) else ""
            if at not in real.runs or not inside_text.wordy(cells):
                # ...A PLACE IS FREED BY NO ANSWER AND NO NUMBER OF PEOPLE (plan P4-D760). In a column of record numbers every
                # long number among words is looked for already, but no number behind a point where a cell has a word or two. A
                # key without words is compared whole, there and in a column this check alone reads so, but one named for a place
                # or one whose shared values are left out of that: a part of a made-up `CT06123-2031` is a real one's by chance.
                named = _named_for_a_place(column.name)
                whole = column.kind == KIND_IDENTIFIER and not (named or column.released or column.sentences)
                sure, perhaps = _places_held(texts, named, taxonomy.named_as_no_zip(column.name), held, whole)
                # ...THE ANSWER `code` FREES WHAT THE FORM CANNOT TELL, and nothing else.
                perhaps = set() if given.coded else perhaps
                if sure or perhaps:
                    real.places[at] = (sure, perhaps)
            plain = _long_numbers_among_short(column, cells, read, side.unit)
            if plain:
                real.typed_sets[at] = {_typed_key(cells[row]) for row, digest in enumerate(read.digests) if digest in plain}
            if printed and column.kind == KIND_NUMBER and not column.coded:
                real.printed |= _printed_of_few(read, side.unit, printed, plain)
            if _among(column) or (column.kind in (KIND_NUMBER, KIND_DATE, KIND_LABEL) and at not in real.element_sets):
                notes = _notes_held(column, texts, read, side.unit)
                if notes[0] or plain:
                    real.notes[at] = (notes[0] | plain, notes[1])
                    real.ordinary[at] = _ordinary_sizes(column, texts, read)
                    real.told[at] = (_told_texts(column, texts, read, notes[0]), notes[1])
            remarks = column.remarks or column.sentences
            if column.kind != KIND_IDENTIFIER or remarks:
                # ...IN REMARKS NEARLY EACH ITS OWN TOO: a whole one copied is met there, one's address in other words was not.
                # NOR IN THOSE NOBODY WAS ASKED ABOUT (plan P4-D771): the one line said of them was that no whole remark is equal.
                few, many = _contacts_held(texts, read, side.unit, column.things or column.coded)
                many_hold |= many
                if few:
                    real.contacts[at] = few
            elif at != person_at and _holds_addresses(cells):
                real.addressed += [at]
            # ...a street address whatever the column was answered and is taken for: no answer makes a home nobody's.
            homes = _homes_held(texts, read, side.unit)
            if homes:
                real.homes[at] = homes
            # ...AND A NUMBER OF ONE'S OWN beside its words: a plate, a precinct, a study number (plan P4-D784).
            forms = inside_text.own_forms(texts, side.unit, RARE_HOLDERS_MOST + 1)
            if forms:
                drawn = held or (described is None and column.kind == KIND_IDENTIFIER and not remarks)
                real.own_said[at] = (forms, _homes_held(texts, read, side.unit, forms), drawn)
            if column.kind != KIND_IDENTIFIER or column.released or remarks:
                real.old_ages[at] = frozenset(_old_ages_met(texts, read, real.listed[at]))
            numbered = _numbers_told(texts, read, side.unit) if remarks else set()
            if numbered:
                real.long_numbers[at] = numbered
            if column.kind != KIND_IDENTIFIER and at in real.detail_sets and (real.detail_sets[at] or real.element_sets[at]):
                real.told[at] = (_told_texts(column, texts, read, real.detail_sets[at]), real.element_sets[at])
            columns += [column]
    real.plan = Plan(tuple(columns), person_at, real.plan.source)
    # ...an address many people hold in one column is nobody's in another.
    real.contacts = {at: real.contacts[at] - many_hold for at in real.contacts if not real.contacts[at] <= many_hold}
    _own_numbers(table, real, columns, side.unit)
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
        _read_open(side, table, real)
    return side, real


def _hour_left_out(at: int, read: _Cells, real: _Real) -> bool:
    """Whether a date column of the twin, as read, holds dates and no hour where the real one's cells do (`_Real.hours`).

    `2031-03-14` IS NEVER `2031-03-14 08:23` (plan P4-D777): each cell is read as it is written, and the whole courses
    of visits of 1,000 of 2,000 patients, copied with the hour left out, met nobody in C3 or in C4. Both tables are then
    walked again with that column at its calendar day (`run_checks`), as one that holds no hour in the real table is.
    """
    return at in real.hours and read.clocked == 0 and any(value is not None for value in read.values)


def _walk_twin(table: reading.Table, real: _Real, chosen: "list[int]") -> "tuple[_Side, _Twin]":
    """The twin's walk, read by the real table's plan: its digests, C4's counts, and C2's codes of the chosen rows."""
    plan = real.plan
    side = _new_side(table.n_rows)
    people = table.n_rows
    if plan.person >= 0:
        people = _number_people(side, reading.column_values(table, plan.person), real.whose.absent)
        people = _join_the_twin(side, table, real.whose, people)
        # ...one list in C3 all the same: what stands there may be one real patient's.
        side.nobody = -1
    found = _Twin(people, [], [], [], [], [], [], [])
    for start, end in reading.column_groups(table):
        for at in range(start, end):
            column = plan.columns[at]
            cells = reading.column_values(table, at)
            read = _read_cells(column, cells, column.kind == KIND_IDENTIFIER and column.place)
            # ...as the real table's walk: what is compared whole stands as a twin writes it, and C4 reads what is written.
            standing = _read_as_written(table, at, real.written[at], read, False) if at in real.written else cells
            seen = read if standing is cells else _read_cells(column, standing, column.kind == KIND_IDENTIFIER and column.place)
            part = _take_common(side, column, seen)
            if at in real.facts and _written_otherwise(
                    real.facts[at], _counted(part if column.part else _present_flags(bytearray(side.rows), seen.digests))):
                found.otherwise += [at]
            if column.kind == KIND_DATE and _hour_left_out(at, read, real):
                found.by_day += [at]
            if at in real.open_sets:
                _fold_open(side, seen.digests, *real.open_sets[at])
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
                side.items += [_items_held(seen.digests)]
            if at in real.stays_at:
                side.stays += [_numbered(_but_the_words(read.digests, cells, real.whose.absent), None)]
            texts = _texts_among(column, cells, read)
            if any(texts):
                met = _met_elsewhere(texts, real, at)
                if met[0] or met[1]:
                    found.elsewhere[at] = met
            if at in real.contacts:
                mine = _contacts_met(texts, read, real.contacts[at])
                if mine:
                    found.contacts[at] = mine
            if at in real.homes:
                lived = _homes_met(texts, read, side.unit, real.homes[at])
                if lived[0]:
                    found.homes[at] = lived
            if at in real.own_said:
                forms, numbers, drawn = real.own_said[at]
                # ...of a record number the whole is judged so, and its parts by what random figures meet (`_parts_met`).
                theirs = _homes_met(texts, read, side.unit, numbers, forms, False if drawn else None)
                parts = _parts_met(texts, read, numbers, forms) if drawn else (0, 0)
                if parts[0] and (not theirs[0] or parts[0] - parts[1] > theirs[0] - theirs[1]):
                    theirs = parts
                if theirs[0]:
                    found.own_said[at] = theirs
            if at != plan.person:
                beside = _told_here(real, at, texts, read)
                if beside:
                    found.told[at] = beside
            if at in real.often:
                least, whole, own = real.named[at] if at in real.named else (0, set(), {})
                asked = ["" if digest in whole else cells[row] for row, digest in enumerate(read.digests)] if whole else cells
                pairs = _pairs_written(asked, real.often[at], least, None, real.listed[at], own)
                if pairs is None:
                    found.marked[at] = _pairs_marked(asked, real.often[at], least, real.listed[at], own)
                elif pairs:
                    found.beside[at] = pairs
            if at in real.old_ages:
                # ...ONE THAT NO REAL CELL SAYS AS WELL (plan P4-D781): `age;106;weight;30` was put together by the twin alone.
                aged = _old_ages_met(texts, read, real.listed[at])
                if aged:
                    found.old_ages[at] = sum(aged[age] for age in aged)
            if at in real.long_numbers:
                numbered = _numbers_told_again(texts, real.long_numbers[at])
                if numbered:
                    found.long_numbers[at] = numbered
            if at in real.notes:
                rare_notes, said_in_them = real.notes[at]
                sizes = real.ordinary[at]
                copied = sum(1 for row, digest in enumerate(read.digests) if digest in rare_notes and (
                    texts[row] or read.values[row] is None or _size_of(read.values[row]) not in sizes))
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
                if equal and column.remarks:
                    found.remarks[at] = _remarks_met(cells, read, held)
                if kept:
                    found.placeholders += [(column.name, sum(1 for cell in cells if cell in kept))]
                if at in real.shared_sets and real.shared_sets[at]:
                    found.shared += [(column.name, sum(1 for digest in read.digests if digest in real.shared_sets[at]))]
            if at in real.runs:
                found.runs[at] = _runs_met(cells, real.runs[at])
            if at in real.places:
                found.places[at] = _places_met(texts, real.places[at], _named_for_a_place(column.name))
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
                codes = [_encoded(value, units) for value in seen.values]
                found.numbers += [[codes[row] for row in chosen]]
                found.numbers_counted += [_counted(bytes(code >> _PLACE_CODE_BITS for code in codes))]
            if column.kind == KIND_LABEL:
                labels = bytes(_label_code(real.label_codes[at], digest) for digest in seen.digests)
                found.labels += [[labels[row] for row in chosen]]
                found.labels_counted += [_counted(labels)]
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


def _check_rows(real_side: _Side, real: _Real, twin_side: _Side, without: "frozenset[int]" = frozenset()) -> Check:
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
    ``without``: the columns that the rows were folded without (`_folded_again`).
    """
    if all(column.kind == KIND_IDENTIFIER or at in without for at, column in enumerate(real.plan.columns)):
        said = "No other column is left to compare." if without else "Every column is an identifier, which C4 reads."
        return Check("C1", "exact row copy", False, True, (said,))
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
    The real rows that name nobody, more than any one patient has, are nobody's set (`_Side.nobody`, plan P4-D772).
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
        if len(rows_of[unit]) >= PATIENT_ROWS_LEAST and unit in shown and unit != side.nobody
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
    units = [unit for unit in sorted(rows_of)
             if len(rows_of[unit]) >= PATIENT_ROWS_LEAST and unit in shown and unit != real_side.nobody]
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


def _chance_count_at_most(expected: float, tail: float = _CHANCE_TAIL) -> int:
    """The most matches a count with this expectation reaches by chance: the least whole number a Poisson count of that mean passes with a probability no greater than ``tail``, or `_CHANCE_TAIL`, the one-sided tail past `NOISE_ERRORS` standard errors -- its terms summed in turn and read against their whole sum (no exponential function), or, past a mean of `_CHANCE_POISSON_MOST`, the normal law's `NOISE_ERRORS` standard errors over the mean. Raises nothing."""
    if expected > _CHANCE_POISSON_MOST:
        return int(expected + (NOISE_ERRORS if tail >= _CHANCE_TAIL else NOISE_ERRORS + 1.0) * math.sqrt(expected)) + 1
    terms = [1.0]
    while len(terms) < _CHANCE_TERMS_MOST and (len(terms) <= expected or terms[-1] > terms[0] * 1e-18):
        terms += [terms[-1] * expected / len(terms)]
    whole = math.fsum(terms)
    below = 0.0
    for count in range(len(terms)):
        below = below + terms[count]
        if 1.0 - below / whole <= tail:
            return count
    return len(terms)


def _courses(units: "list[int]", columns: "list[list[float | None]]", read: "set[int]") -> "dict[int, tuple[int, float, float]]":
    """Of each person or stay ``read``, their dates in ``columns`` taken together: the course; the first date; and how uncommon the course is.

    A ROW IS ONE THING, the tuple of its days over all the columns, counted
    from the person's first date: the course is a digest of the set of their
    rows, as their whole dates are (`_patients`). Taken date by date, the same
    days paired another way were one course, and a real patient's pairs passed
    (the outside reading of 0.1.1). How uncommon: the doublings of its steps
    from one row to the next, each by the share of all steps like it, and of
    its length by the share of people with as many rows. One pass over the
    rows; each person's own are put in order.
    """
    rows_of: "dict[int, set[tuple[float, ...]]]" = {unit: set() for unit in read}
    for row, unit in enumerate(units):
        if unit in rows_of:
            days = [column[row] for column in columns]
            rows_of[unit] |= {tuple(_NO_DAY if day is None else day for day in days)}
    ordered: "dict[int, tuple[float, list[tuple[float, ...]]]]" = {}
    steps: "dict[tuple[float, ...], int]" = {}
    for unit in rows_of:
        first = min((day for held in rows_of[unit] for day in held if day != _NO_DAY), default=_NO_DAY)
        if first != _NO_DAY:
            course = sorted(tuple(day if day == _NO_DAY else day - first for day in held) for held in rows_of[unit])
            ordered[unit] = (first, course)
            for before, after in zip(course, course[1:]):
                step = _step(before, after)
                steps[step] = steps[step] + 1 if step in steps else 1
    long: "dict[int, int]" = {}
    for unit in ordered:
        _count_in(long, len(ordered[unit][1]), 1)
    every = sum(steps[step] for step in steps)
    uncommon = {step: _doublings(steps[step] / every) for step in steps}
    found: "dict[int, tuple[int, float, float]]" = {}
    for unit in ordered:
        first, course = ordered[unit]
        found[unit] = (hash(tuple(course)), first, _doublings(long[len(course)] / len(ordered)) + math.fsum(
            uncommon[_step(before, after)] for before, after in zip(course, course[1:])))
    return found


def _step(before: "tuple[float, ...]", after: "tuple[float, ...]") -> "tuple[float, ...]":
    """What lies between two rows of a person's dates, column by column; between a date and none, or none and none, `_NO_DAY`."""
    return tuple(_NO_DAY if _NO_DAY in (one, other) else other - one for one, other in zip(before, after))


def _a_week_on(courses: "dict[int, tuple[int, float, float]]", person: "dict[int, int]") -> "tuple[dict[int, tuple[int, int, float]], int]":
    """C3'S YARDSTICK FOR VISITS A WEEK APART (plan P4-D748), read from the real patients', or stays', ``courses`` (`_courses`; ``person``: whose each is): of each course, how often one of its patients, as they are or moved by whole weeks, has another's dates; how many of these meetings are gone once that one patient is taken out; and how uncommon the course is. Last, how often that was asked of all.

    A COURSE OF FIVE WEEKS BEGUN ON THE SAME MONDAY gives two patients the
    same dates by chance. The table's rows dealt again among its patients
    (`_dealt_again`) break the week that makes it likely and meet none, two
    halves are too few pairs to show it, and dates taken one by one
    (`_lists_of_one`) call it one person's own: an honest twin with one such
    patient was refused. A week on, the same patients meet others as often
    as chance has it. They are moved by 1 to `SET_WEEKS_MOVED` weeks back and
    on, as far as the first and the last course begun. ONLY REAL PATIENTS ARE
    MOVED: nothing the twin holds widens what it is allowed. In step with the
    rows; no I/O.

    A FEW PEOPLE WITH THE SAME DATES AS THEY ARE MEET NOBODY BY THAT, unless
    more than `RARE_HOLDERS_MOST` do: they may be one patient registered
    twice, and one such pair let a copy of that patient's visits go, three
    a copy of any other's (plan P4-D776). Nor does a patient's own other
    stay, a week on, say what others do.
    """
    begun: "dict[int, dict[float, int]]" = {}
    together: "dict[tuple[int, float], set[int]]" = {}
    uncommon: "dict[int, float]" = {}
    for unit in courses:
        course, first, uncommon[course] = courses[unit]
        if course not in begun:
            begun[course] = {}
        if first not in begun[course]:
            begun[course][first] = person[unit]
        elif begun[course][first] != person[unit]:
            if (course, first) not in together:
                together[(course, first)] = {begun[course][first]}
                begun[course][first] = _SEVERAL
            if len(together[(course, first)]) <= RARE_HOLDERS_MOST:
                together[(course, first)] |= {person[unit]}
    earliest = min((courses[unit][1] for unit in courses), default=0.0)
    latest = max((courses[unit][1] for unit in courses), default=0.0)
    met = {course: 0 for course in begun}
    own: "dict[int, int]" = {}
    asked = 0
    for unit in courses:
        course, first, _uncommon = courses[unit]
        asked += 1
        own[unit] = 1 if (course, first) in together and len(together[(course, first)]) > RARE_HOLDERS_MOST else 0
        for weeks in range(1, SET_WEEKS_MOVED + 1):
            for moved in (first - weeks * 7 * _SECONDS_A_DAY, first + weeks * 7 * _SECONDS_A_DAY):
                if earliest <= moved <= latest:
                    asked += 1
                    own[unit] += 1 if moved in begun[course] and begun[course][moved] != person[unit] else 0
        met[course] += own[unit]
    # ...each meeting is counted from both sides: a patient with half of a course's has a part in every one.
    alone = {course: 0 for course in begun}
    for unit in courses:
        course = courses[unit][0]
        alone[course] += own[unit] if 2 * own[unit] == met[course] else 0
    return {course: (met[course], alone[course], uncommon[course]) for course in begun}, asked


def _chance_a_week_on(equal: "list[int]", twins: int, moved: "tuple[dict[int, tuple[int, int, float]], int]", doubted: bool = True) -> bool:
    """Whether the twin's sets of dates that are a real patient's (``equal``, the course of each) are no more than chance makes of ``twins`` patients (``moved``, `_a_week_on`).

    EACH COURSE ANSWERS FOR ITSELF: as many of the twin's patients as that
    very course, as it is and moved by whole weeks, met another real patient
    of it, and by chance. A pooled count let one patient's irregular course
    pass on an unrelated routine's allowance (the outside reading of 0.1.1).
    And all together, the courses that met another least first, so that many
    copies are not one allowed each. Asked where the first yardsticks doubt
    the twin (``doubted``).

    A COURSE THAT NEVER MET ANOTHER, as one that a single patient has, is
    always asked for: among patients who share a routine's dates the one whose
    visits are their own moves no rate. It is allowed what the real table
    shows of such courses and nothing of any routine: each real patient is
    taken out in turn, and how often that one then met a course that never met
    another is how often a fresh patient does. Where the real table shows
    none, none is allowed and one copied patient refuses the twin. The most
    uncommon first, so that the patient with the most visits is not hidden
    among those with six: up to each, the meetings on courses as uncommon or
    more, or the part of all of them that falls there by the shares of the
    courses' steps, whichever is larger. MEASURED on invented clinics whose
    visits are missed now and then, where a fresh patient does fall on a
    course that one real patient has: of 168 second samples 29 were refused
    where none was allowed in any case; so, one to six in 100 of a clinic's,
    and one copied patient in 37 to 71 of 100.
    """
    found, asked = moved
    each = twins / max(asked, 1)
    held: "dict[int, int]" = {}
    for course in equal:
        _count_in(held, course, 1)
    often = {course: found[course][0] for course in found if found[course][0]}
    tail = SET_TAIL / max(len(often), 1)
    if any(held[course] > _chance_count_at_most((found[course][0] + 1) * each, tail) for course in held if doubted or course not in often):
        return False
    alone = sum(found[course][1] for course in found)
    lone = {course: _halvings(found[course][2]) for course in found if course not in often}
    whole = math.fsum(lone[course] for course in lone)
    if not _no_more_than(
        [(-found[course][2], held[course]) for course in held if course in lone],
        [
            _one_more([(-found[course][2], float(found[course][1])) for course in found if found[course][1]]),
            [(-found[course][2], (alone + 1) * lone[course] / whole) for course in lone] if whole > 0.0 else [],
        ] if alone else [], each, SET_TAIL,
    ):
        return False
    return not doubted or _no_more_than(
        [(float(often[course]), held[course]) for course in held if course in often],
        [_one_more([(float(often[course]), float(often[course])) for course in often])], each, tail,
    )


def _one_more(met: "list[tuple[float, float]]") -> "list[tuple[float, float]]":
    """The meetings ``met``, each at its place in an order, read one meeting high from the first on; none where there is none."""
    return [(min(place for place, _count in met), 1.0), *met] if met else []


def _no_more_than(held: "list[tuple[float, int]]", met: "list[list[tuple[float, float]]]", each: float, tail: float) -> bool:
    """Whether the twin's patients (``held``, each course's place in an order and its patients) are, up to every place, no more than chance makes (``tail``, `_chance_count_at_most`) of the real patients' meetings up to there: the most that any reading of them (``met``) gives, each meeting worth ``each`` of the twin's. All are put in order."""
    ordered = sorted(held)
    readings = [sorted(reading_) for reading_ in met]
    reached = [0] * len(readings)
    counted = [0.0] * len(readings)
    mine = 0
    for place in range(len(ordered)):
        mine += ordered[place][1]
        for one, meetings in enumerate(readings):
            while reached[one] < len(meetings) and meetings[reached[one]][0] <= ordered[place][0]:
                counted[one] += meetings[reached[one]][1]
                reached[one] += 1
        most = max(counted, default=0.0)
        last = place + 1 == len(ordered) or ordered[place + 1][0] > ordered[place][0]
        if last and mine > _chance_count_at_most(most * each, tail):
            return False
    return True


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
    steps: "tuple[list[int], list[int], list[int]]", own: "dict[int, dict[int, int]]", held_by: "dict[int, int]",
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
    holders: "dict[int, set[int]]", sought: "set[int]", numbers: "dict[int, float]", ranked: bool = False,
) -> "set[int]":
    """Of the real lists ``sought`` (their digests, `_lists`), those no other person would come to by chance (lane CHECK, plan P4-D687).

    WHAT CHANCE MAKES is read from the people who do not hold the list, by two
    laws, and is HOW MANY OF AS MANY PEOPLE WOULD HOLD JUST THAT LIST. One: each
    draws as many rows as they have from the others' rows (`_from_their_rows`):
    with one patient of four hundred laboratory rows among patients of ten, that
    patient's list and the longest one's of every honest twin held every test
    (plan P4-D772). Two: each holds a value as often as the people like them do
    (`_from_people_alike`): the usual diagnoses of an operation, or its
    medicines, are what its other patients hold, a person's own history what
    nobody like them does. A list is its few people's own where, over all the
    lists that one to `RARE_HOLDERS_MOST` people hold, fewer than `LIST_CHANCE`
    like it would be met so. ``ranked`` (plan P4-D787): fewer than that as
    improbable as it, or more, added up over `LISTS_ASKED_MOST` of those lists,
    each standing for as many; so of common and seldom codes in one table a list
    of seldom ones stays its people's own.

    EACH IS A LAW STATED WHOLE: under it a person holds one list and no other,
    so that all lists together are met as often as there are people, and no more
    (plan P4-D776). A chance put too high lets a copied patient go. Read before
    as the chances of each value multiplied, which leaves out that rows spent on
    one value are not there for another, a patient with all of thirty tests, once
    each, among patients of ten rows was met a million times too often, and their
    copy passed.

    ``held``: each patient's or stay's list; ``person``: whose it is;
    ``holders``: the people who hold each. At most `LISTS_ASKED_MOST` lists
    are asked, the most improbable first. None is that only counts a person's
    rows (`_lists_that_count`). Passes over the rows made only where a twin
    holds a list a few real people hold.
    """
    few = [said for said in holders if len(holders[said]) <= RARE_HOLDERS_MOST]
    others = {said for _mixed, said in sorted((_mix(said), said) for said in few)[:LISTS_ASKED_MOST]} if ranked else set()
    source = {held[unit][1]: unit for unit in held if held[unit][1] in sought or held[unit][1] in others}
    own: "dict[int, dict[int, int]]" = {}
    held_by: "dict[int, int]" = {}
    last: "dict[int, int]" = {}
    whose: "list[int]" = []
    before: "list[int]" = []
    new: "list[int]" = []
    for unit, item in zip(units, items):
        if unit in held and item:
            if unit not in own:
                own[unit] = {}
            if item not in own[unit]:
                _count_in(held_by, item, 1)
                if unit in last:
                    whose += [unit]
                    before += [last[unit]]
                    new += [item]
            last[unit] = item
            _count_in(own[unit], item, 1)
    counting = _lists_that_count((whose, before, new), own, held_by, person, {source[said] for said in source if said in sought}, numbers)
    left = {said for said in source if said in sought and source[said] not in counting}
    if not left:
        return set()
    # ...as if one person more were there, so that no value is one that everybody holds.
    share = {item: held_by[item] / (len(own) + 1) for item in held_by}
    seldom = {said: math.fsum(_doublings(share[item]) for item in own[source[said]]) for said in left}
    left = {said for _seldom, said in sorted((-seldom[said], said) for said in left)[:LISTS_ASKED_MOST]}
    asked = {said: set(own[source[said]]) for said in sorted(left | others)}
    fine = LIST_CHANCE / max(1, len(few))
    most = LIST_CHANCE if ranked else fine
    shares, rows, falls = _others_shares(units, items, asked, holders, person)
    found = _from_their_rows(shares, rows, most, fine)
    _from_people_alike(found, asked, own, (share, falls), rows, holders, person, most, fine)
    if ranked:
        # ...how many as improbable as it, or more: each of the ``others``, and it among them, stands for as many of the few people's.
        stands = len(few) / max(1, len(others))
        found = {said: stands * math.fsum(found[one] for one in others | {said} if found[one] <= found[said]) for said in left}
    return {said for said in left if found[said] < most}


def _others_shares(
    units: "list[int]", items: "list[int]", lists: "dict[int, set[int]]", holders: "dict[int, set[int]]", person: "dict[int, int]",
) -> "tuple[dict[int, list[float]], dict[int, int], dict[int, float]]":
    """Of each of the ``lists`` (its different values), the share of the rows of everybody but its ``holders`` that each value has, the smallest first; how many rows with a value each patient, or stay, has; and the share of all these rows that each value has.

    A value nobody else has has none, so a list with one is as much its people's own as before. ``person``: whose each patient or stay
    is. One pass over the rows."""
    rows: "dict[int, int]" = {}
    every: "dict[int, int]" = {}
    theirs: "dict[int, dict[int, int]]" = {one: {} for said in lists for one in holders[said]}
    for unit, item in zip(units, items):
        if item:
            _count_in(every, item, 1)
            if unit >= 0:
                _count_in(rows, unit, 1)
            if unit in person and person[unit] in theirs:
                _count_in(theirs[person[unit]], item, 1)
    whole = sum(every[item] for item in every)
    spent = {one: sum(theirs[one][item] for item in theirs[one]) for one in theirs}
    shares: "dict[int, list[float]]" = {}
    for said in lists:
        left = max(1, whole - sum(spent[one] for one in holders[said]))
        shares[said] = sorted(
            (every[item] - sum(theirs[one][item] for one in holders[said] if item in theirs[one])) / left for item in lists[said]
        )
    return shares, rows, {item: every[item] / whole for item in every}


def _from_their_rows(shares: "dict[int, list[float]]", rows: "dict[int, int]", most: float, fine: float) -> "dict[int, float]":
    """Of each list (the ``shares`` of its values, `_others_shares`), how many of the people would hold just that list, did each draw as many rows as they have (``rows``): the first law of `_lists_of_one`. No further than ``most``, and so near that what is left out is little beside ``fine``."""
    many: "dict[int, int]" = {}
    for unit in rows:
        _count_in(many, rows[unit], 1)
    slight = fine / (LIST_CHANCE_SLIGHT * max(1, len(rows)))
    found: "dict[int, float]" = {}
    for said in shares:
        found[said] = 0.0
        for count in sorted(many):
            if found[said] < most:
                found[said] += many[count] * _just_these(shares[said], count, slight)
    return found


def _from_people_alike(
    found: "dict[int, float]", lists: "dict[int, set[int]]", own: "dict[int, dict[int, int]]", shares: "tuple[dict[int, float], dict[int, float]]",
    rows: "dict[int, int]", holders: "dict[int, set[int]]", person: "dict[int, int]", most: float, fine: float = 0.0,
) -> None:
    """Added to ``found``, for each of the ``lists``: how many of the other people would hold just that list, did each hold a value as often as the people like them do: the second law of `_lists_of_one`. No further than ``most``, and as near as ``fine`` asks (`_from_their_rows`).

    THE LAW IS STATED WHOLE. A person is taken, and those like them: who hold at least half of the same values, seen from either side
    (`_ones_like`). Each value is held as often as among these, counted with one more person who has none of it, or at its share of all
    people (the first of ``shares``) times one of `WRITTEN_RATES` where that is more; and EVERY OTHER VALUE IS NOT. With the last left
    out, all lists together were met far more often than there are people. The patients of one operation are like one another, and hold
    its usual values three times in four; a list that nobody's like comes near is met by none.

    NOBODY COMES TO MORE VALUES THAN THEY HAVE ROWS. Who has a value on two rows draws their rows: from those of the people like them,
    with one more person's drawn from everybody's (`_just_these`; the second of ``shares``), and the smaller of the two chances is
    taken. Where each of a person's values stands on one row the rows follow the values, and say nothing of who might have one more:
    there it counts how many of all people have so many values, or one fewer.

    The `LIST_NEAR_MOST` people whose lists are nearest are asked, and the others taken to come to it as often as the last of these.
    Who has none of its values is not counted. ``own``: each one's values and the rows each stands on; ``rows``: how many rows each has;
    ``person``: whose each is; ``holders``: who holds each list, none of them asked nor counted among those like another."""
    share, falls = shares
    left = [said for said in sorted(lists) if found[said] < most]
    if not left:
        return
    of: "dict[int, list[int]]" = {item: [] for said in left for item in lists[said]}
    some: "dict[int, list[int]]" = {}
    units_of: "dict[int, list[int]]" = {one: [] for said in left for one in holders[said]}
    reach: "dict[int, int]" = {}
    one_in = 1 + len(own) // LIST_ALIKE_AMONG
    for unit in own:
        _count_in(reach, _within_reach(rows[unit], own[unit]), 1)
        if person[unit] in units_of:
            units_of[person[unit]] += [unit]
        for item in own[unit]:
            if item in of:
                of[item] += [unit]
            if _mix(unit) % one_in == 0:
                if item in some:
                    some[item] += [unit]
                else:
                    some[item] = [unit]
    unwritten = [{item: _ln(1.0 - rate * share[item]) for item in share} for rate in WRITTEN_RATES]
    never = [math.fsum(one[item] for item in one) for one in unwritten]
    slight = fine / (LIST_CHANCE_SLIGHT * max(1, len(own)))
    for said in left:
        wanted = lists[said]
        theirs = {unit for one in holders[said] for unit in units_of[one]}
        both: "dict[int, int]" = {}
        for item in wanted:
            for unit in of[item]:
                _count_in(both, unit, 1)
        far = sum(reach[size] for size in reach if size >= len(wanted))
        far -= sum(1 for unit in theirs if _within_reach(rows[unit], own[unit]) >= len(wanted))
        enough = far / max(1, len(own) - len(theirs))
        near = sorted((len(own[unit]) + len(wanted) - 2 * both[unit], unit) for unit in both
                      if unit not in theirs and (enough > 0.0 if rows[unit] == len(own[unit]) else rows[unit] >= len(wanted)))
        asked: "list[float]" = []
        for _away, unit in near[:LIST_NEAR_MOST]:
            mine = own[unit]
            like = [mine, *(own[other] for other in _ones_like(mine, own, some) if other != unit and other not in theirs)]
            chance = _as_those_like(wanted, like, share, unwritten, never)
            if rows[unit] == len(mine):
                chance = chance * enough
            elif chance > slight:
                chance = min(chance, _just_these(_rows_of_those_like(wanted, like, falls), rows[unit], slight))
            asked += [chance]
            found[said] += chance
            if found[said] >= most:
                break
        if found[said] < most and len(near) > len(asked):
            last = asked[-LIST_NEAR_MOST // 4:]
            found[said] += (len(near) - len(asked)) * math.fsum(last) / len(last)


def _within_reach(rows: int, mine: "dict[int, int]") -> int:
    """How many different values a person might have come to, by theirs (``mine``) and their ``rows``: as many as rows where a value stands on two, else one more than they have."""
    return rows if rows > len(mine) else rows + 1


def _ones_like(mine: "dict[int, int]", own: "dict[int, dict[int, int]]", some: "dict[int, list[int]]") -> "list[int]":
    """Of the people sought among (``some``: who holds each value), those who hold at least half of the values of ``mine``, and at least half of whose own (``own``) are among them."""
    both: "dict[int, int]" = {}
    for item in mine:
        for other in some[item] if item in some else ():
            _count_in(both, other, 1)
    return [other for other in both if 2 * both[other] >= max(len(mine), len(own[other]))]


def _as_those_like(
    wanted: "set[int]", like: "list[dict[int, int]]", share: "dict[int, float]", unwritten: "list[dict[int, float]]", never: "list[float]",
) -> float:
    """How likely a person holds just the values ``wanted`` who holds each as often as the people ``like`` them do (`_from_people_alike`): the mean over `WRITTEN_RATES`. ``unwritten``: for each rate the logarithm of how likely each value of all is not held at its ``share``; ``never``: their sums."""
    held: "dict[int, int]" = {}
    for one in like:
        for item in one:
            _count_in(held, item, 1)
    chance = 0.0
    for rate, without, none in zip(WRITTEN_RATES, unwritten, never):
        parts = [none]
        for item in held:
            has = max(held[item] / (len(like) + 1), rate * share[item])
            parts += [_ln(has if item in wanted else 1.0 - has) - without[item]]
        parts += [_ln(rate * share[item]) - without[item] for item in wanted if item not in held]
        chance += _exp(min(0.0, math.fsum(parts))) / len(WRITTEN_RATES)
    return chance


def _rows_of_those_like(wanted: "set[int]", like: "list[dict[int, int]]", falls: "dict[int, float]") -> "list[float]":
    """Of each value ``wanted`` its share of the rows of the people ``like`` one another, with one more person's of as many rows as they have on average, drawn from everybody's (``falls``: each value's share of all rows); the smallest first."""
    spent = {item: 0 for item in wanted}
    drawn = 0
    for one in like:
        for item in one:
            drawn += one[item]
            if item in spent:
                spent[item] += one[item]
    return sorted((spent[item] + falls[item] * drawn / len(like)) / (drawn + drawn / len(like)) for item in wanted)


def _just_these(shares: "list[float]", rows: int, slight: float = 0.0) -> float:
    """How likely it is that so many ``rows``, each falling on a value by its share of all of them, fall on the values of ``shares`` alone and leave none of them out: never less than that chance (the multinomial law, summed over every way to deal the rows), and at most 2.6 times it; a chance of ``slight`` or less is read no closer.

    THE CHANCE OF THE WHOLE, NOT OF EACH VALUE BY ITSELF (plan P4-D776). Thirty rows fall on thirty values once each in one try of
    776,000 million (30!/30^30); the chances of each value, multiplied, say one in 700,000. Two limits stand above the chance, and the
    smaller is taken. ONE: the chances of each value, multiplied. Rows that fall on one value leave fewer for the others, so together they
    are never likelier; close where the rows are many. TWO: as if each value had a count of its own, one or more, and the counts came to
    just so many rows. The chance is rows!/x^rows times the product of e^(share x) - 1, times how often such counts come to that total, for
    any x; and no total is met more often than 2 / sqrt(1 + 4 variance) (such counts have one peak: their logarithms bend down). Where
    the rows are as many as the values, two is the chance itself."""
    if rows < len(shares) or min(shares) <= 0.0:
        return 0.0
    within = min(math.fsum(shares), 1.0)
    apart = _times_itself(within, rows)
    for one in shares:
        if apart <= slight:
            return apart
        apart = apart * (1.0 - _times_itself(1.0 - min(1.0, one / within), rows))
    whole = rows * _ln(within) + _ln_of_orders(rows)
    parts = [one / within for one in shares]
    if rows == len(shares):
        return min(apart, _exp(min(0.0, whole + math.fsum(_ln(one) for one in parts))))
    # ...the x at which the counts come to so many rows on average, from above: near is enough, for any x gives a limit.
    nearer = float(min(rows, 2 * (rows - len(shares))))
    for _step_ in range(8):
        tilt = nearer
        mets = [_one_or_more(tilt * one) for one in parts]
        means = [tilt * one / met for one, met in zip(parts, mets)]
        spread = max(0.0, math.fsum(mean * (1.0 + tilt * one - mean) for mean, one in zip(means, parts)))
        nearer = tilt - (math.fsum(means) - rows) * tilt / spread if spread > 0.0 else tilt
        if not 0.0 < nearer < tilt * 0.99:
            break
    together = whole - rows * _ln(tilt) + tilt + math.fsum(_ln(met) for met in mets) + min(0.0, _ln(2.0 / math.sqrt(1.0 + 4.0 * spread)))
    return min(apart, _exp(min(0.0, together)))


def _one_or_more(mean: float) -> float:
    """How likely a count is one or more where ``mean`` are expected (Poisson's law), 1 - e^-mean, by sums and products alone: read for a small part of the mean and doubled again and again."""
    halved = 0
    while mean > 0.0625:
        mean, halved = mean / 2.0, halved + 1
    met = mean * (1.0 - mean / 2.0 * (1.0 - mean / 3.0 * (1.0 - mean / 4.0 * (1.0 - mean / 5.0 * (1.0 - mean / 6.0 * (1.0 - mean / 7.0))))))
    for _doubled in range(halved):
        met = met * (2.0 - met)
    return met


def _ln_of_orders(count: int) -> float:
    """The natural logarithm of ``count``! (in how many orders so many things stand): of the whole number itself up to 30, past it Stirling's series, 1e-14 of it away at most."""
    if count <= 30:
        orders = 1
        for one in range(2, count + 1):
            orders = orders * one
        return _ln(float(orders))
    size = float(count)
    return (size + 0.5) * _ln(size) - size + _LN_2_PI / 2.0 + (1.0 - (1.0 - 2.0 / (7.0 * size * size)) / (30.0 * size * size)) / (12.0 * size)


def _ln(value: float) -> float:
    """The natural logarithm of a number above 0, by sums, products and quotients alone, so that every computer writes the same one."""
    part, doubled = math.frexp(value)
    if part < 0.7:
        part, doubled = 2.0 * part, doubled - 1
    near = (part - 1.0) / (part + 1.0)
    total = 0.0
    for odd in range(23, 0, -2):
        total = total * near * near + 1.0 / odd
    return doubled * _LN_2 + 2.0 * near * total


def _exp(value: float) -> float:
    """The number of 1 or less whose natural logarithm this is (`_ln`), 0 where it is too small to write."""
    doubled = max(int(value / _LN_2 - 0.5), -1100)
    part = value - doubled * _LN_2 if doubled > -1100 else 0.0
    total = 1.0
    for count in range(18, 0, -1):
        total = 1.0 + total * part / count
    return math.ldexp(total, doubled)


def _as_anyone_has(units: "list[int]", words: "list[int]", asked: "set[int]") -> "set[int]":
    """Of the patients ``asked``, those whose days a person of as many rows would come to, each drawn from the others' rows (`_just_these`, plan P4-D772): every day of the year, of one number with thousands of rows. Such days are no course of visits."""
    own: "dict[int, set[int]]" = {unit: set() for unit in asked}
    for unit, word in zip(units, words):
        if unit in own and word:
            own[unit] |= {word}
    held = {unit: own[unit] for unit in own if own[unit]}
    shares, rows, _falls = _others_shares(units, words, held, {unit: {unit} for unit in held}, {unit: unit for unit in held})
    return {unit for unit in held if _just_these(shares[unit], rows[unit]) >= LIST_CHANCE}


def _times_itself(share: float, times: int) -> float:
    """A share multiplied by itself so many times, by products alone."""
    out = 1.0
    while times > 0:
        out = out * share if times % 2 else out
        share = share * share
        times = times // 2
    return out


def _a_step_on(
    units: "list[int]", items: "list[int]", held: "dict[int, tuple[int, int]]", person: "dict[int, int]", numbers: "dict[int, float]",
) -> "tuple[dict[int, tuple[int, ...]], dict[tuple[int, ...], float]]":
    """C3'S YARDSTICK FOR NUMBERS THAT STAND CLOSE TOGETHER (plan P4-D776), read from the real people's lists (``held``) of a column of ``numbers``: of each list its shape, how many of the column's steps each value stands above the smallest; and of each shape, how many of as many people would hold a real person's list of it by chance.

    THE WEIGHTS AFTER EACH DIALYSIS stand within a pound of one another, so two patients of like weight have the same seven of them by
    chance. Rows drawn one by one (`_lists_of_one`) do not show it, and an honest twin with one such patient was refused. A list moved by
    one of 1 to `LIST_STEPS_MOVED` steps, up or down, is another person's as often as chance has it: on average, one time for each two
    people whose lists stand so far apart, over the steps. ONLY REAL PEOPLE'S LISTS ARE MOVED, and what one patient has more than once
    raises nothing: a list that several people hold counts for one of them, for they may be one patient registered twice, and never as
    it is; two people count once, however many stays each has, and a person's own stays not at all. The column's step is the commonest
    distance between one of its real values and the next; a list with a value off those steps has no shape, and is not excused."""
    values = sorted({numbers[item] for item in set(items) if item in numbers})
    apart: "dict[float, int]" = {}
    for before, after in zip(values, values[1:]):
        gap = round(after - before, 9)
        apart[gap] = apart[gap] + 1 if gap in apart else 1
    step = min(((-apart[one], one) for one in apart if one > 0.0), default=(0, 0.0))[1]
    if step <= 0.0:
        return {}, {}
    place = {item: round(numbers[item] / step) for item in numbers}
    even = {item for item in numbers if abs(numbers[item] / step - place[item]) <= 1e-6}
    places: "dict[int, set[int]]" = {unit: set() for unit in held}
    odd: "set[int]" = set()
    for unit, item in zip(units, items):
        if unit in places and item:
            if item in even:
                places[unit] |= {place[item]}
            else:
                odd |= {unit}
    shapes: "dict[int, tuple[int, ...]]" = {}
    begun: "dict[tuple[int, ...], dict[int, int]]" = {}
    for unit in places:
        if unit not in odd:
            ordered = sorted(places[unit])
            shape = tuple(one - ordered[0] for one in ordered)
            shapes[held[unit][1]] = shape
            if shape not in begun:
                begun[shape] = {}
            begun[shape][ordered[0]] = min(person[unit], begun[shape][ordered[0]]) if ordered[0] in begun[shape] else person[unit]
    met: "dict[tuple[int, ...], float]" = {}
    for shape in begun:
        whose = begun[shape]
        pairs = {
            (min(whose[first], whose[first + moved]), max(whose[first], whose[first + moved]))
            for first in whose for moved in range(1, LIST_STEPS_MOVED + 1)
            if first + moved in whose and whose[first] != whose[first + moved]
        }
        met[shape] = len(pairs) / LIST_STEPS_MOVED
    return shapes, met


def _chance_a_step_on(
    copied: "list[int]", each: float, moved: "tuple[dict[int, tuple[int, ...]], dict[tuple[int, ...], float]]",
) -> bool:
    """Whether the twin's lists of numbers that are a few real people's (``copied``) are no more than chance makes of numbers that stand close together (``moved``, `_a_step_on`; ``each``, how many people the twin has for one real person).

    EACH SHAPE ANSWERS FOR ITSELF, as each course of visits does (`_chance_a_week_on`): as many as people of that very shape met another
    person's list, and by chance (`SET_TAIL`); none where they never did. And all the twin's together, by the shapes it holds alone, so
    that many copies are not one allowed each."""
    shapes, met = moved
    held: "dict[tuple[int, ...], int]" = {}
    for said in copied:
        if said not in shapes or met[shapes[said]] <= 0.0:
            return False
        held[shapes[said]] = held[shapes[said]] + 1 if shapes[said] in held else 1
    if any(held[shape] > _chance_count_at_most(met[shape] * each, SET_TAIL) for shape in held):
        return False
    return len(copied) <= _chance_count_at_most(math.fsum(met[shape] for shape in held) * each, SET_TAIL)


def _each_once(units: "list[int]", items: "list[int]") -> "list[int]":
    """A column's items, and 0 for each that the same patient, or stay, has on a row before: each different value of a patient is drawn once, however often it stands (plan P4-D787). Rows of nobody, -1, stay as they are."""
    had: "dict[int, set[int]]" = {}
    out: "list[int]" = []
    for unit, item in zip(units, items):
        if item and unit >= 0:
            if unit not in had:
                had[unit] = set()
            if item in had[unit]:
                item = 0
            else:
                had[unit] |= {item}
        out += [item]
    return out


def _runs(units: "list[int]", items: "list[int]") -> "dict[int, tuple[int, ...]]":
    """Each patient's, or stay's, values in the table's order; one that stands on several of his rows on end, as a pulse copied forward, once."""
    runs: "dict[int, list[int]]" = {}
    for unit, item in zip(units, items):
        if unit >= 0 and item:
            if unit not in runs:
                runs[unit] = [item]
            elif runs[unit][-1] != item:
                runs[unit] += [item]
    return {unit: tuple(runs[unit]) for unit in runs}


def _pairs(units: "list[int]", whose: "dict[int, int]") -> int:
    """How many pairs these patients, or stays, make, two stays of one person none."""
    held: "dict[int, int]" = {}
    for unit in units:
        _count_in(held, whose[unit], 1)
    return (len(units) * len(units) - sum(held[one] * held[one] for one in held)) // 2


def _parted(runs: "dict[int, tuple[int, ...]]", whose: "dict[int, int]") -> "list[int]":
    """How many pairs of real people's runs hold the same first values and part at the next, by how many they share: none, one, two and on.

    Two runs that are the same to their end part nowhere and are not
    counted: they may be one patient registered twice, who excuses no copy.
    No more steps than the runs hold values.
    """
    alike = [list(runs)]
    parted: "list[int]" = []
    while alike:
        place = len(parted)
        apart = 0
        still: "list[list[int]]" = []
        for units in alike:
            next_: "dict[int, list[int]]" = {}
            for unit in units:
                item = runs[unit][place] if place < len(runs[unit]) else 0
                if item not in next_:
                    next_[item] = []
                next_[item] += [unit]
            apart += _pairs(units, whose) - sum(_pairs(next_[item], whose) for item in next_)
            still += [next_[item] for item in next_ if item and len(next_[item]) > 1]
        parted += [apart]
        alike = still
    return parted


def _ln_of_pairs(parted: "list[int]", long: int) -> float:
    """The natural logarithm of how many pairs of a table's people chance makes that share so many first values (``parted``, `_parted`).

    Counted as far as `RUN_PAIRS_LEAST` pairs part at each place; past that
    each further value is shared as seldom as the last two counts say. So
    the table itself says how alike its people are and in what order their
    values come.
    """
    most = 0
    for place in range(len(parted)):
        if parted[place] > parted[most]:
            most = place
    last = most
    while last + 1 < len(parted) and parted[last + 1] >= RUN_PAIRS_LEAST:
        last += 1
    after = parted[last + 1] if last + 1 < len(parted) else 0
    if parted[last] < RUN_PAIRS_LEAST:
        return _ln(float(max(1, parted[last])))
    if long <= last:
        return _ln(float(sum(parted[long:])))
    step = (after + 1.0) / (parted[last] + 1.0) if last == most else (after + parted[last]) / (parted[last] + parted[last - 1])
    return _ln(parted[last] / (1.0 - step)) + (long - last) * _ln(step)


def _ln_of_the_rest(course: "tuple[int, ...]") -> float:
    """The natural logarithm of how likely somebody whose values first come in the order of this ``course`` has all that comes back in it too, at the same places.

    Read off the course itself, against the round, of any length to
    `ROUND_MOST`, that foretells it best: a value that comes back is the one of
    a round before as often as it is in this course, and else any other of the
    person's. So a chart whose medicines are given in rounds is foretold by its
    first, however often one of them stands in a round; visits coded with any
    one of a patient's diagnoses are not. What comes back inside a round that
    does not come twice is any other of the person's values as well; and so is
    one value alone that comes back, for one is no round (`ROUND_LEAST`).
    """
    came: "set[int]" = set()
    back: "list[bool]" = []
    for item in course:
        back += [item in came]
        came |= {item}
    any_other = _ln(max(1.0, len(came) - 1.0))
    best = -sum(back) * any_other
    for span in range(1, min(len(course), ROUND_MOST + 1)):
        later = [course[at] == course[at - span] for at in range(span, len(course)) if back[at]]
        same = sum(later)
        other = len(later) - same
        if same >= ROUND_LEAST:
            chance = -(other + (sum(back[:span]) if 2 * span > len(course) else 0)) * any_other
            best = max(best, chance + same * _ln(same / len(later)) + (other * _ln(other / len(later)) if other else 0.0))
    return best


def _drawn_once(
    real: "tuple[list[int], list[int], list[int]]", twin: "tuple[list[int], list[int], list[int]]", held: "dict[int, tuple[int, int]]",
    made: "dict[int, tuple[int, int]]", person: "dict[int, int]", holders: "dict[int, set[int]]", alone: "set[int]", numbers: "dict[int, float]",
) -> "list[int]":
    """The lists of the twin's patients, or stays, that hold a few real people's own (``alone``, `_lists_of_one`, by which every row is a draw), of those for whom it stays so when EACH DIFFERENT VALUE OF A PATIENT IS DRAWN ONCE (plan P4-D787).

    A pulse copied forward onto the next rows, the four medicines of a chart
    given day after day, the diagnosis that every visit is coded with: each row
    says again what is known. Read as twenty draws, a list of four or five such
    values looks like nobody's by chance, while many of a thousand people share
    one in every table: honest twins of a chart were refused nearly always. So
    each list is asked again, the lists ranked by how improbable they are.

    WHAT CHANCE THEN MAKES IS A COPY ALL THE SAME where the twin's patient has
    the values of one of these people in the same order, each where it first
    comes, and the table's own pairs of people (`_parted`) say that chance makes
    fewer than `RUN_CHANCE` of them share an order so long; or where he has the
    whole course, to its last change, and chance hardly makes that with it
    (`_ln_of_the_rest`): the second day of a medicine chart says what the first
    did, the visits of a long illness do not.
    """
    units, items, people = real
    drawn = _each_once(units, items)
    if drawn == items:
        return [made[unit][1] for unit in made if made[unit][1] in alone]
    own = _lists_of_one(units, drawn, held, person, holders, alone, numbers, True)
    first = _runs(units, drawn)
    parted = _parted(first, {unit: one for unit, one in zip(units, people)})
    as_long: "dict[int, int]" = {}
    for unit in first:
        _count_in(as_long, len(first[unit]), 1)
    chance = {long: _ln_of_pairs(parted, long) + _ln(as_long[long] / len(first)) for long in as_long}
    line = _ln(RUN_CHANCE)
    few = [unit for unit in held if held[unit][1] in alone]
    in_order = {first[unit] for unit in few if chance[len(first[unit])] < line}
    runs = _runs(units, items)
    his = _runs(twin[0], _each_once(twin[0], twin[1]))
    whole = _runs(twin[0], twin[1])
    met = {whole[unit] for unit in made if made[unit][1] in alone}
    to_the_end = {
        runs[unit] for unit in few
        if runs[unit] in met and first[unit] not in in_order and chance[len(first[unit])] + _ln_of_the_rest(runs[unit]) < line
    }
    return [
        made[unit][1] for unit in made
        if made[unit][1] in own or made[unit][1] in alone and (his[unit] in in_order or whole[unit] in to_the_end)
    ]


def _check_lists(
    noun: str, name: str, real: "tuple[list[int], list[int], list[int]]", twin: "tuple[list[int], list[int], list[int]]",
    numbers: "dict[int, float]", dated: bool = False, measured: bool = False,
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
    neither. AND NO TWIN MAY HOLD a list that one to `RARE_HOLDERS_MOST` real people
    hold and chance does not make (`_lists_of_one`; and of those, each
    different value of a patient drawn once, `_drawn_once`). That two real people
    share one excuses no other: they may be one patient registered twice, and
    eleven copied patients passed beside such a pair (plan P4-D776). A column
    of dates (``dated``) is held to the visits a week on (`_a_week_on`), one
    of measured numbers (``measured``) to the lists a step on (`_a_step_on`).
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
    few = {signature for _size, signature in met}
    alone = _lists_of_one(units, items, held, person, holders, few, numbers) if few else set()
    copied = [signature for _size, signature in met if signature in alone]
    if copied and not dated:
        copied = _drawn_once(real, twin, held, made, person, holders, alone, numbers)
    by_chance = not copied
    if copied and dated:
        # ...a column of dates: the same lists a week on, before the twin is refused (`_a_week_on`). None with a text in it.
        dated_rows = [(unit, numbers[item]) for unit, item in zip(units, items) if item in numbers]
        texts = {unit for unit, item in zip(units, items) if item and item not in numbers}
        courses = _courses([unit for unit, _day in dated_rows], [[day for _unit, day in dated_rows]], set(held) - texts)
        course_of = {held[unit][1]: courses[unit][0] for unit in courses}
        by_chance = all(signature in course_of for signature in alone) and _chance_a_week_on(
            [course_of[signature] for signature in copied], len(made), _a_week_on(courses, person)
        )
    elif copied and measured:
        by_chance = _chance_a_step_on(copied, len(made) / len(held), _a_step_on(units, items, held, person, numbers))
    lines += [
        f"On whole lists of {LIST_ITEMS_LEAST} different values of {name} or more: {len(copied)} of the twin's {noun} hold a list "
        f"that is a few real people's own ({RARE_HOLDERS_MOST} at most hold it), which no other person would come to by chance, or "
        "not in that order; "
        f"allowed up to {len(copied) if by_chance else 0}."
    ]
    if passed and by_chance:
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
        weeks: "list[str]" = []
        if not readings and tally.twin_in_first + tally.twin_in_second:
            real.sets_doubted = True
            if real.courses:
                moved = _a_week_on(real.courses, {unit: unit for unit in real.courses})
                dates = _patients(real_side, _words_listed(real_side.date_digest), real_side.date_present)
                twins = _patients(twin_side, _words_listed(twin_side.date_digest), twin_side.date_present)
                met_again = {twins[unit] for unit in twins}
                usual = _as_anyone_has(real_side.unit, _words_listed(real_side.date_digest), {
                    unit for unit in real.courses if dates[unit] in met_again and not moved[0][real.courses[unit][0]][0]})
                course_of = {dates[unit]: real.courses[unit][0] for unit in real.courses if unit not in usual}
                one = _chance_a_week_on([course_of[twins[unit]] for unit in twins if twins[unit] in course_of], len(twins), moved, not one)
                met = sum(moved[0][course][0] for course in moved[0])
                weeks += [
                    f"Visits may stand a week apart, so each real patient's dates were held to the others' as they are and moved by 1 to "
                    f"{SET_WEEKS_MOVED} weeks: {_ten_thousandths(met / max(moved[1], 1))} per 10,000 were another real patient's. "
                    f"Read so, each course of visits by itself, the twin has {'no more' if one else 'more'} than chance gives."
                ]
        passed = passed and one
        lines += [f"On {what}: {line}" for line in [*said, *weeks]]
    if measured:
        lines += ["Allowance: what chance gives, read on the real table's two halves and on its own rows dealt again among its "
                  "patients; for dates that are above both, on its patients' own dates moved by whole weeks. None where the "
                  "comparisons asked meet no real patient's set."]
    # ...THE REAL ROWS THAT NAME NOBODY, WHERE THEY ARE MORE THAN ANY ONE PATIENT HAS, ARE NOBODY'S LIST (plan P4-D772). They are many
    # patients', counted as one everywhere else; together they hold every value a column has, and so do the twin's: an honest twin was
    # refused for that one list. The twin's own stay one list: one real patient's course may stand there.
    keyed = [("patients", [-1 if unit == real_side.nobody else unit for unit in real_side.unit], twin_side.unit)]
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
                real.plan.columns[real.items_at[at]].kind == KIND_DATE,
                real.plan.columns[real.items_at[at]].kind == KIND_NUMBER and not real.plan.columns[real.items_at[at]].coded,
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


def _allowed_undrawn(real: _Real, at: int, found: "tuple[int, int, float, int]") -> "tuple[bool, str]":
    """Whether what a twin's column holds of the real long numbers or places (``found``: `_runs_met`, `_places_met`) is what it may hold, and the words that end the line's sentence with how much that is: none, but what chance makes where the report beside the twin says that the column was made from the description alone (`_drawn_from_the_record`)."""
    cells, different, by_chance, most = found
    if not by_chance or real.drawn is None or real.plan.columns[at].name in real.drawn:
        return not cells, ". None is allowed, however many people share it." if cells else "."
    allowed = _chance_count_at_most(by_chance)
    return different <= allowed and cells <= most, (
        f"; this column was made from the description alone, and chance would make {by_chance:.2f}; allowed up to {allowed}, in "
        f"{most} cells at most."
    )


def _places_refused(real: _Real, twin: _Twin, kind: int) -> "tuple[str, ...]":
    """The columns in which the twin holds more real places (``kind`` 0) or numbers that may be one (1) than it may (`_allowed_undrawn`)."""
    return tuple(real.plan.columns[at].name for at in sorted(twin.places) if not _allowed_undrawn(real, at, twin.places[at][kind])[0])


def _noted(real: _Real, twin: _Twin) -> "tuple[str, ...]":
    """The columns of numbers, dates, times or labels in which C4 refuses a text of a few real people, or another column's name or number beyond chance (plan P4-D741)."""
    places = set(twin.notes) | {
        at for at in twin.contacts if _among(real.plan.columns[at]) or real.plan.columns[at].kind in (KIND_NUMBER, KIND_DATE, KIND_LABEL)
    }
    places |= {
        at for met in (twin.homes, twin.own_said) for at in met if met[at][0] > met[at][1]
        and (_among(real.plan.columns[at]) or real.plan.columns[at].kind in (KIND_NUMBER, KIND_DATE, KIND_LABEL))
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


def _look_again(table: reading.Table, real: _Real, units: "list[int]", places: "list[int]") -> "tuple[tuple[str, ...], tuple[str, ...]]":
    """The real table's columns at ``places`` (`_in_doubt`) read once more, so a twin that passes costs nothing more: a date column's fresh halves nine times (`_dates_moved`, kept in ``real``); returned, the names of the others whose values read as names of things (`_released_kind`) and hold nothing else of a person but a day (`_things_held`): the ones an answer would free; and apart, where no value looks like a name, those that hold other words nobody spoke of, remarks (`ColumnPlan.sentences`, whatever they say) or `drain, left, placed 3/4/2031`: answered a code, a number stands in the place of each that few people share."""
    unanswered: "list[str]" = []
    remarked: "list[str]" = []
    for at in places:
        column = real.plan.columns[at]
        cells = reading.column_values(table, at)
        if column.kind == KIND_DATE:
            real.date_moved[at] = _dates_moved(_read_cells(column, cells, False), units, real.halves)
            continue
        if column.sentences:
            remarked += [column.name]
            continue
        present = [cell for cell in cells if not parsing.is_missing_text(cell)]
        asked = _released_kind(ColumnPlan(column.name), present, cells, units if real.plan.person >= 0 else None)
        if asked is not None and asked.things:
            held = _things_held(asked, cells, _read_cells(asked, cells, False), units)
            if held.rare or held.sought:
                continue
            if held.named:
                unanswered += [column.name]
            else:
                remarked += [column.name]
    return tuple(unanswered), tuple(remarked)


def _check_identifiers(real: _Real, twin: _Twin, reported: bool = True) -> Check:
    """C4: identifier cells, text cells holding a person's details and ages past the top code (none allowed), rare real dates (a rate rule each), and the numbers of the report beside the twin (``reported``: one stands there)."""
    lines: "list[str]" = []
    passed = True
    measured = False
    for name, equal in twin.identifiers:
        measured = True
        passed = passed and equal == 0
        lines += [f"Identifier column {name}: {equal} twin cells equal a real one."]
    for at in sorted(twin.runs):
        # ...of the numbers among a record number's words, none, however many people share one (`_runs_held`). The twin that
        # the description makes alone knows none of them and may meet one by chance (`_runs_met`): so many are allowed, and
        # only where the report beside it says that this column was made so.
        cells, different = twin.runs[at][:2]
        fits, how_many = _allowed_undrawn(real, at, twin.runs[at])
        measured = True
        passed = passed and fits
        lines += [
            f"{_place_said(real.plan.columns[at])}: {cells} twin cells hold a long number that stands among the words of a real cell, "
            f"such as a postal code, a lot, a serial number or a latitude ({different} different ones){how_many}" + (
                "" if fits else
                " Describe the table again and make the twin again with this version. If this line comes back, take these numbers out "
                "of the column in a copy of your table, and make the twin from that copy.")
        ]
    for at in sorted(twin.places):
        # ...A PLACE SMALLER THAN A STATE, none either, whatever was answered (`_places_held`; plan P4-D760).
        cells, different = twin.places[at][0][:2]
        fits, how_many = _allowed_undrawn(real, at, twin.places[at][0])
        measured = True
        passed = passed and fits
        if cells:
            lines += [
                f"{_place_said(real.plan.columns[at])}: {cells} twin cells hold a real postal code or a real pair of coordinates of this "
                f"column ({different} different ones){how_many}" + (
                    "" if fits else
                    " A place smaller than a state is an identifier (HIPAA's Safe Harbor). Say that this column is one (--identifier), "
                    "or take the column, or the codes in it, out of a copy of your table; then describe it and make the twin again.")
            ]
        # ...AND FIVE FIGURES THAT MAY BE A POSTAL CODE OR A CODE OF ANOTHER KIND: refused, and said as no more than that.
        placed = not fits
        cells, different = twin.places[at][1][:2]
        fits, how_many = _allowed_undrawn(real, at, twin.places[at][1])
        passed = passed and fits
        if cells:
            lines += [
                f"{_place_said(real.plan.columns[at])}: {cells} twin cells hold five figures of this column that may be a real postal code "
                f"({different} different ones){how_many}" + (
                    "" if fits else " The line above says what to do." if placed else
                    " They are written as a postal code is behind its town, and codes of operations, tests and medicines are written so, "
                    "too. If they are such codes, say that this column holds codes (--code). If they are postal codes, say that it is an "
                    "identifier (--identifier), or take the column, or the postal codes in it, out of a copy of your table. Then make the "
                    "twin again.")
            ]
    if real.untold:
        # ...the columns nobody answered about are record numbers or not by the description alone (`_held_as_numbers`).
        columns = ""
        for name in real.untold[:_UNTOLD_NAMED]:
            columns = columns + ", " + name if columns else name
        more = f" and {len(real.untold) - _UNTOLD_NAMED} more" if len(real.untold) > _UNTOLD_NAMED else ""
        lines += [
            f"This check was run without the table's description, so it is not known whether column(s) {columns}{more} were held as "
            f"record numbers. Long numbers stand among their words, such as a lot, and the twin was searched for postal codes and "
            f"coordinates alone."
        ]
    for at in sorted(twin.chance):
        by_chance, most = twin.chance[at]
        lines += [
            f"Identifier column {real.plan.columns[at].name}: {by_chance} more equal a remark of 1 to {RARE_HOLDERS_MOST} real people "
            f"by chance: every word of it is one that many people write, it says nothing of a person, and at each number of words "
            f"they are no more than one half of the real people gives against the other (allowed up to {most} in all)."
        ]
    for name, kept in twin.placeholders:
        # ...apart, and judged by no bound: a placeholder more than `RARE_HOLDERS_MOST` people share names nobody.
        lines += [f"Identifier column {name}: {kept} twin cells hold a placeholder (a minus sign and at most "
                  f"{PLACEHOLDER_FIGURES} figures) that more than {RARE_HOLDERS_MOST} people share in the real "
                  f"column; it names no person and is not counted above."]
    unasked = {column.name for column in real.plan.columns if column.sentences}
    for name, kept in twin.shared:
        if name in unasked:
            lines += [f"Identifier column {name}: {kept} twin cells hold a remark that more than {RARE_HOLDERS_MOST} real people "
                      f"share and that says nothing of a person; it is not counted above."]
            continue
        lines += [f"Identifier column {name}: {kept} twin cells hold a number that more than {RARE_HOLDERS_MOST} real people "
                  f"share, as a visit's, a site's or a bed's is, or one that carries such a count on; you answered that it names "
                  f"no person, and it is not counted above."]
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
            f"{_place_said(real.plan.columns[at])}: {sum(twin.contacts[at][marks] for marks in twin.contacts[at])} twin cells hold an "
            f"e-mail address, a web address or a social security number that 1 to {RARE_HOLDERS_MOST} real people have; none is allowed."
        ]
    for at in sorted(twin.homes):
        lived, allowed = twin.homes[at]
        measured = True
        passed = passed and lived <= allowed
        lines += [
            f"{_place_said(real.plan.columns[at])}: {lived} street address(es) of the twin's people are one that 1 to {RARE_HOLDERS_MOST} "
            f"real people have, in whatever words; " + (
                f"up to {allowed} are allowed, which chance may make in a town as full as this one."
                if allowed else "none is allowed.") + ("" if lived <= allowed else " Make the twin again with this version.")
        ]
    for at in sorted(twin.own_said):
        theirs, allowed = twin.own_said[at]
        measured = True
        passed = passed and theirs <= allowed
        lines += [
            f"{_place_said(real.plan.columns[at])}: {theirs} number(s) that the twin's people have beside the same words, or beside "
            f"another number, are one that 1 to {RARE_HOLDERS_MOST} real people have there, where such a number is mostly one "
            f"person's own (a plate, a precinct, a study number); " + (
                f"up to {allowed} are allowed, which chance may make." if allowed else "none is allowed.") + (
                "" if theirs <= allowed else " Make the twin again with this version.")
        ]
    for at in sorted(twin.told):
        measured = True
        passed = False
        lines += [
            f"{_place_said(real.plan.columns[at])}: {sum(twin.told[at][marks] for marks in twin.told[at])} twin cells hold a text, a "
            f"name, a number or an address that 1 to {RARE_HOLDERS_MOST} real people have in another column; none is allowed."
        ]
    for at in sorted(twin.beside):
        measured = True
        passed = False
        lines += [
            f"{_place_said(real.plan.columns[at])}: {sum(twin.beside[at][pair] for pair in twin.beside[at])} times two words stand near each "
            f"other in the twin that only 1 to {RARE_HOLDERS_MOST} real people write near each other, though more people write each of them "
            f"({len(twin.beside[at])} different pairs), as a person's given name and family name do; none is allowed. Make the twin again "
            f"with this version."
        ]
    for at in sorted(twin.old_ages):
        measured = True
        passed = False
        lines += [
            f"{_place_said(real.plan.columns[at])}: {twin.old_ages[at]} twin cells say an exact age above {AGE_TOP - 1}, as only an age is "
            f"said (95 years old, aged 95), or a year of birth that shows one (born in 1926); none is allowed, however many people have "
            f"it. " + ("Describe the table again and answer that this column holds ages." if real.old_ages[at] else
                       "No real cell of this column says one: describe the table again and make the twin again with this version.")
        ]
    for at in sorted(twin.long_numbers):
        measured = True
        passed = False
        lines += [
            f"{_place_said(real.plan.columns[at])}: {twin.long_numbers[at]} twin cells hold a telephone number, or a whole number of "
            f"{taxonomy.IDENTIFIER_WORD_FIGURES} figures or more, that 1 to {RARE_HOLDERS_MOST} real people have; none is allowed. Make "
            f"the twin again with this version."
        ]
    if real.printed:
        measured = True
        passed = False
        lines += [
            f"The report beside the twin: {len(real.printed)} numbers it prints are ones that 1 to {RARE_HOLDERS_MOST} real people have (of "
            f"{EXACT_FIGURES} figures or more, or a long number typed among short ones); none is allowed, for the report leaves with the "
            f"twin. Make the twin again with this version."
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
                f"the real table{' or, long ones, among the short numbers of another column' if real.typed_sets else ''}; with their last figure changed {moved / 9:.2f} do on average, by chance; allowed up to "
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
    if not reported:
        lines += ["No report stands beside the twin (its name with -report.txt), so none was read. If one leaves with the twin, put it there and check again."]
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


def _combination_tally(
    real: "tuple[list[int], list[int]]", twin: "list[int]", seed: int, shared: "frozenset[int]" = frozenset(),
    left_out: "frozenset[int]" = frozenset(),
) -> _Tally:
    """C5's counts at the split of the people under ``seed``: ``real``, each combination's person and digest, and ``twin``, each twin one's digest, against the combinations one person of a half holds, but for those of ``shared``; no real person's combination of ``left_out`` is counted for a fresh one."""
    counts: "list[dict[int, int]]" = [{}, {}]
    halves = bytearray(_half_of(seed, unit) for unit in real[0])
    for unit, digest, half in zip(real[0], real[1], halves):
        held = counts[half]
        held[digest] = unit if (digest not in held or held[digest] == unit) and digest not in shared else _SEVERAL
    tally = _Tally()
    matched: "dict[int, int]" = {}
    read: "dict[int, int]" = {}
    for unit, digest, half in zip(real[0], real[1], halves):
        if digest in left_out:
            continue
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


def _numbers_behind(column: ColumnPlan, part: "list[int]", read: _Cells) -> "dict[int, float]":
    """The number behind each digest of a column of numbers' part of the combinations (`_combination_part`), an age in whole years."""
    return {digest: float(_whole_years(value)) if column.age else value for digest, value in zip(part, read.values) if value is not None}


def _combination_parts(table: reading.Table, real: _Real, ours: bool) -> "tuple[list[list[int]], list[dict[int, float]]]":
    """Each column's part of C5's combinations, a digest a row, in the order the walk folds them in (`_take_common`); and of a column of numbers the number behind each digest, an age in whole years. ``ours``: it is the real table."""
    parts: "list[list[int]]" = []
    numbers: "list[dict[int, float]]" = []
    for start, end in reading.column_groups(table):
        for at in range(start, end):
            column = real.plan.columns[at]
            if column.part:
                place = column.kind == KIND_IDENTIFIER and column.place
                read = _read_cells(column, _as_it_stands(table, at, real.written, ours), place)
                part = _combination_part(column, read)
                if part is not None:
                    parts += [part]
                    numbers += [_numbers_behind(column, part, read) if column.kind == KIND_NUMBER else {}]
    return parts, numbers


def _people_in_order(units: "list[int]", part: "list[int]", numbers: "dict[int, float]") -> "list[tuple[int, int]]":
    """A column's numbers (``numbers``, by the digest that ``part`` has on a row) from the lowest up: each one's digest and how many people have it or a lower one, a person once a number."""
    people: "dict[int, int]" = {}
    for digest in _once_a_person(units, part)[1]:
        if digest in numbers:
            _count_in(people, digest, 1)
    found: "list[tuple[int, int]]" = []
    for _number, digest in sorted((numbers[digest], digest) for digest in people):
        found += [(digest, people[digest] + (found[-1][1] if found else 0))]
    return found


def _as_the_twin_writes(
    real: "tuple[list[list[int]], list[dict[int, float]]]", twin: "tuple[list[list[int]], list[dict[int, float]]]",
    units: "tuple[list[int], list[int]]",
) -> "tuple[list[list[int]], bool]":
    """Each column's part of the real rows' combinations (`_combination_parts`), a number that the twin writes nowhere read as the one that stands at its place among the twin's people, those of either table (``units``) put in the order of their numbers.

    A TWIN WRITES THE AGES OF A FEW PEOPLE TOGETHER. MEASURED on an invented
    clinic of 1,150 patients: the product's own twin wrote 42 for the 139
    younger than 49, and `42, F, fistula`, two real people's as written, stood
    on 58 of its people as it should, for 46 real ones are meant. (The nearest
    number it writes was read before: 49 for the 41 of 46 to 48.) A COLUMN IS
    READ SO ONLY WHERE such numbers stand on one real row in
    `UNWRITTEN_ONE_IN` at most: a twin that writes a single person's age on
    everybody would make that person's facts everybody's. The second value
    says whether every column that holds such numbers was read so: where one
    was not, the twin's people beside a combination have that one age as well
    and tell nothing (`_check_combinations`). One pass over the rows, and the
    different numbers of the column put in order.
    """
    found: "list[list[int]]" = []
    known = True
    for part, numbers, others, written in zip(real[0], real[1], twin[0], twin[1]):
        moved = sum(1 for digest in part if digest in numbers and digest not in written)
        if not moved or not written or moved * UNWRITTEN_ONE_IN > len(part):
            found += [part]
            known = known and not moved
            continue
        ours, theirs = _people_in_order(units[0], part, numbers), _people_in_order(units[1], others, written)
        read: "dict[int, int]" = {}
        below = at = 0
        for digest, upto in ours:
            while theirs[at][1] * 2 * ours[-1][1] <= (below + upto) * theirs[-1][1]:
                at += 1
            below = upto
            if digest not in written:
                read[digest] = theirs[at][0]
        found += [[read[digest] if digest in read else digest for digest in part]]
    return found, known


def _facts_counted(
    real: "tuple[bytes | bytearray | list[int], list[list[int]]]",
    twin: "tuple[bytes | bytearray | list[int], list[list[int]]]",
    entries: "tuple[list[int], list[int]]",
) -> "tuple[dict[int, int], list[list[int]], list[dict[int, int]]]":
    """Of the real people's combinations whose every fact the twin writes: how many people hold each; its facts, one list a column in the same order; and how many of the twin's people have each fact, a column at a time.

    ``real`` and ``twin`` are each row's combination and each column's part of
    it; ``entries`` the combinations of the real people and of the twin's, one
    a person and combination.
    """
    held: "list[dict[int, int]]" = [{}, {}]
    row_of: "list[dict[int, int]]" = [{}, {}]
    for side, table in enumerate((real, twin)):
        for digest in entries[side]:
            _count_in(held[side], digest, 1)
        for row, digest in enumerate(_words_listed(table[0])):
            row_of[side][digest] = row
    theirs: "list[dict[int, int]]" = []
    for part in twin[1]:
        theirs += [{}]
        for digest in held[1]:
            _count_in(theirs[-1], part[row_of[1][digest]], held[1][digest])
    kept = {digest: held[0][digest] for digest in held[0]
            if all(part[row_of[0][digest]] in counts for part, counts in zip(real[1], theirs))}
    return kept, [[part[row_of[0][digest]] for digest in kept] for part in real[1]], theirs


def _dealt_apart(
    counted: "tuple[dict[int, int], list[list[int]], list[dict[int, int]]]", entries: "tuple[list[int], list[int]]"
) -> "dict[int, float]":
    """How often each combination of the real people would stand among a twin's were its facts (``counted``, `_facts_counted`) dealt among its people apart from one another: the product of the shares its facts have, each the SMALLER of its shares in the two tables; 0 where the twin writes one of the facts nowhere.

    THE SMALLER, for a real person's facts copied onto many of the twin's make
    each of these facts common there, and so gave their own copies leave (the
    outside reading of 0.1.1: one person's on 16,000 of 20,000). A twin
    writes no rare age and no rare ward: a fact's share in the real table is
    read among the people whose every fact the twin writes.
    """
    kept, facts, theirs = counted
    every = sum(kept[digest] for digest in kept)
    shares = [1.0] * len(kept)
    for column, other in zip(facts, theirs):
        ours: "dict[int, int]" = {}
        for fact, digest in zip(column, kept):
            _count_in(ours, fact, kept[digest])
        shares = [share * min(ours[fact] / every, other[fact] / len(entries[1])) for share, fact in zip(shares, column)]
    found = {digest: 0.0 for digest in entries[0]}
    for digest, share in zip(kept, shares):
        found[digest] = share
    return found


def _weighed(counted: "tuple[dict[int, int], list[list[int]], list[dict[int, int]]]") -> "dict[int, float]":
    """What each real person counts for, by their combination, where every fact is to be as frequent among them as among the twin's people (``counted``, `_facts_counted`): each column's shares set right in turn, `WEIGHED_ROUNDS` times over."""
    kept, facts, theirs = counted
    weights = [float(kept[digest]) for digest in kept]
    for _round in range(WEIGHED_ROUNDS):
        for column, other in zip(facts, theirs):
            held: "dict[int, float]" = {}
            for fact, weight in zip(column, weights):
                held[fact] = held[fact] + weight if fact in held else weight
            weights = [weight * other[fact] / held[fact] for fact, weight in zip(column, weights)]
    return {digest: weight / kept[digest] for digest, weight in zip(kept, weights)}


def _met_as_weighed(real: "tuple[list[int], list[int]]", weights: "dict[int, float]", seed: int, shared: "frozenset[int]") -> float:
    """How many times as often a fresh half holds a combination that one person of the other holds (but one of ``shared``) once its people count as they are ``weights`` (`_weighed`), over `COMBINATION_SPLITS` splits: 1 at least, so that this look is never the narrower one, and `RARE_HOLDERS_MOST` meetings are read beside them that count once, for a few people's weights say little."""
    hits = weighed = 0.0
    for split in range(COMBINATION_SPLITS):
        held: "list[dict[int, int]]" = [{}, {}]
        halves = bytearray(_half_of(seed + split, unit) for unit in real[0])
        for unit, digest, half in zip(real[0], real[1], halves):
            known = held[half]
            known[digest] = unit if digest not in known or known[digest] == unit else _SEVERAL
        for digest, half in zip(real[1], halves):
            if digest in weights and digest not in shared and digest in held[1 - half] and held[1 - half][digest] != _SEVERAL:
                hits += 1.0
                weighed += weights[digest]
    every = [weights[digest] for digest in real[1] if digest in weights]
    return max((weighed * len(every) / math.fsum(every) + RARE_HOLDERS_MOST) / (hits + RARE_HOLDERS_MOST), 1.0) if hits else 1.0


def _nobody_holds(real: "tuple[list[int], list[int]]", twin: "list[int]", apart: "dict[int, float]") -> "tuple[float, float, float]":
    """How often combinations are ones that no real person holds: the twin's; a real person's, but for that person, among those whose every fact the twin writes; and those that facts dealt apart (``apart``, `_dealt_apart`) would make. A copy is one somebody holds, so copies lower the first and add to none."""
    people: "dict[int, int]" = {}
    for unit, digest in zip(real[0], real[1]):
        people[digest] = unit if digest not in people or people[digest] == unit else _SEVERAL
    written = [digest for digest in real[1] if apart[digest] > 0.0]
    if not twin or not written:
        return 0.0, 0.0, 0.0
    return (
        sum(1 for digest in twin if digest not in people) / len(twin),
        sum(1 for digest in written if people[digest] != _SEVERAL) / len(written),
        max(1.0 - math.fsum(apart[digest] for digest in people), 0.0),
    )


def _mixed_share(ours: float, real_ones: float, dealt: float) -> float:
    """How freely a twin mixes its people's facts, 0 to 1, from the three rates of `_nobody_holds`: where the twin's stands between a real person's and that of facts dealt apart."""
    return min(max((ours - real_ones) / (dealt - real_ones), 0.0), 1.0) if dealt > real_ones else 0.0


def _dealt_on_one(real: "tuple[list[int], list[int]]", apart: "dict[int, float]", seed: int) -> float:
    """How often facts dealt apart (``apart``) would make a combination that one person alone of a half holds, at the split under ``seed``; both halves summed, as every rate here is (`_allowed_rate`)."""
    held: "list[dict[int, int]]" = [{}, {}]
    for unit, digest in zip(real[0], real[1]):
        known = held[_half_of(seed, unit)]
        known[digest] = unit if digest not in known or known[digest] == unit else _SEVERAL
    return math.fsum(apart[digest] for known in held for digest in known if known[digest] != _SEVERAL)


def _by_others(entries: "tuple[list[int], list[int]]", key: "dict[int, int]", wanted: "frozenset[int]", holders: "frozenset[int]") -> "dict[int, int]":
    """Of each combination ``wanted``, how many of the ``entries`` (one a person and combination: its person, its digest) that have its ``key`` are of people who do not hold it (``holders``: who holds any of them)."""
    asked = {key[digest] for digest in wanted}
    every: "dict[int, int]" = {}
    own: "dict[int, int]" = {}
    for unit, digest in zip(entries[0], entries[1]):
        if key[digest] in asked:
            _count_in(every, key[digest], 1)
            if unit in holders:
                _count_in(own, hash((unit, key[digest])), 1)
    theirs: "dict[int, int]" = {}
    for unit, digest in zip(entries[0], entries[1]):
        if digest in wanted:
            _count_in(theirs, digest, own[hash((unit, key[digest]))])
    return {digest: every[key[digest]] - theirs[digest] for digest in wanted}


def _told_by(
    rows: "tuple[bytes | bytearray | list[int], list[list[int]]]", entries: "tuple[list[int], list[int]]", wanted: "frozenset[int]"
) -> "list[dict[int, float]]":
    """A fact at a time, on how many people each combination ``wanted`` would stand by those who hold every fact of it BUT THAT ONE, were it as frequent among them as among all others: where 33 hold `86, M, fistula`, some 25 hold `86, F, fistula`, for there are three women to four men.

    WHO HOLDS THE COMBINATION IS LEFT OUT WITH ALL THEIR ROWS, for a copied
    person's own visits differ in one fact as well: a hundred copies of one
    patient, seen with a catheter and with a fistula, stood beside themselves.

    ``rows`` is each row's combination and each column's part of it (as
    `_facts_counted`), ``entries`` the people and their combinations, one
    entry each. Four passes a column.
    """
    row_of = {digest: row for row, digest in enumerate(_words_listed(rows[0]))}
    holders = frozenset(unit for unit, digest in zip(entries[0], entries[1]) if digest in wanted)
    whole = {digest: 0 for digest in entries[1]}
    others = _by_others(entries, whole, wanted, holders)
    for at, part in enumerate(rows[1]):
        whole = {digest: whole[digest] ^ hash((at, part[row_of[digest]])) for digest in whole}
    found: "list[dict[int, float]]" = []
    for at, part in enumerate(rows[1]):
        fact = {digest: part[row_of[digest]] for digest in whole}
        with_it = _by_others(entries, fact, wanted, holders)
        but_it = _by_others(entries, {digest: whole[digest] ^ hash((at, fact[digest])) for digest in whole}, wanted, holders)
        neither = {digest: others[digest] - with_it[digest] - but_it[digest] for digest in wanted}
        found += [{digest: but_it[digest] * with_it[digest] / neither[digest] if neither[digest] > 0 else 0.0 for digest in wanted}]
    return found


def _all_but_one(
    twin: "tuple[bytes | bytearray | list[int], list[list[int]]]", theirs: "tuple[list[int], list[int]]",
    real: "tuple[bytes | bytearray | list[int], list[list[int]]]", mine: "tuple[list[int], list[int]]",
    kept: "dict[int, int]", wanted: "frozenset[int]",
) -> "dict[int, float]":
    """On how many of the twin's people each combination ``wanted`` would stand as far as those tell who hold every fact of it BUT ONE (`_told_by`), in the twin (``twin`` and ``theirs``: its rows and its people) and in the real table as it was read (``real`` and ``mine``; ``kept``: how many real people hold each).

    WHY. The product's own twin writes some facts more often than the real
    table, and their few real holders' combinations with them. MEASURED on an
    invented clinic of planned visits: 14 real children came at 20 months and
    141 of its own, so what six real ones held stood on 54, and nobody was
    copied. A COPY HAS NO SUCH PEOPLE BESIDE IT: sixty of one person's facts
    add no man to sixty women.

    A FACT TELLS ONLY AS FAR AS THE REAL TABLE JOINS IT WITH THE REST. Where
    two facts seldom meet, as the breast and an age of thirty months, those
    who hold one of them are many, and at their word one real child's facts
    on sixty of 20,000 passed. So what a fact tells of the twin counts for
    the part that the real holders are of what it tells of the real table,
    and never for more than itself. A combination may be rare by luck too: one
    child held one of which each of its facts told seven to fourteen, and a
    good twin wrote it for 56. Where even the least that any of its facts
    tells there is more than hold it, and chance leaves so few of so many,
    that number is taken for theirs; of the forty-five that a late month and
    the breast tell of, chance does not leave one.

    AND THE FACT THAT TELLS THE SECOND MOST IS READ: one person's facts with
    the gender drawn anew have such people beside them by the gender alone.
    """
    ours, others = _told_by(real, mine, wanted), _told_by(twin, theirs, wanted)
    found: "dict[int, float]" = {}
    for digest in wanted:
        here, there = [one[digest] for one in others], [one[digest] for one in ours]
        usual = float(kept[digest])
        if usual < min(there) <= _chance_count_at_most(usual + 1.0, MIXED_ONE_TAIL):
            usual = min(there)
        tells = sorted(told * min((usual + 1.0) / (first + 1.0), 1.0) for told, first in zip(here, there))
        found[digest] = tells[-2] if len(tells) > 1 else 0.0
    return found


def _mixed_freely(
    mine: "tuple[list[int], list[int]]", theirs: "list[int]", apart: "dict[int, float]", weights: "dict[int, float]",
    made: "dict[int, tuple[float, float, float, float]]", seed: int,
) -> "tuple[bool, str]":
    """C5's look at a twin whose rate of combinations is too high: whether so many are what its own mixing of the facts makes (plan P4-D749).

    WHY. A combination few real people hold can be one of common facts that
    seldom meet: an age of eight months beside a bottle, where feeding goes
    with the age. A twin that ties the two less writes it for many people, by
    its own common facts. MEASURED on two invented clinics of repeated visits:
    every honest twin was refused, 190 per 10,000 for 31 in a fresh half; the
    twin's own facts dealt apart give 200.

    HOW FREELY A TWIN MIXES IS READ, NOT SUPPOSED: by how often its people
    hold a combination that NO real person holds, between how often a real one
    holds one nobody else does (nothing mixed) and the rate of facts dealt
    apart (all mixed). NOTHING THAT WAS COPIED ADDS TO WHAT IS ALLOWED: a copy
    is a combination somebody holds, and no fact counts there for more than
    its share in the real table (`_dealt_apart`). Three
    things are then asked, the first two on the average of
    `COMBINATION_SPLITS` splits. (1) All together the twin's people hold such
    combinations no more often than a fresh half's and `MIXED_ALL_TIMES`
    times what so much mixing makes. (2) Those its facts, dealt apart, would
    make in fewer than one person are counted alone, against a fresh half's:
    no mixing makes them. (3) On NO ONE combination of
    1 to `RARE_HOLDERS_MOST` real people do more of the twin's stand than
    chance puts there with nobody copied (``made``, `_most_uncopied`). As long
    as it was only asked whether the twin mixes, one person in twenty mixed
    freely hid one real person's facts on thirty of 5,000 (outside reading
    H); as long as the twin's own shares were taken, one real person's facts
    on four in five of its people passed (outside reading I).

    A TWIN WRITES NO RARE AGE AND NO RARE WARD, so its people are more alike
    than the real ones and meet a real one more often by that alone. The fresh
    halves are therefore read here on the real people whose every fact the
    twin writes. MEASURED on an invented table of 2,000 patients: a twin that
    copied nobody met 1.6 times as often as a fresh half of them all. Its own
    people's likeness was the yardstick before, and each real person's facts
    copied onto four of its people made it wider.

    WHERE PEOPLE HAVE SEVERAL ROWS each of them also counts as often as the
    twin writes their facts (`_weighed`, `_met_as_weighed`; ``weights``, none
    elsewhere): copies of many people leave the share of each fact what it
    was. MEASURED on an invented table of 3,000 patients: the product's own
    twin, with more middle ages and usual wards, met 787 per 10,000 where 750
    were allowed; six such twins in ten were refused without it. Chance's part
    in what is allowed grows with it in the first question, where the twins of
    a clinic of planned visits needed it, and not in the second. In a table of
    one row a person no good twin did, and there the look stays the narrower
    one.

    WHAT IT CANNOT SEE is a copy that stays under those bounds: a few facts
    of few values on a few people are what chance gives as well.
    """
    ours, real_ones, dealt = _nobody_holds(mine, theirs, apart)
    of_one = math.fsum(_dealt_on_one(mine, apart, seed + split) for split in range(COMBINATION_SPLITS)) / COMBINATION_SPLITS
    mixed = _mixed_share(ours, real_ones, dealt)
    left_out = frozenset(digest for digest in apart if apart[digest] == 0.0)
    rates = [
        _allowed_rate(_combination_tally(mine, theirs, seed + split, frozenset(), left_out), False) for split in range(COMBINATION_SPLITS)
    ]
    twin, fresh, allowed = (math.fsum(rate[at] for rate in rates) / len(rates) for at in range(3))
    alike = _met_as_weighed(mine, weights, seed, frozenset())
    most = alike * allowed + max(MIXED_ALL_TIMES * mixed * (of_one - alike * fresh), 0.0)
    shared = frozenset(digest for digest in apart if apart[digest] * len(theirs) >= 1.0)
    few = [
        _allowed_rate(_combination_tally(mine, theirs, seed + split, shared, left_out), False) for split in range(COMBINATION_SPLITS)
    ]
    few_twin, few_fresh, few_allowed = (math.fsum(rate[at] for rate in few) / len(few) for at in range(3))
    few_allowed += (_met_as_weighed(mine, weights, seed, shared) - 1.0) * few_fresh
    above = _above_the_mixing(mine[1], theirs, made)
    return twin <= most and few_twin <= few_allowed and not above, (
        "Read once more, for a twin that mixes its people's facts more freely than the real table, or writes some of them more often, meets more "
        f"such combinations by that alone. Its people hold one that no real person holds at {_ten_thousandths(ours)} per 10,000 "
        f"(copies lower that), a real person one that nobody else holds at {_ten_thousandths(real_ones)}, facts dealt "
        f"apart at {_ten_thousandths(dealt)}: {round(1000 * mixed)} in 1,000 are mixed so. A fresh half meets one person's of the "
        f"other half at {_ten_thousandths(fresh)}, and {round(100 * alike) / 100} times as often once each of its people counts as often as the "
        "twin writes their facts. So the "
        f"twin's people may hold one of one person at up to {_ten_thousandths(most)}, and do at {_ten_thousandths(twin)}. Those "
        f"that facts dealt apart would make in fewer than one person: the twin's {_ten_thousandths(few_twin)}, a fresh half's "
        f"{_ten_thousandths(few_fresh)}, allowed up to {_ten_thousandths(few_allowed)}. Combinations of 1 to "
        f"{RARE_HOLDERS_MOST} real people on more of the twin's people than so much mixing, those who hold every fact but one, and chance give: {above}; none allowed."
    )


def _most_beside(few: int, share: float, tail: float) -> int:
    """On how many of a twin's people a combination that ``few`` real people hold may stand, both drawn from the same patients: of so many people together no more than ``few`` are then real ones with a chance above ``tail``, where ``share`` of all people are."""
    chances = [1.0] + [0.0] * few
    drawn = 0
    while math.fsum(chances) > tail:
        chances = [chances[at] * (1.0 - share) + (chances[at - 1] * share if at else 0.0) for at in range(few + 1)]
        drawn += 1
    return drawn - 1 - few


def _on_too_many(mine: "list[int]", theirs: "list[int]", made: "dict[int, tuple[float, float, float, float]]") -> "tuple[int, int]":
    """Of the combinations that 1 to `RARE_HOLDERS_MOST` real people hold (``mine``, one entry a person), how many stand on more of the twin's people (``theirs``) than a second sample of the same patients gives any of them (`_most_beside`, `MIXED_ONE_TAIL` over all of them) and, on the second look, than chance puts there with nobody copied (``made``, `_most_uncopied`; empty on the first); and the most people one stands on.

    WHERE MOST PEOPLE'S FACTS ARE THEIR OWN the rate of such combinations is
    high by chance, and one real person's on 200 of 3,000 moved it by less
    than its spread.
    """
    people: "dict[int, int]" = {}
    for digest in mine:
        _count_in(people, digest, 1)
    held: "dict[int, int]" = {}
    for digest in theirs:
        if digest in people and people[digest] <= RARE_HOLDERS_MOST:
            _count_in(held, digest, 1)
    if not held:
        return 0, 0
    few = sum(1 for digest in people if people[digest] <= RARE_HOLDERS_MOST)
    share = len(mine) / (len(mine) + len(theirs))
    most = [_most_beside(count, share, MIXED_ONE_TAIL / few) for count in range(1, RARE_HOLDERS_MOST + 1)]
    over = [
        held[digest] for digest in held if held[digest] > most[people[digest] - 1] and (
            digest not in made or held[digest] > _most_uncopied(made[digest], MIXED_ONE_TAIL / few))
    ]
    return len(over), max(over, default=0)


def _made_uncopied(
    mine: "list[int]", theirs: "list[int]", counted: "tuple[dict[int, int], list[list[int]], list[dict[int, int]]]",
    apart: "dict[int, float]", mixed: float,
) -> "dict[int, tuple[float, float, float, float]]":
    """What tells on how many of the twin's people (``theirs``) a combination stands with nobody copied, for each that they share with the real people (``mine``, one entry a person), in four numbers (`_most_uncopied`).

    As many as hold it among as many real people, and `MIXED_ONE_TIMES` times
    those that mixing a share ``mixed`` of its people's facts makes
    (``apart``, `_dealt_apart`). Where the reading of the ages gives it to
    more than `RARE_HOLDERS_MOST` real people: the share they are of those who
    hold its scarcest fact, taken of the twin's people who do, and as many
    mixed; and that share (``counted``, `_facts_counted`). And what those tell
    who hold every fact of it but one, 0 until they are asked
    (`_with_those_beside`).
    """
    kept, facts, written = counted
    shares, among = [0.0] * len(kept), [0] * len(kept)
    for column, other in zip(facts, written):
        ours: "dict[int, int]" = {}
        for fact, digest in zip(column, kept):
            _count_in(ours, fact, kept[digest])
        here = [kept[digest] / ours[fact] for fact, digest in zip(column, kept)]
        among = [other[fact] if now > most else held for fact, now, most, held in zip(column, here, shares, among)]
        shares = [max(now, most) for now, most in zip(here, shares)]
    found: "dict[int, tuple[float, float, float, float]]" = {}
    shared = frozenset(theirs)
    for digest, share, held in zip(kept, shares, among):
        if digest in shared:
            mixing = MIXED_ONE_TIMES * mixed * apart[digest] * len(theirs)
            expected = kept[digest] * len(theirs) / len(mine) + mixing
            found[digest] = (expected, share * held + mixing, share, 0.0) if kept[digest] > RARE_HOLDERS_MOST else (expected, expected, 0.0, 0.0)
    return found


def _most_uncopied(made: "tuple[float, float, float, float]", tail: float) -> int:
    """The most of the twin's people that chance (``tail``) puts on a combination with nobody copied, by the four numbers of `_made_uncopied`: where as many are expected as real people hold it, or, where that is more, as those beside it tell.

    WHERE A RARE COMBINATION IS READ AS ONE OF MANY REAL PEOPLE
    (`_as_the_twin_writes`) those of the twin's who hold it are some of the
    people it writes that age for, and their number spreads less than a count
    of its own. MEASURED on an invented clinic of 1,200 patients: sixty copies
    of one of the youngest gave the twin's youngest the copied age, and the
    youngest real people were read as of that age, 35 of them with the other
    facts. As a count of its own 66 were allowed, and the copies passed; as a
    part of the sixty 47 are.
    """
    expected, given, share, told = made
    narrower = given + (_chance_count_at_most(given, tail) - given) * math.sqrt(1.0 - share)
    return max(min(_chance_count_at_most(expected, tail), int(narrower) + 1), _chance_count_at_most(told, tail))


def _crowded_at_their_place(real_side: _Side, twin_side: _Side) -> "tuple[int, int]":
    """`_on_too_many` asked, on the first look, of the real people with every number that the twin writes nowhere read at its place (`_as_the_twin_writes`): nothing where it writes them all.

    WHY. A twin writes one age for its few youngest people, and nobody real
    need be exactly that old with a real patient's ward and insurer. MEASURED
    on an invented table of 2,000 patients: one of the youngest ones' facts
    beside that age on sixty of the twin's passed in 31 of 36 twins, for as
    written they are nobody's. The walks keep what this needs, two words a
    row where one column holds numbers.
    """
    if len(real_side.behind) != len(twin_side.behind) or not any(
            digest not in written for behind, written in zip(real_side.behind, twin_side.behind) for digest in behind):
        return 0, 0
    parts = [[_words_listed(part) for part in side.numbered] for side in (real_side, twin_side)]
    read = (_as_the_twin_writes((parts[0], real_side.behind), (parts[1], twin_side.behind), (real_side.unit, twin_side.unit))[0], parts[1])
    people: "list[list[int]]" = []
    for side, numbered in zip((real_side, twin_side), read):
        folded = _words_listed(side.unnumbered) if side.unnumbered else [0] * side.rows
        for part in numbered:
            folded = _fold_in(folded, part)
        people += [_once_a_person(side.unit, folded)[1]]
    return _on_too_many(people[0], people[1], {})


def _with_those_beside(
    made: "dict[int, tuple[float, float, float, float]]",
    twin: "tuple[bytes | bytearray | list[int], list[list[int]]]", theirs: "tuple[list[int], list[int]]",
    real: "tuple[bytes | bytearray | list[int], list[list[int]]]", mine: "tuple[list[int], list[int]]",
) -> "dict[int, tuple[float, float, float, float]]":
    """The numbers of `_made_uncopied` (``made``) with the last filled in for each combination that stands on more of the twin's people than is allowed without it: `BESIDE_TIMES` times as many as those tell who hold every fact of it but one (`_all_but_one`, with its ``twin``, ``theirs``, ``real`` and ``mine``)."""
    held: "dict[int, int]" = {}
    for digest in theirs[1]:
        if digest in made:
            _count_in(held, digest, 1)
    wanted = frozenset(digest for digest in held if held[digest] > _most_uncopied(made[digest], MIXED_ONE_TAIL))
    if not wanted:
        return made
    kept: "dict[int, int]" = {}
    for digest in mine[1]:
        if digest in wanted:
            _count_in(kept, digest, 1)
    beside = _all_but_one(twin, theirs, real, mine, kept, wanted)
    return {digest: (*made[digest][:3], BESIDE_TIMES * beside[digest]) if digest in wanted else made[digest] for digest in made}


def _above_the_mixing(mine: "list[int]", theirs: "list[int]", made: "dict[int, tuple[float, float, float, float]]") -> int:
    """How many of the combinations that 1 to `RARE_HOLDERS_MOST` real people hold (``mine``, one entry a person) stand on more of the twin's people (``theirs``) than chance (`MIXED_ONE_TAIL`) puts there with nobody copied (``made``, `_most_uncopied`)."""
    held: "dict[int, int]" = {}
    for digest in theirs:
        _count_in(held, digest, 1)
    people: "dict[int, int]" = {}
    for digest in mine:
        if digest in made:
            _count_in(people, digest, 1)
    return sum(1 for digest in people if people[digest] <= RARE_HOLDERS_MOST and held[digest] > 1 and held[digest] > _most_uncopied(made[digest], MIXED_ONE_TAIL))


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


def _check_combinations(
    real_side: _Side,
    real: _Real,
    twin_side: _Side,
    seed: int = DEFAULT_SEED,
    parts: "tuple[tuple[list[list[int]], list[dict[int, float]]], tuple[list[list[int]], list[dict[int, float]]]] | None" = None,
) -> Check:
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
    any other every label is, as before. Not those that come and go on the
    rows of the same person (`_comes_and_goes`, plan P4-D778).

    A SECOND COUNT, where people have several rows, reads every fact of a
    person at once (`_whole_facts`).

    A SECOND LOOK where people have several rows and the one split fails the
    twin: two people alike meet in several combinations at once or in none,
    so one split may meet nobody by luck. The twin's rate, the fresh one and
    the allowance are then each the average over `COMBINATION_SPLITS` splits
    of the people, as C2's are.

    NO ONE COMBINATION that few real people hold may stand on many of the
    twin's (`_on_too_many`): asked beside the rate, which one person's facts
    on a few of the twin's people hardly move, of the real people as written
    and with the ages at their place (`_crowded_at_their_place`), and once
    more in the second look below.

    A TWIN THAT MIXES THE FACTS MORE FREELY, leaves the rare ones out, writes
    the ages of a few people together or some facts more often is looked at
    once more, where ``parts`` holds each column's part of the real rows'
    combinations and of the twin's (`_mixed_freely`, `_as_the_twin_writes`,
    `_all_but_one`): `run_checks` reads them only where the twin is refused
    without them.
    """
    aside = sum(1 for column in real.plan.columns if not column.fact)
    passing = sum(1 for column in real.plan.columns if column.passing)
    if real_side.combined == 0:
        said = "No label, age, place or few-valued number column was read."
        if aside:
            said = (f"None of the {aside} column(s) of few values says anything of the person: each goes with what its "
                    "row is about, as a test's name and unit do, or comes and goes on the rows of the same person.")
        return Check("C5", "rare combination", False, True, (said,))
    repeated = real.people < real_side.rows
    # ...asked first, for what it holds is gone before the rest is read; the second look asks it once more, against its own bounds.
    at_place = _crowded_at_their_place(real_side, twin_side) if parts is None else (0, 0)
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
        passed = twin <= allowed
        lines = (
            *lines,
            f"One split may meet nobody by luck, so the real table is split in two by person {COMBINATION_SPLITS} ways: on "
            f"average the twin's {_ten_thousandths(twin)} per 10,000 against a fresh half's {_ten_thousandths(fresh)}; allowed "
            f"up to {_ten_thousandths(allowed)}.",
        )
    crowded, most = max(_on_too_many(mine[1], theirs[1], {}), at_place)
    if parts is not None:
        # ...the real people's combinations as the twin writes them; where too many stand on one it is asked of those the real table writes as well.
        real_ones = mine[1]
        as_written, known = _as_the_twin_writes(parts[0], parts[1], (real_side.unit, twin_side.unit))
        folded = [0] * real_side.rows
        for part in as_written:
            folded = _fold_in(folded, part)
        folded = _words_listed(_held_words(folded))
        mine = _once_a_person(real_side.unit, folded) if repeated else (real_side.unit, folded)
        counted = _facts_counted((folded, as_written), (twin_side.combination, parts[1][0]), (mine[1], theirs[1]))
        apart = _dealt_apart(counted, (mine[1], theirs[1]))
        made = _made_uncopied(mine[1], theirs[1], counted, apart, _mixed_share(*_nobody_holds(mine, theirs[1], apart)))
        if known:
            made = _with_those_beside(made, (twin_side.combination, parts[1][0]), theirs, (folded, as_written), mine)
        if not passed:
            passed, said = _mixed_freely(mine, theirs[1], apart, _weighed(counted) if repeated else {}, made, seed)
            lines = (*lines, said)
        crowded, most = max(_on_too_many(people, theirs[1], made) for people in (real_ones, mine[1]))
    if crowded:
        passed = False
        lines = (
            *lines,
            f"{crowded} combination(s) of 1 to {RARE_HOLDERS_MOST} real people stand on more of the twin's people than a second "
            f"sample of the same patients gives any (up to {most} people); none allowed.",
        )
    if repeated and real_side.fined:
        one, said = _whole_facts(real_side, twin_side)
        passed = passed and one
        lines = (*lines, said)
    left = f" ({aside} more say nothing of the person and are not read)" if aside else ""
    if passing:
        left = f" ({aside} more are not read: {aside - passing} say nothing of the person, {passing} come and go on the rows of the same person)"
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


@dataclasses.dataclass(frozen=True)
class _Files:
    """The two files of a run and how they are read (`_read`), for a look that needs them once more."""

    real: str
    twin: str
    first_row: str
    sheet: str
    workbook_cells: int
    sheet_number: int


def _read_anew(files: _Files, ours: bool) -> reading.Table:
    """The real table of a run (``ours``), or its twin, read once more."""
    if ours:
        return _read(files.real, files.first_row, files.sheet, files.workbook_cells, files.sheet_number)
    return _read(files.twin, reading.FIRST_ROW_NAMES, files.sheet, files.workbook_cells)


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


# The role a description gives a column of record numbers (`contract.ROLE_IDENTIFIER`).
_HELD_ROLE = "identifier"


def _blocks_described(description: str, names: "list[str]") -> "tuple[dict[str, dict[str, object]], dict[str, object]] | None":
    """What the table's description says of each column, by its name, and the whole of it; None where no description of this table is there: none given, one that cannot be read, or one that does not name each of its columns (``names``)."""
    described = _own_file(description) if description else None
    columns = described["columns"] if described is not None and "columns" in described else None
    blocks: "dict[str, dict[str, object]]" = {}
    for block in columns if isinstance(columns, list) else []:
        if isinstance(block, dict) and "name" in block and "role" in block:
            blocks[f"{block['name']}"] = block
    return None if described is None or any(name not in blocks for name in names) else (blocks, described)


def _held_as_numbers(description: str, names: "list[str]") -> "frozenset[str] | None":
    """The columns the table's description holds as record numbers, whatever the person answered of them (plan P4-D759); None where no description of this table is there (`_blocks_described`)."""
    described = _blocks_described(description, names)
    return None if described is None else frozenset(name for name in names if described[0][name]["role"] == _HELD_ROLE)


@dataclasses.dataclass(frozen=True)
class Answered:
    """What a questions file says of a table's columns: those that name no person (``released``), of them the ones that hold codes (``coded``) and the ones that hold measurements (``measured``), those that number a person or a record (``identifiers``), those that hold dates (``dated``), and every one it answers (``said``)."""

    released: "frozenset[str]" = frozenset()
    coded: "frozenset[str]" = frozenset()
    measured: "frozenset[str]" = frozenset()
    identifiers: "frozenset[str]" = frozenset()
    said: "frozenset[str]" = frozenset()
    dated: "frozenset[str]" = frozenset()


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
        released | held, frozenset(answers.date_columns) - held,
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


def answered_otherwise(questions: str, columns: "tuple[str, ...]", answer: str = asking.ANSWER_IDENTIFIER) -> "tuple[str, ...]":
    """Those of ``columns`` about which the questions file holds an answer that ``answer``, typed as `--identifier` or `--code`, is refused against (plan P4-D760).

    The command that the check teaches has to work as it is typed: a column
    answered `keep` in an earlier run is not made an identifier by the
    option alone (`asking.typed_against_answered`: nothing is written then),
    so the person changes the answer first. Guarantees: reads that file at
    most, writes nothing, raises nothing; returns names out of ``columns``,
    in their order, and () where the file is not there or cannot be read.
    """
    typed = tuple((name, answer) for name in columns)
    against = asking.typed_against_answered(_own_file(questions), typed)
    said = {name for name, _typed, _given in against}
    return tuple(name for name in columns if name in said)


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


def persons_answered(questions: str, description: str, table_name: str) -> "tuple[str, ...]":
    """Every person column the twin of a table was built with (`person_answered`: the same two files, trusted the same way): those its description's settings name and the answer to who each row is about; () where neither says (plan P4-D763). Returns column NAMES; reads two files at most, writes and raises nothing."""
    document = _own_file(questions)
    if document is None or "table" not in document or document["table"] != table_name:
        return ()
    described = _own_file(description)
    settings = described["settings"] if described is not None and "settings" in described else None
    persons = settings["person_columns"] if isinstance(settings, dict) and "person_columns" in settings else None
    found = [f"{name}" for name in persons if isinstance(name, str) and name] if isinstance(persons, list) else []
    answer, column = asking.rows_per_person_answer(document)
    if answer and column and column not in found:
        found += [f"{column}"]
    return tuple(found)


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
    persons: "tuple[str, ...]" = (),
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
    built_with: "tuple[str, ...]" = (),
) -> Outcome:
    """The five checks of a twin against its real table.

    ``person`` names the person column (else the first column named as a
    key or a person whose keys repeat is read as one); ``persons``, where
    it holds more than one column, are all those the twin was built with,
    and the one that joins the most rows is taken (`_widest_person`, plan
    P4-D763), rows that share a number of any of the patient's columns being
    one person (`_join_people`, plan P4-D767); ``built_with``, the same
    columns where ``person`` was typed and stands; ``identifiers``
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
    absent = _words_for_nothing(real_table, (person, *persons, *built_with), description)
    if plan is None and len(persons) > 1:
        person = _widest_person(real_table, persons, absent) or person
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
        if names or answered.released or answered.dated:
            found = _person_place(real_table, person, None)
            columns = [
                dataclasses.replace(column, released=column.name in answered.released and column.name not in typed,
                                    coded=column.name in answered.coded and column.name not in typed,
                                    measured=column.name in answered.measured and column.name not in typed,
                                    dated=column.name in answered.dated and column.name not in typed)
                for column in plan_from_roles(real_table.column_names, names).columns
            ]
            if found >= 0:
                columns[found] = ColumnPlan(columns[found].name, KIND_IDENTIFIER)
            plan = Plan(tuple(columns), found, "answered")
    if plan is not None and len(plan.columns) != len(real_table.column_names):
        raise errors.ProfileError("The plan given does not name every column of the real table, one for one.")
    if small_tables_refused and real_table.n_rows < parsing.TABLE_ROW_FLOOR:
        raise _under_the_floor()
    printed = _numbers_printed(twin_path, tuple(real_table.column_names))
    described = _held_as_numbers(description, real_table.column_names)
    written = _written_described(description, real_table.column_names, absent)
    real_side, real = _walk_real(real_table, plan, person, seed, printed, described, persons or built_with, absent, as_written=written)
    if real.runs or real.places:
        real.drawn = _drawn_from_the_record(twin_path, tuple(real_table.column_names))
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
    if twin.by_day:
        by_day, drawn = frozenset(twin.by_day), real.drawn
        real_table = _read(real_path, first_row, sheet, workbook_cells, sheet_number)
        real_side, real = _walk_real(real_table, plan, person, seed, printed, described, persons or built_with, absent, by_day, written)
        del real_table
        real.drawn = drawn
        twin_side, twin = _walk_twin(twin_table, real, chosen)
    del twin_table
    doubted = _in_doubt(real, twin, settled)
    unanswered: "tuple[str, ...]" = ()
    remarked: "tuple[str, ...]" = ()
    if doubted or twin.elsewhere or twin.told or twin.contacts or twin.remarks or twin.beside or twin.marked:
        real_table = _read(real_path, first_row, sheet, workbook_cells, sheet_number)
        unanswered, remarked = _look_again(real_table, real, real_side.unit, doubted)
        _leave_common_out(real_table, real, twin, real_side.unit)
        _leave_held_out(real_table, real, twin, real_side.unit)
        _remarks_by_chance(real_table, real, twin, real_side.unit)
        _pairs_of_few(real_table, real, twin, real_side.unit)
        sought = _marked_of_few(real_table, real, twin, real_side.unit)
        del real_table
        if sought:
            _count_marked(_read(twin_path, reading.FIRST_ROW_NAMES, sheet, workbook_cells), real, twin, sought)
    counted = {name for name, equal in twin.identifiers + twin.details + twin.elements if equal}
    persons = tuple(
        column.name for column in real.plan.columns
        if column.released and column.kind == KIND_IDENTIFIER and column.name in counted
    )
    patients = _check_patients(real_side, real, twin_side, seed)
    if real.sets_doubted:
        real_table = _read(real_path, first_row, sheet, workbook_cells, sheet_number)
        real.courses = _courses(
            real_side.unit,
            [_read_cells(real.plan.columns[at], reading.column_values(real_table, at), False).values
             for at in range(len(real.plan.columns)) if real.plan.columns[at].kind == KIND_DATE],
            set(_patients(real_side, real_side.date_digest, real_side.date_present)),
        )
        del real_table
        patients = _check_patients(real_side, real, twin_side, seed)
    rows = _check_rows(real_side, real, twin_side)
    distances = _check_distances(real_side, real, twin_side, twin, chosen, seed)
    files = _Files(real_path, twin_path, first_row, sheet, workbook_cells, sheet_number)
    combinations = _facts_met(real_side, real, twin_side, seed, files)
    numbers, labels = _codes_otherwise(real_side, twin)
    planned = real.plan.columns
    placed_in = ([at for at, column in enumerate(planned) if column.kind in (KIND_NUMBER, KIND_DATE)],
                 [at for at, column in enumerate(planned) if column.kind == KIND_LABEL])
    without = frozenset(
        [placed_in[0][at] for at in numbers] + [placed_in[1][at] for at in labels]
        + [at for at in twin.otherwise if planned[at].kind == KIND_TEXT]
    )
    facts = [at for at in twin.otherwise if planned[at].part]
    if without or facts:
        # ...ONCE MORE WITHOUT THE COLUMNS THE TWIN LEAVES EMPTY OR WRITES OTHERWISE (`_written_otherwise`), both tables read anew.
        real.plan = dataclasses.replace(real.plan, columns=tuple(
            dataclasses.replace(column, part=column.part and at not in facts) for at, column in enumerate(planned)
        ))
        for side, ours in ((real_side, True), (twin_side, False)):
            _folded_again(side, _read_anew(files, ours), real, without, len(facts) > 0, ours)
        if facts:
            combinations = _once_more(combinations, _facts_met(real_side, real, twin_side, seed, files), len(facts))
        if without:
            rows = _once_more(rows, _check_rows(real_side, real, twin_side, without), len(without))
        if numbers or labels:
            real_side.numbers = [codes for at, codes in enumerate(real_side.numbers) if at not in numbers]
            real_side.labels = [codes for at, codes in enumerate(real_side.labels) if at not in labels]
            twin.numbers = [codes for at, codes in enumerate(twin.numbers) if at not in numbers]
            twin.labels = [codes for at, codes in enumerate(twin.labels) if at not in labels]
            distances = _once_more(distances, _check_distances(real_side, real, twin_side, twin, chosen, seed), len(numbers) + len(labels))
    checks = (rows, distances, patients, _check_identifiers(real, twin, printed is not None), combinations)
    person_column = real_names[real.plan.person] if real.plan.person >= 0 else ""
    kinds = tuple(column.kind for column in real.plan.columns)
    placed = _places_refused(real, twin, 0)
    return Outcome(
        checks, real_side.rows, twin_side.rows, real.people, twin.people, person_column, kinds, seed,
        tuple(real.things), unanswered, persons, _noted(real, twin), remarked,
        placed, tuple(name for name in _places_refused(real, twin, 1) if name not in placed),
        _rows_apart(real_side.unit, twin_side.unit),
    )


def _facts_met(real_side: _Side, real: _Real, twin_side: _Side, seed: int, files: _Files) -> Check:
    """C5 (`_check_combinations`); where it refuses, asked again with each column of both tables (``files``) by itself, for the look at a twin that mixes its people's facts more freely than the real table does."""
    found = _check_combinations(real_side, real, twin_side, seed)
    if found.passed:
        return found
    ours = _combination_parts(_read_anew(files, True), real, True)
    return _check_combinations(real_side, real, twin_side, seed, (ours, _combination_parts(_read_anew(files, False), real, False)))


def _rows_apart(real: "list[int]", twin: "list[int]") -> "tuple[int, int, int]":
    """How far the twin's people are from the real ones in their numbers of rows (each row's person given): of a hundred people at least how many would have to gain or lose rows -- the largest difference between the two shares of people with at most so many rows -- and the number of rows half of the people have at most, real and twin.

    WHY (plan P4-D772, part 7). A twin of 2,100 patients of ten visits came out with patients of 17, 8 and 7, every check passed, and nothing on the screen said so. A fixed function of the two; raises nothing. No I/O."""
    sizes: "list[list[int]]" = []
    for units in (real, twin):
        rows: "dict[int, int]" = {}
        for unit in units:
            _count_in(rows, unit, 1)
        sizes += [sorted(rows[unit] for unit in rows)]
    if not sizes[0] or not sizes[1]:
        return 0, 0, 0
    most = 0.0
    passed = [0, 0]
    for size in sorted({*sizes[0], *sizes[1]}):
        for at in (0, 1):
            while passed[at] < len(sizes[at]) and sizes[at][passed[at]] <= size:
                passed[at] += 1
        most = max(most, abs(passed[0] / len(sizes[0]) - passed[1] / len(sizes[1])))
    return int(100.0 * most), sizes[0][(len(sizes[0]) - 1) // 2], sizes[1][(len(sizes[1]) - 1) // 2]


def rows_said(outcome: Outcome) -> str:
    """The sentence on the twin's rows a person, where they are far from the real table's (`ROWS_APART_SAID`); '' where they are not. It is no verdict: the checks ask whether the twin gives a person away. A fixed function of the outcome; counts, never a value. No I/O."""
    share, real, twin = outcome.rows_apart
    if share < ROWS_APART_SAID:
        return ""
    return (
        f"Rows a person: half of the real people have {real} row(s) or fewer, half of the twin's {twin}, and at least {share} of 100 "
        "people of the twin would have to gain or lose rows to be as the real ones are. No check refuses a twin for that, but a "
        "count of visits a person, or a model with several rows a person, comes out differently on this one. Look at the answers "
        "that say which column is the patient's number and which a stay's, and make the twin again; if this line comes back, tell "
        "the project."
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
        *([rows_said(outcome)] if rows_said(outcome) else []),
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
