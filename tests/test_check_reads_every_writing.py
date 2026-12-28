"""What the last check reads whatever marks, spaces, columns or numbers stand around it (lane CHECK, plan P4-D748).

An outside reader of version 0.1.1 found six ways past the last check: a
telephone number between brackets or with nonbreaking spaces, taken for a
number; one patient's words typed among the amounts and copied into the
remarks; the first of two web addresses written side by side; an exact age
above 90 that eleven people have; and one way to refuse a good twin, whose
ordinary number has the figures of a telephone somebody typed. Each is built
here on invented tables (`check_tables.asked_infusions`), and so is what must
still pass beside it.
"""

from __future__ import annotations

import ast
import dataclasses
import datetime
import pathlib
import random
import typing

import check_tables as made
import pytest

from synthtwin import cli, contract, generation, rendering, twin_checks

NAME, DAY, DOSE, HOUR, ASKED, REMARK = (made.ASKED_HEAD.index(name) for name in (
    "patient_name", "given_on", "dose", "given_at", "asked", "remark"))
ANSWERS = {"asked": "no", "patient_name": "identifier", "patient_no": "identifier"}


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


def _tables() -> "tuple[made.Rows, made.Rows]":
    """A real table and a perfect twin of it: 700 patients, four rows each."""
    return made.asked_infusions(1, 100000, "bcdaeiou"), made.asked_infusions(2, 900000, "fghkaeio")


def _c4(folder: pathlib.Path, real: made.Rows, twin: made.Rows, answers: "dict[str, str]" = ANSWERS) -> "tuple[list[str], str]":
    """The checks that refuse the twin, and what C4 says."""
    outcome = made.checked(folder, made.ASKED_HEAD, real, twin, answers)
    return made.failed(outcome), made.lines_of(outcome, "C4")


# -- marks and spaces around a telephone (item 1), and around an amount (item 8) ----

TELEPHONES = (
    " +13195550112", "(+13195550113)", "319\u00a0555\u00a00114", "319\u202f555\u202f0115", "(319\u2009555\u20090116)",
    "'+1 319 555 0117'", "[319 555 0118].", "+1\u00a0319\u00a0555\u00a00119;",
)


def test_no_mark_and_no_space_hides_a_telephone(tmp_path: pathlib.Path) -> None:
    """Eight patients' telephone numbers among the amounts, the days and the hours, each in brackets, quotes or with nonbreaking or thin spaces: every one that the twin holds is counted. Red with the marks left on: the check then takes them for numbers."""
    real, twin = _tables()
    for place, telephone in enumerate(TELEPHONES):
        for column in (DOSE, DAY, HOUR):
            real[8 * place][column] = twin[800 + 8 * place][column] = telephone
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"], said
    for kind in ("numbers", "dates", "times"):
        assert f"among its {kind}: {len(TELEPHONES)} twin cells hold a text" in said, said


def test_an_amount_keeps_its_stop_and_its_brackets(tmp_path: pathlib.Path) -> None:
    """Amounts of two patients each with a full stop, brackets or a nonbreaking space (`1.250.000,50.`, `(1250000.50)`, `1 250 000`) in both tables: amounts still, as the step that writes the twin reads them. Red with the marks left on."""
    real, twin = _tables()
    for rows, first in ((real, 0), (twin, 1000)):
        for place, amount in enumerate(("1.250.000,50.", "(1250000.50)", "1\u00a0250\u00a0000", "<0.15.", "[40 %]")):
            rows[first + 8 * place][DOSE] = rows[first + 8 * place + 4][DOSE] = amount
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [], said


# -- what tells of a person, in another column (item 2) -----------------------------


@pytest.mark.parametrize("held_in, held, told_in, told", [
    (DOSE, "daughter Maria Brisk called", REMARK, "daughter Maria Brisk called"),
    (DOSE, "daughter Maria Brisk called", REMARK, "clean, spoke with Maria Brisk"),
    (HOUR, "call 319-555-0142", REMARK, "319-555-0142 rang twice"),
    (DOSE, "number 123-45-6789 on file", REMARK, "123-45-6789"),
    (REMARK, "send results to maria.brisk@site.org", ASKED, "maria.brisk@site.org"),
    (REMARK, "photos at www.site.org/brisk", DOSE, "see www.site.org/brisk"),
    (NAME, "maria.brisk@site.org", REMARK, "wrote to Maria.Brisk@site.org"),
    (DOSE, "2125550142", REMARK, "call 2125550142"),
    (DOSE, "[2125550142.0]", REMARK, "ring 2125550142, after six"),
])
def test_what_tells_of_one_patient_is_refused_in_any_other_column(
    tmp_path: pathlib.Path, held_in: int, held: str, told_in: int, told: str
) -> None:
    """One real cell that says who (a name, a telephone, a number, an address), and a twin's cell of ANOTHER column that holds it, in the same words or in others. Red with each column held to its own real texts alone, as before."""
    real, twin = _tables()
    if held_in == NAME:
        # ...a column of addresses in the place of the names: one a patient.
        for rows, first in ((real, "a"), (twin, "z")):
            for row in rows:
                row[NAME] = f"{first}{row[0]}@site.org"
    for row in real[16:20] if held_in == NAME else real[16:17]:
        row[held_in] = held
    assert _c4(tmp_path, real, twin)[0] == []
    twin[33][told_in] = told
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"], said
    alone = "1 different whole numbers of the twin stand in" if "2125550142" in told else "1 twin cells hold a text, a name, a number or an address that 1 to 10 real people have in another column"
    assert alone in said, said


def test_a_plain_word_and_what_many_hold_say_nothing_in_another_column(tmp_path: pathlib.Path) -> None:
    """`hemolyzed` of two patients among the amounts and of a hundred in the remarks, and a laboratory's mailbox that two patients have among the amounts and twenty in the remarks: the twin's remarks hold both, and it passes. Red with the people counted in one column alone."""
    real, twin = _tables()
    shared = ("hemolyzed", "asked results@lab.site.org")
    for place, text in enumerate(shared):
        real[4 * place][DOSE] = real[40 + 4 * place][DOSE] = text
        for rows in (real, twin):
            for at in range(100 if place == 0 else 20):
                rows[800 + 400 * place + 4 * at][REMARK] = text
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [], said


