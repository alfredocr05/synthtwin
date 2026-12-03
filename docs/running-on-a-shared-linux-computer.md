# synthtwin on a shared Linux research computer

Some institutions give researchers a shared Linux computer for sensitive
data: often an **interactive notebook service** (a web page with
notebooks and a terminal), a **batch job scheduler** (you hand it a job,
it runs the job when a computer is free) and a **protected storage
area** that holds the data. This page says how to install synthtwin
there with no internet, how to run it, how to keep a long run going, how
much memory and time to ask for, and where to keep the files. It uses
generic words; your computer's staff know the local names.

## 1. In short

- Install from the **Linux bundle**, with no internet: unzip it, then
  `sh scripts/install.sh` (section 3).
- Check with `synthtwin doctor my-table.csv`. On a shared computer it
  says how much memory **this session or job** may use, which is often
  far less than the computer has, and synthtwin weighs every run against
  that figure (section 6).
- For a table of more than a few hundred thousand rows, run it as a
  **batch job**: synthtwin writes the job script for you, with the memory
  and hours to ask for, and a job that is stopped goes on where it
  stopped when you submit it again (section 5).
- Keep everything in folders that are **kept**, never in a scratch area
  that is cleared after some days. Keep synthtwin's private record on a
  disk of the computer itself if you can, not on a network share; where
  you cannot, synthtwin still keeps it there and the twin is the same,
  and it says so before any work: read section 7 for the precautions.

## 2. Before you start: questions for the computer's staff

1. **Which Linux, and which version of its system library?** Type
   `ldd --version` in a terminal; the first line ends with the version.
   synthtwin's Linux bundle needs **2.28 or later** (Red Hat Enterprise
   Linux 8 or later and the systems built like it, Debian 10 or later,
   Ubuntu 20.04 or later). On an older system the install stops and
   says so.
2. **Which Python 3.11, 3.12, 3.13 or 3.14 can I use**, on the notebook
   service and on the batch computers? Type `python3 --version`. On many
   shared computers other versions are offered as modules: `module avail
   python` lists them and `module load` with the name shown switches one
   on.
3. **Is there internet inside the protected area?** This page assumes
   there is none: the bundle carries everything.
4. **How much memory, and how many hours, may one notebook session or
   one batch job have?** Does an idle notebook session end, and after
   how long? Does a running program count as activity?
5. **Which folders are kept, and which are cleared** (scratch areas are
   often emptied after some weeks)? **Is my home folder on a network
   share**, and is there a disk of the computer itself that is kept for
   me (section 7)?

## 3. Install, with no internet

1. **Get the bundle for Linux**, `synthtwin-<version>-linux_x86_64.zip`
   (the README says where), and its SHA-256, the line of letters and
   figures published beside it.
2. **Bring it into your folder** on the shared computer, the way your
   institution has files enter the protected area. Put it in a folder
   that is kept (your home folder or a project folder), never a scratch
   area: the installed program lives in it.
3. **Check it arrived whole.** In a terminal, in that folder:

   ```
   sha256sum synthtwin-*-linux_x86_64.zip
   ```

   The line it prints must start with the SHA-256 published beside the
   bundle. If it does not, the file was damaged on the way: bring it
   again.
4. **Unzip it and go into its folder:**

   ```
   unzip synthtwin-*-linux_x86_64.zip
   cd synthtwin-*-linux_x86_64
   ```

   (Where `unzip` is missing, `python3 -m zipfile -e
   synthtwin-<version>-linux_x86_64.zip .` does the same.)
5. **Install:**

   ```
   sh scripts/install.sh
   ```

   It checks every file of the bundle against its hash, makes a private
   environment, `.venv`, inside the bundle's folder, installs synthtwin
   and its libraries from the bundle alone, and ends with `synthtwin
   doctor`. It needs no internet and no administrator. If your Python is
   not the one typed first, name it:
   `SYNTHTWIN_PYTHON=/full/path/to/python3.11 sh scripts/install.sh`, or
   `module load` it first.
6. **Each time you open a terminal**, switch synthtwin on:

   ```
   source /full/path/to/synthtwin-<version>-linux_x86_64/.venv/bin/activate
   ```

   A batch job calls it by its full path instead (section 5).

## 4. Run it in a terminal

On a notebook service, open a **Terminal** (not a notebook cell). Then:

```
synthtwin doctor /full/path/to/my-table.csv
synthtwin twin /full/path/to/my-table.csv
```

