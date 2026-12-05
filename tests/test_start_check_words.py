"""What the start-of-run check says before a run, in numbers and next steps (lane MEM).

The check (`synthtwin.sizing`, `cli._weighed_before_starting`) weighs a run
against this computer's memory before any hour of work. Lane MEM keeps the
two lines that decide whether a run starts exactly where they were and gives
the person three answers instead of two, each with its numbers:

- IT FITS: at a terminal, before a long run, the line of each step's hours
  and memory says the run fits with room for other programs;
- IT FITS ONLY IF THE OTHER PROGRAMS ARE CLOSED (within the share one step
  may take, past what is left beside the usual programs): the run starts
  with a caution saying so, on any screen;
- IT DOES NOT FIT: the run is refused, as before, and the refusal carries
  the hours, how much memory is missing, the least memory that holds it (in
  the size computers are sold with), how many of its columns fit, and the
  planned low-memory mode named as planned and not built;

and, where the memory cannot be read (Windows), a run an ordinary 8 GB
computer would not hold with its programs open starts with a caution saying
what an 8, 16, 24 GB... computer would do and where Windows shows the
memory. Every case here reads its sizes from the check's own model, so it
holds whatever the model's constants become.
"""

import pathlib

import pytest

import fixtures
from synthtwin import cli, errors, results, sizing
from synthtwin.cli import main

GIB = 1024 ** 3
JOURNEY = cli._JOURNEY_STEPS


def _ordinary(columns: int) -> sizing.Cells:
    """Cells as an ordinary table's opening shows them: short, each column repeating a few spellings, one record number."""
    return sizing.Cells(4.2, 1, 1 / columns, 7.0, tuple([(5.0, 4.0)] * (columns - 1) + [(float("inf"), 7.0)]))


def _largest(rows: int, columns: int, steps=JOURNEY, cells=None) -> sizing.Need:
    needs = [one for one in sizing.needs_of(rows, columns, cells) if one.step.name in steps]
    return max(needs, key=lambda one: one.peak_bytes)


def _needs(rows: int, columns: int, steps=JOURNEY, cells=None) -> "tuple[sizing.Need, ...]":
    return tuple(one for one in sizing.needs_of(rows, columns, cells) if one.step.name in steps)


def _rows_where(room: str, memory: int, columns: int = 50, quiet: bool = True) -> int:
    """The fewest rows (in steps of 50,000) at which the journey's largest expected peak meets ``room`` on ``memory``,
    and, where ``quiet``, no step's peak at most passes the budget (no may-not-fit caution)."""
    cells = _ordinary(columns)
    for rows in range(50_000, 40_000_000, 50_000):
        needs = _needs(rows, columns, cells=cells)
        if sizing.room_of(_largest(rows, columns, cells=cells).peak_bytes, memory) != room:
            continue
        if quiet and sizing.first_maybe_over(needs, memory) is not None:
            continue
        return rows
    raise AssertionError(f"no table of {columns} columns meets {room} on {memory / GIB} GB")


def _weighed(monkeypatch, memory, rows, columns, steps=JOURNEY, cells=None, terminal=False, glanced=True):
    """The check run as a command runs it, inside a session; returns (started, session)."""
    monkeypatch.setattr(cli, "_total_memory", lambda: memory)
    monkeypatch.setattr(cli, "_progress_at_a_terminal", lambda stream=1: terminal)
    session = cli._Session(screen=[], ask=None)
    cli._OPEN.sessions.append(session)
    try:
        started = cli._weighed_before_starting("visits.csv", rows, columns, glanced, steps, cells)
    finally:
        cli._OPEN.sessions.remove(session)
    return started, session


def _out(session) -> str:
    """What the check showed on the screen's ordinary output (a terminal's line before a long run)."""
    return "".join(text for stream, text in session.screen if stream == cli._OUT)


# -- the three answers and their lines -----------------------------------------------------------


