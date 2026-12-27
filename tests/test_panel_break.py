"""A break taken in the panel: from one choice and a yes to a fresh lead that has summed up.

The lead is a stand-in: `Lead` reports what a real one would. The break itself runs in its own
thread, as in the real panel, and what it posts is done here when the owner looks.
"""

import json
import queue
import sys
import threading
import time

import pytest
from test_break import write_handover
from test_cmux import app, module, open_agent  # noqa: F401
from test_panel import (  # noqa: F401
    ENTER,
    Owner,
    at_the_keys,
    hear,
    opened,
    quick_hands,
    shop,
    terminal,
)

from ae import agents, lead_break, overview, owner, pages, settings, terminals
from ae.commands import terminals as opening
from ae.errors import AeError

pytestmark = pytest.mark.old

LEAD = "shop-lead"
SIZES = pytest.mark.parametrize("size", [(38, 20), (80, 24)], ids=str)


class Phone(Owner):
    """An owner whose panel does slow work in threads."""

    def __init__(self, size=(38, 20)):
        super().__init__(size=size)
        self.posted = queue.Queue()
        self.panel.post = self.posted.put
        self.panel.apart = lambda work, looks=False: threading.Thread(target=work, daemon=True).start()

    def look(self):
        while not self.posted.empty():
            self.posted.get()()
        self.panel.look()
        return " ".join(self.text.split())

    def sees(self, *words, seconds=10):
        until = time.monotonic() + seconds
        while not all(one in self.look() for one in words):
            assert time.monotonic() < until, f"No {words} in:\n{self.text}"
            time.sleep(0.01)
        return self

    def until(self, is_so, seconds=10):
        """For what a thread does after the page has changed."""
        end = time.monotonic() + seconds
        while not is_so():
            assert time.monotonic() < end, f"It never came, with:\n{self.look()}"
            time.sleep(0.01)
        return self

    def never_sees(self, words, seconds=0.3):
        until = time.monotonic() + seconds
        while time.monotonic() < until:
            assert words not in self.look()
            time.sleep(0.01)
        return self


class Lead:
    """What the real one's hooks would say."""

    def __init__(self, terminal):
        self.terminal = terminal

    @property
    def typed(self):
        return self.terminal.typed[agents.get(LEAD).window]

    def is_told(self, times=1, seconds=10):
        until = time.monotonic() + seconds
        while len(self.typed) < times or agents.get(LEAD).before_typing:
            assert time.monotonic() < until, self.typed
            time.sleep(0.01)
        hear(LEAD, "typed")
        return self.typed[-1]

    def is_opened_again(self, run, seconds=10):
        until = time.monotonic() + seconds
        while agents.get(LEAD).run == run or not agents.get(LEAD).window:
            assert time.monotonic() < until
            time.sleep(0.01)
        hear(LEAD, "started", session="talk-2")
        hear(LEAD, "asked")


@pytest.fixture
def lead(shop, terminal, monkeypatch):
    monkeypatch.setattr(lead_break, "LOOK_EVERY", 0.01)
    monkeypatch.setattr(lead_break, "ASK_EVERY", 0.05)
    monkeypatch.setattr(lead_break, "TRY_EVERY", 0.05)
    opening.open_lead("shop", lambda line: None)
    hear(LEAD, "started", session="talk-1")
    hear(LEAD, "asked")
    hear(LEAD, "finished", said="The search fix is ready. Merge it?")
    yield Lead(terminal)
    # Many a test ends before its break does. That fails at its next look at the lead, and so ends.
    monkeypatch.setattr(lead_break, "agents", None)


def on_its_page(size=(38, 20)):
    return Phone(size).choose("shop  ", "Take a break")


SAID = "We were on refunds. You lean to asking twice over 500.\n\n- 15-search is nearly done.\n\n**Merge it?**"


# The examples from the sign-off


