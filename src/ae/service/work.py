"""Keeps pieces of work moving, from the owner's yes to the merge, also while no page is open.

`ae.rules.workflow` says what comes next, from the records alone. This does it: it starts the agents
with `workers`, and `merging` looks, checks and merges. Each thing is on record before it begins and
once it's over. So if ae is killed, it goes on from the records, and looks at what's there first.

A few go on at once. Each has a `Lane`: a thread, an agent and checks of its own, so that nothing done to one
touches another. One place, `Works._decide`, says which of them may go on, by `ae.rules.going`.

`Team` is what the service gets: the leads and this, each with their own conversations.
"""

from __future__ import annotations

import threading
import time
import traceback
from contextlib import AbstractContextManager, contextmanager, nullcontext, suppress
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator, Mapping, Sequence

from ae import sessions, settings, tickets, tools
from ae.errors import AeError, NotBuilt
from ae.rules import commands, decisions, fixing, going, reviewers, rip, streams, switch, worker, workflow
from ae.service import Runner, app_of, building, changed, checks, copies, designs, looking, pythons, workers
from ae.service import reviewed
from ae.service.desk import tickets_of, usual_choice
from ae.service.leads import AE_STOPPED, LIMIT_AGAIN, Leads, as_answer
from ae.service.merging import NEEDS_REVIEW, MainNow, Merging
from ae.service.oneline import OneLine
from ae.service.fixing import Fixes
from ae.service.pictures import Practice, Takes
from ae.service.reading import Readings
from ae.service.store import Store, _now
from ae.service.times import FAILED, FINISHED, LIMIT, OTHER_WORK, timed
from ae.service.trying import Trials

Row = dict[str, Any]

TICKET_AGAIN = 15 * 60  # seconds, after a ticket couldn't be changed
MAIN_AGAIN = 10 * 60  # seconds, before ae looks again whether main is still broken
NUMBER_AGAIN = 2.0  # seconds. While work waits for a place, the owner may have changed how many there are
BLOCKED_AGAIN = 30.0  # seconds. The owner may have closed a ticket that work waits for, or unlinked it
YOU_STOPPED_IT = going.STOPPED_BY_OWNER
OPEN, ANSWERED = "open", "answered"
ALL = ""  # instead of one piece of work
NOT_BY_ITSELF = sessions.Answer(yes=False, note=rip.NOT_BY_ITSELF, from_ae=True)


def _still_open(tracker: tickets.Store, blockers: Iterable[str]) -> tuple[str, ...]:
    """Those of the tickets that aren't done or dropped. One that can't be read holds too, until it can."""
    found = []
    for one in blockers:
        try:
            if tracker.glance(one).status in tickets.CLOSED:
                continue
        except AeError:
            pass
        found.append(one)
    return tuple(found)


class Lane:
    """One piece of work as it goes on. What `Works` has of it that isn't on record."""

    def __init__(self, task: str) -> None:
        self.task = task
        self.acting = threading.RLock()  # held for one step, or for one thing that the owner wants
        self.halt = threading.Event()  # ends a step that takes long
        self.wanted = 0  # things that the owner wants, and that come before the next step
        self.thread: threading.Thread | None = None  # while it does what can be done
        self.again = False  # something happened since that began
        self.agent: Agent | None = None
        self.beside: Beside | None = None  # the checks, while a reviewer reads
        self.doing = ""  # what ae does itself, in words
        self.ready_at = 0.0  # when a limit is over
        self.note_at = 0.0  # when to try its ticket again, after a line couldn't be added
        self.ticket_at = 0.0  # when to try its ticket again
        self.main_at = 0.0  # when to look again whether main is still broken
        self.review_at = 0.0  # when to look again whether somebody has reviewed it on GitHub
        self.review = ""  # and what it waits for until then, in words
        self.could_not = ""  # what it's held for, if ae itself couldn't go on
        self.touches: str | None = None  # what its ticket says that it changes, once that was needed
        self.blocked: tuple[str, ...] = ()  # the tickets that its own is blocked by and that weren't done, read with that
        self.blocked_at = 0.0  # when to look again whether they are
        # Only `Works._deciding` changes these.
        self.in_step = False  # it's at a step that needs a place
        self.has_place = False
        self.turn: going.Turn | None = None
        self.tests: Row | None = None  # whose checks its own wait for
        self.limited = False
        self.cut = False  # the owner stopped it at once
        self.paused = ""  # why ae begins nothing new in it just now, if it's paused and would
        self.flow = ""  # or if its flow isn't at a step that allows what's next
        self.told: Row | None = None  # what's on record of why it waits
        self.waits: tuple[str, str] | None = None  # what else than the owner it waits for, and that time's id


