"""THE HOLDS NARROWED FOR THE INSIDE RECORD (lane IN-7, plan P4-D501): a column or a spelling is held only as an identifier or a Safe Harbor element.

WHY. The description holds back what a shared page could not show: a
level 1 to 10 people hold is pooled or listed by a fixed rule, a column
whose identifier question was answered otherwise may still be held as
record numbers when a few people write it another way (plan P4-D486
(6)(a)). The inside record never leaves the computer and the twin is
the only thing Safe Harbor binds (the owner, 2026-11-15 and 2026-11-18).
So the record, read inside at describe time, narrows those holds; the
twin keeps every Safe Harbor rule: identifiers are made up, never a real
one (the description's twin's own), dates are the dates zone's, ages are
capped at 90 -- and since lane FIXG1 (plan P4-D602) the twin keeps the
tool's own rule that a value fewer than 11 people hold is never written
as it stands: the record carries a label's spelling only where the
floor's people hold it.

WHAT IT NARROWS.

* `carried_spec`: a label column the relations zone models (an ordinary
  label: not an identifier, no Safe Harbor top code, no key) carries
  every real spelling of its `LEVEL_CAP` commonest that the product's
  readers let through (`held_spelling`): not a person's details, a date,
  an age that could be past 89 (lane TYPES-25: an age under 90 is no
  Safe Harbor element), a run of `FIGURE_RUN` figures or more (a record
  number, a ZIP code) -- AND THAT THE FLOOR'S PEOPLE HOLD (lane FIXG1,
  plan P4-D602: no value fewer than 11 people hold is written in the
  twin, a column the person released included); the description's
  published spellings stay carried as before.
  The relations zone may then model any of them as a level and draws
  the rest from their real counts (`inside_relations.encode_label`).
  A column whose name says it holds an identifier element carries
  nothing new, but a column named as a key alone carries the spellings
  the floor of people share (lane CAT-D); a label the description counted
  in people the record does not read carries nothing new (lane FIXB1's
  pool; lane FIXG1's other columns so counted).
* `narrowed_spec`: a column the description holds as record numbers
  although the person answered it a measurement (`forced_measurements`
  of the description's settings), whose name names no identifier and
  that no declaration or person question makes an identifier, is
  modelled as a number; capped at 90 where its name says age, where the
  description top-codes it, or where every number it holds could be an
  age (0 to 125) and its name names no measurement (lane RX-1's reading,
  HIPAA first; a name opening with a count word names none where its
  numbers read as ages, `taxonomy.named_as_a_measurement_of`, the owner's
  rulings of 2026-12-12 and 2026-12-14). A column with any cell of `FIGURE_RUN` figures in a row
  (a ZIP code, a record number) or reading as a date stays held: it may
  be a Safe Harbor element whatever its identifier answer says.

Nothing here is drawn: it runs at describe time, inside, on the real
table's cells, and decides what the record holds. It prints nothing.
"""

import dataclasses

from synthtwin import inside_relations, taxonomy, twin_checks

# A label's spellings read, commonest first (the marginals zone's own cap).
LEVEL_CAP = 1000
# A spelling holding this many figures in a row is held (a record number, a ZIP code, a telephone's digits).
FIGURE_RUN = 5
# The largest number an age can be, for a held column's numbers read as possible ages.
AGE_MOST = 125
_FIGURES = "0123456789"
# Why the description keeps a column as record numbers (`inside_relations.column_spec`).
_HELD_AS_RECORD_NUMBERS = (inside_relations.AN_IDENTIFIER, "its kind (identifier) is drawn by the description")


def _bare(text: object) -> str:
    if not isinstance(text, str):
        raise TypeError("synthtwin reads a table's cells as text only.")
    return text.strip()


def _figure_run(text: str) -> int:
    longest = 0
    run = 0
    for character in text:
        if character in _FIGURES:
            run += 1
            longest = max(longest, run)
        else:
            run = 0
    return longest


