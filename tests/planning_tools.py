"""A talk in which a stream's plan is made: the records and the tickets, with no agent and no git."""

import pytest
from simulated_work import AGENTS, AGREED, switched_on

from ae import tickets
from ae.rules import decisions, planning as rules, workflow
from ae.service import planning
from ae.service.desk import Desk, tickets_of
from ae.service.store import Store

WINTER = {
    "outcome": "Winter sale prices show in the shop.", "hours": 4,
    "tickets": [{"title": "Start and end by date", "text": "With two dates."},
                {"title": "Sale price in the basket", "text": "As in the list.", "waits": ["Does the basket show it?"]}],
    "open": ["Does the basket show it?"],
}


@pytest.fixture
def plain_plans_build():
    """A plain chat's plan of two or more tickets starts nothing. What ae makes of a yes to a plan is the same for the one
    that "Start building" gives, so tests of that let it through. With a patch of its own, so that a test's `undo` leaves it."""
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(rules, "why_not_start_plain", lambda about, under_way: "")
        yield


class Talk:
    def __init__(self, path):
        self.path = path
        self.store = Store(path)
        made = self.store.make_project("Shop")
        self.project, self.chat = made["project"]["id"], made["conversation"]["id"]
        self.tracker = tickets_of(made["project"])
        switched_on(self.store, self.chat, AGREED)
        self.session = self.store.begin_session(self.chat, "claude")["id"]

    def says(self, text):
        said = self.store.say(self.chat, text, "")
        self.store.given(said["id"], self.session)
        return said["id"]

    def plan(self, chat="", **given):
        """What the lead's tool answers."""
        desk = Desk(self.store, self.store.project(self.project), chat or self.chat, make=self.make)
        return next(one for one in desk.tools() if one.name == "plan").does(given)

    def make(self, decision):
        return planning.start(self.store, self.tracker, decision)

    def open_questions(self, kind=decisions.PLAN):
        return [one for one in self.store.decisions(self.project) if one["kind"] == kind and one["state"] == "open"]

    def asked(self, kind=decisions.PLAN):
        (one,) = self.open_questions(kind)
        return one

    def press(self, choice="yes", kind=decisions.PLAN):
        return self.store.answer(self.asked(kind)["id"], [choice])

    def agrees(self):
        """The owner presses, and ae makes it."""
        return self.make(self.press()["id"])

    @property
    def its(self):
        return self.store.plans(self.project)[0]

    @property
    def content(self):
        return self.its["content"]

    @property
    def stream(self):
        (one,) = self.store.streams(self.project)
        return one

    def all_tickets(self):
        return {one.id: one for one in self.tracker.open_tickets()}

    def titled(self, title):
        (one,) = [one for one in self.tracker.open_tickets() if one.title == title]
        return one

    def work(self, ticket, chat="", **more):
        """Proposed, as the lead's tool does it: the yes to a plan can cover it."""
        (made,) = self.store.propose_together(chat or self.chat, [{"ticket": ticket, "title": "The sale", "agreed": {**AGREED, **more}, "agents": AGENTS}])
        return made["id"], *self.store.start_agreed(made["id"])

    def approved(self, task):
        return workflow.approved(self.store.work(task))

    def again(self):
        self.store.close()
        self.store = Store(self.path)

    def in_the_backlog(self, title, **more):
        return self.tracker.new(tickets.Draft(title, **more)).id
