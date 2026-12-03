#!/bin/sh
# Run synthtwin's whole journey on one table, one step at a time, so that a
# run cut short -- a notebook session that ended, a job past its time, a
# restart of the computer -- goes on where it stopped when run again.
#
#   sh scripts/run-journey.sh TABLE [FOLDER] [SEED] -- --person COLUMN [OPTIONS...]
#   sh scripts/run-journey.sh --no-person TABLE [FOLDER] [SEED] [-- OPTIONS...]
#   sh scripts/run-journey.sh --again ...the same...
#
# TABLE is your table. FOLDER is where the files go, a folder that must
# exist; without it they go into TABLE-synthtwin beside the table, the
# folder `synthtwin twin` writes into, made if it is not there. SEED is
# which twin to build (0 if not given). Everything after -- is handed to
# the describe step as typed, for example -- --person person_no
# --identifier record_no (the options of `synthtwin profile`).
#
# WHO EACH ROW IS ABOUT IS SAID BEFORE THE FIRST STEP. The journey never
# asks a question, and the one it needs most is which column says whose
# rows they are: without it the twin keeps no patient's rows together (a
# patient's visits in order with their dates, what stays the same for one
# patient, the effect of one row on the next). So a run that will describe
# the table stops at once, before any work and writing nothing, unless its
# line says it: `-- --person COLUMN` names the column, or --no-person says
# that no column does (every row a different person, or no column says
# whose rows they are). Where the table is text, the stop names the
# columns of its first row whose names say a person.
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

# One word as the shell reads it back from a line it is shown in: bare where it holds only letters, figures and the
# marks a path or an option is written with, else between single quotes (a single quote in it written '\''), so a
# line printed to be typed again hands the journey the same words -- a path with a space, an option's value with a
# quote -- and a mark of the shell in a name stays a letter of it (release 40b's outside review, item 3).
quoted() {
    case "$1" in
        '') printf "''" ;;
        *[!A-Za-z0-9_./:=@%+,-]*) printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")" ;;
        *) printf '%s' "$1" ;;
    esac
}

again=0
no_person=0
flags=""
while [ "$#" -ge 1 ]; do
    case "$1" in
        --again) again=1; flags="$flags --again" ;;
        --no-person) no_person=1 ;;
        *) break ;;
    esac
    shift
done
usage="give the table, and if you wish the folder, the seed and, after --, the describe step's options: \
sh scripts/run-journey.sh TABLE [FOLDER] [SEED] -- --person COLUMN [OPTIONS...]"
[ "$#" -ge 1 ] && [ "$1" != "--" ] || stop "$usage"
table=$1
shift
given_folder=""
seed=0
typed=""
if [ "$#" -ge 1 ] && [ "$1" != "--" ]; then
    given_folder=$1
    typed=" $(quoted "$1")"
    shift
fi
if [ "$#" -ge 1 ] && [ "$1" != "--" ]; then
    seed=$1
    typed="$typed $(quoted "$1")"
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
fi
case "$seed" in
    ''|*[!0-9]*) stop "the seed must be a whole number, such as 0 or 7, and it is $seed." ;;
esac

# The words of a column's name that say a person, and the words that may stand beside them: synthtwin's own lists
# (asking.PERSON_WORDS and asking.PERSON_KEY_WORDS; a test holds them alike). A name says a person where one of its
# words is a person's and every other is one of the two lists' or figures (`patient_no`, `Subject ID`; not
# `member_count`), as synthtwin's own rule reads a name (asking.names_a_person).
person_words="beneficiary client enrollee individual member participant pat patid patient patientid person \
personid pid ptid resident subject subjectid subjid usubjid"
person_key_words="code guid id ident identifier key nbr no nr num number pseudo ref reference sk surrogate uid"

