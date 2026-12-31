"""One piece of work with everything real but the AI tools, the checks and GitHub.

The agents live in the tests' own process, and do what a test says. The engine only goes on when it's
told, so a test sees each moment, and can end ae at any of them.
"""

import subprocess
import threading
from pathlib import Path

import patience
from simulated_leads import Simulated

from ae import sessions, tickets
from ae.rules import designs, switch, workflow
from ae.service import times
from ae.service.desk import tickets_of
from ae.service.store import Store, _now
from ae.service.work import Works

AGREED = {
    "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."], "checks": "make check",
    "repo": "shop", "into": "main", "lands": "laptop",
}
AGENTS = {"builder": {"tool": "claude", "model": "big", "effort": "high"},
          "reviewer": {"tool": "codex", "model": "auto", "effort": "auto"}}
BUILT = {"summary": "It shuts now.", "finished": True, "unchecked": [], "left": [], "answers": []}
FINE = {"summary": "It's fine.", "findings": [], "unchecked": ["Whether it shuts in the wind."]}
MUST = {"weight": "must fix", "place": "gate.txt:1", "text": "It squeaks.", "fix": "Oil it."}


DESIGNER = {"tool": "claude", "model": "big", "effort": "high"}
PAGE = "<!doctype html>\n<h1>The gate</h1>\n"


def drew(count=1, **more):
    """What a designer reports."""
    designs = [{"name": f"Way {key}", "line": f"What {key} is.", "good": "Quick.", "bad": "Small.", "look": ["Press it."]} for key in "ABC"[:count]]
    return {"summary": "They're drawn.", "finished": True, "designs": designs, "pick": "" if count == 1 else "B",
            "why": "It's the quickest.", "unchecked": ["Nobody has seen it."], "left": [], **more}


def switched_on(store, chat, agreed, **outcome):
    """The owner said yes to building there, just as `agreed` has it, and the checks passed when ae tried them."""
    about = {"leaves_out": "", "setup": "", "network": False,
             **{name: value for name, value in agreed.items() if name in switch.SAME}}
    on = store.switched(store.project_of(chat)["id"]).get(about["repo"])
    if on and all(on["about"].get(name, "") == about.get(name, "") for name in switch.SAME):
        return on["id"]
    asked = store.offer(chat, about)["id"]
    store.answer(asked, ["yes"])
    store.outcome(asked, "try", {"state": "passed", "seconds": 1.0, **outcome})
    return asked


def a_moment_later():
    """What comes next is on record as later. A yes in the same millisecond as the press that lets it count is refused."""
    then = _now()
    patience.until(lambda: _now() > then, _now, _now, "the clock")


def how_far(store, works, task):
    """Where one piece of work stands, for when it doesn't get there."""
    work, lane = store.work(task["id"]), works._lane(task["id"])
    stages = ", ".join(f"{one['name']}: {one['state']}" for one in work.stages)
    asked = [one["kind"] for one in store.state()["decisions"] if one["task"] == task["id"] and one["state"] == "open"]
    agent = lane.agent  # once, as it can be gone at the next look
    agent = agent and f"{agent.role}, asks: {agent.asks() or 'nothing'}, stopped: {agent._stopped or 'no'}"
    return (f"{task['title']}, {task['state']}. {stages}. Next: {workflow.next_step(work)}. At work: {work.going}. "
            f"ae itself: {works.does(task['id'])}. Its agent: {agent}. Checks beside it: {bool(lane.beside)}. "
            f"Has a place: {lane.has_place}, at a step: {lane.in_step}. Waits for: {task['turn']}. "
            f"Held for: {task['held']}, {lane.could_not}. Open questions: {asked}")


class Tools:
    """Claude Code and Codex, each with sessions of its own. `does(session, text)` is what an agent does."""

    def __init__(self):
        self.each, self.does, self.number = {}, None, 0
        for name in ("claude", "codex"):
            tool = self.each[name] = Simulated()
            tool.name, tool.label = name, {"claude": "Claude Code", "codex": "Codex"}[name]
            tool.answer = lambda session, text: self.does(session, text)
            tool._open = self._opens(name, tool._open)

    def _opens(self, name, really):
        def _open(start, session):
            opened = really(start, session)
            if not session:  # two tools never have the same id
                self.number += 1
                opened.id = f"{name}-{self.number}"
                opened._events.get()
                opened._tell(sessions.Began(opened.id))
            return opened
        return _open

    def __call__(self, name):
        return self.each[name]

    @property
    def opened(self):
        return [one for tool in self.each.values() for one in tool.opened]


