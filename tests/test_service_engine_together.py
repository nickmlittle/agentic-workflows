"""Several pieces of work at once: who goes on, what each waits for, and that nothing done to one touches another."""

import re
import shutil
import threading
from pathlib import Path

import patience
import pytest
from simulated_work import AGENTS, AGREED, BUILT, FINE, Bench, switched_on
from outside import commit, github, programs, ran  # noqa: F401

from ae import sessions, settings, tickets
from ae.errors import AeError
from ae.service.desk import in_lines, tickets_of
from ae.service.work import Works

pytestmark = [pytest.mark.git, pytest.mark.usefixtures("asks_first")]


class Together(Bench):
    """Two projects. An agent goes on until a test ends its turn, unless its work is in `quick`, or all is."""

    quick, all_quick = (), False

    def begin(self):
        self.other = self.repo.with_name("pond")
        shutil.copytree(self.repo, self.other)
        self.chats = {}
        for repo in (self.repo, self.other):
            made = self.store.make_project(repo.name, [str(repo)])
            self.chats[repo.name] = made["conversation"]["id"]
            switched_on(self.store, self.chats[repo.name], {**AGREED, "repo": repo.name})
        self.at = {}  # each that's at work now, by its work
        self.tools.does = self.takes_its_time

    def takes_its_time(self, session, text):
        task = self.task_of(session)
        if self.all_quick or task in self.quick:
            return self.well(session, task)
        self.at[task] = session

    def task_of(self, session):
        """By its folder. A reviewer is in a copy that's named after it."""
        folder = session.start.folder.name.split("-review")[0]
        return next(one["id"] for one in self.store.tasks() if one["worktree"] and Path(one["worktree"]).name == folder)

    def well(self, session, task):
        going = self.store.work(task).going
        if going["role"] == "reviewer":
            return self.reports(session, FINE)
        title = self.store.work(task).task["title"]
        name = f"{title}-{self.store.work(task).stage['name']}.txt".replace(" ", "-")
        self.commit(session.start.folder, name, f"{len(self.tools.opened)}\n")
        self.reports(session, BUILT)

    def ends(self, task):
        """Its agent does what it should."""
        session = self.at.pop(task)
        worker = self.works._lane(task).agent._worker
        self.well(session, task)
        self.until(lambda: worker.outcome, "the end of the agent")

    def wants(self, *titles, project=None, touches="", approved=True):
        """Pieces of work that the owner said yes to, in that order."""
        project = project or self.repo.name
        row = next(one for one in self.store.state()["projects"] if one["name"] == project)
        made = []
        for title in titles:
            ticket = tickets_of(row).new(tickets.Draft(title, touches=touches)).id
            made.append(self.store.propose(
                self.chats[project], ticket=ticket, title=title, agents=AGENTS,
                agreed={**AGREED, "repo": project})["id"])
        self.works.go_on()
        if approved:
            for task in made:
                self.says_yes(task)
            self.settles()
        return made if len(made) > 1 else made[0]

    def asks(self, task, kind=None):
        found = [one for one in self.open_questions() if self.whose(one) == task and kind in (None, one["kind"])]
        return found[0] if found else None

    def whose(self, decision):
        return decision["task"] or self.works.task_of(decision["conversation"])

    def says_yes(self, task, kind="work", choice="yes"):
        self.works.answered(self.store.answer(self.asks(task, kind)["id"], [choice]))

    def settles(self):
        """Until nothing more happens unless an agent does something."""
        for _ in range(100):
            self.works.go_on()
            self.until(lambda: all(one.agent is None or one.task in self.at or one.agent._worker.outcome
                                   for one in self.works._all_lanes()))
            for one in self.works._all_lanes():
                if one.beside:
                    one.beside.join()
            with self.works._new:
                if not self.works._woken:
                    return
                self.works._woken.clear()
        raise AssertionError("it never ends")

    def to_the_merge(self, *tasks):
        self.quick = tasks
        for task in tasks:
            if task in self.at:
                self.ends(task)
        self.settles()
        assert all(self.asks(task, "merge") for task in tasks)

    def goes(self):
        """Those that have an agent."""
        return {one.task for one in self.works._all_lanes() if one.agent}

    def why(self, task):
        return (self.store.work(task).task["turn"] or {}).get("words", "")

    def state(self, task):
        return self.store.work(task).task["state"]


