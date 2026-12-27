"""How `scripts/panel_in_a_terminal.py` presses a number, as the list can change at any moment.

The panel is the real one. Its terminal is made up: time passes only when the script waits.
"""

import importlib.util
from pathlib import Path

import pytest
from test_panel import BUSY, REFUND, TIDE_LEAD, Owner, seen, stopped_clock  # noqa: F401

from ae import pages, panel

pytestmark = pytest.mark.old

SCRIPT = Path(__file__).parent.parent / "scripts" / "panel_in_a_terminal.py"


class Terminal:
    def __init__(self):
        self.now = 100.0
        self.pressed = []
        self.later = []  # when, and what happens then
        self.as_it_is_pressed = []  # what happens just before the panel gets each key
        self.is_deaf = False
        self.draws = lambda text: text  # what has arrived of it

    def opens(self, here):
        self.here = here
        self.read()
        self.sleep(1)

    def read(self):
        self.text = self.draws(self.here.text)

    def sleep(self, seconds):
        self.now += seconds
        while self.later and self.later[0][0] <= self.now:
            self.later.pop(0)[1]()

    def write(self, key):
        self.pressed.append(key)
        if self.as_it_is_pressed:
            self.as_it_is_pressed.pop(0)()
        if not self.is_deaf:
            self.here.panel.press(key)

    def watch(self, done, seconds):
        until = self.now + seconds
        self.read()
        while not done():
            if self.now > until:
                return False
            self.sleep(0.05)
            self.here.text  # the panel draws what has changed
            self.read()
        return True

    def shows(self, *wanted, seconds=30):
        return self.watch(lambda: all(words in self.text for words in wanted), seconds)


@pytest.fixture
def terminal(monkeypatch, stopped_clock):  # noqa: F811
    terminal = Terminal()
    monkeypatch.setattr(panel.time, "monotonic", lambda: terminal.now)
    monkeypatch.setattr(panel.time, "sleep", terminal.sleep)
    terminal.opens(Owner(seen(TIDE_LEAD, *BUSY), size=(38, 20)))
    return terminal


@pytest.fixture
def script(terminal):
    spec = importlib.util.spec_from_file_location("panel_in_a_terminal", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.Owner(terminal)


def comes_in(terminal):
    """Someone at the top of the list, so every number after it means something else."""
    return lambda: setattr(terminal.here.panel, "seen", seen(REFUND, TIDE_LEAD, *BUSY))


def goes(terminal):
    return lambda: setattr(terminal.here.panel, "seen", seen(TIDE_LEAD, *BUSY))


def is_open(terminal):
    return terminal.here.lines()[0].split()[0]


def test_it_presses_the_number_that_the_words_have(script, terminal):
    script.press_number("tide-tables  ")

    assert terminal.pressed == ["3"] and is_open(terminal) == "tide-tables"


def test_if_the_numbers_change_as_it_presses_it_looks_again_and_nothing_wrong_was_opened(script, terminal):
    opened = []
    terminal.as_it_is_pressed = [comes_in(terminal), lambda: opened.append(is_open(terminal))]

    script.press_number("tide-tables  ")

    assert terminal.pressed == ["3", "4"] and is_open(terminal) == "tide-tables"
    assert opened == ["ae"]  # still the first page, when it pressed again


@pytest.mark.parametrize("after", [0.05, 0.3, 0.55])
def test_if_they_change_while_it_waits_it_goes_by_the_new_ones(script, terminal, after):
    terminal.later = [(terminal.now + after, comes_in(terminal))]

    script.press_number("tide-tables  ")

    assert terminal.pressed == ["4"] and is_open(terminal) == "tide-tables"


def test_a_press_that_does_nothing_for_another_reason_is_not_tried_again(script, terminal):
    terminal.is_deaf = True

    script.press_number("tide-tables  ")

    assert terminal.pressed == ["3"]
    with pytest.raises(SystemExit, match="doesn't show"):
        script.sees("Take a break")


def test_once_another_page_is_open_it_never_presses_again(script, terminal):
    """Here it's the wrong one, whose list also has the words, with another number."""
    def the_wrong_one_opens():
        terminal.is_deaf = True
        here = terminal.here.panel
        here.push(pages.pick(here, "All projects", print))

    terminal.as_it_is_pressed = [the_wrong_one_opens]

    script.press_number("tide-tables  ")

    assert terminal.pressed == ["3"] and "2 tide-tables" in terminal.here.text
    with pytest.raises(SystemExit, match="doesn't show"):
        script.sees("Take a break")


def test_it_gives_up_if_the_numbers_keep_changing(script, terminal):
    terminal.as_it_is_pressed = [comes_in(terminal), goes(terminal)] * 50

    with pytest.raises(SystemExit, match="keep changing"):
        script.press_number("tide-tables  ")

    assert 2 < len(terminal.pressed) < 20 and is_open(terminal) == "ae"


def test_it_gives_up_too_if_they_are_never_still_enough_to_press_one(script, terminal):
    began = terminal.now
    terminal.later = [(began + at / 2, (goes if at % 2 else comes_in)(terminal)) for at in range(100)]

    with pytest.raises(SystemExit, match="keep changing"):
        script.press_number("tide-tables  ")

    assert terminal.pressed == [] and terminal.now - began < 20


def test_a_page_that_is_drawn_bit_by_bit_is_not_pressed_on(script, terminal):
    """Its choices may be there before its title is, on a slow machine."""
    first = terminal.here.lines()[0]

    def the_page_opens():
        until = terminal.now + 0.5
        terminal.draws = lambda text: text if terminal.now > until else "\n".join(
            [first, *text.splitlines()[1:]])
        terminal.is_deaf = True
        here = terminal.here.panel
        here.push(pages.pick(here, "All projects", print))

    terminal.as_it_is_pressed = [the_page_opens]

    script.press_number("tide-tables  ")

    assert terminal.pressed == ["3"] and "All projects" in terminal.text
