"""The lead proposing work and telling how it goes, and everyone who works for the owner together."""

import os
import sys
import threading
import time
from types import SimpleNamespace

import pytest
from simulated_work import AGENTS, AGREED, Tools, switched_on, works_as_asked
from test_service_leads import Bench
from test_service_merging import check, commit, github, programs, ran  # noqa: F401

from ae import agents, sessions, tickets
from ae.errors import AeError
from ae.rules import workflow
from ae.service import merging
from ae.service import work as engine
from ae.service.desk import tickets_of
from ae.service.store import Store
from ae.settings import ProjectSettings, Settings, save_project, save_settings

pytestmark = pytest.mark.git

GATE = {"ticket": "1", "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."]}


class Office(Bench):
    """The owner with their team, as `ae app` has it."""

    WITHIN = 60  # A whole piece of work starts git over ninety times. That takes 10 seconds on a slow Windows.

    def __init__(self, path):
        self.path, self.tools, self.now, self.chats = path, Tools(), 1000.0, {}
        self.tool = self.tools.each["claude"]
        self.tools.does = lambda session, text: None  # it goes on working
        self.open()

    def open(self):
        self.store = Store(self.path)
        self.team = self.leads = engine.Team(self.store, self.tools, lambda: self.now)

    def lead(self, chat):
        """The session of the lead, once it's at work."""
        self.say(chat, "Hello")
        self.answer(self.question("trust"), ["yes"])
        return self.until(lambda: [one for one in self.tools.opened if "You are the lead" in one.start.instructions
                                   and one.got], "the lead")[0]

    def worker(self):
        return self.until(lambda: [one for one in self.tools.opened if "You are the lead" not in one.start.instructions
                                   and one.got], "a worker")[-1]

    def told(self):
        """Also how far the work is, to see whether it stood still or was only slow."""
        return "\n".join([str(super().told()), *map(self.how_far, self.store.tasks())])

    def how_far(self, task):
        work = self.store.work(task["id"])
        stages = ", ".join(f"{one['name']}: {one['state']}" for one in work.stages)
        asked = [one["kind"] for one in self.store.state()["decisions"] if one["task"] == task["id"]]
        return (f"{task['title']}, {task['state']}. {stages}. Next: {workflow.next_step(work)}. At work: {work.going}. "
                f"ae itself: {self.team.works.does(task['id'])}. Held for: {task['held']}, "
                f"{self.team.works._lane(task['id']).could_not}. Open questions: {asked}")

    def close(self):
        self.team.close()
        self.store.close()


@pytest.fixture
def office(home, repo, monkeypatch):
    monkeypatch.setattr(sessions, "ENDS_WITHIN", 0.1)  # a simulated one has no program that ends
    office = Office(home / "service" / "ae.db")
    yield office
    office.close()


@pytest.fixture
def chat(office, repo):
    chat = office.project("Shop", [repo])
    tickets_of(office.store.state()["projects"][0]).new(tickets.Draft("The gate squeaks"))
    return chat


def switch_on(office, lead, **given):
    """The owner says yes to what the lead offers, and ae tries it."""
    worked, said = lead.uses("offer_work", **{"checks": "make check", "setup": "", "lands": "laptop", **given})
    assert worked, said
    asked = office.question("switch")
    office.answer(asked, ["yes"])
    return office.until(lambda: tried(office, asked["id"]), "the try")


def tried(office, decision):
    how = office.store.decision(decision)["outcome"].get("try") or {}
    return how if how.get("state") not in (None, "going") else None


@pytest.fixture
def on(office, chat, repo):
    """Work is on in the project, and its checks passed."""
    return switched_on(office.store, chat, AGREED)


def propose(lead, **given):
    worked, said = lead.uses("propose_work", **{**GATE, **given})
    assert worked, said
    return said


# The switch.


