# synthtwin on a shared Linux research computer

Some institutions give researchers a shared Linux computer for sensitive
data: often an **interactive notebook service** (a web page with
notebooks and a terminal), a **batch job scheduler** (you hand it a job,
it runs the job when a computer is free) and a **protected storage
area** that holds the data. This page says how to install synthtwin
there, with the public Python index or with no internet, how to run it,
how to keep a long run going, how much memory and time to ask for, and
where to keep the files. It uses generic words; your computer's staff
know the local names.

## 1. In short

- Install one of two ways, each checking every file by its hash. **The
  simple way**, if your protected area allows downloads from the public
  Python index (pypi.org): bring in synthtwin's **small package**, a few
  megabytes, and type `sh scripts/install-from-public-index.sh`; the
  libraries come from the index, each checked against the hash the
  package pins for it. **Otherwise**, bring in the whole **Linux
  bundle**, which carries every library, and type `sh
  scripts/install.sh`, with no internet (section 3). Both need a Linux
  whose system library is version 2.28 or later; on an older one read
  "An older Linux" in section 3.
- On a **notebook service**, choose at least **16 GB** of memory when you
  start the session (32 GB for a table of 2 million rows or more), open a
  **Terminal**, and start a long run with `--background`: it goes on when
  the browser closes. Come back to the page before the service ends an
  idle session (sections 4 and 5).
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
3. **May programs be downloaded from the public Python index (pypi.org)
   inside the protected area?** If so, the small package is the simple
   way (section 3); if not, the whole bundle carries everything (section
   3, the offline way). Ask too how files come into the protected area
   and how results leave it, and who approves each
   (`FIRST-RUN-CHECKLIST.md`).
4. **How much memory, and how many hours, may one notebook session or
   one batch job have?** Does an idle notebook session end, and after
   how long? Does a running program count as activity?
5. **Which folders are kept, and which are cleared** (scratch areas are
   often emptied after some weeks)? **Is my home folder on a network
   share**, and is there a disk of the computer itself that is kept for
   me (section 7)?

## 3. Install: two ways

Both ways install the same files: `requirements-install.lock` pins each
library by its SHA-256, and pip checks every file against it. Both make a
private environment, `.venv`, inside the folder you unzipped, and both
end with `synthtwin doctor`. The first check of each prints the way it
is taking, beginning `Route:`.

### The simple way: the small package, the libraries from the public Python index

Use it if your protected area allows downloads from the public Python
index (pypi.org); ask the staff if you do not know (section 2). To see
whether a terminal reaches the index, type:

```
python3 -c "import urllib.request; urllib.request.urlopen('https://pypi.org/simple/', timeout=15); print('reached')"
```

`reached` means it does; an error ending in `timed out` or `Network is
unreachable` means it does not, and the offline way below is the one.

1. **Get the small package**, `synthtwin-<version>-public-index.zip`: a
   few megabytes holding synthtwin's own code, the lock that pins every
   library by its SHA-256, and the scripts, the same for every computer.
   Version 0.1.1's is on its release page,
   <https://github.com/alfredocr05/synthtwin/releases/tag/v0.1.1>, with
   its SHA-256 in the file `SHA256SUMS` beside it; take it from there.
   For a later change, the project's automatic tests make it, install it from the public
   index on a Linux of system library 2.31 and Python 3.11.4, and keep
   it for 90 days as the download `synthtwin-public-index` on the test
   run's page, with its SHA-256 written beside it ("Then get the
   synthtwin bundle" in the project's `docs/TECHNICAL.md` says where).
   GitHub hands that download over
   zipped once more: unzip it first, on the computer you downloaded it
   to, and take the `synthtwin-<version>-public-index.zip` inside it.
   Bring that zip into a folder of yours that is kept, the way your
   institution has files enter the protected area.
