# synthtwin: the manual

This manual is for the physician who holds the table and makes its
twin: you run synthtwin on the protected computer, answer its questions,
check the twin and hand it on. It says what to type, what each question
means, what the twin is and is not, what it can and cannot tell you, and
what to do when synthtwin refuses something. The project's front page,
`README.md`, is the long account for whoever reviews or changes
synthtwin; this page is the short one. The messages quoted here are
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
are typed the same way in the window it opens.

**One rule for the whole run: do not move, rename or copy any file
synthtwin writes until the whole run has finished -- the twin built and
checked (step 6).** A description moved, renamed or copied before the
twin is built no longer finds synthtwin's private record, so the twin
loses every relation the inside record carries -- it keeps only the
tables of counts the description publishes -- and writes birth dates
and other hidden dates in years no date of your table takes.

**What you need first.** If your protected area allows downloads from
the public Python index, synthtwin's small package (a zip named like
`synthtwin-0.1.0-public-index.zip`, a few megabytes; its libraries come
from the index as it installs); otherwise the whole synthtwin bundle for
your kind of computer (for Linux, a zip named like
`synthtwin-0.1.0-linux_x86_64.zip`, which carries every library). Either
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
   the SHA-256 published beside the zip; if it does not, bring it in
   again. (A zip downloaded from the project's automatic tests comes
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
   in the folder you unzipped (`synthtwin-0.1.0-public-index` or
   `synthtwin-0.1.0-linux_x86_64`):

   ```
   source .venv/bin/activate
   ```

   From another folder, give the full path:
   `source /full/path/to/synthtwin-0.1.0-public-index/.venv/bin/activate`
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
5. **Make the twin:**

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
patient's rows. The journey will not start until its line says it: a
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
50 about 14 hours. A shared computer's processor may be slower.
`memory-and-time.md`, beside this page, gives the memory and hours of
every size, and synthtwin itself says before a long run what it
expects.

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
tests over the table's own time column. Every date it draws, in any
spelling synthtwin reads (`3/14/21 7:05` among them), keeps the real
month, weekday and time of day and its order and spacing within the
row, with the day of the month made up.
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

**Birth dates and the other hidden dates** (release 40e, the owner's
decisions of 2026-12-05). A column of births that synthtwin keeps
hidden -- a birth date in any spelling, a two-figure year among them, a
birth year, or a birth written as a day count -- keeps, on a twin drawn
from the inside record, the real distribution of birth YEARS and
nothing finer: a year fewer than eleven patients share is pooled with
its neighbours, every year that shows an age of 90 or more is written
as one year (1937: this release's reference year, 2027, less 90), and
the month and day are made up, evenly over the year. Each patient has
one birth date, never after their own visits. Where the table has one
row a patient and an age column agrees with the birth, the twin's birth
agrees with the twin's age. Where a patient has several visits, the age
written beside each visit is drawn row by row and is not tied to the
patient's one birth: on an invented table of about ten visits a
patient, about 1 row in 100 agreed on the twin, against every row of
the real table. So take an age either from the birth date or from the
age column, and do not expect the two to agree on the twin. On
the project's invented tables of 20,000 rows, ages computed from a
twin's births had the same median as the real ages (58 against 58) and
none was below nought; before this release every one was. No birth on the twin is any
patient's own date, but a made-up date can fall by chance on another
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

## 3. Install

**On a protected Windows computer** use the ready folder: one zip,
checked by its SHA-256, unzipped, started by double-clicking
`START-HERE`. It needs no internet, no administrator and no Python.
`windows-install.md`, beside this page, walks through it step by step.

**On a Mac or Linux computer**, if your protected area allows downloads
from the public Python index, the small package and its script
(`sh scripts/install-from-public-index.sh`) are the simple way, as the
quick start says; otherwise use the offline bundle for that computer
and its install script (`sh scripts/install.sh`), as the front page's
"Installing" says. Each time you open a new terminal window, switch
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
patient_no` for the patient column, `--identifier` and `--code` for
record numbers and codes. Every line that describes the table, `--again`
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

The round opens with two lists about single columns:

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
  or [3] to keep it hidden. Once a column is named as the patient, [3]
  at another such question keeps that column hidden as a number of one
  stay, order or test of the patient's. Where no column is named as the
  patient, a column left open here whose values could not name a person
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
  name (for example `1, admission_source_id hide`). A short list read as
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
   not an age, or [1] to keep it capped.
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
   none of whose values should show) to change one.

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

**Typing a column's name changes that column's reading**; nothing else
does. A last screen, "BEFORE ANYTHING IS WRITTEN", read off your table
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
column you typed as dates not asked whether it holds ZIP codes). Values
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

**Before the twin leaves, run the five twin-versus-real checks**, with
the same table you gave `synthtwin twin`:

```
synthtwin check my-table.csv
```

They read the twin in `my-table-synthtwin` against your table, on the
protected computer: C1 copied rows; C2 rows closer to a real one than
chance allows; C3 copied patients; C4 real identifiers, ages past 90 and
rare real dates; and C5 combinations only one real row holds. C2 splits
your table in two by person three ways and averages what it reads at
the three, so its answer does not hang on how one split happened to
fall: on invented tables, new samples of the same invented population
failed it 9 times in 396 read at one split and none of 132 times read
at three. A twin with a quarter of one per cent of its rows copied exactly
from the table, which one split missed, fails it now, and so does one
with half of one per cent moved a hair from real ones; rows that sit
only a little nearer the real ones than new patients' would, or a few
copied with small changes, can pass it, as they could at one split by
luck. C2 takes about three times as long as one split did: measured
on a table of 2,000,000 rows, 3.3 minutes against 1.1, so the five
checks take about 23 minutes there where they took 20. The
screen shows counts and a verdict for each check, never a value of
either table, and the same report is written beside the twin as
`my-table-twin-checks.txt` (it stays on the protected computer). A check
marked `n/a` found nothing on this table to measure and counts as
passed. The last line is the answer:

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
- **Rare values are pooled.** A label fewer than 11 rows hold is not
  named in the summary (fewer than 11 patients, where a column names
  the patient). A twin made from the summary alone writes made-up
  labels for those rows; a twin drawn from the private model writes
  those cells again in the column's own forms, never as one of your
  table's own values fewer than 11 patients hold, so code that names a
  rare label finds nothing on the twin (the twin's report says which
  columns had such a value written as a made-up one).
- **Ages are capped.** A column read as an age holds 90 for every age
  from 90 up (for an age counted in months, weeks or days, 90 years in
  that unit), on the twin as in the description; a column of age groups
  only one of which holds those ages keeps its groups as written
  (section 5).
- **Births keep their years only.** A birth's month and day are made
  up, everyone aged 90 or more is born in 1937, and on a table of
  several visits a patient the age written beside each visit is not
  tied to the patient's birth (section 1).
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
| "The questions file ... answers a question about how the file is read ... and also names ..." | A file-wide answer and a column answer in one run. | Do it in two runs, as the message says. |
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
| "RESULT: FAIL (...). Do not let this twin leave this computer" | A check found the twin too close to the real table. | Make another twin with another seed and check it again; if the same check fails again, keep every twin inside and ask the project (section 6). |
| "RESULT: FAIL (C2) ... Another seed will not help here" | Columns whose age question is open, written with every value from 90 up as 90. | Answer `no` for columns that are not ages, as the screen says; otherwise keep every twin inside and ask the project. |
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
  beside each visit is not tied to the patient's birth (section 1). On a
  table of newborns, a birth written with a time of day on the day of a
  visit can, rarely, fall after that visit's time, and where a length of
  stay is stored, a discharge set by it can fall before the birth (on a
  test table built with every birth one day before discharge, 853 rows
  of 20,000).
- **Hidden dates on a twin built from the description alone** are
  written in years no date of your table takes (section 1, "Not a twin
  of a moved description").

*Patients, visits and groups.*

- **Who the rows are about.** Where the patient column is not named --
  not typed, and not taken by a run with nobody at the keyboard because
  its name says the patient -- every patient of the twin has the same
  few rows (the screen says so, section 5). A run with nobody at the
  keyboard takes a column by its name only where one column's name says
  the patient: where two do (a patient number and a member number), name
  the one you mean. Where the patient column's numbers are written in more
  than one width (`0123` and `123`), every patient has the same few rows
  too, as if it were not named.
- **A patient's own level.** Each patient's number of rows, their order
  and their dates are kept, but how alike one patient's repeated values
  are is kept only in part: on a public table of 101,766 hospital stays,
  the correlation between one patient's lengths of stay was 0.19 on the
  table and about 0 on the twin, and between one patient's counts of
  medicines 0.29 and 0.01. A mixed model's patient variance, an
  intraclass correlation and the effect of a patient's earlier stays on
  the next come out weaker on the twin, or even reversed.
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
  made from the summary alone writes a stand-in such as `group-12`), as
  rare labels are in every label column.
- **A laboratory value written test by test** stays on its own test's
  rows where the column naming the test and the code beside it name the
  same tests one to one; where they name them differently, values can
  move to another test's rows.
- **Lists in one cell** (`E11.9;I10`): each code keeps its share, but
  the lists are put together anew, so the count of codes a patient has
  runs slightly high (four-code cells 31.7 per cent against 25.3 on an
  invented table).
- **One value written two ways on a row** (a duration written `48:15`
  and `PT48H15M`) is drawn as two values on the twin.
- **Rare labels and codes.** A label or code fewer than 11 rows hold is
  never named in the summary; the twin writes it made up or, drawn from
  the private model, again in the column's own forms, never as one of
  your table's own values fewer than 11 patients hold.
- **Places and devices** the Safe Harbor rule names, held back as
  section 5 says, are made up: a five-figure ZIP code, a city, a
  device's number. Made-up ZIP codes keep off your real three-figure
  areas, so where your codes spread over the nation they may come out
  as numbers of six or seven figures: code that reads a ZIP code's
  first three figures runs on the twin but finds no real area there. A column of three-figure ZIP areas is made up while its Safe Harbor question is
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
  The agreement above has not been measured on tables larger than
  100,000 rows.
- **The hours said before a long run** can be about a third short on a
  wide table: they do not yet count the time of the newest relations
  fit.

*The checks of section 6.*

- **C2** can pass a twin with a few rows copied from the real table
  with small changes, as it could at one split by luck; **C3** can,
  rarely, fail a good twin through a chance date match: make another
  twin with another seed, as the screen says.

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
   alike one patient's repeated values are, or on an age at a visit
   checked against the birth date.
5. Its kind is among the analyses measured above. Where it rests on
   something not yet reliable on the twin, check on the real table that
   every step of the code still does what it did on the twin (the same
   groups, the same rows kept, the same model fitted).
6. No conclusion, positive or negative, was drawn from the twin.
7. Only the results your institution allows leave the protected area.

## 10. Limits to know

- One table at a time; tables are not joined by their contents.
- Groups of rows other than the patient (per site, per ward) are not
  modelled beyond what the relations carry; where no column names the
  patient, rows are built on their own.
- The list of ID numbers reads a column's name by its words, never by
  its values: a short list of codes named for a ward or a source
  (`ward_id`, `source_id`) is read as codes, at its [1], even where it holds a city's wards or
  equipment numbers -- the screen says what each name is taken to mean;
  type the name and `hide` where it holds anything else. A name with a
  word the lists do not know (a few common words of surgery and
  intensive care, their short forms among them) keeps its question.
- Free text and structured notes are made up in the layouts at least 11
  different people write: only words that many people write reach the
  twin, and every number in them is drawn anew.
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
