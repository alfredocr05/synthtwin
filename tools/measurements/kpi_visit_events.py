"""K-RU-11 and K-RU-12: what never happens in a table of visit events, and how its cells are written.

One invented table of the events of emergency visits (`tests/visit_events.py`,
1,600 patients, about 2,300 visits and 30,000 rows, table seed 1), described
by the commands a person types with every question answered truthfully
(`tests/twin_routes.py`, route S: the visit's number is a record of the
person), and three twins of it (twin seeds 0 to 2).

- `K-RU-11`: what never happens in the real table: two events of a visit in
  the wrong order (`order`), an event that happens once a visit twice
  (`twice`), two events that never meet in one visit (`together`, over the
  number chance would give). The worst of the three twins.
- `K-RU-12`: the share of a column's cells written in other shapes than the
  real table's, the worst column of the worst twin (`forms`), and the rows in
  10,000 written down before they happened (`written_before`).

THE CONTROLS: `fresh`, another table of the same truth (table seed 2), and
`shuffled`, the real table with every column shuffled on its own.

About five minutes on the reference machine.

    .venv/bin/python tools/measurements/kpi_visit_events.py --kpi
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
import kpi_rules  # noqa: E402
import twin_routes  # noqa: E402
import visit_events as visits  # noqa: E402

kpi_rules.guard_this_tree()

TABLE_SEED, FRESH_SEED, TWIN_SEEDS = 1, 2, (0, 1, 2)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kpi", action="store_true", help="measure the two entries")
    parser.parse_args()
    text = visits.make(TABLE_SEED)
    real = visits.read(text)
    tables = {"fresh": visits.read(visits.make(FRESH_SEED)), "shuffled": visits.shuffled(real, TABLE_SEED)}
    with tempfile.TemporaryDirectory() as name:
        started = time.perf_counter()
        done = twin_routes.describe("S", pathlib.Path(name), "visits", text, visits.PERSON, ("AGE",), visits.KNOWS)
        print(f"described in {time.perf_counter() - started:.0f} s; {done.answered}", flush=True)
        for seed in TWIN_SEEDS:
            twin, _report = twin_routes.generate(done, seed)
            tables[f"twin seed {seed}"] = visits.read(twin)
    never = {called: visits.never(table) for called, table in tables.items()}
    forms = {called: visits.forms_apart(real, table) for called, table in tables.items()}
    before = {called: visits.written_before(table) for called, table in tables.items()}
    for called in tables:
        print(f"{called}: " + ", ".join(f"{what} {share:.4f}" for what, share in never[called].items())
              + f"; written before it happened {before[called]:.1f} rows in 10,000; written in other shapes "
              + ", ".join(f"{column} {share:.4f}" for column, share in forms[called].items()), flush=True)
    twins = [f"twin seed {seed}" for seed in TWIN_SEEDS]
    kpi_rules.emit("K-RU-11", {
        **{what: round(max(never[called][what] for called in twins), 4) for what in never["fresh"]},
        **{f"{what}_by_seed": [round(never[called][what], 4) for called in twins] for what in never["fresh"]},
        "fresh": round(max(never["fresh"].values()), 4), "shuffled": {what: round(share, 4) for what, share in never["shuffled"].items()},
    }, f"none of the three happens in the real table ({max(visits.never(real).values()):.4f})")
    kpi_rules.emit("K-RU-12", {
        "forms": round(max(max(forms[called].values()) for called in twins), 4),
        "forms_by_column": {column: round(max(forms[called][column] for called in twins), 4) for column in visits.FIGURES},
        "written_before": round(max(before[called] for called in twins), 1),
        "written_before_by_seed": [round(before[called], 1) for called in twins],
        "fresh_forms": round(max(forms["fresh"].values()), 4), "shuffled_written_before": round(before["shuffled"], 1),
    }, f"the real table holds {visits.written_before(real):.1f} rows in 10,000 written down before they happened")
    return 0


if __name__ == "__main__":
    sys.exit(main())
