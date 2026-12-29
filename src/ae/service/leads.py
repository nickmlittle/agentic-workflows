"""Runs a lead for each conversation: starts it, passes on what's said both ways, and ends it.

What to do next is in `ae.rules.lead`. This does it, in one thread for each conversation and one
more that listens to its session.
"""

from __future__ import annotations

import glob
import os
import re
import sys
import threading
import time
import traceback
from contextlib import ExitStack, suppress
from itertools import islice
from pathlib import Path
from typing import Any, Callable, NamedTuple, Sequence

from ae import agents, sessions, settings
from ae.errors import AeError
from ae.rules import commands, decisions, going, lead, plainly, reading, rip, secrets, worker
from ae.service import Runner, held, making, opened, planning, pythons, shown, streams
from ae.service.desk import Desk, as_row, in_lines, tickets_of
from ae.service.known import aliases, with_folders
from ae.service.notes import Notes
from ae.service.store import Store
from ae.sessions.program import WINDOWS
from ae.status import STOPPED

Row = dict[str, Any]

USUAL = "claude"  # when the owner has chosen no AI tool yet
IDLE = 15 * 60  # seconds, before a lead that does nothing is ended. The next message resumes it
UNUSED = 2 * 60  # the same for one that was only got ready
UNTIL_ASKED = float("inf")
TOGETHER = 5  # seconds. What happens with the work within these is told as one message, as each costs a turn
REPORTS = 10  # seconds after a helper is over, in which the lead begins a turn about that by itself, unless it was stopped
NOT_HEARD = 30  # seconds after a turn, before a lead that never took in what was passed on in it is started again
LIMIT_AGAIN = 15 * 60  # when the tool doesn't say how long its limit lasts

# How a tool says that its rules refused something.
REFUSED = re.compile(r"denied by your permission settings|Permission to use .* has been denied|blocked by a deny rule", re.DOTALL)
HANDED = re.compile(r"""(?:^|\s)["']?@""")  # from PowerShell, Git's own programs take `@a` for what's written in `a`
AE_STOPPED = "ae stopped"  # as the store says it of what was going on when ae was killed

# Why there's no lead, as the page knows them. A limit and signed out come from `ae.sessions` too.
MISSING, SIGNED_OUT, NO_FOLDER, ELSEWHERE, CANT_START = (
    "missing", sessions.SIGNED_OUT, "no folder", "elsewhere", "can't start"
)


class Told(NamedTuple):
    """What the lead is given at once, by their ids."""

    words: list[str]  # of the owner
    answers: list[str]
    news: list[str]  # of the work
    asides: list[str]  # of what the owner said to a builder


class Trouble(AeError):
    def __init__(self, how: str, why: str) -> None:
        super().__init__(why)
        self.how = how


class Leads(Runner):
    def __init__(
        self,
        store: Store,
        tool: Callable[[str], sessions.SessionTool] = sessions.get,
        clock: Callable[[], float] = time.time,
        works: Any = None,
        runs: bool = True,
    ) -> None:
        """With `works`, a lead can propose a piece of work and say how it's going. Without `runs`, none does
        anything."""
        super().__init__(store)
        self.tool, self.clock, self.works, self.runs = tool, clock, works, runs
        self._leads: dict[str, Lead] = {}
        self._places: dict[str, tuple[ExitStack, set[Lead]]] = {}  # a project's one place, and which of its chats are in it
        self._placing = threading.Lock()
        self._lock = threading.Lock()
        self._closed = False
        state = store.state()
        for conversation in state["conversations"]:
            unfinished = [one["id"] for one in store.untold(conversation["id"]) if not _is_finished(one)]
            if (
                unfinished or store.waiting(conversation["id"]) or store.untold(conversation["id"])
                or store.news(conversation["id"])
                or store.cut_off_until(conversation["id"]) is not None
            ):
                one = self._of(conversation["id"])
                for decision in unfinished:
                    one.make(decision)
                one.wake()

    def said(self, conversation: str) -> None:
        self._of(conversation).wake(again=True)

    def answered(self, decision: Row) -> None:
        self._of(decision["conversation"]).answered(decision)

    def look_again(self) -> None:
        """For what happened while this was being made, when nobody could tell it yet."""
        for conversation in self.store.state()["conversations"]:
            if self.store.news(conversation["id"]):
                self.happened(conversation["id"])

    def happened(self, conversation: str) -> None:
        """There's news of its work: see `store.news`."""
        self._of(conversation).wake()

    def stop(self, conversation: str) -> None:
        self._of(conversation).interrupt()

    def opened(self, conversation: str) -> None:
        """The owner looks at it, so the lead gets ready. That takes nothing of their allowance."""
        self._of(conversation).opened()

    def again(self, conversation: str) -> None:
        """Whatever was in the way, the owner says to try once more."""
        self._of(conversation).again()

    def fresh(self, conversation: str) -> None:
        self._of(conversation).fresh()

    def take_back(self, entry: str) -> Row:
        return self._of(self.store.conversation_of(entry)).take_back(entry)

    def retry(self, decision: str, part: str) -> None:
        making.again(self.store, decision, part)
        self._of(self.store.decision(decision)["conversation"]).make(decision)

    def can_hold(self, project: str) -> bool:
        """Whether ae has a sandbox for its lead's commands, on this system and with the AI tool that it is, or will be."""
        for conversation in self.store.state()["conversations"]:
            if conversation["project"] == project and (holds := self._of(conversation["id"]).holds()) is not None:
                return holds
        chosen = settings.load_settings().tool
        return held.can() and self.tool(chosen if chosen in sessions.NAMES else USUAL).runs_instead

    def let_rip(self, project: str) -> None:
        """The owner turned that on or off. What its lead waits for just now is looked at once more."""
        for conversation in self.store.state()["conversations"]:
            if conversation["project"] == project:
                self._of(conversation["id"]).look_again()

    def close(self) -> None:
        with self._lock:
            self._closed = True
            leads = list(self._leads.values())
        for one in leads:
            one.closing()
        sessions.stop_all()  # also one that's still starting
        for one in leads:
            one.join()

    def take_place(self, name: str, lead: Lead) -> bool:
        """All the chats of a project are in its one place for a lead together. False if a terminal has it."""
        with self._placing:
            if name not in self._places:
                place = ExitStack()
                if not place.enter_context(agents.only_lead(name)):
                    place.close()
                    return False
                self._places[name] = (place, set())
            self._places[name][1].add(lead)
            return True

    def leave_place(self, lead: Lead) -> None:
        with self._placing:
            for name, (place, in_it) in list(self._places.items()):
                in_it.discard(lead)
                if not in_it:
                    del self._places[name]
                    place.close()

    def _of(self, conversation: str) -> Lead:
        if self.store.attempt_of(conversation):  # or a lead would go on in it, and answer for the worker
            raise AeError("That's the conversation with a worker, and not with the lead.")
        with self._lock:
            if self._closed:
                raise AeError("ae is stopping.")
            if conversation not in self._leads:
                self._leads[conversation] = Lead(self, conversation)
            return self._leads[conversation]


