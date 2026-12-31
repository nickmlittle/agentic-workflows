"""A lead plans a stream with the owner: what they're asked, and what ae makes of their yes."""

import pytest
from planning_tools import WINTER, Talk, plain_plans_build  # noqa: F401
from simulated_work import AGREED, a_moment_later, switched_on
from team_tools import chat, office, on  # noqa: F401  # fixtures too

from ae import tickets
from ae.errors import AeError, MadeInPart
from ae.rules import decisions, streams
from ae.service import planning
from ae.service.desk import tickets_of
from ae.service.streams import look


pytestmark = pytest.mark.usefixtures("plain_plans_build")


@pytest.fixture
def talk(home):
    talk = Talk(home / "service" / "ae.db")
    yield talk
    talk.store.close()


# The plan, while they talk.


def test_the_owner_is_asked_once_there_is_an_outcome_a_time_and_a_ticket(talk):
    told = talk.plan(outcome="Winter sale prices show in the shop.")
    assert "asked once" in told and talk.open_questions() == []
    talk.plan(hours=4)
    assert talk.open_questions() == []
    told = talk.plan(tickets=WINTER["tickets"][:1])
    asked = talk.asked()
    assert asked["question"] == "Agree and start: Winter sale prices show in the shop."
    assert [one["label"] for one in asked["options"]] == ["Agree and start", "Not now"]
    assert talk.its["id"][:8] in told and "Agree and start" in told


def test_a_backlog_ticket_goes_by_its_own_title_and_what_is_new_shows_with_its_chat(talk):
    old = talk.in_the_backlog("Old price crossed out")
    talk.plan(**WINTER)
    first = talk.asked()
    a_moment_later()
    talk.says("And the old price?")
    talk.plan(tickets=[{"ticket": old, "title": "Something else"}])
    again = talk.asked()
    assert again["id"] != first["id"] and again["about"]["new"] == ["t3"]
    assert again["about"]["tickets"][-1] == {
        "id": "t3", "ticket": old, "title": "Old price crossed out", "waits": [], "chat": talk.chat,
        "added": again["about"]["tickets"][-1]["added"]}
    assert [one["state"] for one in talk.store.decisions(talk.project) if one["id"] == first["id"]] == ["withdrawn"]


def test_a_plan_keeps_what_a_backlog_ticket_says_so_that_the_card_can_show_it(talk):
    """A yes must cover exactly what is on the card, and the card shows each ticket's text."""
    old = talk.in_the_backlog("Old price crossed out", text="Show what it was.")
    talk.plan(**WINTER)
    talk.plan(tickets=[{"ticket": old, "as_written": "Words of the lead's own."}])
    assert talk.content["tickets"][-1]["as_written"] == "Show what it was."
    assert talk.asked()["about"]["tickets"][-1]["as_written"] == "Show what it was."


def test_a_plan_changes_from_another_chat_too_and_says_from_which(talk):
    talk.plan(**WINTER)
    other = talk.store.new_chat(talk.project, title="Newsletter")["id"]
    talk.plan(other, plan=talk.its["id"][:8], tickets=[{"title": "In the newsletter", "text": "The same."}])
    assert [(one["title"], one["chat"]) for one in talk.content["tickets"]][-1] == ("In the newsletter", other)
    assert talk.asked()["conversation"] == other


def test_a_quick_chat_that_plans_a_new_stream_is_its_chat_once_it_is_agreed_to(talk):
    quick = talk.store.new_chat(talk.project)["id"]
    talk.plan(quick, **WINTER)
    assert talk.store.stream_talked_about(quick) is None  # there's no stream yet
    talk.agrees()
    assert talk.store.stream_talked_about(quick)["id"] == talk.stream["id"]


def test_a_chat_that_plans_a_planned_stream_is_its_chat_at_once(talk):
    epic = talk.in_the_backlog("Winter sale", type="epic")
    assert look(talk.store, talk.project, talk.tracker, wanted=epic) == ""
    its = talk.store.stream_of(talk.project, epic)
    quick = talk.store.new_chat(talk.project)["id"]
    talk.plan(quick, stream=epic, outcome="Winter sale prices show in the shop.")
    assert talk.store.stream_talked_about(quick)["id"] == its["id"]