def wonders(session, words):
    """It asks the owner which of two, which is what an agent can still ask."""
    wonders.number = getattr(wonders, "number", 0) + 1
    session._ask(sessions.Asks(f"which-{wonders.number}", sessions.CHOICE, text=words,
                               questions=({"question": words, "options": [{"label": "Red", "detail": ""}, {"label": "Blue", "detail": ""}], "many": False},)))


@pytest.fixture
def bench(home, repo, commit, programs, ran):  # noqa: F811
    bench = Together(home / "service" / "ae.db", repo, commit)
    bench.begin()
    yield bench
    bench.close()


# Who goes on


def test_three_go_on_at_once_and_the_fourth_says_what_it_waits_for(bench):
    one, two, three = bench.wants("Gate", "Shed", "Wall")
    four = bench.wants("Pond", project="pond")
    assert bench.goes() == {one, two, three}
    folders = {bench.store.work(task).task["worktree"] for task in (one, two, three)}
    assert len(folders) == 3 and not bench.store.work(four).task["base"]
    assert bench.why(four) == "It waits its turn. Three others are at it now."
    assert bench.why(four) in in_lines(bench.store, bench.store.work(four).task["project"])[1]
    bench.works.hold(two)
    bench.settles()
    assert bench.goes() == {one, three, four} and not bench.why(four)


@pytest.mark.parametrize("most", [1, 3, 6, 9])
def test_the_owner_sets_how_many(bench, most):
    settings.save_settings(settings.Settings(agents_at_once=most))
    tasks = bench.wants("Gate", "Shed", "Wall", "Hinge", "Latch", "Post", "Rail")
    assert bench.goes() == set(tasks[:min(most, 6)])
    assert all(bench.why(task).startswith("It waits its turn") for task in tasks[min(most, 6):])


def test_a_smaller_number_ends_nothing_and_counts_from_the_next_on(bench):
    one, two, three = bench.wants("Gate", "Shed", "Wall")
    settings.save_settings(settings.Settings(agents_at_once=1))
    four = bench.wants("Pond", project="pond")
    assert bench.goes() == {one, two, three}
    bench.works.hold(one)
    bench.works.hold(two)
    bench.settles()
    assert bench.goes() == {three} and bench.why(four) == 'It waits its turn, until "Wall" is over or waits for you.'


def test_a_project_with_much_to_do_leaves_a_place_for_another(bench):
    tasks = bench.wants("Gate", "Shed", "Wall", "Hinge")
    other = bench.wants("Pond", project="pond")
    bench.works.hold(tasks[0])
    bench.settles()
    assert bench.goes() == {tasks[1], tasks[2], other}


def test_one_that_waits_for_the_merge_gives_its_place_and_its_merge_comes_first(bench):
    settings.save_settings(settings.Settings(agents_at_once=1))
    one, two, three = bench.wants("Gate", "Shed", "Wall")
    bench.to_the_merge(one)
    assert bench.goes() == {two}
    bench.says_yes(one, "merge")
    bench.settles()
    assert bench.goes() == {two} and "It waits its turn" in bench.why(one)
    bench.works.hold(two)
    bench.settles()
    assert bench.state(one) == "done" and bench.goes() == {three}


@pytest.mark.parametrize("room", [True, False])
def test_an_agent_that_asks_gives_its_place_and_hears_the_answer_once_it_has_one_again(bench, room):
    one, two, three = bench.wants("Gate", "Shed", "Wall")
    four = bench.wants("Pond", project="pond")
    session = bench.at[one]
    wonders(session, "make water")
    bench.until(lambda: bench.asks(one))
    bench.settles()
    assert bench.goes() == {one, two, three, four}  # it's still there, but waits
    if room:
        bench.works.hold(two)
        bench.settles()
    bench.says_yes(one, "question", "1")
    assert bool(session.answered) == room and bool(bench.why(one)) != room  # at once, both on the page and in the agent
    if not room:
        bench.settles()
        assert not session.answered
        assert bench.why(one) == "It has your answer, and goes on with it once there's a place. Three others are at it now."
        bench.works.hold(three)
        bench.settles()
    assert [text for text, *_ in session.answered] == ["make water"] and not bench.why(one)
    bench.settles()
    assert len(session.answered) == 1


