"""A question to the owner comes with what another agent than the one who asks recommends, and why."""

import time
from pathlib import Path
from types import SimpleNamespace

import pytest
from planning_tools import WINTER, Talk, plain_plans_build  # noqa: F401
from simulated_work import Tools

from ae import sessions, settings
from ae.rules import decisions
from ae.service import advice
from ae.service.desk import Desk

pytestmark = pytest.mark.usefixtures("plain_plans_build")

ASKED = {"question": "Let guests abroad buy without an account?", "means": "3 more tickets, about 3 hours.",
         "options": [{"label": "Add it", "detail": "3 tickets more."}, {"label": "Not now", "detail": "Guests abroad still sign in."}],
         "background": "Customs asks 5 more questions."}
SAID = {"choice": ["Not now"], "why": "Few orders need it.", "reason": "The direction says a guest buys in one minute."}


def recommends(given=SAID):
    def does(session, text):
        worked, told = session.uses("recommend", **given)
        assert worked, told
        session.says("Done.")

    return does


@pytest.fixture
def talk(home, monkeypatch):
    monkeypatch.setattr(sessions, "ENDS_WITHIN", 0.1)  # a simulated one has no program that ends
    talk = Talk(home / "service" / "ae.db")
    talk.tools = Tools()
    talk.tools.does = recommends()
    yield talk
    talk.store.close()


def desk(talk):
    project = {**talk.store.project(talk.project), "settings": "shop"}  # one that has notes
    return Desk(talk.store, project, talk.chat, works=works(talk), make=talk.make)


def works(talk):
    """What the desk uses of the engine. A plan has it look at the app again, which has tests of its own."""
    trials = SimpleNamespace(planning=lambda project, conversation: None)
    return SimpleNamespace(tool=talk.tools, wake=lambda: None, trials=trials)


def uses(talk, name, /, **given):
    return sessions.use(desk(talk).tools(), name, given)


def ask(talk, **more):
    worked, told = uses(talk, "ask_owner", **{**ASKED, **more})
    assert worked, told
    return talk.asked(decisions.QUESTION)


def notes(text):
    path = settings.project_notes_path("shop")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_a_question_has_a_title_what_it_means_the_choices_and_a_recommendation(talk):
    one = ask(talk)
    assert one["question"] == ASKED["question"]
    assert [option["label"] for option in one["options"]] == ["Add it", "Not now"]
    assert (one["pick"], one["pick_why"]) == (["2"], "Few orders need it.")
    assert one["about"] == {"means": ASKED["means"], "background": ASKED["background"], "reason": SAID["reason"]}


def test_the_recommender_is_new_to_the_talk_and_has_the_direction_and_the_outcome(talk):
    notes("## Direction\n\nA guest buys in one minute.\n\n## Working here\n\nUse make.")
    talk.says("Secretly I hope you add it.")
    talk.plan(**WINTER)
    ask(talk)
    (session,) = talk.tools.opened
    (told,) = session.got
    assert "A guest buys in one minute." in told and "Winter sale prices show in the shop." in told
    assert "Secretly" not in told + session.start.instructions and "Use make." not in told


def test_the_outcome_of_the_talks_stream_counts(talk):
    talk.plan(**WINTER)
    talk.agrees()
    talk.plan(outcome="Something that nobody agreed to.")
    ask(talk)
    told = talk.tools.opened[-1].got[0]
    assert "Winter sale prices show in the shop." in told and "nobody agreed" not in told


def test_the_recommender_can_change_nothing_and_has_no_network(talk):
    ask(talk)
    (session,) = talk.tools.opened
    limits = session.start.limits
    assert not limits.edits and not limits.runs and not limits.sandbox.network
    assert settings.config_dir() in limits.sandbox.hides and settings.data_dir() in limits.sandbox.hides
    assert [one.name for one in session.start.tools] == ["recommend"]
    assert session._over.is_set()


