#!/usr/bin/env python3
"""Write the seeded invented table CI's bundle-test job runs synthtwin on.

Plan P4-D416 (lane DEP-2): after the bundle is installed with the
network denied, the job profiles, generates and validates this table
with the installed synthtwin. Three columns -- a whole-number count, a
label and a measurement with one figure after the point -- 20,000 rows,
the table floor `synthtwin profile` holds to (plan P4-D425: a table under
20,000 rows that hold a value is refused), the same bytes on every system:

    python tools/bundle/invented_table.py TABLE.csv
"""

import csv
import random
import sys

# WHAT EACH COLUMN TRULY IS, as a person answers synthtwin's questions about
# it (lane FIXD1; the owner's ruling of 2026-12-14: no question about a
# column is answered by synthtwin on its own, so the first run writes the
# questions file alone): the ages are counted in years, and asked next
# whether they are measurements or codes, measurements; the pressure is a
# measurement; every row is a different person. Each column's answers in
# order of preference, as tools/bundle/fill_answers.py takes them; the
# bundle steps of ci.yml give the same on their command lines (the suite
# holds the two equal), and rehearse_offline_install.py gives these.
ANSWERS = {"age": ("years", "measurement"), "pressure": ("measurement",), "rows_per_person": ("one row each",)}


def main(argv: "list[str] | None" = None) -> int:
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 1:
        print("Give the file to write: python tools/bundle/invented_table.py TABLE.csv")
        return 2
    rng = random.Random(20261021)
    with open(arguments[0], "w", newline="", encoding="utf-8") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["age", "group", "pressure"])
        for _ in range(20000):
            out.writerow(
                [rng.randint(20, 90), rng.choice("ABC"), f"{rng.gauss(120, 15):.1f}"]
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
