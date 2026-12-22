# CLAUDE.md - synthtwin implementer brief

This is the canonical brief for the implementing agent. It lives in the
repository and replaces the earlier private parent-folder brief.
Historical note: the project's working name changed to `synthtwin` before
the first commit, after the original name was found taken on PyPI; older
private planning documents may use the previous name.

> **Before doing anything else, read `docs/STATE.md`.** This brief says
> what the project IS and what it is held to; it deliberately says
> nothing about what is half-built this week, because a charter that
> tracked the working state would go stale every day. `docs/STATE.md`
> is the one page that does track it: where the work stands, what the
> owner has already decided and must not be re-asked, what is waiting
> on them, and what is broken right now. It moves in the same commit as
> the work it describes, so a landing that leaves it untouched is not
> finished.
>
> **And it stays ONE PAGE.** It reached 3,814 lines by gaining a
> section per landing, and at that size no session read it — so every
> session re-measured the project from scratch, which is the failure
> the page exists to prevent. A landing adds nothing to it except by
> changing a fact already stated there. What a landing DID belongs in
> `CHANGELOG.md`; why it was allowed belongs in the phase plan.

## The goal

Researchers who hold sensitive tabular data cannot paste it into an AI
assistant, and often cannot move it off a compliant machine at all.
synthtwin gives them a synthetic twin of their table: the same columns,
the same types, and the same published behaviour of each column on its
own - the same distributions, the same counts, the same amount of
missing data column by column - built from a description of that table
rather than from its rows. They develop their analysis with AI
assistance on the twin, freely and quickly, then run the finished code
on the real data inside their compliant environment.

**What the twin carries today, stated before any other sentence claims
more or less.** The twin reproduces the facts the profile publishes
about each column, and the relations between columns come from the
inside record: a model of the table fitted on its rows, holding none of
them, that `synthtwin profile` writes in a private folder on the
computer that holds the table and that `synthtwin generate` draws the
twin from there (plans P4-D495 to P4-D504). A twin drawn from it carries
how a number or a label depends on the columns before it, which cells
are empty together and, where a column names the person, each person's
rows in order with their dates as one timeline, each person's number of
rows with the person's values drawn knowing it, and part of their
repeated readings' own level and slope -- on a table of one test a row,
part of each test's tie to the person's facts and other tests, over the
table's own time column (plan P4-D604); where a person answers that a
column numbers a stay, a visit or an operation of the patient, each
stay's rows together inside its patient, the stay's own facts one value
a stay (plan P4-D608); a label whose description the patient layer
empties kept at its real counts and repeated inside each patient as the
real patients repeat it (plan P4-D609); each date it draws, in any
spelling the tool reads, keeps the real month, weekday and time of day
and its order and spacing within the row, with the day of the month
made up (plan P4-D605), two clocked times of one day keep their real
interval and a stored length of stay is placed on its dates where the
drawn dates leave room; and a number column's filler (`9999999` for
"not reported") is written as the source writes it where 11 rows or
more hold it (plan P4-D610). Identifiers
are made up and carry no relation. The relations are approximate and
the twin can show one the real table does not have, so any effect the
twin shows is checked on the real table. A twin built from the
description alone - where no inside record stands beside it - carries
nothing between columns beyond the floored tables of counts the profile
publishes (the chain). No sentence in this repository may say or imply
more than this, or less.

What the goal sentence may and may not claim about rows is fixed under
"Honest limits" below: it is a claim about where the twin's values come
from, not a promise that no twin row can equal a real one.

## The six principles

1. **Open source by commitment; open by default in the code.** There is
   no private core: every line of the product lives in this repository,
   and nothing here depends on anything a contributor cannot see. The
   repository goes public at Phase 3's visibility flip - the owner
   decision recorded in the Phase 3 plan, executed the moment that plan
   landed - so every line IS read by strangers; write it that way. The
   controls that required a public repository are applied at the flip
   and recorded in SECURITY.md's activation record.
2. **Zero-code UX.** A researcher who has never programmed can run the
   whole workflow. No configuration files to hand-write, no flags that
   require reading source, and every message written for a human.
3. **Secure by architecture, fully offline.** The product code contains
   no construct that initiates network I/O, no subprocess execution, no
   native-code call of its own (no ctypes, no cffi), and no dynamic code
   loading or code generated at run time - except the one audited
   module, the polish kernel, which numba compiles in memory from that
   module's own source under the CI gate of plan P4-D409 part 4. The
   libraries' own compiled code enters only under the dependency
   protocol below, pinned by exact version and hash in the offline
   bundle. The product accepts only local filesystem paths and is fully
   functional air-gapped. This is enforced by the layered checks in the
   Phase 0 plan (D6) and the offline scanner's zones and argument rules
   (P4-D409, P4-D410), not merely promised.