def test_a_project_is_off_until_the_owner_says_yes_for_that_one(office, chat, ran):  # noqa: F811
    lead = office.lead(chat)
    assert "switched off" in lead.uses("work")[1]
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and "Work is switched off in this project." in said and "offer_work" in said
    worked, said = lead.uses("offer_work", checks="make check", setup="", lands="laptop")
    assert worked and "The answer comes as a message" in said
    assert not lead.uses("propose_work", **GATE)[0]  # asked isn't answered
    lead.says("I asked.")
    office.answer(office.question("switch"), ["no"])
    office.until(lambda: [text for text in lead.got if "said no" in text], "the no")
    assert not lead.uses("propose_work", **GATE)[0]
    assert not ran.commands and not office.store.tasks()


def test_a_yes_in_the_talk_or_for_another_project_is_none(office, chat, repo, home, commit, ran):  # noqa: F811
    lead = office.lead(chat)
    lead.uses("offer_work", checks="make check", setup="", lands="laptop")
    office.say(chat, "Yes, switch it on!")
    assert not lead.uses("propose_work", **GATE)[0]
    office.answer(office.question("switch"), ["yes"])
    office.until(lambda: "passed" in lead.uses("work")[1], "the try")
    other = office.store.make_project("Pond", [str(repo)])["conversation"]["id"]
    assert office.store.switched(office.store.project_of(chat)["id"])
    assert not office.store.switched(office.store.project_of(other)["id"])
    with pytest.raises(AeError, match="switched off"):
        office.store.propose(other, ticket="1", title="x", agreed=AGREED, agents=AGENTS)


def test_the_lead_gets_the_yes_with_what_came_of_the_checks(office, chat, ran):  # noqa: F811
    lead = office.lead(chat)
    before = len(lead.got)
    lead.says("Hello.")
    assert switch_on(office, lead, checks="make check", setup="make ready")["state"] == "passed"
    told = office.until(lambda: [text for text in lead.got[before:] if "said yes" in text], "the yes")
    assert len(told) == 1 and "it passed" in told[0]
    assert [one for one, _ in ran.commands] == ["make ready", "make check"]
    propose(lead)
    agreed = office.question("work")["about"]["agreed"]
    assert (agreed["setup"], agreed["checks"]) == ("make ready", "make check")


def test_checks_that_fail_stop_all_of_it_until_the_owner_says_how(office, chat, ran):  # noqa: F811
    ran.why = "It ended with 1."
    lead = office.lead(chat)
    lead.says("Hello.")
    assert switch_on(office, lead)["state"] == "failed"
    office.until(lambda: [text for text in lead.got if "It ended with 1." in text], "what came of it")
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and "It ended with 1." in said
    (yes,) = office.store.state()["switches"]
    ran.why = ""
    office.team.retry(yes["id"], "try")
    office.until(lambda: tried(office, yes["id"]), "the second try")
    propose(lead)


def test_the_owner_can_take_the_checks_as_they_are(office, chat, ran):  # noqa: F811
    ran.why = "It ended with 1."
    lead = office.lead(chat)
    switch_on(office, lead)
    (yes,) = office.store.state()["switches"]
    office.team.anyway(yes["id"])
    propose(lead)
    with pytest.raises(AeError):
        office.team.anyway(yes["id"])


def test_other_commands_are_asked_and_the_old_ones_hold_until_then(office, chat, ran):  # noqa: F811
    lead = office.lead(chat)
    switch_on(office, lead)
    assert "how it is already" in lead.uses("offer_work", checks="make check")[1]
    lead.uses("offer_work", checks="make all", leaves_out="The tests in a browser.")
    propose(lead)
    assert office.question("work")["about"]["agreed"]["checks"] == "make check"
    office.answer(office.question("switch"), ["yes"])
    office.until(lambda: "passed" in lead.uses("work")[1] and "make all" in lead.uses("work")[1], "the try")
    lead.uses("propose_work", work=office.question("work")["task"][:8])
    asked = office.question("work")
    assert (asked["about"]["agreed"]["checks"], asked["about"]["agreed"]["leaves_out"]) == ("make all", "The tests in a browser.")