class Works:
    """All pieces of work. A few go on at once, each in its own lane, and the others wait.

    Locks are taken in this order: a lane's `acting`, then those of `merging`, then `_deciding`, then `_new` or
    an agent's `sending`, then the store's. Nobody ever has two lanes.
    """

    def __init__(
        self,
        store: Store,
        tool: Callable[[str], sessions.SessionTool] = sessions.get,
        clock: Callable[[], float] = time.time,
        runs: bool = True,
        tried: Callable[[Row], None] = lambda yes: None,
        tries: bool = True,
        happened: Callable[[str], None] = lambda conversation: None,
    ) -> None:
        """Without `runs`, it only goes on when `go_on` is called. `tried` hears what came of a project's
        checks, once they were tried. Without `tries` they aren't. `happened` hears in which conversation there's
        news of the work for the lead, maybe more than once."""
        self.out: dict[str, tuple[float, bool]] = {}
        self.store, self.tool, self.clock = store, tool, clock
        self.merging = Merging(store, lambda line: None)
        self.merging.waits = self._waits_for_tests
        self._new = threading.Condition()  # for the lanes there are, their agents, and what's next here
        self._lanes: dict[str, Lane] = {}
        self._woken, self._closing = {ALL}, False  # work that something happened to
        self._sorting = False  # while what was woken is being sent out
        self._deciding = threading.RLock()  # held while it's decided who goes on
        self._tidied: set[str] = set()  # tried since ae started
        self._sweeping, self._swept = threading.Lock(), False
        self._looked = _now()  # at what waits
        self._most = 0  # how many places there were then
        self._thread = threading.Thread(target=self._work, daemon=True)
        self._tried, self._happened = tried, happened
        self.trials = Trials(store, self.merging, self._have_been_tried, tries)
        self.readings = Readings(store, tool, clock, self.merging._git_of, self.wake)
        self.takes = Takes(store, self.wake)
        self.practice = Practice(store, self.merging._git_of, self.wake, self.takes.sweep_once)
        self.fixes = Fixes(store, tool)
        self.oneline = OneLine(store, tool, clock)
        if runs:
            self._thread.start()

    def _lane(self, task: str) -> Lane:
        with self._new:
            if task not in self._lanes:
                self._lanes[task] = Lane(task)
                if self._closing:
                    self._lanes[task].halt.set()
            return self._lanes[task]

    def _all_lanes(self) -> list[Lane]:
        with self._new:
            return list(self._lanes.values())

    def _merging(self, lane: Lane) -> Merging:
        """For this work only: it says there what it does, and is stopped with it."""
        def tell(line: str) -> None:
            lane.doing = line
        return self.merging.for_one(tell, lane.halt)

    # What others ask of it.

    def file_fix(self, flow: str, text: str) -> None:
        """The owner's press: make the fix's ticket, with exactly this text."""
        try:
            self.fixes.file(flow, text)
        finally:
            self.wake()  # also when the ticket was made only in part


    def wake(self, task: str = ALL) -> None:
        """Something happened to this work, or maybe to any."""
        with self._new:
            self._woken.add(task)
            self._new.notify_all()

    def said(self, conversation: str) -> None:
        """The owner said something to a worker. If it isn't at work, whoever goes on with it is told."""
        agent = self._agent_in(conversation)
        if agent:
            agent.pass_on()
        self.wake(agent.task if agent else ALL)

    def answered(self, decision: Row) -> None:
        """Its agent has the answer at once, if there's a place for it to go on. Otherwise once there is."""
        agent = self._agent_in(decision["conversation"])
        if agent and decision["session"]:
            turn, _ = self._decide(self._lane(agent.task))
            if turn and turn.goes:
                agent.hand_over()
        self.wake(agent.task if agent else decision["task"] or ALL)

    def take_back(self, entry: str) -> Row:
        agent = self._agent_in(self.store.conversation_of(entry))
        with agent.sending if agent else nullcontext():  # not while it's being sent
            if agent and entry in agent.sent:
                raise AeError("The agent has that message already.")
            return self.store.take_back(entry)

    def task_of(self, conversation: str) -> str:
        """The work that a worker's conversation belongs to."""
        return self.store.attempt(self.store.attempt_of(conversation) or "")["task"]

    def hold(self, task: str, why: str = YOU_STOPPED_IT) -> None:
        """Stop what goes on in it, and begin nothing new until the owner says so. Its files stay."""
        self.store.hold(task, why)
        with self._instead(task) as lane:
            self._stop_agent(lane, why)

    def pause(self, task: str = "", stream: str = "", now: bool = False) -> None:
        """Nothing new begins in that piece of work, or in all of that stream's, until the owner's Continue. What's at
        work finishes its step, and that's kept; with `now` it's cut off instead, and that step is done again later. With
        neither named it's all work, in every project."""
        _one_at_most(task, stream)
        if task:
            self.store.pause(task)
        elif not stream:
            self.store.stop_all()
        elif self.store.stream(stream)["state"] != streams.PAUSED:
            if self.store.stream(stream)["state"] != streams.UNDER_WAY:
                raise AeError("Only a stream that's under way can be paused.")
            self.store.change_stream(stream, state=streams.PAUSED)
        self.wake()
        if now and not task and not stream:
            self.readings.stop_all()
            self.takes.stop_all()
        if now:
            _at_once(self._cut_off, [one.task for one in self._all_lanes() if self.store.why_paused(one.task)])

    def _cut_off(self, task: str) -> None:
        with self._instead(task) as lane:
            lane.cut = True  # so that no checks run either
            self._stop_agent(lane, self.store.why_paused(task))

    def resume(self, task: str = "", stream: str = "") -> None:
        """Their Continue. It ends only the pause that's named: a piece of work, its stream and all work each have one."""
        _one_at_most(task, stream)
        if task:
            self.store.resume(task)
        elif not stream:
            self.store.stop_all(False)
            self.trials.go_on()
        elif self.store.stream(stream)["state"] == streams.PAUSED:
            self.store.change_stream(stream, state=streams.UNDER_WAY)
        for lane in self._all_lanes():
            lane.cut = lane.cut and bool(self.store.why_paused(lane.task))
        self.wake()

    def running(self) -> bool:
        """Whether anything is at work, so that ending ae now would cut it off. An agent that waits for the owner's
        answer isn't."""
        with self._new:
            if self._sorting or self._woken and self._thread.is_alive():
                return True
            lanes = list(self._lanes.values())
            if any(lane.thread or lane.beside or lane.in_step for lane in lanes):
                return True
            agents = [lane.agent for lane in lanes if lane.agent]
        return (self.trials.running() or bool(self.readings.going()) or bool(self.takes.going())
                or any(agent.asks() != OPEN for agent in agents))

    def silent(self) -> dict[str, float]:
        """See `ae.service.Runner`. One that waits for the owner's answer has nothing to say."""
        with self._new:
            agents = [lane.agent for lane in self._lanes.values() if lane.agent]
        return {one.task: max(0.0, self.clock() - one.heard) for one in agents if one.asks() != OPEN}

    def _must_be_on(self, task: str) -> None:
        if workflow.is_off(self.store.work(task)):
            raise AeError(workflow.OFF_HERE)

    def carry_on(self, task: str) -> None:
        self._must_be_on(task)
        with self._instead(task) as lane:
            self._must_be_on(task)  # still, as this may have waited while it was switched off
            self._carry_on(lane)

    def drop(self, task: str, why: str = "") -> None:
        """It won't be done. Its worktree and its branch stay."""
        if self.store.work(task).going or self.store.work(task).task["base"]:
            self.hold(task)
        with self._instead(task) as lane:
            self._drop(lane, why or "You stopped it.")

    def drop_designs(self, set: str) -> None:
        """The owner's own press, at any version: nothing comes of the idea. All the designs stay."""
        its = self.store.designs(set)
        self._drop_idea(its["conversation"], its["name"])

    def drop_named(self, conversation: str, name: str, said: str) -> None:
        """The same by the lead, on these words of the owner's."""
        self.store.why_not_drop_on(conversation, name, said)  # before anyone is stopped for it
        self._drop_idea(conversation, name, said)

    def _drop_idea(self, conversation: str, name: str, said: str | None = None) -> None:
        task = self.store.designer_at(conversation, name)
        if task is None:
            return self.store.drop_idea(conversation, name, said)
        with self._instead(task) as lane:  # nothing of it begins meanwhile, and if ae ends in here, it goes on afterwards
            self._stop_agent(lane, "The idea was dropped.")
            self.store.drop_idea(conversation, name, said)
        return None

    def take_up(self, set: str) -> None:
        """The owner wants the idea back after all, from beside these designs or from the archive."""
        self.store.take_up(set)
        self.wake()

    def pick_up(self, entry: str) -> None:
        self.store.pick_up(entry)
        self.wake()

    def switched_on(self, decision: Row) -> None:
        """The owner said yes to building in a project. Its checks are tried first."""
        self.trials.begin(decision["id"])
        self.wake()

    def switch_off(self, project: str) -> None:
        """Nothing of any work there goes on, and what goes on now is stopped. All that's there stays, and once
        it's on again it goes on from there."""
        self.store.switch_off(project)  # first, so that nothing begins meanwhile
        self.trials.tell_to_stop(project)  # before the rest, which can have to wait for what ae does elsewhere
        # All at once, so that no agent goes on while another work is at something that can't be cut short.
        _at_once(self._stop_as_it_is_off, [one["id"] for one in self.store.tasks(project) if one["state"] not in (workflow.DONE, workflow.DROPPED)])
        self.trials.stop(project)  # last, as it waits until they have
        self.wake()  # a practice copy of its app is stopped too

    def _stop_as_it_is_off(self, task: str) -> None:
        with self._instead(task) as lane:
            self._stop_agent(lane, switch.OFF_AGAIN)

    def _have_been_tried(self, yes: Row) -> None:
        self.wake()
        self._tried(yes)

    def change(
        self, task: str, *, title: str | None = None, agreed: Row | None = None,
        agents: Mapping[str, Mapping[str, str]] | None = None,
    ) -> Row:
        """Propose it anew. What goes on in it is stopped, and the owner is asked again."""
        self._must_be_on(task)
        if workflow.is_design(self.store.work(task).task):
            raise AeError(workflow.DESIGNS_STAY)
        with self._instead(task) as lane:
            self._must_be_on(task)
            self._stop_agent(lane, "What was approved changed.")
            self._look_if_needed(lane)
            changed = self.store.change(task, title=title, agreed=agreed, agents=agents)
            self.merging.put_away(task)
            lane.could_not, lane.ready_at, lane.touches = "", 0, None
            self._ask_to_start(task)
            return changed

    def _ask_to_start(self, task: str) -> None:
        """If that isn't approved or asked already. After an answer that was no yes, it's asked again."""
        work = self.store.work(task)
        if not workflow.why_not_ask(work, decisions.WORK):
            self._ask_for_a_yes(work)

    def _ask_for_a_yes(self, work: workflow.Work) -> Row:
        """What they said to an agent that never heard it, or wanted before a merge, doesn't count for the work
        as it's proposed now. So the question has it, or it would be gone without a word."""
        yes = [
            one["answered"] for one in work.decisions
            if one["kind"] == decisions.WORK and one["choices"] == [decisions.YES]
        ]
        now = [one["id"] for one in work.stages]
        said = [
            one for each in work.attempts if each["role"] != workflow.AE and each["stage"] not in now
            for one in self.store.waiting(self.store.talk_of(each["id"])["id"]) if one["made"] >= max(yes, default="")
        ]
        began = max((one["began"] for one in work.attempts
                     if one["role"] != workflow.AE and self.store.has_worked(one["id"])), default="")
        said += [
            {"text": one["words"]} for one in work.decisions
            if one["kind"] == decisions.MERGE and one["words"] and one["answered"] >= max([began, *yes])
        ]
        return self.store.ask_about(work.task["id"], decisions.WORK, also=_unheard(said))

    def files(self, task: str, stage: str = "", since: str = "") -> Row:
        """What changed: at one stage, or in all of the work as a reviewer sees it. At a stage that isn't
        over it's what is there now, and so it is for all of it while a builder is at work. With `since`, a commit that the owner was asked to merge, it's what
        this work changed after that."""
        work = self.store.work(task)
        if since:
            if stage or since not in going.asked_to_merge(work):
                raise AeError("You weren't asked about that commit.")
            return changed.apart(self.merging._main(work.task), since, work.sha, going._main_of(work))
        now = work.stage
        if not stage and now and now["plan"]["role"] == worker.BUILDER and going.is_changing(work, now["name"]):
            tree = self.merging._tree(work)
            return changed.all_so_far(tree.main, tree.folder, going._main_of(work))
        if going.is_changing(work, stage):
            tree = self.merging._tree(work)
            return changed.so_far(tree.main, tree.folder, work.tried[0]["sha"])
        since, to = going.span(work, stage)
        if since == to:
            return {"since": since, "to": to, "files": [], "more": 0}
        return changed.between(self.merging._main(work.task), since, to)

    def closing(self) -> None:
        with self._new:
            self._closing = True
            self._new.notify_all()
            lanes = list(self._lanes.values())
            for lane in lanes:
                lane.halt.set()
        self.trials.closing()
        self.readings.closing()
        self.takes.closing()
        self.practice.closing()
        self.merging.stop.set()
        for lane in lanes:
            beside = lane.beside  # once, as it can be over any moment
            if beside:
                beside.stop()

    def join(self) -> None:
        if self._thread.ident:
            self._thread.join()
        for lane in self._all_lanes():
            thread = lane.thread
            if thread:
                thread.join()
        # All at once, as an agent can take a while to end.
        _at_once(lambda lane: self._stop_agent(lane, AE_STOPPED), [one for one in self._all_lanes() if one.agent or one.beside])
        self.trials.join()
        self.readings.join()
        self.takes.join()
        self.practice.join()
        for lane in self._all_lanes():
            if lane.waits:
                self.store.over(lane.waits[1], AE_STOPPED)
                lane.waits = None

    def close(self) -> None:
        self.closing()
        self.join()

    # Its own threads: one that sends out the lanes, and one of each lane that has something to do.

    def _work(self) -> None:
        while True:
            with self._new:
                if not self._woken and not self._closing:
                    self._new.wait(self._patience())  # also ends once there's another time to wait for
                if self._closing:
                    return
                woken, self._woken = self._woken | self._due(), set()
                self._sorting = bool(woken)
            if not woken and self._waits_for_a_place() and _most_at_once() != self._most:
                woken = {ALL}
            if not woken:
                continue
            try:
                self.readings.look()
                self.takes.look()
                if any([self.fixes.look(), self.oneline.look()]):
                    woken = {ALL}
                self.practice.look()  # after the flows have moved
                for task in self._to_see_to() if ALL in woken else woken:
                    self._send(self._lane(task))
            except Exception:  # such as a full disk. It tries again when something happens
                traceback.print_exc()
            finally:
                self._sorting = False

    def _patience(self) -> float | None:
        waits = [at - self.clock() for lane in self._all_lanes() for at in (lane.ready_at, lane.ticket_at, lane.main_at, lane.note_at, lane.review_at, lane.blocked_at) if at]
        waits += [at - self.clock() for at in self.readings.waits()]
        waits += self.oneline.waits()
        waits += [NUMBER_AGAIN] if self._waits_for_a_place() else []
        return max(0.05, min(waits)) if waits else None

    def _waits_for_a_place(self) -> bool:
        turns = [lane.turn for lane in self._all_lanes()]
        return any(turn and not turn.goes and turn.what == going.PLACE for turn in turns)

    def _due(self) -> set[str]:
        """Work that waited for a time which has come. That needs no other reminder."""
        found = set()
        for lane in self._all_lanes():
            for kept in ("ready_at", "ticket_at", "main_at", "note_at", "review_at", "blocked_at"):
                if 0 < getattr(lane, kept) <= self.clock():
                    setattr(lane, kept, 0)
                    found.add(lane.task)
        return found | ({ALL} if self.readings.due() or self.oneline.due() else set())

    def _to_see_to(self) -> list[str]:
        """All that isn't over, or has something left to do after that."""
        unnoted = self.store.unnoted()
        return [one["id"] for one in self.store.tasks() if one["id"] in unnoted or one["state"] != workflow.DROPPED and (
            one["state"] != workflow.DONE or one["tidied"] not in workflow.TIDIED
            or one["ticket_is"] != going.DONE and not workflow.is_design(one))]

    def _send(self, lane: Lane) -> None:
        with self._new:
            lane.again = True
            if lane.thread is None and not self._closing:
                lane.thread = threading.Thread(target=self._go, args=(lane,), daemon=True)
                lane.thread.start()

    def _go(self, lane: Lane) -> None:
        """Do all that can be done for it now."""
        while True:
            with self._new:
                if not lane.again or self._closing:
                    lane.thread = None
                    return
                lane.again = False
            try:
                while self._one_thing(lane):
                    self.practice.look()  # such as main brought in, so that it's another commit that would merge
                self.practice.look()
            except Exception:  # such as a full disk. It tries again when something happens
                if not self._closing:
                    traceback.print_exc()

    def go_on(self) -> None:
        """Do all that can be done now, one thing of each at a time."""
        self._due()
        self.readings.look()
        self.takes.look()
        self.fixes.look()
        self.oneline.look()
        while any([self._one_thing(self._lane(task)) for task in self._to_see_to()]):
            pass
        self.practice.look()

    def _one_thing(self, lane: Lane) -> bool:
        """Whether there may be more."""
        with self._new:
            self._new.wait_for(lambda: not lane.wanted or self._closing)
            if self._closing:
                return False
        with lane.acting:
            more = self._something(lane)
        self._tell_the_lead(lane.task)
        return more

    def _tell_the_lead(self, task: str) -> None:
        """What's new is on record already, so if this goes wrong the lead gets it with what's next."""
        try:
            talk = self.store.work(task).task["conversation"]
            if self.store.news(talk):
                self._happened(talk)
        except AeError:
            pass  # ae is stopping

    @contextmanager
    def _instead(self, task: str) -> Iterator[Lane]:
        """What the owner wants comes first. A step of this work that takes long is stopped for it, and done again."""
        lane = self._lane(task)
        with self._new:
            lane.wanted += 1
            lane.halt.set()
        try:
            with lane.acting:
                yield lane
                lane.doing = ""
        finally:
            with self._new:
                lane.wanted -= 1
                if not lane.wanted and not self._closing:
                    lane.halt.clear()
                self._new.notify_all()
            self.wake(task)

    # Who goes on.

    def _decide(self, lane: Lane, begins: bool = False) -> tuple[going.Turn | None, workflow.Work | None]:
        """The only place that says so, for all of them at once. Gives what goes for this one, or None if it needs no
        place, and its work as it was then. With `begins`, it's at a step from now on, if it may be."""
        with self._deciding:
            works = {one["id"]: self.store.work(one["id"]) for one in self.store.tasks()
                     if one["state"] not in (workflow.DONE, workflow.DROPPED)}
            lanes = {task: self._lane(task) for task in works}
            for one in self._all_lanes():
                one.limited = one.task in works and self._at_limit(one, works[one.task])
                one.paused = self._held_back(one, works[one.task]) if one.task in works else ""
                one.flow = _waits_for_flow(works[one.task]) if one.task in works else ""
                # A plan that's made again can change a ticket's order, so what was read of it is read once more.
                if one.flow and not going.has_begun(works[one.task]):
                    one.touches, one.blocked, one.blocked_at = None, (), 0.0
            self._most = _most_at_once()
            agents = {task: one.agent for task, one in lanes.items()}  # once, as each can be gone any moment
            turns = going.turns(
                works.values(), self._most,
                busy={task for task, one in lanes.items() if self._is_busy(one, works[task])},
                holds={task for task, one in lanes.items() if one.has_place},
                rests={task for task, one in lanes.items() if self._rests(one, works[task])},
                answered={task for task, agent in agents.items() if agent and agent.asks() == ANSWERED},
                touches={task: one.touches or "" for task, one in lanes.items()},
                blocked={task: one.blocked for task, one in lanes.items()},
            )
            for one in self._all_lanes():
                had, one.turn = one.has_place, turns.get(one.task)
                one.has_place = bool(one.turn and one.turn.goes)
                if one.has_place and not had and one is not lane:
                    self.wake(one.task)
                self._say_why(one)
            try:
                self._keep_waits(works)
                self._looked = _now()
            except Exception as error:  # nothing here depends on it
                self.store.cannot_time(error)
            if begins:
                lane.in_step = lane.has_place
            return lane.turn, works.get(lane.task)

    def _is_busy(self, lane: Lane, work: workflow.Work) -> bool:
        """An agent counts until its try is over on record. It's there for a moment longer, and if it had given its
        place away while it asked, what comes next mustn't go on by that."""
        with self._new:
            agent, beside = lane.agent, lane.beside
        at_it = agent and work.going and work.going["id"] == agent.attempt
        return lane.in_step or bool(beside) or bool(at_it and not agent.asks())

    def _rests(self, lane: Lane, work: workflow.Work) -> bool:
        """It can't go on by itself, though the records don't say so."""
        with self._new:
            agent = lane.agent
        if agent:
            return agent.asks() == OPEN
        could_not = work.task["held"] and work.task["held"] == lane.could_not and not work.going
        return lane.limited or bool(could_not) or bool(lane.paused) or self.clock() < lane.review_at

    def _held_back(self, lane: Lane, work: workflow.Work) -> str:
        """Why ae begins nothing in it, as it's paused and would otherwise. Empty if it isn't, or if what's next only
        keeps what a step gave: its report is read and its stage is finished all the same."""
        paused = self.store.why_paused(work.task["id"])
        if not paused:
            return ""
        now = workflow.next_step(work).do
        begins = now in (workflow.PLACE, workflow.START, workflow.ADD_ROUND) or (
            now == workflow.ASK and workflow.approved(work)) or (
            now == workflow.CHECK and (work.stage["plan"]["role"] == workflow.AE  # the last look before a merge
                                       or lane.cut or paused == going.ALL_STOPPED))  # all work: no new checks
        return paused if begins else ""

    def how_they_go(self, tasks: Sequence[str]) -> dict[str, str]:
        """Of work that was approved just now: whether each begins, or what it waits for, in words. Then it goes on."""
        found = {}
        for task in tasks:
            self._know_touches(self._lane(task), self.store.work(task))
        for task in tasks:
            turn, work = self._decide(self._lane(task))
            if turn is None:
                now = workflow.next_step(work) if work else None
                why = self._lane(task).paused or (now.why if now else "")
                found[task] = f"It waits: {why}" if why else ""
            else:
                found[task] = "It begins now." if turn.goes else turn.words
        self.wake()
        return found

    def _at_limit(self, lane: Lane, work: workflow.Work) -> bool:
        return (workflow.next_step(work).do == workflow.START and self.clock() < lane.ready_at
                and (workflow.at_limit(work) or _by(work).get("waits", False)))

    def _out(self) -> dict[str, tuple[float, bool]]:
        """The AI tools that are out of usage: until when, and whether that time was given."""
        now = self.clock()
        return {tool: its for tool, its in list(self.out.items()) if its[0] > now}

    def _who_reviews(self, lane: Lane, work: workflow.Work) -> None:
        """Before a review begins, say who does it, by the owner's order and by who is out of usage."""
        if not work.stage or work.stage["plan"]["role"] != workflow.REVIEWER:
            return
        do, plan, by, out = workflow.next_step(work).do, work.stage["plan"], _by(work), self._out()
        if do == workflow.RUNNING and by.get("why") == "limit" and not by.get("back") and by["of"] not in out:
            self.store.review_by(lane.task, work.stage["id"], {**plan, "by": {**by, "back": True}})
        elif do == workflow.RUNNING and by.get("why") == "limit" and not by.get("back"):
            lane.ready_at = by.get("until") or 0  # so that it's said as soon as the first one is back
        if do not in (workflow.START, workflow.RUNNING) and not by.get("erred") and workflow.second_failed(work):
            self.store.review_by(lane.task, work.stage["id"], {**plan, "by": {**by, "erred": True}})
            full, first = reviewers.NAMES[plan["tool"]][0], reviewers.NAMES[by["of"]][0]
            self._say_on_ticket(work, f"{work.stage['name'].capitalize()} by {full}, not {first}: {first}'s usage limit was "
                                      "reached. It stopped on an error before it gave a review.")
        if do != workflow.START or self.tool(plan["tool"]).find() is None:  # one that's gone is said, never swapped
            return
        saved = settings.load_settings()
        order = [name for name in saved.reviewers.split(",") if self.tool(name).find() is not None]
        if plan.get("named"):
            order = [plan["tool"], *[name for name in order if name != plan["tool"]]]
        if not order:
            return
        asked = plan.get("asked") or (plan["tool"] if plan.get("chosen") else "")
        begun = work.last and by.get("why") == "limit" and work.last["how"] != workflow.LIMIT
        pick = reviewers.who(
            order, {name: until for name, (until, _) in out.items()}, asked=asked,
            begun=work.last["tool"] if begun else "", risky=_level(work) == tickets.RISKY,
            wait=saved.review_out == "wait")
        whose = pick.tool if pick.waits else order[0]
        until, given = out.get(whose, (0.0, False))
        now = {**plan, "by": {"why": pick.why, "of": order[0], "waits": pick.waits, "until": until if given else 0,
                             "at": time.strftime("%H:%M", time.localtime(until)) if given and until else "",
                             "waited": bool(by.get("waited") or by.get("waits"))}}
        if pick.tool != plan["tool"]:
            its = usual_choice(pick.tool, workflow.REVIEWER, _level(work))
            now.update(tool=pick.tool, model=its.model, effort=its.effort)
        lane.ready_at = until if pick.waits else 0
        if now != plan and (pick.why or by or now["tool"] != plan["tool"]):
            self.store.review_by(lane.task, work.stage["id"], now)
            said = reviewers.look(now["by"], now["tool"], work.stage["name"])
            # That another one reads it is said once it does: see `_something`
            if said and said["waits"] and (by.get("why"), by.get("waits")) != (pick.why, pick.waits):
                self._say_on_ticket(work, said["ticket"])

    def _say_who_reads(self, work: workflow.Work) -> None:
        """On the ticket, as a review that isn't simply the first one's begins. `work` is from before it did."""
        said = workflow.review_now(work)
        if said and not said["waits"] and not any(
                one["tool"] == work.stage["plan"]["tool"] and one["how"] != workflow.LIMIT for one in work.tried):
            self._say_on_ticket(work, said["ticket"])

    def _say_on_ticket(self, work: workflow.Work, words: str) -> None:
        if not work.task["ticket"]:
            return
        try:
            tickets_of(self.store.project_of(work.task["conversation"])).comment(work.task["ticket"], words)
        except Exception:  # the page says it too, and the work goes on
            traceback.print_exc()

    def try_now(self, task: str) -> None:
        """Their Try now: whoever this review waits for is tried again, before its time."""
        self._must_be_on(task)
        work = self.store.work(task)
        self.out.pop(work.stage["plan"]["tool"], None)  # the one it waits for, which with both out is due first
        self._lane(task).ready_at = 0
        self.wake()

    def review_with(self, task: str, tool: str, stage: str) -> None:
        """The owner has this tool do the review that waits, and only that one. `stage` is the one that their page
        showed, as what waits by now may be another."""
        self._must_be_on(task)
        if self.tool(tool).find() is None:
            raise AeError(f"{self.tool(tool).label} isn't on this laptop.")
        with self._instead(task) as lane:
            work = self.store.work(task)
            now = work.stage
            if not now or now["id"] != stage or now["plan"]["role"] != workflow.REVIEWER or work.going \
                    or not _by(work).get("waits"):
                raise AeError("No review waits there.")
            self.store.review_by(task, stage, {**now["plan"], "asked": tool})
            lane.ready_at = 0

    def _waits_for_tests(self, task: str, others: Sequence[str]) -> None:
        with self._deciding:
            lane = self._lane(task)
            lane.tests = going.tests_wait(others) if others else None
            self._say_why(lane)
            try:
                self._keep_waits({task: self.store.work(task)})
            except Exception as error:
                self.store.cannot_time(error)

    def _say_why(self, lane: Lane) -> None:
        """On record, so that the page hears of it."""
        turn = lane.turn
        why = {"for": turn.what, "words": turn.words} if turn and not turn.goes else lane.tests
        if self.clock() < lane.review_at:
            why = {"for": going.REVIEW_WAIT, "words": lane.review}
        if lane.flow:
            why = {"for": going.FLOW_WAIT, "words": lane.flow}
        if lane.paused:
            why = {"for": going.PAUSE, "words": lane.paused}
        if why != lane.told:
            self.store.wait(lane.task, why)
            lane.told = why
            with self._new:
                self._new.notify_all()  # as there's something to look at again, if it waits for a place

    def _keep_waits(self, works: Mapping[str, workflow.Work]) -> None:
        """How long each waits for anything but the owner. For them, the questions say it."""
        for lane in self._all_lanes():
            if lane.task not in works and not lane.waits:
                continue
            its_turn = bool(lane.turn and not lane.turn.goes)
            what = LIMIT if lane.limited else OTHER_WORK if its_turn or (lane.tests and not lane.agent) else ""
            if lane.waits and lane.waits[0] != what:
                self.store.over(lane.waits[1], FINISHED)
                lane.waits = None
            if what and not lane.waits:
                # ae may have been busy when they said yes. It didn't wait yet when ae last looked.
                yes = [one["answered"] for one in works[lane.task].decisions if one["kind"] == decisions.WORK]
                began = max(self._looked, (yes or [works[lane.task].task["made"]])[-1]) if its_turn else ""
                lane.waits = what, self.store.begins("wait", what, task=lane.task, began=began)

    def _know_touches(self, lane: Lane, work: workflow.Work) -> None:
        """What the tickets say that's changed and what they're blocked by, of this work and of all in the same repo.
        Only before it begins, and once they're approved, as a ticket can still change until then. Not where it's decided who goes on, as a ticket can take a while."""
        if going.has_begun(work) or not workflow.approved(work):
            return
        for one in self.store.tasks():
            other = self._lane(one["id"])
            if one["project"] != work.task["project"] or one["state"] in (workflow.DONE, workflow.DROPPED):
                continue
            if other.touches is not None and not (other.blocked and self.clock() >= other.blocked_at):
                continue
            if not workflow.approved(self.store.work(one["id"])):
                continue
            if workflow.is_design(one):  # it changes nothing that others do
                other.touches = ""
                continue
            try:
                tracker = tickets_of(self.store.project_of(one["conversation"]))
                # A look again takes the light read: if that gives up, what's known stays.
                ticket = (tracker.show if other.touches is None else tracker.glance)(one["ticket"])
                other.touches, other.blocked = ticket.touches, _still_open(tracker, ticket.blocked_by)
            except Exception as error:  # then it's as if it named nothing. What was known of it stays
                if not isinstance(error, AeError):
                    traceback.print_exc()
                other.touches = other.touches or ""
            other.blocked_at = self.clock() + BLOCKED_AGAIN if other.blocked else 0.0
            if other.blocked_at:
                with self._new:
                    self._new.notify_all()  # or that time comes and nobody looks

    # One thing.

    def _something(self, lane: Lane) -> bool:
        """Do one thing for this work. Whether there may be more."""
        self._sweep()
        work = self.store.work(lane.task)
        if work.task["flow"] and self.fixes.one(work.task["flow"]):  # its flow goes by what it just did
            work = self.store.work(lane.task)
        self._note(lane, work)
        if work.task["state"] in (workflow.DONE, workflow.DROPPED):
            lane.ready_at, lane.doing = 0, ""
            self._decide(lane)  # its place is free
            return work.task["state"] == workflow.DONE and self._after(lane)
        if not workflow.may_go_on(work):  # it's off in that project
            lane.ready_at = 0
            self._decide(lane)
            return False
        if not going.has_begun(work) and self._proposed(work):
            return True
        if self._as_chosen(lane, work) or self._need_not_ask(lane, work):
            return True
        self._know_touches(lane, work)
        self._who_reviews(lane, work)
        turn, work = self._decide(lane, begins=True)
        if work is None:  # over since
            return True
        if turn and turn.goes:
            try:
                return self._step(lane, work)
            finally:
                with self._deciding:
                    lane.in_step = False
        self._ticket(lane, work)
        if turn is None and (going.has_begun(work) or workflow.approved(work)):
            now = workflow.next_step(work).do
            if now == workflow.ASK and not workflow.approved(work):
                self._ask_for_a_yes(work)
                return True
            if now != workflow.RUNNING:
                self._ask_what_to_do(work)
        return False

    def _sweep(self) -> None:
        """Copies that a reviewer read in, from before ae ended. Once, as none is in use then."""
        with self._sweeping:
            if not self._swept:
                self._swept = True
                for one in self.store.tasks():
                    self.merging.put_away(one["id"])

    def _proposed(self, work: workflow.Work) -> bool:
        """The owner is asked, also if ae was killed just before. After a no, it's over."""
        task = work.task["id"]
        if workflow.is_design(work.task):
            return False
        if workflow.next_step(work).do == workflow.ASK:
            self._ask_for_a_yes(work)
            return True
        asked = [one for one in work.decisions if one["kind"] == decisions.WORK][-1:]
        if asked and asked[0]["state"] == "answered" and asked[0]["choices"] == [decisions.NO]:
            self.store.drop(task, "You said no.")
            return True
        return False

    def _step(self, lane: Lane, work: workflow.Work) -> bool:
        task, now, merging = lane.task, workflow.next_step(work), self._merging(lane)
        self._ticket(lane, work)
        with self._new:
            if lane.beside and now.do != workflow.RUNNING:
                return False  # the worktree is as it should be only once the checks are over. They wake this
        does = {
            workflow.ASK: lambda work: self._ask(lane, work), workflow.PLACE: lambda work: merging.place(task),
            workflow.START: lambda work: self._start(lane, work), workflow.SKIP_IT: lambda work: self.store.skip(task, now.stage),
            workflow.LOOK_AT_IT: lambda work: merging.look(task),
            workflow.CHECK: lambda work: merging.check(task), workflow.READ: self._read,
            workflow.FINISH: self._finish, workflow.ADD_ROUND: lambda work: self._add_round(lane, work),
            workflow.RUNNING: lambda work: self._running(lane, work),
        }[now.do]
        try:
            # A feature's tickets are compared with what was reviewed before anything of it begins: see `reviewed`.
            if now.do in (workflow.PLACE, workflow.START) and (flow := self.store.feature_of(task)) and reviewed.look(self.store, flow):
                return True
            if does(work) is False:
                return False
            if work.stage and work.stage["plan"]["role"] == workflow.REVIEWER and now.do in (workflow.FINISH, workflow.SKIP_IT):
                self.merging.put_away(task)
            if _as_it_was(self.store.work(task), work):
                raise AeError(f"ae doesn't get any further with this: {now.do} {now.stage or ''}.".replace(" .", "."))
        except checks.Stopped:
            return not self._closing
        except Exception as error:
            if self._closing:
                return False
            if not isinstance(error, AeError):
                traceback.print_exc()
                error = AeError(f"Something went wrong in ae: {error}")
            # Switched off in the middle of it. That's nothing wrong with the work, which goes on once it's on again.
            elif (str(error) in (workflow.OFF_HERE, workflow.BEING_TRIED, workflow.CHANGED_JUST_NOW, self.store.why_paused(task),
                                 self.store.work(task).task.get("flow_waits"))  # or its flow moved just now
                  or not workflow.may_go_on(self.store.work(task))):
                return True
            elif not workflow.approved(self.store.work(task)) or self.store.work(task).unread:
                return True  # just before it began something came that the yes isn't for, such as another version of its design
            self._cannot(lane, f"{error} {error.next_step or ''}".strip())
        finally:
            lane.doing = ""
        return True

    def _cannot(self, lane: Lane, why: str) -> None:
        self.store.hold(lane.task, why)
        lane.could_not = why  # or it would try the same over and over

    def _ask(self, lane: Lane, work: workflow.Work) -> Any:
        """For a yes to merging it. That it may start is asked without a place."""
        if self._merging(lane).look_for_secrets(lane.task) or self._merging(lane).catch_up(lane.task):
            return True
        # No agent comes after this by itself, such as when they skipped the one that they said it to.
        return self.store.ask_about(lane.task, decisions.MERGE, also=_unheard(self._not_heard(work)[0]))

    def _add_round(self, lane: Lane, work: workflow.Work) -> Any:
        """What's new on main comes in before a last look, as a repair for that would need another one."""
        if workflow.why_not_repair(work) and not workflow.why_not_look(work) and self._merging(lane).catch_up(lane.task):
            return True
        return self.store.another_round(lane.task)

    # Merging by itself. What the records say of that is in `workflow.why_not_by_itself`.

    def _in_the_way(self, lane: Lane, work: workflow.Work) -> tuple[str, tuple[str, ...]]:
        """What they have to know before this merges, so that they're asked after all. And what else failed on main."""
        if unheard := _unheard(self._not_heard(work)[0]):
            return unheard, ()
        try:
            now = self._merging(lane).how_main_is(lane.task)
        except checks.Stopped:
            raise
        except AeError as error:
            now = MainNow(f"ae can't tell whether {work.task['agreed']['into']} is broken. {error}")
        if now.broken:
            with self._new:  # it may sleep by now, without a time to wait for
                lane.main_at = self.clock() + MAIN_AGAIN
                self._new.notify_all()
            return f"{now.broken} So it doesn't merge by itself. ae looks again every {MAIN_AGAIN // 60} minutes.", ()
        return "", now.red

    def _need_not_ask(self, lane: Lane, work: workflow.Work) -> bool:
        """An open question about a merge that goes by itself by now, since main is fine again."""
        asked = "" if lane.main_at or self.store.why_paused(lane.task) else workflow.needs_no_answer(work)
        if not asked:
            return False
        why, _ = self._in_the_way(lane, work)
        if why and why in self.store.decision(asked)["question"]:
            return False
        now = self.store.withdraw(asked, "ae asks again, with more to know." if why else "It goes on by itself now.")
        if why and now["state"] == "withdrawn":  # or they just answered it
            self.store.ask_about(lane.task, decisions.MERGE, also=why)
        return True

    def _ask_what_to_do(self, work: workflow.Work) -> bool:
        if not workflow.why_not_ask(work, decisions.HELD):
            self.store.ask_about(work.task["id"], decisions.HELD, ways=self._ways(work))
        return False

    def _ways(self, work: workflow.Work) -> list[Row]:
        """The AI tools that are here, as they'd do this stage."""
        role = work.stage["plan"]["role"]
        if role == workflow.AE:
            return []
        found = []
        for name in workflow.TOOLS:
            tool = self.tool(name)
            if tool.find() is not None:
                usual = usual_choice(name, role, _level(work))
                found.append({"tool": name, "model": usual.model, "effort": usual.effort,
                              "not_held": "" if role == workflow.DESIGNER else workers.not_held(tool)})  # it runs nothing there
        return found

    def _read(self, work: workflow.Work) -> Any:
        """What the agent reported, as findings or as answers to them. If it's no use, that's on record."""
        last, report = work.last, work.last["said"]
        if last["role"] == workflow.DESIGNER:
            return self.merging.take(work.task["id"])
        report = report if isinstance(report, Mapping) else {}
        kind = workflow.REVIEW if last["role"] == workflow.REVIEWER else workflow.ANSWERS
        try:
            if kind == workflow.REVIEW:
                found = going.findings_of(report)
                reviewed = self.store.reviewed(last["id"], work.sha, *found)
                self._say_nothing_to_fix(work, last["tool"], found)
                return reviewed
            return self.store.settled(last["id"], going.answers_to(work.to_answer, report))
        except AeError as error:
            return self.store.saw(work.task["id"], kind, work.sha, False, {"why": str(error)}, last["id"])

    def _say_nothing_to_fix(self, work: workflow.Work, tool: str, found: tuple) -> None:
        """Of a review that was moved or waited for, the ticket says that too."""
        by = _by(work)
        if (by.get("why") or by.get("waited")) and tool in reviewers.NAMES and not found[0]:
            self._say_on_ticket(work, f"{work.stage['name'].capitalize()} by {reviewers.NAMES[tool][0]}: nothing to fix.")

    def _finish(self, work: workflow.Work) -> Any:
        merged = work.stage["plan"]["role"] == workflow.AE
        return self.store.finish(work.task["id"], work.stage["name"], work.last["sha"] if merged else work.sha)

    def _running(self, lane: Lane, work: workflow.Work) -> bool:
        with self._new:
            agent = lane.agent if lane.agent and lane.agent.attempt == work.going["id"] else None
            if (agent and lane.beside is None and not self._closing and agent.checks_too and workflow.checks_beside(work)
                    and not self.store.all_stopped()):
                lane.beside = Beside(self, lane, agent)
        if agent:
            agent.hand_over()  # what they answered while others had its place
            return False
        # Something went wrong between saying so and doing it, or as it ended.
        self.store.ended(work.going["id"], workflow.FAILED, why="ae lost track of it.")
        return True

    # What the owner chose for work that couldn't go on.

    def _as_chosen(self, lane: Lane, work: workflow.Work) -> bool:
        """Each answer is carried out once. If ae is killed in between it does so again, which changes nothing."""
        asked = [one for one in work.decisions if one["kind"] == decisions.HELD and one["state"] == "answered"]
        if not asked or asked[-1]["told"]:
            return False
        one = asked[-1]
        # Stopping it counts whatever became of it. Anything else only for the stage that they were asked about.
        if one["choices"] == [workflow.DROP] or workflow.still_about(work, one):
            try:
                self._do_as_chosen(lane, work, one)
            except checks.Stopped:
                return not self._closing
            except AeError as error:
                self._cannot(lane, f"{error} {error.next_step or ''}".strip())
            finally:
                lane.doing = ""
        self.store.told(one["id"])
        return True

    def _do_as_chosen(self, lane: Lane, work: workflow.Work, asked: Row) -> None:
        task, (chose,) = lane.task, asked["choices"]
        if work.going or lane.beside:  # it had just gone on by itself
            if chose == workflow.AGAIN:
                return
            self._stop_agent(lane, "You chose something else.")
            self._look_if_needed(lane)
            work = self.store.work(task)
        if chose == workflow.DROP:
            self._drop(lane, "You stopped it.")
        elif chose == decisions.SKIP:
            if not workflow.why_not_ask(work, decisions.SKIP):
                self.store.ask_about(task, decisions.SKIP)
        elif chose.startswith(workflow.USE):
            self._look_if_needed(lane)
            self.store.swap(task, asked["id"])
            lane.could_not, lane.ready_at = "", 0
        else:
            self._carry_on(lane)

    def _carry_on(self, lane: Lane) -> None:
        task, merging = lane.task, self._merging(lane)
        lane.could_not, lane.ready_at, lane.review_at, lane.touches = "", 0, 0, None
        self.store.carry_on(task)
        work = self.store.work(task)
        if not work.task["base"]:
            return None if workflow.is_design(work.task) else self._ask_to_start(task)
        if workflow.next_step(work).do != workflow.OWNER or not workflow.why_it_waits(work):
            return
        kind = workflow.to_ask_again(work)
        if kind:
            if kind != decisions.MERGE or not merging.catch_up(task):
                self.store.ask_about(task, kind)
            return
        # Whatever it was about, someone may have put it right since.
        self._stop_agent(lane, "")
        merging.look(task)
        work = self.store.work(task)
        ran = work.seen(workflow.CHECKS, sha=work.sha)
        if ran and not ran["passed"] and work.look and work.look["passed"] and not self.store.why_paused(task):
            merging.check(task)

    def _look_if_needed(self, lane: Lane) -> None:
        work = self.store.work(lane.task)
        if work.last and not work.going and workflow.why_not_change(work):
            self._stop_agent(lane, "")
            self._merging(lane).look(lane.task)

    def _drop(self, lane: Lane, why: str) -> None:
        task, work = lane.task, self.store.work(lane.task)
        if work.last and work.last["role"] == workflow.AE and workflow.why_not_drop(work):
            self._merging(lane).look(task)  # it may be merged by now
        self.store.drop(task, why)
        self.merging.put_away(task)

    # Agents.

    def _start(self, lane: Lane, work: workflow.Work) -> Any:
        task, stage, merging = lane.task, work.stage, self._merging(lane)
        if stage["plan"]["role"] == workflow.AE:
            if merging.look_for_secrets(task):
                return True
            red: tuple[str, ...] = ()
            if workflow.goes_by_itself(work):
                if merging.catch_up(task):
                    return True
                why, red = self._in_the_way(lane, work)
                if why:
                    return self.store.ask_about(task, decisions.MERGE, also=why)
            try:
                merged = merging.merge(task, red) if red else merging.merge(task)
                if not merged and (last := self.store.work(task).last) and last["how"] == NEEDS_REVIEW:
                    lane.review_at, lane.review = self.clock() + MAIN_AGAIN, last["why"]
                return True
            except checks.Stopped:
                raise
            except AeError:
                now = self.store.work(task)
                if workflow.goes_by_itself(work) and not now.going and not workflow.goes_by_itself(now):
                    return True  # it was turned off just before it began, so they're asked
                raise
        before = self._goes_on_from(work)
        waiting, answers = self._not_heard(work)
        more = [*(going.told_by_owner(one["text"]) for one in waiting), *(_answer_told(one) for one in answers)]
        known = self._told_before(work)
        more = [*([going.told_before(known)] if known else []), *more]
        copy = merging.copy(task) if stage["plan"]["role"] == workflow.REVIEWER else None
        if copy:
            more = [going.about_copy(copy.tests_run), *more]
        makes = merging.room(task) if stage["plan"]["role"] == workflow.DESIGNER else ()
        asked = going.asked_to_go_on(work, more) if before else going.asked(work, more)
        chosen = work.task["agreed"].get("design")
        design = designs.read(self.store, chosen["set"], chosen["key"]) if chosen else b""  # or nobody begins
        attempt = self.store.start(task, work.sha, before, told=workflow.code_of(work.task))
        self._say_who_reads(work)
        agent = Agent(self, work, attempt, asked, [one["id"] for one in waiting], [one["id"] for one in answers])
        with self._new:
            lane.agent = agent
        ticks = agent.ticks if going.can_tick(work) else None
        agent.begin(replace(self._job(work, attempt, asked, copy, ticks, makes, design), keeps=agent.keeps))
        return True

    def _job(
        self, work: workflow.Work, attempt: Row, asked: str, copy: copies.Copy | None,
        ticks: Callable[[Mapping[str, Any]], str] | None = None, makes: Sequence[Path] = (), design: bytes = b"",
    ) -> workers.Job:
        agreed, plan = work.task["agreed"], work.stage["plan"]
        project = self.store.project_of(work.task["conversation"])
        standing = decisions.standing_yeses(self.store.decisions(project["id"]))
        # The owner approved the checks with the work.
        checks_too = commands.may_stand(
            agreed["checks"], lambda python: pythons.made_from(Path(work.task["worktree"]), python))
        return workers.Job(
            role=plan["role"], name=f"{work.task['branch']}-{'-'.join(work.stage['name'].split())}",
            folder=copy.folder if copy else Path(work.task["worktree"]), asked=asked, tool=plan["tool"], model=plan["model"],
            effort=plan["effort"], network=plan["role"] != worker.DESIGNER,
            session=attempt["sessions"][-1] if attempt["sessions"] else "",
            design=design, fix=fixing.BRIEFED in work.task["agreed"], back_end=self.store.back_end_only(work.task["flow"], work.task["ticket"]),
            standing=[] if makes else [*standing, *([checks_too] if checks_too else [])], merges="fits" in plan["shows"], makes=makes,
            copy_of=copy.of if copy else None, python_path=copy.python_path if copy else (),
            ticks=ticks, agreed="" if makes else agreed["checks"], **self._screens(work, plan["role"], project, copy, makes),
        )

    def _screens(
        self, work: workflow.Work, role: str, project: Row, copy: copies.Copy | None, makes: Sequence[Path],
    ) -> dict[str, Any]:
        """What an agent has of the screens: its `look`, and for a reviewer the pictures taken before. `look` only where
        there's something to look at: a drawing, or a page that the project says how to start."""
        folder = copy.folder if copy else Path(work.task["worktree"])
        here, main = app_of.app(self.store, project, work.task["agreed"].get("repo", ""))
        drawings = [one.relative_to(Path(work.task["worktree"])).as_posix() for one in makes]
        given: dict[str, Any] = {}
        files = looking.declared(here.page_files)
        if drawings or (here.page_command and here.page_address and files):
            # What git doesn't track isn't in a copy, so it's looked for where the work and the project are.
            also = [Path(work.task["worktree"])] if copy else []
            if main:
                also.append(main)
            given["looks"] = looking.Looks(
                looking.STEER, folder, settings.data_dir(), work.task["id"], role, here.page_command, here.page_address,
                drawings, files, also, looking.project_image(main.name if main else "", here.page_setup),
                now=app_of.held(self.store, project, work.task["agreed"].get("repo", "")))
        if role == workflow.REVIEWER:
            given["shown"] = looking.for_a_reviewer(settings.data_dir(), work.task["id"])
        return given

    def _goes_on_from(self, work: workflow.Work) -> str | None:
        """The last try whose conversation can go on, if its agent had done anything by then."""
        gone = {id for one in work.tried if one["how"] == "lost" for id in one["sessions"]}
        for one in reversed(work.tried):
            if (
                one["sessions"] and not gone & set(one["sessions"]) and one["how"] != workflow.NOT_NEW
                and self.store.has_worked(one["id"]) and not workflow.why_not_start(work, work.sha, one["id"])
            ):
                return one["id"]
        return None

    def _not_heard(self, work: workflow.Work) -> tuple[list[Row], list[Row]]:
        """What the owner said and answered that no agent has heard. Also at a stage before this one,
        as that may have been skipped since. Not from before what was agreed changed."""
        now = [one["id"] for one in work.stages]
        talks = [
            self.store.talk_of(one["id"])["id"] for one in work.attempts
            if one["role"] != workflow.AE and one["stage"] in now
        ]
        return (
            [one for talk in talks for one in self.store.waiting(talk)],
            [one for talk in talks for one in self.store.untold(talk)],
        )

    def _told_before(self, work: workflow.Work) -> list[tuple[str, str]]:
        """What the owner said and answered to the agents at this work, as it's agreed now."""
        over = workflow.given_up(work)
        names, found = {one["id"]: one["name"] for one in work.stages if one not in over}, []
        for one in work.attempts:
            if one["role"] != workflow.AE and one["stage"] in names:
                said, answered = self.store.heard(one["id"])
                found += [(names[one["stage"]], each) for each in (
                    *(entry["text"] for entry in said), *(_answer_told(answer) for answer in answered))]
        return found

    def _agent_in(self, conversation: str) -> Agent | None:
        with self._new:
            return next((one.agent for one in self._lanes.values() if one.agent and one.agent.talk == conversation), None)

    def _stop_agent(self, lane: Lane, why: str) -> None:
        """And the checks beside it. Both are over once this is."""
        with self._new:
            agent, beside = lane.agent, lane.beside
        if beside:
            beside.stop()
        if agent:
            agent.stop(why)
        if beside:
            beside.join()

    def _over(self, agent: Agent) -> None:
        with self._new:
            lane = self._lane(agent.task)
            if lane.agent is agent:
                lane.agent = None
        self.wake(agent.task)

    def _checked(self, beside: Beside) -> None:
        with self._new:
            lane = self._lane(beside.task)
            if lane.beside is beside:
                lane.beside = None
        self.wake(beside.task)

    def does(self, task: str) -> str:
        """What ae itself does for it right now, in words."""
        lane = self._lane(task)
        beside = lane.beside
        return lane.doing or (beside.line if beside else "")

    def on_github(self, task: str) -> tuple[int, int] | None:
        """How many of GitHub's checks passed and how many there are, while its merge waits for them."""
        return self.merging.github.get(task)

    def unblocked(self) -> None:
        """What a ticket waits for may be over, so look again at once."""
        for one in self._all_lanes():
            one.blocked_at = 0.0
        self.wake()

    # Around the work.

    def _ticket(self, lane: Lane, work: workflow.Work) -> None:
        """Its status, at the points that go with the work. If that fails the work goes on all the same."""
        task, wanted = lane.task, going.ticket_status(work)
        if wanted == work.task["ticket_is"] or not wanted or self.clock() < lane.ticket_at:
            return
        lane.ticket_at = 0
        try:
            project = self.store.project_of(work.task["conversation"])
            tickets_of(project).set_status(work.task["ticket"], wanted)
        except Exception as error:
            if not isinstance(error, AeError):
                traceback.print_exc()
            with self._new:
                lane.ticket_at = self.clock() + TICKET_AGAIN
                self._new.notify_all()  # or that time comes and nobody looks
            return
        self.store.after(task, ticket_is=wanted)
        if wanted == going.DONE:  # what waits for it looks again at once
            self.unblocked()

    def _note(self, lane: Lane, work: workflow.Work) -> None:
        """What the owner said to its builder goes on its ticket, a line each."""
        if self.clock() < lane.note_at:
            return
        lane.note_at = 0
        for one in self.store.asides(task=lane.task):
            try:
                if work.task["ticket"]:
                    project = self.store.project_of(work.task["conversation"])
                    tickets_of(project).comment(work.task["ticket"], going.noted_on_ticket(one["words"]))
            except Exception as error:
                if not isinstance(error, AeError):
                    traceback.print_exc()
                with self._new:
                    lane.note_at = self.clock() + TICKET_AGAIN
                    self._new.notify_all()
                return
            self.store.noted(one["id"])

    def _after(self, lane: Lane) -> bool:
        """What's left once it's merged, or its designs are in the talk. Nothing waits for it."""
        task = lane.task
        with suppress(AeError):
            self._ticket(lane, self.store.work(task))
        work = self.store.work(task)
        chose = workflow.what_of_folder(work)
        once = [task, *(one["id"] for one in work.decisions if one["state"] == "answered")][-1]  # again after each answer
        if once in self._tidied or work.task["tidied"] in workflow.TIDIED:
            return False
        self._tidied.add(once)
        try:
            if chose == decisions.KEEP:
                how = "kept"
            elif chose != decisions.DELETE:
                with timed(self.store, "tidy", task=task):
                    self._merging(lane).tidy(task)
                how = "yes"
            elif self._delete(lane, workflow.about(work, decisions.FOLDER)["files"]):
                how = "yes"
            else:
                how = "There was something else in it than you were told, so nothing was deleted."
        except Exception as error:
            if self._closing:
                return False
            if not isinstance(error, AeError):
                traceback.print_exc()
            how = f"{error} {getattr(error, 'next_step', '') or ''}".strip()
        self.store.after(task, tidied=how)
        if how not in workflow.TIDIED and not workflow.is_design(work.task):
            self._ask_about_folder(task)
        return False

    def _delete(self, lane: Lane, files: list[Row]) -> bool:
        with timed(self.store, "tidy", task=lane.task) as took:
            gone = self._merging(lane).delete(lane.task, files)
            took.how = took.how if gone else FAILED
            return gone

    def _ask_about_folder(self, task: str) -> None:
        """If it's only files that nobody committed, the owner can say what becomes of them."""
        try:
            files = self.merging.leftover(task)
        except AeError:
            files = []  # then what's in the way is something else, and `tidied` says so
        work = self.store.work(task)
        if files != workflow.about(work, decisions.FOLDER)["files"]:
            self.store.saw(task, workflow.LOOK, work.sha, not files, {"why": work.task["tidied"], "files": files},
                           work.last["id"] if work.last else None)
            work = self.store.work(task)
        if not workflow.why_not_ask(work, decisions.FOLDER):
            self.store.ask_about(task, decisions.FOLDER)


