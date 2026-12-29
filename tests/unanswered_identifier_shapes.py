"""Long tables carrying a Safe Harbor identifier on each patient's rows (plan P4-D401).

Shared by `tests/test_privacy_unanswered_identifiers.py` (600 rows) and
`tools/measurements/kpi_unanswered_identifiers.py` (600 and 20,000 rows,
ledger K-S3-64), so the gate and the ledger measure the same tables the
same way.

EACH TABLE is several rows per patient: 44 patients, their rows drawn with
weights 1 to 25, and one column holding the patient's identifier of one
kind beside a test name and a value. Nothing is answered, so `synthtwin
profile` runs as a script does -- told so explicitly, whatever terminal
the measurement is started from -- asks its questions in the questions
file, and goes on.

THE SHAPES (`HELD`), each put a question offering `identifier` and so
held back until it is answered: record, health plan, account and
beneficiary numbers in every layout the first reviews of lane HX
measured (letters and figures, six to fourteen figures, dashed, padded,
grouped with commas or spaces), telephone numbers in six layouts,
social security numbers, e-mail addresses, a numeric patient key beside
missing cells, five-figure ZIP codes, device identifiers, a study
subject code of five figures, and a register of record numbers with one
short number among them; and, after the second repair's reviews, numeric
patient keys route four of the person rule reaches (drawn from one to
three million, across a power of ten, beside `0`, nines, `-99`, `-1` on
40 % of rows or `UNKNOWN`, exported as `100001.0`, of varying width, or
grouped by points) and registers route three reaches (an extension after
a telephone number, a spaced social security number, an internet or web
address, sixteen figures in four groups, an e-mail address after a name
or beside one `not given`). `BESIDE`: three tables of 150 patients whose
record number is DECLARED a person column, carrying an e-mail address, a
beneficiary identifier or a telephone number beside it. `COUNTED` (lane
HX2, plan P4-D406): a health plan or account number beside a declared
person column, and a patient's name, a street address or a full birth
date beside a patient key whose person question is open -- held by the
count in people. `STATED`: a name, a street address and a full birth date
on a long table with no subject column, which no question flags and no
count in people reaches (plan P4-D406 item (a)). `PUBLISHING_NOTHING`
(lane LM1, plan P4-D475): codes written like numbers in exponent form,
read as magnitudes, which publish counts alone: nothing real published
or written, no question needed.

WHAT IS COUNTED (`count_real`, a pure function the gate also tests on
cases made for it). In the description, its summary, the questions file and
the screen: each real value written whole anywhere -- or its figures
written as a number, without separators or leading zeros -- and each
FRAGMENT of one: a run of five or more letters and figures out of a real
value, or the text every real value opens with -- and a value's longest
run of five figures or more written as a number. A value of figures
alone counts only with no figure or point against it, so a decimal of
another column is not one. In the twin's column:
cells holding a real value, or its figures, anywhere inside them, and the
fragments found inside its cells.
"""

from __future__ import annotations

import contextlib
import csv
import dataclasses
import io
import json
import pathlib
import random
import re
import time

from synthtwin import cli, parsing

import fixtures
import kpi_rules
import persons_counted

PATIENTS = 44
PATIENTS_BESIDE = 150
SEED = 20261016

_FIRST = ("James", "Maria", "Robert", "Linda", "Michael", "Patricia", "David",
          "Jennifer", "William", "Elizabeth", "Joseph", "Susan", "Thomas",
          "Jessica", "Charles", "Sarah", "Daniel", "Karen")
_LAST = ("Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
         "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
         "Wilson", "Anderson", "Taylor", "Moore")
_STREETS = ("Maple St", "Oak Ave", "Pine Rd", "Cedar Ln", "Elm St",
            "Washington Blvd", "Lake Dr")
_BENEFICIARY_LETTERS = "ACDEFGHJKMNPQRTUVWXY"


def _beneficiary(draw: random.Random) -> str:
    written = ""
    for place in "9AX9AX9AA99":
        if place == "9":
            written += f"{draw.randint(1 if not written else 0, 9)}"
        elif place == "A" or draw.random() < 0.5:
            written += _BENEFICIARY_LETTERS[draw.randrange(len(_BENEFICIARY_LETTERS))]
        else:
            written += f"{draw.randint(0, 9)}"
    return written


def _patient_more(kind: str, place: int, draw: random.Random) -> str:
    """The shapes the verify and the tripwire of lane HX's repair measured.

    Drawn apart from `_patient`, so every shape there keeps its table.
    """
    area = f"{draw.randint(201, 989)}"
    exchange = f"{draw.randint(200, 999)}"
    line = f"{draw.randint(0, 9999):04d}"
    if kind == "randkey":
        return f"{draw.randint(1, 3000000)}"
    if kind == "mixw":
        return f"{9900 + 13 * place}"
    if kind in ("zerokey", "nines"):
        return f"{100000 + 211 * place}"
    if kind in ("key_m99", "key_m1_40", "key_word"):
        return f"{100000 + place}"
    if kind == "key_point0":
        return f"{100000 + place}.0"
    if kind == "varkey":
        return f"{draw.randint(1000, 99999999)}"
    if kind == "dotted9":
        return f"{123456789 + 1013 * place:,}".replace(",", ".")
    if kind == "phone_ext":
        return f"{area}-{exchange}-{line} x{draw.randint(10, 99)}"
    if kind == "ssn_space":
        return (f"{draw.randint(100, 899):03d} {draw.randint(10, 99):02d} "
                f"{draw.randint(1000, 9999):04d}")
    if kind == "ip":
        return f"10.{draw.randint(0, 255)}.{draw.randint(0, 255)}.{draw.randint(1, 254)}"
    if kind == "url":
        # A host that is no word (release 36's landing): with `example` the fragment search read the summary's
        # "the shortest true example" as a piece of every real address, a sentence of the product and no value.
        return f"https://portal.qzvhost.org/p/{draw.randint(10000, 99999)}"
    if kind == "card16":
        return " ".join(f"{draw.randint(1000, 9999)}" for _group in range(4))
    if kind == "email_angle":
        return f"Pat {place} <pat{place}.x{draw.randint(1, 99)}@mailhost.org>"
    if kind == "email_one_bad":
        return f"user{place}.x{draw.randint(1, 99)}@mailhost.org"
    if kind == "record2":
        return f"ACC{30000000 + 11 * place:08d}"
    if kind == "expcode":
        # A CODE WRITTEN LIKE A NUMBER IN EXPONENT FORM (skeptic 1 of lane
        # LM1, item 1; LANE LM1 RULINGS 2 (1) and 5 (2)): one figure, `E`,
        # four figures, read as a number past a double's range, nine codes
        # an exponent (`PUBLISHING_NOTHING`).
        return f"{1 + place % 9}E{309 + place // 9:04d}"
    return f"XKH{draw.randint(100000000, 999999999)}"


def _patient(kind: str, place: int, draw: random.Random) -> str:
    base = _base(kind)
    if base in MORE:
        return _patient_more(base, place, draw)
    first = _FIRST[draw.randrange(len(_FIRST))]
    last = _LAST[draw.randrange(len(_LAST))]
    area = f"{draw.randint(201, 989)}"
    exchange = f"{draw.randint(200, 999)}"
    line = f"{draw.randint(0, 9999):04d}"
    grouped = f"{123456789 + 1013 * place:,}"
    shapes = {
        "record": f"REC{10000000 + 7 * place:08d}",
        "plan": f"XKH{draw.randint(100000000, 999999999)}",
        "email": f"{first.lower()}.{last.lower()}{draw.randint(1, 99)}@mailhost.org",
        "email_upper": f"{first.upper()}.{last.upper()}{draw.randint(1, 99)}@MAILHOST.ORG",
        "account": f"{draw.randint(1000000000, 9999999999)}",
        "phone": f"{area}-{exchange}-{line}",
        "phone_space": f"{area} {exchange} {line}",
        "phone_plus": f"+1-{area}-{exchange}-{line}",
        "phone_dot": f"{area}.{exchange}.{line}",
        "phone_paren": f"({area}) {exchange}-{line}",
        "phone10": f"{area}{exchange}{line}",
        "ssn": f"{draw.randint(100, 899):03d}-{draw.randint(10, 99):02d}-{draw.randint(1000, 9999):04d}",
        "ssn9": f"{draw.randint(100, 899):03d}{draw.randint(10, 99):02d}{draw.randint(1000, 9999):04d}",
        "subject": f"P{place + 1:05d}",
        "beneficiary": _beneficiary(draw),
        "rec6": f"REC{draw.randint(100000, 999999)}",
        "letter6": f"E{draw.randint(100000, 999999)}",
        "account_dash": f"AC-{draw.randint(1000, 9999)}-{draw.randint(1000, 9999)}",
        "dash9": f"{draw.randint(100, 999)}-{draw.randint(100, 999)}-{draw.randint(100, 999)}",
        "plain6": f"{draw.randint(100000, 999999)}",
        "plain7": f"{draw.randint(1000000, 9999999)}",
        "npi": f"1{draw.randint(0, 999999999):09d}",
        "padded": f"{1000000 + place:09d}",
        "grouped": grouped,
        "spaced": grouped.replace(",", " "),
        "durable": f"{100000 + place}",
        "zip": f"0{2100 + 7 * place:04d}",
        "udi": f"0088483803{5600 + 13 * place:04d}",
        "mixed": f"REC{10000000 + 7 * place:08d}",
        "name": f"{first} {last}",
        "address": f"{draw.randint(10, 9899)} {_STREETS[draw.randrange(len(_STREETS))]}",
        "dob": f"{draw.randint(1930, 2005)}-{draw.randint(1, 12):02d}-{draw.randint(1, 28):02d}",
    }
    return shapes[_base(kind)]


# The shapes `_patient_more` writes (lane HX's second repair).
MORE = ("randkey", "mixw", "zerokey", "nines", "key_m99", "key_m1_40",
        "key_word", "key_point0", "varkey", "dotted9", "phone_ext",
        "ssn_space", "ip", "url", "card16", "email_angle", "email_one_bad",
        "record2", "plan2", "expcode")

HELD = ("record", "plan", "email", "email_upper", "account", "phone",
        "phone_space", "phone_plus", "phone_dot", "phone_paren", "phone10",
        "ssn", "ssn9", "subject", "beneficiary", "rec6", "letter6",
        "account_dash", "dash9", "plain6", "plain7", "npi", "padded",
        "grouped", "spaced", "durable", "zip", "udi", "mixed",
        "randkey", "mixw", "zerokey", "nines", "key_m99", "key_m1_40",
        "key_word", "key_point0", "varkey", "dotted9", "phone_ext",
        "ssn_space", "ip", "url", "card16", "email_angle", "email_one_bad")
# READ AS A ROLE THAT PUBLISHES NOTHING (lane LM1, plan P4-D475; LANE LM1
# RULINGS 5 (2)): codes written like numbers in exponent form, `4E0815`,
# past a double's range, so read as magnitudes, whose block publishes
# counts alone and whose twin writes made-up figure strings. No question
# holds them and none needs to: nothing real is published or written.
# The exponent census the lane built and withdrew published the four
# figures after the `E` of every code, and its twin wrote 19,990 of
# 20,000 cells as real codes (skeptic 1 of lane LM1, item 1, at 20,000
# rows); this shape is the regression case that keeps such a key out of
# the class of roles that publish nothing, counted as `HELD` is.
PUBLISHING_NOTHING = ("expcode",)
BESIDE = ("email_beside", "beneficiary_beside", "phone_beside")
# COUNTED IN PEOPLE (lane HX2, plan P4-D406): values no question flags,
# on a long table with a subject column -- a health plan or account
# number beside a DECLARED person column, and a name, a street address or
# a full birth date beside a patient key whose person question is OPEN
# (`_open`: 44 patients, nothing declared; `_ten`: ten patients, fewer than
# the floor's number of keys, lane HX2's first repair). Every value is held
# by one patient, so none is published and the twin writes none.
#
# ...and beside a patient key ANOTHER identity question holds (`_keyzero`,
# lane HX2's skeptic, round 2, item 1): 150 patients keyed by a number of
# seven figures padded with zeros (`0001013`), which the codes-or-
# measurements question is put to and not the person question -- a full
# birth date beside it, and a name beside it written without its zeros on
# about half the rows.
#
# ...and VISIT DATES beside that key with nothing attached to it (`visit_
# keyzero`, lane HX2's combined verify, item 1): five visit dates a patient,
# on lab rows only, so no column names the key's people and only the literal
# rule -- every held key that repeats is a subject -- counts the dates in
# them.
COUNTED = ("plan2_beside", "record2_beside", "name_open", "address_open",
           "dob_open", "name_ten", "dob_ten", "dob_keyzero", "name_keyzero",
           "visit_keyzero")
# The visit dates each patient of a `visit_` table holds.
VISITS_A_PATIENT = 5
# The patients of a `_ten` table.
PATIENTS_TEN = 10
# REGISTER LISTS (lane HX4, plan P4-D424): one to three record numbers a
# cell, separated by `;`, drawn from `LIST_KEYS` of them, on each of the
# 44 patients' rows -- six figures, six figures padded to seven, and `R`
# and six figures (the three forms lane ZR-a's second repair measured), and
# the six-figure form beside a DECLARED person column of 150 patients (lane
# HX2). The real values are the record numbers, not the cells.
#
# ...and the shapes lane HX4's repair 1 closed, each of which published
# record numbers on 6c566d3c: lists whose mark is drawn from `;`, `,` and
# `|` cell by cell (`reglistmix6`, `reglistmixR`: 40 of 40 at 20,000 rows,
# skeptic 1's item 1); ONE list cell among single record numbers
# (`reglistonce6`, `reglistonceR`: 40 of 40, item 2); a `;` closing each
# list cell (`reglisttrail6`: 1 of 40 at 600 rows, item 3); and
# comma-grouped keys separated by spaces (`reglistgrouped`, nine figures;
# Codex's item 1 measured `123,001` on 12 rows).
#
# ...and the shapes lane HX4's repair 2 closed, each of which published 40
# of 40 record numbers at 600 and 20,000 rows on 5cd84df6, every twin cell
# a real one (item 1 of its verify): ONE record number a cell closed by
# `;` (`reglistone6`), in square brackets with `R` (`reglistoneR`) and in
# quotes (`reglistquoted6`); and a record number and a word in every
# cell, `185380;pending` (`reglistword6`, item 2: 33 of 40 at 600 rows).
LISTED = ("reglist6", "reglist7", "reglistR", "reglist6_beside",
          "reglistmix6", "reglistmixR", "reglistonce6", "reglistonceR",
          "reglisttrail6", "reglistgrouped", "reglistone6", "reglistoneR",
          "reglistquoted6", "reglistword6")
# The register lists of one record number a cell (lane HX4's repair 2).
LISTED_ONE = ("reglistone6", "reglistoneR", "reglistquoted6", "reglistword6")
LIST_KEYS = 40
# ONE VALUE A ROW, OR IN SEQUENCE (lane HX5, plan P4-D436): a reference
# column of whole numbers, alone or after letters, standing on fewer than
# two rows a value, which no route of the person rule reaches (each asks
# from two rows a value) and the width question reaches only at one width
# of plain figures. Lane E0c's strict twin scan measured the first on
# ccebc947: `RPT` and six figures counting up, one a row, read as an
# affixed number and asked nothing -- its percentile ladder published, the
# twin writing the sequence again (598 of 600 real references, 19,998 of
# 20,000). `refseq` is that shape; `refrand` its references drawn at random;
# `refacc` `ACC` and six figures on about four rows in three (letters and
# five figures or more); `seqcross` plain figures counting up across a
# power of ten (99,701 up), so no width question is put; `seqdup` that run
# with its first number on the last row too (a run in sequence, not all
# different); `randall` plain figures of six and seven, drawn at random,
# one a row; and `seqm1` the plain run beside `-1` on about one row in
# fifty. Lane HX5's repair 1 (skeptic 1, items 2 to 4) adds the shapes that
# escaped its first head: `refspecimen`, eight letters before the figures;
# `refyear`, a pathology accession with its year (`S24-50001` up);
# `refsuffix`, a mark and a letter after the figures (`300001-A` up);
# `seqnines`, the plain run beside `-9999` on about one row in fifty; and
# `seqdecimal` and `refstray`, the plain run and `refseq` with one stray
# cell (`99708.5`, `RPT300008A`). Its repair 2 (the verify of repair 1,
# item 1) adds `seqneg`, a run of negative whole numbers (`-300001`
# down); `seqplus`, a run after a plus sign (`+300001` up); and `refdot`,
# a point and a letter after the figures (`300001.A` up).
# Every value is its own patient-free record, so the real values are
# every cell's but the placeholders'.
ONE_A_ROW = ("refseq", "refrand", "refacc", "seqcross", "seqdup", "randall", "seqm1",
             "refspecimen", "refyear", "refsuffix", "seqnines", "seqdecimal", "refstray",
             "seqneg", "seqplus", "refdot")
