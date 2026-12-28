"""The refusal catalog: every message, and every message reachable.

Plan P1-D7. "Errors speak human" is a promise that can rot quietly: a
message is added, the code that raises it is refactored away, and the
catalog keeps a sentence nobody will ever see. Two things are checked
here -- that every message has the shape a person can act on, and that
every message in the catalog is actually raised by some code path.
"""

import contextlib
import inspect
import os
import pathlib
import stat
import sys

import pytest

from synthtwin import asking, errors, parsing

# The builders and one set of plausible arguments for each. Adding a
# builder to errors.py without adding it here fails the completeness
# test below.
CASES: "dict[str, tuple[object, ...]]" = {
    "file_missing": ("/data/table.csv",),
    "path_is_a_folder": ("/data",),
    "file_unreadable": ("/data/table.csv", "permission denied"),
    "looks_like_utf16": ("/data/table.csv",),
    "file_is_empty": ("/data/table.csv",),
    "no_data_rows": ("/data/table.csv",),
    "ragged_rows": ("/data/table.csv", 4, [(2, 3), (7, 5)], 9),
    # A row of totals under the table (lane ZOO-X): a path.
    "total_row_under_the_table": ("/data/table.csv",),
    # A row that does not close the way the others do (plan P4-D387,
    # lane R5's repair): positions and kinds, both whole numbers.
    "trailing_delimiter_uneven": ("/data/table.csv", [(51, 0), (501, 1)], 9),
    # A first row ending in a quoted empty name over a column no row
    # fills (Codex's review of landing R5, item 2): a path and the
    # delimiter's words.
    "quoted_empty_name_over_an_empty_column": ("/data/table.csv", "a semicolon"),
    "twin_not_writable_in_encoding": ("Western European text (Latin-1)",),
    "field_too_long": ("/data/table.csv", 10_000_000),
    # A file that changed between two readings of it (lane SR, plan
    # P4-D400): a path.
    "file_changed_while_read": ("/data/table.csv",),
    "unreadable_as_csv": ("/data/table.csv", "unexpected end of data"),
    "readers_disagree": ("/data/table.csv", "12 rows", "13 rows"),
    "out_of_memory": ("/data/table.csv", 4_000_000_000),
    "output_folder_missing": ("/reports",),
    "output_not_writable": ("/reports/out.json", "read-only file system"),
    "floor_not_positive": ("0",),
    # THE FLOOR OF 11 IS A MINIMUM (plan P4-D426): a typed number under
    # it, typed text that is no number, and a description an earlier
    # version wrote under a lowered floor, for each of the two commands
    # that read one. Each names the number or text typed, or the path.
    "floor_under_the_minimum": ("5",),
    "floor_not_a_whole_number": ("abc",),
    "description_floor_under_the_minimum": ("/data/t-profile.json", 1, True),
    # THE POPULATION FLOOR (plan P4-D341). Registered with the landing
    # that added it, because a refusal nobody has read is a refusal
    # nobody has checked. Two shapes, and the people one carries the
    # column the person typed after --identifier: the rows one names
    # no column at all.
    "the_population_is_too_small": (48, "rows", ""),
    # THE OWNER'S TABLE FLOOR (plan P4-D425): the people shape, which
    # names the person column the way the population floor's does.
    "the_table_is_below_the_floor": (20000, 999, "patient", 11),
    "readers_disagree_about_a_name": ("/data/table.csv", 2, "age", "agee"),
    "readers_disagree_about_a_value": ("/data/table.csv", 7, "age"),
    # The same three refusals for a file `synthtwin validate` was only
    # pointed at (plan P3-D1, V9). Every argument is a POSITION: on that
    # path the file may not be the reader's own table, and a refusal
    # travels as freely as a report does. The test below walks their
    # arguments and asserts no spelling from a file can be among them.
    # Reading a workbook (plan P4-D77). Every argument is a path, a
    # limit or a sheet name: no cell of a workbook reaches a refusal.
    "workbook_unreadable": ("/data/table.xlsx",),
    "workbook_part_unreadable": ("/data/table.xlsx",),
    "workbook_declares_a_document_type": ("/data/table.xlsx",),
    "workbook_is_markup": ("/data/table.xls",),
    # Files from other systems (lane FORMATS): a path, a system's name,
    # a column's name or a reason in synthtwin's own words.
    "native_unreadable": ("/data/table.parquet", "Parquet"),
    "native_without_a_reader": ("/data/table.feather", "Arrow (Feather)"),
    "native_column_nested": ("/data/table.parquet", "visits"),
    "native_column_elsewhere": ("/data/table.parquet",),
    "native_column_type_unknown": ("/data/table.parquet", "blob"),
    "native_dates_out_of_range": ("/data/table.sas7bdat", "admitted"),
    "native_twin_not_writable": ("age", "Stata", "a value is longer than the column holds"),
    "workbook_expands_too_far": ("/data/table.xlsx", 256_000_000),
    "workbook_part_expands_too_far": ("/data/table.xlsx", 200),
    "workbook_too_many_parts": ("/data/table.xlsx", 4_096),
    "workbook_part_named_away": ("/data/table.xlsx",),
    # The files review of 2026-09-18 (plans P4-D283, P4-D289). Neither
    # names a cell: one names the column, the other the file alone.
    "workbook_is_packaged_unreadably": ("/data/table.xlsx",),
    "workbook_column_mixes_number_formats": ("/data/table.xlsx", "amount"),
    "workbook_cell_too_long": ("/data/table.xlsx", 32_767),
    "workbook_holds_too_many_cells": ("/data/table.xlsx", 8_000_000),
    "workbook_too_many_shared_strings": ("/data/table.xlsx", 4_000_000),
    "workbook_too_many_rows": ("/data/table.xlsx", 1_048_576),
    "workbook_too_many_columns": ("/data/table.xlsx", 16_384),
    "workbook_has_no_sheet": ("/data/table.xlsx",),
    "workbook_sheet_not_found": ("/data/table.xlsx", "Data", ["Notes", "Totals"]),
    "workbook_sheet_is_empty": ("/data/table.xlsx", "Data"),
    # Lane FORMATS-1: a workbook holding rows on more than one sheet is
    # read, the run saying which sheet it read (a caution); the other
    # workbook kinds' refusals left take a path alone.
    "workbook_sheets_not_described": ("/data/table.xlsx", "Data", 2, 3, ["Notes", "Summary"], True),
    "workbook_read_as_another_kind": ("/data/table.xls", "xls"),
    "workbook_is_protected": ("/data/table.xls",),
    "workbook_is_too_old": ("/data/table.xls",),
    "workbook_is_not_a_workbook": ("/data/table.xls",),
    # The files review's repairs (plan P4-D164 to P4-D173). The three
    # `checked_` forms are the validate path's, and take a path and
    # positions alone (V9); the rectangle and the storage refusals are
    # the profile path's.
    "workbook_table_spans_too_many_cells": ("/data/table.xlsx", 1_000_000),
    "checked_workbook_sheet_not_found": ("/data/checked.xlsx", 3),
    # Review item 4 of landing R3: a position, never a name (V9).
    "checked_clocks_described_as_numbers": ("/data/checked.xlsx", 2),
    "checked_workbook_sheet_is_empty": ("/data/checked.xlsx", 2),
    "workbook_column_mixes_storage": ("/data/table.xlsx", "amount", "formats"),
    # The repair pass after the files review (plan P4-D174): a header
    # row the sheet does not settle is asked about, by row number.
    # Registered here by landing 2b.11 part 2. The builder arrived with
    # the `--metadata-rows` declaration of plan P4-D81 and reached this
    # table with no entry, so this file -- whose whole job is that every
    # refusal a person can meet has been read by somebody -- was red on
    # the commit that added it.
    "metadata_rows_not_supported": ("3",),
    # Registered with the `--delimiter` declaration of plan P4-D110.
    "delimiter_not_supported": ("x",),
    "delimiter_declared_against_the_file": (
        "/data/table.csv", "a semicolon", "a comma",
    ),
    "delimiter_declared_on_a_workbook": ("/data/table.xlsx",),
    "checked_file_readers_disagree_about_a_name": ("/data/checked.csv", 2),
    "checked_file_readers_disagree_about_a_value": (
        "/data/checked.csv",
        7,
        2,
    ),
    "checked_file_unreadable_as_csv": ("/data/checked.csv",),
    "blank_line_in_one_column": ("/data/table.csv", 4),
    # The two messages about the disk take the arguments profile.py
    # actually passes: the caller has LOOKED at each name and hands over
    # what it saw. The older one-list form is still accepted, but no
    # code path produces it, so testing it would test nothing a person
    # can read.
    #
    # This one is the clean stop: the run failed before it published
    # anything, both names are as they were, and there is genuinely
    # nothing for the reader to do about it -- which is why it keeps the
    # exemption below.
    "nothing_was_written": (
        [],
        [
            ("/reports/table-profile.json", errors.ON_DISK_ABSENT),
            ("/reports/table-profile.txt", errors.ON_DISK_ABSENT),
        ],
    ),
    # And this one is the stop that could not undo itself: a new profile
    # at the profile's name, last week's summary beside it, and the
    # earlier profile stranded under a working name.
    "rollback_failed": (
        [],
        [
            ("/reports/table-profile.json", errors.ON_DISK_NEW),
            ("/reports/table-profile.txt", errors.ON_DISK_BEFORE),
            (
                "/reports/table-profile.json.synthtwin-kept-1",
                errors.ON_DISK_SET_ASIDE,
            ),
        ],
    ),
    "working_name_unavailable": (
        "/reports/table-profile.json",
        [
            "/reports/table-profile.json.synthtwin-part-1",
            "/reports/table-profile.json.synthtwin-part-2",
            "/reports/table-profile.json.synthtwin-part-3",
        ],
        64,
    ),
    "output_is_a_folder": ("/reports/table-profile.json",),
    "output_would_replace_the_table": ("/data/table.csv",),
    "unknown_column_named": ("holding record numbers", "agee", ["age", "site"]),
    "out_of_memory_while_describing": ("/data/table.csv",),
    # The start-of-run check's refusal and its line before a long run (lane
    # SCALE), driven through the commands in `tests/test_start_check.py`.
    "too_large_for_this_computer": ("/data/table.csv", 51_234_567, 50, True, "describing the table", "9.0 GB",
                                    "8.0 GB", "6.0 GB", "12.0 GB", "Nothing was written."),
    "what_this_run_needs": ("/data/table.csv", 2_000_000, 50, False,
                            [("describing the table", "about 3.6 hours", "2.9 GB")], "4.0 GB"),
    # ...and its caution where the run may not fit (lane WIDE-2), driven through the check in
    # `tests/test_start_check.py`.
    "may_not_fit_this_computer": ("/data/table.csv", 120_000, 300, True, "describing the table", "4.0 GB",
                                  "6.9 GB", "6.0 GB", "9.2 GB", True, True),
    # ...and lane MEM's two cautions before a run: it fits only with the other programs closed, and this
    # computer's memory cannot be read (Windows), each driven through the check in
    # `tests/test_start_check_words.py`.
    "close_other_programs": ("/data/table.csv", 2_000_000, 50, True, "building the twin", "5.4 GB", "8.0 GB",
                             "4.0 GB", "9.5 GB", "16 GB"),
    "memory_not_read": ("/data/table.csv", 2_000_000, 50, True, "building the twin", "5.4 GB",
                        ((8, "fits-if-others-closed"), (16, "fits"), (24, "fits")), "7.3 GB", "9.5 GB"),
    # Lane NET's caution, at the start of describe, where the private folder is on a network drive: a caution and
    # never a refusal (the owner's decision of 2026-12-01; the guard's network refusal it replaces was never a
    # builder here). Driven through the shipped command in `tests/test_record_on_a_network_drive.py`.
    "private_record_on_a_network_drive": ("/home/you/.local/share/synthtwin/inside",
                                          "this computer's list of drives names '/home' a network drive, of the "
                                          "kind nfs4", True),
    # ...and its sibling for a table or output folder on a Windows mapped network drive, which the locality gate lets
    # through since the same decision (`paths.network_share`); driven in the same file.
    "data_on_a_network_drive": ("table", "Z:\\research\\table.csv", "\\\\fileserver\\research"),
    # Any step nesting past Python's own limit (plan P4-D380), on the
    # file the person typed; driven through the command in
    # `tests/test_stage3b_full_precision.py`.
    "stopped_nested_too_deep": ("/data/table.csv",),
    # The bound on the search for one cell's number (the Codex review of
    # 3b-R0, item 2), driven through the command in
    # `tests/test_stage3b_full_precision.py`.
    "cell_too_long_to_search": (20_000_000,),
    "output_is_not_a_plain_file": ("/reports/table-profile.json",),
    "outputs_are_the_same_file": ("/r/a-profile.json", "/r/a-profile.txt"),
    # Reading a description back: the strict loader's nineteen refusals,
    # catalogued as R1 to R19 in `docs/spec/profile-contract-v4.md`
    # section 10.7. Each is raised by `contract.py`, and the battery in
    # `test_contract_loader.py` reaches every one of them with a real
    # file; what is checked here is the wording, beside every other
    # message the product can print.
    "profile_file_missing": ("/reports/table-profile.json",),
    "profile_file_unreadable": (
        "/reports/table-profile.json",
        "permission denied",
    ),
    "profile_path_is_a_folder": ("/reports",),
    "profile_not_text": ("/reports/table-profile.json",),
    "profile_not_json": ("/reports/table-profile.json", 12, 5),
    "profile_holds_unwritable_text": ("/reports/table-profile.json",),
    "profile_holds_a_number_that_is_not_one": (
        "/reports/table-profile.json",
    ),
    "profile_nested_too_deeply": ("/reports/table-profile.json", 32),
    "profile_number_too_long": ("/reports/table-profile.json", 64),
    "profile_not_canonical": ("/reports/table-profile.json",),
    "profile_version_is_older": (3, 4),
    "profile_version_is_newer": (5, 4),
    "profile_unknown_key": ("weather", "in the block for the column 'age'"),
    "profile_missing_key": (
        "n_present",
        "in the block for the column 'age'",
        "every column",
    ),
    "profile_wrong_type": (
        "n_rows",
        "at the top of the description",
        "a piece of text",
        "a whole number",
    ),
    "profile_out_of_range": (
        "small_cell_floor",
        "in the block of rules that produced the description",
        "3",
        "a whole number of 11 or more",
    ),
    "profile_out_of_range_unquoted": (
        "n_rows",
        "at the top of the description",
        "a whole number of 0 or more",
    ),
    "profile_invariant_broken": (
        "X1",
        (
            "the values a column holds and the cells it leaves empty "
            "together come to the number of rows in the table"
        ),
        "in the block for the column 'age'",
        "the column holds 20 values and leaves 21 cells empty",
        "the description gives the table a different number of rows",
    ),
    "profile_relationships_carried": ("grain",),
    # The chain between columns breaking one of S23 to S28 (lane CHa,
    # plan P4-D418), read only behind the loader's switch: the rule, where
    # it broke, and what broke it.
    "profile_chain_broken": ("S24", "chain", "an option W1 refuses was drawn"),
    "profile_out_of_memory": ("/reports/table-profile.json",),
    # Building the twin: the three refusals that belong to the command
    # rather than to the loader or to the method (plan P2-D10), plus the
    # one for a machine that ran out of memory building it. The seed
    # arrives as the TEXT that was typed, because whether it is a number
    # at all is the question these two messages answer.
    "seed_not_in_figures": ("-1", "18446744073709551615"),
    "seed_too_large": ("18446744073709551616", "18446744073709551615"),
    "outputs_already_there": (
        "/data/clinic-twin.csv",
        "/data/clinic-twin-report.txt",
        ["/data/clinic-twin.csv"],
    ),
    "twin_out_of_memory": ("/data/clinic-profile.json",),
    # The one overwrite rule's words (lane TT, plan P4-D460): the template
    # `outputs_already_there` and `quality_target_already_there` are made
    # from, here at profile's three files; and the twin command's folder,
    # named and not there, or taken by something that is not a folder.
    "outputs_taken": (
        ["/data/clinic-profile.json", "/data/clinic-profile.txt", "/data/clinic-questions.json"],
        ["/data/clinic-profile.json"],
        "describing the table again",
    ),
    "twin_folder_missing": ("/data/reports",),
    "twin_folder_taken": ("/data/clinic-synthtwin",),
    # `synthtwin check` (lane TOOLS): the twin it would check, and the
    # report's place, each a path.
    "no_twin_to_check": ("/data/clinic-synthtwin/clinic-twin.csv",),
    "checks_out_of_memory": ("/data/clinic.csv",),
    "checks_report_over_an_input": ("/data/clinic-synthtwin/clinic-twin-checks.txt",),
    # ...and, from lane TT's repair, a name of the twin's folder that
    # leads back to the table (Codex's item 1): the name, then the table.
    "twin_output_would_replace_the_table": (
        "/data/clinic-synthtwin/clinic-twin.csv",
        "/data/clinic.csv",
    ),
    # ...and the folder's kept answers handed back by themselves only to the
    # file they were given about, read as they were (Codex's items 3 and 4):
    # given about another file, bound to none, or under another option.
    "twin_answers_about_another_table": (
        "/data/reports/clinic-questions.json",
        "/data/reports",
    ),
    "twin_answers_not_bound": ("/data/reports/clinic-questions.json",),
    # ...and a twin's own folder this computer will not let it make (Codex's
    # item 8): the folder's path.
    "twin_folder_not_made": ("/data/clinic-synthtwin",),
    "twin_answers_read_otherwise": (
        "/data/reports/clinic-questions.json",
        "--missing-value",
        "given once",
        "given 0 times",
    ),
    # Checking a written file against a description (plan P3-D1). The
    # first two belong to the command, the third to the machine. The
    # source noun in the second is one of the two written out in
    # errors.py beside `QUALITY_WORDS`, never a value out of a file: on
    # this path the measured file may not be the reader's own table and
    # a refusal travels as freely as a report does.
    # THE ONE FILE A PERSON IS MEANT TO EDIT (amendment A-P4-58). Every
    # other refusal about a synthtwin file says "make it again",
    # because a hand-edited description is a corrupted one. These four
    # are the opposite: the questions file is written blank and handed
    # over precisely so somebody types in it, so each of them says what
    # to type and where, and none of them suggests that editing it was
    # the mistake.
    "answers_file_is_not_one": ("/data/clinic-profile.json",),
    "answers_entry_is_not_a_question": ("asked[3]",),
    "answers_entry_names_no_column": ("checklist[7]",),
    "answers_entry_offers_nothing": ("asked[2]", "dose"),
    "answers_names_one_key_twice": ("/data/clinic-questions.json", "column"),
    # THE ANSWERS FILE'S OWN MESSAGES (lane EZ-a, plan P4-D479): raised by
    # `contract.load_answers` alone, each naming the answers file, never
    # the description, and asking for the same command again; and the
    # plain-text answers file's, each naming a line and the column it
    # names, never an answer written there.
    "answers_file_missing": ("/data/clinic-questions.json",),
    "answers_path_is_a_folder": ("/data",),
    "answers_not_text": ("/data/clinic-questions.json",),
    "answers_out_of_memory": ("/data/clinic-questions.json",),
    "answers_file_unreadable": ("/data/clinic-questions.json", "permission denied"),
    "answers_not_json": ("/data/clinic-questions.json", 127, 22, True),
    "answers_nested_too_deeply": ("/data/clinic-questions.json", 64),
    "answers_number_too_long": ("/data/clinic-questions.json", 4096),
    "answers_text_without_questions": ("/data/answers.txt", "/data/clinic-questions.json"),
    "answers_line_not_understood": ("/data/answers.txt", 3),
    "answers_line_names_nothing": ("/data/answers.txt", 4, "weigth"),
    "answers_line_asks_twice": ("/data/answers.txt", 5, "visit_code", ["question 2", "question 3"]),
    "answers_line_answers_again": ("/data/answers.txt", 6, "weight", 2),
    "answers_line_not_offered": ("/data/answers.txt", 7, "weight", ["no", "yes"]),
    # ...and the numbers the screen prints, which a text file reads back for
    # a question about the file alone (lane EZ-a's second repair): a number
    # before a column, a number alone for a column's question or naming no
    # open question; and a column named with other capitals.
    "answers_line_number_alone": ("/data/answers.txt", 8, 7, "dx_code"),
    "answers_line_numbered": ("/data/answers.txt", 9, 7, "dx_code"),
    "answers_line_number_not_there": ("/data/answers.txt", 10, 7),
    "answers_line_capitals": ("/data/answers.txt", 11, "Weight", ["weight"]),
    # PEOPLE COUNTED TOGETHER (lane EZ-a, plan P4-D479): the cause, the
    # count in people and `--person`.
    "people_counted_together": (20000, 1, ["clinician_id", "subject_id"]),
    # THE PAIR THE FILE MAY NOT CARRY (review of stage 3, floor item 1).
    # An answer that changes how the file is READ gives the file's own
    # column names to different columns, so a declaration made by name
    # lands on one the person was not looking at. It names the question,
    # the columns, the two runs to do it in, and the option that is the
    # shortest way there (plan P4-D746).
    "answers_change_the_reading_and_name_columns": (
        "/data/clinic-questions.json",
        [asking.FIRST_ROW_SUBJECT],
        ["dose"],
        "--first-row names",
    ),
    # Said BEFORE anything is written, where a link or a name of the
    # person's own stands where the questions file goes (review item
    # L17b-R1-1). The noun is one of the three written out in errors.py
    # beside `INPUT_DESCRIPTION`, never a value out of a file.
    "questions_would_replace_a_file": (
        "/data/clinic-questions.json",
        errors.INPUT_TABLE,
    ),
    "answers_answer_is_not_offered": (
        "/data/clinic-questions.json",
        "dose",
        "codes",
        ["measurement", "code", "identifier"],
    ),
    "quality_target_already_there": ("/data/clinic-twin-quality.txt",),
    "output_would_replace_an_input": (
        "/data/clinic-profile.json",
        "description",
    ),
    "quality_out_of_memory": ("/data/clinic-profile.json",),
    # The G12-infeasible refusal plan P3-D6 names (review item
    # P3-V7-F7). Its first argument is one of the four names method G12
    # fixes, and its second is a POSITION -- the path the person typed
    # -- for the reason the three above it take positions: on this path
    # the measured file may not be the reader's own table. Nothing out
    # of any file can reach this sentence, and it is the same sentence
    # whatever the file holds, because the trouble is in the
    # description.
    "no_twin_of_this_description_exists": (
        errors.REFUSAL_DOMAIN_TOO_SMALL,
        "/data/checked.csv",
    ),
    # The publication guard's one refusal (plan P2-D2, review item
    # P2-C1-F3). Its argument is the PLACE in the description, written
    # from the guard's own path steps: no key of the document and no
    # value of the table reaches it, because the run is stopping
    # precisely because synthtwin cannot account for the text that
    # stood there.
    "publication_guard_stopped": ("publication_notes[].note",),
    # The two refusals of the column declarations plan P4-D19 added.
    # The first takes the COLUMN NAME the person typed on the command
    # line -- theirs already, and the whole subject of the sentence,
    # since the trouble is that they named it twice. The second takes
    # nothing at all: a run ended at a question has no particulars, and
    # the same words are owed to everybody who ends one.
    "column_declared_twice": ("record_code",),
    # The refusal of the FOURTH declaration beside a declaration that
    # would silence it (plan P4-D26). It takes the column name the
    # person typed and the OTHER option they typed it with -- both
    # already theirs, and both needed, because the sentence has to say
    # which pair it is refusing and there are two such pairs.
    "comma_declaration_would_be_ignored": ("weight", "--code"),
    # -- 3b.R4 (P4-D384): `--date-count` naming a system that is not one of
    # the twelve is refused before the table is opened, and it takes what
    # the person typed, theirs already; a column so named whose cells did
    # not read as such dates is told so after the run, for the comma
    # declaration's reason, with the system -- and that it is held, on
    # every table (plan P4-D406), so the role it read no longer travels.
    "date_count_system_not_supported": ("excel-2000",),
    "the_date_count_declaration_did_not_reach": ("visit_day", "excel-1900"),
    # NOT a refusal: the loud remark for a declaration that was
    # accepted and then could not be honoured, because the column's
    # role was not known until the table had been read (R-P4-52). It
    # takes the column name the person typed and the role synthtwin
    # read it as -- the second is synthtwin's own word and is the
    # whole reason the sentence is worth printing.
    "the_comma_declaration_did_not_reach": ("price", "free_text"),
    # ...and `--twelve-hour` on a column that is no unmarked clock
    # (landing T1, plan P4-D370): the same notice, for the same reason.
    "the_twelve_hour_declaration_did_not_reach": ("seen_at", "count"),
    # ...and the one it was honoured on, whose written clock was pooled
    # (the T1 review's item 9): told so, rather than told to drop it.
    "the_twelve_hour_style_was_held_back": ("seen_at",),
    # ...and a layout column read in part, which the partial reader takes
    # on the 24-hour clock alone (the Codex review of landing I3a, item 2).
    "the_twelve_hour_declaration_did_not_reach_in_part": ("seen_at",),
    # ...and a `clock-figures` answer whose times, each fraction of a
    # second written as noughts, would be spelled as a value the table
    # reads as no value (lane TR, plan P4-D473; Codex's review, item 2):
    # not a refusal and not a hold, the column is read as it was before
    # the answer. It takes the column name the questions file gave, which
    # is the person's own, and names no value.
    "the_clock_figures_answer_was_not_taken": ("chart_time",),
    # ...and `--century` (landing R2a, plan P4-D383): a value that is not
    # a column's name, an equals sign and a year question Q5 offers is
    # refused before the table is opened, and it takes what the person
    # typed, which is theirs already; a column it names that is read with
    # no two-figure year is told so after the run, for the comma
    # declaration's reason, with the role synthtwin read it as.
    "century_not_supported": ("birth_date=1950",),
    "the_century_declaration_did_not_reach": ("birth_date", "free_text"),
    # ...and `--date-column` (landing R2c, question Q6): a column fewer than
    # half of whose values read as dates, said and not refused.
    "the_dates_declaration_did_not_reach": ("visit_date", "free_text"),
    # ...and one that reads as dates and is hidden: the reason it is, never that it does not read so (plan P4-D653).
    "the_dates_declared_are_hidden": ("visit_date", "too few people share some of them"),
    # Also not a refusal: an ANSWER to a question can create the pair
    # the flags refuse, and the answer is the newer statement, so the
    # comma declaration is dropped rather than the run stopped. It
    # takes the column name alone: which of the two other declarations
    # the answer made is not what the person needs to be told, and the
    # sentence says what was done and how to undo it.
    "the_comma_declaration_was_answered_away": ("account",),
    # The refusal of a declared VALUE whose number depends on which
    # grammar reads it, beside `--decimal-comma` (R-P4-54). It takes
    # the spelling the person typed and the option they typed it with:
    # both are already theirs, and the sentence has to name which of
    # the two value options it is refusing, because they mean opposite
    # things and the advice differs by neither.
    "a_declared_value_reads_two_ways": ("1,234", "--missing-value"),
    "the_questions_were_not_finished": (),
    # Not a refusal: an answer about a column's codes (plan P4-D381)
    # found none in the table the run opened. It takes the column name
    # the questions file gave, which is the person's own.
    "the_date_codes_answer_reached_nothing": ("seen_at",),
    # Not a refusal either: such an answer left words typed the other
    # way as they were, where the column's codes no longer look as the
    # question described them (the Codex review of lane R1, item 5). The
    # column name, the option and how many words, never a word.
    "the_date_codes_answer_left_typed_words": ("seen_at", "--missing-value", 1),
    # Two entries of one questions file answering one column's codes
    # both ways (the Codex review of lane R1, item 8): the path and the
    # column name, both the person's own.
    "one_column_answered_both_ways": ("/data/clinic-questions.json", "seen_at"),
    # ...and the same of one measurement of a long table asked on its own
    # (lane IN-4c, plan P4-D514): the path, the value column and the
    # measurement, a level the description publishes, never a value.
    "measurement_answered_both_ways": ("/data/clinic-questions.json", "value", "BP"),
    # An entry of those measurements that lost its measurement's name:
    # its place in the file, as an entry naming no column is told.
    "answers_measurement_names_none": ("measurements_asked[2]",),
    # ...and the refusal of two such answers that make one spelling a
    # value and "no value" at once. It takes the file's path and the
    # clashing pair as `taxonomy.contradictory_declarations` words it.
    "answered_codes_contradict_each_other": (
        "clinic-questions.json",
        "--keep-value UNK and --missing-value UNK",
    ),
}


