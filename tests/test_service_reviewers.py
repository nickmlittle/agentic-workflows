"""Who reviews, and what happens when one is out of usage. The examples are those of ticket 327's signed off
drawing, `docs/drawings/327-review-fallback/v2.html`.

git and the worktree are real, and so is the database. See `simulated_work` for the rest.
"""

import time

import pytest
from engine_tools import approved, bench, says, works_on  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401

from ae import sessions, settings
from ae.errors import AeError
from ae.rules import reviewers, workflow
from ae.service import now
from ae.service.store import Store

pytestmark = [pytest.mark.git, pytest.mark.usefixtures("asks_first")]

AT = 5000  # when the limit is over


def out_of_usage(bench, *tools, until=AT):
    """These tools end every session at their limit. The others do the work."""
    def does(session, text):
        if session.id.split("-")[0] in tools:
            session.ends(sessions.LIMIT, "The limit is over at 6.", until)
        else:
            bench.does(session, text)
    bench.tools.does = does


def agreed(bench, **more):
    bench.propose(**more)
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()


def reviews(bench):
    """Who began each review, with what it came to."""
    return [(one["tool"], one["how"] or one["state"]) for one in bench.work.attempts if one["role"] == workflow.REVIEWER]


def asked(bench):
    return [one["kind"] for one in bench.open_questions()]


def test_everyday_work_uses_the_next_one_in_a_new_session_that_didnt_build_it(bench):
    out_of_usage(bench, "codex")
    agreed(bench)
    assert asked(bench) == ["merge"]
    assert reviews(bench)[:2] == [("codex", workflow.LIMIT), ("claude", "finished")]
    mine = {role: [id for one in bench.work.attempts if one["role"] == role for id in one["sessions"]]
            for role in (workflow.BUILDER, workflow.REVIEWER)}
    assert not set(mine[workflow.BUILDER]) & set(mine[workflow.REVIEWER])


def test_the_next_one_has_its_reviews_model_and_effort(bench):
    settings.save_settings(settings.Settings(tools={"claude": settings.ToolSettings(
        reviews=settings.Choice("small", "low"))}))
    out_of_usage(bench, "codex")
    agreed(bench)
    last = next(one for one in bench.work.attempts if one["role"] == workflow.REVIEWER and one["tool"] == "claude")
    assert (last["model"], last["effort"]) == ("small", "low")


def test_risky_work_waits_for_the_first_one_and_asks_nothing(bench):
    out_of_usage(bench, "codex")
    agreed(bench, level="risky")
    assert asked(bench) == [] and reviews(bench) == [("codex", workflow.LIMIT)]
    assert workflow.why_it_waits(bench.work) == ""
    bench.tools.does, bench.now = bench.does, AT + 1
    bench.goes_on()
    assert asked(bench) == ["merge"] and [tool for tool, _ in reviews(bench)] == ["codex"] * 2


def test_wait_for_it_waits_for_the_first_one(bench):
    settings.save_settings(settings.Settings(review_out="wait"))
    out_of_usage(bench, "codex")
    agreed(bench)
    assert asked(bench) == [] and reviews(bench) == [("codex", workflow.LIMIT)]
    bench.tools.does, bench.now = bench.does, AT + 1
    bench.goes_on()
    assert asked(bench) == ["merge"] and [tool for tool, _ in reviews(bench)] == ["codex"] * 3


def test_the_next_piece_doesnt_try_the_one_that_is_out(bench):
    out_of_usage(bench, "codex")
    agreed(bench)
    first = bench.task
    bench.answer("merge", "yes")
    bench.goes_on()
    bench.task = None
    bench.propose("The latch")
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    assert bench.task != first
    assert {tool for tool, _ in reviews(bench)} == {"claude"}


def test_both_out_and_the_first_one_back_reviews_it(bench):
    def does(session, text):
        tool = session.id.split("-")[0]
        if bench.work.stage["plan"]["role"] == workflow.REVIEWER and bench.now < AT:
            session.ends(sessions.LIMIT, "Out.", AT if tool == "claude" else AT + 4000)
        else:
            bench.does(session, text)
    bench.tools.does = does
    agreed(bench)
    assert asked(bench) == [] and [tool for tool, _ in reviews(bench)] == ["codex", "claude"]
    bench.now = AT + 1
    bench.goes_on()
    assert asked(bench) == ["merge"] and reviews(bench)[2] == ("claude", "finished")


