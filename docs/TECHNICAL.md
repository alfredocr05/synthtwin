# synthtwin: technical description

For IT staff, statisticians and reviewers; the plain page on what
synthtwin is and how to start is the [README](../README.md). File names
on this page start from the project's main folder.

> **Status: early (Phase 4 reopened 2026-09-12; Phase 5 waits on it).** **Version 0.1.1 (2027-01-04):** its files are on the release page of the tag `v0.1.1`, <https://github.com/alfredocr05/synthtwin/releases/tag/v0.1.1>, each with its SHA-256, and its notes stand first in `CHANGELOG.md`. synthtwin is **not on PyPI**. What
> exists today is the whole workflow -- the profiler, which reads a CSV
> table on your computer and describes it; the generator, which builds
> the synthetic twin from that description and nothing else; and the
> validator, which measures a written file against the description and
> writes the quality report -- plus the security baseline the whole
> project rests on. Every capability on this page is tagged **[built]**
> or **[planned]** so there is no ambiguity about which is which.
>
> **The one thing to know before you use a twin:** its columns relate
> to each other the way yours do only where it was drawn from the inside
> record, on the computer that holds your table, and even then
> approximately -- see "What the twin carries, and what it does not"
> below, which is the section to read before any other.

> **This repository has been public since 2026-08-12**, the visibility
> flip the owner decided in the Phase 3 plan. There is no private core:
> every line of the product lives here, and nothing here depends on
> anything a contributor cannot see. The controls that needed a public
> repository - rules on branches and tags among them - were applied that
> day, and their evidence stands in `SECURITY.md`'s activation record.

synthtwin creates a **synthetic twin** of a tabular dataset: a table
with the same shape as yours, with each column behaving like the same
column of yours and the relations between columns drawn from a model
fitted on your table, worked out from a description of your table and
that model rather than from its rows - built entirely on your machine,
with no network access of any kind. What that does and does not promise
about your rows is set out in "The twin's rows, stated exactly" below,
and what it does and does not promise about two columns together is set
out in "What the twin carries, and what it does not". Both are worth
reading before you rely on a twin.

## What synthtwin does today [built]

Given one table of real data, three commands produce the six files a
full run leaves behind (`synthtwin twin` runs the three in one), of four
kinds, and beside them, in a private folder of the
computer that holds your table, the inside record the twin is drawn
from:

1. **A synthetic twin** - a table of the same shape whose columns each
   behave like the matching column of the original and relate to one
   another as the inside record fitted them on your table, every cell of
   it worked out from the description and that record rather than taken
   from your file.
2. **A schema file** - a plain description of every column: its type, its
   range or its categories, and how the twin version of it was built.
   You get it twice, once for a program to read and once in words - and
   beside the pair, on every run, a **questions file** naming the columns
   synthtwin could read more than one way, what it saw in each and the
   answers you can give. That file is how the description gets settled
   rather than a kind of its own, which is how six files are four kinds.
3. **A generation report** - written beside every twin, saying which of
   the description's facts the twin holds exactly, which it holds only
   approximately (with the value the twin actually reached printed
   beside the value the description publishes), and which it does not
   hold at all.
4. **A plain-language quality report** - written by `synthtwin
   validate`, which measures a CSV file against the description and
   says which of its obligations the file meets, which it misses, and
   which nothing written in a CSV could evidence either way. A passing
   report means exactly one thing: no checkable obligation was missed.
   It is not a verdict that the twin is fit for an analysis, and it
   cannot tell a synthetic file from a real one.

## What synthtwin does not do yet [planned]

