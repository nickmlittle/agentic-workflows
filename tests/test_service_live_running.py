"""A build on Plan and backlog that's running: it's changed, and it finishes."""

from types import SimpleNamespace

import pytest

from ae.errors import AeError
from ae.rules import workflow
from ae.service import live_run, planning

from test_service_live_review import a_build, ask, made, number, ready, review_tool, said, switched  # noqa: F401


class Running:
    """A started build of two tickets, made as a stream."""

    def __init__(self, made, *names, minutes=30):
        self.store, self.project, self.tracker, self.live = made
        switched(self.store, self.project)
        view, self.build = a_build(self.live, self.project, *(names or ("One", "Two")))
        view, chat = ask(self.live, self.store, self.project, self.build)
        view = ready(self.live, self.store, self.project, self.build, view, chat, minutes=minutes, outcome="You get it.")
        self.ids = {one["title"]: one["id"] for one in view["builds"][0]["tickets"]}
        self.answered = []
        self.take(self.live.start(self.project, self.build, "a"))
        self.epic = self.tracker.show(next(iter(self.ids.values()))).parent

    def take(self, view):
        """What the page's server does with the yeses that a change gives: the stream is made of them."""
        for decision in [*view.pop("decisions", []), *filter(None, [view.pop("decision", None)])]:
            self.answered.append(decision)
            how = planning.start(self.store, self.tracker, decision["id"])["outcome"]["made"]
            assert how["state"] == "made", how.get("why")
        view.pop("tell", None)
        return view

    def view(self):
        return self.live.view(self.project)

    def run(self):
        return self.view()["running"][0]

    def states(self):
        return {one["title"]: one["state"] for one in self.run()["tickets"]}

    def work(self, title, state=workflow.GOING):
        """Work on a ticket, as the stream's lead and the engine would leave it."""
        chat = self.store.new_chat(self.project, once=f"work-{title}")["id"]
        with self.store._change():
            return self.store._add("task", project=self.project, conversation=chat, ticket=self.ids[title], title=title,
                                   agreed={}, workflow=[], version=1, state=state, made="2030-01-01T00:00:00", held="", why="")

    def merge(self, *titles):
        for title in titles:
            self.work(title, workflow.DONE)

    def covered(self):
        plan = self.answered[0]["about"]["plan"]
        return set(self.store.free_tickets(plan))

    def jot(self, title):
        view = self.live.add(self.project, title)
        return number(view, title)

    def review_new(self, minutes=20):
        view = self.take_review()
        view, chat = view
        tool = review_tool(self.store, self.project, chat)
        rows = [one for one in self.run()["tickets"] if one["state"] == "new"]
        tool({"build": self.build, "verdict": "ready", "tickets": [{"ticket": one["id"], "minutes": minutes} for one in rows]})

    def take_review(self):
        view = self.live.review(self.project, self.build)
        chat = view.pop("tell")
        return view, chat


def test_a_jotted_ticket_added_to_a_running_build_waits_for_review_1_new(made):
    r = Running(made)
    three = r.jot("Three")
    r.take(r.live.move(r.project, [three], r.build))
    its = r.run()
    assert r.states()["Three"] == "new" and its["review"]["look"] == "draft" and three not in r.covered()
    view, chat = r.take_review()
    asked = said(r.store, chat)[-1]["text"]
    assert f"#{three} Three" in asked and f"#{r.ids['One']} One" not in asked
    assert view["running"][0]["review"]["look"] == "looking"


def test_once_the_lead_has_looked_it_joins_and_the_owners_yes_covers_it(made):
    r = Running(made)
    three = r.jot("Three")
    r.take(r.live.move(r.project, [three], r.build))
    sent = []
    view, chat = r.take_review()
    r.live.reviewed(r.project, chat, r.build, "ready", {"tickets": [{"ticket": three, "minutes": 10}]}, sent.append)
    r.take({"decisions": sent})
    assert r.states()["Three"] == "waiting" and three in r.covered()
    assert r.tracker.show(three).parent == r.epic
    assert r.view()["backlog"] == []


def test_more_than_a_quarter_and_at_least_an_hour_longer_asks_first(made):
    r = Running(made, minutes=100)  # 200 agreed, so more than 260 asks
    three = r.jot("Three")
    r.take(r.live.move(r.project, [three], r.build))
    view, chat = r.take_review()
    sent = []
    r.live.reviewed(r.project, chat, r.build, "ready", {"tickets": [{"ticket": three, "minutes": 61}]}, sent.append)
    its = r.run()
    assert sent == [] and r.states()["Three"] == "held" and three not in r.covered()
    assert its["ask"] == {"longer": 61, "total": 261, "count": 1}
    r.take(r.live.keep(r.project, r.build))
    assert r.states()["Three"] == "waiting" and r.run()["ask"] is None and three in r.covered()


