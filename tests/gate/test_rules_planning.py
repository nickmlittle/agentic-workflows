"""A stream's plan: what goes in it, when the owner is asked, and what their yes covers."""

import pytest

from ae.errors import AeError
from ae.rules import decisions, fixing, planning


def plan(**given):
    content, against = planning.change(planning.new(), given, "chat-1", "2030-01-01T10:00:00Z")
    assert against == []
    return content


def changed(content, chat="chat-1", **given):
    return planning.change(content, given, chat, "2030-01-02T10:00:00Z")


WINTER = {
    "outcome": "Winter sale prices show in the shop.", "hours": 4,
    "agreed": [{"what": "The sale ends by itself", "quote": "end it by itself"}],
    "open": ["Does the basket show it too?"],
    "tickets": [{"title": "Start and end by date", "text": "With two dates.", "type": "feature"},
                {"ticket": "7", "title": "Old price crossed out", "waits": ["Does the basket show it too?"]}],
}


def test_each_thing_has_an_id_and_says_from_which_chat_and_when():
    content = plan(**WINTER)
    assert [(one["id"], one["chat"], one["added"]) for one in content["agreed"]] == [("a1", "chat-1", "2030-01-01T10:00:00Z")]
    assert [(one["id"], one.get("ticket", ""), one["waits"]) for one in content["tickets"]] == [("t1", "", []), ("t2", "7", ["o1"])]
    content, _ = changed(content, "chat-2", tickets=[{"title": "In the newsletter", "text": "The same prices."}])
    assert [(one["id"], one["chat"]) for one in content["tickets"]][-1] == ("t3", "chat-2")


def test_what_is_there_already_is_not_there_twice():
    content = plan(**WINTER)
    again, _ = changed(content, agreed=WINTER["agreed"], open=WINTER["open"], tickets=WINTER["tickets"])
    assert again == content


def test_an_open_point_that_a_ticket_waits_for_only_goes_by_the_owners_decision():
    content = plan(**WINTER)
    with pytest.raises(AeError, match="waits for it"):
        changed(content, drop=["o1"])
    after, _ = changed(content, settled=[{"open": "o1", "what": "The basket shows it too", "quote": "basket too"}])
    assert (after["open"], after["settled"]) == ([], ["o1"])
    assert after["agreed"][-1]["what"] == "The basket shows it too"
    assert planning.waiting(after, after["tickets"][1]) == []
    # One that nothing waits for can just go.
    lone = plan(outcome="X.", open=["Which colour?"])
    assert changed(lone, drop=["o1"])[0]["open"] == []


def test_what_is_agreed_is_not_changed_or_taken_out_without_asking():
    content = plan(**WINTER)
    after, against = changed(content, change=[{"agreed": "a1", "to": "Somebody ends it", "why": "You said so just now."}])
    assert after["agreed"] == content["agreed"]
    assert against == [{"agreed": "a1", "was": "The sale ends by itself", "to": "Somebody ends it", "why": "You said so just now."}]
    with pytest.raises(AeError):
        changed(content, drop=["a1"])
    assert planning.apply(content, against, "chat-1", "2030-01-03T10:00:00Z")["agreed"][0]["what"] == "Somebody ends it"
    gone = [{**against[0], "to": ""}]
    assert planning.apply(content, gone, "chat-1", "2030-01-03T10:00:00Z")["agreed"] == []


def test_the_owner_is_asked_once_there_is_an_outcome_a_size_and_a_ticket():
    assert planning.why_not_ask(plan(outcome="X."))
    assert planning.why_not_ask(plan(outcome="X.", hours=2))
    assert not planning.why_not_ask(plan(**WINTER))


def test_a_question_says_what_is_new_since_the_last_one():
    content = plan(**WINTER)
    first = planning.asked_about(content, None)
    assert first["new"] == ["a1", "t1", "t2", "o1"]
    after, _ = changed(content, tickets=[{"title": "In the newsletter", "text": "The same."}])
    assert planning.asked_about(after, first)["new"] == ["t3"]


