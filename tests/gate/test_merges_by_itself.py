"""While the owner lets her rip, approved work merges by itself: only if all of it is surely fine, and never as their own answer."""

import pytest
from outside import on_main
from simulated_work import MUST
from test_page_rules import NODE, RULES, js

from ae.rules import decisions, workflow
from ae.service import merging
from ae.service.work import MAIN_AGAIN

pytestmark = pytest.mark.night_on_windows
LANDS = pytest.mark.parametrize("lands", ["laptop", "github"])


def rips(world, on=True):
    world.store.let_rip(world.store.state()["projects"][0]["id"], on, *[one["id"] for one in world.store.state()["rips"]])
    world.works.wake()


def goes(world):
    world.goes_on()
    world.again()  # nothing of it is only in memory
    world.goes_on()


def merges_asked(world):
    return [one for one in world.work.decisions if one["kind"] == "merge" and one["state"] == "answered"]


@LANDS
def test_it_merges_once_and_is_kept_as_that_and_not_as_the_owners_answer(world, lands):
    world.at("agreed", lands)
    rips(world)
    world.answer("work", "yes")
    world.goes_on()
    sha = world.work.stages[-1]["sha"]
    world.is_merged_once(sha)
    assert not merges_asked(world)
    press = world.store.state()["rips"][0]["id"]
    assert world.work.attempts[-1]["said"]["by_itself"] == press
    assert workflow.merged_by_itself(world.work)
    checked = world.work.seen("checks", sha=sha)
    assert checked["passed"] and sum("review" in one["plan"]["shows"] for one in world.work.stages) >= 2
    rips(world, False)
    assert workflow.merged_by_itself(world.work)  # what happened stays so


def test_after_one_review_with_nothing_to_fix_it_merges_and_says_why_there_was_no_second(world):
    world.finds = [[], []]
    world.propose(sensitive=False)
    rips(world)
    world.goes_on()
    world.answer("work", "yes")
    world.goes_on()
    world.is_merged_once(world.work.stages[-1]["sha"])
    assert workflow.merged_by_itself(world.work) and not merges_asked(world)
    assert [one["state"] for one in world.work.stages] == ["done", "done", "skipped", "skipped", "skipped", "done"]
    assert world.work.stages[3]["why"] == workflow.LEFT_OUT and not world.work.stages[3]["skipped_by"]


@LANDS
def test_without_it_the_owner_is_asked_as_before(world, lands):
    world.at("merge", lands)
    before = world.main()
    goes(world)
    assert world.question("merge") and world.main() == before
    world.answer("merge", "yes")
    world.goes_on()
    assert not workflow.merged_by_itself(world.work) and "by_itself" not in world.work.attempts[-1]["said"]


def test_the_yes_to_the_work_is_still_the_owners(world):
    world.at("agreed")
    rips(world)
    goes(world)
    assert world.question("work") and not world.work.attempts


@LANDS
def test_what_waited_for_the_owner_before_it_was_on_still_does(world, lands):
    world.at("merge", lands)
    before, asked = world.main(), world.question("merge")["id"]
    rips(world)
    goes(world)
    assert world.main() == before and world.question("merge")["id"] == asked
    world.answer("merge", "yes")
    world.goes_on()
    assert world.work.task["state"] == "done" and not workflow.merged_by_itself(world.work)  # it's their own yes


def ready(world, lands="laptop"):
    """With it on, just before it would merge by itself. The last review is still to come."""
    world.at("agreed", lands)
    rips(world)
    really = world.reviews

    def reviews(session, stage):
        if stage == "second review":
            world.last_review = True
        really(session, stage)

    world.reviews = reviews
    return world


@LANDS
def test_turned_off_before_the_merge_begins_it_asks(world, lands):
    world.at("agreed", lands)
    rips(world)
    before, really, off = world.main(), world.reviews, []

    def reviews(session, stage):
        if stage == "second review":  # nothing is between that and the merge
            rips(world, False)
            off.append(stage)
        really(session, stage)

    world.reviews = reviews
    world.answer("work", "yes")
    goes(world)
    assert off and world.question("merge") and world.main() == before


def test_turned_off_just_before_it_begins_it_asks_and_nothing_is_in_the_way(world):
    world.at("agreed")
    rips(world)
    really, before = world.works.merging.merge, world.main()

    def merge(task, *more):
        world.works.merging.merge = really
        rips(world, False)
        return really(task, *more)

    world.works.merging.merge = merge
    world.answer("work", "yes")
    world.goes_on()
    assert world.main() == before and [one["kind"] for one in world.open_questions()] == ["merge"]