def test_the_room_words_are_the_checks_own():
    assert set(errors.ROOM_WORDS) == {sizing.ROOM_FITS, sizing.ROOM_CLOSE_OTHERS, sizing.ROOM_DOES_NOT_FIT}


def test_three_answers_at_their_lines_on_eight_sixteen_and_four_gigabytes():
    eight = 8 * GIB
    assert sizing.budget_of(eight) == 6 * GIB and sizing.open_room_of(eight) == 4 * GIB
    assert sizing.room_of(4 * GIB, eight) == sizing.ROOM_FITS
    assert sizing.room_of(4 * GIB + 1, eight) == sizing.ROOM_CLOSE_OTHERS
    assert sizing.room_of(6 * GIB, eight) == sizing.ROOM_CLOSE_OTHERS
    assert sizing.room_of(6 * GIB + 1, eight) == sizing.ROOM_DOES_NOT_FIT
    # ...on 16 GB a quarter left is the usual programs' 4 GB: no band where closing them is needed.
    assert sizing.open_room_of(16 * GIB) == sizing.budget_of(16 * GIB) == 12 * GIB
    assert sizing.room_of(12 * GIB, 16 * GIB) == sizing.ROOM_FITS
    assert sizing.room_of(12 * GIB + 1, 16 * GIB) == sizing.ROOM_DOES_NOT_FIT
    # ...on 4 GB the usual programs leave nothing: any run fits only with them closed, up to the budget.
    assert sizing.open_room_of(4 * GIB) == 0
    assert sizing.room_of(1, 4 * GIB) == sizing.ROOM_CLOSE_OTHERS
    assert sizing.room_of(0, None) == sizing.ROOM_UNREAD and sizing.open_room_of(None) is None


SWEEP_ROWS = (20_000, 100_000, 250_000, 500_000, 1_000_000, 2_000_000, 3_000_000, 4_000_000, 6_000_000, 10_000_000)
SWEEP_COLUMNS = (20, 50, 100, 300)
SWEEP_MEMORY = (4, 8, 16, 24, 32, 64)


@pytest.mark.parametrize("columns", SWEEP_COLUMNS)
def test_the_refusal_line_is_the_one_the_check_always_drew(columns):
    """A GENERATED SWEEP: on every size and memory the answer 'does not fit' is exactly the run `first_over` stops."""
    for rows in SWEEP_ROWS:
        for cells in (None, _ordinary(columns)):
            needs = _needs(rows, columns, cells=cells)
            largest = max(one.peak_bytes for one in needs)
            for gigabytes in SWEEP_MEMORY:
                memory = gigabytes * GIB
                refused = sizing.first_over(needs, memory) is not None
                assert (sizing.room_of(largest, memory) == sizing.ROOM_DOES_NOT_FIT) == refused, (rows, gigabytes)
                if not refused:
                    assert sizing.room_of(largest, memory) in (sizing.ROOM_FITS, sizing.ROOM_CLOSE_OTHERS)


@pytest.mark.parametrize("peak_gib", (0.3, 1.0, 3.9, 4.0, 5.4, 6.0, 7.7, 13.2, 114.4))
def test_the_least_memories_are_the_least(peak_gib):
    peak = int(peak_gib * GIB)
    least = sizing.least_installed(peak)
    assert sizing.budget_of(least) >= peak and sizing.budget_of(least - 1) < peak
    opened = sizing.least_installed_open(peak)
    assert sizing.open_room_of(opened) >= peak and sizing.open_room_of(opened - 1) < peak
    assert opened >= least and opened >= peak + sizing.USUAL_PROGRAMS_BYTES


