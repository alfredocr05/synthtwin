"""Two words that few people write near each other: a full name in a made-up remark refuses the twin (version 0.1.1, plan P4-D755).

`Maria` stands in the remarks of fifteen patients and `Brisk` in those of fifteen, `Maria Brisk` in those of three: a
twin made of the words that many patients write held the full name, and the last check, which knew a name in a remark by
its title, by a relative's word before it or by the whole remark, let it leave. Every table here is invented, from a seed
(`check_tables.asked_infusions`); its remarks are answered as naming nobody, as a person who has not seen the names answers.
"""

from __future__ import annotations

import pathlib
import random

import check_tables as made
import pytest

from synthtwin import inside_text, twin_checks

REMARK = made.ASKED_HEAD.index("remark")
ANSWERS = {"asked": "no", "patient_name": "identifier", "patient_no": "identifier", "remark": "no"}
SMALL_WORDS = tuple(
    "pain better after walk sleeps well no fever wound dry clean left right arm leg eats little family asked told will call back tomorrow drain in "
    "place the and with to of at night still swollen warm moved by today".split()
)
GIVEN = ("Maria", "Quillon", "Linda", "Torvald", "Susan", "Wendel")
FAMILY = ("Brisk", "Harghart", "Velmark", "Oakwick", "Dunstead", "Morgate")
# ...the first of the patients whose remarks a test writes itself: before them stand those with the names below.
FREE = 600


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    """...and the words of 1,000 rows held at once: a table of 6,000 is read in six parts, whose people and times add up."""
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)
    monkeypatch.setattr(twin_checks, "_ROWS_AT_ONCE", 1000)


def _remarked(seed: int, first: int, letters: str, people: int = 1500) -> made.Rows:
    """`asked_infusions`, four rows a patient, with a remark of 5 to 12 small words that everybody writes on every row."""
    rng = random.Random(seed + 90)
    rows = made.asked_infusions(seed, first, letters, people)
    for row in rows:
        row[REMARK] = " ".join(rng.choice(SMALL_WORDS) for _ in range(rng.randint(5, 12)))
    return rows


def _tables() -> "tuple[made.Rows, made.Rows]":
    """A real table and an honest twin of it. In the real one each given name stands beside five of the six family names, each
    full name in the remarks of three patients: each word is fifteen patients'. The twin writes the same names one at a time, and the
    six full names nobody has, each on five of its patients."""
    real, twin = _remarked(1, 100000, "bcdaeiou"), _remarked(2, 900000, "fghkaeio")
    pairs = [(given, family) for at, given in enumerate(GIVEN) for to, family in enumerate(FAMILY) if at != to]
    for at, (given, family) in enumerate(pairs * 3):
        real[4 * at][REMARK] = f"asked {given} {family} today"
        twin[4 * at][REMARK], twin[4 * at + 1][REMARK] = f"asked {given} today still warm", f"{family} told by night"
    for at in range(30):
        twin[4 * (100 + at)][REMARK] = f"asked {GIVEN[at % 6]} {FAMILY[at % 6]} today"
    return real, twin


def _share(real: made.Rows, twin: made.Rows, words: int) -> None:
    """In place of every remark that names nobody, one of 150 texts of so many words that patients share: a column of names of things, as the check reads it."""
    texts = sorted({" ".join(row[REMARK].split()[:words]) for row in real[2000:]})[:150]
    for rows in (real, twin):
        for at, row in enumerate(rows):
            if not set(row[REMARK].split()) & set(GIVEN + FAMILY):
                row[REMARK] = texts[at % 150]


def _c4(folder: pathlib.Path, real: made.Rows, twin: made.Rows, answers: "dict[str, str]" = ANSWERS) -> "tuple[list[str], str]":
    """The checks that refuse the twin, and what C4 says."""
    outcome = made.checked(folder, made.ASKED_HEAD, real, twin, answers)
    return made.failed(outcome), made.lines_of(outcome, "C4")


def _said(times: int, pairs: int) -> str:
    return (f"column remark: {times} times two words stand near each other in the twin that only 1 to 10 real people write near each "
            f"other, though more people write each of them ({pairs} different pairs)")