def test_after_a_yes_only_another_outcome_much_more_time_or_what_costs_or_stays_is_asked_again():
    content = plan(**WINTER)
    yes = planning.asked_about(content, None)
    assert not planning.needs_yes(content, yes, None)
    banner = {"title": "A banner", "text": "On top."}
    fine = {"agreed": [{"what": "Also on phones", "quote": "phones too"}], "hours": 5, "open": ["Which font?"], "tickets": [banner]}
    assert not planning.needs_yes(changed(content, **fine)[0], yes, None)
    for much in ({"outcome": "Another one."}, {"hours": 5.5}, {"tickets": [{**banner, "costs_money": True}]},
                 {"tickets": [{**banner, "cant_be_undone": True}]}, {"tickets": [{"title": "Start and end by date", "costs_money": True}]}):
        assert planning.needs_yes(changed(content, **much)[0], yes, None), much
    paid, _ = changed(content, tickets=[{**banner, "costs_money": True}])
    assert not planning.needs_yes(paid, planning.asked_about(paid, None), None)  # they agreed to that already


def test_ae_adds_what_is_new_since_their_yes_but_nothing_that_they_said_not_now_to():
    content = plan(**WINTER)
    yes = planning.asked_about(content, None)
    later, _ = changed(content, tickets=[{"title": "A banner", "text": "On top."}])
    assert [one["title"] for one in planning.adds(later, yes, None)] == ["A banner"]
    assert planning.adds(content, yes, None) == [] == planning.adds(later, None, None)
    much, _ = changed(later, hours=9)
    no = planning.asked_about(much, None)
    assert planning.adds(much, yes, None) == [] == planning.adds(much, yes, no)
    less, _ = changed(much, hours=4, tickets=[{"title": "A footer", "text": "Below."}])
    assert [one["title"] for one in planning.adds(less, yes, no)] == ["A footer"]


def test_what_they_said_not_now_to_is_neither_added_nor_asked_about_again():
    content = plan(**WINTER)
    yes = planning.asked_about(content, None)
    paid, _ = changed(content, tickets=[{"title": "Paid maps", "text": "On the page.", "costs_money": True}])
    no = planning.asked_about(paid, None)
    more, _ = changed(paid, tickets=[{"title": "A footer", "text": "Below."}])
    assert not planning.needs_yes(more, yes, no)
    assert [one["title"] for one in planning.adds(more, yes, no)] == ["A footer"]
    assert [one["title"] for one in planning.declined(more, yes, no)] == ["Paid maps"]
    # Also one that's taken out and put in again, under a new id.
    much, _ = changed(content, hours=9, tickets=[{"title": "A banner", "text": "On top."}])
    no = planning.asked_about(much, None)
    without, _ = changed(much, drop=["t3"], hours=4)
    again, _ = changed(without, tickets=[{"title": "A Banner", "text": "On top."}])
    assert planning.adds(again, yes, no) == [] and [one["id"] for one in planning.declined(again, yes, no)] == ["t4"]
    assert planning.declined(content, yes, no) == [] == planning.declined(again, None, no)


def test_their_yes_covers_what_ae_added_to_the_stream_since():
    content = plan(**WINTER)
    yes = planning.asked_about(content, None)
    later, _ = changed(content, tickets=[{"ticket": "9", "title": "A banner"}])
    assert not planning.covers(yes, {}, later, "9")
    assert planning.covers(yes, {}, {**later, "own": ["t3"]}, "9")
    assert not planning.covers(yes, {}, {**later, "own": ["t3"], "outcome": "Another one."}, "9")


def test_after_not_now_they_are_asked_again_once_the_plan_is_another():
    content = plan(**WINTER)
    no = planning.asked_about(content, None)
    assert not planning.needs_yes(content, None, no)
    assert planning.needs_yes(changed(content, agreed=[{"what": "Also on phones", "quote": "phones too"}])[0], None, no)
    assert planning.needs_yes(content, None, None)