class Agent:
    """One attempt at a stage by an agent, for as long as it goes on."""

    def __init__(
        self, works: Works, work: workflow.Work, attempt: Row, asked: str, entries: Sequence[str],
        answers: Sequence[str],
    ) -> None:
        self._works, self._store = works, works.store
        self.task, self.attempt, self.role = work.task["id"], attempt["id"], attempt["role"]
        self.tool = attempt["tool"]
        self.talk = self._store.talk_of(attempt["id"])["id"]
        self._row = self._store.begin_session(self.talk, attempt["tool"], asked)["id"]
        self._checks = work.task["agreed"]["checks"]
        self._entries, self._answers = entries, answers  # what it was told, and may not have heard yet
        self._handed: set[str] = set()  # answers, by what it asked
        self.sent: list[str] = []  # of what the owner said since it began
        self.sending = threading.Lock()
        self._there = threading.Event()  # its worker
        self._worker: workers.Worker | None = None
        self._why_stopped = ""
        self._began = False
        self.checks_too = True  # beside it, unless that couldn't be done
        self.heard = works.clock()  # when it was last heard from

    def begin(self, job: workers.Job) -> None:
        try:
            self._worker = workers.Worker(job, self._hear, self._works.tool)
        except BaseException:
            self._works._over(self)
            raise
        finally:
            self._there.set()

    @property
    def _stopped(self) -> str:
        """Why ae ended it, if it did."""
        return self._why_stopped or (AE_STOPPED if self._works._closing else "")

    def stop(self, why: str) -> None:
        self._why_stopped = self._why_stopped or why
        self._there.wait()
        if self._worker:
            self._worker.stop()

    def pass_on(self) -> None:
        """What the owner has said to it since it began."""
        if not self._worker:
            return  # it's just starting, and gets it as its first turn begins
        with self.sending:
            for one in self._store.waiting(self.talk):
                if one["id"] in self.sent:
                    continue
                try:
                    self._worker.say(one["text"])
                except AeError:  # it isn't there yet, or just ended. Then it goes with what's next
                    return
                self.sent.append(one["id"])
                self._entries = [*self._entries, one["id"]]

    def ticks(self, given: Mapping[str, Any]) -> str:
        """It says that it's done with a finding. That's its word, and settles nothing."""
        number, state, came, wrong = worker.read_tick(given)
        if wrong:
            raise AeError(f"ae can't read that: {'; '.join(wrong)}.", "Put that right, and call it again.")
        self._store.tick(self.attempt, number, state, came)
        return "ae has it. Go on."

    def keeps(self, answers: Mapping[str, str]) -> None:
        self._store.declared(self.attempt, answers)

    def asks(self) -> str:
        """OPEN while it waits for the owner, ANSWERED once it only waits to be told, or empty if it goes on.
        If it asked more than one thing it's told once all of them are answered, or it would go on without a place."""
        states = {self._state(ask) for ask in self._asked()}
        return OPEN if OPEN in states else ANSWERED if ANSWERED in states else ""

    def _asked(self) -> set[str]:
        return {one["ask"] for one in self._store.asked_by(self._row)} - self._handed

    def _state(self, ask: str) -> str:
        return ANSWERED if self._store.answers(self._row, ask) else OPEN

    def hand_over(self) -> None:
        """What the owner answered. Each once, whoever does it."""
        with self.sending:
            answered = self._asked()
            if any(self._state(ask) == OPEN for ask in answered):
                return
            self._handed.update(answered)
        for ask in answered:
            with suppress(AeError):  # it doesn't wait for it any more. It's told as news, if it goes on
                self._worker.answer(ask, as_answer(self._store.answers(self._row, ask)))

    # In its worker's thread.

    def _hear(self, event: sessions.Event) -> None:
        self._there.wait()
        self.heard = self._works.clock()
        if isinstance(event, workers.Outcome):
            try:
                self._ended(event)
            finally:
                self._works._over(self)
            return
        if isinstance(event, sessions.Asks) and event.about == sessions.PERMISSION:  # nobody is asked. A choice is still theirs
            with suppress(sessions.Closed, sessions.Over):
                self._worker.answer(event.id, sessions.Answer(yes=True) if self._stands(event) else NOT_BY_ITSELF)
            return
        told = event.as_data()
        if isinstance(event, sessions.Doing) and event.what == sessions.RUN and commands.runs_tests(event.about, self._checks):
            told["tests"] = True
        if self._stopped:  # so nobody else did
            if isinstance(event, sessions.TurnEnded):
                told.update(how=AE_STOPPED if self._stopped == AE_STOPPED else sessions.INTERRUPTED, why="")
            elif isinstance(event, sessions.Ended):
                told["why"] = ""
        if isinstance(event, sessions.Settled):
            self._handed.add(event.id)  # also if it doesn't wait for the answer any more, as then it goes on without
        self._store.record(self._row, told)
        if isinstance(event, sessions.Began):
            self._began = True
            now = self._store.attempt(self.attempt)
            if now["state"] != workflow.GOING:  # such as a reviewer that isn't new. This ends it
                raise AeError(now["why"])
        elif isinstance(event, (sessions.Asks, sessions.Settled)):
            self._works.wake(self.task)  # another can go on until they answered, and not after
        elif isinstance(event, sessions.TurnBegan):
            self.pass_on()
        elif isinstance(event, (sessions.Saying, sessions.Said, sessions.Doing)) and (self._entries or self._answers):
            # Only now it's sure that it heard them.
            with self.sending:
                for one in self._entries:
                    self._store.given(one, self._row)
                for one in self._answers:
                    self._store.told(one)
                self._entries = self._answers = ()
            self._works.wake(self.task)  # what the owner said can go on the ticket now

    def _ended(self, outcome: workers.Outcome) -> None:
        works = self._works
        state, how, why = going.how_it_ended(outcome.how, outcome.why, self.role, outcome.report, self._stopped)
        if how == workflow.LIMIT:
            now = works.clock()
            works._lane(self.task).ready_at = outcome.until if outcome.until > now else now + LIMIT_AGAIN
            works.out[self.tool] = (works._lane(self.task).ready_at, outcome.until > now)
        now = self._store.ended(self.attempt, state, how, why, dict(outcome.report))
        if now["state"] != workflow.FAILED:
            return
        # Another try would end the same way: it never began, or it says itself that it can't.
        if how in (workflow.SIGNED_OUT, workflow.UNFINISHED) or not self._began:
            self._store.hold(self.task, why or "The agent couldn't be started.")

    def _stands(self, asks: sessions.Asks) -> bool:
        """The owner said yes to this one for good, in this project."""
        if (asks.about, asks.what) != (sessions.PERMISSION, sessions.RUN) or not asks.usual:
            return False
        made = self._store.decisions(self._store.project_of(self.talk)["id"])
        return commands.stands(asks.text, decisions.standing_yeses(made), self._made_from)

    def _made_from(self, python: str) -> str | None:
        return pythons.made_from(self._worker.job.folder, python)


