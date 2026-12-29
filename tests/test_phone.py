"""The panel in a small window, as on a phone: a number for every choice, and nothing to type.

The examples are from the sign-off on ticket 104, and each test that is one of them starts with its
words. A break has a file of its own, `test_panel_break.py`.
"""

from dataclasses import replace
from pathlib import Path

import pytest
from test_panel import (  # noqa: F401
    BUSY,
    LONG,
    NAMES,
    REFUND,
    SHOP_LEAD,
    TIDE_LEAD,
    Owner,
    agent,
    hear,
    opened,
    quick_hands,
    seen,
    shop,
    stopped_clock,
    terminal,
)

from ae import agents, break_pages, lead_break, pages, panel, settings, tickets
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.overview import Overview
from ae.plain import width
from ae.settings import handover_path
from ae.status import DONE, NEEDS_YOU, STARTING, UNKNOWN
from ae.tickets import Draft

pytestmark = pytest.mark.old

SIZES = [(45, 20), (38, 20)]
SHOP = Path("/work/harbor-shop")


def numbers(here):
    """What each number in sight chooses, by the row's id."""
    return dict(here.panel.draw().numbers[1:])


def press(here, *keys):
    for key in keys:
        here.panel.press(str(key))
    return here


def number_of(here, words):
    """What to press for the choice with these words, as its owner reads it."""
    for line in here.lines():
        if words in line and line[3:4].isdigit():
            return line[3]
    raise AssertionError(f"There's no number for {words!r} in:\n{here.text}")


def choose(here, *path):
    for words in path:
        press(here, number_of(here, words))
    return here


def flat(here):
    """What it says, wherever its lines end."""
    return " ".join(here.text.split())


def fits(here):
    """The page is no larger than the window, and every choice on it has its number in sight."""
    columns, lines = here.panel.size
    shown = here.lines()
    typing = 1 if here.panel.draw().asks else 0
    assert len(shown) + typing <= lines, here.text
    assert max(map(width, shown)) <= columns - 1, here.text
    page = here.panel.page()
    if not page.ask:
        ids = [row.id for row in page.rows]
        assert len(ids) == len(set(ids))
        assert sorted(numbers(here).values()) == sorted(ids), here.text
        assert "(more" not in here.text
    return here


# Its pages, with made-up projects


MANY = [
    REFUND, SHOP_LEAD, TIDE_LEAD, *BUSY,
    *(agent(name, "lead", DONE, 40 + at, said="Both are ready. Shall I begin with the names, or "
            "with the map of the harbour, which is larger?") for at, name in enumerate(NAMES[3:])),
    *(agent("harbor-shop", f"{number}-a-rather-long-name-for-it", DONE, 70) for number in range(20, 29)),
]
FULL = [SHOP_LEAD, REFUND, agent("harbor-shop", "15-search", minutes=9),
        agent("harbor-shop", "20-emails", DONE, 15)]
TICKETS = [tickets.Ticket(title=f"Let people choose a day and a time for delivery {at}", id=str(20 + at),
                          status="ready") for at in range(14)]


def a_break(here, at, **more):
    lead = next(one for one in here.panel.seen.open if one.name == "harbor-shop-lead")
    job = lead_break.Break(here.panel, "harbor-shop", lead.run, lambda job: None)
    job.at = at
    for name, value in more.items():
        setattr(job, name, value)
    break_pages.of(here.panel)[SHOP] = job


SAYS = ("We were on gift cards. You lean to one fixed set of amounts, and ruled out letting people type "
        "their own. 15-search is nearly done, and the search fix waits for your yes. " * 3)
