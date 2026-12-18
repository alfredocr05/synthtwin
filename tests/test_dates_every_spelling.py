"""Gate file of lane FIXF1 (class G1 of the third public-data round): the timing inside one row, in every spelling.

WHAT WAS BROKEN (measured on release 40k with an invented operations table of 20,000 rows, 11,051 patients and seven
date-times a row, written two ways from the same instants):

* Written `3/14/21 7:05` -- a two-figure year beside a clock, which no named member of the date vocabulary writes, so
  the description reads it under the layout `{M}/{D}/{YY} {H}:{MI}` -- every date column was skipped by the inside
  record's dates zone (`cli._inside_date_readings` named the named members alone, and no column whose century the
  person declared), and each kept the description's own twin, drawn alone: the patient left the room before entering
  on 50.2 per cent of twin rows (none real), the discharge came before the admission on 49.4 per cent, the median
  minutes in the room were -4,229 (real 170), no in-room time fell on its surgery day, and the time of day was flat.
* Written `2021-03-14 07:05:00`, the same table kept those orders, but a day written as a stamp (the surgery day, at
  midnight on every real row) was chained on the minute scale to the admission's hour and took it: 0.4 per cent of
  the twin's surgery days stood at midnight, the in-room times chained to them fell on another day on 47.8 per cent
  of rows, and the surgery day came before the admission's day on 24.9 per cent (none real).
* Where the twin broke an order no real row breaks, the later date was lifted alone, so the dates chained to it
  stayed and their intervals collapsed: 408 stays in the room under the real shortest (40 minutes), 216 of none.

WHAT IS HELD (each clause red on release 40k's code and on its mutant, lane FIXF1's report):

* a column read under a layout is read, chained and ordered by the dates zone, and written back in its layout at the
  widths its cells show (mutant: `inside_dates.LAYOUTS_READ` off);
* the same instants written in two-figure years or in ISO give the same twin instants (mutant: the same);
* a day written as a stamp stays at midnight, on its reference's day or after, and the in-room times chained to it on
  its day (mutant: `inside_dates.DAYS_AS_DAYS` off);
* a lifted date carries the dates chained to it: no stay in the room shorter than the real shortest (mutant:
  `inside_dates.SPACING_KEPT` off);
* the command names a layout column and a column of the default century for the zone, and still names no month
  (mutant: `cli._inside_date_readings` as release 40k wrote it);
* the day of the month stays made up (the owner's ruling of 2026-11-18, kept by his NO of 2026-12-14): a real
  column whose admissions all fall on the first five days of their month comes back spread over the month;
* a day-scale chain of two clocked columns keeps the real same-day intervals: in five more layouts, no device is
  removed the minute it is placed (mutant: `inside_dates.SAME_DAY_GAPS` off);
* a date no chain ties keeps its rank link to the earlier date of its row it correlates with most (mutant:
  `inside_dates.RANKS_LINKED` off);
* an order of two columns' days a few real rows break is held by the day: no surgery after its discharge, no in-room
  time lifted onto its admission's minute, and no stored stay kept off its dates for a time of day (mutants:
  `inside_dates.ORDERS_NEARLY` off; the near orders lifted at the instant; the stored durations checking them at
  the instant);
* through `synthtwin twin`, a table written in two-figure years keeps every order no real row breaks, its stays in
  the room in the real range, its surgery days at midnight and its in-room times on them (mutant: the day-scale
  ties dealt as instants, `inside_dates.tied_again`'s days off).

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

import pytest

from synthtwin import cli, inside, inside_dates, installation, parsing

LAYOUT = "layout {M}/{D}/{YY} {H}:{MI}"
DATES = ("adm", "disch", "surg_day", "in_room", "out_room", "an_start", "an_stop")
FIRST = datetime.datetime(2017, 1, 1)
SHORTEST_STAY = 40


def _written(moment: datetime.datetime, spelling: str) -> str:
    if spelling == "iso":
        return moment.strftime("%Y-%m-%d %H:%M:%S")
    return f"{moment.month}/{moment.day}/{moment.year % 100:02d} {moment.hour}:{moment.minute:02d}"


def _operations(rows: int, seed: int, spelling: str, early_days: bool = False) -> "dict[str, list[str]]":
    """One row an operation, several a patient: admission at 05:00 to 09:59 on the surgery day or one or two days
    before (on the day, at least half an hour before the patient enters the room), the surgery day at midnight, in the
    room 07:00 to 15:59 for 40 to 300 minutes, anesthesia 5 to 30 minutes before and 3 to 20 after, discharge 0 to 8
    days after. ``early_days``: every admission on the first five days of its month."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {name: [] for name in ("case_key", "pat_key", *DATES, "risk_class", "stay_days")}
    patient = 0
    made = 0
    while made < rows:
        patient += 1
        for _operation in range(1 if draw.random() < 0.6 else draw.randint(2, 4)):
            if made >= rows:
                break
            made += 1
            day = FIRST + datetime.timedelta(days=draw.randint(0, 6 * 365))
            if early_days:
                day = datetime.datetime(day.year, day.month, draw.randint(1, 5))
            before = 0 if early_days else draw.choice((0, 0, 0, 1, 2))
            surg = datetime.datetime(day.year, day.month, day.day)
            adm = surg - datetime.timedelta(days=before) + datetime.timedelta(hours=draw.randint(5, 9),
                                                                               minutes=draw.randint(0, 59))
            in_room = surg + datetime.timedelta(hours=draw.choice((7, 7, 8, 9, 10, 12, 14)), minutes=draw.randint(0, 59))
            if adm > in_room - datetime.timedelta(minutes=30):
                adm = in_room - datetime.timedelta(minutes=draw.randint(30, 120))
            an_start = in_room - datetime.timedelta(minutes=draw.randint(5, 30))
            out_room = in_room + datetime.timedelta(minutes=draw.randint(SHORTEST_STAY, 300))
            an_stop = out_room + datetime.timedelta(minutes=draw.randint(3, 20))
            disch = out_room + datetime.timedelta(days=draw.choice((0, 1, 1, 2, 3, 5, 8)), hours=draw.randint(2, 9))
            moments = {"adm": adm, "disch": disch, "surg_day": surg, "in_room": in_room, "out_room": out_room,
                       "an_start": an_start, "an_stop": an_stop}
            out["case_key"] += [f"C{100000 + made}"]
            out["pat_key"] += [f"P{50000 + patient}"]
            for name in DATES:
                out[name] += [_written(moments[name], spelling)]
            out["risk_class"] += [draw.choice(("class 1", "class 2", "class 2", "class 3", "class 3", "class 4"))]
            out["stay_days"] += [f"{(disch.date() - adm.date()).days}"]
    return out


