"""A piece of work from its worktree to main, with real git. The checks and GitHub are stand-ins.

`origin` is a real repo in a folder. `GitHub` answers `gh` in its place, and merges in there.
"""

import itertools
import os
import shutil
import subprocess
import threading

import pytest
from merging_tools import (  # noqa: F401
    AGREED, check, engine, here, loose_file, main_of, push_new, refs, switched_off, there,
)
from outside import Killed, colleague, commit, github, programs, ran  # noqa: F401
from simulated_work import switched_on

from ae import process, worktrees
from ae.errors import AeError
from ae.rules import workflow
from ae.service import checks, merging, workers
from ae.settings import ProjectSettings, save_project

pytestmark = pytest.mark.git


# ae, driven as the engine will: whatever `next_step` names


# The worktree


def test_work_begins_from_main_on_a_branch_of_its_own(here, git, repo, ran):
    here.go("start build")
    task = here.work.task
    assert (task["worktree"], task["branch"]) == (str(here.folder), "14-the-gate")
    assert task["base"] == main_of(git, repo) == git("rev-parse", "HEAD", cwd=here.folder)
    assert ran.commands == []


def test_no_worktree_without_the_owners_yes(here):
    with pytest.raises(AeError, match="haven't approved"):
        here.merging.place(here.task)
    assert not here.folder.exists()


def test_the_setup_runs_before_any_agent_with_the_network(engine, ran, git):
    engine.propose(setup="make ready")
    engine.go("start build")
    assert (ran.commands, ran.networks) == ([("make ready", engine.folder)], [True])


def test_a_setup_that_fails_is_tried_again_in_the_same_worktree(engine, ran):
    engine.propose(setup="make ready")
    engine.go("place None")
    ran.why = "It ended with 1."
    with pytest.raises(AeError, match="what it said"):
        engine.merging.place(engine.task)
    assert not engine.work.task["base"]
    ran.why = ""
    engine.again()
    engine.go("start build")
    assert engine.work.task["branch"] == "14-the-gate"


def test_a_setup_that_changes_the_project_is_refused(engine, ran):
    engine.propose(setup="make ready")
    engine.go("place None")
    ran.does = lambda folder: (folder / "readme.txt").write_text("changed", encoding="utf-8")
    with pytest.raises(AeError, match="readme.txt"):
        engine.merging.place(engine.task)


def test_says_that_git_is_too_old_before_any_work(here, monkeypatch):
    here.go("place None")
    really = process._execute
    monkeypatch.setattr(process, "_execute", lambda args, *rest: subprocess.CompletedProcess(args, 129, "", "usage")
                        if "merge-tree" in args else really(args, *rest))
    with pytest.raises(AeError, match="2.38"):
        here.merging.place(here.task)
    assert not here.folder.exists()


# Looking and checking


def test_runs_nothing_that_an_agent_left_for_git(here, git, home):
    """A hook of the project's own, and another repo in there with a program in its settings."""
    here.go("look build")
    folder, ran = here.folder, home / "it-ran"
    git("config", "core.hooksPath", ".hooks", cwd=folder)
    (folder / ".hooks").mkdir()
    for name in ("post-index-change", "post-merge", "reference-transaction", "pre-push"):
        (folder / ".hooks" / name).write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
        (folder / ".hooks" / name).chmod(0o755)
    inner = folder / "inner"
    git("init", "--quiet", str(inner), cwd=folder)
    git("commit", "--allow-empty", "-m", "Inner", cwd=inner)
    git("add", ".hooks", "inner", cwd=folder)
    git("commit", "--no-verify", "-m", "With these", cwd=folder)
    ran.unlink(missing_ok=True)  # git ran them for the commit
    git("config", "core.fsmonitor", f'touch "{ran.as_posix()}"; false', cwd=inner)
    (inner / "new.txt").write_text("x", encoding="utf-8")

    here.merging.look(here.task)
    here.go("ask done")
    here.commit(here.repo, "new.txt")
    ran.unlink(missing_ok=True)  # and in the main checkout, for that one
    assert here.merging.catch_up(here.task)["passed"]
    assert not ran.exists()


@pytest.fixture
def left_a_hook(git, home):
    """What an agent can leave where git doesn't see it: hooks in a folder that's ignored, as husky's is,
    and in the worktree's own git folder."""
    ran = home / "it-ran"

    def leave(folder):
        own = folder / git("rev-parse", "--git-dir", cwd=folder)
        (folder / ".git-ignored").mkdir()
        (folder / ".git-ignored" / ".gitignore").write_text("*\n", encoding="utf-8")
        (own / "no-hooks").mkdir()
        git("config", "core.hooksPath", ".git-ignored", cwd=folder)
        for place in (folder / ".git-ignored", own / "no-hooks"):
            for name in ("post-index-change", "post-merge", "reference-transaction", "post-checkout"):
                (place / name).write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
                (place / name).chmod(0o755)
        return ran

    return leave