@pytest.mark.parametrize("each, more", [(200, 60), (200, 100), (50, 40)])
# an hour but under a quarter, a quarter exactly, and over a quarter but under an hour
def test_less_than_both_limits_goes_straight_in(made, each, more):
    r = Running(made, minutes=each)
    three = r.jot("Three")
    r.take(r.live.move(r.project, [three], r.build))
    view, chat = r.take_review()
    sent = []
    r.live.reviewed(r.project, chat, r.build, "ready", {"tickets": [{"ticket": three, "minutes": more}]}, sent.append)
    r.take({"decisions": sent})
    assert r.states()["Three"] == "waiting" and r.run()["ask"] is None


def test_a_held_ticket_can_be_put_in_the_next_build(made):
    r = Running(made, minutes=100)
    three = r.jot("Three")
    r.take(r.live.move(r.project, [three], r.build))
    view, chat = r.take_review()
    r.live.reviewed(r.project, chat, r.build, "ready", {"tickets": [{"ticket": three, "minutes": 90}]}, lambda _: None)
    view = r.take(r.live.move(r.project, [three], "new", after=r.build))
    assert [one["title"] for one in view["builds"][0]["tickets"]] == ["Three"] and view["running"][0]["ask"] is None


def test_you_stop_a_ticket_thats_being_built_it_goes_to_that_builds_follow_up_and_the_rest_carries_on(made):
    """2. "You stop a ticket that's being built: it goes to that build's follow-up, and the rest carries on"."""
    r = Running(made)
    mine, other = r.work("One"), r.work("Two")
    other_build = r.jot("Else")
    r.take(r.live.move(r.project, [other_build], "new"))
    view = r.take(r.live.stop(r.project, r.build, r.ids["One"]))
    follow = view["builds"][0]
    assert follow["name"] == "One: follow-up"  # never the unrelated one
    assert [(one["title"], one["stopped"]) for one in follow["tickets"]] == [("One", True)]
    assert r.states() == {"Two": "building"}
    assert r.store.work(mine["id"]).task["state"] == workflow.DROPPED
    assert r.store.work(other["id"]).task["state"] == workflow.GOING
    assert r.tracker.show(r.ids["One"]).parent != r.epic and r.ids["One"] not in r.covered()


def test_undo_after_a_stop_puts_it_back_to_be_built_afresh(made):
    r = Running(made)
    r.work("One")
    view = r.take(r.live.stop(r.project, r.build, r.ids["One"]))
    view = r.take(r.live.undo(r.project, view["undo"]["press"]))
    assert view["builds"] == [] and r.states() == {"One": "waiting", "Two": "waiting"}
    assert r.tracker.show(r.ids["One"]).parent == r.epic
    with r.store._reading():  # a yes of now, so that the stop before it doesn't keep it from starting
        assert r.store._covering(r.project, r.ids["One"])[0]["id"] == r.answered[-1]["id"]


def test_an_unstarted_ticket_of_a_running_build_moves_back_to_the_backlog_and_undo_brings_it_back(made):
    r = Running(made)
    view = r.take(r.live.move(r.project, [r.ids["Two"]], "backlog"))
    assert [one["title"] for one in view["backlog"]] == ["Two"] and r.states() == {"One": "waiting"}
    view = r.take(r.live.undo(r.project, view["undo"]["press"]))
    assert view["backlog"] == [] and set(r.states()) == {"One", "Two"}


def test_a_ticket_thats_being_built_is_only_moved_by_stopping_it(made):
    r = Running(made)
    r.work("One")
    with pytest.raises(AeError):
        r.live.move(r.project, [r.ids["One"]], "backlog")
    with pytest.raises(AeError):
        r.live.drop(r.project, r.ids["One"])
    assert set(r.states()) == {"One", "Two"}


def test_an_unstarted_one_can_be_edited_split_and_dropped(made):
    r = Running(made)
    r.take(r.live.edit(r.project, r.ids["One"], title="One, reworded"))
    assert "One, reworded" in [one["title"] for one in r.run()["tickets"]]
    r.take(r.live.split(r.project, r.ids["Two"], "Two: a", "Two: b"))
    assert r.states() == {"One, reworded": "waiting", "Two: a": "waiting", "Two: b": "waiting"}
    view = r.take(r.live.drop(r.project, r.ids["One"]))
    assert "One, reworded" not in r.states() and view["dropped"][0]["title"] == "One, reworded"