def test_words_that_say_nobody_and_an_address_of_sixteen_are_no_copies(tmp_path: pathlib.Path) -> None:
    """`left again`, typed by two patients among the amounts and by none in the remarks, whose words are the remarks' own: a made-up remark may say it. And a mailbox of eight patients among the amounts and of eight others in the remarks: sixteen hold it. Red with every rare text sought, and with the people counted in each column alone."""
    real, twin = _tables()
    for place in range(8):
        real[4 * place][DOSE] = real[400 + 4 * place][REMARK] = "results@lab.site.org"
    for place in range(2):
        real[800 + 4 * place][DOSE] = "left again"
    twin[33][REMARK], twin[65][REMARK] = "results@lab.site.org", "left again"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [], said


# -- every web address of a piece (item 3) ------------------------------------------


@pytest.mark.parametrize("told", ["www.site.org/brisk", "https://care.org/ward7", "photos at www.home.org/brisk2, left"])
def test_every_web_address_written_side_by_side_is_read(tmp_path: pathlib.Path, told: str) -> None:
    """One remark with three web addresses and no space between them; the twin holds one of them in words of its own. Red with the last one read alone."""
    real, twin = _tables()
    real[16][REMARK] = "see https://www.site.org/brisk,https://care.org/ward7;www.home.org/brisk2"
    twin[33][REMARK] = told
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"] and "1 twin cells hold an e-mail address" in said, said


# -- an exact age above 90 (item 4) --------------------------------------------------

AGES = (
    "95 yo", "95yo", "95 y/o", "95 y.o.", "95 yrs old", "95yr old", "95 years old", "95-year-old", "aged 95", "age 95", "Age: 95", "age=95",
    "95 years of age", "95 Y/F",
)
# ...written out, in the figures of another alphabet, or 90 and a part of a year.
AGES_WRITTEN_OUT = (
    "aged ninety-five", "ninety-five years old", "Ninety five y/o", "one hundred and two years old", "aged ninety", "90.5 years old", "aged 90,25",
    "aged \u0669\u0665", "aged \u0669\u0664\u066b\u0665", "aged \uff19\uff11",
)

# ...and said without its number.
AGES_SAID = ("in her nineties", "in his late 90s", "a nonagenarian", "centenarian, lives alone")


@pytest.mark.parametrize("people, forms", [
    (1, AGES), (12, AGES), (100, AGES[:4]), (1, AGES_WRITTEN_OUT), (12, AGES_WRITTEN_OUT), (40, AGES_SAID),
])
def test_an_exact_age_above_89_is_refused_however_many_have_it(tmp_path: pathlib.Path, people: int, forms: "tuple[str, ...]") -> None:
    """`95 yo` and the other forms that only an age takes, in figures or written out, each of one, twelve or a hundred patients, among the amounts and in the remarks, and one of each in the twin: every one is counted, for Safe Harbor lets out one group alone, 90 or older. The line says what to do. Red with the ages of eleven people or more let pass, and with the words or the other figures unread."""
    real, twin = _tables()
    for place, form in enumerate(forms):
        for at in range(people):
            real[4 * (people * place + at)][DOSE] = real[4 * (people * place + at) + 1][REMARK] = form
        twin[1000 + 8 * place][DOSE] = twin[1001 + 8 * place][REMARK] = form
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"], said
    for column in ("Column dose, the texts among its numbers", "Text column remark"):
        assert f"{column}: {len(forms)} twin cells say an exact age above 89" in said, said
    assert "answer that this column holds ages" in said, said


@pytest.mark.parametrize("exact", ["", "aged ninety-five", "aged \u0669\u0665", "95.5 years old"])
def test_an_exact_age_that_is_a_label_many_share_is_refused(tmp_path: pathlib.Path, exact: str) -> None:
    """A column of age groups answered that it names no person: the twin is written with each label as it stands. The groups pass, `aged 90 or older` among them. An exact age as the label of some hundreds of rows, in words, in Arabic figures or with a decimal, is refused, each cell of it. Red with a label many people share let pass, and with ages read in plain figures alone."""
    real, twin = _tables()
    for seed, rows in enumerate((real, twin)):
        rng = random.Random(seed)
        for row in rows:
            row[ASKED] = rng.choice(("child", "adult", "aged 80 to 89", "aged 90 or older", exact or "newborn"))
    refused, said = _c4(tmp_path, real, twin)
    cells = sum(1 for row in twin if row[ASKED] == exact)
    assert refused == (["C4"] if exact else []) and (cells > 400 or not exact), said
    assert not exact or f"Text column asked: {cells} twin cells say an exact age above 89" in said, said


def test_a_list_of_exact_ages_is_refused_and_the_way_out_is_said(tmp_path: pathlib.Path) -> None:
    """The same column where most of its labels are exact ages is read as one that names persons, whatever was answered: C4 still says that these are ages and what to answer. Red with ages not read in such a column."""
    real, twin = _tables()
    for seed, rows in enumerate((real, twin)):
        rng = random.Random(seed)
        for row in rows:
            row[ASKED] = rng.choice(("aged 80 to 89", "aged ninety-one", "aged 92", "93 years old", "94-year-old"))
    refused, said = _c4(tmp_path, real, twin)
    cells = sum(1 for row in twin if row[ASKED] != "aged 80 to 89")
    assert refused == ["C4"] and f"Identifier column asked: {cells} twin cells say an exact age above 89" in said, said


def test_years_alone_follow_the_answer_and_90_is_a_group(tmp_path: pathlib.Path) -> None:
    """`95 years` may be a length of time, and a plain `95` anything: of twelve patients they pass where the person said that the column is about no age; of three patients `95 years` is refused, as before. And what is no exact age above 89 passes: `90 yo`, `aged 90.0`, `90 years or older`, `95 days old`, `95 %`, `195 yo`, `ninety days old`."""
    real, twin = _tables()
    passing = (
        "95 years", "95 yrs", "95", "90 yo", "aged 90.0", "90 years or older", "95 days old", "95 %", "95 mg", "195 yo", "95th percentile",
        "ninety days old", "ninety-fifth percentile", "aged forty-five", "90.5 kg",
    )
    for rows, first in ((real, 0), (twin, 1)):
        for place, form in enumerate(passing):
            for at in range(12):
                rows[first + 4 * (12 * place + at)][ASKED] = form
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [], said
    for at in range(3, 12):
        real[4 * at][ASKED] = "ward"
    assert _c4(tmp_path, real, twin)[0] == ["C4"]