# One entry is APPENDED to a refusal that already says what happened and
# what to do: profile.py builds `f"{trouble} {nothing_was_written(...)}"`.
# Its job is to describe the disk afterwards, and after a stop that
# published nothing and left nothing behind, it has -- rightly -- nothing
# to ask of the reader. The instruction is in the sentence it joins, so
# the actionable-wording rule is checked there, not here. Every other
# rule below still applies to it.
#
# `rollback_failed` used to sit here too, on the same reasoning, and its
# exemption is now stale: the rewritten wording ends "Check each one
# before you use it, and finish by hand what synthtwin could not", in
# every form the code can produce. A stale exemption is a hole waiting
# for the next message to fall through, so it was taken away rather than
# left standing.
APPENDED = {"nothing_was_written"}


def _builders() -> "dict[str, object]":
    """Every function in the catalog that builds a MESSAGE.

    A builder is recognised by what it returns and not by a list of
    names kept beside it: `errors` also holds `shape_refusal`, which
    builds a refusal OBJECT carrying which of the reader's shape
    refusals it is (review item P3-V4-F3), and a name list would have
    had to grow by hand for it and for the next one. The rules below are
    about the sentence a person reads, so what they govern is every
    function that hands one back.
    """
    found = {}
    for name, value in vars(errors).items():
        if name.startswith("_") or not inspect.isfunction(value):
            continue
        if value.__module__ != errors.__name__:
            continue
        if inspect.signature(value).return_annotation is not str:
            continue
        found[name] = value
    return found


