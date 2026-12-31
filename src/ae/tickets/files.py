"""Tickets as Markdown files on the laptop, one each, that people can read and edit."""

from __future__ import annotations

import contextlib
import os
import re
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterator, TypeVar

from ae import tickets
from ae.errors import AeError
from ae.settings import ProjectSettings, tickets_dir

if sys.platform == "win32":
    import msvcrt
else:
    import fcntl

T = TypeVar("T")

PATIENCE = 10  # seconds to wait for another program to finish with a file
FENCE = "---"
NUMBER = r"[1-9][0-9]{0,8}"
COMMENT = re.compile(r"^## Comment (\d{4}-\d\d-\d\dT[\d:.]+Z)[ \t]*$", re.MULTILINE)


class Files(tickets.Store):
    def __init__(self, project: str, settings: ProjectSettings) -> None:
        self.folder = tickets_dir(project)

    def check(self) -> None:
        self.open_tickets()

    def open_tickets(self) -> list[tickets.Ticket]:
        found = [self.show(str(number)) for number in self._numbers()]
        return [ticket for ticket in found if ticket.status not in tickets.CLOSED]

    def every_ticket(self) -> list[tickets.Kept]:
        return [self._kept(str(number)) for number in self._numbers()]

    def _kept(self, ticket: str) -> tickets.Kept:
        """A file says no dates. When it was last written is when it was closed, near enough."""
        found = self.show(ticket)
        if found.status not in tickets.CLOSED:
            return tickets.Kept(found)
        with _reported(self.folder):
            at = self._path(ticket).stat().st_mtime
        return tickets.Kept(found, closed=datetime.fromtimestamp(at, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))

    def epics(self) -> list[tickets.Epic]:
        every = [self.show(str(number)) for number in self._numbers()]
        found = [tickets.Epic(**vars(one), tickets=[each for each in every if each.parent == one.id])
                 for one in every if one.type == "epic"]
        return sorted(found, key=lambda one: one.status in tickets.CLOSED)

    def show(self, ticket: str) -> tickets.Ticket:
        path = self._path(ticket)
        return _parse(ticket, _read(path), path)

    def new(self, draft: tickets.Draft) -> tickets.Ticket:
        draft.check()
        for other in (draft.parent, *draft.blocked_by):
            if other:
                self._path(other)
        with _reported(self.folder):
            self.folder.mkdir(parents=True, exist_ok=True)
        with locked(self.folder / ".lock"):
            ticket = str(max([self._last(), *self._numbers()]) + 1)
            _write(self.folder / ".last", f"{ticket}\n")
            _write(self.folder / f"{ticket}.md", _format(draft))
        return self.show(ticket)

    def comment(self, ticket: str, text: str) -> None:
        self._change(ticket, lambda content, _: _add_comment(content, text))

    def set_status(self, ticket: str, status: str) -> None:
        tickets.check_status(status)
        tickets.check_not_dropped(status)
        self._change(ticket, lambda content, path: _set(content, "status", status, path))

    def drop(self, ticket: str, reason: str, replaced_by: tuple[str, ...] = ()) -> None:
        why = tickets.why_dropped(ticket, reason, replaced_by)
        for other in replaced_by:
            self._path(other)
        self._change(
            ticket,
            lambda content, path: _add_comment(_set(content, "status", "dropped", path), why),
        )

    def edit(self, ticket: str, changes: tickets.Changes) -> None:
        changes.check()

        def edit(content: str, path: Path) -> str:
            now = _parse(ticket, content, path)
            still = changes.still_blocked_by(now)
            for name in ("title", "type", "priority", "touches"):
                value = getattr(changes, name)
                if value is not None:
                    content = _set(content, name, value.strip(), path)
            if (level := changes.new_level(now)) is not None:
                content = _set(content, "level", level[0], path)
                content = _set(content, "why risky", level[1], path)
            if changes.no_parent and now.parent:
                content = _set(content, "parent", "", path)
            if still != now.blocked_by:
                content = _set(content, "blocked by", ", ".join(still), path)
            if changes.text is not None:
                content = _set_text(content, changes.text, path)
            return content

        self._change(ticket, edit)

    def link(self, ticket: str, parent: str = "", blocked_by: tuple[str, ...] = ()) -> None:
        tickets.check_link(ticket, parent, blocked_by)
        for other in (parent, *blocked_by):
            if other:
                self._path(other)

        def edit(content: str, path: Path) -> str:
            if parent:
                content = _set(content, "parent", parent, path)
            if blocked_by:
                already = _parse(ticket, content, path).blocked_by
                everything = ", ".join(dict.fromkeys((*already, *blocked_by)))
                content = _set(content, "blocked by", everything, path)
            return content

        self._change(ticket, edit)

    def _last(self) -> int:
        """The last number given out, so that one moved away is never used again."""
        path = self.folder / ".last"
        if not path.exists():
            return 0
        try:
            return int(_read(path))
        except ValueError as error:
            raise AeError(
                f"{path} should hold the last ticket's number.",
                "Delete it, and ae will go on from the highest ticket there.",
            ) from error

    def _numbers(self) -> list[int]:
        with _reported(self.folder):
            if not self.folder.exists():
                return []
            names = [file.name for file in self.folder.iterdir()]
        return sorted(int(n[:-3]) for n in names if re.fullmatch(NUMBER + r"\.md", n))

    def _path(self, ticket: str) -> Path:
        path = self.folder / f"{ticket}.md"
        if not re.fullmatch(NUMBER, ticket) or not path.exists():
            raise AeError(f"There's no ticket {ticket}.", "See them with `ae ticket list`.")
        return path

    def _change(self, ticket: str, edit: Callable[[str, Path], str]) -> None:
        path = self._path(ticket)
        with locked(self.folder / ".lock"):
            content = _read(path)
            _split(content, path)  # never add to a file that can't be read back
            _write(path, edit(content, path))