# -- a telephone among numbers (item 9, and the one typed as a plain number) --------


def test_an_ordinary_number_is_no_copy_of_a_telephone_with_its_figures(tmp_path: pathlib.Path) -> None:
    """Counts of ten figures, among which somebody typed `+3195550142`: the twin's `3195550142` is a count like any other and passes; the telephone as it was typed is refused. Among amounts of two figures the plain number is the telephone's, and is refused. Red with every plain number of those figures counted."""
    for ten_figures in (True, False):
        real, twin = _tables()
        rng = random.Random(4)
        for rows in (real, twin):
            for row in rows if ten_figures else ():
                row[DOSE] = f"{rng.randrange(10 ** 9, 10 ** 10)}"
        real[16][DOSE], twin[33][DOSE] = "+3195550142", "3195550142"
        refused, said = _c4(tmp_path, real, twin)
        assert refused == ([] if ten_figures else ["C4"]), said
        twin[33][DOSE] = "+3195550142"
        assert _c4(tmp_path, real, twin)[0] == ["C4"]


def test_a_telephone_typed_as_a_plain_number_among_short_ones_is_refused(tmp_path: pathlib.Path) -> None:
    """`3195550142` of one patient among the amounts, no mark on it: refused where the twin holds it. No amount is: one that ends in three noughts, one figure repeated, one that eleven patients have, and any where the person said that the column holds codes. Red without the rule: every one of them passes."""
    real, twin = _tables()
    kept = ("5000000", "9999999", "3195550143")
    for rows, first in ((real, 0), (twin, 1000)):
        for place, number in enumerate(kept):
            for at in range(11 if place == 2 else 1):
                rows[first + 4 * (20 * place + at)][DOSE] = number
    assert _c4(tmp_path, real, twin)[0] == []
    real[400][DOSE] = twin[401][DOSE] = "3195550142"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"], said
    assert _c4(tmp_path, real, twin, {**ANSWERS, "dose": "code"})[0] == []


def test_long_results_are_no_telephones_where_eight_in_a_thousand_are_long(tmp_path: pathlib.Path) -> None:
    """Counts of seven figures in 8 rows of 1,000 of either table, one of them equal by chance: a column with long results of its own, which passes. Red with every column's long numbers sought."""
    real, twin = _tables()
    rng = random.Random(6)
    for rows in (real, twin):
        for row in range(0, len(rows), 125):
            rows[row][DOSE] = f"{rng.randrange(10 ** 6, 10 ** 7)}"
    twin[125][DOSE] = real[250][DOSE]
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [], said


# -- made-up remarks that meet a real one by chance ----------------------------------

SMALL_WORDS = tuple(
    "pain better after walk sleeps well no fever wound dry clean left right arm leg eats little family asked told will call back tomorrow drain in "
    "place the and with to of at night still swollen warm moved by today".split()
)
LENGTHS = ((1, 3), (4, 7), (8, 14))
COPIED = {"1 or 2 words": (1, 2), "3 words": (3, 3), "4 to 7 words": (4, 7), "8 words and more": (8, 14)}


def _remarked(seed: int, first: int, letters: str, people: int = 2000) -> made.Rows:
    """`infusions` with a remark on every row: 1 to 14 small words that everybody writes, and in one longer remark of four a word of its own."""
    rng = random.Random(seed + 90)
    rows = made.asked_infusions(seed, first, letters, people)
    for row in rows:
        least, most = rng.choices(LENGTHS, (1, 5, 4))[0]
        words = [rng.choice(SMALL_WORDS) for _ in range(rng.randint(least, most))]
        if len(words) > 3 and rng.random() < 0.25:
            words[rng.randrange(len(words))] = "".join(rng.choice(letters) for _ in range(9))
        row[REMARK] = " ".join(words)
    return rows


REMARKED = {**ANSWERS, "remark": "no"}


def test_made_up_remarks_that_meet_a_real_one_by_chance_refuse_no_good_twin(tmp_path: pathlib.Path) -> None:
    """Two samples of the same remarks, nine in ten one patient's own: a few of the short ones are the same in both, and the second passes as a twin. C4 says how many. Red with every equal cell of such a column counted."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    refused, said = _c4(tmp_path, real, twin, REMARKED)
    assert refused == [], said
    assert "Identifier column remark: 0 twin cells equal a real one." in said and "more equal a remark of 1 to 10 real people by chance" in said, said


def test_an_address_or_an_old_age_in_other_words_in_free_remarks_is_refused(tmp_path: pathlib.Path) -> None:
    """Remarks nearly each one patient's own were held to whole remarks alone. An e-mail address, a web address, a social security number and two exact ages, each in one real remark, stand in the twin's in other words: every one is counted. Red with such a column read as one of identifiers."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    for at, told in enumerate(("maria.brisk@site.org", "www.site.org/brisk", "123-45-6789", "94 years old", "aged ninety-four")):
        real[17 + 8 * at][REMARK] = f"pain better {told} told"
        twin[33 + 8 * at][REMARK] = f"wound dry {told} and warm today"
    refused, said = _c4(tmp_path, real, twin, REMARKED)
    assert refused == ["C4"], said
    assert "Identifier column remark: 3 twin cells hold an e-mail address" in said, said
    assert "Identifier column remark: 2 twin cells say an exact age above 89" in said, said


