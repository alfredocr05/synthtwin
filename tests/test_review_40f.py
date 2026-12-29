"""Release 40f's outside review (I40F): the fix round's cases for its items 1, 2, 6, 7, 8, 9 and 10 (lane FIX-A).

- Item 1: a name that says a device, an account, a serial or a record holds its column in EVERY form a name writes
  the word -- its plural (`devices`, `accounts`) and joined to a key word (`deviceid`, `acctno`) -- at Enter's short
  code lists (the owner's ruling Q2), at the diagnosis codes read unasked (ruling Q3), at the short list of plan
  P4-D453, at the second asking of a typed `code`, and at C4's code exemption. Read as whole words only, `devices_id`
  wrote 26 real serials into every twin cell at Enter, and `devices` 19,900 cells with nobody at the keyboard
  (measured at 20,000 rows on release 40f's merged head).
- Item 2: a patient key split in two uneven parts -- one of them under a tenth of the owner's floor of people -- is
  still read as one key, so an outcome five patients hold is never published.
- Item 6: `hide` typed at the ID numbers' list keeps a ward hidden as Enter does, never as the person.
- Item 7: Enter at the subject prompt's second asking takes only the column the prompt's own Enter names.
- Item 8: a column's name quoted in a notice is never put into plain words.
- Items 9 and 10: what an answer does to the twin is said at the smallest group in force, in patients where they are
  named, and promises nothing the twin may not keep.

Every table is invented here, small, with the owner's two floors lowered by this file alone (as
tests/test_askfix_round.py lowers them). Each case names the mutant it is red on.
"""

from __future__ import annotations

import csv
import json
import pathlib
import random

import pytest

import test_askfix_round as lane
import test_q_flow_one_round as flow
from synthtwin import asking, cli, parsing, results, taxonomy, twin_checks

ROW_FLOOR = 1000
PEOPLE_FLOOR = 100


@pytest.fixture(autouse=True)
def _small_floors(monkeypatch: pytest.MonkeyPatch) -> None:
    """The table floor at 1,000 rows and 100 people, for this file's small tables only."""
    monkeypatch.setattr(parsing, "TABLE_ROW_FLOOR", ROW_FLOOR)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", PEOPLE_FLOOR)


# -- item 1: the device's, account's, serial's and record's words in every form ---------------------------------

# The words of the class, generated from the product's own lists (never picked): every identifying word of a name
# but the bare key words and the date's words, which are read whole only, and every word of a device's numbers.
_DATE_AND_KEY_WORDS = frozenset({"dob", "birth", "born", "death", "date", "day", "uid", "uuid", "guid"})
# ...and the words read only beside a key word or joined to one (the second release review's items 2, 4 and 14):
# a record's short word and the places' codes, written here, not read off the product's lists, so a list emptied is
# a list the sweep still asks about.
_WORDS_BESIDE_A_KEY = ("rec", "cnty", "cty", "fips", "zcta", "tract", "geoid", "hrr", "hsa", "msa", "cbsa", "puma")
# ...and the one word read in no plural: a relative's (`relatives_with_cancer` is a family-history flag). Every
# other class word is read in its plural too (the third outside review's item 1: `policies`, `plans_id`).
_WORDS_IN_NO_PLURAL = ("relative",)


def _class_words() -> "list[str]":
    words = (
        set(taxonomy.IDENTIFYING_NAME_WORDS) - set(taxonomy.KEY_WORDS_OF_A_CODE_LIST) - _DATE_AND_KEY_WORDS
    ) | set(taxonomy.DEVICE_NUMBER_WORDS) | set(_WORDS_BESIDE_A_KEY)
    return sorted(words)


def _plurals(word: str) -> "list[str]":
    forms = [word + "s"]
    if word[-1:] in ("s", "x", "z") or word[-2:] in ("ch", "sh"):
        forms += [word + "es"]
    if word[-1:] == "y" and word[-2:-1] not in "aeiou":
        forms += [word[:-1] + "ies"]
    return forms


def _generated_names() -> "list[str]":
    """Each class word as written and as its plurals -- a relative's and the words read only beside a key as written
    only -- alone (but a word read only beside a key), beside a key word, joined to one on either side, in small
    letters and in capitals joined as a camel's back, and after a qualifier."""
    names: "list[str]" = []
    for word in _class_words():
        plural = word not in _WORDS_IN_NO_PLURAL and word not in _WORDS_BESIDE_A_KEY
        for form in [word] + (_plurals(word) if plural else []):
            shapes = [] if word in _WORDS_BESIDE_A_KEY else [[form]]
            for key in sorted(taxonomy.KEY_WORDS_OF_A_CODE_LIST):
                shapes += [[form, key], [form + key], [key + form]]
            for shape in shapes + [["pump"] + one for one in shapes]:
                names += ["_".join(shape), "".join(one.capitalize() for one in shape)]
    return names


def test_a_name_saying_a_device_an_account_or_a_record_holds_its_column_in_every_form_it_is_written() -> None:
    """Item 1's whole class, generated: no form of a device's, an account's, a serial's or a record's word is read as
    a short list of codes at Enter, as diagnosis codes, as plan P4-D453's short list, or freed by C4 when answered
    `code`; every one is asked once more where `code` is typed. The control names of the public diabetes table keep
    their readings: its three code columns named as keys are still Enter's short code lists, its diagnoses codes.

    MUTANTS: `taxonomy.identifying_name_word` reading each word whole only (its plural and joined forms taken out)
    -- `devices_id`, `accounts`, `deviceid` and thousands more read as codes; `taxonomy.PLACE_CODE_WORDS` emptied --
    `hrr_id`, `tract_no` and the other place codes read as codes, and `cnty_id` asked nothing more; the place readers
    taken out of `key_named_codes` -- `county_id` listed as codes while the place hold holds it.
    """
    short = [f"{value}" for value in range(31, 57)]
    icd = ["31", "v32", "v33", "250.01", "428"]
    missed: "list[tuple[str, str]]" = []
    names = _generated_names()
    assert len(names) > 5000
    for name in names:
        if taxonomy.key_named_codes(name, short):
            missed += [(name, "Enter's short code list")]
        if not cli._identifying_word(name):
            missed += [(name, "no second asking")]
        if twin_checks._named_only_as_a_key(name):
            missed += [(name, "C4 frees it")]
        if taxonomy.levels_read_as_diagnosis_codes(name, icd):
            missed += [(name, "diagnosis codes unasked")]
        if taxonomy.levels_read_as_codes(name, short, len(short)):
            missed += [(name, "the short list of P4-D453")]
    assert missed == [], (len(missed), missed[:20])
    # ...AND A PLACE SMALLER THAN A STATE BY ITS NAME, in the same forms, is no short list of codes at Enter nor
    # freed by C4 (the release review's privacy item: `cnty_id`, `fips_id`); `place_of_service_id` stays one.
    for word in sorted(taxonomy.PLACE_WORDS):
        for key in sorted(taxonomy.KEY_WORDS_OF_A_CODE_LIST):
            for name in (f"{word}_{key}", f"{word}{key}", f"{key}{word}", f"pump_{word}_{key}"):
                if taxonomy.key_named_codes(name, short) or twin_checks._named_only_as_a_key(name):
                    missed += [(name, "a place read as codes")]
    assert missed == [], (len(missed), missed[:20])
    for name in ("admission_kind_id", "discharge_disposition_id", "admission_source_id", "ward_id", "ward_no"):
        assert taxonomy.key_named_codes(name, ["1", "2", "8"]), name
        assert cli._identifying_word(name) == "", name
    # ...and a key under no word of the owner's keeps its question at Enter, as in release 40e (the fifth outside
    # review's item 1, the coordinator's rule): `place_of_service_id` is no identifier, and no short list at Enter.
    assert cli._identifying_word("place_of_service_id") == ""
    assert not taxonomy.key_named_codes("place_of_service_id", ["1", "2", "8"])
    for name in ("diag_1", "diag_2", "diag_3"):
        assert taxonomy.levels_read_as_diagnosis_codes(name, ["428", "250.01", "v57"]), name
    # ...a date's word and a bare key's are read whole, as before: a span of days is no date.
    assert taxonomy.levels_read_as_codes("care_days", short, len(short))
    assert taxonomy.identifying_name_word("devices_id") == "device"
    assert taxonomy.identifying_name_word("AcctNo") == "acct"