def test_every_builder_in_the_catalog_is_covered_here() -> None:
    assert sorted(_builders()) == sorted(CASES), (
        "every refusal message needs a case in this file: a message with "
        "no test is a message nobody has read"
    )


@pytest.mark.parametrize("name", sorted(CASES))
def test_every_message_says_what_happened_and_what_to_do(name: str) -> None:
    message = _builders()[name](*CASES[name])
    assert isinstance(message, str)
    assert len(message) > 40, f"{name} is too short to explain anything"
    opening = message.split(" ")[0]
    assert (
        message[0].isupper()
        or opening == "synthtwin"
        or not message[0].isalpha()
    ), f"{name} should read as a sentence, not a fragment: {message!r}"
    assert message.rstrip().endswith((".", "!")), f"{name} is not a sentence"
    if name in APPENDED:
        # An appended message follows a complete sentence, so it has to
        # open one of its own. The general check above lets a message
        # start with a non-letter; one that lands mid-paragraph may not.
        assert message[0].isupper() or opening == "synthtwin", (
            f"{name} is appended to a refusal, so it must open a new "
            f"sentence rather than trail off the last one: {message!r}"
        )
    # Something the reader can do next. Every message must contain at
    # least one instruction, not only a diagnosis.
    actionable = (
        "Please",
        "please",
        "Check",
        "check",
        "Fix",
        "fix",
        "Create",
        "Add",
        "Rename",
        "Restore",
        "Open",
        "Close",
        "Make sure",
        "make sure",
        "open it",
        "Give a",
        "run the command again",
        # The same instruction opening a sentence, as "Check"/"check"
        # and "Make sure"/"make sure" are already paired above. A
        # message carrying no instruction at all still falls through
        # every entry here and fails.
        "Run the command again",
        "try again",
        "use that path",
        # The instruction a refusal about the DESCRIPTION gives, which
        # is not "fix your file": nothing done to the measured file
        # helps, so what the reader is told to do is describe the table
        # again (review item P3-V7-F7).
        "Describe the table again",
    )
    if name not in APPENDED:
        assert any(hint in message for hint in actionable), (
            f"{name} tells the reader what went wrong but not what to do "
            f"next: {message!r}"
        )


