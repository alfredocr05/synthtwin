r"""Path-locality validation (Phase 0 plan, D6.1).

synthtwin accepts only plain paths to files and folders on the local
computer.  This module is the single gate that every user-supplied
input, output, or temp path must pass, in every phase.  The order of
operations is fixed by the plan and is security-relevant:

1.  Lexical checks run on the raw string BEFORE any filesystem call.
    Rejected outright: URL forms (``scheme://``), Windows shared-network
    (UNC) forms (``\\server``, ``//server``), and Windows
    device/namespace forms (``\\.\``, ``\\?\``), in either slash style.
2.  On Windows, every existing path component is examined with
    ``os.lstat`` and the path is rejected if any component is a reparse
    point (symbolic link, junction, or mount point).  Only the link
    node's own local metadata is read; the link target is never read or
    followed, so no remote traversal can occur.  A component whose
    metadata cannot be read (other than one that simply does not exist
    yet) also causes rejection: an unexamined component never reaches
    resolution.  ``Path.resolve()`` runs only after this walk finds no
    reparse points.
3.  On POSIX, symbolic links are permitted: the path is resolved and
    the resolved string is re-validated against the same lexical rules.
4.  On Windows the resolved string is re-validated too, with ONE
    difference since the owner's decision of 2026-12-01 (lane NET: warn,
    never block, on a network drive): a drive letter the person typed
    that Windows resolves to the share it is mapped to (``\\server\share``)
    is a MAPPED NETWORK DRIVE -- a drive the operating system presents as
    a local path and reads for synthtwin -- and is accepted; the commands
    say so before any work (`network_share`). A share form TYPED as such,
    a URL, a device or namespace form, and a link on the way are refused
    exactly as before, and synthtwin itself still speaks no network
    protocol: it opens the path as a file.

Links are legitimately rare in this tool's audience workflows; the
Windows restriction and its rationale are documented in SECURITY.md,
together with the named residuals (OS-transparent network mounts,
local-actor TOCTOU, and code supplied by the caller -- an object or a
callable handed to a synthtwin public function runs in the caller's
own process under the caller's own authority, so this boundary governs
what synthtwin's own code initiates, not what a caller chooses to run
against themselves).

Imports here are restricted to the exact Phase 0 allowlist (plan D6.2):
``pathlib``, ``os`` (``os.getcwd`` and ``os.lstat`` are used), ``sys``,
and ``typing``.
"""

import os
import pathlib
import sys
import typing

# Windows marks symbolic links, junctions, and mount points with this
# bit in a file's attribute flags (FILE_ATTRIBUTE_REPARSE_POINT in the
# Win32 API).  The standard-library `stat` module also defines it, but
# `stat` is not on the Phase 0 import allowlist (plan D6.2), so the
# fixed Win32 value is spelled out here instead.
FILE_ATTRIBUTE_REPARSE_POINT = 0x400

_ADVICE = (
    "Please give a plain path to a file or folder on this computer, for "
    "example /home/you/data on Linux or macOS, or C:\\Users\\you\\data "
    "on Windows."
)


class PathValidationError(ValueError):
    """A user-supplied path was rejected by the path-locality rules."""


class _LinkDetails(typing.Protocol):
    """The single metadata field the Windows component walk reads.

    ``os.lstat`` results carry ``st_file_attributes`` only on Windows,
    and the walk itself runs for the ``"win32"`` platform string on any
    OS (the test suite drives it with fakes), so the field is named
    here rather than through the platform-specific ``stat_result``.
    """

    st_file_attributes: int


def _is_sep(character: str) -> bool:
    """True if ``character`` is a path separator in either slash style."""
    return character == "/" or character == "\\"


def _url_scheme(text: str) -> str | None:
    """Return the scheme if ``text`` is shaped like ``scheme://...``.

    ``text`` must be a string.  The leading type check rejects any
    value that is not a string instance with a plain-language
    PathValidationError, before any other work.  It does not attempt
    to settle that the value is exactly a built-in ``str``: a ``str``
    subclass passes ``isinstance`` and may supply its own ``find``.
    The check is also the shape the offline scanner recognizes before
    it accepts the ``text.find`` call below, under the best-effort
    scope that scanner states for itself.

    Scheme syntax follows the URL standard (RFC 3986 section 3.1): one
    ASCII letter, then zero or more ASCII letters, digits, ``+``, ``-``,
    or ``.``, immediately followed by ``://`` at the very start of the
    string (so forms like ``git+ssh://`` are caught).  Returns None when
    ``text`` is not shaped that way.
    """
    if not isinstance(text, str):
        raise PathValidationError(
            "A path was given in a form that is not plain text. "
            "Please write the path as ordinary text. " + _ADVICE
        )
    marker = text.find("://")
    if marker <= 0:
        return None
    scheme = text[:marker]
    first = scheme[0]
    if not ("a" <= first <= "z" or "A" <= first <= "Z"):
        return None
    for ch in scheme[1:]:
        if not (
            "a" <= ch <= "z"
            or "A" <= ch <= "Z"
            or "0" <= ch <= "9"
            or ch == "+"
            or ch == "-"
            or ch == "."
        ):
            return None
    return scheme