def test_names_written_one_at_a_time_and_names_nobody_has_pass(tmp_path: pathlib.Path) -> None:
    """The honest twin of `_tables`. Red where a pair is counted that no real patient writes."""
    refused, said = _c4(tmp_path, *_tables())
    assert refused == [], said
    assert "near each other" not in said


@pytest.mark.parametrize("name", [
    "Maria Harghart", "maria harghart", "MARIA HARGHART", "Harghart Maria", "Harghart, Maria", "Maria  Harghart", "Maria\nHarghart",
    "Maria\u00a0Harghart", "Maria-Harghart", "Maria - Harghart", "Maria (Harghart)", "Maria J Harghart", "Maria J. Harghart", "Maria O'Harghart",
    "Maria de la Harghart", "Maria van der Harghart", "Maria Linda Harghart", "maria.harghart", "Harghart: Maria",
])
def test_the_full_name_of_three_patients_is_refused_however_it_is_written(tmp_path: pathlib.Path, name: str) -> None:
    """One remark of the twin holds the given name and the family name that three real patients write near each other, in words of its
    own: refused, by one line with the column and two counts and no word of the remark. Red without the rule: every one of them passes."""
    real, twin = _tables()
    twin[4 * FREE][REMARK] = f"sleeps well {name} by night"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"], said
    assert _said(1, 1) in said, said
    assert "harghart" not in said.lower() and "maria" not in said.lower()


def test_each_time_is_counted_and_each_pair_once(tmp_path: pathlib.Path) -> None:
    """Two full names, one of them in three remarks of the twin, once twice in one: four times and two pairs. Red where remarks are counted, or pairs."""
    real, twin = _tables()
    for at, told in enumerate(("sleeps Maria Harghart", "eats Maria Harghart well Maria Velmark", "little Harghart Maria by night")):
        twin[4 * (FREE + at)][REMARK] = told
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ["C4"] and _said(4, 2) in said, said


@pytest.mark.parametrize("between, near", [
    (" J ", True), (" de la ", True), (", ", True), (" one two ", True), (" one two three ", False),
])
def test_the_real_words_are_near_each_other_up_to_two_words_between(tmp_path: pathlib.Path, between: str, near: bool) -> None:
    """Three patients whose remark holds the two words with something between: a twin that writes them side by side is refused, and
    passes where the real two stand with three words between. Red where only real words side by side are counted, and where any two of a remark are."""
    real, twin = _tables()
    for at in range(3):
        real[4 * (FREE + at)][REMARK] = f"asked Maria{between}Brisk today"
    twin[4 * FREE][REMARK] = "sleeps well Maria Brisk by night"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == (["C4"] if near else []), said


@pytest.mark.parametrize("told, near", [
    ("Maria told Harghart", False), ("Maria not Harghart", True), ("Maria... Harghart", True), ("Maria ( J. ) Harghart", True), ("Maria [ \"J.\" ] - Harghart", True), ("Maria at home. Harghart", False),
])
def test_the_twins_words_are_near_each_other_past_short_words_alone(tmp_path: pathlib.Path, told: str, near: bool) -> None:
    """A word is asked of the one before it and, past words of up to three letters, of those before these, whatever marks stand between
    (plan P4-D770): what the writer of the twin asks. A made-up remark of ten words holds many words of one real remark
    further apart. Red with every two words of the twin's remark asked."""
    real, twin = _tables()
    twin[4 * FREE][REMARK] = f"sleeps well {told} by night"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == (["C4"] if near else []), said