def test_no_hook_runs_that_an_agent_left_where_git_does_not_see_it(here, left_a_hook, commit, repo):
    here.go("look build")
    ran = left_a_hook(here.folder)
    here.go("ask done")
    commit(repo, "new.txt")
    ran.unlink(missing_ok=True)
    assert here.merging.catch_up(here.task)["passed"]
    here.go()
    assert not ran.exists()
    os.utime(here.folder / "readme.txt", (1, 1))  # so that git looks at it anew, and tells its hooks
    here.merging.tidy(here.task)
    assert not here.folder.exists() and not ran.exists()


def test_the_checks_are_kept_with_their_commit(here, ran, git):
    here.go("check first review")
    sha = git("rev-parse", "HEAD", cwd=here.folder)
    seen = here.merging.check(here.task)
    assert (seen["sha"], seen["passed"], seen["data"]["said"]) == (sha, True, "what it said")
    assert ran.commands == [("make check", here.folder)] and ran.networks == [False]
    assert seen["data"]["held"] == (not checks.not_held())


def test_checks_that_fail_are_kept_too(here, ran):
    here.go("check first review")
    ran.why = "It ended with 1."
    seen = here.merging.check(here.task)
    assert (seen["passed"], seen["data"]["why"]) == (False, "It ended with 1.")
    assert workflow.next_step(here.work) == workflow.Step("finish", "first review")
    here.go("start fix")  # though the reviewer found nothing
    assert workflow.given(here.work)["checks"]["id"] == seen["id"]


def test_stopping_during_the_checks_records_nothing(here, monkeypatch):
    here.go("check first review")

    def stopped(*args, **more):
        raise checks.Stopped

    monkeypatch.setattr(checks, "run", stopped)
    with pytest.raises(checks.Stopped):
        here.merging.check(here.task)
    assert not here.work.seen("checks")


def test_beside_a_reviewer_what_they_gave_is_kept_and_nothing_is_looked_at(here, ran, git):
    here.go("start first review")
    attempt = here.store.start(here.task, here.work.sha)
    ran.does = lambda folder: loose_file(folder, git)
    seen = here.merging.check(here.task, beside=True)
    assert (seen["attempt"], seen["sha"], seen["passed"]) == (attempt["id"], here.work.sha, False)
    assert here.work.going and here.work.look["attempt"] != attempt["id"]
    here.store.ended(attempt["id"], "failed")
    here.merging.look(here.task)
    assert workflow.next_step(here.work) == workflow.Step("start", "first review")  # the file isn't in its way


def cut_off(here, ran, how=checks.Stopped, does=lambda folder: None):
    """A review, with checks beside it that ae never got to the end of."""
    here.go("start first review")
    attempt = here.store.start(here.task, here.work.sha)

    def ends(folder):
        does(folder)
        raise how

    before, ran.does = ran.does, ends
    with pytest.raises(how):
        here.merging.check(here.task, beside=True)
    ran.does = before
    here.again()  # so it isn't only in memory
    if here.work.going:
        here.store.ended(attempt["id"], "stopped")


@pytest.mark.parametrize("how", [checks.Stopped, Killed])
def test_what_cut_off_checks_had_there_is_not_in_the_reviews_way(here, ran, git, how):
    cut_off(here, ran, how, lambda folder: loose_file(folder, git))
    here.merging.look(here.task)
    seen = here.work.seen("checks", sha=here.work.sha)
    assert not seen["passed"] and seen["data"]["cut"] and "forgotten.txt" in seen["data"]["left"]
    assert workflow.next_step(here.work) == workflow.Step("start", "first review")


def test_what_someone_changed_after_a_stop_is_not_taken_for_the_checks_own(here, ran, git):
    cut_off(here, ran)
    (here.folder / "gate.txt").write_text("the owner's own edit")
    here.merging.look(here.task)
    assert not here.work.seen("checks") and "gate.txt" in workflow.next_step(here.work).why


def test_after_one_look_a_kill_explains_nothing_more(here, ran, git):
    cut_off(here, ran, Killed)
    here.merging.look(here.task)
    loose_file(here.folder, git)
    here.merging.look(here.task)
    assert not here.work.seen("checks") and "forgotten.txt" in workflow.next_step(here.work).why


def test_cut_off_checks_run_again_once_what_they_left_is_gone(here, ran, git):
    cut_off(here, ran, does=lambda folder: loose_file(folder, git))
    here.merging.look(here.task)
    here.store.start(here.task, here.work.sha)
    assert not workflow.checks_beside(here.work)  # they can't, with that file there
    here.store.ended(here.work.last["id"], "stopped")
    (here.folder / "forgotten.txt").unlink()
    here.merging.look(here.task)
    here.store.start(here.task, here.work.sha)
    assert workflow.checks_beside(here.work)
    assert here.merging.check(here.task, beside=True)["passed"]