# What `seqm1` writes for a row with no reference, and on what share
# (`seqnines` writes `-9999` on the same share).
ONE_A_ROW_PLACEHOLDER = ("-1", 0.02)
ONE_A_ROW_NINES = "-9999"
# The STATED shapes: a name, a street address and a full birth date on a
# long table with NO subject column -- the value is the only thing that
# says who the rows are, nothing is declared and no person question is
# put -- so there are no people to count in (plan P4-D406, item (a)).
STATED = ("name", "address", "dob")
# ...of which lane SH2 (plan P4-D434) holds two while their Safe Harbor
# question is open: a column named `address`, a place smaller than a
# state, and birth dates some of which show an age of 90 or more.
STATED_HELD_BY_SH2 = ("address", "dob")

# THE HELD SHAPES WHOSE TWIN FAILS ITS OWN VALIDATION, each a stated limit
# of the generator. Lane HB (plan P4-D442) took out `-1` for nobody
# (`durable`, `key_m1_40`), a key written `100001.0` (`key_point0`) and a
# telephone layout opening `+` (`phone_plus`, filled since the walk takes
# a proven `+` before a telephone number's figures as the source's): each
# validates at exit 0 at 600 and 20,000 rows.
#
# AT LANE HB'S MERGE WITH BATCH 4m (2026-11-02), what batch 4m listed and
# lane HB did not reach stays: `reglistonce6` (lane HX4's repair 1): 599
# cells of one six-figure key beside ONE list cell publish
# `all_whole_numbers` false beside a figures count absorbed to every cell
# (plan P4-D298), and the twin's search writes whole numbers alone, naming
# the fact in the twin's report; the same generator limit as `-1`'s was,
# owner lane HB2 (plan P4-D424). And `reglistgrouped`, read at 600 rows as
# free text, which publishes no value and is held by nothing: its twin
# misses `free_text.shape_forms` at exit 3 on the tree before lane HX4 too
# (measured on 4682d6ad), the forms lane FM's limit STATE names. Both read
# exit 3 at 600 rows on the merged code (wave6/HB/close). `seqm1` (lane
# HX5) stays until K-S3-64's driver reads it at exit 0 at 20,000 rows. And
# `reglistmixR` (lane HX4's lists, marks `;`, `,` and `|` cell by cell):
# on batch 4m alone its twin validated at 20,000 rows with 4 cells carrying
# a real key's figures; on the merged code it carries none, by
# construction, and misses its own validation there (exit 3), lane HB's
# stated limit (q): a list cell marked `;` or `|` has no layout (P4-D442),
# owner lane HB2. At 600 rows it validates.
VALIDATION_LIMITS: "tuple[str, ...]" = ("reglistonce6", "reglistgrouped", "seqm1", "reglistmixR")

# What each key shape writes for an unknown patient, and on what share
# of its rows (`write_table`).
PLACEHOLDERS = {"durable": ("-1", 0.02), "zerokey": ("0", 0.03),
                "nines": ("999999999", 0.03), "key_m99": ("-99", 0.02),
                "key_m1_40": ("-1", 0.40), "key_word": ("UNKNOWN", 0.02)}

# The one short number among a register of record numbers (`mixed`).
SHORT_AMONG_LONG = "P00017"
# The key a numeric patient key writes for an unknown patient (`durable`).
UNKNOWN_KEY = "-1"


# THE ONE LIST CASE OF CHANCE, CONFINED IN THE KPI (the orchestrator's
# BATCH 4l OWES 11 (b), and Codex's review of batch 4l, its first Medium,
# BATCH 4m OWES 1): K-S3-64's driver counts the twin cells and fragments of
# exactly this shape at exactly this size under keys of their own, bounded
# by the measured count, and every other shape and size under the keys
# bounded at 0, so a real key printed by another held shape is never paid
# for by this case's allowance; a register list's members equal to a real
# record number, as written or by the merged key, count at every shape and
# size under keys bounded at 0. Lifted to (0, 0) at lane HB's merge (its
# item (12); AT HB'S MERGE).
LIST_CHANCE: "dict[tuple[str, int], tuple[int, int]]" = {}
# The four counts every held shape adds to K-S3-64's totals.
HELD_KEYS = ("description_values", "description_fragments", "twin_cells", "twin_fragments")


def tally_held(totals: "dict[str, int]", kind: str, rows: int, seen: "dict[str, object]") -> None:
    """One held shape's counts added to K-S3-64's ``totals``, the one list case of chance apart.

    The case `LIST_CHANCE` names, at 20,000 rows and no other size, adds
    its twin cells and fragments to `list_chance_twin_cells` and
    `list_chance_twin_fragments`; every other shape and size adds them to
    `twin_cells` and `twin_fragments`. A register list (`LISTED`) adds its
    members equal to a real record number as written
    (`twin_members_equal`) and by the merged key (`twin_members_merging`)
    at every shape and size, read from `run`'s counts, which every list
    shape carries. Raises KeyError where a count is missing.
    """
    for key in ("description_values", "description_fragments"):
        totals[key] = totals.get(key, 0) + int(seen[key])  # type: ignore[call-overload]
    apart = rows == 20000 and (kind, rows) in LIST_CHANCE
    for key in ("twin_cells", "twin_fragments"):
        named = f"list_chance_{key}" if apart else key
        totals[named] = totals.get(named, 0) + int(seen[key])  # type: ignore[call-overload]
    if _base(kind) in LISTED:
        for key in ("twin_members_equal", "twin_members_merging"):
            totals[key] = totals.get(key, 0) + int(seen[key])  # type: ignore[call-overload]


def _base(kind: str) -> str:
    """The shape a kind writes: `plan2_beside`, `name_open` and `name_ten` write `plan2` and `name`."""
    for ending in ("_beside", "_open", "_ten", "_keyzero"):
        if kind.endswith(ending):
            return kind[: -len(ending)]
    return kind


def _beside(kind: str) -> bool:
    """Whether the table carries a patient key beside the shape's column."""
    return (kind.endswith("_beside") or kind.endswith("_open") or kind.endswith("_ten")
            or kind.endswith("_keyzero"))


def _list_key(kind: str, draw: random.Random) -> str:
    """One record number of a register list (`LISTED`)."""
    base = _base(kind)
    if base == "reglist7":
        # Six figures padded to seven. Lane ZR-a's probe padded one to
        # 99,999 to seven figures, a room of 100,000 spellings where a
        # made-up record number meets a real one by chance (plan P4-D424).
        return f"0{draw.randint(100000, 999999)}"
    if base in ("reglistR", "reglistmixR", "reglistonceR", "reglistoneR"):
        return f"R{draw.randint(100000, 999999)}"
    if base == "reglistgrouped":
        # Nine figures grouped by commas: Codex measured six (`123,001`),
        # whose room of 900,000 spellings lets a made-up key equal a real
        # one by chance (7 twin cells at 20,000 rows, plan P4-D424); the
        # gate holds Codex's own six-figure cells apart.
        return f"{draw.randint(100000000, 999999999):,}"
    return f"{draw.randint(100000, 999999)}"


def _list_cell(kind: str, keys: "list[str]", row: int, draw: random.Random) -> "list[str]":
    """One row's record numbers of a register list, and the cell they are written in.

    Returned as the record numbers followed by the cell.
    """
    base = _base(kind)
    many = draw.randint(1, 3)
    if base in ("reglistonce6", "reglistonceR"):
        many = 2 if row == 0 else 1
    if base in LISTED_ONE:
        many = 1
    listed = draw.sample(keys, many)
    mark = ";"
    if base in ("reglistmix6", "reglistmixR"):
        mark = (";", ",", "|")[draw.randrange(3)]
    elif base == "reglistgrouped":
        mark = " "
    cell = mark.join(listed)
    if base == "reglisttrail6" and many > 1:
        cell = cell + mark
    if base == "reglistone6":
        cell = cell + mark
    elif base == "reglistoneR":
        cell = f"[{cell}]"
    elif base == "reglistquoted6":
        cell = f"'{cell}'"
    elif base == "reglistword6":
        cell = cell + mark + "pending"
    return listed + [cell]


def _cell(value: str) -> str:
    """A CSV cell, quoted where it holds the delimiter."""
    return f'"{value}"' if "," in value else value