def _moment(cell: str) -> "datetime.datetime | None":
    """A cell of either spelling read back (two-figure years in the POSIX window, as `{YY}` reads them)."""
    found = parsing.parse_datetime(cell, LAYOUT) if "/" in cell else parsing.parse_datetime(cell, "iso-datetime")
    if found is None:
        return None
    return datetime.datetime.fromisoformat(found[0])


def _zone(columns: "dict[str, list[str]]", member: str) -> "dict[str, object]":
    zone = inside_dates.build_zone(columns, "pat_key", {name: member for name in DATES}, ("pat_key", "case_key"), True)
    # The record is written and read back as JSON, as the inside record is.
    return json.loads(json.dumps(zone))  # type: ignore[no-any-return]


def _read(written: "dict[str, list[str]]") -> "list[dict[str, datetime.datetime | None]]":
    rows = len(written[DATES[0]])
    return [{name: _moment(written[name][row]) for name in DATES} for row in range(rows)]


def _broken(rows: "list[dict[str, datetime.datetime | None]]") -> "dict[str, int]":
    """How many rows break each order no real row of `_operations` breaks."""
    checks = {
        "out before in": lambda r: r["out_room"] <= r["in_room"],
        "in before anesthesia start": lambda r: r["in_room"] < r["an_start"],
        "anesthesia stop before out": lambda r: r["an_stop"] < r["out_room"],
        "discharge before admission": lambda r: r["disch"] < r["adm"],
        "surgery day before admission day": lambda r: r["surg_day"].date() < r["adm"].date(),
        "in room off its surgery day": lambda r: r["in_room"].date() != r["surg_day"].date(),
        "surgery day off midnight": lambda r: (r["surg_day"].hour, r["surg_day"].minute) != (0, 0),
        "stay in the room under the shortest": lambda r: (r["out_room"] - r["in_room"]).total_seconds()
        < SHORTEST_STAY * 60,
    }
    out = {name: 0 for name in checks}
    for row in rows:
        if any(row[name] is None for name in DATES):
            out = {name: out[name] + 1 for name in out}
            continue
        for name in checks:
            if checks[name](row):
                out[name] += 1
    return out