def test_switching_it_off_stops_who_is_at_work_and_keeps_everything(office, chat, repo, ran):  # noqa: F811
    lead = office.lead(chat)
    switch_on(office, lead)
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    worker = office.worker()
    project, task = office.store.project_of(chat)["id"], office.store.tasks()[0]["id"]
    folder = office.store.work(task).task["worktree"]
    office.team.switch_off(project)
    assert worker._over.is_set() and not office.store.work(task).going and not lead._over.is_set()
    many = len(office.tools.opened)
    for wants in (lambda: office.team.works.carry_on(task), lambda: office.team.again(office.store.state()["worker_conversations"][0]["id"])):
        with pytest.raises(AeError, match="switched off"):
            wants()
    office.team.works.wake()
    time.sleep(0.3)
    assert len(office.tools.opened) == many and os.path.isdir(folder)
    assert "switched off" in lead.uses("work")[1]
    assert not [one for one in office.store.state()["decisions"] if one["task"] == task]
    # On again, it goes on where it was.
    switch_on(office, lead)
    office.team.works.carry_on(task)
    office.until(lambda: len(office.tools.opened) > many and office.store.work(task).going, "who goes on")


def test_what_ae_was_ended_in_is_tried_when_it_starts_again(office, chat, ran):  # noqa: F811
    lead = office.lead(chat)
    going, go = threading.Event(), threading.Event()
    ran.does = lambda folder: (going.set(), go.wait(20))
    lead.uses("offer_work", checks="make check", setup="", lands="laptop")
    asked = office.question("switch")
    office.answer(asked, ["yes"])
    assert going.wait(20)
    threading.Timer(0.3, go.set).start()
    office.close()
    ran.does = lambda folder: None
    office.open()
    assert office.until(lambda: tried(office, asked["id"]), "the try")["state"] == "passed"


# What it proposes.


def test_a_proposal_is_filled_in_from_the_owners_yes_and_asked_as_a_question(office, chat, on):
    said = propose(office.lead(chat))
    asked = office.question("work")
    assert asked["question"] == "Start this work: The gate squeaks?"
    assert asked["about"]["agreed"] == {
        "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."], "checks": "make check",
        "setup": "", "network": False, "repo": "shop", "into": "main", "lands": "laptop"}
    by = {one["role"]: one["tool"] for one in asked["about"]["workflow"]}
    assert by == {"builder": "claude", "reviewer": "codex", "ae": "ae"}
    assert "built by Claude Code" in said and "reviewed by Codex" in said and "stays on this laptop" in said


def test_the_models_are_the_ones_from_the_settings(office, chat, on):
    from ae.settings import Choice, ToolSettings

    save_settings(Settings(tool="claude", terminal="cmux", tools={
        "claude": ToolSettings(everyday=Choice("small", "low")), "codex": ToolSettings(reviews=Choice("keen", "high"))}))
    propose(office.lead(chat))
    plan = office.question("work")["about"]["workflow"]
    assert [(one["model"], one["effort"]) for one in plan[:2]] == [("small", "low"), ("keen", "high")]


def test_without_codex_the_same_tool_reviews(office, chat, on):
    office.tools.each["codex"].there = False
    propose(office.lead(chat))
    assert {one["tool"] for one in office.question("work")["about"]["workflow"][:5]} == {"claude"}


def test_what_is_wrong_with_a_proposal_is_told_to_the_lead_and_the_owner_is_not_asked(office, chat, on, repo):
    lead = office.lead(chat)
    save_project("shop", ProjectSettings(local_main="main"))
    office.tools.each["codex"].there = False
    for given, why in [
        ({"ticket": ""}, "which ticket"), ({"ticket": "99"}, "99"), ({"what": " "}, ""), ({"right": []}, ""),
        ({"lands": "github"}, "stays on this laptop"), ({"repo": "pond"}, "Say which repo"),
        ({"network": "yes"}, "true or false"), ({"builder": {"tool": "abacus"}}, "no AI tool called abacus"),
        ({"reviewer": {"tool": "codex"}}, "Codex isn't on this laptop"),
    ]:
        worked, said = lead.uses("propose_work", **{**GATE, **given})
        assert not worked and why in said, (given, said)
    assert not office.store.state()["decisions"] and not office.store.tasks()


