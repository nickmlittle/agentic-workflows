"""A break that the owner takes in the panel: from asking the lead for its handover to the fresh one.

`ae break` does the last part, once the owner has said "break" to the lead themselves. Here ae says
that for them. It takes a minute or more, so it goes on in a thread of its own, whatever page the
owner is on.

Nothing about it is saved. If ae is closed halfway, the lead's own record and its handover say how
far it came, and taking a break again goes on from there.
"""

from __future__ import annotations

import re
import threading
import time
from contextlib import suppress
from typing import Callable

from ae import agents
from ae.agents import Agent
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.panel import Panel, in_words
from ae.plain import plain
from ae.status import DONE, NEEDS_YOU, READY, STOPPED, UNKNOWN
from ae.terminals import NotEntered

# How far it is. The first two can still be stopped.
WAITING = "waiting"  # until the lead is done with what it's on
WRITING = "writing"  # its handover
CLOSING = "closing"
OPENING = "opening"  # the fresh lead, until it has summed up
OVER = "over"  # the fresh lead waits for the owner
NOTHING = "nothing"  # the lead wrote nothing down. It's still open
FAILED = "failed"
EARLY = (WAITING, WRITING)
NEEDS_OWNER = (NOTHING, FAILED)

LOOK_EVERY = 0.5  # seconds
TRY_EVERY = 3  # seconds, to tell it once that wasn't possible. Each time it's shown as working
ASK_EVERY = 5  # seconds, for whether its window is still open
SUMS_UP_WITHIN = 180  # seconds. After that the owner had better look themselves.
OWNERS = ((r"\bthe owner has\b", "you have"), (r"\bthe owner is\b", "you are"),
          (r"\bthe owner's\b", "your"), (r"\bthe owner\b", "you"))
MOST_ASKED = 5  # times, when something keeps coming in after it has written