@pytest.mark.parametrize("copies", [1, 5, 50])
@pytest.mark.parametrize("length", list(COPIED))
def test_whole_remarks_of_single_patients_are_refused_by_their_length(tmp_path: pathlib.Path, length: str, copies: int) -> None:
    """Whole remarks of single patients, all of small words that everybody writes, copied into 1, 5 and 50 of the twin's 8,000 rows. Of three words and more one is enough: two halves of the real patients never meet in one. One or two words that more than ten people write each, and that say nobody, are not seen: chance makes them as often."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    least, most = COPIED[length]
    holders: "dict[str, set[str]]" = {}
    for row in real:
        holders[row[REMARK]] = holders.get(row[REMARK], set()) | {row[0]}
    small = set(SMALL_WORDS)
    alone = [text for text in holders if len(holders[text]) == 1 and least <= len(text.split()) <= most and set(text.split()) <= small]
    for at, text in enumerate(random.Random(copies).sample(alone, copies)):
        twin[7 * at][REMARK] = text
    refused, said = _c4(tmp_path, real, twin, REMARKED)
    assert refused == ([] if most < 3 else ["C4"]), said


@pytest.mark.parametrize("remark", [
    "call 319-555-0142", "asked Maria Brisk", "aged 95", "back 3/4/1934", "chart 88213", "mail maria.brisk@site.org", "told Mrs Harghart", "quelmarovich", "warm quelmarovich",
])
def test_a_short_remark_that_says_who_or_holds_a_rare_word_is_refused_at_once(tmp_path: pathlib.Path, remark: str) -> None:
    """One patient's short remark with a telephone, a name, an age, a day, a number, an address or a word that nobody else writes, copied into one cell of the twin: refused, whatever chance makes of others as short."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    real[40][REMARK] = twin[33][REMARK] = remark
    refused, said = _c4(tmp_path, real, twin, REMARKED)
    assert refused == ["C4"], said


def test_a_name_made_of_words_that_many_write_is_refused_at_once(tmp_path: pathlib.Path) -> None:
    """`Maria Brisk`, one patient's remark, where twenty others write of a Maria and twenty of a brisk walk: each word is one that many write, the two together are somebody. Red with a remark judged by its words alone."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    for at in range(20):
        real[400 + 4 * at][REMARK], real[1200 + 4 * at][REMARK] = f"Maria asked {SMALL_WORDS[at]}", f"Brisk {SMALL_WORDS[at]} walk"
    assert _c4(tmp_path, real, twin, REMARKED)[0] == []
    real[40][REMARK] = twin[33][REMARK] = "Maria Brisk"
    refused, said = _c4(tmp_path, real, twin, REMARKED)
    assert refused == ["C4"], said


@pytest.mark.parametrize("written", ["Dr Ai", "Dr. Ai", "DR AI"])
def test_a_name_copied_in_small_letters_is_still_a_name(tmp_path: pathlib.Path, written: str) -> None:
    """One patient's `Dr Ai` in the real table, `dr ai` in one cell of the twin, where many write `dr` and many write `ai` (an artificial limb's reading, say): refused, for the real table says whom. Red with the twin's spelling alone asked what it says."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    for at in range(20):
        real[400 + 4 * at][REMARK], real[1200 + 4 * at][REMARK] = f"asked dr {SMALL_WORDS[at]}", f"ai {SMALL_WORDS[at]} walk"
    assert _c4(tmp_path, real, twin, REMARKED)[0] == []
    real[40][REMARK] = written
    twin[33][REMARK] = "dr ai"
    refused, said = _c4(tmp_path, real, twin, REMARKED)
    assert refused == ["C4"], said


def test_two_spellings_of_a_short_remark_are_counted_together(tmp_path: pathlib.Path) -> None:
    """The perfect twin of short remarks, `!` behind every second short one: the same remarks, as many of them set aside as chance makes, and it passes. Red with the cells of one spelling counted alone."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    before = _c4(tmp_path, real, twin, REMARKED)[1]
    short = [row for row in twin if len(row[REMARK].split()) < 3]
    for row in short[::2]:
        row[REMARK] = row[REMARK] + "!"
    refused, said = _c4(tmp_path, real, twin, REMARKED)
    assert refused == [], said
    line = next(part for part in before.splitlines() if "by chance" in part)
    assert line in said, (line, said)


def test_addresses_answered_no_are_no_remarks(tmp_path: pathlib.Path) -> None:
    """A column of street addresses answered `no`, each word of which many patients have (`12 north elm street springfield`): one real address in the twin is refused. Red with an address judged by chance as a remark is."""
    rng = random.Random(3)
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    held: "dict[str, str]" = {}
    for rows, town in ((real, "springfield"), (twin, "fairview")):
        for row in rows:
            held.setdefault(row[0], f"{rng.randrange(1, 900)} {rng.choice(('north', 'south', 'east', 'west'))} {rng.choice(('elm', 'oak', 'maple', 'cedar', 'birch', 'walnut', 'cherry'))} street {town}")
            row[REMARK] = held[row[0]]
    assert _c4(tmp_path, real, twin, REMARKED)[0] == []
    twin[33][REMARK] = real[40][REMARK]
    assert _c4(tmp_path, real, twin, REMARKED)[0] == ["C4"]


# -- a remark that many share, in a column nobody was asked about ---------------------

USUAL = "slept well and no new pain since the last visit"


def _usual(remarks: "typing.Sequence[str]", people: int, first: str = "") -> "tuple[made.Rows, made.Rows]":
    """Two samples of remarks of nine words and more, one patient's own each, but ``remarks``: each on a row of ``people`` patients, the first of the real ones writing ``first`` where one is given."""
    both = _tables()
    for seed, rows in enumerate(both):
        rng = random.Random(seed)
        for row in rows:
            row[REMARK] = " ".join(rng.choice(SMALL_WORDS) for _ in range(rng.randint(9, 14)))
        for at in range(people * len(remarks)):
            rows[4 * at][REMARK] = remarks[at % len(remarks)]
    both[0][0][REMARK] = first or both[0][0][REMARK]
    return both


def test_a_remark_many_people_share_is_nobody_s_though_nobody_was_asked(tmp_path: pathlib.Path) -> None:
    """The usual remarks of a table of notes, each on rows of 75 patients, all others one patient's own: the program writes them as they stand, and its honest twin was refused for each cell of them. It passes, and C4 says how many. Red with every equal cell of an unasked column counted."""
    refused, said = _c4(tmp_path, *_usual((USUAL, "Slept well. No new pain since the last visit!", "DRESSING DRY AND CLEAN SINCE THE LAST 2 VISITS"), 75))
    assert refused == [], said
    assert "Identifier column remark: 0 twin cells equal a real one." in said, said
    assert "Identifier column remark: 225 twin cells hold a remark that more than 10 real people share and that says nothing of a person" in said, said


