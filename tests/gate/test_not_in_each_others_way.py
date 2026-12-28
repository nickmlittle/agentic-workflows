"""Several pieces of work, several projects and several programs at once, each in a place of its own."""

import shutil
import subprocess
import sys
import threading

import pytest
from simulated_work import BUILT, FINE, Several



class Three(Several):
    """Two in one project and one in another, each lane in a thread of its own. It notes what's going on at once."""

    def begin(self):
        self.other = self.repo.with_name("pond")
        shutil.copytree(self.repo, self.other)
        self.going, self.most, self.places, self._counts = {}, {}, {}, threading.Lock()
        return [self.wants("Gate", self.repo), self.wants("Shed", self.repo), self.wants("Pond", self.other)]

    def during(self, what, does):
        with self._counts:
            self.going[what] = self.going.get(what, 0) + 1
            self.most[what] = max(self.most.get(what, 0), self.going[what])
        try:
            return does()
        finally:
            with self._counts:
                self.going[what] -= 1

    def does(self, session, text):
        self.task = self.about(session)
        self.places.setdefault(self.task, set()).add(session.start.folder)
        self.during("agents", lambda: self.builds_or_reviews(session))

    def builds_or_reviews(self, session):
        if self.work.going["role"] == "reviewer":
            return self.reports(session, FINE)
        name = self.work.task["title"]
        if not (session.start.folder / f"{name}.txt").exists():
            self.until(lambda: self.most["agents"] > 1, "a second agent")  # so that they're really at it together
            self.commit(session.start.folder, f"{name}.txt")
        self.reports(session, BUILT)


@pytest.fixture
def three(home, repo, commit, programs, ran, monkeypatch):
    three = Three(home / "service" / "ae.db", repo, commit)
    merging = type(three.works.merging)
    merge = merging.merge
    monkeypatch.setattr(merging, "merge", lambda self, task: three.during(
        ("merge", self.store.work(task).task["project"]), lambda: merge(self, task)))
    ran.does = lambda folder: three.during("tests", lambda: threading.Event().wait(0.02))
    yield three
    three.close()


def test_three_go_all_the_way_at_once_and_each_changes_only_its_own(three, git):
    tasks = three.begin()
    three.works._thread.start()

    def over():
        for one in three.open_questions():
            assert one["kind"] in ("work", "merge"), one["question"]
            three.works.answered(three.store.answer(one["id"], ["yes"]))
        return all(one["state"] == "done" and one["tidied"] for one in three.store.tasks())

    three.until(over)
    assert 1 < three.most["agents"] <= 3 and three.most["tests"] <= 2
    assert all(most == 1 for what, most in three.most.items() if what[0] == "merge"), three.most
    folders = [three.places[task] for task in tasks]
    assert not set.intersection(*folders) and len(set.union(*folders)) == sum(map(len, folders))
    for repo, own, others in ((three.repo, {"Gate.txt", "Shed.txt"}, {"Pond.txt"}), (three.other, {"Pond.txt"}, {"Gate.txt", "Shed.txt"})):
        there = set(git("ls-tree", "--name-only", "main", cwd=repo).split())
        assert own <= there and not others & there


def test_what_the_owner_does_to_one_touches_no_other(three):
    first, *others = three.begin()
    three.tools.does = lambda session, text: None
    three.works.go_on()
    for one in three.open_questions():
        three.works.answered(three.store.answer(one["id"], ["yes"]))

    def at_work():
        return {one.task: (one.agent, three.store.work(one.task).going["id"]) for one in three.works._all_lanes() if one.agent}

    three.until(lambda: three.works.go_on() or len(at_work()) == 3)
    three.until(lambda: len([one for one in three.tools.opened if one.got]) == 3)
    before = at_work()
    three.works.hold(first)
    three.works.carry_on(first)
    three.works.drop(first)
    three.works.go_on()
    assert at_work() == {task: before[task] for task in others}
    assert {three.about(one) for one in three.tools.opened if one._stopping} == {first}


def test_new_work_never_takes_a_branch_or_a_folder_that_is_there(world, git, repo):
    """Such as someone's own of that name, with commits that nobody else has."""
    world.at("agreed")
    theirs = repo.with_name("shop-1-the-gate")
    git("worktree", "add", "-q", "-b", "1-the-gate", str(theirs), cwd=repo)
    tip = world.commit(theirs, "theirs.txt")
    repo.with_name("shop-1-the-gate-2").mkdir()
    world.answer("work", "yes")
    world.tools.does = lambda session, text: None
    folder = world.begins().start.folder
    assert folder not in (theirs, repo.with_name("shop-1-the-gate-2")) and not (folder / "theirs.txt").exists()
    assert git("rev-parse", "1-the-gate", cwd=repo) == tip and world.work.task["branch"] != "1-the-gate"


def test_each_kind_of_tests_waits_for_those_of_the_same_project(three):
    tests, stop, went = three.works.merging._tests, threading.Event(), []
    with tests.turn("shop", "Gate", stop):
        def another(project):
            with tests.turn(project, "Shed", stop):
                went.append(project)

        threads = [threading.Thread(target=another, args=(name,)) for name in ("pond", "shop")]
        threads[0].start()
        threads[0].join(30)
        threads[1].start()
        three.until(lambda: tests._queue)
        assert went == ["pond"]
    threads[1].join(30)
    assert went == ["pond", "shop"]


def test_programs_that_write_at_once_lose_nothing(home):
    """Agents and the owner change tickets from terminals of their own."""
    code = ("import sys\nfrom ae import settings, tickets\n"
            "store = tickets.open_store('shop', settings.ProjectSettings())\n"
            "for n in range(8):\n"
            "    store.comment('1', f'{sys.argv[1]}-{n}')\n"
            "    store.new(tickets.Draft(title='x'))\n")
    from ae import settings, tickets

    store = tickets.open_store("shop", settings.ProjectSettings())
    store.new(tickets.Draft(title="Busy"))
    programs = [subprocess.Popen([sys.executable, "-c", code, str(n)]) for n in range(3)]
    assert [one.wait(120) for one in programs] == [0, 0, 0]
    assert len({one.text for one in store.show("1").comments}) == 24 and len(store.open_tickets()) == 25
