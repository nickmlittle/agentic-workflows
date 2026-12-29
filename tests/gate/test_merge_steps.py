"""The steps of a merge on the page, after ae was gone in the middle of one and for one that happens by itself."""

import pytest
from outside import on_main
from test_page_rules import NODE
from test_service_progress import steps

from ae.service import checks

pytestmark = [pytest.mark.skipif(not NODE, reason="needs Node"), pytest.mark.night_on_windows, pytest.mark.usefixtures("asks_first")]


def test_ae_killed_while_github_checks_shows_what_was_cut_off_and_then_goes_on(world):
    world.at("merge", "github")
    world.answer("merge", "yes")
    world.ends("before", "pr", "merge")
    world.comes_back()
    was = steps(world)
    assert was["main"][0] == "done" and was["pull request"][0] == "done" and was["github"][0] == "done"
    assert was["merge"][0] == "halfway" and was["tidy"][0] == "waiting"
    world.goes_on()
    world.is_merged_once(world.work.stages[-1]["sha"])


def test_one_that_merges_by_itself_looks_at_main_first_and_never_says_that_it_asks(world, github, asks_first):
    asks_first.clear()
    world.at("agreed", "github")
    seen = []
    github.each_look = [lambda: seen.append(steps(world))]
    github.rollup = [on_main("SUCCESS")]
    really = github._pr_merge
    github._pr_merge = lambda *given: (seen.append(steps(world)), really(*given))[1]
    world.answer("work", "yes")
    world.goes_on()
    assert seen and "yes" not in seen[0] and list(seen[0])[-4:] == ["pull request", "github", "merge", "tidy"]
    assert seen[0]["look at main"][0] == "done"
    # Right before it merges ae looks once more, and that's a step of its own
    assert [(one, how) for one, (how, _) in seen[-1].items()][-5:] == [
        ("pull request", "done"), ("github", "done"), ("look again", "done"), ("merge", "going"), ("tidy", "waiting")]


def moves(world):
    """Someone else's commit onto origin's main."""
    there = world.home / "colleague"
    world.git("clone", "-q", str(world.github.folder), str(there), cwd=world.home)
    world.commit(there, "theirs.txt", "new\n")
    world.git("push", "-q", cwd=there)


def as_main_comes_in(world):
    """What the page says right then."""
    seen, really = [], world.works.merging._get_what_is_new
    world.works.merging._get_what_is_new = lambda *given: (seen.append(steps(world)), really(*given))
    return seen


@pytest.mark.parametrize("how", ["failed", "killed"])
def test_a_second_try_begins_with_steps_of_its_own_and_asks_again_after_main_moved_on(world, github, how):
    world.at("merge", "github")
    github.rollup = [on_main("SUCCESS")]
    world.answer("merge", "yes")
    if how == "failed":
        github.down = "pr create"
        world.goes_on()
        was = steps(world)
        assert was["main"] == ("done", "nothing new on main") and was["pull request"][0] == "failed" and was["merge"][0] == "waiting"
        github.down = ""
    else:
        world.ends("before", "pr", "merge")
        world.comes_back()
    moves(world)
    seen = as_main_comes_in(world)
    if how == "failed":
        world.works.carry_on(world.task)
    world.goes_on()
    assert seen and seen[0]["main"] == ("going", "") and "yes" not in seen[0]  # it isn't promised that they're asked
    assert world.question("merge")


def test_what_ae_never_did_is_not_ticked_if_someone_merged_it_by_hand(world, github):
    world.at("merge", "github")
    world.git("push", "-q", "origin", f"{world.work.sha}:refs/heads/main", cwd=world.repo)
    seen, really = [], world.works.merging.tidy
    world.works.merging.tidy = lambda *given: (seen.append(steps(world)), really(*given))[1]
    world.answer("merge", "yes")
    world.goes_on()
    assert not github.pulls and seen and list(seen[0]) == ["main", "merge", "tidy"]


def test_stopped_before_it_opened_a_pull_request_it_does_not_say_that_it_did(world, github):
    world.at("merge", "github")
    really, calls = world.works.merging._must_be_on, []

    def must(task):
        calls.append(task)
        if len(calls) == 2:
            world.store.hold(task, "Switched off just now.")
            raise checks.Stopped("Switched off just now.")
        return really(task)

    world.works.merging._must_be_on = must
    world.answer("merge", "yes")
    world.works.go_on()
    assert len(calls) == 2 and not github.pulls and steps(world)["pull request"][0] == "waiting"