class Lead:
    """The lead of one conversation, whether it runs or not."""

    def __init__(self, leads: Leads, conversation: str) -> None:
        self._leads, self._store, self._conversation = leads, leads.store, conversation
        self._lock = threading.RLock()  # for all below, and so that what's sent is noted before what comes back
        self._new = threading.Condition(self._lock)
        self._woken = self._closing = self._wanted = self._start_over = self._ask_anew = False
        self._held_until = 0.0
        self._session: sessions.Session | None = None
        self._row = ""  # its session in the store
        self._missed: sessions.Session | None = None  # the last one that was over before it got anything
        self._asks: set[str] = set()  # the questions that it still waits for itself
        self._busy = False
        self._since = leads.clock()  # it's idle
        self._reports_until = 0.0  # by then it has begun to tell what its helper found, if it does
        # What it has begun, until its end is heard here. After a turn that's only its helpers. The session itself knows
        # sooner that one is over, and by that alone it would be ended before it could tell what that one found.
        self._going: set[str] = set()
        self._told = Told([], [], [], [])  # in this turn
        self._passed: dict[str, Told] = {}  # while it was at work, and it hasn't heard it yet
        self._unheard: dict[str, float] = {}  # of those, when the first turn ended without it
        self._gave_back = False  # its last turn came to nothing, by a limit
        self._tell_at = 0.0  # when to tell it of the work, as more may happen until then
        self._looked = 0.0  # when it last looked whether that's now
        self._spoke = self._used = self._goes_on = False
        self._open_for: frozenset[str] = frozenset()  # the folders its session was started with, besides its own
        self._tell_open = False  # it hasn't been told yet which folders are open to it now
        self._doing: dict[str, tuple[str, str]] = {}  # what it reads, runs or looks for now
        self._kept: dict[str, str] = {}  # and the name of what ae kept shut then
        self._held: held.Held | None = None  # where its commands run while the owner lets her rip
        self._in_there: set[str] = set()  # those that did
        self._came_back: set[str] = set()  # what ae couldn't do that way, and told it so. Once more is for the owner
        self._asked: dict[str, sessions.Asks] = {}  # what the owner is asked now
        self._holds = False  # whether ae has a sandbox for its commands, on this system and with the AI tool that it is
        self._told_rips = False  # what it was told last of whether that's on
        until = self._store.cut_off_until(conversation)
        self._cut_off = until is not None  # by a limit, and it goes on by itself
        self._held_until = until or 0.0
        self._making = threading.Lock()
        self._in_hand: set[str] = set()  # ticket changes that it waits for itself, so it's told with those and not again
        self._threads: list[threading.Thread] = []
        self._run(self._work)

    # What others ask of it. Each returns at once, except `interrupt`.

    def wake(self, again: bool = False) -> None:
        with self._new:
            if again and self._held_until == UNTIL_ASKED:
                self._held_until = 0
            self._woken = True
            self._new.notify_all()

    def opened(self) -> None:
        with self._new:
            self._wanted = True
        self.wake()

    def again(self) -> None:
        with self._new:
            self._held_until = 0
            self._wanted = self._ask_anew = True
        self.wake()

    def fresh(self) -> None:
        with self._new:
            if self._busy:
                raise AeError("The lead is working.", "Stop it first.")
            self._start_over = True
            self._held_until = 0
        self.wake()

    def interrupt(self) -> None:
        with self._lock:
            session = self._session
        if session:
            session.interrupt()

    def take_back(self, entry: str) -> Row:
        with self._lock:  # not while it's being sent
            if any(entry in one.words for one in self._passed.values()):
                raise AeError("The lead has that message already.")
            return self._store.take_back(entry)

    def answered(self, one: Row) -> None:
        if one["kind"] == decisions.QUESTION and "changes" in (one["about"] or {}) and one["choices"] == [decisions.YES]:
            self._run(lambda: self._write_agreed(one["about"]["plan"]))
        if one["kind"] == decisions.TICKETS or one["kind"] == decisions.PLAN and one["choices"] == [decisions.YES]:
            return self.make(one["id"])
        if one["kind"] == decisions.TRUST:
            self._store.told(one["id"])
            with self._lock:
                self._wanted = True
        elif one["session"]:
            answers = self._store.answers(one["session"], one["ask"])
            opens = one["choices"] == [decisions.OPENS]
            with self._lock:
                session = self._session if self._row == one["session"] else None
            if session and answers:
                try:
                    session.answer(one["ask"], self._opening(one) if opens else as_answer(answers))
                except (sessions.Closed, sessions.Over):
                    pass  # it's told as news, if it still matters
        self.wake(again=True)

    def holds(self) -> bool | None:
        with self._lock:
            return self._holds if self._session else None  # nobody's there

    def look_again(self) -> None:
        """What the owner is asked now can need no answer of theirs any more. A no is still theirs."""
        with self._lock:
            for id, asks in list(self._asked.items()):
                answer = self._ripped(asks) if self._session else None
                # What they answered just now counts, also if it isn't here yet.
                if answer and answer.yes and self._store.needs_none(self._row, id):
                    with suppress(sessions.Closed, sessions.Over):  # its question is closed by now, so it gets an answer either way
                        self._session.answer(id, answer if self._rips() else _no(rip.OFF_JUST_NOW))

    def make(self, decision: str) -> None:
        def run() -> None:
            with self._making:  # one set after another
                if not self._closing:
                    self._make(decision)
            self.wake(again=True)
            self.look()

        self._run(run)

    def _write_agreed(self, plan: str) -> None:
        try:
            planning.write_agreed(self._store, tickets_of(self._project()), plan)
        except AeError as error:  # the next change writes all of it
            print(f"ae couldn't write what's agreed into the epic: {error}", file=sys.stderr)

    def _make(self, decision: str) -> Row:
        """What the owner approved: a set of ticket changes, or a stream's plan."""
        tracker = tickets_of(self._project())
        if self._store.decision(decision)["kind"] == decisions.PLAN:
            return planning.start(self._store, tracker, decision, lambda: self._closing)
        return making.make(self._store, tracker, decision)

    def _make_now(self, decision: str) -> Row:
        """For its own tool, which waits for it. If ae ends in between, the next start makes the rest and tells the lead."""
        with self._lock:
            self._in_hand.add(decision)
        try:
            with self._making:
                if self._closing:
                    raise AeError("ae is stopping.", "What's left is made once it's back, and you're told.")
                made = self._make(decision)
                if not _is_finished(made):
                    raise AeError("ae is stopping.", "What's left is made once it's back, and you're told.")
            with self._lock:
                self._store.told(decision)
            return made
        finally:
            with self._lock:
                self._in_hand.discard(decision)
            self.wake()
            self.look()

    def look(self) -> None:
        """Have the project's streams go by its tickets again, once those may have changed. Nobody waits for it."""
        def run() -> None:
            if not self._closing:
                project = self._project()
                streams.look(self._store, project["id"], tickets_of(project), lambda: self._closing)

        self._run(run)

    def closing(self) -> None:
        with self._new:
            self._closing = True
            self._new.notify_all()
            if self._session:
                self._run(self._session.stop)

    def join(self) -> None:
        for thread in list(self._threads):
            thread.join()
        self._leads.leave_place(self)
        if self._held:
            self._held.close()

    # Its own thread.

    def _run(self, what: Callable[..., None], *given: Any) -> None:
        if not self._leads.runs:
            return

        def run() -> None:
            try:
                what(*given)
            except Exception:
                if not self._closing:  # or the store may have gone
                    traceback.print_exc()

        thread = threading.Thread(target=run, daemon=True)
        self._threads = [one for one in self._threads if one.is_alive()] + [thread]
        thread.start()

    def _work(self) -> None:
        while True:
            with self._new:
                self._new.wait_for(lambda: self._woken or self._closing, self._patience())
                if self._closing:
                    return
                self._woken = False
            try:
                self._step()
            except Trouble as trouble:
                self._hold(trouble.how, str(trouble))
            except Exception as error:
                if self._closing:
                    return
                if not isinstance(error, AeError):
                    traceback.print_exc()
                self._hold(CANT_START, f"{error} {getattr(error, 'next_step', '')}".strip())

    def _patience(self) -> float | None:
        """Until there's something to do without being woken."""
        now, ends = self._leads.clock(), []
        if self._held_until not in (0, UNTIL_ASKED):
            ends.append(self._held_until)
        if self._session and not self._busy:
            if not self._going:
                ends.append(self._since + self._idle_for())
                ends += [self._reports_until] if self._reports_until > now else []
            ends.extend(since + NOT_HEARD for since in self._unheard.values())
        if self._tell_at > self._looked:  # if it was past by then, whatever kept it from being told has its own end
            ends.append(self._tell_at)
        return max(0.05, min(ends) - now) if ends else None

    def _idle_for(self) -> float:
        return IDLE if self._used else UNUSED

    def _hold(self, how: str, why: str) -> None:
        with self._lock:
            self._held_until = UNTIL_ASKED
            self._wanted = False
        self._store.trouble(self._conversation, how, why)

    def _step(self) -> None:
        if self._start_over:
            self._end_session()
            self._begin_row()
            self._tell_open = False
            with self._lock:
                self._start_over, self._wanted = False, True
        if not self._busy and any(self._leads.clock() - since >= NOT_HEARD for since in list(self._unheard.values())):
            self._end_session()  # and what it may still have in line goes with it, so the next one gets it once
        project = self._project()
        folder = self._folder(project)
        if self._session and not self._busy and self._other_folders(self._opened(project)):
            self._end_session()  # it takes what's shut in them only when it's started
            with self._lock:
                self._wanted = self._tell_open = True
        if self._ask_anew:
            self._ask_anew = False
            if self._trust(folder, project) is False:
                self._ask_trust(folder)
        words, news, work = self._words(), self._news(), self._of_the_work()
        row = self._store.last_session(self._conversation)
        with self._lock:
            if self._held_until <= self._leads.clock():
                self._held_until = 0
            now = lead.Now(
                has_words=bool(words or news or work or self._cut_off), wanted=self._wanted, running=self._session is not None,
                busy=self._busy, known=bool(row and row["tool_id"]), trust=self._trust(folder, project),
                asked_trust=self._trust_is_asked(), held_until=self._held_until, time=self._leads.clock(),
            )
        step = lead.next_step(now)
        if step == lead.SEND:
            self._send(news)
        elif step == lead.PASS_ON:
            self._pass_on(news)
        elif step == lead.ASK_TRUST:
            self._ask_trust(folder)
        elif step in (lead.START, lead.RESUME):
            self._open(project, folder, row)
            self.wake()
        elif self._session and not self._busy and not self._going:  # it's told by itself when they're done. The page shows them, with Stop
            if self._leads.clock() - self._since >= self._idle_for():  # only now, as the end of a helper sets it anew
                self._end_session()

    def _other_folders(self, folders: Sequence[str]) -> bool:
        """Whether its session has to be started again for the folders that are open now. Not while a helper is at work, as
        that would end it, or before the lead has told what it found. Until then it's as in the turn in which one is opened:
        ae answers for each look in there."""
        if self._session is None or self._open_for == frozenset(folders):
            return False
        return not self._going and self._leads.clock() >= self._reports_until  # in this order: see `_hear`

    def _send(self, news: list[Row]) -> None:
        told = [lead.answer_told(one) for one in news]
        with self._lock:
            if self._busy:  # it began a turn by itself just now
                return self.wake()
            words, work = self._words(), self._of_the_work(True)  # as it is now: one may have been taken back
            if self._session is None or not (words or news or work or self._cut_off):
                return
            folders = self._opened(self._project())
            if self._other_folders(folders):  # the owner opened or closed one just now, before these words
                self.wake()
                return
            if self._tell_open:  # its instructions say so too, but what it did before weighs more
                told += lead.opened(folders) or [lead.NONE_OPEN]
            told_rips = self._told_rips
            told += self._says_rips()
            asides = self._asides()
            told += self._in_aside(asides)
            text = lead.together([one["text"] for one in words], names=self._names(words), news=[lead.GO_ON] * self._cut_off + told + self._in_words(work) + self._on_screen(words))
            self._told, self._spoke, self._busy = _ids(words, news, work, asides), False, True
            self._goes_on = self._cut_off
            self._cut_off, self._used, self._tell_open = False, True, False
            self._gave_back = False
            id = sessions.new_id()
            self._passed[id] = self._told
            try:
                began = self._session.send(text, id)
            except BaseException as error:
                del self._passed[id]
                self._busy, self._cut_off, self._told_rips = False, self._goes_on, told_rips
                if isinstance(error, sessions.Over) and self._missed in (None, self._session):
                    self._missed = self._session
                    return  # it got nothing, so all of it still waits. `Ended` comes next, and the next one gets it
                self._missed = None  # not one after another, or it would never stop
                raise
            self._missed = None
            if began:
                self._has(self._passed.pop(id))
            else:  # it began one by itself, and that isn't heard here yet. So this counts once it has it, as in `_pass_on`
                self._told = Told([], [], [], [])

    def _pass_on(self, news: list[Row]) -> None:
        """It's at work, and takes this in at its next step. Until it says so all of it still waits, on record too. So
        if it's over before that, the next one gets it."""
        with self._lock:
            words, work = self._words(), self._of_the_work(True)
            if not self._busy or self._session is None:
                return self.wake()  # it was over just now
            if not (words or news or work):
                return
            asides = self._asides()
            told = [*(lead.answer_told(one) for one in news), *self._says_rips(), *self._in_words(work), *self._in_aside(asides),
                    *self._on_screen(words)]
            id = sessions.new_id()
            self._passed[id] = _ids(words, news, work, asides)
            try:
                self._session.send(lead.together([one["text"] for one in words], told, self._names(words)), id)
            except sessions.Over:
                del self._passed[id]  # `Ended` comes next
            except AeError:
                pass  # it may have it all the same. If it never says so, the next one gets it: see `NOT_HEARD`

    def _says_rips(self) -> list[str]:
        """Whether the owner lets her rip, if that's not what it was told last. One that never gets this is started
        again, and has it from the start."""
        rips = self._rips()
        if rips == self._told_rips:
            return []
        self._told_rips = rips
        return [rip.told(rips, self._holds)]

    def _names(self, words: list[Row]) -> list[str]:
        """What it calls the owner's messages by, wherever a yes in one of them can count: see `lead.SMALL_FIX`."""
        return [one["id"] for one in words] if self._told_rips or self._leads.works else []

    def _wake_works(self) -> None:
        """Building a design can wait for the lead to be done with what the owner wrote about it."""
        if self._leads.works:
            self._run(self._leads.works.wake)

    def _has(self, told: Told) -> None:
        for one in told.words:
            self._store.given(one, self._row)
        for one in told.answers:
            self._store.told(one)
        for one in told.news:
            self._store.heard_news(one)
        for one in told.asides:
            self._store.heard_aside(one)

    def _words(self) -> list[Row]:
        """What the owner said that it wasn't given yet."""
        with self._lock:
            passed = {id for one in self._passed.values() for id in one.words}
            return [one for one in self._store.waiting(self._conversation) if one["id"] not in passed]

    def _on_screen(self, words: list[Row]) -> list[str]:
        """Which design the owner had before them as they wrote these, if one."""
        found = []
        for one in words:
            looking = one["data"].get("looking")
            if looking:
                its = self._store.designs(looking["set"])
                name = next(each["name"] for each in its["designs"] if each["key"] == looking["key"])
                which = f"design {looking['key']} of version {its['version']}" if len(its["designs"]) > 1 else f"version {its['version']}"
                found.append((one["text"], name, f"{which} of “{its['name']}”"))
        return lead.looked(found)

    def _asides(self) -> list[Row]:
        """What the owner said to a builder that it wasn't told yet. It goes along with something else, and wakes nobody."""
        with self._lock:
            passed = {id for one in self._passed.values() for id in one.asides}
            return [one for one in self._store.asides(conversation=self._conversation) if one["id"] not in passed]

    def _in_aside(self, asides: list[Row]) -> list[str]:
        if not asides:
            return []
        tasks = {one["id"]: one for one in self._store.tasks(self._project()["id"])}
        return [going.said_to_builder(one["words"], tasks[one["task"]]) for one in asides]

    def _of_the_work(self, now: bool = False) -> list[Row]:
        """What happened with the work that it wasn't told yet. A little later, so that what happens together is one
        message. With `now` it goes with something else."""
        with self._lock:
            passed = {id for one in self._passed.values() for id in one.news}
            self._looked = self._leads.clock()
            found = [one for one in self._store.news(self._conversation) if one["id"] not in passed]
            if not found or now:
                self._tell_at = 0
                return found
            self._tell_at = self._tell_at or self._leads.clock() + TOGETHER
            return found if self._looked >= self._tell_at else []

    def _in_words(self, news: list[Row]) -> list[str]:
        if not news:
            return []
        happened = {one["task"]: one["what"] for one in news}  # the last of each, as that's how it is now
        works = {one["id"]: self._store.work(one["id"]) for one in self._store.tasks(self._project()["id"])}
        return [going.news([(works[task], what) for task, what in happened.items()],
                           [one for task, one in works.items() if task not in happened],
                           {task: self._store.unopened(task) for task in happened})]

    def _news(self) -> list[Row]:
        """The answers it doesn't have yet. Not those that its session still waits for itself."""
        with self._lock:  # or it could get one after this has seen that it doesn't have it
            passed = {id for one in self._passed.values() for id in one.answers}
            return [
                one for one in self._store.untold(self._conversation)
                if one["id"] not in passed and one["id"] not in self._in_hand and _is_finished(one) and one["ask"] not in self._asks
                and not (one["kind"] == decisions.SWITCH and one["choices"] == [decisions.YES]
                         and decisions.tried(one) == decisions.TRYING)  # it's told with what came of it
            ]

    # Starting and ending.

    def _open(self, project: Row, folder: Path, row: Row | None) -> None:
        self._take_place(project)
        chosen = settings.load_settings()
        name = chosen.tool if chosen.tool in sessions.NAMES else USUAL
        if row and row["tool_id"] and row["tool"] != name:
            row = None  # another tool can't go on with it
        tool = self._leads.tool(name)
        self._holds = held.can() and tool.runs_instead  # the owner may choose another tool while this one is open
        if row is None or not row["tool_id"]:
            row = self._begin_row(name) if row is None else row
        kept, may_read, rips, notes = chosen.for_tool(name), self._opened(project), self._rips(), Notes(project)
        secrets_in = tuple(dict.fromkeys(one.resolve() for one in (folder, *self._folders(project))))
        start = sessions.Start(
            name=f"{project['settings'] or project['name']}-lead", folder=folder, trusted=(folder,),
            model=kept.everyday.model, effort=kept.everyday.effort,
            permissions="ask",  # whatever the settings say, as a command could change files
            instructions="\n\n".join([
                lead.role(project["name"], bool(with_folders([project])[0][0]["folders"]), bool(self._leads.works), rips),
                self._store.briefing(row["id"]) or self._briefing(), *_in_words(notes),
                *lead.shut(shown.every(secrets_in)), *lead.opened(may_read), *([rip.told(True, self._holds)] if rips else [])]),
            tools=Desk(self._store, project, self._conversation, self._leads.works, notes, self._make_now, self.look).tools(),
            limits=sessions.Limits(
                edits=False, never=(*lead.NEVER, *aliases(folder, lead.NEVER)), may_read=self._may_read(project),
                writes_in=None if with_folders([project])[0][0]["folders"] else folder, secrets_in=secrets_in,
                shut_in=tuple(map(Path, may_read)), shut_files=secrets.NAMES,
                shut_folders=(*secrets.NAMES, *secrets.FOLDERS, reading.GIT)),
        )
        if row["state"] != "starting":
            self._store.resume_session(row["id"])
        try:
            session = tool.resume(start, row["tool_id"]) if row["tool_id"] else tool.start(start)
        except sessions.NoSuchSession:
            self._store.record(row["id"], {"kind": "ended"})
            if not self._store.forget(row["id"]):
                self._begin_row(name)
            return  # and once more
        except Exception as error:
            self._store.record(row["id"], {"kind": "ended"})
            self._leads.leave_place(self)
            if isinstance(error, sessions.SignedOut):
                raise Trouble(SIGNED_OUT, str(error)) from error
            if isinstance(error, AeError) and tool.find() is None:
                raise Trouble(MISSING, str(error)) from error
            raise
        with self._lock:
            self._session, self._row, self._busy = session, row["id"], False
            self._open_for, self._doing, self._going, self._told_rips = frozenset(may_read), {}, set(), rips
            self._since, self._wanted, self._used = self._leads.clock(), False, False
        self._store.trouble_over(self._conversation)
        self._run(self._listen, session, row["id"])
        if self._closing:
            session.stop()

    def _begin_row(self, tool: str = "") -> Row:
        self._cut_off = False  # a new one has said nothing yet
        if not tool:
            chosen = settings.load_settings().tool
            tool = chosen if chosen in sessions.NAMES else USUAL
        return self._store.begin_session(self._conversation, tool, self._briefing())

    def _briefing(self) -> str:
        project, problem, open_tickets = self._project(), "", []
        try:
            open_tickets = [as_row(one) for one in tickets_of(project).open_tickets()]
        except AeError as error:
            problem = str(error)
        notes = str(settings.project_notes_path(project["settings"])) if project["settings"] else ""
        return lead.briefing(
            project["name"], self._store.decisions(project["id"]), open_tickets,
            self._store.messages(self._conversation, lead.LAST_MESSAGES), problem, notes,
            in_lines(self._store, project["id"]) if self._leads.works else None,
            (self._store.ripping(project["id"]) or {}).get("answered", ""),
            self._plans(project),
        )

    def _plans(self, project: Row) -> list[str]:
        """Each stream's plan in a line, the one changed last first."""
        states = {one["id"]: one["state"] for one in self._store.streams(project["id"])}
        return [f"- {lead.short(one['id'])} {one['content']['outcome'] or 'no outcome yet'} "
                f"({states.get(one['stream'], 'not agreed yet')})" for one in self._store.plans(project["id"])
                if states.get(one["stream"]) not in ("done", "dropped")]

    def _end_session(self) -> None:
        with self._lock:
            session = self._session
        if session:
            session.stop()
            with self._new:
                self._new.wait_for(lambda: self._session is not session, sessions.ENDS_WITHIN)

    def _take_place(self, project: Row) -> None:
        """A project's lead is here or in a terminal, never in both."""
        name = project["settings"]
        self._leads.leave_place(self)
        if not name:
            return
        if not self._leads.take_place(name, self):
            raise Trouble(ELSEWHERE, "This project's lead is being opened in a terminal.")
        other = agents.lead_of(name)
        if other and other.status != STOPPED:
            self._leads.leave_place(self)
            raise Trouble(ELSEWHERE, "This project's lead is open in a terminal. Close that one first.")

    # Its session.

    def _listen(self, session: sessions.Session, row: str) -> None:
        for event in session.events():
            try:
                with self._lock:
                    self._hear(session, row, event)
            except Exception as error:  # such as a full disk
                if not self._closing:
                    traceback.print_exc()
                    self._lose(session, row, error)
                return

    def _lose(self, session: sessions.Session, row: str, error: Exception) -> None:
        """Nobody hears this session any more, so it can't go on. The next message resumes it."""
        session.stop()
        with self._lock:
            self._session, self._row, self._busy, self._asks, self._asked = None, "", False, set(), {}
            self._passed.clear()
            self._unheard.clear()
            self._leads.leave_place(self)
            self._new.notify_all()
        try:
            self._store.record(row, {"kind": "ended"})
        finally:
            self._hold(CANT_START, f"Something went wrong in ae: {error}")

    def _hear(self, session: sessions.Session, row: str, event: sessions.Event) -> None:
        if isinstance(event, sessions.Asks) and self._stands(event):
            with suppress(sessions.Closed, sessions.Over):  # it was stopped just now
                session.answer(event.id, sessions.Answer(yes=True))
            return
        if isinstance(event, sessions.Asks) and (answer := self._ripped(event) or self._reads(event) or self._only_looks(event)):
            with suppress(sessions.Closed, sessions.Over):
                session.answer(event.id, answer)
            return
        told = event.as_data()
        if isinstance(event, sessions.Doing):
            self._going.add(event.id)
            if event.what in (sessions.READ, sessions.RUN, sessions.SEARCH):
                self._doing[event.id] = (event.what, event.about)
        elif isinstance(event, sessions.Did):
            if not self._busy:  # a helper that went on after the turn is over. First its time to tell, as `_step` can look at any moment
                self._since = self._leads.clock()
                self._reports_until = self._since + REPORTS
            self._going.discard(event.id)
            what, about = self._doing.pop(event.id, ("", ""))
            if about in self._in_there and not event.worked and rip.KEPT.search(event.output.replace(rip.FAILED, "")):
                self._came_back.add(about)
            kept = self._kept.pop(about, "") if reading.KEPT_SHUT in event.output else ""
            if self._open_for and not event.worked and REFUSED.search(event.output):  # by the rules that ae gave its tool
                kept = opened.shut_there(self._looks_in(sessions.Asks("", what=what, about="", text=about))[1], [*self._open_for])
            if kept and not event.worked:
                told.update(kept=kept, output=f"{reading.KEPT_SHUT}: {kept}")  # and not only that it failed
        if self._closing:  # so it's ae that stopped it, and nobody else
            if isinstance(event, sessions.TurnEnded) and event.how in (sessions.INTERRUPTED, sessions.FAILED):
                told.update(how=AE_STOPPED, why="")
            elif isinstance(event, sessions.Ended):
                told["why"] = ""
        if isinstance(event, sessions.TurnEnded):
            told["cut"] = self._spoke or self._goes_on
        if isinstance(event, sessions.Asks) and event.about == sessions.PERMISSION:
            told.update(pythons.offered(event, self._made_from))
            told["plainly"] = self._plainly(event)
            told["opens"] = self._can_open(event, told["plainly"])
            told["may_show"] = self._may_show(event, told["plainly"]) if told["plainly"] else ""
            if event.text in self._came_back and event.what == sessions.RUN and self._rips():
                told["note"] = " ".join(filter(None, (rip.CAME_BACK, told["note"])))
            self._asked[event.id] = event
        self._store.record(row, told)
        if isinstance(event, sessions.Asks):
            self._asks.add(event.id)
        elif isinstance(event, sessions.Settled):
            self._asks.discard(event.id)
            self._asked.pop(event.id, None)
        elif isinstance(event, sessions.TurnBegan):
            self._gave_back = False
            if not self._busy:  # by itself, such as when something it left running is over
                self._busy, self._spoke = True, False
        elif isinstance(event, sessions.Heard):
            told = self._passed.pop(event.id, None)
            self._unheard.pop(event.id, None)
            if told and not self._gave_back:  # or it was for a turn that came to nothing, and goes with what that was about
                self._has(told)
                self._told = Told(*(had + more for had, more in zip(self._told, told)))
        elif isinstance(event, (sessions.Saying, sessions.Said, sessions.Doing)):
            self._spoke = True
        elif isinstance(event, sessions.Did) and not self._busy:
            self.wake()
        elif isinstance(event, sessions.TurnEnded):
            self._busy, self._since, self._reports_until = False, self._leads.clock(), 0.0
            for id in self._passed:
                self._unheard.setdefault(id, self._since)
            if event.how in (sessions.LIMIT, sessions.SIGNED_OUT):
                if self._spoke:
                    self._cut_off = event.how == sessions.LIMIT
                else:
                    self._store.give_back(*self._told)
                    self._gave_back = True
                    self._cut_off = self._cut_off or self._goes_on
                self._held_until = UNTIL_ASKED
                if event.how == sessions.LIMIT:
                    self._held_until = event.until or self._leads.clock() + LIMIT_AGAIN
            elif event.how == sessions.FINISHED:
                self._store.trouble_over(self._conversation)
            self._told, self._goes_on = Told([], [], [], []), False
            self.wake()
            self._wake_works()
        elif isinstance(event, sessions.Ended):
            self._session, self._row, self._busy, self._asked = None, "", False, {}
            self._passed.clear()  # all of it still waits
            self._unheard.clear()
            self._leads.leave_place(self)
            self.wake()
            self._wake_works()

    def _stands(self, asks: sessions.Asks) -> bool:
        """The owner said yes to this one for good, in this project."""
        if (asks.about, asks.what) != (sessions.PERMISSION, sessions.RUN) or not asks.usual:
            return False
        made = self._store.decisions(self._project()["id"])
        return commands.stands(asks.text, decisions.standing_yeses(made), self._made_from)

    def _made_from(self, python: str) -> str | None:
        try:
            return pythons.made_from(self._folder(self._project()), python)
        except AeError:  # its folder is gone
            return None

    # While the owner lets her rip: see `ae.rules.rip`. It's asked of the store at each step, so off counts from the next.

    def _rips(self) -> bool:
        return self._store.ripping(self._project()["id"]) is not None

    def _ripped(self, asks: sessions.Asks) -> sessions.Answer | None:
        """ae's own answer while that's on. None if it's off, or if this is for the owner all the same."""
        does = {sessions.WEB: lambda asks: sessions.Answer(yes=True), sessions.READ: self._ripped_read,
                sessions.SEARCH: self._ripped_search, sessions.RUN: self._ripped_run}.get(asks.what)
        if asks.about != sessions.PERMISSION or does is None or not self._rips():
            return None
        try:
            answer = does(asks)
        except (AeError, OSError, RuntimeError, ValueError):  # it couldn't look
            answer = _no(rip.NOT_SURE)
        if answer.note in (rip.NOT_SURE, rip.NOT_HELD):
            if asks.text in self._came_back:
                return None  # it was told, and wants exactly this
            self._came_back.add(asks.text)
        return answer

    def _ripped_read(self, asks: sessions.Asks) -> sessions.Answer:
        path = self._really(asks.text)
        if name := opened.shut_anywhere(path, self._ours()):
            return self._stays_shut(asks, name)
        if asks.note:  # ae couldn't look whether it's one of the project's shut files
            return _no(rip.NOT_SURE)
        return sessions.Answer(yes=True, place=str(path))

    def _ripped_search(self, asks: sessions.Asks) -> sessions.Answer:
        where, ours = asks.where or ".", self._ours()
        start = plainly.before_globs(where)
        path = self._really(start or ".")
        if name := opened.shut_anywhere(path, ours):
            return self._stays_shut(asks, name)
        # In the project its session has looked, and says so in the note. Out there nothing leaves those files out.
        within = any(one in (path, *path.parents) for one in ours)
        if asks.note or ".." in where[len(start):] or not within and opened.has_secrets(str(path)):
            return _no(rip.searches_less(self._holds))
        return sessions.Answer(yes=True, place=str(path) if start == where else "")

    def _ripped_run(self, asks: sessions.Asks) -> sessions.Answer:
        if asks.usual and self._holds:
            if asks.text in self._came_back:
                return _no(rip.NOT_HELD)  # so it's for the owner
            if instead := rip.as_it_is(asks.text):
                return sessions.Answer(yes=True, instead=instead)
            self._held = self._held or held.Held()
            instead = self._held.command(asks.text, self._ours(), self._may_read(self._project()))
            self._in_there.add(asks.text)
            return sessions.Answer(yes=True, instead=instead)
        if asks.usual and rip.as_it_is(asks.text) == asks.text:
            return sessions.Answer(yes=True)
        looks, reads = self._looks_in(asks) if asks.usual or asks.where else (False, [])
        if not looks or asks.note or WINDOWS and plainly.reads_what_it_is_handed(asks.text):
            return _no(rip.NOT_HELD)
        for read in reads:
            if name := self._shut_to(read):
                return _no(rip.NOT_HELD) if name is True else self._stays_shut(asks, name)
        return sessions.Answer(yes=True)

    def _stays_shut(self, asks: sessions.Asks, name: str) -> sessions.Answer:
        self._kept[asks.text] = name
        return _no(f"{reading.KEPT_SHUT}: {name}")

    def _shut_to(self, read: plainly.Read) -> str | bool:
        """The name of what's shut in what this command reads, or whether it could be more than one. It has no sandbox."""
        if WINDOWS and not reading.is_alike_on_windows(read.word):  # before ae looks there, as it can be another computer
            return True
        ours, found = self._ours(), opened._places(read)
        if not found:
            return True
        for path in found:
            if name := opened.shut_anywhere(path.resolve(), ours):
                return name
            within = any(one in (path.resolve(), *path.resolve().parents) for one in ours)
            if not within and read.program not in plainly.NAMES_ONLY and path.is_dir() and opened.has_secrets(str(path)):
                return True
        return False

    def _ours(self) -> tuple[Path, ...]:
        project = self._project()
        return tuple(dict.fromkeys((self._folder(project), *self._folders(project))))

    def _really(self, named: str) -> Path:
        """Wherever that leads, from the folder it's in. Raises if ae can't tell, such as for another computer."""
        path = _real(named, str(self._folder(self._project())))
        if path is None:
            raise AeError("ae can't tell where that is.")
        return path

    def _opened(self, project: Row) -> list[str]:
        """The folders outside the project that the owner opened for it, and that are still what they were."""
        ours = [Path(one["path"]) for one in with_folders([project])[0][0]["folders"]]
        return [folder for folder in self._store.opened(project["id"]) if opened.may_open(folder, ours)]

    def _reads(self, asks: sessions.Asks) -> sessions.Answer | None:
        """ae's own answer to what it wants to read in a folder that the owner opened. None if that's for the owner."""
        folders = self._opened(self._project())
        if not folders or asks.about != sessions.PERMISSION or not asks.usual and not asks.where:
            return None
        held = folders
        if asks.what == sessions.SEARCH:  # or it would find what's in secret files too
            held = [one for one in folders if one in self._open_for or not opened.has_secrets(one)]
        may = opened.may_read(asks, held, [one["worktree"] for one in self._store.tasks()])
        if may.how == reading.YES:  # with a note it's about a shut file of the project, and that's for the owner
            return None if asks.note else sessions.Answer(yes=True, place=may.place)
        over, name = "", may.name
        if may.how == reading.ASK and asks.what in (sessions.RUN, sessions.SEARCH):
            looks, reads = self._looks_in(asks)
            if looks:
                over, name = opened.goes_over(reads, folders if asks.what == sessions.RUN else [one for one in folders if one not in held])
        if name:
            self._kept[asks.text] = name
            return sessions.Answer(yes=False, note=f"{reading.KEPT_SHUT}: {name}", from_ae=True)
        return sessions.Answer(yes=False, note=lead.not_like_this(over), from_ae=True) if over else None

    def _only_looks(self, asks: sessions.Asks) -> sessions.Answer | None:
        """ae's own yes to a command of which every part surely only looks, in the project. None if that's for the owner.

        Claude Code asks about many of those itself, such as joined ones on Windows. Nothing holds what a lead runs, so both
        rules have to be sure: each lets some through that the other doesn't. While the owner lets her rip, `_ripped` decides.
        """
        if (asks.about, asks.what) != (sessions.PERMISSION, sessions.RUN) or not asks.usual or not asks.begins or asks.note or self._rips():
            return None
        if not worker.needs_no_yes(worker.REVIEWER, asks.text) or HANDED.search(asks.text) or plainly.reads_what_it_is_handed(asks.text):
            return None
        try:
            told = plainly.command(asks.text, asks.begins, Places(self._ours()))
        except (AeError, OSError, RuntimeError, ValueError):  # it couldn't look
            return None
        return sessions.Answer(yes=True) if told["looks"] and not told["outside"] else None

    def _looks_in(self, asks: sessions.Asks) -> tuple[bool, list[plainly.Read]]:
        """Whether it surely only looks, and each place that it looks in."""
        project = self._project()
        at, reads = str(self._folder(project)), []
        if asks.what == sessions.RUN:
            told = plainly.command(asks.text, asks.where or at, Places((Path(at), *self._may_read(project))), reads)
            return told["looks"], reads
        named = asks.text if asks.what == sessions.READ else plainly.before_globs(asks.where) if asks.where else ""
        return True, [plainly.Read("", at, named)] if named else []

    def _may_show(self, asks: sessions.Asks, told: Row) -> str:
        """The open folder in which a yes to this could also show what ae keeps shut there. Empty if ae sees none."""
        if asks.what not in (sessions.RUN, sessions.SEARCH):
            return ""
        looks, reads = self._looks_in(asks)
        for folder in self._opened(self._project()):
            if asks.what == sessions.SEARCH and folder in self._open_for:
                continue  # the tool's own rules hold it
            if looks:  # in there it was refused if it could
                could = opened.goes_around(reads, folder)
            else:
                could = any(one in Path(folder).parents or Path(folder) in (one, *one.parents) for one in map(Path, told["outside"]))
            if could and opened.has_secrets(folder):
                return folder
        return ""

    def _opening(self, one: Row) -> sessions.Answer:
        """What it's told with the yes that opens a folder. What it asked for may go through all that's in there. So
        if something is to stay shut, it has to read there in another way."""
        about, folder = one["about"], one["about"]["opens"]
        asked = sessions.Asks(one["ask"], sessions.PERMISSION, about["what"], one["question"], where=about.get("where", ""))
        may = opened.may_read(asked, [folder])
        looks, reads = self._looks_in(asked)
        fine = about["what"] != sessions.SEARCH and looks and not opened.goes_over(reads, [folder])[0]
        if fine or not opened.has_secrets(folder):
            return sessions.Answer(yes=True, place=may.place)
        return sessions.Answer(yes=False, note=lead.not_like_this(folder), from_ae=True)

    def _can_open(self, asks: sessions.Asks, told: Row | None) -> str:
        """The one folder that this only looks in, for the owner to open for good. Empty if it isn't one of those."""
        if not told or not told["looks"] or len(told["outside"]) != 1 or told["more"] or not asks.usual or asks.where and asks.what == sessions.RUN:
            return ""
        project, folder = self._project(), told["outside"][0]
        ours = [Path(one["path"]) for one in with_folders([project])[0][0]["folders"]]
        is_open = any(Path(one) in (Path(folder), *Path(folder).parents) for one in self._opened(project))
        return folder if not is_open and not opened.shut_there(self._looks_in(asks)[1], [folder]) and opened.may_open(folder, ours) else ""

    def _plainly(self, asks: sessions.Asks) -> Row | None:
        """What it wants to do, in ae's words, for the question. They're a help, so the question comes without them too."""
        try:
            project = self._project()
            folder = str(self._folder(project))
            places = Places((Path(folder), *self._may_read(project)))
            if asks.what == sessions.RUN and (asks.usual or asks.where):  # neither is typed into a program that's running
                return plainly.command(asks.text, asks.where or folder, places)
            if asks.what == sessions.READ:
                return plainly.reading(asks.text, folder, places)
            if asks.what == sessions.SEARCH:
                return plainly.searching(asks.text, asks.where, folder, places)
        except Exception:  # such as a folder that has just gone
            if not self._closing:
                traceback.print_exc()
        return None

    # Where it works.

    def _project(self) -> Row:
        return self._store.project_of(self._conversation)

    def _folder(self, project: Row) -> Path:
        """Its first folder. One without any works in a folder that ae keeps for it."""
        found = with_folders([project])[0][0]["folders"]
        if found:
            there = [Path(one["path"]) for one in found if one["there"]]
            if not there:
                raise Trouble(NO_FOLDER, f"The folder {found[0]['path']} isn't there.")
            return there[0]
        own = settings.data_dir() / "service" / "places" / project["id"]
        own.mkdir(parents=True, exist_ok=True, mode=0o700)
        return own

    def _may_read(self, project: Row) -> tuple[Path, ...]:
        folders = self._folders(project)
        return (*folders, settings.project_notes_path(project["settings"])) if project["settings"] else folders

    def _folders(self, project: Row) -> tuple[Path, ...]:
        return tuple(Path(one["path"]) for one in with_folders([project])[0][0]["folders"])

    def _trust(self, folder: Path, project: Row) -> bool | None:
        if not with_folders([project])[0][0]["folders"]:
            return True  # nobody else puts anything in there
        return decisions.trusted(self._store.decisions(project["id"])).get(str(folder))

    def _trust_is_asked(self) -> bool:
        made = self._store.decisions(self._project()["id"])
        return any(one["kind"] == decisions.TRUST and one["state"] == "open" for one in made)

    def _ask_trust(self, folder: Path) -> None:
        if not self._trust_is_asked():
            self._store.ask(
                self._conversation, "Do you trust this folder?", kind=decisions.TRUST,
                about={"folders": [str(folder)]},
                options=[{"id": decisions.YES, "label": "Yes, I trust it"},
                         {"id": decisions.NO, "label": "No, don't start a lead here"}],
            )


