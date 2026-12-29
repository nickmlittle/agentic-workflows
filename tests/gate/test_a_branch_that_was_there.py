"""ae takes up work that's on a branch already: exactly the commit that the owner said yes to, checked and reviewed like any
other. The branch itself, its commits and its worktree stay as they were."""

import pytest
from simulated_work import AGENTS

from ae.errors import AeError
from ae.rules import workflow
from ae.service import merging

pytestmark = pytest.mark.usefixtures("asks_first")

NAME = "old-gate"


@pytest.fixture
def old(world, git, commit):
    """A branch from before ae, in a worktree of its own, with three commits. Main went on since."""
    folder = world.repo.parent / "by-hand"
    git("worktree", "add", "-q", "-b", NAME, str(folder), "main", cwd=world.repo)
    for number in range(3):
        commit(folder, f"hinge-{number}.txt")
    (folder / "loose.txt").write_text("Not committed\n", encoding="utf-8")
    commit(world.repo, "bell.txt")
    return folder


def tip(world, name=NAME):
    return world.git("rev-parse", name, cwd=world.repo)


def takes_up(world, lands="laptop", **more):
    if lands == "github":
        world.git("push", "-q", "origin", "main", cwd=world.repo)
    world.lands = lands
    world.propose(lands=lands, branch=merging.branch_to_take(world.repo, NAME, "main", lands), **more)
    world.goes_on()
    return world.question("work")


@pytest.mark.parametrize("lands", ["laptop", "github"])
def test_it_is_checked_reviewed_and_merged_after_the_owners_yes_and_nobody_builds_or_merges_it(world, old, lands, ran):
    was, before = tip(world), world.main() if lands == "laptop" else None
    asked = takes_up(world, lands)
    assert asked["question"] == f"Take up the branch old-gate, as it is in commit {was[:12]}, with its 3 commits, for The gate?"
    assert not world.tools.opened
    world.answer("work", "yes")
    world.goes_on()
    assert [one["role"] for one in world.work.attempts] == ["reviewer", "builder", "reviewer"]  # the first found something
    assert world.work.attempts[0]["sha"] == was and ran.commands[0][0] == "make check"
    first = world.asked[0][1]
    assert f"git diff {world.work.task['base']}...{was}" in first and "with its 3 commits" in first
    assert world.git("rev-list", "--count", f"{world.work.task['base']}..{was}", cwd=world.repo) == "3"
    assert "no rebase, no squash" in world.asked[1][1]
    question = world.question("merge")
    assert "It was taken up from the branch old-gate" in question["question"]
    if before:
        assert world.main() == before
    world.answer("merge", "yes")
    world.goes_on()
    world.is_merged_once(question["about"]["sha"])
    assert tip(world) == was and (old / "loose.txt").exists() and world.git("branch", "--show-current", cwd=old) == NAME
    if lands == "laptop":  # with the commits that it had, and no other in their place
        world.git("merge-base", "--is-ancestor", was, "main", cwd=world.repo)


@pytest.mark.parametrize("change, says", [
    (lambda world, old: world.commit(old, "newer.txt"), "one commit further"),
    (lambda world, old: world.git("reset", "-q", "--hard", "HEAD~1", cwd=old), "without that one"),
    (lambda world, old: world.git("branch", "-m", NAME, "other", cwd=world.repo), "isn't there any more"),
], ids=["newer", "taken back", "gone"])
def test_a_branch_that_changed_since_is_said_and_only_what_was_approved_is_ever_taken(world, old, change, says):
    was = tip(world)
    takes_up(world)
    change(world, old)
    world.answer("work", "yes")
    world.goes_on()
    asked = world.question("held")
    assert "The branch old-gate has changed" in asked["question"] and says in asked["question"]
    assert not world.tools.opened and not world.work.task["base"]
    assert [one["id"] for one in asked["options"]] == ["again", "drop"] and was[:12] in asked["options"][0]["detail"]
    world.again()
    world.answer("held", "again")
    world.goes_on()
    assert world.work.attempts[0]["sha"] == was and not (world.folder / "newer.txt").exists()


def test_if_it_changes_once_more_the_owner_hears_of_that_too(world, old):
    takes_up(world)
    world.commit(old, "newer.txt")
    world.answer("work", "yes")
    world.goes_on()
    world.commit(old, "newest.txt")
    world.answer("held", "again")
    world.goes_on()
    assert "2 commits further" in world.question("held")["question"] and not world.tools.opened


def test_the_newer_commits_come_along_once_they_are_approved(world, old):
    takes_up(world)
    world.commit(old, "newer.txt")
    world.answer("work", "yes")
    world.goes_on()
    now = {**world.work.task["agreed"], "branch": merging.branch_to_take(world.repo, NAME, "main", "laptop")}
    world.works.change(world.task, agreed=now)
    world.goes_on()
    assert "4 commits" in world.question("work")["question"] and not world.tools.opened
    world.answer("work", "yes")
    world.goes_on()
    assert world.work.attempts[0]["sha"] == tip(world)


@pytest.mark.parametrize("words", [("worktree", "add"), ("merge", "--ff-only")], ids=" ".join)
def test_ended_as_it_begins_it_comes_back_with_all_of_it(world, old, words, ran):
    was = tip(world)
    takes_up(world, setup="make ready")
    world.answer("work", "yes")
    world.ends("after", *words)
    world.comes_back()
    world.goes_on()
    assert world.work.attempts[0]["sha"] == was and world.question("merge")
    assert [one for one, _ in ran.commands][:2] == ["make ready", "make check"]  # and not once more on what's on the branch


