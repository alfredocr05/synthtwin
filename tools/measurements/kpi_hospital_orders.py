"""K-RU-05 to K-RU-10: the invented hospital orders -- 79 answers a clinician asks for, and what the rows of one patient and one stay share.

One invented table of about 2,000 patients, 2,900 stays and 40,000 rows, one
row a dose (`tests/hospital_orders.py`, table seed 1), described by the
commands a person types with every question answered truthfully
(`tests/twin_routes.py`, route S), and three twins of it (twin seeds 0 to 2),
on TWO ROADS: the stay's number said to be a record of the person (`named`),
and `not sure` answered to that one question (`not_sure`), after which
synthtwin makes the number up and keeps no stay together on purpose.

- `K-RU-05`: of 79 questions whose truth is known (its mean and spread over
  40 fresh tables), those whose middle distance over the three twins is
  within reach (3 times 1.41 spreads, what two samples of one truth lie
  apart), all, those of the dose (`dose_*`, of 17) and in each family;
  `dose_every_seed_*`, the least of the 17 right in any one twin.
- `K-RU-06`: whether a cell is blank or filled as its medicine demands (a
  length is written only for what is run over time): the share of "blank or
  filled" the medicine accounts for, and the rows in 1,000 the other way.
- `K-RU-07`: whether a fact is one value on all rows of the patient (their
  age, gender, weight) or the stay (unit, severity, days, death): the least of the
  facts' shares of patients (stays) of two rows or more.
- `K-RU-08`: each medicine's rows beside the facts (dose by age, weight and
  severity; refused by age and severity; by vein by severity): the mean
  distance between the twin's correlations and the real table's.
- `K-RU-09`: how alike the rows of one stay, one patient, one medicine in a
  stay and two stays of a patient are, each group counted once: the mean
  distance from the real table's.
- `K-RU-10`: the patient's own level: how far the correlation between a
  medicine's first dose at one stay and its first dose at the patient's next
  one lies from the real table's (`level_real`). A twin can lie above it as
  well as under it, so the distance is judged and the levels are recorded.

THE TWO CONTROLS of every one of them: `fresh`, another table of the same
truth (table seeds 2 to 4, the worst of the three), which a perfect twin
would equal; and `shuffled`, the real table with every column shuffled on its
own, which a twin of the columns alone would equal.

About thirty-five minutes on the reference machine.

    .venv/bin/python tools/measurements/kpi_hospital_orders.py --kpi
"""

from __future__ import annotations

import argparse
import pathlib
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))
import hospital_orders as orders  # noqa: E402
import kpi_rules  # noqa: E402
import twin_routes  # noqa: E402

kpi_rules.guard_this_tree()

TABLE_SEED, TWIN_SEEDS, FRESH_SEEDS = 1, (0, 1, 2), (2, 3, 4)
ROADS = {"named": "record", "not_sure": "not sure"}


class Measures:
    """Everything the entries read of one table, beside the real one's."""

    def __init__(self, text_or_table: object, real: "Measures | None" = None) -> None:
        table = orders.read(text_or_table) if isinstance(text_or_table, str) else text_or_table
        self.said = orders.answers(table)  # type: ignore[arg-type]
        self.explained, self.other_way = orders.blank_as_the_medicine_says(table)  # type: ignore[arg-type]
        self.one = orders.one_value(table)  # type: ignore[arg-type]
        self.beside = orders.beside_the_facts(table)  # type: ignore[arg-type]
        self.alike = orders.likeness(table)  # type: ignore[arg-type]
        self.level = orders.level_at_the_next_stay(table)  # type: ignore[arg-type]
        self.beside_off = orders.apart(real.beside, self.beside) if real else 0.0
        self.alike_off = orders.apart(real.alike, self.alike) if real else 0.0

    def line(self) -> str:
        reached = orders.within_reach([self.said])
        return (f"{sum(right for right, _all in reached.values())} of {len(self.said)} within reach ("
                + ", ".join(f"{family} {right}" for family, (right, _all) in reached.items())
                + f"); blanks {self.explained:.2f}, the other way {self.other_way:.0f}; one value "
                + ", ".join(f"{fact} {share:.2f}" for fact, share in self.one.items())
                + f"; beside the facts off {self.beside_off:.3f}; likeness off {self.alike_off:.3f}; next stay {self.level:.2f}")