@pytest.mark.parametrize("name", ["claude", "codex"])
def test_the_recommender_can_read_nothing_of_the_owners(talk, name, tmp_path):
    talk.tools.each["codex" if name == "claude" else "claude"].there = False
    checkout = tmp_path / "work" / "shop"
    checkout.mkdir(parents=True)
    project = {**talk.store.project(talk.project), "folders": [str(checkout)]}
    at = Desk(talk.store, project, talk.chat, works=works(talk))
    worked, told = sessions.use(at.tools(), "ask_owner", ASKED)
    assert worked, told
    (session,) = talk.tools.opened
    box = session.start.limits.sandbox
    for place in (Path.home() / ".ssh" / "id_ed25519", checkout / "secrets" / "live.json", checkout / "README.md",
                  session.start.folder / "server.pem"):
        assert not box.may_read(place), place
    # On Windows, Codex isn't shut out of the home folder, as `advice._start` says.
    for place in (Path.home() / "Documents" / "letter.txt", Path.home() / "keys" / "deploy.pem"):
        assert box.may_read(place) == (advice.WINDOWS and name == "codex"), place
    # Claude Code needs to read nothing at all. Codex runs commands, which need the system's own files.
    assert box.may_read(Path("/usr/share/words")) == (name == "codex")


def test_a_question_is_still_asked_if_the_recommender_says_nothing(talk):
    talk.tools.does = lambda session, text: session.says("I'm not sure.")
    one = ask(talk)
    assert (one["pick"], one["pick_why"]) == ([], "") and "reason" not in one["about"]


def test_it_does_not_wait_for_good(talk, monkeypatch):
    monkeypatch.setattr(advice, "MOST", 0.2)
    talk.tools.does = lambda session, text: None
    one = ask(talk)
    assert one["pick"] == [] and all(session._over.is_set() for session in talk.tools.opened)


def test_at_a_usage_limit_the_other_tool_recommends(talk):
    def does(session, text):
        if len(talk.tools.opened) == 1:
            return session.ends(sessions.LIMIT, "Enough")
        recommends()(session, text)

    talk.tools.does = does
    assert ask(talk)["pick"] == ["2"]
    assert [tool.name for tool in (talk.tools.each["codex"], talk.tools.each["claude"]) if tool.opened] == ["codex", "claude"]


def test_with_no_ai_tool_to_ask_the_question_comes_alone(talk):
    for tool in talk.tools.each.values():
        tool.there = False
    assert ask(talk)["pick"] == [] and talk.tools.opened == []


def test_a_wrong_answer_is_told_back_to_it(talk):
    heard = []

    def does(session, text):
        heard.append(session.uses("recommend", **{**SAID, "choice": ["Perhaps"]}))
        recommends()(session, text)

    talk.tools.does = does
    assert ask(talk)["pick"] == ["2"] and not heard[0][0]


def test_what_the_recommender_asks_is_refused_and_never_reaches_the_owner(talk):
    def does(session, text):
        session.asks("ls", sessions.RUN)
        recommends()(session, text)

    talk.tools.does = does
    ask(talk)
    assert talk.tools.opened[0].answered[0][1] is False
    assert talk.open_questions(decisions.PERMISSION) == []


@pytest.mark.parametrize("wrong", [
    {"question": "Which " * 30}, {"means": ""}, {"means": "It costs " * 40}, {"replaces": "12345678", "replaces_why": "x"},
    {"options": [{"label": "A"}, {"label": "A"}]},
])
def test_what_cannot_be_asked_is_refused_before_anyone_is_asked_about_it(talk, wrong):
    worked, told = uses(talk, "ask_owner", **{**ASKED, **wrong})
    assert not worked and told
    assert talk.tools.opened == [] and talk.open_questions(decisions.QUESTION) == []


def test_a_lead_gives_no_pick_of_its_own(talk):
    (tool,) = [one for one in desk(talk).tools() if one.name == "ask_owner"]
    assert "pick" not in tool.takes["properties"] and "pick_why" not in tool.takes["properties"]
    assert ask(talk, pick="Add it", pick_why="Mine.")["pick"] == ["2"]


def test_a_question_without_choices_has_nothing_to_recommend(talk):
    worked, told = uses(talk, "ask_owner", question="When does the sale end?", means="It ends by itself then.")
    assert worked, told
    assert talk.tools.opened == []


def test_keeping_what_would_be_replaced_can_be_recommended(talk):
    before = talk.store.ask(talk.chat, "Which day?", options=[{"id": "1", "label": "Sunday"}])
    talk.store.answer(before["id"], ["1"])
    talk.tools.does = recommends({"choice": ["Keep it as it is"], "why": "It's agreed.", "reason": "It's agreed."})
    one = ask(talk, question="Another day?", replaces=before["id"], replaces_why="It's closed then.",
              options=[{"label": "Monday"}])
    assert one["pick"] == [decisions.KEEP] and [option["id"] for option in one["options"]] == ["1", decisions.KEEP]


