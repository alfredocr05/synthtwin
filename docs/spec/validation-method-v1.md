# Validation method v1 — measuring a written table against a description

**Status:** revision 0, written before any validator code existed, under
the Phase 3 plan (`docs/plans/phase-3-product.md`), which governs on
every conflict. **Not ratified.** This is the third of the phase's
artifacts and the fifth governing document under the disposition seal.

**The validator SHIPPED, and this status line is not a claim that it did
not** (plan amendment A-P3-30). The clause above read "written before any
validator code exists", in the present tense, for as long as the
validator has existed — which is the stale-claim shape this repository
has now caught in five rounds. What is unchanged is everything the line
was for: this is still revision 0, it is still not ratified, the two
artifacts revision 1 owes are still owed, and the shipped tables are
still checked against this document rather than the other way round.
Amendments made since are numbered in place, each saying what it raises
or lowers.

**What this document fixes, and what revision 1 owes.** Revision 0
fixes the MEASUREMENT and the OBLIGATIONS: where a verdict comes from,
which facts are checked and at what grain, which are not checkable and
why, what a report may say out loud about a file nobody promised was a
twin, and what makes a check non-vacuous. Where the Phase 2 contract
says what a published fact MEANS and the Phase 2 method says how the
twin WRITES it, this says how a reader checks that the writing met the
meaning.

**It does not yet carry the two artifacts that make it an oracle**
(review item P3-C1-F5), and it says so rather than implying otherwise:
the COMPLETED entry table — every (fact, predicate, subcheck) row with
its kind and its named red case — and the report's normative byte
layout. Without those, two conforming validators could differ, and each
could then register its own fixtures as its own oracle, which is the
failure this project names by name. Both land in revision 1, written
beside the implementation and reviewed before the implementation is
ratified; the shipped tables are checked against this document, never
the other way round.

**What it does not fix.** No envelope of its own: every bound an
APPROXIMATED fact is checked against lives in
`docs/spec/generation-method-v1.md` G12 and is CITED here, never
restated, so the two can never drift apart. No cross-column check of any
kind: this version carries none, because the profile publishes none.
*Amended Monday 2026-11-09 (the landing that ships stage 6, plan P4-D464):* the
sentence holds of a description whose `statistical` and `grain` are
`null`, which is measured, reported and exited exactly as before; a
description that publishes a chain is checked between columns by V12
(and V13 where it publishes moments), on every shipped `synthtwin
validate` run. The words of V7.3 and V7.4 that a report prints are lane
CHc's claim text.

---

## V1. The boundary, the inputs, and what validation may touch

**V1.1 Two inputs, and nothing else.** The profile document, through the
same strict loader the generator uses (`contract.load_profile`, no
second loader and no relaxed mode), and one measured CSV. The generation
report is NEVER read: every fact about what the twin was allowed to do
is recomputed from the profile alone (V4), so no prose is an input to a
verdict.

**V1.2 The measured file may be anything.** Nothing distinguishes a
twin's path from a real table's, and a person will one day point this
command at the wrong file, or at the very table the profile describes.
The method is written for that: every rule below holds whatever the file
turns out to be, and V5 is the rule that keeps it safe to exist.

**V1.3 What validation writes.** One file, the quality report, through
the write transaction in its one-target form. Validation never writes,
moves, truncates or re-encodes the measured file or the profile, and the
report may not resolve onto either of them by path, by resolved path, by
link, by alias, or by a substitution between the check and the write.

**V1.4 What validation never imports.** The generation module. The
corner classifier of V4 is independent code written from this document,
and a validator that called `plan_generation` would share every planner
defect with the generator it is checking — which is the one thing a
second opinion may not do. No random number generator is constructed or
consumed anywhere in the validate path.

**The windows of generation method G12.2 and G12.3 are drawn from the
description alone** (landing 2b.1, part 2). The widest stratum they read
is G5.6's `g_max` — G5.2a's cap, read off the block the numbers are
described by and, where that block's mode pair is withheld, off the
description's own `small_cell_floor` (landing 2b.1, repair) — and
nothing here rebuilds the generator's layout or
estimates it: the two estimates that stood here, an even split and a
longest plateau, were each narrower than the strata the construction
built, and accused twins it had built. The twin's own report reads the
same number off the same block and reads the ladder at the same exact
fractions, so the two reports print one window, and the suite holds the
two writings and the oracle's to that where all three may be imported.
The one exception is generation method G5.6's: where the generator's
carrier and reach steps move a stratum past the cap, the twin's own
report widens to that stratum and this report, which cannot see it, does
not.

**V1.5 The reading is derived from the profile, never guessed.**

- The header is present exactly when `source.header_source` says the
  names came from the file. A twin whose names were generated is read
  first-row-as-data. The profiler's automatic header detection is never
  invoked here.
- **Where the names were generated and the description is of a WORKBOOK
  that counts rows above its table, the records start at the row the
  description starts them on** (the owner's ruling of 2026-09-17, item
  8; plan P4-D232). A description written where the first row could not
  be told from a record keeps the rows above it as furniture and
  publishes their count, so a reading that took every row from the
  sheet's first would hold one row more and the very file the
  description was written from would miss `rows.n_rows` and
  `workbook.rows-above-header`. Measured: a titled sheet of 40 records
  missed fourteen obligations on both its twin and its own book, and
  holds every one of them read this way.
- The expected column count, and the expected names where a header
  exists, are known before the first byte is read.
- A profile publishing `n_rows: 0` leads to the degenerate forms of V6.4,
  which the profiler's own reader refuses and this one accepts.
- Every other reading refusal the profiler catalogues is reachable here,
  in the parameterized form of V9.

**V1.5-A1 Two questions are settled before the reader is called, and the
walk that settles them is bound to the reader it stands in for**
(2026-08-14, review item P3-V3-F6; the plan's amendment A-P3-6 clause 3
is the ruling and this follows it). Whether the file's first row can
name a table's columns, and whether the file holds any rows at all, are
settled ahead of the reader so that a structural mismatch stays a
reported MISS rather than becoming a refusal that quotes what it found
(V9). That makes the walk a SECOND READING of the same bytes, and a
second reading that disagrees with the first is a defect wherever they
can differ — not only where they were caught differing:

- it reads under the shipped reader's own limits, taken from the
  reader's own published names rather than copied. The reader raises
  the `csv` module's field size limit for the length of its pass; a walk
  running under the interpreter's default parsed a conforming twin's
  header and stopped, and the twin was reported as a file with no rows;
- it reads the file's characters without translating line endings,
  because the reader translates none;
- and where it cannot finish, it says so rather than handing back what
  it reached. A file neither reading can parse is a catalogued refusal,
  and a report built on a partial walk is a report about a file nobody
  read;
- and both questions are asked of the text the reader SETTLED ON, not
  of the UTF-8 reading alone (2026-08-14, review item P3-V3-F3; plan
  amendment A-P3-7 clause 4). Asking the second one of the UTF-8
  reading and answering "this file has rows" where there was none sent
  a header-only file whose bytes are not UTF-8 on to the reader, which
  refused it, while the same file written in UTF-8 got a full report.
  The producer refuses both and publishes nothing about either, so
  which of the two answers came back was that file's own encoding, told
  by the shape of the reply.

The suite drives both readings over the same files, crossing the
boundaries at which they can differ, rather than testing either rule
twice.

---

## V2. The measurement: re-describe, then compare

**V2.1 The measurement is the profiler's own.** The validator builds a
description of the measured file with the SHIPPED producer — the same
role rules, the same fold, the same parsers, the same exact-fraction
quantiles — and compares that description to the one it was given. This
is what the contract's EXACT-OBSERVABLE means in as many words:
"recounted from the written twin CSV, independently of the generator's
own bookkeeping". Re-implementing seventy-two recounts beside the
producer's would be a second implementation of the profiler and would
drift from it; running the producer is the only way the recount is the
same measurement the description was made with.

**V2.1-A1 The producer holds one answer per spelling, which changes no
measurement** (stage 4 lane S4d, plan P4-D390). The measurement runs the
producer over the checked file, so how the producer holds a file of
millions of rows is how this command holds it. The rows that write one
spelling share one cell record, one date pair, one sort key, one day
number and one text of the survey, each memo holding at most 65,536
different texts (`parsing.SPELLING_MEMO_TEXTS`) unless it has answered
as many rows as it holds; past that bound a text the memo refuses is
noted with its answer, in two maps of at most 8,192 texts each
(`parsing.SPELLING_MEMO_NOTED`), and taken when it is met again, so it
shares its first answer from its second sighting (Codex's review of the
lane), and only a text whose sightings past the bound are always more
than 8,192 new texts apart is answered once a row, as before the lane;
the map of each folded label's spellings
holds only the labels some cell wrote otherwise than the label itself
(`taxonomy._label_spellings` answers the rest with the label and its
count); and each column's census reading is let go once that column is
described. Every answer is the one a reading per row gave (a mode of
zero keeps the sign its last cell wrote), so no description and no
check moves; only how many objects hold them does.

**V2.2 The settings it re-describes under** are the profile's own,
field by field, exactly as the Phase 3 plan's P3-D3 table fixes them.
Every classifier and publication threshold is read from the profile's
`settings`; both declaration tuples are DERIVED from the profile's own
published text, because the SETTINGS BLOCK deliberately records no
declared spelling and the column blocks publish them anyway (V2.3);
`forced_identifiers` is applied, so a declared identifier is described
as one; and the read mode comes from `source.header_source` rather than
from any settings key. A sixteenth key, or a key skipped, is a defect in
the validator.