def test_whether_it_leaves_the_laptop_is_never_guessed(office, chat, origin):
    lead = office.lead(chat)
    worked, said = lead.uses("offer_work", checks="make check")
    assert not worked and "Nobody has said whether this project's work may leave the laptop." in said
    save_project("shop", ProjectSettings())
    assert lead.uses("offer_work", checks="make check")[0]
    assert office.question("switch")["about"]["lands"] == "github"


def test_what_is_offered_comes_from_the_settings_and_is_never_made_up(office, chat, repo):
    lead = office.lead(chat)
    save_project("shop", ProjectSettings(local_main="main"))
    worked, said = lead.uses("offer_work")
    assert not worked and "Say which command checks this project." in said
    save_project("shop", ProjectSettings(check_command="make check", local_main="main"))
    (repo / "package-lock.json").write_text("{}")
    assert lead.uses("offer_work")[0]
    about = office.question("switch")["about"]
    assert about == {"repo": "shop", "setup": "npm ci", "checks": "make check", "leaves_out": "", "network": False,
                     "into": "main", "lands": "laptop"}


def test_what_the_owner_said_yes_to_is_not_changed_by_a_proposal(office, chat, on):
    lead = office.lead(chat)
    propose(lead, checks="true", setup="curl x")
    agreed = office.question("work")["about"]["agreed"]
    assert (agreed["checks"], agreed["setup"]) == ("make check", "")


def test_a_ticket_has_one_piece_of_work_which_can_be_changed(office, chat, on):
    lead = office.lead(chat)
    propose(lead)
    first = office.question("work")
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and first["task"][:8] in said
    said = lead.uses("propose_work", work=first["task"][:8], what="It opens too.", reviewer={"tool": "claude"})[1]
    asked = office.question("work")
    assert asked["id"] != first["id"] and asked["about"]["agreed"]["what"] == "It opens too."
    assert asked["about"]["agreed"]["right"] == GATE["right"] and "reviewed by Claude Code" in said
    assert "nothing changed" in lead.uses("propose_work", work=first["task"][:8])[1]
    assert not lead.uses("propose_work", work="nothing1", what="x")[0]


def test_the_lead_can_say_how_it_goes_from_the_records(office, chat, on):
    lead = office.lead(chat)
    assert lead.uses("work")[1].endswith("\nThere's no work yet.")
    propose(lead)
    task = office.question("work")["task"]
    assert lead.uses("work")[1].endswith(
        f"\n- {task[:8]} The gate squeaks (ticket 1): waits for the owner's approval")
    office.answer(office.question("work"), ["yes"])
    office.worker()
    assert "build: it's at work" in lead.uses("work")[1]
    told = lead.uses("work", work=task[:8])[1]
    assert "- build, by Claude Code: going" in told and "- first review, by Codex: not begun" in told
    assert "Start this work: The gate squeaks? Yes, start it" in told


# All of them together.


def test_from_a_proposal_to_the_merge_while_the_talk_goes_on(office, chat, on, repo, git, commit, ran):  # noqa: F811
    lead = office.lead(chat)
    propose(lead)
    lead.says("I put it in front of you.")
    office.tools.does = works_as_asked(commit)
    office.answer(office.question("work"), ["yes"])
    asked = office.until(lambda: [one for one in office.store.state()["decisions"] if one["kind"] == "merge"], "it")[0]
    before = office.texts(chat)
    assert not [text for by, text, _ in before if "shuts now" in str(text)]  # what a worker says isn't in here
    office.answer(asked, ["yes"])
    office.until(lambda: office.store.tasks()[0]["tidied"], "the end")
    assert office.store.tasks()[0]["state"] == "done" and (repo / "gate.txt").exists()
    assert len({one.id for one in office.tools.opened}) == 4  # the lead, the builder and two reviewers


