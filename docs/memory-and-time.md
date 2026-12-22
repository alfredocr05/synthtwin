# synthtwin: memory and time for each table size

This page says how much memory and how many hours synthtwin needs for a
table of a given size, and what happens on a computer of 8, 16 or 24 GB.
Every number comes from invented tables; none comes from a real one.

## 1. In short

- synthtwin holds the table in the computer's memory while it works, so
  the memory it needs grows with the number of rows times the number of
  columns.
- Measured: an invented table of **2,000,000 rows by 50 columns** took
  **14 hours** for the whole journey and **3.9 GB** of memory at its
  highest step (release 36, on an Apple computer with 24 GB of memory).
- On a standard **8 GB** computer synthtwin holds up to about **2.2
  million rows of 50 columns**, and from about 1.3 million rows only with
  the other programs closed. A 16 GB computer holds about 4.9 million, a
  24 GB computer about 7.5 million (estimates; the first table of
  section 3 gives 20, 100 and 300 columns too).
- Before a run on a delimited file (CSV or text) synthtwin estimates
  what the table needs, what the computer has, and what will happen:
  **it fits**; **it fits only if other programs are closed**; or **it
  does not fit**. When the estimate does not fit, synthtwin stops before
  it starts, writes nothing, and says what to do instead (section 6).
  It is an estimate, not a promise: a workbook is not weighed, and on
  Windows, where synthtwin cannot read the memory, it says what to check
  and starts.

## 2. How to read the tables

- **Memory at the peak**: the most memory one step of the run needs.
  Where the size was measured, the measured figure comes first and the
  start check's figure follows in brackets.
- **Hours**: the whole journey -- describing the table, one round of
  answered questions, building the twin, checking it, and the five
  twin-versus-real checks -- on a recent Apple laptop. An office or
  virtual Windows computer may take one and a half to two and a half
  times as long (an assumption, not yet measured).
- **On 8 GB, on 16 GB, on 24 GB**: what synthtwin's own check says
  before the run on a computer with that much memory: *fits*, *close
  other programs* (it fits only with them closed), or *does not fit*
  (it stops before starting). The check lets one step take at most three
  quarters of the memory, and counts about 4 GB for the computer itself
  and the programs usually kept open beside a long run (a web browser,
  e-mail, an office program).
- **On a shared computer** (a notebook session, a batch job, a
  container) the check weighs the run against the memory this session
  or job may use, not against the whole computer, and lets one step take
  at most three quarters of it, as on a computer of that memory; the
  usual programs run outside the session's share, so there the check
  never says *close other programs*: a size the tables mark so for that
  much memory simply fits.
- **How we know**: MEASURED means the whole journey was run on an
  invented table of that size, on the date and release given. ESTIMATED
  means the figure is the start check's own, worked out from the
  measured sizes (the release named is the one whose check worked it
  out). The check adds a safety margin of a quarter to every
  memory figure, so it is higher than what a run usually uses (at
  2,000,000 rows by 50 columns: 5.4 GB said, 3.9 GB used). Its hours
  err on the long side too: by about half at middling sizes (250,000
  rows of 50 columns: 2.3 hours said, where the sizes measured beside it
  put about 1.5), and by up to several times on wide tables (100 columns
  and more).

The 50-column measurements are of one invented table with a person key
(about five rows a person), visit start and end times, yes/no flags,
labels, numbers that depend on one another, two short notes and a record
number on every row.

## 3. The tables

<!-- MEMORY TABLES BEGIN -->

### The largest table each computer holds

The most rows the start check lets start, by the number of columns (ordinary cells; ESTIMATED 2026-12-02, release 40). On 8 GB the first figure is the most that fits with other programs open, the second the most that fits once they are closed.

| Columns | On 8 GB | On 16 GB | On 24 GB |
| ---: | --- | --- | --- |
| 20 | 3.4 million; 5.6 million with other programs closed | 12.0 million | 18.0 million |
| 50 | 1.3 million; 2.2 million with other programs closed | 4.9 million | 7.5 million |
| 100 | 680,000; 1.1 million with other programs closed | 2.4 million | 3.7 million |
| 300 | 190,000; 360,000 with other programs closed | 800,000 | 1.2 million |

