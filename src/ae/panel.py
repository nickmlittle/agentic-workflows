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

COLUMNS, LINES = 80, 20  # in anything smaller, such as a phone, each choice has a number
LEAST_COLUMNS, LEAST_LINES = 36, 14  # the smallest it works in
LOOK_EVERY = 1  # seconds, for whether an agent has reported anything
ASK_EVERY = 10  # seconds, for what no agent reports, such as a window that was closed
STEADY = 0.4  # seconds before enter counts on something the owner may not have read yet
LONGEST_TYPED = 4000  # characters. Windows has a limit on what a program can be started with.
MOST_SAID = 6  # lines, for what went wrong

NEVER = float("-inf")  # as time.monotonic() may have begun just now

BUSY = "Wait until this is done."
DIGITS = "0123456789"
BACK = "back"  # the id of the row that 0 is for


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
    sub: str = ""  # the line below it in a small window, which has no hints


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


def fits_a_phone(make: Make) -> Make:
    """For a page that also works in a small window: at most nine choices, and one to go back."""
    make.fits_a_phone = True
    return make


@dataclass
class _Laid:
    """A line of a page, before it's known whether there's room for all of them."""

    text: str
    bold: int = 0
    row: Row | None = None
    number: int | None = None  # what chooses the row. On its first line only
    is_sub: bool = False


