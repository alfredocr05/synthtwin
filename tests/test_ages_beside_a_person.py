"""An age of 90 or more said by who the person is, with no word of years (plan P4-D745).

`95yoF`, `95F with chest pain`, `turned 95`: the commonest ways a note says an
age were read by nothing, so a made-up remark said them and the last check let
it pass. The same letters are a temperature, a length, a bed: every sentence
here is invented, and each kind of number a chart holds stands beside them.
"""

from __future__ import annotations

import random
import re
import time

import pytest

import test_numbers_of_few_in_texts as remarks
from synthtwin import inside_text, taxonomy, twin_checks

ROWS = 2100
PEOPLE = 1000

# What a note writes, with `{}` for the age.
SAID = (
    "{}yoF with chest pain", "{} yoF with chest pain", "{}yof fell at home", "{}YOF FELL AT HOME", "{} yoM admitted", "{}yrF seen",
    "{} y/oF seen", "{}yoWF with cough", "{} yoBM, stable", "pt is a {}yom", "({}yoF) seen", "{}F with chest pain", "{}M with chest pain",
    "{}M s/p fall", "{} M admitted from clinic", "{}F, admitted after a fall", "{}M c/o dizziness", "{}m c/o dizziness", "{}m with cough",
    "{}/F seen today", "{}/M with cough", "F/{} seen today", "M/{}, stable", "{}-M admitted", "Pt {}M lives alone", "{} female, fell",
    "{} male, stable", "{}-female seen", "a {} woman who fell", "{} man, lives alone", "pleasant {} lady", "{} gentleman seen",
    "{} WF with cough", "Pt {} WF today", "fell at home, {} WF", "Pt {} BM today", "{} BM admitted", "{}WM s/p stent", "seen. {} BF with cough", "turned {} last week", "just turned {}",
    "turning {} in May", "{}th birthday today", "had her {}th birthday", "birthday, {}",
    "Temp 98.6. {}M here for a check", "HPI: {}M w/ cough", "HPI: {}F w/ cough", "{}F w/o complaints", "{}M w/CP", "walks with a cane, {}M with a fall",
    "{} female patient seen", "{} male presents with cough", "{} male lives alone", "{} female suffers falls", "{} male sepsis", "{} male and wife here",
    "{} male, retired nurse", "{} female nursing home resident", "{} male group home resident", "{} male veteran", "{} male enrolled in hospice",
    "{}M rectal bleeding", "{}M, temp 97 F", "{}M, 99 F, HR 80", "{}M healthy, here for a check", "enrolled {}M with cough", "{} M admitted, 2 F visitors",
    # ...of 98 to 108 too since plan P4-D771: no warm person's degrees live alone, fall or are elderly (they stood among the next).
    "Pt {} F lives alone", "{}F lives alone", "{} F fell at home", "seen: elderly {}F, stable",
)
# ...and those a bare F says of 90 to 97 and of 109 to 125 alone, for 98 to 108 are a warm person's degrees.
SAID_WHERE_NOT_WARM = ("thin {}-F, walks", "Room 12, {}F with a fall",
    "{}F rectal bleeding", "{}F oral thrush", "{}F skin tear", "{}F ear pain since Monday", "{}F, oral intake poor", "{}F temp 98.6", "{}F oral temp 98.6")
