"""Gate file of lane NET: a private folder on a network drive is never refused; the run says so at its start.

THE OWNER'S DECISION OF 2026-12-01. On shared research computers the home
folder and the protected data area are often network drives. Until this
lane the inside record's guard (`inside.place_refusal`) refused a private
folder on one, said so only at the END of the describe step, hours in,
and the twin was then built from the description alone, without the
relations between columns. Now the record is written there, the describe
step and the doctor say BEFORE any work that a network drive is best
avoided, why and what to check, and nothing else of the guard moves.

WHAT IT HOLDS, each clause red on its mutant (lane NET's report):

* Every network or cluster file system the mount table may name, a
  private folder under a mounted-volume root, and another disk attached
  between the private folder and the record: no refusal, a caution's
  reason, and the record written 0600 in a 0700 folder. A local file
  system gives no caution.
* On a network drive a folder that shows open to other accounts is said,
  not refused, and the writer makes it private where the drive allows it
  and goes on where the drive refuses the change; off a network drive
  both stay as they were (refused; raised).
* Every other refusal stands on a network drive: a temporary, downloads,
  cloud-kept or version-controlled folder, and any place outside the
  private folder.
* Windows, and a rehearsal of a Windows computer, give no caution.
* Through the shipped commands at the table floor (20,000 rows, a person
  column): the caution is given before the table is read; the run
  completes; the description, its summary, the questions file, the twin
  and the twin's report are the same bytes as a run whose private folder
  is on this computer's own disk, the twin drawn from the record; the
  record itself is the same bytes.
* The doctor gives a note, counted passed, never a PROBLEM, and its
  closing line points to it; on this computer's own disk it gives none.
"""

from __future__ import annotations

import contextlib
import io
import os
import pathlib
import typing

import pytest

import reliability_battery as B
import reliability_tables as T
from synthtwin import cli, errors, inside, installation, results

POSIX = installation.system_name() != "nt"
posix_only = pytest.mark.skipif(not POSIX, reason="the mount table and mount roots are the POSIX side of the guard")
RECORD = {"format": inside.FORMAT, "version": inside.VERSION, "mode": inside.MODE,
          "table": {"rows": 0, "columns": []}, "zones": {}}
FLOOR_ROWS = 20000
HEAD = "THIS TWIN WAS DRAWN FROM THE INSIDE RECORD"
LOCAL_KINDS = ("apfs", "ext4", "xfs", "btrfs", "zfs", "overlay")


def _places(root: pathlib.Path, kind: str = "", **changed: object) -> inside.Places:
    """A private folder under ``root``, and where ``kind`` is given the mount table naming its parent of that kind."""
    home = pathlib.Path(root, "home")
    private = pathlib.Path(home, "data", "synthtwin", "inside")
    mounts = ((f"{pathlib.Path(home).resolve()}", kind),) if kind else ()
    fields: "dict[str, object]" = {"private": private, "temporary": (pathlib.Path(root, "tmp"),),
                                   "downloads": (pathlib.Path(home, "Downloads"),),
                                   "os_name": installation.system_name(), "mounts": mounts}
    fields.update(changed)
    return inside.Places(**fields)  # type: ignore[arg-type]


def _target(places: inside.Places, *parts: str) -> pathlib.Path:
    return pathlib.Path(places.private, *parts, "cohort" + inside.SUFFIX)


# -- the guard ----------------------------------------------------------------------------------------------


@posix_only
@pytest.mark.parametrize("kind", inside.NETWORK_TYPES)
def test_every_network_drive_takes_the_record_with_a_caution(tmp_path: pathlib.Path, kind: str) -> None:
    places = _places(tmp_path, kind)
    target = _target(places)
    assert inside.place_refusal(target, places) == ""
    assert f"a network drive, of the kind {kind}" in inside.place_caution(target, places)
    written = inside.write_record(RECORD, target, places)
    assert inside.load_record(written.path) == RECORD
    assert written.path.stat().st_mode & 0o777 == 0o600
    assert places.private.stat().st_mode & 0o777 == 0o700