@pytest.mark.parametrize("people, rows, kept", [(10, 10, False), (11, 11, True), (1, 40, False)])
def test_a_pair_is_kept_from_eleven_people_on_and_not_from_eleven_rows(tmp_path: pathlib.Path, people: int, rows: int, kept: bool) -> None:
    """`Maria Brisk` in the remarks of ten patients is refused and of eleven it passes; of one patient with forty remarks it is
    refused. Red with the rows counted, and with the floor one lower or one higher."""
    real, twin = _tables()
    for at in range(rows):
        place = 4 * (FREE + at % people)
        real[place + (at // people) % 4][REMARK] = "asked Maria Brisk today"
        if people == 1:
            real += [[*real[place]]]
    twin[4 * FREE][REMARK] = "sleeps well Maria Brisk by night"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == ([] if kept else ["C4"]), said


def test_a_pair_with_a_rare_word_or_a_word_of_two_letters_is_not_of_this_rule(tmp_path: pathlib.Path) -> None:
    """`zorvex wound` of two patients, where nobody else writes the first word, and `ng wound`, where twenty patients write `ng` beside
    other words: a made-up word of the twin meets both by chance. Red with every pair of few people counted."""
    real, twin = _tables()
    for at in range(20):
        real[4 * (FREE + at)][REMARK] = "ng tube still in place"
    for at, told in enumerate(("zorvex wound still dry", "ng wound still dry")):
        real[4 * (FREE + 30 + at)][REMARK] = real[4 * (FREE + 40 + at)][REMARK] = told
        twin[4 * (FREE + at)][REMARK] = told + " and clean"
    refused, said = _c4(tmp_path, real, twin)
    assert refused == [], said


def test_remarks_nobody_was_asked_about_and_texts_that_many_share_are_read_too(tmp_path: pathlib.Path) -> None:
    """The same name in a column of remarks with no answer at all, and in one of 150 short texts that patients share: refused in both. Red
    with only the answered remarks read."""
    for answers, shared in (({name: ANSWERS[name] for name in ANSWERS if name != "remark"}, False), (ANSWERS, True)):
        real, twin = _tables()
        if shared:
            _share(real, twin, 3)
        assert _c4(tmp_path, real, twin, answers)[0] == []
        twin[4 * FREE][REMARK] = "sleeps well Maria Harghart by night"
        refused, said = _c4(tmp_path, real, twin, answers)
        assert refused == ["C4"] and _said(1, 1) in said, said


def test_the_check_and_the_writer_of_the_twin_read_near_words_alike() -> None:
    """The words near each other of random texts, a real one's and a made-up one's: those of `inside_text.words_near` that have three
    letters or more, both by the check's own quick way. Red where a piece is counted too many or too few, or where one of the two rules moves alone."""
    draw = random.Random(11)
    pieces = ["Maria", "de", "la", "J", "Brisk", "O", "'", "-", " ", " ", " ", "  ", ",", ".", "(", ")", "12", "3.5", "van", "der", "seen", "wound", "\n",
              "NG", "\u00df", "Stra\u00dfe", "\u0130zmir", "e\u0301te\u0301", "\u2019", "\u00a0", "\u3000", "\u4e2d", "\u00b2", "+", "/", "_", "@", ":", "x9"]
    met = {True: 0, False: 0}
    for _text in range(20000):
        text = "".join(draw.choice(pieces) for _ in range(draw.randrange(0, 16)))
        for twins in (True, False):
            near = [(one, other) for one, other in inside_text.words_near(text, twins) if min(len(one), len(other)) >= twin_checks.BESIDE_LETTERS]
            assert sorted(twin_checks._pairs_near(twin_checks._words_placed(text), twins)) == sorted(
                twin_checks._two_words(hash(one) & twin_checks._MASK, hash(other) & twin_checks._MASK) for one, other in near
            ), (text, twins)
            met[twins] += len(near)
    assert min(met.values()) > 5000


def test_every_row_of_a_long_column_is_read_for_its_names() -> None:
    """The writer and the check count over every row, however many characters the column holds (plan P4-D767). Red with the rows read
    at an even stride: a name on every second row of a column of 20,000 cells of 50,001 characters was nobody's."""
    long = "x" * 50_001
    rows = twin_checks._rows_of_words([long] * 20_000)
    assert sum(len(each) for each in rows) == 20_000 and all(each.step == 1 for each in rows)
    places = inside_text._places_of_words({"maria", "brisk"})
    page = "stable today. " * 3
    cells = [page if row % 2 == 0 or row > 11 else "Maria Brisk" for row in range(20_000)]
    beside, near, _others = inside_text._pairs_counted(cells, list(range(20_000)), 11, places)
    assert max(beside) == 6 and max(near) == 6


def test_a_twins_made_up_words_take_no_room() -> None:
    """Of a twin's words only two that the real column writes in more than ten rows each are kept to be sought: 5,000 remarks full of
    made-up words leave the two pairs of common words. Red with every pair kept."""
    often = twin_checks._often_written(["wound still dry"] * 11 + ["seldom written"] * 10)
    twin = [f"wound still dry m{chr(97 + at % 26)}{chr(97 + at // 26 % 26)}{chr(97 + at // 676)}q seldom" for at in range(5000)]
    assert sorted(twin_checks._pairs_written(twin, often).values()) == [5000, 5000]
    assert len(twin_checks._pairs_written(["wound still"] * 4 + ["still dry wound"] * 3, often)) == 3


def test_a_short_name_of_a_list_of_things_is_nobodys_full_name(tmp_path: pathlib.Path) -> None:
    """Medicines answered no person's: `Barium Oxide` is two words of many patients that few have together, as a full name is. An honest twin that
    holds more than twenty such names passes; a text of its own with the two words in it is refused. Red with the short names of a list read,
    and with columns of names of things left out of the rule."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    people: "dict[str, set[str]]" = {}
    for row in real:
        for said in (row[2], *row[2].split()):
            people.setdefault(said, set()).add(row[0])
    few = sorted(name for name in people if " " in name and len(people[name]) <= 10 and min(len(people[word]) for word in name.split()) > 10)
    assert len({row[2] for row in twin} & set(few)) > 20
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert made.failed(outcome) == [], made.lines_of(outcome, "C4")
    twin[0][2] = f"{few[0]} given slowly"
    outcome = made.checked(tmp_path, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    said = made.lines_of(outcome, "C4")
    assert made.failed(outcome) == ["C4"] and "column medicine: 1 times two words stand near each other in the twin" in said, said


@pytest.mark.parametrize("words, told, refused_there", [
    (3, "asked Quillon Brisk today", True), (3, "asked quillon brisk today", True), (5, "Quillon Brisk", True), (3, "Quillon Brisk", False),
])
def test_a_remark_that_patients_share_is_no_list_of_names(tmp_path: pathlib.Path, words: int, told: str, refused_there: bool) -> None:
    """One patient's remark with a full name, copied whole, in a column of remarks that patients share, answered no person's: the check reads it as
    one of names of things. Refused, and the name alone too where most of the texts are longer than a name; THE STATED LIMIT is the last: the name
    alone among texts as short. Red with every whole real cell let through, and with a short cell let through whatever the others are."""
    real, twin = _tables()
    _share(real, twin, words)
    for row in real:
        if row[REMARK] == "asked Quillon Brisk today":
            row[REMARK] = "asked Quillon today"
    real[4 * FREE][REMARK] = twin[4 * FREE][REMARK] = told
    refused, said = _c4(tmp_path, real, twin)
    assert refused == (["C4"] if refused_there else []), said
    assert (_said(1, 1) in said) == refused_there, said


MARKS = ("", ".", ",", ";", ":", "(", ")", "[", "]", '"', "'", "-", "/", "...", "--", "*", "#", "_", "|", "<", ">", "&", "+", "\t", "\n", "\u00a0", "\u2014", "1", "( ", '" ')


@pytest.mark.parametrize("initial", ["", "J", "de"])
def test_no_mark_around_an_initial_parts_a_name(initial: str) -> None:
    """A made-up remark is asked of every given name before a family name whatever marks stand between, by the writer and by the check
    (plan P4-D770): 5,400 writings, and `Mara ( J. ) Vale` was in none of the two. MUTANT: three pieces at most between."""
    mara, vale = (word[0] for word in twin_checks._words_placed("mara vale"))
    name = twin_checks._two_words(mara, vale)
    for before in MARKS:
        for behind in MARKS:
            for space in (" ", ""):
                told = f"Mara {before}{space}{initial}{behind}{space} Vale"
                assert ("mara", "vale") in inside_text.words_near(told, True), told
                assert name in twin_checks._pairs_near(twin_checks._words_placed(told), True), told