def test_a_dropped_streams_chat_is_a_quick_one_and_can_become_the_next_streams(talk):
    quick = talk.store.new_chat(talk.project)["id"]
    talk.plan(quick, **WINTER)
    talk.agrees()
    old, plan = talk.stream, talk.its
    talk.store.change_stream(old["id"], state=streams.DROPPED)
    assert talk.store.stream_talked_about(quick) is None

    talk.plan(quick, outcome="Gift cards can be bought.", hours=2, tickets=[{"title": "Sell a gift card", "text": "Of 20."}])
    assert talk.its["id"] != plan["id"] and talk.store.plan(plan["id"])["content"]["outcome"] == WINTER["outcome"]
    talk.agrees()
    new = talk.its["stream"]
    assert new != old["id"] and talk.store.stream_talked_about(quick)["id"] == new


def test_looking_at_the_plan_changes_nothing(talk):
    talk.plan(**WINTER)
    rev = talk.store.state()["rev"]
    assert "Still open" in talk.plan()
    assert talk.store.state()["rev"] == rev


def test_a_ticket_of_another_stream_or_a_closed_one_is_not_taken_in(talk):
    epic = talk.in_the_backlog("Delivery", type="epic")
    theirs = talk.in_the_backlog("Vans", parent=epic)
    done = talk.in_the_backlog("Old", status="done")
    for ticket in (theirs, done, epic):
        with pytest.raises(AeError):
            talk.plan(outcome="X.", tickets=[{"ticket": ticket}])


def test_a_change_to_what_is_agreed_is_one_question_and_nothing_until_they_answer(talk):
    talk.says("Yes, end it by itself. And show the old price.")
    talk.plan(**WINTER, agreed=[{"what": "It ends by itself", "quote": "end it by itself"},
                                {"what": "The old price shows", "quote": "show the old price"}])
    talk.plan(change=[{"agreed": "a1", "to": "Somebody ends it", "why": "You said so in the newsletter."}])
    talk.plan(change=[{"agreed": "a2", "why": "It's not needed."}])
    asked = talk.asked(decisions.QUESTION)
    assert [one["agreed"] for one in asked["about"]["changes"]] == ["a1", "a2"]
    assert asked["question"] == "This goes against 2 things that you agreed. Change them?"
    assert [one["what"] for one in talk.content["agreed"]] == ["It ends by itself", "The old price shows"]
    talk.press(kind=decisions.QUESTION)
    assert [one["what"] for one in talk.content["agreed"]] == ["Somebody ends it"]
    assert [one["what"] for one in talk.asked()["about"]["agreed"]] == ["Somebody ends it"]


def test_keeping_what_was_agreed_changes_nothing(talk):
    talk.says("Yes, end it by itself.")
    talk.plan(**WINTER, agreed=[{"what": "It ends by itself", "quote": "end it by itself"}])
    talk.plan(change=[{"agreed": "a1", "to": "Somebody ends it", "why": "Simpler."}])
    talk.press("keep", decisions.QUESTION)
    assert [one["what"] for one in talk.content["agreed"]] == ["It ends by itself"]


def test_their_answer_to_a_question_is_agreed_too(talk):
    made = talk.store.ask(talk.chat, "Which day does it end?", options=[{"id": "1", "label": "Sunday"}])
    with pytest.raises(AeError):
        talk.plan(outcome="X.", agreed=[{"what": "It ends on Sunday", "decision": made["id"][:8]}])
    talk.store.answer(made["id"], ["1"])
    talk.plan(outcome="X.", agreed=[{"what": "It ends on Sunday", "decision": made["id"][:8]}])
    assert talk.content["agreed"][0]["decision"] == made["id"]


# Their yes.