def test_a_size_said_rounded_up_and_in_the_size_computers_are_sold_with():
    assert sizing.gigabytes_up(int(1.04 * GIB)) == "1.1 GB"
    assert sizing.gigabytes_up(GIB) == "1.0 GB"
    assert sizing.gigabytes_up(1) == "0.1 GB" and sizing.gigabytes_up(0) == "0.0 GB"
    assert sizing.sold_size(8 * GIB) == "8 GB"
    assert sizing.sold_size(8 * GIB + 1) == "16 GB"
    assert sizing.sold_size(int(9.3 * GIB)) == "16 GB"
    assert sizing.sold_size(int(152.5 * GIB)) == "192 GB"
    assert sizing.sold_size(2000 * GIB) == ""


@pytest.mark.parametrize("rows,columns,gigabytes", [
    (3_000_000, 50, 8), (200_000, 300, 8), (10_000_000, 50, 16), (2_000_000, 300, 24), (500_000_000, 50, 8),
])
def test_the_columns_that_fit_are_the_most_that_fit(rows, columns, gigabytes):
    memory = gigabytes * GIB
    budget = sizing.budget_of(memory)
    cells = _ordinary(columns)
    most = sizing.columns_that_fit(rows, columns, cells, memory, JOURNEY)
    assert most is not None and 0 <= most <= columns

    def fits(width):
        return all(one.peak_bytes <= budget for one in _needs(rows, width, cells=cells))

    assert most == 0 or fits(most)
    assert most == columns or not fits(most + 1)
    assert sizing.columns_that_fit(rows, columns, cells, None, JOURNEY) is None


def test_the_columns_that_fit_can_be_none_at_all():
    assert sizing.columns_that_fit(2_000_000_000, 50, _ordinary(50), 8 * GIB, JOURNEY) == 0


def test_what_each_sold_computer_does_with_a_run():
    for peak_gib in (0.5, 5.4, 7.7, 13.0, 23.6, 114.4, 2000.0):
        peak = int(peak_gib * GIB)
        rooms = sizing.rooms_on_sold(peak)
        sizes = [size for size, _room in rooms]
        assert sizes == list(sizing.SOLD_GIGABYTES[: len(sizes)]) and len(sizes) >= 3
        assert all(room == sizing.room_of(peak, size * GIB) for size, room in rooms)
        fitting = [place for place, (_size, room) in enumerate(rooms) if room == sizing.ROOM_FITS]
        if fitting:
            # ...up to the first it fits, given at least the first three sizes.
            assert rooms[-1][1] == sizing.ROOM_FITS
            assert len(rooms) == max(3, fitting[0] + 1)
        else:
            assert len(rooms) == len(sizing.SOLD_GIGABYTES)


def test_the_sentence_of_what_each_computer_does():
    said = errors._rooms_said(((8, "does-not-fit"), (16, "fits-if-others-closed"), (24, "fits")))
    assert said == ("On a computer of 8 GB it does not fit; on 16 GB it fits only if other programs are closed; "
                    "on 24 GB or more it fits.")
    assert errors._rooms_said(((8, "fits-if-others-closed"), (16, "fits"), (24, "fits"))) == (
        "On a computer of 8 GB it fits only if other programs are closed; on 16 GB or more it fits.")
    assert errors._rooms_said(((8, "does-not-fit"), (16, "does-not-fit"), (24, "fits"))) == (
        "On a computer of 8 or 16 GB it does not fit; on 24 GB or more it fits.")
    assert errors._rooms_said(((8, "does-not-fit"), (16, "does-not-fit"), (24, "does-not-fit"))) == (
        "On a computer of 8 to 24 GB it does not fit.")
    assert errors._rooms_said(((8, "fits"), (16, "fits"), (24, "fits"))) == "On a computer of 8 GB or more it fits."
    assert errors._rooms_said(()) == ""


# -- each answer, through the check as a command runs it ------------------------------------------


