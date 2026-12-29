"""What someone made is still there afterwards: an agent's commits and files, the owner's own changes, and their words.

The records are in `test_service_store.py`, and the tickets in `test_ticket_files.py`.
"""

import json

import pytest

from ae import process, sessions, worktrees
from ae.errors import AeError
from ae.rules import workflow
from ae.settings import ProjectSettings, save_project

pytestmark = pytest.mark.usefixtures("asks_first")

LOGIN = "fix-login"


def written(folder):
    return {path: path.read_bytes() for path in sorted(folder.rglob("*")) if path.is_file() and ".git" not in path.parts}


def _no(question, answer):
    """What the owner says if they're asked whether it was merged."""
    raise AeError("They said no.")


# A worktree goes only once all that's in it is on main


@pytest.fixture
def merged(repo, origin, git, commit, gh, home):
    """A worktree whose work GitHub squashed onto main, with nothing left to lose. `finishes` says whether it went."""
    save_project("shop", ProjectSettings(install_dependencies=False, copy_env_files=True))
    exclude = repo / ".git" / "info" / "exclude"
    exclude.parent.mkdir(exist_ok=True)
    exclude.write_text(".env*\nscratch\n", encoding="utf-8")
    (repo / ".env").write_text("KEY=made-up\n", encoding="utf-8")
    tree = worktrees.make("shop", LOGIN, lambda line: None)
    tip = commit(tree.folder, "login.txt")
    git("push", "-q", "origin", LOGIN, cwd=tree.folder)
    squashed = git("commit-tree", f"{tip}^{{tree}}", "-p", "main", "-m", "Squashed", cwd=repo)
    git("push", "-q", "origin", f"{squashed}:main", cwd=repo)
    asked = {"--head": LOGIN, "--state": "merged"}
    gh.when("pr", "list", answer=lambda args, _: json.dumps(
        [{"number": 7, "headRefOid": tip}] if asked.items() <= dict(zip(args, args[1:])).items() else []))

    def finishes(as_it_closes=lambda: None):
        try:
            worktrees.finish(tree, lambda line: None, _no, as_it_closes)
        except AeError as error:
            assert tree.folder.exists() and git("rev-parse", LOGIN, cwd=repo)
            assert git("rev-parse", LOGIN, cwd=origin)
            return str(error)
        return ""

    return tree, finishes


def test_a_merged_worktree_with_nothing_left_in_it_goes(merged, git, repo, origin):
    """Or none of the tests below would mean anything."""
    tree, finishes = merged
    assert not finishes() and not tree.folder.exists()
    assert LOGIN not in git("branch", cwd=repo) + git("branch", cwd=origin)
    assert (repo / "login.txt").exists() and (repo / ".env").read_text() == "KEY=made-up\n"


def _changes(tree, git):
    (tree.folder / "login.txt").write_text("more\n", encoding="utf-8")


def _changes_unseen(tree, git):
    _changes(tree, git)
    git("update-index", "--assume-unchanged", "login.txt", cwd=tree.folder)


def _adds(tree, git):
    """And `git status` is told not to say so."""
    git("config", "status.showUntrackedFiles", "no", cwd=tree.main)
    (tree.folder / "notes.txt").write_text("x", encoding="utf-8")


def _commits(tree, git):
    git("commit", "-q", "--allow-empty", "-m", "One more", cwd=tree.folder)


def _own_env(tree, git):
    (tree.folder / ".env").write_text("KEY=another\n", encoding="utf-8")


def _own_repo(tree, git):
    """In a folder that git ignores, so `git status` says nothing of it."""
    (tree.folder / "scratch").mkdir()
    git("init", "-q", cwd=tree.folder / "scratch")


LEFT = [_changes, _changes_unseen, _adds, _commits, _own_env, _own_repo]


