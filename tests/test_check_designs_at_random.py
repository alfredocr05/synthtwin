"""Three rules of the last check held on designs drawn at random (lane CHECK, plan P4-D748 and P4-D749).

An outside reader of 0.1.1 found, for each of three rules, one invented table
on which a copied patient passed. One more example mended would leave the next
one: so each rule is run here on designs drawn by a seed -- columns, sizes,
steps, shares, how many patients hold what is copied, and onto how many of the
twin's people it is -- and two things are asked of every design. A twin that
copies nobody, a second sample of the same invented people, passes; and the
same twin with real patients' values put in is refused.
"""

from __future__ import annotations

import datetime
import pathlib
import random
import typing

import check_tables as made
import pytest

from synthtwin import twin_checks


class Design(typing.NamedTuple):
    """An invented table, a twin that copies nobody, the twin with real values in it (and the table that held them), and the answers."""

    head: "list[str]"
    real: made.Rows
    twin: made.Rows
    copied: made.Rows
    answers: "dict[str, str]"
    said: str


@pytest.fixture(autouse=True)
def few_rows_sought(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(twin_checks, "QUERY_ROWS", 200)


def _judged(folder: pathlib.Path, design: Design, code: str) -> None:
    """The twin that copies nobody passes; the one with real values in it is refused by the check named."""
    good = made.checked(folder, design.head, design.real, design.twin, design.answers)
    assert made.failed(good) == [], (design.said, made.lines_of(good, made.failed(good)[0]))
    bad = made.checked(folder, design.head, design.real, design.copied, design.answers)
    assert code in made.failed(bad), (design.said, made.lines_of(bad, code))


# -- a number that one to ten people have among the numbers of beds, visits or sites --


def rare_number(seed: int) -> Design:
    """Beds, sites or visits of four to six figures (longer ones are record numbers whatever was answered), in one to four runs, each shared by many; one other number as long as they are, that one to ten patients have, and one to three cells of the twin."""
    rng = random.Random(seed)
    ahead = rng.choice(("", "", "", "B", "W-"))
    figures = rng.randint(4, 5 if ahead else 6)
    runs = [(rng.randrange(10 ** (figures - 1), 10 ** figures - 100), rng.randint(3, 15)) for _ in range(rng.randint(1, 4))]
    beds = [start + at for start, size in runs for at in range(size)]
    rare = next(number for number in iter(lambda: rng.randrange(10 ** (figures - 1), 10 ** figures), 0)
                if all(not start - 1 <= number <= start + size for start, size in runs))
    holders = rng.randint(1, 10)
    cells = rng.randint(1, 3)
    visits = rng.choice((1, 1, 4))
    name = rng.choice(("bed_id", "site_id", "visit_no"))
    people = 1600 // visits

    def rows_of(first: int) -> made.Rows:
        return [[f"{first + 7 * person}", f"{ahead}{rng.choice(beds)}", f"{rng.gauss(78, 11):.1f}", rng.choice(("left", "right"))]
                for person in range(people) for _visit in range(rng.randint(1, 2 * visits - 1))]

    real, twin = rows_of(100001), rows_of(900001)
    seen = sorted({row[0] for row in real})
    for person in rng.sample(seen, holders):
        next(row for row in real if row[0] == person)[1] = f"{ahead}{rare}"
    copied = [list(row) for row in twin]
    for at in rng.sample(range(len(copied)), cells):
        copied[at][1] = f"{ahead}{rare}"
    return Design(["patient_no", name, "pulse", "side"], real, twin, copied, {name: rng.choice(("code", "measurement")), "patient_no": "identifier"},
                  f"design {seed}: {name} of {figures} figures, {len(beds)} shared in {len(runs)} runs, one more of {holders} patients in {cells} cells")


@pytest.mark.parametrize("seed", range(14))
def test_a_number_of_one_to_ten_people_among_shared_ones_is_refused(tmp_path: pathlib.Path, seed: int) -> None:
    """Red with only a number of ONE patient held for somebody's: 54321 on two patients among the beds 40001 to 40003."""
    _judged(tmp_path, rare_number(seed), "C4")


# -- one real patient's whole dates, among the planned visits of the others --


def one_course(seed: int) -> Design:
    """Visits planned at steps of days or weeks -- one routine or two, now and then a visit missed -- in one to three columns of dates that belong to a row together; beside the routines a few patients each of a course of their own: the routine's steps in another order, or the days of one column paired in another way with those of the next. Copied is the whole of one of these patients' dates; of all four where visits are missed, for one course that a single patient has is then met by chance."""
    rng = random.Random(seed)
    people = rng.choice((200, 350, 500))
    visits = rng.randint(6, 16)
    columns = rng.randint(1, 3)
    span = rng.choice((200, 700, 1500))
    missed = rng.choice((0.0, 0.0, 0.1)) if span > 200 else 0.0
    routines = [[rng.choice(((1, 7), (7, 14), (2, 7), (7, 28)))[turn * 2 // visits] for turn in range(visits - 1)] for _ in range(rng.randint(1, 2))]
    lags = [0, *(rng.randint(1, 20) for _ in range(columns - 1))]
    paired = columns > 1 and rng.random() < 0.5
    monday = datetime.date(2031, 1, 6)

    def days_of(steps: "list[int]", drawn: random.Random, own: bool) -> "list[tuple[int, ...]]":
        days = [sum(steps[:turn]) for turn in range(visits) if turn == 0 or own or drawn.random() >= missed]
        behind = [list(days) for _ in lags]
        for later in behind[1:] if own and paired else []:
            drawn.shuffle(later)
        return [tuple(behind[at][turn] + lags[at] for at in range(columns)) for turn in range(len(days))]

    def table(first: int, drawn: random.Random, odd: int) -> "tuple[made.Rows, list[str]]":
        rows: made.Rows = []
        own: "list[str]" = []
        taken = [list(steps) for steps in routines]
        for person in range(people):
            steps = list(drawn.choice(routines))
            alone = person >= people - odd
            if alone and not paired:
                while steps in taken:
                    drawn.shuffle(steps)
                taken += [steps]
            begun = drawn.randrange(span) // 7 * 7 + drawn.randrange(5)
            own += [f"{first + person}"] if alone else []
            for days in days_of(steps, drawn, alone):
                rows += [[f"{first + person}", *((monday + datetime.timedelta(days=begun + day)).isoformat() for day in days), f"{drawn.gauss(81, 13):.6f}"]]
        return rows, own

    odd = 4 if missed else rng.randint(1, 4)
    real, own = table(100000, rng, odd)
    twin, _own = table(900000, rng, odd)
    dates: "dict[str, list[list[str]]]" = {}
    for row in real:
        dates.setdefault(row[0], []).append(row[1:-1])
    copies = odd if missed else 1
    onto = {f"{900000 + 7 * at + 1}": dates[person] for at, person in enumerate(own[:copies])}
    copied = [row for row in twin if row[0] not in onto]
    copied += [[person, *days, f"{rng.gauss(81, 13):.6f}"] for person in onto for days in onto[person]]
    head = ["patient_no", *(f"seen_{at + 1}_on" for at in range(columns)), "weight"]
    return Design(head, real, twin, copied, {"patient_no": "identifier"},
                  f"design {seed}: {people} patients, {visits} visits in {columns} columns, {len(routines)} routines, {missed} missed, begun in {span} days, "
                  f"{odd} of a course of their own ({'other pairs' if paired else 'other order'}), {copies} copied")


@pytest.mark.parametrize("seed", range(14))
def test_the_whole_dates_of_a_patient_of_a_course_of_their_own_are_refused(tmp_path: pathlib.Path, seed: int) -> None:
    """Red with a course judged by how common its steps are, one by one, and with each date taken by itself."""
    _judged(tmp_path, one_course(seed), "C3")




# -- a real person's rare combination of facts, copied onto a few or onto most of the twin's people --


def rare_facts(seed: int) -> Design:
    """Ages in months, a stage that follows from the age, a gender and up to three labels more; one row a person or a few. In two designs of three the twin is a second sample, in one of three it writes the stage without the age. Copied is the combination of one to ten real people that nobody else has, on 70 of the twin's people to four in five; or those of many people who are each alone with theirs, each on one to five, from one in ten of the twin's people (one in seven where the twin mixes)."""
    rng = random.Random(seed)
    people = rng.choice((1500, 2000, 3000))
    visits = rng.choice((1, 1, 2))
    months = rng.randint(18, 72)
    stages = rng.randint(2, 5)
    more = [rng.randint(2, 6) for _ in range(rng.randint(0, 3))]
    freely = rng.random() < 1 / 3

    def facts_of(first: int, mixed: bool) -> "dict[str, list[str]]":
        held: "dict[str, list[str]]" = {}
        for person in range(people):
            age = rng.randrange(months)
            read = rng.randrange(months) if mixed else age
            held[f"{first + person}"] = [f"{age}", f"stage {read * stages // months}", rng.choice("FM"),
                                         *(f"{'abc'[at]}{min(rng.randrange(levels), rng.randrange(levels))}" for at, levels in enumerate(more))]
        return held

    def rows_of(held: "dict[str, list[str]]") -> made.Rows:
        return [[person, *held[person], f"{rng.gauss(12, 3):.7f}"] for person in held for _visit in range(rng.randint(1, 2 * visits - 1))]

    real, twin = facts_of(100000, False), facts_of(900000, freely)
    holders = rng.sample(sorted(real), rng.randint(1, 10))
    one = holders[0]
    odd = [real[one][0], f"stage {(int(real[one][1][6:]) + 1) % stages}", *real[one][2:]]
    for person in holders:
        real[person] = list(odd)
    counted: "dict[tuple[str, ...], int]" = {}
    for person in real:
        counted[tuple(real[person])] = counted.get(tuple(real[person]), 0) + 1
    alone = [person for person in sorted(real) if counted[tuple(real[person])] == 1]
    many = rng.random() < 1 / 3 and len(alone) > people // 20
    share = rng.uniform(0.15 if freely else 0.1, 0.8) if many else rng.uniform(70 / people, 0.8)
    onto = rng.randint(1, 5) if many else people
    copied = {person: list(twin[person]) for person in twin}
    given = rng.sample(sorted(twin), int(share * people))
    given = given[:len(alone) * onto] if many else given
    order = rng.sample(alone, len(alone)) if many else [one]
    for at, person in enumerate(given):
        copied[person] = list(real[order[at // onto]])
    head = ["patient_no", "age_months", "stage", "gender", *(f"label_{at}" for at in range(len(more))), "weight"]
    return Design(head, rows_of(real), rows_of(twin), rows_of(copied), {"patient_no": "identifier"},
                  f"design {seed}: {people} people, {len(head) - 2} facts, {'mixed freely, ' if freely else ''}{len(given)} copies of "
                  f"{f'{min(len(alone), -(-len(given) // onto))} people alone with theirs' if many else f'one that {len(holders)} have'}")


@pytest.mark.parametrize("seed", range(14))
def test_rare_facts_copied_onto_few_or_most_are_refused(tmp_path: pathlib.Path, seed: int) -> None:
    """Red with only the rate of such combinations asked, which one person's facts on 208 of 3,000 moved by less than its spread; and with an allowance that grows as the twin's people grow alike, as 1,280 copies of 320 people made them."""
    _judged(tmp_path, rare_facts(seed), "C5")
