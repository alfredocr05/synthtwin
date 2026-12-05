#!/bin/sh
# Install synthtwin on Linux or a Mac with its libraries taken from the
# public package index, the second route (lane ENV-2; the owner's decision
# of 2026-12-04 that on a shared Linux computer the libraries may come
# from the public package index or from an offline folder). In the
# bundle's folder:
#
#   sh scripts/install-from-public-index.sh
#
# It is `scripts/install.sh` with one difference: pip takes the libraries
# from the public package index, pypi.org -- named on the command, no
# other place -- instead of the bundle's wheelhouse. The files are the
# same: requirements-install.lock pins each by its SHA-256, pip checks
# every one (--require-hashes), takes built wheels alone
# (--only-binary=:all:) and reads no pip setting of this computer
# (--isolated, PIP_CONFIG_FILE at the null device), so a mirror or an
# index named in a pip.conf or a PIP_ variable is not used. synthtwin
# itself comes from the bundle's wheelhouse, with no internet, as in the
# first route. Use it where this computer reaches the public package
# index and the institution allows it -- a notebook service's terminal
# often does -- and the bundle's library files are not wanted or not
# there (the small public-index bundle carries synthtwin's wheel alone).
# Where there is no internet, use scripts/install.sh.
#
# What it does, and nothing else:
#
# 1. finds a Python 3.11 to 3.14 exactly as install.sh does (python3,
#    python, python3.14 ... python3.11, or the one SYNTHTWIN_PYTHON names);
# 2. runs scripts/check_bundle.py --public-index with it: every file of
#    the bundle against SHA256SUMS, the lock as text, one synthtwin wheel,
#    and this computer against what the locked files serve (a 64-bit Intel
#    or AMD Linux with glibc 2.28 or later, or a Mac with an Apple chip on
#    macOS 12 or later) -- before anything is changed;
# 3. makes a fresh private environment, `.venv`, in the bundle's folder
#    (venv --clear, every time);
# 4. installs the libraries from the public package index with every hash
#    checked, then synthtwin by its name from the bundle's wheelhouse with
#    --no-index and --no-deps;
# 5. ends by running `synthtwin doctor`, whose exit code it returns.
#
# It never asks for an administrator password.

set -u

here=$(cd "$(dirname "$0")/.." && pwd)
env_dir="$here/.venv"
lock="$here/requirements-install.lock"
wheels="$here/wheelhouse"

say() {
    printf '%s\n' "$*"
}

stop() {
    say ""
    say "The installation stopped: $*"
    exit 1
}

if [ "$#" -ne 0 ]; then
    stop "this script takes no folder: it installs synthtwin from the bundle it \
sits in and the libraries from the public package index. Type sh \
scripts/install-from-public-index.sh with nothing after it, in the bundle's \
folder, and run it again."
fi

# Python reads the folders PYTHONPATH names before the private environment's own, and pip takes a library found
# there as already installed, checking no hash (release 40d's review, item 1): with either variable set, the
# libraries synthtwin would load are not the files the lock pins. Nothing is made until it is unset.
refuse_set() {
    stop "$1 is set in this terminal window ($2), so Python would read libraries \
from there before the ones this script installs, each checked by its hash. Type \
unset $1, press Enter, and run this script again; type unset $1 too in each new \
terminal window before you use synthtwin."
}
[ -z "${PYTHONPATH:-}" ] || refuse_set PYTHONPATH "$PYTHONPATH"
[ -z "${PYTHONHOME:-}" ] || refuse_set PYTHONHOME "$PYTHONHOME"

served() {
    "$@" -c 'import sys, sysconfig; sys.exit(0 if (3, 11) <= sys.version_info[:2] <= (3, 14) and sys.implementation.name == "cpython" and not sysconfig.get_config_var("Py_GIL_DISABLED") else 1)' \
        >/dev/null 2>&1
}

too_old_advice="Install Python 3.14 from python.org (choose Downloads, then the \
newest Python 3.14 release), open a new terminal window, and run this script again."
case "$(uname -s 2>/dev/null)" in
    Linux)
        too_old_advice="Ask whoever looks after this computer for Python 3.11, \
3.12, 3.13 or 3.14 (many shared Linux computers offer one as a module: type \
module avail python, then module load and a name it lists; where none is \
offered, conda can make one in your home folder, as SHARED-LINUX-COMPUTER.md \
in this folder says), and run this script again; to name the Python it is to \
use, type SYNTHTWIN_PYTHON= and that Python's full path before sh \
scripts/install-from-public-index.sh."
        ;;
esac

python=""
found=""
if [ -n "${SYNTHTWIN_PYTHON:-}" ]; then
    if served "$SYNTHTWIN_PYTHON"; then
        python="$SYNTHTWIN_PYTHON"
    else
        stop "SYNTHTWIN_PYTHON names $SYNTHTWIN_PYTHON, which is not Python 3.11, \
3.12, 3.13 or 3.14 (the usual build). Name one of those there, or leave \
SYNTHTWIN_PYTHON unset, and run this script again."
    fi
