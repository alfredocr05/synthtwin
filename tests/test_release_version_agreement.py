"""The version agrees with itself: the project, the installed package, the command and the changelog.

PLAN P3-D9 names this packaging test -- "version agreement between project
metadata, CHANGELOG and the version output" -- and plan P3-D8.5 (amendment
A-P3-47, the release that is never on PyPI) makes the owner's checks before
he publishes rest on it: the tag, `pyproject.toml`, `synthtwin --version` and
the CHANGELOG's newest section must name one version. The tag is the
owner's to make and is read by his checks; the other three live in this
tree, so this file holds them to each other on every push.

WHAT GOES WRONG WITHOUT IT. The version is written in one place,
`pyproject.toml`, and read back from the installed package's metadata by
`synthtwin --version` and by every description's `created_with`. The
changelog is written by hand. A release commit that bumped the one and
forgot the other -- or a later landing that added a section above the
released one without converting it -- would ship notes naming one version
under a program that says another, and nothing else in the suite reads
the two together. `tests/test_p3v9f10_changelog_container.py` holds the
unreleased section in place while the version is a pre-release; this
file holds the released section to the version once it is not.

WHAT IS CHECKED.

1. `pyproject.toml`'s version is the installed package's version (CI
   installs the wheel it built; a local run puts a metadata folder of
   the same version on the path).
2. `synthtwin --version` prints exactly that version.
3. Once the version is a release (no `dev`, `a`, `b` or `rc` part), it is
   three whole numbers -- the form the tag `v<digits>.<digits>.<digits>`
   takes -- and the CHANGELOG's newest section is `## [<version>] -
   <date>`, the date a real calendar date, and no other section names it.
4. The reading behind 3 refuses the shapes a forgotten conversion
   leaves (the red check below, and `REINSTATE=V-AGREE`, which puts the
   unreleased heading back over the released one in the text this file
   reads, turning case 3 red).
"""

import datetime
import os
import pathlib
import re
import tomllib

import pytest

from synthtwin import cli, profile

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
CHANGELOG = REPO_ROOT / "CHANGELOG.md"
PYPROJECT = REPO_ROOT / "pyproject.toml"

_CONTAINER = re.compile(r"^## +(?P<name>.+?)\s*$")
_RELEASED = re.compile(r"\[(?P<version>[^\]]+)\] - (?P<date>\d{4}-\d{2}-\d{2})")
_PRE_RELEASE = re.compile(r"(dev|a|b|rc)\d*$")


def _project_version() -> str:
    """The version `pyproject.toml` declares: the one place it is written."""
    with PYPROJECT.open("rb") as handle:
        return str(tomllib.load(handle)["project"]["version"])


def _changelog_text() -> str:
    """The changelog, or the defect's own text when asked (REINSTATE=V-AGREE)."""
    text = CHANGELOG.read_text(encoding="utf-8")
    if os.environ.get("REINSTATE") == "V-AGREE":
        text = re.sub(r"(?m)^## \[(?!Unreleased)[^\]]+\] - \d{4}-\d{2}-\d{2}\s*$", "## [Unreleased]", text, count=1)
    return text


def changelog_problems(text: str, version: str) -> "list[str]":
    """What in ``text`` keeps its newest section from being the release of ``version``; empty when it is."""
    names = [m.group("name") for m in map(_CONTAINER.match, text.split("\n")) if m is not None]
    if not names:
        return ["the changelog has no `## ` section at all"]
    problems = []
    newest = _RELEASED.fullmatch(names[0])
    if newest is None:
        problems.append(
            f"the newest section is {names[0]!r}, where the release of {version} needs `[{version}] - YYYY-MM-DD`"
        )
    else:
        if newest.group("version") != version:
            problems.append(f"the newest section names {newest.group('version')}, and the version is {version}")
        try:
            datetime.date.fromisoformat(newest.group("date"))
        except ValueError:
            problems.append(f"the newest section's date {newest.group('date')} is no calendar date")
    again = [name for name in names[1:] if name.startswith(f"[{version}]")]
    if again:
        problems.append(f"{len(again)} older section(s) name {version} as well: {again}")
    return problems


def test_the_project_and_the_installed_package_name_one_version() -> None:
    """Case 1: what `pyproject.toml` says is what the installed package says."""
    assert profile._version() == _project_version(), (
        f"pyproject.toml declares {_project_version()} and the installed synthtwin says "
        f"{profile._version()}. Install the wheel built from this tree (CI does), or put a metadata "
        "folder of the declared version on the path, before reading any version off the package."
    )


def test_the_command_prints_that_version() -> None:
    """Case 2: `synthtwin --version` prints the declared version and nothing else."""
    screen: "list[tuple[str, str]]" = []
    cli.run(["--version"], screen=screen)
    printed = "".join(text for stream, text in screen if stream == "out").strip()
    assert printed == _project_version(), (printed, _project_version())


def test_a_release_names_itself_in_the_changelog_and_in_the_tag_s_form() -> None:
    """Case 3, and it waits for a release: a pre-release's newest section is the unreleased one."""
    version = _project_version()
    if _PRE_RELEASE.search(version):
        pytest.skip(f"{version} is a pre-release; tests/test_p3v9f10_changelog_container.py holds its changelog")
    assert re.fullmatch(r"\d+\.\d+\.\d+", version), (
        f"{version} is not three whole numbers, so no tag `v<digits>.<digits>.<digits>` can name it (plan P3-D8.5)"
    )
    problems = changelog_problems(_changelog_text(), version)
    assert problems == [], "\n".join(problems) + "\n\nConvert the newest section to the released version."


def test_the_reading_refuses_what_a_forgotten_conversion_leaves() -> None:
    """Case 4, the red check: each shape the defect leaves is named, and the right one passes."""
    head = "# Changelog\n\nSome words.\n\n"
    assert changelog_problems(head + "## [0.1.0] - 2026-12-17\n\n### Notes\n", "0.1.0") == []
    assert changelog_problems(head + "## [Unreleased]\n\n## [0.1.0] - 2026-12-17\n", "0.1.0") != []
    assert changelog_problems(head + "## [0.0.9] - 2026-11-01\n", "0.1.0") != []
    assert changelog_problems(head + "## [0.1.0] - 2026-13-45\n", "0.1.0") != []
    assert changelog_problems(head + "## [0.1.0]\n", "0.1.0") != []
    assert changelog_problems(head + "## [0.1.0] - 2026-12-17\n\n## [0.1.0] - 2026-12-01\n", "0.1.0") != []
    assert changelog_problems(head + "### Notes only\n", "0.1.0") != []
