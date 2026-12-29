"""One reader of an old age for the writer of made-up remarks and for the last check (plan P4-D771).

The writer asked, for a number beside other words, which identifier of ANY kind stood there first, so `95 yo` beside a record's
number, a title or `Y.O.` was no age to it; the check had readers of its own, which read fewer ways than the writer in some
frames and more in others, and no year of birth. Each gap was one more sentence said by a twin that passed. One function decides
for both now, and this file asks both of the same texts, put together by a small grammar: every name, number and note is invented.
"""

from __future__ import annotations

import csv
import io
import pathlib
import random
import re
import time

import pytest

import check_tables as tables
import test_few_rows_a_patient as few_rows
import test_numbers_of_few_in_texts as remarks
from synthtwin import inside_text, taxonomy, twin_checks

AGES = (91, 95, 97, 109, 120)


def _checked(text: str) -> "set[int]":
    """The old ages and the old years of birth the last check reads in a text."""
    return {said for said in twin_checks._old_ages_in(text)} - {90}


def _written(text: str) -> "set[int]":
    """Those the writer of made-up texts takes for one person's, each number asked at its place; a year of two figures whole."""
    tokens = inside_text._tokens_read(text)
    said = [int(inside_text._number_parts(tokens[at][1])[1]) for at in range(len(tokens)) if inside_text._figured(tokens[at]) and inside_text._says_90(tokens, at)]
    return {number + 1900 if number < 90 else number for number in said} - {90}


# What each gap let through, with `{}` for the age: read by BOTH, or a made-up remark says it and nobody refuses it.
BESIDE_ANOTHER_IDENTIFIER = (
    "{} Y.O. FEMALE WITH COUGH", "chart 12345678 {} yo seen", "{} yo chart 12345678 seen", "#40007919 {} y/o F here", "{} yo call 555-0142 if worse",
    "Mrs Vale {} yo fell", "Miss Vale {} yo here", "{} yo Mr Vale seen", "wife Mara {} yo cares for him", "{} yo mother Mara lives with him",
    "seen 3/14/2031, {} yo", "K.T. {} yo seen", "Vale, K {} years old", "{} yo mara.vale@example.org", "10.0.0.12 {} yo",
)
READ_BY_NEITHER = (
    "at the age of {}", "her age is {} and she walks with a cane", "Age at admission {}", "She's {} on hospice care", "she is {} in a nursing home",
    "{} female was enrolled in hospice", "{} male was enrolled in home care", "spoke to {}M and daughter", "Call from {}M for refill", "{}M walk in for flu shot",
    "{}yoAAF with cough", "Female, {}, lives with daughter", "{}, female, came in with a cane", "{}+ yo with cough", "mother will be {}", "died at {} at home",
    "pt lived to {}", "Mrs. V will be {}", "older than {}", "F {} with a fall", "{} male veterans home resident", "{} male, hard of hearing", "wife({}) at bedside",
    "{},lives alone", "Age (years): {}", "Age is {}", "age about {}", "age ~{}", "age > {}", "{} white female", "{} black male with fall", "{} AAF with fall",
    "she is {}.0", "she is +{}", "+{} male with cough", "~{} AAF with fall", "{} or 88 yo", "88-{} yo couple", "aged 90-{}", "{} 1/2 y/o with cough", "{}ish yo man", "her {}th year",
    # ...with another number, an `F` or another sign of life behind it, which the made-up remarks of the plan's first draft said.
    "Age is {} F, RR 18, HR 70", "at the age of {} F, RR 18, HR 80", "Age at admission {} 62 kg", "she is {} 62 kg today", "she is {} RR 18 BP 120/80", "pt lived to {}, HR 80",
    "Father died at {}. Mother alive", "Father died at {} Mother alive", "older than {} 62 kg", "here today {}, female, lives alone",
    "she is {} or 89", "GCS 9. She is {} and calm",
)
READ_BY_ONE = (
    "{} yr F", "{} yrs male", "{} year female", "{}-year F", "{}y M s/p fall", "{} y F with fall", "{} yr o", "aged +{}", "born {} years ago", "patient, {} years, lives",
    "{} years, widowed", "{} yrs, lives alone",
)
# ...figures that a word of years follows, whatever mark stands before them.
BEHIND_A_MARK = tuple(f"{before}{mark}{{}} {years} with cough" for before in ("pt", "K.T.", "3/14/2031") for mark in "-/:;(_+&@#*=" for years in ("yo", "years old")) + (
    "BP 120/80,{}yo", "{} years/lives alone", "{} yrs-seen today", "Age.90-{} seen", "age:{}", "Age-{} seen")