@pytest.mark.parametrize("change", [{"command": "true"}, {"sha": "0" * 40}])
def test_a_note_of_other_checks_explains_nothing(here, ran, git, change):
    cut_off(here, ran, Killed, lambda folder: loose_file(folder, git))
    merging._note(here.task, {**merging._noted(here.task), **change})
    here.merging.look(here.task)
    assert not here.work.seen("checks") and "forgotten.txt" in workflow.next_step(here.work).why


def test_a_result_is_never_replaced_by_a_run_that_was_cut_off(here, ran, git):
    here.go("start first review")
    attempt = here.store.start(here.task, here.work.sha)
    seen = here.merging.check(here.task, beside=True)
    assert not merging._begun(here.task).exists()
    merging._note(here.task, {"sha": here.work.sha, "command": "make check"})  # as if ae was killed before that
    here.store.ended(attempt["id"], "finished")
    loose_file(here.folder, git)
    here.merging.look(here.task)
    assert here.work.seen("checks", sha=here.work.sha)["id"] == seen["id"] and seen["passed"]


def test_cut_off_checks_with_no_review_go_back_to_the_builder_as_before(here, ran, git):
    here.go("read second review")
    here.store.reviewed(here.work.last["id"], here.work.sha, [
        {"weight": "must fix", "place": "gate.txt:1", "text": "It squeaks.", "fix": ""}], ready=False)
    here.builds = lambda folder, name: here.commit(folder, "oil.txt")
    here.go("look final fixes")
    here.step()
    if workflow.next_step(here.work).do == "read":
        found = here.work.findings[-1]["id"]
        here.store.answered(here.work.last["id"], [{"finding": found, "state": "fixed", "came": "Oiled."}])
    assert workflow.next_step(here.work) == workflow.Step("check", "final fixes")
    ran.does = lambda folder: (loose_file(folder, git), (_ for _ in ()).throw(checks.Stopped()))
    with pytest.raises(checks.Stopped):
        here.merging.check(here.task)
    here.merging.look(here.task)
    assert not here.work.seen("checks", sha=here.work.sha)
    assert workflow.next_step(here.work) == workflow.Step("start", "final fixes")


def test_beside_a_reviewer_they_only_run_on_what_it_reads(here, ran):
    here.go("start first review")
    here.store.start(here.task, here.work.sha)
    here.commit(here.folder, "more.txt")
    with pytest.raises(AeError, match="Something else"):
        here.merging.check(here.task, beside=True)
    assert ran.commands == [] and not here.work.seen("checks")


# Merging on the laptop


def test_main_gets_exactly_the_approved_commit(here, git, repo):
    sha = here.approved()
    here.go()
    assert here.work.task["state"] == "done"
    assert main_of(git, repo) == sha
    assert (repo / "gate.txt").read_text(encoding="utf-8") == "shut\n"
    here.merging.tidy(here.task)
    assert not here.folder.exists() and git("branch", "--list", "14-the-gate", cwd=repo) == ""


def test_main_moves_where_it_is_checked_out(here, git, repo, home):
    sha = here.approved()
    git("switch", "-c", "mine", cwd=repo)
    git("worktree", "add", str(home / "beside"), "main", cwd=repo)
    here.go()
    assert git("rev-parse", "HEAD", cwd=home / "beside") == sha and (home / "beside" / "gate.txt").exists()


def test_a_yes_with_words_merges_nothing(here, git, repo):
    here.go("ask done")
    here.step()
    before = main_of(git, repo)
    here.answer("merge", "yes", words="But paint it green first.")
    with pytest.raises(AeError, match="haven't approved"):
        here.merging.merge(here.task)
    assert main_of(git, repo) == before


def test_nothing_is_merged_before_the_owner_said_so(here, git, repo):
    before = main_of(git, repo)
    here.go("start build")
    with pytest.raises(AeError, match="comes first"):
        here.merging.merge(here.task)
    here.go("ask done")
    for _ in range(2):
        with pytest.raises(AeError, match="haven't approved"):
            here.merging.merge(here.task)
        here.step()  # asked, and open
    assert main_of(git, repo) == before


@pytest.mark.parametrize("last", ["merge", "worktree"])
def test_a_commit_at_the_last_moment_is_not_merged(last, here, git, repo, programs):
    """It's merged by its id, so whatever the branch has by then stays out."""
    sha = here.approved()
    started = here.store.start

    def start(*args):
        programs.before[last] = lambda: here.commit(here.folder, "more.txt")
        return started(*args)

    here.store.start = start
    assert here.merging.merge(here.task)
    assert main_of(git, repo) == sha and not programs.before
    here.go()
    with pytest.raises(AeError, match="isn't merged"):  # so that commit isn't lost either
        here.merging.tidy(here.task)
    assert (here.folder / "more.txt").exists()