4. **Decontaminated.** No trace of the private prototype study's
   vocabulary, enforced by the hashed decontamination manifest in
   `tools/decontamination` and the process in the Phase 0 plan. Do not
   enumerate, hint at, or paraphrase the private vocabulary anywhere -
   in code, comments, tests, docs, commit messages, or branch names. If
   the scanner flags text you wrote, change the text; never change the
   scanner to make it pass.
5. **Comprehensive column handling.** Every column in the user's table
   is either handled correctly by an appropriate type path or declined
   with a plain-language explanation. Columns are never silently
   dropped, silently miscast, or silently approximated.
6. **Statistical fidelity is the product, and so is an honest account
   of its bounds.** The twin is only worth using if code developed
   against it runs unchanged and meaningfully on the real table. A twin
   that misstates what it carries fails the product's one job even when
   nothing crashes - and a sentence claiming more than the built phase
   carries fails it the same way, because the reader acts on the
   sentence. What each phase carries is stated plainly, and what it
   does not carry is stated beside it.

## The outputs, and which of them exist today

Built now, by the three commands that exist (and `synthtwin twin`, which
runs those three in one command and one folder, plan P4-D460):

1. **The synthetic twin table** - same shape and the same published
   behaviour column by column, with the relations between columns the
   inside record carries, every cell derived from the profile, the
   inside record and the seed rather than taken from the table. Written
   by `synthtwin generate`.
2. **The schema description** - columns, detected types, and how each
   was handled: the profile document itself and the plain-language
   summary beside it. Written by `synthtwin profile`.
2b. **The questions file** - written by `synthtwin profile` on every
   run, beside the description. It names the columns whose reading the
   values cannot settle, says what was SEEN in each and what each was
   read as, and offers the answers a person may give with what each
   would publish. It carries no value of the table. Filled in and
   handed back with `--answers`, each answer becomes the declaration it
   stands for, and the settings block records it as one (amendment
   A-P4-58). It is not a fourth output kind: it is how principle 2's
   promise -- that somebody who has never programmed can run the whole
   workflow -- is kept for the one thing no rule may decide.
3. **The generation report** - written beside every twin, saying which
   published facts the twin holds exactly, which it holds only
   approximately with the achieved value printed beside the published
   one, and which it does not hold at all. It passes no verdict of its
   own and says so, and it ends by teaching the command that produces
   one.
4. **The plain-language quality report** - written by `synthtwin
   validate`, which reads the profile and one CSV file, describes that
   file again with the profiler's own producer, and reports which of
   the profile's obligations the file meets, which it misses, and which
   nothing written in a CSV can evidence either way. A passing report
   means exactly one thing - no checkable obligation was missed - with
   the within-window, authorized-deviation, withheld and not-checkable
   counts standing beside it and never folded into it. It is not a
   fitness verdict for any analysis, it validates nothing the profile
   does not publish, and it cannot tell a synthetic file from a real
   one.

Not built. This is named here as roadmap and is never written about as
though it existed:

5. **The relationship summary** - a page a person reads naming which
   columns move together and how closely the twin follows them. The
   relations themselves are built (above); this page is not. The
   quality report checks between columns only the chain's published
   tables, because the inside record's relations are published
   nowhere.

## Honest limits

- Numbers computed on the twin are not scientific results. The twin is
  for developing code; conclusions come from running that code on the
  real data.
- Fidelity is bounded and measured, never promised. Each column holds
  what the profile publishes about it; the relations between columns
  hold as far as the inside record's fit reaches, approximately, and a
  twin built from the description alone carries none beyond the
  chain's published tables. A drawn date's day of the month is made up,
  so analyses of the exact calendar day cannot match. Any effect the
  twin shows is checked on the real table, and no negative finding is
  read from it. Structure that was never modeled is never guaranteed.
- **The record claim is a claim about provenance, and it is qualified**
  (plan P2-D11). Generation reads no source table and samples or copies
  no row of one: every twin cell is derived from the profile, the inside
  record where one stands beside it, and the seed. That says where the twin's values come from. It does not say
  that no twin row can equal a real one, and any wording that says so is
  a defect in this repository, not a nuance. Allocating published counts
  exactly can force a twin row to match a real one: a single-column
  table of 100 rows whose one label is shared by all 100 publishes that
  label with the count 100, so the twin holds it in all 100 rows, and
  each of those rows is a row the real table has. Nothing was copied;
  the arithmetic left no other answer. The example is stated at 100
  rows because it is the shortest true example; `synthtwin profile`
  refuses any table under 20,000 rows that hold a value, or under 1,000
  people where one person has several rows, and writes nothing (plan
  P4-D425, amending P4-D341).
  The categorical form of this claim is retired everywhere, and a test
  asserts its absence on every public surface.