# ...and a text cut at its length, inside the word that says where one of them lives.
CUT_SHORT = ("she is {} male veterans hom", "seen. {} male veterans h")
FRAMES = BESIDE_ANOTHER_IDENTIFIER + READ_BY_NEITHER + READ_BY_ONE + BEHIND_A_MARK + CUT_SHORT
# ...an `F` too, where no warm person's degrees could be meant (98 to 108).
FRAMES_OF_AN_F = ("Afebrile {}F in no acute distress", "Vitals stable, {}F in bed resting", "spoke to {}F and daughter", "Call from {}F for refill", "{}F lives alone")
# ...and behind a word that stands before one person, or before what one person alone does, of 98 to 108 as well.
BEFORE_AN_F = (
    "This is a {} F with cough", "a {}F with cough", "this {} F fell at home", "elderly {}F, fell", "pt is a {}F, lives alone", "patient is a {} F, HR 80, BP 120/80", "pt {}F with cough",
    "{}F found down", "{}F lives alone", "Our {} F was seen", "HR {}F with cramps", "Seen today, {}F with cough",
)
IN_WORDS = (
    "she is ninety-five", "She is ninety-five and lives alone", "turned ninety-five", "her ninety-fifth birthday", "pt is ninety five on hospice", "in his mid-90s",
    "in her late-nineties", "seen 095Y F with cough", "mother is a hundred", "her hundredth birthday",
)
BIRTHS = (
    "D.O.B. 1926", "D.O.B. 3/4/1926", "D/O/B 3/4/1926", "d.o.b. 4-Mar-1926", "bday 3/4/1926", "DOB 3/4/31", "born in '31", "born 4 March 1926", "born in 1926",
    "DOB: 1926", "birthday 3/4/1926", "b-day 3/4/1926", "year of birth 1926", "born in Oldford in 1926", "geboren 1926", "nacida en 1926", "born in 1894",
    "born in \u0661\u0669\u0662\u0666", "D.O.B. \u0663/\u0664/\u0661\u0669\u0662\u0666",
)
NO_BIRTHS = (
    "born in 1950", "D.O.B. 3/4/1950", "DOB 3/4/51", "birth weight 1850 g", "born at 1925", "born @ 1925 today", "born 1925 g at 32 weeks", "weighed 1850 at birth",
    "seen in 1926", "moved here in 1926", "DOB 3/4/26", "bed 1926", "born at 38 weeks", "born 3/4/2020",
)
# What a chart measures and counts of one person, none of it an age (two hundred and more; what stays doubtful is told in the plan).
ORDINARY = tuple((
    "pt is 95% on RA | he is 95 on room air | she was 94 on 2L | his weight is 95 today | her weight was 95 at last visit | "
    "her glucose is 110 today | glucose was 110 today | sugar is 110 this morning | BG is 112 and stable | his BP was 95 systolic | "
    "her heart rate is 95 and regular | pulse is 95 and regular | HR is 95, regular | she is 95 kg | he is 110 lbs | "
    "pt is 110 lb today | patient weighs 95 | pt weighs 95 and is stable | patient at 95 on 3L | Pt 95 on RA | pt 95 RA | "
    "Pt sats 95 on RA | pt satting 95 on room air | patient sat 95 RA | he sats 95 on 2L | pt was 95 on 2 liters | she is 95 percent | "
    "pt is 100 percent compliant | patient is 100 compliant | patient is 100% compliant | pt is 100 percent sure | he is 100 on RA | "
    "temp is 98 F | pt was 98 F oral | pt 98 F oral | pt T 98 F | pt 101 F overnight | pt febrile to 101 F | "
    "patient temp 101 F at home | patient had fever 102 F at home | mother reports temp 101 F last night | mother says 101 F at home | "
    "mom reports 102 F this morning | wife states 101 F last night | daughter reports fever of 101 F | child was 102 F at home | "
    "pt was 101 F at home | Patient was 102 F on arrival | pt with 101 F and chills | she had 101 F at 3 am | she felt hot, 101 F | "
    "walked 95 m with PT | ambulated 100 M with walker | pt walked 95 M | pt ambulated 95 M independently | pt walks 100 M daily | "
    "pt can walk 100 M before SOB | patient swam 100 M today | pt ran 100 M | Foley 95 F | 100 M cells | patient has 100 M CFU | "
    "pt 95 min on table | pt received 95 mcg | pt received 100 mg | patient given 100 M units | patient in bed 95 | "
    "pt in room 95 female ward | pt 95 of 120 enrolled | patient 95 of 120 | patient no 95 | patient number 95 | pt # 95 | "
    "Patient 95, female, enrolled | patient 95 enrolled | record 95 M | pt ID 95 F | she scored 95 on test | he scored 95 today | "
    "he turned 95 degrees | pt turned 95 degrees to left | patient flexed 95 degrees | knee flexion is 95 today | knee is 95 today | "
    "knee 95 F/E | ROM is 95 and improving | pt was up 95 min | pt slept 95 min | her INR is 95 | her Hgb is 95 g/L | "
    "Na is 125 and stable | patient's sodium is 125 and stable | pt's glucose is 110 and stable | pt's sugar was 95 and he ate | "
    "patient's pulse was 95 and regular | patient's rate is 95 and irregular | the patient's pressure is 95 over 60 | "
    "pressure is 95 over 60 | pt BP 95 over 60 | wt 95 F | pt is 1 of 95 | she is 95 days post op | he is 100 days post transplant | "
    "pt is 95 days out | he is 95 pounds | she is 110 pounds and well | patient is 95 pounds | he is 95 lbs | patient is 112 kg | "
    "patient is 112 and 5 ft tall | wt is 112 and stable | weight is 112 and stable | Hb is 112 and stable | "
    "hemoglobin is 112 and stable | creatinine is 95 and stable | her creatinine is 95 and stable | plt 95 M | platelets 95 and stable | "
    "PLT is 95 and stable | pt with platelets of 95 today | pt with glucose of 110 today | pt in the 95 percentile | "
    "child is in 95 percentile | boy at 95 percentile | infant at 95 th percentile | infant at 95th percentile | 95 F ambient | "
    "room 95 F today | fluid warmed to 100 F | bath 100 F | incubator 95 F | baby 98 F axillary | Baby 97 F axillary | "
    "newborn 97 F axillary | infant 97.9 F | infant temp 97 F | Pt 97.5 F | patient 96 F axillary | pt 96 F rectal, warmed | "
    "warmed from 93 F to 97 F | rewarmed to 95 F overnight | hypothermic 94 F on arrival | pt found down, 91 F | "
    "pt found down 91 F core | patient 93 F core temp | core 93 F in ED | T 93 F, warmed blankets | T93F, warmed | "
    "T max 101 F with chills | Tmax 101 F, cultures sent | tm 101 F, cultures sent | tc 98 F, stable | Temp:98 F, stable | "
    "temp down to 98 F after Tylenol | 98 F this morning | 98.6 F, HR 80 | 99 F, HR 80 | 97 F, HR 80, BP 120/80 | 97 F, 80, 18, 120/80 | "
    "97 F 80 18 120/80 | 97F, P 80, R 18 | VS: 97 F, 80, 18, 120/80 | Vitals 97 F 80 18 | vitals: 97F, 80, 120/80 | V/S 97 F, 88 | "
    "VS 97 F HR 70 | afebrile 97 F | afebrile at 97 F | remains afebrile, 97 F | no fever, 97 F | no fever (97 F) | currently 97 F | "
    "now 97 F | currently 101 F, cooling blanket on | 100 M sprint | 100 M dash | 110 M/min treadmill | 120 F/U in 2 weeks | 95 F/U | "
    "95 f/u visits | 95 B/P | 95 w/o distress | 95 M/S | 95 W 34th St | 101 W Main St | 95 W laser | 110 W | 100 W ESWL | "
    "95 W for 10 min | cycled 95 W today | 95 WF | 95 WBC | 95 BMs | 95 B cells | 95 males | 95 female pts | 95 women screened | "
    "95 men and 94 women | 95 boys | 95 F pts | age-adjusted 95 | 95 M hallway walk | gait 95 M with rollator | Gait: 95 M RW | "
    "Gait training 95 M FWW | amb 95 M FWW SBA | amb 95 M x 2 | pt amb 95 M x2 with FWW | pt amb 95 M, SBA | ambulates 95 M CGA | "
    "6MWT 95 M | 6 min walk 95 M | 6MWT: 95 M, desat to 88 | distance 95 M | distance: 95 M, HR 90 | Distance ambulated: 95 M, RPE 5 | "
    "rate 95 M | rate of 95 F | A1c 95 F | dose 95 F | is 95 today | was 95 today | now 95 today | today 95 | "
    "had a 101 F fever | had a 101 F at home, gave Tylenol | ran a 102 F last night | spiked a 101 F | there is a 101 F fever | pt 98 F with HR 80 | "
    "98 F resting comfortably | 101 F given Tylenol | 98 F skin warm and dry | Age 40, 97 F, HR 80, RR 18 | Age 40, temp 97 F | Age of 95 patients was recorded | "
    "ages of 95 male patients | age matched 95 controls | age, wt 95 kg | she lives at 95 Elm St | moved to 95 Elm St | HR 95, female nurse present | "
    "sat 95, female catheter placed | room 95, female | Pt 98 72 18 120/80 | HR 97 male | RR 97 AAF with cough"
).split(" | "))
SIGNS = (
    "97 F, HR 80, BP 120/80", "HR 80, 97 F, RR 18", "97 F 80 18 120/80", "BP 120/80, HR 80, 97 F", "HR 80 | 97 F | RR 18", "97F oral | HR 80", "97F - HR 80 - BP 120/80",
    "pulse 80, 95 F, resp 18, sat 97%", "BP120/80, 96F, P 80", "120/80, 80, 97 F", "97 F, P 80, R 18, 120/80, seen today",
)
# What neither of the two sees, told as a limit in the plan: a change of it is meant, or is a mistake.
NOT_SEEN = (
    "now 95", "95 bf", "95 HF clinic", "ninety-four with fall", "Vale is 95", "b. 1931", "97 F", "95 female", "F 95", "BP 120/80, 95 F", "she is 97 F, HR 80, RR 18",
    "16-99 female seen", "room 95F with dementia", "DOB 3/4/26",
)