def test_you_finish_a_build_with_work_left_over_and_it_goes_back_to_the_backlog(made):
    """4. "You finish a build with work left over, and it goes back to the backlog"."""
    r = Running(made, "One", "Two", "Three")
    r.merge("One")
    going = r.work("Two")
    waiting = r.jot("Waits")
    view = r.take(r.live.finish(r.project, r.build, "backlog"))
    assert [one["title"] for one in view["backlog"]] == ["Two", "Three", "Waits"] and waiting
    assert view["running"] == [] and [one["title"] for one in view["finished"][0]["tickets"]] == ["One"]
    assert view["finished"][0]["note"] == "1 merged. 2 went back to the top of the backlog."
    assert r.store.work(going["id"]).task["state"] == workflow.DROPPED
    assert r.store.stream_of(r.project, r.epic)["state"] == "done"
    assert r.tracker.show(r.ids["Two"]).parent != r.epic


def test_finishing_into_a_follow_up_and_cancelling_one_that_merged_nothing(made):
    r = Running(made)
    view = r.take(r.live.finish(r.project, r.build, "follow"))
    assert [(one["name"], [each["title"] for each in one["tickets"]]) for one in view["builds"]] == [
        ("One: follow-up", ["One", "Two"])] or view["builds"][0]["name"].endswith("follow-up")
    assert view["finished"] == [] and r.store.stream_of(r.project, r.epic)["state"] == "dropped"


def test_a_build_closes_by_itself_once_all_of_it_is_merged(made):
    r = Running(made)
    r.merge("One")
    assert r.view()["running"]
    r.merge("Two")
    view = r.view()
    assert view["running"] == [] and view["finished"][0]["note"] == "All 2 merged."
    assert r.store.stream_of(r.project, r.epic)["state"] == "done"
    assert r.tracker.show(r.epic).status == "done"


def test_a_merged_ticket_can_be_tried_and_not_right_makes_a_fix_thats_next(made):
    r = Running(made)
    r.merge("One")
    r.take(r.live.tried(r.project, r.ids["One"], True))
    assert next(one for one in r.run()["tickets"] if one["title"] == "One")["tried"] == "ok"
    r.merge("Two")
    r.view()
    view = r.take(r.live.tried(r.project, r.ids["Two"], False))
    assert view["backlog"][0]["title"] == "Fix: Two" and view["finished"][0]["tickets"][1]["tried"] == "no"


def test_not_right_in_a_running_build_joins_it_as_new(made):
    r = Running(made)
    r.merge("One")
    r.take(r.live.tried(r.project, r.ids["One"], False))
    assert r.states()["Fix: One"] == "new"


def at_work(monkeypatch, store, role):
    """An agent, or ae at a merge, is going at whatever work there is."""
    monkeypatch.setattr(store, "work", lambda id: SimpleNamespace(
        task={"state": workflow.GOING}, going={"role": role}, last={"role": role}, stage=None))


def test_stop_and_finish_work_while_a_builder_is_at_it(made, monkeypatch):
    r = Running(made)
    one, two = r.work("One")["id"], r.work("Two")["id"]
    at_work(monkeypatch, r.store, workflow.BUILDER)
    stopped = []
    r.take(r.live.stop(r.project, r.build, r.ids["One"], stopped.append))
    r.take(r.live.finish(r.project, r.build, "backlog", stopped.append))
    assert stopped == [one, two]


def test_whats_merging_right_now_isnt_stopped(made, monkeypatch):
    r = Running(made)
    r.work("One")
    at_work(monkeypatch, r.store, workflow.AE)
    with pytest.raises(AeError, match="merging"):
        r.live.stop(r.project, r.build, r.ids["One"], lambda _: None)


def test_a_finish_that_the_tracker_failed_halfway_ends_the_same_when_tried_again(made, monkeypatch):
    r = Running(made)
    r.jot("Else")
    real, calls = live_run.out_of_epic, []

    def failing(tracker, epic, number):
        calls.append(number)
        if len(calls) == 2:
            raise AeError("GitHub can't be reached.")
        real(tracker, epic, number)

    monkeypatch.setattr(live_run, "out_of_epic", failing)
    with pytest.raises(AeError):
        r.live.finish(r.project, r.build, "backlog")
    view = r.take(r.live.finish(r.project, r.build, "backlog"))
    assert [one["title"] for one in view["backlog"]] == ["One", "Two", "Else"] and view["running"] == []