class Beside:
    """The checks of the commit that a reviewer is reading, in a thread of their own. What they gave is
    on record at once. If they can't run now they do later, once the review is over."""

    def __init__(self, works: Works, lane: Lane, agent: Agent) -> None:
        self._works, self._agent, self.task, self.line = works, agent, agent.task, ""
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()

    def join(self) -> None:
        self._thread.join()

    def _run(self) -> None:
        try:
            self._works.merging.check(self.task, self._stop, self._tells, beside=True)
        except checks.Stopped:
            self._agent.checks_too = False  # whoever had them stopped says what's next
        except Exception as error:
            self._agent.checks_too = False
            if not isinstance(error, AeError) and not self._works._closing:
                traceback.print_exc()
        finally:
            self._works._checked(self)

    def _tells(self, line: str) -> None:
        self.line = line


class Team(Runner):
    """Everyone who works for the owner. Each hears only what's said in a conversation of their own."""

    def __init__(
        self,
        store: Store,
        tool: Callable[[str], sessions.SessionTool] = sessions.get,
        clock: Callable[[], float] = time.time,
        runs: bool = True,
    ) -> None:
        """Without `runs`, everyone is there and nobody does anything: no agent begins, and nothing in a project's
        folder is touched. That's to see whether it all can be made."""
        super().__init__(store)
        self.works = Works(store, tool, clock, runs, tried=self._tried, tries=runs, happened=self._happened)
        self.leads = Leads(store, tool, clock, self.works, runs)
        self.leads.look_again()

    def said(self, conversation: str) -> None:
        if self._is_a_workers(conversation):
            return self.works.said(conversation)
        self.leads.said(conversation)
        if self.store.flow_of(conversation):
            self.works.wake()  # what they wrote can be what its developer asked for

    def answered(self, decision: Row) -> None:
        if self._is_a_workers(decision["conversation"]):
            return self.works.answered(decision)
        if decision["kind"] in decisions.ABOUT_WORK:
            self.works.wake(decision["task"] or ALL)
        if decision["kind"] == decisions.SWITCH and decision["choices"] == [decisions.YES]:
            self.works.switched_on(decision)
        if decision["kind"] not in decisions.AES_OWN:
            self.leads.answered(decision)

    def stop(self, conversation: str) -> None:
        if self._is_a_workers(conversation):
            return self.works.hold(self.works.task_of(conversation))
        self.leads.stop(conversation)

    def opened(self, conversation: str) -> None:
        if not self._is_a_workers(conversation):
            self.leads.opened(conversation)

    def again(self, conversation: str) -> None:
        if self._is_a_workers(conversation):
            return self.works.carry_on(self.works.task_of(conversation))
        self.leads.again(conversation)

    def fresh(self, conversation: str) -> None:
        self.leads.fresh(conversation)

    def take_back(self, entry: str) -> Row:
        whose = self.works if self._is_a_workers(self.store.conversation_of(entry)) else self.leads
        try:
            return whose.take_back(entry)
        finally:
            self.works.wake()  # it can have waited for the lead to read that

    def _tried(self, yes: Row) -> None:
        """The lead gets the owner's yes only now, with what came of the checks."""
        if hasattr(self, "leads"):  # one that begins later looks for itself
            self.leads.answered(yes)

    def _happened(self, conversation: str) -> None:
        if hasattr(self, "leads"):
            self.leads.happened(conversation)

    def retry(self, decision: str, part: str) -> None:
        if self.store.decision(decision)["kind"] == decisions.SWITCH:
            return self.works.trials.again(decision)
        self.leads.retry(decision, part)

    def building(self, project: str) -> Row:
        return {**building.seen(self.store.project(project)), "lead_held": self.leads.can_hold(project)}

    def tried_design(self, set: str) -> None:
        self.works.wake()

    def unopened(self, conversation: str) -> None:
        self._happened(conversation)

    def anyway(self, decision: str) -> None:
        self.store.anyway(decision)
        self.works.wake()

    def switch_off(self, project: str) -> None:
        self.works.switch_off(project)

    def file_fix(self, flow: str, text: str) -> None:
        self.works.file_fix(flow, text)

    def flow_moved(self) -> None:
        self.works.wake()

    def dont_start(self, held: str) -> None:
        self.works.oneline.dont_start(held)
        self.works.wake()

    def start_now(self, held: str) -> None:
        self.works.oneline.start_now(held)
        self.works.wake()

    def leave_out(self, held: str, part: int, out: bool) -> None:
        self.works.oneline.leave_out(held, part, out)
        self.works.wake()

    def typing(self, held: str) -> None:
        self.works.oneline.typing(held)

    def alone_in(self, main: Path) -> AbstractContextManager[None]:
        return self.works.merging._git_of(main)

    def hold(self, task: str) -> None:
        self.works.hold(task)

    def carry_on(self, task: str) -> None:
        self.works.carry_on(task)

    def try_now(self, task: str) -> None:
        self.works.try_now(task)

    def review_with(self, task: str, tool: str) -> None:
        self.works.review_with(task, tool)

    def running(self) -> bool:
        return self.works.running() or self.leads.running()

    def silent(self) -> dict[str, float]:
        return self.works.silent()

    def pause(self, task: str = "", stream: str = "", now: bool = False) -> None:
        self.works.pause(task, stream, now)

    def resume(self, task: str = "", stream: str = "") -> None:
        self.works.resume(task, stream)
        if not task and not stream:
            self.leads.go_on()

    def drop(self, task: str, why: str = "") -> None:
        self.works.drop(task, why)

    def drop_designs(self, set: str) -> None:
        self.works.drop_designs(set)

    def pick_up(self, entry: str) -> None:
        self.works.pick_up(entry)

    def take_up(self, set: str) -> None:
        self.works.take_up(set)

    def use(self, task: str, role: str, tool: str, model: str = "", effort: str = "") -> None:
        work = self.store.work(task)
        self.works.change(task, agents=with_tool(work, role, tool, model, effort))

    def tools(self) -> list[Row]:
        found = []
        for name in sessions.NAMES:
            tool = self.works.tool(name)
            there = tool.find() is not None
            found.append({"name": name, "label": tool.label, "there": there,
                          "install": "" if there else tool.how_to_install, "not_held": workers.not_held(tool),
                          "goes_online": workers.is_judged(tool, workflow.BUILDER), **_offered(name),
                          "usual": {role: vars(usual_choice(name, role)) for role in workflow.AGENTS}})
        return found

    def files(self, task: str, stage: str = "", since: str = "") -> Row:
        return self.works.files(task, stage, since)

    def doing(self, task: str) -> str:
        return self.works.does(task)

    def on_github(self, task: str) -> tuple[int, int] | None:
        return self.works.on_github(task)

    def close(self) -> None:
        self.works.closing()  # first, so that what ends now isn't taken for something going wrong
        self.leads.close()
        self.works.join()

    def _is_a_workers(self, conversation: str) -> bool:
        return bool(self.store.attempt_of(conversation))