@dataclass(frozen=True)
class Drawn:
    top: list[Shown]
    foot: list[Shown]
    asks: bool  # there's a line to type on between the two
    numbers: tuple = ()  # what each number in sight means, and on which page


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
        self.news: list[str] = []  # to say once there's nothing else to say
        # What mustn't be cut off, though the owner can go on meanwhile. Taken and given back by
        # other threads.
        self._held: list[str] = []
        self._left = False
        self._holding = threading.Lock()
        self._moved_at = NEVER
        self._pressed_at = NEVER
        self._numbers: tuple = ()  # as they were last drawn
        self._changed_at = NEVER  # and when they last came to mean something else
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
    def is_compact(self) -> bool:
        """As on a phone. Its choices have numbers."""
        return self.size[0] < COLUMNS or self.size[1] < LINES

    @property
    def is_too_small(self) -> bool:
        """For any page."""
        return self.size[0] < LEAST_COLUMNS or self.size[1] < LEAST_LINES

    @property
    def is_small(self) -> bool:
        """For the page that's open."""
        fits = getattr(self.stack[-1].make, "fits_a_phone", False)
        return self.is_too_small or self.is_compact and not fits

    @property
    def frame(self) -> Frame:
        return self._small if self.is_small else self.stack[-1]

    def hidden_page(self) -> Page:
        """The one that's open but doesn't fit, as it would be if it did."""
        return self.stack[-1].make(self.stack[-1], COLUMNS - 1, LINES - 4)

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

    def back_to(self, is_it: Callable[[Frame], bool], message: str = "") -> None:
        """Back to a page that's open below this one, or else to the first."""
        while len(self.stack) > 1 and not is_it(self.stack[-1]):
            self.stack.pop()
        self.message = message
        self._moved_at = time.monotonic()

    def page(self) -> Page:
        """The one that's open, with the pointer on one of its rows."""
        if self.news and not self.message and not self.busy:
            self.message = self.news.pop(0)
        frame, (columns, lines) = self.frame, self.size
        said = len(self._said(columns - 1)) if self.is_compact else 0
        page = frame.make(frame, columns - 1, lines - 4 - max(0, said - 1))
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
        if self.is_compact and page.ask and typed == "0":  # a phone may have no esc
            self.frame.typed = ""
            (page.leave or self.pop)()
            return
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

    def choose(self, number: int) -> None:
        """The row that has this number, if the owner has had time to see that it does."""
        page, drawn = self.page(), self.draw()  # which notices if they mean something else now
        if self.busy or time.monotonic() - max(self._changed_at, self._moved_at) < STEADY:
            return
        meant = dict(drawn.numbers[1:]).get(number)
        row = next((row for row in page.rows if row.id == meant), None)
        if row:
            self.frame.here = row.id
            self.message = ""
            self._try(row.go)

    def escape(self) -> None:
        if self.busy or self.is_too_small:  # what it would leave can't be seen
            return
        if self.is_small:
            self.leave_hidden()
            return
        page = self.page()
        if page.narrows and self.frame.typed:
            self.frame.typed = ""
        else:
            (page.leave or self.pop)()

    def leave_hidden(self) -> None:
        """The page that doesn't fit in this window."""
        (self.hidden_page().leave or self.pop)()

    def type(self, text: str) -> None:
        """On a page with a list that typing narrows."""
        if self.page().narrows and not self.busy and not self.is_compact:
            self.frame.typed += plain(text).lower()
            self._start_over()

    def press(self, letter: str) -> None:
        """One that does something on this page, or else what's typed."""
        page = self.page()
        is_number = self.is_compact and letter in DIGITS
        if not is_number and (self.is_compact or letter not in page.keys):
            self.type(letter)
            return
        # Held down, a key comes again and again, and would go on to the next row.
        last, self._pressed_at = self._pressed_at, time.monotonic()
        if self.busy or self._pressed_at - max(last, self._moved_at) < STEADY:
            return
        if is_number:
            self.choose(int(letter))
            return
        self.message = ""
        self._try(page.keys[letter][1])

    def settle(self) -> None:
        """Something else may be under the pointer now, that the owner has yet to read."""
        self._moved_at = time.monotonic()

    def erase(self) -> None:
        if self.page().narrows and not self.busy and not self.is_compact:
            self.frame.typed = self.frame.typed[:-1]
            self._start_over()

    def _start_over(self) -> None:
        self.message = self.frame.here = ""
        self.frame.at = 0

    def close(self) -> None:
        """Close the panel, but never in the middle of something."""
        self.closing = True
        self._leave_if_done()

    def _leave_if_done(self) -> None:
        with self._holding:
            if self.busy or self._held:
                return
            self._left = True  # from now on nothing may begin that can't be cut off
        self.leave()

    def hold(self, words: str) -> bool:
        """Keep the panel from closing until `let_go`. False if it's closing already.

        For another thread, before it does something that mustn't be cut off.
        """
        with self._holding:
            if self._left:
                return False
            self._held.append(words)
            return True

    def let_go(self, words: str) -> None:
        with self._holding:
            self._held.remove(words)

        def go_on() -> None:
            if self.closing:
                self._leave_if_done()

        self.post(go_on)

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
        if self.closing:  # unless it has gone on to the next thing
            self._leave_if_done()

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
        laid = self._lay(page, room)
        foot = [*self._foot(page, room, laid), (cut(f" {self._keys(page, room)}", room), 0)]
        right = plain(page.right)
        if self.is_compact and width(plain(page.title)) + width(right) + 4 > room:
            right = ""
        title = cut(plain(page.title), room - width(right) - 4)
        gap = room - 2 - width(title) - width(right)
        head = [(f" {title}{' ' * gap}{right}", 1 + len(title)), ("", 0)]
        typing = len(self._typed_lines(room)) if page.ask else 0
        high = lines - len(head) - len(foot) - typing
        body = self._that_fit(page, laid, high)
        if len(body) < high:
            foot.insert(0, ("", 0))
        numbers = (self.frame.number, *(
            (line.number, line.row.id) for line in body if line.number is not None and line.row))
        if numbers != self._numbers:
            self._numbers, self._changed_at = numbers, time.monotonic()
        return Drawn([*head, *((line.text, line.bold) for line in body)], foot,
                     page.ask is not None, numbers)

    def _typed_lines(self, room: int) -> list[str]:
        return wrap(self.frame.typed, room - 5)[-6:]

    def _lay(self, page: Page, room: int) -> list[_Laid]:
        """Every line of it, with a number for each choice in a small window."""
        out, number = [], 0
        for line in page.lines:
            text = safe(line.text)
            if isinstance(line, Text):
                text = cut(f" {text}", room)
                out.append(_Laid(text, len(text) if line.bold else 0))
                continue
            chosen, its = line.id == self.frame.here, None
            if self.is_compact:
                if line.id == BACK:
                    its = 0
                elif number < 9:
                    number = its = number + 1
                text = f"{' ' if its is None else its} {text}"
            text = cut(f" {POINTER if chosen else ' '} {text}", room)
            out.append(_Laid(text, len(text) if chosen else 0, line, its))
            if self.is_compact and line.sub:
                out.append(_Laid(cut(f"     {safe(line.sub)}", room), 0, line, is_sub=True))
        return out

    def _that_fit(self, page: Page, out: list[_Laid], high: int) -> list[_Laid]:
        """In a small window the empty lines go first, and then the second lines of choices.

        A choice that's out of sight has no number, so that has to be the last thing to happen.
        """
        high = max(1, high)
        for can_go in (lambda line: not line.text.strip(), lambda line: line.is_sub):
            for at in range(len(out) - 1, -1, -1):
                if self.is_compact and len(out) > high and can_go(out[at]):
                    out = [*out[:at], *out[at + 1 :]]
        if len(out) <= high:
            return out
        here = len(out) - 1 if page.ask else max(
            [at for at, line in enumerate(out) if line.row and line.row.id == self.frame.here],
            default=0)
        start = 0 if here < high - 1 else min(here - high + 2, len(out) - high)
        view = out[start : start + high]
        if start + high < len(out) and high > 1:
            view[-1] = _Laid("   (more below)")
        if start and high > 1:
            view[0] = _Laid("   (more above)")
        return view

    def _said(self, room: int) -> list[str]:
        """What's being done, or else what came of it."""
        if self.busy:
            after = BUSY if not self.closing else "ae closes once this is done."
            said = f"{self.busy} {plain(self.said) or after}"
        elif self.closing and self._held:
            said = f"{self._held[0]} ae closes once this is done."
        else:
            said = plain(self.message)
        lines = wrap(said, room - 2) if said else []
        return self._shortened(lines, MOST_SAID)

    @staticmethod
    def _shortened(lines: list[str], most: int) -> list[str]:
        return lines if len(lines) <= most else [*lines[: most - 1], "..."]

    def _foot(self, page: Page, room: int, laid: list[_Laid]) -> list[Shown]:
        said = self._said(room)
        if said:
            if self.is_compact:  # never so much that it pushes a choice out of sight
                least = sum(bool(line.text.strip()) and not line.is_sub for line in laid)
                said = self._shortened(said, max(2, self.size[1] - 3 - least))
            foot = [(f" {line}", len(line) + 1) for line in said]
        elif self.is_compact:
            foot = []
        else:
            hint = "" if page.ask or not page.rows else page.rows[self.frame.at].hint
            hints = (hint,) if isinstance(hint, str) else hint
            foot = [(cut(f" {plain(one)}", room), 0) for one in hints]
        if self.is_compact:
            return foot
        return [*foot, *[("", 0)] * (page.foot - len(foot))]

    def _keys(self, page: Page, room: int) -> str:
        if self.is_compact:
            return self._few_keys(page, room)
        keys = [] if page.ask else ["↑↓ move"]
        keys.append(f"enter {page.enter}")
        keys += [f"{letter} {what}" for letter, (what, _) in page.keys.items() if what]
        return "   ".join([*keys, *(["esc back"] if len(self.stack) > 1 else [])])

    def _few_keys(self, page: Page, room: int) -> str:
        if page.ask:
            back = "0 and enter: back"
            tries = [f"enter: {what}   {back}" for what in (page.enter, "go on")]
            return next((keys for keys in tries if width(keys) < room), tries[-1])
        if not page.rows:
            return ""
        if self.is_small and not any(row.id == BACK for row in page.rows):
            return f"enter {page.enter}"
        has_back = any(row.id == BACK for row in page.rows)
        if has_back and len(page.rows) == 1:
            return "0 back"
        return f"1-9 choose   {'0 back' if has_back else '↑↓ and enter work too'}"