@pytest.mark.parametrize("leaves", LEFT)
def test_one_with_something_left_in_it_stays_as_it_is(merged, git, leaves):
    tree, finishes = merged
    leaves(tree, git)
    before = written(tree.folder), git("rev-parse", "HEAD", cwd=tree.folder)
    assert finishes()
    assert (written(tree.folder), git("rev-parse", "HEAD", cwd=tree.folder)) == before


@pytest.mark.parametrize("leaves", [_adds, _commits, _own_env])
def test_what_an_agent_does_as_it_closes_stays_too(merged, git, leaves):
    tree, finishes = merged
    assert "othing was removed" in finishes(lambda: leaves(tree, git))


def test_a_commit_after_the_last_look_keeps_its_branch(merged, git, repo, monkeypatch):
    tree, finishes = merged
    really, late = process.run, []

    def run(args, *rest, **more):
        if "remove" in args and not late:
            _commits(tree, git)
            late.append(git("rev-parse", "HEAD", cwd=tree.folder))
        return really(args, *rest, **more)

    monkeypatch.setattr(process, "run", run)
    finishes()
    assert late and git("rev-parse", LOGIN, cwd=repo) == late[0]


def test_work_that_is_not_merged_or_that_nobody_can_say_it_of_stays(merged, gh, origin):
    tree, finishes = merged
    gh.when("pr", "list", stdout="[]")
    assert "merged" in finishes()
    gh.when("pr", "list", code=1, stderr="no network")
    assert finishes() == "They said no."
    origin.rename(origin.with_name("unplugged"))
    with pytest.raises(AeError):
        worktrees.finish(tree, print, _no, lambda: None)
    assert tree.folder.exists()


def _found():
    news = []
    worktrees.look_everywhere(news.append)
    (found,) = [one.found for one in news if one.found]
    return found


def test_deleting_one_that_is_not_merged_keeps_its_branch(repo, git, commit):
    tree = repo.with_name("shop-fix")
    git("worktree", "add", "-q", "-b", "fix", str(tree), cwd=repo)
    tip = commit(tree, "only-here.txt")
    found = _found()
    assert found.kind != "merged" and not found.branch_goes
    assert not worktrees.delete(found, print, lambda: False)
    assert not tree.exists() and git("rev-parse", "fix", cwd=repo) == tip


@pytest.mark.parametrize("when", ["since they looked", "as its agent closes"])
def test_deleting_one_that_changed_since_the_owner_looked_deletes_nothing(repo, git, commit, when):
    tree = repo.with_name("shop-fix")
    git("worktree", "add", "-q", "-b", "fix", str(tree), cwd=repo)
    (tree / "seen.txt").write_text("They know of this one", encoding="utf-8")
    found = _found()

    def writes():
        (tree / "late.txt").write_text("But not of this one", encoding="utf-8")
        return True

    if when == "since they looked":
        writes()
    with pytest.raises(worktrees.Changed):
        worktrees.delete(found, print, writes)
    assert (tree / "seen.txt").exists() and (tree / "late.txt").exists() and git("rev-parse", "fix", cwd=repo)


# The owner's own files in the main folder


def _edited(repo, git):
    (repo / "readme.txt").write_text("mine\n", encoding="utf-8")


def _edited_unseen(repo, git):
    _edited(repo, git)
    git("update-index", "--skip-worktree", "readme.txt", cwd=repo)


def _new(repo, git):
    (repo / "gate.txt").write_text("mine\n", encoding="utf-8")


def _new_and_ignored(repo, git):
    (repo / ".git" / "info" / "exclude").write_text("gate.txt\n", encoding="utf-8")
    _new(repo, git)