def _rejection_reason(text: str) -> str | None:
    """Plain-language reason to reject ``text``, or None if it is clean.

    Purely lexical: this function never touches the filesystem.  It is
    applied to the raw input string first, and again to the resolved
    path string after resolution.
    """
    scheme = _url_scheme(text)
    if scheme is not None:
        return (
            f"it looks like a web or network address (it starts with "
            f"'{scheme}://'). synthtwin never reads from or writes to "
            f"the network."
        )
    if (
        len(text) >= 4
        and _is_sep(text[0])
        and _is_sep(text[1])
        and (text[2] == "." or text[2] == "?")
        and _is_sep(text[3])
    ):
        return (
            "it starts with a special Windows device prefix ('\\\\.\\' "
            "or '\\\\?\\'). synthtwin does not accept these prefixes "
            "because they bypass normal path handling."
        )
    if len(text) >= 2 and _is_sep(text[0]) and _is_sep(text[1]):
        return (
            "it starts with two slashes, which is how a shared network "
            "location is written (for example '\\\\server\\share'). "
            "synthtwin never reads from or writes to the network."
        )
    return None


def _resolve_local(
    raw: str, *, purpose: str, platform: str | None = None
) -> pathlib.Path:
    """Resolve ``raw`` after the platform link checks; return the result.

    ``platform`` defaults to ``sys.platform``; it is a parameter so the
    Windows component walk can be exercised on any OS by the test suite.

    On ``"win32"`` every existing path component is examined with
    ``os.lstat`` and the path is rejected if any component is a reparse
    point (symbolic link, junction, or mount point).  Only a component
    that simply does not exist yet (or sits under a plain file) lets the
    walk continue; any other metadata failure - for example no
    permission to read the component - also rejects the path, because a
    component that could not be safely examined must never reach
    resolution.  ``Path.resolve()`` runs only after the walk finishes.

    On every other platform the path is resolved directly; the caller
    re-validates the resolved string against the lexical rules.

    Raises PathValidationError with a plain-language explanation.
    """
    if platform is None:
        platform = sys.platform
    if platform != "win32":
        return pathlib.Path(raw).resolve()

    candidate = pathlib.Path(raw)
    if not candidate.is_absolute():
        candidate = pathlib.Path(os.getcwd()) / candidate
    # Walk every existing component with os.lstat.  lstat reads the
    # component's own metadata and never follows a link, so a link
    # to a network location is rejected without any remote access.
    prefix: pathlib.Path | None = None
    for part in candidate.parts:
        prefix = pathlib.Path(part) if prefix is None else prefix / part
        try:
            details = typing.cast("_LinkDetails", os.lstat(prefix))
        except (FileNotFoundError, NotADirectoryError):
            # This component does not exist yet (for example an
            # output file about to be created), or a plain file sits
            # where a folder name was given.  Nothing to examine.
            continue
        except OSError as error:
            # Any other failure (no permission, a file in use by
            # another program, ...) means this component exists but
            # could not be checked for links.  Refuse the path rather
            # than resolve something that was never examined.
            raise PathValidationError(
                f"The {purpose} path {raw!r} was not accepted: the "
                f"part {str(prefix)!r} could not be safely examined, "
                f"so synthtwin cannot confirm it is not a link to a "
                f"network location. Please check that you are allowed "
                f"to open every folder on this path and that no other "
                f"program is holding it, then try again."
            ) from error
        if details.st_file_attributes & FILE_ATTRIBUTE_REPARSE_POINT:
            raise PathValidationError(
                f"The {purpose} path {raw!r} was not accepted: "
                f"{str(prefix)!r} is a link (a symbolic link, "
                f"junction, or mount point). On Windows, synthtwin "
                f"refuses links because a link can quietly lead to "
                f"a network location. Please spell out the real "
                f"folder the link points to and use that path "
                f"instead."
            )
    # Resolution is invoked only after the walk found no links.
    return candidate.resolve()


