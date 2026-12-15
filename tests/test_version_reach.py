"""Every call in this tree has to exist on the OLDEST Python the matrix runs.

THE REPRODUCTION. One helper in `tests/test_p4d188_sheet_names_in_the_report.py`
read a report with `Path.read_text(encoding="utf-8", newline="")`. That
keyword reached `Path.read_text` in PYTHON 3.13; this project's floor is
3.10. On 3.10, 3.11 and 3.12 the call is a `TypeError: Path.read_text()
got an unexpected keyword argument 'newline'` raised before the test
proves anything, so six cells of the governed matrix went red on a line
that reads perfectly well on the machine it was written on.

WHY NOTHING ELSE WAS GOING TO CATCH IT. Neither tool that reads this
tree is looking at the floor. `[tool.ruff.lint]` selects `E4`, `E7`,
`E9` and `F` -- pycodestyle's error subset plus pyflakes -- and none of
those rules knows what version a keyword arrived in. mypy runs
`strict` over `src` alone, with no `python_version`, so it checks
against whichever interpreter CI happened to start it with, which is
the NEWEST of the matrix rather than the oldest. The suite itself ran
green on the author's 3.13. So the first reader of the floor was a CI
cell, and this file is the reader that comes before it.

This is the version-in-time twin of `tests/test_p3v4f10_windows_reach.py`,
which asks the same question across PLATFORMS: that file reads the
suite for `os` members some platform of the matrix lacks, this one
reads the whole tree -- tests, tools AND the product -- for standard
library spellings some PYTHON of the matrix lacks.

WHAT IT SETTLES AND WHAT IT DOES NOT. It settles that no spelling in
the tables below reaches a cell that cannot run it. It is NOT a proof
that the tree is clean at the floor (3.11 since plan P4-D410): the
tables are what somebody has written down, and an addition nobody has
written down is an addition this cannot see. Most of the standard
library changed between the floor and 3.14. The honest guarantee is narrower and worth stating plainly --
this catches a repeat of the defect it was built for, and the classes
of defect nearest to it, and it grows a row each time a new one is
found. Running the suite on the floor is the only thing that proves
the whole of it, and that is what the `minimums` job is for.

AND IT READS EACH FILE AS ITS OWN SYNTAX TREE, WHICH IS THE OTHER
LIMIT. `ast.parse` is what both readings below are built on, so what
this guard sees is what the interpreter would RUN. A post-floor
spelling written inside a STRING is invisible to it. The tree holds
four such strings today, all of them `Path.walk` (3.12, against a
floor of 3.11) in the sample modules `tests/test_offline_scan.py`
hands to the offline import scanner:
`test_path_walk_on_error_callback_goes_red`,
`test_a_validated_path_still_obeys_the_callback_slot_rule`,
`test_a_conditional_receiver_goes_red` and
`test_a_boolean_receiver_goes_red`. Nothing is broken by that, and
none of them should be rewritten: those strings are SCANNED by
another tool and never executed, and `Path.walk` is the exact
spelling that tool's callback-slot rule exists to catch -- it is the
one `pathlib.Path` method taking a callable.
`test_the_reading_recognizes_the_shapes_it_claims_to` below carries
SEVEN more, for the same reason -- a guard needs a sample of the thing
it reports -- and the lookup tables above it hold twenty-two more,
since every key of `NAMES_ABOVE_THE_FLOOR` and
`MODULES_ABOVE_THE_FLOOR` is itself a post-floor spelling written as a
string. Thirty-three in the tree, of which the four in
`test_offline_scan.py` are the only ones outside this file. (Counted
again on 2026-09-21 by running both readings below over every string
constant of the folders, ONE-LINE STRINGS INCLUDED: an earlier count
here said "one more" because the harness behind it skipped any string
with no newline in it, which is most of this file's samples. Those
counts were taken at the 3.10 floor: since plan P4-D410 raised it to
3.11, the 3.11 rows and the 3.11 samples sit AT the floor and report
nothing, and the samples that must report are 3.12 and 3.14 spellings.)

THE LIMIT THAT WOULD MATTER is a string of source that IS RUN --
handed to `exec`, `eval` or `compile`, or to `runpy` -- because that
spelling reaches the floor's cells while this file says nothing about it.
The tree holds NINETY-FOUR such calls (counted again at batch 4u's
merge of lane RU-a, 2026-11-16: the reliability battery,
`tests/reliability_battery.py`, adds one `runpy.run_path`, K-RU-01, and
lane BT3b's thirty-fourth vectors file one, plan P4-D467, the figure
having stood one short since batch 4u's merge of lane BT3b; counted
again at batch 4t's
merge of lane ID-ROOM4, 2026-11-14: lane ID-ROOM4's thirty-third
vectors file adds one, 2026-11-13, plan P4-D489; counted again at batch 4t's
merge of lane HB3-b part a, 2026-11-13: its gate file,
`tests/test_held_writer_time.py`, adds four, two `exec` and two
`compile`, plan P4-D490; counted again at batch 4t's
merge of lane WIN, 2026-11-13: lane WIN's in-process network guard,
`tools/bundle/guard_run.py`, adds one, 2026-11-11, plan P4-D483, and lane
DST's gate file, `tests/test_offsets_follow_the_date.py`, two, plan
P4-D474, the figure having stood two short since batch 4s's merge of
lane DST; counted again at batch 4p's
merge of lane BT2, 2026-11-05: lane PL's thirty-second vectors file
adds one beside BT2's; lane BT2's thirty-first vectors file adds one,
2026-11-04, the figure having stood two short; lane GG's twenty-ninth vectors file
adds one, 2026-10-28; counted at batch 4h's merge of
lane SG, 2026-10-23, its `tests/generate_memory_cases.py` adding two:
the figure below had stood stale since 2026-10-16; lane H1's padded-swap scale test
adds two, 2026-10-16; lane TI's `python -m synthtwin`
test adds one, 2026-10-15; counted again at the merge of
landing R4 into the integrated tree, 2026-10-12: its twenty-sixth
vectors file adds one; at the merge of landing 3b.2-H, 2026-10-09,
forty-two: its repair round's validation mutant adds two, and at the
landing, 2026-10-06, the sixteenth vectors file's route added one and
its test's mutants four; landing R2a's twenty-fifth vectors file adds
one, and the walk's arithmetic measure of 2026-10-08 two more; at the
review of landing 3b.D0, 2026-10-03, it held thirty-two, the figure
having stood one short since the fifteenth vectors file's route arrived
and that review's mutants adding two). They are listed in
`ROUTES_THAT_RUN_SOURCE` below and
`test_the_routes_that_run_a_string_of_source_are_the_ones_named_here`
holds the tree to that list, so a ninety-fifth cannot arrive unread.
The `runpy` calls run a COMMITTED FILE of `tools/` or of `tests/`,
which the folders below already read, and the `exec` and `compile`
calls are held by what they are handed or by where they run:

- `tests/test_oracle_rule_witnesses.py` builds a module with
  `exec(compile(source, ...))`, where `source` is
  `tools/reference/make_generation_reference_vectors.py` carrying one
  `WITNESS_MUTANTS` or `REFUSALS` edit. Those edits are string
  constants of `tests/`, so what the interpreter runs is not the
  committed file alone; all 31 forms of it -- the oracle and its 30
  edits -- were re-read with both readings below on 2026-09-21 and
  hold no post-floor spelling.
- `tests/test_stage3_tail_rule.py` builds a module the same way, and
  what it runs is `tests/tail_rule.py` carrying ONE edit: the fixed
  sixty-four-bit guard `rounded_root` took its whole-number square root
  at before the governance pass of stage 3's review made it grow with
  the value's own exponent. The edit is a string constant of `tests/`
  and is four lines of whole-number arithmetic -- `shift = 128` -- so
  both forms of that file were re-read with the two readings below: the
  file is one this guard reads, and the edit adds no spelling at all.
- `tests/test_ci_demo_steps.py` runs `exec(compile(block, ...))` on
  the MAKE, CHECK and TWIN blocks of `.github/workflows/ci.yml`, the
  Python the build job hands to the installed wheel. That file is not
  one this guard reads, so the floor is held by where the test runs:
  in every cell of the matrix, the floor's cell among them, so a
  post-floor spelling added to a block fails there. On 2026-09-25 the
  three blocks used `csv`, `json`, `os`, `pathlib`, `sys` and the
  package, and nothing newer than the floor. Since 2026-09-30 it runs
  the decontam job's MESSAGES block the same way, in every cell, on a
  history built by the test; that block uses `os` and `sys` and
  imports `tools/hooks/check_messages.py`, a file this guard reads.
- `tests/stage4_as_built.py` runs `exec(compile(source, ...))` on its
  own two string constants, `LABEL_CONTENT` and `ALLOTTED_OVER`:
  `generation._label_content` as 668f276 shipped it, frozen as text to
  serve as the oracle of stage 4's first tier (the review of landing S1,
  item 5, found the earlier oracle rebuilt from the product's own source
  and so following any change made there); and `generation._allotted_over`
  with the packing walk under it as 493f6f8 shipped them, the oracle of
  plan P4-D389. Those strings are not a file this guard reads as code,
  so both readings below were run over the first on 2026-10-03 and over
  the second on 2026-10-06, and found no post-floor spelling: they are
  the product's own functions of 668f276 and 493f6f8, which this guard
  read when they were the product. `READ_THE_COLUMN`,
  `taxonomy._read_the_column` as 668f276 shipped it, stood beside them
  until plan P4-D390 deleted the level pass it was the oracle of.
- `tests/workbook_stream_cases.py` runs `exec(compile(source, ...))`
  on its own two string constants, `SHEET_PART` and `MEMBERS`:
  `sheetwriting._sheet_part` and `sheetwriting._members` as b075342a
  shipped them, frozen as the oracle of plan P4-D411 (the workbook twin
  written as a stream). The floor holds because they are b075342a's own
  source, which this guard already read at the floor when it was the
  product (skeptic 1 of lane XW, item 1).
- `tests/generate_memory_cases.py` runs `exec(compile(text, ...))` on
  its own three string constants, `TWIN_TEXT`, `ARRANGED` and
  `PLACE_EMPTY_ROWS`: `dialect.twin_text`, `dialect.arranged` and
  `dialect._place_empty_rows` as 8a02faa3 shipped them, frozen as the
  oracle of plan P4-D415 (generate holds the twin once). The floor holds
  because they are 8a02faa3's own source, which this guard already read
  at the floor when it was the product.
- `tests/test_stage4_linear_work.py` runs `exec(compile(tree, ...))`
  once, in `_mutated` (plan P4-D385), where `tree` is the syntax tree of
  a shipped function -- `generation._label_content`, read by
  `inspect.getsource` from a file this guard reads -- with one change
  of meaning made to it, to show that the comparison with the frozen
  text breaks: a size written `sizes[place] + 1`. An addition, which
  every Python spells alike, so it adds no spelling the floor could
  miss.
- `tests/test_stage4_allocator_walk.py` runs `exec(compile(tree, ...))`
  once, in `_metered` (Codex's review of landing S3, item 1), where
  `tree` holds the functions of `src/synthtwin/generation.py` -- a file
  this guard reads -- or of the frozen `ALLOTTED_OVER` above, with each
  `|`, `&`, `<<`, `>>`, `+` and `-` turned into a call of a counter of
  the walk's arithmetic. A call and a name, which every Python spells
  alike, so it adds no spelling the floor could miss.
- `tests/test_stage4_padded_swap_scale.py` runs `exec(compile(text, ...))`
  once, in `_mutant` (lane H1, plan P4-D402), where `text` is
  `generation._padded_style_swaps` or `generation._plus_style_swaps`,
  read by `inspect.getsource` from a file this guard reads, with one
  mutant's edits of the test's own: a condition, a name or a line left
  out, which every Python spells alike, so it adds no spelling the
  floor could miss.
- `tests/test_held_writer_time.py` runs `exec(compile(source, ...))`
  twice, in `_compiled_mutant` and `_stand_in_mutant` (lane HB3-b part
  a, plan P4-D490), where `source` is a function of the layout pass of
  `src/synthtwin/generation.py` (`_layout_allotted`,
  `_layout_walk_counted`, `_layout_next`, `_layout_nearer`,
  `_layout_stand_in`), read by `inspect.getsource` from a file this
  guard reads, with one mutant's edits of the test's own: a condition
  or a key replaced, or a line left out, which every Python spells
  alike, so it adds no spelling the floor could miss.
- `runpy.run_path` runs the same kind of committed file: twice in
  `tests/`, in the two stage-2 oracle tests, and nineteen times in
  `tools/` -- one for the provenance guard's own runner and one for
  each of the eighteen entry points of the generation vectors, among
  them the tenth and eleventh, which stage 3's two tail landings
  added (the date and clock tails, landing 3.4, opened the tenth and
  the numeric tails, landing 3.3, the eleventh), and the fourteenth,
  fifteenth, sixteenth, twenty-second, twenty-fifth and twenty-sixth
  files of stage 3b (plans P4-D375, P4-D366, P4-D371, P4-D370, P4-D383
  and P4-D384). Each
  runs the committed oracle
  `tools/reference/make_generation_reference_vectors.py` exactly as
  its siblings do, and the floor holds for them for the same reason:
  the file each runs is one of the files this guard reads.
- `runpy.run_module` runs three times: in `tests/test_terminal_install.py`
  (plan P4-D397), `python -m synthtwin` in the test's own process, which
  runs the committed `src/synthtwin/__main__.py`, a file this guard
  reads; and in `tools/bundle/guard_run.py` (plan P4-D483), which runs
  the same `synthtwin` package's `__main__` inside the Windows
  rehearsal once the socket calls are made to raise, so what it runs is
  that same committed file; and in `tests/test_check_command.py` (lane
  TOOLS, plan P4-D547), `python -m synthtwin check` in the test's own
  process, the Windows ready folder's route, on that same file.
- `runpy.run_path` runs once more in `tests/reliability_battery.py` (lane
  RU-a, K-RU-01): each committed analysis file of
  `tests/reliability_scripts/`, run on a table as a person runs `python
  file.py` there; this guard reads every file under `tests/`, those
  among them.
- `tests/test_stage3b_shared_steps.py` builds a module with
  `exec(compile(source, ...))` (plan P4-D366, the review of landing
  3b.D0), where `source` is `src/synthtwin/generation.py`, a file this
  guard reads, carrying ONE edit: a reviewer's mutant from
  `REVIEW_MUTANTS`, or one of the three the long cause's test makes;
  and `tests/test_stage3b_weekday_moments.py` does the same with one
  edit of step 7c or 8.7 a case (`MUTANTS`, plan P4-D367), and, where
  `source` is `src/synthtwin/taxonomy.py`, with one edit of the producer
  of a census of moments (a clause a published hole asks, skeptic 1 of
  the landing, item 4), and runs the committed oracle by path, as the
  seventeenth entry point does.
  Each edit is a string constant of `tests/` that changes a comparison,
  a constant or a condition, or leaves a line out -- names, numbers and
  operators every Python spells alike -- so it adds no spelling the
  floor could miss, and the test runs in every cell of the matrix.
- `tests/test_stage3b_hour.py` builds a module the same way three times
  (plan P4-D371): `src/synthtwin/generation.py` carrying ONE edit from
  `STEP_MUTANTS` or a half-day mutant, `src/synthtwin/calendar_clock.py`
  carrying ONE edit from `DISTANCE_MUTANTS`, and, since the landing's
  repair round, `src/synthtwin/validation.py` carrying ONE edit that
  leaves out V5-H1's own test for a stamp on another face -- files this
  guard reads, each edit a string constant of `tests/` that changes a
  comparison or a condition, or leaves a step out, so it adds no
  spelling the floor could miss, and the test runs in every cell of the
  matrix.
- `tests/test_stage3b_hour_review.py` builds a module the same way, through
  its one helper `_edited` (plan P4-D371, the landing's Codex review):
  `src/synthtwin/validation.py` with the half day's projection of the tie
  group left out, and `src/synthtwin/generation.py` with the hour's pass
  meeting its census by ordinal, with the ranks between two pins of one
  sixtieth second written from their ordinal, or with PUT BACK sorting and
  filtering every run again for each size, as b3fb647 did -- files this
  guard reads, each edit a string constant of `tests/` that leaves a step
  out or puts an older one back, in names and operators every Python
  spells alike, so it adds no spelling the floor could miss, and the test
  runs in every cell of the matrix.

A FILE loaded as a module is NOT this limit. The 26
`importlib.util.spec_from_file_location` calls in the folders load
committed files of `tools/` and `tests/`, which this guard reads as
files rather than as strings; their number is pinned below so that a
new loader makes somebody look at what it loads. (A grep for that name
finds 27 lines -- the twenty-seventh is this paragraph.)

THIS PARAGRAPH WAS WRONG ONCE, WHICH IS WHY IT IS NOW A TABLE. It read
"there is no such string in the tree" and offered `spec_from_file_location`
as the reason, when `exec(compile(...))` above is exactly such a
string and the loader calls numbered 26 rather than the 23 claimed.
The conclusion held -- no post-floor spelling is run -- but a reader
redoing the check would have found the author had apparently not
looked. Anyone adding a route to the table has to prove the floor for
what it runs, because this guard cannot.
"""