def test_the_yes_covers_its_tickets_that_wait_for_nothing_open():
    content = plan(**WINTER)
    yes = planning.asked_about(content, None)
    made = {"t1": "11", "t2": "7"}
    assert planning.covers(yes, made, content, "11")
    assert not planning.covers(yes, made, content, "7")  # it waits
    assert not planning.covers(yes, made, content, "99")  # it wasn't in what they agreed to
    settled, _ = changed(content, settled=[{"open": "o1", "what": "The basket too", "quote": "basket too"}])
    assert planning.covers(yes, made, settled, "7")
    out, _ = changed(content, drop=["t1"])
    assert not planning.covers(yes, made, out, "11")  # it's out of the plan since


def test_taking_a_ticket_out_and_in_again_does_not_free_it_from_what_is_open():
    content = plan(**WINTER)
    yes, made = planning.asked_about(content, None), {"t1": "11", "t2": "7"}
    out, _ = changed(content, drop=["t2"])
    out, _ = changed(out, drop=["o1"])
    back, _ = changed(out, tickets=[{"ticket": "7", "title": "Old price crossed out"}])
    assert not planning.covers(yes, made, back, "7")


def test_the_epic_gets_the_outcome_and_what_is_agreed_and_keeps_the_rest():
    content = plan(**WINTER)
    assert planning.epic_text("", content) == ("Winter sale prices show in the shop.\n\n**Agreed**\n- The sale ends by itself")
    old = "Cheap things in winter.\n\nNotes that somebody wrote.\n\n**Agreed**\n- Old point\n\nMore notes."
    assert planning.epic_text(old, content, {"Cheap things in winter.", "Old point"}) == (
        "Winter sale prices show in the shop.\n\nNotes that somebody wrote.\n\nMore notes.\n\n**Agreed**\n- The sale ends by itself")
    assert planning.epic_text("Goal:\n- cheap\n\n**Agreed**\n- Sundays only", content) == (  # none of it is ae's
        "Winter sale prices show in the shop.\n\nGoal:\n- cheap\n\n**Agreed**\n- Sundays only\n- The sale ends by itself")


def test_a_question_of_theirs_is_no_decision():
    assert decisions.is_a_question("only email", "Can we do only email?")
    assert decisions.is_a_question("only email?", "only email?")
    assert not decisions.is_a_question("only email", "Only email. And what about phones?")
    assert not decisions.is_a_question("only email", "What about phones? Only email")


def test_a_plan_is_answered_by_a_press_and_a_later_yes_takes_its_place():
    assert decisions.PLAN in decisions.ONLY_CHOICES
    one = {"id": "1", "kind": decisions.PLAN, "state": "answered", "choices": ["yes"], "replaces": None, "answered": "2030-01-01",
           "about": {"plan": "p"}, "question": "Agree?", "options": [], "words": ""}
    two = {**one, "id": "2", "answered": "2030-01-02"}
    assert decisions.standing([one, two]) == {"1": decisions.REPLACED, "2": decisions.COUNTS}
    no = {**two, "id": "3", "choices": ["no"]}
    assert decisions.standing([one, no])["1"] == decisions.COUNTS
    assert decisions.contradictions([one, no]) == []


def numbered(*tickets):
    return plan(tickets=[{"title": f"Part {number}", "text": "It does.", **one} for number, one in enumerate(tickets, 1)])


def test_a_ticket_follows_those_it_names_and_each_earlier_one_that_shares_a_file():
    content = numbered({"files": ["src/shop.py", "docs"]}, {"files": ["basket.py"]}, {"files": ["shop.py"]},
                       {"files": ["docs/sale.md"], "after": ["t2"]}, {"after": ["Part 3"]}, {})
    assert [planning.follows(content["tickets"], one) for one in content["tickets"]] == [
        [], [], ["t1"], ["t2", "t1"], ["t3"], []]
    assert planning.touches(content["tickets"][0]) == "src/shop.py, docs" and planning.touches(content["tickets"][5]) == ""