else
    for candidate in python3 python python3.14 python3.13 python3.12 python3.11; do
        if command -v "$candidate" >/dev/null 2>&1; then
            if served "$candidate"; then
                python="$candidate"
                break
            fi
            if [ -z "$found" ]; then
                found=$("$candidate" -c 'import sys, sysconfig; print("%d.%d" % sys.version_info[:2] + ("" if sys.implementation.name == "cpython" else " (" + sys.implementation.name + ")") + (" (free-threaded)" if sysconfig.get_config_var("Py_GIL_DISABLED") else ""))' \
                    2>/dev/null)
            fi
        fi
    done
fi
if [ -z "$python" ] && [ -n "$found" ]; then
    stop "this computer's Python is $found, and synthtwin serves Python 3.11, \
3.12, 3.13 and 3.14. $too_old_advice"
fi
if [ -z "$python" ]; then
    stop "no Python 3.11, 3.12, 3.13 or 3.14 was found on this computer. \
$too_old_advice"
fi

if ! "$python" -c 'import sys; sys.exit(0 if sys.prefix == sys.base_prefix else 1)' \
    >/dev/null 2>&1; then
    stop "the Python found, $python, belongs to a private environment that is \
switched on in this terminal window. Type deactivate, press Enter, and run \
this script again."
fi

if [ ! -f "$lock" ] || [ ! -f "$here/scripts/check_bundle.py" ]; then
    stop "this folder is not a whole synthtwin bundle: requirements-install.lock \
or scripts/check_bundle.py is missing from $here. Download the synthtwin bundle \
again, unzip it whole, and run this script again from its folder."
fi

# The bundle and this computer are checked before anything is changed.
"$python" -I "$here/scripts/check_bundle.py" --public-index "$here" \
    || stop "the bundle's check above did not pass. Do what it says, then \
run this script again."

count=0
for candidate in "$wheels"/synthtwin-*.whl; do
    if [ -f "$candidate" ]; then
        count=$((count + 1))
    fi
done
[ "$count" -eq 1 ] || stop "the folder $wheels must hold exactly one \
synthtwin wheel (synthtwin-<version>-py3-none-any.whl), and it holds $count. \
Download the synthtwin bundle again, unzip it whole, and run this script again."

say "Installing synthtwin into $env_dir"
say "using $("$python" -c 'import sys; print(sys.executable, sys.version.split()[0])')"

if [ -f "$env_dir/pyvenv.cfg" ]; then
    say "Replacing the earlier private environment in $env_dir; a package you"
    say "installed into it yourself must be installed again afterwards."
fi

venv_advice="Check that the bundle's folder is one you can save files in, \
then run this script again."
if [ "$(uname -s 2>/dev/null)" = "Linux" ]; then
    venv_advice="On Debian or Ubuntu, ask whoever looks after this computer \
to install the python3-venv package, then run this script again."
fi
"$python" -m venv --clear "$env_dir" || stop "Python could not make the \
private environment in $env_dir. $venv_advice"
venv_python="$env_dir/bin/python"

say "the libraries from the public package index, each checked against the lock's hash"
PIP_CONFIG_FILE=/dev/null "$venv_python" -m pip install --isolated \
    --disable-pip-version-check \
    --index-url https://pypi.org/simple --only-binary=:all: \
    --require-hashes -r "$lock" \
    || stop "pip could not take the libraries from the public package index, \
pypi.org (its words are above). If it could not reach pypi.org, this computer \
has no way to the public index here: bring in the whole synthtwin bundle for \
this computer, which carries every library, and install it with its \
sh scripts/install.sh, which needs no internet. If it found no matching file, this computer is older than \
the locked files serve: SHARED-LINUX-COMPUTER.md in this folder, under 'An \
older Linux', says what to do. Then run this script again."
say "synthtwin from the bundle's wheelhouse, with no internet"
PIP_CONFIG_FILE=/dev/null "$venv_python" -m pip install --isolated \
    --disable-pip-version-check \
    --no-index --no-deps --find-links "$wheels" synthtwin \
    || stop "pip could not install synthtwin from $wheels. Download the \
synthtwin bundle again, unzip it whole into a new folder, and run this script \
again from there; if it stops here again, send the lines above to whoever \
looks after synthtwin."

say ""
"$env_dir/bin/synthtwin" doctor
status=$?

say ""
say "synthtwin is installed. Now, in this window, and in each new terminal"
say "window, switch its private environment on first, then type the commands"
say "as INSTALL.txt writes them and as synthtwin prints them:"
say "  source \"$env_dir/bin/activate\""
say "  synthtwin profile my-table.csv"
exit "$status"