import ast
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

# THE SUPPORTED FLOOR, and the three places that have to agree on it.
# `test_the_floor_is_the_one_every_governing_file_declares` below reads
# each of them rather than trusting this pair of numbers.
# Raised from 3.10 to 3.11 by plan P4-D410 (the owner's "3.11 and
# later" of 2026-10-19); the rows below at 3.11 now sit AT the floor and
# never report, as `shutil.which`'s row always has.
FLOOR = (3, 11)
FLOOR_TEXT = "3.11"

# Keyword arguments that a standard library callable of this name began
# accepting AFTER the floor. Keyed by the callable's own name and the
# keyword, because that pair is what a reader of source can see without
# resolving the receiver's type -- the same trade
# `test_p3v4f10_windows_reach.py` makes for `os.<member>`. A project
# function of the same name taking the same keyword would be a false
# report, which is answered by renaming the row's note, not by dropping
# the row.
KEYWORDS_ABOVE_THE_FLOOR = {
    ("read_text", "newline"): ((3, 13), "pathlib.Path.read_text gained newline in 3.13"),
    ("glob", "case_sensitive"): ((3, 12), "pathlib.Path.glob gained case_sensitive in 3.12"),
    ("rglob", "case_sensitive"): ((3, 12), "pathlib.Path.rglob gained case_sensitive in 3.12"),
    ("glob", "recurse_symlinks"): ((3, 13), "pathlib.Path.glob gained recurse_symlinks in 3.13"),
    ("rglob", "recurse_symlinks"): ((3, 13), "pathlib.Path.rglob gained recurse_symlinks in 3.13"),
    ("relative_to", "walk_up"): ((3, 12), "pathlib.PurePath.relative_to gained walk_up in 3.12"),
    ("match", "case_sensitive"): ((3, 12), "pathlib.PurePath.match gained case_sensitive in 3.12"),
    ("is_file", "follow_symlinks"): ((3, 13), "pathlib.Path.is_file gained follow_symlinks in 3.13"),
    ("is_dir", "follow_symlinks"): ((3, 13), "pathlib.Path.is_dir gained follow_symlinks in 3.13"),
    ("rmtree", "onexc"): ((3, 12), "shutil.rmtree gained onexc in 3.12"),
    ("NamedTemporaryFile", "delete_on_close"): (
        (3, 12), "tempfile.NamedTemporaryFile gained delete_on_close in 3.12"),
    ("parse", "optimize"): ((3, 13), "ast.parse gained optimize in 3.13"),
    ("batched", "strict"): ((3, 13), "itertools.batched gained strict in 3.13"),
    ("correlation", "method"): ((3, 12), "statistics.correlation gained method in 3.12"),
    ("TracebackException", "save_exc_type"): (
        (3, 13), "traceback.TracebackException gained save_exc_type in 3.13"),
    # The one row AT OR BELOW the floor, kept so that the version
    # comparison itself is visible working: `shutil.which` has taken
    # `mode` since it arrived in 3.3, so this row never reports.
    ("which", "mode"): ((3, 3), "shutil.which has taken mode since 3.3"),
}