@pytest.mark.parametrize("name", sorted(CASES))
def test_no_message_speaks_in_jargon(name: str) -> None:
    message = _builders()[name](*CASES[name])
    for word in (
        "traceback",
        "exception",
        "stderr",
        "utf-8 codec",
        "None",
        "null",
        "dtype",
        "parse error",
        "invalid input",
    ):
        assert word not in message, (
            f"{name} uses '{word}', which is programmer's language"
        )


def test_the_catalog_is_reachable_from_the_code_that_raises_it() -> None:
    # A message nobody raises is dead weight that reads like a promise.
    # Every builder must be named in the source of a module that raises
    # ProfileError.
    #
    # WHAT THIS PROVES AND WHAT IT DOES NOT (review item P3-V4-F10).
    # This is a SOURCE SEARCH, and a source search settles a necessary
    # condition and nothing more: a builder no module names cannot be
    # raised, so its absence here is real news. The converse does not
    # follow, and the plan asks for the converse (P3-D6: "each with
    # exact-shape and reachability tests"). A regression that let a
    # `PermissionError` escape as a traceback would leave the token
    # `errors.file_unreadable(` sitting in `validation.py`, and this
    # would go on passing while the person got a stack trace.
    #
    # So the refusals plan P3-D6 names are DRIVEN below, through the
    # shipped command, at the condition that produces each one. This
    # test keeps its place because it is total over the catalog and the
    # driven battery is not: ninety-odd messages cannot each be reached
    # by a real run in a test suite, and pretending otherwise would be a
    # worse claim than the honest small one.
    root = pathlib.Path(errors.__file__).parent
    sources = "\n".join(
        path.read_text(encoding="utf-8")
        for path in sorted(root.glob("*.py"))
        if path.name != "errors.py"
    )
    unused = [name for name in CASES if f"errors.{name}(" not in sources]
    assert not unused, (
        f"these messages are never raised by any code path: {unused}. "
        "Either raise them where they belong or delete them."
    )