def test_the_setup_never_runs_on_what_is_on_the_branch_as_it_has_the_network(world, old, ran):
    there = []
    ran.does = lambda folder: there.append((folder / "hinge-0.txt").exists())
    takes_up(world, setup="make ready")
    world.answer("work", "yes")
    world.goes_on()
    assert ran.commands[0][0] == "make ready" and there[0] is False and there[1] is True


def test_a_builder_that_rewrote_those_commits_is_not_done(world, old):
    was = tip(world)
    takes_up(world)
    really = world.builds

    def squashes(session, stage):
        if world.work.last["number"] == 1:
            world.git("reset", "-q", "--soft", world.work.task["base"], cwd=session.start.folder)
        elif world.work.last["number"] == 2:
            assert "aren't all there any more" in world.asked[-1][1]
            world.git("reset", "-q", "--hard", was, cwd=session.start.folder)
        really(session, stage)

    world.builds = squashes
    world.answer("work", "yes")
    world.goes_on()
    sha = world.question("merge")["about"]["sha"]
    world.git("merge-base", "--is-ancestor", was, sha, cwd=world.repo)


def test_a_secret_file_in_one_of_its_commits_is_told_before_the_merge(world, old):
    world.commit(old, ".env", "KEY=made up\n")
    world.git("rm", "-q", ".env", cwd=old)
    world.git("commit", "-qm", "Without it", cwd=old)
    takes_up(world)
    world.answer("work", "yes")
    world.goes_on()
    assert ".env may hold a secret" in world.question("merge")["question"]


def test_what_is_agreed_anew_once_it_began_is_built(world, old):
    takes_up(world)
    world.answer("work", "yes")
    world.goes_on()
    agreed = world.work.task["agreed"]
    with pytest.raises(AeError, match="can't go over to another branch"):
        world.works.change(world.task, agreed={**agreed, "branch": {**agreed["branch"], "sha": world.main()}})
    world.works.change(world.task, agreed={**agreed, "what": "The gate shuts, and rings a bell."})
    assert [one["name"] for one in world.work.stages][:2] == ["build", "first review"]
    assert world.question("work")["question"] == "Start this work: The gate?"


def test_another_agent_for_what_is_left_does_not_have_it_built_after_all(world, old):
    takes_up(world)
    world.answer("work", "yes")
    world.goes_on()
    world.works.change(world.task, agents={"builder": AGENTS["builder"], "reviewer": {**AGENTS["reviewer"], "effort": "low"}})
    assert "build" not in [one["name"] for one in world.question("work")["about"]["workflow"]]


def test_after_a_failed_setup_a_branch_with_main_in_it_is_taken_up_in_the_same_worktree(world, old, ran):
    there = []
    ran.does = lambda folder: there.append((folder / "hinge-0.txt").exists())
    ran.why = "It failed."
    takes_up(world, setup="make ready")
    world.answer("work", "yes")
    world.goes_on()
    assert world.question("held") and there == [False]
    ran.why = ""
    world.git("merge", "-q", "--no-edit", "main", cwd=old)
    world.works.change(world.task, agreed={**world.work.task["agreed"], "branch": merging.branch_to_take(world.repo, NAME, "main", "laptop")})
    world.answer("work", "yes")
    world.goes_on()
    assert world.work.attempts[0]["sha"] == tip(world) and there[1] is False
    assert (world.folder / "bell.txt").exists()


def test_a_branch_that_changed_while_the_setup_failed_is_said_too(world, old, ran):
    ran.why = "It failed."
    takes_up(world, setup="make ready")
    world.answer("work", "yes")
    world.goes_on()
    ran.why = ""
    world.commit(old, "newer.txt")
    world.answer("held", "again")
    world.goes_on()
    assert "one commit further" in world.question("held")["question"] and not world.tools.opened


def test_there_has_to_be_something_to_take_up(world, old):
    for name, why in (("gone", "no branch called gone"), ("main~1", "no branch called"), ("main", "nothing to take up")):
        with pytest.raises(AeError, match=why):
            merging.branch_to_take(world.repo, name, "main", "laptop")
    takes_up(world)
    world.git("merge", "-q", "--no-edit", NAME, cwd=world.repo)  # someone merged it by hand meanwhile
    world.answer("work", "yes")
    world.goes_on()
    asked = world.question("held")
    assert "nothing left to take up" in asked["question"] and not world.tools.opened
    assert [one["id"] for one in asked["options"]] == ["again", "drop"]  # another tool wouldn't change that


def test_what_is_agreed_says_which_branch_or_nothing():
    agreed = {"what": "x", "right": ["y"], "checks": "", "repo": "shop", "into": "main", "lands": "laptop"}
    its = {"name": NAME, "sha": "a" * 40, "commits": 1}
    assert not workflow.why_not_agreed({**agreed, "branch": its})
    for wrong in (None, {}, {**its, "sha": "a" * 7}, {**its, "commits": 0}, {**its, "name": " "}):
        assert "which branch" in workflow.why_not_agreed({**agreed, "branch": wrong})
    assert "not both" in workflow.why_not_agreed({**agreed, "branch": its, "design": {"set": "x"}})
