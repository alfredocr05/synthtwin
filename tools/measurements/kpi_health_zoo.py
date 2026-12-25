"""K-HZ-01, K-HZ-02, K-HZ-03 and K-HZ-05: the health data zoo at 600 and 20,000 rows, in shards, timed (plans P4-D399, P4-D431).

Runs `tests/health_zoo.py`'s whole catalogue -- E0a's twenty-five
exports and lane E0c's widening to every kind of the zoo plan's section
6 (b), each profiled, answered with general facts about the data,
generated, validated and read by the analyst's own script on the real
table and on the twin -- shard by shard (`health_zoo.shards()`, at most
thirty kinds a shard, a table's kinds in one; the suite's shards,
`run_shards`: the Safe Harbor identifier forms' shard is K-HZ-14's alone,
the orchestrator's LANE CZ-A RULINGS 1 (3) (b)), twice, in this process:
at the suite's 600 rows, BELOW THE OWNER'S TABLE FLOOR, with the
command's internal switch off as the suite runs it; then at 20,000 rows,
the KPI size, with the SHIPPED floor on (plan P4-D425: `cli.main`'s
`small_tables_refused` passed True), each shard timed on its own. This
process's peak resident memory is read at the end. It prints

- K-HZ-01's slow keys: the kinds that pass under the pass rule of plan
  P4-D431 (they pass at 20,000 rows with the floor on, the questions
  general and the analyst's script holding on the real table there, AND
  their 600-row smoke runs every step to exit 0 or 3), the failing
  kinds named, and the 20,000-row prerequisites and owners;
- K-HZ-02's slow keys: the failures per (kind, check) at 20,000 rows,
  each with its owner lane, and the real values of person, place and
  record columns found published there (HIPAA first);
- K-HZ-03: the seconds of each shard at 600 rows (the suite's fixture
  runs the same shards) and at 20,000 rows, the peak memory in
  megabytes, and the table runs, a machine-free count beside them;
- K-HZ-05: the kinds the shipped floor refused at 20,000 rows, and the
  fewest people a several-rows-per-patient kind's table holds there.

Each table is written into a folder of its own under a temporary folder,
and each shard's folder is removed when the shard is done; nothing is
kept. EACH TABLE'S WALK RUNS IN A DATA FOLDER OF ITS OWN (lane CHON's
repair 2, plan P4-D464 limit (15); LANE CHON RULINGS 7 (1)(c)):
`run_table` names one for the walk -- the fixed test key and an empty
record, removed after -- and `kpi_rules.guard_this_tree` one for the
driver's process, so no key, record or private report of an invented
table reaches the account's own data folder. The zoo answers the subject
question as each export truly is (`health_zoo.subject_answer`), so an
export whose chain draws is measured with its chain; an answered round
the record refuses (the round after one a hold kept at null) is run once
more with --replace-description, as the refusal's words say, and each
such round is named on a line of its own beside the exports that drew a
chain. Where openpyxl is absent the workbook exports are left out of both
runs and said so. The peak memory is read through `resource`, which
Windows lacks: there the key is left out and the line says it was not
measured. Every 20,000-row run of this driver goes through the lane's
memory guard (maintainer-private notes).

    .venv/bin/python tools/measurements/kpi_health_zoo.py --kpi [--private-beside DIR | --description-alone]

THE ROUTE (lane ZOO-Y, plan P4-D517): every walk runs the SHIPPED route,
the inside record written and the twin drawn from it, its data folder
made outside the temporary folders (`_private_beside`); until lane ZOO-Y
the walks' data folders stood in the temporary folder, where the record's
guard writes none, so K-HZ-01 and K-HZ-02 measured the description's
twins alone. `--description-alone` measures that route.
"""

import pathlib
import shutil
import sys
import tempfile
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))
import health_zoo  # noqa: E402
import kpi_rules  # noqa: E402

kpi_rules.guard_this_tree()

SMALL = health_zoo.SMOKE_ROWS
LARGE = health_zoo.KPI_ROWS


def _peak_megabytes() -> "float | None":
    """This process's peak resident memory: bytes on macOS, kilobytes on Linux; None without `resource`."""
    try:
        import resource
    except ImportError:
        return None
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    scale = 1 if sys.platform == "darwin" else 1024
    return round(peak * scale / 1_000_000, 1)


def run_shards() -> "tuple[tuple, ...]":
    """The shards this driver runs: the suite's and lane CZ-H's forms' (`health_zoo_wide.DRIVER_SHARDS`), the identifier forms' left to K-HZ-14 (plan P4-D445)."""
    return health_zoo.shards()[: health_zoo._wide().DRIVER_SHARDS]  # type: ignore[attr-defined]