### Tables of 20 columns

| Rows | Memory at the peak | Hours | On 8 GB | On 16 GB | On 24 GB | How we know |
| ---: | --- | ---: | --- | --- | --- | --- |
| 20,000 | 0.3 GB (check: 0.5 GB) | 2 min | fits | fits | fits | MEASURED 2026-11-30, release 38 |
| 100,000 | 1.1 GB | 21 min | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 250,000 | 2.0 GB | 47 min | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 500,000 | 2.0 GB | 1.4 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 1,000,000 | 2.0 GB | 2.7 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 2,000,000 | 2.7 GB | 5.3 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 4,000,000 | 4.5 GB | 12 | close other programs | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 6,000,000 | 6.3 GB | 18 | does not fit | fits | fits | ESTIMATED 2026-12-02, release 40 |

### Tables of 50 columns

| Rows | Memory at the peak | Hours | On 8 GB | On 16 GB | On 24 GB | How we know |
| ---: | --- | ---: | --- | --- | --- | --- |
| 20,000 | 0.5 GB (check: 0.8 GB) | 7 min | fits | fits | fits | MEASURED 2026-11-30, release 38 |
| 100,000 | 0.8 GB (check: 1.3 GB) | 35 min | fits | fits | fits | MEASURED 2026-11-26, release 36 |
| 250,000 | 2.2 GB | 2.3 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 500,000 | 1.4 GB (check: 2.2 GB) | 2.7 | fits | fits | fits | MEASURED 2026-11-26, release 36 |
| 1,000,000 | 3.1 GB | 7.1 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 2,000,000 | 3.9 GB (check: 5.4 GB) | 14 | close other programs | fits | fits | MEASURED 2026-11-28, release 36 |
| 4,000,000 | 9.9 GB | 29 | does not fit | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 6,000,000 | 14.5 GB | 46 | does not fit | does not fit | fits | ESTIMATED 2026-12-02, release 40 |

### Tables of 100 columns

| Rows | Memory at the peak | Hours | On 8 GB | On 16 GB | On 24 GB | How we know |
| ---: | --- | ---: | --- | --- | --- | --- |
| 20,000 | 1.0 GB | 37 min | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 100,000 | 1.5 GB | 2.9 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 250,000 | 2.6 GB | 6.6 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 500,000 | 3.2 GB | 11 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 1,000,000 | 5.4 GB | 19 | close other programs | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 2,000,000 | 10.0 GB | 35 | does not fit | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 4,000,000 | 19.1 GB | 74 | does not fit | does not fit | does not fit | ESTIMATED 2026-12-02, release 40 |
| 6,000,000 | 28.2 GB | 116 | does not fit | does not fit | does not fit | ESTIMATED 2026-12-02, release 40 |

### Tables of 300 columns

| Rows | Memory at the peak | Hours | On 8 GB | On 16 GB | On 24 GB | How we know |
| ---: | --- | ---: | --- | --- | --- | --- |
| 20,000 | 1.6 GB | 3.7 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 100,000 | 2.5 GB | 19 | fits | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 250,000 | 4.5 GB | 41 | close other programs | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 500,000 | 7.9 GB | 59 | does not fit | fits | fits | ESTIMATED 2026-12-02, release 40 |
| 1,000,000 | 14.7 GB | 95 | does not fit | does not fit | fits | ESTIMATED 2026-12-02, release 40 |
| 2,000,000 | 28.3 GB | 168 | does not fit | does not fit | does not fit | ESTIMATED 2026-12-02, release 40 |
| 4,000,000 | 55.6 GB | 339 | does not fit | does not fit | does not fit | ESTIMATED 2026-12-02, release 40 |
| 6,000,000 | 82.8 GB | 520 | does not fit | does not fit | does not fit | ESTIMATED 2026-12-02, release 40 |

### Other tables measured

