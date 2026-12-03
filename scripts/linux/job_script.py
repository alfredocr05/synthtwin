"""Write a batch job script for one run of synthtwin's whole journey, sized by synthtwin's own start-of-run estimate.

On a shared Linux research computer a long run goes to the batch job
scheduler, which asks before the job starts how much memory and how many
hours it may take. This writes that request from the same estimate the
start-of-run check makes before any run (synthtwin.sizing, from the
table's first lines and its size on disk, as `synthtwin profile` reads
them), so the job asks for what the run needs:

    .venv/bin/python scripts/job_script.py TABLE [--folder FOLDER] [--seed N] -- --person COLUMN [OPTIONS...] > synthtwin-job.sh
    .venv/bin/python scripts/job_script.py --no-person TABLE [--folder FOLDER] [--seed N] [-- OPTIONS...] > synthtwin-job.sh
    .venv/bin/python scripts/job_script.py --rows 2000000 --columns 50 -- --person COLUMN > synthtwin-job.sh

(everything after -- is handed to the describe step, as run-journey.sh hands it: the options of
`synthtwin profile`, such as --person person_no --identifier record_no)

WHO EACH ROW IS ABOUT IS SAID HERE, before the job waits in a queue: the
journey asks nothing, and run-journey.sh stops before any work unless
its line names the column that says which person each row is about
(`-- --person COLUMN`) or says that no column does (--no-person, handed
on to it). So this writes no job script without one of the two, and
says why on the error stream.

then, as the computer's scheduler takes it (its staff say which):

    qsub synthtwin-job.sh      (Grid Engine and PBS)
    sbatch synthtwin-job.sh    (Slurm)

The job runs scripts/run-journey.sh, which a job past its time, or any
other stop, does not set back: submitted again, it goes on from the first
step that did not finish.

WHAT IT ASKS FOR, AND WHY:

- memory: the largest step's peak AT MOST (what the table's first lines
  cannot show counted in, as the check counts it), with a third more,
  since synthtwin lets one step take three quarters of what it may use
  (the same share the check holds a computer to), rounded up to a whole
  gigabyte and never under 4 GB;
- time: every step's hours together, as the check predicts them on a
  computer as fast as the one synthtwin was measured on, times
  `SLOWER` (a shared computer's processor is often slower than that
  one, and a job stopped at its time limit loses the step it was in),
  rounded up to a whole hour and never under 2 hours;
- one processor: synthtwin runs each step on one.

The script holds the request lines of three common schedulers (Grid
Engine, Slurm, PBS); each reads only its own lines and ignores the
others'. Some computers want more lines (a project or queue name, a
virtual-memory limit): the staff say which. It prints the job script and
nothing else, so it can be written to a file with `>`; it reads only the
table's first lines, as the start-of-run check does, and writes nothing.
"""

import argparse
import math
import pathlib
import shlex
import sys

from synthtwin import reading, sizing

# The job's hours: the estimate times this, for a slower processor and the step a job stopped at its limit loses.
SLOWER = 2.0
LEAST_HOURS = 2
LEAST_GIGABYTES = 4
JOURNEY = ("profile", "generate", "validate", "checks")


def cells_of(glanced: "reading.Glance") -> "sizing.Cells | None":
    """The cells a glance read, as the start-of-run check weighs them (cli._cells_glanced)."""
    if not glanced.cell_bytes > 0.0:
        return None
    return sizing.Cells(glanced.cell_bytes, glanced.character_bytes, glanced.unique_share, glanced.unique_cell_bytes,
                        glanced.column_cells, glanced.column_numbers)


def request_of(rows: int, columns: int, cells: "sizing.Cells | None") -> "tuple[int, int, float, int, int]":
    """(gigabytes to ask for, hours to ask for, hours estimated, expected peak bytes, peak-at-most bytes) of the journey."""
    needs = [one for one in sizing.needs_of(rows, columns, cells) if one.step.name in JOURNEY]
    seconds = sum(one.seconds for one in needs)
    expected = max(one.peak_bytes for one in needs)
    most = max(max(one.most_bytes, one.peak_bytes) for one in needs)
    wanted = sizing.least_installed(most)
    gigabytes = max(LEAST_GIGABYTES, math.ceil(wanted / sizing.GIBIBYTE))
    hours = max(LEAST_HOURS, math.ceil(seconds * SLOWER / 3600.0))
    return gigabytes, hours, seconds / 3600.0, expected, most


