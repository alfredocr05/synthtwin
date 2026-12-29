"""The dependency introduction (plans P1-D2, D5, P4-D409 and P4-D410).

Every floor is declared in four files -- the package's own metadata and
the three lock inputs -- and a floor that is declared in one place and
tested in another is not a tested floor at all. This file fails if they
ever drift apart, if a runtime dependency appears that no plan
authorized, if a library this landing does not adopt (plan P4-D410)
enters any requirement file, and if a lock was compiled for another
Python than the floor the package declares.
"""

import ast
import pathlib
import re

import pytest

REPO = pathlib.Path(__file__).resolve().parent.parent

# Exactly the runtime dependencies the ratified plans authorize, each
# with the zone it may run in (plan P4-D409 part 2; the offline scanner
# holds each to its enumerated names): pandas by Phase 1 (plan P1-D2),
# zone R, reduced to `read_csv` and its own string storage; numpy by
# Phase 2 (plan P2-D8), zone G, reduced to the one random stream the
# generator draws from -- its REDUCTIONS made published statistics depend
# on row order at Phase 1 review round 1, so no published statistic
# comes from one; pyarrow (zone R, the reader and text held as exact
# bytes) and scipy (zone D's search side and zone P) by the December
# library set (plans P4-D409 and P4-D410); pyreadstat (zone R, the reader
# of SAS, Stata and SPSS files) by lane FORMATS, the native formats the
# owner brought forward on 2026-11-23 (plan P4-D409 part 1 named it).
AUTHORIZED = {"numpy", "pyarrow", "scipy", "pandas", "pyreadstat"}

# The one OPTIONAL dependency (plan P4-D409 part 4, the owner's "Yes,
# gated" of 2026-10-19): numba compiles the audited polish kernel and
# nothing else, and has no wheel for Intel Macs, which its marker leaves
# out. The extra's name, the floor and the marker are pinned here.
OPTIONAL = {"polish": ("numba", "0.68.0")}
NO_INTEL_MAC = "sys_platform != 'darwin' or platform_machine != 'x86_64'"

# The TEST-ONLY libraries (zone P): openpyxl reads a twin workbook
# independently (owner ruling 2026-09-15), statsmodels and scikit-learn
# cross-check the analyst kit (plan P4-D409). src/ never imports them.
TEST_ONLY = {"openpyxl", "statsmodels", "scikit-learn"}

# The development and build tools of plan D5.
TOOLS = {"pytest", "ruff", "mypy", "build", "hatchling", "twine"}

# THE FLOOR PYTHON (owner Q1 of 2026-10-19: "3.11 and later"). Every lock
# is compiled for it, because a universal lock compiled for a newer
# Python leaves the floor's interpreter without a pin.
FLOOR_PYTHON = "3.11"

# The libraries this landing does not adopt (plan P4-D410). Six of them
# plan P4-D409 measured and did not adopt; pyreadstat, which P4-D409
# part 1 held back for the native-format stretch, entered with lane
# FORMATS and is in AUTHORIZED. None may appear in any requirement file
# today, as a root or in a compiled closure.
NOT_ADOPTED = {
    "lifelines",
    "polars",
    "duckdb",
    "python-calamine",
    "xlsxwriter",
    "networkx",
}

INPUTS = ("requirements-dev.in", "requirements-install.in", "requirements-min.in")
LOCKS = ("requirements-dev.lock", "requirements-install.lock", "requirements-min.lock")


def _pyproject_text() -> str:
    # Read as text rather than with a TOML parser, as it always was: the
    # checks below compare the declared strings themselves.
    return (REPO / "pyproject.toml").read_text(encoding="utf-8")


def _block(text: str, opening: str) -> str:
    start = text.index(opening)
    return text[start : text.index("]", start)]


def _declared_floors() -> dict:
    floors = {}
    for piece in _block(_pyproject_text(), "dependencies = [").split('"')[1::2]:
        name, _, bound = piece.partition(">=")
        floors[name.strip()] = bound.strip()
    return floors


