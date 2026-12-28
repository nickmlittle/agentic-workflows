"""Keeps one piece of work moving, from the owner's yes to the merge, also while no page is open.

`ae.rules.workflow` says what comes next, from the records alone. This does it: it starts the agents
with `workers`, and `merging` looks, checks and merges. Each thing is on record before it begins and
once it's over. So if ae is killed, it goes on from the records, and looks at what's there first.

`Team` is what the service gets: the leads and this, each with their own conversations.
"""

from __future__ import annotations

import threading
import time
import traceback
from contextlib import contextmanager, nullcontext, suppress
from pathlib import Path
from typing import Any, Callable, Iterator, Mapping, Sequence

from ae import sessions, settings, tools
from ae.errors import AeError, NotBuilt
from ae.rules import commands, decisions, going, switch, workflow
from ae.service import Runner, building, changed, checks, copies, workers
from ae.service.desk import tickets_of, usual_choice
from ae.service.leads import AE_STOPPED, LIMIT_AGAIN, Leads, as_answer
from ae.service.merging import Merging
from ae.service.store import Store, _now
from ae.service.times import FAILED, FINISHED, LIMIT, OTHER_WORK, timed
from ae.service.trying import Trials

Row = dict[str, Any]

TICKET_AGAIN = 15 * 60  # seconds, after a ticket couldn't be changed
YOU_STOPPED_IT = "You stopped it."


