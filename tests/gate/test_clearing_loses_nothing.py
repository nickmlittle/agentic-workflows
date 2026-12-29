"""Clearing worktrees from the page never loses anything: only what's on main already goes, and only as it was shown."""

import json
import time

import pytest
from test_panel import LOCAL, hear, quick_hands, terminal  # noqa: F401
from test_tidying_loses_nothing import CHANGES, _locked, _overlooked, _repo_inside, _submodule, merged_then_not  # noqa: F401
from tidy_tools import branches, commit, github, new_repo, new_tree, on_github, squash  # noqa: F401

from ae import agents, worktrees
from ae.commands import terminals as opening
from ae.errors import AeError
from ae.service import Runner
from ae.service.clearing import Clearing
from ae.service.store import Store
from ae.settings import save_project

pytestmark = pytest.mark.night_on_windows


class Page:
    """What the owner sees of one project, and presses."""

    def __init__(self, store, repo):
        self.store, self.clearing = store, Clearing(store, Runner(store))
        self.id = store.make_project(repo.name, [str(repo)])["project"]["id"]

    def look(self):
        self.shown = self.clearing.of(self.id)
        return self

    def __getitem__(self, name):
        return next(one for one in self.shown["worktrees"] if one["name"] == name)

    def clear(self, *names):
        return self.clearing.clear(self.id, [self[name]["id"] for name in names])


@pytest.fixture
def store(home):
    store = Store(home / "ae.db")
    yield store
    store.close()


@pytest.fixture
def shop(new_repo, store):  # noqa: F811
    repo = new_repo("shop")
    return repo, Page(store, repo)


@pytest.fixture
def merged(shop, new_tree, squash):  # noqa: F811
    tree = new_tree(shop[0], "fix", pushed=True)
    squash(tree, 7)
    return tree


def stays(repo, tree, git):
    return tree.exists() and "fix" in branches(git, repo) and "fix" in on_github(git, repo)


def test_a_merged_one_goes_with_its_branch_and_nothing_else_does(shop, merged, new_tree, commit, git):  # noqa: F811
    repo, page = shop
    empty, open_, begun = new_tree(repo, "later", commits=0), new_tree(repo, "search", commits=2), new_tree(repo, "notes", commits=0)
    (begun / "notes.txt").write_text("x", encoding="utf-8")
    page.look()
    assert {one["name"]: (one["why"], one["ticked"]) for one in page.shown["worktrees"]} == {
        "shop-fix": ("", True), "shop-later": ("", False),  # someone may be about to begin there
        "shop-search": ("It isn't merged: 2 commits of it are not on main.", False),
        "shop-notes": ("It has 1 file that nobody committed.", False)}
    assert page["shop-fix"]["pull"] == 7 and page["shop-fix"]["size"] > 0 and page["shop-fix"]["whole"]

    assert page.clear("shop-fix") == {"gone": [{"name": "shop-fix", "branch": True}], "stuck": [], "notes": []}

    assert not merged.exists() and empty.exists() and open_.exists() and begun.exists()
    assert "fix" not in branches(git, repo) and "fix" not in on_github(git, repo)
    assert page.look().clear("shop-later")["gone"] and not empty.exists()


@pytest.mark.parametrize("change", CHANGES)
def test_one_that_has_changed_since_it_was_shown_stays(shop, merged, git, commit, change):  # noqa: F811
    repo, page = shop
    page.look()
    change(merged, git, commit)
    done = page.clear("shop-fix")
    assert done["gone"] == [] and "changed since you looked" in done["stuck"][0]["why"] and stays(repo, merged, git)
    assert page.look()["shop-fix"]["why"] or change.__name__ == "_switches"


def test_one_that_cannot_go_stays_also_if_the_page_asks_for_it(shop, new_tree, github, git):  # noqa: F811
    repo, page = shop
    tree = new_tree(repo, "fix")
    assert "aren't" not in page.look()["shop-fix"]["why"]
    done = page.clear("shop-fix")
    assert done["gone"] == [] and "It isn't merged" in done["stuck"][0]["why"]
    assert tree.exists() and "fix" in branches(git, repo)


@pytest.mark.parametrize("shared", [True, False])
def test_it_stays_if_main_no_longer_has_its_work(merged_then_not, store, git, shared):  # noqa: F811
    repo, tree, undo = merged_then_not(shared)
    page = Page(store, repo).look()
    assert page["tide-moon"]["ticked"]
    undo()
    assert page.clear("tide-moon")["gone"] == []
    assert tree.exists() and "moon" in branches(git, repo)


def test_an_env_file_that_is_not_the_same_in_the_main_folder_keeps_it_and_only_its_name_is_told(shop, merged):
    repo, page = shop
    (repo / ".env").write_text("KEY=main-1234\n", encoding="utf-8")
    (merged / ".env").write_text("KEY=mine-5678\n", encoding="utf-8")
    page.look()
    assert page["shop-fix"]["why"].startswith(".env: not the same") and not page["shop-fix"]["ticked"]
    assert "1234" not in str(page.shown) and "5678" not in str(page.shown) and "KEY" not in str(page.shown)
    assert page.clear("shop-fix")["gone"] == [] and merged.exists()
    (merged / ".env").write_text("KEY=main-1234\n", encoding="utf-8")
    page.look()
    assert page["shop-fix"]["ticked"]
    (repo / ".env").write_text("KEY=main-9\n", encoding="utf-8")  # in the main folder, after it was shown
    assert page.clear("shop-fix")["gone"] == [] and merged.exists()


