"""A project's checks are tried once, with real git, and nothing of the owner's is touched by it."""

import os
import shutil
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import patience
import pytest
from test_service_merging import commit, ran  # noqa: F401

from ae.errors import AeError
from ae.service import trying
from ae.service.merging import Merging
from ae.service.store import Store
from ae.service.trying import MARK, Trials
from ae.settings import ProjectSettings, save_project

pytestmark = pytest.mark.git

OFFER = {"repo": "shop", "setup": "", "checks": "make check", "leaves_out": "", "network": False, "into": "main",
         "lands": "laptop"}


@pytest.fixture
def desk(home, repo):
    save_project("shop", ProjectSettings(local_main="main"))
    store = Store(home / "service" / "ae.db")
    store._db.execute("PRAGMA synchronous = OFF")
    chat = store.make_project("Shop", [str(repo)])["conversation"]["id"]
    over = []
    now = SimpleNamespace(store=store, chat=chat, over=over, trials=Trials(store, Merging(store, lambda task: None), over.append))
    now.trials._left.join()  # so that it's over before a test puts something there
    yield now
    now.trials.closing()
    now.trials.join()
    store.close()


def tries(desk, **about):
    asked = desk.store.offer(desk.chat, {**OFFER, **about})["id"]
    desk.store.answer(asked, ["yes"])
    desk.trials.begin(asked)
    desk.trials.join()
    return asked, desk.store.decision(asked)["outcome"]["try"]


def left_by_a_kill(git, repo):
    git("worktree", "add", "--detach", "--lock", "--reason", MARK, str(beside(repo)), cwd=repo)
    return Path(git("rev-parse", "--absolute-git-dir", cwd=beside(repo)).strip())


def beside(repo):
    return repo.with_name("shop-trying-checks")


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


def test_a_folder_that_the_owner_put_in_its_place_stays(desk, repo, git, ran):  # noqa: F811
    left_by_a_kill(git, repo)
    shutil.rmtree(beside(repo))
    beside(repo).mkdir()
    (beside(repo) / "mine.txt").write_text("the owner's")
    assert tries(desk)[1]["state"] == "failed" and (beside(repo) / "mine.txt").exists()


def test_what_a_killed_ae_left_goes_at_the_next_start_also_where_work_is_off(desk, repo, git, ran):  # noqa: F811
    other = repo.with_name("pond-trying-checks")
    left_by_a_kill(git, repo)
    git("worktree", "add", "--detach", "--lock", "--reason", "Mine", str(other), cwd=repo)
    again = Trials(desk.store, Merging(desk.store, lambda task: None), desk.over.append)
    again.join()
    assert not beside(repo).exists() and other.exists() and (repo / ".git").is_dir()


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


def test_a_worktree_that_the_owner_moved_is_still_known_to_git(desk, repo, home, git, ran):  # noqa: F811
    git("worktree", "add", "-b", "moved", str(home / "there"), cwd=repo)
    os.rename(home / "there", home / "elsewhere")
    tries(desk)
    assert "there" in git("worktree", "list", cwd=repo)


def waits(ran):  # noqa: F811
    begun, go = threading.Event(), threading.Event()

    def does(folder):
        begun.set()
        go.wait(60)

    ran.does = does
    return begun, go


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


@pytest.mark.unheld
@pytest.mark.skipif(sys.platform != "darwin", reason="only a Mac has what holds them")
def test_real_commands_are_held_as_for_real_work(desk, repo):
    _, how = tries(desk, checks=f"echo mine > {repo}/taken.txt")
    assert how["state"] == "failed" and not (repo / "taken.txt").exists()
    _, how = tries(desk, checks="test -f README.md || test -d .git || test -f .git")
    assert how["state"] == "passed" and how["held"] is True