STATES = {
    "home": lambda here: None,
    "everyone waiting": lambda here: here.panel.push(pages.everyone_waiting(here.panel)),
    "all projects": lambda here: here.panel.push(pages.pick(here.panel, "All projects", print)),
    "something else": lambda here: here.panel.push(pages.something_else(here.panel)),
    "a project": lambda here: here.panel.push(pages.project_page(here.panel, SHOP)),
    "all its agents": lambda here: here.panel.push(pages.all_its_agents(here.panel, SHOP)),
    "close which": lambda here: here.panel.push(pages.close_one(here.panel, SHOP)),
    "close it": lambda here: here.panel.push(pages.close_it(here.panel, SHOP, REFUND)),
    "close the lead": lambda here: here.panel.push(pages.close_lead(here.panel, SHOP)),
    "which ticket": lambda here: here.panel.push(pages.which_ticket(here.panel, SHOP, TICKETS, 2)),
    "no ticket": lambda here: here.panel.push(pages.which_ticket(here.panel, SHOP, [], 1)),
    "start a ticket": lambda here: here.panel.push(pages.start_ticket(here.panel, SHOP, TICKETS[0])),
    "no room": lambda here: here.panel.push(pages.no_room(here.panel, SHOP)),
    "open its lead": lambda here: here.panel.push(
        pages.open_lead(here.panel, here.panel.seen.projects[0], pick_up=False)),
    "say what to start with": lambda here: here.panel.push(
        pages.open_lead(here.panel, here.panel.seen.projects[0], pick_up=False, types=True)),
    "a quick task": lambda here: here.panel.push(
        pages.quick_task(here.panel, here.panel.seen.projects[0])),
    "a break": lambda here: None,
    **{at: lambda here, at=at: a_break(here, at) for at in
       (lead_break.WAITING, lead_break.CLOSING, lead_break.OPENING, lead_break.NOTHING)},
    "adding what came in": lambda here: a_break(here, lead_break.WRITING, again=True, waited=True),
    "half typed": lambda here: a_break(here, lead_break.WAITING, waited=True,
                                       why_not="you have half-typed something there"),
    "failed": lambda here: a_break(here, lead_break.FAILED, closed=True, problem="cmux didn't answer."),
    "over": lambda here: a_break(here, lead_break.OVER, said=f"{SAYS} Merge the search fix?"),
}
OF_A_BREAK = [name for name in STATES if name == "a break" or list(STATES).index(name) > list(
    STATES).index("a break")]


@pytest.fixture
def showing(home):
    def run(state, size, there=MANY, names=NAMES):
        settings.save_settings(settings.Settings("standin", "standin"))
        here = Owner(seen(*there, names=names), size)
        STATES[state](here)
        if state in OF_A_BREAK:
            here.panel.push(break_pages.take_a_break(here.panel, SHOP, pages.go_to))
        return here

    return run


@pytest.mark.parametrize("size", SIZES, ids=str)
@pytest.mark.parametrize("state", STATES)
@pytest.mark.parametrize("there", [MANY, FULL], ids=["many", "three open"])
def test_each_of_these_pages_fits_and_every_choice_can_be_made_with_a_number(
    showing, state, size, there
):
    fits(showing(state, size, there))


@pytest.mark.parametrize("size", SIZES, ids=str)
@pytest.mark.parametrize("doing", [NEEDS_YOU, STARTING, UNKNOWN])
def test_a_break_fits_whatever_the_lead_is_doing(showing, size, doing):
    lead = replace(SHOP_LEAD, status=doing, why="wants to run a command that is quite long to read")
    fits(showing("a break", size, [lead, *BUSY]))
    if doing == NEEDS_YOU:  # with a question, rather than an error
        lead = replace(lead, status=DONE, threads={"": {"open": 5}})
        for state in ("a break", lead_break.WAITING):
            assert "asking you something" in fits(showing(state, size, [lead, *BUSY])).text


@pytest.mark.parametrize("size", SIZES, ids=str)
@pytest.mark.parametrize("words", [
    "The Mac shows harbor-shop-14-refund. On a phone, tap Workspaces, then that name.",
    "Something went wrong with quite a long explanation of what to do about it now. " * 5,
], ids=["where it is", "an error"])
def test_no_message_pushes_a_number_of_the_first_page_out_of_sight(showing, size, words):
    here = showing("home", size)
    here.panel.message = words

    fits(here)

    assert len(numbers(here)) == 9
    assert words[:20] in flat(here)


def test_the_first_page_on_a_phone(showing, stopped_clock):
    here = showing("home", (45, 20), [REFUND, SHOP_LEAD, TIDE_LEAD, *BUSY], NAMES[:3])

    assert here.text == """\
 ae                   3 need you, 3 working

 Needs you
 » 1 ! harbor-shop 14-refund           4 min
       wants to run npm test
   2   tide-tables lead               26 min
       "Which harbour should open first?"
   3   harbor-shop lead               12 min
       "Merge it?"

 Projects
   4 harbor-shop    2 need you, 1 working
   5 tide-tables    1 needs you, 1 working
   6 recipe-box     1 working

   7 Start something new
   8 Start on a repo I already have
   9 Something else

 1-9 choose   ↑↓ and enter work too"""


def test_more_than_fit_are_reached_with_numbers_too(showing):
    here = choose(showing("home", (38, 20)), "and 8 more")
    seen_names = set()
    for _ in range(4):
        fits(here)
        seen_names |= {name for name in numbers(here).values() if name.endswith("-lead")}
        if "The first ones again" in here.text:
            break
        press(here, len(numbers(here)) - 1)

    assert "The first ones again" in here.text
    assert len(seen_names) == 9 and "harbor-shop-lead" in seen_names