- synthtwin is not a formal privacy mechanism, claims no
  differential-privacy property, and offers no formal privacy guarantee.
  All six files a full run leaves behind - the profile, the
  plain-language summary beside it, the questions file, the twin, the
  twin's report and the quality report - carry facts computed from real
  data, so the institution's rules for real-derived material apply to
  all six, never to the profile alone. The summary is counted in as a
  file of its own (plan amendment A-P3-8) because that is how a person
  meets it: it is printed on the screen and written beside the profile,
  it repeats the real labels the profile publishes, and a rule that
  named four files told a reader by omission that the fifth was free to
  travel. The questions file joins on the same reasoning (plan
  amendment A-P4-58): it is written on every `profile` run rather than
  only where a column was ambiguous, and it names columns of the real
  table beside the shapes measured from their cells.
- **The twin changes where your rows go; it does not change which rules
  you are under.** What synthtwin buys is worth stating exactly,
  because it is a strong claim and it is the defensible one: you
  develop your analysis against a table whose every value was worked
  out from a description rather than taken from your rows, so the real
  table never has to leave the environment that already holds it and
  never has to reach an assistant. What it does NOT buy is a finding
  about anybody's obligations. The six files above carry facts
  computed from real data, and at the default floor of eleven a column
  whose role publishes values names every value eleven or more rows
  held, with how many did - a floor `--smallest-group` may raise and
  never lower (plan P4-D426) - while the roles that publish none still
  publish counts
  and shapes measured from real cells - so whether a privacy rule, an
  institution's own rules, or a study's approval is satisfied is a
  question for the people who set
  it, answered with the written account of which real facts each file
  carries and never with the word "synthetic". A sentence on any
  surface here that treats being synthetic as the answer to an
  obligation is a defect and not a shorthand, and the seventh family of
  the claim inventory in `tests/test_claim_inventory.py` turns the
  suite red on it.
- A reader can rebuild some or all of a column's OWN values from its
  description on the shapes the KPI ledger names - from a tail's own
  published pair, which can give back that tail's outer values
  (`K-S3-18`; since plan P4-D375, under the owner's principle of
  2026-10-01, every pair binary64 holds is published), through the exact
  skew and kurtosis beside a published tail pair (`K-S3-17`), by
  subtraction from the exact mean and spread beside a published pair
  or a tail that lists its values (`K-S3-21`, `K-S3-23`), and from the
  whole description where the count of different values, the mode's
  count, the sign counts and the rungs pin the column (`K-S3-24`) -
  but never anything about another column, and never which row holds
  one except on a table sorted by that column, whose description
  publishes the order (`row_order`), so row k holds the k-th value; the
  owner accepted each of these limits on 2026-09-25 and 2026-09-26,
  `K-S3-23` and `K-S3-24` on a question that said "never which row
  holds them", and, told of the sorted table on 2026-09-30, answered
  "Yes, it stands".
- The offline guarantee is a property of the code, verified by source
  audit and scans - it is not an OS-level sandbox. Institutions that
  require enforcement run the tool inside their own network-isolated
  environment.
- **What the quality report withholds is a rule about ONE report, and
  it is not a barrier against somebody who re-runs the check** (owner
  ruling 2026-08-14, plan amendment A-P3-13, validation method V5-A1).
  A number `synthtwin validate` withholds is a number it does not
  print - not in the report, not on the screen, not in a message that
  stops the command - so one report can be handed to a person holding
  no file at all, and that is what the rule buys. It is not a defence
  against a person who HAS the checked file and runs the check again
  and again with descriptions of their own, watching which verdicts
  move: such a person can narrow a number one report withholds, and
  synthtwin does not try to stop them, because running this check on a
  file requires holding that file. Claiming the wider guarantee - in
  any wording, on any surface here, including a comment that gives it
  as a reason for a rule that has another one - is a defect and not a
  nuance, and the claim inventory in `tests/test_claim_inventory.py`
  turns the suite red on it.

## Rules of the road