def in_words(error: Exception) -> str:
    if isinstance(error, AeError):
        return f"{error} {error.next_step}".strip()
    return f"Something went wrong: {error or type(error).__name__}"


def say(text: str, wide: int, bold: bool = False) -> list[Text]:
    return [Text(line, bold) for line in wrap(plain(text), wide - 2)]


def back(panel: Panel, words: str = "Back") -> Row:
    return Row(BACK, words, panel.pop)


def paged(frame: Frame, rows: list[Row], high: int, each: int = 1, before: int = 0) -> list[Row]:
    """As many as there are numbers and lines for, in a small window. The last leads to the rest.

    `each` is how many lines one takes, and `before` how many choices are above them.
    """
    most = 9 - before
    if len(rows) <= min(high // each, most):
        return rows
    size = max(2, min((high - 1) // each, most - 1))
    first = frame.kept.get("first", 0)
    first = first if first < len(rows) else 0
    left = len(rows) - first - size
    words = "The first ones again"
    if left > 0:
        words = f"The next {size}, of {left} more" if left > size else f"The last {left}"

    def turn() -> None:
        frame.kept["first"] = first + size if left > 0 else 0
        frame.here, frame.at = "", 0

    return [*rows[first : first + size], Row(f"next/{first}", words, turn)]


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