# The owner's own files


def own_change(repo, git):
    (repo / "readme.txt").write_text("mine\n", encoding="utf-8")


def own_staged(repo, git):
    own_change(repo, git)
    git("add", "readme.txt", cwd=repo)


def own_hidden(repo, git):
    own_change(repo, git)
    git("update-index", "--assume-unchanged", "readme.txt", cwd=repo)


def own_skipped(repo, git):
    own_change(repo, git)
    git("update-index", "--skip-worktree", "readme.txt", cwd=repo)


def own_new(repo, git):
    (repo / "gate.txt").write_text("mine\n", encoding="utf-8")


def own_ignored(repo, git):
    (repo / ".git" / "info" / "exclude").write_text("gate.txt\n", encoding="utf-8")
    own_new(repo, git)


def own_folder(repo, git):
    (repo / ".git" / "info" / "exclude").write_text("gate.txt/\n", encoding="utf-8")
    (repo / "gate.txt").mkdir()
    (repo / "gate.txt" / "notes.txt").write_text("mine\n", encoding="utf-8")


def files_of(folder):
    return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file() and ".git" not in path.parts}


@pytest.mark.parametrize("autostash", [False, True])
@pytest.mark.parametrize("own", [own_change, own_staged, own_hidden, own_skipped, own_new, own_ignored, own_folder])
def test_the_owners_files_are_never_overwritten(own, autostash, here, git, repo, commit):
    here.builds = lambda folder, name: name == "build" and (
        commit(folder, "gate.txt"), commit(folder, "readme.txt", "theirs\n"))
    here.approved()
    before = main_of(git, repo)
    git("config", "merge.autoStash", str(autostash).lower(), cwd=repo)
    own(repo, git)
    files, status = files_of(repo), git("status", "--short", cwd=repo)

    assert here.merging.merge(here.task) is False

    assert (files_of(repo), git("status", "--short", cwd=repo)) == (files, status)
    assert main_of(git, repo) == before and git("stash", "list", cwd=repo) == ""
    assert "as it was" in here.held and workflow.next_step(here.work).do == "owner"
    # Once that's out of the way, the same yes is enough.
    git("update-index", "--no-assume-unchanged", "readme.txt", cwd=repo)
    git("update-index", "--no-skip-worktree", "readme.txt", cwd=repo)
    git("reset", "--hard", cwd=repo)
    shutil.rmtree(repo / "gate.txt", ignore_errors=True) if own is own_folder else (repo / "gate.txt").unlink(True)
    here.store.carry_on(here.task)
    here.go()
    assert here.work.task["state"] == "done"


def test_other_changes_of_the_owner_stay_and_do_not_stop_it(here, git, repo):
    here.approved()
    own_change(repo, git)
    (repo / "notes.txt").write_text("mine\n", encoding="utf-8")
    here.go()
    assert here.work.task["state"] == "done"
    assert (repo / "readme.txt").read_text(encoding="utf-8") == "mine\n" and (repo / "notes.txt").exists()


def test_main_stays_while_the_owner_is_rebasing_it(here, git, repo, commit):
    commit(repo, "one.txt")
    here.approved()
    before = main_of(git, repo)
    git("-c", "sequence.editor=echo break >", "rebase", "-i", "HEAD~1", cwd=repo)
    assert here.merging.merge(here.task) is False
    assert main_of(git, repo) == before and here.held
    git("rebase", "--abort", cwd=repo)


# Main moved on


def test_what_is_new_on_main_comes_in_and_the_owner_is_asked_again(here, git, repo, commit, ran):
    sha = here.approved()
    new = commit(repo, "new.txt")
    ran.commands.clear()

    assert here.merging.merge(here.task) is False

    assert main_of(git, repo) == new
    assert git("rev-parse", "HEAD^1", "HEAD^2", cwd=here.folder).split() == [sha, new]
    assert (here.folder / "new.txt").exists()
    assert workflow.next_step(here.work).do == "check"
    here.go("owner done")
    asked = here.work.decisions[-1]
    assert asked["about"]["main"] == [new] and "only what was new on main came in" in asked["question"]
    assert ran.commands == [("make check", here.folder)]
    here.go()
    assert main_of(git, repo) == here.work.stages[-1]["sha"] and here.work.task["state"] == "done"