# Plain sentences of a chart that say no old age.
PLAIN = (
    "T 99 F, HR 82", "Tmax 102F overnight", "Tmax 102 F", "101 F this morning", "temp 97 F oral", "Temp 97F", "temp. 96 F", "T: 96 F",
    "temperature today 97 F", "Temperature was stable today, 97 F again", "walked in the hallway today 95 M with help", "Temperature of 96 F noted", "afebrile, 98 F", "afebrile 97 F", "fever to 103 F at night", "fever 101 F",
    "low grade fever, 100 F", "febrile to 101F, cultures sent", "96 F oral", "97F axillary, HR 80", "vitals 97 F, 82, 18", "VSS, 98 F",
    "VS 97 F 82 18 120/80", "98.6 F", "98.6F oral, no chills", "T98.4F", "97.8 F, HR 70", "temp 36.1 (97 F)", "36.1 C (97.0 F)",
    "rewarmed to 95 F", "cooled to 91 F", "keep the room at 72 F", "blanket set at 110 F", "blanket 109 F for one hour",
    "water heated to 120 F", "bath at 100 F", "stored at 95 F", "stored at 95 F for a week", "bed 95F by the window", "incubator 98 F", "core temp now 94 F", "99 F, 88, 16",
    "spiked 102 F, no source", "chills at noon and 101 F at six", "low 97 F", "high 97 F", "BP 120/95 M", "BP 95/60, HR 101", "HR 95 AF",
    "HR 110 AF with RVR", "AF at 110", "HR 95 M arm cuff", "pulse 95 regular", "pulse of 95 F arm", "RR 18, HR 99", "heart rate 95 now",
    "sat 95 on room air", "sats 95 F/U tomorrow", "sat 95 RA", "SpO2 95 M mask", "O2 sat 92 BM x2", "ate 95 BM x1", "voided 110 BM x2 today", "sats 97, BM x1", "sat is 95 with BM",
    "SpO2 98% on 2 L", "O2 sat of 91 F mask", "glucose 101 AM", "glucose 95 AM fasting", "glucose 110 PM", "glucose 95 F/U in clinic",
    "FSBG 121 before lunch", "BG 95 M meal", "sugar 98 fasting", "BS 95 F/C/S denied", "Na 138, K 4.1, glucose 95", "Hgb 9.5, plt 95",
    "plt 95 M per lab", "platelets 110", "WBC 9.5", "INR 1.1", "creatinine 0.95", "lactate 1.1", "bed 95F", "bed 95 F", "Bed: 95F",
    "room 95F", "Room 101 F side", "rm 112M", "room # 95F", "room number 95 M", "moved to bed 91F", "bay 95 M", "chair 99F", "ward 95 F",
    "unit 95M", "lot 95F", "lot no 95F", "Lot # 101M", "batch 95F used", "code 95F billed", "code 99M", "size 95 F", "sz 95 M", "model 95F",
    "ref 95M", "item 110F", "box 95M", "zone 95F", "walked 100 m with walker", "walked 100 M with walker", "WALKED 95 M WITH RW",
    "ambulated 95 M in hall", "able to walk 100 M", "gait 95 M x2", "distance 120 m", "6MWT 110 M", "100 M walk with cane",
    "ran 100 m", "100 m walk, steady", "95 m from the door", "OR time 95 m", "tourniquet 95 m", "case took 95 min", "lasted 110 minutes",
    "100 mg given", "95 mL out", "95 ml/h", "125 mcg patch", "100 mcg fentanyl", "wt 95 kg", "weight 95 kg, 170 cm tall", "waist 95th percentile",
    "weight 95th percentile", "95th percentile for age", "at the 97th percentile", "95 percent sure", "95% on room air", "FiO2 95 weaned",
    "EF 95 F/U echo", "score 95 F", "score 95", "GCS 15", "pain 9/10", "class 3", "Apgar 9 and 9", "MMSE 29/30", "Barthel 95", "KPS 90",
    "turned 95 degrees to the left", "bed turned 90", "table turned 90 degrees", "OR table turned 95 for access", "turned 90 to face the wall",
    "turned 95% of meals away", "knob turned 95", "head turned 90 left", "turned every 2 h", "flow turned 95", "90 degrees of flexion",
    "flexion 0 to 95", "ROM 0-110", "ROM 5-95 F/U", "95 male patients enrolled", "95 female subjects", "110 male veterans", "95 women in the study",
    "95 men screened", "seen M-F 9-5", "95 M-F", "open M/W/F at 10", "clinic 9:10 AM", "dose 95 M/W/F", "tomorrow 11 AM", "x 95 days",
    "after 95 days", "day 95 of stay", "100 days old", "95 days post transplant", "12 M with cough", "9 F with rash", "19F with cough",
    "89F with cough", "45M s/p fall", "91.5 F", "95.0 F", "95", "97 F", "95F", "100 M", "95 M", "101/F", "call 911 F/U", "ext 911", "911 called",
    "born 1994 M", "in 1995 F clinic opened", "2019 F/U", "A1c 9.1 F/U", "QTc 495 M", "QT 390", "QRS 95 F/U", "PR 95", "EBL 100 mL",
    "tidal volume 495", "PEEP 10", "MAP 95 M line", "MAP 65", "SBP 110 F cuff", "CVP 9", "CO 9.5", "IV 95 F/U", "#95F", "$95 M grant",
    "10-95 F", "95-F-12", "P95 mask", "N95 mask fit", "N95 M size", "I95 crash", "M95 code", "F95 code", "route 95",
    "1,095 M cells", "0.95 M", "+95 M", "95+ M", "100 M cells infused", "95 M units", "110 M copies", "HF, 95 on tele", "95 HF clinic",
    "95 AM labs", "95 PM labs", "95 RA", "95 C", "95 K", "95 W light", "95 B", "121 lbs", "95 lb", "TC 99M SULFUR COLLOID KIT", "Tc-99m MDP bone scan", "TECHNETIUM TC 99M SESTAMIBI IV",
    "technetium 99m scan", "99M TC MDP", "Tc 99m, 20 mCi", "I-125 seeds", "In-111 scan", "I 123 MIBG", "LEVOTHYROXINE 112 M",
    "METOPROLOL TARTRATE 100 M", "ALBUTEROL 90 M", "INSULIN LISPRO 100 U", "FERROUS SULFATE 325", "ENOXAPARIN 100 MG/ML",
    "set point 95 F", "FENTANYL 100 MCG/HR", "CATHETER 14 F", "FLUTICASONE 110 MCG", "NYSTATIN 100 M UNITS", "95 in", "95 cm", "95 mmHg", "95 bpm",
)
AGES = (91, 95, 97, 99, 101, 104, 108, 109, 112, 125)

