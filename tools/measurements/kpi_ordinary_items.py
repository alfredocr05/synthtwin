"""K-RU-03, K-RU-04, K-RU-13 and K-RU-14: the twins of ordinary hospital tables, item by item, what they must never write, and the program's own check of them.

The tables are `tests/ordinary_items.py`'s (plan P4-D622, invented, 24,000
rows): vital signs, laboratory, medicines, diagnoses, lines and drains, one of
hospital stays with names, and one of adverse events with typed notes. Each is
described and twinned by the commands a person types, every question answered
as the person who holds the table answers it (`tests/twin_routes.py`, route
S), at three twin seeds.

- K-RU-03 reads the 83 items of the first three tables in each twin: `right`
  and `made_up` are those of the worst twin seed, `fresh_right` the fewest
  right in a second invented draw of the tables, the yardstick; the items made
  up and those off are named in the detail.
- K-RU-04 reads the twins of the table of typed notes for what few patients'
  texts a twin may never write (`tests/rare_texts.py`): days, long numbers,
  contacts, words of fewer than 11 patients (each 0), whatever stands around
  them, at the worst twin seed. The control is a twin that keeps rare texts:
  `caught` of `ways` of the four are seen where it keeps them as they stand,
  `caught_with_a_point` where a point follows each, `caught_in_other_words`
  where each stands between other words.
- K-RU-13 runs `synthtwin check` on every twin of the first five tables:
  `passed_share` of the twins it lets go, and the checks that refused the
  others (`refused_by`).
- K-RU-14 is the opposite: the twin of the table of stays passes as it stands
  (`honest_passes`), and is refused by the check that is there for it once
  real names, record numbers, telephone numbers, a comment naming a relative,
  birth dates, rows or whole patients are put in it (`refused` of
  `spoiled`; what was let through is named in the detail).

`--small` is the suite's: one table of 1,500 rows and one twin with the table
floors lowered, which shows that a run writes the private record and draws the
twin from it (`tests/test_the_twin_a_person_gets.py`), and measures nothing.

About twenty-five minutes on the reference machine.

    .venv/bin/python tools/measurements/kpi_ordinary_items.py --kpi
"""

import argparse
import collections
import pathlib
import re
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))
import kpi_rules  # noqa: E402
import ordinary_items as items  # noqa: E402
import rare_texts  # noqa: E402
import twin_routes  # noqa: E402

kpi_rules.guard_this_tree()

TABLE_SEED = 1
TWIN_SEEDS = (0, 1, 2)
# How a twin may keep a rare text: as it stands, with a point after it, and between other words. The last makes a new text of it, in which
# a day by itself tells nothing on this table, where nearly every day stands in some patient's note: three of the four things are left.
KEPT = {"caught": ("", ""), "caught_with_a_point": ("", "."), "caught_in_other_words": ("Noted again: ", "; see above")}


def own_check(described: twin_routes.Described) -> "list[str]":
    """The checks that refuse the twin standing in the description's folder, by `synthtwin check` as a person types it."""
    table = twin_routes.table_file(described.folder, described.stem)
    with twin_routes.installed(described.folder, described.key):
        code, said = twin_routes.command(["check", str(table), "--out-dir", str(described.out)], described.below_floor)
    if code not in (0, 3):
        raise SystemExit(f"synthtwin check ended with {code} on {described.stem}: {said[-600:]}")
    report = (described.out / f"{described.stem}-twin-checks.txt").read_text(encoding="utf-8")
    refused = sorted(set(re.findall(r"FAIL\s+(C\d)", said)) | set(re.findall(r"^(C\d)\b.*\bFAIL", report, re.MULTILINE)))
    if bool(refused) != (code == 3):
        raise SystemExit(f"synthtwin check ended with {code} on {described.stem} and named {refused}")
    return refused


def described(folder: pathlib.Path, kind: str, text: str, knows: "dict[str, str]") -> twin_routes.Described:
    place = folder / kind
    place.mkdir()
    started = time.perf_counter()
    done = twin_routes.describe("S", place, kind, text, items.PERSON, items.ELEMENTS, knows)
    print(f"{kind}: described in {time.perf_counter() - started:.0f} s; {done.answered}", flush=True)
    return done


def the_five(folder: pathlib.Path) -> "tuple[dict[int, collections.Counter[str]], dict[str, set[str]], list[int], dict[str, list[str]]]":
    """Each twin seed's items by verdict, the items named by verdict, each fresh draw's items right, and what the check refused."""
    verdicts: "dict[int, collections.Counter[str]]" = {seed: collections.Counter() for seed in TWIN_SEEDS}
    named: "dict[str, set[str]]" = {"off": set(), "made up": set()}
    fresh = [0, 0, 0]
    refused: "dict[str, list[str]]" = {}
    for kind in items.TABLES:
        real = items.table(kind, TABLE_SEED)
        done = described(folder, kind, real, items.KNOWS)
        if kind in items.MEASURED:
            for place in range(len(fresh)):
                fresh[place] += list(items.judged(real, items.table(kind, TABLE_SEED + 1 + place)).values()).count("right")
        for seed in TWIN_SEEDS:
            twin, _report = twin_routes.generate(done, seed)
            refused[f"{kind} {seed}"] = own_check(done)
            line = f"{kind}, twin seed {seed}: refused by {refused[f'{kind} {seed}'] or 'no check'}"
            if kind in items.MEASURED:
                judged = items.judged(real, twin)
                verdicts[seed].update(judged.values())
                for item, verdict in judged.items():
                    if verdict in named:
                        named[verdict].add(item)
                line += f"; {dict(collections.Counter(judged.values()))}"
            print(line, flush=True)
    return verdicts, named, fresh, refused