def test_ragged_row_message_names_positions_as_data_rows() -> None:
    message = errors.ragged_rows("/t.csv", 4, [(2, 3)], 1)
    assert "row 2 has 3" in message
    assert "counted after the first row" in message, (
        "a file line number can land in the middle of a quoted value, so "
        "the message has to say which numbering it means"
    )


CHECKED_FILE_FORMS = (
    "checked_file_readers_disagree_about_a_name",
    "checked_file_readers_disagree_about_a_value",
    "checked_file_unreadable_as_csv",
)


@pytest.mark.parametrize("name", CHECKED_FILE_FORMS)
def test_a_checked_file_refusal_takes_positions_and_nothing_else(
    name: str,
) -> None:
    """V9: every refusal reachable from validate names positions.

    The rule is checked at the SIGNATURE, which is where it can be kept:
    a builder that takes only a path and whole numbers has nothing out
    of the file to put in its sentence, whatever anybody writes in it
    later. The profiler's own forms of these three take the name and
    the value beside the position, which is why they are three separate
    builders rather than one with a flag.
    """
    given = CASES[name]
    assert given[0] == "/data/checked.csv"
    for argument in given[1:]:
        assert isinstance(argument, int), (
            f"{name} takes something that is not a position: a refusal "
            f"about a file nobody promised was the reader's may name "
            f"which column and which row, and nothing else"
        )
    message = _builders()[name](*given)
    assert "may not be your own table" in message, (
        f"{name} should say why it is not showing what it found"
    )


# The four refusals of method G12, and what each one's sentence has to
# tell a person who cannot act on the measured file at all.
NO_TWIN_SHAPE = (
    (
        errors.REFUSAL_COUNTS_CONTRADICT,
        "how many of its numbers are zero and how many are negative",
    ),
    (
        errors.REFUSAL_WORDS_EXCEED_LENGTH,
        "hold more words than their own published lengths have room for",
    ),
    (
        errors.REFUSAL_WHOLE_NUMBERS_NEED_ROOM,
        "a length that leaves no room to write one",
    ),
    (
        errors.REFUSAL_DOMAIN_TOO_SMALL,
        "more different values than there are ways to write a value",
    ),
)


@pytest.mark.parametrize(
    "named,trouble", NO_TWIN_SHAPE, ids=[one[0] for one in NO_TWIN_SHAPE]
)
def test_the_no_twin_refusal_says_all_five_things_it_owes(
    named: str, trouble: str
) -> None:
    """EXACT SHAPE, review item P3-V7-F7 and plan P3-D6.

    The tests that existed asserted two fragments -- "cannot be this
    description's twin" and "is valid" -- and the review showed what
    that buys: replacing the whole message with "The description is
    valid, but it cannot be this description's twin." left every one of
    them green while the person lost all the advice. So each of the five
    things the sentence owes is asserted here, one of them different for
    each of the four refusals:

    1. WHICH TWO FACTS collide, in the person's own words. This is the
       only part that differs between the four, and it is the only part
       that says what to change.
    2. That the description is VALID, so nobody goes looking for a
       corrupt file.
    3. That no file can be its twin, so nobody re-runs it on a
       different file.
    4. WHICH file was being checked, named as the person typed it.
    5. BOTH instructions: describe the table again, and -- for the
       reader who was handed the description and holds no table -- ask
       whoever wrote it.
    """
    message = errors.no_twin_of_this_description_exists(
        named, "/data/checked.csv"
    )
    assert trouble in message, (
        f"{named}'s message does not say which two published facts "
        f"collide, which is the only part that tells the reader what to "
        f"change: {message!r}"
    )
    for owed in (
        "The description itself is valid",
        "it was written by synthtwin and it loads",
        "cannot be this description's twin",
        "there is nothing to measure it against",
        "/data/checked.csv",
        "Describe the table again",
        "ask whoever wrote the description",
    ):
        assert owed in message, (
            f"{named}'s message no longer says {owed!r}, so a person who "
            f"reads it is left without that part of what to do: "
            f"{message!r}"
        )


def test_the_no_twin_refusal_is_written_for_every_name_g12_answers(
) -> None:
    """No refusal method G12 can name may be one this message lacks.

    A key missing from the trouble table is a `KeyError` on the way to
    the screen rather than a refusal a person can read, so the two sides
    are compared rather than trusted: every name `validation.refusal_of`
    can answer is a name this message is written for, and every name
    the message is written for is one that function can answer.
    """
    from synthtwin import validation

    answered = {
        validation.REFUSAL_COUNTS_CONTRADICT,
        validation.REFUSAL_WORDS_EXCEED_LENGTH,
        validation.REFUSAL_WHOLE_NUMBERS_NEED_ROOM,
        validation.REFUSAL_DOMAIN_TOO_SMALL,
    }
    assert answered == set(errors.NO_TWIN_TROUBLE), (
        "the refusals validation can name and the refusals this message "
        "is written for have drifted apart"
    )
    source = pathlib.Path(validation.__file__).read_text(encoding="utf-8")
    returned = {
        line.split("return ")[1].strip()
        for line in source.splitlines()
        if line.strip().startswith("return REFUSAL_")
    }
    assert returned == {
        "REFUSAL_COUNTS_CONTRADICT",
        "REFUSAL_WORDS_EXCEED_LENGTH",
        "REFUSAL_WHOLE_NUMBERS_NEED_ROOM",
        "REFUSAL_DOMAIN_TOO_SMALL",
    }, (
        f"a refusal name is returned that this message may not be "
        f"written for: {sorted(returned)}"
    )


def test_the_checked_file_forms_say_no_more_than_the_position() -> None:
    """The quoting forms and the position forms, side by side.

    The profiler's form of each of these carries a spelling out of the
    file; the checking form carries the column number in its place. This
    is the assertion that the second really is the first with the
    spelling taken out, rather than the first under a new name.
    """
    quoting = errors.readers_disagree_about_a_name(
        "/data/checked.csv", 2, "age", "agee"
    )
    position = errors.checked_file_readers_disagree_about_a_name(
        "/data/checked.csv", 2
    )
    assert "age" in quoting and "agee" in quoting
    assert "agee" not in position
    assert "column number 2" in position

    quoting = errors.readers_disagree_about_a_value(
        "/data/checked.csv", 7, "age"
    )
    position = errors.checked_file_readers_disagree_about_a_value(
        "/data/checked.csv", 7, 2
    )
    assert "'age'" in quoting
    assert "'age'" not in position
    assert "row 7" in position and "column number 2" in position

    quoting = errors.unreadable_as_csv("/data/checked.csv", "line 4, saw 9")
    position = errors.checked_file_unreadable_as_csv("/data/checked.csv")
    assert "line 4, saw 9" in quoting
    assert "line 4, saw 9" not in position


def test_out_of_memory_message_carries_the_size_in_megabytes() -> None:
    message = errors.out_of_memory("/t.csv", 4_000_000_000)
    assert "3814 MB" in message


# ---------------------------------------------------------------------
# V9: what may be RAISED from a validate run (review item P3-V2-D-F1)
# ---------------------------------------------------------------------