def test_turned_off_while_a_reviewer_is_got_ready_that_one_has_no_network(world):
    world.at("agreed")
    rips(world)
    really = world.works.merging.copy

    def copy(task):
        rips(world, False)
        return really(task)

    world.works.merging.copy = copy
    world.answer("work", "yes")
    world.goes_on()
    assert [one.start.limits.sandbox.network for one in world.tools.opened][:2] == [True, False]


def test_turned_off_while_github_checks_the_merge_stops(world, github):
    """It's looked at again right before what can't be taken back."""
    ready(world, "github")
    before = world.main()
    github.each_look = [lambda: None, lambda: rips(world, False)]
    world.answer("work", "yes")
    goes(world)
    assert world.main() == before and github.merges == 0 and world.question("merge")


def holds(world, why=""):
    before = world.main()
    rips(world)
    goes(world)
    assert world.main() == before and world.question("merge")
    assert why in workflow.why_not_by_itself(rest(world.work))


def rest(work):
    from dataclasses import replace
    return replace(work, decisions=[one for one in work.decisions if one["kind"] != "merge" or one["state"] != "open"])


# What isn't surely fine is the owner's.


def test_after_the_owner_said_no_or_wanted_something_else_they_are_asked_again(world):
    world.at("merge")
    world.answer("merge", "first", words="Paint it green")
    holds(world, "wanted something else")


def test_after_a_no_nothing_merges_and_nothing_is_asked(world):
    world.at("merge")
    before = world.main()
    world.answer("merge", "no")
    rips(world)
    goes(world)
    assert world.main() == before and world.work.task["state"] != "done"


def test_something_that_must_be_fixed_and_was_left_holds_it(world):
    world.at("agreed")
    world.finds = [[MUST], []]
    really = world.builds
    world.builds = lambda session, stage, **more: really(session, stage, answers=[
        {"finding": str(number), "state": "left", "came": "I'd rather not."} for number, _ in enumerate(world.at_work.to_answer, 1)])
    world.answer("work", "yes")
    holds(world, "must be fixed")


def test_without_checks_it_asks(world):
    world.propose(checks="")
    world.goes_on()
    world.answer("work", "yes")
    holds(world, "no checks")


def test_a_file_that_may_hold_a_secret_holds_it(world):
    world.at("agreed")
    really = world.builds

    def builds(session, stage, **more):
        if stage == "build":
            world.commit(session.start.folder, "server.pem", "made up\n")
        really(session, stage, **more)
    world.builds = builds
    world.answer("work", "yes")
    holds(world, "secret")


def test_what_no_agent_heard_holds_it(world):
    ready(world)
    before = world.main()
    really = world.works._in_the_way
    world.works._in_the_way = lambda *given: (setattr(world.works, "_not_heard", lambda work: ([{"text": "Wait, not like that"}], [])), really(*given))[1]
    world.answer("work", "yes")
    world.goes_on()
    assert world.main() == before and "Wait, not like that" in world.question("merge")["question"]


def test_checks_that_fail_never_merge(world, ran):
    world.at("agreed")
    ran.why = "It failed."
    before = world.main()
    rips(world)
    world.answer("work", "yes")
    goes(world)
    assert world.main() == before and world.work.task["state"] != "done"


# Last changes that no reviewer saw.


def test_last_changes_get_one_more_look_and_then_it_merges(world):
    world.at("agreed")
    world.finds = [[MUST], [MUST], []]
    rips(world)
    world.answer("work", "yes")
    world.goes_on()
    stages = [one["name"] for one in world.work.stages]
    assert stages == ["build", "first review", "fix", "second review", "final fixes", "look 3", "fixes 3", "done"]
    seen = world.work.stages[3]["sha"]
    (asked,) = [text for _, text in world.asked if f"git diff {seen} " in text]
    assert "report it again" in asked and world.work.findings[-1]["text"] in asked
    world.is_merged_once(world.work.stages[-1]["sha"])


def test_after_two_more_looks_that_found_something_the_owner_is_asked(world):
    world.at("agreed")
    world.finds = [[MUST]] * 9
    world.answer("work", "yes")
    holds(world, "Nobody reviewed")
    assert sum("review" in one["plan"]["shows"] for one in world.work.stages) == 4