def the_opposite(folder: pathlib.Path) -> "dict[str, list[str]]":
    """The checks that refuse the twin of the table of stays, as it stands ('honest') and spoiled in each way."""
    real = items.stays(TABLE_SEED)
    done = described(folder, "stays", real, items.STAYS_KNOWS)
    twin, _report = twin_routes.generate(done, TWIN_SEEDS[0])
    place = done.out / f"{done.stem}-twin.csv"
    found = {"honest": own_check(done)}
    for way in items.SPOILED:
        with open(place, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(items.spoiled(way, real, twin))
        found[way] = own_check(done)
        print(f"stays, spoiled with {way}: refused by {found[way] or 'no check'}", flush=True)
    return found


def the_notes(folder: pathlib.Path) -> "tuple[dict[str, int], dict[str, dict[str, int]]]":
    """The most of each thing any twin of the table of notes writes, and the same of a twin that keeps rare texts, each way `KEPT` says."""
    text = items.notes(TABLE_SEED)
    real = rare_texts.Real(text, items.PERSON)
    if real.typed != ["NOTE"]:
        raise SystemExit(f"the columns read as typed text are {real.typed}")
    done = described(folder, "notes", text, items.NOTES_KNOWS)
    most = dict.fromkeys(rare_texts.WAYS, 0)
    for seed in TWIN_SEEDS:
        twin, _report = twin_routes.generate(done, seed)
        found = rare_texts.counted(real, twin)
        most = {way: max(most[way], found[way]) for way in most}
        print(f"notes, twin seed {seed}: {found}", flush=True)
    kept = {way: rare_texts.counted(real, items.kept_as_they_stand(text, twin, before=before, after=after)) for way, (before, after) in KEPT.items()}
    print(f"notes, rare texts kept: {kept}", flush=True)
    return most, kept


def small() -> None:
    """One small table through the same steps, the floors lowered: no value, only what the run's twins were drawn from."""
    from synthtwin import parsing

    parsing.TABLE_ROW_FLOOR, parsing.TABLE_PEOPLE_FLOOR = 1000, 100
    with tempfile.TemporaryDirectory() as name:
        done = described(pathlib.Path(name), "vitals", items.table("vitals", TABLE_SEED, 1500, 150), items.KNOWS)
        twin_routes.generate(done, TWIN_SEEDS[0])
    print(f"private records: {kpi_rules.private_records()}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--kpi", action="store_true", help="measure the four entries")
    parser.add_argument("--small", action="store_true", help="the suite's small run, which measures nothing")
    parser.add_argument("--only", choices=("items", "notes", "opposite"), help="one part of the measurement")
    options = parser.parse_args()
    if options.small:
        small()
        return 0
    with tempfile.TemporaryDirectory() as name:
        folder = pathlib.Path(name)
        if options.only in (None, "items"):
            verdicts, named, fresh, refused = the_five(folder)
            by_check = collections.Counter(code for codes in refused.values() for code in codes)
            kpi_rules.emit("K-RU-03", {
                "items": sum(verdicts[TWIN_SEEDS[0]].values()),
                "right": min(found["right"] for found in verdicts.values()),
                "made_up": max(found["made up"] for found in verdicts.values()),
                "right_by_seed": [verdicts[seed]["right"] for seed in TWIN_SEEDS],
                "made_up_by_seed": [verdicts[seed]["made up"] for seed in TWIN_SEEDS],
                "fresh_right": min(fresh),
            }, f"made up: {', '.join(sorted(named['made up'])) or 'none'}; off: {', '.join(sorted(named['off'])) or 'none'}")
            kpi_rules.emit("K-RU-13", {
                "twins": len(refused),
                "passed_share": round(sum(1 for codes in refused.values() if not codes) / len(refused), 4),
                "refused_by": dict(sorted(by_check.items())),
            }, "refused: " + (", ".join(name for name, codes in refused.items() if codes) or "none"))
        if options.only in (None, "notes"):
            most, kept = the_notes(folder)
            kpi_rules.emit("K-RU-04", {**most, "ways": len(most), **{way: sum(1 for count in found.values() if count) for way, found in kept.items()}},
                           f"a twin that keeps rare texts: {kept}")
        if options.only in (None, "opposite"):
            found = the_opposite(folder)
            caught = [way for way, check in items.SPOILED.items() if check in found[way]]
            kpi_rules.emit("K-RU-14", {"spoiled": len(items.SPOILED), "refused": len(caught), "honest_passes": not found["honest"]},
                           "let through: " + (", ".join(way for way in items.SPOILED if way not in caught) or "none"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