`twin` writes everything into the folder `my-table-synthtwin` beside the
table; add `--out-dir FOLDER` to write into a folder of your own that
already exists. Before any hour of work synthtwin estimates the memory
and the hours the run needs and compares them with what **this session
or job may use**: where the run does not fit, it stops before starting,
writes nothing, and says how much memory to ask for. A table of more
than a few hundred thousand rows takes hours: run it as section 5 says.

## 5. A long run

A run can be stopped from outside: a notebook session that ends (many
services end a session that has been idle for some hours, and some do
not count a running program as activity), a batch job that reaches its
time limit, a restart of the computer. synthtwin's journey is four steps
-- **describe** the table, **build** the twin, **measure** it, and the
five twin-versus-real **checks** -- and each step writes its files whole
when it finishes. A step cut in the middle loses its own hours and is
run again from its beginning; a finished step is never lost.

`scripts/run-journey.sh`, in the bundle, runs the four steps one after
another, marks each one finished, and when run again skips the finished
ones and starts the first unfinished one. For a table of 2,000,000 rows
by 50 columns the four steps took about 3.4 hours, 3.7 hours, 2.5 hours
and 20 minutes on a fast computer (and about 3.2 hours more for a second
describe with answered questions); a shared computer's processor is
often slower.

**As a batch job (best for anything over a few hours).** In the bundle's
folder:

```
.venv/bin/python scripts/job_script.py /full/path/to/my-table.csv -- --person patient_no > synthtwin-job.sh
```

Its first lines say what synthtwin expects the run to need and what the
job asks for: memory (the largest step at its most, and a third more)
and hours (twice synthtwin's own estimate, never under two), on one
processor. It holds the request lines of three common schedulers; yours
reads only its own. Submit it the way your computer takes jobs, usually
`qsub synthtwin-job.sh` or `sbatch synthtwin-job.sh`. If the job is
stopped before the end, submit the same file again: it goes on from the
first unfinished step. Each single step must fit in one job's time.

**In a notebook terminal (a few hours).**

```
nohup sh scripts/run-journey.sh /full/path/to/my-table.csv -- --person patient_no > journey.log 2>&1 &
```

The run then goes on when the browser is closed; `tail -f journey.log`
shows how far it is. If the session itself ends, the run stops with it:
open a session again and type the same line, and it goes on from the
first unfinished step. Do not try to keep a session open with a program
that pretends you are active; ask the staff for a longer session, or use
the batch scheduler.

The journey asks nothing, so name on its line what only you know:
everything after `--` goes to the describe step, for example
`-- --person patient_no` for the column that says which patient a row
belongs to (without it the twin keeps nothing about each patient's
rows). It will not start without saying who each row is about: a line
that names no `--person` column and does not say `--no-person` (put
before the table's path, for a table where every row is a different
person or no column says whose rows they are) stops at once, before any
work, writes nothing and gives the line to type, with the columns of a
text table's first row whose names say a person. The job script is not
written without one of the two either. A line that only goes on after a
finished describe step needs neither. The questions it could not ask are
written into the folder's questions file. After answering them there, run
`sh scripts/run-journey.sh --again` with the same table: the whole
journey runs again with your answers. Where an answer changes what the
description publishes, the describe step stops with "This table was
described before under the name ..."; if the earlier description never
left the protected area, add `--replace-description` after `--` and run
the same line again.

## 6. How much memory and how many processors

On a shared computer a session or job is held to the memory it was
given, which the computer's own memory does not show: a session of 6 GB
on a computer of 384 GB is stopped the moment it passes 6 GB. synthtwin
reads that limit and weighs every run against the smaller of the two,
and `synthtwin doctor` says which it used, for example: *This session or
job may use 6.0 GB of memory, a limit the system it runs under sets
(...); the computer itself has 384.0 GB.* It also says how many of the
computer's processors the session or job may use.

What to ask for, as `scripts/job_script.py` works it out from
synthtwin's own estimate (ordinary cells; your table's own first lines
may give more or less):

| Table | Memory to ask for | Hours to ask for |
|---|---|---|
| 500,000 rows by 50 columns | 6 GB | 7 |
| 2,000,000 rows by 50 columns | 18 GB | 21 |
| 200,000 rows by 300 columns | 14 GB | 66 |
| 10,000,000 rows by 50 columns | 100 GB | 125 |

These ask for more than a run usually uses (an invented table of
2,000,000 rows by 50 columns used 3.9 GB at its highest step and took
about 14 hours on a fast laptop), because a job stopped for want of
memory or time loses the step it was in. synthtwin runs each step on
**one processor** today: asking for more processors does not make it
faster. [memory-and-time.md](memory-and-time.md) gives the memory and
hours of many more sizes.

