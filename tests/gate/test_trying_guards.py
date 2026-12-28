"""The try of a project's checks before any work: it leaves the owner's things alone, and a failure counts."""

import shutil
import sys
import threading

import patience
import pytest
from outside import commit, ran  # noqa: F401
from trying_tools import OFFER, beside, desk, left_by_a_kill, tries, waits  # noqa: F401

from ae.errors import AeError
from ae.service import trying

pytestmark = pytest.mark.night_on_windows


def test_it_runs_on_main_in_a_folder_of_its_own_that_is_gone_afterwards(desk, repo, git, ran):  # noqa: F811
    (repo / "loose.txt").write_text("the owner's")
    seen = []
    ran.does = lambda folder: seen.append((folder.name, sorted(one.name for one in folder.iterdir())))
    asked, how = tries(desk, setup="make ready", network=False)
    assert how["state"] == "passed" and how["sha"] == git("rev-parse", "main", cwd=repo).strip()
    assert [one for one, _ in ran.commands] == ["make ready", "make check"] and ran.networks == [True, False]
    assert {name for name, _ in seen} == {"shop-trying-checks"} and all("loose.txt" not in files for _, files in seen)
    assert not beside(repo).exists() and "trying" not in git("worktree", "list", cwd=repo)
    assert "trying" not in git("branch", "--list", cwd=repo) and (repo / "loose.txt").read_text() == "the owner's"
    assert [one["id"] for one in desk.over] == [asked]


@pytest.mark.parametrize("does, why", [
    (lambda folder: (folder / "left.txt").write_text("x"), "left files that git doesn't ignore"),
    (lambda folder: (_ for _ in ()).throw(AeError("There's no make here.")), "no make here"),
])
def test_what_would_fail_at_work_fails_here(desk, repo, ran, does, why):  # noqa: F811
    ran.does = does
    _, how = tries(desk)
    assert how["state"] == "failed" and why in how["why"] and not beside(repo).exists()


def test_an_env_file_of_the_owner_never_gets_there(desk, repo, ran):  # noqa: F811
    (repo / ".env").write_text("KEY=made-up")
    seen = []
    ran.does = lambda folder: seen.append((folder / ".env").exists())
    tries(desk)
    assert seen == [False]


def test_a_folder_in_the_way_that_is_not_aes_stays(desk, repo, ran):  # noqa: F811
    beside(repo).mkdir()
    (beside(repo) / "mine.txt").write_text("the owner's")
    _, how = tries(desk)
    assert how["state"] == "failed" and "ae didn't make it" in how["why"]
    assert (beside(repo) / "mine.txt").read_text() == "the owner's" and not ran.commands


def test_a_worktree_of_the_owner_with_that_name_stays_too(desk, repo, git, ran):  # noqa: F811
    git("worktree", "add", "-b", "trying-checks", str(beside(repo)), cwd=repo)
    _, how = tries(desk)
    assert how["state"] == "failed" and beside(repo).exists() and not ran.commands


def test_a_folder_that_the_owner_put_in_its_place_stays(desk, repo, git, ran):  # noqa: F811
    left_by_a_kill(git, repo)
    shutil.rmtree(beside(repo))
    beside(repo).mkdir()
    (beside(repo) / "mine.txt").write_text("the owner's")
    assert tries(desk)[1]["state"] == "failed" and (beside(repo) / "mine.txt").exists()


def test_what_the_owner_puts_there_as_it_is_cleared_stays(desk, repo, git, monkeypatch):
    left_by_a_kill(git, repo)
    shutil.rmtree(beside(repo))
    beside(repo).mkdir()

    def meanwhile(tree):
        (beside(repo) / "mine.txt").write_text("the owner's")
        raise AeError("git can't remove it.")

    monkeypatch.setattr(desk.trials, "_remove", meanwhile)
    with pytest.raises(OSError):
        desk.trials._clear(trying._tree(repo))
    assert (beside(repo) / "mine.txt").exists()


def test_switching_it_off_ends_a_try_and_it_leaves_no_answer(desk, repo, ran):  # noqa: F811
    begun, go = waits(ran)
    asked = desk.store.offer(desk.chat, OFFER)["id"]
    desk.store.answer(asked, ["yes"])
    desk.trials.begin(asked)
    assert patience.comes(begun)
    project = desk.store.project_of(desk.chat)["id"]
    desk.store.switch_off(project)
    threading.Timer(0.2, go.set).start()
    desk.trials.stop(project)
    assert not desk.over and not desk.trials._going and not beside(repo).exists()
    assert desk.store.decision(asked)["outcome"]["try"]["state"] == "going"
    with pytest.raises(AeError):
        desk.trials.again(asked)
    # The same yes from a second tab, or one that arrives late.
    ran.commands.clear()
    desk.trials.begin(asked)
    desk.trials.join()
    assert not ran.commands and not beside(repo).exists()


@pytest.mark.unheld
@pytest.mark.skipif(sys.platform != "darwin", reason="only a Mac has what holds them")
def test_real_commands_are_held_as_for_real_work(desk, repo):
    _, how = tries(desk, checks=f"echo mine > {repo}/taken.txt")
    assert how["state"] == "failed" and not (repo / "taken.txt").exists()
    _, how = tries(desk, checks="test -f README.md || test -d .git || test -f .git")
    assert how["state"] == "passed" and how["held"] is True
