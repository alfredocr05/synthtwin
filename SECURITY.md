# Security

This document states what synthtwin defends against, how each defense is
built, what it deliberately does not defend against, and how an outside
auditor can check every claim. It commits only to what the built phases
can demonstrate - Phase 0's security baseline, Phase 1's profiler,
Phase 2's generator, Phase 3's validator, and what Phase 4 has built so
far; anything that arrives in a later phase is tagged **[planned]**.

## Threat model, in plain language

synthtwin exists for people whose records must never leak. Two threats
are in scope:

- **Theft** - real data, or values computed from real data, leaving the
  user's machine, or entering this repository through the development
  process.
- **Tampering** - a third party altering the code or artifacts that a
  user downloads and runs.

Explicitly **out of scope**: statistical disclosure. synthtwin does not
claim differential privacy and makes no promise about inference attacks
on a synthetic output you choose to share. The defense against exposure
is architectural: the real data never has to move, and nothing from any
real dataset is permitted to exist in this project's code, tests, or
history. Read the first entry under "Named residual risks" below before
relying on that sentence - the twin is built without reading the table,
but that is a claim about provenance and not a claim that no twin row
equals a real row. Also out of scope: a hostile local operating system -
the tool defends data from itself, not from an attacker who already
controls the machine it runs on.

## The offline guarantee

The boundary statement: synthtwin's own code contains no construct that
initiates network I/O, no subprocess execution, no native-code calls of
its own (no ctypes, no cffi), and no dynamic code loading or code
generated at run time - save one audited module, the polish kernel,
which numba may compile in memory from that module's own source once CI
proves its twin bytes equal to the plain-Python polish on every system
and Python (plan P4-D409 part 4; the plain-Python polish is the oracle
and the fallback); it accepts only local filesystem paths; it is fully
functional air-gapped. The libraries' own compiled code is answered by
exact pins and hashes, not by the scanner. Verification is source audit plus the
layered checks below - explicitly **not** an OS-level sandbox.
Institutions requiring enforcement rather than assurance run synthtwin
inside their own network-isolated environment.

What the boundary covers, said once and then relied on below: it governs
what synthtwin's **own** code initiates. It does not govern code that a
caller hands to synthtwin - that code runs in the caller's process under
the caller's own authority, and it is named as a residual risk below.
The automatic checks in layers 2 and 3 are best-effort layers inside this
boundary; the source audit, not any one scanner, is what carries the
boundary claim.

The layers:

1. **Path locality rule.** Every input, output, and temp path is checked
   lexically *before any filesystem call*: URL schemes (`scheme://`),
   Windows UNC forms (`\\server`, `//server`), and Windows device or
   namespace forms (`\\.\`, `\\?\`) are rejected with a plain-language
   error. On Windows, every existing path component is examined without
   following it; any link (symlink, junction, mount point) causes
   rejection, and the target is never read or resolved, so no remote
   traversal can occur. On POSIX, symlinks are permitted and the resolved
   real path is re-checked against the lexical rules. On Windows the
   resolved path is re-checked too, and since the owner's decision of
   2026-12-01 one resolved form passes: a drive letter Windows resolves
   to the share it is mapped to (a mapped network drive, which the
   operating system presents as a local path and reads for synthtwin);
   the commands say before any work that the data is on a network drive
   and what to check. A share typed as such (`\\server\share`), a URL, a
   device form and a link are refused exactly as before, and synthtwin
   opens no network connection of its own.
2. **Positive import allowlist.** Source under `src/` may use only an
   exact, enumerated list of standard-library APIs, plus a named surface
   of each runtime library (plans P1-D10, P2-D13, P4-D409 and P4-D410):
   `pandas.read_csv`, which is additionally fenced by the rule described
   under the reader residual below, and the one `pandas.set_option`
   call that fixes its string storage; `numpy.random.default_rng`
   together with the single drawing method `integers` on the stream it
   returns, which is the whole of what the generator uses and reaches
   no file, path or network; `pyarrow.csv.read_csv`, fenced the same
   way and held to one thread, with its three option classes; scipy's
   `milp` (HiGHS, silenced, its budget in nodes) with `Bounds` and
   `LinearConstraint`, and its Cholesky pair `cho_factor` and
   `cho_solve`; and `numba.njit` in the one polish-kernel module, only
   as `njit(fastmath=False, parallel=False, cache=False)` over a
   top-level function, which every module then calls and does nothing
   else with (numba's dispatcher carries its compiler settings); and,
   in the one audited array helper `synthtwin.arrays` alone (P4-D466),
   numpy's `frombuffer`, `zeros`, `argsort` (stable), `bincount` (no
   weights), `cumsum`, `where`, `flatnonzero`, `concatenate`, `min` and
   `max`, each in its one audited form, under run-time checks that
   keep every result equal to the plain Python's, with a closure rule
   that lets no array leave that module and the generator's draw reach
   one first-party function, and the module itself no value elsewhere;
   `os.cpu_count` and `os.sysconf` (its two memory names) are read in
   `synthtwin.computer` alone. Every
   library is admitted for the ZONES it may run in (P4-D409 part 2):
   no library float decides a byte of the twin (zone G, the modules
   the generator, the description's loader and the twin's writers
   reach by import; the writers themselves import no library) or of
   anything published (zone D). An AST-level scanner
   (`tools/offline_scan`) enforces the list, the zones and the argument
   rules, and additionally bans dynamic import, entry-point loading,
   reflection primitives, writes to interpreter state, `ctypes`,
   `cffi`, `llvmlite`, `joblib` and every `n_jobs` argument. Adding an
   API to the list is a plan-level decision with a capability audit,
   its zones and a mutation case (the dependency protocol, P4-D409
   part 7).

   **The scope of this scanner, stated exactly.** It is a best-effort
   automatic layer inside the boundary above. It is *not* a proof that
   every call target in the program resolves to an exact allowed API. A
   reading-only analysis could in principle refuse every construct whose
   target it cannot resolve; this one deliberately does not, so that
   ordinary code stays writable. What it accepts, named rather than
   summarized: an object supplied by the caller that satisfies a type
   check; a call chained onto a constructor in one expression; and, on a
   value whose origin the audit cannot trace to an allowed API, the whole
   of **implicit protocol dispatch** - attribute and property reads,
   subscription, operators and comparisons, truth and length checks,
   iteration and conversion through accepted built-ins, formatting, and
   class or metaclass construction. Every one of those can run code
   belonging to the object, with no method-call expression anywhere in
   the source. What it refuses on such a value is the written method
   call; and the attributes of a value one of the enumerated libraries
   returned are themselves an enumerated list. So what this scanner does
   not prove is universal call-target closure, and it is not what holds
   the CSV reader to local files either - that is the run-time
   `validate_local_path` re-applied immediately before the reader is
   handed a path. Its strength is measured rather than asserted: every
   rule it holds is exercised by a deliberate red mutation in CI, and no
   rule was relaxed to make this scope statement true. (Plan D6
   Amendment A3, ratified with conditions by the Phase 0 closure review;
   the surface named above is the correction that Phase 1 review round 7
   required of the earlier, narrower statement.)
3. **Socket guard.** The test suite installs a Python-level guard at
   collection time that makes any attempted network connection fail
   loudly. It is described everywhere as a guard - never as "network
   disabled" - and its self-test proves it fires on a deliberate
   connection attempt.
4. **Packaged-artifact smoke test.** The wheel produced by the
   network-unavailable build (below) is installed into a fresh virtual
   environment with the guard active; the CLI runs; the wheel and sdist
   contents must match an explicit file allowlist.
5. **Red mutation demos.** For every bypass class the guarantee promises
   to close - disallowed import, dynamic import, entry-point loading,
   process launch, native call, URL input, UNC input, Windows
   link-component input, build-container egress - CI demonstrates that a
   deliberate violation turns red.

## Named residual risks

Stated here so that no reader has to discover them independently:

- **A TABLE OF FEWER THAN A HUNDRED IS REFUSED, AND ONE UNDER A
  THOUSAND CARRIES A NOTICE** (plan P4-D341). `synthtwin profile`
  counts the population -- in rows, or in PEOPLE where a declared
  `--identifier` repeats -- and writes nothing at all below a hundred.
  From a hundred to 999 it describes the table and says so, on the
  screen and on all five pages a full run writes beside the twin, in a
  sentence that
  cannot be turned off. **The notice is not a mitigation and does not
  claim to be one**: it states that nothing in the description is
  excused by the size, and the same smallest group size and the same
  obligations apply. The residual risk it names is the one arithmetic
  cannot remove -- every published count is a count of ROWS over a small
  population, so each one narrows who a row could be further than the
  same count would in a large table. The floor is the COMMAND's, and
  deliberately not the format's: a description of a small table made
  by a library caller, or by the validator re-describing a file it was
  pointed at, still loads and is still checked, so nothing here is a
  guarantee about a description that reaches you from elsewhere.

- **THE SMALL-CELL FLOOR DEFAULTS TO ELEVEN, AND ELEVEN IS ITS MINIMUM**
  (owner, 2026-09-22, returning the default to the value it held before
  2026-08-25, plan P4-D316; and owner, 2026-10-23, plan P4-D426:
  `--smallest-group` may raise it and never lower it, a number under
  eleven is refused writing nothing, and `generate` and `validate`
  refuse a description an earlier version wrote under eleven, so every
  twin keeps decision D7's promise that it may be shared freely). At
  the default no group of fewer than eleven rows is named with its
  count, and a label that rare is pooled. Three things may still write
  down a value fewer rows hold, none with a count: the rare labels of a
  category or code column whose Safe Harbor question was answered `no`
  (plan P4-D471); the values at the ends of a bounded scale of few
  values; and single points of a column of numbers or dates -- a pair on
  either side of an empty stretch (`empty_edges`, below) and a
  percentile that falls on a value. **The floor counts
  ROWS, and the population floor above it counts people** (owner,
  2026-09-23, plan P4-D348): where a table holds several rows per
  subject, twelve visits of one patient are twelve rows, so a value only
  that patient holds is published with the count twelve at a floor of
  eleven. That is an accepted limit of this version, measured at 68 such
  values over three seeded repeated-measures shapes and held there by
  KPI `K-S3-14`; counting people per value is designed and shelved. No
  sentence in this repository may say the floor keeps a published group
  from pointing at one person without that qualification, because where
  one row is not one person it does not. Until 2026-10-23 a person could
  lower the floor to one, where every distinct value of a
  label-published column is published as its own level, with its count:
  on a 300-row column of readings that is 177 of them. The owner's
  reasoning for allowing that (ruling 2026-09-03), recorded in their
  words: knowing that a piece of information is present is not the
  privacy question; the privacy question is knowing that EVERYTHING is
  present, and whose row it is. The owner's answer of 2026-10-23 closed
  it: a twin is shared freely, so no file a command writes names a
  group under eleven with its count. A code that is not a HIPAA
  identifier may still stand in the twin's cells where fewer than eleven
  patients hold it, which the owner ruled on 2026-12-18 is not a limit.

  **The structure that carries that reasoning** is worth stating,
  because it is what makes the floor defensible and it is not a claim
  about how much is published. A description is a set of PER-COLUMN
  facts, and beside them, between columns, only tables of counts over
  BANDS of two or more columns (the chain, contract 4.6b), each option
  of which the floor decides. It records that a column holds `20.4` and
  how many rows do. It does not record WHICH row except on a table
  sorted by that column, whose description publishes the order
  (`row_order`), so row k holds the k-th value; and it does not record
  what that row holds in any other column, only how many rows fall in a
  band of one column and a band of another, under the floor. So a
  description shows a reader the shape of each column and of its bands
  together, and no person can be assembled out of them: the thing that
  identifies is the joining of one row's values across columns, and no
  description carries it. The inside record, which does model how one
  row's values go together, never leaves the computer that holds the
  table (the entry on what the twin carries, below).

  **The two qualifications, so nobody has to find them.** First, the
  joined role publishes facts about how the positions INSIDE one cell
  move together -- `part_above` and `part_agreements` -- so within a
  single cell the parts are related to each other. That is a joint fact
  and it is the only one; it does not reach across columns. Second, a
  value that is unique in the world identifies a person by itself
  wherever a reader already knows who holds it, and the floor is what
  keeps such a value out of a description. The owner's ruling of
  2026-08-31 that a rare finding must reach the twin is the other half
  of that trade and is recorded with it: a finding at least eleven rows
  share reaches it.

  The floor is one setting, `--smallest-group`, and it changes what is
  published rather than what the twin is for. It can be raised and not
  lowered: below eleven the command refuses and writes nothing.

  **THE SAME RULING COVERS A PERCENTILE LADDER** (owner, 2026-09-03,
  extending the above). Describing a column's numbers puts some of
  those numbers into the description verbatim, and that is true of
  every numeric column this tool has ever described. It became visible
  on a new one: a column of readings beside a repeated marker used to
  be described as labels and published none of its readings, and the
  compound role now describes its numeric half. The reasoning is the
  reasoning above — the description records that the column holds
  `1.7` and where in its order it sits, not what that row holds anywhere
  else, and not which row holds it except on a table sorted by that
  column, whose description publishes the order (`row_order`), so its
  place in that order is its row.

  **HOW MANY OF THOSE NUMBERS THERE REALLY ARE, corrected here
  (2026-09-04).** This paragraph used to say a ladder is made of order
  statistics and its rungs are values the column really holds. That is
  true of `min` and `max` and NOT of the nine rungs between them: the
  interior rungs of a NUMERIC ladder are INTERPOLATED between the two
  order statistics on either side, and on most columns most of them
  are numbers no cell of the column holds. Measured on six columns of
  17 to 250 drawn values, between three and nine of the nine interior
  rungs were held by no cell. So a numeric ladder put TWO exact
  values into a description, not eleven, and a sentence resting on
  eleven was resting on the wrong number. **Where one patient fills many
  rows the interior rungs are numbers of the table far more often, and
  often that patient's own** (corrected again, 2026-12-24): between two
  neighbouring order statistics of one value there is nothing to
  interpolate. Counted on six descriptions of five public health tables
  written by version 0.1.0: 7,361 of 8,510 published percentiles are a
  number some cell holds, and 226 a number of one patient alone, 208 of
  them in the two descriptions of one table of intensive-care treatments.
  The description stays with the table for this reason among others; a
  twin's cells are held to a rule of their own: since version 0.1.1 no
  number with a decimal part and seven figures or more that fewer than
  eleven people hold is written in a twin from a stored mark (plan
  P4-D654); a whole number is left as it is, since it cannot be told
  from a code or a date in figures, but for one of seven figures or more
  typed in a column of numbers of five figures or fewer -- a telephone
  or a record's number in the wrong field -- which is written by its
  size (plan P4-D747; version 0.1.0 wrote 52 of 340 such numbers of an
  invented trial into its twins), and but for the numbers of a column that
  were given out one to a patient, such as a health plan's, and all of a
  column whose name says postal code, which give way to free ones near by
  (plan P4-D784); no text that fewer than eleven people
  typed among a column's numbers, dates or times is written in a twin
  (plan P4-D743; version 0.1.0 could write a remark of one patient as it
  stood); and a made-up patient who stands alone on a column's scale, as
  the heaviest patient of a clinic may, has his numbers written a little
  higher or lower where the scale has room, so that he does not hold all
  the numbers of one real patient (plan P4-D915; in version 0.1.0 he
  could, in another order and with no name or date beside them); and no
  number that points to fewer than eleven people inside a remark or a
  label in words (plan P4-D745), by itself or together with the word or
  the number beside it (plan P4-D784: a car's plate, a county and its
  voting precinct), no house number that a patient has in the street
  beside it (plan P4-D782), nor an age of 90 or more in
  a remark, where it is typed in one of the ways the tool reads (plans
  P4-D745 and P4-D768 to P4-D771 name them and what they leave: a number
  right behind a bed, a room, a dose or a measure is taken for that
  thing's, one before a group of people for a count). A rare number
  stays there where it says nothing of one person: a small one among
  others as rare, or one of which fewer than fifteen are in use beside its
  word (plan P4-D784), a day where every one beside it is somebody's, a
  time where one in three of those around it is, and the last four figures
  of a telephone where the numbers beside it are. The report that leaves
  with the twin prints none of the long numbers either.
  A DATE ladder and a CLOCK
  ladder were different and were measured the same way: every rung of
  either lands on a real value, so those roles published eleven of them.
  **Both counts are the ladder as it stood before stage 3, and the
  paragraph below corrects them; nothing in this one describes what a
  description written today carries.**

  **AND SINCE STAGE 3 IT PUTS NEITHER OF THOSE TWO THERE, corrected
  again (2026-09-23).** Stage 3 withheld both ends and the rungs
  nearest them: an end reaches a description only where at least the
  smallest group's rows share it, and what stands in a withheld rung's
  place is the tail — a boundary, how many rows lie beyond it, and how
  far beyond on average and root-mean-square. **Measured** on 100
  readings `0.125` to `99.125`, one row each, at the default floor: the
  description publishes `p25`, `p50` and `p75` and withholds `min`,
  `max`, `p01`, `p05`, `p10`, `p90`, `p95` and `p99` — so that ladder put
  NO exact value of the column into the description at all, against the
  two the paragraph above counts. A DATE or CLOCK ladder is described
  from a boundary the same way, and the boundary IS a real value, of a
  group of at least the floor's rows rather than of one row. What a tail
  may still name as itself: the boundary, an end at least the floor's
  rows share, and — on a bounded scale of few shared values — which
  values the tail holds. So the honest inventory of exact values a
  numeric block carries is the tail boundaries, any end a group shares,
  `empty_edges` below, and the written-form extremes the owner kept
  published on 2026-09-22. **That is what it carries, not what it
  gives back.** On some shapes the rest of the block -- its exact
  mean, spread, skew and kurtosis beside its steps, its count of
  different values, its commonest value's count and its sign counts --
  lets a reader work some or all of the column's own values out, a
  one-row extreme among them: every value of the whole numbers 0 to
  1,100 written once comes back. Nothing about another column, and never
  which row holds one except on a table sorted by that column, whose
  description publishes the order (`row_order`), so row k holds the k-th
  value; the owner accepted each such case on 2026-09-25 and 2026-09-26,
  `K-S3-23` and `K-S3-24` on a question that said "never which row holds
  them", and, told of the sorted table on 2026-09-30, answered "Yes, it
  stands". The KPI ledger holds them at a ceiling (`K-S3-17`, `K-S3-21`,
  `K-S3-23`, `K-S3-24`).

  **AND `empty_edges` PUTS MORE THERE, which is stated with its real
  ceiling rather than by comparison** (owner ruling 2026-09-04, plan
  P4-D35). For each run of bins a column leaves empty, the description
  names the largest value the column holds below the run and the
  smallest above it, and both are values of real cells. The ceiling
  was computed and then reached on purpose. A reach is divided into
  thirty-two bins; the first and the last always hold the two
  endpoints, so at most fifteen of the thirty between them can be
  empty runs — runs are separated by at least one occupied bin. So a
  numeric block carries **at most fifteen pairs and thirty exact
  values**, and they can all be different: a 32-row column occupying
  bins 0, 2, 4 … 28 with TWO values each and bins 30 and 31 with one
  each publishes fifteen pairs naming thirty distinct values, and with
  the two endpoints the ladder published when this was written beside
  them **the description then names every value that column holds**.

  **AND THE BLOCK-WIDE COUNT IS LARGER THAN EITHER OF THEM.** Three
  keys of a numeric block named values of real cells when this was
  written: the ladder's two
  ENDPOINTS, this key's thirty, and `mode` — the number the column
  holds most often, which is a real value too. So the ceiling for one
  numeric block was **thirty-three distinct values**, and the sparse
  construction reached it: add a value held twice to the 32-row column
  above and the description names every value it holds plus the
  commonest one.

  **SINCE STAGE 3 THE TWO ENDPOINTS ARE NOT AMONG THEM** (the correction
  above, 2026-09-23). What stands in their place is each tail's boundary,
  an end only where at least the smallest group's rows share it, and — on
  a bounded scale of few shared values — the values the tail holds. The
  thirty and the `mode` are unchanged. This document does NOT restate the
  ceiling as one number, because the tails' own contribution is decided
  per column by the listing rule rather than by this arithmetic, and a
  number nobody has measured is worse here than the arithmetic it would
  replace.

  On a dense column there is usually no run at all and so no value
  here, and that is the ordinary case. `--smallest-group` does not
  reduce this key: like the empty bins it stands with, it is published
  at every floor. (`mode` is floor-governed and is withheld where the
  commonest value is held by fewer cells than the smallest group
  size.)

  **THE OWNER WAS SHOWN THAT CEILING AND KEPT THE KEY** (2026-09-04,
  reaffirming their rulings of 2026-08-31 and 2026-09-03). Their
  ground, in their own terms: a value with no row attached, no date
  beside it and nothing else from that row is a fact about a
  DISTRIBUTION and not about a person. A haemoglobin of 13 in a
  description says some row of that column held 13 — not who, not
  when, not what their other columns held, and not whether they are
  one of this reader's patients. **That is true of the sparse case
  too**, which is the case worth stating plainly: naming every value a
  small column holds names the column's whole SET of values, and
  still names no row, no order, no pairing with any other column and
  no time. That ground does not hold on one kind of table, which this
  document says and the owner's words do not: on a table sorted by that
  column the description publishes the order (`row_order`), so the set
  comes in its rows' order and row k holds the k-th value. This
  document's threat model already says statistical
  disclosure is out of scope and that synthtwin offers no formal
  privacy guarantee; the ruling is inside that model rather than an
  exception to it.

  **WHAT WOULD CHANGE THE ANSWER, stated so a later reader knows what
  the ruling does not cover.** It is a ruling about values standing
  ALONE. A key that tied two of them together — the same row's
  haemoglobin and creatinine, a value and its date, a value and its
  rank among named rows — is a different fact and is not covered by
  it. The joined role's `part_above` and `part_agreements` are the
  only joint facts this format carries and they live inside ONE cell,
  which is why they are named separately in section 12.3.

- **The record claim is a claim about provenance, and it is not a claim
  that no twin row equals a real row** (plan P2-D11). The generator is
  handed the profile, the inside record beside it where one stands (a
  model fitted on the table that holds none of its rows), and a seed: it
  reads no source table, is never given a path to one, and samples or
  copies no row of one. That says where the twin's values come from. It is deliberately
  weaker than the categorical wording this project used to carry - a
  flat assertion that a twin holds nothing of yours - which was
  withdrawn everywhere in Phase 2, because reproducing published counts
  exactly can force a twin row to match a real one with nothing copied
  anywhere. The shortest true example: a single-column table of 100
  rows whose one label is shared by all 100 publishes that label with
  the count 100, so the twin writes it in all 100 rows, and each of
  those rows is a row the real table has. It is stated at 100 rows
  because it is the shortest true example -- `synthtwin profile` now
  refuses any table under 20,000 rows that hold a value, or under 1,000
  people where one person has several rows, and writes nothing (plan
  P4-D425) -- and the same applies to any column whose published facts
  pin it completely. Two
  consequences follow and are stated rather than left to be worked out.
  synthtwin offers **no formal privacy guarantee** and claims no
  differential-privacy property; statistical disclosure is out of scope,
  as the threat model above says. And all six files a full run
  produces - the profile, the plain-language summary beside it, the
  questions file, the twin, the twin's report and the quality report -
  carry facts computed from real data, so the institution's rules for
  real-derived material apply to all six, never to the profile alone.
  Two of the six are
  easy to overlook, and they are named rather than left to be worked
  out. The quality report states counts and measurements taken from the
  file it checked, so a verdict travels under the same rules as the
  thing it measured. And the plain-language summary is a file of its
  own, printed on the screen and written beside the profile: it repeats
  the published labels and the published endpoints in words, so it
  carries what the profile carries and is handled the same way (plan
  amendment A-P3-8).
- **What the twin carries, stated so that neither its risk nor its
  usefulness is overstated.** The twin reproduces the facts the profile
  publishes about each column, and the relations between columns come
  from the inside record (plans P4-D495 to P4-D504): a model of the
  table fitted on its rows, holding none of them, written only in a
  private folder on the computer that holds the table (0600 in a 0700
  folder; a temporary, downloads, cloud-synchronised or version-controlled
  place is refused, and so is a folder other accounts may open on the
  computer's own disk; a private folder on a network drive is not
  refused, by the owner's decision of 2026-12-01, and the run says
  before any work that it is best avoided and that the folder must be
  the person's alone and inside the protected area, while the writer
  sets 0600 and 0700 where the drive allows it), never printed, and
  never copied by the export, which copies the twin and its report alone. The twin
  drawn from it carries how a number or a label depends on the columns
  before it, which cells are empty together and, where a column names
  the person, each person's rows in order with their dates as one
  timeline, and how each two measurements move together from visit to
  visit inside a patient, one figure for each two columns, over at least
  50 patients (plan P4-D914); each date it draws keeps the real month,
  weekday and time of day, with the day of the month made up; identifiers
  are made up. Beside the model the record keeps filters of what fewer
  than eleven people hold -- numbers in remarks, whole remarks, numbers
  that were given out one to a patient, in a column of postal codes every
  one -- so that the twin writes none of them (plans P4-D745, P4-D773,
  P4-D784 and P4-D789). A filter cannot be read as a list, but it can be
  asked of a number whether it may be among them, and of short numbers all
  can be asked: the record is as private as the table, and never leaves. A
  twin built from the description alone carries nothing between columns
  beyond the chain's published tables. That is stated here for two
  reasons. The security-relevant half: what a reader of the twin can
  reconstruct is no longer bounded by the per-column facts the profile
  published, because the twin carries relations fitted on the real
  rows; what bounds the twin instead is that the identifiers the Safe
  Harbor rule lists are made up in it, ages over 89 are written as 90,
  dates keep their real month and not their day (Safe Harbor-informed,
  not the Safe Harbor method: that rule keeps the year alone), and the
  five twin-versus-real checks (`synthtwin check TABLE`, or `python -m
  synthtwin.twin_checks REAL TWIN`: exact row copies, nearest-record
  distance, patient copies, identifiers and rare dates, rare
  combinations) read the twin, and since version 0.1.1 the report beside
  it (plan P4-D748), against the real table on that computer.
  They are a separate step a person runs before the twin leaves, not
  part of `synthtwin twin`; the one word works in the Windows ready
  folder's window as in any install.
  The other half bounds what a researcher may conclude: the relations
  are approximate and the twin can show one the table does not have, so
  any effect the twin shows is checked on the real table, which is why
  the twin's own report says so on every run.
- **The profile is computed from real data.** It holds no row of the
  table, but it is not anonymous: it publishes labels that at least
  `small_cell_floor` rows share, the steps of a numeric, date or clock
  column's ladder between its two tails, and counts about groups nobody
  is named in. **No such column publishes either end** (stage 3): each
  side of it is a TAIL. On a numeric column every step that would read
  one of the outermost `max(small_cell_floor, 3)` values is withheld,
  and each end is described by how many rows lie beyond it and how far
  from the last published step they lie, on average and
  root-mean-square. On a column of dates or clock times the same side is
  a boundary with at least `small_cell_floor` cells beyond it, how many
  those are, and how far they lie -- so no date in the file is the
  rarest one the column held. **A tail whose two distances would give
  back an outer cell or how many outer cells hold one value publishes
  them all the same** (plan P4-D375, the owner's principle of
  2026-10-01): where the rows, the two distances, the grid, the space's
  edges and the column's own remark that every value in it is different
  fix either, a reader can work out that tail's own outer values --
  never another column, and never a row except on a table sorted by
  that column, whose description publishes the order (`row_order`).
  Only a pair this file format cannot
  hold is withheld. What a published pair lets a reader work out is
  measured and recorded rather than claimed away (`K-S3-11`,
  `K-S3-18`). An end at
  least that many rows share is published as itself, because it is a
  value of a group. A tail may
  LIST the values it holds instead of publishing its shape, and ONE
  RULE decides that for every role: the owner's ruling of 2026-09-22
  reaches a tail only where every value it would list is held by at
  least two of the tail's own cells AND the column's values come from a
  small fixed set rather than a fine grid, or where every listed value
  is held by a whole smallest group. Anywhere else -- a column of clock
  times, a column of days over years, a fine numeric grid, a tail whose
  values are one row's own apiece -- it publishes its shape and lists
  nothing. Where the rule admits a tail, each role has its own reason
  to list: a handful of different values, or a published shape that
  would settle the tail's outermost value anyway, so that the list is
  the reading that says LESS. Both of those roads are inside the rule,
  and a road that ran outside it -- a tail of two values listed wherever
  its own shape settled them -- was withdrawn on 2026-09-23, because it
  named values ONE row holds. **A listed tail writes down no count, and
  the counts are not thereby secret**: this package ships the
  arithmetic that works them out from the listed values and the
  distances beside them, because the generator needs it, and over the
  ordinal battery it recovered 22 of 22 exactly. What is published is
  WHICH values the tail holds, and, to a reader who does that
  arithmetic, how many rows hold each -- which is what the owner
  accepted for bounded scales and why the rule asks first whether the
  column is one. What the shape still allows is stated
  rather than claimed away: on a column of all-different clock times
  whose tail is pressed against the end of the day, a reader who works
  through every arithmetic the two published distances admit is left
  with one answer, and the KPI ledger's `K-S3-11` counts how often that
  is so. **`small_cell_floor` is 11 by default** (owner,
  2026-09-22), so by default it publishes a label only where at least
  eleven rows share it, with how many rows did, and pools the rest into
  a count that names none of them. `--smallest-group` raises it and
  never lowers it (plan P4-D426). What a named label discloses is that
  somebody in the table had that value: between columns this version
  publishes only the chain's tables of counts over bands, under the same
  floor, so it says nothing about who, or about anything else in that
  person's row. Handle it under your
  institution's rules for real-derived material - together with the
  plain-language summary beside it, the twin, the twin's report and the
  quality report, per the entry above. Profile version 4 widened what it
  carries in exactly two ways, and each gets its own entry below rather
  than a clause here.
- **A column of writing can now publish a sentence it repeats** (plan
  P4-D5, owner decision 1). Until the `long_tail_labels` rule, a column
  holding mostly one-off text published no value of itself at all. Now
  a column past the categorical ceiling that still shares one of its
  values with at least eleven rows publishes THAT value, spelled as the
  file wrote it, with its count -- so a free-text column of clinical
  notes in which eleven rows hold the same sentence names that sentence
  in the profile and in the summary beside it.

  **Eleven ROWS is not eleven people, and this is where that is said.**
  The floor counts rows, and the grain of the table is undescribed:
  eleven repeated cells can be eleven records of one person. The
  charter states that caveat for every floor-guarded fact; it now
  guards sentences, which can carry more of a person than a label does.
  Judge a column of writing on what its repeated sentences say, not on
  the count alone.

  What the rule does NOT do: it cannot be reached by lowering the
  floor. The detection line is the floor or eleven, whichever is
  larger, so a column with no eleven-row value stays free text at every
  floor, and no VALUE of it is published at any floor. What such a
  column does publish, since synthtwin gained the written-form census,
  is the SHAPE its cells were written in where enough of them shared
  one -- an all-different column of laboratory codes says that four
  hundred of its cells were four figures, a hyphen and a figure. A
  shape carries no letter and no figure of any cell: it is spelled from
  two placeholder characters and a closed list of marks, none of which
  a cell that has a shape may contain, so a shape is never a spelling
  any value of yours could wear. It is governed by the same small-cell
  floor as every other count. Raising the floor can only take
  columns OUT of the class. And the summary printed before anything is
  written lists every column whose labels will be visible, long-tail
  columns included -- read it there, before the files exist.
- **The quality report withholds numbers from its reader; it does not
  hide them from whoever holds the file** (owner ruling 2026-08-14;
  Phase 3 plan amendment A-P3-13, carried into the validation method as
  V5-A1). `synthtwin validate` may say about the file it checked only
  what `synthtwin profile` run on that file would publish about it, and
  where it may not say something it prints WITHHELD rather than the
  number. **What that protects:** the report itself, which is a file
  that travels - to a colleague, to a review office, to whoever is
  deciding whether to trust a twin. That reader may hold nothing, and
  the rule binds on every surface the report reaches, including the
  screen and every refusal. **What it does not protect against:** a
  person who has the checked file and runs the check again and again
  with descriptions they wrote themselves, watching which lines change.
  That sequence can narrow a number one report withholds - a count of a
  group smaller than the publication floor, the count of oddly written
  cells in a numeric column, the header line of a file the profiler
  refuses to describe. synthtwin does not try to stop it, and the owner
  ruled it out of scope for a stated reason: running the check on a file
  requires holding the file, and someone holding the file can read it.
  **What follows for you:** the control that matters is who may hold the
  checked file, not what its report withholds. The quality report says
  this on its own face, on every run.
- **The floor is a number the person running the tool may raise, and
  never lower below eleven** (owner, 2026-10-23, plan P4-D426, closing
  the ruling of 2026-08-14 and Phase 3 plan amendment A-P3-11 that let
  it be set to any whole number of 1 or more). `--smallest-group`
  accepts any whole number of 11 or more, and the whole workflow -
  profile, generate, validate - runs on the description it produces; a
  number under eleven, or anything not a whole number, is refused by
  every command with code 2 before anything is read or written, and
  `generate` and `validate` refuse with code 1, writing nothing, a
  description that records a floor under eleven. Lower floors exist
  only as an internal setting of synthtwin's own test suite and
  measurement drivers; it is not part of synthtwin's interface, and no
  option, environment variable, questions file or settings file reaches
  it. **What
  a lower floor would give up, and why it is closed:** at a floor of `f`, no value
  named in the description is held by fewer than `f` rows, and at `f = 1`
  every group is named exactly, a group of one row included. Where one
  row of the real table is one person, the description then publishes
  that a value exists together with how many people have it - the count
  is the disclosure, not a route to one - and the twin holds those counts
  exactly, so all six files a full run leaves carry them. **What it does
  not give up:**
  every floor-governed invariant of the contract still binds at the value
  the document carries, a floor of zero or below is still refused, and a
  hand-edited description is still refused for every other reason it was
  refused before. **What the product does about it:** since 2026-10-23
  it refuses the setting, because a twin is meant to travel freely
  (decision D7) and a count of a group that small is a disclosure the
  files would carry wherever they went. The warning a lowered run
  printed, and the sentence the summary, the generation report and the
  quality report put on their own face, are still written for a run
  made through the internal keyword, byte for byte.
- **Version 4 publishes the exact spellings of the labels the profile
  already names** (plan P2-D0 owner decisions 9 and 11). Through version
  3 a label left the machine in one settled form only: the producer
  trims the ends and applies a Unicode case fold before pooling, so
  `A`, ` a ` and `a` were one published label and the file's own
  spellings stayed behind. From version 4 each PUBLISHED label
  additionally carries `variants` - a map from each named spelling to
  how many rows are counted into it, which is not the same as how many
  wrote it that way; see the correction below - and `variants_withheld`,
  an
  anonymous map from an occurrence count to how many distinct spellings
  occurred that often. The generator cannot do without it: with the
  settled form alone, a column holding `A`, `a`, `B`, `b` comes back as
  `a, a, b, b` - four rows where the real column held four different
  values.

  **The delta is wider than "capitalization", and calling it that would
  understate it.** The fold is Python's `str.casefold()` applied after
  trimming, not an upper-to-lower mapping. So what version 4 publishes
  is every difference between two spellings BEFORE that fold: leading
  and trailing spacing, capitals, and the case-folding equivalences
  Unicode defines - which include pairs a reader would not predict, such
  as German `ß` and `SS`, which fold to the same identity and were
  therefore one published label in version 3 and are two named spellings
  in version 4 whenever both clear the floor.

  **What bounds it.** Every variant is governed by the same
  `small_cell_floor` as a whole label: a spelling fewer rows than the
  floor wrote is not named. Variants are forbidden on a label the floor
  itself withheld, and forbidden on every role that publishes no values
  - record numbers, free text, and numbers no format can hold. So no
  spelling crosses a line its own parent label had not already crossed,
  and the addition is bounded to labels the profile already publishes.

  **WHERE A SUB-FLOOR SPELLING'S ROWS GO, corrected here (2026-09-23).**
  This paragraph said such a spelling is "counted into
  `variants_withheld`, which names no spelling at all", and ruling 6 of
  2026-09-17 changed that: a spelling below the line is counted into the
  label's COMMONEST spelling first, because a multiplicity map keyed `1`
  states a count of one outright. **So above a floor of one the producer
  writes `variants_withheld` empty, always, and the number beside a named
  spelling is not a count of that spelling** - it covers every row whose
  own spelling settled to it. **Measured** on four labels each written
  nine times lower case, eight upper and eight with a leading space: each
  published `variants` holds one spelling counted 25, `variants_withheld`
  is `{}`, and no spelling the file wrote reaches eleven. The key stays
  in the contract, and a hand-written description may still carry it; at
  a floor of one it is empty for the opposite reason, nothing being held
  back. What this gives up is the ability to tell a label written one way
  from the same label written eight, which is the pooling the floor
  exists to perform; what it buys is that no map states a count below the
  floor.
  It is still a real widening of the source text that leaves the
  machine. Text elsewhere in this repository saying that case and edge
  spacing are not preserved was true of version 3 and is wrong from
  version 4 on. The profiler's own summary states this on every run.
- **Version 4 publishes how a numeric column's values were written**
  (plan P2-D0 owner decision 10). Every column of counts and of measured
  numbers carries `numeric_styles`: a map from a spelling style to how
  many cells were written that way, over exactly six enumerated styles -
  `plain`, `leading_zero`, `leading_plus`, `decimal`, `exponent_lower`
  and `exponent_upper`. **The fact is about form, and carries no value.**
  It records that seventeen cells were written with a leading zero; it
  records neither which cells nor what any of them held, and no
  magnitude and no spelling appear in it. The small-cell floor governs
  it exactly as it governs a label: a style fewer rows than the floor
  used is withheld and pooled into a counted remainder, so a single
  oddly written cell cannot be singled out. It is published because
  without it three columns reading `0`, `0.0` and `0e0` produce
  byte-identical descriptions, while an ordinary reader infers a
  whole-number column from the first and a decimal column from the other
  two - so a generator working from the description alone would silently
  change the type of a column that code developed against the twin will
  meet on the real table.
- **Version 5 names which of synthtwin's OWN words you typed after
  `--keep-value` or `--missing-value`** (owner ruling 2026-08-17; Phase 3
  plan amendments A-P3-27 and A-P3-28; contract 5 section 6). Through
  version 4 the settings block carried a declaration as a COUNT and
  never as text, because a declared value is compared against every cell
  of every column and could be data. **From version 5 it also names
  which members of a twenty-three-member list synthtwin publishes in its
  own contract were among the values you typed** - eighteen spellings it
  reads as "no value" (the empty spelling, `-`, `--`, `.`, `?`, `n/a`,
  `na`, `nan`, `none`, `null`, the seven spreadsheet error literals
  `#DIV/0!`, `#N/A`, `#NAME?`, `#NULL!`, `#NUM!`, `#REF!` and `#VALUE!`,
  and `NaT`), three stand-in numbers (`-9999`, `-999`, `9999`) and two
  placeholder days (`1900-01-01`, `9999-12-31`).

  **The list grew from thirteen to twenty-one at Phase 4** (plan
  P4-D6.2, owner ruling 2026-08-19), and the eight it grew by are
  machine artifacts: seven spreadsheet error literals and the
  absent-time literal a common data library writes. Every one of the
  seven has a folded form no human word collides with, which is the
  criterion that keeps words like `unknown` out. `NaT` does NOT meet
  that criterion - its folded form is a person's name - so it is the
  list's one EXACT-SPELLING member: it reads as "no value" only on a
  cell that is exactly those three characters, with no spaces around it
  and the capitals as written, so a column of names cannot be hollowed
  by it. What the eight buy: a column of numbers with a few artifact
  cells stops losing its whole distribution, so the twin of it is a
  column of numbers rather than text. The route for a table where an
  artifact really is data is unchanged: `--keep-value`.

  **AND `--keep-value` NOW COSTS SOMETHING IT DID NOT COST BEFORE, said
  here rather than left to be discovered** (residual R-P4-148, closed
  by the owner's ruling of 2026-09-03). A column of readings beside a
  word you kept as real data used to be described as LABELS: the word
  was published with its count and not one reading appeared anywhere.
  The compound role describes such a column as what it is, so its
  numeric half now carries a mean, a spread and a percentile ladder --
  and a ladder's rungs are values the column really holds. Nothing
  about which ROW holds a reading is published except on a table sorted
  by that column, whose published order (`row_order`) makes a rung's
  place in that order its row, and the ruling above covers the rest; what changed is that this option's page now has a
  distribution behind it where it used to have none.

  **What that gives up, at its size.** A reader of the settings block
  is told which of those twenty-three fixed words were typed, and nothing
  else. The field carries no count of cells, no column and no row; the
  MEMBER's spelling is written and never yours, so if you typed `" N/A "`
  the settings hold `n/a` and your spacing and capitals do not travel;
  and it is written identically whether or not the word occurs in your
  table, because it is computed from the command line without reading a
  cell. What a reader can still infer is said rather than waved away:
  people usually type a word because it is in their table, so a version 5
  settings block makes available a guess a version 4 settings block made
  only coarsely - not "one value was rescued" but "the value rescued was
  one of these twenty-three". **The word guessed at THERE can never be a
  name, a code, a diagnosis or a free-text answer, because a value
  outside that list is written nowhere in the settings.** That is a
  statement about the settings block and about nothing else in the
  document; the next bullet but one says where your own words DO go, and
  it is not a corner case.

  **What is not relaxed.** A declared value that is not one of the
  twenty-three is still recorded nowhere IN THE SETTINGS. Every publication
  class is unchanged: a column of record numbers, free text or
  unrepresentable numbers still publishes no value of the table. Every
  floor rule is unchanged. No column block publishes a fact version 4 did
  not.

  **Why it is published.** Without it, a researcher who rescues one of
  synthtwin's own words with `--keep-value` cannot check their own table
  against its own description: `synthtwin validate` re-reads the file
  under the rule the description records, and a description that does
  not record the rescue reads those cells as absences and reports
  failures that are not real. The profiler's own summary states this on
  every run where you named a value, which is every run this paragraph
  is about; it says nothing on a run with no declaration, because a
  sentence printed on every ordinary run is a sentence people stop
  reading.
- **A word you name with `--missing-value` is written into the
  description, and this document said the opposite until 2026-08-17**
  (review item P3-V9-F1; Phase 3 plan amendment A-P3-31). This is the
  one bullet in this section that corrects a false assurance rather than
  disclosing a new one, so it says the correction first: **a value
  outside synthtwin's twenty-three published words is written nowhere in the
  SETTINGS BLOCK, and that was never a statement about the whole
  document.** Two bullets above said it as though it were, and the
  profile's own summary page told the reader the same thing while
  printing the word four screens higher.

  **What is actually written.** A column counts a cell absent because
  the person named that cell's spelling, and the description has to say
  so or nothing can read the file back the way the profiler read it. So
  the spelling goes into that column's `missing_by_source`, character
  for character (contract 5 section 3.2, way 4), under the same
  `small_cell_floor` as any published label. Concretely: a column of
  sixty numbers and twelve cells reading a declared marker, at the
  default floor, publishes that marker with the count 12 - in the
  description, in the plain-language summary beside it, and on the
  screen. If the marker is a diagnosis code or a patient identifier, the
  description carries a diagnosis code or a patient identifier.

  **What bounds it.** The floor: a spelling fewer rows than the floor
  wrote is counted into `n_missing_withheld` and named nowhere.
  The publication class: a column that publishes no value of the table -
  record numbers, free text, numbers no format can hold - publishes an
  empty source map whatever made its cells absent (contract 5 C5-21).
  And the settings block itself, which carries the policy: no spelling
  of the person's own is in that block, exactly as the two bullets
  above say.
  None of those three bounds makes the general claim true, which is why
  they are written here as bounds and not as a denial.

  **What the product does about it.** A `profile` run that names a word
  of the person's own and writes it into the description prints an
  unmissable warning before either file exists, in the same register and
  the same place as the lowered-floor warning: it names the word, the
  column and the count, says why the description holds it, and says what
  to do if that word should not travel. The `--missing-value` help says
  it before the person types. The summary lists, on its own face, every
  word of theirs the description names, so a reader handed that one file
  can tell. The claim inventory in `tests/test_claim_inventory.py` holds
  every retention sentence in this repository to what the producer's own
  publication rules say it writes, so the next format change turns the
  suite red instead of leaving a false assurance standing.
- **Version 5 stores a declared spelling exactly, and escapes it only
  when it is printed** (same ruling; contract 5 section 4). A column's
  `missing_by_source` names the spellings that made its cells absent,
  under the same floor as any published label. Through version 4 each
  key was rewritten into a printable form BEFORE being stored, so a word
  holding an invisible character and a word holding the printable
  characters that stand for it published one key; from version 5 the key
  is the spelling character for character, and the rewriting happens
  where a key is SHOWN. **What that adds:** for a spelling the floor
  already permitted to be named, which of the spellings sharing one
  printable form it was. It is empty for every spelling made of
  characters that show themselves, which is every ordinary word. No
  group version 4 withheld becomes named, no count changes, and no row
  is identified. **In one corner it publishes strictly less:** version 4
  applied the floor to the rewritten key, so two different spellings
  that rewrite alike were counted together and could reach the floor
  although neither alone did; version 5 counts each on its own, so it
  names fewer groups there. Every page a person reads prints the same
  characters it printed before.
- **Version 6 describes HOW each column is written, not only what it
  holds** (Phase 4; contract 6 section 12.2, which is the authority
  this entry summarizes). Version 5's entries above stop at the reading
  of a cell. Version 6 adds shape. Each family is priced separately
  because they are not alike:

  * **Censuses of WRITTEN FORM** — `shape_forms` on the label roles and
    on `free_text`, the style census, the fraction-width census, the
    padded-field-width census and the whole-number field-width census
    on the ranges roles. **What they add:** how many cells were written
    each way — five characters wide, two decimal places, a leading
    zero. Every key of a form census is built only from `%`, `@` and
    the fixed mark list `parsing.SHAPE_MARKS`, whose members are
    characters no cell that HAS a form may contain, so **a key can
    carry no letter and no figure of any cell**. The list is named
    rather than counted here, because a count restated on a second
    surface is a count that goes stale there. All of them are
    floor-governed with a `(withheld)` pool.
  * **`shape_form_places`** and **`shape_forms_absorbed`** (lane
    CODES-1, plan P4-D439) — for each named form of a label column, the
    characters that at least the floor's HELD-BACK cells hold at each
    place, with no count; and the form the census counted its pool in,
    one of its own keys. A listed character is held by the floor's cells
    or more, counted in people beside a person column, and nothing is
    listed while any question offering `identifier` is open on the table.
    What a reader can take from it is which characters rare codes share
    place by place -- `T` before every tumour stage, `ICD10CM:` before a
    vocabulary's codes -- and combinations a held-back code may be: the
    twin writes such combinations, which reproduces real held-back codes
    in the twin (the owner's acceptance of 2026-09-18), never a count of
    one. A census that would FORCE whole spellings is refused, because
    it would name held-back levels and pin their counts inside 1 to 10.
    Its lists are read as a product, with every bound a reader holds: of
    the form's H held-back cells (read off the description's own
    counts), each listed character holds at least f (the line), each
    unlisted one at most f - 1, each held-back level at most f - 1, and
    a published spelling none. Choosing at each place some listed
    characters, or all of them and some unlisted ones, the cells holding
    a spelling of the product number at least H less what can miss each
    place; where that is above (N - 1)(f - 1), N the product's spellings
    no published spelling may be, every one of them is a held-back level:
    `Z99` on 10 cells beside 40 published codes, every place listing one
    character (plan P4-D439's repair 1); `X8` and `X9` on 10 cells each
    beside two stragglers, `X` listed beside `89`; `B0` to `B9` beside
    `A5` to `Z5`, `B` listed beside `5`, the unlisted letters holding too
    few cells to keep `B` off 95 of 345; and `X9` beside a published `X8`
    (its repair 2). Rows and people alike.
  * **`shape_form_cells`** — for a PUBLISHED label, how many of its
    rows wrote it in that label's own shape. It names no spelling and
    no form key, and it is **not** floor-governed, because it counts
    the rows of a label the floor has already admitted. What a reader
    can take from it is which held-back group of that level was written
    in the label's shape: presence and shape attached to an unnamed
    group. That is a widening of the held-back facts beside it, and it
    is the owner's ruling of 2026-08-31 (plan amendment A-P4-47), on the
    ground that a code's shape identifies nobody while category columns
    are what analysis code is written against. Those held-back facts
    are two since the owner's ruling of 2026-09-17 (plan P4-D201): how
    many labels the floor held back and the rows they covered together,
    and no longer the size of each one. A pooled total of one row still
    stands where the table holds it, since `n_present` less the
    published counts reads it; that limit is put to the owner.
  * **The empty stretches of a numeric range** — `empty_bins` and
    `empty_edges`. **What they add:** where the column has NO value.
    `empty_bins` is the one published fact of this format that names
    only where nobody is; `empty_edges` names the two values a stretch
    lies between and no group at all. Neither is under any floor, and
    the contract prices both in its own rows 20 and 21.
  * **More of the distribution** — `value_histogram`, `mode` and
    `mode_count`, `percentiles_between`, `n_distinct_values`, and on
    `numeric_unrepresentable` the two length bounds. **What they add:**
    a mode is an exact value of real cells, as the endpoints already
    were; the rest are counts and interpolated positions. A NUMERIC
    ladder's nine interior rungs are interpolated between the order
    statistics either side and are usually numbers no cell holds; the
    two ENDPOINTS are exact values of real cells, as they were in every
    earlier version.
  * **The roles Phase 4 added carry their own shape** — the affix pair
    on `affixed_number` (floor-governed by its own detection rule), and
    on `joined_numbers` the separator, the part and split counts, each
    position's written-width bounds and the two pairing aggregates. The
    aggregates are floor-free: they are computed over every row and
    name no cell. The affix pair and the separator are TEXT OF THE
    TABLE and are governed by their roles' detection rules, which is
    stated here rather than left in the contract because they are
    places version 6 publishes a spelling version 5 did not.

    **A third such place, added 2026-09-14: `group_separator`** on every
    numeric block, the mark a column writes between thousands. It is a
    comma, a point (only on a column declared to write its decimals
    with a comma), or empty, and it carries no value and no count. It
    is published only where the cells proving the mark reach the
    smallest group size AND outnumber the cells of four or more whole
    figures written without it, and never where a padded or exponent
    cell holds a comma (the stage 2 audit, 2026-09-14). So a published
    mark says the grouped cells reached the floor and outnumbered the
    bare ones, and a single grouped cell among bare ones publishes
    nothing.

    **A fourth such place, added 2026-09-14: `datetime_separators`** on
    every datetime block, how many cells wrote each mark between the
    day and the clock of a moment: the letter T, a space, or the letter
    t. Its keys are the tool's own three names for those marks, never
    cell text, and it carries no value. It is floor-governed like the
    offset map: a mark is named only where its count reaches the
    smallest group size, and the rest are pooled under `(withheld)`. At
    a size of one, the default until 2026-09-22, a name could stand for
    a single row's spelling, which was the posture the offset map had.

    **A limit, stated plainly** (the stage 2 audit, 2026-09-14). The
    marks are a closed list of three, and the offsets are not, so the
    pool is not always hidden the way the offset map's is. Where the
    census leaves exactly one permitted mark unnamed, the pooled count
    can only be that mark's, and it is attributed by elimination. At a
    raised floor, then, the pool of a census naming two marks is not
    hidden, and neither is the pool of a slashed stamp column, whose
    only permitted mark is a space.

    **Beside it, `all_at_midnight`**, a yes-or-no statement that every
    moment a column read stood at exactly midnight. It names no value,
    and it is published as yes only where the column's parsed cells
    reach the smallest group size. Where it says yes it tells a reader
    the time of day of every one of those rows, which the published
    ends and ladder already show for eleven of them.

  * **The literal prefix of a declared record number, by the owner's
    ruling of 2026-09-17** (item 1; contract 6 section 7.12a, plan
    P4-D202) — `layout_prefixes` on a column named with `--identifier`.
    **What it adds:** TEXT OF THE TABLE on a column that published none
    before: the opening every present cell shares, such as `REC`, `P` or
    `ABC-`, or the opening every cell of one published layout shares.
    It is a fragment of every value in its column and of no one value in
    particular; it holds no figure, a figure or letter of every value
    stands after it, and it is published only where the cells opening
    with it reach the smallest group size and the cells that do not are
    none or reach it too. The per-layout form is this version's reading
    of the ruling and is put to the owner. A local prefix — a
    department code, a site's own letters — is therefore on the page
    wherever a whole declared column wears it.

  **What none of it changes:** no cell of a nothing-publishing column
  is published, beyond the prefix above, the floor still governs every
  named spelling except where this entry says otherwise, and the description still carries no
  fact that crosses two columns beyond the chain's tables of counts over
  bands, which the floor governs. The authority is contract 6 section
  12, which prices every row of the inventory; this entry exists so
  that an institution reading THIS document is not told less than the
  contract says.

- **A sixth file: the questions file** (plan amendment A-P4-58). Every
  `synthtwin profile` run writes `<table>-questions.json` beside the
  description. **What it carries:** the names of columns whose reading
  the values cannot settle, a count of their cells, and a description
  of the SHAPE of what they hold — how many figures, how many padded,
  what separates two numbers. **It carries no value of the table**,
  which is a narrower promise than being anonymous and is stated at
  that width. It is written on every run rather than only where a
  column was ambiguous, so the handling rule that names the files a run
  leaves behind needs no conditional form. Like the other five, it is
  real-derived material and travels under the same rules.

- **OS-transparent network mounts.** If the operating system presents a
  network share as an ordinary local path, no portable program can
  detect that. Mount configuration is part of your environment, not
  something synthtwin can see.
- **Check-to-use races.** A hostile local process swapping a path between
  validation and use is outside the threat model, per the scope statement
  above.
- **A network-capable reader, fenced rather than unable.** The CSV
  reader synthtwin calls (`pandas.read_csv`) would open a URL or a
  remote storage location if it were handed one: the library is capable
  of network access even though synthtwin never asks it for any. The
  same holds for `pyarrow.csv.read_csv`, admitted for the fast reader
  (plan P4-D410), which resolves a text it does not recognise as a path
  through its file systems; it is fenced by exactly the controls below,
  and pyarrow's file-system and network modules are not admitted at
  all. Three
  controls hold that line, and they are what the offline claim rests on
  for this call. Two of them run at run time and they are the operative
  ones: every path reaching the reader has just passed
  `validate_local_path`, which refuses URL forms lexically before any
  file is opened, and the reader is handed the resulting path object
  rather than text the user typed. The third is the import scanner, a
  best-effort layer over those two: it enumerates `read_csv` and no
  other name from the library, so **no other pandas name can be written**
  in `src/`. That is narrower than "no other pandas API runs", and the
  difference is deliberate: reading an attribute of a value the library
  returned, subscripting it, or handing it to a built-in dispatches the
  library's own code without naming it, and `reading.py` does exactly
  that on every run (the frame's length, its `columns`, and a column by
  key). Attribute reads on returned values are held to an enumerated
  list and written method calls on them are refused; implicit dispatch
  is accepted on purpose and is the residual named above. The scanner
  also requires **every `read_csv` call site to carry,
  on its own, provenance the scanner recognizes** - the argument must
  trace, inside that same function, to `validate_local_path`. Be exact
  about what that does and does not mean: a second, correctly fenced
  call site scans clean and needs no plan-level change, while an
  unfenced one is refused wherever it is written. This is a fencing
  arrangement, not an inability. An
  institution that wants the inability rather than the fence runs
  synthtwin inside its own network-isolated environment, where the
  question does not arise. The same enumeration bans calling any method
  on the objects the library returns -- a data frame carries writers that
  reach a database or a URL on their own -- so those objects are read
  from and passed back to enumerated functions, never called through.
- **Code supplied by the caller.** A booby-trapped object or callable
  handed to one of synthtwin's public functions runs in the caller's own
  process under the caller's own authority. The boundary controls what
  synthtwin's own code initiates; it does not and cannot police the
  caller against themselves. Concretely: a subclass of a built-in type
  passes a type check and can override the very methods that check
  accepts, and the import-allowlist scanner reports no violation for
  that shape, because the overriding code is the caller's, not this
  project's. This is the same residual family as the two above - a
  property of the machine and the process the caller already controls,
  not a hole in synthtwin's code - and it is accepted on the same terms
  (plan D6 Amendment A3).
- **Printable-only streams scanned as text.** The decontamination
  scanner's decoder treats any byte stream that survives its strict
  decoding rules as text, even if a human would call the file binary. No
  format-classification guarantee is made for that set; a protected token
  inside such a stream is still detected as text.
- **Short numeric fragments.** Bare numeric fragments of one to five
  digits cannot be denylisted without matching every version number and
  decimal in ordinary public files. They are handled by the
  contributor-review controls below, not by the scanner.
- **One- or two-token common cells.** Cells composed entirely of common
  words and/or pattern-rule tokens (for example a two-token decimal
  sequence) fall below the distinctiveness threshold for the same reason
  and are likewise assigned to the contributor-review controls.
- **Source-exposed maintainer.** The maintainer's machine hosts the
  private prototype snapshot and its example artifacts in sibling
  folders; a common-word real value could be copied into ordinary source,
  and no machine-detectable control catches that class. The controls that
  actually exist: the hashes-only handoff (no plaintext from the private
  side ever crosses into the repo tree); the standing review rule that
  any commit adding literal string or numeric constants to `src/` or
  `tests/` carries the checklist line "no value copied from private
  artifacts"; the fixture rebuild guard for data files; and the policy
  that real data itself never exists on this machine - only in the
  compliant environment.
- **Compromised maintainer account.** See the narrowed tamper claim under
  Governance below.

## Supply chain

synthtwin has **five runtime dependencies**, on Python 3.11 and later
(plans P4-D409 and P4-D410, and lane FORMATS for pyreadstat), each pinned exactly and by hash, and each
reduced by the import scanner to enumerated names and held to the zones
it may run in. pandas is justified in writing in
`docs/plans/phase-1-profiler.md` (P1-D2) and reduced to `read_csv`,
which may be called only with a path the validator produced, and the
one `set_option` call that fixes its string storage. numpy is justified
in `docs/plans/phase-2-generator.md` (P2-D8) and reduced to
`numpy.random.default_rng` and the one `integers` call on the stream it
returns, the generator's, which opens no file at all; and, since plan
P4-D466, to ten array names in the one audited array helper,
`synthtwin.arrays`, in zones G and D through that one module, each a
computation on the arrays it is handed that opens, starts and loads
nothing. pyarrow and scipy are justified in
`docs/plans/phase-4-columns.md` (P4-D409): pyarrow reads (zone R) and,
once lanes adopt it, holds text as exact bytes; scipy's HiGHS searches
(zone D's search side, everything it exhibits re-checked in Python
integers) and its Cholesky pair fits the private self-test (zone P).
pyreadstat (lane FORMATS, the owner's ruling of 2026-11-23) reads SAS,
Stata and SPSS files in zone R, in `synthtwin.nativereading` alone,
reduced to `read_dta`, `read_sav`, `read_sas7bdat` and `read_xport`, each
fenced by the validated path and held to plain Python lists; pyarrow's
Parquet reader is admitted beside it on the same terms. No library writes
a twin: a Parquet, Stata, SPSS or SAS transport twin is written by the
standard library (`synthtwin.nativewriting`, zone W).
numba is OPTIONAL (the `polish` extra), gated by CI and absent on Intel
Macs. The licence texts of the libraries are gathered from their wheels
when the offline bundle is built and are never committed: the
decontamination scanner matches lines of numpy's, scipy's and pyarrow's
licence files, and wheels are binary files. The inventory by role, with
the question an auditor actually cares about answered per row:

| Role | Contents | Executes on a user machine? | Pinned by |
| --- | --- | --- | --- |
| Runtime, direct | `numpy`, `pyarrow`, `scipy`, `pandas`, `pyreadstat` | yes | bounds in `pyproject.toml` (floors installed and tested by the `minimums` CI job on Python 3.11); by hash in `requirements-install.lock` for the offline bundle, the only distribution (the owner's D3, plan P4-D416), and CI's institutional install |
| Runtime, transitive | `python-dateutil`, `six`, and (on Windows) `tzdata` - the closure pandas brings; `narwhals`, pure Python, which pyreadstat brings and synthtwin never imports; numpy is in pandas' and scipy's closures too. numpy was withdrawn at Phase 1 review round 1 because its REDUCTIONS made published statistics depend on row order; the profiler still computes those statistics itself in exact whole-number arithmetic, rounding once at the end, and the zones of P4-D409 keep every library float away from published bytes. What returned at Phase 2 is the generator's one random stream, reduced by the scanner to `default_rng` and one `integers` call; since plan P4-D466, the audited array helper `synthtwin.arrays` alone, in zones G and D, adds whole-number counting and arithmetic under proved bounds, stable sorts and elementwise float64 `+ - * /`, never a float reduction | yes | by hash in `requirements-install.lock`; the complete closure is also in `requirements-dev.lock`, consumed frozen in CI |
| Runtime, optional | `numba` with `llvmlite` (the `polish` extra), compiling the one audited polish kernel; not on Intel Macs | only where installed, and only once CI proves the kernel byte-identical (P4-D409 part 4) | by hash in `requirements-dev.lock`; not in the offline bundle, whose lock is `requirements-install.lock`, until lane MPn's kernel is adopted on green vectors from the `numba-vectors` CI job (P4-D416) |
| Runtime, interpreter (the ready folder for Windows only) | python.org's embeddable CPython 3.14 for Windows x64, carried inside the folder; and its installer, carried by the folder's backup | yes, on the Windows computer that holds the folder | its version and the SHA-256 of both files in `tools/bundle/windows_python.py` (plan P4-D483), every program file's Authenticode signature checked in CI (the Python Software Foundation; Microsoft for the Visual C++ runtime files); until the pin is committed, trusted on first use after that check and named `-unpinned` |
| Test-only | `openpyxl`, `statsmodels`, `scikit-learn` (zone P: independent readers and second implementations) | no - contributor and CI machines only; `src/` never imports them | hash-locked in `requirements-dev.lock`, consumed frozen |
| Build frontend | `pip` / `python -m build` in CI | no | `build` is hash-locked in `requirements-dev.lock`, consumed frozen (CI fails on drift); `pip` ships with the runner interpreter, its exact version recorded in CI logs every run |
| Build backend | `hatchling` | only if you build from source yourself; never when installing a prebuilt wheel | hash-locked in `requirements-dev.lock`, which covers the complete build closure, consumed frozen (CI fails on drift) |
| Installer toolchain | the user's own `pip` | yes - it is your tool and a trust root you already hold | your environment |
| Artifact checker | `twine` (CI only) | no | hash-locked in `requirements-dev.lock`, consumed frozen (CI fails on drift) |
| Dev tools | `pytest`, `ruff`, `mypy` | no - contributor and CI machines only | hash-locked in `requirements-dev.lock` (floors declared in `requirements-dev.in`), consumed frozen (CI fails on drift) |
| CI platform | GitHub-hosted runner image; CPython installed by the SHA-pinned setup action; the runner's container runtime and git/OS tooling | no | **trust roots, not pins**: named concretely below the table; versions are echoed into the logs where the platform exposes them; a `-latest` label is never called a pin |
| Release tooling | no release workflow (plan P3-D8.5): the owner's own `git`, which makes the signed tag, and GitHub's `gh` command, which makes the release page and uploads its files, both on the owner's computer; the files themselves come from CI's `build` and `bundle-build` jobs and from the build tools above, run a second time on another computer | no | **trust roots, not pins**: the owner's tools; every file they upload is checked first against the SHA-256s of the two builds |

Everything pinnable is pinned (GitHub Actions by full commit SHA;
closures by hash); everything that cannot be pinned is named here as a
trust root rather than papered over. The unpinned trust roots, named
concretely:

- the GitHub-hosted runner image (its actual version is echoed into the
  logs from the runner context every run);
- the CPython interpreter installed by the SHA-pinned setup action (the
  exact interpreter and `pip` versions are recorded in the logs);
- the container runtime - the Docker engine the runner image provides -
  which starts the build container and enforces its `--network none`
  namespace;
- the git and OS tooling on the runner (checkout, shell, coreutils),
  which handle the repository before any hash-locked tool runs.

**The network-unavailable build [built].** The build job first verifies
and populates a local wheelhouse (wheels only, hash-required; source
distributions, VCS, editable, and local-path requirements are rejected,
so no build hook can execute before the boundary), then runs the entire
build inside a container started with `--network none` - an empty network
namespace, so no proxy, DNS, or egress of any kind exists for build code
at any level. The container image is the official CPython slim image,
pinned in `.github/workflows/ci.yml` as
`python:3.14-slim@sha256:a7fb1e634c4a578f9e0bd6327f11a3cde11b7a9395f48e24360c0988bcc5c2bc`
(the tag before `@` is human context only; the digest is the pin,
resolved from Docker Hub on 2026-08-07) - never a mutable tag alone; the
observed digest, in-container OS identity, and exact Python and pip
versions are verified and recorded. If the workflow's pinned digest ever
changes, this recorded value must change in the same commit. A deliberate HTTP fetch attempted
inside the same container must fail, demonstrated in a CI self-test.

**The supported institutional install path [built].**
`requirements-install.lock` pins the complete runtime closure by hash.
CI installs from it -- with `--require-hashes`, from a local wheelhouse,
with no index -- into a fresh virtual environment that has the socket
guard active, then installs the built WHEEL with `--no-index --no-deps`,
runs the command, and profiles a table built on the spot by a seeded
script. The wheel matters: installing from a source folder would make
pip fetch and execute a build backend that this lock does not pin, so
the documented procedure names the wheel and CI exercises exactly it. That
path is exercised on every run rather than described and never tried. No
package index serves synthtwin: the owner's D3 (2026-10-20, plan
P4-D416) makes the hash-checked offline bundle the only distribution,
and `pyproject.toml`'s version bounds govern only what the bundle and
CI install. Since the owner's decision of 2026-12-04 (plan P4-D578) the
libraries, never synthtwin itself, may instead come from the public
package index where a computer is allowed to download from it:
`scripts/install-from-public-index.sh` installs only the files
`requirements-install.lock` pins, each checked against its SHA-256,
built wheels alone, with the computer's own pip settings set aside, and
synthtwin from the wheel of the small package it sits in, with no index. The bounds are not guesses: the `minimums` job
installs exactly the declared floors on the oldest supported interpreter
and runs the whole test suite against them.

**The ready folder for Windows: a second form of the same bundle
[built].** For a protected Windows computer the same hash-checked offline
bundle is also made as a ready-to-run folder (plan P4-D483; the
workflow `.github/workflows/windows-bundle.yml`; its first green run
was on 2026-11-22, run 45084859899, and STATE names it): the
wheels of `requirements-install.lock`, every one checked by its hash,
installed by pip with `--isolated --no-index --require-hashes
--only-binary=:all: --target` into the `python\lib` folder of
python.org's embeddable Python 3.14, then the synthtwin wheel with
`--no-deps`; every file listed in `SHA256SUMS` and checked by
`START-HERE.bat` each time, before synthtwin starts; no installer, and no
`.exe` but python.org's signed `python.exe` and `pythonw.exe` (pip's
unsigned launchers are removed). THE TRUSTED START: that check guards
against a folder damaged or changed by accident, not against a folder
changed on purpose, because the folder's `python.exe`, the DLLs and
standard library it loads first and the check itself run before any
hash is compared, so a deliberately changed copy of them could skip
it; what covers the folder as a whole is the zip's own SHA-256, printed
by the build run and compared with Windows' `Get-FileHash` before the
zip is unzipped, the first step of both guides. Every command the
folder's window runs names its launcher or `python.exe` by its full
path, and the check refuses an extra program file beside the launcher,
so no stale or hostile program in the work folder or the folder runs in
its place. What it writes: synthtwin's files, beside the
table or in `--out-dir`, and the computer check's test file, removed at
once; no registry key, and nothing into its own folder, since every
library is compiled when the folder is built and it runs with `-I -B`.
The embedded
CPython is a PINNED COMPONENT under P4-D483: its version, the SHA-256 of
the embeddable zip and of the installer the backup carries
(`tools/bundle/windows_python.py`), and its signer, the Python Software
Foundation (Microsoft for the Visual C++ runtime files), every `.exe`,
`.dll` and `.pyd` of it checked for a valid Authenticode signature in
CI. Until a run's printed SHA-256 is committed as the pin, the build
trusts the files on first use after that signature check and names its
zips `-unpinned`, not for use on real data. Two checks refuse a folder
that would fail on a hospital computer: a path budget (no file path
longer than 159 characters and no folder longer than 147, so it fits
under any place of up to 99 characters (100 with its separator) with
long paths off) and a DLL closure (every DLL a library file imports is
in the folder or ships with every Windows 10 and 11 x64; the Visual C++
runtime never counts as shipped). CI unzips the folder, and its backup
(the Windows bundle above with python.org's 3.14 installer), on a clean
Windows runner with the network refused at three levels, each proven
before use (proxy variables at a closed local port, a firewall rule on
the very interpreter that runs, shown by its access-denied refusal, an
in-process guard that also refuses child processes and fails the run on
any attempt, even one a caller swallowed, for Python's own calls), runs
the trial a person types on both, once more under the guard on both
(the backup's Python installed fresh from the installer it carries),
holds the descriptions and twins byte for byte to each other and to
Linux, and keeps only the rehearsed zips, 90 days. What that rehearsal
cannot show: a hospital's own application control and antivirus, the
keys of a real console window, Windows on Arm, a library's native code
connecting by itself (refused by the firewall rule, but counted by
neither of the two upper levels if swallowed), and what python.org's
installer does outside the firewall rule (it runs before the denial;
its log is read for any download instead). Phase 6's standalone build
stays not started: nothing is signed by this project.

## How an IT auditor verifies each layer

1. **Offline claim.** Read `src/` - it is still a small number of plain
   Python files. Run the scanner in `tools/offline_scan` against `src/`
   and confirm it passes; make it fail by adding a disallowed import to
   a scratch copy. Run the test suite and confirm the socket-guard
   self-test fires on a deliberate connection. Read the clean scan for
   what it is: the best-effort layer scoped above, so the source read is
   what carries the boundary claim, and the caller-supplied-code
   residual stays open either way. For the one network-capable API in
   the allowlist, read each `pandas.read_csv` call site in `src/` and
   confirm that the argument comes from `validate_local_path` in that
   same function; that run-time check, not the scan, is what holds the
   reader to local files.
2. **Five direct runtime dependencies.** Open `pyproject.toml`; confirm
   `dependencies` names numpy, pyarrow, scipy, pandas and pyreadstat and
   nothing else, and that `requires-python` is 3.11.
   `python-dateutil` and the rest of the transitive row in the table
   above arrive inside pandas's own requirements, and
   `requirements-install.lock` pins the whole closure by hash. Then
   `grep -rn numpy src/`: every use is in the generator, and every one
   of them is `numpy.random.default_rng` or the single `integers` call
   the method specification fixes, or in the audited array helper
   `src/synthtwin/arrays.py` and its ten names (plan P4-D466) --
   `synthtwin doctor` imports
   `numpy.random` only to report that it loads, and the profiler, which
   is the half that reads the real table, imports numpy nowhere. Run
   `synthtwin doctor`: it names the version of every runtime library
   installed.
3. **Path rules.** Run the test suite on your platform; the Windows cells
   run the complete path and link-rejection suite, including the
   assertion that resolution is never invoked on link-containing input.
4. **Decontamination.** Run the scanner in `tools/decontamination` over
   the whole tree and confirm zero matches; verify the attestation
   signature against the pinned public key; recompute every publicly
   computable digest the attestation binds and confirm they match.
5. **Provenance.** Run the checks in `tools/provenance`; confirm no
   data-format file is tracked outside the fixture manifest and that any
   committed fixture rebuilds byte-identically from its committed
   generating script and seed.
6. **Build integrity.** In the CI logs, compare the recorded container
   image digest, interpreter versions, and the executing-environment
   package listing against the committed lock; confirm the egress
   self-test failed as required.
7. **Governance.** Read `.github/workflows/` and confirm every action is
   pinned by full commit SHA and that each workflow declares
   `contents: read` at the top level. Query the repository's Actions
   permissions through the GitHub API and confirm
   `default_workflow_permissions` is `read` and
   `can_approve_pull_request_reviews` is false. Do not expect a branch or
   tag ruleset to come back: those could not exist on the private
   repository, and the Governance section below records them as applied
   at the visibility flip
   with the exact API reason.
8. **The ready folder for Windows.** Before it is unzipped, compare
   `Get-FileHash -Algorithm SHA256` of the zip with the SHA-256 the
   summary of the public run of `windows-bundle.yml` that kept it
   prints: that value is not inside the zip, so it covers the files the
   folder runs before its own check. Then, in PowerShell on the computer
   that holds it, compare `Get-FileHash -Algorithm SHA256` of any file
   with its line in `SHA256SUMS`; run `Get-AuthenticodeSignature` on
   `python\python.exe` and the `.dll` and `.pyd` files beside it (the
   Python Software Foundation, or Microsoft for the Visual C++ runtime);
   read `BUILD-INFO.txt` (the commit, the Python release and every
   wheel's SHA-256) against that run and against
   `requirements-install.lock` at that commit. Change one byte of a
   library file in a copy and confirm `START-HERE.bat` refuses it before
   synthtwin starts.

## The decontamination model

synthtwin's development is informed by a maintainer-private prototype
built around a restricted study environment. Nothing from that
environment may appear in this repository: no values, no column
vocabulary, no identifiers. The mechanism:

- **Hashed manifest.** The private inventory of protected terms never
  enters the repository. Only SHA-256 hashes of normalized entries - full
  entries, each distinctive token on its own, and designated protected
  subphrases - are committed. The public scanner
  (`tools/decontamination`) normalizes and tokenizes every tracked file,
  every path, and every code literal by one fixed rule and compares
  hashes; any match turns CI red. There are no content exemptions: every
  tracked file, plans and reviews included, must scan clean.
- **Signed attestation.** A maintainer-side coverage tool emits an
  attestation binding, by SHA-256: the private snapshot digest, the
  extraction script, the frozen common-word list and pattern grammar, the
  private inventory, the public manifest, the complete scanner tree, the
  coverage tool itself, the entry count and matching parameters, the
  result, and the digest of the independent inventory review. The
  attestation is signed with the maintainer's SSH key.
- **Pinned key.** The verifying public key is pinned in this repository
  at `tools/decontamination/allowed_signers` (recorded in the
  repository's initial history) and recorded here:
  `ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIAO6FlktnDKn0LNiJ+e6bnRTtWAj8nlTKoY7oFo2SWXD`,
  SHA256 fingerprint
  `SHA256:rR6ITL4F2JAdAnBaIocCCf1N8cY5NmPrIx7ZjyXCsPM`. CI verifies the
  signature against the pinned key and recomputes every publicly
  computable digest; any drift, missing signature, or wrong key is red.
  Since version 0.1.0 the owner signs release tags with this same key
  ("Release integrity", below).
- **What the signature means.** Within the narrowed claim below, the
  signature authenticates origin against third parties.
  Maintainer-key compromise is the stated residual.
- **Class-B residual.** Generic text made only of common words, short
  numerics, and pattern-shaped tokens (dates, decimals, version numbers)
  is *not* denylisted - denying it would match every ordinary public
  file. That class is governed by the contributor-review controls in
  `CONTRIBUTING.md` and by the incident procedure below, and it is the
  reason a zero-match tracked tree is achievable without exemptions.

## Governance and the narrowed tamper claim

The repository **has been public since Phase 3's visibility flip on
2026-08-12** - the owner decision recorded in the Phase 3 plan, which
superseded the private-mode decision of 2026-08-07. Private mode decided
which governance controls could exist at all, so this section separates
what has been running all along from what the flip applied. What the flip
applied is in force as the activation record below says, each item with
its confirmation from GitHub's own interface.

### Controls active now

- **How changes reach the default branch.** Until the flip this was a
  one-maintainer private repository with no branch ruleset applied -
  direct pushes to the default branch by the maintainer, no pull
  request required - and the plan-landing commit itself travelled that
  way. From the flip, the ruleset in the activation record governs:
  pull requests only, the aggregate gate required, self-merge only
  after green. Every push runs the
  full CI gate and no change is treated as done until that gate is
  green, but nothing mechanically blocks a push whose gate later turns
  red. The pull-request-only enforcement is in the deferred list below.
- **Read-only Actions token (verified active).** The repository's
  Actions permissions were read back from the GitHub API on 2026-08-07:
  `default_workflow_permissions` is `read`, and
  `can_approve_pull_request_reviews` is false. That is the
  repository-wide default, so a workflow added later that omits its own
  permission block still receives a read-only token. The checked-in
  workflow additionally declares `permissions: contents: read` at its top
  level and uses no `pull_request_target` trigger. The readback is
  retained as a signed, digest-bound evidence artifact (endpoint URLs,
  GitHub's own response headers, and the repository's node identifier),
  and the exact commands to reproduce it are recorded inside that
  artifact; an auditor with read access can re-run them at any time.
- **SHA-pinned actions.** Every action reference under
  `.github/workflows/` is pinned by full commit SHA, and the build
  container image is pinned by digest, as recorded in the supply-chain
  section above.
- **Signed attestation chain.** The decontamination attestation is
  signed with the maintainer's SSH key and verified in CI against the
  key pinned in this repository; any drift, missing signature, or wrong
  key is red. See the decontamination section above.
- **The four guard jobs behind the aggregate gate.** `decontam`,
  `offline-static`, `provenance`, and `sensitive-paths` each run on
  every push and pull request, and the aggregate `gate` job goes green
  only when every job it depends on succeeded - a skipped or
  cancelled job counts there as a failure, not as a pass. Since the
  suite was split across shards (landing D) those jobs are `lint`,
  `types`, `tests`, `shard-coverage`, `build`, `decontam`,
  `offline-static`, `provenance`, `sensitive-paths` and `minimums`, and
  the count is not repeated here: `gate` names them and fails on any
  one of them, and `shard-coverage` is the one that holds the sharded
  `tests` and `minimums` matrices to having run every collected test
  file, exactly once between them.
- **Sensitive-path surfacing.** For any pull request touching
  `.github/workflows/**` or `tools/**`, CI emits a non-failing warning
  annotation and writes the changed sensitive paths to the job's step
  summary; an error while computing that path comparison fails the job.
  At release time, sensitive-path changes are collected from the git
  history for the release notes. No label is applied, deliberately:
  applying a label would require widening the workflow token beyond
  `contents: read`, so no label-writing permission exists, and the
  read-only token is the control valued higher. This mechanism was
  ratified by code-review round 3 as plan amendment A2 and is in effect.
- **Account.** The owner confirmed on 2026-08-07 that two-factor
  authentication is enabled on the hosting account. That dated owner
  statement is the whole of the account claim: the automation token does
  not expose account settings, so this is not an independent API
  verification, and it was re-checked at the visibility flip. Two
  further account practices - offline storage of recovery codes, and
  the absence of shared credentials - were **attested by the owner at
  the flip (2026-08-12)** and are recorded here on that attestation,
  which is the whole of the claim.

### Controls applied at the visibility flip - THE ACTIVATION RECORD

**The flip was executed on 2026-08-12**, immediately after the Phase 3
plan landed at commit 2bf39079f7af32e5f73d29968637360d1ee461a8 with the
full CI gate green. This account tier cannot create branch or tag
rulesets on a private repository at all (the rulesets API refuses with
HTTP 403, "Upgrade to GitHub Pro or make this repository public"), so
each item below was applied at the moment of the flip and then
confirmed through the API; the confirmations returned:

- **Visibility:** `{"private": false, "visibility": "public"}`;
  unauthenticated API reachability 200.
- **Branch ruleset** `default-branch-protection` (id 20767221),
  enforcement `active` on `~DEFAULT_BRANCH`, bypass actors `[]`
  (`current_user_can_bypass: never`): `pull_request` (zero required
  approvals - pull requests only, self-merge permitted only after the
  required check), `required_status_checks` requiring exactly the
  context `gate` bound to the GitHub Actions app (integration 15368),
  `non_fast_forward` (force-push block), `deletion` (branch-deletion
  block).
- **Tag ruleset** `release-tag-protection` (id 20767236), enforcement
  `active` on `refs/tags/v*`, bypass actors `[]`:
  `required_signatures`, `update`, `deletion`, `non_fast_forward`.
  What these rules do was measured on 2026-12-21, when the owner ran the
  demonstration the Phase 3 plan makes a release precondition (P3-D8.2
  item 5, amendment A-P3-48) with suffixed tags that are never
  published as a release: a signed annotated tag, `v0.1.0-demo.1`, was
  accepted; an unsigned lightweight tag, `v0.1.0-demo.2`, was accepted;
  an unsigned annotated tag, `v0.1.0-demo.3`, was accepted; deleting
  `v0.1.0-demo.1` was refused ("Cannot delete this tag"); and moving
  `v0.1.0-demo.1` to another commit with a forced push was refused
  ("Cannot update this protected ref", "Cannot force-push to this
  tag"). So GitHub's `required_signatures` rule does not stop an
  unsigned `v*` tag from being created, while no `v*` tag, once
  created, can be moved or deleted. The three demonstration tags stay
  in the repository for that reason; their suffix keeps them outside
  the `v<major>.<minor>.<patch>` form a release takes. What protects a
  release is therefore the owner's signature on its annotated tag,
  which the owner checks with `git tag -v` before he publishes and
  anyone can check the same way, against the key whose public half and
  fingerprint this document records ("Pinned key", above; deferred
  item 8), together with the files' `SHA256SUMS` and the rule
  that the tag cannot be moved or deleted afterwards - not GitHub
  refusing an unsigned tag, which it does not do. A `v*` tag that
  `git tag -v` does not verify is not a release of synthtwin.
- **Fork pull-request run approval:**
  `{"approval_policy": "all_external_contributors"}`.
- **Re-verified at the same moment:** the Actions token remains
  read-only (`default_workflow_permissions: "read"`,
  `can_approve_pull_request_reviews: false`).

**The pre-flip battery** (Phase 3 plan P3-D8.0) ran clean at the flip
commit and is recorded in a signed note (SHA-256
`7d2081eb28966d7c03052ffc35236e18c7fc99ab2be2f726820e535fb9458b4b`,
signature
`ad9fe597b616f566f2b87e24134ee9ee9016534a12aa040cb5fd5f736df4309b`,
signed with the repository's attestation key in the
`synthtwin-attestation` namespace and verifiable against
`tools/decontamination/allowed_signers`): the tracked-tree content and
path scan; an all-objects history scan over every blob and tree entry,
reachable and unreachable, in which 66 never-committed, never-pushed
local index leftovers were found, pruned and re-scanned clean while
the publicly fetchable object set was clean in both passes; the
offline import scan; the provenance check; and the maintainer-private
scanner coverage battery (2065/2065 entries detected end-to-end
through the public scanner, zero misses).

The list below is the ratified control set the record above applies.

The deferred branch and tag controls are exactly these eight:

1. repository visibility itself, and its confirmation through the API;
2. default-branch pull-requests-only enforcement;
3. a required status check that is exactly `gate` (the aggregate job
   that fails unless every other CI job succeeded), bound to the GitHub
   Actions app;
4. force-push and deletion blocks on the default branch;
5. no bypass actors on that ruleset;
6. self-merge permitted only after a green gate - this is a one-human
   project, so self-merge stays allowed, but only behind that condition;
7. `v*` tag creation, update, and deletion restrictions (measured
   2026-12-21, in the tag ruleset above: update and deletion are
   refused, and creation is not restricted - a `v*` tag, signed or
   unsigned, is accepted); and
8. signed release tags, with the signing key recorded in this document,
   once releases begin (met on 2026-12-22 by the first release tag,
   `v0.1.0`; "Release integrity", below).

One further setting is deferred for its own recorded reason:

- **Fork pull-request run approval.** It cannot be set on a
  private repository: the API refuses the change with HTTP 422,
  "Fork PR approval is not allowed for private repositories." It is
  structurally unavailable rather than merely unset, and it is applied
  and verified at the visibility flip along with the eight items above.

**The narrowed claim, stated honestly:** the controls listed as active
resist *third-party* tampering. A compromised maintainer account, or a
dishonest maintainer, is a residual risk a one-person project cannot
eliminate. The compensating controls a user can verify independently
today are the SHA-pinned actions, the read-only workflow token, the
signed attestation chain and, since version 0.1.0, the signed release
tag, whose key is recorded here (deferred item 8). Trusted Publishing is
not among them: nothing is published on PyPI (plan P3-D8.5). No
insider-resistance is claimed.

## Release integrity [in force since version 0.1.0; evidence recorded below]

synthtwin is never published on PyPI (the owner's decisions of
2026-10-20 and 2026-12-07; plan P3-D8.5, which amends P3-D8.3 and
P3-D8.4 for that case). A release is a signed annotated tag named
`v<major>.<minor>.<patch>` and its page on GitHub, made by the owner by
hand: no workflow publishes anything, and the Actions token stays
read-only. Nothing below counts as done for a version until its evidence
is written down: in the version's release record under `docs/releases/`,
and, for what is made after that record, at the end of this section.
Each release requires:

- **The files:** the offline bundles, one per kind of computer, the
  small package, the synthtwin wheel, the source archive and the
  hash-pinned lock `requirements-install.lock`, built by CI's `build`
  and `bundle-build` jobs from the released commit's files.
- **Two builds compared:** the wheel, the source archive and the small
  package built a second time on another computer from a clean export of
  the same commit, with the build tools `requirements-dev.lock` pins, and
  each bundle assembled a second time from the same library wheels, each
  checked against the lock's hashes; the two compared digest for digest,
  a mismatch stopping the release. The Windows bundle is compared file
  by file inside its zip -- every file's bytes, name, time and mode --
  because the Windows runner's Python compresses with another library,
  so its zip's own bytes differ while its content does not.
- **Published hashes:** a `SHA256SUMS` file naming every file on the
  page, uploaded with them, and the same digests in the release record.
  The lock stands in for an SBOM: it names every library the files carry
  by exact version and hash.
- **The version agreeing:** the tag, `pyproject.toml`, `synthtwin
  --version` and the CHANGELOG's newest section;
  `tests/test_release_version_agreement.py` holds the last three to
  each other on every push.
- **The signed tag:** annotated and signed with the owner's key,
  registered with GitHub as a signing key, its target the commit the
  release record names, reachable from the default branch, with `gate`
  green for exactly that commit; the key's public half and fingerprint
  recorded in this document (deferred item 8). The tag ruleset does not
  refuse an unsigned tag (measured 2026-12-21, in the activation record
  above), so the signature is checked with `git tag -v`: by the owner
  before he publishes, and by anyone after, against that key.
- **Before the first publishing tag:** the demonstration, with suffixed
  tags, of what the tag ruleset accepts and refuses -- made on
  2026-12-21 and recorded in the activation record above: a signed tag
  accepted, an unsigned lightweight tag and an unsigned annotated tag
  accepted too, a tag deletion and a tag moved by a forced push
  refused; the per-release decontamination steps; and the control list
  re-verified through the API -- each recorded in the release record
  (Phase 3 plan P3-D8.2, amendment A-P3-48).
- **After the upload:** every file downloaded from the release page
  again and compared with `SHA256SUMS` and the release record, and the
  result recorded here with its date.

Not made, and stated so rather than implied: no Trusted Publishing and
no PyPI attestation, since nothing is published there; no GitHub
artifact attestation, since generating one needs a workflow token that
may write; and no generated SBOM file beyond the lock.

### Version 0.1.0, published on 2026-12-22

The version's own date, in `CHANGELOG.md`, is 2026-12-17. Its release
record, `docs/releases/v0.1.0.md`, was written before the merge, the tag
and the page existed. What was made after it is recorded here on
2026-12-23, read from git, from GitHub's API and from the files
themselves:

- **The release page:**
  <https://github.com/alfredocr05/synthtwin/releases/tag/v0.1.0>,
  published by the owner on 2026-12-22 at 15:15 UTC, with eight files:
  the six the release record lists, `requirements-install.lock` and
  `SHA256SUMS`.
- **The tag:** `v0.1.0`, annotated and signed by the owner on 2026-12-22
  (tag object `588d6ecc42f826b5a96c4ea6d33b133a61397d1b`), on the
  released commit `0f2dac17d17a107e181a2eb0876798ac555e024a`. GitHub
  marks it verified, and `git tag -v` reports a good signature by the
  key below.
- **The merge:** pull request 6, merged into `main` by the owner on
  2026-12-22 as `fb33e8bd9d2d50ebd01439b41731f6b79ff726cd`. It is a merge
  commit; its parents are `535f6417450d7eec584da78f97c39dba18b2ce51`,
  `main` until then, and `01b2003b8a942bf0de9d64c1e3aae6d413512800`, the
  commit that adds the release record on top of the released commit. So
  the released commit is reachable from `main`.
- **The signing key:** the owner's ED25519 key, the same that signs the
  decontamination attestation. Its public half and its fingerprint,
  `SHA256:rR6ITL4F2JAdAnBaIocCCf1N8cY5NmPrIx7ZjyXCsPM`, are recorded
  under "The decontamination model" above, and
  `tools/decontamination/allowed_signers` pins it. In the top folder of
  a clone of this repository, this checks the tag against it:

  ```
  git -c gpg.ssh.allowedSignersFile=tools/decontamination/allowed_signers tag -v v0.1.0
  ```

  One key signs both, so the residual stated above, a compromise of the
  maintainer's key, reaches release tags too.
- **The decontamination note:** the maintainer-private note of the
  release's decontamination steps (item 4 of the release record's
  preconditions), SHA-256
  `870169bfd3c39674e95e3be4841c5a2d59e0608b0b8a276ef65e0520229e54ce`,
  is signed with the same key in the `synthtwin-attestation` namespace
  (the signature file's SHA-256:
  `56ae7e52ec122ebfc38223522fabbec673560eccdbd607d24066b412bb3c43c9`).
- **The check after the upload (2026-12-22):** every file was downloaded
  again from the release page. There were eight; the seven that
  `SHA256SUMS` names matched it, and their digests equal those
  `docs/releases/v0.1.0.md` records for the published files.

## Incident procedure

If real-derived content ever reaches the repository's pushed history:

1. Rewrite history to remove it, force-push the cleaned history, and
   request cache and pull-request-reference purges from the hosting
   provider.
2. Notify the institution per its policy.
3. Record the incident in `CHANGELOG.md`.
4. Add the leaked surface's shape to the decontamination and provenance
   checks so the same class cannot recur undetected.

## Reporting a vulnerability

Use GitHub's private vulnerability reporting: the **Security** tab of
<https://github.com/alfredocr05/synthtwin>, then **Report a
vulnerability**. Please do not open a public issue for a suspected
vulnerability. This is a one-person project; reports are acknowledged as
fast as one person can, normally within a few days.

That page opens to everyone at the visibility flip; before the flip it
was reachable only by accounts the owner had granted access.