def held_spelling(text: object) -> bool:
    """Whether a real spelling of an ordinary label stays held: it reads as a person's details, a date, an age that
    could be past 89, or a long run of figures.

    AN AGE UNDER 90 IS NO SAFE HARBOR ELEMENT (lane TYPES-25): a spelling naming an age is held only where it could
    name one past 89 years (`taxonomy.could_name_an_age_past_89`: no figure, a number at or past 89.9959, a nought
    written as a letter, an age past 89 in words, a band past 89). An age's unit letters are a duration's and a
    score's too (`PT10H42M`, `25w3d`, `E1V1M1`), and holding every one of them left those columns' rare spellings
    uncarried, their rows written as the published spellings: the longest durations, the earliest gestational ages and
    the rarest coma scores were missing from the twin.
    """
    bare = _bare(text)
    if not bare:
        return False
    if _figure_run(bare) >= FIGURE_RUN:
        return True
    if twin_checks.read_date(bare) is not None or twin_checks.a_persons_detail(bare):
        return True
    return taxonomy.ages_named_in_cells([bare], False, frozenset()) and taxonomy.could_name_an_age_past_89(bare)


def carried_spec(spec: inside_relations.ColumnSpec, block: object, cells: "list[str]",
                 persons: "list[int] | None", floor: int,
                 counted_elsewhere: bool = False) -> inside_relations.ColumnSpec:
    """A modelled label column's spec carrying every real spelling the readers let through that at least ``floor``
    different people hold; any other spec as it is.

    THE FLOOR OF PEOPLE FOR EVERY CARRIED SPELLING (lane FIXG1, plan
    P4-D602; round 3 of the public-data trials, class G4: the tool's rule
    that a value fewer than 11 people hold is never written, held for a
    label the person released). A spelling the description does not
    publish is carried only where at least ``floor`` different people hold
    it (``persons``, each row's person; each row its own where it is None,
    so a table naming no person counts rows): on a perioperative device
    table the description published no device description at all (the
    patient layer held the column) and the record carried its 1,000
    commonest real descriptions, 395 of them held by fewer than 11
    patients, which the twin wrote on 22,274 rows. Where the description
    counted the column in subjects the record does not read
    (``counted_elsewhere``: a key held as record numbers while its
    question is open, a candidate of the open person question) and the
    record reads no person column, nothing new is carried: a spelling few
    of those people hold, pooled and never named, is never written again
    (as Codex's review of release 40h, item 3, keeps a label's tail out
    of the text zone there); so too a label whose pool the description
    counted in people (its block's `pool_in_people`, plan P4-D453; lane
    FIXB1).

    A COLUMN NAMED AS AN IDENTIFIER carries nothing new, but a column
    named as a key alone (lane CAT-D: an item's key `V01` to `V40`, its
    block emptied by the patient layer) carries the spellings the floor's
    people hold: a key that many people share is no person's, and its rows
    past the relations zone's level cap had been written blank. A name
    that also says a person, a person's names, an address, a place, a
    coordinate or a device's numbers carries nothing new. A floor of
    nought (a test's; no product run has one) floors nothing: an ordinary
    label carries every spelling the readers let through, a key-named
    column or a pool counted in people nothing new. The floor is passed
    by every caller (no floor parameter defaults to a number of its own:
    tests/test_stage3_default_floor.py).
    """
    if spec.kind != inside_relations.LABEL or not isinstance(block, dict):
        return spec
    if "top_coded" in block and block["top_coded"]:
        return spec
    named = twin_checks.named_as_an_identifier(spec.name)
    if named and not _named_as_a_key_alone(spec.name) and not spec.layer_held:
        return spec
    in_people = "pool_in_people" in block and bool(block["pool_in_people"])
    if floor <= 0:
        # ...A FLOOR OF NOUGHT (no product run has one: `cli._text_zone_floor` reads the smallest group, eleven or
        # more) floors nothing: an ordinary label carries every spelling the readers let through, as before lane
        # FIXG1, and a column named as a key or a pool counted in people nothing new.
        if named or in_people:
            return spec
        floor = 1
    if persons is None and (in_people or counted_elsewhere):
        return spec
    counts: "dict[str, int]" = {}
    people: "dict[str, list[int]]" = {}
    for row in range(len(cells)):
        cell = cells[row]
        if not _bare(cell):
            continue
        counts[cell] = (counts[cell] if cell in counts else 0) + 1
        person = persons[row] if persons is not None and row < len(persons) else row
        known = people[cell] if cell in people else []
        if len(known) < floor and person not in known:
            people[cell] = known + [person]
    if named and not _named_as_a_key_alone(spec.name):
        # A PERSON-NAMED LABEL THE PATIENT LAYER HOLDS (lane FEW, plan P4-D701): a surgeon's column the person said to
        # keep. The rows' description publishes its names, the description written none (its block is emptied), so
        # past the thirty names the relations zone models nothing filled a row: of ninety surgeons the twin wrote
        # thirty, and 46 per cent of its rows were blank. The published names alone are carried, each held by at
        # least ``floor`` different people; no other name is.
        kept = tuple(cell for cell in spec.spellings if cell in people and len(people[cell]) >= floor)
        return dataclasses.replace(spec, spellings=kept, carried=True) if kept else spec
    ranked = sorted((-counts[cell], cell) for cell in counts)
    published = set(spec.spellings)
    added: "list[str]" = []
    for _negative, cell in ranked[:LEVEL_CAP]:
        if cell not in published and not held_spelling(cell) and len(people[cell]) >= floor:
            added += [cell]
    return dataclasses.replace(spec, spellings=spec.spellings + tuple(added), carried=True)


