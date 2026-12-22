#!/usr/bin/env python3
"""Rehearse installing an offline bundle with no network, as far as the computer running it can (lane ENV).

    python tools/bundle/rehearse_offline_install.py BUNDLE_FOLDER --platform linux_x86_64 \\
        --python 3.11 --python 3.12 [--glibc 2.28] [--pip "python -m pip"] [--install-with PYTHON]

A bundle (made by build_bundle.py or build_offline_bundle.py) is carried to
a computer with no network: a shared Linux research computer whose data
area has no internet, say. This rehearsal shows, before it is carried,
that the bundle's own files are all it needs, in four steps, each printed
PASS, FAIL or NOT RUN HERE with its reason:

1. THE BUNDLE'S OWN CHECK, as the install script runs it, asked about
   the oldest computer of the kind the bundle is for (on Linux: 64-bit
   Intel or AMD, glibc at the release --glibc names) with each Python:
   it must pass.
2. THE CHECK REFUSES what the bundle does not serve, each in plain
   words: a glibc one release older than its most demanding wheel needs,
   a Linux whose system library is musl, an Arm processor, another
   system, and Pythons 3.10 and 3.15.
3. EVERY LIBRARY FROM THE BUNDLE ALONE: for each Python, pip resolves the
   requirements the lock makes for that Python on the target (read as the
   bundle's check reads the lock's conditions) with --dry-run, --no-index,
   --isolated, --require-hashes and --find-links pointed at the bundle's
   wheelhouse, every proxy pointed at a closed port and no pip setting of
   this computer read; it must find every one there, each file the one
   whose hash the lock pins, and then synthtwin's own wheel by name. This
   needs no Linux: pip is told the target's platform and Python.
4. THE REAL INSTALL AND A FIRST RUN, only where this computer is of the
   bundle's kind and --install-with names a Python of it: the bundle is
   copied into a new folder whose name holds a space, the network is
   denied (on Linux by a network namespace of its own where the system
   allows one without an administrator -- `unshare -rn` -- else by
   pointing every proxy at a closed port, as CI does on macOS and
   Windows), `sh scripts/install.sh` runs with that Python, its log is
   searched for any sign of pip reaching for the network, and the
   installed synthtwin runs `doctor`, then profiles, generates and
   validates the seeded invented table of tools/bundle/invented_table.py.
   It answers no question about a column on its own (lane FIXD1; the
   owner's ruling of 2026-12-14): the first profile, nobody at the
   keyboard, writes the questions file alone and stops (exit 1), and the
   questions are answered in it as a person answers them -- what each
   invented column truly is (invented_table.ANSWERS) -- round after
   round until a run writes the description (fill_answers.rounds).

The real install of a Linux bundle on Linux with the network denied by
the kernel is CI's bundle-test job, on every change; this rehearsal is
for the computers and Pythons CI does not hold, and for a maintainer
before a bundle is carried. Exits 0 when every step it ran passed.
"""

import argparse
import json
import os
import pathlib
import platform as platform_module
import re
import shutil
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))

import build_offline_bundle  # noqa: E402
import check_bundle  # noqa: E402
import fill_answers  # noqa: E402
import invented_table  # noqa: E402

CLOSED = "http://127.0.0.1:9"
NETWORK_SIGNS = ("Downloading", "Looking in indexes", "Looking in links: http", "Retrying", "Could not fetch URL",
                 "ProxyError", "NewConnectionError", "Failed to establish", "pypi.org", "files.pythonhosted.org")


def offline_environment() -> "dict[str, str]":
    """This process's environment with every proxy pointed at a closed port and no pip setting read."""
    environment = {key: value for key, value in os.environ.items() if not key.upper().startswith("PIP_")}
    for name in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        environment[name] = CLOSED
    environment["NO_PROXY"] = ""
    environment["no_proxy"] = ""
    environment["PIP_CONFIG_FILE"] = os.devnull
    return environment


