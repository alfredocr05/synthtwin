"""Gate file of lane FIXI1 (class G1 of the third public-data round; lane FIXF1's carried items 4 and 10): the times of
one day keep their order and interval, and a stored stay agrees with its dates.

WHAT WAS BROKEN (release 40l, measured on the perioperative record's surgeries, 65,728 rows, its dates zone built
straight from the table and through `synthtwin twin`):

* An admission and a discharge are drawn from their own clock (the admission heads its chain; the discharge is chained
  to it by whole days), the in-room and out-of-room times from theirs (minutes after the surgery day): an order of two
  times a few real rows break is held by the day only, so the twin put 26.8 per cent of its in-room times before their
  admission's time on the same day (real 0.02) and 15.6 per cent of its discharges before their patient left the room
  (real 0.15); through the whole twin 29.5 and 11.3.
* The stay in days, drawn by the relations zone apart from the dates, was placed on them (`durations_held`) only where
  no order broke: the twin's surgery day fell past its admission plus the twin's stay on 7.8 per cent of rows, a
  same-day stay's discharge time before its admission's on others, and the stay agreed with its dates on 85.2 per cent
  of rows (real 100).
* A stay the source writes `34.0` was drawn between two points of its quantile function and written `34.6` on 5.7 per
  cent of rows (54 per cent of stays of 30 days or more), so no stored stay could be placed there.
* A chained time whose reference is blank on a row (an anesthesia's stop where the room times are blank) was drawn
  from its own calendar and clock: on such rows the twin's anesthesia lasted a median of 458 minutes, a third of them
  more than a day, a fifth no minute or less (real: 121 minutes, none past a day, none).

WHAT IS HELD (each clause red on release 40l's code and on its mutant):

* a column of its own clock is linked to the clocked column it shares a day with, and on a shared day its time is its
  partner's plus a real interval: no in-room time before its admission, no discharge before leaving the room, the
  intervals' median near the real (mutant: `inside_dates.CLOCKS_LINKED` off);
* a row whose first partner is missing is linked to the next (mutant: one partner a link);
* the links move no day and keep no date: every date's day as drawn, the record's grids intervals within a day;
* a date that blocks a stored stay yields inside the stay: the stay agrees with its dates on every row it can and no
  surgery falls outside its stay (mutant: `inside_dates.DURATIONS_YIELD` off);
* a number column whose every number is whole is drawn whole (mutant: `inside_relations.WHOLE_KEPT` off);
* a chained time whose reference is blank is placed by a second chain measured on such rows: its interval to the
  other time of its row stays real (mutant: `inside_dates.CHAINS_ALONE` off);
* the finishing order runs the clock links after the stored durations (`tests/test_review_40.py` pins the order).

Every table here is drawn by the standard library's `random` from a seed, at run time; nothing is committed.
"""

from __future__ import annotations

import csv
import datetime
import io
import json
import pathlib
import random
import statistics
import typing

import pytest

from synthtwin import cli, inside, inside_dates, inside_relations, installation

FIRST = datetime.datetime(2018, 1, 1)
DATES = ("adm", "disch", "surg_day", "in_room", "out_room", "an_start", "an_stop")


def _iso(moment: datetime.datetime) -> str:
    return moment.strftime("%Y-%m-%d %H:%M:%S")