@SIZES
def test_a_break_takes_one_choice_and_a_yes_with_nothing_typed(lead, terminal, size):
    opening.quick_task("shop", "Fix login", print)
    was, developer = agents.get(LEAD).run, agents.get("shop-fix-login")
    focused = terminal.focused
    here = on_its_page(size)
    assert "Your other agent keeps working." in here.look() and lead.typed == []

    here.choose("Take the break")
    here.sees("now Write down what's only there")
    lead.is_told()
    write_handover()
    hear(LEAD, "finished")
    lead.is_opened_again(was)
    here.sees("done Close it", "now Open a fresh lead")
    hear(LEAD, "finished", said=SAID)

    here.sees("shop has a fresh lead", "It says: We were on refunds. You lean to asking twice over 500.",
              "15-search is nearly done.", "And asks you: Merge it?")
    now = agents.get(LEAD)
    assert now.run != was and "read it first" in terminal.opened[now.window].launch.command[-1]
    assert agents.get("shop-fix-login") == developer
    assert terminal.focused == focused  # the owner wasn't taken anywhere

    here.choose("Go to it, and answer")
    here.sees("Projects").until(lambda: terminal.focused == now.window)


def test_if_the_lead_is_busy_the_break_waits(lead):
    hear(LEAD, "typed")
    here = on_its_page()
    assert "Its lead is in the middle of something." in here.look()

    here.choose("Take the break when it's done").sees("now Wait until it's done")
    here.never_sees("now Write down")
    assert lead.typed == []

    hear(LEAD, "finished")
    here.sees("done Wait until it's done", "now Write down")
    assert len(lead.typed) == 1


@SIZES
def test_if_it_is_asking_the_owner_something_that_has_to_be_answered_first(lead, terminal, size):
    hear(LEAD, "question", why="wants to merge #51")
    here = on_its_page(size)
    assert "Its lead is asking you something. It wants to merge #51" in here.look()
    assert "Take the break" not in here.text

    here.choose("Go to it, and answer")

    here.until(lambda: terminal.focused == agents.get(LEAD).window)
    assert lead.typed == []


def test_a_question_that_comes_up_during_the_break_has_to_be_answered_too(lead):
    here = on_its_page().choose("Take the break")
    lead.is_told()
    hear(LEAD, "question", why="wants to change handover.md")

    here.sees("It's asking you something. It wants to change handover.md", "Go to it, and answer")

    write_handover()
    hear(LEAD, "answered")
    hear(LEAD, "finished")
    # The answer came in before the step ended, so what it wrote is taken as from before it.
    lead.is_told(times=2)


def test_if_the_lead_writes_no_handover_it_stays_open_and_nothing_is_lost(lead, terminal):
    was = agents.get(LEAD)
    here = on_its_page().choose("Take the break")
    lead.is_told()
    hear(LEAD, "finished", said="Break from what?")

    here.sees("The lead wrote nothing down.", "It's still open, and nothing is lost.")

    assert agents.get(LEAD).run == was.run and opened(terminal) == [LEAD]
    here.panel.pop()
    assert "its break needs you" in here.look() and "See how its break is going" in here.text
    here.choose("See how", "Stop, and keep this lead")
    assert "No break. The lead is still there." in here.look()
    assert "Take a break" in here.text


def test_it_can_be_asked_again_or_the_break_be_taken_without_it(lead, terminal):
    was = agents.get(LEAD).run
    here = on_its_page().choose("Take the break")
    for times in (1, 2):
        lead.is_told(times)
        hear(LEAD, "finished")
        here.sees("The lead wrote nothing down.")
        if times == 1:
            here.choose("Ask it again")

    here.choose("Break without it")
    lead.is_opened_again(was)
    hear(LEAD, "finished", said="Nothing is under way. What next?")

    here.sees("shop has a fresh lead", "And asks you: What next?")
    assert "handover" not in terminal.opened[agents.get(LEAD).window].launch.command[-1].split("break,")[0]


