"""The start-of-run check (lane SCALE; LANE I4m RULINGS 26 (5)).

Before any hour of work `synthtwin profile`, `generate` and `validate`
weigh what the run will need -- each step's hours and peak memory,
predicted from the table's rows and columns (`synthtwin.sizing`) --
against this computer's installed memory, and STOP before starting where
a step would pass the share of it one step may take, in plain words that
say why and what to do. These cases hold: the prediction against the
lane's measured points (never under a measured peak); the owner's proven
run (2,000,000 rows by 50 columns) let through on an ordinary computer of
8 GB; a table far past it stopped there and let through where the memory
is larger; the glance's estimate of a table's rows and columns from its
opening; and each command's refusal, which writes nothing, beside the run
it leaves unchanged where the memory is enough.
"""

import pathlib

import pytest

import fixtures
from synthtwin import cli, errors, reading, results, sizing
from synthtwin.cli import main

GIB = 1024 ** 3

# THE MEASURED POINTS (lane SCALE's report, dense shape of
# tools/measurements/kpi_inside_scale.py, one process a step on the base of
# the lane, peak resident memory in MiB and wall seconds): (rows, columns,
# step, peak MiB, seconds). The 2,000,000-row points are lane SPEED-2M's
# proof run (report 2), its describe at the 30-second watch's footprint
# and its generate at the guard's one-second sample (4,065 MB), the
# highest each was seen to hold.
MEASURED = (
    (20_000, 50, "profile", 450, 185),
    (20_000, 50, "generate", 144, 55),
    (20_000, 50, "validate", 240, 88),
    (20_000, 50, "checks", 243, 17),
    (100_000, 50, "profile", 817, 903),
    (100_000, 50, "generate", 297, 273),
    (100_000, 50, "validate", 494, 388),
    (100_000, 50, "checks", 539, 36),
    (200_000, 50, "profile", 1423, 1812),
    (200_000, 50, "generate", 640, 545),
    (200_000, 50, "validate", 674, 811),
    (200_000, 50, "checks", 836, 60),
    (500_000, 50, "profile", 1476, 3402),
    (500_000, 50, "generate", 1066, 1410),
    (500_000, 50, "validate", 814, 2168),
    (500_000, 50, "checks", 820, 207),
    (20_000, 150, "profile", 565, 3212),
    (20_000, 150, "generate", 292, 195),
    (20_000, 150, "validate", 430, 368),
    (2_000_000, 50, "profile", 2586, 12866),
    (2_000_000, 50, "generate", 4065, 12493),
    (2_000_000, 50, "validate", 2730, 8977),
    (2_000_000, 50, "checks", 2266, 1121),
)


def _step(name: str) -> sizing.Step:
    for step in sizing.STEPS:
        if step.name == name:
            return step
    raise AssertionError(name)


@pytest.mark.parametrize("rows,columns,name,peak_mib,seconds", MEASURED)
def test_no_measured_peak_is_above_its_prediction(rows, columns, name, peak_mib, seconds):
    need = sizing.need_of(_step(name), rows, columns)
    assert need.peak_bytes >= peak_mib * 1024 * 1024
    # ...and the time is the measured one's order: never under four fifths of it, never past twice and a half it.
    assert 0.8 * seconds <= need.seconds <= 2.5 * seconds


def test_the_prediction_grows_with_the_rows_and_the_columns():
    for step in sizing.STEPS:
        small = sizing.need_of(step, 20_000, 50)
        more_rows = sizing.need_of(step, 2_000_000, 50)
        more_columns = sizing.need_of(step, 20_000, 300)
        assert more_rows.seconds > small.seconds and more_rows.peak_bytes > small.peak_bytes
        assert more_columns.seconds > small.seconds and more_columns.peak_bytes > small.peak_bytes


def test_the_owners_proven_run_fits_an_ordinary_computer_of_eight_gigabytes():
    """2,000,000 rows by 50 columns ran end to end at 4.07 GB at most: an 8 GB computer is never refused it."""
    assert sizing.first_over(sizing.needs_of(2_000_000, 50), 8 * GIB) is None


def test_a_table_far_past_it_is_over_eight_gigabytes_and_fits_more():
    over = sizing.first_over(sizing.needs_of(50_000_000, 50), 8 * GIB)
    assert over is not None
    # ...and the step named is the one needing the most, so the words name what the whole run needs.
    assert over.peak_bytes == max(one.peak_bytes for one in sizing.needs_of(50_000_000, 50))
    assert sizing.first_over(sizing.needs_of(50_000_000, 50), 1024 * GIB) is None


def test_no_limit_is_decided_where_the_memory_was_not_read():
    assert sizing.budget_of(None) is None
    assert sizing.first_over(sizing.needs_of(500_000_000, 500), None) is None


def test_the_fit_grows_as_the_square_of_the_columns_and_its_memory_as_a_part_a_row_and_a_part_a_column():
    """Lane WIDE: the relations fit screens every column against every column before it (a square) and holds each
    column's own fit to its cap of parents; its memory is a part a fitted row and a part a fitted row a column."""
    profile = _step("profile")

    def fit_seconds(rows, columns):
        return sizing.need_of(profile, rows, columns).seconds - sizing.need_of(profile, rows, columns, fitted=False).seconds

    assert fit_seconds(20_000, 300) == pytest.approx(4.0 * fit_seconds(20_000, 150))
    assert fit_seconds(20_000, 1_000) == pytest.approx(100.0 * fit_seconds(20_000, 100))
    # ...a 302-column table measured 717 MB describing 20,000 rows (lane W5-302): never under it, and not past
    # twice it (the 150 bytes a fitted row a column held before predicted 1.8 GB), with the cells its opening shows
    # (lane WIDE-2: six bytes a cell, one column of 302 repeating no spelling, its eight bytes a cell).
    peak = sizing.need_of(profile, 20_000, 302, cells=sizing.Cells(5.99, 1, 1 / 302, 8.0)).peak_bytes
    assert 717 * 1024 * 1024 <= peak <= 2 * 717 * 1024 * 1024
    # ...and a further column adds its fit's part, a tie's value a row and the dates census's pointer a row (lane
    # WIDE-2: held at once, added; lane WIDE-3: a tie held as its value, the census counted).
    repeating = sizing.Cells(5.99, 1, 0.0, 0.0)
    one = (sizing.need_of(profile, 200_000, 300, cells=repeating).peak_bytes
           - sizing.need_of(profile, 200_000, 299, cells=repeating).peak_bytes)
    assert one == pytest.approx(
        (200_000 * (profile.fit_bytes + sizing.TIE_VALUE_BYTES + sizing.CENSUS_WORD_BYTES)
         + profile.mebibytes_a_column * 1024 * 1024) * 1.25, rel=1e-6)