def test_a_limit_stops_only_the_one_that_reached_it_and_it_goes_on_once_there_is_a_place(bench):
    one, two, three = bench.wants("Gate", "Shed", "Wall")
    four = bench.wants("Pond", project="pond")
    bench.at.pop(one).ends("limit", "No more for now.", bench.now + 100)
    bench.until(lambda: not bench.works._lane(one).agent)
    bench.settles()
    assert bench.goes() == {two, three, four} and bench.asks(one, "held")
    bench.now += 200
    bench.settles()
    assert bench.goes() == {two, three, four} and "Three others" in bench.why(one)
    bench.works.hold(four)
    bench.settles()
    assert bench.goes() == {one, two, three} and not bench.asks(one, "held")


def test_new_work_waits_for_what_changes_the_same_part(bench):
    one = bench.wants("Gate", touches="gate.py, docs")
    two = bench.wants("Hinge", touches="the docs")
    three = bench.wants("Pond", project="pond", touches="docs")
    assert bench.goes() == {one, three} and bench.why(two) == 'It waits until "Gate" is over, as both change docs.'
    bench.works.drop(one)
    bench.settles()
    assert bench.goes() == {two, three}


def test_what_a_ticket_touches_is_read_after_the_yes_to_it(bench):
    two = bench.wants("Hinge", approved=False)
    one = bench.wants("Gate", touches="docs")
    row = next(each for each in bench.store.state()["projects"] if each["name"] == bench.repo.name)
    tickets_of(row).edit(bench.store.work(two).task["ticket"], tickets.Changes(touches="docs"))
    bench.says_yes(two)
    bench.settles()
    assert bench.goes() == {one} and "both change docs" in bench.why(two)


def tracker_of(bench):
    return tickets_of(next(each for each in bench.store.state()["projects"] if each["name"] == bench.repo.name))


def ticket_of(bench, task):
    return bench.store.work(task).task["ticket"]


def test_work_waits_for_the_tickets_that_block_its_own_also_one_with_no_work(bench):
    one, two = bench.wants("Gate", "Hinge", approved=False)
    tracker = tracker_of(bench)
    other = tracker.new(tickets.Draft("No work yet")).id
    tracker.link(ticket_of(bench, one), blocked_by=(other,))
    for task in (one, two):
        bench.says_yes(task)
    bench.settles()
    assert bench.goes() == {two} and bench.why(one) == f"It waits until ticket {other} is done."
    tracker.drop(other, "Not wanted.")  # as the owner does, outside ae
    bench.now += 100
    bench.settles()
    assert bench.goes() == {one, two}


def test_work_that_is_blocked_goes_on_once_the_work_of_that_ticket_is_done(bench):
    two, one = bench.wants("Hinge", "Gate", touches="docs", approved=False)
    tracker_of(bench).link(ticket_of(bench, two), blocked_by=(ticket_of(bench, one),))
    bench.says_yes(two)  # the one that follows is approved first
    bench.says_yes(one)
    bench.settles()
    assert bench.goes() == {one} and "is done" in bench.why(two)
    bench.ends(one)
    bench.settles()
    while one in bench.at:
        bench.ends(one)
        bench.settles()
    bench.says_yes(one, "merge")
    bench.settles()
    assert bench.goes() == {two}


def test_one_that_ends_while_it_asks_goes_on_only_once_there_is_a_place(bench, monkeypatch):
    """What it did is on record a moment before its agent is gone. That's no place of its own."""
    settings.save_settings(settings.Settings(agents_at_once=1))
    one, two = bench.wants("Gate"), bench.wants("Pond", project="pond")
    wonders(bench.at[one], "make water")
    bench.until(lambda: bench.asks(one))
    bench.settles()
    assert bench.goes() == {one, two}
    over, turns = bench.works._over, []

    def then(agent):
        turns.append(bench.works._decide(bench.works._lane(one), begins=True)[0])
        over(agent)

    monkeypatch.setattr(bench.works, "_over", then)
    bench.ends(one)
    bench.until(lambda: turns)
    assert [turn.goes for turn in turns] == [False]