# The columns of a text table's first row whose names say a person, one a line; none for a workbook or a file of
# another system, whose first row this script cannot read. A name's words are cut at every mark that is neither a
# letter nor a figure and before a capital that follows a small letter or a figure, as synthtwin cuts them (letters
# outside A to Z are read as marks here: such a name is not named, and the stop is the same).
person_columns() {
    # (always called inside $(...), so the byte-wise reading below stays in that subshell)
    LC_ALL=C
    export LC_ALL
    case "$table" in
        *.csv|*.CSV|*.tsv|*.TSV|*.txt|*.TXT|*.tab|*.TAB) ;;
        *) return 0 ;;
    esac
    bom=$(printf '\357\273\277')
    first=$(head -n 1 "$table" 2>/dev/null | tr -d '\r')
    first=${first#"$bom"}
    printf '%s\n' "$first" | tr ',;|\t' '\n\n\n\n' | tr -d '"' | while IFS= read -r column; do
        [ -n "$column" ] || continue
        says=0
        other=0
        for word in $(printf '%s\n' "$column" | sed 's/\([a-z0-9]\)\([A-Z]\)/\1 \2/g' | tr 'A-Z' 'a-z' \
                | tr -c 'a-z0-9\n' ' '); do
            case " $person_words " in
                *" $word "*) says=1; continue ;;
            esac
            case " $person_key_words " in
                *" $word "*) continue ;;
            esac
            case "$word" in
                *[!0-9]*) other=1 ;;
            esac
        done
        if [ "$says" -eq 1 ] && [ "$other" -eq 0 ]; then
            printf '%s\n' "$column"
        fi
    done
}

# WHO EACH ROW IS ABOUT, SAID BEFORE ANY WORK. A finished describe step is not run again, so a run that goes on
# after it needs nothing; every run that will describe the table does.
# A declaration names a column only with a name in it: `--person` with nothing after it, with an empty word or with
# another option after it, and `--person=` alone, stop here as they would at the describe step -- before a folder or
# a job is made (release 40b's outside review, item 7).
person_named=0
person_empty=0
after_person=0
for option in "$@"; do
    if [ "$after_person" -eq 1 ]; then
        after_person=0
        case "$option" in
            ''|--*) person_empty=1 ;;
            *) person_named=1 ;;
        esac
        continue
    fi
    case "$option" in
        --person) after_person=1 ;;
        --person=) person_empty=1 ;;
        --person=*) person_named=1 ;;
    esac
done
if [ "$after_person" -eq 1 ] || [ "$person_empty" -eq 1 ]; then
    stop "--person needs the name of the column that says which patient each row belongs to, for example \
-- --person patient_no. Nothing was run and nothing was written."
fi
if [ "$person_named" -eq 1 ] && [ "$no_person" -eq 1 ]; then
    stop "--no-person says no column names the person, and --person names one. Give one of the two."
fi
if [ "$person_named" -eq 0 ] && [ "$no_person" -eq 0 ] \
    && { [ "$again" -eq 1 ] || [ ! -f "$folder/.journey/describe.done" ]; }; then
    found=$(person_columns)
    example=patient_no
    if [ -n "$found" ]; then
        example=$(quoted "$(printf '%s\n' "$found" | head -n 1)")
    fi
    rest=""
    for option in "$@"; do
        rest="$rest $(quoted "$option")"
    done
    shown=$(quoted "$0")
    shown_table=$(quoted "$table")
    say "The journey did not start: nothing was run and nothing was written."
    say ""
    say "It never asks a question, so say first, on its line, who each row of your table is about."
    say "If one patient can stand on several rows (visits, orders, results), name the column that says"
    say "which patient each row belongs to, after --, for example:"
    say ""
    say "  sh $shown$flags $shown_table$typed -- --person $example$rest"
    if [ -n "$found" ]; then
        say ""
        say "The first row of $table names a column whose name says a person:"
        printf '%s\n' "$found" | while IFS= read -r column; do say "  $column"; done
    fi
    say ""
    say "Without it the twin keeps each column and the relations inside one row, but not a patient's"
    say "rows together: each patient's visits in order with their dates, what stays the same for one"
    say "patient and the effect of one row on the next are lost, so a mixed model, a GEE or a count of"
    say "visits per patient run on the twin would not give the real table's answer."
    say ""
    say "If every row is a different person, or no column says whose rows they are, say so instead:"
    say ""
    say "  sh $shown$flags --no-person $shown_table$typed${rest:+ --$rest}"
    exit 1
fi
if [ -z "$given_folder" ]; then
    mkdir -p "$folder" || stop "the folder $folder could not be made beside the table."
fi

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