@pytest.mark.parametrize("frame", FRAMES)
def test_an_age_of_one_person_is_read_by_the_writer_and_by_the_check(frame: str) -> None:
    """Red before the plan for most of them: the writer asked for the first identifier of any kind, the check read fewer frames, some were in neither."""
    for age in AGES:
        text = frame.replace("{}", f"{age}")
        assert (text, _checked(text), _written(text)) == (text, {age}, {age})
    for age in (45, 71, 89):
        text = frame.replace("{}", f"{age}").replace("ninety", "seventy")
        assert (text, _checked(text), _written(text)) == (text, set(), set())


@pytest.mark.parametrize("frame", FRAMES_OF_AN_F + BEFORE_AN_F)
def test_an_f_beside_what_is_said_of_a_person_is_read_by_both(frame: str) -> None:
    for age in (91, 95, 97, 109, 120) + ((98, 101, 108) if frame in BEFORE_AN_F else ()):
        text = frame.replace("{}", f"{age}")
        assert (text, _checked(text), _written(text)) == (text, {age}, {age})


def test_an_age_in_words_and_a_year_of_birth_are_read_by_both() -> None:
    """`turned ninety-five` was a word like any other; `D.O.B. 1926` no birth to the writer, and no year of birth said anything to the check."""
    for text in IN_WORDS:
        assert _checked(text) and _checked(text) == _written(text), text
    for text in BIRTHS:
        assert len(_checked(text)) == 1 and max(_checked(text)) < 1938 and _checked(text) == _written(text), text
    for text in NO_BIRTHS:
        assert (text, _checked(text), _written(text)) == (text, set(), set())