def test_enter_keeps_the_serials_of_a_column_named_for_devices_hidden(tmp_path: pathlib.Path) -> None:
    """Item 1 at Enter: `devices_id`, 26 serials of two figures each shared by some 65 patients, is no short list of
    codes -- the column stays a record number, made up, and no serial reaches any file.

    MUTANT: `taxonomy.identifying_name_word` reading each word whole only -- Enter reads the serials as codes and
    writes them into the twin.
    """
    serials = [f"{31 + serial}" for serial in range(26)]
    table, _patients = lane._wards(tmp_path / "plural", "devices_id", serials)
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    folder = table.parent / "visits-synthtwin"
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)["devices_id"] == taxonomy.ROLE_IDENTIFIER
    with open(folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("devices_id")
    questions = json.loads((folder / "visits-questions.json").read_text(encoding="utf-8"))
    written = set(lane._texts(document)) | set(lane._texts(questions)) | {row[at] for row in twin[1:]}
    assert not written & set(serials)
    assert "read devices_id as codes" not in said


def test_nobody_at_the_keyboard_reads_no_device_s_serials_as_diagnosis_codes(tmp_path: pathlib.Path) -> None:
    """Item 1 with nobody at the keyboard: 120 patients of 20 visits; `devices` holds three serials many patients
    share (`31`, `V32`, `V33`, the shape of diagnosis codes) and one five patients hold on their 100 visits; the
    patient typed (`--person`: ruling Q1, which took it by its name with nobody at the keyboard, is gone since lane
    FIXD1), and the column is not read as diagnosis codes -- it is held whole, and
    no serial reaches the twin (the review's table, at the lowered floors).

    MUTANT: `taxonomy.identifying_name_word` reading each word whole only AND the diagnosis name taken out of the
    unasked reading (the third outside review's lock: `devices` says no diagnosis) -- the three common serials
    published and written into most of the twin's cells. Each alone holds them.
    """
    draw = random.Random(89)
    folder = tmp_path / "devices"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "devices", "origin_group"])
        for patient in range(120):
            for _visit in range(20):
                serial = "V34" if patient < 5 else draw.choice(("31", "V32", "V33"))
                writer.writerow([f"{300000 + 11 * patient}", serial, draw.choice(("A", "B", "C"))])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{path}", "--person", "patient_nbr"], screen=screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    assert "TAKEN BY ITS NAME" not in "".join(text for _stream, text in screen)
    twin_folder = folder / "visits-synthtwin"
    document = json.loads((twin_folder / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)["devices"] == taxonomy.ROLE_IDENTIFIER
    with open(twin_folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("devices")
    assert not {row[at] for row in twin[1:]} & {"31", "V32", "V33", "V34"}


# -- item 2: a patient key split in two uneven parts ---------------------------------------------------------------


@pytest.mark.parametrize("holders", ["small part", "large part"])
def test_a_patient_key_split_in_two_uneven_parts_is_read_together(tmp_path: pathlib.Path, holders: str) -> None:
    """Item 2: 100 patients of 20 rows; `key_a` names 9 of them (under a tenth of the lowered floor of 100 people)
    and is blank elsewhere, `key_b` names the other 91. Each part is blank where the other names, so the two are read
    together and each counts the other columns in its people: an outcome five patients hold -- in either part -- is
    never published, as before lane ASKFIX.

    MUTANTS: `profile._split_key_parts` returning no part AND `profile._composite_groups` returning no group AND
    `profile._could_be_the_person` returning False -- three readings hold this key, each on its own (the release
    review's blocker reads `key_b`, 91 values, as a possible person; the second outside review's pairs read the two
    together) -- the outcome is published with the count of its 100 rows; on 6c0dbbac, red.
    """
    draw = random.Random(97)
    folder = tmp_path / "uneven"
    folder.mkdir()
    path = folder / "visits.csv"
    rare = set(range(5)) if holders == "small part" else set(range(50, 55))
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key_a", "key_b", "outcome", "score"])
        for patient in range(100):
            for _visit in range(20):
                first = f"P{100000 + patient}" if patient < 9 else ""
                second = f"P{100000 + patient}" if patient >= 9 else ""
                outcome = "relapse" if patient in rare else draw.choice(("well", "ill"))
                writer.writerow([first, second, outcome, f"{draw.randint(0, 9)}"])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{path}"], screen=screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    written = (folder / "visits-profile.json").read_text(encoding="utf-8") + "".join(text for _stream, text in screen)
    assert "relapse" not in written


@pytest.mark.parametrize("holders", ["smallest part", "middle part"])
def test_a_patient_key_split_in_three_small_parts_is_read_together(tmp_path: pathlib.Path, holders: str) -> None:
    """Item 2 where no part could be the person on its own: 100 patients of 20 rows split 9 / 60 / 31 across `key_a`,
    `key_b` and `key_c` (none more different values than a short list of codes, none named for a person), each blank
    where another names. The tenth's rule admits only the 60 and the 31, which together name 92 people, under the
    lowered floor of 100; read as the parts they are -- each named where the others are blank -- the three name all
    100, each counts the others in its people, and an outcome five patients hold is never published.

    MUTANTS: `profile._tuples_named` counting nothing (no part here could be the person alone, so the reading
    together is the only one), or `profile._split_key_parts` returning no part AND `profile._composite_groups`
    returning no group (each reads the three together) -- the outcome is published with the count of its rows.
    """
    draw = random.Random(101)
    folder = tmp_path / "three"
    folder.mkdir()
    path = folder / "visits.csv"
    rare = set(range(5)) if holders == "smallest part" else set(range(20, 25))
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key_a", "key_b", "key_c", "outcome", "score"])
        for patient in range(100):
            part = 0 if patient < 9 else 1 if patient < 69 else 2
            for _visit in range(20):
                keys = ["", "", ""]
                keys[part] = f"P{100000 + patient}"
                outcome = "relapse" if patient in rare else draw.choice(("well", "ill"))
                writer.writerow([*keys, outcome, f"{draw.randint(0, 9)}"])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{path}"], screen=screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    written = (folder / "visits-profile.json").read_text(encoding="utf-8") + "".join(text for _stream, text in screen)
    assert "relapse" not in written


def test_columns_written_on_every_row_are_no_parts_of_a_split_key() -> None:
    """Item 2's other side: two parts of a split key each name somebody where the other names nobody, on more rows
    than both name; columns written on every row -- the public table's admission and discharge codes -- or blank here
    and there beside each other, or a full column beside a sparse one, are no parts, whatever their number of values.

    MUTANT: `_split_key_parts` marking every pair with a row named by one alone -- the sparse blanks read as parts.
    """
    from synthtwin import profile

    assert profile._split_key_parts([["a", "", "b"], ["", "c", ""]]) == [True, True]
    assert profile._split_key_parts([["1", "2", "3"], ["4", "4", "5"]]) == [False, False]
    assert profile._split_key_parts([["1", "", "3"], ["4", "4", "5"]]) == [False, False]
    assert profile._split_key_parts([["1", "", "3", "4", "5", "6"], ["4", "4", "", "5", "6", "7"]]) == [False, False]
    assert profile._split_key_parts([["a", "b", "", ""], ["", "", "c", "d"], ["1", "1", "1", "1"]]) == [True, True, False]
    assert profile._split_key_parts([["", ""], ["", ""]]) == [False, False]


# -- item 6: `hide` typed at the ID numbers' list --------------------------------------------------------------------


def _wards_beside(folder: pathlib.Path, patient: str) -> pathlib.Path:
    """2,400 visits of about 1,700 patients under ``patient``, each patient on one of six wards (`ward_id`)."""
    draw = random.Random(101)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "visits.csv"
    keys = lane._keys(2400, 1.4, 29)
    ward = {key: f"{1 + place % 6}" for place, key in enumerate(sorted(set(keys)))}
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([patient, "ward_id", "origin_group", "time_in_hospital"])
        for key in keys:
            writer.writerow([key, ward[key], draw.choice(("A", "B", "C")), f"{draw.randint(1, 14)}"])
    return path


@pytest.mark.parametrize("typed", ["ward_id hide", "ward_id record number"])
def test_hide_typed_at_the_list_never_makes_a_ward_the_person(tmp_path: pathlib.Path, typed: str) -> None:
    """Item 6, with the table floor's people refusal ON (the suite turns it off): `ward_id hide` typed at the ID
    numbers' list beside a patient column nobody named keeps the ward hidden as Enter does -- the table is not
    refused for holding six "people" -- and beside a named patient it is an ID number, which the questions file does
    not keep as a person for the next run.

    MUTANT: `hide` handed to `_answer_taken` again -- the ward said to name the people: the first table is refused,
    the second's file keeps the ward's answer as the person's.
    """
    table = _wards_beside(tmp_path / "unnamed", "chart_ref")
    keyboard = flow._Planned({"LOOK LIKE ID NUMBERS": f"1, {typed}"}, table.parent / "visits-synthtwin")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}"], screen=screen, ask=keyboard, small_tables_refused=True)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    document = lane._described(table)
    assert lane._settings_named(document) == []
    assert lane._roles(document)["ward_id"] == taxonomy.ROLE_IDENTIFIER
    assert "Kept hidden as you answered at the list of ID numbers (hide, or its 1 or 2), no column being named as the patient: ward_id" in " ".join(said.split())
    named = _wards_beside(tmp_path / "named", "patient_nbr")
    keyboard = flow._Planned({"LOOK LIKE ID NUMBERS": f"1, {typed}"}, named.parent / "visits-synthtwin")
    result = cli.run(["twin", f"{named}"], screen=[], ask=keyboard, small_tables_refused=True)
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    assert lane._settings_named(lane._described(named)) == ["patient_nbr"]
    questions = json.loads((named.parent / "visits-synthtwin" / "visits-questions.json").read_text(encoding="utf-8"))
    entries = [
        entry for section in questions.values() if isinstance(section, list)
        for entry in section if isinstance(entry, dict) and entry.get("column") == "ward_id"
    ]
    assert entries
    for entry in entries:
        for choice in entry["answers_you_can_give"]:
            assert not f"{choice['means']}".startswith(cli._PERSON_MEANS_OPENING), choice


# -- item 7: the subject prompt's second asking ----------------------------------------------------------------------


def test_enter_at_the_subject_prompt_s_second_asking_takes_only_the_prompt_s_own_patient() -> None:
    """Item 7: `encounter_id` typed at "WHO IS EACH ROW ABOUT?" beside `patient_no` (50 reused numbers, under the
    lowered floor of 100) and `subject_id` (the 120 patients). With two columns whose names say the person, the
    prompt's own Enter names neither, so nothing is offered in place of the column typed; where the prompt's Enter
    names `subject_id`, the second asking offers it -- never `patient_no` -- and it is typed to be taken (Enter took
    it until the owner's ruling of 2026-12-14, lane FIX-C1).

    MUTANT: `cli._replacement_subject` returning `_stays_unlinked_by`'s first column -- `patient_no` taken, and the
    table refused for its 50 people.
    """
    counts = {
        "encounter_id": (2400, 2400), "patient_no": (50, 2400), "subject_id": (120, 2400), "origin_group": (4, 2400),
    }
    record = results.Asked(asking.BETWEEN_COLUMNS, 1, "", "", asking.ROWS_PER_PERSON, "", "")
    for people, typed, taken in (
        ({}, ["encounter_id", ""], "encounter_id"),
        ({"subject_id": 120}, ["encounter_id", "subject_id"], "subject_id"),
        ({"subject_id": 120}, ["encounter_id", "encounter_id"], "encounter_id"),
    ):
        screen: "list[tuple[str, str]]" = []
        session = cli._Session(screen, typed)
        session.held_counts = dict(counts)
        session.subject_columns = ("encounter_id", "patient_no", "subject_id", "origin_group")
        session.people_by_name = dict(people)
        cli._OPEN.sessions += [session]
        try:
            given = cli._put_the_subject_prompt(record, 1, 1)
        finally:
            del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
        said = "".join(text for _stream, text in screen)
        assert given == [(record, taken)], (people, typed, given)
        assert "'patient_no' repeats" not in said and "take patient_no" not in said


# -- item 8: a quoted name in a notice --------------------------------------------------------------------------------


def test_a_column_name_in_a_notice_is_never_put_in_plain_words() -> None:
    """Item 8: the checklist printed with nobody at the keyboard names `published_code` and `description_score` as
    the table writes them, while its own words beside them are still said plainly.

    MUTANT: the quoted names handed to `_plain_words` -- `'shown_code'` and `'summary_score'`, columns the table does
    not have.
    """
    shape = "read as a measurement; the record numbers of the description"
    listed = [
        asking.Question(name, taxonomy.ROLE_COUNT, asking.BECAUSE_LISTED_AS_CODES, shape, [], asking.ANSWER_KEEP)
        for name in ("published_code", "description_score", "patients' record")
    ]
    said = cli._plain_notice(cli._checklist_notice(listed))
    assert "'published_code'" in said and "'description_score'" in said and "'patients' record'" in said
    assert "shown_code" not in said and "summary_score" not in said
    assert "the ID numbers of the summary" in said
    assert cli._plain_shape("the record numbers of 'record numbers_2'") == "the ID numbers of 'record numbers_2'"


# -- items 9 and 10: what an answer does to the twin ----------------------------------------------------------------


def test_what_an_answer_does_is_said_at_the_floor_in_force_and_promises_nothing_the_twin_may_not_keep() -> None:
    """Items 9 and 10: `code` and Enter's reading say a value is written ONLY WHERE enough share it -- at the smallest
    group in force, in patients where a column names them, else rows -- and free text no longer says that none of
    the table's words is kept: words enough patients write can be.

    MUTANT: `asking.shared_by` giving rows where the patient is named -- the promise counted in rows.
    """
    code = asking.twin_under(asking.ANSWER_CODE, taxonomy.ROLE_COUNT, 20, True)
    assert "only where 20 or more of your patients share it" in code and "rows" not in code
    unnamed = asking.twin_under(asking.ANSWER_CODE, taxonomy.ROLE_COUNT, 11, False)
    assert "only where 11 or more rows (11 or more patients where a column says who the patient is) share it" in unnamed
    kept = asking.twin_under(asking.ANSWER_KEEP, taxonomy.ROLE_CATEGORICAL, 20, True)
    assert "only where 20 or more of your patients share it" in kept
    text = asking.twin_under(asking.ANSWER_TEXT, taxonomy.ROLE_TEXT, 11, True)
    assert "none of your words" not in text and "a word of yours only where 11 or more of your patients" in text
    for answer in (asking.ANSWER_CODE, asking.ANSWER_KEEP, asking.ANSWER_TEXT):
        assert "each value that" not in asking.twin_under(answer, taxonomy.ROLE_CATEGORICAL, 11, False)


def test_the_id_list_says_the_smallest_group_in_force(tmp_path: pathlib.Path) -> None:
    """Item 9 on the screen: with `--smallest-group 20`, Enter at the ID numbers' list reads `ward_id` as codes and
    says a code is written only where 20 or more of the patients have it -- never the fixed eleven, which promised a
    code 15 patients hold that the floor of 20 pools.

    MUTANT: `cli._floor_in_force` giving 11 -- the list says eleven.
    """
    table, _patients = lane._wards(tmp_path / "wards", "ward_id", ["11", "12", "13", "14", "15"], rare="16")
    keyboard = flow._Planned({}, table.parent / "visits-synthtwin")
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["twin", f"{table}", "--smallest-group", "20"], screen=screen, ask=keyboard)
    said = "".join(text for _stream, text in screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    listed = " ".join(flow._section(said, "COLUMN(S) LOOK LIKE ID NUMBERS").split())
    assert "the twin writes a code as it is only where 20 or more of your patients have it" in listed, listed
    assert "11 or more" not in listed


# -- the release review's three items (lane FIX-A, 12-09) -------------------------------------------------------------


@pytest.mark.parametrize("column", ["cnty_id", "hrr_id"])
def test_enter_keeps_county_codes_under_a_key_name_hidden(tmp_path: pathlib.Path, column: str) -> None:
    """The release review's privacy item: `cnty_id`, 26 county codes dealt over the patients, is no short list of codes
    at Enter, so it stays an ID number, made up, and no county code is written; and `hrr_id`, a health care referral
    region's codes under a key's name, likewise -- read by the place codes' words alone, as `cnty` is read by them and
    by the place words both (the second release review's item 16: the two lists hold `cnty` each, so emptying one
    left this case green).

    MUTANTS: `taxonomy.PLACE_CODE_WORDS` emptied -- Enter reads `hrr_id`'s codes as codes and writes them; `cnty`
    taken out of `taxonomy.PLACE_WORDS` and `taxonomy.PLACE_CODE_WORDS` both -- `cnty_id`'s.
    """
    counties = [f"{1 + 2 * county}" for county in range(26)]
    table, _patients = lane._wards(tmp_path / "counties", column, counties)
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    assert f"read {column} as codes" not in said
    folder = table.parent / "visits-synthtwin"
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)[column] == taxonomy.ROLE_IDENTIFIER
    with open(folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(column)
    assert not {row[at] for row in twin[1:]} & set(counties)


@pytest.mark.parametrize("key", ["ref", "patient_nbr"])
def test_a_diagnosis_one_patient_holds_is_never_published_on_a_table_under_the_floor_of_people(
    tmp_path: pathlib.Path, key: str
) -> None:
    """The release review's privacy blocker: 2,000 rows of 80 patients (under the lowered floor of 100), the person
    question open, a diagnosis ONE patient holds on its 25 rows. The patient column could be the person -- more
    different values than a short list of codes, or a name saying the person -- so it counts the other columns in
    its people at the smallest group size, as before lane ASKFIX, and the diagnosis is pooled, never named.

    MUTANT: `profile._could_be_the_person` returning False -- the diagnosis is published with the count of its rows.
    """
    draw = random.Random(277)
    common = ["250.00", "401.9", "428.0", "414.01", "427.31", "486", "V58.67", "V45.81"]
    folder = tmp_path / "small"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([key, "dx", "nights"])
        for patient in range(80):
            for _visit in range(25):
                writer.writerow([f"P{10000 + patient}", "277.00" if patient == 0 else draw.choice(common),
                                 f"{draw.randint(1, 14)}"])
    screen: "list[tuple[str, str]]" = []
    result = cli.run(["profile", f"{path}"], screen=screen)
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    written = (folder / "visits-profile.json").read_text(encoding="utf-8") + (
        folder / "visits-profile.txt").read_text(encoding="utf-8") + "".join(text for _stream, text in screen)
    assert "277.00" not in written
    assert json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))["settings"]["person_columns"] == []