def _carries_no_text(value: object) -> bool:
    """Whether one argument can hold a string at all, however nested.

    `ragged_rows` is why this is not a flat `isinstance(int)`: it takes
    a LIST of (row number, value count) pairs, and a list of whole
    numbers is as incapable of carrying a spelling as a whole number is.
    """
    if isinstance(value, bool):
        return False
    if isinstance(value, int):
        return True
    if isinstance(value, (list, tuple)):
        for item in value:
            if not _carries_no_text(item):
                return False
        return True
    return False


def _names_positions_only(name: str) -> bool:
    """Whether this builder's own arguments can carry a measured string.

    THE RULE IS CHECKED AT THE SIGNATURE, which is where it can be kept:
    a builder whose arguments are a path and whole numbers has nothing
    out of the file to put in its sentence, whatever anybody writes into
    it later. The path is the one the person typed on the command line
    and is theirs already (V9's own reading). Driven from the catalog
    above, so a builder added to `errors.py` is inside this rule the day
    it is added and cannot be left out of a list somebody maintains by
    hand.
    """
    given = CASES[name]
    if not given:
        return True
    if not isinstance(given[0], str):
        return _carries_no_text(given[0]) and all(
            _carries_no_text(argument) for argument in given[1:]
        )
    for argument in given[1:]:
        if not _carries_no_text(argument):
            return False
    return True


def test_no_refusal_that_can_quote_the_file_is_reachable_from_measure(
    tmp_path: pathlib.Path,
) -> None:
    """V9: every refusal reachable from validate names positions.

    REVIEW ITEM P3-V2-D-F1, AND THE TEST WHOSE ABSENCE LET IT THROUGH.
    Round 1 repaired two header faults by settling them before the
    reader is called, and the test written for that repair checked the
    SIGNATURES of three builders named by hand. Nothing asked the only
    question that matters -- which builders a validate run can actually
    reach -- so two files walked straight past the pre-check into the
    reader's own repeated-name refusal, which QUOTES the repeated name,
    and printed a string out of the measured file on the screen.

    So this drives the whole catalog: every builder in it is wrapped,
    `validation.measure` is run over a battery of hostile files, and
    every builder that fired has to be one whose own arguments cannot
    carry a spelling out of the file. The battery is not a proof of
    absence and does not claim to be; what it is is the question being
    asked at all, of every builder there is, in the shape that turns red
    the day one of them starts being reachable.
    """
    import fixtures
    from synthtwin import contract, profile, reading, taxonomy, validation

    table = fixtures.rows_to_csv(
        ["reading", "region"],
        [
            [f"{index + 1}", fixtures.REGIONS[index % 4]]
            for index in range(40)
        ],
    )
    written = fixtures.write(tmp_path, "table.csv", table)
    read = reading.read_table(str(written))
    document = profile.build_document(read, taxonomy.Settings(), [])
    described = contract.load_profile(
        str(fixtures.write_profile(tmp_path, "t-profile.json", document))
    )

    marker = "zzmarkerzz"
    hostile = {
        "twin": table,
        "duplicate-names": f"{marker},{marker}\n1,2\n3,4\n",
        "blank-first-line": f"\n{marker},{marker}\n1,2\n3,4\n",
        "quoted-newline-name": f'"{marker}\nx","{marker}\nx"\n1,2\n3,4\n',
        "blank-name": "\n,x\n1,2\n3,4\n",
        "header-only": "reading,region\n",
        "header-and-blank-lines": "reading,region\n\n\n",
        "one-newline": "\n",
        "no-bytes": "",
        "spaces": "   \n",
        "unclosed-quote": 'reading,region\n1,"unclosed\n',
        "ragged": "reading,region\n1,north,extra\n2,south\n",
        "one-column": "reading\n1\n2\n",
        "extra-column": "reading,region,extra\n1,north,x\n2,south,y\n",
        "carriage-returns": "reading,region\r\n1,north\r\n",
        "carriage-only": "reading,region\r1,north\r",
        "byte-order-mark": "﻿reading,region\n1,north\n",
        "blank-line-inside": "reading\n1\n\n2\n",
        "long-field": "reading,region\n" + "1" * 200 + ",north\n",
    }

    fired: set[str] = set()
    builders = _builders()
    for name in sorted(CASES):
        setattr(errors, name, _recording(builders[name], name, fired))
    try:
        for label in sorted(hostile):
            target = tmp_path / f"{label}.csv"
            target.write_text(hostile[label], encoding="utf-8", newline="")
            try:
                validation.measure(described, str(target))
            except errors.ProfileError:
                pass
    finally:
        for name in sorted(CASES):
            setattr(errors, name, builders[name])

    assert fired, (
        "no refusal fired at all, so this battery proved nothing -- a "
        "file the reader stops on has to be in it"
    )
    quoting = sorted(name for name in fired if not _names_positions_only(name))
    assert not quoting, (
        "these refusals are reachable from a validate run and their own "
        "arguments can carry a spelling out of the measured file, which "
        f"V9 forbids on a file nobody promised was the reader's: {quoting}"
    )


def _recording(builder, name, fired):
    """One builder, wrapped so that calling it is recorded."""

    def wrapper(*arguments, **keywords):
        fired.add(name)
        return builder(*arguments, **keywords)

    return wrapper


# ---------------------------------------------------------------------
# P3-D6's reachability half, driven (review item P3-V4-F10)
# ---------------------------------------------------------------------
#
# THE DEFECT THIS CLOSES. The plan requires the validate-side additions
# to this catalog to have "exact-shape AND reachability tests". The
# exact-shape half is above. The reachability half was
# `test_the_catalog_is_reachable_from_the_code_that_raises_it`, which
# searches source text -- so a refusal whose raise site had stopped
# being reached would pass it with the token still in the file, and the
# person would meet a traceback instead of a sentence.
#
# Each case below builds the condition and runs the SHIPPED COMMAND at
# it. Three things are asserted of every one: the named builder fired,
# the command returned the refusal code rather than raising, and the
# sentence reached the screen. An escaping exception fails the second;
# a message composed but never printed fails the third.


def _builders_recording(fired: "set[str]") -> "dict[str, object]":
    """Wrap every builder in the catalog so that calling it is recorded."""
    import synthtwin.errors as module

    builders = _builders()
    for name, builder in builders.items():
        setattr(module, name, _recording(builder, name, fired))
    return builders


def _put_the_builders_back(builders: "dict[str, object]") -> None:
    import synthtwin.errors as module

    for name, builder in builders.items():
        setattr(module, name, builder)


def _a_described_table(folder: "pathlib.Path") -> "pathlib.Path":
    """A real table, described by the real command; returns the profile."""
    import fixtures
    from synthtwin.cli import main

    # A HUNDRED ROWS AND NOT FORTY-EIGHT (plan P4-D341). The command
    # refuses a table under the population floor and writes nothing, so
    # a helper that describes one describes no table at all. The number
    # is derived from the rule -- `parsing.POPULATION_FLOOR` is the
    # smallest population the command describes -- and not copied off a
    # run: what this helper needs is a described table, and the
    # smallest one the command makes is the cheapest.
    rows = [
        [fixtures.REGIONS[index % 4], f"{index % 7}"]
        for index in range(parsing.POPULATION_FLOOR)
    ]
    table = fixtures.write(
        folder, "clinic.csv", fixtures.rows_to_csv(["region", "visits"], rows)
    )
    assert main(["profile", f"{table}"]) == 0
    return folder / "clinic-profile.json"


def _with_a_twin(folder: "pathlib.Path") -> "pathlib.Path":
    from synthtwin.cli import main

    description = _a_described_table(folder)
    assert main(["generate", f"{description}"]) == 0
    return description


# ---------------------------------------------------------------------
# A FILE THIS HOST WILL NOT LET SYNTHTWIN READ (review item P3-V4-F10,
# round 5 item 10)
# ---------------------------------------------------------------------
#
# WHY THIS IS NOT ONE LINE OF CODE. `os.chmod(path, 0)` is the POSIX
# spelling of "nobody may read this", and for one round it was the whole
# of this condition, guarded by `os.geteuid() == 0` -- a function
# Windows does not have. Every Windows cell of the governed matrix (the
# `tests` job of `.github/workflows/ci.yml`) therefore ended in an
# AttributeError before it proved anything, and the charter requires CI
# green before a merge. Guarding the guard with `sys.platform` would
# have swapped the error for a skip, which is the same defect wearing a
# different coat: this refusal exists for the person whose file cannot
# be read, and Windows is where that most often happens -- the file is
# open in another program. A proof that steps aside on the platform it
# is most needed on proves nothing there.
#
# So the condition is written once per platform, in the mechanism that
# platform actually has, and EVERY mechanism IS CHECKED before the
# command is run: the file has to still be there and has to refuse to
# open. A mechanism that fails that check is undone and not used; if no
# mechanism on this host achieves it, the case fails and names the host,
# rather than passing or skipping. The one configuration in which no
# mechanism can exist is named in `_a_file_that_will_not_open`.


