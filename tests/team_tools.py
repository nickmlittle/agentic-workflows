"""A lead and its agents together, as the page has them, in tests."""

import pytest
from simulated_work import AGREED, Tools, how_far, switched_on
from test_service_leads import Bench

from ae import sessions, tickets
from ae.service import work as engine
from ae.service.desk import tickets_of
from ae.service.store import Store

GATE = {"ticket": "1", "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."]}


class Office(Bench):
    """The owner with their team, as `ae app` has it."""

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
        return "\n".join([str(super().told()), *(how_far(self.store, self.team.works, one) for one in self.store.tasks())])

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