def test_what_is_new_on_main_comes_in_and_is_checked_first(world, github, git, origin):
    ready(world, "github")
    world.answer("work", "yes")
    world.begins()
    colleague = world.home / "colleague"
    git("clone", "-q", str(origin), str(colleague), cwd=world.home)
    world.commit(colleague, "other.txt", "new\n")
    git("push", "-q", cwd=colleague)
    world.goes_on()
    sha = world.work.stages[-1]["sha"]
    assert world.work.seen("main")["sha"] == sha and world.work.seen("checks", sha=sha)["passed"]
    world.is_merged_once(sha)


# A broken main.


@pytest.fixture
def workflows(world, git):
    """What the project has on GitHub: one that runs for pull requests too, and one that doesn't."""
    def there():
        for name, on in {"checks.yml": "on:\n  pull_request:\n  push:\n", "night.yml": "on:\n  schedule:\n    - cron: 1\n", "odd.yml": "jobs:\n"}.items():
            file = world.repo / ".github" / "workflows" / name
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(on, encoding="utf-8")
        git("add", "-A", cwd=world.repo)
        git("commit", "-m", "Checks", cwd=world.repo)
        git("push", "-q", "origin", "main", cwd=world.repo)
    return there


RED, FINE, GOING, CUT = "FAILURE", "SUCCESS", None, "CANCELLED"


def namesake(conclusion, **more):
    """From another file than `checks.yml`, in which the workflow and its job have the same names. It began later."""
    return {**on_main(conclusion, "odd.yml"), "startedAt": "2026-01-01T11:00:00Z", "completedAt": "2026-01-01T11:05:00Z" if conclusion else None,
            "checkSuite": {"workflowRun": {"workflow": {"name": "checks", "resourcePath": "/a/odd.yml"}}}, **more}


@pytest.mark.parametrize("main, broken", [
    ([[on_main(RED), namesake(FINE)]], "main is broken"), ([[namesake(FINE), on_main(RED)]], "main is broken"),
    ([[on_main(FINE), namesake(RED)]], "main is broken"), ([[on_main(FINE), namesake(FINE)]], ""),
    ([[on_main(FINE), namesake(GOING)]], "can't tell"), ([[on_main(FINE), namesake(GOING)], [namesake(FINE)]], ""),
])
def test_workflows_with_the_same_names_are_told_apart_by_their_file(world, workflows, github, main, broken):
    world.at("merge", "github")
    workflows()
    github.main = main
    now = world.works.merging.how_main_is(world.task).broken
    assert broken in now and bool(now) is bool(broken)


@pytest.mark.parametrize("main, sure", [
    ([[on_main(GOING)]], False), ([[on_main(CUT)]], False), ([[on_main(GOING)], [on_main(CUT)]], False),
    ([[on_main(FINE, "odd.yml", "Other"), on_main(GOING)]], False), ([[on_main(FINE, name="Lint"), on_main(GOING)]], False),
    ([[{"__typename": "StatusContext", "context": "x", "state": "PENDING"}]], False),
    ([[on_main(GOING)], [on_main(FINE)]], True), ([[on_main(GOING, name="New")], [on_main(FINE)]], True),
    ([[on_main(GOING), on_main(FINE, name="Lint")], [on_main(FINE), on_main(CUT, name="Lint")]], True), ([[on_main(GOING, "night.yml"), on_main(FINE)]], True),
], ids=["going", "cut off", "neither came to anything", "another workflow is fine", "another job is fine", "another service",
        "it was fine before", "a new job", "each came to something", "the night"])
def test_without_any_result_there_ae_cannot_tell(world, workflows, github, main, sure):
    world.at("merge", "github")
    workflows()
    github.main = main
    now = world.works.merging.how_main_is(world.task)
    assert ("can't tell whether main is broken" in now.broken) is not sure and bool(now.broken) is not sure


def test_with_more_checks_than_ae_looks_through_it_cannot_tell(world, github):
    world.at("merge", "github")
    github.main, github.main_has_more = [[on_main(FINE)]], True
    assert "can't tell whether main is broken. It has more checks" in world.works.merging.how_main_is(world.task).broken