def test_ordinary_measures_and_a_temperature_among_vital_signs_stay_what_they_are() -> None:
    assert len(ORDINARY) > 200
    for text in ORDINARY + SIGNS + NOT_SEEN:
        assert (text, _checked(text), _written(text)) == (text, set(), set())
    # ...a temperature of its own beside a person's `95F` leaves it an age.
    for text in ("95F, T 98.6, HR 80", "95F, temp 98.6, HR 80, BP 120/80"):
        assert (text, _checked(text), _written(text)) == (text, {95}, {95})


PEOPLE_BESIDE_ONE = (
    "patient and 95 other participants", "patient and 95 others", "the patient and 95 other people attended", "patient with 95 other attendees",
    "pt and 95 additional volunteers", "patient and 95 fellow residents", "patient and 95 more subjects", "she and 95 other women", "patient and 95 of the participants",
    "patient met 95 different participants", "patient and 95 invited guests", "patient and 95 local church members", "patient and 95 other family members",
    "patient and 95 other attending participants", "patient joined 95 friends",
)
AN_AGE_BESIDE_PEOPLE = (
    "patient is 95, other residents helped", "she is 95 other residents helped", "wife and 95 yo father", "pt with 95 yo mother and other residents",
    "patient 95 lives with other residents", "patient and 95 M roommate", "mother, 95, and other relatives", "the patient, 95, and other participants",
    "pt 95 and other residents fell", "patient and 95 father visited by friends", "she turned 95 with friends",
)


@pytest.mark.parametrize("text", PEOPLE_BESIDE_ONE)
def test_people_counted_beside_a_patient_are_no_age(text: str) -> None:
    """The fifth outside reading: 20,000 remarks that open so were 20,000 old ages, and the twin was refused."""
    assert taxonomy.old_ages_said(text) == (), text
    assert taxonomy.old_ages_said(f"{text} in the morning session") == (), text
    assert taxonomy.old_ages_said("patient and 95 other") == ()


@pytest.mark.parametrize("text", AN_AGE_BESIDE_PEOPLE)
def test_an_age_beside_a_group_of_people_is_still_an_age(text: str) -> None:
    assert [age for age, _written in taxonomy.old_ages_said(text)] == [95], text


def test_a_word_of_years_alone_in_a_cell_follows_the_persons_answer() -> None:
    """The one text the two read otherwise (with a plain 90, which is the group of 90 or more): the writer makes up none, the check refuses none."""
    for text in ("95 years", "95 yrs", "95yrs.", "(95 years)", "95 y"):
        assert (text, _checked(text), _written(text)) == (text, set(), {95})
    assert _checked("95 years old") == _written("95 years old") == {95}


# The grammar: who, what is said, the number and its unit, what goes on, what stands beside it, and the marks between them.
_WHO = "she|he|pt|patient|her mother|his wife|Mr. Vale|Mrs. V.|the lady|his aunt|a widow|resident|Pt|roommate|She|Vale|nurse|it|glucose|room".split("|")
_IS = "is|was|is now|will be|has turned|is about|is nearly|lived to|died at|turns|just turned|is still|, at|of|=|:|weighs|scored|walked".split("|")
_WAYS = ("{}|{}|{} yo|{}yo|{} y/o F|{}-year-old|{} years old|{} yr F|{} years|{}F|{} F|{} M|{}M|{} female|{}yoF|{} y.o.|{} WF|{} AAF|{} white female|aged {}|age {}|Age: {}"
         "|Age at admission: {}|at the age of {}|{}th birthday|turned {}|F/{}|{}/M|{}+ yo|{}ish yo|{} 1/2 y/o|{}, female|Female, {}|0{}Y|{}.5 yo|{}-96 yo|90-{}|{}/88 yo"
         "|she is ninety-five|in her mid-90s|born in 19{two}|D.O.B. 3/4/19{two}|bday 19{two}|DOB 3/4/{two}|b. 19{two}|born 19{two} g").split("|")
_MEASURES = ("HR {}|{} F oral|{} F|{} M walk|walked {} M|glucose {}|sat {} on room air|{} mg|{} of 120|{} male doctors|{} male and 100 female|{} mL/h|bed {}|{} days old|{}% compliant"
             "|BP {}/60|120/{}|RR 18|pain 3/10|temp {} F|SpO2 {}%|{} minutes|x{}|{}.4 F|T {}").split("|")
