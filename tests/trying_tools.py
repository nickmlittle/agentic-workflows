"""A project whose checks ae tries, in tests."""

import threading
from pathlib import Path
from types import SimpleNamespace

import pytest
from outside import ran  # noqa: F401

from ae.service.merging import Merging
from ae.service.store import Store
from ae.service.trying import MARK, Trials
from ae.settings import ProjectSettings, save_project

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


def waits(ran):  # noqa: F811
    begun, go = threading.Event(), threading.Event()

    def does(folder):
        begun.set()
        go.wait(60)

    ran.does = does
    return begun, go