**V2.2-A1 The missing tuple was EMPTY, and the reason it gave was true
of a twin and false of a table** (2026-08-14, review item P3-V4-F1; the
plan's amendment A-P3-15 clause 1 is the ruling and this follows it).
This clause read "the two declaration tuples are EMPTY, because the
contract deliberately does not record declared spellings", and the plan
gave `declared_missing_values` the reason "genuinely absent from every
twin, whose absent cells are written empty". The twin is not the only
file this command is pointed at (V1.2): the OTHER one is the table the
description was written from, and that table is exactly where a
`--missing-value` spelling still stands in the cells. Twelve `XX` cells
in such a table were read back as data, the column re-read as free
text, and seven obligations came back MISSED against the table's own
profile; declared as the number `-777` instead, seventeen did.

**V2.2-A3 The 12-hour declaration is carried less the layouts whose
fields name the 24-hour face** (landing R2b, plan P4-D383). A layout
column published at `{HH}:`, `{H}.` or a compact `{HH}{MI}` was read on
the 24-hour face whatever was declared, and its name under
`forced_twelve_hour_clocks` is set aside for the re-description: carried,
it takes the checked file's `{HH}` onto the dial at `{hh}`, and both the
twin and the unchanged source of a description R2a's producer wrote of a
declared SAS column missed the column's format (exit 3). Every other
declared column is carried as written, a dial layout among them.

**V2.2-A2 A reading the description took from the values is carried
over the way a declaration is** (2026-09-15, profile plan P4-D40). A
column the description gives `joined_numbers` WITHOUT naming it in
`forced_measurements` was read by the producer's rule for two plain
whole numbers joined by a slash, which stands after the long-tail rule.
Which of the two reads such a column turns on whether one whole reading
repeats in the long-tail line's count of rows, and that is a property of
the sample: a faithful twin, whose two positions are paired at random,
repeats its commonest reading more often than the real table did, and
measured over 80 round trips of blood pressures at 1,200 to 5,000 rows,
22 twins re-read as a long tail and reported their role MISSED where
the declared column passed on the same cells. So the validator hands the
producer the names of those columns, derived from the description's own
column roles and settings and from nothing in the checked file, and the
producer tests that one reading just before the long-tail rule for them
and changes nothing else. **What is carried is the reading and not the
verdict.** A file whose cells are not such pairs is not read as them and
falls to the ordinary rules, so its role MISSES (a hyphen-joined file is
pinned in the suite); every published fact of each position is still
recounted; and a column the description gave another role is re-read
with nothing carried. **What it does not reach:** `synthtwin profile`
passes nothing, so a plain re-profile of such a twin can read a long
tail, exactly as a second sample of the real table can.

**V2.3 The kept set, derived from the profile** (Phase 3 plan owner
decision 8, as amended). A twin can validly hold a spelling the
profiler would otherwise read as an absence, by three published routes,
~~and all three are recovered~~ **— and all three are WITHDRAWN by
V2.3-A4 below, which reads the kept set out of the settings block
instead. They stand here as the record of what version 4 forced**:

- every key of every published level's `variants`, as an exact
  spelling;
- every `sentinel_verdicts` candidate whose `reason` is exactly
  `kept_by_you`, matched at the profiler's own declaration-matching
  identity — numeric identity for a numeric candidate, never a byte
  comparison;
- every published `levels[].label`, at the FOLDED identity: a measured
  cell counts as data when its trimmed, case-folded form equals a
  published label's, which is the producer's own pooling rule.

**V2.3-A1 And a FOURTH published route, for the other declaration**
(2026-08-14, review item P3-V4-F1; the plan's amendment A-P3-15 clause 1
is the ruling and this follows it). What the person named as "no value"
is published too, and by a route of nearly the same kind: a column's
`missing_by_source` carries the spelling of every hole whose count
reaches `small_cell_floor` ~~exactly~~ **— as a report SHOWS it, which
is not the same thing and is corrected by V2.3-A2 below**. So

- every key of every published `missing_by_source` that is not one of
  this package's own placeholder names, not a spelling the built-in
  table already reads as an absence, not a spelling that reads as
  one of the three numeric stand-ins, **and not one the display
  boundary could have altered (V2.3-A2)**, is recovered into
  `declared_missing_values`, at the producer's own declaration-matching
  identity.

**Which keys those are is DERIVED, not guessed.** The producer has four
ways to make a cell a hole and no fifth: the person's declaration, by
spelling or by number; a blank; one of the built-in missing texts; and
a numeric stand-in the column's own verdict turned down. The three
exclusions above are the other three, each recognisable from the
description alone, so what is left can only be a declaration.

**V2.3-A2 The field is DISPLAY-ESCAPED and REPORT-ONLY, so the fourth
route reaches only what the boundary cannot alter** (2026-08-15, review
item P3-V7-F1; the plan's amendment A-P3-19 is the ruling and this
follows it). V2.3-A1 called `missing_by_source` the exact spelling. The
profile contract says the opposite in terms — section 5.4 makes its keys
the spelling "after passing through the display boundary that escapes
line, control and bidirectional formatting characters", and decision
13.5 draws the difference from `variants` deliberately, because a
variant is written back into a cell and a missing source is only ever
read.

**That boundary is not one-to-one, and the consequence is not a matter
of detail.** Seventy-two rows whose holes are spelled `X`, U+0001, `Y`
publish the key `X\x01Y`; so do seventy-two rows whose holes are spelled
with those six printable characters. The two whole descriptions come out
BYTE FOR BYTE ALIKE, so nothing this method may read tells them apart.
Reading the key as exact cost a verdict in both directions: the
control-character table missed seven obligations against its own
profile, and a file wearing the printable spelling PASSED against the
control-character table's description, with a census of zero missed,
although `synthtwin profile` under that description's own declaration
reads that file as free text with 72 present cells and no holes.

**So a key is recovered only where the boundary provably left it
alone.** The test is decidable from the key: no substring of it is a
form the boundary itself writes. Every text holding a display control
shows as a key containing such a form, so a key holding none has exactly
one reading, which is the key. A key holding one has at least two, and
this method does not guess between them.

**And matching the DISPLAYED form instead is refused, at the reason.**
Such a rule passes both tables above, and it is exactly what produces
the passing report: it re-describes the other file as the one the
description asks for. Any rule that passes the first passes the second —
V2.4-A4 clause 3's own reasoning about the kept-`n/a` gap, reached again
from the other declaration — and a report that hides a miss is worse
than one that states a miss it should not.

**What this route does NOT reach, stated at its size.** A declaration
whose cells sit below the publication floor in every column is pooled
into `(withheld)` and published nowhere; a declared value that IS one of
the three stand-ins cannot be told from the sentinel rule's own
judgment; ~~and a declaration whose spelling holds a character the
display boundary shows is published only in its shown form and is not
recovered~~ **— that third one is withdrawn by V2.3-A3 below, because
the format changed under it**. All three are named in V2.4-A4 below with
what they cost.

**V2.3-A3 The field is the EXACT spelling from contract version 5, so
the fourth route reaches every key. THIS RAISES** (2026-08-17, owner
ruling of that date; the plan's amendments A-P3-27 and A-P3-28 are the
ruling and this follows them; `docs/spec/profile-contract-v5.md` C5-1
and C5-N5 are the format).

V2.3-A2 above rested on two facts about version 4 of the profile
contract, and version 5 changes both of them.

- **The key crossed the display boundary before it was stored.** From
  version 5 it does not: `missing_by_source` stores the source spelling
  character for character and the boundary is applied where a key is
  SHOWN, which is the rule `variants` next door has always had. So the
  map is one-to-one again, the two tables of V2.3-A2's witness produce
  two different descriptions, and the exclusion that read "recover a key
  only where the boundary provably left it alone" has nothing left to
  exclude. It is withdrawn. `parsing.shows_only_itself` remains the
  property its own docstring claims and remains what makes the SHOWN
  surfaces safe; it is no longer consulted here.
- **The map mixed two key spaces.** Version 4 put `(blank)` and
  `(withheld)` into it beside the person's spellings, so a key had to be
  tested against this package's own class words before it could be
  trusted. Version 5 gives the map one key space and moves those two
  counts to `n_missing_blank` and `n_missing_withheld`, so a key reading
  `(withheld)` means cells of the table held exactly that text. That
  exclusion is withdrawn too, and withdrawing it is not merely a
  simplification: keeping it would walk past a spelling the table wore.

**Which exclusions remain, in full.** A key is recovered unless the
built-in table already reads it as an absence, or it reads as one of the
three numeric stand-ins. Both are recognisable from the description
alone and both are other producer routes rather than declarations.

**What it costs, and it costs nothing on this side.** Every subcheck it
moves, it moves off a false MISS or off a not-checkable line: the
control-character table's seven come back as checks and hold, and the
file that PASSED against the other table's description with a census of
zero missed now misses the seven it always owed. No file loses a check
and no new withholding appears.

**What it does NOT reach, and neither does any version of the format.**
A declaration whose cells sit below the publication floor in every
column is still pooled and named nowhere, unless the word is one of this
package's own, which version 5's settings block records for a different
reason. And a column whose publication class permits no value of the
table publishes no marker word whatever made its cells absent. Both are
stated as limits in contract 5 section 7 and both stay in V2.4-A4's list
below.

~~**What this clause does NOT change.** The reconstruction of the kept
side is untouched: contract version 5 records which of this package's
own words a `--keep-value` named, and this method does not yet read
them, so the head count of V2.4-A4 still asks its kept-side question the
version 4 way and still over-fires on every column of a description that
names a kept value. That is the safe direction and it is a stated limit
of this document until the clause that narrows it is written.~~
**THAT CLAUSE IS NOW WRITTEN. It is V2.3-A4 below, and this paragraph
is struck rather than deleted because it is the record of the limit
between the two stages.**

**V2.3-A4 The declarations are READ from the settings block, and the
three inferred routes of V2.3 are withdrawn. THIS RAISES** (2026-08-17,
owner ruling of that date; the plan's amendment A-P3-29 is the ruling
and this follows it; `docs/spec/profile-contract-v5.md` section 6 and
its C5-19, C5-20 and C5-K1 to C5-K5 are the format).

V2.3 recovered the kept set by INFERENCE from three facts a description
publishes for other reasons, because the settings block recorded a
declaration as a count and never as text. Contract version 5 records
which members of this package's own closed vocabulary — the ten
spellings and the three stand-in numbers of its section 14.1 — each
declaration named, from the command line and from no cell. So:

- **the kept set is `settings.kept_values.built_in_texts` and
  `settings.kept_values.built_in_numbers`, and nothing else.** The
  three routes of V2.3 are withdrawn. Contract 5 section 6.4 proves
  those two lists are the WHOLE of the kept side's effect on the
  reading rule: a rescue can only matter for a cell that would
  otherwise have been absent, and every way a cell becomes absent is
  reached only by naming a member of that vocabulary. The routes
  answered a question about a description's LEVELS, and a label is a
  spelling of a cell the producer read as a VALUE, so naming it as kept
  changed no cell's reading;
- **the fourth route gains a second half.** V2.3-A1's walk over
  `missing_by_source` stands unchanged, and beside it
  `settings.declared_missing_values`'s two lists are read the same way.
  A built-in word named as "no value" moves its cells from class
  `(text-code)` to class `(declared-missing)` (contract 5 C5-20); a
  stand-in number named as "no value" takes its cells out before the
  column's own sentinel rule judges them. Both were unrecoverable under
  version 4 and both were recorded as residuals; neither is now.

**What it costs, and it costs nothing.** Every obligation it moves, it
moves off a not-checkable line and onto a check. No file loses a check,
no new withholding appears, and no verdict that HELD stops holding.

**What it does NOT reach.** The two limits of contract 5 section 7, and
they are the same two V2.3-A3 leaves: a word of the PERSON'S own pooled
below `small_cell_floor`, and a word of the person's own on a column
whose publication class permits no value of the table. A word of this
package's own is now recovered in both of those cases, because the
settings block carries it whatever the floor and the publication class
did with its cells.

**The exclusions that remain, in full.** A key of `missing_by_source`
is recovered unless the built-in table already reads it as an absence,
or it reads as one of the three stand-ins. Both are still skipped there
— and both are now ANSWERED from the settings block instead of being
lost, which is what makes them exclusions rather than residuals.

**V2.3-A5 A recovered spelling is compared RAW, because the display
boundary is for a screen. THIS RAISES; it lowers nothing** (2026-08-17,
owner ruling of that date; the plan's amendment A-P3-33 is the ruling
and this follows it; review item P3-V9-F3).

V2.3-A3 above withdrew the exclusion that existed because version 4
escaped a key before storing it. It did not say what else that fact had
been holding up, and one thing was: the rule that decides whether a CELL
wears a recovered declaration put the cell through the display boundary
first, so that both sides of the comparison would be in the published
form. From version 5 the published form IS the raw form, so escaping one
side compared a text that had crossed the boundary with one that had
not.

**What that cost, measured.** Sixty numbers, twelve holes spelled `X`
U+0001 `Y`, five blank cells pooled below the publication floor: the
rule recognised none of the twelve, the column's cells were recounted as
though its own description read all of them as values, and SEVEN style
obligations came back WITHHELD on the table the description was written
from. A check that cannot fail is a defect by this project's own
charter, and on a file that really did violate two of the seven, those
two were withheld rather than MISSED.

**The rule, stated so it cannot come back.** Escaping is applied where a
spelling is SHOWN and nowhere else. No comparison in this method runs on
escaped text, on either side; the module that states verdicts calls the
display boundary nowhere at all, and the module that renders a report is
where a spelling meets a screen. The suite reads this off the parsed
source rather than off a promise.

**The rule is wider than this method, and the sweep for it found a
second site.** The profiler's summary asked "is this word one of
synthtwin's own?" of an escaped key and answered with escaped text. It
printed the same characters either way, because the page crosses the
boundary once and crossing it twice changes nothing — so the cost was
not a moved byte but a question asked about text no description holds.
Any surface that DECIDES something about a spelling decides it on the
spelling the description stores.

**V2.4 And the kept set governs only what PRINTS, never a verdict.** On
the check side an absence is BLANKNESS, by the contract's own rule for
twins: every absent cell is written as an empty field, so `n_present`,
`n_missing` and every count that depends on them are measured from
blank and non-blank cells alone, with no sentinel machinery anywhere in
the verdict path. ~~No gap in the reconstruction can move a verdict;
the worst it can do is withhold a measurement that could have been
printed, which is the safe direction.~~ **Those two clauses are false
as written and are withdrawn by V2.4-A4 below, which states what is
true in their place. No rule in this document may be re-derived from
them.**

**Which of V2.1 and V2.4 governs where they disagree, stated because
they can** (review item P3-C1-F4). The producer reads a cell equal to a
built-in missing marker as an absence, and residual R-P2-13 records
that a generated numeric value can BE such a text — so a conforming
twin's re-description can show an absence where the twin holds a
present cell. **V2.4 governs the verdict: present and missing are
counted from blank and non-blank cells, and the re-description's own
absence classification is not consulted for them.** Every count that
depends on presence is taken the same way. **And presence is not two counts alone** (review item P3-C2-F2): which
cells are present decides which cells a style map, a ladder or a
distinctness count is taken over, so EVERY measurement whose input is
the set of present cells is taken over the blank/non-blank split too,
and the re-description's own absence classification is consulted for
none of them. V2.1's re-description governs what does not depend on that
split — which role a column reads as, which label a value folds to, how
a cell is spelled — and it governs the disclosure gate of V5, where a
collision can only move a column toward MORE withholding, never toward
printing more. The two rules therefore never decide the same number: one
owns which cells are counted, the other owns how they read.

**How the split measurement is TAKEN, added because leaving it unsaid
cost a verdict** (amendment V2.4-A1, 2026-08-13, review item P3-V2-A1).
This clause said which cells a measurement is counted over and did not
say how a validator that may not re-implement a recount (V2.1) is to
count them. The first implementation read that gap as permission to
WITHHOLD every presence-dependent obligation of a column wherever the
two readings of presence disagreed — so one cell spelling a built-in
missing marker turned every level, distinctness and suppression
obligation of that column from a potential MISS into a withholding, a
file carrying none of its published labels exited 0 under "no checkable
obligation was missed", and any registered red case of V8 could be
defeated by adding one such cell to the column it targets. That is a gap
in the reconstruction moving a verdict, which the paragraph above
forbids in terms.

**So the measured file is described TWICE, by the same producer, over
the same cells.** The first description is the file's own — the
settings of V2.2 exactly — and it governs V2.1's side: how the cells
read, which role the column is, and the disclosure gate of V5. The
second is taken with absence pinned to BLANKNESS, by naming as kept data
every non-blank spelling the producer's own built-in tables would read
as an absence, and every measurement whose input is the set of present
cells is read off it. Running the shipped producer over a derived input
is not a second implementation of a recount, so V2.1 is met exactly as
before; and the second description governs no gate, because a
description built under it would say more about the file than describing
that file on its own would publish, which V5 forbids. Where the gate is
open and the split description carries no measurement of that kind at
all — the column, counted with every non-blank cell as a value, is not a
column of that kind — the verdict is MISSED, with no measurement shown.

**This amendment RAISES the obligation and lowers nothing.** Every
subcheck it moves, it moves from WITHHELD to a verdict; no bar is
weakened, no published fact stops being checked, and the only new
withholding it can produce is none. A property test over the shipped
fixtures and the whole registered red battery asserts the bound the
first implementation broke: no edit to a measured file can make it stop
missing everything, and no obligation goes silent unless the same run
also reports MISSED a check of that column which decides whether the
file's own description publishes such a measurement at all.

**Which check that is, and why naming only the role was false**
(amendment V2.4-A2, 2026-08-13, review item P3-V2-B-F5). A2 states the
last clause of A1; A1 stated it as "the same run also reports that
column's ROLE MISSED", and the widened red battery of P3-V2-B-F5 found a
conforming file the narrow form calls a defect. A column whose written
values reach both ends of what a number can hold is a column of numbers
and reads back as one, so its role is HELD and its role is RIGHT; and
the producer publishes about that column that its spread CANNOT be
held, and publishes no spread. V5.1 then forbids the report to state a
spread for it, so `moments.std` is withheld while the role stands. The
run is not silent about the reason: `type.std_unrepresentable` is a
published fact of its own and MISSES in the same report, which is the
sentence a reader acts on. **So A2 WIDENS which published fact may
explain a silence, from one to those that decide whether the
measurement exists at all, and it lowers no obligation:** no check
stops being made, no verdict changes, and every silence still stands
beside a MISSED check of the same column that says why. The narrow form
could not be made true of a correct validator, and stating it was the
defect.

**Where the split may be REPORTED, because A1 said which number to take
and not whether it may be shown** (amendment V2.4-A3, 2026-08-14, review
item P3-V3-F1; the plan's amendment A-P3-5 is the ruling and this
follows it). A1 gave every presence-dependent obligation its number from
the second description. It did not ask whether stating that number is
inside V5.1, and it is not always: the producer counts presence by its
own absence rules, the split counts it by blankness, and the two differ
exactly on the cells that are non-blank and read as holes. **How many
such cells a column has is a FLOORED fact**, published per spelling in
`missing_by_source` and pooled into one unnamed total below
`small_cell_floor` — which from contract version 5 is the field
`n_missing_withheld` rather than a key of that map, the same number
under a name of its own (V2.3-A3) — because a count of two cells sharing
a rare spelling is a count the floor exists to hide. So two files the producer describes
BYTE FOR BYTE ALIKE — fifty-nine labels and one empty cell, fifty-nine
labels and one `n/a` — received different verdicts, different censuses
and different exit statuses.

**So the split's number is taken where the file's own description names
the source of every missing cell, and the file's OWN description
supplies the verdict where it pools any of them.** Where every source is
named, the exact multiset of spellings the holes wear is published, so
the split is derivable from what describing the file publishes and
stating it says nothing new. Where sources are pooled it is not
derivable, and the description itself is the only reading inside the
envelope — it IS the description.

**The two presence COUNTS are settled on a weaker publication, because
they need a weaker fact.** They need only how many holes are non-blank;
every other presence-dependent measurement needs what those holes spell.
`missing_by_class` counts holes under this package's own five words, so
it is published for every role including the three that publish no value
of the table, and where its pooled remainder is empty the two counts are
inside the envelope even where the spellings are not.

**It is not a withholding, deliberately.** A silence here is one any
file could buy by writing a single marker cell, which is the defect A1
exists to close; answering this conflict by withholding would trade a
confidentiality defect for the vacuity V3.4 refuses by name. Every
obligation still lands on a verdict taken from one description or the
other, and zero new withholdings are produced on any file. **This
amendment LOWERS one bound and no obligation:** residual R-P2-13's
missing-marker collision can now cost a verdict rather than only report
detail, in a column whose own description pools its missing sources, and
that is stated in the plan rather than discovered. Every measurement
whose input is the set of present cells is settled this way, the style
clauses included: they recount the written cells, so where the split is
not published they recount the cells that description reads.

**What "no gap in the reconstruction can move a verdict" is worth, said
at its size instead of as an absolute** (amendment V2.4-A4, 2026-08-14,
review items P3-V4-F1 and P3-V5-F2; the plan's amendment A-P3-15 is the
ruling and this follows it). V2.4 promised that a gap in the
reconstruction can only cost detail. It cannot: A3 above takes the
split's number only where the FILE'S OWN description publishes the
split, that description is built under the reconstructed settings, and
a declaration the reconstruction misses is a spelling that description
reads as a hole. The gap therefore decides whether the gate is open,
and a gate that closes wrongly puts the file's own — wrong — count on a
verdict. Three clauses, and each says which way it moves.

**Clause 1 — the fourth route. THIS RAISES.** V2.3-A1 reads back the
person's `--missing-value` spellings from `missing_by_source`. Every
subcheck it moves, it moves off a false MISS: seven on a table declared
with a text marker, seventeen with a numeric one, and zero new
withholdings on any file. Nothing stops being checked.

**Clause 2 — the two presence counts come off the split DESCRIPTION,
not off a blank recount beside it. THIS RAISES, and it narrows
blankness.** V2.4 reads every presence-dependent obligation off the
split description; these two were recounted separately, and while both
declaration tuples were empty the two answers were the same number. They
are not once a declaration is recovered, and a report carrying both
disagreed with itself — 211 present beside a distinctness count of 199
taken over the cells that number claims. So blankness is narrowed to
what its own reason reaches: a cell is absent when it is empty, OR when
it wears a spelling the description ITSELF publishes as the source of
its holes. The reason V2.4 pinned absence to blankness is residual
R-P2-13 — a generated value can legitimately BE the text of a built-in
marker, and no file may be failed for colliding with synthtwin's OWN
vocabulary. ~~Nothing of synthtwin's own vocabulary is in the recovered
set, by construction (V2.3-A1's three exclusions).~~ **That sentence was
true of version 4 and is false from V2.3-A4, and the correction is
below.** **What it costs:** a
non-blank cell can now be absent to these two counts, so a generated
value that collides with a spelling the DESCRIPTION declares — not one
of the built-in table — is counted as a hole. That is R-P2-13's shape on
a declared spelling, it is bounded by the cells wearing it, and it is
recorded here rather than found.

**And the bound on that cost is WIDER from V2.3-A4, stated at its size
rather than left inside a withdrawn sentence** (2026-08-17, the plan's
amendment A-P3-29). The recovered set can now hold a member of this
package's own vocabulary, because the settings block says the person
named it as "no value". So a generated cell colliding with THAT word is
counted as a hole here, where version 4 counted it as data. Three things
bound it and none of them is an assumption:

- it reaches only a word the description ITSELF declares as "no value",
  never the built-in table at large — a description that declares
  nothing is untouched, and `_KEPT_OVER_THE_SPLIT` still names every
  built-in marker as data on it;
- it is the reading the description was written under. The producer
  read every cell wearing that word as a hole in every column of the
  table it described, so counting one as data here would measure the
  file under a rule its description was not written under, which is the
  error V2.4-A4 clause 1 repaired for a word of the person's own;
- and it is exactly residual R-P2-13's own shape — a generated value
  that equals a marker and re-reads as absent — on the one word class
  it did not previously reach. It is bounded by the cells wearing it,
  and under version 4 it was not smaller but hidden: such a description
  had that column's cell-counted obligations moved to NOT CHECKABLE
  wholesale (V2.4-A5), so no verdict could be wrong because no verdict
  was given.

**Clause 3 — what is still open, and why it does not close here. THIS
CLOSES NOTHING AND CLAIMS NOTHING.** ~~Two~~ **Three** gaps remain and
all of them are unrecoverable from what the contract publishes:

- ~~a `--keep-value` spelling that is one of the built-in missing texts,
  on a column that publishes no level carrying it — a column of numbers,
  of datetimes, of identifiers, of free text. Nothing in the document
  carries that spelling. The table it was written from reports
  `presence.n_present`, `presence.n_missing`, `counts.n_not_numeric`,
  `counts.n_left_out_of_statistics` and `counts.numeric_share` MISSED~~
  **CLOSED 2026-08-17, by the same decision the third entry asked for:
  contract version 5 records which members of this package's own
  vocabulary a `--keep-value` named, its section 6.4 proves those are
  the whole of what a rescue can change, and V2.3-A4 reads them. The
  five obligations above, and the two that joined them under the plan's
  A-P3-20 clause 3, are checked and every one of them HOLDS. The entry
  stands struck rather than deleted, because it is the record of what
  the format change was bought with;**
- a declaration of either kind whose cells sit below `small_cell_floor`
  in every column, pooled into `(withheld)` and named nowhere —
  **unless the word is one of this package's own, which version 5's
  settings block records for a different reason (V2.3-A4)**;
- ~~**a `--missing-value` spelling holding a character the display
  boundary shows** (added 2026-08-15, review item P3-V7-F1; the plan's
  amendment A-P3-19 is the ruling). `missing_by_source` publishes it in
  its shown form, two different spellings can share that form, and the
  two whole descriptions come out byte for byte alike. The table it was
  written from reports `presence.n_present`, `presence.n_missing`,
  `axes.role`, `axes.statistical_type`, `counts.n_not_numeric` and both
  distinctness counts MISSED — seven, the same seven V2.3-A1 took off
  the plain-marker table, given back on this class alone. What closing
  it needs is the same kind of decision the other two need: a change to
  what the profile publishes, not an edit to this module.~~ **CLOSED
  2026-08-17 by the decision this entry asked for: contract version 5
  stores the spelling exactly, the two descriptions differ, and all
  seven are checked and held (V2.3-A3). The entry stands struck rather
  than deleted, because it is the record of what the format change was
  bought with.**

**And reading the split anyway is not the answer, which is why this is
a ruling and not a repair.** Two hundred readings and one `n/a`, beside
two hundred readings and one `NULL`: the producer describes them BYTE
FOR BYTE ALIKE under the settings this method can build, the first meets
every fact a `--keep-value n/a` description publishes and the second does
not. Any rule that passes the first passes the second, and stating 201
present about the second states a count `synthtwin profile` run on that
file would not publish — V5.1. What closes it is a decision about what
the profile publishes, taken in the open; until then no sentence in this
document may say the bound of V2.4 is met.

**V2.4-A5 Where the reconstruction cannot be completed, the obligations
counted over that column's cells are NOT CHECKABLE and the report says
which and why — instead of printing a failure it cannot support**
(amendment V2.4-A5, 2026-08-16, owner ruling of that date; the plan's
amendment A-P3-26 is the ruling and this follows it). A4 clause 3 leaves
three gaps standing and records what each one costs: a table that is its
own description's perfect match is told it MISSED five, six, seven or
eleven obligations, with the numbers the incomplete reading produced
printed beside them. **That is the mirror of the rule this project holds
a passing report to.** A report that says a good file is bad, with
numbers, is a specific, plausible falsehood, and a reader who cannot see
the description's own limits has no way to disbelieve it.

**The description can always tell that the rule cannot be rebuilt, even
where it cannot rebuild it.** Two questions are asked of the description
alone and the UNION of them is taken, because neither alone is both
sound and complete:

- **per column**: are there cells the description says a declaration
  made absent that no brought-back spelling accounts for? Its inputs are
  `missing_by_class.declared_missing` and the published counts, in
  `missing_by_source`, of the spellings V2.3-A1's fourth route brings
  back;
- **per document**: does the settings block name more words, in either
  of the two ways, than the description carries? On the absence side
  this is asked only of a column whose `missing_by_class` publishes a
  declared hole or a pooled remainder — the producer counts every
  absent cell into one of five classes and pools any class below the
  floor into the fifth, so zero in both is a column no declared word
  appeared in. On the kept side no such count exists, because a rescued
  cell is PRESENT and no published number says how many present cells
  were rescued, so it is asked of every column.

**What it costs, at its size, and both directions are stated.** THIS
LOWERS what is checked on an affected column: every obligation of that
column whose measurement is counted over its cells becomes a listing,
and only `position.at` — measured from the file's names and column
count, never from a cell — stays a check. On the free-text witness that
is twenty-one of thirty-one checkable obligations moved, ten checks
left, where eleven used to MISS; on the numeric witnesses forty-three of
fifty-three, ten left, where seven used to miss. **The width is
deliberate and it is wider than the misses:** which obligations the
unattributable cells reach depends on the spelling nobody recorded, so a
rule that moved only the ones that missed on one marker would keep
printing false failures for another. THIS RAISES the report's
truthfulness in the same act: nothing is stated about the measured file
that the description does not support stating.

**And a report may not buy this back by looking at the file.** The split
between what is checked and what is listed is a function of the
description alone (V3.3), so the twin of an affected description carries
the same limit as the table — its holes are written empty and no marker
survives into it, but no reading of the description can know that. Two
files this description cannot tell apart therefore still get one report,
which is V5.1, and that is why the limit cannot be narrowed here.

**What is left open, named rather than found.** A file that really does
violate one of the moved obligations now returns exit code 0 with those
obligations named, because a not-checkable line is not a failure (V6).
The construction is the one V2.3-A2 records: one description, two files
it cannot tell apart, one of them conforming and one not. Both come back
at exit 0. What the report no longer does is claim to have measured
them. Narrowing this needs either a distinct exit status for a run whose
census is short, or a bound on each moved obligation drawn from the
count of unattributable cells — both are owner decisions and neither is
taken here.

**V2.4-A6 The question is asked of far fewer columns, and the two tests
it is asked with are narrowed to what version 5 makes decidable. THIS
RAISES; it lowers nothing** (2026-08-17, owner ruling of that date; the
plan's amendment A-P3-29 is the ruling and this follows it). A5's
routing is not withdrawn and not weakened. What changes is how often
the answer is "the rule cannot be rebuilt", and it changes in four
places:

- **The kept-side head count is deleted, not narrowed.** A5 asks it of
  EVERY column, "because a rescued cell is PRESENT and no published
  number says how many present cells were rescued", and the plan's
  A-P3-26 calls that the wider of its two costs. Contract 5 section 6.4
  proves the settings block carries the whole of the kept side
  (V2.3-A4), so there is no shortfall left for a head count to find.
- **The absence-side head count asks only about words of the PERSON'S
  own.** `n_declared` counts every value named; the two vocabulary
  lists name the ones that were this package's; the difference is how
  many were the person's, and the per-column walk of V2.3-A1 is what
  came back of those. A word of this package's own is written down
  whatever the floor did, so counting it in the shortfall would report
  a deficit that is not one. *(The words "every value named" were true
  of the field and made the subtraction an upper bound, which this
  clause read as exact; `n_declared` counts every DIFFERENT value named
  from 2026-08-17, and V2.4-A9 below is the correction. The walk
  returns keys, which is V2.4-A7's correction.)*
- **The per-column structural test is not asked where the publication
  class empties the source accounting.** ~~On a nothing-publishing column
  `missing_by_source` is empty, `n_missing_blank` is zero and
  `n_missing_withheld` is zero because of the CLASS and not because of
  the cells~~ *(amended by contract C6-126, plan P4-D85: such a column
  names the members of the published vocabulary its holes wore and
  closes N3's sum like any other, so the class empties nothing and the
  structural test is asked of it as of every column. What the class
  still empties is a spelling of the PERSON'S own words, which stays in
  the pooled remainder and is what the head count answers for)*, and
  contract 5's C5-N6 makes the two cases tellable apart
  from `role` and `structural_role`. A count-against-count test has
  nothing to read there; asking it anyway called every declared hole of
  such a column unattributable even where the word is in the settings
  block. The head count answers for that column instead.
- **And where it IS asked, a published key is matched to a recovered
  declaration at `settings.declaration_matching`'s own identity** — the
  exact number where both read as one, else the trimmed and folded
  spelling — rather than by exact key lookup. Exact lookup asked a
  narrower question than the producer asked and answered it wrongly
  twice: a declared stand-in comes back from the settings block written
  `-999` while the file wrote `-999.0`, and a word typed `" N/A "`
  comes back as the member `n/a` while the file wrote `N/A`.

~~**The union is still a union, and that is a soundness bound rather than
caution.** The head count counts WORDS and the structural test counts
CELLS. A declaration is matched by its folded spelling, so one declared
word can be worn by several published keys — ` XX ` and `XX` are two
keys of one word — and a head count of keys against a head count of
words can come out level while a second declared word is pooled and
lost. The structural test sees those cells and fires.~~ **The last
sentence is FALSE and is corrected by V2.4-A7 below. The structural test
is not asked at all on a column whose publication class empties its
source accounting, which is the third bullet of this same amendment, so
on exactly the description this paragraph describes NEITHER half fires.
The union is still a union and both halves are still needed; what was
wrong was the claim that one covers the other here.**

**What it costs, measured on the same witnesses A5 was measured on.**

| witness | A5's checks / moved | now |
|---|---|---|
| a rescued word on a column of numbers (route 1) | 10 / 43 | **53 / 0** |
| a rescued word on a label column (route 1) | 10 / 27 | **37 / 0** |
| an invisible character in a named word (route 2) | 53 / 0 | 53 / 0 |
| a cell spelling one of this package's class words (route 5) | 53 / 0 | 53 / 0 |
| a named stand-in number | 10 / 43 | **53 / 0** |
| a built-in word named on a free-text column | 10 / 21 | **31 / 0** |
| the person's own word on a free-text column (route 4) | 10 / 21 | 10 / 21 |
| the person's own word below the floor (route 3) | 10 / 43 | 10 / 43 |
| one word published, one pooled (route 3) | 10 / 43 | 10 / 43 |
| a word of the person's own that the table never held | 10 / 43 | 10 / 43 |

**The arithmetic of that table, written out so that no reader has to do
it and no later sentence can drift from it** (added 2026-08-17 by the
plan's amendment A-P3-38 clause 2, on review item P3-V9-F9). Ten rows:
FOUR reverse — the two rescued words, the named stand-in number and the
built-in word on a free-text column; FOUR stand — route 4's one, route
3's two, and the head count's own over-fire; and TWO never retreated at
all, reading `53 / 0` on both sides, because the format change closed
them a commit earlier. The plan's own table is these ten rows plus the
rescued stand-in number and the two controls, all three of which also
read alike on both sides, so its count is four, four and five. The
plan's prose said the retreat reversed on FIVE rows and is corrected
there.

**The over-fire that stays, and it is the last line of that table.** A
description naming two words of the person's own, of which the table
holds one, reports a gap that is not there. It is the safe direction —
obligations become not-checkable on a file that would have passed — and
closing it needs the description to say which named words the table
held, which is a fact about the table and not about the command line.

**Both of A5's residual risks stand on what is left**, at exactly A5's
wording: a file that really does violate a moved obligation comes back
at exit 0, and the TWIN of an affected description carries the same
limit as the table. They stand on the two limits of contract 5 section
7 and on nothing else, because those are the only descriptions left
that cannot be read back.

**V2.4-A7 The head count counts WORDS on BOTH sides. THIS RAISES the
report's truthfulness and lowers what is checked on one more shape of
description, in the safe direction** (2026-08-17, owner ruling of that
date; the plan's amendment A-P3-34 is the ruling and this follows it;
review item P3-V9-F4).

A6 narrowed the absence-side head count to words of the person's own and
said the difference is "how many were the person's, and the per-column
walk of V2.3-A1 is what came back of those". That walk returns KEYS. One
declared word can be worn by several keys — the same ` XX ` and `XX`
this amendment's own soundness paragraph names — so the comparison put a
count of keys against a count of words.

**The witness the struck paragraph got wrong.** Declare `XX` and `YY`. A
column of numbers publishes twelve `XX` holes and twelve ` XX ` ones; a
free-text column holds twelve `YY` holes and publishes no spelling of
anything, because its publication class permits none. Two keys back
against two words named is no shortfall, and the structural test is not
asked on that column at all — so `unrebuildable_columns` named nothing
and the free-text column reported ELEVEN obligations MISSED against the
table its own description was written from. A6's table row for the
person's own word on a free-text column (route 4), which records ten
checks and twenty-one moved, is true of the witness it was measured on
and was defeated by adding a second declared word to that witness.

**So the recovered side counts DECLARATIONS**, at
`settings.declaration_matching`'s own identity — the exact number where
the spelling reads as one, else the trimmed and folded spelling. It is
the sound direction and counting keys is not: what comes back is a
subset of what was named, so equality means every named word came back,
while a count of keys can exceed the number of words and mask a loss.

~~**The over-fire that stays is now TWO shapes, and the second is this
amendment's own cost.** Beside a description naming two words of which
the table holds one, a description naming two SPELLINGS of one word —
`XX` and `xx`, which the producer folds into one declaration while
`n_declared` counts the two somebody typed — now routes a column whose
reading rule IS rebuildable, measured at 43 obligations moved on a file
that passes every one of them.~~ **The second shape is CLOSED as of
2026-08-17 by V2.4-A9 below, on the condition this paragraph itself
named.** Both were the safe direction in A6's own sense, and both were
to close the day the description says how many DECLARATIONS were named
rather than how many values were typed; that day came, so one over-fire
stays and it is A6's.

**V2.4-A8 A stand-in number the description's own verdict reads as a
hole is not pinned to data. THIS RAISES; it lowers no obligation**
(2026-08-17, owner ruling of that date; the plan's amendment A-P3-35 is
the ruling and this follows it; review item P3-V9-F5).

V2.4 pins the measurement side to blankness, and V2.4-A4 clause 2
narrowed the pin once already: a cell is absent when it is empty, or
when it wears a spelling the description ITSELF publishes as the source
of its holes. The reason given there is the reason here. The producer
read every such cell as a hole in every column of the table it
described, so counting one as data measures the file under a rule its
description was not written under.

**That reason reaches the third way a cell becomes absent, and the pin
did not follow it.** Contract 5 section 3.2 way 3 publishes, per column,
a stand-in candidate with its verdict, its reason and its occurrences.
A 180-row column of 168 ordinary decimals and twelve `-999` cells, whose
description records `-999` as `read_as_missing`, reported SEVENTEEN
obligations MISSED against the table it was written from — both presence
counts, both distinctness counts, three other counts, seven ladder rungs
and all three moments — with the numbers the wrong reading produced
printed beside them.

**Nothing is CONSULTED, which is why this is a repair and not a
relaxation.** The pin is not applied to a stand-in number some column of
the description reads as a hole; the producer's own per-column sentinel
rule then answers, under the settings the description was written with.
Same rule, same cells, so the file the description came from agrees
exactly, and V2.1 is met as it is for every other measurement: no
recount is re-implemented here and `sentinel_verdicts` is not read a
second time.

**Where pinning to blankness is still required, and why.** Residual
R-P2-13 is the whole of the reason the pin exists: a generated value can
legitimately BE the text of one of synthtwin's own markers, and no file
may be failed for colliding with this package's vocabulary. That reason
reaches every cell the description passes no verdict on, and those stay
pinned: every non-blank built-in missing TEXT on every description, and
every stand-in NUMBER on a description no column of which reads it as a
hole. The blank spelling stays unpinned, because a blank is absent under
both readings.

**What it costs.** R-P2-13's own shape on the third class of marker: a
twin whose generated numbers include a stand-in the description settles
as a hole can have those cells counted as holes here. It is bounded by
the cells wearing that number, it needs the producer's outlier and share
rules to fire on the twin's own values, and it is the exposure the
GATE side has always carried, because the file's own description was
never pinned.

**Amended 2026-09-18 (plan P4-D6.4): the description's own verdict is
handed over, per column, and the rule is not asked again.** The owner's
ruling of 2026-09-15 has the twin write a judged stand-in's or
placeholder's cells as the source wrote them, where they were written
blank. The paragraph above then stops being enough, because it needs
the outlier and share rules to fire on the twin's own values, and they
need not: 400 whole numbers whose fence stood a few units inside
`-999`, beside twelve `-999` cells, gave five twins in eight whose
twelve cells the producer read as VALUES, and each missed obligations
while the real table passed. So the producer is handed, for each column
of the checked file, the candidates that column's `sentinel_verdicts`
publish as `read_as_missing` (a candidate the floor withheld by name is
not handed over), and reads each as missing in that column before any
arithmetic, a `--keep-value` still winning (C6-117). This IS a second
reading of `sentinel_verdicts`, and it moves no verdict on the file the
description was written from, because that file fires the rule on the
same cells. It moves one thing on any other file: a cell wearing a
candidate a column's description judged missing is counted absent in
that column whatever the file's own values would say, which is how a
spelling the description publishes as a hole is already read (V2.4-A4
clause 2). `missing_by_source` is then held on every key, a judged
key included.

**V2.4-A9 The head count's second over-fire is closed at the producer,
and one of the two over-fires A6 and A7 recorded is gone. THIS RAISES
what is checked on a class of description that was being routed away; it
lowers nothing** (2026-08-17, owner ruling of that date; the plan's
amendment A-P3-37 is the ruling and this follows it; review item
P3-V9-F7).

A6 reads the shortfall as "`n_declared` counts every value named; the
two vocabulary lists name the ones that were this package's; the
difference is how many were the person's". That subtraction was an UPPER
BOUND and this method read it as exact. `n_declared` counted keystrokes:
`--missing-value n/a --missing-value " N/A "` names one value twice, the
producer folds the two spellings into one declaration on the way into
`built_in_texts` and did not fold them on the way into the count, so the
document said two named and one member — and the shortfall read as one
word of the person's own that nobody typed. **Measured: ten checks left
of fifty-three and forty-three obligations moved to NOT CHECKABLE, on a
file that passes every one of them and whose reading rule is recovered
exactly.**

**Nothing on this side could have repaired it.** From the description
alone, `n_declared: 2` beside one vocabulary member is the same
description as one written by `--missing-value n/a --missing-value
WOMBAT`. The count and the lists were answering two different questions,
so the repair is the producer's: contract 5 C5-18 is amended to count
DIFFERENT values, at `settings.declaration_matching`'s own identity —
the same identity A7 made this method's recovered side count at. The
subtraction above is now exact rather than a bound, which is what this
clause always assumed of it.

**So A7's "TWO shapes" is one shape.** The over-fire that stays is A6's:
a description naming two DIFFERENT words of the person's own, of which
the table holds one. Whether the second was ever in a cell is a fact
about the table and no count taken off the command line settles it. The
one that goes is A7's own cost — two SPELLINGS of one word — and A7's
closing sentence named this as the condition for it: "both close the day
the description says how many DECLARATIONS were named rather than how
many values were typed."

**V2.4-A10 A built-in missing word a column publishes as the source of
its holes is not pinned to data either, and this corrects A4's own
sentence rather than adding to it. THIS RAISES; it lowers no
obligation** (2026-08-17, owner ruling of that date; the plan's
amendment A-P3-39 is the ruling and this follows it; review item
P3-V10-F4).

**THE CLAUSE CONTRADICTED ITSELF AND ONE HALF IS WRONG.** A4 clause 2
says a cell is absent to the measurement side when it is empty "OR when
it wears a spelling the description ITSELF publishes as the source of
its holes", and gives the reason in terms: the producer read every such
cell as a hole in every column of the table it described, so counting
one as data measures the file under a rule its description was not
written under. A8 repeats that reason and then names, among what stays
pinned, "every non-blank built-in missing TEXT on every description".
Both cannot stand. `missing_by_source` is where a column publishes the
spelling its holes wore, and a built-in word can be a key of it like any
other. **The first half is the one that stands.**

**MEASURED, on the plainest run this product has.** One column of sixty
numbers and twelve literal `n/a` cells, profiled with NO options at all.
The description publishes `n_present: 60`, `n_missing: 12` and
`missing_by_source: {"n/a": 12}`. Validating that exact CSV against that
exact description re-described it with `n/a` pinned to data, measured
seventy-two present and zero missing, and reported TWENTY-EIGHT
obligations MISSED at exit 3 — both presence counts, both distinctness
counts, `n_not_numeric`, eleven ladder rungs, three moments and the
rest. It now reports none, and both presence counts are HELD rather than
merely unreported.

**THIS IS NOT R-P2-13's CORNER, and the finding's own words are why.**
It happens on the SOURCE table, on the DEFAULT command, with nothing
typed and nothing generated. A generated value colliding with this
package's vocabulary is the residual the pin exists for; a spelling the
description names as the source of twelve of its own holes is the
description speaking.

**WHERE THE PIN IS STILL REQUIRED, and this is the narrower boundary
proved rather than asserted.** A built-in text stays pinned on a
description no column of which publishes it as a hole source. On such a
description the pin cannot move a verdict on the file the description
was written from, and the argument is structural rather than empirical.
For the pin to reach a verdict on a column, that column's own
description must publish its split (V2.4-A3): every absent cell of it is
blank, or is named by a key of `missing_by_source`. A cell the built-in
table made absent is not blank, so it has to be named by a key — and a
named key is exactly the publication this clause reads. So the two cases
are exhaustive: either the spelling is published, and it is unpinned,
or the column pools it and V2.4-A3 takes that column's verdicts from
the file's own description instead. What is still pinned, and asserted
to stay pinned: every built-in missing TEXT on a description no column
of which names it, every stand-in NUMBER on a description no column of
which settles it, and the blank spelling on every description, because a
blank is absent under both readings.

**WHAT IT COSTS, and it is R-P2-13's own shape on the first class of
marker.** A twin holding a generated value that collides with a built-in
word the description publishes as a hole source can have those cells
counted as holes here. It needs the description to publish that word, so
the table it was written from wore it at or above the publication floor,
and it needs the twin's own invention to land on that spelling in some
other column whose split is published. It is bounded by the cells
wearing that word, and it is the same exposure A-P3-29 took for a
built-in word the person declared and A8 took for a stand-in number,
said now about the one route those two left standing.

**WHAT WAS NOT CLOSED, at its size, and is closed by the owner's ruling
of 2026-09-17 (option A, plan P4-D200).** Where the SUBMITTED
description's column pools hole spellings -- its `n_missing_withheld` is
above nought -- the cells the blank split reads as values and the
measured file's own description reads as holes count as holes, so the
table the description was written from holds both presence counts. The
guard that proved the pool honest now checks the pool's TOTAL: those
cells count as holes only up to the published pool, and each one past it
counts as the value the split reads it as. A description that pools
nothing is therefore measured by blankness exactly as before, and the
round-2 witness -- a description of EMPTY holes and a file spelling them
`n/a` -- is still missed; so is a file spelling more holes than the pool
holds. The text below is the residual as it stood until that ruling.
The two presence COUNTS are read
over the weaker publication of V2.4-A3's second half — `missing_by_class`
says how many holes are non-blank without saying what they spell — so a
column whose non-blank holes are pooled below the floor still has those
two counts measured by blankness. Sixty numbers with six `n/a` cells and
six `N/A` cells at the default floor is that column: neither spelling
reaches eleven, the class map still names twelve non-blank holes, and
the two presence counts MISS while every obligation that needs the
spellings falls back to the file's own description. Two obligations,
never more; the plan carries it as residual R-P3-11 and the suite pins
its size. Closing it would reverse A-P3-5 clause 1, which bought the
weaker question deliberately, and that is an owner decision and not a
repair.

**V2.4-A11 The COUNT of a column's values is a third published fact
that decides whether a measurement exists at all, and a ladder rung or
a tail fact may go quiet beside it MISSING. THIS LOWERS NO OBLIGATION**
(stage 3, landing 3.3; contract 6.7a, invariants TL1 and TL4). A2
widened A1's last clause from the role alone to the published facts
that decide whether the measurement exists; the tail rule adds one of
exactly that shape. A column's two boundary percents are a function of
how many values it holds and of the smallest group, and of nothing
else: a file of a different count describes ITSELF with its ladder and
its tails at a different percent, so at the percent this description
names it publishes nothing, and V5.1 then forbids the report to state a
number there. The run is not silent about the reason:
`counts.n_used_in_statistics` is a published fact of its own and MISSES
in the same report, which is the sentence a reader acts on. Measured on
the every-role fixture with one cell of a column overwritten by `-999`:
227 values published against 226 read, `counts.n_used_in_statistics`
MISSED, and `ladder.p05`, `ladder.p95` and that column's four tail
distances withheld under the disclosure gate while its role stands HELD
and right. **No check stops being made, no verdict changes and no
obligation is lowered:** which obligations exist is still a function of
the description alone, and every silence still stands beside a MISSED
check of the same column that says why.

---

## V3. The entry table: what is checked, at what grain, in three kinds

**V3.1 An entry's identity is the triple (registry fact, profile
predicate, subcheck).** The registry fact is the (group, field) the
disposition registry carries, and the registry stays the authority on
its class. The profile predicate is the condition on the loaded profile
under which the entry applies — `always` for most; the named ones are
`header-written`, `zero-rows-headerless`, `zero-rows-headered`, and the
four corner predicates of V4. The subcheck is one obligation at the
finest grain the contract governs.

**V3.2 The subcheck grain, stated so it cannot be quietly coarsened.**
Each of the eleven percentile rungs separately, and ON EVERY LADDER --
numeric, date and clock alike -- each PUBLISHED rung against its own
window, a rung the tail rule withholds being a listing entry and never
a check (stage 3, plans P4-D328 and P4-D344). The two ENDS are exact
where a ladder publishes them, which is a legacy block written before
stage 3 or an end at least `max(small_cell_floor, 3)` rows hold; on a
tail block a published end is a HEAPED one and its check is one-sided,
because the rows beyond the boundary on that side are described by the
tail and not one by one. Each side of a column's TAIL
separately, and four obligations on each: its boundary, the count of
cells beyond it, and each of its two distances — or, where the tail
publishes which values it holds, those values as a set and its mean
distance exactly. Each published
style key. Each published level with its count, its `variants` map and
its `variants_withheld` multiplicity map. Each offset key. Each length
and word extreme. Each absent-cell obligation. Each byte-level rule of
V6.

**V3.3 Three kinds, and the partition is total over OBLIGATIONS.**

- an **executable subcheck** produces a verdict, and V8 binds it: it
  must carry a registered, named way to fail;
- a **listing entry** is an obligation the matrix itself says cannot be
  checked from a CSV — every REPORT-ONLY fact, the EXACT-CONTROL
  remainder that a CSV cannot evidence, and the structural facts of the
  zero-byte form. It produces no verdict, appears in the report's
  NOT-CHECKABLE census, and its failure mode is that census: removing
  its line is red against the report's exact-shape and golden tests;
- an **input-side entry** is a fact whose whole obligation lives on the
  profile — every LOADER-ONLY fact, and the profile-side membership
  rules of the STRUCTURAL containers. The contract says these impose no
  output obligation, so they may neither carry a verdict nor be listed
  as an unverified twin fact; the strict loader the validator already
  runs is what settles them, and the projection test asserts each is
  bound to a loader refusal or a structural loader rule rather than
  silently absent.

Totality is over obligations, not over facts: one fact may contribute
entries of more than one kind. `columns` contributes its profile-side
membership rule as an input-side entry AND its twin-side order rule —
that the list order IS the CSV's column order — as an executable
subcheck, which is the contract's own split. No obligation may be
unbound, double-bound, or bound to the wrong kind.

**V3.4 No vacuity, in either direction.** No executable subcheck may be
unable to fail, and no listing or input-side entry may be presented as
a check. Those are the two ways vacuity enters and both are refused by
name.

**V3.4-A1 And a THIRD way, which the first implementation found: a
verdict withheld because the VALIDATOR cannot take the measurement**
(2026-08-14, review item P3-V3-F4; the plan's amendment A-P3-6 clause 1
is the ruling and this follows it). WITHHELD says one thing and one
thing only: describing this file on its own would not publish what this
check measures (V5.3). It does not say that this code could not read the
value, and using it for that turns a gap in the validator into a silence
the reader cannot tell from a confidentiality rule. A column of quarters
reached the shipped validator that way — the generation method defines a
quarter's ordinal and applies both the ladder bound and the distinctness
bound to quarters, so eleven obligations were set, and every one of them
was WITHHELD on every file because the reading was written for the two
resolutions that name an instant.

**So every measurement this method takes in the ordinal space is taken
in the space the generation method fixes for the resolution the
description publishes, and that space is TOTAL over the resolutions the
producer can publish.** A published instant that names no point in its
own resolution's space is a contradiction between the strict loader and
this reading, not a fact about the measured file, and it is raised
rather than withheld. The suite walks the producer's own list of
resolutions, so a resolution added there without a reading here is red
on the commit that adds it.

**Amended 2026-09-14 (plan P4-D39): the space is fixed by the resolution
AND by `all_at_midnight`.** A column of moments whose every value stands
at midnight is generated in whole days and each day is written back with
a midnight clock, so this method reads it in the space of a column of
dates: its step, its reading allowance `u` and the unit it names a
distance in are a day's, whatever precision its midnight clock is
written at. A measured value off midnight in such a column is named in
seconds rather than rounded into a day it is not. What the day space
prevents is a conforming twin being called out of place by windows
drawn in seconds. **On its own clock only** (landing 2b.3, 2026-09-15):
a column wholly at local midnight on the `utc` clock publishes instants
that do not stand at midnight on that clock, and is read in seconds.

**Amended 2026-09-15 (landing 2b.3): the marks and the values at midnight are
obligations.** They were listed, never checked, and a space column
rewritten with a `T` and a midnight column moved to 09:30 both passed
with nothing missed. Each is now measured off the file's OWN
description, made by the same producer under the same declarations and
floor, so the real table meets its description by construction:

- every mark `datetime_separators` names is a floor-governed count
  (`marks.<name>`), its window running from the published count to the
  published count plus the `(withheld)` pool — the precedent of the
  offsets and the styles — and on an `iso-mixed` column not wholly at
  midnight plus the clock-writing cells the file holds beyond the
  published total, whose marks the description never counted (a joint
  column wholly at midnight writes its whole dates bare, so there the
  pool alone bounds them: repair pass of landing 2b.3, where 1,900 bare
  dates of 2,000 rewritten with a `T` passed);
- the values wearing a mark the census does NOT name, the file's own
  pool included, are at most that same width (`marks.unnamed`), which is
  the only check that sees a mark nobody published;
- a slashed stamp's word, and a clock column's `clock_form`, are HELD BY
  FIT (landing T1, plan P4-D370): the file's own word or form counts as
  the published one where it is the same face and precision and no cell
  the file reads on that face shows an hour width other than the
  published one -- a faithful twin that drew no hour below ten shows no
  width and is not accused -- and is MISSED otherwise;
- a LAYOUT `format` (landing R2a, plan P4-D383) is HELD BY FIT too:
  the file's own re-description counts as the published layout where
  every cell the member it was described under reads, the published
  layout reads as well -- a faithful twin of `{D}-{M}-{YYYY}` that
  drew no day below ten is described again as `{DD}-{MM}-{YYYY}`, and
  one of `{YYYY}-{M}-{D}` whose every cell came out padded as
  `iso-date`, and neither is accused -- and is MISSED where the file
  reads as no date, or under a member or layout that writes a cell the
  published layout does not read (`validation._format_check`). The
  file's two-figure years are read in the window
  `settings.century_windows` gives the column, as the description's
  were; and no twin of the thirty-nine spellings of K-S3-58 rewritten
  in ISO passes, by this check or by the census of widths;
- EVERY RECOUNT of a slashed stamp or a clock column -- its tails, its
  census of date widths, the fit of its written clock -- reads the cells
  its description reads, and none the producer counted unread (the T1
  review's items 1 and 2): a stamp whose clock reads on another face
  than the published style's (contract NF108), and a clock or stamp
  whose hour, written in the column's one width, would spell a value the
  person declared missing where the other width would too (C6-10a).
  Three `12/31/2030 23:59` beside 300 stamps written `3/17/2023 1:00 AM`
  stood in the high tail the description measured without them, and
  the unchanged source missed that tail's four checks; three
  `3/18/2023 23:59` beside 600 such stamps were counted into the census
  of date widths after the tail recount had stopped reading them, and it
  missed one; and three `1:00` beside a declared `01:00` and `2:00`
  stood below a low tail measured without them, four checks on a clock
  and five on a stamp. Each side reads under its own settings, a clock
  in the file's own form and a stamp at the published style, as the
  recounts after it read them (`validation._cells_on_the_written_clock`);
- `all_at_midnight` is compared where it is published `true`
  (`midnight.all`), and `n_at_midnight` where it is published at all,
  which is where it is above nought (`midnight.count`). The nought that
  was checked at a smallest-group size of one is gone: it could not be
  told from a suppressed count of one without telling a reader that
  count, so no description publishes it (landing 2b.6) and no file is
  asked for it;
- each of the three is LISTED where the description sets it no
  obligation: all three on a column that writes no clock, the statement
  where it is published `false`, and the count wherever it is absent —
  which covers a column holding none at midnight, one holding a single
  value there, and one holding all but a single value there, the three
  being one state on purpose (landing 2b.6).

**V5-CF. Amended 2026-10-06 (landing R4, plan P4-D384): how a column of
counted dates writes its counts is an obligation.** A column the
description reads as dates written as counts -- named under
`settings.forced_date_counts`, carrying a `count_form` (contract 6.6.2)
-- is described again in the checked file under the same declaration
(a declared column whose description says in NF115 that its cells did
not read as such dates is described again WITHOUT it, as its source was
read: the twin of a declined column of Python's `%e` counts, written by
the numeric role in a spelling the declaration could read, was otherwise
read as counted dates and missed its role -- the Codex review of landing
R4, items 1 and 3):
each cell written as a count is read exactly as the moment its system
names, at the unit the description PUBLISHED rather than one worked out
from the file's own figures (`validation.counted_units`), so the
description's own source reads cell for cell as the profiler read it,
and every obligation of a column of dates then applies as on any other.
Beside them, `count_form` is HELD (`form.count_form`) where the file was
read as such dates and every cell it writes as a count of the declared
system (`date_counts.counted`: on `days-since-1840`, no exponent and at
most nine figures after the point, a longer cell being text the date
role's own line took) -- every cell the file's own description reads as
no value aside, by that description's own decision cell by cell
(`_holes_by_the_description`, the counted reading's marks with it), not
its published absent spellings alone: a lone `1` the counted reading
sets aside and a lone `9999` named with `--missing-value` publish no
spelling under the floor, and the source missed its own form (the Codex
review of landing R4, item 4) -- is one
the published form writes
(`date_counts.form_holds`): exactly `places` figures after the mark, or
at most that many with no trailing zero where the form is trimmed, at
most the form's significant figures where it names them, `repr`'s
`45123.0` at seventeen, and in exponent form only where the form writes
one -- but for counts written with MORE figures than the form, as many
of which stand as the profiler sets beside the usual counts, one in a
hundred, one at least, the rest nine tenths (`date_counts.strays_stand`;
the second review of landing R4, item 5); on a `days-since-1840`
column, by the declared system's contact rule, a day count and no
contact number or one of at most `places` figures, WHETHER OR NOT A
CENSUS IS PUBLISHED: a contact number fewer cells than the disclosure
line wrote is counted into the commonest and named nowhere, and where
none reaches the line no census is published at all (the second review
of landing R4, item 1). A twin written
as ISO dates or with other figures after the point, and a file not read
as such dates at all, MISS it; a twin written in another system misses
the dates it then names. On a `days-since-1840` column publishing a census, the census of
contact numbers is held exactly against the file's own description
(`form.contacts`). Neither line prints a value of the file: the
measured side is the form in words, that a cell is written another way,
or the census, whose counts stand at the disclosure line. The
`tests/test_stage3b_counted.py` clause C5 turns red on a check of the
form that asks nothing.

**Amended 2026-09-17 (plan P4-D191): a count withheld for its size is
checked on its side.** Where `n_at_midnight` is absent because too few
values stood at midnight or too few did not
(`contract.midnight_withheld_for_its_size`: a column of moments, not
wholly at midnight, not read on the shared clock with its offsets
pooled, and NOT the joint ISO reading), the file owes a count its own
description withholds too
(`midnight.withheld`): HELD where the file's description publishes none,
MISSED where it publishes one. It was LISTED as asking nothing, and a
twin of discharge times between seven and seven that wrote two values at
midnight -- a count its own description published -- passed. The line
prints no number for a file whose count is withheld. The count stays
LISTED where it is absent for the other reasons: offsets pooled on the
shared clock, and a column of whole dates AND moments together.

**Amended 2026-09-19 (review round 2, the disclosure pass, item 4 and
its repair pass): a JOINT column owes nothing here.** A column holding
whole dates beside moments -- `resolution_mix` with both ISO members --
now withholds `n_at_midnight` for a fourth reason as well: the
timestamps' own residual, the count less the whole dates that stand at
midnight by definition, would name one person's time of day. Nothing
in the loaded description can tell that silence from the older one,
because the residual is exactly what the withheld count would have
supplied, so neither obligation is owed on such a column and the field
is LISTED. Measured before the amendment, on the reviewer's own input
at the default floor: the generator wrote a twin and validation exited
3 on `midnight.withheld [datetime.n_at_midnight]: MISSED`, on every
seed, because a bare-date rank of a joint column is left where it is
and no rank shift can bring that side under the line.

**Amended 2026-09-15 (landing 2b.6): the MEMBER is an obligation, and
how the dates were written is four more.** The owner reversed decision
5, so the twin is written in the member that read the real column
rather than in ISO:

- `format` is compared exactly (`format.member`): describing the file
  again must name the member the description names. It was NOT
  CHECKABLE for as long as the twin's own spelling was another
  member's, and it is the one check that turns red on a writer that
  goes back to ISO. It is LISTED, not checked, on an `iso-mixed` column
  NOT wholly at midnight, where the twin writes every value with a time
  of day and so reads back as `iso-datetime` (residual R-P4-12).
- each of `date_field_widths` and `month_name_styles` is compared as a
  KEY SET and not as a count: every convention the description names
  must appear on at least a floor's worth of the file's own cells
  (`widths.<word>`, `names.<word>`), and the cells wearing a convention
  the description does NOT name are at most the cells the named counts
  leave over of the total the description publishes for them, widened
  by any cells the file holds beyond the published total
  (`<family>.unnamed`). *Amended 2026-09-17 (plan P4-D192):* a census
  of widths naming ONE convention is compared COUNT FOR COUNT on the
  file's own folded tally, because that convention is worn by every cell
  showing a width and the generator reaches the count of such cells by
  moving ranks inside their gaps; 1635 real cells against 1667 twin cells
  passed at the floor before. *Amended 2026-09-17 (plan P4-D195):* on
  every other census a convention met at its floor is printed HELD only
  where the file's own folded tally equals the published count, and
  WITHIN-BOUND where it does not, so a twin holding 381 and 393 against
  a published 369 and 381 is no longer printed as keeping them. For every
  other census the counts themselves are NOT compared as obligations, and
  the reason is the fact that makes
  them interesting: whether a cell can
  show a width or a name's length depends on its own value — a day
  above the ninth shows no field width, a month of May shows no name
  length — so how many of a file's cells could carry one is a fact about
  that file's values, and a faithful twin whose interior instants fall a
  day either side of the real ones carries a different number of them.
  A count check would accuse the tool's own twin. THOSE CELLS ARE
  COUNTED ON THE FILE ITSELF (plan P4-D139), by the producer's own tally
  and its folds — a one-field width into the joint word agreeing with
  it, a name of May into its column's length — and not read off the
  file's floored description, which withholds a census whole where what
  it leaves over is a handful: a twin whose dates put seven cells in May
  beside a published `either` style of eleven was told it missed every
  style, on four seeds of eight. A convention only a date's value can
  show — a one-field width, an `either` name — is owed on a floor's
  worth of the file's cells or on every cell of that kind the file
  holds, whichever is fewer. A count the file's description does not
  name is printed as not named, and an unnamed total under the line as
  fewer than it, never as the number.
- each of `quarter_marker_case` and `zulu_case` is compared COUNT FOR
  COUNT (`markers.<word>`, `zulu.<word>`), and the unnamed cells are
  held to nought (plan P4-D134). Every cell those two count over shows
  its marker — every quarter, every value carrying `Z` — and a twin
  writes exactly the published number of each, so the uncertainty
  above does not arise. *Amended by the review of 158c811:* both were
  compared as a key set, and a file holding eighty lower-case and 320
  upper-case zulu markers turned the other way round met both.
- a convention the FILE's own description does not name is printed as
  not named there and never as a count (plan P4-D134): that description
  holds each census to the disclosure rule of plan P4-D131, so an absent
  key can stand for a handful of cells or for a census withheld whole.
- a column of clock times publishing a step (landing 3b.5, plan
  P4-D373) is held to it and to its census, heaps and codes, each read
  in the PUBLISHED form and counted off the file, never produced.
  **V5-C1:** every parsed cell stands on `clock_step`
  (`clock_step.values`, silent; filed only where the step is coarser
  than the form's own unit, which every value of the form stands on),
  and the cells between the two published boundaries -- every parsed
  cell with no tails -- that stand on no published heap are counted per
  ten-minute bin and summed per published group (`clock_census.groups`),
  HELD where every group holds its count. **V5-C2:** each published
  heap's count over every parsed cell (`clock_heaps.counts`) and each
  published code's count (`clock_codes.counts`), exactly. A group is
  named by its bins' own numbers, never as a time of day a cell of the
  file could spell alike, and a MISSED line keeps its verdict and prints
  a count under the line as fewer than it, by the one printing rule of
  every census check (plan P4-D347). A description publishing no step
  obliges none of the four. *Widened by landing 3b.5's second step
  (plan P4-D374):* **V5-C2** also holds a published `minute_census`: the
  cells between the two published boundaries -- every parsed cell with
  no tails -- the heaps' among them, counted at the minute of the hour
  each is written at and summed per published group
  (`minute_census.groups`), HELD where every group holds its count,
  each group named by its minutes as V5-M1 names them; and on such a
  block a heap's ranks are windowed as its group's, over the group's
  whole span in the body (G12.10b), as the generator lays them.
- `weekday_census` is compared GROUP FOR GROUP (`weekday_census.groups`,
  landing 3b.1, plan P4-D355): the file's own dates between the two
  PUBLISHED tail boundaries, both included, less the days its own
  description reads as holes, are counted per weekday and summed per
  published group, and the obligation is HELD where every group holds
  its published count and MISSED otherwise. A date on a day the
  description publishes as holding no body cell (`calendar_rules.public_holes`)
  is counted on its weekday like any other, and the obligation is
  MISSED whatever the counts (plan P4-D359). A group the file holds one
  to the line less one of is printed as fewer than the line, never as
  the number, and the verdict stands (plan P4-D347). The file's census
  is counted here, never PRODUCED: both re-descriptions of the file
  skip the census producer, so no validate run asks the producer's
  rules. THE CELLS THE CENSUS COUNTED (plan P4-D365): in a column whose
  member is one of the joint ISO reading's two forms, a cell that does
  not read under the member but reads under the joint reading is
  counted on its day only where the file's own description folded such
  cells into the member (plan P4-D250) -- its `n_unparsed` below the
  present cells that fail the member, blank cells and published absent
  spellings left out -- because only then did its census count them.
  Where the column was read under one ISO form from the start, those
  cells are unparsed, the census never counted them, and neither does
  the check. Before the fold was read, the source missed its own census
  by a folded cell; read for every column, it missed it by an unparsed
  one (the review of P4-D365, item 2). A description publishing `[]`
  obliges nothing and lists nothing. ON A COLUMN OF MOMENTS (landing
  3b.D2, plan P4-D367) the file's cells are counted BY INSTANT: each is
  read as the tails read it -- under the column's member, its clock face
  and its offsets, in tail units -- and one between the two published
  boundaries, both included, counts on the weekday of the day it is
  WRITTEN on, so a cell on a boundary's day but before its instant is a
  tail cell, as the census counted it, and a sixtieth second,
  `23:59:60`, counts on its own day, never its instant's next one.
  Counted by day, the source table of a clinic whose low boundary's day
  held earlier tail cells missed its own census; counted on the
  instant's day, a twin writing 131 Saturdays for 130 was told HELD
  (Codex's review of the landing, item 1). The fold above is asked of
  moments too: a whole date the file's own description folded into its
  moments is counted at its midnight, and one it left unparsed is not
  (the same review, item 2: ten bare `2024-03-05` among noon stamps,
  published Tuesday 90, were recounted 80 on the unchanged source).
- ON EACH CELL'S OWN CLOCK (landing 3b.7, plan P4-D378). On a column
  published on the shared clock, and on one of the joint member, every
  census recount above and below -- V5-W1, V5-W2 and V5-H1 -- places
  each cell between the two published boundaries by its unit on the
  published clock, as the tails count it, and counts it at the day and
  hour of the text it is WRITTEN in, its own clock's, never its
  conversion to the shared clock; a bare date counts on its date at hour
  0, and a cell the file's own description folded is read under the
  joint reading, worn at the offset the census absorbed it into
  (`_own_clock_readings`). Every other column is recounted as before.
  On the joint member `resolution_mix` is held exactly
  (`resolution_mix.counts`) and so is `format`, save where G7.3k's cap at
  hour 0 leaves bare dates no midnight day: there it is MISSED and named
  (98 of 100 at 400 rows on bare dates at both ends of noon stamps; the
  repair's second skeptic, item 1); `distinct.n_distinct`
  stays inside G12.5's envelope there, all different or not, exactly as
  `contract.datetime_counts_reachable` -- the one statement of where the
  count pass reaches the count -- leaves it (the landing's repair, item 1:
  a second statement held 800 stamps on consecutive minutes beside 200
  dates EXACT and MISSED twins of 778 to 805 of 1,000 that the envelope
  holds).
- `hour_census` is compared GROUP FOR GROUP (`hour_census.groups`,
  V5-H1, landing 3b.2-H, plan P4-D371): the file's own moments between
  the two PUBLISHED tail boundaries, both included, less the days its own
  description reads as holes, are counted per hour of the written wall
  clock -- each placed between the boundaries by its instant and counted
  in the hour it is WRITTEN in, `canonical[11:13]`, so a sixtieth second
  stays in its own hour (the landing's review, item 1) -- and summed per
  published group, and the obligation is HELD where
  every group holds its published count and MISSED otherwise. Each cell
  is read under the member that read the real column and, on a slashed
  stamp, on the face its description publishes -- a declared 12-hour
  clock's `12` as the first hour -- and a stamp written on another face
  is no moment here, as the producer counts it unread (contract NF108).
  The fold is asked here as the weekday census's recount asks it: a
  whole date the file's own description folded into its moments is
  counted at its midnight, in hour 0, and one it left unparsed is not
  (the integration of landing 3b.D2 beside this landing: ten bare
  `2024-03-05` among noon stamps published hours 0 to 12 holding 570,
  and the unchanged source, counted without them, was told 560). The
  two tails' recount asks the same fold, each folded date at its
  midnight in tail units (lane J of stage 3b, plan P4-D367: ten bare
  `2024-01-02` beside noon stamps from 2024-01-01, folded inside the
  low tail, made the unchanged source miss `tails.low.boundary`,
  `rows` and `values`), and read as every other cell from there: worn
  at the offset the offset census absorbed `(none)` into and put on the
  published clock (Codex's review of lane J, item 2: bare dates read at
  midnight UTC where the producer read them at midnight `+05:00` left a
  low tail's mean and RMS distances HELD outside their windows, and ten
  bare `2024-01-04` beside `23:00:00-05:00` stamps had the unchanged
  source's low tail of 12 rows recounted as 22).
  It prints through the one census line every census check shares: a
  group the file holds one to the line less one of is printed as fewer
  than the line, and where even naming the short groups would give a
  count back beside the file's own body no group is named (plan
  P4-D347). The file's census is counted here, never PRODUCED: both
  re-descriptions of the file skip the census producer. A description
  publishing `[]` obliges nothing and lists nothing.
- `minute_census` with `minute_heaps`, and `second_census` with
  `second_heaps`, are compared HEAP FOR HEAP AND GROUP FOR GROUP
  (`minute_heaps.counts` and `minute_census.groups`, V5-M1, and
  `second_heaps.counts` and `second_census.groups`, V5-S1, landing 3b.4,
  plan P4-D372): the same moments V5-H1 reads, each counted at the minute
  and the second it is WRITTEN at, `canonical[14:16]` and
  `canonical[17:19]`, a sixtieth second in its own minute at second 59;
  each heap is its value's count, and each census group the count of its
  values that are no heap. One obligation per published list, HELD where
  every heap or group holds its published count and MISSED otherwise,
  printed through the same census line. Counted here,
  never PRODUCED. Beside heaps with no census, the rest of the body is
  the body less the heaps, which the tails' checks already hold. The fold
  is asked as V5-H1 asks it: a whole date the file's own description
  folded into its moments is counted at its midnight, minute 0 and second
  0, and one it left unparsed is not (lane J2, plan P4-D391, the merge of
  landing 3b.4 beside landing 3b.D2: ten bare `2024-03-05` among noon
  stamps published heaps at minute 0 and second 0 holding 570, and the
  unchanged source, counted without them, was told 560 at each). On a
  column counted on its cells' own clocks -- two offsets on the shared
  clock, or the joint member -- each body cell is counted at the minute
  and second of its own text, a bare date at minute 0 and second 0, as
  V5-H1 counts its hour there (landing 3b.7, plan P4-D378, reached at
  batch 3b's merge of lane J2).
- `heavy_dates` is compared DATE FOR DATE (`heavy_dates.counts`, V5-D1,
  landing 3b.6, plan P4-D369): the file's own parsed cells, in any
  spelling, are counted on the day each names -- read as the
  day-of-month census is read, a cell the member does not read counted
  on its day only where the file's own description folded such cells
  -- and the obligation is HELD where every listed date holds its
  published count and MISSED otherwise. A listed date the file holds one
  to the heavy line less one of is printed as fewer than the line, never
  as the number, and the verdict stands (plan P4-D347). The file's list
  is counted here, never PRODUCED. A description publishing `[]`
  obliges nothing and lists nothing.
- each of the four is LISTED where the column's member cannot show that
  convention at all: the widths on a member of fixed field width, the
  name styles outside the two textual members, the marker outside
  `year-quarter`, the zulu case where no `Z` is named. It is listed in
  other words where the member CAN show it and the census is empty, for
  that census names no value that showed one or was held back whole,
  and the listing does not say which. `resolution_mix`
  stays listed on every column: on a single-member column it restates
  `format` and `n_unparsed`, both checked, and a check that cannot fail
  on its own is what this method exists to refuse.

**Amended 2026-09-15 (landing 2b.6 part 2): one walk, for every
column.** G12.5's lower end used to need a correction on a column whose
ranks the generator moves onto a midnight — the separate windows widened
by one precision step, less the ranks the move may carry out of theirs,
and never less than the pinned values allow — because a rank's window
was then its own slice of the distribution, which the move could carry
it out of. It is not. Method G7.3 pins the two ends and the rank each of
the nine interior rungs is selected from, each to its published value,
and draws every other rank inside the gap between the two pinned ranks
either side of it; the move onto a midnight keeps every rank inside
exactly that gap. So this document counts the ranks whose windows do not
overlap and applies no correction, and the rung checks are drawn from
the same gaps: a rank a rung is selected from has a window of ONE VALUE,
its published one, so each of the nine is checked at the value rather
than inside a band around it.

**Amended 2026-09-17 (plan P4-D192): inside G12.5's envelope the count
is exact.** A column of dates whose published `n_distinct` or
`n_distinct_folded` lies inside the envelope this section draws, and
which method G7.3's count pass applies to
(`contract.datetime_counts_reachable`: read on its own clock, one
instant written one way), is held to it EXACTLY (`distinct.n_distinct`, HELD or MISSED), because method
G7.3's count pass moves ranks inside their gaps until the published
count is held wherever the construction can reach it; a twin holding
1107 different dates against a published 1077 was WITHIN-BOUND of an
envelope from 11 to 1460 and passed. Where the published count lies
outside the envelope, or on a column the pass does not apply to, the
window stands, WITHIN-BOUND as before. **Amended 2026-09-28 (plan
P4-D358): the envelope is the pass's as it now is.** Where no placement
inside the gaps meets the count, method G7.3 lets an unpinned rank of a
shape-drawn tail stand past its stratum, and G12.5's lower end is drawn
over windows that let it; counted in the strata alone the published
count of 114 dates, 35 different, stood below a lower end of 39, and a
file holding 60 passed WITHIN-BOUND where the twin held 35. Where the
pass falls short of such a count, its splits breaking a tail's summed
window, the count stays exact and the twin is MISSED, a limit recorded.

**Amended by the dates pass of the stage-3 review, item 4: the clause
reaches months, quarters and one published offset.** The clause is
method G7.3's and this document only asks it, so what moves here is
which columns the exact bar reaches. `contract.datetime_counts_reachable`
now answers yes for a column of months or of quarters, whose ordinal
unit the layout steps by one exactly as a day's, and for a column
publishing ONE offset key in full, where one instant still has exactly
one spelling. Both were enveloped before, and an envelope in the place
of a count the construction reaches is a check that cannot fail on the
files it was written for: measured at a floor of eleven, 100 unique
months from `2000-01` had a twin holding 74 different values and a
description that missed nothing, and a 200-value column with
`{"+02:00": 200}` published in full was met by a file holding 29.

**V6.1-A3. A count G11 fixes exactly is not an envelope's to settle**
(*the dates pass of the stage-3 review, item 4*). Method G11's rule is
that a column publishing `n_distinct == n_present` has ALL-DIFFERENT
present values in the twin, on every role, and it names the four
instances where it cannot hold -- a declared identifier short of room,
a label fold beneath the floor, a datetime column whose OFFSETS ARE
WITHHELD, and a joined column whose pairing cannot reach the count.
None of the four is a column of clock times, and G7A.4 states the
obligation EXACT for that role, so a clock column publishing as many
different times as it has present values is held to that count exactly
(`distinct.n_distinct`, HELD or MISSED) wherever the published count
lies inside the envelope of G12.11. The envelope stood in the
obligation's place and could not fail on the file it was written for: a
column of 100 different times was met by a file holding 99, and every
obligation passed with nothing said.

**Amended 2026-09-15 (landing 2b.3, rewritten by the repair pass of
landing 2b.6): a judged spelling is not a declaration, and the
description says which is which.** A `missing_by_source` key a column's
own calendar placeholder or stand-in pass put there is left out of the
declared spellings, and so out of the settings the file is described
under. A birth column holding 187 present cells of a discharge column's
judged `1900-01-01 00:00:00` had them described as absent, and the real
table missed 24 obligations of its own description.

WHICH KEYS THOSE ARE IS READ, NOT COUNTED. Each decision published in
`sentinel_verdicts` names the spellings its own pass took out (contract
V5), and this document asks that list and nothing else. The version
this replaces compared the cells of every key DENOTING the judged
candidate — with the column's pooled hole spellings added — against the
verdict's `n_occurrences`, and no count can settle the case where two
keys write one candidate day: twenty judged `1900-01-01 00:00:00`
beside thirty `1900-01-01T00:00:00` a person declared put 50 cells
against a verdict of 20, so the judged key was read as a declaration of
the whole table, a second column's 80 ordinary values were re-read as
absent, and the REAL table missed 13 obligations of its own description
— both presence counts, three counts of cells, the marks census, the
count at midnight and seven rungs of its date ladder. A declared word
still reaches every column, because no decision names it.

**Amended 2026-09-14 (the stage 2 audit): `styles.spelled` offers a
grouped spelling of every value, whatever `group_separator` publishes.**
The mark is REPORT-ONLY and listed, never checked, and a cell reads the
same with or without it, so a file grouping cells the description found
no proof for — the real table itself, where its grouped cells fell short
of the floor or of the majority — is spelled in a permitted form and is
never MISSED for its commas. Cells reach the check with a declared
decimal comma already read back to a point, so the grouping offered is a
comma under either published mark. The listing says the description
records the mark the real column's numbers were found to carry between
thousands, or that none was found.

**Amended 2026-09-15 (landing 2b.2, plan P4-D41): the mark, the notation
of a negative and the count of signed decimals are held.** The listing of
`group_separator` is withdrawn, and three checks stand in its place on
every numeric block: `spelling.group_separator` and
`spelling.negative_form` compare the published spelling with what
describing the file on its own publishes, and `spelling.decimal_plus`
holds the census's named count the way a named form count is held, with
its pooled remainder widening the bar, and a census naming none to a
file naming none.

**Amended 2026-09-15 (landing 2b.7, plan P4-D65.1 and P4-D65.2).**
`spelling.decimal_plus` no longer reads a pooled remainder, because that
census no longer has one: `+` is its only category, so a `(withheld)`
count beside it named the category it held back. Where it carries
`{"(unavailable)": 0}` the check PUBLISHES THE BAR AND NOT THE COUNT:
that state says neither the count nor whether the count is nought,
which is what makes nought and a below-floor count one published state.
What every count it covers has in common is that the count is NOT
NAMEABLE — it does not reach the census floor, or it reaches it while
the cells written with a point that carry NO plus fall below the floor,
which is the complement clause. So the file's own signed decimals and
its own cells written with a point are counted from its cells — the
re-description carries no number there, which is the point of the state
— and the verdict is HELD where that pair is unnameable by the same
rule and MISSED where it is nameable. Both halves are needed: an
earlier version of this check read the state as "fewer than the floor"
alone and failed a REAL TABLE against its own description, 1,195 signed
cells beside 5 unsigned ones. The exact count is printed only in the
MISSED case, where it is the file's own and the bar has already been
passed. Only `{}`, which a column
writing no cell with a point publishes, still holds a file to naming
none. Filing the state as WITHHELD instead withdraws a real obligation
from every ordinary decimal column and was caught by the red battery:
four fixtures whose `spelling.decimal_plus` had been executable became
unfalsifiable in one commit.

Two further checks stand beside the three, on every numeric block whose
census names AT LEAST ONE convention (plan P4-D142; until then two or
more, and 800 grouped prices beside 400 bare ones, `{",": 800}`, were
twinned as 1,200 grouped cells with nothing missed and nothing
withheld): `spelling.negative_notations` and `spelling.thousands_marks`
hold the counts the majority keys collapse. Each is one check and not
one per convention, because the fact is the census itself: a twin
meeting one count and not the other has not reproduced the column's
convention. Where the census names none and pools nothing, the fact is
LISTED rather than checked. Where it names any, each is compared exactly with what
describing the file on its own publishes for it. A census naming a
convention pools nothing beside it and the loader refuses one that does
(TM1, NS2; the review of follow-up B, item 3); were one to reach the
check, its pool is compared too, as one count, and a file pooling
another number -- a file's own description pools nothing beside a named
convention -- is MISSED: five marks named at sixteen beside a pool of
twenty came back with all twenty on one unnamed mark, and only the five
named counts were compared. The comparison is WITHHELD where
the file holds fewer cells that could wear a convention — its negative
cells, or its cells reaching four whole figures in a groupable form —
than the census and its pool count, or leaves over a number of them
strictly between nought and the census floor, or its own description
names no convention: neither population is pinned cell for cell, so a
twin with fewer such cells cannot place every named convention however
faithfully it writes the ones it can, and the generator's report names
that shortfall as a deviation of the census; and the census is never
published beside a leftover below its floor, so a file holding one is a
file whose own description holds its census back (plan P4-D140). A file
whose own description names no convention although the published counts
could have been named from the file's own totals is MISSED, and the page
prints no count for it: its counts are then not the published ones, and
withholding there would let a twin that dropped every mark of a column
with no majority pass with no verdict at all. **A census of marks that is
only a pool** names no convention and is CHECKED rather than listed, as one
count (plan P4-D352): a file whose own description names a mark is MISSED
before any population is asked, since no mark the method writes reaches
the floor and the real column's description names none; a silent file
that could have spoken the pool against its own totals is MISSED; a
population short of the pool or a leftover strictly between nought and
the floor is WITHHELD, and the generator's report names the difference;
and a file pooling the same number is HELD however it splits it under
the floor, and one pooling another number MISSED. Because the
comparison is made against the file's own description, every edge of the
producer's rule comes with it: a padded or exponent cell holding a mark,
the cores each wrapper wears, the numeric half of a column with labels,
and a declared decimal comma read in its own grammar. Where the file
holds fewer four-figure numbers in a groupable form, or fewer negative
numbers, than the smallest group size, its own description publishes the
default whatever those cells wear, and the verdict is WITHHELD rather
than MISSED. `styles.spelled` offers, for every cell, the grouping of the
one mark the cell carries and the leading-minus reading of brackets,
U+2212 and a trailing minus after figures carrying a point, whatever the description publishes, and for a cell whose value is zero the unsigned reading too, because a ledger writes a rounded -0.3 as `(0)` or `-0` and the sign on a zero says nothing about the value (the verification of landing 2b.2), so a
real table whose spellings fell short of the floor or the majority is
never MISSED there for them. A position of a joined column files none of
the three: its parts are read from figures and one point alone, so no
mark, sign or plus can stand in one, the loader holds the three to their
defaults (GS1, NS1, DP1), and a check of them could not fail. The sentence the listing carried -- a file
is read the same way whether its large numbers carry the mark or not --
is contradicted by the first goal and is withdrawn.

**Amended 2026-09-16 (repair of the stage-2b integration): a withheld
width pool permits its own count of cells an unnamed width.**
`fraction_widths` pools a width too few cells shared under
`(withheld)`, and that pool authorized no spelling, so the cells it
counts -- cells written at a width the census does not name -- were
counted outside every permitted form. A real column of 400 one-place
readings with ONE cell written `4.20` published `{(withheld): 1, 1:
399}` at a floor of eleven and failed its own description on
`styles.spelled`, exit 3; ten such cells did the same. Now a cell
spelled as its value at a width the census does not name is admitted,
up to the pooled count and no further, so a file padding more cells
than the description withheld still misses.

**Amended 2026-09-17 (plans P4-D221 and P4-D222, citing the owner
rulings of 2026-09-17): the permission covers the cells a width census
counts into its commonest width, and a pool that holds the point back.**
A width fewer cells than `parsing.census_floor` wrote is counted into
the commonest width, so a cell at a width the census does not name is a
cell of that count; the permission is at most what the commonest width
can have taken in (`parsing.absorbed_room`). A real column of 400
one-place readings with one `4.20` publishes `fraction_widths {"1":
400}`, and its `4.20` is admitted. And where `numeric_styles` is one
pool, its count is added: a form the forms map holds back has no widths
published (profile contract P8).

**Amended 2026-09-18 (the repair pass of the extra round, plan P4-D263):
the same permission is owed on the STYLE axis, and the clause above puts
it only on the width one.** Ruling 6 of 2026-09-17 counts a spelling
below the floor into the column's commonest spelling, so the census names
that STYLE nowhere; a cell wearing it has no width problem at all and
`styles.spelled` found it outside every published spelling of its value.
Measured, at a floor of one and at eleven alike: thirty grouped counts
`10,100` to `39,129` beside one `0,472`, whose style is `leading_zero`,
publish `numeric_styles {"plain": 31}` with `thousands_marks {}` and
`pad_widths {}` -- and the real table failed its own description at exit
3 while its seed-4 twin passed. So `styles.spelled` admits a cell whose
OWN style the census does not name, up to `parsing.absorbed_room`'s own
answer bounded by what a census of six names can hide: five of the six
can have been absorbed and each was below the line, so at most five times
one less than the line. The bound is what keeps it falsifiable, measured
at its edge: on a three-hundred-cell column at a floor of eleven the
allowance is `min(289, 50)`, so fifty odd cells pass and fifty-one do
not.

**Amended 2026-10-13 (lane L1, plans P4-D384 and P4-D390): two more
spellings a source writes of its own value.** (a) A FRACTION PAST WHAT
BINARY64 KEEPS: a cell of more than seventeen significant figures,
written at a width `fraction_widths` publishes, that reads back as the
value it was read as. Excel serials written to 50 places -- `45000.` and
fifty figures -- failed `styles.spelled` on their own source, exit 3,
since the family writes a value's own shortest figures and pads the rest
with noughts. Past seventeen figures a cell says figures no binary64
keeps, and at an unnamed width the width census counts the cell. What
it leaves outside, stated (Codex's review of lane L1, item 5; older than
the lane): a cell of sixteen or seventeen figures that says figures its
value lost -- `45000.123456789012` reads back as `45000.12345678901` and
is outside the styles at a published width of twelve, as
`9999.0000000000001` beside a declared `9999` is (P3-V4-F1, a genuine
miss): at seventeen figures or fewer the rule cannot tell a source's
long spelling from a near neighbour of a declared number, and admits
neither. (b) A NOUGHT WRITTEN
WITH AN EXPONENT: the run of invented noughts taken off before the
exponent shape is asked stops at an exponent mark as it stops at a
point, since the `0` of `0E15588` is its whole mantissa; a register of
seven-character codes beside numbers holding such codes failed its own
description on this subcheck and meets it now.

**Amended 2026-09-15 (landing 2b.7, plan P4-D66.2): `styles.spelled`
admits the spellings a real exporter writes that G6.3 does not choose.**
The family of G6.1 is what this method's own generator may write, and
it was also what this check would accept from any file — so a REAL
Excel, SAS, Stata, SPSS or Fortran export, validated against the
description this tool had just produced from it, exited 3 with
`styles.spelled` MISSED and the failing cells withheld. Seven shapes
were measured doing it, fourteen runs of fourteen. Four notations and
shapes are now admitted, each a spelling of the value the cell reads
back as and each differing from a text the family already offers in no
figure of that number:

- a mantissa PADDED to a fixed count of figures, `4.60E+03` and
  `7.2960E+02` and `0.00E+00`, with the value's own decimal place —
  AND, SINCE PLAN P4-D144, ANY MANTISSA THAT READS BACK AS THE VALUE,
  at any precision and with its point anywhere: C's `%.18e`, whose
  figures carry the double's exact expansion past its shortest form,
  and engineering notation `1200e-3` were both ordinary exports failing
  the description made from them on `styles.spelled` (799 cells of 800 for the
  first, measured by the final Codex review), and a canonical mantissa
  was never a published obligation. A mantissa naming another number
  reads back as that number, so it is still no spelling of this one;
- an exponent written however the writer spells it — with or without a
  `+` on a non-negative power, at any number of digits — since those
  differ in no figure, its leading zeros taken off BEFORE anything is
  converted, so that the padding the grammar promises at any length is
  never handed to an integer conversion with a limit of its own (plan
  P4-D146: 100 cells padded past 4,300 figures crashed validation out of
  Python's limit), and a power of more than nine significant figures
  read as nought or as nothing a double holds without converting it. The
  width is deliberately unbounded and the code holds no ceiling on it: `e+5`, `e+05` and MSVC's `e+005` are
  one power written three ways, and a bound would have to name a
  widest writer to be right about the next one. The earlier wording
  here said "at one, two or three digits", which the code never did
  (the verification of landing 2b.7);
- a value below one written with no `0` in front of its point, `.05`
  and `-.23`, which is restored as a NOTATION before any spelling is
  offered, exactly as brackets and a trailing minus are. Restoring it
  rather than offering a second text is what reaches the zero cell
  `.000`, whose restored text is offered only at the census width;
- the figures of a whole number too wide for binary64 to keep, WITH
  ITS SIGN, where more than one run of figures reads back as the same
  value and only one is the one the shortest-round-trip rule produces.
  Two bounds on it, both added by the verification of landing 2b.7.
  The sign is part of the run: a run of figures with the minus taken
  off never reads back as a negative value, so a real ledger of signed
  seventeen-figure keys failed its own description on every negative
  cell — 398 of 800, exit 3, on both seeds — while the same column
  written positive passed. And the shape is admitted only where the
  value is at or past 2**53: below that a whole number is held
  exactly, exactly one run of figures reads back as it, and that run
  is one the family already offers, so admitting it here would decide
  nothing and claim to have decided something. Of three hundred random
  runs at each width measured on the commit before this landing, none
  at fifteen figures was ever counted outside the styles, 18 of 300
  were at sixteen and 240 of 300 at seventeen, and every run refused
  was one that is not its own value's canonical text — so the class
  this admits and the class binary64 cannot tell apart are one class.

**The direction this cannot drift in, and the guard on it.** A text
this admits that no style would have chosen costs a miss the aggregate
style counts make anyway; a text it omits costs a MISSED verdict
against a conforming file, which is the direction nothing may drift in.
None of these shapes is one G6.3 chooses, so no twin of this generator
writes one, and the style census, the canonical ceilings of the pooled
forms and the width census are untouched by this widening. A pairing
the family does not hold — two figures before an exponent's point,
`46E+02` — WAS still MISSED here until plan P4-D144 admitted it: it reads
back as its own value, and holding it MISSED held a real export to a
canonical mantissa no description publishes. What keeps the widened
family falsifiable is the FORM: the same value written in a form the
description does not publish — `4600.00` in a column of exponents — is
still MISSED, and a test asserts both halves, because a check that
cannot fail is what a widened family invites.

**Amended 2026-09-15 (stage 2 confirmation review): a declared column is
read in its own grammar before it is translated.** Which cells are
absent is decided on the file's own text with every exact identity --
the cell's, a kept value's, a declared missing value's -- read under the
declared decimal comma, and only the cells left are translated to a
point. On a column of numbers and labels a cell whose declared reading
is not a number stays a label. Reading the translated list against
untranslated absent spellings had dropped a grouped `-999.000` as the
absent `-999,000`, and counting `1,234,567` beside the numbers as a
plain number had missed `styles.remainder` on the real table itself.

**V3.4-A2 And the measurement taken in that space is the CONSTRUCTION's
own, written from the method and compared with the generator's writing
of it** (2026-08-14, review items P3-V4-F4 and P3-V4-F5; the plan's
amendment A-P3-9 clauses 2 and 3 are the ruling and this follows it).
A1 fixed the space every published instant is read into and said
nothing about the arithmetic done in it, and three readings then
diverged from the G12 construction they check: the rank windows of
G12.4 were drawn without the pinning that fixes the ranks the tail
pins, the reading allowance
`u` was one step of the published PRECISION rather than one unit of the
ordinal SPACE, and the ladder was read with the floating-point reader
the numeric ladder uses rather than with the whole-number interpolation
G7.3 builds cells with. Each produced a verdict the generator
contradicts, in both directions: a file passing a distinctness bound its
own construction forbids, and a conforming twin missing a rung by less
than one ordinal unit.

**AND THE TAIL'S OWN WINDOW IS WRITTEN OUT THE SAME WAY** (stage 3,
plan P4-D328). G12.14's window is the construction of G7.3b run twice,
once with every drawn rank's word at nought and once at the largest
word; this module writes that construction from the method's own text --
the mixture, the moment-matched end, the rounding halves up, the tie
group and how far G7.3b step 9 may move it, the step off a hole, the
move onto a midnight, the two-pass all-different step and the clamp to
the readable window -- and, on a column of dates written as counts, the
reach that stops one unit short of a wall its counts cannot hold, the
end and the group stepped off an island inside it and a stratum lying
wholly on one given room either side (G7.10, `date_counts.tail_reach`,
`date_counts.tail_islands`; the verification of the second review of
landing R4, item 2, and its repair) -- in the
binary64 arithmetic the clause fixes, operation by operation and in the
order written. It is compared with the generator's writing of it in the
suite, rank by rank: a validator whose derived end differs from the
generator's by one unit would MISS 23 of 128 conforming sides of the
design's own battery (the skeptic of the tail design, B7).

**So a window this method cites is written out from the cited clause,
in the whole-number arithmetic that clause fixes, and the two writings
are compared in the suite where both may be imported** — exactly as
V4.2 compares the two corner classifiers and V6.4-A1 the two canonical
writings. The comparison is over every resolution AND every precision
the producer can publish, walked from the producer's own lists, and
over a spread of column heights: comparing the two ORDINAL SPACES and
reasoning that the windows follow is what let the third divergence
stand, because a scale factor cancels out of a subtraction and does not
cancel out of a floor.

**V3.5 The kind of an entry is decided by the DESCRIPTION, and four
entries are decided that way** (2026-08-13, review items P3-V2-C-F1,
F2, F3 and F7; the plan's amendment A-P3-2 is the ruling and this
follows it). V3.4 forbids an executable subcheck that cannot fail, and
whether one can fail is sometimes a property of the description rather
than of the subcheck: the same name against a published count of zero
and against a published count of two hundred and forty is not the same
obligation, and one of the two can be falsifiable while the other is
not. So the three-way partition of V3.3 is taken per entry, and an
entry whose failure set the description empties is a LISTING with one
sentence saying why nothing in a CSV settles it. Four are decided this
way, and the plan amendment states each as a lowering:

- `universal.structural_role`, on every column, because the axis states
  a declaration made when the description was written and the file is
  re-described under that same declaration (V2.2);
- `universal.position`, on the FIRST column of a description whose
  names were generated, because no file that reaches a verdict carries
  fewer than one column;
- `numeric.skew`, where the cited G12.3 envelope is that statistic's
  whole attainable range. This document may not draw a narrower one:
  every APPROXIMATED bound lives in the generation method and is CITED
  here, never restated, so a tighter envelope is that document's change
  to make;
- `styles.canonical.<form>`, where the published count of the form is
  not below the description's own row count, so the ceiling licenses
  every cell a file of that length can carry.

**V3.5-A2 And the wide-run ceiling is filed the same way, in the two
states its own published word empties** (2026-09-16, landing 2b.13;
the plan's decision P4-D90 is the ruling and this follows it).
`styles.canonical.wide` asks whether FEWER than the census floor max(2,
`small_cell_floor`) of the point-free cells past 2**53 are anything but
the figures their own values write — the line the producer draws between
`"canonical"` and `"respelled"`, moved there from nought by plan P4-D140
so that no single cell moves the published word, and read at the same
place here so that a real table with one respelled key still meets its
own description. The subcheck asks it — asked of the cell's CORE and of the
three point-free forms, `plain`, `leading_plus` and `leading_zero`, so
that the checker's class and the producer's are one class (plan P4-D91),
the padded cell asked once its PAD IS READ OFF: a canonical run never
begins with a zero, so every leading zero is pad and what remains is the
run, which both sides read from the text and neither reads from the
published width census (landing 2b.16 part 2, plan P4-D107; measured
before it, 800 padded wide keys with every cell respelled published
`"none"` and were checked by nothing) — the question `styles.spelled` cannot
ask, because past that bound more than one run of figures reads back as
one double and admitting them all is what P4-D66.2 decided. The column
publishes `wide_runs`, and the subcheck is EXECUTABLE on `"canonical"`
alone:

- on `"none"` the description says fewer such cells than the smallest
  group size were written, so there is no published cell for the ceiling
  to govern — the floor is WR1's, and it is there because the word names
  the FORM of the cells it is about (plan P4-D91);
- on `"respelled"` the description says its own writer respells at
  least the census floor of them, so a file writing one another way writes what
  the description licenses — and holding it to a ceiling of nought is
  the false accusation P4-D66.2 ends.

Both are obligations the description itself empties, which is the shape
the four above are, so both are LISTINGS with the sentence saying why
and neither is counted toward a pass.

**V3.5-A1 Two more are decided that way, and the count above is now
six** (2026-08-15, review item P3-V7-F4; the plan's amendment A-P3-18
clauses 3 and 4 are the ruling and this follows it). Both were found by
the corner comparison V4.2-A1 builds, and each is the same shape as the
four above — an obligation the description itself empties:

- `distinct.n_distinct` and `distinct.n_distinct_folded`, where the
  spelling envelope V4.1 draws reaches from ONE value up to every
  present cell. Forced integers under a single `plain` key are the
  case: all the plain cells together supply one identity, so a column
  that has collapsed onto one repeated value lands inside the bar and
  so does every count above it;
- every rung of a ladder that the TAIL RULE withholds, on a numeric
  ladder as on a ladder of dates or of clock times, both ends included
  unless an end is heaped (stage 3, plans P4-D328 and P4-D344). The
  description publishes nothing at those ranks — they hold the column's
  outermost values — so there is nothing for a file to carry and a
  comparison of a null with a null could not fail on any file of the
  same depth. Each is listed with the rule that withholds it
  (contract D11 and T2 for a date or clock ladder, TL1 for a numeric
  one), and a column with no tails at all lists both tails the same
  way; a numeric tail block lists its grouped histogram and the census
  of every bin it no longer publishes for the same reason;
- the two endpoint offsets, which stood here until stage 3 and are gone
  from the format with the ends they described.

**V3.5-A2 And a count the description names only PART of is a window,
not a point** (2026-08-15, review item P3-V7-F2's battery; the plan's
amendment A-P3-18 clause 4 is the ruling and this follows it). The
publication floor pools every numeric form fewer cells wear than the
floor into one withheld key and publishes no count for any of them, so
a cell in that pool has no published form at all and a twin of that
description may give it any form the description permits — `plain`
among them. `styles.published.<form>` therefore owes AT LEAST the
published count and AT MOST that count plus the pool, wherever the pool
is not empty. The exact comparison that stood here refused the shipped
generator's own twin — eleven plain cells published, forty-five written
— on every description of the corner battery whose style map the floor
had pooled. Where the pool IS empty the count is exact, which is the
ordinary case and unchanged, and the window keeps its teeth in the
direction that matters: the published cells are owed, so a file writing
fewer of the named form than the description names still MISSES.

**V3.5-A3 And a SEVENTH way, which is a route rather than a named
entry** (2026-08-16, owner ruling of that date; the plan's amendment
A-P3-26 is the ruling and this follows it). The six above are each one
fact whose failure set the description empties. This one empties no
failure set: the obligation could be falsified by a file, and what the
description does not carry is the RULE for reading that file back the
way it was read when the description was written (V2.4-A5). The entries
it decides are therefore named by a walk and not by a list — every
obligation of an affected column that is counted over its cells — and
`position.at` is the only one of that column's entries left standing,
because it is measured from the file's names and column count. The
condition is a condition on the loaded profile, exactly as V3.1 requires
of a predicate, and the walk that names the listings is the same walk
that would have named the checks, so the two halves of the split cannot
drift apart.

**And the partition is total the other way too**: an entry the
description leaves falsifiable stays an executable subcheck, and the
same fact is a check on one column and a listing on another where the
descriptions of the two columns differ. Which it is may never depend on
what the measured file turned out to hold.

**V3.5-A4 And an EIGHTH way: an obligation this method's own generator
cannot meet by any writing of a conforming twin** (2026-09-18, the
skeptic of the extra review of c5d09d5 item 9; the plan's decision
P4-D259.1 is the ruling and this follows it). The seven above are about
a failure set. This one is about the other side of V3.4's no-vacuity
rule read through V1.2: where the generation method FIXES what the twin
writes, an obligation the twin therefore cannot carry is one a report
can only ever bring against a conforming file, and bringing it teaches a
reader that a right twin is wrong.

The one entry decided this way, and it is a PAIR because one fact
strands both: `precision.time_precision` and `counts.subsecond_digits`,
on a column of a WORKBOOK description that publishes `subsecond` and
publishes for that column a number format code showing fewer figures
after the second than its own `subsecond_digits`. A workbook stores a
moment as a day count, so a whole second stores exactly what no
subsecond figures store, and `docs/spec/generation-method-v1.md` G7.3
fixes the twin's fractional digits at ZEROS and says why: the
description publishes how many figures the finest cell carried and
nothing about their values, so any other digit would be an invented
fact. The twin's moments therefore stand at whole seconds, the format
writes no figure, and nothing is left for either obligation to be
carried by. Measured: 240 serials carrying a millisecond under
`yyyy-mm-dd hh:mm:ss` publish `subsecond` and three figures, and their
twin re-describes as `second` and nought and misses both at exit 3.

**The condition is on the DESCRIPTION alone**, as V3.1 requires: the
format code is what the description publishes for the column and what
the twin is written to wear, so no measured file can move which
obligations exist. A description whose code DOES show the figures keeps
both as executable subchecks, and the same fact is therefore a check on
one description and a listing on another — which is the partition
V3.5-A3 closes with, in this method's own words.

**What it costs, said rather than passed over.** A real workbook of that
shape does carry the millisecond in its stored fraction and would have
HELD both, so this stops asking a question one class of real file could
answer. That is the narrower loss: the alternative keeps a check the
product's own generator is defined to fail, and the check would then
name every conforming twin.

**V3.6 A check may not be defeated by a compensating edit** (review
item P3-V2-C-F8). A subcheck whose verdict is a conjunction is only as
strong as the conjunct an edit can pay off separately, and a conjunct
that is another subcheck's whole obligation is one such: the headerless
form of `header.presence` asked for the published names on the first
line AND a row count above the published one, so writing the header and
dropping one record left the row count where it was and the check
reported the opposite of the truth about the bytes it governs. Each
subcheck answers for the obligation it names, on its own; a fact another
subcheck already checks is that subcheck's to miss.

---

## V4. The corners: an independent classifier

**V4.1 What a corner is.** A condition on the profile alone under which
the ratified plan names a lesser outcome for some fact — so a twin that
does not carry that fact is conforming, and a validator that called it
MISSED would be wrong. There are exactly four corners, and each is a
predicate over published numbers (this count is the CORNERS' own and is
unrelated to the number of G12 refusals, which method G12 fixes):

- **identifier-infeasible** (owner decision 6): a declared identifier
  whose published facts cannot supply as many different spellings as
  its `n_distinct_by_occurrences` names groups. Then `n_distinct`,
  `n_distinct_folded` and `n_distinct_by_occurrences` are REPORT-ONLY
  for that column, and nothing else is.

  **THE LOWER-CASE KEY OF A FORM CENSUS AND THE CENSUS OF SPELLINGS
  OF A COUNT COLUMN** (contract C6-31a and section 7.13, landing 2b.18
  part 2, plans P4-D121 and P4-D123) are recounted by the same producer
  the description was made with, so the file is read the way the table
  was: a cell whose every letter is lower case is counted under its
  form's lower-case key where the description names one, and under the
  form otherwise -- except that a lower-case key the description names
  without the form's own key also counts the form's other cells where
  they number fewer than the line, the floor or two, whichever is larger,
  and none of them where they do not (plan P4-D160) -- each named key numbering at least its published count
  and at most that count plus the pooled remainder. A count column's
  published spellings are each recounted EXACTLY, subcheck
  `spellings.published.<spelling>`, because that census pools nothing.
  Neither is lowered in this corner, which reaches neither role.

  **`layout_forms` IS NOT LOWERED HERE, AND THE CHECK STANDS BEFORE
  THE CORNER AS WELL AS INSIDE IT** (contract 7.12, landing 2b.18,
  plan P4-D120). This corner is about DISTINCTNESS — a published
  length range that cannot supply as many different values as the
  column has rows — and it lowers exactly the three facts named above.
  What a cell LOOKS like is untouched by it: a twin whose record
  numbers repeat still writes every one of them to a published layout.
  So the census is recounted on the measured file wherever the column
  publishes one, on the same terms 7.9's form census is recounted —
  each named layout numbering at least its published count and at most
  that count plus the pooled remainder — and filing that check after
  the corner's early return would have quietly excused it. **The recount
  is taken off the measured cells by every rule of contract C6-130 and
  NOT by C6-131b** (plan P4-D124): that clause decides which of a file's
  own layouts its description may name, and a conforming file whose
  made-up cells left one cell off its named layouts would have a layout
  it holds at the published count taken back and be reported MISSED.

  **`layout_prefixes` IS CHECKED BESIDE IT, BEFORE THE CORNER AND INSIDE
  IT** (contract 7.12a, owner ruling of 2026-09-17, item 1, plan
  P4-D202), for the same reason. Each published scope is one exact
  obligation, subcheck `prefix.<scope>`: under `(column)` no present cell
  of the measured file opens otherwise, and under a layout no cell the
  census's reader files under that layout — the convention decided over
  the file's own cells — opens otherwise. The published side is said in
  words and the prefix is not printed, and the measured side is a count
  of the file's cells and is kept back on a miss as such counts are.
  **The form census of 7.9 is recounted off the cells too, under the
  SUBMITTED census's case convention** (plan P4-D159): a cell counts
  under the key `parsing.census_form` files it under in that census, so
  a lower-case cell counts toward a form the census names blind to
  case. The file's own census decides for itself whether to name
  lower-case cells apart, on the measured values, and a twin whose 200
  lower-case codes no longer folded onto a capitalised neighbour named
  them `&&%%%` against a published `@@%%%` and was told it held fewer
  than eleven. A recount under the floor is not printed. A cell is
  counted under a form holding the one gap before a clock's marker
  (contract C6-31a, lane L2, plan P4-D392) only where it holds that gap
  itself: `9:15` U+202F `AM` counts under `%:%%` U+202F `@@` and never
  under `%:%% @@`, and a twin writing the other gap is MISSED on both
  keys, as a twin writing another mark is. A published level whose label
  holds that gap and which carries `shape_form_cells` 0 -- every level a
  description written before lane L2 holds -- is recounted as written:
  its label wore no form then, so its `label.shape_form_cells` recount is
  nought (contract W8; Codex's review of lane L2, item 2). A cell is
  counted under a stamp's form (contract C6-31a, lane L3, plan P4-D393)
  only where it holds the stamp's own space between its date and its
  clock: a twin writing two spaces there, or none, is MISSED on that key,
  as a twin writing another mark is; and a level whose label is a stamp
  holding that space, or the gap before its marker after a date, or longer
  than twenty-four characters, and which carries `shape_form_cells` 0 is
  recounted as written before L3, as above. **On the four
  label roles the file's cells are first respelled as its own
  description speaks of them** (plan P4-D275.1,
  `taxonomy.described_spellings`): a spelling below the floor of a label
  that reaches it is counted as that label's commonest, which is how the
  census was made, so a table is not told it missed its own description.
  A description no producer writes is checked the same way: one still
  carrying `variants_withheld` at a raised floor loads (W5 refuses a
  held-back key of 1 and nothing else), and a twin meeting it cell for
  cell is reported MISSED on exactly the facts the respelling moves --
  `n_distinct`, the level's `variants`, `variants_withheld` and
  `shape_form_cells`, and the census key its stand-ins wear. Whether the
  loader should refuse such a description is left to the owner (plan
  P4-D275.1).

  **The supply is method G9.4's, band by band and all three at once**
  (review item P3-V6-F1, plan amendment A-P3-14). The published cells
  divide between the three alphabet bands by the column's own two
  counts (G9.5 step 4): `n_all_digits` in the figures,
  `n_code_alphabet - n_all_digits` in the code alphabet, and the rest
  outside it. Every cell of one group carries the same spelling, so a
  band can hold no more groups than its own cells have room for and no
  more than its domain can spell over `[min_length, max_length]` —
  where the domain is the band's own alphabet under G9.1's positional
  rules, or, where `all_whole_numbers` is published and every present
  cell reads as a number the format holds, the narrower whole-number
  family G9.6 fixes for that band. The corner is the three bands
  falling short TOGETHER, not one of them falling short alone.

  **Every number in it is taken in the direction that keeps checks**:
  supply is an upper bound on what the construction writes and demand a
  lower bound on what it is asked for, so the corner is claimed only
  where no packing of any kind answers the description. That direction
  is stated because it was once taken the other way: the arithmetic
  this replaced summed `alphabet ** L` with the alphabet read off one
  published count, which is a domain this product never writes from,
  and the three checks it took off a column let a file whose
  identifiers had collapsed to one repeated value receive a passing
  report.

  **The domain is the FAMILY's above one character too, and a band is
  asked whether it can cover its own cells** (review item P3-V7-F2,
  plan amendment A-P3-18 clause 1). The rule above was written for the
  one-character families and left the wider ones counted as strings of
  the band's alphabet under G9.1's positional rules alone — 8,460
  two-character values in the widest band against the 2,538 its own
  family holds — so a producer-derived column of 2,539 such values was
  called feasible while the construction necessarily repeated. What is
  counted is the families G9.6 actually writes those cells from: the
  band's ordinary-text walk, and the ordinary-number family of G9.5
  step 3 where the description gives the numbers class a cell. A class
  the description gives no cell to writes nothing; a column publishing
  cells too large to hold or notations that conflict with themselves is
  given a supply nothing can exceed, since this document does not count
  those widths and keeping its three checks is the cheaper error.
  **And the three bands falling short TOGETHER is not the only way to
  fall short**: a band answering for `cells` of them needs at least
  `ceil(cells / widest group)` different spellings, which is G9.4's own
  sentence and the same one the free-text refusal reads, and where its
  own domain cannot supply that many no packing of the other two
  repairs it. The summed reach can miss that, because it lets the
  smallest published groups answer for every band at once.
- **V4.1-A1 (lane ID-ROOM, plan P4-D432, 2026-10-24): one more lowering,
  a record number's corner, beside the four and not one of them** -- it
  lowers no count to an envelope; it names facts the twin gives up by
  construction. Where an identifier column publishes `layout_exclusions`
  (contract 7.12b), `validation.moved_off_the_real` reads, off the
  description alone and as this validator's own second opinion: every
  named layout no exclusion is published for, whose twin values the
  generator writes wider than every real cell (method G9.6b) -- its
  census entry, subcheck `forms.published.<layout>`, is
  REPORT-ONLY; and the shortest and longest lengths, subchecks
  `length.min` and `length.max`, are REPORT-ONLY with it wherever such a
  layout is named, wherever the census holds a `(withheld)` pool, or
  wherever it counts fewer cells than the column holds (cells outside the
  named layouts, whose twin values are written wider or by the G1 floor).
  `layout_exclusions` itself is REPORT-ONLY wherever it
  is published, subcheck `layout_exclusions`: it says what no real cell
  holds, and no written file is checked against it. Each is a listing
  entry citing the plan, never a check that cannot fail; every other
  identifier check stands as before, the census entries of the layouts
  carrying an exclusion among them, but for a layout of figures alone whose
  exclusion opens with a nought (lane HB, plan P4-D442): its twin values wear
  that layout's zero fill, kept at their width, so its entry is REPORT-ONLY
  as a layout with no exclusion is (`parsing.leaves_its_layout`). A description publishing no
  exclusion lowers nothing. A real table validated against its own
  description holds every one of these facts and is simply not asked
  them here.
- **V4.1-A2 (lane ID-ROOM's repair, plan P4-D432, 2026-10-25): a record
  number written wider**, measured, never assumed. Every real cell's
  merged key is shorter than the spill's (contract 7.12b), so a measured
  cell whose merged key is as long (`taxonomy.written_wider`) is one the
  twin wrote wider -- a value of a class or a date its layout's excluded
  template could not take, or a value of a layout the census leaves
  unnamed. THE EXACT BAR IS TRIED FIRST. A census entry of a layout
  carrying an exclusion MISSED by holding fewer cells than published is
  an AUTHORIZED-DEVIATION, citing the plan, where the measured file
  holds cells written wider and every such shortfall together is no more
  than them; a surplus, or a shortfall they do not cover, stays MISSED.
  `length.min` and `length.max` MISSED are an AUTHORIZED-DEVIATION where
  the file holds cells written wider and every other cell lies inside the
  published lengths. And where every named layout publishes its own
  prefix and the column none, a cell written wider wears no named
  layout, so one more silent check, subcheck `prefix.(spill)`, holds it
  to one of the published prefixes (Codex's review of the lane, item 4).
  A real table holds no cell written wider and is asked every fact
  exactly.
- **V4.1-A3 (lane ID-ROOM4, plan P4-D489, 2026-11-12): a made-up spelling
  written wider**, measured, never assumed. A `numeric_unrepresentable`
  block carrying the detection evidence NF139 has every twin cell written
  one letter or figure longer than the column's longest value (method
  G10.5 step 8), so that none equals a real one. THE EXACT BAR IS TRIED
  FIRST: subchecks `counts.min_length` and `counts.max_length` MISSED by a
  length the measured file holds LONGER than the published one are an
  AUTHORIZED-DEVIATION citing the plan; a shorter length stays MISSED, and
  every other count of the block -- the census, the signs, the wholes --
  stays exact. A real table holds no cell written wider and is asked both
  lengths exactly.

- **datetime-offsets-withheld** (P2-D9): a datetime column whose
  `utc_offsets` map is the single `(withheld)` key. Then `utc_offsets`
  and `datetimes_read_at` are REPORT-ONLY, and the two TAILS are not:
  a boundary is an instant, which a cell carrying no offset still gives
  back exactly. *Stage 3 (plan P4-D328): the two endpoint offsets this
  corner also named are gone from the format, and so is the shape that
  stood beside it -- a map naming real offsets whose own end offset was
  withheld -- because no end is described any more.*
- **label-variants-short** (P2-D6): a label column whose published
  variants and withheld-variant multiset do not settle the published raw
  `n_distinct`. Then raw `n_distinct` falls to the G12.7 envelope.

  **AND THE FOLDED COUNT IS NOT ITS, WHICH IS WHY A CORNER IS ASKED PER
  FACT** (review item P3-V8-F3, plan amendment A-P3-25 clause 2). A
  corner authorizes the facts its own passage names, and these three do
  not name the same ones: the identifier corner names both counts and
  the multiset, G12.8 names the raw count and says "the same over the
  folded identities", and this one names raw `n_distinct` and nothing
  else. Folding is not a spelling question — however few spellings the
  published variants supply, a label column's folded identities are
  settled by its published levels and the construction meets that count
  exactly — so a validator asking one field-blind question for both
  counts hands this envelope to a fact it does not govern. It did: a
  description publishing folded 2 against a supply of 3 printed the bar
  `2 (between 2.0 and 3.0)`, and a file holding three folded identities
  where the description publishes two was reported an AUTHORIZED
  DEVIATION instead of a MISS.

  **A withheld-variant KEY is an occurrence count and its VALUE is how
  many spellings covered that many rows each** (review item P3-V7-F3,
  plan amendment A-P3-18 clause 2), so the rows such an entry covers are
  `key x value`, exactly as G12.7 writes it. Adding the value alone
  makes a level its withheld variants covered exactly look short, which
  invents one more spelling for it and puts the EXACT bar on a count the
  construction cannot reach. `S` is settled by the published level
  blocks alone, so both writings compute the same number and the suite
  compares them directly.
- **numeric-spellings-short** (P2-D6): a numeric column whose permitted
  spellings do not settle the published raw or folded distinctness. Then
  those fall to the G12.8 envelope.

  **The envelope is two-sided and the corner is asked in both
  directions** (review item P3-V7-F4, plan amendment A-P3-18 clause 2).
  G12.8 fixes `min(supply, n_distinct) <= n_distinct(twin) <=
  max(supply, n_distinct)`, so a column whose own permitted spellings
  force MORE identities than it publishes owes the envelope exactly as
  one that falls short does. Asking only whether the supply fell short
  put the exact bar on a floored style map naming fifteen leading-zero
  cells against nine published values, and reported the shipped
  generator's own twin MISSED.

  **And the supply this document can compute is a PAIR, not a number**
  (A-P3-18 clause 5 as corrected by A-P3-25 clause 3). G12.8's supply
  has TWO summands and both are read here. The first is the numbers
  class: each (value, style) group of it supplies one spelling where the
  style is `plain` and its own cell count otherwise. The second is every
  OTHER class — `min(its cell count, its share of the budget in G6.5)`,
  where the budget is allocated from the published count over the four
  class counts in G6.5's fixed order, one spelling to each non-empty
  class and the remainder offered in that order. That second summand is
  arithmetic on published numbers and needs nothing V1.4 keeps out, and
  it is counted at BOTH ends. **Leaving it out is what made the bar
  vacuous**: twenty whole numbers written one way beside two cells that
  are not numbers read a floor of ONE, so the envelope reached from one
  value to every cell of the column, both distinctness obligations
  became listings under the rule below, and a file one different value
  short of the published count was told nothing was missed.

  The published style map fixes the style half of the first summand
  exactly and says nothing about the other half — how many different
  VALUES the plain cells carry is decided by the value construction of
  G5 and G7, which V1.4 keeps out of this module and which this document
  does not rewrite. That is the whole of what is unknowable here. So a
  FLOOR is taken, where all the plain cells carry one
  value between them, and a CEILING, where each carries its own and no
  more of them than the published count of different values; a withheld
  style count is not a style and is counted with the plain cells at the
  floor and at its own cell count at the ceiling. **The envelope this
  method draws therefore HOLDS the generation report's and does not
  equal it**, and no sentence here may say otherwise until that
  construction is written out. **How far it fails to equal it is stated
  rather than left open**: a file one different value short of a count
  the generation report pins is inside this envelope, so it is an
  AUTHORIZED DEVIATION here and not a MISS.

**And a corner's envelope that admits every count is a LISTING** (V3.4,
V3.5, and A-P3-18 clause 3). Where the floor above reaches one value and
the ceiling reaches every present cell — forced integers under a single
`plain` key are the case — the bar licenses a column that has collapsed
onto one repeated value and every count between that and the whole
column. Such an entry is not a check that happens to be generous; it is
a check that cannot fail, which V3.4 forbids by name, so it is a listing
with one sentence saying why and the census counts it where it counts
every obligation nothing in a CSV settles.

**V4.2 The classifier is written from this document, not imported.**
The generator decides the same question from its own text, and the two
writings are compared in the suite by BUILDING THE TWIN: a description
whose twin misses a fact the classifier claims no corner for turns the
green direction red, and — for `identifier-infeasible` — a description
whose twin holds every published value while the classifier calls it a
corner turns a battery red. A shared design error needs the same
mistake written twice from two texts.

**What that comparison does and does not reach, stated at its real
width** (review item P3-V6-F1, plan amendment A-P3-14 clause 3). This
paragraph said the two were compared "over every producer-battery
description and every frozen conflict case, and any disagreement is
red", and that was wider than what any test did. What the green
direction catches is ONE side: a corner the generator needs and the
classifier withholds shows up as a MISSED verdict on a conforming twin.
The other side — a corner claimed where the generator needs none — is
SILENT there, because the twin passes either way while three checks
disappear from the report, and that silence is how a false identifier
corner survived a green suite. It is now asserted directly for
`identifier-infeasible` against the shipped generator's own cells, over
a battery reaching all three bands, both whole-number readings and four
capacity boundaries taken from both sides. **For the other three
corners the reverse direction was still unasserted when this paragraph
was written**, and V4.2-A1 below is what closed it; nothing above may be
read as having claimed it earlier.

**V4.2-A1 The comparison is now BUILT, over every corner, and here is
what it asks and what it reaches** (2026-08-15, review items P3-V7-F2,
F3 and F4; the plan's amendment A-P3-18 is the ruling and this follows
it). Patching the corners one at a time is what failed: the repair the
paragraph above records introduced two of the three round 7 recorded,
all three of one shape — the validator's independent arithmetic disagrees
with the generator's, and the validator rejects or mis-classifies files
THE SHIPPED GENERATOR ITSELF WRITES. So the comparison is built, in
`tests/test_p3v7f2_corner_parity.py`, over a producer-built space of 219
descriptions reaching all four corners, and it asks four questions:

- **the shipped generator's own twin is measured by the shipped
  validator**, and no fact a corner governs may be MISSED where the
  GENERATION REPORT's own account says the twin holds it — exactly, or
  inside the envelope the ratified plan authorizes. An approximation
  OVERRIDES a deviation in that reading, because the generator files
  both for a fact it could not meet exactly but whose authorized bound
  its own cells landed inside, and such a twin is conforming;
- **where no corner is claimed, the two writings must agree that the
  description PINS the count**: this method puts the exact bar there,
  and the generation report says the same thing in the only words it
  has — the two ends of the bound it prints for that fact meet on the
  published number;
- **the identifier supply is compared family by family**, by walking
  the shipped generator's own index map and counting the spellings it
  actually writes, at every band and both whole-number readings;
- **and every distinctness bar the space prints must be one some file
  can miss**, shown by BUILDING those files rather than by argument.

**What it does not reach, at its real width.** The first question is
only as strong as the generation report is honest: a fact the generator
neither meets nor mentions is invisible to it. **A fact that report is
SILENT about is no longer skipped, though** (review item P3-V8-F3, plan
amendment A-P3-25 clause 2): the report names every fact its
construction could not meet exactly, so silence means the generator
PINNED that fact, and the second question now asks whether this method
pinned it too. Skipping it is what let G12.7's raw-only envelope sit on
a label column's folded count while the comparison walked past the entry
where the bar had been lowered. The third walks each
family's index map, which is affordable at one and two characters and
truncated above that, so wider families are compared at their published
arithmetic and not by enumeration. And on a column of NUMBERS the two
envelopes are compared by CONTAINMENT rather than equality, for the
reason V4.1 gives: this method can bound G12.8's supply from both sides
and cannot compute it without the value construction of G5 and G7.
**That containment is narrower than it was** (A-P3-25 clause 3): every
class but the numbers class is settled exactly at both ends now, and
what remains is measured — a file one different value short of a pinned
count is an AUTHORIZED DEVIATION here, and the battery asserts exactly
that rather than describing it.

**V4.2-A2 A number the description states in FIGURES is read as
figures** (2026-08-15, review item P3-V8-F5; the plan's amendment
A-P3-25 clause 1 is the ruling and this follows it). The keys of a
multiplicity map are row counts written in base ten, and the profile
contract admits them as digits and reads them with whole-number
arithmetic. This method reads them the same way. A reader that answers
in binary64 is exact only below nine quadrillion, and a key one row
short is one group MORE when a band's cells are divided by it: ten
groups of `9007199254740993` rows, which ten one-character figures cover
exactly, came back needing eleven, and the refusal of V9 stopped the run
on a description a twin exists for. This is the fourth site of that
class, so the guard for it follows the KEY rather than any one rule —
every field the contract annotates as a text-keyed mapping, from where
its keys are read out through every call that carries them, refusing
`parse_number`, `float`, `round` and `complex` and permitting `int`,
which on decimal text is exact at every size.

**V4.3 The G12 refusals are NOT corners.** They refuse GENERATION,
so no conforming twin exists for such a profile at all. A validate run
on one is a catalogued REFUSAL (V9), never a verdict and never a pass —
treating them as corners would launder an impossible obligation into a
passing report.

---

## V5. The disclosure gate: what a report may say about the measured file

**V5-A1 The one thing this section stops promising, and it is named
before any rule below is read** (2026-08-14, owner ruling; the plan's
amendment A-P3-13 is the ruling and this follows it). Every rule in this
section was written to hold against two different readers, and only one
of them is still in scope.

- **The reader of ONE report, who may not hold the measured file.** A
  quality report travels: it is written to a file, printed on a screen,
  and sent to whoever is deciding whether to trust a twin. Everything
  below is about that reader and **binds exactly as written**. What the
  report states, on any surface, stays inside what `synthtwin profile`
  run on the measured file would publish; no measured value, no string
  of that file, and no count its own description pools ever appears, in
  the report, on the screen, or in a refusal (V5.4, V9).
- **The person who submits DESCRIPTIONS OF THEIR OWN and runs the check
  again, watching which verdicts change. THIS SECTION NO LONGER
  DEFENDS AGAINST THAT PERSON.** Such a sequence of runs can narrow a
  number one report withholds — the count of a sub-floor group, the
  count of cells a form is written in, the header of a file the
  producer refuses — and no rule below is written to stop it.

**On whose authority, and on what reasoning.** The owner's, ruled
2026-08-14, with the consequence stated and accepted; no review verdict
and no implementer's judgment stands behind it. The reasoning is that
running this check on a file requires holding that file: `validate`
answers questions about a file whoever runs it already has in hand,
and a question they could settle by reading the file is not a question
this method has to refuse. **What that reasoning does NOT reach, so it
is not extended past it:** the report is a separate artifact that
leaves the person's hands, and one report is read by people who hold
nothing. That is why the first reader above keeps every rule.

**What this costs, said as a cost.** A number a single report withholds
is no longer a number this method claims cannot be found; it is a
number this method does not print. Anyone who could run the check
already had the file, so nothing is disclosed that was not already
held — but the guarantee is narrower than the words this document used
to carry, and a reader who took those words for a bound on what the
tool can be made to reveal was reading more than is now promised.

**Where this changes a rule below, it says so at that rule**, and every
clause that was written to defeat the second reader alone is corrected
in place rather than left to be reconciled: V5.3's second sentence and
V5.3-A2 are the two, and V5.3-A2's rule is withdrawn. Nothing else in
this section moves, and no rule here may be re-derived from the
withdrawn promise.

**V5.1 The rule.** The quality report may state about the measured file
only what `synthtwin profile`, run on THAT FILE under the profile's own
settings, would publish about it.

**V5.1-A1 Where the producer REFUSES the file, the envelope is the
refusal** (2026-08-14, review item P3-V3-F3; the plan's amendment A-P3-7
is the ruling and this follows it). Two questions are settled ahead of
the reader (V1.5-A1) and both of them are settled about files the
profiler's own reader refuses: a file with no data rows, and one whose
first row leaves a name blank or uses a name twice. Validation reports
on those rather than refusing, because V9 makes a structural mismatch a
verdict; and reporting on them, it stated four structural obligations
and every column's position against a header line that no run of
`synthtwin profile` on that file publishes a word of. Two header-only
files under one name were five verdicts apart.

**So on such a path the report states what that refusal states and
nothing else.** The no-data refusal says the file holds no rows, so the
row count is measured and missed and every obligation of every column
is missed with it — a column with no cells carries none of them — and
what only its header line could answer, the width, the presence, the
names, the order and each column's position, is WITHHELD under a
sentence of its own. The unusable-header refusal says which fault the
first row carries, so the header's presence, its names and its order
are missed with that fault on the line, while the width and the record
count — two numbers that refusal stops before reaching — are withheld.

**V5.1-A1.1 The report is chosen by the refusal the reader RAISES, and
the two faults are not the same size** (2026-08-14, review item
P3-V4-F3; the plan's amendment A-P3-10 clauses 2 and 3 are the ruling
and this follows them). Which of these two reports a file gets was
settled by a walk of the file taken before the reader was called, and
that walk and the reader had a precedence to agree about — a zero-byte
check and a ragged check stand between the reader's own two questions.
They did not agree, on four routes, and on each of them two files the
producer refuses identically got different reports. So the walk is gone
and the branch is the reader's own refusal: two files the producer
refuses with one sentence cannot reach two reports, because the same
refusal chooses the report.

**And what that refusal names differs between the two faults.** The
profiler's refusal for a BLANK name names the column NUMBER, so the
report states it. Its refusal for a REPEATED name quotes the NAME and
names no position, so `dup,a,dup` and `a,dup,dup` are one file to it;
naming the positions is therefore not "less than the name" but a fact
of its own, and the report states the fault alone. V5.4's rule that no
string of the measured file is ever printed is untouched: the name is
not printed either. On both paths the encoding rule is withheld too, because
which reading a file was read under is a fact the producer publishes
about the files it describes. Nothing is lost by any of it: neither
path is reachable by a conforming twin of the description that reaches
it, so every one of those obligations still answers on the file the
description calls right, and the file that reaches these paths misses
whatever its header holds.

**The degenerate zero-row forms are the one place this stops, and it
stops for V3.4's reason.** There the conforming twin ITSELF is a file
the producer refuses — V1.5 says the profiler's reader refuses these
forms and this one accepts them — so withholding would leave V6.4's
byte form unable to HOLD on any file at all and would take V6.4-A1's
repair with it. The residual that leaves open is stated at its size in
the plan's amendment rather than left to be found.

**V5.1-A1.2 And that stopping place is reached THROUGH the reader, not
around it** (2026-08-15, review item P3-V4-F3 carried; the plan's
amendment A-P3-20 is the ruling and this follows it). V5.1-A1.1 made the
reader's own refusal choose the report so that two files the producer
refuses with one sentence cannot reach two reports. A zero-row
description reached none of that: the branch on the published row count
RETURNED before the reader was called, and the report was built on a
walk of the file's characters. Against a headed zero-row description,
`column_1` over `1,2` and `other` over `1,2` are one ragged refusal to
the producer and drew 8 HELD / 1 MISSED against 5 HELD / 4 MISSED, and
`header.names` reported HELD about a file no reading of which finishes.

**So the degenerate report has exactly two routes and the reader has
spoken on both.** Its own NO-DATA refusal, which is what the conforming
file draws, and a reading that finished, which is a file holding rows
against a description asking for none. Every other refusal reaches the
report or the refusal that word chooses, exactly as it does against a
description publishing rows. The header line is still read out of the
file's own characters on the no-data route, because the reader refuses
before it hands any name back and there is nowhere else to get one —
but that reading no longer chooses anything, and the residual it leaves
is the one the plan's amendment A-P3-7 clause 3 already rules on, at the
size stated there.

**V5.2 Why the submitted profile's floor is not the envelope.** The
producer routes a two-valued numeric-looking column to a label role
BEFORE it reaches the numeric path, and withholds both labels when they
sit below the floor. A crafted numeric profile would walk a naive
validator straight past that routing and print the measured mean of a
column whose every published fact the producer would have withheld. So
the gate consults the FILE's own description, which V2.1 already builds.

**V5.3 What the gate governs: the verdict as well as the value.** A
within-bound or missed line stated against a candidate value is itself a
measurement-derived statement, ~~and repeated candidate profiles would
binary-search a number the file's own description withholds~~ — **that
second reason is withdrawn by V5-A1 above and this clause stands on the
first, which is enough on its own: a verdict printed in one report is
something that report says about the measured file, and one report is
read by people who hold nothing.** So where
the gate closes over a subcheck, its verdict is WITHHELD: neither the
measurement nor its outcome is shown, one fixed sentence says the file's
own description would not publish what this check measures, and the
count of withheld subchecks appears in the census. That the column
classifies differently than the submitted profile expects is itself a
fact the producer publishes about any file — the role axis — so the
signal stays inside the envelope.

**Amended 2026-09-18 (the repair pass of the extra round, plan P4-D264):
a clause whose permitted BAND excludes no file the description admits is
WITHHELD too.** A band is a licence, not a measurement, and where it
starts at nought and reaches the largest count the file could possibly
show the clause, no allocation can fall outside it: printing HELD then
tells a reader an obligation was verified when nothing about the file was
asked. Measured on `styles.remainder` over a census that pools every
cell — ten `+100.00` to `+109.00` beside ten `110e0` to `119e0` at a
floor of eleven, `numeric_styles {"(withheld)": 20}` — the clause read
HELD on all four of four hand-built allocations of those twenty cells,
beside `0 MISSED` and NO CHECKABLE OBLIGATION WAS MISSED. The clause is
not vacuous in general and the amendment does not make it so: beside
`{"plain": 30, "(withheld)": 20}` the band is 30 to 50 and a file
spelling 55 cells plain still misses.

**V5.3-A1 What the envelope is drawn round, and the test that settles a
disputed fact** (2026-08-14, review item P3-V3-F2; the plan's amendment
A-P3-5 clause 3 is the ruling and this follows it). The plan's A-P3-3
clause 6 settled `bytes.line-endings` and `bytes.terminal-newline`
outside this envelope on the ground that V5.1 is drawn round facts about
the TABLE a file holds. That ground needs a test, or every awkward fact
gets called a file fact. The test is **whether the producer publishes
the fact about ANY file at ANY count**:

- where it publishes it above a floor and pools it below one, the fact
  is inside the envelope and the floor governs it — because the floor is
  how the producer says the count is small enough to identify somebody.
  The blank/non-blank split of a column's missing cells is such a fact:
  `missing_by_source` names the exact spelling at or above the floor and
  the pool below it is counted in `n_missing_withheld` (V2.3-A3), so
  V2.4-A3 above governs it and no ruling may excuse it;
- where it publishes it about no file at any count, there is no floor to
  appeal to and no window to draw, withholding it withholds it forever,
  and V3.4 refuses a subcheck that can never verdict. That is the case
  the ruling is for, and it is a ruling rather than a derivation: it
  says the fact is one about the file's own form. Whether a numeric
  cell's TEXT is a spelling its own value licenses is such a fact —
  the producer's form ladder discards it by design, reading `1.5` and
  `01.5` as one form — so `styles.spelled` and `styles.canonical.<form>`
  state their verdicts.

**A ruling of the second kind carries its bound with it.** A spelling
can carry a person's own data where a line ending cannot, so what
escapes is bounded rather than waved away: neither subcheck prints a
measured count, and `styles.spelled` takes no number from the submitted
description at all — **which is no longer a bound this document owes,
and is written here as a fact rather than as a promise, for the reason
the next paragraph gives.**

**WHAT SUCH A BOUND OWES IS NARROWER FROM 2026-08-14, AND V5-A1 IS THE
RULING.** The half of it that mattered — neither subcheck prints a
measured count — stands unchanged and is what a reader of one report is
protected by. The half that was about somebody submitting one
description after another is no longer an obligation any ruling here
owes, because no rule in this section defends against that person any
more. What the clause above used to conclude from `styles.spelled`
taking no number — that such a person could get nothing through it — is
therefore struck as a promise and left standing only as the fact it
rests on, so that nothing here can be read as a guarantee about that
person and no future ruling has to establish one. Which of the six
FORMS a cell wears is published and floored, and stays gated.

**V5.3-A2 The bound is a property, so it is measured; and one of the
two did not have it** (2026-08-14, review item P3-V4-F2; the plan's
amendment A-P3-10 clause 1 is the ruling and this follows it).
`styles.canonical.<form>` compares its recount of non-canonical cells
against a count the SUBMITTED description names, so the verdict flipped
at exactly that recount and eleven candidate descriptions read the
hidden number off it — which this section was written to stop when it
was written, and no longer is (V5-A1 above withdrew that reader in
2026-08-14, after this clause was made) — through the subcheck a ruling
had exempted. **So a recount that a ruling has put
outside the envelope enters a verdict only at the publication floor's
own resolution**: rounded DOWN to a whole number of `small_cell_floor`,
which is the resolution below which the producer names no count at all,
and downward so that a MISSED is never a file the ceiling has not
actually been exceeded by. What a sweep can then locate is the
floor-wide block and not the count. The plan's amendment states the
residual at its size, prices the teeth this costs — a file less than one
floor over its licence is no longer missed there — and shows why teeth
at one cell and a bound better than the exact count cannot both be had.

**THIS CLAUSE'S RULE IS WITHDRAWN, AND V5-A1 ABOVE IS THE RULING**
(2026-08-14, owner ruling; the plan's amendment A-P3-13 clause 2). The
whole of A2 is a defence against the second reader V5-A1 puts out of
scope: the recount is read exactly again, `_at_the_floors_resolution` is
deleted rather than left unused, and a file ONE cell over its licence
MISSES again. **This RAISES the subcheck by the exact amount A2 priced
and lowers nothing**: the only files whose verdict moves are files
between one cell and one floor over a licence, and every one of them
moves from HELD to MISSED, which is the direction that cannot excuse a
file. Round 5 measured that A2 did not even buy what it cost — the
publication floor is itself a number the submitted description chooses,
so sweeping `small_cell_floor` from 11 upwards read the exact count back
off the rounded comparison — and that is recorded here as fact rather
than as the reason: the reason is the ruling. **What is still true of
this subcheck** is the half V5.3-A1's bound rested on: it prints no
measured count on any file, so one report carries the licence and the
verdict and never the recount. **To reverse**, restore the rounding
function and the one call, which costs teeth at every count inside a
floor-wide block and buys the block-resolution bound back against a
person who holds the file anyway.

**V5.3-A3 The file as its own description writes it** (2026-09-17,
plans P4-D221 and P4-D222, citing the owner rulings of 2026-09-17). A
form, a width, a mark or an offset fewer cells than
`parsing.census_floor` wrote is counted into the commonest named one, so
where the measured file's own forms map names its forms it pools nothing,
and every file it describes holds exactly those counts once its rare
spellings are read the commonest way. The style subchecks settle each
clause on those counts, and read the recount of cells needing a point
and of non-canonical cells only over the forms that description names:
a form it counts into another holds no cell of the file it describes.
The verdict is then the same for every file one description describes,
which is what V5.1 asks, with no window; the window of V5.1 is drawn only
where the map is one pool. `styles.published.*`, `widths.published.*` and
`pads.published.*` compare the published count with the count the file's
own description names, and a key it does not name is MISSED where the
published count reaches the floor. Measured: a file keeping two of the
twelve exponent cells a description publishes is missed on
`styles.published.exponent_lower` and `styles.at-least.exponent_lower`,
where plan P4-D221's reading of an absent key through a pool withheld
both. **What it costs, and it is the rule and not a gap:** a file with
fewer than the line of cells respelled another way describes exactly as
the file without them, so it is not missed -- 583 two-place and 5
one-place prices at a floor of eleven are the description of 588
two-place prices, and the real table must meet its own description.

**V5.4 What may be printed, exactly.**

- No string from the measured file, ever — not in the report, not on
  screen, not in a refusal. Every label named in the report is the
  profile's own published label.
- Whole-column counts print exactly: rows, present, missing,
  distinctness. The producer publishes these for a column of any role.
- A numeric summary prints exactly only for a column the FILE's own
  description sends down a numeric path.
- A per-label, per-style or per-offset measured count prints exactly
  when it clears the floor. Below the floor the line states only what
  omission from the file's own description already publishes: not held
  at its published count, the measured count below the publication
  floor and possibly zero, withheld. The exact sub-floor number never
  appears beside a name. What may print namelessly is exactly what the
  producer publishes namelessly, which differs by kind: the suppressed
  count list for labels, and only the single pooled total for styles
  and offsets.
- An unpublished-content line says the file holds values the
  description does not publish, in N rows, with N floor-governed the
  same way, and never says what they are.

**V5.4-A1 What a MISSED verdict prints when this clause keeps its
measured side back: the rule that keeps it, in words a person can act
on. THIS ADDS AN OBLIGATION ON THE REPORT AND CHANGES NOTHING ABOUT
WHAT MAY BE PRINTED** (2026-08-18, owner ruling of that date carried by
plan amendment A-P3-45; review item P3-V12-F2 clause (a)).

This clause says what may be printed and was read as saying what must
be printed instead, which is nothing. So a MISSED verdict whose
measurement is a string of the measured file, or a count its obligation
is never reported with, printed the description's request and stopped —
measured on a one-column table of sixty readings written to two decimal
places, checked against its own genuine description, which printed
`styles.spelled ... MISSED` and no line under it. A person is told
their file failed and not what it holds, on the page written to tell
them; and the report's own summary promised a found value under every
missed obligation, which made the page untrue about itself as well as
unreadable.

**The obligation.** Every MISSED verdict carries either the measured
value, where this clause lets it, or a sentence naming which rule keeps
the measured value back, what that rule buys — that one report may be
handed to a person holding no file — and what the person may do
instead. Two rules can keep it: the first bullet above, for a string of
the measured file, and V5.3-A1, for a count these obligations are
reported without. The sentence names one of them; it names no
measurement, and it is the same words on every file. **WHAT IS NOT
CHANGED:** every bullet above stands exactly, and nothing measured
enters a report that could not enter it before. HELD is left silent,
because nothing failed there and no reader is waiting to be told.

**V5.4-A2 The keyed recount's counts go through the floor** (batch 4t's
fix round, item 3; plan P4-D487; V19). Each count V19's recount measures
on the checked file -- rows, and present cells among them -- is written
out only where it is 0 or holds the floor's rows held by the floor's
people or more (the description's person columns read as the producer
merges them); fewer rows than the floor read `fewer than 11`, and the
floor's rows of fewer people `of fewer than 11 people`. Measured on the
review's table (4,000 pulse values of 1,000 people) checked against a
file blank but one value: the quality file printed `4000 rows, 1 of them
holding a value`, and prints `4000 rows, fewer than 11 of them holding a
value`, still MISSED. The verdict is unchanged.

**V5.5 On the ordinary case the gate does not close.** When the measured
file IS the twin built from this profile, Phase 2's owner decisions 5, 8
and 10 give it back the same types, the two descriptions agree on every
role, and everything prints. The withholding bites on a mismatched
file, which is where it must. **The one exception is named rather than
claimed away**: residual R-P2-13's missing-marker collision can move a
column's re-described role, and there the gate may withhold on a twin
that is otherwise conforming. It costs detail in the report and never a
verdict (V2.4), and the green battery of V8.4 asserts zero withheld
verdicts over fixtures built clear of that corner, with the corner
itself pinned by its own case.

---

## V6. Verdicts, byte rules, and exit status

**V6.1 The five verdicts.** HELD (the exact obligation was met);
WITHIN-BOUND (an APPROXIMATED fact inside both ends of its cited G12
envelope); AUTHORIZED-DEVIATION (a lesser outcome the ratified plan
names for this profile's corner, shown with the exact plan passage or
owner decision that authorizes it, taken from the registry's own
citations); WITHHELD (V5.3); MISSED (an obligation the ratified matrix
sets that the file does not meet). Listing entries carry no verdict and
appear only in the NOT-CHECKABLE census.

**V6.1-A2 A window that does not reach the published mean or standard
deviation is not a pass for a file far from that value** (repair of
the stage-2b integration; the owner's ruling of 2026-09-12 that
statistics computed on the twin are reliable). G12.3's windows are
drawn from the construction and not around the published value, so on
a column whose ladder the construction cannot follow they sit wholly
away from it. MEASURED: a 5,000-row column of amounts
(`lognormvariate(6, 1.4)`, one value of 124,284 above a 99th percentile
of 10,438) published a mean of 1049.66 and a standard deviation of
2697.30; its twin held 1485.25 and 7040.63, inside windows of 1438.37
to 1682.34 and 6442.66 to 8771.67, and was WITHIN-BOUND on both at exit
0. So for `mean` and `std` only, where the window does not reach the
published value, a file not holding that value exactly (V6.1-A1) must
also stand within half the window's width of it on either side, or the
obligation is MISSED, and the note under the line says which rule
missed it. Where the window reaches the value nothing changes. `skew`
and `kurtosis` keep their windows alone: they are drawn wide on
purpose, and no analysis this ruling protects reads them as it reads
the first two moments. The twin's own report passes no verdict and is
unchanged; it already prints both values and says where its range does
not cover the published one.

**AND ON A DENSE TAIL THE MEAN DISTANCE ANSWERS TO THE WINDOW
G6.6.8'S RULE 4 DRAWS AS WELL** (stage 4 lane S4c, plan P4-D377). Where
the ladder reads a tail as dense (`TailReader.dense_grid`) the
generator places its outer strata so their distances from the
published boundary sum to the published mean distance times the rows,
and the file's own tail is measured from its own boundary rung, so its
mean distance is the published one moved by how far that rung stands
from the published boundary, within the rung's own window, and one grid
step either way (`contract.dense_tail_mean_window`). The check reads
the hull of that window and G12.13's, so a file left where the
staircase put it stands where it stood. MEASURED: G2's dense tail at
1,000,000 rows drew 10,079.4 to 10,348.1 around a published 5,780.5,
so the real table was held only by its exact value and the twin's
5,412.8 was MISSED; the hull runs from 5,775.0, and the placed twin's
5,779.5 is WITHIN-BOUND.

**AND WHERE METHOD G6.6.8'S RULE 1 MOVED A DERIVED END, THE WINDOW
DRAWN WITH THAT RULE WITHDRAWN BOUNDS THE FILE TOO** (the second skeptic
of plan P4-D377's repair, item 1; Codex's review of lane G2, item 1, and
the two verifiers of its corrections). Rule 1 reads a tail's end, and with it
every window of G12.2, G12.3 and G12.13, through the reach the tail's
published pair proves, which widens the windows until they reach the
published values -- so the clause above stopped applying where it had
applied -- while the generator may still write such a column on the
ladder with the rule withdrawn (G6.6.8 rule 3). MEASURED: 1,001 readings
1000 to 1900 beside one `99900`, at a floor of eleven, written byte for
byte as 110cb46 wrote them, their spread 0.38 of the real one, were
MISSED by 110cb46's report on a `std` window of 0 to 3,090.8 against a
published 3,124.9, and passed on the rule's window of 0 to 36,011.8. So
on a tail block where the rule moved an end
(`contract.reach_moved_an_end`), the `mean` and `std` windows, each
tail's two distance windows and the window of each published rung the
rule moved are drawn a second time through the ladder read with the rule
withdrawn -- the windows 110cb46 drew, to the last digit -- and a file
not holding the published value exactly must also stand within a
distance of it that the second window sets, or the obligation is MISSED,
the note printing that window: for `mean` and `std` half its width, the
distance the clause above asks, and for a tail's `mean_distance` and
`rms_distance` and for a rung the furthest any value the window admits
stands from the published one. WHETHER OR NOT THE SECOND WINDOW REACHES
THE VALUE. Asked only where it did not, as the leftover round first
wrote this, it asked nothing where it did, and the rule's wide window
was the only bound: readings 1000 to 1900, each 150 times, beside one
`99900`, at eleven, draw the spread's second window 0 to 3,020.28 around
a published 2,557.30, and a file whose last cell is `300000`, its spread
7,711.31, three times the real one, missed none of its seventy checks
where 110cb46's report missed its spread and both of its high tail's
distances; it misses those three again, and the twin written there,
110cb46's own at 0.35 of the real spread, misses its spread, which both
earlier reports passed. AND WHERE THE SECOND WINDOW REACHES THE VALUE,
ITS OWN ENDS HOLD THE FILE TOO: a file outside it is MISSED unless it
stands within 0.05 of the published spread of a published mean or rung,
within a tenth of the spread of a published spread -- `K-S3-22`'s line
for a twin on the real moments -- or within three tenths of a published
tail distance of that distance. A distance alone fell short of the bound
110cb46 drew there: half the spread's second window above runs to
4,067.44, and the furthest a tail's or a rung's window admits always
takes in the whole window, so over 1,568 files altered from 196
column-floors -- a far cell moved, an outer tail stretched, a heap of far
values, the spread or the far side scaled -- 164 that 110cb46's report
missed passed every check, 108 of them where its window reached the
value: the column above with its far cell `149100`, its spread 3,821.84
-- 1.49 times the real one -- at floors of 11, 20 and 36, and 1,000
three-figure readings heaped low beside one `2064`, at fifty, whose `p95`
window the rule drew to 1,267.5 where 110cb46 drew it to 999.5 around a
published 865, with its far side half again as far out and its `p95` at
1,135. Held to the second window's own ends, 57 still passed, one where
110cb46's window reached the value -- through a `skew` and a `kurtosis`
the rule's reading lists (G5.6a) -- and 56 where it did not. AND WHERE
THE SECOND WINDOW MISSES THE VALUE, THE FILE STANDS BETWEEN THAT WINDOW
AND THE VALUE OR WITHIN THE SAME BAND PAST THE VALUE (the second verifier
of those corrections). The window's own ends alone would miss a file
holding all but exactly the value, but the distance alone held the side
away from the window only to half its width, and a tail's distances to
twice the published distance: the leftover round's own column, 1000 to
1900, each 100 times, beside one `99900`, draws the spread's second
window 0 to 3,090.81 against a published 3,124.94, and with its last
cell `119580` or `144180`, its spread 1.20 or 1.45 times the real one,
the file passed every check at floors of 11, 20 and 36, where 110cb46's
report missed its spread and its far tail's root-mean-square distance;
so did `K-S3-22`'s own column of `-4000` beside 500 to 648, at 36, with
its far cell `-4915`, `-6058` or `-6287`, up to 1.50 times the real
spread. Each of them misses its spread now; of the 1,568 altered files,
every one 110cb46's report missed misses a check, no source misses, and
none 110cb46's report passed is missed. The band near the value is for
the rule's own twins, which stand just past a reaching second window
where the value sits near its end: `00001` to `00149` beside one
`50000`, at 36, are written with a mean of 412.11 against a published
407.83 and a second window ending at 411.70. Over the 744 twins this
landing writes on the batteries' column-floors where rule 1 moved an
end, and 110cb46's 744 there, the second window's own ends miss one
check a distance alone met: a twin of the rule standing further from the
real far tail than 110cb46's, its mean distance 9.78 against a published
6.43, past the window's 0 to 9.0 and the band, where 110cb46's stands at
5.59; the stretch to the value changes no verdict there. Whether or not
the second window reaches the value, then, the check passes no file that
window misses unless the file stands between that window and the value
or within the band of the value, and none further from the value than
the distance above. A tail's distances and a
rung take the whole window's reach and not half its width because those
windows were never a margin around the value, and the rule exists
because the tail stands past them: 150 different Pareto readings at a
floor of 36 are written with their far tail's root-mean-square distance
at 569 against a published 666, the second window 304 to 425; half its
width would refuse that twin, while the furthest it admits, 362 from
the value, refuses a far tail three times the real one's. The line still
prints the first window, and the WITHIN-BOUND test is the first
window's alone:
the rule's own twin of `00001` to `00149` beside one `99999`, at eleven,
holds a spread of 8,153.5 against a published 8,158.9, outside the
second window, 0 to 2,945.5, and well within half its width of the
value. `skew` and `kurtosis` are not held to it. What the corrected
bound changes over the batteries is measured in plan P4-D377.

**V6.1-A1 Where the first two definitions both fit, HELD is the one
taken: a file holding the description's own value has met the exact
obligation, whatever its window says. THIS RAISES; nothing moves to a
worse verdict** (2026-08-17, owner ruling of that date; the plan's
amendment A-P3-40 is the ruling and this follows it; review item
P3-V10-F5).

**THE TWO DEFINITIONS OVERLAP AND NOTHING SAID WHICH WINS.** HELD is
"the exact obligation was met" and WITHIN-BOUND is "an APPROXIMATED fact
inside both ends of its cited G12 envelope". A file can satisfy the
first and fail the second, because none of these windows is a margin
around the published value: each is worked out from the description and
the size of the column, so a window can lie wholly to one side of the
value it is printed beside, and G12.4 ordinarily does at the top of a
date ladder. The implementation read the verdict off window membership
alone.

**MEASURED, on the shipped source table against its own description.**
`date-ladder.p99` printed "the description asks for: 2024-12-24 / the
file was found to hold: that same value" with MISSED above it, because
that rung's window ends a day earlier. Four rungs of that one table said
it — `recorded_on.p99` and `seen_on.p90`, `p95` and `p99` — and the
cardinality envelope of a column of dates said the same thing in
numbers on two more: "asks for 84 (between 106.0 and 240.0) ... found
84.0: MISSED". Six of the seven obligations that table missed against
its own description were this one line, printed six ways.

**THE VERDICT IS WHAT IS REPAIRED, NOT THE WORDING.** A page that says a
file holds the value and has missed the obligation to hold it is not
strict; it is a page no reader can act on, and the earlier repair of
2026-08-15 made it legible without making it true. So exact equality is
tested first on every envelope this method draws — the numeric ladder,
the moments, the date rungs, the two datetime cardinality counts and the
text-shape facts alike — and where the measured value equals the
published one the verdict is HELD.

**WHAT THE WINDOW STILL SAYS.** Where the window does not reach the
published value the line still says so, in the same words and under the
same verdict line, so that a reader holding the twin's report and this
one sees the same fact about the same window on both pages. What
changes is what the window DECIDED, not what it is.

**WHAT DOES NOT MOVE.** A file holding anything other than the published
value is settled by its window exactly as before, inside it and outside
it. Nothing moves to a worse verdict, no obligation leaves the census,
and the counts that shift are HELD upward and WITHIN-BOUND downward by
the same number.

**V6.2 Byte rules, each an executable subcheck.** UTF-8; no byte-order
mark; LF line endings; a terminal newline; the row count; the column
count and order; the header present exactly when
`source.header_source` says so and its names read back byte for byte,
including the quoted U+FEFF exception.

**V6.2-A2 On a description of a WORKBOOK every byte rule is WITHHELD**
(2026-09-15, plan P4-D77). `source.dialect` describes how a DELIMITED
file is written -- its delimiter, the space after it, its escaping, its
line endings, its final newline, its byte-order mark, its quoting per
column. A table read from a spreadsheet workbook has none of those: the
file is a zip package of markup, and the description says so by
carrying a `source.workbook` block that is not `null` (contract 4.3b).
Measured against such a file the rules do not merely fail, they are
unanswerable -- the reader's survey of a package yields no delimiter to
compare -- and a report that called them MISSED would accuse a file of
breaking a promise its description never made about it. So every rule
of `_byte_checks` is WITHHELD there, on exactly the reasoning V6.2-A1
already applies to a file the producer refuses: these are facts the
description publishes ABOUT A DELIMITED FILE, and this file is not one.

What is NOT withheld is everything else: the row count, the column
count and order, the header, and every column obligation are checked on
a workbook exactly as they are on delimited text, because the profiler
read the workbook to state them and reads it again to check them. A
workbook validates against its own description with no obligation
missed.

THIS IS A WITHHOLDING AND NOT A PASS. The count stands beside the
verdict in the report's own census, as every withheld count does, so a
reader sees that these rules were not checked rather than being told
they held.

**V6.2-A3 On a description of a WORKBOOK the workbook block IS checked**
(2026-09-15, plan P4-D79). What V6.2-A2 withholds is the byte rules of
`source.dialect`, which describe a DELIMITED file and are unanswerable
against a package of markup. It withholds nothing else, and from this
landing `source.workbook` is measured in full: the twin of a workbook is
a workbook, so every fact that block publishes is an obligation. The
subchecks are named `workbook.*` and filed under the fact
`document.source.workbook` -- the sheet's place and count, the published
sheet names, the date system, the rows above the header, the records
holding nothing, the frozen rows, the formatted blanks beyond the table,
the defined table, the autofilter, the macro project, and per column the
cell-class census, the format-kind census and the format code.

Two of them are the reason the landing exists. A column whose cells were
TEXT publishes a text count, so a twin that wrote those cells as numbers
-- which is what every ordinary writer does to `00123` -- MISSES
`workbook.cell-classes`. A column whose cells wear a DATE format
publishes that kind and that code, so a twin that wrote the numbers bare
misses `workbook.format-kinds` and `workbook.format-code`. Without these
checks those two failures would show up only as a reader handing back a
different type, which is exactly the silent wrongness a quality report
exists to catch.

A file that is not a package at all, measured against a workbook
description, MISSES `workbook.package`. That is a miss and not a
withholding: the description says the table came out of a spreadsheet,
and a file that is not one does not meet that.

**V6.2-A4 What a workbook's twin cannot be held to** (2026-09-16, the
repair of landing 2b.10). V6.2-A3 made every fact of `source.workbook`
an obligation of the checked file. Four kinds of fact cannot be
obligations, and holding them as such failed twins that had done
exactly what the disclosure rule required.

1. **What a twin never carries.** A twin holds no macro project, writes
no formula and writes no defined name. `workbook.macro-project`,
`workbook.defined-names` and each column's `workbook.formulas` are
therefore WITHHELD, with that reason stated on the line. They cannot be
checked on the real file and withheld on the twin, because THIS
MEASUREMENT CANNOT TELL THE TWO APART: `validate` measures whatever
file it is pointed at, and a real table is checked by pointing `--twin`
at it. One verdict is owed for both, and a withholding that says why is
the honest one. The facts are named to the person instead on the
summary their own profiling run prints.

2. **A name that was withheld.** `sheet_names` publishes `null` where a
sheet's name may not be published, and the twin writes a NEUTRAL name
there. So the obligation is not list-against-list: a published name
must be on the sheet it names, and a withheld one must be either
withheld still (the person's own file) or the neutral name a twin
writes there (`dialect.twin_sheet_names`, one allocation shared by the
writer and this check). The measured names are the file's own and are
never printed. Compared as two rendered lists, every workbook whose tab
is not one of the generic names failed at exit 3.

3. **A count the smallest group held back.** A census entry or
`empty_rows_inside` published as `null` states no number, so there is
nothing for the file to meet: those entries are passed over, and
`empty_rows_inside` is WITHHELD as a whole. A column's `format_code` is
WITHHELD in the same way when the census entry for the code's own kind
was held back, because the twin then writes no cell of that kind and
the code appears nowhere in it. Since the files review's repair (plan
P4-D164) the disclosure rule withholds more -- a nought beside a
withheld count, and the smallest counts a reader could subtract to one
-- so a whole census is often held back, and a column then publishes
its commonest value class BY NAME in `value_class`: `workbook.value-class`
is checked exactly where that name is published, and WITHHELD where it
is `null`, which is the one fact that still misses a twin writing a
column of digit texts as numbers.

4. **A hidden state a lone sheet cannot keep.** `workbook.sheet-hidden`
IS checked -- the writer hides every sheet standing before the table's,
so that the twin's first visible sheet is the table's, and the twin
carries the chosen sheet's own state. The one exception is a workbook of
a single hidden sheet: such a file opens nowhere and synthtwin's own
reader refuses it, so the twin's lone sheet is written visible and this
subcheck is WITHHELD there.

`--sheet` reaches this command as well as `profile`. It was accepted on
the command line and never passed to the reader, so a real workbook
whose table is not on the first visible sheet was measured at whichever
sheet the reader settled on by itself.

The row a checked workbook's names stand on is the description's where
the sheet does not settle it (plan P4-D174). Rows of one cell above the
reader's header row, with no frozen panes and no autofilter at that row,
may be a title or the names themselves; the producer settles them by the
delimited preamble rule (plan P4-D186), and the checked file is read
with its names on the row `rows_above_header` puts them on, where that
row is the reader's or one of the rows of one cell above it. Where it is
none of them, the producer's rule stands and
`workbook.rows-above-header` is measured against it.

**V6.2-A1 The byte rules are the published form's** (2026-09-15, plan
P4-D86). The first four rules above are no longer constants: each asks
what `source.encoding` and `source.dialect` record — the encoding
(`bytes.encoding`, once `bytes.utf8`), the mark, the line endings in file
order and the last line's ending — and every other fact of the written
form is a subcheck of its own under `document.source.dialect`: the
delimiter, the space after it, the escaping, the separator line, the
end-of-file mark, the preamble, the header's quoting, the metadata rows
and their quoting, the header cells written blank or repeated, the
trailing delimiters, left-out cells, blank lines, records holding
nothing, and per column its quoting per cell class, its padding, a row
sequence and the row order. Each is measured on the checked file by the
reader's own survey, so a twin passes by being written the way its table
was and the real table passes by being itself. A class of cells a column
does not hold holds any quoting rule; `mixed` holds of any file; a
published left-out-cells or backslash rule holds of a file with no cell
that would show it; the line-ending rule compares only the order of
endings where the file holds a different number of lines, which the row
and blank-line rules answer for. Where the description publishes the
line endings or the blank lines COUNTED, past their caps
(`line_endings_spread`, `blank_lines_spread`), the rule compares the
checked file's own counts — how many lines end each way; how many blank
lines, where the first and last stand, what most hold — whatever its runs
or places number. The row order is asked of the records that hold
something, as the producer reads it. A checked file is read in the
published encoding wherever its bytes decode there without a mark
(`dialect.decoded_as`), and a Latin-1 or Windows-1252 description is
held to be written as UTF-8 only by a file that is valid UTF-8 beyond
ASCII and, read in the published encoding, holds a character the
description publishes nowhere (repair of landing 2b.9). Every one of these facts is published,
so on a file the producer refuses they are WITHHELD. That supersedes the
ruling of the plan's amendment A-P3-3 clause 6, by the test its
amendment A-P3-5 clause 3 wrote down: the producer now publishes the
line endings, the final newline and the mark about every file.

**V6.3 The numeric-style identity** is contract 7.5.7's, clause by
clause, with each published count a floor.

**V6.3-A1 A whole numeral this format cannot hold exactly is a spelling
of the value it reads back as** (2026-09-16, landing 2b.11, contract
C6-137, numbered C6-86 on its branch). The six permitted spellings of a cell are computed from the
VALUE that cell reads back as, and past 2**53 that value is not the
numeral the person wrote: `9007199254740993` reads back as
9007199254740992.0, whose spellings are the six forms of ...992. So a
real register of long whole numbers was reported MISSED on
`styles.spelled` for holding exactly the digits its owner typed — the
file could not meet its own description by any writing of itself, which
V1.2 forbids of a real file. Measured at exit 3 on 300 such rows as
delimited text and again as a workbook.

A cell is therefore in a permitted spelling of its value when its text
is FIGURES ALONE after an optional minus, it reads back as exactly that
value, and the value is at or above 2**53, the first whole number this
format cannot hold exactly. The clause is narrow so that the subcheck
can still fail, and each condition is one of the ways it still does: a
point, an exponent or a grouping mark takes a cell outside it (a
fraction width the census does not name is MISSED as before), and a
numeral naming a different value is outside it whatever its width.

**What this does not say.** The twin of such a column still writes the
canonical figures, because the description carries the value the format
read and not the digits that were typed. That is a limit of generation
past 2**53 and is named as one; this clause is about the obligation,
which was asking a real file for a spelling of a number its own cells
never held.

**One rule, not two** (the integration of landings 2b.6 to 2b.10,
2026-09-16). Landing 2b.7 closed the same limit in V1.4's list of the
spellings a real exporter writes -- the figures of a whole number too
wide for binary64, with its sign -- and that clause admits every text
this one does (264,387 measured, no exception). The validator holds
that one rule; the conditions above describe this amendment's reach,
not a narrowing of V1.4.

**V6.4 The degenerate zero-row forms** (Phase 3 plan owner decision 7).
A zero-row profile whose names were generated expects exactly zero
bytes; one whose names came from the file expects the header line and
its terminal newline and nothing more. The expected byte form IS the
executable subcheck, and the structural facts that zero bytes cannot
evidence — how many columns the schema has, their order, their
positions — are listing entries for exactly that predicate, with one
plain sentence in the census.
**"That predicate" is the ZERO-BYTE one, and the headed form is not
it** (2026-08-13, review item P3-V2-E-F5): a headed zero-row file
carries its header line, and that line evidences the column count, the
names and the order, so each of those is an executable subcheck there.
Reading this clause across both forms had put all three inside the byte
check's conjunction, which V3.6 forbids, and left two registry facts
bound by no entry at all while the census called itself every
obligation the description sets. The headerless form keeps the listings
and gains one check: that no header line was written, which a file of
no bytes evidences exactly.

**V6.4-A1 What the zero-row byte check answers for, now that three
facts have been taken out of it** (2026-08-14, review item P3-V3-F5;
the plan's amendment A-P3-6 clause 2 is the ruling and this follows
it). The clause above says the expected byte form IS the executable
subcheck and then takes the column count, the names and the order out of
it, and it did not say what was left. The first implementation read
"the expected byte form" as ONE PHYSICAL LINE ending in a line feed,
which is neither the bytes nor a record: `"reading"` quoted passed for a
description whose renderer writes `reading`, because how a name is
SPELLED was nobody's obligation once reading it back became
`universal.name`'s; and a published name holding a line feed is written
as one record over two physical lines, so the conforming file the
renderer writes was reported MISSED.

**What is left to this subcheck is the WRITING and the STOP**: the file
holds exactly one record, that record is written the way the generation
method's own writing rule writes it — minimal quoting, a doubled quote
inside a quoted field, the byte-order-mark exception — and nothing
follows it. The record's line ending is taken off before the comparison,
because which characters end a line is the two byte rules' obligation
and V3.6 forbids a subcheck to answer for another's. The canonical
writing is derived from the METHOD, never imported from the renderer
(V1.4), and the two writings are compared in the suite where both may be
imported, exactly as V4.2 compares the two corner classifiers.

**And a byte rule is about the file's RECORDS, not about a byte**
(same amendment). `bytes.line-endings` asks whether a carriage return
ends one of the file's lines. A carriage return inside a quoted field is
data the method writes on purpose, and asking whether one is present
anywhere in the file told a conforming twin it had broken a rule it
kept. For the same reason the measured file is read WITHOUT translating
line endings: the reader translates none, and a validator whose text
differs from the reader's is not standing in for the reader at all.

**V6.5 Exit status.** 0 when validation ran to completion and no
subcheck MISSED; 3 when it ran to completion and at least one did; 1 on
a catalogued refusal, which is validation that could not run at all; 2
on a usage error. Automation therefore tells a bad twin from a file it
never evaluated without reading prose.

**V6.5-A1 The exit status is read off the run's result** (2026-10-16,
plan P4-D395; specified, NOT BUILT until lane S5a). From stage 5 a
validate run, like a run of every other command, returns one result
object, and its exit status is computed from that object alone, by one
function of the command and the verdict: 0 when the check ran to
completion and missed no obligation it could judge (the verdict
`no-miss`, which claims no more: the within-bound,
authorized-deviation, withheld and not-checkable counts stand beside it
in the same object, and every withheld obligation is listed, as V7.3
item 4 asks of a pass), 3 when it ran to completion and missed a
checkable obligation, 1 on a refusal (a refusal keeps exactly the
misses whose report had already been shown, so one while writing the
report keeps them all, and still exits 1), 2 when the command line
could not be used. The values are V6.5's and do not
move. What moves is that no code path chooses an exit status of its
own, so a caller reading the result and a caller reading the exit
status are never told two different things. The same object holds the
misses in the one order the plan fixes, and the quality report keeps
the order V7.1 gives it.

---

## V7. The quality report

**V7.1 Order.** The verdict summary first, then the honest bounds, then
the fact-by-fact detail, then the analyst-expectations section, then the
handling rule. Every interpolated string passes the display boundary
once, label variants included. The report's normative byte layout and
its golden hashes are revision 1's, with the completed entry table; this
revision fixes the order and the obligations, not the bytes.

**V7.1-A1 The report names the file it is about, before anything else**
(2026-08-14, review item P3-V2-G; plan amendment A-P3-4). The first
thing under the title is the NAME of the measured file, as the person
spelled it on the command line — the last component of the path, never
a folder and never a whole path. The report says it is a report about
ONE file, so it says WHICH before a reader reaches that sentence.

The name is the only string in the report that came neither from the
description nor from this method's own words, and it is safe to be
there for a reason V5 does not have to reach: it is not a fact about
the table the file holds, and it was typed by the person reading the
report. It passes the display boundary exactly as a published label
does. Nothing about where the file SITS is recorded, so a report says
the same thing wherever it is kept, and the same check on the same
bytes writes the same report in every folder (V10).

The output file's own name is derived from the measured file too. One
profile can be measured against any number of files; a report name
derived from the profile therefore named one file and described
another, refused a second candidate for a collision that had nothing to
do with what was measured, and under `--replace` overwrote the first
file's report with a report about a different file under the first
file's name.

**V7.2 The summary is generated from the census alone.** It states how
many subchecks HELD, how many landed WITHIN their stated windows, how
many were AUTHORIZED-DEVIATIONS with their citations, how many were
WITHHELD, how many MISSED, and how many obligations were NOT CHECKABLE
and why. There is no sentence of the form "every published fact was
found": on a profile with corners or approximated facts it would be
false by construction, and it cannot be written from these verdicts at
all. A pass means **no checkable obligation was missed**, with the other
counts standing beside it and never folded into it.

**V7.3 The limits it carries, every run.** No cross-column structure was
validated because none is carried; rows independent and the grain
undescribed; numbers computed on the twin are not research results; and
the verdict-scope sentence — a passing report is not a fitness verdict
for any analysis, it validates nothing the profile does not publish, and
it cannot tell a synthetic file from a real one, because nothing in a
CSV proves provenance.

**V7.4 The analyst-expectations section** names what this version checks
(single-column shares of published labels, distribution ladder positions within
stated windows, spread and shape summaries within stated windows,
missing-value counts, value-format read-back) and what it does not (any
target tying two columns, and any target about row grouping), saying
that those need cross-column structure this version deliberately does
not carry, and that carrying them is later work with its own plan and
its own contract change. It promises no version, no slot and no date.

**V7.5 The fourth artifact.** The report states measured facts about a
real-derived file, so it is real-derived material exactly as the
profile, the twin and the generation report are, and it says so.

**V7.5-A2 — and it names every file a full run leaves behind, which is
FIVE** (plan amendment A-P3-8 clause 2, 2026-08-14). The handling rule
this report carries enumerates the description, the plain-language
summary beside it, the twin, the twin's report and this quality report.
The summary is on that list because the profiler writes its description
twice — once for a program and once in words — and the half a person
reads repeats the published labels; a rule that named four files told a
reader by omission that the fifth was free to travel. Nothing about
what this report MEASURES changes; what changes is what it says about
keeping the files.

---

## V8. Non-vacuity

**V8.1 Every executable subcheck carries a registered red case**: a
perturbation of a valid twin that must produce MISSED — per rung, per
style, per level, per variant map, per offset, per extreme, per
structural rule. Wrong count, moved cell, re-cased label, re-spelled
number, shifted date, truncated file, re-encoded bytes, reordered
columns, edited header, injected byte-order mark, nonempty bytes in the
zero-row form.

**V8.2 A red case NAMES the subcheck it must fail**, and the battery
asserts that THAT subcheck reports MISSED. Other subchecks failing
alongside is fine; a perturbation caught only by a neighbour — the mean
tripping while a hard-coded rung check sleeps — is a red battery,
because the named subcheck did not do its job.

**V8.3 The coverage identity** walks the shipped executable-subcheck
table and asserts every entry has at least one registered, named,
passing red case.

**V8.3-A1 The walk is TOTAL OVER THE PREDICATES, not over the ordinary
one** (plan amendment A-P3-17 clause 3). V3.1 makes an entry's identity
a profile predicate, a column and a subcheck, and owner decision 7 ships
four predicates: a headed description, a headerless one, and the two
degenerate zero-row forms. A walk over ordinary fixtures alone is total
over ONE of the four, and calling it total over the shipped table is the
claim this specification exists to refuse. So both halves of V3.1's
identity proof — which registry fact each site binds, and that each site
can be made to MISS — run over every predicate the validator ships. The
two zero-row forms file fifteen executable subchecks between them, every
one of them carries an edit that names it, and the walk asserts that the
predicates reach a subcheck the ordinary fixtures do not, so that
widening it is measured rather than asserted.

**V8.4 The green direction.** Producer → generator → validator over the
every-role fixture and every frozen conflict case: zero MISSED and zero
WITHHELD, and on the conflict cases the AUTHORIZED-DEVIATION verdicts
must APPEAR with their citations.

**V8.5 The vacuity floor.** A counted floor of distinct red-case classes
per disposition class, so the battery cannot rot into one shared
perturbation.

---

## V9. Refusals

Validation refuses, rather than returning a verdict, when it cannot run:
the measured file missing, unreadable, a folder, or not readable as CSV;
the profile failing the strict loader; the profile meeting any G12 refusal
(method G12 fixes their number and their names, and this document
follows it rather than restating a count), whose message mirrors the
generation refusal and adds
that whatever the file is, it cannot be that profile's twin; the quality
target already present without `--replace`; the target resolving onto
either input; memory exhaustion; and a checked workbook column the
reading takes as clock times (plan P4-D382,
`workbook.stored_as_clocks`, a word the description reads as no
value being no present cell) where the description publishes numbers
for it
(`errors.checked_clocks_described_as_numbers`, review item 4 of landing
R3). That last is a change in the reading and not a fact about the file:
version 6 is extended in place (amendment A-P4-41), so a description
written before P4-D382 loads, and checked against its own unchanged
workbook of 1,000 `h:mm` cells it missed `axes.role`,
`axes.statistical_type`, `counts.n_numeric` and `counts.n_not_numeric`
at exit 3. The refusal names the column by position and says to describe
the table again.

**Every refusal reachable from validation names positions, never
values** — which column, which row — wherever the profiler's own form
would quote measured content. On this path the file may not be the
person's own table, and refusal text travels as freely as a report does.

**And every one of them is a catalog entry** (plan amendment A-P3-23,
review item P3-V7-F7). The G12 message was built privately inside the
validator, so the catalog's rules about what a sentence a person reads
must contain did not reach it and no test pinned its shape. It is
`errors.no_twin_of_this_description_exists` now, held to the same rules
as every other refusal, pinned clause by clause for each of the four
names method G12 fixes, and reached by running `synthtwin validate` on
a description the shipped producer wrote.

A structural mismatch is NOT a refusal: a wrong column count or a wrong
name is a MISSED verdict with a plain explanation, because the report is
the product even when the news is bad.

---

## V10. Determinism

The quality report's bytes are a fixed function of (the profile bytes,
the measured file's NAME, the measured file's bytes, the synthtwin
version) on one platform under the locked dependency set — the same
scope D12 gives the twin. The name joined that list with V7.1-A1
(2026-08-14): the report says which file it is about, so the same bytes
under a different name give a different report, deliberately.
Cross-platform agreement is verified empirically by golden report hashes
on every CI cell, exactly as the twin's are.

**Validation consumes no randomness, and this clause says at what level
that is enforced** (2026-08-14, review item P3-V2-F-F2; plan amendment
A-P3-4). It used to say that the offline scanner's policy asserts the
validate closure cannot reach a random source. That was false, and
measurably so: a fresh interpreter running only `validate` gains
`numpy.random`, `numpy.random.mtrand`, `random`, `secrets` and `uuid`,
because validation must read a CSV, reading a CSV means pandas, and
pandas imports numpy. What is enforced, at three levels, is:

- no module of the synthtwin package on the validate path imports a
  random source — the offline scanner's policy over the source tree,
  plus a static walk of the closure;
- the validate path never reaches the generation module, where this
  package's own random number generator lives — asserted in a FRESH
  INTERPRETER against `sys.modules`, because inside a test process the
  module cache answers for whatever an earlier test imported;
- a validate run DRAWS from no random source — every reachable source
  in the process is trapped and the whole command is run at them.

The third is the property the determinism clause above needs. A random
source being present in the process is not a defect; drawing from one
would be.

## V12. Between columns: the chain's families checked (stage 6, plan P4-D407; layer L1 built behind the chain's switch, plan P4-D430)

**No shipped command runs anything in this section**, and the sentence
at the head of this document (no cross-column check of any kind, because
the profile publishes none) stays true until the landing that ships
stage 6. *Amended Monday 2026-11-09 (plan P4-D464): that landing has
shipped. Every `synthtwin validate` run reads the description through
`contract.load_profile_document` and runs this section where it carries
a chain; one that carries none is measured, reported and exited exactly
as before (the internal unswitched setting alone reads it the old way).* What follows is what lane CHv builds for the chain,
layer L1, against the families `docs/spec/profile-contract-v6.md`
section 4.6b publishes and the arrangement
`docs/spec/generation-method-v1.md` G16 makes. The held page of plan
P4-D394 numbered its checks V11; that page is superseded (plan P4-D407)
and the number V11 stays unused. The moments' lines are lane MPOL's to
add, and the patient layer's lane MG's.

**Built for layer L1, behind the chain's switch (2026-10-24, lane CHv,
plan P4-D430).** `synthtwin validate` handed the switch that `profile`
takes (`cli.main(..., chain=...)`; no option, variable or file sets it)
loads the description with its chain (`contract.load_profile_document`:
S23 to S28 before a byte of the file is read) and, where it carries one,
adds the lines of V12.2 that this version's chain can carry
(`src/synthtwin/chain_validation.py`): an `L0` band-total line a column,
a line a family, and every candidate pair with its published word, a
pair reading `implied` beside its implied table and dealing spread. The
written quality report holds them in a section of its own, counted in
its verdict and its exit code; the screen prints that section as one
line. A description carrying no chain is checked, reported and exited
exactly as without the switch. The readings this build takes where the
clauses below leave one open: (a) a cell standing in no published band
(a starting band no `L0` band joins) makes its column's total line
MISSED; (b) RULE W1 and RULE WE are read once over the whole published
chain beside the file's own facts (its own-fact groups by the producer's
two readings, `chain_rules.small_group_bands` and
`chain.value_run_bands`, on its own description and values), and where
either refuses, every family line takes V5.3's sentence; (c) a column
the file lacks or reads under another role makes its total line and
every family holding it NOT CHECKABLE, and is read for (b) as holding a
group in every band; (d) an implied table is computed in whole numbers
from the published families (each family's child share given its
parents' cell) and printed as shares of the tabled rows to four
decimals, its dealing spread bounded by integer square roots and written
to four decimals. The design's 3.6 (BC-ARCH version 2.3) asked for a
moved target and for mutant 5's descendants read OUTSIDE; V12.2, V12.3
and V12.4 below replace both, and this build follows them. Slopes have
no line: this version's loader refuses a description carrying one (S26).
AMENDED 2026-11-04 (lane RO, plan P4-D459): the sentence read "Slopes,
carried rules and derived columns have no line"; a carried rule now has
V12.2's two lines behind the switch (`chain_validation._rule_lines`): its
failing rows read on the file under MR.2's reading against the published
class, and a derived column recomputed as `B - A` at its published edges
and counted at its parent's published level against its table, each the
verdict alone, judged only where the rule's base columns' total lines
read HELD and V5.3's gate stands open; a computed column's own counts are
neither checked nor printed (V12.3). Measured (wave6/CHv,
`cost.py`, a loaded machine): on a clinic table of five columns the
lines add 0.6 s to the measurement's 6.6 s at 20,000 rows and 8.3 s to
63.1 s at 200,000 rows, at a peak of 230 MB; 2,000,000 rows are not run
here.

**Repair 1 of the build (2026-10-24, lane CHv's skeptic 1 and the codex
review, plan P4-D430).** Four readings join (a) to (d): (e) the file's own
description is read FOR PEOPLE: where a column the description or the
file's own description reads as record numbers (declared, the person
column, or read `identifier`) repeats a value on the file, `profile` run
on the file counts every value in people and publishes no family (the
chain's `OFF_PERSON`), so every total and family line is NOT CHECKABLE,
in words that say why; (f) the own-fact groups of (b) are read on a
description of the file that holds its CALENDAR CENSUSES (built, on a
switched run, only where the chain holds a column of dates or times),
since a periodic census draws some of them; (g) an implied table is
carried along the chain's junction tree from its first column's family,
each family's published table being its clique's joint count, one walk
of the tree a leading column, and is worked out only within bounds the
description alone sets (at most 1,024 cells, 65,536 joint cells held at
once, 4,000,000 products over the section; a pair past one prints its
word and why, no share and no spread); (h) each column's codes are held
in one byte a tabled row (a list of whole numbers past 254 bands) and its
own-fact groups read while its readings are in hand, which are then let
go. Without the chain's lines the report is the bytes it was; with them,
its verdict names the between-columns misses, its fact-by-fact part says
where they are, its first limit and its expectations say which tables
between columns were checked and which targets were not, and its
handling paragraph counts the "not judged" lines apart from V5.3's.
Measured (wave6/CHv/repair1, `wide_peak.py`, ten blocks of the clinic's
five columns, a loaded machine): at 20,000 rows by 50 columns all 1,124
implied tables are worked out and the lines take 53.6 s of the switched
measurement's 129.8 s, most of it each column's reading by the
profiler's own `chain.read_column`; their own traced peak is 12.4 MB at
20,000 rows and 51.3 MB at 200,000, the codes 10 MB of it (one byte a
row and column, as V12.6 counts), the switched measurement's whole
footprint 401 MB at most there. At 2,000,000 rows the reading alone,
growing with the rows, is about 100 times its 20,000-row figure:
`K-S6-15`'s (lanes CHb, MPg, SX).

**Repair 2 of the build (2026-10-25, lane CHv's verify of repair 1,
plan P4-D430).** The verdict's NOT CHECKABLE count holds two kinds, and
its sentence says how many of each and where each is named: the
obligations no CSV can evidence, listed under WHAT COULD NOT BE CHECKED,
AND WHY, and the between-columns lines the file cannot be checked for
under (c) or (e), named in the section BETWEEN COLUMNS; that list ends
by pointing to the second kind. Without such a line both are the bytes
they were. Reading (f) holds for times of day as for dates, and (e)'s
three sources (the description's declared record numbers, its role
`identifier`, the file's own description) are one on every written
file: a description reads a column `identifier` exactly where its
settings declare it, and the file's own description is built under the
description's declarations. The cost of (f) is one more description of
the file on a switched run whose chain holds a date or time (measured
at 20,000 rows by six columns, five and a visit date, a loaded machine:
9.42 and 9.44 s against 8.16 and 8.20 s, about 15 % more); it is not
folded into V2.1's, which the base checks read and which landing
3b.1 builds without the censuses.

**V12.1 The measurement re-uses the published choices and makes none of
its own.** The file is re-described as V2 says. Each eligible column is
cut at its PUBLISHED ladder (contract 4.6b.2), and every published
family is counted at its published levels over the measured file's
tabled rows (contract 4.6b.5, read on the file's own records holding
nothing), by the profiler's own counting. The validator never merges a
band, never chooses a level, a family or a chain, never draws, and never
reads the installation's key: re-choosing would measure the file's own
best families, which a twin could meet while missing every published
one. A slope is read, only where the description publishes one, by
contract 4.6b.6's fit on the measured file's codes.

**V12.2 The checks.**

| object | check | kind |
|---|---|---|
| a family's table | the measured table equals the family's PUBLISHED table cell for cell. The validator computes no moved table: a twin whose family the generator moved (the generation method's G16.6) does not hold the published table, and its DEVIATIONS say so (contract 4.6b.8). The line prints the verdict and the published table, and the verdict only as V12.3 lets it stand | EXACT-OBSERVABLE: HELD or MISSED |
| a published nought of a family (a rule word among them) | no measured row stands in it | part of the line above |
| an `L0` band total | the file's count of each `L0` band over its tabled rows equals the published total; the line prints the verdict and the published total. Each verdict is a fact of one column: HELD fixes the count at a published total, 0 or at least `f`, and MISSED excludes one value, so neither bounds a count inside 1 to `f - 1` | EXACT-OBSERVABLE with layer L0; a column made without its band totals reads MISSED, and its families are not judged (V12.3) |
| a pair reading `implied` | printed as the description publishes it: the table the chain IMPLIES at the two columns' chain levels (the junction-tree product of the published families along the path between them, in exact fractions) and its DEALING SPREAD `s`, half the sum over the implied table's cells of `sqrt(p (1 - p) / n')`, `p` each cell's implied share and `n'` the description's tabled rows; nothing measured on the file is printed for it (V12.3) | REPORT-ONLY, named, never a check |
| a slope | the measured `beta` against the published one, in standard errors: the published `sigma` times the root of the slope parent's diagonal entry in the inverse of the parents' pooled within-cell cross-product matrix of codes on the file (with one slope parent, `sigma` over the root of its pooled within-cell sum of squares); marked inside (within one) or outside. Where that matrix is singular on the file, the parents to which contract 4.6b.6's fit gives `beta` 0 there (a pivot nought in its exact elimination, in the parents' order: a parent whose codes do not vary inside any cell, or one the earlier parents determine) are left out of the matrix, each printed "not measured on this file: its codes do not vary inside the family's cells once the earlier parents are read", and the others' errors are read from the inverse of the matrix that remains, which is then not singular; where an error is 0 (the published `sigma` 0), the line reads inside only where the measured `beta` equals the published one to four decimals (Codex's item 12 of 2026-10-19: forty readings in two tight clusters coded 0 and 255 give a within-cell sum of squares of nought at `L2`) | REPORT-ONLY |
| a carried rule (contract 4.6b.7, `rules`) | the file's failing rows, counted as the contract defines them, lie in the published class: at most `f - 1` under the phrase, exactly the published count in a count class (a derived carrier only); the verdict alone is printed, only as V12.3 lets it stand | EXACT-OBSERVABLE: HELD or MISSED |
| a derived column's family | the derived column recomputed on the file (`B - A` where both hold a reading, absent elsewhere) and `{D \| A}` counted at its published levels equals the published table cell for cell; the verdict alone, only as V12.3 lets it stand | EXACT-OBSERVABLE: HELD or MISSED |
| the records holding nothing (stray rows, generation method G16.5) | no line of this section: the file's census of records holding nothing is judged by the checks its own keys already have (`bytes.empty-rows` among them), and the twin's DEVIATIONS name the stray rows left | none here |
| the structural words | printed as the description publishes them; the loader has already checked them (contract S27) | named, never a check |
| the description itself | invariants S23 to S28 | the loader refuses, naming the family or column |

A family whose column the measured file lacks, or reads under another
role, is NOT CHECKABLE (V3.3) and named as such.

**Why an implied pair and a slope never decide a verdict.** Each is a
quantity the chain implies, not one it meets: the dealing spread is the
spread of an independent dealing given the published families, not a
bound the construction proves (G12.1 asks for the latter before a fact
can be APPROXIMATED). So the report prints a slope, inside or outside,
beside the verdict and never folded into it, which is what a passing
report promises (V6), and prints for an implied pair only what the
description already holds (V12.3). How far a twin's implied pairs lie
from the real table's is measured by the KPI harness, which holds the
real table (`K-S6-01` (iii)), and judged for the person's own table by
the self-test in the private report (contract 4.6b.8), never by this
report.

**V12.3 What a report may print about the measured file** follows V5.1
and V5.3 unchanged: no more than `synthtwin profile` run on that file
would publish at the published levels, its verdicts included, and no
line whose form tells a number the line withholds. So:
- **no measured number stands on any line of this section** but a
  slope's (below): no measured cell, total or difference, no count of
  failing rows or of moved units, and no mark of where or by how much
  the file differs. Each EXACT-OBSERVABLE line prints its verdict and
  what the description publishes (the published table, total or class),
  so its printed form is the same whatever the size of what it
  withholds: a band total off by 3 and one off by 30 print the same
  line. The first build printed a total, a difference or a count of
  moved units only where it was nought or at least `f`, and otherwise
  the words "differs" with no number, and those words were the flag
  they were meant to avoid: beside a published total of 500 they stood
  exactly for measured totals of 490 to 499 and 501 to 510, and on a
  two-by-two table beside a printed margin of 11, "MISSED alone" stood
  exactly for a free cell of 1 to 10 (the verify of 2026-10-19, item 3,
  MEASURED);
- **the verdict is the check's result**, HELD or MISSED against the
  PUBLISHED table, total or class, and no rule about printing changes
  it: the first build's moved target `[[45, 10], [0, 45]]` read HELD
  under V12.2 and mutant 6 but MISSED under this rule, since a cell held
  ten (Codex's item 7 of 2026-10-19);
- **a verdict is a statement about the measured file (V5.3), so it is
  printed only where the file's own description lets it stand.** A
  family's verdict, a derived family's and a carried rule's stand only
  where every `L0` total line of their columns reads HELD, so the file's
  bands are the published ones, and where the published table is
  ELIGIBLE on the file's own description, which V2.1 builds: the floor,
  RULE WE read with the file's census of records holding nothing, and
  RULE W1 read with the file's own-fact groups (contract 4.6b.3), each
  carried rule's derived family read through its parent as the loader
  reads it (AMENDED 2026-11-06, lane RO's repair 2, the outside review's
  item 6: a file whose new small group of `A` the derived family
  confines read both rule lines HELD; a rule's line not judged is counted
  with the family lines not judged, its item 14). Where
  a total line reads MISSED, the line says in fixed words "not judged:
  the file's band totals differ from the published ones"; where the
  published table is not eligible beside the file's own facts, V5.3's
  fixed sentence stands in the verdict's place, and the census counts
  the line withheld. Whether a line is withheld is then a function of
  the description, of lines already printed and of the file's own
  description, never of the measured table. Codex's case (item 6 of
  2026-10-19): a published `AB` of `[[25, 25], [25, 25]]` beside an
  own-fact group of five rows in `A`'s first band, and a file keeping
  `A`'s values and `B`'s totals but reading `[[50, 0], [0, 50]]`. The
  first build printed every measured cell, each 0 or at least `f`, and
  so fixed "the group AND `B`'s first band" at 5, a family RULE W1
  refuses on that file; this rule prints MISSED and no cell. A HELD
  says the file's table is the published one, so it is printed only
  where RULE W1 admits that table beside the file's own groups, and a
  MISSED excludes one table from what the file's other published facts
  allow, as every base check's MISSED does where V5.3's gate stays open;
- a pair reading `implied` prints nothing measured: `profile` publishes
  nothing about a pair outside a family, and a measured statistic of its
  table can give a cell back. The first review's case: on 1,000 rows, a
  column of 15 and 985 rows beside one of 400 and 600, the implied cell
  6, a distance printed to four decimals as 0.0060 leaves the real cell
  3 or 9. Even inside or outside alone can: on 60 rows, columns of 15
  and 45 and of 30 and 30, "inside" holds the cell to 5 to 10;
- a slope is printed only where the description publishes one AND
  contract 4.6b.6's rule allows one on the measured file itself, with
  its standard errors, to four decimals;
- no count of a computed column's own rows is printed (contract 4.6b.7),
  no count of a carried rule's failing rows (its line gives the verdict
  alone), and no reason a pair reads `implied`.

**V12.4 The six data mutants (`K-S6-04`).** Each is a twin damaged one
way, and each must come out as stated, on fixtures with no sort column,
no records holding nothing and no row sequence unless the mutant names
one, since each of those fixes facts by row position:
1. one column's cells exchanged between two rows that lie in DIFFERENT
   parent cells, and in DIFFERENT bands of the column at the family's
   level, of a family where it is the child, every band total kept: that
   family MISSED (the held page's skeptic finding 12; an exchange inside
   one band would leave every table as it was);
2. one column shuffled on its own: every family holding it as a child
   under a parent, or as a parent, MISSED; a family where it is the child
   of no parent holds its own band totals, which a shuffle keeps, and
   stays HELD;
3. the records holding nothing placed after G16 by G2.1 step 2's
   within-column exchanges, which move eligible columns' cells: a family
   MISSED;
4. whole rows shuffled together: every line exactly as before;
5. a twin generated from a copy of the description whose family `F`
   lost one parent, validated against the original: `F` MISSED;
6. a file whose band totals differ from the published totals: the
   `L0` total lines of those columns MISSED, and every family holding
   one of them "not judged" in V12.3's fixed words, the same words
   whether a total is off by 3 or by 30, with no number printed.

**V12.5 Not vacuous.** Every EXACT-OBSERVABLE line has a red case in the
suite: mutants 1 to 3, 5 and 6; a twin whose order rule fails on `f`
rows under the phrase; and a derived family dealt by its band totals
alone, with a reading of the derived column beside an absent `A`. The
slope's line has a case where it prints outside, one where a parent's
codes do not vary inside the family's cells on the file ("not
measured") and one with two parents the first determines. Green cases
stand beside them: a twin with a stray row given a cell by an
ineligible column that no carried rule computes or reads, every family
HELD; the first review's 1,000-row pair and the 60-row pair above,
where the report prints the implied table and its spread and no
measured number; two files whose band totals differ from the published
ones by 3 and by 30 rows, whose lines print the same words; a file
whose measured table holds a cell of 1 to `f - 1`, whose line prints
its verdict and no cell, in the words a file holding no such cell
prints; and Codex's case of V12.3, which prints MISSED and no cell,
beside a file whose own-fact groups the published table confines,
whose verdict is withheld in V5.3's words whether its table is the
published one or not.

**V12.6 What it costs.** The tables are counted from the band codes, one
byte a row and column, a cell being the rows whose codes match: the held
page's prototype counted a six-by-six table in 26 milliseconds at
2,000,000 rows by bit masks. The implied tables are products of
published tables, independent of the rows. Lane CHv measures the whole
check at 200,000 and 2,000,000 rows under `K-S6-15`.

**V12.7 The patient layer's lines (lane MG, plan P4-D412; specified,
NOT BUILT).** Where the description's `relationships.grain` stands
(contract section 4.6c), the file is re-described as V2 says, with the
published choices and none of its own: its patients are read by the
published person column, its positions by the published position
column, every column at its published class, levels and edges. The
validator never draws, never chooses a census, a class or a family,
and never reads the key.

| object | check | kind |
|---|---|---|
| `r`'s census | the file's patients in each published band of `r` and its rows in the top band equal the published counts; the verdict alone | EXACT-OBSERVABLE: HELD or MISSED |
| a family of the patient chain | counted in PATIENTS on the file's patient table (each patient's value at its first position), compared with the published table as V12.2 compares a family | EXACT-OBSERVABLE: HELD or MISSED |
| a row family | counted in ROWS in each (parent cell, band) on the file, compared with the published table cell for cell | EXACT-OBSERVABLE: HELD or MISSED |
| a derived column | recomputed on the file (each patient's first date, own mean), cut at the published edges, its families counted as above | EXACT-OBSERVABLE: HELD or MISSED |
| a published `Q_P` | the file's `S_P`, on the published grid code and positions, in the published window | EXACT-OBSERVABLE: HELD or MISSED |
| a position-like column's list | the file's modal value at each LISTED position, among the values no earlier position lists (contract 4.6c.6 (c), as P4-D701 amends it), equals the listed one; a `null` entry is not judged, and a list of `null` entries alone prints no verdict (contract 4.6c.6 (c)) | EXACT-OBSERVABLE: HELD or MISSED |
| a patient-fixed column's row census, where published | read on the file's PATIENT TABLE: for each value, the sum of `r` over the file's patients whose value at their first position is that value, equal to the published count (contract 4.6c.5 (b)); never the file's own count of rows holding the value, which differs on the up to `T` patients the class lets hold a second value | EXACT-OBSERVABLE: HELD or MISSED |
| a patient-fixed column constant within each patient; a dealt date in order within each patient | not a line of this report (V12.8) | none here |
| the classes, the gate and the withheld maps | invariants S29 to S33 | the loader refuses, naming the column |

Each verdict follows V12.3: no measured number on any line, the verdict
printed only where the file's own description would publish the same
object (the census eligible on the file's own census, the family's
certificate passing on the file's counts, SWING passing on the file's
own `S_P`), otherwise V5.3's fixed sentence. THE CENSUS LINE IS JUDGED
FIRST, and always: a file whose census differs from the published one
reads MISSED on the census line, never "not judged" (the codex review
of 2026-10-20, item 5: the first build's last sentence made the census
line "not judged" exactly when its census differed, against its own
EXACT-OBSERVABLE kind and mutant 7's MISSED). Only the lines that read
the census or the `L0` totals, a family, a row family, a derived column,
a trend and a row census, read "not judged" in V12.3's fixed words on a
file whose `L0` totals or census differ: the `L0` totals of the file's
own columns and of `r`, never a derived column's, whose patient totals
are what its own line judges (mutant 11 reads MISSED there).

AMENDED Monday 2026-11-09 (lane GRb, plan P4-D465): V12.7 BUILT behind the
chain's switch, `chain_validation.patient_lines`, reached by one call of
`lines_of` where `grain` stands. Its readings: patients by the published
person column's cells as written on the tabled rows; positions by the
published position column's readings; every column at its published
ladder through the profiler's own reader (`chain.read_column`); an own
mean and a grid code read exactly (`patient_rules.own_mean_band`,
`grid_code_of`). V12.3's gate is read as the file's own counts of the
object holding no count of 1 to `f - 1` (patients for a family of the
patient chain and a trend cell, rows for a row family); otherwise the
line prints `not judged` in fixed words. The trend, position and row
census lines print in the written report's patient section (`quality`).
V12.9's mutants 7, 8, 9, 10 and 12 are pinned in
`tests/test_stage6_patient_generate.py`; 11 and 13 need a first-date
column and a row census beside an open top band, which the gate's tables
do not publish (owed), and `K-S6-04`'s driver is not widened (owed).

AMENDED Tuesday 2026-11-10 (lane GRb's repair 1, plan P4-D465; LANE GRb
RULINGS 4 (3) and (5)): A DERIVED COLUMN'S TOTALS CLOSE NO FAMILY. A family
of the patient chain and a row family read "not judged" where the `L0`
totals of the file's own columns or of `r` differ, never where a derived
column's patient totals do: those are what the derived column's own line
judges, so its family reads MISSED there (the build gated on them too and
read such a family WITHHELD; the first skeptic's item 2). WHAT IS READ
TODAY, the gate of this landing as ruled: the census line first and
always; a family, a row family and a trend cell judged only where the
census holds and the file's own counts of the object hold no count of 1 to
`f - 1` (the HIPAA floor), a family and a row family also where their
non-derived members' `L0` totals hold; the row census where the census
holds; each position list always; each line its verdict alone, no
measured number (the first skeptic measured no exposure on 22 switched
descriptions of 20,000 to 500,000 rows). WHAT IS OWED, owner lane GRb's
next step: the family's certificate and SWING read on the file's own
counts in that floor's place, and the members' `L0` totals read by the row
census and trend lines.

AMENDED Tuesday 2026-11-10 (lane GRb's repair 2, plan P4-D465; LANE GRb
RULINGS 5 (5) and (6), on its outside review): A ROW FAMILY READS ITS
CHILD'S TOTALS, AND A POSITION LIST READS THE CELLS AS ITS DESCRIPTION
READ THEM. A row family is judged only where its child's own `L0` totals,
counted in rows over the file's tabled rows, are the published ones, as the
paragraph above reads every non-derived member; the repair-1 head read the
parents' alone, so a twin reading moved to another `L0` band inside its
family's band left the row family HELD (Codex's item 7); it now reads "not
judged". A position-like column's list was read by the producer on the
column's cells as the description read them (the age top-code and its
pooled top category, the year cut, dates in disguise held, a column counted
absent), and its emptied block keeps the marks that reading reads (contract
4.6c.12's departure of 2026-11-10); the list is checked on the file's cells
read through the same marks (`chain.described_cells`), so a source whose
first visit's age is 92 checks clean against its own list `90, 80, ...`,
where the repair-1 head read it MISSED (Codex's item 6). A published edge,
grid step or low end written as `p/q` (no finite decimal) is read as that
fraction; the repair-1 head read it as nothing, so on `ST2` written at full
binary64 precision (19,914 rows) every own mean read below its edge and
every grid code 0. Still owed, as
above: the certificate or SWING read and the members' `L0` totals on the
row census and trend lines, owner lane GRb's next step.

AMENDED Monday 2026-11-16 (batch 4u's merge of lane GRb, plan P4-D465):
THE BLOCKS COUNTED IN PATIENTS ARE CHECKED ON THE FILE'S PATIENTS. Where
`grain` stands, the loader reads the person column's block and each
patient-fixed column's block as the patient table's (contract 4.6c.3
(b): one row a patient), so V2's column checks of those blocks read the
file's patient table: each patient's first tabled row, the patients read
as this section reads them, every column at its place, re-described by
V2's two descriptions; every other block is checked on the file's rows
as before. Read on the file's rows, the shipped command's twin of a table
of several rows a person missed the person column's presence, forms and
repetition and each patient-fixed column's counts: measured on the zoo's
25 exports at 20,000 rows with the shipped command's patient layer set
on, the 14 that publish `grain` missed 5 to 17 checks each, and 15
checks on five of them once these blocks are read on the patients.

AMENDED Wednesday 2026-11-18 (batch 4u's outside review, item 3; plan
P4-D465): EACH PATIENT'S FIRST POSITION. The patient table those blocks
are checked on takes each patient's first position, not the first row
the file stores: the patient's rows in the published position column's
order, ties and absent readings by row order, that column read with its
published block where the block reads a value of the file, and else with
the file's own description of it, as the producer read it before the
description held it. On the review's table (20,000 rows, 2,000 patients
stored newest first, one patient's newest visit written with the other
value of a patient-fixed column) the real table checked against its own
description read four checks of that column missed, and reads none.

**V12.8 What is checked elsewhere, and why.** Whether a patient-fixed
column is constant within each patient, and whether each dealt date
runs in visit order, are properties of a twin, met by construction
(the generation method's G16.13 and G16.14) and checked by the oracle
and by the KPI harness (`K-BC-06`'s clauses "fixed columns constant in
100 per cent of twin patients" and "visit dates in order"). On a REAL
file either verdict would be a count: the contract's class lets up to
`T` patients hold two values or a decrease, so a MISSED there would say
that 1 to `T` patients do, a count the description never publishes.
The validator prints neither.

**V12.9 The patient layer's mutants (`K-S6-04`, beside V12.4's six), not
vacuous, and its cost.** Each is a twin damaged one way:
7. one patient's rows split between two new person values: the census
   line MISSED;
8. one repeated column's cells exchanged between rows of two patients
   in DIFFERENT parent cells and different bands of a row family: that
   row family MISSED;
9. the readings of a FINE column carrying a trend reversed in position
   within every patient of a cell: that cell's `Q_P` MISSED (its `S_P`
   negated);
10. a position-like column shifted by one position in every patient:
    its list MISSED;
11. a dealt date column's readings moved between patients of different
    first-date bands: the first-date family MISSED;
12. a patient-fixed column's values exchanged, on every row, between 11
    patients of one cell of a family's other member holding one of its
    levels and 11 patients of another cell holding another (the
    column's `L0` totals in patients unchanged, so the line is judged):
    that family of the patient chain MISSED (the page's verify, item
    7);
13. a patient-fixed column's values exchanged, on every row, between a
    patient of the census's top band and a patient of one row holding a
    level of another band (its `L0` totals in patients and the census
    unchanged): the column's row census MISSED, its rows moving by the
    top-band patient's `r` less one (the page's verify, item 7).
Each EXACT-OBSERVABLE line of V12.7 has its red case among them
(mutant 7 the census, 12 a family of the patient chain, 8 a row family,
11 a derived column, 9 a trend, 10 a position list, 13 a row census),
and a green case beside it: the same twin undamaged, every line HELD. The
lines count by band codes and patient keys, as V12.6 counts; the
derived columns add one pass over the rows. Lane CHv measures them with
V12.6's under `K-S6-15`.

**V12.11 The counting process's lines (lane GRb2-b, plan P4-D491 part
b; contract 4.6c.14; NOT IN FORCE).** *Added Wednesday 2026-11-11.*
Where `grain.intervals` stands, V12.7's lines gain, read on the file's
patients as V12.7 reads them (`chain_validation.patient_lines` calling
`patient_intervals.lines`), verdicts alone, no measured number:
`intervals A to B` HELD where every file patient keeps the interval rule
(its rows sorted by `A`: `A` below `B`, the first `A` at 0, each next
`A` the previous `B`), else MISSED; `switches W` HELD where every
patient keeps the switch rule with the published spellings, else MISSED;
`end events Z` HELD where every patient's rows but its last hold the
none spelling, else MISSED; and, where the interval rule holds on the
file, one `hazard` line a margin (the bands of time, the switch's two
states, each published column, and each column's switches in each band
where it publishes them (repair 1): the file patients whose switch
column reaches its second spelling, in each band). CORRECTED (repair 2,
Codex's item 3: the line compared the counts of ends alone, so a file
whose groups' person-time was exchanged, 220 against 2,200 for 2,200
against 220, read HELD on every line): a margin's line is HELD where
every count of ends lies within three times the published count's square
root, and one, of it, AND every cell's RATE holds on the file's own
person-time there: the expected ends are the published ends times the
file's person-time over the published person-time, and the file's ends
lie within three times the expected ends' square root, and one, of them,
or within a quarter of them (the main effects the writer fits leave a
cell's rate up to about a fifth off where the real hazard holds a joint
effect: 18 per cent in one band of the entry date on the invented
registry at 20,000 rows), each widened by the published person-time's
rounding (half a unit of its third figure, as a share of it); a moved
rate is MISSED and its cell named (the end value and the band, no
number). WHAT THE QUARTER HIDES (LANE GRb2 RULINGS 12 (1) and 15 (4);
verify 2's measure on 24 generated tables of 1,000 to 9,000 patients,
one real move at a time, by scaling the follow-up of one band's patients
or the time after the switch): on 96 bands of 247 to 2,416 ends, a
band's rate raised by 10, 15 and 20 per cent read HELD on 96 of 96, by
25 per cent on 91, by 30 per cent on 2, by 50 and 100 per cent on 0;
lowered by 10 to 30 per cent (a fall of 9 to 23 per cent) HELD on 96 of
96, by a fall of 33 per cent on 0; the state after the switch, raised
by the same steps, HELD on 24, 24, 24, 22, 0, 0 and 0 of 24, lowered on
24, 24, 24, 24, 24, 0 and 0. So at the floor's sizes a rise of a cell's
rate up to a fifth and a fall up to 23 per cent read HELD; the quarter
is not widened. THE SWITCH TIME'S BANDS (repair 2, Codex's item 4): one
`switches` line `the switch time's bands of W`, HELD where each band's
patients, the patients who never switch and, where `origin` stands, the
patients treated from the origin of one row and of more lie within that
square-root bound of the published counts, and the top band's mean
switch time within three spreads over the root of its patients, and one
unit of the grid, of the published mean (the spread read as the top mean
less the band's lower edge over the root of three, a uniform band's);
MISSED otherwise, the moved count named. Every line is WITHHELD with
V12.3's words where the file's own counts of its object hold one of 1 to
`f - 1`, and prints no measured number. The lines read each file
patient's rows once, the start readings normalised once for every
patient (repair 2, Codex's item 5: they were rebuilt for each patient, so
1,000, 2,000 and 4,000 rows made 500,000, 2,000,000 and 8,000,000 visits);
plan P4-D491 states the measured seconds. A file the process wrote
breaks no rule by construction (method G16.19); its margins differ from
the published by the draw. The gate file `tests/test_patient_intervals.py`
holds a green case (the twin, every line HELD), a red case for each
rule's line (one row damaged, the line MISSED), Codex's two
reproductions (the exchanged person-time, the census [110, 110] read as
[220, 0]) and a generated case of each.

## V13. Between columns: the moments read on the file (stage 6, plan P4-D413; specified, NOT BUILT)

**AMENDED Monday 2026-11-02 (the owner's rule B, plan P4-D455; contract
4.6d.0).** The moments' lines read rule B's object: each published
moment is recomputed on the file, coded by the published rungs and bands
as the description reads them, by the function of
`tools/reference/moment_rule_b.py` that states it, and the line reads
held or missed against the published value at its rounding (each value
in the unit of its own count; a correlation on its grid of Fisher's z;
a `within` entry naming `level: 2` on the `L2` bands; repair 1 of
Tuesday 2026-11-03; a pair's own two spreads over the rows holding both
where its entry holds them, repair 2); no measured
number is printed. Built with the polish, by lane MPg; the regions,
sums and witness this section names below are the strict-proof design's
record, which rule B no longer publishes.

**AMENDED Tuesday 2026-11-03 (lane MPg, plan P4-D456): what a moment's
line reads on a polished twin.** The polish (generation method G16.3)
moves the twin towards each published moment inside the bands the
families read; a twin of `n` rows holds a moment only to within its own
sampling error, never to the published value's last rounded unit. So a
moment's line reads HELD where the file's value lies within half a unit
of the published rounding plus TWICE its standard error at the file's
count, each standard error read from PUBLISHED values (a correlation
`max(1 - r**2, 1/20) / sqrt(n)`, V13.2's `T`; a mean `s / sqrt(n)`; a
spread `s / sqrt(2 (n - 1))`; a share `sqrt(p (1 - p) / n)`; `n` the
file's count of the moment's rows), and MISSED otherwise; the line
prints its verdict beside the published value and no measured number
(V13.3), so it says nothing a published fact does not. Lane MPg measures
exactly this test, privately, as `K-S6-12` (plan P4-D456: every
published moment of the battery's tables on the shipped twin, with the
family tables, the `L0` totals and every column's cells and blanks held
exactly beside it). THE LINES ARE NOT PRINTED YET: the validator's
report keeps V12's lines, which read every family table and `L0` total
HELD on each polished twin measured (tests/test_moment_polish.py); the
printed moment lines are the validator's next lane's, which the
orchestrator names.

**AMENDED Wednesday 2026-11-04 (lane MPg's repair 1, its statistics
review's item 1): twice ROOT TWO standard errors.** A file and the
published value are two samples of the same population, so their
difference carries root two standard errors, not one: a moment's line
reads HELD where the file's value lies within half a unit of the
published rounding (the unit its own count sets; a correlation's half
step of Fisher's z read on r, `(1 - r**2) / (2 u)` for a grid of `1 / u`)
plus `2 sqrt(2)` times its standard error at the file's count, the
standard errors as above. At two standard errors alone a fresh sample of
the population held about 0.82 of the battery's moments, so the paragraph
above's yardstick asked of the twin what no new sample holds. `K-S6-12`
reads the shipped twin at three seeds beside three fresh samples of each
table's population in the same run, kind by kind, its target that the
twin hold at least the fresh samples' share in every kind (plan
P4-D456).

**AMENDED Wednesday 2026-11-04 (lane MPg's repair 2, Codex's item 6,
LANE MPg RULINGS 9 (6)): THE TOLERANCE AS IT IS.** The line's allowance
is half a unit of the published rounding plus `2 sqrt(2) T`, where for a
correlation `T = max(1 - r**2, 0.05) / sqrt(n)` (V13.2's `T`), not two
root two ordinary standard errors: near `|r| = 1` the floor of 0.05
governs. At `n = 20,000` and `r = 0.999` the allowance is about
`0.0010001` (half a step of the ten-thousandths grid of z read on r,
`1.0e-7`, plus `2 sqrt(2) T = 0.0010000`), against `0.00003998` for two
root two ordinary standard errors `(1 - r**2) / sqrt(n)`: a twin pair of
0.9985 counts inside while a regression on the two members reads their
coefficient far from the real one. MEASURED (plan P4-D456): with the
aims held under 0.999 the twin's 0.999 pair stood at 0.9985 to 0.9987
and the coefficient between the two lay 3.05 to 3.98 standard errors
from the real one on the opposed setting; with each pair's aim bounded
half way from its goal to 1 (repair 2) the pair stands at 0.99895 to
0.99901 and every coefficient of the four predictor correlations (0.9,
0.95, 0.99, 0.999; two settings, three twin seeds) lies within 0.69 of
its standard error. The floor stays (permitted); a reader judging a
nearly collinear pair reads the regression, not this line.

**No validator in this repository runs anything in this section.** It
adds the moments' lines that V12's opening paragraph leaves to lane
MPOL, against the numbers `docs/spec/profile-contract-v6.md` section
4.6d publishes and the polish `docs/spec/generation-method-v1.md` G17
makes. It extends V12 and edits none of its clauses; V12.1's rule holds
here too: the validator re-uses the published codes, regions and cells,
and never chooses, draws or reads the installation's key.

**V13.1 The measurement.** On the file, re-described as V2 says, each
column of `moments.codes` is coded by its PUBLISHED rungs (contract
4.6d.1), each published sum of `regions` is recounted over the file's
rows of its published cell, in whole numbers, and each correlation's
nine sums over the file's rows holding both readings.

**V13.2 The lines, every one REPORT-ONLY, never a verdict.**

| object | line | kind |
|---|---|---|
| a published sum | HELD where the file's sum equals the published one, else MISSED, beside the published value; no measured sum and no distance (V13.3) | REPORT-ONLY: HELD or MISSED, never deciding the report's verdict |
| a published correlation | its nine sums, each HELD or MISSED as a published sum's line is, beside the published `r` computed from them to four decimals; no measured `r` | REPORT-ONLY |
| `withheld`, a pair's `pinned` | printed as the description publishes them; the loader has checked them (contract S37) | named, never a check |
| the description itself | invariants S34 to S38 | the loader refuses, naming the region, column or pair |

**The private report** (ruling R7 (2); contract 4.6b.8) carries what the
shared lines may not, each test decided in exact fractions: each sum
measured on the file, and its distance in standard errors `sqrt(m v)`,
`m` and `v` as generation method G17.2 defines them but read on the
file (`v` the file's own variance of the summed term, never read as 1 as
a weight's may be), marked inside exactly when `(S_file - S_pub)**2 <= m
v`; and each
correlation's measured `r` beside the published one, marked inside
exactly when `|X - Y| <= T`, `X` and `Y` the file's and the published
`r` and `T = max(1 - Y**2, 1/20) / sqrt(n)`. `X**2`, `Y**2`, `X Y`'s
square and every sign are exact fractions of the nine sums, and `T**2`
is exact, so the test is decided as `X**2 + Y**2 - T**2 <= 2 X Y`: true
where the left side is at most 0 and `X Y` at least 0, false where the
left side is above 0 and `X Y` below 0, and otherwise read by comparing
the two sides' squares with the signs they carry (skeptic 1 of
2026-10-20, item 10: the first build left these tests unstated).

**Undefined measures** (Codex's round of 2026-10-20, item 5). A file
may keep both columns' readings and every `L0` total and still hold no
row with both readings (its reading masks disjoint: two FINE columns of
200 readings among 400 rows, published with 100 rows holding both), or
hold one code only on one side of the pairs: its count `n` or one of its
`n S_20 - S_10**2` and `n S_02 - S_01**2` is then 0, and its `r` is
UNDEFINED. The private report then prints the word `undefined` for the
file's `r`, marks the pair outside, and computes no `T` (whose `n` is
the file's count); the published `r` is always defined, since test (i)
of contract 4.6d.3 needs both published variances above 0. A sum's
distance is likewise UNDEFINED where `m v` is 0: the line prints
`undefined` where `S_file` differs from `S_pub` and 0 where they are
equal, and the inside test `(S_file - S_pub)**2 <= m v` still decides it
exactly (inside only where they are equal). The shared lines are
unchanged: they print HELD or MISSED on each published sum and the
published `r`, which never needs the file's.

**V13.3 What a report may print** follows V12.3 and V5.3 unchanged: no
measured sum, product, correlation or distance stands on any line of
this section, and each line prints its verdict, HELD or MISSED against
the PUBLISHED sum, beside what the description publishes, so its
printed form is the same whatever the size of what it withholds. A
verdict stands only where V12.3 lets a family's stand: every `L0` total
line of the region's columns reads HELD, so the file's bands are the
published ones, and the region's PUBLISHED option is ELIGIBLE on the
file's own description (V2.1 builds it) with the PUBLISHED numbers:
test (i) of contract 4.6d.3 on the published sums, and the witness of
contract 4.6d.4 on the file's own tables and own facts with the
published sums, never with the file's own. Where a total line reads
MISSED the line says V12.3's fixed words; where the option is not
eligible, V5.3's fixed sentence stands in the verdict's place and the
census counts the line withheld. Whether a line is withheld is then a
function of the description, of lines already printed and of the
file's own tables and own facts, never of a sum the line withholds, and
a MISSED excludes one value of the sum from what the file's other facts
allow, as V12.3's MISSED excludes one table. The first build withheld a
line where the option was not eligible with the FILE's own sums: on a
cell of 22 rows over codes 0 to `k`, that happened exactly when the
file's code sum lay in 1 to 10 or in `22 k - 10` to `22 k - 1`, so a
withheld line told that 1 to 10 of the cell's rows lay off one end code,
the two-sided form V12.3 counts as a leak, and it printed measured sums
and distances besides (skeptic 1 of 2026-10-20, item 2). The file may
be the real table: its sums are then the published ones, and every line
reads HELD.

**V13.4 Not vacuous.** The suite holds: a twin whose polish was skipped,
whose lines print MISSED; a file whose own tables fail the witness with
the published sums, whose lines print V5.3's sentence; the 22-row cell
above beside a published sum the file misses, whose line prints the
same words whatever the file's own sum; two duplicate fine columns,
whose correlation test (i) refuses, so the description publishes none
and no line stands; a file meeting every published sum, whose lines print HELD;
the private report's inside and outside at the exact boundary
`(S_file - S_pub)**2 = m v`; a file whose two columns share no row
holding both readings, whose `r` prints `undefined` and outside, with
no division; and a sum of a constant cell (`m v` = 0) missed by 1,
whose distance prints `undefined` and outside.

**V13.5 What it costs.** Each sum is read from the codes in one pass over
the file's rows, one byte a row and column; the witness on the file's
own description is the profile's (contract 4.6d.4) and is priced with
it. Lane CHv measures the whole check under `K-S6-15`.

## V14. Dates and times read at their published grain (lane PS, plan P4-D417)

**V14.1 The grain is read, never chosen.** A column whose block carries
`time_grain` at a rung (contract NF128, TG1) was described from its
cells written as the starts of their buckets, the tails pooled into the
record's last span. The validator measures such a column AT THAT RUNG:
right after the checked file is read, each of the column's present cells
that reads under the record's reading is written, in its own form, as
the start of its bucket at the record's rung, a cell before the first
bucket of the record's last span as that bucket and one after its last
as that one (`grains.coarse_cells`, the profiler's own function), and
every check of the column -- the redescription of V2 and the checks of
V3 that count the file's own cells, the tails, the censuses and the
dates that stand out -- reads those cells. A cell that does not read is
measured as written, and so is a cell the description reads as no
value -- a spelling its block publishes among `missing_by_source`, a
blank, a word of the vocabulary or one declared with `--missing-value`
--, even where it reads as a date (repair round 2 of lane PS, Codex's
item 3: thirty patients' declared `2020-06-15`, and `1900-01-01`, were
pooled into present cells), and so is every spelling the column's own
reading of its cells as written takes as no value (repair round 3, the
second verify's item 1: three patients' undeclared `1900-01-01`, nine
rows, too few for the block to name, were pooled into the first bucket
and the real table missed its presence, its tails and `n_not_numeric`
at exit 3). To read them, the redescription of V2 is handed the cells
as written and writes them at the grain itself, keeping as written the
spellings its own reading takes as no value (`profile.build_document`'s
``absent_read``), and the description over the split (V2.4) and the
checks of V3 then read the cells written so by those spellings too.
Nothing is decided: the rung and the ends are the
record's, so the validator never counts anybody.

**V14.2 What it buys.** The real table checked against the description
made from it meets every obligation of a pooled column, as it meets
every other; a twin, whose cells were drawn inside the buckets its
built cells named (method G7.13), is measured on those buckets, so it
meets the description exactly where the twin as built met it. A column
held with the rung `held` (contract NF129) is a record number like every
held column and is measured as one: its filled cells keep its layouts,
its widths and its census of repetition.

**V14.3 A table read in groups of columns (lane SV, plan P4-D476).** A
delimited file whose bytes, ten times over, pass one group of columns
(`reading.GROUP_BYTES`, so a file past 25.6 MiB at the shipped budget)
is read in groups of columns (lane SR); a smaller file, and every
workbook, is read whole (`validation._read_whole`). A table read in
groups is measured at the grain as a table read whole is: each grained
column's cells are written at the record's rung as `reading.column_values`
hands the column over (`validation.column_as_checked`, by
`_at_their_grains` itself over that column with the description it is
handed: each bucket's start at the offset a published `offset_rule`
puts in force there, lane DST, plan P4-D474, and a column of clock
times read as figures on the answer `clock-figures`, lane TR, plan
P4-D473, at its rung as any other; joined at batch 4s's merge of lane
SV), so the description over the split (V2.4) and every check of V3
that counts the file's own cells read the cells V14.1 names. This
replaces the earlier limit, under which
such a table was measured at the grain through the redescription alone
and its own cells were counted as written.

## V15. A column read under the Safe Harbor top-code (lane SH, plan P4-D427)

**V15.1 The top-code is read, never chosen.** A column whose block carries
`top_coded` (contract TC1) was described with every value from 90 to 125
read as 90 while its Safe Harbor question was open. The validator reads
the checked file's column the same way -- every cell that reads as a
number from 90 to 125, a unit word after it or not, is read as 90 in the
cell's own form, and a cell blank, spelled as a built-in "no value" or
as one the description declared is kept as written (Codex's review of
lane SH, item 1) -- before both redescriptions and every check that
counts the file's own cells (`profile.build_document`'s
``top_coded_only``, `validation._top_coded_table`); a column whose block
carries no `top_coded` is read as written, whatever its values. A block
held as a record number from top-coded cells carries the key too, so its
layouts and widths are read from the same cells (item 2 of the same
review).
LANE SH3 (plan P4-D454, 2026-11-02): where the block's `top_coded` names
the mark of another unit (contract TC1), the checked file's cells are read
in that unit, every value at or past the mark read as the mark, and a
top category fewer rows than the floor hold pooled with the value below
it on a file of the table floor's rows or more, as the description was
made. LANE SH3'S REPAIR 1 (2026-11-03; Codex's item 4, the orchestrator's
LANE SH3 RULINGS 1 (2)): the validator follows the rule the description
RECORDS and never a newer one. A block carrying `top_category_pooled`
(contract TC1) has its top category pooled at that floor -- 0 none --
counted in rows and in the people of each column `top_category_people`
names; a top-coded block carrying neither was written before the repair,
and its column is read as it was then (`taxonomy.top_coded_cells_before_sh3`:
years alone, lane SH2's letter factors, a unit word read as years, no
age's affix, no decimal cut, nothing pooled), so a description written by
the base validates as it did there.
LANE HB2 (plan P4-D477, 2026-11-10): a block carrying `top_coded_words`
(contract TC1) has its column's cells read with the age words around each
number (`Age 95` is 95 and read as `Age 90`; `taxonomy.AGE_VOCABULARY`, its
spaces and dashes read as lane HB2's repair 1 reads them),
and a block carrying `top_coded_ends` has every whole age below its first
value read as it and above its second read as it, in the cell's own form,
after the top category's pooling (`taxonomy.cells_within_the_ends`); a
top-coded block carrying neither key is read without the words and with
no ends pooled, as it was made (``top_words_only`` and ``top_ends_only``
beside ``top_coded_only``). Since lane HB2's repair 2 (Codex's item 5) a
block carrying either key beside no `top_category_pooled` is read with
them, no category pooled, as its generator reads it, never by the reading
of a description written before lane SH3's repair; and the two values of
`top_coded_ends` are of the unit of `top_coded`, each cell compared in it
and written in its own (`taxonomy.age_in_the_columns_unit`).
PLAN P4-D779 (2026-12-28): a block carrying `top_coded_common` beside them
(contract TC1) has every whole age strictly between the two ends that is
none of that list read as the nearest that is, of two as near the lower for
an even age and the higher for an odd one, in the cell's own form, in the same step
(`taxonomy.cells_within_the_ends`); a block without the key is read with
every age between its ends as it is written.
LANE CZ-E'S REPAIR 2 (2026-11-11; Codex's item 3 of the lane's review, the
orchestrator's LANE CZ-E RULINGS 6 (3)): a column's bands of ages past 89
are read as one band only where its block records that reading
(`top_coded_bands`, contract TC1); a top-coded block without it was
written before the band reading, or wrote no band so, and its bands are
read as written (`taxonomy.top_coded_cells` with `bands` false), so the
base's description of a column of ages declared a code, `95-99` published
beside its 90 at 20,000 rows, validates as it did there (0 obligations
missed; reading its band as one band missed 7).
BATCH 4s'S FIX ROUND (2026-11-12; the outside review of the merged line,
item 6): a block recording `top_coded_bands` beside no
`top_category_pooled` is read with its bands by
`validation._top_coded_table`, as its generator, the forced description
(`profile.build_document`) and the chain's reader
(`chain.described_cells`) read it: on a 20,000-row description of 4,000
rows each of `0-17`, `18-44`, `45-89`, `90-94` and `95+` with that field
removed, the validator's top-code kept `90-94` and `95+` on 4,000 rows
each on `ce75ec54` and the real table missed 10 obligations of its own
description; on the fix head `85eb6754` it writes `90+` on 8,000 rows and
the real table misses none.
THE OWNER'S RULINGS OF 2026-12-11 (contract TC1's amendment of that date):
a column whose bands of ages hold only one band of 90 years or more, and
no cell with a figure that is no band, is read with every band as written
(`taxonomy.top_coded_cells`, `taxonomy.age_groups_kept`), as its
description was made; such a band fewer rows than the description's
pooling floor hold is read as the one band past 89
(`taxonomy.top_category_pooled`), as its description pooled it. On the
invented 20,000-row tables of `tests/test_age_label_as_written.py`, the
twin of `[90-100)` beside `[80-90)` validates with no miss.

**V15.2 What it buys.** The real table checked against the description it
made meets every obligation of the block, as its twin does (measured on
K-S3-64's age shapes at 600 and 20,000 rows: exit 0 both, and a held
block's real table missing only the census of repetition every held
block's real table misses, plan P4-D401). That no twin cell stands above
90 is the generator's promise (method G7.14) and the gate's check, not
the validator's: a file holding 103 is read as holding 90 there, so the
real table is not refused for its own ages.

**V15.3 A table read in groups of columns (lane SV, plan P4-D476).** A
table read in groups of columns (V14.3) is read under the top-code as a
table read whole is: each top-coded column's cells are read so -- with
the age words, the ends and the bands its block records (V15.1:
`top_coded_words` and `top_coded_ends`, lane HB2, plan P4-D477;
`top_coded_bands`, lane CZ-E, plan P4-D472; joined at batch 4s's merge
of lane SV) -- as `reading.column_values` hands the column over
(`validation.column_as_checked`, by `_top_coded_table` itself over that
column and, for a top category pooled in people, the subject columns it
is counted in, read with it in one reading of the file), and so is each
column of years of V15.4 (`_year_top_coded_table`), before both
redescriptions and every check that counts the file's own cells. This
replaces the earlier limit, under which such a table was read under the
top-code through the redescription alone and its own cells were counted
as written.

**V15.4 The Safe Harbor years (lane SH2, plan P4-D434).** A column whose
block carries `top_coded_year` (contract TC2) is read the same way: every
cell of the checked file that reads as a four-figure whole year from 1850
to the block's year, alone or beside a word or a mark (`born 1930`), is
read as that year in the cell's own form, a cell
read as no value kept as written, before both redescriptions and every
check that counts the file's own cells (`profile.build_document`'s
``year_top_coded_only``, `validation._year_top_coded_table`); the year is
the block's, never the clock's, so a file checked in a later year is
read as it was described. Measured on K-S3-64's top-coded year shape at
600 and 20,000 rows: the twin and the real table both at exit 0.

*Restated by lane HB3-a (plan P4-D482, 2026-11-11):* a column whose block records
`top_coded_words` is read with an age's phrase too (contract TC1's amendment:
the first number after an age word within its clause, a dash after the word a
mark, a capital M apart from an age a gender, a smaller unit's part written
`0` at the top code), by the same reader its profiler and its generator use.
*Restated by lane HB3-a's repair 1 (plan P4-D482, 2026-11-12):* every age of
the phrase is read and the cell is read by its largest in years, every other
one of 90 years or more written as its unit's mark; a number with an age's
unit after it, or a gender after a mark, is an age wherever it stands; a lone
`m` after an age is a gender where the checked column writes both gender
letters, or a gender word, after its ages; and the cell's edges are cut at
every space of the one definition, and every character that prints nothing is
set aside on a second reading (contract TC1's amendment).
*Restated by lane HB3-a's repair 2 (plan P4-D482, 2026-11-13):* a line break is
a space to an age's clause, only a semicolon with a letter after it ending one,
and the gender words `girl` and `boy` count toward the checked column's gender
rule as every other gender word does (contract TC1's amendment).

## V16. Held-back codes written in pattern (lane CODES-1, plan P4-D439)

**V16.1 Rule A1, read alike.** A label column whose block carries
`shape_forms_absorbed` (contract C6-31g) is recounted as its producer
counted it: the checked file's cells wearing a form the census names
nowhere, neither as written nor as its lower-case key, whose room holds
the column's published different values and the floor and which fewer
cells than the census line wear in this file -- the forms the floor
would pool here (`taxonomy.floor_pooled_forms`) -- are counted in the
named form, before the floor's cut, and every count is checked as
exactly as before (`validation._form_recount`). A block without the key
is recounted as written.

**V16.2 Rule A2's census, held.** For each form a label column's
`shape_form_places` names (contract C6-31h), one entry
`places.published.<form>`: over the file's cells counted under that form,
as the level entries speak of them, whose label no published level names,
every listed character is held at its place by at least the census line
(`small_cell_floor`, and never under two), HELD, or some is not, MISSED,
with how many fall short and no count under the line printed
(`validation._place_checks`). The real table meets it by construction; a
twin meets it where its stand-ins put each listed character on the line
(method G8.3, rule A2). What a place does not list is a bound on the
table and not on a twin (P4-D439's reading of the stand-ins page's ZS.11
item 6), and the count is in cells, not in people: beside a subject
column the producer's people count is the stricter one, and a file
carries no subject the validator could count its characters in.

**V16.3 The pooled mean's window on a grain.** Where every published
number of a label column is a whole number of figures alone and their
grain, held to the room rule, is ten or more
(`parsing.whole_number_grain` over the published labels and
`suppressed_levels`), G12.12's window on `suppressed_numbers.mean` is
drawn on that grid -- twice the grain either side -- as the generator
placed the pool on it (`taxonomy.pooled_window`); a real file meets it,
its own mean being the published one.

## V17. Pools counted in people and columns counted absent (lane PL, plan P4-D453)

**V17.1 A pool counted in people.** A label column whose block carries
`pool_in_people` (contract B4e) is read by its published levels: every other
label of a checked file is held back whatever its rows, one spelling each, and
its census speaks of the published levels' cells alone, so a twin's stand-ins and
the real table's levels few people hold both count in the pool, and each published
level is held to its count as ever. The checked file's people are not counted: a
twin's are not the real table's. The real file and the twin meet the same block,
and a file that loses a published level misses it.

**V17.2 A column counted absent.** A column whose block carries
`present_count_withheld` (contract NF133) is read with every present cell blank,
the real file as the twin, so the real table meets the description that does not
publish its count, and a twin's word cells (`withheld_words_from`, method G8.3d)
are read as the real file's are. What that reading decides is no observation of
the checked file (lane PL's repair 2, the orchestrator's LANE PL RULINGS 4 (3)):
the column's presence, content and type checks are WITHHELD, nothing shown on
either side, their citation saying they are not available and why (rule key
`count-not-published`); its place and name, and the document's bytes, are
checked as ever. No such check is counted HELD, and the report never says the
file was found to hold no present cell.

## V19. Values typed by a key (lane KV, plan P4-D487)

A value column whose block carries `by_key` (contract 6.3k) is read with every
row that holds a key written blank, so its own block is judged on the rows that
hold no key as any column is; and each key block is RECOUNTED on the checked
file: the rows whose key, trimmed and case-folded, is the block's label, and the
value column's present cells among them (a cell present where it is not blank
and is no spelling the block counts absent), against the block's rows and
`n_present` (`label.by_key`, subcheck `by_key.<label>`, the published label),
and the rows of every rare key together against the pooled block's
(`by_key.pool`, naming no key). HELD where both counts are met, MISSED otherwise,
the counts printed: each is the block's own published fact. A BLOCK COUNTED
ABSENT (`present_count_withheld`: its present cells fewer people's than the
floor) is recounted on its rows alone, its present cells not observed on either
file, as V17.2 reads a column counted absent: it publishes no count of them, the
twin writes its made-up word in the floor's number of its cells (method G8.3d)
and the real table its own values (lane KV's repair 2, the orchestrator's LANE
KV RULINGS 6 (2): validate missed on the product's own twin). A keyed key column
whose description names its pool is read with the rare keys of the checked file
as its held-back spellings, and V18 judges the names. A block's other facts are
the column writer's and are not judged here (lane KV-b's per-key lines).

**Amended by batch 4t's fix round (plan P4-D487; the outside review of
the merged line, items 3, 5 and 6).** (1) The recount writes every count
it measures on the checked file through that file's floor (V5.4-A2), in
rows and in the people behind them, in both its branches. (2) A table
read in groups carries the keyed rows' mask as one more rewrite of its
columns, so the grouped route reads each keyed value column blank on its
keyed rows as the whole route does, and the recount reads the cells as
written: on the review's table read in groups (a group's budget one
byte) the value column read 24,000 present and missed five checks where
the whole route read it held; both routes now give the same checks. (3)
The recount reads a cell absent where it is blank, a spelling the block
publishes, or a spelling the producer's own reading calls no value under
the description's settings, whether or not the floor let the block
publish that spelling, in the pooled branch too: three `NA` cells of
three people in 4,000 pulse cells were recounted present (4,000) and
missed; they are read absent (3,997) and held.

## V18. A named pool (lane CODES-2, plan P4-D471)

A label column whose block carries `held_back_names` (contract 6.3, B4f to B4h)
is read with its pool named: the checked file's held-back spellings are its own
names, and its census speaks of the published levels' cells alone, as the
producer counted. The pool is judged as ruling 2 states it, its count of labels
and its rows exactly (`label.suppressed_levels`, `label.suppressed_rows`), and
`label.held_back_names` (subcheck `suppressed.names`) holds the checked file's
held-back spellings to the published names: HELD where they are the same set,
MISSED where one is missing or another stands among them, the file's own
spellings never printed. Every other column is read and checked as before.

**Amended by lane FIXG1 (plan P4-D602).** A twin writes a made-up stand-in
for each published name, never the name (the tool's rule that a value fewer
than the floor's people hold is never written in the twin;
`generation._names_stood_in`), so the check is HELD where the file's
held-back spellings are the published names (the real table) or where none
of them is a published name, folded (a twin, whose own stand-ins may stand
in its pool), and MISSED where some published names stand among them and
not the others. The count of labels and the rows are judged as before.

## V20. A column banded in people (lane MULTIROW-1, contract NF141)

A column whose block carries the evidence `evidence_banded_in_people` (contract
NF141) is read with its cells banded by the producer's own rule
(`profile._values_banded_in_people`) in the person columns the description
names (`settings.person_columns`), the checked file's own cells and people,
wherever a value of the file needs a band (`validation.banded_here`, handed to
every re-description as `banded_only`). The real table a description was
written from is banded into the same bands and meets the published block; a
twin, drawn from that block, is read the same way and its own rare values, if
any, are banded in its own people. The bands' edges are never published, so
they are drawn again on each file rather than read: a twin whose values a
band would join differently misses what it misses. A description whose blocks
carry no such evidence validates as before, byte for byte, and the library's
own describe draws no band. A column of joined numbers of this evidence (from
version 0.1.1 on, plan P4-D750) is read the same way, each place on its own.

**Amended at release 40j's landing.** Only a file holding more different
values in such a column than the block publishes (`n_distinct`, the
block's spellings of nothing set aside) is banded. Banding joins two
values or more into each band it draws, so the table a description was
written from always holds more of them; a file holding no more -- a twin
written from the description's own cells -- is read as it is written.
Banded again in its own people, such a twin had a band value that two of
its rows put on one person held by ten, joined to its neighbour, and the
twin missed its own description's count of different values and its
listed extremes.