# Whole names that arrived after the floor, spelled `module.member` so
# that the module says which library is meant and no bare name can be
# mistaken for a local one.
NAMES_ABOVE_THE_FLOOR = {
    "pathlib.Path.from_uri": ((3, 13), "3.13"),
    "itertools.batched": ((3, 12), "3.12"),
    "math.sumprod": ((3, 12), "3.12"),
    "random.binomialvariate": ((3, 12), "3.12"),
    "os.process_cpu_count": ((3, 13), "3.13"),
    "glob.translate": ((3, 13), "3.13"),
    "base64.z85encode": ((3, 13), "3.13"),
    "base64.z85decode": ((3, 13), "3.13"),
    "typing.override": ((3, 12), "3.12"),
    "typing.TypeIs": ((3, 13), "3.13"),
    "typing.ReadOnly": ((3, 13), "3.13"),
    "warnings.deprecated": ((3, 13), "3.13"),
    "copy.replace": ((3, 13), "3.13"),
    "enum.StrEnum": ((3, 11), "3.11"),
    "enum.ReprEnum": ((3, 11), "3.11"),
    "datetime.UTC": ((3, 11), "3.11"),
    "hashlib.file_digest": ((3, 11), "3.11"),
    "asyncio.TaskGroup": ((3, 11), "3.11"),
    "csv.QUOTE_STRINGS": ((3, 12), "3.12"),
    "csv.QUOTE_NOTNULL": ((3, 12), "3.12"),
    "inspect.markcoroutinefunction": ((3, 12), "3.12"),
    "unittest.enterModuleContext": ((3, 11), "3.11"),
}

# Modules whose whole existence postdates the floor: importing one at
# all is a collection failure on every cell below it.
MODULES_ABOVE_THE_FLOOR = {
    "tomllib": ((3, 11), "3.11"),
    "sys.monitoring": ((3, 12), "3.12"),
    "annotationlib": ((3, 14), "3.14"),
    "compression": ((3, 14), "3.14"),
}

# Method names that arrived after the floor and that this tree could
# plausibly write. A name is only reported where the receiver is not
# one of the older spellings that has always had it -- `ast.walk` and
# `os.walk` both predate `pathlib.Path.walk` by many years.
METHODS_ABOVE_THE_FLOOR = {
    "walk": ((3, 12), "pathlib.Path.walk arrived in 3.12"),
    "full_match": ((3, 13), "pathlib.PurePath.full_match arrived in 3.13"),
    "is_junction": ((3, 12), "pathlib.Path.is_junction arrived in 3.12"),
    "copy_into": ((3, 14), "pathlib.Path.copy_into arrived in 3.14"),
    "move_into": ((3, 14), "pathlib.Path.move_into arrived in 3.14"),
}
# The receivers that have carried one of those names since long before
# the floor, so a call on them is not the new method at all.
OLDER_OWNERS = {"walk": ("ast", "os", "os.path")}

# The folders this reads. The product, the tests and the tools all run
# on every cell of the matrix, so all three are read.
FOLDERS = ("src", "tests", "tools")