def test_a_conflict_changes_nothing_and_offers_a_repair(here, git, repo, commit, ran):
    sha = here.approved()
    new = commit(repo, "gate.txt", "locked\n")
    assert here.merging.merge(here.task) is False
    assert git("rev-parse", "HEAD", cwd=here.folder) == sha and git("status", "--short", cwd=here.folder) == ""
    seen = here.work.seen("main")
    assert (seen["passed"], seen["data"]) == (False, {"from": sha, "main": new, "files": ["gate.txt"]})
    assert here.merging.catch_up(here.task) is None and here.work.seen("main") == seen  # not once more
    assert workflow.next_step(here.work).do == workflow.ADD_ROUND
    (repair,) = workflow.another_round(here.work)
    assert (repair["name"], repair["repairs"]["files"]) == ("repair 1", ["gate.txt"])


def test_a_merge_made_by_hand_counts_as_only_main_if_it_is(here, git, repo, commit):
    here.go("ask done")
    new = commit(repo, "new.txt")
    git("merge", "--no-edit", "main", cwd=here.folder)
    assert here.merging.catch_up(here.task)["kind"] == "main"
    assert workflow.about(here.work, "merge")["main"] == [new]


def test_a_cache_that_cannot_be_deleted_is_replaced_all_the_same(engine, ran, commit, repo, git):
    engine.propose(setup="make ready")
    engine.go("ask done")
    shut = workers.cache_of(engine.folder) / "shut"
    shut.mkdir()
    (shut / "file").touch()
    (shut / "file").chmod(0o444)  # which is enough on Windows
    shut.chmod(0o555)
    commit(repo, "new.txt")
    try:
        engine.merging.catch_up(engine.task)
        engine.merging.check(engine.task)
        assert ran.caches[-1] == ["of 3"]
    finally:
        for place in shut.parent.parent.rglob("shut"):
            place.chmod(0o755)


def test_a_second_setup_that_fails_leaves_the_cache_as_it_was(engine, ran, commit, repo):
    engine.propose(setup="make ready")
    engine.go("ask done")
    commit(repo, "new.txt")
    ran.why = "It ended with 1."
    assert engine.merging.catch_up(engine.task)["passed"]
    ran.why = ""
    engine.merging.check(engine.task)
    assert ran.caches[-1] == ["of 1", "of 2"]


# Work that stays on the laptop is never pushed


@pytest.mark.parametrize("settings", [None, ProjectSettings(), ProjectSettings(local_main="main")])
def test_origin_hears_nothing_of_work_that_stays_here(settings, here, github, origin, git, repo, commit, programs):
    """Not while it's made, brought up to date, merged or tidied up. Also not if a branch called the
    same is on origin, or the project's settings don't know that it stays."""
    if settings:
        save_project("shop", settings)
    git("push", "origin", "main:14-the-gate", cwd=repo)
    git("config", "push.default", "current", cwd=repo)
    before = refs(git, origin)
    here.go("ask done")
    commit(repo, "new.txt")
    here.go()
    here.merging.tidy(here.task)
    assert here.work.task["state"] == "done" and not here.folder.exists()
    assert refs(git, origin) == before and github.asked == []
    talks = {"push", "ls-remote", "pull", "send-pack"}
    assert not [one for one in programs if talks & set(one) or ("fetch" in one and "." not in one)]


def test_a_project_that_stays_here_is_not_pushed_though_the_work_says_so(there, origin, git):
    save_project("shop", ProjectSettings(local_main="main"))
    before = refs(git, origin)
    there.go("place None")
    with pytest.raises(AeError, match="stays on this laptop"):
        there.merging.place(there.task)
    assert refs(git, origin) == before


def test_a_project_that_stays_here_from_now_on_is_not_pushed(there, origin, git):
    there.approved()
    before = refs(git, origin)
    save_project("shop", ProjectSettings(local_main="main"))
    assert there.merging.merge(there.task) is False
    assert "stays on this laptop" in there.held and refs(git, origin) == before


@pytest.mark.parametrize("lands", ["laptop", "", "gitlab"])
def test_the_push_itself_refuses_what_is_not_for_github(lands, here, github, origin, git, repo):
    sha = main_of(git, repo)
    before = refs(git, origin)
    with pytest.raises(AeError, match="doesn't push"):
        merging._push(repo, {"branch": "14", "agreed": {**AGREED, "lands": lands}}, sha)
    assert refs(git, origin) == before


@pytest.mark.parametrize("branch", ["main", "develop", "release/2"])
def test_never_pushes_to_a_branch_that_others_start_from(branch, github, origin, git, repo):
    before = refs(git, origin)
    with pytest.raises(AeError, match="others start from"):
        merging._push(repo, {"branch": branch, "agreed": {**AGREED, "lands": "github"}}, main_of(git, repo))
    assert refs(git, origin) == before


# Merging on GitHub