Some schedulers limit a job's *virtual* memory rather than the memory it
uses; libraries reserve more of the first than they use. If a job is
stopped for memory while the figures above say it fits, ask the staff
how memory is limited there.

## 7. Where to keep the files

**Folders that are kept.** Keep the bundle, your table and the folder
synthtwin writes into in your home folder, a project folder or the
protected storage area, never in a scratch area that is cleared after
some days, and never in a temporary folder such as `/tmp`, which is
emptied when a session or job ends.

**synthtwin's private folder.** synthtwin keeps a private folder for
your account: by default `.local/share/synthtwin` in your home folder,
or `synthtwin` inside the folder the variable `XDG_DATA_HOME` names. It
holds the inside record of each table -- the rich description that
carries the relations between columns, which never leaves the computer
-- and the build step reads it, so it must still be there when the twin
is built. synthtwin refuses a temporary folder, a folder a cloud service
keeps in step with other computers, and, on a disk of the computer
itself, a folder other accounts can read; then **the twin is built from
the description alone: each column right on its own, but without the
relations between columns**, and, for every one of them but the
temporary folder, the screen says so at the end of the describe step.
It never refuses a network share.

**Keep the private record off a network share if you can; if you
cannot, it still works, and these are the precautions.** On many shared
computers the home folders and the protected storage area are on a
network share. To see what yours is on, type `df -T ~` and read the
column *Type*: `nfs`, `nfs4`, `cifs`, `ceph`, `gpfs`, `lustre` or
`beegfs` is a network share.

- **If you can**, ask the staff for a folder on a disk of the computer
  itself that is kept, and point synthtwin's private folder there, in
  every terminal and in the job script (where the line is ready, behind
  a `#`):

  ```
  export XDG_DATA_HOME=/that/disk/your-name
  mkdir -p "$XDG_DATA_HOME" && chmod 700 "$XDG_DATA_HOME"
  ```

- **If you cannot, it still works.** synthtwin writes the inside record
  on the network share and builds the twin from it exactly as on the
  computer's own disk: the same description and the same twin, byte for
  byte. It says so before any work -- at the start of the describe step
  and in `synthtwin doctor`, in a message that begins "Your private
  synthtwin folder, ..., is on a network drive or another disk" -- and
  never only at the end.
- **The precautions on a network share.** Check that the private folder
  is yours alone (`ls -ld "$XDG_DATA_HOME/synthtwin"`, or
  `ls -ld ~/.local/share/synthtwin`, shows `drwx------`); synthtwin sets
  it so where the share allows it, and where the share does not, its
  message says the folder shows open to other accounts: ask the staff to
  close it. Where synthtwin's private key in that folder shows readable
  by others, the run starts with a line beginning "WARNING: synthtwin's
  private key" and goes on. Check that the folder lies inside the protected storage
  area. Remember that a share may be kept in copies you do not see
  (backups, snapshots), which hold the inside record too. Never move or
  copy the inside record yourself; synthtwin never copies it.

## 8. What may leave

The same rules as on any computer (the manual says which file carries
what). **Only the twin, `my-table-twin.csv`, with its report
`my-table-twin-report.txt`, and only after your institution's
approval.** The twin was built from a description of your table, not
from its rows, but its cells were worked out from facts about your real
data, so your institution's rules for material derived from real data
apply to it. **Before the twin
leaves, run the five twin-versus-real checks** (`synthtwin check
my-table.csv`, the last step of section 5's journey); `RESULT: FAIL`
means it must not leave. The description, its summary, the questions
file, the quality report, the checks' report and the inside record stay
on the shared computer, in the protected area. Every file a full run
writes carries facts computed from the real table, so the same rules
apply to each of them. The table itself, and any part, sample or copy of
it, never leaves.

## 9. What has been tested, and what has not

- The Linux bundle is built and installed by the project's automatic
  tests on a clean Linux computer with the network denied, under Python
  3.11 to 3.14, and then describes, builds and measures an invented
  table there.
- Reading a session's or job's memory and processors is tested on
  made-up copies of the files a Linux computer keeps for every program
  (both kinds of limit Linux has, at every depth), not on a real shared
  computer.
- A private folder on a network share is tested on made-up copies of
  the computer's list of drives (every kind of share named in section 7
  and more), where the description and the twin come out the same bytes
  as on the computer's own disk; not on a real network share.
- The job script has not been submitted to a real scheduler. If a line
  of it is refused, the staff will say which line your scheduler wants
  instead; the memory and hours in it stay right.