def test_what_the_fresh_lead_says_has_more_room_than_what_it_is_called(showing):
    assert "as before" in flat(showing("over", (80, 24), FULL))
    here = fits(showing("over", (38, 20), FULL))

    lines = here.lines()
    assert lines.index(" And asks you:") - lines.index(" It says:") > 7 and "as before" not in here.text


# What a number does


def test_a_number_chooses_and_0_goes_back(showing):
    here = press(showing("home", (38, 20)), 6)
    assert "All projects" in here.text

    choose(here, "harbor-shop")
    assert "Take a break" in here.text
    press(here, 0)
    assert "All projects" in here.text
    press(here, 0, 0)
    assert "Needs you" in here.text


def test_arrows_enter_and_esc_work_there_too(showing):
    here = showing("home", (38, 20))
    here.to("Something else").panel.enter()
    assert "Tidy up" in here.text
    here.panel.escape()
    assert "Needs you" in here.text


def test_a_number_that_means_something_else_now_does_nothing_for_a_moment(showing, monkeypatch):
    went, now = [], [100.0]
    monkeypatch.setattr(panel, "STEADY", 0.4)
    monkeypatch.setattr(panel.time, "monotonic", lambda: now[0])
    monkeypatch.setattr(agents, "focus", went.append)
    here = showing("home", (45, 20), [TIDE_LEAD, *BUSY])
    here.text
    now[0] += 1
    # It comes in first on the list, and the owner presses 1 before that has been drawn.
    here.panel.seen = seen(REFUND, TIDE_LEAD, *BUSY)
    press(here, 1)
    assert went == []
    now[0] += 0.3
    press(here, 1)
    assert went == []

    now[0] += 0.5
    press(here, 1)
    assert went == ["harbor-shop-14-refund"]


def test_a_number_held_down_does_not_go_on_to_the_next_page(showing, monkeypatch):
    now = [100.0]
    monkeypatch.setattr(panel, "STEADY", 0.4)
    monkeypatch.setattr(panel.time, "monotonic", lambda: now[0])
    here = showing("a project", (45, 20), FULL)
    here.text
    now[0] += 1
    key = number_of(here, "Close its lead")
    for _ in range(50):
        press(here, key)
        here.text
        now[0] += 0.05

    assert "Close harbor-shop's lead?" in here.text and not here.panel.busy


def test_a_window_with_fewer_lines_or_columns_than_it_can_do_with_says_so(showing):
    here = showing("home", (35, 20), [REFUND, *BUSY])
    assert "This window is 35 by 20. Make it" in here.text and "at least 36 by 14." in here.text
    assert "14-refund, harbor-shop" in here.text


@pytest.mark.parametrize("words", ["Start something new", "Start on a repo I already have"])
def test_a_page_that_needs_more_room_says_so_and_0_goes_back(shop, terminal, words):
    here = choose(Owner(size=(38, 20)), words)
    assert "needs a window of 80 by 20. This one is 38 by 20." in flat(here)
    here.panel.size = (80, 24)
    assert "What do you want to call it?" in here.text or "Which one?" in here.text
    here.panel.size = (38, 20)

    press(here, 0)

    assert "Projects" in here.text


def test_where_there_is_something_to_type_0_and_enter_go_back(shop, terminal):
    here = choose(Owner(size=(38, 20)), "shop", "Quick task")
    assert "0 and enter: back" in here.text

    here.write("0")

    assert "Quick task" in here.text and opened(terminal) == []


def test_a_lead_is_opened_without_typing(shop, terminal):
    here = choose(Owner(size=(38, 20)), "shop", "Open its lead", "Open it")

    assert opened(terminal) == ["shop-lead"]
    assert "Opened shop-lead" in here.text and "Projects" in here.text


def test_what_was_typed_before_the_window_got_smaller_is_kept(shop, terminal):
    here = Owner().choose("shop", "Open its lead")
    here.panel.frame.typed = "Mend the door"
    here.panel.size = (38, 20)
    assert here.panel.draw().asks
    here.panel.enter()

    assert opened(terminal) == ["shop-lead"]


# Closing asks first