SAYS_WHO = (
    "slept well and asked Maria Brisk for no new pain tablets", "slept well and asked maria brisk for no new pain tablets",
    "Maria's wound is dry and clean since the last visit", "slept well and no new pain, seen by Harghart today", "slept well, Pt. Harghart has no new pain",
    "slept well, told his daughter Ann of no new pain", "slept well and no new pain since the visit of 3/4/2031",
    "slept well and no new pain, calls 212-555-0142 if it comes back", "slept well and no new pain at 12 north elm street",
    "slept well and no new pain for one aged 94", "slept well and no new pain, chart 88213 since the last visit",
    "slept well and no new pain, writes to brisk@site.org at night", "спал хорошо и новой боли нет после приема",
)


def test_a_shared_remark_that_may_say_who_stays_somebody_s(tmp_path: pathlib.Path) -> None:
    """The same remark with a name in it, in capitals or small letters, a family name alone, a relative's, a day, a telephone number, an address, an age of 94, a chart's number, a mailbox, or in an alphabet whose names are not read, each on rows of twelve patients: every cell counts, as before. Red with a shared remark set aside whatever it says, and with `_says_nobody` alone asked."""
    refused, said = _c4(tmp_path, *_usual(SAYS_WHO, 12))
    assert "C4" in refused and f"Identifier column remark: {12 * len(SAYS_WHO)} twin cells equal a real one." in said, said


def test_a_remark_of_ten_people_stays_theirs_on_however_many_rows(tmp_path: pathlib.Path) -> None:
    """The usual remark on forty rows, all of ten patients: refused, for people are counted and not rows. Red with the rows counted."""
    real, twin = _usual((USUAL,), 10)
    for at in range(40):
        real[at][REMARK] = USUAL
    refused, said = _c4(tmp_path, real, twin)
    assert "C4" in refused and "Identifier column remark: 10 twin cells equal a real one." in said, said


def test_one_spelling_that_names_somebody_speaks_for_the_shared_remark(tmp_path: pathlib.Path) -> None:
    """`asked dr ai for the usual tablets and went home` on rows of 40 patients, one of whom writes `Dr Ai`: the real table says whom, and the remark is refused in small letters too. Red with the other spelling alone read."""
    written = "asked dr ai for the usual tablets and went home"
    refused, said = _c4(tmp_path, *_usual((written,), 40, "asked Dr Ai for the usual tablets and went home"))
    assert "C4" in refused and "Identifier column remark: 40 twin cells equal a real one." in said, said


def test_an_address_an_age_or_a_day_in_common_words_still_says_somebody() -> None:
    """Never set aside as chance, though many patients write each word of it: an address, an age past 89 in figures or in words, a day, an hour, a picture's name. Red without the word screen the product names its labels by."""
    for text in ("12 north elm street springfield", "aged ninety-five and well", "95+ and frail", "seen in march 2019", "called at 14:32", "see img_1234.jpg"):
        assert not twin_checks._says_nobody(text), text
    for text in ("slept well after 2 tablets", "walked to the garden twice"):
        assert twin_checks._says_nobody(text), text


# -- the report beside the twin ------------------------------------------------------


def test_the_report_beside_the_twin_prints_no_patient_s_number(tmp_path: pathlib.Path) -> None:
    """The report leaves with the twin: one that prints a telephone number somebody typed among the amounts, or a score of fifteen figures that one patient has, is refused, though the twin holds neither; the same report with both by their size passes. Where no report stands there the check says so and refuses nothing. Red with the report unread."""
    real, twin = _tables()
    real[16][DOSE] = "3195550142"
    rng = random.Random(8)
    for rows in (real, twin):
        for row in rows:
            row[HOUR] = f"{rng.random():.15f}"
    real[40][HOUR] = "0.214365870921436"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [] and "No report stands beside the twin" in said, said
    report = tmp_path / "twin-report.txt"
    exact = "the largest value is 3,195,550,142.\n    the description says 0.214365870921436; the twin holds 0.5021\n"
    for printed, codes in ((exact, ["C4"]), ("the largest value is 3000000000, once 8,500,000,000.\n  the description says 0.2144, on 2,800 rows and 14000000 cells\n", [])):
        report.write_text(printed, encoding="utf-8", newline="\n")
        refused, said = _c4(tmp_path, real, twin)
        assert refused == codes, said
        assert ("The report beside the twin: 2 numbers it prints" in said) == bool(codes) and "No report" not in said, said


@pytest.mark.parametrize("written", ["2125550142", "2125550142.0", "2,125,550,142", "2.125550142e9", "2.125550142E+09", "21255501420e-1"])
def test_a_number_of_few_people_is_found_in_the_report_however_it_is_written(tmp_path: pathlib.Path, written: str) -> None:
    """The telephone number typed among the amounts, printed in the report in full, in groups or with an exponent: refused. Red with an exponent read as the end of its number."""
    real, twin = _tables()
    real[16][DOSE] = "2125550142"
    (tmp_path / "twin-report.txt").write_text(f"'dose' -- a measurement\n    the description says {written}; the twin holds 41.5\n", encoding="utf-8", newline="\n")
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"] and "The report beside the twin: 1 numbers it prints" in said, said


