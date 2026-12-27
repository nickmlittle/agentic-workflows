"""The lead proposing work and telling how it goes, and everyone who works for the owner together."""

import pytest
from simulated_work import Tools, works_as_asked
from test_service_leads import Bench
from test_service_merging import commit, ran  # noqa: F401

from ae import sessions, tickets
from ae.errors import AeError
from ae.rules import workflow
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
                f"ae itself: {self.team.works.doing.get(task['id'])}. Held for: {task['held']}, "
                f"{self.team.works._could_not.get(task['id'])}. Open questions: {asked}")

    def close(self):
        self.team.close()
        self.store.close()


@pytest.fixture
def office(home, repo, monkeypatch):
    monkeypatch.setattr(engine, "OFFERED", True)
    monkeypatch.setattr(sessions, "ENDS_WITHIN", 0.1)  # a simulated one has no program that ends
    office = Office(home / "service" / "ae.db")
    yield office
    office.close()


@pytest.fixture
def chat(office, repo):
    chat = office.project("Shop", [repo])
    tickets_of(office.store.state()["projects"][0]).new(tickets.Draft("The gate squeaks"))
    return chat


def propose(lead, **given):
    worked, said = lead.uses("propose_work", **{**GATE, **given})
    assert worked, said
    return said


# The switch.


def test_the_switch_is_off():
    """Until the page can show what the owner approves, which is ticket 133."""
    assert not engine.OFFERED


def test_with_the_switch_off_a_lead_is_as_before(office, chat, monkeypatch):
    office.close()
    monkeypatch.setattr(engine, "OFFERED", False)
    office.open()
    start = office.lead(chat).start
    assert {one.name for one in start.tools} == {"look_up", "tickets", "ask_owner", "write_down", "propose_tickets"}
    assert "You don't build.\n" in start.instructions and "propose_work" not in start.instructions
    assert "Nobody can be started from this page" in start.instructions and "\nWork, as it was" not in start.instructions


def test_with_it_on_a_lead_can_propose_work_and_knows_what_goes_on(office, chat):
    start = office.lead(chat).start
    assert {"work", "propose_work"} < {one.name for one in start.tools}
    assert "Nobody can be started" not in start.instructions and "you propose work" in start.instructions
    assert "Work, as it was then" in start.instructions


# What it proposes.


def test_a_proposal_is_filled_in_from_the_settings_and_asked_as_a_question(office, chat):
    save_project("shop", ProjectSettings(check_command="make check", local_main="main"))
    said = propose(office.lead(chat))
    asked = office.question("work")
    assert asked["question"] == "Start this work: The gate squeaks?"
    assert asked["about"]["agreed"] == {
        "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."], "checks": "make check",
        "setup": "", "network": False, "repo": "shop", "into": "main", "lands": "laptop"}
    by = {one["role"]: one["tool"] for one in asked["about"]["workflow"]}
    assert by == {"builder": "claude", "reviewer": "codex", "ae": "ae"}
    assert "built by Claude Code" in said and "reviewed by Codex" in said and "stays on this laptop" in said


def test_the_models_are_the_ones_from_the_settings(office, chat):
    from ae.settings import Choice, ToolSettings

    save_settings(Settings(tool="claude", terminal="cmux", tools={
        "claude": ToolSettings(everyday=Choice("small", "low")), "codex": ToolSettings(reviews=Choice("keen", "high"))}))
    propose(office.lead(chat))
    plan = office.question("work")["about"]["workflow"]
    assert [(one["model"], one["effort"]) for one in plan[:2]] == [("small", "low"), ("keen", "high")]


def test_without_codex_the_same_tool_reviews(office, chat):
    office.tools.each["codex"].there = False
    propose(office.lead(chat))
    assert {one["tool"] for one in office.question("work")["about"]["workflow"][:5]} == {"claude"}


def test_what_is_wrong_with_a_proposal_is_told_to_the_lead_and_the_owner_is_not_asked(office, chat, repo):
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
    worked, said = lead.uses("propose_work", **GATE)
    assert not worked and "Nobody has said whether this project's work may leave the laptop." in said
    save_project("shop", ProjectSettings())
    propose(lead)
    assert office.question("work")["about"]["agreed"]["lands"] == "github"


def test_a_ticket_has_one_piece_of_work_which_can_be_changed(office, chat):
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


def test_the_lead_can_say_how_it_goes_from_the_records(office, chat):
    lead = office.lead(chat)
    assert lead.uses("work")[1] == "There's no work yet."
    propose(lead)
    task = office.question("work")["task"]
    assert lead.uses("work")[1] == (
        f"- {task[:8]} The gate squeaks (ticket 1): waits for the owner's approval")
    office.answer(office.question("work"), ["yes"])
    office.worker()
    assert "build: it's at work" in lead.uses("work")[1]
    told = lead.uses("work", work=task[:8])[1]
    assert "- build, by Claude Code: going" in told and "- first review, by Codex: not begun" in told
    assert "Start this work: The gate squeaks? Yes, start it" in told


# All of them together.


def test_from_a_proposal_to_the_merge_while_the_talk_goes_on(office, chat, repo, git, commit, ran):  # noqa: F811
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


def test_what_the_owner_does_goes_to_whom_it_belongs(office, chat):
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


def test_a_message_that_a_worker_has_not_got_can_be_taken_back(office, chat):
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


def test_it_can_be_ended_while_everyone_is_at_work(office, chat):
    propose(office.lead(chat))
    office.answer(office.question("work"), ["yes"])
    office.worker()
    office.close()
    office.open()
    (attempt, *_) = office.store.state()["attempts"]
    assert (attempt["state"], attempt["why"]) == ("stopped", "ae stopped")
