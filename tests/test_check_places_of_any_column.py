"""Gate file of plan P4-D760 (version 0.1.1): the last check looks for the real postal codes and coordinates of every column.

THE FAULT. The description publishes every label that eleven people or more share and the twin writes it whole, so a
short list of addresses or a home that several patients share came out as it stands: 19,866 of 21,000 cells of an invented
column of clinics held a real postal code, 4,945 of its remarks, and no line of the check said so. Coordinates alone in their
cells were refused already; sixteen real pairs among the words of a free text were not. Safe Harbor names the postal code
beyond three figures and the geocode whatever number of people live there.

WHAT IT HOLDS (each red without the condition it names; the breaks are written in the lane's report):
* one twin cell with a real postal code or a real pair of coordinates of its column refuses the twin, however many people
  share it, whatever was answered of the column and where nothing was; the line names the column and the cells and says the
  way out, and so does the command's last word;
* the form decides, never the number alone: behind a street, a state's two letters or its name, a word that says so, with its
  last four, or in a column named for a place; units, results, sums, lots and study numbers stay free;
* a word, a comma and five figures may be a town's (`Briarford, 93171`) or an operation's (`LIPID PANEL, 80061`): refused too, but
  said as no more than that, with both answers. The answer `code` frees them and nothing else; no other answer does. What
  shows a code in one text shows it of that text alone: one address among a hundred codes is still refused;
* a twin made from the description alone may meet one as often as chance does, and only where its report says so.
"""

from __future__ import annotations

import csv
import dataclasses
import json
import pathlib
import random
import time
import typing

import check_tables as made
import pytest

from synthtwin import asking, cli, taxonomy, twin_checks

PEOPLE = 300
VISITS = 5
STREETS = ("Meadow", "Orchard", "Willow", "Quarry", "Bramble", "Hollow", "Thistle", "Paddock")
TOWNS = ("Briarford", "Wrenwick", "Stonedale", "Holmhurst", "Kestmere", "Tamby")
HEAD = ["patient_key", "ward", "pulse", "told"]
SAID = "twin cells hold a real postal code or a real pair of coordinates of this column"
WAY_OUT = "Say that this column is one (--identifier), or take the column, or the codes in it, out of a copy of your table"
MAY_BE = "twin cells hold five figures of this column that may be a real postal code"
EITHER = "If they are such codes, say that this column holds codes (--code). If they are postal codes, say that it is an identifier (--identifier)"
Told = typing.Callable[[random.Random, int], str]


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


def _codes(seed: int, many: int) -> "list[str]":
    """Five-figure codes in areas that some postal code opens with."""
    draw = random.Random(seed)
    drawn = [f"{draw.randrange(10000, 50000)}" for _each in range(3 * many)]
    return sorted({code for code in drawn if code[:3] not in taxonomy.ZIP_AREAS_UNUSED and code[3:] != "00"})[:many]


REAL_CODES = _codes(1, 20)
NEW_CODES = [code for code in _codes(2, 900) if code not in REAL_CODES]
SITES = [f"{40 + at} {STREETS[at % 8]} Lane, {TOWNS[at % 6]} {code}" for at, code in enumerate(REAL_CODES)]


def _site(draw: random.Random, person: int) -> str:
    """Twenty addresses, each the label of fifteen people."""
    return SITES[person % len(SITES)]


def _made_up(draw: random.Random, person: int) -> str:
    return f"{draw.randrange(1, 9999)} {draw.choice(STREETS)} Lane, {draw.choice(TOWNS)} {draw.choice(NEW_CODES)}"


def _written(path: pathlib.Path, told: Told, seed: int, key: str, name: str) -> str:
    """A table of `PEOPLE` people, `VISITS` rows each, whose last column is ``told`` of the draw and the person."""
    draw = random.Random(seed)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow([*HEAD[:3], name])
        for person in range(PEOPLE):
            for _visit in range(VISITS):
                writer.writerow([f"{key}{person:05d}", draw.choice(("North", "South")), f"{draw.gauss(78, 9):.0f}", told(draw, person)])
    return f"{path}"


def _answered(table: str, name: str, answer: str) -> str:
    """The questions file of this very table with one answer, about the column ``name``."""
    path = pathlib.Path(made.answered(table, {name: "code" if answer == "keep" else answer}))
    if answer == "keep":
        path.write_text(path.read_text(encoding="utf-8").replace('"your_answer": "code"', '"your_answer": "keep"'), encoding="utf-8", newline="\n")
    return f"{path}"


def _described(folder: pathlib.Path, role: str) -> str:
    """A description beside the table that holds its last column in ``role``."""
    roles = {"patient_key": "identifier", "ward": "binary", "pulse": "count", "told": role}
    path = folder / "t-profile.json"
    path.write_text(json.dumps({"columns": [{"name": name, "role": roles[name]} for name in HEAD]}), encoding="utf-8", newline="\n")
    return f"{path}"


def _c4(folder: pathlib.Path, real: Told, twin: Told, name: str = "told", answer: str = "", about: str = SAID, **asked: typing.Any) -> "tuple[bool, str]":
    """Whether C4 passes a twin, and its line ``about`` the places of the last column; ``answer``: what the questions file says of it."""
    table = _written(folder / "t.csv", real, 1, "P", name)
    if answer:
        asked["questions"] = _answered(table, name, answer)
    outcome = twin_checks.run_checks(
        table, _written(folder / "t-twin.csv", twin, 2, "T", name), person="patient_key", small_tables_refused=False, **asked,
    )
    check = {each.code: each for each in outcome.checks}["C4"]
    said = " ".join(line for line in check.lines if about in line)
    assert (name in outcome.placed) == any(WAY_OUT in line for line in check.lines)
    assert (name in outcome.perhaps) == any(EITHER in line for line in check.lines)
    return check.passed, said


def test_an_address_that_fifteen_people_share_refuses_the_twin(tmp_path: pathlib.Path) -> None:
    """Twenty addresses, a short list: the twin writes them whole. Refused, with the column, the cells and the way out."""
    passed, said = _c4(tmp_path, _site, _site)
    assert not passed
    assert f"column told: {PEOPLE * VISITS} {SAID} ({len(REAL_CODES)} different ones). None is allowed, however many people share it" in said
    assert f"A place smaller than a state is an identifier (HIPAA's Safe Harbor). {WAY_OUT}" in said
    assert not any(code in said for code in REAL_CODES), "a line shows counts, never a place of the table"


def test_made_up_addresses_pass(tmp_path: pathlib.Path) -> None:
    passed, said = _c4(tmp_path, _site, _made_up)
    assert passed and not said


@pytest.mark.parametrize("asked", [{"not_identifiers": ("told",)}, {"identifiers": ("told",)}], ids=["answered no", "answered identifier"])
def test_no_answer_frees_a_place(tmp_path: pathlib.Path, asked: "dict[str, tuple[str, ...]]") -> None:
    """One cell in 1,500 keeps a real code behind made-up words: refused whatever was answered (an identifier's by plan P4-D759)."""
    left = [f"7 Quarry Lane, Tamby {REAL_CODES[0]}"]
    assert not _c4(tmp_path, _site, lambda draw, person: left.pop() if left else _made_up(draw, person), **asked)[0]
    assert _c4(tmp_path, _site, _made_up, **asked)[0]


@pytest.mark.parametrize("answered, role", [(True, ""), (False, "identifier"), (False, "free_text"), (False, "")], ids=["answered", "described", "described as words", "read so by the check"])
def test_a_key_is_judged_whole(tmp_path: pathlib.Path, answered: bool, role: str) -> None:
    """A scan's own number, `CT06123-4821`: a part of a made-up one is a real one's by chance, and no postal code of anybody."""
    def scan(draw: random.Random, person: int) -> str:
        return f"{draw.choice(('CT', 'MA', 'PA'))}{draw.randrange(1000, 19999):05d}-{draw.randrange(1000, 9999)}"

    asked: "dict[str, typing.Any]" = {"identifiers": ("told",)} if answered else {}
    passed, said = _c4(tmp_path, scan, scan, description=_described(tmp_path, role) if role else "", **asked)
    assert passed and not said