def test_the_cluster_file_systems_of_shared_research_computers_are_network_drives() -> None:
    """The large shared disks a research computer attaches were let through by their brand alone (lane ENV's probe)."""
    for kind in ("gpfs", "lustre", "beegfs", "panfs", "wekafs", "fuse.glusterfs", "autofs", "nfs4", "cifs", "ceph"):
        assert kind in inside.NETWORK_TYPES, kind


@posix_only
@pytest.mark.parametrize("kind", LOCAL_KINDS)
def test_a_local_disk_gives_no_caution(tmp_path: pathlib.Path, kind: str) -> None:
    places = _places(tmp_path, kind)
    assert inside.place_refusal(_target(places), places) == ""
    assert inside.place_caution(_target(places), places) == ""


@posix_only
def test_a_private_folder_under_a_mount_root_is_cautioned(tmp_path: pathlib.Path,
                                                          monkeypatch: pytest.MonkeyPatch) -> None:
    root = pathlib.Path(tmp_path, "mnt")
    root.mkdir()
    monkeypatch.setattr(inside, "MOUNT_ROOTS", (f"{root.resolve()}",))
    places = _places(tmp_path, private=pathlib.Path(root, "share", "synthtwin", "inside"))
    target = _target(places)
    assert inside.place_refusal(target, places) == ""
    assert "where network drives and other disks are attached" in inside.place_caution(target, places)
    assert inside.write_record(RECORD, target, places).size > 0