@pytest.mark.parametrize("main, broken", [
    ([[on_main(RED)]], True), ([[on_main(FINE)]], False), ([], False), ([[]], False), ([[on_main(GOING)], [on_main(RED)]], True),
    ([[on_main(GOING)], [on_main(FINE)], [on_main(RED)]], False), ([[on_main(FINE)], [on_main(RED)]], False),
    ([[on_main(CUT)], [on_main(RED)]], True), ([[on_main(CUT)], [on_main(FINE)]], False),
    ([[on_main(RED, "night.yml")]], False), ([[on_main(RED, "night.yml"), on_main(FINE)]], False), ([[on_main(RED, "night.yml"), on_main(RED)]], True),
    ([[on_main(RED, "odd.yml")]], True), ([[on_main(RED, "gone.yml")]], True), ([[{"__typename": "StatusContext", "context": "x", "state": "FAILURE"}]], True),
    ([[on_main(FINE), on_main(RED, name="Lint")]], True), ([[on_main(FINE, "other.yml", "Other")], [on_main(RED)]], True),
    ([[on_main(FINE, "other.yml", "Other")], [on_main(FINE)], [on_main(RED)]], False), ([[on_main(FINE, name="New")], [on_main(RED, name="Old")]], False),
    ([[on_main(FINE)], [{**on_main(RED, "odd.yml"), "checkSuite": {"workflowRun": {"workflow": {"name": "checks", "resourcePath": "/a/odd.yml"}}}}]], True),
], ids=["red", "green", "no commits", "no checks", "going after red", "going after green", "mended", "cut off after red", "cut off after green",
        "the night", "the night, and green", "both red", "nobody can tell", "no such file", "another service", "one of two", "red, and it didn't run since", "mended, and it didn't run since", "that job is gone", "another file with the same names"])
def test_main_is_broken_if_what_also_runs_for_pull_requests_failed_there(world, workflows, github, main, broken):
    world.at("merge", "github")
    workflows()
    github.main = main
    now = world.works.merging.how_main_is(world.task)
    assert bool(now.broken) is broken
    assert bool(now.red) is any(one.get("name") and one["checkSuite"]["workflowRun"]["workflow"]["name"] == "night" for each in main for one in each)


def test_nothing_merges_by_itself_while_main_is_broken_and_it_goes_on_once_that_is_mended(world, workflows, github):
    ready(world, "github")
    github.main, github.rollup = [[on_main(RED)]], [on_main(FINE)]
    before = world.main()
    world.answer("work", "yes")
    goes(world)
    asked = world.question("merge")
    assert world.main() == before and "main is broken" in asked["question"]
    github.main = [[on_main(FINE)]]
    world.goes_on()
    assert world.main() == before or world.work.task["state"] == "done"
    world.now += MAIN_AGAIN + 1
    world.goes_on()
    world.is_merged_once(world.work.stages[-1]["sha"])
    assert not merges_asked(world)


@pytest.mark.skipif(not NODE, reason="needs Node")
@pytest.mark.parametrize("how, broke", [("red", True), ("no result", False), ("too many", False), ("no network", False)])
def test_the_page_knows_the_words_of_the_question_that_ae_really_asks(world, github, how, broke):
    """The merge question shows them, and the alert that the tests on main broke goes by them."""
    ready(world, "github")
    github.main = [[on_main({"red": RED, "no result": GOING}.get(how, FINE))]]
    github.main_has_more, github.down = how == "too many", "api graphql" if how == "no network" else ""
    world.answer("work", "yes")
    world.goes_on()
    asked = world.question("merge")
    got = js("await (async () => { const a = await import(alerts), w = await import(work); return [a.mainBroke(one), w.redIn(one.question)]; })()",
             one={"kind": asked["kind"], "question": asked["question"]}, alerts=RULES.with_name("alert-rules.js").as_uri(),
             work=RULES.with_name("work-rules.js").as_uri())
    assert got[0] is broke and got[1].startswith("main is broken: " if broke else "ae can't tell whether main is broken. ")
    assert asked["question"].endswith(got[1])


def test_main_that_breaks_while_github_checks_holds_it_too(world, github):
    ready(world, "github")
    before = world.main()
    github.each_look = [lambda: setattr(github, "main", [[on_main(RED)]])]
    world.answer("work", "yes")
    goes(world)
    assert world.main() == before and "main is broken" in world.question("merge")["question"]


