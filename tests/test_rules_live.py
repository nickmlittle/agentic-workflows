"""The live plan: one list of a project's tickets, most wanted first, with builds cut from the top."""

import pytest

from ae.errors import AeError
from ae.rules import live


def ticket(id, title=None, priority="medium"):
    return {"id": str(id), "title": title or f"Ticket {id}", "priority": priority}


TICKETS = [ticket(1), ticket(2, priority="high"), ticket(3), ticket(4)]


def made(*ids, **more):
    return live.seen({**live.NEW, "backlog": [str(one) for one in ids], **more}, TICKETS)


def lists(plan):
    return [one["tickets"] for one in plan["builds"]], plan["backlog"]


def test_tickets_nobody_placed_join_the_end_of_the_backlog_by_priority_then_number():
    assert lists(live.seen(live.NEW, TICKETS)) == ([], ["2", "1", "3", "4"])
    assert lists(made(4, 3))[1] == ["4", "3", "2", "1"]


def test_what_isnt_open_any_more_is_left_out_and_so_is_a_build_with_nothing_in_it():
    plan = made(1, 2, 3, 4, builds=[{"id": "b1", "name": "Gone", "outcome": "", "from": "", "tickets": ["9"]}])
    assert plan["builds"] == [] and "9" not in plan["backlog"]


def test_a_build_is_cut_from_the_top_and_takes_the_name_of_its_first_ticket():
    plan, said = live.move(made(1, 2, 3, 4), ["1"], live.A_NEW_BUILD)
    assert lists(plan) == ([["1"]], ["2", "3", "4"]) and plan["builds"][0]["name"] == "Ticket 1"
    assert said == "Put “Ticket 1” in a new build."
    plan, _ = live.move(made(1, 2, 3, 4), ["1", "2"], live.A_NEW_BUILD)
    assert plan["builds"][0]["name"] == "New build"


def test_several_are_added_to_a_build_in_one_go():
    plan, _ = live.move(made(1, 2, 3, 4), ["1"], live.A_NEW_BUILD)
    plan, said = live.move(plan, ["2", "3"], plan["builds"][0]["id"])
    assert lists(plan) == ([["1", "2", "3"]], ["4"]) and said == "Moved 2 tickets to Ticket 1."


def test_a_build_is_split_into_this_now_and_a_follow_up_right_after_it():
    plan, _ = live.move(made(1, 2, 3, 4), ["1", "2", "3"], live.A_NEW_BUILD)
    first = plan["builds"][0]["id"]
    plan, _ = live.move(plan, ["4"], live.A_NEW_BUILD)
    plan, said = live.move(plan, ["2", "3"], live.A_NEW_BUILD, after=first)
    assert lists(plan)[0] == [["1"], ["2", "3"], ["4"]]
    assert plan["builds"][1]["name"] == "New build: follow-up" and plan["builds"][1]["from"] == first
    assert said == "Moved 2 tickets to a follow-up."


def test_back_to_the_backlog_goes_to_its_top_and_an_emptied_build_goes():
    plan, _ = live.move(made(1, 2, 3, 4), ["3"], live.A_NEW_BUILD)
    plan, said = live.move(plan, ["3"], live.BACKLOG, top=True)
    assert lists(plan) == ([], ["3", "1", "2", "4"]) and said == "Moved “Ticket 3” to the backlog."


def test_move_to_top_and_up_and_down_are_moves_within_a_list():
    plan, said = live.move(made(1, 2, 3, 4), ["3"], live.BACKLOG, top=True)
    assert plan["backlog"] == ["3", "1", "2", "4"] and said == "Moved “Ticket 3” to the top."
    plan, said = live.move(plan, ["2"], live.BACKLOG, before="1")
    assert plan["backlog"] == ["3", "2", "1", "4"] and said == "Moved “Ticket 2” up."
    plan, said = live.move(plan, ["3"], live.BACKLOG, before="1")
    assert plan["backlog"] == ["2", "3", "1", "4"] and said == "Moved “Ticket 3” down."


def test_what_isnt_on_the_list_or_a_build_that_is_gone_is_refused():
    for tickets, to in (["9"], live.BACKLOG), (["1"], "b7"), ([], live.BACKLOG):
        with pytest.raises(AeError):
            live.move(made(1), tickets, to)


def test_a_cancelled_builds_tickets_go_to_the_top_of_the_backlog_or_into_a_follow_up():
    plan, _ = live.move(made(1, 2, 3, 4), ["2", "3"], live.A_NEW_BUILD)
    build = plan["builds"][0]["id"]
    back, said = live.cancel(plan, build, live.BACKLOG)
    assert lists(back) == ([], ["2", "3", "1", "4"])
    assert said == "Cancelled New build. 2 tickets went to the top of the backlog."
    plan, _ = live.rename(plan, build, "New build", "It ships.")
    follow, said = live.cancel(plan, build, live.FOLLOW_UP)
    assert follow["builds"][0]["outcome"] == "It ships."
    assert lists(follow) == ([["2", "3"]], ["1", "4"]) and follow["builds"][0]["id"] != build
    assert follow["builds"][0]["name"] == "New build: follow-up"


def test_a_build_is_renamed_with_what_it_delivers():
    plan, _ = live.move(made(1), ["1"], live.A_NEW_BUILD)
    plan, said = live.rename(plan, plan["builds"][0]["id"], "  New look ", "Every page has it.")
    assert (plan["builds"][0]["name"], plan["builds"][0]["outcome"], said) == \
        ("New look", "Every page has it.", "Renamed to New look.")
    with pytest.raises(AeError):
        live.rename(plan, plan["builds"][0]["id"], " ", "")