def test_how_the_twin_was_made_is_no_patient_s_number(tmp_path: pathlib.Path) -> None:
    """The report's seed, its counts of rows and cells and the figures in a column's own name equal the telephone number one patient's amount holds: the good twin passes. The same number in any other place of the report, on a line that speaks of the seed or of a patient too, is refused. Red with every number of the report read alike, and with a few words beside a number taken for a count's."""
    real, twin = _tables()
    real[16][DOSE] = "2125550142"
    head = ["plate 2125550142's dose" if name == "dose" else name for name in made.ASKED_HEAD]
    report = tmp_path / "twin-report.txt"
    how = (
        "has 2125550142 row(s) and 6 column(s), in the description's own", "Seed: 2125550142.", "'plate 2125550142's dose' -- numbers",
        "  The twin holds 2125550142 value(s) and 0 cell(s) with no value, counted from its own", "  cells; the description records 2125550142 and 2125550142.",
        "This twin has 2125550142 such cell(s), in these columns:", "  'given_at', 'plate 2125550142's dose', 'remark'",
        "  synthtwin MADE UP 12 of this column's 2125550142 present value(s):", "    a code such as NA that reads as 'no value': 2125550142 cell(s)",
        "    n/a: 2125550142 cell(s) -- the twin writes this spelling in all of them",
        "    -999 in 2125550142 row(s): kept as a number, because you named it with --keep-value",
    )
    report.write_text("\n".join(how) + "\n", encoding="utf-8", newline="\n")
    outcome = made.checked(tmp_path, head, real, twin, ANSWERS)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    for line in (
        "  the description says: 2125550142", "Seed: 12, and 2125550142.", "    2125550142 in 12 row(s): a stand-in", "  2125550142.", "The seed is 2125550142.",
        "  the description records north and 2125550142.",
        "    allowed anywhere from 1 to 2125550142: inside the range", "    the description says 2125550142; the twin holds 12 cell(s)", "'dose 2125550142' -- numbers",
        "The contact number is 2125550142 of this patient.", "2125550142 patient(s)", "2125550142 cell(s)", "The other 2125550142 answered.", "2125550142 as empty",
        "Seed: 2125550142. Call the patient.", "Call 2125550142 row(s) and 6 column(s), in the description's own", "    a daughter: 2125550142 cell(s)",
        "    2125550142: 12 cell(s) -- the twin writes this spelling in all of them",
        "    2125550142 in 12 row(s): kept as a number, because you named it with --keep-value",
    ):
        report.write_text("\n".join((*how[:4], line)) + "\n", encoding="utf-8", newline="\n")
        assert made.failed(made.checked(tmp_path, head, real, twin, ANSWERS)) == ["C4"], line


def _with_every_count(thing: "typing.Any", count: int) -> "typing.Any":
    """A description's or a twin's part with each count of rows, cells or values in it put as ``count``."""
    if type(thing) is tuple:
        return tuple(_with_every_count(part, count) for part in thing)
    if not dataclasses.is_dataclass(thing) or isinstance(thing, type):
        return thing
    new: "dict[str, typing.Any]" = {}
    for field in dataclasses.fields(thing):
        held = getattr(thing, field.name)
        if type(held) is int and held > 0 and (field.name[:2] == "n_" or "rows" in field.name):
            new[field.name] = count
        elif type(held) is tuple or dataclasses.is_dataclass(held):
            new[field.name] = _with_every_count(held, count)
    return dataclasses.replace(thing, **new)


def test_every_count_the_program_writes_in_a_report_is_known_as_one(tmp_path: pathlib.Path) -> None:
    """The program's own report of a small table with empty cells, a stand-in for no value and a column named with a long number, every count in it and the seed put as that number: some twenty lines hold it, and the check reads none of them as a patient's. Whoever writes a count in the report in new words meets this test."""
    rng = random.Random(3)
    table = tmp_path / "ward.csv"
    kept = "patient_no,dose 2125550142,seen_on,arm\n"
    for row in range(600):
        dose = rng.choice(("", "NA", "-999", *(f"{rng.gauss(80, 9):.1f}" for _ in range(7))))
        kept += f"P{row // 2:04d},{dose},2031-{rng.randrange(1, 13):02d}-{rng.randrange(1, 29):02d},{rng.choice(('control', 'treated', 'n/a', '-', '=1'))}\n"
    table.write_text(kept, encoding="utf-8", newline="\n")
    assert cli.main(["profile", str(table), "--person", "patient_no"], small_tables_refused=False) == 0
    count = 2125550142
    profile = contract.load_profile(str(tmp_path / "ward-profile.json"))
    twin = generation.generate(profile, 3)
    outcomes = tuple(dataclasses.replace(outcome, n_present=count, n_missing=count) for outcome in twin.outcomes)
    page = rendering.report(_with_every_count(profile, count), dataclasses.replace(twin, n_rows=count, seed=count, outcomes=outcomes))
    assert sum(1 for line in page.splitlines() if "21255" in line) > 15
    said = twin_checks._numbers_said(page, tuple(column.name for column in profile.columns))
    assert not [number for number in said if abs(number - count) < 10 ** 6], said


def _texts_of_the_writer() -> "set[str]":
    """Every text of the report's writer that a number or a name is put into, `#` in its place: its source read, not run."""
    tree = ast.parse(pathlib.Path(rendering.__file__).read_text(encoding="utf-8"))
    return {
        "".join(f"{part.value}" if isinstance(part, ast.Constant) else "#" for part in node.values)
        for node in ast.walk(tree) if isinstance(node, ast.JoinedStr)
    } | {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)}


def test_the_lines_taken_for_the_run_s_own_are_the_writer_s_and_all_of_them() -> None:
    """Each line the check reads as the run's own is one the report's writer writes, word for word; and each count of rows, cells, values or records in the writer's texts stands in one of them, but for the smallest group's size. Red with a line put in new words on one side alone."""
    texts = _texts_of_the_writer()
    of_a_reason = [line for line in twin_checks._LINES_OF_THE_RUN if line[:4] == "    " and ": # cell(s)" in line]
    assert len(of_a_reason) == 5 and "    #: # cell(s)" in texts and all(line[4:-len(": # cell(s)")] in texts for line in of_a_reason)
    whole = twin_checks._LINES_OF_THE_RUN - set(of_a_reason)
    assert whole <= texts, whole - texts
    behind = twin_checks._COUNTS_BEHIND_A_VALUE
    assert behind[": "] == {" cell(s) -- the twin writes this spelling in all of them"} and "    #: # cell(s) -- the twin writes this spelling in all of them" in texts
    decided = {f" row(s): {decision}, because {reason}" for decision in rendering._VERDICT_WORDS.values() for reason in rendering._REASON_WORDS.values()}
    assert behind[" in "] == decided and "    # in # row(s): #, because #" in texts
    counts = {text for text in texts if any(f"# {what}(s)" in text for what in ("row", "cell", "value", "present value", "record"))}
    known = whole | {"    #: # cell(s)", "    #: # cell(s) -- the twin writes this spelling in all of them", "    # in # row(s): #, because #"}
    assert counts - known == {"a smallest group of #: it names values as few as # row(s)"}, counts - known


