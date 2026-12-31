# synthtwin: checklist for the first run on a real table

One page for the first time synthtwin is run on a real clinical table
inside a protected data area: a shared research computer, a notebook
service with a terminal or a batch scheduler, where the table may be
read and from which nothing leaves without approval. Print it, tick each
line, sign it and keep it with the study's records. The manual,
`MANUAL.md` beside this page, says how to do each step.

**Who is who.** *The investigator* holds the table and runs synthtwin.
*The approver* is whoever the institution names to approve data leaving
the protected area (a data steward, a privacy office or an honest
broker). *The staff* look after the shared computer. *The security
office* is whoever the institution names to review research computing
on sensitive data (often research computing, information security or a
research compliance office).

## Access and approvals, before anything is installed

- [ ] An account on the shared computer, requested and granted (a
      sponsor's approval where the institution asks for one), and the
      institution's own sign-in, with its second step, working.
- [ ] A protected storage area for the study, granted to the
      investigator, reachable from the computer synthtwin will run on
      (from the notebook service, the batch computers or both), and the
      table placed there by whoever releases the data.
- [ ] The security office consulted, where the institution asks for a
      consultation before identifiable health data is used on this
      computer; and, where it asks for one, a security plan for the
      study that names the storage area, the computer and the analysis
      software (synthtwin and the libraries its lock pins: numpy,
      pandas, pyarrow, scipy and pyreadstat, and the three they need,
      narwhals, python-dateutil and six; on Windows tzdata too).
- [ ] Asked and answered in writing: how programs may come into the
      protected area (whether downloads from the public Python index are
      allowed there, for synthtwin's small package and its libraries, or
      the whole bundle must be carried in;
      `running-on-a-shared-linux-computer.md`, section 3), whether a
      program needs a review before it runs on the data, and who reviews
      it.
- [ ] Asked and answered in writing: how files leave the protected area
      (the route, who reviews each file before it leaves, how long that
      takes), and where a file may be written while the run reads the
      table (only inside the protected area, or also the home folder).
- [ ] The approver has decided, in writing, how the twin will be
      reviewed before it leaves: who reads it, what they are shown (the
      twin, its report and, inside the protected area, the checks'
      report and this checklist), and whether and where the twin may then
      be used -- an AI assistant included. The institution's rules for
      material derived from real data decide this, not the word
      "synthetic".

## Before the run

- [ ] The study's approval covers running synthtwin on this table
      inside the protected area, and names who approves a twin leaving
      it.
- [ ] The approver has read the manual's section 6, "What may leave the
      protected computer", and agreed that at most the twin and its
      report may leave, after the five checks pass.
- [ ] The staff have answered: the Linux system library's version
      (`ldd --version`: 2.28 or later); a Python 3.11 to 3.14 on the
      notebook service and on the batch computers; the memory and hours
      one session and one batch job may have, and whether an idle
      session ends; which folders are kept and which are cleared;
      whether the home folder is a network drive, and whether a private
      folder on the computer's own disk can be had.
- [ ] The small package or the bundle came in by the institution's own
      route, and its SHA-256 was checked inside (`sha256sum`) against the
      one published beside it.
- [ ] The table is the final analysis table, one file, with at least
      20,000 rows (and 1,000 patients where patients have several rows),
      as a CSV file or an Excel workbook, with no row of totals or note
      under it, in a folder that is kept inside the protected area.
- [ ] The table is prepared as the manual says in section 2, "Prepare your
      table": sorted by patient and time, the numbers of the analysis in
      columns of their own and not in notes, times typed with their colon,
      postal codes under a name that says so.
- [ ] Written down: the name of the column that says which patient a row
      belongs to, the one that numbers a stay or a visit where the table
      has one, and the columns of other record numbers and of codes (they
      are named with `--person`, `--stay`, `--identifier` and `--code`).
- [ ] synthtwin's private folder is inside the protected area, kept, and
      yours alone (`chmod 700`); on the computer's own disk where one can
      be had (`XDG_DATA_HOME`, manual section 4).
- [ ] `synthtwin doctor my-table.csv`: every check passed, and every
      `note` read.
- [ ] The memory and hours to ask for are read from `memory-and-time.md`,
      from `running-on-a-shared-linux-computer.md` section 6 or from the
      first lines of the job script, and a session or job of that size is
      booked: on a notebook service, the memory chosen when the session
      starts (at least 16 GB), and `synthtwin doctor` names that figure.
- [ ] For a run longer than the notebook service's idle limit: the times
      to come back to the page are written down, and no planned
      maintenance of the service falls inside the run.

## During the run

- [ ] **No file synthtwin writes is moved, renamed or copied until the
      whole run has finished: the twin built and checked.** A
      description moved, renamed or copied before the twin is built no
      longer finds synthtwin's private record, so the twin loses every
      relation the inside record carries (it keeps only the tables of
      counts the description publishes) and writes birth dates and other
      hidden dates in years no date of your table takes.
- [ ] `synthtwin twin` at a terminal for a smaller table; for a larger
      one the journey helper (in a notebook terminal with `--background`)
      or a batch job, with the patient column named
      (`-- --person patient_no`). The journey helper and the batch
      job take a CSV file: for a table kept as an Excel workbook, use
      `synthtwin twin` at a terminal.
- [ ] Every question answered by the investigator, each answer typed
      (Enter alone answers nothing); where unsure about a column that
      may point to a patient, its "not sure" answer keeps it hidden.
- [ ] Every warning on the screen read and its precaution taken (a
      network drive, close other programs, may not fit).
- [ ] Noted: the date, the version synthtwin prints on its first line,
      each command typed, the seed, and each step's last lines.
- [ ] A journey or batch job that stopped is started again by the same
      line; a `synthtwin twin` run that stopped is started again with
      `--replace` added. No file synthtwin wrote is edited by hand but
      the questions file, where answers are written beside `your_answer`.

## After the run

- [ ] The twin's report is read: its first line is "THIS TWIN WAS
      DRAWN FROM THE INSIDE RECORD" (if it is not, the twin carries no
      relation between columns beyond the tables of counts the
      description publishes: build it again where the description was
      written), the columns drawn from the inside record, the columns
      made up, and what is held only approximately.
