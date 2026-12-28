"""Files that several programs read and change at once."""

from __future__ import annotations

import os
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from typing import BinaryIO, Callable, Iterator, TypeVar

T = TypeVar("T")

if sys.platform == "win32":
    import msvcrt

    def _take(file: BinaryIO) -> None:
        file.seek(0)
        msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)

    def _let_go(file: BinaryIO) -> None:
        file.seek(0)
        msvcrt.locking(file.fileno(), msvcrt.LK_UNLCK, 1)

else:
    import fcntl

    def _take(file: BinaryIO) -> None:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _let_go(file: BinaryIO) -> None:
        fcntl.flock(file, fcntl.LOCK_UN)


@contextmanager
def lock(path: Path, patience: float) -> Iterator[bool]:
    """One program at a time. Gives False if someone else kept it for `patience` seconds.

    The system lets go of a lock when its holder ends, however it ends.
    """
    with path.open("ab") as file:
        held = take(file, patience)
        try:
            yield held
        finally:
            if held:
                _let_go(file)


def take(file: BinaryIO, patience: float) -> bool:
    """`lock`, for a file that's open already. It's let go of once that's closed, also in every program it was given to."""
    end = time.monotonic() + patience
    while True:
        try:
            _take(file)
            return True
        except OSError:
            if time.monotonic() >= end:
                return False
            time.sleep(0.01)


def read(path: Path) -> str:
    return insist(lambda: path.read_text(encoding="utf-8"))


def write(path: Path, text: str) -> None:
    """Write beside the file, then swap it in, so nobody ever reads half of it."""
    handle, temporary = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as file:
            file.write(text)
        insist(lambda: os.replace(temporary, path))
    except OSError:
        Path(temporary).unlink()
        raise


@contextmanager
def noted(path: Path, text: str) -> Iterator[None]:
    """A file that's there for as long as this goes on.

    It stays open too, so Windows lets nobody remove it before then.
    """
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        with path.open("w", encoding="utf-8") as file:
            file.write(text)
            file.flush()
            yield
    finally:
        remove(path)


def remove(path: Path) -> None:
    if path.exists():
        insist(path.unlink)


def insist(action: Callable[[], T]) -> T:
    """Windows refuses while another program has the file open, which is never for long."""
    for _ in range(50):
        try:
            return action()
        except PermissionError:
            if sys.platform != "win32":
                raise
            time.sleep(0.02)
    return action()
