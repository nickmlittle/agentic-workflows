"""Fixes started from one line: ae holds them for ten seconds, and starts them unless they're stopped."""

import pytest
from outside import commit, github, programs, ran  # noqa: F401
from simulated_work import a_moment_later
from team_tools import chat, office, on  # noqa: F401

from ae.errors import AeError
from ae.rules import workflow
from ae.service.desk import Desk
from ae.service.desk import tickets_of

pytestmark = pytest.mark.git

FIXES = {"line": "Starting two fixes: the double email and the button spelling.", "parts": [
    {"title": "One email, not two", "what": "An order sends one email.", "right": ["Order once, get one email."]},
    {"title": "Spell the button right", "what": "The button says Pay.", "right": ["It reads Pay."]},
]}
SCREEN = {"title": "Totals on the order list", "what": "The order list shows the day's totals.", "screen": True}


@pytest.fixture
def lead(office, chat, on, ran):  # noqa: F811
    lead = office.lead(chat)
    lead.says("Hello.")
    return lead


def says(office, chat, lead, text):
    """The owner writes it, and the lead has it."""
    a_moment_later()
    before = len(lead.got)
    office.say(chat, text)
    office.until(lambda: lead.got[before:], "it at the lead")
    lead.hears()
    office.until(lambda: not office.store.waiting(chat), "the mark that it has it")
    a_moment_later()


def starts(office, chat, lead, given=FIXES, words="Fix the double email and the button spelling."):
    says(office, chat, lead, words)
    worked, told = lead.uses("start_fixes", **given)
    assert worked, told
    (held,) = [one for one in office.store.held_starts() if one["state"] == "held"]
    return held


def passes(office, seconds):
    office.now += seconds
    office.team.works.wake()


def work(office):
    return [one for one in office.store.tasks() if not workflow.is_design(one)]


def going(office, many):
    return office.until(lambda: len([one for one in work(office) if one["state"] == "going"]) == many, f"{many} at work")


def the(office, held):
    return office.store.held_start(held["id"])


def test_1_two_fixes_and_nothing_done_both_start_after_10_seconds_with_no_button_pressed(office, chat, lead):
    held = starts(office, chat, lead)
    passes(office, 8)
    office.team.works.wake()
    assert not work(office) and the(office, held)["state"] == "held"
    passes(office, 3)
    going(office, 2)
    assert [tickets_of(office.store.state()["projects"][0]).show(one["ticket"]).title for one in work(office)] == [
        "One email, not two", "Spell the button right"]
    assert not [one for one in office.store.state()["decisions"] if one["state"] == "open"]
    assert the(office, held)["state"] == "started"
    assert [part["task"] for part in the(office, held)["parts"]] == [one["id"] for one in work(office)]