def _offered(name: str) -> Row:
    """The models and efforts to choose from. With a tool that ae can't ask, that's its own choice."""
    try:
        tool = tools.get(name)
    except NotBuilt:
        return {"models": [settings.AUTO], "efforts": [settings.AUTO]}
    return {"models": list(tool.models), "efforts": list(tool.efforts)}


def with_tool(work: workflow.Work, role: str, tool: str, model: str = "", effort: str = "") -> dict[str, Row]:
    """The agents of this work, with another AI tool for the builder, for one review or for both. As the
    owner's settings have it, if not said."""
    if workflow.is_design(work.task):
        raise AeError(workflow.DESIGNS_STAY)
    agents = workflow.agents_now(work)
    whose = workflow.REVIEWS if role == workflow.REVIEWER else (role,)
    if not set(whose) <= set(agents) or tool not in workflow.TOOLS:
        raise AeError(f"ae has no {role} with {tool}.")
    usual = usual_choice(tool, workflow.BUILDER if role == workflow.BUILDER else workflow.REVIEWER, _level(work))
    return {**agents, **{one: {"tool": tool, "model": model or usual.model, "effort": effort or usual.effort}
                         for one in whose}}


def _by(work: workflow.Work) -> Mapping[str, Any]:
    """Why the review that's next is whose it is, if that was ever in question."""
    return (work.stage["plan"].get("by") or {}) if work.stage else {}