def test_waits_for_the_checks(there, github):
    there.approved()
    github.rollup = [check(status="QUEUED", conclusion="", began=""), check("Lint")]
    github.each_look = [
        lambda: None,
        lambda: github.rollup.__setitem__(0, check(status="IN_PROGRESS", conclusion="")),
        lambda: github.merges and pytest.fail("merged too early"),
        lambda: github.rollup.__setitem__(0, check()),
    ]
    assert there.merging.merge(there.task)
    assert github.each_look == [] and github.merges == 1


def test_checks_that_never_get_a_machine_are_said_to_be_that(there, github):
    there.approved()
    github.rollup = [check(), check("Windows", "QUEUED", "", "")]
    assert there.merging.merge(there.task) is False
    assert "no machine" in there.held and "Checks / Windows" in there.held
    assert "Nothing is known to be wrong" in there.held
    assert there.work.last["how"] == merging.NO_MACHINE and github.merges == 0
    # Later there is one, and the same yes is enough.
    github.rollup = [check(), check("Windows")]
    there.store.carry_on(there.task)
    there.go()
    assert there.work.task["state"] == "done" and len(github.pulls) == 1


def test_checks_that_never_end_do_not_keep_it(there, github):
    there.approved()
    there.each = 300
    github.rollup = [check(status="IN_PROGRESS", conclusion="")]
    assert there.merging.merge(there.task) is False
    assert "2 hours" in there.held


def test_a_run_that_was_replaced_does_not_count(there, github):
    there.approved()
    github.rollup = [check(began="11:00", ended="11:05"), check(conclusion="CANCELLED")]
    assert there.merging.merge(there.task)


def test_a_run_that_waits_to_begin_counts_over_one_that_failed(there, github):
    there.approved()
    github.rollup = [check(conclusion="FAILURE"), check(status="QUEUED", conclusion="", began="")]
    github.each_look = [lambda: None, lambda: None, lambda: github.rollup.__setitem__(1, check(began="11:00", ended="11:05"))]
    assert there.merging.merge(there.task)


def test_a_cancelled_run_may_end_just_after_the_next_one_began(there, github):
    there.approved()
    github.rollup = [check(conclusion="CANCELLED"), check(began="10:04", ended="10:09")]
    assert there.merging.merge(there.task)


@pytest.mark.parametrize("on, begins", [
    ("on: pull_request", "always"),
    ("on: [push, pull_request]", "always"),
    ("on:\n- push\n- pull_request\njobs:", "always"),
    ("'on':\n  push:\n    branches: [main]\n  pull_request:\njobs:", "always"),
    ("on:\n  pull_request:\n  push:\n    paths: [src/**]", "always"),
    ("on:\n  pull_request:\n    branches: [main, 'release/**']", "always"),
    ("on:\n  pull_request:\n    branches:\n      - main  # ours\n    types: [opened, synchronize]", "always"),
    ("on:\n  pull_request_target:\n    branches: ['**']", "always"),
    ("on: {pull_request: {branches: [main]}}", "always"),
    ("on:\n  pull_request:\n    branches: [develop]", "maybe"),
    ("on:\n  pull_request:\n    branches: ['**', '!main']", "maybe"),
    ("on:\n  pull_request:\n    branches-ignore: [main]", "maybe"),
    ("on:\n  pull_request:\n    paths:\n      - src/**", "maybe"),
    ("on:\n  pull_request:\n    branches: [main]\n    paths-ignore: [docs/**]", "maybe"),
    ("on:\n  pull_request:\n    types: [labeled]", "maybe"),
    ("on: issue_comment\njobs:\n  a:\n    if: github.event.issue.pull_request", "never"),
    ("on: workflow_dispatch\njobs:\n  a:\n    if: github.event_name != 'pull_request'", "never"),
    ("on:\n  push:\n    tags: ['v*']  # not for a pull_request", "never"),
    ("on: pull_request_review", "never"),
    ("", "never"),
])
def test_reads_whether_a_workflow_begins_for_each_pull_request(on, begins):
    assert merging._begins(on, "main") == begins


@pytest.mark.parametrize("address", [
    "https://github.com/Shop/till.git", "git AT github.com:shop/till", "ssh://git AT ssh.github.com:443/shop/till.git/",
    "https://someone AT github.com/shop/till"])
def test_knows_a_place_however_it_is_written(address):
    assert merging._place_of(address.replace(" AT ", "@")) == ("github.com", "shop", "till")


def test_a_push_keeps_no_other_work_in_the_repo_from_its_git(there, github, repo, monkeypatch):
    """The project's own hook for it can run its tests, which takes minutes."""
    really, free = merging._push, []

    def push(main, *given):
        has_it = threading.Event()

        def other():
            with there.merging._git_of(main):
                has_it.set()

        threading.Thread(target=other, daemon=True).start()
        free.append(has_it.wait(60))
        really(main, *given)

    monkeypatch.setattr(merging, "_push", push)
    there.approved()
    there.go()
    assert free == [True] and github.merges == 1


