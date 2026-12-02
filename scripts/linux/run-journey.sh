#!/bin/sh
# Run synthtwin's whole journey on one table, one step at a time, so that a
# run cut short -- a notebook session that ended, a job past its time, a
# restart of the computer -- goes on where it stopped when run again.
#
#   sh scripts/run-journey.sh TABLE [FOLDER] [SEED] [-- OPTIONS...]
#   sh scripts/run-journey.sh --again TABLE [FOLDER] [SEED] [-- OPTIONS...]
#
# TABLE is your table. FOLDER is where the files go, a folder that must
# exist; without it they go into TABLE-synthtwin beside the table, the
# folder `synthtwin twin` writes into, made if it is not there. SEED is
# which twin to build (0 if not given). Everything after -- is handed to
# the describe step as typed, for example -- --person person_no
# --identifier record_no (the options of `synthtwin profile`).
#
# The steps, each its own run of synthtwin, in this order:
#
#   describe   synthtwin profile TABLE --out-dir FOLDER
#   build      synthtwin generate FOLDER/NAME-profile.json --seed SEED --out-dir FOLDER
#   measure    synthtwin validate FOLDER/NAME-profile.json --twin FOLDER/NAME-twin.csv --out-dir FOLDER
#   check      synthtwin check TABLE --out-dir FOLDER --twin FOLDER/NAME-twin.csv
#
# Each step that finishes leaves a mark, FOLDER/.journey/STEP.done (its
# exit code), and a line in FOLDER/.journey/log.txt. Run again, the script skips every
# marked step and runs the first unmarked one from its beginning, writing
# over what that step may have left (--replace). So a run cut short loses
# the hours of the step it was in, and never those of a finished step.
# A step that ends in a problem stops the script; nothing after it runs.
#
# Where a questions file of this table is already in FOLDER (an earlier
# describe wrote it, and you may have written your answers into it), the
# describe step hands it back (--answers), as `synthtwin twin` does. After
# answering the questions, run the script with --again: every mark is
# removed and the whole journey runs again with your answers.
#
# It never asks anything, so it runs alike at a keyboard, under nohup and
# as a batch job. It uses the synthtwin of the bundle it sits in (the
# .venv folder the install script made), else the one on the PATH.

set -u

say() {
    printf '%s\n' "$*"
}

stop() {
    say ""
    say "The journey stopped: $*"
    exit 1
}

again=0
if [ "${1:-}" = "--again" ]; then
    again=1
    shift
fi
usage="give the table, and if you wish the folder, the seed and, after --, the describe step's options: \
sh scripts/run-journey.sh TABLE [FOLDER] [SEED] [-- OPTIONS...]"
[ "$#" -ge 1 ] && [ "$1" != "--" ] || stop "$usage"
table=$1
shift
given_folder=""
seed=0
if [ "$#" -ge 1 ] && [ "$1" != "--" ]; then
    given_folder=$1
    shift
fi
if [ "$#" -ge 1 ] && [ "$1" != "--" ]; then
    seed=$1
    shift
fi
if [ "$#" -ge 1 ]; then
    [ "$1" = "--" ] || stop "$usage"
    shift
fi
# What is left ("$@") is handed to the describe step as typed.

here=$(cd "$(dirname "$0")/.." && pwd)
synthtwin="$here/.venv/bin/synthtwin"
if [ ! -x "$synthtwin" ]; then
    synthtwin=$(command -v synthtwin 2>/dev/null) || stop "synthtwin is not installed beside this script \
($here/.venv) nor on the PATH. Install it from the bundle first (sh scripts/install.sh)."
fi

[ -f "$table" ] || stop "there is no file at $table. Check the spelling of the path."
name=$(basename "$table")
name=${name%.*}
if [ -n "$given_folder" ]; then
    folder=$given_folder
    [ -d "$folder" ] || stop "the folder $folder does not exist. Make it first (mkdir), or leave it out."
else
    folder="$(dirname "$table")/$name-synthtwin"
    mkdir -p "$folder" || stop "the folder $folder could not be made beside the table."
fi
case "$seed" in
    ''|*[!0-9]*) stop "the seed must be a whole number, such as 0 or 7, and it is $seed." ;;
esac

marks="$folder/.journey"
mkdir -p "$marks" || stop "the folder $marks could not be made."
log="$marks/log.txt"
if [ "$again" -eq 1 ]; then
    rm -f "$marks"/*.done
    say "$(date '+%Y-%m-%d %H:%M:%S') again: every step runs again" >> "$log"
fi

description="$folder/$name-profile.json"
questions="$folder/$name-questions.json"
twin="$folder/$name-twin.csv"

# step NAME FINE -- COMMAND...: run COMMAND unless NAME is marked; FINE lists the exit codes that finish it.
step() {
    label=$1
    fine=$2
    shift 3
    if [ -f "$marks/$label.done" ]; then
        say "$label: finished before, skipped"
        kept=$(cat "$marks/$label.done" 2>/dev/null)
        case "$kept" in
            ''|*[!0-9]*) return 0 ;;
        esac
        return "$kept"
    fi
    say ""
    say "$label: started $(date '+%Y-%m-%d %H:%M:%S')"
    say "$(date '+%Y-%m-%d %H:%M:%S') start $label" >> "$log"
    "$@"
    code=$?
    say "$(date '+%Y-%m-%d %H:%M:%S') end $label exit $code" >> "$log"
    for each in $fine; do
        if [ "$code" -eq "$each" ]; then
            printf '%s\n' "$code" > "$marks/$label.done"
            say "$label: finished $(date '+%Y-%m-%d %H:%M:%S') (exit $code)"
            return "$code"
        fi
    done
    stop "the step '$label' ended with exit code $code, and nothing after it ran. Read what synthtwin \
said above; then, once it is put right, run this script again: the finished steps are skipped."
}

answers=""
if [ -f "$questions" ] && [ ! -f "$marks/describe.done" ]; then
    answers="--answers"
fi
if [ -n "$answers" ]; then
    step describe "0" -- "$synthtwin" profile "$table" --out-dir "$folder" --replace --answers "$questions" "$@"
else
    step describe "0" -- "$synthtwin" profile "$table" --out-dir "$folder" --replace "$@"
fi
step build "0" -- "$synthtwin" generate "$description" --seed "$seed" --out-dir "$folder" --replace
step measure "0 3" -- "$synthtwin" validate "$description" --twin "$twin" --out-dir "$folder" --replace
measured=$?
step check "0 3" -- "$synthtwin" check "$table" --out-dir "$folder" --twin "$twin"
checked=$?

say ""
say "The journey is finished; its files are in $folder."
if [ "$checked" -eq 3 ]; then
    say "A twin-versus-real check FAILED: the twin must not leave this computer (read the checks' report)."
    exit 3
fi
if [ "$measured" -eq 3 ]; then
    say "The measure step missed something the description asks for: its quality report names it."
    exit 3
fi
exit 0