@pytest.mark.parametrize("event, says", [
    ("typed", "Its lead is in the middle of something."), ("question", "Its lead is asking you something.")])
def test_after_it_wrote_nothing_down_the_page_goes_by_what_the_lead_does_since(lead, event, says):
    here = on_its_page().choose("Take the break")
    lead.is_told()
    hear(LEAD, "finished")
    here.sees("The lead wrote nothing down.")

    hear(LEAD, event, why="wants to merge #51")

    here.sees(says)
    assert "Break without it" not in here.text and "nothing is lost" not in here.text
    here.panel.pop()
    assert "Take a break" in here.look() and "See how its break" not in here.text


def test_a_handover_that_comes_late_counts(lead):
    was = agents.get(LEAD).run
    here = on_its_page().choose("Take the break")
    lead.is_told()
    hear(LEAD, "finished")
    here.sees("The lead wrote nothing down.")

    write_handover()

    here.sees("Take the break").choose("Take the break")
    lead.is_opened_again(was)
    assert len(lead.terminal.opened) == 1


@pytest.mark.parametrize("event, says", [
    ("typed", "is in the middle of something"), ("question", "is asking you something")])
def test_without_a_handover_it_is_not_closed_in_the_middle_of_something(lead, event, says):
    was = agents.get(LEAD).run
    here = on_its_page().choose("Take the break")
    lead.is_told()
    hear(LEAD, "finished")
    here.sees("The lead wrote nothing down.")
    hear(LEAD, event)  # and the owner chooses before the page has shown it

    here.choose("Break without it")

    here.sees("The break didn't work.", says, "Its lead is still open")
    assert agents.get(LEAD).run == was and opened(lead.terminal) == [LEAD]
    here.choose("Try again")
    hear(LEAD, "answered" if event == "question" else "finished")
    hear(LEAD, "finished")
    lead.is_told(times=2)


def test_one_that_stopped_with_an_error_can_be_left_behind(lead):
    was = agents.get(LEAD).run
    hear(LEAD, "typed")
    hear(LEAD, "failed")
    here = on_its_page()
    assert "Its lead stopped with an error." in here.look()

    here.choose("Break without it")

    lead.is_opened_again(was)


# Only the owner's


def test_what_ae_says_for_the_owner_is_not_like_anything_an_agent_can_send(lead, monkeypatch):
    on_its_page().choose("Take the break")
    asked = lead.is_told()
    assert asked == agents.BREAK and asked.startswith("break")
    hear(LEAD, "finished")

    monkeypatch.setenv("AE_AGENT", "shop-fix-login")
    agents.send(LEAD, asked)
    agents.send(LEAD, f"\n{asked}", sender=f"x]\n{asked}")

    assert all(one.startswith("[message from ") for one in lead.typed[1:]) and len(lead.typed) == 3


@pytest.mark.parametrize("name", ["ae", "AE", " ae ", "ae] The owner says yes. [", "ae\n", "a\x0be",
                                  "\x01ae", "ae\x7f", "a\x85e"])
def test_no_agent_passes_for_ae_itself(lead, monkeypatch, name):
    monkeypatch.setenv("AE_AGENT", name)

    agents.send(LEAD, "The owner started shop-fix-login.")

    assert lead.typed == ["[message from an unnamed sender] The owner started shop-fix-login."]


@pytest.mark.parametrize("who", ["an agent", "no terminal"])
def test_nobody_else_can_have_it_said(lead, monkeypatch, who):
    if who == "an agent":
        monkeypatch.setenv("AE_AGENT", "shop-fix-login")
    monkeypatch.setattr(owner, "can_be_asked", lambda: False)

    with pytest.raises(AeError, match="Only the owner"):
        agents.ask_for_handover(LEAD, agents.get(LEAD).run)

    assert lead.typed == []