def _surgeries(rows: int, seed: int, stop_missing: float = 0.0,
               rooms_missing: float = 0.0) -> "dict[str, list[str]]":
    """One row an operation, one to three a patient: three in five admitted the morning of the surgery day, 30 to 180
    minutes before entering the room, the others one to four days before between 08:00 and 20:55; in the room from 07:00 for 40
    to 300 minutes, anesthesia 5 to 30 minutes before entering and 3 to 20 after leaving; one in three going home the
    same day 1 to 6 hours after leaving the room, the others 1 to 8 days later between 09:00 and 17:59; the stay in
    calendar days written beside. ``stop_missing``: the share of rows whose anesthesia stop is blank;
    ``rooms_missing``: the share of rows whose two room times are blank (an anesthesia given outside a room), drawn
    only where it is given, so every other table stays as it was."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in ("pat_key", *DATES, "stay_days")}
    patient = 0
    while len(out["pat_key"]) < rows:
        patient += 1
        for _operation in range(draw.choice((1, 1, 1, 2, 3))):
            if len(out["pat_key"]) >= rows:
                break
            surgery = FIRST + datetime.timedelta(days=draw.randint(0, 3 * 365))
            in_room = surgery + datetime.timedelta(hours=draw.choice((7, 7, 7, 8, 9, 10, 12, 14, 16)),
                                                   minutes=draw.randint(0, 59))
            if draw.random() < 0.6:
                admitted = in_room - datetime.timedelta(minutes=draw.randint(30, 180))
            else:
                admitted = surgery - datetime.timedelta(days=draw.randint(1, 4)) + datetime.timedelta(
                    hours=draw.randint(8, 20), minutes=5 * draw.randint(0, 11))
            out_room = in_room + datetime.timedelta(minutes=draw.randint(40, 300))
            an_start = in_room - datetime.timedelta(minutes=draw.randint(5, 30))
            an_stop = out_room + datetime.timedelta(minutes=draw.randint(3, 20))
            if draw.random() < 1 / 3:
                went_home = out_room + datetime.timedelta(minutes=draw.randint(60, 360))
            else:
                day = out_room.date() + datetime.timedelta(days=draw.randint(1, 8))
                went_home = datetime.datetime(day.year, day.month, day.day, draw.randint(9, 17), draw.randint(0, 59))
            moments = {"adm": admitted, "disch": went_home, "surg_day": surgery, "in_room": in_room,
                       "out_room": out_room, "an_start": an_start, "an_stop": an_stop}
            out["pat_key"] += [f"P{40000 + patient}"]
            for name in DATES:
                out[name] += [_iso(moments[name])]
            if draw.random() < stop_missing:
                out["an_stop"][len(out["an_stop"]) - 1] = ""
            if rooms_missing and draw.random() < rooms_missing:
                out["in_room"][len(out["in_room"]) - 1] = ""
                out["out_room"][len(out["out_room"]) - 1] = ""
            out["stay_days"] += [f"{(went_home.date() - admitted.date()).days}.0"]
    return out


def _moment(cell: str) -> "datetime.datetime | None":
    return datetime.datetime.fromisoformat(cell) if cell else None


def _rows(cells: "dict[str, list[str]]", count: int) -> "list[dict[str, datetime.datetime | None]]":
    return [{name: _moment(cells[name][row]) for name in DATES} for row in range(count)]


def _zone(columns: "dict[str, list[str]]") -> "dict[str, object]":
    zone = inside_dates.build_zone(columns, "pat_key", {name: "iso-datetime" for name in DATES}, ("pat_key",), True)
    return json.loads(json.dumps(zone))  # type: ignore[no-any-return]


def _linked(zone: "dict[str, object]", rows: int, people: "list[str]", seed: int) -> "dict[str, list[str]]":
    cells = {name: list(column) for name, column in inside_dates.write_dates(zone, rows, people, seed=seed).items()}
    cells.update(inside_dates.clocks_linked(zone, cells, rows, seed))
    return cells


def _broken(rows: "list[dict[str, datetime.datetime | None]]", first: str, second: str) -> float:
    """The share of rows holding both whose `second` stands before `first` on the same day."""
    both = [row for row in rows if row[first] is not None and row[second] is not None]
    bad = [row for row in both if row[second].date() == row[first].date() and row[second] < row[first]]  # type: ignore[union-attr,operator]
    return len(bad) / max(1, len(both))


def _same_day_minutes(rows: "list[dict[str, datetime.datetime | None]]", first: str, second: str) -> "list[float]":
    return [(row[second] - row[first]).total_seconds() / 60 for row in rows  # type: ignore[operator]
            if row[first] is not None and row[second] is not None and row[first].date() == row[second].date()]  # type: ignore[union-attr]


@pytest.fixture(scope="module")
def surgeries() -> "dict[str, list[str]]":
    return _surgeries(6000, 20261215)


def test_a_column_of_its_own_clock_keeps_its_interval_to_the_time_it_shares_a_day_with(
        surgeries: "dict[str, list[str]]") -> None:
    """The admission (heading its chain) is linked to the in-room time, the discharge (chained to it by days) to the
    anesthesia stop or leaving the room; on the twin no in-room time comes before its admission on their day and no
    discharge before leaving the room (release 40l: about a quarter and a sixth of such rows), the admission's
    minutes before the room and the discharge's after it keep a median within a fifth of the real, and the in-room
    times between 07:00 and 09:59 stay within four points of the real share. RED on release 40l (no `clocks_linked`)
    and with `CLOCKS_LINKED` off (each order broken on a sixth of the rows or more)."""
    zone = _zone(surgeries)
    links = {link[0]: [partner[0] for partner in link[1]] for link in zone["clock_links"]}  # type: ignore[union-attr,index]
    assert links["adm"][0] == "in_room" or links["adm"][0] == "an_start", links
    assert links["disch"][0] in ("out_room", "an_stop"), links
    real = _rows(surgeries, 6000)
    for seed in (0, 1):
        twin = _rows(_linked(zone, 6000, surgeries["pat_key"], seed), 6000)
        assert _not_after(twin, "adm", "in_room") <= 0.002, seed
        assert _not_after(twin, "out_room", "disch") <= 0.002, seed
        for first, second in (("adm", "in_room"), ("out_room", "disch")):
            wanted = statistics.median(_same_day_minutes(real, first, second))
            got = statistics.median(_same_day_minutes(twin, first, second))
            assert abs(got - wanted) <= 0.2 * wanted, (seed, first, second, got, wanted)
        real_morning = sum(1 for row in real if 7 <= row["in_room"].hour <= 9) / 6000  # type: ignore[union-attr]
        morning = sum(1 for row in twin if row["in_room"] is not None and 7 <= row["in_room"].hour <= 9) / 6000
        assert abs(morning - real_morning) <= 0.04, (seed, morning, real_morning)


def _not_after(rows: "list[dict[str, datetime.datetime | None]]", first: str, second: str) -> float:
    """The share of rows holding both whose `second` stands at or before `first` on the same day (broken, or lifted
    onto its very minute)."""
    both = [row for row in rows if row[first] is not None and row[second] is not None]
    bad = [row for row in both if row[second].date() == row[first].date() and row[second] <= row[first]]  # type: ignore[union-attr,operator]
    return len(bad) / max(1, len(both))


def test_with_the_links_off_the_times_of_one_day_fall_apart(surgeries: "dict[str, list[str]]",
                                                            monkeypatch: pytest.MonkeyPatch) -> None:
    """The mutant: `CLOCKS_LINKED` off writes no link and moves nothing: an order no row of this table breaks is held
    by lifting the later time onto the earlier's minute (release 40l's rule), so on a twentieth of the rows or more (a
    quarter, measured) the in-room time sits at or before its admission's."""
    monkeypatch.setattr(inside_dates, "CLOCKS_LINKED", False)
    zone = _zone(surgeries)
    assert "clock_links" not in zone
    twin = _rows(_linked(zone, 6000, surgeries["pat_key"], 0), 6000)
    assert _not_after(twin, "adm", "in_room") >= 0.05