@pytest.fixture(scope="module")
def two_figure_years() -> "dict[str, list[str]]":
    return _operations(6000, 20261214, "yy")


@pytest.fixture(scope="module")
def two_figure_twins(two_figure_years: "dict[str, list[str]]") -> "list[dict[str, list[str]]]":
    zone = _zone(two_figure_years, LAYOUT)
    return [inside_dates.write_dates(zone, 6000, two_figure_years["pat_key"], seed=seed) for seed in (0, 1)]


# -- a layout column is read, chained, ordered and written in its layout ----------------------------------------------


def test_a_layout_column_is_read_chained_and_ordered(two_figure_years: "dict[str, list[str]]") -> None:
    """Every column of `3/14/21 7:05` is in the zone under its layout; the leaving time chains to the entering time,
    in order; the surgery day chains on the day scale. RED on release 40k (the declared layout refused: no member of
    the vocabulary) and with `LAYOUTS_READ` off."""
    zone = _zone(two_figure_years, LAYOUT)
    entries = zone["columns"]
    assert list(zone["order"]) == list(DATES)  # type: ignore[call-overload]
    for name in DATES:
        assert entries[name]["reading"] == {"kind": "text", "member": LAYOUT}  # type: ignore[index]
    out_chain = entries["out_room"]["chain"]  # type: ignore[index]
    assert out_chain["reference"] == "in_room" and out_chain["ordered"] is True and out_chain["scale"] == "minute"
    assert entries["surg_day"]["chain"]["scale"] == "day"  # type: ignore[index]
    assert ["in_room", "out_room"] in zone["orders"]  # type: ignore[operator]


def test_the_twin_of_a_layout_column_keeps_every_order_and_its_spelling(
    two_figure_years: "dict[str, list[str]]", two_figure_twins: "list[dict[str, list[str]]]"
) -> None:
    """No twin row breaks an order no real row breaks; the stays in the room keep the real range and median; every
    cell reads back under the layout and, as every real cell, writes its month and day without a leading nought."""
    assert not any(_broken(_read(two_figure_years)).values())
    real_stays = sorted((row["out_room"] - row["in_room"]).total_seconds() / 60  # type: ignore[operator]
                        for row in _read(two_figure_years))
    for written in two_figure_twins:
        rows = _read(written)
        assert _broken(rows) == {name: 0 for name in _broken(rows)}, _broken(rows)
        stays = sorted((row["out_room"] - row["in_room"]).total_seconds() / 60  # type: ignore[operator]
                       for row in rows)
        assert real_stays[0] <= stays[0] and stays[-1] <= real_stays[-1], (stays[0], stays[-1])
        assert abs(statistics.median(stays) - statistics.median(real_stays)) <= 10
        for name in DATES:
            assert not [cell for cell in written[name] if cell.startswith("0") or "/0" in cell], name


def test_the_same_instants_in_two_spellings_give_the_same_twin_instants(
    two_figure_years: "dict[str, list[str]]",
) -> None:
    """The table written `2021-03-14 07:05:00` and in two-figure years holds the same instants; its zones and twins
    hold the same instants too, row by row (the date read in its spelling, the same model of it)."""
    iso = _operations(6000, 20261214, "iso")
    twin_iso = _read(inside_dates.write_dates(_zone(iso, "iso-datetime"), 6000, iso["pat_key"], seed=3))
    twin_yy = _read(inside_dates.write_dates(_zone(two_figure_years, LAYOUT), 6000, two_figure_years["pat_key"],
                                             seed=3))
    assert twin_iso == twin_yy


# -- a day written as a stamp stays a day; a lifted date carries its chain -------------------------------------------


def test_a_day_written_as_a_stamp_stays_at_midnight_on_its_day() -> None:
    """The surgery day, at midnight on every real row, chains on the day scale and stays at midnight on every twin
    row, never before its admission's day, its in-room times on it. RED on release 40k (0.4 per cent at midnight on
    the command's twin, 47.8 per cent in-room off it) and with `DAYS_AS_DAYS` off."""
    iso = _operations(6000, 7, "iso")
    zone = _zone(iso, "iso-datetime")
    assert zone["columns"]["surg_day"]["chain"]["scale"] == "day"  # type: ignore[index]
    for seed in (0, 1):
        broken = _broken(_read(inside_dates.write_dates(zone, 6000, iso["pat_key"], seed=seed)))
        assert broken["surgery day off midnight"] == 0, broken
        assert broken["surgery day before admission day"] == 0, broken
        assert broken["in room off its surgery day"] == 0, broken