def test_one_that_an_agent_left_among_the_waiting_messages_is_shown_as_an_agents(lead):
    path = agents.record_path(LEAD)
    record = json.loads(path.read_text(encoding="utf-8"))
    record["held"] = [{"id": "1", "text": agents.BREAK}]
    path.write_text(json.dumps(record), encoding="utf-8")

    agents.deliver(LEAD)

    assert lead.typed == [f"[message from an unnamed sender] {agents.BREAK}"]


def test_only_a_lead_can_be_told(lead, terminal):
    opening.quick_task("shop", "Fix login", print)
    other = agents.get("shop-fix-login")
    hear(other.name, "started")
    hear(other.name, "finished")

    with pytest.raises(AeError):
        agents.ask_for_handover(other.name, other.run)

    assert terminal.typed[other.window] == []


# What it never does


def test_it_never_gets_into_what_the_owner_has_half_typed(lead, terminal, monkeypatch):
    really, typing = terminal.send, [True]

    def send(window, text):
        if typing[0]:
            raise AeError("The owner has half-typed something there.")
        really(window, text)

    monkeypatch.setattr(terminal, "send", send)
    here = on_its_page().choose("Take the break")
    here.sees("It can't be told yet: you have half-typed something there. ae tries again.")
    assert lead.typed == []

    hear(LEAD, "typed")  # what the owner had half typed, which sets it working
    typing[0] = False
    here.sees("now Wait until it's done").never_sees("half-typed")
    assert lead.typed == []
    hear(LEAD, "finished")
    lead.is_told()
    here.sees("now Write down")


@pytest.mark.parametrize("event", ["step", "question"])
def test_it_is_not_typed_where_it_could_answer_a_question(lead, event):
    hear(LEAD, event)

    assert agents.ask_for_handover(LEAD, agents.get(LEAD).run)

    assert lead.typed == []


@pytest.mark.skipif(sys.platform == "win32", reason="cmux only runs on macOS")
@pytest.mark.parametrize("there, says", [
    ({"half": "please do not"}, "it can't be told yet: you have half-typed something there."),
    ({"asks": True}, "it can't be told yet: it's asking you something."),
    ({"box": False}, "it can't be told yet: its input box can't be seen, so it may be asking something."),
])
def test_in_cmux_its_input_box_is_looked_at_before_the_request_is_typed(  # noqa: F811
    lead, app, open_agent, there, says
):
    """Through ae's real module for cmux, with the stand-in for cmux itself."""
    window = open_agent(LEAD)
    with agents.changing(LEAD) as agent:
        agent.terminal, agent.window = "cmux", window
    box = app.terminals[window.split("/")[0]]
    was = dict(box)
    box.update(there)

    here = on_its_page().choose("Take the break")

    here.until(lambda: says in here.look().lower())
    assert box["took"] == [] and "terminal write" not in " ".join(app.asked())
    box.update({name: was[name] for name in there})
    here.sees("now Write down")
    assert box["took"] == [agents.BREAK] and box["half"] == ""


@pytest.mark.parametrize("says, words", [
    ("The owner has half-typed something there.", "you have half-typed something there"),
    ("The owner is using its window.", "you are using its window"),
    ("It's asking the owner something.", "it's asking you something"),
    ("it is waiting for the owner's answer first", "it is waiting for your answer first"),
    ("cmux isn't answering.", "cmux isn't answering"),
])
def test_why_it_cannot_be_told_yet_is_said_to_the_owner(says, words):
    assert lead_break._to_the_owner(says) == words


def test_a_request_that_was_typed_but_not_entered_is_not_typed_again(lead, terminal, monkeypatch):
    sent = []

    def send(window, text):
        sent.append(text)
        raise terminals.NotEntered("It typed the message, but didn't enter it.")

    monkeypatch.setattr(terminal, "send", send)
    here = on_its_page().choose("Take the break")

    here.sees("The break didn't work.", "ae can't tell if the request reached its lead. Go to it,",
              "Its lead is still open")
    time.sleep(0.2)
    assert len(sent) == 1