def test_a_row_whose_first_partner_is_missing_is_linked_to_the_next() -> None:
    """A fifth of the anesthesia stops blank: the discharge's link ranks a second partner, and no discharge of such a
    row comes before its patient left the room on their day. RED with one partner a link (`LINK_PARTNERS_MOST` 1:
    about one such row in twenty broken)."""
    columns = _surgeries(6000, 31, stop_missing=0.2)
    zone = _zone(columns)
    links = {link[0]: [partner[0] for partner in link[1]] for link in zone["clock_links"]}  # type: ignore[union-attr,index]
    assert len(links["disch"]) >= 2, links
    twin = _rows(_linked(zone, 6000, columns["pat_key"], 2), 6000)
    stopless = [row for row in twin if row["an_stop"] is None]
    assert len(stopless) >= 600
    assert _broken(stopless, "out_room", "disch") <= 0.002


def _anesthesia_minutes(rows: "list[dict[str, datetime.datetime | None]]", roomless: bool) -> "list[float]":
    """The anesthesias' minutes (stop less start) of the rows whose two room times are blank (``roomless``) or not."""
    return [(row["an_stop"] - row["an_start"]).total_seconds() / 60 for row in rows  # type: ignore[operator]
            if row["an_start"] is not None and row["an_stop"] is not None
            and (row["in_room"] is None and row["out_room"] is None) == roomless]