def test_2_dont_start_pressed_in_time_and_nothing_starts(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.dont_start(held["id"])
    passes(office, 60)
    office.team.works.go_on()
    assert not work(office) and the(office, held)["state"] == "dropped"
    assert len(tickets_of(office.store.state()["projects"][0]).open_tickets()) == 1  # only the one there was


def test_start_it_after_all(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.dont_start(held["id"])
    office.team.start_now(held["id"])
    going(office, 2)


def test_start_now_waits_for_nothing(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.start_now(held["id"])
    going(office, 2)


def test_one_that_is_left_out_is_not_started(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.leave_out(held["id"], 0, True)
    passes(office, 11)
    going(office, 1)
    assert work(office)[0]["title"] == "Spell the button right"
    assert the(office, held)["parts"][0]["out"]


def test_leaving_out_all_of_them_starts_nothing(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.leave_out(held["id"], 0, True)
    office.team.leave_out(held["id"], 1, True)
    assert the(office, held)["state"] == "dropped"


def test_3_the_fix_starts_and_the_screen_part_goes_to_a_designer_first(office, chat, lead):
    given = {"line": "Starting the fix. The totals get drawn first.", "parts": [FIXES["parts"][0], SCREEN]}
    starts(office, chat, lead, given, "Fix the double email and show totals on the order list.")
    passes(office, 11)
    going(office, 1)
    designs = office.until(lambda: [one for one in office.store.tasks() if workflow.is_design(one)], "the designer")
    assert [one["title"] for one in designs] == ["Totals on the order list"]
    assert tickets_of(office.store.state()["projects"][0]).show(designs[0]["ticket"]).title == SCREEN["title"]
    assert [one["title"] for one in work(office)] == ["One email, not two"]


def test_work_started_this_way_asks_before_it_merges(office, chat, lead):
    starts(office, chat, lead)
    passes(office, 11)
    going(office, 2)
    for one in work(office):
        assert "one line" in workflow.why_not_by_itself(office.store.work(one["id"]))
        assert not workflow.will_merge_by_itself(office.store.work(one["id"]))


def test_typing_holds_the_countdown(office, chat, lead):
    held = starts(office, chat, lead)
    passes(office, 8)
    office.team.typing(held["id"])
    passes(office, 8)
    office.team.works.go_on()
    assert the(office, held)["state"] == "held" and not work(office)
    passes(office, 3)
    going(office, 2)


def test_a_new_message_of_theirs_calls_it_off(office, chat, lead):
    held = starts(office, chat, lead)
    office.say(chat, "no, wait")
    assert the(office, held)["state"] == "dropped"
    passes(office, 60)
    office.team.works.go_on()
    assert not work(office)


def test_stop_all_calls_it_off(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.pause()
    assert the(office, held)["state"] == "dropped"


def test_it_does_not_start_by_surprise_after_ae_was_off(office, chat, lead):
    held = starts(office, chat, lead)
    office.close()
    office.now += 3600
    office.open()
    assert the(office, held)["state"] == "dropped" and the(office, held)["why"] == "late"
    assert not work(office)


def test_after_dont_start_the_same_message_starts_nothing(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.dont_start(held["id"])
    worked, told = lead.uses("start_fixes", **FIXES)
    assert not worked and "already" in told


def test_a_second_go_on_one_message_takes_the_place_of_the_first(office, chat, lead):
    first = starts(office, chat, lead)
    worked, told = lead.uses("start_fixes", line="Only the email.", parts=[FIXES["parts"][0]])
    assert worked, told
    assert the(office, first)["state"] == "dropped"
    passes(office, 11)
    going(office, 1)


def test_the_card_is_in_the_talk(office, chat, lead):
    held = starts(office, chat, lead)
    (entry,) = [one for one in office.store.conversation(chat)["entries"] if one["data"].get("how") == "one line"]
    assert (entry["text"], entry["data"]["held"]) == (FIXES["line"], held["id"])
    assert office.store.state()["held_starts"][0]["id"] == held["id"]


def test_with_work_off_nothing_is_held(office, chat, ran):  # noqa: F811
    lead = office.lead(chat)
    says(office, chat, lead, "Fix the double email.")
    worked, told = lead.uses("start_fixes", **FIXES)
    assert not worked and "offer_work" in told
    assert not office.store.held_starts()


def test_a_press_on_one_that_is_over_is_refused(office, chat, lead):
    held = starts(office, chat, lead)
    passes(office, 11)
    going(office, 2)
    with pytest.raises(AeError):
        office.team.dont_start(held["id"])


def test_the_owners_stop_to_the_lead_holds_the_work(office, chat, lead):
    starts(office, chat, lead)
    passes(office, 11)
    going(office, 2)
    says(office, chat, lead, "stop the email one")
    first = work(office)[0]
    worked, told = lead.uses("stop_work", work=[first["id"][:8]])
    assert worked, told
    assert office.store.work(first["id"]).task["held"]


def test_the_screen_part_asks_before_it_merges_once_its_built_too(office, chat, lead):
    given = {"line": "Starting the fix. The totals get drawn first.", "parts": [FIXES["parts"][0], SCREEN]}
    held = starts(office, chat, lead, given, "Fix the double email and show totals on the order list.")
    passes(office, 11)
    office.until(lambda: the(office, held)["state"] == "started", "started")
    ticket = the(office, held)["parts"][1]["ticket"]
    says(office, chat, lead, "Build the totals.")
    worked, told = lead.uses("propose_work", ticket=ticket, what="Totals on top.", right=["Each day has its total."], designs="none")
    assert worked, told
    (built,) = [one for one in work(office) if one["ticket"] == ticket]
    assert built["agreed"][workflow.ASKS_MERGE]


def test_one_that_breaks_while_its_made_says_so_and_the_rest_start(office, chat, lead, monkeypatch):
    held = starts(office, chat, lead)
    real = Desk.start_fix

    def breaks(desk, ticket, part, *rest, **more):
        if part["title"] == FIXES["parts"][0]["title"]:
            raise OSError("The disk is full.")
        return real(desk, ticket, part, *rest, **more)

    monkeypatch.setattr(Desk, "start_fix", breaks)
    passes(office, 11)
    going(office, 1)
    assert the(office, held)["state"] == "started" and "disk is full" in the(office, held)["parts"][0]["problem"]


def test_after_stop_all_it_can_be_started_after_all(office, chat, lead):
    held = starts(office, chat, lead)
    office.team.pause()
    office.team.resume()
    office.team.start_now(held["id"])
    going(office, 2)


def test_a_message_that_says_no_reads_as_dont_start(office, chat, lead):
    held = starts(office, chat, lead)
    office.say(chat, "no, wait")
    assert (the(office, held)["state"], the(office, held)["why"]) == ("dropped", "you")