def _requirement_lines(name: str) -> "list[str]":
    """The requirement lines of one input file, comments and options left out."""
    found = []
    for raw in (REPO / name).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and not line.startswith(("#", "-")):
            found += [line]
    return found


def _minimum_pins() -> dict:
    """The versions the `minimums` CI job actually installs."""
    pins = {}
    for line in _requirement_lines("requirements-min.in"):
        name, _, pinned = line.partition("==")
        pins[name.strip()] = pinned.strip()
    return pins


def _lock_pins(name: str) -> dict:
    """The exact versions a compiled lock pins, by package name.

    A package the lock splits by Python (numpy 2.4.6 on 3.11, 2.5 on
    3.12 and later) keeps every version, in the order the lock writes
    them.
    """
    pins: dict = {}
    text = (REPO / name).read_text(encoding="utf-8")
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(("#", "-")):
            continue
        head = line.split(" ")[0]
        package, sep, version = head.partition("==")
        if sep:
            pins[package.strip()] = pins.get(package.strip(), []) + [version.strip()]
    return pins


def _lock_markers(name: str) -> dict:
    """Each pinned line's environment marker, by package and version."""
    markers = {}
    text = (REPO / name).read_text(encoding="utf-8")
    for raw in text.splitlines():
        if raw.startswith((" ", "#", "-")) or "==" not in raw:
            continue
        line = raw.rstrip(" \\")
        requirement, _, marker = line.partition(" ; ")
        markers[requirement.strip()] = marker.strip()
    return markers


def test_the_minimum_lock_pins_the_declared_floors() -> None:
    # Review item P1-R2-F8: the input file kept the floors while the
    # LOCK -- the file the job installs -- could be regenerated at newer
    # versions, so a regression against the advertised floors merged
    # with the minimums job green.
    declared = _declared_floors()
    pinned = _lock_pins("requirements-min.lock")
    for name, bound in declared.items():
        assert pinned.get(name) == [bound], (
            f"requirements-min.lock installs {name}=={pinned.get(name)}, "
            f"but the declared floor is {bound}. The job would then test "
            "a version the package does not claim to support at its "
            "lower bound."
        )


def test_the_job_installs_exactly_the_declared_floors() -> None:
    # Review item P1-R1-F11: the drift check read requirements-dev.in
    # while the job installed requirements-min.lock, so the two could
    # part company with every test still green.
    declared = _declared_floors()
    pinned = _minimum_pins()
    for name, bound in declared.items():
        assert name in pinned, (
            f"{name} declares a floor of {bound} but the minimums job "
            "does not install it, so the floor is not tested at all"
        )
        assert pinned[name] == bound, (
            f"{name} declares >={bound} in pyproject.toml but the "
            f"minimums job installs =={pinned[name]}"
        )


def _input_floors(name: str) -> dict:
    """Each requirement's lower bound in one input file, its marker set aside."""
    floors = {}
    for line in _requirement_lines(name):
        requirement = line.partition(";")[0].strip()
        for separator in (">=", "=="):
            if separator in requirement:
                package, _, bound = requirement.partition(separator)
                floors[package.strip()] = bound.strip()
                break
    return floors


def test_only_the_authorized_runtime_dependencies_exist() -> None:
    assert set(_declared_floors()) == AUTHORIZED, (
        "a runtime dependency outside the plan's authorization appeared; "
        "each one needs a written justification reviewed adversarially "
        "(plan D5) and its zone (plan P4-D409)"
    )