| Rows | Columns | Cells | Memory at the peak | Hours | How we know |
| ---: | ---: | --- | --- | ---: | --- |
| 50,000 | 50 | ordinary | 0.7 GB | 17 min | MEASURED 2026-11-26, release 36 |
| 200,000 | 50 | ordinary | 1.4 GB | 1.2 | MEASURED 2026-11-26, release 36 |
| 20,000 | 150 | ordinary | 0.6 GB | 1.2 | MEASURED 2026-11-26, release 36 |

<!-- MEMORY TABLES END -->

## 4. A rule of thumb

- **Tall tables (up to about 100 columns).** The heaviest step is
  usually building the twin, which holds every cell of the twin at once:
  about **40 bytes for each row of each column**, plus about half a
  gigabyte. 2,000,000 rows by 50 columns is 100 million cells: 100
  million times 40 bytes is 4 GB (measured: 3.9 GB).
- **Wide tables (100 columns and more).** Describing the table weighs
  every column against the others on at most 200,000 of its rows, and
  holds about **60 bytes for each of those rows of each column** (57
  measured at 300 columns). 300 columns: 200,000 rows times 300 columns
  times 60 bytes is about 3.6 GB for that part, however many rows the
  table has past 200,000.
- **Time.** The whole journey takes about **half a millisecond for each
  cell** on a recent Apple laptop: about 7 million cells an hour, so
  100 million cells take about 14 hours. Time grows about in step with
  the rows; with the columns it grows faster on wide tables, because
  each column is weighed against the others.
- synthtwin's start check adds a quarter to its memory figures for
  safety, so expect the check to say somewhat more than these.

## 5. What makes a table heavier than its size suggests

- **Columns where nearly every row holds a different value**: readings
  to many decimals, times to the second, record numbers. A value that
  repeats is held once; a value of its own on every row is held once a
  row, at about 50 bytes plus its length. The start check's figures for
  2,000,000 rows by 50 columns: 5.4 GB with ordinary cells, about 9.5 GB
  when half of the columns are readings to six decimals -- past what an
  8 GB computer can give.
- **Long text** (notes, comments): every character is held, one byte for
  a plain letter and two to four for an accented letter or another
  alphabet.
- **Each person's rows typed by a key** (an item name, a test name):
  such a table is read as text on up to 250,000 rows while it is
  described.
- synthtwin reads the first lines of the file to see these things. A
  sorted file's first lines may not show all of them; where they could
  change the answer, synthtwin says before the run that it **may not
  fit**, how much it could need, and how to stop it.

## 6. When it does not fit

synthtwin says so before anything is written, with the numbers: what
the table needs, what this computer has, how much is missing, and how
long the run would take. Then:

- **A computer with more memory.** The message names the least memory
  that holds the run and the size computers are sold with (for example
  16 GB).
- **Fewer columns in this run.** Keep only the columns your analysis
  needs, saved as a table of their own, and describe that; the message
  says how many of the table's columns fit at its number of rows.
- **Close other programs** when the message says the run fits only with
  them closed, and keep them closed until it ends.
- **A random sample of the rows** -- not the first rows, which describe
  only one part of a sorted table. The twin then has the sample's number
  of rows.
- **A low-memory mode**, which would read the table from the disk in
  pieces, is planned but **does not exist yet**, and no date is promised
  for it. Today no setting makes a run fit a computer that is too small.

**On Windows** synthtwin cannot read how much memory the computer has.
To see it, open Settings, then System, then About, and read Installed
RAM. Before a run that an 8 GB computer could not hold with its programs
open, synthtwin says what a computer of 8, 16, 24 GB or more would do
with it, and below which memory to stop.

## 7. How the numbers were measured

Each step ran on its own (describing, the round of answers, building
the twin, checking it, the five checks), and its peak is the most memory
the computer reported in use for it. The tables were invented by
synthtwin's own measuring tools from fixed starting numbers. The
measured sizes are re-run on later releases, and this page is rewritten
from those runs; a size not yet measured stays ESTIMATED until it is.