def test_the_budget_is_three_quarters_of_the_installed_memory():
    assert sizing.budget_of(8 * GIB) == 6 * GIB


def test_counts_that_are_not_whole_numbers_are_refused():
    with pytest.raises(TypeError):
        sizing.need_of(sizing.STEPS[0], 2.5, 50)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        sizing.need_of(sizing.STEPS[0], 20_000, True)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        sizing.need_of(sizing.STEPS[0], -1, 50)


def test_the_words_of_a_size_and_a_time():
    assert sizing.gigabytes(6 * GIB) == "6.0 GB"
    assert sizing.hours(30.0) == "under a minute"
    assert sizing.hours(1500.0) == "about 25 minutes"
    assert sizing.hours(12_600.0) == "about 3.5 hours"


# -- the glance ----------------------------------------------------------------------------------


def _written(tmp_path: pathlib.Path, rows: int, columns: int, name: str = "wide.csv") -> pathlib.Path:
    header = ",".join(f"c{k}" for k in range(columns))
    body = "".join(",".join(f"{(row * 7 + k) % 1000}.5" for k in range(columns)) + "\n" for row in range(rows))
    return fixtures.write(tmp_path, name, header + "\n" + body)


def test_the_glance_reads_the_columns_and_about_the_rows(tmp_path):
    table = _written(tmp_path, 30_000, 12)
    seen = reading.glance(str(table))
    assert seen is not None
    assert seen.columns == 12
    assert seen.file_bytes == table.stat().st_size
    assert 29_000 <= seen.rows <= 31_500


def test_the_glance_counts_a_quoted_delimiter_as_no_field(tmp_path):
    table = fixtures.write(tmp_path, "q.csv", 'a,"b,c";d\n1,2\n3,4\n')
    seen = reading.glance(str(table))
    assert seen is not None and seen.columns == 2 and seen.rows == 2


# A VALUE THE READER WILL NOT READ IS REFUSED FOR ITSELF, BEFORE ANY SIZE (lane CIFIX2; GitHub's run of release 39:
# a checked file of one value of twenty million characters, on a description of a hundred rows, was weighed at 12.6 GB
# and refused as too large on every 16 GB Linux and 7 GB Mac cell, where the reader's own refusal names the value).
# The reader's limit is lowered to a thousand characters in these cases, for the glance and the reader alike (both read
# `reading.FIELD_SIZE_LIMIT` when they run), so the files are small; the battery in tests/test_failure_catalog.py
# drives the real limit.
_SMALL_LIMIT = 1_000
_ROWS_AFTER = "".join(f"{k},w{k}\n" for k in range(120))