def test_every_declared_floor_is_repeated_in_every_input_file() -> None:
    """The floors in pyproject.toml, requirements-dev.in, -install.in and -min.in agree.

    One floor, four files: the package's metadata, the development lock's
    input, the institutional install's input and the minimums job's pins.
    A floor raised in one of them and left in another is a version
    somebody is promised and nobody installs.
    """
    declared = _declared_floors()
    for name in INPUTS:
        inputs = _input_floors(name)
        for package, bound in declared.items():
            assert package in inputs, (
                f"{package} is a runtime dependency but is missing from "
                f"{name}, so the floor installed from it is not the floor "
                "the package declares"
            )
            assert inputs[package] == bound, (
                f"{package} declares >={bound} in pyproject.toml but "
                f"{inputs[package]} in {name}"
            )


def test_the_floor_check_would_notice_a_drifted_floor() -> None:
    """The comparison above, shown failing on a floor moved in one file."""
    declared = _declared_floors()
    drifted = dict(_input_floors("requirements-install.in"))
    drifted["numpy"] = "2.5.4"
    assert drifted["numpy"] != declared["numpy"]
    assert {k: v for k, v in drifted.items() if k in declared} != declared


def test_the_optional_polish_extra_is_numba_alone_and_leaves_intel_macs_out() -> None:
    """numba is optional, gated, and absent where no wheel exists (plan P4-D409 part 4)."""
    text = _pyproject_text()
    assert "[project.optional-dependencies]" in text
    for extra, (package, floor) in OPTIONAL.items():
        block = _block(text, f"{extra} = [")
        entries = block.split('"')[1::2]
        assert entries == [f"{package}>={floor} ; {NO_INTEL_MAC}"], entries
        dev = [line for line in _requirement_lines("requirements-dev.in") if line.startswith(package)]
        assert dev == [f"{package}>={floor} ; {NO_INTEL_MAC}"], (
            f"requirements-dev.in must repeat the {extra} extra's floor and marker"
        )
        assert package not in _input_floors("requirements-install.in"), (
            f"{package} enters the institutional install only when its gate is "
            "proved and the plan says so (lanes MPn and DEP-2)"
        )
        markers = _lock_markers("requirements-dev.lock")
        assert markers.get(f"{package}=={floor}") is not None, (
            f"the development lock must pin {package}=={floor}"
        )
        assert "darwin" in markers[f"{package}=={floor}"]
    assert "numba" not in set(_declared_floors()), "numba is never a hard dependency"


def test_the_requirement_files_name_exactly_the_december_set() -> None:
    """No library this landing does not adopt enters any requirement file.

    The roots are counted file by file; the compiled closures are read
    for the libraries this landing does not adopt (NOT_ADOPTED: lifelines
    above all, which pulls matplotlib and a source-only package, and
    pyreadstat, which waits for the native-format stretch's decision).
    """
    optional = {package for package, _ in OPTIONAL.values()}
    assert _roots("requirements-dev.in") == AUTHORIZED | optional | TEST_ONLY | TOOLS
    assert _roots("requirements-min.in") == AUTHORIZED | {"pytest"}
    for name in LOCKS:
        pinned = set(_lock_pins(name))
        assert not pinned & NOT_ADOPTED, (
            f"{name} pins {sorted(pinned & NOT_ADOPTED)}, which this landing "
            "does not adopt (plan P4-D410)"
        )
    assert not set(_lock_pins("requirements-install.lock")) & (TEST_ONLY | optional), (
        "a test-only or optional library reached the institutional install"
    )


def test_the_lock_still_carries_the_wheel_only_rule() -> None:
    # The rule has to live in the lock itself, because a consumer that
    # omits the option on the command line must still be refused source
    # archives (plan D5). A newer resolver drops the line on
    # regeneration, so this is a standing check, not a formality.
    for name in LOCKS:
        text = (REPO / name).read_text(encoding="utf-8")
        assert "\n--only-binary :all:\n" in text, name


def test_every_lock_is_compiled_for_the_floor_python() -> None:
    """Each lock's own header names the floor Python it was resolved for."""
    for name in LOCKS:
        header = (REPO / name).read_text(encoding="utf-8").splitlines()[1]
        assert "--universal" in header and "--generate-hashes" in header, header
        assert f"--python-version {FLOOR_PYTHON} " in header, (
            f"{name} was compiled for another Python than the floor "
            f"{FLOOR_PYTHON}: {header}"
        )