def test_a_run_that_does_not_fit_is_refused_with_its_numbers_and_its_next_steps(monkeypatch):
    """IT DOES NOT FIT: refused, as before; the words carry the need, the hours, what is missing, the least memory
    (and the size computers are sold with), how many columns fit, and the low-memory mode named as not built."""
    memory = 8 * GIB
    rows, columns = 3_000_000, 50
    cells = _ordinary(columns)
    started, session = _weighed(monkeypatch, memory, rows, columns, cells=cells)
    assert started is False and session.step == results.STEP_MEMORY and not session.warnings
    said = " ".join(session.refusal_words)
    needs = _needs(rows, columns, cells=cells)
    over = sizing.first_over(needs, memory)
    assert over is not None
    budget = sizing.budget_of(memory)
    assert f"would need about {sizing.gigabytes(over.peak_bytes)} of memory at its peak" in said
    assert f"would take {sizing.hours(sum(one.seconds for one in needs))}" in said
    assert "It does not fit on this computer: this computer has 8.0 GB in all" in said and "at most 6.0 GB" in said
    assert f"about {sizing.gigabytes_up(over.peak_bytes - budget)} too little" in said
    least = sizing.least_installed(over.peak_bytes)
    assert f"at least {sizing.gigabytes_up(least)} of memory (that is, a computer sold with {sizing.sold_size(least)})" in said
    fewer = sizing.columns_that_fit(rows, columns, cells, memory, JOURNEY)
    assert fewer is not None and 0 < fewer < columns
    assert f"about {fewer:,} of its 50 columns fit this computer" in said
    assert "stops here, before the work starts" in said and "Nothing was written." in said
    assert "A low-memory mode" in said and "is planned but does not exist yet" in said


def test_a_run_that_fits_only_with_the_other_programs_closed_starts_with_a_caution_on_any_screen(monkeypatch):
    """IT FITS ONLY IF THE OTHER PROGRAMS ARE CLOSED: the run starts; one caution, on any screen, says so."""
    memory = 8 * GIB
    rows = _rows_where(sizing.ROOM_CLOSE_OTHERS, memory)
    cells = _ordinary(50)
    largest = _largest(rows, 50, cells=cells)
    started, session = _weighed(monkeypatch, memory, rows, 50, cells=cells, terminal=False)
    assert started is True and not session.refusal_words
    assert [one.key for one in session.warnings] == [results.CAUTION_CLOSE_OTHER_PROGRAMS]
    said = session.warnings[0].words
    assert f"needs about {sizing.gigabytes(largest.peak_bytes)} of memory at its peak" in said
    assert "This computer has 8.0 GB in all, so it fits only if other programs are closed" in said
    assert "The run starts now." in said and "Please close the other programs now" in said
    assert f"at least {sizing.gigabytes_up(sizing.least_installed_open(largest.peak_bytes))} of memory" in said
    assert _out(session) == ""
    # ...and at a terminal the line before a long run does not say it fits with room to spare.
    started, session = _weighed(monkeypatch, memory, rows, 50, cells=cells, terminal=True)
    assert started is True and "Expected on a computer as fast" in _out(session)
    assert "with room left for other programs" not in _out(session)


def test_a_run_that_fits_says_so_at_a_terminal_and_gives_no_caution(monkeypatch):
    """IT FITS: no caution; before a long run, at a terminal, the line says the steps' hours together and that it fits."""
    rows = 2_000_000
    cells = _ordinary(50)
    assert sizing.room_of(_largest(rows, 50, cells=cells).peak_bytes, 64 * GIB) == sizing.ROOM_FITS
    started, session = _weighed(monkeypatch, 64 * GIB, rows, 50, cells=cells, terminal=True)
    assert started is True and not session.warnings
    said = _out(session)
    total = sum(one.seconds for one in _needs(rows, 50, cells=cells))
    assert f"; {sizing.hours(total)} in all." in said
    assert "This computer has 64.0 GB of memory: the run fits, with room left for other programs beside it." in said