def test_a_column_named_for_the_person_holding_a_few_codes_is_put_no_person_question(tmp_path: pathlib.Path) -> None:
    """The release review's statistics item: `person_code`, a claim's person codes 1 to 4 fixed a patient (each held by
    many patients), beside
    `--person patient_no` and nobody at the keyboard, is read as it was before lane ASKFIX -- no person question, its
    codes kept -- so no question stays open: `ward`'s rare W9 is pooled, not the column held whole, and the
    relations between columns are written. A register of patient numbers named so is still asked.

    MUTANT: the short list of codes taken out of `asking._named_person_repeats` -- `person_code` held, `ward` held
    whole, no relations.
    """
    assert not asking._named_person_repeats("person_code", ["1", "2", "3", "4", "1", "1"], taxonomy.ROLE_COUNT)
    assert not asking._named_person_repeats("PID", ["A1", "B2", "A1", "C3"], taxonomy.ROLE_CATEGORICAL)
    assert asking._named_person_repeats(
        "patient_nbr", [f"{1000003 + 37 * (one % 150)}" for one in range(400)], taxonomy.ROLE_COUNT)
    draw = random.Random(1500)
    folder = tmp_path / "claims"
    folder.mkdir()
    path = folder / "claims.csv"
    patients = [1000003 + 37 * one for one in range(150)]
    # ...each code held by some 37 patients, so no code few patients hold holds the column on its own.
    code = {one: f"{1 + at % 4}" for at, one in enumerate(patients)}
    ward = {one: ("W9" if at < 4 else f"W{1 + at % 8}") for at, one in enumerate(patients)}
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", "person_code", "ward", "paid_amount"])
        for row in range(2000):
            one = patients[row % 150]
            writer.writerow([f"{one}", code[one], ward[one], f"{draw.randint(20, 900)}.{draw.randint(0, 99):02d}"])
    result = cli.run(["profile", f"{path}", "--person", "patient_no"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    document = json.loads((folder / "claims-profile.json").read_text(encoding="utf-8"))
    roles = lane._roles(document)
    assert roles["person_code"] != taxonomy.ROLE_IDENTIFIER, roles
    assert roles["ward"] == taxonomy.ROLE_CATEGORICAL, roles
    ward_block = [one for one in document["columns"] if one["name"] == "ward"][0]
    assert sorted(level["label"] for level in ward_block["levels"]) == [f"w{one}" for one in range(1, 9)]
    relations = document["relationships"]
    assert isinstance(relations, dict) and relations.get("statistical"), sorted(relations) if isinstance(relations, dict) else relations


# -- the orchestrator's decisions of 12-09: a county's name holds its column; the record's cells said truly ----------


def _county_names() -> "list[str]":
    """`cnty`, `county` and `fips` in every form a name writes them: as written and as plurals, alone, after a
    qualifier, beside a key word, joined in one word to one on either side, in small letters, capitals and a camel's
    back."""
    names: "list[str]" = []
    for form in ("cnty", "cntys", "county", "counties", "fips"):
        shapes = [[form], ["pat", form], ["home", form]]
        for key in sorted(taxonomy.KEY_WORDS_OF_A_CODE_LIST):
            shapes += [[form, key], [form + key], [key + form]]
        for shape in shapes:
            names += ["_".join(shape), "_".join(shape).upper(), "".join(one.capitalize() for one in shape),
                      shape[0] + "".join(one.capitalize() for one in shape[1:]), "".join(shape)]
    return names


def test_a_county_s_name_holds_its_column_in_every_form_it_is_written() -> None:
    """The orchestrator's decision 2 of 12-09: a column named for a county -- `cnty`, `county`, `fips` -- holds its
    values as a place smaller than a state (Safe Harbor's (b)(2)(i)(B)) in every form a name writes the word; a
    state's FIPS code (`state_fips`) and the health-care regions `hrr` and `hsa` are left as they were.

    MUTANTS: `cnty`, `cntys` and `fips` taken out of `taxonomy.PLACE_WORDS` -- `cnty` and `fips` read as no place;
    the key word joins taken out of `named_as_a_place` -- `countyno`, `idcnty` read as no place.
    """
    missed = [name for name in _county_names() if not taxonomy.named_as_a_place(name)]
    assert missed == [], (len(missed), missed[:20])
    for name in ("state_fips", "st_fips", "StateFips", "statefips", "hrr", "hsa", "place_of_service"):
        assert not taxonomy.named_as_a_place(name), name


@pytest.mark.parametrize("keyboard", [True, False])
def test_a_label_column_named_for_a_county_writes_no_county_code(tmp_path: pathlib.Path, keyboard: bool) -> None:
    """The orchestrator's decision 2 of 12-09, on a table: `cnty`, each patient's own county of 30, every code shared
    by many patients, at Enter and with nobody at the keyboard -- the column is held as a place, no county code is
    published and none is written into the twin.

    MUTANT: `cnty` taken out of `taxonomy.PLACE_WORDS` -- the 30 county codes published and written.
    """
    counties = [f"{1 + 2 * county}" for county in range(30)]
    table, _patients = lane._wards(tmp_path / "plain", "cnty", counties)
    if keyboard:
        result, _said, _keys = flow._twin(table, {})
    else:
        result = cli.run(["twin", f"{table}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    folder = table.parent / "visits-synthtwin"
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)["cnty"] == taxonomy.ROLE_IDENTIFIER
    with open(folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("cnty")
    block = [one for one in document["columns"] if one["name"] == "cnty"][0]
    written = set(lane._texts(block)) | {row[at] for row in twin[1:]}
    assert not written & set(counties)


def test_the_report_never_says_made_up_of_cells_the_record_wrote_again(tmp_path: pathlib.Path) -> None:
    """The orchestrator's decision 1 of 12-09: the twin may keep a rare label the description pools where the record
    kept on this computer writes it again in the column's own forms, but its report must not call those cells made
    up. Measured before: 20 twin cells of a diagnosis one patient holds, beside "synthtwin MADE UP 20 ... neutral
    stand-ins". The description-only twin's sentence is unchanged.

    MUTANT: `from_the_record` not read by `_made_up_lines` -- the record's cells said made up.
    """
    from synthtwin import contract, rendering

    column = _held_back_column(tmp_path)
    told = rendering._made_up_lines(column, 11, True)
    said = " ".join(" ".join(told).split())
    assert "MADE UP" not in said and "made-up" not in said and "neutral stand-ins" not in said, said
    assert "synthtwin wrote 7 of this column's 240 present value(s) from the record kept on this computer" in said
    assert "they can be your table's own rarer values" in said and "The other 233 are value(s) your description" in said
    alone = " ".join(" ".join(rendering._made_up_lines(column, 11)).split())
    assert "synthtwin MADE UP 7 of this column's 240 present value(s)" in alone
    assert isinstance(column, contract.ColumnBlock)


def test_the_count_the_screen_line_and_the_quoted_note_never_call_the_record_s_cells_made_up(
    tmp_path: pathlib.Path,
) -> None:
    """The landing of 40f, after the orchestrator's decision 1 of 12-09: lane FIX-A made a column's own sentence true of
    the held-back cells the record kept on this computer wrote again in the column's own forms, but the report's count
    ("HOW MUCH OF THIS TWIN SYNTHTWIN MADE UP"), the screen's one line and the description's own note quoted under the
    column still called those cells made up. The count and the line now count such a column apart, never as made up,
    and the report says beside the quoted note that those cells are not made up. A twin of the description alone keeps
    every word.

    MUTANT: `rendering._made_up_counts` reading no twin -- the column counted among those holding made-up cells.
    """
    import dataclasses

    import fixtures
    import test_p4d2_loud_decline as loud
    from synthtwin import generation, rendering

    rows = [["rare" if place < 7 else ("north" if place % 2 else "south")] for place in range(240)]
    loaded = loud._described(tmp_path, fixtures.rows_to_csv(["region"], rows))
    alone = generation.generate(loaded, loud.SEED)
    written = generation.Remark("region", generation.INSIDE_DRAWN_SUBJECT, "inside record", generation.INSIDE_TEXT_NOTE)
    outcome = dataclasses.replace(alone.outcomes[0], remarks=alone.outcomes[0].remarks + (written,))
    drawn = dataclasses.replace(alone, outcomes=(outcome,))
    assert rendering._made_up_counts(loaded) == rendering._made_up_counts(loaded, alone) == (0, 1, 0)
    assert rendering._made_up_counts(loaded, drawn) == (0, 0, 1)
    assert rendering._made_up_totals(loaded) == (0, 1)
    line = rendering.made_up_warning(loaded, drawn)
    assert "0 more column(s) hold some made-up cells" in line, line
    assert "In 1 more column(s) the record kept on this computer wrote again, in your column's own forms" in line, line
    assert rendering.made_up_warning(loaded, alone) == rendering.made_up_warning(loaded)
    page = " ".join(rendering.report(loaded, drawn).split())
    assert "synthtwin made up. 0 more column(s) hold some made-up cells beside" in page, page
    assert "In 1 more column(s) the record kept on this computer wrote again" in page and "not counted above" in page
    assert "This twin was drawn from the record kept on this computer, so those cells are not made up" in page, page
    plain = " ".join(rendering.report(loaded, alone).split())
    assert "synthtwin made up. 1 more column(s) hold some made-up cells beside" in plain
    assert "the record kept on this computer" not in plain


def _held_back_column(folder: pathlib.Path) -> object:
    """A label column of 240 cells, 7 of them a label too rare to publish (tests/test_p4d2_loud_decline.py's
    `region`), described by the real producer and read back."""
    import fixtures
    import test_p4d2_loud_decline as loud

    rows = [["rare" if place < 7 else ("north" if place % 2 else "south")] for place in range(240)]
    loaded = loud._described(folder, fixtures.rows_to_csv(["region"], rows))
    return loud._column(loaded, "region")


# -- the second outside review (I40G) ----------------------------------------------------------------------------------


def _composite_table(
    path: pathlib.Path, sizes: "tuple[int, ...]", blanks: str, layout: str, holders: str, decoys: int = 0,
    where: str = "before",
) -> None:
    """As many patients of 20 rows as the product of ``sizes``, whose key is written across len(sizes) columns `key_a`,
    `key_b`, `key_c` -- patient p's i-th part its i-th mixed-radix figure over ``sizes``, written as letters and
    figures, four zero-padded figures, or a short code (`str(100 * (i + 1) + part)`, the third outside review's) --
    beside a label five patients hold and a score; and ``decoys`` columns `key_00`, ... each `str(10 + p % 3)` (the
    third review's), ``where`` the parts: before them, between them or after them."""
    draw = random.Random(len(sizes) * 1000 + sizes[0] * 10 + len(blanks) + len(layout) + decoys)
    names = ["key_a", "key_b", "key_c"][: len(sizes)]
    decoy_names = [f"key_{at:02d}" for at in range(decoys)]
    patients = 1
    for size in sizes:
        patients *= size
    middle = patients // 2
    rare = set(range(5)) if holders == "first" else set(range(middle, middle + 5))

    def placed(parts: "list[str]", others: "list[str]") -> "list[str]":
        if where == "before":
            return others + parts
        if where == "after":
            return parts + others
        return parts[:1] + others + parts[1:]

    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([*placed(names, decoy_names), "outcome", "score"])
        for patient in range(patients):
            parts: "list[int]" = []
            rest = patient
            for size in reversed(sizes):
                parts = [rest % size] + parts
                rest //= size
            for visit in range(20):
                cells = [
                    (f"{'ABC'[place]}{100000 * (place + 1) + part}" if layout == "letters"
                     else f"{100 * (place + 1) + part}" if layout == "short" else f"{part:04d}")
                    for place, part in enumerate(parts)
                ]
                # ...a cell left blank on one row in twenty: in the first part, or in every part on other rows.
                if blanks == "scattered" and (patient + visit) % 20 == 0:
                    cells[0] = ""
                if blanks == "scattered-each" and (patient * 7 + visit) % 20 < len(cells):
                    cells[(patient * 7 + visit) % 20] = ""
                decoy_cells = [f"{10 + patient % 3}" for _ in range(decoys)]
                writer.writerow([*placed(cells, decoy_cells), "relapse" if patient in rare else draw.choice(("well", "ill")),
                                 f"{draw.randint(0, 9)}"])


def test_a_patient_key_written_across_two_or_three_columns_is_read_together(tmp_path: pathlib.Path) -> None:
    """The second outside review's item 1, closed as a class by a generated sweep: a patient key written across two or
    three columns, each put the person question and none naming the people alone, whose rows read together name the
    floor's people (100 here, the smallest group 11) -- component sizes 4x25, 5x20, 20x5, 25x4, 3x34, 34x3 and 3x3x12,
    3x12x3, 12x3x3, 4x3x11; no blank, a blank in the first part on one row in twenty, or in each part in turn;
    letters and figures, or four zero-padded figures; the five holders of a label in the first or a middle group --
    never publishes the label. Each key holds a part of the smallest group's values or more, as every two-column key
    of 1,000 people at the owner's floor does (one part at least 32); a part of fewer than three values is put no
    person question, and parts that are short codes as written are the owner's ruling Q2's codes: stated limits,
    outside this sweep (planning record, FIX-A section 8).

    MUTANT: `profile._composite_groups` returning no group -- the label published on every key of the grid.
    """
    published: "list[str]" = []
    grid = [(4, 25), (5, 20), (20, 5), (25, 4), (3, 34), (34, 3), (3, 3, 12), (3, 12, 3), (12, 3, 3), (4, 3, 11)]
    for sizes in grid:
        for blanks in ("none", "scattered", "scattered-each"):
            for layout in ("letters", "padded"):
                for holders in ("first", "middle"):
                    label = f"{'x'.join(map(str, sizes))}-{blanks}-{layout}-{holders}"
                    folder = tmp_path / label
                    folder.mkdir()
                    path = folder / "visits.csv"
                    _composite_table(path, sizes, blanks, layout, holders)
                    result = cli.run(["profile", f"{path}"], screen=[])
                    assert result.verdict in (results.NO_MISS, results.MISSED), (label, result.refusal)
                    if "relapse" in (folder / "visits-profile.json").read_text(encoding="utf-8"):
                        published += [label]
    assert published == [], (len(published), published[:12])


def test_a_column_name_put_into_any_notice_stays_as_the_table_writes_it() -> None:
    """The second outside review's item 4: the notice for numbers needing wider made-up spellings wrote the name bare
    and printed `description_score` as `summary_score`; and a name holding a backtick, or an apostrophe before a space,
    broke the quoted-name reading. Every name the caller puts in, and every column name of the table the run read, is
    set aside before the plain words and put back after.

    MUTANT: `cli._names_to_keep` returning no name -- `summary_score`, and the two awkward names cut.
    """
    said = cli._made_up_held_notice(("description_score",))
    assert "description_score" in said and "summary_score" not in said
    session = cli._Session([], [])
    session.subject_columns = ("patient's id", "a`b record", "message")
    cli._OPEN.sessions += [session]
    try:
        plain = cli._plain_notice("the description of patient's id and a`b record numbers; the message")
        shape = cli._plain_shape("the record numbers of a`b record")
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    assert plain == "the summary of patient's id and a`b record numbers; the message", plain
    assert shape == "the ID numbers of a`b record", shape


def test_the_person_question_s_code_answer_counts_in_patients_once_the_patient_is_named() -> None:
    """The second outside review's item 5: with the patient named, the person question's `code` answer said the twin
    keeps codes "that enough rows share" -- a code one patient holds on its 20 rows is pooled. It now says the floor in
    force, counted in patients.

    MUTANT: the person question's `code` answer read from `_PERSON_TWIN_SAID` again -- "rows".
    """
    question = asking.Question(
        "code_id", taxonomy.ROLE_COUNT, asking.BECAUSE_REPEATS_AND_MANY, "keys", [], asking.ANSWER_KEEP
    )
    choice = asking.Choice(asking.ANSWER_CODE, "codes", "")
    session = cli._Session([], [])
    session.persons_said = ["patient_no"]
    session.question_floor = 20
    cli._OPEN.sessions += [session]
    try:
        said = cli._twin_said(choice, question, True)
    finally:
        del cli._OPEN.sessions[len(cli._OPEN.sessions) - 1]
    assert "only where 20 or more of your patients share it" in said and "rows" not in said, said


def test_the_last_block_names_every_made_up_column(tmp_path: pathlib.Path) -> None:
    """The second outside review's item 6: 41 columns of one reason were counted and 40 named, "and 1 more" naming
    nobody, though the manual and docs/TECHNICAL.md promise every made-up column named. Every one is named now.

    MUTANT: the 40-name cap back in `_made_up_columns_said`'s list -- the 41st column unnamed.
    """
    folder = tmp_path / "wide"
    folder.mkdir()
    path = folder / "visits.csv"
    names = [f"ref_{place:02d}" for place in range(41)]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([*names, "score"])
        for row in range(1200):
            writer.writerow([*[f"{(place + 1) * 1000003 + row * 7}" for place in range(41)], f"{row % 10}"])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    said = cli._made_up_columns_said(f"{folder / 'visits-profile.json'}", "synthtwin twin visits.csv")
    assert "MADE-UP COLUMNS: 41 OF THE TWIN'S 42" in said, said[:400]
    assert [name for name in names if name not in said] == [] and " more" not in said


def test_the_name_reader_gives_one_word_whatever_the_hash_seed() -> None:
    """The second outside review's item 7: `cntyfips` gave `cnty` under one hash seed and `fips` under another, and
    the ID list's second asking printed the word it gave. The place codes are read in a fixed order: `cntyfips` is a
    county's FIPS code, `fips` whatever the seed (the last batch reads a FIPS code joined to a county's word first);
    `hrrhsa`, two place codes joined, `hrr`.

    MUTANT: `_a_place_code_compound` reading the set in its own order -- `hrrhsa` two words over the seeds.
    """
    import os
    import subprocess
    import sys

    source = pathlib.Path(taxonomy.__file__).resolve().parents[1]
    program = (
        "from synthtwin import taxonomy; "
        "print(taxonomy.identifying_name_word('cntyfips'), taxonomy.identifying_name_word('hrrhsa'))"
    )
    seen: "set[str]" = set()
    for seed in ("1", "2", "3", "4", "5", "6", "7", "8"):
        env = dict(os.environ)
        env["PYTHONHASHSEED"] = seed
        env["PYTHONPATH"] = f"{source}"
        done = subprocess.run([sys.executable, "-c", program], env=env, capture_output=True, text=True, check=True)
        seen |= {done.stdout.strip()}
    assert seen == {"fips hrr"}, seen


# -- the coordinator's decision (b) of 12-09 ---------------------------------------------------------------------------


def test_enter_at_the_person_question_is_told_each_row_was_counted_as_a_patient(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    """The coordinator's decision (b) of 12-09: at a keyboard, Enter at the person question left each row counted as a
    patient and the screen said nothing of it after the questions. It now says the notice's first sentence alone, in a
    physician's words -- measured on tests/test_p4d341_population_floor.py's 500 rows, Enter at `subject_id`'s
    question -- with no way back to the question, no question put again, no column named and no heading; and, where
    the table floor is on, the patients a table then needs. (A twin at a keyboard: tests/test_plain_words.py's
    bookings.)

    MUTANT: the sentence kept unsaid where every person question was put at a prompt (`_caution_kept_unsaid` back at
    the call site) -- red.
    """
    import test_p4d341_population_floor as floor_cases
    from test_plain_words import coder_words

    monkeypatch.setattr(cli, "_there_is_somebody_to_ask", lambda: True)
    answers = iter([""] * 9)
    monkeypatch.setattr(cli, "_read_one_answer", lambda standing: next(answers, ""))
    folder = tmp_path / "silent"
    folder.mkdir()
    table = floor_cases._table(folder, floor_cases._ASK_ROWS, subjects=floor_cases._SUBJECTS)
    assert cli.main(["profile", f"{table}"]) == 0
    said = capsys.readouterr()
    assert "subject_id" in said.out, said.out[:1500]
    start = said.err.find(cli._COUNTED_IN_ROWS_SAID)
    assert start >= 0, said.err[:3000]
    told = said.err[start: said.err.find("\n", start)]
    assert said.err[:start].endswith("\n\n") or said.err[:start] == "\n", said.err[max(start - 300, 0): start]
    assert "subject_id" not in told and "?" not in told, told
    assert "HOW THIS RUN COUNTED YOUR TABLE" not in said.out + said.err
    floor_on = cli._counted_in_rows_at_a_keyboard(True)
    assert f"needs at least {parsing.TABLE_PEOPLE_FLOOR:,} patients" in floor_on, floor_on
    assert not coder_words(floor_on) and "?" not in floor_on and "--" not in floor_on, floor_on
    # ...nor any way back a notice names (lane FIX-C's second batch: "the questions below ask you about it" is gone,
    # and the twin's line that starts again is new).
    for way_back in (
        cli._ASKED_AT_THE_END, cli._ASKED_BY_A_TWIN, "the questions below ask you about it", cli._ASKED_FROM_THE_START,
        cli._STARTS_AGAIN_SAID, "questions file",
    ):
        assert way_back not in floor_on and way_back not in told, way_back


# -- the last batch: the second release review (REVIEW40F round 2), items 0-5 and 14 -----------------------------------

_SHORT = [f"{value}" for value in range(1, 60, 2)]
_KEYS = ("id", "ids", "key", "no", "nbr", "nr", "num", "number")


_QUALIFIERS = ("pt", "res", "pump")


def _written_forms(words: "list[str]") -> "list[str]":
    """One name's words in small letters, capitals and Title case with `_`, `-` and a space, as a camel's back, and --
    where no qualifier opens it -- as one word in small letters and in capitals (a qualifier run into the word,
    `ptcountyid`, is no name's spelling the sweep holds to)."""
    forms: "list[str]" = []
    for mark in ("_", "-", " "):
        forms += [mark.join(words), mark.join(one.upper() for one in words), mark.join(one.capitalize() for one in words)]
    forms += [words[0] + "".join(one.capitalize() for one in words[1:])]
    if words[0] not in _QUALIFIERS:
        forms += ["".join(words), "".join(words).upper()]
    return forms


# The county's words and a county's FIPS code joined in one word, and a place's FIPS code (Census `PLACEFP`).
_COUNTY_WORDS = ("county", "counties", "cnty", "cntys", "cty", "ctys")
_COUNTY_FIPS = (
    "countyfp", "cntyfp", "ctyfp", "cofips", "fipsco", "cntyfips", "countyfips", "ctyfips", "fipscnty", "fipscounty",
    "fipscty", "stcntyfips", "stcofips", "stctyfips", "placefp", "cityfp",
)
# ...and a state's FIPS code in every order: Safe Harbor leaves a state free.
_STATE_FIPS = (
    ["state", "fips"], ["st", "fips"], ["fips", "state"], ["fips", "st"], ["fips", "state", "code"],
    ["state", "fips", "code"], ["st", "fips", "cd"], ["statefips"], ["stfips"], ["fipsst"], ["fipsstate"], ["statefp"],
)


def test_a_county_is_read_in_every_spelling_and_a_state_s_code_in_none() -> None:
    """The second release review's items 0, 2 and 5, closed by a generated sweep: every county word and every county
    FIPS code joined in one word (`COUNTYFP`, `cofips`, `stcntyfips`, `ctycode`) -- alone, after a qualifier, beside
    each key word, joined to one on either side, in every case -- is read by the place hold, is no short list of codes
    at Enter and is not freed by C4; a state's FIPS code, in every order and form (`fips_state`, `FIPS State Code`,
    `fipsst`, `STATEFP`), is none of these, and with a key word is Enter's short list of codes as before.

    MUTANTS: `cty` out of the place words -- `cty_id` and `ctycode` read as codes; `taxonomy._a_county_fips_compound`
    returning False -- `cofips`, `fipsco`, `stcntyfips` read as codes; `fp` out of the place closings -- `placefp`;
    the state's word after `fips` no longer exempt -- `fips_state` held as a place.
    """
    missed: "list[tuple[str, str]]" = []
    names: "list[str]" = []
    for word in _COUNTY_WORDS + _COUNTY_FIPS:
        shapes = [[word], ["pt", word], ["res", word]]
        for key in _KEYS:
            shapes += [[word, key], [key, word], [word + key], [key + word], ["pt", word, key]]
        for shape in shapes:
            names += _written_forms(shape)
    assert len(names) > 2000
    for name in names:
        if not taxonomy.named_as_a_place(name):
            missed += [(name, "no place")]
        if taxonomy.key_named_codes(name, _SHORT):
            missed += [(name, "Enter's short code list")]
        if twin_checks._named_only_as_a_key(name):
            missed += [(name, "C4 frees it")]
    assert missed == [], (len(missed), missed[:20])
    for words in _STATE_FIPS:
        for shape in (words, words + ["id"], ["pt"] + words):
            for name in _written_forms(shape):
                if taxonomy.named_as_a_place(name) or taxonomy.identifying_name_word(name, keys=False):
                    missed += [(name, "a state's code held")]
                # ...and under a key it keeps its question at Enter, as every key under no word of the owner's
                # (the fifth outside review's item 1, the coordinator's rule; release 40e's reading).
                if shape[-1] == "id" and taxonomy.key_named_codes(name, _SHORT):
                    missed += [(name, "a state's code read as codes at Enter under no word of the owner's")]
    assert missed == [], (len(missed), missed[:20])


# The words a key of a thing a value may name is joined to (the identifying words but a date's and a bare key's, and
# the device's), and the words no key is in.
_NOT_KEYS = ("covid", "lipid", "fluid", "thyroid", "liquid", "opioid", "carotid", "acid", "rapid", "valid", "casino",
             "piano", "volcano", "dayno", "day_no", "date_num", "minimum", "serum", "sputum")


def test_a_key_of_a_device_a_plan_or_a_policy_is_a_key_in_every_form() -> None:
    """The second release review's item 1, closed by a generated sweep: `deviceid` -- a device's word joined to a key
    word -- was read by the identifying words yet named no key, so the column was put no ID question and its serials
    were read as a count and written. Every identifying word but a date's and a bare key's, and every word of a
    device's numbers, joined to each key word on either side or with a number's word next (`device_no`), in every
    case, names a key now; words that merely close in one (`covid`, `volcano`) and a day's count (`dayno`) do not.

    MUTANT: `taxonomy.a_key_of_what_a_value_may_name` returning False -- `deviceid`, `planid`, `policyno` name no key.
    """
    from synthtwin import asking

    words = sorted(
        (set(taxonomy.IDENTIFYING_NAME_WORDS) - set(taxonomy.KEY_WORDS_OF_A_CODE_LIST) - _DATE_AND_KEY_WORDS)
        | set(taxonomy.DEVICE_NUMBER_WORDS) | {"device", "plan", "policy", "household", "licence", "cert"}
    )
    missed: "list[str]" = []
    count = 0
    for word in words:
        for key in _KEYS:
            for shape in ([word + key], [key + word], [word, key], ["pump", word + key]):
                for name in _written_forms(shape):
                    count += 1
                    if not asking.named_as_a_key(name):
                        missed += [name]
    assert count > 3000
    assert missed == [], (len(missed), missed[:20])
    assert [name for name in _NOT_KEYS if asking.named_as_a_key(name)] == []


# Ordinary clinical names holding a record's, a place code's or a relative's word, and the readings they keep.
_CLINICAL_NAMES = (
    "rec_stage", "rec_dx", "rec_flag", "rec_status", "rec_dose", "time_to_rec", "med_rec_status", "rec",
    "urinary_tract_infection", "urinary_tract_dx", "respiratory_tract_infection", "gi_tract_bleed", "biliary_tract_dx",
    "resp_tract_dx", "tract_grp", "msa_flag", "msa_status", "msa_cat", "hrr", "hsa", "hrr_code",
    "relatives_with_cancer", "relatives",
    # ...and a plural that goes on into a clinical word (the fourth outside review's item 2): yes-no flags and
    # counts, never an identifier -- `devices_used_count` counts devices, it holds no device's number.
    "images_taken", "family_members_affected", "care_plans_completed", "steps_taken", "visits_attended",
    "devices_used_count", "accounts_receivable", "records_reviewed", "members_enrolled_flag", "plans_discussed",
)


def test_ordinary_clinical_names_keep_their_reading() -> None:
    """The second release review's items 4 and 14: the wider name reader made `rec_stage` a record, the urinary tract a
    census tract and `relatives_with_cancer` a relative, so a column of a few codes with one rare level -- a yes-no
    flag among them -- was put the Safe Harbor question and made up whole. Each such name reads as at 6c0dbbac: no
    identifying word, no place, its short codes and its yes-no letters plain codes, no key, and where it says a
    diagnosis (`rec_dx`, `urinary_tract_dx`) its diagnoses diagnosis codes; the same words beside a key word
    (`rec_no`, `tract_id`) still are.

    MUTANTS: a record's or a place code's word read bare again (`_a_word_beside_a_key` not asking for the key word)
    -- `rec_stage`, `urinary_tract_infection`; a relative's word read in its plural (`_IDENTIFYING_WORDS_IN_NO_PLURAL`
    emptied) -- `relatives_with_cancer`; a plural read wherever it stands in the name (`taxonomy._only_key_words_after`
    always true) -- `images_taken`, `family_members_affected`, `care_plans_completed`.
    """
    from synthtwin import asking

    icd = ["250.00", "401.9", "428.0", "v58.61"]
    moved: "list[tuple[str, str]]" = []
    for name in _CLINICAL_NAMES:
        if taxonomy.identifying_name_word(name) or taxonomy.named_as_a_place(name) or asking.named_as_a_key(name):
            moved += [(name, "a name read as identifying")]
        if not taxonomy.levels_read_as_codes(name, ["y", "n"], 2, {"y": ["Y"], "n": ["N"]}):
            moved += [(name, "a yes-no flag not plain codes")]
        if not taxonomy.levels_read_as_codes(name, _SHORT[:20], 20):
            moved += [(name, "short codes not plain codes")]
        if taxonomy.names_a_diagnosis(name) and not taxonomy.levels_read_as_diagnosis_codes(name, icd):
            moved += [(name, "diagnoses not diagnosis codes")]
    assert moved == [], moved
    for name, word in (("rec_no", "rec"), ("med_rec_no", "rec"), ("recno", "rec"), ("tract_id", "tract"),
                       ("hrr_id", "hrr"), ("devices", "device"), ("accounts", "account")):
        assert taxonomy.identifying_name_word(name, keys=False) == word, name


def _county_table(path: pathlib.Path) -> "tuple[list[str], list[str], list[str]]":
    """2,400 visits of about 1,700 patients (`lane._keys`); each patient's county code (30 odd figures 1 to 59) under
    six spellings, its device's serial (26 of two figures) under `deviceid`, and two states' codes (15), each drawn
    for the patient on its own -- so neither is a fact of the county or of the other, which a column held while its
    question is open would count in its own few values -- under `fips_state` and `state_fips_id`; a count. Returns
    the counties, the serials and the states."""
    counties = [f"{1 + 2 * county}" for county in range(30)]
    serials = [f"{31 + serial}" for serial in range(26)]
    states = ["1", "2", "4", "5", "6", "8", "9", "10", "11", "12", "13", "15", "16", "17", "18"]
    keys = lane._keys(2400, 1.4, 29)
    order: "dict[str, int]" = {}
    for key in keys:
        order[key] = order[key] if key in order else len(order)
    draw = random.Random(131)
    first = [draw.choice(states) for _ in range(len(order))]
    second = [draw.choice(states) for _ in range(len(order))]
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "countyfp_id", "cty_id", "COUNTYFP", "cofips", "ctycode", "stcntyfips",
                         "deviceid", "fips_state", "state_fips_id", "time_in_hospital"])
        for key in keys:
            at = order[key]
            county = counties[at % len(counties)]
            writer.writerow([key, county, county, county, county, county, county, serials[at % len(serials)],
                             first[at], second[at], f"{draw.randint(1, 14)}"])
    return counties, serials, states


_HELD_HERE = ("countyfp_id", "cty_id", "COUNTYFP", "cofips", "ctycode", "stcntyfips", "deviceid")


@pytest.mark.parametrize("keyboard", [True, False])
def test_county_spellings_and_a_device_s_key_write_no_real_value_and_a_state_s_code_is_kept(
    tmp_path: pathlib.Path, keyboard: bool
) -> None:
    """The second release review's items 0, 1 and 2 end to end, at Enter and with nobody at the keyboard: six spellings
    of a county's code -- two named as keys, which Enter read as short code lists, and four read as counts -- and
    `deviceid`, a device's serials read as a count, are made up, no real value of theirs in any twin cell; a state's
    code under `fips_state` keeps its states. Under `state_fips_id`, a key under no word of the owner's, Enter keeps
    its question as release 40e did (the fifth outside review's item 1, the coordinator's rule; 6c0dbbac read it as
    codes): a stated cost, the person typing `code` keeps it.

    MUTANTS: `cty` out of the place words -- `cty_id` and `ctycode` written; `taxonomy._a_county_fips_compound`
    returning False -- `cofips`, `stcntyfips` written; `taxonomy.a_key_of_what_a_value_may_name` returning False --
    `deviceid`'s serials written; the state's word after `fips` no longer exempt -- `fips_state` made up.
    """
    folder = tmp_path / ("enter" if keyboard else "nobody")
    folder.mkdir()
    path = folder / "visits.csv"
    counties, serials, states = _county_table(path)
    if keyboard:
        result, _said, _keys = flow._twin(path, {})
    else:
        result = cli.run(["twin", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    twin_folder = folder / "visits-synthtwin"
    with open(twin_folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    written: "list[tuple[str, int]]" = []
    for column in _HELD_HERE:
        at = twin[0].index(column)
        real = set(serials) if column == "deviceid" else set(counties)
        written += [(column, len([row for row in twin[1:] if row[at] in real]))]
    assert [one for one in written if one[1]] == [], written
    for column in ["fips_state"]:
        at = twin[0].index(column)
        assert {row[at] for row in twin[1:]} & set(states), column


@pytest.mark.parametrize("keyboard", [True, False])
def test_a_yes_no_flag_for_the_urinary_tract_and_a_recurrence_stage_keep_their_values(
    tmp_path: pathlib.Path, keyboard: bool
) -> None:
    """The second release review's items 4 and 14 end to end, the patient typed, at Enter and with nobody at the
    keyboard: 200 patients of 10 visits; a yes-no flag `urinary_tract_infection` and one `relatives_with_cancer`, each
    with `U` for three patients, and `rec_stage` (1A to 3, `4` for five patients) are read as codes, their level few
    patients hold pooled -- no question put, the common values written -- as on 6c0dbbac; the wider reader had put
    the Safe Harbor question and made each up whole.

    MUTANTS: a record's or a place code's word read bare again -- `rec_stage` and `urinary_tract_infection` made up;
    a relative's word read in its plural AND a plural read wherever it stands in the name -- `relatives_with_cancer`
    (each alone holds it: the plural goes on into `with cancer`).
    """
    draw = random.Random(137)
    folder = tmp_path / "flags"
    folder.mkdir()
    path = folder / "visits.csv"
    stages = ("1A", "1B", "2A", "2B", "3")
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "urinary_tract_infection", "relatives_with_cancer", "rec_stage", "nights"])
        for patient in range(200):
            flag = "U" if patient < 3 else ("Y" if patient % 3 == 0 else "N")
            family = "U" if 3 <= patient < 6 else ("Y" if patient % 4 == 0 else "N")
            stage = "4" if 6 <= patient < 11 else stages[patient % len(stages)]
            for _visit in range(10):
                writer.writerow([f"{4000000 + 13 * patient}", flag, family, stage, f"{draw.randint(1, 14)}"])
    words = ["twin", f"{path}", "--person", "patient_nbr"]
    if keyboard:
        planned = flow._Planned({}, folder / "visits-synthtwin")
        result = cli.run(words, screen=[], ask=planned)
        assert [head for head in planned.heads if "QUESTION" in head and "NUMBER COLUMNS" not in head] == [], planned.heads
    else:
        result = cli.run(words, screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    twin_folder = folder / "visits-synthtwin"
    document = json.loads((twin_folder / "visits-profile.json").read_text(encoding="utf-8"))
    roles = lane._roles(document)
    with open(twin_folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    for column, common in (("urinary_tract_infection", {"Y", "N"}), ("relatives_with_cancer", {"Y", "N"}),
                           ("rec_stage", set(stages))):
        assert roles[column] != taxonomy.ROLE_IDENTIFIER, (column, roles[column])
        at = twin[0].index(column)
        assert {row[at] for row in twin[1:]} >= common, column


def test_a_provider_key_beside_the_patient_s_counts_no_column_in_providers(tmp_path: pathlib.Path) -> None:
    """The second release review's stats item 3: on a table whose patient key names the floor of people, a provider's
    key of 65 to 999 values -- more than a short list, fewer than the floor -- had its floor lowered as if it could be
    the person of a table under it, so every other column was counted in providers: a drug 15 patients take, all at
    providers 1 to 5, was made up whole and a diagnosis they hold pooled. The floor is lowered only where no subject
    column names the floor of people: here the drug and the diagnosis are published, counted in patients, as on
    6c0dbbac (200 patients of 10 visits at the lowered floor of 100 people).

    MUTANT: `profile._coarser_than_each` keeping every reading (true whatever it is given) -- the provider's floor
    lowered beside the patient key, and the drug made up whole.
    """
    draw = random.Random(139)
    folder = tmp_path / "providers"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "provider_id", "drug", "dx", "score"])
        for patient in range(200):
            for visit in range(10):
                rare = patient < 15 and visit < 4
                drug = "pramlintide" if rare else draw.choice(("metformin", "insulin", "glipizide", "sitagliptin"))
                dx = "V08" if rare else draw.choice(("250.00", "401.9", "428.0", "272.4", "414.01", "496"))
                provider = draw.randint(1, 5) if rare else draw.randint(1, 90)
                writer.writerow([f"{3000000 + 7 * patient}", f"{provider}", drug, dx, f"{draw.randint(0, 9)}"])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    roles = lane._roles(document)
    assert roles["drug"] != taxonomy.ROLE_IDENTIFIER, roles["drug"]
    blocks = {block["name"]: block for block in document["columns"]}
    assert "pramlintide" in json.dumps(blocks["drug"]) and "v08" in json.dumps(blocks["dx"]).lower()


# -- the third outside review (I40H), items 1, 2 and 3 -----------------------------------------------------------------

_ICD = ["250.00", "401.9", "428.0", "v58.61"]
_DIAGNOSIS_NAMES = ("admitdiagnosis", "principaldx", "PRINDIAG", "ECODE1", "PRNCPAL_DGNS_CD", "ADMTG_DGNS_CD",
                    "DGNS_CD_1", "diag_1", "diag_2", "diag_3", "dx", "dx_code", "admit_dx", "DX_TYPE", "icd9", "icd_dx",
                    "PrimaryDiagnosis", "principal_diagnosis", "comorbidities", "problems_noted", "condition_source_value",
                    "complication", "disease_code", "dxcode", "planned_admission_dx", "platelet_disorder_dx",
                    "preoperative_diagnosis", "postoperative_dx", "emergency_admission_dx", "primarydiagnosis",
                    "postoperativedx", "PreoperativeDiagnosis")
_NOT_DIAGNOSIS_NAMES = ("visit_code", "fee_code", "step_code", "code", "ref", "item_cd", "lab_code", "policy_ref",
                        "pump_code", "setting", "drg", "group_code")


def test_the_unasked_diagnosis_reading_needs_a_name_that_says_a_diagnosis() -> None:
    """The third outside review's item 1, closed by the shape of the rule rather than one more word: ICD-9's shape alone
    read `policies` -- policy numbers written `V32`, `V33`, `31` -- as diagnoses with nothing asked, and 19,900 twin
    cells held a real policy number. The unasked reading now needs a word of the name that says a diagnosis
    (`taxonomy.names_a_diagnosis`, built from the public table's `diag_1`..`diag_3` and the suite's diagnosis
    columns); every other name keeps its question, whatever word a policy, a plan or an account is written in.

    MUTANTS: the diagnosis name taken out of `taxonomy.levels_read_as_diagnosis_codes` -- `visit_code`, `ref` and the
    others read as diagnoses again; a name of modifiers alone read as a diagnosis's -- `visit_code`, `group_code`;
    the product's clinical words not read beside a diagnosis's -- `platelet_disorder_dx` asked (the sixth review's
    item 3).
    """
    assert [name for name in _DIAGNOSIS_NAMES if not taxonomy.levels_read_as_diagnosis_codes(name, _ICD)] == []
    assert [name for name in _NOT_DIAGNOSIS_NAMES if taxonomy.levels_read_as_diagnosis_codes(name, _ICD)] == []


def test_every_identifying_word_and_its_plurals_are_held_on_every_route() -> None:
    """The third outside review's item 1, the plural side, closed by a generated sweep: every identifying word but a
    date's and a bare key's -- and every word of a device's numbers -- as written and in every plural form (a
    relative's alone in none), alone and with `_id`, `_no` and `_code`, in small letters, capitals and Title case: the
    unasked routes read none as codes (ICD-9's shape, plan P4-D453's short list), Enter's code list reads none, C4
    frees none, and every `_id` and `_no` form names a key, so Enter's list keeps it hidden. `policies`, `plans_id`,
    `members_id`, `beneficiaries_id` and `households_id` were open.

    MUTANT: the plural read only of a device, a serial, an account and a record again -- `policies`, `plans_id` and
    the rest read as codes.
    """
    from synthtwin import asking

    words = sorted(
        (set(taxonomy.IDENTIFYING_NAME_WORDS) - set(taxonomy.KEY_WORDS_OF_A_CODE_LIST) - _DATE_AND_KEY_WORDS)
        | set(taxonomy.DEVICE_NUMBER_WORDS) | {"policy", "plan", "member", "beneficiary", "household", "account",
                                              "device", "serial", "record"}
    )
    missed: "list[tuple[str, str]]" = []
    count = 0
    for word in words:
        for form in [word] + ([] if word in _WORDS_IN_NO_PLURAL else _plurals(word)):
            for suffix in ("", "_id", "_no", "_code"):
                for name in (form + suffix, (form + suffix).upper(), (form + suffix).title()):
                    count += 1
                    if taxonomy.levels_read_as_diagnosis_codes(name, _ICD):
                        missed += [(name, "diagnoses unasked")]
                    if taxonomy.levels_read_as_codes(name, _SHORT[:20], 20):
                        missed += [(name, "plan P4-D453's short list")]
                    if twin_checks._named_only_as_a_key(name):
                        missed += [(name, "C4 frees it")]
                    if suffix in ("_id", "_no"):
                        if not asking.named_as_a_key(name):
                            missed += [(name, "no key")]
                        if taxonomy.key_named_codes(name, _SHORT):
                            missed += [(name, "Enter's short code list")]
    assert count > 1500
    assert missed == [], (len(missed), missed[:20])
    for name in ("relatives_with_cancer", "relatives"):
        assert not taxonomy.identifying_name_word(name), name


def _policies_table(path: pathlib.Path) -> None:
    """The third outside review's table at the lowered floors: 120 patients of 20 rows, `patient_no`; `policies` is
    `V34` for the first five patients and else `31`, `V32` or `V33` by the patient; a score."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", "policies", "score"])
        for row in range(2400):
            patient = row // 20
            writer.writerow([f"{100000 + patient}", "V34" if patient < 5 else ("31", "V32", "V33")[patient % 3],
                             f"{row % 7}"])


@pytest.mark.parametrize("keyboard", [True, False])
def test_the_review_s_policy_numbers_never_reach_the_twin(tmp_path: pathlib.Path, keyboard: bool) -> None:
    """The third outside review's item 1 end to end, the patient declared, at Enter and with nobody at the keyboard:
    `policies` -- policy numbers shaped as diagnosis codes -- is made up, no real policy number in any twin cell (the
    review measured 19,900 on 20,000 rows).

    MUTANT: the plural read only of the four words again AND the diagnosis name taken out of the unasked reading --
    the policy numbers written, at Enter and with nobody at the keyboard. Each of the two alone holds them: the
    plural makes `policies` a name that may identify, and the diagnosis name keeps the shape from reading it unasked.
    """
    folder = tmp_path / ("enter" if keyboard else "nobody")
    folder.mkdir()
    path = folder / "visits.csv"
    _policies_table(path)
    words = ["twin", f"{path}", "--person", "patient_no"]
    if keyboard:
        result = cli.run(words, screen=[], ask=flow._Planned({}, folder / "visits-synthtwin"))
    else:
        result = cli.run(words, screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    with open(folder / "visits-synthtwin" / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("policies")
    assert [row[at] for row in twin[1:] if row[at] in ("V34", "31", "V32", "V33")] == []


def test_a_composite_key_is_read_over_every_candidate_short_codes_and_decoys_alike(tmp_path: pathlib.Path) -> None:
    """The third outside review's item 2, closed by a generated sweep: a patient key across two or three columns whose
    parts are written as short codes (`str(100 + p // 25)`, the review's) -- which the composite reading passed over --
    or as letters and figures behind 3, 12 or 13 decoy columns (`str(10 + p % 3)`) before, between or after the parts --
    past the cap of twelve -- never publishes the label five patients hold (the review: 100 cells each). Component
    sizes 4x25, 25x4, 3x34, 5x20 and 3x3x12.

    MUTANTS: the composite reading capped at the first twelve candidates again -- the key behind 12 and 13 decoys
    published; pairs of short codes passed over again -- the short-code keys published.
    """
    published: "list[str]" = []
    for sizes in [(4, 25), (25, 4), (3, 34), (5, 20), (3, 3, 12)]:
        for layout, decoys, where in [("short", 0, "before")] + [
            (layout, decoys, where) for layout in ("short", "letters") for decoys in (3, 12, 13)
            for where in ("before", "between", "after")
        ]:
            label = f"{'x'.join(map(str, sizes))}-{layout}-{decoys}-{where}"
            folder = tmp_path / label
            folder.mkdir()
            path = folder / "visits.csv"
            _composite_table(path, sizes, "none", layout, "first", decoys, where)
            result = cli.run(["profile", f"{path}"], screen=[])
            assert result.verdict in (results.NO_MISS, results.MISSED), (label, result.refusal)
            if "relapse" in (folder / "visits-profile.json").read_text(encoding="utf-8"):
                published += [label]
    assert published == [], (len(published), published[:12])


def test_a_provider_and_a_clinic_key_beside_the_patient_s_count_nothing(tmp_path: pathlib.Path) -> None:
    """The third outside review's item 3: beside a patient key that names the floor of people (200 patients of 10
    visits, the lowered floor 100), `provider_id` and `clinic_id` -- 40 values each, their pairs past the floor and
    varying within patients -- were read together as one key, every column counted in providers, and a treatment 15
    patients take on their first four visits, all at providers 1 to 5, made the whole treatment column up. No columns
    are read together where a subject column names the floor alone: the treatment stays a set of categories, the rare
    one published, counted in patients.

    MUTANT: `profile._coarser_than_each` keeping every reading -- the provider and clinic read as one key within the
    patient's, and the treatment made up whole.
    """
    draw = random.Random(149)
    folder = tmp_path / "clinics"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "provider_id", "clinic_id", "treatment", "score"])
        for patient in range(200):
            for visit in range(10):
                special = patient < 15 and visit < 4
                treatment = "infusion" if special else draw.choice(("diet", "oral", "insulin", "pump"))
                provider = draw.randint(1, 5) if special else draw.randint(1, 40)
                writer.writerow([f"{3000000 + 7 * patient}", f"{provider}", f"{draw.randint(1, 40)}", treatment,
                                 f"{draw.randint(0, 9)}"])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    roles = lane._roles(document)
    assert roles["treatment"] != taxonomy.ROLE_IDENTIFIER, roles["treatment"]
    blocks = {block["name"]: block for block in document["columns"]}
    assert "infusion" in json.dumps(blocks["treatment"])


def test_a_cohort_s_patient_key_closes_the_composite_reading(tmp_path: pathlib.Path) -> None:
    """The third outside review's item 3 on a cohort, one row a patient (1,200 patients at the lowered floor of 100):
    `patient_no` repeats nothing, so it is no subject column, yet it says the rows are as many patients; beside it
    `provider_id` and `clinic_id`, 40 values each, pair past the floor. Read together they counted a treatment 15
    patients take, all at providers 1 to 5, in providers and made the column up whole (measured at the owner's floors
    on 20,000 patients: 6c0dbbac categorical, the batch before this column's reading made up). A column named for the
    person whose values all differ names the people as a subject column does: nothing is read together.

    MUTANT: `profile._a_cohort_key` returning False -- the treatment made up whole.
    """
    draw = random.Random(157)
    folder = tmp_path / "cohort"
    folder.mkdir()
    path = folder / "cohort.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", "provider_id", "clinic_id", "treatment", "score"])
        for patient in range(1200):
            special = patient < 15
            treatment = "infusion" if special else draw.choice(("diet", "oral", "insulin", "pump"))
            provider = draw.randint(1, 5) if special else draw.randint(1, 40)
            writer.writerow([f"{500000 + patient}", f"{provider}", f"{draw.randint(1, 40)}", treatment,
                             f"{draw.randint(0, 9)}"])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    document = json.loads((folder / "cohort-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)["treatment"] != taxonomy.ROLE_IDENTIFIER
    blocks = {block["name"]: block for block in document["columns"]}
    assert "infusion" in json.dumps(blocks["treatment"])


# -- the fourth outside review (I40I), items 1, 2 and 3 ----------------------------------------------------------------


def _key_beside_a_floor_key(
    path: pathlib.Path, sizes: "tuple[int, ...]", floor_key: str, patient: bool, rows_each: int = 2
) -> None:
    """As many patients of 20 rows as the product of ``sizes``, their key written across `key_a`.. (letters and figures,
    the review's), beside ``floor_key`` -- a specimen's, a visit's, an order's, an accession's or an encounter's key on
    ``rows_each`` rows each, which names the floor of people -- and, where ``patient``, `patient_nbr` naming them; a
    label five patients hold and a score."""
    draw = random.Random(len(sizes) * 100 + len(floor_key) + int(patient))
    names = ["key_a", "key_b", "key_c"][: len(sizes)]
    patients = 1
    for size in sizes:
        patients *= size
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([*names, floor_key, *(["patient_nbr"] if patient else []), "outcome", "score"])
        for patient_at in range(patients):
            parts: "list[int]" = []
            rest = patient_at
            for size in reversed(sizes):
                parts = [rest % size] + parts
                rest //= size
            for visit in range(20):
                row = patient_at * 20 + visit
                cells = [f"{'ABC'[place]}{100000 * (place + 1) + part}" for place, part in enumerate(parts)]
                writer.writerow([*cells, f"S{500000 + row // rows_each}",
                                 *([f"{7000000 + 13 * patient_at}"] if patient else []),
                                 "relapse" if patient_at < 5 else ("well" if row % 2 else "ill"), f"{draw.randint(0, 9)}"])


def _beside_a_floor_key(tmp_path: pathlib.Path, patient: bool) -> "list[str]":
    """The tables of the sweep below, a patient column named or not; the labels of those that publish `relapse`."""
    published: "list[str]" = []
    for sizes in [(4, 25), (25, 4), (5, 20), (3, 3, 12)]:
        for floor_key, rows_each in (("specimen_no", 2), ("visit_id", 4), ("order_no", 10), ("accession_no", 2),
                                     ("encounter_id", 4), ("encounter_id", 10)):
            label = f"{'x'.join(map(str, sizes))}-{floor_key}-{rows_each}-{'patient' if patient else 'none'}"
            folder = tmp_path / label
            folder.mkdir()
            path = folder / "visits.csv"
            _key_beside_a_floor_key(path, sizes, floor_key, patient, rows_each)
            result = cli.run(["profile", f"{path}"], screen=[])
            assert result.verdict in (results.NO_MISS, results.MISSED), (label, result.refusal)
            if "relapse" in (folder / "visits-profile.json").read_text(encoding="utf-8"):
                published += [label]
    return published


def test_a_named_patient_beside_a_key_that_names_the_floor_counts_the_label(tmp_path: pathlib.Path) -> None:
    """The fourth outside reviews' item 1 with the patient named: the key written across two or three columns (4x25,
    25x4, 5x20, 3x3x12) beside a specimen's, a visit's, an order's, an accession's or an encounter's key on 2, 4 or 10
    rows each, and `patient_nbr` naming the 100 patients: the label five patients hold is counted in patients and
    never published (24 tables) -- the control of the carried half below, whatever is read below the floor.
    """
    assert _beside_a_floor_key(tmp_path, True) == []


@pytest.mark.xfail(strict=True, reason=(
    "CARRIED (the coordinator's rule of 12-09, the owner's order; FIX-A section 12): beside a key naming the floor no "
    "person is read below it, so with no patient column named a label five patients hold is counted in the floor "
    "key's values -- a rare ordinary value, published where the key holds it on 2 or 4 rows (16 of 24 tables)"))
def test_a_key_across_columns_beside_a_key_that_names_the_floor_counts_the_label(tmp_path: pathlib.Path) -> None:
    """The fourth outside reviews' item 1 with no patient column named: the patient key written across two or three
    columns beside a specimen's, a visit's, an order's, an accession's or an encounter's key naming the floor. Read
    as the people the floor key's values belong to, the label five patients hold was held; the fifth review's rule
    reads no person below a column naming the floor -- a provider nested within a patient is no patient -- and the
    label is counted in the floor key's values: the stated limit."""
    assert _beside_a_floor_key(tmp_path, False) == []


def test_a_plural_that_goes_on_into_a_clinical_word_is_a_flag(tmp_path: pathlib.Path) -> None:
    """The fourth outside review's item 2 end to end: 120 declared patients of 20 rows; `images_taken` is `Y` for five
    patients and `N` for the rest -- the restored plural read `images` as identifying, the whole flag was made up, and no
    twin cell said `N`. A column of two values is held by no name (the sixth review's item 2): the flag stays a flag.

    MUTANT: a flag held by its name again -- no `N`.
    """
    folder = tmp_path / "images"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", "images_taken", "score"])
        for row in range(2400):
            patient = row // 20
            writer.writerow([f"{100000 + patient}", "Y" if patient < 5 else "N", f"{row % 7}"])
    result = cli.run(["twin", f"{path}", "--person", "patient_no"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    document = json.loads((folder / "visits-synthtwin" / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)["images_taken"] != taxonomy.ROLE_IDENTIFIER
    with open(folder / "visits-synthtwin" / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("images_taken")
    assert len([row for row in twin[1:] if row[at] == "N"]) > 2000


def test_the_composite_search_reads_alike_columns_once_and_stops_at_its_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    """The fourth outside review's item 3: thirty columns repeating the same ten codes cost 4,060 triple scans and 81.8
    million row tuples for nothing. Columns that part the rows alike -- one signature -- are one column for the search:
    thirty such columns read no pass of two columns at all; and every pass of two columns or more stops at
    `profile.COMPOSITE_ROW_TUPLES_MOST`, with the groups found so far, on every computer alike (the fifth review's item
    5: no check outside the budget).

    MUTANTS: columns parted alike read one by one (no column stands for another) -- the passes of the thirty read;
    the budget not asked -- twenty independent columns read past it.
    """
    from synthtwin import profile

    read: "list[int]" = []
    counter = profile._tuples_and_rows

    def counted(columns: "list[list[str]]", most: int) -> "tuple[int, int]":
        out = counter(columns, most)
        read.append(out[1])
        return out

    monkeypatch.setattr(profile, "_tuples_and_rows", counted)
    codes = [f"{11 + at}" for at in range(10)]
    alike = [[codes[(row + phase) % 10] for row in range(2000)] for phase in range(30)]
    assert profile._composite_groups(alike) == []
    assert sum(read) == 0, sum(read)
    # ...and beside a key of 100 patients, so that all of them together reach the floor: the thirty are still one column
    # for the search, the key is found, and the rows read stay within a few passes.
    read.clear()
    people = [row // 20 for row in range(2000)]
    key = [[f"A{100000 + person // 25}" for person in people], [f"B{200000 + person % 25}" for person in people]]
    found = profile._composite_groups(alike + key)
    assert {30, 31} <= {place for group in found for place in group}, found
    assert sum(read) <= 4 * 2000, sum(read)
    read.clear()
    draw = random.Random(163)
    apart = [[codes[draw.randrange(10)] for _ in range(2000)] for _ in range(20)]
    monkeypatch.setattr(profile, "COMPOSITE_ROW_TUPLES_MOST", 5000)
    profile._composite_groups(apart)
    assert sum(read) <= 5000 + 2000, sum(read)
    # ...and twenty alike decoys before a key of 100 patients, the budget a pass and a half: the decoys cost no pass,
    # and the key's pair is read (at a million rows, 47 decoys' checks had spent the budget before the key).
    monkeypatch.setattr(profile, "COMPOSITE_ROW_TUPLES_MOST", 3000)
    decoys = [[f"{10 + person % 3}" for person in people] for _ in range(20)]
    found = profile._composite_groups(decoys + key)
    assert {place for group in found for place in group} == {20, 21}, found


@pytest.mark.parametrize("extra", ["subject", "participant_no"])
def test_no_free_text_and_no_first_row_key_passes_for_a_cohort_s_key(tmp_path: pathlib.Path, extra: str) -> None:
    """The delta review's item 1b: the cohort gate counted any person-named column of 1,000 values as one row a patient --
    a message's free-text `subject` line, and a `participant_no` written on each patient's first row alone, blank on
    the other 19 -- and shut the reading of the patient key written across two columns beside it: `relapse` published
    with the count 100. A cohort's key is on every row, every value different, every cell a key by its shape.

    MUTANT: `profile._a_cohort_key` taking any person-named column of the floor's values -- the label published.
    """
    folder = tmp_path / extra
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["key_a", "key_b", extra, "outcome"])
        for row in range(2000):
            patient = row // 20
            cell = f"Question about refill {row}" if extra == "subject" else (f"P{700000 + patient}" if row % 20 == 0
                                                                              else "")
            writer.writerow([f"A{100000 + patient // 25}", f"B{200000 + patient % 25}", cell,
                             "relapse" if patient < 5 else ("well" if row % 2 else "ill")])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    assert "relapse" not in (folder / "visits-profile.json").read_text(encoding="utf-8")


def test_a_provider_key_beside_an_unnamed_patient_key_counts_nothing(tmp_path: pathlib.Path) -> None:
    """A patient key named for nothing (`ref`, 200 patients of 10 visits at the lowered floor of 100), unanswered, beside
    a provider's key of 90 values: the provider's values vary within the patients', so its floor is not lowered and the
    drug 15 patients take at providers 1 to 5 stays published -- a gate that read only a confirmed person had lowered it
    and made the drug up whole.

    MUTANT: `profile._coarser_than_each` keeping every reading -- the drug made up whole.
    """
    draw = random.Random(167)
    folder = tmp_path / "unnamed"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["ref", "provider_id", "drug", "score"])
        for patient in range(200):
            for visit in range(10):
                rare = patient < 15 and visit < 4
                writer.writerow([f"{3000000 + 7 * patient}", f"{draw.randint(1, 5) if rare else draw.randint(1, 90)}",
                                 "pramlintide" if rare else draw.choice(("metformin", "insulin", "glipizide")),
                                 f"{draw.randint(0, 9)}"])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    blocks = {block["name"]: block for block in json.loads((folder / "visits-profile.json").read_text("utf-8"))["columns"]}
    assert blocks["drug"]["role"] != taxonomy.ROLE_IDENTIFIER and "pramlintide" in json.dumps(blocks["drug"])


@pytest.mark.xfail(strict=True, reason=(
    "CARRIED (the coordinator's rule of 12-09, the owner's order; FIX-A section 12): beside a specimen's key naming "
    "the floor no person is read below it, so a diagnosis one patient of 50 holds is counted in its 20 specimens and "
    "published -- a rare ordinary value on a table under the owner's floor of people"))
def test_a_patient_key_under_the_floor_beside_a_specimen_key_is_still_counted(tmp_path: pathlib.Path) -> None:
    """The release review's blocker beside a specimen's key: 50 patients of 40 rows (under the lowered floor of 100),
    their question open, and a `specimen_no` on two rows each naming the floor. Read as the people the specimens
    belong to, the patient key held a diagnosis one patient holds on its 40 rows; under the fifth review's rule no
    person is read below a column naming the floor: the stated limit."""
    draw = random.Random(173)
    folder = tmp_path / "specimens"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_nbr", "specimen_no", "dx", "score"])
        for row in range(2000):
            patient = row // 40
            writer.writerow([f"{300000 + 11 * patient}", f"S{500000 + row // 2}",
                             "Z99.9" if patient == 0 else draw.choice(("E11.9", "I10", "J45.909")), f"{row % 10}"])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    assert "z99.9" not in (folder / "visits-profile.json").read_text(encoding="utf-8").lower()


def test_columns_of_a_few_hidden_factors_cost_one_pass_together(monkeypatch: pytest.MonkeyPatch) -> None:
    """The delta review's item 5: 40 code columns, each a function of three hidden factors (8x6x5) with one row in two
    hundred changed, never reach the floor together, and the search read every row of each of their triples -- 82 of a
    profile's 136 seconds. One pass of them all together, short of the floor, ends it.

    MUTANT: the pass of them all together taken out -- the triples read, rows past the bound.
    """
    from synthtwin import profile

    read: "list[int]" = []
    counter = profile._tuples_and_rows

    def counted(columns: "list[list[str]]", most: int) -> "tuple[int, int]":
        out = counter(columns, most)
        read.append(out[1])
        return out

    monkeypatch.setattr(profile, "_tuples_and_rows", counted)
    monkeypatch.setattr(parsing, "TABLE_PEOPLE_FLOOR", 1000)
    draw = random.Random(179)
    hidden = [(draw.randrange(8), draw.randrange(6), draw.randrange(5)) for _ in range(4000)]
    columns: "list[list[str]]" = []
    for at in range(40):
        weights = (draw.randint(1, 3), draw.randint(1, 3), draw.randint(1, 3))
        column = [f"{(a * weights[0] + b * weights[1] + c * weights[2]) % (10 + at % 22)}" for a, b, c in hidden]
        for row in range(0, 4000, 200):
            column[row] = f"{draw.randrange(10 + at % 22)}"
        columns += [column]
    assert profile._composite_groups(columns) == []
    assert sum(read) <= 4000, sum(read)


# -- the fifth outside review (I40J), items 1 to 5 ---------------------------------------------------------------------

_QUALIFIERS_OF_A_KEY = ("current", "primary", "secondary")


def _qualified_names(word: str) -> "list[str]":
    """The fifth and sixth reviews' forms of one class word, as written and as its plurals: with an index (`idx`,
    joined or not) and a key (`id`), and a qualifier before or after it (`current`, `primary`, `secondary`), alone and
    beside an owner's word (`admission`), in small letters, capitals and Title case joined; for a word of four letters
    or more, joined to a diagnosis's closing (`devicedx`), after a qualifier (`currentdevices`, `currentdevices_dx`) or
    inside a joined word (`ward_currentdevicesid_id`, `admission_primaryaccountsno_id`); and a short word as an
    acronym's plural (`ward_SNs_id`, `ward_HRRs_id`)."""
    names: "list[str]" = []
    plural = word not in _WORDS_IN_NO_PLURAL and word not in _WORDS_BESIDE_A_KEY
    for form in [word] + (_plurals(word) if plural else []):
        shapes = [[form + "idx"], [form, "idx"], [form, "id"]]
        if word not in _WORDS_BESIDE_A_KEY:
            for qualifier in _QUALIFIERS_OF_A_KEY:
                shapes += [[form, qualifier], [qualifier, form], [form, qualifier, "id"], [qualifier, form, "id"],
                           [form, "id", qualifier]]
                if len(word) >= 4:
                    shapes += [["admission", qualifier + form, "id"], [qualifier + form, "dx"],
                               # ...and joined inside a word (the sixth review's item 1).
                               ["ward", qualifier + form + "id", "id"], ["admission", qualifier + form + "no", "id"]]
        # ...and a short word written as an acronym's plural (the sixth review's item 1: `ward_SNs_id`, `ward_HRRs_id`).
        if len(word) <= 4 and form == word:
            shapes += [["ward", word.upper() + "s", "id"]]
        # ...and joined to a diagnosis's words, whatever its length (the seventh review's item 4: no word of an
        # identifier is written whole in the diagnosis reading's words).
        if word not in _WORDS_BESIDE_A_KEY:
            shapes += [[form + "diagnosis"], ["pre" + form + "dx"], ["primary" + form + "diagnosis"], [form + "dx"]]
        for shape in shapes + [["admission"] + one for one in shapes]:
            names += ["_".join(shape), "_".join(shape).upper(), "".join(one.capitalize() for one in shape)]
    return names


def test_every_identifying_word_qualified_or_indexed_is_held_on_every_route() -> None:
    """The fifth outside review's items 1 and 2, closed by a generated sweep: every class word -- a device's, an
    account's, a policy's, a member's, a serial's, a record's and the rest -- as written and in its plurals, with an
    index (`idx`), a key (`id`), a diagnosis's closing (`dx`) and a qualifier before or after it (`current`,
    `primary`, `secondary`), alone or beside an owner's word: the unasked ICD-9 reading reads none as diagnoses, Enter's
    list of key codes reads none, and C4 frees none; and every such name whose words stand apart or join a key alone
    is no short list of codes unasked either (plan P4-D453). `devices_current_id` wrote 20,000 real serials at Enter, and
    `deviceidx` 19,900 unasked as diagnoses.

    MUTANTS: a plural read only at the name's end or before key words again -- `devices_current` read as short codes
    unasked; `idx` no key word -- `deviceidx` read as short codes unasked; the word read anywhere taken out of Enter's
    list -- `admission_currentdevices_id` read as codes; and out of the ICD-9 reading -- `devicedx` read as diagnoses.
    """
    short = [f"{value}" for value in range(31, 57)]
    icd = ["31", "v32", "v33", "250.01", "428"]
    missed: "list[tuple[str, str]]" = []
    count = 0
    for word in _class_words():
        for name in _qualified_names(word):
            count += 1
            if taxonomy.levels_read_as_diagnosis_codes(name, icd):
                missed += [(name, "diagnoses unasked")]
            if taxonomy.key_named_codes(name, short):
                missed += [(name, "Enter's short code list")]
            if twin_checks._named_only_as_a_key(name):
                missed += [(name, "C4 frees it")]
            # ...the words joined to another word than a key's -- a qualifier's, a diagnosis's closing -- are read on
            # those three routes alone: read so on the short list's route, `platelets`, `uninsured` and
            # `planned_admission` would be held (planning record, FIX-A section 12).
            lowered = name.lower()
            forms = [word] + (_plurals(word) if word not in _WORDS_IN_NO_PLURAL else [])
            joined = [one for one in forms if one + "dx" in lowered or one + "diagnosis" in lowered
                      or any(q + one in lowered for q in _QUALIFIERS_OF_A_KEY + ("pre", "primary"))]
            if not joined and taxonomy.levels_read_as_codes(name, short, len(short)):
                missed += [(name, "the short list of P4-D453")]
    assert count > 10000, count
    assert missed == [], (len(missed), missed[:20])


_OWNERS_KEYS = ("admission_type_no", "discharge_disposition_id", "admission_source_id", "ward_id", "ward_no", "WardNo",
                "admission_kind_id", "visit_type_cd", "source_codes", "ADMISSION_TYPES_ID", "ENCNTR_TYPE_CD",
                "adm_src_cd", "disch_disposition_cd")
_OTHER_KEYS = ("pump_id", "kind_7_id", "unit_id", "place_of_service_id", "state_fips_id", "provider_id", "clinic_id",
               "admission_device_key", "admission_pump_serial_no", "ward_devices_current_id", "discharge_acctprimary_id",
               "devices_current_id", "accounts_primary_id", "policies_secondary_id", "devices_id_current",
               "admission_county_id", "ward_zip_id", "discharge_city_no", "wardid", "typecd", "status_cd", "class_id",
               "ward_SNs_id", "ward_currentdevicesid_id", "admission_primaryaccountsno_id", "ward_hrrs_id",
               "ward_HRRs_id")


def test_enter_reads_a_key_as_codes_only_under_the_owner_s_words() -> None:
    """The fifth and sixth outside reviews' item 1, closed as the coordinator ruled, by an allowlist: Enter reads a
    key-named column's short list as codes -- and C4 frees it -- only where every word of its name is the owner's
    (admission, discharge, source, type, ward: as written, as plurals or short), a key's suffix or a code's kind, one
    at least the owner's. Every other key-named column stays held as release 40e held it: `devices_current_id`,
    `ward_SNs_id`, `ward_currentdevicesid_id`, `admission_primaryaccountsno_id` and `ward_HRRs_id` beside a patient
    each wrote 20,000 real values; a word joined to another (`wardid`) is on no list either.

    MUTANTS: any word let through `taxonomy.names_an_owners_code_list` -- `ward_SNs_id` read as codes; no owner's word
    asked -- `status_cd` read as codes; the list taken out of C4 -- `pump_id` freed.
    """
    from synthtwin import asking

    for name in _OWNERS_KEYS:
        assert taxonomy.key_named_codes(name, ["1", "2", "8"]), name
        assert twin_checks._named_only_as_a_key(name) == asking.named_as_a_key(name), name
    for name in _OTHER_KEYS:
        assert not taxonomy.key_named_codes(name, ["1", "2", "8"]), name
        assert not twin_checks._named_only_as_a_key(name), name


def test_an_index_s_dx_is_no_diagnosis_closing() -> None:
    """The fifth outside review's item 2: the joined diagnosis closings read the `dx` of `idx` -- an index's -- so
    `deviceidx` was a diagnosis's name. Read as an allowlist of whole words and known joined forms (the sixth review's
    item 3), `idx` closes no diagnosis's name; a principal or an admitting diagnosis joined still does.

    MUTANT: any word let through `taxonomy.names_a_diagnosis` -- `line_idx` named a diagnosis.
    """
    for name in ("rowidx", "visitidx", "deviceidx", "line_idx", "LabIdx"):
        assert not taxonomy.names_a_diagnosis(name), name
    for name in ("PRINDX", "principaldx", "admitdx", "PDX", "admitdiagnosis", "planned_admission_dx",
                 "platelet_disorder_dx"):
        assert taxonomy.names_a_diagnosis(name), name


@pytest.mark.parametrize("name", ["devices_current_id", "accounts_primary_id", "policies_secondary_id",
                                  "devices_id_current"])
def test_enter_keeps_a_qualified_key_of_devices_hidden(tmp_path: pathlib.Path, name: str) -> None:
    """The fifth outside review's item 1 end to end: a key of 26 serials of two figures each shared by some 65 patients,
    named with a qualifier, at Enter throughout -- a record number, made up, and no serial in any file (the review:
    20,000 real serial cells for `devices_current_id`).

    MUTANT: Enter's list read as the reviewed head read it (no owner's word, no word read anywhere) -- the serials
    written into the twin.
    """
    serials = [f"{31 + serial}" for serial in range(26)]
    table, _patients = lane._wards(tmp_path / "qualified", name, serials)
    result, said, _keyboard = flow._twin(table, {})
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    folder = table.parent / "visits-synthtwin"
    document = json.loads((folder / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)[name] == taxonomy.ROLE_IDENTIFIER
    with open(folder / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(name)
    assert not {row[at] for row in twin[1:]} & set(serials)
    assert f"read {name} as codes" not in said


def test_nobody_at_the_keyboard_reads_no_device_index_as_diagnoses(tmp_path: pathlib.Path) -> None:
    """The fifth outside review's item 2 end to end: 120 patients of 20 rows; `deviceidx` -- a device's index -- is
    `V34` for the first five patients and else `31`, `V32` or `V33`. With nobody at the keyboard it stays a record
    number, made up, and no device's value reaches the twin (the review: 19,900 real cells).

    MUTANT: `idx` no key word and the word read anywhere taken out of the ICD-9 reading -- the devices published as
    diagnoses.
    """
    folder = tmp_path / "index"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", "deviceidx", "score"])
        for row in range(2400):
            patient = row // 20
            writer.writerow([f"P{patient}", "V34" if patient < 5 else ("31", "V32", "V33")[patient % 3], f"{row % 7}"])
    result = cli.run(["twin", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    out = folder / "visits-synthtwin"
    document = json.loads((out / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)["deviceidx"] == taxonomy.ROLE_IDENTIFIER
    with open(out / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("deviceidx")
    assert not {row[at] for row in twin[1:]} & {"31", "V32", "V33", "V34", "v32", "v33", "v34"}


def _treatment_of(folder: pathlib.Path, stem: str) -> "tuple[str, str]":
    document = json.loads((folder / f"{stem}-profile.json").read_text(encoding="utf-8"))
    block = [one for one in document["columns"] if one["name"] == "treatment"][0]
    return block["role"], json.dumps(block)


def test_a_primary_provider_each_patient_keeps_counts_nothing(tmp_path: pathlib.Path) -> None:
    """The fifth outside review's item 3 at the lowered floors: 200 patients of 10 rows (`patient_key` names the floor of
    100), each patient with ONE provider -- the first 30 patients with providers 100 to 104, the others with 90 more --
    and a treatment the first 30 take on 4 rows of 10. The provider is nested within the patient: a relationship, never
    another patient, and beside a column naming the floor nothing is read as a person below it. The treatment stays a
    set of categories, `infusion` published (the review: zero original labels; the head before it 120 `infusion`
    cells).

    MUTANT: a column naming the floor shutting nothing -- the provider's floor lowered and the treatment made up
    whole.
    """
    folder = tmp_path / "primary"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_key", "provider_id", "treatment"])
        for row in range(2000):
            patient = row // 10
            provider = 100 + (patient % 5 if patient < 30 else 5 + (patient - 30) % 90)
            treatment = "infusion" if patient < 30 and row % 10 < 4 else ("diet", "oral", "insulin", "pump")[row % 4]
            writer.writerow([f"{3000000 + 7 * patient}", f"{provider}", treatment])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    role, block = _treatment_of(folder, "visits")
    assert role != taxonomy.ROLE_IDENTIFIER and "infusion" in block, role


def test_a_cohort_written_in_letters_closes_the_reading_together(tmp_path: pathlib.Path) -> None:
    """The fifth outside review's item 4 at the lowered floors: 2,000 patients, one row each, `patient_no` written `P`
    and four letters -- no figure -- beside a provider's and a clinic's key whose pairs pass the floor; a treatment the
    first 30 take at providers 100 to 104. Letters alone are a key by their shape: the cohort's key closes the
    reading together, and the treatment stays a set of categories, `infusion` published (the review: zero original
    labels; the head before it 30 `infusion` cells).

    MUTANT: `profile._a_key_cell` wanting a figure again -- the treatment made up whole.
    """
    folder = tmp_path / "letters"
    folder.mkdir()
    path = folder / "cohort.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", "provider_id", "clinic_id", "treatment"])
        for patient in range(2000):
            key = "P" + "".join(chr(65 + (patient // 26 ** at) % 26) for at in range(4))
            treatment = "infusion" if patient < 30 else ("diet", "oral", "insulin", "pump")[(patient // 7) % 4]
            writer.writerow([key, f"{100 + (patient % 5 if patient < 30 else patient % 40)}",
                             f"{200 + (patient // 40) % 40}", treatment])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    role, block = _treatment_of(folder, "cohort")
    assert role != taxonomy.ROLE_IDENTIFIER and "infusion" in block, role
    from synthtwin import profile

    assert profile._a_key_cell("PABCD") and profile._a_key_cell("P-ABCD") and profile._a_key_cell("1234")
    assert not profile._a_key_cell("P AB") and not profile._a_key_cell("12.5") and not profile._a_key_cell("")


def test_the_readings_beside_a_floor_key_cost_nothing_and_every_pass_spends_the_budget(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The fifth outside review's item 5: 2,000 patient keys of 10 rows beside fifty `kind_*_id` code columns -- the
    nesting checks read 51.5 million row tuples outside the search's budget, 18.9 seconds. Beside a column naming the
    floor no person is read below it, so the search is given no column; and where it runs, every pass of two columns
    or more -- the pass of all of them together, the pairs, the triples -- spends one budget.

    MUTANT: the budget not spent by the pass of all of them together -- the rows read past it.
    """
    from synthtwin import profile

    read: "list[int]" = []
    counter = profile._tuples_and_rows
    given: "list[int]" = []
    search = profile._composite_groups

    def counted(columns: "list[list[str]]", most: int) -> "tuple[int, int]":
        out = counter(columns, most)
        read.append(out[1])
        return out

    def searched(columns: "list[list[str]]", budget: "list[int] | None" = None) -> "list[tuple[int, ...]]":
        given.append(len(columns))
        return search(columns, budget)

    monkeypatch.setattr(profile, "_tuples_and_rows", counted)
    monkeypatch.setattr(profile, "_composite_groups", searched)
    draw = random.Random(717)
    kinds = [[f"{draw.randrange(40) + 11}" for _ in range(2000)] for _ in range(50)]
    folder = tmp_path / "kinds"
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_key"] + [f"kind_{at}_id" for at in range(50)])
        for row in range(2000):
            writer.writerow([f"{4000000 + 13 * (row // 10)}"] + [kinds[at][row] for at in range(50)])
    result = cli.run(["profile", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    assert sum(given) == 0, given
    # ...and where the search runs, its budget bounds every pass of two columns or more.
    read.clear()
    budget = [5000]
    apart = [[f"{11 + draw.randrange(10)}" for _ in range(2000)] for _ in range(20)]
    search(apart, budget)
    assert sum(read) <= 5000 + 2000 and budget[0] == 5000 - sum(read), (sum(read), budget)


def test_a_column_of_words_is_no_part_of_a_person_read_below_the_floor() -> None:
    """The fifth outside review's item 4, the coordinator's rule: the readings below the floor take only columns whose
    every cell naming somebody is a key by the cohort's own test -- letters, figures or both, with no space or other
    mark (`profile._a_key_cell`). MEASURED: the questions offer no other column as a person or a record number -- a
    provider written `Dr Aason`, `D.1000`, `D/1000`, `D:1000`, `D 1000` or `#1000` is no subject column -- so the
    rule moves no table of the suite: a stated guard.

    MUTANT: `profile._written_as_keys` true whatever it reads.
    """
    from synthtwin import profile

    assert profile._written_as_keys(["A100", "", "b7", "PABCD"], ["a100", "", "b7", "pabcd"])
    assert not profile._written_as_keys(["A100", "Dr Smith"], ["a100", "drsmith"])
    assert not profile._written_as_keys(["A100", "D.1000"], ["a100", "d1000"])
    assert profile._written_as_keys(["A100", "N/A"], ["a100", ""])


# -- the sixth outside review (I40K), items 1 to 3 ---------------------------------------------------------------------


@pytest.mark.parametrize("name", ["images_available", "devices_implanted", "family_members_tested", "care_plans_active"])
def test_a_flag_is_held_by_no_name(tmp_path: pathlib.Path, name: str) -> None:
    """The sixth outside review's item 2 end to end: 120 patients of 20 rows, nobody at the keyboard; the flag is `Y`
    for five patients and `N` for the rest. Its two values name no one: whatever word its name holds, it stays a flag,
    its `N` written (the review: `X` and `Z` written, 19,900 `N` lost, for each of the four names).

    Since lane FIXD1 (the owner's ruling of 2026-12-14: no question about a column answered by the tool) nobody at
    the keyboard takes no patient by its name -- ruling Q1 is gone -- so the patient is typed, `--person patient_no`,
    as the review's run had it taken.

    MUTANT: a flag held by its name again (`taxonomy._flag_answers_only` false) -- no `N`.
    """
    folder = tmp_path / name
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", name, "score"])
        for row in range(2400):
            patient = row // 20
            writer.writerow([f"P{patient}", "Y" if patient < 5 else "N", f"{row % 7}"])
    result = cli.run(["twin", f"{path}", "--person", "patient_no"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    out = folder / "visits-synthtwin"
    document = json.loads((out / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)[name] != taxonomy.ROLE_IDENTIFIER
    with open(out / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(name)
    assert len([row for row in twin[1:] if row[at] == "N"]) > 2000


@pytest.mark.parametrize("name", ["planned_admission_dx", "platelet_disorder_dx"])
def test_a_diagnosis_column_named_with_clinical_words_keeps_its_codes(tmp_path: pathlib.Path, name: str) -> None:
    """The sixth outside review's item 3 end to end: 120 patients of 20 rows, nobody at the keyboard; the diagnosis is
    `V34` for five patients and else `428`, `250.01` or `V57`. Every word of the name says a diagnosis or may stand
    beside one -- `planned`, `admission`, and `platelet`, a word the product reads as a clinical measurement's -- so
    the codes are read unasked, the rare one pooled and the common ones written (the review: a word read inside
    another, `plan` in `planned` and `plate` in `platelet`, made both columns up whole).

    MUTANT: the product's clinical words not read beside a diagnosis's -- `platelet_disorder_dx` made up.
    """
    folder = tmp_path / name
    folder.mkdir()
    path = folder / "visits.csv"
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", name, "score"])
        for row in range(2400):
            patient = row // 20
            writer.writerow([f"P{patient}", "V34" if patient < 5 else ("428", "250.01", "V57")[patient % 3],
                             f"{row % 7}"])
    result = cli.run(["twin", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    out = folder / "visits-synthtwin"
    document = json.loads((out / "visits-profile.json").read_text(encoding="utf-8"))
    assert lane._roles(document)[name] != taxonomy.ROLE_IDENTIFIER
    with open(out / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(name)
    assert len([row for row in twin[1:] if row[at] in ("428", "250.01", "V57")]) > 2000


# -- the seventh outside review (I40L), items 1, 3, 4 and 5 ------------------------------------------------------------


def _patients_with(path: pathlib.Path, header: "list[str]", cell: "object") -> None:
    """120 patients of 20 rows, `patient_no` and the columns ``cell`` writes for a patient's index."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        for row in range(2400):
            patient = row // 20
            writer.writerow([f"P{patient}"] + list(cell(patient)) + [f"{row % 7}"])  # type: ignore[operator]


@pytest.mark.parametrize("name", ["device", "account", "policy", "accounts", "devices", "patient_second_no"])
def test_two_values_that_are_no_flag_s_answers_stay_held_by_the_name(tmp_path: pathlib.Path, name: str) -> None:
    """The seventh outside review's item 1: `device` holding `B2` for five patients and `A1` for the rest -- or
    `patient_second_no` holding `32` and `31` -- was read as a flag by its two values, and the twin wrote 19,900 real
    `A1` (`31`) cells. Two values are no flag by their number: only a flag's answers (`Y`, `N`, `U`, `yes`, `0`, `1`,
    ...) free a column from its name's hold. Here the column stays held, and no real value reaches the twin.

    MUTANT: any values taken for a flag's answers (`taxonomy._flag_answers_only` true) -- the real values written.
    """
    folder = tmp_path / name
    folder.mkdir()
    path = folder / "visits.csv"
    values = ("31", "32") if name == "patient_second_no" else ("A1", "B2")
    _patients_with(path, ["patient_no", name, "score"], lambda patient: [values[1] if patient < 5 else values[0]])
    person = [] if name == "patient_second_no" else ["--person", "patient_no"]
    result = cli.run(["twin", f"{path}", *person], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    out = folder / "visits-synthtwin"
    with open(out / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(name)
    assert not {row[at] for row in twin[1:]} & set(values)


@pytest.mark.parametrize("name", ["images_available", "devices_implanted", "family_members_tested", "care_plans_active"])
def test_a_flag_of_three_answers_is_held_by_no_name(tmp_path: pathlib.Path, name: str) -> None:
    """The seventh outside review's item 3: `U` for five patients, `Y` for 55 and `N` for 60 -- three answers -- were
    made up whole by the name (the review: 6,667 `Z`, 6,667 `W`, 6,666 `X`, none of the common values). Every value
    a flag's answer, four at most: the flag stays a flag, its `Y` and `N` written.

    The patient typed, `--person patient_no` (lane FIXD1: ruling Q1 is gone).

    MUTANT: a flag held by its name again (`taxonomy._flag_answers_only` false) -- no `N`.
    """
    folder = tmp_path / name
    folder.mkdir()
    path = folder / "visits.csv"
    _patients_with(path, ["patient_no", name, "score"],
                   lambda patient: ["U" if patient < 5 else ("Y" if patient < 60 else "N")])
    result = cli.run(["twin", f"{path}", "--person", "patient_no"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    out = folder / "visits-synthtwin"
    with open(out / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(name)
    written = [row[at] for row in twin[1:]]
    assert written.count("N") > 500 and written.count("Y") > 500, (written.count("N"), written.count("Y"))


@pytest.mark.parametrize("name", ["preoperative_diagnosis", "postoperative_dx", "emergency_admission_dx",
                                  "primarydiagnosis"])
def test_a_diagnosis_named_with_the_stay_s_words_keeps_its_codes(tmp_path: pathlib.Path, name: str) -> None:
    """The seventh outside review's item 4 end to end: `V34` for five patients and `428`, `250.01` or `V57` for the
    rest, nobody at the keyboard -- an unknown modifier, or a joined word, had made the whole column up (the review:
    zero codes; the head before it 19,900). The name is read in known words, a joined one written whole in them
    (`primary`, `diagnosis`): the common codes are written.

    MUTANT: a joined word never read in its pieces (`taxonomy._known_pieces` false) -- `primarydiagnosis` made up.
    """
    folder = tmp_path / name
    folder.mkdir()
    path = folder / "visits.csv"
    _patients_with(path, ["patient_no", name, "score"],
                   lambda patient: ["V34" if patient < 5 else ("428", "250.01", "V57")[patient % 3]])
    result = cli.run(["twin", f"{path}"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    out = folder / "visits-synthtwin"
    with open(out / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index(name)
    assert len([row for row in twin[1:] if row[at] in ("428", "250.01", "V57")]) > 2000


def test_a_joined_diagnosis_name_is_read_in_known_words_of_three_letters_or_a_diagnosis_s() -> None:
    """The seventh outside review's item 4, its reading: a joined word is read where it is written whole in the lists'
    words, each piece of three letters or more or a diagnosis's (`dx`) -- a joining word of two letters glues
    nothing (`ondx`), and a word of no list leaves a part unread (`devicedx`, `accountdiagnosis`).

    MUTANT: a piece of two letters read inside a word -- `ondx` named a diagnosis.
    """
    for name in ("primarydiagnosis", "preoperativedx", "postoperativediagnosis", "emergencydx", "admitdiagnosis"):
        assert taxonomy.names_a_diagnosis(name), name
    for name in ("ondx", "devicedx", "accountdiagnosis", "prepolicydx", "cardiacdx"):
        assert not taxonomy.names_a_diagnosis(name), name


def test_the_report_says_the_smallest_group_in_patients_where_it_counted_patients(tmp_path: pathlib.Path) -> None:
    """The seventh outside review's item 5: a diagnosis five patients hold on 100 rows was said held back as one of
    the labels "fewer than 11 rows share". Where the description names a person column, the report's made-up and
    record-written sentences count patients.

    MUTANT: the unit dropped from the record's sentence -- `rows` said where patients were counted.
    """
    from synthtwin import contract, rendering

    folder = tmp_path / "unit"
    folder.mkdir()
    path = folder / "visits.csv"
    _patients_with(path, ["patient_no", "dx", "score"],
                   lambda patient: ["V34" if patient < 5 else ("428", "250.01", "V57")[patient % 3]])
    result = cli.run(["profile", f"{path}", "--person", "patient_no"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), result.refusal
    loaded = contract.load_profile(str(folder / "visits-profile.json"))
    assert loaded.settings.person_columns
    column = [one for one in loaded.columns if one.name == "dx"][0]
    for record in (False, True):
        said = " ".join(rendering._made_up_lines(column, 11, record, "patients"))
        assert "fewer than 11 patients" in said and "fewer than 11 rows" not in said, said
    assert "fewer than 11 rows" in " ".join(rendering._made_up_lines(column, 11, True))


def test_enter_s_list_says_what_the_owner_s_word_is_taken_to_mean(tmp_path: pathlib.Path) -> None:
    """The seventh outside review's item 2, CARRIED as the owner's own word (his ruling Q2): a `ward_id` holding a
    city's wards is read as codes at Enter as a hospital's ward list is -- no name can tell them apart. The list says
    what the word is taken to mean, in a physician's words, and how to keep such a column hidden.
    """
    table, _patients = lane._wards(tmp_path / "wards", "ward_id", ["11", "12", "13", "14", "15"], rare="16")
    _result, said, _keyboard = flow._twin(table, {})
    # ...said under the column's own name since the owner's first trial of 12-10 (each column of the list on its
    # own), and the sentences read as words, cut into short lines.
    listed = said[said.find("LOOK LIKE ID NUMBERS"):]
    block = listed[listed.find("\n  ward_id\n"):][:600]
    assert "its name is read as: a hospital ward" in block, listed[:1200]
    assert "a city's or a county's wards, equipment or device numbers" in " ".join(listed.split())


# -- the eighth outside review (I40M), item 1 --------------------------------------------------------------------------


def _flag_with_a_rare_value(path: pathlib.Path, rare: str) -> None:
    """120 patients of 20 visits, `patient_no`; `images_available` is `Y` on every visit of five patients, ``rare`` on
    ONE visit each of five others -- five rows, under the floor of rows -- and `N` everywhere else; a score."""
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["patient_no", "images_available", "score"])
        for row in range(2400):
            patient, visit = row // 20, row % 20
            cell = "Y" if patient < 5 else (rare if patient < 10 and visit == 0 else "N")
            writer.writerow([f"P{patient}", cell, f"{row % 7}"])


@pytest.mark.parametrize("rare", ["U", "A1"])
def test_a_flag_is_judged_on_every_value_before_the_floor_holds_any_back(tmp_path: pathlib.Path, rare: str) -> None:
    """The eighth outside review's item 1: a `U` on one visit each of five patients -- five rows, so the floor of rows
    keeps it out of the published levels -- left the flag's levels unseen, the name held the column, and its 19,895 `N`
    were made up whole. A flag is judged on every value observed: `U` is a flag's answer, so the column stays a flag
    and its `N` are written; a serial (`A1`) on the same five rows is none, and the name keeps the column held.

    MUTANT: the flag judged on the published levels alone again (`taxonomy.flag_answers_only`'s reading not passed)
    -- the `U` case made up.
    """
    folder = tmp_path / rare
    folder.mkdir()
    path = folder / "visits.csv"
    _flag_with_a_rare_value(path, rare)
    result = cli.run(["twin", f"{path}", "--person", "patient_no"], screen=[])
    assert result.verdict in (results.NO_MISS, results.MISSED), (result.verdict, result.refusal)
    out = folder / "visits-synthtwin"
    role = lane._roles(json.loads((out / "visits-profile.json").read_text(encoding="utf-8")))["images_available"]
    with open(out / "visits-twin.csv", encoding="utf-8", newline="") as handle:
        twin = list(csv.reader(handle))
    at = twin[0].index("images_available")
    written = [row[at] for row in twin[1:]]
    if rare == "U":
        assert role != taxonomy.ROLE_IDENTIFIER and written.count("N") > 2000, (role, written.count("N"))
    else:
        assert role == taxonomy.ROLE_IDENTIFIER and "A1" not in written, role
    assert taxonomy.flag_answers_only(["Y", "N", "", "U", "NA"], frozenset({"NA"}))
    assert not taxonomy.flag_answers_only(["Y", "N", "A1"], frozenset())
    assert not taxonomy.flag_answers_only(["Y", "N", "U", "1", "+"], frozenset())