def _one_a_row(kind: str, rows: int, draw: random.Random) -> "list[str]":
    """The column of a `ONE_A_ROW` table, a cell a row (lane HX5, plan P4-D436)."""
    if kind == "refseq":
        return [f"RPT{300001 + row}" for row in range(rows)]
    if kind == "refrand":
        return [f"RPT{value}" for value in draw.sample(range(100000, 1000000), rows)]
    if kind == "seqdup":
        cells = [f"{99701 + row}" for row in range(rows)]
        cells[rows - 1] = cells[0]
        return cells
    if kind == "refacc":
        people = draw.sample(range(100000, 1000000), (rows * 3) // 4)
        return [f"ACC{people[draw.randrange(len(people))]}" for _row in range(rows)]
    if kind == "seqcross":
        return [f"{99701 + row}" for row in range(rows)]
    if kind == "randall":
        return [f"{value}" for value in draw.sample(range(100000, 10000000), rows)]
    if kind == "refspecimen":
        return [f"SPECIMEN{300001 + row}" for row in range(rows)]
    if kind == "refyear":
        # From 50001, so no count the description publishes about the
        # held column at 20,000 rows (its rows, 20000; its lines, 20001)
        # equals one by coincidence, as from 10001 two do.
        return [f"S24-{50001 + row}" for row in range(rows)]
    if kind == "refsuffix":
        return [f"{300001 + row}-A" for row in range(rows)]
    if kind == "seqneg":
        return [f"-{300001 + row}" for row in range(rows)]
    if kind == "seqplus":
        return [f"+{300001 + row}" for row in range(rows)]
    if kind == "refdot":
        return [f"{300001 + row}.A" for row in range(rows)]
    if kind == "seqdecimal":
        cells = [f"{99701 + row}" for row in range(rows)]
        cells[7] = "99708.5"
        return cells
    if kind == "refstray":
        cells = [f"RPT{300001 + row}" for row in range(rows)]
        cells[7] = "RPT300008A"
        return cells
    unknown, share = ONE_A_ROW_PLACEHOLDER
    if kind == "seqnines":
        unknown = ONE_A_ROW_NINES
    return [unknown if draw.random() < share else f"{99701 + row}" for row in range(rows)]


# A kind renamed after its table was first drawn keeps the seed it was
# drawn from, by number: its first name's length.
_KEPT_LENGTHS = {"home_add_line": 10}


def _kind_length(kind: str) -> int:
    """The length a kind's seed counts: its first name's, where it was renamed."""
    return _KEPT_LENGTHS.get(kind, len(kind))


def write_table(folder: pathlib.Path, kind: str, rows: int) -> "tuple[pathlib.Path, list[str]]":
    """The table, written as a CSV file; its path and its different identifiers."""
    draw = random.Random(SEED + _kind_length(kind))
    if kind in ONE_A_ROW:
        column = _one_a_row(kind, rows, draw)
        lines = [f"{kind},test,value"]
        for cell in column:
            test = ("Sodium", "Potassium", "Glucose")[draw.randrange(3)]
            lines += [f"{cell},{test},{draw.uniform(3, 150):.1f}"]
        path = folder / f"{kind}_long.csv"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        return path, sorted({cell for cell in column
                             if cell not in (ONE_A_ROW_PLACEHOLDER[0], ONE_A_ROW_NINES)})
    beside = _beside(kind)
    patients = (PATIENTS_BESIDE if kind.endswith("_beside") or kind.endswith("_keyzero")
                else PATIENTS)
    if kind.endswith("_ten"):
        patients = PATIENTS_TEN
    people: "list[str]" = []
    visits: "list[list[str]]" = []
    keys: "list[str]" = []
    if _base(kind) in LISTED:
        while len(keys) < LIST_KEYS:
            one = _list_key(kind, draw)
            if one not in keys:
                keys += [one]
    for place in range(patients):
        if _base(kind) == "visit":
            visits += [[f"{draw.randint(2023, 2024)}-{draw.randint(1, 12):02d}-"
                        f"{draw.randint(1, 28):02d}" for _visit in range(VISITS_A_PATIENT)]]
            people += [f"{place}"]
            continue
        if keys:
            # A register list's cells are drawn row by row, below.
            people += [f"{place}"]
            continue
        one = _patient(kind, place, draw)
        while one in people:
            one = _patient(kind, place, draw)
        people += [one]
    weights = [1.0 + (place % 9) * 3 for place in range(patients)]
    lines = [f"patient,{kind},test,value" if beside else f"{kind},test,value"]
    seen: "dict[str, bool]" = {}
    for row in range(rows):
        place = draw.choices(range(patients), weights)[0]
        who = people[place]
        if visits:
            who = visits[place][draw.randrange(VISITS_A_PATIENT)]
        if keys:
            listed = _list_cell(kind, keys, row, draw)
            who = listed[-1]
            for one in listed[:-1]:
                seen[one] = True
        if kind == "mixed" and row == 0:
            who = SHORT_AMONG_LONG
        if kind == "email_one_bad" and row == 0:
            who = "not given"
        elif kind in PLACEHOLDERS and draw.random() < PLACEHOLDERS[kind][1]:
            who = PLACEHOLDERS[kind][0]
        elif not keys:
            seen[who] = True
        test = ("Sodium", "Potassium", "Glucose")[draw.randrange(3)]
        value = f"{draw.uniform(3, 150):.1f}"
        key = f"REC{20000000 + 7 * place:08d}"
        if kind.endswith("_keyzero"):
            key = f"{1000 + 13 * place:07d}"
            if kind == "name_keyzero" and draw.random() < 0.5:
                key = key.lstrip("0")
        if beside:
            lines += [f"{key},{_cell(who)},{test},{value}"]
        else:
            lines += [f"{_cell(who)},{test},{value}"]
    path = folder / f"{kind}_long.csv"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    if kind == "key_point0":
        # `100001.0` is the key `100001`, and found as that.
        return path, sorted(value[: -len(".0")] for value in seen)
    return path, sorted(seen)


def _runs(value: str) -> "list[str]":
    """Each run of five or more letters and figures in a value."""
    found: "list[str]" = []
    run = ""
    for character in value + " ":
        if character.isascii() and character.isalnum():
            run = run + character
            continue
        if len(run) >= 5:
            found += [run]
        run = ""
    return found


def _opening(values: "list[str]") -> str:
    """The letters every value opens with, two or more of them, or nothing."""
    shared = ""
    first = values[0]
    for place, character in enumerate(first):
        if not character.isalpha() or any(
            len(one) <= place or one[place] != character for one in values
        ):
            break
        shared = shared + character
    return shared if len(shared) >= 2 else ""


_SEPARATORS = " ,.-()+"


def _as_number(value: str) -> str:
    """A value of figures and separators written as a number, or nothing.

    `02100` is printed `2100`, `123,456,789` is printed `123456789`: the
    figures alone without leading zeros, of a value of five figures or
    more.
    """
    figures = ""
    for character in value:
        if "0" <= character <= "9":
            figures += character
        elif character not in _SEPARATORS:
            return ""
    if len(figures) < 5:
        return ""
    return figures.lstrip("0")


def _longest_figures(value: str) -> str:
    """A value's longest run of figures, leading zeros off, where five figures or more."""
    longest = ""
    run = ""
    for character in value + " ":
        if "0" <= character <= "9":
            run = run + character
            continue
        if len(run.lstrip("0")) > len(longest):
            longest = run.lstrip("0")
        run = ""
    return longest if len(longest) >= 5 else ""


def _found_in(needle: str, text: str) -> bool:
    """Whether a value's text, or its figures as a number, stands anywhere in a text.

    AND THE FIGURES OF A VALUE WRITTEN BESIDE LETTERS (lane HX's
    tripwire, item 5): `ACC30000484` read as an affixed number is printed
    `"mode": 30000484.0`, so its longest run of five figures or more is
    looked for as a whole number too -- with no figure or point before
    it, so a decimal of another column does not count.
    """
    if needle.isascii() and needle.isdigit():
        # A value of figures alone stands with no figure or point against
        # it: `9991` inside a decimal of another column, `82.34100000000001`,
        # is no key published.
        if re.search(f"(?<![0-9.]){needle}(?![0-9])", text) is not None:
            return True
    elif needle in text:
        return True
    number = _as_number(needle)
    if number:
        return re.search(f"(?<![0-9.]){number}(?![0-9])", text) is not None
    figures = _longest_figures(needle)
    if not figures:
        return False
    return re.search(f"(?<![0-9.]){figures}(?![0-9])", text) is not None


def _opening_in(opening: str, text: str) -> bool:
    """Whether the shared opening stands in a text with no letter against it.

    `REC` in `REC10000007` or in a published prefix `"REC"`, never inside
    a word of the page such as `RECORD` or `HELD BACK`.
    """
    return re.search(f"(?<![A-Za-z]){re.escape(opening)}(?![A-Za-z])", text) is not None


# THE PAIRWISE SEARCH IS QUADRATIC (lane HX5, plan P4-D436): a column of a
# value a row holds as many real values as rows, and every real value was
# searched for in every twin cell -- 20,000 by 20,000 regular expressions,
# about three and a half hours a table, and 26 of a 600-row run's 28
# seconds. At 20,000 cells or real values, or past this many pairs, the
# same counts are read by a counter LINEAR IN THE DATA (`_count_real_
# linear`, the orchestrator's rule of 2026-10-26): the real values and
# their fragments in two lookups, and each text and each different twin
# cell scanned once, through its own runs of figures and its own pieces
# of the lengths the lookups hold. The gate holds it equal to the
# pairwise search on every shape of this file.
_PAIRWISE_AT_MOST = 50_000
_LINEAR_FROM_ROWS = 20000


def _figure_runs(text: str) -> "set[str]":
    """The runs of figures a figures-only needle can stand as in `_found_in`.

    `(?<![0-9.])N(?![0-9])` with N figures alone holds exactly where N is a
    whole run of figures with no point before it.
    """
    found: "set[str]" = set()
    run = ""
    before = ""
    for character in text + " ":
        if "0" <= character <= "9":
            run = run + character
            continue
        if run and before != ".":
            found.add(run)
        run = ""
        before = character
    return found


def _keys_of(needle: str) -> "tuple[bool, set[str]]":
    """Whether `_found_in` searches the needle as text, and the figure runs it stands as."""
    keys: "set[str]" = set()
    as_text = not (needle.isascii() and needle.isdigit())
    if not as_text:
        keys.add(needle)
    number = _as_number(needle)
    if number:
        keys.add(number)
    else:
        figures = _longest_figures(needle)
        if figures:
            keys.add(figures)
    return as_text, keys


def _count_real_linear(
    real: "list[str]", texts: "list[str]", cells: "list[str]"
) -> "dict[str, int]":
    """`count_real`'s counts, each text and each different twin cell read once."""
    fragments: "dict[str, bool]" = {}
    for value in real:
        for run_of in _runs(value):
            fragments[run_of] = True
    opening = _opening(real) if real else ""
    # Each needle -- a real value ("real") or a fragment ("fragment") --
    # under the text `_found_in` looks for and under the runs of figures
    # it stands as.
    by_text: "dict[str, list[tuple[str, str]]]" = {}
    by_key: "dict[str, list[tuple[str, str]]]" = {}
    for group, needles in (("real", real), ("fragment", list(fragments))):
        for needle in needles:
            as_text, keys = _keys_of(needle)
            if as_text:
                listed = by_text.setdefault(needle, [])
                listed += [(group, needle)]
            for key in keys:
                listed = by_key.setdefault(key, [])
                listed += [(group, needle)]
    sizes = sorted({len(needle) for needle in by_text})

    def needles_in(text: str) -> "set[tuple[str, str]]":
        hits: "set[tuple[str, str]]" = set()
        for key in _figure_runs(text):
            hits.update(by_key.get(key, ()))
        for size in sizes:
            for start in range(len(text) - size + 1):
                found = by_text.get(text[start:start + size])
                if found:
                    hits.update(found)
        return hits

    published: "set[tuple[str, str]]" = set()
    for text in texts:
        published |= needles_in(text)
    whole = len([1 for group, _needle in published if group == "real"])
    in_texts = len([1 for group, _needle in published if group == "fragment"])
    if opening and any(_opening_in(opening, text) for text in texts):
        in_texts += 1
    twin_cells = 0
    twin_fragments: "dict[str, bool]" = {}
    holds_real: "dict[str, bool]" = {}
    for cell in cells:
        if cell not in holds_real:
            hits = needles_in(cell)
            holds_real[cell] = any(group == "real" for group, _needle in hits)
            for group, needle in hits:
                if group == "fragment":
                    twin_fragments[needle] = True
            if opening and _opening_in(opening, cell):
                twin_fragments[opening] = True
        if holds_real[cell]:
            twin_cells += 1
    return {
        "description_values": whole,
        "description_fragments": in_texts,
        "twin_cells": twin_cells,
        "twin_fragments": len(twin_fragments),
    }


# THE PRIVATE REPORT'S LINE (lane ST, plan P4-D458; on every shipped run
# since plan P4-D464) names a file in the installation's data folder, whose
# name holds twelve figures of a digest of the table's name: no value of the
# table, and never a shared byte. The screen is scanned without it.
_PRIVATE_REPORT_LINE = "The private report, for you alone"
# ...AND THE INSIDE RECORD'S LINE (`inside.describe`, printed by every
# profile at the table floor since the record shipped, plan P4-D495 on;
# `The private model of your table` on a twin's screen) names the record's
# file in the same folder, whose name holds twelve figures of a digest, and
# its size in bytes: no value of the table either. Read as published, it was
# K-S3-64's whole reading of `description_values` and 25 of its 27
# `description_fragments` on release 40h's shipped route (lane HIPAAFIX-2):
# a size of six figures equal to one of `refrand`'s 20,000 real references
# in every run, a run of figures of the digest equal to an age past 90 of
# one to three age shapes (`ages999x20`, `age_126`, `ages4ph`, `age_padded07`;
# the digest moving with the run's own folder: 2, 3 and 4 values in all in
# three runs), and a name and a size differing from the top-coded control's
# on every age shape at the table floor.
_RECORD_LINES = ("The inside record (stays on this computer)",
                 "The private model of your table (it stays on this computer)")
# ...READ BY ITS OWN FORM ALONE (Codex's review of release 40i, item 7): a line opening with one of those words, then
# the record's path in quotes and its size in bytes, as `inside.describe` writes them; only the path and the size are
# left out, so the rest of the line is read, and a line holding those words anywhere else (a column named so) is read
# whole.
_RECORD_LINE_FORM = re.compile(
    r"^(\s*(?:" + "|".join(re.escape(said) for said in _RECORD_LINES) + r"): )(?:'[^'\n]*'|\"[^\"\n]*\"), [0-9]+ bytes"
)


def _shared_screen(text: str) -> str:
    """The screen as a shared text: every line but the private report's, and the inside record's line with its path and
    size left out (`_RECORD_LINE_FORM`)."""
    return "\n".join(_RECORD_LINE_FORM.sub(r"\1<the inside record> bytes", line) for line in text.split("\n")
                     if _PRIVATE_REPORT_LINE not in line)


def count_real(
    real: "list[str]", texts: "list[str]", cells: "list[str]", linear: "bool | None" = None
) -> "dict[str, int]":
    """What of the real values the published texts and the twin's cells carry.

    ``texts``: the description, its summary, the questions file and the
    screen; ``cells``: the twin's column. Every comparison is by
    substring, so a value wrapped in other characters is still found.
    ``linear`` reads the same counts by the counter linear in the data
    (`_count_real_linear`): by default at 20,000 cells or real values or
    more, or where the pairs pass `_PAIRWISE_AT_MOST`.
    """
    if linear is None:
        linear = (
            max(len(real), len(cells)) >= _LINEAR_FROM_ROWS
            or len(real) * max(len(cells), len(texts)) > _PAIRWISE_AT_MOST
        )
    if linear:
        return _count_real_linear(real, texts, cells)
    fragments: "dict[str, bool]" = {}
    for value in real:
        for run_of in _runs(value):
            fragments[run_of] = True
    opening = _opening(real) if real else ""
    whole = [value for value in real if any(_found_in(value, text) for text in texts)]
    in_texts = [one for one in fragments if any(_found_in(one, text) for text in texts)]
    if opening and any(_opening_in(opening, text) for text in texts):
        in_texts += [opening]
    twin_cells = 0
    twin_fragments: "dict[str, bool]" = {}
    seen_cells: "dict[str, bool]" = {}
    for cell in cells:
        if any(_found_in(value, cell) for value in real):
            twin_cells += 1
        if cell in seen_cells:
            continue
        seen_cells[cell] = True
        for one in fragments:
            if _found_in(one, cell):
                twin_fragments[one] = True
        if opening and _opening_in(opening, cell):
            twin_fragments[opening] = True
    return {
        "description_values": len(whole),
        "description_fragments": len(in_texts),
        "twin_cells": twin_cells,
        "twin_fragments": len(twin_fragments),
    }


@contextlib.contextmanager
def nobody_at_the_keyboard():
    """A scripted run, whatever terminal the measurement was started from.

    Redirecting Python's output leaves the process's own handles on the
    terminal, so `cli._there_is_somebody_to_ask` would still see a
    person and wait for one (Codex's review of lane HX, item 5); the
    measurement says who is there instead.
    """
    asked = cli._there_is_somebody_to_ask
    cli._there_is_somebody_to_ask = lambda: False
    try:
        yield
    finally:
        cli._there_is_somebody_to_ask = asked


def _csv_column(path: pathlib.Path, place: int, delimiter: str = ",") -> "list[str]":
    with open(path, encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle, delimiter=delimiter))
    return [row[place] for row in rows[1:]]


def without_the_folder(text: str, folder: pathlib.Path) -> str:
    """A text a run wrote or printed, with the run's own folder written out of it (batch 4t's last code round, item 2).

    The screen names the files it writes by their paths, and a path is the words the person typed, no value of
    the table: the whole suite of the fix round ran in a folder named after its head, `suite-50203b85`, and the
    figures `50203` of the real value `S24-50203` of `refyear` stood in it with no figure against them, so the
    held column was counted as publishing one value (the orchestrator's LANE I4t RULINGS 2 (2)). Each spelling
    of the folder a run may print, as given and resolved, the longer first, is written `<folder>`; nothing else
    of the text moves.
    """
    for spelled in sorted({f"{folder}", f"{folder.resolve()}"}, key=len, reverse=True):
        text = text.replace(spelled, "<folder>")
    return text


def run(folder: pathlib.Path, kind: str, rows: int) -> "dict[str, object]":
    """Profile the table unanswered, generate seed 0, and count what is real."""
    table, real = write_table(folder, kind, rows)
    beside = _beside(kind)
    declared = ["--identifier", "patient"] if kind.endswith("_beside") else []
    screen = io.StringIO()
    # THE PRODUCT'S OWN TIME, apart from the counting (the orchestrator's
    # rule of 2026-10-26, point 5): profile, generate and validate, then
    # the count of what is real.
    started = time.perf_counter()
    with nobody_at_the_keyboard():
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
            profiled = cli.main(["profile", f"{table}", "--out-dir", f"{folder}",
                                 "--replace"] + declared, small_tables_refused=False)
        described = folder / f"{kind}_long-profile.json"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            generated = cli.main(["generate", f"{described}", "--out-dir", f"{folder}",
                                  "--seed", "0", "--replace"])
            # ...and the twin is judged against its own description (lane
            # HX's tripwire, item 4: a held census the twin cannot meet).
            validated = cli.main(["validate", f"{described}", "--twin",
                                  f"{folder / (kind + '_long-twin.csv')}",
                                  "--out-dir", f"{folder}", "--replace"])
    product_seconds = time.perf_counter() - started
    texts = {
        name: (folder / name).read_text(encoding="utf-8")
        for name in (f"{kind}_long-profile.json", f"{kind}_long-profile.txt",
                     f"{kind}_long-questions.json")
    }
    document = json.loads(texts[f"{kind}_long-profile.json"])
    block = [one for one in document["columns"] if one["name"] == kind][0]
    questions = json.loads(texts[f"{kind}_long-questions.json"])
    asked = [entry for entry in questions["asked"] if entry["column"] == kind]
    cells = _csv_column(folder / f"{kind}_long-twin.csv", 1 if beside else 0)
    written = cells
    real_written = set(real)
    # A COLUMN OF DATES DESCRIBED AT A GRAIN OR HELD WITH VALID DATES (plan
    # P4-D417): its published points are the STARTS of buckets the floor's
    # number of people hold, and its twin's cells are draws inside them or
    # inside the method's fixed span, never values of the table (method
    # G7.13). A real date that is itself a bucket's start stands in the
    # description as that bucket, and a twin's date equal to a real one by
    # chance is no value written as itself: both are counted apart.
    grain = block.get("time_grain")
    drawn = 0
    starts: "list[str]" = []
    if isinstance(grain, dict):
        named = persons_counted.bucket_names(grain)
        at_the_grain = persons_counted.at_the_grain(real, block)
        starts = [
            value for value, start in zip(real, at_the_grain)
            if (value == start and grain["rung"] != "held") or value in named
        ]
        counted_cells = count_real(real, [], cells)
        drawn = counted_cells["twin_cells"]
        cells = []
    counted = count_real(
        [value for value in real if value not in starts],
        [without_the_folder(text, folder) for text in [*texts.values(), _shared_screen(screen.getvalue())]],
        cells,
    )
    seen: "dict[str, object]" = {
        "profile_exit": profiled,
        "generate_exit": generated,
        "validate_exit": validated,
        "different": len(real),
        "role": block["role"],
        "evidence": block["detection_evidence"],
        "forced_identifiers": document["settings"]["forced_identifiers"],
        "person_columns": document["settings"]["person_columns"],
        # ...each question's own answers: `not sure`, which every question keeping its column held offers after
        # them since lane FIXD1 (the owner's ruling of 2026-12-14), is left out, as the zoo's reader leaves it out.
        "asked": [[c["answer"] for c in entry["answers_you_can_give"] if c["answer"] != "not sure"] for entry in asked],
        "read_as_now": [entry["read_as_now"] for entry in asked],
        "screen": screen.getvalue(),
        "twin_sample": sorted(set(written))[:3],
        "twin_cells_drawn": drawn,
        "bucket_starts_published": len(starts),
        # ...and the twin cells EQUAL to a real value as written (lane HX5,
        # plan P4-D436), beside `twin_cells`' search for its figures inside.
        "twin_cells_equal": len([cell for cell in written if cell in real_written]),
    }
    if _base(kind) in LISTED:
        # ...and a register list's MEMBERS (the orchestrator's BATCH 4l
        # OWES 11 (a), 2026-10-29): the twin cells holding a member equal to
        # a real record number as written, or whose merged key (the form
        # the product counts a person by, `parsing.merged_key`) is a real
        # one's, each cell split at its marks with a comma read both ways.
        merged_real = {parsing.merged_key(value) for value in real}
        members_equal = 0
        members_merging = 0
        for cell in written:
            members = {*re.split(r"[;|\s\[\]']+", cell), *re.split(r"[;|,\s\[\]']+", cell)} - {""}
            members_equal += int(any(member in real_written for member in members))
            members_merging += int(any(parsing.merged_key(member) in merged_real for member in members))
        seen["twin_members_equal"] = members_equal
        seen["twin_members_merging"] = members_merging
    seen.update(counted)
    seen["product_seconds"] = round(product_seconds, 1)
    seen["counting_seconds"] = round(time.perf_counter() - started - product_seconds, 1)
    return seen