def refusals_expected(platform: str, needed: "tuple[int, int] | None") -> "list[tuple[str, tuple[int, int], dict[str, object]]]":
    """The computers and Pythons the bundle must refuse: (what, Python, computer)."""
    if platform != "linux_x86_64":
        return [("Python 3.10", (3, 10), build_offline_bundle.target_computer(platform)),
                ("Python 3.15", (3, 15), build_offline_bundle.target_computer(platform))]
    usual = build_offline_bundle.target_computer(platform, needed or build_offline_bundle.DEFAULT_GLIBC)
    found: "list[tuple[str, tuple[int, int], dict[str, object]]]" = []
    if needed is not None:
        older = (needed[0], needed[1] - 1)
        found += [(f"glibc {older[0]}.{older[1]}", (3, 11), dict(usual, glibc=older))]
    found += [
        ("a Linux whose system library is musl", (3, 11), dict(usual, glibc=None, libc="other")),
        ("an Arm processor", (3, 11), dict(usual, machine="arm")),
        ("Windows", (3, 11), {"system": "Windows", "machine": "x86_64", "macos": None, "glibc": None, "libc": None}),
        ("Python 3.10", (3, 10), usual),
        ("Python 3.15", (3, 15), usual),
    ]
    return found


def resolve_offline(pip: "list[str]", bundle: pathlib.Path, platform: str, version: "tuple[int, int]",
                    glibc: "tuple[int, int]") -> "tuple[bool, str]":
    """Step 3 for one Python: (passed, what was found)."""
    wheelhouse = bundle / "wheelhouse"
    lock_text = (bundle / "requirements-install.lock").read_text(encoding="utf-8")
    computer = build_offline_bundle.target_computer(platform, glibc)
    wanted = build_offline_bundle.requirements_for(lock_text, version, computer)
    names = {re.sub(r"[-_.]+", "-", line.split("==", 1)[0]).lower() for line in wanted}
    target = ["--only-binary=:all:", "--implementation", "cp", "--python-version", f"{version[0]}.{version[1]}",
              "--abi", f"cp{version[0]}{version[1]}"]
    for tag in build_offline_bundle.pip_platforms(platform, glibc):
        target += ["--platform", tag]
    running = subprocess.run(pip + ["--version"], capture_output=True, text=True, check=False).stdout
    if f"(python {version[0]}.{version[1]})" not in running:
        # pip 24 reads a wheel's Requires-Python against the Python it runs on, not --python-version: for another
        # Python the wheel's own tags (cp312, abi3) decide, as the bundle's check reads them in step 1.
        target += ["--ignore-requires-python"]
    with tempfile.TemporaryDirectory() as folder:
        listed = pathlib.Path(folder, "wanted.txt")
        listed.write_text("--require-hashes\n" + "\n".join(wanted) + "\n", encoding="utf-8")
        report = pathlib.Path(folder, "report.json")
        # --target: nothing is installed (--dry-run), and a Python whose own folder is managed by another tool
        # (PEP 668) lets pip work for a folder of its own.
        common = pip + ["install", "--isolated", "--disable-pip-version-check", "--dry-run", "--ignore-installed",
                        "--no-index", "--find-links", str(wheelhouse), "--target", str(pathlib.Path(folder, "t"))]
        common += target
        done = subprocess.run(common + ["--report", str(report), "-r", str(listed)], capture_output=True,
                              text=True, check=False, env=offline_environment())
        said = done.stdout + done.stderr
        if done.returncode != 0:
            return False, "pip could not resolve the libraries from the bundle alone:\n" + said[-1500:]
        if any(sign in said for sign in NETWORK_SIGNS):
            return False, "pip reached for the network:\n" + said[-1500:]
        installed = json.loads(report.read_text(encoding="utf-8"))["install"]
        got = {re.sub(r"[-_.]+", "-", item["metadata"]["name"]).lower() for item in installed}
        outside = [item["download_info"]["url"] for item in installed
                   if not item["download_info"]["url"].startswith(wheelhouse.resolve().as_uri() + "/")]
        if got != names or outside:
            return False, f"resolved {sorted(got)} for {sorted(names)}; from outside the bundle: {outside}"
        own = subprocess.run(common + ["--no-deps", "synthtwin"], capture_output=True, text=True, check=False,
                             env=offline_environment())
        if own.returncode != 0 or "Would install synthtwin" not in own.stdout:
            return False, "synthtwin's own wheel was not found in the bundle:\n" + (own.stdout + own.stderr)[-800:]
    return True, f"{len(got)} libraries and synthtwin, each from the bundle's wheelhouse with its pinned hash"