class Works:
    """All pieces of work. One of them goes on, in one thread, and the others wait."""

    def __init__(
        self,
        store: Store,
        tool: Callable[[str], sessions.SessionTool] = sessions.get,
        clock: Callable[[], float] = time.time,
        runs: bool = True,
        tried: Callable[[Row], None] = lambda yes: None,
    ) -> None:
        """Without `runs`, it only goes on when `go_on` is called. `tried` hears what came of a project's
        checks, once they were tried."""
        self.store, self.tool, self.clock = store, tool, clock
        self._halt = threading.Event()
        self.merging = Merging(store, self._tells, self._halt)
        self._acting = threading.RLock()  # held for one step, or for one thing that the owner wants
        self._new = threading.Condition()  # for all below
        self._woken, self._closing, self._wanted = True, False, 0
        self._agent: Agent | None = None
        self._ready_at: dict[str, float] = {}  # work -> when a limit is over
        self._could_not: dict[str, str] = {}  # work -> what it's held for, if ae itself couldn't go on
        self._ticket_at: dict[str, float] = {}  # work -> when to try its ticket again
        self._tidied: set[str] = set()  # tried since ae started
        self._beside: Beside | None = None  # the checks, while a reviewer reads
        self._swept = False
        self.doing: dict[str, str] = {}  # work -> what ae does itself, in words
        self._waits: dict[str, tuple[str, str]] = {}  # work -> what else than the owner it waits for, and since when
        self._looked = _now()  # at what waits
        self._thread = threading.Thread(target=self._work, daemon=True)
        self._tried = tried
        self.trials = Trials(store, self.merging, self._have_been_tried)
        if runs:
            self._thread.start()

    # What others ask of it.

    def wake(self) -> None:
        with self._new:
            self._woken = True
            self._new.notify_all()

    def said(self, conversation: str) -> None:
        """The owner said something to a worker. If it isn't at work, whoever goes on with it is told."""
        agent = self._agent_in(conversation)
        if agent:
            agent.pass_on()
        self.wake()

    def answered(self, decision: Row) -> None:
        agent = self._agent_in(decision["conversation"])
        if agent and decision["session"]:
            agent.answer(decision)
        self.wake()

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
        with self._instead():
            self._stop_agent(task, why)

    def _must_be_on(self, task: str) -> None:
        if not self.store.work(task).switch:
            raise AeError(workflow.OFF_HERE)

    def carry_on(self, task: str) -> None:
        self._must_be_on(task)
        with self._instead():
            self._carry_on(task)

    def drop(self, task: str, why: str = "") -> None:
        """It won't be done. Its worktree and its branch stay."""
        if self.store.work(task).going or self.store.work(task).task["base"]:
            self.hold(task)
        with self._instead():
            self._drop(task, why or "You stopped it.")

    def switched_on(self, decision: Row) -> None:
        """The owner said yes to building in a project. Its checks are tried first."""
        self.trials.begin(decision["id"])
        self.wake()

    def switch_off(self, project: str) -> None:
        """Nothing of any work there goes on, and what goes on now is stopped. All that's there stays, and once
        it's on again it goes on from there."""
        self.store.switch_off(project)  # first, so that nothing begins meanwhile
        self.trials.tell_to_stop(project)  # before the rest, which can have to wait for what ae does elsewhere
        with self._instead():
            for one in self.store.tasks(project):
                self._stop_agent(one["id"], switch.OFF_AGAIN)
        self.trials.stop(project)  # last, as it waits until they have

    def _have_been_tried(self, yes: Row) -> None:
        self.wake()
        self._tried(yes)

    def change(
        self, task: str, *, title: str | None = None, agreed: Row | None = None,
        agents: Mapping[str, Mapping[str, str]] | None = None,
    ) -> Row:
        """Propose it anew. What goes on in it is stopped, and the owner is asked again."""
        self._must_be_on(task)
        with self._instead():
            self._stop_agent(task, "What was approved changed.")
            self._look_if_needed(task)
            changed = self.store.change(task, title=title, agreed=agreed, agents=agents)
            self.merging.put_away(task)
            self._could_not.pop(task, None)
            self._ready_at.pop(task, None)
            self._ask_to_start(task)
            return changed

    def _ask_to_start(self, task: str) -> None:
        """If that isn't approved or asked already. After an answer that was no yes, it's asked again."""
        work = self.store.work(task)
        if not workflow.why_not_ask(work, decisions.WORK):
            self._ask_for_a_yes(work)

    def _ask_for_a_yes(self, work: workflow.Work) -> Row:
        """What they said to an agent that never heard it doesn't count for the work as it's proposed now.
        So the question has it, or it would be gone without a word."""
        yes = [
            one["answered"] for one in work.decisions
            if one["kind"] == decisions.WORK and one["choices"] == [decisions.YES]
        ]
        now = [one["id"] for one in work.stages]
        said = [
            one for each in work.attempts if each["role"] != workflow.AE and each["stage"] not in now
            for one in self.store.waiting(self.store.talk_of(each["id"])["id"]) if one["made"] >= max(yes, default="")
        ]
        return self.store.ask_about(work.task["id"], decisions.WORK, also=_unheard(said))

    def network(self, task: str, on: bool) -> Row:
        """Whether the work may use it, before anything began. The owner is asked again to approve that."""
        work = self.store.work(task)
        if going.has_begun(work):
            raise AeError("That work has begun.", "If an agent needs the network, you're asked.")
        return self.change(task, agreed={**work.task["agreed"], "network": on})

    def files(self, task: str, stage: str = "", since: str = "") -> Row:
        """What changed: at one stage, or in all of the work as a reviewer sees it. At a stage that isn't
        over it's what is there now. With `since`, a commit that the owner was asked to merge, it's what
        this work changed after that."""
        work = self.store.work(task)
        if since:
            if stage or since not in going.asked_to_merge(work):
                raise AeError("You weren't asked about that commit.")
            return changed.apart(self.merging._main(work.task), since, work.sha, going._main_of(work))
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
            beside = self._beside
        self.trials.closing()
        self._halt.set()
        if beside:
            beside.stop()

    def join(self) -> None:
        if self._thread.ident:
            self._thread.join()
        with self._new:
            agent, beside = self._agent, self._beside
        if beside:
            beside.stop()
        if agent:
            agent.stop(AE_STOPPED)
        if beside:
            beside.join()
        self.trials.join()
        for _, span in self._waits.values():
            self.store.over(span, AE_STOPPED)
        self._waits.clear()

    def close(self) -> None:
        self.closing()
        self.join()

    # Its own thread.

    def _work(self) -> None:
        while True:
            with self._new:
                self._new.wait_for(lambda: self._woken or self._closing, self._patience())
                if self._closing:
                    return
                self._woken = False
            try:
                self.go_on()
            except Exception:  # such as a full disk. It tries again when something happens
                if not self._closing:
                    traceback.print_exc()

    def _patience(self) -> float | None:
        ends = [*self._ready_at.values(), *self._ticket_at.values()]
        return max(0.05, min(ends) - self.clock()) if ends else None

    def go_on(self) -> None:
        """Do all that can be done now."""
        while True:
            with self._new:
                self._new.wait_for(lambda: not self._wanted or self._closing)
                if self._closing:
                    return
            with self._acting:
                if not self._something():
                    return

    @contextmanager
    def _instead(self) -> Iterator[None]:
        """What the owner wants comes first. A step that takes long is stopped for it, and done again."""
        with self._new:
            self._wanted += 1
        self._halt.set()
        try:
            with self._acting:
                yield
        finally:
            with self._new:
                self._wanted -= 1
                if not self._wanted and not self._closing:
                    self._halt.clear()
            self.wake()

    # One thing.

    def _something(self) -> bool:
        """Do one thing. Whether there may be more."""
        for times in (self._ready_at, self._ticket_at):  # what's due needs no other reminder
            for task in [task for task, at in times.items() if at <= self.clock()]:
                times.pop(task)
        rows = self.store.tasks()
        self._sweep(rows)
        works = [
            self.store.work(one["id"]) for one in rows if one["state"] not in (workflow.DONE, workflow.DROPPED)
        ]
        works = [one for one in works if workflow.may_go_on(one)]
        for work in works:
            if not going.has_begun(work) and self._proposed(work):
                return True
        now = going.turn(works)
        self._forget_but(now.task["id"] if now else "")
        try:
            self._keep_waits(works, now)
        except Exception as error:  # nothing here depends on it
            self.store.cannot_time(error)
        if now and (self._as_chosen(now) or self._step(now)):
            return True
        return any([self._after(one["id"]) for one in rows if one["state"] == workflow.DONE and (
            one["tidied"] not in workflow.TIDIED or one["ticket_is"] != going.DONE)])

    def _keep_waits(self, works: list[workflow.Work], turn: workflow.Work | None) -> None:
        """How long each waits for anything but the owner. For them, the questions say it."""
        waits = {}
        for work in works:
            task, step = work.task["id"], workflow.next_step(work).do
            if work is turn:
                if step == workflow.START and workflow.at_limit(work) and self.clock() < self._ready_at.get(task, 0):
                    waits[task] = LIMIT
            elif workflow.approved(work) and step not in (workflow.OWNER, workflow.TRYING, workflow.OVER):
                waits[task] = OTHER_WORK
        for task, (what, span) in list(self._waits.items()):
            if waits.get(task) != what:
                self.store.over(span, FINISHED)
                del self._waits[task]
        for work in works:
            task = work.task["id"]
            if task in waits and task not in self._waits:
                # ae may have been busy when they said yes. It didn't wait yet when ae last looked.
                yes = [one for one in work.decisions if one["kind"] == decisions.WORK][-1]
                began = max(self._looked, yes["answered"]) if waits[task] == OTHER_WORK else ""
                self._waits[task] = waits[task], self.store.begins("wait", waits[task], task=task, began=began)
        self._looked = _now()

    def _forget_but(self, task: str) -> None:
        for kept in (self._ready_at, self.doing):
            for other in [one for one in kept if one != task]:
                kept.pop(other)

    def _sweep(self, rows: list[Row]) -> None:
        """Copies that a reviewer read in, from before ae ended. Once, as none is in use then."""
        if not self._swept:
            self._swept = True
            for one in rows:
                self.merging.put_away(one["id"])

    def _proposed(self, work: workflow.Work) -> bool:
        """The owner is asked, also if ae was killed just before. After a no, it's over."""
        task = work.task["id"]
        if workflow.next_step(work).do == workflow.ASK:
            self._ask_for_a_yes(work)
            return True
        asked = [one for one in work.decisions if one["kind"] == decisions.WORK][-1]
        if asked["state"] == "answered" and asked["choices"] == [decisions.NO]:
            self.store.drop(task, "You said no.")
            return True
        return False

    def _step(self, work: workflow.Work) -> bool:
        task, now = work.task["id"], workflow.next_step(work)
        self._ticket(work)
        with self._new:
            if self._beside and now.do != workflow.RUNNING:
                return False  # the worktree is as it should be only once the checks are over. They wake this
        if now.do != workflow.RUNNING and work.task["held"] and self._could_not.get(task) == work.task["held"]:
            return self._ask_what_to_do(work)  # or it would try the same over and over
        does = {
            workflow.ASK: self._ask, workflow.PLACE: lambda work: self.merging.place(task),
            workflow.START: self._start, workflow.SKIP_IT: lambda work: self.store.skip(task, now.stage),
            workflow.LOOK_AT_IT: lambda work: self.merging.look(task),
            workflow.CHECK: lambda work: self.merging.check(task), workflow.READ: self._read,
            workflow.FINISH: self._finish, workflow.ADD_ROUND: lambda work: self.store.another_round(task),
            workflow.RUNNING: self._running, workflow.OWNER: self._ask_what_to_do,
        }[now.do]
        try:
            if does(work) is False:
                return False
            if work.stage and work.stage["plan"]["role"] == workflow.REVIEWER and now.do in (workflow.FINISH, workflow.SKIP_IT):
                self.merging.put_away(task)
            if self.store.work(task) == work:
                raise AeError(f"ae doesn't get any further with this: {now.do} {now.stage or ''}.".replace(" .", "."))
        except checks.Stopped:
            return not self._closing
        except Exception as error:
            if self._closing:
                return False
            if not isinstance(error, AeError):
                traceback.print_exc()
                error = AeError(f"Something went wrong in ae: {error}")
            self._cannot(task, f"{error} {error.next_step or ''}".strip())
        finally:
            self.doing.pop(task, None)
        return True

    def _cannot(self, task: str, why: str) -> None:
        self.store.hold(task, why)
        self._could_not[task] = why

    def _ask(self, work: workflow.Work) -> Any:
        """For a yes to the work as it is now, or to merging it."""
        task = work.task["id"]
        if workflow.approved(work):
            if self.merging.catch_up(task):
                return True
            # No agent comes after this by itself, such as when they skipped the one that they said it to.
            return self.store.ask_about(task, decisions.MERGE, also=_unheard(self._not_heard(work)[0]))
        return self._ask_for_a_yes(work)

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
                usual = usual_choice(name, role)
                found.append({"tool": name, "model": usual.model, "effort": usual.effort,
                              "not_held": workers.not_held(tool)})
        return found

    def _read(self, work: workflow.Work) -> Any:
        """What the agent reported, as findings or as answers to them. If it's no use, that's on record."""
        last, report = work.last, work.last["said"]
        report = report if isinstance(report, Mapping) else {}
        kind = workflow.REVIEW if last["role"] == workflow.REVIEWER else workflow.ANSWERS
        try:
            if kind == workflow.REVIEW:
                return self.store.reviewed(last["id"], work.sha, *going.findings_of(report))
            return self.store.settled(last["id"], going.answers_to(work.to_answer, report))
        except AeError as error:
            return self.store.saw(work.task["id"], kind, work.sha, False, {"why": str(error)}, last["id"])

    def _finish(self, work: workflow.Work) -> Any:
        merged = work.stage["plan"]["role"] == workflow.AE
        return self.store.finish(work.task["id"], work.stage["name"], work.last["sha"] if merged else work.sha)

    def _running(self, work: workflow.Work) -> bool:
        with self._new:
            ours = self._agent and self._agent.attempt == work.going["id"]
            if ours and self._beside is None and not self._closing and self._agent.checks_too and workflow.checks_beside(work):
                self._beside = Beside(self, self._agent)
        if ours:
            return False
        # Something went wrong between saying so and doing it, or as it ended.
        self.store.ended(work.going["id"], workflow.FAILED, why="ae lost track of it.")
        return True

    # What the owner chose for work that couldn't go on.

    def _as_chosen(self, work: workflow.Work) -> bool:
        """Each answer is carried out once. If ae is killed in between it does so again, which changes nothing."""
        task = work.task["id"]
        asked = [one for one in work.decisions if one["kind"] == decisions.HELD and one["state"] == "answered"]
        if not asked or asked[-1]["told"]:
            return False
        one = asked[-1]
        # Stopping it counts whatever became of it. Anything else only for the stage that they were asked about.
        if one["choices"] == [workflow.DROP] or workflow.still_about(work, one):
            try:
                self._do_as_chosen(work, one)
            except checks.Stopped:
                return not self._closing
            except AeError as error:
                self._cannot(task, f"{error} {error.next_step or ''}".strip())
        self.store.told(one["id"])
        return True

    def _do_as_chosen(self, work: workflow.Work, asked: Row) -> None:
        task, (chose,) = work.task["id"], asked["choices"]
        if work.going or self._beside:  # it had just gone on by itself
            if chose == workflow.AGAIN:
                return
            self._stop_agent(task, "You chose something else.")
            self._look_if_needed(task)
            work = self.store.work(task)
        if chose == workflow.DROP:
            self._drop(task, "You stopped it.")
        elif chose == decisions.SKIP:
            if not workflow.why_not_ask(work, decisions.SKIP):
                self.store.ask_about(task, decisions.SKIP)
        elif chose.startswith(workflow.USE):
            self._look_if_needed(task)
            self.store.swap(task, asked["id"])
            self._could_not.pop(task, None)
            self._ready_at.pop(task, None)
        else:
            self._carry_on(task)

    def _carry_on(self, task: str) -> None:
        self._ready_at.pop(task, None)
        self._could_not.pop(task, None)
        self.store.carry_on(task)
        work = self.store.work(task)
        if not work.task["base"]:
            return self._ask_to_start(task)
        if workflow.next_step(work).do != workflow.OWNER or not workflow.why_it_waits(work):
            return
        kind = workflow.to_ask_again(work)
        if kind:
            if kind != decisions.MERGE or not self.merging.catch_up(task):
                self.store.ask_about(task, kind)
            return
        # Whatever it was about, someone may have put it right since.
        self._stop_agent(task, "")
        self.merging.look(task)
        work = self.store.work(task)
        ran = work.seen(workflow.CHECKS, sha=work.sha)
        if ran and not ran["passed"] and work.look and work.look["passed"]:
            self.merging.check(task)

    def _look_if_needed(self, task: str) -> None:
        work = self.store.work(task)
        if work.last and not work.going and workflow.why_not_change(work):
            self._stop_agent(task, "")
            self.merging.look(task)

    def _drop(self, task: str, why: str) -> None:
        work = self.store.work(task)
        if work.last and work.last["role"] == workflow.AE and workflow.why_not_drop(work):
            self.merging.look(task)  # it may be merged by now
        self.store.drop(task, why)
        self.merging.put_away(task)

    # Agents.

    def _start(self, work: workflow.Work) -> Any:
        task, stage = work.task["id"], work.stage
        if stage["plan"]["role"] == workflow.AE:
            return self.merging.merge(task) or True
        if workflow.at_limit(work) and self.clock() < self._ready_at.get(task, 0):
            return self._ask_what_to_do(work)  # it goes on by itself then, and the owner can choose not to wait
        before = self._goes_on_from(work)
        waiting, answers = self._not_heard(work)
        more = [*(going.told_by_owner(one["text"]) for one in waiting), *(_answer_told(one) for one in answers)]
        known = self._told_before(work)
        more = [*([going.told_before(known)] if known else []), *more]
        copy = self.merging.copy(task) if stage["plan"]["role"] == workflow.REVIEWER else None
        if copy:
            more = [going.about_copy(copy.tests_run), *more]
        asked = going.asked_to_go_on(work, more) if before else going.asked(work, more)
        attempt = self.store.start(task, work.sha, before)
        agent = Agent(self, work, attempt, asked, [one["id"] for one in waiting], [one["id"] for one in answers])
        with self._new:
            self._agent = agent
        agent.begin(self._job(work, attempt, asked, copy))
        return True

    def _job(self, work: workflow.Work, attempt: Row, asked: str, copy: copies.Copy | None) -> workers.Job:
        agreed, plan = work.task["agreed"], work.stage["plan"]
        project = self.store.project_of(work.task["conversation"])
        standing = decisions.standing_yeses(self.store.decisions(project["id"]))
        # The owner approved the checks with the work.
        checks_too = commands.may_stand(agreed["checks"])
        return workers.Job(
            role=plan["role"], name=f"{work.task['branch']}-{'-'.join(work.stage['name'].split())}",
            folder=copy.folder if copy else Path(work.task["worktree"]), asked=asked, tool=plan["tool"], model=plan["model"],
            effort=plan["effort"], network=workflow.may_use_network(work),
            session=attempt["sessions"][-1] if attempt["sessions"] else "",
            standing=[*standing, *([checks_too] if checks_too else [])], merges="fits" in plan["shows"],
            copy_of=copy.of if copy else None, python_path=copy.python_path if copy else (),
        )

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
            return self._agent if self._agent and self._agent.talk == conversation else None

    def _stop_agent(self, task: str, why: str) -> None:
        """And the checks beside it. Both are over once this is."""
        with self._new:
            agent, beside = (one if one and one.task == task else None for one in (self._agent, self._beside))
        if beside:
            beside.stop()
        if agent:
            agent.stop(why)
        if beside:
            beside.join()

    def _over(self, agent: Agent) -> None:
        with self._new:
            if self._agent is agent:
                self._agent = None
        self.wake()

    def _checked(self, beside: Beside) -> None:
        with self._new:
            if self._beside is beside:
                self._beside = None
        self.wake()

    def does(self, task: str) -> str:
        """What ae itself does for it right now, in words."""
        beside = self._beside
        return self.doing.get(task, "") or (beside.line if beside and beside.task == task else "")

    # Around the work.

    def _ticket(self, work: workflow.Work) -> None:
        """Its status, at the points that go with the work. If that fails the work goes on all the same."""
        task, wanted = work.task["id"], going.ticket_status(work)
        if wanted == work.task["ticket_is"] or not wanted or self.clock() < self._ticket_at.get(task, 0):
            return
        self._ticket_at.pop(task, None)
        try:
            project = self.store.project_of(work.task["conversation"])
            tickets_of(project).set_status(work.task["ticket"], wanted)
        except Exception as error:
            if not isinstance(error, AeError):
                traceback.print_exc()
            self._ticket_at[task] = self.clock() + TICKET_AGAIN
            return
        self.store.after(task, ticket_is=wanted)

    def _after(self, task: str) -> bool:
        """What's left once it's merged. Nothing waits for it."""
        with suppress(AeError):
            self._ticket(self.store.work(task))
        work = self.store.work(task)
        chose = workflow.what_of_folder(work)
        once = [one["id"] for one in work.decisions if one["state"] == "answered"][-1]  # again after each answer
        if once in self._tidied or work.task["tidied"] in workflow.TIDIED:
            return False
        self._tidied.add(once)
        try:
            if chose == decisions.KEEP:
                how = "kept"
            elif chose != decisions.DELETE:
                with timed(self.store, "tidy", task=task):
                    self.merging.tidy(task)
                how = "yes"
            elif self._delete(task, workflow.about(work, decisions.FOLDER)["files"]):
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
        if how not in workflow.TIDIED:
            self._ask_about_folder(task)
        return False

    def _delete(self, task: str, files: list[Row]) -> bool:
        with timed(self.store, "tidy", task=task) as took:
            gone = self.merging.delete(task, files)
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

    def _tells(self, line: str) -> None:
        """What `merging` does right now. It's only for that moment, so it isn't kept."""
        with suppress(AeError):
            works = [self.store.work(one["id"]) for one in self.store.tasks() if one["state"] != workflow.DROPPED]
            now = going.turn(works)
            if now:
                self.doing[now.task["id"]] = line