@pytest.mark.parametrize("when", ["from the start", "at the last moment"])
def test_if_github_cannot_say_how_main_is_nothing_merges_until_it_can(world, github, when):
    ready(world, "github")
    before = world.main()
    if when == "from the start":
        github.down = "api graphql"
    else:
        github.each_look = [lambda: setattr(github, "down", "api graphql")]
    world.answer("work", "yes")
    goes(world)
    assert world.main() == before and "can't tell" in world.question("merge")["question"] and not world.work.task["held"]
    github.down = ""
    world.now += MAIN_AGAIN + 1
    world.goes_on()
    world.is_merged_once(world.work.stages[-1]["sha"])


def test_it_waits_for_somebody_elses_review_looks_again_and_merges_once_it_is_there(world, github):
    ready(world, "github")
    before = world.main()
    github.each_look = [lambda: [one.update(reviewDecision="REVIEW_REQUIRED") for one in github.pulls.values()]]
    world.answer("work", "yes")
    goes(world)
    assert world.main() == before and not world.work.task["held"] and not world.open_questions()
    assert "review" in world.work.task["turn"]["words"]
    tries = len(world.work.attempts)
    world.goes_on()
    assert len(world.work.attempts) == tries  # it doesn't ask GitHub over and over
    for one in github.pulls.values():
        one.update(reviewDecision="APPROVED")
    world.now += MAIN_AGAIN + 1
    world.goes_on()
    world.is_merged_once(world.work.stages[-1]["sha"])


def test_an_answer_that_comes_while_ae_looks_at_main_counts(world, github):
    ready(world, "github")
    github.main = [[on_main(RED)]]
    world.answer("work", "yes")
    world.goes_on()
    asked, really = world.question("merge")["id"], world.works._in_the_way

    def meanwhile(lane, work):
        world.store.answer(asked, ["first"], "Paint it green")
        world.works._in_the_way = really
        return "main is broken in another way.", ()

    world.works._in_the_way = meanwhile
    world.now += MAIN_AGAIN + 1
    world.goes_on()
    assert world.store.decision(asked)["state"] == "answered"
    assert [one["name"] for one in world.work.stages if one["name"].startswith("changes")] == ["changes 1"]


def test_stopped_by_the_owner_at_the_last_moment_it_stops(world, github, monkeypatch):
    ready(world, "github")
    before, really = world.main(), merging._how_main_is
    looks = []

    def how(*given):
        looks.append(given)
        if len(looks) == 2:  # right before the merge
            world.store.hold(world.task, "You stopped it.")
        return really(*given)

    monkeypatch.setattr(merging, "_how_main_is", how)
    world.answer("work", "yes")
    world.goes_on()
    assert len(looks) == 2 and world.main() == before and github.merges == 0


def test_turned_off_while_a_last_look_is_got_ready_it_asks(world):
    ready(world)
    world.finds = [[MUST], [MUST], []]
    really = world.works.merging.catch_up

    def catch_up(task):
        if world.work.stage["name"] == "done":
            rips(world, False)
        return really(task)

    world.works.merging.catch_up = catch_up
    world.answer("work", "yes")
    world.goes_on()
    assert [one["kind"] for one in world.open_questions()] == ["merge"] and not world.work.task["held"]


def test_a_red_night_is_told_with_the_merge_and_holds_nothing_up(world, workflows, github):
    world.at("agreed", "github")
    workflows()
    github.main, github.rollup = [[on_main(RED, "night.yml"), on_main(FINE)]], [on_main(FINE)]
    rips(world)
    world.answer("work", "yes")
    world.goes_on()
    assert world.work.task["state"] == "done" and world.work.attempts[-1]["said"]["red"] == ["night / Tests"]


# The network.


def test_who_works_there_may_use_the_network_from_the_next_one_on(world, ran):
    world.at("agreed")
    world.answer("work", "yes")
    first = world.begins()
    assert not first.start.limits.sandbox.network
    rips(world)
    world.goes_on()
    later = [one for one in world.tools.opened if one is not first]
    assert later and all(one.start.limits.sandbox.network for one in later) and ran.networks[-1]
    assert not first.start.limits.sandbox.network
    rips(world, False)
    assert not workflow.may_use_network(world.work)


def test_nothing_of_this_makes_a_decision_that_counts_as_a_merge(world):
    world.at("agreed")
    rips(world)
    world.answer("work", "yes")
    world.goes_on()
    kinds = {(one["kind"], one["state"]) for one in world.work.decisions}
    assert ("merge", "answered") not in kinds and decisions.RIPS not in {one for one, _ in kinds}