# THE SAFE HARBOR NUMBER SHAPES (lane SH, plan P4-D427), each a column of
# ZIP codes or ages beside a row key `pid` (unique but in `age_person`),
# nobody answering.
#
# ZIP CODES (`ZIPS`), counted by `count_real` as every held shape is:
# - ZR-b's verify 2, item 1 (`zip5word*`): 70 ZIP codes drawn with weights
#   1/(k+1)^1.1, with a leading zero (`02100`...) or without (`52240`...),
#   beside `UNKNOWN` once or `HOMELESS` three times. Measured on b85200be
#   at 600 rows: read as a count, 38 or 39 real ZIPs printed; 44 at 20,000.
# - the orchestrator's LANE SH addenda 1 (1) and (3), 3 (1), 4 and 5, and
#   skeptic 1 of lane SH, items 4 and 8, each measured LIVE at 20,000 rows
#   on b85200be or 28e5d2f5: every role (`zip_binary`, `zip_constant`,
#   `zip4_binary`, `zip4_constant`), ZIPs that lost their leading zero
#   beside five-figure ones (`zip_mixed`), placeholders of any share
#   (`zip_pad_minus99`, `zip_mixed_minus99`, `zip4_minus9999`,
#   `zip4_999999`), the unknown-ZIP code 99999 (`zip4_99999`,
#   `zip4_99999x11`), words of any share in a label role
#   (`zip_pad_unknown`, `zip_pad_unknown35`, `zip_mixed_unknown`,
#   `zip4_99999_unknown`), ZIP+4 cells (`zip_plus4`), and Codex's
#   plus-signed ZIPs (`zip_plus_sign`).
# - the orchestrator's LANE SH ADDENDUM 6 (the hold follows the offer):
#   60 ten-figure account numbers repeating, beside a nine-figure one on
#   every 150th row (`acct_date_count`), put the date-count question
#   alone -- two widths, so no fixed-width question -- which held nothing
#   before (lane HX held that question only beside the width question);
#   no ZIP and no age, so only that question's hold reaches it.
#
# AGES (`AGES`; 45 CFR 164.514(b)(2)(i)(C)), counted by `run_safe_harbor`
# against the same table with every age from 90 to 125 written 90:
# - ages 18 to 89 with 3 % drawn from 90 to 103 (the orchestrator's probe
#   of 2026-10-23), plain, beside `999` once or twenty times, or beside
#   `-9` on 2 % of rows (`ages`, `ages999`, `ages999x20`, `ages-9`);
# - the addenda 1 (1) and (2), 2 (1) and (2) and 3 (2): every role
#   (`age_binary`, `age_constant`), an outlier (`age_outlier`,
#   `age_126`), placeholders of any share (`age_999share`,
#   `age_minus1share`, `age_888`, `age_gauss_minus1`), ages in a label
#   role (`age_years`, `age_unk`, `age_words800`, `age_years_words`);
# - skeptic 1 of lane SH, items 9 and 12: ages beside an open person
#   question, each value above 89 held by at least eleven people at
#   20,000 rows (`age_person`), and a plus sign on every fiftieth age
#   (`age_plus`); and its item 5, one cell `07` (`age_padded07`): P4-D401's
#   padded question holds the column, its held block read from the
#   top-coded cells, and no Safe Harbor question is put beside it.
#
# THE SECOND REPAIR OF LANE SH (the combined verify on 9ccb6bc7,
# wave6/SH-verify.md), each measured live there at 20,000 rows:
# - item 2: every cell a ZIP+4 with a varied +4 (`zipplus4_all`) was put
#   the two-numbers question AND the Safe Harbor question;
# - item 3: ages written with a decimal comma (`94,8`) in a `;` file, no
#   comma declared (`agescomma`), read as labels and printed `96,5`;
# - item 4: nine-figure ZIP+4 cells with no hyphen beside three `UNKNOWN`
#   (`zip9_unk`, padded `zip9pad_unk`) read as a count and printed rungs
#   opening with real ZIPs; their published nine-figure numbers are
#   counted by the ZIP they open with (`_zip_heads`);
# - item 7: ages beside four placeholders, `777`, `888`, `555` and `999`
#   on 6 % of the rows each (`ages4ph`), are reached only while the
#   all-nines `999` is set aside;
# - items 1 and 6, the column's other question answered
#   (`SAFE_HARBOR_ANSWERED`): NAACCR's Age at Diagnosis, three figures
#   padded, `999` unknown on 2 % (`naaccr`), answered `measurement`; and
#   ZIPs answered `measurement` or `keep` to the date-count question
#   (`zip5word52_unknown`), the person question (`zip52_unknown40`,
#   `UNKNOWN` on 40 % of rows) or the two-numbers question
#   (`zipplus4_30`, `zipplus4_1234`): the Safe Harbor question is put and
#   the column held until `no`.
#
# THE THIRD REPAIR OF LANE SH (its verify 2 on 9a333e46, wave6/SH-verify2.md,
# and the orchestrator's rulings R1 and R2 of 2026-10-25): `code` is no
# release either. ZIPs answered `code` to the date-count question
# (`zip5word52_unknown`: 40 of 40 printed at 20,000 rows on 9a333e46), the
# person question (`zip52_unknown40`: 40 of 40) or the two-numbers
# question (`zipplus4_30`, `zipplus4_1234`), and four-figure ZIPs that lost
# their nought beside five-figure ones declared `code` (`zip_lost`, lane
# E0c's `excel_mangled.zip_lost` rebuilt from the orchestrator's LANE SH
# ADDENDUM 8: 11 real ZIPs on every twin cell), stay held and are put the
# Safe Harbor question; and NAACCR's ages answered `code` (93 and 100 to
# 105 printed, 572 twin cells over 90) are top-coded as `measurement` is.
ZIP_WORDS = ("zip5word_unknown", "zip5word_homeless", "zip5word52_unknown",
             "zip5word52_homeless")
ZIPS = ZIP_WORDS + (
    "zip_binary", "zip_constant", "zip_mixed", "zip_pad_minus99",
    "zip_mixed_minus99", "zip4_99999", "zip4_99999x11", "zip_plus4",
    "zip_plus_sign", "zip4_binary", "zip4_constant", "zip_pad_unknown",
    "zip_pad_unknown35", "zip_mixed_unknown", "zip4_99999_unknown",
    "zip4_minus9999", "zip4_999999", "acct_date_count", "zipplus4_all",
    "zip9_unk", "zip9pad_unk", "zipplus4_30", "zip_lost",
)
# The shapes counted only once their column's other question is answered.
ZIPS_ANSWERED_ONLY = ("zip52_unknown40", "zipplus4_1234")
ZIP_KINDS = ZIPS + ZIPS_ANSWERED_ONLY
# ZIP+4 cells written as nine figures, counted by the ZIP they open with.
ZIP_NINE = ("zip9_unk", "zip9pad_unk")
AGES = (
    "ages", "ages999", "ages999x20", "ages-9", "age_binary", "age_constant",
    "age_outlier", "age_126", "age_999share", "age_minus1share", "age_888",
    "age_gauss_minus1", "age_years", "age_unk", "age_words800",
    "age_years_words", "age_person", "age_plus", "age_padded07", "ages4ph",
    "agescomma", "naaccr",
)
SAFE_HARBOR_NUMBERS = ZIPS + AGES
# Each shape whose column's other question is answered, with the answer:
# in the questions file where its question offers it, and typed where it
# does not (`--code`, `--measurement`).
SAFE_HARBOR_ANSWERED = (
    ("naaccr", "measurement"), ("zip5word52_unknown", "measurement"),
    ("zip52_unknown40", "keep"), ("zipplus4_30", "keep"), ("zipplus4_1234", "keep"),
    # ...and `code` (the third repair, rulings R1 and R2).
    ("naaccr", "code"), ("zip5word52_unknown", "code"), ("zip52_unknown40", "code"),
    ("zipplus4_30", "code"), ("zipplus4_1234", "code"), ("zip_lost", "code"),
)
# The answers an option types.
_TYPED = {"measurement": "--measurement", "code": "--code"}
# The tables written with `;` between their cells.
_SEMICOLON = ("agescomma",)
AGE_TOP_CODE = 90
AGE_CEILING = 125
# Validation limits of the held block (plan P4-D427, stated): at 20,000
# rows a column of ZIP-shaped numbers beside ONE word is published with
# `all_whole_numbers` false beside every cell counted in figures (the
# census line absorbs the one), and the held generator writes whole
# numbers only, so the twin misses that one fact (exit 3); owner CODES-1
# part C, as `VALIDATION_LIMITS` are.
# ...and an age padded to three figures beside `999`, held and unanswered
# (`naaccr`, at 20,000 and at 600 rows): lane ID-ROOM's spill writes its
# made-up values past 999 and lane SH2's clamp reads each as 90, so every
# cell is `00090`, off the column's width and 63 values (exit 3), no real
# age (batch 4m, BATCH 4m OWES 8; K-S3-64's run read it as 2 twins failing
# before this line); owner lane HB2.
SAFE_HARBOR_HELD_LIMITS_AT_20000 = ("zip5word_unknown", "zip5word52_unknown", "ages4ph", "age_padded07", "naaccr")
# ...and at 600 rows ZIP codes beside twenty ZIP+4 cells are held by
# P4-D401's person question, whose held twin writes the ZIP+4 layout and
# too few cells of the five-figure one (`forms.published.%%%%%`): the
# same exit 3 on b85200be, before this lane (wave6/SH/r1/base-zip4.log);
# owner CODES-1 part C, as above.
SAFE_HARBOR_HELD_LIMITS_AT_600 = ("zip_plus4", "ages4ph", "agescomma", "age_person", "age_padded07", "naaccr")
# ...but `naaccr`'s limit is only the subchecks measured on it (batch 4n's
# records, Codex's review of batch 4m, its second Medium, BATCH 4n OWES 2):
# matching misses alone accepted any damage the control table's twin shared,
# a role or a count of empty cells moved in both (Codex's case). Measured at
# 600 and 20,000 rows on batch 4n's head: the twin misses only the distinct
# counts its one written value leaves.
HELD_LIMIT_MISSES: "dict[str, frozenset[str]]" = {
    "naaccr": frozenset({"distinct.n_distinct", "distinct.n_distinct_by_occurrences",
                         "distinct.n_distinct_folded"}),
}


def held_limit_met(kind: str, seen: "dict[str, object]") -> bool:
    """Whether an age twin's validation misses are its held limit: the control table's twin's own,
    and for a kind of `HELD_LIMIT_MISSES` only the subchecks measured on it."""
    same = seen["twin_misses"] == seen["control_twin_misses"]
    if kind in HELD_LIMIT_MISSES:
        return same and set(seen["twin_misses"]) <= HELD_LIMIT_MISSES[kind]  # type: ignore[call-overload]
    return same
# ...and ages beside four placeholders, each on 6 % of the rows
# (`ages4ph`): the twin misses the published `p90`, which lies among the
# placeholders, top-coded or not -- the same exit 3 answered `no` and on
# b85200be (wave6/SH-verify.md, "for the orchestrator"); a generation
# limit outside lane SH, named there. And at 600 rows, ages written with
# an undeclared decimal comma read as labels (`agescomma`): the twin
# misses `n_numeric`, `n_not_numeric` and the form `%%,%` -- the same
# three on the table written with every age above 89 as `90,0`, which
# no top-code touches (wave6/SH/r2), a label generation limit outside
# lane SH. And, since batch 4l's merge of lane ID-ROOM (plan P4-D432),
# ages held as record numbers (`age_person` at 600 rows, its person
# question open; `age_padded07` at 600 and 20,000, one `07` asked the
# person question): their two-figure room is full of real ages, so the
# twin writes them a figure wider, and the final pass writes two walk
# values as one (at 600 rows `age_person` writes 69 different values
# and `age_padded07` 72, against 70 and 74 with the pass withdrawn), so
# the twin misses `n_distinct` and its folded and
# repeated counts, as the control table's twin does (exit 3); owner lane
# HB, its items (15) and (16) (the per-member fallback).

def _an_age(draw: random.Random) -> int:
    """18 to 89, or 90 to 103 for 3 % of draws."""
    return draw.choice(range(90, 104)) if draw.random() < 0.03 else draw.randint(18, 89)


def _word(place: int) -> str:
    """A word of letters alone, different for each place: `wab`, `wac`..."""
    letters = ""
    left = place
    for _ in range(3):
        letters = chr(ord("a") + left % 26) + letters
        left = left // 26
    return "w" + letters


def _shares(rows: int, *parts: float) -> "list[int]":
    """Rows split by shares, the last part taking what is left."""
    counts = [int(rows * part) for part in parts[:-1]]
    return counts + [rows - sum(counts)]