def _present_but_will_not_open(place: pathlib.Path) -> bool:
    """Whether ``place`` is still there and still refuses to be read.

    BOTH HALVES MATTER. `validation.measure` asks three questions in
    order -- is anything there, is it a folder, do its bytes come back
    -- and only the third produces `file_unreadable`. A mechanism that
    makes the file disappear, or that stops the filesystem answering
    about it at all (which is what `Path.exists` reports), would drive
    the command to `file_missing` instead: a different refusal, reached
    for a different reason, with this case none the wiser. So the
    witness is checked against the same two questions the product asks
    before the one it is here to prove.
    """
    if not place.exists():
        return False
    try:
        place.read_bytes()
    except OSError:
        return True
    return False


def _mode_bits_forbid_everybody(place: pathlib.Path) -> "object | None":
    """POSIX: take every read permission off the file.

    This is the mechanism the person meets as "permission denied", and
    it is the one the ordinary CI accounts (`runner` on the hosted
    Linux and macOS images) can produce. It does nothing for a
    superuser, who reads a file whose mode bits forbid everybody; the
    caller checks, so that configuration is named rather than passed.
    """
    was = stat.S_IMODE(place.stat().st_mode)
    os.chmod(place, 0)

    def undo() -> None:
        os.chmod(place, was)

    return undo


def _a_lock_over_every_byte(place: pathlib.Path) -> "object | None":
    """Windows: lock the whole file against every other handle.

    THE REAL WINDOWS CONDITION, not a translation of the POSIX one.
    `chmod` on Windows moves the read-only attribute and nothing else,
    so the file stays perfectly readable and the POSIX mechanism proves
    nothing there. What actually stops a Windows user reading their own
    file is another program holding it: locks on Windows are mandatory,
    and a read of a locked region through any other handle fails with a
    permission error -- which is the exception `validation.measure`
    turns into this refusal.

    The lock is taken through the C runtime's own call (`msvcrt`, a
    standard-library module that exists only on Windows), over the
    file's whole length from byte zero, and it is released and the
    handle closed by the undo -- both because the case must leave the
    folder as it found it and because Windows will not delete a file
    with an open handle on it, which would strand the temporary folder.

    The handle is opened in BINARY read-write mode: `msvcrt.locking`
    needs a descriptor that may write, and a binary handle translates
    no byte on its way anywhere, which is what the suite's own
    line-ending rule asks of every handle it opens.
    """
    try:
        import msvcrt
    except ImportError:  # pragma: no cover -- not a Windows host
        return None

    size = place.stat().st_size
    if size == 0:
        return None
    # A context manager is exactly what this must not be: the lock has
    # to outlive this call, because it is held while the command runs,
    # and the undo below is what closes the handle.
    handle = open(place, "r+b")  # noqa: SIM115 -- outlives this call
    try:
        os.lseek(handle.fileno(), 0, os.SEEK_SET)
        msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, size)
    except OSError:
        handle.close()
        return None

    def undo() -> None:
        try:
            os.lseek(handle.fileno(), 0, os.SEEK_SET)
            msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, size)
        except OSError:
            pass
        finally:
            handle.close()

    return undo


def _an_open_handle_that_shares_nothing(
    place: pathlib.Path,
) -> "object | None":
    """Windows, second mechanism: hold the file open sharing nothing.

    A file opened with no sharing cannot be opened again by anybody,
    which is the sharing violation a Windows user meets as "the file is
    in use by another program". It is second rather than first because
    it is the more invasive of the two: a handle that shares nothing
    also refuses the open that `stat` would like to make, and the
    product asks `Path.exists` before it reads. Modern CPython answers
    `stat` from the directory entry when the file cannot be opened, so
    this should still leave a file that is present and unreadable -- and
    `_present_but_will_not_open` is what settles whether it does on the
    host in front of us, rather than this comment.
    """
    try:
        import _winapi
    except ImportError:  # pragma: no cover -- not a Windows host
        return None

    generic_read = 0x80000000
    share_nothing = 0
    open_existing = 3
    try:
        handle = _winapi.CreateFile(
            f"{place}", generic_read, share_nothing, 0, open_existing, 0, 0
        )
    except OSError:
        return None

    def undo() -> None:
        _winapi.CloseHandle(handle)

    return undo


def _mechanisms_on_this_host() -> "tuple[object, ...]":
    """Every way THIS platform has of taking a read away.

    Windows gets both of its own, in the order that disturbs the file
    least first. POSIX gets the one it has. A platform nobody has
    written a mechanism for gets none, and the caller says so by name.
    """
    if os.name == "nt":
        return (_a_lock_over_every_byte, _an_open_handle_that_shares_nothing)
    return (_mode_bits_forbid_everybody,)


def _a_file_that_will_not_open(place: pathlib.Path) -> "object":
    """Make ``place`` refuse to be read here, and hand back the undo.

    Guarantees:

    - The file is present and refuses to open when this returns; that
      is checked, not assumed, whatever mechanism achieved it.
    - The returned callable puts the file back exactly as it was.
    - It SKIPS in exactly one configuration -- a POSIX superuser, who
      reads a file whose mode bits forbid everybody, and for whom this
      platform's other mechanisms (advisory locks) do not stop a read
      either. No governed CI cell is one: the hosted Linux and macOS
      images run the suite as an ordinary account, and the Windows
      cells do not take this branch at all.
    - On every other host it either produces the condition or FAILS.
      A file nobody can read is what this refusal is for, so a host
      where the case cannot be built is news about the case, and news
      is not something to skip past.
    """
    for mechanism in _mechanisms_on_this_host():
        undo = mechanism(place)
        if undo is None:
            continue
        if _present_but_will_not_open(place):
            return undo
        undo()  # type: ignore[operator]
    if os.name != "nt" and os.geteuid() == 0:
        pytest.skip(
            "this account is a POSIX superuser, which reads a file whose "
            "mode bits forbid everybody; no CI cell runs as one"
        )
    pytest.fail(
        f"no mechanism this file knows about made {place.name} refuse to "
        f"be read on this host (os.name={os.name!r}), so the refusal for "
        f"a file that cannot be read has no reachability proof here. "
        f"Write the mechanism this platform has and add it to "
        f"_mechanisms_on_this_host; do not skip the case, because the "
        f"person whose file will not open is on this platform too"
    )


# One entry per refusal plan P3-D6 names for the validate path: the
# builder that must fire, a phrase of its sentence that must reach the
# screen, and the condition, built in a folder of the case's own. Each
# builder is handed an `undo` stack for whatever it has to put back
# afterwards -- a locked file has to be unlocked and a mode restored
# before the temporary folder can be swept up, and on Windows a file
# with a handle still on it cannot be deleted at all.
def _missing_measured_file(folder, description, undo):
    return ["validate", f"{description}", "--twin", f"{folder / 'gone.csv'}"]


def _measured_file_is_a_folder(folder, description, undo):
    (folder / "a-folder").mkdir()
    return ["validate", f"{description}", "--twin", f"{folder / 'a-folder'}"]


def _measured_file_cannot_be_read(folder, description, undo):
    twin = folder / "clinic-twin.csv"
    undo.callback(_a_file_that_will_not_open(twin))
    return ["validate", f"{description}"]


def _measured_file_holds_a_field_too_long(folder, description, undo):
    import fixtures

    bad = fixtures.write(
        folder, "wide.csv", "region,visits\n" + "a" * 20_000_000 + ",1\n"
    )
    return ["validate", f"{description}", "--twin", f"{bad}"]


def _measured_file_is_not_text_a_reader_can_take(folder, description, undo):
    target = folder / "binary.csv"
    target.write_bytes(b"region,visits\n\x00\x01\x02,1\n")
    return ["validate", f"{description}", "--twin", f"{target}"]


def _the_report_is_already_there(folder, description, undo):
    from synthtwin.cli import main

    assert main(["validate", f"{description}"]) == 0
    return ["validate", f"{description}"]