def test_a_yes_makes_the_epic_and_the_tickets_and_the_stream_is_under_way(talk):
    old = talk.in_the_backlog("Old price crossed out", status="idea")
    talk.says("Yes, end it by itself.")
    talk.plan(**WINTER, agreed=[{"what": "It ends by itself", "quote": "end it by itself"}])
    talk.plan(tickets=[{"ticket": old}])
    made = talk.agrees()["outcome"]["made"]
    assert made["state"] == "made"
    its = talk.stream
    assert (its["epic"], its["state"], its["phases"], its["phase"]) == (made["epic"], "under way", ["plan", "build"], "build")
    assert its["title"] == "Winter sale prices show in the shop"
    epic = talk.tracker.show(its["epic"])
    assert epic.status == "in progress"
    assert epic.text == "Winter sale prices show in the shop.\n\n**Agreed**\n- It ends by itself"
    beneath = [one for one in talk.all_tickets().values() if one.parent == its["epic"]]
    assert sorted((one.title, one.status) for one in beneath) == [
        ("Old price crossed out", "ready"), ("Sale price in the basket", "ready"), ("Start and end by date", "ready")]
    assert {one["ticket"] for one in talk.store.tickets_of(its["id"])} == {one.id for one in beneath}
    talk_row = next(one for one in talk.store.state()["conversations"] if one["id"] == talk.chat)
    assert talk_row["stream"] == its["id"]


def test_not_now_makes_nothing_and_asks_again_only_once_the_plan_is_another(talk):
    talk.plan(**WINTER)
    talk.press("no")
    talk.plan()
    talk.plan(hours=4)
    assert talk.open_questions() == [] and talk.tracker.epics() == []
    talk.plan(hours=6)
    assert talk.asked()["options"][0]["label"] == "Agree and start 1 ticket"


def test_after_the_yes_neither_a_small_new_ticket_nor_what_they_decide_is_asked_about(talk):
    talk.plan(**WINTER)
    talk.agrees()
    talk.says("Yes, the basket shows it too.")
    told = talk.plan(settled=[{"open": "o1", "what": "The basket too", "quote": "the basket shows it too"}])
    assert talk.open_questions() == []
    assert f"Free to start, on their yes to the plan: {talk.titled('Start and end by date').id}" in told
    assert talk.titled("Sale price in the basket").id in told
    talk.plan(hours=4, tickets=[{"title": "A banner", "text": "On top."}])
    assert talk.open_questions() == []
    assert len(talk.all_tickets()) == 4  # the epic and three, none twice
    assert "- The basket too" in talk.tracker.show(talk.stream["epic"]).text


def test_an_epic_is_a_stream_only_once_a_plan_of_it_is_saved(talk):
    epic = talk.in_the_backlog("Winter", type="epic")
    assert "no plan" in talk.plan(stream=epic)
    with pytest.raises(AeError):
        talk.plan(stream=epic, hours="soon")
    assert talk.store.streams(talk.project) == []
    talk.plan(stream=epic, hours=2)
    assert talk.stream["epic"] == epic and talk.its["stream"] == talk.stream["id"]


def test_an_epic_that_is_there_already_keeps_its_text_and_gets_what_is_agreed(talk):
    epic = talk.in_the_backlog("Winter", type="epic", text="Cheap in winter.\n\nSomebody's notes.", status="in progress")
    vans = talk.in_the_backlog("Vans", parent=epic)
    talk.says("Yes, end it by itself.")
    talk.plan(stream=epic, hours=2, tickets=[{"ticket": vans}], agreed=[{"what": "It ends by itself", "quote": "end it by itself"}])
    assert talk.content["outcome"] == "Cheap in winter."
    assert talk.asked()["about"]["elsewhere"]  # begun, as far as its epic says, and not here
    talk.agrees()
    assert talk.tracker.show(epic).text == "Cheap in winter.\n\nSomebody's notes.\n\n**Agreed**\n- It ends by itself"
    assert talk.stream["state"] == "under way"
    assert len(talk.tracker.epics()) == 1