def _run_shards(folder: pathlib.Path, rows: int,
                private: "pathlib.Path | None" = None) -> "tuple[list[dict], list[float]]":
    """Every shard this driver runs at one size, in order: the results, and each shard's seconds."""
    results: "list[dict]" = []
    seconds: "list[float]" = []
    for place, tables in enumerate(run_shards(), 1):
        home = folder / f"{rows}-shard-{place}"
        started = time.perf_counter()
        results += health_zoo.run_zoo(home, rows, tables=tables, private_beside=private)
        seconds += [round(time.perf_counter() - started, 1)]
        shutil.rmtree(home, ignore_errors=True)
    return results, seconds


def _chained_line(rows: int, results: "list[dict]") -> str:
    """The exports whose walk drew a chain, and the answered rounds the record refused and the walk ran again, named."""
    chained = {result["table"]: result.get("chained", 0) for result in results if result.get("chained", 0)}
    refused = {result["table"]: result.get("record_refused", []) for result in results if result.get("record_refused")}
    return (
        f"{rows:,} rows: {len(chained)} of {len(results)} exports drew a chain (family tables {chained or 'none'}); "
        f"the record refused {sum(len(rounds) for rounds in refused.values())} answered rounds, each run once more "
        f"with --replace-description as its words say (answer rounds {refused or 'none'})"
    )


def _per_kind(kinds: "dict[str, dict]") -> "dict[str, str]":
    """Each failing kind's step, its failures and its owners, as K-HZ-02 prints them."""
    said: "dict[str, str]" = {}
    for kind, verdict in kinds.items():
        if verdict["passed"]:
            said[kind] = "passes"
            continue
        said[kind] = (
            f"{verdict['failing_step']}: {len(verdict['failures'])} failing; "
            f"{', '.join(verdict['owners']) or 'NO OWNER'}"
            + (f"; UNOWNED {verdict['unowned']}" if verdict["unowned"] else "")
            + (f"; NEEDING AN OWNER {verdict['needing_owner']}" if verdict["needing_owner"] else "")
        )
    return said


# Where each walk's data folder is made by default (`_private_beside`): in the account's home, outside every
# temporary folder and every repository, each walk's own folder removed when the walk ends.
DEFAULT_PRIVATE = pathlib.Path.home() / ".synthtwin-kpi-walks"


def _private_beside() -> "pathlib.Path | None":
    """The folder each walk's data folder is made in (the shipped route), or None (`--description-alone`).

    LANE ZOO-Y (plan P4-D517): a data folder in the system's temporary
    folder writes no inside record (its guard refuses one there), and the
    zoo's twins had all been the description's alone. So every walk now
    writes the record and draws its twin from it, as a person's computer
    does: in `DEFAULT_PRIVATE`, or the folder `--private-beside DIR` names,
    outside the temporary folders, under no version control and open to
    this account alone, made by the first walk (`health_zoo.run_table`).
    `--description-alone` measures the route a computer with no record
    takes.
    """
    if "--description-alone" in sys.argv:
        return None
    found = DEFAULT_PRIVATE
    if "--private-beside" in sys.argv:
        at = sys.argv.index("--private-beside")
        if at + 1 >= len(sys.argv):
            raise SystemExit("--private-beside needs the folder the walks' data folders are made in")
        found = pathlib.Path(sys.argv[at + 1])
    return found