def test_an_agent_that_asked_two_things_goes_on_once_both_are_answered(bench):
    """Or it would do what it may now without a place, as it waits for the other."""
    settings.save_settings(settings.Settings(agents_at_once=1))
    one, two = bench.wants("Gate"), bench.wants("Pond", project="pond")
    session = bench.at[one]
    wonders(session, "make water")
    wonders(session, "make fire")
    bench.until(lambda: len(bench.open_questions()) == 2)
    bench.settles()
    assert bench.goes() == {one, two}  # the first waits for the owner
    for left in (1, 0):
        assert session.answered == []
        bench.says_yes(one, "question", "1")
        bench.settles()
        assert bool(bench.asks(one)) == bool(left)
    assert session.answered == [] and "has your answer" in bench.why(one)
    bench.works.hold(two)
    bench.settles()
    assert len(session.answered) == 2


def test_it_is_told_nothing_while_it_still_asks_also_where_there_is_a_place(bench):
    one = bench.wants("Gate")
    session = bench.at[one]
    wonders(session, "make water")
    wonders(session, "make fire")
    bench.until(lambda: len(bench.open_questions()) == 2)
    bench.says_yes(one, "question", "1")
    bench.settles()
    assert session.answered == []
    bench.says_yes(one, "question", "1")
    bench.settles()
    assert len(session.answered) == 2


def test_one_that_does_not_wait_for_the_answer_any_more_has_its_place_and_can_ask_again(bench):
    """Its tool dropped what it asked, once half of that was answered, and its turn goes on."""
    settings.save_settings(settings.Settings(agents_at_once=1))
    one = bench.wants("Gate")
    session = bench.at[one]
    session._ask(sessions.Asks("both", sessions.CHOICE, questions=tuple(
        {"question": asked, "options": [{"label": "Red", "detail": ""}, {"label": "Blue", "detail": ""}], "many": False}
        for asked in ("Which door?", "Which roof?"))))
    bench.until(lambda: len(bench.open_questions()) == 2)
    bench.works.answered(bench.store.answer(bench.asks(one)["id"], ["1"]))
    session._drop("both")
    bench.until(lambda: not bench.asks(one))
    bench.settles()
    two = bench.wants("Pond", project="pond")
    assert bench.goes() == {one} and bench.why(two)
    wonders(session, "make water")
    bench.until(lambda: bench.asks(one))
    bench.settles()
    assert bench.goes() == {one, two}
    bench.says_yes(one, "question", "1")
    bench.works.hold(two)
    bench.settles()
    assert len(session.answered) == 1


def test_what_is_said_to_an_agent_that_is_just_starting_waits_for_it(bench):
    one = bench.wants("Gate")
    agent = bench.works._lane(one).agent
    worker, agent._worker = agent._worker, None
    try:
        bench.store.say(agent.talk, "Paint it green.", "")
        bench.works.said(agent.talk)
        assert not agent.sent
    finally:
        agent._worker = worker
    agent.pass_on()
    assert len(agent.sent) == 1


def test_a_ticket_that_cannot_be_read_names_nothing(bench, monkeypatch):
    monkeypatch.setattr("ae.service.work.tickets_of", lambda project: (_ for _ in ()).throw(AeError("No network")))
    one, two = bench.wants("Gate", "Shed", touches="docs")
    assert bench.goes() == {one, two}


# What each needs for itself


