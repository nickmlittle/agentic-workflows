"""What the owner says to a builder is answered by it, written on its ticket in a line, and known to the lead at its
next turn."""

from outside import commit, programs, ran  # noqa: F401
from team_tools import chat, office, on, propose  # noqa: F401

from ae.rules import going
from ae.service.desk import tickets_of

SAID = "Use the old hinge.\nIt's stronger."
LINE = "The owner told the builder: “Use the old hinge. It's stronger.”"


def building(office, chat):
    """The lead, and a builder that's at work on ticket 1."""
    lead = office.lead(chat)
    propose(lead)
    office.answer(office.question("work"), ["yes"])
    builder = office.worker()
    lead.says("Proposed.")
    office.until(lambda: not any(one._busy for one in office.team.leads._leads.values()), "the end of the lead's turn")
    return lead, builder


def talk_of_builder(office):
    (task,) = office.store.tasks()
    (attempt,) = office.store.work(task["id"]).attempts
    return office.store.talk_of(attempt["id"])["id"]


def on_the_ticket(office):
    project = office.store.state()["projects"][0]
    return "\n".join(one.text for one in tickets_of(project).show("1").comments)


def got(office):
    return [one for each in office.tools.opened if "You are the lead" in each.start.instructions for one in each.got]


def test_it_is_answered_and_written_on_the_ticket_in_a_line_and_the_lead_hears_with_its_next_turn(office, chat, on, repo, commit, programs, ran):  # noqa: F811
    lead, builder = building(office, chat)
    talk = talk_of_builder(office)
    before = len(got(office))
    office.say(talk, SAID)
    office.until(lambda: SAID in builder.got, "the builder to get it")
    builder.says("I'll use it.")
    office.until(lambda: LINE in on_the_ticket(office), "the line")
    assert len(got(office)) == before  # it doesn't wake the lead
    office.say(chat, "How is it going?")
    said = office.until(lambda: next((one for one in got(office) if "How is it going?" in one), None), "the lead's turn")
    assert "Use the old hinge." in said and "ticket 1" in said
    assert said.index("Use the old hinge.") < said.index("How is it going?")  # as news from ae, and not as their words
    assert said.startswith("[from ae]")
    assert on_the_ticket(office).count("old hinge") == 1


def test_words_taken_back_are_neither_written_nor_told(office, chat, on, repo, commit, programs, ran):  # noqa: F811
    lead, builder = building(office, chat)
    talk = talk_of_builder(office)
    said = office.store.say(talk, SAID, "")  # the builder hasn't been handed it
    office.store.take_back(said["id"])
    office.say(chat, "How is it going?")
    told = office.until(lambda: next((one for one in got(office) if "How is it going?" in one), None), "the lead's turn")
    assert "hinge" not in told and "hinge" not in on_the_ticket(office)


def test_a_long_message_is_one_line_on_the_ticket(office, chat, on, repo, commit, programs, ran):  # noqa: F811
    lead, builder = building(office, chat)
    office.say(talk_of_builder(office), "Very\n\n" + "long " * 200)
    builder.says("Understood.")
    line = office.until(lambda: next((one for one in on_the_ticket(office).splitlines() if "told the builder" in one), None), "the line")
    assert len(line) < 260 and line.endswith("…”")


def test_an_at_sign_in_their_words_notifies_nobody_on_github():
    line = going.noted_on_ticket("Make it a @dataclass, as @someone did.")
    assert "@d" not in line and "@s" not in line
    assert line.replace("\u200b", "") == "The owner told the builder: “Make it a @dataclass, as @someone did.”"