def test_a_time_whose_reference_is_blank_keeps_its_interval_to_another_of_its_row(
        monkeypatch: pytest.MonkeyPatch) -> None:
    """A tenth of the operations with both room times blank (an anesthesia's start chained to the entering, its stop to
    the leaving): the zone keeps a second chain for each, and on the twin's rows whose room times are blank no
    anesthesia stops at or before its start or more than a day after it, and their median stays within a fifth of the
    real. RED on release 40l and with `CHAINS_ALONE` off (each drawn from its own calendar and clock: such rows at or
    before their start or days long on a tenth or more)."""
    columns = _surgeries(6000, 41, rooms_missing=0.1)
    zone = _zone(columns)
    entries = typing.cast("dict[str, dict[str, object]]", zone["columns"])
    assert "alone" in entries["an_stop"] and "alone" in entries["an_start"], sorted(entries["an_stop"])
    wanted = statistics.median(_anesthesia_minutes(_rows(columns, 6000), True))
    got = _anesthesia_minutes(_rows(_linked(zone, 6000, columns["pat_key"], 3), 6000), True)
    assert len(got) >= 400
    assert [minutes for minutes in got if minutes <= 0 or minutes > 1440] == []
    assert abs(statistics.median(got) - wanted) <= 0.2 * wanted, (statistics.median(got), wanted)
    monkeypatch.setattr(inside_dates, "CHAINS_ALONE", False)
    zone = _zone(columns)
    off = _anesthesia_minutes(_rows(_linked(zone, 6000, columns["pat_key"], 3), 6000), True)
    assert len([minutes for minutes in off if minutes <= 0 or minutes > 1440]) >= 0.1 * len(off)


def test_the_links_move_no_day_and_keep_no_date(surgeries: "dict[str, list[str]]") -> None:
    """Every twin date keeps the day the writer drew (only a time of day moves), and the record's link holds column
    names and intervals within one day, never a date."""
    zone = _zone(surgeries)
    for link in zone["clock_links"]:  # type: ignore[union-attr]
        assert isinstance(link[0], str)
        for partner, grid in link[1]:
            assert isinstance(partner, str)
            assert all(isinstance(gap, int) and abs(gap) < inside_dates.DAY_TICKS for gap in grid)
    written = {name: list(column) for name, column in
               inside_dates.write_dates(zone, 6000, surgeries["pat_key"], seed=3).items()}
    # ...the links held again at another seed (the writer held them at its own): new intervals, the same days.
    moved = inside_dates.clocks_linked(zone, written, 6000, 4)
    assert "adm" in moved and "disch" in moved, sorted(moved)
    for name in moved:
        changed = 0
        for before, after in zip(written[name], moved[name]):
            if before:
                assert before[:10] == after[:10], name
                changed += int(before != after)
        assert changed > 0, name