def test_two_in_one_project_are_merged_one_after_the_other(bench, git):
    one, two = bench.wants("Gate", "Shed")
    bench.to_the_merge(one, two)
    order = []
    merge = Works._merging

    def watched(works, lane):
        its = merge(works, lane)
        really = its.merge
        its.merge = lambda task: (order.append(task), really(task), order.append(task))[1]
        return its

    bench.works._merging = lambda lane: watched(bench.works, lane)
    bench.says_yes(one, "merge")
    bench.says_yes(two, "merge")
    turn, _ = bench.works._decide(bench.works._lane(two))
    assert not turn.goes and bench.why(two) == 'It waits until "Gate" is merged.'
    bench.settles()
    if bench.state(two) != "done":  # main moved on, so they're asked about what it's now
        bench.says_yes(two, "merge")
        bench.settles()
    assert bench.state(one) == bench.state(two) == "done"
    assert order[:2] == [one, one] and set(order[2:]) == {two}
    names = git("ls-tree", "--name-only", "main", cwd=bench.repo).split()
    assert {"Gate-build.txt", "Shed-build.txt"} <= set(names)


def test_what_the_owner_does_to_one_touches_no_other(bench):
    one, two, three = bench.wants("Gate", "Shed", "Wall")
    others = {task: (bench.at[task], bench.store.work(task)) for task in (two, three)}
    bench.works.hold(one)
    bench.works.carry_on(one)
    bench.works.change(one, title="A gate")
    bench.settles()
    bench.says_yes(one)
    bench.settles()
    talk = bench.store.talk_of(bench.store.work(one).going["id"])["id"]
    bench.store.say(talk, "Paint it green.", "")
    bench.works.said(talk)
    bench.works.drop(one)
    bench.settles()
    for task, (session, work) in others.items():
        assert bench.at[task] is session and len(session.got) == 1 and not session._stopping
        assert bench.store.work(task) == work
    assert bench.goes() == {two, three}


def test_one_that_fails_holds_up_no_other(bench, monkeypatch):
    really = bench.works.merging.place

    def place(task):
        if bench.store.work(task).task["title"] == "Gate":
            raise AeError("There's no room for it.")
        return really(task)

    monkeypatch.setattr(bench.works.merging, "place", place)
    one, two = bench.wants("Gate", "Shed")
    assert bench.goes() == {two} and "no room" in bench.asks(one, "held")["question"]


def test_ending_ae_ends_all_three_and_each_goes_on(bench):
    tasks = bench.wants("Gate", "Shed", "Wall")
    sessions = [bench.at[task] for task in tasks]
    bench.at.clear()
    bench.again()
    assert all(one._stopping for one in sessions)
    assert {bench.store.work(task).last["why"] for task in tasks} == {"ae stopped"}
    bench.settles()
    assert bench.goes() == set(tasks)
    assert [len(bench.store.work(task).attempts) for task in tasks] == [2, 2, 2]


# A project that's switched off while others go on


def off(bench, project="shop"):
    bench.works.switch_off(bench.store.project_of(bench.chats[project])["id"])


def on(bench, project="shop"):
    switched_on(bench.store, bench.chats[project], {**AGREED, "repo": project})
    bench.works.wake()


def offered(bench):
    """The lead asks to have it checked another way, so ae tries that."""
    return bench.store.offer(bench.chats["shop"], {
        "repo": "shop", "setup": "", "checks": "make other", "leaves_out": "", "network": False, "into": "main", "lands": "laptop"})


class Held:
    """Something that only ends once a test lets it, in a thread of its own."""

    def __init__(self, holds):
        self.has, self.go = threading.Event(), threading.Event()

        def hold():
            with holds:
                self.has.set()
                self.go.wait(60)

        self.thread = threading.Thread(target=hold, daemon=True)
        self.thread.start()
        assert patience.comes(self.has)

    def ends(self):
        self.go.set()
        patience.ends(self.thread)


def begins(does, *given):
    one = threading.Thread(target=does, args=given, daemon=True)
    one.start()
    return one