def test_an_addition_that_couldnt_be_made_says_so_and_can_be_tried_again(made, monkeypatch):
    r = Running(made)
    three = r.jot("Three")
    r.take(r.live.move(r.project, [three], r.build))
    view, chat = r.take_review()
    sent = []
    r.live.reviewed(r.project, chat, r.build, "ready", {"tickets": [{"ticket": three, "minutes": 10}]}, sent.append)
    with monkeypatch.context() as patch:
        patch.setattr(type(r.tracker), "link", lambda *_, **__: (_ for _ in ()).throw(AeError("GitHub can't be reached.")))
        planning.start(r.store, r.tracker, sent[0]["id"])
    assert "GitHub can't be reached." in r.run()["why"]
    view = r.take(r.live.start(r.project, r.build, "again"))
    assert r.run()["why"] == "" and three in r.covered()


def test_undo_isnt_offered_once_a_stop_has_finished_the_build(made):
    r = Running(made)
    r.merge("One")
    view = r.take(r.live.stop(r.project, r.build, r.ids["Two"]))
    assert view["running"] == [] and view["undo"] is None
    assert [one["title"] for one in view["builds"][0]["tickets"]] == ["Two"]


def held(made):
    r = Running(made, minutes=100)
    three = r.jot("Three")
    r.take(r.live.move(r.project, [three], r.build))
    view, chat = r.take_review()
    r.live.reviewed(r.project, chat, r.build, "ready", {"tickets": [{"ticket": three, "minutes": 90}]}, lambda _: None)
    return r, three


def test_undo_of_putting_them_in_the_next_build_asks_again(made):
    r, three = held(made)
    view = r.take(r.live.move(r.project, [three], "new", after=r.build))
    r.take(r.live.undo(r.project, view["undo"]["press"]))
    assert r.states()["Three"] == "held" and r.run()["ask"]


def test_a_held_ticket_thats_edited_is_reviewed_again(made):
    r, three = held(made)
    r.take(r.live.edit(r.project, three, text="Much more of it."))
    assert r.states()["Three"] == "new" and r.run()["ask"] is None and r.run()["review"]["new"] == 1


def test_the_time_question_says_how_much_longer_than_agreed(made):
    r = Running(made, minutes=100)
    for title, minutes in (("Small", 40), ("Big", 50)):
        number_ = r.jot(title)
        r.take(r.live.move(r.project, [number_], r.build))
        view, chat = r.take_review()
        sent = []
        r.live.reviewed(r.project, chat, r.build, "ready", {"tickets": [{"ticket": number_, "minutes": minutes}]}, sent.append)
        r.take({"decisions": sent})
    assert r.run()["ask"] == {"longer": 90, "total": 290, "count": 1}


def test_a_follow_up_keeps_the_design(made):
    r = Running(made)
    saved = r.store.live(r.project)
    saved["running"][0]["design"] = {"name": "Cards", "version": 1, "key": "a", "set": "s"}
    r.store.set_live(r.project, saved)
    r.take(r.live.finish(r.project, r.build, "follow"))
    saved = r.store.live(r.project)
    assert saved["design"][saved["builds"][0]["id"]]["name"] == "Cards"


def test_what_merged_still_says_what_it_did(made):
    r = Running(made)
    r.take(r.live.edit(r.project, r.ids["One"], text="The header, on every page."))
    r.merge("One", "Two")
    for each in r.ids.values():
        r.tracker.set_status(each, "done")
    r.live.stale(r.project)
    view = r.view()
    assert view["finished"][0]["tickets"][0]["text"] == "The header, on every page."


def test_a_build_closes_without_anyone_opening_the_screen(made):
    r = Running(made)
    r.merge("One", "Two")
    r.live.close_finished(r.project)
    assert r.store.live(r.project)["running"] == []


def test_what_merged_isnt_in_the_backlog_while_the_list_of_tickets_is_older_than_the_merge(made):
    r = Running(made)
    r.view()
    r.merge("One", "Two")
    view = r.view()
    assert view["running"] == [] and view["backlog"] == []


# "Without it, is the outcome still right?" (v4 of docs/drawings/393-live-plan)

OUTCOME = "Every page, through checkout, has the new look."
WITHOUT = "Every page up to the basket has the new look."