def test_a_lifted_date_carries_the_dates_chained_to_it() -> None:
    """An in-room time lifted to its admission's hour (an order no real row breaks) takes its leaving time with it:
    no twin stay in the room is shorter than the real shortest. RED on release 40k with the day kept (216 stays of no
    minutes of 20,000 on the command's twin) and with `SPACING_KEPT` off."""
    iso = _operations(6000, 11, "iso")
    zone = _zone(iso, "iso-datetime")
    for seed in (0, 1, 2):
        broken = _broken(_read(inside_dates.write_dates(zone, 6000, iso["pat_key"], seed=seed)))
        assert broken["stay in the room under the shortest"] == 0, broken
        assert broken["anesthesia stop before out"] == 0 and broken["out before in"] == 0, broken


# -- the day of the month stays made up ---------------------------------------------------------------------------------


def test_the_day_of_the_month_stays_made_up_in_a_layout_column() -> None:
    """Every real admission on the first five days of its month: the twin's admissions, read under the layout, fall
    over the whole month (the owner's ruling of 2026-11-18: the day of the month is made up; kept by his NO of
    2026-12-14), as a column in a named member's spelling does."""
    early = _operations(6000, 5, "yy", early_days=True)
    assert all(_moment(cell).day <= 5 for cell in early["adm"])  # type: ignore[union-attr]
    zone = _zone(early, LAYOUT)
    written = inside_dates.write_dates(zone, 6000, early["pat_key"], seed=0)
    days = [_moment(cell).day for cell in written["adm"]]  # type: ignore[union-attr]
    assert sum(1 for day in days if day <= 5) < 0.4 * len(days), sum(1 for day in days if day <= 5)
    assert sum(1 for day in days if day >= 20) > 0.25 * len(days)


# -- the command names every spelling it reads --------------------------------------------------------------------------


def _published(blocks: "list[tuple[str, str]]", windows: "list[list[object]]") -> "dict[str, object]":
    return {"settings": {"century_windows": windows},
            "columns": [{"name": name, "format": shown} for name, shown in blocks]}


def test_the_command_names_layout_and_default_century_columns_for_the_zone() -> None:
    """A layout naming a day is named with its layout; a named two-figure member whose declared century is the
    member's own window (1969) is named; one declared in another window under a named member, a month and a layout
    naming no day are not. RED on release 40k (neither the layout nor the declared column named)."""
    published = _published(
        [("stamp", LAYOUT), ("born", "two-digit-month-first-date"), ("seen", "two-digit-month-first-date"),
         ("month", "iso-month"), ("ym", "layout {MM}/{YYYY}"), ("sas", "layout {DD}{MON}{YYYY}:{HH}:{MI}:{SS}"),
         ("iso", "iso-date")],
        [["born", 1969], ["seen", 1930]],
    )
    assert cli._inside_date_readings(published) == {
        "stamp": LAYOUT, "born": "two-digit-month-first-date", "sas": "layout {DD}{MON}{YYYY}:{HH}:{MI}:{SS}",
        "iso": "iso-date",
    }


# -- through the command ------------------------------------------------------------------------------------------------


def _places(folder: pathlib.Path) -> inside.Places:
    return inside.Places(pathlib.Path(folder, "installation", "synthtwin", "inside"), (), (),
                         installation.system_name(), ())