def test_where_the_memory_is_not_read_a_run_past_an_ordinary_computer_is_told_on_any_screen(monkeypatch):
    """WINDOWS: nothing decided, the run starts; a run an 8 GB computer would not hold with its programs open is told
    what each common computer would do with it and where Windows shows the memory, at a terminal or not."""
    rows = _rows_where(sizing.ROOM_CLOSE_OTHERS, sizing.ORDINARY_INSTALLED_BYTES, quiet=False)
    cells = _ordinary(50)
    largest = _largest(rows, 50, cells=cells)
    started, session = _weighed(monkeypatch, None, rows, 50, cells=cells, terminal=False)
    assert started is True and not session.refusal_words
    assert [one.key for one in session.warnings] == [results.CAUTION_MEMORY_NOT_READ]
    said = session.warnings[0].words
    assert "open Settings, then System, then About, and read Installed RAM" in said
    assert errors._rooms_said(sizing.rooms_on_sold(largest.peak_bytes)) in said
    assert "On a computer of 8 GB it fits only if other programs are closed" in said
    assert f"less than {sizing.gigabytes_up(sizing.least_installed(largest.peak_bytes))} of memory, please stop it" in said
    assert f"less than {sizing.gigabytes_up(sizing.least_installed_open(largest.peak_bytes))}, close the other" in said
    assert "is planned but does not exist yet" in said
    assert _out(session) == ""
    # ...a run past even the budget of 8 GB is told it does not fit there.
    big = _rows_where(sizing.ROOM_DOES_NOT_FIT, sizing.ORDINARY_INSTALLED_BYTES, quiet=False)
    started, session = _weighed(monkeypatch, None, big, 50, cells=cells)
    assert started is True and "On a computer of 8 GB it does not fit" in session.warnings[0].words


def test_where_the_memory_is_not_read_a_run_an_ordinary_computer_holds_gets_no_caution(monkeypatch):
    rows = 500_000
    cells = _ordinary(50)
    assert sizing.room_of(_largest(rows, 50, cells=cells).peak_bytes, sizing.ORDINARY_INSTALLED_BYTES) == sizing.ROOM_FITS
    started, session = _weighed(monkeypatch, None, rows, 50, cells=cells, terminal=True)
    assert started is True and not session.warnings
    assert "This computer's memory could not be read: if it has less than" in _out(session)


def test_a_crowded_run_that_may_not_fit_is_told_both_in_one_caution(monkeypatch):
    """The may-not-fit caution (lane WIDE-2), where even the expected peak fits only with the programs closed, says
    to close them, and no second caution repeats it."""
    memory = 8 * GIB
    cells = sizing.Cells(4.2, 1, 0.0, 0.0)  # an opening that told no column's spellings: the peak at most counts each
    found = None
    for rows in range(50_000, 10_000_000, 50_000):
        needs = _needs(rows, 50, cells=cells)
        largest = max(one.peak_bytes for one in needs)
        if (sizing.room_of(largest, memory) == sizing.ROOM_CLOSE_OTHERS
                and sizing.first_maybe_over(needs, memory) is not None):
            found = rows
            break
    assert found is not None
    started, session = _weighed(monkeypatch, memory, found, 50, cells=cells)
    assert started is True
    assert [one.key for one in session.warnings] == [results.CAUTION_MAY_NOT_FIT]
    assert "fits this computer only with the other programs closed" in session.warnings[0].words


def test_a_run_that_fits_with_room_and_may_not_fit_is_not_told_to_close_programs(monkeypatch):
    memory = 16 * GIB
    cells = sizing.Cells(4.2, 1, 0.0, 0.0)
    for rows in range(50_000, 10_000_000, 50_000):
        needs = _needs(rows, 50, cells=cells)
        if (sizing.room_of(max(one.peak_bytes for one in needs), memory) == sizing.ROOM_FITS
                and sizing.first_maybe_over(needs, memory) is not None):
            started, session = _weighed(monkeypatch, memory, rows, 50, cells=cells)
            assert [one.key for one in session.warnings] == [results.CAUTION_MAY_NOT_FIT]
            assert "only with the other programs closed" not in session.warnings[0].words
            return
    raise AssertionError("no size may not fit 16 GB while fitting it with room")