# THE ROUTES THAT RUN A STRING OF SOURCE, by the file holding the call
# and the name it is spelled with. `compile` is matched as the bare
# name, so the tree's fifty-odd `re.compile` calls are not it. Each of
# these runs a committed file of `tools/` -- the module docstring says
# which and why each is covered -- and a route this table does not hold
# is a spelling this guard cannot see, so the test below fails until
# somebody adds it here and proves the floor for what it runs.
ROUTES_THAT_RUN_SOURCE = {
    ("tests/test_oracle_rule_witnesses.py", "compile"): 1,
    ("tests/test_oracle_rule_witnesses.py", "exec"): 1,
    ("tests/test_stage3_tail_rule.py", "compile"): 1,
    ("tests/test_stage3_tail_rule.py", "exec"): 1,
    ("tests/test_ci_demo_steps.py", "compile"): 1,
    ("tests/test_ci_demo_steps.py", "exec"): 1,
    ("tests/test_stage4_linear_work.py", "compile"): 1,
    ("tests/test_stage4_linear_work.py", "exec"): 1,
    ("tests/stage4_as_built.py", "compile"): 1,
    ("tests/stage4_as_built.py", "exec"): 1,
    ("tests/workbook_stream_cases.py", "compile"): 2,
    ("tests/workbook_stream_cases.py", "exec"): 2,
    ("tests/generate_memory_cases.py", "compile"): 1,
    ("tests/generate_memory_cases.py", "exec"): 1,
    ("tests/test_stage4_allocator_walk.py", "compile"): 1,
    ("tests/test_stage4_allocator_walk.py", "exec"): 1,
    ("tests/test_stage4_padded_swap_scale.py", "compile"): 1,
    ("tests/test_stage4_padded_swap_scale.py", "exec"): 1,
    # Lane HB3-b part a (plan P4-D490): its gate file compiles functions of
    # the layout pass again from their own text, each with one mutant's
    # edits, for the length of a check.
    ("tests/test_held_writer_time.py", "compile"): 2,
    ("tests/test_held_writer_time.py", "exec"): 2,
    ("tests/test_stage2_datetime_oracle.py", "runpy.run_path"): 1,
    ("tests/test_stage2_grouping_oracle.py", "runpy.run_path"): 1,
    ("tools/provenance/guard_runner.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_2.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_3.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_4.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_5.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_6.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_7.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_8.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_9.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_10.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_11.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_12.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_branch_vectors_13.py", "runpy.run_path"): 1,
    # THE LANDINGS' ANCHORS (plan P4-D364): each landing of stage 3b adds
    # the route of its own vectors file below its own line.
    # anchor 3b-D1 (P4-D365)
    # anchor 3b-D0 (P4-D366)
    # The fifteenth file, landing 3b.D0's shared steps (plan P4-D366): it
    # runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_15.py", "runpy.run_path"): 1,
    # Its test's mutants (the review of landing 3b.D0): the product's module
    # with one edit, as the module docstring says.
    ("tests/test_stage3b_shared_steps.py", "compile"): 1,
    ("tests/test_stage3b_shared_steps.py", "exec"): 1,
    # anchor 3b-D2 (P4-D367)
    # The seventeenth file, landing 3b.D2's steps 7c and 8.7 (plan P4-D367): it runs
    # the same oracle by path, as every file above does; and its test runs
    # that oracle by path too, and builds the product's module with one
    # source edit for each case's mutant, as the shared steps' test does.
    ("tools/reference/make_generation_branch_vectors_17.py", "runpy.run_path"): 1,
    ("tests/test_stage3b_weekday_moments.py", "runpy.run_path"): 1,
    ("tests/test_stage3b_weekday_moments.py", "compile"): 2,
    ("tests/test_stage3b_weekday_moments.py", "exec"): 2,
    # anchor 3b-D3 (P4-D368)
    # The eighteenth file, landing 3b.3's joint day plan (plan P4-D368): it
    # runs the same oracle by path, as every file above does; and its test
    # runs that oracle by path too, and builds the product's module with one
    # source edit for each case's mutant, as the shared steps' test does.
    ("tools/reference/make_generation_branch_vectors_18.py", "runpy.run_path"): 1,
    ("tests/test_stage3b_day_of_month.py", "runpy.run_path"): 1,
    ("tests/test_stage3b_day_of_month.py", "compile"): 1,
    ("tests/test_stage3b_day_of_month.py", "exec"): 1,
    # anchor 3b-D4 (P4-D369)
    # The nineteenth file, landing 3b.6's dates that stand out (plan
    # P4-D369): it runs the same oracle by path, as every file above does;
    # and its test runs that oracle by path too, and builds the product's
    # module with one source edit for each case's mutant -- and, since the
    # D4 skeptic 2's item 2, the oracle's namespace with one source edit
    # for each of its rulings' mutants, as the product's module is built.
    ("tools/reference/make_generation_branch_vectors_19.py", "runpy.run_path"): 1,
    ("tests/test_stage3b_heavy_dates.py", "runpy.run_path"): 1,
    ("tests/test_stage3b_heavy_dates.py", "compile"): 2,
    ("tests/test_stage3b_heavy_dates.py", "exec"): 2,
    # anchor 3b-T1 (P4-D370)
    # The twenty-second file, landing T1's written clocks (plan P4-D370): it
    # runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_22.py", "runpy.run_path"): 1,
    # anchor 3b-T2 (P4-D371)
    # The sixteenth file, landing 3b.2-H's own steps of G7.3g (plan
    # P4-D371): it runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_16.py", "runpy.run_path"): 1,
    # Its test's mutants: the product's generation module, `calendar_clock`
    # and, since the repair round, the validation module, each with one
    # edit, as the module docstring says.
    ("tests/test_stage3b_hour.py", "compile"): 3,
    ("tests/test_stage3b_hour.py", "exec"): 3,
    # Its review's test: the validation module and the generation module,
    # each with one edit, through one helper, as the module docstring says.
    ("tests/test_stage3b_hour_review.py", "compile"): 1,
    ("tests/test_stage3b_hour_review.py", "exec"): 1,
    # anchor 3b-T3 (P4-D372)
    # The twentieth file, landing 3b.4's own steps of G7.3h and G7.3's
    # drawing rule (plan P4-D372): it runs the same oracle by path, as every
    # file above does.
    ("tools/reference/make_generation_branch_vectors_20.py", "runpy.run_path"): 1,
    # Its test's mutants: the product's generation module and
    # `calendar_clock`, each with one edit, as the module docstring says.
    ("tests/test_stage3b_minutes.py", "compile"): 2,
    ("tests/test_stage3b_minutes.py", "exec"): 2,
    # anchor 3b-C1 (P4-D373)
    # The twenty-first file, landing 3b.5's census of a column of clock
    # times (plan P4-D373): it runs the same oracle by path, as every file
    # above does.
    ("tools/reference/make_generation_branch_vectors_21.py", "runpy.run_path"): 1,
    # anchor 3b-C2 (P4-D374)
    # The twenty-seventh file, landing 3b.5's second step, the minute census
    # of a column of clock times (plan P4-D374): it runs the same oracle by
    # path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_27.py", "runpy.run_path"): 1,
    # The twenty-eighth file, layer L0's rules (lane BT, plan P4-D429): it
    # runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_28.py", "runpy.run_path"): 1,
    # anchor 3b-G1 (P4-D375)
    ("tools/reference/make_generation_branch_vectors_14.py", "runpy.run_path"): 1,
    # anchor 3b-G3 (P4-D376)
    # anchor 3b-G2 (P4-D377)
    # The twenty-third file, lane G2's width rule (plan P4-D377): it runs
    # the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_23.py", "runpy.run_path"): 1,
    # anchor 3b-7 (P4-D378)
    # The twenty-fourth file, landing 3b.7's shared clock and joint member
    # (plan P4-D378): it runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_24.py", "runpy.run_path"): 1,
    # anchor 3b-J (P4-D379)
    # anchor 3b-R2a (P4-D383)
    # The twenty-fifth file, landing R2a's layouts (plan P4-D383): it runs
    # the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_25.py", "runpy.run_path"): 1,
    # anchor 3b-R2b (P4-D383)
    # anchor 3b-R2c (P4-D383)
    # anchor 3b-R4 (P4-D384)
    # The twenty-sixth file, landing R4's numbers that are dates (plan
    # P4-D384): it runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_26.py", "runpy.run_path"): 1,
    # The twenty-ninth file, lane GG's census of a few-valued column with
    # a wide gap (plan P4-D440): it runs the same oracle by path, as every
    # file above does.
    ("tools/reference/make_generation_branch_vectors_29.py", "runpy.run_path"): 1,
    # The thirtieth, lane GG's repair 2, its three cases moved whole out of
    # the twenty-ninth past the manifest's cap (plan P4-D295): it runs the
    # same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_30.py", "runpy.run_path"): 1,
    # The thirty-first, A-P4-59's amendment for layer L0 (lane BT2, plan
    # P4-D448): it runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_31.py", "runpy.run_path"): 1,
    # The thirty-second, lane PL's method G8.3d (plan P4-D453): it runs the
    # same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_32.py", "runpy.run_path"): 1,
    # The thirty-third, lane ID-ROOM4's method G10.5 step 8 (plan P4-D489):
    # it runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_33.py", "runpy.run_path"): 1,
    # The thirty-fourth, layer L0's leftovers (lane BT3b, plan P4-D467): it
    # runs the same oracle by path, as every file above does.
    ("tools/reference/make_generation_branch_vectors_34.py", "runpy.run_path"): 1,
    ("tools/reference/make_generation_document_vectors.py", "runpy.run_path"): 1,
    # Lane TI (plan P4-D397): `python -m synthtwin`, run in the test's own
    # process the way the interpreter runs it, on the committed
    # `src/synthtwin/__main__.py`, a file this guard reads.
    ("tests/test_terminal_install.py", "runpy.run_module"): 1,
    # Lane DST (plan P4-D474): its gate file runs the committed generation
    # oracle by path, as the branch files above do, to hold the product's
    # G7.4r to the oracle's on generated cases; and, since its repair 2,
    # the committed driver of K-HZ-27 (tools/measurements/kpi_zoo_offsets.py)
    # by path, to hold its tally to a table that did not check. Both are
    # files this guard reads.
    ("tests/test_offsets_follow_the_date.py", "runpy.run_path"): 2,
    # Lane WIN (plan P4-D483): the Windows rehearsal's in-process network
    # guard runs the `synthtwin` package's `__main__` the way `python -m`
    # does, on the same committed `src/synthtwin/__main__.py`.
    ("tools/bundle/guard_run.py", "runpy.run_module"): 1,
    # Lane TOOLS (release 37, plan P4-D547): `python -m synthtwin check`, the
    # Windows ready folder's route, run in the test's own process on the same
    # committed `src/synthtwin/__main__.py`, a file this guard reads.
    ("tests/test_check_command.py", "runpy.run_module"): 1,
    # Lane RU-a (K-RU-01): the reliability battery runs each committed
    # analysis file of tests/reliability_scripts/ by path, on a table, as a
    # person runs `python file.py`; those files are ones this guard reads.
    ("tests/reliability_battery.py", "runpy.run_path"): 1,
}
RUNNING_NAMES = ("exec", "eval", "compile", "runpy.run_path", "runpy.run_module")