5. **A page that names the relations** - which columns move together
   in your table and how closely the twin follows each. The relations
   themselves are built (see "What the twin carries, and what it does
   not" below); a page a person reads that names them is not. The
   quality report checks between columns only the tables of counts the
   description publishes, because the inside record publishes nothing.
6. **Health-record exchange files** - FHIR and HL7 files are not read.

## Who it is for

Researchers who work with records that must never go anywhere near AI
tooling, cloud services, or any network - and who are not programmers.
The whole journey runs from a single command, `synthtwin twin`, and every
error message is required to tell a non-programmer what happened and what
to do next.

## What works today

Three commands, run one after the other. `profile` ends by printing
the `generate` command to type next, `generate` ends by printing the
`validate` command, and `validate` ends by saying what its verdict
means. To install synthtwin, and to check a computer before a first run
with `synthtwin doctor`, see "Before you start" and "Installing" below.

```
synthtwin profile my-table.csv
synthtwin generate my-table-profile.json
synthtwin validate my-table-profile.json --twin my-table-twin.csv
```

The first reads `my-table.csv` on your computer and writes three files
beside it:

- `my-table-profile.json` - the description the twin will be built from;
- `my-table-profile.txt` - the same description in plain language, which
  is also printed on the screen;
- `my-table-questions.json` - the columns synthtwin could read more than
  one way, what it saw in each and what it read each as, with the
  answers you can give. Fill it in and hand it back with `--answers`.
  It is written on every run, whether there were questions or not.

It also writes **the inside record**, in a private folder on this
computer: a model of your table fitted on its rows, holding none of
them, from which the twin's relations between columns are drawn. The
screen names its place and size; nothing of it is ever printed, and it
is not meant to leave this computer. A folder synchronised to a cloud,
under version control or open to other accounts is refused for it in
plain words (a temporary folder without a word), and the twin is then
built from the description alone. A private folder on a network drive
is never refused: the record is written there and the twin drawn from
it as on this computer's own disk, and the run says before any work
that a network drive is best avoided, why, and what to check (the
manual's "Keep the private record off a network drive if you can").

Years of birth are judged against a year written in synthtwin itself,
not read from your computer's clock: 2027 in this release, so a year up
to 1937 (an age of 90 or more in 2027) is published only as "1937 or
earlier" while the column's Safe Harbor question is open. That year is
raised each year, with a new release.

A column of births kept hidden -- a birth date in any spelling, a birth
year, a birth written as a day count -- keeps, on a twin drawn from the
inside record, the real distribution of birth years alone: a year fewer
than eleven patients share pooled with its neighbours, every year that
shows an age of 90 or more written as 1937, the month and day made up,
one birth a patient, never after the patient's own visits (release
40e, the owner's decision of 2026-12-05). Where a patient has several
visits, the age written beside each visit is drawn row by row and is
not tied to that one birth (on an invented table of about ten visits a
patient, about 1 row in 100 agreed). The other hidden dates -- an
Excel day number, a day count -- keep the real month and weekday
pattern with the day of the month made up, as every date does. A twin
built from the description alone still writes these columns in years
no date of the table takes, and `synthtwin generate` names them.

Ages are read in the unit the column's cells or its name give
(`14 months`, `3 d`, `92 y/o`, `age_in_months`, `months_old`): an age of
90 years or more -- 1,080 months, 4,695 weeks, 32,871 days -- is
published and written only as that one top category, unless the
column's Safe Harbor question is answered `no`. Where neither the cells
nor the name give a unit, the ages are read in years and that question
also asks the unit.

**A long table, one row a measurement.** Where one column says which
measurement each row holds -- a vital sign, a test, a question -- and
another holds its value, and the values follow the names, the value
column is read as typed by the name column and each common measurement
is described as a column of its own (plan P4-D487). Answer its
questions in this order: the question about the column that names the
patients first; then `no` to the name column's Safe Harbor question
where its names are ordinary measurement or question names; `keyed`,
or leave it blank, to the question whether each value is a measurement
of the kind the name column names; and the value column's own Safe
Harbor question truthfully, whose words say which measurements a `yes`
holds.

**The same journey in one command.** `synthtwin twin my-table.csv` runs
the three commands above in one run and writes their six files into one
folder, `my-table-synthtwin` beside the table, or the folder `--out-dir`
names. Before any file is written it puts on the screen, in one round,
every question your values cannot settle, grouped by kind: who each row
is about; the columns that look like record numbers or short code
lists; the columns that may name a person, a place or a date (the
identifiers of the Safe Harbor rule of 45 CFR 164.514(b)(2)); ages over
89; numbers that may be dates of people; columns with rare values; the
number columns read as measurements. Each question numbers its
answers and says, in everyday words, what each one does to the twin
and what it shows of your values under HIPAA. **No answer is taken by
Enter** (the owner's ruling of 2026-12-14: "Nobody should be able to
just press Enter without looking at the answers ... Let's simply not
allow the Enter"): a line with no answer brings the question's answers
back to the screen, and every answer is typed -- among them a "not
sure" that keeps a column that may point to a patient hidden, and at
each list a [1] that keeps synthtwin's reading of the list. That
reading is synthtwin's cautious one for every column that may point to
a patient, with three readings more (release 40f): a column whose name
says it is the patient and that holds at least 1,000 patients is said
so beside its question, to be typed as the patient; once the patient is
known, a short list of codes named like a record number whose name is
made of known words, one at least an admission, a discharge, a source,
a type or a ward (`admission_kind_id`), is read as codes by the list's
[1], each code 11 or more patients have written as it is (a name with
any other word is read as an ID number; the screen says what each name
is taken to mean, `ward_id` a hospital ward, and to type a name and
`hide` where the column holds anything else, a city's wards or
equipment numbers); and a
column of labels whose name says a diagnosis (`diag_1`, `admit_dx`,
`principaldx`, `icd9`, a condition, a problem, a disease) and whose
other words are all known ones (a stay's or an operation's, a code's, a
clinical measurement's, alone or joined into one word such as
`primarydiagnosis`; never an ID number's), and whose values all have the shape ICD-9 writes -- up to
three figures before an optional point (`428`, `428.0`, `250.01`), or a
V or E code (`V57`, `V45.81`, `E888`) -- one at least with a point or a
V or E code, is read as codes without a question, on every route (a
column under any other name, of plain numbers such as `250.0`, of codes
written without their point such as `4280` or `25001`, or named like
`diagnosis_id` keeps its own reading). And at the list of ID numbers
an answer that keeps an ID-number column hidden takes it as an ID number
once a column is named as the patient -- given before the patient is
named, it waits for the patient's question -- so such a column, still
made up, hides no other column (the owner's rulings of 2026-12-14).
Where a repeating column of ID numbers numbers a stay, a visit or an
operation of the patient, say so -- its name and `stay` at the list of
ID numbers, `record` in the questions file, or, once the patient is
named, the numbered answer its own question adds for it -- and the twin
keeps each stay's rows together inside its patient, the stay's own
facts once a stay (release 40m); nothing answers it for you. A
run with nobody at the keyboard asks nothing, and **answers no question
about a column for you** (the owner's ruling of 2026-12-14, final):
where the table raises one, the first such run writes the questions
file alone and stops, listing each question with its numbered answers;
a questions file handed back with one left blank is refused with
nothing written; once every question about a column is answered there
(`not sure` is an answer wherever a question keeps a column hidden while
it is open), every later run goes to the end with nobody at the
keyboard. Where the answers are handed in by a
program, a blank line among them stops the run, nothing written, with
each question still unanswered listed and how to answer it. A column's
reading is otherwise changed only by its name typed. A last screen says
what the twin will hide, cap, blank and release before anything is
written (type `go` there to write), and where a column is made up
because a question is open, your answer kept it hidden or
some of its values belong to too few patients, the run's last block,
"MADE-UP COLUMNS", names every column the twin made up and, where an
answer can bring one back, how. It keeps the
answers in that folder's questions file, so the next run there asks
nothing. A run that finds
files of its own already at its names stops and changes nothing unless
`--replace` is given, which is the rule of every command, `profile`
included. `synthtwin help twin` shows its one page, and `synthtwin help`
the page of each command.

The profiler reads what each column holds -- whole numbers, measured
numbers, dates, a set of categories, two-value columns, free text --
says in words why it read it that way, reports what is missing and how
the missing values were written, and tells you exactly which of your
real values ended up in the profile and which did not.

There is one reading it never makes for you: record numbers. A column of
ID codes and a column of measurements can look identical, and getting
that wrong either publishes identifiers or destroys a distribution the
twin exists to reproduce. So no rule anywhere in synthtwin can reach
that reading from the values in a column -- it comes from you, through
`--identifier` and `--code` or your answer to a column's question, and
both options are described below with the rest. No reading is taken
from a column's name either (until the owner's ruling of 2026-12-14, a
column whose name says it is the patient was taken as the patient with
nobody at the keyboard); at a keyboard the screen says what the name
says, and the answer is typed. Where
synthtwin meets a column it cannot read on its own, it asks you rather
than guessing.

**Read that last part before you move the profile anywhere.** The
profile is computed from your real data. It contains no rows of your
table, and it never contains a value from a column you named with
`--identifier` or a line of free text -- apart from the text every
value of such a column opens with, like `REC` or `ABC-`, where enough
rows share it -- but it does contain the
steps that describe the shape of your numeric, date and clock columns
and, for each label, the spellings your file used for it together with
how many rows are counted into each. **That number is not a count of
that spelling.** A spelling fewer rows than the smallest group wrote is
not named on its own: its rows are counted into the commonest spelling
of the same label, so the number beside a named spelling covers every
row whose own spelling settled to it. Measured: four labels each written
nine times lower case, eight upper and eight with a leading space
publish one spelling counted 25, while no spelling the file wrote
reaches eleven. **Since stage 3 no column of
numbers, dates or clock times names either of its ends.** A numeric
column's ladder stops short of both: every step that would read one of
the outermost eleven values is withheld, and what stands there instead
is how many rows lie beyond the last published step and how far from it
they lie, on average and root-mean-square. **And where even those two
numbers would give back the outermost of the outer values, or how many
rows hold one of them, they are published all the same** -- a column of
consecutive whole numbers has eleven rows a side at eleven different
whole distances summing to the least eleven different whole numbers can
sum to, and that arithmetic has one answer -- because your twin needs
them for its spread, and what they let a reader work out is a tail's
own outer values, never another column, and never a row except on a
table sorted by that column, whose description publishes the order
(`row_order`) (plan P4-D375, the owner's principle of 2026-10-01). **What a description names is not all a
reader can work out from it.** On some shapes the rest of it -- the
column's exact mean, spread, skew and kurtosis beside its steps, its
count of different values, how many rows hold its commonest one and its
sign counts -- gives some or all of that column's own values back, its
outermost among them: every value of the whole numbers 0 to 1,100
written once comes back that way. It says nothing about any other
column, and never which row holds a value except on a table sorted by
that column, whose description publishes the order (`row_order`), so row
k holds the k-th value; the owner accepted each of these limits on 2026-09-25
and 2026-09-26, `K-S3-23` and `K-S3-24` on a question that said "never which
row holds them", and, told of the sorted table on 2026-09-30, answered "Yes,
it stands". The KPI ledger holds each case at a ceiling (`K-S3-17`,
`K-S3-21`, `K-S3-23`, `K-S3-24`). A column of dates or clock
times is described the same way, from a BOUNDARY -- the earliest date
with at least a smallest group's worth of cells before it, and its
mirror at the other end -- so the rarest dates in the column, a date of
death or a birthday at the edge of a cohort, are not written down. An
end AT LEAST ELEVEN ROWS SHARE is published as itself, because it is a
value of a group and not of a person. And a tail may be described by
the values it holds instead of by its shape. **ONE RULE decides that,
and it is the same rule for numbers, dates and clock times**: a tail
lists only where every value it would list is held by at least two of
its own cells AND the column's values come from a small fixed set
rather than a fine grid -- quarters, months, a pain score, a grade, a
scale a reader could enumerate -- or where every listed value is held
by a whole smallest group. A tail whose values are one row's own
apiece, a column of clock times, a column of days spread over years and
any fine numeric grid are described by their shape and never by a list.
Where the rule admits a tail, each kind of column has its own reason to
list: a handful of different values, or a shape that would settle the
tail's outermost value anyway, so that the list says less than the
shape would. A listed tail writes down no count -- and how many rows
hold each of its values follows from those values and the distances
beside them, which is arithmetic this package itself does to build your
twin. That is what the owner accepted for bounded scales, and it is
why the rule asks first whether the column is one.
**By default no label fewer than eleven rows held is named**:
synthtwin pools every group under eleven rows into a count that names
none of them, so a label rarer than that is never named in the
description; a twin built from the description alone writes made-up
labels in its place, and a twin drawn from the private model kept on
the protected computer writes it again in the column's own forms rather
than copying it. A value is counted by its content: the same words in
another letter case, or with a space at an end, are one value. A code
that is not a HIPAA identifier -- a drug code, a diagnosis code -- may
still appear in the twin where fewer than eleven patients hold it: in a
dense list of codes a made-up code can be a real one, and a column of
codes read as numbers can keep its own values as a count does. Such a
code says only that a patient with that code is in your table; every
other column of that twin row is made up by synthtwin. The owner ruled
on 2026-12-18 that this is not a limit. Names, dates, record numbers,
addresses and free text keep their protection and the rule of eleven as
before. Where a column of numbers
has its rare values joined into bands in the description, a twin drawn
from the private model writes each joined value as its band's own value,
as the summary writes the band (release 40m). `--smallest-group` can
raise that number -- `--smallest-group 20` pools every group under
twenty rows -- and never lower it: a number
under eleven is refused and nothing is written. What a named value tells
anybody is that somebody in your table had it -- between columns the
description publishes only tables of counts over bands of two or more
columns, under the same floor, so it says nothing about who, or about
anything else that person's row holds. What each setting costs
is written out under the options below. It is
real-derived material, and your institution's rules for such material
apply to it. The same is true of every other file a full run produces:
the profile, the plain-language summary beside it, the questions file,
the twin, the twin's report and the quality report all carry facts
computed from your real data, so those rules apply to all six, not to
the profile alone. The
summary is on that list for the reason that makes it easy to forget --
it is the readable one, so it is the one that gets pasted into an email,
and it repeats the real labels the profile publishes.

The second reads that description and the inside record beside it --
never your table again -- and writes two more files beside it:

- `my-table-twin.csv` - the synthetic twin (a table read from a
  workbook gets a workbook twin, an `.xlsx` whatever the workbook's
  kind; one read from a Parquet, SAS, Stata or SPSS file gets a twin
  of the same kind);
- `my-table-twin-report.txt` - what the twin carries, what it only
  approximates and what it does not carry at all, in plain language.
  It is also printed on the screen. Keep it with the twin: it is the
  only place that says which of those three each fact is.

The twin has the same columns in the same order, the same number of
rows, and the same amount of missing data as your table, and each of
its columns behaves like the matching column of yours, with the
relations between them that the inside record carries. Read "What the
twin carries, and what it does not" below before you draw anything from
two of its columns at once.

The third reads the description and one CSV file -- by default the twin
beside it, or whatever `--twin` names -- and writes one more file:

- `my-table-twin-quality.txt` - the quality report, which lists every
  obligation the description sets, the outcome of each, and every
  obligation no CSV can evidence either way, with the reason. It is
  also printed on the screen. Its name comes from the file it measured
  and its first lines say which file that was, so checking a second
  candidate writes a second report rather than overwriting the first.

The exit code carries the same answer for a script: `0` when nothing was
missed, `3` when something was, `1` when the check could not run at all,
and `2` when the command line could not be used. A tool reading exit
codes can therefore tell a file that failed its check from a file that
was never evaluated, without parsing prose.

### The options

Eleven for `profile`, for the things the rules cannot settle on their own:

```
synthtwin profile my-table.csv --out-dir reports
synthtwin profile my-table.csv --identifier participant_number
synthtwin profile my-table.csv --person patient_number --identifier clinician_number
synthtwin profile my-table.csv --person patient_number --stay visit_number
synthtwin profile my-table.csv --date-count seen_on excel-1900
synthtwin profile my-table.csv --code vaccine_code
synthtwin profile my-table.csv --measurement blood_pressure
synthtwin profile my-table.csv --smallest-group 20
synthtwin profile my-table.csv --keep-value -999
synthtwin profile my-table.csv --missing-value NA
synthtwin profile my-table.csv --first-row data
```

`--out-dir` writes the files into a folder you name instead of into
the folder your table is in. The folder has to exist already.

`--answers` names the questions file from an earlier run, with your
answers written in. Open `my-table-questions.json`, write one of the
answers offered beside `your_answer` for the columns you want to
correct, save it, and run `synthtwin profile` on the same table naming
that file here. Your answers become the declarations -- exactly as if
you had typed `--code`, `--identifier` or `--measurement` for each of
them -- and the description records them as such. Columns you leave
blank keep the reading synthtwin made. An answer the question did not
offer stops the run and tells you what you can write instead, rather
than being quietly dropped, whatever its capitals. You may leave that
file as it is and name a plain text file of your own instead, one
answer a line, `column = answer`: synthtwin matches it against the
questions file the last run wrote beside your table. Write each
column's name exactly as that file writes it, capitals included: `ID`
and `id` are two columns. The numbers the screen prints beside the
questions (`Question 7`) are labels, not read in a text file, except
that a number alone answers a question about the file; where two
questions about one column take the same answer, write its line twice
once the first is answered, one line for each question, or answer them
at the keyboard or in the questions file itself. At a keyboard you need
neither: `synthtwin twin` and `synthtwin profile` alike ask them all in
one round, grouped by kind, before anything is written (see above), and
write the files once with your answers; the line that repeats the run
names the questions file wherever an answer no option repeats stands (a
Safe Harbor answer, a `keep`). Run with nobody at the keyboard -- from a
script, or with `--answers` -- `profile` asks nothing and answers no
question about a column for you: it writes the questions file alone
while one is unanswered, and nothing where the file handed back leaves
one blank; a question about the file itself keeps its reading.

`--identifier` names a column whose values are record numbers or codes
rather than measurements, so that none of them are published anywhere in
that column's description. The one thing of theirs the description does
carry is text every value opens with, like `REC` or `ABC-`, where at
least your smallest group of rows shares it, so the twin's values open
with it too. It takes a column name -- any column, whatever
that column holds -- and it is the only way a column is ever read that
way. Repeat it to name more than one column. A name that is not in your
table stops the run before anything is written.

`--stay` names the column that numbers one stay, one visit or one
operation of the patient, where a patient has several. The column is
hidden as any ID number is, its twin's numbers made up; and the twin
keeps each stay's rows together inside its patient, with the facts of
the stay (its ward, its length, its outcome) the same on all of them.
Use it beside `--person`, or answer the question that names the patient;
on its own it only hides the column. Repeat it to name more than one
column.

`--date-count` takes a column's name and then how its days are counted:
`excel-1900` for the day numbers a spreadsheet keeps (`43500` is a day
of February 2019), `excel-1904` for the ones of older Mac workbooks. Ten
more words take the counts of SAS, Stata, SPSS, R and the like; the
manual lists them, in its section on the questions. The column is then
described as dates, and no question asks whether its figures are ZIP
codes, unless its name says a place or its numbers say ZIP codes
themselves (`60601` would be a day of 2065, still to come). You need it
only where the dates arrived as bare numbers.

`--measurement` names a column that holds **measurements written as two
or more numbers in one cell** -- a blood pressure such as `120/80`, a
ventilator ratio such as `1:1.5`.
synthtwin reads each number separately and publishes a range and an
average for each one, so the twin's cells hold believable readings
instead of digits in the right shape. Without it such a column is
described as text and its twin carries no readings at all -- except two
whole numbers joined by a slash (`128/79`), which are read this way from
their values and are still asked about, as long as no one reading repeats
in eleven rows or more (or in as many rows as your publication floor, if
that is higher). A long column of such readings, or readings rounded to
the nearest 5, usually repeats past that line and is described as labels
instead, so name it here. An unpadded month and year (`4/2020`) or a
register number (`2019/4821`) is read the same way, so answer `code` for
those in the questions file. Use it only
where the numbers are quantities: a lab code such as `1923-1` and a drug
code such as `00052-0052-52` are written exactly the same way and are
codes, so name those with `--code`. A column of plain single numbers
needs nothing.

**It also settles a second shape.** A column whose number sits inside
an electronic address -- `user12345@example.org` -- is described by a
later rule instead, because the average of a column of real addresses
is the average of whatever numbers those addresses were given. Such a
column says so in its own description, and naming it here says the
number inside is a quantity after all.

**The numbers move together, and you are not asked about that.** How
strongly a reading's two numbers rise and fall together, and whether the
first is always the larger, are things your data says plainly -- so
synthtwin measures them and builds the twin to match, rather than asking
you. On a real blood-pressure column that is the difference between a
twin of believable readings and one holding a diastolic above its
systolic. The two numbers also follow the rest of their row (since
version 0.1.1): a systolic pressure rises with age and body mass in the
twin as in your table, and a column that depends on the diastolic
follows the diastolic.

`--code` names a column that holds a **coding system** rather than
measurements -- vaccine codes, procedure codes, revenue codes, provider
numbers, risk-group codes. Its common values are still published,
because which codes are common is the point of the column; what changes
is that
synthtwin stops reading them as numbers, so `08` stays `08` instead of
coming back as `8`, and the column gets a count per code instead of an
average, a spread and points along a range -- which for a code are
meaningless, and whose published boundaries are real codes besides.
You need it only for a column written in
**digits alone**: one written with a letter or a dash, like `E11.9` or
`0002-8215-01`, is already read as codes. Repeat it to name more than
one column, and use `--identifier` instead for a record number nothing
should publish.

**Naming a column here also makes it publish at all.** A column of many
different codes, none of them repeated much -- a laboratory code, a drug
code, a gene variant -- is otherwise read as free text, which publishes
no value whatever. Named with `--code` it publishes every code that at
least `--smallest-group` rows share, with the number of rows that held
it, and the twin holds those codes in those proportions.

**What that buys, and what it does not -- because the floor decides it.**
A rollup over the codes the description PUBLISHES reproduces exactly --
the prefix a hierarchy groups by, the segment a reader splits on, the
length -- because the twin holds each published code the same number of
times. A rollup over the codes it does not publish does not: a code
fewer than `--smallest-group` rows share is counted into a pooled
remainder that names none of them, and the twin fills those rows with
codes of its own making. The default floor of 11 is where that bites
hardest on exactly the columns this option was made for. **Measured** on
a column of 100 codes `1000` to `1099`, one row each: at the default
floor the description publishes no code at all, and a prefix `10` that
every one of the 100 source rows carried came back on 20 rows of the
twin at seed 4. So the promise is worth what the floor leaves named --
count the rows per code before relying on a rollup. The floor cannot be
lowered below 11, so by default the description names no code fewer than
eleven rows share; the twin may still hold one that is not an
identifier, which is not a limit (as said above).
synthtwin knows no coding system and does not need to.

**synthtwin asks you about this rather than guessing.** A column of
`08`, `20`, `213` is vaccine codes or it is counts, and the two are
written identically -- nothing in the values can settle it, so synthtwin
does not try. When it meets a column of digits that looks like it could
be codes (some value padded with a leading zero, or every value the same
width), it stops and asks you, showing you a few of the values. Your
answers go into the profile, and the exact options to repeat the run
without the questions are printed at the end. Where nobody is at the
keyboard -- a script, a pipeline, CI -- it never stops: it names those
columns on screen, says what it assumed, and prints the `--code` line
that corrects it.

**How small a table synthtwin will describe.** synthtwin makes twins
of large tables only. `synthtwin profile` refuses, and writes nothing
at all, a table with fewer than **20,000 rows that hold a value**, and a
table in which one person has several rows (a column you named with
`--identifier`, or answered in the questions file, repeats) but fewer
than **1,000 people** appear (one person written two ways, such as
`P00001` and `P-00001`, is one person). This is synthtwin's policy for
every table. A count is published only when it covers at least the
smallest group, 11, or more if you raised it with `--smallest-group`,
counted in people where a column names the person and in rows where
none does. The fewer rows or people a table has, the more of its counts
fall under that and are pooled or withheld, so an analysis run on the
twin stands less well on the real table, and small groups are where a
published fact can point to one person. So describe the
whole extract rather than a sample of it, or combine sites or years
into one table. A column the questions file only ASKS about is not
counted in people until you answer it, so an unanswered question never
refuses a table. No option turns the floor off (plan P4-D425).

**The population is counted in PEOPLE where you say who the rows are.**
Name a column with `--identifier` and, if its values REPEAT, rows
sharing a value of it are one person and rows holding no value of it
count as one person between them -- so a table of 500 visits by 80
subjects is 80, and is refused. Where two or more such columns repeat,
rows sharing a value of ANY of them are one person, so a clinician's
number that many patients share would join them all: name the patients'
column with `--person` (or answer the question that asks which column
names the people the rows are about), and the people are counted by it
alone while every other such column stays held and joins nobody. An
identifier that is different on every row names a row rather than a
person and is not counted by.
Where nothing is declared, the population is counted in rows, and
where a column looks like it names people -- its values repeat, and
there are more of them than a set of categories could have -- the
questions file asks you about it and the screen says the count was
taken in rows.

**`--smallest-group` raises the floor and never lowers it.** It changes
how many rows a group needs before the profile names it. **The default
is 11, and 11 is also the least**: no group of fewer than eleven rows is
named with its count, so a label fewer than eleven rows share is pooled
into a count that names none of them (on the twin, as the paragraph
above says). Three things may still write down a value that fewer rows
hold, and none of them says how many do: the rare labels of a category
or code column whose Safe Harbor question you answered `no`; the few
values at the ends of a small fixed scale, such as a pain score; and,
of a column of numbers or dates, single points of its distribution --
the values on either side of a stretch the column leaves empty, and a
percentile that falls on a value, which is one patient's own number
where that patient fills many rows. Any whole number of 11 or more is accepted end
to end -- `profile`, `generate` and `validate` all run on the file it
produces -- and a larger one publishes less. A number under 11, or
anything that is not a whole number, is refused in plain words and
nothing is written, whichever command it is typed with. That is the
owner's decision of 2026-10-23 (plan P4-D426): below 11 a profile would
publish small groups and their counts, and the count is the disclosure
rather than a route to one -- at one, it would name a value one row held
and say that one row held it, and if one row of your table is one
person, somebody who already knows that person is in it could find the
small group they must be in and read off everything else the profile
says about it. A twin is meant to be shared freely, so no file synthtwin
writes names a group that small with its count; a code that is not an
identifier may still stand in the twin's cells where fewer than eleven
patients hold it, which is not a limit (as said above). A description
written by an earlier version with the number lowered is refused the
same way by `generate` and `validate`: describe the table again and
delete the old files.

**The two floors are counted in different units, and the difference
matters.** The SIZE of your table is counted in people where a declared
`--identifier` repeats, as the paragraph above says. `--smallest-group`
counts ROWS. Where your table holds several rows per person those are
not the same number: twelve visits of one patient are twelve rows, so a
value only that patient has is published with the count twelve even at
the default of eleven. That is an accepted limit of this version and not
an oversight - the alternative was to count people per value, which is
designed and shelved - and the notices say so rather than leaving you to
find it.

**And the floor governs the naming of a VALUE, which is narrower than
"no count under eleven".** Two kinds of number are published whatever
their size, because neither names a value of anybody's. A count of CELLS
BY KIND is one: 99 decimal cells beside one word publish "1 value is not
a number" and a remark carrying that 1. The other is the count of rows
in a group at the floor, which counts rows and not people as just said.
Where a count WOULD hand back a value the floor withheld, the warning
that needed it keeps the warning and drops the number.

The counts do not stop at the profile: the twin is built to hold them
exactly, and the summary, the questions file, the twin's report and the
quality report quote them back, so all six files of a run carry them.
That is why the floor stops at eleven: every value those files give a
count for is held by at least eleven rows, or the larger number you
chose, so every count the floor governs is at least that number -- the
counts of cells by kind above are not governed by it -- and the
description records the floor it was made at.

`--keep-value` names a value your table means as real data even though
synthtwin would otherwise read it as "no value" -- a region genuinely
coded `NA`, or `-999` as a real reading. `--missing-value` is the
opposite: a value synthtwin would keep that your table means as "no
value". (A "not reported" filler made of nines, such as `9999999`, is
written by a twin drawn from the private model as your table writes it
where 11 rows or more hold it, and kept out of the column's numbers,
since release 40m; `--missing-value 9999999` is still needed for a
column or a laboratory test whose every value is the filler, and for a
twin built from the description alone.) A value that reads as a number is matched as a number, so `-999`
also covers `-999.00`; anything else is matched as text, ignoring
surrounding spaces and capitals. The profile records how many values you
named each way and the rule that matched them. Where the value you named
is one of synthtwin's own twenty-three published words for "no value" --
the eighteen spellings such as `NA`, `null` and the spreadsheet error
literals like `#N/A`, the three stand-in numbers `-9999`, `-999` and
`9999`, and the two placeholder days `1900-01-01` and `9999-12-31` -- it also records which of those words it
was, because a check of your own table against its own description has
to read those cells the way the description read them. **A word of your
own is written nowhere in the settings**, no count, column or row goes
with the ones that are recorded, and `SECURITY.md` states the delta and
its bound. **That is a rule about the settings, and not about the rest
of the description.** A word you name with `--missing-value` IS written
into the description: the column that counted those cells names the
spelling exactly as your table wrote it, wherever at least
`--smallest-group` rows hold it and that column publishes any values at
all. So do not name a diagnosis, a code or an identifier here without
deciding first that the description may carry it - a `profile` run that
writes one of your words says so on the screen before either file
exists, and the plain-language summary lists every word of yours the
description names. And a value you keep is ordinary data from then on,
so it can appear wherever its column publishes values, for instance as
that column's smallest number.

**`--first-row`, and the assumption it takes back.** When a file settles
the question, synthtwin follows the file. When nothing in the file
settles it, synthtwin reads the first row as the column names, because
that is how a table is normally written -- and taking that reading is not
the same as proving it, so it is written down rather than assumed
silently. The profile records that the names were taken by convention,
and the summary says so in plain words near the top, ahead of everything
the assumption would change. The cost, stated instead of hidden: if your
file has no column names, its first record is described as column names
and is left out of every count. `--first-row data` takes that back --
synthtwin then names the columns `column_1`, `column_2`, and so on, and
keeps every record. `--first-row names` settles it the other way. When
the file itself shows that the first row is a record, synthtwin stops and
asks rather than choosing for you.

Three for `generate`:

```
synthtwin generate my-table-profile.json --out-dir reports
synthtwin generate my-table-profile.json --seed 7
synthtwin generate my-table-profile.json --replace
```

`--out-dir` works as it does above. `--seed` is a whole number from 0 to
18446744073709551615 that decides which twin you get: the same
description, inside record, seed and version of synthtwin always give
the same twin, byte for byte, and a different seed gives a different twin that follows
the description just as closely. `--replace` lets a re-run write over
the twin and the report an earlier run left at those names; without it a
run that finds either name taken stops and changes nothing, because
synthtwin has no way of telling an earlier twin of its own from a file
of yours that happens to be there.

Three for `validate`:

```
synthtwin validate my-table-profile.json --twin my-table-twin.csv
synthtwin validate my-table-profile.json --out-dir reports
synthtwin validate my-table-profile.json --replace
```

`--twin` names the CSV file to measure; left out, synthtwin measures the
twin beside the description. It measures whatever file you name: it has
no way of telling a twin of its own from any other CSV, and the report
says so rather than implying otherwise. `--out-dir` works as it does
above, and decides only where the quality report goes -- it says nothing
about where an earlier `generate` run put its twin, which is why the
line the generator prints when it finishes always spells out `--twin`.
`--replace` lets a re-run write over a quality report an earlier run
left at that name, on the same reasoning as above.

## What the twin carries, and what it does not

This is the section to read before you trust a number computed from a
twin. It is not a list of bugs: it is what this version of synthtwin
models, and how well, measured.

**Each column on its own.** Each column of the twin holds what the
description publishes about that column: its kinds of values, its
spread, its counts, its common labels and spellings, how much of it is
missing and how the missing cells were written.

**The relations between columns come from the inside record.** On the
computer that holds your table, `synthtwin profile` writes the inside
record in a private folder: a model of your table fitted on its rows,
holding none of them, never printed, and not meant to leave that
computer. `synthtwin generate` draws the twin from it there. A twin
drawn from it carries:

- how a number or a label depends on the columns before it -- a taller
  person weighing more, a later date costing more, a code that appears
  beside one region -- with interactions, curves and steps where the
  fit finds them beyond chance;
- which cells are empty together, and who is missing;
- where a column names the person (the first question of a run asks
  which one does), each person's rows in order, with their dates as one
  timeline -- but only part of each person's own level and slope:
  measured on a public table of 101,766 hospital stays, the correlation
  between one patient's lengths of stay was 0.19 on the table and about 0
  on the twin, between one patient's counts of medicines 0.29 and 0.01,
  so a patient's variance in a mixed model, the correlation of one
  person's repeated readings and one patient's repeated readmissions come
  out weaker on the twin than on your table;
- along those timelines, the number of dates in each calendar month:
  each person's dates are moved together, by whole weeks, toward the
  real monthly counts the inside record keeps (release 40f; on 19
  invented timeline tables the monthly counts moved from 11 per cent off
  the real ones on average to 0.2 per cent, against about 3 for a second
  real sample), a month fewer than 11 patients fall in being counted
  with the month beside it;
- on a long table of one measurement a row, each kind of measurement
  with its own values, and a value only on the rows of the kinds that
  have one (a laboratory result by test);
- on a table of several rows a person, each person's number of rows as
  your table holds them, each person's values drawn knowing it (a sicker
  patient holding more visits), and the person's own columns -- an age,
  a gender, an insurance -- shaping each visit's wherever they stand in
  the file (release 40l);
- on a long table of one test a row, part of each test's tie to the
  patient's facts (an outcome, a unit, a class) and to the patient's
  other tests, a slowly drifting test starting where its patient
  stands, and its course over the table's own time column -- minutes
  since admission, elapsed hours -- stepping at an event the patient
  carries on it (release 40l);
- the order and spacing of a row's dates (out of the room after in, a
  surgery inside its stay) in every spelling synthtwin reads,
  `3/14/21 7:05` among them (release 40l);
- where you answer that a column numbers a stay, a visit or an
  operation of the patient, each stay's rows together inside its
  patient: the stay's own facts -- a weight, a severity score, an
  outcome -- one value a stay, the number of rows a stay following its
  severity, and a patient's stays agreeing on the patient's own facts
  (release 40m);
- a label the patient layer leaves to the inside record at its real
  counts, repeated inside each patient as the real patients repeat it,
  and a column the gap between two of a row's dates barely moves (an age
  beside a stay's length) kept as the relations draw it (release 40m);
- two clocked times of one day at their real interval (admission
  before entering the operating room, discharge after leaving it), a
  stored length of stay placed on its dates and written whole, and a
  filler made of nines (`9999999`) written as your table writes it
  where 11 rows or more hold it (release 40m);
- a total that is the sum of the whole-number columns written beside
  it, such as a questionnaire's items, equal to that sum on every row;
- in a long table of questions and answers whose answers include
  dates, the yes-or-no answers, short numbers and common answer words
  with their counts (its date answers and free-text answers are made
  up);
- free text, structured cells and record numbers in the layouts at least
  the floor of people write, keeping only words that many people write
  and drawing every number anew.

Every date it draws keeps the real month, weekday and time of day, with
the day of the month made up. Record numbers, names, places and the
other Safe Harbor identifiers are made up and carry no relation to
anything. This handling is Safe Harbor-informed, not the Safe Harbor
method: that rule removes every part of a person's date but its year,
so whether a twin may leave, and to whom, is your institution's
decision (`docs/MANUAL.md`, section 10). The report beside the twin opens by naming the columns drawn
from the record. A rule a release adds to the inside record acts only
on a table described again with that release: where a twin was made by
releases 40f to 40l from a table with a column of labels, codes or free
text some of whose values fewer than 11 patients hold, a column of
stays, visits or operations, a repeating ID-number column, a column of
numbers banded in people, clocked times of one day or a filler of
nines, describe the
table again with release 40m and make the twin again (`synthtwin twin`
does both).

**How well, measured.** On invented test tables of 20,000 rows, never on
real data (release 40, and the same figures again on release 40e): 405
runs of 45 analysis scripts -- comparisons, regressions, survival, mixed
models, ordinal and multinomial models, prediction, missing-data methods
-- each ran unchanged on the twin, all 405, and the twin reached the
same statistical conclusion as the real table 1.085 times as often as a
second real sample of the same size did (about 97 per cent of runs,
against about 90); 315 runs of 35 more advanced scripts all ran, the
twin agreeing 1.033 times as often as the second real sample. At
100,000 rows, measured once, the twin reached the real table's
conclusion in 0.909 of its runs, against 0.955 for a fresh real sample.
On an invented table of 302 columns, all 15 relations written into it
were found (release 35). `docs/MANUAL.md`, section 9, names the analyses
and every limit release 40f carries. These are measurements on invented
tables, not a promise about yours.

**What it does not carry.**

- **The day of the month** of a drawn date is made up, so an analysis of
  the exact calendar day -- a holiday, a pattern by day of the month --
  cannot match.
- **A relation exactly, or only the relations your table has.** The
  relations are approximate, and the twin can show one your table does
  not have. Check on your table any effect the twin shows, and never
  read a negative finding from the twin.
- **Groups of rows other than the person** -- per visit, per site --
  beyond what the relations carry; where no column names the person,
  rows are built on their own.
- **Two tables joined by their contents.** `--linked-to` makes the
  persons of two twins join as the tables' persons do; what a person's
  rows hold, and their dates, are not joined across the two tables.
- **Monthly counts along patients' timelines, exactly.** They are held
  as far as moves by whole weeks allow: a month fewer than 11 patients
  fall in is counted with the month beside it, months are counted in
  universal time (an evening on a month's last day, written with an
  offset, counts in the next month: 0.6 to 1.0 per cent off on average
  on three invented tables), and a table whose description already lists
  every month keeps the earlier hold, which on one invented table left a
  month near the extract's end a third short. The manual's section 9
  says more.
- **Anything between columns, in a twin built from the description
  alone.** Where no inside record stands beside the description (none
  was written, it was written beside another version of the description,
  or the description was moved, renamed or copied to another folder,
  computer or account after `synthtwin profile` wrote it: the record is
  found by the description's place), the twin carries nothing between
  columns but the tables of counts the description publishes, and it
  writes hidden dates -- births, Excel day numbers, day counts -- in
  years no date of the table takes. `synthtwin generate` says so by
  name where such dates stand; otherwise the report's first line is the
  sign, opening with "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD" only
  on a twin drawn from it.

Analysis code you develop on the twin is **meant to run unchanged** on
your table, and nothing here guarantees that it will: a step that
depends on more than the twin holds, such as a cut into quartiles, can
succeed on the twin and fail on your table. Every twin's own report
states what it carries between columns, on every run, whether or not
anything else went wrong.

## What exists today

- **[built]** `synthtwin profile` - the reading and column analysis
  described above.
- **[built]** Files from other systems: a Parquet, SAS transport
  (`.xpt`), SAS dataset (`.sas7bdat`), Stata (`.dta`) or SPSS (`.sav`) file
  is read, described as the same table saved as CSV is, and its twin is
  written as the same kind of file -- column types, display formats,
  labels, value labels, missing-value codes and pandas' dtypes kept where
  they may be published -- so code that loads the real file loads the
  twin unchanged. A SAS dataset's twin is a SAS transport file. The
  file's own label, notes, author and dates are never read into the
  description. Arrow (Feather), ORC and SPSS portable files are named
  and refused.
- **[built]** `synthtwin generate` - the twin and the report described
  above, built from the description, the inside record beside it and a
  seed. The generator never opens your table; it is not given a path to
  one.
- **[built]** `synthtwin validate` - the quality report described
  above, measured by describing the file again with the profiler's own
  producer and comparing. It never reaches the generator, so its
  verdicts are a second opinion rather than the planner marking its own
  work, and it consumes no randomness at all.
- **[built]** The generation report, which names every published fact
  the twin missed, every fact it only approximates with the bound it was
  held to, and what the twin carries between columns and across each
  person's rows (see "What the twin carries, and what it does not"
  above). It passes no verdict of its own and says so, and it ends by
  teaching the `validate` command line that produces one.
- **[built]** The `synthtwin` command's version and status output.
- **[built]** The offline guarantee's layered checks: a best-effort
  import-allowlist scanner for the source tree, a socket guard in the
  test suite, and a packaged build that runs with no network available
  at all. `SECURITY.md` states exactly what the scanner does and does
  not prove.
- **[built]** The decontamination system: a scanner, a hashed manifest,
  and a signed attestation that together keep private-environment
  vocabulary out of this repository (see `SECURITY.md`).
- **[built]** The data-provenance guard: no data-format file is tracked
  anywhere in the repository except a test fixture listed in the fixture
  manifest, and every such fixture must be rebuilt from its committed
  generating script and byte-compared in CI.
- **[built]** Continuous integration with a single aggregate gate, and
  the written plans and their review record in `docs/plans/`.
- **[built]** Relationships between columns, drawn from the inside
  record kept on the computer that holds your table (see "What the twin
  carries, and what it does not" above).
- **[built]** `synthtwin twin` - the whole journey in one command, every
  question your values cannot settle put in one round before anything
  is written (and `synthtwin profile`, at a keyboard, asks the same way).
- **[built]** `synthtwin check` - the five twin-versus-real checks of a
  twin against its table in one word, before the twin leaves the
  protected computer.
- **[built]** The release: version 0.1.1, its tag `v0.1.1` and
  its page on GitHub, which carries the offline bundles, one per kind of
  computer, which CI builds and tests (plan P4-D416), the small package,
  the wheel and the source archive, with a `SHA256SUMS` file naming the
  SHA-256 of each; every file is built by CI and compared with a second
  build of the same commit made on another computer before it is placed
  there -- byte for byte, and the Windows bundle file by file inside its
  zip, because the Windows runner's Python compresses with another
  library. synthtwin itself is never published on PyPI: the
  owner decided on 2026-10-20 that the offline bundle is the only way
  synthtwin is installed, on 2026-12-04 that its libraries may instead
  come from the public Python index, each file checked against the lock
  (the small package, plan P4-D578), and on 2026-12-07 that a release is
  a signed tag and a page of files with their SHA-256 (plan P3-D8.5).
  No package attestation is made, and the Windows ready folder joins a
  release once the SHA-256 of its Python is written into the project.
- **[planned]** Relations between rows: each patient's stays and each
  stay's events drawn as one unit, in their order and with their
  intervals and the likeness of one patient's repeated readings -- the
  first work after version 0.1.1. Until then the tables where one
  patient has many rows are the weaker kind (`docs/MANUAL.md`, section
  10).

## The security architecture, in plain language

**Offline by construction [built].** synthtwin's own code contains
nothing that opens a network connection, launches another program, calls
native code, or loads code dynamically. It accepts only local file paths,
and it is fully functional air-gapped. The claim is about the code this
project ships and the work that code starts: it is verified by source
audit plus layered automatic checks, and it is explicitly *not* an
operating-system sandbox. Those automatic checks - the import-allowlist
scan in particular - are best-effort layers rather than a proof that
every call in the program lands on an exactly known target. `SECURITY.md`
states their scope plainly and names the residual risks that stay open,
among them code that a caller hands to synthtwin: that code runs in the
caller's own process under the caller's own authority, and no check here
governs it. If your institution requires enforcement rather than
assurance, run synthtwin inside your own network-isolated environment; it
will work there unchanged.

**Profile and generator are separate [built].** The architecture keeps
the profiler and the generator apart: the profiler runs where the real
data lives and writes a profile file and, beside it in a private
folder, the inside record; the generator needs only those two, on that
same computer. The real data never has to move, and only the twin and
its report are meant to leave. The separation is held by the
import graph rather than by anybody's care -- one module opens a CSV
table, and a `generate` run never reaches it at any instant, from the
moment the command starts. `validate` does reach it, and must: measuring
a file means describing that file with the profiler's own producer. What
`validate` never reaches is the generator, so its verdicts cannot
inherit the planner's own defects and synthtwin's own random number
generator is out of its reach. That is not the same as saying no random
source is in the process, and it would be dishonest to write it that
way: `validate` reads a file, reading a file means pandas, and pandas
imports numpy, which loads `numpy.random`. What is enforced is that no
module of synthtwin on that path imports a random source and that the
run draws from none -- a trap over every source in the process, with the
whole command run at it. The boundary this architecture keeps is that
GENERATION reads a description and the inside record beside it, and
nothing else -- not that only one command opens a file.

**Dependencies are governed [built].** synthtwin has five direct
runtime dependencies, on Python 3.11 and later: numpy, pyarrow, scipy,
pandas and pyreadstat. pyreadstat reads SAS, Stata and SPSS files and is
reduced to its four reads, in one reading module (lane FORMATS); the
twin of such a file, and of a Parquet file, is written by the standard
library alone. pandas is justified in writing in
`docs/plans/phase-1-profiler.md` and reduced by the import scanner to
`read_csv` and the one setting that fixes how it stores text; numpy is
justified in `docs/plans/phase-2-generator.md` and reduced to the
seeded random streams and the names of the one audited array helper,
`synthtwin.arrays` (plan P4-D466); pyarrow (a fast reader, and text held as exact
bytes) and scipy (a solver that searches, and the private self-test's
fits) are justified in `docs/plans/phase-4-columns.md` (P4-D409) and
reduced to a few enumerated names each -- membership in an allowed
library grants nothing on its own. Each library is also held to the
ZONES it may run in, so that no library's floating-point arithmetic
decides a byte of the twin or of anything published, and numba, which
may compile one audited piece of the generator once CI proves it gives
the same bytes, is optional. No statistic the description publishes is
computed with numpy: the profiler computes each one itself, in a fixed
order. (numpy was declared directly in Phase 1 too, until review round 1
showed that its reductions made published statistics depend on the
order of the rows.) The policy
distinguishes the *direct* dependency (declared with an honest lower
bound that a CI job installs and tests) from the *complete closure*
(every package, including build tooling and everything a dependency
brings in with it, locked by hash and consumed frozen in CI and in the
supported institutional install path). One consequence is stated plainly
in `SECURITY.md`: the CSV reader synthtwin calls is itself capable of
fetching a URL, and what keeps it from doing so is synthtwin's own path
check, which refuses anything that is not a plain local path before any
file is opened and is re-run immediately before the reader is handed
that path.

## The twin's rows, stated exactly

The generator is given the profile, the inside record beside it where
one stands (a model fitted on your table that holds none of its rows),
and a seed. It is never handed a path to your table, it does not open
one, and it samples or copies no row of it. Every value in the twin is
worked out from the description and that record.

That is a statement about where the twin's values come from. It is not a
promise that no row of the twin can equal a row of yours, and an earlier
version of this text said otherwise, which was wrong. The profile
publishes exact counts, and meeting them exactly can force a twin row to
match a real one. The plainest case: a table of 100 rows with one
column, whose single label is shared by all 100 rows, publishes that
label with the count 100 -- so the twin writes that label in all 100 of
its rows, and each of those rows is the row you have. It is stated at
100 rows because it is the shortest true example; `synthtwin profile`
now refuses any table under 20,000 rows (plan P4-D425), and the same
arithmetic holds there for any column whose published facts pin it
completely. Nothing
was copied. The arithmetic left no other answer, and any tool that
reproduces published counts exactly lands in the same place.

So synthtwin offers **no formal privacy guarantee** and claims no
differential-privacy property. All six files a full run produces --
the profile, the plain-language summary beside it, the questions file,
the twin, the twin's report and the quality report -- carry facts
computed from your real data, and your institution's rules for
real-derived material apply to all six, not to the profile alone. What
synthtwin does give you is
an architecture in which the real table never has to move, plus a
written account, in `SECURITY.md` and in the run's own report, of
exactly which real facts each file carries.

**What that settles, and what it does not.** The thing synthtwin buys
you is that your rows never have to travel: you develop your analysis
against a table worked out from a description, so the real table stays
inside the environment that already holds it and never reaches an
assistant. That is a strong claim and it is the one to make. What it
does not buy is a finding about your obligations -- being synthetic is
not by itself the answer to a privacy rule, to your institution's own
rules, or to an approval your study needed, and the six files a full run
leaves are the reason. Whether an obligation is met is for the people
who set it to say, and what this project gives them to decide with is
the written account of exactly which real facts each file carries.

## Honest limits

These are design limits, stated up front so nobody discovers them late:

| Limit | What it means for you |
| --- | --- |
| One flat table at a time | synthtwin models a single table. Multi-table databases and cross-file joins are out of scope. |
| Relations only from the inside record | The relations between columns are drawn from the inside record on the computer that holds your table, and they are approximate. A twin built from the description alone carries nothing between columns but the tables of counts the description publishes. Check on your table any effect the twin shows. See "What the twin carries, and what it does not" above. |
| Persons, not visits or sites | Where a column names the person, each person's rows keep their number, order and timeline. Other groups of rows -- per visit, per site -- are not modelled, and where no column names the person, rows are built on their own. |
| The day of the month is made up | A date drawn from the inside record keeps the real month, weekday and time of day, with the day of the month made up, so an analysis of the exact calendar day cannot match. |
| Only what the description publishes is reproduced | A pattern the profiler does not publish is not in the twin, whether or not the profiler could in principle have seen it. |
| Free text is made up | Narrative or note columns are described by their length and word counts only, and their values are never published. A twin drawn from the inside record writes them in the layouts at least the floor of people write, keeping only words that many people write and drawing every number anew; built from the description alone, their cells are filler of the right length. A column of CODES that reaches this role -- short cells, no spaces, marks from a small list -- also publishes the SHAPE its values were written in, so its twin's cells split and measure the way the real ones do. A shape carries no letter and no figure of any value: `4548-4` says `9999-9`. |
| The files it reads | Delimited text files -- comma, semicolon, tab or vertical bar -- saved as UTF-8, as UTF-16 with its byte-order mark, or as Western European text; Excel workbooks (`.xlsx`, `.xlsm`, the older `.xls`, the binary `.xlsb`, Excel 2003 XML, and the web page holding a table that many systems save as `.xls`) and OpenDocument spreadsheets (`.ods`), a workbook of several sheets at the sheet holding the most cells or the one named; and Parquet, SAS transport, SAS dataset, Stata and SPSS files. The twin is written as the same kind of file, a SAS dataset's as SAS transport, every workbook's -- `.xlsm`, `.xls`, `.xlsb`, `.ods`, Excel 2003 XML or web page -- as `.xlsx`. FHIR and HL7 files, database files, and Arrow (Feather), ORC and SPSS portable files are not read. |
| The table has to fit in memory | A table is read into memory whole; reading very large files in pieces is not built. Measured on an invented table of 2,000,000 rows by 50 columns, end to end -- describe, one answered round, build, check and the five twin checks: 13.15 hours (9.9 without the answered round), and 3.8 GB of memory at its heaviest step, under half of an 8 GB computer (release 40's code, 2026-12-02); the nearest-record check now reads three splits of the table, which adds about 2.2 minutes to the five checks at that size, and no memory, and the five checks run again on that table and twin with release 40c's code all pass. A real table can need more for its size: a public table of 101,766 hospital stays by 50 columns, three of them diagnosis columns of several hundred codes each, took about 3.3 GB and 3 hours with its questions answered (2.7 GB and about 2.5 hours with synthtwin's own reading kept at every question), nearly all of it in the inside record's fit -- the many different codes, more than the rows, set that cost. A Parquet, SAS, Stata or SPSS file is held whole as text, which takes more memory than its size on disk suggests. A table too large for the computer's memory is told to you in words rather than by a crash. |
| The file is read twice | Once to check its shape and once to read its values, by two different readers whose results must agree. That costs a second pass over the file and buys the guarantee that a malformed row is refused rather than quietly turned into missing values. |
| Small tables are refused | A table under 20,000 rows that hold a value, or under 1,000 people where one person has several rows, is refused and nothing is written. Near that size more counts fall under the floor and are pooled or withheld, and two files say where: the generation report names each approximate fact with the value the twin reached beside the published one, and `synthtwin validate` writes the quality report, where it shows as missed obligations rather than as a feeling. |
| The quality report protects the report, not the file | `synthtwin validate` may say about the file it checked only what `synthtwin profile` run on that file would publish, and prints WITHHELD where it may not say a number. That protects the **report**, which travels to people who may not hold the file. It is not a defence against somebody who has the checked file and runs the check again and again with descriptions they wrote themselves, watching which lines change: that person can narrow a number one report withholds, and synthtwin does not try to stop them, because they can read the file. The control that matters is who may hold the file. See `SECURITY.md`. |

## Determinism [built]

The guarantee, exactly as scoped: the same profile, the same inside
record beside it, the same seed, the same synthtwin version, and the
same locked dependency set produce
byte-identical output **on the same platform**. Cross-platform equality
is verified empirically by golden-hash tests on every cell of the CI
matrix and is reported as a tested result - it is never promised beyond
the tested matrix. What keeps it true as libraries arrive is a rule the
offline scanner enforces (plan P4-D409): the code that builds the twin
uses whole numbers, the four arithmetic operations and square roots in
a fixed order and the one seeded random stream, never a library's sums
or solvers, whose last digit may differ from one computer to the next. One documented consequence of the single-stream design:
changing the schema shifts the random streams that follow it at the same
seed, so byte-stability is promised only across identical inputs.

## Before you start

synthtwin runs on Python 3.11, 3.12, 3.13 or 3.14 -- not yet on 3.15 or
later -- on a Mac with an Apple chip (M1 or later) running macOS 12
(Monterey) or later, on Windows on a 64-bit Intel or AMD computer, or on
Linux on a 64-bit Intel or AMD computer whose system library is glibc
(Ubuntu, Debian, Fedora, Red Hat and most others; not Alpine). A Mac
with an Intel chip, and
a Windows or Linux computer with an Arm processor, have no bundle yet;
the install script says so in plain words. You need nothing else
installed first: the bundle below holds everything else. To see which
Python a computer has (Ubuntu 22.04's own Python is 3.10, which is too
old):

**On a Mac.** Open Terminal (Applications, then Utilities) and type
`python3 --version`. If it prints `Python 3.11`, `3.12`, `3.13` or
`3.14`, you are ready. If it prints another number, or a window offers
to install "command line developer tools", go to python.org, choose
Downloads, then the newest Python 3.14 release, and download its
installer for macOS. Open the file you downloaded and follow its steps.
Then close Terminal, open it again and type `python3.14 --version`: it
should print `Python 3.14`. The install script finds it even when a
newer Python is there too.

**On Windows.** On a protected Windows computer without internet, skip
this where you have the ready folder: it carries its own Python
([docs/windows-install.md](windows-install.md)), and version 0.1.1
does not offer it, because its Python is not yet pinned. Otherwise open
Command Prompt (type `cmd` in the Start menu) and
type `python --version`. If it prints `Python 3.11`, `3.12`, `3.13` or
`3.14`, you are ready. If it prints another number, says the command is
not recognized, or opens the Microsoft Store, go to python.org, choose
Downloads, then the newest Python 3.14 release, and download its
"Windows installer (64-bit)". Run it and, on its first screen, tick
"Add python.exe to PATH" before you choose "Install Now". Then close
Command Prompt, open a new one and type `py -3.14 --version`: it should
print `Python 3.14`.

**On Linux.** Type `python3 --version` in a terminal. On Debian and
Ubuntu the private environment the script makes needs one more package,
which the person who looks after the computer can add with
`sudo apt install python3-venv`. Linux needs a system library (glibc)
of version 2.28 or later: `ldd --version` shows it. If your protected
area allows downloads from the public Python index, the simple way is
synthtwin's small package, `synthtwin-<version>-public-index.zip`, a few
megabytes: in its folder `sh scripts/install-from-public-index.sh` takes
the libraries from the public Python index (pypi.org) -- the same files
the bundle carries, each checked against the hash the lock pins -- and
synthtwin itself from the package (the owner's decisions of
2026-12-04); otherwise the whole Linux bundle below installs with no
internet. On a shared Linux research computer -- a notebook service, a
batch job scheduler --
[docs/running-on-a-shared-linux-computer.md](running-on-a-shared-linux-computer.md)
says how to install either way, run a long table as a batch job that
goes on where it stopped, choose the memory to ask for, and where to
keep the files; on a Linux older than glibc 2.28 neither way installs,
and that page says what to do.

**Then get the synthtwin bundle for your computer.** synthtwin is
installed from one file and nothing else (with the small package above,
from that file and the public Python index): an offline bundle, one per
kind of computer -- `synthtwin-<version>-macos_arm64.zip` for a Mac with
Apple silicon, `synthtwin-<version>-win_amd64.zip` for Windows,
`synthtwin-<version>-linux_x86_64.zip` for Linux. It holds every library
synthtwin needs for Python 3.11 to 3.14, each pinned to an exact version
and checked by its hash, the install script and a plain-words guide,
`INSTALL.txt`. Unzip it: it holds one folder of the same name, and you
install from that folder. It is never published on PyPI (the owner's
decision of 2026-10-20, plan P4-D416). The bundles are built and tested
by CI on every change, with the network denied. **[built]** Version
0.1.1's are on its release page,
<https://github.com/alfredocr05/synthtwin/releases/tag/v0.1.1>, beside
the small package and a `SHA256SUMS` file naming the SHA-256 of each
file: check the file you downloaded against it before you unzip it. A
person with access to the repository's CI can also take a bundle of a
later change from a CI run: on the run's page,
under Artifacts, `synthtwin-bundle-<platform>` holds the zip for 5 days
after the run. GitHub hands it over zipped once more, so unzip twice:
first the download, then the `synthtwin-<version>-<platform>.zip`
inside it. The same run makes the small package once, from the same
lock, installs it from the public Python index on a Linux of glibc 2.31
and Python 3.11.4 and runs the golden tests on it, and only then keeps
it, for 90 days, as the download `synthtwin-public-index`, with its
SHA-256 in that job's summary (zipped once more, as the bundles are). A copy of this repository is not a
bundle: the install script run in it says so and sends you here.

## Installing

**On a Windows computer without internet, the ready folder.** For a
protected Windows computer the same hash-checked offline bundle comes in
a second form: a ready-to-run folder that carries its own Python
(python.org's embeddable Python 3.14) with the locked libraries and
synthtwin already inside, unzipped and started by double-clicking
`START-HERE`, every file checked against its `SHA256SUMS` at every start
(a guard against damage and accidental change; the zip's own SHA-256,
checked with `Get-FileHash` before it is unzipped, covers the rest),
nothing installed and no administrator needed (plan P4-D483).
[docs/windows-install.md](windows-install.md) walks through it step
by step, from reading the memory in Task Manager to what may leave the
computer. CI builds it and rehearses it on a clean Windows runner with
the network refused (the workflow `windows-bundle.yml`), and only a
rehearsed zip is kept, for 90 days, as the download
`synthtwin-windows-ready` on that run's page, beside
`synthtwin-windows-fallback`: the Windows bundle below with python.org's
Python 3.14 installer. Until the SHA-256 of that Python's two files is
written into the project (`tools/bundle/windows_python.py`), both names
end in `-unpinned`: the Python was checked by its publisher's signatures
alone, and such a folder is not meant for a real table, so it is not
among version 0.1.1's files. Its first green run was on 2026-11-22 (run
45084859899).

Everywhere else the bundle installs with one command, typed in the
bundle's folder (`cd` into it first; `INSTALL.txt` in the bundle says
how, step by step).

On a Mac or Linux:

```
sh scripts/install.sh
```

On Windows, in Command Prompt:

```
scripts\install.bat
```

The script takes no folder and needs no internet. It finds a Python the
bundle serves, 3.11 to 3.14 -- the one you type first (`python3` or
`python`), then each of those versions by its own name, newest first,
so a Python 3.15 beside a 3.14 takes the 3.14, and only the usual
Python from python.org, not its free-threaded build -- and says in plain
words which Python to install if there is none; checks every file of the
bundle against the bundle's `SHA256SUMS`, every library against the
hashes `requirements-install.lock` pins, and that the bundle was made
for this computer -- its system, its chip and, on a Mac, its macOS
version -- and this Python, and that it holds every library this
computer needs, before it changes anything; makes a fresh private environment named
`.venv` inside the bundle's folder so nothing else on the computer
changes (an earlier one there is replaced, so every file in it is
checked again, and a package you installed into it yourself must be
installed again afterwards); installs the five libraries synthtwin
needs -- numpy, pandas, pyarrow, scipy and pyreadstat -- and synthtwin
itself from the bundle and nothing else; and ends by running `synthtwin doctor`
(below). It is a `.bat` file on Windows, not a PowerShell script,
because many managed computers refuse to run PowerShell scripts.

After the script, in the same window, and each time you open a new
terminal window to use synthtwin, switch its private environment on
first, in the bundle's folder:

```
source .venv/bin/activate
```

On Windows, in Command Prompt, that is `.venv\Scripts\activate`. Then
type the commands as this page writes them, starting with
`synthtwin profile my-table.csv`. The command synthtwin prints at the
end of a run is written the same way, so it works as printed in that
window. `python -m synthtwin` does exactly what `synthtwin` does, with
the same options and the same exit codes.

On Windows, synthtwin writes a path or a name that needs quote marks
between double quotes, which Command Prompt and PowerShell both read, so
`synthtwin generate "C:\Users\Ana Maria\clinic-profile.json"` works as
printed in either window. Where it shows a name between single quotes
instead, the line is written for PowerShell, because the name holds a
mark such as `$`, `!` or `%` that one of the two windows reads as its own: in
Command Prompt, type that name between double quotes, and where two
single quotes stand together inside it, type one: where it printed
`'Crohn''s $ score'`, type `"Crohn's $ score"`.

### Checking the computer: `synthtwin doctor`

`synthtwin doctor` prints one line per check: that Python is 3.11 or
later, that numpy, pandas, pyarrow, scipy and pyreadstat (which reads
SAS, Stata and SPSS files) can be loaded, each with the version
installed -- a library that is missing is named as missing, with what it
costs and how to put it back -- that the output folder takes a file, and this
computer's total memory. Named a table, as in
`synthtwin doctor my-table.csv`, it also weighs the file against that
memory: a table of plain text takes roughly ten times its size to read,
a guess from the size alone, and a workbook (`.xlsx`, `.xlsm`, `.xls`,
`.xlsb`, `.ods`) at about 632 MB whatever its size -- what a million
cells take -- since a packed file's size does not say how many cells it
holds (a larger sheet is read as far as the memory holds, about 500
bytes a cell); the line warns when that is more than half the memory. It
**never opens the table**; it asks the computer for the file's size and
nothing else. A check it could not make is marked `note` -- on Windows
the standard library cannot read the memory -- and is no failure. It
exits 0 when no check failed and 1 when any did, and each line marked
PROBLEM says what to do next. The output folder is the one
`--out-dir` names, else the table's folder, else the current folder; the
check writes a small test file there and removes it at once.

### What the install does, every file checked by hash

The bundle is made for a computer with no network at all. Its folder
holds `wheelhouse/` (every library file for Python 3.11 to 3.14 on that
kind of computer, and the synthtwin file itself),
`requirements-install.lock`, `scripts/`, `INSTALL.txt`, `LICENSE`,
`THIRD-PARTY-NOTICES.txt` (the libraries' own licences, gathered when
the bundle was built) and `SHA256SUMS`, the SHA-256 of every other file.
`scripts/check_bundle.py` checks them all first. The script then runs
exactly these two pip commands inside its private environment, which
you can also type yourself, then `synthtwin doctor`. It runs them with
this computer's own pip settings set aside (`--isolated`, and
`PIP_CONFIG_FILE` naming the null device), so a place to fetch from
named in a pip configuration file or a `PIP_` variable is not added to
the folder:

```
pip install --no-index --find-links wheelhouse \
    --require-hashes -r requirements-install.lock
pip install --no-index --no-deps wheelhouse/synthtwin-<version>-py3-none-any.whl
```

Both pip commands are barred from the network by `--no-index`, and the
first checks every hash. `--no-deps` on the second is what keeps the
verified versions in place. When a file is missing, pip stops, and so
does the script: there is no way round the bundle.

CI builds the bundle on each kind of computer's own runner, from the
lock with every hash checked, and installs it on a clean runner of each
under each Python, with the network denied, before it runs the golden
tests on what it installed -- the twin's bytes against the committed
reference vectors (plan P4-D416). The Linux bundle is installed once
more, both ways, inside a container whose system library is glibc 2.31
and whose Python is 3.11.4 (Debian 11, built like Ubuntu 20.04), the
oldest Linux the bundle is aimed at; the small package is installed
there from the public Python index, and a copy of it with one changed
byte is refused before anything is made.

Running `synthtwin` with no arguments prints the version and what the
tool can do today.

## License

MIT License. Copyright (c) 2026 Alfredo Camargo Rodrigues.

This work is released on the project owner's authority as non-commercial
research tooling (owner decision recorded 2026-08-07 in the Phase 0
plan). Contributions are accepted under the same license: inbound =
outbound MIT, no CLA. See `LICENSE` for the full text.

## Learn more

- `SECURITY.md` - the threat model, the offline guarantee and the exact
  scope of its automatic checks, every named residual risk, how an
  auditor verifies each layer, and which governance controls are active
  now, with the activation record of the controls applied at the
  visibility flip.
- `CONTRIBUTING.md` - the plan-first process and the standing rules every
  change must follow.
- `docs/plans/` - the written plans and their adversarial review record.