class Named(Running):
    """A started build whose outcome isn't met without "Checkout"."""

    def __init__(self, made, *names):
        names = names or ("Basket", "Checkout")
        self.store, self.project, self.tracker, self.live = made
        switched(self.store, self.project)
        view, self.build = a_build(self.live, self.project, *names)
        view, chat = ask(self.live, self.store, self.project, self.build)
        rows = view["builds"][0]["tickets"]
        review_tool(self.store, self.project, chat)({
            "build": self.build, "verdict": "ready", "outcome": OUTCOME, "tickets": [
                {"ticket": one["id"], "minutes": 30, **({"without": WITHOUT} if one["title"] == "Checkout" else {})}
                for one in rows]})
        view = self.view()
        self.ids = {one["title"]: one["id"] for one in view["builds"][0]["tickets"]}
        self.answered = []
        self.take(self.live.start(self.project, self.build, "a"))
        self.epic = self.tracker.show(self.ids["Basket"]).parent


def test_stopping_a_ticket_the_outcome_names_asks_whether_its_still_right(made):
    r = Named(made)
    r.work("Checkout")
    r.take(r.live.stop(r.project, r.build, r.ids["Checkout"]))
    its = r.run()
    assert [one["title"] for one in its["gone"]] == ["Checkout"] and its["without"] == WITHOUT
    assert r.states() == {"Basket": "waiting"}  # the rest carries on


@pytest.mark.parametrize("how", ["backlog", "drop"])
def test_moving_or_dropping_it_asks_too(made, how):
    r = Named(made)
    r.take(r.live.drop(r.project, r.ids["Checkout"]) if how == "drop" else r.live.move(r.project, [r.ids["Checkout"]], "backlog"))
    assert [one["title"] for one in r.run()["gone"]] == ["Checkout"]


def test_taking_out_a_ticket_the_outcome_doesnt_name_asks_nothing(made):
    r = Named(made)
    r.take(r.live.move(r.project, [r.ids["Basket"]], "backlog"))
    assert r.run()["gone"] == []


def test_change_the_outcome_says_it_everywhere_and_can_be_undone(made):
    r = Named(made)
    r.take(r.live.move(r.project, [r.ids["Checkout"]], "backlog"))
    view = r.take(r.live.outcome(r.project, r.build, WITHOUT))
    assert (r.run()["outcome"], r.run()["gone"]) == (WITHOUT, [])
    plan = r.store.decision(r.answered[0]["id"])["about"]["plan"]
    with r.store._reading():
        assert r.store._one("plan", plan)["content"]["outcome"] == WITHOUT
    r.take(r.live.undo(r.project, view["undo"]["press"]))
    assert r.run()["outcome"] == OUTCOME and [one["title"] for one in r.run()["gone"]] == ["Checkout"]


@pytest.mark.parametrize("how", ["backlog", "drop", "stop"])
def test_put_it_back_brings_it_into_the_build_again(made, how):
    r = Named(made)
    checkout = r.ids["Checkout"]
    press = {"backlog": lambda: r.live.move(r.project, [checkout], "backlog"),
             "drop": lambda: r.live.drop(r.project, checkout),
             "stop": lambda: r.live.stop(r.project, r.build, checkout)}[how]
    r.take(press())
    view = r.take(r.live.put_into(r.project, r.build))
    assert r.states() == {"Basket": "waiting", "Checkout": "waiting"} and r.run()["gone"] == []
    assert view["builds"] == [] and view["backlog"] == []


def test_the_build_doesnt_finish_by_itself_while_the_question_is_open(made):
    r = Named(made)
    r.merge("Basket")
    r.take(r.live.move(r.project, [r.ids["Checkout"]], "backlog"))
    assert r.run()["gone"] and not r.view()["finished"]
    r.take(r.live.outcome(r.project, r.build, WITHOUT))
    assert r.view()["running"] == [] and r.view()["finished"][0]["outcome"] == WITHOUT


def test_undo_of_taking_it_out_asks_no_more(made):
    r = Named(made)
    view = r.take(r.live.move(r.project, [r.ids["Checkout"]], "backlog"))
    r.take(r.live.undo(r.project, view["undo"]["press"]))
    assert r.run()["gone"] == [] and set(r.states()) == {"Basket", "Checkout"}


def test_after_change_the_outcome_their_yes_still_covers_the_rest_also_after_undo(made):
    r = Named(made)
    r.take(r.live.move(r.project, [r.ids["Checkout"]], "backlog"))
    view = r.take(r.live.outcome(r.project, r.build, WITHOUT))
    assert r.ids["Basket"] in r.covered()
    r.take(r.live.undo(r.project, view["undo"]["press"]))
    assert r.ids["Basket"] in r.covered()
