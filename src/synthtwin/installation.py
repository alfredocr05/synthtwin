"""The installation's private key, its ledger and its lock (contract 4.6b.4; lane CHa, plan P4-D418).

IN FORCE since the landing that ships stage 6 (lane CHON, plan P4-D464):
every `synthtwin profile` run is switched and opens the installation
before the table is read (`cli._run_profile`); a run of the internal
unswitched setting, which no option reaches, never does.

THE KEY is 32 bytes from `secrets.token_bytes`, made by the first run on
the installation THAT REACHES THE CHAIN (`with_key`; the dated amendment
of 4.6b.4 of 2026-11-09: a run the table floor, a path or the reader
refuses makes no key, no folder and no entry) and kept in the
installation's DATA FOLDER, a folder
private to the user's account: on POSIX `$XDG_DATA_HOME/synthtwin` (or
`~/.local/share/synthtwin`; `~/Library/Application Support/synthtwin` on
macOS), the folder made 0700 and the key file 0600; on Windows
`%LOCALAPPDATA%\\synthtwin`, the user's own local application data. A key
file another account can read or write is refused, in plain words, until
it is fixed. The key is never written into the description, the twin,
any log, the shared report or the private report; the private report
names only the key file's path (`key_path`).

THE LEDGER is a file beside the key (0600). It holds, for each table
described on the installation, its name, its content hash
(`chain.content_hash`), the fingerprint of the key that described it
(keyed BLAKE2b of `b"key fingerprint"`, `person=b"synthtwin.kfp.1"`, a
domain no draw word uses) and the DESCRIPTION DIGEST of what that run
published (unkeyed BLAKE2b over the canonical description less the keys
that stamp the run, `person=b"synthtwin.desc.1"`). Its decisions are
printed on the screen of the person who holds the table and never
written into any published file (inventory row 33).

THE LOCK is a file made in the data folder with `pathlib.Path.touch(...,
exist_ok=False)`, which is `os.open` with `O_CREAT | O_EXCL` (standard
library, the same on every platform), held from the moment the ledger is
read until the description and its entry are both written. The entry is
written first, to a temporary file moved into place with `os.replace`
(`pathlib.Path.replace`), and the description after it.
"""

import dataclasses
import hashlib
import json
import os
import pathlib
import secrets
import sys

from synthtwin import canonical

FOLDER = "synthtwin"
KEY_FILE = "chain-key"
# The record holds JSON but takes no ending: it lives in the installation's
# data folder, never among the files a run leaves beside the twin.
LEDGER_FILE = "chain-ledger"
LOCK_FILE = "chain-profile.lock"
LEDGER_VERSION = 1
KEY_BYTES = 32

# The keys of a description that stamp the run rather than describe the
# table (contract 4.1: the producer's version; no key records a time or a
# path), left out of the protected publication.
STAMPS = ("created_with",)

PROCEED = "proceed"
WARN = "warn"
REFUSE = "refuse"


@dataclasses.dataclass(frozen=True)
class Entry:
    """One table's line of the ledger."""

    name: str
    content: str
    fingerprint: str
    digest: str
    between: bool


@dataclasses.dataclass(frozen=True)
class Decision:
    """What the ledger says about a run: proceed, warn and proceed, or refuse, and the words."""

    verdict: str
    words: str


def system_name() -> str:
    """`nt` on Windows, `posix` elsewhere, read from `sys.platform`."""
    return "nt" if sys.platform == "win32" else "posix"


def data_folder(
    os_name: "str | None" = None,
    environ: "dict[str, str] | None" = None,
    home: "str | None" = None,
    platform: "str | None" = None,
) -> pathlib.Path:
    """The installation's data folder on this platform (4.6b.4).

    `os_name`, `environ`, `home` and `platform` stand in for `os.name`,
    `os.environ`, the home folder and `sys.platform`, so the Windows form
    is tested on every platform.
    """
    name = os_name if os_name is not None else system_name()
    where = environ if environ is not None else dict(os.environ)
    own = home if home is not None else os.path.expanduser("~")
    system = platform if platform is not None else sys.platform
    if name == "nt":
        local = where["LOCALAPPDATA"] if "LOCALAPPDATA" in where else ""
        if not local:
            local = os.path.join(own, "AppData", "Local")
        return pathlib.Path(local, FOLDER)
    xdg = where["XDG_DATA_HOME"] if "XDG_DATA_HOME" in where else ""
    if xdg:
        return pathlib.Path(xdg, FOLDER)
    if system == "darwin":
        return pathlib.Path(own, "Library", "Application Support", FOLDER)
    return pathlib.Path(own, ".local", "share", FOLDER)