# `importlib.util.spec_from_file_location` loads a FILE as a module,
# which is a file this guard already reads -- so it is a count rather
# than a table. The count is here so that a new loader is looked at
# once: if what it loads is a committed file of the folders, move this
# number and say so.
#
# 31 AT THE COMMIT-MESSAGE GUARD (2026-09-30, plan P4-D362), not 29:
# `tests/test_commit_messages.py` loads `tools/hooks/check_messages.py`
# and `tools/decontamination/check.py` through its `_load`, and
# `tests/test_ci_demo_steps.py` loads `tools/hooks/check_messages.py`
# under the name the MESSAGES block imports. Both load committed files
# under tools/, which this guard reads directly, so the floor holds for
# them as it does for the other twenty-nine.
#
# 29 AT STAGE 3'S FIX PASS (2026-09-23), not 28:
# `tests/test_p4d349_tail_reconstruction.py` loads the same
# `tools/measurements/kpi_stage3_tail_leak.py` through its own `_driver`,
# so the seven items of the adversarial round are held to the back-solve
# that driver already holds rather than to a third copy of it. What it
# loads is the same committed file under tools/ the gate loads, which
# this guard reads directly, so the floor holds for it as it does for the
# other twenty-eight.
#
# 28 AT STAGE 3'S GATE (2026-09-23), not 27: `tests/test_stage3_gate.py`
# loads `tools/measurements/kpi_stage3_tail_leak.py` through
# `_tail_leak_driver`, so the gate asks the BACK-SOLVE that driver
# already holds instead of growing a second one of its own. What it
# loads is a committed file under tools/, which this guard reads
# directly, so the floor holds for it as it does for the other
# twenty-seven.
#
# 27 AT THE INTEGRATION OF 2026-09-21, not 26: `tests/test_ci_shards.py`
# arrived with the suite-time landing and loads `tools/ci/shards.py`
# through `_load_tool`, so the split's own prover can be tested without
# putting tools/ on the path. What it loads is a committed file under
# tools/, which this guard reads directly -- `_files()` walks it -- so
# the floor holds for it the way it holds for the other twenty-six.
#
# 30 AT PLAN P4-D375, not 31: `tests/test_p4d349_tail_reconstruction.py`
# loaded the tail-leak driver to ask its back-solve of the tails P4-D349
# withheld, and its two tests went with the withholding.
#
# 31 AT THE CODEX REVIEW OF LANE R1 (plan P4-D381), not 30:
# `tests/test_stage3b_date_questions.py` loads
# `tools/measurements/kpi_date_questions.py`, the driver of `K-S3-56`,
# under the name `kpi_date_questions_under_test`, to show that a control
# `synthtwin profile` refuses stops that driver with exit 1 (the
# review's item 10). What it loads is a committed file under tools/,
# which this guard reads directly, so the floor holds for it as it does
# for the other thirty.
#
# 32 AT LANDING 3b.D0 (plan P4-D366), not 31:
# `tests/test_stage3b_shared_steps.py` loads the generation oracle,
# `tools/reference/make_generation_reference_vectors.py`, to ask it again
# for every answer the fifteenth vectors file carries. What it loads is a
# committed file under tools/, which this guard reads directly, so the
# floor holds for it as it does for the other thirty-one. (The landing
# counted 31 from 30 on its own branch; the review of lane R1 had
# counted 31 from 30 beside it, and the merge counts both.)
#
# 33 AT PLAN P4-D373'S REVIEW (2026-10-06), not 32:
# `tests/test_stage3b_clock_review.py` loads
# `tools/reference/make_generation_reference_vectors.py` through
# `_oracle_module`, to hold the oracle's clock supply of a time written
# to a fraction of the second to the product's, call by call, since no
# frozen case holds such a form. What it loads is the committed oracle,
# unedited, a file under tools/ this guard reads directly, so the floor
# holds for it as it does for the other thirty-two. (The review counted
# 31 from 30 on its own branch, beside the two above; the merge of
# 2026-10-08 counts all three.)
#
# 32 AT PLAN P4-D390, not 31: `tests/test_p4d18_shape_forms.py` loads
# `tools/reference/make_generation_reference_vectors.py` through
# `_reference_oracle`, so the oracle's bound on a form's stand-in walk is
# asked beside the product's. What it loads is a committed file under
# tools/, which this guard reads directly, so the floor holds for it as
# it does for the other thirty-one.
#
# 33 AT LANDING 3b.2-H (plan P4-D371), not 32:
# `tests/test_stage3b_hour.py` loads the generation oracle the same way, to
# ask it again for every answer the sixteenth vectors file carries. What it
# loads is a committed file under tools/, which this guard reads directly,
# so the floor holds for it as it does for the other thirty-two.
#
# 35 AT THE MERGE OF LANDING 3b.2-H INTO THE INTEGRATED TREE
# (2026-10-09), not 34 or 33: each paragraph above counts its own load
# from 30, the merged tree holds all five, and the merge counts every
# one.
#
# 36 AT LANDING 3b.4 (plan P4-D372), not 35:
# `tests/test_stage3b_minutes.py` loads the generation oracle the same way,
# to ask it again for every answer the twentieth vectors file carries. What
# it loads is a committed file under tools/, which this guard reads
# directly, so the floor holds for it as it does for the other thirty-five.
#
# 37 AT LANE E0A'S REPAIR 1 (plan P4-D399), not 36:
# `tests/test_health_zoo.py` loads the health data zoo's slow driver,
# `tools/measurements/kpi_health_zoo.py`, the same way, with the resource
# module blocked, to show it starts where Windows has none. What it loads
# is a committed file under tools/, which this guard reads directly, so
# the floor holds for it as it does for the other thirty-six.
#
# 38 AT THE INTEGRATION OF BATCH 4C (2026-10-19), which merged E0a's
# 37 above with lane H2's own 37 (its second repair, plan P4-D403):
# `tests/test_stage4_counts_together.py` loads
# `tools/measurements/kpi_packing_sweep.py` through its `_sweep_driver`, to
# ask the sweep's `sweep_tally` which twins count. What it loads is a
# committed file under tools/, which this guard reads directly, so the
# floor holds for it as it does for the other thirty-seven.
#
# 39 AT LANE XW'S REPAIR 2 (plan P4-D411), not 38:
# `tests/test_workbook_stream_writer.py` loads K-S4-22's driver,
# `tools/measurements/kpi_workbook_stream.py`, the same way, with the
# resource module blocked, to show it measures where Windows has none
# (Codex's review of lane XW, item 3). What it loads is a committed file
# under tools/, which this guard reads directly, so the floor holds for it
# as it does for the other thirty-eight.
#
# 40 AT THE INTEGRATION OF BATCH 4E (2026-10-21), which merged lane G2T's
# own 37 (its repair, plan P4-D405) with the 39 above:
# `tests/test_stage4_number_tail.py` loads the million-row driver
# `tools/measurements/kpi_dense_million.py` the same way, to ask what
# environment it hands its child. What it loads is a committed file under
# tools/, which this guard reads directly, so the floor holds for it as it
# does for the other thirty-nine.
#
# 41 AT THE INTEGRATION OF BATCH 4F (2026-10-22), which merged lane DEP-2's
# own 40 (plan P4-D416) with batch 4e's 40: `tests/test_bundle.py` loads
# the bundle's builder and its check, `tools/bundle/build_bundle.py` and
# `tools/bundle/check_bundle.py`, through one call. What it loads are
# committed files under tools/, which this guard reads directly, so the
# floor holds for them as it does for the other forty.
#
# 44 ON LANE CHo'S BRANCH (plan P4-D421, its repair of 2026-10-22): the exact
# oracle of the between-columns pages loads its own files by path, four
# calls, each loading a committed file under tools/reference/, which this
# guard reads directly: `tools/reference/oracle_cases.py` loads
# `chain_oracle.py` and `moment_oracle.py` beside it;
# `tools/reference/make_chain_oracle_vectors.py` loads `oracle_cases.py`
# beside it; `tests/test_chain_oracle.py` and `tests/test_moment_oracle.py`
# each load the files of tools/reference/ they check. So the floor holds
# for them as it does for the other forty.
#
# 45 AT THE INTEGRATION OF BATCH 4G (2026-10-23), which merged lane CHo's
# own 44 above (its 40 and four calls) with batch 4f's 41: every call
# recounted on the merged tree, each loading a committed file of tests/ or
# tools/, which this guard reads directly, so the floor holds for them as
# it does for the other forty-four.
#
# 46 ON LANE CHv'S BRANCH (plan P4-D430, its repair of 2026-10-24):
# `tests/chain_twins.py`, shared by V12's gate and its KPI driver, loads
# the committed oracle files `tools/reference/chain_oracle.py` and
# `tools/reference/oracle_cases.py` through one call, which this guard
# reads directly, so the floor holds for them as it does for the other
# forty-five.
#
# 47 AT THE INTEGRATION OF BATCH 4L (2026-10-28), which merged lane S5a's
# own 46 (plan P4-D437) with batch 4k's 46: `tests/test_stage5_gate.py`
# loads `tools/goldens/record_stage5_goldens.py`, a committed file of
# tools/ this guard reads directly, so the floor holds for it as it does
# for the other forty-six.
#
# 48 AT THE INTEGRATION OF BATCH 4M (2026-10-29), which merged lane UN-1a's
# own 47 ON ITS BRANCH (plan P4-D438, its repair 1 of 2026-10-28):
# `tests/test_zoo_units_order.py` loads the committed KPI driver
# `tools/measurements/kpi_zoo_units.py` through one call, to check that it
# emits no total over a twin it did not complete; this guard reads that
# file directly, so the floor holds for it as it does for the other
# forty-seven.
#
# 49 AT THE INTEGRATION OF BATCH 4M (2026-10-29), which merged lane
# CODES-1's own 47 ON ITS BRANCH (plan P4-D439, its repair of 2026-10-27):
# `tests/test_zoo_codes_in_pattern.py` loads the committed generation
# oracle `tools/reference/make_generation_reference_vectors.py` through
# one call, to hold the product's stand-ins to the oracle's, and this
# guard reads that file directly, so the floor holds for it as it does
# for the other forty-eight.
#
# 51 AT THE INTEGRATION OF BATCH 4M (2026-10-29), which merged lane
# CHb's own 47 ON ITS BRANCH (plan P4-D435, 2026-10-26, two more on its
# base's 45): the chain generator's
# gate, `tests/test_stage6_chain_generate.py`, and its KPI driver,
# `tools/measurements/kpi_chain_generate.py`, each load the exact oracle of
# tools/reference/ they hold the product to, one call each; what they load
# are committed files under tools/, which this guard reads directly, so the
# floor holds for them as it does for the other forty-nine.
#
# 52 AT THE INTEGRATION OF BATCH 4M (2026-10-30), which merged lane SH2's
# own 42 ON ITS BRANCH (plan P4-D434, its repair 2):
# `tests/test_safe_harbor_places_years_devices.py` loads the generation
# oracle, `tools/reference/make_generation_reference_vectors.py`, to hold
# methods G7.14's and G7.15's top-codes to the oracle's own functions
# (A-P4-59). What it loads is a committed file under tools/, which this
# guard reads directly, so the floor holds for it as it does for the
# other fifty-one.
#
# 53 ON LANE HB (plan P4-D442), merged on batch 4m's 52: the gate loads the
# committed reference oracle once, `tests/test_zoo_held_layouts.py`'s
# `_the_oracle`, so the floor holds for it as for the other fifty-two.
#
# 54 ON LANE PL (plan P4-D453), merged on batch 4n's 53: lane PL's gate,
# `tests/test_levels_few_people_hold.py`, loads the same committed oracle to
# hold method G8.3d's walks to the oracle's own functions (A-P4-59), so the
# floor holds for it as for the other fifty-three.
#
# 55 ON LANE SH3 (plan P4-D454, its repair 1), merged on batch 4o's 54:
# `tests/test_safe_harbor_ages_and_address_parts.py` loads the same
# generation oracle, to hold method G7.14 as lane SH3 widens it -- every
# unit, a unit or an age's affix in the cell, the decimal cut and a held
# column named as ages -- to the oracle's `safe_harbor_ages_twin`
# (A-P4-59). What it loads is a committed file under tools/, which this
# guard reads directly, so the floor holds for it as it does for the
# other fifty-four.
#
# 56 ON LANE CZ-H (plan P4-D446, its second repair of 2026-11-03), merged
# on batch 4o's 55: `tests/test_zoo_dates_in_disguise.py`, in
# `test_the_oracle_writes_the_same_cells`, loads the committed generation
# oracle `tools/reference/make_generation_reference_vectors.py` through
# one call, to hold the product's method G7.15 to the oracle's mirror of
# it; this guard reads that file directly, so the floor holds for it as it
# does for the other fifty-five.
#
# 57 AND 58 ON LANE MPp (plan P4-D455, its repairs and the finer grid of z),
# merged on batch 4o's 56: rule B's gate, `tests/test_moment_rule_b.py`, and
# its KPI driver, `tools/measurements/kpi_moment_rule_b.py`, each load rule
# B's reference, `tools/reference/moment_rule_b.py`, one call each, to hold
# the product's moments to it. What they load is a committed file under
# tools/, which this guard reads directly, so the floor holds for them as
# it does for the other fifty-six.
#
# 55 ON LANE MPg'S BRANCH (plan P4-D456, 2026-11-04, one more on lane
# MPp's 54): the polish's gate, `tests/test_moment_polish.py`, loads the
# chain oracle's cases, `tools/reference/oracle_cases.py`, one call, to
# hold G16.3's polish to the oracle's own setup (A-P4-59). What it loads
# is a committed file under tools/, which this guard reads directly, so
# the floor holds for it as it does for the other fifty-four.
#
# 56 IN LANE MPg'S REPAIR 2 (2026-11-05, one more): the polish's gate loads
# K-S6-12's driver, `tools/measurements/kpi_moment_polish.py`, one call,
# to show its judgement answers an incomplete pair's own spreads. What it
# loads is a committed file under tools/, which this guard reads directly.
#
# 60 AT BATCH 4p'S MERGE OF LANE MPg (2026-11-06): batch 4o's 58 and the
# lane's two above, each loaded once.
#
# 59 ON BATCH 4o's FIX ROUND (plan P4-D453): `tests/test_pool_start_keeps_off_keys.py`'s
# `_oracle` loads the committed generation oracle under tools/, which this guard reads.
#
# 61 AT BATCH 4p'S MERGE OF BATCH 4o'S SEALED HEAD (2026-11-06): the line's 60
# and the fix round's one above, each loaded once.
#
# 59 ON LANE RO (plan P4-D459): the order rules' gate,
# `tests/test_stage6_order_rules.py`, loads the committed chain oracle
# `tools/reference/chain_oracle.py` once, `_oracle`, to hold the rule
# step's word and `D`'s readings in the twin to the oracle's own functions
# (A-P4-59). What it loads is a committed file under tools/, which this
# guard reads directly, so the floor holds for it as it does for the other
# fifty-eight.
#
# 60 ON LANE RO's REPAIR 2: the same gate loads the committed driver
# `tools/measurements/kpi_chain_rules.py` once, `_driver`, to hold
# K-BC-10's readings, each twin judged against its class and every
# fixture's own rule inventory, to the driver's own functions. What it
# loads is a committed file under tools/, which this guard reads directly,
# so the floor holds for it as it does for the other fifty-nine.
#
# 63 AT BATCH 4q'S MERGE OF LANE RO (2026-11-07): the line's 61 and the
# lane's two above (59 and 60 on its branch, on batch 4o's 58), each loaded once.
#
# 59 ON LANE ST (plan P4-D458), on batch 4o's 58: the self-test's gate,
# `tests/test_stage6_selftest_reports.py`, loads the committed offline
# scanner `tools/offline_scan/scan_imports.py` through one call, to hold
# the scanner's one zone P import site and its second site red. What it
# loads is a committed file under tools/, which this guard reads
# directly, so the floor holds for it as it does for the other
# fifty-eight.
#
# 64 AT BATCH 4q'S MERGE OF LANE ST (2026-11-07): the line's 63 and the
# lane's one above (59 on its branch, on batch 4o's 58), loaded once.
#
# 54 ON LANE ID-ROOM2 (plan P4-D457), on batch 4n's 53: its gate loads the
# committed reference oracle once, `tests/test_held_dates_off_the_real.py`'s
# `_the_oracle`, to hold method G9.6c's room to the oracle's own functions
# (A-P4-59); what it loads is a committed file under tools/, which this
# guard reads directly, so the floor holds for it as for the other fifty-three.
#
# 65 AT BATCH 4q'S MERGE OF LANE ID-ROOM2 (2026-11-07): the line's 64 and the
# lane's one above (54 on its branch, on batch 4n's 53), loaded once.
#
# 59 ON LANE CHs (plan P4-D462, its repair 2 of 2026-11-06), on batch 4o's
# step-2 head `5220c90c`'s 58: the gate of the chain's describe at scale,
# `tests/test_stage6_chain_describe_scale.py`, loads the lane's KPI driver
# `tools/measurements/kpi_chain_describe_scale.py` through `_driver`, one
# call read from beside the test file, to hold the driver's CPU projection
# and its cut-short run to their cases. What it loads is a committed file
# under tools/, which this guard reads directly, so the floor holds for it
# as it does for the other fifty-eight.
#
# 66 AT BATCH 4q'S MERGE OF LANE CHs (2026-11-07): the line's 65 and the
# lane's one above (59 on its branch, on batch 4o's step-2 head's 58), loaded once.
#
# 62 ON LANE BT3a (plan P4-D467, its repair 2 of 2026-11-08, one more on
# batch 4p's 61): the chain recount's gate, `tests/test_stage6_chain_recount.py`,
# in `_clause_x`, loads clause (x)'s driver of `K-S6-02`,
# `tools/measurements/kpi_chain_recount.py`, one call, to hold its scan to
# the one case it accepts by name and to every held spelling. What it loads
# is a committed file under tools/, which this guard reads directly, so the
# floor holds for it as it does for the other sixty-one.
#
# 67 AT BATCH 4r'S MERGE OF LANE BT3a (2026-11-09): the line's 66 and the
# lane's one above (62 on its branch, on batch 4p's 61), loaded once.
#
# 68 ON LANE HB2 (plan P4-D477, on batch 4r's 67): the age words' gate,
# `tests/test_safe_harbor_age_words.py`, loads the generation oracle,
# `tools/reference/make_generation_reference_vectors.py`, one call, to hold
# the product's top-code bound to the oracle's with the age words read. What
# it loads is a committed file under tools/, which this guard reads directly.
#
# 69 AT BATCH 4s'S MERGE OF LANE CZ-E (plan P4-D472; 2026-11-11, step 9): the
# line's 68 and the lane's one, its gate file `tests/test_zoo_value_readers.py`
# loading K-HZ-25's driver, `tools/measurements/kpi_value_readers.py`, one
# call, to read the driver's judge (the lane's branch moved no number: its own
# suite was not run before its merge). What it loads is a committed file under
# tools/, which this guard reads directly.
#
# 69 ON LANE WIN (plan P4-D483, its repair 1 of 2026-11-11), on the batch
# 4s line's 67: the gate file `tests/test_windows_bundle.py` loads the
# lane's tools by path in `_load` (one call, the files under
# tools/bundle/ and tests/test_bundle.py), and the trial driver
# `tools/bundle/rehearse_windows.py` loads the ready folder's
# `scripts/check_folder.py` in `_load_check_folder` (one call), a copy,
# byte for byte, of the committed `tools/bundle/check_folder.py`. Each
# loads a file this guard reads directly, so the floor holds for them as
# it does for the other sixty-seven.
#
# 71 AT BATCH 4t'S MERGE OF LANE WIN (plan P4-D483; 2026-11-13, step 2): the
# line's 69 and the lane's two above (69 on its branch, on the batch 4s
# line's 67), each loaded once.
#
# 69 ON LANE HB3-a (plan P4-D482, on batch 4s's 68): the age phrases' gate,
# `tests/test_age_phrases_and_key_rooms.py`, loads the generation oracle in
# `_oracle`, one call, to hold the product's reading of an age's phrase to the
# oracle's. What it loads is a committed file under tools/, which this guard
# reads directly.
#
# 72 AT BATCH 4t'S MERGE OF LANE HB3-a (plan P4-D482; 2026-11-13, step 6): the
# line's 71 and the lane's one above (69 on its branch, on batch 4s's 68),
# loaded once.
#
# 69 ON LANE HB3-a2 (plan P4-D486, its repair 1 of 2026-11-12, on batch 4s
# step 8's 68): the widened ages' gate, `tests/test_ages_widened_and_units.py`,
# loads the generation oracle in `_oracle`, one call, to hold the oracle's
# reading of an age in brackets to the product's top-code bound (A-P4-59).
# What it loads is a committed file under tools/, which this guard reads
# directly.
#
# 73 AT BATCH 4t'S MERGE OF LANE HB3-a2 (plan P4-D486; 2026-11-14, step 7):
# the line's 72 and the lane's one above (69 on its branch, on batch 4s step
# 8's 68), loaded once.
#
# 70 ON LANE KV (plan P4-D487, on batch 4s's 69): the keyed pair's gate,
# `tests/test_key_value.py`, loads the generation oracle,
# `tools/reference/make_generation_reference_vectors.py`, one call (`_oracle`),
# to hold the product's keyed layout and word plan to the oracle's mirrors
# (A-P4-59). What it loads is a committed file under tools/, which this guard
# reads directly.
#
# 74 AT BATCH 4t'S MERGE OF LANE KV (plan P4-D487; 2026-11-14, step 11):
# the line's 73 and the lane's one above (70 on its branch, on batch 4s's
# 69), loaded once.
#
# 68 ON LANE CHON (plan P4-D464, its repair 1 of 2026-11-12, one more on
# batch 4r's 67): the switch-on gate, `tests/test_stage6_switch_on.py`, in
# `_oracle`, loads the chain's oracle `tools/reference/chain_oracle.py`,
# one call read from beside the test file, to hold the size guard's
# decisions and the degraded chain's choice to the page. What it loads is
# a committed file under tools/, which this guard reads directly, so the
# floor holds for it as it does for the other sixty-seven.
#
# 75 AT BATCH 4u'S MERGE OF LANE CHON (plan P4-D464; 2026-11-16, step 2):
# the line's 74 and the lane's one above (68 on its branch, on batch 4r's
# 67), loaded once.
#
# 68 ON LANE GRb2-b (plan P4-D491 part b, its repair 1 of 2026-11-11, one
# more on batch 4r's 67): the counting process's gate,
# `tests/test_patient_intervals.py`, in
# `test_k_bc_15_reads_each_table_apart_and_voids_a_bar_the_shuffle_meets`,
# loads `K-BC-15`'s driver `tools/measurements/kpi_patient_intervals.py`,
# one call read from beside the test file, to hold the driver's judging
# (each table's twins apart, then the largest over the tables; a bar the
# shuffled table meets in the same run void) to a constructed run. What it
# loads is a committed file under tools/, which this guard reads directly,
# so the floor holds for it as it does for the other sixty-seven.
#
# 76 AT BATCH 4u'S MERGE OF LANE GRb2-b (plan P4-D491 part b; 2026-11-16,
# step 4): the line's 75 and the lane's one above (68 on its branch, on
# batch 4r's 67), loaded once.
#
# 68 ON LANE MU (plan P4-D485, its repair 2 of 2026-11-13, one more on the
# 67 of its base `7be40594`): the model-utility battery's gate,
# `tests/test_model_utility.py`, in `_driver`, loads one of three committed
# drivers under tools/measurements/ -- the lane's own
# `kpi_model_utility.py`, lane E0b's `kpi_analyst_battery.py` and the
# runner `kpi_run.py` -- one call, to hold their tiers, their kept runs and
# their CPU readings to the cases. What it loads is a committed file under
# tools/, which this guard reads directly, so the floor holds for it as it
# does for the other sixty-seven.
#
# 77 AT BATCH 4u'S MERGE OF LANE MU (plan P4-D485; 2026-11-16, step 6): the
# line's 76 and the lane's one above (68 on its branch, on the 67 of its
# base `7be40594`), loaded once.
# 80 AT BATCH 4v'S MERGE (lane CHG-b's three gate files and the review round's: each loads the oracle or a driver by its
# committed path under tools/ or tests/).
# 81 AT LANE IN-0 (plan P4-D495): tests/test_inside_export.py loads the repository's inside-record checker,
# tools/hooks/check_inside_records.py, by its committed path.
# 82 AT BATCH 4w'S LANDING (the outside review's fix round, worker A): tests/test_review_4w_a.py loads the offline
# scanner, tools/offline_scan/scan_imports.py, by its committed path.
# 83 AFTER BATCH 4x (the Windows bundle workflow's fix): tests/test_inside_dates_widths.py loads the bundle's invented
# table and its rehearsal, tools/bundle/invented_windows_table.py and tools/bundle/rehearse_windows.py, by their
# committed paths, from one call.
# 84 AT RELEASE 40l'S LANDING (lane FIXD1, plan P4-D603): tests/test_ci_demo_steps.py loads the bundle's answering
# tools, tools/bundle/fill_answers.py and tools/bundle/invented_table.py, by their committed paths, from one call
# (`_bundle_tool`), to run CI's bundle steps' answered rounds.
FILES_LOADED_AS_MODULES = 84


