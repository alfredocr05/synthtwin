"""A description's bytes with the version that wrote it read as 0.1.0, the version its recorded digest names.

Every description holds the installed version (`created_with`), so each release moved every recorded digest of a
description by that one value (five files at version 0.1.0). The digests stay as version 0.1.0 recorded them, and a
later version's file is read as that one's. Nothing else is touched, and a file that does not name the installed
version exactly once is refused, so no other difference can hide here.
"""

from synthtwin import profile

RECORDED_BY = "0.1.0"


def as_recorded(data: bytes) -> bytes:
    """``data``, a description's bytes, with the installed version read as the recording one."""
    named = f'"created_with": "{profile._version()}"'.encode("utf-8")
    assert data.count(named) == 1, f"{data.count(named)} times {named!r} in a description, where it stands once"
    return data.replace(named, f'"created_with": "{RECORDED_BY}"'.encode("utf-8"))