# COUNTS, TEMPERATURES, LENGTHS AND MEDICINES with the same letters and words, `{}` for a number of 90 to 125 and `[]` for a
# second one: more than two hundred forms, put together below at random.
_PEOPLE = (
    "doctors", "nurses", "staff", "personnel", "people", "participants", "patients", "controls", "subjects", "volunteers", "residents",
    "students", "veterans", "smokers", "employees", "donors", "inmates", "healthy volunteers", "nursing students", "medical students",
    "heart failure patients", "breast cancer survivors", "clinic nurses", "home care workers", "cardiologists", "technicians",
    "plumbers enrolled", "bakers surveyed",
)
_PLACES = ("oral", "orally", "axillary", "axilla", "ax", "temporal", "tympanic", "tymp", "rectal", "rectally", "skin", "core", "forehead", "ear")
_THEN = ("", " on arrival", " at 0800", " this morning", ", HR 80", " taken by RN", " BP 120/80")
COUNTS = tuple(f"{{}} {who} {people}" for people in _PEOPLE for who in ("male", "F")) + (
    "{} male and [] female", "{} female and [] male participants", "{} M and [] F enrolled", "{} male, [] female", "{} male vs [] female",
    "{} M/[] F", "{} M / [] F", "{}M and []F enrolled", "{}M, []F enrolled", "{} male & [] female patients", "{} M (48%), [] F (52%)", "{} women and [] men", "{} male patients and [] female controls",
    "{} male patients and [] female", "{} male and female participants", "n = {} male", "enrolled {} male and [] female", "there were {} male",
    "{} male aged 60-70", "{} female, mean age 60", "{} male staff enrolled", "{} female doctors enrolled",
)
TEMPERATURES = tuple(f"{{}} F {place}{then}" for place in _PLACES for then in _THEN) + (
    "T {} F", "Tmax {}F overnight", "temp {} F today", "temperature of {} F noted", "afebrile, {} F", "core temp now {} F", "{} F, oral on arrival",
    "{} F (oral) on arrival", "{}F axillary, HR 80", "{} F temp on arrival", "{} F (36.1 C)", "{} F / 36.1 C", "rewarmed to {} F", "stored at {} F",
)
LENGTHS = ("walked {} M with walker", "ambulated {} M in hall", "ran {} M", "{} M walk with cane", "{} M sprint", "distance {} M", "gait {} M x2", "6MWT {} M",
           "swam {} M", "{} m from the door")
MEDICINES = ("{} M units given", "{} M cells infused", "{} M copies", "{} M IU", "{} M CFU", "{} mg given", "{} mcg patch", "{} mL/h", "{} M reads")
# ...and those a text ends with: a medicine's name cut before its unit.
CUT = ("METOPROLOL TARTRATE {} M", "ALBUTEROL {} M", "LEVOTHYROXINE {} M", "FERROUS SULFATE {} M")


def _numbered(form: str, draw: random.Random) -> str:
    return form.replace("{}", f"{draw.randrange(90, 126)}").replace("[]", f"{draw.randrange(90, 126)}")


def _written(sentence: str, age: int) -> str:
    ending = {1: "st", 2: "nd", 3: "rd"}.get(age % 10, "th") if age not in (111, 112, 113) else "th"
    return sentence.replace("{}th", f"{age}{ending}").format(age)


@pytest.mark.parametrize("sentence", SAID)
def test_an_old_age_said_by_who_the_person_is_is_read(sentence: str) -> None:
    for age in AGES:
        text = _written(sentence, age)
        assert taxonomy.ages_beside_a_person(text) == (age,), text
        assert taxonomy.identifier_words_form(text, False) == taxonomy.WORDS_AGE_PAST_89, text
        assert twin_checks._old_ages_in(text) == {age}, text
    assert twin_checks._old_ages_in(_written(sentence, 90)) == frozenset(), "90 is the group of 90 or more"
    assert taxonomy.ages_beside_a_person(_written(sentence, 90)) == (90,)
    for age in (9, 19, 45, 89, 126, 195, 950):
        assert taxonomy.ages_beside_a_person(_written(sentence, age)) == (), age