_BESIDE = ("chart 12345678|#1234567|call 555-0142|Mr. Vale|Miss Vale|K.T.|R.N.|3/14/2031|Mar 14|bed 4|10.0.0.12|mara.vale@example.org|Vale, K|x3|lives alone|with cough"
           "|on hospice care|in a nursing home|and daughter|for refill|seen today|fell at home|for|and|with|in|admitted|w/ cough|s/p fall").split("|")
_MARKS = (" ", " ", " ", " ", ", ", ". ", "; ", " - ", "-", "/", ": ", " (", ") ", "\n", "\t", "  ", " | ", " & ", " and ", "...", "\u2013", ",", ";", "\u00a0", "=", "~")


def _put_together(draw: random.Random) -> str:
    """One text of the grammar: one to five pieces with marks between them, cut at times as a made-up remark is."""
    said = ""
    for _ in range(draw.randrange(1, 6)):
        kind = draw.randrange(10)
        piece = draw.choice(_BESIDE) if kind < 3 else draw.choice(_MEASURES) if kind < 5 else draw.choice(_WAYS)
        if kind == 9:
            piece = f"{draw.choice(_WHO)} {draw.choice(_IS)} {piece}"
        said += piece.replace("{two}", f"{draw.randrange(10, 60)}").replace("{}", f"{draw.randrange(88, 127)}") + draw.choice(_MARKS)
    if draw.random() < 0.3:
        start = draw.randrange(len(said))
        said = said[start:start + draw.randrange(6, 60)]
    return said


def _apart(texts: "list[str]") -> "list[tuple[str, set[int], set[int]]]":
    """The texts the two read otherwise, a cell that is a word of years and its number aside."""
    alone = re.compile(r"[\W_]*\d+(?:[.,]\d+)?[\W_]*(?:y|yrs?|years?)[\W_]*", re.IGNORECASE)
    return [(text, _checked(text), _written(text)) for text in texts if _checked(text) != _written(text) and not alone.fullmatch(text)]


def test_the_writer_and_the_check_read_alike_whatever_is_put_together(monkeypatch: pytest.MonkeyPatch) -> None:
    """Twelve thousand texts at random, number by number. MUTANTS: fewer words handed over by the writer than the reader looks at; a check
    that reads fewer frames; and the writer's old question, the first identifier of any kind beside the number."""
    draw = random.Random(771)
    texts = [_put_together(draw) for _ in range(12000)]
    assert _apart(texts) == []
    assert 4000 < sum(_checked(text) != set() for text in texts) < 9000
    with monkeypatch.context() as fewer:
        fewer.setattr(taxonomy, "WORDS_BESIDE_AN_AGE", 3)
        assert _apart(texts[:4000]) != []
    with monkeypatch.context() as before:
        before.setattr(twin_checks, "_old_ages_in", lambda text: frozenset(taxonomy.ages_beside_a_person(text)))
        assert _apart(texts[:4000]) != []
    form = taxonomy.identifier_words_form
    monkeypatch.setattr(taxonomy, "an_age_beside_a_person", lambda before, number, behind: form(before + number + behind, False) == taxonomy.WORDS_AGE_PAST_89)
    assert len(_apart(texts[:4000])) > 100


