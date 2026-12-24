"""Puts the panel in a terminal, and takes its keys."""

from __future__ import annotations

import sys
import threading
from contextlib import suppress
from typing import Callable

from prompt_toolkit.application import Application
from prompt_toolkit.buffer import Buffer
from prompt_toolkit.filters import Condition
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.keys import Keys
from prompt_toolkit.layout import (
    BufferControl,
    ConditionalContainer,
    FormattedTextControl,
    HSplit,
    Layout,
    VSplit,
)
from prompt_toolkit.layout import Window as Part
from prompt_toolkit.layout.dimension import Dimension
from prompt_toolkit.styles import Style

from ae.owner import POINTER
from ae.panel import Drawn, Frame, Panel

# Columns that prompt_toolkit leaves out of the window's width.
TAKEN_OFF = 1 if sys.platform == "win32" else 0
STYLE = Style.from_dict({"bold": "bold"})  # colours fail on some themes


class Window:
    def __init__(self, panel: Panel) -> None:
        self.panel = panel
        self.typed = Buffer(on_text_changed=self._keep_typed)
        self._typing_in: Frame | None = None
        self._drawn: Drawn | None = None
        self.app = self._application()
        # Not cut off half-way if the panel fails, unless it only looks at something.
        panel.apart = lambda work, looks=False: threading.Thread(target=work, daemon=looks).start()
        panel.post = self._post
        panel.leave = self._leave

    def show(self) -> Callable[[], None] | None:
        """Until it's closed, or something else needs the terminal: then that's what it gives."""
        self._refresh()
        return self.app.run()

    def look_again(self) -> None:
        """Draw it if anything on it has changed. For another thread."""
        if self.app.loop:  # or it has stepped aside
            self._post(lambda: None)

    def _post(self, change: Callable[[], None]) -> None:
        def run() -> None:
            change()
            self._draw_if_changed()

        loop = self.app.loop
        if loop is not None:
            with suppress(RuntimeError):  # it stepped aside just now
                loop.call_soon_threadsafe(run)
                return
        change()  # nobody is at the panel, so it's safe from here

    def _leave(self, outside: Callable[[], None] | None) -> None:
        if self.app.is_running and not self.app.is_done:
            self.app.exit(result=outside)

    def _draw_if_changed(self) -> None:
        before = self._drawn
        self._refresh()
        if self._drawn != before:
            self.app.invalidate()

    def _refresh(self) -> None:
        """Work out what to show, and put the cursor where typing goes."""
        size = self.app.output.get_size()
        self.panel.size = (size.columns + TAKEN_OFF, size.rows)
        self._drawn = self.panel.draw()
        if self._drawn.asks and self._typing_in is not self.panel.frame:
            self._typing_in = None  # so that putting this in isn't taken for typing
            text = self.panel.frame.typed
            self.typed.text = text
            self.typed.cursor_position = len(text)
            self._typing_in = self.panel.frame
        elif not self._drawn.asks:
            self._typing_in = None
        self.app.layout.focus(self._input if self._drawn.asks else self._body)

    def _keep_typed(self, buffer: Buffer) -> None:
        if self._typing_in:
            self._typing_in.typed = buffer.text
            self.panel.message = ""

    def _lines(self, part: str) -> list[tuple[str, str]]:
        lines = getattr(self._drawn, part) if self._drawn else []
        text = []
        for at, (line, bold) in enumerate(lines):
            text += [("", "\n" if at else ""), ("class:bold", line[:bold]), ("", line[bold:])]
        return text

    def _application(self) -> Application:
        asks = Condition(lambda: bool(self._drawn and self._drawn.asks))
        self._body = Part(
            FormattedTextControl(lambda: self._lines("top"), focusable=True, show_cursor=False),
            dont_extend_height=True,
        )
        self._input = Part(
            BufferControl(self.typed), height=Dimension(min=1, max=6), wrap_lines=True,
            dont_extend_height=True, style="class:bold",
        )
        mark = Part(FormattedTextControl(f" {POINTER} "), width=3, style="class:bold")
        foot = Part(FormattedTextControl(lambda: self._lines("foot")), dont_extend_height=True)
        content = [self._body, ConditionalContainer(VSplit([mark, self._input]), asks), Part(), foot]
        app = Application(
            Layout(HSplit(content), focused_element=self._body),
            key_bindings=self._keys(asks),
            style=STYLE,
            full_screen=True,
            before_render=lambda _: self._refresh(),
        )
        app.ttimeoutlen = 0.05  # or esc would seem not to work
        return app

    def _keys(self, asks: Condition) -> KeyBindings:
        keys, panel = KeyBindings(), self.panel

        @keys.add("c-c", eager=True)
        def close(event) -> None:
            panel.close()

        keys.add("up", filter=~asks)(lambda event: panel.move(-1))
        keys.add("down", filter=~asks)(lambda event: panel.move(1))
        keys.add("enter", eager=True)(lambda event: panel.enter())
        # Eager, or it waits a second for a key that might follow.
        keys.add("escape", eager=True)(lambda event: panel.escape())
        keys.add("backspace", filter=~asks)(lambda event: panel.erase())
        keys.add(Keys.Any, filter=~asks)(lambda event: panel.type(event.data))
        keys.add(Keys.BracketedPaste, filter=~asks)(lambda event: panel.type(event.data))

        # A new line in it must not count as enter, nor break the line it's typed on.
        @keys.add(Keys.BracketedPaste, filter=asks, eager=True)
        def paste(event) -> None:
            event.current_buffer.insert_text(" ".join(event.data.split()))

        return keys