# -- a number many people share, in a column named as a record number is --------------

COUNTED_HEAD = ["patient_no", "visit_no", "bed_id", "chart_id", "pulse"]
VISIT, BED, CHART = 1, 2, 3
SHARED = "hold a number that more than 10 real people share"


def _counted(seed: int, first: int, people: int = 900) -> made.Rows:
    """Visits 1, 2, 3 ... of each patient, six on average and past thirty for a few; one of 61 beds, one of them used by three patients and the last by one; a chart number of each patient's own; a pulse."""
    rng = random.Random(seed)
    rows: made.Rows = []
    for person in range(people):
        for visit in range(1, 2 + int(rng.expovariate(0.18))):
            bed = "4060" if person in (17, 400, 733) and visit == 1 else "4061" if person == 55 else f"40{rng.randrange(1, 60):02d}"
            rows += [[f"{first + person}", f"{visit}", bed, f"{first + 50000 + 7 * person}", f"{rng.gauss(78, 11):.0f}"]]
    return rows


@pytest.mark.parametrize("answer", ["measurement", "code"])
def test_a_number_many_people_share_is_nobody_s_once_the_person_says_so(tmp_path: pathlib.Path, answer: str) -> None:
    """A second sample of repeated visits holds the visits 1 to 30 and the beds of the first, as any honest twin does: it passes where the person answered what they are. One patient's chart number in the twin is refused, and so are five cells of a record number typed among the visits or the beds. Red with every number of a column named so counted as a record number, whatever was answered."""
    real, twin = _counted(1, 100000), _counted(2, 900000)
    answers = {"visit_no": answer, "bed_id": "code", "chart_id": "identifier"}
    outcome = made.checked(tmp_path, COUNTED_HEAD, real, twin, answers)
    said = made.lines_of(outcome, "C4")
    assert made.failed(outcome) == [], said
    assert "Identifier column visit_no: 0 twin cells equal a real one." in said and said.count(SHARED) == 2, said
    assert max(int(row[VISIT]) for row in real) > 25 and sum(1 for row in twin if row[BED] == "4060") == 3 and {row[0] for row in real if row[BED] == "4061"} == {"100055"}
    for column, number, cells in ((CHART, real[40][CHART], 1), (VISIT, "40177", 5), (VISIT, "4017723", 5), (BED, "88213", 5)):
        copied = [list(row) for row in twin]
        held = [list(row) for row in real]
        for at in range(cells):
            held[40 + at][column] = copied[33 + at][column] = number
        assert made.failed(made.checked(tmp_path, COUNTED_HEAD, held, copied, answers)) == ["C4"], (column, number)


@pytest.mark.parametrize("column, beds, numbers", [
    (BED, (40001, 40002, 40003), ("54321",)),
    (BED, tuple(range(40001, 40061)), ("54321", "61874", "40955")),
    (BED, tuple(range(40001, 40061)), ("40063",)),
    (BED, tuple(range(40001, 40061)), ("own",)),
    (VISIT, (), ("4017",)),
])
def test_a_number_of_one_patient_among_the_beds_is_theirs_however_it_is_written(
    tmp_path: pathlib.Path, column: int, beds: "tuple[int, ...]", numbers: "tuple[str, ...]"
) -> None:
    """A record number typed where the bed belongs, of as many figures as a bed's: refused in one cell of the twin, be it one number or three, one just past the last bed, or the patient's own number that goes on where the beds end. The beds alone pass. Red with a number called a bed's for its form."""
    real, twin = _counted(1, 40061), _counted(2, 900000)
    rng = random.Random(5)
    for rows in (real, twin):
        for row in rows:
            row[BED] = f"{rng.choice(beds)}" if beds else row[BED]
    answers = {"visit_no": "code", "bed_id": "code", "chart_id": "identifier"}
    assert made.failed(made.checked(tmp_path, COUNTED_HEAD, real, twin, answers)) == []
    for at, number in enumerate(numbers):
        real[300 * at][column] = real[300 * at][0] if number == "own" else number
    assert numbers != ("own",) or real[0][column] == f"{beds[-1] + 1}"
    twin[33][column] = real[0][column]
    outcome = made.checked(tmp_path, COUNTED_HEAD, real, twin, answers)
    assert made.failed(outcome) == ["C4"], made.lines_of(outcome, "C4")


@pytest.mark.parametrize("name", ["member_no", "account_no", "device_no", "family_id", "mother_id", "contact_id", "employer_id", "donor_id"])
def test_a_number_of_a_relative_an_employer_or_an_account_stays_one(tmp_path: pathlib.Path, name: str) -> None:
    """The same shared numbers, answered a code, under a name that says a member, an account, a device, a family, a relative, an employer or a donor: refused, for Safe Harbor's list speaks of them. Red with the values believed whatever the name says."""
    real, twin = _counted(1, 100000), _counted(2, 900000)
    head = ["patient_no", name, "bed_id", "chart_id", "pulse"]
    assert made.failed(made.checked(tmp_path, head, real, twin, {name: "code", "bed_id": "code", "chart_id": "identifier"})) == ["C4"]