def test_a_released_column_of_keys_is_read_for_the_places_many_share(tmp_path: pathlib.Path) -> None:
    """Answered `no`, nearly every row its own key, and a code with its last four that thirty people share: the line on whole keys leaves out what many share, so its places are read."""
    def told(draw: random.Random, person: int) -> str:
        return f"{REAL_CODES[0]}-4009" if person % 10 == 0 else f"{draw.choice('BCDFG')}{draw.randrange(1000000, 9999999)}{draw.choice('KLMNP')}"

    passed, said = _c4(tmp_path, told, told, answer="no")
    assert not passed and f"told: {PEOPLE // 10 * VISITS} {SAID} (1 different ones)" in said


def test_remarks_are_read_for_the_places_many_share(tmp_path: pathlib.Path) -> None:
    """...and so does the line on remarks that nobody answered about; one of them is a code with its last four, alone in its cell."""
    words = ("slept", "walked", "ate", "called", "asked", "rested", "coughed", "smiled", "waited", "read", "sat", "spoke")

    def told(draw: random.Random, person: int) -> str:
        return f"{REAL_CODES[0]}-4009" if person % 20 == 0 else f"{draw.choice(words)} and {draw.choice(words)}, then {draw.choice(words)} until {draw.randrange(10, 9999)}."

    passed, said = _c4(tmp_path, told, told)
    assert not passed and f"told: {PEOPLE // 20 * VISITS} {SAID} (1 different ones)" in said


def test_a_pair_beside_words_in_a_column_of_keys(tmp_path: pathlib.Path) -> None:
    """Coordinates alone in their cells and answered an identifier: no words, so plan P4-D759 does not read them, and a real pair with a word before it is no equal cell."""
    left = [f"gate {POINTS[0]}"]

    def point(draw: random.Random, person: int) -> str:
        return POINTS[person % len(POINTS)].replace(" ", ",")

    def made_up(draw: random.Random, person: int) -> str:
        return left.pop() if left else f"{draw.randrange(10, 80)}.{draw.randrange(10000, 99999)},{draw.randrange(90, 170)}.{draw.randrange(10000, 99999)}"

    passed, said = _c4(tmp_path, point, made_up, identifiers=("told",))
    assert not passed and f"told: 1 {SAID}" in said
    assert _c4(tmp_path, point, made_up, identifiers=("told",))[0]


def test_a_pair_beside_a_code_in_a_column_of_few_words(tmp_path: pathlib.Path) -> None:
    """Two words, a pair and a postal code a cell, answered an identifier: plan P4-D759 looks for the code alone there, and the pair is looked for here, once."""
    left = [f"Newby {POINTS[0].replace(' ', ', ')}, ZIP {NEW_CODES[0]}"]

    def told(draw: random.Random, person: int) -> str:
        return f"{TOWNS[person % 6]} {POINTS[person % 20].replace(' ', ', ')}, ZIP {REAL_CODES[person % 20]}"

    def made_up(draw: random.Random, person: int) -> str:
        point = f"{draw.randrange(10, 80)}.{draw.randrange(10000, 99999)}, {draw.randrange(90, 170)}.{draw.randrange(10000, 99999)}"
        return left.pop() if left else f"{draw.choice(TOWNS)} {point}, ZIP {draw.choice(NEW_CODES)}"

    passed, said = _c4(tmp_path, told, made_up, identifiers=("told",))
    assert not passed and f"told: 1 {SAID} (1 different ones)" in said
    passed, said = _c4(tmp_path, told, made_up, identifiers=("told",))
    assert passed and not said
    assert f"told: {PEOPLE * VISITS} {SAID} ({len(POINTS)} different ones)" in _c4(tmp_path, told, told, identifiers=("told",))[1]

    def in_words(draw: random.Random, person: int) -> str:
        return f"gate of the {told(draw, person)}"

    passed, said = _c4(tmp_path, in_words, in_words, identifiers=("told",))
    assert not passed and not said, "in a column of words the line of plan P4-D759 says both"


POINTS = [f"17.{code} -55.{other}" for code, other in zip(REAL_CODES, REAL_CODES[::-1])]
ONE_CELL = {
    "behind a street": (lambda at: SITES[at], f"12 Mill Road {REAL_CODES[0]}"),
    "behind a town, its state and a comma": (lambda at: f"Oldford, MN 55{REAL_CODES[at][:3]}", f"Newby, MN 55{REAL_CODES[0][:3]}"),
    "behind a state's name": (lambda at: f"Oldford, Minnesota 55{REAL_CODES[at][:3]}", f"NEWBY MINNESOTA 55{REAL_CODES[0][:3]}"),
    "with its last four": (lambda at: f"called from Oldford {REAL_CODES[at]}-4009", f"seen in Newby {REAL_CODES[0]}-1207"),
    "behind a word that says so": (lambda at: f"lives in ZIP {REAL_CODES[at]}, alone", f"zip code: {REAL_CODES[0]}"),
    "a pair of coordinates": (lambda at: f"gate at {POINTS[at]}, ring twice", f"barn, {POINTS[0].replace(' ', ', ')}"),
}


@pytest.mark.parametrize("case", sorted(ONE_CELL))
def test_one_cell_is_enough(tmp_path: pathlib.Path, case: str) -> None:
    """The real one in other words, once in 1,500 cells of a column nobody answered about."""
    real, cell = ONE_CELL[case]
    left = [cell]
    passed, said = _c4(tmp_path, lambda draw, person: real(person % 20), lambda draw, person: left.pop() if left else "asleep")
    assert not passed and f"told: 1 {SAID} (1 different ones)" in said


