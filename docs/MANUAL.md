# synthtwin: the manual

This manual is for the physician who holds the table and makes its
twin: you run synthtwin on the protected computer, answer its questions,
check the twin and hand it on. It says what to type, what each question
means, what the twin is and is not, what it can and cannot tell you, and
what to do when synthtwin refuses something. The technical description,
`TECHNICAL.md` beside this page, is the long account for whoever reviews
or changes synthtwin; this page is the short one. The messages quoted here are
release 40f's own words. Before the first run on a real table, go
through `FIRST-RUN-CHECKLIST.md`, beside this page: what to settle
before, during and after the run, what may be copied out and who signs
what.

## Quick start

Six steps take you from your table to a checked twin. The commands below
are for a Linux research computer reached through a notebook service
with a terminal, or any other Linux computer. On a Mac the steps are the
same with the small package or the macOS bundle (its name ends in
`macos_arm64` where the Linux one's ends in `linux_x86_64`) and `shasum
-a 256` where step 1 types `sha256sum`. On a protected Windows computer, steps 1 to 3 are the
ready folder's (`windows-install.md`, beside this page) and steps 4 to 6
are typed the same way in the window it opens; version 0.1.1 does not
offer the ready folder (section 3), so with it steps 1 to 3 are the
Windows bundle's, from "Installing" in `TECHNICAL.md`, beside this page.

**One rule for the whole run: do not move, rename or copy any file
synthtwin writes until the whole run has finished -- the twin built and
checked (step 6).** A description moved, renamed or copied before the
twin is built no longer finds synthtwin's private record, so the twin
loses every relation the inside record carries -- it keeps only the
tables of counts the description publishes -- and writes birth dates
and other hidden dates in years no date of your table takes.

**What you need first.** If your protected area allows downloads from
the public Python index, synthtwin's small package (a zip named like
`synthtwin-0.1.1-public-index.zip`, a few megabytes; its libraries come
from the index as it installs); otherwise the whole synthtwin bundle for
your kind of computer (for Linux, a zip named like
`synthtwin-0.1.1-linux_x86_64.zip`, which carries every library). Either
with the SHA-256 published beside it, brought into the protected area
the way your institution lets files in; Python 3.11, 3.12, 3.13 or 3.14 on that
computer (type `python3 --version`; on many shared computers
`module avail python` lists others and `module load` switches one on);
and your table as one file of at least 20,000 rows, in a folder that is
kept (never a scratch or temporary folder).

**Open a terminal.** On a notebook service, choose the session's
memory when you start it -- at least 16 GB, 32 GB for a table of 2
million rows or more (`running-on-a-shared-linux-computer.md`, section
6) -- then open a terminal rather than a notebook: on its start page
(often called the Launcher) choose the tile named Terminal, or from the
menu choose File, then New, then Terminal. A window with a blinking cursor opens. You type a command
there and press Enter. If you cannot find it, ask the computer's staff
for "a terminal in the notebook service".

1. **Check that the zip arrived whole.** In the folder that holds it,
   for the small package:

   ```
   sha256sum synthtwin-*-public-index.zip
   ```

   or, for the whole bundle, `sha256sum synthtwin-*-linux_x86_64.zip`.
   It prints one long line of letters and figures. It must start with
   the SHA-256 published beside the zip -- for version 0.1.1, the line
   naming the zip in `SHA256SUMS` on its release page,
   <https://github.com/alfredocr05/synthtwin/releases/tag/v0.1.1>; if it
   does not, bring it in again. (A zip downloaded from the project's automatic tests comes
   zipped once more: unzip that download first, before it is brought in,
   and bring in the zip inside it.)
2. **Unzip and install it** (once). The small package, the simple way,
   if your protected area allows downloads from the public Python index:

   ```
   unzip synthtwin-*-public-index.zip
   cd synthtwin-*-public-index
   sh scripts/install-from-public-index.sh
   ```

   Otherwise the whole bundle, with no internet:

   ```
   unzip synthtwin-*-linux_x86_64.zip
   cd synthtwin-*-linux_x86_64
   sh scripts/install.sh
   ```

   Either checks every file against its hash -- the small package's
   libraries too, as they come from the index -- runs `synthtwin doctor`
   and ends with "synthtwin is installed" and the line to switch it on.
   If your Python is not the one `python3` names, put
   `SYNTHTWIN_PYTHON=/full/path/to/python3.11` before `sh` on the same
   line.
3. **Switch synthtwin on**, in this window and in every new terminal,
   in the folder you unzipped (`synthtwin-0.1.1-public-index` or
   `synthtwin-0.1.1-linux_x86_64`):

   ```
   source .venv/bin/activate
   ```

   From another folder, give the full path:
   `source /full/path/to/synthtwin-0.1.1-public-index/.venv/bin/activate`
   (or the bundle's folder in its place).

4. **Check the computer against your table:**

   ```
   synthtwin doctor /full/path/to/my-table.csv
   ```

   One line per check, each marked `ok`, `note` or `PROBLEM`. It never
   opens the table; it weighs its size against the memory this session
   or job may use, which on a shared computer is often far less than
   the computer has, and says so ("This session or job may use ... of
   memory, a limit the system it runs under sets"). "Every check
   passed" means go on. Do what each `PROBLEM` line says first.
5. **Make the twin.** Does your table hold typed notes, times, scores or
   postal codes? Then read "Prepare your table" first, the one page at the
   end of section 2. The line to type:

   ```
   synthtwin twin /full/path/to/my-table.csv
   ```

   synthtwin reads the whole table, then puts its questions on the
   screen in one round (section 5; a few may follow once the files are
   written). Each question numbers its answers and says under each what
   it does to the twin and what it shows of your values under HIPAA;
   **type the answer that fits at every one: pressing Enter alone
   answers nothing** (synthtwin then shows the answers again and waits),
   and no answer is marked as the one to take. Where you are not sure
   about a column that may point to a patient, its "not sure" answer
   keeps it hidden. The first questions are about who each row is
   about: where one column's name says it is the patient (for example
   `patient_no`), the screen says so and how many different values it
   holds; type the answer that says it is the patient, or type the name
   of the column that says which patient a row belongs to. A last screen
   headed "BEFORE ANYTHING IS WRITTEN" says what will be hidden, capped
   at 90, left blank and released; type `go` there to start the writing.
   Where a column was made up because a question is still open, because
   your answer kept it hidden or because some of its values belong to
   too few patients, the run's last
   block, "MADE-UP COLUMNS", names every column whose values the twin
   made up, why, and, where an answer can bring one back, how. Everything goes
   into the
   folder `my-table-synthtwin` beside the table (section 4). On a large
   table the questions appear only after the whole table has been read,
   which takes hours: for a table of more than a few hundred thousand
   rows use the long run below instead.
6. **Check the twin against your table** before it leaves:

   ```
   synthtwin check /full/path/to/my-table.csv
   ```

   Five checks, each PASS or FAIL, then the answer on the last line:
   `RESULT: PASS. The twin passed all five checks. It may leave this
   computer once your institution approves` or `RESULT: FAIL ... Do not
   let this twin leave this computer`, with what to do next (section 6).

**A run that takes hours, kept going when the window closes.** The
bundle's journey helper runs the same steps one after another with no
questions, and, typed again, goes on from the first step that did not
finish. In the folder you unzipped (the small package's or the
bundle's):

```
sh scripts/run-journey.sh --background /full/path/to/my-table.csv -- --person patient_no
```

Name your patient column after `--person`: nobody is at the keyboard to
answer that question, and without it the twin keeps nothing about each
patient's rows. Where another column numbers a stay, a visit or an
operation of the patient, name it after `--stay` on the same line;
without that the first run asks about it in the questions file and
stops. The journey will not start until its line says the patient: a
line with neither `-- --person` nor `--no-person` stops at once, writes
nothing, and gives the line to type, naming the columns of a text
table's first row whose names say a person. Where every row is a
different patient, or no column says whose rows they are, put
`--no-person` before the table's path instead. **synthtwin answers no
question about a column for you** (the owner's ruling of 2026-12-14):
where the table raises one that nobody at the keyboard can answer, the
first run writes the questions file alone and stops, saying so; write
an answer beside each of its questions (section 5) and run the same
line again. Once every question about a column is answered there, the
journey runs to the end with nobody at the keyboard.
`--background` makes these checks on the screen, then starts the run on
its own (under `nohup`, which every Linux has) and returns at once with
the lines that show how far it is (`--status` in place of
`--background`), follow it (`tail -f`) and stop it (`--stop`); what it
says goes into `.journey/journey.log` inside the folder of its files.
The run goes on when the browser is closed. If the session itself ends,
the run stops with it -- and some notebook services end a session that
nobody has clicked in for some hours (18 on some), a running program not
counting: open the notebook page and click in it before then, and again
each time until the run is finished. If the session ended all the same,
open a terminal again, go to the folder you unzipped and type the same line;
the finished steps are skipped. For a run of several days a batch job is
safer: `running-on-a-shared-linux-computer.md`, section 5, says how
synthtwin writes the job script for you.

**How long it takes.** Measured on invented tables on a recent Apple
laptop, the whole journey with one round of answers: 20,000 rows by 20
columns about 2 minutes, by 50 columns about 7 minutes; 100,000 rows by
50 columns about 35 minutes; 500,000 by 50 about 2.7 hours; 2,000,000 by
50 about 14 hours. A shared computer's processor may be slower. Writing
the twin takes longer than with version 0.1.0 where a table has such
columns: lists of words two to four times as long, notes that hold two
numbers about twice as long. `memory-and-time.md`, beside this page, gives
the memory and hours of every size, and synthtwin itself says before a
long run what it expects.

**What may leave the protected area.** Only the twin
(`my-table-twin.csv`, or a file of your table's kind) and its report
(`my-table-twin-report.txt`), only after `RESULT: PASS`, and only after
your institution approves. Everything else stays inside: the table, the
description, its summary, the questions file, the quality report, the
checks' report, the journey's log (`.journey/journey.log`, or a
`journey.log` you named: it repeats what the screen printed, real labels
and counts among it) and synthtwin's private folder.

**The three things that most often stop a run, and the fix.**

| The screen says | The plain fix |
| --- | --- |
| "synthtwin makes twins of large tables only, and this table is below its floor" | The table has fewer than 20,000 rows that hold a value, or fewer than 1,000 patients where patients have several rows. Describe the whole extract, not a sample; combine sites or years into one table. |
| "It does not fit on this computer" or "It does not fit: this run may use ..." | The run needs more memory than this computer, session or job has. Ask for a session or a job with at least the memory the message names, or keep only the columns your analysis needs, saved as a table of their own. |
| "synthtwin stopped because something is already at one of the names it would write" | An earlier run's files are there. Add `--replace` to the same command to write over them, or move them away. |

## 1. What the twin is, and what it is not

**What it is.** A made-up table with the same columns, the same number
of rows and the same kind of file as yours (a SAS dataset's twin is SAS
transport). Each column behaves like your column: the same kinds of
values, the same spread, the same common labels and the same share of
empty cells. The relations between columns come from the inside record,
a model of your table that synthtwin fits on the protected computer and
keeps there: a twin drawn from it keeps how a number or a label depends
on the columns before it, which cells are empty together and, where a
column says which patient a row belongs to, each patient's rows in order
with their dates as one timeline, each patient's number of rows (a
sicker patient holding more visits or more results), and on a table of
one test a row part of each test's tie to the patient's facts and other
tests over the table's own time column. Where you answer that a column
numbers a stay, a visit or an operation of the patient, it keeps each
stay's rows together inside its patient, the stay's own facts once a
stay. Every date it draws, in any spelling synthtwin reads
(`3/14/21 7:05` among them), keeps the real month, weekday and time of
day and its order and spacing within the row, with the day of the
month made up; two clocked times of one day keep their real interval,
and a stored length of stay is placed on its dates. Each date is one a
patient, one a stay or one a row, as on your table: a patient has one
birth and one death date, a stay one admission and one discharge,
whether or not you name the stay. The two numbers of a cell such as
`120/80` go with the rest of the row as any other number does. A number
that counts days, weeks, months or years goes with the dates: survival in
months is the time between the two dates of its row, and a patient's age,
study week or months since enrolment rise from one row to the next by the
time between them, where the number agrees with the dates on nearly every
row of your table (80 in 100 for two dates of one row, 98 in 100 from one
row of a patient to the next). The last three are new in version 0.1.1.
Record numbers, names, places and the other identifiers the Safe Harbor
rule lists (45 CFR 164.514(b)(2)) are made up wherever synthtwin reads a
column as one of them or you name it so.

Release 40 carries more of a table's own rules inside those relations,
each measured on the project's invented tables of 20,000 rows: a
question asked only after a yes stays empty exactly where it was not
asked; a number stays within the bound another sets (years smoked
within the age less twelve); a stored case length equals its two clock
times; a yes or no keeps its effect on later numbers; and, inside each
patient, a visit's lines are numbered from 1, with at most one primary
line a visit and no code twice on a visit (each such rule broke on at
most 0.13 per cent of groups, against 5 to 100 per cent before).

Release 40e keeps three more, measured the same way: a questionnaire
total stays the sum of its items on every row (6.9 per cent of rows
differed before); a laboratory value written test by test stands only
on the rows of the tests that have one (an invented table in the layout
of a common research data model had put numbers on 84.5 per cent of a
blood-type test's rows); and in a long table of questions and answers
where some answers are dates, the yes-or-no answers, short numbers and
common answer words (never to always, none to severe, home or facility
and the like) keep their counts, an answer fewer than 11 patients give
being pooled as every rare label is, while the date answers and the
free-text answers stay made up (the date answers in years no date of
your table takes). A total keeps its items' sum only where its own column is
described: if the screen lists it among the columns that may name a
person, a place or a date (section 5), type its name, or its values are
held back and made up.

In release 40f (and until the owner's ruling of 2026-12-14, below,
since which Enter alone answers nothing), pressing Enter at every
question was enough for a twin you can use: Enter took the column whose name says the patient as the
patient, read short lists of codes named like record numbers, and
diagnosis codes, as codes,
and kept synthtwin's cautious reading of every column that may point
to a patient (section 5); on a public
table of 101,766 hospital stays, Enter at every question made up 5 of
its 50 columns, where release 40e made up about 35. Every question now
says, in everyday words, what each answer does to the twin. And along
each patient's timeline the number of dates in each calendar month
follows the real table (section 9).

**In release 40h**, a twin drawn from the inside record writes every
year of birth that shows an age of 90 or more as 1937, as the
description says. From batch 4zz (2026-11-24) to release 40g it did
not: where a table of 20,000 rows or more held a column of years of
birth that synthtwin read as numbers, the twin wrote the real years of
birth of the people aged 90 or more. If you made a twin with one of
those releases from such a table, make it again with this release, and
do not use or share the earlier twin. Enter now also keeps a weight
or a waist, one in a hundred of whose numbers or more run from 111 to
125, instead of cutting it at 90 as an age (a pulse or a laboratory
value with fewer such numbers is still asked: answer that it is no age),
and keeps years, times, codes and amounts that it held as possible ZIP
codes or dates; a short list of codes keeps its common values when you press
Enter at the question about an ID-number column; and the inside record
keeps more of the relations between columns, at about 40 per cent more
computer time while the table is described.

**In release 40i**, a twin drawn from the inside record keeps the ZIP
code inside a ZIP+4 code, each member of a list of record numbers and
the lot inside a device identifier off the real ones, as it already
kept each whole value. From batch 4zz (2026-11-24) to release 40h it
did not: where a table of 20,000 rows or more held ZIP+4 codes under a
column name that does not say ZIP code or another place, lists of
record numbers in one cell, or device identifiers carrying a lot, the
twin could write a real ZIP code as the first five figures of a ZIP+4
code, a real record number as a member of a list, or a real device's
lot inside a device identifier (device lots on every one of those
releases, ZIP+4 codes and lists from release 38 on). If you made a twin
with one of those releases from such a table, make it again with this
release, and do not use or share the earlier twin. The inside record on
your computer need not be deleted: this release writes none of those
parts from it. Release 40i also writes no age past 89 into a column of
ages synthtwin top-codes at 90 (90 meaning "90 or older"), whatever
inside record is on the computer. From batch 4zz to release 40h, where
a table of 20,000 rows or more held such a column of ages written with
a letter or a word beside each number that synthtwin read as labels
(`95y`, `1100m`), the twin could write its rarer real ages past 89
again; if you made a twin from such a table with one of those releases,
make it again too.

**In release 40j**, on a table of several rows a patient, a column of
numbers no longer loses all of its values because one value is held by
fewer than 11 patients: such a value is joined with the values beside
it into a band that 11 patients or more hold, and the column is
described with its bands, its common values as they are (on four public
tables, 24 of the 25 columns made up before are kept). A column of ZIP
codes is now told by its values whatever its name, where five signs
agree, and its twin keeps off your real three-figure areas as a column
named `zip` does; answering `yes` to a column's ZIP question does the
same. From release 38 to 40i, where a table of 20,000 rows or more held
ZIP codes spread over several areas under a name that does not say ZIP
code, the twin's made-up codes followed your real three-figure areas;
if you made such a twin, make it again with this release, and do not
use or share the earlier twin. A column of ages whose name starts with
`n_` is now read by its values and top-coded at 90: from release 40f to
40i it was read as a count, and the twin of a table of 20,000 rows or
more wrote its real ages past 89; make such a twin again too. In
release 40j a column of ages whose name starts with `num_`, `number_`,
`no_` or `nbr_` was still read as a count and not asked about.

**In release 40k**, a column whose name starts with `num_`, `number_`,
`no_` or `nbr_` is read by its values as one starting `n_` is: a column
of ages is top-coded at 90 and asked about, and a count keeps its
values. From release 40f to 40j such a column of ages was read as a
count, and the twin of a table of 20,000 rows or more wrote its real
ages past 89; make such a twin again with this release. A count whose
numbers look like a people's ages -- the public diabetes table's
laboratory tests of a stay, `num_lab_procedures`, 1 to 132 -- is capped
at 90 until you answer that it is no age; answered so, it keeps every
value. The answer at the list of ID numbers that keeps a column hidden
takes it as an ID number: once a column is named as the patient, an ID
number hides no other column (section 5). Where nobody has said which
column is the patient, a column left open at its "is this the patient?"
question whose values could not name a person -- free text in words, or
amounts and measurements with figures after their point -- no longer
counts as the patients: the rows are counted instead, so its labels are
no longer made up for it; and a column of labels some of whose labels
fewer than 11 patients have keeps its common labels with no answer
needed, the rare ones counted together (section 5). The last screen
before anything is written now reads your table described again with
your answers, so what it lists hidden is what the twin makes up. On a
twin drawn from the inside record, two dates never written on the same
row of your table (a death and a discharge) are not written together,
and an hour count that runs from each patient's own first hour runs so
in the twin.

**Pressing Enter answers nothing** (release 40k, the owner's second
ruling of 2026-12-14: "Nobody should be able to just press Enter
without looking at the answers. We are not responsible for someone
else's choice; we are responsible for providing the options and
explaining them in clear language. Let's simply not allow the Enter").
Until then each question named the answer Enter gave and pressing
Enter at every question gave a twin; now every question is answered by
typing one of its answers, each of which says what it does to the twin
and what it shows under HIPAA, and Enter alone brings the answers back
to the screen (section 5).

**In release 40l**, nothing about a column is answered for you. With
nobody at the keyboard -- a script, a batch job, the journey on a shared
computer -- a first run whose table raises a question about a column
writes the questions file alone and stops, a questions file handed back
with such a question blank is refused with nothing written, and once
every question is answered in the file every run goes to the end
(section 5). "not sure" is an answer you write where a question keeps a
column hidden while it is open. Once a column is named as the patient,
an ID-number question left open no longer counts its numbers as
patients. An option typed on the command line that says otherwise than
an answer your questions file keeps (`--decimal-comma patient_no` typed
again after you answered `identifier` for it) is refused with nothing
written: until this release it was applied, and could publish real
patient numbers; if you made a twin or a summary by running a command
again with such an option, make it again. A value of a label, code or
free-text column that fewer than 11 patients hold is no longer copied
from the inside record into the twin: from release 40f to 40k a twin
drawn from the inside record could write such values (on a public
record's device table, 404 real device descriptions on 46 per cent of
the twin's rows); describe your table again with this release, and make
the twin again (a summary written by an earlier release, generated
again, keeps the earlier twin until the table is described again). A
value built wholly of parts many patients write -- a duration of common
hours and minutes, two common codes in one cell -- may still be written,
as any combination of common values may. On a table of several rows a
patient, each patient's values are drawn knowing how many rows the
patient holds, and on a table of one test a row each test follows the
patient's facts and other tests over the table's own time column (the
summary takes longer to make on a table of visits). Dates written like
`3/14/21 7:05` keep their order and spacing within each row, as dates
written in full do. A laboratory test's results are capped at 90 only
where something says they are ages, and a column of names of things is
no longer asked whether it is the patient number.

**In release 40m**, a column that numbers a stay, a visit or an
operation of the patient can be answered so, and the twin then keeps
each stay whole inside its patient: type its name and `stay` at the
list of ID numbers, or answer `record` for it in the questions file
(once the patient is named, its own question offers that answer too,
numbered like the others; Enter answers nothing there, as everywhere;
section 5). A stay's own facts -- a weight, a severity score, an
outcome -- are then one value on all its rows, and the number of rows a
stay follows the stay's severity: on a public intensive-care orders
table, orders a stay against the severity score correlated 0.28 on the
twin, 0.30 on the real table and -0.06 on release 40l. A label's own
code no longer makes a table of one row an operation read as a long
table of results (on a public perioperative record a discharge code
came back beside its words, which release 40l's twin had split apart),
and a label the patient layer leaves to the private model keeps its
counts and repeats inside each patient as the real patients repeat it.
Two clocked times of one day keep their real interval -- on the same
record, patients entering the operating room before their own
admission time that day fell from 29 per cent of release 40l's twin
rows to 0.01 per cent (0.02 real) -- a stored length of stay agrees with
its dates on 99 rows in 100 and is never written with a fraction, and a
"not reported" filler made of nines (`9999999`) is written as your
table writes it where 11 rows or more hold it, no longer redrawn as
other numbers in the millions; `--missing-value 9999999` is now needed
only for a column or a laboratory test whose every value is the filler,
and for a twin built from the description alone. Laboratory codes
written as four figures, a dash and a check figure, and five-figure
billing codes, are no longer read as dates by chance. A column of
numbers banded in people (release 40j) no longer has a value its bands
joined written as it stands in a twin drawn from the private model:
such a cell is written as its band's own value, as the summary writes
the band, or, in a column of numbers written without a unit where the
twin already holds that value, as another band's value of the same sign
and number of figures that it does not hold, taken only between the two
values of the twin's untouched cells that the replaced value stood
between, so the column keeps its count of different values wherever
such a band value is free (on the same record, a discharge code written
in figures had kept the codes its bands join on 35 twin cells; on
VitalDB's laboratory table, eight columns of numbers on 154,155 twin
cells, none now). A value is counted by its content: the same words in
another letter case, or with a space at an end, are one value, so the
twin may write a spelling of a value 11 patients or more hold that few
patients wrote that way, as the summary publishes it. **Describe your
table again with this release, and make the twin again**, wherever a twin was made
by releases 40f to 40l from a table with a column of labels, codes or
free text some of whose values fewer than 11 patients hold, a column of
stays, visits or operations, a repeating ID-number column, a column of
numbers banded in people, clocked times of one day or a filler of
nines: these rules
live in the private model written when the table is described, and a
summary written by an earlier release, generated again, keeps the
earlier twin. On the record's visit-diagnosis table one estimate fewer
reaches the real conclusion than on release 40l (15 of 36 against 16):
release 40l's twin reached the real share of diabetic patients only
because two of its errors cancelled (section 10).

**Birth dates and the other hidden dates** (release 40e, the owner's
decisions of 2026-12-05). A column of births that synthtwin keeps
hidden -- a birth date in any spelling, a two-figure year among them, a
birth year, or a birth written as a day count -- keeps, on a twin drawn
from the inside record, the real distribution of birth YEARS and
nothing finer: a year fewer than eleven patients share is pooled with
its neighbours, every year that shows an age of 90 or more is written
as one year (1937: this release's reference year, 2027, less 90), and
the month and day are made up, evenly over the year. Each patient has
one birth date, never after their own visits. Where an age column
agrees with the birth, the twin's birth agrees with the twin's age: on
every row where the table has one row a patient, and on nearly every row
where a patient has several visits (a patient with an age of 90 or over
keeps the ages it was drawn; before version 0.1.1 about 1 row in 100
agreed). So take an age either
from the birth date or from the age column, and expect the two to
differ on some rows of the twin. On the project's invented tables of
20,000 rows, ages computed from a twin's births had the same median as
the real ages (58 against 58) and none was below nought. No birth on
the twin is any patient's own date, but a made-up date can fall by chance on another
patient's real birthday, as often as it does in a second sample of
real patients. The other hidden dates -- a case date kept as an Excel
day number, visit, admission and discharge dates written as day counts
-- follow the rule of every date: the real month and weekday pattern,
the day of the month made up, written back as counts. Dates known only
to the month (`03/2019`) stay month-only dates in their own layout. A
twin built from the description alone, without the inside record,
still writes these columns in years no date of your table takes, and
`synthtwin generate` names them on the screen (caution
`dates-off-the-calendar`).

**Safe Harbor-informed, not the Safe Harbor method.** synthtwin follows
the identifiers the Safe Harbor rule lists: it makes up the columns it
reads as one of them, and writes an age over 89 as 90. Its dates fall
short of that rule: the rule removes every part of a date about a
person but its year, and a date drawn from the inside record keeps its
real month. So the twin is not de-identified by the Safe Harbor method
on its own, and whether it may leave, and to whom, is for your
institution to decide.

**What it is for.** Writing and testing your analysis code, with any
help you like, on a table that may leave the protected computer once
your institution approves. The finished code is meant to run unchanged
on the real table, back on the protected computer, and that run gives
the results.

**How well it works, measured on invented tables**, never on real data
(release 40, and the same figures again on release 40e; section 9 says
more): 45 analysis scripts -- comparisons,
regressions, survival, mixed models, ordinal and multinomial models,
prediction, missing-data methods -- each ran on 9 twins of one of the
project's invented tables of 20,000 rows. All 405 runs ran unchanged on
the twin, and the twin reached the same statistical conclusion as the
real table 1.085 times as often as a second real sample of the same
size did. On 35 more advanced analyses (315 runs) every run ran, and the
twin agreed 1.033 times as often as the second real sample. This is a
measurement on invented tables, not a promise about yours.

**What it is not.**

- **Not a result.** Numbers computed on the twin are not research
  results. The relations are approximate, and the twin can show one your
  table does not have: check on your table any effect the twin shows,
  and never read a negative finding from the twin.
- **Not your rows.** synthtwin samples or copies no row of your table:
  every cell is worked out from the description, the inside record and
  a seed. That says where the values come from. It does not say no twin
  row can equal a real one: holding the published counts exactly can
  force a twin row to match a real one, with nothing copied.
- **Not a privacy guarantee.** synthtwin offers no formal privacy
  guarantee. All six files a run leaves in its folder -- the
  description, the plain-language summary beside it, the questions
  file, the twin, the twin's report and the quality report -- carry
  facts computed from your real data, so your institution's rules for
  real-derived material apply to all six.
- **Not a twin of a moved description.** synthtwin finds the inside
  record by the description's place, so a description moved, renamed
  or copied to another folder, computer or account before the twin is
  built gives a twin built from the description alone: it carries
  nothing between columns but the tables of counts the description
  publishes, and it writes hidden dates (births, Excel day numbers, day
  counts) in years no date of your table takes. The screen says so only
  where such hidden dates stand (the caution `dates-off-the-calendar`,
  naming them); otherwise nothing on the screen says it, and the twin's
  report is the place to look: a twin drawn from the inside record opens
  its report with "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD". Make the
  twin on the protected computer, from the description where `synthtwin
  profile` wrote it; `synthtwin twin` does both steps.

## 2. Before you start

- **One table**, the final analysis table: synthtwin does not join
  tables. Several rows per patient are fine.
- **At least 20,000 rows**, and at least 1,000 patients where patients
  have several rows. synthtwin refuses anything smaller and writes
  nothing.
- **A file it reads**:

  | Your file | Read | The twin is written as |
  | --- | --- | --- |
  | CSV or other delimited text (comma, semicolon, tab, vertical bar) | yes | the same |
  | Excel workbook (`.xlsx`, `.xlsm`) | yes | a workbook (`.xlsx`) |
  | Excel 97-2003 workbook (`.xls`), Excel binary workbook (`.xlsb`), OpenDocument spreadsheet (`.ods`) | yes | a workbook (`.xlsx`) |
  | Excel 2003 XML (`.xml`), a web page holding a table saved as `.xls` (many systems "export to Excel" so) | yes | a workbook (`.xlsx`) |
  | Parquet | yes | Parquet, uncompressed |
  | SAS transport (`.xpt`) | yes | SAS transport |
  | SAS dataset (`.sas7bdat`) | yes | SAS transport (`.xpt`) |
  | Stata (`.dta`) | yes | Stata |
  | SPSS (`.sav`) | yes | SPSS, uncompressed |
  | Arrow (Feather), ORC, SPSS portable | refused by name | -- |
  | FHIR or HL7 messages | not read | -- |

  Column types, display formats, labels and value labels are kept
  where they may be published, so code that loads the real file loads
  the twin the same way. A file's own label, notes, author and dates are
  never read into the description.
- **A workbook gets the twin its CSV gets.** A table read from an
  Excel workbook gets a workbook twin drawn from the inside record, as
  the same table saved as CSV does: measured on invented tables of
  20,000 rows (release 40c, and again on release 40e for all seven
  kinds below), every cell of the two twins reads the same and the two
  descriptions differ only in what they say about the workbook itself
  (its sheet, its cells' kinds and formats). Every workbook's twin is an
  `.xlsx`, an `.xlsm`'s too: it carries no macro. If you save a workbook as
  CSV anyway, use File, Save As, "CSV UTF-8 (Comma delimited)", and do
  not open and save that CSV in Excel again: Excel rewrites codes such
  as `0250` and dates.
- **The other workbook kinds.** An `.xls`, `.xlsb` or `.ods` workbook
  is read as the same table saved as `.xlsx` is: on invented tables of
  20,000 rows its description is the `.xlsx`'s byte for byte and its
  twin -- an `.xlsx` workbook, said at the start -- the same cell for
  cell. An Excel 2003 XML workbook, and a web page holding a table that
  a system saved as `.xls`, are read as a spreadsheet opening them shows
  them (a page's cell is a number where it is written plainly or marked
  as one, text otherwise, so a code such as `0250` stays text); measured
  on the same tables, each reads cell for cell as the table saved as
  CSV. Their twin is an `.xlsx` workbook too. A workbook protected by a
  password, or saved by Excel 95 or earlier, is refused: remove the
  password, or save it again as `.xlsx`.
- **A workbook of several sheets.** With no `--sheet`, the table is the
  visible sheet holding the most cells; name another with `--sheet`. A
  notes sheet, a codebook or a second table beside it is not described:
  the twin writes those sheets EMPTY, in their places, and the run says
  which sheet it read. A hidden sheet is never taken as the table
  unless you name it. A row of totals under the table is refused, as a
  CSV's is: delete it and run again.
- **Memory and time.** The whole table is read into memory. Measured
  twice on an invented table of 2,000,000 rows by 50 columns, before
  this release, on Apple computers, the whole journey took about 13 and
  14 hours and its heaviest step used about 4 GB of memory (4.1 and 3.9
  GB), half of an 8 GB computer. A real table can need more for its
  size: a public table of 101,766 hospital stays by 50 columns, three
  of them diagnosis columns of several hundred codes each, took about
  3.3 GB and 3 hours with its questions answered (2.7 GB and about 2.5
  hours with synthtwin's own reading kept at every question), nearly all of it in the inside
  record's fit -- the many different codes, more than the rows, set
  that cost. Close other
  programs, keep the computer plugged in, and choose a day without a
  planned restart. The page `memory-and-time.md`, beside this one, gives
  the memory and hours of each table size on 8, 16 and 24 GB computers,
  and what to do when a table does not fit. Before a run on a delimited
  file synthtwin estimates what this table needs and weighs it against
  the memory this computer -- or, on a shared computer, this session or
  job -- may use. Before a long run, or where the answer is not a plain
  yes, it says one of: it fits; it fits only if other programs are
  closed; it may not fit; or it does not fit, in which case it stops
  before any work and writes nothing. A workbook or a file from another
  system is not weighed before it is read; the steps that build and
  measure the twin weigh themselves from the description. A workbook's
  sheet is read as large as this computer's memory holds, about 500
  bytes a cell (on an 8 GB computer about 13 million cells: a sheet of
  a million rows and 12 columns; measured: 250,000 rows by 9 columns
  took 10 minutes and 1.1 GB); a larger sheet is refused in words that
  say to save it as CSV, which is read a group of columns at a time.

### Prepare your table: notes, times, scores, postal codes

**A number you will analyze belongs in a column of its own.** That is the
one rule behind this page. Work on a copy of your table, on the protected
computer, before you describe it. The advice matters most where patients
have several rows. Nearly all of these limits are as old as version 0.1.0;
the figures come from invented tables.

**For every table:** sort it by patient and time, name each column by what
it holds, and give your answers with `synthtwin twin`: the last check
knows only the answers given there.

**What do I do with my notes?**

| In your notes | Do this | Or else, in the twin |
| --- | --- | --- |
| A result, an amount or a score that you will analyze | Give it a column of its own | In the doctors' own words most numbers cannot be used; on a fixed form an amount can be off by 14 in 100. With several rows a patient, 10 of 18 columns of notes came back without a word of theirs |
| `pain 4/10`, `nodes 3/17` or `HTN, DM` in half of the notes or more | Give scores columns of their own, the positive nodes one and the examined nodes another; write `HTN and DM` | Every word of the column is made up; it can come back as rows of exclamation marks |
| Parts with commas between them: `propofol 150 mg, HR 82, walks well` | Leave the commas out | The numbers of one note lose their link (.60 becomes -.10) |
| The same note on every row of a patient | Give its numbers columns of their own | An average pressure of 130 becomes 154 |
| Counts typed in full: `platelets 224000` | Type `224` | About three times too high |
| Dates: `operation 3/14/19` | A column of their own; a week as `2016-W42` | Part of the season is lost |
| Telephone numbers, dates of birth or of a stay | A column of their own, or leave them out | The last check can refuse every twin; telephones in half of the notes take the words and numbers of all |
| `with daughter. Stage IIA`, `CA-125 170. 7 of 14 nodes` | A dash behind the relative; the unit behind the result (`170 U/mL`) | The last check reads a name, or a telephone number, and refuses the twin |

A titre typed in a note (`ANA 1:40`) is read as a time of day: where one
to ten patients have one of its numbers by itself, such as a pulse of 40,
every made-up titre loses that number, and values come out that no
laboratory writes (`1:45`). Where newborns and adults stand in one column
of notes in the same words (`HR 140, weight 3.2 kg`), their numbers mix:
in an invented table two in three of the newborns' notes came out with a
pulse under 100.

**What do I do with my times?**

| In your table | Do this | Or else, in the twin |
| --- | --- | --- |
| A time in a note without its colon: `incision 0937` | Type the colon: `09:37` | The hour stays, but where a patient repeats the note on many rows the times come late or spread too widely |
| `937` alone in a column | Type `0937` or `09:37` | It is read as a measurement |
| Start and end of an operation | The day and the time in both columns (`2019-03-04 09:37`), and the length in minutes in a third | With the clock alone in two columns, 27 of 100 operations end before they start |
| Admission, discharge and length of stay as whole numbers of minutes | The day and the time | 14 of 100 discharges come before the admission |
| Some patients seen every week, others every four weeks | Add a column with the days since the last visit | Both groups come every 8 or 9 days |

**What do I do with my scores?**

| In your table | Do this | Or else, in the twin |
| --- | --- | --- |
| A total with its points, at several visits a patient | Keep the total and leave the points out, or keep one row a patient | The points add up to the total on 7 of 100 rows; the total alone keeps its links (.77 for .78) |
| A score worked out by a formula | Let your analysis work it out again | It is the formula's result on 47 of 100 rows, within two points of it on 93 |
| A small grade, such as pain 0 to 4, with one value on 3 rows of 10 or more, at three visits or more | Type a word: `mild`, `grade II` | It loses its links with the other numbers of the visit |
| Many yes/no signs | Add a column that counts them | Too few patients have many at once: eight or more of ten on 16 of 100 rows, for 21 |
| A pick list with a colon or a full stop: `1: Normal healthy patient` | `1 Normal healthy patient`, or just `1` | With several rows a patient every choice comes equally often: four classes of physical status, 12, 45, 36 and 7 in 100 patients, become 25 each |

**What do I do with my postal codes?** Give the column a name that says
so, such as `postal_code` or `home_zip`: then no real code is written,
whatever you answer. Answer `yes`, and no area of your table is in the
twin either. Answer `no`, and each made-up code keeps the first three
figures of a real one: counts by those areas hold, counts by the whole
code do not. HIPAA lets the first three figures stand only where more than
20,000 people live in the area, and synthtwin does not check this in such
a column: compare your areas with the census list first. Under a name that
says nothing, such as `v7`, answer `identifier`: a `no` there keeps the
real codes that few people share.

**Four more habits** keep a good twin from being refused, or a real detail
from staying:

- Name a column of teams `ordering_team`, not `ordered_by`, and one of
  models `device_model`, not `device_no`. The last check reads
  `ordered_by` as people, and `device_no`, `lot_no` or `account_no` as one
  patient's own numbers.
- Write a weight in whole kilograms, or only on the row where it was
  measured. In a table of few columns keep the age, or the date of the
  visit.
- Correct a name typed under a wrong code. Then look in the twin whether
  common codes still stand beside their names (section 10).
- Leave out a column of small numbers beside places, such as
  `Alder County precinct 5`: where fewer than fifteen are in use, they
  stay real.

## 3. Install

**On a protected Windows computer** the ready folder is the simplest
way: one zip, checked by its SHA-256, unzipped, started by
double-clicking `START-HERE`. It needs no internet, no administrator
and no Python. `windows-install.md`, beside this page, walks through it
step by step. Version 0.1.1 does not offer it: until the SHA-256 of the
Python it carries is written into the project its folder is named
`-unpinned` and is not meant for a real table, so with version 0.1.1 a
Windows computer installs the offline bundle for Windows with a Python
3.11 to 3.14 from python.org, as "Installing" in `TECHNICAL.md` says.

**On a Mac or Linux computer**, if your protected area allows downloads
from the public Python index, the small package and its script
(`sh scripts/install-from-public-index.sh`) are the simple way, as the
quick start says; otherwise use the offline bundle for that computer
and its install script (`sh scripts/install.sh`), as "Installing" in
`TECHNICAL.md` says. Each time you open a new terminal window, switch
synthtwin's private environment on first, in the folder you unzipped
(`source .venv/bin/activate`).

Then check the computer against your table. It never opens the table;
it asks the computer for the file's size:

```
synthtwin doctor my-table.csv
```

Each line marked PROBLEM says what to do. On Windows the memory line
says `note`, because Windows does not let it read the memory: read it in
Task Manager instead.

**On a shared Linux research computer** (a notebook service, a batch
job scheduler, a protected storage area) read
`running-on-a-shared-linux-computer.md`, beside this page, first. The
Linux bundle needs the computer's own Python 3.11 to 3.14 and a Linux
whose system library is version 2.28 or later (`ldd --version` says
which; on an older one, its section 3, "An older Linux", says what to
do). If your protected area allows downloads from the public Python
index, the small package and `sh scripts/install-from-public-index.sh`
are the simple way: the same libraries from there, each checked against
the hash the lock pins, and synthtwin itself from the package. A notebook session or a batch job may use only a share of the
computer's memory; `synthtwin doctor` says how much this session or job
may use, and synthtwin weighs every run against that share, never
against the whole computer.

## 4. Make the twin: one command

```
synthtwin twin my-table.csv
```

synthtwin reads your table, asks its questions in one round (section
5), and only then writes. Everything goes into one folder beside your
table, `my-table-synthtwin`:

- `my-table-twin.csv` (or a file of your table's kind) -- the twin;
- `my-table-twin-report.txt` -- what the twin carries; a twin drawn from
  the inside record opens it with "THIS TWIN WAS DRAWN FROM THE INSIDE
  RECORD" and the columns drawn;
- `my-table-profile.json` and `my-table-profile.txt` -- the description,
  and the same in words;
- `my-table-questions.json` -- your answers, kept, so the next run in
  this folder asks nothing;
- `my-table-twin-quality.txt` -- the quality report: which of the
  description's facts the twin meets and which it misses.

`synthtwin check` later adds `my-table-twin-checks.txt` (section 6).

The inside record is written in your account's own private folder, not
beside the table; a twin run names its place and size ("The private
model of your table (it stays on this computer): ... The twin is drawn
from it."; `synthtwin profile` says "The inside record (stays on this
computer): ...") and never shows what it holds.
The same folder holds synthtwin's private key (on the first run the
screen says "synthtwin made a new secret file on this computer, ...
Keep it"), its record of the tables described before, and a
private report of each run ("for you alone"). None of them leaves. The
screen ends with the command that checks the twin against your table
before it leaves (section 6).

**The exit status.** A script or a batch scheduler reads synthtwin's
exit status: 0 nothing was missed, 3 something was, 1 a step could not
run, 2 the command line could not be used. `synthtwin twin` ends with 3
only where the quality report missed an obligation it could check, and
then the screen says how many facts of the summary of your table "were
not found in it"; an ordinary run ends with 0, the screen saying "Every
fact of the summary of your table that the twin's file can show was
found in it" (`synthtwin validate` says "No checkable obligation was
missed" and names its exit status).
One case ends with 3 by design: in a long table where a questionnaire
total repeats over the rows of one visit, keeping every total equal to
the sum of its items moves the total's own counts by a few rows, and
the quality report lists those values of the total as missed, each a
few rows off (on an invented table of 20,000 rows, seven of the total's
values, for example 1,591 rows where the description says 1,597). The
total still equals its items on every row.
The twin's report may still name, under "WHERE THE TWIN DOES NOT MATCH
THE DESCRIPTION", published facts the twin holds only approximately
(a field width a few cells off), and the quality report counts, in its
section "BETWEEN COLUMNS", the tables of counts between columns it
missed; neither moves the exit status, as neither moves `generate`'s or
`validate`'s own. Read those lines and check that none of them touches
your analysis.

### Keep the private record off a network drive if you can; if you cannot, it still works

The inside record is a detailed model of your table, so it belongs where
the table is: inside the protected data area, in a folder only you can
open. On a Mac or Linux computer the private folder is
`.local/share/synthtwin` in your home folder (on a Mac,
`Library/Application Support/synthtwin`), or `synthtwin` inside the
folder the variable `XDG_DATA_HOME` names; on Windows it is in your
account's own local application data folder. On shared research
computers the home folder and the protected data area are often a
**network drive**: a disk reached over the network and shared by many
computers.

- **If you can, keep it on the computer's own disk.** Ask whoever looks
  after the computer for a private folder on its own disk that is kept,
  and point synthtwin at it before every run, in every terminal and in a
  batch job's script:
  `export XDG_DATA_HOME=/that/folder` and then
  `mkdir -p "$XDG_DATA_HOME" && chmod 700 "$XDG_DATA_HOME"`.
- **If you cannot, it still works.** synthtwin never refuses a network
  drive for it. It writes the inside record there and builds the twin
  from it exactly as on the computer's own disk: the same description
  and the same twin, byte for byte. It says so before any work, at the
  start of the run and in `synthtwin doctor`, in a message that begins
  "Your private synthtwin folder, ..., is on a network drive or another
  disk".
- **The precautions on a network drive.** (1) Check that the folder is
  yours alone: no other account or group may open it. synthtwin makes it
  so where the drive allows it; some drives do not, and the message then
  says the folder shows open to other accounts: ask the staff to close
  it. The same holds for synthtwin's secret file (its private key)
  beside the record: where the drive shows it readable by others, the
  run starts with a line beginning "WARNING: synthtwin's secret file"
  and goes on. (2) Check
  that the folder lies inside the protected data area, where your
  institution's rules for the real table apply. (3) A network drive may
  be kept in copies you do not see (backups, snapshots): they hold the
  inside record too, so they belong to the protected area as the table
  does. (4) Never move or copy the inside record yourself; synthtwin
  never copies it. Only the twin and its report leave, after the checks
  of section 6.

synthtwin does refuse, for the inside record, a temporary folder, a
downloads folder, a folder a cloud service keeps in step with other
computers, a folder under version control, and, on the computer's own
disk, a folder other accounts can open. Then the run goes on and the
twin is built from the description alone, without the relations
between columns; for every refusal but the temporary folder the screen
says so at the end of the describing step ("The inside record was not
written: ... The twin will be built from the description alone"). Point
`XDG_DATA_HOME` at a private folder that is kept and run again.

A large table can keep the screen still for a long time: that is
normal. Do not click inside a Windows window while it works (a click
pauses it; press Esc if the title begins with "Select"). To stop, press
Ctrl+C.

### A long run

A run goes in four steps -- describe, build the twin, measure it, the
five checks -- and each writes its files whole when it finishes. A run
stopped from outside (a closed session, a job past its hours, a restart)
loses only the step it was in; that step starts again from its beginning
next time. `synthtwin twin` itself does not go on where it stopped: run
again, it stops at the files an earlier run left, and with `--replace`
it starts over. The bundle's `scripts/run-journey.sh` runs the
four steps one after another and, started again, goes on from the first
step that did not finish, and `scripts/job_script.py` writes a batch
job's script with the memory and hours synthtwin's own estimate asks
for. Both are described in `running-on-a-shared-linux-computer.md`,
section 5; their tested case is a delimited file whose first row names
its columns.

The journey asks nothing. Everything after `--` on its line goes to the
describing step, so name what only you know there: `-- --person
patient_no` for the patient column, `--stay visit_no` for the column that
numbers a stay, a visit or an operation of the patient, `--identifier`
and `--code` for other record numbers and for codes. Every line that
describes the table, `--again`
included, names the patient column or says `--no-person` (before the
table's path); otherwise the journey stops before any work and says
what to type. A line that only goes on after a finished describing step
needs neither. **synthtwin answers no question about a column for
you** (the owner's ruling of 2026-12-14): where the table raises one
that nobody at the keyboard can answer, the describing step writes the
folder's questions file alone and stops, and nothing after it runs.
Write an answer beside each of its questions (section 5) and run the
same line again: the questions file is handed back, and once every
question about a column is answered the journey runs to the end with
nobody at the keyboard. Where your answers raise a question the file did
not hold, the step writes the questions file again, every answer you
gave kept in it, and stops once more; answer the new question and run
the line again. To change an answer later, edit it there and run the
journey with `--again` before the table's path. Where an answer
changes what the description publishes, the describing step stops with
"This table was summarised before under the name ...". If, as this
manual asks, the earlier description never left the protected area, add
`--replace-description` after `--` and run the same line again:

```
sh scripts/run-journey.sh --again /full/path/to/my-table.csv -- --person patient_no --replace-description
```

To make another twin of the same table, with nothing asked again:

```
synthtwin twin my-table.csv --replace --seed 2
```

## 5. The questions, and how to answer them

Some things your values cannot settle: whether a column of numbers is a
measurement or a code, whether a column says which patient a row
belongs to, whether a five-figure number is a ZIP code. At a keyboard,
synthtwin reads the whole table first and then puts every such question
on the screen in one round, before it writes anything, grouped by kind.
`synthtwin profile`, typed at a keyboard, asks the same round.

**Every question lists its answers, numbered 1, 2, 3, and under each
one says what it does to the twin and, where it changes what is shown,
what it shows of your values under HIPAA** (a line that begins
`-- HIPAA:`). No answer is marked as the one to take, and **pressing
Enter without typing an answer answers nothing** (the owner's ruling of
2026-12-14: "Nobody should be able to just press Enter without looking
at the answers"): synthtwin then says that an answer is needed, shows
the question's answers again, and waits for one. Type the number, or
the answer's own word, then press Enter. The numbers belong to the
screen alone: the questions file and a plain-text answers file name
each answer by its word, as before. The screen speaks in everyday
words: it calls the description "the summary" of your table, and record
numbers "ID numbers"; this manual keeps its own names for them. The
screens are written in short lines, and an arrow key pressed at a
prompt is ignored (a terminal sends it as the characters `^[[A`, which
are taken out of what you typed).

Where you are not sure what a column holds and it may point to a
patient, the question offers an answer for that too, typed like any
other: **"not sure" keeps the column hidden** -- the twin writes made-up
values there and shows none of yours -- and you can answer it later, in
the questions file or the next time you run the command. **Every answer
you type is written into the questions file** (`my-table-questions.json`)
-- each list's [1], the number columns' [1] as each column's own
reading, and every "not sure" as the words `not sure` -- so the next run
on the same table and folder, with nobody at the keyboard, asks nothing
and makes the same summary.

**How your file is read is asked first, and alone**, where the file
itself leaves it open: a title or a comment stands above the column
names, so nothing in the file says whether that row holds the names or
the first record; the file reads equally well with two different
characters between its columns; or a row under the names seems to hold
their units, or two rows a survey program's descriptions of them. The
question is headed `QUESTION 1: HOW YOUR FILE IS READ`, and nothing is
asked about a column before its answer, which can change which columns
your table has and what they are called. Where you answer otherwise
than synthtwin had read the file, it reads your table again -- on a
large table this takes as long as the first time -- and then asks about
the columns by the names they really have. At the last screen you can
still change that answer by its number; every question about the columns
is then asked again. To have nothing asked about the names, say it on
the command line: `--first-row names` (the first row holds them) or
`--first-row data` (it is a record). In a workbook as in a text file,
the first row is the one under the title or the comment, which stays
outside the table under either answer; its words are in none of the
files. If that line is a record of yours, write a row of names above the
table and describe it again. (One case is left: on a sheet where the row
under that line is plainly a record, "the first row holds them" takes the
line itself for the names, as `subject id` written alone above the
records.) In version 0.1.0 this question came among those about the
columns, and a table saved with a title line could get no twin at the
keyboard: the run stopped and asked for two runs.

Then the round opens with two lists about single columns:

- **`COLUMN(S) CAN BE READ MORE THAN ONE WAY`**: one column at a time,
  with what synthtwin saw and the answers on offer. Where a column's
  values repeat like a patient number, the question asks "Is this the
  patient (or participant) number -- do rows with the same value belong
  to the same person?": [1] no, not the patient (its values are then
  shown as a measurement or labels), [2] yes, the patient (its numbers
  are never shown; the twin keeps each patient's rows together), [3]
  neither, or you are not sure -- another ID number, of a visit, an
  order or a test, never shown. Where the column's name says it is the
  patient (`patient_no`, `PatientID`, `subject_no`), the screen says so
  beside the question, with how many different values it holds; you
  type [2] if it is the patient. Answer that such a column is not the
  patient in a way that would show its numbers, and synthtwin asks once
  more, each answer typed: the same number again, [2] for the patient,
  or [3] to keep it hidden as an ID number. Where the column may number a
  stay, a visit or an operation of the patient, one more numbered answer
  says so, whether or not the patient is named yet: the column is hidden
  as an ID number is, and once the patient is named the twin keeps each
  stay's rows together inside its patient, the stay's own facts once a
  stay. Where no column is named as the patient, a column left open here whose values could not name a person
  -- free text in words, or amounts and measurements with figures after
  their point -- counts nobody: the rows of your table are counted
  instead, under the same floor of 11. One whose values could name a
  person -- a key, whole numbers, a key with a space or a mark in it, a
  telephone number, an e-mail, a person's name -- still counts its
  patients.
- **`COLUMN(S) LOOK LIKE ID NUMBERS OR SHORT CODE LISTS`**: columns that
  look like record numbers (an encounter or a chart number), or like a
  short list of codes named like one (`admission_kind_id`, `ward_id`).
  Under each column the list says what synthtwin reads it as -- an ID
  number kept hidden, or, once the patient is known, codes for a short
  list of codes whose name is made only of known words (one at least an
  admission, a discharge, a source, a type or a ward, the rest a key's
  ending -- `id`, `no`, `code` -- or a word that says what kind of code
  it is) -- and what to type to answer it otherwise. **Every column of
  the list needs an answer**: [1] takes each column as its line reads
  it; [2] hides every one of them as an ID number; or type a column's
  name and a word -- `hide`, `code` or `measurement` -- for each column
  you answer otherwise, with [1] or [2] first for the columns you do not
  name (for example `1, admission_source_id hide`). Under a repeating
  column of ID numbers the list may add "If it numbers a stay, a visit
  or an operation of the patient: type its name, then stay.": typed so
  (`encounter_no stay`), the column is hidden as an ID number is and,
  once the patient is named, each stay's rows are kept together inside
  its patient, the stay's own facts once a stay (release 40m; in the
  questions file the same answer is `record`); where no column is named
  as the patient, it hides the column as an ID number and reads no
  stay. Where you gave the patient on the command (`--person`), every ID
  number that lies inside one patient's rows is on this list too, so that
  a stay can be said. Where the numbers of a column would be days of our
  time as a spreadsheet counts them, its line says which years they would
  run over, and `excel-1900` (or `excel-1904`) typed after its name reads
  it as dates. `measurement` for a column of two numbers in one cell
  (`120/80`) reads them as two measurements. A short list read as
  codes keeps each code 11 or more of your patients have and replaces
  the rarer ones with made-up codes. A name with any other word
  (`unit_id`, `clinic_id`, `state_fips_id`) is read as an ID number. The
  screen says what each name it reads as codes is taken to mean
  (`ward_id` = a hospital ward): a name is read by its words, never by
  its values, so a `ward_id` that holds a city's wards, or a `source_id`
  that holds equipment numbers, is read as codes too -- type its name and
  `hide` to keep it hidden. **An ID number answered before any column is
  named as the patient waits for the patient**: once you name the
  patient at WHO IS EACH ROW ABOUT?, it is taken as an ID number and
  hides no other column; if you name no patient there, a column each of
  whose numbers is on one row only is taken as an ID number all the same
  (such a number joins no rows), and a column whose numbers repeat stays
  hidden with its question open, and is also read as a possible patient
  number -- unless you answered there that every row is a different
  person, or that several rows are a person's and no column says whose,
  and its name does not say the patient: then no patient is counted in
  it (the last screen says which is which). Taken at once, a
  repeating ID number was counted as the patients themselves, and a
  table could be refused for it. A column whose every value is one of a flag's answers (yes, no,
  unknown, true, false, 0, 1, positive, negative, present, absent and
  the like), four different values at most, is never hidden for its name
  alone. A column whose name holds a word for what HIPAA's Safe Harbor
  rule counts as able to point to a patient (a name, a date, a place
  smaller than a state, a household, a device's serial number, an
  account, a record), as written, joined to `id` or `no`, or as a plural
  wherever it stands -- unless the word after the plural says what was
  done with the things (`images_taken`, `care_plans_completed`) or the
  name ends in a count or a flag (`devices_used_count`) -- is asked once
  more before its values can be shown: type its name and the same word
  again only if it really holds codes or a measurement that point to no
  one, or its name and `hide` to keep it hidden.

Where several columns raise the same question, it is put once for all
of them ("Columns 2 to 4 of 4: 3 columns raised the same question"): a
number typed alone is every one's answer; to answer one column on its
own, type the number for all the others first, then the column's name
and its own number (`1, dosed_at 2`). Every column of the question
needs an answer.

Then the questions, each headed `QUESTION 1 OF 3` and so on; a table
shows only the kinds it raises. Each list shows its columns as a small
table -- the column, what the list's [1] does with it, and what to type
to change that one alone -- and then its answers, [1] first, each with
what it does to the twin and what it shows under HIPAA:

1. **Who is each row about?** "Can one person (a patient or a
   participant) have more than one row in this table?", with `[1] no,
   every row is a different person`, `[2] yes, but no column says whose
   rows they are` and `[3] not sure` (the twin keeps each column but
   keeps no person's rows together, and the summary of your table shows
   nothing of how the columns go together). Where a column says which
   patient a row belongs to, type that column's name, exactly as the
   first row of your table writes it (for example `patient_no`); where
   one column's name says the patient and it holds at least 1,000
   people, the screen names it. Where the patient was settled in the
   first list, this question is not asked. Where a column of record
   numbers repeats and nobody has said whether it names the patient, the
   twin gives each of its values the same number of rows, and the screen
   and the twin's report say so under "WHO THE ROWS ARE ABOUT: NOBODY
   HAS SAID": visits per patient, a first visit, repeated measures and
   random effects computed on that twin do not follow your table until
   the column is named.
2. **Columns that may name a person, a place or a date**, the
   identifiers of the Safe Harbor rule of 45 CFR 164.514(b)(2). [1]
   keeps every one of them hidden: the twin writes made-up values of the
   same shape there and shows none of yours. Type a column's name only
   if you are sure it holds none of these; the twin then keeps its
   values, and every column you do not name stays hidden. A score or a
   questionnaire total can be listed here when its rarest values are
   held by few patients: if it names no person, place or date, type its
   name, or its values are made up and a total no longer equals the sum
   of its items.
3. **Ages over 89.** [1] reads every listed column as an age: each value
   from 90 up is written as 90 in the description and in the twin, and
   90 there means "90 or older" (the twin's report says so beside the
   column). A column your table already writes as age groups keeps every
   group as your table writes it, wherever only one group holds the ages
   of 90 or more (`[90-100)` beside `[80-90)`, `[95-100)`, `90-99
   years`), so code that selects a group by its label still works (the
   owner's decisions of 2026-12-11); where two or more groups hold such
   ages (`90-94` and `95+`), they are still written as one group, `90+`,
   and a column mixing groups with an exact age is read as real ages.
   Type the name of a column that is not an age (a laboratory value, a
   score): every column you do not name is read as an age; type a name
   and a unit, for example `age months`, for an age counted in months,
   weeks or days, whose cap is then 90 years in that unit (1,080 months,
   4,695 weeks, 32,871 days). A column whose name says it is an age,
   typed as not an age, is asked once more: type its name again if it is
   not an age, or [1] to keep it capped. A column of results that writes
   some as a limit (`<5`, `>60`) and the others as numbers is asked one
   thing more once you say it is not an age: whether its numbers are
   amounts. `measurement` keeps them as numbers, the high ones too;
   `keep` leaves the column a list of labels, whose rare values, the
   highest results among them, are pooled.
4. **Numbers that may be dates of people.** [1] leaves each value that
   reads as a date blank in the description and in the twin. Type the
   name of a column that is an amount, a count or a laboratory value.
5. **Columns with rare values.** [1] keeps the values too few rows
   share hidden, and the twin makes them up. Type a column's name only
   if you are sure its rare values name no person, place or date. To
   show the rare values of every column listed, type the word `all`;
   where a column of the list is itself named `all`, the word is that
   column's name, and the others are typed by name.
6. **Number columns: measurements or codes?** [1] keeps every reading.
   Type a name and `code` (a coding system) or `hide` (an ID number,
   none of whose values should show) to change one. A column of figures
   whose values are a few whole numbers (at most 100 different) with an
   empty stretch among values 11 or more rows share -- as a list of
   codes, or a code for a missing answer beside a score, is written --
   is listed here even where question 3 (ages over 89) asked about it
   first, its numbers from 90 up read as 90, and one line under the list
   says what was seen: on a public perioperative
   record a discharge code `3` to `109`, typed "not an age" at question
   3, is offered `code` here. Nothing is decided for you; kept a
   measurement, such a column's twin drawn from the private model writes
   only values 11 or more patients hold (section 10).

A column read as labels whose name says a diagnosis (a word such as
`diag`, `dx`, `icd`, diagnosis, condition, problem, disease,
comorbidity, complication or disorder, or one ending in `dx`, `diag`,
`diagnosis` or `icd`: `diag_1`, `admit_dx`, `principaldx`) and whose
kept values all look like diagnosis codes of the ICD-9 kind, at least
one of them written with a point or as a V or E code (`428.0`, `V45.1`,
`E878.1`), is read as codes without a question: each code 11 or more patients share is kept as written, and
the rarer ones are never named in the summary: the twin writes made-up
codes in their place or, drawn from the private model, writes those
cells again in the column's own forms (section 9). Each code must have
the shape ICD-9 writes: up to three figures before an optional point
(`428`, `428.0`, `250.01`), or a V or E code (`V57`, `V45.81`, `E888`,
`E849.7`); and every other word of the column's name must be a known
one -- a word of a stay, an operation or a code (`admit`, `primary`,
`preoperative`, `emergency`, `code`) or of a clinical measurement, alone
or joined into one word (`primarydiagnosis`) -- never a word that says
an ID number or other identifier, even inside a word (`deviceidx`): a
column whose name holds an unusual word (a few common words of surgery
and intensive care, their short forms among them, are not on the
lists), a column under any other name (`policies` holding codes
such as `V32`), a column of labels whose codes are written without
their point (`4280`, `25001`, `V4581`, as many claims extracts write
them), or one named like `diagnosis_id`, keeps its question. A column
whose codes are all plain numbers (`250.0`, `251.0`, `428`, with no V
or E code among them) is not read so, because numbers alone look like a
measurement or the first figures of a ZIP code: where a few patients
hold some of its codes the twin makes the whole column up, and typing
`--code` and its name on the command line reads it as codes, the rarer
ones replaced.

**Dates kept as a count.** Each word below names a first day and what is
counted from it. Type it after the column's name at the list, write it
beside `your_answer` in the questions file, or give the column and the
word as an option:
`synthtwin profile my-table.csv --date-count seen_on excel-1900`.

| Word | What the numbers count |
|---|---|
| `excel-1900` | days from 30 December 1899: Excel, Sheets, LibreOffice |
| `excel-1904` | days from 1 January 1904: older Excel for Mac |
| `days-since-1960` | days from 1 January 1960: SAS, Stata |
| `days-since-1970` | days from 1 January 1970: R |
| `days-since-1840` | days from 31 December 1840: MUMPS |
| `seconds-since-1960`, `milliseconds-since-1960` | moments of SAS, of Stata |
| `seconds-since-1970`, `milliseconds-since-1970`, `microseconds-since-1970`, `nanoseconds-since-1970` | moments of Unix and Python, of JavaScript, of Parquet, of pandas |
| `seconds-since-1582` | dates of SPSS |

**Medicines or tests.** In a table with one column for the medicine or
test and one for its number, synthtwin asks one more question, the last
one: whether all the medicines or tests it names hold measurements, such
as the dose given or the result. Their numbers are written as ZIP codes,
ID numbers or dates counted in days also are, so they stay hidden until
you say. Type 1 if all of them are measurements, or the names of those
that are not. A name listed with a reason (each patient has one number of
their own, or the numbers may be dates) stays hidden unless you type that
name and the word measurement. A name that says a record number, an
account, a phone, a ZIP code or a date stays hidden whatever you answer.
In a questions file, write `yes` beside `your_answer` under
`all_at_once`; in a plain-text answers file, write
`measurements_asked = yes`.

**Typing a column's name changes that column's reading**; nothing else
does. An answer can raise a further question about the same column (a
column you say holds no dates may still hold codes or measurements): it
is put before the last page, so when you type `go` nothing is left open.
A last screen, "BEFORE ANYTHING IS WRITTEN", read off your table
described once more with your answers (a few minutes more on a large
table, and again each time you change an answer there, nothing written),
lists what the twin will hide, which ages it caps at 90 (90 meaning "90 or older"), which
columns of age groups it keeps as your table writes them or joins from
90, which values that read as dates it leaves blank, what your answers
release, the short lists of codes read as codes by your answer at the
list of ID numbers, the ID numbers answered there before the patient
was named, and what a rule decided from what you typed (a repeating
column of fewer than 1,000 different values read as codes or labels,
listed on the number columns' screen, whose [1] you typed says so; a
column you typed as dates not asked whether it holds ZIP codes, as it is
only where its name says a place or its numbers say ZIP codes). Values
that read as dates in a column whose name says money are no longer kept
by a rule: the column is on the list NUMBERS THAT MAY BE DATES OF
PEOPLE, where typing its name keeps them as written (the owner's ruling
of 2026-12-14). A column hidden with no question put -- one of its values
belongs to fewer than 11 patients however many rows it is on, a date of
it falls on fewer than 11 rows, or its numbers are too large for the
file -- is listed hidden with one sentence under it saying why, and that
no answer about it can change this; typed at a list it is not on, it is
said so, with the same why. **Type `go` there to write the description
and build the twin**; a question's number answers it again. A short
list of codes -- a drug column of `No`, `Steady`, `Up` and `Down`, say
-- is not hidden for a value fewer than 11 patients have: it keeps every
value 11 or more patients have, with its count, and counts the rarer
values together as one, never named, the number held back shown beside
them. This holds whatever you answered at the list of ID numbers.
While nobody has said which column is the patient, any column of labels
is treated so with no answer needed, unless a rule about names, places,
dates or ages may read it; a label written in letters alone is then
named only where the column's name says a kind of clinical label (a
drug, a route, a dose or its form, a frequency, an ethnicity, a
reaction, an indication, an outcome, a status, a severity, a category
or a country), and is otherwise counted with the rare ones until you
answer the column's question `no`.

After the files are written, a few questions may follow under "...
MORE QUESTION(S)" (for example whether a column whose rare labels are
held back names a person, a place or a date, and so whether those
labels may be shown): each is answered by typing one of its answers,
and synthtwin describes the table again with them; where a question
keeps a column hidden or capped while it is open, its "not sure" answer
keeps it so. Where a column was made up because a question is still
open, because your answer kept it hidden, or because some of its values
belong to too few patients, the run's last block, "MADE-UP COLUMNS: ...
OF THE TWIN'S ... COLUMNS HOLD NO VALUE OF YOURS", names every column
whose values the twin made up, grouped by why (a question still open,
values too few patients share, record numbers, free text), and, where
an answer can bring one back, how ("No answer gives them back" where
none can). A twin whose made-up columns are only ID numbers (the patient
number among them), free text and the like ends without that block; the
twin's report names them, column by column. The run's last line gives
the command that checks the twin (section 6).

**With nobody at the keyboard** (a script, the journey, a batch job)
nothing is asked, and **synthtwin answers no question about a column for
you** (the owner's ruling of 2026-12-14: "No question about a COLUMN may
be answered by the tool on its own. People must read the column and
choose."). A first run whose table raises such a question writes the
questions file alone -- no summary, no private model, no twin -- and
stops with exit status 1, under the heading QUESTIONS ABOUT YOUR COLUMNS
NEED A PERSON, listing each question with its answers numbered, each
with the word to write. `synthtwin twin` ends with two lines: the first,
typed at a keyboard, hands the questions file back with `--answers` and
puts each question still unanswered on the screen; the second, once the
file is answered, makes the twin with `--replace` alone, at a keyboard
or with nobody there. Answer them at a keyboard, or in the file: write
one of the answers offered beside `your_answer` of every question under
`asked`, of every column of the checklist (`measurement`, `code` or
`identifier`), and of the question who each row is about where the file
holds it (`one row each`, the patient column's name, `several rows, no
column names the person` or `not sure`). Where a question keeps a column
hidden, capped or as it stands while it is open -- a column that may be
an ID number, an age, any Safe Harbor question -- it offers `not sure`,
which keeps it so and is an answer. A blank answers nothing: handed back
with one blank, the run is refused, writes nothing at all (exit status
1), and lists the questions left blank, under the heading ... QUESTION(S)
ABOUT YOUR COLUMNS ARE NOT ANSWERED. Where your answers raise a question
the file did not hold (an answer `code` can bring its column's Safe
Harbor question), the run writes the questions file again, every answer
you gave kept in it under `answered_before`, and stops under YOUR
ANSWERS RAISED ... MORE QUESTION(S). Once every question about a column
is answered, every later run -- the twin, another seed, a batch job --
runs to the end with nobody at the keyboard. A question about the file
itself (which character separates the columns, which row holds their
names, the rows under the names, whether the day or the month comes
first) is no question about a column: left blank, it keeps its reading.
No column is taken as the patient by its name any more (until this
ruling, a column whose name says the patient and that holds at least
1,000 patients was). The short lists of codes keep their question:
answer `code` in the questions file to have them read as codes. Once
the patient is named, a column you answered `not sure` at its ID-number
question stays hidden, its values never written, and no longer makes
the other columns be counted in its numbers as if they were patients
(the owner's ruling 2 of 2026-12-14): a diagnosis code many patients
hold that one physician alone wrote is kept, where it was made up.
**Where the answers are handed to synthtwin
by a program rather than typed** (a library run given its answers as a
list of lines), a blank line among them is no answer either: the run
stops there, writes nothing (exit status 1), and the screen lists each
question still unanswered with its answers in words and how to answer
it -- no answer is chosen for the blank line, and the lines after it
are not read for the wrong questions.

To stop in the first round, before "BEFORE ANYTHING IS WRITTEN" is
answered, press Ctrl+C, or Ctrl+D on a Mac or Linux computer (Ctrl+Z,
then Enter, on Windows): nothing is written ("You ended the run before
answering every question, so nothing was written"), and the same
command asks again. In the later round, after the files are written,
Ctrl+D (Ctrl+Z, then Enter) ends your answers there and stops the run
(exit status 1): the files written before stand, no twin is built
while a question about a column is unanswered, and the screen lists the
questions left with how to answer them (until the owner's ruling of
2026-12-14 the run went on and built the twin, every question left
keeping its cautious reading). Ctrl+C stops a run at any moment. Your answers stay in
`my-table-questions.json` in the folder; to change one, write another
of the offered answers beside `your_answer` there (for example `code`
where the question offers `measurement`, `code` and `identifier`), save
it, and run the same command again with `--replace`
(`synthtwin twin my-table.csv --replace`). Nothing is asked again: the
run reads your edited answer and writes every file anew. Where your
answer changes what the description publishes, synthtwin stops instead
with "This table was summarised before under the name ...": add
`--replace-description` to the same command, as its message says, when
the earlier description never left the protected computer. Where a
question can be answered again only from the start -- the number
columns' list, the question of how the columns go together, a column your
answer kept hidden -- the run's last lines print "TO START AGAIN, every
question asked again:" and a line to copy: move the twin's folder aside
(its files out of it, where `--out-dir` named it) and run the line, only
if no file of the twin has left the computer (the line says so with
`--replace-description`). Where the column typed after `--person` is
different on every row, they print "TO MAKE THE TWIN AGAIN WITH ... AS
THE PATIENT" and your command with the column that repeats as the
patient (where several repeat and no name says which, a line to write
its name in). The line that checks the twin stays the last.

## 6. What may leave the protected computer

**Only the twin and its report, and only after your institution's
approval.** Read the report first: it says what the twin carries.

The description, the summary, the questions file, the quality report,
the checks' report, any log of the screen (such as the journey's
`journey.log` or a batch job's log) and synthtwin's private folder --
the inside record, the private reports, the key and the record of
earlier descriptions -- stay on the protected computer. The table
itself, and any part, sample or copy of it, never leaves.

**Codes few patients hold.** By default a label, code or free-text
value that fewer than 11 patients hold is not named in the description,
and the twin writes those cells made up or, drawn from the private
model, again in the column's own forms (sections 7 and 9). A code that
is not one of the identifiers the Safe Harbor rule lists -- a drug code,
a diagnosis code -- may still appear in the twin where fewer than 11
patients hold it: a column of codes read as numbers can keep its own
values as a count does, and in a dense list of codes a made-up code can
be a real one. On the public tables of release 40m4 this happened in
two columns, a column of drug codes read as numbers (3,268 cells of 66
codes) and a list of diagnosis codes (172 cells of 43 codes), and 0 rows
of either twin equalled a row of its real table. Such a code says only
that a patient with that code is in your table; every other column of
that twin row is made up by synthtwin. The owner ruled on 2026-12-18
that such a code is not a HIPAA identifier and that this is not a limit
of the twin. Names, dates, record numbers, addresses and free text keep
their protection and the rule of 11, and a postal code or a pair of
coordinates is an identifier however many patients share it (below).

**Before the twin leaves, run the five twin-versus-real checks**, with
the same table you gave `synthtwin twin`:

```
synthtwin check my-table.csv
```

They read the twin in `my-table-synthtwin` against your table, on the
protected computer: C1 copied rows; C2 rows closer to a real one than
chance allows; C3 copied patients, by their readings, their dates or
their whole list of values of any column; C4 real identifiers, people's
names (also in another column than their own), ages past 90, rare real
dates, what few people typed among numbers, dates or times, and an e-mail
address, a web address or a social security number of a few people wherever
it stands; and C5 combinations only one real person holds, more often than
chance. The checks read your table as the twin writes it: everybody of 90
or older as 90, and an age or a weight that few patients have as the
neighbour that stands for it. C2 splits your table in two by person three
ways and averages what it reads at the three, so its answer does not hang
on how one split happened to fall: on invented tables, new samples of the
same invented population failed it 9 times in 396 read at one split and
none of 132 times read at three. A twin with a quarter of one per cent of
its rows copied exactly from the table, which one split missed, fails it
now, and so does one with half of one per cent moved a hair from real
ones; rows that sit only a little nearer the real ones than new patients'
would, or a few copied with small changes, can pass it, as they could at
one split by luck. C2 takes about three times as long as one split did:
measured on a table of 2,000,000 rows, 3.3 minutes against 1.1, so the
five checks take about 23 minutes there where they took 20.

**Names of things.** "Lactated Ringers", "Heart Rate" and "Anemia,
Unspecified" are written as a person's name is. The checks believe what
you answered about a column (`no`, `code` or `measurement`) as far as its
values bear it out. A column with common given names, titles or degrees,
or with one name a patient, is read as people's names whatever you
answered, and no answer frees a record number, or a postal code written as
an address writes it. The screen names the columns it took as names of things on your answer, and
how many of their values look like a person's name. Look once more at
those columns before the twin leaves: a single name on no list, typed by
mistake among medicines, is not seen.

**Places.** A place smaller than a state identifies people, however many
share it (HIPAA's Safe Harbor). The checks refuse a twin that holds a real
postal code or a real pair of coordinates of a column, whatever you
answered about it. They know a postal code by the way your table writes
it: behind a street, behind a state's two letters or its name, with its
last four figures ("93171-4009"), behind the word ZIP, or in a column
named for a place. The screen names the column and prints the line that
makes the twin again with that column made up. They refuse a street
address that one to ten patients have, a house's number with its street,
in whatever words and in every column ("lives at 28 Oak Lane", "28 Oak Ln,
apt 4"), where the twin holds more of them than chance makes in a town as
full as yours. **They do not look for the name of a town, a street or a
clinic by itself, nor for an address without an English word for a street
("28 Broadway"), nor for a postal code that stands alone in a column whose
name says nothing.** Answer `identifier` for every column that holds one:
then the program makes it up.

**Postal codes, or codes of operations?** "Briarford, 93171" and "LIPID
PANEL, 80061" are written alike. The checks cannot tell, and refuse the
twin until you do. If the column holds codes of operations, tests,
medicines or bills, answer `code`: the screen prints the line. If it holds
postal codes, answer `identifier`. If it holds both, take the addresses out
of a copy of your table, or answer `identifier`: the answer `code` would let
"Briarford, 93171" leave.

**Whose the rows are.** Where you answered several columns to name the
person, the program and the checks count people in the one named as a
patient's number, whichever stands first in the table; where several are,
rows that share any of the patient's numbers are one person. Where no name says
so, all rows joined by any of these numbers count as one person, and hardly
a word of your remarks then stands in the twin: answer `record` for the
number of a stay or of a clinician. All rows without a patient's number
count as one unknown person.

**Two record systems in one table.** A column is known as the patient's
number by its name: `patient_id`, `empi`, `subject_no`,
`medical_record_number`, `chart_no`, `hospital_no`, `nhs_number`,
`pt_id` and names built like them. Not every hospital's name is
known (`uhid`, `mr_no`, `registration_no`), nor are `record_id` and
`study_id`, which number a row or a study as often. Where a table holds
two numbers of the patient and some patients have only the second, give
that column a name the program knows, `patient_id_2` say, before you
describe the table: under an unknown name all of them are one unknown
person, and their wards and results may be missing from the twin.

**Rows a person.** Where the twin's patients have far more or fewer rows
than yours, the checks' report says so in a line that begins `Rows a
person`. No check refuses a twin for that, but a count of visits a person
comes out differently on such a twin.

**The report leaves with the twin, and the checks read it.** They look
for the file the twin was written with (`my-table-twin-report.txt`
beside `my-table-twin.csv`) and refuse a twin whose report prints a
telephone, a record number or an exact long score that ten patients or
fewer have. Where that file does not stand beside the twin, C4 says "No
report stands beside the twin", which refuses nothing: put the report
back beside it, or look through it yourself before it leaves.

**Ages above 89.** "95 yo", "aged 95", "95yoF" or "in her nineties" says
an exact old age and is refused however many patients have it: make the
twin again, and answer that a column of labels holds ages where it does.
"95 years" alone may be a length of time, and is taken as you answered.
A few texts of another kind read as an age (`100 F with no chills`).

**Numbers of visits, sites and beds.** A column named `VISIT_NO` or
`SITE_ID` is read as record numbers until you say what it holds. Answer
`measurement` or `code`, and a number that more than ten of your patients
share is nobody's. A longer number that one patient alone has, such as a
record number typed there by mistake, is still refused.

**Made-up remarks.** A made-up remark of a few common words can equal a
real one by chance. The checks count how often one half of your own
patients writes what the other half wrote, and allow the twin no more.

The screen shows counts and a verdict for each check, never a value of
either table, and the same report is written beside the twin as
`my-table-twin-checks.txt` (it stays on the protected computer). A check
marked `n/a` found nothing on this table to measure and counts as
passed: C1 where a row of your table is only a code and its name, C2
where one column alone could be measured, C5 where no column says
anything of the patient. The last line is the answer:

- `RESULT: PASS` -- all five checks passed; the twin may leave once
  your institution approves.
- `RESULT: FAIL` -- do not let the twin leave. Make another twin with
  another seed (`synthtwin twin my-table.csv --replace --seed 2`) and
  run `synthtwin check my-table.csv` again, as the screen says. If the
  same check fails again, keep every twin of this table on the
  protected computer and ask the project, naming the check that failed.
- `RESULT: FAIL (C2)` followed by "Another seed will not help here" --
  columns whose age question is still open are written with every value
  from 90 up as 90, which draws the twin's rows toward the middle of the
  real rows. If those columns are not ages, write `no` beside
  `your_answer` for each in the questions file and type the two lines
  the screen prints; if they are ages, keep every twin on the protected
  computer and ask the project.
- `RESULT: FAIL (C4)` followed by "Another seed will not help here" --
  either the values of a column look like people's names and nobody has
  said whether they are, or you answered that a column names no person
  and its values say otherwise. The screen names the column and prints
  the line that gives the answer and makes the twin again. Type it only
  where its words are true of the column.

It works the same in the Windows ready folder's window and in an
ordinary install. If you made the twin with `--out-dir`, give the check
the same `--out-dir`; `--twin` names a twin file of your own choosing.

## 7. Write the code on the twin, run it unchanged on the real table

1. Load the twin exactly as you will load the real table: the same
   column names, in the same order, in the same kind of file.
2. Write and test the whole analysis on the twin, with whatever help you
   like.
3. Bring the finished code back to the protected computer, point it at
   the real table, and run it there. That run gives the results.

What can differ between the two runs, and why:

- **The day of the month** of a drawn date is made up, so an analysis
  of the exact calendar day (a holiday, a pattern by day of the month)
  cannot match. Weekday, month and time of day are kept.
- **A month few patients fall in.** Where one patient has several dated
  rows, the twin keeps how many dates each month holds as closely as
  moving each patient's dates together by whole weeks allows, but a
  month in which fewer than 11 patients have a date (most often the
  first or the last month of an extract) is not kept on its own: its
  dates are counted with the month beside it.
- **Identifiers are made up.** Joining the twin to another table by a
  record number finds nothing real; two twins of one study join by the
  patient column only when made with `--linked-to`.
- **Words typed among numbers.** Where a column of numbers, dates or
  times also holds a few words (`refused`, `not done`, a remark about one
  patient), the twin writes the words that 11 patients or more have and
  puts `text-1`, `text-2` in place of the others. A day, a telephone number
  or `chart 1234` typed there is one patient's own, whatever words many
  share beside it, and goes the same way; an amount with its sign (`<0.15`,
  `$12,500`) and a range (`5-10`) stay as they are. Version 0.1.0 could
  write a remark that one patient alone had: make again, with this version,
  any twin of a real table before you share it. In a column of more than
  1,000 different values every such word becomes `text-1`, the common ones
  too.
- **Long numbers typed among short ones.** A telephone number, a record
  number or a day (`20220314`) typed into a column of counts or results is
  a number like the others to your code. Where fewer than 11 patients have
  it, the twin writes its size alone: `3195550142` becomes `3000000000`, or
  `3500000000` where the column holds a larger number. Your code meets the
  same value out of range. A true result of seven figures or more that few
  patients have, such as `1234567` copies of a virus among numbers of five
  figures or fewer, is written the same way (`1500000`); one that ends in
  three noughts stays. The twin's report prints no such number either, and
  the averages of such a column with four figures only.
- **The patient at the end of a scale.** Most numbers of a twin drawn from
  the private model are numbers of your table, dealt out to made-up
  patients. So one made-up patient could hold all the weights of your
  heaviest patient. The numbers of such a patient are now written a little
  higher or lower (`140.2` as `140.5`); the highest and the lowest number
  of the column stay. Version 0.1.0 wrote them as they were.
- **Rare values are pooled.** A label fewer than 11 rows hold is not
  named in the summary (fewer than 11 patients, where a column names
  the patient). A twin made from the summary alone writes made-up
  labels for those rows; a twin drawn from the private model writes
  those cells again in the column's own forms rather than copying them,
  so code that names a rare label finds none of its real rows on the
  twin (the twin's report says which columns had such a value written as
  a made-up one; a code that is not an identifier may still appear
  there, section 6). A value is counted
  by its content: the same words in another letter case, or with a space
  at an end, are one value, so the twin may write a spelling of a common
  value that few patients wrote that way. In a column of numbers whose
  rare values the summary joins into bands, a twin drawn from the
  private model writes each joined value as its band's own value, as the
  summary writes the band, or, in a column of numbers written without a
  unit, as another band's value of the same sign and number of figures
  that the twin does not yet hold, taken only between the two values of
  the twin's untouched cells that the replaced value stood between, so
  the column keeps its count of different values wherever such a band
  value is free (release 40m); a twin made from the summary alone can
  meet one by chance (section 10).
- **Ages are capped.** A column read as an age holds 90 for every age
  from 90 up (for an age counted in months, weeks or days, 90 years in
  that unit), on the twin as in the description; a column of age groups
  only one of which holds those ages keeps its groups as written
  (section 5).
- **Births keep their years only.** A birth's month and day are made
  up, everyone aged 90 or more is born in 1937, and on a table of
  several visits a patient the age written beside a visit can differ
  from the patient's birth where one of the patient's ages is 90 or over
  (section 1).
- **A patient's own level** across repeated rows is kept only in part
  (section 9), so a mixed model's patient variance comes out smaller on
  the twin.
- **A step that depends on more than the twin holds**, such as a cut
  into quartiles of a column whose ends are not published, can succeed
  on the twin and fail on the real table.
- **Effects are approximate.** Check on your table any effect the twin
  shows; never read a negative finding from the twin.

## 8. When something is refused, or warned

synthtwin never stops without saying what went wrong and what to do
next, and a refused run writes nothing, so it is safe to correct and run
again. A warning lets the run go on. Find the first words on your
screen below; the message itself always says more, in your table's own
names.

**The three that come up most often.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "synthtwin makes twins of large tables only, and this table is below its floor" | Fewer than 20,000 rows that hold a value, or fewer than 1,000 people where one person has several rows. | Describe the whole extract, not a sample; combine sites or years into one table. |
| "It does not fit on this computer" / "It does not fit: this run may use ..." | A step would need more memory than this computer, session or job may use. Nothing was written. | Use a computer, session or job with at least the memory the message names; or keep only the columns your analysis needs, saved as a table of their own; or a random sample of the rows (the twin then has the sample's rows). |
| "synthtwin stopped because something is already at one of the names it would write" | An earlier run's files are at the names this run writes. | Add `--replace` to the same command, or move the old files away, or give `--out-dir` another folder. |

**The table's size and the people in it.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "... reads as 1 person, below its floor of 1,000 people, because rows sharing a value of ANY of ..." | Two or more columns of record numbers repeat, and a number several people share (a clinician's) joins them into one person. | Name the patient column with `--person` and its name, as the message lists. |
| "This table holds 48 rows, and synthtwin describes a table of 100 rows or more" | A table under 100 rows. You normally see the floor message above instead. | Describe the fuller table. |
| "... fits only if other programs are closed" (a warning) | The run fits this computer's memory only without the programs people keep open beside it. The run starts. | Close the other programs now and keep them closed; if the computer slows to a crawl, stop it (Ctrl+C) and use a larger computer. |
| "But it MAY NOT FIT" (a warning) | The table's first lines suggest it fits, but more different values further down, or rows typed by a key, could need more. The run starts. | Watch it; if it slows to a crawl, stop it (Ctrl+C) and use the memory the message names, fewer columns or a random sample. |
| "synthtwin cannot read how much memory this computer has" (a warning, on Windows) | Windows does not let synthtwin read the memory. The run starts. | Read Installed RAM (Settings, System, About) and do what the message says for that much memory. |
| "Expected on a computer as fast as the one synthtwin was measured on ..." | Not a warning: before a long run at a terminal, each step's hours and memory. | Leave the window open until the run ends. |
| "There was not enough memory to read ...", "... to finish describing ...", "... to build the twin ...", "... to finish checking a file ...", "... to check the twin against ...", "... to read the description ..." | The computer ran out of memory during a step. Nothing was written. | Close other programs and run again; or use more memory, fewer columns, or a random sample of rows (not the first rows). |

**The table file.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "There is no file at ...", "... is a folder, not a file", "... could not be opened (permission denied)" | The path does not lead to a table you can read. | Check the spelling of the path; give the file itself; check you may read it and that no program holds it open. |
| "The file ... is empty", "... has column names but no data rows" | Nothing to describe. | Give the file that holds the rows. |
| "The file ... looks like it was saved as UTF-32 text, or as UTF-16 text without the byte-order mark" | Not a text encoding synthtwin reads. | Save it again as "CSV UTF-8". |
| "The rows in ... do not all have the same number of values", "The rows of ... end in a comma with nothing after it", "There is an empty line in ...", "The first row of ... ends in an empty name in quotation marks", "... could not be read as a CSV table", "One value in ... is longer than 10000000 characters" | The file's layout is broken somewhere: usually a value holding a comma without quotation marks, or a quotation mark never closed. | Fix the place the message names, or save the table again from the program that made it, then run again. |
| "The last row of ... opens with a word that names a total" | A row of totals under the table. | Delete that row and run again. |
| "The last ... line(s) of ... hold fewer or more values than the ... columns its first row names" | A note or footer the saving program wrote under the table (`Report generated ...`). | Delete those last lines, and a row of totals just above them if there is one. |
| "... one cell holds a run of figures, signs and spaces so long ..." | A cell holds thousands of figures. | Describe the table without that column, or with those cells split. |
| "The file ... changed while synthtwin was reading it", "synthtwin read ... twice and got two different answers", "... the two readings do not agree about the name of column ...", "... about the value in row ..." | The file changed during the run, or holds a stray mark two readers read differently. | Make sure nothing else is writing to it; save it again as "CSV UTF-8"; run again. |
| "... is a workbook protected by a password", "... saved by Excel 95 or earlier", "... an Office compound file that holds no workbook", "... holds a web page or markup rather than a workbook, and no table", "... packed in a way synthtwin cannot open", "... begins like a spreadsheet workbook but the rest of it could not be opened", "... whose inside is damaged", "... contains a document type declaration" | The workbook cannot be read as it is (`.xls`, `.xlsb` and `.ods` are read). | Open it in your spreadsheet program, remove any password, and save it as an ordinary `.xlsx` (or as CSV UTF-8, which also keeps the relations: section 2). |
| "synthtwin read your table from the sheet ..." (a caution) | The workbook holds rows on more than one sheet, or the table's sheet is not the first: the sheet read is named, and the others holding rows are written EMPTY in the twin. | Nothing, if that is your table's sheet; otherwise name it with `--sheet`. |
| "... has no sheet called ...", "... is a spreadsheet workbook with no sheet synthtwin can read", "... holds no cells at all" | The sheet named is not there, or is hidden or empty. | Name the table's sheet with `--sheet`, as the message lists them; unhide it. |
| "... is an Excel 97-2003 workbook (.xls)", "... an Excel binary workbook (.xlsb)", "... an OpenDocument spreadsheet (.ods)", "... an Excel 2003 XML workbook", "... a web page holding a table" (a caution) | Read as it is; its twin is an `.xlsx` workbook. | Give your code the twin's name. On the real file the same code needs a reader for that kind: in pandas, `xlrd` for `.xls`, `pyxlsb` for `.xlsb`, `odfpy` for `.ods` (an Excel 2003 XML or web-page workbook is read by none of them: save the real file as `.xlsx`). |
| "... holds more than ... cells", "... stretches across more than ... cells", "... reaching past row 1048576", "... reaching past column 16384", "... a cell with more than 32767 characters" | The sheet is larger than this computer's memory holds read from a workbook (a million cells where the run does not weigh the computer), or holds stray cells far from the table. | Delete stray cells; or save the sheet as CSV and twin that: a CSV is read a group of columns at a time. |
| "... expands to more than ... megabytes", "... a part that expands to more than 200 times ...", "... more than 4096 parts", "... more than ... entries", "... a part named as though it belonged outside the file" | The workbook is shaped the way files built to exhaust a reader are. | Check that it is the table you meant; save it as CSV. |
| "... holds cells wearing more than one number format ...", "... holds numbers wearing more than one kind of number format ..." | One column mixes number formats (decimals, percentages, dates). | Give every cell of that column one number format and save again. |
| "... is an Arrow (Feather) file, which this release of synthtwin does not read" (also ORC and SPSS portable) | A file kind refused by name. | Save it as CSV, Parquet, Stata, SAS or SPSS (`.sav`). |
| "... begins like a Parquet file but could not be read as one", "... keeps some of its columns in other files", "... holds lists, maps or groups of fields in each cell", "... is stored as a kind of value synthtwin does not read", "... holds a date before the year 1 or after the year 9999" | The file from another system holds something synthtwin cannot read or write back. | Do what the message says (save again, one file, flat columns, a mistyped date); saving it as CSV is always read. |
| "The twin's column ... could not be written into a ... file" | A twin value does not fit the file's storage. Nothing was written. | Describe the table again with this release; if it stays, twin a CSV copy. |

**The command line and its options.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "The smallest group size can be raised but not lowered", "... must be a whole number written in figures", "... must be a whole number of 1 or more" | `--smallest-group` was given a number under 11 or no number. | Give a whole number of 11 or more, or leave the option out. |
| "The seed has to be written in plain figures", "The seed ... is larger than the largest seed" | `--seed` was not a whole number from 0 to 18446744073709551615. | Give such a number, for example `--seed 2`. |
| "--delimiter takes one of four characters", "You said the columns of ... are separated by ...", "... is a workbook ... no character between its columns to declare" | The separator given is not one synthtwin reads, contradicts the file, or was given for a workbook. | Give a comma, semicolon, vertical bar or `tab`, or leave the option out. |
| "--century takes a column's name ...", "--date-count takes a column's name and then the system ...", "--metadata-rows takes 0 or 2 ..." | An option was given a value it does not take. | Use one of the values the message lists. |
| "The column ... was named with both --identifier and --code", "... both --decimal-comma and --code", "You named the value ... with --missing-value, and you also used --decimal-comma" | Two options ask for opposite things. | Keep the one you meant. |
| "The column ... was named with both --person and --stay." | `--person` names the patient, `--stay` a stay of that patient; one column cannot be both. | Name the patient's column with `--person` and the stay's with `--stay`. |
| "The column ... is said to be two things: the patient ... and a stay ..." | The same, said in two places: an option and an answer of your file, or two answers of the file. The sentence names both. | Keep the one that is right: the sentence says what to take off the command or to write in the file. Nothing was written. |
| "You asked synthtwin to treat a column called ... but this table has no column with that name" | A column name was misspelled. | Write it as the message lists the table's columns. |

**Where files go, and names already taken.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "The ... path ... was not accepted: it looks like a web or network address", "... it starts with two slashes", "... a special Windows device prefix", "... is a link" (on Windows), "... could not be safely examined", "... when fully spelled out it leads to ..." | synthtwin takes only plain paths on this computer. On Windows a link (a synced Documents or Desktop folder among them) and a network place typed as `\\server\share` are refused. | Copy the table into a folder of your own on this computer (on Windows, `C:\Users\YOU\twin-work`) and give that path. |
| "The table ... is on a network drive" (a warning) | A Windows mapped drive (such as `Z:`): it is read where it is, and the run goes on. | Check that the share is private to you and inside the protected data area; if you can, copy the table onto the computer's own disk. |
| "The folder ... does not exist, so synthtwin cannot write ...", "synthtwin cannot make the folder ...", "Something that is not a folder is already at ..." | The folder for the files is missing, cannot be made here, or its name is taken. | Make the folder first, give `--out-dir` a folder you can save files in, or move what stands at that name. |
| "synthtwin stopped because something is already at the name it would write" (the quality report) | An earlier quality report is there. | Add `--replace`, or move it. |
| "synthtwin cannot write to ..., because a folder of that name is already there", "... because something that is not an ordinary file is already there", "... could not be written to ... Please check that you have permission" | The name is taken by a folder or a special file, or the folder refuses writing. | Move it, choose another `--out-dir`, check your permission, and close the file in Excel or any other program. |
| "... would have replaced your own table ...", "... would have replaced the description at ...", "... are two names for the same file", "The checks' report would be written at ..., which is your table or the twin itself ..." | A link points one output back at an input. Nothing was written. | Remove the link, or give `--out-dir` another folder. |
| "synthtwin will not write its questions to ..." (a warning) | A file of your own stands where the questions file goes. The description is written; the questions are named on the screen. | Move that file, or run again with `--out-dir` a folder of its own. |
| "synthtwin could not make itself a working file beside ..." | Leftovers of an interrupted run (`.synthtwin-part-` files). | Check them, delete them, run again. |
| "synthtwin could not put things back as they were" | A run that stopped could not restore every file; the message lists what is at each name. | Check each named file before using it, and finish by hand. |

**The private folder, its key and the record of earlier descriptions.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "This table was summarised before under the name '...', and this run would write a different summary of it" (the screen's "summary" is the description) | An answer, a setting or a newer release changes what the description publishes; someone holding both descriptions could narrow a small group of patients. | If the earlier description never left the protected computer, run the same command again with `--replace-description`; otherwise share only the earlier one. |
| "This table was summarised before under the name '...'. Summarising it again under another name ..." | The same table under a new name. | Run again with `--name` and the old name the message gives. |
| "A different table was summarised before under the name ..." | Another table already has this name. | If it is a newer extract of the same table, share only one of the two descriptions; if a different table, run again with `--name` and a new name. |
| "This table was summarised before with a different secret file", "The secret file synthtwin keeps at ... is missing ...", "The secret file at ... is damaged ...", "The record of earlier summaries at ... cannot be read" | synthtwin's secret file (its private key) or the record of earlier descriptions in the private folder was lost, replaced or damaged. | Put the old file back, as the message says; only if no earlier description of these tables was ever shared, follow its `--new-key` or `--replace-description` advice. |
| "`--new-key` makes a new secret file only where ..." | `--new-key` was given where it is not needed. | Run again without it. |
| "Another synthtwin run is making a summary on this computer" | Two runs at once, or a run that stopped with the computer. | Wait for the other run; if none is running, delete the lock file the message names. |
| "The secret file at ... can be read or changed by other accounts", "The data folder at ... can be changed by other accounts" | On the computer's own disk, the private folder or its secret file is open to others. | `chmod 600` the secret file or `chmod 700` the folder, as the message writes it, and run again. |
| "Your private synthtwin folder, ..., is on a network drive or another disk" (a warning) | The inside record will be written on a network drive; the run goes on, and the twin is the same as on the computer's own disk. | Section 4, "Keep the private record off a network drive if you can". |
| "WARNING: synthtwin's secret file at ... is on a network drive ...", "WARNING: synthtwin's data folder at ... is on a network drive ..." (warnings) | On that drive other people may be able to read the secret file or change the folder. The run goes on. | Ask whoever looks after the drive to make your folder private to you, or point `XDG_DATA_HOME` at a private folder on the computer's own disk. |
| "The inside record was not written: ... The twin will be built from the description alone" | The private folder is a downloads folder, a cloud-synced folder, a folder under version control, outside your private data folder, or open to other accounts on this disk. The twin loses the relations between columns. | Stop; point `XDG_DATA_HOME` at a private folder that is kept (`chmod 700`), and run again. |
| "The ... was written beside another version of this description, so the twin is built from the description alone" | The description was changed or rewritten after the record. | Describe the table again. |
| "synthtwin made a new secret file on this computer, ...", "No record of earlier summaries was found ..." | Not warnings: the first run of this installation. The secret file is synthtwin's private key. | Keep the key: describing the same table again needs it. |

**The questions and the answers file.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "You ended the run before answering every question, so nothing was written" | Ctrl+D (Ctrl+Z on Windows) at a question. | Run the same command again to answer. |
| "QUESTIONS ABOUT YOUR COLUMNS NEED A PERSON" | Nobody was at the keyboard, and the table raises questions about its columns, which synthtwin never answers for you: only the questions file was written (exit status 1). | Answer them at a keyboard, or write one of the listed answers beside `your_answer` of each in the questions file and run the line printed last. |
| "... QUESTION(S) ABOUT YOUR COLUMNS ARE NOT ANSWERED" | The questions file handed back leaves a question about a column blank: nothing was written. | Write an answer beside each question listed (`not sure` where it is offered) and run the same command again. |
| "YOUR ANSWERS RAISED ... MORE QUESTION(S) ABOUT YOUR COLUMNS" | Your answers raised a question the file did not hold: the questions file was written again, every answer you gave kept in it. | Answer the new question(s) in that file and run the same command again. |
| "You ended the questions here. synthtwin answers no question about a column for you, so the run stops" | Ctrl+D (Ctrl+Z, then Enter, on Windows) at a question after the files were written. | Answer the questions listed at a keyboard or in the questions file, and run again. |
| "The questions file at ... answers the column ... with ..., which is not one of the answers that question offers" | An answer written in the questions file is not on its list. | Write one of the answers the message lists. |
| "There is no file at ... That is where synthtwin looked for your answers", "Your answers file ... could not be opened", "... is a folder, not a file", "... is not readable as text", "... holds curly quotation marks", "... is not a synthtwin questions file", "... has something at ... that is not a question", "... has no column name", "... has no measurement name", "... has lost the list of answers it offers", "... names 'column' twice", "... more than 64 deep", "... a number written with more than 4096 characters", "... ran out of memory reading your answers file" | The file after `--answers` is not a questions file synthtwin can read, or was damaged by editing. | Name the right file; put straight quotation marks back and save it as plain text; or run without `--answers` and answer the fresh questions file. |
| "Line ... of your answers file at ..." | One line of a text file of answers (`column = answer`) cannot be used: the message says which and why. | Fix or delete that line as the message says. |
| "Your answers file ... is written as lines 'column = answer' ... and there is none at ..." | A text file of answers needs the questions file of an earlier run. | Run once without `--answers` first. |
| "Your answers in ... say one spelling is both a value and 'no value'", "... say two things about the codes in the column ...", "... say two things about the measurement ..." | Two answers contradict each other. | Leave one of the two blank. |
| "The questions file ... answers a question about how the file is read ... and also names ..." | A file-wide answer and a column answer in one run. | Do it in two runs. The message gives the shortest way: the command again without that file and with, for example, `--first-row names --replace`, then the columns answered in the questions file that run writes. Or run `synthtwin twin` at a keyboard, which asks how the file is read first and then about the columns (section 5). |
| "synthtwin stopped because the answers kept in ... were given about another file ...", "... does not say which file its answers were given about", "... were given when the table was read with ..." | `synthtwin twin` will not hand back answers given about another table or another reading of this one. | Move that questions file away and run with `--replace`, or give `--out-dir` another folder, or repeat the options of the first run. |
| "The column ... was named with --century, but ...", "... with --decimal-comma, but ...", "... with --date-count ..., but its cells did not read ...", "... with --date-column, but ...", "... with --twelve-hour, but ...", "... with --twelve-hour, and its times were read that way. Too few of its rows write a time ...", "You named the column ... with --decimal-comma, and then answered ...", "The column ... was answered as clock times written as figures, but ...", "Your answer in the questions file about the codes ... did not reach ...", "You answered in the questions file about the codes ..., but ..." (warnings) | An option or answer did not reach the column it names; the description is right about everything else. | Check the column's name, and run again without that option, or as the message says. |

**The description file** (`synthtwin generate` and `synthtwin validate`
read it).

| The screen says | What it means | What to do |
| --- | --- | --- |
| "There is no file at ... That is where synthtwin looked for the description of your table", "The description at ... could not be opened", "... is a folder, not a file. Please give the path of the description itself" | The path does not lead to a description. | Give the file whose name ends in `-profile.json`. |
| "This description was written by a newer version of synthtwin" | An older synthtwin met a newer description. | Update synthtwin; do not describe the table again on this computer. |
| "This description was written by an older version of synthtwin" | A description from an older release. | Describe the table again, with every option you gave the first time. |
| "... was written with the smallest group size lowered to 1 ..." | A description an earlier version allowed and this one refuses. | Describe the table again; delete the old description and every file made from it. |
| "... stopped making sense at line ...", "... is not in the exact form synthtwin writes", "The description has no entry called ...", "... has an entry called ... and this version of synthtwin does not know it", "The description does not hold together ...", "... holds something written as a number that is not a number", "... holds a character that cannot be written as text", "... nested inside one another more than 32 deep", "... a number written with more than 64 characters", "... is not readable as text", "The entry called ... holds ...", "The description's chain between columns breaks its rule ..." | The description was edited, cut short or written by something else. synthtwin builds no twin from a description that is not in the exact form it writes or whose facts do not hold together. | Describe the table again with `synthtwin profile`, and use the file exactly as it is written: never open and save it in an editor. |
| "The description says something under 'grain' ..." | A newer synthtwin wrote it. | Update synthtwin. |
| "synthtwin stopped because the description asks for a table that cannot exist" | Two published facts cannot both hold. | Describe the table again. |
| "Column number ... holds numbers shown as times of day ...", and the reading refusals that end "this file may not be your own table" | `validate` was pointed at a file it could not read, or the description is older than the file. | Do what the message says; describe the table again where it asks. |
| "'...' holds dates your description keeps as record numbers or in people ..., and this twin was built from the description alone, without the inside record" (a caution of `synthtwin generate`) | The description was moved, renamed or copied after `synthtwin profile` wrote it, or the inside record was refused by its folder: the named columns' births and other hidden dates are made up in years no date of your table takes. | Build the twin where the description was written (`synthtwin twin` does both steps); where the record was refused, point `XDG_DATA_HOME` at a private folder that is kept and run again. |
| "'...' holds dates your description keeps as record numbers or in people ..., and the inside record could not write it on the calendar" (a caution) | A twin drawn from the inside record left that column as the description writes it. | Compute ages from an age column where your table has one, as the message says. |
| "'...' repeats (... different values over ... rows) and nobody has said whether it names the patient" (a caution, also in the twin's report under "WHO THE ROWS ARE ABOUT: NOBODY HAS SAID") | A column of record numbers repeats and no answer says whether it names the patient: every value of it gets the same few rows on the twin. | If it names the patient, answer `identifier` to its question in the questions file, or add `--person` and its name, and run again; if it names a record of the patient (a visit, an order), answer `record`. |

**The five checks.**

| The screen says | What it means | What to do |
| --- | --- | --- |
| "There is no twin at ... to check" | No twin in the folder `synthtwin twin` writes. | Make the twin first; or give `--out-dir` the folder you used, or `--twin` the twin's file. |
| "RESULT: FAIL (...). Do not let this twin leave this computer" | A check found the twin too close to the real table. | Make another twin with another seed and check it again; if the same check fails again, look at "Prepare your table" in section 2, for some refusals come from a way of writing that you can change; else keep every twin inside and ask the project (section 6). |
| "RESULT: FAIL (C2) ... Another seed will not help here" | Columns whose age question is open, written with every value from 90 up as 90. | Answer `no` for columns that are not ages, as the screen says; otherwise keep every twin inside and ask the project. |
| "RESULT: FAIL (C4) ... Another seed will not help here" | A column's values look like people's names and nobody has said whether they are; or you answered that they are not, and they read as people's names or numbers. | Type the line the screen prints where it is true of the column. Where the column may name a person, answer `identifier`. |
| "Look at column(s) ...: among the numbers, dates, times or labels the twin holds a text that only a few real people have ..." | A cell of the twin holds a name, a telephone, an address, a record number, a note or a rare word that ten people or fewer of your table have. Version 0.1.0 could write such texts. | Make the twin again with this version. If the line comes back, empty such texts in a copy of your table and make the twin from that copy. |
| "... twin cells hold a real postal code or a real pair of coordinates of this column" | The column holds addresses or positions, and the twin was made with them as they stand. | Type the line the screen prints. If the screen first says to write `identifier` beside every `your_answer` for a column, do that before. Or take the column, or the codes in it, out of a copy of your table and make the twin from that copy. |
| "... twin cells hold five figures of this column that may be a real postal code" | Five figures stand behind a word and a comma, or as a postal code with its last four does. They may be postal codes, or codes of operations, tests, medicines or bills. | The screen prints two lines. Type the first (`--code`) only if none of these numbers is a postal code; type the second (`--identifier`) if any is. |
| "You answered that ... holds codes, but some of its numbers are written in the twin as an address writes a place" | Some cells are written as only an address usually is: five figures behind a street or a state, or with four more behind them. A list of insurers can be written so ("Medicaid, Texas 75185"). | No answer lets these cells leave as they are. If they are codes, take the numbers out of the column in a copy of your table, or put them in a column of their own there. If they are postal codes, type the line with `--identifier`. |
| "... twin cells hold a long number that stands among the words of a real cell" | The words are made up, but a postal code, a lot, a serial number or a latitude behind them is a real one. Version 0.1.0 wrote such numbers. | Describe the table again and make the twin again with this version. If the line comes back, take these numbers out of the column in a copy of your table. |
| "The report beside the twin: ... numbers it prints are ones that 1 to 10 real people have ..." | The report prints a number that only a few real patients have: the largest value of a column where somebody typed a telephone, or a long exact score. Version 0.1.0 could print such numbers. | Make the twin again with this version, and do not take the old report with you. |
| "There was not enough memory to check the twin against ..." | The checks ran out of memory. | Close other programs, or use more memory. |

**A fault in synthtwin itself.** "This is a fault in synthtwin itself"
(the description's own check or a step that went too deep), "This means a
mistake in synthtwin; please report it" (a twin cell its encoding cannot
write) and "The inside record was not written: its fit stopped, a mistake
in synthtwin" are never caused by your table. Report the command you ran
and the size of the table to whoever looks after synthtwin for you,
never your data. Where the fit stopped, the description is written and
the twin is built from the description alone.

**`synthtwin doctor`'s `PROBLEM` lines** each say what to do: a Python
older than 3.11 (install a newer one, then the bundle again); a library
that "could not be loaded" or "is missing" (run the install script
again); an output folder that does not exist or takes no file (name one
with `--out-dir`); a table "large for this computer's" memory, or for
"the ... this session or job may use" (close other programs, use more
memory, or describe a smaller extract of rows taken from the whole
table).

**On Windows**, `windows-install.md`, section 7, lists the ready
folder's own messages (START-HERE's checks, blocked programs).

## 9. What a twin can and cannot tell you

A twin is for writing and testing code. Every number that goes into a
paper comes from running that code on the real table. This section says
how far the twin's own numbers go on the way there.

**How it was measured.** The project keeps seven invented tables of
20,000 rows with relations written into them (a cohort with one row a
patient; visits with several rows a patient; a long table of bedside
readings keyed by item; operating-room clock times; medication orders
joinable to the cohort; laboratory results; accounts), plus a control
table of unrelated columns, and two more for the further scripts below
(a cohort measured two ways, and operations with their surgeons and
anaesthetists). Each is twinned with the commands you type, every
question answered truthfully, at 3 table seeds by 3 twin seeds. The same
analysis scripts then run on the real table, on the twin and on a second
real sample of the same size. A twin's run reaches **the same
conclusion** where every main estimate keeps the real sign wherever the
real p-value is under 0.05, stays on the same side of the 5 per cent
line (a real p-value between 0.01 and 0.10 is not held to it), lies
within about 2.8 standard errors of the real estimate, has a standard
error 0.8 to 1.25 times the real one and an overlapping confidence
interval, and nine in ten of all its estimates do the same.

**What the twin reached in release 40, at 20,000 rows** (release 40e
reached the same figures).

- The 45 headline scripts (405 runs): Table 1 summaries; group tests
  (t-tests, chi-squared and rank tests); linear and logistic regression;
  counts (Poisson, two-part and negative binomial); survival
  (Kaplan-Meier curves, Cox and exponential models); repeated measures
  (random intercepts and slopes, generalised estimating equations, an
  intraclass correlation); time trends; reshaping and linking within a
  table; propensity scores; prediction; missing-data methods; ordinal
  and multinomial models. Every run ran unchanged on the twin, and the
  twin reached the real table's conclusion 1.085 times as often as the
  second real sample did -- about 97 per cent of runs, against about 90
  per cent for the second sample.
- The 35 further scripts (315 runs): time-varying measurements;
  repeated-measures analysis of variance, paired and rank tests,
  Cochran's Q and McNemar; agreement of two methods (Bland-Altman) and
  of two readers; ROC areas, sensitivity and specificity, with repeated
  measurements too; interactions; propensity matching; rates with an
  offset; adjustment for many tests; contingency tables and trend
  tests; Cox models with an interaction, a time-varying effect or a
  shared frailty; competing risks (cumulative incidence, Fine-Gray);
  mixed logistic models and random slopes; crossed random effects;
  zero-inflated and hurdle counts; quantile regression; lasso and ridge;
  multiple imputation; mediation; splines. Every run ran, and the twin
  agreed 1.033 times as often as the second real sample.
- At 100,000 rows, measured once (one table seed, two twins): the twin
  reached the real table's conclusion in 0.909 of its runs, against
  0.955 for a fresh real sample, on release 40 and again on release
  40e; 22 of 162 twin runs differed from the real table on release 40e
  (20 on release 40). The two more are one mixed logistic script whose
  own fit on the real table moved between runs and computers, so that
  fresh real samples differed from it too, while its estimates on the
  twins stayed the same to three places. Release 39's list of the analyses that differed at this
  size named a multiple-testing adjustment on one association, a
  one-year difference and a Cox model with a time-varying effect on one
  table, patients' trajectories over visits, the five-minute marks and
  the last week of the long table of bedside readings, and the
  intraclass correlation of a laboratory value; release 40 made none of
  its 162 runs worse.

So on tables like these, taken together, the analyses above --
regressions, survival models, mixed models and tests without a model
among them -- reached the real table's conclusions at least as often as
a second real sample of the same size did. That is the measure's limit
too: the tables and the scripts are the project's own, every figure is
an agreement over many scripts, it was measured at 20,000 rows and once
at 100,000, and a single analysis on your table can still differ.

**What is not yet reliable on the twin.** Every limit release 40f
carries, each named in the project's change log or plans with whoever
will take it up next, in the words of what it does to an analysis:

*Dates and timelines.*

- **The calendar day.** A drawn date's day of the month is made up.
  Days around a daylight-saving change, and timestamps whose written
  offsets swing between extremes, can land on a different calendar day,
  and on the night the clocks go back the counts by clock hour differ.
- **Dates known only to the month** (`03/2019`) are written as
  month-only dates in their own layout: their years and months follow
  the whole column's, not each patient's. A span left open as
  `9999-12-31` keeps its share; the last dates before it come out about
  a month early.
- **Counts by month along patients' timelines** (release 40f). Where a
  column names the patient, each patient's dates are moved together, by
  whole weeks, toward the real number of dates in each calendar month,
  which the inside record keeps; each patient's weekdays, clock times,
  gaps between visits and lengths of stay stay as they were. On the
  project's 19 invented timeline tables whose months had drifted, the
  monthly counts now differ from the real ones by 0.2 per cent on
  average (11 per cent before; a second real sample of the same size
  differs by about 3), and seasons and interrupted time series come out
  as on the real table. What is left: a month fewer than 11 patients
  fall in (often an extract's first or last month) is counted with the
  month beside it; months are counted in universal time, so where the
  times carry an offset an evening on a month's last day counts in the
  next month (on three invented tables, 0.6 to 1.0 per cent off on
  average, 3 per cent at most); where each patient's dates fill nearly
  the whole calendar, moves by whole weeks cannot reach the real counts;
  and a table whose description already lists every month with its count
  keeps the earlier way of holding months, which on one invented table
  of device readings left a month near the extract's end a third short
  and put about 300 rows in the month after the extract ends.
- **Births and ages.** A birth keeps its real year only, and everyone
  aged 90 or more is born in 1937 whatever year the table was counted in
  (section 10). On a table of several visits a patient, the age written
  beside a visit can differ from the patient's birth where one of the
  patient's ages is 90 or over (section 1). On a
  table of newborns, a birth written with a time of day on the day of a
  visit can, rarely, fall after that visit's time, and where a length of
  stay is stored, a discharge set by it can fall before the birth (on a
  test table built with every birth one day before discharge, 853 rows
  of 20,000).
- **What stands beside a date** (measured on version 0.1.1's invented
  tables). A yes or no that the row before decides, such as readmitted
  within 30 days, is drawn as any other column and does not follow the
  twin's dates: it was right on 73 of 100 second stays. Work it out from
  the dates. The same holds for the YEAR of a date in a column of its
  own, right on 17 rows in 100: the column carries what changes with the
  years, the date beside it does not. In a trial with planned visits the
  study day, the week and the visit's name keep the plan and each other,
  and the dates do not follow it. In a long table of tests, how a result
  changes with the days since an operation fades. A score taken every day
  of a stay keeps its level, and not its rise or fall on the ward, as in
  version 0.1.0. An age group beside an age that goes with no date follows
  the age on about half of the rows. Ages typed wrong on more than 2 rows
  in 100 are left as drawn. A date that your table writes on some of a
  patient's rows alone, such as a transfer on the last two, stands on as
  many rows of the twin but on more patients: count such patients on your
  own table. A column written in two forms of date can put the same
  parts together in other ways in the twin (a `T` or a space, with or
  without seconds, with or without the zone): read such a column with a
  program that takes any of them. A filler date such as `0001-01-01` is
  read as a date of the year 1: blank it, or name it with
  `--missing-value`.
- **Hidden dates on a twin built from the description alone** are
  written in years no date of your table takes (section 1, "Not a twin
  of a moved description").
- **The times of one record** (release 40m). Two clocked times of one
  day keep their real interval and a stored length of stay is placed on
  its dates, but where the twin's own operation spans more days than its
  stay allows the row keeps its dates (about 1.9 per cent of rows on a
  public perioperative record), and a time whose two references are both
  blank is drawn from its own calendar (section 10). A stored duration
  counted in hours, minutes or seconds keeps its exact gap, so a link
  never moves the two times it joins; the rows that hold one time of one
  person (a stay's discharge on each of its rows) take one link, so that
  time stays one. A time typed into a note without its colon
  (`incision 0937`) is read as a time where at least 30 different ones
  stand behind the same word; behind the word of a place (`to room 730`)
  it could be a room, and is guarded as one. Section 2 says how to type
  times. `Born 1925` may be a time or the year in which a very old person
  was born, so a time typed this way between 19:00 and 19:37 comes out
  between 19:38 and 19:59, behind other words too where a patient keeps
  the note on several rows. One thing no way of typing keeps: that
  operations which start early in the day are longer, or shorter, than the
  others.

*Patients, visits and groups.*

- **Who the rows are about.** Where the patient column is not named,
  every patient of the twin has the same few rows (the screen says so,
  section 5). Since release 40l a run with nobody at the keyboard takes
  no column as the patient by its name: the question who each row is
  about waits for your answer in the questions file. Where the patient column's numbers are written in more
  than one width (`0123` and `123`), every patient has the same few rows
  too, as if it were not named.
- **A patient's own level.** Each patient's number of rows, their order
  and their dates are kept, but how alike one patient's repeated values
  are is kept only in part: on a public table of 101,766 hospital stays,
  the correlation between one patient's lengths of stay was 0.19 on the
  table and about 0 on the twin, and between one patient's counts of
  medicines 0.29 and 0.01 (release 40f; release 40l's ties of a long
  table to its patients were not measured again on that table, and
  section 10 gives the public long tables' figures). A mixed model's
  patient variance, an intraclass correlation and the effect of a
  patient's earlier stays on the next come out weaker on the twin, or
  even reversed. This is most so where each stay has many rows and you
  name the stay: on an invented table of two visits a patient the two
  visits' mean results go together at 0.72, in the twin at 0.61 with the
  visit hidden as an ID number, and not at all with it named as a stay.
- **Rows within a patient's visits.** The rules release 40 keeps there
  have edges: a key written in several layouts can have its rows spread
  over other patients (about one key in six on the hardest invented
  table); a column
  that points to another row (a previous stay, a newborn's row naming
  the mother's) is not always kept; a code meant to appear once a
  patient can repeat in large groups; a group key of more than 4,096
  spellings is not read; and a measurement that goes with its patient
  can be paired with another patient's row where a yes-or-no rule needs
  one.
- **Chains of numbers on wide tables.** On the wide invented table, a
  yes or no's effect on a later number came within 20 per cent of the
  real on 49 of 54 numbers (at 100,000 rows by 100 columns); four
  chained numbers were off on release 40 as on release 39, and where a
  number's shape is far from a normal curve the effect can come out 2
  to 20 per cent high. On long chains of numbers, each patient's own
  level of a measurement came out at about a third of its real size.
- **A number held once a patient** on a table of several rows a patient
  (written the same on every row of the patient) is described as record
  numbers: its values are made up and carry no relation, and no answer
  brings it back yet.
- **Groups that are not inside a patient** (a site, a ward) are carried
  only as far as the relations carry them.
- **A key of patient, visit day and line number** can repeat on the
  twin where it never does in your table (section 10).

*Values and answers.*

- **Questionnaire totals** equal the sum of their items on a twin drawn
  from the inside record; a total repeated over a visit's rows has its
  own counts a few rows off (section 4). A subscale total that is itself
  an item of a later total keeps no sum rule, nor does that later total;
  and where a total or its
  items also obey another rule between two columns (one never above
  another), keeping both can fail on a few rows.
- **Long tables of questions and answers.** Date answers and free-text
  answers are made up, the date answers in years no date of your table
  takes (the twin's report counts these made-up cells); a choice fewer
  than 11 patients give is pooled and never named in the summary (a twin
  made from the summary alone writes a stand-in such as `group-12`, or
  `group-bbbcd`, in letters, where the figures that no real label holds
  are spent), as rare labels are in every label column.
- **A laboratory value written test by test** stays on its own test's
  rows where the column naming the test and the code beside it name the
  same tests one to one; where they name them differently, values can
  move to another test's rows.
- **Lists in one cell** (`E11.9;I10`): each code keeps its share, but
  the lists are put together anew, so the count of codes a patient has
  runs slightly high (four-code cells 31.7 per cent against 25.3 on an
  invented table). In a list of words, two that fewer than 11 patients
  write near each other are not put near each other, so that a patient's
  first and family name do not meet in one. A list with a postal code or a
  pair of coordinates among its items is not put together from its real
  items: it is written in its form, with made-up numbers.
- **One value written two ways on a row** (a duration written `48:15`
  and `PT48H15M`) is drawn as two values on the twin.
- **Rare labels and codes.** A label or code fewer than 11 rows hold --
  a value counted by its content, the same words in another letter case
  or with a space at an end being one value -- is never named in the
  summary; the twin writes it made up or, drawn from the private model,
  again in the column's own forms rather than copying it, and a code
  that is not an identifier may still appear in the twin where fewer
  than 11 patients hold it (section 6). A code written in figures and
  read as a count comes under this rule only once it is answered
  `code` (or named with `--code`); read as a count, it keeps its own
  values as a count does, except that where its description joins its
  rare values into bands a twin drawn from the private model writes no
  joined value as it stands, and where its values are a few whole
  numbers with an empty stretch among values 11 or more rows share such a
  twin writes only values 11 or more patients hold (section 10). Numbers
  that were given out one to a patient, such as a health plan's or a
  device's, are known by how seldom two patients share one: each that few
  patients have is written as a free number near by, whatever you answered
  (since version 0.1.1).
- **Places and devices** the Safe Harbor rule names, held back as
  section 5 says, are made up: a five-figure ZIP code, a city, a
  device's number. Made-up ZIP codes keep off your real three-figure
  areas, so where your codes spread over the nation they may come out
  as numbers of six or seven figures: code that reads a ZIP code's first
  three figures runs on the twin but finds no real area there. A column
  whose name says postal code, answered `no`, keeps the first three
  figures and no more (section 2); what an area says of another number,
  such as income, is mostly lost, as in version 0.1.0. A column of
  three-figure ZIP areas is made up while its Safe Harbor question is
  open or answered `yes` (the rule's own form, which keeps every area of
  more than 20,000 people, waits on a list of the restricted areas), and
  a county code is made up whole (keeping its state's two figures is
  decided and not built).
- **Very long free text** keeps its lengths but not its longest cells:
  on an invented table the longest addendum came back with 2,927 words
  against 6,381.

*Files.*

- **Rows of totals and lines under a table** are refused, not carried:
  delete them first.
- **Questions asked only of some people** keep the links of their answers
  where the people not asked have an empty cell. Where they have a word
  such as `Not asked`, empty those cells before you describe the table.
- **A file's order.** A table sorted by time across several devices or
  patients comes back in order within each device or patient only: sort
  it in your code before anything that assumes the whole file is in
  order.
- **Workbooks.** An `.xls` file's filters, defined tables and comments
  are not read; an Excel 2003 XML workbook saved as UTF-16 is not read;
  a number is read as Excel stores it, not as the cell's format shows it
  (`72` where the cell showed `72.0`); and a CSV file whose first column
  name begins like a web page's tag (`<body ...`) is refused as a page.

*Size and time.*

- **Very large tables.** A table that does not fit the computer's memory
  cannot be twinned yet: reading it in pieces is planned and not built.
  The agreement above, on the project's invented tables, has not been
  measured on tables larger than 100,000 rows; section 10 adds public
  tables of 111,016 to 131,408 rows, judged by the public tables' own
  rule.
- **The hours said before a long run** can be about a third short on a
  wide table: they do not yet count the time of the newest relations
  fit.

*The checks of section 6.* The program that writes the twin is the first
lock: it makes up, or sets aside, what few patients have. The checks are
the second. What follows would pass them if the first lock failed, or
makes them refuse a good twin.

- **C1 and C2, copied and nearly copied rows.** C2 can pass a twin with a
  few rows copied from the real table with small changes, as it could at
  one split by luck. Where the twin leaves a column empty, or writes it in
  another way, C1, C2 and C5 ask a second time without it. With three
  columns of seven left empty, a hundred copied rows of twenty thousand
  can pass. C2 can, now and then, fail a good twin of a long table whose
  columns have little to do with one another: 3 of 18 twins of one
  invented table of medicine orders. Make another twin with another seed,
  as the screen says.
- **C3, copied patients,** compares whole lists. It does not see
  - a copied patient with one value changed or left out, one shared out
    between two made-up patients, one whose readings were all rounded, or
    one whose three or four codes many could have;
  - the visit days, copied alone, of a patient with three to five visits a
    week apart, or with about eight and some missed, for others have such
    days too (copied with their readings they are refused);
  - always, a patient's few common values: four or five medicines,
    diagnoses or pulses that many patients have, for two patients come to
    such a list by chance every day. It sees most where the table is
    sorted by patient and time; a list with three seldom codes or more is
    nearly always found, in any order;
  - in a table with a third of its cells blank, a made-up patient who
    holds a part of the weights of your heaviest patient, and nothing
    else.

  It can, now and then, fail a good twin: through a chance date match, or
  where a made-up patient comes by chance to the list of diagnoses,
  medicines or readings that only one of your patients has. Make another
  twin with another seed.
- **C4, names, numbers, places and days.** It takes the names of
  medicines, tests and operations on your word (section 6). Among numbers,
  dates and times it refuses the texts that ten people or fewer have, but
  for one of words that many write, in a column where more than one cell
  in a hundred is a text ("pt refused").
  - *Names.* It refuses two words side by side, in a remark or in a list
    in one cell (`cough;fever`), that one to ten real people write so, as
    a given and a family name. In a column of texts it does not see a name
    of one word, or one that no list of first names holds and no column of
    names has; nor the words of other languages. Nor does it see a given
    and a family name alone in a cell of a column of short names that you
    answered as naming nobody; in a column of at most a hundred different
    values, unless it holds lists; or where each of the two also stands in
    whole entries that more than ten people share and the given name is
    not a common one. synthtwin writes none of these three.
  - *Numbers.* It refuses a number that is one patient's own beside its
    word or beside another number, in whatever words the twin says it,
    where the twin holds more of them than chance gives: a car's plate, a
    county and its voting precinct, a study site and a subject's number, a
    case and its year (`2016/142`). It does not see one of which fewer
    than fifteen are in use beside that word (precincts 1 to 12); a code
    whose letters are also the short name of a measurement (`HCT 401`), or
    a plate whose letters few others have, typed with a blank
    (`KTR 4121`); one typed with other letters than in your table; a pair
    of figures typed before its word; a case number typed `2006/A12` or
    `2006:12`, or one that a couple shares; two short numbers of one stay
    in a table that is not sorted; one of a series in which every number
    is in use; a record number typed as a plain number among measurements
    where it has six figures or fewer, or where more than five cells in a
    thousand of the column have six figures or more; or a lot of five or
    six figures in a list of things you answered `no`. For a column that
    holds such numbers and nothing else, answer `identifier`.
  - *Places.* It refuses a street address that one to ten patients have,
    where the twin holds more of them than chance makes in a town as full
    as yours. It refuses a postal code or a pair of coordinates only where
    the column's own writing shows that it is one, or may be one (section
    6), and among the words of a column you answered `identifier` every
    real number of five figures or more. It does not see the name of a
    town, a street or a hospital by itself, a town set apart from its
    street, a street address without an English word for a street, a few
    real street addresses in a table where many patients live side by side
    or share a building, or a postal code of another country. The answer
    `code` is your word that a column holds no address: there it lets
    "Briarford, 93171" go, and a few doubtful writings.
  - *Ages and days.* It does not read an age that nothing beside it calls
    one ("now 95, at home"), a year of birth typed `b. 1928`, or a real
    month or week copied into a note.
  - *Notes with many numbers,* such as a line of seven vital signs. Every
    number of a made-up line is moved a little, and no whole line is a
    real one; but about one in ten holds six of the seven numbers of one
    real patient's line. No name, date, telephone or record number comes
    with them, and no age of 90 or more.
  - *A code beside the name of another code.* Look once yourself: of the
    rows with a common code in the twin, nearly all should show its name.

  In a table of one row a patient, where 11 rows or more of one person
  carry no number, neither the program nor the checks can tell that they
  are one person's: fill in the numbers or take these rows out first. Some
  ways of writing make C4 refuse every good twin: section 2, "Prepare your
  table", names them.
- **C5, facts that only one person has,** reads what stays the same for
  one person (gender, age, ward, insurance, weight), not the entry of a
  catalogue such as a test with its unit and its flag. It leaves out, too,
  a mark that comes and goes on the rows of the same patient, such as an
  order that was cancelled, and a department that changes from visit to
  visit: a patient who is alone only through these is not looked for.
  - It sees one patient's facts on thirty of 2,000 twin patients, and
    hardly ever on ten. Where each copied patient is a different one, it
    sees them from about one twin patient in ten.
  - If your table has no age, and its other facts are few, such as ward,
    gender and insurance with a weight, it may see none: look at the twin
    yourself.
  - **In a table of one to four rows a patient it misses them, on sixty of
    2,000 patients, where a made-up label of the visit (its reason, its
    unit) stands beside them**, for there it cannot tell what belongs to
    the patient from what belongs to the visit; whole copied rows are
    still refused.
  - One patient's age alone, on many of the twin's patients, it mostly
    takes for the twin's own; so it does with the facts of a very young or
    a very old patient beside the one age the twin writes for all of them,
    where more than ten of your patients of those ages have the same other
    facts.
  - In a table with only two or three facts about a patient it can refuse
    a good twin, and another seed does not always help.

**Before you trust a result, check:**

1. It was computed on the real table, inside the protected area, by the
   code you developed on the twin -- not on the twin.
2. The code ran unchanged on the real table; anything you changed there
   was checked again.
3. The twin's report names no column your analysis rests on among those
   made up (identifiers, rare labels, held columns) or held only
   approximately.
4. The analysis does not rest on the day of the month, on a rare label
   or code, on an identifier's value, on ages above 89, on the exact
   ends of a column, on a month fewer than 11 patients fall in, on how
   alike one patient's repeated values are, or on an age of 90 or over at
   a visit checked against the birth date.
5. Its kind is among the analyses measured above. Where it rests on
   something not yet reliable on the twin, check on the real table that
   every step of the code still does what it did on the twin (the same
   groups, the same rows kept, the same model fitted).
6. No conclusion, positive or negative, was drawn from the twin.
7. Only the results your institution allows leave the protected area.

## 10. Known limits of version 0.1.1

<!-- Sources: STATDIAG-1, PUBDATA-3, PUBDATA-4, PUBDATA-5, FIXA-1 to FIXJ-1, LAND40L-1, LAND40M-1, ROADMAP-AFTER-0.1.0. -->

This section gathers the measured limits of version 0.1.1: what the
twin carries reliably, where it is weaker, what to check before a
result is trusted, the privacy limits, the technical limits, and the
planned work that addresses each. Every figure is a count or a model
result, measured on public health tables or on the project's invented
tables, and each names the release it was measured on (releases 40f to
40m4 led to version 0.1.0, whose program is release 40m4's; what version
0.1.1 repaired is said in its notes, and here where a figure changed).

### How the public tables were measured

<!-- PUBDATA-3 section 7; PUBDATA-4 section 5; STATDIAG-1 sections 2.11 and 3 (the judging rules). -->

Public health tables of several kinds -- national surveys, a randomised
trial, intensive-care and surgical laboratory tables, an hourly
intensive-care table, medication orders, an adverse-event registry,
claims, and the tables of a public perioperative record -- were each
made into a twin by a person answering every question from the table's
own documentation. One analysis script a table was written on the twin
as a researcher would write it (descriptive figures, group comparisons,
regressions, mixed and survival models), fixed before it touched the
real table, and then run unchanged on the real table, on the twin, and
on two random halves of the real table split by person.

An estimate reaches **the same conclusion** when a test or a model term
is significant at the 5 per cent level in the same direction on both
sides, or short of that level on both; a descriptive figure, such as a
mean or a share, counts as the same within 5 per cent of the real value
or within its sampling noise. The two halves, judged against each other
by the same rule, are the yardstick. Each half holds half the rows, so a
perfect twin would agree with the real table somewhat more often than
the halves agree with each other.

### What the twin carries reliably

<!-- STATDIAG-1 section 1 (examination survey on 40f; trial and interview survey on 40i); PUBDATA-3 sections 1, 2, 6.1 and 6.6; PUBDATA-5, 10:21 (interview survey on 40l). -->

**Tables of one row a person.** On two national surveys and a
randomised trial, the twin reached the real table's conclusion on 82 to
84 per cent of the estimates, and on 93 per cent for the interview
survey with release 40l; the two halves of each real table reached each
other's on 91 to 97 per cent.

| Public table | Twin: same conclusion | Halves: same conclusion |
| --- | --- | --- |
| A national examination survey (NHANES 2013-2018), release 40f | 49 of 60 | 52 of 57 |
| A trial of 20,207 injured patients (CRASH-2), release 40i | 50 of 60 | 57 of 59 |
| A national interview survey of 29,522 adults (NHIS 2023), release 40i | 38 of 45 | 42 of 44 |
| The same interview survey, release 40l | 42 of 45 | 42 of 44 |
| The same interview survey, release 40m | 42 of 45 | 42 of 44 |

The halves leave out figures that grow with the number of rows, such as
a count or a maximum, so their totals are smaller.

On the trial and the interview survey, effects kept their direction,
and on the trial they came out smaller: the odds of death rose by 2.3
per cent a year of age on the real table and by 1.3 per cent on the
twin (odds ratios 1.023 and 1.013), and an effect's size fell within 25
per cent of the real one on 40 of 52 estimates, against 52 of 52 for
the halves; on the interview survey with release 40l, on 31 of 35.

**Code that runs unchanged.** On every public table tried, the
analysis code written on the twin ran unchanged on the real table: 63
of 63 analyses on the six tables of the second round (release 40i) and
89 of 89 on the ten tables of the perioperative record (release 40j).
Where an analysis stopped, it stopped on the twin, where the twin had
made up a column the analysis needed (4 of the 89).

<!-- PUBDATA-3 section 1 and "What held"; PUBDATA-4, FOR THE OWNER item 2. -->

**Each column on its own.** Single-column figures of the columns the
twin keeps -- averages, medians, group sizes, the share of blank cells
-- held on the tables of the perioperative record (release 40j).

<!-- PUBDATA-4 "What held" and section 4.10. -->

**All the tables of the first two rounds together** (twelve tables,
releases 40f and 40i): the twin reached 298 of 495 estimates (60 per
cent), the halves 386 of 446 (87 per cent). Of the 197 estimates that
differed, 91 came from columns the twin made up whole, and releases 40j
and 40k bring back about half of those (46, eleven of them measured on
rebuilt twins); 20 were noise, on which the halves differed as much;
the others come from the limits described next.

<!-- STATDIAG-1 header, ranked table, "In plain words" items 1 and 7. -->

**On the project's invented tables** (section 9), the analyses measured
-- regressions, survival and mixed models, group tests -- reached the
real table's conclusion at least as often as a second real sample of
the same size did, over 405 runs of 45 scripts and 315 runs of 35 more
advanced ones, at 20,000 rows.

### Where the twin is weaker

Where several rows belong to one patient, one stay or one operation,
or where the order of the rows carries the meaning, the twin reaches
the real table's conclusion less often than on a table of one row a
person. Release 40l ties several of these to the patient; what remains
is measured below.

**Laboratory results and vital signs, many rows a patient.** Release
40l draws each patient's values knowing how many rows the patient
holds, ties each test's level to the patient's outcome, unit and other
tests, and runs a test's course over the table's own time column.
Three twins of each table reached, with release 40l (release 40k, then
the halves, in brackets):

- intensive-care laboratory results (a public demonstration table:
  131,408 results of 2,408 stays): 20 to 23 of 32 estimates (15 to 16;
  halves 19 of 25);
- intensive-care measurements, one a row (PhysioNet Challenge 2012:
  130,345 rows of 1,100 stays): 17 to 20 of 25 (13 to 14; halves 16 of
  21);
- surgical laboratory results (VitalDB: 111,016 results of 5,222
  patients): 15 to 19 of 26 (11 to 13; halves 15 of 26), and with
  release 40m 15, 15 and 19 of 26 at the same three seeds, the same
  count of verdicts of each kind as release 40l's twins;
- office visits of a national expenditure survey (MEPS, a subset of
  24,617 visits of 2,612 persons): 17 to 23 of 34 (17 to 20).

<!-- FIXE-1, FOR THE OWNER and its tables; LAND40L-1 item 4; the halves: STATDIAG-1 section 1 (round-1 tables, the same frozen analyses). -->

What these tables still lose, with release 40l:

- **A difference only the twin shows.** The lowest Glasgow coma score
  of the first day, died minus survived, came out -3.0 to -3.7 points
  and significant on every twin, against -0.68 on the real table
  (p 0.09).
- **Two tests of one blood draw.** Urea nitrogen with creatinine:
  correlation 0.10 to 0.21 on the twins, 0.69 on the real table.
- **A stay's extreme values and death.** Log-odds of death per standard
  deviation of the stay's highest potassium 0.02 to 0.08 against 0.40
  real; highest white cell count 0.04 to 0.06 against 0.59; highest
  lactate 0.35 to 0.43 against 0.76.
- **Which tests a patient has.** 1,128 to 1,136 stays with a lactate on
  the twins against 839 real: on the real table lactate is measured on
  the sicker stays.
- **Change across an operation.** Mean haemoglobin drop 1.28 to 1.35
  against 1.71; acute kidney injury 16 to 17 per cent against 7.
- **A link drawn too strong.** Visits of persons with diabetes 13.0 to
  14.0 a person against 12.6 real.

<!-- FIXE-1, "What carries" items 1 to 7; PUBDATA-5, 07:20 (p 0.09). -->

**A stay, a visit or an operation inside the patient.** Where a column
numbers a stay, a visit or an operation of the patient and you answer
so -- `stay` after its name at the list of ID numbers, `record` in the
questions file (section 5; release 40m) -- the twin keeps each stay's
rows together inside its patient, the stay's own facts once a stay. A
patient's own facts (gender, age, who died) are one thing on all that
patient's stays, and go with the number of stays only as they do in your
table; and two columns of record numbers that are the same on the rows
of one label (the subscriber is the patient where the relationship is
`Self`) are the same on those rows of the twin too, with made-up numbers
(both since version 0.1.1). On a public intensive-care orders table (75,604 orders of 1,857 stays), a
stay's admission weight is one value on every twin stay (release 40l:
94 stays in 100), the number of orders a stay follows the stay's
severity score (correlation 0.28 on the twin, 0.30 on the real table,
-0.06 on release 40l), and 28 of 47 estimates reach the real
conclusion, as on release 40l, with three lost and three gained (sizes
close 20 of 31 against 17). A stay's medicines still repeat less than
in the real stays (an order naming a medicine an earlier order of the
stay named: 0.44 against 0.62). A stay nobody answers as one keeps
release 40l's twin: on the tables of a public perioperative record
(release 40l), the rows of one operation belong to one patient in 54 to
77 per cent of twin operations, against every real operation, and every
twin operation of the medicine table holds 28 or 29 records (1,820
operations 29, 577 operations 28), where real operations hold a median
of 24 and up to 137. What happens within one
operation then changes: one vasopressor appears in 83 per cent of twin
operations against 47 per cent real, and two anti-nausea medicines
given together have a log-odds ratio of 3.36 on the real table and 0.04
on the twin. The medicine table reached 27 of 55 estimates (halves 46
of 52), and 25 with release 40m, whose twin runs the one analysis that
had stopped on release 40l's.

<!-- FIXH-1, sections 1 and 3, and carried item 2; PUBDATA-5, 07:04 to 11:34 (the operation as a unit; the medicine table); PUBDATA-4 G2 (the real sizes). -->

**The order of events.** An event log whose meaning lies in the order
of its rows loses that order: on the anaesthesia event log of the same
record (release 40l), induction came before intubation in 53 per cent
of twin operations against 99.6 per cent real, and the start of
anaesthesia before its stop in 51 per cent against 100; the intervals
collapsed (start to induction: a median of 1 minute against 10). The
table reached 8 of 40 estimates (halves 35 of 37).

<!-- PUBDATA-5, 09:27. -->

**The dates of one episode.** Release 40l keeps the order and spacing
of a row's dates in every spelling synthtwin reads: on the record's
operations table, patients leaving the operating room before entering
it fell from 50 per cent of twin rows (release 40j) to 0, and the
estimates reaching the real conclusion rose from 34 to 56 of 69 (halves
66 of 67). Release 40m keeps the times of one record together: on the
same table, a patient entering the operating room before the admission
time of the same day fell from 29.13 per cent of twin rows (release
40l) to 0.01 (real 0.02), going home before leaving the room from 11.07
to 0.05 per cent (real 0.15), a stored length of stay agreeing with its
admission and discharge dates rose from 85.3 to 98.95 per cent of rows
(every real row; none written with a fraction now, 3,728 on release
40l), and anaesthesias longer than a day fell from 503 to 57 (real 4).
The same table, one row an operation, is now modelled by the patient
layer and reached 58 of 69 estimates (release 40l 56). What remains:
where the twin's operation spans more days than its stay allows (about
1.9 per cent of rows) the row keeps its dates; an anaesthesia whose two
room times are blank starts off its surgery day on 19.6 per cent of
such twin rows (0.6 real); the median gap between one patient's
operations is 5 days (12 real); and a patient's age keeps its order
across the patient's operations for 44 per cent of twin patients,
against every real patient (release 40l).

<!-- PUBDATA-5, 06:55; FIXF-1, the measured table and CARRIED items 4 and 10; FIXI-1, MEASURED and CARRIED items 1 and 2; FIXJ-1, section 3. -->

**A code and the name beside it.** On the record's past-history and
visit-diagnosis tables (release 40l), the diagnosis names made up whole
on release 40j are kept, and the estimates reaching the real conclusion
rose from 7 to 16 of 31 and from 7 to 16 of 36 (halves 25 of 29 and 28
of 34); a code stands beside its own name on 9.5 and 12 per cent of
twin rows, against every real row. With release 40m the past-history
table reached 18 of 31 and the visit-diagnosis table 15 of 36 (on the
public-data kit's careful answers): release 40l's twin of the visits
held half the real rows of diabetes (258 of 488) on too few rows a
patient, and the two errors cancelled to the real share of diabetic
patients; release 40m holds the real rows (561) but repeats them inside
a patient less than the real patients do (1.5 rows a diabetic patient
against 2.27), so 5.8 per cent of its patients read as diabetic against
3.4 real. A long-standing condition repeats inside a patient more than a
column's average name does; keeping each name's own patients is planned
work. Version 0.1.1 keeps a code beside its own name in a long table with
a column that says what each row is about, such as the test or the
specimen. In tables without one the two can still part, as in version
0.1.0: 9 of 100 rows kept their pair in one public table of past
diagnoses, and 24 of 100 in one of reported medicines. Until then, correct
the names that are typed under a wrong code, or leave the name column out
and put the names back by the code from your hospital's own list.

<!-- PUBDATA-5, 10:55 and 11:34; FIXJ-1, section 4 (the visits verdict, accepted by the owner on 2026-12-15). -->

**Repeated readings of one patient.** How alike one patient's repeated
values are is kept in part (section 9). On an hourly intensive-care
table (PhysioNet Challenge 2019: 58,327 hours of 1,500 patients;
release 40i), heart rate's share of variance between patients was 0.70
on the real table and 0.24 on the twin, its hour-to-hour correlation
0.66 and 0.09, and three effects reversed, among them the fall of heart
rate over the first 48 hours (3 beats per 10 hours on the real table, a
rise on the twin); the twin reached 16 of 35 estimates (halves 28 of
33). Since release 40k each patient keeps one age on every hour and
hours in an unbroken run (1,500 of 1,500 patients, from 0 and 2); the
table's estimates await a new measurement. On the laboratory tables of
release 40l, a test's share of variance between stays remains close to the
real one (creatinine 0.79 to 0.84 against 0.85). Two measurements that
stand in columns of their own go together, since version 0.1.1, as they do
in your table, between patients and inside a patient; where a column of
words also changes from visit to visit, such as the clinic, only in part:
on an invented table the link of ejection fraction and BNP inside a
patient was -.57 in the twin for -.39. Of two measurements of different
days the twin keeps the link between patients alone: how they follow each
other inside one patient (a BNP that rises after the ejection fraction has
fallen) is not in the twin.

<!-- STATDIAG-1 section 2.10; PUBDATA-3 section 6.4; FIXB-1, MEASURED (the hourly table); FIXE-1, carried item 10. -->

**Columns computed from other columns.** A total, a score or a
category stored beside its parts can be drawn apart from them: payment
sources added up to the visit total on 0.2 per cent of twin rows
against every real row (office visits, release 40f); a coma-scale
total equalled its three parts on 66.2 per cent of twin rows against
91.6 (the trial, release 40i); a body mass index category agreed with
weight and stature on 85.5 per cent against 99.8 (the interview survey,
release 40l). A total equal on every row to the sum of whole-number
items written beside it, such as a questionnaire's, is kept (release
40e).

<!-- STATDIAG-1 section 2.10 (rules); PUBDATA-5, 10:21; TECHNICAL.md, "What the twin carries". -->

**A survey's design.** The interview survey's strata and primary
sampling units are drawn as separate columns: 4,310 combinations of the
two on the twin against 662 real (release 40l), so an analysis that
uses the survey design meets a different design on the twin.

<!-- PUBDATA-5, 10:21; PUBDATA-3 section 6.6. -->

**Wide tables.** Each column is modelled on at most 24 of the columns
before it. On the interview survey (release 40i), 29 of its 112
modelled columns reached that limit, and the diabetes column's places
went to other columns: women's lower adjusted odds of diabetes
(log-odds -0.20 on the real table, p < 0.001) came out at -0.06 on the
twin (p 0.15). On release 40l that estimate holds and another is lost:
women's lower odds of hypertension, log-odds -0.25 real against +0.04
on the twin. A relation that bends can come out straighter than it is:
body mass index across childhood and adult ages gave an adult obesity
share of 38.2 per cent on the twin against 40.0 real (the examination
survey, release 40f).

<!-- STATDIAG-1 section 2.4; FIXH-1 section 2 and carried item 4; PUBDATA-5, 10:21. STATDIAG-1 gives -0.20 for the analysis's estimate in section 2.4 and in its plain words (item 5), and -0.267 for the coefficient in its appendix (item 191): the page uses the analysis's -0.20. -->

**Models that broke down, and impossible values** (releases 40f and
40i; awaiting a new measurement). On the examination survey, the nine
items of a depression questionnaire with a skip pattern lost about half
of their agreement with each other (median Cramer's V 0.237 real, 0.132
twin), the share scoring 10 or more fell from 7.8 to 3.6 per cent, and
an age gradient appeared on the twin alone; 522 twin persons carried a
glycated haemoglobin of 0.0, where the real minimum is 3.5. On the
hourly table, a sepsis label that stays on once set switched off again
in 87.6 per cent of labelled twin patients (0 per cent real).

<!-- STATDIAG-1 sections 2.9 and 2.10, appendix item 2. -->

**Five faults of version 0.1.0 that wait for the next version.** The
numbers are those of the list on that version's release page.

- **More than 30 different names in a column (21),** such as the names
  of operations. The 30 commonest names keep their links to the other
  columns; the rarer ones lose them. On a public table of operations,
  the link between the rarer names and intensive care after the
  operation was .39 on the real table and .00 on the twin. Until then,
  add a second column that puts the names into 30 kinds or fewer, and
  use it in the analysis.
- **Changes over the calendar (22).** Where a treatment, a result or an
  outcome changes over the years or with the season, the twin does not
  show it against the date. Until then, add the period, the season or
  the year as a column of its own, and use that column.
- **Names that fewer than 11 patients share (23)** are masked or
  replaced. Where the side, the day or a number is written inside the
  name, this can be most of the names. Until then, write the side, the
  day and the number in columns of their own.
- **Ages in years (26, in part).** Version 0.1.1 keeps each number of a
  column of few different numbers on close to as many rows as the table
  has: a column within five rows in a hundred of it is left as it is, and
  one patient's cells stay together. Ages
  do not have this yet: a common age can stand on the wrong rows.
- **Numbers written with a comma (27),** as in `82,4` or `$12,345.60`,
  lose their links to the other columns. Until then, write numbers with
  a point, and without commas for the thousands.

<!-- The list of faults on the release page of version 0.1.0, 2026-12-24 to 2026-12-26. -->

### Before a result is trusted

1. **The result comes from the real table.** The code developed on the
   twin is meant to run unchanged on the real table inside the
   protected area, and that run gives every number reported; numbers
   computed on the twin serve to write and test the code.
2. **The conclusion can change between the twin and the real table.** A
   significant effect can be lost, reversed or gained on the twin. On
   the operations table (release 40l), death rose with age on the real
   table (log-odds +0.064 a decade, p 0.005) and fell on the twin
   (-0.056); on the trial (release 40i), penetrating injury showed an
   effect on death on the twin alone (p 0.027).
3. **Effect sizes shift** where the conclusion holds (the trial's odds
   ratio per year of age, 1.023 real and 1.013 twin). A threshold, a
   reference group or a cut chosen by looking at the twin is checked
   again on the real table.
4. **The made-up columns are named** in the run's last block and in the
   twin's report (identifiers, rare labels, held columns). An analysis
   that needs such a column can stop on the twin and run on the real
   table: on intensive-care medication orders (release 40i), a model of
   death on one vasopressor stopped on the twin ("Singular matrix"),
   where the made-up medicine names put that vasopressor in 0 per cent
   of stays.
5. **Code that holds on both tables** sorts by time before any step
   that assumes order, derives a total, a score or a category from its
   parts, sets filler codes such as 9999999 aside by value, and handles
   an empty group or an absent level. The two analysis files of the
   perioperative record that needed a change during development on the
   twin needed changes of exactly this kind (values of a million or
   more set aside; a group holding only blanks).
6. **A step that rests on a structure the twin carries in part** is
   checked step by step on the real table -- the same groups, the same
   rows kept, the same model fitted: the day of the month; a stay or an
   operation inside the patient; the order of events; how alike a
   patient's repeated readings are; a column computed from others; a
   rare label or code; an age above 89; a survey's design; a column the
   report names as made up.
7. **What this section measures** is whether the twin reaches the same
   conclusion. The coverage of confidence intervals, false-positive
   rates and bias on the twin are planned measurements (version 0.1.1).

<!-- STATDIAG-1 section 2.4; PUBDATA-3 sections 6.1 and 6.2; PUBDATA-4 section 5 (development-round changes); PUBDATA-5, 06:55; ROADMAP-AFTER-0.1.0 (0.1.1). -->

### Privacy limits

**Safe Harbor-informed, applied to the twin.** synthtwin makes up the
identifiers the Safe Harbor rule lists (45 CFR 164.514(b)(2)) wherever
it reads a column as one of them or the person making the twin names it
so, writes every age above 89 as 90, writes the year of birth of every
person aged 90 or more as 1937, and keeps each drawn date's real month,
weekday and time of day, with the day of the month made up. The Safe
Harbor rule removes every element of a date except the year, so the
twin keeps more of each date than that rule allows: it is Safe
Harbor-informed, and whether it may leave, and to whom, is the
institution's decision. These rules bind the twin, which with its
report is what may leave; the description and the other files stay on
the protected computer (section 6). An optional setting that keeps only
each date's year, off by default, is planned.

<!-- MANUAL section 1 ("Safe Harbor-informed"); ROADMAP-AFTER-0.1.0 (verdict; decision D-L3). -->

**The day of the month, made up by decision.** An analysis by calendar
day therefore differs between the twin and the real table. On a public
table of COVID-19 case reports (release 40f), cases over 1 to 5 March
numbered 5,098 on the real table and 59,940 on the twin, daily growth
was 0.186 against 0.002, and the fatality rising week by week was lost;
on the trial (release 40i), death on the day of randomisation: 35 per
cent on the real table, 44 per cent on the twin.

<!-- STATDIAG-1 section 2.1; PUBDATA-3 section 6.1; FIXD-1, the owner's ruling (3); FIXF-1, HIPAA CONSEQUENCE. -->

**Values few patients hold.** A label, code or free-text value is
named in the description only where 11 patients or more hold it (11
rows or more, where rows are counted in place of patients). A value is
counted by its content: the same words in another letter case, or with
a space at an end, are one value, and the description lists each way a
common value is written. So the twin may write a spelling of a value 11
patients or more hold that fewer than 11 patients wrote that way: on
the public perioperative record (release 40l), two medicine names in
another letter case (30 cells), four code descriptions in another
letter case (55) and two device descriptions with spaces at the end
(692), each a value 11 patients or more hold. With release 40l a
released column's rare names are written in the twin as made-up
stand-ins, so code that selects such a value by its name selects an
empty set on the twin (2,228 stand-in cells over two test columns). A
value built wholly of parts many patients write -- a duration of common
hours and minutes, two common codes in one cell -- may be written, as
any combination of common values may (accepted by the owner on
2026-12-15). A code that is not an identifier -- a procedure, drug or
diagnosis code -- written in the twin where fewer than 11 patients hold
it is not a limit at all, by the owner's ruling of 2026-12-18
(section 6).

A column of numbers whose values few patients hold are joined into
bands in the description (release 40j) no longer has a joined value
written as it stands in a twin drawn from the private model (release
40m): each such cell is written as its band's own value, as the summary
writes the band, or, in a column of numbers written without a unit
where the twin already holds that value, as the value of another band
of the same sign and number of figures that the twin does not hold,
matched in the order of the values and taken only between the two
values of the twin's untouched cells that the replaced value stood
between, so the column keeps, wherever such band values are free, the
count of different values its summary publishes (release 40m's
correction of 2026-12-16: on a test table of 20,000 rows, a weight's
155 different values had fallen to 125; beside a unit each value keeps
its own band's value). Where no band value is free beside a value, the
twin holds fewer different values than the summary publishes, and the
twin's report says so: the same weight holds 145 of its 155 (release
40m3), because the correction's first form, which took band values
wherever they were free, had moved a visit table's severity from the
middle of its values to its lower tail -- its mean 3.6 lower, its
spread 1.8 wider. On VitalDB's perioperative laboratory table (111,016
rows), release 40l's twin wrote such values on 154,155 cells of eight
columns -- the operation's start on 71,644, weight on 40,298, the
operation's end on 19,002, stature on 13,006, the body-mass index on
5,007, age on 4,269 -- and release 40m's on none, with the same
conclusion on each of 26 estimates at three seeds; drawing that twin
took 105 seconds of processor time against 88 with the rule off and 89
to 91 on release 40l, nine tenths of the difference measuring the
rewritten columns again for the twin's report. A value is joined only
where the summary joins it: fewer than 11 patients hold it, and it is a
patient's own fact or stands on 11 rows or more; a value on fewer rows
that is no fact of the patient stands, in the summary's figures and in
the twin, as any such number does. On the perioperative record a
discharge code written in figures, read as a count and banded, had kept
the three codes its bands join on 35 twin cells (release 40l; its seven
other codes 1 to 10 patients hold stand on fewer than 11 rows each) and
none on release 40m's (the same conclusion on 58 of 69 estimates with
the rule on and off); that twin draws the code inside the summary's
published ranges, where release 40l's twin had dealt the real codes, so
on releases 40m to 40m3 two values it drew there were codes fewer than
11 patients hold that the summary lets stand, on 1,638 cells, and 1,670
cells held codes the real column does not hold. Since release 40m4 a column of few
whole numbers (at most 100 different) with an empty stretch among
values 11 or more rows share -- the shape of a list of codes -- is
written, in a twin drawn from the private model, only with values 11 or
more patients hold (rows, where no column says who the patient is): the
private model keeps those values and how many rows hold each, and every
other number the twin would write in that column takes the nearest of
them it holds on fewer rows than your table's share asks. On the
surgeries' discharge code read as a count that leaves no code fewer than
11 patients hold and none the real column does not hold, with the same conclusion on
58 of 69 estimates; the column's count of different values then falls
short of the one the summary publishes (which counts its rare values),
and `synthtwin validate` says so. A column whose summary lists its own
numbers after your `no` is written as that list, and a twin built from
the description alone draws such a column inside its published ranges
and can meet a joined value by chance. A count the description does not
band, such as a length of stay, keeps its own values, a value fewer
than 11 patients hold among them: a number is no label (the owner's
ruling of 2026-11-15); the rule above reads only the code list's shape,
so such a count is not moved. A column of codes written in figures is
listed at the question about number columns (section 5), where
answering `code` reads it as a coding system, whose rare values then
come under the rule for codes; since release 40m4 a column of that shape
that the ages question asked about first is listed there too, its
numbers from 90 up read as 90 so that being listed says nothing of
them.

<!-- LAND40L-1 item 3, decisions 1 and 2, and K-HZ-23; PUBDATA-5, 06:55 to 10:40; LAND40M-1 (each value counted by its content; the bands zone, plan P4-D611); MANUAL section 5, questions 5 and 6. -->

**Ages.** Every age from 90 up is written as 90, meaning 90 or older. A
count whose numbers look like a population's ages is capped the same
way until its age question is answered `no`: on a public table of
101,766 hospital stays, the 427 values from 91 to 132 laboratory tests
a stay were written as 90 until so answered. Special codes inside an
age column are read as ages: on the interview survey, whose own top
code is 85, the codes 97 to 99 (refused, not ascertained, do not know;
65 adults) were written as ages 86 to 90 (release 40l).

<!-- FIXA-1 section 1; CHANGELOG, release 40k; PUBDATA-5, 10:21. -->

**Billing codes.** A column of billing codes whose rare codes are
five-figure numbers is held whole, because every made-up number that
could stand in for those rare codes would hold a run of four figures or
more that a rare real code could hold. On the perioperative record's
billing table (release 40l) every code of the twin is made up: the 688
codes that 11 patients or more hold go with the rare ones, and a code
stands beside its own description on 0 per cent of twin rows, against
every real row. The owner decided on 2026-12-15 that the column stays
held whole. The same codes are no longer read as dates (below).

<!-- FIXF-1, CARRIED item 1; LAND40L-1, decision 3, ruled 2026-12-15; PUBDATA-5, 10:40. -->

**The rows of the twin.** Each patient's number of rows follows the
real table's counts exactly, so a patient with an unusual number of
rows has a twin patient with as many (905 laboratory results on one
public surgical table). On every public table of the second and third
rounds, 0 rows of the twin equalled a row of the real table, and on the
perioperative record 0 real patient or case numbers reached the twin;
the five checks of section 6 measure this on every twin before it
leaves.

<!-- FIXE-1, HIPAA first; PUBDATA-3, "What held"; PUBDATA-4 G4, "Held"; PUBDATA-5, the HIPAA lines of each table. -->

### Technical limits

**Time to describe a table.** Describing a table builds the inside
record, and that step grows with the rows, the columns and the number
of rows a patient holds. Release 40l, which ties long tables to their
patients, takes longer on tables of visits: 74 per cent more computer
time on the office-visit subset (3,554 against 2,047 seconds) and 11
per cent more on the surgical laboratory table (246 against 221
seconds), the twin itself as fast. Release 40m's rules cost little
where measured: a stay answered as one, 3.8 per cent more computer time
and 0.20 GB more memory on the intensive-care orders table; the steps
that keep what the relations draw, 1.3 per cent more of the twin's
work on the operations table; the times of one record, no cost seen at
65,728 rows. By a straight-line projection, a table of 2,000,000 rows
and 49 columns would spend about 8 hours of computer time on the
relations fit alone (about 4.5 on release 40k); the whole journey on
2,000,000 rows, about 13 hours on release 40's code, awaits its repeat
on this release. Whole runs on public tables: 45
minutes for the operations table (65,728 rows, 23 columns; release
40l), 4 hours 11 minutes for the interview survey (29,522 rows, 123
columns; release 40l), 5 hours 33 minutes for a wide operations table
(65,728 rows, 76 columns; release 40j).

<!-- FIXE-1, the time table and carried item 11; LAND40L-1, time and memory, and "What was NOT re-run"; FIXH-1, section 5; FIXJ-1, section 3; FIXI-1, MEASURED; PUBDATA-5, 06:55 and 10:21; PUBDATA-4 G10. -->

**Questions after the files are written.** At a keyboard, a question
raised only by the round's own answers is put after the files are
written, and its answer rebuilds the inside record: the interview
survey put 13 more questions after 3 hours 31 minutes of building
(release 40l), and the wide operations table spent 2 hours 34 minutes
rebuilding after two such questions (release 40j). A run whose answers
all stand in the questions file works out its questions before it
writes anything, so the table is built once.

<!-- LAND40L-1, carried (FIXD1); CHANGELOG, release 40l Limits; PUBDATA-5, 10:21; PUBDATA-4 G8 and G10; FIXD-1, design (b). -->

**Memory.** The table is held in memory while it is described, so the
memory a run needs grows with the table; the owner ruled on 2026-12-15
that it may (the time stays in proportion to the rows, and no new
statistic is cut to save memory). One older rule still does: the chain
of tables of counts between columns draws fewer columns where its
projected memory passes 8 GB (`chain.PROCESS_BYTES_AT_MOST`), a rule
the ruling asks to be taken up. On release 40i, a discharge table of
282,569 rows by 33 columns reached 7,984 MB at column 16 of 31 of the
inside record and was stopped by the 8 GB bound the trial set on one
run. Release 40k builds a label of many levels one level at a time: on
a 100,000-row stand-in of that table's shape the inside record finished
at 2,204 MB, where release 40j stopped at 4,000 MB; the discharge table
itself awaits a new run. A table that does not fit the computer's
memory cannot be twinned yet (section 9).

<!-- PUBDATA-3 section 1 and Q6; FIXB-1, SUMMARY item 5; CHANGELOG, release 40k; the owner's ruling of 2026-12-15. -->

**Filler codes.** A "not reported" code outside synthtwin's short list
of fillers, such as 9999999, is read by the description as a number of
its column. Since release 40m a twin drawn from the private model
writes such a filler made of nines as your table writes it, on its real
count where 11 rows or more hold it, and keeps it out of the column's
other numbers: on the perioperative laboratory table the six tests that
hold one on 11 rows or more wrote 637 fillers, each test's count exact
(real 637), where release 40l wrote 619 and, in the tests the twin
draws, 78 other numbers of a million or more (now none). In a column
the description caps at an age's 90, a filler past the cap is written as
90, as the description reads it. What remains:
a test whose every result is the filler is held as record numbers and
its values made up (505 numbers in the millions); a filler in a number
written once a patient is not written as such; and a twin built from
the description alone reads the filler as a number. Naming the filler
on the command line, `--missing-value 9999999`, reads it as an empty
value rather than a number, and is needed only there.

<!-- PUBDATA-5, 07:04; FIXG-1, carried item 1; FIXI-1, the laboratory results and CARRIED item 3. -->

**Free text.** Free text keeps its layouts and the words that at least 11
people write; the other words are written as made-up stand-ins. The
numbers of a note are worked out from several patients at once, so that no
made-up note is one patient's own; in short notes their averages, their
spreads and the links between them stay. What a number in a note says of
the other columns is lost: an operation's length typed in the remark, with
the risk score in its own column, had a link of .32 in the table and none
in the twin. Section 2 says how to prepare notes. What still comes out
wrong in them, nearly all of it in version 0.1.0 as well:

- A range with a dash (`HR 70-88`) can come out upside down, a level of
  the spine (`L4-5`) as a disc that does not exist, and `3rd` with a false
  ending. An amount alone with its unit in a short label
  (`urine output 1800 ml`), and three results with nothing but spaces
  between them (`BNP 1250 890 640`), come out far from the real ones.
- Of notes on one fixed form about 3 in 100 are put together out of two,
  with numbers that cannot be. Of two sizes typed in either order
  (`12 x 8 mm`) the larger one stands first a little less often (63 of 100
  for 70), and two small signs in one note, such as saturation and
  breathing rate, spread a little wider than yours.
- Do not count in the twin how often notes say a thing. Where half of the
  notes hold a number, three in four made-up ones do; a short note that
  many patients share can come out as another one; and a note does not
  follow a column that says when it was written, before or after a
  treatment, nor the visit it belongs to.

On the trial (release 40i), the free-text "other" causes of death came out
as `group-1` to `group-197`, and the share mentioning sepsis or pneumonia
fell from 19.9 per cent to 0. A search of the twin's text for a clinical
term finds the common words only.

<!-- PUBDATA-3 Q4 and section 6.1; STATDIAG-1 section 2.10; FIXB-1, CARRIED (item 5); MANUAL section 10. -->

**Codes read as dates.** Codes written like dates or day counts were
read as dates: laboratory codes written as figures, a dash and a check
figure (7,209 of 93,836 values on the perioperative laboratory table,
release 40l) and five-figure billing codes (3,703 cells). Since release
40m a shape of codes read as dates only by chance, and five-figure codes
that recur past the range day counts take, are no longer held as dates
nor put on the question about numbers that may be dates; a shape is
read as codes only where its cells that are no dates look like a coding
system -- placeholders such as `0000-00-00` set aside, many different
values, none on half the cells -- so a column of real dates beside
placeholders stays held as dates; a few dose
values (206 of 54,716, release 40j) are still read so. That question
lists such a column, and typing its name there keeps its values as
written. A record number holding a few values that read as dates comes
up on the same question, where its first answer leaves those values
blank in the twin, and code that groups rows by that number then meets
blank cells: on one table 2 of 30,601 values, and three of five
analyses stopped on that twin (release 40l). Naming the column as an
ID number with `--identifier` on the first command keeps it off that
question.

<!-- PUBDATA-4 G9; PUBDATA-5, 07:04, 11:03 and 11:37; FIXG-1, carried item 3; FIXI-1, the codes. -->

**Wide tables.** On a terminal line of 1,024 characters, the screen
asking which number columns are measurements and which are codes held
65 of the interview survey's 110 names (3,178 characters needed;
release 40i), and the same line length bounded the answers on release
40l; answering those columns in the questions file avoids the bound.
Each column is modelled on at most 24 earlier columns (above). Tables
of 1,000 columns or more await measurement.

<!-- PUBDATA-3 Q9 and section 6.6; PUBDATA-5, 06:16; ROADMAP-AFTER-0.1.0 (WIDE-4). -->

**One table at a time.** Tables are twinned one at a time: two twins of
one study join by the patient column when made with `--linked-to`, and
what each patient's rows hold is drawn table by table.

### Other limits to know

- Groups of rows other than the patient (per site, per ward) are not
  modelled beyond what the relations carry; where no column names the
  patient, rows are built on their own.
- The list of ID numbers reads a column's name by its words, never by
  its values: a short list of codes named for a ward or a source
  (`ward_id`, `source_id`) is read as codes, at its [1], even where it
  holds a city's wards or equipment numbers -- the screen says what each
  name is taken to mean; type the name and `hide` where it holds
  anything else. A name with a word the lists do not know (a few common
  words of surgery and intensive care, their short forms among them)
  keeps its question.
- In the patient's number, in other record numbers and in remarks, a word
  declared with `--missing-value`, such as -99, comes out as an empty
  cell: code that looks for -99 finds none there on the twin. In a column
  of measurements or of labels it comes out as -99, on as many rows,
  where 11 patients or more have it.
- In a table of more than 20,000 rows a column of words is learned from
  part of its rows. What stands on few of them can be missed: days typed
  among labels at one visit of ten are not seen as dates. Answer the
  question about such a column.
- Two numbers of the patient in one table are drawn apart: where each of
  your patients has one of the two, some rows of the twin have both and
  some have neither. Group the twin's rows by the first number: the
  second does not follow the patient there.
- The year written for an age of 90 or more is 1937 for every table
  (this release's reference year, 2027): in a table counted earlier,
  patients aged 87 to 89 then are written in that year too, and on the
  twin everyone of 90 or more reads 86 or 87 in 2024, so an analysis of
  "90 or older" computed from a twin's births counts nobody. Use the
  age column where your table has one.
- A birth, visit or admission date the inside record writes is drawn on
  its own calendar, so a key made of the patient, a visit's day number
  and a line number can repeat on the twin where it never does in your
  table.
- A twin built from the description alone -- the description moved,
  renamed or copied to another folder, computer or account after
  `synthtwin profile` wrote it, or the inside record refused by its
  folder -- carries no relation between columns and writes hidden dates
  in years no date of your table takes; the screen says which columns.
- A SAS dataset's twin is SAS transport; Parquet and SPSS twins are
  written uncompressed, so a twin can take several times the disk space
  of a compressed source file; an SPSS file's label, its documents and
  the value labels of its text columns are not kept.
- The quality report checks only what the description publishes. It
  cannot tell a synthetic file from a real one, and it does not check
  the relations the inside record carries.
- The twin changes where your rows go; it does not change which rules
  you are under. Whether an approval or a privacy rule is satisfied is
  for the people who set it to decide, with the account of which real
  facts each file carries.

<!-- This list carries the items of the manual's earlier section 10, "Limits to know", that the parts above do not state; its free-text and one-table items are stated under Technical limits. -->

### Planned work

Each item below addresses a limit above; the version is the plan's, and
dates are set release by release.

| Limit | Planned work | Version |
| --- | --- | --- |
| Several rows of one patient, one stay or one operation: their order, the intervals between them, an operation's medicines, how alike one patient's repeated readings are | A redesign around the relations between rows -- a patient, the patient's stays, the events of a stay -- drawn as one unit | 0.1.2 |
| Notes and scores: numbers typed in full, ranges, pick lists with a colon, a small grade at several visits; a code beside its name in a table with no column that says what each row is about | Read as what they are, and kept beside the columns they go with | 0.1.2 |
| What the last check does not see: a real month or week in a note, a few facts of one patient beside a made-up label, days written as a count | Read by the last check | 0.1.2 |
| Confidence-interval coverage, false-positive rates and bias on the twin | Measured for every analysis family of the project's battery, with the ratio of standard errors and a check against unseen halves of the real table | 0.2 |
| Dense series of monitor readings: the dependence of one reading on the last, episodes under a threshold | Kept within each case | 0.1.3, with the laboratory results |
| Groups other than the patient: clinicians within sites | Each clinician's sites kept as in the real table | after 0.1.2 |
| A date column written several ways | Every spelling read as a date, each spelling's share kept | after 0.1.2 |
| The day of the week and the hour of the day beside the other columns: a longer wait in the busy hours, fewer steps at the weekend | Read as any other column of the row | after 0.1.2 |
| The Safe Harbor wording | "Safe Harbor-informed" on every page that names the rule, with the date handling stated | 0.2 |
| Columns computed from others, and rules between columns: a body mass index, a rate, a ratio of two results | The product and the ratio of two columns kept row by row; a count of each rule's breaks in the private report; rules a person can declare in the questions file | 0.2 |
| Diagnosis code slots | Slots 1 to 25 filled in order, each code once | 0.2 |
| Privacy measured by attack as well as by closeness | Membership, singling-out, linkage and attribute-inference tests, measured first, then an added check in `synthtwin check` | 0.2 |
| A document for an expert's determination | Written beside each twin: each Safe Harbor column and its handling, the date handling, the floors and the checks' verdicts, as counts | 0.2 |
| Tables too large for memory, and long runs | A low-memory mode reading the table in pieces, and a mode using several processors | 0.2 |
| How the twin compares with other generators | A benchmark on public health tables, and a study of whether scripts written on twins run unchanged on the real tables | 0.2 |
| Spans of time a person: enrolment, exposure, ventilation | Kept as spans | after 0.2 |
| Several tables of one study | A study mode keeping each person's facts and timelines across the tables | 0.3 |
| 1,000 columns or more | Measured, with the low-memory mode | 0.3 |
| Dates under the literal Safe Harbor rule | An optional setting keeping only each date's year, off by default | planned |

<!-- ROADMAP-AFTER-0.1.0: 0.1.1 = EXD-2 wording (a), INFER-1, DATES-MIX, NEST-1, SERIES-1; January = ATTACK-1 (a), BENCH-1 set-up, PORT-STUDY corpus; 0.2 = BENCH-1 runs, ATTACK-1 (b), RULES-1, SLOTS-1, EXD-2 dossier, the low-memory and many-processor modes; March = SPANS-1; 0.3 = MT-1, WIDE-4; decision D-L3 = year-only dates. What each item is: the gaps plan, sections 1.1 to 1.10 and 3. -->

The other limits measured on the public tables -- a stay or an
operation nobody answers as one, the order of events within an
episode, an operation its stay cannot hold, a filler that is a test's
every value, free text written as stand-ins, the models that broke
down, the first-day coma score, a long-standing condition's repeats
inside a patient, a code list of more than 100 different values
written in figures that another question named first, a short code
list of consecutive values whose end codes few patients hold, and the
billing-code column the owner keeps held -- are
recorded for the releases after 0.1.1, each with the work that takes
it up.

<!-- LAND40L-1, "Carried, each with its owner"; FIXE-1 to FIXJ-1, CARRIED; LAND40M-1; PUBDATA-5, the results of each table. -->