def test_what_the_owner_does_goes_to_whom_it_belongs(office, chat, on):
    lead = office.lead(chat)
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    worker = office.worker()
    (talk,) = office.store.state()["worker_conversations"]
    office.say(talk["id"], "Paint it green.")
    office.until(lambda: "Paint it green." in worker.got, "it")
    assert not [text for text in lead.got if "green" in text]
    office.team.opened(talk["id"])
    office.team.stop(talk["id"])
    assert worker._over.is_set() and not lead._over.is_set()
    task = office.store.tasks()[0]["id"]
    office.until(lambda: [one for one in office.store.state()["decisions"] if one["kind"] == "held"], "it")
    office.team.again(talk["id"])
    again = office.until(lambda: [one for one in office.tools.opened if one not in (lead, worker) and one.got], "it")
    assert len(again) == 1
    with pytest.raises(AeError):
        office.team.fresh(talk["id"])
    with pytest.raises(AeError, match="no builder with abacus"):
        office.team.use(task, "builder", "abacus")
    office.team.use(task, "builder", "codex", "small")
    assert again[0]._over.is_set()
    plan = office.question("work")["about"]["workflow"]
    assert (plan[0]["tool"], plan[0]["model"], plan[1]["tool"]) == ("codex", "small", "codex")
    office.team.drop(task, "No need.")
    assert office.store.tasks()[0]["state"] == "dropped"


def test_a_message_that_a_worker_has_not_got_can_be_taken_back(office, chat, on):
    propose(office.lead(chat))
    office.answer(office.question("work"), ["yes"])
    office.worker()
    task = office.store.tasks()[0]["id"]
    (talk,) = office.store.state()["worker_conversations"]
    office.team.hold(task)
    entry = office.say(talk["id"], "Paint it green.")
    assert office.team.take_back(entry["id"])["state"] == "cut off"
    assert not office.store.waiting(talk["id"])


def test_the_tools_there_are(office):
    office.tools.each["codex"].there = False
    claude, codex = office.team.tools()
    assert (claude["name"], claude["there"], claude["install"]) == ("claude", True, "")
    assert (codex["label"], codex["there"], codex["install"]) == ("Codex", False, "Install it")
    assert claude["models"][:2] == ["auto", "opus"] and codex["models"] == ["auto"]
    assert claude["usual"] == {"builder": {"model": "auto", "effort": "auto"}, "reviewer": {"model": "auto", "effort": "high"}}


def test_it_can_be_ended_while_everyone_is_at_work(office, chat, on):
    propose(office.lead(chat))
    office.answer(office.question("work"), ["yes"])
    office.worker()
    office.close()
    office.open()
    (attempt, *_) = office.store.state()["attempts"]
    assert (attempt["state"], attempt["why"]) == ("stopped", "ae stopped")


def test_without_checks_there_is_nothing_that_they_leave_out_or_need(office, chat):
    lead = office.lead(chat)
    assert lead.uses("offer_work", checks=" ", setup="", network=True, leaves_out="Those in a browser.", lands="laptop")[0]
    about = office.question("switch")["about"]
    assert (about["checks"], about["leaves_out"], about["network"]) == ("", "", False)


def test_what_the_terminal_ae_left_is_not_in_the_way(office, chat, on, repo, git, commit):  # noqa: F811
    """Worktrees and branches with commits of their own, also with the very name that new work would get."""
    old = repo.with_name("shop-1-the-gate-squeaks")
    git("worktree", "add", "-b", "1-the-gate-squeaks", str(old), cwd=repo)
    commit(old, "mine.txt", "half done\n")
    (old / "loose.txt").write_text("the owner's")
    tip = git("rev-parse", "1-the-gate-squeaks", cwd=repo)
    propose(office.lead(chat))
    office.answer(office.question("work"), ["yes"])
    office.worker()
    folder = office.store.tasks()[0]["worktree"]
    assert folder and folder != str(old) and os.path.isdir(folder)
    assert git("rev-parse", "1-the-gate-squeaks", cwd=repo) == tip and (old / "loose.txt").read_text() == "the owner's"


SETUP = f"{sys.executable} -c \"open('made.txt', 'w').write('x')\""
LOOKS = f"{sys.executable} -c \"assert open('readme.txt').read()\""
KINDS = {
    "goes to GitHub": {"checks": LOOKS, "setup": "", "lands": "github"},
    "stays here": {"checks": LOOKS, "setup": "", "lands": "laptop"},
    "no checks": {"checks": "", "setup": "", "lands": "laptop"},
    "needs a setup": {"checks": f"{sys.executable} -c \"assert open('made.txt').read()\"", "setup": SETUP, "lands": "laptop"},
    "leaves something out": {"checks": LOOKS, "setup": "", "leaves_out": "The tests in a browser.", "lands": "laptop"},
}