- [ ] Every caution on the screen is read and its fix taken: above all
      "nobody has said whether it names the patient" and the hidden
      dates "made up in years no date of your table takes".
- [ ] The run's last block, "MADE-UP COLUMNS", is read where the run
      prints it (without it, the made-up columns are only ID numbers,
      free text and the like, which the twin's report names column by
      column): no
      column the planned analysis rests on is among the made-up ones, or
      its question is answered as the block says and the twin made again.
- [ ] The quality report's missed lines are read, and none touches the
      planned analysis (or each is noted here). A questionnaire total
      repeated over a visit's rows shows a few of its counts missed by
      design (manual, section 4).
- [ ] The planned analysis is held against the manual's section 9, "What
      a twin can and cannot tell you": what it rests on that the twin
      does not yet carry is written down here, to be checked on the real
      table.
- [ ] `synthtwin check my-table.csv` ends `RESULT: PASS`. After a
      `RESULT: FAIL`, do what the screen says (usually one more twin with
      another seed); if the same check fails again, nothing leaves and
      the project is told which check failed.
- [ ] The checks' report and this checklist are kept inside, with the
      study's records.

## What to copy out, and what never

| May leave, once the approver signs | Never leaves |
| --- | --- |
| The twin, `my-table-twin.csv` (or the twin file of the table's kind) | The table, and any part, sample or copy of it |
| The twin's report, `my-table-twin-report.txt` | The description (`my-table-profile.json`), its summary (`my-table-profile.txt`), the questions file, the quality report and the checks' report |
| | Any log of the screen (`journey.log`, the journey's `.journey` folder, a batch job's log): it repeats the summary's real labels and counts |
| | synthtwin's private folder: the inside record, the private reports, the key and the record of earlier descriptions |

All six files a full run leaves -- the description, the plain-language
summary beside it, the questions file, the twin, the twin's report and
the quality report -- carry facts computed from the real table, so the
institution's rules for real-derived material apply to all six, the two
that may leave included. synthtwin offers no formal privacy guarantee.
Its handling is Safe Harbor-informed, not the Safe Harbor method: a date
drawn from the inside record keeps its real month, so whether the twin
may leave is the approver's decision.

## Who signs what

| What is signed | Who signs | Name, date, signature |
| --- | --- | --- |
| The run was made as above; the questions were answered; `RESULT: PASS`; only the twin and its report are asked to leave | The investigator | |
| The twin and its report may leave the protected area, to (where), for (what use) | The approver | |
| The code written on the twin was run on the real table inside the protected area, and only results the approval allows left it | The investigator | |