class Agent:
    """One attempt at a stage by an agent, for as long as it goes on."""

    def __init__(
        self, works: Works, work: workflow.Work, attempt: Row, asked: str, entries: Sequence[str],
        answers: Sequence[str],
    ) -> None:
        self._works, self._store = works, works.store
        self.task, self.attempt, self.role = work.task["id"], attempt["id"], attempt["role"]
        self.talk = self._store.talk_of(attempt["id"])["id"]
        self._row = self._store.begin_session(self.talk, attempt["tool"], asked)["id"]
        self._entries, self._answers = entries, answers  # what it was told, and may not have heard yet
        self.sent: list[str] = []  # of what the owner said since it began
        self.sending = threading.Lock()
        self._there = threading.Event()  # its worker
        self._worker: workers.Worker | None = None
        self._why_stopped = ""
        self._began = False
        self.checks_too = True  # beside it, unless that couldn't be done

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

    def answer(self, decision: Row) -> None:
        answers = self._store.answers(decision["session"], decision["ask"])
        if decision["session"] == self._row and answers:
            with suppress(AeError):  # it doesn't wait for it any more. It's told as news, if it goes on
                self._worker.answer(decision["ask"], as_answer(answers))

    # In its worker's thread.

    def _hear(self, event: sessions.Event) -> None:
        self._there.wait()
        if isinstance(event, workers.Outcome):
            try:
                self._ended(event)
            finally:
                self._works._over(self)
            return
        if isinstance(event, sessions.Asks) and self._stands(event):
            with suppress(sessions.Closed, sessions.Over):
                self._worker.answer(event.id, sessions.Answer(yes=True))
            return
        told = event.as_data()
        if self._stopped:  # so nobody else did
            if isinstance(event, sessions.TurnEnded):
                told.update(how=AE_STOPPED if self._stopped == AE_STOPPED else sessions.INTERRUPTED, why="")
            elif isinstance(event, sessions.Ended):
                told["why"] = ""
        self._store.record(self._row, told)
        if isinstance(event, sessions.Began):
            self._began = True
            now = self._store.attempt(self.attempt)
            if now["state"] != workflow.GOING:  # such as a reviewer that isn't new. This ends it
                raise AeError(now["why"])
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

    def _ended(self, outcome: workers.Outcome) -> None:
        works = self._works
        state, how, why = going.how_it_ended(outcome.how, outcome.why, self.role, outcome.report, self._stopped)
        if how == workflow.LIMIT:
            now = works.clock()
            works._ready_at[self.task] = outcome.until if outcome.until > now else now + LIMIT_AGAIN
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
        return commands.stands(asks.text, decisions.standing_yeses(made))