def key_path(folder: pathlib.Path) -> pathlib.Path:
    """The key file's path: the one thing about the key a report may name."""
    return pathlib.Path(folder, KEY_FILE)


def fingerprint(key: bytes) -> str:
    """The key's FINGERPRINT: keyed BLAKE2b of `b"key fingerprint"`, 8 bytes, as hex."""
    return hashlib.blake2b(
        b"key fingerprint", key=key, digest_size=8, person=b"synthtwin.kfp.1"
    ).hexdigest()


def description_digest(document: "dict[str, object]") -> str:
    """The DESCRIPTION DIGEST: unkeyed BLAKE2b over the protected publication, as hex.

    The whole description in its canonical serialization, less only the
    keys that stamp the run (`STAMPS`), so another setting, another column
    block or another chain each gives another digest, and a description
    whose `statistical` is `null` is digested whole too.
    """
    protected: "dict[str, object]" = {}
    for key in document:
        if key not in STAMPS:
            protected[key] = document[key]
    text = canonical.serialize(protected)
    return hashlib.blake2b(
        bytes(text, "utf-8"), digest_size=32, person=b"synthtwin.desc.1"
    ).hexdigest()


def publishes_between(document: "dict[str, object]") -> bool:
    """Whether a description publishes something between columns (`statistical` not null)."""
    if "relationships" not in document:
        return False
    block = document["relationships"]
    if not isinstance(block, dict) or "statistical" not in block:
        return False
    return block["statistical"] is not None


# -- THE WORDS PRINTED ON THE SCREEN (4.6b.4), never written anywhere ----
# ...in a physician's words: four by lane ASKFIX (the owner's rule of 12-08),
# the rest by lane FIX-C (the physician review of 40f, item 24) -- the key is
# the secret file, a description the summary, an option in backticks.


def words_changed(name: str) -> str:
    return (
        f"This table was summarised before under the name '{name}', and this "
        "run would write a different summary of it (an answer, a setting or a "
        "newer version of synthtwin changed it). Someone holding both "
        "summaries could narrow a small group of patients. If the earlier "
        "summary was never shared with anyone, run again adding "
        "`--replace-description`; otherwise share only the earlier one."
    )


def words_other_name(old: str) -> str:
    return (
        f"This table was summarised before under the name '{old}'. Summarising "
        "it again under another name would give a second, different summary, "
        "and someone holding both could narrow a small group of patients. Run "
        f"again adding `--name {old}`."
    )


def words_other_key(path: str) -> str:
    return (
        "This table was summarised before with a different secret file. "
        "Summarising it again could let someone who holds both summaries "
        f"narrow a small group of patients. Put the old secret file back at {path}; "
        "or, if no summary of this table made with the old one was ever "
        "shared, run again adding `--replace-description`."
    )


def words_name_reused(name: str) -> str:
    return (
        f"A different table was summarised before under the name '{name}'. If "
        "this is a newer extract of the same table, share only one of the two "
        "summaries with the same people; if it is a different table, run "
        "again adding `--name` and a new name."
    )


def words_key_missing(path: str) -> str:
    return (
        f"The secret file synthtwin keeps at {path} is missing, but this computer "
        "has summarised tables before. Put the file back. If it is lost, run "
        "again adding `--new-key`: each table summarised before will then be "
        "refused until you confirm, by adding `--replace-description`, that its "
        "earlier summaries were never shared."
    )


def words_key_made(path: str) -> str:
    return (
        f"synthtwin made a new secret file on this computer, {path}. Keep it: "
        "making the summary of the same table again needs it."
    )