class Break:
    """One project's. Its thread changes it, and the panel's pages only read it."""

    def __init__(
        self, panel: Panel, project: str, run: str, over: Callable[["Break"], None]
    ) -> None:
        self.panel = panel
        self.project = project
        self.run = run  # of the lead that's there now
        self.at = WAITING
        self.waited = False  # whether the lead was busy
        self.again = False  # whether something came in after it wrote
        self.asked = False
        self.why_not = ""  # why it can't be told just now. It's tried again
        self.problem = ""  # what went wrong, with what to do
        self.closed = False  # whether the last lead is, when it failed
        self.said = ""  # by the fresh lead
        self._handed_over = True  # unless the owner goes on without
        self._refused = ""  # why it couldn't be closed after all
        self._over = over  # called where the panel's pages are drawn
        self._stop = threading.Event()
        self._changing = threading.Lock()

    # What the owner does

    def begin(self) -> None:
        self._stop.clear()
        self.at, self.again, self.asked, self.why_not, self.problem = WAITING, False, False, "", ""
        self._start(self._ask_and_change)

    def go_on_without(self) -> None:
        """What the lead didn't write down is lost."""
        self._handed_over = False
        self.at, self.problem = CLOSING, ""
        self._start(self._only_change)

    def try_again(self) -> None:
        """After it failed: the last lead is closed by now, or else it starts over."""
        if self.closed:
            self.at, self.problem = OPENING, ""
            self._start(self._only_change)
        elif self._handed_over:
            self.begin()
        else:
            self.go_on_without()

    def stop(self) -> bool:
        """Keep the lead. False if it's too late, as it's being closed."""
        with self._changing:
            if self.at in (CLOSING, OPENING):
                return False
            self._stop.set()
            return True

    # The rest is in its own thread

    def _start(self, work: Callable[[], None]) -> None:
        def run() -> None:
            failed = False
            try:
                work()
            except Exception as error:  # printed, it would be over the panel
                failed = True
                # Once the last lead is closed, `ae break` adds which command to run again.
                why = error.__cause__ if self.closed and error.__cause__ else error
                self.problem = plain(in_words(why))
            with suppress(Exception):  # the panel looks again by itself
                self.panel.look()
            if failed:  # only now, as the page goes by what the panel has seen of the lead
                self._goes_to(FAILED)
            self.panel.post(self._tell)

        self.panel.apart(run, looks=True)

    def _tell(self) -> None:
        if not self._stop.is_set() and self.at == OVER:
            self._over(self)

    def _goes_to(self, at: str) -> None:
        self.at = at
        self.panel.post(lambda: None)  # which draws it

    def _lead(self) -> Agent:
        lead = agents.lead_of(self.project)
        if lead is None:
            raise AeError(f"{self.project} has no lead any more.")
        return lead

    def _ask_and_change(self) -> None:
        """Until it has a handover that has everything, or won't get one."""
        lead, was, times, looked = self._lead(), None, 0, time.monotonic()
        while not self._stop.is_set():
            if lead.run != self.run:
                raise AeError("Its lead was opened again meanwhile.", "Take the break again.")
            if lead.doing == UNKNOWN:
                raise AeError(
                    "ae can't tell what its lead is doing.",
                    'Go to it and say "break". Once it has written its handover, close it here and '
                    "start a fresh lead.",
                )
            if lead.doing == STOPPED or lead.doing in (READY, DONE):
                if self._has_handed_over(lead):
                    if self._change():
                        return
                elif lead.doing == STOPPED:
                    raise AeError(
                        "Its lead was closed before it had written its handover.",
                        "Carry on with it on the project's page, or start a fresh one.",
                    )
                elif self.asked and not self._has_changed(lead, was):
                    with suppress(Exception):  # the page goes by what the panel has seen of it
                        self.panel.look()
                    self._goes_to(NOTHING)
                    return
                elif times >= MOST_ASKED:
                    raise AeError(
                        "Something keeps coming in after its lead has written its handover.",
                        "Try again once it's quieter.",
                    )
                elif self._ask(lead):
                    was, times = agents.get(lead.name).handover_then, times + 1
            elif self.at == WAITING and not self.asked:
                self.waited, self.why_not = True, ""
            self._stop.wait(TRY_EVERY if self.why_not else LOOK_EVERY)
            if time.monotonic() - looked >= ASK_EVERY:
                lead, looked = self._lead(), time.monotonic()
            else:
                lead = agents.get(lead.name)

    def _only_change(self) -> None:
        if not self._change():  # it has begun something, or asks something, since the owner looked
            self.closed, self._handed_over = False, True  # so trying again starts over
            raise AeError(self._refused)

    def _has_handed_over(self, lead: Agent) -> bool:
        found = opening.handover_of(self.project, lead)
        return found is not None and found.is_latest

    def _has_changed(self, lead: Agent, was: str | None) -> bool:
        """Whether it wrote one since it was asked, though something has come in after that."""
        return agents.handover_now(lead) != was

    def _ask(self, lead: Agent) -> bool:
        """Whether it was asked. It isn't while the owner has half typed something there."""
        if self._stop.is_set():
            return False
        try:
            why_not = agents.ask_for_handover(lead.name, self.run, again=self.asked)
            self.why_not = _to_the_owner(f"it {why_not}") if why_not else ""
        except NotEntered as error:
            raise AeError(
                "ae can't tell if the request reached its lead.",
                "Go to it, and enter or clear it if it's still in the input box. Then try again here.",
            ) from error
        except AeError as error:
            self.why_not = _to_the_owner(str(error))
        if self.why_not:
            self._goes_to(self.at)
            return False
        self.again, self.asked = self.asked, True
        self._goes_to(WRITING)
        return True

    def _change(self) -> bool:
        """Close it and open the fresh one. False if it can't be closed yet after all.

        ae isn't closed in between, or the project would be left without a lead.
        """
        words = f"The fresh lead of {plain(self.project)} is being opened."
        with self._changing:
            if self._stop.is_set() or not self.panel.hold(words):
                return True  # it ends here, and nothing was closed
            before = self.at
            self.at = OPENING if self.closed else CLOSING
        try:
            self.panel.post(lambda: None)
            opening.change_lead(
                self.project, self._was_closed, go_there=False, handed_over=self._handed_over)
        except opening.NotHandedOver as error:  # something came in just now
            self._refused = str(error)
            self._goes_to(before)
            return False
        except AeError:
            with suppress(AeError):  # what went wrong first is what to say
                self.closed = self._lead().status == STOPPED
            raise
        finally:
            self.panel.let_go(words)
        self.closed = False
        self.run = self._lead().run
        self._wait_until_it_has_summed_up()
        return True

    def _was_closed(self, _: str) -> None:
        self.closed = True
        self._goes_to(OPENING)

    def _wait_until_it_has_summed_up(self) -> None:
        until, looked = time.monotonic() + SUMS_UP_WITHIN, time.monotonic()
        lead = self._lead()
        while lead.doing not in (DONE, NEEDS_YOU, UNKNOWN, STOPPED) and time.monotonic() < until:
            time.sleep(LOOK_EVERY)
            if time.monotonic() - looked >= ASK_EVERY:
                lead, looked = self._lead(), time.monotonic()
            else:
                lead = agents.get(lead.name)
        if lead.doing == STOPPED:
            self.closed = True
            raise AeError("The fresh lead stopped at once.")
        self.said = lead.said if lead.doing == DONE else ""
        self._goes_to(OVER)


def _to_the_owner(why_not: str) -> str:
    """What a terminal or ae says to an agent about them, as they read it, after a colon."""
    words = plain(why_not).strip().rstrip(".")
    for theirs, yours in OWNERS:
        words = re.sub(theirs, yours, words, flags=re.IGNORECASE)
    return re.sub(r"^(It|Its|You|Your)\b", lambda first: first[0].lower(), words)


def where_it_stands(one: Break) -> str:
    """For when ae is closed before it's over. Empty if there's nothing to say."""
    name = plain(one.project)
    again = "Take a break in ae again to go on."
    failed = one.at == FAILED or bool(one.problem)  # the page only has it after one more look
    if failed and one.closed:
        return (f"The last lead of {name} is closed, and its handover is kept. "
                "Start a fresh lead in ae to go on.")
    if failed:
        return f"The break for {name} wasn't taken, and its lead stays open."
    if one.at == WAITING:
        return f"The break for {name} hasn't begun: its lead was busy, and stays open. {again}"
    if one.at == WRITING:
        return (f"The break for {name} stopped halfway: its lead was asked to write its handover, "
                f"and stays open. {again}")
    if one.at == NOTHING:
        return f"The break for {name} wasn't taken: its lead wrote nothing down, and stays open."
    return ""