def test_what_was_made_before_ae_was_ended_is_not_made_again(talk, monkeypatch):
    talk.plan(**WINTER)
    decision = talk.press()["id"]
    new, made = talk.tracker.new, []

    def ends_after_two(draft):
        made.append(new(draft))
        if len(made) == 2:
            raise BaseException("ended")  # it's on the tickets, and ae hasn't noted its number
        return made[-1]

    monkeypatch.setattr(talk.tracker, "new", ends_after_two)
    with pytest.raises(BaseException, match="ended"):
        talk.make(decision)
    monkeypatch.setattr(talk.tracker, "new", new)
    talk.again()
    assert not planning.is_finished(talk.store.decision(decision))
    assert talk.make(decision)["outcome"]["made"]["state"] == "made"
    assert sorted(one.title for one in talk.tracker.open_tickets()) == [
        "Sale price in the basket", "Start and end by date", "Winter sale prices show in the shop"]


def test_what_could_not_be_made_is_said_and_tried_again_without_making_twice(talk, monkeypatch):
    talk.plan(**WINTER)
    decision = talk.press()["id"]
    new = talk.tracker.new

    def fails_on_the_basket(draft):
        if "basket" in draft.title:
            raise AeError("GitHub didn't answer.")
        return new(draft)

    monkeypatch.setattr(talk.tracker, "new", fails_on_the_basket)
    how = talk.make(decision)["outcome"]["made"]
    assert how["state"] == "failed" and "didn't answer" in how["why"]
    assert talk.store.streams(talk.project) == []
    monkeypatch.undo()
    told = talk.plan(again=True)
    assert "stream under way" in told
    assert len(talk.tracker.open_tickets()) == 3


def test_a_ticket_that_was_made_in_part_is_not_made_again(talk, monkeypatch):
    talk.plan(**WINTER)
    decision = talk.press()["id"]
    new = talk.tracker.new

    def in_part(draft):
        made = new(tickets.Draft(draft.title, draft.text, draft.type, status=draft.status))
        if draft.parent:
            monkeypatch.undo()
            raise MadeInPart("It was made, and not put beneath the epic.", "Try again.", made.id)
        return made

    monkeypatch.setattr(talk.tracker, "new", in_part)
    assert talk.make(decision)["outcome"]["made"]["state"] == "failed"
    talk.plan(again=True)
    assert len(talk.tracker.open_tickets()) == 3
    assert [one.parent for one in talk.tracker.open_tickets() if one.type != "epic"] == [talk.stream["epic"]] * 2


def test_what_is_just_added_stays_marked_until_they_have_written_again(talk):
    talk.plan(**WINTER)
    a_moment_later()
    talk.says("And a banner.")
    talk.plan(tickets=[{"title": "A banner", "text": "On top."}])
    talk.plan(open=["Which colour?"])
    assert talk.asked()["about"]["new"] == ["o2", "t3"]


def test_a_statement_from_before_a_point_was_open_does_not_settle_it(talk):
    talk.says("I like how the basket looks today.")
    a_moment_later()
    talk.plan(**WINTER)
    with pytest.raises(AeError):
        talk.plan(settled=[{"open": "o1", "what": "The basket shows it", "quote": "how the basket looks"}])
    assert talk.content["open"]


def test_after_not_now_to_an_addition_they_are_not_asked_again_about_what_they_agreed_to(talk):
    talk.plan(**WINTER)
    talk.agrees()
    talk.plan(hours=4, tickets=[{"title": "A banner", "text": "On top.", "costs_money": True}])
    talk.press("no")
    talk.plan(drop=["t3"], open=["Which colour?"])
    assert talk.open_questions() == []


def test_the_text_of_a_ticket_that_is_made_does_not_change_in_the_plan_without_a_word(talk):
    talk.plan(**WINTER)
    talk.agrees()
    with pytest.raises(AeError, match="made already"):
        talk.plan(tickets=[{"title": "Start and end by date", "text": "With three dates."}])