@posix_only
def test_another_disk_attached_between_the_private_folder_and_the_record_is_cautioned(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    places = _places(tmp_path)
    attached = pathlib.Path(places.private, "study")
    attached.mkdir(parents=True)
    places.private.chmod(0o700)
    attached.chmod(0o700)
    real = os.path.ismount
    monkeypatch.setattr(os.path, "ismount", lambda path: f"{path}" == f"{attached.resolve()}" or real(path))
    target = _target(places, "study")
    assert inside.place_refusal(target, places) == ""
    assert "another drive or disk is attached at" in inside.place_caution(target, places)
    assert inside.write_record(RECORD, target, places).size > 0


@posix_only
def test_a_folder_open_to_others_on_a_network_drive_is_said_not_refused(tmp_path: pathlib.Path) -> None:
    places = _places(tmp_path, "nfs4")
    places.private.mkdir(parents=True)
    places.private.chmod(0o755)
    target = _target(places)
    assert inside.place_refusal(target, places) == ""
    assert inside.open_to_others(target, places)
    words = errors.private_record_on_a_network_drive(f"{places.private}", inside.place_caution(target, places), True)
    assert "open to other accounts" in words
    inside.write_record(RECORD, target, places)
    # ...made private where the drive allows it (this disk does).
    assert places.private.stat().st_mode & 0o777 == 0o700
    assert not inside.open_to_others(target, places)


@posix_only
def test_a_folder_open_to_others_off_a_network_drive_is_still_refused(tmp_path: pathlib.Path) -> None:
    places = _places(tmp_path)
    places.private.mkdir(parents=True)
    places.private.chmod(0o755)
    assert "other accounts" in inside.place_refusal(_target(places), places)
    with pytest.raises(inside.InsideError):
        inside.write_record(RECORD, _target(places), places)


@posix_only
@pytest.mark.parametrize("on_a_network_drive", [True, False])
def test_a_drive_that_refuses_the_change_of_permissions(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch,
                                                        on_a_network_drive: bool) -> None:
    """Some network drives keep the permissions they were attached with: the record is written all the same there."""
    places = _places(tmp_path, "cifs" if on_a_network_drive else "")

    def refused(self: pathlib.Path, mode: int, **_named: object) -> None:
        raise PermissionError(1, "Operation not permitted", f"{self}")

    monkeypatch.setattr(pathlib.Path, "chmod", refused)
    target = _target(places)
    if on_a_network_drive:
        assert inside.write_record(RECORD, target, places).size > 0
        assert inside.load_record(target) == RECORD
    else:
        with pytest.raises(PermissionError):
            inside.write_record(RECORD, target, places)


@posix_only
@pytest.mark.parametrize("where", ["temporary", "downloads", "cloud", "version control", "outside"])
def test_every_other_refusal_stands_on_a_network_drive(tmp_path: pathlib.Path, where: str) -> None:
    places = _places(tmp_path, "nfs4")
    if where == "temporary":
        places = _places(tmp_path, "nfs4", private=pathlib.Path(tmp_path, "tmp", "synthtwin", "inside"),
                         mounts=((f"{pathlib.Path(tmp_path).resolve()}", "nfs4"),))
        target, words = _target(places), "temporary folder"
    elif where == "downloads":
        target, words = _target(places, "Downloads"), "downloads folder"
    elif where == "cloud":
        target, words = _target(places, "OneDrive"), "cloud service"
    elif where == "version control":
        work = pathlib.Path(places.private, "project")
        pathlib.Path(work, ".git").mkdir(parents=True)
        target, words = _target(places, "project"), "version control"
    else:
        target, words = pathlib.Path(places.private.parent, "cohort" + inside.SUFFIX), "outside your private data folder"
    assert words in inside.place_refusal(target, places)
    with pytest.raises(inside.InsideError):
        inside.write_record(RECORD, target, places)


def test_windows_and_its_rehearsal_give_no_caution(tmp_path: pathlib.Path) -> None:
    rehearsed = inside.default_places("nt", {"LOCALAPPDATA": "C:\\Users\\you\\AppData\\Local"}, "C:\\Users\\you")
    target = pathlib.PureWindowsPath(f"{rehearsed.private}", "cohort" + inside.SUFFIX)
    assert inside.place_caution(f"{target}", rehearsed) == ""
    assert not inside.open_to_others(f"{target}", rehearsed)


# -- the shipped commands -----------------------------------------------------------------------------------


def _private(folder: pathlib.Path) -> pathlib.Path:
    """The run's own installation's private folder, as `reliability_battery.installed` makes it."""
    return pathlib.Path(folder, "installation", "synthtwin", "inside")


def _local(folder: pathlib.Path) -> inside.Places:
    return inside.Places(_private(folder), (), (), installation.system_name(), ())


def _network(folder: pathlib.Path) -> inside.Places:
    """The same folder, the mount table naming the installation's folder a network drive (nfs4)."""
    drive = pathlib.Path(folder, "installation")
    drive.mkdir(parents=True, exist_ok=True)
    return inside.Places(_private(folder), (), (), installation.system_name(), ((f"{drive.resolve()}", "nfs4"),))


class _Made(typing.NamedTuple):
    folder: pathlib.Path
    product: B.Product
    events: "list[tuple[str, str]]"


def _made(folder: pathlib.Path, places: "typing.Callable[[pathlib.Path], inside.Places]", text: str) -> _Made:
    """Route S of the reliability battery (profile, its answered rounds, generate at seed 0), the screen's events kept.

    Each event is ("caution", its key) as `cli._warn` records one, or ("read", "") as the table reader is called.
    """
    from synthtwin import reading

    events: "list[tuple[str, str]]" = []
    warn = cli._warn
    read_table = reading.read_table

    def warned(message: str, caution: str = "", column: str = "", step: str = "") -> None:
        events.append(("caution", caution))
        warn(message, caution, column, step)

    def read(*given: typing.Any, **named: typing.Any) -> typing.Any:
        events.append(("read", ""))
        return read_table(*given, **named)

    chosen = places(folder)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(inside, "default_places", lambda *_given, **_named: chosen)
        patch.setattr(cli, "_warn", warned)
        patch.setattr(reading, "read_table", read)
        product = B.make_twins(folder, "T2", text, (0,), False)
    return _Made(folder, product, events)


@pytest.fixture(scope="module")
def pair(tmp_path_factory: pytest.TempPathFactory) -> "tuple[_Made, _Made]":
    """The visits table at the table floor, made twice: the private folder on this disk, then on a network drive."""
    if not POSIX:
        pytest.skip("the mount table is the POSIX side of the guard")
    text = T.text("T2", FLOOR_ROWS, 1)
    local = _made(tmp_path_factory.mktemp("net-local") / "product", _local, text)
    network = _made(tmp_path_factory.mktemp("net-network") / "product", _network, text)
    return local, network


def _outputs(made: _Made) -> "dict[str, bytes]":
    out = pathlib.Path(made.folder, "out")
    return {path.name: path.read_bytes() for path in sorted(out.iterdir()) if path.is_file()}


def _records(made: _Made) -> "list[pathlib.Path]":
    private = _private(made.folder)
    return sorted(private.glob(f"*{inside.SUFFIX}")) if private.exists() else []


def test_on_a_network_drive_the_caution_comes_before_the_table_is_read(pair) -> None:  # type: ignore[no-untyped-def]
    local, network = pair
    key = results.CAUTION_RECORD_ON_A_NETWORK_DRIVE
    assert ("caution", key) in network.events
    assert network.events.index(("caution", key)) < network.events.index(("read", ""))
    assert ("caution", key) not in local.events


def test_on_a_network_drive_the_run_completes_and_the_twin_is_drawn_from_the_record(pair) -> None:  # type: ignore[no-untyped-def]
    _local_made, network = pair
    assert not network.product.errors, network.product.errors
    assert network.product.relations
    assert len(_records(network)) == 1 and inside.carries_marker(_records(network)[0])
    report = pathlib.Path(network.folder, "out", "visits-twin-report.txt").read_text(encoding="utf-8")
    assert report.startswith(HEAD)


def test_the_description_and_twin_are_the_same_bytes_as_on_this_computer_s_own_disk(pair) -> None:  # type: ignore[no-untyped-def]
    local, network = pair
    mine, theirs = _outputs(local), _outputs(network)
    assert sorted(mine) == sorted(theirs)
    for name in ("visits-profile.json", "visits-profile.txt", "visits-questions.json", "visits-twin.csv",
                 "visits-twin-report.txt"):
        assert name in mine, sorted(mine)
    assert [name for name in mine if mine[name] != theirs[name]] == []
    assert local.product.twins == network.product.twins


def test_the_record_is_the_same_bytes_as_on_this_computer_s_own_disk(pair) -> None:  # type: ignore[no-untyped-def]
    local, network = pair
    ours, theirs = _records(local), _records(network)
    assert len(ours) == len(theirs) == 1
    # ...its name differs only by its folder's digest (`cli._inside_record_at`).
    assert ours[0].read_bytes() == theirs[0].read_bytes()


def _doctor(folder: pathlib.Path, places: inside.Places) -> "tuple[int, str]":
    said = io.StringIO()
    with pytest.MonkeyPatch.context() as patch, B.installed(folder):
        patch.setattr(inside, "default_places", lambda *_given, **_named: places)
        with contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            code = cli.main(["doctor"])
    return int(code), said.getvalue()


@posix_only
@pytest.mark.parametrize("on_a_network_drive", [True, False])
def test_the_doctor_says_it_before_any_work_and_never_as_a_problem(tmp_path: pathlib.Path,
                                                                    monkeypatch: pytest.MonkeyPatch,
                                                                    on_a_network_drive: bool) -> None:
    monkeypatch.setattr(cli, "_total_memory", lambda: 16 * 1024 ** 3)
    monkeypatch.setattr(cli, "_memory_bound", lambda _memory: None)
    places = _network(tmp_path) if on_a_network_drive else _local(tmp_path)
    monkeypatch.chdir(tmp_path)
    code, said = _doctor(tmp_path, places)
    notes = [line for line in said.splitlines() if line.startswith("  note ")]
    assert "PROBLEM" not in said
    if on_a_network_drive:
        assert code == 0
        assert len(notes) == 1 and "is on a network drive or another disk" in notes[0], said
        assert "check that this folder is yours alone and lies inside the protected data area" in notes[0]
        assert "read the note about the network drive above" in said
    else:
        assert code == 0 and notes == [] and "private folder" not in said, said


# -- the owner's rule of 2026-12-01 at full width: the installation's own folder and key, and a Windows mapped drive --
#
# "The app should work whenever we try, not just on isolated machines; warn, never block on a network drive." Two
# more stops a network drive could meet, each at a run's start, become cautions: (1) the data folder or private key a
# network drive shows open to other accounts (`installation.open_installation`'s `shared`), where off a network drive
# both still refuse; (2) a table or folder on a Windows mapped network drive, which the locality gate let through
# never (`paths.validate_local_path`'s re-validation of the resolved path), where a share form typed as such, a URL,
# a device form and a link are still refused.

import fixtures  # noqa: E402
from synthtwin import installation as inst  # noqa: E402
from synthtwin import paths  # noqa: E402

SHARE = "\\\\fileserver\\research"
MAPPED = "Z:\\study\\table.csv"


def _windows_resolution(monkeypatch: pytest.MonkeyPatch, resolved: str) -> None:
    """Windows itself, stood in for: the platform, and the resolution of a drive letter to the share it is mapped to."""
    monkeypatch.setattr(paths, "_platform", lambda: "win32")
    monkeypatch.setattr(paths, "_resolve_local", lambda raw, *, purpose, platform=None: pathlib.PureWindowsPath(resolved))


def test_a_mapped_network_drive_is_read_on_windows_and_named(monkeypatch: pytest.MonkeyPatch) -> None:
    _windows_resolution(monkeypatch, SHARE + "\\study\\table.csv")
    resolved = paths.validate_local_path(MAPPED, purpose="table")
    assert paths.network_share(resolved) == SHARE


@pytest.mark.parametrize("raw", ["\\\\fileserver\\research\\table.csv", "//fileserver/research/table.csv",
                                 "smb://fileserver/research/table.csv", "https://example.org/table.csv",
                                 "\\\\?\\C:\\table.csv", "\\\\.\\C:\\table.csv"])
def test_a_share_typed_as_such_a_url_and_a_device_form_are_still_refused_on_windows(
        monkeypatch: pytest.MonkeyPatch, raw: str) -> None:
    _windows_resolution(monkeypatch, SHARE + "\\study\\table.csv")
    with pytest.raises(paths.PathValidationError):
        paths.validate_local_path(raw, purpose="table")


def test_a_resolution_to_a_device_form_is_still_refused_on_windows(monkeypatch: pytest.MonkeyPatch) -> None:
    _windows_resolution(monkeypatch, "\\\\?\\UNC\\fileserver\\research\\table.csv")
    with pytest.raises(paths.PathValidationError):
        paths.validate_local_path(MAPPED, purpose="table")


@pytest.mark.parametrize("platform", ["linux", "darwin"])
def test_off_windows_a_resolution_to_a_share_form_is_still_refused(monkeypatch: pytest.MonkeyPatch,
                                                                    platform: str) -> None:
    _windows_resolution(monkeypatch, "//fileserver/research/table.csv")
    monkeypatch.setattr(paths, "_platform", lambda: platform)
    with pytest.raises(paths.PathValidationError):
        paths.validate_local_path("/data/table.csv", purpose="table")
    assert paths.network_share("//fileserver/research/table.csv") == ""


def test_a_windows_private_folder_on_a_mapped_drive_is_cautioned(tmp_path: pathlib.Path,
                                                                 monkeypatch: pytest.MonkeyPatch) -> None:
    places = inside.Places(pathlib.Path("Z:\\synthtwin\\inside"), (), (), "nt", ())
    monkeypatch.setattr(inside, "_rehearsed", lambda _places: False)
    monkeypatch.setattr(inside, "_resolved", lambda _path: pathlib.PureWindowsPath(SHARE + "\\synthtwin\\inside"))
    assert inside.place_caution("Z:\\synthtwin\\inside\\cohort" + inside.SUFFIX, places) == (
        f"Windows reaches it over the network, on the share {SHARE}")
    assert inside.folder_on_a_network_drive("Z:\\synthtwin", places).endswith(SHARE)


@posix_only
@pytest.mark.parametrize("on_a_network_drive", [True, False])
def test_an_open_key_on_a_network_drive_is_said_and_off_one_refused(tmp_path: pathlib.Path,
                                                                     monkeypatch: pytest.MonkeyPatch,
                                                                     on_a_network_drive: bool) -> None:
    with B.installed(tmp_path):
        pass
    folder = pathlib.Path(tmp_path, "installation", "synthtwin")
    pathlib.Path(inst.key_path(folder)).chmod(0o644)
    # A share that keeps the permissions it was attached with: synthtwin's change is let be.
    monkeypatch.setattr(inst, "_private_where_allowed", lambda _path, _mode, _name: None)
    opened = inst.open_installation(folder, key_now=False, shared=on_a_network_drive)
    inst.release(opened)
    if on_a_network_drive:
        assert opened.refusal == "" and len(opened.key) == inst.KEY_BYTES
        assert [words[:36] for words in opened.cautions] == ["WARNING: synthtwin's private key at "]
        assert inst.shows_open(folder)
    else:
        assert "can be read or changed by other accounts" in opened.refusal and opened.cautions == ()


@posix_only
@pytest.mark.parametrize("on_a_network_drive", [True, False])
def test_a_data_folder_others_may_change_on_a_network_drive_is_said_and_off_one_refused(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, on_a_network_drive: bool) -> None:
    folder = pathlib.Path(tmp_path, "synthtwin")
    folder.mkdir()
    folder.chmod(0o777)
    monkeypatch.setattr(inst, "_private_where_allowed", lambda _path, _mode, _name: None)
    opened = inst.open_installation(folder, key_now=False, shared=on_a_network_drive)
    inst.release(opened)
    if on_a_network_drive:
        assert opened.refusal == "" and opened.shared
        assert [words[:36] for words in opened.cautions] == ["WARNING: synthtwin's data folder at "]
    else:
        assert "can be changed by other accounts" in opened.refusal


@posix_only
def test_a_key_made_on_a_network_drive_that_shows_open_is_said(tmp_path: pathlib.Path,
                                                               monkeypatch: pytest.MonkeyPatch) -> None:
    folder = pathlib.Path(tmp_path, "synthtwin")
    opened = inst.open_installation(folder, key_now=False, shared=True)
    assert opened.shared and not folder.exists()
    monkeypatch.setattr(inst, "_mode_is_private", lambda _path, _name: False)
    reached = inst.with_key(opened)
    inst.release(reached)
    assert reached.key_made and reached.refusal == ""
    assert [words[:36] for words in reached.cautions] == ["WARNING: synthtwin's private key at "]


@posix_only
def test_on_a_network_drive_synthtwin_makes_the_key_private_where_the_drive_allows_it(tmp_path: pathlib.Path) -> None:
    with B.installed(tmp_path):
        pass
    folder = pathlib.Path(tmp_path, "installation", "synthtwin")
    key = pathlib.Path(inst.key_path(folder))
    key.chmod(0o644)
    opened = inst.open_installation(folder, key_now=False, shared=True)
    inst.release(opened)
    assert opened.refusal == "" and opened.cautions == ()
    assert key.stat().st_mode & 0o777 == 0o600


@posix_only
@pytest.mark.parametrize("on_a_network_drive", [True, False])
def test_the_private_report_s_open_folder_on_a_network_drive(tmp_path: pathlib.Path, on_a_network_drive: bool) -> None:
    folder = pathlib.Path(tmp_path, "reports")
    folder.mkdir()
    folder.chmod(0o755)
    refusal = cli._private_folder_refusal(folder, pathlib.Path(tmp_path, "out", "t-profile.json"), "posix",
                                          on_a_network_drive)
    assert (refusal == "") is on_a_network_drive


def _small_table(folder: pathlib.Path) -> pathlib.Path:
    """A plain table of 400 rows (the floor is a test device's to lift here): a number and a label."""
    rows = [[f"{index % 97 + 1}", fixtures.REGIONS[index % 4]] for index in range(400)]
    table = pathlib.Path(folder, "table", "t.csv")
    table.parent.mkdir(parents=True, exist_ok=True)
    table.write_text(fixtures.rows_to_csv(["reading", "region"], rows), encoding="utf-8", newline="\n")
    return table


def _profile_events(folder: pathlib.Path, places: inside.Places,
                    patch: pytest.MonkeyPatch) -> "tuple[int, str, list[tuple[str, str]]]":
    """`synthtwin profile` of the small table in this process, the floor lifted; its exit, its screen, its events."""
    from synthtwin import reading

    table = _small_table(folder)
    out = pathlib.Path(folder, "out")
    out.mkdir(exist_ok=True)
    events: "list[tuple[str, str]]" = []
    warn = cli._warn
    read_table = reading.read_table

    def warned(message: str, caution: str = "", column: str = "", step: str = "") -> None:
        events.append(("caution", caution))
        warn(message, caution, column, step)

    def read(*given: typing.Any, **named: typing.Any) -> typing.Any:
        events.append(("read", ""))
        return read_table(*given, **named)

    patch.setattr(inside, "default_places", lambda *_given, **_named: places)
    patch.setattr(cli, "_warn", warned)
    patch.setattr(reading, "read_table", read)
    said = io.StringIO()
    with B.installed(folder), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        code = cli.main(["profile", f"{table}", "--out-dir", f"{out}", "--replace"], small_tables_refused=False)
    return int(code), said.getvalue(), events


@posix_only
@pytest.mark.parametrize("on_a_network_drive", [True, False])
def test_through_the_command_an_open_key_on_a_network_drive_is_said_first_and_the_run_goes_on(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch, on_a_network_drive: bool) -> None:
    with B.installed(tmp_path):
        pass
    pathlib.Path(inst.key_path(pathlib.Path(tmp_path, "installation", "synthtwin"))).chmod(0o644)
    monkeypatch.setattr(inst, "_private_where_allowed", lambda _path, _mode, _name: None)
    places = _network(tmp_path) if on_a_network_drive else _local(tmp_path)
    code, said, events = _profile_events(tmp_path, places, monkeypatch)
    key = results.CAUTION_KEY_OPEN_ON_A_NETWORK_DRIVE
    if on_a_network_drive:
        assert code != 1 and pathlib.Path(tmp_path, "out", "t-profile.json").exists(), said
        assert "WARNING: synthtwin's private key at" in said
        assert events.index(("caution", key)) < events.index(("read", ""))
    else:
        assert code == 1 and "can be read or changed by other accounts" in said
        assert ("read", "") not in events and ("caution", key) not in events


def test_through_the_command_a_table_on_a_mapped_drive_is_said_first_and_the_run_goes_on(
        tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The table is read where it is; Windows' resolution of its drive letter to a share is stood in for."""
    real = paths.network_share
    monkeypatch.setattr(paths, "network_share", lambda path: SHARE if f"{path}".endswith("t.csv") else real(path))
    code, said, events = _profile_events(tmp_path, _local(tmp_path), monkeypatch)
    key = results.CAUTION_DATA_ON_A_NETWORK_DRIVE
    assert code != 1 and pathlib.Path(tmp_path, "out", "t-profile.json").exists(), said
    assert "is on a network drive: Windows reaches it over the network" in said
    assert "check that the share is private to you and lies inside the protected data area" in said
    assert events.count(("caution", key)) == 1
    assert events.index(("caution", key)) < events.index(("read", ""))


def test_the_doctor_says_a_table_on_a_mapped_drive_as_a_note(tmp_path: pathlib.Path,
                                                             monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "_total_memory", lambda: 16 * 1024 ** 3)
    monkeypatch.setattr(cli, "_memory_bound", lambda _memory: None)
    table = _small_table(tmp_path)
    real = paths.network_share
    monkeypatch.setattr(paths, "network_share", lambda path: SHARE if f"{path}".endswith("t.csv") else real(path))
    said = io.StringIO()
    with B.installed(tmp_path), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        monkeypatch.setattr(inside, "default_places", lambda *_given, **_named: _local(tmp_path))
        code = cli.main(["doctor", f"{table}"])
    notes = [line for line in said.getvalue().splitlines() if line.startswith("  note ")]
    assert code == 0 and "PROBLEM" not in said.getvalue()
    assert len(notes) == 1 and "is on a network drive (Windows reaches it over the network" in notes[0]
    assert "read the note about the network drive above" in said.getvalue()


@posix_only
def test_the_doctor_says_an_open_key_on_a_network_drive_loudly(tmp_path: pathlib.Path,
                                                               monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(cli, "_total_memory", lambda: 16 * 1024 ** 3)
    monkeypatch.setattr(cli, "_memory_bound", lambda _memory: None)
    monkeypatch.chdir(tmp_path)
    with B.installed(tmp_path):
        pass
    pathlib.Path(inst.key_path(pathlib.Path(tmp_path, "installation", "synthtwin"))).chmod(0o644)
    code, said = _doctor(tmp_path, _network(tmp_path))
    assert code == 0 and "PROBLEM" not in said
    assert "WARNING: the drive shows this folder, or synthtwin's private key beside it, open" in said