2. **Check it arrived whole, unzip it and go into its folder:**

   ```
   sha256sum synthtwin-*-public-index.zip
   unzip synthtwin-*-public-index.zip
   cd synthtwin-*-public-index
   ```

   The line `sha256sum` prints must start with the SHA-256 published
   beside the package; if it does not, bring it again. (Where `unzip` is
   missing, `python3 -m zipfile -e synthtwin-<version>-public-index.zip
   .` does the same.)
3. **Install:**

   ```
   sh scripts/install-from-public-index.sh
   ```

   It checks every file of the package against its hash and this
   computer against what the locked libraries serve, makes `.venv`, then
   lets pip take each library from pypi.org -- named on the command, no
   other place, and no pip setting of this computer read -- built files
   only, each checked against the hash the lock pins; synthtwin itself
   comes from the package, with no internet. It ends with `synthtwin
   doctor`. If your Python is not the one typed first, name it:
   `SYNTHTWIN_PYTHON=/full/path/to/python3.11 sh
   scripts/install-from-public-index.sh`. If pip cannot reach pypi.org,
   use the offline way.
4. **Each time you open a terminal**, switch synthtwin on:

   ```
   source /full/path/to/synthtwin-<version>-public-index/.venv/bin/activate
   ```

   A batch job calls it by its full path instead (section 5).

The whole Linux bundle below holds the same script, so where the bundle
is already inside, `sh scripts/install-from-public-index.sh` in its
folder takes the same way.

### The offline way: the whole bundle, with no internet

