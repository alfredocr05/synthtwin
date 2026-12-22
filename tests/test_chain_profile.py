"""The chain's profile side, behind its switch (lane CHa, plan P4-D418; contract 4.6b, NOT IN FORCE).

THE GATE OF LANE CHa. Stage 6's first layer is built, but invariant S12
stands until the landing that ships stage 6 whole: `synthtwin profile`
never turns the chain on, so every shipped description, summary and
twin is byte for byte today's. The chain runs only where a caller hands
its switch to `chain.describe` or to the command's entry point. This
file holds:

- SWITCH OFF IS TODAY'S BYTES, and switch on adds the chain alone: the
  switched description is the unswitched one with `statistical` filled;
- a RE-PROFILE reproduces the description byte for byte (one table, one
  name, one key);
- the method page's cases MADE LIVE (`tests/test_chain_method_page.py`
  computed them by hand; here the product decides them): RULE WE on
  Codex's 133-row table, RULE W1 on the red team's part C and in full
  through a derived family, the content hash's framing, the sample of
  equal rows, a step's word before and after one more eligible column
  and across floors, the whole-description digest;
- A RAISE NEVER FORCES: a time-and-event pair and the screen's seeds
  change an option's weight and never which options are eligible;
- the KEY FILE's mode and the LEDGER's refusals and warning, each in
  its `os.name == 'nt'` form too, and the key reaching no output;
- the LOADER's invariants S23 to S28 on a switched description, each
  red on a mutation of it;
- ONE MUTANT RED PER RULE: the floor, W3, NE, W1, WE, the `L0` merge and
  the draw's uniform share, each case computed both ways.

Every fixture is invented here; the key is a fixed test key.
"""

import fractions
import io
import json
import os
import pathlib
import random

import pytest

import fixtures
import workbooks

from synthtwin import (
    asking,
    chain,
    chain_moments,
    chain_check,
    chain_rules,
    cli,
    contract,
    errors,
    installation,
    profile,
    reading,
    taxonomy,
)

FLOOR = 11
TEST_KEY = bytes(range(32))


def _csv(header: "list[str]", rows: "list[list[str]]") -> str:
    out = io.StringIO()
    out.write(",".join(header) + "\n")
    for row in rows:
        out.write(",".join(row) + "\n")
    return out.getvalue()


def _clinic(n_rows: int = 800, seed: int = 7) -> str:
    """An invented clinic table: ages, a group, a blood pressure, a follow-up time and its event."""
    draw = random.Random(seed)
    rows: "list[list[str]]" = []
    for place in range(n_rows):
        age = draw.randint(18, 90)
        gender = draw.choice(["F", "M"])
        group = draw.choice(["a", "b", "c", "d"])
        pressure = "" if draw.random() < 0.05 else f"{round(100 + age * 0.5 + draw.gauss(0, 12), 1)}"
        died = "1" if draw.random() < 0.1 + age / 300 else "0"
        days = f"{draw.randint(1, 400)}"
        rows += [[f"P{place:05d}", f"{age}", gender, group, pressure, days, died]]
    return _csv(["record", "age", "gender", "group", "pressure", "followup_days", "event"], rows)


def _describe(tmp_path: pathlib.Path, text: str, name: str = "clinic", key: bytes = TEST_KEY, floor: int = FLOOR):
    settings = taxonomy.Settings(small_cell_floor=floor)
    tmp_path.mkdir(parents=True, exist_ok=True)
    table_path = fixtures.write(tmp_path, f"{name}.csv", text)
    table = reading.read_table(str(table_path), small_cell_floor=floor)
    document = profile.build_document(table, settings, [], [], [])
    return table, document, settings, chain.describe(table, document, settings, chain.ChainSwitch(name, key, rows_per_person=chain.ROWS_UNASKED))


def _profile(folder: pathlib.Path, table: str, run: "cli.ChainRun | None", capsys, *more: str) -> "tuple[int, str]":
    capsys.readouterr()
    # No switch handed in: the run as it was before the landing that ships
    # stage 6 (the internal `unswitched` setting, plan P4-D464).
    code = cli.main(["profile", table, *more], chain=run, unswitched=run is None)
    captured = capsys.readouterr()
    return code, captured.out + captured.err


# -- SWITCH OFF IS TODAY'S BYTES; SWITCH ON ADDS THE CHAIN ALONE ----------


def test_switch_off_writes_todays_bytes_and_switch_on_adds_only_the_chain(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    off_folder = tmp_path / "off"
    on_folder = tmp_path / "on"
    off_folder.mkdir()
    on_folder.mkdir()
    text = _clinic()
    fixtures.write(off_folder, "clinic.csv", text)
    fixtures.write(on_folder, "clinic.csv", text)
    monkeypatch.chdir(off_folder)
    code, _said = _profile(off_folder, "clinic.csv", None, capsys)
    assert code == 0
    monkeypatch.chdir(on_folder)
    data = tmp_path / "data"
    code, said = _profile(on_folder, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=str(data)), capsys)
    assert code == 0
    assert "How columns go together:" in said
    off = json.loads((off_folder / "clinic-profile.json").read_text(encoding="utf-8"))
    on = json.loads((on_folder / "clinic-profile.json").read_text(encoding="utf-8"))
    assert off["relationships"]["statistical"] is None
    assert on["relationships"]["statistical"] is not None
    on["relationships"]["statistical"] = None
    assert on == off
    # The summary is the same text either way, and no unswitched file names the chain.
    assert (off_folder / "clinic-profile.txt").read_bytes() == (on_folder / "clinic-profile.txt").read_bytes()
    questions_off = json.loads((off_folder / "clinic-questions.json").read_text(encoding="utf-8"))
    questions_on = json.loads((on_folder / "clinic-questions.json").read_text(encoding="utf-8"))
    assert "between_columns" not in questions_off
    assert questions_on["between_columns"]["add"] == [] and questions_on["between_columns"]["drop"] == []
    del questions_on["between_columns"]
    assert questions_on == questions_off
    # The unswitched run made no key, no record and no lock anywhere.
    assert not (off_folder / "data").exists()
    # The loader as it read before the landing (S12 word for word, the
    # unswitched setting's) refuses the switched description; the shipped
    # loader reads its chain (plan P4-D464).
    with pytest.raises(errors.ProfileError) as refused:
        contract.load_profile(str(on_folder / "clinic-profile.json"), chain=False)
    assert "statistical" in str(refused.value)
    assert contract.load_profile(str(on_folder / "clinic-profile.json")).relationships.switched


def test_a_re_profile_reproduces_the_description_byte_for_byte(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    fixtures.write(tmp_path, "clinic.csv", _clinic())
    run = cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=str(tmp_path / "data"))
    assert _profile(tmp_path, "clinic.csv", run, capsys)[0] == 0
    first = (tmp_path / "clinic-profile.json").read_bytes()
    assert _profile(tmp_path, "clinic.csv", run, capsys, "--replace")[0] == 0
    assert (tmp_path / "clinic-profile.json").read_bytes() == first
    loaded = contract.load_profile(str(tmp_path / "clinic-profile.json"), chain=True)
    assert loaded.n_rows == 800


def test_the_key_reaches_no_output(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    fixtures.write(tmp_path, "clinic.csv", _clinic())
    data = tmp_path / "data"
    code, said = _profile(tmp_path, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=str(data)), capsys)
    assert code == 0
    key = (data / installation.KEY_FILE).read_bytes()
    assert len(key) == 32
    hex_key = "".join(f"{byte:02x}" for byte in key)
    for output in ("clinic-profile.json", "clinic-profile.txt", "clinic-questions.json"):
        body = (tmp_path / output).read_bytes()
        assert key not in body and hex_key.encode("ascii") not in body
    assert hex_key not in said
    ledger = (data / installation.LEDGER_FILE).read_text(encoding="utf-8")
    assert hex_key not in ledger and installation.fingerprint(key) in ledger


# -- THE LEDGER: ONE DESCRIPTION PER TABLE AND NAME (4.6b.4) --------------


