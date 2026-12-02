#!/usr/bin/env python3
"""Run one CI shard of the suite as several pytest processes at once.

WHY THIS EXISTS. GitHub runs at most twenty jobs at once for this
repository's account, so a CI run cannot be shorter than the
runner-time it asks for divided by twenty. Run 46626005510 (release 39)
asked for 107 runner-hours, held all twenty slots from its ninth
minute to its 264th, and took 7 h 26 min, half of which its last job
spent waiting for a free slot. Splitting the suite into more jobs does
not shorten that: it asks for the same runner-time in smaller pieces.
What shortens it is the runner-time itself, and most of it was idle: a
Linux or Windows runner has four processors and the suite is serial,
so every job used one of them. Here a job's shard is split into LANES
lists by the same longest-first packing that splits the suite into
shards (`shards.lanes_of`), one pytest process takes each list, and the
processes run side by side: the same files and the same tests on the
same runner, in a fraction of the time.

WHAT IS UNCHANGED. Every file of the shard runs, in exactly one lane,
once. The lists are checked here to be a partition of the shard with
no lane empty (`shards.lane_problems`) before anything runs, and the
shard-coverage job proves the same split for every lane count CI
declares, against pytest's own collection. Each lane is an ordinary
pytest run of its files with the options this tool is given, so a
failing case fails its lane, a failing lane fails the job, and a lane
that cannot start fails it too.

WHAT A LANE HAS OF ITS OWN. Its own `--basetemp`, under the system's
temporary folder where pytest's default one lives, so no two processes
share, number or clean one temporary folder. Its output goes to a log
of its own that is printed whole, lane after lane, once every lane has
finished: one lane's log reads as one pytest run, never as two runs'
dots interleaved. The run's folder of logs and temporary folders is
removed once the logs are printed. A shard run in ONE lane is run as
before -- one process in the foreground, its output live -- with the
same options.

USAGE

    python tools/ci/lanes.py --of 5 --shard 2 --lanes 4 -- -p no:cacheprovider

Everything after `--` is handed to every lane's pytest before its
files. No network. The one subprocess per lane is
`<this interpreter> -m pytest`.
"""

import argparse
import pathlib
import shutil
import subprocess
import sys
import tempfile
import time

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import shards

# How often the waiting loop looks at the lanes, in seconds: it only
# decides how exactly a lane's finishing time is printed.
POLL_SECONDS = 2.0


def pytest_command():
    """The command each lane runs before its options and files."""
    return [sys.executable, "-m", "pytest"]


def lanes_folder(shard):
    """A new folder of this run's own for the lanes' logs and temporary folders.

    Made fresh under the system's temporary folder, where pytest's own
    default temporary folder lives, and never one that exists already:
    nothing another run or another job is using is emptied or shared.
    """
    return pathlib.Path(tempfile.mkdtemp(prefix=f"synthtwin-shard-{shard}-lanes-"))


def lanes_for(of, shard, lanes):
    """The shard's files and their split into ``lanes`` lists, from the weight table."""
    seconds, default = shards.load_weights()
    chosen = shards.plan(shards.collected_test_files(), seconds, default, of)[shard - 1]
    return chosen, shards.lanes_of(chosen, seconds, default, lanes)


def refusals(of, shard, chosen, split):
    """Why this shard cannot be run in these lanes, or nothing."""
    if not chosen:
        return [
            f"shard {shard} of {of} holds no test file. An empty list would hand "
            "pytest no arguments, and pytest with no arguments runs the WHOLE "
            "suite -- so an empty shard must stop here rather than quietly cost "
            f"{of} times what it should."
        ]
    return shards.lane_problems(chosen, split)


def run_lanes(options, split, folder):
    """Start one pytest per lane at once; return [(exit code, seconds, log path)].

    Every process is started before any is waited for, and every one is
    waited for even when another has failed. A process still running
    when this is interrupted is stopped before the interruption goes on.
    """
    started = []
    try:
        for index, files in enumerate(split):
            lane = index + 1
            log = folder / f"lane-{lane}.log"
            handle = log.open("wb")
            command = pytest_command() + list(options) + [
                "--basetemp",
                str(folder / f"lane-{lane}"),
            ] + list(files)
            process = subprocess.Popen(command, stdout=handle, stderr=subprocess.STDOUT)
            started = started + [(process, handle, log, time.monotonic())]
        finished = {}
        while len(finished) < len(started):
            for index, (process, handle, log, began) in enumerate(started):
                if index not in finished and process.poll() is not None:
                    handle.close()
                    finished[index] = (process.returncode, time.monotonic() - began, log)
            if len(finished) < len(started):
                time.sleep(POLL_SECONDS)
        return [finished[index] for index in range(len(started))]
    finally:
        for process, handle, _log, _began in started:
            if process.poll() is None:
                process.kill()
                process.wait()
            if not handle.closed:
                handle.close()


def main(argv=None):
    shards.line_endings_stay_plain()
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--of", type=int, required=True, help="how many shards")
    parser.add_argument("--shard", type=int, required=True, help="this job's shard (1-based)")
    parser.add_argument("--lanes", type=int, required=True, help="pytest processes at once")
    parser.add_argument("options", nargs="*", help="after --: options for every lane's pytest")
    arguments = parser.parse_args(argv)
    if not 1 <= arguments.shard <= arguments.of:
        print(f"shard {arguments.shard} is outside 1..{arguments.of}")
        return 2
    if arguments.lanes < 1:
        print(f"--lanes {arguments.lanes}: a shard is run in one lane or more")
        return 2

    chosen, split = lanes_for(arguments.of, arguments.shard, arguments.lanes)
    problems = refusals(arguments.of, arguments.shard, chosen, split)
    if problems:
        print(f"shard {arguments.shard} of {arguments.of} cannot be run in {arguments.lanes} lane(s):")
        for entry in problems:
            print(" -", entry)
        return 1

    seconds, default = shards.load_weights()
    print(
        f"shard {arguments.shard} of {arguments.of}: {len(chosen)} test files, "
        f"in {arguments.lanes} lane(s)"
    )
    for index, files in enumerate(split):
        print(
            f"lane {index + 1} of {arguments.lanes}: {len(files)} files, "
            f"{shards.projected(files, seconds, default):.0f} s projected"
        )
        for name in files:
            print(f"    {name}")
    sys.stdout.flush()

    if arguments.lanes == 1:
        return subprocess.call(pytest_command() + list(arguments.options) + list(chosen))

    folder = lanes_folder(arguments.shard)
    try:
        results = run_lanes(arguments.options, split, folder)
        for index, (code, took, log) in enumerate(results):
            print(
                f"\n===== lane {index + 1} of {arguments.lanes}: {len(split[index])} files, "
                f"exit code {code}, {took / 60:.1f} min ====="
            )
            sys.stdout.flush()
            sys.stdout.buffer.write(log.read_bytes())
            sys.stdout.buffer.flush()
    finally:
        # The logs are printed above and the temporary folders were the
        # lanes' own; nothing in the folder is read again.
        shutil.rmtree(folder, ignore_errors=True)
    print()
    failed = [index + 1 for index, (code, _took, _log) in enumerate(results) if code != 0]
    for index, (code, took, _log) in enumerate(results):
        print(f"lane {index + 1}: exit code {code} after {took / 60:.1f} min")
    if failed:
        print(
            f"lane(s) {', '.join(str(lane) for lane in failed)} of shard {arguments.shard} "
            "failed; each lane's own log is printed above, under its heading."
        )
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