def words_ledger_started(path: str) -> str:
    return (
        "No record of earlier summaries was found beside the secret file "
        f"at {path}, so a new record was started. If this computer "
        "summarised tables before, summarise each again only under its old name."
    )


def words_ledger_unreadable(path: str) -> str:
    return (
        f"The record of earlier summaries at {path} cannot be read. Put back "
        "a copy that can; or, if no summary made on this computer was "
        "ever shared, move it aside and run again."
    )


def words_locked(path: str) -> str:
    return (
        "Another synthtwin run is making a summary on this computer. Run again "
        "when it has finished. If none is running (the computer stopped during "
        f"a run), delete {path} and run again."
    )


def words_key_open(path: str) -> str:
    return (
        f"The secret file at {path} can be read or changed by other accounts on "
        "this computer. Make it readable by you alone (on macOS or Linux, type "
        f"`chmod 600 '{path}'`), then run again."
    )


def words_new_key_refused() -> str:
    return (
        "`--new-key` makes a new secret file only where this computer has "
        "summarised tables before and its secret file is gone (lost, or moved "
        "aside because it was damaged). Run again without it."
    )


def words_key_damaged(path: str, described_before: bool) -> str:
    then = (
        " adding `--new-key`: each table summarised before will then be refused "
        "until you confirm, by adding `--replace-description`, that its earlier "
        "summaries were never shared."
        if described_before
        else "."
    )
    return (
        f"The secret file at {path} is damaged: it does not hold the "
        f"{KEY_BYTES} bytes synthtwin wrote there. Put back a good copy if you have one. "
        "Otherwise move the damaged file aside (rename it) and run again" + then
    )


def words_folder_open(path: str) -> str:
    return (
        f"The data folder at {path} can be changed by other accounts on this "
        "computer, so the record of earlier summaries in it could be "
        "replaced. Make it yours alone (on macOS or Linux, type `chmod 700 "
        f"'{path}'`), then run again."
    )


# THE SAME TWO, ON A NETWORK DRIVE (lane NET, the owner's decision of
# 2026-12-01: warn, never block, on a network drive). A share attached with
# fixed permissions shows every folder and file open whatever is asked of
# it, so the refusals above would stop every run there and the person could
# not cure them. On a network drive synthtwin sets the folder 0700 and the
# key 0600 where the drive allows it, and where the drive still shows them
# open these words are a caution given at the start of the run, which goes on.
_ON_A_SHARE_ADVICE = (
    "This is best avoided: ask whoever looks after the drive to make your folder private to you, or point the "
    "variable XDG_DATA_HOME (on Windows, LOCALAPPDATA) at a private folder on this computer's own disk and run again. The run goes on."
)


def words_folder_open_on_a_share(path: str) -> str:
    return (
        f"WARNING: synthtwin's data folder at {path} is on a network drive that shows it open to other accounts, "
        "and synthtwin could not make it yours alone there. Other people on that drive may be able to change the "
        "record of earlier summaries in it and to read the private files synthtwin keeps of each table. "
        + _ON_A_SHARE_ADVICE
    )


def words_key_open_on_a_share(path: str) -> str:
    return (
        f"WARNING: synthtwin's secret file at {path} is on a network drive that shows it readable by other "
        "accounts, and synthtwin could not make it yours alone there. Other people on that drive may be able to "
        "read it. " + _ON_A_SHARE_ADVICE
    )


def shows_open(folder: pathlib.Path, os_name: "str | None" = None) -> bool:
    """Whether the data folder stands and other accounts may change it, or its key stands and they may read it (POSIX; lane NET).

    What `open_installation` refuses off a network drive and cautions on
    one, read without opening anything: the doctor's note says it before
    any work. False on Windows. Reads two modes; writes nothing; raises
    nothing.
    """
    name = os_name if os_name is not None else system_name()
    if name == "nt":
        return False
    try:
        here = pathlib.Path(f"{folder}")
        if here.is_dir() and not _folder_is_private(here, name):
            return True
        key_file = pathlib.Path(key_path(here))
        return key_file.is_file() and not _mode_is_private(key_file, name)
    except OSError:
        return False