@pytest.mark.parametrize("own", [_edited, _edited_unseen, _new, _new_and_ignored])
def test_a_merge_never_writes_over_the_owners_own_files(world, own, git, repo, commit):
    """A setting of theirs has git set such changes aside, which ae doesn't let it."""
    world.at("agreed")
    builds = world.builds
    world.builds = lambda session, stage: (commit(session.start.folder, "readme.txt", f"{stage}\n"), builds(session, stage))
    world.answer("work", "yes")
    world.goes_on()
    git("config", "merge.autoStash", "true", cwd=repo)
    own(repo, git)
    files, before = written(repo), world.main()
    world.answer("merge", "yes")
    world.goes_on()
    assert (written(repo), world.main()) == (files, before) and git("stash", "list", cwd=repo) == ""
    assert workflow.next_step(world.work).do == "owner" and world.folder.exists()


def test_other_changes_of_the_owner_stay_as_they_are_through_a_merge(world, git, repo):
    world.at("merge")
    sha = world.question("merge")["about"]["sha"]
    _edited(repo, git)
    (repo / "notes.txt").write_text("mine\n", encoding="utf-8")
    world.answer("merge", "yes")
    world.goes_on()
    world.is_merged_once(sha)
    assert (repo / "readme.txt").read_text() == (repo / "notes.txt").read_text() == "mine\n"


# What ae puts right before a worktree goes


def test_an_env_file_is_kept_in_the_main_folder_only_where_there_is_none_and_git_ignores_it(merged):
    tree, _ = merged
    (tree.folder / ".env").write_text("KEY=another\n", encoding="utf-8")
    with pytest.raises(AeError, match="has a file called"):
        worktrees._keep_env_file(tree, ".env", ".env")
    assert (tree.main / ".env").read_text(encoding="utf-8") == "KEY=made-up\n"
    with pytest.raises(AeError, match="doesn't ignore"):
        worktrees._keep_env_file(tree, ".env", "env.txt")
    assert not (tree.main / "env.txt").exists()
    worktrees._keep_env_file(tree, ".env", ".env.from-login")
    assert (tree.main / ".env.from-login").read_text(encoding="utf-8") == "KEY=another\n"


def test_what_may_hold_secrets_is_never_committed_with_the_rest(merged, git):
    tree, _ = merged
    (tree.folder / "notes.txt").write_text("x", encoding="utf-8")
    looked = []
    worktrees.look_everywhere(lambda news: looked.append(news.found))
    found = next(one for one in looked if one and one.tree.folder == tree.folder)
    (tree.folder / "server.pem").write_text("made up", encoding="utf-8")  # since it looked
    tip = git("rev-parse", "HEAD", cwd=tree.folder)
    with pytest.raises(AeError, match="secrets"):
        worktrees._commit_all(found)
    assert git("rev-parse", "HEAD", cwd=tree.folder) == tip and not git("diff", "--cached", "--name-only", cwd=tree.folder)


# What an agent left, and what the owner never saw


def test_files_left_after_the_merge_go_only_if_the_owner_says_so_and_only_those_they_saw(world, monkeypatch):
    world.at("merge")
    merge = world.works.merging.merge

    def leaves_a_file(task):
        done = merge(task)
        (world.folder / "notes.txt").write_text("mine\n")
        return done

    world.works.merging.merge = leaves_a_file
    world.answer("merge", "yes")
    world.goes_on()
    asked = world.question("folder")
    assert [one["name"] for one in asked["about"]["files"]] == ["notes.txt"] and (world.folder / "notes.txt").exists()
    (world.folder / "late.txt").write_text("x")
    world.answer("folder", "delete")
    world.goes_on()
    assert (world.folder / "notes.txt").exists() and (world.folder / "late.txt").exists()
    world.answer("folder", "delete", words="But keep the notes")
    world.goes_on()
    assert (world.folder / "notes.txt").exists()
    really = worktrees._wait_until_unused

    def writes_as_it_ends(folder):
        (folder / "last.txt").write_text("x")
        monkeypatch.setattr(worktrees, "_wait_until_unused", really)

    monkeypatch.setattr(worktrees, "_wait_until_unused", writes_as_it_ends)
    world.answer("folder", "delete")
    world.goes_on()
    assert (world.folder / "last.txt").exists() and (world.folder / "notes.txt").exists()
    world.answer("folder", "delete")
    world.goes_on()
    assert not world.folder.exists()