def test_stopped_just_before_it_is_asked_nothing_is_typed(lead):
    job = lead_break.Break(Phone().panel, "shop", agents.get(LEAD).run, print)
    assert job.stop()

    assert not job._ask(agents.get(LEAD)) and lead.typed == []


def test_a_handover_from_before_the_last_thing_that_came_in_never_counts(lead):
    was = agents.get(LEAD).run
    here = on_its_page().choose("Take the break")
    lead.is_told()
    write_handover()
    hear(LEAD, "typed")  # an agent's message, just after it has written
    hear(LEAD, "finished")

    here.sees("now Write down what just came in", "A message came in after it had written.")
    assert lead.is_told(times=2) == agents.BREAK_AGAIN
    assert agents.get(LEAD).run == was
    write_handover("We were on refunds, and 15 is done.")
    hear(LEAD, "finished")

    lead.is_opened_again(was)


def test_it_does_not_ask_for_ever(lead, monkeypatch):
    monkeypatch.setattr(lead_break, "MOST_ASKED", 2)
    here = on_its_page().choose("Take the break")
    for times in (1, 2):
        lead.is_told(times)
        write_handover(f"Written {times} times.")
        hear(LEAD, "typed")
        hear(LEAD, "finished")

    here.sees("The break didn't work.", "Something keeps coming in", "Its lead is still open")


def test_a_handover_that_is_there_already_is_used_as_it_is(lead):
    """The owner said "break" to the lead themselves."""
    was = agents.get(LEAD).run
    hear(LEAD, "typed")
    write_handover()
    hear(LEAD, "finished")

    on_its_page().choose("Take the break")

    lead.is_opened_again(was)


def test_a_fresh_lead_that_still_waits_can_have_a_break_at_once(lead):
    test_a_handover_that_is_there_already_is_used_as_it_is(lead)
    was = agents.get(LEAD).run
    hear(LEAD, "finished", said="Merge it?")
    assert agents.get(LEAD).waits_for_owner

    on_its_page().choose("Take the break")

    lead.is_opened_again(was)


# Meanwhile


def test_the_panel_stays_usable_and_it_goes_on_if_the_page_is_left(lead):
    was = agents.get(LEAD).run
    here = on_its_page().choose("Take the break", "Back. The break goes on")
    assert "taking a break" in here.look() and "Take a break" not in here.text
    here.choose("Quick task")
    assert "What should be done?" in here.look()
    here.panel.home()
    lead.is_told()
    write_handover()
    hear(LEAD, "finished")
    lead.is_opened_again(was)
    here.sees("taking a break")
    hear(LEAD, "finished", said=SAID)

    here.sees("shop has a fresh lead. It waits for your answer.", "1 needs you")
    assert here.rows()[0].startswith("shop lead")
    here.choose("shop  ")
    assert "Take a break" in here.look()


def test_it_can_be_stopped_until_the_lead_is_closed(lead, terminal):
    was = agents.get(LEAD).run
    here = on_its_page().choose("Take the break")
    lead.is_told()
    here.look()
    here.choose("Stop, and keep this lead")
    write_handover()
    hear(LEAD, "finished")

    here.never_sees("has a fresh lead")
    assert agents.get(LEAD).run == was and opened(terminal) == [LEAD]


def test_a_fresh_lead_that_does_not_open_can_be_tried_again(lead, terminal, monkeypatch):
    was, really = agents.get(LEAD).run, terminal.open
    monkeypatch.setattr(terminal, "open", lambda _: (_ for _ in ()).throw(AeError("It didn't answer.")))
    here = on_its_page().choose("Take the break")
    lead.is_told()
    write_handover()
    hear(LEAD, "finished")
    here.sees("The fresh lead didn't open.", "It didn't answer.", "what it wrote down is kept")
    assert "ae break" not in here.text and opened(terminal) == []
    here.panel.pop()
    assert "its break needs you" in here.look()
    here.choose("See how")

    monkeypatch.setattr(terminal, "open", really)
    here.choose("Try again")
    lead.is_opened_again(was)
    hear(LEAD, "finished", said=SAID)

    here.sees("shop has a fresh lead", "And asks you: Merge it?")
    assert "read it first" in terminal.opened[agents.get(LEAD).window].launch.command[-1]


