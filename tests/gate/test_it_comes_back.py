"""ae is ended in the middle of something, and started again. Nothing is lost, and nothing is done twice.

These are the moments at which something outside of ae's own records changes: git's or GitHub's. Every moment there is
gets its turn at night, in `test_service_engine_killed.py`. That the records themselves are never half written is in
`test_service_store.py`.
"""

import pytest

from ae.rules import workflow

pytestmark = pytest.mark.usefixtures("asks_first")


def all_the_way(world):
    """The owner says yes to whatever is asked. Nothing else than the usual two may be."""
    asked = []
    for _ in range(6):
        world.goes_on()
        for one in world.open_questions():
            asked.append(one["kind"])
            sha = one["about"].get("sha")
            world.answer(one["kind"], "yes")
        if not world.open_questions() and world.work.task["state"] == "done":
            break
    assert set(asked) <= {"work", "merge"} and len(asked) <= 2, workflow.next_step(world.work)
    return sha if asked else None


def each_was_done_once(world):
    assert world.stages() == [("build", "done"), ("first review", "done"), ("fix", "done"), ("second review", "done"),
                              ("final fixes", "skipped"), ("done", "done")]
    finished = [one for one in world.work.attempts if one["state"] == "finished" and one["role"] != "ae"]
    assert [one["role"] for one in finished] == ["builder", "reviewer", "builder", "reviewer"]
    reviewed = [set(one["sessions"]) for one in finished if one["role"] == "reviewer"]
    built = {id for one in world.work.attempts if one["role"] == "builder" for id in one["sessions"]}
    assert all(reviewed) and not reviewed[0] & reviewed[1] and not set.union(*reviewed) & built


@pytest.mark.parametrize("when", ["before", "after"])
def test_as_it_makes_the_worktree(world, when):
    world.at("agreed")
    world.answer("work", "yes")
    world.ends(when, "worktree", "add")
    world.comes_back()
    sha = all_the_way(world)
    world.is_merged_once(sha)
    each_was_done_once(world)


def test_as_an_agent_has_committed_and_not_said_so(world, git):
    world.at("agreed")
    world.answer("work", "yes")
    does, world.tools.does = world.tools.does, lambda session, text: None
    session = world.begins()
    theirs = world.commit(session.start.folder, "half.txt")
    (session.start.folder / "more.txt").write_text("not committed\n")
    world.is_kept_as_it_is()
    world.comes_back()
    assert (world.folder / "more.txt").read_text() == "not committed\n"
    world.tools.does = lambda session, text: ((session.start.folder / "more.txt").unlink(missing_ok=True), does(session, text))
    sha = all_the_way(world)
    world.is_merged_once(sha)
    each_was_done_once(world)
    assert git("merge-base", "--is-ancestor", theirs, "main", cwd=world.repo) == ""


def test_as_the_checks_run(world, ran):
    world.at("agreed")
    world.answer("work", "yes")
    ran.does = lambda folder: (world.is_kept_as_it_is(), setattr(ran, "does", lambda folder: None))
    world.goes_on()
    world.comes_back()
    assert not [one for one in world.work.evidence if one["kind"] == "checks"]
    sha = all_the_way(world)
    world.is_merged_once(sha)
    each_was_done_once(world)
    assert [one["sha"] for one in world.work.evidence if one["kind"] == "checks" and one["passed"]][-1] == sha


@pytest.mark.parametrize("lands, when, words", [
    ("laptop", "before", ["--ff-only"]), ("laptop", "after", ["--ff-only"]), ("laptop", "after", ["worktree", "remove"]),
    ("laptop", "after", ["branch", "-D"]), ("github", "after", ["push"]), ("github", "after", ["pr", "create"]),
    ("github", "before", ["pr", "merge"]), ("github", "after", ["pr", "merge"]), ("github", "after", ["worktree", "remove"]),
], ids=lambda value: value if isinstance(value, str) else " ".join(value))
def test_as_it_merges_and_clears_up(world, lands, when, words):
    world.at("merge", lands)
    sha = world.question("merge")["about"]["sha"]
    world.answer("merge", "yes")
    world.ends(when, *words)
    world.comes_back()
    assert all_the_way(world) is None  # they said yes once, and that still counts
    world.is_merged_once(sha)
    each_was_done_once(world)


def test_with_a_new_main_that_was_only_just_brought_in(world):
    world.at("merge")
    theirs = world.commit(world.repo, "new.txt")
    world.answer("merge", "yes")
    world.ends("after", "commit-tree")
    world.comes_back()
    sha = all_the_way(world)
    world.is_merged_once(sha)
    assert world.git("merge-base", "--is-ancestor", theirs, sha, cwd=world.repo) == ""


def test_closed_and_opened_again_it_asks_the_same_and_does_nothing_by_itself(world):
    world.at("merge")
    asked, before, opened = world.question("merge"), world.main(), len(world.tools.opened)
    for _ in range(2):
        world.again()
        world.goes_on()
    assert world.question("merge") == asked and world.main() == before and len(world.tools.opened) == opened