@pytest.mark.parametrize("size", [(38, 20), (80, 24)], ids=str)
def test_closing_asks_first(shop, terminal, size):
    opening.open_lead("shop", print)
    opening.quick_task("shop", "Fix login", print)
    here = Owner(size=size)
    here.choose("shop  ", "Close its lead")
    assert opened(terminal) == ["shop-lead", "shop-fix-login"]
    assert "Close shop's lead?" in here.text and "Its other agent keeps working" in here.text

    here.choose("Keep it open")
    assert opened(terminal) == ["shop-lead", "shop-fix-login"] and "Close its lead" in here.text

    here.choose("Close its lead", "Close it")
    assert opened(terminal) == ["shop-fix-login"]
    assert "Closed shop lead." in here.text and "Start with a fresh lead" in here.text.replace(
        "Open its lead", "Start with a fresh lead")

    here.choose("Close one of its other agents", "fix-login")
    assert opened(terminal) == ["shop-fix-login"] and "Close fix-login?" in here.text
    here.choose("Close it")
    assert opened(terminal) == [] and "Closed shop fix-login." in here.text


def test_closing_the_lead_can_become_a_break(showing):
    here = choose(showing("close the lead", (38, 20), FULL), "Take a break instead")

    assert "A break for harbor-shop" in here.text


def test_one_that_is_busy_says_so_before_it_is_closed(showing, stopped_clock):
    lead = agent("harbor-shop", "lead", minutes=6)
    here = showing("close the lead", (80, 24), [lead])

    assert "It's in the middle of something, for 6 min now." in here.text


# Starting an agent on a ticket


@pytest.fixture
def store(shop):
    return tickets.open_store("shop", settings.load_project("shop"))


@pytest.fixture
def ready(store):
    def run(title, **more):
        return store.new(Draft(title, **{"status": "ready", **more})).id

    return run


@pytest.mark.parametrize("size", [(38, 20), (80, 24)], ids=str)
@pytest.mark.parametrize("role", ["developer", "designer"])
def test_an_agent_starts_on_a_ticket_and_the_lead_is_told(shop, terminal, ready, size, role):
    opening.open_lead("shop", print)
    hear("shop-lead", "started", session="talk-1")
    hear("shop-lead", "asked")
    hear("shop-lead", "finished")
    before = terminal.focused
    ticket = ready("Choose a delivery day")
    here = Owner(size=size).choose("shop  ", "Start an agent on a ticket", "Choose a delivery day")
    assert "Start ticket 1?" in here.text and "ae tells the lead" in flat(here)
    assert opened(terminal) == ["shop-lead"]

    here.choose(f"Start a {role}")

    assert opened(terminal) == ["shop-lead", "shop-1-choose-delivery"]
    now = agents.get("shop-1-choose-delivery")
    assert (now.role, now.ticket) == (role, ticket)
    assert now.level == "everyday"  # as the ticket says, designers too
    assert "Started 1-choose-delivery. It's at work." in flat(here)
    assert "Start an agent on a ticket" in here.text  # still there, to start the next
    assert terminal.focused == before
    (told,) = terminal.typed[agents.get("shop-lead").window]
    assert told.startswith("[message from ae] The owner started shop-1-choose-delivery")


def test_only_tickets_that_can_start_are_offered(shop, terminal, ready):
    first = ready("Low", priority="low")
    ready("High", priority="high")
    ready("Waits", blocked_by=(first,))
    ready("Whole epic", type="epic")
    ready("Only an idea", status="idea")
    here = Owner().choose("shop", "Start an agent on a ticket")
    assert here.rows() == ["2 High", "1 Low", "Back"]
    assert "1 more waits for other tickets." in here.text

    here.choose("1 Low", "Start a developer")
    here.choose("Start an agent on a ticket")

    assert here.rows() == ["2 High", "Back"]
    assert "No lead is open" in flat(here.choose("2 High"))


def test_a_ticket_that_has_started_meanwhile_is_not_started_again(shop, terminal, ready, store):
    ticket = ready("Low")
    here = Owner().choose("shop", "Start an agent on a ticket", "Low")
    store.set_status(ticket, "in progress")

    here.choose("Start a developer")

    assert opened(terminal) == [] and "Ticket 1 is in progress now." in here.text


@pytest.mark.parametrize("size", [(38, 20), (80, 24)], ids=str)
def test_starting_an_agent_when_three_are_open_is_refused_with_who_is_open(
    shop, terminal, ready, size
):
    for title in ("One", "Two", "Three", "Four"):
        ready(title)
    here = Owner(size=size).choose("shop")
    for title in ("One", "Two", "Three"):
        here.choose("Start an agent on a ticket", title, "Start a developer")

    here.choose("Start an agent on a ticket")

    assert "3 agents are open there" in here.text
    assert all(name in here.text for name in ("1-one", "2-two", "3-three"))
    assert len(opened(terminal)) == 3
    here.choose("Close one first")
    assert "Close which one?" in here.text