def test_the_ledger_refuses_a_second_name_and_warns_on_a_name_reused(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    fixtures.write(tmp_path, "clinic.csv", _clinic())
    fixtures.write(tmp_path, "other.csv", _clinic(seed=8))
    data = str(tmp_path / "data")
    assert _profile(tmp_path, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=data), capsys)[0] == 0
    code, said = _profile(tmp_path, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, name="renamed", folder=data), capsys, "--replace")
    assert code == 1
    assert "summarised before under the name 'clinic'" in said and "--name clinic" in said
    code, said = _profile(tmp_path, "other.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, name="clinic", folder=data), capsys)
    assert code == 0
    assert "A different table was summarised before under the name 'clinic'" in said


@pytest.mark.parametrize("os_name", ["posix", "nt"])
def test_the_ledger_decides_each_case_in_both_forms(tmp_path, monkeypatch, os_name):
    if os_name == "posix" and os.name == "nt":
        # Windows reports every file as 0o666 and every folder as 0o777, so
        # the POSIX form's mode check reads the real file system's answer
        # nowhere here; the mode test below runs it where modes exist.
        monkeypatch.setattr(installation, "_mode_is_private", lambda path, os_name: True)
        monkeypatch.setattr(installation, "_folder_is_private", lambda path, os_name: True)
    folder = installation.data_folder(
        os_name=os_name,
        environ={"LOCALAPPDATA": str(tmp_path / "local"), "XDG_DATA_HOME": str(tmp_path / "xdg")},
        home=str(tmp_path),
        platform="linux",
    )
    if os_name == "nt":
        assert folder == pathlib.Path(tmp_path / "local", "synthtwin")
    else:
        assert folder == pathlib.Path(tmp_path / "xdg", "synthtwin")
    opened = installation.open_installation(folder, os_name=os_name)
    assert not opened.refusal and len(opened.key) == 32
    assert any("synthtwin made a new secret file on this computer" in line for line in opened.lines)
    entry = installation.Entry("clinic", "c1", installation.fingerprint(opened.key), "d1", True)
    installation.record(opened, entry)
    installation.release(opened)
    again = installation.open_installation(folder, os_name=os_name)
    assert again.key == opened.key and again.entries == (entry,)
    decide = installation.decide
    assert decide(again, "clinic", "c1", "d1", True).verdict == installation.PROCEED
    changed = decide(again, "clinic", "c1", "d2", True)
    assert changed.verdict == installation.REFUSE and "--replace-description" in changed.words
    assert decide(again, "clinic", "c1", "d2", True, replace=True).verdict == installation.PROCEED
    other_name = decide(again, "renamed", "c1", "d1", True)
    assert other_name.verdict == installation.REFUSE and "--name clinic" in other_name.words
    reused = decide(again, "clinic", "c2", "d3", True)
    assert reused.verdict == installation.WARN
    other_key = installation.Opened(again.folder, bytes(32), again.entries, (), "", False)
    assert decide(other_key, "clinic", "c1", "d1", True).verdict == installation.REFUSE
    # Two descriptions that both publish nothing between columns are the base product's.
    plain = installation.Opened(again.folder, again.key, (installation.Entry("t", "c9", entry.fingerprint, "d8", False),), (), "", False)
    assert decide(plain, "t", "c9", "d9", False).verdict == installation.PROCEED
    # One run at a time: a second open finds the lock the first holds.
    blocked = installation.open_installation(folder, os_name=os_name)
    assert "Another synthtwin run is making a summary" in blocked.refusal
    installation.release(blocked)
    assert (folder / installation.LOCK_FILE).exists()
    installation.release(again)
    assert not (folder / installation.LOCK_FILE).exists()
    # A ledger without its key is refused before anything is read.
    installation.key_path(folder).unlink()
    missing = installation.open_installation(folder, os_name=os_name)
    assert "is missing, but this computer has summarised tables before" in missing.refusal
    installation.release(missing)
    renewed = installation.open_installation(folder, new_key=True, os_name=os_name)
    assert not renewed.refusal and renewed.key != opened.key
    installation.release(renewed)
    # A damaged ledger is refused.
    (folder / installation.LEDGER_FILE).write_text("{", encoding="utf-8", newline="\n")
    damaged = installation.open_installation(folder, os_name=os_name)
    assert "cannot be read" in damaged.refusal
    installation.release(damaged)


@pytest.mark.skipif(os.name == "nt", reason="Windows keeps no POSIX mode: files read 0o666 and folders 0o777")
def test_a_key_file_others_can_read_is_refused_on_posix(tmp_path):
    folder = tmp_path / "data"
    opened = installation.open_installation(folder, os_name="posix")
    installation.release(opened)
    key_file = installation.key_path(folder)
    assert key_file.stat().st_mode & 0o777 == 0o600
    assert folder.stat().st_mode & 0o777 == 0o700
    # Read OR write by the group or by others is refused (4.6b.4): each bit alone.
    for mode in (0o644, 0o640, 0o604, 0o620, 0o602, 0o610, 0o601):
        key_file.chmod(mode)
        refused = installation.open_installation(folder, os_name="posix")
        assert "can be read or changed by other accounts" in refused.refusal, oct(mode)
        installation.release(refused)
    key_file.chmod(0o600)
    kept = installation.open_installation(folder, os_name="posix")
    assert not kept.refusal and kept.key == opened.key
    installation.release(kept)
    key_file.chmod(0o644)
    # The nt form reads no POSIX mode: the folder is the user's own local data.
    accepted = installation.open_installation(folder, os_name="nt")
    assert not accepted.refusal
    installation.release(accepted)


def test_the_digest_reads_the_whole_description_less_its_stamp():
    statistical = {"chain": []}
    at_11 = {"settings": {"small_cell_floor": 11}, "columns": [{"x": 1}], "relationships": {"statistical": statistical}, "created_with": "1"}
    at_12 = {"settings": {"small_cell_floor": 12}, "columns": [{"x": 2}], "relationships": {"statistical": statistical}, "created_with": "1"}
    newer = dict(at_11)
    newer["created_with"] = "2"
    assert installation.description_digest(at_11) != installation.description_digest(at_12)
    assert installation.description_digest(at_11) == installation.description_digest(newer)
    assert installation.publishes_between(at_11)
    assert not installation.publishes_between({"relationships": {"statistical": None}})


# -- THE CONTENT HASH AND THE SAMPLE (4.6b.8) -----------------------------


def _hashes(tmp_path: pathlib.Path, name: str, text: str) -> "list[bytes]":
    table = reading.read_table(str(fixtures.write(tmp_path, name, text)), small_cell_floor=FLOOR)
    return chain.row_hashes(table)[0]


def test_framing_keeps_two_rows_apart_that_separator_bytes_join(tmp_path):
    first = _hashes(tmp_path, "a.csv", '"A","B"\n"x\x1eB\x1fy","z"\n')
    second = _hashes(tmp_path, "b.csv", '"A","B"\n"x","y\x1eB\x1fz"\n')
    assert first != second


def test_the_content_hash_is_free_of_row_and_column_order_and_reads_names(tmp_path):
    rows = [[f"{place}", f"{place % 3}"] for place in range(50)]
    base = chain.content_hash(_hashes(tmp_path, "a.csv", _csv(["a", "b"], rows)))
    shuffled = rows[25:] + rows[:25]
    assert chain.content_hash(_hashes(tmp_path, "b.csv", _csv(["a", "b"], shuffled))) == base
    swapped = [[row[1], row[0]] for row in rows]
    assert chain.content_hash(_hashes(tmp_path, "c.csv", _csv(["b", "a"], swapped))) == base
    assert chain.content_hash(_hashes(tmp_path, "d.csv", _csv(["a", "renamed"], rows))) != base


def test_a_workbook_and_a_csv_of_one_table_give_one_hash(tmp_path):
    book = tmp_path / "book.xlsx"
    book.write_bytes(workbooks.plain_book(40))
    from_book = reading.read_table(str(book), small_cell_floor=FLOOR)
    names = list(from_book.column_names)
    columns = [reading.column_values(from_book, place) for place in range(len(names))]
    rows = [[columns[place][row] for place in range(len(names))] for row in range(from_book.n_rows)]
    from_text = _hashes(tmp_path, "book.csv", _csv(names, rows))
    assert chain.content_hash(chain.row_hashes(from_book)[0]) == chain.content_hash(from_text)


def test_a_table_read_whole_and_one_read_in_groups_give_one_hash_a_row(tmp_path, monkeypatch):
    # The row walk (a table held whole) and the column walk (a table read
    # in groups of columns) are two routes to one hash a row, and to one
    # record of the rows holding nothing (plan P4-D418).
    rows = [[f"{place}", "" if place % 4 else "x", f"{place % 3}", ""] for place in range(60)]
    path = tmp_path / "groups.csv"
    path.write_text(_csv(["b", "a", "c", "d"], rows), encoding="utf-8", newline="\n")
    whole = reading.read_table(str(path), small_cell_floor=FLOOR)
    monkeypatch.setattr(reading, "GROUP_BYTES", 1)
    grouped = reading.read_table(str(path), small_cell_floor=FLOOR, in_groups=True)
    assert whole.source is None and grouped.source is not None and grouped.columns == []
    assert chain.row_hashes(whole) == chain.row_hashes(grouped)


def test_the_sample_takes_exactly_its_rows_however_many_repeat():
    first = bytes(32)
    second = bytes([1] * 32)
    hashes = [first] * 2000 + [second] * 2000
    taken = chain.sample_rows(hashes, list(range(4000)), 400)
    assert len(taken) == 400 and len(set(taken)) == 400
    share = len([at for at in taken if at < 2000])
    assert 150 < share < 250
    assert len(chain.sample_rows(hashes, list(range(4000)), 10000)) == 4000


# -- THE DRAW'S WORDS AND ITS CHOICE (4.6b.4) -----------------------------


def test_one_more_eligible_column_changes_every_word_and_a_floor_none():
    before = ["age", "group", "stay", "died"]
    after = ["age", "group", "record_answered", "stay", "died"]
    same = sum(
        chain.step_word(TEST_KEY, "clinic", "place", step, before)
        == chain.step_word(TEST_KEY, "clinic", "place", step, after)
        for step in range(40)
    )
    assert same == 0
    # The floor is no input of a word.
    assert chain.step_word(TEST_KEY, "clinic", "place", 3, before) == chain.step_word(TEST_KEY, "clinic", "place", 3, list(before))
    # Another name, other words.
    assert chain.step_word(TEST_KEY, "other", "place", 3, before) != chain.step_word(TEST_KEY, "clinic", "place", 3, before)


def test_the_stated_exponential_is_the_polynomial_the_page_states():
    assert chain_rules.stated_exponential(0.0) == 1.0
    assert chain_rules.stated_exponential(5000.0) == 0.0
    for y in (0.5, 1.0, 2.0, 10.0, 30.0, 700.0):
        exact = fractions.Fraction(1)
        term = fractions.Fraction(1)
        for k in range(1, 200):
            term = term * fractions.Fraction(-y) / k
            exact += term
        if y <= 30.0:
            # The stated polynomial is deterministic, not correctly rounded: its
            # degree-13 remainder stays under 1e-13 of the value.
            assert abs(chain_rules.stated_exponential(y) - float(exact)) <= 1e-13 * float(exact)
    assert chain_rules.TAYLOR[0] == 1.0 and chain_rules.TAYLOR[1] == -0.6931471805599453


def test_the_uniform_share_reaches_an_option_of_no_weight():
    """A word whose top 30 bits are clear places the option at (U2 * m) >> 64 whatever the weights.

    Mutant: the weighted choice alone, which never places an option of
    weight 0.0."""
    weights = [1.0, 0.0, 0.0, 0.0]
    word = bytes(4) + bytes([3]) + bytes(3) + bytes([0xC0]) + bytes(7)
    assert chain_rules.choose(word, weights) == 3
    weighted = bytes([255]) + bytes(7) + bytes([0xC0]) + bytes(7)
    assert chain_rules.choose(weighted, weights) == 0


# -- THE METHOD PAGE'S CASES, MADE LIVE ------------------------------------


def _codex_census_table() -> str:
    """Codex's 133 rows: three presence columns, 33 records holding nothing (11 each place)."""
    cells = {"000": 0, "001": 22, "100": 22, "101": 6, "010": 11, "011": 11, "110": 11, "111": 17}
    rows: "list[list[str]]" = []
    for code in ("000", "001", "010", "011", "100", "101", "110", "111"):
        for _copy in range(cells[code]):
            rows += [["1" if code[0] == "1" else "", "1" if code[1] == "1" else "", "1" if code[2] == "1" else ""]]
    empty = [["", "", ""]] * 11
    return _csv(["a", "b", "c"], empty + rows[:50] + empty + rows[50:] + empty)


def test_rule_we_refuses_every_root_pair_on_codexs_census_table(tmp_path, monkeypatch):
    """Codex's item 1, decided by the product: the census of records holding nothing leaves no
    tabled row blank in all three columns, so every root pair whose cell bound at the blank cell
    exceeds `Z + P` (here 0) is refused, and no chain is published. Mutant: no RULE WE."""
    _table, document, _settings, chained = _describe(tmp_path, _codex_census_table(), name="census")
    assert chain_rules.records_holding_nothing(document) == 33
    assert chained.statistical is None
    assert chained.counts["we_refusals"] > 0
    monkeypatch.setattr(chain_rules, "blank_record_room", lambda _document, _floor: 10**9)
    _table, _document, _settings, mutant = _describe(tmp_path / "m", _codex_census_table(), name="census")
    assert mutant.counts["we_refusals"] == 0


def _scale(column: str, totals: "list[int]", l1: "list[int]", l2: "list[int]") -> chain_rules.Ladder:
    names = tuple(((f"b{at}",),) for at in range(len(totals)))
    return chain_rules.Ladder(
        column,
        names,
        (tuple(range(len(totals))), tuple(l1), tuple(l2)),
        (len(totals), max(l1) + 1, max(l2) + 1),
        tuple(totals),
        tuple(True for _total in totals),
    )


def test_w1_in_full_refuses_a_confinement_through_a_derived_family():
    """Codex's item 2 on 100 rows, decided by `w1_refusals`: C's first band (its six absent cells
    merged in, a group) admits A at 0 and 2, two bands of A's L2, so the pairs holding A pass; but
    the family {D | A} sends both to D's first band, so "the six AND D below 15" is fixed at 6.
    The chain is written as a junction tree with D's family last, the same published zeros.
    Mutant: the shortcut reading only the pairs holding A, which passes."""
    scales = {
        "c": _scale("c", [50, 50], [0, 1], [0, 1]),
        "a": _scale("a", [25, 25, 25, 25], [0, 1, 2, 3], [0, 0, 1, 1]),
        "d": _scale("d", [50, 50], [0, 1], [0, 1]),
    }
    chain_of = [
        chain_rules.Family("c", 0, (), None, (50, 50)),
        chain_rules.Family("a", 0, (("c", 0),), 0, (25, 0, 25, 0, 0, 25, 0, 25)),
        chain_rules.Family("d", 0, (("a", 0),), 1, (25, 0, 0, 25, 25, 0, 0, 25)),
    ]
    groups = {"c": {0}}
    assert ("c", 0, "d") in chain_rules.w1_refusals(chain_of, scales, groups)
    assert chain_rules.w1_refusals(chain_of[:2], scales, groups) == []


def test_w1_refuses_the_red_teams_part_c_and_its_mutant_passes():
    """The red team's part C: `n_zero` 6 inside a band of 25 rows reading post-op (25, 0) fixes
    "day 0 AND post-op 0" at 6. W1 refuses the family; the design's own clause read at L0 beside
    an L0-cut parent whose two cells share one L2 band (case 1 of 4.6b.9 (c)) passes."""
    scales = {
        "day": _scale("day", [25, 75], [0, 1], [0, 1]),
        "post": _scale("post", [50, 50], [0, 1], [0, 1]),
    }
    families = [
        chain_rules.Family("day", 0, (), None, (25, 75)),
        chain_rules.Family("post", 0, (("day", 0),), 0, (25, 0, 25, 50)),
    ]
    assert ("day", 0, "post") in chain_rules.w1_refusals(families, scales, {"day": {0}})
    # Case 1: a parent cut at L0 whose two non-zero cells beside the band lie below its median.
    scales["dose"] = _scale("dose", [25, 25, 25, 25], [0, 1, 2, 3], [0, 0, 1, 1])
    case_one = [
        chain_rules.Family("day", 0, (), None, (25, 75)),
        chain_rules.Family("dose", 0, (("day", 0),), 0, (12, 13, 0, 0, 13, 12, 25, 25)),
    ]
    design_clause = len([cell for cell in case_one[1].table[0:4] if cell]) >= 2
    assert design_clause
    assert ("day", 0, "dose") in chain_rules.w1_refusals(case_one, scales, {"day": {0}})


def test_the_fast_check_agrees_with_the_full_check_on_every_option(tmp_path, monkeypatch):
    """`chain._w1_holds` reads only the pairs holding a new child (adding a family whose child is
    new never narrows an earlier support, S25). On random small tables, for every option a search
    weighs, the fast answer equals `w1_refusals` read in full over the chain with the option placed.
    Mutant: a fast check that reads nothing, which passes options the full check refuses."""
    original = chain._w1_holds
    asked = [0, 0]

    def both(search, clamps, anchor_at, anchor, child, parents, levels, table):
        fast = original(search, clamps, anchor_at, anchor, child, parents, levels, table)
        parent_rows = tuple((parents[at], levels[at + 1]) for at in range(len(parents)))
        if anchor is None:
            parent = parents[0]
            totals = tuple(chain_rules.totals_at(search.scales[parent], levels[1]))
            placed = [
                chain_rules.Family(parent, levels[1], (), None, totals),
                chain_rules.Family(child, levels[0], parent_rows, 0, table),
            ]
        else:
            placed = list(clamps.support.families) + [
                chain_rules.Family(child, levels[0], parent_rows, anchor_at, table)
            ]
        groups = {family.child: set(search.columns[family.child].groups) for family in placed}
        full = chain_rules.w1_refusals(placed, search.scales, groups) == []
        assert fast == full
        asked[0] += 1
        asked[1] += 0 if full else 1
        return fast

    monkeypatch.setattr(chain, "_w1_holds", both)
    for seed in range(3):
        draw = random.Random(seed)
        rows = []
        for _place in range(1500):
            a = draw.randint(0, 40)
            b = a + draw.randint(0, 10) if draw.random() < 0.7 else draw.randint(0, 60)
            c = draw.choice(["x", "y", "z"]) if a < 30 else "x"
            # z holds exactly seven zeros, a small group in its lowest band, and w
            # reads one level all through that band: a confinement W1 refuses.
            z = 0 if _place < 7 else draw.randint(1, 100)
            w = "u" if z < 10 else draw.choice(["u", "v"])
            rows += [[f"{a}", f"{b}", c, f"{z}", w]]
        _describe(tmp_path / f"s{seed}", _csv(["a", "b", "c", "z", "w"], rows), name=f"w{seed}")
    assert asked[0] > 50
    assert asked[1] > 0


def test_a_raise_never_forces_an_option(tmp_path, monkeypatch):
    """Time-and-event pairs and the screen's seeds change weights only: the root step offers the
    same eligible options, in the same order, with and without them (4.6b.3), and only scores move.
    Mutant: a raise that drops options below a weight, which changes the list."""
    text = _clinic(600)
    seen: "list[list[tuple[str, tuple[str, ...], tuple[int, ...], fractions.Fraction]]]" = []
    original = chain._root_options

    def recording(search, x0, room):
        options = original(search, x0, room)
        seen.append([(option.child, option.parents, option.levels, option.score) for option in options])
        return options

    monkeypatch.setattr(chain, "_root_options", recording)
    _describe(tmp_path / "with", text)
    monkeypatch.setattr(chain, "time_event_pairs", lambda _blocks, _eligible: frozenset())
    monkeypatch.setattr(chain, "screen_seeds", lambda _columns: ())
    _describe(tmp_path / "without", text)
    raised, plain = seen
    assert [entry[:3] for entry in raised] == [entry[:3] for entry in plain]
    assert any(first[3] != second[3] for first, second in zip(raised, plain))


def test_a_time_and_event_pair_is_read_from_roles_and_names():
    blocks = [
        {"name": "followup_days", "role": "count"},
        {"name": "event", "role": "binary"},
        {"name": "age", "role": "count"},
        {"name": "gender", "role": "binary"},
    ]
    pairs = chain.time_event_pairs(blocks, ["followup_days", "event", "age", "gender"])
    assert pairs == frozenset({("followup_days", "event"), ("event", "followup_days")})


# -- ONE MUTANT RED PER RULE ------------------------------------------------


def test_rule_w3_coarsens_a_member_that_fails_the_product_of_the_others():
    """A child of 4 bands of 30 beside a parent of 4: 30 < 11 x 4, so the child goes coarser.
    Mutant: no W3, which offers L0 and so a table with cells under the floor."""
    child = _scale("child", [30, 30, 30, 30], [0, 1, 2, 3], [0, 0, 1, 1])
    parent = _scale("parent", [30, 30, 30, 30], [0, 0, 1, 1], [0, 0, 1, 1])
    margins = chain_rules.parent_cells({"parent": parent}, ("parent",), None)
    offered = chain_rules.offered_levels([child, parent], [0, 0], [1, 0], margins, 120, FLOOR)
    assert offered is not None and offered != [0, 0]
    assert offered[0] >= 1 or offered[1] >= 1


def test_rule_ne_coarsens_until_every_expected_cell_reaches_the_floor_and_one():
    """Two columns of 30 and 970 rows in 1,000: W3 holds (30 >= 11 x 2), but the expected cell
    30 x 30 / 1,000 is under 12, so NE coarsens the parent (ties to the earlier in schema order)
    until it holds. Mutant: no NE, which offers both at L0."""
    child = _scale("child", [30, 970], [0, 1], [0, 1])
    parent = _scale("parent", [30, 970], [0, 1], [0, 0])
    margins = chain_rules.parent_cells({"parent": parent}, ("parent",), None)
    offered = chain_rules.offered_levels([child, parent], [0, 0], [1, 0], margins, 1000, FLOOR)
    assert offered == [0, 2]


def test_the_floor_refuses_a_table_with_a_cell_of_one_to_ten():
    assert chain._floored((0, 11, 25), FLOOR)
    assert not chain._floored((0, 10, 25), FLOOR)


def test_the_l0_merge_leaves_every_total_nought_or_at_least_the_floor():
    """A number column's bands of 40, 5, 40, 0 and 30: the empty band joins its neighbour and the
    band of 5 joins its smaller neighbour. Mutant: no merge, which prints 5."""
    start = chain_rules.Starting(
        ("missing", (None, "p10"), ("p10", "p50"), ("p50", "p75"), ("p75", None)),
        ((-3, 0, 1, 2, 3), (-3, 0, 0, 1, 2), (-3, 0, 0, 1, 1)),
        (False, True, True, True, True),
        False,
        (1.0, 5.0, 7.0),
    )
    merged = chain_rules.merge_ladder("x", start, [40, 5, 40, 0, 30], FLOOR)
    assert merged is not None
    assert all(total == 0 or total >= FLOOR for total in merged.totals)
    assert sum(merged.totals) == 115
    assert 5 not in merged.totals


def test_the_score_is_pearsons_chi_square_less_its_degrees_of_freedom():
    table = [30, 10, 10, 30]
    expected = 4 * (10 * 10) / 20  # each (O - E)^2 / E with E = 20
    assert chain_rules.score(table, 2, 2) == fractions.Fraction(int(expected)) - 1
    assert chain_rules.score([20, 20, 20, 20], 2, 2) == -1


# -- THE LOADER'S INVARIANTS S23 TO S28 ------------------------------------


def _switched_document(tmp_path: pathlib.Path) -> "dict[str, object]":
    _table, document, _settings, chained = _describe(tmp_path, _clinic())
    assert chained.statistical is not None
    # Every writer of a switched description goes through `chain.with_rules` (LANE RO RULINGS 2 (4), plan P4-D464).
    written = chain.with_rules(document, chained)
    return written


def test_the_loader_accepts_the_chain_and_refuses_each_mutation(tmp_path):
    document = _switched_document(tmp_path)
    chain_check.check(document)
    statistical = document["relationships"]["statistical"]

    def refused(change) -> str:
        mutated = json.loads(json.dumps(document))
        change(mutated["relationships"]["statistical"])
        with pytest.raises(errors.ProfileError) as caught:
            chain_check.check(mutated)
        return str(caught.value)

    def small_cell(st):
        for family in st["chain"]:
            for row in family["table"]:
                for at in range(len(row)):
                    if row[at] >= FLOOR + 2:
                        row[at] = 5
                        return

    assert "S25" in refused(small_cell)
    assert "S23" in refused(lambda st: st["ladder"][0]["totals"].__setitem__(0, st["ladder"][0]["totals"][0] + 1))
    assert "S27" in refused(lambda st: st["words"].reverse())
    assert "S28" in refused(lambda st: st["rules"].append({"kind": "order"}))
    assert "S26" in refused(lambda st: st["chain"][1].__setitem__("slopes", {"parents": [], "sigma": 0}))
    assert "S24" in refused(lambda st: st["procedure"].__setitem__("k_max", 4))
    # The owner's rule B of 2026-11-02 (plan P4-D455): the chain's description
    # carries rule B's moments, which tests/test_moment_rule_b.py holds; the
    # rules and the withheld class stay empty.
    assert statistical["moments"]["rule"] == "B" and statistical["rules"] == []


def test_the_loader_reads_the_chain_only_behind_its_switch(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    fixtures.write(tmp_path, "clinic.csv", _clinic())
    assert _profile(tmp_path, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=str(tmp_path / "data")), capsys)[0] == 0
    described = str(tmp_path / "clinic-profile.json")
    assert contract.load_profile(described, chain=True).n_columns == 7
    # The shipped loader reads it (plan P4-D464); the loader as it read
    # before that landing (the unswitched setting's) refuses it.
    assert contract.load_profile(described).n_columns == 7
    with pytest.raises(errors.ProfileError):
        contract.load_profile(described, chain=False)


# -- WHAT A SWITCHED DESCRIPTION PUBLISHES ---------------------------------


def test_every_published_count_is_nought_or_at_least_the_floor(tmp_path):
    _table, document, _settings, chained = _describe(tmp_path, _clinic())
    statistical = chained.statistical
    assert statistical is not None
    for entry in statistical["ladder"]:
        assert all(total == 0 or total >= FLOOR for total in entry["totals"])
    for family in statistical["chain"]:
        assert family["slopes"] is None
        for row in family["table"]:
            assert all(cell == 0 or cell >= FLOOR for cell in row)
    # Rule B's moments (plan P4-D455): every count they publish is 0 or at least the floor too.
    moments = statistical["moments"]
    assert moments["rule"] == "B" and statistical["withheld"] == [] and statistical["rules"] == []
    assert all(entry["n"] >= FLOOR for entry in moments["columns"])
    assert all(pair is None or pair[1] >= FLOOR for line in moments["correlations"] for pair in line)
    assert all(group[0] == 0 or group[0] >= FLOOR for entry in moments["within"] for group in entry["groups"])
    assert statistical["procedure"] == chain_rules.procedure_record(800)


def test_a_table_of_several_rows_per_person_gets_no_chain(tmp_path):
    rows = [[f"P{place // 3:04d}", f"{place % 50}", "a" if place % 2 else "b"] for place in range(600)]
    settings = taxonomy.Settings()
    table_path = fixtures.write(tmp_path, "visits.csv", _csv(["person", "value", "kind"], rows))
    table = reading.read_table(str(table_path), small_cell_floor=FLOOR)
    document = profile.build_document(table, settings, ["person"], [], [])
    chained = chain.describe(table, document, settings, chain.ChainSwitch("visits", TEST_KEY, rows_per_person=chain.ROWS_UNASKED))
    assert chained.statistical is None
    assert any("several rows per person" in note for note in chained.notes)


# -- THE MOMENT LAYER'S INPUTS (4.6d, never published while its gate is closed) --


def test_the_second_code_reads_the_rungs_probability_scale():
    """Contract 4.6d.1's example: with lo and hi at p01 and p99, p05 takes code 10, p10 23, p20 49,
    p50 128 and p95 245 (the first build's equal share of codes gave p05 18 and p95 237)."""
    rungs = {f"p{k:02d}": float(k * k) for k in range(1, 100)}
    block = {"name": "x", "role": "continuous", "n_used_in_statistics": 5000, "n_present": 5000,
             "percentiles": {key: rungs[key] for key in ("p01", "p05", "p10", "p25", "p50", "p75", "p90", "p95", "p99")},
             "percentiles_between": {key: rungs[key] for key in rungs if key not in ("p01", "p05", "p10", "p25", "p50", "p75", "p90", "p95", "p99")}}
    codes = chain_moments.codes_of(block)
    assert codes is not None and codes.lo == "p01" and codes.hi == "p99" and codes.second is not None
    expected = {"p05": 10, "p10": 23, "p20": 49, "p50": 128, "p95": 245}
    for key, code in expected.items():
        assert chain_moments.second_code(codes, fractions.Fraction(rungs[key])) == code
    assert chain_moments.linear_code(codes, fractions.Fraction(1)) == 0
    assert chain_moments.linear_code(codes, fractions.Fraction(9801)) == 255


def test_the_moment_inputs_are_computed_and_nothing_of_them_is_published(tmp_path):
    """The strict-proof route's inputs (4.6d.1 to 4.6d.4) are computed and none is published: the
    description's `moments` holds rule B's object alone (the owner's rule B of 2026-11-02, plan
    P4-D455, which supersedes the witness for moments; tests/test_moment_rule_b.py holds it)."""
    _table, document, _settings, chained = _describe(tmp_path, _clinic())
    assert chained.statistical is not None and chained.statistical["moments"]["rule"] == "B"
    assert "regions" not in chained.statistical["moments"] and "sums" not in chained.statistical["moments"]
    inputs = chained.moments
    assert inputs is not None and inputs["classes_published"] == []
    assert inputs["codes"] and inputs["offers"] and inputs["regions"]
    # Every offered mean meets rule M3 in its home family: a cell of its pure bands is 0 or at least 2f.
    statistical = chained.statistical
    for offer in inputs["offers"]:
        family = statistical["chain"][offer["family"]]
        names = [family["child"]] + [parent["column"] for parent in family["parents"]]
        assert offer["column"] in names
    # Each band sum is the code total of that band's rows: re-derived here from the sums alone.
    band_sums = [one for one in inputs["sums"] if one["class"] == "band"]
    cell_sums = [one for one in inputs["sums"] if one["class"] == "mean"]
    assert band_sums and cell_sums
    for one in cell_sums:
        assert isinstance(one["value"], int) and one["value"] >= 0
    # The published description holds none of them.
    text = json.dumps(statistical)
    assert "sums" not in text and "offers" not in text


# -- REPAIR 1: RULE W1'S OWN-FACT GROUPS, THE MERGE, THE BOUNDARIES ---------


def _number_block(**extra: object) -> "dict[str, object]":
    """An invented count column's block: rungs 10 to 90, no other fact unless given."""
    rungs = {key: float(key[1:]) for key in chain_rules.NUMBER_RUNGS[0]}
    block: "dict[str, object]" = {"name": "x", "role": "count", "percentiles": rungs, "n_zero": 0, "mode": None, "mode_count": 0, "n_distinct_values": 90}
    block.update(extra)
    return block


def _groups_of(block: "dict[str, object]", totals: "list[int] | None" = None) -> "set[int]":
    start = chain_rules.starting_bands(block, (False, False, False))
    assert start is not None
    ladder = chain_rules.merge_ladder("x", start, totals or [50] * len(start.names), FLOOR)
    assert ladder is not None
    return chain_rules.small_group_bands(block, start, ladder, FLOOR)


EVERY_BAND = set(range(12))


@pytest.mark.parametrize(
    "source, extra, expected",
    [
        ("n_zero", {"n_zero": 5}, {0}),
        ("mode_count", {"mode": 55.0, "mode_count": 4}, {6}),
        ("heaped", {"heaped": {"5": 30}}, EVERY_BAND),
        ("a tail of a few rows", {"tails": {"high": {"percent": 98, "rows": 5, "values": []}}}, EVERY_BAND),
        ("six or fewer values", {"n_distinct_values": 4}, EVERY_BAND),
        ("none", {}, set()),
    ],
)
def test_each_own_fact_source_marks_its_band(source, extra, expected):
    """4.6b.3's list, one source a case beside nothing else (skeptic 1's item 5, mutants M16 to M21):
    each source read alone marks exactly its band, or every value band where the facts do not place it."""
    assert _groups_of(_number_block(**extra)) == expected, source


def test_a_merged_band_holds_the_sub_band_it_took_in():
    """Mutant M18: a merged `L0` band not marked."""
    totals = [50] * 12
    totals[3] = 5
    start = chain_rules.starting_bands(_number_block(), (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, totals, FLOOR)
    merged = [at for at in range(len(ladder.l0)) if len(ladder.l0[at]) > 1]
    assert len(merged) == 1
    assert chain_rules.small_group_bands(_number_block(), start, ladder, FLOOR) == set(merged)


def test_a_date_tail_of_a_few_rows_marks_every_value_band():
    """Mutant M22: a date or clock tail's own facts not read."""
    rungs = dict(zip(chain_rules.NINE_RUNGS[0], ["2021-01-05", "2021-02-01", "2021-03-01", "2021-04-01", "2021-06-01", "2021-08-01", "2021-10-01", "2021-11-01", "2021-12-01"]))
    block = {"name": "d", "role": "datetime", "date_percentiles": rungs, "low_tail": {"boundary": "2021-01-02", "rows": 5, "values": None}}
    start = chain_rules.starting_bands(block, (False, False, False))
    ladder = chain_rules.merge_ladder("d", start, [50] * len(start.names), FLOOR)
    assert chain_rules.small_group_bands(block, start, ladder, FLOOR) == set(range(len(ladder.l0)))
    block["low_tail"] = {"boundary": "2021-01-02", "rows": 40, "values": None}
    assert chain_rules.small_group_bands(block, start, ladder, FLOOR) == set()


def test_the_l0_merge_takes_a_band_of_exactly_the_floor_less_one():
    """Mutant M10: a merge at `floor - 1`, which leaves a printed `L0` total of exactly ten."""
    totals = [50] * 12
    totals[5] = FLOOR - 1
    start = chain_rules.starting_bands(_number_block(), (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, totals, FLOOR)
    assert len(ladder.l0) == 11 and FLOOR - 1 not in ladder.totals
    totals[5] = FLOOR
    assert len(chain_rules.merge_ladder("x", start, totals, FLOOR).l0) == 12


def test_the_l0_merge_joins_equal_neighbours_to_the_earlier():
    """4.6b.2 as amended: ties go to the earlier neighbour (mutant M11)."""
    totals = [50] * 12
    totals[1], totals[2], totals[3] = 40, 5, 40
    start = chain_rules.starting_bands(_number_block(), (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, totals, FLOOR)
    assert ladder.totals[1] == 45 and ladder.totals[2] == 40


def test_the_label_merge_keeps_every_band_between_the_two_smallest(tmp_path):
    """Skeptic 1's item 2: one blank cell beside a binary column of 425 and 375 merges with the
    smaller level and keeps the larger, so the column stays eligible. Mutant: the old slice that
    dropped every band between the two smallest (one band of 376 left, the column ineligible)."""
    draw = random.Random(2)
    rows = [[f"{draw.randint(18, 90)}", "F" if place < 425 else "M"] for place in range(800)] + [["50", ""]]
    table, document, settings, _chained = _describe(tmp_path, _csv(["age", "gender"], rows), name="blank")
    read = chain.read_column(table, 1, document["columns"][1], settings, {"code": False, "measurement": False, "decimal_comma": False}, "", 0)
    totals = [0] * len(read.start.names)
    for row in range(table.n_rows):
        totals[read.codes[row]] += 1
    ladder = chain_rules.merge_ladder("gender", read.start, totals, FLOOR)
    assert sorted(ladder.totals) == [376, 425]
    start = chain_rules.Starting(("missing", ("a",), ("b",), ("c",)), ((-1, 0, 1, 2),) * 3, (False, True, True, True), True, ())
    ladder = chain_rules.merge_ladder("l", start, [1, 300, 500, 15], FLOOR)
    assert ladder.totals == (16, 300, 500)


def _slice_table(n_rows: int = 600) -> str:
    """Ages all different; gender F on every row of the middle decile [p40, p50) (skeptic 1's probe)."""
    draw = random.Random(5)
    ages = sorted(20 + 0.01 * value for value in draw.sample(range(6000), n_rows))
    rows = [[f"{ages[at]:.2f}", "F" if 0.40 * n_rows <= at < 0.50 * n_rows else draw.choice("FM")] for at in range(n_rows)]
    draw.shuffle(rows)
    return _csv(["age", "gender"], rows)


def _clock_table() -> str:
    """Clocks whose band [p25, p50) leaves one row outside the census groups inside it, all g = a there."""
    draw = random.Random(2)
    clocks = [draw.randint(0, 1439) for _ in range(600)]
    marks = random.Random(7)
    plain = [marks.choice("ab") for _ in clocks]
    rows = [[f"{c // 60:02d}:{c % 60:02d}", g] for c, g in zip(clocks, plain)]
    settings = taxonomy.Settings(small_cell_floor=FLOOR)
    document = profile.build_document(reading.read_table(str(fixtures.write(_clock_folder(), "c.csv", _csv(["clock", "g"], rows))), small_cell_floor=FLOOR), settings, [], [], [])
    rungs = document["columns"][0]["clock_percentiles"]
    low = int(rungs["p25"][:2]) * 60 + int(rungs["p25"][3:5])
    high = int(rungs["p50"][:2]) * 60 + int(rungs["p50"][3:5])
    rows = [[f"{c // 60:02d}:{c % 60:02d}", "a" if low <= c < high else marks.choice("ab")] for c in clocks]
    return _csv(["clock", "g"], rows)


def _clock_folder() -> pathlib.Path:
    import tempfile

    return pathlib.Path(tempfile.mkdtemp(prefix="chain-clock-"))


def _no_confined_row(statistical: "dict[str, object] | None", column: str) -> bool:
    """Every row of every published family holding `column` as a parent has two non-zero cells."""
    if not statistical:
        return True
    for family in statistical["chain"]:
        if not family["parents"] or column not in [parent["column"] for parent in family["parents"]]:
            continue
        for row in family["table"]:
            if sum(row) and len([cell for cell in row if cell]) < 2:
                return False
    return True


def _value_runs(tmp_path, text, name, column):
    table, document, settings, _chained = _describe(tmp_path, text, name=name)
    place = [block["name"] for block in document["columns"]].index(column)
    block = document["columns"][place]
    read = chain.read_column(table, place, block, settings, {"code": False, "measurement": False, "decimal_comma": False}, "", 0)
    totals = [0] * len(read.start.names)
    for row in range(table.n_rows):
        totals[read.codes[row]] += 1
    ladder = chain_rules.merge_ladder(column, read.start, totals, FLOOR)
    return table, document, settings, block, read, ladder


def test_a_percentile_slice_of_a_few_rows_marks_its_band(tmp_path):
    """Skeptic 1's item 1 (a): at 600 all-different ages every 1 % slice between two published
    rungs holds exactly six rows, an own-fact group; every value band is marked and no key
    publishes the decile [p40, p50) confined to one gender. Mutant: the rungs drawing no cut."""
    text = _slice_table()
    table, document, settings, block, read, ladder = _value_runs(tmp_path, text, "slice", "age")
    marked = chain.value_run_bands(block, read.start, ladder, FLOOR, read.readings)
    assert marked == {at for at in range(len(ladder.l0)) if ladder.ordered[at]}
    for key in range(4):
        found = chain.describe(table, document, settings, chain.ChainSwitch("slice", bytes([key]) * 32, rows_per_person=chain.ROWS_UNASKED))
        assert _no_confined_row(found.statistical, "age")


def test_a_census_remainder_of_a_few_rows_marks_its_band(tmp_path):
    """Skeptic 1's item 1 (b): the clock band [p25, p50) totals 149 and the census groups wholly
    inside it 148, so one row's count is fixed; that band is marked and no key publishes it
    confined to g = a. Mutant: the census's edges drawing no cut."""
    text = _clock_table()
    table, document, settings, block, read, ladder = _value_runs(tmp_path, text, "clock", "clock")
    marked = chain.value_run_bands(block, read.start, ladder, FLOOR, read.readings)
    rungs = block["clock_percentiles"]
    band = [at for at in range(len(ladder.l0)) if any(isinstance(name, tuple) and name[0] == "p25" for name in ladder.l0[at])]
    assert band and band[0] in marked, (rungs, marked)
    for key in range(4):
        found = chain.describe(table, document, settings, chain.ChainSwitch("clock", bytes([key]) * 32, rows_per_person=chain.ROWS_UNASKED))
        assert _no_confined_row(found.statistical, "clock")


def _censored(n_rows: int = 2000) -> str:
    """Follow-up days with a quarter of the rows at the study's end, 366, every one of them censored."""
    draw = random.Random(11)
    rows: "list[list[str]]" = []
    for _place in range(n_rows):
        if draw.random() < 0.25:
            rows += [["366", "0"]]
        else:
            rows += [[f"{draw.randint(1, 365)}", "1" if draw.random() < 0.3 else "0"]]
    return _csv(["followup_days", "event"], rows)


def test_a_one_value_tail_at_the_cap_keeps_time_and_event_eligible(tmp_path, monkeypatch):
    """The statistics skeptic's item 1: a tail listing one value of at least `f` rows names no
    group of 1 to 10, so the band at the cap, confined to `event` 0, is not marked and the pair
    stays eligible at the follow-up's finest level. Mutant: each listed tail value marking its
    band (the build's amendment (i)), which refuses the pair there on every censored table."""
    table, document, settings, block, read, ladder = _value_runs(tmp_path, _censored(), "survival", "followup_days")
    tails = block["tails"]["high"]
    assert tails["values"] == [366.0] and tails["rows"] >= FLOOR
    groups = chain_rules.small_group_bands(block, read.start, ladder, FLOOR) | chain.value_run_bands(
        block, read.start, ladder, FLOOR, read.readings
    )
    cap = [at for at in range(len(ladder.l0)) if ladder.ordered[at]][-1]
    assert cap not in groups
    seen: "list[tuple[str, tuple[str, ...], tuple[int, ...]]]" = []
    original = chain._root_options

    def recording(search, x0, room):
        options = original(search, x0, room)
        seen.extend((option.child, option.parents, option.levels) for option in options)
        return options

    monkeypatch.setattr(chain, "_root_options", recording)
    chain.describe(table, document, settings, chain.ChainSwitch("survival", TEST_KEY, rows_per_person=chain.ROWS_UNASKED))
    finest = [one for one in seen if one[1] and ((one[0] == "event" and one[2][1] == 0) or (one[0] == "followup_days" and one[2][0] == 0))]
    assert finest


def test_a_blank_record_keeps_the_content_hash_and_the_ledger_refuses_the_copy(tmp_path, monkeypatch, capsys):
    """Skeptic 1's item 6: a row blank in every column adds no content (4.6b.8 as amended), so the
    table with one more empty record is the same table to the ledger. Mutant: every row hashed."""
    text = _clinic()
    first = reading.read_table(str(fixtures.write(tmp_path, "one.csv", text)), small_cell_floor=FLOOR)
    second = reading.read_table(str(fixtures.write(tmp_path, "two.csv", text + ",,,,,,\n")), small_cell_floor=FLOOR)
    hashes_one, filled_one = chain.row_hashes(first)
    hashes_two, filled_two = chain.row_hashes(second)
    assert len(hashes_two) == len(hashes_one) + 1
    assert chain.content_hash(hashes_two, filled_two) == chain.content_hash(hashes_one, filled_one)
    monkeypatch.chdir(tmp_path)
    fixtures.write(tmp_path, "clinic.csv", text)
    fixtures.write(tmp_path, "copy.csv", text + ",,,,,,\n")
    data = str(tmp_path / "data")
    assert _profile(tmp_path, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=data), capsys)[0] == 0
    code, said = _profile(tmp_path, "copy.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=data), capsys)
    assert code == 1 and "summarised before under the name 'clinic'" in said


def test_neither_record_prints_its_key():
    """Skeptic 1's item 8: the two records holding the key print no byte of it."""
    key = bytes(range(100, 132))
    shown = repr(chain.ChainSwitch("t", key, rows_per_person=chain.ROWS_UNASKED)) + repr(installation.Opened(pathlib.Path("."), key, (), (), "", False))
    assert repr(key) not in shown and "key=" not in shown


def test_a_declared_person_column_gets_no_chain(tmp_path):
    """Mutant M27: the person column's check removed."""
    table, document, settings, chained = _describe(tmp_path, _clinic(), name="persons")
    assert chained.statistical is not None
    document["settings"]["person_columns"] = ["record"]
    off = chain.describe(table, document, settings, chain.ChainSwitch("persons", TEST_KEY, rows_per_person=chain.ROWS_UNASKED))
    assert off.statistical is None and any(chain.OFF_PERSON in note for note in off.notes)


def _stub_ladder(name: str, totals: "list[int]", coarse: "list[int]") -> chain_rules.Ladder:
    count = len(totals)
    return chain_rules.Ladder(
        name,
        tuple(((f"{name}{at}",),) for at in range(count)),
        (tuple(range(count)), tuple(coarse), tuple(coarse)),
        (count, max(coarse) + 1, max(coarse) + 1),
        tuple(totals),
        (True,) * count,
    )


def _stub_search(scales: "dict[str, chain_rules.Ladder]", groups: "dict[str, set[int]]"):
    import types

    columns = {name: types.SimpleNamespace(groups=frozenset(groups.get(name, set()))) for name in scales}
    return types.SimpleNamespace(scales=scales, columns=columns)


def test_the_root_pair_reads_w1_at_the_other_members_coarsest_level():
    """4.6b.3's corrected clause on a root pair, both ways (mutants M04 and M05): a group's band whose
    two non-zero cells share one `L2` band of the other member is refused."""
    parent = chain_rules.Ladder("p", tuple(((f"p{at}",),) for at in range(4)), ((0, 1, 2, 3), (0, 1, 2, 3), (0, 0, 1, 1)), (4, 4, 2), (30, 30, 30, 30), (True,) * 4)
    child = chain_rules.Ladder("c", (("c0",), ("c1",)), ((0, 1), (0, 1), (0, 1)), (2, 2, 2), (20, 100), (True, True))
    search = _stub_search({"p": parent, "c": child}, {"c": {0}})
    table = (10, 20, 10, 20, 0, 30, 0, 30)
    assert not chain._w1_holds(search, None, None, None, "c", ("p",), (0, 0), table)
    families = [chain_rules.Family("p", 0, (), None, (30, 30, 30, 30)), chain_rules.Family("c", 0, (("p", 0),), 0, table)]
    assert chain_rules.w1_refusals(families, search.scales, {"p": set(), "c": {0}})
    # The other way: the parent's group's row reaches two child bands inside one of its `L2` bands.
    parent = chain_rules.Ladder("p", (("p0",), ("p1",)), ((0, 1), (0, 1), (0, 1)), (2, 2, 2), (20, 80), (True, True))
    child = chain_rules.Ladder("c", tuple(((f"c{at}",),) for at in range(4)), ((0, 1, 2, 3), (0, 1, 2, 3), (0, 0, 1, 1)), (4, 4, 2), (20, 20, 30, 30), (True,) * 4)
    search = _stub_search({"p": parent, "c": child}, {"p": {0}})
    table = (10, 10, 0, 0, 10, 10, 30, 30)
    assert not chain._w1_holds(search, None, None, None, "c", ("p",), (0, 0), table)


def test_the_fast_check_reads_a_band_no_clamp_narrows_as_one_band():
    """Mutant M35: a band of another column that no clamp narrows counted twice. Chain m -> s -> a:
    m = 1 forces s0, s0 forces a0; a new child's own band stands only beside a1 and a2, so it
    forces m = 0, one `L2` band of m."""
    m = _stub_ladder("m", [60, 40], [0, 1])
    s = _stub_ladder("s", [60, 20, 20], [0, 0, 1])
    a = _stub_ladder("a", [70, 10, 10, 10], [0, 0, 1, 1])
    c = _stub_ladder("c", [10, 90], [0, 1])
    search = _stub_search({"m": m, "s": s, "a": a, "c": c}, {"c": {0}})
    placed = [
        chain_rules.Family("m", 0, (), None, (60, 40)),
        chain_rules.Family("s", 0, (("m", 0),), 0, (20, 20, 20, 40, 0, 0)),
        chain_rules.Family("a", 0, (("s", 0),), 1, (60, 0, 0, 0, 5, 5, 5, 5, 5, 5, 5, 5)),
    ]
    clamps = chain._clamps_of(search, placed, True)
    table = (0, 70, 5, 5, 5, 5, 0, 10)
    assert not chain._w1_holds(search, clamps, 2, placed[2], "c", ("a",), (0, 0), table)
    full = placed + [chain_rules.Family("c", 0, (("a", 0),), 2, table)]
    assert chain_rules.w1_refusals(full, search.scales, {"m": set(), "s": set(), "a": set(), "c": {0}})


def test_the_final_check_refuses_a_chain_the_fast_check_let_through(tmp_path, monkeypatch):
    """Mutant M28: with the fast check broken, the full check over the drawn chain still refuses."""
    draw = random.Random(4)
    rows = []
    for place in range(3000):
        zeros = 0 if place < 7 else draw.randint(1, 100)
        rows += [[f"{zeros}", "u" if zeros < 20 else draw.choice("uv")]]
    text = _csv(["z", "w"], rows)
    monkeypatch.setattr(chain, "_w1_holds", lambda *arguments: True)
    refused = 0
    for key in range(6):
        _table, _document, _settings, found = _describe(tmp_path / f"k{key}", text, name="final", key=bytes([key]) * 32)
        if any("the chain's own check found" in note for note in found.notes):
            refused += 1
            assert found.statistical is None
        else:
            assert _no_confined_row(found.statistical, "z")
    assert refused


def test_rule_w3_coarsens_at_exactly_the_floor_times_the_product():
    """Mutant M02: W3 read at `(f - 1)` times the product. A band of 21 beside a parent of two
    bands fails 22 and is coarsened; a band of 22 stays."""
    parent = _stub_ladder("p", [50, 50], [0, 1])
    failing = chain_rules.Ladder("c", tuple(((f"c{at}",),) for at in range(3)), ((0, 1, 2), (0, 0, 1), (0, 0, 1)), (3, 2, 2), (21, 40, 39), (True,) * 3)
    holding = chain_rules.Ladder("c", tuple(((f"c{at}",),) for at in range(3)), ((0, 1, 2), (0, 0, 1), (0, 0, 1)), (3, 2, 2), (22, 39, 39), (True,) * 3)
    assert chain_rules.offered_levels([failing, parent], [0, 0], [0, 1], None, 100, FLOOR) == [1, 0]
    assert chain_rules.offered_levels([holding, parent], [0, 0], [0, 1], None, 100, FLOOR) == [0, 0]


def test_rule_ne_reads_exactly_the_floor_and_one_times_the_rows():
    """Mutant M03: NE at `f` times the rows. 24 x 48 = 1,152 falls short of 12 x 100 and binary
    members cannot coarsen, so nothing is offered; 25 x 48 = 1,200 is offered."""
    parent = _stub_ladder("p", [48, 52], [0, 1])
    for child_low, offered in ((24, None), (25, [0, 0])):
        child = _stub_ladder("c", [child_low, 100 - child_low], [0, 1])
        margins = chain_rules.parent_cells({"p": parent, "c": child}, ("p",), None)
        assert chain_rules.offered_levels([child, parent], [0, 0], [0, 1], margins, 100, FLOOR) == offered


def test_rule_w3_moves_the_member_first_in_schema_order_on_a_tie():
    """Mutant M30: the tie read the other way. Both members fail with a smallest band of 30; the
    child, first in schema order, is coarsened and the parent then holds."""
    child = _stub_ladder("c", [30, 35, 35, 30], [0, 0, 1, 1])
    parent = _stub_ladder("p", [30, 50, 50], [0, 0, 1])
    assert chain_rules.offered_levels([child, parent], [0, 0], [0, 1], None, 130, FLOOR) == [1, 0]
    assert chain_rules.offered_levels([child, parent], [0, 0], [1, 0], None, 130, FLOOR) == [0, 1]


def test_every_coarser_variant_is_an_option_of_its_own():
    """Mutant M26: only the offered levels themselves."""
    assert chain_rules.variants_of([1, 2]) == [(1, 2), (2, 2)]
    assert chain_rules.variants_of([0]) == [(0,), (1,), (2,)]


def test_the_raises_are_the_stated_weights_times_the_rows(monkeypatch):
    """Mutants M24 and M36: `w_seed n` a seed's further column and `w_te n` a time-and-event pair.

    `w_te` stands at 0 since 2026-11-02 (plan P4-D451); the raise is read at 1 here so it stays a live clause.
    """
    import types

    monkeypatch.setattr(chain_rules, "W_TE", fractions.Fraction(1))

    search = types.SimpleNamespace(pairs=frozenset({("fu", "event"), ("event", "fu")}), seeds=(("a", "b", "c"),), tabled=1000, asked=frozenset())
    assert chain._raise_of(search, "fu", ("event",)) == chain_rules.W_TE * 1000
    assert chain._raise_of(search, "a", ("b",)) == chain_rules.W_SEED * 1000
    assert chain._raise_of(search, "a", ("b", "c")) == 2 * chain_rules.W_SEED * 1000
    assert chain._raise_of(search, "x", ("y",)) == 0
    # A pair the questions file asks to add takes the rule weight's raise, once a family.
    search.asked = frozenset({("x", "y"), ("y", "x")})
    assert chain._raise_of(search, "x", ("y",)) == chain_rules.W_RULE * 1000
    assert chain._raise_of(search, "y", ("x", "z")) == chain_rules.W_RULE * 1000


def test_the_digest_reads_the_chain_itself():
    """Mutant M32: the chain counted among the stamps the digest leaves out."""
    one = {"relationships": {"statistical": {"chain": [1]}}, "created_with": "1"}
    two = {"relationships": {"statistical": {"chain": [2]}}, "created_with": "1"}
    assert installation.description_digest(one) != installation.description_digest(two)


def test_a_run_less_a_single_value_a_published_count_names_marks_its_band():
    """`value_run_bands`' remainder: the run [p50, p60) holds the mode's 300 rows and five more, so
    the five rows' count is fixed (the run less the mode) and the band is marked; without the five,
    nothing is. A listed tail value holding a few rows marks its band too. Mutant: the subsets of a
    run's single values not read."""
    block = _number_block(mode=50.0, mode_count=300)
    start = chain_rules.starting_bands(block, (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, [50] * 12, FLOOR)
    base = [(5.0 + 10 * at, 50) for at in range(10) if at != 5]
    with_five = tuple(sorted(base + [(50.0, 300), (55.0, 5)]))
    without = tuple(sorted(base + [(50.0, 300)]))
    assert chain.value_run_bands(block, start, ladder, FLOOR, with_five) == {6}
    assert chain.value_run_bands(block, start, ladder, FLOOR, without) == set()
    listed = _number_block(tails={"high": {"percent": 98, "rows": 40, "values": [97.0, 99.0]}})
    readings = tuple(sorted(base + [(50.0, 60), (97.0, 4), (99.0, 36)]))
    assert 11 in chain.value_run_bands(listed, start, ladder, FLOOR, readings)


def test_a_periodic_census_marks_the_bands_holding_the_rows_it_fixes():
    """`value_run_bands`' periodic rule: a band of one Monday (50 rows) reaches the census's Monday
    group alone, which counts 53, so the three Mondays outside it are fixed; the bands holding them
    are marked, and no other. Mutant: the reached groups' rows outside a run not read."""
    import datetime

    readings: "list[tuple[object, int]]" = []
    day = datetime.date(2021, 1, 4)
    while day <= datetime.date(2021, 1, 31):
        if day.weekday() != 0 or day.day < 25:
            readings += [(day.isoformat(), 1)]
        day += datetime.timedelta(days=1)
    readings += [("2021-03-01", 50)]
    day = datetime.date(2021, 4, 6)
    while day <= datetime.date(2021, 4, 11):
        readings += [(day.isoformat(), 10)]
        day += datetime.timedelta(days=1)
    counts = [0] * 7
    for text, rows in readings:
        counts[datetime.date.fromisoformat(f"{text}").weekday()] += rows
    assert counts[0] == 53
    block = {"weekday_census": [{"first": at, "last": at, "count": counts[at]} for at in range(7)]}
    keys = [one[0] for one in readings]
    places = chain._Places(keys, ("2021-03-01", "2021-03-02"), [0, 1, 2], {0: 0, 1: 1, 2: 2})
    marked = chain._periodic_marks(block, "datetime", False, places, tuple(readings), (0, len(keys)), FLOOR, {0, 1, 2})
    assert marked == {0, 2}


def test_a_periodic_census_marks_a_band_its_whole_groups_leave_a_few_rows_of():
    """The other half: a band holds every Saturday (30 rows) and four Monday rows; Saturday's group
    lies wholly inside it, so the four rows' count is fixed and the band is marked. Mutant: the
    groups lying wholly inside a run not read."""
    import datetime

    readings: "list[tuple[object, int]]" = []
    for start, stop in ((datetime.date(2021, 1, 4), datetime.date(2021, 1, 8)), (datetime.date(2021, 4, 5), datetime.date(2021, 4, 9))):
        day = start
        while day <= stop:
            readings += [(day.isoformat(), 10)]
            day += datetime.timedelta(days=1)
    readings = sorted(readings + [("2021-03-06", 30), ("2021-03-08", 4)])
    counts = [0] * 7
    for text, rows in readings:
        counts[datetime.date.fromisoformat(f"{text}").weekday()] += rows
    block = {"weekday_census": [{"first": at, "last": at, "count": counts[at]} for at in range(7)]}
    keys = [one[0] for one in readings]
    places = chain._Places(keys, ("2021-03-06", "2021-03-09"), [0, 1, 2], {0: 0, 1: 1, 2: 2})
    marked = chain._periodic_marks(block, "datetime", False, places, tuple(readings), (0, len(keys)), FLOOR, {0, 1, 2})
    assert marked == {1}


def test_a_rung_cuts_where_its_rank_is_held_and_not_beside_tied_rows():
    """A rung no row stands on is a cut (its rank is the reader's); one tied rows stand on is not
    (the ties' number is unpublished), and on a column whose values all differ a rung one row stands
    on cuts on both sides of that row. Mutants: every rung a cut; a one-row rung no cut."""
    block = _number_block(percentiles_between={"p41": 41.5})
    start = chain_rules.starting_bands(block, (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, [50] * 12, FLOOR)
    base = [(5.0 + 10 * at, 50) for at in range(10) if at != 4]
    tied = tuple(sorted(base + [(41.0, 5), (41.5, 3), (45.0, 50)]))
    assert 5 not in chain.value_run_bands(block, start, ladder, FLOOR, tied)
    unheld = tuple(sorted(base + [(41.0, 5), (45.0, 50)]))
    assert 5 in chain.value_run_bands(block, start, ladder, FLOOR, unheld)
    distinct = tuple(sorted([(40.0 + 0.05 * at, 1) for at in range(1, 25)] + [(41.5, 1)] + [(43.0 + 0.1 * at, 1) for at in range(30)]))
    assert len({one[0] for one in distinct}) == len(distinct)
    assert 5 in chain.value_run_bands(block, start, ladder, FLOOR, distinct)


# -- REPAIR 2: THE COMBINED VERIFY'S ITEMS 1 AND 2, CODEX'S ITEMS 1 TO 13 --


def _heap_table(heap: str) -> str:
    """501 ages all different but a published heap (a mode of twelve rows, or eleven noughts); F on every row of [p75, p90)."""
    draw = random.Random(5)
    n_rows = 501
    distinct = sorted(20 + 0.01 * value for value in draw.sample(range(1, 6000), n_rows - 11))
    value = 0.0 if heap == "zero" else distinct[3]
    ages = sorted(distinct + [value] * 11)
    rows = [[f"{age}", "F" if 0.75 * n_rows <= place < 0.90 * n_rows else draw.choice("FM")] for place, age in enumerate(ages)]
    draw.shuffle(rows)
    return _csv(["age", "gender"], rows)


@pytest.mark.parametrize("heap", ["mode", "zero"])
def test_a_one_row_rung_beside_a_published_heap_cuts(tmp_path, heap):
    """The combined verify's item 1: every reading but a published mode (or nought) holds one row,
    so n_distinct_values tells a reader every other value is single and a rung one row stands on
    has a rank the reader holds; each 1 % slice of five rows inside [p75, p90) is then a fixed
    group, so no key publishes a band of age holding F only. Mutant: the repair 1 rule (a one-row
    rung cuts only where EVERY reading holds one row)."""
    table, document, settings, chained = _describe(tmp_path, _heap_table(heap), name=f"heap{heap}")
    block = document["columns"][0]
    named = block["mode_count"] if heap == "mode" else block["n_zero"]
    # The reader's arithmetic: 501 rows, all single but the heap.
    assert named == (12 if heap == "mode" else 11) and block["n_distinct_values"] == 501 - named + 1
    for key in range(4):
        found = chain.describe(table, document, settings, chain.ChainSwitch(f"heap{heap}", bytes([key]) * 32, rows_per_person=chain.ROWS_UNASKED))
        assert found.statistical is not None
        assert _no_confined_row(found.statistical, "age"), key


def _one_row_rungs(block: "dict[str, object]", read: "chain._Read") -> "list[str]":
    """The published rungs exactly one row stands on, read on the column's own readings."""
    role = f"{block['role']}"
    held = {one[0]: one[1] for one in read.readings}
    rungs = chain_rules.rung_ladder(block) or {}
    out: "list[str]" = []
    for name in rungs:
        value = chain_rules.rung_value(role, rungs[name], block.get("clock_form"))
        if value is not None and held.get(value) == 1:
            out += [name]
    return out


def test_a_one_row_rung_beside_a_mode_and_a_smaller_heap_of_noughts_cuts(tmp_path):
    """The second verify's item 1 (a): 501 ages all different but a mode of 15 rows and eleven
    noughts (11 <= n_zero < mode_count, so the mode alone does not name nought). Every other value
    is single, so each rung one row stands on cuts on both sides of its row and band 5's one-row
    slice is a fixed group: every value band is marked. Mutant: nought not named (band 5 missed)."""
    draw = random.Random(5)
    n_rows = 501
    distinct = sorted(20 + 0.01 * value for value in draw.sample(range(1, 6000), n_rows - 25))
    ages = sorted(distinct + [distinct[3]] * 14 + [0.0] * 11)
    rows = [[f"{age}", "F" if 0.75 * n_rows <= place < 0.90 * n_rows else draw.choice("FM")] for place, age in enumerate(ages)]
    draw.shuffle(rows)
    table, document, settings, block, read, ladder = _value_runs(tmp_path, _csv(["age", "gender"], rows), "noughts", "age")
    # The reader's arithmetic: 501 rows, all single but the mode and the noughts.
    assert block["mode"] != 0 and 11 <= block["n_zero"] < block["mode_count"]
    assert block["n_distinct_values"] == n_rows - block["mode_count"] - block["n_zero"] + 2
    assert _one_row_rungs(block, read)
    marked = chain.value_run_bands(block, read.start, ladder, FLOOR, read.readings)
    assert 5 in marked
    assert marked == {at for at in range(len(ladder.l0)) if ladder.ordered[at]}


def test_a_one_row_rung_beside_a_published_clock_heap_cuts(tmp_path):
    """The second verify's item 1 (b): 400 clock readings each at its own minute beside one
    published heap of 40 at 08:00. Every reading but the heap holds one row, so a rung one row
    stands on cuts on both sides of its row, a slice of one row, and every value band is marked.
    Mutant: the clock heaps not named (bands 2 and 7 missed)."""
    draw = random.Random(3)
    minutes = draw.sample([minute for minute in range(1440) if minute != 480], 400)
    rows = [[f"{minute // 60:02d}:{minute % 60:02d}"] for minute in minutes] + [["08:00"]] * 40
    table, document, settings, block, read, ladder = _value_runs(tmp_path, _csv(["clock"], rows), "heaped", "clock")
    assert block["clock_heaps"] == [{"value": "08:00", "count": 40}]
    assert sorted(one[1] for one in read.readings)[-2:] == [1, 40]
    assert _one_row_rungs(block, read)
    marked = chain.value_run_bands(block, read.start, ladder, FLOOR, read.readings)
    assert marked == {at for at in range(len(ladder.l0)) if ladder.ordered[at]}


def test_a_one_row_rung_beside_a_listed_date_tail_value_cuts(tmp_path):
    """The second verify's item 1 (c): 400 dates each on its own day beside one late day of 30
    rows the high tail lists. Every reading but the listed value holds one row, so a rung one row
    stands on cuts on both sides of its row, a slice of one row, and every value band is marked.
    Mutant: a date tail's listed values not named (bands 1 to 6 missed)."""
    import datetime

    draw = random.Random(4)
    days = draw.sample(range(3000), 400)
    rows = [[(datetime.date(2015, 1, 1) + datetime.timedelta(days=day)).isoformat()] for day in days] + [["2024-06-30"]] * 30
    table, document, settings, block, read, ladder = _value_runs(tmp_path, _csv(["d"], rows), "tailed", "d")
    assert block["high_tail"]["values"] == ["2024-06-30"] and block["heavy_dates"] == []
    assert sorted(one[1] for one in read.readings)[-2:] == [1, 30]
    assert _one_row_rungs(block, read)
    marked = chain.value_run_bands(block, read.start, ladder, FLOOR, read.readings)
    assert marked == {at for at in range(len(ladder.l0)) if ladder.ordered[at]}


def test_a_run_beside_more_listed_values_than_it_reads_is_marked_whole():
    """The verify's V3: a run holding more than RUN_POINTS_AT_MOST named values is marked whole
    (its subsets are not walked); ten are walked and leave nothing of 1 to 10 here."""
    start = chain_rules.starting_bands(_number_block(), (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, [50] * 12, FLOOR)
    base = [(5.0 + 10 * at, 50) for at in range(9)]
    for count, expected in ((chain.RUN_POINTS_AT_MOST + 1, {11}), (chain.RUN_POINTS_AT_MOST, set())):
        values = [90.5 + 0.5 * at for at in range(count)]
        block = _number_block(tails={"high": {"percent": 98, "rows": 20 * count, "values": values}})
        readings = tuple(sorted(base + [(value, 20) for value in values]))
        assert chain.value_run_bands(block, start, ladder, FLOOR, readings) == expected, count


def _date_block(**extra: object) -> "dict[str, object]":
    days = ["2021-01-05", "2021-02-01", "2021-03-01", "2021-04-01", "2021-06-01", "2021-08-01", "2021-10-01", "2021-11-01", "2021-12-01"]
    block: "dict[str, object]" = {"name": "d", "role": "datetime", "date_percentiles": dict(zip(chain_rules.NINE_RUNGS[0], days))}
    block.update(extra)
    return block


def test_a_heavy_date_is_a_named_value_of_its_run():
    """The verify's V4: the band [p25, p50) holds a heavy date's 100 rows and five more; the run
    less the heavy date is five rows, fixed, so the band is marked. Mutant: heavy dates not read."""
    readings = (
        ("2021-01-01", 50), ("2021-01-20", 50), ("2021-02-10", 50), ("2021-03-10", 50),
        ("2021-04-20 08:00", 60), ("2021-04-20 09:00", 40), ("2021-05-02", 5),
        ("2021-07-01", 50), ("2021-09-01", 50), ("2021-10-15", 50), ("2021-11-15", 50), ("2021-12-15", 50),
    )
    block = _date_block(heavy_dates=[{"date": "2021-04-20", "rows": 100}])
    start = chain_rules.starting_bands(block, (False, False, False))
    ladder = chain_rules.merge_ladder("d", start, [50] * len(start.names), FLOOR)
    assert chain.value_run_bands(block, start, ladder, FLOOR, readings) == {4}
    assert chain.value_run_bands(_date_block(heavy_dates=[]), start, ladder, FLOOR, readings) == set()


def test_a_histogram_edge_splits_a_band():
    """The verify's V5: the value histogram's edge at 40.625 splits five rows off the band
    [p40, p50) of 55; the five are a fixed group. Mutant: the histogram drawing no cut."""
    block = _number_block(percentiles_between={"min": 0.0, "max": 100.0}, value_histogram={"0": 50})
    start = chain_rules.starting_bands(block, (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, [50] * len(start.names), FLOOR)
    readings = tuple(sorted([(5.0 + 10 * at, 50) for at in range(10) if at != 4] + [(40.5, 5), (46.0, 50)]))
    assert chain.value_run_bands(block, start, ladder, FLOOR, readings) == {5}
    plain = _number_block(percentiles_between={"min": 0.0, "max": 100.0})
    assert chain.value_run_bands(plain, start, ladder, FLOOR, readings) == set()


def test_unparsed_date_cells_of_a_few_rows_mark_their_band():
    """The verify's V6: five unparsed cells in a date column are an own-fact group of the
    `other` band. Mutant: `n_unparsed` not read."""
    block = _date_block(n_unparsed=5)
    start = chain_rules.starting_bands(block, (True, False, False))
    ladder = chain_rules.merge_ladder("d", start, [50] * len(start.names), FLOOR)
    assert chain_rules.small_group_bands(block, start, ladder, FLOOR) == {0}
    assert chain_rules.small_group_bands(_date_block(n_unparsed=40), start, ladder, FLOOR) == set()


def test_bin_groups_whose_division_cannot_be_read_mark_every_value_band():
    """The verify's V7: a tail block's bin groups with no readable division (no tail percents)
    place no cut, so every value band is marked. Mutant: such groups marking nothing."""
    block = _number_block(bin_groups=[{"first": 0, "last": 3, "count": 100}, {"first": 4, "last": 31, "count": 400}])
    start = chain_rules.starting_bands(block, (False, False, False))
    ladder = chain_rules.merge_ladder("x", start, [50] * 12, FLOOR)
    readings = tuple((5.0 + 10 * at, 50) for at in range(10))
    assert chain.value_run_bands(block, start, ladder, FLOOR, readings) == EVERY_BAND
    assert chain.value_run_bands(_number_block(), start, ladder, FLOOR, readings) == set()


def _zeros_document(tmp_path: pathlib.Path) -> "dict[str, object]":
    """x holds five noughts (an own-fact group the loader reads from n_zero) beside a binary y."""
    draw = random.Random(3)
    rows = [[f"{0 if at < 5 else draw.randint(1, 100)}", draw.choice("ab")] for at in range(600)]
    _table, document, _settings, chained = _describe(tmp_path, _csv(["x", "y"], rows), name="zeros")
    assert chained.statistical is not None
    # Through `chain.with_rules`, as every writer of a switched description (plan P4-D464).
    return json.loads(json.dumps(chain.with_rules(document, chained)))


def test_the_loader_refuses_a_family_redrawn_to_confine_a_marked_band(tmp_path):
    """The verify's V1: the loader's RULE W1. The family y | x is redrawn, margins kept, so that
    the band of x holding its five noughts holds one level of y alone. Mutant: W1 not checked."""
    document = _zeros_document(tmp_path)
    chain_check.check(document)
    statistical = document["relationships"]["statistical"]
    family = [one for one in statistical["chain"] if one["child"] == "y" and one["parents"]]
    if not family:
        family = [one for one in statistical["chain"] if one["child"] == "x" and one["parents"]]
    assert family
    table = family[0]["table"]
    if family[0]["child"] == "y":
        row = table[0]
        moved = row[1]
        row[0], row[1] = row[0] + moved, 0
        for other in table[1:]:
            take = min(moved, other[0] - FLOOR)
            if take > 0:
                other[0] -= take
                other[1] += take
                moved -= take
            if not moved:
                break
    else:
        moved = table[1][0]
        table[0][0], table[1][0] = table[0][0] + moved, 0
        for at in range(1, len(table[0])):
            take = min(moved, table[0][at] - FLOOR)
            if take > 0:
                table[0][at] -= take
                table[1][at] += take
                moved -= take
            if not moved:
                break
    assert moved == 0
    with pytest.raises(errors.ProfileError) as caught:
        chain_check.check(document)
    assert "S24" in str(caught.value) and "RULE W1" in str(caught.value)


def test_the_loader_refuses_an_anchor_written_false_or_as_a_fraction(tmp_path):
    """Codex's item 1 on repair 1: `false` and `0.0` compared equal to 0, the margins went unchecked."""
    document = _switched_document(tmp_path)
    chain_check.check(document)
    for written in (False, 0.0):
        mutated = json.loads(json.dumps(document))
        anchored = [one for one in mutated["relationships"]["statistical"]["chain"] if one["anchor"] == 0 and one["parents"]]
        assert anchored
        anchored[0]["anchor"] = written
        with pytest.raises(errors.ProfileError) as caught:
            chain_check.check(mutated)
        assert "the anchor is the earliest family" in str(caught.value)


def test_the_loader_refuses_a_level_left_out_and_a_merged_band_miscounted(tmp_path):
    """Codex's item 2 on repair 1: a label column's ladder leaving a level out, or printing a
    total its labels' published counts do not give, was accepted."""
    document = _switched_document(tmp_path)
    ladder = document["relationships"]["statistical"]["ladder"]
    group = [entry for entry in ladder if entry["column"] == "group"][0]
    assert len(group["l0"]) >= 3
    left_out = json.loads(json.dumps(document))
    entry = [one for one in left_out["relationships"]["statistical"]["ladder"] if one["column"] == "group"][0]
    last = entry["totals"][-1]
    entry["l0"], entry["totals"] = entry["l0"][:-1], entry["totals"][:-1]
    entry["totals"][0] += last
    with pytest.raises(errors.ProfileError) as caught:
        chain_check.check(left_out)
    assert "S23" in str(caught.value) and "stands in one L0 band" in str(caught.value)
    miscounted = json.loads(json.dumps(document))
    entry = [one for one in miscounted["relationships"]["statistical"]["ladder"] if one["column"] == "group"][0]
    entry["totals"][0] += 5
    entry["totals"][1] -= 5
    with pytest.raises(errors.ProfileError) as caught:
        chain_check.check(miscounted)
    assert "S23" in str(caught.value)


def test_the_loader_refuses_a_malformed_reference_and_a_computed_column(tmp_path):
    """Codex's items 8 and 9 on repair 1: a column written as a list raised a raw TypeError, and a
    column ineligible as computed beside no carried rule was accepted."""
    document = _switched_document(tmp_path)
    for change in (
        lambda st: st["ineligible"].append({"column": [], "reason": "computed"}),
        lambda st: st["chain"][1]["parents"][0].__setitem__("column", []),
    ):
        mutated = json.loads(json.dumps(document))
        change(mutated["relationships"]["statistical"])
        with pytest.raises(errors.ProfileError):
            chain_check.check(mutated)
    computed = json.loads(json.dumps(document))
    computed["relationships"]["statistical"]["ineligible"].append({"column": "record", "reason": "computed"})
    computed["relationships"]["statistical"]["ineligible"] = [
        entry for entry in computed["relationships"]["statistical"]["ineligible"] if entry["reason"] == "computed"
    ]
    with pytest.raises(errors.ProfileError) as caught:
        chain_check.check(computed)
    assert "S28" in str(caught.value)


def test_a_column_of_unique_keys_is_walked_once():
    """Codex's item 3 on repair 1: `_repeats` copied its set once a value (12 s at 40,000 keys).
    Mutant: the copy (about a minute here)."""
    import time

    values = [f"K{place:07d}" for place in range(100_000)]
    started = time.perf_counter()
    assert not chain._repeats(values)
    assert time.perf_counter() - started < 10
    assert chain._repeats(values + ["K0000003"])


def test_a_row_hash_is_its_cells_hashed_alone_and_summed():
    """4.6b.8 as amended by repair 2 (Codex's item 4): each cell framed and hashed alone, the
    row's cell hashes summed modulo 2**256, the sum's 32 bytes hashed once more."""
    import hashlib

    def cell(name: str, text: str) -> int:
        data = b""
        for part in (name.encode("utf-8"), text.encode("utf-8")):
            data += len(part).to_bytes(8, "big") + part
        return int.from_bytes(hashlib.blake2b(data, digest_size=32, person=b"synthtwin.cel.1").digest(), "big")

    def row(cells: "list[tuple[str, str]]") -> bytes:
        total = sum(cell(name, text) for name, text in cells) % (1 << 256)
        return hashlib.blake2b(total.to_bytes(32, "big"), digest_size=32, person=b"synthtwin.row.2").digest()

    import tempfile

    folder = pathlib.Path(tempfile.mkdtemp(prefix="chain-hash-"))
    hashes, filled = chain.row_hashes(reading.read_table(str(fixtures.write(folder, "h.csv", "b,a\n1,x\n,\n")), small_cell_floor=FLOOR))
    assert hashes == [row([("a", "x"), ("b", "1")]), row([("a", ""), ("b", "")])]
    assert list(filled) == [1, 0]


def test_a_table_read_in_groups_is_hashed_in_one_walk_of_its_groups(tmp_path, monkeypatch):
    """Codex's item 4 on repair 1: the hash asks for each column once, group by group, and holds
    one whole number a row (the first form held the framed table, and asked in name order)."""
    rows = [[f"{place}", f"{place % 3}", f"{place % 5}", "y"] for place in range(60)]
    path = tmp_path / "walk.csv"
    path.write_text(_csv(["d", "c", "b", "a"], rows), encoding="utf-8", newline="\n")
    monkeypatch.setattr(reading, "GROUP_BYTES", 1)
    grouped = reading.read_table(str(path), small_cell_floor=FLOOR, in_groups=True)
    asked: "list[int]" = []
    original = reading.column_values

    def counting(table, place):
        asked.extend([place])
        return original(table, place)

    monkeypatch.setattr(reading, "column_values", counting)
    chain.row_hashes(grouped)
    assert asked == [0, 1, 2, 3]


def test_a_declared_counted_date_column_keeps_the_chain(tmp_path):
    """Codex's item 5 on repair 1: Excel serials declared `excel-1900` were read to ISO text, the
    chain's recount found none of the serials and the whole chain went off."""
    draw = random.Random(1)
    rows = [[f"{42005 + place % 120}", f"{draw.randint(18, 90)}", draw.choice("FM")] for place in range(600)]
    settings = taxonomy.Settings(small_cell_floor=FLOOR, forced_date_counts=(("visit", "excel-1900"),))
    table = reading.read_table(str(fixtures.write(tmp_path, "visits.csv", _csv(["visit", "age", "gender"], rows))), small_cell_floor=FLOOR)
    document = profile.build_document(table, settings, [], [], [])
    assert document["columns"][0]["role"] == "datetime"
    found = chain.describe(table, document, settings, chain.ChainSwitch("visits", TEST_KEY, rows_per_person=chain.ROWS_UNASKED))
    assert found.statistical is not None, found.notes
    assert "visit" in [entry["column"] for entry in found.statistical["ladder"]]


def test_a_column_whose_other_counts_are_all_one_is_not_fine():
    """Codex's item 7 on repair 1: 600 readings of 600 different values fix every count at one,
    so rule M1 refuses it; one more row beside them leaves the counts open."""
    rungs = {key: float(at) for at, key in enumerate(chain_rules.NUMBER_RUNGS[0])}
    block = {"name": "x", "role": "continuous", "percentiles": rungs, "n_present": 600, "n_used_in_statistics": 600, "n_distinct_values": 600, "mode": None, "mode_count": 0, "n_zero": 0}
    assert not chain_moments.fine(block)
    block["n_used_in_statistics"] = 601
    block["n_present"] = 601
    assert chain_moments.fine(block)
    heaped = dict(block, n_present=611, n_used_in_statistics=611, n_distinct_values=601, mode=5.0, mode_count=11)
    assert not chain_moments.fine(heaped)


def test_a_column_whose_mode_is_nought_and_other_counts_one_is_not_fine():
    """The second verify's item 2 (X10): 600 readings, twelve noughts as the mode and the other
    588 single (589 different values). The mode and nought are one named value, counted once, so
    the 588 single counts are fixed and rule M1 refuses it. Mutant: nought as the mode counted twice."""
    rungs = {key: float(at) for at, key in enumerate(chain_rules.NUMBER_RUNGS[0])}
    block = {"name": "x", "role": "continuous", "percentiles": rungs, "n_present": 600, "n_used_in_statistics": 600, "n_distinct_values": 589, "mode": 0.0, "mode_count": 12, "n_zero": 12}
    assert not chain_moments.fine(block)


def test_no_shipped_module_imports_the_installation():
    """Codex's item 10 on repair 1: `cli` imported the installation (and its `secrets`) at the top,
    so every validate run reached it; it is imported only behind the chain's switch now."""
    import ast

    tree = ast.parse(pathlib.Path(cli.__file__).read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "synthtwin":
            assert "installation" not in [alias.name for alias in node.names]
        if isinstance(node, ast.Import):
            assert "synthtwin.installation" not in [alias.name for alias in node.names]


@pytest.mark.skipif(os.name == "nt", reason="Windows keeps no POSIX mode: files read 0o666 and folders 0o777")
def test_a_data_folder_others_can_change_is_refused_on_posix(tmp_path):
    """Codex's item 11 on repair 1: an existing folder kept its mode, so another account could swap
    the ledger. Group or others' write is refused in plain words; the nt form reads no mode."""
    folder = tmp_path / "data"
    folder.mkdir()
    for mode in (0o770, 0o707, 0o720, 0o702):
        folder.chmod(mode)
        refused = installation.open_installation(folder, os_name="posix")
        assert "can be changed by other accounts" in refused.refusal and "chmod 700" in refused.refusal, oct(mode)
        assert not refused.locked and not (folder / installation.LOCK_FILE).exists()
    accepted = installation.open_installation(folder, os_name="nt")
    assert not accepted.refusal
    installation.release(accepted)
    folder.chmod(0o755)
    kept = installation.open_installation(folder, os_name="posix")
    assert not kept.refusal
    installation.release(kept)


@pytest.mark.parametrize("os_name", ["posix", "nt"])
def test_a_damaged_key_is_moved_aside_and_made_again(tmp_path, monkeypatch, os_name):
    """Codex's item 12 on repair 1: the words for a key of 31 bytes sent the person to --new-key,
    which refused a key file that exists. Now: move it aside, then run with --new-key."""
    monkeypatch.setattr(installation, "_folder_is_private", lambda path, os_name: True)
    monkeypatch.setattr(installation, "_mode_is_private", lambda path, os_name: True)
    folder = tmp_path / "data"
    opened = installation.open_installation(folder, os_name=os_name)
    installation.record(opened, installation.Entry("clinic", "c1", installation.fingerprint(opened.key), "d1", True))
    installation.release(opened)
    key_file = installation.key_path(folder)
    key_file.write_bytes(opened.key[:31])
    damaged = installation.open_installation(folder, os_name=os_name)
    assert "is damaged" in damaged.refusal and "move the damaged file aside" in damaged.refusal and "--new-key" in damaged.refusal
    installation.release(damaged)
    refused = installation.open_installation(folder, new_key=True, os_name=os_name)
    assert "`--new-key` makes a new secret file only where" in refused.refusal
    installation.release(refused)
    key_file.replace(folder / "chain-key.damaged")
    renewed = installation.open_installation(folder, new_key=True, os_name=os_name)
    assert not renewed.refusal and len(renewed.key) == 32
    installation.release(renewed)
    # With no record beside it, moving it aside is enough.
    alone = tmp_path / "alone"
    alone.mkdir()
    installation.key_path(alone).write_bytes(b"short")
    words = installation.open_installation(alone, os_name=os_name)
    assert "is damaged" in words.refusal and "--new-key" not in words.refusal
    installation.release(words)


def test_a_failure_while_the_key_is_written_leaves_no_lock_and_no_key(tmp_path, monkeypatch):
    """Codex's item 13 on repair 1: a full disk while the first key was written left the lock, and
    every later run read another run as active."""
    monkeypatch.setattr(installation, "_folder_is_private", lambda path, os_name: True)
    folder = tmp_path / "data"
    original = pathlib.Path.write_bytes

    def full(self, data):
        if self.name == installation.KEY_FILE:
            raise OSError(28, "No space left on device")
        return original(self, data)

    monkeypatch.setattr(pathlib.Path, "write_bytes", full)
    with pytest.raises(OSError):
        installation.open_installation(folder, os_name="posix")
    assert not (folder / installation.LOCK_FILE).exists()
    assert not installation.key_path(folder).exists()
    monkeypatch.setattr(pathlib.Path, "write_bytes", original)
    opened = installation.open_installation(folder, os_name="posix")
    assert not opened.refusal
    installation.release(opened)


def test_the_questions_file_pair_requests_are_applied_and_kept(tmp_path, monkeypatch, capsys):
    """Codex's item 6 on repair 1: the entry's `add` and `drop` were read by nothing and written
    back empty. A pair to drop now shares no family table, a pair to add is offered with the rule
    weight's raise, an unreadable request is named, and the next file keeps them all."""
    monkeypatch.chdir(tmp_path)
    fixtures.write(tmp_path, "clinic.csv", _clinic())
    data = str(tmp_path / "data")
    assert _profile(tmp_path, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=data), capsys)[0] == 0
    first = json.loads((tmp_path / "clinic-profile.json").read_text(encoding="utf-8"))
    together = [one for one in first["relationships"]["statistical"]["chain"] if one["parents"]]
    assert together
    pair = [together[0]["child"], together[0]["parents"][0]["column"]]
    questions = json.loads((tmp_path / "clinic-questions.json").read_text(encoding="utf-8"))
    entry = questions["between_columns"]
    assert entry["add"] == [] and entry["drop"] == []
    entry["drop"] = [pair, "age and group"]
    entry["add"] = [["pressure", "group"]]
    fixtures.write(tmp_path, "answers.json", json.dumps(questions))
    capsys.readouterr()
    code = cli.main(["profile", "clinic.csv", "--answers", "answers.json"], chain=cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=data, replace_description=True))
    said = capsys.readouterr()
    assert code == 0, said
    printed = said.out + said.err
    assert "1 pair(s) to drop share no family table" in printed and "1 pair(s) to add were offered" in printed
    assert "could not be read" in printed and "age and group" in printed
    second = json.loads((tmp_path / "clinic-profile.json").read_text(encoding="utf-8"))
    for family in second["relationships"]["statistical"]["chain"]:
        names = [family["child"]] + [parent["column"] for parent in family["parents"]]
        assert not (family["child"] in pair and len(set(pair) & set(names)) == 2), family
    again = json.loads((tmp_path / "clinic-questions.json").read_text(encoding="utf-8"))["between_columns"]
    assert again["drop"] == [pair] and again["add"] == [["pressure", "group"]]


def test_a_questions_file_holding_only_unreadable_pair_requests_is_named(tmp_path, monkeypatch, capsys):
    """The second verify's item 2 (X11): the `between_columns` entry holds malformed requests
    alone (a pair of one name, a bare word); the screen still names them as not read. Mutant: the
    line printed only where a readable pair is asked."""
    monkeypatch.chdir(tmp_path)
    fixtures.write(tmp_path, "clinic.csv", _clinic())
    data = str(tmp_path / "data")
    assert _profile(tmp_path, "clinic.csv", cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=data), capsys)[0] == 0
    questions = json.loads((tmp_path / "clinic-questions.json").read_text(encoding="utf-8"))
    entry = questions["between_columns"]
    entry["add"] = [["age"]]
    entry["drop"] = ["group"]
    fixtures.write(tmp_path, "answers.json", json.dumps(questions))
    capsys.readouterr()
    code = cli.main(["profile", "clinic.csv", "--answers", "answers.json"], chain=cli.ChainRun(rows_per_person=asking.ANSWER_ONE_ROW_EACH, folder=data, replace_description=True))
    said = capsys.readouterr()
    assert code == 0, said
    printed = said.out + said.err
    assert "these requests could not be read" in printed, printed
    assert "add: ['age']" in printed and "drop: group" in printed, printed
    assert "pair(s) to add" not in printed and "pair(s) to drop" not in printed