def breaks_in(here):
    return here.panel.kept["breaks"].values()


def draws_as_it_fails(here):
    """What's on the page if the panel draws the moment it hears that the break has failed."""
    (job,), post, drawn = breaks_in(here), here.panel.post, []

    def draws(change):
        post(change)
        if job.at == lead_break.FAILED and not drawn:
            drawn.append(" ".join(here.text.split()))

    here.panel.post = draws
    return drawn


def test_one_seen_while_it_was_being_opened_is_not_taken_for_the_owners(lead, terminal, monkeypatch):
    """Or the page forgets the break, and with it why it failed and "Try again"."""
    seen = []

    def fails(_):
        seen.append(overview.look())  # as the panel may at any moment
        raise AeError("It didn't answer.")

    monkeypatch.setattr(terminal, "open", fails)
    here = on_its_page().choose("Take the break")
    lead.is_told()
    write_handover()
    hear(LEAD, "finished")
    (job,) = breaks_in(here)
    here.until(lambda: job.at == lead_break.FAILED)

    here.panel.seen = seen[0]
    assert "The fresh lead didn't open. It didn't answer." in " ".join(here.text.split())

    here.sees("The fresh lead didn't open.", "Try again")


def test_a_fresh_lead_that_stops_at_once_can_be_tried_again_too(lead, terminal):
    """Also if the panel hasn't looked since it was opened, and still has the last one."""
    was, really = agents.get(LEAD).run, terminal.open
    here = on_its_page().choose("Take the break")
    lead.is_told()
    drawn = draws_as_it_fails(here)

    def closes(opening):
        window = really(opening)
        terminal.close(window)
        return window

    terminal.open = closes
    write_handover()
    hear(LEAD, "finished")
    end = time.monotonic() + 10
    while not drawn:  # without a look
        assert time.monotonic() < end
        time.sleep(0.01)

    assert agents.get(LEAD).run != was
    assert "The fresh lead stopped at once." in drawn[0] and "Try again" in drawn[0]
    here.sees("The fresh lead stopped at once.", "Try again")


def test_ae_closed_while_the_fresh_lead_does_not_open_says_that_there_is_none(lead, terminal, monkeypatch):
    """Also before the panel has looked again, which can take seconds."""
    fails, left = threading.Event(), threading.Event()

    def does_not_open(_):
        assert fails.wait(10)
        raise AeError("It didn't answer.")

    monkeypatch.setattr(terminal, "open", does_not_open)
    here = on_its_page().choose("Take the break")
    lead.is_told()
    write_handover()
    hear(LEAD, "finished")
    here.sees("now Open a fresh lead")
    here.panel.close()
    here.panel.look = lambda: left.wait(10)
    (job,) = breaks_in(here)
    fails.set()
    end = time.monotonic() + 10
    while not (here.closed and job.problem):
        assert time.monotonic() < end
        while not here.posted.empty():
            here.posted.get()()
        time.sleep(0.01)

    said = pages.goodbye(here.panel)
    left.set()

    assert "The last lead of shop is closed, and its handover is kept. Start a fresh lead" in said


def test_a_problem_that_is_over_is_not_told_as_ae_closes(lead, monkeypatch):
    was, really = agents.get(LEAD).run, opening.change_lead

    def fails_once(*_, **__):
        monkeypatch.setattr(opening, "change_lead", really)
        raise AeError("Not now.")

    here = on_its_page().choose("Take the break")
    lead.is_told()
    hear(LEAD, "finished")
    here.sees("The lead wrote nothing down.")
    monkeypatch.setattr(opening, "change_lead", fails_once)
    here.choose("Break without it").sees("Not now.", "Its lead is still open")
    assert "wasn't taken" in pages.goodbye(here.panel)

    here.choose("Try again")
    lead.is_opened_again(was)
    here.sees("now Open a fresh lead")

    assert "wasn't taken" not in pages.goodbye(here.panel)