@pytest.mark.parametrize("size", [(38, 20), (80, 24)], ids=str)
def test_a_start_that_fails_leaves_nothing_behind(shop, terminal, ready, monkeypatch, size):
    ready("Choose a delivery day")
    really, tree = terminal.open, shop.with_name("shop-1-choose-delivery")

    def fail(_):
        assert tree.exists()
        raise AeError("cmux didn't answer.", "Is it open?")

    monkeypatch.setattr(terminal, "open", fail)
    here = Owner(size=size).choose("shop", "Start an agent on a ticket", "Choose a delivery day")
    here.choose("Start a developer")
    assert "cmux didn't answer. Is it open? Nothing was made. Try again." in flat(here)
    assert not tree.exists() and agents.everyone() == []

    monkeypatch.setattr(terminal, "open", really)
    here.choose("Start a developer")
    assert opened(terminal) == ["shop-1-choose-delivery"]


def test_a_start_that_fails_never_takes_work_with_it(shop, terminal, ready, monkeypatch):
    ready("Choose a delivery day")
    tree = shop.with_name("shop-1-choose-delivery")

    def fail(_):
        (tree / "work.txt").write_text("x", encoding="utf-8")
        raise AeError("cmux didn't answer.")

    monkeypatch.setattr(terminal, "open", fail)
    here = Owner().choose("shop", "Start an agent on a ticket", "Choose a delivery day")
    here.choose("Start a developer")

    assert (tree / "work.txt").exists()
    assert "Its new worktree shop-1-choose-delivery is still there: Tidy up" in flat(here)


def test_the_last_place_can_be_taken_while_the_owner_chooses(shop, terminal, ready):
    settings.save_settings(replace(settings.load_settings(), agents_at_once=1))
    ready("One"), ready("Two")
    here = Owner().choose("shop", "Start an agent on a ticket", "One")
    opening.start_on_ticket("shop", "2", "developer", print)

    here.choose("Start a developer")

    assert opened(terminal) == ["shop-2-two"]
    assert "1 agent is open there" in here.text and "2-two" in here.text


def test_tickets_that_cannot_be_read_leave_the_page_as_it_is(shop, terminal, monkeypatch):
    def fail(*_):
        raise AeError("GitHub can't be reached.", "Try again in a moment.")

    monkeypatch.setattr(tickets, "open_store", fail)
    here = Owner(size=(38, 20)).choose("shop", "Start an agent on a ticket")

    assert "Its tickets can't be read just now." in here.text and "Quick task" in here.text


# As on the Mac today


def test_a_project_at_80_by_24_is_as_it_was_with_three_choices_added(showing, stopped_clock):
    here = showing("a project", (80, 24), FULL)

    assert here.text == """\
 harbor-shop                                             2 need you, 1 working

 Agents
 » ! 14-refund               wants to run npm test
     lead                    "The search fix is reviewed. Merge it?"
     15-search               working, 9 min
     20-emails               finished, for its lead

   Take a break
   Close its lead
   Start an agent on a ticket
   Quick task
   Close one of its other agents
   Back

 Go to harbor-shop 14-refund
 ↑↓ move   enter choose   esc back"""


def test_a_digit_is_not_a_choice_at_80_by_24(showing):
    here = showing("a project", (80, 24), FULL)
    before = here.text

    assert press(here, 5, 0).text == before and numbers(here) == {}


def test_going_to_one_says_where_to_look_on_a_phone(shop, terminal, monkeypatch):
    opening.quick_task("shop", "Fix login", print)
    monkeypatch.setattr(type(terminal), "on_a_phone", lambda self, name: f"Look for {name}.")
    here = Owner(size=(38, 20)).choose("shop", "fix-login")

    assert "Look for shop-fix-login." in here.text and "Quick task" in here.text
    here.panel.size = (80, 24)
    here.choose("fix-login")
    assert "Look for" not in here.text and "Projects" in here.text


def test_nothing_there_yet_fits_too():
    fits(Owner(Overview(), (38, 20)))


def test_a_handover_is_mentioned_before_a_fresh_lead_starts(shop, terminal):
    opening.open_lead("shop", print)
    hear("shop-lead", "started", session="talk-1")
    agents.close("shop-lead")
    handover_path("shop").parent.mkdir(parents=True, exist_ok=True)
    handover_path("shop").write_text("We were on refunds.", encoding="utf-8")
    here = choose(Owner(size=(38, 20)), "shop")
    assert "With a handover from today" in fits(here).text

    fits(choose(here, "Start with a fresh lead"))

    assert "and the handover from" in flat(here)