def test_the_lock_pins_the_runtime_dependencies_with_hashes() -> None:
    text = (REPO / "requirements-dev.lock").read_text(encoding="utf-8")
    for name in AUTHORIZED | TEST_ONLY:
        assert f"\n{name}==" in text, f"{name} is not pinned in the lock"
    assert text.count("--hash=sha256:") > 100


def test_the_install_lock_covers_the_runtime_closure() -> None:
    # The file a user on a locked-down machine installs from (plan D5),
    # and the file the offline bundle is built from (plan P4-D409).
    install = REPO / "requirements-install.lock"
    assert install.is_file(), (
        "the hash-pinned runtime install file is part of this phase: it "
        "is what SECURITY.md names as the supported institutional "
        "install path"
    )
    text = install.read_text(encoding="utf-8")
    assert "--only-binary :all:" in text
    for name in AUTHORIZED:
        assert f"\n{name}==" in text, f"{name} is not in the install closure"
    assert "\nnumpy==" in text, (
        "numpy must still be pinned in the closure: the generator draws "
        "its one random stream from it and pandas requires it as well"
    )


def test_the_floor_python_installs_exactly_the_declared_floors() -> None:
    """On 3.11 the install lock pins each runtime library at its floor.

    numpy and scipy split by Python (their newest releases need 3.12):
    the line the floor Python reads must be the floor itself, so the
    minimums job and an institutional install on 3.11 run the same
    versions.
    """
    declared = _declared_floors()
    markers = _lock_markers("requirements-install.lock")
    for name, bound in declared.items():
        marker = markers.get(f"{name}=={bound}")
        assert marker is not None, f"the install lock never pins {name}=={bound}"
        assert marker in ("", "python_full_version < '3.12'"), (name, marker)


def _roots(name: str) -> set:
    """The packages a requirement INPUT names directly."""
    roots = set()
    for line in _requirement_lines(name):
        requirement = line.partition(";")[0].strip()
        for separator in (">=", "==", "<=", "~=", "<", ">"):
            if separator in requirement:
                roots.add(requirement.split(separator)[0].strip())
                break
        else:
            roots.add(requirement)
    return roots


def test_the_install_input_names_exactly_the_authorized_roots() -> None:
    # Review item P1-R4-F5: numpy was removed as a root, but nothing
    # stopped it -- or anything else -- coming back. A root here is a
    # package the institutional install requires by name, whatever
    # another library happens to depend on.
    assert _roots("requirements-install.in") == AUTHORIZED, (
        "the institutional install must require exactly the runtime "
        "dependencies the package declares; anything else is a package "
        "installed on a user's machine that no plan authorizes"
    )


def test_python_floor_matches_the_supported_matrix() -> None:
    assert f'requires-python = ">={FLOOR_PYTHON}"' in _pyproject_text()


def test_every_page_states_the_floor_python() -> None:
    """A page that states a Python floor states the package's own.

    Skeptic 1 of lane DEP-1 found CONTRIBUTING.md still asking for
    Python >= 3.10 after the floor moved to 3.11 (plan P4-D410).
    """
    stated = {}
    for name in (
        "README.md", "docs/TECHNICAL.md", "CONTRIBUTING.md", "SECURITY.md", "AGENTS.md", "CLAUDE.md"
    ):
        text = (REPO / name).read_text(encoding="utf-8")
        stated[name] = re.findall(r"Python >= (3\.\d+)", text) + re.findall(
            r"Python (3\.\d+) (?:or|and) later", text
        )
        # The physician's page writes the range it runs on: `Python 3.11 to 3.14`.
        stated[name] += re.findall(r"Python (3\.\d+) to 3\.\d+", text)
    assert stated["CONTRIBUTING.md"], "CONTRIBUTING.md no longer states the floor"
    assert stated["README.md"], "README.md no longer says which Python is needed"
    for name, versions in sorted(stated.items()):
        assert set(versions) <= {FLOOR_PYTHON}, (name, versions)