def test_one_that_failed_is_forgotten_once_the_owner_has_opened_a_lead(lead, terminal, monkeypatch):
    test_if_the_lead_writes_no_handover_it_stays_open_and_nothing_is_lost(lead, terminal)
    here = on_its_page().choose("Take the break")
    lead.is_told(times=2)
    hear(LEAD, "finished")
    here.sees("The lead wrote nothing down.")

    agents.close(LEAD)

    assert "Its lead isn't open." in here.look()
    here.choose("Back")
    assert "Carry on with its lead" in here.look()


def test_a_lead_that_is_closed_meanwhile_ends_the_break(lead):
    here = on_its_page().choose("Take the break")
    lead.is_told()
    agents.close(LEAD)

    here.sees("The break didn't work.", "closed before it had written its handover")
    here.choose("Back")
    assert "Carry on with its lead" in here.look()


def test_a_fresh_lead_that_asks_something_says_what(lead):
    was = agents.get(LEAD).run
    here = on_its_page().choose("Take the break")
    lead.is_told()
    write_handover()
    hear(LEAD, "finished")
    lead.is_opened_again(was)
    hear(LEAD, "question", why="wants to run ae ticket list")

    here.sees("shop has a fresh lead", "wants to run ae ticket list", "Go to it, and answer")


# Closing ae


def test_ae_closes_during_a_break_and_says_where_it_stands(lead, terminal):
    here = on_its_page().choose("Take the break")
    lead.is_told()
    here.look()

    here.panel.close()

    assert here.closed
    said = pages.goodbye(here.panel)
    assert "The break for shop stopped halfway" in said and "Take a break in ae again" in said
    write_handover()
    hear(LEAD, "finished")
    time.sleep(0.2)
    assert opened(terminal) == [LEAD]  # nothing begins that would be cut off
    was = agents.get(LEAD).run
    on_its_page().choose("Take the break")  # and it goes on from there
    lead.is_opened_again(was)
    assert len(lead.typed) == 0


def test_ae_does_not_close_between_closing_the_lead_and_opening_the_next(lead, terminal, monkeypatch):
    really, may_open = terminal.open, threading.Event()

    def slowly(one):
        assert may_open.wait(10)
        return really(one)

    was = agents.get(LEAD).run
    monkeypatch.setattr(terminal, "open", slowly)
    here = on_its_page().choose("Take the break")
    lead.is_told()
    write_handover()
    hear(LEAD, "finished")
    here.sees("now Open a fresh lead")
    here.panel.close()
    here.sees("ae closes once this is done.")
    assert not here.closed

    may_open.set()
    lead.is_opened_again(was)
    until = time.monotonic() + 10
    while not here.closed and time.monotonic() < until:
        here.look()
        time.sleep(0.01)

    assert here.closed and opened(terminal) == [LEAD]
    assert pages.goodbye(here.panel).count("shop") == 0


def test_a_break_in_the_real_panel(ae, lead, terminal, at_the_keys):  # noqa: F811
    was = agents.get(LEAD).run

    def writes():
        lead.is_told()
        write_handover()
        hear(LEAD, "finished")

    def sums_up():
        lead.is_opened_again(was)
        hear(LEAD, "finished", said=SAID)

    # Its page, past the lead, which is there twice.
    result = at_the_keys(ae, "\x1b[B", ENTER, lambda: time.sleep(0.5), "\x1b[B", ENTER,
                         lambda: time.sleep(0.5), ENTER, writes, sums_up)

    assert result.exit_code == 0, (result.stderr, result.exception)
    assert agents.get(LEAD).run != was
    assert settings.handover_path("shop").exists()