def _a_second_name_for(target, source):
    """Give `target` a second name for `source`, and return `target`.

    A symbolic link is the ordinary route. On Windows it is also a
    reparse point, so the locality gate refuses the run for holding a
    link before the transaction is ever asked whether the output would
    replace an input -- and this refusal, which the catalog claims is
    reachable, is not reached by that route there.

    A hard link is a second directory entry for one file and carries no
    reparse point, so it reaches the question on every platform. The
    catalog's reachability claim is therefore true on Windows too, which
    it was not until CI first ran these cells on 2026-08-18.
    """
    if sys.platform == "win32":
        os.link(source, target)
    else:
        target.symlink_to(source)
    return target


def _the_report_would_land_on_the_description(folder, description, undo):
    report = folder / "clinic-twin-quality.txt"
    report.unlink(missing_ok=True)
    _a_second_name_for(report, description)
    return ["validate", f"{description}", "--replace"]


def _the_report_would_land_on_the_measured_file(folder, description, undo):
    report = folder / "clinic-twin-quality.txt"
    report.unlink(missing_ok=True)
    _a_second_name_for(report, folder / "clinic-twin.csv")
    return ["validate", f"{description}", "--replace"]


def _the_description_no_file_can_be_the_twin_of(folder, description, undo):
    """A description of the shipped producer's own that G12 refuses.

    REVIEW ITEM P3-V7-F7. Twenty-six values of one character each,
    outside the code alphabet, so the column publishes twenty-six
    different values where twenty-five such values exist to be written.
    Every part of this is the real product: the table is written here,
    `synthtwin profile` describes it, the description loads, and the
    walk of method G9.4 must run out on it. So the condition is one a
    person can reach, and not a document a test edited.
    """
    import fixtures
    from synthtwin.cli import main

    # EACH VALUE ON SEVERAL ROWS, SO THE TABLE CLEARS THE POPULATION
    # FLOOR (plan P4-D341). The condition this fixture needs is a
    # property of the COLUMN -- twenty-six different values where the
    # code alphabet can write twenty-five -- and not of the row count,
    # so the rows are raised until the command describes the table at
    # all and the property is left exactly as it was. The copies are
    # derived: enough of them for `parsing.POPULATION_FLOOR` rows, which
    # is four at a hundred. No value reaches the floor of eleven either
    # way, so the description is the one this fixture had before.
    values = [chr(0x100 + 2 * index) for index in range(26)]
    copies = -(-parsing.POPULATION_FLOOR // len(values))
    table = fixtures.write(
        folder,
        "note.csv",
        fixtures.rows_to_csv(
            ["note"],
            [[value] for value in values for _each in range(copies)],
        ),
    )
    assert main(["profile", f"{table}"]) == 0
    ordinary = fixtures.write(folder, "any.csv", "note\nx\n")
    return [
        "validate",
        f"{folder / 'note-profile.json'}",
        "--twin",
        f"{ordinary}",
    ]


DRIVEN = (
    ("file_missing", "There is no file at", False, _missing_measured_file),
    ("path_is_a_folder", "is a folder", False, _measured_file_is_a_folder),
    (
        "file_unreadable",
        "could not be opened",
        True,
        _measured_file_cannot_be_read,
    ),
    (
        "field_too_long",
        "more text than synthtwin will read in a single value",
        True,
        _measured_file_holds_a_field_too_long,
    ),
    (
        "looks_like_utf16",
        "it contains the zero bytes those formats use",
        True,
        _measured_file_is_not_text_a_reader_can_take,
    ),
    (
        "quality_target_already_there",
        "something is already at the name it would write",
        True,
        _the_report_is_already_there,
    ),
    (
        "output_would_replace_an_input",
        "would have replaced",
        True,
        _the_report_would_land_on_the_description,
    ),
    (
        "output_would_replace_an_input",
        "would have replaced",
        True,
        _the_report_would_land_on_the_measured_file,
    ),
    (
        "no_twin_of_this_description_exists",
        "it cannot be this description's twin",
        False,
        _the_description_no_file_can_be_the_twin_of,
    ),
)


# EVERY CASE ON THIS COMPUTER AND ON A SMALL ONE (lane CIFIX2). The start
# check weighs a run against the memory `computer.installed_memory` reads,
# so a refusal it puts first is a fact of the host: release 39's battery
# passed on a 24 GB laptop and on Windows (whose memory is not read) and
# failed on GitHub's 16 GB Linux and 7 GB Mac machines, where a checked
# file holding one value past the reader's limit was weighed as too large
# before the reader could refuse the value. Each case runs its condition
# twice, each in a folder of its own: on the memory this computer has, and
# on a computer of 4 GB, smaller than any machine CI runs on and than the
# 8 GB the owner names as standard.
COMPUTERS = (("this-computer", None), ("4GB", 4 * 1024**3))


@pytest.mark.parametrize(
    "name,phrase,needs_a_twin,build",
    DRIVEN,
    ids=[f"{name}-{build.__name__}" for name, _p, _t, build in DRIVEN],
)
def test_a_p3d6_refusal_is_reached_by_running_the_command(
    name: str,
    phrase: str,
    needs_a_twin: bool,
    build: object,
    tmp_path: pathlib.Path,
    capsys: "pytest.CaptureFixture[str]",
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The refusal, produced by the shipped command at a real condition.

    NOTHING HERE ASKS WHAT PLATFORM IT IS ON. Each condition builds
    itself in the mechanism its host has, and says so if it cannot; a
    test body that reached for a POSIX-only call to decide whether to
    run was what stopped the whole Windows matrix executing (round 5
    item 10). Nor does the answer depend on the host's memory: the
    condition is reached as this computer reads its memory and again on
    a computer of 4 GB (`COMPUTERS`).
    """
    from synthtwin import computer
    from synthtwin.cli import main

    for computer_name, memory in COMPUTERS:
        folder = tmp_path / computer_name
        folder.mkdir()
        if memory is not None:
            monkeypatch.setattr(computer, "installed_memory", lambda size=memory: size)
        with contextlib.ExitStack() as undo:
            description = (
                _with_a_twin(folder)
                if needs_a_twin
                else _a_described_table(folder)
            )
            capsys.readouterr()
            fired: set[str] = set()
            builders = _builders_recording(fired)
            try:
                argv = build(folder, description, undo)  # type: ignore[operator]
                code = main(argv)
            finally:
                _put_the_builders_back(builders)
            printed = capsys.readouterr()
        said = printed.out + printed.err
        assert code == 1, (
            f"on {computer_name}, the command returned {code} where 1 is the "
            f"code for a run that could not be made at all. A condition that "
            f"ends in a traceback or in a verdict is not this refusal being "
            f"reached"
        )
        assert name in fired, (
            f"on {computer_name}, {name} did not fire; what did was "
            f"{sorted(fired)}. Either the condition no longer produces this "
            f"refusal -- in which case the catalog's claim that it is "
            f"reachable is what is wrong -- or the condition here has stopped "
            f"being the one it names"
        )
        assert phrase in said, (
            f"on {computer_name}, {name} was composed and no part of it "
            f"reached the person: {said!r}"
        )


def test_the_driven_battery_covers_the_refusals_the_plan_names() -> None:
    """The battery is not allowed to shrink quietly.

    Every builder it drives is one the catalog carries, and the count is
    written down: a case deleted from `DRIVEN` takes a refusal's only
    reachability proof with it, and this is what says so.
    """
    driven = {name for name, _phrase, _twin, _build in DRIVEN}
    unknown = sorted(driven - set(CASES))
    assert not unknown, (
        f"these driven cases name a builder the catalog does not carry: "
        f"{unknown}"
    )
    assert len(DRIVEN) == 9 and len(driven) == 8, (
        f"the driven battery is {len(DRIVEN)} case(s) over {len(driven)} "
        f"refusal(s), and was 9 over 8. A case that leaves takes a "
        f"refusal's only reachability proof with it, so say why in the "
        f"same commit"
    )
    # EVERY REFUSAL PLAN P3-D6 NAMES FOR THE VALIDATE PATH IS HERE, and
    # the one round 7 found missing is named rather than counted (review
    # item P3-V7-F7): a battery whose only guard is a total can lose one
    # case and gain another and go on passing.
    assert "no_twin_of_this_description_exists" in driven, (
        "the G12-infeasible refusal of plan P3-D2 has no reachability "
        "proof again, which is the state review item P3-V7-F7 found"
    )