@pytest.mark.parametrize("spoil, why", [(_locked, "USB stick"), (_overlooked, "fix-0.txt"), (_repo_inside, "library"), (_submodule, "submodules")])
def test_one_that_git_cannot_remove_safely_stays(shop, new_tree, github, git, spoil, why):  # noqa: F811
    repo, page = shop
    tree = new_tree(repo, "fix")
    spoil(tree, git)
    page.look()
    said = page.shown["problems"] + [one for one in page.shown["worktrees"] if one["why"]]
    assert len(said) == 1 and why in said[0]["why"] and tree.exists()


def test_a_repo_put_into_one_is_never_looked_into(shop, merged, git, home):  # noqa: F811
    """Its own settings can have git run a program as it looks there."""
    repo, page = shop
    page.look()
    ran, inside = home / "ran", merged / "library"
    inside.mkdir()
    git("init", cwd=inside)
    git("commit", "--allow-empty", "-m", "x", cwd=inside)
    git("config", "core.fsmonitor", f"touch '{ran}'; false", cwd=inside)
    git("update-index", "--add", "--cacheinfo", f"160000,{git('rev-parse', 'HEAD', cwd=inside)},library", cwd=merged)
    assert page.clear("shop-fix")["gone"] == []
    assert page.look().shown["worktrees"] == [] and page.shown["problems"]
    assert merged.exists() and not ran.exists()


def a_task(store, chat, tree, state, tidied=""):
    now = "2027-03-01T09:00:00.000Z"
    with store._change():
        store._db.execute(
            "INSERT INTO task (id, project, conversation, ticket, title, agreed, workflow, version, state, held, why, worktree, made, tidied, rev) "
            "VALUES ('t', (SELECT project FROM conversation WHERE id = ?), ?, '14', 'The gate', '{}', '[]', 1, ?, '', '', ?, ?, ?, 1)",
            (chat, chat, state, str(tree), now, tidied))


@pytest.mark.parametrize("state, tidied, free", [
    ("going", "", False), ("proposed", "", False), ("done", "", False), ("done", "Something is in the way.", False), ("done", "kept", True), ("dropped", "", True)])
def test_aes_own_work_that_is_not_over_stays(shop, merged, store, state, tidied, free):
    _, page = shop
    page.look()
    chat = store.state()["conversations"][0]["id"]
    a_task(store, chat, merged, state, tidied)  # it began after they looked
    assert bool(page.clear("shop-fix")["gone"]) is free and merged.exists() is not free
    if not free:
        assert "ticket 14" in page.look()["shop-fix"]["why"]


@pytest.fixture
def agent(shop, merged, terminal):  # noqa: F811
    """One that the terminal ae opened there."""
    save_project("shop", LOCAL)
    opening.quick_task("shop", "other", print)
    path = agents.record_path("shop-other")
    path.write_text(json.dumps({**json.loads(path.read_text(encoding="utf-8")), "folder": str(merged)}), encoding="utf-8")
    save_project("shop", LOCAL.__class__())
    return "shop-other"


def test_an_agent_at_work_there_keeps_it_also_if_it_began_after_they_looked(shop, merged, agent):
    _, page = shop
    hear(agent, "finished")
    assert page.look()["shop-fix"]["agents"] == 1 and not page["shop-fix"]["why"]
    hear(agent, "asked")
    assert page.clear("shop-fix")["gone"] == [] and merged.exists()
    assert page.look()["shop-fix"]["why"] == "An agent is at work there."


def test_only_what_was_shown_last_can_be_cleared_and_only_once(shop, merged):
    _, page = shop
    old = page.look()["shop-fix"]["id"]
    page.look()
    for ids in ([old], ["x"], [page["shop-fix"]["id"], "x"]):
        with pytest.raises(AeError, match="nothing was cleared"):
            page.clearing.clear(page.id, ids)
    assert page.clear() == {"gone": [], "stuck": [], "notes": []} and merged.exists()
    assert page.clear("shop-fix")["gone"]
    with pytest.raises(AeError, match="nothing was cleared"):
        page.clear("shop-fix")


def test_another_projects_worktrees_are_neither_shown_nor_cleared(shop, merged, new_repo, new_tree, store):  # noqa: F811
    _, page = shop
    garden = new_repo("garden")
    new_tree(garden, "beds", commits=0)
    other = Page(store, garden).look()
    assert [one["name"] for one in other.shown["worktrees"]] == ["garden-beds"]
    page.look()
    with pytest.raises(AeError):
        page.clearing.clear(page.id, [other["garden-beds"]["id"]])


def test_what_comes_at_the_last_moment_is_kept(shop, merged, git, monkeypatch):
    repo, page = shop
    page.look()
    remove = worktrees._remove

    def later(*args):
        (merged / "late.txt").write_text("x", encoding="utf-8")
        remove(*args)

    monkeypatch.setattr(worktrees, "_remove", later)
    assert page.clear("shop-fix")["gone"] == [] and (merged / "late.txt").exists() and "fix" in branches(git, repo)


def test_a_folder_that_takes_long_to_measure_is_at_least_that_big(shop, merged, monkeypatch):
    from ae.service import clearing

    monkeypatch.setattr(clearing, "MEASURES_WITHIN", -time.monotonic())
    assert shop[1].look()["shop-fix"]["whole"] is False