class Bench:
    """The owner, ae and what's outside of it."""

    def __init__(self, path, repo, commit):
        self.path, self.repo, self.commit = path, repo, commit
        self.tools, self.now, self.says = Tools(), 1000.0, {"work": ["yes"], "merge": ["yes"]}
        self.finds, self.reviewed = [[MUST], []], 0  # what each review comes to
        self.tools.does = self.does
        self.seconds = 0.0
        self.asked = []  # what each agent was asked, with its stage
        self.screens = []  # what each review of a flow's fix says of screens. "no" once these are used up
        self.sensitive = []  # and of money, data, security and sign-in, the same way
        self.needs = []  # what each builder and reviewer of back end work says of needing a screen. No once used up
        self.open()

    def open(self):
        self.store = Store(self.path)
        self.store._db.execute("PRAGMA synchronous = OFF")
        self.works = Works(self.store, self.tools, lambda: self.now, runs=False)
        self.works.merging._clock = self.clock

    def clock(self):
        """For GitHub's checks. Each look at it is ten seconds later."""
        self.seconds += 10
        return self.seconds

    def close(self):
        self.works.close()
        self.store.close()

    def again(self):
        """ae ends as it should, and starts once more."""
        self.close()
        self.open()

    def killed(self):
        """ae is gone from one moment to the next, with its agents. None of it can save anything more."""
        self.store.close()
        self.works.close()
        self.open()

    # What the owner does

    def propose(self, title="The gate", ticket=None, **more):
        projects = self.store.state()["projects"]
        chat = (self.store.state()["conversations"][0]["id"] if projects else
                self.store.make_project("Shop", [str(self.repo)])["conversation"]["id"])
        if ticket is None:
            ticket = self.tickets.new(tickets.Draft(title)).id
        switched_on(self.store, chat, {**AGREED, **more})
        task = self.store.propose(chat, ticket=ticket, title=title, agreed={**AGREED, **more}, agents=AGENTS)["id"]
        self.task = getattr(self, "task", None) or task
        return task

    @property
    def chat(self):
        """The talk with the lead, in a project that's made for it."""
        there = self.store.state()["conversations"]
        return there[0]["id"] if there else self.store.make_project("Shop", [str(self.repo)])["conversation"]["id"]

    def wants_designs(self, count=1, title="The gate", ticket="", **more):
        """The lead asks for them. Nobody said yes to anything, and work needn't be on."""
        agreed = {"what": "How the gate looks.", "count": count, "right": [], "checks": "", "setup": "", "repo": "shop", "into": "main",
                  "lands": "laptop", **more}
        self.task = self.store.ask_for_designs(self.chat, ticket=ticket, title=title, agreed=agreed, agent=DESIGNER)["id"]
        return self.task

    def wants_changed(self, said, name="The gate", start=1, count=1, **more):
        """The lead has it changed, on what the owner said."""
        about = {"what": "How the gate looks now.", "changes": "The latch is A's.", "stays": "The rest is B's.", "unsure": "", **more}
        self.task = self.store.ask_for_change(self.chat, name=name, start=start, said=said, count=count, **about)["id"]
        return self.task

    def owner_says(self, words):
        """And the lead has it. It's later than what came before, and what comes next is later still."""
        a_moment_later()
        id = self.store.say(self.chat, words, "")["id"]
        self.store.given(id, self._session())
        a_moment_later()
        return id

    def _session(self):
        its = [one["id"] for one in self.store.state()["sessions"] if one["conversation"] == self.chat]
        return its[-1] if its else self.store.begin_session(self.chat, "claude")["id"]

    @property
    def sets(self):
        return self.store.state()["design_sets"]

    @property
    def tickets(self):
        return tickets_of(self.store.state()["projects"][0])

    @property
    def ticket(self):
        return self.tickets.show(self.work.task["ticket"])

    @property
    def work(self):
        return self.store.work(self.task)

    @property
    def at_work(self):
        """The work that an agent is at now."""
        return next(one for one in (self.store.work(each["id"]) for each in self.store.tasks()) if one.going)

    @property
    def folder(self):
        return self.repo.parent / f"{self.repo.name}-{self.work.task['branch']}"

    def open_questions(self):
        return [one for one in self.store.state()["decisions"] if one["state"] == "open"]

    def question(self, kind=None):
        (asked,) = [one for one in self.open_questions() if kind in (None, one["kind"])]
        return asked

    def answer(self, kind, *choices, words=""):
        self.works.answered(self.store.answer(self.question(kind)["id"], list(choices), words))

    # What agents do

    def git_add(self, folder):
        for words in (("add", "-A"), ("commit", "-qm", "All")):
            subprocess.run(["git", *words], cwd=folder, check=True)

    def does(self, session, text):
        self.asked.append((session, text))
        stage = self.at_work.stage["name"]
        if self.at_work.going["role"] == "builder":
            self.builds(session, stage)
        elif self.at_work.going["role"] == "designer":
            self.draws(session)
        else:
            self.reviews(session, stage)

    def builds(self, session, stage, **report):
        self.commit(session.start.folder, "gate.txt", f"shut {len(self.asked)} {stage}\n")
        answers = [{"finding": str(number), "state": "fixed", "came": "Oiled it."}
                   for number, _ in enumerate(self.at_work.to_answer, 1)]
        self.reports(session, {**BUILT, "answers": answers, **report})

    def draws(self, session, **report):
        """It only writes. ae commits what it drew."""
        agreed = self.at_work.task["agreed"]
        for file in designs.files(agreed["count"], designs.version_of(agreed)):
            (session.start.folder / agreed["folder"] / file).write_text(f"{PAGE}<p>{file}</p>\n", encoding="utf-8")
        self.reports(session, drew(agreed["count"], **report))

    def reviews(self, session, stage):
        number = sum(one["kind"] == "review" and one["passed"] for one in self.at_work.evidence)
        report = {**FINE, "findings": self.finds[number] if number < len(self.finds) else []}
        if "changes_screen" in next(one for one in session.start.tools if one.name == "report").takes["properties"]:
            report["changes_screen"] = self.screens.pop(0) if self.screens else "no"
            report["sensitive"] = self.sensitive.pop(0) if self.sensitive else "no"
        self.reports(session, report)

    def takes(self, key="A", version=1, name="The gate", ticket=None, loose=(), title="", **more):
        """The owner wants that one, and the lead puts it to them. Nothing is built before they press."""
        agreed = {**AGREED, **more}
        switched_on(self.store, self.chat, agreed)
        ticket = ticket or self.tickets.new(tickets.Draft(title or name)).id
        agreed |= self.store.to_build(self.chat, name, version, key, loose)
        self.task = self.store.propose(self.chat, ticket=ticket, title=title or name, agreed=agreed, agents=AGENTS)["id"]
        return self.task

    def reports(self, session, report):
        form = next(one for one in session.start.tools if one.name == "report").takes["properties"]
        if "needs_screen" in form:
            report = {"needs_screen": self.needs.pop(0) if self.needs else False, **report}
        if "differs" in form:  # it's built from a design
            report = {"differs": ["The latch is grey. The project has no blue."], **report}
        worked, told = session.uses("report", **report)
        assert worked, told
        session.says(report["summary"])

    # And ae

    def goes_on(self):
        """Until it waits for the owner, or for an agent that isn't done."""
        for _ in range(200):
            self.works.go_on()
            agent, beside = self.agent, self.beside
            if agent:
                self.until(lambda: agent._worker.outcome, "the end of the agent")
            if beside:
                self.until(lambda: not beside._thread.is_alive(), "the end of the checks")
            reading = self.works.readings.going()
            if reading:
                self.until(lambda: not any(one.is_alive() for one in reading), "the end of the reading")
            if not agent and not beside and not reading:
                with self.works._new:
                    if not self.works._woken:
                        return
                    self.works._woken.clear()
        raise AssertionError(f"it never ends: {workflow.next_step(self.work)}")

    @property
    def agent(self):
        """One that is at work now."""
        return next((one.agent for one in self.works._all_lanes() if one.agent), None)

    @property
    def beside(self):
        return next((one.beside for one in self.works._all_lanes() if one.beside), None)

    def begins(self):
        """Until an agent is at work that isn't done by itself."""
        before = self.tools.opened
        self.works.go_on()
        assert self.agent, workflow.next_step(self.work)
        self.until(lambda: [one for one in self.tools.opened if one not in before and one.got])
        return next(one for one in self.tools.opened if one not in before)

    def goes_all_the_way(self):
        for _ in range(30):
            self.goes_on()
            asked = self.open_questions()
            if not asked:
                break
            for one in asked:
                self.answer(one["kind"], *self.says[one["kind"]])
        assert self.work.task["state"] == "done", workflow.next_step(self.work)

    def times_are_right(self):
        """Now that all is over, everything has an end, or says why nobody knows it."""
        rows = times.read(self.path)
        assert {"work", "stage", "try", "session", "turn", "question", "worktree", "checks", "merge", "tidy"} <= {
            one["kind"] for one in rows}
        assert not [one for one in rows if one["how"] == "going"]
        assert not [one for one in rows if one["seconds"] == "" and not one["note"].startswith((times.LOST, times.NOT_KEPT))]

    def says_a_bit(self, session):
        """Something, in the middle of its turn."""
        session._said("bit", "I'm on it.")
        self.until(lambda: self.store.has_worked(self.at_work.going["id"]))

    def until(self, true, what="that"):
        return patience.until(true, lambda: self.store._db.total_changes, self.stood, what)

    def stood(self):
        """How far each piece of work is, to see whether it stood still or was only slow."""
        return "\n".join(how_far(self.store, self.works, one) for one in self.store.tasks())

    def stages(self):
        return [(one["name"], one["state"]) for one in self.work.stages]