def test_with_no_time_given_it_tries_again_now_and_then(bench):
    out_of_usage(bench, "codex", until=0)
    agreed(bench, level="risky")
    assert asked(bench) == [] and len(reviews(bench)) == 1
    bench.tools.does, bench.now = bench.does, bench.now + 3600
    bench.goes_on()
    assert asked(bench) == ["merge"]


def test_claude_first_and_a_new_claude_reviews_claudes_work(bench):
    settings.save_settings(settings.Settings(reviewers="claude,codex"))
    agreed(bench)
    assert {tool for tool, _ in reviews(bench)} == {"claude"}


def test_try_now_tries_the_first_one_before_its_time(bench):
    out_of_usage(bench, "codex")
    agreed(bench, level="risky")
    bench.works.try_now(bench.task)
    bench.goes_on()
    assert [tool for tool, _ in reviews(bench)] == ["codex", "codex"] and asked(bench) == []
    bench.tools.does = bench.does
    bench.works.try_now(bench.task)
    bench.goes_on()
    assert asked(bench) == ["merge"]


def test_the_owner_has_the_other_one_review_this_one(bench):
    out_of_usage(bench, "codex")
    agreed(bench, level="risky")
    bench.works.review_with(bench.task, "claude", bench.work.stage["id"])
    bench.goes_on()
    assert reviews(bench)[1] == ("claude", "finished")
    assert asked(bench) in ([], ["merge"])


def test_the_ticket_and_the_merge_question_say_who_reviewed_and_why(bench):
    out_of_usage(bench, "codex")
    agreed(bench)
    why = "Claude Code, not Codex: Codex's usage limit was reached."
    assert f"Reviewed by {why}" in bench.question("merge")["question"]
    at = time.strftime("%H:%M", time.localtime(AT))
    assert f"First review by {why[:-1]}, back at {at}. A new session" in str(bench.ticket)


def test_the_merge_question_says_that_it_waited(bench):
    settings.save_settings(settings.Settings(review_out="wait"))
    out_of_usage(bench, "codex")
    agreed(bench)
    assert "The review waits for Codex: its usage limit is reached" in str(bench.ticket)
    assert "You chose to wait for Codex." in str(bench.ticket)
    bench.tools.does, bench.now = bench.does, AT + 1
    bench.goes_on()
    assert "Reviewed by Codex, after waiting for its usage." in bench.question("merge")["question"]


def review_words(bench):
    return workflow.review_now(bench.work)


def test_now_and_the_chat_say_that_risky_work_waits(bench):
    out_of_usage(bench, "codex")
    agreed(bench, level="risky")
    said = review_words(bench)
    at = time.strftime("%H:%M", time.localtime(5000))
    assert said["row"] == f"First review · waits for Codex until {at}"
    assert said["line"] == f"This is risky work, so only Codex reviews it. Its usage limit is reached until {at}. It goes on by itself at {at}."
    assert said["waits"] and said["other"] == "claude"
    (project,) = now.answer(bench.store)["projects"]
    assert [one["why"] for its in [*project["streams"], project["fixes"] or {}] for one in its.get("flight", ())] == [said["row"]]


def test_a_reviewer_that_took_over_and_errs_offers_to_wait_for_the_first(bench):
    def does(session, text):
        if session.id.startswith("codex"):
            session.ends(sessions.LIMIT, "The limit is over at 6.", 5000)
        elif "review" in text.lower():
            session.ends(sessions.FAILED, "It broke.")
        else:
            bench.does(session, text)
    bench.tools.does = does
    agreed(bench)
    question = bench.question("held")
    assert [one["label"] for one in question["options"]] == ["Try again", "Wait for Codex", "Stop this work"]
    assert question["options"][1]["detail"].startswith("Wait for Codex: it reviews at ")
    assert "The review stopped on an error." in question["question"]
    assert "It stopped on an error before it gave a review." in str(bench.ticket)


def test_a_flow_that_holds_the_next_try_is_not_told_as_the_review_having_stopped(bench, monkeypatch):
    held = []
    monkeypatch.setattr(Store, "_flow_waits", lambda self, flow, stage: "It waits until you continue its flow." if held else "")

    def does(session, text):
        if session.id.startswith("codex"):
            session.ends(sessions.LIMIT, "The limit is over at 6.", AT)
        elif "review" in text.lower():
            held.append(True)  # they paused while it was reading
            session.ends(sessions.FAILED, "It broke.")
        else:
            bench.does(session, text)
    bench.tools.does = does
    agreed(bench)
    assert reviews(bench)[-1] == ("claude", workflow.FAILED) and not asked(bench)
    assert "stopped on an error" not in str(bench.ticket)  # there are tries left, once they continue