def test_what_they_decide_after_the_yes_reaches_the_epic(talk):
    talk.says("Yes, end it by itself.")
    talk.plan(**WINTER, agreed=[{"what": "It ends by itself", "quote": "end it by itself"}])
    talk.agrees()
    a_moment_later()
    talk.says("The basket shows it too.")
    talk.plan(settled=[{"open": "o1", "what": "The basket too", "quote": "The basket shows it too"}])
    epic = talk.stream["epic"]
    assert talk.tracker.show(epic).text.endswith("**Agreed**\n- It ends by itself\n- The basket too")
    talk.plan(change=[{"agreed": "a1", "to": "Somebody ends it", "why": "Simpler."}])
    talk.press(kind=decisions.QUESTION)
    planning.write_agreed(talk.store, talk.tracker, talk.its["id"])
    assert talk.tracker.show(epic).text.endswith("**Agreed**\n- Somebody ends it\n- The basket too")


@pytest.mark.parametrize("lost", ["epic", "Start and end by date"])
def test_something_whose_answer_got_lost_is_not_made_again(talk, monkeypatch, lost):
    talk.plan(**WINTER)
    decision = talk.press()["id"]
    new = talk.tracker.new

    def loses_the_answer(draft):
        made = new(draft)
        if lost in (made.type, made.title):
            raise AeError("It may have gone through, but GitHub's answer got lost.")
        return made

    monkeypatch.setattr(talk.tracker, "new", loses_the_answer)
    assert talk.make(decision)["outcome"]["made"]["state"] == "failed"
    monkeypatch.undo()
    talk.plan(again=True)
    assert len(talk.tracker.open_tickets()) == 3


def test_a_ticket_that_could_not_be_made_can_be_taken_out_and_the_rest_is_made(talk):
    old = talk.in_the_backlog("Old price crossed out")
    talk.plan(**WINTER)
    talk.plan(tickets=[{"ticket": old}])
    decision = talk.press()["id"]
    theirs = talk.in_the_backlog("Delivery", type="epic")
    talk.tracker.link(old, theirs)  # it went into another stream meanwhile
    assert talk.make(decision)["outcome"]["made"]["state"] == "failed"
    talk.plan(drop=["t3"])
    assert "stream under way" in talk.plan(again=True)
    with pytest.raises(AeError, match="type"):
        talk.plan(tickets=[{"title": "New", "text": "One.", "type": "task"}])


def test_ae_ended_during_a_second_try_goes_on_with_it(talk, monkeypatch):
    talk.plan(**WINTER)
    decision = talk.press()["id"]
    monkeypatch.setattr(talk.tracker, "new", lambda draft: (_ for _ in ()).throw(AeError("GitHub didn't answer.")))
    talk.make(decision)
    talk.store.told(decision)  # the lead heard of it
    talk.store.make_again(decision)
    talk.again()
    assert [one["id"] for one in talk.store.untold(talk.chat) if one["kind"] == decisions.PLAN] == [decision]
    assert not planning.is_finished(talk.store.decision(decision))


def test_ending_ae_while_it_waits_to_see_the_epic_is_no_failure(talk, monkeypatch):
    talk.plan(**WINTER)
    decision = talk.press()["id"]
    monkeypatch.setattr(planning.looking, "look", lambda *given: "")
    stopping = []
    made = planning.start(talk.store, talk.tracker, decision, lambda: len(talk.tracker.open_tickets()) == 3 and bool(stopping.append(1) or len(stopping) > 2))
    assert made["outcome"]["made"]["state"] == "going"


# With the lead at work.


def test_the_press_makes_the_stream_and_the_lead_starts_its_tickets_without_asking(office, chat, on):  # noqa: F811
    project = office.store.state()["projects"][0]
    lead = office.lead(chat)
    worked, said = lead.uses("plan", outcome="Sale prices show.", hours=1, tickets=[{"ticket": "1"}])
    assert worked, said
    office.answer(office.question(decisions.PLAN), ["yes"])
    office.until(lambda: "stream under way" in (lead.got[-1] if lead.got else ""), "the news")
    a_moment_later()
    worked, said = lead.uses("propose_work", ticket="1", what="It shuts by itself.", right=["It does."])
    assert worked, said
    assert said.startswith("On the owner's yes to the plan")
    office.worker()
    assert not [one for one in office.store.state()["decisions"] if one["kind"] == decisions.WORK]
    assert tickets_of(project).show("1").parent == office.store.streams(project["id"])[0]["epic"]