def test_a_two_figure_year_table_keeps_its_timing_through_the_twin_command(
    tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """20,000 operations of 11,000-odd patients written `3/14/21 7:05`, each column's century answered (1969),
    through `synthtwin twin` with the inside record written: no twin row breaks an order no real row breaks, the
    stays in the room keep the real range, the surgery days stay at midnight with the in-room times on them.

    RED on release 40k (each order at chance, about half of the rows; the stays' median below nought). MUTANT: the
    day-scale ties dealt as instants (`inside_dates.tied_again` on the minute scale) -- the surgery days take their
    admission's hour."""
    columns = _operations(20000, 20261215, "yy")
    names = ("case_key", "pat_key", *DATES, "risk_class", "stay_days")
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
    centuries: "list[str]" = []
    for name in DATES:
        centuries += ["--century", f"{name}=1969"]
    code = cli.main(["twin", f"{table}", "--out-dir", f"{out}", "--seed", "1", "--person", "pat_key",
                     "--identifier", "case_key", *centuries], small_tables_refused=True)
    assert code in (0, 3), code
    twin = list(csv.DictReader(io.StringIO((out / "ops-twin.csv").read_text(encoding="utf-8"))))
    rows = [{name: _moment(row[name]) for name in DATES} for row in twin]
    broken = _broken(rows)
    assert broken == {name: 0 for name in broken}, broken


# -- several shapes: a device's placement and removal in five more layouts ---------------------------------------------


_MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")


def _laid(moment: datetime.datetime, layout: str) -> str:
    """One instant written in one of the shapes below, as a source writes it."""
    if layout == "layout {DD}.{MM}.{YY} {HH}:{MI}":
        return moment.strftime("%d.%m.%y %H:%M")
    if layout == "layout {DD}{MON}{YYYY}:{HH}:{MI}:{SS}":
        return f"{moment.day:02d}{_MONTHS[moment.month - 1]}{moment.year}:{moment.strftime('%H:%M:%S')}"
    if layout == "layout {YYYY}{MM}{DD}{HH}{MI}{SS}":
        return moment.strftime("%Y%m%d%H%M%S")
    if layout == "layout {M}/{D}/{YYYY} {h}:{MI} {AM}":
        hour = moment.hour % 12 or 12
        return f"{moment.month}/{moment.day}/{moment.year} {hour}:{moment.minute:02d} {'AM' if moment.hour < 12 else 'PM'}"
    return f"{moment.day:02d}-{_MONTHS[moment.month - 1]}-{moment.year % 100:02d} {moment.strftime('%H:%M')}"


_SHAPES = ("layout {DD}.{MM}.{YY} {HH}:{MI}", "layout {DD}{MON}{YYYY}:{HH}:{MI}:{SS}", "layout {YYYY}{MM}{DD}{HH}{MI}{SS}",
           "layout {M}/{D}/{YYYY} {h}:{MI} {AM}", "layout {DD}-{MON}-{YY} {HH}:{MI}")


def _devices(rows: int, seed: int, layout: str) -> "tuple[dict[str, list[str]], list[float]]":
    """One row a line or an airway, one to three a patient: placed at any minute over three years, removed 2 hours to
    30 days later (never before). Returns the columns and the real dwell times in hours."""
    draw = random.Random(seed)
    out: "dict[str, list[str]]" = {"pat_key": [], "placed": [], "removed": []}
    dwell: "list[float]" = []
    patient = 0
    while len(out["pat_key"]) < rows:
        patient += 1
        for _device in range(draw.randint(1, 3)):
            if len(out["pat_key"]) >= rows:
                break
            placed = FIRST + datetime.timedelta(minutes=draw.randint(0, 3 * 365 * 1440))
            hours = min(720.0, 2.0 + draw.expovariate(1 / 60.0))
            removed = placed + datetime.timedelta(minutes=int(hours * 60))
            out["pat_key"] += [f"P{70000 + patient}"]
            out["placed"] += [_laid(placed, layout)]
            out["removed"] += [_laid(removed, layout)]
            dwell += [(removed - placed).total_seconds() / 3600]
    return out, sorted(dwell)


@pytest.mark.parametrize("layout", _SHAPES)
def test_a_device_s_two_dates_keep_their_order_and_spacing_in_every_layout(layout: str) -> None:
    """A device's placement and removal written in a European two-figure stamp, SAS's DATETIME, an HL7 stamp, a
    12-hour clock with its marker and an Oracle date: every twin cell reads back under its layout, no device is
    removed before or the minute it was placed (none real), and the dwell times keep the real longest and median.
    RED on release 40k (the declared layout refused), with `LAYOUTS_READ` off and with `SAME_DAY_GAPS` off."""
    assert parsing.is_layout_format(layout)
    columns, real = _devices(5000, 31, layout)
    zone = inside_dates.build_zone(columns, "pat_key", {"placed": layout, "removed": layout}, ("pat_key",), True)
    zone = json.loads(json.dumps(zone))
    assert zone["columns"]["removed"]["chain"]["reference"] == "placed"  # type: ignore[index]
    written = inside_dates.write_dates(zone, 5000, columns["pat_key"], seed=0)
    dwell: "list[float]" = []
    for placed, removed in zip(written["placed"], written["removed"]):
        first, last = parsing.parse_datetime(placed, layout), parsing.parse_datetime(removed, layout)
        assert first is not None and last is not None, (placed, removed)
        dwell += [(datetime.datetime.fromisoformat(last[0]) - datetime.datetime.fromisoformat(first[0])).total_seconds()
                  / 3600]
    dwell.sort()
    # ...none removed before it was placed or the minute it was placed (88 of 5,000 so removed, 252 within two hours,
    # before `SAME_DAY_GAPS`); a removal on the next day at an earlier hour than the placement's -- the day scale's own
    # clock -- leaves a few under the real shortest, fewer than one in two hundred.
    assert dwell[0] > 0, dwell[0]
    assert sum(1 for hours in dwell if hours < real[0] - 1 / 60) < len(dwell) // 200, dwell[:30]
    assert dwell[-1] <= real[-1] + 1 / 60, (dwell[-1], real[-1])
    assert abs(statistics.median(dwell) - statistics.median(real)) <= 0.15 * statistics.median(real)


# -- two dates no chain ties keep their rank link -----------------------------------------------------------------------


def _reports(rows: int, seed: int) -> "dict[str, list[str]]":
    """A report's event date over two years and its receipt about two months later, give or take ten months (a few
    received before the event: no order ties them, and the gap spreads past half the receipt's own spread)."""
    draw = random.Random(seed)
    event: "list[str]" = []
    receipt: "list[str]" = []
    for _row in range(rows):
        day = datetime.date(2021, 1, 1) + datetime.timedelta(days=draw.randint(0, 729))
        event += [day.isoformat()]
        receipt += [(day + datetime.timedelta(days=int(draw.gauss(60, 300)))).isoformat()]
    return {"event_dt": event, "receipt_dt": receipt}


def _days(cells: "list[str]") -> "list[int]":
    return [datetime.date.fromisoformat(cell).toordinal() for cell in cells]


def test_two_dates_no_chain_ties_keep_their_rank_link() -> None:
    """The receipt stands alone (no chain: its gap spreads too wide and is not ordered), and keeps its rank link to the
    event: real rank correlation 0.58, the twin's within 0.05 of it at two seeds (release 40k and `RANKS_LINKED` off:
    about 0, as the rounds' report and case tables measured: 0.299 to -0.005, 0.567 to 0.001)."""
    columns = _reports(20000, 9)
    zone = json.loads(json.dumps(inside_dates.build_zone(columns)))
    assert zone["columns"]["receipt_dt"]["chain"] is None  # type: ignore[index]
    real = inside_dates._rank_correlation(_days(columns["event_dt"]), _days(columns["receipt_dt"]))
    assert 0.5 < real < 0.65, real
    for seed in (0, 1):
        written = inside_dates.write_dates(zone, 20000, seed=seed)
        twin = inside_dates._rank_correlation(_days(written["event_dt"]), _days(written["receipt_dt"]))
        assert abs(twin - real) <= 0.05, (seed, twin, real)


# -- the twin-versus-real checks read the same spellings ----------------------------------------------------------------


def test_the_twin_checks_read_a_two_figure_year_as_a_date() -> None:
    """`synthtwin check` reads `3/14/21 7:05`, `14/03/21` and `14.03.21` as dates, and a column of such stamps as a
    date column, so C4 judges it by its rare-dates rule (a made-up day on a real day by chance, as a fresh draw makes
    them) and not as identifiers (any equal cell failing). RED on release 40k (the cells read as no date: the MOVER
    surgeries twin of release 40k failed C4 on 1,750 and 1,579 stamps read as identifiers)."""
    from synthtwin import twin_checks

    stamp = twin_checks.read_date("3/14/21 7:05")
    assert stamp is not None and stamp.day == datetime.date(2021, 3, 14).toordinal() - datetime.date(1970, 1, 1).toordinal()
    assert stamp.second == 7 * 3600 + 5 * 60
    for written in ("14/03/21", "14.03.21", "3/14/21 0:00"):
        found = twin_checks.read_date(written)
        assert found is not None and found.second == -1, written
    columns = _operations(600, 3, "yy")
    plan = twin_checks._kind_of(twin_checks.ColumnPlan("in_room"), columns["in_room"])
    assert plan.kind == twin_checks.KIND_DATE


# -- an order a few real rows break is still an order -------------------------------------------------------------------


def test_an_order_three_real_rows_break_is_still_held() -> None:
    """The operations table written in full, three of its 6,000 discharges typed a week before their surgery day (a
    slip): the order of surgery day and discharge stands among the zone's near orders, and no twin surgery comes after
    its discharge. RED on release 40k (the order dropped for three rows; the surgery day and the discharge, both chained
    to the admission, drawn apart: the perioperative record's twin put the surgery after the discharge on about one
    row in seven) and with `ORDERS_NEARLY` off."""
    iso = _operations(6000, 13, "iso")
    for row in (5, 2500, 4000):
        surgery = datetime.datetime.fromisoformat(iso["surg_day"][row])
        iso["disch"][row] = (surgery - datetime.timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")
    zone = _zone(iso, "iso-datetime")
    assert ["surg_day", "disch"] in zone["orders_near"]  # type: ignore[operator]
    for seed in (0, 1):
        rows = _read(inside_dates.write_dates(zone, 6000, iso["pat_key"], seed=seed))
        assert sum(1 for row in rows if row["surg_day"] > row["disch"]) == 0, seed  # type: ignore[operator]


def test_a_near_order_is_held_by_the_day_never_at_the_minute() -> None:
    """The operations table written in full, three of its 6,000 admissions typed half an hour after their patient
    entered the room (a slip): admission and in-room stand among the zone's near orders, not its orders, and the twin
    holds that order by the day -- no in-room time on a day before its admission's -- never by the minute: no more
    in-room times on their admission's very minute than chance gives (real none), and the in-room times between 07:00
    and 09:59 within four points of the real share. RED on release 40k (no near order) and with the near order held
    at the instant, as lane FIXF1 first held it (the perioperative record's twin then put 15.7 per cent of its in-room
    times on the admission's minute, real 0.01)."""
    iso = _operations(6000, 17, "iso")
    for row in (11, 3000, 5000):
        entered = datetime.datetime.fromisoformat(iso["in_room"][row])
        admitted = entered + datetime.timedelta(minutes=30)
        iso["adm"][row] = admitted.strftime("%Y-%m-%d %H:%M:%S")
        went_home = datetime.datetime.fromisoformat(iso["disch"][row])
        iso["stay_days"][row] = f"{(went_home.date() - admitted.date()).days}"
    zone = _zone(iso, "iso-datetime")
    assert ["adm", "in_room"] in zone["orders_near"]  # type: ignore[operator]
    assert ["adm", "in_room"] not in zone["orders"]  # type: ignore[operator]
    real = _read(iso)
    real_morning = sum(1 for row in real if 7 <= row["in_room"].hour <= 9) / len(real)  # type: ignore[union-attr]
    for seed in (0, 1):
        rows = _read(inside_dates.write_dates(zone, 6000, iso["pat_key"], seed=seed))
        held = [row for row in rows if row["adm"] is not None and row["in_room"] is not None]
        assert sum(1 for row in held if row["in_room"].date() < row["adm"].date()) == 0, seed  # type: ignore[union-attr]
        at_minute = sum(1 for row in held if row["in_room"] == row["adm"])
        assert at_minute <= 0.005 * len(held), (seed, at_minute)
        morning = sum(1 for row in held if 7 <= row["in_room"].hour <= 9) / len(held)  # type: ignore[union-attr]
        assert abs(morning - real_morning) <= 0.04, (seed, morning, real_morning)


def _stays_held(seed: int) -> "tuple[dict[str, object], float, float]":
    """The operations table written in full, three of its 6,000 discharges typed an hour before their patient left the
    room (a slip); its dates zone with its stored durations as the profile step builds them; a twin's dates; and the
    shares of the twin's rows whose stored stay in days equals its dates once `durations_held` placed them, checking
    the zone's near orders and not checking them."""
    iso = _operations(6000, 19, "iso")
    for row in (17, 2900, 4800):
        went_home = datetime.datetime.fromisoformat(iso["out_room"][row]) - datetime.timedelta(hours=1)
        iso["disch"][row] = went_home.strftime("%Y-%m-%d %H:%M:%S")
        admitted = datetime.datetime.fromisoformat(iso["adm"][row])
        iso["stay_days"][row] = f"{(went_home.date() - admitted.date()).days}"
    gathered = inside_dates.census("", {}, ("case_key", "pat_key"))
    for name in ("case_key", "pat_key", *DATES, "risk_class", "stay_days"):
        inside_dates.take_column(gathered, name, iso[name])
    zone = inside_dates.zone_of(gathered)
    at = inside_dates.tie_rows(6000)
    sources = [inside_dates.TieSource("stay_days", "number", inside_dates.tie_held(iso["stay_days"], at, "number"),
                                      [], [], 0)]
    rules = inside_dates.durations_of(zone, gathered, at, sources)
    assert [rule["column"] for rule in rules] == ["stay_days"], rules
    zone["durations"] = rules
    written = inside_dates.write_dates(zone, 6000, None, seed=seed)
    shares: "list[float]" = []
    for checked in (zone, {key: zone[key] for key in zone if key != "orders_near"}):
        cells = {name: list(written[name]) if name in written else list(iso[name])
                 for name in inside_dates.duration_columns(zone)}
        cells.update(inside_dates.durations_held(checked, cells, 6000, seed))
        held = read = 0
        for row in range(6000):
            admitted, went_home = _moment(cells["adm"][row]), _moment(cells["disch"][row])
            if admitted is None or went_home is None:
                continue
            read += 1
            held += int(float(iso["stay_days"][row]) == (went_home.date() - admitted.date()).days)
        shares += [held / read]
    return zone, shares[0], shares[1]


def test_a_near_order_keeps_a_stored_stay_off_its_dates_only_by_the_day() -> None:
    """Three of the operations table's 6,000 discharges typed an hour before their patient left the room (a slip): out
    of the room and discharge stand among the zone's near orders, and the stored stays in days placed on a twin's dates
    (`durations_held`) equal their dates on as many rows, within a fifth of a point, as when the near orders go
    unchecked -- a stay is kept off its dates where a near order breaks by the day, never because the discharge's time
    of day falls before the out-of-room time on the stay's last day. RED on release 40k (no near order) and with the
    stored durations checking a near order at the instant (a point fewer here; the perioperative record's twin then
    held its stays on 77 per cent of rows, real 100)."""
    zone, checked, unchecked = _stays_held(3)
    assert ["out_room", "disch"] in zone["orders_near"]  # type: ignore[operator]
    assert checked >= unchecked - 0.002, (checked, unchecked)


def test_a_near_order_keeps_tied_dates_in_place_only_by_the_day() -> None:
    """Three of the operations table's 6,000 admissions typed half an hour after their patient entered the room (a
    slip), and beside each operation its booked slot (early or late in the day): the slot ties the surgery day's chain
    (lane STATS-B), and the ties (`tied_again`) move as many rows when they check the zone's near orders as when they
    do not -- a near order keeps a row's dates where it breaks by the day, never because a surgery day at midnight
    falls before its admission's time of day, or an in-room time before it. RED with the ties checking a near order at
    the instant."""
    iso = _operations(6000, 23, "iso")
    for row in (13, 3100, 5200):
        entered = datetime.datetime.fromisoformat(iso["in_room"][row])
        admitted = entered + datetime.timedelta(minutes=30)
        iso["adm"][row] = admitted.strftime("%Y-%m-%d %H:%M:%S")
        went_home = datetime.datetime.fromisoformat(iso["disch"][row])
        iso["stay_days"][row] = f"{(went_home.date() - admitted.date()).days}"
    draw = random.Random(23)
    iso["slot"] = [("early" if datetime.datetime.fromisoformat(cell).hour < 10 else "late")
                   if draw.random() < 0.9 else draw.choice(("early", "late")) for cell in iso["in_room"]]
    gathered = inside_dates.census("", {}, ("case_key", "pat_key"))
    for name in ("case_key", "pat_key", *DATES, "risk_class", "slot"):
        inside_dates.take_column(gathered, name, iso[name])
    zone = inside_dates.zone_of(gathered)
    assert ["adm", "surg_day"] in zone["orders_near"]  # type: ignore[operator]
    assert ["adm", "in_room"] in zone["orders_near"]  # type: ignore[operator]
    at = inside_dates.tie_rows(6000)
    levels = [cell for _count, cell in sorted((-iso["slot"].count(cell), cell) for cell in set(iso["slot"]))]
    sources = [inside_dates.TieSource("slot", "label", [iso["slot"][row] for row in at], [], levels, 0)]
    inside_dates.tie_chains(zone, gathered, at, sources)
    assert "tie" in zone["columns"]["surg_day"]["chain"]  # type: ignore[index]
    written = inside_dates.write_dates(zone, 6000, None, seed=4)
    moved: "list[int]" = []
    for checked in (zone, {key: zone[key] for key in zone if key != "orders_near"}):
        cells = {name: list(written[name]) for name in DATES}
        cells.update({name: list(iso[name]) for name in inside_dates.tie_columns(zone)})
        again = inside_dates.tied_again(checked, cells, 6000, 4)
        assert "surg_day" in again
        moved += [sum(1 for row in range(6000) if any(again[name][row] != cells[name][row] for name in again))]
    assert moved[0] >= moved[1] - 3, moved