def test_when_the_first_is_back_the_one_that_began_finishes_and_says_so():
    assert reviewers.who(["codex", "claude"], {}, risky=False, wait=False, begun="claude").tool == "claude"
    said = reviewers.look({"why": "limit", "of": "codex", "back": True}, "claude", "first review")
    assert said["line"] == ("Codex has usage again. This review was begun by Claude Code, which finishes it. "
                            "The next one goes to Codex.")


def test_with_no_reset_time_the_wait_says_that_ae_tries_again():
    said = reviewers.look({"why": "risky", "of": "codex", "waits": True}, "codex", "first review")
    assert said["line"] == ("This is risky work, so only Codex reviews it. Its usage limit is reached. No time was "
                            "given, so ae tries again now and then, and goes on by itself.")


def claude_first_back(bench):
    """Both are out of usage at the review, and Claude is back first."""
    def does(session, text):
        tool = session.id.split("-")[0]
        if bench.work.stage["plan"]["role"] == workflow.REVIEWER:
            session.ends(sessions.LIMIT, "Out.", AT if tool == "claude" else AT + 4000)
        else:
            bench.does(session, text)
    bench.tools.does = does


def test_try_now_with_both_out_tries_the_one_thats_due_first(bench):
    claude_first_back(bench)
    agreed(bench)
    bench.works.try_now(bench.task)
    bench.goes_on()
    assert [tool for tool, _ in reviews(bench)] == ["codex", "claude", "claude"]
    assert review_words(bench)["tries"] == 3


def test_hitting_the_limit_again_and_again_asks_nothing(bench):
    out_of_usage(bench, "codex", until=0)
    agreed(bench, level="risky")
    for _ in range(12):
        bench.now += 3600
        bench.goes_on()
    assert asked(bench) == [] and len(reviews(bench)) == 13
    bench.tools.does, bench.now = bench.does, bench.now + 3600
    bench.goes_on()
    assert asked(bench) == ["merge"]


def test_a_click_from_another_review_or_one_that_doesnt_wait_is_refused(bench):
    out_of_usage(bench, "codex")
    agreed(bench, level="risky")
    stage = bench.work.stage["id"]
    with pytest.raises(AeError, match="No review waits there"):
        bench.works.review_with(bench.task, "claude", "an earlier one")
    bench.tools.does, bench.now = bench.does, AT + 1
    bench.goes_on()
    with pytest.raises(AeError, match="No review waits there"):
        bench.works.review_with(bench.task, "claude", stage)


def test_wait_for_codex_after_you_handed_it_to_claude_waits_for_codex(bench):
    def does(session, text):
        if session.id.startswith("codex"):
            session.ends(sessions.LIMIT, "Out.", AT)
        elif bench.work.stage["plan"]["role"] == workflow.REVIEWER:
            session.ends(sessions.FAILED, "It broke.")
        else:
            bench.does(session, text)
    bench.tools.does = does
    agreed(bench, level="risky")
    bench.works.review_with(bench.task, "claude", bench.work.stage["id"])
    bench.goes_on()
    claude = sum(tool == "claude" for tool, _ in reviews(bench))
    bench.answer("held", "use codex")
    bench.goes_on()
    assert sum(tool == "claude" for tool, _ in reviews(bench)) == claude
    assert review_words(bench)["row"].startswith("First review · waits for Codex")


def test_it_wakes_when_the_first_is_back_while_the_other_reads(bench):
    def does(session, text):
        if session.id.startswith("codex"):
            session.ends(sessions.LIMIT, "Out.", AT)
        elif bench.work.stage["plan"]["role"] == workflow.REVIEWER:
            session._said("bit", "I'm on it.")
        else:
            bench.does(session, text)
    bench.tools.does = does
    bench.propose()
    bench.goes_on()
    bench.answer("work", "yes")
    bench.works.go_on()
    bench.until(lambda: (bench.works.go_on(), bench.work.going and (
        bench.work.going["role"], bench.work.going["tool"]) == (workflow.REVIEWER, "claude"))[1])
    bench.works.go_on()
    assert bench.works._lane(bench.task).ready_at == AT
    bench.now = AT + 1
    bench.works.go_on()
    assert "Codex has usage again" in review_words(bench)["line"]


def test_the_ticket_says_the_other_one_reads_only_once_it_does_and_that_it_found_nothing(bench):
    out_of_usage(bench, "codex")
    agreed(bench)
    said = str(bench.ticket)
    assert said.count("First review by Claude Code, not Codex") == 1
    assert "Second review by Claude Code: nothing to fix." in said