1. **Get the bundle for Linux**, `synthtwin-<version>-linux_x86_64.zip`
   (the project's `docs/TECHNICAL.md` says where), and its SHA-256, the
   line of letters and figures published beside it.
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
   `module load` it first. If `echo $PYTHONPATH $PYTHONHOME` prints
   anything, type `unset PYTHONPATH PYTHONHOME` first: a library found
   there would be taken as installed with no hash checked, and this
   script does not yet refuse to start then, as the simple way's does.
6. **Each time you open a terminal**, switch synthtwin on:

   ```
   source /full/path/to/synthtwin-<version>-linux_x86_64/.venv/bin/activate
   ```

   A batch job calls it by its full path instead (section 5).

### An older Linux

Type `ldd --version`: the first line ends with the system library's
version. The libraries synthtwin is tested with are built for **2.28 or
later** (pyarrow needs 2.28; numpy, scipy and pandas 2.24 to 2.27). On an
older Linux -- Red Hat Enterprise Linux 7, CentOS 7 and the systems built
like them have 2.17, Ubuntu 18.04 has 2.27 -- **neither way installs**:
the public package index holds the same files, and the install stops at
its first check and says so. A newer Python does not change this, since
the system library belongs to the computer, not to Python. What to do:

- **Run synthtwin on a computer of your institution with a newer Linux
  that reaches the same protected data.** Many institutions whose batch
  computers are older offer a notebook service on a newer Linux that
  opens the same protected storage area; type `ldd --version` in its
  terminal. The twin made there is the twin.
- **Ask the staff whether the batch computers run containers** (often
  Apptainer, formerly Singularity). A container of a newer Linux brings
  its own system library, and the bundle installs inside it. Not tested.
- **Conda's own packages.** The locked versions of the libraries are
  also published as conda packages built for system library 2.17. They
  are not the files the lock pins and synthtwin has not been tested with
  them: ask whoever looks after synthtwin before relying on a twin made
  with them.

**Only Python too old** (the system library is 2.28 or later, but no
Python 3.11 to 3.14 is offered, even as a module): conda can make one in
your home folder, from its installer brought in as your institution
allows (Miniforge, from conda-forge, needs no administrator):

```
sh Miniforge3-Linux-x86_64.sh -b -p "$HOME/miniforge3"
"$HOME/miniforge3/bin/conda" create -y -p "$HOME/python311" python=3.11
SYNTHTWIN_PYTHON="$HOME/python311/bin/python3.11" sh scripts/install.sh
```

(`conda create` takes Python from conda's own index, so it needs the
internet or an offline conda folder; synthtwin's libraries then come from
the bundle as usual.)

## 4. Run it in a terminal

### On a notebook service

1. **When you start the session**, choose the memory: at least
   **16 GB**, and more for a large table (section 6 gives the figure for
   each size; the smallest a service offers, often 8 GB, holds only
   small tables, and the notebook page itself shares it). Two processors
   are enough: synthtwin runs each step on one. Name the protected
   storage area where the login form asks for it, as the staff tell you;
   it appears as a folder in the session.
2. **Open a Terminal**, not a notebook: on the start page (often called
   the Launcher) choose the tile named Terminal, or File, then New, then
   Terminal.
3. **Check the session**: `synthtwin doctor /full/path/to/my-table.csv`.
   Its memory line must say "This session or job may use" and the figure
   you chose. If it says only "This computer has" a figure far above what
   you chose, the session's limit cannot be read from inside it: trust
   the figure you chose, not the one shown.
4. **Start the run** as section 5 says: in the background for anything
   over a few minutes.
5. **Where the results go.** Everything a run writes goes into the
   folder `my-table-synthtwin` beside the table, the journey's log in its
   `.journey` folder among them: keep the table in the protected storage
   area and its folder is there too. The inside record goes into
   synthtwin's private folder, in your home folder unless you name
   another (section 7). Nothing leaves until section 8 says it may; a
   service that keeps no backup of its home folders loses what is only
   there, so keep the table and the bundle where your institution keeps
   them.

### In any terminal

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

**In a notebook terminal.** In the bundle's folder:

```
sh scripts/run-journey.sh --background /full/path/to/my-table.csv -- --person patient_no
```

It makes every check on the screen first (who each row is about, the
table, the folder), then starts the journey on its own, under `nohup`
(which every Linux has; no other program is needed), and returns at
once with three lines to type later:

```
sh scripts/run-journey.sh --status /full/path/to/my-table.csv
tail -f /full/path/to/my-table-synthtwin/.journey/journey.log
sh scripts/run-journey.sh --stop /full/path/to/my-table.csv
```

`--status` says which steps finished, whether the journey is running
now and its last lines; `tail -f` follows it (Ctrl+C stops the watching,
not the run); `--stop` stops it and the step it is in. What it says goes
into `.journey/journey.log` inside the folder of its files, which stays
in the protected area with them. One journey of a table runs at a time:
a second started in the same session is refused, but one started in
another session, or twice at the same moment, is not seen, so start
each table's journey once and use `--status` to see how far it is.

**Closing the browser does not stop it; an ended session does.** Some
notebook services end a session nobody has clicked in for a number of
hours (18 on some), and a running program does not count as a click.
Open the notebook page and click in it before that many hours have
passed, and again each time, until the journey is finished: the
journey's first words say when it started and, where the limit is 18
hours, the time to come back by. Where the limit is 18 hours, a run of
30 hours needs one visit in between, and one of 62 hours three. A
service may also close for planned maintenance, which ends every
session: ask the dates before a run of more than a day. If the session
ended all the same, start a session again and type the same
`--background` line: the finished steps are skipped and the journey goes
on from the step it was in. Do not try to keep a session open with a
program that pretends you are active; for a run of several days, ask the
staff for a batch job instead.

The `nohup` line of earlier releases still works the same way:
`nohup sh scripts/run-journey.sh /full/path/to/my-table.csv -- --person
patient_no > journey.log 2>&1 &` (keep `journey.log` inside the
protected area).

The journey asks nothing, so name on its line what only you know:
everything after `--` goes to the describe step, for example
`-- --person patient_no` for the column that says which patient a row
belongs to (without it the twin keeps nothing about each patient's
rows), and `--stay visit_no` beside it for a column that numbers a stay,
a visit or an operation of the patient. It will not start without
saying who each row is about: a line
that names no `--person` column and does not say `--no-person` (put
before the table's path, for a table where every row is a different
person or no column says whose rows they are) stops at once, before any
work, writes nothing and gives the line to type, with the columns of a
text table's first row whose names say a person. The job script is not
written without one of the two either. A line that only goes on after a
finished describe step needs neither. **synthtwin answers no question
about a column for you** (the owner's ruling of 2026-12-14): where the
table raises one, the describe step writes the folder's questions file
alone and stops, and nothing after it runs. Write an answer beside each
of its questions there (`not sure` where a question offers it) and run
the same line again: the file is handed back, and once every question
about a column is answered the journey -- and any batch job of it --
runs to the end with nobody at the keyboard. Where your answers raise a
question the file did not hold, the step writes the file again, your
answers kept in it, and stops once more. To change an answer later, run
`sh scripts/run-journey.sh --again` with the same table: the whole
journey runs again with your answers. Where an answer changes what the
description publishes, the describe step stops with "This table was
summarised before under the name ..."; if the earlier description never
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
memory or time loses the step it was in.

**On a notebook service**, the memory chosen when the session starts is
the session's limit: synthtwin reads it and weighs every run against it,
and the notebook page and its programs share it. What to choose, from
synthtwin's own estimate on ordinary columns (the doctor and the first
lines of a run say it for your table):

| Table | Choose at the session's start | synthtwin's estimate of the hours, on a fast computer |
|---|---|---|
| up to 500,000 rows by 50 columns | 16 GB | about 3 |
| 1,000,000 rows by 50 columns | 16 GB | about 6 |
| 2,000,000 rows by 50 columns | 32 GB | about 10 (measured: 13 to 14 with answered questions) |
| 5,000,000 rows by 50 columns | 64 GB | about 28 |
| 10,000,000 rows by 50 columns | 128 GB | about 62 |
| 200,000 rows by 300 columns | 16 GB | about 33 |
| 1,000,000 rows by 100 columns | 32 GB | about 14 |

At a session's smallest size, often 8 GB, a table of 2,000,000 rows by 50
columns may not fit, and one of 5,000,000 rows does not: synthtwin says
so before any work, writes nothing and names the memory to choose. synthtwin runs each step on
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
is built, and the build step finds it by the description's place: keep
the description where the describe step wrote it, since a twin built
from a description moved, renamed or copied to another folder is
built from the description alone.
synthtwin refuses a temporary folder, a folder a cloud service
keeps in step with other computers, and, on a disk of the computer
itself, a folder other accounts can read; then **the twin is built from
the description alone: each column right on its own, but without the
relations between columns, and with hidden dates -- births, Excel day
numbers, day counts -- in years no date of the table takes** (the build
step names those columns), and, for every refusal but the temporary
folder, the screen says so at the end of the describe step.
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
  close it. Where synthtwin's secret file (its private key) in that
  folder shows readable by others, the run starts with a line beginning
  "WARNING: synthtwin's secret file" and goes on. Check that the folder lies inside the protected storage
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
  table there. That computer's system library is newer than 2.28; every
  library file the lock pins for Linux was read for the oldest system
  library it needs (none needs more than 2.28), and pip, told of a
  computer with system library 2.31 and Python 3.11.4, found every
  library in the bundle alone and on the public package index, each with
  its pinned hash.
- The automatic tests also install inside a container of system library
  2.31 and Python 3.11.4 (Debian 11, built like Ubuntu 20.04): the Linux
  bundle with no internet, and the small package with its libraries from
  the public Python index, each then describing, building and measuring
  an invented table there and passing the golden tests; a small package
  with one changed byte is refused before anything is made. Only a small
  package that passed is kept as the download. Its first run, with
  release 40d, stopped at its own first step, which read only the first
  line of a command's output, so nothing was installed that time; on
  release 40e it passed whole. The simple way's
  script is also tested with a stand-in Python that records what pip is
  asked to do. On a Mac the small package's way is tested only with that
  stand-in.
- The journey started with `--background` is tested from a real terminal
  that is shut down while a step runs, as a notebook service shuts one:
  every step finished. `--status` and `--stop` are tested with a
  stand-in synthtwin.
- A notebook service's session limit is read from made-up copies of the
  files Linux keeps for a container of each kind such services use, at
  every memory from 8 to 512 GB.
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