@pytest.mark.parametrize("sentence", SAID_WHERE_NOT_WARM)
def test_a_bare_f_is_an_age_but_at_a_warm_persons_degrees(sentence: str) -> None:
    for age in AGES:
        text = _written(sentence, age)
        assert taxonomy.ages_beside_a_person(text) == (() if 98 <= age <= 108 else (age,)), text


@pytest.mark.parametrize("sentence", PLAIN)
def test_a_plain_sentence_of_a_chart_says_no_old_age(sentence: str) -> None:
    assert taxonomy.ages_beside_a_person(sentence) == ()
    assert twin_checks._old_ages_in(sentence) == frozenset()


def test_no_count_temperature_length_or_dose_is_an_age_and_no_age_beside_them_is_lost() -> None:
    """More than two hundred forms at every number, then put together at random with one another and with a sentence that says an age."""
    forms = COUNTS + TEMPERATURES + LENGTHS + MEDICINES
    assert len(set(forms)) > 200
    for form in forms + CUT:
        for age in AGES:
            text = form.replace("{}", f"{age}").replace("[]", f"{205 - age}")
            assert taxonomy.ages_beside_a_person(text) == () and twin_checks._old_ages_in(text) == frozenset(), text
    draw = random.Random(11)
    for turn in range(3000):
        said = [_numbered(draw.choice(draw.choice((COUNTS, TEMPERATURES, LENGTHS, MEDICINES))), draw) for _ in range(draw.randrange(1, 4))]
        ages: "tuple[int, ...]" = ()
        if turn % 2:
            ages = (draw.randrange(91, 126),)
            said[draw.randrange(len(said))] = _written(draw.choice(SAID), ages[0])
        if turn % 3 == 0:
            said += [_numbered(draw.choice(CUT), draw)]
        text = draw.choice((". ", "; ")).join(said)
        assert taxonomy.ages_beside_a_person(text) == ages, text


def test_a_number_and_a_letter_that_are_a_whole_cell_follow_the_persons_answer() -> None:
    """`97 F` in a column of its own is a temperature as often: with more words, or with years, it says an age."""
    for cell in ("97 F", "95F", "95 M", "95/F", "95 female", "95 WF"):
        assert taxonomy.ages_beside_a_person(cell) == (), cell
        assert taxonomy.ages_beside_a_person(cell + " with cough") != (), cell
    assert taxonomy.ages_beside_a_person("95yoF") == (95,)