def test_a_fetch_that_a_push_got_in_the_way_of_is_done_again(there, github, monkeypatch):
    """Both change what git here knows of origin, and then the fetch fails though nothing is wrong."""
    really, tried = worktrees._fetch, []

    def fetch(main):
        tried.append(main)
        if len(tried) % 2:
            raise AeError("fetching ref refs/remotes/origin/14-the-gate failed: incorrect old value provided")
        return really(main)

    monkeypatch.setattr(worktrees, "_fetch", fetch)
    there.approved()
    there.go()
    assert github.merges == 1 and not there.held


def test_another_commit_on_the_pull_request_is_not_merged(there, github, colleague, git, commit):
    there.approved()
    before = github.tip("main")

    def pushes():
        git("fetch", cwd=colleague)
        git("switch", "14-the-gate", cwd=colleague)
        commit(colleague, "more.txt")
        git("push", cwd=colleague)

    github.each_look = [pushes]
    assert there.merging.merge(there.task) is False
    assert "another last commit" in there.held and github.tip("main") == before


def test_another_commit_right_before_the_merge_is_not_merged(there, github, programs, colleague, git, commit):
    there.approved()
    before = github.tip("main")

    def pushes():
        git("fetch", cwd=colleague)
        git("switch", "14-the-gate", cwd=colleague)
        commit(colleague, "more.txt")
        git("push", cwd=colleague)

    programs.before["--match-head-commit"] = pushes
    assert there.merging.merge(there.task) is False
    assert "modified" in there.held and github.tip("main") == before


def test_main_on_github_that_moved_on_comes_in_first(there, github, colleague, git, commit):
    there.approved()
    new = push_new(colleague, commit, git)
    assert there.merging.merge(there.task) is False
    assert github.pulls == {} and not there.held
    assert there.work.seen("main")["data"]["main"] == new
    there.go()
    assert there.work.task["state"] == "done" and github.merges == 1


@pytest.mark.parametrize("what", ["pr create", "pr merge"])
def test_an_answer_that_is_lost_does_no_harm(what, there, github):
    there.approved()
    github.loses = what
    there.go()
    assert there.work.task["state"] == "done"
    assert (len(github.pulls), github.merges) == (1, 1)


def test_stopping_ae_while_it_waits_ends_the_wait(there, github):
    there.approved()
    github.rollup = [check(status="IN_PROGRESS", conclusion="")]
    github.each_look = [there.merging.stop.set]
    with pytest.raises(checks.Stopped):
        there.merging.merge(there.task)
    assert there.work.last["state"] == "stopped" and not there.held
    github.rollup = []
    there.again()
    there.go()
    assert there.work.task["state"] == "done" and github.merges == 1


# Killed anywhere, and started again

CHANGES = ("commit-tree", "merge", "push", "create", "update-ref", "remove", "-D")
PARTS = 4  # side by side


def changes_something(args):
    return any(word in args for word in CHANGES) or ("fetch" in args and "." in args)


def all_of_it(engine):
    """Up to the end, and tidied up."""
    engine.go()
    assert engine.work.task["state"] == "done", engine.held
    engine.merging.tidy(engine.task)


@pytest.mark.parametrize("part", range(PARTS))
@pytest.mark.parametrize("lands", ["laptop", "laptop, main elsewhere", "github"])
def test_killed_at_any_moment_it_merges_once(lands, part, engine, github, git, repo, commit, colleague, programs,
                                             home, origin):
    """After each program that changes something, from when main moved on to the end. What's only read
    in between makes no difference, so that's also right before the next one."""
    far = lands == "github"
    engine.propose(lands=lands.split(",")[0])
    engine.go("ask done")
    push_new(colleague, commit, git) if far else commit(repo, "new.txt")
    if "elsewhere" in lands:
        git("switch", "-c", "mine", cwd=repo)
    engine.store.close()
    kept, times = home / "kept", itertools.count()
    places = [engine.path.parent, repo, engine.folder, origin]
    for number, place in enumerate(places):
        shutil.copytree(place, kept / str(number), symlinks=True)

    def fresh():
        engine.store.close()
        for number, place in enumerate(places):
            if place.exists():  # git's own files are read-only, which Windows doesn't delete
                place.rename(kept / f"{number}, before {next(times)}")
            shutil.copytree(kept / str(number), place, symlinks=True)
        github.pulls, github.merges = {}, 0
        programs.clear()
        programs.kill = None
        engine.open()

    def is_right():
        assert (len(github.pulls), github.merges) == ((1, 1) if far else (0, 0))
        place = github.folder if far else repo
        assert git("log", "--format=%s", "main", "--", "gate.txt", cwd=place).count("\n") == 0  # once
        assert git("show", "main:gate.txt", cwd=place) == "shut" and git("show", "main:new.txt", cwd=place) == "x"
        assert not engine.folder.exists() and "14-the-gate" not in git("branch", cwd=repo)

    fresh()
    all_of_it(engine)
    is_right()
    moments = [number for number, args in enumerate(programs, 1) if changes_something(args)]
    assert len(moments) >= 5
    for when in [("before", moments[0]), *(("after", number) for number in moments)][part::PARTS]:
        fresh()
        programs.kill = when
        with pytest.raises(Killed):
            all_of_it(engine)
        programs.kill = None
        engine.again()
        if engine.work.task["state"] == "done":
            engine.merging.tidy(engine.task)
        else:
            all_of_it(engine)
        is_right()