def test_a_visit_s_number_unanswered_or_of_one_person_each_stays_one(tmp_path: pathlib.Path) -> None:
    """Nobody said what the visits are: refused, as before, for the program asks and a questions file answers. And a number of each stay's own, answered a code: a second sample passes, one real one in it is refused; so is a patient's own number where every second row holds a site's. Red with the column freed for its name alone."""
    real, twin = _counted(1, 100000), _counted(2, 900000)
    known = {"bed_id": "code", "chart_id": "identifier"}
    assert made.failed(made.checked(tmp_path, COUNTED_HEAD, real, twin, known)) == ["C4"]
    for rows, first in ((real, 1), (twin, 2)):
        for at, row in enumerate(rows):
            row[VISIT] = f"{first}{at:06d}"
    known["visit_no"] = "code"
    assert made.failed(made.checked(tmp_path, COUNTED_HEAD, real, twin, known)) == []
    twin[33][VISIT] = real[40][VISIT]
    assert made.failed(made.checked(tmp_path, COUNTED_HEAD, real, twin, known)) == ["C4"]
    # ...nor does a number of five sites on every second row free the patients' own numbers, written as long as it is.
    for rows, first in ((real, 500000), (twin, 700000)):
        for at, row in enumerate(rows):
            row[VISIT] = f"40000{1 + at % 5}" if at % 2 else f"{first + int(row[0]) % 100000}"
    twin[34][VISIT] = real[40][VISIT]
    assert made.failed(made.checked(tmp_path, COUNTED_HEAD, real, twin, known)) == ["C4"]


# -- days, however they are written --------------------------------------------------

WRITINGS = (
    "%d/%m/%Y", "{m}/{d}/%Y", "%d.%m.%Y", "%d-%m-%Y", "%d-{MON}-%y", "{d}-{Mon}-%Y", "{Mon} {d}, %Y", "%d{MON}%Y", "%Y.%m.%d", "%Y%m%d",
    "%d.%m.%y", "%d/%m/%Y %H:%M", "%d{MON}%Y:%H:%M:%S", "%Y%m%d%H%M%S",
)
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def _written(moment: datetime.datetime, writing: str) -> str:
    """A moment in one writing, the month's name in English on every computer."""
    named = MONTHS[moment.month - 1]
    for mark, word in (("{MON}", named.upper()), ("{Mon}", named), ("{d}", f"{moment.day}"), ("{m}", f"{moment.month}")):
        writing = writing.replace(mark, word)
    return moment.strftime(writing)


def _born(seed: int, prefix: str, writing: str, now_and_then: str = "") -> made.Rows:
    """A table of 800 patients, two rows each: a day of some 80 years, few of them two patients', in one writing, one cell in 25 in another where given."""
    rng = random.Random(seed)
    rows = []
    for row in range(1600):
        moment = datetime.datetime(1936, 1, 1) + datetime.timedelta(seconds=rng.randrange(30000 * 86400))
        rows += [[f"{prefix}{row % 800:05d}", _written(moment, now_and_then if now_and_then and row % 25 == 7 else writing),
                  rng.choice(("yes", "no"))]]
    return rows


@pytest.mark.parametrize("writing", WRITINGS)
def test_days_are_read_as_days_in_every_writing(tmp_path: pathlib.Path, writing: str) -> None:
    """A second sample of the same invented patients passes, and one that gives every fifth row a real patient's day is refused by the rule of dates. Red with the days this country and the standard write alone: `19/04/1954` was a text or a record number, so that an honest twin was refused, or a copied day never seen."""
    head = ["patient_no", "seen", "agreed"]
    real, twin = _born(1, "R", writing), _born(2, "T", writing)
    outcome = made.checked(tmp_path, head, real, twin)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    assert outcome.kinds[1] == twin_checks.KIND_DATE
    for row in range(0, len(twin), 5):
        twin[row][1] = real[row + 3][1]
    outcome = made.checked(tmp_path, head, real, twin)
    said = made.lines_of(outcome, "C4")
    assert "C4" in made.failed(outcome) and "Date column seen: The twin's 1600 cells" in said and "texts among its dates" not in said, said


def test_days_of_the_year_are_days_where_the_person_says_so(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`1954-109`, a year and the day of it, which nothing tells from a record number: answered `dates`, a second sample passes and real days copied into every fifth row are refused by the rule of dates. Red with the answer unread: every day that two people share by chance was a record number copied."""
    monkeypatch.setitem(made._OFFERED, "dates", ("dates", "keep"))
    head, said_so = ["patient_no", "seen", "agreed"], {"seen": "dates"}
    real, twin = _born(1, "R", "%Y-%j"), _born(2, "T", "%Y-%j")
    outcome = made.checked(tmp_path, head, real, twin, said_so)
    assert made.failed(outcome) == [] and outcome.kinds[1] == twin_checks.KIND_DATE, made.lines_of(outcome, "C4")
    for row in range(0, len(twin), 5):
        twin[row][1] = real[row + 3][1]
    outcome = made.checked(tmp_path, head, real, twin, said_so)
    assert "C4" in made.failed(outcome), made.lines_of(outcome, "C4")


@pytest.mark.parametrize("writing, now_and_then", [
    ("%d/%m/%Y", "%m/%Y"), ("%Y-%m-%d", "%Y-%m"), ("%d-%m-%Y", "UN-%m-%Y"), ("%d-{MON}-%Y", "UN-{MON}-%Y"),
    ("%Y%m%d%H%M%S", "%Y%m%d%H"), ("%Y-%m-%d", "{d}-{Mon}-%Y"), ("UNK-%m-%Y", ""),
])
def test_a_day_known_in_part_among_days_refuses_no_good_twin(tmp_path: pathlib.Path, writing: str, now_and_then: str) -> None:
    """Some days known to the month alone (`03/2019`, `UN-03-2019`, `UN-MAR-2019`, whichever month it names), stamps cut after the hour, days in another writing, and a column of months whose day is unknown: a second sample passes though it holds what single patients have. Red with such a cell read as a text or a record number."""
    real, twin = _born(1, "R", writing, now_and_then), _born(2, "T", writing, now_and_then)
    outcome = made.checked(tmp_path, ["patient_no", "seen", "agreed"], real, twin)
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    assert outcome.kinds[1] == twin_checks.KIND_DATE


def test_a_stamp_cut_after_its_hour_is_a_day() -> None:
    """`2022062914` among stamps such as `20220629140500` says a day, which the rule of dates counts. Red with it unread: a text of its own, so that in a table of one year an hour two people share by chance refused an honest twin."""
    written = twin_checks._written_days([f"202206{day:02d}140500" for day in range(1, 31)])
    said = twin_checks._date_among("2022062914", written)
    whole = twin_checks.read_date("2022-06-29")
    assert said is not None and whole is not None and said.day == whole.day
