# synthtwin

**Write your analysis on made-up patients. Run it, unchanged, on the real ones.**

synthtwin is a free program for clinicians and researchers who work with patient data that must not leave a protected computer. It reads one table of health data and makes a **synthetic twin**: a table with the same columns and the same number of rows, filled with made-up patients.

Everything happens on your own computer. Once installed, synthtwin does not use the internet, and it sends nothing to anyone.

## Why use it

You have a table of real patients, and you want help with the analysis from a colleague, a statistician or an AI assistant. You cannot show them the table. You can show them the twin, once your institution agrees.

1. **Make the twin** on the protected computer that holds the real table.
2. **Write and test the analysis** on the twin, wherever you like to work.
3. **Run the same analysis on the real table,** back on the protected computer. It is meant to run unchanged, but a step can still fail there, so check it when you run it.

The result you report always comes from the real table, never from the twin.

## An example

Your table has 40,000 operations, with age, type of surgery, medicines, blood pressure and complications. In the twin, if older patients have more complications in your table, they usually do too. But no row is copied from your table. A made-up row can still happen to match a real one.

## How close is the twin to the real table?

We test synthtwin on public health tables. We run the same analyses on the real table and on its twin, and count how often both lead to the same conclusion.

| Compared with the real table | Same conclusion |
| --- | --- |
| A twin made by version 0.1.1 | 57 of 100 results |
| A twin made by version 0.1.0 | 54 of 100 results |
| Two random halves of the real table, compared with each other | 85 of 100 results |

These are the same 627 results, on 14 public tables. Each version made ten twins of each table. (The page of version 0.1.0 says 64 of 100. That was an earlier count, on another set of tables and results.) The last line is the fair yardstick: even real patients do not agree perfectly with other real patients.

- **It works best** for tables with one row per patient or per operation: 86 of 100 results (the two halves: 97).
- **It works less well** for tables with many rows per patient, such as laboratory results, medicines or repeated visits: 47 of 100 results (the two halves: 81).

**So use the twin to write and test your analysis, not to draw conclusions.**

## How are patients protected?

- **Names, record numbers, addresses, phone numbers** and the other identifiers on the Safe Harbor list of the HIPAA rules are made up, wherever synthtwin recognizes them or you point them out.
- **Dates** of visits, operations and results keep the months and weekdays of your table; the day of the month is made up. Birth dates keep only the years. The Safe Harbor rule would take out the months too, so a twin is not de-identified by that rule.
- **Ages of 90 or more** are put into one group.
- **What fewer than 11 patients share** is treated with special care. By default, rare names and typed remarks are not shown as they are. A medicine or diagnosis code can still appear even if only a few patients have it.
- **If synthtwin is not sure about a column, it asks you.** It never answers for you.
- **A final check compares the twin with the real table.** If it finds something that points to a real patient, it tells you not to share the twin.

No program can promise perfect protection, and the final check does not see everything. Look at the twin yourself before you share it, above all at typed remarks. Your institution decides whether it may leave.

## What you need

- **A table** saved as a CSV or Excel file, with at least 20,000 rows. If patients have several rows, you also need at least 1,000 patients.
- **A computer:** a Mac with an Apple chip (M1 or later), or a Windows or Linux computer with an Intel or AMD chip.
- **Python 3.11 to 3.14,** a free program that your IT staff can install.
- **Someone who knows the data,** to answer the questions about its columns.

## How to start

1. **Download.** Go to the [release page](https://github.com/alfredocr05/synthtwin/releases) and choose the file for your computer.
2. **Install.** Follow the [manual](docs/MANUAL.md), or give it to your IT staff.
3. **Make the twin.** Does your table hold typed notes, times, scores or postal codes? Then read [this page of the manual](docs/MANUAL.md#prepare-your-table-notes-times-scores-postal-codes) first. Open the computer's terminal, a window where you type commands. Switch synthtwin on, as the manual shows, and type this line with the place of your own table:

   ```
   synthtwin twin /full/path/to/my-table.csv
   ```

   synthtwin asks about your columns in everyday words. Type an answer to each question; pressing Enter alone answers nothing.
4. **Check the twin:**

   ```
   synthtwin check /full/path/to/my-table.csv
   ```

   At the end it says `RESULT: PASS` or `RESULT: FAIL`.
5. **After a `PASS`, ask your institution.** Only two files are meant to leave the protected computer: the twin and its report.

A table of 20,000 rows and 20 columns takes about 2 minutes on a recent laptop. A table of 2 million rows and 50 columns takes about 14 hours.

**Before your first real table,** go through the [checklist for the first run](docs/FIRST-RUN-CHECKLIST.md).

## What it cannot do yet

- **It handles one table at a time,** not several linked tables.
- **Changes over the calendar,** such as a practice that changes from one year to the next, do not appear.
- **In a column with more than 30 different names,** the rarer names lose their links to other columns.
- **It is a young program,** tested on public and invented tables.

The manual lists the [known limits](docs/MANUAL.md#10-known-limits-of-version-011).

## Questions

**Does anyone else see my data?** No. The program reads your table on your own computer and sends nothing out.

**Is a twin the same as de-identified data?** No. Removing names leaves real patients in the table. A twin is filled with made-up patients, but it is worked out from your real table, so your institution's rules still apply to it.

**Can I publish a result from the twin?** No. Run the analysis on the real table and publish that result.

**Do I need to know how to program?** Not to make a twin: you type one line to make it and one line to check it, and you answer questions. The analysis itself can be written by you, a statistician or an AI assistant.

## More to read

- [Manual](docs/MANUAL.md): every step and every question.
- [What changed in each version](CHANGELOG.md).
- [Technical description](docs/TECHNICAL.md) and [security](SECURITY.md): for IT staff, statisticians and reviewers.

Free to use under the [MIT license](LICENSE). Made by Alfredo Camargo Rodrigues.