# Each list the reader has since the plan, left out: the sentence it was made for is read wrongly.
MISTAKES = (
    ("_SAID_OF_A_LIFE", frozenset(), "lived to 95 at home", {95}), ("_NUMBERED_ONES", frozenset(), "patient 95 enrolled", set()),
    ("_READ_OFF", frozenset(), "her glucose this morning was 110", set()), ("_DONE_WITH_A_NUMBER", frozenset(), "she climbed about 100 today", set()),
    ("_MEASURED_IN", frozenset(), "she is 95 compliant", set()), ("_MEASURED_PER", frozenset(), "she is at 100 mL/h", set()),
    ("_IS_A_NUMBER_OF", frozenset(), "patient id 95 seen", set()), ("_ON_OXYGEN", frozenset(), "pt is 95 on room air", set()),
    ("_MEASURED_AGAINST", frozenset(), "pt got 95 of 120", set()), ("_AGES_BEFORE", frozenset(), "Age at admission: 95", {95}),
    ("_NO_AGE_IN_YEARS", frozenset(), "aged 95 days", set()), ("_BETWEEN_AGE_AND_YEARS", frozenset(), "95 1/2 y/o with cough", {95}),
    ("_YEARS_WRITTEN", (), "seen, 95 yrs, stable", {95}), ("_SURELY_OLD", (), "seen, 95 yo, stable", {95}),
    ("_OLD_BEHIND_YEARS", frozenset(), "in room: 95 y F with a fall", {95}), ("_LETTERS_BEHIND_YEARS", frozenset(), "seen, 95yoHF, stable", {95}),
    ("_PERSON_LETTERS_THREE", frozenset(), "95 AAF with cough", {95}), ("_KINDS_OF_ONE", frozenset(), "95 white F with cough", {95}),
    ("_WHERE_ONE_LIVES", frozenset(), "95 male veterans home resident", {95}), ("_SAID_WITH_AN_S", frozenset(), "95 male was enrolled", {95}),
    ("_SIGNS_OF_LIFE", frozenset(), "HR 80, 97 F, RR 18", set()), ("_SIGNS_BESIDE_A_TEMPERATURE", 9, "HR 80, 97 F, RR 18", set()),
    ("_HOW_LONG", frozenset(), "kept at 95 F for about an hour", set()), ("_WHERE_IT_WAS_TAKEN", frozenset(), "febrile 97 F in triage today", set()),
    ("_PARTS_A_NUMBER", frozenset(), "seen with wife(95) today", {95}), ("_PARTS_A_WORD", frozenset(), "95,lives alone", {95}),
    ("_PHRASE_ENDS", frozenset(), "Mr Vale, 95, fell at home", {95}), ("_LEFT_OPEN", frozenset(), "Age=95 on arrival", {95}),
    ("_NO_NUMBER_BEHIND", frozenset(), "her copay is $95", set()), ("_LENGTHS_OF_AN_ADDRESS", frozenset(), "she lives at 95 Elm", set()),
    ("_WHERE_ONE_WALKS", frozenset(), "95M walk in hallway", set()), ("_IS_A_HUNDRED", frozenset(), "she is a hundred", {100}),
    ("_WRITTEN_AS_A_BIRTHDAY", {}, "her ninety-fifth birthday", {95}), ("_SHORTENED_BEFORE_A_NAME", frozenset(), "Mrs. Vale will be 95", {95}),
    ("_WORDS_OF_A_PHRASE", 1, "she will soon be 95", {95}), ("_WORDS_BACK_TO_A_MEASURE", 1, "her glucose this morning was 110", set()),
    ("_WORDS_BACK_TO_AN_AGE", 1, "Age at admission: 95", {95}), ("_BIRTH_WORDS", frozenset(), "bday 3/4/1926", {1926}),
    ("_NO_YEAR_OF_BIRTH", frozenset(), "birth weight 1850", set()), ("_NO_YEAR_BEFORE", frozenset(), "born 1925 g at 32 weeks", set()),
    ("_BIRTH_REACH", 1, "born 4 March 1926", {1926}), ("_BEFORE_ONE_ALONE", frozenset(), "pleasant 98F, lives alone", {98}),
    ("_ONLY_ONE_DOES", frozenset(), "98F found down", {98}), ("_IS_SO_OLD", frozenset(), "she was 95 62 kg", {95}),
    ("_WHERE_ONE_STAYS", frozenset(), "she lives at 95 Elm", set()), ("_BESIDES_ONE", frozenset(), "patient helped 95 other residents", set()),
    ("_OTHERS_COUNTED", frozenset(), "patient and 95 friends", set()), ("_JOINS_OTHERS", frozenset(), "patient and 95 invited guests", set()),
)


@pytest.mark.parametrize("name, mistake, sentence, right", MISTAKES)
def test_mutant_each_list_left_out_reads_a_sentence_wrongly(name: str, mistake: object, sentence: str, right: "set[int]", monkeypatch: pytest.MonkeyPatch) -> None:
    assert _checked(sentence) == _written(sentence) == right
    assert hasattr(taxonomy, name)
    monkeypatch.setattr(taxonomy, name, mistake)
    assert _checked(sentence) != right


@pytest.mark.parametrize("piece", ["1-9 ", "95 or ", "age 90-95 ", "she is 95 ", "95/", "97 F, HR 80, ", "born 1-1-", "D.O.B. 1926 ", "x-95", "95,", "9" * 12 + "-", "d.o.b. "])
def test_the_readers_take_time_in_step_with_a_text(piece: str) -> None:
    """One very long cell, or one of nothing but numbers, is read in time in step with its length. MUTANT: a list copied at every mark."""
    taken = []
    # ...long enough for a clock that counts processor time in steps of 16 thousandths of a second, as Windows does.
    for times in (4000, 16000):
        text = piece * times
        best = 9.0
        for _ in range(3):
            began = time.process_time()
            twin_checks._old_ages_in(text)
            best = min(best, time.process_time() - began)
        taken += [best]
    assert taken[1] < 0.05 or taken[1] < 9 * taken[0], taken


def _words(draw: random.Random, count: int) -> str:
    return " ".join(draw.choice(remarks.WORDS) for _ in range(count))


def _a_measure(draw: random.Random) -> str:
    """A measure a remark tells, some of 90 to 125, each number of many people."""
    return draw.choice((f"sat {draw.randrange(88, 100)} on room air", f"HR {draw.choice((60, 70, 80, 95, 100, 110))} and regular", f"wt {draw.choice((60, 70, 92, 95, 110, 120))} kg today"))