class Several(Bench):
    """More than one piece of work, in more than one repo. What's asked of it here, such as `work`, is of `task`,
    which each thread has for itself: an agent's is the one that it works on."""

    def __init__(self, *args):
        self.each, self.here = {}, threading.local()  # work -> its repo
        super().__init__(*args)

    @property
    def task(self):
        return self.here.task

    @task.setter
    def task(self, task):
        self.here.task = task

    def wants(self, title, repo, touches="", **more):
        """Propose it, in the project of that repo."""
        name = f"Project {repo.name}"
        project = next((one for one in self.store.state()["projects"] if one["name"] == name), None)
        project = project or self.store.make_project(name, [str(repo)])["project"]
        chat = next(one["id"] for one in self.store.state()["conversations"] if one["project"] == project["id"])
        ticket = tickets_of(project).new(tickets.Draft(title, touches=touches)).id
        agreed = {**AGREED, "repo": repo.name, **more}
        switched_on(self.store, chat, agreed)
        self.task = self.store.propose(chat, ticket=ticket, title=title, agents=AGENTS, agreed=agreed)["id"]
        self.each[self.task] = repo
        return self.task

    def about(self, session):
        """The work of an agent, by its folder. A reviewer is in a copy that's named after it."""
        folder = session.start.folder.name.split("-review")[0]
        return next(one["id"] for one in self.store.tasks() if one["worktree"] and Path(one["worktree"]).name == folder)

    @property
    def at_work(self):
        return self.work

    @property
    def folder(self):
        repo = self.each[self.task]
        return repo.parent / f"{repo.name}-{self.work.task['branch']}"

    @property
    def tickets(self):
        return tickets_of(self.store.project_of(self.work.task["conversation"]))


def works_as_asked(commit):
    """What `Tools` do, for whoever has no `Bench`: a builder commits, and a reviewer finds nothing."""
    def does(session, text):
        report = next((one for one in session.start.tools if one.name == "report"), None)
        if report is None:  # the lead
            return session.says("Hm.")
        building = "finished" in report.takes["properties"]
        if building:
            commit(session.start.folder, "gate.txt", "shut\n")
        worked, told = session.uses("report", **(BUILT if building else FINE))
        assert worked, told
        session.says("It shuts now.")
    return does