def test_the_brief_claims_byte_equality_only_on_the_tested_matrix() -> None:
    """CLAUDE.md names the systems and Pythons CI checks, and no more.

    The Codex review of lane DEP-1: the brief said the reference vectors
    CI checks "on every system and Python" made the bytes equal "on every
    platform", while the matrix runs Ubuntu and Windows under 3.11 to
    3.14 and macOS under 3.14 alone. The sentence now names the matrix
    the workflow holds, read from the workflow itself.
    """
    workflow = (REPO / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    matrix = workflow.split("      matrix:\n        os: [ubuntu-latest, windows-latest]\n", 1)
    assert len(matrix) == 2, "the test job's matrix moved; read it again here"
    block = matrix[1].split("    runs-on:", 1)[0]
    full = re.findall(r'"(3\.\d+)"', block.split("include:", 1)[0])
    mac = set(re.findall(r'"os": "macos-latest", "python-version": "(3\.\d+)"', block))
    assert full and mac, (full, mac)
    brief = " ".join((REPO / "CLAUDE.md").read_text(encoding="utf-8").split())
    assert "on every platform" not in brief
    assert "on every system and Python" not in brief
    stated = (
        "Ubuntu and Windows under Python " + full[0] + " to " + full[-1] + ", "
        "macOS under Python " + " and ".join(sorted(mac)) + " - and is never "
        "promised beyond the cells it tests"
    )
    assert stated in brief, stated


# -- pandas' string storage, set by the reader itself (plan P4-D410) ----


def test_the_reader_sets_pandas_string_storage_itself(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """read_table chooses Python strings whatever else is installed, before it reads.

    With pyarrow merely installed -- and it is a runtime dependency now --
    pandas 3 stores `dtype=str` text in pyarrow on its own ("auto"), and
    read_table took 19 % longer at 500,000 rows (plan P4-D410). The
    option is put back to pandas' own default first, so the line that
    sets it is what this sees, and pandas' option context restores the
    process's setting afterwards. Every call of pandas' reader records
    the storage in force when it is made: a setting written after the
    checking pass (skeptic 1 of lane DEP-1 moved it to just before the
    result is built) leaves the first read of every process under
    "auto" and is red here.
    """
    import pandas

    from synthtwin import reading

    seen: "list[str]" = []
    original = pandas.read_csv

    def recording(*args: object, **kwargs: object) -> object:
        nonlocal seen
        seen += [pandas.get_option("mode.string_storage")]
        return original(*args, **kwargs)

    monkeypatch.setattr(reading.pandas, "read_csv", recording)
    table = tmp_path / "clinic.csv"
    table.write_text("age,ward\n41,north\n52,south\n", encoding="utf-8", newline="\n")
    with pandas.option_context("mode.string_storage", "auto"):
        read = reading.read_table(str(table))
        assert pandas.get_option("mode.string_storage") == "python"
        frame = original(table, dtype=str)
        assert frame["ward"].dtype.storage == "python"
    assert seen and set(seen) == {"python"}, seen
    assert read.columns[1] == ["north", "south"]


# -- the TEST-ONLY cross-check reader -----------------------------------
#
# openpyxl is not a dependency of synthtwin and `src` imports it
# nowhere: it exists in the SUITE as a second opinion, so that a fault
# in synthtwin's own workbook reader cannot hide behind itself. CI's
# `minimums` cell installs the declared floors and then the wheel with
# `--no-deps`, so it is absent there, and a test that goes red on its
# absence tells CI the product is broken when it is not. The answer is
# that it is named in ONE place, which skips and says why; these two
# tests hold that. (2026-09-20: twenty-five cases were red on
# `minimums`, from twenty-three `importorskip` copies and two bare
# imports.)
CROSS_CHECK_READER = "openpyxl"
NAMES_IT = "tests/crosscheck.py"
# The one other file allowed to name it, with the reason. It is a
# maintainer measurement driver run BY HAND, no test loads it, and a
# pytest helper has no business inside `tools/`; on a floors-only
# environment it simply cannot run, which is the right answer for it.
NAMES_IT_TOO = {
    "tools/measurements/kpi_datetime_speed.py":
        "a measurement driver run by hand; no test imports it",
}


def _files_naming_the_reader() -> "set[str]":
    """Every file of tests/ and tools/ that IMPORTS or asks for openpyxl."""
    naming = set()
    for folder in ("tests", "tools"):
        for path in sorted((REPO / folder).rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            relative = path.relative_to(REPO).as_posix()
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                named = []
                if isinstance(node, ast.Import):
                    named = [alias.name for alias in node.names]
                elif isinstance(node, ast.ImportFrom):
                    named = [node.module or ""]
                elif isinstance(node, ast.Call):
                    named = [
                        argument.value
                        for argument in node.args
                        if isinstance(argument, ast.Constant)
                        and isinstance(argument.value, str)
                    ]
                if any(
                    name == CROSS_CHECK_READER
                    or name.startswith(CROSS_CHECK_READER + ".")
                    for name in named
                ):
                    naming.add(relative)
    return naming


def test_the_test_only_cross_check_reader_is_named_in_one_place() -> None:
    """A twenty-sixth case inherits the skip instead of carrying a copy of it."""
    naming = _files_naming_the_reader()
    assert naming == {NAMES_IT} | set(NAMES_IT_TOO), (
        f"{CROSS_CHECK_READER} is named in {sorted(naming)}. It is TEST-ONLY "
        f"and absent from CI's `minimums` cell, so it belongs in {NAMES_IT} "
        "alone, where its absence is ONE skip with ONE reason: ask through "
        "crosscheck.reader(), crosscheck.read_excel() or "
        "crosscheck.fixture_writer() rather than importing it here."
    )


def test_each_way_the_cross_check_reader_can_be_absent_has_its_own_reason() -> None:
    """Three different facts, three messages -- because `-rs` prints each once.

    A shared skip message is printed once for every case that carries
    it, so a message true of most of them and false of the rest tells a
    reader of the `minimums` log the opposite of what happened. The
    review of 2026-09-21 found one message saying "everything it asks
    synthtwin's own workbook code ran before this point" over four
    cases where nothing of synthtwin had run at all.
    """
    source = (REPO / NAMES_IT).read_text(encoding="utf-8")
    reasons = set()
    for node in ast.walk(ast.parse(source)):
        if (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr == "skip"
        ):
            named = [
                ast.unparse(argument).split(" + ")[0] for argument in node.args
            ]
            reasons |= set(named)
    assert len(reasons) == 3, (
        f"the skips in {NAMES_IT} name {sorted(reasons)}: there are three "
        "different facts about an absent cross-check reader and each needs "
        "its own message, because -rs prints each one once for every case "
        "that carries it"
    )
    from tests import crosscheck

    texts = {crosscheck.REASON, crosscheck.REASON_FIXTURE, crosscheck.REASON_PART}
    assert len(texts) == 3, "two of the three reasons read the same"
    assert "ran before this point" in crosscheck.REASON
    assert "NOTHING OF SYNTHTWIN HAS RUN" in crosscheck.REASON_FIXTURE
    assert "Not measured here: " in crosscheck.REASON_PART


# -- the model-utility battery's fitters ------------------------------------
#
# `tests/test_model_utility.py` skips, with its reason in the report line,
# where statsmodels or scikit-learn is absent: CI's `minimums` cell installs
# the declared floors alone, so there the test-only libraries are absent by
# design (LANE MU RULINGS 4 (1) item 1). Every other cell installs the
# development lock, and with it mypy (a TOOLS root) and both fitters; a cell
# that has mypy and lacks a fitter lost it from the lock, and the battery's
# skip would hide that. This case is red there, so a missing fitter stays red
# wherever the development lock is installed.
BATTERY_FITTERS = ("statsmodels", "sklearn")


def _top_level_imports(tree: ast.Module) -> "list[tuple[int, str]]":
    """Each module a file's top level imports, with its line, in order."""
    found: "list[tuple[int, str]]" = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            found += [(node.lineno, alias.name) for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            found += [(node.lineno, node.module or "")]
    return found


def _fitters_imported_before_a_skip() -> "list[str]":
    """Each test file's top-level import of a fitter that no top-level `pytest.importorskip` of it comes before.

    A helper of tests/ that imports a fitter at its top (`model_utility`)
    counts as that fitter where a test file imports it.
    """
    carriers: "dict[str, set[str]]" = {}
    for path in sorted((REPO / "tests").glob("*.py")):
        if not path.name.startswith("test_"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            roots = {name.split(".")[0] for _line, name in _top_level_imports(tree)} & set(BATTERY_FITTERS)
            if roots:
                carriers[path.stem] = roots
    bare: "list[str]" = []
    for path in sorted((REPO / "tests").glob("test_*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        skipped: "list[tuple[int, str]]" = []
        for node in tree.body:
            if isinstance(node, (ast.Expr, ast.Assign)):
                for call in ast.walk(node):
                    if (isinstance(call, ast.Call) and ast.unparse(call.func).endswith("importorskip")
                            and call.args and isinstance(call.args[0], ast.Constant)):
                        skipped += [(node.lineno, f"{call.args[0].value}".split(".")[0])]
        for line, name in _top_level_imports(tree):
            needed = {name.split(".")[0]} & set(BATTERY_FITTERS) | carriers.get(name.split(".")[0], set())
            unskipped = sorted(root for root in needed if not any(at < line and root == skip for at, skip in skipped))
            if unskipped:
                bare += [f"tests/{path.name}:{line} imports {name} ({', '.join(unskipped)}) before skipping without it"]
    return bare


def test_a_fitter_is_asked_for_with_a_skip_and_a_missing_one_is_red_wherever_the_development_lock_is_installed() -> None:
    """A bare top-level import of a fitter in a test file: red on every cell. mypy importable (the development lock) while statsmodels or scikit-learn is not: red; the floors-only cell skips that half.

    THE FIRST HALF, LANE CIFIX2 (GitHub's run of release 39): one bare
    `import statsmodels.api` at the top of a new gate file stopped the
    `minimums` cell's fourth shard at collection, so not one of its 3,572
    cases ran on the declared floors. That cell is the only one without
    the fitters, so this is what says it on every cell: a test file's
    top-level import of statsmodels or scikit-learn follows a top-level
    `pytest.importorskip` of it; inside a case the way is
    `pytest.importorskip`.
    """
    import importlib.util

    bare = _fitters_imported_before_a_skip()
    assert not bare, (
        "a test file imports a test-only fitter at its top with no `pytest.importorskip` of it before: on CI's "
        "`minimums` cell, which installs the declared floors alone, the file fails to collect and stops its whole "
        f"shard. Ask for it with `pytest.importorskip` inside the case that needs it: {bare}"
    )
    if importlib.util.find_spec("mypy") is None:
        pytest.skip("mypy is absent: the floors-only cell (CI's minimums), where the test-only fitters are absent by design")
    missing = [name for name in BATTERY_FITTERS if importlib.util.find_spec(name) is None]
    assert not missing, (
        f"{', '.join(missing)} cannot be imported where the development lock is installed (mypy is): the "
        "model-utility battery's gate file would skip instead of failing, and K-BC-14's fitters would be gone"
    )