def _source(people: int, rows: int, seed: int = 21) -> "tuple[list[str], tables.Rows]":
    """Two columns of remarks nearly each its own that nobody is asked about, `rows` rows a person: ages said in the frames of the plan, years of
    birth as `D.O.B.` writes them, vital signs, telephones and records' numbers; and, in `ob_note`, ages of 18 to 47 beside measures up to 120."""
    draw = random.Random(seed)
    frames = [frame for frame in BESIDE_ANOTHER_IDENTIFIER + READ_BY_NEITHER + READ_BY_ONE if not any(other in frame for other in ("chart", "@", "555", "+"))]
    lines: tables.Rows = []
    for person in range(people):
        old, young, born = draw.randrange(60, 100), draw.randrange(18, 48), draw.randrange(1920, 2000)
        phone, chart = f"319-{draw.randrange(200, 999)}-{draw.randrange(1000, 9999)}", f"{40_000_000 + 7919 * person}"
        for _row in range(rows):
            said = draw.choices((
                draw.choice(frames).replace("{}", f"{old}"), f"D.O.B. {draw.randrange(1, 13)}/{draw.randrange(1, 29)}/{born}",
                f"{draw.choice((96, 97, 97, 97, 98, 98, 98, 98, 99, 99, 100, 101))} F, HR {draw.randrange(55, 110)}, RR {draw.randrange(12, 24)}, SpO2 {draw.randrange(90, 100)}% RA",
                draw.choice((f"phone {phone} for results", f"chart {chart} on file")), _words(draw, 3)), (35, 15, 25, 10, 15))[0]
            told = draw.choice((f"{young} yo G2P1 here for recheck", f"{young} years old, lives alone", f"aged {young}, seen in clinic", _a_measure(draw), _a_measure(draw)))
            lines += [[f"{10_000_000 + 37 * person}", f"{_words(draw, draw.randrange(1, 5))}. {said}. {_words(draw, draw.randrange(1, 5))}",
                       f"{_words(draw, draw.randrange(1, 5))}, {told}, {_words(draw, draw.randrange(1, 4))}"]]
    return ["pid", "remark", "ob_note"], lines


@pytest.fixture(scope="module")
def notes(tmp_path_factory: pytest.TempPathFactory) -> "tuple[list[str], tables.Rows, few_rows.Made]":
    """The table through the shipped commands: described, its person named, one twin written."""
    head, lines = _source(1020, 20)
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerows([head] + lines)
    return head, lines, few_rows._made(tmp_path_factory.mktemp("one-reader"), "notes", text.getvalue(), {})


# The test's own patterns of an age, with the number they say.
_SAYS_AN_AGE = [re.compile(pattern) for pattern in (
    r"(?<!\d\.)\b(\d+) ?(?:yo|y/o|Y\.O\.(?!B)|years|yrs?|year)\b(?!\.B)", r"\bage[ds]? (?:is |about |of |[~>] ?)?(\d+)\b(?!%)", r"\bAge (?:is |at admission |\(years\): )?(\d+)\b(?!%)",
    r"\b(\d+)-year", r"(?<!HR )(?<!RR )(?<!SpO2 )(?<!SpO)(?<![-/.#])\b(\d+),? (?:white |black )?(?:female|male|AAF)\b",
    r"\b(?:[Ss]he is|She's|mother will be|Mrs\. V will be|lived to|older than) (\d+)\b(?!%| [A-Za-z]\b| kg\b|[-/.\d])",
    r"\b(\d+)yoAAF\b", r"\bher (\d+)th year",
)]


def _old_said(cells: "list[str]") -> "list[str]":
    """The cells that say an age of 91 to 125 by the test's own patterns."""
    return [cell for cell in cells if any(90 < int(number) < 126 for pattern in _SAYS_AN_AGE for number in pattern.findall(cell))]


def _births(cells: "list[str]") -> "list[int]":
    return [int(year) for cell in cells for year in re.findall(r"D\.O\.B\. \d+/\d+/(\d{4})", cell)]


def _degrees(cells: "list[str]") -> "list[int]":
    return [int(degrees) for cell in cells for degrees in re.findall(r"\b(\d+) F, HR", cell)]


def test_no_remark_of_a_twin_says_an_old_age_or_an_old_birth(notes: "tuple[list[str], tables.Rows, few_rows.Made]") -> None:
    """End to end, before the plan: old ages beside a name or a record's number, and in frames nobody read (263 cells of a twin by the test's own
    patterns), and ages of 90 to 125 made up in a column whose oldest person is 47."""
    _head, _lines, made = notes
    real, twin = made.real["remark"], made.twin["remark"]
    assert len(_old_said(real)) > 900
    said = _old_said(twin)
    assert len(said) < 5, said  # ...one or two that both read as a count (`V will be 100 black male veterans`), a text cut there
    assert sum(year < 1938 for year in _births(real)) > 400 and min(_births(twin), default=1938) > 1937
    assert _old_said(made.real["ob_note"]) == _old_said(made.twin["ob_note"]) == []
    assert sum("room air" in cell or "HR" in cell for cell in made.twin["ob_note"]) > 1200
    for column in ("remark", "ob_note"):
        assert [cell for cell in made.twin[column] if _checked(cell)] == [], column