- **The profile/generator boundary.** The generator never reads a
  table at all - it consumes only the profile file and, where one stands
  beside it, the inside record (a model the profiler fitted on the table,
  holding none of its rows), and the module that
  opens a CSV is not in its import graph at any instant. Two code paths
  DO open a CSV, and stating it at that width is owner decision 6 of
  the Phase 3 plan: the profiler reads the user's real table, and the
  validator reads the one file it was asked to check, because measuring
  a file means describing it with the profiler's own producer. The
  validator in turn never imports the generator, so its verdicts cannot
  inherit the planner's own defects and synthtwin's own random number
  generator is out of its reach. It does NOT follow that no random
  source is in the process, and this brief said otherwise for a while
  and was wrong: the validator reads a file, so it loads the reader's
  libraries, and pandas alone loads `numpy.random`. What is enforced is that no synthtwin module on
  the validate path imports a random source and that a validate run
  draws from none (plan amendment A-P3-4). No debugging convenience,
  test helper, or one-time exception crosses any of those lines, ever.
- **Determinism.** One RNG, created once from the user's seed, threaded
  explicitly through every consumer. No module-level randomness; sorted
  iteration wherever randomness is consumed; output column order a
  fixed function of the schema. Same profile, inside record, seed,
  version, and locked environment produce the same bytes on the same
  platform (plan D12).
  Across platforms, equality is a tested result of the CI matrix's
  reference vectors - Ubuntu and Windows under Python 3.11 to 3.14,
  macOS under Python 3.14 - and is never promised beyond the cells it
  tests. THE ZONES (plan P4-D409 part 2, enforced by the
  offline scanner, P4-D410): every product module is in one zone. In
  zone G, generation, nothing but Python integers, numpy integer
  arrays, elementwise + - * / and sqrt in a fixed order and the one
  seeded `integers` stream decide a byte of the twin (numpy's array
  operations only through the one audited array helper,
  `synthtwin.arrays`, its ten names admitted by plan P4-D466 and no
  array leaving it) - no float
  reduction, transcendental, BLAS or LAPACK, scipy, threaded kernel or
  numba setting beyond the audited kernel's. In zone D, description and
  shared report, a published byte comes only from integer-exact
  arithmetic, `math.fsum` or an order written out, and a solver only
  searches: whatever it exhibits is re-checked in Python integers.
  Platform floats (library fits, solver tolerances) live in zone P, the
  private report, the self-test and the tests, and decide nothing
  generated or published. Zone R reads the person's file with a library
  only beside the standard-library reading it is compared with, and
  zone W writes with the standard library.
- **The dependency protocol.** A library enters only by a plan decision
  that measures it better than what it replaces (the owner, 2026-10-19:
  any offline Python library is allowed and must be used where it is
  better; no AI service), names the zones it may run in, pins it
  exactly and by hash in the three locks and the offline bundle, and
  enters each name the product uses in the offline scanner one at a
  time, with its capability audit and a mutation case red without it
  (plan P4-D409 part 7). Its floor is repeated in every requirement
  file, and `tests/test_dependencies.py` fails on any drift and on any
  library outside the set the plan adopted. Test-only libraries stay in
  the development lock; `src` never imports them.
- **Built-in validation.** The tool measures its own output and reports
  the result plainly. A check that cannot fail is a defect; a passing
  report must mean what it says.
- **Docstrings state guarantees.** Every public function's docstring
  says what it promises: accepted inputs, determinism behavior, errors
  raised, and any boundary it upholds. Review holds code to its stated
  word.
- **Errors speak human.** Every user-facing error names what went wrong
  and what to do next, in words a non-programmer can act on. "Invalid
  input" is a bug report against us, not an error message.
- **Open-source hygiene.** Small pushed increments; CI green before
  merge; GitHub is the source of truth; actions pinned by commit SHA;
  changelog kept current; nothing enters the tree that the
  decontamination, provenance, or offline scans would flag. Test
  fixtures are built by seeded neutral scripts at runtime - committed
  data-format files are forbidden outside the fixture manifest.

## The phase process

Plan first, always: every phase begins with a written plan in
`docs/plans/`, reviewed adversarially before any code. Code is then
reviewed against the ratified plan; deviations amend the plan, they do
not silently outgrow it. A freeze gate named in a plan (for example the
Phase 0 Class-A freeze) is blocking. Numeric machinery ports from the
private prototype only behind a ratified public method specification
with frozen neutral reference vectors, checked by the reviewer before
the implementation they anchor exists.

**The current phase is Phase 4, reopened 2026-09-12.** Each entry below carries its own
state, so no reader has to work out from a date which of them is
running.