def main() -> None:
    private = _private_beside()
    with tempfile.TemporaryDirectory(prefix="synthtwin-health-zoo-") as folder:
        small, small_seconds = _run_shards(pathlib.Path(folder), SMALL, private)
        large, large_seconds = _run_shards(pathlib.Path(folder), LARGE, private)
    drawn = sum(1 for result in large if result.get("inside_record"))
    print(f"route: {'the shipped route, the inside record written' if private else 'the description alone'}; "
          f"{drawn} of {len(large)} exports at {LARGE:,} rows wrote the record")
    measured_large = health_zoo.zoo_measures(large)
    smoke = health_zoo.smoke_ran(small)
    for kind, verdict in measured_large["kinds"].items():
        state = "passes" if verdict["passed"] else f"fails at {verdict['failing_step']}"
        print(f"20,000 rows: {kind} {state}; {len(verdict['failures'])} failing "
              f"{verdict['failures']}; smoke at 600 rows {'runs' if smoke.get(kind) else 'STOPS'}")
    for rows, results in ((SMALL, small), (LARGE, large)):
        print(_chained_line(rows, results))
    kinds = list(measured_large["kinds"])
    passing = [kind for kind in kinds if measured_large["kinds"][kind]["passed"] and smoke.get(kind)]
    workbook = set(health_zoo.workbook_kinds())
    failing = ", ".join(kind for kind in kinds if kind not in passing) or "none"
    every_table = tuple(table for shard in run_shards() for table in shard)
    left_out = [table.name for table in every_table if table not in health_zoo.runnable_tables(every_table)]
    # Where the workbook reader is absent the workbooks are not run, so the
    # keys over every export are left out rather than printed short; the
    # delimited exports' keys are measured everywhere.
    whole = not left_out
    large_first = measured_large["K-HZ-01"]
    large_second = measured_large["K-HZ-02"]
    first: "dict[str, object]" = {
        "kinds_passing_csv": sum(1 for kind in passing if kind not in workbook),
        # Codex item 6: where the workbooks are not run, the smoke is counted
        # over the delimited exports alone, never as the whole catalogue.
        "kinds_smoke_600_rows_running_csv": sum(1 for kind in kinds if smoke.get(kind) and kind not in workbook),
        # The key this driver and the suite's test both hold at nought (version 0.1.1): the suite runs 93 of these 98
        # kinds, so one minimum on the kinds that run could be true of one of the two alone.
        "kinds_stopping_600_rows": sum(1 for kind in kinds if not smoke.get(kind) and (whole or kind not in workbook)),
        "questions_not_general_20000_rows": large_first["questions_not_general"],
        "analyst_errors_on_real_20000_rows": large_first["analyst_errors_on_real"],
        "failures_needing_owner_20000_rows": large_second["failures_needing_owner"],
        "failures_without_owner_20000_rows": large_second["failures_without_owner"],
        "kinds_failing_named": failing,
        # The route measured (lane ZOO-Y): how many exports' walks at 20,000 rows wrote the inside record and drew
        # their twin from it; nought on a run without --private-beside, the description's twin alone.
        "exports_drawn_from_the_record_20000_rows": drawn,
    }
    if whole:
        first["kinds_passing"] = len(passing)
        first["kinds_in_catalogue"] = len(kinds)
        first["kinds_smoke_600_rows_running"] = sum(1 for kind in kinds if smoke.get(kind))
    kpi_rules.emit(
        "K-HZ-01",
        first,
        f"{len(passing)} of {len(kinds)} kinds pass at 20,000 rows with the floor on, their 600-row smoke "
        f"running; failing: {failing}"
        + (f"; not run here, no workbook reader: {left_out}" if left_out else ""),
    )
    second: "dict[str, object]" = {
        "kinds_failing_20000_rows_csv": large_second["kinds_failing_csv"],
        "failing_kinds_without_owner_20000_rows": large_second["failing_kinds_without_owner"],
        "failures_without_owner_20000_rows": large_second["failures_without_owner"],
        "failures_needing_owner_20000_rows": large_second["failures_needing_owner"],
        "real_values_published_20000_rows": large_second["real_values_published"],
        "real_values_published_20000_rows_named": large_second["real_values_published_named"],
        # Context, judged by no bound and never folded into the line above (lane CAT-D): the placeholders such as a
        # warehouse key's -1 that the floor of people share, which the twin writes as written (the owner's ruling).
        "placeholders_kept_as_written_20000_rows": large_second["placeholders_kept_as_written"],
        "placeholders_kept_as_written_20000_rows_named": large_second["placeholders_kept_as_written_named"],
        "per_kind_20000_rows": _per_kind(measured_large["kinds"]),
    }
    if whole:
        second["kinds_failing_20000_rows"] = large_second["kinds_failing"]
        second["failures_20000_rows"] = large_second["failures"]
        second["validate_misses_20000_rows"] = large_second["validate_misses"]
        # Context, judged by no bound (lane CAT-B): the engine's misses the report itself excused as a drawn
        # twin's made-up day of the month (the owner's ruling of 2026-11-22), which validate_misses no longer counts.
        second["validate_misses_excused_by_the_record_20000_rows"] = large_second["validate_misses_excused"]
        second["analyst_failures_20000_rows"] = large_second["analyst_failures"]
    kpi_rules.emit("K-HZ-02", second, f"{large_second['failures']} failures at 20,000 rows over {len(kinds)} kinds")
    found: "dict[str, object]" = {
        "seconds_600_rows": round(sum(small_seconds), 1),
        "shards": len(large_seconds),
        "kinds_in_largest_shard": max(sum(len(table.kinds) for table in shard) for shard in run_shards()),
        "tables_run_csv": sum(1 for result in small + large if health_zoo.table_named(result["table"]).suffix != ".xlsx"),
    }
    for place, seconds in enumerate(small_seconds, 1):
        found[f"seconds_600_rows_shard_{place}"] = seconds
    for place, seconds in enumerate(large_seconds, 1):
        found[f"seconds_20000_rows_shard_{place}"] = seconds
    if whole:
        found["tables_run"] = len(small) + len(large)
    peak = _peak_megabytes()
    if peak is not None:
        found["peak_memory_mb"] = peak
    said = [f"600-row shards {small_seconds} s"]
    said += [] if peak is not None else ["peak memory not measured: this platform has no resource module"]
    said += [f"not run here, no workbook reader: {left_out}"] if left_out else []
    kpi_rules.emit("K-HZ-03", found, "; ".join(said))
    fifth = measured_large["K-HZ-05"]
    kpi_rules.emit(
        "K-HZ-05",
        dict(fifth),
        f"{fifth['kinds_refused_by_floor']} kinds refused at 20,000 rows; the fewest people a several-rows "
        f"kind holds there {fifth['fewest_people']}",
    )


if __name__ == "__main__":
    main()