def _named_as_a_key_alone(name: str) -> bool:
    """Whether a column's name says a key and no other identifier element: not a person, a person's names, an address
    part, a place, a coordinate or a device's numbers (`twin_checks.named_as_an_identifier`'s other readers)."""
    from synthtwin import asking

    return asking.named_as_a_key(name) and not (
        asking.names_a_person(name) or taxonomy.named_as_persons_names(name)
        or taxonomy.named_as_an_address_part(name) or taxonomy.named_as_a_place(name)
        or taxonomy.named_as_a_coordinate(name) or taxonomy.named_as_device_numbers(name)
    )


def _named_list(settings: object, key: str) -> "list[str]":
    found = settings[key] if isinstance(settings, dict) and key in settings else None
    out: "list[str]" = []
    if isinstance(found, list):
        for each in found:
            if isinstance(each, str):
                out += [each]
    return out


def narrowed_spec(spec: inside_relations.ColumnSpec, block: object, settings: object,
                  cells: "list[str]") -> inside_relations.ColumnSpec:
    """A column held as record numbers though the person answered it a measurement, read as a number; any other spec as it is."""
    if spec.kind or spec.why_kept not in _HELD_AS_RECORD_NUMBERS:
        return spec
    if spec.name not in _named_list(settings, "forced_measurements"):
        return spec
    if spec.name in _named_list(settings, "forced_identifiers") or spec.name in _named_list(settings, "person_columns"):
        return spec
    if twin_checks.named_as_an_identifier(spec.name):
        return spec
    # A cell holding five figures in a row (a ZIP code, a record number) or reading as a date keeps the column
    # held: such a column may be a Safe Harbor element whatever its identifier answer says.
    for cell in cells:
        bare = _bare(cell)
        if bare and (_figure_run(bare) >= FIGURE_RUN or twin_checks.read_date(bare) is not None):
            return spec
    top = 0
    if isinstance(block, dict) and "top_coded" in block and isinstance(block["top_coded"], int):
        top = block["top_coded"]
    if taxonomy.named_as_an_age(spec.name):
        top = 90
    # ...a name opening with a count word read with its values (the owner's rulings of 2026-12-12 and 2026-12-14).
    if not top and not taxonomy.named_as_a_measurement_of(spec.name, cells, False, frozenset({""})):
        wrapper = inside_relations.common_wrapper(cells)
        ages = True
        seen = False
        for cell in cells:
            bare = _bare(cell)
            if not bare:
                continue
            found = inside_relations.wrapped(bare) if wrapper is not None else None
            value = inside_relations.number_of(found[1] if found is not None else bare)
            if value is None:
                continue
            seen = True
            if value < 0.0 or value > AGE_MOST:
                ages = False
                break
        if seen and ages:
            top = 90
    return inside_relations.ColumnSpec(spec.name, spec.place, inside_relations.NUMBER, top, (), "", fixed=spec.fixed)