def _private_where_allowed(path: pathlib.Path, mode: int, os_name: str) -> None:
    """On a network drive, set `path` to `mode` where the drive allows it; a drive that refuses is let be (lane NET)."""
    if os_name == "nt":
        return
    try:
        pathlib.Path(f"{path}").chmod(mode)
    except OSError:
        return


# -- THE KEY ---------------------------------------------------------------


@dataclasses.dataclass(frozen=True)
class Opened:
    """The installation opened for one run: its key and its ledger, or a refusal.

    `had_ledger`, `key_made` and `made_folder` say what THIS run found and
    made (lane CHON's repair 1, 4.6b.4 amended 2026-11-12): whether a
    ledger stood when it was read, whether the run made the key, and the
    first folder of the data folder's path the run made ('' where it made
    none), so a run that reaches the chain and then writes no description
    takes back what it left (`withdraw`, `remove_made_folder`).

    `shared` says the data folder lies on a network drive (lane NET: the
    caller reads it, `inside.folder_on_a_network_drive`), where the folder
    and key that show open to other accounts are `cautions` (said at the
    run's start, the run going on) rather than refusals.
    """

    folder: pathlib.Path
    key: bytes = dataclasses.field(repr=False)
    entries: "tuple[Entry, ...]"
    lines: "tuple[str, ...]"
    refusal: str
    locked: bool
    had_ledger: bool = True
    key_made: bool = False
    made_folder: str = ""
    shared: bool = False
    cautions: "tuple[str, ...]" = ()


def _mode_is_private(path: pathlib.Path, os_name: str) -> bool:
    """POSIX: no permission for the group or others. Windows: the folder's own (no POSIX mode)."""
    if os_name == "nt":
        return True
    here = pathlib.Path(path)
    return here.stat().st_mode & 0o077 == 0