def test_off_stops_all_that_goes_on_there_and_nothing_elsewhere(bench):
    one, two = bench.wants("Gate", "Shed")
    other = bench.wants("Pond", project="pond")
    waits = bench.wants("Reed", project="pond")
    here, there = [bench.at.pop(task) for task in (one, two)], bench.at[other]
    assert bench.goes() == {one, two, other} and bench.why(waits)
    before = bench.store.work(other)
    off(bench)
    assert all(session._over.is_set() for session in here) and bench.goes() == {other}
    bench.settles()
    assert bench.goes() == {other, waits}, "the places are free"
    assert bench.at[other] is there and not there._stopping and bench.store.work(other) == before
    assert not bench.why(one) and not bench.why(two) and not bench.store.work(one).going
    on(bench)
    for task in (one, two):
        bench.works.carry_on(task)
    bench.settles()
    assert bench.goes() == {other, waits, one}
    assert bench.why(two)


def test_new_work_where_it_is_off_takes_no_place_and_goes_on_later(bench):
    settings.save_settings(settings.Settings(agents_at_once=1))
    first = bench.wants("Fish", project="pond")
    one = bench.wants("Gate")
    assert bench.goes() == {first} and bench.why(one)
    off(bench)
    bench.settles()
    assert not bench.why(one)
    later = bench.wants("Reed", project="pond")
    bench.to_the_merge(first)
    assert bench.goes() == {later}
    on(bench)
    bench.settles()
    assert bench.why(one)
    bench.to_the_merge(later)
    assert bench.goes() == {one}


def test_new_work_whose_checks_are_still_tried_takes_no_place(bench):
    settings.save_settings(settings.Settings(agents_at_once=1))
    first = bench.wants("Fish", project="pond")
    one = bench.wants("Gate")
    (yes,) = bench.store.switched(bench.store.project_of(bench.chats["shop"])["id"]).values()
    bench.store.outcome(yes["id"], "try", {"state": "going"})
    later = bench.wants("Reed", project="pond")
    bench.to_the_merge(first)
    assert bench.goes() == {later} and not bench.why(one)


def test_off_stops_each_agent_though_other_work_there_can_not_be_cut_short(bench, monkeypatch):
    """Such as GitHub, which is merging one just now."""
    one, two = bench.wants("Gate", "Shed")
    session = bench.at.pop(two)
    going, go = threading.Event(), threading.Event()

    def busy():
        with bench.works._lane(one).acting:
            going.set()
            go.wait(60)

    holds = threading.Thread(target=busy)
    holds.start()
    assert patience.comes(going)
    ends = threading.Thread(target=off, args=(bench,))
    ends.start()
    try:
        assert patience.comes(session._over) and ends.is_alive()
    finally:
        go.set()
        patience.ends(holds)
        patience.ends(ends)
    assert not ends.is_alive() and bench.goes() == set()


def test_a_yes_that_comes_while_off_still_ends_is_tried_all_the_same(bench, ran):  # noqa: F811
    one = bench.wants("Gate")
    long, going, go = Held(bench.works._lane(one).acting), threading.Event(), threading.Event()
    ends = begins(off, bench)
    bench.until(lambda: not bench.store.switched(bench.store.project_of(bench.chats["shop"])["id"]))
    ran.does = lambda folder: (going.set(), go.wait(60))
    yes = bench.store.answer(offered(bench)["id"], ["yes"])
    bench.works.switched_on(yes)
    assert patience.comes(going)
    long.ends()
    patience.ends(ends)
    go.set()
    bench.until(lambda: not bench.works.trials._going)
    assert bench.store.decision(yes["id"])["outcome"]["try"]["state"] == "passed"


@pytest.mark.parametrize("step", ["place", "_make", "_goes_on_from"])
def test_off_in_the_middle_of_a_step_is_nothing_wrong_with_the_work(bench, monkeypatch, step):
    whose = Works if step == "_goes_on_from" else type(bench.works.merging)
    really, did = getattr(whose, step), []

    def does(self, *given):
        if not did:
            did.append(step)
            bench.store.switch_off(bench.store.project_of(bench.chats["shop"])["id"])
        return really(self, *given)

    monkeypatch.setattr(whose, step, does)
    one = bench.wants("Gate")
    off(bench)
    bench.settles()
    assert did and not bench.goes() and not bench.store.work(one).task["held"]
    on(bench)
    bench.settles()
    assert bench.goes() == {one} and not bench.open_questions()