def this_kind() -> str:
    """This computer's kind of bundle, or '' where no bundle is made for it."""
    machine = platform_module.machine().lower()
    if sys.platform.startswith("linux") and machine in ("x86_64", "amd64"):
        return "linux_x86_64"
    if sys.platform == "darwin" and machine in ("arm64", "aarch64"):
        return "macos_arm64"
    if sys.platform == "win32" and machine in ("amd64", "x86_64"):
        return "win_amd64"
    return ""


def denied_prefix() -> "tuple[list[str], str]":
    """How this computer denies a command the network without an administrator: (the words before it, how)."""
    if sys.platform.startswith("linux") and shutil.which("unshare"):
        probe = subprocess.run(["unshare", "-rn", "true"], capture_output=True, check=False)
        if probe.returncode == 0:
            return ["unshare", "-rn"], "a network namespace of its own (unshare -rn): the kernel denies it"
    return [], "every proxy pointed at a closed port, no pip setting read, and pip's --no-index"


def install_here(bundle: pathlib.Path, python: str, work: "pathlib.Path | None" = None) -> "tuple[bool, str]":
    """Step 4: the real install and a first run, the network denied.

    Everything is made in ``work`` (a new temporary folder where None),
    synthtwin's private data folder included (XDG_DATA_HOME and
    LOCALAPPDATA point inside it), so the account's own is never touched.
    """
    prefix, how = denied_prefix()
    environment = offline_environment()
    environment["SYNTHTWIN_PYTHON"] = python
    with tempfile.TemporaryDirectory() as temporary:
        folder = str(work) if work is not None else temporary
        if work is not None:
            work.mkdir(parents=True, exist_ok=False)
        private = pathlib.Path(folder, "private")
        private.mkdir(mode=0o700)
        environment["XDG_DATA_HOME"] = str(private)
        environment["LOCALAPPDATA"] = str(private)
        copied = pathlib.Path(folder, "clean bundle", bundle.name)
        shutil.copytree(bundle, copied, ignore=shutil.ignore_patterns(".venv"))
        reach = subprocess.run(prefix + [python, "-I", "-c", "import urllib.request\ntry:\n    urllib.request.urlopen('https://pypi.org/simple/', timeout=15)\nexcept OSError:\n    print('denied')\nelse:\n    print('REACHED')\n"],
                               capture_output=True, text=True, check=False, env=environment)
        if "denied" not in reach.stdout:
            return False, "the network could not be denied here: " + (reach.stdout + reach.stderr)[-300:]
        done = subprocess.run(prefix + ["sh", "scripts/install.sh"], cwd=copied, capture_output=True, text=True,
                              check=False, env=environment)
        said = done.stdout + done.stderr
        if done.returncode != 0:
            return False, f"install.sh stopped ({how}):\n" + said[-1500:]
        if any(sign in said for sign in NETWORK_SIGNS):
            return False, "pip reached for the network during the install:\n" + said[-1500:]
        program = copied / ".venv" / ("Scripts" if sys.platform == "win32" else "bin") / "synthtwin"
        table = pathlib.Path(folder, "invented table", "table.csv")
        table.parent.mkdir()
        subprocess.run([sys.executable, str(HERE / "invented_table.py"), str(table)], check=True)
        steps = [
            ("doctor", [str(program), "doctor"], (0,)),
            ("profile", [], (0,)),
            ("generate", [str(program), "generate", str(table.with_name("table-profile.json")), "--seed", "7"], (0,)),
            ("validate", [str(program), "validate", str(table.with_name("table-profile.json")), "--twin",
                          str(table.with_name("table-twin.csv"))], (0, 3)),
        ]
        ran: "list[str]" = []
        screen: "list[str]" = [""]

        def described(given: "pathlib.Path | None") -> int:
            """One run of `synthtwin profile` on the invented table, handed the answers in ``given`` where named."""
            command = [str(program), "profile", str(table)] + (["--answers", str(given)] if given is not None else [])
            step = subprocess.run(prefix + command, capture_output=True, text=True, check=False, env=environment,
                                  stdin=subprocess.DEVNULL)
            ran.append(f"profile {step.returncode}")
            screen[0] = step.stdout + step.stderr
            return step.returncode

        for name, command, fine in steps:
            if name == "profile":
                # NO QUESTION ABOUT A COLUMN IS ANSWERED BY THE TOOL (lane FIXD1): the questions are answered round
                # after round, as a person answers them, until a run writes the description.
                _written, problems = fill_answers.rounds(
                    described, table.with_name("table-questions.json"), table.with_name("table-profile.json"),
                    invented_table.ANSWERS,
                )
                if problems:
                    return False, "profile: " + "; ".join(problems) + ":\n" + screen[0][-1500:]
                continue
            step = subprocess.run(prefix + command, capture_output=True, text=True, check=False, env=environment)
            ran += [f"{name} {step.returncode}"]
            if step.returncode not in fine:
                return False, f"{name} ended with {step.returncode}:\n" + (step.stdout + step.stderr)[-1500:]
    return True, f"installed with the network denied ({how}); exit codes: {', '.join(ran)}"