def validate_local_path(raw: str, *, purpose: str) -> pathlib.Path:
    r"""Validate ``raw`` as a plain local path; return the resolved path.

    ``purpose`` names what the path is for (for example "input",
    "output", or "temp") and appears in every error message.

    Guarantees (plan D6.1): ``raw`` must be a string, and any value
    that is not a string instance is rejected with a plain-language
    PathValidationError before anything else happens (the check
    rejects non-strings; it does not attempt to settle that the value
    is exactly a built-in ``str``); lexical rejection of URL, UNC, and
    Windows device forms happens on the raw string before any
    filesystem call;
    on Windows, a path with a reparse-point component (symbolic link,
    junction, mount point) is rejected without the target ever being
    read or followed, a path with an existing component that could not
    be safely examined is rejected as well, and resolution runs only
    after that walk; on POSIX, symbolic links are followed and the
    resolved string is re-validated against the same lexical rules; on
    Windows the resolved string is re-validated as well, and the one
    resolved form accepted there is a mapped network drive's share
    (``\\server\share``, `_mapped_share`; lane NET, the owner's decision
    of 2026-12-01), which `network_share` names for the caution the
    commands give before any work; such a path is returned as the drive
    letter typed, made absolute, so validating the returned path again
    takes the same road and accepts it.

    Raises PathValidationError (a ValueError) with a plain-language
    explanation of what was rejected and what to do instead.
    """
    # The type gate: reject anything that is not a string instance,
    # with a plain-language message the caller can act on.  It does not
    # attempt to settle that the value is exactly a built-in `str` --
    # a `str` subclass passes `isinstance` -- and is not meant to.
    if not isinstance(raw, str):
        raise PathValidationError(
            f"The {purpose} path must be written as plain text, but a "
            f"different kind of value was given. {_ADVICE}"
        )
    if raw == "":
        raise PathValidationError(
            f"The {purpose} path is empty. Please give the path to a "
            f"file or folder on this computer."
        )

    reason = _rejection_reason(raw)
    if reason is not None:
        raise PathValidationError(
            f"The {purpose} path {raw!r} was not accepted: {reason} {_ADVICE}"
        )

    resolved = _resolve_local(raw, purpose=purpose)

    # Re-validate the resolved string against the same lexical rules.
    # Mandated on POSIX by D6.1(iii); also applied on Windows as an
    # extra safety net, where since lane NET (the owner's decision of
    # 2026-12-01) a drive letter mapped to a shared network location,
    # resolving to its '\\server\share' form, is the one form let through:
    # a mapped network drive, said before any work, never refused.
    resolved_reason = _rejection_reason(str(resolved))
    if resolved_reason is not None and not _mapped_share(str(resolved)):
        raise PathValidationError(
            f"The {purpose} path {raw!r} was not accepted: when fully "
            f"spelled out it leads to {str(resolved)!r}, and "
            f"{resolved_reason} {_ADVICE}"
        )
    if resolved_reason is not None:
        # ...a mapped network drive is returned as the drive letter the person typed, made whole, never as the
        # share it resolves to: every reader validates the path it opens again, and the share form, read as a
        # raw path, is refused as a share typed as such (release 40's outside review, item 5).
        typed = pathlib.Path(raw)
        return typed if typed.is_absolute() else pathlib.Path(os.getcwd()) / typed
    return resolved


def _platform() -> str:
    """The running platform's name, ``sys.platform``, read in one place so a test can stand in another."""
    return sys.platform


def share_head(text: str) -> str:
    r"""The ``\\server\share`` head of a resolved path in the share form, '' for any other form.

    The share form is two separators, then a server name and a share name
    (either slash style); a device or namespace form (``\\.\``, ``\\?\``)
    is not one. Purely lexical; no I/O; raises nothing.
    """
    if not isinstance(text, str) or len(text) < 3 or not (_is_sep(text[0]) and _is_sep(text[1])):
        return ""
    if _is_sep(text[2]) or (text[2] in ".?" and (len(text) == 3 or _is_sep(text[3]))):
        return ""
    parts: "list[str]" = []
    piece = ""
    for character in text[2:]:
        if _is_sep(character):
            parts += [piece]
            piece = ""
            if len(parts) == 2:
                break
        else:
            piece += character
    if len(parts) < 2:
        parts += [piece]
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return ""
    return "\\\\" + parts[0] + "\\" + parts[1]


def _mapped_share(resolved: str) -> bool:
    r"""Whether a resolved path is a mapped network drive's share: on Windows alone, the ``\\server\share`` form (lane NET).

    Reached only for a path whose RAW form passed the lexical rules (no
    share form typed, no URL, no device form) and whose Windows walk found
    no link on the way, so the share form can only be Windows' own
    resolution of a drive letter mapped to a share. Off Windows it is never
    accepted (POSIX re-validation, plan D6.1 (iii)). No I/O; raises nothing.
    """
    return _platform() == "win32" and bool(share_head(resolved))


def network_share(path: "str | pathlib.Path") -> str:
    r"""The share a path validated by `validate_local_path` lies on, '' where it lies on none (lane NET).

    On Windows, a mapped network drive: the ``\\server\share`` head of
    the resolved path (`_mapped_share`). Elsewhere '' (a network mount on
    macOS or Linux is the operating system's own and reads as a local
    path; the inside record's guard reads the mount table for its own
    caution). The commands give their caution before any work where this
    names a share: the data is on a network drive, best avoided, and what
    to check. On Windows a path given as a drive letter is resolved as
    the gate resolves it (its link walk first), the one reading of the
    file system here; raises nothing.
    """
    text = f"{path}"
    if _platform() != "win32":
        return ""
    if _mapped_share(text):
        return share_head(text)
    # ...a drive letter, as `validate_local_path` returns a mapped drive: resolved as the gate resolves it.
    try:
        resolved = f"{_resolve_local(text, purpose='network drive')}"
    except (PathValidationError, OSError, ValueError):
        return ""
    return share_head(resolved) if _mapped_share(resolved) else ""