def test_the_check_reads_remarks_nobody_was_asked_about_for_ages_births_and_numbers(
    notes: "tuple[list[str], tables.Rows, few_rows.Made]", tmp_path: pathlib.Path,
) -> None:
    """Twenty real ones of each kind put back into the twin under made-up words: nothing was said of them, for no whole remark was equal."""
    head, lines, made = notes
    rows = [[made.twin[name][at] for name in head] for at in range(len(made.twin["pid"]))]
    own = tables.lines_of(tables.checked(tmp_path, head, lines, rows, person="pid"), "C4")
    assert "an exact age above" not in own and "a telephone number" not in own, own
    draw = random.Random(5)
    told = [sorted({found for cell in made.real["remark"] for found in re.findall(pattern, cell)}) for pattern in (
        r"\b9[1-9] Y\.O\. FEMALE", r"D\.O\.B\. \d+/\d+/192\d", r"phone 319-\d{3}-\d{4}", r"chart \d{8}")]
    assert all(told)
    places = draw.sample(range(len(rows)), 80)
    for step in range(len(told)):
        for at in places[20 * step:20 * step + 20]:
            words = rows[at][1].split()
            rows[at][1] = " ".join(words[:1] + [draw.choice(told[step])] + words[1:])
    outcome = tables.checked(tmp_path, head, lines, rows, person="pid")
    said = tables.lines_of(outcome, "C4")
    assert "C4" in tables.failed(outcome)
    ages = re.search(r"remark: (\d+) twin cells say an exact age above 89", said)
    assert ages and 40 <= int(ages.group(1)) < 50, said  # ...a made-up number beside one put back may be another
    assert re.search(r"remark: 40 twin cells hold a telephone number, or a whole number of 7 figures or more", said), said


def test_a_telephone_and_a_records_number_are_read_among_other_numbers() -> None:
    """MUTANTS: the last groups of a run alone (`319-555-0142 98 F` held none); three and four figures with a space between a telephone's."""
    for text, numbers in (
        ("phone 319-555-0142 98 F, HR 80", {"3195550142"}), ("(319) 555-0142 for results", {"3195550142"}), ("1-319-555-0142", {"3195550142"}), ("319.555.0142", {"3195550142"}),
        ("call 555-0142 x12", {"5550142"}), ("chart 40007919 on file", {"40007919"}), ("319-555-0142, 319-555-0187", {"3195550142", "3195550187"}),
        ("HR 100 2031-03-14", set()), ("3/14/2031 10:35", set()), ("120/80 98 18 1200", set()), ("wt 120 2031", set()), ("2031-03-14 1230", set()),
    ):
        assert (text, set(twin_checks._numbers_of_one(text))) == (text, numbers)


def test_a_year_of_birth_as_it_is_typed_stays_a_birth_and_shows_no_old_age() -> None:
    """A history with `D.O.B. 3/4/1926` in half of its cells. Before the plan some of the years made up for it were of 1937 or before."""
    draw = random.Random(14)
    cells, persons = [], []
    for person in range(700):
        born = f"D.O.B. {draw.randrange(1, 13)}/{draw.randrange(1, 29)}/{draw.randrange(1920, 2000)}"
        for _row in range(4):
            cells += [f"{_words(draw, draw.randrange(2, 5))}, {born if draw.random() < 0.6 else _words(draw, 2)}, {_words(draw, 3)}"]
            persons += [person]
    twin, _entry = remarks._twin(cells, persons)
    assert sum(year < 1938 for year in _births(cells)) > 300
    assert len(_births(twin)) > 60 and min(_births(twin)) > 1937


def test_temperatures_among_vital_signs_stay_in_a_made_up_column() -> None:
    """Of 95 to 97 a third of them. Before the plan none was: each was read as somebody's age, and some below 90 were made up for them."""
    draw = random.Random(17)
    cells = [f"{draw.choice((96, 97, 97, 97, 98, 98, 98, 98, 99, 99, 100, 101))} F, HR {draw.randrange(55, 110)}, RR {draw.randrange(12, 24)}, SpO2 {draw.randrange(90, 100)}% RA, "
             f"{_words(draw, draw.randrange(1, 5))}" for _row in range(2800)]
    twin, _entry = remarks._twin(cells, [row // 4 for row in range(2800)])
    share, share_twin = (sum(95 <= each <= 97 for each in _degrees(some)) / len(_degrees(some)) for some in (cells, twin))
    assert len(_degrees(twin)) > 300 and share / 2 < share_twin < 2 * share, (share, share_twin)


def test_a_column_without_an_old_age_is_marked_where_a_number_may_come_out_as_one(monkeypatch: pytest.MonkeyPatch) -> None:
    """Ages of 60 to 89 beside measures up to 120, each of many people: a number of either is written into the other's sentence. MUTANT: the mark
    by the numbers met alone."""
    draw = random.Random(4)
    cells, persons = [], []
    for person in range(700):
        age = draw.randrange(60, 90)
        for _row in range(4):
            told = draw.choice((f"{age} yo here for recheck", f"{age} years old, lives alone", f"aged {age}, seen in clinic", _a_measure(draw), _a_measure(draw)))
            cells += [f"{_words(draw, draw.randrange(1, 4))}, {told}, {_words(draw, 2)}"]
            persons += [person]
    twin, _entry = remarks._twin(cells, persons)
    assert [cell for cell in twin if _checked(cell)] == [] and _old_said(cells) == _old_said(twin) == []
    monkeypatch.setattr(inside_text, "_may_come_out_old", lambda token: False)
    before, _entry = remarks._twin(cells, persons)
    assert len(_old_said(before)) > 10
