"""A project's checks are tried once, with real git, and nothing of the owner's is touched by it."""

import os
import shutil
import time

import patience
import pytest
from outside import commit, ran  # noqa: F401
from trying_tools import OFFER, beside, desk, left_by_a_kill, tries, waits  # noqa: F401

from ae.errors import AeError
from ae.service.merging import Merging
from ae.service.trying import Trials

pytestmark = pytest.mark.git


def test_a_setup_that_fails_is_said_as_that_and_the_checks_do_not_run(desk, ran):  # noqa: F811
    ran.why = "It ended with 1."
    _, how = tries(desk, setup="make ready")
    assert (how["state"], how["step"]) == ("failed", "setup") and "`make ready`" in how["why"]
    assert [one for one, _ in ran.commands] == ["make ready"]


def test_with_nothing_to_run_nothing_is_tried(desk, repo, ran):  # noqa: F811
    asked = desk.store.offer(desk.chat, {**OFFER, "checks": ""})["id"]
    desk.store.answer(asked, ["yes"])
    desk.trials.begin(asked)
    assert not desk.trials._going and not ran.commands and not desk.over


def test_one_that_ae_was_killed_in_is_cleared_away(desk, repo, git, ran):  # noqa: F811
    left_by_a_kill(git, repo)
    (beside(repo) / "half.txt").write_text("x")
    _, how = tries(desk)
    assert how["state"] == "passed" and not beside(repo).exists()
    assert "trying" not in git("worktree", "list", cwd=repo)


@pytest.mark.parametrize("gone", [["HEAD"], ["HEAD", "commondir"], ["HEAD", "commondir", "gitdir"]])
@pytest.mark.parametrize("folder", ["whole", "empty", "none"])
def test_however_far_git_had_come_with_it(gone, folder, desk, repo, git, ran):  # noqa: F811
    own = left_by_a_kill(git, repo)
    for name in gone:
        (own / name).unlink()
    if folder != "whole":
        shutil.rmtree(beside(repo))
    if folder == "empty":
        beside(repo).mkdir()
    _, how = tries(desk)
    assert how["state"] == "passed" and not beside(repo).exists() and not own.exists()


def test_what_a_killed_ae_left_goes_at_the_next_start_also_where_work_is_off(desk, repo, git, ran):  # noqa: F811
    other = repo.with_name("pond-trying-checks")
    left_by_a_kill(git, repo)
    git("worktree", "add", "--detach", "--lock", "--reason", "Mine", str(other), cwd=repo)
    again = Trials(desk.store, Merging(desk.store, lambda task: None), desk.over.append)
    again.join()
    assert not beside(repo).exists() and other.exists() and (repo / ".git").is_dir()


def test_a_worktree_that_the_owner_moved_is_still_known_to_git(desk, repo, home, git, ran):  # noqa: F811
    git("worktree", "add", "-b", "moved", str(home / "there"), cwd=repo)
    os.rename(home / "there", home / "elsewhere")
    tries(desk)
    assert "there" in git("worktree", "list", cwd=repo)


def test_checks_that_failed_are_not_tried_again_once_it_is_off(desk, ran):  # noqa: F811
    ran.why = "It ended with 1."
    asked, how = tries(desk)
    assert how["state"] == "failed"
    desk.store.switch_off(desk.store.project_of(desk.chat)["id"])
    ran.commands.clear()
    with pytest.raises(AeError, match="no checks there"):
        desk.trials.again(asked)
    desk.trials.join()
    assert not ran.commands and desk.store.decision(asked)["outcome"]["try"]["state"] == "failed"


def test_whoever_stops_one_does_not_wait_for_another_projects(desk, repo, home, ran):  # noqa: F811
    begun, go = waits(ran)
    first = desk.store.offer(desk.chat, OFFER)["id"]
    desk.store.answer(first, ["yes"])
    desk.trials.begin(first)
    assert patience.comes(begun)
    other = desk.store.make_project("Shed", [str(repo)])["conversation"]["id"]
    second = desk.store.offer(other, OFFER)["id"]
    desk.store.answer(second, ["yes"])
    desk.trials.begin(second)
    began = time.monotonic()
    desk.store.switch_off(desk.store.project_of(other)["id"])
    desk.trials.stop(desk.store.project_of(other)["id"])
    assert time.monotonic() - began < 5 and list(desk.trials._going) == [first]
    go.set()


def test_none_begins_while_all_work_is_held_also_when_ae_starts_again(desk, ran):  # noqa: F811
    desk.store.stop_all()
    asked = desk.store.offer(desk.chat, OFFER)["id"]
    desk.store.answer(asked, ["yes"])
    desk.trials.begin(asked)
    again = Trials(desk.store, Merging(desk.store, lambda task: None), desk.over.append)
    again.join()
    assert not desk.trials.running() and not again.running() and not ran.commands
    desk.store.stop_all(False)
    again.go_on()
    again.join()
    assert desk.store.decision(asked)["outcome"]["try"]["state"] == "passed"


def test_one_that_waited_for_its_turn_does_not_begin_once_all_work_is_held(desk, repo, ran):  # noqa: F811
    begun, go = waits(ran)
    first = desk.store.offer(desk.chat, OFFER)["id"]
    desk.store.answer(first, ["yes"])
    desk.trials.begin(first)
    assert patience.comes(begun)
    other = desk.store.make_project("Shed", [str(repo)])["conversation"]["id"]
    second = desk.store.offer(other, OFFER)["id"]
    desk.store.answer(second, ["yes"])
    desk.trials.begin(second)
    desk.store.stop_all()
    go.set()
    desk.trials.join()
    assert desk.store.decision(first)["outcome"]["try"]["state"] == "passed"
    assert len(ran.commands) == 1 and not desk.trials.running()
    desk.store.stop_all(False)
    desk.trials.go_on()
    desk.trials.join()
    assert desk.store.decision(second)["outcome"]["try"]["state"] == "passed"