def _is_finished(decision: Row) -> bool:
    """Whether there's nothing that ae still has to make of the owner's answer, so that the lead can be told of it."""
    if decision["kind"] == decisions.TICKETS:
        return making.is_finished(decision)
    return decision["kind"] != decisions.PLAN or planning.is_finished(decision)


def _no(why: str) -> sessions.Answer:
    """ae's own no. Codex gets the reason as a message, so it has to say that it's not the owner's."""
    return sessions.Answer(yes=False, note=why, from_ae=True)


def _ids(*rows: Sequence[Row]) -> Told:
    return Told(*([one["id"] for one in some] for some in rows))


def _in_words(notes: Notes) -> list[str]:
    """The project's notes as they are now, for each time that a lead is opened. So it needn't look them up."""
    try:
        there = notes.read()
    except OSError as error:
        return [lead.notes("", str(notes.path), str(error))]
    return [] if there is None else [lead.notes(there, str(notes.path))]


class Places:
    """Where what a command names really is, for `ae.rules.plainly`. It only looks at what's there, and opens nothing."""

    MOST = 200  # of what `*` stands for

    def __init__(self, ours: Sequence[Path]) -> None:
        self._ours = [_real(str(one)) or one for one in ours]

    def goes_to(self, at: str, word: str) -> str:
        """By its name, as a shell does: from a link it goes back to where the link is."""
        if _real(word, at) is None or WINDOWS and not reading.is_alike_on_windows(word):
            return ""
        named = os.path.normpath(os.path.join(at, os.path.expanduser(word)))
        return named if _is_folder(Path(named)) else ""

    def outside(self, at: str, word: str) -> plainly.Found:
        if not plainly.GLOB.search(word):
            one = self._one(at, word)
            return plainly.Found([one] if one else [])
        first = self._one(at, plainly.before_globs(word))
        folders, sure = [first] if first else [], False
        with suppress(OSError, RuntimeError, ValueError):
            if not word.startswith(("//", "\\\\")):
                home, rest = (os.path.expanduser("~"), word[2:]) if word.startswith("~/") else (at, word)
                there = list(islice(glob.iglob(os.path.join(glob.escape(home), rest)), self.MOST + 1))
                sure = len(there) <= self.MOST
                folders += filter(None, (self._one(at, one) for one in there[: self.MOST]))
        return plainly.Found(list(dict.fromkeys(folders)), sure)

    def _one(self, at: str, word: str) -> str:
        path = _real(word, at)
        if path is None:
            return word
        if any(path == one or one in path.parents for one in self._ours):
            return ""
        return str(path if _is_folder(path) else path.parent)


def _real(word: str, at: str = "") -> Path | None:
    """Wherever a link leads. None for what ae doesn't look for, such as another computer."""
    if word.startswith(("//", "\\\\")):
        return None
    try:
        return Path(at, Path(word).expanduser()).resolve()
    except (OSError, RuntimeError, ValueError):
        return None


def _is_folder(path: Path) -> bool:
    try:
        return path.is_dir()
    except (OSError, ValueError):
        return False


def as_answer(answers: list[Row]) -> sessions.Answer:
    first = answers[0]
    if first["kind"] == decisions.PERMISSION:
        return sessions.Answer(yes=first["choices"] != [decisions.NO], note=first["words"])
    labels = {one["question"]: {o["id"]: o["label"] for o in one["options"]} for one in answers}
    return sessions.Answer(choices={
        one["question"]: [
            *(labels[one["question"]][choice] for choice in one["choices"] or ()),
            *filter(None, [one["words"].strip()]),
        ]
        for one in answers
    })