@pytest.mark.parametrize("case", sorted(ONE_CELL))
def test_no_answer_frees_what_the_form_tells(tmp_path: pathlib.Path, case: str) -> None:
    """One person in a hundred has it, among codes of operations the person has answered `code` for: refused for that person's five cells a hundred."""
    real, _cell = ONE_CELL[case]

    def told(draw: random.Random, person: int) -> str:
        return real(person // 100) if person % 100 == 7 else OPERATIONS[person % len(OPERATIONS)]

    for answer in ("", "code"):
        passed, said = _c4(tmp_path, told, told, answer=answer)
        assert not passed and f"told: {PEOPLE // 100 * VISITS} {SAID} ({PEOPLE // 100} different ones)" in said


OPERATIONS = [f"{thing}, {how}, {code}" for thing, how, code in zip(("HERNIA REPAIR", "TENDON GRAFT", "LAMINECTOMY", "SKIN GRAFT") * 5, ("OPEN", "KNEE", "LUMBAR", "HAND", "PARTIAL") * 4, _codes(3, 60)[40:])]


def _town(draw: random.Random, person: int) -> str:
    return f"{TOWNS[person % 6]}, {REAL_CODES[person % 20]}"


def test_a_word_a_comma_and_five_figures_may_be_a_place(tmp_path: pathlib.Path) -> None:
    """`Briarford, 93171`: the numbers do not tell. Refused, said as what may be, and with both answers."""
    passed, said = _c4(tmp_path, _town, _town, about=MAY_BE)
    assert not passed and f"column told: {PEOPLE * VISITS} {MAY_BE} ({len(REAL_CODES)} different ones). None is allowed, however many people share it" in said
    assert "codes of operations, tests and medicines are written so, too" in said and EITHER in said
    assert not any(code in said for code in REAL_CODES), "a line shows counts, never a number of the table"
    assert _c4(tmp_path, _town, _town) == (False, ""), "and no line says that they are"


@pytest.mark.parametrize("answer, passes", [("keep", False), ("no", False), ("code", True)])
def test_the_answer_code_frees_what_may_be_a_place(tmp_path: pathlib.Path, answer: str, passes: bool) -> None:
    """The person says that a column holds codes: its numbers behind a word and a comma are codes then. No other answer says so, nor does the option typed with the check."""
    def told(draw: random.Random, person: int) -> str:
        return OPERATIONS[person % len(OPERATIONS)]

    passed, said = _c4(tmp_path, told, told, answer=answer, about=MAY_BE)
    assert passed == passes and (EITHER in said) != passes
    assert not _c4(tmp_path, told, told, about=MAY_BE, not_identifiers=("told",))[0]


def test_one_town_in_a_hundred_rows_of_codes_may_be_a_place(tmp_path: pathlib.Path) -> None:
    """Codes in brackets of their own are free, and free no other row: three people's `Briarford, 93171` refuse the twin until the person says that all are codes."""
    def told(draw: random.Random, person: int) -> str:
        return _town(draw, 0) if person % 100 == 7 else OPERATIONS[person % 20].replace(", ", " (").replace(" (", ", ", 1) + ")"

    assert told(random.Random(0), 0).endswith(")") and ", " in told(random.Random(0), 0)
    passed, said = _c4(tmp_path, told, told, about=MAY_BE)
    assert not passed and f"told: {PEOPLE // 100 * VISITS} {MAY_BE} (1 different ones)" in said
    assert _c4(tmp_path, told, told, answer="code", about=MAY_BE) == (True, "")


def test_a_column_with_both_is_told_one_way(tmp_path: pathlib.Path) -> None:
    """Addresses beside codes: the line on the codes says how many and leaves the way out to the line above, since `--code` would not help."""
    def told(draw: random.Random, person: int) -> str:
        return _site(draw, person) if person % 2 else OPERATIONS[person // 2 % 20]

    for about, others in ((SAID, WAY_OUT), (MAY_BE, "The line above says what to do.")):
        passed, said = _c4(tmp_path, told, told, about=about)
        assert not passed and f"told: {PEOPLE // 2 * VISITS} {about}" in said and others in said and EITHER not in said


def test_a_code_is_met_however_the_twin_writes_it(tmp_path: pathlib.Path) -> None:
    """A real postal code stays one behind a comma alone, a number that may be one stays so behind a street, and letters of another state make none."""
    code = REAL_CODES[0]
    for real, cell, about in ((_site, f"Newby, {code}", SAID), (_town, f"12 Mill Road, Newby {code}", MAY_BE)):
        left = [cell]
        passed, said = _c4(tmp_path, real, lambda draw, person: left.pop() if left else "asleep", about=about)
        assert not passed and f"told: 1 {about} (1 different ones)" in said
    assert _c4(tmp_path, _site, lambda draw, person: f"KIT, WY {code}")[0]


def test_postal_codes_alone_under_their_name(tmp_path: pathlib.Path) -> None:
    """Five figures alone under `home_zip`: compared whole by an older line of C4, which says no way out; this one does."""
    def alone(draw: random.Random, person: int) -> str:
        return REAL_CODES[person % 20]

    for answer in ("", "no", "code"):
        passed, said = _c4(tmp_path, alone, alone, "home_zip", answer=answer)
        assert not passed and f"home_zip: {PEOPLE * VISITS} {SAID}" in said and WAY_OUT in said


def test_a_column_named_for_a_place_needs_no_other_word(tmp_path: pathlib.Path) -> None:
    """`Oldford 93171` under `home_town`; the same words and numbers under another name may be a lot's."""
    def town(draw: random.Random, person: int) -> str:
        return f"{TOWNS[person % 6]} {REAL_CODES[person % 20]}"

    assert not _c4(tmp_path, town, town, "home_town", not_identifiers=("home_town",))[0]
    passed, said = _c4(tmp_path, town, town, "told", not_identifiers=("told",))
    assert passed and not said


FREE = {
    "units": "Heparin, 25000 units", "units behind letters that are a state's": "Heparin, SC 29510 units", "results": "WBC 12510, PLT 22540",
    "a code of a diagnosis": "Diabetes, ICD 25061", "by mouth": "Vitamin D3, 10015 IU PO", "a sum": "paid 12515.50, cash", "a sum with its mark": "paid, $12515",
    "a study": "Study 20231, visit 3", "a scan": "Chest, CT 10234", "a lot": "Plate, lot 94287", "a range": "PCR, 10000-50000 copies",
    "by volume": "neutrophils, 12510/mm3", "units a measure": "Oral drink, 25015 IU/ml", "a medicine's product code": "Heparin, 00093-7146", "a house": "12345 Meadow Lane", "a telephone": "daughter, tel 55512-0142",
    "an operation": "Hernia repair, inguinal (49505)", "a test": "Lipid panel, 80061", "a test in capitals": "LIPID PANEL, [80061]", "a code of an examination": "EXAM, OR 99213",
    "two results": "INR 1.2345, pCO2 40.1234", "two shares": "odds 0.1234, 0.5678", "a pressure": "120.5012/80.2571", "a list of results": "-125.1234, -120.5678, 45.5012",
}


def test_what_must_stay_free_stays_free(tmp_path: pathlib.Path) -> None:
    """A list of labels with a five-figure number or two results each, written whole in the twin: none is a place."""
    kept = [FREE[name] for name in sorted(FREE)]
    passed, said = _c4(tmp_path, lambda draw, person: kept[person % len(kept)], lambda draw, person: kept[person % len(kept)], not_identifiers=("told",))
    assert passed and not said


@pytest.mark.parametrize("name", sorted(FREE))
def test_a_number_that_is_no_place(name: str) -> None:
    assert twin_checks._places_held([FREE[name]], False) == (set(), set())


WRITTEN = {
    "4958 Meadow Lane, Oldford 93171": "93171", "4958 MEADOW LN. OLDFORD 93171": "93171", "12 N 3rd St, Apt 4, Old Newby 93171, seen": "93171",
    "4958 Meadow Lane 93171": "93171", "PO Box 123, Oldford 93171": "93171", "88 Highway 6 West, Oldford 93171": "93171", "OLDFORD MN 55801": "55801",
    "3rd St, Oldford 93171": "93171", "40 D Street, Oldford 93171": "93171", "Box 12, Oldford 93171": "93171", "RR 2 Box 40, Oldford 93171": "93171",
    "MN55801": "55801", "MN-55801": "55801", "Oldford, Mn 55801-1234": "55801", "Oldford mn 55801": "55801", "4958 MEADOW LANE OLDFORD ID 83702": "83702",
    "12 Mill Road, Oldford MS 93171": "93171", "4958 Meadow Lane, Apt 4, ID 83702": "83702", "Oldford ID 83702": "83702", "oldford or 97110": "97110", "3rd ward, Oldford, FL 33101": "33101",
    "APO AE 09012": "09012", "Oldford, Minnesota 55801": "55801", "OLDFORD NEW YORK 10012": "10012", "sent to MS 93171-4009": "93171",
    "Oldford, D.C. 20007": "20007", "12 Mill Rd., Oldford, N.J. 07087": "07087", "OLDFORD MN 55801. PATIENT CALLED": "55801", "12 mill road, oldford, mn 55801 day phone": "55801",
    "4958 Meadow Lane, Oldford\u00a093171": "93171", "Postal code 93171": "93171", "zip=93171": "93171", "4958 Meadow Lane\nOldford, MN 55801": "55801", "4958 Meadow Lane;Oldford;93171": "93171",
    "17.66123,-55.53210": "17.66123 55.53210", "POINT(-55.53210 17.66123)": "55.53210 17.66123", "lat=17.6612, lon=-55.5321": "17.6612 55.5321",
    "zip93171": "93171", "ZIP #93171": "93171", "Oldford 93171 (zip)": "93171", "post code is 93171": "93171", "MN 558014009": "55801", "Oldford, MN, USA 55801": "55801",
    "12 MILL ROAD^^OLDFORD^MN^55801^USA": "55801", "12 Mill Road,Oldford,MN,55801,1234": "55801", "POB 12 Oldford 93171": "93171", "Oldford MN.55801": "55801", "17.66123_-55.53210": "17.66123 55.53210",
    "17.66123\u00b0 N, 55.53210\u00b0 W": "17.66123 55.53210", "home 17.66123/-55.53210": "17.66123 55.53210", "N17.66123 W55.53210 today": "17.66123 55.53210",
}


@pytest.mark.parametrize("text", sorted(WRITTEN))
def test_the_writings_of_a_place(text: str) -> None:
    assert twin_checks._places_held([text], False) == ({hash(WRITTEN[text])}, set())


NONE = ("Study ID 83201", "ID 83201", "OR 25000", "MS 15000", "97140 OR 97110", "Knee or 97110", "12 Mill Road. Heparin 93171", "12 Mill Road, lot 93171", "12 Mill Road, B93171",
        "12 Mill Road, 193171", "12 Mill Road, 93171.5", "12 Mill Road, 93171B", "12 Mill Road, 93171/mm3", "12 Mill Road, 00000", "12 Mill Road, 99999",
        "neutrophils, 12510/mm3", "Heparin, 00093", "12 Mill Road, 93171 steps", "chart 12345-6789", "PLT 12345-6789", "93171",
        "3 WAY STOPCOCK 93171", "1 ST VISIT 93171", "64 SLICE CT 93171", "5000 UNITS SQ 93171", "3 D CT 93171", "KNEE RT 3 VIEWS 93171",
        "OMEPRAZOLE 20MG DR 93171", "HEPARIN 5000 UNIT/ML INJ SQ 93171", "TDAP 5 LF/0.5 ML SQ 93171", "0.5 PEN SQ 93171", "5TH TOE CT 93171", "2 DRAINS IN PLACE 93171", "2 CLIPS IN PLACE 93171",
        "WALKED 2 UP THE ROAD 93171", "WENT 2 UP A CIRCLE 93171",
        "METHOTREXATE 25 PEN SQ 00075", "METHOTREXATE 25 PEN SQ 00093-7146", "ENOXAPARIN 40 SYRINGE SQ 93171", "16 FR CATHETER CT 93171", "16 SILICONE 3 WAY 93171",
        "GLOVES, BOX 100 93171", "GLOVES BOX 100 93171", "Minnesota 93171", "Took 2 pills and then went out for a very long drive 93171",
        "12 Mill Road is where he was seen last week by the nurse 93171",
        "1.1719/1.1719", "17.66123 at 55.53210", "17.6612 and 200.5321", "17.661, -55.532", "0.1234, 0.5678", "1.66123, 0.00000, 55.53210", "120.5000, 80.2500", "17.6612, 200.5321",
        "95.1234, 100.1234", "17.6612, 17.6612",
        "12345-6", "Glucose 12345-6", "12 Mill Road, 93171-12", "12 Mill Road, 93171/12", "ID-83201", "ABDOMEN, US 76705", "931714009", "Oldford 931714009", "12 Mill Road, lot 931714009",
        "12 Mill Road, 9317140", "12 Mill Road, 0.93171", "12 Mill Road, 7-93171", "12 Mill Road, $93171", "12 Mill Road, #93171", "12 Mill Road, 93171%", "12 Mill Road, 93171+", "SEEN IN ZIP 4, WARD 93171")


@pytest.mark.parametrize("text", NONE)
def test_near_a_place_and_none(text: str) -> None:
    assert twin_checks._places_held([text], False) == (set(), set())


SURE_FORMS = {
    "a street": ("12 Mill Road, Oldford", "93171"), "a state's letters": ("Oldford, MN", "55801"), "a state's name": ("Oldford, Minnesota", "55801"), "the word itself": ("zip code of residence is", "93171"),
}
BEFORE_IT = (" ", "\t", "\n", "\u00a0", ", ", ",", "; ", ": ", "=", " - ", "-", "\u2013", "/", "_", "|", "~", "^", "^^", "*", " (", "[", ") ", ")", '"')
LAST_FOUR = ("", "-4009", "\u20134009", " 4009", "4009")
BEHIND_IT = ("", " ", ".", ", seen", ")", "|", "/home", "*", "-USA", ".Called", ",1234", "_home", "^USA", "\n")


@pytest.mark.parametrize("form", sorted(SURE_FORMS))
def test_a_sure_place_is_one_whatever_marks_stand_beside_it(form: str) -> None:
    """Each form that says a postal code by itself, with each mark before the code, each way to write its last four and each mark behind it."""
    line, code = SURE_FORMS[form]
    written = [line + before + code + last + behind for before in BEFORE_IT for last in LAST_FOUR for behind in BEHIND_IT]
    assert [text for text in written if twin_checks._places_held([text], False)[0] != {hash(code)}] == []


@pytest.mark.parametrize("word, may_be", [("lot", False), ("Study", False), ("Room", False), ("CPX", False), ("MS", False), ("Oldford", True)])
def test_no_mark_makes_a_place_of_another_number(word: str, may_be: bool) -> None:
    """The same marks around a number that another word stands before: none is sure, and a town's may be one only behind a mark that closes the town as a comma does, with nothing against the code's end."""
    for before in BEFORE_IT:
        for behind in BEHIND_IT:
            closes = before in ("\n", ", ", ",", "; ", "|") and behind in ("", " ", ".", ", seen", ")", "|", "*", "^USA", "\n")
            wanted = {hash("93171")} if may_be and closes else set()
            assert twin_checks._places_held([f"{word}{before}93171{behind}"], False) == (set(), wanted), (before, behind)


def test_every_postal_code_behind_the_word() -> None:
    """`zip codes 93171, 93205 and 93210` are three."""
    assert twin_checks._places_in("zip codes 93171, 93205 and 93210", False) == (["93171", "93205", "93210"], [])


STREETS_OR_NOT = {
    "METHOTREXATE 25 PEN SQ 93171": False, "Northside Clinic 12 Mill Ct 93171": False, "UNIT 4 PSYCH CT, 93171": False, "ROUTE 2 IV 93171": False, "BOX 12 GLOVES LARGE 93171": False,
    "METHOTREXATE 25 PEN SQ (93171)": False, "Northside Clinic 12 Mill Road 93171": True, "Northside Clinic, 12 Mill Ct 93171": True, "lives at 12 Mill Ct 93171": True, "Asleep. 12 Mill Ct 93171": True,
    "12b Mill Ct 93171": True, "12-14 Mill Ct 93171": True, "Route 2, Oldford 93171": True, "88 ROUTE 2 OLDFORD 93171": True, "Highway 2 Oldford 93171": True, "12 A St, Oldford 93171": True,
    "Northside Clinic 12 Mill Dr 93171-4009": True, "Northside Clinic 12 Mill Dr/93171-4009": True, "METHOTREXATE 25 PEN SQ 93171-4009": True,
}


@pytest.mark.parametrize("text", sorted(STREETS_OR_NOT))
def test_a_streets_word_that_is_a_word_of_medicine_too(text: str) -> None:
    """`SQ` is under the skin, `CT` a scan, `DR` a slow release: such a word closes a street's line for sure where the number opens the text or a part of it, or an address in a sentence, and may do so elsewhere. Refused both ways; only the second is freed by the answer `code`."""
    real = {hash("93171")}
    assert twin_checks._places_held([text], False) == ((real, set()) if STREETS_OR_NOT[text] else (set(), real))


@pytest.mark.parametrize("text, wanted", [
    ("93171", ["93171"]), ("93171 Oldford", ["93171"]), ("Oldford 93171", ["93171"]), ("12345 Meadow Lane", []), ("12345 Old Mill Road, Oldford 93171", ["93171"]),
    ("Oldford, ward 93171", []), ("Oldford, tel 93171", []), ("Oldford, item 93171", []), ("Oldford, MS 93171", ["93171"]), ("Oldford or 97110", ["97110"]),
    ("Oldford, CA 93171", ["93171"]), ("Oldford Texas 75185", ["75185"]),
    ("Oldford/93171", ["93171"]), ("Oldford B93171", []), ("931714009", []),
])
def test_in_a_column_named_for_a_place(text: str, wanted: "list[str]") -> None:
    """There a number alone is one, before its town or behind it; a house's number is none."""
    assert twin_checks._places_in(text, True) == (wanted, [])


ITS_OWN = {
    "LIPID PANEL, 81234": True, "lipid panel, 81234": True, "Lipid Panel, 81234": True, "PANEL, OLD BASIC 81234": True, "Briarford, 81234": True,
    "SEEN AT 10, NORTH COURT 81234": True, "GLOVES BOX 100, SMALL 81234": True,
    "Lipid panel, 81234": False, "Hernia repair, inguinal 81234": False, "LIPID PANEL, (81234)": False, "LIPID PANEL, [81234]": False, "PANEL, OLD BASIC - 81234": False,
    "LIPID PANEL, 00123": False, "LIPID PANEL, 81200": False, "PLT, 81234": False, "SEEN, UP 81234": False,
}


@pytest.mark.parametrize("text", sorted(ITS_OWN))
def test_what_shows_a_code_shows_it_of_that_text_alone(text: str) -> None:
    """A word written small behind a capital, brackets or a hyphen of the code's own, an area no postal code has, two noughts at the end, an abbreviation."""
    assert twin_checks._places_held([text], False) == (set(), {hash("81234")} if ITS_OWN[text] else set())
    others = [each.replace("81234", f"8{at}231") for at, each in enumerate(sorted(ITS_OWN)) if not ITS_OWN[each]]
    assert twin_checks._places_held([*others, "OLDFORD, 93171"], False) == (set(), {hash("93171")}), "nothing of the others frees a town"


@pytest.mark.parametrize("held, wanted", [
    ([f"{town}, {code}" for town, code in zip(TOWNS * 4, REAL_CODES)], 20),
    ([f"Ferritin, {count}" for count in (9800, 12510, 101000, 13240, 8700, 22570)], 0),
    ([f"Ferritin, {count}" for count in (9800, 12510, 8700, 13240)], 2),
    ([f"Ferritin, {count}" for count in (9800, 12510, 101000, 13240, 8700, 22570, 18730)], 4),
    ([f"Ferritin, {count}" for count in (12500, 13200, 22500, 18700)], 0),
    ([f"WBC, {count}" for count in (12510, 13240, 22570, 18750)], 0),
    ([f"Ferritin, {count}" for count in (9800, 12510, 101000, 870, 8800, 7700)] + [f"Oldford, {REAL_CODES[0]}"], 1),
], ids=["towns", "results", "too few to tell", "more of five figures", "results ending in noughts", "an abbreviation", "one town among results"])
def test_a_results_word_is_known_by_its_own_numbers(held: "list[str]", wanted: int) -> None:
    """`Ferritin, 12510` beside `Ferritin, 9800`: a word with at least three numbers of another length, and as many as of five figures, says what is measured. Of itself: a town stays a town."""
    sure, perhaps = twin_checks._places_held(held, False)
    assert not sure and len(perhaps) == wanted


STRANGE = ["PANEL, CA 82310", "MRI, MS 70551", "EXAM, OR 99213"]


@pytest.mark.parametrize("held, sure, perhaps", [
    (STRANGE, 0, 0), ([*STRANGE, "ECHO, CA 93306"], 0, 1), ([*STRANGE[:2], "ECHO, CA 93306"], 1, 0),
    ([*STRANGE, "OLDFORD, CA 93171", "NEWBY, OR 97110", "TAMBY, PA 19103"], 3, 0), ([*STRANGE, "OLDFORD, MN 55801"], 1, 0),
    (["KIT, MN 82310", "KIT, WI 70551", "KIT, KY 99213", "ECHO, CA 93306"], 1, 0), ([*STRANGE, "12 MILL ROAD, OLDFORD CA 93171"], 1, 0),
    ([*STRANGE, "OLDFORD CA 93171-4009"], 1, 0), (["EPIDURAL, IL (62323)"], 1, 0), ([*STRANGE, "EPIDURAL, IL (62323)"], 0, 1), ([*STRANGE, "OLDFORD, MN (55801)"], 1, 0),
    ([*STRANGE, "12 MILL ROAD, OLDFORD IL (62323)"], 1, 0), ([*STRANGE, "Northside Clinic 12 Mill Ct, CA 93171"], 1, 0),
    ([*STRANGE, "ECHO, CA 93306", "12 Mill Road, Newby 93205"], 1, 1), ([*STRANGE, "ECHO, CA 93306", "12 Mill Road, Newby 93205", "ZIP 93210"], 3, 0),
], ids=["no code of theirs", "one by chance", "too few to tell", "as many that are", "letters of no word", "no word's letters tell nothing", "behind a street", "with its last four",
        "in brackets of its own", "in brackets, one by chance", "in brackets behind letters of no word", "in brackets behind a street", "behind what may be a street",
        "beside another place", "beside as many places"])
def test_letters_that_are_a_word_of_medicine_too(held: "list[str]", sure: int, perhaps: int) -> None:
    """`CA` is calcium, `MS` a disease, `OR` an operating room: where they stand before three codes or more that none of those states has, and before more of them than of those it has, what follows one may be a postal code or not. Refused all the same; only said as it is, and freed by the answer `code`."""
    found = twin_checks._places_held(held, False)
    assert (len(found[0]), len(found[1])) == (sure, perhaps)


KEYS = ["CT45678-2031", "MA55123-2030", "MN12345-2030"]


@pytest.mark.parametrize("held, sure, perhaps", [
    (["CT06123"], 1, 0), (["MN55801"], 1, 0), (KEYS, 0, 0), ([*KEYS, "CT06123"], 0, 1), ([*KEYS, "MN55801"], 0, 1), ([*KEYS[:2], "CT06123"], 1, 0),
    ([*KEYS, "OLDFORD, CT 06123"], 1, 0), ([*STRANGE, "CT06123"], 1, 0), ([*KEYS, "MN55801", "MN55802", "MN55803"], 3, 0), ([*KEYS, "CT06123-2031"], 1, 0),
    ([*KEYS, "12 Mill Road Oldford CT06123"], 1, 0), ([*KEYS, "Northside Clinic 12 Mill Ct CT06123"], 1, 0), ([*KEYS, "CT06123", *SITES[:3]], 4, 0),
], ids=["alone", "letters of no word", "no code of theirs", "one by chance", "letters of no word, by chance", "too few to tell", "apart from the number", "letters apart tell nothing", "as many that are",
        "with its last four", "behind a street", "behind what may be a street", "beside as many places"])
def test_letters_against_a_number(held: "list[str]", sure: int, perhaps: int) -> None:
    """`CT06123` is a state and its postal code, or a scan's own number: where three or more stand so that are none of their states', the others may be either."""
    found = twin_checks._places_held(held, False)
    assert (len(found[0]), len(found[1])) == (sure, perhaps)


def test_a_key_in_a_column_compared_whole() -> None:
    """There only a text in words is read for its codes; a pair of coordinates in either."""
    assert twin_checks._places_held(["MN55801-2031", "93171-4009", "17.66123,-55.53210"], False, whole=True) == ({hash("17.66123 55.53210")}, set())
    assert twin_checks._places_held(["Oldford MN 55801-2031"], False, whole=True) == ({hash("55801")}, set())


PLANS = ["Health Plan of Texas 43547", "Medicaid Ohio 68024", "Health Plan of Florida (61101)"]


@pytest.mark.parametrize("held, sure, perhaps", [
    (PLANS, 0, 0), ([*PLANS, "Health Plan of Texas 75185"], 0, 1), ([*PLANS[:2], "Health Plan of Texas 75185"], 1, 0), ([*PLANS, "OLDFORD, MN 55801"], 1, 0),
    ([*PLANS, "Oldford Texas 75185", "Newby Ohio 43085", "Tamby New York 10012"], 3, 0), ([*STRANGE, "Health Plan of Texas 75185"], 1, 0), ([*PLANS, "12 Mill Road Oldford Texas 75185"], 1, 0),
    ([*PLANS, "Oldford Texas 75185-4009"], 1, 0), ([*PLANS, "Oldford, Texas 75185"], 1, 0), ([*PLANS, "St. Oldford, New York (10012)"], 1, 0), ([*PLANS, "Northside Clinic 12 Mill Ct Texas75185"], 1, 0),
    ([*PLANS, "BCBS, Texas 75185"], 0, 1), ([*PLANS, "Plan A12, Texas 75185"], 0, 1), ([*PLANS, "Texas 75185"], 0, 1), ([*PLANS, "Texas, 75185"], 0, 1), ([*PLANS, "Health Plan of Texas 75185", SITES[0]], 1, 1),
    ([*PLANS, "Health Plan of Texas 75185", *SITES[:2]], 3, 0), ([*[plan.replace(" (", " ").replace(")", "").replace(" 6", ", 6").replace(" 4", ", 4") for plan in PLANS], "Health Plan of New York 10012"], 0, 4),
    ([f"Health Plan of New {plan}" for plan in ("York, 43547", "Jersey, 62310", "Mexico, 43548", "York 10012")], 0, 4), (["Washington, 15301"], 0, 1),
    (["Health Plan of Texas-43547", "Medicaid Ohio/68024", "Health Plan of Florida #61101", "Health Plan of Texas-75185"], 0, 1),
], ids=["no code of theirs", "one by chance", "too few to tell", "a state's letters", "as many that are", "letters tell nothing of names", "behind a street", "with its last four",
        "behind a town and a comma", "a name of two words behind a town", "behind what may be a street", "behind an abbreviation", "behind a plan's number", "alone", "alone before a comma", "beside fewer places", "beside as many places",
        "behind a comma", "names of two words behind a comma", "a town called so", "a mark against the code"])
def test_a_states_name_in_an_insurers(held: "list[str]", sure: int, perhaps: int) -> None:
    """A state's name is read as its letters are: before three codes or more that are none of the state's, and more than those that are, it is an insurer's there."""
    found = twin_checks._places_held(held, False)
    assert (len(found[0]), len(found[1])) == (sure, perhaps)


MAKERS = ("00093", "00378", "00591", "16714", "68382", "65862", "31722", "43547", "55111", "57664", "60505")


@pytest.mark.parametrize("held, sure, perhaps", [
    ([f"{code}-4009" for code in REAL_CODES], 20, 0), ([f"{code}-4009 {town}" for town, code in zip(TOWNS * 4, REAL_CODES)], 20, 0),
    ([f"{code}-4009" for code in REAL_CODES[:5]] + ["00093-7146"], 5, 0), ([f"{code}-4009" for code in NEW_CODES[:198]] + ["00093-7146", "00378-0580"], 198, 0),
    ([f"{maker}-0580" for maker in MAKERS], 0, 8), ([f"Amoxicillin {maker}-7146" for maker in MAKERS] + [f"Oldford {code}-4009" for code in REAL_CODES[:2]], 0, 10),
    ([f"Amoxicillin {maker}-7146" for maker in MAKERS] + [f"12 Mill Road, Oldford {REAL_CODES[0]}-4009"], 1, 8),
    ([f"Amoxicillin {maker}-7146" for maker in MAKERS] + ["Northside Clinic 12 Mill Ct 93171-4009"], 1, 8),
    ([f"METHOTREXATE 25 PEN SQ {maker}-7146" for maker in MAKERS[:3]] + ["Amoxicillin 43547-0580"], 0, 1),
    ([f"HEPARIN 5000 UNIT/ML INJ SQ {maker}-7146" for maker in MAKERS[:3]] + ["Amoxicillin 43547-0580"], 0, 1),
    (["HEPARIN 5000 UNIT/ML INJ SQ 43547-7146"], 0, 0),
    ([f"{code}-4009" for code in REAL_CODES[:5]] + ["00093-7146", "00378-0580"] + [f"12 Mill Road, Oldford {code}" for code in NEW_CODES[:59]], 64, 0),
    ([f"{code}-4009" for code in REAL_CODES[:5]] + ["00093-7146", "00378-0580"] + [f"12 Mill Road, Oldford {code}" for code in NEW_CODES[:58]], 58, 5),
], ids=["alone", "before the town", "one that is none", "two among two hundred", "medicines", "towns among medicines", "behind a street among medicines", "behind what may be a street among medicines", "medicines behind their route", "medicines behind their strength and route", "behind a route alone",
        "two among two hundred places", "two among fewer places"])
def test_the_last_four_are_read_by_the_columns_own_numbers(held: "list[str]", sure: int, perhaps: int) -> None:
    """A medicine's product code is five figures, a hyphen and four, too, and its makers' numbers open with areas no postal code has: where two do or more, and one in thirty-three, the others may be either."""
    found = twin_checks._places_held(held, False)
    assert (len(found[0]), len(found[1])) == (sure, perhaps)


ONE_SIGN = {
    "a state's letters": ([*STRANGE, "ECHO, CA 93306"], ("OLDFORD CA 93171-4009", "12 MILL ROAD, OLDFORD CA (93171)", "Northside Clinic 12 Mill Ct CA93171")),
    "a state's name": ([*PLANS, "Health Plan of Texas 75185"], ("Oldford, Texas 75190", "OLDFORD TEXAS 75190-4009", "Northside Clinic 12 Mill Ct Texas 75190")),
    "a street's word": ([*STRANGE, "METHOTREXATE 25 PEN SQ 43547"], ("Northside Clinic 12 Mill Ct, CA 93171", "Northside Clinic 12 Mill Ct, Texas 75190", "Northside Clinic 12 Mill Ct 93171-4009")),
    "the last four": ([*STRANGE, *[f"Amoxicillin {maker}-7146" for maker in MAKERS]], ("OLDFORD, CA 93171-4009", "12 MILL ROAD 93171-4009", "Oldford, zip 93171-4009")),
}


@pytest.mark.parametrize("sign", sorted(ONE_SIGN))
def test_two_signs_of_an_address_are_freed_by_no_answer(tmp_path: pathlib.Path, sign: str) -> None:
    """One sign that medicine writes too says what may be a postal code, and the answer `code` frees it. With a second in the same text it is one: three people in three hundred refuse the twin whatever was answered."""
    listed, places = [*ONE_SIGN[sign][0], *STREETS], ONE_SIGN[sign][1]

    def codes(draw: random.Random, person: int) -> str:
        return listed[person % len(listed)]

    passed, said = _c4(tmp_path, codes, codes, about=MAY_BE)
    assert not passed and EITHER in said
    assert _c4(tmp_path, codes, codes, answer="code", about=MAY_BE) == (True, "")
    for place in places:
        def told(draw: random.Random, person: int) -> str:
            return place if person % 100 == 7 else codes(draw, person)

        passed, said = _c4(tmp_path, told, told, answer="code")
        assert not passed and f"told: {PEOPLE // 100 * VISITS} {SAID} (1 different ones)" in said, place


def test_a_list_of_medicines_is_freed_by_the_answer_code(tmp_path: pathlib.Path) -> None:
    def given(draw: random.Random, person: int) -> str:
        return f"Amoxicillin {MAKERS[person % 11]}-{7146 + person % 3}"

    assert EITHER in _c4(tmp_path, given, given, answer="keep", about=MAY_BE)[1]
    assert _c4(tmp_path, given, given, answer="code", about=MAY_BE) == (True, "")


def test_a_short_list_of_codes_with_their_last_four_refuses_the_twin(tmp_path: pathlib.Path) -> None:
    """Twenty postal codes with their last four, alone in the cells of a column whose name says nothing; under a name that says another code they are its own."""
    def whole(draw: random.Random, person: int) -> str:
        return f"{REAL_CODES[person % 20]}-{4000 + person % 20}"

    passed, said = _c4(tmp_path, whole, whole, not_identifiers=("told",))
    assert not passed and f": {PEOPLE * VISITS} {SAID} ({len(REAL_CODES)} different ones)" in said
    passed, said = _c4(tmp_path, whole, whole, "product_ndc", not_identifiers=("product_ndc",))
    assert passed and not said


def test_a_few_places_typed_among_numbers(tmp_path: pathlib.Path) -> None:
    """A column of results in which one person in twenty has an address typed: read as any other."""
    def typed(draw: random.Random, person: int) -> str:
        return SITES[0] if person % 20 == 0 else f"{draw.randrange(100, 999)}"

    passed, said = _c4(tmp_path, typed, typed)
    assert not passed and f"{PEOPLE // 20 * VISITS} {SAID} (1 different ones)" in said


def _reported(folder: pathlib.Path, drawn: str) -> None:
    text = f"THIS TWIN WAS DRAWN FROM THE INSIDE RECORD, ALREADY IN THIS FOLDER.\nThese {len(drawn.split(', '))} column(s) were drawn from it: {drawn}.\nThe rest was made from the description.\n"
    (folder / "t-twin-report.txt").write_text(text, encoding="utf-8", newline="\n")


def test_a_twin_of_the_description_alone_may_meet_what_chance_makes(tmp_path: pathlib.Path) -> None:
    """Codes of a small region, one in three of them real, drawn at random: allowed where the report says the column was made so."""
    def own(draw: random.Random, person: int) -> str:
        return f"{draw.randrange(1, 9999)} {draw.choice(STREETS)} Lane, {draw.choice(TOWNS)} {draw.randrange(30000, 34000)}"

    _reported(tmp_path, "ward, pulse")
    passed, said = _c4(tmp_path, own, own)
    assert passed and "made from the description alone" in said
    passed, said = _c4(tmp_path, *[lambda draw, person: own(draw, person).replace(" Lane", "")] * 2, about=MAY_BE)
    assert passed and "made from the description alone" in said, "so may a number that may be one"
    _reported(tmp_path, "ward, told, pulse")
    assert not _c4(tmp_path, own, own)[0], "a column drawn from the record holds none"
    (tmp_path / "t-twin-report.txt").unlink()
    assert not _c4(tmp_path, own, own)[0], "no report says how the column was made"
    beside = tmp_path / "t-twin-report.txt"
    drawn = "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD, which stays on this computer.\n"
    for cut in ("", "\n", drawn, f"{drawn}These 3 column(s) were drawn from it: ward,", "=====\n", "Some other page.\nOf two lines.\n"):
        beside.write_text(cut, encoding="utf-8", newline="\n")
        assert not _c4(tmp_path, own, own)[0], f"a report cut short says nothing (plan P4-D767): {cut!r}"
    beside.write_text(f"=====\n{twin_checks.REPORT_TITLE}\n=====\n", encoding="utf-8", newline="\n")
    assert _c4(tmp_path, own, own)[0], "the page of a twin made from the description alone"
    _reported(tmp_path, "ward, pulse")
    assert not _c4(tmp_path, _site, _site)[0], "copied addresses are not chance"


def test_a_few_places_in_many_cells_are_not_chance(tmp_path: pathlib.Path) -> None:
    """Twenty-five shared codes among a region's: no more different ones than chance makes, but each stands in twenty cells."""
    shared = [f"{each}" for each in range(30011, 34000, 160)]

    def own(draw: random.Random, person: int) -> str:
        return f"{draw.randrange(1, 9999)} {draw.choice(STREETS)} Lane, {draw.choice(TOWNS)} {draw.randrange(30000, 34000)}"

    def real(draw: random.Random, person: int) -> str:
        return f"{40 + person % 25} Mill Road, Tamby {shared[person % 25]}" if person % 2 else own(draw, person)

    def twin(draw: random.Random, person: int) -> str:
        return real(draw, 2 * draw.randrange(PEOPLE) + 1) if draw.randrange(3) == 0 else own(draw, person)

    _reported(tmp_path, "ward, pulse")
    passed, said = _c4(tmp_path, real, twin)
    different, allowed = (int(said.partition(before)[2].split()[0].strip(",;")) for before in (f"{SAID} (", "allowed up to "))
    assert not passed and WAY_OUT in said and different <= allowed, "the number of different ones alone lets it pass"
    assert _c4(tmp_path, real, own)[0]


def test_the_command_teaches_the_answer_and_no_other_seed(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    beside = tmp_path / "table-synthtwin"
    beside.mkdir()
    table = _written(tmp_path / "table.csv", _site, 1, "P", "site_line")
    _written(beside / "table-twin.csv", _site, 2, "T", "site_line")
    code = cli.main(["check", table, "--person", "patient_key"], small_tables_refused=False)
    screen = capsys.readouterr().out
    assert code == 3 and "RESULT: FAIL (C4). Do not let this twin leave this computer." in screen
    assert "Another seed will not help here." in screen and "--seed" not in screen
    assert "In site_line the twin holds real postal codes or real coordinates" in screen
    taught = [line.strip() for line in screen.splitlines() if line.strip().startswith("synthtwin ")]
    assert taught[-2].startswith("synthtwin twin ") and taught[-2].endswith("--identifier site_line --replace")
    assert taught[-1].startswith("synthtwin check ") and not any(code in screen for code in REAL_CODES)
    assert "beside every 'your_answer'" not in screen, "no answer stands in the way"


def _kept(name: str, answer: str, offered: "tuple[str, ...]") -> "dict[str, object]":
    """One answer of an earlier run, as the questions file keeps it."""
    return {
        "answers_you_can_give": [{"answer": word, "means": word, "then_the_description_publishes": word} for word in offered],
        "column": name, "read_as_now": answer, "what_synthtwin_saw": "You gave this answer in an earlier run; it is kept here.", "your_answer": answer,
    }


KIND = ("keep", "code", "identifier", "measurement")


@pytest.mark.parametrize("answer, offered, first", [("keep", KIND, True), ("code", KIND, True), ("no", ("no", "yes"), False), ("identifier", KIND, False)])
def test_the_taught_line_is_not_refused_for_an_earlier_answer(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str], answer: str, offered: "tuple[str, ...]", first: bool
) -> None:
    """An option is refused against a kept answer of the same question: the screen says which answer to change first."""
    beside = tmp_path / "table-synthtwin"
    beside.mkdir()
    table = _written(tmp_path / "table.csv", _site, 1, "P", "site_line")
    _written(beside / "table-twin.csv", _site, 2, "T", "site_line")
    questions = beside / "table-questions.json"
    questions.write_text(json.dumps({"table": "table.csv", "answered_before": [_kept("site_line", answer, offered)]}), encoding="utf-8", newline="\n")
    assert cli.main(["check", table, "--person", "patient_key"], small_tables_refused=False) == 3
    screen = capsys.readouterr().out
    assert ("write identifier beside every 'your_answer' for site_line" in screen) == first
    typed = (("site_line", asking.ANSWER_IDENTIFIER),)
    assert bool(asking.typed_against_answered(json.loads(questions.read_text(encoding="utf-8")), typed)) == first
    questions.write_text(json.dumps({"table": "table.csv", "answered_before": [_kept("site_line", "identifier", offered)]}), encoding="utf-8", newline="\n")
    assert not asking.typed_against_answered(json.loads(questions.read_text(encoding="utf-8")), typed), "changed as told, the line is taken"
    assert "--identifier site_line --replace" in screen


@pytest.mark.parametrize("answer, offered, first", [("", (), False), ("keep", KIND, True), ("no", ("no", "yes"), False)])
def test_both_answers_are_taught_for_what_may_be_a_place(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, answer: str, offered: "tuple[str, ...]", first: bool
) -> None:
    """The person knows what the numbers are: a line if they are codes, another if they are postal codes, each with the answer to change before it; a program that takes the next step alone gets the one that lets no place out."""
    kept: "list[tuple[str, ...]]" = []
    monkeypatch.setattr(cli, "_next", lambda purpose, *words, said=cli._next: (kept.append(words), said(purpose, *words))[1])
    beside = tmp_path / "table-synthtwin"
    beside.mkdir()
    table = _written(tmp_path / "table.csv", _town, 1, "P", "site_line")
    _written(beside / "table-twin.csv", _town, 2, "T", "site_line")
    questions = beside / "table-questions.json"
    if answer:
        questions.write_text(json.dumps({"table": "table.csv", "answered_before": [_kept("site_line", answer, offered)]}), encoding="utf-8", newline="\n")
    assert cli.main(["check", table, "--person", "patient_key"], small_tables_refused=False) == 3
    screen = capsys.readouterr().out
    assert "In site_line the twin holds numbers of five figures that may be real postal codes." in screen and "holds real postal codes" not in screen
    taught = [line.strip().partition(" --")[2] for line in screen.splitlines() if line.strip().startswith("synthtwin twin ")]
    assert taught == ["code site_line --replace", "identifier site_line --replace"] and " ".join(kept[-1]).endswith("--identifier site_line --replace")
    assert "If these numbers are such codes, say so" in screen and "If they are postal codes, they identify people" in screen and "--seed" not in screen
    for word in (asking.ANSWER_CODE, asking.ANSWER_IDENTIFIER):
        assert (f"(Before it, write {word} beside every 'your_answer' for site_line in" in screen) == first
        if answer:
            assert bool(asking.typed_against_answered(json.loads(questions.read_text(encoding="utf-8")), (("site_line", word),))) == first
    made.answered(table, {"site_line": "code"})
    assert cli.main(["check", table, "--person", "patient_key"], small_tables_refused=False) == 0, "answered so, the twin passes"
    assert "may be real postal codes" not in capsys.readouterr().out


@pytest.mark.parametrize("answer", ["code", "keep", ""])
def test_a_list_answered_code_that_still_refuses_is_told_what_helps(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str], answer: str) -> None:
    """Insurers by their state, `Medicaid, Texas 75185`, are written as a town with its code is. Answered `code` already, no answer lets them out: the screen says so, and what to do with the numbers, and not that they are postal codes."""
    def insurer(draw: random.Random, person: int) -> str:
        return f"{('Medicaid', 'Summit Health', 'Union Fund')[person % 3]}, Texas {75185 + person % 30}"

    beside = tmp_path / "table-synthtwin"
    beside.mkdir()
    table = _written(tmp_path / "table.csv", insurer, 1, "P", "payer")
    _written(beside / "table-twin.csv", insurer, 2, "T", "payer")
    if answer:
        _answered(table, "payer", answer)
    assert cli.main(["check", table, "--person", "patient_key"], small_tables_refused=False) == 3
    screen = capsys.readouterr().out
    helped = (
        "You answered that payer holds codes, but some of its numbers are written in the twin as an address writes a place: five figures behind a street or a state, or with four more behind them, "
        "or a pair of coordinates. No answer lets those leave as they are. If they are codes, take them out of that column in a copy of your table, or give them a column of their own there, and make the twin again from that copy."
    )
    assert (helped in screen) == (answer == "code") and ("In payer the twin holds real postal codes" in screen) == (answer != "code")
    assert "Medicaid" not in screen and not any(f"{75185 + at}" in screen for at in range(30)), "no cell of the table"
    taught = [line.strip().partition(" --")[2] for line in screen.splitlines() if line.strip().startswith("synthtwin twin ")]
    assert taught == ["identifier payer --replace"], "the one line that is no circle"


def test_each_column_is_told_one_way(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch) -> None:
    """A column with a place, or with what may be one, is spoken of once, whatever else it holds: `--code` in a line on its remarks would free its numbers before the person has read of them."""
    run = twin_checks.run_checks

    def told(*words: typing.Any, **asked: typing.Any) -> twin_checks.Outcome:
        return dataclasses.replace(
            run(*words, **asked), persons=("done_with", "site_line"), placed=("site_line", "notes"), perhaps=("given", "kits", "tests"),
            remarked=("notes", "wishes", "kits"), unanswered=("notes", "given", "tried"),
        )

    monkeypatch.setattr(twin_checks, "run_checks", told)
    beside = tmp_path / "table-synthtwin"
    beside.mkdir()
    table = _written(tmp_path / "table.csv", _site, 1, "P", "site_line")
    _written(beside / "table-twin.csv", _site, 2, "T", "site_line")
    assert cli.main(["check", table, "--person", "patient_key"], small_tables_refused=False) == 3
    screen = capsys.readouterr().out
    taught = [line.strip().partition(" --")[2] for line in screen.splitlines() if line.strip().startswith("synthtwin twin ")]
    certain = "code wishes --identifier done_with --identifier site_line --identifier notes"
    assert taught == [
        "code wishes --replace", "code wishes --code tried --replace", f"{certain} --replace", f"{certain} --code given --code kits --code tests --replace",
        f"{certain} --identifier given --identifier kits --identifier tests --replace",
    ]
    assert "You answered that done_with, site_line name(s) no person" in screen and "In site_line, notes the twin holds real postal codes" in screen
    assert "the words that more than ten patients share in given, kits stay as they are" in screen and "type neither" in screen


def test_every_area_in_use_is_some_states_and_every_state_has_one() -> None:
    held = {f"{area:03d}" for state in twin_checks._AREAS_OF_A_STATE for first, last in twin_checks._AREAS_OF_A_STATE[state] for area in range(first, last + 1)}
    assert frozenset(twin_checks._AREAS_OF_A_STATE) == taxonomy.STATE_CODES | {"AA", "AE", "AP"}, "...and the forces' mail abroad"
    assert set(twin_checks._STATES_BY_NAME.values()) == taxonomy.STATE_CODES - {"AS", "GU", "MP", "VI"}
    assert twin_checks._STATES_THAT_ARE_WORDS < twin_checks._STATES_IN_MEDICINE < frozenset(twin_checks._AREAS_OF_A_STATE)
    assert {f"{area:03d}" for area in range(1000)} - taxonomy.ZIP_AREAS_UNUSED <= held


def test_a_description_beside_the_table_changes_nothing(tmp_path: pathlib.Path) -> None:
    assert not _c4(tmp_path, _site, _site, description=_described(tmp_path, "categorical"))[0]


def test_the_words_behind_one_code_are_gathered_in_step_with_them() -> None:
    """One postal code behind 40,000 different words: a copy of all the words met so far for each new one took 13 seconds, and four times
    as long for twice the rows (plan P4-D770). MUTANT: `codes[code] | {word}` kept anew."""
    letters = "abcdefghijklmnopqrstuvwxyz"
    words = ["".join(letters[(at // 26 ** place) % 26] for place in range(4)) + "ville" for at in range(40_000)]
    began = time.process_time()
    twin_checks._places_held([f"{word}, 93171" for word in words[:10_000]], False)
    small = time.process_time() - began
    began = time.process_time()
    sure, perhaps = twin_checks._places_held([f"{word}, 93171" for word in words], False)
    large = time.process_time() - began
    assert not sure and perhaps == {hash("93171")}
    assert large < 9 * max(small, 0.05)