def test_what_a_ticket_follows_is_earlier_in_the_plan_so_that_no_two_wait_for_each_other():
    content = numbered({"files": ["shop.py"]}, {})
    for after in (["t2"], ["t1"], ["Part 2"], ["nothing"]):
        with pytest.raises(AeError):
            changed(content, tickets=[{"title": "Part 1", "after": after}])
    content, _ = changed(content, tickets=[{"title": "Part 2", "after": ["t1", "t1"]}])
    assert content["tickets"][1]["after"] == ["t1"]
    content, _ = changed(content, drop=["t1"])
    assert content["tickets"][0]["after"] == []


@pytest.mark.parametrize("files", [["a.py, b.py"], ["a\nb"], [" "], "a.py"])
def test_each_file_is_one_name_of_its_own(files):
    with pytest.raises(AeError):
        numbered({"files": files})


BUILT = {"outcome": "Gift cards.", "hours": 6, "tickets": [{"id": "t1", "title": "Keep them", "text": "A table.", "files": ["a.py"]}]}


@pytest.mark.parametrize("hours, asks", [(7.5, False), (8, True)])
def test_a_revised_plan_asks_once_its_time_is_up_a_quarter_and_an_hour(hours, asks):
    said = planning.changes_approved({**BUILT, "hours": hours}, "", {"hours": 6, "tickets": []})
    assert bool(said) == asks


def test_a_revised_plan_asks_about_a_costly_ticket_only_if_they_havent_agreed_to_it():
    costly = [{**BUILT["tickets"][0], "ticket": "2", "costs_money": True}]
    assert not planning.changes_approved({**BUILT, "tickets": costly}, "", {"hours": 6, "tickets": costly})
    # Numbered anew in a revision, so it's the ticket's number that says which is which.
    other = [{**costly[0], "ticket": "3"}]
    assert planning.changes_approved({**BUILT, "tickets": other}, "", {"hours": 6, "tickets": costly})


def test_a_revised_plan_keeps_what_the_writer_leaves_out_and_adds_nothing_for_what_is_done():
    given = {"2": {"title": "Keep them", "text": "A table.", "files": ["a.py"], "level": "everyday", "after": []},
             "3": {"title": "Sell one", "text": "At the till.", "files": ["b.py"], "level": "everyday", "after": ["2"]}}
    report = [{"ticket": "9", "title": "Already merged", "text": "Old.", "files": ["c.py"], "after": []},
              {"ticket": "2", "title": "Keep them all", "text": "A bigger table.", "files": ["a.py"], "after": []}]
    found = planning.revised(report, given, done={"9"})
    assert [(one["ticket"], one["title"], one["after"]) for one in found] == [("2", "Keep them all", []), ("3", "Sell one", ["1"])]


def test_a_ticket_left_out_of_a_revised_plan_is_still_waited_for():
    given = {"2": {"title": "Keep them", "text": "A table.", "files": ["a.py"], "level": "everyday", "after": []},
             "3": {"title": "Sell one", "text": "At the till.", "files": ["b.py"], "level": "everyday", "after": ["2"]}}
    report = [{"ticket": "3", "title": "Sell one", "text": "At the till.", "files": ["b.py"], "after": []}]
    found = planning.revised(report, given, done=set())
    assert [(one["ticket"], one["after"]) for one in found] == [("2", []), ("3", ["1"])]


def test_work_from_before_marks_were_kept_is_briefed_again_for_another_example():
    ticket = {"title": "Keep them", "text": "A table."}
    signed = {"goes_in": "3 paid orders.", "comes_out": "A file.", "failure": "It tries again."}
    what = fixing.ticket_brief(ticket, 1, ["Keep them"], "Gift cards.", [], signed)
    agreed = {"what": what, fixing.STARTED_BY: {"flow": "f", "what": what, "public": "Keep them\n\nA table."}}
    assert fixing.is_briefed(agreed, ticket, None, signed)
    assert not fixing.is_briefed(agreed, ticket, None, {**signed, "comes_out": "A file for each warehouse."})