def _read_ledger(path: pathlib.Path) -> "tuple[Entry, ...] | None":
    """The ledger's entries, or None where it cannot be read."""
    here = pathlib.Path(path)
    try:
        loaded = json.loads(here.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        return None
    if not isinstance(loaded, dict) or "version" not in loaded or "tables" not in loaded:
        return None
    if loaded["version"] != LEDGER_VERSION or not isinstance(loaded["tables"], list):
        return None
    out: "list[Entry]" = []
    for entry in loaded["tables"]:
        if not isinstance(entry, dict):
            return None
        fields: "list[object]" = []
        for key in ("name", "content", "fingerprint", "digest", "between"):
            if key not in entry:
                return None
            fields += [entry[key]]
        name, content, mark, digest, between = fields
        if not (isinstance(name, str) and isinstance(content, str) and isinstance(mark, str) and isinstance(digest, str) and isinstance(between, bool)):
            return None
        out += [Entry(name, content, mark, digest, between)]
    return tuple(out)


def _folder_is_private(path: pathlib.Path, os_name: str) -> bool:
    """POSIX: no account but the owner may change the folder. Windows: the user's own local data."""
    if os_name == "nt":
        return True
    return pathlib.Path(path).stat().st_mode & 0o022 == 0


def open_installation(
    folder: pathlib.Path,
    new_key: bool = False,
    os_name: "str | None" = None,
    key_now: bool = True,
    shared: bool = False,
) -> Opened:
    """Open the data folder before anything is read: take the lock, read the key and the ledger.

    Refuses (an `Opened` whose `refusal` holds the words) where the data
    folder can be changed by other accounts (POSIX), where another run
    holds the lock, where a ledger stands without a key (unless
    `new_key`), where the key file is damaged (move it aside, then run
    again, with `new_key` where a ledger stands), where the ledger cannot
    be read, or where the key file is open to other accounts. Makes the
    folder and the key where neither key nor ledger exists. Anything
    raised after the lock is taken (a full disk while the key is written)
    removes the lock before it goes on. `os_name` stands in for `os.name`.

    ``key_now`` False is the shipped command's reading (lane CHON, plan
    P4-D464; 4.6b.4 amended 2026-11-09): every refusal above is read as
    before, but NOTHING IS MADE -- a data folder that does not stand is
    not made and no lock is taken in it, and a key is not made -- until
    the run reaches the chain (`with_key`), so a run refused before that
    leaves no new key, folder or ledger entry behind.

    ``shared`` True (lane NET, the owner's decision of 2026-12-01: warn,
    never block, on a network drive): the data folder lies on a network
    drive (the caller reads it). There synthtwin sets the folder 0700 and
    the key 0600 where the drive allows it, and a folder or key the drive
    still shows open to other accounts is a caution in `Opened.cautions`
    (`words_folder_open_on_a_share`, `words_key_open_on_a_share`), said at
    the run's start, not a refusal. Off a network drive (False) both
    refuse exactly as before.
    """
    name = os_name if os_name is not None else system_name()
    here = pathlib.Path(folder)
    if not key_now and not here.exists():
        # Nothing stands: nothing is read, and nothing is made yet. A
        # ledger cannot stand where the folder does not, so `--new-key`
        # is refused here as it would be beside an empty folder.
        if new_key:
            return Opened(folder, b"", (), (), words_new_key_refused(), False)
        return Opened(folder, b"", (), (), "", False, shared=shared)
    here.mkdir(mode=0o700, parents=True, exist_ok=True)
    # An existing folder keeps the mode it had: one other accounts can
    # change lets them swap the ledger (Codex's item 11 on repair 1).
    # ...but on a network drive it is made private where the drive allows
    # it, and said where the drive does not (lane NET).
    said = _folder_said(here, name, shared)
    if said is None:
        return Opened(folder, b"", (), (), words_folder_open(f"{here}"), False)
    lock = pathlib.Path(folder, LOCK_FILE)
    try:
        lock.touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        return Opened(folder, b"", (), (), words_locked(f"{lock}"), False)
    try:
        return _with_cautions(_opened_under_lock(folder, new_key, name, key_now, shared), said, shared)
    except BaseException:
        # Codex's item 13 on repair 1: a failure here left the lock behind.
        if lock.exists():
            lock.unlink()
        raise


def with_key(opened: Opened, new_key: bool = False, os_name: "str | None" = None) -> Opened:
    """The installation as the run reaches the chain: its key, made now where none stands (4.6b.4 amended 2026-11-09).

    `opened` is `open_installation(..., key_now=False)`'s. Where it holds
    a key, or a refusal, it is returned as it is. Otherwise the data
    folder is made (0700) where it does not stand, the lock taken where
    `opened` holds none, and the key and the ledger read again under it
    (another run may have made them since), the key made where neither
    stands -- `words_key_made` then among the lines; every refusal of
    `open_installation` stands. A lock this call takes is removed if it
    raises. Lane CHON, plan P4-D464.
    """
    if opened.key or opened.refusal:
        return opened
    name = os_name if os_name is not None else system_name()
    here = pathlib.Path(opened.folder)
    shared = opened.shared
    if not opened.locked:
        made = first_missing(here)
        here.mkdir(mode=0o700, parents=True, exist_ok=True)
        # ...on a network drive (lane NET, `opened.shared`) a folder the drive shows open is said, not refused.
        said = _folder_said(here, name, shared)
        if said is None:
            return Opened(opened.folder, b"", (), (), words_folder_open(f"{here}"), False)
        lock = pathlib.Path(opened.folder, LOCK_FILE)
        try:
            lock.touch(mode=0o600, exist_ok=False)
        except FileExistsError:
            return Opened(opened.folder, b"", (), (), words_locked(f"{lock}"), False)
        try:
            return dataclasses.replace(
                _with_cautions(_opened_under_lock(opened.folder, new_key, name, True, shared), said, shared),
                made_folder=made)
        except BaseException:
            if lock.exists():
                lock.unlink()
            raise
    return _with_cautions(_opened_under_lock(opened.folder, new_key, name, True, shared), (), shared)


def _folder_said(here: pathlib.Path, name: str, shared: bool) -> "tuple[str, ...] | None":
    """The data folder's own permission: () where it is private, None where it refuses, its caution on a network drive (lane NET).

    Off a network drive a folder other accounts may change refuses (None),
    as before. On one (``shared``) it is first set 0700 where the drive
    allows it, and where the drive still shows it open the caution is
    returned, the run going on.
    """
    if _folder_is_private(here, name):
        return ()
    if not shared:
        return None
    _private_where_allowed(here, 0o700, name)
    if _folder_is_private(here, name):
        return ()
    return (words_folder_open_on_a_share(f"{here}"),)


def _with_cautions(opened: Opened, said: "tuple[str, ...]", shared: bool) -> Opened:
    """`opened` with the folder's caution before the key's, and whether it lies on a network drive (lane NET)."""
    if opened.refusal:
        return opened
    return dataclasses.replace(opened, shared=shared, cautions=said + opened.cautions)


def first_missing(folder: pathlib.Path) -> str:
    """The first folder of `folder`'s path that does not stand yet ('' where `folder` stands): what a run would make."""
    here = pathlib.Path(f"{folder}")
    missing = ""
    while not here.exists():
        missing = f"{here}"
        above = pathlib.Path(os.path.dirname(f"{here}"))
        if above == here:
            break
        here = above
    return missing


def _opened_under_lock(folder: pathlib.Path, new_key: bool, name: str, key_now: bool = True,
                       shared: bool = False) -> Opened:
    """`open_installation`'s reading of the key and the ledger, the lock held; the key made only where ``key_now``.

    On a network drive (``shared``, lane NET) a key the drive shows open to
    other accounts is first set 0600 where the drive allows it and, where
    it still shows open, read all the same with its caution in `cautions`;
    off one it refuses as before. A key made on a network drive that the
    drive shows open is said the same way.
    """
    key_file = pathlib.Path(key_path(folder))
    ledger_file = pathlib.Path(folder, LEDGER_FILE)
    lines: "list[str]" = []
    has_key = key_file.is_file()
    has_ledger = ledger_file.is_file()
    if new_key and (has_key or not has_ledger):
        return Opened(folder, b"", (), (), words_new_key_refused(), True)
    entries: "tuple[Entry, ...]" = ()
    if has_ledger:
        read = _read_ledger(ledger_file)
        if read is None:
            return Opened(folder, b"", (), (), words_ledger_unreadable(f"{ledger_file}"), True)
        entries = read
    key = b""
    cautions: "tuple[str, ...]" = ()
    if has_key:
        if not _mode_is_private(key_file, name) and shared:
            _private_where_allowed(key_file, 0o600, name)
            if not _mode_is_private(key_file, name):
                cautions = (words_key_open_on_a_share(f"{key_file}"),)
        if not _mode_is_private(key_file, name) and not shared:
            return Opened(folder, b"", (), (), words_key_open(f"{key_file}"), True)
        try:
            key = key_file.read_bytes()
        except OSError:
            key = b""
        if len(key) != KEY_BYTES:
            # Never overwritten: the person moves it aside (Codex's item 12
            # on repair 1: the old words sent them to --new-key, which
            # refused a key file that exists).
            return Opened(folder, b"", (), (), words_key_damaged(f"{key_file}", has_ledger), True)
    elif has_ledger and not new_key:
        return Opened(folder, b"", (), (), words_key_missing(f"{key_file}"), True)
    if not key and not key_now:
        # Read, not made: the run makes it when it reaches the chain.
        return Opened(folder, b"", entries, tuple(lines), "", True, has_ledger)
    key_made = False
    if not key:
        key = secrets.token_bytes(KEY_BYTES)
        key_file.touch(mode=0o600, exist_ok=False)
        try:
            if shared:
                # ...on a network drive where the drive allows it (lane NET), said below where it does not.
                _private_where_allowed(key_file, 0o600, name)
            elif name != "nt":
                key_file.chmod(0o600)
            key_file.write_bytes(key)
        except BaseException:
            # A key half written is no key: the next run makes it again.
            key_file.unlink()
            raise
        key_made = True
        lines += [words_key_made(f"{key_file}")]
        if shared and not _mode_is_private(key_file, name):
            cautions = (words_key_open_on_a_share(f"{key_file}"),)
    if has_key and not has_ledger:
        lines += [words_ledger_started(f"{key_file}")]
    return Opened(folder, key, entries, tuple(lines), "", True, has_ledger, key_made, cautions=cautions)


def release(opened: Opened) -> None:
    """Remove the lock this run holds; nothing where it holds none."""
    if opened.locked:
        lock = pathlib.Path(opened.folder, LOCK_FILE)
        if lock.exists():
            lock.unlink()


# -- THE LEDGER'S DECISIONS (4.6b.4) --------------------------------------


def decide(
    opened: Opened,
    name: str,
    content: str,
    digest: str,
    between: bool,
    replace: bool = False,
) -> Decision:
    """The ledger's decision on one run, read before anything is published.

    - same content, name and key, same description: proceed;
    - same content, name and key, a different description where either
      publishes something between columns: refused (proceeds with
      `replace`); where neither does, recorded without a refusal;
    - the same content under another name: refused;
    - the same content under another key: refused (proceeds with `replace`);
    - a different content under a name already used: a one-line warning.
    """
    mark = fingerprint(opened.key)
    for entry in opened.entries:
        if entry.content != content:
            continue
        if entry.name != name:
            return Decision(REFUSE, words_other_name(entry.name))
        if entry.fingerprint != mark:
            if replace:
                return Decision(PROCEED, "")
            return Decision(REFUSE, words_other_key(f"{key_path(opened.folder)}"))
        if entry.digest == digest:
            return Decision(PROCEED, "")
        if not entry.between and not between:
            return Decision(PROCEED, "")
        if replace:
            return Decision(PROCEED, "")
        return Decision(REFUSE, words_changed(name))
    for entry in opened.entries:
        if entry.name == name:
            return Decision(WARN, words_name_reused(name))
    return Decision(PROCEED, "")


def record(opened: Opened, entry: Entry) -> None:
    """Write the run's entry, replacing the table's earlier one, by a temporary file moved into place."""
    kept: "list[Entry]" = []
    for old in opened.entries:
        if old.content == entry.content:
            continue
        kept += [old]
    kept += [entry]
    _write_ledger(opened.folder, kept)


def _write_ledger(folder: pathlib.Path, entries: "list[Entry]") -> None:
    """The ledger holding `entries`, written to a temporary file moved into place (0600)."""
    written: "list[dict[str, object]]" = []
    for entry in entries:
        written += [dataclasses.asdict(entry)]
    text = json.dumps({"tables": written, "version": LEDGER_VERSION}, sort_keys=True, indent=2) + "\n"
    target = pathlib.Path(folder, LEDGER_FILE)
    temporary = pathlib.Path(folder, LEDGER_FILE + ".new")
    if temporary.exists():
        temporary.unlink()
    temporary.touch(mode=0o600, exist_ok=False)
    temporary.write_text(text, encoding="utf-8", newline="\n")
    temporary.replace(target)


def withdraw(opened: Opened, recorded: bool) -> None:
    """Take back what a run that wrote NO description left in the data folder, the lock still held.

    Lane CHON's repair 1 (LANE CHON RULINGS 5 (2); 4.6b.4 amended
    2026-11-12): a run refused after it reached the chain, or whose write
    failed after its entry was recorded, leaves no new key and no entry
    for a description never written. Where `recorded`, the ledger is
    written back as the run read it (its entries before this run's), or
    removed where none stood; the key is removed where this run made it.
    Nothing where the run holds no lock (it opened nothing).
    """
    if not opened.locked:
        return
    folder = pathlib.Path(opened.folder)
    if recorded:
        if opened.had_ledger:
            _write_ledger(folder, list(opened.entries))
        else:
            ledger = pathlib.Path(folder, LEDGER_FILE)
            if ledger.exists():
                ledger.unlink()
    if opened.key_made:
        key = pathlib.Path(f"{key_path(folder)}")
        if key.exists():
            key.unlink()


def remove_made_folder(opened: Opened) -> None:
    """After `release`: the folders this run made for the data folder, where nothing stands in them (`Opened.made_folder`)."""
    if not opened.made_folder:
        return
    top = pathlib.Path(opened.made_folder)
    here = pathlib.Path(f"{opened.folder}")
    if top != here and top not in here.parents:
        return
    while True:
        if not here.is_dir() or any(here.iterdir()):
            return
        here.rmdir()
        above = pathlib.Path(os.path.dirname(f"{here}"))
        if here == top or above == here:
            return
        here = above