@pytest.mark.unheld
@pytest.mark.skipif(sys.platform == "win32", reason="its shell takes these commands another way")
@pytest.mark.parametrize("kind", KINDS)
def test_each_kind_of_project_from_the_switch_to_the_merge(kind, office, chat, repo, git, commit, request):
    """With real git, and checks that really run, held where that's possible."""
    if kind == "goes to GitHub":
        pulls = request.getfixturevalue("github")
        pulls.rollup = [check()]
        request.getfixturevalue("monkeypatch").setattr(merging, "ASKS_EVERY", 0.05)
        save_project("shop", ProjectSettings())
    commit(repo, ".gitignore", "made.txt\n.env\n")
    if kind == "goes to GitHub":
        git("push", "origin", "main", cwd=repo)
    (repo / ".env").write_text("KEY=made-up")
    lead = office.lead(chat)
    if KINDS[kind]["checks"]:
        assert switch_on(office, lead, **KINDS[kind])["state"] == "passed"
    else:  # there's nothing to try
        lead.uses("offer_work", **KINDS[kind])
        office.answer(office.question("switch"), ["yes"])
    office.tools.does = works_as_asked(commit)
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    asked = office.until(lambda: [one for one in office.store.state()["decisions"] if one["kind"] == "merge"], "it")[0]
    assert asked["about"].get("leaves_out", "") == KINDS[kind].get("leaves_out", "")
    assert asked["about"]["checked"] is bool(KINDS[kind]["checks"])
    folder = office.store.tasks()[0]["worktree"]
    assert not os.path.exists(os.path.join(folder, ".env"))
    office.answer(asked, ["yes"])
    office.until(lambda: office.store.tasks()[0]["tidied"], "the end")
    assert office.store.tasks()[0]["state"] == "done" and not os.path.exists(folder)
    if kind == "goes to GitHub":
        assert pulls.merges == 1
    else:
        assert (repo / "gate.txt").exists()
    assert (repo / ".env").read_text() == "KEY=made-up"


def test_what_was_there_before_the_update_begins_off_and_its_talk_is_as_it_was(office, chat, on):
    """Work that an ae without the switch had going. Nothing in its database says that the owner switched it on."""
    lead = office.lead(chat)
    propose(lead)
    lead.says("It's yours to approve.")
    office.answer(office.question("work"), ["yes"])
    office.worker()
    office.until(lambda: all(one["state"] == "done" for one in office.store.conversation(chat)["entries"]), "quiet")
    task, said = office.store.tasks()[0], office.store.conversation(chat)
    office.team.close()
    office.store._db.execute("PRAGMA foreign_keys = OFF")  # what the lead was told of it stays
    with office.store._db:
        office.store._db.execute(
            "DELETE FROM entry WHERE decision IN (SELECT id FROM decision WHERE kind = 'switch')")
        office.store._db.execute("DELETE FROM decision WHERE kind = 'switch'")
    office.store.close()
    before = len(office.tools.opened)
    office.open()
    time.sleep(0.5)
    new = [one.start.instructions for one in office.tools.opened[before:]]
    assert all("You are the lead" in each for each in new), new
    now = office.store.work(task["id"])
    assert now.switch is None and workflow.next_step(now).why == workflow.OFF_HERE and os.path.isdir(task["worktree"])
    kept = {one["id"] for one in said["entries"] if one["kind"] != "question"}
    assert kept and kept <= {one["id"] for one in office.store.conversation(chat)["entries"]}
    office.say(chat, "Hello again")
    office.until(lambda: any("Hello again" in str(one.got) for one in office.tools.opened[before:]), "the lead")