# Tidying up


def test_a_checkout_of_main_that_is_gone_is_said_to_be_that(here, git, repo, home):
    here.approved()
    git("switch", "-c", "mine", cwd=repo)
    git("worktree", "add", str(home / "beside"), "main", cwd=repo)
    shutil.rmtree(home / "beside")
    assert here.merging.merge(here.task) is False
    assert "is gone" in here.held


def test_the_ways_to_make_and_finish_for_the_terminal_are_as_they_were(repo, git, commit):
    save_project("shop", ProjectSettings(local_main="main", install_dependencies=False))
    tree = worktrees.make("shop", "by-hand", lambda line: None)
    commit(tree.folder, "x.txt")
    git("merge", "--ff-only", "by-hand", cwd=repo)
    worktrees.finish(tree, lambda line: None, lambda question, answer: pytest.fail(question), lambda: None)
    assert not tree.folder.exists()


# Work can be switched off at any moment.


def test_what_was_switched_off_before_the_merge_is_not_merged(here, git, repo):
    before = main_of(git, repo)
    here.approved()
    switched_off(here)
    with pytest.raises(AeError, match="switched off"):
        here.merging.merge(here.task)
    assert main_of(git, repo) == before and here.folder.exists()


def test_switching_it_off_while_github_checks_merges_nothing_and_it_can_go_on_later(there, github):
    there.approved()
    github.rollup = [check()]
    github.each_look = [lambda: None, lambda: switched_off(there)]
    with pytest.raises(checks.Stopped, match="switched off"):
        there.merging.merge(there.task)
    assert not github.merges and not there.work.going
    there.go()
    assert not github.merges and there.work.task["state"] == "going"
    switched_on(there.store, there.work.task["conversation"], there.work.task["agreed"])
    there.go()
    assert github.merges == 1 and there.work.task["state"] == "done"


@pytest.mark.parametrize("killed", [False, True])
def test_what_was_merged_as_it_was_switched_off_is_said_to_be_merged(killed, there, github, monkeypatch):
    there.approved()
    really = github._pr_merge

    def merges(*given):
        done = really(*given)
        switched_off(there)
        if killed:
            raise Killed
        return done

    monkeypatch.setattr(github, "_pr_merge", merges)
    if killed:
        with pytest.raises(Killed):
            there.merging.merge(there.task)
        there.again()
    else:
        there.merging.merge(there.task)
    assert github.merges == 1
    there.go()
    assert there.work.task["state"] == "done" and github.merges == 1


def test_once_work_stays_on_this_laptop_what_was_agreed_for_github_is_not_pushed(there, github, git, repo):
    there.approved()
    switched_off(there)
    switched_on(there.store, there.work.task["conversation"], {**there.work.task["agreed"], "lands": "laptop"})
    there.go()
    assert not github.pulls and not github.merges
    assert there.work.task["branch"] not in git("ls-remote", "origin", cwd=repo)
    now = workflow.next_step(there.work)
    assert now.do == workflow.OWNER and now.why == workflow.STAYS_BY_NOW


def test_once_work_stays_on_this_laptop_nothing_for_github_begins_either(there):
    there.store.answer(there.store.ask_about(there.task, "work")["id"], ["yes"])
    switched_on(there.store, there.work.task["conversation"], {**there.work.task["agreed"], "lands": "laptop"})
    assert workflow.why_not_place(there.work) == workflow.next_step(there.work).why == workflow.STAYS_BY_NOW


def test_what_is_switched_off_right_before_a_merge_on_this_laptop_is_not_merged(here, git, repo, monkeypatch):
    here.approved()
    before, really = main_of(git, repo), here.store.start

    def starts(*given, **more):
        attempt = really(*given, **more)
        switched_off(here)
        return attempt

    monkeypatch.setattr(here.store, "start", starts)
    with pytest.raises(checks.Stopped, match="switched off"):
        here.merging.merge(here.task)
    assert main_of(git, repo) == before and not here.work.going