@contextlib.contextmanager
def locked(path: Path) -> Iterator[None]:
    """Hold a lock that other programs and threads wait for.

    The system lets go of it if this program dies.
    """

    def take() -> None:
        if sys.platform == "win32":
            msvcrt.locking(file.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)

    with contextlib.ExitStack() as stack:
        with _reported(path):
            file = stack.enter_context(path.open("ab"))
            _patiently(take)
            if sys.platform == "win32":
                stack.callback(msvcrt.locking, file.fileno(), msvcrt.LK_UNLCK, 1)
        yield


def _patiently(action: Callable[[], T]) -> T:
    """Windows refuses to touch a file while another program has it open."""
    give_up = time.monotonic() + PATIENCE
    while True:
        try:
            return action()
        except (BlockingIOError, PermissionError):
            if time.monotonic() > give_up:
                raise
            time.sleep(0.02)


@contextlib.contextmanager
def _reported(path: Path) -> Iterator[None]:
    try:
        yield
    except (OSError, ValueError) as error:  # ValueError: text that isn't UTF-8
        raise AeError(f"Can't use {path}: {error}") from error


def _read(path: Path) -> str:
    with _reported(path):
        # utf-8-sig, because some Windows editors start a file with a hidden mark.
        return _patiently(lambda: path.read_text(encoding="utf-8-sig"))


def _write(path: Path, content: str) -> None:
    """Write beside the file, then swap it in, so a failure never leaves half a file."""
    with _reported(path):
        data = content.encode("utf-8")
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
        try:
            with os.fdopen(handle, "wb") as file:
                file.write(data)
            _patiently(lambda: os.replace(temporary, path))
        except BaseException:
            Path(temporary).unlink()
            raise


def _format(draft: tickets.Draft) -> str:
    head = {
        "title": draft.title.strip(),
        "type": draft.type,
        "priority": draft.priority,
        "status": draft.status,
        "touches": draft.touches.strip(),
        "parent": draft.parent,
        "blocked by": ", ".join(dict.fromkeys(draft.blocked_by)),
    }
    if draft.level == tickets.RISKY:
        head |= {"level": draft.level, "why risky": draft.why.strip()}
    lines = [f"{name}: {value}".rstrip() for name, value in head.items()]
    text = _escape(draft.text)
    return "\n".join([FENCE, *lines, FENCE, *(["", text] if text else [])]) + "\n"


def _split(content: str, path: Path) -> tuple[list[str], str]:
    """The lines between the fences, and everything after them."""
    lines = content.split("\n")
    fences = [number for number, line in enumerate(lines) if line.rstrip() == FENCE][:2]
    if len(fences) < 2 or fences[0] != 0:
        raise AeError(
            f"{path} should start with the ticket's details between two {FENCE} lines.",
            "Fix the file, or move it away.",
        )
    return lines[1 : fences[1]], "\n".join(lines[fences[1] + 1 :])


def _name(line: str) -> str:
    return line.partition(":")[0].strip().lower()


def _set(content: str, name: str, value: str, path: Path) -> str:
    """Change one detail and leave the rest of the file as it is."""
    head, rest = _split(content, path)
    line = f"{name}: {value}".rstrip()
    if name in map(_name, head):
        head = [line if _name(old) == name else old for old in head]
    else:
        head.append(line)
    return "\n".join([FENCE, *head, FENCE, rest])


def _add_comment(content: str, text: str) -> str:
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"{content.rstrip()}\n\n## Comment {at}\n\n{_escape(text)}\n"


def _set_text(content: str, text: str, path: Path) -> str:
    """Change the text and leave the details and the comments as they are."""
    head, rest = _split(content, path)
    comment = COMMENT.search(rest)
    parts = [f"{_escape(text)}\n"] if text.strip("\r\n") else []
    if comment:
        parts.append(rest[comment.start() :])
    return "\n".join([FENCE, *head, FENCE, *(["", "\n".join(parts)] if parts else [""])])


def _parse(ticket: str, content: str, path: Path) -> tickets.Ticket:
    head, rest = _split(content, path)
    details = {_name(line): line.partition(":")[2].strip() for line in head}
    text, *parts = COMMENT.split(rest)
    # Unsure means everyday: only the word itself makes a ticket risky.
    level = tickets.RISKY if details.get("level", "").lower() == tickets.RISKY else tickets.EVERYDAY
    return tickets.Ticket(
        id=ticket,
        title=details.get("title", ""),
        text=_unescape(text),
        type=details.get("type", "").lower(),
        priority=details.get("priority", "").lower(),
        status=details.get("status", "").lower(),
        touches=details.get("touches", ""),
        parent=details.get("parent", "").lstrip("#"),
        blocked_by=tuple(re.findall(r"[^\s,#]+", details.get("blocked by", ""))),
        level=level,
        why=details.get("why risky", "") if level == tickets.RISKY else "",
        comments=[
            tickets.Comment(_unescape(words), at) for at, words in zip(parts[::2], parts[1::2])
        ],
    )


def _escape(text: str) -> str:
    """Keep a line of someone's text from being read as the start of a comment."""
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    return re.sub(r"^(?=\\*## Comment )", r"\\", text, flags=re.MULTILINE)


def _unescape(text: str) -> str:
    return re.sub(r"^\\(?=\\*## Comment )", "", text.strip("\n"), flags=re.MULTILINE)


MODULE = Files