- **Phase 0 - public skeleton and security baseline:** repository, MIT
  license, CI, decontamination system, provenance guard, offline
  guarantee. *Complete*; see `docs/plans/phase-0-public-skeleton.md`.
- **Phase 1 - the profiler:** read a local table, emit the profile;
  first runtime dependencies enter under the reviewed dependency
  protocol (written down under "Rules of the road" since plan P4-D410). *Complete*; see `docs/plans/phase-1-profiler.md`.
- **Phase 2 - the generator:** build the twin from the profile alone;
  the public method specification and frozen reference vectors were a
  blocking deliverable here. *Complete - closed by owner decision
  2026-08-12, with its review record standing exactly as written*; see
  `docs/plans/phase-2-generator.md`. Closure is an owner act, not a
  review verdict, and nothing describes Phase 2 as review-ratified.
- **Phase 3 - the end-to-end product:** profile, generate, and validate
  through one zero-code CLI; earliest possible first PyPI release.
  *Product work complete; closed by owner decision 2026-08-19 with its
  release NOT executed*; the ratified plan is
  `docs/plans/phase-3-product.md`. Closure is an owner act, not a
  review verdict, and nothing describes Phase 3 as review-ratified.
  What closed is the product: the three commands, the quality report,
  and the repository's move to public. What did not happen at the close
  is the release this phase's charter named, so the acceptance criteria
  resting on release evidence stayed unmet, Phase 1's residual R3 open
  with them, and the plan's own register says so rather than counting
  them done. Version 0.1.0, the first release, is made under the
  release step as amended for a project never on PyPI (plan P3-D8.5,
  the owner's decision of 2026-12-07: a signed tag and a release page
  of files with their SHA-256); those criteria and R3 close only on the
  evidence its release record carries.
- **Phase 4 - comprehensive column handling:** the full range of column
  types, rare categories, and missing-data patterns. *Closed by owner
  decision 2026-09-11, with sixty-six register entries CARRIED to Phase
  5 by name rather than built* (amendment A-P4-59); the ratified plan
  is `docs/plans/phase-4-columns.md` and its closure section gives a
  verdict on each of the ten acceptance criteria. Closure is an owner
  act, not a review verdict, and nothing describes Phase 4 as
  review-ratified. Eight criteria are met, one is met on a rule whose
  own report was false until this phase repaired it, and **criterion 8
  is UNMET and named**: the reference vectors for the width pass and
  the empty-bin pass were not written, so those two branches are
  pinned by tests rather than by a frozen case with a mutant.
  *Reopened by owner decision 2026-09-12*, because silent defects
  inside its own charter were still live: the ordered landings in
  `docs/STATE.md`, the plan of record, repair them before Phase 5
  starts.
- **Phase 5 - relationships and fidelity depth:** cross-column
  structure and the quality report at full strength. *Next, and not
  started: it waits on reopened Phase 4*, and it inherits sixty-six
  carried register entries from Phase 4, grouped by what a reader would
  do about them in that plan's closure section. The relations between
  columns it was to carry were built inside reopened Phase 4 (the chain,
  the patient layer and the inside record; `docs/STATE.md`, row 6), and
  "what the twin carries today" above states them.
- **Phase 6 - standalone build:** hardened, fully offline distribution
  for institutional machines. *Not started.*
- **Phase 7 - the interface:** a screen a researcher can use without
  typing a command - choose a table, run the workflow, read the report.
  *Not started* (owner decision 2026-08-18). Principle 2 has always
  promised that somebody who has never programmed can run the whole
  workflow, and until this phase that promise is kept by a command line
  with no configuration files and messages written for a person. This
  phase is where it stops depending on a terminal at all.

  Three constraints it inherits rather than chooses. It must be LOCAL:
  principle 3 forbids network I/O, subprocess execution and dynamic code
  loading in the product, so a hosted page is out - the whole point is
  data that cannot leave the machine. It must not become a second way to
  say things, so every sentence it shows comes from the same place the
  reports and refusals come from, under the same claim guards. And it
  wraps the three commands rather than reimplementing them, so a
  defect can never be true of one surface and false of the other.

  Its ordering against Phase 6 is deliberate and reversible: if both are
  built, the standalone build should carry the interface rather than the
  interface being bolted onto a shipped build. Whoever starts them
  decides which comes first, and says so.

  What it does NOT do: it makes no analysis easier to trust. A screen
  makes the twin easier to reach, which makes the bounds of what it
  carries easier to walk into - so it must state them where a person
  meets the twin, not only in a document they may never open.
