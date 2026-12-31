# STATE — read this first

**One page, kept current, for whoever picks this up next.** Everything
here is a fact about *right now*. History lives in `CHANGELOG.md`, the
phase plans, `git log` and, up to version 0.1.0 in full,
`docs/plans/state-record-0.1.0.md`.

**The rule that keeps it true: this file moves in the same commit as the
work it describes.** A landing that does not update it is not finished.

**And the rule that keeps it SHORT.** A landing adds nothing to this
page except by changing a fact already stated here; what it DID belongs
in `CHANGELOG.md`. The page once reached 3,814 lines, and at that size no
session read it. A test holds it to 160 lines.

**One fact, one place.** State a fact where it is measured and point at
it from everywhere else.

## THE TWIN, DEFINED (owner, 2026-09-12)

> **At the population level the twin is identical to the real table.
> None of its rows is a real row. And the description needed to build
> that population reveals nothing about any individual.**

**His three principles, in this order** (2026-12-24): HIPAA holds; code
developed on the twin runs unchanged on the real table; statistical
results on the twin are as reliable as on the original. In the files and
on the screen, no sentence carries a count a key withholds.

**Out of scope, permanently:** joins. Several rows per patient is not a
join and is in scope, first in line.

## Where the work is

| | |
|---|---|
| version | **0.1.1**, for release on 2026-12-31 (tag `v0.1.1`) |
| branch | `main`, by pull request only, each merged once `gate` is green |
| suite | 28,589 collected by `pytest --collect-only` over the whole tree |
| KPIs | 318 entries of `tests/kpi/ledger.json`, 37 headlines |
| checks | `ruff check .`, `mypy --strict src/`, the offline import scan, the provenance check, the decontamination scan, the signed attestation, the disposition seal |
| CI | on every pull request, Python 3.11 to 3.14 on Linux and Windows, and the short Mac jobs; the five long Mac parts of the suite once a week, by hand, and on `main`'s commit before each release tag (plan P4-D613) |
| review | ONE outside round per landing; every item is fixed, and the fixes are not sent back (owner, 2026-09-12) |

## What is being built, in order

| version | what | state |
|---|---|---|
| 0.1.0 | the first release: description, inside record, twin, checks | published 2026-12-22 |
| 0.1.1 | the repairs that using 0.1.0 on public and invented tables showed, the last of them a treatment's change over the visits (P4-D926) and two numbers measured on different days (P4-D925); and the list that guards what is achieved | for release on 2026-12-31 |
| 0.1.2 | the rows of one patient and one stay as in the real table: how many, in which order, which belong together | design under measurement |
| 0.1.3 | laboratory results as one draw: the tests ordered together, their values together | planned |
| 0.2 | very large tables, measured time and memory, a comparison with other tools | planned |

**A version that lowers a result an earlier one reached is not
released.** Each is held against 0.1.0 on public and invented tables, ten
twins of each: what 0.1.0 has right in nine of ten stays right in eight
of ten. A gain bought with a loss is the owner's decision, with both
numbers before him.

## What the owner has decided, and must not be re-asked

The words, dates and plan numbers stand in `docs/plans/state-record-0.1.0.md`.

- Both goals are mandatory, HIPAA before both; ease of use before speed.
- The only privacy concern is a HIPAA violation, not a reader who tries
  to rebuild the data. The description stays inside; the twin goes out.
- The smallest group is 11, may be raised and never lowered. The floor
  counts rows; the least size of a table counts people. A table of fewer
  than 20,000 rows, or of fewer than 1,000 people where one has several
  rows, is refused.
- The twin writes everything as the source wrote it: dates, numbers,
  spellings, the file's own form. CSV and Excel are the formats asked for.
- A code that is not an identifier, held by fewer than 11 patients, may
  stand in the twin and is not a limit. Names, dates, record numbers,
  addresses and free text keep their protection.
- An age over 89 is written 90, meaning "90 or older". A birth keeps its
  year alone; every other date keeps its month, weekday and clock, the
  day of the month made up.
- No question about a column is answered by the tool, and none by Enter.
  A question is about the data, never about the analysis planned.
- Memory may grow with the table; time grows in step with the rows.
- No screen: synthtwin runs in the terminal, in a physician's words.
- Releases are signed tags and a GitHub page of files, never PyPI.
- An improvement serves every health table, not the one it was found on.

## What is broken right now

- What a person using the released version must know: the end of its
  release page on GitHub, "Known faults", each with its way round, and the
  manual's section on limits.
- Every open item with its measure: `tests/kpi/ledger.json`, status
  `open`, each held at a ceiling so that it cannot get worse unseen.
- What was open at 0.1.0, one by one: `docs/plans/state-record-0.1.0.md`.

## The rules an assistant breaks first here

1. **Never change the decontamination scanner to make text pass**:
   change the text. A file not staged is not scanned.
2. **The generator never reads a table.** Only the profiler and the
   validator open one. No test helper crosses that line.
3. **Every published sentence is an enumerated form**, not a string
   written at the call site. Check `taxonomy.NOTE_ARITY`.
4. **A closed enumeration is stated in up to eight places.** Adding a
   role or a settings key means finding all of them.
5. **Never close a residual on a reading.** Build the column it
   describes and run it.
6. **Grow a list with `x += [item]`, never `x = x + [item]`.** The
   scanner forbids `.append`.
7. **Run the guards AFTER `git add`**, then the seal LAST, then ONE full
   suite.
8. **A branch is not done until the WHOLE suite has run on it.**
9. **A test opens no process pool, no thread pool that takes a socket,
   and no socket**, and a number the machine decides is judged only on
   the quiet reference machine (`kpi_rules.on_a_runner`).
10. **Judge a repair as a stranger would**, on tables it was not made on,
    and ask of it what no measure asks yet.

## Already tried here, and it does not work

- A pronoun cannot be resolved by a regular expression: make the prose
  NAME the thing. Widening a ban's noun list reports honest prose.
- A guard that passes is not a guard: break the code and see it red.
- Where a review names one site, there are usually two or three.
- A git worktree has no `.venv`: set `PYTHONPATH=<worktree>/src`.
- A test that fails after a ruling is not fixed by copying the new output
  into it: derive the number from the rule.
- Measure a ruling against the suite before building it.

## Where the detail lives

| you want | read |
|---|---|
| the principles and the honest limits | `CLAUDE.md` |
| what the reviewer holds this to | `AGENTS.md` |
| how a person uses it | `docs/MANUAL.md` |
| what a description may contain | `docs/spec/profile-contract-v6.md`; where it and the code differ, the code is right |
| what changed, in order | `CHANGELOG.md` |
| what must still hold, measured | `tests/kpi/ledger.json` and `tools/measurements/kpi_run.py` |
| every decision with its reasons | `docs/plans/phase-4-columns.md` |
| this page as it stood at 0.1.0 | `docs/plans/state-record-0.1.0.md` |
| the project in plain language | `STATUS.md` |

The docstrings are the specification and the tests are the other half:
when you would have written a contract clause, write a test.