def test_off_does_not_wait_for_another_projects_merge_into_the_same_folder(bench, monkeypatch):
    """That can take as long as GitHub's checks."""
    one = bench.wants("Gate")
    bench.to_the_merge(one)
    lane, really, at, go = bench.works._lane(one), bench.works._ticket, threading.Event(), threading.Event()

    def ticket(*given):
        if bench.store.work(one).stage["plan"]["role"] == "ae" and not at.is_set():
            at.set()
            go.wait(60)
        return really(*given)

    monkeypatch.setattr(bench.works, "_ticket", ticket)
    bench.store.answer(bench.asks(one, "merge")["id"], ["yes"])
    other = Held(bench.works.merging._landing_in(bench.store.work(one).task))
    step = begins(bench.works.go_on)
    assert patience.comes(at)
    ends = begins(off, bench)
    bench.until(lane.halt.is_set)
    go.set()
    try:
        patience.ends(ends)
        assert not ends.is_alive() and bench.state(one) == "going"
    finally:
        other.ends()
        patience.ends(step)


def test_a_try_that_off_stopped_still_clears_up_once_it_can(bench, ran):  # noqa: F811
    trials, held = bench.works.trials, []
    ran.does = lambda folder: held.append(Held(bench.works.merging._git_of(bench.repo)))
    trials.begin(bench.store.answer(offered(bench)["id"], ["yes"])["id"])
    bench.until(lambda: held)
    threading.Event().wait(0.5)  # until it waits for that
    ends = begins(off, bench)
    bench.until(lambda: all(stop.is_set() for _, stop in trials._going.values()))
    threading.Event().wait(0.3)
    held[0].ends()
    patience.ends(ends)
    assert not trials._going and not bench.repo.with_name("shop-trying-checks").exists()


def test_what_they_want_done_is_refused_if_it_was_switched_off_while_that_waited(bench):
    one = bench.wants("Gate")
    bench.works.hold(one)
    held, long = bench.store.work(one).task["held"], Held(bench.works._lane(one).acting)
    refused = []

    def wants(does, *given):
        with pytest.raises(AeError, match="switched off"):
            does(*given)
        refused.append(does)

    waiting = [begins(wants, bench.works.carry_on, one), begins(wants, lambda: bench.works.change(one, title="A gate"))]
    bench.until(lambda: bench.works._lane(one).wanted == 2)
    bench.store.switch_off(bench.store.project_of(bench.chats["shop"])["id"])
    long.ends()
    for each in waiting:
        patience.ends(each)
    assert len(refused) == 2 and bench.store.work(one).task["held"] == held


def test_what_they_chose_just_before_off_is_done_once_it_is_on_again(bench):
    one = bench.wants("Gate")
    bench.works.hold(one, "Something is wrong.")
    bench.at.clear()
    bench.settles()
    asked = bench.asks(one, "held")
    bench.store.answer(asked["id"], ["again"])
    off(bench)
    bench.settles()
    assert not bench.store.decision(asked["id"])["told"] and bench.store.work(one).task["held"]
    on(bench)
    bench.settles()
    assert bench.goes() == {one}


def test_a_try_waits_for_the_tests_there_and_the_other_way_round(bench, ran):  # noqa: F811
    tests, trials, project = bench.works.merging._tests, bench.works.trials, bench.store.project_of(bench.chats["shop"])["id"]
    asked = offered(bench)
    before = len(ran.commands)
    with tests.turn(project, "Gate", threading.Event()):
        yes = bench.store.answer(asked["id"], ["yes"])
        trials.begin(yes["id"])
        bench.until(lambda: tests._queue)
        assert len(ran.commands) == before
        off(bench)  # it also ends the wait
        assert not trials._going
    assert len(ran.commands) == before
    yes = bench.store.answer(offered(bench)["id"], ["yes"])
    heard = []
    ran.does = lambda folder: heard.append([one.project for one in tests._going])
    trials.begin(yes["id"])
    bench.until(lambda: not trials._going)
    assert heard == [[project]] and not tests._going