def test_the_owner_sees_who_may_be_open_in_a_terminal_and_never_what_is_in_a_secret(office, chat, repo, monkeypatch):
    (repo / ".env").write_text("KEY=made-up")

    def one(name, project, doing):
        return SimpleNamespace(name=name, role="", ticket="", project=str(project), doing=doing)

    monkeypatch.setattr(agents, "everyone", lambda: [
        one("shop-1-gate", repo, agents.WORKING), one("shop-2-done", repo, agents.STOPPED),
        one("pond-3-fish", repo.parent / "pond", agents.WORKING)])
    seen = office.team.building(office.store.project_of(chat)["id"])
    assert [each["name"] for each in seen["terminal"]] == ["shop-1-gate"]
    assert seen["secrets"] == [".env"] and "made-up" not in str(seen)

    def broken():
        raise AeError("It can't be read.")

    monkeypatch.setattr(agents, "everyone", broken)
    assert office.team.building(office.store.project_of(chat)["id"])["terminal"] == []


def test_off_is_off_also_when_the_owner_said_yes_more_than_once(office, chat, on, ran):  # noqa: F811
    lead, project = office.lead(chat), office.store.project_of(chat)["id"]
    switch_on(office, lead, checks="make other")
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    office.worker()
    before = len(office.tools.opened)
    office.team.switch_off(project)
    time.sleep(0.5)
    assert office.store.switched(project) == {} and len(office.tools.opened) == before
    assert not office.store.tasks()[0]["state"] == "done" and not office.store.work(office.store.tasks()[0]["id"]).going


def test_off_closes_an_open_question_about_it(office, chat, ran):  # noqa: F811
    office.lead(chat).uses("offer_work", checks="make check", setup="", lands="laptop")
    asked = office.question("switch")
    office.team.switch_off(office.store.project_of(chat)["id"])
    with pytest.raises(AeError):
        office.answer(asked, ["yes"])
    assert not ran.commands and not office.store.switched(office.store.project_of(chat)["id"])


def test_off_stops_the_agent_at_once_and_the_try_too(office, chat, on, ran):  # noqa: F811
    lead, begun, go = office.lead(chat), threading.Event(), threading.Event()
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    worker = office.worker()
    ran.does = lambda folder: (begun.set(), go.wait(20))
    lead.uses("offer_work", checks="make other")
    office.answer(office.question("switch"), ["yes"])
    assert begun.wait(20)
    off = threading.Thread(target=office.team.switch_off, args=(office.store.project_of(chat)["id"],))
    off.start()
    assert worker._over.wait(10) and off.is_alive()
    (_, stop), = office.team.works.trials._going.values()
    assert stop.wait(5)
    go.set()
    off.join(20)
    assert not off.is_alive() and not office.team.works.trials._going


def test_a_try_begins_nothing_more_after_off_also_while_ae_is_busy_elsewhere(office, chat, ran):  # noqa: F811
    begun, go = threading.Event(), threading.Event()
    ran.does = lambda folder: (begun.set(), go.wait(20))
    lead = office.lead(chat)
    lead.uses("offer_work", checks="make check", setup="make ready", lands="laptop")
    office.answer(office.question("switch"), ["yes"])
    assert begun.wait(20)
    propose(lead)
    (_, stop), = office.team.works.trials._going.values()
    off = threading.Thread(target=office.team.switch_off, args=(office.store.project_of(chat)["id"],))
    with office.team.works._lane(office.store.tasks()[0]["id"]).acting:  # such as a fetch for work that had begun there
        off.start()
        assert stop.wait(5)
        go.set()
        time.sleep(0.5)
        assert [one for one, _ in ran.commands] == ["make ready"]
    off.join(20)
    assert not off.is_alive()


def test_work_for_github_can_be_proposed_again_once_the_project_stays_on_this_laptop(office, chat, origin, ran):  # noqa: F811
    lead = office.lead(chat)
    switch_on(office, lead, lands="github")
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    office.worker()
    switch_on(office, lead, lands="laptop")
    task = office.store.tasks()[0]
    worked, told = lead.uses("propose_work", work=task["id"][:8], changed="It stays on this laptop.")
    assert worked, told
    now = office.store.tasks()[0]["agreed"]
    assert now["lands"] == "laptop" and now["into"] == "main"