def twins_of(folder: pathlib.Path, text: str, road: str, real: Measures) -> "list[Measures]":
    """The three twins of one road, each measured as soon as it is made."""
    place = folder / road
    place.mkdir()
    started = time.perf_counter()
    done = twin_routes.describe("S", place, "orders", text, orders.PERSON, ("AGE",), {**orders.KNOWS, orders.STAY: ROADS[road]})
    print(f"{road}: described in {time.perf_counter() - started:.0f} s; {done.answered}", flush=True)
    found = []
    for seed in TWIN_SEEDS:
        twin, _report = twin_routes.generate(done, seed)
        found.append(Measures(twin, real))
        print(f"{road}, twin seed {seed}: {found[-1].line()}", flush=True)
    return found


def worst(values: "list[float]", more_is_better: bool, figures: int = 4) -> float:
    return round(min(values) if more_is_better else max(values), figures)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kpi", action="store_true", help="measure the six entries")
    parser.parse_args()
    text = orders.make(TABLE_SEED)
    table = orders.read(text)
    real = Measures(table)
    print(f"the real table: {len(table)} rows; {real.line()}", flush=True)
    fresh = [Measures(orders.make(seed), real) for seed in FRESH_SEEDS]
    mixed = Measures(orders.shuffled(table, TABLE_SEED), real)
    for name, one in [(f"fresh {seed}", one) for seed, one in zip(FRESH_SEEDS, fresh)] + [("shuffled", mixed)]:
        print(f"{name}: {one.line()}", flush=True)
    with tempfile.TemporaryDirectory() as name:
        roads = {road: twins_of(pathlib.Path(name), text, road, real) for road in ROADS}

    reached = {road: orders.within_reach([one.said for one in twins]) for road, twins in roads.items()}
    value: "dict[str, object]" = {"questions": len(orders.STANDARD)}
    for road, families in reached.items():
        value[road] = sum(right for right, _all in families.values())
        value[f"dose_{road}"] = families["dose"][0]
        value[f"dose_every_seed_{road}"] = min(orders.within_reach([one.said])["dose"][0] for one in roads[road])
        value[f"{road}_by_family"] = {family: right for family, (right, _all) in families.items()}
        value[f"{road}_by_seed"] = [sum(right for right, _all in orders.within_reach([one.said]).values()) for one in roads[road]]
    value["fresh"] = min(sum(right for right, _all in orders.within_reach([one.said]).values()) for one in fresh)
    value["shuffled"] = sum(right for right, _all in orders.within_reach([mixed.said]).values())
    never = sorted(name for name in orders.STANDARD
                   if all(orders.distances(one.said)[name] > orders.REACH for twins in roads.values() for one in twins))
    kpi_rules.emit("K-RU-05", value, f"out of reach in every twin of both roads: {len(never)}")

    def entry(entry_id: str, more_is_better: bool, parts: "dict[str, object]", recorded: "dict[str, object] | None" = None) -> None:
        """One entry's line: each part's worst reading over a road's twins, over the fresh tables, and of the shuffled one; and what is ``recorded``."""
        found: "dict[str, object]" = dict(recorded or {})
        for part, read in parts.items():
            for road, twins in roads.items():
                found[f"{part}_{road}"] = worst([read(one) for one in twins], more_is_better)  # type: ignore[operator]
            found[f"{part}_fresh"] = worst([read(one) for one in fresh], more_is_better)  # type: ignore[operator]
            found[f"{part}_shuffled"] = round(read(mixed), 4)  # type: ignore[operator]
            found[f"{part}_by_seed"] = {road: [round(read(one), 4) for one in twins] for road, twins in roads.items()}  # type: ignore[operator]
        kpi_rules.emit(entry_id, found, f"the real table reads {', '.join(f'{part} {read(real):.4f}' for part, read in parts.items())}")  # type: ignore[operator]

    entry("K-RU-06", True, {"explained": lambda one: one.explained})
    entry("K-RU-07", True, {"patient": lambda one: min(one.one[fact] for fact in orders.PERSON_FACTS),
                            "stay": lambda one: min(one.one[fact] for fact in orders.STAY_FACTS)})
    entry("K-RU-08", False, {"off": lambda one: one.beside_off})
    entry("K-RU-09", False, {"off": lambda one: one.alike_off})
    entry("K-RU-10", False, {"off": lambda one: abs(one.level - real.level)}, {
        "level_real": round(real.level, 4), "level_by_seed": {road: [round(one.level, 4) for one in twins] for road, twins in roads.items()}})
    return 0


if __name__ == "__main__":
    sys.exit(main())
