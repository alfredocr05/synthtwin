#!/usr/bin/env python3
"""Build synthtwin's offline bundle for one kind of computer, from any computer (lane ENV).

CI's `bundle-build` job builds each bundle on its own kind of runner,
because `pip download` reads the lock's conditions (`; python_full_version
< '3.12'`, `; sys_platform == 'win32'`) for the computer and the Python it
runs on. This builder makes the same bundle anywhere -- on a Mac for a
shared Linux research computer, say -- by reading those conditions for the
TARGET itself, with the bundle check's own reader (check_bundle.py), and
handing pip one requirement at a time, each with its pinned hashes, to
download for the target's platform and Python alone:

    python tools/bundle/build_offline_bundle.py --platform linux_x86_64 \\
        --python 3.11 --python 3.12 --out DIR [--glibc 2.28] \\
        [--synthtwin-wheel FILE] [--zip-into DIR]

What it does, and nothing else:

1. checks the lock as text first (tools/supply_chain/validate_lock.py's
   rule: no index, link, path or archive can ride on a line);
2. for each Python, reads which requirements of requirements-install.lock
   hold for that Python on the target, and downloads each with pip's
   `download --no-deps --only-binary=:all: --require-hashes`, its
   `--platform`, `--python-version`, `--implementation cp` and `--abi`
   set to the target: only wheels, only files whose SHA-256 the lock pins,
   and only from the place pip is configured to download from (on a
   computer with no network, nothing: this step needs the network, as
   CI's does, and is the only one that does);
3. takes synthtwin's own wheel as given, or builds it from this checkout
   with hatchling's build_wheel, offline;
4. assembles the bundle with build_bundle.py (every file hashed into
   SHA256SUMS, the licences gathered) and, given --zip-into, zips it;
5. runs the bundle's own check (check_bundle.py) for the target computer
   and every Python it was built for, and refuses to finish if it fails;
6. prints the oldest system the bundle serves (on Linux the glibc
   release the most demanding wheel needs).

On Linux, the glibc release decides which computers a bundle serves: a
manylinux_2_28 wheel needs glibc 2.28 or later (Red Hat Enterprise Linux
8, Debian 10, Ubuntu 18.10 and later). `--glibc` sets the newest release
the bundle may need (2.28 by default): a library with no wheel for it
stops the build and is named, so an older computer's chances can be read
before a bundle is carried to it. Nothing it makes is committed.
"""

import argparse
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO / "tools" / "supply_chain"))

import build_bundle  # noqa: E402
import check_bundle  # noqa: E402

# The kinds of computer a bundle is built for: the computer the bundle's
# check is asked about, and the platform tags pip downloads for.
TARGETS = ("linux_x86_64", "macos_arm64", "win_amd64")
DEFAULT_GLIBC = (2, 28)
MACOS_FLOOR = (12, 0)


def target_computer(platform: str, glibc: "tuple[int, int]" = DEFAULT_GLIBC) -> "dict[str, object]":
    """The computer check_bundle.check is asked about for ``platform``: the oldest one the bundle is to serve."""
    if platform == "linux_x86_64":
        return {"system": "Linux", "machine": "x86_64", "glibc": tuple(glibc), "libc": "glibc", "macos": None}
    if platform == "macos_arm64":
        return {"system": "macOS", "machine": "arm", "macos": MACOS_FLOOR, "glibc": None, "libc": None}
    if platform == "win_amd64":
        return {"system": "Windows", "machine": "x86_64", "macos": None, "glibc": None, "libc": None}
    raise ValueError(f"no bundle is built for {platform!r}; the kinds are {', '.join(TARGETS)}")


def pip_platforms(platform: str, glibc: "tuple[int, int]" = DEFAULT_GLIBC) -> "list[str]":
    """The platform tags pip is told to download for, most wanted first (every older manylinux release down to 2.17)."""
    if platform == "linux_x86_64":
        major, minor = glibc
        found = [f"manylinux_{major}_{each}_x86_64" for each in range(minor, 16, -1)]
        return found + ["manylinux2014_x86_64"]
    if platform == "macos_arm64":
        return ["macosx_12_0_arm64", "macosx_11_0_arm64"]
    if platform == "win_amd64":
        return ["win_amd64"]
    raise ValueError(f"no bundle is built for {platform!r}; the kinds are {', '.join(TARGETS)}")


