"""The control panel's frame: one page at a time, the keys, and work done beside it.

What each page shows is in `ae.pages`. A page is made afresh from what's known whenever it's
drawn, so nothing on it can be out of date. Nothing here waits: what takes time is done in
another thread.
"""

from __future__ import annotations

import threading
import time
from contextlib import suppress
from dataclasses import dataclass, field
from itertools import count
from typing import Any, Callable, Sequence, Union

from ae import overview
from ae.errors import AeError
from ae.overview import Overview
from ae.owner import POINTER
from ae.plain import cut, plain, safe, width, wrap

COLUMNS, LINES = 80, 20  # the smallest it works in
LOOK_EVERY = 1  # seconds, for whether an agent has reported anything
ASK_EVERY = 10  # seconds, for what no agent reports, such as a window that was closed
STEADY = 0.4  # seconds before enter counts on something the owner may not have read yet
LONGEST_TYPED = 4000  # characters. Windows has a limit on what a program can be started with.
MOST_SAID = 6  # lines, for what went wrong

NEVER = float("-inf")  # as time.monotonic() may have begun just now

BUSY = "Wait until this is done."


@dataclass(frozen=True)
class Text:
    text: str = ""
    bold: bool = False


@dataclass(frozen=True)
class Row:
    """A choice."""

    id: str  # the pointer stays on this, whatever moves around it
    text: str
    go: Callable[[], None]
    hint: str | tuple[str, ...] = ""  # what's said about it at the bottom, a line each


Line = Union[Text, Row]


@dataclass(frozen=True)
class Page:
    title: str
    lines: Sequence[Line]
    right: str = ""
    # For a page that takes a sentence: what to do with it, and what enter does, in words.
    ask: Callable[[str], None] | None = None
    enter: str = "choose"
    narrows: bool = False  # typing narrows its list
    exact: bool = False  # `ask` gets the spaces inside what was typed too, as in a path
    leave: Callable[[], None] | None = None  # what esc does, if it's more than going back
    # Letters that do something with the row the pointer is on: what, in a word, and how. One
    # without a word isn't shown among the keys.
    keys: dict[str, tuple[str, Callable[[], None]]] = field(default_factory=dict)
    foot: int = 1  # how many lines there are at the bottom at least, so that the list stays put

    @property
    def rows(self) -> list[Row]:
        return [line for line in self.lines if isinstance(line, Row)]


@dataclass
class Frame:
    """A page that's open, and where the owner is on it."""

    make: Callable[["Frame", int, int], Page]  # given how wide and high it may be
    here: str = ""  # the id of the row the pointer is on
    at: int = 0  # and which row that was
    typed: str = ""
    kept: dict[str, Any] = field(default_factory=dict)  # what the page remembers
    number: int = field(default_factory=count().__next__)  # another for each time one is opened


Make = Callable[[Frame, int, int], Page]
Shown = tuple  # a line, and how much of its start is bold


@dataclass(frozen=True)
class Drawn:
    top: list[Shown]
    foot: list[Shown]
    asks: bool  # there's a line to type on between the two