def test_a_try_changes_nothing_in_the_git_of_a_repo_while_a_merge_does(bench, ran):  # noqa: F811
    trials, main, (has_it, go) = bench.works.trials, bench.repo, (threading.Event(), threading.Event())

    def merges():
        with bench.works.merging._git_of(main):
            has_it.set()
            go.wait(60)

    one = threading.Thread(target=merges)
    one.start()
    assert patience.comes(has_it)
    asked = offered(bench)
    trials.begin(bench.store.answer(asked["id"], ["yes"])["id"])
    threading.Event().wait(0.5)
    folder = main.with_name("shop-trying-checks")
    assert not folder.exists() and not ran.commands and trials._going
    go.set()
    patience.ends(one)
    bench.until(lambda: not trials._going)
    assert len(ran.commands) == 1 and not folder.exists()


# For real: each in a thread of its own


class Overlaps:
    """How many of each were ever going at once."""

    def __init__(self):
        self.now, self.most, self.lock = {}, {}, threading.Lock()

    def during(self, what, does, most=1):
        with self.lock:
            self.now[what] = self.now.get(what, 0) + 1
            self.most[what] = max(self.most.get(what, 0), self.now[what])
        try:
            threading.Event().wait(0.02)  # long enough for another to come in between
            return does()
        finally:
            with self.lock:
                self.now[what] -= 1


@pytest.fixture
def lively(bench, ran, monkeypatch):  # noqa: F811
    """It goes on by itself, with six pieces of work in two projects, and the owner says yes to it all."""
    bench.works.close()
    bench.works = Works(bench.store, bench.tools, lambda: bench.now, runs=False)
    bench.overlaps = Overlaps()
    during = bench.overlaps.during
    merging = bench.works.merging
    merge = type(merging).merge
    monkeypatch.setattr(type(merging), "merge", lambda self, task: during(
        ("merge", self.store.work(task).task["project"]), lambda: merge(self, task)))
    checked = ran.does

    def does(folder):
        project = re.match(r"shop|pond", folder.name) or re.search(r"shop|pond", str(folder))
        during("tests", lambda: during(("tests", project and project[0]), lambda: checked(folder)))

    ran.does = does
    bench.all_quick = True

    def agent(session, text):
        during("agents", lambda: bench.takes_its_time(session, text))

    bench.tools.does = agent
    return bench


@pytest.mark.slow
def test_six_go_all_the_way_and_no_more_than_allowed_is_ever_at_once(lively, git):
    for name, project in (("Gate", "shop"), ("Pond", "pond"), ("Shed", "shop"), ("Reed", "pond"), ("Wall", "shop"), ("Fish", "pond")):
        row = next(one for one in lively.store.state()["projects"] if one["name"] == project)
        made = tickets_of(row).new(tickets.Draft(name)).id
        lively.store.propose(lively.chats[project], ticket=made, title=name, agents=AGENTS, agreed={**AGREED, "repo": project})
    now, met, quick = lively.overlaps.now, threading.Event(), lively.takes_its_time

    def meets(session, text):
        """Until two have been at work at once. On a slow machine they'd often just miss each other."""
        patience.until(lambda: met.is_set() or now["agents"] > 1, what="A second agent", stood=lively.stood)
        met.set()
        quick(session, text)

    lively.takes_its_time = meets
    lively.works._thread.start()

    def over():
        for one in lively.open_questions():
            assert one["kind"] in ("work", "merge"), one["question"]
            try:
                lively.works.answered(lively.store.answer(one["id"], ["yes"]))
            except AeError:  # it was withdrawn just now
                pass
        return all(one["state"] == "done" and one["tidied"] for one in lively.store.tasks())

    lively.until(over)
    most = lively.overlaps.most
    assert most["agents"] in (2, 3) and most["tests"] <= 2, most
    assert all(count == 1 for what, count in most.items() if isinstance(what, tuple)), most
    for repo, names in ((lively.repo, "Gate Shed Wall"), (lively.other, "Pond Reed Fish")):
        there = git("ls-tree", "--name-only", "main", cwd=repo).split()
        assert {f"{name}-build.txt" for name in names.split()} <= set(there)
    assert not [one for one in lively.store.tasks() if one["turn"] or one["held"]]