def requirements_for(lock_text: str, version: "tuple[int, int]", computer: "dict[str, object]") -> "list[str]":
    """Each requirement line of the lock that holds for Python ``version`` on ``computer``: 'name==version --hash=... ...'.

    The conditions are read as the bundle's check reads them
    (check_bundle._environment and _holds, for a computer not this one), so
    a bundle built on a Mac for Linux takes exactly what a Linux computer's
    pip would take from the same lock.
    """
    environment = check_bundle._environment(tuple(version), computer, False)
    found: "list[str]" = []
    for line in check_bundle._lock_lines(lock_text):
        whole = check_bundle._REQUIREMENT_LINE.fullmatch(line)
        if whole is None:
            continue
        condition = whole.group(3)
        if condition:
            groups = check_bundle._marker(condition)
            if groups is None:
                raise ValueError(f"the lock's condition {condition!r} cannot be read")
            if not check_bundle._holds(groups, environment):
                continue
        hashes = " ".join(f"--hash=sha256:{digest}" for digest in check_bundle._PINNED.findall(whole.group(4)))
        found += [f"{whole.group(1)}=={whole.group(2)} {hashes}"]
    return found


def glibc_needed(wheel_names: "list[str]") -> "tuple[int, int] | None":
    """The newest glibc release any of these wheels needs (each wheel the oldest of its own tags), or None for none."""
    newest: "tuple[int, int] | None" = None
    for name in wheel_names:
        tags = check_bundle._wheel_tags(name)
        if tags is None:
            continue
        releases = []
        for tag in tags[2].split("."):
            system, _chips, release, libc = check_bundle._needs(tag)
            if system == "Linux" and libc == "glibc" and release is not None:
                releases += [release]
        if releases:
            least = min(releases)
            newest = least if newest is None or least > newest else newest
    return newest


def download(pip: "list[str]", requirement: str, platform: str, version: "tuple[int, int]",
             glibc: "tuple[int, int]", into: pathlib.Path) -> "tuple[int, str]":
    """One requirement's wheel for the target, hash-checked: (pip's exit status, its last lines)."""
    with tempfile.TemporaryDirectory() as folder:
        listed = pathlib.Path(folder, "one.txt")
        listed.write_text("--require-hashes\n" + requirement + "\n", encoding="utf-8")
        command = pip + ["download", "--disable-pip-version-check", "--no-deps", "--only-binary=:all:",
                         "--require-hashes", "--implementation", "cp",
                         "--python-version", f"{version[0]}.{version[1]}",
                         "--abi", f"cp{version[0]}{version[1]}", "--dest", str(into), "-r", str(listed)]
        for tag in pip_platforms(platform, glibc):
            command += ["--platform", tag]
        done = subprocess.run(command, capture_output=True, text=True, check=False)
    said = (done.stdout + done.stderr).strip().splitlines()
    return done.returncode, "\n".join(said[-6:])