def _zip_cells(kind: str, rows: int, draw: random.Random) -> "tuple[list[str], list[str]]":
    """A ZIP shape's cells, and the real ZIP codes among them."""
    padded = [f"0{2100 + 7 * k:04d}" for k in range(40)]
    four = [f"{2100 + 7 * k}" for k in range(40)]
    mixed = ["2100", "2107", "52240", "52247"]
    cells: "list[str]" = []
    if kind in ("zip5word_unknown", "zip5word_homeless", "zip5word52_unknown",
                "zip5word52_homeless", "zip_plus4"):
        word, times = {"zip5word_unknown": ("UNKNOWN", 1), "zip5word_homeless": ("HOMELESS", 3),
                       "zip5word52_unknown": ("UNKNOWN", 1),
                       "zip5word52_homeless": ("HOMELESS", 3),
                       "zip_plus4": ("UNKNOWN", 1)}[kind]
        lead = kind in ("zip5word_unknown", "zip5word_homeless")
        zips = [f"0{2100 + 7 * k:04d}" if lead else f"{52240 + 7 * k}" for k in range(70)]
        weights = [1.0 / (k + 1) ** 1.1 for k in range(70)]
        for row in range(rows):
            cells += [word if row < times else draw.choices(zips, weights)[0]]
        if kind == "zip_plus4":
            for row in range(1, 21):
                cells[row] = f"{zips[row % 7]}-{1000 + row}"
        real = sorted({cell for cell in cells if cell != word})
        return cells, real
    zips52 = [f"{52240 + 7 * k}" for k in range(40)]
    if kind in ("zipplus4_all", "zipplus4_30", "zipplus4_1234", "zip52_unknown40"):
        for _row in range(rows):
            zip_code = draw.choice(zips52)
            if kind == "zipplus4_all" or (kind == "zipplus4_30" and draw.random() < 0.3):
                cells += [f"{zip_code}-{draw.randint(1000, 9999)}"]
            elif kind == "zipplus4_1234":
                cells += [f"{zip_code}-1234"]
            else:
                cells += [zip_code]
        if kind == "zip52_unknown40":
            cells[: rows * 2 // 5] = ["UNKNOWN"] * (rows * 2 // 5)
            draw.shuffle(cells)
        return cells, sorted(set(zips52) & {cell[:5] for cell in cells})
    if kind in ZIP_NINE:
        heads = padded if kind == "zip9pad_unk" else zips52
        cells = [f"{draw.choice(heads)}{draw.randint(1000, 9999)}" for _ in range(rows - 3)]
        cells += ["UNKNOWN"] * 3
        draw.shuffle(cells)
        return cells, sorted(set(heads) & {cell[:5] for cell in cells})
    if kind == "acct_date_count":
        accounts = [f"{1400000000 + draw.randrange(10 ** 8)}" for _ in range(60)]
        cells = [f"{123400000 + row}" if row % 150 == 0 else accounts[row % 60]
                 for row in range(rows)]
    elif kind == "zip_plus_sign":
        cells = ["UNKNOWN" if row < 3 else f"+{52200 + row % 80}" for row in range(rows)]
    elif kind == "zip_binary":
        cells = ["02100" if row % 2 else "02107" for row in range(rows)]
    elif kind == "zip_constant":
        cells = ["02100"] * rows
    elif kind == "zip4_binary":
        cells = ["2100" if row % 2 else "2107" for row in range(rows)]
    elif kind == "zip4_constant":
        cells = ["2100"] * rows
    elif kind == "zip_mixed":
        cells = [mixed[row % 4] for row in range(rows)]
    elif kind == "zip_lost":
        # A spreadsheet that dropped the nought: six four-figure ZIPs
        # (`2100` for `02100`) beside six five-figure ones.
        lost = [f"{2100 + 7 * k}" for k in range(6)] + [f"{52240 + 7 * k}" for k in range(6)]
        cells = [draw.choice(lost) for _row in range(rows)]
    else:
        base, word, share = {
            "zip_pad_minus99": (padded, "-99", 0.35),
            "zip_mixed_minus99": (mixed, "-99", 0.35),
            "zip4_99999": (four, "99999", 0.05),
            "zip4_99999x11": (four, "99999", 11 / rows),
            "zip_pad_unknown": (padded, "UNKNOWN", 0.05),
            "zip_pad_unknown35": (padded, "UNKNOWN", 0.35),
            "zip_mixed_unknown": (mixed, "UNKNOWN", 0.05),
            "zip4_99999_unknown": (four, "99999", 0.05),
            "zip4_minus9999": (four, "-9999", 0.05),
            "zip4_999999": (four, "999999", 0.05),
        }[kind]
        zips_rows, word_rows = _shares(rows, 1 - share, share)
        if kind == "zip4_99999_unknown":
            zips_rows, word_rows, other_rows = _shares(rows, 0.9, 0.05, 0.05)
            cells = ([base[row % len(base)] for row in range(zips_rows)]
                     + [word] * word_rows + ["UNKNOWN"] * other_rows)
        else:
            cells = [base[row % len(base)] for row in range(zips_rows)] + [word] * word_rows
        draw.shuffle(cells)
    placeholders = ("UNKNOWN", "HOMELESS", "-99", "-9999", "999999", "99999")
    real = sorted({cell for cell in cells if cell not in placeholders})
    if kind == "zip4_99999x11" or kind == "zip4_99999":
        real = sorted({cell for cell in cells if cell != "99999"})
    return cells, real


def _age_cells(kind: str, rows: int, draw: random.Random) -> "list[str | tuple[int, str]]":
    """An age shape's cells: a text kept as written, or an age and its form."""
    cells: "list[str | tuple[int, str]]" = []
    if kind in ("ages", "ages999", "ages999x20", "ages-9"):
        placeholder, times, share = {"ages": ("", 0, 0.0), "ages999": ("999", 1, 0.0),
                                     "ages999x20": ("999", 20, 0.0),
                                     "ages-9": ("-9", 0, 0.02)}[kind]
        for row in range(rows):
            age = _an_age(draw)
            if row < times or (share and draw.random() < share):
                cells += [placeholder]
            else:
                cells += [(age, "{}")]
        return cells
    if kind == "naaccr":
        # NAACCR's Age at Diagnosis: three figures, `999` unknown.
        return ["999" if draw.random() < 0.02
                else (min(105, max(0, round(draw.gauss(64, 14)))), "{:03d}")
                for _ in range(rows)]
    if kind == "agescomma":
        return [(_an_age(draw), "{}," + f"{draw.randint(0, 9)}") for _ in range(rows)]
    if kind == "ages4ph":
        share = rows * 6 // 100
        cells = [(_an_age(draw), "{}") for _ in range(rows - 4 * share)]
        for placeholder in ("777", "888", "555", "999"):
            cells += [placeholder] * share
        draw.shuffle(cells)
        return cells
    if kind == "age_plus":
        return [(_an_age(draw), "+{}" if row % 50 == 0 else "{}") for row in range(rows)]
    if kind == "age_padded07":
        return ["07"] + [(_an_age(draw), "{}") for _ in range(rows - 1)]
    if kind == "age_person":
        for row in range(rows):
            if row % 2 == 0:
                age = _an_age(draw)
            cells += [(age, "{}")]
        return cells
    if kind == "age_binary":
        return [(60, "{}") if row % 2 else (95, "{}") for row in range(rows)]
    if kind == "age_constant":
        return [(95, "{}")] * rows
    if kind == "age_outlier":
        half = rows // 2
        cells = [(60, "{}")] * half + [(95, "{}")] * (rows - half - 1) + ["130"]
    elif kind == "age_126":
        cells = [(_an_age(draw), "{}") for _ in range(rows - 1)] + ["126"]
    elif kind in ("age_999share", "age_minus1share", "age_888", "age_unk"):
        word = {"age_999share": "999", "age_minus1share": "-1", "age_888": "888",
                "age_unk": "UNK"}[kind]
        low, high, rest = _shares(rows, 0.325, 0.325, 0.35)
        cells = [(60, "{}")] * low + [(95, "{}")] * high + [word] * rest
    elif kind == "age_gauss_minus1":
        ages, rest = _shares(rows, 0.6, 0.4)
        cells = [(min(104, max(18, round(draw.gauss(70, 14)))), "{}") for _ in range(ages)]
        cells += ["-1"] * rest
    elif kind == "age_years":
        cells = [(draw.randint(18, 104), "{} years") for _ in range(rows)]
    elif kind == "age_words800":
        low, high, rest = _shares(rows, 0.3, 0.3, 0.4)
        cells = [(60, "{}")] * low + [(95, "{}")] * high
        cells += [_word(place // 10) for place in range(rest)]
    elif kind == "age_years_words":
        ages, rest = _shares(rows, 0.65, 0.35)
        cells = [(draw.randint(18, 104), "{} years") for _ in range(ages)]
        cells += [_word(place // 10) for place in range(rest)]
    draw.shuffle(cells)
    return cells


def _written_age(cell: "str | tuple[int, str]", top_coded: bool) -> str:
    """One age cell as the table writes it, or as the top-code reads it."""
    if isinstance(cell, str):
        return cell
    age, form = cell
    if top_coded and AGE_TOP_CODE <= age <= AGE_CEILING:
        age = AGE_TOP_CODE
        if "," in form:
            # A decimal comma's fraction is written as zeros: `90,0`.
            form = form.split(",")[0] + ",0"
    return form.format(age)


def _decoy(value: str) -> str:
    """A ZIP written as another: each figure but a leading `0` moved by five, the form kept."""
    moved = ""
    for place, character in enumerate(value):
        if "0" <= character <= "9" and not (place == 0 and character == "0"):
            moved += f"{(int(character) + 5) % 10}"
        else:
            moved += character
    return moved


def write_safe_harbor_table(
    folder: pathlib.Path, kind: str, rows: int, top_coded: bool = False, decoy: bool = False
) -> "tuple[pathlib.Path, list[str]]":
    """A Safe Harbor number table as a CSV file; its path and the real values to look for.

    For ZIPs, the different ZIP codes written; for ages, the different
    ages above 90, to 125, written (an age of 90 is the top-code itself).
    With ``top_coded``, every age from 90 to 125 is written 90 in its own
    form -- the table the top-code reads. With ``decoy``, every ZIP is
    written as another of the same form (`_decoy`), placeholders kept: a
    ZIP code alone, and a ZIP+4 or nine-figure cell opening with one.
    """
    draw = random.Random(SEED + _kind_length(kind))
    if kind in ZIP_KINDS:
        written, real = _zip_cells(kind, rows, draw)
        if decoy:
            # ...EVERY CELL HOLDING A REAL ZIP CODE, its ZIP+4 forms too (lane HIPAAFIX-2): the decoy moved only the
            # cells equal to a five-figure ZIP code, so the decoy of a column written ZIP+4 on every row was the real
            # table itself, its twin the real table's twin, and every real ZIP code the inside record wrote as a
            # ZIP+4 cell's five figures was counted as chance: `zipplus4_all` at 20,000 rows wrote 1,947 such cells
            # on release 40h's shipped route, read as 0 real.
            named = set(real)
            written = [_decoy(cell) if cell in named or cell[:5] in named else cell for cell in written]
    else:
        cells = _age_cells(kind, rows, draw)
        written = [_written_age(cell, top_coded) for cell in cells]
        real = sorted({f"{cell[0]}" for cell in cells
                       if not isinstance(cell, str) and AGE_TOP_CODE < cell[0] <= AGE_CEILING})
    keys = [f"P{row // 2:06d}" if kind == "age_person" else f"P{row:06d}"
            for row in range(rows)]
    between = ";" if kind in _SEMICOLON else ","
    lines = [f"pid{between}{kind}"] + [f"{key}{between}{cell}" for key, cell in zip(keys, written)]
    path = folder / f"{kind}_long.csv"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path, real


# A fact a quality report names as missed.
_MISSED = re.compile(r"^\s+(\S+) \[[^\]]+\]: MISSED", re.M)


def _number_tokens(value: str, text: str) -> int:
    """How often a whole number stands in a text as itself, `103` or `103.0`."""
    return len(re.findall(f"(?<![0-9.]){value}(?:\\.0+)?(?![0-9.])", text))


# Every whole number standing in a text as itself, read in ONE pass: the
# figures `_number_tokens` looks for as one run, so a text's count of a
# value is the same number, each text scanned once whatever the values
# (the orchestrator's rule of 2026-10-26, (3), for 20,000 rows or more).
_WHOLE_NUMBER = re.compile(r"(?<![0-9.])([0-9]+)(?:\.0+)?(?![0-9.])")


def number_token_counts(text: str) -> "dict[str, int]":
    """How often each whole number stands in a text as itself, the text read once."""
    counts: "dict[str, int]" = {}
    for found in _WHOLE_NUMBER.finditer(text):
        counts[found.group(1)] = counts.get(found.group(1), 0) + 1
    return counts


def _answers_given(folder: pathlib.Path, table: pathlib.Path, kind: str, answer: str) -> "list[str]":
    """Profile unanswered, then write `answer` to the question on the column offering it.

    Where no question offers it, the answer is typed instead, as the
    person declares it.
    """
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        assert cli.main(["profile", f"{table}", "--out-dir", f"{folder}", "--replace"]) == 0
    written = json.loads((folder / f"{kind}_long-questions.json").read_text(encoding="utf-8"))
    given = 0
    for entry in written["asked"]:
        offered = [choice["answer"] for choice in entry["answers_you_can_give"]]
        if entry["column"] == kind and answer in offered:
            entry["your_answer"] = answer
            given += 1
    if not given:
        return [_TYPED[answer], kind]
    assert given == 1, written["asked"]
    answers = folder / "answers.json"
    answers.write_text(json.dumps(written), encoding="utf-8", newline="\n")
    return kpi_rules.answers_back(answers)


def _profiled(
    folder: pathlib.Path, table: pathlib.Path, kind: str, answer: str = ""
) -> "dict[str, object]":
    """Profile, generate (seed 0) and validate the twin and the table itself, scripted.

    With ``answer``, the column's one question is first answered so, and
    the table profiled again with that file.
    """
    screen = io.StringIO()
    with nobody_at_the_keyboard():
        given = _answers_given(folder, table, kind, answer) if answer else []
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
            profiled = cli.main(["profile", f"{table}", "--out-dir", f"{folder}", "--replace"]
                                + given)
        described = folder / f"{kind}_long-profile.json"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            generated = cli.main(["generate", f"{described}", "--out-dir", f"{folder}",
                                  "--seed", "0", "--replace"])
            validated = cli.main(["validate", f"{described}", "--twin",
                                  f"{folder / (kind + '_long-twin.csv')}",
                                  "--out-dir", f"{folder}", "--replace"])
            checked = folder / "real"
            checked.mkdir(exist_ok=True)
            validated_real = cli.main(["validate", f"{described}", "--twin", f"{table}",
                                       "--out-dir", f"{checked}", "--replace"])
    texts = {
        name: (folder / name).read_text(encoding="utf-8")
        for name in (f"{kind}_long-profile.json", f"{kind}_long-profile.txt",
                     f"{kind}_long-questions.json", f"{kind}_long-twin-report.txt",
                     f"{kind}_long-twin-quality.txt")
    }
    texts["real-quality"] = (checked / f"{kind}_long-quality.txt").read_text(encoding="utf-8")
    texts["screen"] = _shared_screen(screen.getvalue()).replace(f"{folder}", "<folder>")
    for name in texts:
        texts[name] = texts[name].replace(f"{folder}", "<folder>")
    return {"profile_exit": profiled, "generate_exit": generated,
            "validate_exit": validated, "validate_real_exit": validated_real,
            "texts": texts,
            "twin": _csv_column(folder / f"{kind}_long-twin.csv", 1,
                                ";" if kind in _SEMICOLON else ",")}


def _twin_ages_over(twin: "list[str]") -> int:
    """How many twin cells hold a number above 90, to 125, a unit word after it or not."""
    over = 0
    for cell in twin:
        found = re.fullmatch(r"\s*\+?([0-9]+(?:[.,][0-9]+)?)(?:\s*[A-Za-z]+)?\s*", f"{cell}")
        if found is not None and AGE_TOP_CODE < float(found.group(1).replace(",", ".")) <= AGE_CEILING:
            over += 1
    return over


def _zip_heads(heads: "list[str]", texts: "list[str]", cells: "list[str]") -> "dict[str, int]":
    """The published nine-figure numbers, and twin cells, that open with a real ZIP.

    A number is read with its leading zeros put back to nine figures
    (`21001234` is `021001234`), so a padded ZIP's head is found too.
    """
    named = set(heads)
    published = 0
    for text in texts:
        for number in re.findall(r"(?<![0-9.])([0-9]{8,9})(?:\.0+)?(?![0-9])", text):
            if number.rjust(9, "0")[:5] in named:
                published += 1
    twin = 0
    for cell in cells:
        figures = cell.strip()
        if figures.isdigit() and len(figures) in (8, 9) and figures.rjust(9, "0")[:5] in named:
            twin += 1
    return {"description_values": published, "twin_cells": twin}


def _count_zips(
    kind: str, real: "list[str]", texts: "list[str]", cells: "list[str]",
    linear: "bool | None" = None,
) -> "dict[str, int]":
    """`count_real`, and for nine-figure ZIP+4 cells the numbers opening with a real ZIP."""
    counted = count_real(real, texts, cells, linear)
    if kind in ZIP_NINE:
        heads = _zip_heads(real, texts, cells)
        counted["description_values"] += heads["description_values"]
        counted["twin_cells"] += heads["twin_cells"]
    return counted


def run_safe_harbor(
    folder: pathlib.Path, kind: str, rows: int, answer: str = "", linear: "bool | None" = None
) -> "dict[str, object]":
    """One Safe Harbor number shape profiled unanswered, generated and validated.

    With ``answer``, the column's other question is answered so first
    (`SAFE_HARBOR_ANSWERED`), the control table's too. ZIPs are counted as every held shape is (`count_real`). Ages are
    counted against the same table with every age from 90 to 125 written
    90, profiled in a folder of its own: an age above 90 counts as
    published where it stands in an output of the table more often than
    in the same output of that table (so a `100` of the page's own words
    is no age), the outputs that differ are counted as fragments, and
    twin cells above 90 as real cells.

    ``linear`` True reads every count by a counter linear in the data
    (the 20,000-row cases, the orchestrator's rule of 2026-10-26 (3)):
    ZIPs by `count_real`'s `_count_real_linear`, ages by
    `number_token_counts`, each text read once; the counts are the same.
    """
    table, real = write_safe_harbor_table(folder, kind, rows)
    if kind in ZIP_KINDS:
        seen = _profiled(folder, table, kind, answer)
    else:
        # ...AN AGE TABLE ON A COMPUTER OF ITS OWN, as its control is (batch 4u's checks): every shipped run keeps the
        # account's record of descriptions by name (plan P4-D464), so a table described again after another size of the
        # same name carries the record's warning on the screen, and the screen alone differed from the control's: K-S3-64's
        # driver, each shape at 600 rows and then at 20,000 in one process, read 22 'outputs differing', every one that line.
        # Its data folder stands beside the folder, never inside it: the command refuses a data folder inside the folder
        # it writes to or reads the table from.
        with fixtures.another_installation(folder.with_name(folder.name + "-installation")):
            seen = _profiled(folder, table, kind, answer)
    texts = seen["texts"]
    assert isinstance(texts, dict)
    document = json.loads(texts[f"{kind}_long-profile.json"])
    block = [one for one in document["columns"] if one["name"] == kind][0]
    questions = json.loads(texts[f"{kind}_long-questions.json"])
    asked = [entry for entry in questions["asked"] if entry["column"] == kind]
    twin = seen["twin"]
    assert isinstance(twin, list)
    found: "dict[str, object]" = {
        "profile_exit": seen["profile_exit"], "generate_exit": seen["generate_exit"],
        "validate_exit": seen["validate_exit"],
        "validate_real_exit": seen["validate_real_exit"],
        "different": len(real), "role": block["role"],
        "top_coded": block["top_coded"] if "top_coded" in block else None,
        # ...each question's own answers: `not sure`, which every question keeping its column held offers after
        # them since lane FIXD1 (the owner's ruling of 2026-12-14), is left out, as the zoo's reader leaves it out.
        "asked": [[c["answer"] for c in entry["answers_you_can_give"] if c["answer"] != "not sure"] for entry in asked],
        "read_as_now": [entry["read_as_now"] for entry in asked],
        "screen": texts["screen"],
        "summary": texts[f"{kind}_long-profile.txt"],
        "real_quality": texts["real-quality"],
    }
    if kind in ZIP_KINDS:
        published = [texts[name] for name in texts if name != "real-quality"]
        cells = [f"{cell}" for cell in twin]
        counted = _count_zips(kind, real, published, cells, linear)
        found.update(counted)
        if counted["twin_cells"]:
            # A MADE-UP VALUE EQUAL TO A REAL ONE BY CHANCE. A held column's
            # twin writes made-up record numbers spread over its layout's
            # whole range, drawn from the description alone; where one lands
            # on a real ZIP (Codex's `+52200` to `+52279` fill 80 of the
            # thousand numbers where one made-up value falls), the same
            # table with every ZIP written as another twins the same value:
            # such a value is counted apart, as a date bucket's start is.
            decoy_folder = folder / "decoy"
            decoy_folder.mkdir()
            decoy_table, _same = write_safe_harbor_table(decoy_folder, kind, rows, decoy=True)
            with fixtures.another_installation(folder / "elsewhere"):
                decoy_twin = set(f"{cell}" for cell in _profiled(decoy_folder, decoy_table, kind, answer)["twin"])  # type: ignore[arg-type]
            again = _count_zips(kind, real, [], [cell for cell in cells if cell not in decoy_twin], linear)
            found["twin_cells_by_chance"] = counted["twin_cells"] - again["twin_cells"]
            found["twin_cells"] = again["twin_cells"]
            found["twin_fragments"] = again["twin_fragments"]
        return found
    control_folder = folder / "top-coded"
    control_folder.mkdir()
    control_table, _none = write_safe_harbor_table(control_folder, kind, rows, top_coded=True)
    # Another table under the same name: described as on another computer
    # (plan P4-D464), so its screen carries no warning of the record's that
    # the table's own does not (`fixtures.another_installation`).
    with fixtures.another_installation(folder / "elsewhere"):
        control = _profiled(control_folder, control_table, kind, answer)
    control_texts = control["texts"]
    assert isinstance(control_texts, dict)
    if linear:
        mine = {name: number_token_counts(texts[name]) for name in texts}
        theirs = {name: number_token_counts(control_texts[name]) for name in texts}
        leaked = [value for value in real
                  if any(mine[name].get(value, 0) > theirs[name].get(value, 0) for name in texts)]
    else:
        leaked = [value for value in real
                  if any(_number_tokens(value, texts[name]) > _number_tokens(value, control_texts[name])
                         for name in texts)]
    differing = [name for name in texts if texts[name] != control_texts[name]]
    quality = f"{kind}_long-twin-quality.txt"
    found.update({"twin_misses": sorted(set(_MISSED.findall(texts[quality]))),
                  "control_twin_misses": sorted(set(_MISSED.findall(control_texts[quality])))})
    found.update({"description_values": len(leaked), "description_fragments": len(differing),
                  "twin_cells": _twin_ages_over([f"{cell}" for cell in twin]),
                  "twin_fragments": 0, "differing": differing})
    return found


# THE ZOO'S OWN ZIP CODES (the third repair of lane SH; the orchestrator's
# LANE SH ADDENDA 8 and 9 and ruling R1): `tests/health_zoo.py`'s patients
# export, whose `zip5` its person answers `code` and, in the next round,
# its Safe Harbor question truthfully `yes`; `zip4`'s ZIP+4 cells open
# with the same ZIP codes. One shape, counted with the rest in K-S3-64.
ZOO_ZIPS = ("patients.zip5",)


def run_zoo_zips(folder: pathlib.Path, rows: int, linear: "bool | None" = None) -> "dict[str, object]":
    """The zoo's patients export end to end, its own answers given; what its ZIPs left in every output.

    `health_zoo.run_table` profiles, answers in as many rounds as the
    questions file opens, generates and validates (seed 0); the screen of
    every run is kept, and the real table is validated against the
    description too, so its quality report is read with the rest. The
    real values are the ZIP codes `zip5` writes and `zip4`'s cells open
    with, counted as every held shape is (`count_real`) over the
    description, its summary, the questions file, the twin's report, both
    quality reports and the screen, and over both columns of the twin.
    """
    import health_zoo as zoo

    screens = {"text": ""}
    real_main = cli.main

    # The internal keywords pass through (batch 4k's merge of lane SH):
    # `health_zoo._quietly` hands `small_tables_refused=False` (lane POP,
    # plan P4-D425), which a wrapper of the arguments alone refused.
    def main(arguments: "list[str]", **internal: object) -> int:
        sink = io.StringIO()
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            code = real_main(arguments, **internal)  # type: ignore[arg-type]
        screens["text"] += sink.getvalue()
        return code

    cli.main = main  # type: ignore[assignment]
    try:
        with nobody_at_the_keyboard():
            result = zoo.run_table(zoo.table_named("patients"), folder, rows, 0)
    finally:
        cli.main = real_main  # type: ignore[assignment]
    checked = folder / "real"
    checked.mkdir()
    with nobody_at_the_keyboard(), contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        validated_real = cli.main(["validate", f"{folder / 'patients-profile.json'}", "--twin",
                                   f"{folder / 'patients.csv'}", "--out-dir", f"{checked}",
                                   "--replace"])
    source = folder / "patients.csv"
    twin_path = folder / "patients-twin.csv"
    real = sorted(set(_csv_column(source, 9)) | {cell[:5] for cell in _csv_column(source, 10)})
    twin = _csv_column(twin_path, 9) + [cell[:5] for cell in _csv_column(twin_path, 10)]
    texts = [path.read_text(encoding="utf-8") for path in sorted(folder.glob("patients-*"))
             if path.suffix in (".json", ".txt")]
    texts += [path.read_text(encoding="utf-8") for path in sorted(checked.glob("*.txt"))]
    texts += [screens["text"]]
    described = json.loads((folder / "patients-profile.json").read_text(encoding="utf-8"))
    found: "dict[str, object]" = dict(count_real(real, texts, twin, linear))
    if found["twin_cells"]:
        # A MADE-UP VALUE EQUAL TO A REAL ONE BY CHANCE, counted apart as
        # `run_safe_harbor` counts it: the held twin writes made-up ZIP
        # codes over the column's whole layout, drawn from the description
        # alone, and the same export with every ZIP written as another
        # (`_decoy`) twins the same values (twelve ZIP codes among a
        # hundred thousand five-figure numbers meet about 2.4 of 20,000
        # made-up cells).
        decoy_folder = folder / "decoy"
        decoy_folder.mkdir()
        decoy_twin = _zoo_decoy_twin(zoo, decoy_folder, rows)
        again = count_real(real, [], [cell for cell in twin if cell not in decoy_twin], linear)
        found["twin_cells_by_chance"] = int(found["twin_cells"]) - again["twin_cells"]  # type: ignore[call-overload]
        found["twin_cells"] = again["twin_cells"]
        found["twin_fragments"] = again["twin_fragments"]
    found.update({
        "different": len(real),
        "steps": {step: done["exit"] for step, done in result["steps"].items()},
        "validate_real_exit": validated_real,
        "roles": {f"{column['name']}": f"{column['role']}" for column in described["columns"]},
        "asked": [(entry["offered"], entry["given"]) for entry in result["asked"]
                  if entry["column"] == "zip5"],
        "analyst": [failure[1] for failure in result["analyst"] if failure[0] == "demographics"],
    })
    return found


def _zoo_decoy_twin(zoo: object, folder: pathlib.Path, rows: int) -> "set[str]":
    """The twin's ZIP cells (`zip4`'s heads) of the zoo's patients export with every ZIP written as another."""
    table = zoo.table_named("patients")  # type: ignore[attr-defined]

    def build(n: int, seed: int) -> "tuple[list[str], list[list[str]]]":
        header, built = table.build(n, seed)
        five, plus = header.index("zip5"), header.index("zip4")
        moved: "list[list[str]]" = []
        for row in built:
            row = list(row)
            row[five] = _decoy(row[five])
            row[plus] = _decoy(row[plus])
            moved += [row]
        return header, moved

    with nobody_at_the_keyboard():
        zoo.run_table(dataclasses.replace(table, build=build), folder, rows, 0)  # type: ignore[attr-defined]
    twin_path = folder / "patients-twin.csv"
    return set(_csv_column(twin_path, 9)) | {cell[:5] for cell in _csv_column(twin_path, 10)}


# THE SAFE HARBOR YEARS, PLACES AND DEVICES (plan P4-D434, lane SH2; lane
# E0c's skeptic 1, items L1 and L2 and its birth_city note, and lane SH's
# verify 3, 'New shapes'), rebuilt from the orchestrator's words. Measured
# on lane SH's head 3b1aa03c (wave6/SH2/base-600.log): birth years beside
# one stray cell printed 1928, 1930 and 1934 and the twin wrote 26 cells of
# them; birth dates printed years of 1927 to 1933 in their percentiles and
# tails, their twins about 80 cells; a city of birth printed its cities as
# levels and the twin wrote them on every cell; ZIP codes cut to three
# figures printed 7 of 7; GS1 device identifiers 20 of 20 on every twin
# cell; ZIP codes answered `excel-1900` printed 33 of 40 dates naming them
# one to one, the twin 599 of 600 real ZIP numbers. Each shape is one
# column beside a record number, as `pid`.
# AND LANE SH2'S REPAIR 1 (wave6/SH2-sk1.md items 2 to 4 and 8, and
# Codex's review, codex-w3 SH2, items 1 to 4), each measured live on the
# build head 34d847b6: years with a tenth written in two figures
# (`years_twofig`, six years of 1922 to 1935 printed at 20,000 rows),
# years beside a word (`born 1930`, `1930?`); one early date hidden among
# two-figure years read in a declared century, compact dates, and five
# early dates among 20,000 the percentiles do not show; two-figure years
# answered the century 1930 (`dob_short`); place names the word list
# missed (`birthplace`, `home_add_line`, `CITYText`), county codes answered
# `code` and top-coded as ages (`county`), and a city column of dates
# beside words put two questions (`city_dates`); GS1 UDIs spaced, bare
# (answered `keep`) and HIBCC's, UDIs beside NDC codes at 40 and 70 per
# cent and beside HIBCC's; and ZIP codes given a typed `--date-count`.
HARBOR_YEARS = (
    "birth_years_stray", "birth_years", "years_twofig", "years_born_keep", "years_q_keep",
)
# AND LANE SH2'S REPAIR 2 (its verify, wave6/SH2-verify.md items 1 to
# 3, each measured live on e38f7d4e): names that open with a place word
# in one word (`placeofbirth`, `cityname`, `countyname`, `streetaddress`:
# 7 of 7 cities and 40 of 40 streets at 20,000 rows, no question); GS1
# UDIs bare with spaces between their parts (20 of 20); and birth dates
# written as Excel's day counts, whose date-count question printed the
# years 1930 and 1934 of its edges in the questions file and on the
# screen, unanswered (`dob_serial`) and answered `excel-1900`.
HARBOR_DATES = (
    "dob_iso", "dob_text", "dob_2fig_hidden", "dob_compact", "dob_few", "dob_short",
    "dob_serial", "dob_serial_xl",
)
HARBOR_PLACES = (
    "birth_city", "zip3", "birthplace", "home_add_line", "CITYText", "county", "city_dates",
    "placeofbirth", "cityname", "countyname", "streetaddress",
)
HARBOR_DEVICES = (
    "udi_lot", "udi_spaced", "udi_bare_keep", "udi_hibcc", "dev_mixed", "dev_ndc", "dev_70",
    "udi_bare_spaced",
)
# Birth dates written as Excel's counts of days, the forms lane SH2's
# repair 2 adds (method 6.6.2's `excel-1900`).
_SERIAL_DATES = ("dob_serial", "dob_serial_xl")
# ...and the shapes counted once their column's other question is
# answered or typed: the date-count question, `excel-1900`.
HARBOR_ZIP_DATES = ("zip_dates", "zip_dates_typed")
# LANE SH2'S CLOSE ROUND (plan P4-D434), each measured live on 31359664
# (wave6/SH2/close/base600 and base20k): COORDINATES (the orchestrator's
# ADDENDUM 3) -- a `home_lat`/`home_lon` pair of six decimals, a lone `lat`,
# a `lat` of two decimals (81 of them, 20,000 of 20,000 twin cells real at
# 20,000 rows), and two columns of four decimals named for nothing, a
# pair by their cells alone; ALL published their percentiles and tails
# and twinned the region. PLACES BESIDE THEIR STATES (RULINGS 2 (3)):
# `citystate`, and `Lake City, MN` in a column named for nothing (41 of
# 41 places published at 20,000 rows).
HARBOR_COORDINATES = ("home_lat", "lat", "lat_2dec", "va_pair")
HARBOR_CITY_STATES = ("citystate", "origin")
# ...DICOM AGE STRINGS (ADDENDUM 4), answered `keep` to the person
# question: `091Y` to `104Y` published 14 of 14 as levels and written on
# 908 twin cells at 20,000 rows; and with a tenth of `nnnM`, `nnnW` and
# `nnnD` beside them, read in years. And AGES' TAILS (RULINGS 2 (1) and
# (2), the second verify's finding 1 and its note): `998` on 5 cells and
# `997` on 10 beside ages 18 to 104 published both as tail values; `130`
# on a hundredth of the rows was published as one and written on 200 twin
# cells at 20,000 rows. And a value past 125 ON MANY ROWS (the
# orchestrator's LANE SH2 RULINGS 4 (1), from the close check's finding 1
# on f9bdf41a): ages 18 to 104 beside `130` on 6 % of the rows (1,200 of
# 20,000), `150` on 7.5 % and `200` on 6 % were read as no age column,
# put no question, and published every age above 89 (4,150 and 4,300
# twin cells above 90 at 20,000 rows); the reach sets such a value aside
# whatever its share and reads it 90.
HARBOR_AGE_UNITS = ("dicom_age", "dicom_age_units")
AGE_TAILS_ON_MANY_ROWS = {"ages_130_many": ("130", 60), "ages_150_many": ("150", 75), "ages_200_many": ("200", 60)}
HARBOR_AGE_TAILS = ("ages_ph998", "ages_130") + tuple(AGE_TAILS_ON_MANY_ROWS)
SH2_AGE_TOP_CODED = HARBOR_AGE_UNITS + HARBOR_AGE_TAILS
SH2_SHAPES = (
    HARBOR_YEARS + HARBOR_DATES + HARBOR_PLACES + HARBOR_DEVICES + HARBOR_ZIP_DATES
    + HARBOR_COORDINATES + HARBOR_CITY_STATES + SH2_AGE_TOP_CODED
)
# The other question each such shape is answered first: ZIP codes
# `excel-1900`; birth years alone, which the fixed-width question holds
# while it is open, `measurement` -- lane E0c's zoo answer, which on the
# base released 7 years of 1934 or earlier at 20,000 rows -- and so the
# years beside two-figure years; years beside a word and bare UDIs, put
# the keep-or-identifier question, `keep`; county codes, put the padded
# question, `code` (Codex item 2); two-figure birth dates, the century
# 1930 to 2029.
SH2_ANSWERED = {
    "zip_dates": "excel-1900", "dob_serial_xl": "excel-1900",
    "birth_years": "measurement", "years_twofig": "measurement",
    "years_born_keep": "keep", "years_q_keep": "keep", "udi_bare_keep": "keep", "county": "code",
    "dob_short": "1930-2029",
    # ...DICOM ages, put the person question (letters and figures that
    # repeat), answered `keep`, as CODES-1's skeptic found them live.
    "dicom_age": "keep", "dicom_age_units": "keep",
}
# The question a shape is put first and alone while it is open, where it
# is not the Safe Harbor question: counted birth dates, put the
# date-count question, which offers `identifier` and so holds the column
# (lane SH's ADDENDUM 6); answered `excel-1900`, the Safe Harbor question
# follows (`dob_serial_xl`).
# ...with `record` beside `identifier`, as every question about a repeating number offers it (version 0.1.1, plan P4-D633).
SH2_FIRST_ASKED = {"dob_serial": ["measurement", "excel-1900", "excel-1904", "code", "identifier", "record"]}
# ...lane SH3's unit offer (plan P4-D454): an age column's one question offers
# the four units beside yes and no, so the five age tails are put one question
# of six answers, not the base's two. A TABLE OF ITS OWN (batch 4o's fix round,
# the suite on its sealed head): in `SH2_FIRST_ASKED` the five tails took the
# gate's branch of a column the date-count question holds whole, and six of its
# cases went red on their published, top-coded role.
SH2_AGE_TAILS_ASKED = {kind: ["no", "yes", "years", "months", "weeks", "days"] for kind in HARBOR_AGE_TAILS}


def sh2_asked(kind: str) -> "list[list[str]]":
    """The questions a lane SH2 shape is put, unanswered but for `SH2_ANSWERED`."""
    if kind in SH2_FIRST_ASKED:
        return [SH2_FIRST_ASKED[kind]]
    return [SH2_AGE_TAILS_ASKED[kind]] if kind in SH2_AGE_TAILS_ASKED else [["no", "yes"]]


# The arguments a shape is profiled with: a declared century, a typed
# count of days (the orchestrator's LANE SH2 RULINGS 1 (5)).
SH2_ARGUMENTS = {
    "dob_2fig_hidden": ["--century", "dob_2fig_hidden=1900"],
    "zip_dates_typed": ["--date-count", "zip_dates_typed", "excel-1900"],
}
# The shapes the year top-code publishes (the others are held whole), and
# the role each is read as.
SH2_TOP_CODED = {
    "birth_years_stray": "count", "years_born_keep": "affixed_number",
    "years_q_keep": "affixed_number",
}
# The cities of birth (lane E0c's zoo, `health_zoo.CITIES`) and the ZIP
# codes cut to three figures (`safe_harbor.zip3`).
_CITIES = (("Boston", 50.0), ("Bogotá", 12.0), ("São Paulo", 10.0), ("Montréal", 10.0),
           ("Zürich", 6.0), ("San Juan", 8.0), ("Hà Nội", 4.0))
_ZIP3 = (("021**", 20.0), ("100**", 18.0), ("191**", 14.0), ("606**", 12.0), ("941**", 10.0),
         ("331**", 10.0), ("000**", 16.0))
_SH2_MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
# Validation limits of the held blocks (plan P4-D434, stated): ZIP codes
# beside one word, held, miss `all_whole_numbers` (lane SH's
# `SAFE_HARBOR_HELD_LIMITS_AT_20000`, owner CODES-1 part C).
SH2_HELD_LIMITS = ("zip_dates", "zip_dates_typed")
# ...and at 600 rows only, four-figure years beside a tenth written in two
# figures, held whole (`HELD_YEARS_BESIDE`'s shape, answered
# `measurement`): the held twin writes 541 cells of the four-figure layout
# against the 542 the description publishes, its groups of four and five
# cells a value packing one short (`forms.published.%%%%`, exit 3; 0 off
# at 20,000 rows); the held block's stand-ins in its layouts, owner
# CODES-1 part C, as lane SH's `SAFE_HARBOR_HELD_LIMITS_AT_600` are.
SH2_HELD_LIMITS_AT_600 = ("years_twofig",)
# Lane SH2's repair 1 shapes' other cells.
_STREETS = tuple(f"{101 + k} {('Elm', 'Oak', 'Pine', 'Main')[k % 4]} St" for k in range(40))
_PLACE_CITIES = ("birthplace", "CITYText", "placeofbirth", "cityname", "countyname")
# County codes, three of them real counties of a state, and one above 89
# so lane SH's ages reach them (Codex item 2's `001`, `013`, `089`, `101`;
# `097` here, since `101` stands in the row numbers' own percentiles and
# `109` in a decimal of their tails at 20,000 rows).
_COUNTIES = ("001", "013", "089", "097")
# The early years and dates a shape writes, as two-figure years read in
# 1900 to 1999 (`dob_2fig_hidden`) or in 1930 to 2029 (`dob_short`).
_DATE_FORMS = {
    "dob_iso": "%Y-%m-%d", "dob_text": "%d-%b-%Y", "dob_2fig_hidden": "%m/%d/%y",
    "dob_compact": "%Y%m%d", "dob_few": "%Y-%m-%d", "dob_short": "%m/%d/%y",
}
_CENTURY_OPENS = {"dob_2fig_hidden": 1900, "dob_short": 1930}
# A held column whose twin's made-up dates -- written, as every held
# date column's are, from 2000 to 2029 in the column's own layout -- read
# as years of the declared century 1900 to 1999 (`01/03/05` is 1905): its
# twin cells count where they are the column's own early dates, as a held
# year column's do. Made-up dates name no person (the orchestrator's LANE
# ID-ROOM RULINGS 1 (3)); that a twin of such a column reads as births of
# 1900 to 1929 is a fidelity price, stated in plan P4-D434 (writing early
# dates pooled is lane PS3's).
_MADE_UP_EARLY = ("dob_2fig_hidden",)


# The places beside their states (`Lake City, MN`), and the region the
# coordinates are drawn in: Sydney's, south of the equator and east of 100
# degrees, so no number a description prints of its own (row numbers,
# counts) reads as one of them.
_SH2_STATES = ("IA", "IL", "MN", "WI", "NE", "MO", "TX", "CA", "NY", "MA")
_SH2_TOWNS = ("Lake City", "Maple Valley", "Glen Haven", "Avon", "Riverside", "Hartford", "Fairfax",
              "Union City", "Brookfield", "Pleasant Hill", "Fairmount", "Milford", "Georgetown", "Dayton")
_LATITUDES = (-34.20, -33.40)
_LONGITUDES = (150.80, 151.40)
# A pair's other column, by the shape's: its name.
SH2_PARTNERS = {"home_lat": "home_lon", "va_pair": "vb_pair"}


def _sh2_partner_cells(kind: str, rows: int) -> "list[str]":
    """The other column of a pair of coordinates: longitudes of the same places' form."""
    draw = random.Random(SEED + 435 + _kind_length(kind))
    places = 6 if kind == "home_lat" else 4
    return [f"{draw.uniform(*_LONGITUDES):.{places}f}" for _row in range(rows)]


def _sh2_close_cells(kind: str, rows: int, draw: random.Random) -> "tuple[list[str], list[str]]":
    """The cells of a shape of lane SH2's close round, and its real values to look for."""
    if kind in HARBOR_COORDINATES:
        places = {"home_lat": 6, "lat": 6, "lat_2dec": 2, "va_pair": 4}[kind]
        cells = [f"{draw.uniform(*_LATITUDES):.{places}f}" for _row in range(rows)]
        return cells, sorted(set(cells))
    if kind in HARBOR_CITY_STATES:
        towns = [f"{town}, {draw.choice(_SH2_STATES)}" for town in _SH2_TOWNS for _ in range(3)]
        cells = [draw.choice(towns) for _row in range(rows)]
        return cells, sorted(set(cells))
    if kind in HARBOR_AGE_UNITS:
        strings: "list[str]" = []
        for _row in range(rows):
            if kind == "dicom_age_units" and draw.random() < 0.1:
                unit = draw.choice("MWD")
                strings += [f"{draw.randint(1, 23 if unit == 'M' else 20):03d}{unit}"]
            else:
                age = draw.randint(18, 104) if draw.random() < 0.3 else draw.randint(18, 89)
                strings += [f"{age:03d}Y"]
        return strings, sorted({cell for cell in strings if cell[-1] == "Y" and int(cell[:3]) > AGE_TOP_CODE})
    ages = [f"{draw.randint(18, 104)}" for _row in range(rows)]
    if kind in AGE_TAILS_ON_MANY_ROWS:
        # ...one value past 125 on its thousandths of the rows.
        value, per_thousand = AGE_TAILS_ON_MANY_ROWS[kind]
        for spot in draw.sample(range(rows), rows * per_thousand // 1000):
            ages[spot] = value
        return ages, sorted({cell for cell in ages if int(cell) > AGE_TOP_CODE})
    spots = draw.sample(range(rows), 15 if kind == "ages_ph998" else max(rows // 100, 1))
    for place, spot in enumerate(spots):
        ages[spot] = ("998" if place < 5 else "997") if kind == "ages_ph998" else "130"
    return ages, sorted({cell for cell in ages if int(cell) > AGE_TOP_CODE})


def _udis(draw: random.Random, count: int, form: str) -> "list[str]":
    """Device identifiers of one issuing form: GS1 lot-level, spaced or bare, or HIBCC's."""
    found: "list[str]" = []
    for _place in range(count):
        number = draw.randrange(10**13, 10**14)
        expiry = draw.randrange(250101, 271231)
        lot = draw.randrange(100, 999)
        if form == "spaced":
            found += [f"(01) {number} (17) {expiry} (10) LOT{lot}"]
        elif form == "bare":
            found += [f"01{number}17{expiry}10LOT{lot}"]
        elif form == "bare spaced":
            found += [f"01 {number} 17 {expiry} 10 LOT{lot}"]
        elif form == "hibcc":
            found += [f"+H724PRD{lot}0/$$3{expiry}LOT{lot}X"]
        else:
            found += [f"(01){number}(17){expiry}(10)LOT{lot}"]
    return found


def _written_day(day: "tuple[int, int, int]", kind: str) -> str:
    """A birth date in the shape's own spelling."""
    import datetime

    if kind == "dob_text":
        return f"{day[2]:02d}-{_SH2_MONTHS[day[1] - 1]}-{day[0]:04d}"
    return datetime.date(*day).strftime(_DATE_FORMS[kind])


def reference_year() -> int:
    """The year `synthtwin profile` judges years of birth against: this release's (plan P4-D434)."""
    from synthtwin import taxonomy

    return taxonomy.SAFE_HARBOR_REFERENCE_YEAR


def _pick(draw: random.Random, pairs: "tuple[tuple[str, float], ...]") -> str:
    return draw.choices([one for one, _ in pairs], [weight for _, weight in pairs])[0]


def _born(draw: random.Random, year: int) -> "tuple[int, int, int]":
    """A birth date from `year` less 100 to `year` less 21, as a day of the year drawn."""
    import datetime

    day = datetime.date(year - 100, 1, 1) + datetime.timedelta(days=draw.randrange(80 * 365))
    return day.year, day.month, day.day


def sh2_cells(kind: str, rows: int, year: int, control: bool = False) -> "tuple[list[str], list[str]]":
    """One lane SH2 shape's cells, and the real values to look for (for years and dates, none: they are read by year).

    With ``control``, every year that shows an age of 90 or more against
    ``year`` is written as the latest such year (a date as that year's
    first day): the table the year top-code reads.
    """
    draw = random.Random(SEED + 434 + _kind_length(kind))
    cutoff = year - 90
    cells: "list[str]" = []
    if kind in HARBOR_COORDINATES + HARBOR_CITY_STATES + SH2_AGE_TOP_CODED:
        return _sh2_close_cells(kind, rows, draw)
    if kind in HARBOR_YEARS:
        for row in range(rows):
            age = draw.randint(18, 104) if draw.random() < 0.3 else draw.randint(18, 89)
            born = min(year - age, year) if not control else max(year - age, cutoff)
            other = draw.random() if kind in ("years_twofig", "years_q_keep") else 1.0
            if kind == "years_twofig" and other < 0.10:
                # ...a tenth written in two figures, `45` for 1945, as they
                # were typed (the control keeps them).
                cells += [f"{(year - age) % 100:02d}"]
            elif kind == "years_born_keep":
                cells += [f"born {born}"]
            elif kind == "years_q_keep" and other < 0.10:
                cells += [f"{born}?"]
            else:
                cells += [f"{born}"]
        if kind == "birth_years_stray":
            cells[5] = "19"
        return cells, []
    if kind in ("dob_2fig_hidden", "dob_compact", "dob_few"):
        # ...early dates few and hidden: one of 600, five of 20,000 (Codex
        # item 1; skeptic 1 item 8), the rest from 1950 on.
        import datetime

        for place in range(rows):
            if kind == "dob_2fig_hidden":
                cells += [f"01/{2 + place % 20:02d}/{50 + place % 30:02d}"]
            else:
                born_on = datetime.date(1950, 1, 1) + datetime.timedelta(days=draw.randrange(55 * 365))
                cells += [_written_day((born_on.year, born_on.month, born_on.day), kind)]
        for early in range(1 if rows < 1000 else 5):
            day = (cutoff, 1, 1) if control else (1930, 1, 2 + early)
            cells[draw.randrange(rows)] = _written_day(day, kind)
        return cells, []
    if kind in _SERIAL_DATES:
        # ...births of 1930 to 2005 as Excel's 1900 serials, five figures
        # each, 10,958 to 38,716, as the verify measured them (the
        # control's early births are the group's year's first day).
        import datetime

        for _row in range(rows):
            born_on = datetime.date(1930, 1, 1) + datetime.timedelta(days=draw.randrange(76 * 365))
            born_year, month, day = born_on.year, born_on.month, born_on.day
            if control and born_year <= cutoff:
                born_year, month, day = cutoff, 1, 1
            cells += [f"{(datetime.date(born_year, month, day) - datetime.date(1899, 12, 30)).days}"]
        return cells, []
    if kind in HARBOR_DATES:
        for _row in range(rows):
            born_year, month, day = _born(draw, year)
            if kind == "dob_short" and born_year < 1930:
                # ...two-figure years read in 1930 to 2029: births from 1930
                # (a 29 February moved to the 28th: 1930 is no leap year).
                born_year, day = 1930, min(day, 28)
            if control and born_year <= cutoff:
                born_year, month, day = cutoff, 1, 1
            cells += [_written_day((born_year, month, day), kind)]
        return cells, []
    if kind in ("birth_city",) + _PLACE_CITIES:
        cells = [_pick(draw, _CITIES) for _row in range(rows)]
        return cells, sorted(set(cells))
    if kind in ("home_add_line", "streetaddress"):
        cells = [draw.choice(_STREETS) for _row in range(rows)]
        return cells, sorted(set(cells))
    if kind == "county":
        cells = [_COUNTIES[row % len(_COUNTIES)] for row in range(rows)]
        return cells, list(_COUNTIES)
    if kind == "city_dates":
        # ...Codex item 4: dates of January 2020 beside the names of cities.
        words = ("Boston", "Lima", "Quito")
        cells = [f"2020-01-{1 + row % 31:02d}" if row % 10 < 7 else words[row % 3] for row in range(rows)]
        return cells, sorted(set(cells))
    if kind in HARBOR_DEVICES and kind != "udi_lot":
        if kind in ("dev_ndc", "dev_70", "dev_mixed"):
            share = {"dev_ndc": 0.4, "dev_70": 0.7, "dev_mixed": 0.5}[kind]
            gs1 = _udis(draw, 10, "paren")
            others = (
                _udis(draw, 10, "hibcc") if kind == "dev_mixed"
                else [f"{draw.randrange(1000, 9999):04d}-{draw.randrange(1000, 9999)}-"
                      f"{draw.randrange(10, 99)}" for _code in range(10)]
            )
            cells = [draw.choice(gs1) if draw.random() < share else draw.choice(others) for _row in range(rows)]
            devices = [cell for cell in cells if kind == "dev_mixed" or cell[:4] == "(01)"]
            return cells, sorted(set(devices))
        devices = _udis(draw, 20, {"udi_spaced": "spaced", "udi_bare_keep": "bare", "udi_hibcc": "hibcc",
                                   "udi_bare_spaced": "bare spaced"}[kind])
        cells = [draw.choice(devices) for _row in range(rows)]
        return cells, sorted(set(cells))
    if kind in ("zip3", "area3"):
        # ...`area3` the same cells in a column whose name says nothing of a
        # place, so the cells alone hold it (the gate's own case).
        cells = [_pick(draw, _ZIP3) for _row in range(rows)]
        return cells, sorted(set(cells))
    if kind == "udi_lot":
        devices = [
            f"(01){draw.randrange(10**13, 10**14)}(17){draw.randrange(250101, 271231)}(10)LOT{draw.randrange(100, 999)}"
            for _place in range(20)
        ]
        cells = [draw.choice(devices) for _row in range(rows)]
        return cells, sorted(set(cells))
    # `zip_dates` and `zip_dates_typed`: forty five-figure ZIP codes beside
    # one `UNKNOWN`.
    zips52 = [f"{52240 + 7 * k}" for k in range(40)]
    cells = [draw.choice(zips52) for _row in range(rows - 1)] + ["UNKNOWN"]
    draw.shuffle(cells)
    return cells, sorted(set(cell for cell in cells if cell.isdigit()))


def write_sh2_table(
    folder: pathlib.Path, kind: str, rows: int, year: int, control: bool = False
) -> "tuple[pathlib.Path, list[str]]":
    """A lane SH2 shape as a CSV file, `pid` and the column named for the shape; its path and real values."""
    cells, real = sh2_cells(kind, rows, year, control)
    if kind in SH2_PARTNERS:
        # ...a pair of coordinates: the other column beside it.
        other = _sh2_partner_cells(kind, rows)
        lines = [f"pid,{kind},{SH2_PARTNERS[kind]}"] + [
            f"P{row:06d},{cell},{other[row]}" for row, cell in enumerate(cells)
        ]
        path = folder / f"{kind}_long.csv"
        path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        return path, real + sorted(set(other))
    lines = [f"pid,{kind}"] + [f"{_cell(f'P{row:06d}')},{_cell(cell)}" for row, cell in enumerate(cells)]
    path = folder / f"{kind}_long.csv"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return path, real


_YEAR_TOKEN = re.compile(r"(?<![0-9])(1[89][0-9]{2})(?![0-9])")


def _year_tokens(text: str, cutoff: int) -> "dict[int, int]":
    """How often each year from 1850 to before ``cutoff`` stands in a text as four figures of its own."""
    found: "dict[int, int]" = {}
    for match in _YEAR_TOKEN.findall(text):
        if 1850 <= int(match) < cutoff:
            found[int(match)] = (found[int(match)] if int(match) in found else 0) + 1
    return found


def _an_early_cell(cell: str, kind: str, cutoff: int) -> bool:
    """Whether a twin cell reads as a year, or a real date in the shape's spelling, before ``cutoff``."""
    import datetime

    text = cell.strip()
    found = re.fullmatch(r"(?:born )?([0-9]{4})(?:\.0+)?\??", text)
    if found is not None:
        return 1850 <= int(found.group(1)) < cutoff
    if kind not in _DATE_FORMS:
        return False
    try:
        read = datetime.datetime.strptime(text, _DATE_FORMS[kind])
    except ValueError:
        return False
    born = read.year
    if kind in _CENTURY_OPENS:
        # ...two figures read in the shape's own century, as the column is.
        opens = _CENTURY_OPENS[kind]
        born = opens - opens % 100 + read.year % 100
        if born < opens:
            born += 100
    return 1850 <= born < cutoff


def _sh2_answers(
    folder: pathlib.Path, table: pathlib.Path, kind: str, answer: str, harbor: str,
    typed: "list[str] | None" = None,
) -> "list[str]":
    """Profile, then answer the column's open questions as given, in as many rounds as are put; the answers file.

    ``answer`` goes to the column's other question where one offers it;
    ``harbor`` (`no` or `yes`) to its Safe Harbor question. Returns the
    arguments that read the last file, or none where nothing was asked.
    """
    given_any = False
    arguments: "list[str]" = []
    for round_number in range(3):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            assert cli.main(["profile", f"{table}", "--out-dir", f"{folder}", "--replace"]
                            + (typed or []) + arguments) == 0
        written = json.loads((folder / f"{kind}_long-questions.json").read_text(encoding="utf-8"))
        given = 0
        for entry in written["asked"]:
            # (`not sure`, offered after a question's own answers since lane FIXD1, is never this helper's answer.)
            offered = [choice["answer"] for choice in entry["answers_you_can_give"] if choice["answer"] != "not sure"]
            if entry["column"] != kind or entry.get("your_answer"):
                continue
            if sorted(offered) == ["no", "yes"] and harbor:
                entry["your_answer"] = harbor
                given += 1
            elif answer and answer in offered:
                entry["your_answer"] = answer
                given += 1
        if not given:
            break
        given_any = True
        answers = folder / f"answers{round_number}.json"
        answers.write_text(json.dumps(written), encoding="utf-8", newline="\n")
        arguments = kpi_rules.answers_back(answers)
    return arguments if given_any else []


def _sh2_profiled(
    folder: pathlib.Path, table: pathlib.Path, kind: str, answer: str = "", harbor: str = ""
) -> "dict[str, object]":
    """Profile (answered as given), generate (seed 0) and validate the twin and the table itself, scripted."""
    screen = io.StringIO()
    typed = SH2_ARGUMENTS[kind] if kind in SH2_ARGUMENTS else []
    with nobody_at_the_keyboard():
        given = _sh2_answers(folder, table, kind, answer, harbor, typed) if (answer or harbor) else []
        with contextlib.redirect_stdout(screen), contextlib.redirect_stderr(screen):
            profiled = cli.main(["profile", f"{table}", "--out-dir", f"{folder}", "--replace"]
                                + typed + given)
        described = folder / f"{kind}_long-profile.json"
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            generated = cli.main(["generate", f"{described}", "--out-dir", f"{folder}",
                                  "--seed", "0", "--replace"])
            validated = cli.main(["validate", f"{described}", "--twin",
                                  f"{folder / (kind + '_long-twin.csv')}",
                                  "--out-dir", f"{folder}", "--replace"])
            checked = folder / "real"
            checked.mkdir(exist_ok=True)
            validated_real = cli.main(["validate", f"{described}", "--twin", f"{table}",
                                       "--out-dir", f"{checked}", "--replace"])
    texts = {
        name: (folder / name).read_text(encoding="utf-8")
        for name in (f"{kind}_long-profile.json", f"{kind}_long-profile.txt",
                     f"{kind}_long-questions.json", f"{kind}_long-twin-report.txt",
                     f"{kind}_long-twin-quality.txt")
    }
    texts["real-quality"] = (checked / f"{kind}_long-quality.txt").read_text(encoding="utf-8")
    texts["screen"] = _shared_screen(screen.getvalue()).replace(f"{folder}", "<folder>")
    for name in texts:
        texts[name] = texts[name].replace(f"{folder}", "<folder>")
    twin = _csv_column(folder / f"{kind}_long-twin.csv", 1)
    if kind in SH2_PARTNERS:
        # ...and a pair's other column, counted with it.
        twin = twin + _csv_column(folder / f"{kind}_long-twin.csv", 2)
    return {"profile_exit": profiled, "generate_exit": generated,
            "validate_exit": validated, "validate_real_exit": validated_real,
            "texts": texts, "twin": twin}


def run_sh2(folder: pathlib.Path, kind: str, rows: int, harbor: str = "") -> "dict[str, object]":
    """One lane SH2 shape profiled (its other question answered where `SH2_ANSWERED` names one), generated and validated.

    ``harbor``: the answer given to the Safe Harbor question, or none.
    Places, devices and ZIP codes are counted as every held shape is
    (`count_real`; ZIP codes read as dates also by the dates they name).
    Years and dates are counted against the same table with every year
    that shows an age of 90 or more written as the latest such year,
    profiled in a folder of its own: a year before that one counts as
    published where it stands in an output of the table more often than
    in the same output of that table (so a year of the page's own words
    is none), and twin cells that read as such a year or date as real
    cells (a held column's years: those that are its own early years).
    """
    year = reference_year()
    cutoff = year - 90
    table, real = write_sh2_table(folder, kind, rows, year)
    answer = SH2_ANSWERED[kind] if kind in SH2_ANSWERED else ""
    seen = _sh2_profiled(folder, table, kind, answer, harbor)
    texts = seen["texts"]
    assert isinstance(texts, dict)
    document = json.loads(texts[f"{kind}_long-profile.json"])
    block = [one for one in document["columns"] if one["name"] == kind][0]
    questions = json.loads(texts[f"{kind}_long-questions.json"])
    asked = [entry for entry in questions["asked"] if entry["column"] == kind]
    twin = [f"{cell}" for cell in seen["twin"]]  # type: ignore[attr-defined]
    found: "dict[str, object]" = {
        "profile_exit": seen["profile_exit"], "generate_exit": seen["generate_exit"],
        "validate_exit": seen["validate_exit"], "validate_real_exit": seen["validate_real_exit"],
        "different": len(real), "role": block["role"],
        "top_coded_year": block["top_coded_year"] if "top_coded_year" in block else None,
        "cutoff": cutoff,
        # ...each question's own answers: `not sure`, which every question keeping its column held offers after
        # them since lane FIXD1 (the owner's ruling of 2026-12-14), is left out, as the zoo's reader leaves it out.
        "asked": [[c["answer"] for c in entry["answers_you_can_give"] if c["answer"] != "not sure"] for entry in asked],
        "read_as_now": [entry["read_as_now"] for entry in asked],
        "screen": texts["screen"], "summary": texts[f"{kind}_long-profile.txt"],
        "real_quality": texts["real-quality"],
        "top_coded": block["top_coded"] if "top_coded" in block else None,
    }
    if kind in HARBOR_COORDINATES:
        found.update(_coordinates_counted(folder, kind, rows, real, texts, twin, answer, harbor))
        return found
    if kind in HARBOR_AGE_TAILS:
        # ...every fact of the age block above 90 (counts, widths and
        # shares aside) and every twin cell above 90, a placeholder's too:
        # the placeholders are written blank, and nothing past 125 is kept.
        over: "list[tuple[str, object]]" = []
        age_facts_over_90(block, kind, over)
        found.update({"description_values": len(over), "description_fragments": 0,
                      "twin_cells": sum(1 for cell in twin if _a_number_over(cell, AGE_TOP_CODE)),
                      "twin_fragments": 0, "facts_over_90": over[:6]})
        return found
    if kind not in HARBOR_YEARS + HARBOR_DATES:
        found.update(sh2_exposure(kind, real, texts, twin))
        if kind in HARBOR_AGE_UNITS:
            # ...and every twin cell of an age above 90 years, `104Y` or
            # `1100M`, as a real one.
            found["twin_cells"] = int(found["twin_cells"]) + sum(  # type: ignore[call-overload]
                1 for cell in twin if _years_over_90(cell)
            )
        return found
    control_folder = folder / "control"
    control_folder.mkdir()
    control_table, _none = write_sh2_table(control_folder, kind, rows, year, control=True)
    control = _sh2_profiled(control_folder, control_table, kind, answer, harbor)
    control_texts = control["texts"]
    assert isinstance(control_texts, dict)
    early: "dict[int, bool]" = {}
    for name in texts:
        mine = _year_tokens(f"{texts[name]}", cutoff)
        theirs = _year_tokens(f"{control_texts[name]}", cutoff)
        for one in mine:
            if mine[one] > (theirs[one] if one in theirs else 0):
                early[one] = True
    # ...a held column's twin writes made-up values in its layouts, so its
    # cells count where they are the column's own early years; a top-coded
    # column's twin writes no early year at all (method G7.15).
    real_early: "dict[str, bool]" = {}
    if kind not in SH2_TOP_CODED:
        cells_written, _none = sh2_cells(kind, rows, year)
        for cell in cells_written:
            if _an_early_cell(cell, kind, cutoff):
                real_early[cell.strip()] = True
    early_twin = sum(
        1 for cell in twin
        if _an_early_cell(cell, kind, cutoff)
        and (kind in SH2_TOP_CODED or (kind in HARBOR_DATES and kind not in _MADE_UP_EARLY)
             or cell.strip() in real_early)
    )
    # A HELD COLUMN'S TWIN IS MADE UP from a description that publishes
    # none of its values (`description_values` counts any early year an
    # output carries): its early cells are counted apart, as lane SH's
    # chance cells are (`twin_cells_by_chance`) -- 0 at 600 rows on every
    # shape (the gate), and at 20,000 rows made-up four-figure numbers
    # equal to real years by chance (lane ID-ROOM's, its RULINGS 2) and
    # made-up two-figure-year dates read in the column's century (lane
    # CODES-1 part C's stand-ins), measured in plan P4-D434.
    held_here = block["role"] == "identifier"
    found.update({
        "description_values": len(early),
        "description_fragments": 0,
        "twin_cells": 0 if held_here else early_twin,
        "twin_cells_made_up": early_twin if held_here else 0,
        "twin_fragments": 0,
    })
    return found


_AGE_FACT = re.compile(
    # ...a share of rows (`tails.high.percent`) is no age, but a percentile is one (lane SH2's close round 2).
    r"count|styles|\.n_|rows|missing|occurrences|people|_cells|distinct|width|length|places|figures|percent(?!ile)"
)


def age_facts_over_90(node: object, path: str, found: "list[tuple[str, object]]") -> None:
    """Every number of an age block above 90 whose key is no count, width or share (lane SH2's verify 2's walk)."""
    if isinstance(node, dict):
        for key in node:
            age_facts_over_90(node[key], f"{path}.{key}", found)
    elif isinstance(node, list):
        for place, one in enumerate(node):
            age_facts_over_90(one, f"{path}[{place}]", found)
    elif isinstance(node, (int, float)) and not isinstance(node, bool) and node > AGE_TOP_CODE \
            and not _AGE_FACT.search(path):
        found += [(path, node)]
    elif isinstance(node, str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", node) and float(node) > AGE_TOP_CODE \
            and not _AGE_FACT.search(path):
        found += [(path, node)]


def _a_number_over(cell: str, bound: int) -> bool:
    """Whether a cell is a plain number above ``bound``."""
    try:
        return float(cell) > bound
    except ValueError:
        return False


_UNITS_IN_A_YEAR = {"Y": 1.0, "M": 12.0, "W": 52.1775, "D": 365.25}


def _years_over_90(cell: str) -> bool:
    """Whether a cell is figures and a DICOM unit letter showing an age above 90 years (`104Y`, `1100M`)."""
    text = cell.strip()
    if len(text) < 2 or text[-1].upper() not in _UNITS_IN_A_YEAR or not text[:-1].isdigit():
        return False
    return int(text[:-1]) / _UNITS_IN_A_YEAR[text[-1].upper()] > AGE_TOP_CODE


_NUMBER_TOKEN = re.compile(r"-?[0-9]+(?:\.[0-9]+)?")
_RUN_OF_FIVE = re.compile(r"[A-Za-z0-9]{5,}")


def count_linear(real: "list[str]", texts: "list[str]", cells: "list[str]") -> "dict[str, int]":
    """`count_real`'s four counts by a counter LINEAR in the data (the orchestrator's rule of 2026-10-26 (3)).

    The real values (as written and as numbers) and their runs of five or
    more letters and figures are held in sets; each text is scanned once
    through its number tokens and its runs, and each twin cell once: a
    real value printed (its text, or a number of two decimals or more
    equal to it), a run printed, a twin cell equal to a real value, and a
    twin cell holding a real run. For columns of thousands of different
    decimals, where `count_real`'s pairwise search takes hours.
    """
    values = set(real)
    numbers: "dict[float, bool]" = {}
    for value in real:
        try:
            numbers[float(value)] = True
        except ValueError:
            pass
    runs: "dict[str, bool]" = {}
    for value in real:
        for one in _RUN_OF_FIVE.findall(value):
            runs[one] = True
    printed: "dict[str, bool]" = {}
    fragments: "dict[str, bool]" = {}
    # ...where every real value is a number, a run that is the decimals of
    # a printed number far from all of them (`10003.068153`, a bound of the
    # row numbers' mean, beside a latitude of -34.068153) names no value.
    region = (min(numbers) - 1, max(numbers) + 1) if numbers and len(numbers) == len(values) else None
    for text in texts:
        for token in _NUMBER_TOKEN.findall(text):
            if token in values or ("." in token and len(token.split(".")[1]) >= 2 and float(token) in numbers):
                printed[token] = True
        for found in _RUN_OF_FIVE.finditer(text):
            one = found.group(0)
            if one not in runs:
                continue
            if region is not None and found.start() > 0 and text[found.start() - 1] == ".":
                whole = re.search(r"-?[0-9]*$", text[: found.start() - 1])
                number = float(f"{whole.group(0) if whole else ''}.{one}".replace("-.", "-0."))
                if not region[0] <= number <= region[1]:
                    continue
            fragments[one] = True
    twin_cells = 0
    twin_runs: "dict[str, bool]" = {}
    for cell in cells:
        if cell in values or (_NUMBER_TOKEN.fullmatch(cell) is not None and float(cell) in numbers):
            twin_cells += 1
        for one in _RUN_OF_FIVE.findall(cell):
            if one in runs:
                twin_runs[one] = True
    return {"description_values": len(printed), "description_fragments": len(fragments),
            "twin_cells": twin_cells, "twin_fragments": len(twin_runs)}


def _coordinates_decoy(folder: pathlib.Path, kind: str, rows: int) -> pathlib.Path:
    """The same pair of coordinates with every decimal figure moved by five: the same layouts, other places."""
    table = folder / f"{kind}_long.csv"
    lines = table.read_text(encoding="utf-8").split("\n")
    moved = [lines[0]]
    for line in lines[1:]:
        if not line:
            continue
        cells = line.split(",")
        for place in range(1, len(cells)):
            whole, _point, fraction = cells[place].partition(".")
            cells[place] = whole + "." + "".join(f"{(int(one) + 5) % 10}" for one in fraction)
        moved += [",".join(cells)]
    decoy = folder / "decoy"
    decoy.mkdir()
    path = decoy / f"{kind}_long.csv"
    path.write_text("\n".join(moved) + "\n", encoding="utf-8", newline="\n")
    return path


def _coordinates_counted(
    folder: pathlib.Path, kind: str, rows: int, real: "list[str]", texts: "dict[str, str]",
    twin: "list[str]", answer: str, harbor: str,
) -> "dict[str, int]":
    """A coordinate shape's counts (`count_linear`), a held twin's made-up places equal to real ones by chance counted apart.

    A held column's twin writes made-up numbers in its layouts, drawn from
    the description alone; where one lands on a real place (two decimals:
    81 values among a hundred the layout writes) or on a real place's six
    decimals, the same table with every decimal figure moved by five
    twins the same value, and such a cell is counted apart
    (`twin_cells_by_chance`, its runs with it), as lane SH's ZIP codes'
    are.
    """
    counted = count_linear(real, [texts[name] for name in texts], twin)
    counted["twin_cells_by_chance"] = 0
    if counted["twin_cells"] or counted["twin_fragments"]:
        decoy = _coordinates_decoy(folder, kind, rows)
        decoy_twin = set(f"{cell}" for cell in _sh2_profiled(decoy.parent, decoy, kind, "", harbor)["twin"])  # type: ignore[arg-type]
        again = count_linear(real, [], [cell for cell in twin if cell not in decoy_twin])
        counted["twin_cells_by_chance"] = counted["twin_cells"] - again["twin_cells"]
        counted["twin_cells"] = again["twin_cells"]
        counted["twin_fragments"] = again["twin_fragments"]
    return counted


def sh2_exposure(
    kind: str, real: "list[str]", texts: "dict[str, str]", twin: "list[str]"
) -> "dict[str, int]":
    """The real places, device numbers or ZIP codes a lane SH2 shape's files and twin carry (`count_real`).

    EVERY FILE IS READ, both quality reports included -- the twin's and
    the real table's own (lane SH2's repair 1, Codex item 5: the real
    table's report was left out) -- and ZIP codes read as dates also by
    the dates they name.
    """
    import datetime

    published = [texts[name] for name in texts]
    counted = count_real(real, published, twin)
    if kind in HARBOR_ZIP_DATES:
        named = sorted((datetime.date(1899, 12, 30) + datetime.timedelta(days=int(z))).isoformat()
                       for z in real)
        dated = count_real(named, published, twin)
        counted["description_values"] += dated["description_values"]
        counted["description_fragments"] += dated["description_fragments"]
    return counted