def test_a_long_note_is_read_in_a_time_that_grows_as_it_does() -> None:
    """Eight times the note takes well under the 64 times of a reader that looks back over all of it. The short one is long
    enough for a clock that ticks 64 times a second (Windows)."""
    took = []
    for size in (80_000, 640_000):
        note = "Pt 95F with a fall, temp 97 F, HR 95 AF, walked 100 M. " * (size // 55)
        best = min(_seconds(note) for _ in range(3))
        took += [best]
    assert took[1] < 24 * took[0], took


def test_the_writer_reads_no_more_than_the_words_beside_a_number(monkeypatch: pytest.MonkeyPatch) -> None:
    """Also in a chain with no space in it, where every number would else be asked with the whole text."""
    asked: "list[int]" = []
    monkeypatch.setattr(taxonomy, "an_age_beside_a_person", lambda before, number, behind: asked.append(len(before + behind)) or False)
    for piece in ("F/95,", "95F,", "F/95 ", "95F with a fall. ", "(((95F "):
        tokens = inside_text.word_tokens(piece * 400)
        asked.clear()
        for at in range(len(tokens)):
            if tokens[at][0] == "n":
                inside_text._beside_a_person(tokens, at)
        assert asked and sum(asked) <= 20 * len(piece) * 400, piece


def _seconds(note: str) -> float:
    began = time.process_time()
    assert len(taxonomy.ages_beside_a_person(note)) == note.count("95F with")
    return max(time.process_time() - began, 1e-4)


# One mistake on purpose a rule, with a sentence it reads wrongly.
MISTAKES = (
    # (Plan P4-D771: `yoF` is read by the words of years as well now, so the list is asked with the `y` that only it reads.)
    ("_YEARS_BEFORE_A_LETTER", (), "95yF seen", (95,)),
    ("_PERSON_LETTERS_TWO", frozenset(("wf", "wm", "bf", "bm", "af", "am", "hf")), "95 HF clinic", ()),
    ("_PERSON_LETTERS_TWO", frozenset(), "95 WF with cough", (95,)),
    ("_PERSON_WORDS", frozenset(), "95 male, stable", (95,)),
    ("_PEOPLE_COUNTED", frozenset(), "95 female staff enrolled", ()),
    ("_PEOPLE_ENDINGS", (), "95 male cardiologists", ()),
    ("_BETWEEN_PEOPLE", frozenset(), "95 male healthy volunteers", ()),
    ("_COUNTED_AND", frozenset(), "95 female visits were made", ()), ("_ONLY_PEOPLE_ARE", frozenset(), "95 male plumbers enrolled", ()),
    ("_BEFORE_ONE", frozenset(), "this 95 female volunteers at church", (95,)),
    ("_PEOPLE_JOINTS", frozenset(), "95 male and 100 female", ()),
    ("_TEMPERATURE_AFTER_AT_THE_END", frozenset(), "97 F temp, HR 80", ()),
    ("_GOES_ON_AS_A_TEMPERATURE", frozenset(), "97 F temp on arrival", ()),
    ("_PATIENT_WORDS", frozenset(), "104F with chest pain", (104,)),
    # (P4-D771: `VS 97 F 82 18 120/80` is a temperature by the signs beside it too, so the word is asked alone.)
    ("_TEMPERATURE_WORDS", frozenset(), "vitals 97 F this morning", ()),
    ("_TEMPERATURE_AFTER", frozenset(), "97 F oral on arrival", ()),
    ("_DEGREES_BEFORE", frozenset(), "kept at 95 F for a week", ()),
    ("_READINGS_BEFORE", frozenset(), "temp 97 F with chills", ()),
    ("_AFTER_A_TEMPERATURE", frozenset(), "kept at 95 F for a week", ()),
    ("_GOES_ON_AS_A_COUNT", frozenset(), "95 male and 100 female per site", ()),
    ("_COUNTED_GLUED", frozenset(), "95F patients", ()),
    ("_COUNTED_OVER", frozenset(), "95 male this year", ()),
    ("_COUNTED_TIMES", frozenset(), "95 male this year", ()),
    ("_COUNTED_OR_SAID", frozenset(), "95 female visits her daughter", (95,)),
    ("_WHO_IS", frozenset(), "she is 95", (95,)),
    # (P4-D771: the lists `_IS_THAT_OLD` and `_AFTER_THAT_OLD` are gone, for the words that may stand around an age were never all
    # in them; what a number measures or counts is listed instead, each list left out in tests/test_one_reader_of_old_ages.py.)
    ("_NOT_COUNTED_GLUED", frozenset(), "95M and 94F were admitted", (95, 94)),
    ("_WARM_LEAST", 109, "101 F this morning", ()),
    ("_LENGTH_WORDS", frozenset(), "walked 100 M with walker", ()),
    ("_WORDS_LOOKED_BACK_FOR_A_LENGTH", 4, "walked in the hallway today 95 M with help", ()),
    ("_LENGTH_AFTER", frozenset(), "100 M walk with cane", ()),
    ("_LENGTH_OR_PERSON", frozenset(), "95M hallway", ()),
    ("_GOES_ON_AS_A_LENGTH", frozenset(), "95M long corridor", ()),
    ("_TRACER_WORDS", frozenset(), "Tc 99M sulfur colloid", ()),
    ("_MEASURES_BEFORE", frozenset(), "bed 95F by the window", ()),
    ("_LINKS_BEFORE", frozenset(), "pulse of 95 F arm", ()),
    ("_BEFORE_A_PERSON", frozenset(), "Pt 95 BM today", (95,)),
    ("_TURNED", frozenset(), "just turned 95", (95,)),
    ("_TURNED_THINGS", frozenset(), "OR table turned 95 for access", ()),
    ("_BIRTHDAY", frozenset(), "had her 95th birthday", (95,)),
    ("_NO_YEARS_AFTER", frozenset(), "turned 95 degrees to the left", ()),
    ("_SENTENCE_ENDS", frozenset(), "Temp 98.6. 104F with cough", (104,)),
    ("_SHORTENED_WITH_A_POINT", frozenset(), "temp. 96 F", ()),
)


@pytest.mark.parametrize("told", [
    "{}F oral antibiotics started", "{}F skin intact", "{}F oral and skin care", "{}F rectal exam deferred", "{}F ear irrigated",
    "{}F core needle biopsy done", "{}F, oral antibiotics started", "{}M course complicated by delirium", "{}M away from home",
    "{}M long history of falls", "{}M deep vein thrombosis", "{}M wide complex tachycardia", "{}M viral pneumonia",
    "{}M lap chole yesterday", "{}M run over by a cart", "{}M hallway patient", "{}M platelets low",
])
def test_what_goes_on_about_the_person_is_no_temperature_and_no_length(told: str) -> None:
    """A place where a temperature is taken, or a word of a length, opens what is said of a person as often (plan P4-D767).
    MUTANTS: any word after the place a temperature's; every one of `_LENGTH_OR_PERSON` a length."""
    ages = (91, 95, 97, 109, 112) if "}F" in told else AGES
    assert [age for age in ages if taxonomy.ages_beside_a_person(told.replace("{}", f"{age}")) != (age,)] == []


@pytest.mark.parametrize("told, ages", [
    ("95F ear pain 3/10", (95,)), ("95 F oral pain 3/10", (95,)), ("History obtained from 95F with dementia", (95,)),
    ("History obtained from 95F, dementia", (95,)), ("Consent given to 95F who agreed", (95,)), ("Fever in 95F, dementia", (95,)),
    ("Febrile 95F lives alone", (95,)), ("Afebrile. 95F with cough", (95,)), ("Vitals reviewed 95F lives alone", (95,)),
    ("No fever, 95F with cough", (95,)),
    ("95M and 94F wife admitted after collision", (95, 94)), ("95M and 94F", (95, 94)), ("MVC: 95M and 94F.", (95, 94)),
    ("95F, 96M husband here", (95, 96)), ("95M/94F couple in a collision", (95, 94)), ("95 male and 94 female admitted", (95, 94)),
    ("95M and 94F were admitted", (95, 94)), ("95F staff called family", (95,)), ("95F children at bedside", (95,)),
    ("Gait unsteady 95M with dementia", (95,)), ("Interviewed 95F daughter present", (95,)), ("95F symptoms were mild", (95,)),
    ("she is 95", (95,)), ("Pt was 95 and living alone", (95,)), ("mother is now 95.", (95,)), ("seen with wife who is 95, lives alone", (95,)),
    ("95M reads newspaper daily", (95,)), ("95 female visits her daughter", (95,)), ("95 male tests positive", (95,)),
    ("95 male stays with his son", (95,)), ("95 female calls for help", (95,)), ("95 female last week fell", (95,)), ("95 male fell last month", (95,)),
    ("This 95 female stays in her own home", (95,)), ("95 female stays in her own home", (95,)), ("95 male visits every week", (95,)),
    ("95 female visits in the day room", (95,)), ("95 male controls his diabetes with diet", (95,)), ("95F controls bp with diet", (95,)),
    ("95 female relatives interviewed", (95,)), ("95 male labs tested", (95,)), ("95 female stays in this facility", (95,)),
    ("95 female visits last week for falls", (95,)), ("95 female children at bedside", (95,)), ("95 male episodes of syncope", (95,)),
    ("95 female admissions for CHF twice", (95,)), ("95 male surgeries on both knees", (95,)),
])
def test_a_word_before_an_age_or_a_joint_after_it_does_not_hide_it(told: str, ages: "tuple[int, ...]") -> None:
    """The second outside reading of 0.1.1: a score after a pain, a word that leads to a number and an `and` each hid an age (plan P4-D768).
    MUTANTS: a pain with a score a temperature's; any of `_DEGREES_BEFORE` enough alone; a joint enough to count."""
    assert taxonomy.ages_beside_a_person(told) == ages
    assert twin_checks._old_ages_in(told) == set(ages)


@pytest.mark.parametrize("told", [
    "95M and 94F patients", "95 M and 94 F", "95 male and 94 female in total", "95M and 94F enrolled", "95 M and 94 F (48%)",
    "95F patients", "temp 97 F with chills", "Temp is 97F with rigors", "from 94 F to 96 F", "vitals 97F 120/80", "kept at 95 F for a week",
    "95 male admissions this month", "95 female referrals last month", "95 male beds occupied", "95 female outpatient visits",
    "95 male visits in total", "95 female discharges last week", "95 male this year", "95 female ED visits per week",
    "95 female visits in 2019", "95 male stays in total", "95 female visits in this month", "95 female visits were made", "95 male controls",
    "he is 95 kg", "pt is 95 on room air", "she is 95% on RA", "sat is 95", "pt HR is 95",
])
def test_two_counts_and_a_reading_said_as_one_stay_no_age(told: str) -> None:
    assert taxonomy.ages_beside_a_person(told) == ()


@pytest.mark.parametrize("name, mistake, sentence, right", MISTAKES)
def test_mutant_each_rule_left_out_reads_a_sentence_wrongly(
    name: str, mistake: object, sentence: str, right: "tuple[int, ...]", monkeypatch: pytest.MonkeyPatch,
) -> None:
    assert taxonomy.ages_beside_a_person(sentence) == right
    assert hasattr(taxonomy, name)
    monkeypatch.setattr(taxonomy, name, mistake)
    assert taxonomy.ages_beside_a_person(sentence) != right


# The forms of a made-up note, with how each is read back from the twin (of a bare F the ages below a warm person's degrees).
FORMS = {
    "{}yo{}": r"\b(\d+)yo[FM]\b", "{} yo{}": r"\b(\d+) yo[FM]\b", "{}{}": r"\b(?:(\d+)M|(9[0-7])F)\b", "{}/{}": r"\b(\d+)/[FM]\b",
    "Pt {} W{}": r"\b(\d+) W[FM]\b", "turned {}, {}": r"turned (\d+)", "{}th birthday {}": r"\b(\d+)th birthday",
}
ENDINGS = ("with chest pain", "admitted after a fall", "with mild cough", "here for a check", "with back pain")


def _notes(seed: int = 5) -> "tuple[list[str], list[int]]":
    """Invented remarks, a form of an age in each, and a temperature after its word in half."""
    draw = random.Random(seed)
    cells = []
    for row in range(ROWS):
        said = list(FORMS)[row % len(FORMS)].format(draw.randrange(50, 100), draw.choice("FM"))
        warm = f", temp {draw.choice((96, 97, 97, 98, 98, 98, 99, 99, 100, 101))} F today" if draw.random() < 0.5 else ""
        cells += [f"{said} {draw.choice(ENDINGS)}{warm} {' '.join(draw.choice(remarks.WORDS) for _ in range(4))}"]
    return cells, [row % PEOPLE for row in range(ROWS)]


def _old_in(cells: "list[str]") -> "dict[str, int]":
    """How many ages of 90 to 125 the texts say, form by form, read by patterns of the test's own."""
    said = {form: [int(next(filter(None, each.groups()))) for cell in cells for each in re.finditer(FORMS[form], cell)] for form in FORMS}
    return {form: sum(90 <= age <= 125 for age in said[form]) for form in FORMS}


def _warm_in(cells: "list[str]") -> int:
    return sum(len(re.findall(r"temp (?:9[6-9]|10[01]) F", cell)) for cell in cells)


def test_no_made_up_remark_says_an_old_age_and_without_the_reader_they_do(monkeypatch: pytest.MonkeyPatch) -> None:
    """The mistake on purpose: a program that reads none of them says them in its remarks, and its last check lets them pass."""
    cells, persons = _notes()
    assert min(_old_in(cells).values()) > 30
    twin, _entry = remarks._twin(cells, persons)
    assert _old_in(twin) == dict.fromkeys(FORMS, 0)
    assert [cell for cell in twin if twin_checks._old_ages_in(cell)] == []
    monkeypatch.setattr(taxonomy, "_a_persons_age", lambda words, at: 0)
    before, _entry = remarks._twin(cells, persons)
    assert min(_old_in(before).values()) > 10
    assert [text for text in ("95yoF with cough", "95F with cough", "turned 95 today") if twin_checks._old_ages_in(text)] == []
    # ...and a temperature stays one: as many of 96 to 101 stand after their word as without the reader, within a third.
    assert _warm_in(twin) > 2 * _warm_in(before) / 3 > 40


def test_a_label_that_says_one_is_asked_about_or_capped() -> None:
    """Shared by thirty people, the exact age is still above 89: the column is held, or the age written 90."""
    for label in ("95yoF with a fall", "95F with a fall", "95 male, fell", "just turned 95", "her 95th birthday"):
        cells = [label] * 30 + ["70F with a fall"] * 30 + ["seen today"] * 30
        assert taxonomy.levels_holding_identifier_words(cells, frozenset(), 11) == [label.lower()], label
    held = [label for label in ("temp 97 F today", "walked 100 M today", "HR 95 AF today", "97 F oral on arrival", "95 male doctors enrolled",
                                "95 male and 100 female participants enrolled", "95 female staff enrolled", "METOPROLOL TARTRATE 100 M") for _ in range(30)]
    assert taxonomy.levels_holding_identifier_words(held, frozenset(), 11) == []


def _learned(text: str) -> str:
    """A remark as its column is learned from, where many people have every number in it."""
    tokens = inside_text._numbers_stood_in([inside_text.word_tokens(text)], remarks._few("777"), {}, False)[0]
    return "".join(written for _kind, written in tokens)


def test_a_count_a_temperature_a_length_and_a_dose_are_learned_as_written() -> None:
    """The outside reading of 0.1.1 found `METOPROLOL TARTRATE 100 M` and `97 F` learned with 84 in them."""
    for form in COUNTS + TEMPERATURES + LENGTHS + MEDICINES + CUT + ("{} F", "{} M"):
        for age in (92, 97, 100, 110):
            text = form.replace("{}", f"{age}").replace("[]", f"{205 - age}")
            assert _learned(text) == text
    for sentence in SAID + SAID_WHERE_NOT_WARM:
        text = _written(sentence, 95)
        assert _learned(text) != text and twin_checks._old_ages_in(_learned(text)) == frozenset(), text


# What stands after the letter in a note, and the marks before it: put together at random with the sentences above.
_BEHIND = ("s/p fall", "c/o pain", "h/o stroke", "with cough", "w/ cough", "admitted", "here for a check", "p/w fever", "w/o pain")
_LETTERS = ("F", "M", "f", "m", "WF", "BM", "yoF", "male", "lady", "/F", "/M", "-F")
_JOINTS = (" ", ", ", ". ", "; ", " - ", ": ", " (", "/", "\n", "\t", "   ", " and ")


def _put_together(draw: random.Random) -> str:
    """A text of one to three of the sentences above, joined and at times cut as a made-up remark is."""
    said = []
    for _ in range(draw.randrange(1, 4)):
        age = draw.randrange(88, 127)
        said += [draw.choice((
            _written(draw.choice(SAID + SAID_WHERE_NOT_WARM), age), draw.choice(PLAIN),
            _numbered(draw.choice(draw.choice((COUNTS, TEMPERATURES, LENGTHS, MEDICINES, CUT))), draw),
            f"{age}{draw.choice(('', ' ', '  '))}{draw.choice(_LETTERS)}{draw.choice(('', ',', '.', ';', ' -', ':'))} {draw.choice(_BEHIND)}",
        ))]
        said += [draw.choice(_JOINTS)]
    text = "".join(said[:-1])
    if draw.random() < 0.4:
        tokens = inside_text.word_tokens(text)
        at = draw.randrange(len(tokens))
        text = "".join(written for _kind, written in tokens[at:at + draw.randrange(3, 24)])
    return text


def _read_apart(texts: "list[str]") -> "list[str]":
    """The texts in which the writer of made-up texts and the last check do not read the same ages beside a person, number by number: one it lets pass would refuse a good twin, one it reads alone changes a temperature, a dose or a length for nothing."""
    found = []
    for text in texts:
        tokens = inside_text._tokens_read(text)
        wholes = {at: inside_text._number_parts(written)[1] for at, (kind, written) in enumerate(tokens) if kind == "n"}
        old = [at for at in wholes if len(wholes[at]) < 4 and 90 <= int(wholes[at]) <= 125]
        writer = [int(wholes[at]) for at in old if inside_text._beside_a_person(tokens, at)]
        says = {int(wholes[at]) for at in old if inside_text._says_90(tokens, at)}
        if tuple(writer) != taxonomy.ages_beside_a_person(text) or twin_checks._old_ages_in(text) - says:
            found += [text]
    return found


def test_the_writer_and_the_last_check_read_the_same_ages(monkeypatch: pytest.MonkeyPatch) -> None:
    """Eight thousand texts put together at random, both ways; then the two mistakes on purpose: too few words read beside a number, and one added behind it."""
    draw = random.Random(3)
    texts = [_put_together(draw) for _ in range(8000)]
    assert sum(taxonomy.ages_beside_a_person(text) != () for text in texts) > 2000
    assert _read_apart(texts) == []
    # ...what the outside reading of 0.1.1 found changed or refused.
    said = {"97 F": False, "95 M": False, "METOPROLOL TARTRATE 100 M": False, "walked in the hallway today 95 M": False, "98.6 F this morning": False,
            "101 F, s/p fall": True, "92 m, c/o pain": True, "calm/bed turned 95": True, "95 M, 97 F, HR 80": True}
    for text in said:
        tokens = inside_text._tokens_read(text)
        assert any(inside_text._says_90(tokens, at) for at in range(len(tokens)) if tokens[at][0] == "n") is said[text], text
    assert _read_apart(list(said)) == []
    with monkeypatch.context() as few:
        few.setattr(taxonomy, "WORDS_BESIDE_AN_AGE", 2)
        assert _read_apart(texts) != []
    whole = taxonomy.an_age_beside_a_person
    monkeypatch.setattr(taxonomy, "an_age_beside_a_person", lambda before, number, behind: whole(before, number, behind + " x"))
    assert {"97 F", "95 M", "METOPROLOL TARTRATE 100 M"} <= set(_read_apart(list(said)))


@pytest.mark.parametrize("told", [
    "95yoF with cough", "95 yo F with cough", "95F with cough", "turned 95 today", "she is 95", "had her 95th birthday", "aged ninety four years",
    "ninety four year old", "in her nineties", "one hundred and two years old", "This 95 female stays in her own home", "95 years old",
])
def test_any_white_space_parts_the_words_of_an_age(told: str) -> None:
    """A note goes on on the next line in the middle of an age: `ninety` and `four` there were two words that say none (plan P4-D770).
    MUTANT: a space and a hard space alone between the words."""
    read = twin_checks._old_ages_in(told)
    assert read
    for space in ("  ", "\t", "\n", "\r\n", "\u00a0", "\u2009", "\u3000"):
        spaced = told.replace(" ", space)
        assert (space, twin_checks._old_ages_in(spaced)) == (space, read)
        assert taxonomy.ages_beside_a_person(spaced) == taxonomy.ages_beside_a_person(told)
        assert taxonomy.ages_in_figures(spaced).split() == taxonomy.ages_in_figures(told).split()