def test_the_glance_gives_nothing_for_a_workbook_a_missing_file_one_line_or_a_value_the_reader_will_not_read(
        tmp_path, monkeypatch):
    package = tmp_path / "book.xlsx"
    package.write_bytes(b"PK\x03\x04,a,b\n1,2,3\n4,5,6\n")
    assert reading.glance(str(package)) is None
    assert reading.glance(str(tmp_path / "absent.csv")) is None
    assert reading.glance(str(fixtures.write(tmp_path, "one.csv", "a,b\n"))) is None
    # ...a value of more characters than the reader reads in one (lane CIFIX2): first, later, quoted, or a name.
    monkeypatch.setattr(reading, "FIELD_SIZE_LIMIT", _SMALL_LIMIT)
    over = "x" * (_SMALL_LIMIT + 1)
    for name, text in (("first.csv", f"a,b\n{over},1\n{_ROWS_AFTER}"),
                       ("later.csv", f"a,b\n{_ROWS_AFTER}1,{over}\n"),
                       ("quoted.csv", f'a,b\n"{over[2:]},,",1\n{_ROWS_AFTER}'),
                       ("name.csv", f"{over},b\n{_ROWS_AFTER}")):
        assert reading.glance(str(fixtures.write(tmp_path, name, text))) is None, name
    # ...and what the reader does read is weighed as before: a value at the limit; accented text past it in UTF-8
    # bytes and not in characters; UTF-16 text likewise; a name of the limit's length behind UTF-8's mark, which the
    # reader leaves out of the name.
    at = reading.glance(str(fixtures.write(tmp_path, "at.csv", f"a,b\n{over[1:]},1\n{_ROWS_AFTER}")))
    assert at is not None and at.columns == 2 and at.cell_bytes > 0.0
    accented = "é" * (_SMALL_LIMIT // 2 + 100)
    assert len(accented.encode("utf-8")) > _SMALL_LIMIT >= len(accented)
    seen = reading.glance(str(fixtures.write(tmp_path, "accented.csv", f"a,b\n{accented},1\n{_ROWS_AFTER}")))
    assert seen is not None and seen.character_bytes == 2
    sixteen = tmp_path / "sixteen.csv"
    sixteen.write_bytes(("\ufeffa,b\n" + "x" * (_SMALL_LIMIT // 2 + 100) + f",1\n{_ROWS_AFTER}").encode("utf-16-le"))
    assert reading.glance(str(sixteen)) is not None
    marked = fixtures.write(tmp_path, "marked.csv", "\ufeff" + "n" * _SMALL_LIMIT + f",b\n{_ROWS_AFTER}")
    assert reading.glance(str(marked)) is not None


# -- the commands --------------------------------------------------------------------------------


def _tiny_memory(monkeypatch: pytest.MonkeyPatch) -> None:
    """A computer of one megabyte: every step of every table is over its limit."""
    monkeypatch.setattr(cli, "_total_memory", lambda: 1024 * 1024)


def test_profile_stops_before_reading_on_a_computer_too_small_and_writes_nothing_unless_a_value_stops_the_reader(
        tmp_path, monkeypatch, capsys):
    table = fixtures.write(tmp_path, "clinic.csv", fixtures.every_role_table())
    out = tmp_path / "out"
    out.mkdir()
    _tiny_memory(monkeypatch)
    read: "list[str]" = []
    real = reading.read_table

    def watched(*args, **kwargs):
        read.append("read")
        return real(*args, **kwargs)

    monkeypatch.setattr(reading, "read_table", watched)
    code = main(["profile", str(table), "--out-dir", str(out)])
    said = capsys.readouterr().err
    assert code == 1
    assert not read
    assert sorted(place.name for place in out.iterdir()) == []
    assert "stops here, before the work starts" in said
    assert "would need about" in said and "this computer has 0.0 GB in all" in said
    assert "Nothing was written." in said
    # ...but a table holding a value the reader will not read is refused for that value, which no memory changes,
    # and not for its size (lane CIFIX2); accented text past the limit in bytes and not in characters is a value the
    # reader reads, so that table is weighed and stopped here as before.
    monkeypatch.setattr(reading, "read_table", real)
    monkeypatch.setattr(reading, "FIELD_SIZE_LIMIT", _SMALL_LIMIT)
    long = fixtures.write(tmp_path, "long.csv", "a,b\n" + "x" * (_SMALL_LIMIT + 1) + f",1\n{_ROWS_AFTER}")
    assert main(["profile", str(long), "--out-dir", str(out)]) == 1
    said = capsys.readouterr().err
    assert "more text than synthtwin will read in a single value" in said, said
    assert "stops here, before the work starts" not in said and "would need about" not in said
    accented = fixtures.write(tmp_path, "accented.csv", "a,b\n" + "é" * (_SMALL_LIMIT // 2 + 100) + f",1\n{_ROWS_AFTER}")
    assert main(["profile", str(accented), "--out-dir", str(out)]) == 1
    said = capsys.readouterr().err
    assert "stops here, before the work starts" in said and "more text than" not in said, said
    assert sorted(place.name for place in out.iterdir()) == []


def test_profile_runs_as_before_where_the_memory_is_enough(tmp_path, monkeypatch, capsys):
    table = fixtures.write(tmp_path, "clinic.csv", fixtures.every_role_table())
    monkeypatch.setattr(cli, "_total_memory", lambda: 64 * GIB)
    assert main(["profile", str(table)]) == 0
    assert "stops here" not in capsys.readouterr().err
    assert (tmp_path / "clinic-profile.json").is_file()


def test_generate_and_validate_stop_before_their_work_on_a_computer_too_small(tmp_path, monkeypatch, capsys):
    table = fixtures.write(tmp_path, "clinic.csv", fixtures.every_role_table())
    assert main(["profile", str(table)]) == 0
    description = tmp_path / "clinic-profile.json"
    assert main(["generate", str(description), "--seed", "1"]) == 0
    twin = tmp_path / "clinic-twin.csv"
    assert twin.is_file()
    capsys.readouterr()
    before = sorted(place.name for place in tmp_path.iterdir())
    twin_bytes = twin.read_bytes()
    _tiny_memory(monkeypatch)
    assert main(["generate", str(description), "--seed", "1", "--replace"]) == 1
    said = capsys.readouterr().err
    assert "Building the twin would need about" in said and "stops here" in said
    assert main(["validate", str(description), "--replace"]) == 1
    said = capsys.readouterr().err
    assert "Checking the twin would need about" in said and "stops here" in said
    assert sorted(place.name for place in tmp_path.iterdir()) == before
    assert twin.read_bytes() == twin_bytes


def test_the_refusal_is_recorded_as_a_refusal_at_the_memory_step(monkeypatch, capsys):
    monkeypatch.setattr(cli, "_total_memory", lambda: 8 * GIB)
    session = cli._Session(screen=None, ask=None)
    cli._OPEN.sessions.append(session)
    try:
        assert cli._weighed_before_starting("big.csv", 50_000_000, 50, True, cli._JOURNEY_STEPS) is False
    finally:
        cli._OPEN.sessions.remove(session)
    said = " ".join(session.refusal_words)
    assert session.step == results.STEP_MEMORY
    assert "The table big.csv holds about 50,000,000 rows and 50 columns (read from its first lines" in said
    assert "this computer has 8.0 GB in all" in said and "at most 6.0 GB" in said


def test_a_long_run_says_what_each_step_takes_at_a_terminal(monkeypatch, capsys):
    monkeypatch.setattr(cli, "_total_memory", lambda: 64 * GIB)
    monkeypatch.setattr(cli, "_progress_at_a_terminal", lambda stream=1: True)
    assert cli._weighed_before_starting("big.csv", 2_000_000, 50, False, cli._JOURNEY_STEPS) is True
    said = capsys.readouterr().out
    assert "The description big.csv is of a table of 2,000,000 rows and 50 columns." in said
    for step in sizing.STEPS:
        assert step.words in said
    assert "hours" in said and "could not be read" not in said
    monkeypatch.setattr(cli, "_total_memory", lambda: None)
    # ...where the memory was not read and an ordinary 8 GB computer holds the run with its programs open, the
    # line asks the person to compare (lane MEM: past that, a caution says it on any screen,
    # tests/test_start_check_words.py).
    assert cli._weighed_before_starting("big.csv", 500_000, 50, False, cli._JOURNEY_STEPS) is True
    assert "This computer's memory could not be read: if it has less than" in capsys.readouterr().out


def test_a_short_run_says_nothing_more(monkeypatch, capsys):
    monkeypatch.setattr(cli, "_total_memory", lambda: 64 * GIB)
    monkeypatch.setattr(cli, "_progress_at_a_terminal", lambda stream=1: True)
    assert cli._weighed_before_starting("small.csv", 20_000, 12, False, cli._JOURNEY_STEPS) is True
    assert capsys.readouterr().out == ""


def test_an_estimate_is_said_as_one():
    said = errors.too_large_for_this_computer("t.csv", 51_234_567, 52, True, "describing the table", "9.0 GB",
                                              "8.0 GB", "6.0 GB", "12.0 GB", "Nothing was written.")
    assert "about 51,200,000 rows and 52 columns" in said
    said = errors.too_large_for_this_computer("t.csv", 51_234_567, 52, False, "building the twin", "9.0 GB",
                                              "8.0 GB", "6.0 GB", "12.0 GB", "Nothing was written.")
    assert "a table of 51,234,567 rows and 52 columns" in said and "Building the twin would need" in said


def test_every_peak_carries_its_margin(monkeypatch):
    """The predicted peak is a quarter more than the measured parts make it: the side the check errs on."""
    margined = sizing.need_of(sizing.STEPS[1], 2_000_000, 50).peak_bytes
    monkeypatch.setattr(sizing, "MEMORY_MARGIN_PERCENT", 0)
    bare = sizing.need_of(sizing.STEPS[1], 2_000_000, 50).peak_bytes
    assert margined >= bare * 1.24


# -- lane WIDE-2: the cells' widths, the parts held at once, two figures (the outside review of release 38, item 5) --

# The outside review's table: readings of six decimals followed by 64 redundant noughts, every cell of a column
# different. The start check merged in release 38 read no cell's width and let 200,000 rows by 300 such columns
# start on 8 GB at 5.5 GB predicted, where the ties' texts alone hold more than 9 GB.
def _reviewed_cells(row: int, column: int) -> str:
    return f"{(row * 7919 + column * 104729) % 1000003 / 1000:.6f}" + "0" * 64


def _glanced_cells(tmp_path: pathlib.Path, rows: int, columns: int, cell, name: str = "wide.csv") -> sizing.Cells:
    header = ",".join(f"c{k}" for k in range(columns))
    body = "".join(",".join(cell(row, k) for k in range(columns)) + "\n" for row in range(rows))
    seen = reading.glance(str(fixtures.write(tmp_path, name, header + "\n" + body)))
    assert seen is not None
    found = cli._cells_glanced(seen)
    assert isinstance(found, sizing.Cells)
    return found


def test_the_reviewed_wide_table_is_refused_on_eight_gigabytes(tmp_path, monkeypatch, capsys):
    """200,000 x 300 of the review's cells: building its twin passes 6 GB, so 8 GB refuses it.

    Lane WIDE-3: the description no longer holds the ties' texts (its columns are read as numbers, their ties held
    as values), so its own peak falls under what those texts alone weighed; the twin's step, which holds a text a
    cell of a column whose cells all differ, is what an 8 GB computer cannot hold.
    """
    cells = _glanced_cells(tmp_path, 60, 300, _reviewed_cells)
    assert cells.mean_bytes >= 72 and cells.unique_share == 1.0 and cells.character_bytes == 1
    assert all(cells.numbers) and len(cells.numbers) == 300
    needs = sizing.needs_of(200_000, 300, cells)
    over = sizing.first_over(needs, 8 * GIB)
    assert over is not None and over.step.name == "generate"
    # ...the twin's texts alone (200,000 rows x 300 columns of 73-character texts) are past 6 GB...
    assert over.peak_bytes > 200_000 * 300 * (sizing.text_bytes(73.0) - sizing.text_bytes(sizing.MEASURED_CELL_BYTES)) * 1.25
    # ...and the description's peak is under what the ties' texts alone weighed before.
    assert needs[0].peak_bytes < 200_000 * 300 * sizing.text_bytes(73.0) * 1.25
    monkeypatch.setattr(cli, "_total_memory", lambda: 8 * GIB)
    session = cli._Session(screen=None, ask=None)
    cli._OPEN.sessions.append(session)
    try:
        assert cli._weighed_before_starting("wide.csv", 200_000, 300, True, cli._JOURNEY_STEPS, cells) is False
    finally:
        cli._OPEN.sessions.remove(session)
    assert session.step == results.STEP_MEMORY
    # ...where the merged check, reading no width, let it start.
    assert sizing.first_over(sizing.needs_of(200_000, 300, sizing.Cells(4.3, 1, 0.0, 0.0)), 16 * GIB) is None


def test_a_longer_cell_and_more_columns_of_different_cells_need_more():
    short = sizing.Cells(4.0, 1, 0.5, 6.0)
    longer = sizing.Cells(40.0, 1, 0.5, 60.0)
    repeating = sizing.Cells(4.0, 1, 0.0, 0.0)
    for rows, columns in ((20_000, 300), (200_000, 50), (200_000, 300), (2_000_000, 50)):
        for step in sizing.STEPS:
            assert sizing.need_of(step, rows, columns, cells=longer).peak_bytes >= sizing.need_of(
                step, rows, columns, cells=short).peak_bytes
        profile = sizing.STEPS[0]
        assert sizing.need_of(profile, rows, columns, cells=longer).peak_bytes > sizing.need_of(
            profile, rows, columns, cells=short).peak_bytes
        # ...and where the relations fit's pass is the description's peak (up to the fit's own rows), more columns
        # of different cells hold more ties' texts.
        if rows <= sizing.FIT_SAMPLE_ROWS:
            assert sizing.need_of(profile, rows, columns, cells=short).peak_bytes > sizing.need_of(
                profile, rows, columns, cells=repeating).peak_bytes
    # ...and a character past ASCII costs more than an ASCII one.
    assert sizing.text_bytes(10.0, 2) > sizing.text_bytes(10.0, 1) and sizing.text_bytes(10.0, 4) > sizing.text_bytes(10.0, 2)


def test_the_fit_the_ties_and_the_group_are_held_at_once_and_added():
    """Through the relations fit the description holds the fit's columns AND the ties' cells: their sum, never the larger."""
    profile = sizing.STEPS[0]
    for rows, columns, cells in ((200_000, 300, sizing.Cells(4.3, 1, 0.0, 0.0)),
                                 (100_000, 300, sizing.Cells(6.0, 1, 0.5, 9.0)),
                                 (200_000, 120, sizing.Cells(37.0, 1, 0.5, 73.0)),
                                 (200_000, 10, sizing.Cells(30.0, 1, 1.0, 30.0))):
        need = sizing.need_of(profile, rows, columns, cells=cells)
        fit = min(rows, sizing.FIT_SAMPLE_ROWS) * (profile.fit_row_bytes + columns * profile.fit_bytes)
        ties = min(rows, sizing.TIE_ROWS) * columns * (
            sizing.POINTER_BYTES + cells.unique_share * sizing.text_bytes(cells.unique_bytes))
        # ...and the group of the table the reading holds, past what the measured tables' cells held of it.
        group = max(0.0, min(rows * columns * (sizing.READING_CELL_BYTES + sizing.text_bytes(cells.mean_bytes)),
                             sizing.READING_GROUP_BYTES)
                    - min(rows * columns * (sizing.READING_CELL_BYTES + sizing.text_bytes(sizing.MEASURED_CELLS.mean_bytes)),
                          sizing.READING_GROUP_BYTES))
        fixed = (profile.mebibytes_fixed + profile.mebibytes_a_column * columns) * 1024 * 1024
        assert need.peak_bytes >= int((fixed + fit + ties + group) * 1.25) - 1
        assert need.peak_bytes > int((fixed + max(fit, ties)) * 1.25)
    assert group > 0.0


def test_the_ties_are_counted_on_their_own_rows_at_most():
    """The ties' cells are held on `TIE_ROWS` rows at most: at 2,000,000 rows their texts weigh what 200,000 rows' do."""
    profile = sizing.STEPS[0]
    unique = sizing.Cells(4.3, 1, 1.0, 4.3)
    repeating = sizing.Cells(4.3, 1, 0.0, 0.0)
    for rows in (sizing.TIE_ROWS, 10 * sizing.TIE_ROWS):
        texts = (sizing.need_of(profile, rows, 50, cells=unique).peak_bytes
                 - sizing.need_of(profile, rows, 50, cells=repeating).peak_bytes)
        assert texts <= sizing.TIE_ROWS * 50 * sizing.text_bytes(4.3) * 1.25 + 1
    # ...and the owner's proven run, with the cells its table's opening shows (its record number a spelling of its
    # own on every row, its other columns repeating a thousand spellings or fewer), still fits 8 GB.
    proven = sizing.Cells(4.22, 1, 0.02, 7.0, ((float("inf"), 7.0),) + ((1000.0, 4.1),) * 49)
    assert sizing.first_over(sizing.needs_of(2_000_000, 50, proven), 8 * GIB) is None


def test_what_the_opening_cannot_show_warns_and_does_not_refuse(monkeypatch, capsys):
    """120,000 x 300 of repeating spellings fits 8 GB as expected; if every column's cells differed it would not."""
    cells = sizing.Cells(6.0, 1, 0.0, 0.0)
    needs = sizing.needs_of(120_000, 300, cells)
    assert sizing.first_over(needs, 8 * GIB) is None
    maybe = sizing.first_maybe_over(needs, 8 * GIB)
    assert maybe is not None and maybe.step.name == "profile" and maybe.unshown and maybe.measured
    assert maybe.most_bytes > 6 * GIB >= maybe.peak_bytes
    monkeypatch.setattr(cli, "_total_memory", lambda: 8 * GIB)
    session = cli._Session(screen=None, ask=None)
    cli._OPEN.sessions.append(session)
    try:
        assert cli._weighed_before_starting("wide.csv", 120_000, 300, True, cli._JOURNEY_STEPS, cells) is True
    finally:
        cli._OPEN.sessions.remove(session)
    assert [one.key for one in session.warnings] == [results.CAUTION_MAY_NOT_FIT]
    said = session.warnings[0].words
    assert "MAY NOT FIT" in said and "different value on nearly every row" in said and "Ctrl+C" in said
    assert "this computer" in said and "ever measured" not in said
    assert session.step != results.STEP_MEMORY and not session.refusal_words
    # ...and where even the peak at most fits, nothing is said.
    monkeypatch.setattr(cli, "_total_memory", lambda: 64 * GIB)
    assert cli._weighed_before_starting("wide.csv", 120_000, 300, True, cli._JOURNEY_STEPS, cells) is True
    assert "MAY NOT FIT" not in capsys.readouterr().err


def test_a_size_never_measured_warns_with_its_wider_margin(monkeypatch, capsys):
    """10,000,000 rows by 50 columns: past the rows measured, so its peak at most carries the wider margin."""
    needs = sizing.needs_of(10_000_000, 50)
    assert not any(one.measured for one in needs)
    worst = max(needs, key=lambda one: one.peak_bytes)
    assert worst.most_bytes >= int(worst.peak_bytes * (100 + sizing.UNMEASURED_MARGIN_PERCENT)
                                   / (100 + sizing.MEMORY_MARGIN_PERCENT)) - 1
    computer = (worst.peak_bytes * 4 // 3 // GIB + 1) * GIB
    assert sizing.first_over(needs, computer) is None and sizing.first_maybe_over(needs, computer) is not None
    monkeypatch.setattr(cli, "_total_memory", lambda: computer)
    assert cli._weighed_before_starting("long.csv", 10_000_000, 50, True, cli._JOURNEY_STEPS) is True
    said = capsys.readouterr().err
    assert "No table of this size was ever measured" in said or "no table of this size was ever measured" in said
    assert sizing.measured_size(2_000_000, 302) and not sizing.measured_size(2_000_001, 50)
    assert not sizing.measured_size(20_000, 303) and not sizing.measured_size(20_000, 50, sizing.Cells(80.0))
    assert not sizing.measured_size(20_000, 50, sizing.Cells(4.0, 2))


# THE MEASURED POINTS OF RELEASE 38 (lane WIDE-2, one process a step on a frozen copy of release 38, the scale
# harness's `bounded` shape at 20,000 rows, its numbers as written, given five more figures, and given 64 noughts
# after them; the description's peak resident memory in MiB, with the cells its opening shows by `reading.glance`).
MEASURED_38 = (
    (20_000, 50, sizing.Cells(3.61, 1, 0.02, 7.0), "profile", 428),
    (20_000, 50, sizing.Cells(5.96, 1, 0.5, 8.79), "profile", 481),
    (20_000, 50, sizing.Cells(36.16, 1, 0.52, 67.16), "profile", 509),
    # ...and read in groups as a table of millions of rows is (the reading's bounds lowered to 4 MB, 12 MB a walk):
    # the peak is then the reading's own, its second reader's piece (`sizing.PIECE_CELLS`).
    (20_000, 50, sizing.Cells(3.61, 1, 0.02, 7.0), "profile", 392),
    (20_000, 50, sizing.Cells(5.96, 1, 0.5, 8.79), "profile", 450),
    (20_000, 50, sizing.Cells(36.16, 1, 0.52, 67.16), "profile", 665),
    # ...and the twin built and checked, each step a process of its own (the scale harness's steps).
    (20_000, 50, sizing.Cells(3.61, 1, 0.02, 7.0), "generate", 157),
    (20_000, 50, sizing.Cells(5.96, 1, 0.5, 8.79), "generate", 180),
    (20_000, 50, sizing.Cells(36.16, 1, 0.52, 67.16), "generate", 209),
    (20_000, 50, sizing.Cells(3.61, 1, 0.02, 7.0), "validate", 261),
    (20_000, 50, sizing.Cells(5.96, 1, 0.5, 8.79), "validate", 299),
    (20_000, 50, sizing.Cells(36.16, 1, 0.52, 67.16), "validate", 331),
)


@pytest.mark.parametrize("rows,columns,cells,name,peak_mib", MEASURED_38)
def test_no_peak_measured_on_release_38_is_above_its_prediction(rows, columns, cells, name, peak_mib):
    assert sizing.need_of(_step(name), rows, columns, cells=cells).peak_bytes >= peak_mib * 1024 * 1024


def test_a_cells_text_is_never_held_in_more_than_its_prediction():
    """`text_bytes` bounds what this Python holds a text in, for ASCII, Latin, other and astral characters."""
    import sys

    for text in ("", "7", "36.6", "a" * 15, "a" * 100, "é", "São Paulo", "Ωμέγα" * 3, "日本語のテキスト", "a" * 50 + "語",
                 "😀", "x" * 40 + "😀"):
        width = len(text.encode("utf-8"))
        kind = 1 if text.isascii() else (4 if any(ord(c) > 0xFFFF for c in text) else 2)
        assert sizing.text_bytes(float(width), kind) >= sys.getsizeof(text)


def test_the_bounds_this_module_repeats_are_the_codes_own():
    from synthtwin import inside_dates, inside_relations

    assert sizing.TIE_ROWS == inside_dates.TIE_ROWS
    assert sizing.FIT_SAMPLE_ROWS == inside_relations.SAMPLE_CAP
    assert sizing.KEYED_ROWS == cli._KEYED_ZONE_MOST_ROWS
    assert sizing.READING_WALK_BYTES == reading.WALK_BYTES
    assert sizing.READING_GROUP_BYTES == reading.GROUP_BYTES
    assert sizing.READING_CELL_BYTES == reading._CELL_BYTES


def test_cells_that_are_not_figures_are_refused():
    for bad in (sizing.Cells(-1.0), sizing.Cells(float("nan")), sizing.Cells(4.0, 3), sizing.Cells(4.0, 1, 1.5),
                sizing.Cells(4.0, 1, 0.5, -2.0)):
        with pytest.raises(TypeError):
            sizing.need_of(sizing.STEPS[0], 20_000, 50, cells=bad)
    with pytest.raises(TypeError):
        sizing.need_of(sizing.STEPS[0], 20_000, 50, cells="wide")  # type: ignore[arg-type]


def test_the_glance_reads_each_cells_bytes_without_its_quotation_marks(tmp_path):
    text = 'a,b,c\n' + "".join(f'{k},"x,""{k:03d}""",{"AB"[k % 2]}\n' for k in range(40))
    seen = reading.glance(str(fixtures.write(tmp_path, "q.csv", text)))
    assert seen is not None and seen.columns == 3
    # ...cells of 1 to 2 figures, `x,"007"` (7 bytes held) and one letter.
    figures = (10 * 1 + 30 * 2) / 40
    assert seen.cell_bytes == pytest.approx((figures + 7 + 1) / 3)
    # ...the first two columns repeat no spelling; the letters do.
    assert seen.unique_share == pytest.approx(2 / 3)
    assert seen.unique_cell_bytes == pytest.approx((figures + 7) / 2)
    assert seen.character_bytes == 1


def test_the_glance_counts_no_empty_cell_as_a_repeat_and_reads_the_widest_character(tmp_path):
    text = "a;b\n" + "".join(f"{'' if k % 5 == 0 else k};é{k}\n" for k in range(40))
    seen = reading.glance(str(fixtures.write(tmp_path, "e.csv", text)))
    assert seen is not None and seen.unique_share == 1.0 and seen.character_bytes == 2
    astral = reading.glance(str(fixtures.write(tmp_path, "s.csv", "a,b\n" + "".join(f"{k},😀\n" for k in range(40)))))
    assert astral is not None and astral.character_bytes == 4 and astral.unique_share == 0.5


def test_the_glance_counts_every_column_unique_on_too_few_records(tmp_path):
    seen = reading.glance(str(fixtures.write(tmp_path, "few.csv", "a,b\n" + "x,1\n" * 10)))
    assert seen is not None and seen.unique_share == 1.0 and seen.unique_cell_bytes == seen.cell_bytes == 1.0


def test_validate_weighs_the_checked_files_cells(tmp_path, monkeypatch, capsys):
    """`synthtwin validate` reads the cells of the file it checks, so a twin of long different cells weighs more."""
    seen: "list[object]" = []
    real = cli._weighed_before_starting

    def watched(path, rows, columns, glanced, steps, cells=None):
        seen.append(cells)
        return real(path, rows, columns, glanced, steps, cells)

    table = fixtures.write(tmp_path, "clinic.csv", fixtures.every_role_table())
    assert main(["profile", str(table)]) == 0
    description = tmp_path / "clinic-profile.json"
    assert main(["generate", str(description), "--seed", "1"]) == 0
    capsys.readouterr()
    monkeypatch.setattr(cli, "_weighed_before_starting", watched)
    main(["validate", str(description), "--replace"])
    assert len(seen) == 1 and isinstance(seen[0], sizing.Cells) and seen[0].mean_bytes > 0.0


def test_profile_weighs_the_cells_its_glance_read(tmp_path, monkeypatch):
    """`synthtwin profile` hands the start check the cells its glance read of the table."""
    seen: "list[object]" = []
    real = cli._weighed_before_starting

    def watched(path, rows, columns, glanced, steps, cells=None):
        seen.append(cells)
        return real(path, rows, columns, glanced, steps, cells)

    table = fixtures.write(tmp_path, "clinic.csv", fixtures.every_role_table())
    monkeypatch.setattr(cli, "_weighed_before_starting", watched)
    assert main(["profile", str(table)]) == 0
    assert len(seen) == 1 and isinstance(seen[0], sizing.Cells) and seen[0].mean_bytes > 0.0
    glanced = reading.glance(str(table))
    assert glanced is not None and seen[0] == sizing.Cells(glanced.cell_bytes, glanced.character_bytes,
                                                           glanced.unique_share, glanced.unique_cell_bytes,
                                                           glanced.column_cells, glanced.column_numbers)
    assert len(glanced.column_numbers) == glanced.columns and any(glanced.column_numbers)


def test_the_keyed_zone_enters_the_peak_at_most():
    """A keyed table's columns are held as text on `KEYED_ROWS` rows: of long cells, that is the peak at most."""
    profile = sizing.STEPS[0]
    cells = sizing.Cells(1000.0, 1, 0.0, 0.0)
    need = sizing.need_of(profile, sizing.KEYED_ROWS, 50, cells=cells)
    keyed = sizing.KEYED_ROWS * 50 * (sizing.POINTER_BYTES + sizing.text_bytes(1000.0))
    fixed = (profile.mebibytes_fixed + profile.mebibytes_a_column * 50) * 1024 * 1024
    margin = (100 + (sizing.MEMORY_MARGIN_PERCENT if need.measured else sizing.UNMEASURED_MARGIN_PERCENT)) / 100
    assert need.unshown and need.most_bytes >= int((fixed + keyed) * margin)
    # ...and the expected peak, which cannot tell a keyed table from its opening, does not count it.
    assert need.peak_bytes < int((fixed + keyed) * 1.25)


def test_the_second_readers_piece_is_held_whatever_the_rows():
    """The reading checks every value against pandas a piece at a time: a piece of long cells weighs the same at any row count."""
    cells = sizing.Cells(1000.0, 1, 0.0, 0.0)
    piece = sizing.PIECE_CELLS * (sizing.POINTER_BYTES + sizing.text_bytes(1000.0)) * sizing.PIECE_TEXT_COPIES
    for name in ("profile", "validate", "checks"):
        step = _step(name)
        fixed = (step.mebibytes_fixed + step.mebibytes_a_column * 50) * 1024 * 1024
        for rows in (40_000, 400_000):
            assert sizing.need_of(step, rows, 50, cells=cells).peak_bytes >= int((fixed + piece) * 1.25)
    # ...and generate, which reads no table, holds no such piece.
    generate = _step("generate")
    assert sizing.need_of(generate, 40_000, 50, cells=cells).peak_bytes < int(piece * 1.25)


def test_the_glance_estimates_each_columns_different_spellings(tmp_path):
    """No repeat: a spelling of its own on every row. All met: their count. Partly met: Chao's estimate, at most the rows."""
    rows = [f"{k},{k % 7},{((k * 2654435761) >> 7) % 2500},{'' if k % 3 else 'x'}" for k in range(3000)]
    seen = reading.glance(str(fixtures.write(tmp_path, "s.csv", "key,small,medium,sparse\n" + "\n".join(rows) + "\n")))
    assert seen is not None and len(seen.column_cells) == 4
    (key, _), (small, _), (medium, _), (sparse, _) = seen.column_cells
    assert key == float("inf")
    assert small == 7.0 and sparse == 1.0
    # ...2,500 spellings of which the 3,000 rows met fewer, many once: Chao's estimate lies above the count met, and
    # never past the table's rows.
    met = len({((k * 2654435761) >> 7) % 2500 for k in range(3000)})
    assert met < medium <= seen.rows


def test_a_rows_texts_count_each_columns_spellings_at_most_once_a_row():
    cells = sizing.Cells(6.0, 1, 0.0, 0.0, ((float("inf"), 6.0), (1000.0, 6.0), (200_000.0, 6.0), (1.0, 6.0)))
    text = sizing.text_bytes(6.0)
    # ...on 200,000 rows: every row's text, 1,000 texts, every row's text, one text.
    assert sizing.texts_a_row(cells, 4, 200_000) == pytest.approx(text * (1 + 1000 / 200_000 + 1 + 1 / 200_000))
    # ...on 2,000,000 rows the column of 200,000 spellings holds a text every tenth row.
    assert sizing.texts_a_row(cells, 4, 2_000_000) == pytest.approx(text * (1 + 1000 / 2e6 + 0.1 + 1 / 2e6))
    # ...and a table of 300 such columns, read from four, holds 75 times as much.
    assert sizing.texts_a_row(cells, 300, 200_000) == pytest.approx(75 * sizing.texts_a_row(cells, 4, 200_000))


def test_the_twin_holds_a_text_a_different_spelling():
    """`generate` holds the twin's every cell as text: columns whose cells all differ cost a text a row."""
    generate = _step("generate")
    repeating = sizing.Cells(6.0, 1, 0.0, 0.0, ((1000.0, 6.0),) * 50)
    different = sizing.Cells(30.0, 1, 1.0, 30.0, ((float("inf"), 30.0),) * 50)
    low = sizing.need_of(generate, 2_000_000, 50, cells=repeating)
    high = sizing.need_of(generate, 2_000_000, 50, cells=different)
    # ...2,000,000 rows x 50 columns of texts of 30 characters, past the measured table's: more than 9 GB more.
    assert high.peak_bytes - low.peak_bytes > 2_000_000 * 50 * (sizing.text_bytes(30.0) - 2) * 1.25
    # ...and a description's own counts leave nothing of them unknown.
    assert not high.unshown and high.most_bytes == high.peak_bytes


def test_generate_weighs_the_descriptions_counts_of_different_values(tmp_path, monkeypatch, capsys):
    seen: "list[object]" = []
    real = cli._weighed_before_starting

    def watched(path, rows, columns, glanced, steps, cells=None):
        seen.append(cells)
        return real(path, rows, columns, glanced, steps, cells)

    table = fixtures.write(tmp_path, "clinic.csv", fixtures.every_role_table())
    assert main(["profile", str(table)]) == 0
    description = tmp_path / "clinic-profile.json"
    capsys.readouterr()
    monkeypatch.setattr(cli, "_weighed_before_starting", watched)
    assert main(["generate", str(description), "--seed", "1"]) == 0
    from synthtwin import contract

    loaded = contract.load_profile(str(description), chain=False)
    assert len(seen) == 1 and isinstance(seen[0], sizing.Cells)
    assert [count for count, _width in seen[0].columns] == [float(block.n_distinct) for block in loaded.columns]


def test_a_columns_spellings_are_counted_on_the_ties_own_rows():
    """A column of 300,000 spellings in 400,000 rows holds a text on every one of the ties' 200,000 rows."""
    profile = _step("profile")
    some = sizing.Cells(30.0, 1, 0.0, 0.0, ((300_000.0, 30.0),) * 300)
    every = sizing.Cells(30.0, 1, 1.0, 30.0, ((float("inf"), 30.0),) * 300)
    assert sizing.need_of(profile, 400_000, 300, cells=some).peak_bytes == sizing.need_of(
        profile, 400_000, 300, cells=every).peak_bytes


# -- lane WIDE-3: the working copies held as values -----------------------------------------------------------------


def test_the_glance_says_which_columns_hold_plain_numbers(tmp_path):
    """A column is read as numbers where every cell of it the opening read that is not empty is one plain finite
    number (spaces aside), and one is; a word, an infinity or a column of empty cells is not."""
    rows = [f"{k},{k / 7:.6f},{'' if k % 4 else 'NA'},{k}e2, {k} ,{'inf' if k % 9 == 0 else k},"
            f"{'x' if k == 25 else k},,{'' if k % 2 else k}" for k in range(40)]
    seen = reading.glance(str(fixtures.write(tmp_path, "n.csv", "a,b,c,d,e,f,g,h,i\n" + "\n".join(rows) + "\n")))
    assert seen is not None and seen.columns == 9
    assert seen.column_numbers == (True, True, False, True, True, False, False, False, True)
    assert not reading._plain_number_cell("nan") and not reading._plain_number_cell("1e400")
    assert reading._plain_number_cell("-0") and reading._plain_number_cell(" 3.5 ")


def test_a_column_of_numbers_holds_its_ties_as_values_and_no_text():
    """Through the relations fit a column read as numbers holds its ties' cells as values (`inside_dates.TieHeld`):
    a value a row and no text, however many of its cells differ; a column of words that differ on every row (a
    record number) a pointer and a text a row, one of repeating words a code a row and a text a spelling."""
    profile = _step("profile")
    text = sizing.text_bytes(12.0)
    columns = ((float("inf"), 12.0),) * 300
    numbers = sizing.Cells(12.0, 1, 1.0, 12.0, columns, (True,) * 300)
    words = sizing.Cells(12.0, 1, 1.0, 12.0, columns, (False,) * 300)
    unknown = sizing.Cells(12.0, 1, 1.0, 12.0, columns)
    for rows in (200_000, 2_000_000):
        tied = min(rows, sizing.TIE_ROWS) * 300
        apart = sizing.need_of(profile, rows, 300, cells=words).peak_bytes - sizing.need_of(
            profile, rows, 300, cells=numbers).peak_bytes
        if rows <= sizing.FIT_SAMPLE_ROWS:
            assert apart == pytest.approx(tied * (sizing.POINTER_BYTES + text - sizing.TIE_VALUE_BYTES) * 1.25, rel=1e-6)
        assert apart >= 0
    # ...where the opening does not say which columns are numbers, each column costs the most of each.
    assert sizing.need_of(profile, 200_000, 300, cells=unknown).peak_bytes >= sizing.need_of(
        profile, 200_000, 300, cells=words).peak_bytes
    assert sizing.tie_bytes_a_row(numbers, 300) == 300 * sizing.TIE_VALUE_BYTES
    assert sizing.tie_bytes_a_row(words, 300) == 300 * sizing.POINTER_BYTES
    labels = sizing.Cells(1.0, 1, 0.0, 0.0, ((5.0, 1.0),) * 4, (False,) * 4)
    assert sizing.tie_bytes_a_row(labels, 4) == 4 * sizing.TIE_CODE_BYTES
    assert sizing.worded_texts_a_row(numbers, 300, 200_000) == 0.0
    assert sizing.worded_texts_a_row(words, 300, 200_000) == pytest.approx(300 * text)
    assert sizing.worded_texts_a_row(unknown, 300, 200_000) == sizing.texts_a_row(unknown, 300, 200_000)
    # ...and flags that do not stand one a column say nothing (every column then costs the most of each).
    short = sizing.Cells(12.0, 1, 1.0, 12.0, columns, (True,))
    assert sizing.tie_bytes_a_row(short, 300) == 300 * sizing.TIE_VALUE_BYTES
    assert sizing.worded_texts_a_row(short, 300, 200_000) == sizing.texts_a_row(short, 300, 200_000)
    assert sizing.worded_share(short) == 1.0 and sizing.worded_share(numbers) == 0.0
    # ...and the peak at most counts a text a row for every column of words, none for a column of numbers.
    assert sizing.need_of(profile, 200_000, 300, cells=numbers).most_bytes < sizing.need_of(
        profile, 200_000, 300, cells=words).most_bytes


def test_the_dates_census_is_held_through_the_fit_a_pointer_a_row_of_every_column_of_few_words():
    """The dates census holds each column of two to ten words a byte a row of the WHOLE table (lane IN-8; lane WIDE-3,
    a pointer a row before), beside the fit: counted in the expected peak for the columns the opening shows of few
    words, a pointer a row of every column at most."""
    profile = _step("profile")
    few = sizing.Cells(1.0, 1, 0.0, 0.0, ((5.0, 1.0),) * 50, (False,) * 50)
    many = sizing.Cells(1.0, 1, 0.0, 0.0, ((5000.0, 1.0),) * 50, (False,) * 50)
    assert sizing.census_share(few) == 1.0 and sizing.census_share(many) == 0.0
    assert sizing.census_share(sizing.Cells(1.0)) == 1.0
    assert sizing.census_share(sizing.Cells(1.0, 1, 0.0, 0.0, ((1.0, 1.0), (2.0, 1.0), (10.0, 1.0), (11.0, 1.0)))) == 0.5
    apart = sizing.need_of(profile, 200_000, 50, cells=few).peak_bytes - sizing.need_of(
        profile, 200_000, 50, cells=many).peak_bytes
    # ...200,000 rows x 50 columns x a byte, less the many-word columns' more spellings held on the ties' rows.
    texts = sizing.TIE_ROWS * (sizing.worded_texts_a_row(many, 50, sizing.TIE_ROWS)
                               - sizing.worded_texts_a_row(few, 50, sizing.TIE_ROWS))
    assert apart == pytest.approx((200_000 * 50 * sizing.CENSUS_WORD_BYTES - texts) * 1.25, rel=1e-6)


def _bounded_cells(columns: int, six: bool) -> sizing.Cells:
    """The cells `reading.glance` reads of the scale harness's `bounded` table at 20,000 rows (lane WIDE-3, measured on
    its 50- and 300-column openings): a record number and two stamps of a spelling a row, the person key and a note of
    many spellings, letters, labels and a note of few words, and numbers of one decimal repeating some 650
    spellings, or given five more figures (every cell different)."""
    labels = (columns - 11) * 2 // 5
    numbers = columns - 11 - labels
    inf = float("inf")
    number = (inf, 9.0) if six else (650.0, 4.0)
    cells = ((inf, 13.0),) * 3 + (number,) * numbers + ((5.0, 1.0),) * (labels + 6) + ((10_000.0, 10.0),) * 2
    flags = (False,) * 3 + (True,) * numbers + (False,) * (labels + 8)
    widths = [width for _spellings, width in cells]
    unique = [width for spellings, width in cells if spellings == inf]
    return sizing.Cells(sum(widths) / len(widths), 1, len(unique) / len(cells), sum(unique) / len(unique), cells, flags)


# THE MEASURED POINTS OF THIS LINE (lane WIDE-3, the working copies held as values; the description's peak resident
# memory in MiB, one process, the scale harness's `bounded` table at 20,000 rows, its numbers as written and given
# five more figures; the fit alone's own peak under tracemalloc on the health-like mix, in MiB).
MEASURED_WIDE3 = (
    (20_000, 50, False, 358),
    (20_000, 50, True, 409),
)
MEASURED_FIT_WIDE3 = (
    # (rows, columns, the fit's peak in MiB above what it was handed)
    (5_000, 100, 41.8),
    (20_000, 100, 127.8),
)
# ...and the fit's whole peak in MiB at 5,000 rows, at 100 and at 300 columns.
MEASURED_FIT_COLUMNS_WIDE3 = ((5_000, 100, 44.8), (5_000, 300, 58.3))


@pytest.mark.parametrize("rows,columns,six,peak_mib", MEASURED_WIDE3)
def test_no_peak_measured_on_this_line_is_above_its_prediction(rows, columns, six, peak_mib):
    cells = _bounded_cells(columns, six)
    assert len(cells.columns) == columns
    assert sizing.need_of(_step("profile"), rows, columns, cells=cells).peak_bytes >= peak_mib * 1024 * 1024


def test_the_fits_part_a_row_and_a_column_hold_what_was_measured():
    """The fit's part a fitted row a column and a fitted row hold the slopes measured on this line (lane WIDE-3): 14.2
    bytes a further column (5,000 rows, 100 to 300 columns) and 6,012 bytes a further row (100 columns, 5,000 to
    20,000 rows)."""
    profile = _step("profile")
    (rows_a, _, low), (rows_b, _, high) = MEASURED_FIT_WIDE3
    assert profile.fit_row_bytes >= (high - low) * 1024 * 1024 / (rows_b - rows_a)
    (rows, narrow, few), (_, wide, many) = MEASURED_FIT_COLUMNS_WIDE3
    assert profile.fit_bytes >= (many - few) * 1024 * 1024 / (wide - narrow) / rows
    # ...and a further column of the fit costs a quarter of what it cost while its columns were lists (60 bytes).
    assert profile.fit_bytes <= 60.0 / 3