def _level(work: workflow.Work) -> str:
    return work.task["agreed"].get(workflow.LEVEL, tickets.EVERYDAY)


def _one_at_most(task: str, stream: str) -> None:
    if task and stream:
        raise AeError("Say which one: a piece of work, or a stream.")


def _at_once(does: Callable[[Any], None], each: Sequence[Any]) -> None:
    """For each in a thread of its own, until all are done. What goes wrong with one keeps none of the others."""
    wrong: list[Exception] = []

    def do(one: Any) -> None:
        try:
            does(one)
        except Exception as error:
            wrong.append(error)

    threads = [threading.Thread(target=do, args=(one,), daemon=True) for one in each]
    for one in threads:
        one.start()
    for one in threads:
        one.join()
    if wrong:
        raise wrong[0]


def _most_at_once() -> int:
    """Over all projects. The owner has one number for this, which they can change at any time."""
    try:
        return min(going.MOST, settings.load_settings().agents_at_once)
    except AeError:  # settings that can't be read. The page and `ae` say so where they're needed
        return settings.Settings().agents_at_once


def _as_it_was(now: workflow.Work, before: workflow.Work) -> bool:
    """Whatever it waited for meanwhile."""
    return replace(now, task={**now.task, "turn": None, "rev": 0}) == replace(
        before, task={**before.task, "turn": None, "rev": 0})


def _waits_for_flow(work: workflow.Work) -> str:
    return work.task.get("flow_waits", "") if workflow.next_step(work).do == workflow.FLOW else ""


def _unheard(said: list[Row]) -> str:
    words = " ".join(f"“{one['text'].strip()}”" for one in said)
    return f"No agent heard what you said last: {words}" if words else ""


def _answer_told(one: Row) -> str:
    return f"The owner answered “{one['question']}”: {decisions.answer_to(one)}"