def _files() -> "list[pathlib.Path]":
    """Every Python file of the folders this governs, sorted."""
    found: "list[pathlib.Path]" = []
    for folder in FOLDERS:
        for path in sorted((REPO_ROOT / folder).rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            found.append(path)
    return found


def _called_name(node: ast.Call) -> str:
    """The spelling of what a call calls: `p.read_text` or `json.loads`."""
    return ast.unparse(node.func)


def calls_above_the_floor(source: str) -> "list[tuple[int, str]]":
    """Every spelling in ``source`` that the floor's Python does not have.

    Three readings in one pass: a keyword some callable only began
    taking later, a dotted name that arrived later, and a method name
    that arrived later on a receiver that is not one of the older
    owners of that name.
    """
    tree = ast.parse(source)
    found: "list[tuple[int, str]]" = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            spelled = _called_name(node)
            last = spelled.rpartition(".")[2]
            for keyword in node.keywords:
                if keyword.arg is None:
                    continue
                row = KEYWORDS_ABOVE_THE_FLOOR.get((last, keyword.arg))
                if row is None or row[0] <= FLOOR:
                    continue
                found.append((node.lineno, f"{spelled}({keyword.arg}=...): {row[1]}"))
            method = METHODS_ABOVE_THE_FLOOR.get(last)
            owner = spelled.rpartition(".")[0]
            if (
                method is not None
                and method[0] > FLOOR
                and "." in spelled
                and owner not in OLDER_OWNERS.get(last, ())
            ):
                found.append((node.lineno, f"{spelled}(): {method[1]}"))
        if isinstance(node, ast.Attribute):
            spelled = ast.unparse(node)
            row = NAMES_ABOVE_THE_FLOOR.get(spelled)
            if row is not None and row[0] > FLOOR:
                found.append((node.lineno, f"{spelled}: it arrived in Python {row[1]}"))
    return found


def imports_above_the_floor(source: str) -> "list[tuple[int, str]]":
    """Every import of a module that did not exist at the floor."""
    tree = ast.parse(source)
    found: "list[tuple[int, str]]" = []
    for node in ast.walk(tree):
        named: "list[str]" = []
        if isinstance(node, ast.Import):
            named = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            named = [node.module or ""]
        for name in named:
            row = MODULES_ABOVE_THE_FLOOR.get(name) or MODULES_ABOVE_THE_FLOOR.get(
                name.partition(".")[0]
            )
            if row is not None and row[0] > FLOOR:
                found.append((node.lineno, f"{name}: the module arrived in Python {row[1]}"))
        # A name imported OUT of a module it only recently joined --
        # `from datetime import UTC` -- is the same defect wearing an
        # import statement, and `calls_above_the_floor` cannot see it
        # because nothing writes the module's name at the point of use.
        if isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                row = NAMES_ABOVE_THE_FLOOR.get(f"{node.module}.{alias.name}")
                if row is not None and row[0] > FLOOR:
                    found.append((
                        node.lineno,
                        f"{node.module}.{alias.name}: it arrived in Python {row[1]}",
                    ))
    return found


def test_no_file_calls_a_spelling_the_oldest_python_lacks() -> None:
    """The whole tree, read for calls the floor's interpreter cannot make."""
    loose = []
    for path in _files():
        source = path.read_text(encoding="utf-8")
        for line, why in calls_above_the_floor(source):
            loose.append(f"{path.relative_to(REPO_ROOT).as_posix()} line {line}: {why}")
    assert not loose, (
        f"these spellings do not exist on Python {FLOOR_TEXT}, which is this "
        "project's declared floor and the interpreter six cells of the CI "
        "matrix run, so those cells raise before the code proves anything: "
        + "; ".join(loose)
        + ". Write the spelling every supported version has -- for the "
        "keyword that caused this file to exist, `path.read_bytes()"
        '.decode("utf-8")` reads exactly the bytes `read_text(newline="")` '
        "reads -- or raise the floor in pyproject.toml, the CI matrix and "
        "requirements-min together."
    )


def test_no_file_imports_a_module_the_oldest_python_lacks() -> None:
    """Imports, which run at collection on every cell."""
    loose = []
    for path in _files():
        source = path.read_text(encoding="utf-8")
        for line, why in imports_above_the_floor(source):
            loose.append(f"{path.relative_to(REPO_ROOT).as_posix()} line {line}: {why}")
    assert not loose, (
        f"these modules do not exist on Python {FLOOR_TEXT}: "
        + "; ".join(loose)
        + ". An import of one fails at collection, taking the whole file "
        "with it and not only the code that wanted it."
    )


def test_the_floor_is_the_one_every_governing_file_declares() -> None:
    """pyproject, the CI matrix and the `minimums` job name the same oldest Python.

    THE FLOOR IS A CLAIM ABOUT WHAT RUNS, so the three files that make
    that claim are read rather than trusted. `pyproject.toml` declares
    it to anyone who installs; the `tests` matrix is what actually runs
    the suite on it; the `minimums` job pins the dependency floors and
    runs on the oldest interpreter as well. A floor raised in one of
    them and left standing in the others is a version nobody tests and
    everybody is promised.
    """
    pyproject = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'requires-python = ">={FLOOR_TEXT}"' in pyproject

    workflow = (REPO_ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    block = workflow[workflow.index("  tests:") : workflow.index("  build:")]
    matrix = re.search(r"python-version: \[(.*?)\]", block, flags=re.DOTALL)
    assert matrix is not None, "the tests job no longer states a python-version list"
    versions = sorted(
        tuple(int(part) for part in found.split("."))
        for found in re.findall(r"\d+\.\d+", matrix.group(1))
    )
    assert versions[0] == FLOOR, (
        f"the tests matrix runs {versions[0]} at the bottom while the floor "
        f"here is {FLOOR}"
    )

    minimums = workflow[workflow.index("  minimums:") : workflow.index("  gate:")]
    assert f'python-version: "{FLOOR_TEXT}"' in minimums, (
        "the minimums job must run the oldest supported interpreter: it is "
        "the one job that proves the declared dependency floors and the "
        "declared Python floor together"
    )


def test_the_reading_recognizes_the_shapes_it_claims_to() -> None:
    """Every acceptance and every refusal, spelled out.

    A guard nobody can see working is a guard that can go quiet: if the
    tree stopped containing any of these shapes, the two tests above
    would pass over an empty reading and say nothing.
    """
    # The defect this file was built for, in the spelling it had.
    assert calls_above_the_floor(
        'report.read_text(encoding="utf-8", newline="")\n'
    ) == [(1, 'report.read_text(newline=...): pathlib.Path.read_text gained newline in 3.13')]
    # The repair, which every supported version has.
    assert calls_above_the_floor('report.read_bytes().decode("utf-8")\n') == []
    # A keyword `read_text` has always taken is not a report.
    assert calls_above_the_floor('report.read_text(encoding="utf-8")\n') == []
    # A write is not a read: `Path.write_text` took `newline` in 3.10.
    assert calls_above_the_floor('p.write_text(t, newline="")\n') == []
    # A dotted name that arrived later, wherever it is written.
    assert calls_above_the_floor("itertools.batched(rows, 3)\n") == [
        (1, "itertools.batched: it arrived in Python 3.12")
    ]
    assert calls_above_the_floor("typing.override\n") == [
        (1, "typing.override: it arrived in Python 3.12")
    ]
    assert calls_above_the_floor("typing.cast\n") == []
    # A name that arrived AT the floor is no report (plan P4-D410).
    assert calls_above_the_floor("datetime.UTC\n") == []
    # A method that arrived later, and the older owners of its name.
    assert calls_above_the_floor("for root, folders, files in folder.walk():\n    pass\n") == [
        (1, "folder.walk(): pathlib.Path.walk arrived in 3.12")
    ]
    assert calls_above_the_floor("for node in ast.walk(tree):\n    pass\n") == []
    assert calls_above_the_floor("for root, folders, files in os.walk(top):\n    pass\n") == []
    # Imports.
    assert imports_above_the_floor("import annotationlib\n") == [
        (1, "annotationlib: the module arrived in Python 3.14")
    ]
    assert imports_above_the_floor("from annotationlib import get_annotations\n") == [
        (1, "annotationlib: the module arrived in Python 3.14")
    ]
    assert imports_above_the_floor("import json\nimport pathlib\n") == []
    assert imports_above_the_floor("from typing import override\n") == [
        (1, "typing.override: it arrived in Python 3.12")
    ]
    assert imports_above_the_floor("from typing import cast\n") == []
    # A module that arrived AT the floor is no report (plan P4-D410).
    assert imports_above_the_floor("import tomllib\n") == []
    # The tables are only read where the version is above the floor, so
    # a row at or below it never reports; `shutil.which(mode=...)` is
    # the row that proves the comparison is made.
    assert calls_above_the_floor('shutil.which("git", mode=1)\n') == []


def _source_running_sites() -> "tuple[dict, int]":
    """Census of the running routes, and the count of file loaders."""
    census: "dict[tuple[str, str], int]" = {}
    loaders = 0
    for path in _files():
        relative = path.relative_to(REPO_ROOT).as_posix()
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call):
                continue
            spelled = _called_name(node)
            if spelled in RUNNING_NAMES:
                key = (relative, spelled)
                census[key] = census.get(key, 0) + 1
            elif spelled == "importlib.util.spec_from_file_location":
                loaders += 1
    return census, loaders


def test_the_routes_that_run_a_string_of_source_are_the_ones_named_here() -> None:
    """The one limit this guard cannot see is held to a list somebody has read.

    THE REVIEW OF 2026-09-21. The docstring said the limit that would
    matter is a string of source that is EXECUTED, said there was no
    such string in the tree, and gave `spec_from_file_location` as the
    reason. A reader who redid the check found `exec(compile(source,
    ...))` in `tests/test_oracle_rule_witnesses.py` -- precisely the
    excluded route -- and eleven `runpy.run_path` calls, none of them
    mentioned. Nothing was broken by it: all 31 forms of the oracle
    that call runs hold no post-floor spelling. What was broken was the
    claim, and a prose claim nobody can redo is worth what this one
    turned out to be worth.

    So the routes are a table now. A new `exec`, `eval`, `compile` or
    `runpy` call fails this until it is added, which is the moment to
    ask what source it runs and whether the floor holds for it.
    """
    census, loaders = _source_running_sites()
    arrived = {key: n for key, n in census.items() if ROUTES_THAT_RUN_SOURCE.get(key) != n}
    gone = {key: n for key, n in ROUTES_THAT_RUN_SOURCE.items() if census.get(key) != n}
    assert not arrived and not gone, (
        "the routes that RUN a string of source have moved. New or changed "
        f"here: {arrived}. Named below and no longer there: {gone}. This "
        "guard reads each file's own syntax tree, so a post-floor spelling "
        "inside a string it runs is invisible to it: add the route to "
        "ROUTES_THAT_RUN_SOURCE and say in the module docstring what it "
        "runs and why the floor holds for it."
    )
    assert loaders == FILES_LOADED_AS_MODULES, (
        f"{loaders} calls to importlib.util.spec_from_file_location, against "
        f"{FILES_LOADED_AS_MODULES} recorded. Each one loads a FILE as a "
        "module: check that this one loads a committed file of src/, tests/ "
        "or tools/ -- which this guard reads -- and then move the number."
    )