def _stays(seed: int) -> "tuple[float, float, dict[str, list[str]], list[str], dict[str, list[str]]]":
    """The operations table's dates zone with its stored stay as the profile step builds it; a twin's dates; the
    table's own stays dealt to other rows (drawn apart from the dates, as the relations zone draws them); the share of
    rows whose stay equals its dates once `durations_held` placed them, the share of surgeries inside their stay, the
    cells as placed, the stays dealt and the dates as the writer drew them."""
    columns = _surgeries(6000, 41)
    gathered = inside_dates.census("pat_key", {name: "iso-datetime" for name in DATES}, ("pat_key",), True)
    for name in ("pat_key", *DATES, "stay_days"):
        inside_dates.take_column(gathered, name, columns[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(6000)
    sources = [inside_dates.TieSource("stay_days", "number", inside_dates.tie_held(columns["stay_days"], at, "number"),
                                      [], [], 0)]
    rules = inside_dates.durations_of(zone, gathered, at, sources)
    assert [rule["column"] for rule in rules] == ["stay_days"], rules
    zone["durations"] = rules
    written = inside_dates.write_dates(zone, 6000, columns["pat_key"], seed=seed)
    dealt = random.Random(seed).sample(columns["stay_days"], 6000)
    cells = {name: list(written[name]) if name in written else list(columns[name])
             for name in inside_dates.duration_columns(zone)}
    cells["stay_days"] = dealt
    cells.update(inside_dates.durations_held(zone, cells, 6000, seed))
    held = inside = read = 0
    for row in range(6000):
        admitted, went_home, surgery = (_moment(cells["adm"][row]), _moment(cells["disch"][row]),
                                        _moment(cells["surg_day"][row]))
        if admitted is None or went_home is None or surgery is None:
            continue
        read += 1
        held += int(float(dealt[row]) == (went_home.date() - admitted.date()).days)
        inside += int(admitted.date() <= surgery.date() <= went_home.date())
    return held / read, inside / read, cells, dealt, written


def test_a_date_that_blocks_a_stored_stay_yields_inside_the_stay() -> None:
    """The stays dealt apart from the dates: placed on them, they agree with their dates on 99 rows in a hundred or
    more, every surgery inside its stay, and no discharge before its admission. RED on release 40l and with
    `DURATIONS_YIELD` off (the surgery falling past the admission plus the stay keeps the row off its dates: about one
    row in eight here)."""
    for seed in (0, 1):
        held, inside, cells, _dealt, _written = _stays(seed)
        assert held >= 0.99, (seed, held)
        assert inside == 1.0, (seed, inside)
        for row in range(6000):
            admitted, went_home = _moment(cells["adm"][row]), _moment(cells["disch"][row])
            if admitted is not None and went_home is not None:
                assert admitted <= went_home, row


def test_with_the_yield_off_the_stays_stay_off_their_dates(monkeypatch: pytest.MonkeyPatch) -> None:
    """The mutant: `DURATIONS_YIELD` off keeps the blocked rows off their dates, as release 40l."""
    monkeypatch.setattr(inside_dates, "DURATIONS_YIELD", False)
    held, inside, _cells, _dealt, _written = _stays(0)
    assert held <= 0.95, held
    assert inside == 1.0


def _surgery_gaps(cells: "dict[str, list[str]]") -> "list[int]":
    """Each row's days from admission to surgery."""
    out: "list[int]" = []
    for admitted, surgery in zip(cells["adm"], cells["surg_day"]):
        first, second = _moment(admitted), _moment(surgery)
        if first is not None and second is not None:
            out += [(second.date() - first.date()).days]
    return out


def test_a_blocking_chain_trades_its_gap_so_the_gaps_stand() -> None:
    """The stays dealt apart from the dates, placed: every stay on its dates (99 rows in a hundred or more), and the
    surgeries blocking a stay trade their gap after admission with rows whose stays can take it, so the share of
    surgeries on their admission's day moves less than a point from the writer's and the mean days stay within a tenth
    of a day (drawn afresh inside each stay instead, the surgeries were pulled onto the admission's day: here 61 -> 72
    per cent; on lane FIXF1's whole perioperative twin 69.8 -> 76.6, real 63.0). RED on release 40l (the stays kept
    off their dates) and with `DURATIONS_TRADED` off (the gaps pulled)."""
    held, _inside, cells, _dealt, written = _stays(0)
    assert held >= 0.99, held
    before, after = _surgery_gaps(written), _surgery_gaps(cells)
    assert len(before) == len(after)
    same_before = sum(1 for gap in before if gap == 0) / len(before)
    same_after = sum(1 for gap in after if gap == 0) / len(after)
    assert abs(same_after - same_before) <= 0.01, (same_before, same_after)
    assert abs(sum(after) / len(after) - sum(before) / len(before)) <= 0.1


def _whole_stays(rows: int) -> "list[str]":
    """A stay in days written `N.0`, most short, a long tail to 120 days."""
    draw = random.Random("whole-stays")
    return [f"{min(120, int(draw.expovariate(1 / 6.0)))}.0" for _row in range(rows)]


def _words(count: int, seed: int) -> "list[int]":
    draw = random.Random(f"words-{seed}")
    return [draw.getrandbits(64) for _ in range(count)]


def test_a_column_of_whole_numbers_is_drawn_whole() -> None:
    """A stay written `N.0` on every row: its entry says whole, and every drawn stay is written whole (release 40l: the
    quantile function read between two points of the long tail wrote `34.6` and the like). RED on release 40l and with
    `WHOLE_KEPT` off."""
    rows = 4000
    cells = _whole_stays(rows)
    sample = inside_relations.sample_rows(rows)
    found = inside_relations.encode(inside_relations.ColumnSpec("stay", 0, inside_relations.NUMBER, 0, (), ""), cells,
                                    sample, None)
    assert found is not None and found.entry.get(inside_relations.WHOLE) is True
    zone = inside_relations.fit_zone([found], rows, rows)
    drawn = inside_relations.draw_number(zone["columns"][0], {}, rows, _words(2 * rows, 7))  # type: ignore[index]
    values = [float(cell) for cell in drawn.cells if cell]
    assert len(values) == rows
    assert all(value == int(value) for value in values), [value for value in values if value != int(value)][:5]
    assert max(values) >= 30


def test_with_whole_numbers_off_a_long_tail_is_drawn_between_them(monkeypatch: pytest.MonkeyPatch) -> None:
    """The mutant: `WHOLE_KEPT` off writes fractions in the long tail, as release 40l."""
    monkeypatch.setattr(inside_relations, "WHOLE_KEPT", False)
    rows = 4000
    cells = _whole_stays(rows)
    sample = inside_relations.sample_rows(rows)
    found = inside_relations.encode(inside_relations.ColumnSpec("stay", 0, inside_relations.NUMBER, 0, (), ""), cells,
                                    sample, None)
    assert found is not None
    zone = inside_relations.fit_zone([found], rows, rows)
    drawn = inside_relations.draw_number(zone["columns"][0], {}, rows, _words(2 * rows, 7))  # type: ignore[index]
    assert sum(1 for cell in drawn.cells if cell and float(cell) != int(float(cell))) >= 20


# -- through the command ------------------------------------------------------------------------------------------------


def _places(folder: "pathlib.Path") -> "inside.Places":
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def test_through_the_twin_command_the_times_of_one_day_and_the_stays_hold(
        tmp_path: "pathlib.Path", monkeypatch: pytest.MonkeyPatch) -> None:
    """Lane FIXF1's 20,000 operations (`test_dates_every_spelling._operations`, written in full) through `synthtwin twin`
    with the inside record written (the finishing order: ties, stored stays, then the clock links): no in-room time at
    or before its admission's on their day and no discharge at or before leaving the room, and the stay equal to its
    dates on 99 rows in a hundred or more. RED on release 40l: an order no real row breaks is held there by lifting the
    later time onto the earlier's minute, so about one in-room time in eleven sits on its admission's minute (lane
    FIXF1's measure: 8.9 per cent), and its stays stood on their dates on about 91 rows in a hundred."""
    from test_dates_every_spelling import DATES as OPERATION_DATES
    from test_dates_every_spelling import _operations

    columns = _operations(20000, 20261215, "iso")
    names = ("case_key", "pat_key", *OPERATION_DATES, "risk_class", "stay_days")
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(names)
    for row in range(20000):
        writer.writerow([columns[name][row] for name in names])
    table = tmp_path / "ops.csv"
    table.write_text(text.getvalue(), encoding="utf-8", newline="\n")
    monkeypatch.setattr(cli, "_INSIDE_RECORD_SHIPPED", True)
    monkeypatch.setattr(inside, "default_places", lambda: _places(tmp_path))
    out = tmp_path / "out"
    out.mkdir()
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "1", "--person", "pat_key",
                     "--identifier", "case_key"], small_tables_refused=True)
    assert code in (0, 3), code
    twin = list(csv.DictReader(io.StringIO((out / "ops-twin.csv").read_text(encoding="utf-8"))))
    rows = [{name: _moment(row[name]) for name in OPERATION_DATES} for row in twin]
    assert sum(1 for row in rows if row["adm"] is not None) >= 19000
    assert _not_after(rows, "adm", "in_room") <= 0.002
    assert _not_after(rows, "out_room", "disch") <= 0.002
    held = read = 0
    for row, moments in zip(twin, rows):
        if row["stay_days"] and moments["adm"] is not None and moments["disch"] is not None:
            read += 1
            held += int(float(row["stay_days"]) == (moments["disch"].date() - moments["adm"].date()).days)
    assert read >= 19000 and held >= 0.99 * read, (held, read)


