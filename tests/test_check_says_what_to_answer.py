"""What `synthtwin check` says of the person's answers (lane CHECK, plans P4-D680 and P4-D681).

A column the person answered names nobody is read as names of things, and
the check asks for one more look at it: on the screen and in the report, by
its name and its counts, never a value. Where the check fails for a column
nobody answered about, or for one whose values read as persons' names
whatever was answered, another seed writes the same names, so the command
teaches the answer instead of a seed; so it does for remarks nobody spoke
of, which meet a real one again with every seed, and says to look first at
those that many share, for they stay. And it teaches no answer that would
free a column of remarks about persons, nor any where another check failed.

The tables are invented (`check_tables`); each case names what turns it red.
"""

from __future__ import annotations

import pathlib
import random
import typing

import check_tables as made
import pytest

from synthtwin import cli, twin_checks


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 400)


def _typed(folder: pathlib.Path, capsys: pytest.CaptureFixture[str], head: "list[str]", real: made.Rows, twin: made.Rows,
           answers: "dict[str, str] | None") -> "tuple[int, str, str]":
    """`synthtwin check` on a twin in the folder `synthtwin twin` writes it to: the exit status, the screen and the report."""
    table = made.write(folder / "table.csv", head, real)
    beside = folder / "table-synthtwin"
    beside.mkdir()
    made.write(beside / "table-twin.csv", head, twin)
    if answers is not None:
        made.answered(table, answers)
    code = cli.main(["check", table, "--person", "patient_no"], small_tables_refused=False)
    return code, capsys.readouterr().out, (beside / "table-twin-checks.txt").read_text(encoding="utf-8")


def _taught(screen: str) -> "list[str]":
    return [line.strip() for line in screen.splitlines() if line.strip().startswith("synthtwin ")]