def test_the_full_reason_is_there_to_talk_about(talk):
    one = ask(talk)
    worked, found = uses(talk, "look_up", decision=one["id"][:8])
    assert worked and ASKED["means"] in found and SAID["reason"] in found and "Few orders need it." in found


def test_a_change_to_what_is_agreed_says_what_it_means_and_has_a_recommendation(talk):
    talk.says("Yes, end it by itself.")
    talk.plan(**WINTER, agreed=[{"what": "It ends by itself", "quote": "end it by itself"}])
    talk.tools.does = recommends({"choice": ["Keep what was agreed"], "why": "You wanted no work.", "reason": "It's less to do."})
    worked, told = uses(talk, "plan", change=[{"agreed": "a1", "to": "Somebody ends it", "why": "The newsletter needs it."}])
    assert worked, told
    one = talk.asked(decisions.QUESTION)
    assert one["about"]["means"] == "The newsletter needs it." and one["about"]["reason"] == "It's less to do."
    assert (one["pick"], one["pick_why"]) == (["keep"], "You wanted no work.")
    assert [option["detail"] for option in one["options"]] == [
        "“It ends by itself” becomes “Somebody ends it”", "What you agreed stays as it is."]
    assert "Somebody ends it" in talk.tools.opened[0].got[0] and "Winter sale prices" in talk.tools.opened[0].got[0]


def test_two_changes_are_recommended_on_together(talk):
    talk.says("Yes, end it by itself. And show the old price.")
    talk.plan(**WINTER, agreed=[{"what": "It ends by itself", "quote": "end it by itself"},
                                {"what": "The old price shows", "quote": "show the old price"}])
    talk.tools.does = recommends({"choice": ["Change them"], "why": "Simpler.", "reason": "Simpler."})
    uses(talk, "plan", change=[{"agreed": "a1", "to": "Somebody ends it", "why": "You said so."}])
    talk.tools.does = recommends({"choice": ["Change them"], "why": "Simpler still.", "reason": "Simpler."})
    uses(talk, "plan", change=[{"agreed": "a2", "why": "It's not needed."}])
    assert "“The old price shows” goes" in talk.tools.opened[-1].got[0] and "Somebody ends it" in talk.tools.opened[-1].got[0]
    assert talk.asked(decisions.QUESTION)["pick_why"] == "Simpler still."


def labels(talk):
    return [(one["label"], one["detail"]) for one in talk.asked()["options"]]


def test_the_start_button_says_what_really_starts(talk):
    talk.plan(**WINTER)  # one of its two tickets waits for an open point
    assert labels(talk) == [
        ("Agree and start 1 ticket", "1 ticket waits for what's still open."),
        ("Not now", "Nothing starts. The talk goes on, and the plan stays.")]


def test_a_plan_with_nothing_open_starts_all_of_it(talk):
    talk.plan(outcome="Winter sale prices show in the shop.", hours=4, tickets=WINTER["tickets"][:1])
    assert labels(talk)[0] == ("Agree and start", "")


def test_the_button_says_so_if_nothing_can_start_yet(talk):
    talk.plan(outcome="X.", hours=1, open=["Which price?"], tickets=[{"title": "The price", "text": "One.", "waits": ["Which price?"]}])
    assert labels(talk)[0] == ("Agree, nothing starts yet", "1 ticket waits for what's still open.")


def test_after_a_yes_not_now_says_that_the_rest_goes_on(talk):
    talk.plan(**WINTER)
    talk.agrees()
    talk.plan(hours=4, tickets=[{"title": "One more", "text": "Also.", "costs_money": True}])
    assert labels(talk)[1] == ("Not now", "What you agreed goes on. This isn't added.")


def test_with_work_switched_off_the_button_does_not_say_that_it_starts(talk):
    talk.store.switch_off(talk.project)
    talk.plan(**WINTER)
    label, detail = labels(talk)[0]
    assert label == "Agree" and "switched off" in detail


def test_the_time_to_start_counts_in_how_long_it_waits(talk, monkeypatch):
    monkeypatch.setattr(advice, "MOST", 0.3)
    talk.tools.does = lambda session, text: None
    for tool in talk.tools.each.values():
        real = tool.start

        def slow(start, real=real):
            time.sleep(0.5)
            return real(start)

        monkeypatch.setattr(tool, "start", slow)
    began = time.monotonic()
    assert ask(talk)["pick"] == []
    assert time.monotonic() - began < 0.75 and len(talk.tools.opened) == 1