class Panel:
    """What's on it and what each key does. `run` puts it in a terminal."""

    def __init__(
        self,
        first: Callable[["Panel"], Make],
        small: Callable[["Panel"], Make],
        seen: Overview = Overview(),
        before: Callable[["Panel"], Make] | None = None,  # a page that comes before the first
    ) -> None:
        self.seen = seen
        self._first = first(self)
        self._small = Frame(small(self))
        self.stack = [Frame(before(self) if before else self._first)]
        self.size = (COLUMNS, LINES)
        self.message = ""
        self.busy = ""  # what's being done
        self.said = ""  # and how far that is
        self.closing = False  # once that's done
        self._moved_at = NEVER
        self._pressed_at = NEVER
        self._found: dict[str, tuple[object, Any]] = {}  # name -> for which version, and what
        self.kept: dict[str, Any] = {}  # what a page remembers after it's left
        # Replaced by `run`.
        self.apart: Callable[..., None] = lambda work, looks=False: work()
        self.post: Callable[[Callable[[], None]], None] = lambda change: change()
        self.leave: Callable[[], None] = lambda: None
        # Given an error and how to try again. Whether it asks the owner something about it,
        # and does the third if they say no.
        self.offer: Callable[..., bool] = lambda error, again, otherwise: False
        self.look: Callable[[], None] = lambda: None

    # Pages

    @property
    def is_small(self) -> bool:
        return self.size[0] < COLUMNS or self.size[1] < LINES

    @property
    def frame(self) -> Frame:
        return self._small if self.is_small else self.stack[-1]

    def push(self, make: Make, typed: str = "", here: str = "") -> None:
        self.message = ""
        self.stack.append(Frame(make, here=here, typed=typed))
        self._moved_at = time.monotonic()

    def pop(self) -> None:
        self.message = ""
        if len(self.stack) > 1:
            self.stack.pop()
            self._moved_at = time.monotonic()

    def home(self, message: str = "") -> None:
        self.stack = [Frame(self._first)]
        self.message = message
        self._moved_at = time.monotonic()

    def page(self) -> Page:
        """The one that's open, with the pointer on one of its rows."""
        frame, (columns, lines) = self.frame, self.size
        page = frame.make(frame, columns - 1, lines - 4)
        ids = [row.id for row in page.rows]
        if frame.here in ids:
            frame.at = ids.index(frame.here)
        elif ids:
            # The choices have only just come, or the one it was on has gone.
            self._moved_at = time.monotonic()
            frame.at = min(frame.at, len(ids) - 1)
            frame.here = ids[frame.at]
        return page

    # Keys

    def move(self, step: int) -> None:
        page = self.page()
        self.message = ""
        self._moved_at = self._pressed_at = NEVER
        if page.rows:
            self.frame.at = (self.frame.at + step) % len(page.rows)
            self.frame.here = page.rows[self.frame.at].id

    def enter(self) -> None:
        if self.busy:
            return
        page = self.page()
        typed = " ".join(self.frame.typed.split())
        if not typed and time.monotonic() - self._moved_at < STEADY:
            return
        if page.ask:
            self.message = ""
            if len(typed) > LONGEST_TYPED:
                self.message = f"That's too long: use at most {LONGEST_TYPED} characters."
            else:
                exact = self.frame.typed.strip()
                self._try(lambda: page.ask(exact if page.exact else typed))
        elif page.rows:
            self.message = ""
            self._try(page.rows[self.frame.at].go)

    def _try(self, act: Callable[[], None]) -> None:
        try:
            act()
        except (AeError, OSError) as error:
            self.explain(error)

    def escape(self) -> None:
        if self.busy or self.is_small:  # what it would leave can't be seen
            return
        page = self.page()
        if page.narrows and self.frame.typed:
            self.frame.typed = ""
        else:
            (page.leave or self.pop)()

    def type(self, text: str) -> None:
        """On a page with a list that typing narrows."""
        if self.page().narrows and not self.busy:
            self.frame.typed += plain(text).lower()
            self._start_over()

    def press(self, letter: str) -> None:
        """One that does something on this page, or else what's typed."""
        page = self.page()
        if letter not in page.keys:
            self.type(letter)
            return
        # Held down, a key comes again and again, and would go on to the next row.
        last, self._pressed_at = self._pressed_at, time.monotonic()
        if self.busy or self._pressed_at - max(last, self._moved_at) < STEADY:
            return
        self.message = ""
        self._try(page.keys[letter][1])

    def settle(self) -> None:
        """Something else may be under the pointer now, that the owner has yet to read."""
        self._moved_at = time.monotonic()

    def erase(self) -> None:
        if self.page().narrows and not self.busy:
            self.frame.typed = self.frame.typed[:-1]
            self._start_over()

    def _start_over(self) -> None:
        self.message = self.frame.here = ""
        self.frame.at = 0

    def close(self) -> None:
        """Close the panel, but never in the middle of something."""
        self.closing = True
        if not self.busy:
            self.leave()

    # Work that takes time

    def do(
        self,
        words: str,
        work: Callable[[Callable[[str], None]], str],
        done: Callable[[str], None] | None = None,
        failed: Callable[[Exception], None] | None = None,
    ) -> None:
        """Do something in another thread, and say what it says, on the first page.

        It's given a way to say how far it is. If it fails the page stays as it is, with what
        was typed there.
        """
        if self.busy:
            return
        self.busy, self.said, self.message = words, "", ""

        def tell(line: str) -> None:
            self.said = line

        def run() -> None:
            try:
                message = work(tell)
                result = lambda: (done or self.home)(message)
            except Exception as error:  # anything else would close the panel
                # `error` is gone once this block ends.
                result = lambda error=error: self._failed(
                    error, lambda: self.do(words, work, done, failed), failed or self.explain)
            with suppress(Exception):  # it'll be looked at again in a moment
                self.look()
            self.post(lambda: self._end(result))

        self.apart(run)

    def _failed(
        self, error: Exception, again: Callable[[], None], otherwise: Callable[[Exception], None]
    ) -> None:
        if not self.offer(error, again, lambda: otherwise(error)):
            otherwise(error)

    def _end(self, result: Callable[[], None]) -> None:
        self.busy = self.said = ""
        result()
        if self.closing and not self.busy:  # it may have gone on to the next thing
            self.leave()

    def explain(self, error: Exception) -> None:
        self.message = in_words(error)

    def find(self, name: str, version: object, work: Callable[[], Any]) -> Any:
        """What `work` gives, found in another thread. None until then, and if it fails.

        Found again for another `version`: until that's done, this is what it was.
        """
        wanted, found = self._found.get(name, (None, None))
        if wanted != version:
            self._found[name] = (version, found)

            def run() -> None:
                result = None
                with suppress(Exception):  # what it says would be printed over the panel
                    result = work()
                self.post(lambda: self._keep(name, version, result))

            self.apart(run, looks=True)
            found = self._found[name][1]
        return found

    def _keep(self, name: str, version: object, result: Any) -> None:
        if self._found.get(name, (None, None))[0] == version:
            self._found[name] = (version, result)

    # Looks

    def draw(self) -> Drawn:
        page, (columns, lines) = self.page(), self.size
        room = columns - 1  # Windows leaves the last column empty
        foot = [*self._foot(page, room), (cut(f" {self._keys(page)}", room), 0)]
        right = plain(page.right)
        title = cut(plain(page.title), room - width(right) - 4)
        gap = room - 2 - width(title) - width(right)
        head = [(f" {title}{' ' * gap}{right}", 1 + len(title)), ("", 0)]
        typing = len(self._typed_lines(room)) if page.ask else 0
        high = lines - len(head) - len(foot) - typing
        body = self._body(page, room, high)
        if len(body) < high:
            foot.insert(0, ("", 0))
        return Drawn(head + body, foot, page.ask is not None)

    def _typed_lines(self, room: int) -> list[str]:
        return wrap(self.frame.typed, room - 5)[-6:]

    def _body(self, page: Page, room: int, high: int) -> list[Shown]:
        out, here = [], 0
        for line in page.lines:
            text = safe(line.text)
            if isinstance(line, Text):
                text = cut(f" {text}", room)
                out.append((text, len(text) if line.bold else 0))
                continue
            chosen = line.id == self.frame.here
            if chosen:
                here = len(out)
            text = cut(f" {POINTER if chosen else ' '} {text}", room)
            out.append((text, len(text) if chosen else 0))
        if page.ask:
            here = len(out) - 1
        high = max(1, high)
        if len(out) <= high:
            return out
        start = 0 if here < high - 1 else min(here - high + 2, len(out) - high)
        view = out[start : start + high]
        if start + high < len(out) and high > 1:
            view[-1] = ("   (more below)", 0)
        if start and high > 1:
            view[0] = ("   (more above)", 0)
        return view

    def _foot(self, page: Page, room: int) -> list[Shown]:
        if self.busy:
            after = BUSY if not self.closing else "ae closes once this is done."
            said = f"{self.busy} {plain(self.said) or after}"
        else:
            said = plain(self.message)
        if not said:
            hint = "" if page.ask or not page.rows else page.rows[self.frame.at].hint
            hints = (hint,) if isinstance(hint, str) else hint
            foot = [(cut(f" {plain(one)}", room), 0) for one in hints]
        else:
            lines = wrap(said, room - 2)
            if len(lines) > MOST_SAID:
                lines = [*lines[: MOST_SAID - 1], "..."]
            foot = [(f" {line}", len(line) + 1) for line in lines]
        return [*foot, *[("", 0)] * (page.foot - len(foot))]

    def _keys(self, page: Page) -> str:
        if self.is_small:
            return f"enter {page.enter}" if page.rows else ""
        keys = [] if page.ask else ["↑↓ move"]
        keys.append(f"enter {page.enter}")
        keys += [f"{letter} {what}" for letter, (what, _) in page.keys.items() if what]
        return "   ".join([*keys, *(["esc back"] if len(self.stack) > 1 else [])])