class Beside:
    """The checks of the commit that a reviewer is reading, in a thread of their own. What they gave is
    on record at once. If they can't run now they do later, once the review is over."""

    def __init__(self, works: Works, agent: Agent) -> None:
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
    ) -> None:
        super().__init__(store)
        self.works = Works(store, tool, clock, tried=self._tried)
        self.leads = Leads(store, tool, clock, self.works)

    def said(self, conversation: str) -> None:
        (self.works if self._is_a_workers(conversation) else self.leads).said(conversation)

    def answered(self, decision: Row) -> None:
        if self._is_a_workers(decision["conversation"]):
            return self.works.answered(decision)
        if decision["kind"] in decisions.ABOUT_WORK:
            self.works.wake()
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
        return whose.take_back(entry)

    def _tried(self, yes: Row) -> None:
        """The lead gets the owner's yes only now, with what came of the checks."""
        if hasattr(self, "leads"):  # one that begins later looks for itself
            self.leads.answered(yes)

    def retry(self, decision: str, part: str) -> None:
        if self.store.decision(decision)["kind"] == decisions.SWITCH:
            return self.works.trials.again(decision)
        self.leads.retry(decision, part)

    def building(self, project: str) -> Row:
        return building.seen(self.store.project(project))

    def anyway(self, decision: str) -> None:
        self.store.anyway(decision)
        self.works.wake()

    def switch_off(self, project: str) -> None:
        self.works.switch_off(project)

    def hold(self, task: str) -> None:
        self.works.hold(task)

    def carry_on(self, task: str) -> None:
        self.works.carry_on(task)

    def drop(self, task: str, why: str = "") -> None:
        self.works.drop(task, why)

    def use(self, task: str, role: str, tool: str, model: str = "", effort: str = "") -> None:
        work = self.store.work(task)
        self.works.change(task, agents=with_tool(work, role, tool, model, effort))

    def network(self, task: str, on: bool) -> None:
        self.works.network(task, on)

    def tools(self) -> list[Row]:
        found = []
        for name in sessions.NAMES:
            tool = self.works.tool(name)
            there = tool.find() is not None
            found.append({"name": name, "label": tool.label, "there": there,
                          "install": "" if there else tool.how_to_install, "not_held": workers.not_held(tool),
                          **_offered(name),
                          "usual": {role: vars(usual_choice(name, role)) for role in workflow.AGENTS}})
        return found

    def files(self, task: str, stage: str = "", since: str = "") -> Row:
        return self.works.files(task, stage, since)

    def doing(self, task: str) -> str:
        return self.works.does(task)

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
    agents = workflow.agents_now(work)
    whose = workflow.REVIEWS if role == workflow.REVIEWER else (role,)
    if not set(whose) <= set(agents) or tool not in workflow.TOOLS:
        raise AeError(f"ae has no {role} with {tool}.")
    usual = usual_choice(tool, workflow.BUILDER if role == workflow.BUILDER else workflow.REVIEWER)
    return {**agents, **{one: {"tool": tool, "model": model or usual.model, "effort": effort or usual.effort}
                         for one in whose}}


def _unheard(said: list[Row]) -> str:
    words = " ".join(f"“{one['text'].strip()}”" for one in said)
    return f"No agent heard what you said last: {words}" if words else ""


def _answer_told(one: Row) -> str:
    return f"The owner answered “{one['question']}”: {decisions.answer_to(one)}"