# -- the words, read alone ------------------------------------------------------------------------


def test_the_hours_are_said_for_one_step_and_for_several():
    assert errors._hours_said("", ("building the twin",)) == ""
    assert errors._hours_said("about 3.5 hours", ("building the twin",)).startswith(" This step would take about 3.5")
    assert " -- describing the table, building the twin and checking the twin -- would take about 9.0 hours" in (
        errors._hours_said("about 9.0 hours", ("describing the table", "building the twin", "checking the twin")))


def test_the_refusal_says_when_no_number_of_columns_would_do():
    said = errors.too_large_for_this_computer("t.csv", 2_000_000_000, 50, True, "building the twin", "900.0 GB",
                                              "8.0 GB", "6.0 GB", "1200.0 GB", "Nothing was written.", fewer=0)
    assert "even one column would not fit this computer, so fewer columns alone will not do" in said
    # ...and without lane MEM's numbers, as an older caller hands it, it still reads whole.
    said = errors.too_large_for_this_computer("t.csv", 2_000_000_000, 50, True, "building the twin", "900.0 GB",
                                              "8.0 GB", "6.0 GB", "1200.0 GB", "Nothing was written.")
    assert "too little" not in said and "Or keep only the columns your analysis needs" in said


def test_the_least_memory_is_said_once_where_keeping_programs_open_needs_no_more():
    said = errors.too_large_for_this_computer("t.csv", 50_000_000, 50, True, "building the twin", "114.4 GB",
                                              "8.0 GB", "6.0 GB", "152.6 GB", "Nothing was written.",
                                              open_least="152.6 GB", sold="192 GB")
    assert "to keep other programs open" not in said and "a computer sold with 192 GB" in said


# -- the commands: what runs is the run it was ------------------------------------------------------


def _profiled(tmp_path: pathlib.Path, name: str) -> "dict[str, bytes]":
    table = fixtures.write(tmp_path / name, "clinic.csv", fixtures.every_role_table())
    assert main(["profile", str(table)]) == 0
    return {place.name: place.read_bytes() for place in sorted((tmp_path / name).iterdir())}


def test_profile_writes_the_same_files_after_each_caution(tmp_path, monkeypatch, capsys):
    """Through the shipped command: the close-programs caution and the memory-not-read caution are given on the
    screen, and the description, its summary and its questions are the same bytes as a run given neither."""
    (tmp_path / "plain").mkdir()
    (tmp_path / "closed").mkdir()
    (tmp_path / "unread").mkdir()
    monkeypatch.setattr(cli, "_total_memory", lambda: 64 * GIB)
    plain = _profiled(tmp_path, "plain")
    assert "fits only if other programs are closed" not in capsys.readouterr().err
    # ...a computer whose usual programs leave no room: every run fits only with them closed.
    monkeypatch.setattr(cli, "_total_memory", lambda: 8 * GIB)
    monkeypatch.setattr(sizing, "USUAL_PROGRAMS_BYTES", 8 * GIB)
    closed = _profiled(tmp_path, "closed")
    assert "so it fits only if other programs are closed" in capsys.readouterr().err
    # ...and a computer whose memory is not read, the ordinary computer taken as holding nothing.
    monkeypatch.setattr(cli, "_total_memory", lambda: None)
    monkeypatch.setattr(sizing, "ORDINARY_INSTALLED_BYTES", 0)
    unread = _profiled(tmp_path, "unread")
    assert "read Installed RAM" in capsys.readouterr().err
    assert sorted(plain) == sorted(closed) == sorted(unread)
    for name in plain:
        if name.endswith(".csv"):
            continue
        assert plain[name] == closed[name] == unread[name], name
