"""The dates zone of the inside record and the writer of a twin's dates (lane IN-5).

THE OWNER'S RULING (2026-11-18): a twin's dates keep the real weekday and
the real time of day, and their day of the month is made up, built so that
analyses by weekday, hour, season, month and year, the time between two
dates, the time to an event and the gaps between a patient's visits behave
as on the real table. Safe Harbor binds the twin: no twin date is any real
person's date; a made-up day that lands on a real calendar day by chance is
the class the owner accepted.

WHAT THE ZONE HOLDS (`build_zone`; the record's `zones["dates"]`). A model,
never data: no row, no person's dates, no list of real days. For each date
column:

* its reading (a member of the product's date vocabulary,
  `parsing.DATE_FORMATS`, one of the product's date layouts naming a day
  -- `layout {M}/{D}/{YY} {H}:{MI}`, a two-figure year in its window --
  the description read it under (`LAYOUTS_READ`, lane FIXF1), or a
  counting system of `date_counts.MEMBERS` the person declared) and its
  spellings (the written forms, as shares);
* its CALENDAR: for each year, the shares of the 84 cells of month by
  weekday. Years, months, seasons and the weekday within each month are
  carried; the day of the month is not;
* its CLOCK where it writes one: hour by weekday, minute by hour and the
  second, as shares; by the levels of one label column (two to ten levels)
  where that column moves the clock (hand-typed rows on five-minute marks,
  device rows at any minute);
* its CHAIN where an earlier date column of the same row stands nearest
  to it (the smallest spread of the difference): the gap to that column as
  a quantile function of `GAP_GRID` points, by the levels of one label
  column where the gap is minutes or hours (a lag by route, a duration by
  service), by the reference's weekday where it is days (a stay ending on
  a weekday the real stays end on), and the joint presence of the two;
  where it is days and both write a clock, the instants' gaps of the rows
  ending on their reference's own day (`SAME_DAY_GAPS`, lane FIXF1);
* its LINK where no chain ties it: the rank correlation of its instants
  with the earlier date column of its row it correlates with most, per
  million (`RANKS_LINKED`, lane FIXF1) -- a coefficient, no date;
* with a person column and several rows a person, the TIMELINE: the
  census of each person's first date and the gaps between a person's
  consecutive dates; and the months fewer persons than the floor hold,
  pooled with their neighbours into blocks the floor holds (lane MONTHS,
  `_month_blocks`: those blocks' months, no count).

Every table of shares is written per million (`PER`), so the zone's size
follows its columns, levels, years and grid points, never its rows.

WHAT THE WRITER KEEPS (`write_dates`, the hook the generate step calls).
A date with no reference (a person's first date, a column standing alone)
takes its year and month from the calendar, its weekday from that month's
weekday shares and its day of the month MADE UP: each day of the month
weighs its weekday's share divided by the number of such weekdays in the
month, so the weekday shares come back exactly and the day falls on any of
the month's days of that weekday. The time of day comes from the clock.
A chained date is its reference plus a gap drawn from the chain's quantile
function (days for a day-scale chain, the date's own clock then drawn from
its census -- on the reference's own day, one of the real same-day
intervals where the zone keeps them; seconds for a minute-scale one,
minutes heaped on five-minute marks where the census heaps them). Where
every real gap is at least nought, so is every twin gap: no later column
precedes its reference and a person's dates come in order. A column every
present cell of which stands at midnight is a day and chains on the day
scale, its midnight kept (`DAYS_AS_DAYS`); where an order no real row
breaks is held by lifting a date, the dates chained to it move with it
(`SPACING_KEPT`); an order of two columns' days a few real rows break is
held by whole days, each time of day kept (`ORDERS_NEARLY`). A column standing alone with a link takes its dates
from its own calendar and deals them among its rows by a score mixing its
reference's rank with noise in the link's proportion (`RANKS_LINKED`).
A person whose last date would pass the
real calendar's last month is moved earlier by whole weeks, which keeps
every weekday and every gap. Where the description does not publish a
timeline's months at their counts, its persons are then moved, each
person's dates together and by whole weeks, toward the calendar's own
counts of its months, as far as such moves bring them (lane MONTHS,
`_held_months`), a month fewer persons than the floor hold never held
alone, a date moved across a change of clocks keeping its local clock.

EVERY TWIN DATE LIES IN ITS COLUMN'S REAL MONTHS (lane IN-5, batch 4zz):
the first day of the calendar's first month to the last day of its last.
A person's placement, and every whole-week move that holds the
description's twin's months (`_held_months`), stays inside the room the
person's dates -- and the dates chained to them -- leave in their own
columns' months; a last pass (`_kept_inside`) moves anything still outside
in with its person or its row's chain, by whole weeks where they fit.

WHAT IT DOES NOT KEEP (stated): the day of the month (paydays, the first
of the month, a holiday's own day); a gap's relation to columns other than
its one label column (the generate step's, through `ranks`); the serial
pace of one person's gaps (the trajectories', through `ranks`); a date
column the product reads at a month or a quarter (no day to make up: the
marginals zone carries it).

THE HOOK. `write_dates(zone, rows, people=..., given=..., ranks=...,
present=..., seed=...)` returns each date column's twin cells. `people`
names each twin row's person; `given` holds the twin's cells of the label
columns the zone conditions on; `ranks` holds, for a column, one number in
(0, 1) a row that the generate step chose to tie the date to its other
columns (the position of the calendar for a first date, of the gap for a
chained one); `present` the rows that hold a date. Each is optional.

INSTANTS, TO THE NANOSECOND. A moment is fitted, ordered and drawn as an
instant: a stamp written with an offset (`09:00+02:00`) is read as the
instant it names (`07:00Z`), so the gaps, the chains and the orderings are
the real intervals whatever offsets the cells wear, and each twin cell is
written back in its own spelling's offset (the instant moved by it). The
time of day is counted in nanoseconds (`TICKS` a second), so a fraction of a
second is carried through the gaps and written from the moment itself (a
tenth of a second between two stamps stays a tenth); a first date of a
column that writes fractions draws its own. `moment_of`, the public reader,
gives the instant to the whole second.

No randomness is imported: the draws are SplitMix64 streams of the seed
and the column's name (as lane IN-1's checks draw), so the same zone and
seed write the same bytes. Nothing here prints, logs or raises a value of
the zone.
"""

import dataclasses
import math
import typing

from synthtwin import arrays, chain_walk, date_counts, offset_rules, parsing, twinstore

ZONE = "dates"
# Version 2: moments are instants in nanoseconds (version 1 held wall clocks in whole seconds; a writer reading one
# would draw gaps a billion times too short, so it refuses it and the twin keeps the description's dates).
# Version 3: every census a twin's day or minute is drawn from is pulled toward its pooled shape as far as the
# real departures from that shape allow (`_concentration`), and where a person starts inside its room is kept as
# shares of `PLACE_BINS` bins: a version 2 zone held the persons' first dates by band in cells of month by
# weekday of a few real persons each and their places on a grid of real persons' own places, and its twins sat on
# real persons' times (lane IN-5b), so the writer refuses it and the twin keeps the description's dates.
VERSION = 3
GAP_GRID = 1001
CELL_GRID = 201
PER = 1_000_000
SPELLING_CAP = 64
CONTACT_CAP = 1000
YEAR_CAP = 1000
PARENT_LEVELS = 10
PARENT_LEAST_ROWS = 30
PARENT_MOVE = 0.02
CHAIN_LEAST_SHARE = 0.5
# AN ORDERED COLUMN CHAINS WHATEVER ITS GAP'S SPREAD (lane STATS-F, on lane CAT-B's finding). A column whose gap to its
# nearest earlier column spreads more than half its own spread stands alone, its calendar its own: two dates of one row
# that merely share a calendar are not tied by a gap the twin would invent. But a column that follows its reference on
# every row both hold -- an end and its start, a discharge and its admission -- is tied by that order, and drawn alone
# it was only pushed up to its start where it fell before it: on the health data zoo's time-edge table (ends 1 to 900
# days after their starts) 1,656 of 12,078 twin ends equalled their start and 1,653 lay more than 900 days after it,
# where no real one does, so every duration an analysis reads was wrong on about a quarter of the rows. Such a column
# now chains to its reference: its gap is drawn from the real gaps (by the reference's weekday, as every chain's).
# Only where those gaps, added to another row's reference, stay inside the column's own range but for `ORDERED_SPILL`
# of the rows (`_spilled`, on at most `ORDERED_PROBE` rows): an end written as a far-off stand-in on many rows (an
# open end of 9999-12-31 read as a date) holds gaps no other row's start can take, and chained it would write those
# rows' ends past it (into the year 9998 or beyond 9999 on that table), so it stands alone as before.
ORDERED_CHAINS = True
ORDERED_SPILL = 0.02
# THE DATES OF A PATIENT OR A STAY, READ ONCE A UNIT (lane DATES, plan P4-D640; `inside_levels`). A birth stands before
# the patient's first row and a death after the last one: such a column is chained to that date whichever side it stands
# on (`_on_one_side`: `SIDE_SHARE` of the units), however wide its distances spread, unless more than `SIDE_SPILL` of
# them would leave the column's own range on another patient (the day a table was drawn on, one for every patient).
SIDE_SHARE = 0.98
SIDE_SPILL = 0.5
# ...and nearly every patient has a distance of its own from its birth to its first row, so the distances in order are
# read eleven at a time (`_over_units`): the record then holds what eleven patients tell together, never the distance of
# one, and the twin meets a real distance as often as chance does.
UNITS_A_STEP = 11
# ...and a distance that would take a patient's date out of its column's days goes to another patient, for that one's own
# (plan P4-D646; `_strays_traded`, `_traded_inside`: at most `STRAY_TRIES` asked), so none is lost. Drawn anew, the
# longest and the shortest went first: beside four years of admissions, births of 1935 to 1999 kept a spread of 18.4
# years for the real 18.8, the twentieth of the patients born first a year too late, the last a year too early.
STRAY_TRIES = 64
# EVERY SPELLING OF DATES THE PRODUCT READS (lane FIXF1; class G1 of the third public-data round, on a perioperative
# record). The zone read the named members of the date vocabulary alone, so a column written in one of the product's
# LAYOUTS -- `3/14/21 7:05`, the layout `{M}/{D}/{YY} {H}:{MI}` (no named member writes a two-figure year beside a
# clock), a SAS or an HL7 stamp -- was skipped and kept the description's own twin, each date column drawn alone:
# measured on an invented operations table of 20,000 rows written so, the patient left the room before entering on
# 50.2 per cent of twin rows (none real), the minutes in the room had a median of -4,229 (real 170), the discharge
# came before the admission on 49.4 per cent and no in-room time fell on its surgery day, while the same table written
# `2021-03-14 07:05:00` kept every one of those orders. A column read under a layout is now read, chained, ordered and
# timed as every date column is, and written back by the layout's own writer (`parsing.written_layout_date`), its
# flexible fields at the widths its cells show (`_layout_key`, `_layout_spelled`); a layout naming no day (a month, a
# quarter) is not read (the marginals zone carries it). Off, the zone reads the named members alone, as release 40k.
LAYOUTS_READ = True
# A DAY WRITTEN AS A STAMP STAYS A DAY (lane FIXF1, the same table). A column whose every present cell stands at
# midnight -- a surgery day written `3/14/21 0:00` or `2021-03-14 00:00:00` -- holds days, not instants: chained on the
# minute scale to an admission written with its hour, it took that hour (0.4 per cent of the twin's surgery days at
# midnight, every real one), so the in-room times chained to it fell on another day on 47.8 per cent of twin rows and
# the surgery day came before the admission's day on 24.9 per cent (none real). It now chains on the day scale
# (`_chain`), its clock its own census's, and a date drawn on its reference's day is lifted to the reference's time
# only where the real INSTANTS never come before it (`_Chain.ordered`), not where only their days are ordered: the
# surgery day's midnight stands before the admission's morning of the same day, as on every real row. Off, as 40k.
DAYS_AS_DAYS = True
# A DATE LIFTED TO HOLD AN ORDER CARRIES THE DATES CHAINED TO IT (lane FIXF1, the same table). Where the twin breaks an
# order no real row breaks, the later column's date is lifted to the earlier's (`_ordered`); it was lifted alone, so the
# dates chained to it stayed where they were and the intervals between them collapsed: 408 of the 20,000 twin stays in
# the room fell under the real shortest (40 minutes), 216 of them of no minutes at all -- each an in-room time lifted to
# its admission's hour, which the in-room time's own chain (to the surgery day) does not know, and the leaving time
# lifted after it. The dates chained to a lifted one, at any depth, now move with it (`_carried`): by the same instant
# on a minute-scale chain, by the same number of days on a day-scale one. Off, as release 40k.
SPACING_KEPT = True
# A DAY-SCALE CHAIN'S SAME-DAY ROWS KEEP THEIR REAL INTERVAL (lane FIXF1). A chain whose gaps run past a day is drawn as
# a number of days and the column's own time of day; on a row drawn onto its reference's own day that clock was drawn
# apart from the reference's and lifted to it where it fell before, so the interval of a same-day pair was anything
# from none to the rest of the day: of 5,000 invented devices kept in place 2 hours to 30 days, 88 of the twin's were
# removed the minute they were placed and 252 within 2 hours, in each of five layouts (none real). Where both
# columns write a clock, the zone keeps the instants' gaps of the real rows ending on their reference's own day as a
# quantile function (`same_day`, at least `SAME_DAY_LEAST` such rows), and a twin row drawn onto that day takes its
# time from one of them (`_after`). Off, as release 40k.
SAME_DAY_GAPS = True
SAME_DAY_LEAST = 30
# TWO DATES OF A ROW THAT NO CHAIN TIES KEEP THEIR RANK LINK (lane FIXF1; class 1 of the round's statistics diagnosis,
# STATDIAG-1). A column whose gap to its nearest earlier column spreads more than half its own spread, and does not
# follow it on every row, stands alone (`_chain`), so it was drawn with no regard to the dates beside it: measured on
# the rounds' twins, a report's event date and its receipt date correlated 0.299 real and -0.005 twin, a therapy's
# start and its event 0.717 and 0.046, a case's onset and its specimen 0.567 and 0.001. Such a column now keeps, as a
# relation, the rank correlation with the earlier column of its row it correlates with most (`_link`: the correlation
# itself, per million, where it reaches `LINK_LEAST`), and the twin deals the column's own drawn dates among its rows by
# a score mixing the reference's rank with noise in that proportion (`_linked`): its calendar stands date for date, its
# order to the reference follows the real correlation. No date, no gap and no person is kept; only the coefficient.
# Off, as release 40k.
RANKS_LINKED = True
LINK_LEAST = 0.1
LINK_PROBE = 20_000
# AN ORDER A FEW REAL ROWS BREAK IS STILL AN ORDER, BY THE DAY (lane FIXF1, the perioperative record's surgeries). The
# twin holds every order of two date columns no real row breaks (`orders`, `_ordered`); one real row that broke it
# dropped it whole, so two dates chained apart to one reference were drawn with no regard to each other: on that
# record 2 of 65,714 real surgeries were dated after their discharge (a typing slip), the order fell, and the twin put
# the surgery day after the discharge on about one row in seven. Where one column's DAY is at or before another's on
# all but `ORDER_EXCEPTIONS_SHARE` of the rows holding both (`orders_near`, `_days_nearly_before`), the twin holds that
# order on every row by whole days: the later date is moved onto the earlier's day, its own time of day kept, and the
# dates chained to it move with it; the stored durations and the ties keep a row's dates where a move would break it
# by the day. Never by the minute: held at the instant, the same record's in-room times were lifted onto the very
# minute of the admission on 15.7 per cent of twin rows (real 0.01), the in-room times between 07:00 and 09:59 fell
# from 39 to 23 per cent (real 39), and the stays' lengths equalled their dates on 77 per cent of rows (real 100).
# Off, as release 40k.
ORDERS_NEARLY = True
ORDER_EXCEPTIONS_SHARE = 0.001
# TWO CLOCKED TIMES OF ONE DAY KEEP THEIR REAL INTERVAL (lane FIXI1; class G1 of the third public-data round, lane
# FIXF1's carried items 4 and 10). A column whose time of day is drawn from its own clock census -- one heading its own
# chain (an admission), or chained to another by whole days (a discharge, chained to its admission) -- was drawn with
# no regard to the times of the other columns of its row that fall on its day: an order of two times a few real rows
# break is held by the day only (`ORDERS_NEARLY`), so on the perioperative record's surgeries the twin put 26.8 per cent
# of its in-room times before their admission's time on the same day (real 0.02) and 15.6 per cent of its discharges
# before their patient left the room (real 0.15), and lifting the later time onto the earlier's minute had put 15.7 per
# cent of its in-room times on their admission's very minute. The zone now keeps, for such a column, the other clocked
# columns of its row whose times on a shared day keep one order on at least `LINK_ORDER_SHARE` of the real rows sharing
# the day (at least `SAME_DAY_LEAST` of them), the tightest intervals first, at most `LINK_PARTNERS_MOST`: each partner
# and the real intervals between the two on those rows, as a quantile function (`clock_links`, `_clock_links`). On
# every twin row where the column and a partner fall on one day, its time is that partner's plus an interval drawn from
# them, inside that day and on the right side of every other time it keeps an order with (`clocks_linked`, after every
# step that moves a date): the day of every date stays as it was drawn,
# so every order by the day, every stored count of days and every month stands. No date, no day of the month and no
# person is kept; only intervals of time. Off, the twin's dates as release 40l.
CLOCKS_LINKED = True
LINK_ORDER_SHARE = 0.99
LINK_PARTNERS_MOST = 4
# ...AND ON A DAY NO PARTNER SHARES, THE CLOCK OF SUCH DAYS (`LINK_APART_CLOCK`): the column's own clock mixes the hours
# of the days it shares with a partner (a same-day admission early in the morning) with the others (an admission days
# before the operation, at any hour), so the twin's rows on a day no partner shares took the mixture: measured on the
# perioperative record's dates zone, admissions before 07:00 39.1 per cent with the links (real 35.6). The link keeps
# the clock of the real rows on a day no partner shares (the census every clock is, at least `SAME_DAY_LEAST` rows),
# and such a twin row's time is drawn from it.
LINK_APART_CLOCK = True
# A DATE WHOSE REFERENCE IS BLANK ON A ROW IS PLACED BY ANOTHER OF ITS ROW (lane FIXI1). A chained column's row whose
# reference is blank was drawn from the column's own calendar and clock, with no regard to any other date of its row:
# on the perioperative record's surgeries, on the 1,202 twin anesthesias whose two room times are blank (real 1,243),
# the anesthesia stop fell on a day of its own -- a median of 458 minutes after the start, a tenth of them more than
# 470 days after, 19 per cent at or before it (real: a median of 121 minutes, none past a day, none at or before).
# Where at least `SAME_DAY_LEAST` real rows hold the column and not its reference, the zone keeps a second
# chain measured on those rows alone (`alone`, `_alone_chain`): the earlier column `_chain` reads as their nearest,
# the primary reference aside, and the real gaps to it there. A twin row whose reference is blank and that second
# reference present is placed by it (`_date_moments`); with neither, by the column's own calendar and clock, as
# before. Only gaps of time are kept, as every chain's. Off, as release 40l.
CHAINS_ALONE = True
# A PERSON'S DAYS WRITTEN AS STAMPS STAY DAYS (lane FIXI1; the perioperative record's medication orders). The persons'
# timeline reads a column on the minute scale wherever a person's dates fall on one day more often than not (the middle
# gap nought), even where every real cell stands at midnight (a day written `2019-05-10 00:00:00`): scaling a person's
# dates onto the span its band's persons cover put them at any time of day, so 42 per cent of the twin's order days
# stood at a clock time no real row writes, and the start days written at midnight fell before them on the same day on
# 41.2 per cent of the rows (real none). Such a column's timeline says so (`days_only`) and its dates are written at
# midnight on the days the timeline draws. (Read on the day scale instead, the timeline spread a person's orders more
# than the real ones: persons whose orders fall on one day 51.5 per cent, real 59.1, the minute scale's 63.0.) Off, as
# release 40l.
TIMELINE_DAYS = True
# A TIMELINE'S PERSONS PLACED IN THEIR COLUMN'S WINDOW, NOT ONLY ITS MONTHS (lane STATS-F; `_timeline_moments`).
TIMELINE_IN_ROOM = True
# A TIMELINE'S MONTHS HELD TO THE COLUMN'S OWN CALENDAR (lane MONTHS, 2026-12-07). A persons' timeline is drawn as a
# first date and gaps, so its month census drifts wherever nothing holds it: measured on release 40e's catalogue at
# 20,000 rows on the shipped route, the timeline columns whose description publishes no month counts read their monthly
# counts off by 6 to 25 per cent on average (a fresh sample of the same size: about 3), an invented season (OMOP
# measurements: season chi-square 116 against the real 16) and a trend, and a real step at an interrupted time series
# lost (admissions: level change -0.021, p 0.47, against the real -0.126, p < 0.001); the months that do hold were those
# the description lists at their counts (`_held_months`, lane STATS-E). The column's calendar already holds each
# month's real share of its dates (`_calendar`: a month keeps its own share; only its weekdays are pulled), so the
# generate step names such a timeline (`months_calendar`) and its persons are moved by whole weeks, each person's
# dates together, toward the calendar's shares as far as such moves bring them (`_persons_months_held`, weighed by
# the squared surpluses), a date of a column that follows a change of clocks moved in local time (`_moved`) and only
# where the move keeps every clock and every interval among the person's dates (`_clock_safe`: release 40f's outside
# review, item 4). A month held by fewer persons than the description's floor (its distinct persons as the key rule
# reads them, every row no person names one unknown person: `_census_holder`, the review's item 3) is never held
# alone: it is pooled with its neighbours into a block the floor holds (`_month_blocks`, the only thing the record
# gains: each block's first and last month and its month held alone), whose dates go to that month or are spread by
# days. Off (or a record written without the blocks), the timeline is drawn as on release 40e.
TIMELINE_MONTHS_HELD = True
ORDERED_PROBE = 20_000
SAMPLE = 4000
READ_PERCENT = 95
DAY = 86400
# A moment's time of day in nanoseconds, as `date_counts` settles a count: `TICKS` a second, `DAY_TICKS` a day.
TICKS = date_counts.SECOND // date_counts.NANOSECOND
DAY_TICKS = DAY * TICKS
WEEK = 7
HEAP_LINE = 0.3
REDRAWS = 8
# The halvings that find the stretch of a person's gap positions whose dates span what its band's real persons span
# (lane STATS-D): over SPAN_REACH either side of no stretch on the logarithm's scale, stopped once within SPAN_CLOSE.
SPAN_HALVINGS = 12
SPAN_REACH = 5.0
SPAN_CLOSE = 0.01
# A miss no span can reach: a person none of whose tries fits its room (`_fitted_dates`).
_NO_FIT = float("inf")
# The points of each band's quantile function of its persons' spans (`_span_grids`).
SPAN_GRID = 21
# A TIMELINE OF MINUTES SPANS BY ITS START (lane STATS-G): each band's spans are kept again by the four-hour block of the
# day its persons' first moments fall in (keyed band, BLOCK_MARK, block), and a person's moments, drawn gap by gap, are
# scaled onto the span its band's persons starting in its block span, each moment kept on its drawn minute of the hour
# (`_scaled_onto`). Drawn gap by gap from the first moment alone, a person's later moments did not know where its window
# ends: the battery's orders (each person's orders spread over five days from a daytime start) held the persons' last
# orders at night 0.372 to 0.375 against a real 0.344, every order 0.366 to 0.369 against 0.373, at 100,000 rows; and the
# stretch that fitted a person's span moved its gaps by whole days only (`_kept_on_weekdays`), which cannot shorten a
# gap of hours, so persons of many orders spanned up to 257 hours where no real one spans 120.
SPANS_BY_START = True
BLOCK_MARK = ":"
# The persons' first moments' clock kept by the band of their numbers of dates where that moves it most
# (`_first_clock_entry`, lane STATS-G).
FIRST_CLOCK_BY_BAND = True
# Each quantile grid's ends a quarter of a cell inside its sample's own (`_grid`, lane STATS-G).
GRID_ENDS_INSIDE = True
# A person's span read among the persons of its own number of dates where the zone keeps thirty of them or more
# (`_span_grids` keys COUNT_MARK and the count; lane STATS-G).
SPANS_BY_COUNT = True
COUNT_MARK = "n"
COUNT_RUNS_MOST = 200
HOUR_TICKS = 3600 * TICKS
# The two kinds of day's hours (weekdays, the weekend) and each kind's days read about their pooled hours as fitted
# (`_concentration_pooled`), the kinds pulled toward their precision-weighted centre, not toward the pooled hours the
# weekdays make almost alone (`_kinds_pulled`, lane STATS-G).
KINDS_CENTRED = True
MIXED_TRIES = 200
MIXED_LEAST = 3
MIXED_SHARE = 0.005
# The counting system a held column's counts are read in (`_mixed_reading`'s ``held``), by their whole figures:
# days (Excel's count from 1899-12-30), seconds and milliseconds from 1970.
HELD_COUNT_MEMBERS = {date_counts.DAY_FIGURES: date_counts.EXCEL_1900, 10: date_counts.SECONDS_SINCE_1970,
                      13: date_counts.MILLISECONDS_SINCE_1970}
MIXED_SET_ASIDE = ("compact-date", "two-digit-month-first-date", "two-digit-day-first-date",
                   "dotted-two-digit-month-first-date", "dotted-two-digit-day-first-date")
CELL_SHARE = 0.01
TIGHTER = 0.9
BANDS = (2, 3, 4, 5, 7, 10, 20, 50)
FIRST_BANDS = (1, 2, 3, 4, 5, 7, 10, 20, 50)
BAND_GRID = 101
# Where a person starts inside the room its span leaves: shares of this many equal bins, a place drawn evenly
# inside its bin (a tenth of the room: wide against any person's span of dates, so no real person's place is kept).
PLACE_BINS = 10
# THE WEEKDAY A DAY-SCALE GAP LANDS ON (lane STATS-A, batch 4zz). A quantile function of gaps on 101 or 201 points
# holds a gap every few days where the gaps run to months, so the weekday a drawn gap lands on was whatever those few
# points' gaps happened to fall on: measured on the type battery's date table (20,000 rows, 5,000 persons, gaps up to
# three years), each weekday cell's grid put the gaps' weekday shares up to 0.08 from the real ones (0.037 on average),
# and the twin's later dates drifted to 2,400 Mondays and 2,043 Sundays for the real 2,227 and 2,190 (validate's window
# about 150). So each grid keeps, for each of `LANDING_BINS` equal parts of its positions whose gaps span a week or
# more, where its real gaps land (`_landings`): a cell of one weekday of the date before keeps the weekday they land
# on; a grid of every weekday (a band's, the timeline's, a chain's, read where a weekday keeps no cell of its own)
# keeps each gap's days past whole weeks (a weekly schedule) or the weekday they land on (a clinic open on weekdays),
# whichever the real gaps follow more closely (`_past_weeks_fit`).
# The writer moves the grid's gap by at most three days inside that part's span to land on a weekday drawn from them
# (`_landed`). A part narrower than a week (gaps of nought, whole weeks, a few days) keeps the grid's own gap, so
# same-day repeats and weekly schedules stand.
LANDING_BINS = 10
# What a grid of every weekday keeps (`_past_weeks_fit`): its gaps' days past whole weeks, or the weekday they land
# on; a zone written before the choice keeps days past whole weeks.
LANDINGS_PAST_WEEKS = "past_weeks"
LANDINGS_WEEKDAY = "weekday"

# The members of the product's date vocabulary the zone reads, in the
# product's own order (a cell two members read is read by the first).
TEXT_MEMBERS = (
    "iso-datetime",
    "iso-date",
    "slashed-iso-datetime",
    "slashed-iso-date",
    "compact-date",
    "month-first-datetime",
    "day-first-datetime",
    "month-first-date",
    "day-first-date",
    "textual-day-first-date",
    "textual-month-first-date",
    "dotted-month-first-date",
    "dotted-day-first-date",
    "two-digit-month-first-date",
    "two-digit-day-first-date",
    "dotted-two-digit-month-first-date",
    "dotted-two-digit-day-first-date",
    "iso-mixed",
)
CLOCK_MEMBERS = ("iso-datetime", "slashed-iso-datetime", "month-first-datetime", "day-first-datetime", "iso-mixed")
_ISO_MEMBERS = ("iso-date", "iso-datetime", "iso-mixed")

# -- THE HELD DATES KEEP A USABLE CALENDAR (lane DATES, 2026-12-05) ------------------------------------------------
#
# THE DEFECT (release 40d, measured by lane DATES on the health data zoo at 20,000 rows on the shipped route). A date
# column the description holds as record numbers -- a birth date, a birth year, a case date written as an Excel day
# count or as a day count from 1840, a birth date with a two-figure year -- was never read by this zone (the census
# skips every column held as record numbers), so its twin kept the description's own twin's cells: made-up dates in
# years no date of the table takes (2028 to 2173; 9010 to 9999 for a column of birth years), or blank cells where
# such years had no room (two-figure years). Code that computes an age or an interval ran on the twin and read
# nonsense: every age below nought, a stay of minus decades, a case volume spread over 27 years.
#
# FIVE SWITCHES, EACH ONE LINE. THE OWNER DECIDED ON 2026-12-05 (release 40e): births keep their real years, 90 or
# more one year (`BIRTH_YEARS_KEPT`, YES), and the other held dates follow the rule of every date column
# (`HELD_DATES_ON_THE_CALENDAR`, YES). Each switch stays one line, and all five off give release 40d's twin.
#
# `HELD_DATES_ON_THE_CALENDAR` (THE OWNER'S YES, 2026-12-05): a held column of dates that is no birth (`_take_held`)
# is read and written by this zone as every other date column is -- its calendar of year, month and weekday, its
# clock, its chain and the persons' timeline, the day of the month made up (the owner's ruling of 2026-11-18) -- and
# written back in its own spellings or counts. What reaches the twin beyond the year: the column's month and weekday SHARES, as for every date column,
# never a person's own date; a made-up day that lands on a real calendar day by chance is the class the owner
# accepted on 2026-11-18.
#
# `BIRTH_YEARS_KEPT` (THE OWNER'S YES, 2026-12-05): a held column of births keeps the real distribution of its
# YEARS and nothing finer. The census counts each year in people (rows, where no person column repeats); every year
# that shows an age of 90 or more in this release's reference year (`taxonomy.year_cutoff`, 1937 for 2027) is pooled
# into ONE cohort written as that cut year, as Safe Harbor allows ("aggregated into a single category of age 90 or
# older"); and the years are pooled, oldest first, into blocks each held by at least the description's floor of
# people (`_floored_years`), so no year's count of one to ten people is kept. The zone holds those blocks and NOTHING
# of a birth's month or day: the twin's month and day are made up, evenly over the year, so no twin birth date is
# any person's own date by construction; one made up on the real birthday of some other real person is chance, as
# often as a second real sample of the same population meets one (the owner accepted it in the same answer). Each twin person takes one birth date on all its rows where every real person
# holds one (`one_a_person`); a birth never lies after a date of its person the real table never puts before it
# (`before`); and a second spelling of the same birth (the real table writes the same day on every row) writes the
# same twin day (`same_as`). Off, a held birth column is skipped as before and its twin is the description's own.
#
# `BIRTH_AGE_TIED` (under `BIRTH_YEARS_KEPT`): where the real rows write an age beside the birth that agrees with it
# (`_age_tie`), each twin person's birth year is the one the twin's own age gives, so the two agree on the twin too.
HELD_DATES_ON_THE_CALENDAR = True
BIRTH_YEARS_KEPT = True
BIRTH_AGE_TIED = True
# `BIRTH_TIED` (under `BIRTH_YEARS_KEPT`): a birth tied to no age keeps how the other columns of its row place its year
# (`tie_births`: the chains' tie of lane STATS-B read on the year's normal score), the twin's years dealt again among its
# persons by the score their own rows give (`birth_scored_by`), so an age computed from a birth keeps its effects.
BIRTH_TIED = True
# `MONTH_ONLY_DATES_KEPT`: a date column some of whose cells are known to the month alone (`03/2019`, a registry's
# partial date) has those cells written as month-only dates in their own layout -- the year by the real distribution
# of their years, pooled into blocks the floor of people hold, the month by the column's month-only cells' shares of
# the twelve months -- where the description's twin wrote stand-ins no date reader reads (`text-4296`), so code that
# parses the column with mixed formats runs. Off, those cells stay the description's stand-ins.
MONTH_ONLY_DATES_KEPT = True
# The words of a column's name that say it holds births (`names_births`), read as `name_words` splits a name.
BIRTH_WORDS = frozenset(("dob", "birth", "births", "born", "birthdate", "birthdates", "birthday", "birthdays", "bday",
                         "yob", "birthyear", "dateofbirth", "natal"))
# The person shares, in thousandths, of real persons whose present cells name one day, for a birth column to be
# written one a twin person.
ONE_A_PERSON_SHARE = 990
# A held column of four-figure years (`YEAR_READING`): the years a cell of four figures alone may name. A held column
# of dates read under one of the product's date layouts (`LAYOUT_READING`, its member the layout's name: a two-figure
# year in the window the person chose, `layout {DD}/{MM}/{YY1900}`), read and written by `parsing`'s layout reader.
YEAR_READING = "year"
LAYOUT_READING = "layout"
FIRST_YEAR_READ = 1800
LAST_YEAR_READ = 2200
_ABSENT = -(1 << 62)
_NO_LIMIT = 1 << 96
_MASK = (1 << 64) - 1
_GOLDEN = 0x9E3779B97F4A7C15
_DIGITS = "0123456789"
_PI = 3.141592653589793


class DatesError(ValueError):
    """A refusal of the dates zone, in plain words naming columns and reasons, never a value."""


# -- words, read under the offline audit's exact type checks --------------------------------------


def _text(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells and names as text only.")
    return cell


def _bare(cell: object) -> str:
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return cell.strip()


def _figures(text: object) -> bool:
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    if not text:
        return False
    for character in text:
        if character not in _DIGITS:
            return False
    return True


def _starts(text: object, head: object) -> bool:
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    if not isinstance(head, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return text[: len(head)] == head


# -- the draws: SplitMix64, no random source imported ---------------------------------------------


def _mixed(value: int) -> int:
    z = (value + _GOLDEN) & _MASK
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    return z ^ (z >> 31)


def _stream(seed: int, name: object, purpose: object) -> "list[int]":
    """A stream's state: the seed, the column's name and the draw's purpose, mixed character by character."""
    state = _mixed(seed & _MASK)
    for character in _text(name):
        state = _mixed(state ^ ord(character))
    state = _mixed(state ^ 0x5F)
    for character in _text(purpose):
        state = _mixed(state ^ ord(character))
    return [state]


def _uniform(state: "list[int]") -> float:
    """The stream's next number in (0, 1)."""
    state[0] = (state[0] + _GOLDEN) & _MASK
    z = state[0]
    z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & _MASK
    z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & _MASK
    z = z ^ (z >> 31)
    return ((z >> 11) + 0.5) / 9007199254740992.0


def stream_of(seed: int, name: object, purpose: object) -> "list[int]":
    """A SplitMix64 stream of the seed, a column's name and a purpose, for another writer of the inside record (lane
    ZOO-Y's real range, `generation._inside_ranged`): the same draws as this zone's own, no random source imported."""
    return _stream(seed, name, purpose)


def uniform_of(state: "list[int]") -> float:
    """The next number in (0, 1) of a stream `stream_of` made."""
    return _uniform(state)


# -- the calendar ----------------------------------------------------------------------------------


def weekday(day: int) -> int:
    """Monday 0 to Sunday 6 of a day counted from 1 January 1970 (a Thursday)."""
    return (day + 3) % WEEK


def _days_in(year: int, month: int) -> int:
    if month == 2:
        leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
        return 29 if leap else 28
    return 30 if month in (4, 6, 9, 11) else 31


def _civil(day: int, cache: "dict[int, tuple[int, int, int]]") -> "tuple[int, int, int]":
    if day in cache:
        return cache[day]
    found = parsing.civil_from_days(day)
    cache[day] = found
    return found


# -- reading a column ---------------------------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Reading:
    """How a column writes its dates: `kind` is "text" (a member of the date vocabulary) or "count"."""

    kind: str
    member: str


def _iso_fast(cell: object) -> "tuple[int, int, int] | None":
    """A cell written YYYY-MM-DD, with HH:MM[:SS[.f]] after a space or a T and Z or an offset: its day, its time of day in
    ticks as written (-1 where it writes no clock) and the offset it writes, in seconds east of UTC (0 where none)."""
    text = _text(cell)
    if len(text) < 10 or text[4] != "-" or text[7] != "-":
        return None
    if not _figures(text[0:4] + text[5:7] + text[8:10]):
        return None
    year, month, date = int(text[0:4]), int(text[5:7]), int(text[8:10])
    if not parsing.valid_date(year, month, date):
        return None
    day = parsing.days_from_civil(year, month, date)
    rest = text[10:]
    if not rest:
        return day, -1, 0
    if rest[0] != " " and rest[0] != "T":
        return None
    clock = rest[1:]
    if len(clock) < 5 or clock[2] != ":" or not _figures(clock[0:2] + clock[3:5]):
        return None
    hour, minute, second, fraction = int(clock[0:2]), int(clock[3:5]), 0, 0
    tail = clock[5:]
    if len(tail) >= 3 and tail[0] == ":" and _figures(tail[1:3]):
        second = int(tail[1:3])
        tail = tail[3:]
        if len(tail) >= 2 and tail[0] == "." and _figures(tail[1:2]):
            index = 1
            while index < len(tail) and tail[index] in _DIGITS:
                index += 1
            fraction = _ticks_of(tail[1:index])
            tail = tail[index:]
    if tail and not _offset_text(tail):
        return None
    if hour > 23 or minute > 59 or second > 59:
        return None
    return day, (hour * 3600 + minute * 60 + second) * TICKS + fraction, _offset_seconds(tail) if tail else 0


def _ticks_of(figures: object) -> int:
    """The ticks the figures after a second's point name (`250` is a quarter of a second); past nine figures, none."""
    written = _text(figures)
    value = 0
    for index in range(9):
        value = value * 10 + (ord(written[index]) - ord("0") if index < len(written) else 0)
    return value


def _offset_seconds(offset: object) -> int:
    """An offset's seconds east of UTC: `Z` nought, `+02:00`, `+0200` and `+02` two hours, `-05:30` five and a half
    hours west; nought for any other text, and for an offset past the fourteen hours no zone reaches."""
    tail = _text(offset)
    if not _offset_text(tail) or tail == "Z" or tail == "z":
        return 0
    body = tail[1:]
    hours = int(body[0:2])
    minutes = int(body[3:5]) if len(body) == 5 else (int(body[2:4]) if len(body) == 4 else 0)
    if hours > 14 or minutes > 59:
        return 0
    seconds = hours * 3600 + minutes * 60
    return -seconds if tail[0] == "-" else seconds


def _fraction_ticks(text: object, offset: object) -> int:
    """The ticks of the fraction of a second a stamp writes after its seconds (`:SS.fff`, before its offset), else 0."""
    body = _text(text)
    if "." not in body:
        return 0
    written = _text(offset)
    if written and body[len(body) - len(written):] == written:
        body = body[: len(body) - len(written)]
    point = -1
    for index in range(len(body)):
        if body[index] == ".":
            point = index
    if point < 3 or body[point - 3] != ":" or not _figures(body[point - 2: point]):
        return 0
    if not _figures(body[point + 1:]):
        return 0
    return _ticks_of(body[point + 1:])


def _offset_text(text: object) -> bool:
    """Z, or a sign and HH, HHMM or HH:MM."""
    tail = _text(text)
    if tail == "Z" or tail == "z":
        return True
    if not tail or (tail[0] != "+" and tail[0] != "-"):
        return False
    body = tail[1:]
    if len(body) == 5 and body[2] == ":":
        return _figures(body[0:2] + body[3:5])
    return (len(body) == 2 or len(body) == 4) and _figures(body)


def _from_canonical(canonical: object) -> "tuple[int, int] | None":
    text = _text(canonical)
    if len(text) < 10 or text[4] != "-" or text[7] != "-" or not _figures(text[0:4] + text[5:7] + text[8:10]):
        return None
    day = parsing.days_from_civil(int(text[0:4]), int(text[5:7]), int(text[8:10]))
    if len(text) == 10:
        return day, -1
    if len(text) >= 19 and _figures(text[11:13] + text[14:16] + text[17:19]):
        return day, int(text[11:13]) * 3600 + int(text[14:16]) * 60 + int(text[17:19])
    return None


def is_layout_reading(reading: Reading) -> bool:
    """Whether a reading's member is one of the product's date layouts (`layout <text>`, `parsing.is_layout_name`),
    read and written by the layout reader and writer (lane FIXF1). Raises TypeError for a member that is not text."""
    return reading.kind != "count" and parsing.is_layout_name(reading.member)


def layout_names_a_day(member: str) -> bool:
    """Whether a layout format name reads a calendar day: it compiles (`parsing.layout_items`) and writes a day of the
    month or of the year (`{D}`, `{DD}`, `{_D}`, `{DDD}`), so each cell it reads is a day this zone can count (lane
    FIXF1). A layout of a month or a quarter alone names none. Raises TypeError for a member that is not text."""
    items = parsing.layout_items(member) if parsing.is_layout_name(member) else None
    if items is None:
        return False
    for kind, field in items:
        bare = field[: len(field) - 1] if field[len(field) - 1: len(field)] == "?" else field
        if kind == "f" and bare in ("D", "DD", "_D", "DDD"):
            return True
    return False


def _layout_wall(text: str, member: str) -> "tuple[int, int, int, tuple[str, ...], str, str] | None":
    """A layout cell read whole (`parsing.layout_reading`): its day as written, its time of day in ticks (-1 where the
    layout writes no clock), its offset in seconds east of UTC, what its flexible fields showed, the figures of its
    fraction as written and its offset in ISO's own spelling (`''`, `Z` or `+HH:MM`); None where it does not read so."""
    items = parsing.layout_items(member)
    if items is None:
        return None
    found = parsing.layout_reading(text, items)
    if found is None:
        return None
    canonical = _from_canonical(found[0])
    if canonical is None:
        return None
    day, second = canonical
    if second < 0:
        return day, -1, 0, found[2], found[3], ""
    tick = second * TICKS + (_ticks_of(found[3]) if found[3] else 0)
    return day, tick, _offset_seconds(found[1]), found[2], found[3], _text(found[1])


def _layout_key(text: str, member: str) -> "list[object] | None":
    """A layout cell's spelling key, in the form `spelling_of` keys a member's cell (lane FIXF1): the width word its
    flexible fields show ('' where none shows one, `parsing.layout_width_word`), the product's default month-name
    style, no mark and no clock form (the layout writes its own fields), the figures of its fraction and the offset it
    writes; None where the cell does not read under the layout."""
    laid = _layout_wall(text, member)
    if laid is None:
        return None
    word = parsing.layout_width_word(laid[3])
    return [word if word is not None else "", parsing.DEFAULT_NAME_STYLE, "", "", len(laid[4]), laid[5]]


def _wall_of(cell: object, reading: Reading) -> "tuple[int, int, int] | None":
    """A cell's day as written, its time of day in ticks as written (-1 where it writes no clock) and the offset it
    writes in seconds east of UTC (0 where none), or None."""
    text = _bare(cell)
    if not text:
        return None
    if reading.kind == "count":
        counted = _counted_moment(text, reading.member)
        return None if counted is None else (counted[0], counted[1], 0)
    if is_layout_reading(reading):
        laid = _layout_wall(text, reading.member)
        return None if laid is None else (laid[0], laid[1], laid[2])
    if reading.member in _ISO_MEMBERS:
        fast = _iso_fast(text)
        if fast is not None:
            if reading.member == "iso-date" and fast[1] >= 0:
                return None
            if reading.member == "iso-datetime" and fast[1] < 0:
                return None
            return fast
    found = parsing.parse_datetime(text, reading.member)
    if found is None:
        return None
    canonical = _from_canonical(found[0])
    if canonical is None:
        return None
    if canonical[1] < 0:
        return canonical[0], -1, 0
    return canonical[0], canonical[1] * TICKS + _fraction_ticks(text, found[1]), _offset_seconds(found[1])


def _moment(cell: object, reading: Reading) -> "tuple[int, int] | None":
    """A cell's instant: its day (from 1 January 1970) and time of day in ticks, its offset taken off (-1: no clock)."""
    wall = _wall_of(cell, reading)
    if wall is None:
        return None
    day, tick, offset = wall
    if tick < 0 or offset == 0:
        return day, tick
    instant = day * DAY_TICKS + tick - offset * TICKS
    return instant // DAY_TICKS, instant % DAY_TICKS


def moment_of(cell: object, reading: Reading) -> "tuple[int, int] | None":
    """A cell's instant: its day (from 1 January 1970) and second of the day (-1 where it writes no clock), or None.

    A stamp written with an offset is read as the instant it names (`09:00+02:00` is `07:00` of the same day); the
    fraction of a second is cut off here (the zone itself carries it, `_moment`).
    """
    found = _moment(cell, reading)
    if found is None:
        return None
    return found[0], (found[1] // TICKS if found[1] >= 0 else -1)


def _counted_moment(text: str, member: str) -> "tuple[int, int] | None":
    """A counted cell's day and time of day in ticks (-1 where its member counts whole days), settled to the nanosecond."""
    written = date_counts.counted(member, text)
    if written is None:
        return None
    numerator, denominator = date_counts.exact_value(written)
    moment = date_counts.moment_of(member, numerator, denominator, date_counts.NANOSECOND)
    if moment is None:
        return None
    day = moment // DAY_TICKS
    found = date_counts.TABLE[member]
    clock = found.unit < date_counts.DAY or (bool(written.fraction) and not found.contacts)
    return day, (moment - day * DAY_TICKS) if clock else -1


def _spread_sample(cells: "list[str]", most: int) -> "list[str]":
    """Up to `most` present cells, spread over the column."""
    present = [cell for cell in cells if _bare(cell)]
    if len(present) <= most:
        return present
    step = len(present) / most
    return [present[int(k * step)] for k in range(most)]


def rows_in_time(cells: "list[str]", declared: str, owners: "list[int]") -> "list[int] | None":
    """The rows, person by person, each person's by the instant its date cell names (cells naming the same or none in
    row order, those naming none last), or None where no reading is found (lane FEW, plan P4-D703).

    ``declared`` is the column's reading as the description establishes it
    (`cli._inside_date_readings`), or empty. A fixed function of its
    arguments; raises `DatesError` for a reading of no known name.
    """
    reading = reading_of([_text(cell) for cell in cells], declared)
    if reading is None:
        return None
    moments: "dict[str, tuple[int, int] | None]" = {}
    keyed: "list[tuple[int, int, int, int, int]]" = []
    for row in range(len(cells)):
        cell = cells[row]
        if cell not in moments:
            moments[cell] = _moment(cell, reading)
        found = moments[cell]
        keyed += [(owners[row], 0, found[0], found[1], row) if found is not None else (owners[row], 1, 0, 0, row)]
    return [key[4] for key in sorted(keyed)]


def reading_of(cells: "list[str]", declared: str = "") -> "Reading | None":
    """The column's reading: the declared one (a member, a layout naming a day where `LAYOUTS_READ`, or a counting
    system), else the first member reading 95 per cent (a layout is only ever declared: the description names it)."""
    if declared:
        if declared in date_counts.MEMBERS:
            return Reading("count", declared)
        if declared in TEXT_MEMBERS:
            return Reading("text", declared)
        if LAYOUTS_READ and layout_names_a_day(declared):
            return Reading("text", declared)
        raise DatesError("A date column's declared reading names no member of synthtwin's date vocabulary.")
    sample = _spread_sample(cells, SAMPLE)
    if not sample:
        return None
    for member in TEXT_MEMBERS:
        reading = Reading("text", member)
        missed = 0
        room = len(sample) - (len(sample) * READ_PERCENT + 99) // 100
        for cell in sample:
            if moment_of(cell, reading) is None:
                missed += 1
                if missed > room:
                    break
        if missed <= room:
            return reading
    return None


# -- spellings ------------------------------------------------------------------------------------------


def _clock_parts(text: object, offset: object) -> "tuple[str, str, int, str] | None":
    """The text after a date's half: its mark, its clock form, the figures of its fraction and its offset."""
    rest = _text(text)
    written_offset = _text(offset)
    mark = ""
    while rest and (rest[0] == " " or rest[0] == "T" or rest[0] == "t") and len(mark) < 2:
        mark = mark + rest[0]
        rest = rest[1:]
    if written_offset and rest[len(rest) - len(written_offset):] == written_offset:
        rest = rest[: len(rest) - len(written_offset)]
    figures = 0
    point = -1
    for index in range(len(rest)):
        if rest[index] == ".":
            point = index
    if point >= 0 and _figures(rest[point + 1:]):
        figures = len(rest) - point - 1
        rest = rest[:point]
    form = parsing.clock_form(rest)
    if form is None:
        return None
    return mark, form, figures, written_offset


def _offset_of(cell: object, member: str) -> str:
    text = _text(cell)
    found = parsing.parse_datetime(text, member)
    if found is None:
        return ""
    return _text(found[1])


def spelling_of(cell: object, reading: Reading) -> "list[object] | None":
    """How a text cell is written: [width, month name style, mark, clock form, fraction figures, offset]."""
    return _spelling_shown(cell, reading)[0]


def _hour_shown(rest: str, offset: str) -> str:
    """The hour width the clock after a date's half shows: `h`, `hh`, or "" where its hour, ten or past, shows none."""
    body = _text(rest)
    while body and (body[0] == " " or body[0] == "T" or body[0] == "t"):
        body = body[1:]
    if offset and body[len(body) - len(offset):] == offset:
        body = body[: len(body) - len(offset)]
    for index in range(len(body)):
        if body[index] == "." and _figures(body[index + 1:]):
            body = body[:index]
            break
    parts = parsing.clock_parts(body)
    return parsing.clock_shown_width(parts) if parts is not None else ""


# A spelling's clock form opens with its hour width (`parsing.CLOCK_HOUR_WIDTHS`), and a month name style is
# `case-length-rest`, its length `full`, `abbreviated` or `either` (`parsing.NAME_LENGTH_EITHER`).
_HOUR_WIDTHS = ("hh", "h")
_NAME_LENGTHS = ("full", "abbreviated")


def _style_pieces(style: str) -> "list[str]":
    """A month name style's case, length and the rest (`case-length-rest`), split at its first two hyphens by hand."""
    pieces: "list[str]" = []
    start = 0
    for index in range(len(style)):
        if style[index] == "-" and len(pieces) < 2:
            pieces += [style[start:index]]
            start = index + 1
    return pieces + [style[start:]]


def _with_hour_width(form: str, width: str) -> str:
    """A clock form's hour width set to `width` (a form of figures, which has one width, as it is)."""
    if parsing.CLOCK_FIGURES in form:
        return form
    for written in _HOUR_WIDTHS:
        if form[: len(written)] == written and form[len(written): len(written) + 1] == "-":
            return width + form[len(written):]
    return form


def _resolved_keys(pairs: "list[tuple[list[object] | None, str]]") -> "list[list[object] | None]":
    """Each spelling with what its own cell does not show taken from the column's other cells (lane ZOO-X).

    A CELL SHOWS NO HOUR WIDTH WHERE ITS HOUR IS TEN OR PAST (`11:17 AM`,
    `14:22`: `h` and `hh` write it alike), and no length of a month's name
    where the month is May; `spelling_of` keys such a cell at `hh` and at
    the `either` length, and the twin then wrote every moment dealt that
    key at two figures of hour (`04:02 PM` in a column that writes `4:02
    PM`, on 13,847 of 20,000 cells) and every month at its abbreviation
    (`Jun 1, 2022` in a column that writes `June`). Each such key takes the
    width, or the length, the column's cells that show one show most (two
    figures of hour, and the full name, on a tie); a column none of whose
    cells shows one keeps its keys as they are. ``pairs`` is each cell's key
    (`spelling_of`) and the hour width its clock shows (`_hour_shown`; "-"
    where it writes no clock). Raises nothing. No I/O.
    """
    widths = {width: 0 for width in _HOUR_WIDTHS}
    lengths: "dict[str, dict[str, int]]" = {}
    # Each style split once, and each (key, width shown) resolved once: a column of millions of cells holds a few
    # spellings, and the cells that share one share its resolved key (one list, not one a cell).
    styles: "dict[str, list[str]]" = {}
    for key, shown in pairs:
        if key is None:
            continue
        if shown in widths and _word(key[3]):
            widths[shown] += 1
        style = _word(key[1])
        if style not in styles:
            styles[style] = _style_pieces(style)
        pieces = styles[style]
        if len(pieces) == 3 and pieces[1] in _NAME_LENGTHS:
            family = f"{pieces[0]}-{pieces[2]}"
            if family not in lengths:
                lengths[family] = {length: 0 for length in _NAME_LENGTHS}
            lengths[family][pieces[1]] += 1
    width = "h" if widths["h"] > widths["hh"] else "hh"
    made: "dict[tuple[object, ...], list[object]]" = {}
    out: "list[list[object] | None]" = []
    for key, shown in pairs:
        if key is None:
            out += [None]
            continue
        held = (*key, shown)
        if held in made:
            out += [made[held]]
            continue
        resolved = list(key)
        if shown == "" and _word(key[3]) and widths["h"] + widths["hh"]:
            resolved[3] = _with_hour_width(_word(key[3]), width)
        pieces = styles[_word(key[1])]
        if len(pieces) == 3 and pieces[1] == parsing.NAME_LENGTH_EITHER:
            family = f"{pieces[0]}-{pieces[2]}"
            counted = lengths[family] if family in lengths else None
            if counted is not None and counted["full"] + counted["abbreviated"]:
                length = "abbreviated" if counted["abbreviated"] > counted["full"] else "full"
                resolved[1] = f"{pieces[0]}-{length}-{pieces[2]}"
        made[held] = resolved
        out += [resolved]
    return out


def _spelling_shown(cell: object, reading: Reading) -> "tuple[list[object] | None, str]":
    """`spelling_of`'s key and the hour width its clock shows (`_hour_shown`; "-" where the cell writes no clock, and
    for a layout cell, whose layout fixes its hour's width: `_layout_key`)."""
    text = _bare(cell)
    if is_layout_reading(reading):
        return _layout_key(text, reading.member), "-"
    found = _wall_of(text, reading)
    if found is None:
        return None, "-"
    # The day and clock AS WRITTEN (an offset's instant may fall on another day): the spelling is read off them.
    day, second, _offset = found
    year, month, date = parsing.civil_from_days(day)
    width = parsing.date_field_style(text, reading.member)
    style = parsing.month_name_style(text, reading.member)
    width_text = width if width is not None else parsing.DEFAULT_FIELD_WIDTH
    style_text = style if style is not None else parsing.DEFAULT_NAME_STYLE
    half = parsing.written_date(year, month, date, reading.member, width_text, style_text)
    if not _starts(text, half):
        return None, "-"
    rest = text[len(half):]
    # A width no field of this cell shows (every field of two figures) is kept as '' and written, in the twin, as
    # the width the column's other cells show (`_widths`).
    shown = width if width is not None else ""
    if second < 0:
        return ([shown, style_text, "", "", 0, ""] if not rest else None), "-"
    written_offset = _offset_of(text, reading.member)
    parts = _clock_parts(rest, written_offset)
    if parts is None:
        return None, "-"
    mark, form, figures, offset = parts
    return [shown, style_text, mark, form, figures, offset], _hour_shown(rest, written_offset)


def _count_spelling(sample: "list[str]", member: str) -> "dict[str, object]":
    """A counted column's form: the places, trimming, significance and mark its counts are written with."""
    written: "list[date_counts.Written]" = []
    contacts: "dict[str, int]" = {}
    for cell in sample:
        found = date_counts.counted(member, _bare(cell))
        if found is not None:
            written += [found]
            if date_counts.TABLE[member].contacts:
                word = date_counts.contact_word(found)
                contacts[word] = (contacts[word] if word in contacts else 0) + 1
    form = date_counts.form_of(written, date_counts.POINT, contacts if date_counts.TABLE[member].contacts else None)
    entry: "dict[str, object]" = {"places": form.places, "trimmed": form.trimmed, "significant": form.significant,
                                  "exponent": form.exponent, "mark": form.mark}
    if date_counts.TABLE[member].contacts:
        entry["contacts"] = _shares_of(_capped(contacts, CONTACT_CAP))
    return entry


def _capped(counts: "dict[str, int]", most: int) -> "dict[str, int]":
    ranked = sorted((-counts[key], key) for key in counts)
    kept: "dict[str, int]" = {}
    for negative, key in ranked[:most]:
        kept[key] = -negative
    return kept


# -- shares -----------------------------------------------------------------------------------------------


def _per_million(counts: "list[int]") -> "list[int]":
    """Counts as shares per million that sum to exactly `PER` (largest remainders), all nought where the counts are."""
    total = sum(counts)
    if total <= 0:
        return [0 for _ in counts]
    floors = [count * PER // total for count in counts]
    left = PER - sum(floors)
    ranked = sorted((-(count * PER - floors[k] * total), k) for k, count in enumerate(counts))
    for _remainder, k in ranked[:left]:
        floors[k] += 1
    return floors


def _shares_of(counts: "dict[str, int]") -> "list[list[object]]":
    keys = sorted(counts)
    shares = _per_million([counts[key] for key in keys])
    return [[key, share] for key, share in zip(keys, shares)]


def _per_million_of(weights: "list[float]") -> "list[int]":
    """Weights as shares per million that sum to exactly `PER` (largest remainders), all nought where they are."""
    total = math.fsum(weights)
    if total <= 0.0:
        return [0 for _ in weights]
    exact = [weight * PER / total for weight in weights]
    floors = [int(value) for value in exact]
    left = PER - sum(floors)
    ranked = sorted((floors[k] - exact[k], k) for k in range(len(exact)))
    for _remainder, k in ranked[:left]:
        floors[k] += 1
    return floors


# -- smoothing a census toward its pooled shape -----------------------------------------------------
#
# A census of fine cells (a month's seven weekdays, an hour's sixty minutes) read from a table of a few thousand
# persons holds, besides the table's real shape, the weekdays and the minutes ITS persons happened to come at. A
# twin drawn from it lands on the real persons' own days and minutes more often than a fresh sample of the same
# people would (lane IN-1's nearest-record and rare-date checks read exactly that). So each group of cells (a
# month, an hour) is read as its own shares spread about a pooled shape (the whole calendar's weekdays, the
# whole clock's minutes) with a Dirichlet concentration, estimated by the method of moments from how far the
# groups really depart from the pooled shape; each group's shares are its counts pulled toward that shape by the
# concentration. A real departure (no scheduled case before the 07:30 first slot, a clinic held on Mondays only)
# is kept almost whole; a departure no larger than chance makes is pulled into the pooled shape.


def _concentration(groups: "list[list[int]]", priors: "list[list[float]]") -> float:
    """How far groups of counts spread about their pooled shares beyond chance, as a Dirichlet concentration.

    A group of `n` counts drawn with shares that themselves spread about the prior shares with concentration
    `alpha` gives Pearson's statistic an expectation of (cells - 1)(n + alpha) / (1 + alpha); summed over the
    groups and solved for `alpha`. Returns -1.0 where the groups spread no more than draws of the prior shares
    themselves would (no departure beyond chance: the prior alone is the estimate), 0.0 where they spread as far
    as can be (each group keeps its own counts).
    """
    statistic = 0.0
    freedom = 0.0
    weighted = 0.0
    for counts, prior in zip(groups, priors):
        total = sum(counts)
        if total <= 0:
            continue
        cells = 0
        for count, share in zip(counts, prior):
            if share <= 0.0:
                continue
            cells += 1
            expected = total * share
            statistic += (count - expected) * (count - expected) / expected
        if cells > 1:
            freedom += cells - 1
            weighted += (cells - 1) * total
    if freedom <= 0.0 or statistic <= freedom:
        return -1.0
    if statistic >= weighted:
        return 0.0
    return (weighted - statistic) / (statistic - freedom)


def _pulled(counts: "list[int]", prior: "list[float]", alpha: float, weight: "float | None" = None) -> "list[float]":
    """A group's shares: its counts pulled toward the prior shares by the concentration (-1.0: the prior itself).

    `weight`, where given, is the size the pull is read at (a group's persons where its counts are rows), so a
    group of many rows of few persons is pulled as its persons warrant; its own shares are then its counts'.
    """
    total = sum(counts)
    if total <= 0:
        return [share for share in prior]
    size = float(total) if weight is None else weight
    if alpha < 0.0:
        return [share for share in prior]
    own = size / (size + alpha) if size + alpha > 0.0 else 1.0
    return [own * count / total + (1.0 - own) * share for count, share in zip(counts, prior)]


def _concentration_pooled(sets: "list[list[list[int]]]", priors: "list[list[float]]") -> float:
    """`_concentration` where each set's groups spread about their own pooled shares (`priors`, one a set).

    The pooled shares are fitted to the groups they pool, so Pearson's statistic about them expects
    (cells - 1)((groups - 1) + (n - q - groups + 1) / (1 + alpha)) for a set of `n` counts, `q` the sum of its
    groups' squared sizes over `n`, in place of `_concentration`'s known prior's (cells - 1)(groups + (n - groups) /
    (1 + alpha)): a set whose one group holds most counts (the weekdays beside the weekend) spreads about its pooled
    shares only as far as its smaller groups depart, and read as `_concentration` reads it came out a concentration
    as many times too high as n is to n - q (fifteen times for a weekend of 3.5 per cent of the stamps). Returns -1.0
    and 0.0 as `_concentration` does.
    """
    statistic = 0.0
    null = 0.0
    weighted = 0.0
    for groups, prior in zip(sets, priors):
        cells = sum(1 for share in prior if share > 0.0)
        sizes = [sum(counts) for counts in groups if sum(counts) > 0]
        if cells < 2 or len(sizes) < 2:
            continue
        whole = sum(sizes)
        for counts in groups:
            total = sum(counts)
            for count, share in zip(counts, prior):
                if total > 0 and share > 0.0:
                    statistic += (count - total * share) * (count - total * share) / (total * share)
        null += (cells - 1) * (len(sizes) - 1)
        weighted += (cells - 1) * (whole - sum(size * size for size in sizes) / whole)
    if null <= 0.0 or statistic <= null:
        return -1.0
    if statistic >= weighted:
        return 0.0
    return (weighted - statistic) / (statistic - null)


def _kinds_pulled(kinds: "list[list[int]]", every: "list[float]") -> "list[list[float]]":
    """The two kinds of day's hour shares (weekdays, the weekend), each pulled toward the kinds' centre.

    The pooled hours are almost the weekdays' own (five days of seven, and more where the weekend is quiet), and
    `_concentration` reads them as a known prior, so the weekdays seemed not to depart and the weekend's departure
    was shared out over both: the concentration came out about fifteen times the weekend's own and its hours were
    drawn most of the way to the weekdays' (the battery's cases at 100,000 rows: the weekend's 07:30 first slot kept
    at 0.114 of its stamps against a real 0.057; at 20,000 rows 0.148 against 0.066). Read about the pooled shares as
    fitted (`_concentration_pooled`), each kind is pulled toward the kinds' centre, their shares weighed by their
    precision, size / (size + alpha). No departure beyond chance: both kinds take the pooled shares, as before.
    """
    if not KINDS_CENTRED:
        alpha = _concentration(kinds, [every, every])
        return [_pulled(counts, every, alpha) for counts in kinds]
    alpha = _concentration_pooled([kinds], [every])
    sizes = [sum(counts) for counts in kinds]
    if alpha < 0.0 or min(sizes) <= 0:
        return [_pulled(counts, every, -1.0) for counts in kinds]
    weights = [size / (size + alpha) for size in sizes]
    centre = [sum(weight * counts[cell] / size for weight, counts, size in zip(weights, kinds, sizes)) / sum(weights)
              for cell in range(len(every))]
    return [_pulled(counts, centre, alpha) for counts in kinds]


def _pooled(groups: "list[list[int]]", cells: int) -> "list[float]":
    """The shares of all groups' counts together (nought everywhere where there is none)."""
    sums = [0] * cells
    for counts in groups:
        for k in range(cells):
            sums[k] += counts[k]
    total = sum(sums)
    return [count / total if total else 0.0 for count in sums]


def _calendar(days: "list[int]", cache: "dict[int, tuple[int, int, int]]",
              units: "list[int] | None" = None) -> "dict[str, object]":
    """The calendar of a list of days: each year's 84 shares of month by weekday, per million over all of them.

    Each month keeps its own share of the days (a trend, a season, a step). Its weekdays are its own shares
    pulled toward the whole calendar's weekday shares as far as the months' real departures from them allow
    (`_concentration`, read on the days a person holds, one person's rows of one day counted once: `units` names
    each day's person, every day its own where none is given): a month of few persons writes the calendar's
    weekdays, never the weekdays its few real persons came on.
    """
    by_year: "dict[int, list[int]]" = {}
    held: "dict[int, list[int]]" = {}
    met: "dict[tuple[int, int], int]" = {}
    for k in range(len(days)):
        day = days[k]
        year, month, _date = _civil(day, cache)
        if year not in by_year:
            by_year[year] = [0] * 84
            held[year] = [0] * 84
        cell = (month - 1) * WEEK + weekday(day)
        by_year[year][cell] += 1
        unit = (units[k], day) if units is not None else (k, day)
        if unit not in met:
            met[unit] = 1
            held[year][cell] += 1
    met = {}
    years = sorted(by_year)
    if len(years) > YEAR_CAP:
        middle = years[len(years) // 2]
        kept = [year for year in years if abs(year - middle) <= YEAR_CAP // 2][:YEAR_CAP]
        years = kept
    months_rows: "list[list[int]]" = []
    months_held: "list[list[int]]" = []
    for year in years:
        for month in range(12):
            months_rows += [by_year[year][month * WEEK: (month + 1) * WEEK]]
            months_held += [held[year][month * WEEK: (month + 1) * WEEK]]
    week_rows = _pooled(months_rows, WEEK)
    week_held = _pooled(months_held, WEEK)
    alpha = _concentration(months_held, [week_held for _ in months_held])
    flat: "list[float]" = []
    for k in range(len(months_rows)):
        size = sum(months_rows[k])
        pulled = _pulled(months_rows[k], week_rows, alpha, float(sum(months_held[k])))
        flat += [size * share for share in pulled]
    shares = _per_million_of(flat)
    return {"years": years, "cells": [shares[84 * k: 84 * (k + 1)] for k in range(len(years))]}


def _clock(days: "list[int]", ticks: "list[int]") -> "dict[str, object]":
    """Hour by weekday, minute by hour and the second, as shares, and the share of minutes on five-minute marks.

    Each weekday's hours are pulled toward the hours of its kind of day (a weekday or the weekend), and those
    toward the kinds' centre (`_kinds_pulled`); each hour's minutes toward the minutes of every hour (`_concentration`): a minute a
    real hour keeps apart (the 07:30 first slot) stays its own, a minute only the table's few persons happened
    to come at is drawn as the clock's minutes are. Every weekday and hour keeps its own share of the stamps.
    """
    hours = [[0] * 24 for _ in range(WEEK)]
    minutes = [[0] * 60 for _ in range(24)]
    at_second = [0] * 60
    marks = 0
    for day, tick in zip(days, ticks):
        if tick < 0:
            continue
        second = tick // TICKS
        hour = second // 3600
        minute = (second // 60) % 60
        hours[weekday(day)][hour] += 1
        minutes[hour][minute] += 1
        at_second[second % 60] += 1
        marks += 1 if minute % 5 == 0 else 0
    clocked = sum(at_second)
    kinds = [_sum_rows(hours[0:5]), _sum_rows(hours[5:7])]
    every = _pooled(kinds, 24)
    kind_shares = _kinds_pulled(kinds, every)
    priors = [kind_shares[0 if day < 5 else 1] for day in range(WEEK)]
    if KINDS_CENTRED:
        day_alpha = _concentration_pooled([hours[0:5], hours[5:7]], kind_shares)
    else:
        day_alpha = _concentration(hours, priors)
    hour_weights: "list[float]" = []
    for day in range(WEEK):
        size = sum(hours[day])
        hour_weights += [size * share for share in _pulled(hours[day], priors[day], day_alpha)]
    within = _pooled(minutes, 60)
    minute_alpha = _concentration(minutes, [within for _ in minutes])
    minute_weights: "list[float]" = []
    for hour in range(24):
        size = sum(minutes[hour])
        minute_weights += [size * share for share in _pulled(minutes[hour], within, minute_alpha)]
    hour_shares = _per_million_of(hour_weights)
    minute_shares = _per_million_of(minute_weights)
    return {"hour": [hour_shares[24 * k: 24 * (k + 1)] for k in range(WEEK)],
            "minute": [minute_shares[60 * k: 60 * (k + 1)] for k in range(24)],
            "second": _per_million(at_second), "marks": (marks * PER // clocked) if clocked else 0,
            "clocked": clocked}


def _sum_rows(rows: "list[list[int]]") -> "list[int]":
    """The cell-by-cell sums of rows of counts of one length."""
    sums = [0] * (len(rows[0]) if rows else 0)
    for row in rows:
        for k in range(len(sums)):
            sums[k] += row[k]
    return sums


# -- quantile functions -------------------------------------------------------------------------------


def _grid(values: "list[int]", points: int) -> "list[int]":
    """The quantile function on `points` points, each an observed value (the lower order statistic).

    THE TWO ENDS (lane STATS-G, `GRID_ENDS_INSIDE`): the writer draws a grid's nearest point, so each end stands for the
    half cell beside it, a quarter of a cell's share of the values on average -- but it held the sample's least and
    greatest value, far past that half cell's own middle on a long tail. A gap of minutes drawn so carried its column's
    longest gap in one draw of 400 where the real rows hold it once: the charting table's hand-typed rows were entered
    11.55 to 11.67 minutes after charting on average against a real 11.44 (two to four of its errors at 100,000
    rows). Each end is now the order statistic a quarter of a cell inside (the same as before where a quarter of a
    cell holds no whole value, under 4 (points - 1) values).
    """
    ordered = sorted(values)
    last = len(ordered) - 1
    out = [ordered[(k * last) // (points - 1)] for k in range(points)]
    if GRID_ENDS_INSIDE:
        inside = last // (4 * (points - 1))
        out[0], out[points - 1] = ordered[inside], ordered[last - inside]
    return out


def _below(ordered: "list[int]", value: int) -> int:
    """How many of the ordered values are at most `value` (a binary search; no library is needed)."""
    low, high = 0, len(ordered)
    while low < high:
        middle = (low + high) // 2
        if ordered[middle] <= value:
            low = middle + 1
        else:
            high = middle
    return low


def _moved_by(values: "list[int]", levels: "list[str]") -> float:
    """The weighted Kolmogorov distance between each level's values and all of them (levels under the least rows aside)."""
    ordered = sorted(values)
    if len(ordered) < 2 * PARENT_LEAST_ROWS:
        return 0.0
    probes = _grid(ordered, 101)
    by_level: "dict[str, list[int]]" = {}
    for value, level in zip(values, levels):
        if level not in by_level:
            by_level[level] = []
        by_level[level] += [value]
    if len(by_level) < 2:
        return 0.0
    moved = 0.0
    noise = 0.0
    for level in by_level:
        mine = sorted(by_level[level])
        if len(mine) < PARENT_LEAST_ROWS:
            continue
        distance = 0.0
        for probe in probes:
            distance = max(distance, abs(_below(mine, probe) / len(mine) - _below(ordered, probe) / len(ordered)))
        weight = len(mine) / len(ordered)
        moved += distance * weight
        # The Kolmogorov distance a level of this many rows shows by chance alone (its mean, 0.87 over the root).
        noise += weight * 0.87 * math.sqrt(max(0.0, 1.0 - weight) / len(mine))
    return moved - 2.0 * noise


def _parent_of(values: "list[int]", rows: "list[int]", labels: "dict[str, CensusWords | list[str]]") -> str:
    """The label column (two to ten levels) that moves the values most, '' where none moves them by `PARENT_MOVE`."""
    best, chosen = PARENT_MOVE, ""
    for name in sorted(labels):
        moved = _moved_by(values, _label_words(labels, name, rows))
        if moved > best:
            best, chosen = moved, name
    return chosen


def _clock_key(tick: int) -> int:
    """The hour and whether the minute stands on a five-minute mark, as one number of 48."""
    second = tick // TICKS
    return (second // 3600) * 2 + (1 if (second // 60) % 5 == 0 else 0)


def _moved_cells(keys: "list[int]", levels: "list[str]", cells: int) -> float:
    """The weighted distance in total variation between each level's census of keys and all of them."""
    whole = [0] * cells
    by_level: "dict[str, list[int]]" = {}
    for key, level in zip(keys, levels):
        whole[key] += 1
        if level not in by_level:
            by_level[level] = [0] * cells
        by_level[level][key] += 1
    total = len(keys)
    if total < 2 * PARENT_LEAST_ROWS or len(by_level) < 2:
        return 0.0
    moved = 0.0
    noise = 0.0
    for level in by_level:
        mine = by_level[level]
        rows = sum(mine)
        if rows < PARENT_LEAST_ROWS:
            continue
        distance = 0.0
        chance = 0.0
        for k in range(cells):
            distance += abs(mine[k] / rows - whole[k] / total)
            share = whole[k] / total
            # The mean absolute departure of a share drawn by chance alone: the root of 2 p (1 - p) over pi n.
            chance += math.sqrt(2.0 * share * (1.0 - share) / (_PI * rows))
        moved += 0.5 * distance * rows / total
        noise += 0.5 * chance * rows / total
    return moved - 2.0 * noise


def _clock_parent(keys: "list[int]", rows: "list[int]", labels: "dict[str, CensusWords | list[str]]") -> str:
    best, chosen = PARENT_MOVE, ""
    for name in sorted(labels):
        moved = _moved_cells(keys, _label_words(labels, name, rows), 48)
        if moved > best:
            best, chosen = moved, name
    return chosen


def _iqr(values: "list[int]") -> int:
    ordered = sorted(values)
    if not ordered:
        return 0
    last = len(ordered) - 1
    return ordered[(3 * last) // 4] - ordered[last // 4]


def _instant(day: int, tick: int) -> int:
    """A moment as one number of ticks from 1 January 1970 (a date with no clock at its midnight)."""
    return day * DAY_TICKS + (tick if tick >= 0 else 0)


def first_band_of(dates: int) -> int:
    """The band of a person's number of dates the timeline keeps the persons' first dates by (one date is a band)."""
    found = FIRST_BANDS[0]
    for band in FIRST_BANDS:
        if dates >= band:
            found = band
    return found


def time_block(day: int, tick: int) -> str:
    """Weekday or weekend, and the four-hour block of the day: the twelve blocks a minute-scale gap is kept by."""
    return f"{'e' if weekday(day) >= 5 else 'd'}{(tick if tick >= 0 else 0) // (4 * 3600 * TICKS)}"


def band_of(dates: int) -> int:
    """The band of a person's number of dates the timeline keeps its gaps by (a person of many dates has short gaps)."""
    found = BANDS[0]
    for band in BANDS:
        if dates >= band:
            found = band
    return found


def _presence(both: int, reference_only: int, own_only: int, neither: int) -> "list[int]":
    return _per_million([both, reference_only, own_only, neither])


def _levels_grid(values: "list[int]", levels: "list[str]", points: int) -> "dict[str, list[int]]":
    by_level: "dict[str, list[int]]" = {}
    for value, level in zip(values, levels):
        if level not in by_level:
            by_level[level] = []
        by_level[level] += [value]
    out: "dict[str, list[int]]" = {}
    for level in sorted(by_level):
        if _kept(len(by_level[level]), len(values), PARENT_LEAST_ROWS):
            out[level] = _grid(by_level[level], points)
    return out


def _wide(grid: "list[int]", part: int) -> bool:
    """Whether a part of a gap grid's positions (one of `LANDING_BINS`) spans a week or more of gaps."""
    step = (len(grid) - 1) // LANDING_BINS
    return grid[(part + 1) * step] - grid[part * step] >= WEEK


def _landings(sets: "list[tuple[list[int], list[int], list[int]]]", past_weeks: bool = False) -> "list[list[list[int]]]":
    """For each (gaps in days, the weekday of each gap's earlier date, the gaps' grid): where its gaps land.

    The gaps are ranked as the grid ranks them (equal gaps in the table's order, so no weekday is favoured where equal
    gaps straddle two parts), and each of the grid's `LANDING_BINS` parts of positions that spans a week or more of
    gaps (`_wide`) counts the weekday its gaps land on (the earlier date's weekday plus the gap, modulo seven), or,
    with `past_weeks` (a grid of every weekday of the date before), each gap's days past whole weeks. Every
    such part's counts, of every set, are pulled toward their pooled shares as far as the parts' real departures from
    them allow (`_concentration`), as every census of the zone is: a weekly schedule (every gap whole weeks) or a
    weekday rule (no one back on a Sunday) is kept, a part's departure no larger than chance is drawn as the pooled
    shares. Returns per million shares a part, all nought for a part narrower than a week or a grid it cannot read.
    """
    groups: "list[list[int]]" = []
    where: "list[tuple[int, int]]" = []
    out = [[[0] * WEEK for _part in range(LANDING_BINS)] for _set in sets]
    for index, (values, befores, grid) in enumerate(sets):
        last = len(values) - 1
        if last < 1 or len(grid) < 2 or (len(grid) - 1) % LANDING_BINS:
            continue
        wide = [_wide(grid, part) for part in range(LANDING_BINS)]
        if not any(wide):
            continue
        ordered = sorted(values)
        rank: "dict[int, int]" = {}
        counts = [[0] * WEEK for _part in range(LANDING_BINS)]
        for value, before in zip(values, befores):
            if value not in rank:
                rank[value] = _below(ordered, value - 1)
            place = rank[value]
            rank[value] = place + 1
            part = min(LANDING_BINS - 1, (place * LANDING_BINS) // last)
            if wide[part]:
                counts[part][(value if past_weeks else before + value) % WEEK] += 1
        del ordered, rank
        for part in range(LANDING_BINS):
            if wide[part] and sum(counts[part]) > 0:
                groups += [counts[part]]
                where += [(index, part)]
    if not groups:
        return out
    prior = _pooled(groups, WEEK)
    alpha = _concentration(groups, [prior for _group in groups])
    for counts_of, (index, part) in zip(groups, where):
        out[index][part] = _per_million_of(_pulled(counts_of, prior, alpha))
    return out


def _spread_about_pooled(groups: "list[list[int]]") -> float:
    """Pearson's statistic of groups of counts about their pooled shares (0.0 where they hold none)."""
    pooled = _pooled(groups, WEEK)
    statistic = 0.0
    for counts in groups:
        total = sum(counts)
        for count, share in zip(counts, pooled):
            if share > 0.0:
                expected = total * share
                statistic += (count - expected) * (count - expected) / expected
    return statistic


def _past_weeks_fit(values: "list[int]", befores: "list[int]") -> bool:
    """Whether a grid of every weekday of the date before keeps its gaps' days past whole weeks (True) or the weekday
    they land on (False), as the real gaps show (lane STATS-A).

    The grid is read where the date before falls on a weekday with no cell of its own, so it must say what such a
    date's next date does. A weekly schedule moves its next date with the date before (every gap whole weeks: the
    days past whole weeks the same whatever the weekday before), and a clinic open on weekdays does not (the next date
    lands on a weekday whatever the weekday before: measured on the reliability battery's cases table, the days past
    whole weeks pooled over weekday dates put 25 of 65 such gaps on a weekend where the real table put 3). So the gaps
    are counted by the weekday before, once by the weekday they land on and once by their days past whole weeks, and
    the reading whose groups spread less about their pooled shares (`_spread_about_pooled`, over the weekdays before
    holding the least rows) is kept; days past whole weeks where they tie or fewer than two such weekdays are read.
    A fixed function of the two. Raises nothing. No I/O.
    """
    landing: "dict[int, list[int]]" = {}
    past: "dict[int, list[int]]" = {}
    for value, before in zip(values, befores):
        if before not in landing:
            landing[before] = [0] * WEEK
            past[before] = [0] * WEEK
        landing[before][(before + value) % WEEK] += 1
        past[before][value % WEEK] += 1
    kept = [before for before in sorted(landing) if sum(landing[before]) >= PARENT_LEAST_ROWS]
    if len(kept) < 2:
        return True
    return _spread_about_pooled([past[before] for before in kept]) <= _spread_about_pooled(
        [landing[before] for before in kept])


def _cell_landings(values: "list[int]", levels: "list[str]", befores: "list[int]",
                   cells: "dict[str, list[int]]") -> "dict[str, list[list[int]]]":
    """The weekday the gaps of each kept cell land on (`_landings`, the cells pooled together)."""
    gaps_of: "dict[str, list[int]]" = {}
    befores_of: "dict[str, list[int]]" = {}
    for value, level, before in zip(values, levels, befores):
        if level not in cells:
            continue
        if level not in gaps_of:
            gaps_of[level] = []
            befores_of[level] = []
        gaps_of[level] += [value]
        befores_of[level] += [before]
    names = [level for level in sorted(cells) if level in gaps_of]
    found = _landings([(gaps_of[level], befores_of[level], cells[level]) for level in names])
    return {level: shares for level, shares in zip(names, found)}


def _kept(rows: int, total: int, least: int) -> bool:
    """Whether a cell of `rows` of `total` keeps its own census: the least rows, and a share no larger table moves.

    A cell is kept by its count AND by its share (`CELL_SHARE`), so a table twice as long keeps the same cells
    (the zone's size follows its cells, never its rows).
    """
    return rows >= least and rows >= CELL_SHARE * total


def _spilled(rows: "list[int]", days: "list[int]", seconds: "list[int]", reference_days: "list[int]",
             reference_seconds: "list[int]") -> float:
    """The share of a column's gaps to its reference that, added to ANOTHER row's reference (each of at most
    `ORDERED_PROBE` rows spread over `rows` paired with the one half of them later), fall outside the column's own range
    on those rows: what a chain drawing the gap apart from the reference would put outside it (`ORDERED_CHAINS`)."""
    probe = rows if len(rows) <= ORDERED_PROBE else [rows[(at * len(rows)) // ORDERED_PROBE] for at in range(ORDERED_PROBE)]
    count = len(probe)
    if count < 2:
        return 1.0
    own = [_instant(days[row], seconds[row]) for row in probe]
    starts = [_instant(reference_days[row], reference_seconds[row]) for row in probe]
    low, high = min(own), max(own)
    half = count // 2
    outside = 0
    for at in range(count):
        moved = starts[(at + half) % count] + own[at] - starts[at]
        if moved < low or moved > high:
            outside += 1
    return outside / count


def _average_ranks(values: "list[int]") -> "list[float]":
    """Each value's rank among `values` from nought, tied values sharing the mean of their ranks."""
    order = [at for _value, at in sorted((values[at], at) for at in range(len(values)))]
    ranks = [0.0] * len(values)
    start = 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
            end += 1
        for at in range(start, end + 1):
            ranks[order[at]] = (start + end) / 2.0
        start = end + 1
    return ranks


def _rank_correlation(first: "list[int]", second: "list[int]") -> float:
    """Spearman's correlation of two equal lists of whole numbers (their average ranks' Pearson correlation), 0 where
    either holds one value only."""
    count = len(first)
    if count < 3:
        return 0.0
    one, two = _average_ranks(first), _average_ranks(second)
    middle = (count - 1) / 2.0
    cross = math.fsum([(a - middle) * (b - middle) for a, b in zip(one, two)])
    spread_one = math.fsum([(a - middle) * (a - middle) for a in one])
    spread_two = math.fsum([(b - middle) * (b - middle) for b in two])
    if spread_one <= 0.0 or spread_two <= 0.0:
        return 0.0
    return cross / math.sqrt(spread_one * spread_two)


# THE LINK'S PROBE TAKES ROWS NO PERIOD OF THE TABLE ALIASES (release 40l's outside review, item 7). Read on every k-th
# row, a table whose rows repeat a kind every k rows had its link set by one kind alone: 100,000 reports, every fifth
# received about two months after its event and the others against it, gave a stored link of 0.58 and a twin of +0.58
# where the whole table's rank correlation is -0.008. A row now joins the probe by a hash of its number (`_scattered`,
# the 64-bit mix of SplitMix64's finalizer: integers alone, no draw of the twin's stream), so every remainder of every
# period is read alike; a column of `LINK_PROBE` dates or fewer is read whole, as before.
_SCATTER_ADD = 0x9E3779B97F4A7C15
_SCATTER_FIRST = 0xBF58476D1CE4E5B9
_SCATTER_SECOND = 0x94D049BB133111EB
_SCATTER_MASK = (1 << 64) - 1


def _scattered(row: int) -> int:
    """A row's number mixed to 64 bits (SplitMix64's finalizer): a fixed function of the number alone."""
    mixed = (row + _SCATTER_ADD) & _SCATTER_MASK
    mixed = ((mixed ^ (mixed >> 30)) * _SCATTER_FIRST) & _SCATTER_MASK
    mixed = ((mixed ^ (mixed >> 27)) * _SCATTER_SECOND) & _SCATTER_MASK
    return mixed ^ (mixed >> 31)


def _scattered_rows(present: "list[int]", most: int) -> "list[int]":
    """About ``most`` of ``present``, in their order: each row whose mixed number (`_scattered`) falls under the share
    ``most`` of ``present`` takes of 2**64; all of them where they are ``most`` or fewer. A fixed function of the rows'
    numbers; no draw."""
    if len(present) <= most:
        return list(present)
    bound = (most << 64) // len(present)
    return [row for row in present if _scattered(row) < bound]


def _link(name: str, earlier: "list[str]", days_of: "dict[str, list[int]]",
          seconds_of: "dict[str, list[int]]") -> "dict[str, object] | None":
    """A column no chain ties: the earlier date column of its row whose instants its own rank-correlate with most, and
    that correlation per million (`RANKS_LINKED`), read on about `LINK_PROBE` rows of the column's present ones taken
    by a hash of their numbers (`_scattered_rows`: no period of the rows aliases it) where both hold a date; None
    where none reaches `LINK_LEAST` or holds the column on `CHAIN_LEAST_SHARE` of them. A coefficient alone: no date,
    no gap."""
    days = days_of[name]
    seconds = seconds_of[name]
    present = [row for row in range(len(days)) if days[row] != _ABSENT]
    if len(present) < 3 or not earlier:
        return None
    probe = present if len(present) <= LINK_PROBE else _scattered_rows(present, LINK_PROBE)
    best, reference = 0.0, ""
    for other in earlier:
        other_days = days_of[other]
        other_seconds = seconds_of[other]
        both = [row for row in probe if other_days[row] != _ABSENT]
        if len(both) < 3 or len(both) < CHAIN_LEAST_SHARE * len(probe):
            continue
        rho = _rank_correlation([_instant(days[row], max(seconds[row], 0)) for row in both],
                                [_instant(other_days[row], max(other_seconds[row], 0)) for row in both])
        if abs(rho) > abs(best):
            best, reference = rho, other
    if not reference or abs(best) < LINK_LEAST:
        return None
    return {"reference": reference, "rho": int(round(best * PER))}


def _linked(days: "list[int]", seconds: "list[int]", dated: "list[int]",
            reference: "tuple[list[int], list[int]]", rho: float, state: "list[int]") -> None:
    """A standalone column's drawn dates dealt again among its rows that hold its reference's date too (`RANKS_LINKED`):
    each row scored by its reference's rank, standardised, times `rho`, plus a normal noise (twelve uniforms less six)
    times the rest of the unit; the earliest of the column's own dates to the lowest score, and so on. The column's
    dates are the same dates; only which row holds each moves. In place; deterministic for one stream."""
    reference_days, reference_seconds = reference
    rows = [row for row in dated if reference_days[row] != _ABSENT]
    count = len(rows)
    if count < 3:
        return
    ranks = _average_ranks([_instant(reference_days[row], max(reference_seconds[row], 0)) for row in rows])
    weight = max(-1.0, min(1.0, rho))
    rest = math.sqrt(max(0.0, 1.0 - weight * weight))
    root_twelve = math.sqrt(12.0)
    scored: "list[tuple[float, int]]" = []
    for at in range(count):
        noise = -6.0
        for _k in range(12):
            noise += _uniform(state)
        standard = ((ranks[at] + 0.5) / count - 0.5) * root_twelve
        scored += [(weight * standard + rest * noise, rows[at])]
    scored = sorted(scored)
    own = sorted((_instant(days[row], seconds[row] if seconds[row] >= 0 else 0), days[row], seconds[row], row)
                 for row in rows)
    for at in range(count):
        target = scored[at][1]
        days[target], seconds[target] = own[at][1], own[at][2]


def _minute_below(name: str, other: str, entries: "dict[str, object]") -> bool:
    """Whether `name` is chained to `other` through minute-scale chains alone (its time is `other`'s plus gaps)."""
    at = name
    seen: "set[str]" = set()
    while at not in seen:
        seen = seen | {at}
        chain = _object(entries[at])["chain"]
        if not isinstance(chain, dict) or chain["scale"] != "minute":
            return False
        at = _word(chain["reference"])
        if at == other:
            return True
        if at not in entries:
            return False
    return False


def _same_day_gaps(days: "list[int]", seconds: "list[int]", other_days: "list[int]", other_seconds: "list[int]",
                   rows: "list[int]") -> "list[int]":
    """The instants' gaps (ticks, the first column's less the second's) of the given rows on which both columns write
    a clock and stand on one day."""
    out: "list[int]" = []
    for row in rows:
        day = days[row]
        if day == _ABSENT or day != other_days[row] or seconds[row] < 0 or other_seconds[row] < 0:
            continue
        out += [seconds[row] - other_seconds[row]]
    return out


def _middle_spread(gaps: "list[int]") -> int:
    """How far the middle eight tenths of the gaps spread (the ninth tenth's point less the first's)."""
    ordered = sorted(gaps)
    return ordered[(9 * len(ordered)) // 10] - ordered[len(ordered) // 10] if ordered else 0


def _one_way(gaps: "list[int]") -> bool:
    """Whether the gaps keep one order (each at least nought, or each at most nought) on at least `LINK_ORDER_SHARE` of
    them."""
    after = 0
    before = 0
    for gap in gaps:
        if gap >= 0:
            after += 1
        if gap <= 0:
            before += 1
    return max(after, before) >= LINK_ORDER_SHARE * len(gaps)


def _clock_links(order: "list[str]", entries: "dict[str, object]", days_of: "dict[str, list[int]]",
                 seconds_of: "dict[str, list[int]]", given: "typing.Collection[str]" = ()) -> "list[list[object]]":
    """Each column whose time of day is its own clock's (no chain, or a chain of whole days) and that writes a clock
    not always at midnight, with the clocked columns of its row it is linked to on a shared day (`CLOCKS_LINKED`), the
    real intervals between it and each there, and the columns whose times on a shared day it keeps one order with:
    `[column, [[partner, grid], ...], bounds]`, in the zone's order, each bound `[column, 1]` (after it) or
    `[column, -1]` (before it).

    The partners are chosen among the other clocked columns that are neither the column's reference nor chained to
    it, nor chained to it through minute-scale chains, nor a column of its own clock later in the zone's order (so no
    two columns place each other): read on about `LINK_PROBE` of the column's rows taken by a hash of their numbers,
    the two must share a day on at least `SAME_DAY_LEAST` rows and keep one order on at least `LINK_ORDER_SHARE` of
    them; they are ranked by how little their intervals spread over the middle eight tenths (`_middle_spread`; the
    zone's order on a tie), at most `LINK_PARTNERS_MOST` of them. Each partner's grid is the quantile function
    (`GAP_GRID` points) of the column's instants less the partner's on every row of the table where both write a clock
    on one day, kept where those rows still number at least `SAME_DAY_LEAST` and keep the order so. The bounds are
    every such column and the column's reference that keeps one order with it so on the probe: the twin's draw keeps
    the column on the right side of each on a day they share. Intervals and names alone: no date, no day and no
    person. No column of ``given`` is linked (its times are handed to the writer, `Census.given`). A fixed function of
    its inputs; raises nothing of its own."""
    if not CLOCKS_LINKED:
        return []
    clocked: "dict[str, bool]" = {}
    own_clock: "dict[str, bool]" = {}
    for name in order:
        days, seconds = days_of[name], seconds_of[name]
        written = False
        for row in range(len(days)):
            if days[row] != _ABSENT and seconds[row] > 0:
                written = True
                break
        clocked[name] = written
        chain = _object(entries[name])["chain"]
        own_clock[name] = written and not (isinstance(chain, dict) and chain["scale"] == "minute")
    out: "list[list[object]]" = []
    for k in range(len(order)):
        name = order[k]
        if not own_clock[name] or name in given:
            continue
        chain = _object(entries[name])["chain"]
        reference = _word(chain["reference"]) if isinstance(chain, dict) else ""
        days, seconds = days_of[name], seconds_of[name]
        present = [row for row in range(len(days)) if days[row] != _ABSENT and seconds[row] >= 0]
        probe = _scattered_rows(present, LINK_PROBE)
        ways: "list[tuple[str, int]]" = []
        spreads: "list[tuple[int, int, str]]" = []
        for at in range(len(order)):
            other = order[at]
            if other == name or not clocked[other] or (own_clock[other] and at > k):
                continue
            other_chain = _object(entries[other])["chain"]
            if isinstance(other_chain, dict) and _word(other_chain["reference"]) == name:
                continue
            if _minute_below(other, name, entries):
                continue
            gaps = _same_day_gaps(days, seconds, days_of[other], seconds_of[other], probe)
            if len(gaps) < SAME_DAY_LEAST or not _one_way(gaps):
                continue
            after = 0
            for gap in gaps:
                after += 1 if gap >= 0 else 0
            ways += [(other, 1 if after >= LINK_ORDER_SHARE * len(gaps) else -1)]
            if other != reference:
                spreads += [(_middle_spread(gaps), at, other)]
        # ...the partners ranked by how little their intervals spread over the middle eight tenths of the shared days
        # (the zone's order on a tie): a row where the first is missing or on another day is linked to the next (an
        # anesthesia's stop missing, its leaving the room present).
        partners: "list[list[object]]" = []
        for _spread, _at, partner in sorted(spreads):
            if len(partners) >= LINK_PARTNERS_MOST:
                break
            gaps = _same_day_gaps(days, seconds, days_of[partner], seconds_of[partner], present)
            if len(gaps) >= SAME_DAY_LEAST and _one_way(gaps):
                partners += [[partner, _grid(gaps, GAP_GRID)]]
        if not partners:
            continue
        link: "list[object]" = [name, partners, [[other, way] for other, way in ways]]
        # ...and, where `LINK_APART_CLOCK`, the clock of the real rows on a day no partner shares (the census every clock
        # is: shares, pulled toward their pooled shape), at least `SAME_DAY_LEAST` of them.
        if LINK_APART_CLOCK:
            partner_names = [_word(pair[0]) for pair in partners]
            apart = [row for row in present
                     if not [other for other in partner_names
                             if days_of[other][row] == days[row] and seconds_of[other][row] >= 0]]
            if len(apart) >= SAME_DAY_LEAST:
                link += [_clock([days[row] for row in apart], [seconds[row] for row in apart])]
        out += [link]
    return out


def _over_units(gaps: "list[int]") -> "list[int]":
    """The distances of a table of units (one a patient, one a stay) read over several of them: in order, every
    `UNITS_A_STEP`-th one is the mean of that many about it (fewer where the table holds few), and those between lie on
    the straight line from one to the next; a distance that many units share stays as it is."""
    if len(gaps) < 2:
        return list(gaps)
    ordered = [at for _, at in sorted((gaps[at], at) for at in range(len(gaps)))]
    held: "dict[int, int]" = {}
    for gap in gaps:
        held[gap] = held[gap] + 1 if gap in held else 1
    last = len(ordered) - 1
    half = min(UNITS_A_STEP // 2, last // (4 * UNITS_A_STEP) + 1)
    knots = [at for at in range(0, last, UNITS_A_STEP)] + [last]
    means: "list[int]" = []
    for knot in knots:
        about = [gaps[ordered[at]] for at in range(max(0, knot - half), min(last, knot + half) + 1)]
        means += [(2 * sum(about) + len(about)) // (2 * len(about))]
    out = list(gaps)
    for place in range(len(knots) - 1):
        low, high = knots[place], knots[place + 1]
        for at in range(low, high + 1):
            if held[gaps[ordered[at]]] < UNITS_A_STEP:
                out[ordered[at]] = means[place] + (at - low) * (means[place + 1] - means[place]) // (high - low)
    return out


def _alone_chain(name: str, earlier: "list[str]", reference: str, days_of: "dict[str, list[int]]",
                 seconds_of: "dict[str, list[int]]",
                 labels: "dict[str, CensusWords | list[str]]") -> "dict[str, object] | None":
    """A chained column's second chain (`CHAINS_ALONE`): `_chain` read on the real rows that hold the column and not its
    `reference` alone (at least `SAME_DAY_LEAST` of them), among the earlier columns but that reference; None where they
    are fewer or no earlier column chains them. Memory: two lists of the table's length a call. Raises nothing of its
    own."""
    days, seconds = days_of[name], seconds_of[name]
    reference_days = days_of[reference]
    alone = [row for row in range(len(days)) if days[row] != _ABSENT and reference_days[row] == _ABSENT]
    if len(alone) < SAME_DAY_LEAST:
        return None
    only_days = [_ABSENT] * len(days)
    only_seconds = [-1] * len(days)
    for row in alone:
        only_days[row] = days[row]
        only_seconds[row] = seconds[row]
    view_days = dict(days_of)
    view_days[name] = only_days
    view_seconds = dict(seconds_of)
    view_seconds[name] = only_seconds
    return _chain(name, [other for other in earlier if other != reference], view_days, view_seconds, labels)


def _on_one_side(name: str, given: "dict[str, int]", days_of: "dict[str, list[int]]") -> str:
    """The date a level's own date stands on one side of (lane DATES, plan P4-D640): among the units' first dates
    (`Census.given`, -1), those it stands at or before on `SIDE_SHARE` of the units holding both, else among their last
    dates (1) those it stands at or after so, the one it stands nearest to (the least middle distance in days, the
    first so); "" where it keeps no side, or on fewer than `PARENT_LEAST_ROWS` units or half of its own."""
    days = days_of[name]
    held = sum(1 for day in days if day != _ABSENT)
    for side in (-1, 1):
        best, nearest = -1, ""
        for other in given:
            if given[other] != side:
                continue
            theirs = days_of[other]
            gaps = [side * (days[unit] - theirs[unit]) for unit in range(len(days))
                    if days[unit] != _ABSENT and theirs[unit] != _ABSENT]
            if len(gaps) < PARENT_LEAST_ROWS or len(gaps) < CHAIN_LEAST_SHARE * held:
                continue
            if sum(1 for gap in gaps if gap >= 0) < SIDE_SHARE * len(gaps):
                continue
            middle = sorted(gaps)[len(gaps) // 2]
            if best < 0 or middle < best:
                best, nearest = max(middle, 0), other
        if nearest:
            return nearest
    return ""


def _chain(name: str, earlier: "list[str]", days_of: "dict[str, list[int]]", seconds_of: "dict[str, list[int]]",
           labels: "dict[str, CensusWords | list[str]]", sided: bool = False,
           units: bool = False) -> "dict[str, object] | None":
    """The chain of a date column to its nearest earlier date column of the row, None where it stands alone. ``sided``:
    the column is a level's own, on one side of the date it is read against (`_on_one_side`), and its distance is kept
    whichever side that is, unless half of the distances would leave the column's own range (`SIDE_SPILL`). ``units``:
    the rows are patients or stays, whose distances the grids hold over several of them (`_over_units`)."""
    days = days_of[name]
    seconds = seconds_of[name]
    present = [row for row in range(len(days)) if days[row] != _ABSENT]
    if not present or not earlier:
        return None
    step = max(1, len(present) // 20000)
    probe = present[::step]
    own = _iqr([_instant(days[row], seconds[row]) for row in probe])
    best, reference = -1, ""
    # The nearest earlier column first: another one takes its place only where its gap is clearly tighter
    # (`TIGHTER`), so a column of a row's steps chains to the step before it, not to one its gap merely ties.
    for other in reversed(earlier):
        other_days = days_of[other]
        other_seconds = seconds_of[other]
        both = [row for row in probe if other_days[row] != _ABSENT]
        if len(both) < CHAIN_LEAST_SHARE * len(probe):
            continue
        spread = _iqr([_instant(days[row], seconds[row]) - _instant(other_days[row], other_seconds[row])
                       for row in both])
        if best < 0 or spread < TIGHTER * best:
            best, reference = spread, other
    if not reference:
        return None
    reference_days = days_of[reference]
    reference_seconds = seconds_of[reference]
    rows = [row for row in present if reference_days[row] != _ABSENT]
    clocked = all(seconds[row] >= 0 and reference_seconds[row] >= 0 for row in rows)
    # ...a column whose every present cell stands at midnight holds days, and chains on the day scale (`DAYS_AS_DAYS`).
    if DAYS_AS_DAYS and clocked and all(seconds[row] == 0 for row in present):
        clocked = False
    gaps = [_instant(days[row], seconds[row]) - _instant(reference_days[row], reference_seconds[row]) for row in rows]
    # ...a gap as wide as half the column's own spread stands alone, unless the column follows its reference on every
    # row both hold and its gaps carry another row's reference inside the column's own range (`ORDERED_CHAINS`).
    if best > own // 2 and not (ORDERED_CHAINS and gaps and (sided or min(gaps) >= 0)
                                and _spilled(rows, days, seconds, reference_days, reference_seconds)
                                <= (SIDE_SPILL if sided else ORDERED_SPILL)):
        return None
    middle = sorted(abs(gap) for gap in gaps)[len(gaps) // 2] if gaps else 0
    entry: "dict[str, object]" = {"reference": reference, "ordered": bool(gaps) and min(gaps) >= 0}
    both_count = len(rows)
    reference_only = sum(1 for row in range(len(days)) if days[row] == _ABSENT and reference_days[row] != _ABSENT)
    own_only = len(present) - both_count
    neither = len(days) - both_count - reference_only - own_only
    entry["presence"] = _presence(both_count, reference_only, own_only, neither)
    if clocked and middle < DAY_TICKS:
        gaps = _over_units(gaps) if units else gaps
        parent = _parent_of(gaps, rows, labels)
        entry["scale"] = "minute"
        entry["grid"] = _grid(gaps, GAP_GRID)
        entry["by"] = parent
        entry["cells"] = _levels_grid(gaps, _label_words(labels, parent, rows), CELL_GRID) if parent else {}
        return entry
    day_gaps = [days[row] - reference_days[row] for row in rows]
    entry["scale"] = "day"
    entry["ordered"] = bool(day_gaps) and min(day_gaps) >= 0 and bool(entry["ordered"])
    entry["day_ordered"] = bool(day_gaps) and min(day_gaps) >= 0
    held = _over_units(day_gaps) if units else day_gaps
    entry["grid"] = _grid(held, GAP_GRID)
    entry["by"] = "weekday"
    # ...and where both write a clock, the instants' gaps of the rows that end on their reference's own day
    # (`SAME_DAY_GAPS`): a quantile function of intervals, no date.
    if SAME_DAY_GAPS and clocked:
        same_day = [gaps[at] for at in range(len(rows)) if day_gaps[at] == 0]
        if len(same_day) >= SAME_DAY_LEAST:
            entry["same_day"] = _grid(_over_units(same_day) if units else same_day, GAP_GRID)
    befores = [weekday(reference_days[row]) for row in rows]
    words = [f"{day}" for day in range(WEEK)]
    levels = [words[before] for before in befores]
    cells = _levels_grid(held, levels, CELL_GRID)
    entry["cells"] = cells
    # Where each grid's gaps land (`_landings`): a stay of months still ends on the weekdays real stays end on. The grid
    # of every reference weekday keeps its gaps' days past whole weeks; each weekday's cell the weekday they land on.
    past_weeks = _past_weeks_fit(day_gaps, befores)
    entry["landings"] = _landings([(day_gaps, befores, typing.cast("list[int]", entry["grid"]))], past_weeks)[0]
    entry["landings_by"] = LANDINGS_PAST_WEEKS if past_weeks else LANDINGS_WEEKDAY
    entry["cell_landings"] = _cell_landings(day_gaps, levels, befores, cells)
    return entry


def _clock_entry(days: "list[int]", seconds: "list[int]", rows: "list[int]",
                 labels: "dict[str, CensusWords | list[str]]") -> "dict[str, object]":
    """A clock census with, where one label column moves it, a census for each of its levels."""
    clocked = [row for row in rows if seconds[row] >= 0]
    entry = _clock([days[row] for row in clocked], [seconds[row] for row in clocked])
    parent = _clock_parent([_clock_key(seconds[row]) for row in clocked], clocked, labels) if clocked else ""
    entry["by"] = parent
    levels: "dict[str, object]" = {}
    if parent:
        by_level: "dict[str, list[int]]" = {}
        words = _label_words(labels, parent, clocked)
        for at in range(len(clocked)):
            row = clocked[at]
            level = words[at]
            if level not in by_level:
                by_level[level] = []
            by_level[level] += [row]
        for level in sorted(by_level):
            if _kept(len(by_level[level]), len(clocked), PARENT_LEAST_ROWS):
                levels[level] = _clock([days[row] for row in by_level[level]],
                                       [seconds[row] for row in by_level[level]])
    entry["levels"] = levels
    return entry


def _first_clock_entry(days: "list[int]", seconds: "list[int]", rows: "list[int]", bands: "list[str]",
                       labels: "dict[str, CensusWords | list[str]]") -> "dict[str, object]":
    """The clock of the persons' first moments (`_clock_entry` over `rows`, a person's first row each), kept again by
    the band of the persons' numbers of dates (`bands`, one a first row) where no label column moves it and that band
    does, beyond chance on the four-hour blocks of the day (lane STATS-G): "bands" then holds the clock of each band of
    a fiftieth of the persons or more (and the least rows).

    A person of many orders starts by day while a person of one order is ordered at any hour: the battery's orders
    held the first order at night for 6 in 100 persons of fifty orders or more, 17 of twenty to forty-nine and 37 of
    one, where the twin's first orders, drawn from every person's clock, stood at 32 to 38 in every band.
    """
    entry = _clock_entry(days, seconds, rows, labels)
    if not FIRST_CLOCK_BY_BAND:
        return entry
    clocked = [k for k in range(len(rows)) if seconds[rows[k]] >= 0]
    # read on the four-hour blocks of the day, where a band's departure stands above chance (on the clock's own 48
    # keys, nine bands' chance departures hid the orders' band of one)
    keys = [_day_block(seconds[rows[k]]) for k in clocked]
    band_moved = _moved_cells(keys, [bands[k] for k in clocked], 6)
    if _word(entry["by"]) or band_moved <= PARENT_MOVE:
        # a label column the census keeps the clock by keeps it (its levels' minutes and hours stay as they were)
        return entry
    by_band: "dict[str, list[int]]" = {}
    for k in clocked:
        if bands[k] not in by_band:
            by_band[bands[k]] = []
        by_band[bands[k]] += [rows[k]]
    kept: "dict[str, object]" = {}
    for band in sorted(by_band):
        held = by_band[band]
        if _kept(len(held), len(clocked), PARENT_LEAST_ROWS) and len(held) >= 0.02 * len(clocked):
            kept[band] = _clock([days[row] for row in held], [seconds[row] for row in held])
    entry["bands"] = kept
    return entry


def _spellings(cells: "list[str]", reading: Reading) -> "dict[str, object]":
    sample = _spread_sample(cells, SAMPLE)
    if reading.kind == "count":
        return {"count": _count_spelling(sample, reading.member)}
    counts: "dict[str, int]" = {}
    keys: "dict[str, list[object]]" = {}
    # Each key with what its own cell does not show taken from the column's other cells (`_resolved_keys`).
    for found in _resolved_keys([_spelling_shown(cell, reading) for cell in sample]):
        if found is None:
            continue
        key = f"{found}"
        counts[key] = (counts[key] if key in counts else 0) + 1
        keys[key] = found
    kept = _capped(counts, SPELLING_CAP)
    shares = _per_million([kept[key] for key in sorted(kept)])
    return {"text": [[*keys[key], share] for key, share in zip(sorted(kept), shares)]}


def _census_holder(key: str, nobody: "frozenset[str]" = frozenset()) -> str:
    """The holder a timeline's person key is counted as in the floor's census of its months (`_month_blocks`): the
    subject the key rule reads it as, `parsing.subject_key` -- `Q1`, `Q01`, `q 001` and `Q-0001` are one person -- and
    "" for a spelling of nobody (`parsing.is_missing_text`: `NA`, `null`, `NaT`; or, folded, one of ``nobody``, the
    spellings the person declared to mean nothing, `Census.absent`) or a key the rule keeps nothing of, the one unknown
    person every row naming nobody is counted as (`profile.subject_keys`, `taxonomy.people_in`). The key rule can only
    merge spellings, never split one, so a month can only look held by fewer persons than it is."""
    if parsing.is_missing_text(key) or (nobody and parsing.folded(key) in nobody):
        return ""
    return parsing.subject_key(key)


def _month_blocks(by_person: "dict[str, list[tuple[int, int, int]]]", floor: int,
                  cache: "dict[int, tuple[int, int, int]]", unnamed: "list[tuple[int, int]] | None" = None,
                  nobody: "frozenset[str]" = frozenset(), people: "list[int] | None" = None) -> "list[list[int]]":
    """The timeline column's months held by fewer persons than `floor`, pooled in the calendar's order into blocks
    held by `floor` persons or more (`TIMELINE_MONTHS_HELD`; `_calendar_bins` reads them): each block as its first
    month, its last month (a month's key, year * 12 + month - 1, `_month_key`) and the month of it that `floor`
    persons or more hold alone (-1 where none does). A month the floor holds alone and pooling nothing is no entry, so
    a table whose every month holds the floor writes an empty list.

    A month's holders are its DISTINCT persons AS THE KEY RULE READS THEM (`_census_holder`; release 40f's outside
    review, item 3): the spellings of one patient's key -- `Q1`, `Q01`, `Q001`, ... -- are one holder, as the
    description's floor and the table's floor of people count them (`parsing.subject_key`), never one a spelling, which
    let twenty spellings of one patient hold a month alone and the twin write that patient's count of it. Every dated
    row no person names -- an empty person cell (`unnamed`, its row and its day) or a spelling of nobody -- is a holder
    too, all of them ONE unknown person, as the key rule reads them (a row naming nobody could be anybody's, so counting
    one person a row would count persons the table does not evidence: `taxonomy.people_in`); so a month only such rows
    hold is weighed (lane MONTHS's outside review, item 1) and pooled. WHERE ``people`` SAYS WHOSE EACH ROW IS
    (`Census.people`), it says it of every row: one whose own number is empty is the patient's whom another number names,
    and was an eleventh holder beside ten (plan P4-D775). A month under the floor opens a block, which takes the
    months after it until it reaches a month the floor holds alone (that month closes it) or its distinct holders reach
    the floor; months left at the end under the floor join the block, or the month held alone, before them. Only these
    months are kept, never a count (the counts the writer holds are the column's calendar's own shares), and no
    person's month: a month's holders are read only while it holds fewer than the floor, at most `floor` - 1 of them,
    kept in place (one look a date, whatever the floor: review item 7). A fixed function of its inputs; no I/O."""
    persons: "dict[int, int]" = {}
    few: "dict[int, dict[str, bool]]" = {}

    def held_by(month: int, holder: str) -> None:
        count = persons[month] if month in persons else 0
        if count >= floor:
            return
        if month in few and holder in few[month]:
            # ...a holder another spelling of the same person, or another row naming nobody, already counted
            return
        persons[month] = count + 1
        if count + 1 >= floor:
            if month in few:
                del few[month]
            return
        if month not in few:
            few[month] = {}
        few[month][holder] = True

    for key in by_person:
        holder = _census_holder(key, nobody) if people is None else ""
        for _moment, row, day in by_person[key]:
            # ...the person the patient's other numbers say (`Census.people`), on the rows below as on these.
            held_by(_month_key(day, cache), holder if people is None else f"{people[row]}")
    for row, day in unnamed if unnamed is not None else []:
        held_by(_month_key(day, cache), "" if people is None else f"{people[row]}")
    blocks: "list[list[int]]" = []
    opened: "list[int]" = []
    pooled: "dict[str, bool]" = {}
    alone_before = -1
    for month in sorted(persons):
        if persons[month] >= floor and not opened:
            alone_before = month
            continue
        opened += [month]
        if persons[month] >= floor:
            blocks += [[opened[0], month, month]]
            opened, pooled, alone_before = [], {}, -1
            continue
        for holder in few[month]:
            pooled[holder] = True
        if len(pooled) >= floor:
            blocks += [[opened[0], month, -1]]
            opened, pooled, alone_before = [], {}, -1
    if opened:
        # ...the months left at the end under the floor join what stands before them
        end = opened[len(opened) - 1]
        if alone_before >= 0:
            blocks += [[alone_before, end, alone_before]]
        elif blocks:
            before = blocks[len(blocks) - 1]
            blocks[len(blocks) - 1] = [before[0], end, before[2]]
        else:
            blocks += [[opened[0], end, -1]]
    return blocks


def _timeline(person: str, column: str, columns: "dict[str, list[str]]", days: "list[int]", seconds: "list[int]",
              labels: "dict[str, CensusWords | list[str]]",
              cache: "dict[int, tuple[int, int, int]]",
              floor: int = parsing.DEFAULT_SMALL_CELL_FLOOR,
              nobody: "frozenset[str]" = frozenset(), every_line: bool = False,
              people: "list[int] | None" = None) -> "dict[str, object] | None":
    """Each person's first date and the gaps between a person's consecutive dates of the timeline column, and, with
    `TIMELINE_MONTHS_HELD`, the blocks its months are held in (`_month_blocks`, the description's floor of people;
    ``nobody`` the declared spellings of nothing, folded, `Census.absent`). None where too few persons hold two dates
    to learn a gap from: fewer than `PARENT_LEAST_ROWS` of them (never fewer than the floor's people) in a table of
    fewer than three rows for two persons, unless ``every_line`` (a table of one line a stay, `Census.of_units`).

    IT IS THE PERSONS OF SEVERAL ROWS THAT COUNT, NOT THE ROWS A PERSON (plan P4-D641). Until 0.1.0 a table of fewer
    than three rows for two persons had no timeline, whatever its size: 22,000 admissions of 16,900 patients, one or two
    each (the commonest table of admissions, operations or births), held 5,085 real gaps and drew every date a row at a
    time -- 444 days to a patient's next admission against 88, .04 of them within 30 days against .21, and the rows of
    a patient in time on half the patients against all."""
    keys = columns[person]
    by_person: "dict[str, list[tuple[int, int, int]]]" = {}
    # The dated rows no person names (an empty person cell), each with its day: no timeline holds them, but the floor's
    # census of their months does, each as the person the patient's other numbers say or the unknown one (`_month_blocks`).
    unnamed: "list[tuple[int, int]]" = []
    for row in range(len(days)):
        if days[row] == _ABSENT:
            continue
        key = _bare(keys[row])
        if not key:
            unnamed += [(row, days[row])]
            continue
        if key not in by_person:
            by_person[key] = []
        by_person[key] += [(_instant(days[row], seconds[row]), row, days[row])]
    # ...people, not their numbers: ten numbers of one patient are one person of several rows (plan P4-D775).
    several = len({_census_holder(key, nobody) if people is None else f"{people[by_person[key][0][1]]}"
                   for key in by_person if len(by_person[key]) > 1})
    if not by_person or (several < max(PARENT_LEAST_ROWS, floor) and len(days) < 1.5 * len(by_person) and not every_line):
        return None
    first_rows: "list[int]" = []
    first_bands_of_rows: "list[str]" = []
    first_bands: "dict[int, list[int]]" = {}
    gaps: "list[int]" = []
    day_gaps: "list[int]" = []
    previous_weekdays: "list[str]" = []
    previous_blocks: "list[str]" = []
    bands: "list[int]" = []
    # A gap's weekday and four-hour block, seven and twelve texts, each held once (lane IN-8): a pointer a gap.
    held_keys: "dict[str, str]" = {}
    clocked = True
    for key in by_person:
        ordered = sorted(by_person[key])
        first_rows += [ordered[0][1]]
        opening_band = first_band_of(len(ordered))
        first_bands_of_rows += [f"{opening_band}"]
        if opening_band not in first_bands:
            first_bands[opening_band] = []
        first_bands[opening_band] += [ordered[0][2]]
        band = band_of(len(ordered))
        for k in range(1, len(ordered)):
            gaps += [ordered[k][0] - ordered[k - 1][0]]
            day_gaps += [ordered[k][2] - ordered[k - 1][2]]
            weekday_key = f"{weekday(ordered[k - 1][2])}"
            four_hours = time_block(ordered[k - 1][2], seconds[ordered[k - 1][1]])
            if weekday_key not in held_keys:
                held_keys[weekday_key] = weekday_key
            if four_hours not in held_keys:
                held_keys[four_hours] = four_hours
            previous_weekdays += [held_keys[weekday_key]]
            previous_blocks += [held_keys[four_hours]]
            bands += [band]
        for _moment, row, _day in ordered:
            clocked = clocked and seconds[row] >= 0
    if not gaps:
        return None
    # The persons' first dates (each person once), pulled as every calendar is, and each band's own calendar
    # of first dates where its months or weekdays depart from every person's beyond chance (`_band_calendars`):
    # a person of one date starts anywhere in the calendar while a person of many starts early; a person's first
    # order falls on another weekday where it is its only one. Where a person of a band starts inside its room is
    # kept by its place (`_places`), at a tenth of the room.
    whole = _calendar([days[row] for row in first_rows], cache)
    by_band = _band_calendars(first_bands, whole, len(first_rows), cache)
    entry: "dict[str, object]" = {"person": person, "column": column, "calendar": whole, "calendars": by_band,
                                  "clock": (_first_clock_entry(days, seconds, first_rows, first_bands_of_rows, labels)
                                            if clocked else None),
                                  "places": _places(by_person, by_band, whole, days)}
    entry["spans"] = _longest_spans(by_person)
    middle = sorted(gaps)[len(gaps) // 2]
    minute = clocked and middle < DAY_TICKS
    # ...A PERSON'S DAYS WRITTEN AS STAMPS STAY DAYS (`TIMELINE_DAYS`): a column every present cell of which stands at
    # midnight says so, and its dates are written at midnight (written only where so, so another zone stands).
    if TIMELINE_DAYS and clocked and all(seconds[row] == 0 for row in range(len(days)) if days[row] != _ABSENT):
        entry["days_only"] = True
    values = gaps if minute else day_gaps
    keys = previous_blocks if minute else previous_weekdays
    entry["scale"] = "minute" if minute else "day"
    entry["span_grids"] = _span_grids(by_person, minute)
    entry["grid"] = _grid(values, GAP_GRID)
    # On a day scale, where each grid's gaps land (`_landings`): a weekday's cell keeps the weekday they land on (the
    # earlier date's weekday is its key), a grid of every weekday its gaps' days past whole weeks.
    befores = [] if minute else [int(key) for key in keys]
    if not minute:
        past_weeks = _past_weeks_fit(values, befores)
        entry["landings"] = _landings([(values, befores, typing.cast("list[int]", entry["grid"]))], past_weeks)[0]
        entry["landings_by"] = LANDINGS_PAST_WEEKS if past_weeks else LANDINGS_WEEKDAY
    banded: "dict[str, object]" = {}
    for band in BANDS:
        rows_of = [k for k in range(len(values)) if bands[k] == band]
        if not _kept(len(rows_of), 2 * len(values), PARENT_LEAST_ROWS) or len(rows_of) < 0.02 * len(values):
            continue
        mine = [values[k] for k in rows_of]
        levels = [keys[k] for k in rows_of]
        cells = _levels_grid(mine, levels, BAND_GRID)
        held_band: "dict[str, object]" = {"grid": _grid(mine, CELL_GRID), "cells": cells}
        if not minute:
            mine_before = [befores[k] for k in rows_of]
            band_past = _past_weeks_fit(mine, mine_before)
            held_band["landings"] = _landings([(mine, mine_before, typing.cast("list[int]", held_band["grid"]))],
                                              band_past)[0]
            held_band["landings_by"] = LANDINGS_PAST_WEEKS if band_past else LANDINGS_WEEKDAY
            held_band["cell_landings"] = _cell_landings(mine, levels, mine_before, cells)
        banded[f"{band}"] = held_band
    entry["bands"] = banded
    if TIMELINE_MONTHS_HELD:
        entry["month_blocks"] = _month_blocks(by_person, floor, cache, unnamed, nobody, people)
    return entry


def _band_calendars(days_by_band: "dict[int, list[int]]", whole: "dict[str, object]", persons: int,
                    cache: "dict[int, tuple[int, int, int]]") -> "dict[str, object]":
    """Each band's calendar of first dates: every person's calendar with the band's own month and weekday shares.

    A band of a fiftieth of the persons or more (and the least rows) keeps a calendar. Its month shares are its
    persons' months pulled toward every person's months, and its weekday shares likewise, each by the band's own
    departure from every person's beyond chance (`_concentration` on the band alone): a band that starts as
    every person does writes every person's calendar, never the months and weekdays its few real persons came
    on; a band that starts late or on other weekdays keeps it. Within a month, the weekdays are every person's
    (every person's calendar's own) tilted by the band's weekday shares over every person's.
    """
    pooled = _prepared_calendar(whole)
    years = _numbers(_object(whole)["years"])
    index: "dict[tuple[int, int], int]" = {}
    for k in range(len(pooled.months)):
        index[pooled.months[k]] = k
    month_totals = [float(sum(week)) for week in pooled.weekdays]
    total = math.fsum(month_totals)
    month_prior = [share / total for share in month_totals]
    week_sums = [0.0] * WEEK
    for week in pooled.weekdays:
        for day in range(WEEK):
            week_sums[day] += week[day]
    week_prior = [share / total for share in week_sums]
    out: "dict[str, object]" = {}
    for band in sorted(days_by_band):
        days = days_by_band[band]
        if not _kept(len(days), persons, PARENT_LEAST_ROWS) or len(days) < 0.02 * persons:
            continue
        month_counts = [0] * len(pooled.months)
        week_counts = [0] * WEEK
        for day in days:
            year, month, _date = _civil(day, cache)
            if (year, month) in index:
                month_counts[index[(year, month)]] += 1
            week_counts[weekday(day)] += 1
        months = _pulled(month_counts, month_prior, _concentration([month_counts], [month_prior]))
        band_week = _pulled(week_counts, week_prior, _concentration([week_counts], [week_prior]))
        tilt = [band_week[day] / week_prior[day] if week_prior[day] > 0.0 else 0.0 for day in range(WEEK)]
        cells: "dict[int, list[float]]" = {}
        for year in years:
            cells[year] = [0.0] * 84
        for k in range(len(pooled.months)):
            year, month = pooled.months[k]
            if year not in cells:
                continue
            tilted = [pooled.weekdays[k][day] * tilt[day] for day in range(WEEK)]
            size = math.fsum(tilted)
            for day in range(WEEK):
                cells[year][(month - 1) * WEEK + day] = months[k] * tilted[day] / size if size > 0.0 else 0.0
        flat: "list[float]" = []
        for year in years:
            flat += cells[year]
        shares = _per_million_of(flat)
        out[f"{band}"] = {"years": years, "cells": [shares[84 * k: 84 * (k + 1)] for k in range(len(years))]}
    return out


def _places(by_person: "dict[str, list[tuple[int, int, int]]]", by_band: "dict[str, object]",
            whole: "dict[str, object]", days: "list[int]") -> "dict[str, object]":
    """Where the persons of two dates or more start inside the room their span leaves: shares of `PLACE_BINS` bins.

    A person's dates must end by the calendar's last month, so a person of a long span starts early: the place
    is the person's first date's position in its band's first-date calendar (every person's where its band keeps
    none) between the calendar's start (0) and the latest first date its span allows (1). Kept as shares of
    equal bins of the room, by band of the persons' numbers of dates ("all": every such person): the writer
    places a twin person evenly inside a bin drawn by its share, never at a real person's own place.
    """
    present = [day for day in days if day != _ABSENT]
    year, month, _date = parsing.civil_from_days(max(present))
    last_day = parsing.days_from_civil(year, month, _days_in(year, month))
    prepared: "dict[str, _Calendar]" = {}
    for band in by_band:
        prepared[band] = _prepared_calendar(by_band[band])
    overall = _prepared_calendar(whole)
    found: "dict[str, list[int]]" = {}
    everyone = [0] * PLACE_BINS
    persons = 0
    for key in by_person:
        ordered = sorted(by_person[key])
        if len(ordered) < 2:
            continue
        band = f"{first_band_of(len(ordered))}"
        calendar = prepared[band] if band in prepared else overall
        first, span = ordered[0][2], ordered[len(ordered) - 1][2] - ordered[0][2]
        latest = last_day - span
        if latest <= calendar.first_day:
            continue
        low = _position_of(calendar, calendar.first_day)
        high = _position_of(calendar, latest)
        place = (_position_of(calendar, first) - low) / (high - low) if high > low else 0.5
        cell = min(PLACE_BINS - 1, max(0, int(place * PLACE_BINS)))
        if band not in found:
            found[band] = [0] * PLACE_BINS
        found[band][cell] += 1
        everyone[cell] += 1
        persons += 1
    out: "dict[str, object]" = {"all": _per_million(everyone)}
    for band in sorted(found):
        held = sum(found[band])
        if _kept(held, persons, PARENT_LEAST_ROWS) and held >= 0.02 * persons:
            out[band] = _per_million(found[band])
    return out


def _span_grids(by_person: "dict[str, list[tuple[int, int, int]]]", minute: bool) -> "dict[str, list[int]]":
    """Each band's quantile function of its persons' spans (from a person's first date to its last, in days), on
    `SPAN_GRID` points, over the bands of their numbers of dates that hold `PARENT_LEAST_ROWS` persons of two dates or
    more (lane STATS-D). The writer draws a person's gaps one by one from its band's gaps, so a person's span is a sum
    of independent gaps: on the clinic visits (visits ending six years after a person's first) the persons of ten
    visits or more spanned 4.8 to 5.0 years at the median against 5.33 and 6.8 to 7.0 at the tenth longest against
    5.88; on the orders of five days, 2.3 days at the median against 2.8. The writer stretches each person's gaps so
    its span takes the place its sum of gaps ranks at among its band's (`_timeline_moments`). A span is read in days,
    in seconds on a timeline of minutes (`_span_of`). Spans are lengths of time between two moments of one person, no
    date; they stay in the inside record."""
    spans: "dict[str, list[int]]" = {}
    groups = _count_groups([len(by_person[key]) for key in by_person]) if SPANS_BY_COUNT else []
    for key in by_person:
        ordered = sorted(by_person[key])
        if len(ordered) < 2:
            continue
        band = f"{first_band_of(len(ordered))}"
        last, first = ordered[len(ordered) - 1], ordered[0]
        names = [band]
        if minute and SPANS_BY_START:
            names += [f"{band}{BLOCK_MARK}{_day_block(first[0] - first[2] * DAY_TICKS)}"]
        if groups:
            names += [f"{COUNT_MARK}{_count_group(groups, len(ordered))}"]
        for name in names:
            if name not in spans:
                spans[name] = []
            spans[name] += [(last[0] - first[0]) // TICKS if minute else last[2] - first[2]]
    return {band: _grid(spans[band], SPAN_GRID) for band in sorted(spans) if len(spans[band]) >= PARENT_LEAST_ROWS}


def _count_groups(counts: "list[int]") -> "list[int]":
    """The least number of dates of each group of the persons' numbers of dates (two or more), each group the run of
    numbers from its least up that first holds `PARENT_LEAST_ROWS` persons -- and a `COUNT_RUNS_MOST`-th of the persons
    of two dates or more, so the record keeps at most about that many runs whatever the rows -- a last group short of
    them joined to the one before (lane STATS-G): a person of 150 dates is read among persons of about its own number,
    not among every person of fifty or more."""
    persons: "dict[int, int]" = {}
    for count in counts:
        if count >= 2:
            persons[count] = (persons[count] if count in persons else 0) + 1
    least = max(PARENT_LEAST_ROWS, (sum([persons[count] for count in persons]) + COUNT_RUNS_MOST - 1) // COUNT_RUNS_MOST)
    groups: "list[int]" = []
    held = 0
    for count in sorted(persons):
        if held == 0:
            groups += [count]
        held += persons[count]
        if held >= least:
            held = 0
    if held and len(groups) > 1:
        groups = groups[:len(groups) - 1]
    return groups


def _count_group(groups: "list[int]", count: int) -> int:
    """The least number of dates of the group `count` falls in (`_count_groups`; the first group below its least)."""
    found = groups[0]
    for least in groups:
        if count >= least:
            found = least
    return found


def _day_block(tick: int) -> int:
    """The four-hour block of the day a clock reading falls in (0 to 5; a date with no clock in the first)."""
    return (tick if tick >= 0 else 0) // (4 * 3600 * TICKS)


def _span_at(grid: "list[int]", share: float) -> float:
    """A band's span at `share` of its persons, read between the grid's two nearest points."""
    place = max(0.0, min(1.0, share)) * (len(grid) - 1)
    low = int(place)
    if low >= len(grid) - 1:
        return float(grid[len(grid) - 1])
    return grid[low] + (place - low) * (grid[low + 1] - grid[low])


def _longest_spans(by_person: "dict[str, list[tuple[int, int, int]]]") -> "dict[str, int]":
    """The longest span of days from a person's first date to its last, over every person of two dates or more
    ("all") and over the persons of each band of their numbers of dates that holds `PARENT_LEAST_ROWS` of them (lane
    STATS-D): the writer keeps a twin person's dates within its band's, as the real table's persons keep theirs.

    A clinic table whose visits stop six years after a person's first (the model-utility battery's clinic visits)
    held no person past 6.0 years, but the writer drew each person's gaps against the calendar's span alone (twelve
    years there): its twins held persons followed 9.9 to 10.8 years, the tenth followed longest 6.0 to 6.1 against
    5.7 to 5.8, and a mixed model of the pressure over the years read the twin's spread about each person's line low.
    A span is a count of days between two dates of one person, no date; it stays in the inside record."""
    longest: "dict[str, int]" = {}
    counted: "dict[str, int]" = {}
    for key in by_person:
        ordered = sorted(by_person[key])
        if len(ordered) < 2:
            continue
        span = ordered[len(ordered) - 1][2] - ordered[0][2]
        band = f"{first_band_of(len(ordered))}"
        for name in ("all", band):
            longest[name] = max(longest[name], span) if name in longest else span
            counted[name] = (counted[name] if name in counted else 0) + 1
    return {name: longest[name] for name in sorted(longest) if name == "all" or counted[name] >= PARENT_LEAST_ROWS}


def _always_before(first_days: "list[int]", first_seconds: "list[int]", second_days: "list[int]",
                   second_seconds: "list[int]") -> bool:
    """Whether every row holding both dates holds the first at or before the second (and at least the floor's rows do)."""
    both = 0
    for row in range(len(first_days)):
        if first_days[row] == _ABSENT or second_days[row] == _ABSENT:
            continue
        clocked = first_seconds[row] >= 0 and second_seconds[row] >= 0
        if clocked:
            if _instant(first_days[row], first_seconds[row]) > _instant(second_days[row], second_seconds[row]):
                return False
        elif first_days[row] > second_days[row]:
            return False
        both += 1
    return both >= PARENT_LEAST_ROWS


def _days_nearly_before(first_days: "list[int]", second_days: "list[int]") -> bool:
    """Whether the first date's DAY is at or before the second's on all but at most `ORDER_EXCEPTIONS_SHARE` of the rows
    holding both, and on at least the floor's rows (`ORDERS_NEARLY`): an order the twin holds by the day. Read in one
    pass that stops once the breaks pass that share of every row (they can then pass no share of fewer), so two
    columns in no order cost a few rows, as `_always_before` stops at the first break."""
    both = 0
    broken = 0
    most = len(first_days) * ORDER_EXCEPTIONS_SHARE
    for row in range(len(first_days)):
        if first_days[row] == _ABSENT or second_days[row] == _ABSENT:
            continue
        both += 1
        if first_days[row] > second_days[row]:
            broken += 1
            if broken > most:
                return False
    return both >= PARENT_LEAST_ROWS and broken <= both * ORDER_EXCEPTIONS_SHARE


def _order_pairs(found: "dict[str, object]") -> "list[tuple[str, str, bool]]":
    """The zone's orders as (earlier, later, by the day): every order no real row breaks, held at the instant, then
    where `ORDERS_NEARLY` every order the real days nearly always keep (`orders_near`), held by the day."""
    out: "list[tuple[str, str, bool]]" = []
    for key, by_day in (("orders", False), ("orders_near", True)):
        if key not in found or (by_day and not ORDERS_NEARLY):
            continue
        listed = found[key]
        if not isinstance(listed, list):
            raise DatesError("The dates zone is damaged: its orderings are no list.")
        for pair in listed:
            if not isinstance(pair, list) or len(pair) != 2:
                raise DatesError("The dates zone is damaged: an ordering is no pair of columns.")
            out += [(_word(pair[0]), _word(pair[1]), by_day)]
    return out


def _orders_read(found: "dict[str, object]") -> "list[tuple[str, str, bool]]":
    """The zone's orders as `_order_pairs` gives them, a damaged pair passed over (as the ties and the stored durations
    read them)."""
    out: "list[tuple[str, str, bool]]" = []
    for key in ("orders", "orders_near") if ORDERS_NEARLY else ("orders",):
        for pair in typing.cast("list[list[object]]", found[key]) if key in found else []:
            if isinstance(pair, list) and len(pair) == 2:
                out += [(_word(pair[0]), _word(pair[1]), key == "orders_near")]
    return out


def _mixed_reading(cells: "list[str]", held: bool = False) -> "Reading | None":
    """The member that reads the most of a column's cells as dates where some cells do but not the column.

    Only a cell of four figures or more can be a date, and a member that reads none of its first `MIXED_TRIES`
    such cells is passed by, so a column of numbers or words costs little. The members whose cells are figures
    alone or two-figure years (`MIXED_SET_ASIDE`) are not read here: among other values, a number of eight
    figures is an amount or a code far more often than a day. At least `MIXED_LEAST` cells, and a share of the
    present ones of `MIXED_SHARE`, must read.

    ``held``: the description holds the column's dates in disguise (its block's remark,
    `taxonomy.REMARK_DATED_VALUES_HELD`, lane ZOO-Y): the product has already read those cells as dates, so every
    member is read, and a count read whole (`date_counts.counted_figures`) by the counting system its figures name
    (`HELD_COUNT_MEMBERS`): days from 1899-12-30, seconds or milliseconds from 1970. A count's epoch shifts its
    weekday by a fixed number of days, so the twin's made-up counts, written back under the same member, keep the
    real weekdays and times of day whatever epoch wrote them.
    """
    present = [cell for cell in cells if _bare(cell)]
    if held:
        counted: "dict[int, int]" = {}
        for cell in _spread_sample(present, SAMPLE):
            figures = date_counts.counted_figures(_bare(cell))
            if figures in HELD_COUNT_MEMBERS:
                counted[figures] = (counted[figures] if figures in counted else 0) + 1
        if counted:
            most = sorted((-counted[figures], figures) for figures in counted)[0]
            if -most[0] >= MIXED_LEAST:
                return Reading("count", HELD_COUNT_MEMBERS[most[1]])
    sample = [cell for cell in _spread_sample(present, SAMPLE) if _figure_count(cell) >= 4]
    if not sample:
        return None
    best, chosen = 0, ""
    for member in TEXT_MEMBERS:
        if member in MIXED_SET_ASIDE and not held:
            continue
        reading = Reading("text", member)
        found = 0
        for tried, cell in enumerate(sample):
            if tried >= MIXED_TRIES and found == 0:
                break
            found += 1 if moment_of(cell, reading) is not None else 0
        if found > best:
            best, chosen = found, member
    share = best / max(1, min(len(present), SAMPLE))
    if best < MIXED_LEAST or share < MIXED_SHARE:
        return None
    return Reading("text", chosen)


def _figure_count(cell: object) -> int:
    text = _text(cell)
    return sum(1 for character in text if character in _DIGITS)


def _mixed_columns(columns: "dict[str, list[str]]", skip: "set[str]",
                   cache: "dict[int, tuple[int, int, int]]", held: bool = False) -> "dict[str, object]":
    """Columns that hold some dates among other values: each one's census of those dates, so the twin makes them up.

    A label or text column whose values are mostly not dates may still hold dates (a result written as a date, an
    answer that is a day): its category table would hand the twin those real days as levels. The census here lets
    `rewrite_mixed` write each such cell of the twin as a made-up date in the column's own spelling, the weekday
    and clock kept, so no real day finer than the year leaves through it.
    """
    out: "dict[str, object]" = {}
    for name in columns:
        if name in skip:
            continue
        cells = [_text(cell) for cell in columns[name]]
        reading = _mixed_reading(cells, held)
        if reading is None:
            continue
        days: "list[int]" = []
        seconds: "list[int]" = []
        for cell in cells:
            found = _moment(cell, reading) if _bare(cell) else None
            if found is not None:
                days += [found[0]]
                seconds += [found[1]]
        rows = list(range(len(days)))
        out[name] = {"reading": {"kind": reading.kind, "member": reading.member}, "dates": len(days),
                     "calendar": _calendar(days, cache),
                     "clock": _clock_entry(days, seconds, rows, {}) if any(second >= 0 for second in seconds) else None,
                     "spellings": _spellings(_dated_cells(cells, reading), reading),
                     "presence": [PER, 0]}
        if held:
            out[name]["held"] = True  # type: ignore[index]
    return out


def _dated_cells(cells: "list[str]", reading: Reading) -> "list[str]":
    return [cell for cell in cells if _bare(cell) and moment_of(cell, reading) is not None]


@dataclasses.dataclass
class Census:
    """What the zone keeps of a table read a column at a time (`take_column`), before `zone_of` builds the zone.

    THE MEMORY (lane IN-8, plan P4-D502): a column is read once and let go.
    Kept: each date column's days and seconds, every number held once a
    value (`_shared`: a list of a row's pointers, eight bytes a row, the
    values a few thousand objects); each label column of two to ten words,
    its cells held once a word the same way; the person column's keys once
    a key; and each column's spellings and dates among other values as
    their small entries. Never a column of numbers or of free text, so the
    zone of a table of 2,000,000 rows holds about 16 bytes a row a date
    column and 8 a label column, not the table.
    """

    person: str
    declared: "dict[str, str]"
    skip: "tuple[str, ...]"
    declared_only: bool = False
    rows: int = -1
    names: "list[str]" = dataclasses.field(default_factory=list)
    read: "dict[str, Reading]" = dataclasses.field(default_factory=dict)
    days_of: "dict[str, list[int]]" = dataclasses.field(default_factory=dict)
    seconds_of: "dict[str, list[int]]" = dataclasses.field(default_factory=dict)
    # Each date column written with offsets from UTC, its offset a row in seconds (lane CLOCK-1: a stored count of
    # calendar days is read on the days as written, not on the instants' days); a column with none keeps no list.
    offsets_of: "dict[str, list[int]]" = dataclasses.field(default_factory=dict)
    spelled: "dict[str, dict[str, object]]" = dataclasses.field(default_factory=dict)
    # Each label column of two to ten words a byte a row (lane WIDE-3, `CensusWords`), read by `_label_words`.
    labels: "dict[str, CensusWords | list[str]]" = dataclasses.field(default_factory=dict)
    mixed: "dict[str, object]" = dataclasses.field(default_factory=dict)
    keys: "list[str] | None" = None
    # ...and each row's person as every floor of the record counts people (`cli._people_of`), read by the floors here
    # beside the keys: the rows any of the patient's numbers joins are one person's (plan P4-D769).
    people: "list[int] | None" = None
    cache: "dict[int, tuple[int, int, int]]" = dataclasses.field(default_factory=dict)
    # The columns whose dates in disguise the description holds (lane ZOO-Y): read for them among other values with
    # every member (`_mixed_reading`'s ``held``), so the twin makes them up where the description's twin is blank.
    held: "tuple[str, ...]" = ()
    # THE HELD DATE COLUMNS (lane DATES): each column the description holds as record numbers whose cells it reads as
    # dates, stamps, counted dates or four-figure years, with that reading (`held_dates_of`); each two-figure one's
    # century (the first year of the window the person chose); the description's floor of people; and, read here, each
    # birth column's days a row (`birth_days`, never kept in the zone: `zone_of` keeps their years alone) and the held
    # columns read as every date column is (`held_dated`).
    held_readings: "dict[str, Reading]" = dataclasses.field(default_factory=dict)
    centuries: "dict[str, int]" = dataclasses.field(default_factory=dict)
    floor: int = parsing.DEFAULT_SMALL_CELL_FLOOR
    birth_days: "dict[str, list[int]]" = dataclasses.field(default_factory=dict)
    birth_seconds: "dict[str, list[int]]" = dataclasses.field(default_factory=dict)
    birth_spelled: "dict[str, dict[str, object] | None]" = dataclasses.field(default_factory=dict)
    held_dated: "list[str]" = dataclasses.field(default_factory=list)
    # ...and each column named as an age, its whole years a row (`_ages_read`), read where a held date column stands,
    # so a birth can be tied to the age its row writes (`_age_tie`).
    ages_of: "dict[str, list[int]]" = dataclasses.field(default_factory=dict)
    # ...and the date columns some of whose cells the description reads as no date (`partial_candidates`): each one's
    # cells known to the month alone, read here (`_month_only_of`), their year and month a row (`months_only`).
    partial_candidates: "tuple[str, ...]" = ()
    months_only: "dict[str, dict[str, object]]" = dataclasses.field(default_factory=dict)
    # ...and the spellings the person declared to mean nothing (`--missing-value`, the run's
    # `taxonomy.Settings.declared_missing_values`), so the floor's census of people reads a person cell as the key
    # rule does (`profile.subject_keys`'s ``absent``): a declared spelling names nobody (`_census_holder`).
    absent: "tuple[str, ...]" = ()
    # THE LEVEL OF EACH DATE (lane DATES, plan P4-D640; `inside_levels`). `drawn_in`: the date columns in the order the
    # zone draws them, where their levels decide it (none: the table's order). A census of one line a patient or a stay
    # says so (`of_units`: its timeline is read whatever the lines a person holds, its distances drawn between two real
    # ones, `_between`), and names the columns its writer is handed, the first and the last date of the unit's rows
    # (`given`, each -1 a first date, 1 a last one).
    drawn_in: "tuple[str, ...]" = ()
    given: "dict[str, int]" = dataclasses.field(default_factory=dict)
    of_units: bool = False
    # ...and, for a date column written in several spellings, a number a row for the cell's text (`_texts_numbered`),
    # which tells whether the rows of a patient write its one date alike.
    texts_of: "dict[str, bytes]" = dataclasses.field(default_factory=dict)
    # ...and the date columns the patient layer holds whole (lane FEW, plan P4-D700): the description publishes no fact
    # of them but their name, so each is read here under the reading its rows' description gave it, and kept only where
    # the floor's people hold a date in it (`_held_by_the_layer`).
    layer_held: "tuple[str, ...]" = ()


def census(person: str = "", readings: "dict[str, str] | None" = None, skip: "tuple[str, ...]" = (),
           declared_only: bool = False, held: "tuple[str, ...]" = (),
           held_readings: "dict[str, Reading] | None" = None, centuries: "dict[str, int] | None" = None,
           floor: int = parsing.DEFAULT_SMALL_CELL_FLOOR, partial: "tuple[str, ...]" = (),
           absent: "tuple[str, ...]" = (), layer_held: "tuple[str, ...]" = (),
           people: "list[int] | None" = None) -> Census:
    """An empty census: `build_zone`'s arguments but the columns, which `take_column` hands in one at a time.

    ``held`` names the columns whose dates in disguise the description holds (`Census.held`); ``held_readings``
    the held date columns with their readings, ``centuries`` a two-figure one's window and ``floor`` the
    description's floor of people (`Census.held_readings`, lane DATES); ``absent`` the spellings the person declared
    to mean nothing (`Census.absent`); ``layer_held`` the date columns the patient layer holds whole
    (`Census.layer_held`, lane FEW); ``people`` each row's person where the patient has more numbers than the person
    column's (`Census.people`, plan P4-D769)."""
    return Census(person, dict(readings) if readings is not None else {}, tuple(skip), declared_only,
                  held=tuple(held), held_readings=dict(held_readings) if held_readings is not None else {},
                  centuries=dict(centuries) if centuries is not None else {}, floor=floor,
                  partial_candidates=tuple(partial), absent=tuple(absent), layer_held=tuple(layer_held), people=people)


def _shared_texts(cells: "list[str]") -> "list[str]":
    """The cells, each value held by one text object (a list of pointers, eight bytes a row)."""
    held: "dict[str, str]" = {}
    out: "list[str]" = []
    for cell in cells:
        text = _text(cell)
        if text not in held:
            held[text] = text
        out += [held[text]]
    return out


def _shared_numbers(values: "list[int]") -> "list[int]":
    """The whole numbers, each value held by one object (a list of pointers, eight bytes a row)."""
    held: "dict[int, int]" = {}
    out: "list[int]" = []
    for value in values:
        if value not in held:
            held[value] = value
        out += [held[value]]
    return out


@dataclasses.dataclass(frozen=True)
class CensusWords:
    """A census column of two to ten words held a byte a row (lane WIDE-3): each row's code (`codes`) into its
    different bare spellings (`spellings`, in the order first met). The zone reads a label's cell by its bare spelling
    alone (`_bare`), so `_label_words` gives back what it read of the texts, and the zone is the as-built one, bit for
    bit; a column costs a byte a row of the whole table, where a pointer a row held it before (8 bytes)."""

    codes: bytes
    spellings: "tuple[str, ...]"


def census_words(cells: "list[str]") -> "CensusWords | list[str]":
    """A column of few words held as `CensusWords`, or its cells each held once (`_shared_texts`) where it holds more
    than 256 different bare spellings (never, for a column `_is_label` admits). Raises TypeError for a cell that is not
    text."""
    code_of: "dict[str, int]" = {}
    spellings: "list[str]" = []
    codes: "list[int]" = []
    for cell in cells:
        bare = _bare(cell)
        if bare not in code_of:
            if len(spellings) >= 256:
                return _shared_texts(cells)
            code_of[bare] = len(spellings)
            spellings += [bare]
        codes += [code_of[bare]]
    return CensusWords(bytes(codes), tuple(spellings))


def _label_words(labels: "dict[str, CensusWords | list[str]]", name: str, rows: "list[int]") -> "list[str]":
    """A census label's bare spelling at each of `rows`: held (`CensusWords`) or as texts."""
    held = labels[name]
    if isinstance(held, list):
        return [_bare(held[row]) for row in rows]
    spellings, codes = held.spellings, held.codes
    return [spellings[codes[row]] for row in rows]


def _label_word(held: "CensusWords | list[str]", row: int) -> str:
    """A census label's bare spelling at one row: held (`CensusWords`) or as texts."""
    if isinstance(held, list):
        return _bare(held[row])
    return held.spellings[held.codes[row]]


def _is_label(cells: "list[str]") -> bool:
    """Whether a column holds two to ten different words: a column a date's clock or gap may depend on."""
    seen: "set[str]" = set()
    for cell in cells:
        word = _bare(cell)
        if word and word not in seen:
            seen = seen | {word}
            if len(seen) > PARENT_LEVELS:
                break
    return 2 <= len(seen) <= PARENT_LEVELS


def _texts_numbered(cells: "list[str]") -> bytes:
    """A number under 251 for each cell's text, a byte a row: two rows that write one date alike hold the same, two that
    write it in two forms another each. No text is kept."""
    return bytes([(31 * sum(bytes(bare, "utf-8")) + len(bare)) % 251 for bare in [_bare(cell) for cell in cells]])


def take_column(gathered: Census, name: str, cells: "list[str]") -> None:
    """Read one column into the census, in the table's order; nothing of it is kept but what the zone reads.

    The same reading as `build_zone`'s of the whole table: a date column
    (one member reads 95 per cent of its present cells, or the person's
    declared member; with `declared_only`, a column the readings name and
    no other) keeps its days, its times of day in ticks and its spellings;
    any other column but the person's and the skipped is a label of two to
    ten words or not, and holds dates among other values or not.
    """
    if gathered.rows < 0:
        gathered.rows = len(cells)
    gathered.names += [name]
    if name == gathered.person:
        gathered.keys = _shared_texts(parsing.cells_that_name(cells, gathered.absent))
        return
    # A HELD DATE COLUMN (lane DATES): a birth's days kept for `zone_of`, which keeps their years alone; any other held
    # column of dates read below as every date column is, under the reading its description gives it.
    if gathered.held_readings and _named_an_age(name):
        read_ages = _ages_read(cells)
        if read_ages is not None:
            gathered.ages_of[name] = read_ages
    if MONTH_ONLY_DATES_KEPT and name in gathered.partial_candidates and name not in gathered.skip:
        found_months = _month_only_of(cells)
        if found_months is not None:
            gathered.months_only[name] = found_months
    taken = _take_held(gathered, name, cells) if name in gathered.held_readings else ""
    if taken == _TAKEN_BIRTH:
        return
    if name in gathered.skip and taken != _TAKEN_DATED:
        return
    texts = [_text(cell) for cell in cells]
    reading: "Reading | None" = None
    if taken == _TAKEN_DATED:
        reading = gathered.held_readings[name]
    elif not gathered.declared_only or name in gathered.declared:
        reading = reading_of(texts, gathered.declared[name] if name in gathered.declared else "")
    if reading is not None:
        days: "list[int]" = []
        seconds: "list[int]" = []
        offsets: "list[int]" = []
        # A held column's placeholder day (1 January 1900, written for no value) is no date of its calendar.
        placeholders = _PLACEHOLDER_DAYS if taken == _TAKEN_DATED else frozenset()
        for cell in texts:
            # ...each cell's instant as `_moment` reads it, and the offset it writes (kept for a column that writes one).
            wall = _wall_of(cell, reading)
            if wall is None or wall[0] in placeholders:
                days += [_ABSENT]
                seconds += [-1]
                offsets += [0]
                continue
            day, tick, offset = wall
            offsets += [offset]
            if tick < 0 or offset == 0:
                days += [day]
                seconds += [tick]
            else:
                instant = day * DAY_TICKS + tick - offset * TICKS
                days += [instant // DAY_TICKS]
                seconds += [instant % DAY_TICKS]
        if not all(day == _ABSENT for day in days):
            gathered.read[name] = reading
            gathered.days_of[name] = _shared_numbers(days)
            gathered.seconds_of[name] = _shared_numbers(seconds)
            spelled = _spellings(texts, reading)
            gathered.spelled[name] = spelled
            if gathered.person and "text" in spelled and len(typing.cast("list[object]", spelled["text"])) > 1:
                gathered.texts_of[name] = _texts_numbered(texts)
            if [offset for offset in offsets if offset != 0]:
                gathered.offsets_of[name] = _shared_numbers(offsets)
            if taken == _TAKEN_DATED:
                gathered.held_dated += [name]
            return
    if taken == _TAKEN_DATED:
        return
    if _is_label(cells):
        gathered.labels[name] = census_words(cells)
    found_mixed = _mixed_columns({name: texts}, set(), gathered.cache, name in gathered.held)
    if name in found_mixed:
        gathered.mixed[name] = found_mixed[name]


# What `_take_held` made of a held date column: a birth (its days kept apart), a column read as every date column is,
# or nothing (skipped as before).
_TAKEN_BIRTH = "birth"
_TAKEN_DATED = "dated"


def name_words(name: str) -> "list[str]":
    """A column's name cut into small words: at every character that is no ASCII letter, and before a capital that
    follows a small letter (`dateOfBirth` -> date, of, birth), each word in small letters. Raises TypeError for a name
    that is not text; no I/O."""
    if not isinstance(name, str):
        raise TypeError("internal check: a column's name is text")
    words: "list[str]" = []
    word = ""
    for character in name:
        upper = "A" <= character <= "Z"
        lower = "a" <= character <= "z"
        if not upper and not lower:
            if word:
                words += [word]
            word = ""
            continue
        if upper and word and "a" <= word[len(word) - 1] <= "z":
            words += [word]
            word = ""
        word += chr(ord(character) + 32) if upper else character
    if word:
        words += [word]
    return words


def _run_together(words: "list[str]") -> str:
    """The words written one after another with nothing between them."""
    out = ""
    for word in words:
        out += word
    return out


def names_births(name: str) -> bool:
    """Whether a column's name says it holds births: one of its words, or all of them run together, is a word of
    `BIRTH_WORDS` (`dob`, `date_of_birth`, `DateOfBirth`, `birth_year`, `yob`). Raises TypeError for a name that is
    not text; no I/O."""
    words = name_words(name)
    for word in words:
        if word in BIRTH_WORDS:
            return True
    return _run_together(words) in BIRTH_WORDS


# The words of a name that, beside a word of births, say a column holds years of birth alone (`names_birth_years`).
BIRTH_YEAR_WORDS = frozenset(("year", "years", "yr", "yob", "birthyear"))


def names_birth_years(name: str) -> bool:
    """Whether a column's name says it holds YEARS of birth (`birth_year`, `yob`, `YearOfBirth`): it names births
    (`names_births`) and one of its words, or all of them run together, is a word of `BIRTH_YEAR_WORDS`. A ZIP code
    that lost its nought reads as a year, so cells alone never make a column of years (lane DATES). Raises TypeError
    for a name that is not text; no I/O."""
    if not names_births(name):
        return False
    words = name_words(name)
    for word in words:
        if word in BIRTH_YEAR_WORDS:
            return True
    return _run_together(words) in BIRTH_YEAR_WORDS


def _a_birth(name: str) -> bool:
    """`names_births`, the census's own reading of a held column's name."""
    return names_births(name)


def _year_of_cell(cell: str) -> "int | None":
    """The year a cell of four figures alone names (spaces around it aside), between `FIRST_YEAR_READ` and
    `LAST_YEAR_READ`; None for any other cell. Raises nothing; no I/O."""
    text = _bare(cell)
    if len(text) != 4:
        return None
    for character in text:
        if character not in _DIGITS:
            return None
    year = int(text)
    return year if FIRST_YEAR_READ <= year <= LAST_YEAR_READ else None


def _in_century(day: int, first: int, cache: "dict[int, tuple[int, int, int]]") -> int:
    """A day read from a two-figure year moved into the person's window of a hundred years from ``first`` (the year
    whose last two figures the cell writes); its month and day kept (29 February to the 28th in a common year)."""
    year, month, date = _civil(day, cache)
    moved = first + ((year % 100 - first % 100) % 100)
    return parsing.days_from_civil(moved, month, min(date, _days_in(moved, month)))


def _placeholder_days() -> "frozenset[int]":
    """The days the product reads as written for no value (`parsing.CALENDAR_PLACEHOLDERS`: 1 January 1900, 31
    December 9999), as day numbers."""
    found: "list[int]" = []
    for day in parsing.calendar_placeholders():
        found += [parsing.days_from_civil(int(day[0:4]), int(day[5:7]), int(day[8:10]))]
    return frozenset(found)


# The placeholder days as day numbers, worked out once.
_PLACEHOLDER_DAYS = _placeholder_days()


def _held_moments(texts: "list[str]", reading: Reading, century: int,
                  cache: "dict[int, tuple[int, int, int]]") -> "tuple[list[int], list[int]]":
    """A held date column's day and time of day a row under its reading (`_ABSENT` and -1 where a cell names none): a
    column of four-figure years at the first of January of each, a two-figure year in its window (``century``, its
    first year; 0 for none). A placeholder day (`_placeholder_days`: a cell written for no value, 1 January 1900) names
    none: it never counts as a birth, never makes a column a birth by its year, and its cell stays as written."""
    placeholders = _PLACEHOLDER_DAYS
    days: "list[int]" = []
    seconds: "list[int]" = []
    items = parsing.layout_items(reading.member) if reading.kind == LAYOUT_READING else None
    for cell in texts:
        if reading.kind == YEAR_READING:
            year = _year_of_cell(cell)
            days += [parsing.days_from_civil(year, 1, 1) if year is not None else _ABSENT]
            seconds += [-1]
            continue
        if reading.kind == LAYOUT_READING:
            found_layout = parsing.layout_reading(cell, items) if items is not None and _bare(cell) else None
            canonical = found_layout[0] if found_layout is not None else ""
            day = (parsing.days_from_civil(int(canonical[0:4]), int(canonical[5:7]), int(canonical[8:10]))
                   if len(canonical) >= 10 else _ABSENT)
            days += [_ABSENT if day in placeholders else day]
            seconds += [-1]
            continue
        found = _moment(cell, reading) if _bare(cell) else None
        if found is None or found[0] in placeholders:
            days += [_ABSENT]
            seconds += [-1]
            continue
        days += [_in_century(found[0], century, cache) if century else found[0]]
        seconds += [found[1]]
    return days, seconds


def _take_held(gathered: Census, name: str, cells: "list[str]") -> str:
    """A held date column read into the census (lane DATES): `_TAKEN_BIRTH`, `_TAKEN_DATED` or ''.

    A BIRTH -- a column whose name says births (`names_births`), a column of four-figure years, or one any of whose dates
    falls in a year that shows an age of 90 or more in this release's reference year -- has its days kept for
    `zone_of` (its years alone reach the zone) where `BIRTH_YEARS_KEPT`; any other held column of dates is read as
    every date column is where `HELD_DATES_ON_THE_CALENDAR` (a column of two-figure years whose century the person
    chose is not: the zone reads no such window). '' where its switch is off or no cell reads: the column is
    skipped as before, its twin the description's own.
    """
    from synthtwin import taxonomy

    reading = gathered.held_readings[name]
    century = gathered.centuries[name] if name in gathered.centuries else 0
    texts = [_text(cell) for cell in cells]
    days, seconds = _held_moments(texts, reading, century, gathered.cache)
    cut_day = parsing.days_from_civil(taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR) + 1, 1, 1)
    read = False
    early = False
    for day in days:
        if day != _ABSENT:
            read = True
            if day < cut_day:
                early = True
                break
    if not read:
        return ""
    if _a_birth(name) or reading.kind == YEAR_READING or early:
        if not BIRTH_YEARS_KEPT:
            return ""
        gathered.birth_days[name] = _shared_numbers(days)
        gathered.birth_seconds[name] = _shared_numbers(seconds)
        gathered.birth_spelled[name] = _spellings(texts, reading) if reading.kind in ("text", "count") else None
        return _TAKEN_BIRTH
    if not HELD_DATES_ON_THE_CALENDAR or century or reading.kind not in ("text", "count"):
        return ""
    return _TAKEN_DATED


def _floored_years(counts: "dict[int, int]", floor: int) -> "list[list[int]]":
    """A birth column's years pooled into blocks each held by at least ``floor`` people (lane DATES).

    ``counts`` holds each year's people, every year at or before the cut already counted under the cut year (the
    cohort of age 90 or more). Walked from the oldest year, the years join one block until it holds the floor, and a
    new block begins; a last block short of the floor joins the block before it. Each block is `[first year, last
    year, people]`. None at all where every year together holds fewer than the floor: such a column is skipped. A
    fixed function of the two; raises nothing; no I/O.
    """
    blocks: "list[list[int]]" = []
    current: "list[int] | None" = None
    for year in sorted(counts):
        if counts[year] <= 0:
            continue
        current = [year, year, counts[year]] if current is None else [current[0], year, current[2] + counts[year]]
        if current[2] >= floor:
            blocks += [current]
            current = None
    if current is not None:
        if not blocks:
            return []
        last = blocks[len(blocks) - 1]
        blocks[len(blocks) - 1] = [last[0], current[1], last[2] + current[2]]
    return blocks


# THE AGE A ROW WRITES BESIDE ITS BIRTH (lane DATES). A table holding a birth date and an age column computed from it
# (an age at the extract, or at the row's admission) writes the two in agreement on every real row; drawn apart, the
# twin's ages and births disagreed on 95 per cent of rows (the health data zoo's `patients` and `safe_harbor`). A
# birth column is tied to an age column where the real rows agree on `AGE_TIE_SHARE` of the rows holding both: the
# birth year plus the age is one year (or the year before it: a birthday later in the year than the day the ages
# were counted on), or the whole years from the birth to a date column of the row are the age. The twin then writes
# each person's birth from the age its row writes -- the relations zone's own twin age, which carries the age's
# relations to the other columns -- and the cohort of 90 or more for a top-coded age.
AGE_TIE_SHARE = 950
# An age from here on says nothing of the day of birth (`days_born`): one year stands for all of them.
AGE_SAID_WHOLE = 90
_AGE_TOP = -2
_AGE_NONE = -1
_AGE_MOST = 130


def _named_an_age(name: str) -> bool:
    """Whether a column's name says it holds an age (`taxonomy.named_as_an_age`, not a measurement's name)."""
    from synthtwin import taxonomy

    return bool(taxonomy.named_as_an_age(name) and not taxonomy.named_as_a_measurement(name))


def _ages_read(cells: "list[str]") -> "list[int] | None":
    """A column's whole years a row: a cell of one to three figures (0 to `_AGE_MOST`), `_AGE_TOP` for a top code
    (figures and `+`, `90+`), `_AGE_NONE` otherwise; None where fewer than nine in ten present cells read so."""
    out: "list[int]" = []
    present = 0
    read = 0
    for cell in cells:
        text = _bare(cell)
        if not text:
            out += [_AGE_NONE]
            continue
        present += 1
        figures = text[: len(text) - 1] if text[len(text) - 1:] == "+" else text
        if 1 <= len(figures) <= 3 and all(character in _DIGITS for character in figures):
            value = int(figures)
            if value <= _AGE_MOST:
                read += 1
                out += [_AGE_TOP if figures != text else value]
                continue
        out += [_AGE_NONE]
    if present == 0 or read * 10 < present * 9:
        return None
    return _shared_numbers(out)


def _whole_years(born: int, at: int, cache: "dict[int, tuple[int, int, int]]") -> int:
    """The whole years from the day ``born`` to the day ``at`` (an age on that day)."""
    born_year, born_month, born_date = _civil(born, cache)
    at_year, at_month, at_date = _civil(at, cache)
    return at_year - born_year - (1 if (at_month, at_date) < (born_month, born_date) else 0)


def _age_tie(gathered: Census, days: "list[int]", order: "list[str]") -> "dict[str, object] | None":
    """The age column a birth column is tied to, and how (lane DATES; `AGE_TIE_SHARE`): `{"column", "year", "late"}`
    where the birth year plus the age is `year` or the year before it (`late`, per million, the share of those), or
    `{"column", "event"}` where the whole years from the birth to the date column `event` of the row are the age. The
    first age column in the table's order that agrees so; None where none does."""
    cache = gathered.cache
    for name in gathered.names:
        if name not in gathered.ages_of:
            continue
        ages = gathered.ages_of[name]
        sums: "dict[int, int]" = {}
        pairs = 0
        for row in range(min(len(days), len(ages))):
            if days[row] == _ABSENT or ages[row] < 0:
                continue
            pairs += 1
            total = _civil(days[row], cache)[0] + ages[row]
            sums[total] = (sums[total] if total in sums else 0) + 1
        if pairs < PARENT_LEAST_ROWS:
            continue
        best, year = -1, 0
        for total in sorted(sums):
            both = sums[total] + (sums[total - 1] if total - 1 in sums else 0)
            if both > best:
                best, year = both, total
        common: "dict[str, object] | None" = None
        if best * 1000 >= AGE_TIE_SHARE * pairs:
            late = sums[year - 1] if year - 1 in sums else 0
            common = {"column": name, "year": year, "late": (late * PER) // best}
        # AN AGE AT AN EVENT OF THE ROW FIRST (release 40e's outside review, item 3): where every event falls in one
        # year, the birth year and the age add up to it as well, and the common year was taken first, so the twin's
        # birth missed the age at its own visit on a quarter of the rows; the event's tie is the closer one.
        for event in order:
            moments = gathered.days_of[event]
            met = 0
            held = 0
            for row in range(min(len(days), len(ages), len(moments))):
                if days[row] == _ABSENT or ages[row] < 0 or moments[row] == _ABSENT:
                    continue
                held += 1
                met += 1 if _whole_years(days[row], moments[row], cache) == ages[row] else 0
            if held >= PARENT_LEAST_ROWS and met * 1000 >= AGE_TIE_SHARE * held:
                return {"column": name, "event": event}
        if common is not None:
            return common
    return None


def ages_beside(gathered: Census, names: "list[str]", events: "list[str]", rows_used: "list[int]",
                sources: "list[TieSource]") -> "list[dict[str, object]]":
    """The number that writes the whole years from each date of `names` (a date of the patient) to a date of `events` (one
    of the row) -- an age at an admission beside a birth -- on `AGE_TIE_SHARE` of the rows holding all three: a rule a
    date, `{"column", "from", "to"}`, the first number and the first event of the table's order that agree so. Read on
    the ties' rows (`rows_used`, `sources`, as `tie_chains` reads them), a number that misses on the first few hundred
    spread over them left there. A fixed function of its inputs."""
    screen = _spread_places(len(rows_used), DURATION_SCREEN)
    out: "list[dict[str, object]]" = []
    for name in names:
        found = ""
        for source in sources:
            if found or source.kind != "number" or source.name in gathered.days_of:
                continue
            for event in events:
                if not found and _years_agree(gathered, name, event, rows_used, source, screen, 900) and _years_agree(
                        gathered, name, event, rows_used, source, list(range(len(rows_used))), AGE_TIE_SHARE):
                    found = source.name
                    out += [{"column": found, "from": name, "to": event}]
    return out


def _years_agree(gathered: Census, name: str, event: str, rows_used: "list[int]", source: "TieSource",
                 places: "list[int]", share: int) -> bool:
    """Whether a number is the whole years from one date to another on ``share`` thousandths of the `places` of the ties'
    rows that hold all three (`PARENT_LEAST_ROWS` of them, `DURATION_LEAST_VALUES` different numbers)."""
    held = met = 0
    different: "set[float]" = set()
    born, at = gathered.days_of[name], gathered.days_of[event]
    for place, value in zip(places, _source_values(source, places)):
        row = rows_used[place]
        if value is None or born[row] == _ABSENT or at[row] == _ABSENT:
            continue
        held += 1
        if value == _whole_years(born[row], at[row], gathered.cache):
            met += 1
            different = different if value in different or len(different) >= DURATION_LEAST_VALUES else different | {value}
    return held >= PARENT_LEAST_ROWS and met * 1000 >= share * held and len(different) >= DURATION_LEAST_VALUES


def _same_days(first: "list[int]", second: "list[int]") -> bool:
    """Whether two columns name the same day on every row both hold a date, and at least `PARENT_LEAST_ROWS` do."""
    both = 0
    for row in range(min(len(first), len(second))):
        if first[row] == _ABSENT or second[row] == _ABSENT:
            continue
        if first[row] != second[row]:
            return False
        both += 1
    return both >= PARENT_LEAST_ROWS


def _birth_entry(gathered: Census, name: str, owners: "list[int] | None", order: "list[str]",
                 earlier: "list[str]", whose: "list[int] | None" = None) -> "dict[str, object] | None":
    """A birth column's part of the zone (lane DATES): its YEARS alone, pooled and floored, and how it is written.

    Each person's (each row's, where no person column repeats) first present day gives its year; a year at or before
    the cut (`taxonomy.year_cutoff` of the release's reference year) is counted as the cut year; the years are pooled
    into blocks each held by the floor of people (`_floored_years`). Kept beside them: the reading, the century of a
    two-figure year, the rows, present rows, persons holding one and persons in all, whether each person's cells name
    one day (`one_a_person`), the date columns of the zone it never follows on a row (`before`), an earlier birth
    column naming the same day on every row both hold (`same_as`), and the census of its spellings. NO DAY AND NO
    MONTH OF ANY BIRTH IS KEPT. None where its people together are fewer than the floor. ``whose``: each row's person to
    the floor where no person has two rows (``owners`` None): the rows without a number are one unknown person's (plan P4-D775).
    """
    from synthtwin import taxonomy

    days = gathered.birth_days[name]
    seconds = gathered.birth_seconds[name]
    cut = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
    first_day: "dict[int, int]" = {}
    split: "dict[int, int]" = {}
    every: "dict[int, int]" = {}
    # Each year's rows, and each year's people (each (person, year) once; a row its own where no person column repeats).
    rows_of: "dict[int, int]" = {}
    held_by: "dict[tuple[int, int], int]" = {}
    people_of: "dict[int, int]" = {}
    present = 0
    for row in range(len(days)):
        unit = owners[row] if owners is not None else row
        if owners is not None:
            every[unit] = 1
        day = days[row]
        if day == _ABSENT:
            continue
        present += 1
        year = max(_civil(day, gathered.cache)[0], cut)
        rows_of[year] = (rows_of[year] if year in rows_of else 0) + 1
        holder = whose[row] if whose is not None else unit
        if (holder, year) not in held_by:
            held_by[(holder, year)] = 1
            people_of[year] = (people_of[year] if year in people_of else 0) + 1
        if unit not in first_day:
            first_day[unit] = day
        elif first_day[unit] != day:
            split[unit] = 1
    held_by = {}
    if not first_day:
        return None
    one = owners is not None and (len(first_day) - len(split)) * 1000 >= ONE_A_PERSON_SHARE * len(first_day)
    # THE FLOOR IN PEOPLE, THE WEIGHTS IN WHAT THE TWIN DRAWS ONE OF: blocks each held by the floor's people (a year's
    # persons, each counted once; its rows where no person column repeats), each block weighing its persons' first
    # births where the twin draws one birth a person, else its rows, the twin then drawing one a row. Measured on the
    # health data zoo's registry of persons' details at 20,000 rows: the names column declared as the person (1,600
    # names, each several persons' births), the years counted once a name gave 1,600 draws' worth of years, and the
    # twin's 20,000 births drawn from them missed the real years by a chi-square of 994 on 68 years (70 drawn from rows).
    counts: "dict[int, int]" = {}
    if one:
        for unit in first_day:
            year = max(_civil(first_day[unit], gathered.cache)[0], cut)
            counts[year] = (counts[year] if year in counts else 0) + 1
    blocks = _floored_years(people_of, gathered.floor)
    if not blocks:
        return None
    weights = counts if one else rows_of
    blocks = [[first, last, sum(weights[year] for year in weights if first <= year <= last)]
              for first, last, _people in blocks]
    before = [other for other in order
              if _always_before(days, seconds, gathered.days_of[other], gathered.seconds_of[other])]
    same_as = ""
    for other in earlier:
        if _same_days(days, gathered.birth_days[other]):
            same_as = other
            break
    reading = gathered.held_readings[name]
    built: "dict[str, object]" = {"reading": {"kind": reading.kind, "member": reading.member},
                                  "century": gathered.centuries[name] if name in gathered.centuries else 0,
                                  "rows": len(days), "present": present, "persons": len(first_day),
                                  "persons_all": len(every) if owners is not None else len(days), "one_a_person": one,
                                  "cut": cut, "years": blocks, "before": before, "same_as": same_as,
                                  "spellings": gathered.birth_spelled[name]}
    tie = _age_tie(gathered, days, order) if BIRTH_AGE_TIED else None
    if tie is not None:
        built["age"] = tie
    return built


def build_zone(columns: "dict[str, list[str]]", person: str = "", readings: "dict[str, str] | None" = None,
               skip: "tuple[str, ...]" = (), declared_only: bool = False,
               held: "tuple[str, ...]" = (), held_readings: "dict[str, Reading] | None" = None,
               centuries: "dict[str, int] | None" = None,
               floor: int = parsing.DEFAULT_SMALL_CELL_FLOOR,
               absent: "tuple[str, ...]" = ()) -> "dict[str, object]":
    """The dates zone of a table's inside record: a census a date column, its chain, and the timeline.

    `columns` maps each column's name to its cells as read; `person` names
    the column that names the person (the person's answer); `readings`
    the reading the product or the person gave a column (a member of
    `TEXT_MEMBERS` or of `date_counts.MEMBERS`: a column of counts is a date
    column only where it is declared); `skip` the columns never read as
    dates (record numbers). A column reads as dates where one member reads
    95 per cent of its present cells. `declared_only`: the columns
    `readings` names are the table's date columns and no other is (the
    profile step's established reading, `--day-first` and the person's
    answers in it: a column the description reads otherwise is never read
    again here, and one it reads day first is never read month first).
    The columns are taken one at a time (`take_column`), as the profile
    hook takes them from a table read in groups, so the zone is the same
    whichever way it is built. ``held`` names the columns whose dates in
    disguise the description holds (`Census.held`, `fill_held`);
    ``held_readings``, ``centuries`` and ``floor`` the held date columns
    with their readings, a two-figure one's window and the description's
    floor of people (`Census.held_readings`, lane DATES); ``absent`` the
    spellings the person declared to mean nothing (`Census.absent`).
    """
    gathered = census(person, readings, skip, declared_only, held, held_readings, centuries, floor, absent=absent)
    for name in columns:
        take_column(gathered, name, columns[name])
    return zone_of(gathered)


def _persons_by_the_key_rule(keys: "list[str]", nobody: "frozenset[str]" = frozenset(),
                             people: "list[int] | None" = None) -> "list[int]":
    """Each row's person as the key rule reads its person cell (`_census_holder`), a number a person: the spellings of
    one key one person, every row naming nobody one unknown person. The rule is asked once a different cell. ``people``,
    where given, says it already (`Census.people`). A fixed function of its input; no I/O."""
    if people is not None:
        return people
    holder_of: "dict[str, int]" = {}
    numbers: "dict[str, int]" = {}
    out: "list[int]" = []
    for cell in keys:
        if cell not in holder_of:
            holder = _census_holder(_bare(cell), nobody)
            if holder not in numbers:
                numbers[holder] = len(numbers)
            holder_of[cell] = numbers[holder]
        out += [holder_of[cell]]
    return out


def _whose_rows(gathered: Census, nobody: "frozenset[str]" = frozenset()) -> "list[int] | None":
    """Each row's person to every floor of people of this zone (plan P4-D775): what the record's one rule says (`Census.people`),
    else the person column's keys by the key rule; None where neither stands, each row then a person of its own."""
    if gathered.people is not None:
        return gathered.people
    return _persons_by_the_key_rule(gathered.keys, nobody) if gathered.keys is not None else None


def _held_by_the_layer(gathered: Census, nobody: "frozenset[str]") -> "dict[str, int]":
    """Of the date columns the patient layer holds whole (`Census.layer_held`), each one the zone keeps and how many
    rows it is written on (lane FEW, plan P4-D700).

    THE FLOOR IS READ HERE. The description says nothing of such a column, so no published count shows how many people
    hold a date in it: one with a date of fewer people than the description's floor is not kept, and its twin column
    stays blank as before; one that fewer people than the floor leave blank on every row is written on every row, so no
    number of blank rows tells of them. People are counted as the key rule reads them (`_persons_by_the_key_rule`),
    each row a person of its own where the table names nobody. A fixed function of the census; no I/O."""
    kept: "dict[str, int]" = {}
    if not gathered.layer_held:
        return kept
    owner = _whose_rows(gathered, nobody) or list(range(max(0, gathered.rows)))
    everyone = len(set(owner))
    for name in gathered.names:
        if name not in gathered.layer_held or name not in gathered.read:
            continue
        days = gathered.days_of[name]
        dated = [row for row in range(len(days)) if days[row] != _ABSENT]
        holders = len(set([owner[row] for row in dated]))
        if holders < gathered.floor:
            continue
        kept[name] = len(days) if 0 < everyone - holders < gathered.floor else len(dated)
    return kept


def zone_of(gathered: Census) -> "dict[str, object]":
    """The dates zone of a census every column of the table was taken into (`take_column`)."""
    names = gathered.names
    rows = max(0, gathered.rows)
    person = gathered.person
    cache = gathered.cache
    read = gathered.read
    days_of = gathered.days_of
    seconds_of = gathered.seconds_of
    labels = gathered.labels
    # The spellings the person declared to mean nothing, folded as the key rule folds them (`profile.subject_keys`).
    nobody = frozenset(parsing.folded(spelling) for spelling in gathered.absent)
    # The date columns the patient layer holds whole, each under the floor left out of every step below (lane FEW).
    layer_held = _held_by_the_layer(gathered, nobody)
    if gathered.layer_held:
        read = {name: read[name] for name in read if name not in gathered.layer_held or name in layer_held}
    columns: "dict[str, list[str]]" = {person: gathered.keys} if gathered.keys is not None else {}
    # Each row's person (a number a person), so a calendar reads a person's rows of one day as one day held.
    owners: "list[int] | None" = None
    if person and gathered.keys is not None:
        codes: "dict[str, int]" = {}
        owners = []
        for cell in gathered.keys:
            key = _bare(cell)
            if key not in codes:
                codes[key] = len(codes)
            owners += [codes[key]]
    entries: "dict[str, object]" = {}
    # ...in the table's order, or in the one the dates' levels decide (lane DATES, `Census.drawn_in`).
    order = [name for name in gathered.drawn_in or names if name in read]
    given, units = gathered.given, gathered.of_units
    for k, name in enumerate(order):
        days = days_of[name]
        seconds = seconds_of[name]
        present = [row for row in range(rows) if days[row] != _ABSENT]
        if not given:
            chain = _chain(name, order[:k], days_of, seconds_of, labels, False, units)
        else:
            # ...a level's own date read against the date of its unit's rows it stands on one side of, or any before it.
            beside = _on_one_side(name, given, days_of) if name not in given else ""
            chain = (None if name in given else
                     _chain(name, [other for other in order[:k] if other not in given] + [beside], days_of, seconds_of,
                            labels, True, units) if beside
                     else _chain(name, order[:k], days_of, seconds_of, labels, False, units))
        if chain is not None and units:
            chain["between"] = True
        # A minute-scale chain writes its clock from its reference and its gap: its own clock is
        # read only where the reference is missing, so it keeps no census by a label column.
        minute_chain = chain is not None and chain["scale"] == "minute"
        entry: "dict[str, object]" = {"reading": {"kind": read[name].kind, "member": read[name].member},
                                      "rows": rows, "present": len(present),
                                      "presence": _per_million([len(present), rows - len(present)]),
                                      "calendar": _calendar([days[row] for row in present], cache,
                                                            [owners[row] for row in present] if owners else None),
                                      "clock": _clock_entry(days, seconds, present, {} if minute_chain else labels)
                                      if any(seconds[row] >= 0 for row in present) else None,
                                      "spellings": gathered.spelled[name],
                                      "chain": chain}
        # ...and a column no chain ties, its rank link to the earlier column it correlates with most (`RANKS_LINKED`).
        link = (_link(name, order[:k], days_of, seconds_of)
                if RANKS_LINKED and chain is None and name not in given else None)
        if link is not None:
            entry["link"] = link
        # ...and a chained column's second chain, for its rows whose reference is blank (`CHAINS_ALONE`), written only
        # where there is one, so a table with none keeps the zone it had.
        alone = (_alone_chain(name, order[:k], _word(chain["reference"]), days_of, seconds_of, labels)
                 if CHAINS_ALONE and chain is not None else None)
        if alone is not None:
            entry["alone"] = alone
        entries[name] = entry
    orders: "list[list[str]]" = []
    # ...and the orders of two columns' days a few real rows break (`ORDERS_NEARLY`): one way only, where no order no
    # real row breaks ties the two already (two columns nearly always on one day each way are left to their chains).
    near: "list[list[str]]" = []
    for k, later in enumerate(order):
        for earlier in order[:k]:
            if later in given and earlier in given:
                continue
            exact = [[first, second] for first, second in ((earlier, later), (later, earlier))
                     if _always_before(days_of[first], seconds_of[first], days_of[second], seconds_of[second])]
            orders += exact
            if ORDERS_NEARLY and not exact:
                nearly = [[first, second] for first, second in ((earlier, later), (later, earlier))
                          if _days_nearly_before(days_of[first], days_of[second])]
                if len(nearly) == 1:
                    near += nearly
    timeline: "dict[str, object] | None" = None
    if person and person in columns and order:
        anchors = [name for name in order if typing.cast("dict[str, object]", entries[name])["chain"] is None]
        if anchors:
            timeline = _timeline(person, anchors[0], columns, days_of[anchors[0]], seconds_of[anchors[0]], labels,
                                 cache, gathered.floor, nobody, gathered.of_units, gathered.people)
    built: "dict[str, object]" = {"version": VERSION, "rows": rows, "person": person, "order": order,
                                  "columns": entries, "orders": orders, "timeline": timeline, "mixed": gathered.mixed}
    # ...the near orders written only where there are any, so a table with none keeps the zone it had.
    if near:
        built["orders_near"] = near
    # ...and each column of its own clock linked to the clocked column it shares a day with (`CLOCKS_LINKED`), written
    # only where there is one, so a table with none keeps the zone it had.
    links = _clock_links(order, entries, days_of, seconds_of, given)
    if links:
        built["clock_links"] = links
    # ...and the columns the writer of a level's dates is handed (lane DATES, `Census.given`), written only there.
    if given:
        built["given"] = [name for name in order if name in given]
    # THE HELD DATES (lane DATES): the held columns read as every date column is, named; and each birth column's part,
    # its years alone (`_birth_entry`). Neither key is written where it would be empty, so a table with no held date
    # column keeps the zone it had.
    # ...each floor of people counting its people as the key rule reads them (`_persons_by_the_key_rule`; release 40f's
    # outside review, item 3, read across the zone): one patient's key written in twenty spellings held a birth's year,
    # and a column's dates known to the month alone, as twenty people.
    persons = _whose_rows(gathered, nobody) if gathered.months_only or gathered.birth_days else None
    partial: "dict[str, object]" = {}
    for name in names:
        if name in gathered.months_only:
            partial_entry = _month_only_entry(gathered.months_only[name], persons, gathered.floor, cache)
            if partial_entry is not None:
                partial[name] = partial_entry
    if partial:
        built["partial"] = partial
    held_dated = [name for name in order if name in gathered.held_dated]
    if held_dated:
        built["held_dates"] = held_dated
    # ...and the date columns the patient layer holds whole, each with the number of rows it is written on (lane FEW);
    # the key is not written where there is none.
    if layer_held:
        built["layer_held"] = [[name, layer_held[name]] for name in order if name in layer_held]
    birth_order: "list[str]" = []
    birth_entries: "dict[str, object]" = {}
    for name in names:
        if name not in gathered.birth_days:
            continue
        birth_entry = _birth_entry(gathered, name, persons if owners is not None else None, order, birth_order, persons)
        if birth_entry is not None:
            birth_order += [name]
            birth_entries[name] = birth_entry
    if birth_order:
        built["births"] = {"order": birth_order, "columns": birth_entries}
    return built


def add_zone(record: "dict[str, object]", columns: "dict[str, list[str]]", person: str = "",
             readings: "dict[str, str] | None" = None, skip: "tuple[str, ...]" = (),
             floor: int = parsing.DEFAULT_SMALL_CELL_FLOOR) -> "dict[str, object]":
    """The inside record with its dates zone set (`inside.build_record`'s record; its other zones untouched), the zone
    built at ``floor`` (release 40e: `build_zone` takes the description's floor of people since lane DATES, and a call
    leaving it out would read births at a floor nobody asked for)."""
    zones = record["zones"] if "zones" in record else None
    if not isinstance(zones, dict):
        raise DatesError("An inside record holds an object under 'zones'; this one does not.")
    zones[ZONE] = build_zone(columns, person, readings, skip, floor=floor)
    return record


# -- reading the zone back --------------------------------------------------------------------------------


def _versioned(zone: "dict[str, object]") -> None:
    """Refuse a zone of another version (`VERSION`): the writer would read its moments at another scale."""
    if "version" not in zone or zone["version"] != VERSION:
        raise DatesError("The dates zone is of another version; describe the table again.")


def _object(value: object) -> "dict[str, object]":
    if not isinstance(value, dict):
        raise DatesError("The dates zone is damaged: an object is missing where the zone keeps one.")
    return typing.cast("dict[str, object]", value)


def _numbers(value: object) -> "list[int]":
    if not isinstance(value, list):
        raise DatesError("The dates zone is damaged: a list is missing where the zone keeps one.")
    out: "list[int]" = []
    for item in value:
        if not isinstance(item, int) or isinstance(item, bool):
            raise DatesError("The dates zone is damaged: a whole number is missing where the zone keeps one.")
        out += [item]
    return out


def _rows(value: object) -> "list[list[int]]":
    if not isinstance(value, list):
        raise DatesError("The dates zone is damaged: a list is missing where the zone keeps one.")
    return [_numbers(item) for item in value]


def _word(value: object) -> str:
    if not isinstance(value, str):
        raise DatesError("The dates zone is damaged: a word is missing where the zone keeps one.")
    return value


def _cumulative(shares: "list[int]") -> "list[int]":
    out: "list[int]" = []
    total = 0
    for share in shares:
        total += share
        out += [total]
    return out


def _pick(cumulative: "list[int]", u: float) -> int:
    """The first index whose cumulative share passes `u` of the whole (a binary search)."""
    target = u * cumulative[len(cumulative) - 1]
    low, high = 0, len(cumulative) - 1
    while low < high:
        middle = (low + high) // 2
        if cumulative[middle] > target:
            high = middle
        else:
            low = middle + 1
    return low


@dataclasses.dataclass(frozen=True)
class _Calendar:
    months: "list[tuple[int, int]]"
    weekdays: "list[list[int]]"
    cumulative: "list[int]"
    first_day: int
    last_day: int


def _prepared_calendar(entry: object) -> _Calendar:
    found = _object(entry)
    years = _numbers(found["years"])
    cells = _rows(found["cells"])
    months: "list[tuple[int, int]]" = []
    weekdays: "list[list[int]]" = []
    shares: "list[int]" = []
    for year, row in zip(years, cells):
        for month in range(1, 13):
            week = row[(month - 1) * WEEK: month * WEEK]
            if sum(week) > 0:
                months += [(year, month)]
                weekdays += [week]
                shares += [sum(week)]
    if not months:
        raise DatesError("The dates zone is damaged: a calendar holds no month.")
    first_year, first_month = months[0]
    last_year, last_month = months[len(months) - 1]
    return _Calendar(months, weekdays, _cumulative(shares), parsing.days_from_civil(first_year, first_month, 1),
                     parsing.days_from_civil(last_year, last_month, _days_in(last_year, last_month)))


def _month_days(year: int, month: int, week: "list[int]",
                cache: "dict[tuple[int, ...], list[float]]") -> "list[float]":
    """The cumulative weights of a month's days: its weekday's share over the number of such weekdays in the month.

    Kept in `cache` by the month AND its weekday shares: two columns (or a column and its persons' first dates) share
    a month but not its weekdays, and weights kept by the month alone wrote one column's Fridays as the Mondays of
    the column written before it.
    """
    key = (year, month, *week)
    if key in cache:
        return cache[key]
    first = parsing.days_from_civil(year, month, 1)
    length = _days_in(year, month)
    many = [0] * WEEK
    for date in range(length):
        many[weekday(first + date)] += 1
    out: "list[float]" = []
    total = 0.0
    for date in range(length):
        found = weekday(first + date)
        total += week[found] / many[found]
        out += [total]
    cache[key] = out
    return out


def made_up_day(calendar: _Calendar, u: float, cache: "dict[tuple[int, ...], list[float]]") -> int:
    """The day a position `u` in (0, 1) of the calendar names: its month by the calendar, its day made up.

    The month is the one whose cumulative share passes `u`; the rest of
    `u` inside that month's share picks a day among the month's days, each
    weighing its weekday's share over the number of such weekdays in the
    month. So the weekday shares of each month come back exactly, a larger
    `u` never names an earlier day, and which of the month's Mondays a
    Monday falls on is made up.
    """
    target = u * calendar.cumulative[len(calendar.cumulative) - 1]
    index = _pick(calendar.cumulative, u)
    before = calendar.cumulative[index - 1] if index > 0 else 0
    share = calendar.cumulative[index] - before
    inside = min(max((target - before) / share, 0.0), 1.0) if share > 0 else 0.5
    year, month = calendar.months[index]
    weights = _month_days(year, month, calendar.weekdays[index], cache)
    goal = inside * weights[len(weights) - 1]
    last = 0
    for date in range(len(weights)):
        width = weights[date] - (weights[date - 1] if date > 0 else 0.0)
        if width <= 0.0:
            continue
        last = date
        if weights[date] >= goal:
            break
    return parsing.days_from_civil(year, month, 1) + last


@dataclasses.dataclass(frozen=True)
class _Clock:
    hours: "list[list[int]]"
    minutes: "list[list[int]]"
    seconds: "list[int]"
    marks: float


def _prepared_clock(entry: object) -> _Clock:
    found = _object(entry)
    hours = [_cumulative(row) for row in _rows(found["hour"])]
    minutes = [_cumulative(row) for row in _rows(found["minute"])]
    marks = found["marks"]
    if not isinstance(marks, int):
        raise DatesError("The dates zone is damaged: a clock's share of marks is missing.")
    return _Clock(hours, minutes, _cumulative(_numbers(found["second"])), marks / PER)


def _clocks(entry: object) -> "tuple[_Clock | None, str, dict[str, _Clock]]":
    if entry is None:
        return None, "", {}
    found = _object(entry)
    levels: "dict[str, _Clock]" = {}
    held = _object(found["levels"])
    for level in held:
        levels[level] = _prepared_clock(held[level])
    return _prepared_clock(found), _word(found["by"]), levels


def _second_of(clock: _Clock, day: int, state: "list[int]", fraction: bool = False) -> int:
    """A time of day in ticks drawn from the clock: the hour by the day's weekday, the minute by the hour, the second,
    and, for a column that writes fractions of a second (`fraction`), a fraction of its own."""
    week = clock.hours[weekday(day)]
    if week[len(week) - 1] <= 0:
        merged = [0] * 24
        for row in clock.hours:
            for hour in range(24):
                merged[hour] += row[hour] - (row[hour - 1] if hour > 0 else 0)
        week = _cumulative(merged)
    hour = _pick(week, _uniform(state))
    within = clock.minutes[hour]
    minute = _pick(within, _uniform(state)) if within[len(within) - 1] > 0 else 0
    second = _pick(clock.seconds, _uniform(state)) if clock.seconds[len(clock.seconds) - 1] > 0 else 0
    tick = (hour * 3600 + minute * 60 + second) * TICKS
    return tick + int(_uniform(state) * TICKS) if fraction else tick


def _quantile(grid: "list[int]", u: float) -> int:
    """The quantile function at `u`: its nearest point, an observed gap (never a value between two, so a gap of whole
    weeks stays whole weeks and a gap on five-minute marks stays on them)."""
    return grid[min(len(grid) - 1, max(0, int(u * (len(grid) - 1) + 0.5)))]


def _level(given: "dict[str, list[str]]", name: str, row: int) -> str:
    if not name or name not in given:
        return ""
    cells = given[name]
    return _bare(cells[row]) if row < len(cells) else ""


def _cell_positions(scores: "dict[str, list[float]]", name: str, rows: "list[int]", keys: "list[str]",
                    state: "list[int]") -> "dict[int, float]":
    """The generate step's scores of a column's rows as positions in (0, 1), ranked within each cell.

    A cell is the rows the zone draws alike (one level of the label a gap is kept by, one weekday of the
    reference, one band of a person's number of dates): a score says only where its row stands among them, so
    a gap is drawn from its own cell's quantile function at its row's place in that cell. A row with no score
    (none given, or not a number) draws its own.
    """
    if name not in scores:
        return {}
    found = scores[name]
    by_key: "dict[str, list[tuple[float, int]]]" = {}
    for row, key in zip(rows, keys):
        if row >= len(found):
            continue
        value = found[row]
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value != value:
            continue
        if key not in by_key:
            by_key[key] = []
        by_key[key] += [(float(value), row)]
    out: "dict[int, float]" = {}
    for key in by_key:
        ordered = sorted(by_key[key])
        for place, (_value, row) in enumerate(ordered):
            out[row] = _order_statistic(place + 1, len(ordered), state)
    return out


def _order_statistic(rank: int, count: int, state: "list[int]") -> float:
    """A position drawn as the `rank`-th of `count` independent positions in (0, 1) falls (near its Beta law).

    A rank alone would place a cell's rows on an even ladder of positions, which copies the real table's own
    sampling noise into the twin (a twin closer to the table than a fresh sample is, as the nearest-record check
    reads it). The `rank`-th of `count` uniform draws has mean rank / (count + 1) and variance m (1 - m) /
    (count + 2): the position is drawn about that mean with that spread (a sum of twelve draws less six stands
    for the normal), so the order of the scores is kept but for neighbours, and the twin's positions spread as
    an independent sample's would.
    """
    mean = rank / (count + 1)
    spread = math.sqrt(mean * (1.0 - mean) / (count + 2))
    normal = -6.0
    for _ in range(12):
        normal += _uniform(state)
    return min(max(mean + spread * normal, 0.5 / (count + 1)), 1.0 - 0.5 / (count + 1))


def _spread_positions(rows: "list[int]", state: "list[int]") -> "dict[int, float]":
    """Positions in (0, 1) for rows drawn alike: one in each of as many equal parts of (0, 1) as there are rows, the
    parts dealt to the rows in an order the stream shuffles, each position drawn evenly inside its part.

    Each row's month then comes back in its calendar share to within a row, so a twin's monthly counts carry the
    table's own spread about a trend and not a second spread drawn on top of it (a month drawn row by row from
    shares that already hold the table's counts left a twin's monthly admissions noisier than the table's: a step's
    standard error a third too wide). Which day and minute of the month a row takes stays drawn.
    """
    count = len(rows)
    order = list(range(count))
    for k in range(count - 1, 0, -1):
        other = min(k, int(_uniform(state) * (k + 1)))
        order[k], order[other] = order[other], order[k]
    out: "dict[int, float]" = {}
    for k in range(count):
        out[rows[k]] = (order[k] + _uniform(state)) / count
    return out


def _at_random(places: "list[int]", state: "list[int]") -> int:
    """One of `places` drawn evenly from the stream."""
    return places[min(len(places) - 1, int(_uniform(state) * len(places)))]


def _position(positions: "dict[int, float]", row: int, state: "list[int]") -> float:
    """The row's position from the generate step's scores where it gave one, else a draw of the stream."""
    if row in positions:
        return positions[row]
    return _uniform(state)


@dataclasses.dataclass(frozen=True)
class _Column:
    name: str
    calendar: _Calendar
    clock: "_Clock | None"
    clock_by: str
    clock_levels: "dict[str, _Clock]"
    presence: float
    minute_only: bool
    fractions: bool


def _writes_fractions(entry: "dict[str, object]") -> bool:
    """Whether a column's cells carry a fraction of a second: a spelling with figures after its seconds' point, or a
    counting system finer than the second."""
    reading = _object(entry["reading"])
    spellings = _object(entry["spellings"])
    if reading["kind"] == "count":
        member = _word(reading["member"])
        return member in date_counts.TABLE and date_counts.TABLE[member].unit < date_counts.SECOND
    keys = spellings["text"] if "text" in spellings else []
    if not isinstance(keys, list):
        raise DatesError("The dates zone is damaged: a column's spellings are no list.")
    for key in keys:
        if isinstance(key, list) and len(key) > 4 and isinstance(key[4], int) and key[4] > 0:
            return True
    return False


def _prepared_column(name: str, entry: "dict[str, object]") -> _Column:
    clock, by, levels = _clocks(entry["clock"])
    presence = _numbers(entry["presence"])
    fractions = _writes_fractions(entry)
    minute_only = not fractions
    if clock is not None:
        minute_only = minute_only and clock.seconds[0] >= clock.seconds[len(clock.seconds) - 1]
    return _Column(name, _prepared_calendar(entry["calendar"]), clock, by, levels, presence[0] / PER, minute_only,
                   fractions)


def _clock_for(column: _Column, given: "dict[str, list[str]]", row: int) -> "_Clock | None":
    level = _level(given, column.clock_by, row)
    if level and level in column.clock_levels:
        return column.clock_levels[level]
    return column.clock


def _heaped(moment: int, level: "_Clock | None", whole: "_Clock | None", state: "list[int]") -> int:
    """A person's next moment with its minute on a five-minute mark as often as the census heaps that level's rows.

    Only where the column heaps its minutes at all (over `HEAP_LINE` of them on a mark): a hand-typed row is put on
    the nearest mark as often as hand-typed rows are, and a row the census writes at any minute is moved off a mark.
    """
    if level is None or whole is None or whole.marks <= HEAP_LINE:
        return moment
    minute = moment // (60 * TICKS)
    if _uniform(state) < level.marks:
        return ((minute + 2) // 5) * 5 * 60 * TICKS
    if minute % 5 == 0:
        # Off the mark by one or two minutes, earlier or later, each as likely: no minute between two marks
        # takes what the mark gives up (always one later made the minute after a mark twice as common).
        minute += (1, 2, -1, -2)[min(3, int(_uniform(state) * 4))]
    return minute * 60 * TICKS


def _anchored(column: _Column, u: float, row: int, given: "dict[str, list[str]]", state: "list[int]",
              cache: "dict[tuple[int, ...], list[float]]") -> "tuple[int, int]":
    day = made_up_day(column.calendar, u, cache)
    clock = _clock_for(column, given, row)
    return day, (_second_of(clock, day, state, column.fractions) if clock is not None else -1)


@dataclasses.dataclass(frozen=True)
class _Gaps:
    """A quantile function of gaps and its cells (by a label column's level, or by a weekday), and on a day scale
    where each one's gaps land (`_landings`, as cumulative shares a part of the weekday landed on; for the grid of
    every weekday one such list for each weekday of the date before; empty where the zone keeps none)."""

    grid: "list[int]"
    cells: "dict[str, list[int]]"
    landings: "list[list[list[int]]]"
    cell_landings: "dict[str, list[list[int]]]"


def _landing_parts(value: object) -> "list[list[int]]":
    parts = _rows(value)
    if len(parts) != LANDING_BINS or [part for part in parts if len(part) != WEEK]:
        raise DatesError("The dates zone is damaged: the weekdays a grid's gaps land on are not seven a part.")
    return parts


def _prepared_landings(value: object) -> "list[list[int]]":
    """A weekday cell's landing shares as cumulative shares a part (`_landings`); a zone written before them keeps none."""
    if value is None:
        return []
    return [_cumulative(part) for part in _landing_parts(value)]


def _prepared_every_weekday(value: object, landings_by: object) -> "list[list[list[int]]]":
    """A grid of every weekday's shares, for each weekday of the date before, as cumulative shares a part of the
    weekday landed on: its days past whole weeks turned (`_prepared_past_weeks`), or the weekday they land on, the
    same whatever the weekday before (`_past_weeks_fit` chose; none given: days past whole weeks)."""
    if landings_by is None or landings_by == LANDINGS_PAST_WEEKS:
        return _prepared_past_weeks(value)
    if landings_by != LANDINGS_WEEKDAY:
        raise DatesError("The dates zone is damaged: a grid's landings are of no reading the writer knows.")
    if value is None:
        return []
    shares = _prepared_landings(value)
    return [shares for _before in range(WEEK)]


def _prepared_past_weeks(value: object) -> "list[list[list[int]]]":
    """A grid of every weekday's shares of days past whole weeks, as the cumulative shares of the weekday landed on
    for each weekday of the date before (that weekday plus the days); none for a zone written before them."""
    if value is None:
        return []
    parts = _landing_parts(value)
    return [[_cumulative([part[(day - before) % WEEK] for day in range(WEEK)]) for part in parts]
            for before in range(WEEK)]


def _prepared_gaps(grid: object, cells: object, landings: object = None, cell_landings: object = None,
                   landings_by: object = None) -> _Gaps:
    held = _object(cells)
    out: "dict[str, list[int]]" = {}
    for key in held:
        out[key] = _numbers(held[key])
    by_cell: "dict[str, list[list[int]]]" = {}
    if cell_landings is not None:
        found = _object(cell_landings)
        for key in found:
            by_cell[key] = _prepared_landings(found[key])
    return _Gaps(_numbers(grid), out, _prepared_every_weekday(landings, landings_by), by_cell)


def _gaps_at(gaps: _Gaps, key: str) -> "list[int]":
    if key and key in gaps.cells:
        return gaps.cells[key]
    return gaps.grid


def _landings_at(gaps: _Gaps, key: str, before: int) -> "list[list[int]]":
    """The landing shares of the grid `_gaps_at` gives for `key`, for a date before on weekday `before` (empty where
    the zone keeps none for it)."""
    if key and key in gaps.cells:
        return gaps.cell_landings[key] if key in gaps.cell_landings else []
    return gaps.landings[before] if gaps.landings else []


def _between(grid: "list[int]", u: float) -> int:
    """The quantile function at `u` read on the line between its two nearest points: a distance of a patient or a stay
    (lane DATES, `Census.of_units`) lies between two real ones and is one of them only where the two are equal or side
    by side (nearly every patient has a distance of its own from its birth to its first row)."""
    place = min(max(u, 0.0), 1.0) * (len(grid) - 1)
    low = min(int(place), len(grid) - 1)
    high = min(low + 1, len(grid) - 1)
    return grid[low] + int((place - low) * (grid[high] - grid[low]) + 0.5)


def _landed(grid: "list[int]", landings: "list[list[int]]", u: float, before: int, between: bool = False) -> int:
    """A day-scale gap at position `u` of its grid, landing on a weekday of its part's real gaps (`_landings`).

    The grid's nearest point is the gap (`_quantile`). Where the grid keeps landing shares and the part of positions
    `u` falls in spans a week or more, the gap moves by at most three days, inside that part's span, to land on a
    weekday drawn from the part's shares: the draw reads where `u` falls between the grid's two neighbouring points
    (no draw of the stream is spent, so every other date of the twin stays as it was). A part narrower than a week, or
    a grid with no shares, keeps the grid's gap. `before` is the weekday of the date the gap is added to; ``between``
    reads the gap between the grid's two points (`_between`).
    """
    points = len(grid)
    index = min(points - 1, max(0, int(u * (points - 1) + 0.5)))
    gap = _between(grid, u) if between else grid[index]
    if len(landings) != LANDING_BINS or points < 2 or (points - 1) % LANDING_BINS:
        return gap
    part = min(LANDING_BINS - 1, max(0, int(u * LANDING_BINS)))
    shares = landings[part]
    step = (points - 1) // LANDING_BINS
    low, high = grid[part * step], grid[(part + 1) * step]
    if high - low < WEEK or shares[WEEK - 1] <= 0:
        return gap
    # Where `u` falls inside the piece of its grid point's reach that lies in its part, read as a position in (0, 1):
    # a point on the line between two parts (or at an end) reaches into each only in part, and each piece draws the
    # whole of its part's shares (measured: reading the whole reach left a cell's weekday counts up to 8 of 270 off).
    low_reach = max((index - 0.5) / (points - 1), part / LANDING_BINS, 0.0)
    high_reach = min((index + 0.5) / (points - 1), (part + 1) / LANDING_BINS, 1.0)
    inside = (u - low_reach) / (high_reach - low_reach) if high_reach > low_reach else 0.5
    landing = _pick(shares, min(max(inside, 0.0), 1.0))
    move = (landing - before - gap) % WEEK
    if move > WEEK // 2:
        move -= WEEK
    found = gap + move
    if found < low:
        found += WEEK
    elif found > high:
        found -= WEEK
    return found


@dataclasses.dataclass(frozen=True)
class _Chain:
    reference: str
    minute: bool
    ordered: bool
    day_ordered: bool
    by: str
    gaps: _Gaps
    with_reference: float
    without_reference: float
    same_day: "list[int] | None" = None
    between: bool = False


def _prepared_chain(entry: object) -> "_Chain | None":
    if entry is None:
        return None
    found = _object(entry)
    presence = _numbers(found["presence"])
    minute = found["scale"] == "minute"
    day_ordered = "day_ordered" in found and found["day_ordered"] is True
    landings = found["landings"] if "landings" in found and not minute else None
    cell_landings = found["cell_landings"] if "cell_landings" in found and not minute else None
    landings_by = found["landings_by"] if "landings_by" in found and not minute else None
    same_day = _numbers(found["same_day"]) if SAME_DAY_GAPS and "same_day" in found and not minute else None
    return _Chain(_word(found["reference"]), minute, found["ordered"] is True, day_ordered,
                  _word(found["by"]) if minute else "",
                  _prepared_gaps(found["grid"], found["cells"], landings, cell_landings, landings_by),
                  presence[0] / max(1, presence[0] + presence[1]), presence[2] / max(1, presence[2] + presence[3]),
                  same_day if same_day else None, "between" in found and found["between"] is True)


def _after(reference: "tuple[int, int]", chain: _Chain, column: _Column, level: str, u: float, row: int,
           given: "dict[str, list[str]]", state: "list[int]") -> "tuple[int, int]":
    """A date after its reference by a gap of the chain, ordered where every real gap is at least nought."""
    reference_day, reference_second = reference
    if chain.minute:
        start = _instant(reference_day, reference_second)
        gaps = _gaps_at(chain.gaps, level)
        moment = start + (_between(gaps, u) if chain.between else _quantile(gaps, u))
        if column.minute_only:
            moment = (moment // (60 * TICKS)) * (60 * TICKS)
        if chain.ordered and moment < start:
            moment = start
        day = moment // DAY_TICKS
        return day, moment - day * DAY_TICKS
    key = f"{weekday(reference_day)}"
    before = weekday(reference_day)
    day = reference_day + _landed(_gaps_at(chain.gaps, key), _landings_at(chain.gaps, key, before), u, before, chain.between)
    clock = _clock_for(column, given, row)
    if clock is None:
        return day, -1
    if day == reference_day and chain.same_day is not None and reference_second >= 0:
        # ...ON ITS REFERENCE'S OWN DAY, THE REAL SAME-DAY INTERVAL (`SAME_DAY_GAPS`): its time is its reference's
        # plus a gap of the real rows that end on their reference's day, never a clock drawn apart and lifted.
        # ...AND ONE THE DAY CAN HOLD (plan P4-D744): seven hours after an admission at six in the evening are the next
        # morning, and one same-day stay in four of a public table of operations became a night in hospital. A row whose
        # hour leaves room for none of them trades its distance with one that has room (`_kept_in_order`).
        start = _instant(reference_day, reference_second)
        moment = start + _held_by_the_day(chain.same_day, reference_second, _uniform(state))
        if column.minute_only:
            moment = (moment // (60 * TICKS)) * (60 * TICKS)
        if chain.ordered and moment < start:
            moment = start
        moved_day = moment // DAY_TICKS
        return moved_day, moment - moved_day * DAY_TICKS
    second = _second_of(clock, day, state, column.fractions)
    # ...lifted to its reference's time on the reference's day only where the real instants never come before it
    # (`DAYS_AS_DAYS`): a day at midnight before the morning its reference names stays at midnight.
    lifted = chain.ordered if DAYS_AS_DAYS else chain.day_ordered
    if day == reference_day and reference_second >= 0 and lifted:
        tries = 0
        while second < reference_second and tries < REDRAWS:
            second = _second_of(clock, day, state, column.fractions)
            tries += 1
        second = max(second, reference_second)
    return day, second


# A DATE WHOSE REFERENCE IS BLANK STAYS WITH ITS ROW (plan P4-D744). The end of an operation whose start is blank, in a
# table with too few such rows for a second chain (`CHAINS_ALONE`), was drawn from the whole column's days, years away
# from the row's stay, and the discharge was then moved behind it: stays of four years. Now the blank start is drawn as
# though it were there, from the date before it, and stays unseen; the end is drawn from it.
UNSEEN_REFERENCES = True


def _unseen(name: str, row: int, links: "dict[str, _Chain | None]", moments: "dict[str, tuple[list[int], list[int]]]",
            columns: "dict[str, _Column]", given: "dict[str, list[str]]", state: "list[int]") -> "tuple[int, int] | None":
    """The date a row would hold in column ``name``, blank there: drawn down the chains from the nearest date the row holds
    up their line; None where it holds none."""
    line: "list[str]" = []
    here = name
    while moments[here][0][row] == _ABSENT:
        link = links[here] if here in links else None
        if link is None or link.reference not in moments or here in line:
            return None
        line += [here]
        here = link.reference
    day, tick = moments[here][0][row], moments[here][1][row]
    for at in range(len(line) - 1, -1, -1):
        link = links[line[at]]
        if link is None or (link.minute and tick < 0):
            return None
        day, tick = _after((day, tick), link, columns[line[at]], _level(given, link.by, row), _uniform(state), row, given,
                           state)
    return day, tick


def _held_by_the_day(gaps: "list[int]", from_tick: int, u: float) -> int:
    """The gap at share ``u`` of those of the ascending ``gaps`` that lead from a time of day (`from_tick`) to another time of
    the same day; where none does, a share ``u`` of what is left of the day."""
    left = DAY_TICKS - 1 - from_tick
    first, past = _below(gaps, -from_tick - 1), _below(gaps, left)
    if past <= first:
        return int(u * left)
    if len(gaps) < 2:
        return gaps[0]
    return _quantile(gaps, (first + u * (past - 1 - first)) / (len(gaps) - 1))


def _too_late_for(gaps: "list[int]", from_tick: int) -> bool:
    """Whether a time of day (`from_tick`; none below nought) leaves its day less than the shortest of the ascending
    ``gaps``: a catheter placed at eleven at night is not taken out that day where none stayed less than two hours."""
    return from_tick >= 0 and len(gaps) > 0 and DAY_TICKS - 1 - from_tick < gaps[0]


def _off_its_day(low: int, high: int, day: int, before: bool) -> "tuple[int, int]":
    """The first and the last day a date may stand on, its reference's own ``day`` barred (`_too_late_for`): the days after
    it, or those before it for a date that stands there (``before``), which that day's late hour does not concern. A test a
    week before a visit at eleven at night was brought behind the visit."""
    return (low, min(high, day - 1)) if before else (max(low, day + 1), high)


def _strays_traded(moment: "tuple[list[int], list[int]]", reference: "tuple[list[int], list[int]]",
                   drawn: "tuple[list[int], list[str], list[float]]", room: "tuple[int, int]", chain: _Chain,
                   column: _Column, given: "dict[str, list[str]]", state: "list[int]") -> None:
    """Each row whose date, drawn from one handed to the writer, leaves its column's days (`room`) takes the distance of
    another row of its cell for its own, the row drawn at random, where both dates then stay inside (`STRAY_TRIES`): the
    longest distances go to the rows late enough to hold them and none is lost. A row none of those asked can trade with
    draws anew, at most `REDRAWS` times. `drawn` holds the dated rows, each one's cell and the position its distance was
    drawn at; the column's days and seconds, `moment`, change in place."""
    days, seconds = moment
    rows, keys, positions = drawn
    strays = [at for at in range(len(rows)) if keys[at] != "(alone)" and not room[0] <= days[rows[at]] <= room[1]]
    alike: "dict[str, list[int]]" = {}
    for at in range(len(rows)) if strays else []:
        if keys[at] not in alike:
            alike[keys[at]] = []
        alike[keys[at]] += [at]
    for at in strays:
        for tries in range(STRAY_TRIES + REDRAWS):
            if room[0] <= days[rows[at]] <= room[1]:
                break
            taken = [(at, _uniform(state))]
            if tries < STRAY_TRIES:
                other = _at_random(alike[keys[at]], state)
                taken = [(at, positions[other]), (other, positions[at])]
            dates = [_after((reference[0][rows[each]], reference[1][rows[each]]), chain, column,
                            _level(given, chain.by, rows[each]), u, rows[each], given, state) for each, u in taken]
            if tries >= STRAY_TRIES or all(room[0] <= date[0] <= room[1] for date in dates):
                for (each, u), date in zip(taken, dates):
                    positions[each], days[rows[each]], seconds[rows[each]] = u, date[0], date[1]


# TWO DATES DRAWN FROM THE SAME THIRD ONE KEEP THEIR ORDER AND THEIR DISTANCES (plan P4-D744). An operation and a
# discharge are each drawn from the admission. Where the operation came out later, the discharge was moved behind it
# (`_ordered`) and the stays got longer; where the distances were dealt again by the ties (`tied_again`), a row whose
# order broke kept its old dates, and the long distances of the operations were lost. Now the distances of the date
# drawn last are dealt among the rows of their cell under each row's limit (`_dealt_in_order`): every distance stays, and
# a row that cannot hold its own trades it with one drawn at random that can.
KEPT_IN_ORDER = True
# So many rows are asked at random for a trade, and of so many that can the one nearest in what they ask for is taken.
_ORDER_TRIES = 64
_ORDER_FOUND = 4
# So many other rows, a row outside its limits, are asked first where only a trade among three or more can help.
_ORDER_OTHERS = 8
# ...and a row brought inside them is worth so many others that change their distance, no more.
_ORDER_WORTH = 20


def _dealt_in_order(values: "list[int]", lows: "list[int]", highs: "list[int]", state: "list[int]") -> "list[int]":
    """The ascending distances ``values`` dealt to as many rows, given in the ascending order of what they ask for: row k
    takes distance k, and one that stands outside its row's limits is traded with a row drawn at random where both then
    stand inside theirs (a long wait goes to a stay with room for it, and the short one takes that one's own); of the few
    such trades offered, the row nearest in what it asks for. What no trade mends, `_under_limits` does, and what that
    leaves outside, because limits bind on both sides, `_most_inside` -- where it moves few rows for each it brings in: to
    serve 2 of 772 operations more, it dealt the length of every one by its limits instead of by what it goes with, and one
    same-day stay in a hundred was lost with the order of its hours.

    WHY AT RANDOM. A short stay given the longest wait its days allow would have its operation on the day it ends: 41
    operations in 100 of an invented table stood there, for 33."""
    out = list(values)
    count = len(out)
    wrong = [at for at in range(count) if not lows[at] <= out[at] <= highs[at]]
    if not wrong:
        return out
    rising = sorted([(highs[at], at) for at in range(count)])
    tops = [each[0] for each in rising]
    falling = sorted([(lows[at], at) for at in range(count)])
    bottoms = [each[0] for each in falling]
    for at in range(len(wrong) - 1, -1, -1):
        row = wrong[at]
        mine = out[row]
        if lows[row] <= mine <= highs[row]:
            continue
        # ...the rows whose own limit leaves room for this distance: the end of one order, or the beginning of the other.
        first, last = (_below(tops, mine - 1), count) if mine > highs[row] else (0, _below(bottoms, mine))
        asked = rising if mine > highs[row] else falling
        best, offers = -1, 0
        for _try in range(_ORDER_TRIES if last > first else 0):
            other = asked[first + int(_uniform(state) * (last - first))][1]
            if lows[row] <= out[other] <= highs[row] and lows[other] <= mine <= highs[other]:
                best = other if best < 0 or abs(other - row) < abs(best - row) else best
                offers += 1
                if offers == _ORDER_FOUND:
                    break
        if best >= 0:
            out[row], out[best] = out[best], mine
    if all(lows[at] <= out[at] <= highs[at] for at in range(count)):
        return out
    placed = sorted([(out[at], at) for at in range(count)])
    dealt = _under_limits([each[0] for each in placed], [lows[each[1]] for each in placed], [highs[each[1]] for each in placed])
    traded = list(out)
    for (_value, row), value in zip(placed, dealt):
        out[row] = value
    outside = sum(1 for at in range(count) if not lows[at] <= out[at] <= highs[at])
    if not outside:
        return out
    fewest, better = _most_inside(traded, lows, highs)
    changed = sum(1 for at in range(count) if better[at] != out[at])
    return better if fewest < outside and changed <= (outside - fewest) * _ORDER_WORTH else out


def _most_inside(dealt: "list[int]", lows: "list[int]", highs: "list[int]") -> "tuple[int, list[int]]":
    """The distances as trades left them (``dealt``), dealt again so that as many rows as can be stand inside their limits,
    and how many still do not. Three rows may each hold what the next one needs, and no two of them can trade: `2, 4, 5`
    for rows that may hold 5 to 8, 2 to 3 and 4 to 8. The rows outside theirs and some of the others, evenly taken, are
    dealt anew (`_each_inside`), with more of the others while that serves too few, all of them at last: a row that need
    not change keeps its distance. A fixed function of its arguments."""
    count = len(dealt)
    best, fewest, others = dealt, count + 1, _ORDER_OTHERS
    wrong = sum(1 for at in range(count) if not lows[at] <= dealt[at] <= highs[at])
    while wrong:
        step = max(1, count // (others * wrong))
        chosen = [at for at in range(count) if at % step == 0 or not lows[at] <= dealt[at] <= highs[at]]
        given = _each_inside(sorted([dealt[at] for at in chosen]), [lows[at] for at in chosen], [highs[at] for at in chosen])
        out = list(dealt)
        for at, value in zip(chosen, given):
            out[at] = value
        outside = sum(1 for at in chosen if not lows[at] <= out[at] <= highs[at])
        if outside < fewest:
            best, fewest = out, outside
        if step == 1 or not outside:
            break
        others = others * _ORDER_OTHERS
    return fewest, best


def _each_inside(values: "list[int]", lows: "list[int]", highs: "list[int]") -> "list[int]":
    """The ascending distances ``values`` dealt to as many rows, given in the ascending order of what they ask for, so that
    no way of dealing them leaves more rows inside their limits: the row whose upper limit is lowest chooses first, and
    takes the shortest distance left that reaches its lower one.

    Whoever else could have had that distance has an upper limit no lower, so it can have the one this row would have
    taken instead. The rows left without take what is left, in order."""
    count = len(values)
    # ...`free[k]`: the first place at or after the k-th distance that nobody holds yet, found by halving the way to it.
    free = list(range(count + 1))
    out = [0] * count
    without: "list[int]" = []
    held = [False] * count
    for high, at in sorted([(highs[at], at) for at in range(count)]):
        place = _below(values, lows[at] - 1)
        while free[place] != place:
            free[place] = free[free[place]]
            place = free[place]
        if place < count and values[place] <= high:
            out[at], held[place], free[place] = values[place], True, place + 1
        else:
            without += [at]
    left = [values[place] for place in range(count) if not held[place]]
    for at, value in zip(sorted(without), left):
        out[at] = value
    return out


def _under_limits(values: "list[int]", lows: "list[int]", highs: "list[int]") -> "list[int]":
    """The ascending distances ``values`` dealt to as many rows, given in the ascending order of what they ask for: the
    last row takes the longest distance, each before it the longest left, none a distance outside its own limits while one
    inside them is left. Where the lower limits bind more rows than the upper ones, the first row takes the shortest, and
    so on, for the same reason. With no limit that binds, row k takes distance k.

    Where the limits lie on one side, each row taking the longest distance its upper limit leaves it strands no row that
    could be served: a distance above a row's limit is of no use to it, and of two rows that could both take the longest
    one, either may (exchange them). Where they lie on both, it may strand some (`_most_inside`). A row left without one
    takes what is left, in order; its dates break their order and the caller mends them."""
    count = len(values)
    if all(lows[at] <= values[at] <= highs[at] for at in range(count)):
        return list(values)
    if sum(1 for at in range(count) if values[at] < lows[at]) > sum(1 for at in range(count) if values[at] > highs[at]):
        turned = _under_limits([-values[count - 1 - at] for at in range(count)],
                               [-highs[count - 1 - at] for at in range(count)],
                               [-lows[count - 1 - at] for at in range(count)])
        return [-turned[count - 1 - at] for at in range(count)]
    # ...`free[k]`: the last place at or before the k-th distance that nobody holds yet, found by halving the way to it.
    free = list(range(count + 1))
    out = [0] * count
    without: "list[int]" = []
    held = [False] * count
    for at in range(count - 1, -1, -1):
        place = _below(values, highs[at])
        while free[place] != place:
            free[place] = free[free[place]]
            place = free[place]
        if place and values[place - 1] >= lows[at]:
            out[at], held[place - 1], free[place] = values[place - 1], True, place - 1
        else:
            without += [at]
    left = [values[place] for place in range(count - 1, -1, -1) if not held[place]]
    for at, value in zip(without, left):
        out[at] = value
    return out


def _limits_of(name: str, pairs: "list[tuple[str, str, bool]]", moments: "dict[str, tuple[list[int], list[int]]]",
               rows: int, in_ticks: bool) -> "tuple[list[int], list[int]]":
    """The first and the last day (``in_ticks``: moment) each row's date of column `name` may stand on for the orders
    (`_order_pairs`) it keeps with the columns of `moments`, as they stand; no limit where a row holds no such date. An
    order held by the day, or with a date that writes no clock, leaves a moment the whole of the other date's day."""
    low, high = [-_NO_LIMIT] * rows, [_NO_LIMIT] * rows
    for first, second, by_day in pairs:
        other = second if first == name else first if second == name else ""
        if other not in moments:
            continue
        days, ticks = moments[other]
        for row in range(rows):
            day = days[row]
            if day == _ABSENT:
                continue
            if first == name:
                last = day if not in_ticks else (
                    (day + 1) * DAY_TICKS - 1 if by_day or ticks[row] < 0 else _instant(day, ticks[row]))
                high[row] = min(high[row], last)
            else:
                begin = day if not in_ticks else day * DAY_TICKS if by_day or ticks[row] < 0 else _instant(day, ticks[row])
                low[row] = max(low[row], begin)
    return low, high


def _kept_in_order(column: _Column, link: _Chain, zone: "dict[str, object]",
                   moments: "dict[str, tuple[list[int], list[int]]]", moment: "tuple[list[int], list[int]]",
                   drawn: "tuple[list[int], list[str]]", seed: int) -> None:
    """The dates of a column (`moment`, its days and ticks), drawn from the column of its chain ``link``, dealt again within
    each cell of the draw that holds a row whose date stands on the wrong side of a date drawn before it, or on its
    reference's day at an hour that leaves no room for it (`_too_late_for`): `_dealt_in_order`, the rows in the order of the
    distances they drew, whole days on a chain of days, ticks on one of minutes. A row that comes onto its reference's day,
    or leaves it, takes the time that goes with it (`_hours_dealt`). `drawn`: the dated rows and each one's cell. In place,
    by a stream of the seed and the column's name that no other draw reads."""
    days, ticks = moment
    begin_days, begin_ticks = moments[link.reference]
    others = {other: moments[other] for other in moments if other != link.reference}
    low, high = _limits_of(column.name, _order_pairs(zone), others, len(days), link.minute)
    same_day = link.same_day if link.same_day is not None else []
    for row in drawn[0]:
        if ticks[row] >= 0 and begin_days[row] != _ABSENT and _too_late_for(same_day, begin_ticks[row]):
            low[row], high[row] = _off_its_day(low[row], high[row], begin_days[row], days[row] < begin_days[row])
    cells: "dict[str, list[int]]" = {}
    crossed: "set[str]" = set()
    for row, key in zip(drawn[0], drawn[1]):
        if key == "(alone)" or (link.minute and (ticks[row] < 0 or begin_ticks[row] < 0)):
            continue
        if key not in cells:
            cells[key] = []
        cells[key] += [row]
        if not low[row] <= (_instant(days[row], ticks[row]) if link.minute else days[row]) <= high[row]:
            crossed |= {key}
    state = _stream(seed, column.name, "order kept")
    for key in sorted(crossed):
        begins = [_instant(begin_days[row], begin_ticks[row]) if link.minute else begin_days[row] for row in cells[key]]
        placed = sorted([((_instant(days[row], ticks[row]) if link.minute else days[row]) - begin, row, begin)
                         for row, begin in zip(cells[key], begins)])
        dealt = _dealt_in_order([gap for gap, _row, _begin in placed], [low[row] - begin for _gap, row, begin in placed],
                                [high[row] - begin for _gap, row, begin in placed], state)
        hours = _hours_dealt([row for _gap, row, _begin in placed], {row: gap for gap, row, _begin in placed},
                             {row: gap for (_gap, row, _begin), gap in zip(placed, dealt)}, ticks, (begin_ticks, begin_ticks),
                             column.minute_only, state, same_day) if same_day else {}
        for row in hours:
            ticks[row] = hours[row]
        for (was, row, begin), gap in zip(placed, dealt):
            if gap == was:
                continue
            if not link.minute:
                days[row] = begin + gap
                continue
            reached = begin + gap
            if column.minute_only:
                reached = (reached // (60 * TICKS)) * (60 * TICKS)
            days[row], ticks[row] = reached // DAY_TICKS, reached % DAY_TICKS


def _hours_dealt(rows: "list[int]", was: "dict[int, int]", dealt: "dict[int, int]", ticks: "list[int]",
                 begins: "tuple[list[int], list[int]]", minute_only: bool, state: "list[int]",
                 real: "list[int] | None" = None) -> "dict[int, int]":
    """The times of day that go with the whole days dealt again among the rows of one cell (`was` before, `dealt` now), for
    the rows that need another: a date that comes onto its reference's day stands after the reference's time (`begins`, as
    it was and as it is) by an interval of the rows that stood on one day, or by one of ``real``, the real intervals of one
    day in ascending order (`_held_by_the_day`); one that leaves that day takes the time of one that came. A discharge kept
    the hour of the morning after, before the hour of its admission, and the row its old dates: one same-day stay in five
    was lost."""
    before, now = begins
    same = real if real else sorted([ticks[row] - before[row] for row in rows
                                     if was[row] == 0 and ticks[row] >= 0 and before[row] >= 0])
    out: "dict[int, int]" = {}
    if not same:
        return out
    came = [row for row in rows if dealt[row] == 0 and was[row] != 0 and ticks[row] >= 0 and now[row] >= 0]
    left = [row for row in rows if dealt[row] != 0 and was[row] == 0 and ticks[row] >= 0]
    moved = [row for row in rows if dealt[row] == 0 and was[row] == 0 and ticks[row] >= 0 and 0 <= before[row] != now[row] >= 0]
    for row in came + moved:
        reached = now[row] + _held_by_the_day(same, now[row], _uniform(state))
        out[row] = (reached // (60 * TICKS)) * (60 * TICKS) if minute_only else reached
    for row, other in zip(left, came):
        out[row] = ticks[other]
    return out


def _row_stands(row: int, pairs: "list[tuple[str, str, bool]]", current: "dict[str, tuple[list[int], list[int]]]",
                original: "dict[str, tuple[list[int], list[int]]]", rooms: "dict[str, tuple[int, int]]",
                fixed: "typing.Collection[str]", hanging: "tuple[dict[str, list[str]], dict[str, bool]]") -> bool:
    """Whether a row's dates, some placed anew (`current`), stand in their columns' days (`rooms`) and in every order. Where
    two stand on one day and only their times are the wrong way round, the later one is lifted to the earlier's, as the
    writer lifts it (`_pairs_held`), what hangs on it by minutes with it (``hanging``: `_carried`) -- never a column of
    ``fixed``, nor one that hangs by minutes itself (an anesthesia's stop lifted onto its start lasts no minute)."""
    for _pass in range(3):
        for name in current:
            day = current[name][0][row]
            if day != _ABSENT and day != original[name][0][row] and not rooms[name][0] <= day <= rooms[name][1]:
                return False
        lifted = False
        for first, second, by_day in pairs:
            if first not in original or second not in original:
                continue
            a = current[first] if first in current else original[first]
            b = current[second] if second in current else original[second]
            if a[0][row] == _ABSENT or b[0][row] == _ABSENT:
                continue
            # ...by the day where one of the two writes no clock, as the orders were read (`_always_before`): read as a
            # midnight, the date of an operation stood before the hour of its admission on most rows, and all of them
            # kept their old dates.
            if not _broken_order((a[0][row], a[1][row]), (b[0][row], b[1][row]), by_day):
                continue
            if not KEPT_IN_ORDER or a[0][row] != b[0][row] or second not in current or second in fixed or hanging[1][second]:
                return False
            was = (b[0][row], b[1][row])
            b[1][row] = a[1][row]
            _carried(current, hanging[0], hanging[1], second, row, was, (b[0][row], b[1][row]))
            lifted = True
        if not lifted:
            return True
    return False


def _is_present(column: _Column, present: "dict[str, list[bool]]", row: int, state: "list[int]") -> bool:
    if column.name in present:
        found = present[column.name]
        if row < len(found):
            return found[row] is True
    return _uniform(state) < column.presence


@dataclasses.dataclass(frozen=True)
class _Line:
    column: str
    minute: bool
    first: _Column
    firsts: "dict[int, _Calendar]"
    overall: "list[int]"
    bands: "dict[int, _Gaps]"
    places: "dict[str, list[int]]"
    landings: "list[list[list[int]]]"
    spans: "dict[str, int]" = dataclasses.field(default_factory=dict)
    span_grids: "dict[str, list[int]]" = dataclasses.field(default_factory=dict)
    first_clocks: "dict[int, _Clock]" = dataclasses.field(default_factory=dict)
    count_groups: "list[int]" = dataclasses.field(default_factory=list)
    # A timeline of minutes whose gaps are written to the second (`_to_the_second`): its persons are fitted as
    # before lane STATS-G, never scaled onto their start's span (`SPANS_BY_START`).
    seconds: bool = False


def _prepared_line(timeline: "dict[str, object]", column: _Column) -> _Line:
    first = dataclasses.replace(column, calendar=_prepared_calendar(timeline["calendar"]))
    first_clock, first_by, first_levels = _clocks(timeline["clock"])
    if first_clock is not None:
        first = dataclasses.replace(first, clock=first_clock, clock_by=first_by, clock_levels=first_levels)
    minute = timeline["scale"] == "minute"
    held = _object(timeline["bands"])
    bands: "dict[int, _Gaps]" = {}
    for band in BANDS:
        if f"{band}" in held:
            found = _object(held[f"{band}"])
            landings = found["landings"] if "landings" in found and not minute else None
            cell_landings = found["cell_landings"] if "cell_landings" in found and not minute else None
            landings_by = found["landings_by"] if "landings_by" in found and not minute else None
            bands[band] = _prepared_gaps(found["grid"], found["cells"], landings, cell_landings, landings_by)
    calendars = _object(timeline["calendars"])
    firsts: "dict[int, _Calendar]" = {}
    for band in FIRST_BANDS:
        if f"{band}" in calendars:
            firsts[band] = _prepared_calendar(calendars[f"{band}"])
    held_places = _object(timeline["places"])
    places: "dict[str, list[int]]" = {}
    for key in held_places:
        shares = _numbers(held_places[key])
        if len(shares) != PLACE_BINS:
            raise DatesError("The dates zone is damaged: a share of the persons' places is missing.")
        places[key] = shares
    overall_by = timeline["landings_by"] if "landings_by" in timeline and not minute else None
    overall = (_prepared_every_weekday(timeline["landings"], overall_by) if "landings" in timeline and not minute
               else [])
    spans: "dict[str, int]" = {}
    if "spans" in timeline:
        held_spans = _object(timeline["spans"])
        for key in held_spans:
            spans[key] = int(_numbers([held_spans[key]])[0])
    span_grids: "dict[str, list[int]]" = {}
    if "span_grids" in timeline:
        held_grids = _object(timeline["span_grids"])
        for key in held_grids:
            span_grids[key] = [int(value) for value in _numbers(held_grids[key])]
    first_clocks: "dict[int, _Clock]" = {}
    if timeline["clock"] is not None and "bands" in _object(timeline["clock"]):
        held_clocks = _object(_object(timeline["clock"])["bands"])
        for key in held_clocks:
            first_clocks[int(key)] = _prepared_clock(held_clocks[key])
    count_groups = sorted([int(key[len(COUNT_MARK):]) for key in span_grids
                           if _starts(key, COUNT_MARK) and _figures(key[len(COUNT_MARK):])])
    return _Line(column.name, minute, first, firsts, _numbers(timeline["grid"]), bands, places, overall, spans,
                 span_grids, first_clocks, count_groups, minute and _to_the_second(_numbers(timeline["grid"])))


def _to_the_second(grid: "list[int]") -> bool:
    """Whether a timeline's gaps (ticks) are written to the second: a point of its gap grid that is no whole minute.

    SPANS BY START KEEP A MOMENT'S MINUTE AND SECOND OF THE HOUR (`_scaled_onto`), which on a timeline written to the
    minute keeps its census heaped on five-minute marks; on one written to the second -- the health data zoo's wearable
    series, a stamp every seven seconds over a day and a half -- the scaled moments stood on the real stamps of one to
    ten people far more often than chance: the five checks' date line 6,415 per 10,000 twin cells against a fresh half
    of the real table's 5,906, allowed 6,204 (release 38, fitting its persons as before, 5,604; release 39's landing).
    Such a timeline is fitted as before lane STATS-G. A fixed function of the grid; no draw."""
    for point in grid:
        if point % (60 * TICKS) != 0:
            return True
    return False


def _opening(line: _Line, dates: int) -> _Column:
    """The column a person of `dates` dates draws its first date by: its band's calendar of first dates
    (`_first_calendar`) and, where the zone keeps one, its band's clock of first moments (`_first_clock_entry`)."""
    found = dataclasses.replace(line.first, calendar=_first_calendar(line, dates))
    band = first_band_of(dates)
    if band in line.first_clocks:
        found = dataclasses.replace(found, clock=line.first_clocks[band])
    return found


def _first_calendar(line: _Line, dates: int) -> _Calendar:
    """The calendar of the first dates of the persons of the band of `dates` dates, else of every person."""
    band = first_band_of(dates)
    if band in line.firsts:
        return line.firsts[band]
    return line.first.calendar


def _band_gaps(line: _Line, dates: int, weekday_key: str, before: int = -1) -> "tuple[list[int], list[list[int]]]":
    """The gaps of the band of a person's number of dates (by the weekday of the date before, on a day scale), with
    where they land for a date before on weekday `before` (`_landings`; empty where the zone keeps none, or on a
    minute scale, `before` below nought)."""
    chosen = 0
    for band in BANDS:
        if dates >= band and band in line.bands:
            chosen = band
    if not chosen:
        return line.overall, (line.landings[before] if line.landings and before >= 0 else [])
    gaps = line.bands[chosen]
    return _gaps_at(gaps, weekday_key), (_landings_at(gaps, weekday_key, before) if before >= 0 else [])


def _position_of(calendar: _Calendar, day: int) -> float:
    """Where a day stands in the calendar, as the position in (0, 1) `made_up_day` reads (its month's share in part)."""
    year, month, date = parsing.civil_from_days(day)
    total = calendar.cumulative[len(calendar.cumulative) - 1]
    before = 0
    for index in range(len(calendar.months)):
        if calendar.months[index] < (year, month):
            before = calendar.cumulative[index]
            continue
        if calendar.months[index] == (year, month):
            share = calendar.cumulative[index] - before
            return (before + share * date / _days_in(year, month)) / total
        break
    return before / total


def _person_dates(line: _Line, column: _Column, members: "list[int]", start: "tuple[int, int]", shrink: float,
                  given: "dict[str, list[str]]", positions: "dict[int, float]",
                  state: "list[int]") -> "list[tuple[int, int]]":
    """One person's dates: the first, then a gap of the person's band each, its position stretched (`_stretched`)."""
    moments = [start]
    for row in members[1:]:
        u = _stretched(_position(positions, row, state), shrink)
        last_day, last_second = moments[len(moments) - 1]
        if line.minute:
            begin = _instant(last_day, last_second)
            moment = begin + _quantile(_band_gaps(line, len(members), time_block(last_day, last_second))[0], u)
            if column.minute_only:
                moment = _heaped((moment // (60 * TICKS)) * (60 * TICKS), _clock_for(column, given, row),
                                 column.clock, state)
            moment = max(moment, begin)
            day = moment // DAY_TICKS
            moments += [(day, moment - day * DAY_TICKS)]
            continue
        grid, landings = _band_gaps(line, len(members), f"{weekday(last_day)}", weekday(last_day))
        day = last_day + max(0, _landed(grid, landings, u, weekday(last_day)))
        clock = _clock_for(column, given, row)
        second = _second_of(clock, day, state, column.fractions) if clock is not None else -1
        if clock is not None and day == last_day:
            tries = 0
            while second < last_second and tries < REDRAWS:
                second = _second_of(clock, day, state, column.fractions)
                tries += 1
            second = max(second, last_second)
        moments += [(day, second)]
    return moments


def _stretched(u: float, stretch: float) -> float:
    """A gap's position stretched: `u` to the power 1 / `stretch`, so 1 leaves it, under 1 draws it nearer the
    shortest gap and over 1 nearer the longest, every position kept in its order."""
    if stretch == 1.0 or u <= 0.0:
        return u
    # written out (`chain_walk`'s logarithm and exponential), as the offline audit requires of a float power
    return chain_walk.exponential(chain_walk.natural_log(u) / stretch)


def _span_of(moments: "list[tuple[int, int]]", minute: bool) -> int:
    """A person's span: days from its first date to its last, or seconds on a timeline of minutes."""
    last, first = moments[len(moments) - 1], moments[0]
    if minute:
        return ((last[0] - first[0]) * DAY_TICKS + max(0, last[1]) - max(0, first[1])) // TICKS
    return last[0] - first[0]


def _count_key(line: _Line, count: int) -> str:
    """The span grids' key of the group of persons' numbers of dates `count` falls in (`_count_groups`), '' where the
    zone keeps none."""
    least = 0
    for value in line.count_groups:
        if value <= count:
            least = value
    return f"{COUNT_MARK}{least}" if least else ""


def _scaled_onto(moments: "list[tuple[int, int]]", target: float) -> "list[tuple[int, int]]":
    """A person's moments on a timeline of minutes scaled from its first onto a span of `target` seconds, each later
    moment then moved by the whole hours nearest the scaled one so it keeps the minute and second of the hour its draw
    gave it (a census heaping minutes on five-minute marks keeps them), and never before the moment before it (lane
    STATS-G). A person of one moment, or whose moments all fall at its first, is returned as it is."""
    first = _instant(moments[0][0], moments[0][1])
    last = _instant(moments[len(moments) - 1][0], moments[len(moments) - 1][1])
    if len(moments) < 2 or last <= first:
        return moments
    factor = target * TICKS / (last - first)
    out = [moments[0]]
    previous = first
    for day, tick in moments[1:]:
        drawn = _instant(day, tick)
        at = first + int((drawn - first) * factor + 0.5)
        within = drawn % HOUR_TICKS
        moment = ((at - within + HOUR_TICKS // 2) // HOUR_TICKS) * HOUR_TICKS + within
        if moment < previous:
            moment += HOUR_TICKS * ((previous - moment + HOUR_TICKS - 1) // HOUR_TICKS)
        previous = moment
        on = moment // DAY_TICKS
        out += [(on, moment - on * DAY_TICKS)]
    return out


def _kept_on_weekdays(first: "list[tuple[int, int]]", trial: "list[tuple[int, int]]",
                      minute: bool) -> "list[tuple[int, int]]":
    """A stretched try's gaps moved back by whole weeks (whole days on a timeline of minutes) onto the gaps of the
    person's dates as drawn, so every date keeps the weekday and the time of day its draw gave it (lane STATS-D: the
    stretch alone moved the cases table's starts onto weekends, its share of starts on a weekend out on 7 of 9 twins,
    and the orders' later times of day, their share at night out on 8 of 9)."""
    unit = DAY_TICKS if minute else WEEK
    out = [first[0]]
    for k in range(1, len(first)):
        if minute:
            drawn = _instant(first[k][0], first[k][1]) - _instant(first[k - 1][0], first[k - 1][1])
            tried = _instant(trial[k][0], trial[k][1]) - _instant(trial[k - 1][0], trial[k - 1][1])
        else:
            drawn, tried = first[k][0] - first[k - 1][0], trial[k][0] - trial[k - 1][0]
        moved = unit * int(((tried - drawn) / unit + 0.5) // 1.0)
        if drawn + moved < 0:
            moved = -unit * (drawn // unit)
        last_day, last_second = out[len(out) - 1]
        if minute:
            at = _instant(last_day, last_second) + drawn + moved
            day = at // DAY_TICKS
            out += [(day, at - day * DAY_TICKS)]
            continue
        day, second = last_day + drawn + moved, first[k][1]
        if day == last_day and second < last_second:
            second = last_second
        out += [(day, second)]
    return out


def _fitted_dates(line: _Line, column: _Column, members: "list[int]", start: "tuple[int, int]", target: float,
                  room: int, given: "dict[str, list[str]]", positions: "dict[int, float]", snapshot: "list[int]",
                  first: "list[tuple[int, int]]") -> "list[tuple[int, int]]":
    """A person's dates whose span comes nearest `target` within `room`: its gap positions stretched by halving the
    stretch's logarithm over `SPAN_REACH` either side, each try from the same draws (`snapshot`, the stream as the
    person's first dates were drawn), so a longer stretch never spans shorter, each try's gaps kept on the weekdays
    and times of day of the dates as drawn (`_kept_on_weekdays`) (lane STATS-D)."""
    best, best_miss = first, abs(_span_of(first, line.minute) - target) if _span_of(first, line.minute) <= room else _NO_FIT
    low, high = -SPAN_REACH, SPAN_REACH
    for _try in range(SPAN_HALVINGS):
        if best_miss <= max(1.0, SPAN_CLOSE * target):
            break
        middle = 0.5 * (low + high)
        trial = _kept_on_weekdays(first, _person_dates(line, column, members, start, chain_walk.exponential(middle), given,
                                                       positions, list(snapshot)), line.minute)
        span = _span_of(trial, line.minute)
        if span <= room and abs(span - target) < best_miss:
            best, best_miss = trial, abs(span - target)
        if span > target:
            high = middle
        else:
            low = middle
    if best_miss == _NO_FIT:
        # nothing fitted the room: the shortest gaps of the person's draws
        best = _kept_on_weekdays(first, _person_dates(line, column, members, start, chain_walk.exponential(-SPAN_REACH), given,
                                                      positions, list(snapshot)), line.minute)
    return best


def _placed(line: _Line, calendar: _Calendar, last_day: int, dates: int, first_day: int, end: int, u: float,
            state: "list[int]", cache: "dict[tuple[int, ...], list[float]]") -> int:
    """The whole weeks a person's dates move by to start at a place inside its room drawn from its band's shares.

    The bin by its share (`u`), the place evenly inside the bin: a tenth of the room is far wider than any
    person's dates, so a twin person starts where the persons of its band start, never where one of them did.
    """
    band = f"{first_band_of(dates)}"
    shares = line.places[band] if band in line.places else (line.places["all"] if "all" in line.places else [])
    latest = last_day - (end - first_day)
    if dates < 2 or not shares or sum(shares) <= 0 or latest <= calendar.first_day:
        return 0
    low = _position_of(calendar, calendar.first_day)
    high = _position_of(calendar, latest)
    place = (_pick(_cumulative(shares), u) + _uniform(state)) / len(shares)
    target = min(made_up_day(calendar, low + place * (high - low), cache), latest)
    shift = WEEK * ((first_day - target + WEEK // 2) // WEEK)
    while end - shift > last_day:
        shift += WEEK
    while first_day - shift < calendar.first_day and end - shift + WEEK <= last_day:
        shift -= WEEK
    return shift


def _timeline_moments(line: _Line, column: _Column, people: "list[str]", rows: int, given: "dict[str, list[str]]",
                      scores: "dict[str, list[float]]", seed: int,
                      cache: "dict[tuple[int, ...], list[float]]",
                      room_days: "tuple[int, int] | None" = None) -> "tuple[list[int], list[int]]":
    """Each twin person's dates of the timeline column: a first date, then the person's gaps, kept in the calendar.

    A person whose dates would pass the calendar's last month is moved earlier by whole weeks (every weekday,
    clock and gap kept) to a first date drawn again from the first dates' calendar up to the latest first date
    that fits, so the persons of long spans start early as the real ones do and none piles up at the end. Each
    person's span (lane STATS-D): where its band keeps its real persons' spans (`_span_grids`), the person's gaps are
    stretched (`_fitted_dates`) so it spans what the real persons of the band span at the place its own sum of gaps
    takes among a reference of its band's sums drawn on a stream of their own (so a person already there keeps the
    dates its draws give); elsewhere a person whose dates would span longer than its room -- the
    calendar's span, or the longest span of its band's real persons where shorter (`_longest_spans`) -- is drawn
    within it.

    THE ROOM (lane STATS-F): `room_days`, the column's days as `_rooms` narrows them to its description's window,
    stands for the calendar's first and last day wherever a person is placed (None: the calendar's own). Placed in
    the months and moved into the window only afterwards (`_kept_inside`, by the whole weeks nearest nought), every
    person whose dates passed the window's end ended in its last week: the type battery's date table, its window
    ending on the first day of its last month, wrote 62 to 86 twin dates on each of its last seven days against 12 to
    19 real ones.
    """
    room_first, room_last = room_days if room_days is not None else (column.calendar.first_day,
                                                                     column.calendar.last_day)
    state = _stream(seed, column.name, "timeline")
    groups: "dict[str, list[int]]" = {}
    for row in range(rows):
        key = _bare(people[row]) if row < len(people) else ""
        if key not in groups:
            groups[key] = []
        groups[key] += [row]
    days = [_ABSENT] * rows
    seconds = [-1] * rows
    span = room_last - room_first
    firsts: "list[int]" = []
    first_keys: "list[str]" = []
    later: "list[int]" = []
    later_keys: "list[str]" = []
    for key in groups:
        members = groups[key]
        firsts += [members[0]]
        first_keys += [f"{first_band_of(len(members))}"]
        later += members[1:]
        later_keys += [f"{band_of(len(members))}"] * (len(members) - 1)
    positions = _cell_positions(scores, column.name, firsts, first_keys, state)
    gaps_at = _cell_positions(scores, column.name, later, later_keys, state)
    for row in gaps_at:
        positions[row] = gaps_at[row]
    # A REFERENCE of the persons' spans as their gaps draw them, on a stream of its own, each band's sorted (lane
    # STATS-D): a person's own span is read at its place among them, and the persons' own draws below stay the
    # writer's as they were (a person whose span is its band's at that place keeps its dates as drawn).
    reference: "dict[str, list[int]]" = {}
    if line.span_grids:
        aside = _stream(seed, column.name, "spans")
        for key in groups:
            members = groups[key]
            band = f"{first_band_of(len(members))}"
            if len(members) < 2 or band not in line.span_grids:
                continue
            opening = _opening(line, len(members))
            start = _anchored(opening, _position(positions, members[0], aside), members[0], given, aside, cache)
            drawn_span = _span_of(_person_dates(line, column, members, start, 1.0, given, positions, aside), line.minute)
            for name in (band, _count_key(line, len(members))):
                if name not in reference:
                    reference[name] = []
                reference[name] += [drawn_span]
        for band in reference:
            reference[band] = sorted(reference[band])
    unit = DAY if line.minute else 1
    for key in groups:
        members = groups[key]
        opening = _opening(line, len(members))
        start = _anchored(opening, _position(positions, members[0], state), members[0], given, state, cache)
        snapshot = list(state)
        moments = _person_dates(line, column, members, start, 1.0, given, positions, state)
        band = f"{first_band_of(len(members))}"
        room = span
        for name in (band, "all"):
            if name in line.spans:
                room = min(span, line.spans[name])
                break
        # the room in the span's unit: a person of a timeline of minutes may end on the room's last day
        room = room * unit + (unit - 1)
        if band in reference and len(members) >= 2:
            # the persons of the person's own number of dates where the zone keeps their spans (`SPANS_BY_COUNT`), else
            # its band's
            counted = _count_key(line, len(members))
            by_count = (SPANS_BY_COUNT and counted in line.span_grids and counted in reference
                        and len(reference[counted]) >= PARENT_LEAST_ROWS)
            ordered = reference[counted] if by_count else reference[band]
            own = _span_of(moments, line.minute)
            share = (_below(ordered, own - 1) + _below(ordered, own)) / (2.0 * len(ordered))
            share = min(1.0 - 0.5 / len(ordered), max(0.5 / len(ordered), share))
            by_start = f"{band}{BLOCK_MARK}{_day_block(start[1])}"
            grid = (line.span_grids[by_start] if line.minute and not line.seconds and by_start in line.span_grids
                    else line.span_grids[band])
            spans_at = _span_at(grid, share)
            if by_count:
                # ...its count's span at its place, moved by its start's block as its band's spans move by it
                pooled = _span_at(line.span_grids[band], share)
                spans_at = _span_at(line.span_grids[counted], share) * (spans_at / pooled if pooled > 0.0 else 1.0)
                held_counted = line.span_grids[counted]
                spans_at = min(spans_at, float(max(held_counted[len(held_counted) - 1], grid[len(grid) - 1])))
            target = min(float(span * unit), spans_at)
            if line.minute and SPANS_BY_START and not line.seconds:
                moments = _scaled_onto(moments, min(target, float(room)))
            else:
                moments = _fitted_dates(line, column, members, start, target, room, given, positions, snapshot,
                                        moments)
        elif line.minute and SPANS_BY_START and not line.seconds and _span_of(moments, line.minute) > room:
            moments = _scaled_onto(moments, float(room))
        elif _span_of(moments, line.minute) > room:
            moments = _fitted_dates(line, column, members, start, float(room), room, given, positions, snapshot,
                                    moments)
        first_day = moments[0][0]
        end = moments[len(moments) - 1][0]
        shift = _placed(line, opening.calendar, room_last, len(members), first_day, end,
                        _position(positions, members[0], state), state, cache)
        if end - shift > room_last:
            latest = room_last - (end - first_day)
            if latest >= opening.calendar.first_day:
                wanted = made_up_day(opening.calendar, _uniform(state) * _position_of(opening.calendar, latest), cache)
                wanted = min(wanted, latest)
                shift = WEEK * ((first_day - wanted + WEEK - 1) // WEEK)
            else:
                shift = max(0, WEEK * ((first_day - room_first) // WEEK))
        # ...and every date of the person inside the column's real months: the whole weeks above round a first date
        # placed near the first month a few days before it (batch 4z: 6 dates on the cases table, 1 on the accounts
        # table), so the move nearest them that keeps the person inside is taken (`_move_within`).
        inside_move = _move_within(room_first - first_day, room_last - end, -shift)
        if inside_move is not None:
            shift = -inside_move
        for row, (day, second) in zip(members, moments):
            days[row] = day - shift
            seconds[row] = second
    return days, seconds


def _widths(keys: "list[list[object]]") -> str:
    """The width the column's cells show most (by share), the product's default where none shows one."""
    best, chosen = -1, parsing.DEFAULT_FIELD_WIDTH
    for key in keys:
        width, share = key[0], key[6]
        if isinstance(width, str) and width and isinstance(share, int) and share > best:
            best, chosen = share, width
    return chosen


# THE WIDTH A MADE-UP DATE IS WRITTEN WITH (the Windows bundle workflow's trial). A spelling's width word is read
# off one cell (`spelling_of`), and it says only what that cell's fields could show: a field of ten or more shows no
# width, so `7/29/2021` is counted `first-field-unpadded`, and `10/10/2020` under no word at all. Dealt to a made-up
# date whose day is below ten, the field the word never decided took `parsing.pair_widths`' padded default, so a
# column every real cell of which writes `m/d/yyyy` was written `7/03/2021` on 1,460 twin cells of 20,000, a
# convention neither the table nor the description's twin holds, and validate missed the column's width census (its
# one published word and the unnamed remainder). `_width_written` writes each made-up date with a word the
# column's own cells showing the same fields are written with (`_width_pools`).
WIDTH_BOTH = "both"
WIDTH_FIRST = "first"
WIDTH_SECOND = "second"


def _width_kind(word: object) -> str:
    """Which fields a width word decides: `WIDTH_BOTH` for a joint word, `WIDTH_FIRST` or `WIDTH_SECOND` for a
    one-field word, '' for anything else (a cell that showed no width)."""
    if word in parsing.FIELD_WIDTH_STYLES_BOTH:
        return WIDTH_BOTH
    if word in parsing.FIELD_WIDTH_STYLES_FIRST:
        return WIDTH_FIRST
    if word in parsing.FIELD_WIDTH_STYLES_SECOND:
        return WIDTH_SECOND
    return ""


def _width_pools(keys: "list[list[object]]", weighted: bool) -> "dict[str, dict[str, int]]":
    """The width words a column's cells are written with, by the fields each shows: for `WIDTH_BOTH` the joint words
    of the cells whose two fields show a width, for `WIDTH_FIRST` and `WIDTH_SECOND` the one-field words of the cells
    where only that field does, each with its weight (the key's share where `weighted`, one a key otherwise: the
    description's twin's keys, one a cell). A key whose width is no word of the census is passed over.

    Raises DatesError where a key's width is not text (a damaged zone, as `_word`); no I/O.
    """
    pools: "dict[str, dict[str, int]]" = {WIDTH_BOTH: {}, WIDTH_FIRST: {}, WIDTH_SECOND: {}}
    for key in keys:
        if not isinstance(key, list) or len(key) < 1:
            continue
        word = _word(key[0])
        kind = _width_kind(word)
        if not kind:
            continue
        weight = 1
        if weighted:
            weight = key[6] if len(key) > 6 and isinstance(key[6], int) and not isinstance(key[6], bool) else 0
        pool = pools[kind]
        pool[word] = (pool[word] if word in pool else 0) + weight
    return pools


def _width_agrees(candidate: str, kind: str, decided: str, padded: "tuple[bool, bool]") -> bool:
    """Whether a candidate word of the pool `kind` pads each field the dealt word decided (`decided`, its kind) and
    the made-up date shows as that word pads it."""
    first, second = parsing.pair_widths(candidate)
    if kind == WIDTH_FIRST:
        return decided not in (WIDTH_BOTH, WIDTH_FIRST) or (candidate == parsing.WIDTH_FIRST_FIELD_PADDED) == padded[0]
    if kind == WIDTH_SECOND:
        return decided not in (WIDTH_BOTH, WIDTH_SECOND) or (candidate == parsing.WIDTH_SECOND_FIELD_PADDED) == padded[1]
    if decided in (WIDTH_BOTH, WIDTH_FIRST) and first != padded[0]:
        return False
    return not (decided in (WIDTH_BOTH, WIDTH_SECOND) and second != padded[1])


def _width_written(word: str, fallback: str, month: int, date: int, member: str,
                   pools: "dict[str, dict[str, int]] | None", state: "list[int] | None" = None) -> str:
    """The width word a made-up date of `member` is written with, `word` being the dealt spelling's ('' where its
    cell showed none) and `fallback` the column's (`_widths`).

    `word` (else `fallback`) where every field this date shows is a field `word` decided and comes out as the
    column's cells showing the same fields write it, or where no such cell is known (`pools`, `_width_pools`).
    Otherwise -- a shown field `word` never decided, which `parsing.pair_widths` would write padded, or a decided one
    no such cell writes -- one of the words of those cells that pad every field `word` decided as `word` does (all of
    them where none does), drawn from `state` in proportion to their weights, so a column written both ways keeps
    its share of each on the cells showing the same fields; with no `state`, the heaviest (ties to the first in
    sorted order). A one-field word chosen is given as the joint word that pads its field so (the other field is ten
    or more there and shows nothing). Only the members with two numeric fields of either width are resolved, and the
    layouts with two flexible fields (`{M}` and `{D}`, lane FIXF1), read in the layout's own order.

    Raises nothing; no I/O; deterministic (a function of its arguments and the stream's state, which it advances
    only where it draws among two words or more).
    """
    given = word or fallback
    if pools is None:
        return given
    if member in parsing.VARIABLE_WIDTH_MEMBERS:
        values = (month, date) if member in parsing.MONTH_FIRST_MEMBERS else (date, month)
    elif parsing.is_layout_name(member) and parsing.layout_flexible(member) == 2:
        # ...a layout's two flexible fields, its month and its day in the layout's own order (lane FIXF1).
        values = _layout_flexible_values(member, month, date)
    else:
        return given
    shows = (values[0] < 10, values[1] < 10)
    if not shows[0] and not shows[1]:
        return given
    padded = parsing.pair_widths(given)
    decided = _width_kind(word)
    covered = decided == WIDTH_BOTH
    if shows[0] and shows[1]:
        kind, written = WIDTH_BOTH, parsing.joint_width(padded[0], padded[1])
    elif shows[0]:
        kind, written = WIDTH_FIRST, parsing.field_width_word(1, padded[0])
        covered = covered or decided == WIDTH_FIRST
    else:
        kind, written = WIDTH_SECOND, parsing.field_width_word(2, padded[1])
        covered = covered or decided == WIDTH_SECOND
    pool = pools[kind] if kind in pools else {}
    if not pool or (covered and written in pool):
        return given
    candidates: "list[str]" = []
    for agreeing in (True, False):
        for candidate in sorted(pool):
            if pool[candidate] > 0 and (not agreeing or _width_agrees(candidate, kind, decided, padded)):
                candidates += [candidate]
        if candidates:
            break
    if not candidates:
        return given
    chosen = candidates[0]
    if len(candidates) > 1 and state is not None:
        chosen = candidates[_pick(_cumulative([pool[candidate] for candidate in candidates]), _uniform(state))]
    elif len(candidates) > 1:
        for candidate in candidates:
            if pool[candidate] > pool[chosen]:
                chosen = candidate
    return chosen if kind == WIDTH_BOTH else parsing.width_of_field_word(chosen)


def _spelled_text(day: int, tick: int, member: str, key: "list[object]", fallback: str,
                  pools: "dict[str, dict[str, int]] | None" = None, state: "list[int] | None" = None) -> str:
    """A moment (an instant) written in one of the column's spellings: moved into the spelling's offset, its clock at
    the spelling's step and its fraction of a second the moment's own, to the spelling's figures (cut, never rounded,
    so two moments in order are written in order); its fields at the width `_width_written` gives where `pools` (the
    column's widths, `_width_pools`) is given, its draws from `state` (the column's own width stream)."""
    if parsing.is_layout_name(member):
        return _layout_spelled(day, tick, member, key, fallback, pools, state)
    width, style, mark, form, figures, offset = key[0], key[1], key[2], key[3], key[4], key[5]
    written_offset = _word(offset)
    shift = _offset_seconds(written_offset) if tick >= 0 else 0
    if shift:
        moved = day * DAY_TICKS + tick + shift * TICKS
        day, tick = moved // DAY_TICKS, moved % DAY_TICKS
    year, month, date = parsing.civil_from_days(day)
    width = _width_written(_word(width), fallback, month, date, member, pools, state)
    half = parsing.written_date(year, month, date, member, _word(width) or fallback, _word(style))
    clock_form = _word(form)
    if not clock_form or tick < 0:
        return half
    step = parsing.clock_step(clock_form)
    clock = parsing.clock_spelling((tick // TICKS) // step, clock_form)
    if isinstance(figures, int) and figures > 0:
        nine = f"{tick % TICKS:09d}"
        clock = f"{clock}.{nine[:figures]}{'0' * max(0, figures - 9)}"
    return f"{half}{_word(mark)}{clock}{written_offset}"


def _layout_flexible_values(member: str, month: int, date: int) -> "tuple[int, int]":
    """The month and the day of a date as a layout's two flexible fields (`{M}`, `{D}`) stand, in the layout's order
    (lane FIXF1): `(month, date)` for `{M}/{D}/{YY}`, `(date, month)` for `{D}.{M}.{YYYY}`."""
    items = parsing.layout_items(member)
    found: "list[int]" = []
    for kind, field in items if items is not None else ():
        bare = field[: len(field) - 1] if field[len(field) - 1: len(field)] == "?" else field
        if kind == "f" and bare == "M":
            found += [month]
        elif kind == "f" and bare == "D":
            found += [date]
    return (found[0], found[1]) if len(found) == 2 else (month, date)


def _layout_spelled(day: int, tick: int, member: str, key: "list[object]", fallback: str,
                    pools: "dict[str, dict[str, int]] | None", state: "list[int] | None") -> str:
    """A moment written in a layout column's own spelling (lane FIXF1): moved into the key's offset, its flexible
    fields at the width `_width_written` gives, every other field as the layout writes it (`parsing.written_layout_date`:
    the two-figure year in its window, the hour on its dial with its marker, the weekday the date's own, the fraction
    as that writer writes it). A moment with no clock is written at the layout's midnight."""
    width, figures, offset = key[0], key[4], key[5]
    written_offset = _word(offset)
    shift = _offset_seconds(written_offset) if tick >= 0 else 0
    if shift:
        moved = day * DAY_TICKS + tick + shift * TICKS
        day, tick = moved // DAY_TICKS, moved % DAY_TICKS
    year, month, date = parsing.civil_from_days(day)
    word = _width_written(_word(width), fallback, month, date, member, pools, state)
    canonical = f"{year:04d}-{month:02d}-{date:02d}"
    if tick >= 0 and parsing.layout_has_clock(member):
        second = tick // TICKS
        canonical = f"{canonical} {second // 3600:02d}:{(second % 3600) // 60:02d}:{second % 60:02d}"
    return parsing.written_layout_date(member, canonical, written_offset if tick >= 0 else "", _word(word) or fallback,
                                       figures if isinstance(figures, int) and not isinstance(figures, bool) else 0)


def _spelled_count(day: int, second: int, member: str, form: "dict[str, object]", state: "list[int]") -> str:
    places, trimmed, significant, exponent, mark = (form["places"], form["trimmed"], form["significant"],
                                                     form["exponent"], form["mark"])
    contacts: "dict[str, int] | None" = None
    contact = date_counts.NO_CONTACT
    if "contacts" in form:
        shares = form["contacts"]
        if isinstance(shares, list) and shares:
            words = [_word(item[0]) for item in shares if isinstance(item, list)]
            weights = _cumulative([item[1] for item in shares if isinstance(item, list) and isinstance(item[1], int)])
            contacts = {word: 1 for word in words}
            contact = words[_pick(weights, _uniform(state))] if weights and weights[len(weights) - 1] > 0 else contact
    built = date_counts.CountForm(int(typing.cast("int", places)), trimmed is True,
                                  significant if isinstance(significant, int) else None, exponent is True,
                                  _word(mark), contacts)
    written = date_counts.written_for(member, _instant(day, second), date_counts.NANOSECOND, built, contact)
    return written if written is not None else ""


def _handed(zone: "dict[str, object]") -> "frozenset[str]":
    """The columns a level's zone is handed and never draws or moves (`Census.given`, lane DATES); none in any other."""
    listed = zone["given"] if "given" in zone else None
    return frozenset(_word(name) for name in listed) if isinstance(listed, list) else frozenset()


def _ordered(zone: "dict[str, object]", moments: "dict[str, tuple[list[int], list[int]]]",
             seed: "int | None" = None, people: "list[str] | None" = None) -> None:
    """Every ordering the real table never breaks (an earlier column at or before a later one) held in the twin, and
    where `ORDERS_NEARLY` every order of two columns' days it nearly always keeps (`orders_near`), by the day.

    The later column's date is lifted to the earlier's where the twin breaks it -- a near order's by whole days, its
    time of day kept, and first, so an order no real row breaks has the last word; where `SPACING_KEPT`, the dates
    chained to the lifted one move with it (`_carried`), so the intervals of the row's chains stand. Where `seed` is
    given and the zone holds clock links (`CLOCKS_LINKED`), they are held between the two (`_links_applied`, one time
    for the rows holding one date of a column for one person of `people`): a time linked to its partner's day stands
    on the right side of it before an order no real row breaks would lift the partner onto its minute. A date the
    zone was handed (`_handed`) is never moved: the earlier date goes back to it (a birth to the first row)."""
    pairs = _order_pairs(zone)
    handed = _handed(zone)
    children: "dict[str, list[str]]" = {}
    minute_scale: "dict[str, bool]" = {}
    entries = zone["columns"] if SPACING_KEPT and "columns" in zone and "order" in zone else None
    if isinstance(entries, dict):
        order = [_word(name) for name in typing.cast("list[object]", zone["order"])]
        _heads, children = _chains_of(entries, order, handed)
        for name in order:
            chain = _object(entries[name])["chain"]
            minute_scale[name] = isinstance(chain, dict) and chain["scale"] == "minute"
    _pairs_held([pair for pair in pairs if pair[2]], moments, children, minute_scale, handed=handed)
    if seed is not None and CLOCKS_LINKED and "clock_links" in zone and "columns" in zone and "order" in zone:
        _links_applied(zone, moments, seed, people=people)
    _pairs_held([pair for pair in pairs if not pair[2]], moments, children, minute_scale,
                entries if isinstance(entries, dict) else None, seed, handed)


# AN ORDER NO REAL ROW BREAKS IS HELD BY A REAL GAP, NOT A SHARED MINUTE (lane FIXI1; lane FIXF1's carried item 9).
# Where the twin breaks such an order, the later date was lifted onto the earlier's very minute: an anesthesia's stop,
# chained to the patient's leaving the room, lifted onto its start, chained to the entering, so 0.49 per cent of the
# perioperative record's twin anesthesias lasted no minute (real none). Where the later column is chained to its
# reference by minutes, the writer now draws its gap again from its chain's real gaps, truncated to those that put it
# after the earlier date (`_link_drawn`, one draw a broken row of a stream of the seed and the column's name), its own
# chained dates moving with it; only where no real gap does is it lifted, as before. Off, as release 40l.
ORDERS_DRAWN = True


def _pairs_held(pairs: "list[tuple[str, str, bool]]", moments: "dict[str, tuple[list[int], list[int]]]",
                children: "dict[str, list[str]]", minute_scale: "dict[str, bool]",
                entries: "dict[str, object] | None" = None, seed: "int | None" = None,
                handed: "typing.Collection[str]" = ()) -> None:
    """`_ordered`'s lift over the given orders, in their order (in place); where `entries` and `seed` are given
    (`ORDERS_DRAWN`), an order no real row breaks whose later column is chained by minutes is held by a gap of that
    chain drawn after the earlier date where one is. A later date of ``handed`` stays, the earlier one brought back to
    it (`_brought_back`)."""
    for first, second, by_day in pairs:
        if first not in moments or second not in moments:
            continue
        if second in handed:
            if first not in handed:
                _brought_back(moments, children, minute_scale, first, second, by_day)
            continue
        first_days, first_seconds = moments[first]
        second_days, second_seconds = moments[second]
        carries = second in children
        grid: "list[int]" = []
        reference = ""
        state: "list[int]" = []
        if (ORDERS_DRAWN and entries is not None and seed is not None and not by_day and second in minute_scale
                and minute_scale[second]):
            chain = _object(_object(entries[second])["chain"])
            reference = _word(chain["reference"])
            if reference in moments:
                grid = _numbers(chain["grid"])
                state = _stream(seed, second, "order")
        for row in range(len(first_days)):
            if first_days[row] == _ABSENT or second_days[row] == _ABSENT:
                continue
            was = (second_days[row], second_seconds[row])
            if grid and second_seconds[row] >= 0 and first_seconds[row] >= 0 and _instant(
                    second_days[row], second_seconds[row]) < _instant(first_days[row], first_seconds[row]):
                reference_day, reference_tick = moments[reference][0][row], moments[reference][1][row]
                if reference_day != _ABSENT and reference_tick >= 0:
                    start = _instant(reference_day, reference_tick)
                    gap = _link_drawn(grid, _instant(first_days[row], first_seconds[row]) - start + 1, grid[-1],
                                      _uniform(state))
                    if gap is not None:
                        moved = start + gap
                        second_days[row], second_seconds[row] = moved // DAY_TICKS, moved % DAY_TICKS
                        if carries:
                            _carried(moments, children, minute_scale, second, row, was,
                                     (second_days[row], second_seconds[row]))
                        continue
            if by_day:
                # ...a near order by whole days: the later date onto the earlier's day, its own time of day kept.
                if second_days[row] >= first_days[row]:
                    continue
                second_days[row] = first_days[row]
            elif second_days[row] < first_days[row]:
                second_days[row] = first_days[row]
                if second_seconds[row] >= 0:
                    second_seconds[row] = max(second_seconds[row], first_seconds[row])
            elif second_days[row] == first_days[row] and 0 <= second_seconds[row] < first_seconds[row]:
                second_seconds[row] = first_seconds[row]
            else:
                continue
            if carries:
                _carried(moments, children, minute_scale, second, row, was, (second_days[row], second_seconds[row]))


def _brought_back(moments: "dict[str, tuple[list[int], list[int]]]", children: "dict[str, list[str]]",
                  minute_scale: "dict[str, bool]", first: str, second: str, by_day: bool) -> None:
    """The dates of `first` past those of `second` brought back onto them (`_pairs_held`'s lift the other way round,
    for a later date handed to the writer: lane DATES), its chained dates with it. In place."""
    first_days, first_seconds = moments[first]
    second_days, second_seconds = moments[second]
    for row in range(len(first_days)):
        if first_days[row] == _ABSENT or second_days[row] == _ABSENT:
            continue
        was = (first_days[row], first_seconds[row])
        clocked = first_seconds[row] >= 0 and second_seconds[row] >= 0 and not by_day
        if first_days[row] > second_days[row]:
            first_days[row] = second_days[row]
            if clocked:
                first_seconds[row] = min(first_seconds[row], second_seconds[row])
        elif clocked and first_days[row] == second_days[row] and first_seconds[row] > second_seconds[row]:
            first_seconds[row] = second_seconds[row]
        else:
            continue
        if first in children:
            _carried(moments, children, minute_scale, first, row, was, (first_days[row], first_seconds[row]))


def _carried(moments: "dict[str, tuple[list[int], list[int]]]", children: "dict[str, list[str]]",
             minute_scale: "dict[str, bool]", name: str, row: int, was: "tuple[int, int]",
             now: "tuple[int, int]") -> None:
    """The dates chained to `name` (at any depth) moved on one row with its move from `was` to `now` (`SPACING_KEPT`):
    by the same instant where a column's chain is minute-scale and the three write a clock, else by the same number of
    days, its own time of day kept; each carrying its own chained dates in turn."""
    for child in children[name] if name in children else []:
        if child not in moments:
            continue
        days, ticks = moments[child]
        if days[row] == _ABSENT:
            continue
        before = (days[row], ticks[row])
        if minute_scale[child] and ticks[row] >= 0 and was[1] >= 0 and now[1] >= 0:
            moved = _instant(days[row], ticks[row]) + _instant(now[0], now[1]) - _instant(was[0], was[1])
            days[row], ticks[row] = moved // DAY_TICKS, moved % DAY_TICKS
        else:
            days[row] = days[row] + now[0] - was[0]
        if (days[row], ticks[row]) != before:
            _carried(moments, children, minute_scale, child, row, before, (days[row], ticks[row]))


_WEEK = 7
_WEEKS_AT_MOST = 600
_DAYS_NEAR = 62
_FAR = 1 << 40


# EVERY TWIN DATE IN ITS COLUMN'S REAL MONTHS (lane IN-5, batch 4zz): a date column's calendar holds the months the
# real column held dates in, from its first month's first day to its last month's last day, and no twin date lies
# outside them. Measured on batch 4z's line, the moves that hold the description's twin's months moved whole persons
# by weeks with no regard to the calendar's ends: the Windows bundle's visits table 12 visit dates of 11 persons up to
# 44 days before the real first month, the battery's cases table 42 dates up to 212 days outside, its accounts table
# 10 dates up to 1,308 days past the real last month (persons moved far to fill a short month, their later dates
# carried past the end); and a person's first date placed by whole weeks a few days before the first month (6 dates
# on the cases table, 1 on the accounts table). Each move now stays inside the room its dates leave
# (`_room_of`, `_move_within`), and a last pass (`_kept_inside`) brings any date still outside in with its person or
# its row's chain, so every gap and order within them stands.
#
# AND INSIDE THE DESCRIPTION'S WINDOW (lane STATS-E). A real column whose dates end early in their last month (a table
# drawn on the first of a month) or start late in their first leaves the twin a room past them: the type battery's
# date table, whose real dates run from 1 January 2021 to 1 January 2024 (19 rows on that last day), held 149 to 211
# twin dates in January 2024 on releases 36 and 37, past the high tail's boundary its description publishes (31
# December 2023, 19 rows beyond it): validate's weekday census, counted between the two boundaries, then read every
# weekday about 25 short of the description's on average, and on release 37's twin Saturday 149 short, past its
# window. The generate step gives the writer each date column's window as its description publishes it
# (`window_days`: the outermost value each tail publishes, on a column described by the day or finer), and a column's
# room is its months narrowed to that window: what lands outside it moves in as a date outside the months does.


def window_days(low: "str | None", high: "str | None") -> "tuple[int, int]":
    """A column's window as days (`_rooms`): from `low` to `high`, each the canonical text of a date (its first ten
    characters read as year, month and day) or None, which leaves that end open."""
    ends: "list[int]" = [-_FAR, _FAR]
    for at, text in ((0, low), (1, high)):
        if text is None or len(text) < 10 or text[4:5] != "-" or text[7:8] != "-":
            continue
        digits = text[0:4] + text[5:7] + text[8:10]
        if [ch for ch in digits if ch not in "0123456789"]:
            continue
        year, month, day = int(digits[0:4]), int(digits[4:6]), int(digits[6:8])
        if 1 <= month <= 12 and 1 <= day <= _days_in(year, month):
            ends[at] = parsing.days_from_civil(year, month, day)
    return ends[0], ends[1]


# A WINDOW NARROWS A COLUMN'S ROOM ONLY WHERE FOUR WEEKS ARE LEFT IN IT (release 38's outside review, item 4): a date
# keeps its weekday and moves by whole weeks, so the day of the month is made up among the room's days of that weekday;
# a window of one day (a table of one day's times, each written by eleven rows, publishes both tails) left that day
# alone, and every twin cell took the real day and time. Under `WINDOW_LEAST_DAYS` days the room stays the months.
WINDOW_LEAST_DAYS = 28


def _rooms(entries: "dict[str, object]", names: "list[str]",
           windows: "dict[str, tuple[int, int]] | None" = None) -> "dict[str, tuple[int, int]]":
    """Each column's real months as its first and last day (its calendar's first month's first day, its last month's
    last day), narrowed to its description's window where `windows` gives one inside them and the narrowed room keeps
    at least `WINDOW_LEAST_DAYS` days: the days a twin date of that column may take."""
    out: "dict[str, tuple[int, int]]" = {}
    for name in names:
        calendar = _prepared_calendar(_object(entries[name])["calendar"])
        first, last = calendar.first_day, calendar.last_day
        if windows is not None and name in windows:
            low, high = windows[name]
            if min(last, high) - max(first, low) + 1 >= WINDOW_LEAST_DAYS:
                first, last = max(first, low), min(last, high)
        out[name] = (first, last)
    return out


def days_of_column(zone: "dict[str, object]", name: str,
                   windows: "dict[str, tuple[int, int]] | None" = None) -> "tuple[int, int]":
    """The first and the last day a twin date of one column of a zone may take (`_rooms`). Raises DatesError on a
    damaged zone."""
    return _rooms(_object(zone["columns"]), [name], windows)[name]


def _room_of(moments: "dict[str, tuple[list[int], list[int]]]", names: "list[str]",
             rooms: "dict[str, tuple[int, int]]", rows: "list[int]") -> "tuple[int, int]":
    """The moves, in days (the least and the most), that keep every date of `rows` in each of the columns `names`
    inside its column's real months (`rooms`); (-_FAR, _FAR) where the rows hold no date. The least above the most
    where no single move does (dates spread wider than their months)."""
    low, high = -_FAR, _FAR
    for name in names:
        if name not in moments or name not in rooms:
            continue
        first, last = rooms[name]
        own = moments[name][0]
        for row in rows:
            day = own[row]
            if day == _ABSENT:
                continue
            if first - day > low:
                low = first - day
            if last - day < high:
                high = last - day
    return low, high


def _move_within(low: int, high: int, wanted: int = 0) -> "int | None":
    """The move nearest `wanted` between `low` and `high` (days): `wanted` itself, else whole weeks from it (every
    weekday and clock kept), else, where no whole week fits, the nearest day that does (the weekday given up for
    those dates alone). None where no move fits at all."""
    if low > high:
        return None
    if low <= wanted <= high:
        return wanted
    if wanted < low:
        weeks = wanted + _WEEK * ((low - wanted + _WEEK - 1) // _WEEK)
        return weeks if weeks <= high else low
    weeks = wanted - _WEEK * ((wanted - high + _WEEK - 1) // _WEEK)
    return weeks if weeks >= low else high


def _chains_of(entries: "dict[str, object]", order: "list[str]",
               handed: "typing.Collection[str]" = ()) -> "tuple[list[str], dict[str, list[str]]]":
    """The columns heading their own chain, in the zone's order, and each column's chained columns. A column of
    ``handed`` never moves (`_handed`): it heads nothing, and a column chained to it heads its own chain."""
    children: "dict[str, list[str]]" = {}
    heads: "list[str]" = []
    for name in order:
        if name in handed:
            continue
        link = _prepared_chain(_object(entries[name])["chain"])
        if link is None or link.reference in handed:
            heads += [name]
        elif link.reference in children:
            children[link.reference] += [name]
        else:
            children[link.reference] = [name]
    return heads, children


def _kept_inside(entries: "dict[str, object]", order: "list[str]", timeline_column: str,
                 moments: "dict[str, tuple[list[int], list[int]]]", groups: "list[list[int]] | None",
                 windows: "dict[str, tuple[int, int]] | None" = None, handed: "typing.Collection[str]" = ()) -> int:
    """Every twin date brought inside its column's real months, the dates that move together moved together.

    The dates that move together are a person's dates of the timeline
    column and of every column chained to it (`groups`), else one row's
    dates of a column heading its own chain and of the columns chained to
    it. Where any of them lies outside its column's months, all of them
    move by the whole weeks nearest nought that bring every one inside
    (the nearest days where no whole week fits: `_move_within`), so each
    gap, order and clock among them stands. Dates spread wider than their
    months (no move fits) are each put at their own column's nearest end.
    Returns how many dates were moved or put so; a fixed function of its
    inputs; no I/O. A date handed to the writer (``handed``) stays.
    """
    rooms = _rooms(entries, order, windows)
    heads, children = _chains_of(entries, order, handed)
    changed = 0
    for name in heads:
        if name not in moments:
            continue
        names = [name] + _descendants(name, children)
        # Only the rows holding a date outside are read row by row: a column whose different days all lie inside
        # its months (the set of them, held once a value) is passed whole.
        outside: "set[int]" = set()
        for each in names:
            if each not in moments:
                continue
            first, last = rooms[each]
            own_days = moments[each][0]
            different = set(own_days) - {_ABSENT}
            if not different or (min(different) >= first and max(different) <= last):
                continue
            outside |= {row for row in range(len(own_days))
                        if own_days[row] != _ABSENT and not first <= own_days[row] <= last}
            del different
        if not outside:
            continue
        units = ([group for group in groups if [row for row in group if row in outside]]
                 if name == timeline_column and groups is not None else [[row] for row in sorted(outside)])
        for unit in units:
            low, high = _room_of(moments, names, rooms, unit)
            if low <= 0 <= high:
                continue
            move = _move_within(low, high)
            for each in names:
                if each not in moments:
                    continue
                first, last = rooms[each]
                own_days = moments[each][0]
                for row in unit:
                    day = own_days[row]
                    if day == _ABSENT:
                        continue
                    placed = day + move if move is not None else min(max(day, first), last)
                    if placed != day:
                        own_days[row] = placed
                        changed += 1
    return changed


def _month_key(day: int, cache: "dict[int, tuple[int, int, int]]") -> int:
    year, month, _date = _civil(day, cache)
    return year * 12 + month - 1


def _rule_of(given: "list[str]", member: str) -> "offset_rules.Rule | None":
    """The daylight-saving rule the description's twin's stamps of a column follow (`offset_rules.rule_of`), or None."""
    pairs: "list[tuple[str, str]]" = []
    for cell in given:
        if not _bare(cell):
            continue
        found = parsing.parse_datetime(_bare(cell), member)
        if found is not None:
            pairs += [(found[0], found[1])]
    if not pairs:
        return None
    return offset_rules.parsed_rule(offset_rules.rule_of(pairs))


def _summer(day: int, tick: int, rule: "offset_rules.Rule | None") -> int:
    """1 where the rule puts its summer offset in force at the instant (`day`, `tick` from 1970 UTC), else 0."""
    if rule is None:
        return 0
    instant = day * DAY + (tick // TICKS if tick >= 0 else 0)
    return 1 if offset_rules.offset_at(rule, instant) != rule.standard else 0


def _bin(day: int, tick: int, rule: "offset_rules.Rule | None", cache: "dict[int, tuple[int, int, int]]") -> int:
    """A date's month, and, where the column follows an offset rule, the part of the month it falls in: before the
    rule's change in that month or after it (two bins a month, in the order of the calendar)."""
    if rule is None:
        return _month_key(day, cache) * 2
    _year, _month, date = _civil(day, cache)
    phase = 1 if _summer(day, tick, rule) != _summer(day - (date - 1), 0, rule) else 0
    return _month_key(day, cache) * 2 + phase


def _months_held(days: "list[int]", seconds: "list[int]", targets: "list[int]",
                 cache: "dict[int, tuple[int, int, int]]", rule: "offset_rules.Rule | None" = None,
                 chained: "tuple[dict[str, tuple[list[int], list[int]]], list[str], dict[str, tuple[int, int]]] | None"
                 = None) -> "list[int]":
    """Each row's move, in whole weeks, that gives a column's dates exactly the months of `targets` (one month a date
    of the description's twin), the earliest date the earliest month; nought where a date stays or is absent.

    A move of whole weeks keeps each date's weekday and clock and changes
    only its day of the month (made up in any case) and, where its month
    differs from the month its rank asks for, its month: the date lands on
    one of that month's days of its weekday, chosen by a fixed hash of the
    row, as the dates zone makes up a day (so no date piles at a month's
    first or last week); where no whole week reaches its bin (a part of a
    month before or after an offset rule's change, fewer than seven days),
    the nearest day in it, its clock kept. `chained`, where given (the
    moments, the column and the columns chained to it, and their real
    months), bounds a row's moves to those that keep each of its dates
    inside its own column's real months (`_room_of`): a move outside them
    is never taken (the row then keeps its date where no landing fits).
    """
    moves = [0 for _row in range(len(days))]
    ordered = sorted((days[row], seconds[row], row) for row in range(len(days)) if days[row] != _ABSENT)
    count = len(ordered)
    wanted = sorted(targets)
    if not count or not wanted:
        return moves
    for rank in range(count):
        day, second, row = ordered[rank]
        goal = wanted[min(len(wanted) - 1, (rank * len(wanted)) // count)]
        own = _bin(day, second, rule, cache)
        if own == goal:
            continue
        step = _WEEK if goal > own else -_WEEK
        moved = day
        landing: "list[int]" = []
        for _week in range(_WEEKS_AT_MOST):
            moved += step
            here = _bin(moved, second, rule, cache)
            if here == goal:
                landing += [moved - day]
            elif landing or (here // 2 > goal // 2 if step > 0 else here // 2 < goal // 2):
                break
        low, high = _room_of(chained[0], chained[1], chained[2], [row]) if chained is not None else (-_FAR, _FAR)
        landing = [move for move in landing if low <= move <= high]
        if landing:
            moves[row] = landing[_mixed((row << 4) + len(landing)) % len(landing)]
            continue
        # A part of a month no whole week reaches (the days before an offset rule's change in a month, fewer than
        # seven): the nearest day that is in it, its clock kept and its weekday given up.
        for distance in range(1, _DAYS_NEAR + 1):
            ahead = distance * (1 if step > 0 else -1)
            if low <= ahead <= high and _bin(day + ahead, second, rule, cache) == goal:
                moves[row] = ahead
                break
            if low <= -ahead <= high and _bin(day - ahead, second, rule, cache) == goal:
                moves[row] = -ahead
                break
    return moves


_PERSON_WEEKS = (1, 2, 3, 4, 6, 9, 13, 20, 26)
_PERSON_PASSES = 6


def _gap_after(surplus: "dict[int, int]", leaving: "list[int]", arriving: "list[int]", squared: bool = False) -> int:
    """How much the summed distance from the target months changes when dates leave and arrive at these months: the
    summed absolute surpluses, or, `squared` (lane MONTHS), the summed squared surpluses -- so a person whose dates leave
    a month far over its count and land in months near theirs is moved, which the absolute sum reads as no gain."""
    change: "dict[int, int]" = {}
    for month in leaving:
        change[month] = (change[month] if month in change else 0) - 1
    for month in arriving:
        change[month] = (change[month] if month in change else 0) + 1
    total = 0
    for month in change:
        before = surplus[month] if month in surplus else 0
        if squared:
            total += (before + change[month]) * (before + change[month]) - before * before
        else:
            total += abs(before + change[month]) - abs(before)
    return total


@dataclasses.dataclass(frozen=True)
class _Clocked:
    """What `_clock_safe` reads of a timeline whose persons are moved in local time (`_held_months`): the moments as
    drawn, the columns moved together, each column's change of clocks, each person's rows, the rule's years, and each
    column's room as the writer's last pass holds it (`_rooms`, `_kept_inside`)."""

    moments: "dict[str, tuple[list[int], list[int]]]"
    names: "list[str]"
    clocks: "dict[str, offset_rules.Rule]"
    groups: "list[list[int]]"
    memo: "dict[tuple[str, int, int], tuple[int, int]]"
    rooms: "dict[str, tuple[int, int]] | None" = None


def _allowed_move(clocked: "_Clocked | None", at: int, move: int) -> bool:
    """Whether the person at `at` of `clocked.groups` may stand moved by `move` days (`_clock_safe`); always where no
    change of clocks is read (`clocked` None)."""
    if clocked is None:
        return True
    return _clock_safe(clocked.moments, clocked.names, clocked.clocks, clocked.groups[at], move, clocked.memo,
                       clocked.rooms)


def _persons_months_held(days: "list[int]", groups: "list[list[int]]", targets: "list[int]",
                         cache: "dict[int, tuple[int, int, int]]", seconds: "list[int] | None" = None,
                         rule: "offset_rules.Rule | None" = None,
                         rooms: "list[tuple[int, int]] | None" = None, squared: bool = False,
                         clocked: "_Clocked | None" = None) -> "list[int]":
    """Each row's move, in whole weeks and the same for every row of a person, that brings a person timeline's months
    to `targets` (one month a date of the description's twin): passes in which each person takes the move among
    `_PERSON_WEEKS` (weeks, earlier or later) that most closes the distance, then persons of one date moved from a
    month that holds too many to one that holds too few. Every weekday, clock and gap within a person stands.

    `rooms`, where given, names each person's moves (the least and the most, in days) that keep every one of its
    dates, of the timeline and of each column chained to it, inside its column's real months: a person starting
    outside them is first moved inside (`_move_within`), and no later move leaves them (lane IN-5, batch 4zz).

    `squared` (lane MONTHS: the months of the zone's own calendar) weighs a move by the summed squared surpluses
    (`_gap_after`): at a busy month near the calendar's end the absolute sum found no move for a person of several
    dates whose later dates stood past the busy month (the catalogue's admissions: November 1,398 against 1,859).

    `clocked`, where given (lane MONTHS's moves in local time across a change of clocks), is asked whether a person
    may stand moved by a number of days (`_allowed_move`, `_clock_safe`): no move it refuses is ever taken, in any
    pass -- a person takes the best move it allows, or stays (release 40f's outside review, item 4).
    """
    moves = [0 for _row in range(len(days))]
    allowed = rooms if rooms is not None and len(rooms) == len(groups) else [(-_FAR, _FAR)] * len(groups)
    shift = [0 for _group in groups]
    for at in range(len(groups)):
        inside_move = _move_within(allowed[at][0], allowed[at][1])
        if inside_move is not None and _allowed_move(clocked, at, inside_move):
            shift[at] = inside_move
    surplus: "dict[int, int]" = {}
    for month in targets:
        surplus[month] = (surplus[month] if month in surplus else 0) - 1
    dated: "list[list[int]]" = []
    for at, rows in enumerate(groups):
        mine = [row for row in rows if days[row] != _ABSENT]
        dated += [mine]
        for row in mine:
            month = _bin(days[row] + shift[at], _tick_of(seconds, row), rule, cache)
            surplus[month] = (surplus[month] if month in surplus else 0) + 1
    for _pass in range(_PERSON_PASSES):
        improved = False
        for at in range(len(groups)):
            mine = dated[at]
            if not mine:
                continue
            low, high = allowed[at]
            now = [_bin(days[row] + shift[at], _tick_of(seconds, row), rule, cache) for row in mine]
            best, chosen = 0, 0
            tried: "set[int]" = set()
            for weeks in _PERSON_WEEKS:
                for sign in (1, -1):
                    step = sign * weeks * _WEEK
                    if not low <= shift[at] + step <= high:
                        # ...a move past the room's end tried as the furthest whole weeks that stay inside it.
                        step = (((high - shift[at]) // _WEEK) if sign > 0 else -((shift[at] - low) // _WEEK)) * _WEEK
                    if step * sign <= 0 or step in tried:
                        continue
                    tried = tried | {step}
                    then = [_bin(days[row] + shift[at] + step, _tick_of(seconds, row), rule, cache) for row in mine]
                    change = _gap_after(surplus, now, then, squared)
                    if change < best and _allowed_move(clocked, at, shift[at] + step):
                        best, chosen = change, step
            if chosen:
                for month in now:
                    surplus[month] -= 1
                for row in mine:
                    month = _bin(days[row] + shift[at] + chosen, _tick_of(seconds, row), rule, cache)
                    surplus[month] = (surplus[month] if month in surplus else 0) + 1
                shift[at] += chosen
                improved = True
        if not improved:
            break
    # A person holding a date in a month of too many may move far: its first date into a month of too few, where
    # that closes the distance (the months short at the calendar's ends are reached so).
    for _pass in range(_PERSON_PASSES):
        short = sorted(month for month in surplus if surplus[month] < 0)
        if not short:
            break
        improved = False
        for at in range(len(groups)):
            mine = dated[at]
            if not mine:
                continue
            now = [_bin(days[row] + shift[at], _tick_of(seconds, row), rule, cache) for row in mine]
            if not [month for month in now if surplus[month] > 0]:
                continue
            first = days[mine[0]] + shift[at]
            low, high = allowed[at]
            best, chosen = 0, 0
            for goal in short:
                if surplus[goal] >= 0:
                    continue
                step = _week_into(first, goal, cache, _tick_of(seconds, mine[0]), rule)
                # ...never so far that a later date of the person passes its real months (batch 4z: 1,308 days).
                if not step or not low <= shift[at] + step <= high:
                    continue
                then = [_bin(days[row] + shift[at] + step, _tick_of(seconds, row), rule, cache) for row in mine]
                change = _gap_after(surplus, now, then, squared)
                if change < best and _allowed_move(clocked, at, shift[at] + step):
                    best, chosen = change, step
            if chosen:
                for month in now:
                    surplus[month] -= 1
                for row in mine:
                    month = _bin(days[row] + shift[at] + chosen, _tick_of(seconds, row), rule, cache)
                    surplus[month] = (surplus[month] if month in surplus else 0) + 1
                shift[at] += chosen
                improved = True
        if not improved:
            break
    for at in range(len(groups)):
        mine = dated[at]
        if len(mine) != 1:
            continue
        month = _bin(days[mine[0]] + shift[at], _tick_of(seconds, mine[0]), rule, cache)
        if surplus[month] <= 0:
            continue
        goal = -1
        for each in surplus:
            if surplus[each] < 0 and (goal < 0 or abs(each - month) < abs(goal - month)):
                goal = each
        if goal < 0:
            break
        step = _WEEK if goal > month else -_WEEK
        moved = shift[at]
        low, high = allowed[at]
        for _week in range(_WEEKS_AT_MOST):
            moved += step
            if not low <= moved <= high:
                break
            here = _bin(days[mine[0]] + moved, _tick_of(seconds, mine[0]), rule, cache)
            if here == goal and _allowed_move(clocked, at, moved):
                surplus[month] -= 1
                surplus[goal] += 1
                shift[at] = moved
                break
            if here != goal and (here > goal) == (step > 0):
                # ...past the goal, every landing in it refused (`clocked`): the person stays
                break
    for at in range(len(groups)):
        for row in groups[at]:
            moves[row] = shift[at]
    return moves


def _week_into(day: int, goal: int, cache: "dict[int, tuple[int, int, int]]", tick: int = -1,
               rule: "offset_rules.Rule | None" = None) -> int:
    """The nearest move in whole weeks that brings `day` into the bin `goal` (its month, and its rule's season where
    one stands: `_bin`), 0 where it is there or none is."""
    own = _bin(day, tick, rule, cache)
    if own == goal:
        return 0
    step = _WEEK if goal > own else -_WEEK
    moved = 0
    for _week in range(_WEEKS_AT_MOST):
        moved += step
        if _bin(day + moved, tick, rule, cache) == goal:
            return moved
    return 0


def _tick_of(seconds: "list[int] | None", row: int) -> int:
    """A row's clock (its ticks), or -1 where none is read."""
    return seconds[row] if seconds is not None else -1


def _descendants(name: str, children: "dict[str, list[str]]") -> "list[str]":
    """The columns chained to `name`, and to them, in turn."""
    out: "list[str]" = []
    for child in children[name] if name in children else []:
        out += [child] + _descendants(child, children)
    return out


def _held_months(entries: "dict[str, object]", order: "list[str]", timeline_column: str,
                 moments: "dict[str, tuple[list[int], list[int]]]", months: "dict[str, list[str]] | None",
                 cache: "dict[int, tuple[int, int, int]]", groups: "list[list[int]] | None" = None,
                 held: "frozenset[str] | None" = None, windows: "dict[str, tuple[int, int]] | None" = None,
                 calendar: "frozenset[str] | None" = None, blocks: "list[list[int]] | None" = None) -> None:
    """Every date column that heads its own chain moved by whole weeks so its months hold the months of the
    description's twin's cells (`months`): row by row, exactly (`_months_held`); a person's timeline (`groups`, each
    person's rows) person by person (`_persons_months_held`). Each column chained to it moves with it, row by row,
    so every gap stands (lane IN-2b). No move takes a date of the column, or of a column chained to it, outside
    its own column's real months (`_room_of`; lane IN-5, batch 4zz).

    ONLY THE COLUMNS NAMED IN ``held`` (every column where it is None): the generate step names those whose
    description publishes their months (lane STATS-E). Elsewhere the description's twin's months are not published
    facts but the draw of a day-level ladder of eleven rungs, which cannot carry a month's rise: at 100,000 rows the
    battery's cohort's admissions are described by the day, and holding that twin's months lost the rise of a quarter
    at July 2021 (June to July 1,388 -> 1,382 and 1,388 -> 1,378 on two twins, where the real table reads 1,471 ->
    1,827 and the zone's own calendar keeps it) and doubled the monthly growth. There the months are the zone's own
    calendar's.

    AND THE TIMELINE NAMED IN ``calendar`` (lane MONTHS): its months held person by person toward the zone's own
    calendar of the column (`_calendar_bins`: each month's real share of the column's dates, of the twin's dated rows,
    a month held by fewer persons than the floor never alone: ``blocks``, `_month_blocks`), whatever ``months`` gives,
    as far as whole-week moves of each person's dates bring them; its room narrowed to the months that keep a count
    for each person whole weeks bring inside it; a column whose cells (``months``) follow a change of clocks moved in
    local time. A persons' timeline is drawn as first dates and gaps and its months drift where nothing holds them;
    the generate step names it where the description does not publish its months at their counts. ``blocks`` None (a
    record written without them): not held."""
    heads, children = _chains_of(entries, order)
    rooms = _rooms(entries, order, windows)
    for name in heads:
        if (calendar is not None and name in calendar and name == timeline_column and groups is not None
                and blocks is not None and name in moments):
            days, seconds = moments[name]
            names = [name] + _descendants(name, children)
            dated = 0
            for day in days:
                if day != _ABSENT:
                    dated += 1
            wanted = _calendar_bins(_object(entries[name])["calendar"], dated, blocks)
            # ...its own room no wider than the months the hold gives dates (a month whose few dates went to its
            # neighbour, the evening of a last day read in universal time, leaves the room: no person's later dates
            # are kept there), for each person whom whole weeks bring inside it; a person they cannot keeps the
            # column's months, so no date is moved by days and no weekday is given up for the narrowing (the lane's
            # outside review, item 3)
            narrowed = dict(rooms)
            if wanted:
                first_held, last_held = wanted[0] // 2, wanted[len(wanted) - 1] // 2
                held_room = (parsing.days_from_civil(first_held // 12, first_held % 12 + 1, 1),
                             parsing.days_from_civil(last_held // 12, last_held % 12 + 1,
                                                     _days_in(last_held // 12, last_held % 12 + 1)))
                narrowed[name] = (max(rooms[name][0], held_room[0]), min(rooms[name][1], held_room[1]))
            allowed: "list[tuple[int, int]]" = []
            for group in groups:
                low, high = _room_of(moments, names, narrowed, group)
                inside = _move_within(low, high)
                if inside is None or inside % _WEEK != 0:
                    low, high = _room_of(moments, names, rooms, group)
                allowed += [(low, high)]
            # ...each date of a column whose cells follow a change of clocks moved in local time, so a date moved
            # across the change keeps the local clock its row was drawn with (the review's item 4); and a person is
            # moved only where that keeps every clock it has and every interval among its dates (`_clock_safe`:
            # release 40f's outside review, item 4 -- never onto the hour the clocks skip, no interval shortened)
            clocks: "dict[str, offset_rules.Rule]" = {}
            for each in names:
                each_reading = _object(_object(entries[each])["reading"])
                if months is not None and each in months and _word(each_reading["kind"]) == "text":
                    each_rule = _rule_of(months[each], _word(each_reading["member"]))
                    if each_rule is not None:
                        clocks[each] = each_rule
            moves = _persons_months_held(days, groups, wanted, cache, seconds, None, allowed, True,
                                         _Clocked(moments, names, clocks, groups, {}, rooms) if clocks else None)
            del allowed, wanted, narrowed
            _moved(moments, names, moves, clocks)
            continue
        if months is None or name not in months or name not in moments or (name == timeline_column and groups is None):
            continue
        if held is not None and name not in held:
            continue
        entry = _object(entries[name])
        reading_entry = _object(entry["reading"])
        reading = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
        rule = _rule_of(months[name], reading.member) if reading.kind == "text" else None
        bins: "list[int]" = []
        for cell in months[name]:
            if _bare(cell):
                found = _moment(cell, reading)
                if found is not None:
                    bins += [_bin(found[0], found[1], rule, cache)]
        days, seconds = moments[name]
        names = [name] + _descendants(name, children)
        if name == timeline_column and groups is not None:
            allowed = [_room_of(moments, names, rooms, group) for group in groups]
            moves = _persons_months_held(days, groups, bins, cache, seconds, rule, allowed)
            del allowed
            _moved(moments, names, moves)
            continue
        # ...row by row: its months exactly, and, where it follows an offset rule, the dates in each season of it.
        moves = _months_held(days, seconds, bins, cache, rule, (moments, names, rooms))
        _moved(moments, names, moves)


# THE YEARS A CALENDAR OF READ DATES CAN HOLD: every reader of the product reads 0001-01-01 to 9999-12-31 (an instant
# read across its offset may stand a year's day outside them), so a timeline's blocks of months (`_calendar_bins`) are
# walked over these years' months at most, whatever a damaged record names.
_CALENDAR_YEARS = (0, 10_000)


def _calendar_bins(entry: object, count: int, blocks: "list[list[int]] | None" = None) -> "list[int]":
    """`count` bins (`_bin` with no rule: a month's key twice) dealt over a calendar's months by their shares, the
    largest remainders first: as many dates a month as its share of the column's dates gives (lane MONTHS). A calendar
    keeps each month's own share of the real dates (`_calendar`), so these are the real months' counts scaled to
    `count`.

    `blocks` (`_month_blocks`: first month, last month, the month of it the floor of persons holds alone or -1): no
    month a block pools is given its own count. The block's dates all go to its month that the floor holds alone (a
    month of a few persons at the calendar's edge -- the evening of a last day read in universal time, a first month
    begun on its last days -- gives its dates to its neighbour); a block of such months alone spreads its dates over
    its months by their days. Empty where `count` or the calendar's shares are nought. A fixed function of its inputs;
    no I/O.

    A block may hold months whose share the calendar's rounding left at nought (release 40f's outside review, item 5:
    999,999 dates in the first week of January and one on 1 December, the December share rounded to nought per
    million, the census pooling December, one person's, with January, and the block refused, so the generate step kept
    none of the zone's date columns): every month of the calendar's years is one of the column's months, so a block is
    refused only where it leaves them or their order (a damaged record), never for a month the rounding emptied. Such a
    month adds nothing to its block's pool and takes a count only from its block (as the month held alone, or by its
    days where the block spreads its dates)."""
    found = _object(entry)
    years = _numbers(found["years"])
    keys: "list[int]" = []
    shares: "list[int]" = []
    for year, row in zip(years, _rows(found["cells"])):
        for month in range(12):
            share = sum(row[month * WEEK: (month + 1) * WEEK])
            if share > 0:
                keys += [year * 12 + month]
                shares += [share]
    total = sum(shares)
    if total <= 0 or count <= 0:
        return []
    floors = [count * share // total for share in shares]
    left = count - sum(floors)
    ranked = sorted((-(count * share - floors[k] * total), k) for k, share in enumerate(shares))
    for _remainder, k in ranked[:left]:
        floors[k] += 1
    counts: "dict[int, int]" = {}
    for key, many in zip(keys, floors):
        counts[key] = many
    # Every block inside the calendar's months -- every month of its years, a month its rounding left at nought among
    # them -- in their order and apart, its month held alone inside it, before anything is dealt (a damaged record's
    # block of a trillion months is refused, never walked: the lane's outside review, item 6); and those years a
    # calendar of read dates can hold (`_CALENDAR_YEARS`), so a block walks ten thousand years' months at most.
    after = min(years) * 12 - 1
    end = max(years) * 12 + 11
    read = _CALENDAR_YEARS[0] <= min(years) and max(years) <= _CALENDAR_YEARS[1]
    for block in blocks if blocks is not None else []:
        first, last, alone = block[0], block[1], block[2]
        if not read or not after < first <= last <= end or (alone >= 0 and not first <= alone <= last):
            raise DatesError("The dates zone is damaged: a timeline's block of months lies outside its column's "
                             "months, or out of their order. Describe the table again to write the record anew.")
        after = last
    for first, last, alone in blocks if blocks is not None else []:
        pooled = 0
        for key in range(first, last + 1):
            if key in counts:
                pooled += counts[key]
                counts[key] = 0
        if alone >= 0:
            counts[alone] = pooled
            continue
        lengths = [_days_in(key // 12, key % 12 + 1) for key in range(first, last + 1)]
        days_in_block = sum(lengths)
        spread = [pooled * length // days_in_block for length in lengths]
        rest = pooled - sum(spread)
        order = sorted((-(pooled * length - spread[k] * days_in_block), k) for k, length in enumerate(lengths))
        for _remainder, k in order[:rest]:
            spread[k] += 1
        for k, key in enumerate(range(first, last + 1)):
            counts[key] = (counts[key] if key in counts else 0) + spread[k]
    out: "list[int]" = []
    for key in sorted(counts):
        out += [key * 2] * counts[key]
    return out


def _blocks_of(timeline: "dict[str, object]") -> "list[list[int]] | None":
    """The timeline's blocks of months (`_month_blocks`) as the zone holds them, each checked: a first month, a last
    month not before it, and the month of it the floor holds alone (inside it) or -1; None where the zone's timeline
    holds no blocks (a record written before lane MONTHS, or with `TIMELINE_MONTHS_HELD` off)."""
    if "month_blocks" not in timeline:
        return None
    out: "list[list[int]]" = []
    for block in _rows(timeline["month_blocks"]):
        if len(block) != 3 or block[0] > block[1] or (block[2] >= 0 and not block[0] <= block[2] <= block[1]):
            raise DatesError("The dates zone is damaged: a timeline's block of months is not a first month, a last "
                             "month and the month of it held alone.")
        out += [[block[0], block[1], block[2]]]
    return out


def timeline_held(zone: "dict[str, object]") -> str:
    """The column of a dates zone's persons' timeline whose months the zone can hold to its own calendar -- its timeline
    keeps the blocks of its months (`_month_blocks`) -- or "" where the zone holds no timeline, or one without them (a
    record written before lane MONTHS, or with `TIMELINE_MONTHS_HELD` off). The generate step names it in
    `write_dates`' ``months_calendar`` where its description does not publish its months at their counts."""
    found = _object(zone)
    timeline = found["timeline"] if "timeline" in found else None
    if not isinstance(timeline, dict) or "month_blocks" not in timeline:
        return ""
    return _word(typing.cast("dict[str, object]", timeline)["column"])


def _clock_safe(moments: "dict[str, tuple[list[int], list[int]]]", names: "list[str]",
                clocks: "dict[str, offset_rules.Rule]", rows: "list[int]", move: int,
                memo: "dict[tuple[str, int, int], tuple[int, int]]",
                rooms: "dict[str, tuple[int, int]] | None" = None) -> bool:
    """Whether `rows`' dates of the columns `names`, moved by `move` days as `_moved` moves them (in local time where
    `clocks` names a column's change of clocks), keep every local clock and every interval among them (release 40f's
    outside review, item 4: under a United States eastern clock a ten-minute interval of 3 March, 01:55 to 02:05, moved
    a week onto the night the clocks skip 02:00 to 03:00, came out 01:55 to 01:05, and the ordering repair then made it
    nought; a whole state of 20,000 rows lost 10,000 intervals so).

    A date of a column under a change of clocks moves by its days and by the change of its offset between where it
    stood and where it lands. The move is kept only where, for every date with a clock (a date with none has no clock
    to keep and no interval shorter than its day):

    * the wall clock it keeps exists where it lands -- never in the hour the clocks skip -- and reads back at the
      offset it was moved by;
    * where `rooms` is given (each column's room as the writer's last pass holds it, `_kept_inside`), the day it
      ACTUALLY lands on -- its instant after the change of offset, which is a day later or earlier than its days
      moved alone when the change carries it over midnight -- lies inside its column's room. The bounds the moves
      are drawn from count days before that change, so a date of 00:30 in summer time moved into winter time
      could land a day past its column's last day, and the last pass then brought it back by whole days of
      universal time: its clock an hour off (release 40f's second outside review, item 2: 1,000 persons at 00:30
      under `eu +00:00`, 113 clocks moved);
    * every date of its row moves by the same instant, so each interval of the row (a stay, a procedure's start to its
      end: a date chained to the timeline) keeps its exact length and order; a date of a column under no change of
      clocks moves by its days alone, so beside it the others must cross no change;
    * every two dates of the rows less than a day apart move by the same instant, so a person's gap under a day (two
      visits of one evening, a timeline of minutes) keeps its exact length and order. Dates a day or more apart keep
      their days and their local clocks; their instants may differ by the change of clocks between them, as the real
      table's own dates a change apart do, which never reverses an order (an hour is less than a day).

    True where `move` is nought or `clocks` names none. A fixed function of its inputs (`memo` holds the rule's years);
    no I/O."""
    if not move or not clocks:
        return True
    dated: "list[tuple[int, int]]" = []
    for row in rows:
        row_change: "int | None" = None
        for each in names:
            if each not in moments:
                continue
            own_days, own_ticks = moments[each]
            day, tick = own_days[row], own_ticks[row]
            if day == _ABSENT or tick < 0:
                continue
            stood = day * DAY + tick // TICKS
            change = 0
            if each in clocks:
                lands = stood + move * DAY
                there = offset_rules.offset_at(clocks[each], lands, memo)
                change = offset_rules.offset_at(clocks[each], stood, memo) - there
                if change and offset_rules.offset_at(clocks[each], lands + change, memo) != there:
                    return False
                if change and rooms is not None and each in rooms:
                    landed = (lands + change) // DAY
                    if not rooms[each][0] <= landed <= rooms[each][1]:
                        return False
            if row_change is None:
                row_change = change
            elif change != row_change:
                return False
            dated += [(stood, change)]
    dated = sorted(dated)
    for k in range(1, len(dated)):
        if dated[k][0] - dated[k - 1][0] < DAY and dated[k][1] != dated[k - 1][1]:
            return False
    return True


def _moved(moments: "dict[str, tuple[list[int], list[int]]]", names: "list[str]", moves: "list[int]",
           clocks: "dict[str, offset_rules.Rule] | None" = None) -> None:
    """Each named column's dates moved row by row (a row's absent date stays absent).

    `clocks` names the columns whose cells follow a change of clocks (lane MONTHS): a date of one of them with a clock
    is moved in LOCAL time -- by its whole days and by the change of offset between where it stood and where it lands
    -- so it keeps its local clock and its local weekday, its instant an hour earlier or later where the move crosses a
    change. A date with no clock, and every other column, moves by its days alone, as before."""
    for each in names:
        if each not in moments:
            continue
        own_days, own_ticks = moments[each]
        rule = clocks[each] if clocks is not None and each in clocks else None
        memo: "dict[tuple[str, int, int], tuple[int, int]]" = {}
        for row in range(len(own_days)):
            if not moves[row] or own_days[row] == _ABSENT:
                continue
            tick = own_ticks[row]
            if rule is None or tick < 0:
                own_days[row] += moves[row]
                continue
            stood = own_days[row] * DAY + tick // TICKS
            lands = stood + moves[row] * DAY
            moment = (own_days[row] + moves[row]) * DAY_TICKS + tick + (
                offset_rules.offset_at(rule, stood, memo) - offset_rules.offset_at(rule, lands, memo)) * TICKS
            own_days[row] = moment // DAY_TICKS
            own_ticks[row] = moment - own_days[row] * DAY_TICKS


def write_dates(zone: "dict[str, object]", rows: int, people: "list[str] | None" = None,
                given: "dict[str, list[str]] | None" = None, scores: "dict[str, list[float]] | None" = None,
                present: "dict[str, list[bool]] | None" = None, seed: int = 0,
                months: "dict[str, list[str]] | None" = None,
                months_held: "frozenset[str] | None" = None,
                windows: "dict[str, tuple[int, int]] | None" = None,
                holes: "dict[str, tuple[str, ...]] | None" = None,
                months_calendar: "frozenset[str] | None" = None) -> "dict[str, list[str]]":
    """The twin's cells of every date column of the zone (the hook the generate step calls).

    `rows` is the twin's number of rows; `people` its person column's cells
    (each person's rows in the order they are written); `given` the twin's
    cells of the label columns the zone's clocks and gaps depend on;
    `scores` one number a row and date column that ties the date to the
    twin's other columns (a latent score of the generate step: only its
    order within the rows the zone draws alike is read; `_cell_positions`);
    `present` the rows of a column that hold a date; `months` the
    description's twin's cells of a column, whose months a column heading
    its own chain then holds exactly (`_held_months`: whole weeks, so the
    weekday and the clock stand, and the columns chained to it move with
    it). Every ordering the real table never breaks between two date
    columns of a row holds in the twin (`orders`). `months_held` names the
    columns whose months are held so (None: every column `months` gives;
    lane STATS-E: the generate step names those whose description
    publishes their months); every other column given in `months` takes
    only its rows, blanks and spellings from it. `windows` gives a
    column's window as its description publishes it (`window_days`; lane
    STATS-E): its twin dates stay inside it as inside its months. `holes`
    names each column's hole spellings (the description's absent-by-source
    cells and the declared ones, `generation.holes_reserved`; lane CAT-B):
    a `months` cell spelled so holds no date, and is written back
    (`_holes_unread`). `months_calendar` names the persons' timeline
    column whose months are held, person by person, to the zone's own
    calendar of the column (lane MONTHS: the generate step names it where
    its description does not publish its months at their counts;
    `_held_months`). Same zone and seed, same cells.
    """
    seen = _holes_unread(months, holes)
    entries, order, moments = _date_moments(zone, rows, people, given, scores, present, seed, seen, months_held,
                                            windows, months_calendar)
    out: "dict[str, list[str]]" = {}
    for name in order:
        if name in _handed(zone):
            continue
        out[name] = _spelled_column(entries, name, moments[name], rows, seed,
                                    months[name] if months is not None and name in months else None,
                                    seen[name] if seen is not None and name in seen else None)
    return out


def write_dates_held(zone: "dict[str, object]", rows: int, people: "list[str] | None" = None,
                     given: "dict[str, list[str]] | None" = None, scores: "dict[str, list[float]] | None" = None,
                     present: "dict[str, list[bool]] | None" = None, seed: int = 0,
                     months: "dict[str, list[str]] | None" = None,
                     months_held: "frozenset[str] | None" = None,
                     windows: "dict[str, tuple[int, int]] | None" = None,
                     holes: "dict[str, tuple[str, ...]] | None" = None,
                     months_calendar: "frozenset[str] | None" = None) -> "dict[str, twinstore.HeldColumn]":
    """`write_dates`' cells, each column held compactly as soon as it is spelled (lane IN-8, plan P4-D502).

    The same cells (`twinstore.column_cells` gives them back): what is held
    beside the columns' days and seconds is one column's text at a time,
    never every date column's at once. `months`, `months_held`, `windows`,
    `holes` and `months_calendar` as `write_dates` reads them.
    """
    seen = _holes_unread(months, holes)
    entries, order, moments = _date_moments(zone, rows, people, given, scores, present, seed, seen, months_held,
                                            windows, months_calendar)
    out: "dict[str, twinstore.HeldColumn]" = {}
    for name in order:
        if name in _handed(zone):
            continue
        out[name] = twinstore.held_column(_spelled_column(entries, name, moments[name], rows, seed,
                                                          months[name] if months is not None and name in months
                                                          else None,
                                                          seen[name] if seen is not None and name in seen else None))
    return out


def _holes_unread(months: "dict[str, list[str]] | None",
                  holes: "dict[str, tuple[str, ...]] | None") -> "dict[str, list[str]] | None":
    """The description's twin's cells of each date column with its hole spellings read as no date (lane CAT-B).

    A spelling the description counts absent by its source (an open end
    `9999-12-31`, a placeholder `1900-01-01`) may read as a date, so the
    rows it stood on were taken as dated and given a made-up date: the
    health data zoo's open end, 7,922 of 20,000 rows, came back on 1,583. A
    cell equal to one of its column's hole spellings (as written, or
    trimmed) is read here as blank, so its row holds no date and the cell
    is written back as that twin wrote it. The lists are new only where a
    hole stands; ``holes`` None or empty returns ``months`` itself. Raises
    nothing; no I/O.
    """
    if months is None or not holes:
        return months
    out: "dict[str, list[str]]" = {}
    for name in months:
        out[name] = holes_blanked(months[name], holes[name] if name in holes else ())
    return out


def holes_blanked(cells: "list[str]", spellings: "typing.Collection[str]") -> "list[str]":
    """A column's cells with every cell equal to one of ``spellings`` (as written, or trimmed) read as blank (lane CAT-B).

    The zone reads a column's hole spellings -- the cells its description
    counts absent by their source, an open end `9999-12-31` -- as no date,
    at its build (the caller of `take_column`, so no calendar holds a month
    of them: the zoo's open end had put two in five of a column's dates in
    December 9999) and wherever it reads a twin's cells again
    (`_holes_unread`, `tied_again`). The same list where no cell is one; a
    new list of the same length otherwise. Raises TypeError for a cell that
    is not text; no I/O.
    """
    named = frozenset(spellings)
    if not named:
        return cells
    found = False
    for cell in cells:
        if cell in named or _bare(cell) in named:
            found = True
            break
    if not found:
        return cells
    return ["" if cell in named or _bare(cell) in named else cell for cell in cells]


def _date_moments(zone: "dict[str, object]", rows: int, people: "list[str] | None",
                  given: "dict[str, list[str]] | None", scores: "dict[str, list[float]] | None",
                  present: "dict[str, list[bool]] | None", seed: int,
                  months: "dict[str, list[str]] | None" = None,
                  months_held: "frozenset[str] | None" = None,
                  windows: "dict[str, tuple[int, int]] | None" = None,
                  months_calendar: "frozenset[str] | None" = None,
                  ) -> "tuple[dict[str, object], list[str], dict[str, tuple[list[int], list[int]]]]":
    """Every date column's days and seconds a row, the orderings held: `write_dates`' moments before they are spelled.

    Each column's days and seconds are held once a value (`_shared_numbers`:
    a list of pointers, eight bytes a row) as soon as the column is made.
    """
    found = _object(zone)
    _versioned(found)
    entries = _object(found["columns"])
    order = [_word(name) for name in typing.cast("list[object]", found["order"])]
    timeline = found["timeline"]
    held = given if given is not None else {}
    tied = scores if scores is not None else {}
    holds: "dict[str, list[bool]]" = {}
    if present is not None:
        for name in present:
            holds[name] = present[name]
    # Where the description's twin's cells of a column are given (`months`), the column holds a date on exactly the
    # rows those cells hold one, read as the zone reads the column (lane IN-2b): a blank or another word there is
    # written back as that twin writes it, so its missing-value spellings stand too.
    readings: "dict[str, Reading]" = {}
    held_listed = found["held_dates"] if "held_dates" in found else None
    held_names = [name for name in held_listed if isinstance(name, str)] if isinstance(held_listed, list) else []
    for name in order:
        reading_entry = _object(_object(entries[name])["reading"])
        readings[name] = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
        if months is not None and name in months and len(months[name]) == rows:
            # A held column's placeholder cell (1 January 1900, written for no value) stays as the twin writes it.
            if name in held_names:
                holds[name] = [bool(_bare(cell)) and _held_reads(cell, readings[name]) for cell in months[name]]
            else:
                holds[name] = [bool(_bare(cell)) and moment_of(cell, readings[name]) is not None
                               for cell in months[name]]
    cache: "dict[tuple[int, ...], list[float]]" = {}
    moments: "dict[str, tuple[list[int], list[int]]]" = {}
    columns: "dict[str, _Column]" = {}
    for name in order:
        columns[name] = _prepared_column(name, _object(entries[name]))
    # THE DATES HANDED TO THE WRITER (lane DATES, `Census.given`): read off the cells given, never drawn, never moved.
    handed = _handed(found)
    for name in order:
        if name not in handed:
            continue
        if months is None or name not in months or len(months[name]) != rows:
            raise DatesError("The dates zone is handed no cells of a date its other dates are drawn from.")
        moments[name] = _moments_read(months[name], readings[name])
    if isinstance(timeline, dict) and people is not None:
        name = _word(typing.cast("dict[str, object]", timeline)["column"])
        line = _prepared_line(typing.cast("dict[str, object]", timeline), columns[name])
        days, seconds = _timeline_moments(line, columns[name], people, rows, held, tied, seed, cache,
                                          _rooms(entries, [name], windows)[name] if TIMELINE_IN_ROOM else None)
        # ...a column of days written as stamps written at midnight (`TIMELINE_DAYS`), each date on the day drawn.
        line_entry = _object(timeline)
        if TIMELINE_DAYS and "days_only" in line_entry and line_entry["days_only"] is True:
            seconds = [0 if second >= 0 else second for second in seconds]
        state = _stream(seed, name, "present")
        for row in range(rows):
            if not _is_present(columns[name], holds, row, state):
                days[row] = _ABSENT
        moments[name] = (_shared_numbers(days), _shared_numbers(seconds))
    links: "dict[str, _Chain | None]" = {}
    for name in order:
        if name in moments:
            continue
        column = columns[name]
        link = _prepared_chain(_object(entries[name])["chain"])
        # ...and its second chain, for a row whose reference is blank (`CHAINS_ALONE`), its reference drawn already.
        entry_here = _object(entries[name])
        links[name] = link
        alone_link = (_prepared_chain(entry_here["alone"])
                      if CHAINS_ALONE and link is not None and "alone" in entry_here else None)
        if alone_link is not None and alone_link.reference not in moments:
            alone_link = None
        state = _stream(seed, name, "dates")
        days = [_ABSENT] * rows
        seconds = [-1] * rows
        dated: "list[int]" = []
        keys: "list[str]" = []
        # ...a date drawn from one handed to the writer keeps its column's days: a distance that would take it past
        # them is traded for another row's (`STRAY_TRIES`), else drawn again, at most `REDRAWS` times (a birth before
        # the first year its column holds).
        room = _rooms(entries, [name], windows)[name] if link is not None and link.reference in handed else None
        if link is not None:
            reference_days, reference_seconds = moments[link.reference]
            for row in range(rows):
                there = reference_days[row] != _ABSENT
                if name in holds and row < len(holds[name]):
                    mine = holds[name][row] is True
                else:
                    mine = _uniform(state) < (link.with_reference if there else link.without_reference)
                if not mine:
                    continue
                dated += [row]
                if not there:
                    keys += ["(alone)"]
                elif link.minute:
                    keys += [_level(held, link.by, row)]
                else:
                    keys += [f"{weekday(reference_days[row])}"]
            positions = _cell_positions(tied, name, dated, keys, state)
            alone_days, alone_ticks = moments[alone_link.reference] if alone_link is not None else ([], [])
            unseen_state = _stream(seed, name, "unseen")
            drawn_at: "list[float]" = []
            for row, key in zip(dated, keys):
                u = _position(positions, row, state)
                if room is not None:
                    drawn_at += [u]
                if key == "(alone)":
                    if (alone_link is not None and alone_days[row] != _ABSENT
                            and (alone_ticks[row] >= 0 or not alone_link.minute)):
                        day, second = _after((alone_days[row], alone_ticks[row]), alone_link, column,
                                             _level(held, alone_link.by, row), u, row, held, state)
                    else:
                        unseen = (_unseen(link.reference, row, links, moments, columns, held, unseen_state)
                                  if UNSEEN_REFERENCES else None)
                        if unseen is not None and (unseen[1] >= 0 or not link.minute):
                            day, second = _after(unseen, link, column, _level(held, link.by, row), u, row, held, state)
                        else:
                            day, second = _anchored(column, u, row, held, state, cache)
                else:
                    day, second = _after((reference_days[row], reference_seconds[row]), link, column,
                                         _level(held, link.by, row), u, row, held, state)
                days[row] = day
                seconds[row] = second
            if room is not None:
                _strays_traded((days, seconds), moments[link.reference], (dated, keys, drawn_at), room, link, column, held,
                               state)
            elif KEPT_IN_ORDER:
                _kept_in_order(column, link, found, moments, (days, seconds), (dated, keys), seed)
        else:
            for row in range(rows):
                if _is_present(column, holds, row, state):
                    dated += [row]
            positions = _cell_positions(tied, name, dated, [""] * len(dated), state)
            if not positions:
                positions = _spread_positions(dated, state)
            for row in dated:
                day, second = _anchored(column, _position(positions, row, state), row, held, state, cache)
                days[row] = day
                seconds[row] = second
            # ...and its own dates dealt among its rows by its rank link to its reference (`RANKS_LINKED`).
            entry_found = _object(entries[name])
            link_found = entry_found["link"] if "link" in entry_found else None
            if RANKS_LINKED and isinstance(link_found, dict) and _word(link_found["reference"]) in moments:
                rho_found = link_found["rho"]
                if isinstance(rho_found, int) and not isinstance(rho_found, bool):
                    _linked(days, seconds, dated, moments[_word(link_found["reference"])], rho_found / PER,
                            _stream(seed, name, "link"))
        moments[name] = (_shared_numbers(days), _shared_numbers(seconds))
        del days, seconds, dated, keys
    line_column = ""
    groups: "list[list[int]] | None" = None
    if isinstance(timeline, dict) and people is not None:
        line_column = _word(typing.cast("dict[str, object]", timeline)["column"])
        members: "dict[str, list[int]]" = {}
        for row in range(rows):
            key = _bare(people[row]) if row < len(people) else ""
            if key in members:
                members[key] += [row]
            else:
                members[key] = [row]
        groups = [members[key] for key in members]
        del members
    if months is not None or months_calendar:
        cache_days: "dict[int, tuple[int, int, int]]" = {}
        blocks = (_blocks_of(typing.cast("dict[str, object]", timeline))
                  if months_calendar and isinstance(timeline, dict) else None)
        _held_months(entries, order, line_column, moments, months, cache_days, groups, months_held, windows,
                     months_calendar, blocks)
    _ordered(found, moments, seed, people)
    # Every date in its column's real months (lane IN-5, batch 4zz), and in its description's window (lane STATS-E):
    # what the draw or an ordering still leaves outside moves in with its person or its row's chain, and the
    # orderings are held again over what moved (the clock links with them, `CLOCKS_LINKED`).
    if _kept_inside(entries, order, line_column, moments, groups, windows, handed):
        _ordered(found, moments, seed, people)
    return entries, order, moments


def _moments_read(cells: "list[str]", reading: Reading) -> "tuple[list[int], list[int]]":
    """A column's cells as days and ticks a row under its reading, each number held once (a pointer a row); a blank
    cell, or one of no date, absent."""
    days: "list[int]" = []
    ticks: "list[int]" = []
    for cell in cells:
        found = _moment(cell, reading) if _bare(cell) else None
        day, tick = found if found is not None else (_ABSENT, -1)
        days += [day]
        ticks += [tick]
    return _shared_numbers(days), _shared_numbers(ticks)


def _spelled_column(entries: "dict[str, object]", name: str, moment: "tuple[list[int], list[int]]", rows: int,
                    seed: int, given: "list[str] | None" = None, read: "list[str] | None" = None,
                    own: bool = False) -> "list[str]":
    """One date column's twin cells, spelled from its days and seconds by the zone's census of spellings.

    `given`, the description's twin's cells of the column (lane IN-2b): its
    dates' spellings are dealt by the rank of the instants (`_keys_dealt`),
    and a row that holds no date writes that twin's cell back (its blanks
    and missing-value spellings). `read`, where given, is the same cells
    with the column's hole spellings blank (`_holes_unread`): the dates
    dealt are read from it, the cells written back from `given`. ``own``:
    each row keeps the spelling of its own cell (`_keys_dealt`).
    """
    entry = _object(entries[name])
    reading = _object(entry["reading"])
    member = _word(reading["member"])
    spellings = _object(entry["spellings"])
    state = _stream(seed, name, "spelling")
    days, seconds = moment
    twin_cells = given if given is not None and len(given) == rows else None
    cells: "list[str]" = []
    if reading["kind"] == "count":
        form = _object(spellings["count"])
        for row in range(rows):
            cells += ["" if days[row] == _ABSENT else _spelled_count(days[row], seconds[row], member, form, state)]
    else:
        spelled = typing.cast("list[list[object]]", spellings["text"])
        weights = _cumulative([int(typing.cast("int", item[6])) for item in spelled])
        fallback = _widths(spelled)
        dealt_from = read if read is not None and twin_cells is not None and len(read) == rows else twin_cells
        given_keys = (_keys_dealt(days, seconds, dealt_from, Reading(_word(reading["kind"]), member), own)
                      if dealt_from is not None else {})
        # Each made-up date's fields at the widths the description's twin writes the same fields with, or, where no
        # twin cells are given, the zone's own census of spellings (`_width_written`), drawn from a stream of their own.
        pools = _width_pools([given_keys[row] for row in given_keys], False) if given_keys else _width_pools(spelled, True)
        widths = _stream(seed, name, "widths")
        for row in range(rows):
            if days[row] == _ABSENT or not spelled:
                cells += [""]
                continue
            if row in given_keys:
                chosen = given_keys[row]
            else:
                chosen = spelled[_pick(weights, _uniform(state))] if weights[len(weights) - 1] > 0 else spelled[0]
            cells += [_spelled_text(days[row], seconds[row], member, chosen, fallback, pools, widths)]
    if twin_cells is not None:
        cells = [twin_cells[row] if cells[row] == "" and days[row] == _ABSENT else cells[row] for row in range(rows)]
    return cells


def _keys_dealt(days: "list[int]", seconds: "list[int]", given: "list[str]",
                reading: Reading, own: bool = False) -> "dict[int, list[object]]":
    """Each dated row's spelling (`spelling_of`): the spellings of the description's twin's dates (`given`), dealt by
    the rank of the instants, the earliest spelling to the earliest date, so every written form that twin holds
    (offsets, marks, clock forms, fractions of a second, month-name styles) stands in count, and a spelling that
    follows the calendar (an offset of the season) stays near its season. A spelling that cannot be read is left to
    the zone's own draw. ``own``: each row keeps its own spelling, and a row that had no date takes that of one that
    has none now."""
    found: "list[tuple[int, int, int, list[object] | None]]" = []
    shown: "list[tuple[list[object] | None, str]]" = []
    for row in range(len(given)):
        cell = given[row]
        if not _bare(cell):
            continue
        moment = _moment(cell, reading)
        if moment is None:
            continue
        shown += [_spelling_shown(cell, reading)]
        found += [(moment[0], moment[1], row, None)]
    # Each key with what its own cell does not show taken from the column's other cells (`_resolved_keys`): a key
    # dealt to another moment writes that moment's hour and month as the column writes them.
    resolved = _resolved_keys(shown)
    del shown
    found = [(day, second, row, resolved[at]) for at, (day, second, row, _none) in enumerate(found)]
    del resolved
    ranked = sorted((day, second, row) for day, second, row, _key in found)
    keys_of: "dict[int, list[object] | None]" = {}
    for _day, _second, row, key in found:
        keys_of[row] = key
    dated = sorted((days[row], seconds[row], row) for row in range(len(days)) if days[row] != _ABSENT)
    out: "dict[int, list[object]]" = {}
    if own:
        ranked = [place for place in ranked if days[place[2]] == _ABSENT]
        dated = [place for place in dated if place[2] not in keys_of]
        for row in keys_of:
            own_key = keys_of[row]
            if days[row] != _ABSENT and own_key is not None:
                out[row] = own_key
    elif len(dated) != len(ranked):
        return out
    for at in range(min(len(dated), len(ranked))):
        key = keys_of[ranked[at][2]]
        if key is not None:
            out[dated[at][2]] = key
    rule = _rule_of(given, reading.member) if reading.kind == "text" else None
    if rule is not None:
        _offsets_in_force(out, days, seconds, rule)
    return out


def _offsets_in_force(keys: "dict[int, list[object]]", days: "list[int]", seconds: "list[int]",
                      rule: "offset_rules.Rule") -> None:
    """Each dealt spelling's offset made the one the column's rule puts in force on its date: two rows each holding
    the other's season's offset exchange spellings (the counts stand), and a row left holding the wrong one takes the
    one in force, written as the column writes it."""
    written: "dict[int, str]" = {}
    for row in keys:
        offset = _word(keys[row][5])
        found = offset_rules.offset_seconds(offset) if offset else None
        if found is not None:
            written[found] = offset
    summer_rows: "list[int]" = []
    winter_rows: "list[int]" = []
    for row in sorted(keys):
        offset = _word(keys[row][5])
        found = offset_rules.offset_seconds(offset) if offset else None
        if found is None:
            continue
        wanted = rule.standard + 3600 * _summer(days[row], seconds[row], rule)
        if found == wanted:
            continue
        if wanted == rule.standard:
            winter_rows += [row]
        else:
            summer_rows += [row]
    pairs = min(len(summer_rows), len(winter_rows))
    for at in range(pairs):
        first, second = summer_rows[at], winter_rows[at]
        keys[first], keys[second] = keys[second], keys[first]
    for row in summer_rows[pairs:] + winter_rows[pairs:]:
        wanted = rule.standard + 3600 * _summer(days[row], seconds[row], rule)
        key = keys[row]
        offset = written[wanted] if wanted in written else offset_rules.offset_text(wanted)
        keys[row] = [key[0], key[1], key[2], key[3], key[4], offset]


def outside_the_real_months(zone: "dict[str, object]", name: str, cells: "list[str]") -> "int | None":
    """How many of a made-up date column's twin cells read as dates outside the months the real column held dates in.

    THE OWNER'S RULING OF 2026-11-22 ON A DRAWN TWIN'S DATES (batch 4z's fix
    round): validate may excuse what the made-up day of the month moves --
    the day-level ladder, tails and counts -- but not a date outside the
    real column's span. The record's calendar holds the real column's
    months (`_prepared_calendar`: its first month's first day to its last
    month's last day); a twin cell that reads as a date under the column's
    own reading (`moment_of`) on a day outside them is counted. None where
    the zone holds no such column. Guarantees: a fixed function of the
    three; raises `DatesError` for a damaged zone; no I/O.
    """
    found = _object(zone)
    _versioned(found)
    entries = _object(found["columns"]) if "columns" in found else {}
    if name not in entries:
        return None
    entry = _object(entries[name])
    reading_entry = _object(entry["reading"])
    reading = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
    calendar = _prepared_calendar(entry["calendar"])
    outside = 0
    for cell in cells:
        text = _text(cell)
        if not _bare(text):
            continue
        moment = moment_of(text, reading)
        if moment is not None and not calendar.first_day <= moment[0] <= calendar.last_day:
            outside = outside + 1
    return outside


def layer_held(zone: "dict[str, object]") -> "dict[str, int]":
    """The date columns the patient layer holds whole that the zone writes, and on how many of the table's rows (lane
    FEW, plan P4-D700, `_held_by_the_layer`): the description's twin holds them blank on every row because nothing of
    them is published, which says nothing of the table. Empty for a record written before. Raises nothing."""
    listed = zone["layer_held"] if "layer_held" in zone else None
    found: "dict[str, int]" = {}
    for entry in listed if isinstance(listed, list) else []:
        if (isinstance(entry, list) and len(entry) == 2 and isinstance(entry[0], str) and isinstance(entry[1], int)
                and not isinstance(entry[1], bool) and entry[1] > 0):
            found[entry[0]] = entry[1]
    return found


def spread_rows(marks: "list[str]", seed: int, name: str) -> "list[str]":
    """The marks of a column's rows, a date or none, in a drawn order (lane FEW): as many of each, on rows of a fixed
    draw of the seed and the column's name. Raises nothing; no I/O."""
    state = _stream(seed, name, "rows")
    ranked = sorted([(_uniform(state), row) for row in range(len(marks))])
    out = ["" for _mark in marks]
    for place in range(len(ranked)):
        out[ranked[place][1]] = marks[place]
    return out


def held_columns(zone: "dict[str, object]") -> "tuple[str, ...]":
    """The columns the zone's `mixed` part holds for dates the description held (`fill_held`), in name order."""
    found = _object(zone)
    mixed = _object(found["mixed"]) if "mixed" in found else {}
    found_held: "list[str]" = []
    for name in mixed:
        entry = _object(mixed[name])
        if "held" in entry and entry["held"] is True:
            found_held += [_word(name)]
    return tuple(sorted(found_held))


def fill_held(zone: "dict[str, object]", name: str, cells: "list[str]", seed: int = 0) -> "list[str] | None":
    """A held column's twin cells with made-up dates written on the rows its real dates stood on (lane ZOO-Y).

    THE OWNER'S RULING OF 2026-11-18 REACHES A COLUMN THE DESCRIPTION
    BLANKS. Where the description holds a column's dates in disguise (the
    Safe Harbor question about them open or answered `yes`, plan P4-D446),
    its twin writes those cells blank, and the dates zone wrote a date only
    where that twin holds one: a column of Excel days answered `yes` came
    back 20,000 blank, a column of ISO dates beside two impossible
    placeholders left unanswered 98 per cent blank. The zone's `mixed` part
    counts such a column's dates (``dates``) and keeps their calendar, clock
    and spellings, so here as many of the twin's blank cells as the real
    column held dates -- chosen evenly at random among them, all of them
    where there are fewer -- each take a made-up date: the calendar's year,
    month and weekday, the clock, the day of the month made up, in one of the
    column's own spellings (a count in its own places). Every other cell
    (its placeholders, its other values) is kept as it is. No real day finer
    than the year is written: the day of the month is made up, as for every
    date the zone writes. AND NO YEAR AT OR BEFORE THE YEAR CUT (batch 4z's
    fix round; the outside review's item 3): a date the calendar draws in a
    year that would show an age of 90 or more in this release's reference
    year (`taxonomy.year_cutoff` of `taxonomy.SAFE_HARBOR_REFERENCE_YEAR`,
    1937) is not written, and its cell stays blank as the description
    wrote it -- measured before this on a column of birth dates beside a
    placeholder, five of them in 1930: six twin dates in 1930. Every other
    cell is the same as before, the draws taken in the same order.

    Returns None where the zone holds no such column. Determinism: a fixed
    function of the zone, the cells and the seed. Raises `DatesError` for a
    damaged zone; no I/O.
    """
    found = _object(zone)
    _versioned(found)
    mixed = _object(found["mixed"]) if "mixed" in found else {}
    if name not in mixed:
        return None
    entry = _object(mixed[name])
    if "held" not in entry or entry["held"] is not True:
        return None
    reading_entry = _object(entry["reading"])
    reading = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
    wanted = entry["dates"] if "dates" in entry else 0
    if isinstance(wanted, bool) or not isinstance(wanted, int) or wanted < 1:
        return None
    blank = [row for row in range(len(cells)) if not _bare(_text(cells[row]))]
    if not blank:
        return None
    state = _stream(seed, name, "held")
    chosen_rows: "list[int]" = []
    need = min(wanted, len(blank))
    for at in range(len(blank)):
        # Selection sampling: each blank row is taken with the chance the rows still wanted leave it.
        if (len(blank) - at) * _uniform(state) < need - len(chosen_rows):
            chosen_rows += [blank[at]]
    column = _prepared_column(name, entry)
    spellings = _object(entry["spellings"])
    cache: "dict[tuple[int, ...], list[float]]" = {}
    out = [_text(cell) for cell in cells]
    from synthtwin import taxonomy

    cut = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
    civil: "dict[int, tuple[int, int, int]]" = {}
    if reading.kind == "count":
        form = _object(spellings["count"])
        for row in chosen_rows:
            day, second = _anchored(column, _uniform(state), row, {}, state, cache)
            written = _spelled_count(day, second, reading.member, form, state)
            if _civil(day, civil)[0] > cut:
                out[row] = written
        return out
    spelled = typing.cast("list[list[object]]", spellings["text"])
    weights = _cumulative([int(typing.cast("int", item[6])) for item in spelled])
    if not spelled or weights[len(weights) - 1] <= 0:
        return None
    fallback = _widths(spelled)
    pools = _width_pools(spelled, True)
    widths = _stream(seed, name, "held widths")
    for row in chosen_rows:
        day, second = _anchored(column, _uniform(state), row, {}, state, cache)
        key = spelled[_pick(weights, _uniform(state))]
        written = _spelled_text(day, second, reading.member, key, fallback, pools, widths)
        if _civil(day, civil)[0] > cut:
            out[row] = written
    return out


# -- THE BIRTHS (lane DATES): a held birth column written from its years alone ----------------------------------------
#
# The generate step writes them last among the dates, once the zone's other date columns are written (`births_begun`,
# then for each birth column `birth_bound_by` for each column it never follows, then `birth_written`), one column's
# cells at a time, so it never holds more than one column's text beside the persons.


@dataclasses.dataclass
class Births:
    """The births being written (lane DATES): the zone's part, each twin row's unit (its person's number where the
    persons are given, else the row), each unit's latest day a birth may take per birth column, and each birth
    column's days and ticks written so far (`same_as` reads them)."""

    entries: "dict[str, object]"
    order: "list[str]"
    readings: "dict[str, Reading]"
    rows: int
    units: "list[int] | None"
    seed: int
    bounds: "dict[str, dict[int, int]]"
    written: "dict[str, tuple[list[int], list[int]]]"
    # Each birth column's units' ages, from the twin's age column it is tied to (`birth_aged_by`): the age (or
    # `_AGE_TOP`) of the unit's first row holding one, and that row's day of the tie's date column (`_ABSENT` for none).
    aged: "dict[str, dict[int, tuple[int, int]]]" = dataclasses.field(default_factory=dict)
    # Each tied birth column's score a row so far, and the columns read into it (`birth_scored_by`).
    scores: "dict[str, list[float]]" = dataclasses.field(default_factory=dict)
    scored: "dict[str, list[str]]" = dataclasses.field(default_factory=dict)
    # ...and the first and the last day a birth may fall on for every age its unit's rows write (`birth_agreed_by`, on
    # the finished twin alone).
    agreed: "dict[str, dict[int, tuple[int, int]]]" = dataclasses.field(default_factory=dict)


def writes_held_dates() -> bool:
    """Whether this zone writes held columns of dates at all (`BIRTH_YEARS_KEPT` or `HELD_DATES_ON_THE_CALENDAR`): the
    record's other zones then leave such a column to it (the groups zone takes none as its key)."""
    return BIRTH_YEARS_KEPT or HELD_DATES_ON_THE_CALENDAR


def birth_columns(zone: "dict[str, object]") -> "tuple[str, ...]":
    """The birth columns the zone's `births` part writes (lane DATES), in the table's order; none where it holds none.
    Raises `DatesError` for a damaged zone; no I/O."""
    found = _object(zone)
    if "births" not in found:
        return ()
    part = _object(found["births"])
    listed = part["order"] if "order" in part else None
    if not isinstance(listed, list):
        raise DatesError("The dates zone is damaged: its births name no order.")
    return tuple(_word(name) for name in listed)


def birth_before(zone: "dict[str, object]", name: str) -> "tuple[str, ...]":
    """The zone's date columns a birth column never follows on a row of the real table (its `before`), each of which
    the zone writes: the columns whose twin cells bound the birth (`birth_bound_by`). Raises `DatesError` for a damaged
    zone; no I/O."""
    found = _object(zone)
    entry = _object(_object(_object(found["births"])["columns"])[name])
    entries = _object(found["columns"]) if "columns" in found else {}
    listed = entry["before"] if "before" in entry else []
    if not isinstance(listed, list):
        raise DatesError("The dates zone is damaged: a birth's earlier columns are no list.")
    return tuple(_word(other) for other in listed if isinstance(other, str) and other in entries)


def births_begun(zone: "dict[str, object]", rows: int, people: "list[str] | None", seed: int = 0) -> Births:
    """The births of a twin of ``rows`` rows begun (lane DATES): ``people`` names each row's person (None where the
    table has no person column). Raises `DatesError` for a damaged zone or one of another version; no I/O."""
    found = _object(zone)
    _versioned(found)
    part = _object(found["births"]) if "births" in found else {}
    entries = _object(part["columns"]) if "columns" in part else {}
    order = [name for name in birth_columns(found) if name in entries]
    readings: "dict[str, Reading]" = {}
    for name in order:
        reading = _object(_object(entries[name])["reading"])
        readings[name] = Reading(_word(reading["kind"]), _word(reading["member"]))
    for name in found["columns"] if "columns" in found and isinstance(found["columns"], dict) else {}:
        entry = _object(_object(found["columns"])[name])
        reading = _object(entry["reading"])
        readings[_word(name)] = Reading(_word(reading["kind"]), _word(reading["member"]))
    units: "list[int] | None" = None
    if people is not None and len(people) == rows:
        codes: "dict[str, int]" = {}
        units = []
        for cell in people:
            key = _bare(cell)
            if key not in codes:
                codes[key] = len(codes)
            units += [codes[key]]
    return Births(entries, order, readings, rows, units, seed, {}, {}, {})


def birth_age_inputs(zone: "dict[str, object]", name: str) -> "tuple[str, str]":
    """The age column a birth column is tied to and the date column its ages are counted to ('' for a year, or
    none): the twin's cells `birth_aged_by` reads (lane DATES). ('', '') where the birth is tied to no age."""
    found = _object(zone)
    entry = _object(_object(_object(found["births"])["columns"])[name])
    if "age" not in entry:
        return "", ""
    tie = _object(entry["age"])
    return _word(tie["column"]), _word(tie["event"]) if "event" in tie else ""


def birth_tie_columns(zone: "dict[str, object]", name: str) -> "tuple[str, ...]":
    """The columns a birth column's tie reads (`tie_births`), once each in order; none where it holds no tie."""
    found = _object(zone)
    return tuple(birth_tie_columns_of(_object(_object(_object(found["births"])["columns"])[name])))


def birth_scored_by(births: Births, name: str, column: str, cells: "list[str]") -> None:
    """The tie's terms of ``column`` added into each row's score for the birth column ``name``, read off the twin's
    ``cells`` of that column (lane DATES). Raises `DatesError` for a damaged zone; no I/O."""
    entry = _object(births.entries[name])
    if "tie" not in entry or len(cells) != births.rows:
        return
    tie = _object(entry["tie"])
    terms = typing.cast("list[list[object]]", tie["terms"])
    coefficients = [float(typing.cast(float, value)) for value in typing.cast("list[object]", tie["coefficients"])]
    if len(coefficients) != len(terms) + 1:
        return
    scores = births.scores[name] if name in births.scores else [0.0] * births.rows
    for at in range(len(terms)):
        if _word(terms[at][0]) != column:
            continue
        coefficient = coefficients[at + 1]
        for row in range(births.rows):
            scores[row] += coefficient * _tie_value(terms[at], cells[row])
    births.scores[name] = scores
    if name not in births.scored:
        births.scored[name] = []
    births.scored[name] += [column]


def _dealt_by_score(births: Births, name: str, entry: "dict[str, object]", chosen: "dict[int, tuple[int, int]]",
                    first_rows: "dict[int, int]") -> "dict[int, tuple[int, int]]":
    """The units' births dealt again by the tie's score of each unit's first row plus a residual of the fit's spread:
    the earliest birth to the lowest score (so the youngest to the highest, as the year's score reads). The births'
    days are the same, only their persons move; the unit's ``chosen`` stands where the tie read no column."""
    tie = _object(entry["tie"]) if "tie" in entry else None
    if tie is None or name not in births.scores:
        return chosen
    if sorted(births.scored[name]) != sorted(birth_tie_columns_of(entry)):
        return chosen
    intercept = float(typing.cast(float, typing.cast("list[object]", tie["coefficients"])[0]))
    residual = float(typing.cast(float, tie["residual"]))
    state = _stream(births.seed, name, "birth tie")
    scores = births.scores[name]
    placed: "list[tuple[float, int]]" = []
    for unit in sorted(chosen):
        noise = -6.0
        for _k in range(12):
            noise += _uniform(state)
        placed += [(intercept + scores[first_rows[unit]] + residual * noise, unit)]
    placed = sorted(placed)
    values = sorted(chosen[unit] for unit in chosen)
    dealt: "dict[int, tuple[int, int]]" = {}
    for at in range(len(placed)):
        dealt[placed[at][1]] = values[at]
    return dealt


def birth_tie_columns_of(entry: "dict[str, object]") -> "list[str]":
    """The columns a birth entry's tie reads, once each in order."""
    if "tie" not in entry:
        return []
    names: "list[str]" = []
    for term in typing.cast("list[list[object]]", _object(entry["tie"])["terms"]):
        column = _word(term[0])
        if column not in names:
            names += [column]
    return names


def birth_aged_by(births: Births, name: str, ages: "list[str]", events: "list[str] | None" = None) -> None:
    """Each unit's age for the birth column ``name``, read off the twin's ``ages`` (the age column it is tied to) on the
    unit's first row holding one, with that row's day of ``events`` (the tie's date column, where it has one). Raises
    `DatesError` for a damaged zone; no I/O."""
    entry = _object(births.entries[name])
    if len(ages) != births.rows or (events is not None and len(events) != births.rows):
        return
    read = _ages_read(ages)
    if read is None:
        return
    event_reading = None
    tie = _object(entry["age"]) if "age" in entry else {}
    if events is not None and "event" in tie and _word(tie["event"]) in births.readings:
        event_reading = births.readings[_word(tie["event"])]
    found: "dict[int, tuple[int, int]]" = {}
    placeholders = _PLACEHOLDER_DAYS
    for row in range(births.rows):
        if read[row] == _AGE_NONE:
            continue
        unit = _unit_of(births, entry, row)
        if unit in found:
            continue
        day = _ABSENT
        if events is not None and event_reading is not None:
            moment = moment_of(events[row], event_reading) if _bare(events[row]) else None
            # A placeholder day (1 January 1900, written for no value) dates no age.
            if moment is None or moment[0] in placeholders:
                continue
            day = moment[0]
        found[unit] = (read[row], day)
    births.aged[name] = found


def birth_agreed_by(births: Births, name: str, ages: "list[str]", events: "list[str]") -> None:
    """The days each unit's birth of the column ``name`` may fall on for the age every one of its rows writes to be its
    whole years on that row's date (lane DATES, plan P4-D642): `days_born`, read off the finished twin's ``ages`` and
    ``events`` (the birth's age column and its date column, `birth_age_inputs`). A row that writes an age of 90 or more
    says nothing. Raises `DatesError` for a damaged zone; no I/O."""
    entry = _object(births.entries[name])
    tie = _object(entry["age"]) if "age" in entry else {}
    if "event" not in tie or len(ages) != births.rows or len(events) != births.rows:
        return
    reading = births.readings[_word(tie["event"])]
    units: "dict[int, int]" = {}
    numbers: "list[int]" = []
    for row in range(births.rows):
        unit = _unit_of(births, entry, row)
        if unit not in units:
            units[unit] = len(units)
        numbers += [units[unit]]
    days = [_ABSENT if day in _PLACEHOLDER_DAYS else day for day in _moments_read(events, reading)[0]]
    held = days_born(numbers, len(units), ages, days)
    births.agreed[name] = {unit: window for unit, window in zip(units, held) if window is not None}


def days_born(units: "list[int]", count: int, ages: "list[str]", events: "list[int]",
              ) -> "list[tuple[int, int] | None]":
    """The first and the last day each of `count` units may be born on for the whole years from that day to each of its
    rows' dates (`events`) to be the age the row writes (`ages`): a year for the first row, narrowed by each row after
    that can be right with those before it. None for a unit no row of which writes an age under 90 beside a date."""
    cache: "dict[int, tuple[int, int, int]]" = {}
    spans: "dict[tuple[int, int], tuple[int, int]]" = {}
    out: "list[tuple[int, int] | None]" = [None] * count
    for row in range(len(units)):
        value = _plain_value(ages[row])
        if value is None or not 0 <= value < AGE_SAID_WHOLE or events[row] == _ABSENT:
            continue
        key = int(value), events[row]
        if key not in spans:
            spans[key] = _born_between(key[0], key[1], cache)
        held, span = out[units[row]], spans[key]
        both = span if held is None else (max(held[0], span[0]), min(held[1], span[1]))
        out[units[row]] = both if both[0] <= both[1] else held
    return out


def _born_between(age: int, at: int, cache: "dict[int, tuple[int, int, int]]") -> "tuple[int, int]":
    """The first and the last day of birth that make a person `age` whole years old on the day `at`."""
    year, month, date = _civil(at, cache)
    ends = [parsing.days_from_civil(year - years, month, min(date, _days_in(year - years, month))) for years in (age + 1, age)]
    return ends[0] + 1, ends[1]


def born_within(day: int, window: "tuple[int, int]", by_week: bool = False) -> int:
    """A day of birth moved into a window: to its own month and day in the year that brings it there, else to a day of
    the window its place in the year gives; the day itself where it stands inside. ``by_week``, for a column whose days
    follow the week (`follows_the_week`: a first visit): from there to its own weekday where that day, at most three away,
    stands in the window too."""
    if window[0] <= day <= window[1]:
        return day
    moved = window[0] + day % (window[1] - window[0] + 1)
    _year, month, date = parsing.civil_from_days(day)
    for year in range(parsing.civil_from_days(window[0])[0], parsing.civil_from_days(window[1])[0] + 1):
        there = parsing.days_from_civil(year, month, min(date, _days_in(year, month)))
        if window[0] <= there <= window[1]:
            moved = there
    alike = moved + (weekday(day) - weekday(moved) + WEEK // 2) % WEEK - WEEK // 2
    return alike if by_week and window[0] <= alike <= window[1] else moved


def follows_the_week(days: "list[int]") -> bool:
    """Whether a column's days follow the week: its two rarest weekdays hold fewer than half the days an even week would
    give them (an operation, a visit). Births fall a little less often on weekends and do not."""
    held = [0] * WEEK
    for day in days:
        if day != _ABSENT:
            held[weekday(day)] += 1
    return sum(sorted(held)[:2]) * WEEK < sum(held)


def _aged_day(tie: "dict[str, object]", age: int, event: int, cut: int, state: "list[int]",
              cache: "dict[int, tuple[int, int, int]]") -> "int | None":
    """A birth day from an age (lane DATES): its day of the year made up, its year the one that gives that age --
    counted to the tie's year (the year before it as often as the real rows' later birthdays) or to the row's own
    date -- and the cohort's year (the cut) for a top-coded age or a year at or before the cut. None where the tie
    cannot place it (a date tie with no date on the row)."""
    doy = _uniform(state)
    if age == _AGE_TOP:
        month, date = _month_and_date(cut, doy)
        return parsing.days_from_civil(cut, month, date)
    if "event" in tie:
        if event == _ABSENT:
            return None
        at_year, at_month, at_date = _civil(event, cache)
        year = at_year - age
        month, date = _month_and_date(year, doy)
        if (month, date) > (at_month, at_date):
            year = year - 1
            month, date = _month_and_date(year, doy)
    else:
        # The ages were counted on one day of the year, unknown, which the share of later birthdays places: a made-up
        # day of the year past it was not yet that age's birthday, so its year is one earlier.
        late = typing.cast("int", tie["late"])
        year = typing.cast("int", tie["year"]) - age - (1 if doy * PER >= PER - late else 0)
        month, date = _month_and_date(year, doy)
    if year <= cut:
        year = cut
        month, date = _month_and_date(cut, doy)
    return parsing.days_from_civil(year, month, date)


def _month_and_date(year: int, share: float) -> "tuple[int, int]":
    """The month and day of the month a share of the year names (0 the first of January)."""
    start = parsing.days_from_civil(year, 1, 1)
    length = parsing.days_from_civil(year + 1, 1, 1) - start
    found = parsing.civil_from_days(start + min(length - 1, int(share * length)))
    return found[1], found[2]


def _unit_of(births: Births, entry: "dict[str, object]", row: int) -> int:
    """A row's unit for one birth column: its person's number where the column is written one a person, else the
    row itself (a row's number past every person's)."""
    if births.units is not None and entry["one_a_person"] is True:
        return births.units[row]
    return -1 - row


def birth_bound_by(births: Births, name: str, other: str, cells: "list[str]") -> None:
    """Each unit's latest day the birth column ``name`` may take, lowered by the twin's ``cells`` of the date column
    ``other`` (one it never follows on a real row): a unit's birth lies at or before every such date of its rows.
    Raises `DatesError` for a damaged zone; no I/O."""
    entry = _object(births.entries[name])
    if other not in births.readings or len(cells) != births.rows:
        return
    reading = births.readings[other]
    bounds = births.bounds[name] if name in births.bounds else {}
    placeholders = _PLACEHOLDER_DAYS
    for row in range(births.rows):
        cell = cells[row]
        if not _bare(cell):
            continue
        found = moment_of(cell, reading)
        # A placeholder day (1 January 1900, written for no value) bounds no birth.
        if found is None or found[0] in placeholders:
            continue
        unit = _unit_of(births, entry, row)
        if unit not in bounds or found[0] < bounds[unit]:
            bounds[unit] = found[0]
    births.bounds[name] = bounds


def _held_reads(cell: str, reading: Reading) -> bool:
    """Whether a cell of the description's twin's held column holds a value the column's reading reads (a made-up date
    of the room, a year): the rows that twin dates are the rows the twin's births are written on."""
    if not _bare(cell):
        return False
    if reading.kind == YEAR_READING:
        return _year_of_cell(cell) is not None or (len(_bare(cell)) == 4 and _figure_count(cell) == 4)
    if reading.kind == LAYOUT_READING:
        items = parsing.layout_items(reading.member)
        found_layout = parsing.layout_reading(cell, items) if items is not None else None
        return found_layout is not None and found_layout[0][0:10] not in parsing.calendar_placeholders()
    found = moment_of(cell, reading)
    return found is not None and found[0] not in _PLACEHOLDER_DAYS


def _chosen_birth_rows(births: Births, entry: "dict[str, object]", given: "list[str]", name: str) -> "list[int]":
    """The rows a birth column holds a date on where the description's twin holds none it reads (a two-figure year
    with no room: blank): as many persons as the real column's share of its persons holding one (as many rows, where
    it is not written one a person), chosen evenly at random among them, every row of a chosen person."""
    state = _stream(births.seed, name, "birth rows")
    rows = births.rows
    one = births.units is not None and entry["one_a_person"] is True
    share_of = typing.cast("int", entry["persons"]) if one else typing.cast("int", entry["present"])
    whole = typing.cast("int", entry["persons_all"]) if one else typing.cast("int", entry["rows"])
    if whole <= 0:
        return []
    units: "list[int]" = []
    seen: "dict[int, int]" = {}
    for row in range(rows):
        unit = _unit_of(births, entry, row)
        if unit not in seen:
            seen[unit] = len(units)
            units += [unit]
    need = min(len(units), (share_of * len(units) + whole // 2) // whole)
    taken: "dict[int, int]" = {}
    for at in range(len(units)):
        if (len(units) - at) * _uniform(state) < need - len(taken):
            taken[units[at]] = 1
    return [row for row in range(rows) if _unit_of(births, entry, row) in taken and not _bare(given[row])]


def _birth_day(blocks: "list[list[int]]", bound: "int | None", state: "list[int]",
               cache: "dict[int, tuple[int, int, int]]") -> int:
    """One made-up birth day: a block by its people, a year evenly inside it, a day evenly inside the year -- at or
    before ``bound`` where given (the blocks cut there; the bound's own day where no block reaches back to it)."""
    limit = _civil(bound, cache)[0] if bound is not None else None
    spans: "list[tuple[int, int]]" = []
    weights: "list[float]" = []
    for first, last, people in blocks:
        top = last if limit is None else min(last, limit)
        if top < first:
            continue
        spans += [(first, top)]
        weights += [people * (top - first + 1) / (last - first + 1)]
    if not spans:
        return typing.cast("int", bound)
    cumulative: "list[float]" = []
    total = 0.0
    for weight in weights:
        total += weight
        cumulative += [total]
    target = _uniform(state) * total
    index = 0
    while index < len(cumulative) - 1 and cumulative[index] <= target:
        index += 1
    first, top = spans[index]
    year = min(top, first + int(_uniform(state) * (top - first + 1)))
    start = parsing.days_from_civil(year, 1, 1)
    end = parsing.days_from_civil(year, 12, 31)
    if bound is not None:
        end = min(end, bound)
    return start + min(end - start, int(_uniform(state) * (end - start + 1)))


def _year_written(cell: str, year: int) -> str:
    """A cell of the description's twin's held column of years with its run of four figures written as ``year``, or
    the year alone where the cell holds no such run."""
    for place in range(len(cell) - 3):
        run = all(character in _DIGITS for character in cell[place: place + 4])
        alone = (place == 0 or cell[place - 1] not in _DIGITS) and (place + 4 >= len(cell)
                                                                    or cell[place + 4] not in _DIGITS)
        if run and alone:
            return f"{cell[:place]}{year:04d}{cell[place + 4:]}"
    return f"{year:04d}"


def birth_written(births: Births, name: str, given: "list[str]") -> "list[str]":
    """A birth column's twin cells (lane DATES), from ``given``, the description's twin's cells of it.

    The column holds a birth on the rows that twin holds a value its reading reads (made-up dates of the room, years),
    or, where it holds none (a two-figure year with no room), on rows chosen as the real column's share
    (`_chosen_birth_rows`); every other cell is written back as that twin wrote it. Each unit (a person, where the
    column is written one a person; else a row) takes ONE birth: the day of an earlier birth column naming the same
    day (`same_as`) where that column holds one on the row, else a block of years by its people, a year evenly inside
    it, a day evenly inside the year (`_birth_day`), at or before every date of the unit's rows the real table never
    puts before it (`birth_bound_by`). A cohort year (the cut) stands for every age of 90 or more; no block reaches
    before it. The day is written in that twin's spellings, dealt by rank (`_keys_dealt`), or by the census of the
    column's spellings; a count in its own count form; a year in its four figures. Same zone, cells and seed, same
    cells. Raises `DatesError` for a damaged zone; no I/O.
    """
    entry = _object(births.entries[name])
    reading = births.readings[name]
    rows = births.rows
    if len(given) != rows:
        raise DatesError("The dates zone's births were handed a column of another length.")
    blocks = _rows(entry["years"])
    cache: "dict[int, tuple[int, int, int]]" = {}
    present = [row for row in range(rows) if _held_reads(given[row], reading)]
    dealt = bool(present)
    if not present:
        present = _chosen_birth_rows(births, entry, given, name)
    bounds = births.bounds[name] if name in births.bounds else {}
    same = _word(entry["same_as"]) if "same_as" in entry else ""
    copied = births.written[same] if same and same in births.written else None
    state = _stream(births.seed, name, "births")
    clocked = reading.kind == "text" and reading.member in CLOCK_MEMBERS
    chosen: "dict[int, tuple[int, int]]" = {}
    days = [_ABSENT] * rows
    ticks = [-1] * rows
    aged = births.aged[name] if name in births.aged else {}
    agreed = births.agreed[name] if name in births.agreed else {}
    tie = _object(entry["age"]) if "age" in entry else {}
    cut = typing.cast("int", entry["cut"])
    last_of_cut = parsing.days_from_civil(cut + 1, 1, 1) - 1
    first_rows: "dict[int, int]" = {}
    drawn_alone: "dict[int, tuple[int, int]]" = {}
    # A SECOND SPELLING OF THE SAME BIRTH (`same_as`) takes the earlier column's day for its whole unit (release 40e's
    # outside review, item 2): where the earlier column is empty on some of a person's rows, those rows take the day
    # it names on the person's other rows, so a person holds one birth in both columns.
    unit_copied: "dict[int, tuple[int, int]]" = {}
    if copied is not None:
        for row in present:
            if copied[0][row] != _ABSENT:
                unit = _unit_of(births, entry, row)
                if unit not in unit_copied:
                    unit_copied[unit] = (copied[0][row], copied[1][row])
    for row in present:
        unit = _unit_of(births, entry, row)
        if unit in unit_copied:
            continue
        if unit not in chosen:
            first_rows[unit] = row
            bound = bounds[unit] if unit in bounds else None
            from_age = _aged_day(tie, aged[unit][0], aged[unit][1], cut, state, cache) if unit in aged else None
            if from_age is not None and unit in agreed and agreed[unit][0] > last_of_cut:
                from_age = born_within(from_age, agreed[unit])
            day = from_age if from_age is not None and (bound is None or from_age <= bound) else _birth_day(
                blocks, bound, state, cache)
            tick = int(_uniform(state) * DAY) * TICKS if clocked else -1
            chosen[unit] = (day, tick)
            if from_age is None or unit not in aged:
                drawn_alone[unit] = chosen[unit]
    # THE BIRTH'S TIE (`BIRTH_TIED`): the births drawn from the years alone dealt again among their persons by the
    # score the persons' own rows give; a dealt birth past its person's bound is drawn again under it.
    if drawn_alone and "tie" in entry:
        reordered = _dealt_by_score(births, name, entry, drawn_alone, first_rows)
        for unit in reordered:
            day, tick = reordered[unit]
            if unit in bounds and day > bounds[unit]:
                day = _birth_day(blocks, bounds[unit], state, cache)
            chosen[unit] = (day, tick)
    # THE COHORT'S FIRST DAY MOVED ONE DAY ON for a birth this column draws with a clock (release 40e's outside review,
    # item 1): a stamp is drawn as an instant and written in a spelling that may carry an offset behind it (`-05:00`),
    # so a birth drawn on the first day of the cohort year could be written on the last day of the year before -- a
    # year no block holds, past the cut. A day later, every offset (at most 14 hours) keeps it in the cohort year.
    first_of_cut = parsing.days_from_civil(cut, 1, 1)
    for row in present:
        unit = _unit_of(births, entry, row)
        if copied is not None and copied[0][row] != _ABSENT:
            days[row], ticks[row] = copied[0][row], copied[1][row]
        elif unit in unit_copied:
            days[row], ticks[row] = unit_copied[unit]
        else:
            days[row], ticks[row] = chosen[unit]
            if clocked and days[row] == first_of_cut:
                days[row] = first_of_cut + 1
            continue
        # ...a column written with a clock takes midday where the earlier spelling wrote the day alone (item 2: a
        # stamp without its clock reads as no stamp; at midday every offset keeps the earlier spelling's day).
        if clocked and days[row] != _ABSENT and ticks[row] < 0:
            ticks[row] = (DAY // 2) * TICKS
    births.written[name] = (days, ticks)
    out = [cell for cell in given]
    if reading.kind == YEAR_READING:
        for row in present:
            out[row] = _year_written(given[row], _civil(days[row], cache)[0])
        return out
    if reading.kind == LAYOUT_READING:
        for row in present:
            year, month, date = _civil(days[row], cache)
            out[row] = parsing.written_layout_date(reading.member, f"{year:04d}-{month:02d}-{date:02d}")
        return out
    spellings = _object(entry["spellings"])
    spell_state = _stream(births.seed, name, "birth spellings")
    if reading.kind == "count":
        form = _object(spellings["count"])
        for row in present:
            written = _spelled_count(days[row], max(ticks[row], 0), reading.member, form, spell_state)
            out[row] = written if written else given[row]
        return out
    spelled = typing.cast("list[list[object]]", spellings["text"])
    if not spelled:
        return out
    weights = _cumulative([int(typing.cast("int", item[6])) for item in spelled])
    fallback = _widths(spelled)
    given_keys = _keys_dealt(days, ticks, given, reading) if dealt else {}
    pools = _width_pools([given_keys[row] for row in given_keys], False) if given_keys else _width_pools(spelled, True)
    widths = _stream(births.seed, name, "birth widths")
    for row in present:
        if row in given_keys:
            key = given_keys[row]
        else:
            key = spelled[_pick(weights, _uniform(spell_state))] if weights[len(weights) - 1] > 0 else spelled[0]
        out[row] = _spelled_text(days[row], ticks[row], reading.member, key, fallback, pools, widths)
    return out


# -- MONTH-ONLY DATES (lane DATES, `MONTH_ONLY_DATES_KEPT`): a date column's cells known to the month alone ------------
#
# A registry writes a date to the day, to the month (`03/2019`) or to the year. The description reads the cells it
# does not read as dates as no date (`n_unparsed`), and its twin writes each as a stand-in no date reader reads
# (`text-4296`): on the health data zoo's tumor registry 5,008 of 20,000 cells, so `pandas.to_datetime(...,
# format="mixed")` raised on the twin. The census reads such a column's month-only cells (`_month_only_of`: a month of
# one or two figures, a mark `/`, `-` or `.`, a year of four); the zone keeps their years pooled into blocks the floor
# of people hold, their months' shares of the twelve and their written layouts' shares (`_month_only_entry`), never a
# cell; and the generate step writes as many of the description's twin's stand-ins as the real column held month-only
# cells as month-only dates in those layouts (`partial_written`).
# One cell is read by `date_counts.a_month_only`, which the text zone asks too.


def _month_only_of(cells: "list[str]") -> "dict[str, object] | None":
    """A column's month-only cells: their rows, years and months, and how many are written in each layout (a mark and
    a month of two figures or one); None where it holds none. Kept by the census alone, never in the zone."""
    rows: "list[int]" = []
    years: "list[int]" = []
    months: "list[int]" = []
    layouts: "dict[str, int]" = {}
    for row in range(len(cells)):
        found = date_counts.a_month_only(cells[row])
        if found is None:
            continue
        year, month, mark, padded = found
        rows += [row]
        years += [year]
        months += [month]
        key = f"{mark}{'2' if padded else '1'}"
        layouts[key] = (layouts[key] if key in layouts else 0) + 1
    if not rows:
        return None
    return {"rows": rows, "years": years, "months": months, "layouts": layouts, "of": len(cells)}


def _month_only_entry(found: "dict[str, object]", owners: "list[int] | None", floor: int,
                      cache: "dict[int, tuple[int, int, int]]") -> "dict[str, object] | None":
    """A column's month-only part of the zone: the count of such cells, their years pooled into blocks each held by the
    floor of people (`_floored_years`), the twelve months' shares and the layouts' shares, per million. None where
    fewer people than the floor hold such a cell."""
    rows = typing.cast("list[int]", found["rows"])
    years = typing.cast("list[int]", found["years"])
    months = typing.cast("list[int]", found["months"])
    layouts = typing.cast("dict[str, int]", found["layouts"])
    held: "dict[tuple[int, int], int]" = {}
    counts: "dict[int, int]" = {}
    for at in range(len(rows)):
        unit = owners[rows[at]] if owners is not None else rows[at]
        if (unit, years[at]) in held:
            continue
        held[(unit, years[at])] = 1
        counts[years[at]] = (counts[years[at]] if years[at] in counts else 0) + 1
    blocks = _floored_years(counts, floor)
    if not blocks:
        return None
    month_counts = [0] * 12
    for month in months:
        month_counts[month - 1] += 1
    keys = sorted(layouts)
    return {"count": len(rows), "rows": typing.cast("int", found["of"]), "years": blocks,
            "months": _per_million(month_counts), "layouts": [[key, share] for key, share in
                                                               zip(keys, _per_million([layouts[key] for key in keys]))]}


def partial_columns(zone: "dict[str, object]") -> "tuple[str, ...]":
    """The date columns whose month-only cells the zone counted (lane DATES), in name order; none where none."""
    found = _object(zone)
    part = _object(found["partial"]) if "partial" in found else {}
    return tuple(sorted(_word(name) for name in part))


def partial_written(zone: "dict[str, object]", name: str, cells: "list[str]", stand_ins: "list[int]",
                    seed: int = 0) -> "list[str] | None":
    """A date column's twin cells with month-only dates written on the rows ``stand_ins`` names -- where the
    description's twin wrote a stand-in for a cell it reads as no date -- as many as the real column held month-only
    cells (lane DATES).

    THE DESCRIPTION'S TWIN'S VALUES STAND AS VALUES: the stand-ins are taken whole, one different stand-in at a time
    in an order drawn from the seed, until as many rows as the real column's month-only cells are taken, and each
    different stand-in becomes ONE month-only date, different from every other one written where the zone's years and
    months leave room: so the count of different values, the heaviest values and every count over rows that twin
    meets its description with stand as they were. Each date: a block of years by its people, a year evenly inside
    it, a month by the twelve months' shares, a layout by the layouts' shares. Every other cell is kept. None where
    the zone holds no such column. Same zone, cells, rows and seed, same cells. Raises `DatesError` for a damaged
    zone; no I/O.
    """
    found = _object(zone)
    _versioned(found)
    part = _object(found["partial"]) if "partial" in found else {}
    if name not in part:
        return None
    entry = _object(part[name])
    blocks = _rows(entry["years"])
    months = _cumulative(_numbers(entry["months"]))
    layouts = typing.cast("list[list[object]]", entry["layouts"])
    layout_weights = _cumulative([int(typing.cast("int", item[1])) for item in layouts])
    wanted = entry["count"]
    if not isinstance(wanted, int) or isinstance(wanted, bool) or not blocks or not layouts:
        return None
    out = [_text(cell) for cell in cells]
    classes: "dict[str, list[int]]" = {}
    for row in stand_ins:
        key = out[row]
        if key in classes:
            classes[key] += [row]
        else:
            classes[key] = [row]
    state = _stream(seed, name, "month only")
    keys = [key for key in classes]
    # A stand-in order drawn from the seed (Fisher and Yates, from the end).
    for at in range(len(keys) - 1, 0, -1):
        other = min(at, int(_uniform(state) * (at + 1)))
        keys[at], keys[other] = keys[other], keys[at]
    cache: "dict[int, tuple[int, int, int]]" = {}
    used: "dict[str, int]" = {}
    taken = 0
    for key in keys:
        if taken >= wanted:
            break
        written = ""
        for _try in range(MONTH_ONLY_TRIES):
            year = _civil(_birth_day(blocks, None, state, cache), cache)[0]
            month = _pick(months, _uniform(state)) + 1
            layout = _word(layouts[_pick(layout_weights, _uniform(state))][0])
            mark, padded = layout[0:1], layout[1:2] == "2"
            written = f"{month:02d}{mark}{year}" if padded else f"{month}{mark}{year}"
            if written not in used:
                break
        used[written] = 1
        for row in classes[key]:
            out[row] = written
        taken += len(classes[key])
    return out


# The draws a month-only date takes to find one no other stand-in of its column was written as (`partial_written`).
MONTH_ONLY_TRIES = 64


def held_dates_written(zone: "dict[str, object]") -> "tuple[str, ...]":
    """The held date columns the zone writes (lane DATES): those read as every date column is (`held_dates`) and the
    births, in name order. Read by subscript and type checks alone; none where the zone holds neither."""
    found = zone if isinstance(zone, dict) else {}
    names: "list[str]" = []
    listed = found["held_dates"] if "held_dates" in found else None
    if isinstance(listed, list):
        names += [name for name in listed if isinstance(name, str)]
    part = found["births"] if "births" in found else None
    if isinstance(part, dict) and "order" in part and isinstance(part["order"], list):
        names += [name for name in part["order"] if isinstance(name, str)]
    return tuple(sorted(names))


def rewrite_mixed(zone: "dict[str, object]", name: str, cells: "list[str]", seed: int = 0) -> "list[str]":
    """A twin column's cells with every cell that reads as a date written again as a made-up date.

    For a column the zone's `mixed` part names (dates among other values): the generate step writes the
    column from its other zones, then hands its cells here; each one that reads as a date under the column's
    member is replaced by a made-up date (the calendar's month and weekday, the clock, a made-up day of the
    month) in one of the column's own spellings. Every other cell is kept as it is.
    """
    found = _object(zone)
    _versioned(found)
    mixed = _object(found["mixed"]) if "mixed" in found else {}
    if name not in mixed:
        return list(cells)
    entry = _object(mixed[name])
    reading_entry = _object(entry["reading"])
    reading = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
    column = _prepared_column(name, entry)
    spellings = _object(entry["spellings"])
    spelled = typing.cast("list[list[object]]", spellings["text"])
    weights = _cumulative([int(typing.cast("int", item[6])) for item in spelled])
    fallback = _widths(spelled)
    pools = _width_pools(spelled, True)
    widths = _stream(seed, name, "mixed widths")
    state = _stream(seed, name, "mixed")
    cache: "dict[tuple[int, ...], list[float]]" = {}
    out: "list[str]" = []
    for row in range(len(cells)):
        cell = _text(cells[row])
        if not _bare(cell) or moment_of(cell, reading) is None or not spelled or weights[len(weights) - 1] <= 0:
            out += [cell]
            continue
        day, second = _anchored(column, _uniform(state), row, {}, state, cache)
        chosen = spelled[_pick(weights, _uniform(state))]
        out += [_spelled_text(day, second, reading.member, chosen, fallback, pools, widths)]
    return out


# -- THE TIES (lane STATS-B): a chained gap placed by the other columns of its row ---------------------------------
#
# WHAT IT CARRIES. A chain keeps its gap's quantile function by the levels of one label column (a duration by
# service), and nothing else of the row: on the battery's cases table an operation's minutes followed the service
# alone, so a regression of the duration on the case's class and urgency, a recovery time's rank correlation with
# the duration and a logistic of a critical-care stay on the hours all read nothing (0 of 9 runs each). The TIE of a
# chain is a linear fit, on the protected computer, of the gap's NORMAL SCORE WITHIN ITS CELL (the rows the zone
# draws alike: one level of its label, or one weekday of its reference) on the other modelled columns of the row --
# a number's normal score on its quantile points and whether it is a number, a label's levels -- each term entering
# only where its z reaches `TIE_GATE_Z` (the two-sided 0.001 level, as the relations zone screens its blocks), at most
# `TIE_TERMS_MOST` of them, fitted on at most `TIE_ROWS` rows spread over the table. It is a model, never data: its
# terms, coefficients and residual spread, a number's `TIE_GRID` quantile points (the relations zone's own), a
# label's level spellings (the relations zone's own).
#
# HOW THE TWIN READS IT (`tied_again`, the last step of the generate step, after every other zone): each tied
# chain's gaps on the twin are DEALT AGAIN within each cell, the cell's own gaps (the twin's, so each cell's
# quantile function stands exactly) to its rows in the order of a score, the fit's prediction from the twin's own
# cells of the row plus a residual of the fit's spread; the column is its reference plus its gap; a column chained
# to a moved one moves with it (its own gap kept); a row where an ordering the real table never breaks would break
# keeps every date it had. Nothing else of the twin moves.

# The rows a tie is fitted on (lane STATS-E: every row up to the relations zone's own 200,000; it was 8,000). Fitted
# on 8,000 rows, a tie's coefficients carried that sample's error into every twin alike, and at 100,000 rows the
# analyses' standard errors are smaller than it: the battery's cases table's critical care read the risk class's
# effect 0.47 and 0.43 against a real 0.61 (error 0.017) and the emergency's 1.00 and 1.03 against 0.81 on both twins,
# its recovery time and its duration's terms off by as much. A wide table's candidates are first screened on at most
# `TIE_SCREEN_ROWS` of them (the screen only ranks them); those kept are fitted on every one.
TIE_ROWS = 200_000
TIE_SCREEN_ROWS = 8000
TIE_GATE_Z = 3.290527
TIE_TERMS_MOST = 12
TIE_LEVELS_MOST = 30
TIE_LEAST_ROWS = 400
TIE_LEAST_CELLS = 40
TIE_GRID = 201
TIE_CANDIDATES_MOST = 48
_TIE_SCORE = "score"
_TIE_PRESENT = "present"
_TIE_LEVEL = "level"


@dataclasses.dataclass(frozen=True)
class TieHeld:
    """A column's cells on a tie's rows, held as what a tie reads of each cell and never as their texts (lane WIDE-3).

    A tie reads a number's cell by its plain value alone (`_plain_value`)
    and a label's by its bare spelling alone (`_bare`). So a NUMBER holds
    each row's plain value as binary64 bytes (`values`, 8 a row,
    little-endian, `arrays.value_table`; 0.0 where the cell holds none)
    and a byte a row saying whether it holds one (`present`); a LABEL
    holds each row's code (`codes`, the fewest bytes a row that hold the
    count) into its different bare spellings (`spellings`, in the order
    first met). `tie_values` and `tie_spellings` give them back, each the
    value the cell's text gives, so every tie is the as-built one, bit
    for bit. A number costs 9 bytes a row and a label 1 or 2, whatever its
    cells' length and however many of them differ (a pointer a row and a
    text a different spelling before: about 60 bytes a row for a column of
    six-decimal readings, 140 for one of 73 characters a cell).
    """

    kind: str
    rows: int
    values: "bytes | bytearray"
    present: bytes
    codes: chain_walk.Packed
    spellings: "tuple[str, ...]"


@dataclasses.dataclass
class TieSource:
    """One column a chain's tie may read: its name, its kind ("number" or "label"), its cells on `tie_rows`' rows (as
    texts, or held as values: `TieHeld`), a number's quantile points (the relations zone's grid) and a label's levels,
    commonest first (the relations zone's)."""

    name: str
    kind: str
    cells: "list[str] | TieHeld"
    grid: "list[float]"
    levels: "list[str]"
    # Its place in the table's order: a chain's dependents are the columns after its own.
    place: int = -1


def tie_held(cells: "list[str]", rows: "list[int]", kind: str) -> TieHeld:
    """A column's cells on a tie's rows (`tie_rows`) held as `TieHeld` holds them: a "number" column's plain values,
    any other column's bare spellings. A fixed function of its arguments; raises TypeError for a cell that is not text
    and IndexError for a row the cells do not hold."""
    if kind == "number":
        values: "list[float]" = []
        present = bytearray(len(rows))
        for at in range(len(rows)):
            value = _plain_value(cells[rows[at]])
            if value is None:
                values += [0.0]
            else:
                values += [value]
                present[at] = 1
        return TieHeld(kind, len(rows), arrays.value_table(values), bytes(present), chain_walk.packed(0, 1), ())
    code_of: "dict[str, int]" = {}
    spellings: "list[str]" = []
    codes: "list[int]" = []
    for row in rows:
        bare = _bare(cells[row])
        if bare not in code_of:
            code_of[bare] = len(spellings)
            spellings += [bare]
        codes += [code_of[bare]]
    width = chain_walk.width_for(max(0, len(spellings) - 1))
    packed = chain_walk.packed(len(codes), width)
    for byte in range(width):
        packed.data[byte::width] = bytes([(code >> (8 * byte)) & 255 for code in codes])
    return TieHeld(kind, len(rows), b"", b"", packed, tuple(spellings))


def tie_values(held: TieHeld, rows: "list[int]") -> "list[float | None]":
    """A held number's plain value at each of `rows` (None where its cell holds none): `_plain_value` of each cell."""
    if held.kind != "number":
        raise ValueError("synthtwin internal check: a tie read a label's cells as numbers.")
    every = arrays.held_values(held.values, b"", 0)
    present = held.present
    return [every[row] if present[row] else None for row in rows]


def tie_spellings(held: TieHeld, rows: "list[int]") -> "list[str]":
    """A held label's bare spelling at each of `rows`: `_bare` of each cell."""
    if held.kind == "number":
        raise ValueError("synthtwin internal check: a tie read a number's cells as words.")
    spellings, data, width = held.spellings, held.codes.data, held.codes.width
    if width == 1:
        return [spellings[data[row]] for row in rows]
    return [spellings[chain_walk.read_code(data, width, row)] for row in rows]


def _source_values(source: TieSource, rows: "list[int]") -> "list[float | None]":
    """A tie source's plain value at each of `rows` (its cells' places), held or as texts."""
    cells = source.cells
    if isinstance(cells, list):
        return [_plain_value(cells[row]) for row in rows]
    return tie_values(cells, rows)


def _source_spellings(source: TieSource, rows: "list[int]") -> "list[str]":
    """A tie source's bare spelling at each of `rows` (its cells' places), held or as texts."""
    cells = source.cells
    if isinstance(cells, list):
        return [_bare(cells[row]) for row in rows]
    return tie_spellings(cells, rows)


def tie_words(source: TieSource) -> "list[str]":
    """Every row of a tie source as the identities read a label's cells (`inside_relations.identities_of`, by their
    bare spellings): the held spellings, or the texts themselves."""
    cells = source.cells
    if isinstance(cells, list):
        return cells
    return tie_spellings(cells, list(range(cells.rows)))


def tie_cells(cells: "list[str]", rows: "list[int]") -> "list[str]":
    """A column's cells on a tie's rows, each spelling held once (one text for every cell that writes it), so a label's
    or a coarse number's many rows cost a reference each (lane STATS-E: a tie read on 200,000 rows)."""
    seen: "dict[str, str]" = {}
    out: "list[str]" = []
    for row in rows:
        cell = cells[row]
        if cell not in seen:
            seen[cell] = cell
        out += [seen[cell]]
    return out


def tie_rows(rows: int) -> "list[int]":
    """The rows a chain's tie is fitted on: every row up to `TIE_ROWS`, else `TIE_ROWS` rows spread evenly."""
    if rows <= TIE_ROWS:
        return list(range(rows))
    return [(k * rows) // TIE_ROWS for k in range(TIE_ROWS)]


def tie_grid(grid: "list[float]") -> "list[float]":
    """`TIE_GRID` points of a quantile function of more points (its ends kept)."""
    if len(grid) <= TIE_GRID:
        return [float(value) for value in grid]
    last = len(grid) - 1
    return [float(grid[(k * last) // (TIE_GRID - 1)]) for k in range(TIE_GRID)]


def plain_value(cell: object) -> "float | None":
    """A cell's number where the whole cell is one plain finite number, else None (the ties' reading, for another
    zone's writer: lane CLOCK-1's bounds)."""
    return _plain_value(cell)


def source_values(source: TieSource, rows: "list[int]") -> "list[float | None]":
    """A tie source's plain value at each of `rows` (its cells' places), held or as texts (for lane CLOCK-1's bounds)."""
    return _source_values(source, rows)


def source_spellings(source: TieSource, rows: "list[int]") -> "list[str]":
    """A tie source's bare spelling at each of `rows` (its cells' places), held or as texts (for lane CLOCK-1's
    bounds)."""
    return _source_spellings(source, rows)


def _plain_value(cell: object) -> "float | None":
    """A cell's number where the whole cell is one plain finite number, else None."""
    bare = _bare(cell)
    if not bare:
        return None
    try:
        value = float(bare)
    except ValueError:
        return None
    return value if math.isfinite(value) else None


def _grid_share(grid: "list[float]", value: float) -> float:
    """Where `value` stands on a quantile function's points, as a share in (0, 1): the middle of the points equal to
    it, else read between the two points around it; a value past an end at that end, held half a point inside."""
    count = len(grid)
    low, high = 0, count
    while low < high:
        middle = (low + high) // 2
        if grid[middle] < value:
            low = middle + 1
        else:
            high = middle
    first = low
    low, high = first, count
    while low < high:
        middle = (low + high) // 2
        if grid[middle] <= value:
            low = middle + 1
        else:
            high = middle
    after = low
    last = count - 1
    if after > first:
        place = (first + after - 1) / 2.0
    elif first == 0:
        place = 0.0
    elif first >= count:
        place = float(last)
    else:
        below, above = grid[first - 1], grid[first]
        place = (first - 1) + ((value - below) / (above - below) if above > below else 0.5)
    share = place / last if last > 0 else 0.5
    edge = 0.5 / count
    return min(max(share, edge), 1.0 - edge)


def _tie_value(term: "list[object]", cell: object) -> float:
    """One term of a tie at one cell: a label level's indicator, a number's presence, or a number's normal score."""
    kind = _word(term[1])
    if kind == _TIE_LEVEL:
        return 1.0 if _bare(cell) == _word(term[2]) else 0.0
    value = _plain_value(cell)
    if kind == _TIE_PRESENT:
        return 1.0 if value is not None else 0.0
    if value is None:
        return 0.0
    grid = [float(typing.cast(float, point)) for point in typing.cast("list[object]", term[2])]
    return chain_walk.normal_score(_grid_share(grid, value))


def _term_values(term: "list[object]", source: TieSource, rows: "list[int]") -> "list[float]":
    """`_tie_value` of one term at each of `rows` of its column's source (its cells' places), read off the value a tie
    reads of each cell (`_source_values`, `_source_spellings`: lane WIDE-3, the cells held as values), the term's
    quantile points read once rather than a cell at a time (lane STATS-E: a tie fitted on every row of a large table
    read them 48 terms by 200,000 rows by 201 points); the same numbers in the same order."""
    kind = _word(term[1])
    if kind == _TIE_LEVEL:
        word = _word(term[2])
        return [1.0 if bare == word else 0.0 for bare in _source_spellings(source, rows)]
    values = _source_values(source, rows)
    if kind == _TIE_PRESENT:
        return [1.0 if value is not None else 0.0 for value in values]
    grid = [float(typing.cast(float, point)) for point in typing.cast("list[object]", term[2])]
    out: "list[float]" = []
    for value in values:
        out += [0.0 if value is None else chain_walk.normal_score(_grid_share(grid, value))]
    return out


def _cell_scores(values: "list[int]", keys: "list[str]") -> "list[float]":
    """Each value's normal score among the values of its own key (mid-ranks for ties)."""
    by_key: "dict[str, list[tuple[int, int]]]" = {}
    for at in range(len(values)):
        key = keys[at]
        if key not in by_key:
            by_key[key] = []
        by_key[key] += [(values[at], at)]
    out = [0.0 for _value in values]
    for key in by_key:
        ordered = sorted(by_key[key])
        count = len(ordered)
        start = 0
        while start < count:
            end = start
            while end + 1 < count and ordered[end + 1][0] == ordered[start][0]:
                end += 1
            score = chain_walk.normal_score((start + end + 1) / (2.0 * count))
            for at in range(start, end + 1):
                out[ordered[at][1]] = score
            start = end + 1
    return out


def _cholesky_solved(matrix: "list[list[float]]", right: "list[float]") -> "tuple[list[float], list[list[float]]] | None":
    """The solution of `matrix x = right` and the inverse of `matrix` by Cholesky, or None where it is not positive."""
    size = len(matrix)
    lower = [[0.0 for _j in range(size)] for _i in range(size)]
    for i in range(size):
        for j in range(i + 1):
            total = matrix[i][j]
            for k in range(j):
                total -= lower[i][k] * lower[j][k]
            if i == j:
                if total <= 1e-9 * max(1.0, matrix[i][i]):
                    return None
                lower[i][i] = math.sqrt(total)
            else:
                lower[i][j] = total / lower[j][j]
    inverse = [[0.0 for _j in range(size)] for _i in range(size)]
    for column in range(size):
        unit = [1.0 if row == column else 0.0 for row in range(size)]
        forward = [0.0 for _k in range(size)]
        for i in range(size):
            total = unit[i]
            for k in range(i):
                total -= lower[i][k] * forward[k]
            forward[i] = total / lower[i][i]
        back = [0.0 for _k in range(size)]
        for i in range(size - 1, -1, -1):
            total = forward[i]
            for k in range(i + 1, size):
                total -= lower[k][i] * back[k]
            back[i] = total / lower[i][i]
        for row in range(size):
            inverse[row][column] = back[row]
    solution = [math.fsum([inverse[i][k] * right[k] for k in range(size)]) for i in range(size)]
    return solution, inverse


def _tie_fit(gram: "list[list[float]]", cross: "list[float]", total: float, rows: int,
             chosen: "list[int]") -> "tuple[list[float], list[float], float] | None":
    """Least squares on the Gram matrix's terms `chosen` (the intercept first): coefficients, their z and the residual spread."""
    matrix = [[gram[i][j] for j in chosen] for i in chosen]
    right = [cross[i] for i in chosen]
    solved = _cholesky_solved(matrix, right)
    if solved is None or rows <= len(chosen) + 1:
        return None
    beta, inverse = solved
    explained = math.fsum([beta[k] * right[k] for k in range(len(chosen))])
    variance = max(total - explained, 0.0) / (rows - len(chosen))
    zs = []
    for k in range(len(chosen)):
        spread = math.sqrt(max(variance * inverse[k][k], 0.0))
        zs += [beta[k] / spread if spread > 0.0 else 0.0]
    return beta, zs, math.sqrt(variance)


def _candidate_terms(sources: "list[TieSource]", picked: "list[int]", skip: "set[str]") -> "list[list[object]]":
    """The terms a tie may read: each number's score (and its presence where both states hold enough rows), each label
    level but the commonest that holds enough of the picked rows and not all of them."""
    terms: "list[list[object]]" = []
    for source in sources:
        if source.name in skip:
            continue
        if source.kind == "number":
            if len(source.grid) < 3:
                continue
            values = _source_values(source, picked)
            present = sum(1 for value in values if value is not None)
            if present >= TIE_LEAST_CELLS:
                terms += [[source.name, _TIE_SCORE, list(source.grid)]]
            if TIE_LEAST_CELLS <= present <= len(values) - TIE_LEAST_CELLS:
                terms += [[source.name, _TIE_PRESENT]]
        else:
            counts: "dict[str, int]" = {}
            bares = _source_spellings(source, picked)
            for bare in bares:
                counts[bare] = (counts[bare] if bare in counts else 0) + 1
            for level in source.levels[1:TIE_LEVELS_MOST]:
                held = counts[_bare(level)] if _bare(level) in counts else 0
                if TIE_LEAST_CELLS <= held <= len(bares) - TIE_LEAST_CELLS:
                    terms += [[source.name, _TIE_LEVEL, _bare(level)]]
    return terms


def _chain_gap(days: "list[int]", ticks: "list[int]", reference_days: "list[int]", reference_ticks: "list[int]",
               row: int) -> "int | None":
    """A row's gap from its reference: in ticks where both cells write a clock, else in days; None where either is absent."""
    if days[row] == _ABSENT or reference_days[row] == _ABSENT:
        return None
    if ticks[row] >= 0 and reference_ticks[row] >= 0:
        return _instant(days[row], ticks[row]) - _instant(reference_days[row], reference_ticks[row])
    return days[row] - reference_days[row]


_GAP_VALUE = "gap value"
_GAP_SCORE = "gap score"
_LOGISTIC_ROUNDS = 25
_LOGISTIC_HALVINGS = 30


def _selected(values: "list[list[float]]", response: "list[float]", forced: "list[int]") -> "list[int] | None":
    """The terms a forward selection keeps (the intercept, row 0 of `values`, always): each step the candidate of the
    largest |z| while it reaches `TIE_GATE_Z`, at most `TIE_TERMS_MOST`; None where the intercept alone cannot be fitted.
    `forced` are the candidates at least one of which must enter for the selection to stand (else None)."""
    size = len(values)
    gram = [[0.0 for _j in range(size)] for _i in range(size)]
    for i in range(size):
        for j in range(i + 1):
            gram[i][j] = gram[j][i] = math.fsum([a * b for a, b in zip(values[i], values[j])])
    cross = [math.fsum([a * b for a, b in zip(values[i], response)]) for i in range(size)]
    total = math.fsum([value * value for value in response])
    rows = len(response)
    chosen = [0]
    if _tie_fit(gram, cross, total, rows, chosen) is None:
        return None
    while len(chosen) <= TIE_TERMS_MOST:
        best: "tuple[float, int] | None" = None
        for candidate in range(1, size):
            if candidate in chosen:
                continue
            trial = _tie_fit(gram, cross, total, rows, chosen + [candidate])
            if trial is None:
                continue
            strength = abs(trial[1][len(chosen)])
            if strength >= TIE_GATE_Z and (best is None or strength > best[0]):
                best = (strength, candidate)
        if best is None:
            break
        chosen += [best[1]]
    if forced and not [at for at in chosen if at in forced]:
        return None
    return chosen


def _logistic_deviance(columns: "list[list[float]]", outcome: "list[float]", beta: "list[float]",
                       pulls: "typing.Sequence[float]" = ()) -> float:
    """A logistic fit's deviance at ``beta`` (each row's chance kept off nought and one by its predictor's bound), and
    ``pulls`` times the coefficients' squares."""
    total: "list[float]" = [-0.5 * pull * value * value for pull, value in zip(pulls, beta) if pull]
    for row in range(len(outcome)):
        eta = math.fsum([beta[k] * columns[k][row] for k in range(len(columns))])
        bounded = min(max(eta, -30.0), 30.0)
        chance = 1.0 / (1.0 + chain_walk.exponential(-bounded))
        total += [chain_walk.natural_log(chance if outcome[row] > 0.5 else 1.0 - chance)]
    return -2.0 * math.fsum(total)


def _logistic_fit(columns: "list[list[float]]", outcome: "list[float]", pull: float = 0.0) -> "list[float] | None":
    """Logistic regression by iteratively reweighted least squares (row 0 of `columns` the intercept); None where it
    does not settle in `_LOGISTIC_ROUNDS` rounds or a step cannot be solved. ``pull`` times each coefficient's square is
    added to the deviance (never the intercept's), so a term that parts the outcomes for good settles too.

    A STEP THAT RAISES THE DEVIANCE IS HALVED until it does not (at most `_LOGISTIC_HALVINGS` times; lane STATS-D), as
    the relations zone's `logistic` does. Without it the first full step from the intercept overshot a rare level
    holding many events (the battery's cases table at one seed: 46 rows of the highest risk class in the fit, 22 of
    them to critical care, its log odds 6.4 after one step against a maximum-likelihood 2.4), its rows' weights fell to
    the floor, the next steps swung it between -5e8 and 4e8, and the unsettled last one was kept: the twin sent none of
    the class's 107 patients to critical care against 36 per cent, and the class's effect read 0.43 against 0.66."""
    size = len(columns)
    rows = len(outcome)
    share = math.fsum(outcome) / rows
    if share <= 0.0 or share >= 1.0:
        return None
    beta = [0.0 for _k in range(size)]
    beta[0] = chain_walk.natural_log(share / (1.0 - share))
    deviance = _logistic_deviance(columns, outcome, beta)
    pulls = [0.0] + [pull for _k in range(1, size)]
    for _round in range(_LOGISTIC_ROUNDS):
        eta = [math.fsum([beta[k] * columns[k][row] for k in range(size)]) for row in range(rows)]
        weights: "list[float]" = []
        working: "list[float]" = []
        for row in range(rows):
            bounded = min(max(eta[row], -30.0), 30.0)
            chance = 1.0 / (1.0 + chain_walk.exponential(-bounded))
            weight = max(chance * (1.0 - chance), 1e-9)
            weights += [weight]
            working += [eta[row] + (outcome[row] - chance) / weight]
        matrix = [[math.fsum([columns[i][row] * columns[j][row] * weights[row] for row in range(rows)])
                   for j in range(size)] for i in range(size)]
        for k in range(size) if pull else []:
            matrix[k][k] += pulls[k]
        right = [math.fsum([columns[i][row] * weights[row] * working[row] for row in range(rows)]) for i in range(size)]
        solved = _cholesky_solved(matrix, right)
        if solved is None:
            return None
        proposed = solved[0]
        step = [proposed[k] - beta[k] for k in range(size)]
        share_of_step = 1.0
        reached = _logistic_deviance(columns, outcome, proposed, pulls)
        halved = 0
        while not reached <= deviance + 1e-9 * (1.0 + abs(deviance)) and halved < _LOGISTIC_HALVINGS:
            share_of_step = share_of_step / 2.0
            proposed = [beta[k] + share_of_step * step[k] for k in range(size)]
            reached = _logistic_deviance(columns, outcome, proposed, pulls)
            halved += 1
        change = max(abs(value) for value in step)
        beta = proposed
        deviance = reached
        if change < 1e-8:
            return beta
    return None


def _gap_terms(gaps: "list[int]", keys: "list[str]", mean: float, spread: float) -> "tuple[list[float], list[float]]":
    """A chain's two gap terms a dependent reads: the gap standardized by the real table's mean and spread, and its
    normal score within its cell (among the rows it is read on)."""
    values = [(gap - mean) / spread for gap in gaps]
    return values, _cell_scores(gaps, keys)


def _dependent_response(source: TieSource, picked: "list[int]") -> "tuple[list[int], list[float]] | None":
    """A dependent's rows (places in `picked`) and response on them: a two-level label's rows holding either level (1.0
    its second level), a number's rows holding a number (its normal score on its quantile points); None for any other
    column. Its cells are read at `picked`, the places of its source's cells (lane WIDE-3: held as values)."""
    rows: "list[int]" = []
    response: "list[float]" = []
    if source.kind == "number":
        if len(source.grid) < 3:
            return None
        values = _source_values(source, picked)
        for at in range(len(values)):
            value = values[at]
            if value is not None:
                rows += [at]
                response += [chain_walk.normal_score(_grid_share(source.grid, value))]
        return rows, response
    if len(source.levels) != 2:
        return None
    first, second = _bare(source.levels[0]), _bare(source.levels[1])
    bares = _source_spellings(source, picked)
    for at in range(len(bares)):
        bare = bares[at]
        if bare == first or bare == second:
            rows += [at]
            response += [1.0 if bare == second else 0.0]
    return rows, response


def _dependents_of(sources: "list[TieSource]", picked: "list[int]", gaps: "list[int]", keys: "list[str]",
                   skip: "set[str]", after: int, by: str) -> "list[dict[str, object]]":
    """Each modelled column the chain's gap places (lane STATS-B): a number or a two-level label of the row standing
    after the chained column (`after`, its place) whose fit on the row's other columns and the gap's two terms
    (`_gap_terms`) keeps a gap term; its terms and coefficients. The label the gap is kept by (`by`) is read, never
    dealt."""
    if len(gaps) < TIE_LEAST_ROWS:
        return []
    mean = math.fsum([float(gap) for gap in gaps]) / len(gaps)
    spread = math.sqrt(math.fsum([(gap - mean) * (gap - mean) for gap in gaps]) / len(gaps))
    if spread <= 0.0:
        return []
    gap_values, gap_scores = _gap_terms(gaps, keys, mean, spread)
    out: "list[dict[str, object]]" = []
    for source in sources:
        if source.name in skip or source.name == by or source.place <= after:
            continue
        found = _dependent_response(source, picked)
        if found is None or len(found[0]) < TIE_LEAST_ROWS:
            continue
        rows, response = found
        if source.kind != "number" and (sum(1 for value in response if value > 0.5) < TIE_LEAST_CELLS
                                        or sum(1 for value in response if value < 0.5) < TIE_LEAST_CELLS):
            continue
        offered = _candidate_terms([other for other in sources if other.name != source.name],
                                   [picked[at] for at in rows], skip)[:TIE_CANDIDATES_MOST]
        value_term: "list[object]" = ["", _GAP_VALUE, mean, spread]
        score_term: "list[object]" = ["", _GAP_SCORE]
        terms: "list[list[object]]" = [value_term, score_term] + offered
        values = [[1.0 for _at in rows], [gap_values[at] for at in rows], [gap_scores[at] for at in rows]]
        for term in offered:
            column = [other for other in sources if other.name == _word(term[0])][0]
            values += [_term_values(term, column, [picked[at] for at in rows])]
        chosen = _selected(values, response, [1, 2])
        if chosen is None:
            continue
        kept_terms = [terms[at - 1] for at in chosen[1:]]
        columns = [values[at] for at in chosen]
        if source.kind == "number":
            size = len(columns)
            gram = [[math.fsum([a * b for a, b in zip(columns[i], columns[j])]) for j in range(size)]
                    for i in range(size)]
            cross = [math.fsum([a * b for a, b in zip(columns[i], response)]) for i in range(size)]
            total = math.fsum([value * value for value in response])
            fitted = _tie_fit(gram, cross, total, len(response), list(range(size)))
            if fitted is None:
                continue
            out += [{"column": source.name, "kind": "number", "terms": kept_terms, "coefficients": fitted[0],
                     "residual": fitted[2], "grid": list(source.grid)}]
        else:
            beta = _logistic_fit(columns, response)
            if beta is None:
                continue
            out += [{"column": source.name, "kind": "label", "terms": kept_terms, "coefficients": beta,
                     "yes": _bare(source.levels[1]), "no": _bare(source.levels[0])}]
    return out


def _forward_tie(sources: "list[TieSource]", picked: "list[int]", response: "list[float]",
                 offered: "list[list[object]]") -> "tuple[list[list[object]], list[float], float] | None":
    """A tie's forward fit (lane STATS-B, `tie_chains`; lane DATES, `tie_births`): of the terms ``offered``, each one in
    turn whose z on the response's scores reaches `TIE_GATE_Z`, at most `TIE_TERMS_MOST`; the terms kept, the
    coefficients (the intercept first) and the residual spread, or None where no term enters."""
    # The candidates a wide table offers past `TIE_CANDIDATES_MOST` are screened first: the terms whose own
    # correlation with the gap's score is the largest stay (ties by the table's order).
    # ...screened on every picked row where they are few, else on at most `TIE_SCREEN_ROWS` spread over them (the
    # screen only ranks the candidates; each one kept is read on every row below).
    looked = list(range(len(picked)))
    if len(offered) > TIE_CANDIDATES_MOST and len(picked) > TIE_SCREEN_ROWS:
        looked = [(k * len(picked)) // TIE_SCREEN_ROWS for k in range(TIE_SCREEN_ROWS)]
    looked_response = [response[at] for at in looked]
    mean_response = math.fsum(looked_response) / len(looked_response)
    screened: "list[tuple[float, int, list[object], list[float]]]" = []
    for at_term in range(len(offered)):
        term = offered[at_term]
        column = [source for source in sources if source.name == _word(term[0])][0]
        column_values = _term_values(term, column, [picked[at] for at in looked])
        mean_value = math.fsum(column_values) / len(column_values)
        spread = math.fsum([(value - mean_value) * (value - mean_value) for value in column_values])
        if spread <= 0.0:
            continue
        joint = math.fsum([(value - mean_value) * (other - mean_response)
                           for value, other in zip(column_values, looked_response)])
        screened += [(-abs(joint) / math.sqrt(spread), at_term, term, column_values)]
    strongest = sorted([(item[0], item[1]) for item in screened])[:TIE_CANDIDATES_MOST]
    kept_at = sorted([at_term for _strength, at_term in strongest])
    by_at: "dict[int, tuple[list[object], list[float]]]" = {}
    for item in screened:
        if len(looked) != len(picked) and item[1] in kept_at:
            column = [source for source in sources if source.name == _word(item[2][0])][0]
            by_at[item[1]] = (item[2], _term_values(item[2], column, picked))
        else:
            by_at[item[1]] = (item[2], item[3])
    terms = [by_at[at_term][0] for at_term in kept_at]
    if not terms:
        return None
    values = [[1.0 for _at in picked]] + [by_at[at_term][1] for at_term in kept_at]
    size = len(values)
    gram = [[0.0 for _j in range(size)] for _i in range(size)]
    for i in range(size):
        for j in range(i + 1):
            gram[i][j] = gram[j][i] = math.fsum([a * b for a, b in zip(values[i], values[j])])
    cross = [math.fsum([a * b for a, b in zip(values[i], response)]) for i in range(size)]
    total = math.fsum([value * value for value in response])
    chosen = [0]
    best_fit = _tie_fit(gram, cross, total, len(picked), chosen)
    while best_fit is not None and len(chosen) <= TIE_TERMS_MOST:
        best: "tuple[float, int] | None" = None
        for candidate in range(1, size):
            if candidate in chosen:
                continue
            trial = _tie_fit(gram, cross, total, len(picked), chosen + [candidate])
            if trial is None:
                continue
            strength = abs(trial[1][len(chosen)])
            if strength >= TIE_GATE_Z and (best is None or strength > best[0]):
                best = (strength, candidate)
        if best is None:
            break
        chosen += [best[1]]
        best_fit = _tie_fit(gram, cross, total, len(picked), chosen)
    if best_fit is None or len(chosen) < 2:
        return None
    beta, _zs, residual = best_fit
    return [terms[at - 1] for at in chosen[1:]], [beta[0]] + beta[1:], residual


def tie_births(zone: "dict[str, object]", gathered: Census, rows_used: "list[int]", sources: "list[TieSource]") -> int:
    """Each birth column of `zone` tied to no age and copying no other birth gains its tie (`tie`) where the other
    columns of its row place its YEAR (lane DATES, `BIRTH_TIED`); the ties made.

    The response is each picked row's birth year -- a year at or before the cut counted as the cut -- as its normal
    score among them (`_cell_scores`, one cell); the terms are the modelled columns' (`_candidate_terms`), entered by
    the chains' forward fit (`_forward_tie`). `rows_used` and `sources` as `tie_chains` reads them. Deterministic: a
    fixed function of its inputs. Raises what the census's lists raise on a mismatch (the caller then writes the zone
    without them).
    """
    from synthtwin import taxonomy

    if not BIRTH_TIED or "births" not in zone:
        return 0
    part = _object(zone["births"])
    entries = _object(part["columns"])
    cut = taxonomy.year_cutoff(taxonomy.SAFE_HARBOR_REFERENCE_YEAR)
    ties: "dict[str, dict[str, object]]" = {}
    for name in birth_columns(zone):
        entry = _object(entries[name])
        if "age" in entry or _word(entry["same_as"]) or name not in gathered.birth_days:
            continue
        days = gathered.birth_days[name]
        picked: "list[int]" = []
        years: "list[int]" = []
        for at in range(len(rows_used)):
            day = days[rows_used[at]]
            if day == _ABSENT:
                continue
            picked += [at]
            years += [max(_civil(day, gathered.cache)[0], cut)]
        if len(picked) < TIE_LEAST_ROWS or len(set(years)) < 3:
            continue
        offered = _candidate_terms(sources, picked, {name})
        if not offered:
            continue
        fitted = _forward_tie(sources, picked, _cell_scores(years, [""] * len(years)), offered)
        if fitted is None:
            continue
        tie_terms, coefficients, residual = fitted
        ties[name] = {"terms": tie_terms, "coefficients": coefficients, "residual": residual}
    # ...each set once every birth is fitted, so a fit that stops leaves the zone without any.
    for name in ties:
        _object(entries[name])["tie"] = ties[name]
    return len(ties)


def tie_chains(zone: "dict[str, object]", gathered: Census, rows_used: "list[int]", sources: "list[TieSource]") -> int:
    """Each chain of `zone` gains its tie (`chain["tie"]`) where the other columns of its row place its gap; the ties made.

    `gathered` is the census the zone was built from (each date column's days and ticks a row), `rows_used` the rows
    the sources' cells stand on (`tie_rows`), `sources` the modelled columns' cells there (as texts, or held as the
    values a tie reads of them, `TieHeld`: the same ties, bit for bit). Deterministic: a fixed
    function of its inputs. A chain whose gap no term of its row places keeps no tie. Raises what the census's lists
    raise on a mismatch (the caller then writes the zone without ties).
    """
    entries = _object(zone["columns"])
    ties: "dict[str, dict[str, object]]" = {}
    for name in [_word(each) for each in typing.cast("list[object]", zone["order"])]:
        entry = _object(entries[name])
        chain = entry["chain"]
        if not isinstance(chain, dict):
            continue
        reference = _word(chain["reference"])
        if name not in gathered.days_of or reference not in gathered.days_of:
            continue
        days, ticks = gathered.days_of[name], gathered.seconds_of[name]
        reference_days, reference_ticks = gathered.days_of[reference], gathered.seconds_of[reference]
        minute = chain["scale"] == "minute"
        by = _word(chain["by"]) if minute and isinstance(chain["by"], str) else ""
        own_place = -1
        for at_name in range(len(gathered.names)):
            if gathered.names[at_name] == name and own_place < 0:
                own_place = at_name
        picked: "list[int]" = []
        gaps: "list[int]" = []
        keys: "list[str]" = []
        # ...the label the gap is kept by, read on the ties' rows (a byte a row in the census: `_label_word`).
        by_held = gathered.labels[by] if minute and by and by in gathered.labels else None
        for at in range(len(rows_used)):
            row = rows_used[at]
            gap = _chain_gap(days, ticks, reference_days, reference_ticks, row)
            if gap is None:
                continue
            picked += [at]
            gaps += [gap]
            if minute:
                keys += [_label_word(by_held, row) if by_held is not None else ""]
            else:
                keys += [f"{weekday(reference_days[row])}"]
        if len(picked) < TIE_LEAST_ROWS or len(set(gaps)) < 3:
            continue
        response = _cell_scores(gaps, keys)
        offered = _candidate_terms(sources, picked, {name, reference, by})
        if not offered:
            continue
        fitted = _forward_tie(sources, picked, response, offered)
        if fitted is None:
            continue
        tie_terms, coefficients, residual = fitted
        ties[name] = {"terms": tie_terms, "coefficients": coefficients, "residual": residual,
                      "dependents": _dependents_of(sources, picked, gaps, keys, {name, reference}, own_place, by)}
    # ...each set once every chain is fitted, so a fit that stops leaves the zone without any.
    for name in ties:
        typing.cast("dict[str, object]", _object(entries[name])["chain"])["tie"] = ties[name]
    return len(ties)


def tie_columns(zone: "dict[str, object]") -> "list[str]":
    """Every column a tie of the zone reads, once each, in order (a twin's cells of them are what `tied_again` reads)."""
    out: "list[str]" = []
    found = _object(zone)
    entries = _object(found["columns"])
    for name in [_word(each) for each in typing.cast("list[object]", found["order"])]:
        chain = _object(entries[name])["chain"]
        if not isinstance(chain, dict) or "tie" not in chain:
            continue
        tie = _object(chain["tie"])
        for term in typing.cast("list[list[object]]", tie["terms"]):
            if _word(term[0]) not in out:
                out += [_word(term[0])]
        for dependent in typing.cast("list[object]", tie["dependents"] if "dependents" in tie else []):
            found = _object(dependent)
            for word in [_word(found["column"])] + [_word(term[0]) for term in typing.cast("list[list[object]]", found["terms"])]:
                if word and word not in out:
                    out += [word]
        by = chain["by"] if "by" in chain else ""
        if isinstance(by, str) and by and by != "weekday" and by not in out:
            out += [by]
    return out


def tie_dates(zone: "dict[str, object]") -> "list[str]":
    """The date columns `tied_again` reads, in the zone's order: each tied chain's column and its reference, and every
    column chained, at any depth, to one of them with its reference (a twin's other date columns are never read, so a
    table of millions of rows holds only these while the ties are dealt)."""
    found = _object(zone)
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    moving: "set[str]" = set()
    needed: "list[str]" = []
    for name in order:
        chain = _object(entries[name])["chain"]
        if not isinstance(chain, dict):
            continue
        reference = _word(chain["reference"])
        if "tie" in chain or reference in moving:
            moving = moving | {name}
            for each in (reference, name):
                if each not in needed:
                    needed += [each]
    # ...and every column an ordering of the real table ties to a moving one, so the orderings are read whole (a near
    # order's too, `ORDERS_NEARLY`).
    for key in ("orders", "orders_near") if ORDERS_NEARLY else ("orders",):
        for pair in typing.cast("list[list[object]]", found[key]) if key in found else []:
            if isinstance(pair, list) and len(pair) == 2:
                first, second = _word(pair[0]), _word(pair[1])
                if first in moving and second not in needed:
                    needed += [second]
                if second in moving and first not in needed:
                    needed += [first]
    return [name for name in order if name in needed]


def tied(zone: object) -> bool:
    """Whether a dates zone holds a tie (`tie_chains`)."""
    if not isinstance(zone, dict) or "columns" not in zone or "order" not in zone:
        return False
    return bool([name for name in typing.cast("list[object]", zone["order"])
                 if isinstance(name, str) and isinstance(_object(zone["columns"])[name], dict)
                 and isinstance(_object(_object(zone["columns"])[name])["chain"], dict)
                 and "tie" in _object(_object(_object(zone["columns"])[name])["chain"])])


def _dealt_by(latent: "dict[int, float]", cells: "list[str]") -> "list[str]":
    """The cells of `latent`'s rows dealt again among them: the smallest cell (a number's value, a label's text in
    order) to the row of the smallest latent score, and so on; every other row keeps its cell."""
    rows = sorted(latent)
    ranked: "list[tuple[float, str]]" = []
    for row in rows:
        value = _plain_value(cells[row])
        ranked += [(value if value is not None else 0.0, cells[row])]
    ranked = sorted(ranked)
    takers = [row for _score, row in sorted((latent[row], row) for row in rows)]
    out = list(cells)
    for at in range(len(takers)):
        out[takers[at]] = ranked[at][1]
    return out


# A GAP THAT PLACES LESS THAN A SMALL EFFECT PLACES NOTHING (lane FIXJ1). A dependent is dealt again on the twin's
# gaps by its own fit -- the gap's two terms and the few of the row's columns the fit kept -- and a residual, so every
# relation it holds with the row's other columns is drawn again from that fit alone. A gap that moves the column by a
# fraction of its spread therefore dealt it at random: on the public operations table the age at the operation, placed
# by the stay's length at 0.09 of its spread (a rank correlation of 0.00 between the two in the real table), was dealt
# twice, and its tie with the anaesthesia class went from 0.35 to 0.02 and women's age from a year below men's to
# above it (the death model, the class by age and the age of women against men lost). A dependent is dealt only where one of
# its gap terms reaches `DEPENDENT_LEAST_EFFECT` on a standard scale: a number's coefficient on its normal scores, a
# two-level label's coefficient on the log odds over the logistic's own spread; a smaller one leaves the column as the
# relations zone drew it. The critical-care stay a case's hours place (0.42 on that scale, lane STATS-B's case) is
# still dealt. With `DEPENDENTS_SMALL_LEFT` off, every dependent is dealt, as before.
DEPENDENTS_SMALL_LEFT = True
DEPENDENT_LEAST_EFFECT = 0.1


# The standard logistic's variance, pi squared over three, written out (landing 40m: the offline scanner admits from
# math only frexp, fsum, isfinite, ldexp and sqrt; lane FIXJ1 had read `math.pi`).
_LOGISTIC_VARIANCE = 3.289868133696453


def dependent_effect(entry: "dict[str, object]") -> float:
    """A dependent's largest gap effect on a standard scale (lane FIXJ1, `DEPENDENT_LEAST_EFFECT`): the largest
    absolute coefficient of its gap terms, a number's as fitted (on its normal scores), a label's over the logistic's
    spread, |b| / sqrt(b * b + pi * pi / 3); 0.0 where it keeps none. A fixed function of the entry; raises nothing."""
    terms = entry["terms"] if "terms" in entry and isinstance(entry["terms"], list) else []
    coefficients = entry["coefficients"] if "coefficients" in entry and isinstance(entry["coefficients"], list) else []
    number = "kind" in entry and entry["kind"] == "number"
    largest = 0.0
    for at in range(len(terms)):
        term = terms[at]
        if not isinstance(term, list) or len(term) < 2 or term[1] not in (_GAP_VALUE, _GAP_SCORE):
            continue
        if at + 1 >= len(coefficients) or not isinstance(coefficients[at + 1], (int, float)):
            continue
        size = abs(float(coefficients[at + 1]))
        effect = size if number else size / math.sqrt(size * size + _LOGISTIC_VARIANCE)
        largest = max(largest, effect)
    return largest


def _dependents_dealt(dependents: "list[object]", gaps: "dict[int, int]", keys: "dict[int, str]",
                      cells: "dict[str, list[str]]", exclude: "typing.Collection[str]", seed: int, name: str,
                      out: "dict[str, list[str]]") -> None:
    """Each dependent of a tied chain (`_dependents_of`) dealt again by its fit on the twin's row, the twin's own gap
    among its terms: a number's cells among its rows holding a number by the fit plus a residual, a two-level label's
    two levels among its rows holding either by the fit plus a logistic draw. Each dealt column is written into
    `out` and `cells` (a later dependent reads it). A dependent whose gap effect is under `DEPENDENT_LEAST_EFFECT`
    (`dependent_effect`) is left as it stands (lane FIXJ1, `DEPENDENTS_SMALL_LEFT`)."""
    rows_with = sorted(gaps)
    for dependent in dependents:
        entry = _object(dependent)
        column = _word(entry["column"])
        terms = typing.cast("list[list[object]]", entry["terms"])
        if column in exclude or column not in cells or not all(
                (not _word(term[0])) or _word(term[0]) in cells for term in terms):
            continue
        if DEPENDENTS_SMALL_LEFT and dependent_effect(entry) < DEPENDENT_LEAST_EFFECT:
            continue
        coefficients = [float(typing.cast(float, value)) for value in typing.cast("list[object]", entry["coefficients"])]
        if len(coefficients) != len(terms) + 1:
            continue
        own = cells[column]
        number = _word(entry["kind"]) == "number"
        eligible = [row for row in rows_with
                    if (_plain_value(own[row]) is not None if number
                        else _bare(own[row]) in (_word(entry["yes"]), _word(entry["no"])))]
        if len(eligible) < 2:
            continue
        scores = _cell_scores([gaps[row] for row in eligible], [keys[row] for row in eligible])
        score_of: "dict[int, float]" = {}
        for at in range(len(eligible)):
            score_of[eligible[at]] = scores[at]
        state = _stream(seed, name + "\x00" + column, "dependent")
        latent: "dict[int, float]" = {}
        for row in eligible:
            total = coefficients[0]
            for at in range(len(terms)):
                term = terms[at]
                kind = _word(term[1])
                if kind == _GAP_VALUE:
                    value = (gaps[row] - float(typing.cast(float, term[2]))) / float(typing.cast(float, term[3]))
                elif kind == _GAP_SCORE:
                    value = score_of[row]
                else:
                    value = _tie_value(term, cells[_word(term[0])][row])
                total += coefficients[at + 1] * value
            if number:
                noise = -6.0
                for _k in range(12):
                    noise += _uniform(state)
                total += float(typing.cast(float, entry["residual"])) * noise
            else:
                u = _uniform(state)
                total += chain_walk.natural_log(u / (1.0 - u))
            latent[row] = total
        if number:
            written = _dealt_by(latent, own)
        else:
            yes = _word(entry["yes"])
            takers = [row for _score, row in sorted((-latent[row], row) for row in eligible)]
            ones = [row for row in eligible if _bare(own[row]) == yes]
            others = [row for row in eligible if _bare(own[row]) != yes]
            written = list(own)
            for at in range(len(takers)):
                source = ones[at] if at < len(ones) else others[at - len(ones)]
                written[takers[at]] = own[source]
        cells[column] = written
        out[column] = written


def _tied_chain(entries: "dict[str, object]", name: str) -> bool:
    """Whether a column of the zone is drawn from another by a chain whose distances a tie deals."""
    chain = _object(entries[name])["chain"]
    return isinstance(chain, dict) and "tie" in chain


def tied_again(zone: "dict[str, object]", cells: "dict[str, list[str]]", rows: int, seed: int,
               exclude: "typing.Collection[str]" = (),
               windows: "dict[str, tuple[int, int]] | None" = None,
               holes: "dict[str, tuple[str, ...]] | None" = None) -> "dict[str, list[str]]":
    """The twin's date columns a tie moves, written again: each tied chain's gaps dealt within its cells by the tie's
    score of the row (lane STATS-B), each column chained to a moved one moved with it; only the columns that move.

    `cells` holds the twin's cells of every date column of the zone and of every column a tie reads
    (`tie_columns`); a column missing from it is left as it stands, and so is every chain whose reference or own
    column is missing. `exclude` names the columns another zone writes by its own rule: such a chained column is
    not tied again (it moves only with a moved reference) and such a column is never dealt as a dependent. Each cell's gap is one of its cell's own gaps on the twin, so every cell's quantile function
    stands; a moved date is spelled by `_spelled_column` with the column's own cells as given (their spellings dealt
    by the rank of the instants). A row where an ordering of `orders` would break keeps all its dates, and so does a
    row whose moved date would leave its column's months or its description's window (`windows`, as `write_dates`
    reads them). `holes`, as `write_dates` reads it: a cell of a column's hole spellings holds no date, so its gap
    is never dealt to another row and the cell stays (lane CAT-B: an open end `9999-12-31` read as a date put a gap
    of eight thousand years on other rows). Same zone, cells and seed, same cells. Raises DatesError on a damaged
    zone.
    """
    found = _object(zone)
    _versioned(found)
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    # ...and never a date the zone is handed (lane DATES, `_handed`), here as in the two steps after this one.
    exclude = frozenset(exclude) | _handed(found)
    readings: "dict[str, Reading]" = {}
    original: "dict[str, tuple[list[int], list[int]]]" = {}
    seen = _holes_unread(cells, holes) or cells
    for name in order:
        if name not in cells or len(cells[name]) != rows:
            continue
        reading_entry = _object(_object(entries[name])["reading"])
        readings[name] = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
        days = [_ABSENT] * rows
        ticks = [-1] * rows
        for row in range(rows):
            moment = _moment(seen[name][row], readings[name]) if _bare(seen[name][row]) else None
            if moment is not None:
                days[row], ticks[row] = moment
        original[name] = (days, ticks)
    current: "dict[str, tuple[list[int], list[int]]]" = {}
    kept_pairs = _orders_read(found) if KEPT_IN_ORDER else []
    # ...the columns this step places anew, a tied one and one whose reference it places, in their order.
    placed_anew: "list[str]" = []
    for name in order:
        place_of = _object(entries[name])["chain"] if name in original else None
        if isinstance(place_of, dict) and _word(place_of["reference"]) in original and (
                _word(place_of["reference"]) in placed_anew or (name not in exclude and _tied_chain(entries, name))):
            placed_anew += [name]
    for at_name, name in enumerate(order):
        if name not in original:
            continue
        chain = _object(entries[name])["chain"]
        if not isinstance(chain, dict):
            continue
        reference = _word(chain["reference"])
        if reference not in original:
            continue
        # A column another zone writes by its own rule (a keyed table's later clock, moved to its key level's gap)
        # is never tied again here; it moves only with a moved reference.
        tie = _object(chain["tie"]) if "tie" in chain and name not in exclude else None
        moved_reference = reference in current
        if tie is None and not moved_reference:
            continue
        days, ticks = original[name]
        reference_days, reference_ticks = original[reference]
        now_days, now_ticks = current[reference] if moved_reference else original[reference]
        # ...a day-scale chain's gaps dealt in days, each moved date keeping its own clock, as the writer draws such a
        # chain (`_after`: a gap of days, the column's own time of day; `DAYS_AS_DAYS`): dealt as instants, a day at
        # midnight took its reference's hour.
        in_days = DAYS_AS_DAYS and chain["scale"] != "minute"
        gaps: "dict[int, int]" = {}
        hours: "dict[int, int]" = {}
        for row in range(rows):
            if in_days:
                gap = None if days[row] == _ABSENT or reference_days[row] == _ABSENT else days[row] - reference_days[row]
            else:
                gap = _chain_gap(days, ticks, reference_days, reference_ticks, row)
            if gap is not None:
                gaps[row] = gap
        # ...a tied column's distances go by its tie's score; those of one that only moves with its reference stay as
        # they are, but where its row's other dates cannot hold them now (`_dealt_in_order`; never a column another zone
        # writes, whose distances are that zone's).
        scored = tie is not None and all(_word(term[0]) in cells for term in typing.cast("list[list[object]]", tie["terms"]))
        if scored or (KEPT_IN_ORDER and name not in exclude):
            minute = chain["scale"] == "minute"
            by = _word(chain["by"]) if minute and isinstance(chain["by"], str) else ""
            terms = typing.cast("list[list[object]]", tie["terms"]) if tie is not None and scored else []
            coefficients = ([float(typing.cast(float, value)) for value in typing.cast("list[object]", tie["coefficients"])]
                            if tie is not None else [])
            residual = float(typing.cast(float, tie["residual"])) if tie is not None else 0.0
            if not scored or len(coefficients) == len(terms) + 1:
                state = _stream(seed, name, "tie")
                by_key: "dict[str, list[tuple[float, int]]]" = {}
                for row in sorted(gaps):
                    score: float = gaps[row]
                    if scored:
                        score = coefficients[0]
                        for at in range(len(terms)):
                            score += coefficients[at + 1] * _tie_value(terms[at], cells[_word(terms[at][0])][row])
                        noise = -6.0
                        for _k in range(12):
                            noise += _uniform(state)
                        score += residual * noise
                    if minute:
                        key = _level(cells, by, row) if by else ""
                    else:
                        key = f"{weekday(reference_days[row])}"
                    if key not in by_key:
                        by_key[key] = []
                    by_key[key] += [(score, row)]
                dealt: "dict[int, int]" = {}
                # ...under the limits of the dates this one stands beside, as they stand by now: a column placed later
                # keeps its order with this one in its own turn.
                order_state = _stream(seed, name, "order kept again")
                low, high = _limits_of(name, kept_pairs, {
                    other: current[other] if other in current else original[other]
                    for other in original if other not in (name, reference) and not (
                        other in placed_anew and other in order[at_name + 1:])}, rows, not in_days)
                late: "set[int]" = set()
                if KEPT_IN_ORDER and in_days and reference not in _handed(found) and "same_day" in chain:
                    same_day = _numbers(chain["same_day"])
                    late = {row for row in gaps if ticks[row] >= 0 and now_days[row] != _ABSENT
                            and _too_late_for(same_day, now_ticks[row])}
                for key in sorted(by_key):
                    placed = sorted(by_key[key])
                    values = sorted(gaps[row] for _score, row in placed)
                    if late:
                        # ...a row's side of its reference's day is that of the distance its score gives it.
                        for (_score, row), value in zip(placed, values):
                            if row in late:
                                low[row], high[row] = _off_its_day(low[row], high[row], now_days[row], value < 0)
                    if in_days and reference in _handed(found):
                        values = _traded_inside(values, [now_days[row] for _score, row in placed],
                                                _rooms(entries, [name], windows)[name])
                    elif KEPT_IN_ORDER:
                        # ...a row whose own cells write no clock beside one that does is dealt as it was, without limits.
                        begins = [(now_days[row] if now_days[row] != _ABSENT else reference_days[row]) if in_days
                                  else _instant(now_days[row], now_ticks[row])
                                  if now_ticks[row] >= 0 and ticks[row] >= 0 and reference_ticks[row] >= 0 else -_NO_LIMIT
                                  for _score, row in placed]
                        values = _dealt_in_order(
                            values, [low[row] - begin if begin != -_NO_LIMIT else -_NO_LIMIT
                                     for (_score, row), begin in zip(placed, begins)],
                            [high[row] - begin if begin != -_NO_LIMIT else _NO_LIMIT
                             for (_score, row), begin in zip(placed, begins)], order_state)
                    for at in range(len(placed)):
                        dealt[placed[at][1]] = values[at]
                # ...and the time of day with it, where the real rows of one day keep an interval (`SAME_DAY_GAPS`): a date
                # always written at midnight stays there.
                if KEPT_IN_ORDER and in_days and reference not in _handed(found) and "same_day" in chain:
                    minute_only = _prepared_column(name, _object(entries[name])).minute_only
                    hour_state = _stream(seed, name, "hours dealt")
                    for key in sorted(by_key):
                        found_hours = _hours_dealt(sorted([row for _score, row in by_key[key]]), gaps, dealt, ticks,
                                                   (reference_ticks, now_ticks), minute_only, hour_state,
                                                   _numbers(chain["same_day"]))
                        for row in found_hours:
                            hours[row] = found_hours[row]
                gaps = dealt
        new_days = list(days)
        new_ticks = list(ticks)
        for row in gaps:
            if now_days[row] == _ABSENT:
                continue
            if not in_days and ticks[row] >= 0 and reference_ticks[row] >= 0 and now_ticks[row] >= 0:
                instant = _instant(now_days[row], now_ticks[row]) + gaps[row]
                new_days[row] = instant // DAY_TICKS
                new_ticks[row] = instant - new_days[row] * DAY_TICKS
            else:
                new_days[row] = now_days[row] + gaps[row]
                new_ticks[row] = hours[row] if row in hours else new_ticks[row]
        current[name] = (new_days, new_ticks)
    if not current:
        return {}
    pairs = _orders_read(found)
    # ...and each moved column's real months (batch 4zz's fix round, the outside review's item 8: the deal rebuilt a
    # date from a gap dealt to another row, and a January start's end crossed into February, after lane IN-5's pass
    # kept every date inside): a row whose moved date would leave them keeps all its dates, as a broken order does.
    rooms = _rooms(entries, list(current), windows)
    _heads, children = _chains_of(entries, order, _handed(found))
    minute_scale: "dict[str, bool]" = {}
    for name in order:
        chain_of = _object(entries[name])["chain"]
        minute_scale[name] = isinstance(chain_of, dict) and chain_of["scale"] == "minute"
    for row in range(rows):
        if not any(current[name][0][row] != original[name][0][row] or current[name][1][row] != original[name][1][row]
                   for name in current):
            continue
        if not _row_stands(row, pairs, current, original, rooms, exclude, (children, minute_scale)):
            for name in current:
                current[name][0][row] = original[name][0][row]
                current[name][1][row] = original[name][1][row]
    out: "dict[str, list[str]]" = {}
    for name in order:
        if name not in current:
            continue
        if current[name] == original[name]:
            continue
        out[name] = _spelled_column(entries, name, current[name], rows, seed, cells[name], seen[name])
    _placed_by_gaps(found, original, current, [name for name in order if name in current and name not in exclude], cells,
                    rows, seed, exclude, out)
    return out


def _traded_inside(values: "list[int]", references: "list[int]", room: "tuple[int, int]") -> "list[int]":
    """The distances dealt to a level's units in the order of their scores, each that would take its unit's date out of
    the column's days (`room`) given to another unit for that one's own, the first further and further along the order,
    on either side, where both dates stay inside (`STRAY_TRIES`): every distance stays, and the order but for those."""
    out = list(values)
    for at in range(len(out)):
        step = 1
        while step < len(out) and not room[0] <= references[at] + out[at] <= room[1]:
            for other in (at - step, at + step):
                if (0 <= other < len(out) and room[0] <= references[at] + out[other] <= room[1]
                        and room[0] <= references[other] + out[at] <= room[1]):
                    out[at], out[other] = out[other], out[at]
                    break
            step += 1 + step // 8
    return out


def _placed_by_gaps(found: "dict[str, object]", original: "dict[str, tuple[list[int], list[int]]]",
                    current: "dict[str, tuple[list[int], list[int]]]", chained: "list[str]", cells: "dict[str, list[str]]",
                    rows: int, seed: int, exclude: "typing.Collection[str]", out: "dict[str, list[str]]") -> None:
    """THE GAP'S DEPENDENTS (lane STATS-B): each column after a tied chain of ``chained`` that the gap places, dealt
    again on the twin's own gaps as they now stand (`current`, a column it does not hold as in `original`), into `out`
    and `cells` -- but never one each person holds one value of on the twin (batch 4zz's fix round, the outside review's
    item 9: a person's group, fixed on every row of the person, was dealt row by row and took both values within all
    1,000 persons), read off the zone's person column where `cells` holds it."""
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    person = _word(found["person"]) if "person" in found and isinstance(found["person"], str) else ""
    held_by_person: "set[str]" = set()
    if person and person in cells and len(cells[person]) == rows:
        for name in order:
            chain = _object(entries[name])["chain"] if name in original else None
            if not isinstance(chain, dict) or "tie" not in chain:
                continue
            for dependent in typing.cast("list[object]", _object(chain["tie"])["dependents"]
                                         if "dependents" in _object(chain["tie"]) else []):
                column = _word(_object(dependent)["column"])
                if column in cells and column not in held_by_person and _one_a_person(cells[column], cells[person]):
                    held_by_person = held_by_person | {column}
    excluded = set(exclude) | held_by_person
    leading = _dealt_by_one(entries, [name for name in chained if name in original and _chain_reference(entries, name) in original]
                            ) if KEPT_IN_ORDER else {}
    for name in chained:
        chain = _object(entries[name])["chain"] if name in original else None
        if not isinstance(chain, dict) or "tie" not in chain:
            continue
        dependents = typing.cast("list[object]", _object(chain["tie"])["dependents"]
                                 if "dependents" in _object(chain["tie"]) else [])
        reference = _word(chain["reference"])
        if not dependents or reference not in original:
            continue
        own_days, own_ticks = current[name] if name in current else original[name]
        reference_days, reference_ticks = current[reference] if reference in current else original[reference]
        minute = chain["scale"] == "minute"
        by = _word(chain["by"]) if minute and isinstance(chain["by"], str) else ""
        gaps_now: "dict[int, int]" = {}
        keys_now: "dict[int, str]" = {}
        for row in range(rows):
            gap = _chain_gap(own_days, own_ticks, reference_days, reference_ticks, row)
            if gap is None:
                continue
            gaps_now[row] = gap
            if minute:
                keys_now[row] = _level(cells, by, row) if by else ""
            else:
                keys_now[row] = f"{weekday(original[reference][0][row])}"
        _dependents_dealt(dependents, gaps_now, keys_now, cells, excluded | {
            column for column in leading if leading[column] != name}, seed, name, out)


def _dealt_by_one(entries: "dict[str, object]", chained: "list[str]") -> "dict[str, str]":
    """Each column the distances of two or more of the dates ``chained`` place, and the one date whose distance does: none
    ("") where every one of these dates was itself placed by the column (a term of its tie), else the one whose distance
    has the greatest effect on it (`dependent_effect`).

    WHY (plan P4-D744). Each dealt the column again from the beginning, so the last date in the table's order had it and the
    others lost it: the urgency of an operation followed the days of waiting, and no longer the nights in hospital (a rank
    correlation of .10 for .45)."""
    placing: "dict[str, list[tuple[float, str, bool]]]" = {}
    for name in chained:
        chain = _object(entries[name])["chain"]
        tie = _object(chain["tie"]) if isinstance(chain, dict) and "tie" in chain else {}
        told = {told_column(term) for term in typing.cast("list[list[object]]", tie["terms"] if "terms" in tie else [])}
        for dependent in typing.cast("list[object]", tie["dependents"] if "dependents" in tie else []):
            entry = _object(dependent)
            effect = dependent_effect(entry)
            if effect >= DEPENDENT_LEAST_EFFECT or not DEPENDENTS_SMALL_LEFT:
                column = _word(entry["column"])
                if column not in placing:
                    placing[column] = []
                placing[column] += [(effect, name, column in told)]
    out: "dict[str, str]" = {}
    for column in placing:
        if len(placing[column]) > 1:
            each_told = all(told for _effect, _name, told in placing[column])
            out[column] = "" if each_told else sorted(placing[column])[len(placing[column]) - 1][1]
    return out


def _one_a_person(values: "list[str]", persons: "list[str]") -> bool:
    """Whether every person (a blank person none) holds one value on all its rows, and some person holds two rows."""
    seen: "dict[str, str]" = {}
    repeated = False
    for row in range(min(len(values), len(persons))):
        who = persons[row]
        if not _bare(who):
            continue
        if who in seen:
            if seen[who] != values[row]:
                return False
            repeated = True
        else:
            seen[who] = values[row]
    return repeated


# -- THE STORED DURATIONS (lane CLOCK-1): a number of the row equal to the gap between two of its dates --------------
#
# WHAT WAS LOST. An anaesthesia record writes its clocks (in room, anaesthesia start, incision, closure, out of room)
# and beside them the minutes it computed from two of them (the case's length, out of room less in room). The zone
# chained each clock to the one before it and the relations zone drew the minutes on the other numbers of the row, so
# the twin's case length equalled its own out of room less in room on 2 % of the rows where the real table's does on
# every row (lane COVER, the case_clocks table at 20,000 rows): code that trusts the stored length and code that
# recomputes it from the clocks disagreed on the twin and agree on the real table.
#
# WHAT THE ZONE KEEPS (`durations_of`, on the ties' rows). A number column is a STORED DURATION of two date columns
# where at least `DURATION_LEAST_SHARE` of the rows holding all three write it as the gap between them in one unit
# (`DURATION_UNITS`: minutes, seconds, hours, days; or calendar days, the dates' days apart whatever their clocks),
# rounded one way (to its own decimals, down or up: `DURATION_MODES`), plus nought or one for a count of days (a stay
# counted with both its ends), and at least `DURATION_LEAST_VALUES` different numbers hold it. Kept: the three names,
# the unit, the rounding, the decimals, the one, the share of rows that hold it, the path of chained dates from the
# earlier date to the one placed, and the link that takes the difference. It is a rule, never data: no row, no value
# of a row.
#
# HOW THE TWIN HOLDS IT (`durations_held`, after the ties). On the share of rows the real table holds it on, the date
# chained after the other is PLACED so that its gap to the other is the twin's own number in the rule's unit and
# rounding: the number is never changed, so its distribution and every relation the relations zone gave it stand. Where
# the placed date is chained to the other through dates between them, the difference goes to the link whose real gaps
# spread most (the operation itself, between incision and closure), and only what would take that link past its real
# range is spread over the path's other links within theirs (`_duration_gaps`); a link another, shorter duration holds
# is never moved. Every date chained after a moved one moves with it, its own gap kept. A row where an ordering the
# real table never breaks would break, or a moved date would leave its column's months or its description's window,
# keeps its dates. Nothing else of the twin moves.
DURATIONS_HELD = True
DURATION_LEAST_SHARE = 0.5
DURATION_LEAST_VALUES = 3
# The rows each candidate is first read on (spread over the ties' rows), the misses that drop it there, and the most
# candidates (number by pair of dates by unit) a table is screened for, so a wide table costs a bounded time.
DURATION_SCREEN = 256
DURATION_SCREEN_MISSES = 6
DURATION_CANDIDATES_MOST = 6_000_000
DURATION_UNITS = (("minute", 60 * TICKS), ("second", TICKS), ("hour", 3600 * TICKS), ("day", DAY_TICKS),
                  ("calendar", 1))
DURATION_MODES = ("round", "floor", "ceil")
_DECIMALS_MOST = 6


def _decimals_of(values: "list[float]") -> int:
    """The fewest decimals, 0 to `_DECIMALS_MOST`, that write every value (each one times ten to them a whole number
    within a millionth): a number of whole minutes 0, of hours to the quarter 2."""
    for places in range(_DECIMALS_MOST + 1):
        scale = float(10 ** places)
        fits = True
        for value in values:
            scaled = value * scale
            if abs(scaled - round(scaled)) > 1e-6 * max(1.0, abs(scaled)):
                fits = False
                break
        if fits:
            return places
    return _DECIMALS_MOST


def _held_as(value: float, gap: float, mode: str, places: int, offset: int) -> bool:
    """Whether a number is a gap (already in the rule's unit) rounded by `mode` to `places` decimals, plus `offset`."""
    step = 1.0 / float(10 ** places)
    wanted = value - offset
    slack = 1e-9 * max(1.0, abs(gap))
    if mode == "round":
        return abs(wanted - gap) <= step / 2.0 + slack
    if mode == "floor":
        return wanted - slack <= gap < wanted + step - slack
    return wanted - step + slack < gap <= wanted + slack


def _wall_day(day: int, tick: int, offset: int) -> int:
    """The day a date is written on: its instant's day moved by the offset from UTC it writes (seconds east)."""
    if tick < 0 or offset == 0:
        return day
    return (day * DAY_TICKS + tick + offset * TICKS) // DAY_TICKS


def _unit_gap(days_s: int, ticks_s: int, days_e: int, ticks_e: int, unit: int, offset_s: int = 0,
              offset_e: int = 0) -> "float | None":
    """The gap from the first date to the second in a unit of `DURATION_UNITS`: calendar days (`unit` 1) as the days
    they are written on apart (each instant's day moved by the offset it writes), any other unit as the instants' ticks
    apart over the unit's ticks (a date with no clock at its midnight). None where either date is absent, or a clocked
    unit meets a date written with no clock."""
    if days_s == _ABSENT or days_e == _ABSENT:
        return None
    if unit == 1:
        return float(_wall_day(days_e, ticks_e, offset_e) - _wall_day(days_s, ticks_s, offset_s))
    if (ticks_s < 0 or ticks_e < 0) and unit < DAY_TICKS:
        return None
    return (_instant(days_e, ticks_e) - _instant(days_s, ticks_s)) / unit


def _spread_places(count: int, most: int) -> "list[int]":
    """At most `most` places spread evenly over `count` (all of them where they are fewer)."""
    if count <= most:
        return list(range(count))
    return [(k * count) // most for k in range(most)]


def _chain_reference(entries: "dict[str, object]", name: str) -> str:
    """The date column a column is chained to in the zone, "" where it stands alone."""
    chain = _object(entries[name])["chain"]
    if not isinstance(chain, dict):
        return ""
    return _word(_object(chain)["reference"])


def _chain_path(entries: "dict[str, object]", start: str, end: str) -> "list[str]":
    """The chained dates from `start` down to `end` (both included) where `end` is chained to `start` at some depth,
    else []."""
    path = [end]
    seen = {end}
    at = end
    while at != start:
        at = _chain_reference(entries, at)
        if not at or at in seen:
            return []
        seen = seen | {at}
        path = [at] + path
    return path


def _link_range(entries: "dict[str, object]", name: str) -> "tuple[int, int, int]":
    """A chained column's gap to its reference as the zone draws it, in ticks: its quantile function's first and last
    points and its middle half's width (the spread a link is chosen by). (0, 0, 0) for a column standing alone."""
    chain = _object(entries[name])["chain"]
    if not isinstance(chain, dict):
        return 0, 0, 0
    found = _object(chain)
    grid = _numbers(found["grid"])
    if not grid:
        return 0, 0, 0
    scale = 1 if found["scale"] == "minute" else DAY_TICKS
    last = len(grid) - 1
    return grid[0] * scale, grid[last] * scale, (grid[(3 * last) // 4] - grid[last // 4]) * scale


def _step_of(gathered: Census, names: "list[str]", rows: "list[int]") -> int:
    """The finest whole step every date of `names` on `rows` stands on: a minute, a second, a tick, or a day where a
    column writes no clock."""
    minute, second = 60 * TICKS, TICKS
    step = minute
    for name in names:
        days, ticks = gathered.days_of[name], gathered.seconds_of[name]
        for row in rows:
            if days[row] == _ABSENT:
                continue
            tick = ticks[row]
            if tick < 0:
                continue
            if step == minute and tick % minute != 0:
                step = second
            if step == second and tick % second != 0:
                return 1
    clocked = False
    for name in names:
        days, ticks = gathered.days_of[name], gathered.seconds_of[name]
        for row in rows:
            if days[row] != _ABSENT and ticks[row] >= 0:
                clocked = True
                break
        if clocked:
            break
    return step if clocked else DAY_TICKS


def durations_of(zone: "dict[str, object]", gathered: Census, rows_used: "list[int]",
                 sources: "list[TieSource]") -> "list[dict[str, object]]":
    """Each number column of the ties' sources stored as the gap between two date columns of the zone (a rule each).

    `zone` is the dates zone `zone_of` built from `gathered`, `rows_used` the rows the sources' cells stand on
    (`tie_rows`), `sources` the modelled columns' cells there (`TieSource`). A number is read on each ordered pair of
    the zone's date columns in each unit of `DURATION_UNITS`, first on at most `DURATION_SCREEN` spread rows (dropped
    after `DURATION_SCREEN_MISSES` misses outnumbering its holds), then on every row; it is a rule where its best
    rounding and one hold it on at least `DURATION_LEAST_SHARE` of the rows holding all three and on at least
    `DURATION_LEAST_VALUES` different numbers. A number keeps its best pair (the largest share, the zone's order on a
    tie). Each rule names the date placed (`end`: the one chained after the other, else the later in the zone's order),
    the other (`start`), the chained path between them and the link that takes the difference (`_duration_links`).
    Returns the rules, shortest path first; [] where the zone holds fewer than two date columns, no source is a
    number, or the candidates pass `DURATION_CANDIDATES_MOST`. Deterministic: a fixed function of its inputs. Raises
    DatesError on a damaged zone.
    """
    if not DURATIONS_HELD:
        return []
    found = _object(zone)
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    dated = [name for name in order if name in gathered.days_of]
    numbers = [source for source in sources if source.kind == "number" and source.name not in gathered.days_of]
    if len(dated) < 2 or not numbers or not rows_used:
        return []
    if len(numbers) * len(dated) * (len(dated) - 1) * len(DURATION_UNITS) > DURATION_CANDIDATES_MOST:
        return []
    places = list(range(len(rows_used)))
    screen = _spread_places(len(rows_used), DURATION_SCREEN)
    screen_values: "dict[str, list[float | None]]" = {}
    for source in numbers:
        screen_values[source.name] = _source_values(source, screen)
    pairs = [(first, second) for first in dated for second in dated if first != second]
    dated_place: "dict[str, int]" = {}
    for at_dated in range(len(dated)):
        dated_place[dated[at_dated]] = at_dated
    best_of: "dict[str, tuple[float, int, dict[str, object]]]" = {}
    # ...each number's values on every row, read once it passes a screen and kept while it may pass another.
    whole_of: "dict[str, list[float | None]]" = {}
    for first, second in pairs:
        days_s, ticks_s = gathered.days_of[first], gathered.seconds_of[first]
        days_e, ticks_e = gathered.days_of[second], gathered.seconds_of[second]
        offsets_s = gathered.offsets_of[first] if first in gathered.offsets_of else None
        offsets_e = gathered.offsets_of[second] if second in gathered.offsets_of else None
        for unit_called, unit in DURATION_UNITS:
            offsets = (0, 1) if unit >= DAY_TICKS or unit == 1 else (0,)
            # ...the pair's gaps in this unit on the screen's rows, read once for every number.
            screen_gaps: "list[float | None]" = []
            for at in range(len(screen)):
                row = rows_used[screen[at]]
                screen_gaps += [_unit_gap(days_s[row], ticks_s[row], days_e[row], ticks_e[row], unit,
                                          offsets_s[row] if offsets_s is not None else 0,
                                          offsets_e[row] if offsets_e is not None else 0)]
            whole_gaps: "list[float | None] | None" = None
            for source in numbers:
                # ...the screen: a number that misses more rows than it holds is dropped, and so is one whole number
                # holding them on fewer than `DURATION_LEAST_VALUES` different whole gaps (a count most rows hold nought
                # or one of, against a gap of hours read in days); a number written with decimals (hours to the
                # quarter) needs as many different numbers.
                values_screen = screen_values[source.name]
                holds = misses = 0
                screened_values: "list[float]" = []
                different: "set[int]" = set()
                different_values: "set[float]" = set()
                fractional = False
                for at in range(len(screen)):
                    value, gap = values_screen[at], screen_gaps[at]
                    if value is None or gap is None:
                        continue
                    slack = 1.0 + 1e-9 * max(1.0, abs(gap))
                    if abs(value - gap) <= slack or (len(offsets) > 1 and abs(value - 1 - gap) <= slack):
                        holds += 1
                        screened_values += [value]
                        fractional = fractional or value != int(value)
                        if len(different) < DURATION_LEAST_VALUES:
                            different = different | {round(gap)}
                        if len(different_values) < DURATION_LEAST_VALUES:
                            different_values = different_values | {value}
                    else:
                        misses += 1
                        if misses >= DURATION_SCREEN_MISSES and misses > holds:
                            break
                varied = len(different) >= DURATION_LEAST_VALUES or (
                    fractional and len(different_values) >= DURATION_LEAST_VALUES)
                if holds == 0 or misses > holds or not varied:
                    continue
                # ...every row: each rounding and one counted.
                if source.name not in whole_of:
                    whole_of[source.name] = _source_values(source, places)
                whole = whole_of[source.name]
                if whole_gaps is None:
                    whole_gaps = []
                    for at in places:
                        row = rows_used[at]
                        whole_gaps += [_unit_gap(days_s[row], ticks_s[row], days_e[row], ticks_e[row], unit,
                                                 offsets_s[row] if offsets_s is not None else 0,
                                                 offsets_e[row] if offsets_e is not None else 0)]
                decimals = _decimals_of(screened_values)
                counts: "dict[tuple[str, int], int]" = {}
                held_values: "dict[tuple[str, int], set[float]]" = {}
                read = 0
                for at in places:
                    value, gap = whole[at], whole_gaps[at]
                    if value is None or gap is None:
                        continue
                    read += 1
                    for mode in DURATION_MODES:
                        for offset in offsets:
                            if _held_as(value, gap, mode, decimals, offset):
                                key = (mode, offset)
                                counts[key] = (counts[key] if key in counts else 0) + 1
                                kept = held_values[key] if key in held_values else set()
                                if len(kept) < DURATION_LEAST_VALUES:
                                    held_values[key] = kept | {value}
                if read < TIE_LEAST_ROWS:
                    continue
                best = best_of[source.name] if source.name in best_of else None
                for mode in DURATION_MODES:
                    for offset in offsets:
                        key = (mode, offset)
                        count = counts[key] if key in counts else 0
                        if (count < DURATION_LEAST_SHARE * read or key not in held_values
                                or len(held_values[key]) < DURATION_LEAST_VALUES):
                            continue
                        share = count / read
                        # ...the largest share; on a tie the pair whose earlier date stands later in the zone's order
                        # (the nearest date the number is counted from: a stay's days from its admission's day, not
                        # from a booking made the same day).
                        if best is None or share > best[0] or (share == best[0] and dated_place[first] > best[1]):
                            best = (share, dated_place[first], {"column": source.name, "first": first, "second": second,
                                                     "unit": unit_called, "mode": mode, "places": decimals,
                                                     "offset": offset, "share": _per_million([count, read - count])[0]})
                if best is not None:
                    best_of[source.name] = best
            whole_gaps = None
        # ...a number's values let go once no later pair can read it (every pair is read for every number: keep only
        # the few that passed a screen).
    whole_of = {}
    # ...and the numbers that are the weeks, months or years between two dates (lane PACE), after every rule of the short
    # units, so a table that holds none keeps the rules it had.
    long_of = _long_rules_of(gathered, rows_used, numbers, dated, screen, screen_values,
                             {name: best_of[name][0] for name in best_of}) if LONG_DURATIONS else {}
    found_rules = [best_of[source.name][2] for source in numbers if source.name in best_of and source.name not in long_of]
    out = _duration_links(entries, order, gathered, rows_used, found_rules)
    if long_of:
        few_words = [source for source in sources if 2 <= len(set(_long_words(
            source, _spread_places(len(rows_used), LONG_TIE_GLANCE)))) <= LONG_TIE_WORDS]
        looked = _spread_places(len(rows_used), LONG_TIE_ROWS)
        for rule in _duration_links(entries, order, gathered, rows_used,
                                    [long_of[source.name] for source in numbers if source.name in long_of]):
            ends = _long_ends(long_of[_word(rule["column"])], gathered, rows_used, sources, few_words)
            # ...a date another column is read off (the year of diagnosis) is left where its row has it: the column the
            # rows are dealt by goes with its date already.
            dealt = {_word(rule["column"]), _word(ends["column"])} if ends is not None else {_word(rule["column"])}
            if [name for name in (_word(rule["start"]), _word(rule["end"])) if _tells(
                    [_month_of(gathered, name, rows_used[at]) for at in looked], looked, sources, dealt)]:
                continue
            out += [{**rule, "ends": ends} if ends is not None else rule]
    return out


def _duration_links(entries: "dict[str, object]", order: "list[str]", gathered: Census, rows_used: "list[int]",
                    found: "list[dict[str, object]]") -> "list[dict[str, object]]":
    """Each found rule with the date it places (`end`), the other (`start`), the sign (+1 where the number reads end
    less start), the chained path from start to end ([start, ..., end]; [end's reference, end] or [end] where end is
    not chained to start), each link's range (`floors`, `ceilings`, from the zone's own quantile points), the link
    that takes the difference (`absorber`: the free link of the widest middle half; -1 where every link is held by a
    shorter rule), the free links, and the step the dates stand on. Rules sorted by their path's length, the zone's
    order of their end on a tie, so a shorter rule's links are held before a longer rule is placed."""
    place_of: "dict[str, int]" = {}
    for at_order in range(len(order)):
        place_of[order[at_order]] = at_order
    staged: "list[tuple[int, int, dict[str, object]]]" = []
    for rule in found:
        first, second = _word(rule["first"]), _word(rule["second"])
        path = _chain_path(entries, first, second)
        start, end, sign = first, second, 1
        if not path:
            back = _chain_path(entries, second, first)
            if back:
                path, start, end, sign = back, second, first, -1
        if not path:
            if place_of[first] > place_of[second]:
                start, end, sign = second, first, -1
            reference = _chain_reference(entries, end)
            path = [reference, end] if reference else [end]
        staged += [(len(path), place_of[end], {"column": rule["column"], "start": start, "end": end, "sign": sign,
                                                  "unit": rule["unit"], "mode": rule["mode"], "places": rule["places"],
                                                  "offset": rule["offset"], "share": rule["share"], "path": path})]
        if "basis" in rule:
            staged[len(staged) - 1][2]["basis"] = rule["basis"]
    out: "list[dict[str, object]]" = []
    held: "set[tuple[str, str]]" = set()
    for _length, _place, at_staged in sorted([(staged[k][0], staged[k][1], k) for k in range(len(staged))]):
        rule = staged[at_staged][2]
        path = typing.cast("list[str]", rule["path"])
        links = [(path[at], path[at + 1]) for at in range(len(path) - 1)]
        floors: "list[int]" = []
        ceilings: "list[int]" = []
        spreads: "list[int]" = []
        for _earlier, later in links:
            low, high, spread = _link_range(entries, later)
            floors += [low]
            ceilings += [high]
            spreads += [spread]
        free = [at for at in range(len(links)) if links[at] not in held]
        absorber = -1
        for at in free:
            if absorber < 0 or spreads[at] > spreads[absorber]:
                absorber = at
        held = held | set(links)
        rule["floors"] = floors
        rule["ceilings"] = ceilings
        rule["free"] = free
        rule["absorber"] = absorber
        rule["step"] = _step_of(gathered, [name for name in path if name in gathered.days_of]
                                + ([_word(rule["start"])] if _word(rule["start"]) not in path else []), rows_used)
        out += [rule]
    return out


def _unit_ticks(name: str) -> int:
    """The ticks of a unit of `DURATION_UNITS` by its name (1 for calendar days, read as days apart), or of a long unit
    (`LONG_UNITS`; 1 for one the calendar counts, read by the day as well)."""
    for unit_called, unit in DURATION_UNITS:
        if unit_called == name:
            return unit
    for _family, unit_called, unit in LONG_UNITS:
        if unit_called == name:
            return max(1, unit)
    raise DatesError("The dates zone is damaged: a stored duration names a unit the zone does not know.")


def _duration_target(value: float, rule: "dict[str, object]", start: "tuple[int, int]", end: "tuple[int, int]",
                     least: float = -float("inf"), most: float = float("inf"), offset_start: int = 0,
                     offset_end: int = 0) -> "int | None":
    """The ticks the placed date must stand after the other on a row for the rule to hold the twin's number `value`.

    The gaps the rule's unit and rounding read back as the number form one
    stretch (for calendar days, the placed date anywhere on the day the
    number names, read on the days the two dates are written on with their
    offsets from UTC, `offset_start` and `offset_end` in seconds); the gap
    chosen is the one nearest the number itself (for calendar days, the
    placed date's own time of day kept) inside that
    stretch and, where the two meet, inside [`least`, `most`] (the path's
    links' ranges summed), on the rule's step. None where no gap on a step
    is inside the stretch (a number between two steps)."""
    unit = _unit_ticks(_word(rule["unit"]))
    mode = _word(rule["mode"])
    places = int(typing.cast(int, rule["places"]))
    offset = int(typing.cast(int, rule["offset"]))
    sign = int(typing.cast(int, rule["sign"]))
    step = max(1, int(typing.cast(int, rule["step"])))
    wanted = value - offset
    origin = _instant(start[0], start[1])
    shift = offset_end * TICKS if end[1] >= 0 else 0
    if unit == 1:
        days = round(wanted)
        if abs(wanted - days) > 1e-9:
            return None
        placed_day = _wall_day(start[0], start[1], offset_start) + sign * days
        low = float(placed_day * DAY_TICKS - shift - origin)
        high = float((placed_day + 1) * DAY_TICKS - step - shift - origin)
        wall_tick = (_instant(end[0], end[1]) + shift) % DAY_TICKS if end[1] >= 0 else 0
        preferred = float(placed_day * DAY_TICKS + wall_tick - shift - origin)
    else:
        width = 1.0 / float(10 ** places)
        if mode == "round":
            near, far = wanted - width / 2.0, wanted + width / 2.0
        elif mode == "floor":
            near, far = wanted, wanted + width
        else:
            near, far = wanted - width, wanted
        low, high = (near * unit, far * unit) if sign > 0 else (-far * unit, -near * unit)
        preferred = sign * wanted * unit
    # ...inside the path's reach where the stretch meets it; else the stretch alone (the links' ranges are a quarter cell
    # inside the real gaps' own, and the orderings decide the row).
    if max(low, least) <= min(high, most):
        low, high = max(low, least), min(high, most)
    chosen = min(max(preferred, low), high)
    middle = round(chosen / step)
    for k in (middle, middle + 1, middle - 1):
        ticks = k * step
        if not low - 1e-6 * step <= ticks <= high + 1e-6 * step:
            continue
        if unit == 1:
            if (origin + ticks + shift) // DAY_TICKS == _wall_day(start[0], start[1], offset_start) + sign * round(wanted):
                return ticks
        elif _held_as(value, sign * ticks / unit, mode, places, offset):
            return ticks
    return None


def _duration_gaps(gaps: "list[int]", needed: int, rule: "dict[str, object]") -> "list[int] | None":
    """The path's links after the difference `needed` (ticks) is placed: all of it on the rule's absorbing link where
    that keeps the link inside its range (`floors`, `ceilings`, each read on the rule's step), else that link at the
    end of its range and the rest spread over the rule's other free links by the room each has left, in whole steps;
    where they have too little room, all of it on the absorbing link (the orderings then decide the row). None where
    the rule has no free link."""
    absorber = int(typing.cast(int, rule["absorber"]))
    if absorber < 0 or absorber >= len(gaps):
        return None
    step = max(1, int(typing.cast(int, rule["step"])))
    floors = [-((-low) // step) * step for low in _numbers(rule["floors"])]
    ceilings = [(high // step) * step for high in _numbers(rule["ceilings"])]
    free = _numbers(rule["free"])
    out = list(gaps)
    wanted = gaps[absorber] + needed
    if floors[absorber] <= wanted <= ceilings[absorber]:
        out[absorber] = wanted
        return out
    kept = min(max(wanted, floors[absorber]), ceilings[absorber])
    rest = wanted - kept
    others = [at for at in free if at != absorber and 0 <= at < len(gaps)]
    rooms: "list[int]" = []
    for at in others:
        room = ceilings[at] - gaps[at] if rest > 0 else gaps[at] - floors[at]
        rooms += [max(0, room) // step]
    total = sum(rooms)
    steps = abs(rest) // step
    if total < steps or abs(rest) % step != 0:
        out[absorber] = wanted
        return out
    out[absorber] = kept
    given = [(steps * rooms[k]) // total if total > 0 else 0 for k in range(len(others))]
    left = steps - sum(given)
    remainders = sorted([(-((steps * rooms[k]) % total if total > 0 else 0), k) for k in range(len(others))])
    for _remainder, k in remainders:
        if left <= 0:
            break
        if given[k] < rooms[k]:
            given[k] += 1
            left -= 1
    direction = 1 if rest > 0 else -1
    for k in range(len(others)):
        out[others[k]] = gaps[others[k]] + direction * given[k] * step
    return out


# A DATE THAT BLOCKS A STORED DURATION YIELDS (lane FIXI1; lane FIXF1's carried item 4). The rule above kept a row's
# dates where the placed date would break an order: on the perioperative record's surgeries the twin's surgery day fell
# past its admission plus the twin's own stay on 7.8 per cent of rows (the stay drawn by the relations zone, the
# surgery's gap by the dates zone, each on its own), so the discharge could not be placed without putting the surgery
# after it, and the stay agreed with its dates on 85.2 per cent of rows (real 100). Where an order breaks between a
# placed date and a date the rule does not move, that date's chain -- the column chained below the rule's own dates
# that heads it, with every date chained to it -- now moves instead, by a gap of its own chain drawn from the real gaps
# inside the room the orders, its column's months and the description's window leave it (the real conditional: a
# surgery somewhere inside the stay the twin's number gives, as the real gaps of surgery after admission fall), and
# where no gap fits the row keeps its dates as before. And a count of calendar days places its date's time of day on
# the right side of every date an order no real row breaks puts on that day (a same-day stay's discharge was kept off
# its dates where its own time of day fell before the admission's). Off, as release 40l.
DURATIONS_YIELD = True


def _broken_order(a: "tuple[int, int]", b: "tuple[int, int]", by_day: bool) -> bool:
    """Whether the date `a` stands after `b` where an order puts it at or before (by the day, or at the instant where
    both write a clock)."""
    if by_day or a[1] < 0 or b[1] < 0:
        return a[0] > b[0]
    return _instant(a[0], a[1]) > _instant(b[0], b[1])


def _most_shift(a: "tuple[int, int]", b: "tuple[int, int]", by_day: bool, minute: bool) -> int:
    """The largest shift of the date `a` (whole days, or ticks where `minute`) that keeps it at or before `b`."""
    if minute:
        if by_day or a[1] < 0 or b[1] < 0:
            return (b[0] + 1) * DAY_TICKS - 1 - _instant(a[0], max(a[1], 0))
        return _instant(b[0], b[1]) - _instant(a[0], a[1])
    if by_day or a[1] < 0 or b[1] < 0:
        return b[0] - a[0]
    return (_instant(b[0], b[1]) - _instant(a[0], a[1])) // DAY_TICKS


def _least_shift(a: "tuple[int, int]", b: "tuple[int, int]", by_day: bool, minute: bool) -> int:
    """The smallest shift of the date `b` (whole days, or ticks where `minute`) that keeps `a` at or before it."""
    if minute:
        if by_day or a[1] < 0 or b[1] < 0:
            return a[0] * DAY_TICKS - _instant(b[0], max(b[1], 0))
        return _instant(a[0], a[1]) - _instant(b[0], b[1])
    if by_day or a[1] < 0 or b[1] < 0:
        return a[0] - b[0]
    return -((_instant(b[0], b[1]) - _instant(a[0], a[1])) // DAY_TICKS)


@dataclasses.dataclass
class _Yield:
    """What a stored duration's yielding reads on every row (`DURATIONS_YIELD`): the zone's entries and chains, its
    orders, the dates as they stand and as read, each column's months, the rule's own dates (`fixed`), the columns
    another zone writes (`exclude`), the rule's dates whose time of day it leaves free (`flexible`: a count of calendar
    days' start, then its placed date) and its moving dates (`moving`)."""

    entries: "dict[str, object]"
    children: "dict[str, list[str]]"
    pairs: "list[tuple[str, str, bool]]"
    current: "dict[str, tuple[list[int], list[int]]]"
    original: "dict[str, tuple[list[int], list[int]]]"
    rooms: "dict[str, tuple[int, int]]"
    fixed: "set[str]"
    exclude: "typing.Collection[str]"
    flexible: "tuple[str, ...]"
    moving: "list[str]"


def _blocking_heads(y: _Yield, row: int) -> "list[str] | None":
    """The heads of the chains that block the row's orders: each date an order breaks against a date of `y.fixed`,
    followed up its chain to the column whose reference is one of them; None where a break has no such head (both
    dates fixed or neither, a chain head standing alone, a reference not read)."""
    heads: "list[str]" = []
    for first, second, by_day in y.pairs:
        if first not in y.current or second not in y.current:
            continue
        a = (y.current[first][0][row], y.current[first][1][row])
        b = (y.current[second][0][row], y.current[second][1][row])
        if a[0] == _ABSENT or b[0] == _ABSENT or not _broken_order(a, b, by_day):
            continue
        if (first in y.fixed) == (second in y.fixed):
            return None
        head = second if first in y.fixed else first
        while True:
            reference = _chain_reference(y.entries, head)
            if not reference or reference not in y.current:
                return None
            if reference in y.fixed:
                break
            head = reference
        if head not in heads:
            heads += [head]
    return heads


def _group_room(y: _Yield, head: str, row: int) -> "tuple[list[str], bool, int, int, int] | None":
    """A head's group (it and every date chained to it), whether its chain is minute-scale, its gap to its reference
    on the row (whole days, or ticks), and the least and most shifts of the group that keep every order of `y.pairs`
    with a date outside it and every member inside its months (an order with a date of `y.flexible` read by the day);
    None where a member is missing, excluded or fixed, or the head or its reference holds no date."""
    group = [head] + _descendants(head, y.children)
    if [name for name in group if name not in y.current or name in y.exclude or name in y.fixed]:
        return None
    chain = _object(_object(y.entries[head])["chain"])
    minute = chain["scale"] == "minute"
    members = set(group)
    low, high = -_FAR, _FAR
    for first, second, by_day in y.pairs:
        if (first in members) == (second in members) or first not in y.current or second not in y.current:
            continue
        a = (y.current[first][0][row], y.current[first][1][row])
        b = (y.current[second][0][row], y.current[second][1][row])
        if a[0] == _ABSENT or b[0] == _ABSENT:
            continue
        loose = by_day or first in y.flexible or second in y.flexible
        if first in members:
            high = min(high, _most_shift(a, b, loose, minute))
        else:
            low = max(low, _least_shift(a, b, loose, minute))
    for name in group:
        day, tick = y.current[name][0][row], y.current[name][1][row]
        if day == _ABSENT or name not in y.rooms:
            continue
        first_day, last_day = y.rooms[name]
        if minute:
            instant = _instant(day, max(tick, 0))
            low = max(low, first_day * DAY_TICKS - instant)
            high = min(high, (last_day + 1) * DAY_TICKS - 1 - instant)
        else:
            low = max(low, first_day - day)
            high = min(high, last_day - day)
    reference = _chain_reference(y.entries, head)
    head_day, head_tick = y.current[head][0][row], y.current[head][1][row]
    reference_day, reference_tick = y.current[reference][0][row], y.current[reference][1][row]
    if head_day == _ABSENT or reference_day == _ABSENT:
        return None
    if minute:
        gap = _instant(head_day, max(head_tick, 0)) - _instant(reference_day, max(reference_tick, 0))
    else:
        gap = head_day - reference_day
    return group, minute, gap, low, high


def _writable(y: _Yield, name: str) -> "tuple[list[int], list[int]]":
    """A column's lists as they stand, copied first where they are still the ones read (`y.original`)."""
    days, ticks = y.current[name]
    if days is y.original[name][0]:
        days = list(days)
        ticks = list(ticks)
        y.current[name] = (days, ticks)
    return days, ticks


def _group_shifted(y: _Yield, group: "list[str]", minute: bool, row: int, shift: int,
                   undo: "list[tuple[str, int, int]]") -> None:
    """Every date of a group moved on the row by `shift` (whole days, or ticks where `minute`), each one's former day
    and time put on `undo`. In place."""
    for name in group:
        days, ticks = _writable(y, name)
        if days[row] == _ABSENT:
            continue
        undo += [(name, days[row], ticks[row])]
        if minute and ticks[row] >= 0:
            instant = _instant(days[row], ticks[row]) + shift
            days[row], ticks[row] = instant // DAY_TICKS, instant % DAY_TICKS
        elif minute:
            days[row] = (_instant(days[row], 0) + shift) // DAY_TICKS
        else:
            days[row] = days[row] + shift


def _row_held(y: _Yield, row: int, undo: "list[tuple[str, int, int]]") -> bool:
    """The free times of day of `y.flexible` set again, in turn, among the dates now on their day (`_clock_in_reach`;
    the placed date's own chained dates aside), then whether every order of `y.pairs` holds on the row."""
    for place in range(len(y.flexible)):
        name = y.flexible[place]
        if name not in y.current or y.current[name][1][row] < 0:
            continue
        days, ticks = _writable(y, name)
        undo += [(name, days[row], ticks[row])]
        aside = y.moving if place == len(y.flexible) - 1 else []
        ticks[row] = _clock_in_reach(y.current, y.pairs, name, aside, row, days[row], ticks[row])
    for first, second, by_day in y.pairs:
        if first not in y.current or second not in y.current:
            continue
        a = (y.current[first][0][row], y.current[first][1][row])
        b = (y.current[second][0][row], y.current[second][1][row])
        if a[0] != _ABSENT and b[0] != _ABSENT and _broken_order(a, b, by_day):
            return False
    return True


def _undone(y: _Yield, undo: "list[tuple[str, int, int]]", row: int) -> None:
    """Every move on `undo` taken back, the last first."""
    for name, day, tick in reversed(undo):
        y.current[name][0][row], y.current[name][1][row] = day, tick


def _yielded(y: _Yield, row: int, state: "list[int]") -> bool:
    """Whether the row's broken orders were mended by moving each blocking date's chain (`DURATIONS_YIELD`): each
    head (`_blocking_heads`) and every date chained to it move together by the shift its chain's gap drawn inside the
    room left takes (`_group_room`; `_link_drawn` on the chain's grid, the shift nearest nought where no point of the
    grid fits), then the rule's free times of day are set again (`_row_held`). True where every order of the row then
    holds; otherwise every move is undone and False. In place, on the row alone."""
    heads = _blocking_heads(y, row)
    if not heads:
        return False
    undo: "list[tuple[str, int, int]]" = []
    for head in heads:
        room = _group_room(y, head, row)
        if room is None or room[3] > room[4]:
            _undone(y, undo, row)
            return False
        group, minute, gap, low, high = room
        chain = _object(_object(y.entries[head])["chain"])
        drawn = _link_drawn(_numbers(chain["grid"]), gap + low, gap + high, _uniform(state))
        shift = drawn - gap if drawn is not None else min(max(0, low), high)
        if shift != 0:
            _group_shifted(y, group, minute, row, shift, undo)
    if _row_held(y, row, undo):
        return True
    _undone(y, undo, row)
    return False


# A BLOCKING CHAIN TRADES ITS GAP WITH A ROW THAT CAN TAKE IT (lane FIXI1). Drawn afresh inside the room a stay leaves,
# the yielding chain's gaps fell where the real gaps are densest: measured on lane FIXF1's whole perioperative twin,
# the surgeries on their admission's day rose from 69.8 to 76.6 per cent (real 63.0) and the mean days from admission
# to surgery fell from 0.86 to 0.33. A blocked row now first takes the gap of another row whose own dates take its
# gap in return -- the gap drawn as above, else the nearest one there is -- so the two rows trade their chains' gaps
# and the column's gaps stand one for one (a wait of many days before surgery goes to a stay that holds it, as on the real rows); only a
# row no other row can trade with takes a gap drawn afresh. At most `TRADE_TRIES` rows are read for one blocked row.
DURATIONS_TRADED = True
TRADE_TRIES = 64
# ...AND AT MOST `TRADE_READS` ENTRIES READ FOR ONE BLOCKED ROW (the outside review of release 40m, item 9): each gap of
# the index it reads and each donor of a gap it passes over counts, so a blocked row's search is bounded whatever the
# table's length. The index's gaps are held in order once (`_Donors.keys`) and read outward from the gap wanted by a
# binary search; each gap's donors already traded are passed once for every later row (`_Donors.start`). Every blocked
# row read every gap of the index and sorted them before its first try, and passed over every traded donor again: with
# 10,000 blocked rows and 10,000 gaps, ten trades read 100,000 gaps (quadratic in the rows).
TRADE_READS = 1024
# Every row not blocked is a donor, whatever the table's length (the owner, 2026-12-15: memory may grow with the table,
# time stays linear; no statistic is cut to save memory): the index holds one entry a donor row, read once a blocking
# head; a sample of the rows, as the lane first wrote it, left a blocked row of a table of millions fewer rows to trade
# with, so more of them would take a gap drawn afresh.


@dataclasses.dataclass
class _Donors:
    """The rows a blocked row may trade one head's gap with (`_donors_of`): by the head's gap, each donor as (the most
    shift its room takes, the least, the row), the most first (`by_gap`); the gaps in order (`keys`); and for each gap
    the place of its first donor not yet traded (`start`), passed forward as donors are used."""

    by_gap: "dict[int, list[tuple[int, int, int]]]"
    keys: "list[int]"
    start: "dict[int, int]"


def _traded(y: _Yield, row: int, state: "list[int]", donors: "dict[str, _Donors]", used: "set[int]") -> bool:
    """Whether the blocked row's one blocking chain traded its gap with another row's (`DURATIONS_TRADED`): `donors`
    holds, by head column, the rows the rule left placed or never moved, by the gap their head stands at (whole days
    or ticks), each with the most and least shifts its own room takes (`_donors_of`, the most first); the donor must
    take the blocked row's gap and every order of both rows hold after the trade. The gap wanted is drawn as
    `_yielded` draws it; donors of that gap are read first, then of the gaps nearest it inside the blocked row's room
    (the nearer first, the smaller of two as near), at most `TRADE_TRIES` donors tried and `TRADE_READS` gaps and donors
    read in all. A donor that traded is used (`used`). True where a trade held; otherwise every move is undone and
    False."""
    heads = _blocking_heads(y, row)
    if not heads or len(heads) != 1:
        return False
    head = heads[0]
    if head not in donors:
        return False
    room = _group_room(y, head, row)
    if room is None or room[3] > room[4]:
        return False
    group, minute, gap, low, high = room
    chain = _object(_object(y.entries[head])["chain"])
    drawn = _link_drawn(_numbers(chain["grid"]), gap + low, gap + high, _uniform(state))
    wanted = drawn if drawn is not None else gap + min(max(0, low), high)
    index = donors[head]
    keys = index.keys
    least_value, most_value = gap + low, gap + high
    right = _below(keys, wanted - 1)
    left = right - 1
    tries = 0
    reads = 0
    while reads < TRADE_READS:
        on_left = left >= 0 and keys[left] >= least_value
        on_right = right < len(keys) and keys[right] <= most_value
        if not on_left and not on_right:
            return False
        if on_left and (not on_right or wanted - keys[left] <= keys[right] - wanted):
            value = keys[left]
            left = left - 1
        else:
            value = keys[right]
            right = right + 1
        reads = reads + 1
        bucket = index.by_gap[value]
        first = index.start[value] if value in index.start else 0
        while first < len(bucket) and bucket[first][2] in used:
            first = first + 1
        index.start[value] = first
        shift = gap - value
        for place in range(first, len(bucket)):
            most, least, donor = bucket[place]
            if most < shift:
                break
            reads = reads + 1
            if reads > TRADE_READS:
                return False
            if donor in used or donor == row or least > shift:
                continue
            if tries >= TRADE_TRIES:
                return False
            tries += 1
            donor_room = _group_room(y, head, donor)
            if donor_room is None or donor_room[2] != value or not donor_room[3] <= shift <= donor_room[4]:
                continue
            undo_donor: "list[tuple[str, int, int]]" = []
            _group_shifted(y, donor_room[0], minute, donor, shift, undo_donor)
            if not _row_held(y, donor, undo_donor):
                _undone(y, undo_donor, donor)
                continue
            undo: "list[tuple[str, int, int]]" = []
            _group_shifted(y, group, minute, row, value - gap, undo)
            if not _row_held(y, row, undo):
                _undone(y, undo, row)
                _undone(y, undo_donor, donor)
                continue
            used |= {donor}
            return True
    return False


def _donors_of(y: _Yield, head: str, rows: int, blocked: "set[int]") -> _Donors:
    """The rows a blocked row may trade a head's gap with (`_traded`): every row not blocked whose head group has a
    room (`_group_room`), by the head's gap (whole days, or ticks on a minute-scale chain), each as (the most shift its
    room takes, the least, the row), the most first, and the gaps in order. Memory: one entry a donor row; time: one
    room a row and the sorts."""
    by_gap: "dict[int, list[tuple[int, int, int]]]" = {}
    if head not in y.current:
        return _Donors(by_gap, [], {})
    head_days = y.current[head][0]
    held = [row for row in range(rows) if row not in blocked and head_days[row] != _ABSENT]
    for row in held:
        room = _group_room(y, head, row)
        if room is None or room[3] > room[4]:
            continue
        entry = (room[4], room[3], row)
        if room[2] in by_gap:
            by_gap[room[2]] += [entry]
        else:
            by_gap[room[2]] = [entry]
    for gap in by_gap:
        by_gap[gap] = sorted(by_gap[gap], reverse=True)
    return _Donors(by_gap, sorted(by_gap), {})


def _moves_applied(y: _Yield, shift_of: "dict[str, int]", row: int) -> "tuple[dict[str, tuple[int, int]], bool, bool]":
    """A stored duration's moves on the row (each moving date by its shift), with each moved date's former day and time,
    whether the row broke (a dateless column shifted by part of a day, a date out of its months) and whether it broke
    by an order of the moved dates instead. In place."""
    kept: "dict[str, tuple[int, int]]" = {}
    for name in y.moving:
        shift = shift_of[name] if name in shift_of else 0
        day, tick = y.current[name][0][row], y.current[name][1][row]
        if shift == 0 or day == _ABSENT:
            continue
        if tick < 0 and shift % DAY_TICKS != 0:
            return kept, True, False
        kept[name] = (day, tick)
        if tick < 0:
            y.current[name][0][row] = day + shift // DAY_TICKS
        else:
            instant = _instant(day, tick) + shift
            y.current[name][0][row] = instant // DAY_TICKS
            y.current[name][1][row] = instant - (instant // DAY_TICKS) * DAY_TICKS
        if not y.rooms[name][0] <= y.current[name][0][row] <= y.rooms[name][1]:
            return kept, True, False
    for first, second, by_day in y.pairs:
        if (first not in y.moving and second not in y.moving) or first not in y.current or second not in y.current:
            continue
        a = (y.current[first][0][row], y.current[first][1][row])
        b = (y.current[second][0][row], y.current[second][1][row])
        if a[0] == _ABSENT or b[0] == _ABSENT:
            continue
        if _broken_order(a, b, by_day):
            return kept, True, True
    return kept, False, False


def _clock_in_reach(current: "dict[str, tuple[list[int], list[int]]]", pairs: "list[tuple[str, str, bool]]",
                    end: str, moving: "list[str]", row: int, day: int, tick: int) -> int:
    """A placed date's time of day (`tick`, on `day`) moved to the nearest one on the right side of every date an order
    no real row breaks puts before or after it on that day (`DURATIONS_YIELD`; a count of calendar days fixes the day
    alone), or `tick` itself where none does or no time of that day is on the right side of them all."""
    low, high = 0, DAY_TICKS - 1
    for first, second, by_day in pairs:
        if by_day or (first != end and second != end):
            continue
        other = second if first == end else first
        if other in moving or other not in current:
            continue
        other_day, other_tick = current[other][0][row], current[other][1][row]
        if other_day != day or other_tick < 0:
            continue
        if first == end:
            high = min(high, other_tick)
        else:
            low = max(low, other_tick)
    if low > high:
        return tick
    return min(max(tick, low), high)


def duration_columns(zone: "dict[str, object]") -> "list[str]":
    """Every column `durations_held` reads, once each: each stored duration's number, its two dates and the dates of its
    path, every date chained after one of them, and every date an ordering of the real table ties to one of those, and
    where `DURATIONS_YIELD` again every date chained after one of those and every date an ordering ties to them, so a
    blocking date's chain is read whole (a twin's other columns are never read). [] for a zone holding no stored
    duration."""
    found = _object(zone)
    if "durations" not in found or not DURATIONS_HELD:
        return []
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    out: "list[str]" = []
    dated: "set[str]" = set()
    for rule in typing.cast("list[object]", found["durations"]):
        entry = _object(rule)
        number = _word(entry["column"])
        if number not in out:
            out += [number]
        dated = dated | {_word(entry["start"]), _word(entry["end"])} | set(_word(name) for name in
                                                                            typing.cast("list[object]", entry["path"]))
    for _round in range(2 if DURATIONS_YIELD else 1):
        grew = True
        while grew:
            grew = False
            for name in order:
                if name not in dated and _chain_reference(entries, name) in dated:
                    dated = dated | {name}
                    grew = True
        for key in ("orders", "orders_near") if ORDERS_NEARLY else ("orders",):
            for pair in typing.cast("list[list[object]]", found[key]) if key in found else []:
                if isinstance(pair, list) and len(pair) == 2:
                    first, second = _word(pair[0]), _word(pair[1])
                    if first in dated or second in dated:
                        dated = dated | {first, second}
    return out + [name for name in order if name in dated]


def duration_words(zone: "dict[str, object]") -> "list[str]":
    """The columns by whose words a long duration's second date is dealt over the months (`_long_ends`), once each: read by
    `durations_held` beside `duration_columns`, never written. Raises DatesError on a damaged zone."""
    found = _object(zone)
    rules = [_object(rule) for rule in typing.cast("list[object]", found["durations"])] if "durations" in found else []
    out: "list[str]" = []
    for rule in rules:
        name = _word(_object(rule["ends"])["column"]) if "ends" in rule else ""
        if name and name not in out:
            out += [name]
    return out


def durations_held(zone: "dict[str, object]", cells: "dict[str, list[str]]", rows: int, seed: int,
                   windows: "dict[str, tuple[int, int]] | None" = None,
                   holes: "dict[str, tuple[str, ...]] | None" = None,
                   exclude: "typing.Collection[str]" = (), alone: bool = False) -> "dict[str, list[str]]":
    """The twin's date columns a stored duration places, written again so each duration equals the gap it was computed
    from on the share of rows the real table holds it on (lane CLOCK-1); only the columns that move.

    `cells` holds the twin's cells of every column `duration_columns` names; a rule whose number or dates are missing
    from it is left as it stands. Rules are placed in the zone's order (the shortest path first). On each row the rule
    draws (one draw a row of a stream of the seed and the number's name, kept where it falls under the rule's share) and
    whose number and dates are present, the placed date is moved so its gap to the other is the number in the rule's
    unit and rounding (`_duration_target`), the difference taken by the rule's absorbing link and spread as
    `_duration_gaps` says; every date chained after a moved one moves with it; a count of calendar days places its
    date's time of day on the right side of every date an order no real row breaks puts on that day. Where an ordering
    of the zone's `orders` would break against a date the rule does not move, that date's chain yields where it can
    (`DURATIONS_YIELD`, `_yielded`: a gap of its own chain drawn inside the room left, one draw of a second stream of
    the seed and the number's name); a row where an ordering would still break, or whose moved date would leave its
    column's months or its description's window (`windows`, as `tied_again` reads them), keeps its dates for that
    rule. `holes`, as `tied_again` reads it. `exclude` names the
    columns another zone writes by its own rule (a keyed table's clocks, a trajectory's fixed fields): a rule that would
    move one of them is left as it stands. A rule of weeks, months or years (`is_long`) is held by `_long_held`; `alone`
    says that every row of the table stands alone, so the dates of a row may be dealt anew. The number is never written,
    but for the cells of a long rule's number no whole day gives, which come back as the nearest it does. A moved date is
    spelled by `_spelled_column` with the column's own cells as given. Same zone, cells and seed, same cells. Raises
    DatesError on a damaged zone.
    """
    found = _object(zone)
    _versioned(found)
    if not DURATIONS_HELD or "durations" not in found:
        return {}
    exclude = frozenset(exclude) | _handed(found)
    rules = [_object(rule) for rule in typing.cast("list[object]", found["durations"])]
    long_rules = [rule for rule in rules if is_long(rule)]
    rules = [rule for rule in rules if not is_long(rule)]
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    seen = _holes_unread(cells, holes) or cells
    original: "dict[str, tuple[list[int], list[int]]]" = {}
    # ...and each date's offset from UTC as written (seconds), for a column that writes one: a count of calendar days
    # is read and placed on the days as written.
    offsets_of: "dict[str, list[int]]" = {}
    for name in order:
        if name not in cells or len(cells[name]) != rows:
            continue
        reading_entry = _object(_object(entries[name])["reading"])
        reading = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
        days = [_ABSENT] * rows
        ticks = [-1] * rows
        offsets = [0] * rows
        for row in range(rows):
            wall = _wall_of(seen[name][row], reading) if _bare(seen[name][row]) else None
            if wall is None:
                continue
            day, tick, offset = wall
            offsets[row] = offset
            if tick < 0 or offset == 0:
                days[row], ticks[row] = day, tick
            else:
                instant = day * DAY_TICKS + tick - offset * TICKS
                days[row], ticks[row] = instant // DAY_TICKS, instant % DAY_TICKS
        # ...each value held once (a pointer a row: a table of millions of rows holds a few thousand days and clocks).
        original[name] = (_shared_numbers(days), _shared_numbers(ticks))
        if [offset for offset in offsets if offset != 0]:
            offsets_of[name] = _shared_numbers(offsets)
    # ...and a copy to move only of a date some rule may move (a date chained after one of a rule's path).
    movable: "set[str]" = set()
    for rule in rules:
        movable = movable | set(_word(name) for name in typing.cast("list[object]", rule["path"])[1:])
        movable = movable | {_word(rule["end"])}
    grew = True
    while grew:
        grew = False
        for name in order:
            if name not in movable and _chain_reference(entries, name) in movable:
                movable = movable | {name}
                grew = True
    current: "dict[str, tuple[list[int], list[int]]]" = {}
    for name in original:
        current[name] = (list(original[name][0]), list(original[name][1])) if name in movable else original[name]
    rooms = _rooms(entries, list(original), windows)
    pairs = _orders_read(found)
    _heads, children = _chains_of(entries, order)
    for rule in rules:
        number = _word(rule["column"])
        start, end = _word(rule["start"]), _word(rule["end"])
        path = [_word(name) for name in typing.cast("list[object]", rule["path"])]
        if number not in cells or len(cells[number]) != rows or start not in current or end not in current:
            continue
        if [name for name in path if name not in current]:
            continue
        chained = len(path) >= 2 and path[0] == start
        movers = path[1:] if chained else path[len(path) - 1:]
        # ...every date chained after a mover, with the mover whose move it takes (its nearest mover above it).
        follows: "list[tuple[str, str]]" = []
        for name in order:
            if name not in current or name in path or name == start:
                continue
            above = _chain_reference(entries, name)
            while above and above not in movers and above != start and above not in path:
                above = _chain_reference(entries, above)
            if above in movers:
                follows += [(name, above)]
        moving = movers + [name for name, _mover in follows]
        if [name for name in moving if name in exclude]:
            continue
        unit = _unit_ticks(_word(rule["unit"]))
        share = int(typing.cast(int, rule["share"]))
        # ...the gaps the path can take: its links' ranges summed (on the rule's step), unbounded off a chained path.
        step_of_rule = max(1, int(typing.cast(int, rule["step"])))
        least, most = -float("inf"), float("inf")
        if chained:
            least = float(sum(-((-low) // step_of_rule) * step_of_rule for low in _numbers(rule["floors"])))
            most = float(sum((high // step_of_rule) * step_of_rule for high in _numbers(rule["ceilings"])))
        state = _stream(seed, number, "duration")
        yield_state = _stream(seed, number, "yield")
        own = cells[number]
        y = _Yield(entries, children, pairs, current, original, rooms, set(moving) | set(path) | {start}, exclude,
                   tuple(name for name in (start, end) if unit == 1 and name not in offsets_of), moving)
        blocked: "list[tuple[int, dict[str, int]]]" = []
        for row in range(rows):
            drawn = _uniform(state)
            if share < PER and drawn * PER >= share:
                continue
            value = _plain_value(own[row])
            if value is None:
                continue
            start_at = (current[start][0][row], current[start][1][row])
            end_at = (current[end][0][row], current[end][1][row])
            if start_at[0] == _ABSENT or end_at[0] == _ABSENT:
                continue
            if unit != 1 and unit < DAY_TICKS and (start_at[1] < 0 or end_at[1] < 0):
                continue
            target = _duration_target(value, rule, start_at, end_at, least, most,
                                      offsets_of[start][row] if start in offsets_of else 0,
                                      offsets_of[end][row] if end in offsets_of else 0)
            if target is None:
                continue
            shift_of: "dict[str, int]" = {}
            if chained:
                instants: "list[int]" = []
                for name in path:
                    day, tick = current[name][0][row], current[name][1][row]
                    if day == _ABSENT:
                        break
                    instants += [_instant(day, tick)]
                if len(instants) != len(path):
                    continue
                needed = target - (instants[len(path) - 1] - instants[0])
                if needed == 0:
                    continue
                gaps = [instants[at + 1] - instants[at] for at in range(len(path) - 1)]
                placed = _duration_gaps(gaps, needed, rule)
                if placed is None:
                    continue
                total = 0
                for at in range(len(gaps)):
                    total += placed[at] - gaps[at]
                    shift_of[path[at + 1]] = total
            else:
                needed = target - (_instant(end_at[0], end_at[1]) - _instant(start_at[0], start_at[1]))
                if needed == 0:
                    continue
                shift_of[end] = needed
            # ...a count of calendar days fixes the day alone: the placed date's time of day on the right side of every
            # date an order no real row breaks puts on that day (`DURATIONS_YIELD`).
            if DURATIONS_YIELD and unit == 1 and end in shift_of and end_at[1] >= 0 and end not in offsets_of:
                placed_instant = _instant(end_at[0], end_at[1]) + shift_of[end]
                placed_day = placed_instant // DAY_TICKS
                placed_tick = placed_instant - placed_day * DAY_TICKS
                shift_of[end] += _clock_in_reach(current, pairs, end, moving, row, placed_day, placed_tick) - placed_tick
            for name, mover in follows:
                shift_of[name] = shift_of[mover] if mover in shift_of else 0
            kept, broken, by_order = _moves_applied(y, shift_of, row)
            if broken:
                for name in kept:
                    current[name][0][row], current[name][1][row] = kept[name]
                # ...and where an order breaks against a date the rule does not move, the row is read again once every
                # row is placed (`DURATIONS_YIELD`): its blocking chain trades its gap with another row, or yields.
                if by_order and DURATIONS_YIELD:
                    blocked += [(row, shift_of)]
        # ...THE BLOCKED ROWS (`DURATIONS_YIELD`, `DURATIONS_TRADED`): the rule's moves made again, the blocking chain's
        # gap traded with a row that can take it (`_traded`), else drawn inside the room left (`_yielded`); a row
        # neither mends keeps its dates.
        waiting = set(row for row, _shift in blocked)
        donors: "dict[str, _Donors]" = {}
        used: "set[int]" = set()
        for row, shift_of in blocked:
            kept, broken, by_order = _moves_applied(y, shift_of, row)
            if broken and by_order:
                heads = _blocking_heads(y, row)
                if DURATIONS_TRADED and heads is not None and len(heads) == 1 and heads[0] not in donors:
                    donors[heads[0]] = _donors_of(y, heads[0], rows, waiting)
                if DURATIONS_TRADED and _traded(y, row, yield_state, donors, used):
                    broken = False
                elif _yielded(y, row, yield_state):
                    broken = False
            if broken:
                for name in kept:
                    current[name][0][row], current[name][1][row] = kept[name]
    # ...then the weeks, months and years (lane PACE), never moving the date the rows of a patient follow each other by.
    out: "dict[str, list[str]]" = {}
    if long_rules and LONG_DURATIONS:
        line = found["timeline"] if "timeline" in found else None
        out = _long_held(long_rules, _Yield(entries, children, pairs, current, original, rooms, set(), exclude, (), []),
                         offsets_of, cells, rows, seed, [_word(line["column"])] if isinstance(line, dict) else [],
                         set([_word(rule[end]) for rule in rules for end in ("start", "end")]), alone)
    for name in order:
        if name not in current or current[name] is original[name] or current[name] == original[name]:
            continue
        # ...a column written in one plain layout and no offset keeps every cell of a row that did not move and writes
        # each moved one in that layout (`_moved_in_layout`: what `_spelled_column` writes there, without reading every
        # cell again); any other column is spelled again whole.
        fast = None if name in offsets_of else _moved_in_layout(cells[name], original[name], current[name])
        out[name] = fast if fast is not None else _spelled_column(entries, name, current[name], rows, seed, cells[name],
                                                                  seen[name])
    return out


# -- THE LONG DURATIONS (lane PACE, plan P4-D720): the weeks, months or years between two dates of the row ------------
#
# WHAT WAS LOST. A registry writes the months a patient was followed beside the two dates they were counted from, a
# record of births the weeks of the pregnancy beside its last period and the delivery, a clinic the years since a
# diagnosis. The units above end at the day, so none of these numbers was found: on an invented cancer registry
# (21,000 patients, the days from the diagnosis to the last contact over 30.4, one decimal) the twin's months were the
# time between its own two dates on 1 row in 200, and a survival analysis that reads the number and one that reads the
# dates gave two answers.
#
# WHAT THE ZONE KEEPS. A rule as above, in the same list (`durations`), after the rules of the short units: the three
# names, the unit (`LONG_UNITS`: weeks; months of 30 to 30.5 days; months and years as the calendar counts them, whole
# ones by the day of the month and by the birthday, or the months' or the years' own numbers apart), how the days are
# counted where the dates write a clock (`basis`: the days they are written on, the time between them, or the whole days
# of it), the rounding, the decimals, the one more (a third week is one past two whole ones) and the share of rows. A
# rule, never data. Of the units that agree with a number the one that holds most rows stands, the plainest on a tie: an
# age in whole years agrees with years of 365.25 days on 997 rows of 1,000 and with the birthday on all. Whole numbers of
# years are few and agree by chance (a count that is nearly always nought, two dates under a year apart), so a rule must
# hold on `LONG_LEAST_SHARE` of the rows AND on that share of the rows whose number is not the column's commonest one.
LONG_DURATIONS = True
LONG_LEAST_SHARE = 0.8
LONG_UNITS: "tuple[tuple[str, str, int], ...]" = (
    ("week", "week", 7 * DAY_TICKS),
    ("month", "calendar month", 0),
    ("month", "month of 30.4375 days", 304_375 * DAY_TICKS // 10_000),
    ("month", "month of 30.44 days", 3_044 * DAY_TICKS // 100),
    ("month", "month of 30.4 days", 304 * DAY_TICKS // 10),
    ("month", "month of 30 days", 30 * DAY_TICKS),
    ("month", "month of 30.5 days", 305 * DAY_TICKS // 10),
    ("month", "month of 365/12 days", 365 * DAY_TICKS // 12),
    ("month", "month of 365.2425/12 days", 3_652_425 * DAY_TICKS // 120_000),
    ("month", "month number", 0),
    ("year", "year by the birthday", 0),
    ("year", "year of 365.25 days", 36_525 * DAY_TICKS // 100),
    ("year", "year of 365 days", 365 * DAY_TICKS),
    ("year", "year of 365.2425 days", 3_652_425 * DAY_TICKS // 10_000),
    ("year", "year number", 0),
)
# Each family's middle unit in days and how far its units stand from it, for the first look at a number.
_LONG_FAMILIES = (("week", 7.0, 0.0), ("month", 30.4, 0.0135), ("year", 365.25, 0.0008))
_LONG_BASES = ("day", "instant", "elapsed")
# No age of 90 years or more is written, nor shown by two dates (Safe Harbor): a gap past it is never placed.
LONG_DAYS_MOST = 90 * 365


@dataclasses.dataclass(frozen=True)
class _Long:
    """A long duration read back: the number, the date it is counted from and the one it is counted to, and how."""

    column: str
    first: str
    second: str
    unit: str
    ticks: int
    basis: str
    mode: str
    places: int
    offset: int
    share: int


def _long_read(rule: "dict[str, object]") -> _Long:
    """A stored rule of a long unit as `_Long`: its dates in the order the number counts them."""
    start, end = _word(rule["start"]), _word(rule["end"])
    ahead = int(typing.cast(int, rule["sign"])) > 0
    unit = _word(rule["unit"])
    return _Long(_word(rule["column"]), start if ahead else end, end if ahead else start, unit,
                 {called: ticks for _family, called, ticks in LONG_UNITS}[unit], _word(rule["basis"]), _word(rule["mode"]),
                 int(typing.cast(int, rule["places"])), int(typing.cast(int, rule["offset"])),
                 int(typing.cast(int, rule["share"])))


def is_long(rule: "dict[str, object]") -> bool:
    """Whether a stored duration counts weeks, months or years (`LONG_UNITS`)."""
    return "basis" in rule


def finer_than_a_day(rule: "dict[str, object]") -> bool:
    """Whether a stored duration, no long one (`is_long`), counts hours, minutes, seconds or days of 24 hours: the time of
    day of its two dates is then no more free than their days. Raises DatesError on a damaged rule."""
    return _unit_ticks(_word(rule["unit"])) != 1


def _calendar_count(unit: str, first: int, second: int, cache: "dict[int, tuple[int, int, int]]") -> int:
    """The months or the years from one day to another as the calendar counts them: whole ones, by the day of the month
    or the birthday, or the difference of their numbers."""
    if unit == "year by the birthday":
        return _whole_years(first, second, cache)
    year, month, date = _civil(first, cache)
    later_year, later_month, later_date = _civil(second, cache)
    if unit == "year number":
        return later_year - year
    months = 12 * (later_year - year) + later_month - month
    return months if unit == "month number" else months - (1 if later_date < date else 0)


def _long_gap(unit: str, ticks: int, basis: str, first: "tuple[int, int, int]", second: "tuple[int, int, int]",
              cache: "dict[int, tuple[int, int, int]]") -> float:
    """The time from one date to another in a long unit (`LONG_UNITS`): each date its instant's day and tick and the
    offset from UTC it writes (seconds east)."""
    if ticks == 0 or basis == "day":
        days = _wall_day(first[0], first[1], first[2]), _wall_day(second[0], second[1], second[2])
        return float(_calendar_count(unit, days[0], days[1], cache)) if ticks == 0 else (
            (days[1] - days[0]) * DAY_TICKS / ticks)
    apart = _instant(second[0], second[1]) - _instant(first[0], first[1])
    return apart // DAY_TICKS * DAY_TICKS / ticks if basis == "elapsed" else apart / ticks


def _most_decimals(values: "list[float]") -> int:
    """The fewest decimals that write nineteen in twenty of the values (a cell typed otherwise says nothing)."""
    for places in range(_DECIMALS_MOST):
        scaled = [value * float(10 ** places) for value in values]
        if 20 * sum([1 for each in scaled if abs(each - round(each)) < 1e-6]) >= 19 * len(values):
            return places
    return _DECIMALS_MOST


def _commonest(values: "list[float]") -> float:
    """The commonest of some values, the smallest of those as common."""
    counts: "dict[float, int]" = {}
    for value in values:
        counts[value] = (counts[value] if value in counts else 0) + 1
    most = max([counts[value] for value in counts])
    return min([value for value in counts if counts[value] == most])


def _long_forms(places: int, unit_ticks: int) -> "tuple[tuple[str, int], ...]":
    """The roundings a long unit is read under, the plainest first, each with the one it adds."""
    if unit_ticks == 0:
        return (("floor", 0), ("floor", 1)) if places == 0 else ()
    return (("floor", 0), ("round", 0), ("ceil", 0), ("floor", 1)) if places == 0 else (
        ("round", 0), ("floor", 0), ("ceil", 0))


def _long_share(values: "list[float | None]", gaps: "list[float | None]", mode: str, places: int, offset: int,
                common: float, least: float) -> "tuple[int, int, int, int, int]":
    """Over the rows that hold a number and both dates: how many there are, how many of them the rule holds, the same
    two among those whose number is not `common`, and the different numbers held (counted to
    `DURATION_LEAST_VALUES`). Left early (0 held) once more rows miss than `least` allows, twenty of them at least."""
    read = held = off = off_held = 0
    different: "set[float]" = set()
    for value, gap in zip(values, gaps):
        if value is None or gap is None:
            continue
        read += 1
        off += 1 if value != common else 0
        if _held_as(value, gap, mode, places, offset):
            held += 1
            off_held += 1 if value != common else 0
            if len(different) < DURATION_LEAST_VALUES:
                different = different | {value}
        elif read - held >= 20 and held < 2 * least * (read - held):
            return read, 0, off, 0, 0
    return read, held, off, off_held, len(different)


def _long_stands(found: "tuple[int, int, int, int, int]", least: float) -> bool:
    """Whether a rule holds the share asked of all rows and of those off the commonest number (`_long_share`)."""
    read, held, off, off_held, different = found
    return (held > 0 and different >= DURATION_LEAST_VALUES and held >= least * read and off_held >= least * off)


def _long_rules_of(gathered: Census, rows_used: "list[int]", numbers: "list[TieSource]", dated: "list[str]",
                   screen: "list[int]", screen_values: "dict[str, list[float | None]]",
                   short: "dict[str, float]") -> "dict[str, dict[str, object]]":
    """For each number, the pair of dates and the long unit it is the time between, as `durations_of` keeps a rule (with
    the `basis`, `_LONG_BASES`); no entry where none holds more rows than the number's rule of a short unit (`short`,
    each one's share).

    Each number is read on each ordered pair of dates in each family of units (`_LONG_FAMILIES`), first on the screen's
    rows by the family's middle unit within a step of its last decimal (dropped as `durations_of` drops one), then there
    by every unit, basis and rounding, and only what holds `LONG_LEAST_SHARE` of them on every row; the pair of the
    largest share stands, of those past `SIDE_SHARE` the one of most rows. [] where the pairs pass
    `DURATION_CANDIDATES_MOST`. A fixed function of its inputs."""
    if len(numbers) * len(dated) * (len(dated) - 1) * len(_LONG_FAMILIES) > DURATION_CANDIDATES_MOST:
        return {}
    readings: "list[tuple[TieSource, list[tuple[int, float]], int, float]]" = []
    for source in numbers:
        held = [(at, value) for at, value in enumerate(screen_values[source.name]) if value is not None]
        values = [value for _at, value in held]
        if len(set(values)) >= DURATION_LEAST_VALUES and not (source.name in short and short[source.name] >= SIDE_SHARE):
            readings += [(source, held, _most_decimals(values), _commonest(values))]
    if not readings:
        return {}
    places_used = list(range(len(rows_used)))
    best_of: "dict[str, tuple[tuple[float, int, int], dict[str, object]]]" = {}
    whole_of: "dict[str, list[float | None]]" = {}
    for at_first, first in enumerate(dated):
        for second in dated:
            if first == second:
                continue
            both = [_long_pair(gathered, first, second, rows_used[place]) for place in screen]
            days = [None if pair is None else (_instant(pair[1][0], pair[1][1]) - _instant(pair[0][0], pair[0][1]))
                    / DAY_TICKS for pair in both]
            if not [apart for apart in days if apart is not None and abs(apart) >= 7]:
                continue
            clocked = bool([pair for pair in both if pair is not None and (pair[0][1] >= 0 or pair[1][1] >= 0)])
            pairs_whole: "list[tuple[tuple[int, int, int], tuple[int, int, int]] | None] | None" = None
            for family, middle, loose in _LONG_FAMILIES:
                forms: "dict[tuple[str, str], list[float | None]]" = {}
                for source, held, places, common in readings:
                    if not _long_screened(held, days, middle, loose, places):
                        continue
                    screened = screen_values[source.name]
                    standing: "list[tuple[str, int, str, str, int]]" = []
                    for of_family, unit, ticks in LONG_UNITS:
                        if of_family != family or (ticks == 0 and places > 0):
                            continue
                        for basis in _LONG_BASES if clocked and ticks else _LONG_BASES[:1]:
                            if (unit, basis) not in forms:
                                forms[(unit, basis)] = [None if pair is None else _long_gap(
                                    unit, ticks, basis, pair[0], pair[1], gathered.cache) for pair in both]
                            for mode, offset in _long_forms(places, ticks):
                                if _long_stands(_long_share(screened, forms[(unit, basis)], mode, places, offset, common,
                                                            LONG_LEAST_SHARE - 0.1), LONG_LEAST_SHARE - 0.1):
                                    standing += [(unit, ticks, basis, mode, offset)]
                    if not standing:
                        continue
                    if pairs_whole is None:
                        pairs_whole = [_long_pair(gathered, first, second, row) for row in rows_used]
                    if source.name not in whole_of:
                        whole_of[source.name] = _source_values(source, places_used)
                    whole = whole_of[source.name]
                    top: "tuple[int, int, dict[str, object]] | None" = None
                    before = "", ""
                    gaps: "list[float | None]" = []
                    for unit, ticks, basis, mode, offset in standing:
                        if (unit, basis) != before:
                            gaps = [None if pair is None else _long_gap(unit, ticks, basis, pair[0], pair[1], gathered.cache)
                                    for pair in pairs_whole]
                            before = unit, basis
                        counts = _long_share(whole, gaps, mode, places, offset, common, LONG_LEAST_SHARE)
                        if counts[0] < TIE_LEAST_ROWS or not _long_stands(counts, LONG_LEAST_SHARE):
                            continue
                        if top is None or counts[1] > top[0]:
                            top = counts[1], counts[0], {
                                "column": source.name, "first": first, "second": second, "unit": unit, "mode": mode,
                                "places": places, "offset": offset, "basis": basis,
                                "share": _per_million([counts[1], counts[0] - counts[1]])[0]}
                    if top is None or (source.name in short and top[0] <= short[source.name] * top[1]):
                        continue
                    rank = min(top[0] / top[1], SIDE_SHARE), top[0], at_first
                    if source.name not in best_of or rank > best_of[source.name][0]:
                        best_of[source.name] = rank, top[2]
    return {name: best_of[name][1] for name in best_of}


def _long_pair(gathered: Census, first: str, second: str,
               row: int) -> "tuple[tuple[int, int, int], tuple[int, int, int]] | None":
    """A row's two dates, each its instant's day and tick and its offset from UTC; None where one is absent."""
    out: "list[tuple[int, int, int]]" = []
    for name in (first, second):
        if gathered.days_of[name][row] == _ABSENT:
            return None
        out += [(gathered.days_of[name][row], gathered.seconds_of[name][row],
                 gathered.offsets_of[name][row] if name in gathered.offsets_of else 0)]
    return out[0], out[1]


def _long_screened(held: "list[tuple[int, float]]", days: "list[float | None]", middle: float, loose: float,
                   places: int) -> bool:
    """Whether a number stands within a step of its last decimal of the time between two dates, in a family's middle unit,
    on more of the screen's rows than not; left after `DURATION_SCREEN_MISSES` misses that outnumber its holds."""
    step = 1.0 / float(10 ** places) + (0.06 if places == 0 else 0.0)
    holds = misses = 0
    for at, value in held:
        apart = days[at]
        if apart is None:
            continue
        gap = apart / middle
        if abs(value - gap) <= step + loose * abs(gap) + 1e-9:
            holds += 1
        else:
            misses += 1
            if misses >= DURATION_SCREEN_MISSES and misses > holds:
                return False
    return holds > misses


# WHERE THE SECOND DATE FALLS, AND FOR WHOM (`_long_ends`). A registry closes on one day: a third of its patients were
# last seen in its last month, nearly all of them alive, and a patient found late was followed for less. The rule alone
# says none of this: with each date of diagnosis dealt to a time followed that left it room, 23 rows in 100 were last
# seen in the last month (real 37), and of a hundred months followed the patients found in the first year died at 0.6 and
# those of the last at 3.9 (real 1.0 and 1.5), a decline in survival nobody lived. So the rule keeps
# the shares of rows by the month of the second date (blocks of months of two rows in a hundred or so), for
# each word of the one column that says most about the first date once the number is known (whether the patient died;
# none where no column says `LONG_TIE_LEAST` of it). No day, no value of a row: shares per million, a count under the
# floor given as nought. With them the twin's 36, 0.9 and 1.8.
LONG_TIE_LEAST = 0.04
LONG_TIE_ROWS = 8_192
LONG_TIE_WORDS = 12
# ...read in a bounded time on a wide table: a column of one word or of more than twelve on `LONG_TIE_GLANCE` rows is not
# asked, and of more than `LONG_TIE_ASKED` others the ones that say most on that many rows are read on `LONG_TIE_ROWS`.
LONG_TIE_GLANCE = 1_024
LONG_TIE_ASKED = 12
LONG_BLOCK_SHARE = 50


def _long_blocks(days: "list[int]", cache: "dict[int, tuple[int, int, int]]") -> "list[int]":
    """The first month (years x 12 + months) of each block of months, in order: consecutive months joined until a block
    holds one row in `LONG_BLOCK_SHARE`, a month that holds as many alone a block of its own (the one a registry closed
    in)."""
    counts: "dict[int, int]" = {}
    for day in days:
        year, month, _date = _civil(day, cache)
        counts[12 * year + month - 1] = (counts[12 * year + month - 1] if 12 * year + month - 1 in counts else 0) + 1
    out: "list[int]" = []
    held = len(days)
    for month in sorted(counts):
        if max(held, counts[month]) * LONG_BLOCK_SHARE >= len(days):
            out += [month]
            held = 0
        held += counts[month]
    return out


def _long_block(blocks: "list[int]", day: int, cache: "dict[int, tuple[int, int, int]]") -> int:
    """The block of months (`_long_blocks`) a day falls in; the first for a day before them all."""
    year, month, _date = _civil(day, cache)
    return max(0, _below(blocks, 12 * year + month - 1) - 1)


def _long_word(source_kind: str, cell: "str | float | None") -> str:
    """How a cell of a tie's column is named among its words: a label's bare spelling, a number's value."""
    if source_kind == "number":
        value = _plain_value(cell) if isinstance(cell, str) else cell
        return "" if value is None else f"{float(value)!r}"
    return _bare(cell) if isinstance(cell, str) else ""


def _long_words(source: TieSource, places: "list[int]") -> "list[str]":
    """A tie source's words at some of its rows (`_long_word`)."""
    if source.kind == "number":
        return [_long_word("number", value) for value in _source_values(source, places)]
    return _source_spellings(source, places)


def _month_of(gathered: Census, name: str, row: int) -> "int | None":
    """The month a row's date falls in, counted from year 0; None where it has none."""
    day = gathered.days_of[name][row]
    if day == _ABSENT:
        return None
    year, month, _day = _civil(day, gathered.cache)
    return year * 12 + month - 1


def _tells(told: "typing.Sequence[float | None]", looked: "list[int]", sources: "list[TieSource]", but: "set[str]") -> bool:
    """Whether some column of `sources` is read off a key of the row (the age group off the age, the year off the month):
    not one of ``but``, of two words or more, and on 98 rows in 100 the word most rows of its key hold, nine tenths of the
    rows that do not hold its commonest word among them. `told` the keys at the sources' places `looked`; five rows or more
    a key on the mean."""
    places = [at for at, key in zip(looked, told) if key is not None]
    held = [key for key in told if key is not None]
    if not held or 5 * len(set(held)) > len(held):
        return False
    glance = _spread_places(len(places), LONG_TIE_GLANCE)
    for source in sources:
        if source.name in but:
            continue
        for read in (glance, list(range(len(places)))):
            of_key: "dict[tuple[object, str], int]" = {}
            words: "dict[str, int]" = {}
            for at, word in zip(read, _long_words(source, [places[at] for at in read])):
                of_key[(held[at], word)] = (of_key[(held[at], word)] if (held[at], word) in of_key else 0) + 1
                words[word] = (words[word] if word in words else 0) + 1
            most: "dict[object, int]" = {}
            for key, word in of_key:
                most[key] = max(most[key] if key in most else 0, of_key[(key, word)])
            apart = len(read) - sum([most[key] for key in most])
            if (len(words) < 2 or 3 * len(words) > 2 * len(set(held)) or 50 * apart > len(read)
                    or 10 * apart > len(read) - max([words[word] for word in words])):
                break
        else:
            return True
    return False


def _long_ends(rule: "dict[str, object]", gathered: Census, rows_used: "list[int]", sources: "list[TieSource]",
               few_words: "list[TieSource]") -> "dict[str, object] | None":
    """How a long rule's second date falls over the months (`_long_blocks`), in all or for each word of the column (one of
    ``few_words``) that says most about its first date once its number is known: `{"column", "kind", "blocks", "words"}`,
    `words` each word with its shares per million ("" the rows of every other word). None where fewer than two blocks
    stand."""
    first, second = gathered.days_of[_word(rule["first"])], gathered.days_of[_word(rule["second"])]
    number = [source for source in sources if source.name == rule["column"]][0]
    values = _source_values(number, list(range(len(rows_used))))
    places = [place for place, value in enumerate(values) if value is not None and first[rows_used[place]] != _ABSENT
              and second[rows_used[place]] != _ABSENT]
    blocks = _long_blocks([second[rows_used[place]] for place in places], gathered.cache)
    if len(blocks) < 2:
        return None
    looked = [places[at] for at in _spread_places(len(places), LONG_TIE_ROWS)]
    cells = list(zip(_sixths([values[place] for place in looked]), _sixths([first[rows_used[place]] for place in looked])))
    best: "TieSource | None" = None
    most = LONG_TIE_LEAST
    asked = [source for source in few_words if source.name not in (rule["column"], rule["first"], rule["second"])]
    if len(asked) > LONG_TIE_ASKED:
        glance = _spread_places(len(looked), LONG_TIE_GLANCE)
        seen, told = [looked[at] for at in glance], [cells[at] for at in glance]
        ranked = sorted([(-_says_of_the_first(told, _long_words(asked[at], seen)), at) for at in range(len(asked))])
        asked = [asked[at] for at in sorted([at for _said, at in ranked[:LONG_TIE_ASKED]])]
    for source in asked:
        said = _says_of_the_first(cells, _long_words(source, looked))
        if said > most:
            best, most = source, said
    counts: "dict[str, list[int]]" = {"": [0] * len(blocks)}
    words = _long_words(best, places) if best is not None else [""] * len(places)
    rows_of: "dict[str, int]" = {}
    for word in words:
        rows_of[word] = (rows_of[word] if word in rows_of else 0) + 1
    # ...counted in people, as every floor of this zone (`_whose_rows`, plan P4-D775): eleven rows without a number are one.
    whose = _whose_rows(gathered)
    people: "dict[tuple[str, int], set[int]]" = {}
    for word, place in zip(words, places):
        own = word if rows_of[word] >= TIE_LEAST_ROWS else ""
        if own not in counts:
            counts[own] = [0] * len(blocks)
        block = _long_block(blocks, second[rows_used[place]], gathered.cache)
        counts[own][block] += 1
        if (own, block) not in people:
            people[(own, block)] = set()
        if len(people[(own, block)]) < gathered.floor:
            people[(own, block)] |= {rows_used[place] if whose is None else whose[rows_used[place]]}
    kept = {word: [count if count and len(people[(word, block)]) >= gathered.floor else 0
                   for block, count in enumerate(counts[word])] for word in counts}
    return {"column": best.name if best is not None else "", "kind": best.kind if best is not None else "label",
            "blocks": blocks, "words": [[word, _per_million(kept[word])] for word in sorted(kept) if sum(kept[word])]}


def _sixths(values: "list[float | None] | list[int]") -> "list[int]":
    """Which sixth of some values each one falls in, by their own order (as many on a tie as fall together)."""
    ordered = sorted([value for value in values if value is not None])
    cuts = [ordered[(len(ordered) * part) // 6] for part in range(1, 6)] if ordered else []
    return [sum([1 for cut in cuts if value is not None and value >= cut]) for value in values]


def _says_of_the_first(cells: "list[tuple[int, int]]", words: "list[str]") -> float:
    """How much a column says about the first date once the number is known: within each sixth of the number, how far the
    sixths of the first date among the rows of a word stand from those of all, as a share of the rows (0 to 1); less what
    chance alone gives so many cells. 0 for a column of one word, or of more than `LONG_TIE_WORDS`."""
    if not 2 <= len(set(words)) <= LONG_TIE_WORDS:
        return 0.0
    whole: "dict[tuple[int, int], int]" = {}
    number: "dict[int, int]" = {}
    beside: "dict[tuple[int, str], int]" = {}
    every: "dict[tuple[int, int, str], int]" = {}
    for (of_number, of_first), word in zip(cells, words):
        whole[(of_number, of_first)] = (whole[(of_number, of_first)] if (of_number, of_first) in whole else 0) + 1
        number[of_number] = (number[of_number] if of_number in number else 0) + 1
        beside[(of_number, word)] = (beside[(of_number, word)] if (of_number, word) in beside else 0) + 1
        key = of_number, of_first, word
        every[key] = (every[key] if key in every else 0) + 1
    far = chance = 0.0
    for of_number, word in beside:
        for of_first in range(6):
            expected = (beside[(of_number, word)] * whole[(of_number, of_first)] / number[of_number]
                        if (of_number, of_first) in whole else 0.0)
            far += abs((every[(of_number, of_first, word)] if (of_number, of_first, word) in every else 0) - expected)
            chance += 0.8 * math.sqrt(expected)
    return max(0.0, far - chance) / (2.0 * len(cells))


# HOW THE TWIN HOLDS ONE. The number says how far apart the two dates stand, so one of them is placed by it, by whole
# days, its time of day kept: the later one, or the earlier where the later cannot (a birth beside an age at diagnosis:
# the diagnoses of six years leave no room for ages of twenty to ninety), never one another zone writes, one the rows of
# a patient follow each other by, nor one an earlier rule has placed. Inside the days that give the number the date
# keeps its day of the week, and over a year its month and day. The dates that go with it move with it, one always
# between the two is put as far along the new stretch as it stood along the old one where it would fall out of it.
#
# A ROW WHOSE DATE WOULD FALL OUT OF ITS COLUMN'S DAYS TRADES ITS OTHER DATE (`_long_dealt`). Drawn apart, a patient
# diagnosed in the last year came with eight years of follow-up on 21 rows in 100 of that registry. Every row stays with
# its number; the days of diagnosis are dealt again between the rows until the last contacts fall over the months as they
# do in the real table, for the dead and for the living (`_long_ends`), so every day of diagnosis stands as often as it
# did. Only where every row stands alone: a patient of several rows keeps its dates. A number no whole day gives (12.35
# months, between two days) is written as the nearest one a day does give, inside the ends of its column and with the
# date that gives it, or not at all. No date is put on a weekday its column never holds: a row that would need one trades
# its other date; where rows trade none it takes the nearest day its column holds and the number of that day
# (`_long_beside`), or keeps both.
LONG_ROUNDS = 6
LONG_TRIES = 8


@dataclasses.dataclass
class _Placing:
    """One long duration as the twin's rows are held to it: the rule, the dates as they stand (`_Yield`), the offsets from
    UTC they write, the date that moves (`mover`) and the other (`anchor`), the dates that go with the first (`along`)
    and with the other when its day is traded (`carried`), those that stand between the two, the orders of a moved row,
    those of them that bound the moving date by one that stays, each day's year, month and date once read, and how often
    each date that moves stands on each weekday where its days follow the week (`_week_held`)."""

    rule: _Long
    y: _Yield
    offsets: "dict[str, list[int]]"
    mover: str
    anchor: str
    along: "list[str]"
    carried: "list[str]"
    between: "list[str]"
    pairs: "list[tuple[str, str, bool]]"
    bounds: "list[tuple[str, str, bool]]"
    cache: "dict[int, tuple[int, int, int]]"
    weeks: "dict[str, tuple[int, ...]]"


def _week_held(moments: "tuple[list[int], list[int]]", offsets: "list[int]") -> "tuple[int, ...]":
    """How many days of a date column that follows the week (an operation, a visit) fall on each weekday, as they are
    written (``offsets``, each row's from UTC, or none), read on up to `LONG_TIE_ROWS` of them; () of one that does not (a
    birth): each weekday holds some, and its two rarest together as many as the middle one or more, so that one day many
    rows share, the day a registry closed, makes no week. A schedule of two weekdays follows the week too."""
    days, ticks = moments
    held = [0] * WEEK
    for row in _spread_places(len(days), LONG_TIE_ROWS):
        if days[row] != _ABSENT:
            held[weekday(_wall_day(days[row], ticks[row], offsets[row]) if offsets else days[row])] += 1
    ranked = sorted(held)
    return tuple(held) if ranked[0] + ranked[1] < ranked[WEEK // 2] or ranked[0] == 0 < ranked[WEEK - 1] else ()


def _off_its_week(w: _Placing, name: str, row: int, before: int) -> bool:
    """Whether a date moved from its day `before` now stands on a weekday its column never holds."""
    week = w.weeks[name] if name in w.weeks else ()
    day, tick = w.y.current[name][0][row], w.y.current[name][1][row]
    return bool(week) and (day - before) % WEEK != 0 and not week[
        weekday(_wall_day(day, tick, w.offsets[name][row] if name in w.offsets else 0))]


def _in_its_week(w: _Placing, name: str, row: int, to: int, begins: int, ends: int) -> int:
    """The day nearest to `to`, from `begins` to `ends`, on a weekday the date's column holds; `to` itself of a column that
    does not follow the week, and where no such day stands within three."""
    week = w.weeks[name] if name in w.weeks else ()
    tick, offset = w.y.current[name][1][row], w.offsets[name][row] if name in w.offsets else 0
    near = [to + step for step in (0, -1, 1, -2, 2, -3, 3) if begins <= to + step <= ends] if week else []
    return ([day for day in near if week[weekday(_wall_day(day, tick, offset))]] or [to])[0]


def _long_held(rules: "list[dict[str, object]]", y: _Yield, offsets: "dict[str, list[int]]", cells: "dict[str, list[str]]",
               rows: int, seed: int, barred: "typing.Collection[str]", placed: "set[str]", trade: bool,
               ) -> "dict[str, list[str]]":
    """The twin's dates placed by its numbers of weeks, months and years (`LONG_UNITS`), in `y.current`; gives the cells
    of each number column a cell of which no whole day gave. The finer unit first, then the zone's order. `barred` names
    the dates that never move, `placed` those the rules of the short units have placed (each rule adds its own); `trade`
    says that every row stands alone. Same inputs, same dates."""
    turn = {_LONG_FAMILIES[at][0]: at for at in range(len(_LONG_FAMILIES))}
    of_unit = {called: turn[family] for family, called, _ticks in LONG_UNITS}
    out: "dict[str, list[str]]" = {}
    for _family, at in sorted([(of_unit[_word(rules[k]["unit"])], k) for k in range(len(rules))]):
        rule = _long_read(rules[at])
        if (rule.column not in cells or len(cells[rule.column]) != rows or rule.first not in y.current
                or rule.second not in y.current):
            continue
        own = cells[rule.column]
        w = _long_placing(rule, _word(rules[at]["end"]), y, offsets, own, rows, frozenset(barred) | placed)
        if w is None:
            continue
        least, most = _figures_after(own)
        written = list(own)
        numbers = [value for value in [_plain_value(cell) for cell in own] if value is not None] or [0.0]
        ends = min(numbers), max(numbers)
        dealt = trade and w.anchor not in frozenset(barred) | placed
        nearest: "dict[int, float]" = {}
        state = _stream(seed, rule.column, "long")
        held: "list[int]" = []
        values: "list[float]" = []
        waiting: "set[int]" = set()
        for row in range(rows):
            drawn, u = _uniform(state), _uniform(state)
            value = _plain_value(own[row]) if rule.share >= PER or drawn * PER < rule.share else None
            if value is None or not _long_present(w, row) or not abs(value) * _LONG_DAYS[rule.unit] < LONG_DAYS_MOST:
                continue
            if _long_shifts(w, row, value) is None:
                value = _long_nearest(w, row, value)
                if value is None or rule.column in y.exclude or not ends[0] <= value <= ends[1]:
                    continue
                nearest[row] = value
            undo: "list[tuple[str, int, int]]" = []
            held += [row]
            values += [value]
            if not _long_row(w, row, value, 0, u, undo):
                _undone(y, undo, row)
                # ...a row that will trade no date takes the nearest weekday its date's column holds, and that day's number.
                beside = None if dealt or rule.column in y.exclude else _long_beside(w, row, value, ends)
                again: "list[tuple[str, int, int]]" = []
                if beside is not None and _long_row(w, row, beside, 0, u, again):
                    nearest[row] = beside
                else:
                    _undone(y, again, row)
                    waiting |= {row}
        if dealt and held:
            _long_dealt(w, _object(rules[at]["ends"]) if "ends" in rules[at] else None, cells, held, values, waiting, state)
        # ...the nearest number stands only where the dates say it: a row whose date found no place keeps both.
        for row in sorted(nearest):
            span = _long_shifts(w, row, nearest[row])
            if span is not None and span[0] <= 0 <= span[1]:
                written[row] = _figures_written(round(nearest[row] * 10 ** rule.places), rule.places, least, most)
        if written != own:
            out[rule.column] = written
        placed |= {w.mover, w.anchor} | set(w.along)
    return out


def _long_placing(rule: _Long, later: str, y: _Yield, offsets: "dict[str, list[int]]", own: "list[str]", rows: int,
                  still: "frozenset[str]") -> "_Placing | None":
    """What a rule moves (`_Placing`): `later`, the date the zone's order puts last, or the other one where `later` is
    one of those that stand `still`, or where on the rows looked at it would leave its column's days more than twice as
    often. None where neither may move."""
    found: "list[tuple[int, _Placing]]" = []
    for mover in (later, rule.first if later == rule.second else rule.second):
        anchor = rule.second if mover == rule.first else rule.first
        both = {(a, b) for a, b, _by_day in y.pairs}
        along = _descendants(mover, y.children)
        along += [name for name in y.current if name not in along and name not in (mover, anchor)
                  and (name, mover) in both and (mover, name) in both]
        if [name for name in [mover] + along if name in still or name in y.exclude or name == anchor]:
            continue
        between = [name for name in y.current if name not in along and name not in (mover, anchor) and name not in still
                   and name not in y.exclude and (rule.first, name) in both and (name, rule.second) in both]
        carried = between + [name for name in _descendants(anchor, y.children)
                             if name not in between and name not in along and name != mover]
        moved = {mover, anchor} | set(along) | set(carried)
        pairs = [pair for pair in y.pairs if pair[0] in y.current and pair[1] in y.current
                 and (pair[0] in moved or pair[1] in moved)]
        goes = {mover} | set(along)
        # ...the other date takes a day its column holds when it is traded, one written with an offset a day beside it too.
        weeks = {name: _week_held(y.current[name], offsets[name] if name in offsets else [])
                 for name in [mover] + along + carried + ([anchor] if anchor in offsets else [])}
        w = _Placing(rule, y, offsets, mover, anchor, along, carried, between, pairs, [
            pair for pair in pairs if (pair[0] in goes) != (pair[1] in goes)
            and pair[0] not in between and pair[1] not in between], {}, weeks)
        out = 0
        for row in _spread_places(rows, DURATION_SCREEN):
            value = _plain_value(own[row])
            span = _long_shifts(w, row, value) if value is not None and _long_present(w, row) else None
            if span is not None:
                day, room = y.current[mover][0][row], y.rooms[mover]
                out += 1 if day + span[1] < room[0] or day + span[0] > room[1] else 0
        found += [(out, w)]
    if not found:
        return None
    return found[1][1] if len(found) == 2 and 2 * found[1][0] < found[0][0] else found[0][1]


# The days one of each long unit is, near enough to set a number of them against `LONG_DAYS_MOST`.
_LONG_DAYS = {called: {family: middle for family, middle, _loose in _LONG_FAMILIES}[of]
              for of, called, _ticks in LONG_UNITS}


def _long_present(w: _Placing, row: int) -> bool:
    """Whether the row holds both dates of the rule."""
    return w.y.current[w.mover][0][row] != _ABSENT and w.y.current[w.anchor][0][row] != _ABSENT


def _long_moments(w: _Placing, row: int) -> "tuple[tuple[int, int, int], tuple[int, int, int]]":
    """The row's two dates in the order the number counts them, each its instant's day and tick and its offset from UTC."""
    out = [(w.y.current[name][0][row], w.y.current[name][1][row], w.offsets[name][row] if name in w.offsets else 0)
           for name in (w.rule.first, w.rule.second)]
    return out[0], out[1]


def _calendar_day(unit: str, day: int, count: int, ahead: bool, cache: "dict[int, tuple[int, int, int]]") -> int:
    """The first day `count` of a calendar's months or years after `day` (`ahead`), or the last day from which `day` is
    that many after, as `_calendar_count` counts them."""
    year, month, date = _civil(day, cache)
    steps = count if ahead else -count
    months = 12 * year + month - 1 + steps * (12 if unit == "year by the birthday" else 1)
    if unit == "year number":
        months = 12 * (year + steps) + (0 if ahead else 11)
    to_year, to_month = months // 12, months % 12 + 1
    most = _days_in(to_year, to_month)
    if unit in ("month number", "year number"):
        date = 1 if ahead else most
    return parsing.days_from_civil(to_year, to_month, min(date, most)) + (1 if ahead and date > most else 0)


def _long_shifts(w: _Placing, row: int, value: float) -> "tuple[int, int] | None":
    """The fewest and the most whole days the moving date may move for the two dates of the row to read as the number;
    None where no whole day does."""
    rule = w.rule
    first, second = _long_moments(w, row)
    ahead = w.mover == rule.second
    wanted = value - rule.offset
    if rule.ticks == 0:
        count = round(wanted)
        if abs(wanted - count) > 1e-9:
            return None
        days = _wall_day(first[0], first[1], first[2]), _wall_day(second[0], second[1], second[2])
        if ahead:
            return (_calendar_day(rule.unit, days[0], count, True, w.cache) - days[1],
                    _calendar_day(rule.unit, days[0], count + 1, True, w.cache) - 1 - days[1])
        return (_calendar_day(rule.unit, days[1], count + 1, False, w.cache) + 1 - days[0],
                _calendar_day(rule.unit, days[1], count, False, w.cache) - days[0])
    width = 1.0 / float(10 ** rule.places)
    near = wanted - (width / 2.0 if rule.mode == "round" else width if rule.mode == "ceil" else 0.0)
    apart = _long_gap(rule.unit, rule.ticks, rule.basis, first, second, w.cache)
    span = [(near - apart) * rule.ticks / DAY_TICKS, (near + width - apart) * rule.ticks / DAY_TICKS]
    if not ahead:
        span = [-span[1], -span[0]]
    low, high = -int((1e-6 - span[0]) // 1.0), int((span[1] + 1e-6) // 1.0)
    while low <= high and not _long_reads(rule, value, apart, low if ahead else -low):
        low += 1
    while low <= high and not _long_reads(rule, value, apart, high if ahead else -high):
        high -= 1
    return (low, high) if low <= high else None


def _long_reads(rule: _Long, value: float, apart: float, days: int) -> bool:
    """Whether two dates `apart` by so many of the unit read as the number once `days` further apart."""
    return _held_as(value, apart + days * DAY_TICKS / rule.ticks, rule.mode, rule.places, rule.offset)


def _long_nearest(w: _Placing, row: int, value: float) -> "float | None":
    """The number nearest to `value` a whole day of the moving date does give; None for a unit the calendar counts."""
    rule = w.rule
    if rule.ticks == 0:
        return None
    first, second = _long_moments(w, row)
    apart = _long_gap(rule.unit, rule.ticks, rule.basis, first, second, w.cache)
    gap = apart + round((value - rule.offset - apart) * rule.ticks / DAY_TICKS) * DAY_TICKS / rule.ticks
    return _long_number(rule, gap)


def _long_beside(w: _Placing, row: int, value: float, ends: "tuple[float, float]") -> "float | None":
    """The number, inside `ends`, of the day nearest to those that give `value` on a weekday the moving date's column
    holds; None where one of those days is on such a weekday, where the column does not follow the week, and for a unit the
    calendar counts."""
    rule, week, span = w.rule, w.weeks[w.mover], _long_shifts(w, row, value)
    if span is None or not week or rule.ticks == 0:
        return None
    offset = w.offsets[w.mover][row] if w.mover in w.offsets else 0
    day = _wall_day(w.y.current[w.mover][0][row], w.y.current[w.mover][1][row], offset)
    if [move for move in range(span[0], min(span[1] + 1, span[0] + WEEK)) if week[weekday(day + move)]]:
        return None
    first, second = _long_moments(w, row)
    apart = _long_gap(rule.unit, rule.ticks, rule.basis, first, second, w.cache)
    for step in range(1, WEEK):
        for move in (span[0] - step, span[1] + step):
            number = _long_number(rule, apart + (move if w.mover == rule.second else -move) * DAY_TICKS / rule.ticks)
            if week[weekday(day + move)] and ends[0] <= number <= ends[1]:
                return number
    return None


def _long_number(rule: _Long, gap: float) -> float:
    """The number a rule writes for a gap in its unit."""
    scale = float(10 ** rule.places)
    scaled = gap * scale
    whole = -int((1e-9 - scaled) // 1.0) if rule.mode == "ceil" else int(
        (scaled + (0.5 if rule.mode == "round" else 1e-9)) // 1.0)
    return whole / scale + rule.offset


def _long_day(w: _Placing, day: int, low: int, high: int, u: float) -> "int | None":
    """How many days the moving date moves, of `low` to `high`, from the ``day`` it is written on: none where it may stay;
    over a stretch of a year to its own month and day (a second date, or one that follows the week, then to the same day
    of the week beside it, else to the nearest its column holds often); over a week or more to the same day of the week;
    else to any day of the stretch, as `u` (0 to 1) says, of a date that follows the week each as often as its column
    stands on that weekday. Never to a weekday such a column never holds: None where the stretch has no other."""
    week = w.weeks[w.mover]
    if low <= 0 <= high:
        return 0
    if high - low >= 200:
        moved = born_within(day, (day + low, day + high)) - day
        if w.mover == w.rule.first and not week:
            return moved
        near = [moved + step for step in (0, -1, 1, -2, 2, -3, 3) if low <= moved + step <= high]
        often = [move for move in near if week and WEEK * week[weekday(day + move)] >= sum(week)]
        stands = [move for move in near if not week or week[weekday(day + move)]]
        beside = WEEK * min(max(round(moved / WEEK), -((-low) // WEEK)), high // WEEK)
        return ([move for move in near if move % WEEK == 0] or often or stands or [beside])[0]
    if high - low >= WEEK - 1:
        first, last = -((-low) // WEEK), high // WEEK
        return WEEK * (first + int(u * (last - first + 1)))
    if not week:
        return low + int(u * (high - low + 1))
    held = [week[weekday(day + move)] for move in range(low, high + 1)]
    left = u * sum(held)
    for move, often_held in zip(range(low, high + 1), held):
        left -= often_held
        if left < 0.0:
            return move
    return None


def _long_row(w: _Placing, row: int, value: float, shift: int, u: float, undo: "list[tuple[str, int, int]]") -> bool:
    """Whether the row holds the number once its anchor, and what it carries, has moved `shift` days: the moving date is
    placed (`_long_day`) and what goes with it moves as far, a date that stood between the two and does not any more is
    put as far along the new stretch, and every date is in its column's days and every order holds. The moves stand,
    each on `undo`, whatever the answer. No date is put on a weekday its column never holds."""
    y, rule = w.y, w.rule
    first, second = _long_moments(w, row)
    if shift:
        _group_shifted(y, [w.anchor] + w.carried, False, row, shift, undo)
    span = _long_shifts(w, row, value)
    if span is None:
        return False
    day, room = y.current[w.mover][0][row], y.rooms[w.mover]
    low, high = max(span[0], room[0] - day), min(span[1], room[1] - day)
    # ...on the right side of every date that stays (a year's number nought leaves the days before the diagnosis out).
    for a, b, by_day in w.bounds:
        one = y.current[a][0][row], y.current[a][1][row]
        other = y.current[b][0][row], y.current[b][1][row]
        if one[0] == _ABSENT or other[0] == _ABSENT:
            continue
        if a == w.mover or a in w.along:
            high = min(high, _most_shift(one, other, by_day, False))
        else:
            low = max(low, _least_shift(one, other, by_day, False))
    offset = w.offsets[w.mover][row] if w.mover in w.offsets else 0
    moved = _long_day(w, _wall_day(day, y.current[w.mover][1][row], offset), low, high, u) if low <= high else None
    if moved is None:
        return False
    if moved == 0 and shift == 0:
        return True
    if moved:
        _group_shifted(y, [w.mover] + w.along, False, row, moved, undo)
    begins, ends = y.current[rule.first][0][row], y.current[rule.second][0][row]
    for name in w.between:
        at = y.current[name][0][row]
        if at == _ABSENT or begins > ends:
            continue
        to = at
        if not begins <= at <= ends:
            since = at - (shift if name in w.carried else 0) - first[0]
            to = begins + int(min(max(since / max(1, second[0] - first[0]), 0.0), 1.0) * (ends - begins))
        if to != at or shift % WEEK:
            _group_shifted(y, [name], False, row, _in_its_week(w, name, row, to, begins, ends) - at, undo)
    stood = {name: at for name, at, _tick in reversed(undo)}
    for name in stood:
        if (not y.rooms[name][0] <= y.current[name][0][row] <= y.rooms[name][1]
                or _off_its_week(w, name, row, stood[name])):
            return False
    for a, b, by_day in w.pairs:
        one = y.current[a][0][row], y.current[a][1][row]
        other = y.current[b][0][row], y.current[b][1][row]
        if one[0] != _ABSENT and other[0] != _ABSENT and _broken_order(one, other, by_day):
            return False
    return True


def _long_dealt(w: _Placing, ends: "dict[str, object] | None", cells: "dict[str, list[str]]", held: "list[int]",
                values: "list[float]", waiting: "set[int]", state: "list[int]") -> None:
    """The anchors of the rows `held` (each with its number in `values`) dealt again between them until the moving date
    falls over the months as it did (`ends`, `_long_ends`; else as the twin drew it) and no row of `waiting` is left whose
    date would fall out of its column's days (the comment above): a row of a block of months that holds too many takes
    the anchor that brings it into one that lacks some, of a row its own anchor suits as well or better, and both are
    placed (`_long_row`). `LONG_ROUNDS` times over the rows, `LONG_TRIES` rows read for each; a row no trade suits keeps its
    dates. In `w.y.current`."""
    y = w.y
    drawn = y.original[w.mover][0]
    known = ends if w.mover == w.rule.second else None
    if known is None or (known["column"] and known["column"] not in cells):
        # ...with nothing known of the real months only the rows that wait trade.
        if not waiting:
            return
        known = None
        blocks = _long_blocks([drawn[row] for row in held], w.cache)
        found = [0] * len(blocks)
        for row in held:
            found[_long_block(blocks, drawn[row], w.cache)] += 1
        column, kind, shares = "", "label", {"": _per_million(found)}
    else:
        blocks, column, kind = _numbers(known["blocks"]), _word(known["column"]), _word(known["kind"])
        shares = {_word(pair[0]): _numbers(pair[1]) for pair in typing.cast("list[list[object]]", known["words"])}
    names = sorted(shares)
    place_of = {name: at for at, name in enumerate(names)}
    # ...the rows in play: each one's word, how far its moving date stands from its anchor, and the block it falls in
    # (`outside` for a row that waits).
    outside = len(blocks)
    rows: "list[int]" = []
    numbers: "list[float]" = []
    word: "list[int]" = []
    gap: "list[int]" = []
    block: "list[int]" = []
    for row, value in zip(held, values):
        said = _long_word(kind, cells[column][row]) if column else ""
        said = said if said in place_of else ""
        span = _long_shifts(w, row, value) if said in place_of else None
        if span is None:
            continue
        day = y.current[w.mover][0][row]
        rows += [row]
        numbers += [value]
        word += [place_of[said]]
        gap += [day + ((span[0] + span[1]) // 2 if row in waiting else 0) - y.current[w.anchor][0][row]]
        block += [outside if row in waiting else _long_block(blocks, day, w.cache)]
    have = [[0] * (outside + 1) for _name in names]
    for k in range(len(rows)):
        have[word[k]][block[k]] += 1
    want = [[share * sum(have[at]) / PER for share in shares[name]] + [0.0] for at, name in enumerate(names)]
    room = y.rooms[w.mover]
    begins = [max(room[0], parsing.days_from_civil(month // 12, month % 12 + 1, 1)) for month in blocks] + [room[1] + 1]
    begins[0] = room[0]
    order = [k for _day, k in sorted([(y.current[w.anchor][0][row], k) for k, row in enumerate(rows)])]
    days = [y.current[w.anchor][0][rows[k]] for k in order]
    place = [0] * len(rows)
    for at, k in enumerate(order):
        place[k] = at
    for _round in range(LONG_ROUNDS):
        traded = 0
        for k in range(len(rows)):
            own, now = word[k], block[k]
            over = have[own][now] - want[own][now]
            if (now != outside and (known is None or over <= math.sqrt(want[own][now]))) or _uniform(state) * have[own][now] > over:
                continue
            lacking = [at for at in range(outside) if have[own][at] < want[own][at]]
            for _try in range(LONG_TRIES if lacking else 0):
                to = lacking[int(_uniform(state) * len(lacking))]
                low, high = _below(days, begins[to] - gap[k] - 1), _below(days, begins[to + 1] - 1 - gap[k])
                if low >= high:
                    continue
                other = order[low + int(_uniform(state) * (high - low))]
                shift = days[place[other]] - days[place[k]]
                theirs = y.current[w.anchor][0][rows[other]] - shift + gap[other]
                if other == k or shift == 0 or not room[0] <= theirs <= room[1]:
                    continue
                moves = [(own, now, -1), (word[other], block[other], -1), (own, to, 1),
                         (word[other], _long_block(blocks, theirs, w.cache), 1)]
                change = 0.0
                for name, at, one in moves:
                    change += abs(have[name][at] + one - want[name][at]) - abs(have[name][at] - want[name][at])
                    have[name][at] += one
                undo: "list[tuple[str, int, int]]" = []
                undo_other: "list[tuple[str, int, int]]" = []
                if (change < (2 if now == outside else 0)
                        and _long_row(w, rows[k], numbers[k], shift, _uniform(state), undo)
                        and _long_row(w, rows[other], numbers[other], -shift, _uniform(state), undo_other)):
                    order[place[k]], order[place[other]] = other, k
                    place[k], place[other] = place[other], place[k]
                    traded += 1
                    for each, name, at in ((k, own, to), (other, word[other], moves[3][1])):
                        day = y.current[w.mover][0][rows[each]]
                        gap[each] = day - y.current[w.anchor][0][rows[each]]
                        block[each] = _long_block(blocks, day, w.cache)
                        have[name][at] -= 1
                        have[name][block[each]] += 1
                    break
                _undone(y, undo_other, rows[other])
                _undone(y, undo, rows[k])
                for name, at, one in moves:
                    have[name][at] -= one
        if not traded:
            return


# -- THE NUMBERS THAT KEEP PACE WITH A PATIENT'S DATES (lane PACE, plan P4-D721) -------------------------------------
#
# WHAT WAS LOST. A mother's age rises between two births by the time between them, a study week or the months since
# enrolment by the time since the last visit, an age beside a birth the description keeps hidden from visit to visit.
# The twin drew each row's number near the patient's others and dated the rows apart from them, so the age rose with the
# dates on half of the births of an invented table (0.501 of the pairs, real 1), and a course read against time ran
# backwards in every second patient.
#
# WHAT THE ZONE KEEPS (`paces`). For a number whose change from one row of a patient to another is the time between
# their dates in one unit, off by less than one step of its last decimal, on `PACE_LEAST_SHARE` of the pairs a unit or
# more apart and of those nearer, in `PACE_LEAST_PEOPLE` patients or more, and on every later part of the patients'
# courses as on their first rows (`_pace_lasts`): the number, the date, the unit and the
# decimals; where the first rows' numbers stand close together (the months since an enrolment near the first visit),
# those numbers as the means of blocks of persons, eleven or more in each; and where all of them are one number (the
# week since the first visit), how the time is rounded. A rule and its unit, no value of any row. A number that goes up
# by one at every visit whatever the time (a visit's number) counts visits, not time, and is left, at yearly visits too.
# And (`followers`) the columns read off such a number in its order, the age group off the age: their words in that order.
#
# HOW THE TWIN HOLDS ONE, last of the steps that write a number or a date. The column's OWN numbers are dealt again
# between the rows of the patients, in the order of the patient's level and the time since its first row
# (`_pace_dealt`), so every count, rung and end of the column stays as it stood: with the others written from one row's
# number the week of an invented study held 48 noughts too many and its months 11 numbers too few. A patient's level is
# the middle one of its numbers, the time taken off, or, where the zone keeps the first rows' numbers, the one it is
# dealt of those; it is set again from the numbers each deal gives the patient, until they rise by the time between its
# dates. A patient who holds a top code keeps its numbers, and no other comes to it.
#
# A number counted from a day the row knows is written from it: from the patient's first row, where every patient
# begins at one number (`_pace_counted`); from a date of the patient (`LONG_UNITS`: the years since a first diagnosis, an
# age beside a birth), placed first by the middle row's number where it agrees with no row's (`_counted_from`). Never past
# the ends the column has, and with the noughts and the count of different numbers it had (`_numbers_written`). A column
# read off a number is then dealt again too, its own cells in the number's order (`_followers_dealt`). All from the twin's
# own dates and cells alone.
#
# WHAT IS LEFT AS DRAWN. A number whose whole sequences the relations zone counts (the planned weeks of a trial), and one
# beside a value that stands once a patient and in its order (the name of a planned visit, a visit's number at yearly
# ones): dealt again with it, that value stood twice in 3,344 of an invented trial's 3,536 patients, real none.
PACES_HELD = True
PACE_PEOPLE = 2_000
PACE_SINGLE = 200
PACE_ROWS = 12
# ...and of a patient of more rows as many again or more, spread from there to its last one, so many rows in all: a number
# that rises for twelve visits and falls after (a dose, a hormone) keeps no pace, and all its 7,000 falls were rewritten.
PACE_READ = 48_000
# The pairs of rows out of pace that are forgiven on a later part of the courses, beyond 2 in 100: what one number typed
# wrong spoils.
PACE_SPOILT = 3
PACE_LEAST_SHARE = 0.98
PACE_LEAST_PEOPLE = 11
PACE_COUNTS_ROWS = 0.995
PACE_BLOCKS = 20
# How often the numbers are dealt again, the share of the pairs of rows in pace that ends it, and how far a patient's
# level moves each time: so much of the way to where its numbers put it, and so much of the last move once more (without
# the second the months of an invented study were in pace on 0.94 of the pairs after twelve deals, with it on 0.98).
PACE_DEALS = 12
PACE_NEAR = 0.995
PACE_MOVE = 2.4
PACE_CARRY = 0.3
FOLLOW_LEAST_SHARE = 0.98
_PACE_UNITS = (("day", DAY_TICKS),) + tuple((called, ticks) for _family, called, ticks in LONG_UNITS if ticks)


@dataclasses.dataclass(frozen=True)
class _PaceLine:
    """One person's dated rows, places of `pace_rows`, in the order of a date, each with its day; `whole` where every row the
    person has is among them."""

    places: "tuple[int, ...]"
    days: "tuple[int, ...]"
    whole: bool


def pace_rows(people: "list[int]", count: int) -> "list[int]":
    """The rows a patient's numbers are read against its dates on: every row of up to `PACE_PEOPLE` persons of two rows or
    more and the row of up to `PACE_SINGLE` persons of one, spread over them; of a person of more rows than `_pace_most`
    the first `PACE_ROWS` and the others spread from there to the last. `people` each row's person, a number under
    `count`. In the table's order; [] where no person has two."""
    held = [0] * count
    for person in people:
        held[person] += 1
    met = [-1] * count
    several = [person for person in range(count) if held[person] > 1]
    single = [person for person in range(count) if held[person] == 1] if several else []
    chosen = [among[at] for among, most in ((several, PACE_PEOPLE), (single, PACE_SINGLE))
              for at in _spread_places(len(among), most)]
    for person in chosen:
        met[person] = 0
    most = _pace_most(len(chosen))
    later = {rows: {PACE_ROWS + (rows - PACE_ROWS - 1) * at // (most - PACE_ROWS - 1) for at in range(most - PACE_ROWS)}
             for rows in set([held[person] for person in chosen]) if rows > most}
    out: "list[int]" = []
    for row, person in enumerate(people):
        at = met[person]
        if at >= 0:
            met[person] += 1
            out += [row] if at < PACE_ROWS or held[person] <= most or at in later[held[person]] else []
    return out


def _pace_most(persons: int) -> int:
    """The most rows of one person that are read where so many persons are (`pace_rows`)."""
    return max(2 * PACE_ROWS, PACE_READ // max(1, persons))


def paces_of(gathered: Census, dates: "list[str]", people: "list[int]", rows_used: "list[int]",
             sources: "list[TieSource]") -> "list[dict[str, object]]":
    """Each number of `sources` (read on `rows_used`, `pace_rows`, whose persons are `people`) that keeps pace with one of
    `dates`, the dates of the row, as the comment above keeps it: the unit that holds on most pairs, the plainest on a
    tie; the first date on a tie. A fixed function of its inputs."""
    lines_of = {name: _pace_lines(gathered, name, people, rows_used, PACE_ROWS) for name in dates}
    pairs_of = {name: _pace_pairs(lines_of[name]) for name in dates}
    # ...what the first rows say asked again of the rest of each patient's course.
    most = _pace_most(len(set(people)))
    courses = {name: _pace_lines(gathered, name, people, rows_used, most) for name in dates}
    later_of = {name: _pace_later(courses[name]) for name in dates}
    out: "list[dict[str, object]]" = []
    for source in sources:
        values = _source_values(source, list(range(len(rows_used))))
        present = [value for value in values if value is not None]
        if source.name in gathered.days_of or len(set(present)) < DURATION_LEAST_VALUES:
            continue
        places = _most_decimals(present)
        best: "tuple[float, str, str, float] | None" = None
        for name in dates:
            for unit, ticks in _PACE_UNITS:
                days = ticks / DAY_TICKS
                share = _pace_share(pairs_of[name], values, days, 1.0 / float(10 ** places))
                if (share < PACE_LEAST_SHARE or (best is not None and share <= best[0])
                        or _of_the_calendar(lines_of[name], values, days, 1.0 / float(10 ** places))):
                    continue
                # ...a number that counts visits is one of days only where it is the days themselves (a visit every day).
                if _counts_visits(courses[name], values) and (
                        days != 1.0 or _pace_share(pairs_of[name], values, days, 0.0) < PACE_LEAST_SHARE):
                    continue
                if not _pace_lasts(later_of[name], values, days, 1.0 / float(10 ** places)):
                    continue
                best = share, name, unit, days
        if best is not None:
            rule: "dict[str, object]" = {"column": source.name, "date": best[1], "unit": best[2], "places": places}
            # ...the patients seen once among them, unless their numbers are spread as those of no first row are.
            for fewest in (1, 2):
                begin = _pace_begin(lines_of[best[1]], values, fewest)
                if begin:
                    rule["begin"], rule["fewest"] = begin, fewest
                    start = _pace_start(lines_of[best[1]], values, best[3], places) if begin[0] == begin[len(begin) - 1] else ""
                    if start:
                        rule["start"] = start
                    break
            out += [rule]
    return out


def _pace_lines(gathered: Census, name: str, people: "list[int]", rows_used: "list[int]", most: int) -> "list[_PaceLine]":
    """Each person's line of the rows read, its first `most` of them, by one date: in the order of the day as it is written,
    then of the time of day (rows of one moment in the table's order)."""
    days, ticks = gathered.days_of[name], gathered.seconds_of[name]
    offsets = gathered.offsets_of[name] if name in gathered.offsets_of else None
    held: "dict[int, list[tuple[int, int, int]]]" = {}
    every: "dict[int, int]" = {}
    for place, row in enumerate(rows_used):
        person = people[place]
        every[person] = (every[person] if person in every else 0) + 1
        if days[row] == _ABSENT or every[person] > most:
            continue
        moment = _wall_day(days[row], ticks[row], offsets[row] if offsets is not None else 0), ticks[row], place
        if person in held:
            held[person] += [moment]
        else:
            held[person] = [moment]
    out: "list[_PaceLine]" = []
    for person in held:
        line = sorted(held[person])
        out += [_PaceLine(tuple(place for _day, _tick, place in line), tuple(day for day, _tick, _place in line),
                      len(line) == every[person] < most)]
    return out


def _pace_pairs(lines: "list[_PaceLine]") -> "list[tuple[int, int, float, int]]":
    """Pairs of places of one person in the order of a date, each with the days between them and the person's number: every
    place and the next, then a person's first place with each after the next one."""
    near: "list[tuple[int, int, float, int]]" = []
    far: "list[tuple[int, int, float, int]]" = []
    for person, line in enumerate(lines):
        for at in range(1, len(line.places)):
            near += [(line.places[at - 1], line.places[at], float(line.days[at] - line.days[at - 1]), person)]
            if at > 1:
                far += [(line.places[0], line.places[at], float(line.days[at] - line.days[0]), person)]
    return near + far


def _pace_later(courses: "list[_PaceLine]") -> "list[list[tuple[int, int, float]]]":
    """The pairs of `_pace_pairs` whose later row stands past the first `PACE_ROWS` of a person's course, by the part of
    it: the next `PACE_ROWS` rows, twice as many after them, and so on."""
    parts: "list[list[tuple[int, int, float]]]" = []
    for line in courses:
        for at in range(PACE_ROWS, len(line.places)):
            part, left = -1, at // PACE_ROWS
            while left:
                part, left = part + 1, left // 2
            while len(parts) <= part:
                parts += [[]]
            for before in (at - 1, 0):
                parts[part] += [(line.places[before], line.places[at], float(line.days[at] - line.days[before]))]
    return parts


def _pace_lasts(parts: "list[list[tuple[int, int, float]]]", values: "list[float | None]", unit: float, step: float) -> bool:
    """Whether a number keeps its pace on every part of `_pace_later` as `_pace_share` asks it of the first rows: on
    `PACE_LEAST_SHARE` of its pairs a unit or more apart and of its nearer ones, `PACE_SPOILT` pairs forgiven."""
    most = max(step - 1e-6, 1e-6)
    for pairs in parts:
        read, off = [0, 0], [0, 0]
        for first, second, days in pairs:
            before, after = values[first], values[second]
            if before is not None and after is not None:
                near = 1 if days < unit else 0
                read[near] += 1
                off[near] += 1 if abs(after - before - days / unit) > most else 0
        if any(wrong > PACE_SPOILT + (1.0 - PACE_LEAST_SHARE) * of for wrong, of in zip(off, read)):
            return False
    return True


def _pace_share(pairs: "list[tuple[int, int, float, int]]", values: "list[float | None]", unit: float,
                step: float) -> float:
    """The share of the pairs a unit or more apart on which a number's change is the time between the dates, off by less
    than a step, as the two roundings of one count of time always are (so exactly one after exactly one unit: a number that
    stays as it is keeps no pace with yearly visits); 0 where it is less than asked on the nearer pairs, or fewer than
    `PACE_LEAST_PEOPLE` persons hold one. Left as soon as more pairs are off than all of them together may be, so that the
    answer is the one of every pair, in whatever order the patients stand in the file."""
    apart = held = near = near_held = 0
    spare = (1.0 - PACE_LEAST_SHARE) * len(pairs)
    persons: "set[int]" = set()
    most = max(step - 1e-6, 1e-6)
    for first, second, days, person in pairs:
        before, after = values[first], values[second]
        if before is None or after is None:
            continue
        time = days / unit
        fits = abs(after - before - time) <= most
        if time >= 1.0:
            apart += 1
            held += 1 if fits else 0
            if fits and len(persons) < PACE_LEAST_PEOPLE:
                persons |= {person}
        else:
            near += 1
            near_held += 1 if fits else 0
        if apart - held > spare or near - near_held > spare:
            return 0.0
    if len(persons) < PACE_LEAST_PEOPLE or near_held < PACE_LEAST_SHARE * near:
        return 0.0
    return held / apart


def _of_the_calendar(lines: "list[_PaceLine]", values: "list[float | None]", unit: float, step: float) -> bool:
    """Whether a number is read off the date itself (the year of a visit): it stands as far from it on the rows of every
    person, within a step on 98 rows in 100."""
    apart = sorted([value - day / unit for value, day in [
        (values[place], day) for line in lines for place, day in zip(line.places, line.days)] if value is not None])
    return bool(apart) and apart[int(0.99 * (len(apart) - 1))] - apart[int(0.01 * (len(apart) - 1))] <= step + 1e-6


def followers_of(paces: "list[dict[str, object]]", long_numbers: "list[str]", sources: "list[TieSource]", rows: int,
                 once: "typing.Collection[str]" = ()) -> "list[dict[str, object]]":
    """The columns of `sources` read off a number of the row in its order (`_follows`), the age group off the age: off the
    numbers of `paces` (`paces_of`) and the ``long_numbers`` of the durations, the one of most values first; one read off
    another tells no column of its own, and one counted from the patient's first row is read off none, for it is written
    from the dates. Each `{"column", "by"}` with how it follows. ``once`` names the columns hardly any patient holds a value
    of twice (a visit's number, the name of a planned visit): dealt again one would stand twice in a patient, so it comes
    back as `once` beside each number it is read off, and those numbers are left (`paces_alone`). All read on the same
    `rows` rows, a column of two words or more that does not follow on `LONG_TIE_GLANCE` of them on no more."""
    tellers = [_word(pace["column"]) for pace in paces] + long_numbers
    counted = {_word(pace["column"]) for pace in paces if "start" in pace}
    looked = _spread_places(rows, LONG_TIE_ROWS)
    glance = _spread_places(len(looked), LONG_TIE_GLANCE)
    source_of = {source.name: source for source in sources}
    keys = {name: _source_values(source_of[name], looked) for name in tellers if name in source_of}
    turn = [name for _count, _at, name in sorted([(-len(set(keys[name])), at, name) for at, name in enumerate(keys)])]
    leads: "list[str]" = []
    out: "list[dict[str, object]]" = []
    for name in turn + [source.name for source in sources if source.name not in keys]:
        words = _long_words(source_of[name], looked) if leads else []
        few = [words[at] for at in glance] if leads else []
        for by in leads if name not in counted else []:
            if len(set(few)) > 1 and _follows([keys[by][at] for at in glance], source_of[name], few) is None:
                continue
            how = _follows(keys[by], source_of[name], words)
            if how is not None and name in once and name not in keys:
                out += [{"column": name, "by": by, "once": True}]
            elif how is not None:
                out += [{"column": name, "by": by, **how}]
                break
        else:
            leads += [name] if name in keys else []
    return out


def _follows(keys: "list[float | None]", source: TieSource, said: "list[str]") -> "dict[str, object] | None":
    """How a column, `said` its words, stands in the order of a number beside it: a label's words in that order (`words`,
    those the relations zone holds), or whether a number falls with it (`down`). None unless its cells dealt again in the
    order of the number, the rows of one number in the column's own, stand where they stood on `FOLLOW_LEAST_SHARE` of the
    rows, and on nine tenths of those that do not hold its commonest word."""
    kept = set([_bare(level) for level in source.levels])
    read = [(key, word) for key, word in zip(keys, said) if key is not None and word]
    held = [(key, word) for key, word in read if source.kind == "number" or word in kept]
    counts: "dict[str, int]" = {}
    sums: "dict[str, float]" = {}
    for key, word in held:
        counts[word] = (counts[word] if word in counts else 0) + 1
        sums[word] = (sums[word] if word in sums else 0.0) + key
    if len(counts) < 2 or len(held) < FOLLOW_LEAST_SHARE * len(read):
        return None
    words = [word for _mean, word in sorted([(sums[word] / counts[word], word) for word in counts])]
    how: "dict[str, object]" = {"words": words}
    if source.kind == "number":
        down = float(words[0]) > float(words[len(words) - 1])
        words = [word for _value, word in sorted([(-float(word) if down else float(word), word) for word in words])]
        how = {"down": down}
    rank = {word: at for at, word in enumerate(words)}
    dealt = sorted([(key, rank[word]) for key, word in held])
    apart = sum([1 for (_key, now), then in zip(dealt, sorted([rank[word] for _key, word in held])) if now != then])
    if apart > (1.0 - FOLLOW_LEAST_SHARE) * len(held) or 10 * apart > len(held) - max([counts[word] for word in counts]):
        return None
    return how


def paces_alone(paces: "list[dict[str, object]]", followers: "list[dict[str, object]]", sources: "list[TieSource]",
                rows: int) -> "list[dict[str, object]]":
    """The rules of `paces` (`paces_of`) whose number is not one of the `followers` (`followers_of`) of another, and neither
    tells a column of the row out of its order, or one that stands `once` a patient, nor is read off a number that is no
    pace: those are left as the steps before draw them. `sources` the row's columns, all read on the same `rows` rows."""
    follow = {_word(rule["column"]) for rule in followers if "once" not in rule}
    kept = follow | {_word(rule["by"]) for rule in followers if "once" in rule}
    own = {_word(pace["column"]) for pace in paces}
    out: "list[dict[str, object]]" = []
    looked = _spread_places(rows, LONG_TIE_ROWS)
    for pace in paces:
        these = [source for source in sources if source.name == pace["column"]]
        if _word(pace["column"]) in kept or not these or _tells(
                _source_values(these[0], looked), looked, sources, follow | own):
            continue
        if not any(_tells(_source_values(other, looked), looked, these, set())
                   for other in sources if other.kind == "number" and other.name not in own):
            out += [pace]
    return out


def _counts_visits(lines: "list[_PaceLine]", values: "list[float | None]") -> bool:
    """Whether a number goes up by one from each row, or from each day, of a person to the next, whatever the time between
    them, on `PACE_COUNTS_ROWS` of the persons read whole."""
    read = held = 0
    for line in lines:
        numbers = [value for value in [values[place] for place in line.places] if value is not None]
        if not line.whole or len(numbers) < 2 or len(numbers) < len(line.places):
            continue
        by_row = sorted(zip(line.days, numbers))
        by_day = sorted(set(by_row))
        read += 1
        held += 1 if any(len(one) > 1 and all(b[1] - a[1] == 1.0 for a, b in zip(one, one[1:]))
                         for one in (by_row, by_day)) else 0
    return read > 0 and held >= PACE_COUNTS_ROWS * read


def _pace_start(lines: "list[_PaceLine]", values: "list[float | None]", unit: float, places: int) -> str:
    """How a number every person begins at one value of is rounded: each later row holds the first one's number and the time
    since then, rounded so, on `PACE_LEAST_SHARE` of the rows of the persons read whole; "" where no rounding does."""
    read: "list[tuple[float, float]]" = []
    for line in lines:
        begin = values[line.places[0]] if line.whole else None
        for place, day in zip(line.places[1:], line.days[1:]) if begin is not None else ():
            now = values[place]
            if now is not None and begin is not None:
                read += [(now - begin, (day - line.days[0]) / unit)]
    for mode in ("floor", "round", "ceil"):
        if read and sum([1 for change, time in read if _held_as(change, time, mode, places, 0)]) >= PACE_LEAST_SHARE * len(read):
            return mode
    return ""


def _pace_begin(lines: "list[_PaceLine]", values: "list[float | None]", fewest: int) -> "list[float]":
    """The numbers of the first rows of the persons of `fewest` rows or more read whole, in their order, as the means of at
    most `PACE_BLOCKS` blocks of `PACE_LEAST_PEOPLE` persons or more, where they stand closer together than half of what
    every row's do (from the twentieth part of each to the last): a number counted from a day near the first row. [] else
    (an age, the years since a diagnosis long ago)."""
    firsts = [values[line.places[0]] for line in lines if line.whole and len(line.places) >= fewest]
    began = sorted([value for value in firsts if value is not None])
    every = sorted([value for value in [values[place] for line in lines for place in line.places] if value is not None])
    blocks = min(PACE_BLOCKS, len(began) // PACE_LEAST_PEOPLE)
    if blocks < 1:
        return []
    near, far = [read[int(0.95 * (len(read) - 1))] - read[int(0.05 * (len(read) - 1))] for read in (began, every)]
    if 2.0 * near >= far:
        return []
    cuts = [len(began) * at // blocks for at in range(blocks + 1)]
    return [math.fsum(began[cuts[at]:cuts[at + 1]]) / (cuts[at + 1] - cuts[at]) for at in range(blocks)]


def pace_columns(zone: "dict[str, object]", own: "typing.Collection[str]" = ()) -> "list[str]":
    """The columns `paces_written` reads or writes beside the dates: the numbers the zone's paces name, those a long
    duration counts from or to one of ``own``, the dates of the patient, and the columns read off a number with the
    numbers they are read off. [] for a zone without any."""
    found = _object(zone)
    if not PACES_HELD:
        return []
    rules = [_object(rule) for rule in typing.cast("list[object]", found["durations"])] if "durations" in found else []
    counted = [_word(rule["column"]) for rule in rules if is_long(rule) and (
        _word(rule["start"]) in own) != (_word(rule["end"]) in own)]
    paces = [_object(rule) for rule in typing.cast("list[object]", found["paces"])] if "paces" in found else []
    followers = [_object(rule) for rule in typing.cast("list[object]", found["followers"])] if "followers" in found else []
    out: "list[str]" = []
    for name in counted + [_word(rule["column"]) for rule in paces] + [
            _word(rule[key]) for rule in followers for key in ("by", "column")]:
        if name not in out:
            out += [name]
    return out


def paces_written(zone: "dict[str, object]", own: "typing.Collection[str]", cells: "dict[str, list[str]]",
                  people: "list[int]", count: int, seed: int, topped: "typing.Collection[str]" = (),
                  windows: "dict[str, tuple[int, int]] | None" = None,
                  holes: "dict[str, tuple[str, ...]] | None" = None) -> "dict[str, list[str]]":
    """The twin's numbers that keep pace with a patient's dates (the comment above), the dates of the patient (``own``)
    placed by one, and the columns read off a number; only the columns that change.

    `cells` holds the columns `pace_columns` names and every date the zone draws, `people` each row's patient, a number
    under `count`; ``topped`` names the numbers the description top-codes, whose highest number is the top code;
    ``windows`` and ``holes`` as `durations_held` reads them. A column missing from `cells` is left. Same inputs, same
    cells. Raises DatesError on a damaged zone."""
    found = _object(zone)
    _versioned(found)
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    original: "dict[str, tuple[list[int], list[int]]]" = {}
    out: "dict[str, list[str]]" = {}
    if not pace_columns(found, own):
        return out
    rows_of: "list[list[int]]" = [[] for _person in range(count)]
    for row, person in enumerate(people):
        rows_of[person] += [row]
    offsets = _dates_beside(found, order, cells, holes, original)
    y = _Yield(entries, {}, _orders_read(found), dict(original), original, _rooms(entries, list(original), windows), set(), (),
               (), [])
    rules = [_object(rule) for rule in typing.cast("list[object]", found["durations"])] if "durations" in found else []
    counted = [_long_read(rule) for rule in rules if is_long(rule)]
    settled: "set[str]" = set()
    counted = [rule for rule in counted if (rule.first in own) != (rule.second in own)]
    for rule in counted:
        if rule.column not in cells or rule.first not in original or rule.second not in original:
            continue
        values = [_plain_value(cell) for cell in cells[rule.column]]
        numbers = [value for value in values if value is not None]
        ends = (min(numbers), max(numbers), rule.column in topped) if numbers else (0.0, 0.0, False)
        state = _stream(seed, rule.column, "pace")
        parts = [_uniform(state) for _person in range(count)]
        placed = rule.first if rule.first in own else rule.second
        week = _week_held(original[placed], offsets[placed] if placed in offsets else [])
        told: "dict[int, tuple[float, float]]" = {}
        for person, line in enumerate(_dated_lines(original[rule.second if rule.first in own else rule.first], rows_of)):
            held = [row for row in line if values[row] is not None]
            of_person = _counted_from(y, rule, own, rows_of[person], held, values, ends, parts[person], settled, week, offsets)
            for row in held:
                drawn = _uniform(state) if rule.share < PER else 0.0
                if row in of_person and drawn * PER < rule.share:
                    told[row] = of_person[row]
        # ...a date one number has placed is moved by no other.
        settled = settled | ({rule.first, rule.second} & set(own))
        written = _numbers_written(told, values, cells[rule.column], rule.places, ends)
        if written != cells[rule.column]:
            out[rule.column] = written
    followers = [_object(entry) for entry in typing.cast("list[object]", found["followers"] if "followers" in found else [])]
    for entry in typing.cast("list[object]", found["paces"] if "paces" in found else []):
        pace = _object(entry)
        name, date = _word(pace["column"]), _word(pace["date"])
        if name not in cells or date not in original or name in [rule.column for rule in counted]:
            continue
        values = [_plain_value(cell) for cell in cells[name]]
        # ...the days as they are written, as `_pace_lines` read them.
        days, ticks = original[date]
        if date in offsets:
            days = [day if day == _ABSENT else _wall_day(day, tick, offset)
                    for day, tick, offset in zip(days, ticks, offsets[date])]
        lines = _dated_lines((days, ticks), rows_of)
        if "start" in pace:
            numbers = [value for value in values if value is not None]
            ends = (min(numbers), max(numbers), name in topped) if numbers else (0.0, 0.0, False)
            written = _numbers_written(_pace_counted(pace, days, lines, rows_of, values, ends), values,
                                       cells[name], int(typing.cast(int, pace["places"])), ends)
        else:
            state = _stream(seed, name, "pace")
            taken = _pace_dealt(pace, days, lines, rows_of, values, name in topped,
                                [_uniform(state) for _person in range(count)])
            written = [cells[name][taken[row]] if row in taken else cell for row, cell in enumerate(cells[name])]
        if written != cells[name]:
            out[name] = written
    for follower in followers:
        name, by = _word(follower["column"]), _word(follower["by"])
        if name in cells and by in cells:
            written = _followers_dealt(follower, [_plain_value(cell) for cell in (out[by] if by in out else cells[by])], cells[name])
            if written != cells[name]:
                out[name] = written
    for name in own:
        if name in original and y.current[name] is not original[name] and y.current[name] != original[name]:
            out[name] = cells_of_moments(found, name, y.current[name], cells[name], seed,
                                         holes[name] if holes and name in holes else ())
    return out


def _dates_beside(found: "dict[str, object]", order: "list[str]", cells: "dict[str, list[str]]",
                  holes: "dict[str, tuple[str, ...]] | None",
                  original: "dict[str, tuple[list[int], list[int]]]") -> "dict[str, list[int]]":
    """The days and ticks of every date of the zone that `cells` holds, put in ``original``; returns the offsets from UTC
    of each that writes some."""
    offsets: "dict[str, list[int]]" = {}
    for name in order:
        if name in cells:
            original[name] = moments_of_column(found, name, cells[name], holes[name] if holes and name in holes else ())
            written_beside = _offsets_shown(found, name, cells[name], original[name][0])
            if written_beside:
                offsets[name] = written_beside
    return offsets


# -- THE ROWS OF A PATIENT IN THE ORDER OF ITS NUMBER (version 0.1.1, plan P4-D752) ------------------------------------
#
# WHAT WAS LOST. `paces_written` writes an age in months from the birth and the date of the visit, and all else on the row
# stays as it was drawn, beside the age it was drawn with. On an invented growth clinic (24,856 visits of 3,300 children)
# the draw gave the later of two visits the higher age on 508 pairs of 1,000 (997 real), so 56 ages of 100 were written
# anew while the weight, the length and the feeding of the row kept the old one's: after the first birthday a month of age
# was worth 0.07 kg (0.22 real, and in version 0.1.0), and the ages themselves grew (15.1 months on average, 12.3 real).
#
# WHAT IS DONE. Where a number counts from a date of the patient, or to it, on nearly every row, and moves inside the
# patients (`PACE_INSIDE` of its spread or more; a woman's age in years moves between them), the rows of a patient take
# their contents in the order of the number, the patient's date is placed by the middle one, and each row's date by its
# own number: the number stays, and with it all that was drawn beside it. A date that finds no place stays where it is,
# and `paces_written` writes that number from it as before. The courses of the trajectories zone deal no number and no
# yes/no there: a course is a slope and a bend in time, and how a child grows is neither (a month of age after the first
# birthday came to 0.12 kg by the courses, 0.23 real, 0.24 as drawn). `cli._number_rows_go_by` says in which tables.
NUMBERS_FIRST = True
PACE_INSIDE = 0.25
PACE_NEARLY_EVERY = 950_000


def _moves_inside(values: "list[float | None]", rows_of: "list[list[int]]") -> float:
    """The share of a number's spread that lies inside the patients."""
    seen = [value for value in values if value is not None]
    middle = math.fsum(seen) / len(seen) if seen else 0.0
    whole = math.fsum([(value - middle) * (value - middle) for value in seen])
    inside: "list[float]" = []
    for rows in rows_of:
        held = [value for value in [values[row] for row in rows] if value is not None]
        own = math.fsum(held) / len(held) if held else 0.0
        inside += [math.fsum([(value - own) * (value - own) for value in held])]
    return math.fsum(inside) / whole if whole > 0.0 else 0.0


def _stay_with_their_date(found: "dict[str, object]", own: "typing.Collection[str]") -> "list[str]":
    """The columns that belong to the date of a row, whatever its contents: every date, each number the days between two of
    the row's dates give, and each that rises with one."""
    out = [_word(name) for name in typing.cast("list[object]", found["order"])]
    for rule in [_object(each) for each in typing.cast("list[object]", found["durations"] if "durations" in found else [])]:
        if _word(rule["start"]) not in own and _word(rule["end"]) not in own:
            out += [_word(rule["column"])]
    out += [_word(_object(each)["column"]) for each in typing.cast("list[object]", found["paces"] if "paces" in found else [])]
    return out


def _counted_from_the_patients(found: "dict[str, object]", own: "typing.Collection[str]", cells: "dict[str, list[str]]",
                               topped: "typing.Collection[str]") -> "list[_Long]":
    """The numbers of the zone that count from a date of the patient (one of ``own``), or to it, on nearly every row
    (`PACE_NEARLY_EVERY`), where `cells` holds them and both dates."""
    if not NUMBERS_FIRST or not PACES_HELD or "durations" not in found:
        return []
    still = _handed(found)
    rules = [_long_read(rule) for rule in [_object(each) for each in typing.cast("list[object]", found["durations"])]
             if is_long(rule)]
    return [rule for rule in rules if (rule.first in own) != (rule.second in own) and rule.share >= PACE_NEARLY_EVERY
            and rule.column in cells and rule.column not in topped and rule.first in cells and rule.second in cells
            and rule.first not in still and rule.second not in still]


def number_rows_go_by(zone: "dict[str, object]", own: "typing.Collection[str]", cells: "dict[str, list[str]]",
                      people: "list[int]", count: int, topped: "typing.Collection[str]" = ()) -> str:
    """The number that counts from a date of the patient and moves inside the patients (`PACE_INSIDE`), whose order their
    rows take (the comment above); '' in every other table. The arguments as `paces_written` reads them. Raises DatesError
    on a damaged zone."""
    found = _object(zone)
    _versioned(found)
    rules = _counted_from_the_patients(found, own, cells, topped)
    if not rules:
        return ""
    rows_of: "list[list[int]]" = [[] for _person in range(count)]
    for row, person in enumerate(people):
        rows_of[person] += [row]
    for rule in rules:
        if _moves_inside([_plain_value(cell) for cell in cells[rule.column]], rows_of) >= PACE_INSIDE:
            return rule.column
    return ""


def rows_by_number(zone: "dict[str, object]", own: "typing.Collection[str]", column: str, cells: "dict[str, list[str]]",
                   people: "list[int]", count: int, seed: int, topped: "typing.Collection[str]" = (),
                   windows: "dict[str, tuple[int, int]] | None" = None,
                   holes: "dict[str, tuple[str, ...]] | None" = None,
                   ) -> "tuple[list[int], list[str], dict[str, list[str]]] | None":
    """For a twin whose rows go by the number ``column`` (`number_rows_go_by`): the row whose contents each row takes, the
    columns that stay with their row's date all the same, and the dates moved, their cells; None where nothing can be
    placed. The arguments as `paces_written` reads them. Same inputs, same answer. Raises DatesError on a damaged zone."""
    found = _object(zone)
    _versioned(found)
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    rules = [rule for rule in _counted_from_the_patients(found, own, cells, topped) if rule.column == column]
    if not rules:
        return None
    rows_of: "list[list[int]]" = [[] for _person in range(count)]
    for row, person in enumerate(people):
        rows_of[person] += [row]
    original: "dict[str, tuple[list[int], list[int]]]" = {}
    offsets = _dates_beside(found, order, cells, holes, original)
    rule = rules[0]
    values = [_plain_value(cell) for cell in cells[rule.column]]
    placed, dated = (rule.first, rule.second) if rule.first in own else (rule.second, rule.first)
    takes = [row for row in range(len(people))]
    lines: "list[list[int]]" = []
    for line in _dated_lines(original[dated], rows_of):
        held = [row for row in line if original[placed][0][row] != _ABSENT and values[row] is not None]
        ranked = [row for _value, _at, row in sorted([(value if placed == rule.first else -value, at, row) for at, row, value in [
            (at, row, values[row]) for at, row in enumerate(held)] if value is not None])]
        for row, other in zip(held, ranked):
            takes[row] = other
        lines += [held]
    y = _Yield(entries, _chains_of(entries, order)[1], _orders_read(found), dict(original), original,
               _rooms(entries, list(original), windows), set(), (), (), [])
    whose = _Placing(rule, y, offsets, placed, dated, [], [], [], [], [], {},
                     {placed: _week_held(original[placed], offsets[placed] if placed in offsets else [])})
    visit = _long_placing(rule, dated, y, offsets, [cells[rule.column][other] for other in takes], len(people),
                          frozenset([placed]))
    if visit is None:
        return None
    state = _stream(seed, rule.column, "rows by number")
    for person, held in enumerate(lines):
        draws = [_uniform(state) for _row in held]
        if held:
            _patient_placed(whose, visit, rows_of[person], held, [values[takes[row]] or 0.0 for row in held], draws)
    moved = {name: cells_of_moments(found, name, y.current[name], cells[name], seed,
                                    holes[name] if holes and name in holes else ())
             for name in order if name in original and y.current[name] is not original[name]
             and y.current[name] != original[name]}
    return takes, [name for name in _stay_with_their_date(found, own) if name != rule.column], moved


def _patient_placed(whose: _Placing, visit: _Placing, rows: "list[int]", held: "list[int]", numbers: "list[float]",
                    draws: "list[float]") -> None:
    """A patient's own date moved on all its `rows` to where the number of the middle row of `held` puts it, and as much
    further as the days of the rows' date ask for the other numbers; then the date of each row of `held` placed by its
    number. A row that finds no place keeps its date, and a patient whose own date finds none keeps them all."""
    y, placed, dated = whose.y, whose.mover, visit.mover
    middle = len(held) // 2
    span = _long_shifts(whose, held[middle], numbers[middle])
    if span is None:
        return
    day, tick = y.current[placed][0][held[0]], y.current[placed][1][held[0]]
    offset = whose.offsets[placed][held[0]] if placed in whose.offsets else 0
    first = _long_day(whose, _wall_day(day, tick, offset), span[0], span[1], draws[0])
    shift = first if first is not None else _in_its_week(
        whose, placed, held[0], day + (span[0] + span[1]) // 2, day + span[0] - WEEK, day + span[1] + WEEK) - day
    late, early = 0, 0
    for row, number in zip(held, numbers):
        # ...the days its number would put the row's date on, once the patient's has moved.
        moves = _long_shifts(visit, row, number)
        if moves is not None:
            at = y.current[dated][0][row] + shift
            late = max(late, at + moves[0] - y.rooms[dated][1])
            early = max(early, y.rooms[dated][0] - at - moves[1])
    further = -late if late else early
    if whose.weeks[placed] and further % WEEK:
        further = WEEK * (further // WEEK if further < 0 else further // WEEK + 1)
    shift += further
    goes = [dated] + visit.along
    low, high = y.rooms[placed][0] - day, y.rooms[placed][1] - day
    for one, other, by_day in y.pairs:
        for row in rows if placed in (one, other) and one in y.current and other in y.current else []:
            a, b = (y.current[one][0][row], y.current[one][1][row]), (y.current[other][0][row], y.current[other][1][row])
            if a[0] == _ABSENT or b[0] == _ABSENT or (other if one == placed else one) in goes:
                continue
            if one == placed:
                high = min(high, _most_shift(a, b, by_day, False))
            else:
                low = max(low, _least_shift(a, b, by_day, False))
    if (late and early) or not low <= shift <= high:
        return
    for row in rows if shift else []:
        _group_shifted(y, [placed], False, row, shift, [])
    for row, number, u in zip(held, numbers, draws):
        undo: "list[tuple[str, int, int]]" = []
        if not _long_row(visit, row, number, 0, u, undo):
            _undone(y, undo, row)


def _numbers_written(told: "dict[int, tuple[float, float]]", values: "list[float | None]", cells: "list[str]", places: int,
                     ends: "tuple[float, float, bool]") -> "list[str]":
    """A column with the numbers ``told`` on some of its rows, each beside the time it was counted from, in as many
    noughts and as many different numbers as its `values` have: where the dates give a few more or fewer, single rows
    stand one step of the last decimal off, those whose time is nearest to that step first, and the soonest rows at
    nought where noughts are wanting. A row whose time is under nought stays, and no number leaves the column's
    ``ends``."""
    scale = float(10 ** places)
    room = round(ends[0] * scale), round(ends[1] * scale) - (1 if ends[2] else 0)
    now = [None if value is None else round((told[row][0] if row in told else value) * scale) for row, value in enumerate(values)]
    count: "dict[int, int]" = {}
    for number in now:
        if number is not None:
            count[number] = (count[number] if number in count else 0) + 1
    free: "dict[int, list[tuple[float, int]]]" = {}
    for time, row in sorted([(told[row][1], row) for row in told if told[row][1] >= 0.0]):
        number = now[row]
        if number is not None and number in free:
            free[number] += [(time, row)]
        elif number is not None:
            free[number] = [(time, row)]
    noughts = sum([1 for value in values if value == 0.0])
    if 0 in count and count[0] > noughts:
        _stepped(now, count, free, 0, 1, count[0] - noughts, room)
    for number in sorted([number for number in free if number > 0]) if 0 in count else []:
        if count[0] >= noughts:
            break
        _stepped(now, count, free, number, -number, noughts - count[0], room)
    wanted = len(set([round(value * scale) for value in values if value is not None]))
    held = len([number for number in count if count[number]])
    for number in sorted(count, reverse=True):
        for step in (1, -1):
            other = count[number + step] if number + step in count else 0
            more = held < wanted and count[number] > 1 and not other
            if (number and number + step and (more or (held > wanted and count[number] == 1 and other))
                    and _stepped(now, count, free, number, step, 1, room)):
                held += 1 if more else -1
                break
    least, most = _figures_after(cells)
    return [_figures_written(number, places, least, most) if number is not None and row in told else cells[row]
            for row, number in enumerate(now)]


def _stepped(now: "list[int | None]", count: "dict[int, int]", free: "dict[int, list[tuple[float, int]]]", number: int,
             step: int, many: int, room: "tuple[int, int]") -> bool:
    """Whether some rows of a number took the one `step` beside it, up to `many` of those `free` to: the latest of its
    times for a step up, the first for one down. In `now` and `count`; False where none is free or the step leaves the
    `room`."""
    rows = free[number] if number in free else []
    if not rows or not room[0] <= number + step <= room[1]:
        return False
    cut = max(0, len(rows) - many) if step > 0 else min(many, len(rows))
    taken, free[number] = (rows[cut:], rows[:cut]) if step > 0 else (rows[:cut], rows[cut:])
    for _time, row in taken:
        now[row] = number + step
    count[number] -= len(taken)
    count[number + step] = (count[number + step] if number + step in count else 0) + len(taken)
    return True


def _offsets_shown(found: "dict[str, object]", name: str, cells: "list[str]", days: "list[int]") -> "list[int]":
    """The offset from UTC each dated cell of a column writes, in seconds east; [] where none writes one but nought. Only a
    cell with a clock and a sign after its date is read again."""
    entry = _object(_object(_object(found["columns"])[name])["reading"])
    reading = Reading(_word(entry["kind"]), _word(entry["member"]))
    out = [0] * len(cells)
    for row, cell in enumerate(cells):
        if ":" in cell and ("+" in cell or "-" in cell[10:]) and days[row] != _ABSENT:
            wall = _wall_of(cell, reading)
            out[row] = wall[2] if wall is not None else 0
    return _shared_numbers(out) if any(out) else []


def _dated_lines(moments: "tuple[list[int], list[int]]", rows_of: "list[list[int]]") -> "list[list[int]]":
    """Each patient's rows that hold a date, in its order."""
    days, ticks = moments
    return [[row for _day, _tick, row in sorted([(days[row], ticks[row], row) for row in rows if days[row] != _ABSENT])]
            for rows in rows_of]


def _within_ends(numbers: "list[float]", ends: "tuple[float, float, bool]") -> bool:
    """Whether numbers stay inside a column's ends and, where it is top-coded, under its top code."""
    return min(numbers) >= ends[0] and (max(numbers) < ends[1] if ends[2] else max(numbers) <= ends[1])


def _begun(begin: "list[float]", fewest: int, days: "list[int]", lines: "list[list[int]]", values: "list[float | None]",
           parts: "list[float]", unit: float) -> "dict[int, float]":
    """The number each patient of `fewest` dated rows or more begins at, where the zone keeps the first rows' numbers
    (`begin`, `_pace_begin`): those numbers dealt to the patients in the order of their own (the middle one of a
    patient's, the time since its first row taken off). {} without them."""
    if not begin:
        return {}
    order: "list[tuple[float, float, int]]" = []
    for person, line in enumerate(lines):
        levels = sorted([value - (days[row] - days[line[0]]) / unit for row, value in [(row, values[row]) for row in line]
                         if value is not None])
        if levels and len(line) >= fewest:
            order += [(levels[len(levels) // 2], parts[person], person)]
    out: "dict[int, float]" = {}
    for rank, (_level, _part, person) in enumerate(sorted(order)):
        at = min(max((rank + 0.5) / len(order) * len(begin) - 0.5, 0.0), float(len(begin) - 1))
        low = min(int(at), len(begin) - 1)
        out[person] = begin[low] + (at - low) * (begin[min(low + 1, len(begin) - 1)] - begin[low])
    return out


def _pace_dealt(pace: "dict[str, object]", days: "list[int]", lines: "list[list[int]]", rows_of: "list[list[int]]",
                values: "list[float | None]", topped: bool, parts: "list[float]") -> "dict[int, int]":
    """The row whose number each row of a patient takes so that the numbers rise by the time between the patient's dated rows
    `lines` (the comment above): the numbers of those rows dealt again between them, lowest first, in the order of each
    patient's level and the time since its first row; the level set again after each deal from the numbers it gave the
    patient, `PACE_DEALS` times at most, the deal kept that leaves the fewest pairs of rows out of pace. Once, by the time
    alone, where every patient begins at one number, which the first rows then hold. In play are the patients of two
    rows or more, those of one too where they begin where the others do (`fewest`), but for those who hold the top code
    of a column that is ``topped``."""
    unit = {called: ticks for called, ticks in _PACE_UNITS}[_word(pace["unit"])] / DAY_TICKS
    step = 1.0 / float(10 ** int(typing.cast(int, pace["places"])))
    begin = [float(typing.cast(float, each)) for each in typing.cast("list[object]", pace["begin"])] if "begin" in pace else []
    alike = bool(begin) and begin[0] == begin[len(begin) - 1]
    fewest = int(typing.cast(int, pace["fewest"])) if begin and "fewest" in pace else 2
    begun = _begun(begin, fewest, days, lines, values, parts, unit)
    top = max([value for value in values if value is not None] + [0.0]) if topped else None
    level, before, since = [0.0] * len(lines), [0.0] * len(lines), [0.0] * len(values)
    play: "list[tuple[int, list[int]]]" = []
    for person, line in enumerate(lines):
        held = [row for row in line if values[row] is not None]
        if len(held) < fewest or (top is not None and [row for row in rows_of[person] if values[row] == top]):
            continue
        play += [(person, held)]
        for row in held:
            since[row] = (days[row] - days[line[0]]) / unit
        own = sorted([value - since[row] for row, value in [(row, values[row]) for row in held] if value is not None])
        level[person] = (begun[person] if person in begun else own[len(own) // 2]) + (0.0 if alike else parts[person] * step)
        before[person] = level[person]
    pool = sorted([(value, row) for _person, held in play for row, value in [(row, values[row]) for row in held]
                   if value is not None])
    given = [0.0] * len(values)
    best: "list[int]" = []
    least = -1
    for _deal in range(1 if alike else PACE_DEALS):
        order = [row for _score, row in sorted([(level[person] + since[row], row) for person, held in play for row in held])]
        for at, row in enumerate(order):
            given[row] = pool[at][0]
        pairs = apart = 0
        for person, held in play:
            told = [given[row] - since[row] for row in held]
            pairs += len(told) - 1
            apart += sum([1 for a, b in zip(told, told[1:]) if abs(b - a) > step + 1e-9])
            move = PACE_MOVE * (math.fsum(told) / len(told) + step / 2.0 - level[person]) + PACE_CARRY * (level[person] - before[person])
            before[person] = level[person]
            level[person] += move
        if least < 0 or apart < least:
            best, least = order, apart
        if apart <= (1.0 - PACE_NEAR) * pairs:
            break
    return {row: source for row, (_value, source) in zip(best, pool)}


def _pace_counted(pace: "dict[str, object]", days: "list[int]", lines: "list[list[int]]", rows_of: "list[list[int]]",
                  values: "list[float | None]", ends: "tuple[float, float, bool]") -> "dict[int, tuple[float, float]]":
    """The number of each dated row of the patients, counted from the patient's first row, at which every patient holds one
    number, each with the time since then (the first row itself with one under nought: `_numbers_written` leaves it). A
    patient whose row without a date holds that number began before its first dated row, which then stands where the
    middle one of its numbers puts it, the time taken off. None for a patient who holds the top code or whose numbers
    would leave the column's ends."""
    unit = {called: ticks for called, ticks in _PACE_UNITS}[_word(pace["unit"])] / DAY_TICKS
    places = int(typing.cast(int, pace["places"]))
    begin = float(typing.cast(float, typing.cast("list[object]", pace["begin"])[0]))
    rule = _Long("", "", "", "", 1, "", _word(pace["start"]), places, 0, PER)
    out: "dict[int, tuple[float, float]]" = {}
    for person, line in enumerate(lines):
        own = {row: value for row, value in [(row, values[row]) for row in rows_of[person]] if value is not None}
        held = [row for row in line if row in own]
        if len(held) < int(typing.cast(int, pace["fewest"])) or (ends[2] and ends[1] in [own[row] for row in own]):
            continue
        since = [(days[row] - days[line[0]]) / unit for row in held]
        stands, dated = begin, set(line)
        if [row for row in own if row not in dated and own[row] <= begin]:
            stands = max(begin, round(sorted([own[row] - time for row, time in zip(held, since)])[len(held) // 2], places))
        numbers = [stands + _long_number(rule, time) for time in since]
        if _within_ends(numbers, ends):
            for row, number, time in zip(held, numbers, since):
                out[row] = number, time if row != line[0] else -1.0
    return out


def _followers_dealt(rule: "dict[str, object]", keys: "list[float | None]", cells: "list[str]") -> "list[str]":
    """The cells of a column read off a number of its row (`followers_of`) dealt again between the rows that hold both, in the
    order of the number, of one number the rows in the column's own order. A label's word the rule does not name stays."""
    rank = {_bare(_word(word)): at for at, word in enumerate(typing.cast("list[object]", rule["words"]))} if "words" in rule else {}
    falls = "down" in rule and rule["down"] is True
    held: "list[tuple[float, float, int]]" = []
    for row, key in enumerate(keys):
        if key is None:
            continue
        if "words" in rule:
            bare = _bare(cells[row])
            if bare in rank:
                held += [(key, float(rank[bare]), row)]
        else:
            value = _plain_value(cells[row])
            if value is not None:
                held += [(key, -value if falls else value, row)]
    out = list(cells)
    for (_key, _own, row), (_rank, source) in zip(sorted(held), sorted([(own, row) for _key, own, row in held])):
        out[row] = cells[source]
    return out


def _counted_from(y: _Yield, rule: _Long, own: "typing.Collection[str]", rows: "list[int]", held: "list[int]",
                  values: "list[float | None]", ends: "tuple[float, float, bool]", u: float, settled: "set[str]",
                  week: "tuple[int, ...]", offsets: "dict[str, list[int]]") -> "dict[int, tuple[float, float]]":
    """The numbers of a patient's rows `held` counted from the patient's own date (or to it) by a long rule, each with the
    time between the two, the date moved first on every one of the patient's `rows`, in `y.current`, where it gives no row
    its number and no other number has placed it (`settled`): to where the middle row's puts it, else the first's or the
    last's, inside its column's days and every order, and on a weekday its column holds, at most three days beside where
    the row puts it. None where no way stays inside the column's ends."""
    placed = rule.first if rule.first in own else rule.second
    held = [row for row in held if y.current[placed][0][row] != _ABSENT]
    if not held or (ends[2] and max([value for value in [values[row] for row in held] if value is not None]) >= ends[1]):
        return {}
    w = _Placing(rule, y, offsets, placed, rule.second if placed == rule.first else rule.first, [], [], [], [], [], {},
                 {placed: week})
    spans = {row: _long_shifts(w, row, value) for row, value in [(row, values[row]) for row in held] if value is not None}
    room, day = y.rooms[placed], y.current[placed][0][held[0]]
    low, high = room[0] - day, room[1] - day
    for first, second, by_day in y.pairs:
        if placed not in (first, second) or first not in y.current or second not in y.current:
            continue
        for row in rows:
            a, b = (y.current[first][0][row], y.current[first][1][row]), (y.current[second][0][row], y.current[second][1][row])
            if a[0] == _ABSENT or b[0] == _ABSENT:
                continue
            if first == placed:
                high = min(high, _most_shift(a, b, by_day, False))
            else:
                low = max(low, _least_shift(a, b, by_day, False))
    shifts = [0] if placed in settled or [row for row in spans if _holds_nought(spans[row])] else []
    tick, offset = y.current[placed][1][held[0]], offsets[placed][held[0]] if placed in offsets else 0
    for row in [held[len(held) // 2], held[0], held[len(held) - 1]] if not shifts else []:
        span = spans[row]
        if span is not None and max(span[0], low) <= min(span[1], high):
            begins, ends_at = max(span[0], low), min(span[1], high)
            moved = _long_day(w, _wall_day(day, tick, offset), begins, ends_at, u)
            if moved is None:
                # ...a day or two beside the row's stretch, on a weekday the column holds: the numbers are written from it.
                moved = _in_its_week(w, placed, held[0], day + (begins + ends_at) // 2, day + low, day + high) - day
                if not week[weekday(_wall_day(day + moved, tick, offset))]:
                    continue
            shifts += [moved]
    for shift in shifts:
        begin = day + shift, tick, offset
        told: "list[tuple[float, float]]" = []
        for row in held:
            other = (y.current[w.anchor][0][row], y.current[w.anchor][1][row],
                     offsets[w.anchor][row] if w.anchor in offsets else 0)
            ordered = (begin, other) if placed == rule.first else (other, begin)
            gap = _long_gap(rule.unit, rule.ticks, rule.basis, ordered[0], ordered[1], w.cache)
            told += [(_long_number(rule, gap), gap)]
        if _within_ends([number for number, _gap in told], ends):
            if shift:
                undo: "list[tuple[str, int, int]]" = []
                for row in rows:
                    _group_shifted(y, [placed], False, row, shift, undo)
            return {row: number for row, number in zip(held, told)}
    return {}


def _holds_nought(span: "tuple[int, int] | None") -> bool:
    return span is not None and span[0] <= 0 <= span[1]


# -- THE CLOCK LINKS (lane FIXI1, `CLOCKS_LINKED`): two clocked times of one day keep their real interval -------------


def clock_link_columns(zone: "dict[str, object]") -> "list[str]":
    """Every date column `clocks_linked` reads, in the zone's order: each linked column, its partners and bounds, every
    date chained after one of them, and every date an ordering of the real table ties to one of those, twice over (as
    `duration_columns` reads its dates), so the orders it holds again move each lifted date's chained dates with it and
    a twin's other date columns are never read; [] for a zone holding none (or with `CLOCKS_LINKED` off). Raises
    DatesError on a damaged zone."""
    found = _object(zone)
    if not CLOCKS_LINKED or "clock_links" not in found:
        return []
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    dated: "set[str]" = set()
    for name, partners, bounds, _apart in _clock_link_entries(found):
        dated = dated | {name} | set(partner for partner, _grid in partners) | set(other for other, _way in bounds)
    for _round in range(2):
        grew = True
        while grew:
            grew = False
            for name in order:
                if name not in dated and _chain_reference(entries, name) in dated:
                    dated = dated | {name}
                    grew = True
        for key in ("orders", "orders_near") if ORDERS_NEARLY else ("orders",):
            for pair in typing.cast("list[list[object]]", found[key]) if key in found else []:
                if isinstance(pair, list) and len(pair) == 2:
                    first, second = _word(pair[0]), _word(pair[1])
                    if first in dated or second in dated:
                        dated = dated | {first, second}
    return [name for name in order if name in dated]


def _link_drawn(grid: "list[int]", low: int, high: int, u: float) -> "int | None":
    """A gap of a link's quantile function inside [`low`, `high`] (ticks): one of its points there, drawn evenly by `u`
    (the function truncated to the stretch); None where no point lies inside it."""
    first = _below(grid, low - 1)
    last = _below(grid, high) - 1
    if first > last:
        return None
    return grid[first + min(last - first, int(u * (last - first + 1)))]


def _clock_link_entries(
        found: "dict[str, object]"
) -> "list[tuple[str, list[tuple[str, list[int]]], list[tuple[str, int]], _Clock | None]]":
    """The zone's clock links as (column, partners each with its grid, bounds, the clock of the days no partner shares
    or None), each checked (`clock_links`, `_clock_links`)."""
    listed = found["clock_links"]
    if not isinstance(listed, list):
        raise DatesError("The dates zone is damaged: its clock links are no list.")
    out: "list[tuple[str, list[tuple[str, list[int]]], list[tuple[str, int]], _Clock | None]]" = []
    for link in listed:
        if (not isinstance(link, list) or len(link) not in (3, 4) or not isinstance(link[1], list)
                or not isinstance(link[2], list)):
            raise DatesError("The dates zone is damaged: a clock link is no column, partners and bounds.")
        partners: "list[tuple[str, list[int]]]" = []
        for pair in link[1]:
            if not isinstance(pair, list) or len(pair) != 2:
                raise DatesError("The dates zone is damaged: a clock link's partner is no column and intervals.")
            grid = _numbers(pair[1])
            if not grid:
                raise DatesError("The dates zone is damaged: a clock link holds no intervals.")
            partners += [(_word(pair[0]), grid)]
        bounds: "list[tuple[str, int]]" = []
        for bound in link[2]:
            if not isinstance(bound, list) or len(bound) != 2 or bound[1] not in (1, -1):
                raise DatesError("The dates zone is damaged: a clock link's bound is no column and side.")
            bounds += [(_word(bound[0]), 1 if bound[1] == 1 else -1)]
        out += [(_word(link[0]), partners, bounds, _prepared_clock(link[3]) if len(link) == 4 else None)]
    return out


# ...ONE DRAW A DATE OF A PERSON, AND NO STORED DURATION FINER THAN A DAY BROKEN (the outside review of release 40m,
# items 6 and 7). Drawn row by row, a link split a date several rows share -- a stay's discharge written on each of its
# ten rows took ten times (1,000 patients of two stays of ten rows: every one of the 2,000 stays held several
# discharge times) -- and moved the time of a date a stored duration of hours, minutes or seconds measures, which the
# stored durations had placed just before (a stay counted in minutes from its admission: 5,504 of the 5,512 rows it
# held broken). Now the rows holding one date of a column for one person (`people`, each row's person; each row alone
# where none is given) take one link, drawn on the first of them inside the bounds of all; and a row a link would move
# so that the gap a stored
# duration finer than a day measures between two of its dates changes (`held_gaps`, start and end) keeps its times --
# with every row of its group, so the group keeps one date. Each link's draws are those of release 40m's lane FIXI1 on
# a table where no person holds one date of the column twice.


def _links_applied(zone: "dict[str, object]", moments: "dict[str, tuple[list[int], list[int]]]", seed: int,
                   exclude: "typing.Collection[str]" = (), people: "list[str] | None" = None,
                   held_gaps: "list[tuple[str, str]] | None" = None) -> None:
    """Each clock link of the zone held on `moments` (`CLOCKS_LINKED`), in place, as `clocks_linked` says: on a row
    where the column and one of its partners hold a clocked date of one day, the column's time is the partner's plus an
    interval of the partner's grid inside that day and on its side of its other bounds; the dates chained to it move
    with it. The rows holding one date of the column for one person (`people`; each row alone without it) take one time,
    drawn on the first of them inside the bounds of every one of them (`_link_groups`); a group whose move would
    change the gap between two dates of `held_gaps` on any of its rows keeps its times. A column `exclude` names, one
    the zone is handed (`_handed`) or one missing from `moments` is not moved. Raises DatesError on a damaged zone."""
    entries = _object(zone["columns"])
    order = [_word(each) for each in typing.cast("list[object]", zone["order"])]
    handed = _handed(zone)
    _heads, children = _chains_of(entries, order, handed)
    minute_scale: "dict[str, bool]" = {}
    for name in order:
        chain = _object(entries[name])["chain"]
        minute_scale[name] = isinstance(chain, dict) and chain["scale"] == "minute"
    gaps_held = [(first, second) for first, second in (held_gaps or []) if first in moments and second in moments]
    for name, partners, bounds, apart in _clock_link_entries(zone):
        held = [(partner, grid) for partner, grid in partners if partner in moments]
        if name in exclude or name in handed or name not in moments or not held:
            continue
        days, ticks = moments[name]
        column = _prepared_column(name, _object(entries[name]))
        minute_only = column.minute_only
        sides = [(other, moments[other], way) for other, way in bounds if other in moments]
        state = _stream(seed, name, "clock link")
        apart_state = _stream(seed, name, "clock apart")
        reference = _chain_reference(entries, name)
        moved_with = [name] + [child for child in _descendants(name, children) if child in moments]
        watched = [(first, second) for first, second in gaps_held if first in moved_with or second in moved_with]
        # ...the orders between a date that hangs on it by minutes and one that does not: an operation's end is not
        # carried past the discharge (plan P4-D744).
        hung = [name]
        for each in hung:
            for child in children[each] if each in children else []:
                if child in moments and minute_scale[child] and child not in hung:
                    hung += [child]
        crossing = [pair for pair in _order_pairs(zone) if KEPT_IN_ORDER and pair[0] in moments and pair[1] in moments
                    and (pair[0] in hung) != (pair[1] in hung)]
        carried = [(first, second, by_day, first in hung) for first, second, by_day in crossing if name not in (first, second)]
        # ...and its own, where the link's bounds leave one out.
        for first, second, by_day in crossing:
            if name in (first, second) and not by_day:
                other, way = (first, 1) if second == name else (second, -1)
                sides += [] if [1 for side in sides if side[0] == other and side[2] == way] else [(other, moments[other], way)]
        for group in _link_groups(days, ticks, people):
            row = group[0]
            day = days[row]
            # ...its first partner holding a clocked date of its day.
            chosen = -1
            for at in range(len(held)):
                partner_days, partner_ticks = moments[held[at][0]]
                if partner_days[row] == day and partner_ticks[row] >= 0:
                    chosen = at
                    break
            tick = ticks[row]
            if chosen < 0:
                # ...on a day no partner shares, nor its own reference, a time of the days no partner shares
                # (`LINK_APART_CLOCK`): the clock of every row mixed in the shared days' own hours.
                # ...and a time before the discharge of that day, drawn again where it is not and left as it stands where
                # none is: the discharge was lifted onto it, a stay of no minute (plan P4-D744).
                if (LINK_APART_CLOCK and apart is not None and not (
                        reference in moments and moments[reference][0][row] == day)):
                    earliest, latest = 0, DAY_TICKS - 1
                    for member in group if KEPT_IN_ORDER else []:
                        for _other, (side_days, side_ticks), way in sides:
                            if side_days[member] == day and side_ticks[member] >= 0 and way > 0:
                                earliest = max(earliest, side_ticks[member])
                            elif side_days[member] == day and side_ticks[member] >= 0:
                                latest = min(latest, side_ticks[member])
                    for _try in range(REDRAWS if KEPT_IN_ORDER else 1):
                        drawn = _second_of(apart, day, apart_state, column.fractions)
                        if earliest <= drawn <= latest or not KEPT_IN_ORDER:
                            tick = drawn
                            break
            else:
                partner, grid = held[chosen]
                start = moments[partner][1][row]
                low, high = -start, DAY_TICKS - 1 - start
                # ...inside the bounds of every row of the group (the first's partner aside, as for a row alone).
                for member in group:
                    for other, (side_days, side_ticks), way in sides:
                        if (other == partner and member == row) or side_days[member] != day or side_ticks[member] < 0:
                            continue
                        if way > 0:
                            low = max(low, side_ticks[member] - start)
                        else:
                            high = min(high, side_ticks[member] - start)
                    if carried:
                        back, on = _room_of_the_carried(moments, member, carried)
                        low, high = max(low, tick + back - start), min(high, tick + on - start)
                u = _uniform(state)
                gap = _link_drawn(grid, low, high, u)
                if gap is None and KEPT_IN_ORDER and low <= high:
                    # ...no real interval fits a stay of a few hours: any time that keeps its orders does.
                    gap = low + int(u * (high - low))
                if gap is None:
                    gap = _link_drawn(grid, -start, DAY_TICKS - 1 - start, u)
                if gap is not None:
                    tick = start + gap
                    if minute_only:
                        tick = (tick // (60 * TICKS)) * (60 * TICKS)
            if tick == ticks[row]:
                continue
            _group_linked(moments, children, minute_scale, name, group, (day, ticks[row]), (day, tick),
                          moved_with, watched)


def _room_of_the_carried(moments: "dict[str, tuple[list[int], list[int]]]", row: int,
                         pairs: "list[tuple[str, str, bool, bool]]") -> "tuple[int, int]":
    """How far back and how far on, in ticks, a row's linked time may move for the dates that move with it to keep their
    orders: each of `pairs` holds its earlier and its later date, whether it is held by the day, and whether the earlier is
    the one that moves. An order broken before sets no limit."""
    back, on = -_NO_LIMIT, _NO_LIMIT
    for first, second, by_day, first_moves in pairs:
        a = (moments[first][0][row], moments[first][1][row])
        b = (moments[second][0][row], moments[second][1][row])
        if a[0] == _ABSENT or b[0] == _ABSENT or _broken_order(a, b, by_day):
            continue
        if first_moves:
            on = min(on, _most_shift(a, b, by_day, True))
        else:
            back = max(back, _least_shift(a, b, by_day, True))
    return back, on


def _link_groups(days: "list[int]", ticks: "list[int]", people: "list[str] | None") -> "list[list[int]]":
    """The rows of a linked column holding a clocked date, grouped by the date and the row's person (`people`; each row
    its own group where it is None: rows of different persons sharing a date by chance are never tied), each group's
    rows in order and the groups in the order of their first rows. A table where no person holds one date twice has a
    group a row, in the rows' order. Memory: one entry a row."""
    groups: "dict[tuple[str, int, int], list[int]]" = {}
    out: "list[list[int]]" = []
    for row in range(len(days)):
        if days[row] == _ABSENT or ticks[row] < 0:
            continue
        if people is None or row >= len(people):
            out += [[row]]
            continue
        key = (people[row], days[row], ticks[row])
        if key in groups:
            groups[key] += [row]
        else:
            groups[key] = [row]
            out += [groups[key]]
    return out


def _gap_of(moments: "dict[str, tuple[list[int], list[int]]]", first: str, second: str, row: int) -> "int | None":
    """The ticks from `first`'s date to `second`'s on a row, where both hold a clocked date; else None."""
    first_day, first_tick = moments[first][0][row], moments[first][1][row]
    second_day, second_tick = moments[second][0][row], moments[second][1][row]
    if first_day == _ABSENT or second_day == _ABSENT or first_tick < 0 or second_tick < 0:
        return None
    return _instant(second_day, second_tick) - _instant(first_day, first_tick)


def _group_linked(moments: "dict[str, tuple[list[int], list[int]]]", children: "dict[str, list[str]]",
                  minute_scale: "dict[str, bool]", name: str, group: "list[int]", was: "tuple[int, int]",
                  now: "tuple[int, int]", moved_with: "list[str]", watched: "list[tuple[str, str]]") -> None:
    """One link's time set on every row of a group (each row's chained dates carried, `_carried`), and every row of
    the group put back as it was where the gap between two dates of `watched` changed on any of them. In place."""
    kept: "list[tuple[int, list[tuple[str, int, int]]]]" = []
    gaps: "list[list[int | None]]" = []
    for row in group:
        kept += [(row, [(each, moments[each][0][row], moments[each][1][row]) for each in moved_with])]
        gaps += [[_gap_of(moments, first, second, row) for first, second in watched]]
    _days, ticks = moments[name]
    for row in group:
        ticks[row] = now[1]
        _carried(moments, children, minute_scale, name, row, was, now)
    for at in range(len(group)):
        for place in range(len(watched)):
            before = gaps[at][place]
            if before is not None and _gap_of(moments, watched[place][0], watched[place][1], group[at]) != before:
                for row, dates in kept:
                    for each, day, tick in dates:
                        moments[each][0][row], moments[each][1][row] = day, tick
                return


def _held_gaps(found: "dict[str, object]") -> "list[tuple[str, str]]":
    """The two dates of each stored duration finer than a day (`durations`: a unit of hours, minutes, seconds or
    days of 24 hours, never a count of calendar days), whose gap a clock link may not change (the outside review of
    release 40m, item 6); [] where the zone stores none or `DURATIONS_HELD` is off. Raises DatesError on a damaged
    zone."""
    if not DURATIONS_HELD or "durations" not in found:
        return []
    out: "list[tuple[str, str]]" = []
    for rule in typing.cast("list[object]", found["durations"]):
        entry = _object(rule)
        if _unit_ticks(_word(entry["unit"])) == 1 or (is_long(entry) and entry["basis"] == _LONG_BASES[0]):
            continue
        pair = (_word(entry["start"]), _word(entry["end"]))
        if pair not in out:
            out += [pair]
    return out


def clocks_linked(zone: "dict[str, object]", cells: "dict[str, list[str]]", rows: int, seed: int,
                  holes: "dict[str, tuple[str, ...]] | None" = None,
                  exclude: "typing.Collection[str]" = ()) -> "dict[str, list[str]]":
    """The twin's date columns a clock link moves (`CLOCKS_LINKED`, lane FIXI1), written again; only the columns that
    move.

    `cells` holds the twin's cells of every column `clock_link_columns` names. For each of the zone's clock links, in
    its order, on every row where the column holds a clocked date and one of its partners a clocked date of the same
    day (the first so in the link's ranking), the column's time is that partner's plus an interval of the partner's
    grid drawn evenly among those that keep it on that day and on its side of each other bound holding a clocked date
    of that day (among those keeping it on that day alone where none does; one draw a row of a stream of the seed and
    the column's name), written to the minute where the column writes no seconds; the dates chained to it move with it
    (`_carried`). Its day is never changed, so every order by the day, every stored count of days and every month
    stands. Every order no real row breaks is then held again as the writer holds it (`_ordered`).
    A column `exclude` names (another zone writes it by its own rule) is not moved, and a link whose column or partner
    is missing from `cells` is left as it stands. `holes`, as `tied_again` reads it. A moved date is spelled by
    `_spelled_column` with the column's own cells as given. Same zone, cells and seed, same cells. Raises DatesError on
    a damaged zone.

    ONE DATE OF A PERSON, ONE TIME; NO STORED DURATION FINER THAN A DAY BROKEN (the outside review of release 40m,
    items 6 and 7): where `cells` also holds the zone's person column, the rows holding one date of a column for one
    person take one link (`_link_groups`), so a stay's date written on each of its rows stays one date; and no row
    leaves this step with the gap between the two dates of a stored duration of hours, minutes, seconds or days of 24
    hours (`_held_gaps`) other than it came in with: a link that would change it is not drawn there, and a row the
    orders' last hold changed so takes back every date it came in with.
    """
    found = _object(zone)
    _versioned(found)
    if not CLOCKS_LINKED or "clock_links" not in found:
        return {}
    exclude = frozenset(exclude) | _handed(found)
    _clock_link_entries(found)
    person = _word(found["person"]) if "person" in found and isinstance(found["person"], str) else ""
    people = cells[person] if person and person in cells and len(cells[person]) == rows else None
    held_gaps = _held_gaps(found)
    entries = _object(found["columns"])
    order = [_word(each) for each in typing.cast("list[object]", found["order"])]
    seen = _holes_unread(cells, holes) or cells
    original: "dict[str, tuple[list[int], list[int]]]" = {}
    moments: "dict[str, tuple[list[int], list[int]]]" = {}
    for name in order:
        if name not in cells or len(cells[name]) != rows:
            continue
        reading_entry = _object(_object(entries[name])["reading"])
        reading = Reading(_word(reading_entry["kind"]), _word(reading_entry["member"]))
        days = [_ABSENT] * rows
        ticks = [-1] * rows
        for row in range(rows):
            moment = _moment(seen[name][row], reading) if _bare(seen[name][row]) else None
            if moment is not None:
                days[row], ticks[row] = moment
        # ...each value held once (a pointer a row: a table of millions of rows holds a few thousand days and clocks),
        # and the copy to move a list of the same pointers.
        original[name] = (_shared_numbers(days), _shared_numbers(ticks))
        del days, ticks
        moments[name] = (list(original[name][0]), list(original[name][1]))
    _links_applied(found, moments, seed, exclude, people, held_gaps)
    _ordered(found, moments)
    # ...and a row whose stored duration finer than a day the orders' hold changed takes back the dates it came in with.
    for first, second in held_gaps:
        if first not in moments or second not in moments:
            continue
        for row in range(rows):
            if _gap_of(moments, first, second, row) != _gap_of(original, first, second, row):
                for name in moments:
                    moments[name][0][row], moments[name][1][row] = original[name][0][row], original[name][1][row]
    if KEPT_IN_ORDER:
        _days_as_they_came(entries, moments, original, people)
    out: "dict[str, list[str]]" = {}
    for name in order:
        if name not in moments or moments[name] == original[name]:
            continue
        fast = _moved_in_layout(cells[name], original[name], moments[name])
        out[name] = fast if fast is not None else _spelled_column(entries, name, moments[name], rows, seed, cells[name],
                                                                  seen[name])
    return out


def _days_as_they_came(entries: "dict[str, object]", moments: "dict[str, tuple[list[int], list[int]]]",
                       original: "dict[str, tuple[list[int], list[int]]]", people: "list[str] | None") -> None:
    """Every row on which a date drawn by whole days stands on another day than it came in with (`original`) takes back all
    its dates, and so do the other rows of its person, whose dates may be the same ones: a time of day is not worth a
    night in hospital (plan P4-D744). In place."""
    back: "dict[str, bool]" = {}
    alone: "list[int]" = []
    for name in moments:
        chain = _object(entries[name])["chain"]
        if isinstance(chain, dict) and chain["scale"] == "minute":
            continue
        days, came = moments[name][0], original[name][0]
        for row in range(len(days)):
            if days[row] != came[row]:
                alone += [row]
                if people is not None and _bare(people[row]):
                    back[_bare(people[row])] = True
    for row in range(len(people)) if people is not None and back else []:
        if people is not None and _bare(people[row]) in back:
            alone += [row]
    for row in alone:
        for name in moments:
            moments[name][0][row], moments[name][1][row] = original[name][0][row], original[name][1][row]


def _plain_layout(cell: object) -> "tuple[int, str] | None":
    """A cell's plain layout: its length (10 `YYYY-MM-DD`, 16 with ` HH:MM`, 19 with `:SS`) and the character between
    its date and its clock ("" for a date alone); None for any other writing."""
    if not isinstance(cell, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    size = len(cell)
    if size not in (10, 16, 19) or cell[4:5] != "-" or cell[7:8] != "-":
        return None
    figures = cell[0:4] + cell[5:7] + cell[8:10]
    if size > 10:
        if cell[10:11] not in (" ", "T") or cell[13:14] != ":":
            return None
        figures += cell[11:13] + cell[14:16]
        if size == 19:
            if cell[16:17] != ":":
                return None
            figures += cell[17:19]
    if not _figures(figures):
        return None
    return size, cell[10:11] if size > 10 else ""


def _moved_in_layout(cells: "list[str]", original: "tuple[list[int], list[int]]",
                     moved: "tuple[list[int], list[int]]") -> "list[str] | None":
    """A date column's cells with each moved row written in the one plain layout every written cell of it shares
    (`_plain_layout`), every other cell as it was; None where the cells share no one plain layout, a moved date falls
    off the layout's resolution (a second on a column of minutes) or past the years it writes."""
    layout: "tuple[int, str] | None" = None
    for cell in cells:
        if not cell:
            continue
        found = _plain_layout(cell)
        if found is None or (layout is not None and found != layout):
            return None
        layout = found
    if layout is None:
        return None
    size, between = layout
    out = list(cells)
    days, ticks = moved
    cache: "dict[int, tuple[int, int, int]]" = {}
    for row in range(len(cells)):
        if days[row] == original[0][row] and ticks[row] == original[1][row]:
            continue
        if days[row] == _ABSENT or not cells[row]:
            return None
        year, month, date = _civil(days[row], cache)
        if not 1000 <= year <= 9999:
            return None
        text = f"{year:04d}-{month:02d}-{date:02d}"
        tick = ticks[row]
        if size == 10:
            if tick > 0:
                return None
        else:
            if tick < 0 or tick % TICKS != 0 or (size == 16 and tick % (60 * TICKS) != 0):
                return None
            second = tick // TICKS
            text += f"{between}{second // 3600:02d}:{(second // 60) % 60:02d}"
            if size == 19:
                text += f":{second % 60:02d}"
        out[row] = text
    return out


# -- THE DATES OF A UNIT (lane DATES, plan P4-D640): what `inside_levels` reads and writes through this zone's own ----
#
# A table of one line a patient, or one line a stay, is a table like any other: its dates have a calendar, chains, a
# timeline (the stays of a patient) and ties to the columns of the line. `inside_levels` makes that table from the real
# rows, `zone_of` reads it, `write_dates` draws it, and these few functions take a column from the rows to the units and
# back. None of them holds a date of its own.

ABSENT = _ABSENT


def moments_of_column(zone: "dict[str, object]", name: str, cells: "list[str]",
                      holes: "typing.Collection[str]" = ()) -> "tuple[list[int], list[int]]":
    """A date column's twin cells as days and ticks a row, read as the zone reads the column; `ABSENT` for a blank cell,
    one of the column's hole spellings (``holes``, `write_dates`) and a held column's placeholder. Raises DatesError on a
    damaged zone."""
    found = _object(zone)
    entry = _object(_object(_object(found["columns"])[name])["reading"])
    reading = Reading(_word(entry["kind"]), _word(entry["member"]))
    seen = holes_blanked(cells, holes)
    listed = found["held_dates"] if "held_dates" in found else None
    if isinstance(listed, list) and name in listed:
        seen = [cell if _held_reads(cell, reading) else "" for cell in seen]
    return _moments_read(seen, reading)


def cells_of_moments(zone: "dict[str, object]", name: str, moments: "tuple[list[int], list[int]]", cells: "list[str]",
                     seed: int, holes: "typing.Collection[str]" = (), own: bool = False) -> "list[str]":
    """A date column's cells spelled again from its days and ticks (`_spelled_column`): the spellings of ``cells`` dealt
    by the rank of the instants, or each row's kept (``own``), a row holding no date its own cell. Raises DatesError on a
    damaged zone."""
    entries = _object(_object(zone)["columns"])
    return _spelled_column(entries, name, moments, len(cells), seed, cells, holes_blanked(cells, holes), own)


def labels_at(labels: "dict[str, CensusWords | list[str]]", rows: "list[int]") -> "dict[str, CensusWords | list[str]]":
    """A census's label columns at the given rows alone, held as they are held."""
    out: "dict[str, CensusWords | list[str]]" = {}
    for name in labels:
        held = labels[name]
        out[name] = ([held[row] for row in rows] if isinstance(held, list) else
                     CensusWords(bytes([held.codes[row] for row in rows]), held.spellings))
    return out


def census_at(gathered: Census, rows: "list[int]") -> Census:
    """A census's person, date columns and labels at the given rows alone, each held as it is held: the whole persons a
    fit reads (`inside_relations.sample_rows`)."""
    out = Census(gathered.person, dict(gathered.declared), gathered.skip, gathered.declared_only)
    out.rows, out.names, out.read, out.spelled = len(rows), list(gathered.names), gathered.read, gathered.spelled
    out.floor, out.absent, out.cache = gathered.floor, gathered.absent, gathered.cache
    out.keys = [gathered.keys[row] for row in rows] if gathered.keys is not None else None
    out.people = [gathered.people[row] for row in rows] if gathered.people is not None else None
    out.held_dated = list(gathered.held_dated)
    out.labels = labels_at(gathered.labels, rows)
    out.texts_of = {name: bytes([gathered.texts_of[name][row] for row in rows]) for name in gathered.texts_of}
    for name in gathered.days_of:
        out.days_of[name] = [gathered.days_of[name][row] for row in rows]
        out.seconds_of[name] = [gathered.seconds_of[name][row] for row in rows]
    for name in gathered.offsets_of:
        out.offsets_of[name] = [gathered.offsets_of[name][row] for row in rows]
    for name in gathered.birth_days:
        out.birth_days[name] = [gathered.birth_days[name][row] for row in rows]
        out.birth_seconds[name] = [gathered.birth_seconds[name][row] for row in rows]
    return out


def tie_sources_at(sources: "list[TieSource]", places: "list[int]") -> "list[TieSource]":
    """The ties' sources at the given places of their cells alone (one a unit), each held as `tie_held` holds it."""
    out: "list[TieSource]" = []
    for source in sources:
        if source.kind == "number":
            out += [number_source(source.name, _source_values(source, places), source.grid, source.place)]
        else:
            out += [dataclasses.replace(source, cells=_source_spellings(source, places))]
    return out


def number_source(name: str, values: "list[float | None]", grid: "list[float] | None" = None,
                  place: int = -1) -> TieSource:
    """A number a tie may read, from its values (None where it holds none): a column's, or one the units themselves give
    (how many rows a patient holds). ``grid``: its quantile points; its own values' where none is given."""
    held = TieHeld("number", len(values), arrays.value_table([0.0 if value is None else value for value in values]),
                   bytes([0 if value is None else 1 for value in values]), chain_walk.packed(0, 1), ())
    points = grid if grid is not None else tie_grid(sorted(value for value in values if value is not None))
    return TieSource(name, "number", held, points, [], place)


# The rows of a unit read by how many of them are still to come (`ROWS_LEFT`) and by how long the unit still lasts:
# days (`DAYS_LEFT`), or seconds where the column writes a time of day (`SECONDS_LEFT`). A step of a week or less (two
# days with a clock: `STEP_DAYS`, `STEP_SECONDS`) is kept as it is, a longer one as its share of what is left.
ROWS_LEFT = (2, 3, 4, 5, 7, 10, 20, 50)
DAYS_LEFT = (1, 2, 3, 4, 5, 7, 10, 14, 30, 90)
SECONDS_LEFT = (1, 900, 3600, 4 * 3600, 8 * 3600, 16 * 3600, DAY, 2 * DAY, 4 * DAY, 7 * DAY, 14 * DAY, 30 * DAY, 90 * DAY)
STEP_DAYS, STEP_SECONDS = 7, 2 * DAY
STEP_GRID = 101
STEPS_READ = 400_000
# The steps before the unit's marked date, after it, the one from it to the first row after, and the one from the date a
# unit begins on (an admission) to its first row (`unit_line`).
_BEFORE, _AFTER, _FROM, _FIRST = "b", "a", "m", "f"


def _left(value: int, bands: "tuple[int, ...]") -> int:
    """The band of a count: the largest of `bands` at most it."""
    found = bands[0]
    for band in bands:
        if band <= value:
            found = band
    return found


def _on_a_clock(days: "list[int]", ticks: "list[int]") -> bool:
    """Whether a column's dates carry a time of day: every one does, and not all of them midnight (`DAYS_AS_DAYS`)."""
    dated = [row for row in range(len(days)) if days[row] != _ABSENT]
    return bool(dated) and all(ticks[row] >= 0 for row in dated) and not all(ticks[row] == 0 for row in dated)


def _place_in(moment: "tuple[int, int]", clocked: bool, closing: bool = False) -> int:
    """A moment on a unit's line: its seconds from 1 January 1970 where the line has a clock (a day alone, its first
    second, or its last where it closes the unit), else its day."""
    if clocked and closing and moment[1] < 0:
        return (moment[0] + 1) * DAY - 1
    return _instant(moment[0], moment[1]) // TICKS if clocked else moment[0]


# Two dates of each unit its rows stand between (an admission and a discharge): their days and ticks, a unit each.
Spans = tuple[tuple[list[int], list[int]], tuple[list[int], list[int]]]


def _between_two(spans: "Spans | None", unit: int, clocked: bool) -> "tuple[int, int] | None":
    """The places a unit begins and ends at, None where it holds only one of its two dates or none."""
    if spans is None or spans[0][0][unit] == _ABSENT or spans[1][0][unit] == _ABSENT:
        return None
    begin = _place_in((spans[0][0][unit], spans[0][1][unit]), clocked)
    return begin, max(begin, _place_in((spans[1][0][unit], spans[1][1][unit]), clocked, True))


def _step_block(place: int, clocked: bool) -> str:
    """What the row before a step says about it: its weekday, or the two hours of the day it stands in on a line with a
    clock (tests drawn each morning at six)."""
    return f"h{(place % DAY) // (2 * 3600)}" if clocked else f"{weekday(place)}"


def _step_keys(segment: str, rows: int, left: int, block: str, clocked: bool,
               since: "int | None" = None) -> "tuple[tuple[str, ...], tuple[str, ...]]":
    """The names a step's quantile function goes by, the closest first, those that hold the row before it (`_step_block`)
    and those that do not: the part of the unit the step stands in, the rows still to come, what is left of the unit and,
    after the unit's marked date, how long ago that was (``since``): tests follow each other closely in the days after an
    operation and thinly a month later, whatever is still to come."""
    bands = SECONDS_LEFT if clocked else DAYS_LEFT
    held, lasting = _left(rows, ROWS_LEFT), _left(left, bands)
    plain = (f"{segment}:{held}:{lasting}", f"{segment}:{held}", segment, "all")
    if since is None:
        return (f"{plain[0]}:{block}",), plain
    ago = f"+{_left(since, bands) if since > 0 else 0}"
    names = (f"{plain[0]}:{ago}", f"{segment}:{held}:{ago}", f"{segment}:{ago}")
    return tuple(f"{name}:{block}" for name in names), names[:2] + plain


def _segment_at(segment: str, step: int, spanned: bool) -> str:
    """The part a run's step stands in: the first one of a unit that begins on a date of its own (``spanned``), the one
    from its marked date, or the run's."""
    if spanned and not step:
        return _FIRST
    return _AFTER if segment == _FROM and step else segment


def _since(segment: str, place: int, mark: "int | None") -> "int | None":
    """How long after its unit's marked date a place of the run after it stands; None in any other run."""
    return place - mark if mark is not None and segment in (_FROM, _AFTER) else None


def _runs_of(places: "list[int]", mark: "int | None") -> "list[tuple[str, list[int]]]":
    """The parts a unit's rows (`places`, in order) fall in about its marked date: all of them after it or before it, or
    those before up to the last moment before it, then those from it on, it at their head. One part without a mark."""
    if mark is None:
        return [("", places)]
    before = _below(places, mark - 1)
    if before in (0, len(places)):
        return [(_BEFORE if before else _AFTER, places)]
    return [(_BEFORE, places[:before] + [mark - 1]), (_FROM, [mark] + places[before:])]


def _before_keys(places: "list[int]", mark: int, rows: int) -> "tuple[str, ...]":
    """The names the share of a unit's rows before its marked date goes by, the closest first: how much of the unit's
    time lies before the date, in tenths, and how many rows it holds."""
    tenth = min(9, (10 * (mark - places[0])) // max(1, places[len(places) - 1] - places[0]))
    return f"{tenth}:{_left(rows, ROWS_LEFT)}", f"{tenth}", "all"


def unit_line(units: "list[int]", days: "list[int]", ticks: "list[int]",
              marks: "tuple[list[int], list[int]] | None" = None, spans: "Spans | None" = None) -> "dict[str, object]":
    """How the dates of a column follow each other on the rows of each unit (`units`, a number a row, under nought where
    the row belongs to none): the tests of a stay, the visits of a patient about an operation.

    `steps`: how far the next row lies, a quantile function by how many rows are still to come, how long the unit still
    lasts and, where it moves the step, the row before (its weekday, or its time of day; `_step_keys`): the tests of a
    stay of four days follow otherwise than those of a stay of thirty, and a gap drawn whatever is left either runs past
    the stay's end or leaves its last days empty. `landing`: the weekday a long step ends on, by the weekday it starts from.
    ``spans``: the two dates of its own each unit's rows stand between (an admission and a discharge); the steps then
    run from the one, what is left is counted to the other, and the last row stands where the steps leave it. ``marks``:
    a date of each unit's own (a day and its ticks a unit) with rows on both its sides (an operation among the tests
    about it); the steps before it, after it and from it are then read apart, those after it by how long ago it was too,
    and `before` keeps the share of the rows that stand before it. A model over many units, read on at most `STEPS_READ` rows of whole units: no date, no unit.
    Raises nothing of its own."""
    clocked = _on_a_clock(days, ticks)
    longest = STEP_SECONDS if clocked else STEP_DAYS
    every = 1 + len(days) // STEPS_READ
    held: "dict[int, list[int]]" = {}
    for row in range(len(days)):
        if days[row] == _ABSENT or units[row] < 0 or units[row] % every:
            continue
        if units[row] not in held:
            held[units[row]] = []
        held[units[row]] += [_place_in((days[row], ticks[row]), clocked)]
    steps: "dict[str, list[int]]" = {}
    before: "dict[str, list[int]]" = {}
    landing = [[0] * WEEK for _day in range(WEEK)]
    values: "list[int]" = []
    blocks: "list[str]" = []
    placed: "list[tuple[tuple[str, ...], tuple[str, ...]]]" = []
    for unit in held:
        places = sorted(held[unit])
        span = _between_two(spans, unit, clocked)
        if span is not None:
            places = [min(span[0], places[0])] + places + [max(span[1], places[len(places) - 1])]
        mark = None
        if marks is not None and marks[0][unit] != _ABSENT:
            mark = _place_in((marks[0][unit], marks[1][unit]), clocked)
        runs = _runs_of(places, mark)
        if mark is not None and len(runs) > 1 and len(places) > 2:
            share = ((len(runs[0][1]) - 2) * PER) // (len(places) - 2)
            for key in _before_keys(places, mark, len(places)):
                if key not in before:
                    before[key] = []
                before[key] += [share]
        for part, (segment, points) in enumerate(runs):
            end = points[len(points) - 1]
            for at in range(len(points) - 2):
                left = end - points[at]
                if left <= 0:
                    break
                step = points[at + 1] - points[at]
                block = _step_block(points[at], clocked)
                values += [step if step <= longest else longest + 1 + (step * PER) // left]
                blocks += [block]
                placed += [_step_keys(_segment_at(segment, at, span is not None and not part), len(points) - 1 - at,
                                      left, block, clocked, _since(segment, points[at], mark))]
                if step > longest:
                    first, second = (points[at] // DAY, points[at + 1] // DAY) if clocked else (points[at], points[at + 1])
                    landing[weekday(first)][weekday(second)] += 1
    moved = _moved_by(values, blocks) > PARENT_MOVE
    for at in range(len(values)):
        for key in placed[at][0] + placed[at][1] if moved else placed[at][1]:
            if key not in steps:
                steps[key] = []
            steps[key] += [values[at]]
    return {"clocked": clocked, "landing": landing if sum(sum(row) for row in landing) else [],
            "steps": {key: _grid(steps[key], STEP_GRID) for key in sorted(steps) if len(steps[key]) >= PARENT_LEAST_ROWS},
            "before": {key: _grid(before[key], STEP_GRID) for key in sorted(before)
                       if len(before[key]) >= PARENT_LEAST_ROWS}}


@dataclasses.dataclass(frozen=True)
class _UnitLine:
    """`unit_line` read back, with the column whose rows it places."""

    column: _Column
    clocked: bool
    steps: "dict[str, list[int]]"
    before: "dict[str, list[int]]"
    landing: "list[list[int]]"


def _prepared_unit_line(line: "dict[str, object]", column: _Column) -> _UnitLine:
    steps, before = _object(line["steps"]), _object(line["before"])
    return _UnitLine(column, line["clocked"] is True, {key: _numbers(steps[key]) for key in steps},
                     {key: _numbers(before[key]) for key in before},
                     [_cumulative(row) for row in _rows(line["landing"])])


def _step_drawn(line: _UnitLine, segment: str, rows: int, left: int, place: int, state: "list[int]",
                since: "int | None" = None) -> "tuple[int, bool]":
    """How far the next row of a unit lies past `place`, at most what is left of it, and whether the row before was read
    with it (`_step_block`): a real step kept as it is where it is short, else its share of what is left (`unit_line`).
    Even over what is left where no step was read."""
    longest = STEP_SECONDS if line.clocked else STEP_DAYS
    beside, plain = _step_keys(segment, rows, left, _step_block(place, line.clocked), line.clocked, since)
    for key in beside + plain:
        if key not in line.steps:
            continue
        for _try in range(REDRAWS):
            value = _quantile(line.steps[key], _uniform(state))
            if value > longest:
                return min(left, ((value - longest - 1) * left) // PER), key in beside
            if value <= left:
                return value, key in beside
    return int(_uniform(state) * left), False


def _on_a_weekday(line: _UnitLine, place: int, day: int, last: int, state: "list[int]") -> int:
    """The day of a long step moved by three days at most onto the weekday such steps end on (`unit_line`'s landing), never
    before the day of `place` nor past the unit's last day."""
    if not line.landing:
        return day
    first = place // DAY if line.clocked else place
    week = line.landing[weekday(first)]
    if week[WEEK - 1] <= 0:
        return day
    move = (_pick(week, _uniform(state)) - weekday(day) + 3) % WEEK - 3
    return day + move if first <= day + move <= last else day


def _rows_walked(line: _UnitLine, segment: str, held: "list[int]", start: int, end: int, given: "dict[str, list[str]]",
                 state: "list[int]", spanned: bool = False, mark: "int | None" = None) -> "list[int]":
    """The places of a unit's rows `held` between two fixed ones, each a step on from the one before (`_step_drawn`; the
    first from the date the unit begins on where ``spanned``; ``mark`` the unit's marked date); a long step ends on a
    weekday such steps end on and, on a line with a clock, at a time of day of the column's own. So does a step of half
    a day or more into another day that the hour of the row before was not read with (too few real rows of that hour):
    a test each morning at seven stays a morning's."""
    longest = STEP_SECONDS if line.clocked else STEP_DAYS
    out: "list[int]" = []
    place = start
    for at in range(len(held)):
        left = end - place
        if left > 0:
            step, told = _step_drawn(line, _segment_at(segment, at, spanned), len(held) + 1 - at, left, place, state,
                                     _since(segment, place, mark))
            after = place + step
            if line.clocked and (step > longest or not told and step >= DAY // 2 and after // DAY > place // DAY):
                day = _on_a_weekday(line, place, after // DAY, end // DAY, state) if step > longest else after // DAY
                clock = _clock_for(line.column, given, held[at])
                after = day * DAY + (_second_of(clock, day, state) // TICKS if clock is not None else after % DAY)
            elif step > longest:
                after = _on_a_weekday(line, place, after, end, state)
            place = min(max(after, place), end)
        out += [place]
    return out


def rows_between(line: "dict[str, object]", entry: "dict[str, object]", units: "list[int]",
                 begins: "list[tuple[int, int]]", ends: "list[tuple[int, int]]",
                 marks: "tuple[list[int], list[int]] | None", given: "dict[str, list[str]]", seed: int,
                 name: str, spans: "Spans | None" = None) -> "tuple[list[int], list[int]]":
    """The twin's dates of a column within its units (`units`, a number a row, under nought where the row holds no date),
    a day and its ticks a row (ticks -1 where the column writes no clock), rising in the rows' order.

    The rows follow each other as the real rows of a unit do (`unit_line`): from the date a unit begins on to the one it
    ends on where the line was read so and the unit holds both (``spans``), else between its first moment and its last
    (`begins`, `ends`); about the unit's marked date (`marks`, a day and its ticks a unit) where the line was read about
    one, as many of them before it as real units hold, the others from it on. A unit whose first moment is `ABSENT`
    holds no date. One stream of the seed and ``name``. Raises DatesError on a damaged zone."""
    found = _prepared_unit_line(line, _prepared_column(name, entry))
    state = _stream(seed, name, "between")
    members: "dict[int, list[int]]" = {}
    for row in range(len(units)):
        if units[row] < 0:
            continue
        if units[row] not in members:
            members[units[row]] = []
        members[units[row]] += [row]
    days, ticks = [_ABSENT] * len(units), [-1] * len(units)
    for unit in members:
        begin, end = begins[unit], ends[unit]
        held = members[unit]
        span = _between_two(spans, unit, found.clocked)
        if span is None and begin[0] == _ABSENT:
            continue
        moments = [begin, end] if len(held) > 1 else [begin]
        inner = held if span is not None else held[1:len(held) - 1]
        if inner:
            edges = list(span) if span is not None else [_place_in(begin, found.clocked), _place_in(end, found.clocked)]
            mark = None
            if marks is not None and marks[0][unit] != _ABSENT:
                mark = _place_in((marks[0][unit], marks[1][unit]), found.clocked)
            places: "list[int]" = []
            for part, (segment, points) in enumerate(_runs_of(edges, mark)):
                here = inner[len(places):]
                if segment == _BEFORE and mark is not None and edges[1] >= mark:
                    share = [found.before[key] for key in _before_keys(edges, mark, len(inner) + 2) if key in found.before]
                    drawn = _uniform(state)
                    here = inner[:int((_quantile(share[0], drawn) if share else drawn * PER) * len(inner) / PER + 0.5)]
                places += _rows_walked(found, segment, here, points[0], points[len(points) - 1], given, state,
                                       span is not None and not part, mark)
            walked = _moments_at(found, inner, places, given, state, begin if span is None else None,
                                 end if spans is None or span is None else (spans[1][0][unit], spans[1][1][unit]))
            moments = walked if span is not None else [begin] + walked + [end]
        for row, (day, tick) in zip(held, moments):
            days[row], ticks[row] = day, tick
    return _shared_numbers(days), _shared_numbers(ticks)


def _moments_at(line: _UnitLine, held: "list[int]", places: "list[int]", given: "dict[str, list[str]]",
                state: "list[int]", before: "tuple[int, int] | None", last: "tuple[int, int]") -> "list[tuple[int, int]]":
    """The moments of a unit's rows `held` at their places: the place's time of day on a line with a clock (with a
    fraction of a second where the column writes one, never past the unit's ``last`` moment), else the day, with a time
    of day of the column's own where it writes one; a row at the place of the row before it (``before``, the unit's
    first where that stands apart) takes that row's moment."""
    out: "list[tuple[int, int]]" = []
    place_before = _place_in(before, line.clocked) if before is not None else None
    moment = before
    for row, place in zip(held, places):
        if moment is None or place != place_before:
            if line.clocked:
                tick = (place % DAY) * TICKS + (int(_uniform(state) * TICKS) if line.column.fractions else 0)
                moment = (place // DAY, tick) if last[1] < 0 else min((place // DAY, tick), last)
            else:
                clock = _clock_for(line.column, given, row)
                moment = place, _second_of(clock, place, state) if clock is not None else -1
        out += [moment]
        place_before = place
    return out


# A YES OR NO THE TIME BETWEEN TWO DATES DECIDES (lane DATES, plan P4-D640): a test after the operation, a death within
# thirty days. On such a column the ties' logistic fit has no answer (every row on one side of a cut says yes), so the
# column is left out of what a gap places. For a chain of two dates of the row the gaps are dealt by the column instead;
# a date one a patient or a stay is never dealt so, and there the column follows the dates, by the cut read here.
CUT_MISSES = 0.005
CUT_PROBE = 2000
# The cut itself is said as the table's maker would have said it (plan P4-D648), the first of these many days that parts
# the two sides: a year, a month, ten, seven, five days; with a clock, in seconds, an hour too.
CUT_DAYS = (365, 30, 10, 7, 5)
CUT_SECONDS = (365 * DAY, 30 * DAY, 7 * DAY, DAY, 3600, 60)


def _cut_said(last: int, first: int, timed: bool) -> int:
    """The cut between the longest distance of the near side and the shortest one of the far side (`CUT_DAYS`)."""
    for step in CUT_SECONDS if timed else CUT_DAYS:
        if step * ((first - 1) // step) >= last:
            return step * ((first - 1) // step)
    return last


def _cut_of(gaps: "list[int]", ones: "list[bool]") -> "tuple[int, int, bool]":
    """The distance the rows' two levels part best at: the rows on the wrong side of it, the longest distance of the
    lower side, and whether that side is the level `ones` marks."""
    held: "dict[int, list[int]]" = {}
    for gap, one in zip(gaps, ones):
        if gap not in held:
            held[gap] = [0, 0]
        held[gap][1 if one else 0] += 1
    marked = sum(1 for one in ones if one)
    others = len(ones) - marked
    best = (len(ones) + 1, 0, False)
    below = [0, 0]
    ordered = sorted(held)
    for gap in ordered[:len(ordered) - 1]:
        below = [below[0] + held[gap][0], below[1] + held[gap][1]]
        best = min(best, (below[1] + others - below[0], gap, False), (below[0] + marked - below[1], gap, True))
    return best


def _pair_gaps(first: "tuple[list[int], list[int]]", second: "tuple[list[int], list[int]]", rows: "list[int]",
               clocked: bool) -> "list[int | None]":
    """The time from a first date to a second on each of `rows`: in seconds where both write a clock, else in days."""
    out: "list[int | None]" = []
    for row in rows:
        if first[0][row] == _ABSENT or second[0][row] == _ABSENT:
            out += [None]
        elif clocked:
            out += [(_instant(second[0][row], second[1][row]) - _instant(first[0][row], first[1][row])) // TICKS]
        else:
            out += [second[0][row] - first[0][row]]
    return out


def cuts_of(gathered: Census, names: "typing.Collection[str]", rows_used: "list[int]",
            sources: "list[TieSource]") -> "list[dict[str, object]]":
    """Each column of two levels that the time between two dates decides, one of them a date of ``names``: its rows of
    one level all but `CUT_MISSES` of them at or under a distance, those of the other past it (at least
    `TIE_LEAST_ROWS` rows holding both dates, `TIE_LEAST_CELLS` of each level).

    THE WRONG ROWS ARE COUNTED AGAINST THE RARER LEVEL TOO: no more of them than (1 - `SIDE_SHARE`) of its rows, so
    each level has 98 rows in 100 or more on its own side, which chance does not give (there the two shares add up to
    one). Counted against all rows alone, eighty rows in 20,000 that say yes whatever the days were a cut, nearly every
    yes on the wrong side of it, and the twin gave them the eighty shortest distances (release 0.1.1's outside review).

    `rows_used` and `sources` as `tie_chains` reads them. A rule names the column, its two dates, whether the distance
    is counted in seconds, its two levels in the order of the distance, the cut as its maker would say it
    (`_cut_said`: thirty days), whether each person holds one level and, where the rows lacking a date hold one level
    too, that level. The first of the two dates is the one that stands first on most rows. Of several pairs of dates the
    one with the fewest rows on the wrong side stands. Each pair and column is read on at most `CUT_PROBE` rows first. A
    fixed function of its inputs: no date and no row kept."""
    order = [name for name in gathered.names if name in gathered.read]
    clocked = {name: all(tick >= 0 for day, tick in zip(gathered.days_of[name], gathered.seconds_of[name])
                         if day != _ABSENT) for name in order}
    labels = [source for source in sources if source.kind != "number" and len(source.levels) == 2]
    places = list(range(len(rows_used)))
    probe = places[::max(1, len(places) // CUT_PROBE)]
    best: "dict[str, tuple[int, dict[str, object]]]" = {}
    for at, one_date in enumerate(order):
        for other_date in order[at + 1:]:
            if one_date not in names and other_date not in names:
                continue
            first, second = one_date, other_date
            held = [gathered.days_of[second][row] - gathered.days_of[first][row] for row in [rows_used[place] for place in probe]
                    if _ABSENT not in (gathered.days_of[first][row], gathered.days_of[second][row])]
            if sum([1 for gap in held if gap < 0]) > sum([1 for gap in held if gap > 0]):
                first, second = second, first
            dates = [(gathered.days_of[name], gathered.seconds_of[name]) for name in (first, second)]
            timed = clocked[first] and clocked[second]
            for source in labels:
                for picked in (probe, places):
                    gaps = _pair_gaps(dates[0], dates[1], [rows_used[place] for place in picked], timed)
                    words = _source_spellings(source, picked)
                    one, other = _bare(source.levels[0]), _bare(source.levels[1])
                    both = [(gap, word == one) for gap, word in zip(gaps, words) if gap is not None and word in (one, other)]
                    misses, upto, low = _cut_of([gap for gap, _one in both], [mark for _gap, mark in both])
                    if misses > (1.0 if picked is places else 3.0) * CUT_MISSES * len(both):
                        break
                    if picked is places:
                        marked = sum(1 for _gap, mark in both if mark)
                        rarer = min(marked, len(both) - marked)
                        if len(both) < TIE_LEAST_ROWS or rarer < TIE_LEAST_CELLS or misses > (1 - SIDE_SHARE) * rarer:
                            continue
                        lacking = [word for gap, word in zip(gaps, words) if gap is None and word in (one, other)]
                        blank = [word for word in (one, other)
                                 if lacking and sum(1 for held in lacking if held == word) >= SIDE_SHARE * len(lacking)]
                        if source.name not in best or misses < best[source.name][0]:
                            best[source.name] = (misses, {
                                "column": source.name, "first": first, "second": second, "seconds": timed,
                                "levels": [one, other] if low else [other, one], "blank": blank[0] if blank else "",
                                "upto": _cut_said(upto, min([gap for gap, _one in both if gap > upto]), timed),
                                "once": gathered.keys is not None and _one_a_person(
                                    words, [gathered.keys[rows_used[place]] for place in picked])})
    return [best[name][1] for name in sorted(best)]


def within_cut(rule: "dict[str, object]", first: "tuple[list[int], list[int]]",
               second: "tuple[list[int], list[int]]") -> "list[bool]":
    """Whether the time from a first date to a second (days and ticks, a value a line) is at or under a rule's cut
    (`cuts_of`); False on a line that lacks one."""
    upto = int(typing.cast(int, rule["upto"]))
    return [gap is not None and gap <= upto
            for gap in _pair_gaps(first, second, list(range(len(first[0]))), rule["seconds"] is True)]


def cut_days(rule: "dict[str, object]", others: "tuple[list[int], list[int]]", ticks: "list[int]", after: bool) -> "list[int]":
    """The last day (``after``: the rule counts to it) or the first (it counts from it) a date with the clock ``ticks`` may
    stand on for its time to the ``others`` to be at or under the rule's cut; `ABSENT` on a line that lacks the other."""
    upto, side = int(typing.cast(int, rule["upto"])), 1 if after else -1
    out: "list[int]" = []
    for day, tick, own in zip(others[0], others[1], ticks):
        if day == _ABSENT or rule["seconds"] is not True:
            out += [day if day == _ABSENT else day + side * upto]
        else:
            room = side * (_instant(day, tick) - max(own, 0)) + (upto + 1) * TICKS - 1
            out += [side * (room // DAY_TICKS)]
    return out


def cut_columns(rules: "list[dict[str, object]]") -> "list[str]":
    """Every column `cuts_written` reads for its rules, once each."""
    out: "list[str]" = []
    for rule in rules:
        for word in (_word(rule["column"]), _word(rule["first"]), _word(rule["second"])):
            if word not in out:
                out += [word]
    return out


def cuts_written(zone: "dict[str, object]", rules: "list[dict[str, object]]", cells: "dict[str, list[str]]",
                 people: "list[str]", exclude: "typing.Collection[str]" = (),
                 holes: "dict[str, tuple[str, ...]] | None" = None,
                 placed: "typing.Collection[str]" = ()) -> "dict[str, list[str]]":
    """The columns the time between two dates decides (`cuts_of`), their two levels dealt again among the twin's rows by
    that time: as many rows of each as the twin holds, the lower level on the shortest distances, a row that already
    holds its level left so where several share the cut's distance. A row lacking a date takes the level such real rows
    hold, or keeps its cell where they hold both.

    A column each person of the real table holds one value of (the rule's ``once``) is dealt by whole persons
    (`people`), by the shortest distance of their rows, where one of its dates is of ``placed`` (a death put on the side
    of the cut its patient's other columns ask for: lane DATES, plan P4-D648); else it is left as it stands where the
    twin's persons hold one value of it too. Never one of ``exclude``. Same inputs, same cells. Raises DatesError on a
    damaged zone."""
    out: "dict[str, list[str]]" = {}
    for rule in rules:
        column, first, second = _word(rule["column"]), _word(rule["first"]), _word(rule["second"])
        if column in exclude or not all(name in cells for name in (column, first, second)):
            continue
        own = cells[column]
        by_person = "once" in rule and rule["once"] is True and (first in placed or second in placed)
        if not by_person and ("once" not in rule or rule["once"] is True) and _one_a_person(own, people):
            continue
        dates = [moments_of_column(zone, name, cells[name], holes[name] if holes and name in holes else ())
                 for name in (first, second)]
        gaps = _pair_gaps(dates[0], dates[1], list(range(len(own))), rule["seconds"] is True)
        low, high = [_word(level) for level in typing.cast("list[object]", rule["levels"])]
        blank = _word(rule["blank"])
        ranked: "list[tuple[int, int, int, int]]" = []
        for row in range(len(own)):
            word, gap = _bare(own[row]), gaps[row]
            if word not in (low, high) or (gap is None and not blank):
                continue
            side = 0 if gap is not None else -1 if blank == low else 1
            ranked += [(side, gap if gap is not None else 0, 0 if word == low else 1, row)]
        lows = [row for _side, _gap, level, row in ranked if level == 0]
        highs = [row for _side, _gap, level, row in ranked if level == 1]
        written = list(own)
        for at, row in enumerate(_by_whole_persons(ranked, people, len(lows)) if by_person else [
                each[-1] for each in sorted(ranked)]):
            written[row] = own[lows[at] if at < len(lows) else highs[at - len(lows)]]
        if written != own:
            out[column] = written
    return out


def _by_whole_persons(ranked: "list[tuple[int, int, int, int]]", people: "list[str]", many: int) -> "list[int]":
    """The rows of `cuts_written` in an order whose first ``many`` are whole persons: the persons in the order of their
    first row in rank, one of more rows than are left passed over (the last rows of one such person where none fits)."""
    rows_of: "dict[str, list[int]]" = {}
    for _side, _gap, _level, row in sorted(ranked):
        who = people[row] if _bare(people[row]) else f"\x00{row}"
        if who not in rows_of:
            rows_of[who] = []
        rows_of[who] += [row]
    taken: "list[int]" = []
    passed: "list[int]" = []
    for who in rows_of:
        if len(rows_of[who]) <= many - len(taken):
            taken += rows_of[who]
        else:
            passed += rows_of[who]
    return taken + passed


def level_columns(zone: "dict[str, object]", names: "typing.Collection[str]") -> "list[str]":
    """Every column `placed_by_dates` and `durations_written` read for the dates ``names``, once each: each chain that
    ends or begins on one of them and holds a tie (its two dates, the columns the tie reads and those it places), and
    each stored duration of one of them (its number and its two dates)."""
    found = _object(zone)
    entries = _object(found["columns"])
    out: "list[str]" = []
    for name in _chains_on(found, names):
        view = dict(found)
        view["order"] = [name]
        out += [name, _chain_reference(entries, name)] + tie_columns(view)
    if out and "person" in found and isinstance(found["person"], str) and found["person"]:
        out += [found["person"]]
    for rule in _durations_on(found, names):
        out += [_word(rule["column"]), _word(rule["start"]), _word(rule["end"])]
    return [name for at, name in enumerate(out) if name not in out[:at]]


def _chains_on(found: "dict[str, object]", names: "typing.Collection[str]") -> "list[str]":
    """The tied chains of a zone that end or begin on one of the dates ``names`` and place a column of the row."""
    entries = _object(found["columns"])
    out: "list[str]" = []
    for name in [_word(each) for each in typing.cast("list[object]", found["order"])]:
        chain = _object(entries[name])["chain"]
        if isinstance(chain, dict) and (name in names or _word(chain["reference"]) in names) and "tie" in chain:
            tie = _object(chain["tie"])
            if "dependents" in tie and tie["dependents"]:
                out += [name]
    return out


def _durations_on(found: "dict[str, object]", names: "typing.Collection[str]") -> "list[dict[str, object]]":
    """The stored durations of a zone counted from or to one of the dates ``names``, in the short units."""
    rules = [_object(rule) for rule in typing.cast("list[object]", found["durations"])] if "durations" in found else []
    return [rule for rule in rules if not is_long(rule) and (_word(rule["start"]) in names or _word(rule["end"]) in names)]


def numbers_counted(zone: "dict[str, object]", names: "typing.Collection[str]") -> "list[str]":
    """The stored numbers of a zone counted from or to one of the dates ``names``, in any unit (`durations_of`)."""
    rules = [_object(rule) for rule in typing.cast("list[object]", zone["durations"])] if "durations" in zone else []
    return [_word(rule["column"]) for rule in rules if _word(rule["start"]) in names or _word(rule["end"]) in names]


def numbers_beside(zone: "dict[str, object]", gathered: Census, names: "typing.Collection[str]", rows_used: "list[int]",
                   sources: "list[TieSource]") -> "list[str]":
    """The stored numbers counted from or to one of the dates ``names`` that stand where both dates do and nowhere else
    (the days to a death, on the rows of those who died), on `SIDE_SHARE` of the rows holding the one and of those holding
    the other, `PARENT_LEAST_ROWS` rows of them or more. Read on the ties' rows, as `durations_of` reads them."""
    out: "list[str]" = []
    for rule in _durations_on(_object(zone), names):
        dates = [gathered.days_of[_word(rule["start"])], gathered.days_of[_word(rule["end"])]]
        for source in [source for source in sources if source.name == rule["column"]]:
            stands = [value is not None for value in _source_values(source, list(range(len(rows_used))))]
            both = [dates[0][row] != _ABSENT and dates[1][row] != _ABSENT for row in rows_used]
            met = sum([held and dated for held, dated in zip(stands, both)])
            out += [source.name] if _alike(met, sum(stands), sum(both)) else []
    return out


def filled_by(gathered: Census, names: "list[str]", rows_used: "list[int]",
              sources: "list[TieSource]") -> "dict[str, dict[str, object]]":
    """For each date of ``names`` some rows lack, the column that says which rows hold it (a death date, the rows of the
    patients whose outcome is a death: lane DATES, plan P4-D647): a label, by its levels held beside the date more often
    than not; else a column of one value a person, by being filled (a cause of death: no level is then named). Its rows
    are the date's rows on `SIDE_SHARE` of the ones and of the others, `PARENT_LEAST_ROWS` rows of them or more. The
    column with the fewest rows on the wrong side, the first of the table among equals; a date no column decides is left
    out. Read on the ties' rows, as `cuts_of` reads them; the levels are the ones the floor's people hold
    (`TieSource.levels`)."""
    out: "dict[str, dict[str, object]]" = {}
    places = list(range(len(rows_used)))
    dated_of = {name: [gathered.days_of[name][row] != _ABSENT for row in rows_used] for name in names}
    lacking = [name for name in names if False in dated_of[name]]
    best = {name: len(places) for name in lacking}
    for source in [source for source in sources if source.kind != "number"] if lacking else []:
        words = _source_spellings(source, places)
        for name in lacking:
            held = {_bare(level): [0, 0] for level in source.levels}
            for word, dated in zip(words, dated_of[name]):
                if word in held:
                    held[word][1 if dated else 0] += 1
            levels = [level for level in held if held[level][1] > held[level][0]]
            met, every = sum([held[level][1] for level in levels]), sum([sum(held[level]) for level in levels])
            wrong = sum(dated_of[name]) + every - 2 * met
            if _alike(met, every, sum(dated_of[name])) and wrong < best[name]:
                best[name] = wrong
                out[name] = {"column": source.name, "levels": levels}
    left = [name for name in lacking if name not in out]
    persons = [gathered.keys[row] for row in rows_used] if gathered.keys is not None and left else []
    for source in sources if persons else []:
        cells = ([f"{value!r}" if value is not None else "" for value in _source_values(source, places)]
                 if source.kind == "number" else _source_spellings(source, places))
        stands = [_stands(cell) for cell in cells]
        for name in left:
            met = sum([dated and held for dated, held in zip(dated_of[name], stands)])
            wrong = sum(dated_of[name]) + sum(stands) - 2 * met
            if _alike(met, sum(stands), sum(dated_of[name])) and wrong < best[name] and _one_a_person(cells, persons):
                best[name] = wrong
                out[name] = {"column": source.name, "levels": []}
    return out


def _alike(met: int, first: int, second: int) -> bool:
    """Whether two sets of rows, `met` of them in both, are one set but for `SIDE_SHARE`."""
    return met >= max(PARENT_LEAST_ROWS, SIDE_SHARE * max(first, second))


def words_among(cells: "list[str]", levels: "typing.Collection[str]") -> "list[bool]":
    """The rows a column's cell, trimmed, is one of ``levels`` on; the rows it is filled on where none is named."""
    among = frozenset(levels)
    return [_bare(cell) in among if among else _stands(_bare(cell)) for cell in cells]


# WHO HOLDS A DATE AND WHETHER IT FALLS INSIDE A CUT, READ OFF THE OTHER COLUMNS OF THE LINE (lane DATES, plan P4-D648). A
# death date one a patient had nothing to do with an age that changes from row to row: on an invented table of 21,000
# operations the odds of a death rose by a third with every ten years of age and in the twin by nothing, and once a yes for
# a death within thirty days followed the twin's own dates it had lost the same. So the record keeps, for such a date, which
# terms of the patient's row beside it (its last operation) tell who holds it and for whom it stands inside each cut, and
# one logistic fit of each on all of them (`HELD_PULL`: a term that parts the patients for good settles too).
HELD_PULL = 0.01
# The twin's own holders are read on at most this many of its lines (`told_fit`).
TOLD_LINES = 20_000
# The rows of a twin's unit are as alike as the real ones where they are within this of them (`told_over`).
LIKE_NEAR = 0.05
_FILLED = "\x00filled "


def _filled_source(source: TieSource, lines: "list[int]") -> TieSource:
    """A label's being filled as a column of its own, whose cells hold a number or none."""
    return number_source(_FILLED + source.name, [1.0 if _stands(word) else None for word in _source_spellings(source, lines)])


def _stands(cell: str) -> bool:
    """Whether a trimmed cell holds a value: not blank, nor a spelling of no value."""
    return bool(cell) and not parsing.is_missing_text(cell)


def lines_told(sources: "list[TieSource]", held: "list[bool]", within: "list[list[bool]]") -> "dict[str, object] | None":
    """What the other columns of a line tell of a date: which lines hold it (`held`) and on which it stands inside each cut
    (`within`), read off `sources`, a cell a line.

    ``terms``: those any of these yes or no reads by the ties' forward fit (`_forward_tie`). ``alike``: those that stand
    where the date does and nowhere else, or the other way about (a yes for the dead, a cause of death), kept apart: they
    tell who holds it and nothing about when. ``holds``: the log odds of holding it on ``terms`` then ``alike`` (None
    where fewer than `TIE_LEAST_CELLS` lines hold it or lack it); ``within``: those of each cut on ``terms``. None where
    no term tells anything. A fixed function of its inputs; its size follows the terms, never the lines."""
    lines = list(range(len(held)))
    every = sources + [_filled_source(source, lines) for source in sources if source.kind != "number"]
    source_of = {source.name: source for source in every}
    outcomes = [[1.0 if yes else 0.0 for yes in outcome] for outcome in [held] + within]
    told = [min(sum(outcome), len(lines) - sum(outcome)) >= TIE_LEAST_CELLS for outcome in outcomes]
    offered: "list[list[object]]" = []
    alike: "list[list[object]]" = []
    for term in _candidate_terms(every, lines, set()) if True in told else []:
        apart = _word(term[1]) != _TIE_SCORE and told[0]
        for picked in (lines[::max(1, len(lines) // CUT_PROBE)], lines) if apart else ():
            other = sum([value != outcomes[0][line] for value, line in zip(
                _term_values(term, source_of[_word(term[0])], picked), picked)])
            least = sum([outcomes[0][line] for line in picked])
            apart = min(other, len(picked) - other) <= (1.0 if picked is lines else 3.0) * (1.0 - SIDE_SHARE) * min(
                least, len(picked) - least)
            if not apart:
                break
        if apart:
            alike += [term]
        else:
            offered += [term]
    terms: "list[list[object]]" = []
    for outcome, tells in zip(outcomes, told):
        fitted = _forward_tie(every, lines, outcome, offered) if tells and offered else None
        terms += [term for term in (fitted[0] if fitted is not None else []) if term not in terms]
    if not terms and not alike:
        return None
    values = [[1.0 for _line in lines]] + [_term_values(term, source_of[_word(term[0])], lines) for term in terms]
    more = [_term_values(term, source_of[_word(term[0])], lines) for term in alike]
    fits = [_logistic_fit(values + (more if at == 0 else []), outcome, HELD_PULL) if told[at] else None
            for at, outcome in enumerate(outcomes)]
    return {"terms": terms, "alike": alike, "holds": fits[0], "within": fits[1:]}


def told_column(term: "list[object]") -> str:
    """The column a term of `lines_told` reads."""
    name = _word(term[0])
    return name[len(_FILLED):] if name[:len(_FILLED)] == _FILLED else name


def told_columns(told: "dict[str, object]") -> "list[str]":
    """The columns `told_values` reads for what `lines_told` found, once each."""
    out: "list[str]" = []
    for term in typing.cast("list[list[object]]", told["terms"]) + typing.cast("list[list[object]]", told["alike"]):
        out += [told_column(term)] if told_column(term) not in out else []
    return out


def _likeness(values: "list[float]", units: "list[int]") -> "tuple[float, float, list[float], list[int]]":
    """How alike the values on the rows of a unit are (``units``, the unit of each, under nought for none): one where they
    are one value, nought where they have nothing to do with each other; then their mean, the sum of each unit's
    distances from it, and each unit's rows."""
    rows = [row for row in range(len(units)) if units[row] >= 0]
    count = max([units[row] for row in rows]) + 1 if rows else 0
    mean = math.fsum([values[row] for row in rows]) / max(1, len(rows))
    summed, squared, many = [0.0] * count, [0.0] * count, [0] * count
    for row in rows:
        away = values[row] - mean
        summed[units[row]] += away
        squared[units[row]] += away * away
        many[units[row]] += 1
    could = math.fsum([(held - 1) * square for held, square in zip(many, squared)])
    alike = math.fsum([total * total - square for total, square in zip(summed, squared)])
    return min(max(alike / could, 0.0), 1.0) if could > 0.0 else 1.0, mean, summed, many


def told_alike(told: "dict[str, object]", sources: "list[TieSource]", units: "list[int]", least: int) -> "list[float | None]":
    """How alike the rows of a unit are in each term of `lines_told` (`_likeness`; one for the severity at admission on the
    tests of a stay), read off ``sources``, whose cells stand on rows of ``units``; None for a term they do not hold, and
    where fewer than ``least`` units have two of the rows."""
    lines = list(range(len(units)))
    out: "list[float | None]" = []
    for term in typing.cast("list[list[object]]", told["terms"]) + typing.cast("list[list[object]]", told["alike"]):
        like: "float | None" = None
        for source in [source for source in sources if source.name == told_column(term)]:
            read = source if _word(term[0]) == source.name else _filled_source(source, lines)
            found, _mean, _summed, many = _likeness(_term_values(term, read, lines), units)
            like = found if sum([1 for held in many if held > 1]) >= least else None
        out += [like]
    return out


def told_over(values: "list[float]", units: "list[int]", beside: "list[int]", like: float) -> "list[float]":
    """A term's value for each unit, from its value on the unit's row ``beside`` a date and on its others (``units``, each
    row's unit, under nought for none), where the rows of a real unit are ``like`` each other (`told_alike`) and this
    twin's are less so: a severity it writes several of in a stay.

    The row's own distance from the mean and a share of the others', such that the value goes with that row as its own
    does, and with each other row as far as the real rows go together: all of it where they hold one value. A date given
    by it then goes with every row of the unit as the real date does. The row's own where the twin's rows are as alike
    (`LIKE_NEAR`)."""
    share, mean, summed, many = _likeness(values, units)
    if like <= share + LIKE_NEAR:
        return [values[row] for row in beside]
    out: "list[float]" = []
    for unit, row in enumerate(beside):
        own = values[row] - mean
        carried = (like - share) / ((1.0 - share) * (1.0 + (many[unit] - 1) * share))
        out += [mean + own * (1.0 - carried * (many[unit] - 1) * share) + carried * (summed[unit] - own)]
    return out


def told_values(terms: "list[list[object]]", cells: "dict[str, list[str]]", lines: int) -> "list[list[float]]":
    """The value of each of ``terms`` on each of a twin's lines, the intercept's ones first; `cells` holds the columns
    `told_columns` names, a cell a line."""
    every = list(range(lines))
    out = [[1.0 for _line in every]]
    for term in terms:
        name = _word(term[0])
        if name[:len(_FILLED)] == _FILLED:
            out += [[1.0 if _stands(_bare(cell)) else 0.0 for cell in cells[name[len(_FILLED):]]]]
        else:
            out += [_term_values(term, TieSource(name, "", cells[name], [], []), every)]
    return out


def told_scores(values: "list[list[float]]", coefficients: "list[float]") -> "list[float]":
    """The log odds a fit gives each line."""
    if len(values) != len(coefficients):
        raise DatesError("The inside record's dates zone holds a fit of another number of terms than it names.")
    out = [0.0 for _line in values[0]]
    for beta, column in zip(coefficients, values):
        out = [score + beta * value for score, value in zip(out, column)]
    return out


def told_fit(values: "list[list[float]]", outcome: "list[float]", lines: "list[int]") -> "list[float]":
    """The log odds of an outcome of a twin's lines (one or nought, or a chance between the two) on their `told_values`,
    read on at most `TOLD_LINES` of ``lines``, at least one, and given for every line; the same for each where no fit
    settles."""
    picked = lines[::max(1, len(lines) // TOLD_LINES)]
    own = [outcome[line] for line in picked]
    fitted = _logistic_fit([[column[line] for line in picked] for column in values], own, HELD_PULL)
    if fitted is None:
        return [_log_odds(math.fsum(own) / len(own)) for _line in outcome]
    return told_scores(values, fitted)


def _log_odds(share: float) -> float:
    """The log odds of a share, held off nought and one."""
    held = min(max(share, 1e-6), 1.0 - 1e-6)
    return chain_walk.natural_log(held / (1.0 - held))


def told_among(some: "list[float]", every: "list[float]") -> "list[float]":
    """The log odds that a line of a larger set stands in the smaller one inside it, from the log odds of each: of a death
    within thirty days among all who die."""
    out: "list[float]" = []
    for one, whole in zip(some, every):
        shares = [1.0 / (1.0 + chain_walk.exponential(-min(max(score, -30.0), 30.0))) for score in (one, whole)]
        out += [_log_odds(shares[0] / shares[1])]
    return out


def told_with(odds: "list[float]", values: "list[list[float]]", shares: "list[float]", lines: "list[int]") -> "list[float]":
    """The log odds ``odds`` of each line, moved by what its own share says beyond the lines like it on `told_values`: of
    the distances a patient's death can take, those ending within thirty days of an operation it left hospital three weeks
    after are few. ``shares`` is read on ``lines``, one at least."""
    usual = told_fit(values, shares, lines)
    out = list(odds)
    for line in lines:
        out[line] += _log_odds(shares[line]) - usual[line]
    return out


def _moved_beside(cells: "list[str]", both: "list[bool]", holes: "tuple[str, ...]") -> "list[str]":
    """A stored number's cells dealt to the rows that hold both its dates (`both`): a number on another row changes
    places with a blank on one of these; what either side has left over takes a copy of the column's own numbers or
    blanks, in turn. As they stand where the column holds no number or no blank."""
    stands = [_plain_value(cell) is not None for cell in holes_blanked(cells, holes)]
    numbers = [row for row in range(len(cells)) if stands[row]]
    blanks = [row for row in range(len(cells)) if not stands[row]]
    if not numbers or not blanks:
        return cells
    wanting = [row for row in blanks if both[row]]
    spare = [row for row in numbers if not both[row]]
    out = list(cells)
    for at, row in enumerate(wanting):
        out[row] = cells[spare[at] if at < len(spare) else numbers[at % len(numbers)]]
    for at, row in enumerate(spare):
        out[row] = cells[wanting[at] if at < len(wanting) else blanks[at % len(blanks)]]
    return out


def placed_by_dates(zone: "dict[str, object]", names: "typing.Collection[str]", cells: "dict[str, list[str]]", rows: int,
                    seed: int, exclude: "typing.Collection[str]" = (),
                    holes: "dict[str, tuple[str, ...]] | None" = None) -> "dict[str, list[str]]":
    """The columns the gap to one of the dates ``names`` places (`_dependents_of`: a result by the days since the
    operation), dealt again on the gaps the twin's dates now hold; no date is written. For the dates `inside_levels`
    writes, which `tied_again` never moves. `cells`, `exclude` and `holes` as `tied_again` reads them; a chain whose dates
    or whose tie's columns are missing from `cells` is left. Same inputs, same cells."""
    found = _object(zone)
    _versioned(found)
    entries = _object(found["columns"])
    chained = [name for name in _chains_on(found, names) if name in cells and _chain_reference(entries, name) in cells]
    moments: "dict[str, tuple[list[int], list[int]]]" = {}
    for name in chained:
        for each in (name, _chain_reference(entries, name)):
            if each not in moments:
                moments[each] = moments_of_column(zone, each, cells[each], holes[each] if holes and each in holes else ())
    out: "dict[str, list[str]]" = {}
    if chained:
        _placed_by_gaps(found, moments, {}, chained, dict(cells), rows, seed, frozenset(exclude), out)
    return out


def durations_written(zone: "dict[str, object]", names: "typing.Collection[str]", cells: "dict[str, list[str]]",
                      rows: int, seed: int, exclude: "typing.Collection[str]" = (),
                      holes: "dict[str, tuple[str, ...]] | None" = None,
                      beside: "typing.Collection[str]" = ()) -> "dict[str, list[str]]":
    """The numbers the real table stores as the gap between two dates (`durations_of`), one of them a date of ``names``,
    written as the gap between the two dates of the twin's row, on the share of rows the real table holds the rule on;
    one of ``beside`` (`numbers_beside`) first moved to the rows that hold both dates.

    `durations_held` places the later date by the number; a date one a patient or one a stay cannot be placed by a number
    that differs from row to row, so there the number follows the date. Written on a row that holds the number and both
    dates and does not hold the rule yet, in the figures after the point the column writes (`_figures_after`), by the
    rule's unit and rounding. A column of ``exclude`` is left. Same inputs, same cells."""
    found = _object(zone)
    _versioned(found)
    entries = _object(found["columns"])
    out: "dict[str, list[str]]" = {}
    for rule in _durations_on(found, names) if DURATIONS_HELD else []:
        number, first, second = _word(rule["column"]), _word(rule["start"]), _word(rule["end"])
        if int(typing.cast(int, rule["sign"])) < 0:
            first, second = second, first
        if number in exclude or number not in cells or first not in cells or second not in cells:
            continue
        walls: "list[list[tuple[int, int, int] | None]]" = []
        for name in (first, second):
            entry = _object(_object(entries[name])["reading"])
            reading = Reading(_word(entry["kind"]), _word(entry["member"]))
            seen = holes_blanked(cells[name], holes[name] if holes and name in holes else ())
            walls += [[_wall_of(cell, reading) if _bare(cell) else None for cell in seen]]
        unit, mode = _unit_ticks(_word(rule["unit"])), _word(rule["mode"])
        places, offset = int(typing.cast(int, rule["places"])), int(typing.cast(int, rule["offset"]))
        share = int(typing.cast(int, rule["share"]))
        state = _stream(seed, number, "duration")
        own = _moved_beside(cells[number], [None not in ends for ends in zip(walls[0], walls[1])],
                            holes[number] if holes and number in holes else ()) if number in beside else cells[number]
        least, most = _figures_after(own)
        written = list(own)
        moved = own != cells[number]
        for row in range(rows):
            drawn = _uniform(state)
            begin, end = walls[0][row], walls[1][row]
            if (share < PER and drawn * PER >= share) or begin is None or end is None:
                continue
            value = _plain_value(own[row])
            gap = _unit_gap(begin[0], -1, end[0], -1, unit) if unit == 1 else _unit_gap(
                _utc(begin)[0], _utc(begin)[1], _utc(end)[0], _utc(end)[1], unit)
            if value is None or gap is None or _held_as(value, gap, mode, places, offset):
                continue
            scale = 10 ** places
            scaled = gap * scale
            whole = int((scaled + (0.5 if mode == "round" else 1e-9)) // 1.0)
            if mode == "ceil":
                whole = -int((1e-9 - scaled) // 1.0)
            written[row] = _figures_written(whole + offset * scale, places, least, most)
            moved = True
        if moved:
            out[number] = written
    return out


def _utc(wall: "tuple[int, int, int]") -> "tuple[int, int]":
    """A date's day and tick as an instant, its offset from UTC (seconds east) taken off; as written with no clock."""
    day, tick, offset = wall
    if tick < 0 or offset == 0:
        return day, tick
    instant = day * DAY_TICKS + tick - offset * TICKS
    return instant // DAY_TICKS, instant % DAY_TICKS


def _figures_after(cells: "list[str]") -> "tuple[int, int]":
    """The fewest and the most figures a column's plain numbers write after the point (0 and 0 where none does)."""
    least, most = -1, 0
    for cell in cells:
        if _plain_value(cell) is None:
            continue
        after = _after_the_point(cell)
        least = after if least < 0 else min(least, after)
        most = max(most, after)
    return max(least, 0), most


def _after_the_point(cell: object) -> int:
    """How many figures a plain number writes after its point (0 for none, or for one written with an exponent)."""
    if not isinstance(cell, str):
        raise DatesError("A number was read from a cell that is not text.")
    text = cell.strip()
    point = text.find(".")
    return len(text) - point - 1 if point >= 0 and _figures(text[point + 1:]) else 0


def _figures_written(value: int, places: int, least: int, most: int) -> str:
    """A number given in units of its last of `places` decimals, written with at most `most` figures after the point and
    no trailing nought past `least` of them."""
    figures = f"{abs(value)}"
    while len(figures) <= places:
        figures = "0" + figures
    whole, after = (figures[:len(figures) - places], figures[len(figures) - places:]) if places else (figures, "")
    while len(after) > least and (len(after) > most or after[len(after) - 1:] == "0"):
        after = after[:len(after) - 1]
    while len(after) < least:
        after += "0"
    return ("-" if value < 0 else "") + whole + ("." + after if after else "")