def test_work_never_begins_on_a_branch_or_in_a_folder_that_is_there_already(world):
    """Such as from work of that name before."""
    world.at("agreed")
    world.git("switch", "-qc", "1-the-gate", cwd=world.repo)
    theirs = world.commit(world.repo, "before.txt")
    world.git("switch", "-q", "main", cwd=world.repo)
    folder = world.repo.with_name("shop-1-the-gate-2")
    folder.mkdir()
    (folder / "own.txt").write_text("mine\n")
    world.answer("work", "yes")
    world.works.go_on()
    assert world.work.task["branch"] == "1-the-gate-3" and world.folder.exists()
    assert world.git("rev-parse", "1-the-gate", cwd=world.repo) == theirs and [one.name for one in folder.iterdir()] == ["own.txt"]


@pytest.mark.parametrize("stops", [
    lambda world: world.works.hold(world.task), lambda world: world.works.drop(world.task),
    lambda world: world.works.switch_off(world.store.state()["projects"][0]["id"]), lambda world: world.again()],
    ids=["hold", "drop", "off", "closing ae"])
def test_whatever_stops_an_agent_its_files_stay(world, stops):
    world.at("agreed")
    world.answer("work", "yes")
    world.tools.does = lambda session, text: None
    folder = world.begins().start.folder
    tip = world.commit(folder, "done.txt")
    (folder / "half.txt").write_text("not committed\n")
    agent = world.agent
    stops(world)
    assert agent._worker.outcome and not world.agent and not world.work.going  # so nobody writes there any more
    world.works.go_on()
    assert (folder / "half.txt").read_text() == "not committed\n"
    assert world.git("rev-parse", world.work.task["branch"], cwd=world.repo) == tip


# What the owner said


def test_words_that_come_as_an_agent_ends_reach_it_all_the_same(world):
    world.at("agreed")
    world.answer("work", "yes")
    does, asked = world.tools.does, []
    world.tools.does = lambda session, text: asked.append(text)
    session = world.begins()
    world.commit(session.start.folder, "gate.txt")
    world.says_a_bit(session)
    world.store.say(world.store.talk_of(world.work.last["id"])["id"], "Paint it green.", "1")
    world.tools.does = lambda session, text: (asked.append(text), does(session, text))
    world.reports(session, {"summary": "It shuts now.", "finished": True, "unchecked": []})
    world.goes_on()
    assert sum("The owner says: Paint it green." in text for text in asked) == 1


def test_words_that_an_agent_did_nothing_with_before_ae_was_ended_are_said_again(world):
    world.at("agreed")
    world.answer("work", "yes")
    does, asked = world.tools.does, []
    world.tools.does = lambda session, text: None
    session = world.begins()
    world.says_a_bit(session)
    talk = world.store.talk_of(world.work.going["id"])["id"]
    world.store.say(talk, "Paint it green.", "")
    world.works.said(talk)
    world.until(lambda: "Paint it green." in session.got)
    world.killed()
    world.tools.does = lambda session, text: (asked.append(text), does(session, text))
    world.goes_on()
    assert "The owner says: Paint it green." in asked[0]


def test_an_answer_that_an_agent_never_heard_goes_to_the_next(world):
    world.at("agreed")
    world.answer("work", "yes")
    asked = []
    world.tools.does = lambda session, text: asked.append(text)
    session = world.begins()
    world.says_a_bit(session)
    session._ask(sessions.Asks("q1", sessions.CHOICE, text="Which colour?"))
    world.until(world.open_questions)
    world.store.answer(world.question("question")["id"], None, "Green")
    world.again()
    world.begins()
    assert "The owner answered “Which colour?”: Green" in asked[-1]