def main(argv: "list[str] | None" = None) -> int:
    parser = argparse.ArgumentParser(prog="rehearse_offline_install", description=__doc__.split("\n")[0])
    parser.add_argument("bundle", type=pathlib.Path)
    parser.add_argument("--platform", required=True, choices=build_offline_bundle.TARGETS)
    parser.add_argument("--python", action="append", default=[])
    parser.add_argument("--glibc", default="2.28")
    parser.add_argument("--pip", default=sys.executable + " -m pip")
    parser.add_argument("--install-with", default="", help="a Python of this computer to install the bundle with")
    parser.add_argument("--work", type=pathlib.Path, help="a new folder for step 4 (a temporary one by default)")
    args = parser.parse_args(argv)
    found = re.fullmatch(r"(\d+)\.(\d+)", args.glibc)
    if found is None:
        parser.error("--glibc is a release such as 2.28")
    glibc = (int(found.group(1)), int(found.group(2)))
    versions = [(3, int(text.split(".")[1])) for text in (args.python or ["3.11", "3.12"])]
    bundle = args.bundle.resolve()
    results: "list[tuple[str, str, str]]" = []
    computer = build_offline_bundle.target_computer(args.platform, glibc)
    for version in versions:
        refused = check_bundle.check(str(bundle), version=version, computer=computer)
        results += [(f"1. the bundle's own check, Python {version[0]}.{version[1]} on {args.platform}",
                     "FAIL" if refused else "PASS", "; ".join(refused) or "every file matches, every library has a wheel")]
    wheels = sorted(path.name for path in (bundle / "wheelhouse").iterdir())
    needed = build_offline_bundle.glibc_needed(wheels) if args.platform == "linux_x86_64" else None
    for what, version, other in refusals_expected(args.platform, needed):
        refused = check_bundle.check(str(bundle), version=version, computer=other)
        results += [(f"2. refused for {what}", "PASS" if refused else "FAIL",
                     (refused[0][:160] + "...") if refused else "it was NOT refused")]
    for version in versions:
        passed, said = resolve_offline(args.pip.split(), bundle, args.platform, version, glibc)
        results += [(f"3. from the bundle alone, Python {version[0]}.{version[1]}", "PASS" if passed else "FAIL", said)]
    if args.install_with and this_kind() == args.platform:
        passed, said = install_here(bundle, args.install_with, args.work)
        results += [("4. the real install and a first run", "PASS" if passed else "FAIL", said)]
    else:
        why = (f"this computer is not a {args.platform} computer" if this_kind() != args.platform
               else "no --install-with Python was named")
        results += [("4. the real install and a first run", "NOT RUN HERE", why + "; CI's bundle-test job runs it")]
    if needed is not None:
        results += [("the oldest Linux it serves", "NOTE", f"glibc {needed[0]}.{needed[1]} or later")]
    for name, verdict, said in results:
        print(f"{verdict:<13} {name}: {said}")
    return 1 if any(verdict == "FAIL" for _name, verdict, _said in results) else 0


if __name__ == "__main__":
    sys.exit(main())