def build_own_wheel(out: pathlib.Path) -> pathlib.Path:
    """synthtwin's wheel built from this checkout with hatchling's PEP 517 build_wheel, offline."""
    try:
        from hatchling.build import build_wheel
    except ImportError as missing:
        raise SystemExit(
            "synthtwin's own wheel was not given (--synthtwin-wheel) and hatchling is not installed in this "
            "Python to build it; give the wheel CI built, or run this with a Python that has hatchling."
        ) from missing
    out.mkdir(parents=True, exist_ok=True)
    here = pathlib.Path.cwd()
    try:
        os.chdir(REPO)
        name = build_wheel(str(out))
    finally:
        os.chdir(here)
    return out / name


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(prog="build_offline_bundle", description=__doc__.split("\n")[0])
    parser.add_argument("--platform", required=True, choices=TARGETS)
    parser.add_argument("--python", action="append", default=[], help="3.11, 3.12, 3.13 or 3.14; repeat it")
    parser.add_argument("--glibc", default="2.28", help="the newest glibc the Linux bundle may need (2.28)")
    parser.add_argument("--out", required=True, type=pathlib.Path)
    parser.add_argument("--synthtwin-wheel", type=pathlib.Path)
    parser.add_argument("--zip-into", type=pathlib.Path)
    parser.add_argument("--pip", default=sys.executable + " -m pip", help="the pip to download with")
    args = parser.parse_args(argv)
    found = re.fullmatch(r"(\d+)\.(\d+)", args.glibc)
    if found is None:
        parser.error("--glibc is a release such as 2.28")
    glibc = (int(found.group(1)), int(found.group(2)))
    versions = []
    for text in args.python or [f"3.{minor}" for minor in range(check_bundle.FLOOR[1], check_bundle.NEWEST[1] + 1)]:
        found = re.fullmatch(r"3\.(\d+)", text)
        if found is None or not check_bundle.FLOOR <= (3, int(found.group(1))) <= check_bundle.NEWEST:
            parser.error(f"--python {text}: a bundle serves Python 3.11 to 3.14")
        versions += [(3, int(found.group(1)))]
    computer = target_computer(args.platform, glibc)
    lock = REPO / "requirements-install.lock"
    validate = subprocess.run([sys.executable, str(REPO / "tools" / "supply_chain" / "validate_lock.py"),
                               "--lock", str(lock), "--input", str(REPO / "requirements-install.in")],
                              capture_output=True, text=True, check=False)
    if validate.returncode != 0:
        print("The lock did not pass its check as text:\n" + validate.stdout + validate.stderr)
        return 1
    work = args.out / "work"
    wheelhouse = work / "wheelhouse"
    wheelhouse.mkdir(parents=True, exist_ok=True)
    pip = args.pip.split()
    lock_text = lock.read_text(encoding="utf-8")
    failures = []
    for version in versions:
        for requirement in requirements_for(lock_text, version, computer):
            status, said = download(pip, requirement, args.platform, version, glibc, wheelhouse)
            print(f"{'ok' if status == 0 else 'FAILED'}  Python {version[0]}.{version[1]}  {requirement.split()[0]}")
            if status != 0:
                failures += [f"Python {version[0]}.{version[1]}, {requirement.split()[0]}: {said}"]
    if failures:
        print("\nThe bundle was not made: no wheel the lock pins could be downloaded for")
        for failure in failures:
            print(" -", failure)
        return 1
    wheel = args.synthtwin_wheel or build_own_wheel(work / "own")
    folder = args.out / build_bundle.bundle_name(wheel, args.platform)
    problems = build_bundle.assemble(wheelhouse, wheel, folder)
    if problems:
        print("The bundle was not made:")
        for problem in problems:
            print(" -", problem)
        return 1
    for version in versions:
        refused = check_bundle.check(str(folder), version=version, computer=computer)
        if refused:
            print(f"The bundle's own check refused it for Python {version[0]}.{version[1]} on {args.platform}:")
            for problem in refused:
                print(" -", problem)
            return 1
    names = sorted(path.name for path in (folder / "wheelhouse").iterdir())
    print(f"made {folder} ({len(names)} wheels)")
    if args.platform == "linux_x86_64":
        needed = glibc_needed(names)
        print(f"it serves 64-bit Intel or AMD Linux with glibc {needed[0]}.{needed[1]} or later" if needed
              else "it needs no particular glibc release")
    if args.zip_into is not None:
        args.zip_into.mkdir(parents=True, exist_ok=True)
        target = args.zip_into / (folder.name + ".zip")
        print(f"{build_bundle.zip_folder(folder, target)}  {target.name}")
    shutil.rmtree(work / "own", ignore_errors=True)
    digest = hashlib.sha256((folder / "SHA256SUMS").read_bytes()).hexdigest()
    print(f"SHA256SUMS {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