def test_the_columns_of_names_of_things_are_named_once_more(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Medicines and routes answered `no`: PASS, and one line on the screen and in the report names both columns with counts and asks for one more look; no medicine and no route is printed. Red with `things_said` returning ''."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    code, screen, report = _typed(tmp_path, capsys, made.MEDICINES_HEAD, real, twin, made.ANSWERS["medicines"])
    assert code == 0, report
    looks = len({row[2] for row in real})
    said = [line for line in report.splitlines() if line.startswith("You answered that these columns name no person: ")]
    assert len(said) == 1 and said[0].endswith("Look once more before the twin leaves.")
    assert f"medicine ({looks} different value(s) look like a name)" in said[0] and "route (" in said[0]
    assert said[0] in screen
    for value in made.MEDICINES + made.ROUTES[:-1]:
        assert value not in screen and value not in report


def test_no_line_is_said_where_no_column_was_released(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Without an answer nothing was taken as a name of a thing, and nothing is said of it."""
    head = ["patient_no", "reading", "taken_at"]
    real, twin = ([[row[0], row[2], row[3]] for row in made.signs(seed, prefix)] for seed, prefix in ((1, "P"), (2, "T")))
    code, screen, report = _typed(tmp_path, capsys, head, real, twin, None)
    assert code == 0 and "You answered" not in screen + report


def test_a_column_nobody_answered_about_is_asked_about(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Medicines with no answer: FAIL by C4 as before, and the screen teaches the answer that names the two columns, with the warning not to type it where they may name a person; no other seed. Red with `outcome.unanswered` empty (another seed is taught)."""
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    real, twin = [row[:1] + row[2:] for row in real], [row[:1] + row[2:] for row in twin]
    code, screen, _report = _typed(tmp_path, capsys, made.MEDICINES_HEAD[:1] + made.MEDICINES_HEAD[2:], real, twin, None)
    assert code == 3 and "RESULT: FAIL (C4). Do not let this twin leave this computer." in screen
    assert "Another seed will not help here." in screen and "--seed" not in screen
    taught = _taught(screen)
    assert taught[-2].startswith("synthtwin twin ") and taught[-2].endswith("--code medicine --code route --replace")
    assert taught[-1].startswith("synthtwin check ")
    assert "If they may name a person, do not type that line" in screen


SMALL_WORDS = tuple("pain better after walk sleeps well wound dry clean left right arm leg eats little drain in place still warm moved today".split())


@pytest.mark.parametrize("held", ["remarks", "lines with a day"])
def test_free_words_nobody_spoke_of_are_taught_a_number_in_their_place(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str], held: str
) -> None:
    """Remarks of three to six small words, each nearly one patient's own, of which two samples hold a few alike; and lines many patients share beside others with a day in them (`Chest drain, left, placed 03/14/2031`). With no answer: FAIL by C4 with every seed, and the screen teaches `--code` and no other seed, and prints none of them; the same twin with a number in each one's place passes. Red with `outcome.remarked` empty (another seed is taught)."""
    tables: "list[made.Rows]" = []
    for seed, prefix in ((1, "P"), (2, "T")):
        rng = random.Random(seed)
        rows = [[row[0], row[2]] for row in made.signs(seed, prefix)]
        for row in rows:
            line = f"{rng.choice(('Chest drain', 'Feeding tube'))}, {rng.choice(('left', 'right'))}"
            if held == "remarks":
                line = " ".join(rng.choice(SMALL_WORDS) for _ in range(rng.randint(3, 6)))
            elif rng.random() < 0.1:
                line = f"{line}, placed {rng.randint(1, 12):02d}/{rng.randint(1, 28):02d}/{rng.randint(1990, 2031)}"
            row += [line]
        tables += [rows]
    real, twin = tables
    code, screen, _report = _typed(tmp_path, capsys, ["patient_no", "reading", "told"], real, twin, None)
    assert code == 3 and "RESULT: FAIL (C4). Do not let this twin leave this computer." in screen
    assert "Another seed will not help here." in screen and "--seed" not in screen
    assert "told hold(s) remarks or other free words, and nobody has said yet what they are." in screen
    assert "Those that more patients share stay as they are. If one of them may name a person, do not type that line" in screen
    taught = _taught(screen)
    assert taught[-2].startswith("synthtwin twin ") and taught[-2].endswith("--code told --replace")
    assert taught[-1].startswith("synthtwin check ") and not any(row[2] in screen for row in real)
    for at, row in enumerate(twin):
        row[2] = f"group-{at}"
    assert made.failed(made.checked(tmp_path, ["patient_no", "reading", "told"], real, twin, {"told": "code"})) == []


def test_a_column_of_persons_answered_no_is_said_to_be_one(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    """Surgeons' names answered `no`: FAIL by C4, and the screen says the values read as persons' and teaches `--identifier`. Red with `outcome.persons` empty."""
    rng = random.Random(12)
    staff = [" ".join(made.person_name(rng)) for _ in range(30)]
    real = [row + [rng.choice(staff)] for row in made.operations(1, "P")]
    twin = [row + [rng.choice(staff)] for row in made.operations(2, "T")]
    code, screen, report = _typed(tmp_path, capsys, made.OPERATIONS_HEAD + ["done_with"], real, twin,
                                  {**made.ANSWERS["operations"], "done_with": "no"})
    assert code == 3 and "Another seed will not help here." in screen
    assert "You answered that done_with name(s) no person, but the values read as persons' names or numbers" in screen
    assert "or each belongs to one patient alone, as a record number does" in screen
    assert _taught(screen)[-2].endswith("--identifier done_with --replace")
    for name in staff:
        assert name not in screen and name not in report


@pytest.mark.parametrize("why", ["remarks about persons", "a copied row as well"])
def test_no_answer_is_taught_that_would_free_a_person(
    tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str], why: str
) -> None:
    """A column of remarks that names relatives, unanswered; or a twin that copies rows besides: neither is a matter of an answer, and the usual words stand (another seed, then the check). Red with every failing column taught as unanswered."""
    rng = random.Random(5)
    real, twin = made.medicines(1, "P"), made.medicines(2, "T")
    head = made.MEDICINES_HEAD
    answers: "dict[str, str] | None" = {**made.ANSWERS["medicines"]}
    if why == "remarks about persons":
        texts = [" ".join(made.person_name(rng)) if rng.random() < 0.02 else rng.choice(made.MEDICINES) for _ in real]
        texts[3] = f"daughter {made.GIVEN[2]} {made.FAMILY[4]} was told"
        real = [row + [text] for row, text in zip(real, texts)]
        twin = [row + [texts[at % len(texts)]] for at, row in enumerate(twin)]
        head = head + ["remark"]
    else:
        answers = None
        for at in range(0, len(twin), 20):
            twin[at] = [twin[at][0], *real[at % len(real)][1:]]
    code, screen, _report = _typed(tmp_path, capsys, head, real, twin, answers)
    assert code == 3 and "Another seed will not help here." not in screen
    assert "--code" not in screen and "--identifier" not in screen
    assert _taught(screen)[-2].endswith("--replace --seed 2")


def test_a_text_about_a_person_among_numbers_is_named_by_its_column(tmp_path: pathlib.Path, capsys: pytest.CaptureFixture[str]) -> None:
    """A real note among the amounts, copied: FAIL by C4, and the screen and the report say in which column and what to do, never the text. Red with `outcome.noted` empty."""
    real, twin = made.infusions(1, 100000, "bcdaeiou"), made.infusions(2, 900000, "fghkaeio")
    real[17][3] = twin[33][3] = "bed 4 Smith"
    code, screen, report = _typed(tmp_path, capsys, made.INFUSIONS_HEAD, real, twin, None)
    assert code == 3 and "RESULT: FAIL (C4). Do not let this twin leave this computer." in screen
    for said in (screen, report):
        assert "Look at column(s) dose: " in said and "make the twin again with this version" in said
        assert "make the twin from that copy" in said and "bed 4" not in said and "Smith" not in said


def test_many_released_columns_are_named_in_full_in_the_report(tmp_path: pathlib.Path) -> None:
    """`things_said` names the first columns and says how many more there are; the report names every one."""
    outcome = twin_checks.Outcome((), 0, 0, 0, 0, "", (), 1, tuple((f"column {at}", at, at % 2) for at in range(1, 9)))
    few: typing.Callable[..., str] = twin_checks.things_said
    assert "column 3" in few(outcome, 3) and "column 4" not in few(outcome, 3) and " and 5 more. " in few(outcome, 3)
    assert "column 8 (8 different value(s) look like a name)" in few(outcome)
    assert "column 7 (7 different value(s) look like a name, 1 with a common given name)" in few(outcome)