def job_text(table: str, folder: str, seed: int, rows: int, columns: int, cells: "sizing.Cells | None",
             glanced: bool, options: "list[str] | None" = None, no_person: bool = False) -> str:
    """The job script's text; ``options`` are handed to the describe step after --, and ``no_person`` hands
    run-journey.sh --no-person (no column says which person each row is about)."""
    gigabytes, hours, estimated, expected, most = request_of(rows, columns, cells)
    sized = (f"about {rows:,} rows and {columns:,} columns (read from its first lines)" if glanced
             else f"{rows:,} rows and {columns:,} columns (as given)")
    place = shlex.quote(folder) if folder else (
        f'"$(dirname {shlex.quote(table)})"/{shlex.quote(pathlib.Path(table).stem + "-synthtwin")}')
    # ...a name written in a comment with every control character (a line break among them) shown as `?`, so no part
    # of a file's name can stand on a line of its own and run (release 40's outside review, item 4).
    shown = "".join(character if " " <= character != "\x7f" else "?" for character in table)
    bundle = shlex.quote(f"{pathlib.Path(__file__).resolve().parents[1]}")
    journey = (f"FOLDER={place}\nmkdir -p \"$FOLDER\"\n"
               f'sh "$BUNDLE/scripts/run-journey.sh"{" --no-person" if no_person else ""} {shlex.quote(table)} '
               f'"$FOLDER" {seed}')
    if options:
        journey += " -- " + " ".join(shlex.quote(option) for option in options)
    return f"""#!/bin/bash
# synthtwin: one run of the whole journey -- describe, build, measure and the
# five twin-versus-real checks -- of {shown}.
#
# Sized by synthtwin's own start-of-run estimate for a table of {sized}:
# the largest step is expected to need about {sizing.gigabytes(expected)} of memory, at most
# {sizing.gigabytes(most)}; all steps together about {estimated:.1f} hours on a computer as fast as the
# one synthtwin was measured on. Asked for here: {gigabytes} GB of memory, {hours} hours, one processor.
#
# Each scheduler reads only its own lines below and ignores the others'.
# Submit it with qsub (Grid Engine, PBS) or sbatch (Slurm).
#
# Grid Engine
#$ -N synthtwin
#$ -cwd
#$ -j y
#$ -o synthtwin-job.log
#$ -l h_rt={hours}:00:00
#$ -l mem_free={gigabytes}G
#
# Slurm
#SBATCH --job-name=synthtwin
#SBATCH --time={hours}:00:00
#SBATCH --mem={gigabytes}G
#SBATCH --cpus-per-task=1
#SBATCH --output=synthtwin-job.log
#
# PBS
#PBS -N synthtwin
#PBS -l walltime={hours}:00:00
#PBS -l select=1:ncpus=1:mem={gigabytes}gb
#PBS -j oe

set -u
# The folder synthtwin's bundle was unzipped and installed in.
BUNDLE={bundle}
# synthtwin's private folder (the inside record, which carries the relations
# between columns): a folder of your own on a disk that is kept, never a
# folder that is cleared. See docs/running-on-a-shared-linux-computer.md.
# export XDG_DATA_HOME="$HOME/synthtwin-private"
cd "${{PBS_O_WORKDIR:-${{SLURM_SUBMIT_DIR:-$PWD}}}}"
{journey}
"""


def person_named(options: "list[str]") -> bool:
    """Whether the describe step's options name the person column (`--person COLUMN` or `--person=COLUMN`).

    Only with a name in it: `--person` last, before an empty word or before
    another option, and `--person=` alone, name none, so no job is written
    that would stop at its first step (release 40b's outside review, item 7).
    """
    for at, option in enumerate(options):
        if option.startswith("--person=") and option != "--person=":
            return True
        if option == "--person" and at + 1 < len(options) and options[at + 1] and not options[at + 1].startswith("--"):
            return True
    return False


NOT_SAID = """No job script was written: say first who each row of your table is about.
The journey asks nothing, and run-journey.sh stops before any work unless its line says it.
If one patient can stand on several rows (visits, orders, results), name the column that says which
patient each row belongs to, after --, for example:

  .venv/bin/python scripts/job_script.py TABLE -- --person patient_no

Without it the twin keeps each column and the relations inside one row, but not a patient's rows
together: each patient's visits in order with their dates, what stays the same for one patient and the
effect of one row on the next are lost.

If every row is a different person, or no column says whose rows they are, say so instead:

  .venv/bin/python scripts/job_script.py --no-person TABLE
"""


def main(argv: "list[str] | None" = None) -> int:
    given = sys.argv[1:] if argv is None else list(argv)
    options: "list[str]" = []
    if "--" in given:
        options = given[given.index("--") + 1:]
        given = given[: given.index("--")]
    parser = argparse.ArgumentParser(prog="job_script", description=__doc__.split("\n")[0])
    parser.add_argument("table", nargs="?", default="")
    parser.add_argument("--rows", type=int, default=0)
    parser.add_argument("--columns", type=int, default=0)
    parser.add_argument("--folder", default="")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--no-person", action="store_true")
    args = parser.parse_args(given)
    if any(option == "--person" or option.startswith("--person=") for option in options) and not person_named(options):
        print("No job script was written: --person needs the name of the column that says which patient each row "
              "belongs to, for example -- --person patient_no.", file=sys.stderr)
        return 1
    if args.no_person and person_named(options):
        print("No job script was written: --no-person says no column names the person, and --person names one. "
              "Give one of the two.", file=sys.stderr)
        return 1
    if not args.no_person and not person_named(options):
        print(NOT_SAID, file=sys.stderr, end="")
        return 1
    if args.rows > 0 and args.columns > 0:
        sys.stdout.write(job_text(args.table or "TABLE.csv", args.folder, args.seed, args.rows, args.columns,
                                  None, False, options, args.no_person))
        return 0
    if not args.table:
        parser.error("give the table, or --rows and --columns")
    table = str(pathlib.Path(args.table).resolve())
    folder = str(pathlib.Path(args.folder).resolve()) if args.folder else ""
    glanced = reading.glance(table)
    if glanced is None:
        print("The table's size could not be read from its first lines (a workbook, a file of another system, or "
              "a file that cannot be read): give --rows and --columns instead.", file=sys.stderr)
        return 1
    sys.stdout.write(job_text(table, folder, args.seed, glanced.rows, glanced.columns, cells_of(glanced), True,
                              options, args.no_person))
    return 0


if __name__ == "__main__":
    sys.exit(main())