def in_words(error: Exception) -> str:
    if isinstance(error, AeError):
        return f"{error} {error.next_step}".strip()
    return f"Something went wrong: {error or type(error).__name__}"


def say(text: str, wide: int, bold: bool = False) -> list[Text]:
    return [Text(line, bold) for line in wrap(plain(text), wide - 2)]


def back(panel: Panel) -> Row:
    return Row("back", "Back", panel.pop)


class Looker(threading.Thread):
    """Keeps what the panel shows up to date, for as long as it's open."""

    def __init__(self, panel: Panel, news: Callable[[], None]) -> None:
        super().__init__(daemon=True, name="looker")
        self.panel = panel
        self.news = news
        self.stopped = threading.Event()
        self._looking = threading.Lock()  # so that an older look never replaces a newer one

    def look(self, ask_terminals: bool = True) -> None:
        with self._looking:
            self.panel.seen = overview.look(ask_terminals)

    def run(self) -> None:
        mark, asked = overview.mark(), NEVER  # the first look, before this, asked nobody
        while not self.stopped.wait(LOOK_EVERY):
            with suppress(Exception):  # such as a folder that's being moved. It tries again.
                now, due = overview.mark(), time.monotonic() - asked >= ASK_EVERY
                if due or now != mark:
                    self.look(ask_terminals=due)
                    mark = now
                    asked = time.monotonic() if due else asked
            self.news()  # even if nothing changed: the time has


def run(panel: Panel) -> None:
    """Show it until the owner closes it."""
    from ae.window import Window

    window = Window(panel)
    looker = Looker(panel, window.look_again)
    panel.look = looker.look
    looker.start()
    try:
        window.show()
    finally:
        looker.stopped.set()
