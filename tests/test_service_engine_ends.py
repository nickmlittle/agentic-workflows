"""However an agent ends, no stage begins over and over without the owner."""

import pytest
from simulated_work import BUILT
from engine_tools import approved, bench  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401

from ae import sessions

pytestmark = pytest.mark.git


def ends_by_a_limit_that_is_over(bench, session):
    session.ends(sessions.LIMIT, "The limit was over at 6.", 1)
    bench.now += 24 * 60 * 60


def never_hears_the_owner(bench, session):
    """Whatever they say reaches it, and it ends without having done anything since."""
    attempt = bench.at_work.going["id"]
    bench.store.say(bench.store.talk_of(attempt)["id"], "Mind the paint.", f"once for {attempt}")
    session.uses("report", **BUILT)
    session.ends()


@pytest.mark.usefixtures("asks_first")
@pytest.mark.slow
@pytest.mark.parametrize("stage", ["build", "first review", "fix", "changes 1", "repair 1"])
@pytest.mark.parametrize("ends", [
    ends_by_a_limit_that_is_over, never_hears_the_owner,
    lambda bench, session: session.ends("lost", "It's gone."), lambda bench, session: session.crashes(),
    lambda bench, session: session.says("Hm."), lambda bench, session: session.ends(sessions.INTERRUPTED),
    lambda bench, session: bench.reports(session, {**BUILT, "findings": "none"}),
    lambda bench, session: session.ends(sessions.SIGNED_OUT, "Sign in."),
], ids=["limit", "unheard", "lost", "crash", "words", "interrupted", "no use", "signed out"])
def test_no_stage_begins_over_and_over_without_the_owner(approved, repo, commit, stage, ends):  # noqa: F811
    does, began = approved.does, set()  # the attempts, as what the owner says is another turn in the same one
    # A review's limit is never a question: it's tried again each time the limit is over (327).
    waits = stage == "first review" and ends is ends_by_a_limit_that_is_over
    most = 26 if waits else 10  # each of the two reviewers, the first time and after each of the 12 days below

    def then(session, text):
        if approved.at_work.stage["name"] != stage:
            return does(session, text)
        began.add(approved.at_work.going["id"])
        assert len(began) <= most, "it goes on and on"
        approved.asked.append((session, text))
        try:
            if waits:  # `ends` moves the clock a day with each try, which would never let the review wait
                session.ends(sessions.LIMIT, "The limit was over at 6.", 1)
            else:
                ends(approved, session)
        except AssertionError:  # it's told that its report is no use
            session.says("Hm.")

    approved.tools.does = then
    approved.goes_on()
    if stage == "changes 1":
        approved.answer("merge", "first", words="Paint it.")
    if stage == "repair 1":
        commit(repo, "gate.txt", "theirs\n")
        approved.answer("merge", "yes")
    for _ in range(12):  # each time that a limit is over
        approved.now += 24 * 60 * 60
        approved.goes_on()
        tried = len(began)
        approved.goes_on()  # no time has passed
        assert len(began) == tried
    assert began and len(began) <= most and len(approved.open_questions()) == (0 if waits else 1)
    assert not waits or len(began) == most  # it's really tried again, and not left to wait for good