def test_after_a_new_outcome_not_now_does_not_say_that_all_that_was_agreed_goes_on(talk):
    talk.plan(**WINTER)
    talk.agrees()
    talk.plan(outcome="Spring sale prices show in the shop.")
    yes, no = talk.asked()["options"]
    assert yes["detail"].startswith("The agreed tickets go on, with the new outcome.")
    assert no["detail"] == "Work that has begun goes on. The rest no longer starts on your earlier yes, as the plan has a new outcome."


def test_an_open_plan_says_what_is_so_once_work_is_switched_off_or_on(talk):
    talk.plan(**WINTER)
    before = talk.asked()
    talk.store.switch_off(talk.project)
    off = talk.asked()
    assert off["options"][0]["detail"].startswith("Work is switched off here")
    assert off["question"].startswith("Agree: ")
    switched_on(talk.store, talk.chat, AGREED)
    assert talk.asked()["options"] == before["options"]


def test_in_a_paused_stream_a_yes_does_not_say_that_anything_starts(talk):
    talk.plan(**WINTER)
    talk.agrees()
    talk.plan(hours=4, tickets=[{"title": "A banner", "text": "On top.", "costs_money": True}])
    before = talk.asked()["options"]
    assert "starts too" in before[0]["detail"]
    talk.store.change_stream(talk.its["stream"], state=streams.PAUSED)  # their Pause, with the question already open
    yes, no = talk.asked()["options"]
    assert (yes["label"], yes["detail"]) == ("Agree", "The stream is paused, so nothing starts until you continue it.")
    assert no["detail"] == "What you agreed stays paused. This isn't added."
    talk.store.change_stream(talk.its["stream"], state=streams.UNDER_WAY)
    assert talk.asked()["options"] == before


# Tickets in order, by files.


def ordered(talk, number):
    ticket = talk.tracker.show(number)
    return ticket.touches, ticket.blocked_by


def test_on_start_the_files_and_what_each_follows_are_written_to_the_tickets(talk):
    old = talk.in_the_backlog("Old price crossed out")
    talk.plan(outcome="Winter sale prices show in the shop.", hours=4, tickets=[
        {"title": "Start and end by date", "text": "With two dates.", "files": ["shop.py"]},
        {"ticket": old, "files": ["basket.py", "shop.py"]},
        {"title": "Sale price in the basket", "text": "As in the list.", "after": ["t2"]},
        {"title": "Untouched", "text": "No order."}])
    talk.agrees()
    first, third, untouched = (talk.titled(one) for one in ("Start and end by date", "Sale price in the basket", "Untouched"))
    assert ordered(talk, first.id) == ("shop.py", ())
    assert ordered(talk, old) == ("basket.py, shop.py", (first.id,))
    assert ordered(talk, third.id) == ("", (old,))
    assert ordered(talk, untouched.id) == ("", ())


def test_a_ticket_that_is_added_after_the_yes_is_put_in_order_too(talk):
    talk.plan(outcome="Winter sale prices show in the shop.", hours=4,
              tickets=[{"title": "Start and end by date", "text": "With two dates.", "files": ["shop.py"]}])
    talk.agrees()
    talk.plan(hours=4, tickets=[{"title": "The end too", "text": "As well.", "files": ["shop.py"]}])
    assert ordered(talk, talk.titled("The end too").id) == ("shop.py", (talk.titled("Start and end by date").id,))


def test_an_older_link_the_other_way_is_not_answered_with_a_second_that_would_stop_both(talk):
    first, second = talk.in_the_backlog("Old price crossed out"), talk.in_the_backlog("New price in red")
    talk.tracker.link(first, blocked_by=(second,))
    talk.plan(outcome="Winter sale prices show in the shop.", hours=4,
              tickets=[{"ticket": first, "files": ["shop.py"]}, {"ticket": second, "files": ["shop.py"]}])
    talk.agrees()
    assert ordered(talk, first)[1] == (second,) and ordered(talk, second)[1] == ()
