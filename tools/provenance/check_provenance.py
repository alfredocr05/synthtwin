"""Data-provenance guard for the synthtwin repository (plan D13).

Policy: no real data and no real-derived artifact ever enters the
repository. Test fixtures are produced by seeded neutral scripts committed
as code. A committed fixture file is allowed only if it is tiny and listed
in the fixture manifest (tools/provenance/fixture-manifest.json), which
binds: path -> generator script -> seed -> sha256 -> justification.

What this checker does:

1. Enumerates the repository tree. Inside a git repository it asks git for
   the tracked file list (``git ls-files``); if git is unavailable, or the
   repository has no tracked files yet (fresh clone before the first
   commit), it walks the directory tree instead, skipping ``.git``.
2. Fails on any data-format file (tabular, columnar, array, statistical-
   package, transport, database, spreadsheet, JSON/JSON Lines, YAML,
   XML, SQL dump, and archive forms; see DATA_SUFFIXES, YAML_SUFFIXES,
   and ARCHIVE_SUFFIXES below) that is not listed in the manifest
   allowlist. A tracked .json file is allowed only when it is one of
   the checker's known configuration files (KNOWN_CONFIG_JSON) or
   listed in the fixture manifest. A tracked .yaml/.yml file is allowed
   only when its exact path is on the checker's reviewed configuration
   list (KNOWN_CONFIG_YAML; see is_reviewed_yaml_configuration) or
   when listed in the fixture manifest; every other .json or YAML
   file -- including a new file placed inside .github/workflows/ -- is
   a violation until a maintainer lists it in a reviewed change.
3. For every fixture listed in the manifest -- whatever its extension --
   it re-runs the named generator script with the recorded seed and
   byte-compares the freshly produced output to the committed file. Any
   difference (forged header, edited bytes, substituted content) fails.
   It also checks the committed bytes against the recorded sha256 and
   enforces the "tiny" policy with a hard size cap.
4. Confines every manifest entry to reviewed repository code: fixture
   and generator paths must be repository-relative (no absolute paths,
   no ".." components), must stay inside the repository, and must be
   tracked by git once the repository has commits.

Generator convention (recorded here and in the manifest schema note):
a generator is invoked as

    python <generator-script> --seed <seed> --out <output-path>

and must write the complete fixture bytes to the output path. The same
seed must always produce the same bytes, on every platform. Generators
must not touch the network, start external programs, or load native
code. The checker runs every generator through
tools/provenance/guard_runner.py, which installs a Python audit hook
(sys.addaudithook) before the generator code runs; the hook blocks
imports of network/process/native-capability modules and the known
socket, process, and native-call audit events. That runner is a
best-effort in-process guard aligned with the project's documented
offline posture -- a guard, not a sandbox: a generator is
repository-reviewed code, and the CI checks are the authoritative
automated verification (from Phase 3's visibility flip, a mechanically
enforced merge requirement under the branch ruleset; see SECURITY.md's
activation record).

Exit codes: 0 = clean; 1 = policy violation (unlisted data file, byte
mismatch, oversized fixture, broken generator); 2 = the checker could not
run (missing or malformed manifest, unreadable tree).

This script uses only the Python standard library. Subprocess use is
permitted in tools/ (the D6 restriction applies to src/ only).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath, PureWindowsPath

# Hard cap enforcing the D13 "tiny" rule for committed fixtures, in bytes.
#
# RAISED FROM 100,000 ON 2026-08-28, and the reason is written here
# rather than left as a number somebody moved. The frozen reference
# vectors grew when the percentile ladder went from eleven rungs to a
# hundred and one -- the owner's ruling that statistical fidelity is
# the priority (R-P4-49) -- and the ladder is an INPUT to every vector,
# so a vector cannot pin a twin's bytes without carrying it.
#
# WHAT "TINY" IS FOR, and why this does not spend it. The rule exists
# to stop DATA being committed: a table, a sample, anything derived
# from somebody's rows. It is a supporting heuristic. The controls that
# actually carry that weight are untouched and are the ones CI runs:
# every committed fixture is listed in the manifest binding path to
# generating script to seed to SHA-256, the generator is re-run and the
# result byte-compared, and the makers import nothing from `src` and
# read no file. A vector is computed, reproducible and neutral, which
# is exactly what the heuristic was never aimed at.
#
# The alternatives were measured and refused. Dropping cases weakens
# the proof the vectors exist to give. Writing them without
# indentation fits today at 84KB and 99KB -- 939 bytes of headroom on
# the second, which the next case would spend -- and costs the
# readability of a diff, which is how a reviewer checks them.
#
# RAISED FROM 250,000 ON 2026-11-06, at batch 4p's merge of lane MPg
# (plan P4-D456) beside lane CHa2 (plan P4-D451), for the same reason:
# the chain oracle's vectors, `tests/reference/chain-oracle-vectors.json`,
# read 87,789 bytes on lane CHa2's branch and 244,533 on lane MPg's (the
# polish's and the implied slope's cases, frozen with their mutants), and
# the merged generator writes 251,749. Every other control above stands.
# A round figure the merged vectors fit under; the orchestrator may set
# another, or split the file, instead.
MAX_FIXTURE_BYTES = 300_000

# Seconds a single generator run may take before the checker gives up.
#
# RAISED FROM 120 ON 2026-12-14 (lane FIX-A1): after release 40j's push one
# GitHub runner stopped `tools/reference/make_chain_oracle_vectors.py` here,
# and the same job passed when it was run again. That generator takes 17 s
# of process time on the measuring Mac (the whole check 48 s), so the
# runner was at least seven times slower; it computes the chain oracle's
# cases in plain Python and grows with them. Five times the old limit
# leaves room for a loaded runner and still stops a generator that hangs,
# with this file's own message. The repository's test of the real tree
# gives the whole check three times this (tests/test_provenance.py).
GENERATOR_TIMEOUT_SECONDS = 600

# Data-format extensions that must never be committed without an
# allowlist entry (plan D13). Compared case-insensitively against the
# final extension of the file name.
DATA_SUFFIXES = {
    ".csv",
    ".tsv",
    ".parquet",
    ".xlsx",
    ".xls",
    ".feather",
    ".pkl",
    ".pickle",
    ".db",
    ".json",
    ".jsonl",
    ".ndjson",
    ".arrow",
    ".orc",
    ".avro",
    ".dta",
    ".sas7bdat",
    ".sav",
    ".zsav",
    ".rds",
    ".rdata",
    ".h5",
    ".hdf5",
    ".npz",
    ".npy",
    ".mat",
    ".mdb",
    ".accdb",
    ".ods",
    # XML exports and SQL dumps are text serializations of tables.
    ".xml",
    ".sql",
    # DuckDB and other single-file database stores.
    ".duckdb",
    ".ddb",
    ".db3",
    # dBase / shapefile attribute tables.
    ".dbf",
    # Statistical transport formats (SAS transport, SPSS portable).
    ".xpt",
    ".por",
}

# YAML is a structured, data-capable format. The only YAML files this
# repository may carry without a fixture-manifest entry are the exact
# reviewed configuration paths listed in KNOWN_CONFIG_YAML below.
# There is no directory-shaped exemption: a new YAML file anywhere --
# including one placed directly inside .github/workflows/ -- is
# treated as a data file until a maintainer adds its exact path to
# KNOWN_CONFIG_YAML in a reviewed change (review item R2-B7).
YAML_SUFFIXES = {
    ".yaml",
    ".yml",
}

# Tracked .json files that are known configuration files of this
# repository's own guard tooling. Any other tracked .json file is
# treated as a data file and needs a fixture-manifest entry.
KNOWN_CONFIG_JSON = {
    "tools/provenance/fixture-manifest.json",
    "tools/decontamination/attestation.json",
    # The KPI ledger: a hand-kept record of each phase's measured value
    # and its rule, read by tools/measurements/kpi_run.py and held by
    # tests/test_kpi_ledger_integrity.py. It holds counts, ratios, rule
    # text and the role map of the seeded fixture tables; no table, no
    # cell and nothing read from real data.
    "tests/kpi/ledger.json",
}

# Tracked YAML paths that are reviewed configuration files of this
# repository, named file by file. Every entry is one reviewed file
# that exists at the current head; growing this list is itself a
# reviewed change. A tracked YAML file at any other path needs a
# fixture-manifest entry or must not be committed.
KNOWN_CONFIG_YAML = {
    ".github/workflows/ci.yml",
    # The ready folder for Windows and its backup, built and rehearsed on
    # Windows runners (plan P4-D483, lane WIN): a workflow definition,
    # reviewed like ci.yml, holding no table.
    ".github/workflows/windows-bundle.yml",
}

ARCHIVE_SUFFIXES = {
    ".zip",
    ".tar",
    ".gz",
    ".tgz",
    ".bz2",
    ".tbz2",
    ".xz",
    ".txz",
    ".7z",
    ".rar",
    ".zst",
}

REQUIRED_ENTRY_KEYS = ("path", "generator", "seed", "sha256", "justification")


def file_suffix(relative_path: str) -> str:
    """Return the lowercased final extension of the path, or ''."""
    name = relative_path.rsplit("/", 1)[-1].lower()
    dot = name.rfind(".")
    if dot <= 0:
        return ""
    return name[dot:]


def is_data_format(relative_path: str) -> bool:
    """Return True if the path looks like a data-format or archive file.

    ``.json`` and YAML count as data formats here; ``check_tree``
    exempts only the known configuration files listed in
    KNOWN_CONFIG_JSON, the reviewed YAML configuration paths listed
    in KNOWN_CONFIG_YAML (is_reviewed_yaml_configuration), and paths
    listed in the fixture manifest.
    """
    suffix = file_suffix(relative_path)
    if not suffix:
        return False
    if (
        suffix in DATA_SUFFIXES
        or suffix in ARCHIVE_SUFFIXES
        or suffix in YAML_SUFFIXES
    ):
        return True
    # .sqlite, .sqlite3, .sqlitedb and friends all match here.
    return suffix.startswith(".sqlite")


def is_reviewed_yaml_configuration(relative_path: str) -> bool:
    """Return True only for a path listed in KNOWN_CONFIG_YAML.

    The YAML exemption is an explicit file list of reviewed
    configuration paths, never a directory rule (review item R2-B7).
    A YAML file at any other path -- elsewhere in the repository,
    elsewhere under .github/, nested below the workflow directory, or
    a NEW file placed directly inside .github/workflows/ -- gets no
    exemption until a maintainer adds its exact path to
    KNOWN_CONFIG_YAML in a reviewed change.
    """
    return relative_path in KNOWN_CONFIG_YAML


def git_tracked_files(root: Path) -> set[str] | None:
    """Return the set of git-tracked root-relative POSIX paths, or None.

    Returns None when the root is not a git repository, git cannot be
    run, or git tracks nothing yet (a fresh tree before the first
    commit). A non-None result means git tracking is authoritative for
    this root.
    """
    if not (root / ".git").exists():
        return None
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "ls-files", "-z"],
            capture_output=True,
            timeout=60,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if proc.returncode != 0:
        return None
    names = {
        n for n in proc.stdout.decode("utf-8", errors="replace").split("\0") if n
    }
    return names or None


def list_repository_files(root: Path) -> list[str]:
    """Enumerate repository files as sorted root-relative POSIX paths.

    Prefers ``git ls-files`` when the root is a git repository and git
    reports at least one tracked file. Falls back to a directory walk
    (skipping .git) when git is absent, fails, or tracks nothing yet --
    the walk is strictly more protective for a repository whose first
    commit has not happened.
    """
    tracked = git_tracked_files(root)
    if tracked is not None:
        return sorted(tracked)

    # Build/tool noise skipped only in this pre-commit fallback walk; the
    # authoritative post-commit enumeration is `git ls-files`, where the
    # .gitignore rules govern.
    noise = {".git", "__pycache__", ".venv", "venv", ".pytest_cache",
             ".mypy_cache", ".ruff_cache", "dist", "build", "wheelhouse"}
    collected: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in dirnames
            if d not in noise and not d.endswith(".egg-info")
        ]
        for filename in filenames:
            full = Path(dirpath) / filename
            collected.append(full.relative_to(root).as_posix())
    return sorted(collected)


def sha256_of_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def load_manifest(manifest_path: Path) -> tuple[list[dict], list[str]]:
    """Load and validate the fixture manifest.

    Returns (entries, errors). A non-empty error list means the manifest
    itself is unusable and the checker must stop with exit code 2.
    """
    errors: list[str] = []
    if not manifest_path.is_file():
        errors.append(
            "The fixture manifest is missing. Expected it at: "
            + str(manifest_path)
            + ". Every synthtwin checkout must contain this file; restore it "
            "from version control."
        )
        return [], errors

    try:
        raw = manifest_path.read_text(encoding="utf-8")
        document = json.loads(raw)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        errors.append(
            "The fixture manifest could not be read as JSON: "
            + str(manifest_path)
            + " ("
            + str(exc)
            + "). Fix the file so it is valid JSON, or restore it from "
            "version control."
        )
        return [], errors

    if not isinstance(document, dict) or "fixtures" not in document:
        errors.append(
            "The fixture manifest must be a JSON object with a 'fixtures' "
            "list. File: " + str(manifest_path)
        )
        return [], errors

    fixtures = document["fixtures"]
    if not isinstance(fixtures, list):
        errors.append(
            "The 'fixtures' field in the manifest must be a list. File: "
            + str(manifest_path)
        )
        return [], errors

    entries: list[dict] = []
    for index, entry in enumerate(fixtures):
        label = "fixtures[" + str(index) + "]"
        if not isinstance(entry, dict):
            errors.append(
                label + " in the manifest is not a JSON object. Every entry "
                "must have the keys: " + ", ".join(REQUIRED_ENTRY_KEYS) + "."
            )
            continue
        missing = [k for k in REQUIRED_ENTRY_KEYS if k not in entry]
        if missing:
            errors.append(
                label + " is missing required key(s): " + ", ".join(missing)
                + ". Every entry must have: " + ", ".join(REQUIRED_ENTRY_KEYS)
                + "."
            )
            continue
        problems = []
        if not isinstance(entry["path"], str) or not entry["path"]:
            problems.append("'path' must be a non-empty repository-relative path")
        if not isinstance(entry["generator"], str) or not entry["generator"]:
            problems.append(
                "'generator' must be a non-empty repository-relative path to "
                "the script that rebuilds this fixture"
            )
        if not isinstance(entry["seed"], int) or isinstance(entry["seed"], bool):
            problems.append("'seed' must be an integer")
        sha = entry["sha256"]
        if (
            not isinstance(sha, str)
            or len(sha) != 64
            or any(c not in "0123456789abcdef" for c in sha.lower())
        ):
            problems.append("'sha256' must be a 64-character hex digest")
        if not isinstance(entry["justification"], str) or not entry[
            "justification"
        ].strip():
            problems.append(
                "'justification' must be a written sentence explaining why "
                "this fixture is committed"
            )
        if problems:
            errors.append(label + " is invalid: " + "; ".join(problems) + ".")
            continue
        entries.append(entry)

    return entries, errors


def manifest_path_problem(value: str) -> str | None:
    """Lexically reject a manifest path that could leave the repository.

    Returns a short reason string for an absolute path (POSIX or
    Windows form) or a path containing a ".." component, and None for a
    plain repository-relative path.
    """
    normalized = value.replace("\\", "/")
    if (
        PurePosixPath(normalized).is_absolute()
        or PureWindowsPath(value).is_absolute()
        or normalized.startswith("//")
    ):
        return "is an absolute path"
    if ".." in PurePosixPath(normalized).parts:
        return "contains a '..' component"
    return None


def entry_containment_problems(
    root: Path, tracked: set[str] | None, entry: dict
) -> list[str]:
    """Confine one manifest entry to reviewed repository code.

    Checks the fixture path and the generator path: both must be
    repository-relative (no absolute form, no ".." component), must
    resolve to a location inside ``root``, and -- when ``tracked`` is a
    set of git-tracked paths -- must be tracked by git. Returns one
    plain-language violation message per problem.
    """
    problems: list[str] = []
    for field, label in (("path", "fixture path"), ("generator", "generator path")):
        value = entry[field]
        reason = manifest_path_problem(value)
        if reason is None and not (root / value).resolve().is_relative_to(root):
            reason = "points outside the repository"
        if reason is None and tracked is not None and value not in tracked:
            reason = "is not tracked by git"
        if reason is not None:
            problems.append(
                "The manifest entry for fixture '" + entry["path"] + "' has a "
                + label + " that " + reason + ": " + value + ". Fixture and "
                "generator paths must be written relative to the repository "
                "root, must stay inside the repository, and must be tracked "
                "by git once the repository has commits, so the checker only "
                "ever reads and runs reviewed repository files. Fix the "
                "manifest entry."
            )
    return problems


def rebuild_fixture(root: Path, entry: dict) -> tuple[bytes | None, str | None]:
    """Run the entry's generator with its seed; return (bytes, error).

    The generator is never run directly: it is started through the
    best-effort guard runner (tools/provenance/guard_runner.py), which
    installs a Python audit hook before the generator code runs. The
    hook blocks imports of network/process/native-capability modules
    (socket, ctypes, subprocess, and their low-level relatives) and
    stops the known socket, process-creation, and native-call audit
    events. This is a best-effort in-process guard aligned with the
    project's documented offline posture -- a guard, not a sandbox: a
    generator is repository-reviewed code, and the CI checks are the
    authoritative automated verification (a standing rule
    until Phase 3's visibility flip, and a mechanically enforced merge
    requirement from it). The runner exists to catch mistakes early and loudly.
    """
    generator = root / entry["generator"]
    if not generator.is_file():
        return None, (
            "The generator script listed for fixture '" + entry["path"]
            + "' does not exist: " + entry["generator"]
            + ". Restore the script or correct the manifest entry."
        )

    guard_runner = Path(__file__).resolve().parent / "guard_runner.py"
    if not guard_runner.is_file():
        return None, (
            "The best-effort guard runner that must wrap every generator "
            "run is missing: " + str(guard_runner) + ". Restore it from "
            "version control."
        )

    with tempfile.TemporaryDirectory(prefix="synthtwin-provenance-") as tmp:
        out_path = os.path.join(tmp, os.path.basename(entry["path"]))
        command = [
            sys.executable,
            str(guard_runner),
            str(generator),
            "--seed",
            str(entry["seed"]),
            "--out",
            out_path,
        ]
        try:
            proc = subprocess.run(
                command,
                cwd=str(root),
                capture_output=True,
                timeout=GENERATOR_TIMEOUT_SECONDS,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return None, (
                "The generator for fixture '" + entry["path"] + "' ran longer "
                "than " + str(GENERATOR_TIMEOUT_SECONDS) + " seconds and was "
                "stopped. Fixture generators must be quick; simplify the "
                "script: " + entry["generator"]
            )
        except OSError as exc:
            return None, (
                "The generator for fixture '" + entry["path"] + "' could not "
                "be started (" + str(exc) + "). Check that Python can run "
                "the script: " + entry["generator"]
            )
        if proc.returncode != 0:
            stderr_tail = proc.stderr.decode("utf-8", errors="replace")[-500:]
            return None, (
                "The generator for fixture '" + entry["path"] + "' exited "
                "with an error (exit code " + str(proc.returncode) + "). "
                "Script: " + entry["generator"] + ". Error output: "
                + stderr_tail.strip()
            )
        if not os.path.isfile(out_path):
            return None, (
                "The generator for fixture '" + entry["path"] + "' finished "
                "but wrote nothing to the requested output path. Generators "
                "must write the fixture bytes to the path given by --out. "
                "Script: " + entry["generator"]
            )
        with open(out_path, "rb") as handle:
            return handle.read(), None


def check_tree(root: Path, manifest_path: Path) -> tuple[list[str], list[str]]:
    """Run every provenance check. Returns (violations, setup_errors)."""
    violations: list[str] = []

    root = root.resolve()
    entries, setup_errors = load_manifest(manifest_path)
    if setup_errors:
        return [], setup_errors

    allowlisted_paths = {entry["path"] for entry in entries}
    tracked = git_tracked_files(root)

    # Check 1: no data-format file outside the allowlist. A .json file
    # is additionally exempt when it is one of the checker's known
    # configuration files, and a YAML file is additionally exempt only
    # when its exact path is on the reviewed configuration list.
    for relative in list_repository_files(root):
        if not is_data_format(relative):
            continue
        if relative in allowlisted_paths:
            continue
        suffix = file_suffix(relative)
        if suffix in YAML_SUFFIXES:
            if is_reviewed_yaml_configuration(relative):
                continue
            violations.append(
                "Found a tracked YAML file that is not one of this "
                "repository's reviewed configuration files and is not on "
                "the fixture allowlist: " + relative + ". The only exempt "
                "YAML paths are named file by file in KNOWN_CONFIG_YAML "
                "inside the checker (currently: "
                + ", ".join(sorted(KNOWN_CONFIG_YAML)) + "); every other "
                "YAML file -- including a new file placed inside "
                ".github/workflows/ -- can carry real-derived tables, "
                "schemas, or profiles, so it is treated as a data file. A "
                "new configuration file must be added to that list in a "
                "reviewed change. If this file is a legitimate, tiny test "
                "fixture built by a seeded script, add an entry for it to "
                + manifest_path.name
                + " (path, generator, seed, sha256, justification). "
                "Otherwise delete the file before committing."
            )
            continue
        if suffix == ".json":
            if relative in KNOWN_CONFIG_JSON:
                continue
            violations.append(
                "Found a tracked JSON file that is neither a known "
                "configuration file of this repository's tooling nor on the "
                "fixture allowlist: " + relative + ". JSON files can carry "
                "real-derived tables or profiles, so they are treated as "
                "data files. If this file is a legitimate, tiny test "
                "fixture built by a seeded script, add an entry for it to "
                + manifest_path.name
                + " (path, generator, seed, sha256, justification). "
                "Otherwise delete the file before committing."
            )
            continue
        violations.append(
            "Found a data file that is not on the fixture allowlist: "
            + relative
            + ". Real or unexplained data files may never be committed "
            "to this repository. If this file is a legitimate, tiny test "
            "fixture built by a seeded script, add an entry for it to "
            + manifest_path.name
            + " (path, generator, seed, sha256, justification). "
            "Otherwise delete the file before committing."
        )

    # Check 2: every listed fixture is confined to reviewed repository
    # code, present, tiny, hash-correct, and byte-identical to what its
    # generator produces from its seed.
    for entry in entries:
        containment_problems = entry_containment_problems(root, tracked, entry)
        if containment_problems:
            violations.extend(containment_problems)
            continue

        fixture_path = root / entry["path"]
        if not fixture_path.is_file():
            violations.append(
                "The manifest lists a fixture that does not exist: "
                + entry["path"]
                + ". Either restore the file or remove its manifest entry."
            )
            continue

        size = fixture_path.stat().st_size
        if size > MAX_FIXTURE_BYTES:
            violations.append(
                "The fixture '" + entry["path"] + "' is " + str(size)
                + " bytes, which is larger than the allowed maximum of "
                + str(MAX_FIXTURE_BYTES) + " bytes. Committed fixtures must "
                "be tiny; shrink the fixture or build it at test time "
                "instead of committing it."
            )
            continue

        actual_sha = sha256_of_file(fixture_path)
        if actual_sha != entry["sha256"].lower():
            violations.append(
                "The fixture '" + entry["path"] + "' does not match the "
                "sha256 recorded in the manifest. Recorded: "
                + entry["sha256"] + ". Actual: " + actual_sha + ". Either "
                "the file was changed without updating the manifest, or the "
                "file was replaced. Rebuild the fixture with its generator "
                "and update the manifest entry to match."
            )
            continue

        produced, error = rebuild_fixture(root, entry)
        if error is not None:
            violations.append(error)
            continue
        committed = fixture_path.read_bytes()
        if produced != committed:
            violations.append(
                "The committed fixture '" + entry["path"] + "' is NOT what "
                "its generator produces. Running '" + entry["generator"]
                + "' with seed " + str(entry["seed"]) + " gave "
                + str(len(produced or b"")) + " bytes that differ from the "
                + str(len(committed)) + " committed bytes. This means the "
                "committed file was edited by hand or substituted, which the "
                "provenance policy forbids. Rebuild the file by running: "
                "python " + entry["generator"] + " --seed "
                + str(entry["seed"]) + " --out " + entry["path"]
                + " and commit that output, or investigate where the "
                "committed bytes came from."
            )

    return violations, []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="check_provenance",
        description=(
            "synthtwin data-provenance guard: verifies that no data-format "
            "file is committed without a fixture-manifest entry, and that "
            "every listed fixture is byte-identical to what its seeded "
            "generator script produces."
        ),
    )
    default_root = Path(__file__).resolve().parents[2]
    parser.add_argument(
        "--root",
        type=Path,
        default=default_root,
        help="repository root to check (default: this checkout)",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        default=None,
        help=(
            "path to fixture-manifest.json (default: "
            "tools/provenance/fixture-manifest.json under the root)"
        ),
    )
    args = parser.parse_args(argv)

    root = args.root.resolve()
    if not root.is_dir():
        print(
            "ERROR: the repository root to check does not exist or is not a "
            "directory: " + str(root),
            file=sys.stderr,
        )
        return 2

    manifest_path = args.manifest
    if manifest_path is None:
        manifest_path = root / "tools" / "provenance" / "fixture-manifest.json"
    manifest_path = manifest_path.resolve()

    violations, setup_errors = check_tree(root, manifest_path)

    if setup_errors:
        for message in setup_errors:
            print("ERROR: " + message, file=sys.stderr)
        return 2

    if violations:
        for message in violations:
            print("PROVENANCE VIOLATION: " + message, file=sys.stderr)
        print(
            "\nProvenance check FAILED with " + str(len(violations))
            + " problem(s). Nothing may be pushed until every problem above "
            "is fixed.",
            file=sys.stderr,
        )
        return 1

    print(
        "Provenance check passed: no unlisted data-format files; every "
        "manifest fixture matches its generator output."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