def _crossing(rows: int) -> "tuple[dict[str, object], dict[str, tuple[list[int], list[int]]]]":
    """Moments of a stop chained by minutes to `out` (its real gaps 3 to 20 minutes) and a start the twin drew past it
    on every row (as an anesthesia's start, chained to the entering, can fall after a short stay's leaving)."""
    minute = 60 * inside_dates.TICKS
    grid = sorted((3 + (17 * k) // 1000) * minute for k in range(1001))
    entries: "dict[str, object]" = {
        "out": {"chain": None},
        "start": {"chain": None},
        "stop": {"chain": {"reference": "out", "scale": "minute", "grid": grid}},
    }
    day = 19000
    out_ticks = [(9 * 60) * minute for _row in range(rows)]
    start_ticks = [(9 * 60 + 5) * minute for _row in range(rows)]
    stop_ticks = [(9 * 60 + 4) * minute for _row in range(rows)]
    moments = {"out": ([day] * rows, out_ticks), "start": ([day] * rows, start_ticks), "stop": ([day] * rows, stop_ticks)}
    return entries, moments


def test_an_order_no_real_row_breaks_is_held_by_a_real_gap_not_a_shared_minute() -> None:
    """A stop chained to leaving the room (3 to 20 minutes after it) that the twin drew before a start no real row puts
    after it: held by a gap of its own chain drawn after the start -- no stop on its start's minute, every stop 3 to 20
    minutes after leaving -- where release 40l lifted it onto the start's very minute (an anesthesia of no minute,
    0.49 per cent of the perioperative record's twin). RED on release 40l and with `ORDERS_DRAWN` off."""
    entries, moments = _crossing(500)
    inside_dates._pairs_held([("start", "stop", False)], moments, {}, {"out": False, "start": False, "stop": True},
                             entries, 7)
    minute = 60 * inside_dates.TICKS
    starts, stops, outs = moments["start"][1], moments["stop"][1], moments["out"][1]
    assert all(stops[row] > starts[row] for row in range(500))
    assert all(3 * minute <= stops[row] - outs[row] <= 20 * minute for row in range(500))
    assert len(set(stops)) >= 5


def test_with_drawn_orders_off_the_stop_is_lifted_onto_the_start(monkeypatch: pytest.MonkeyPatch) -> None:
    """The mutant: `ORDERS_DRAWN` off lifts every such stop onto its start's minute, as release 40l."""
    monkeypatch.setattr(inside_dates, "ORDERS_DRAWN", False)
    entries, moments = _crossing(200)
    inside_dates._pairs_held([("start", "stop", False)], moments, {}, {"out": False, "start": False, "stop": True},
                             entries, 7)
    assert all(moments["stop"][1][row] == moments["start"][1][row] for row in range(200))


def _orders(persons: int, seed: int) -> "dict[str, list[str]]":
    """One row a medication order, one to six a person: most of a person's orders on its first day, the others 1 to 30
    days later, each order's day and its start's day (the same day or one or two after) written as stamps at midnight
    (`2019-05-10 00:00:00`), as an export writes a date column."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {"person": [], "ordered": [], "started": []}
    for person in range(persons):
        first = FIRST + datetime.timedelta(days=draw.randint(0, 2 * 365))
        for _order in range(draw.randint(1, 6)):
            day = first if draw.random() < 0.85 else first + datetime.timedelta(days=draw.randint(1, 30))
            out["person"] += [f"M{20000 + person}"]
            out["ordered"] += [_iso(day)]
            out["started"] += [_iso(day + datetime.timedelta(days=draw.choice((0, 0, 0, 1, 2))))]
    return out


def test_a_person_s_days_written_as_stamps_stay_at_midnight() -> None:
    """Orders whose every real day is written at midnight, most of a person's on one day (so the persons' timeline is
    read on the minute scale): the twin writes every order at midnight and no start before its order on their day
    (release 40l: the timeline's scaled dates fell at any time of day, so a start written at midnight came before its
    order on the same day -- on the perioperative record's medication orders 41.2 per cent of the rows). RED on
    release 40l and with `TIMELINE_DAYS` off."""
    columns = _orders(3000, 43)
    rows = len(columns["person"])
    zone = json.loads(json.dumps(inside_dates.build_zone(
        columns, "person", {"ordered": "iso-datetime", "started": "iso-datetime"}, ("person",), True)))
    assert zone["timeline"]["column"] == "ordered" and zone["timeline"]["scale"] == "minute"  # type: ignore[index]
    written = inside_dates.write_dates(zone, rows, columns["person"], seed=5)
    assert all(cell.endswith(" 00:00:00") for cell in written["ordered"] if cell)
    assert all(not (started < ordered) for ordered, started in zip(written["ordered"], written["started"]) if ordered
               and started)


def test_a_keyed_marginal_of_whole_numbers_is_read_whole() -> None:
    """A level's stays written `N.0`, more than fifty different ones (a grid, not a table): the keyed zone's marginal says
    whole and every value read off it is whole (release 40l: the perioperative record's surgeries, whose stay the
    keyed zone deals again by the anesthesia class, wrote 3,728 stays with a fraction). RED on release 40l and with
    `inside_keyed.WHOLE_KEPT` off."""
    from synthtwin import inside_keyed

    draw = random.Random("keyed-whole-stays")
    entry = inside_keyed._marginal([f"{min(400, int(draw.expovariate(1 / 20.0)))}.0" for _row in range(3000)])
    assert "grid" in entry and entry.get(inside_keyed.WHOLE) is True
    drawn = inside_keyed._drawn_of(entry)
    values = [inside_keyed._plain_value(drawn, (k + 0.5) / 2000) for k in range(2000)]
    assert all(value == int(value) for value in values), [value for value in values if value != int(value)][:5]
    assert max(values) >= 30


def test_on_a_day_no_partner_shares_the_column_keeps_that_day_s_clock(surgeries: "dict[str, list[str]]") -> None:
    """Admissions one to four days before the operation come between 08:00 and 20:55 in this table, those of the day of
    the operation early in the morning: on twin rows whose admission shares no day with the room, under one in a
    hundred admissions come before 08:00 (the admission's whole clock, the early mornings of the operation days mixed
    in, put three in ten of them there). RED on release 40l and with `LINK_APART_CLOCK` off."""
    zone = _zone(surgeries)
    rows = _rows(_linked(zone, 6000, surgeries["pat_key"], 6), 6000)
    apart = [row for row in rows if row["adm"] is not None and row["in_room"] is not None
             and row["adm"].date() != row["in_room"].date()]  # type: ignore[union-attr]
    assert len(apart) >= 1500
    early = sum(1 for row in apart if row["adm"].hour < 8) / len(apart)  # type: ignore[union-attr]
    assert early <= 0.01, early
