"""What is merged, pushed and removed, and what the checks have to say of it, with real git."""

import pytest
from merging_tools import check, cut_off, engine, here, loose_file, main_of, push_new, refs, switched_off, there  # noqa: F401
from outside import Killed, colleague, commit, github, programs, ran  # noqa: F401

from ae.errors import AeError
from ae.rules import workflow
from ae.service import checks, merging

pytestmark = pytest.mark.night_on_windows


def test_never_picks_up_a_branch_or_worktree_that_is_there(here, git, repo, commit):
    git("branch", "14-the-gate", cwd=repo)
    git("worktree", "add", "-b", "14-the-gate-2", str(repo.parent / "shop-14-the-gate-2"), cwd=repo)
    here.go("start build")
    assert here.work.task["branch"] == "14-the-gate-3"


def changed(folder, git):
    (folder / "gate.txt").write_text("open\n", encoding="utf-8")


def hidden(folder, git):
    changed(folder, git)
    git("update-index", "--assume-unchanged", "gate.txt", cwd=folder)


def elsewhere(folder, git):
    git("switch", "--quiet", "-c", "elsewhere", cwd=folder)


def half_merged(folder, git):
    git("switch", "--quiet", "-c", "other", "HEAD~1", cwd=folder)
    git("commit", "--allow-empty", "-m", "Other", cwd=folder)
    git("switch", "--quiet", "14-the-gate", cwd=folder)
    git("merge", "--no-commit", "--no-ff", "other", cwd=folder)


@pytest.mark.parametrize("how", [loose_file, changed, hidden, elsewhere, half_merged])
def test_sees_what_no_commit_has(how, here, git):
    here.go("look build")
    how(here.folder, git)
    seen = here.merging.look(here.task)
    assert not seen["passed"] and seen["data"]["why"]


@pytest.mark.parametrize("agreed", [True, False])
def test_the_checks_have_the_network_only_if_that_was_agreed(engine, ran, agreed):
    engine.propose(network=agreed)
    engine.go("start second review")
    assert ran.networks == [agreed]


def test_checks_that_leave_something_behind_fail_and_say_what(here, ran, git):
    here.go("check first review")
    ran.does = lambda folder: loose_file(folder, git)
    seen = here.merging.check(here.task)
    assert not seen["passed"] and "forgotten.txt" in seen["data"]["why"]
    assert not here.work.look["passed"]
    here.go("start fix")  # the review is over all the same, and the builder is told of the file
    assert "forgotten.txt" in workflow.given(here.work)["checks"]["data"]["why"]


def test_a_commit_while_the_checks_run_is_not_what_they_checked(here, ran):
    here.go("check first review")
    before = here.work.sha
    ran.does = lambda folder: here.commit(folder, "more.txt")
    assert not here.merging.check(here.task)["passed"]
    assert here.work.sha != before and not here.work.seen("checks", sha=here.work.sha)


def test_checks_only_what_it_was_asked_to(here, ran):
    here.go("check first review")
    new = here.commit(here.folder, "more.txt")
    assert here.merging.check(here.task)["kind"] == "look"
    assert ran.commands == [] and here.work.sha == new


def test_main_moves_when_it_is_not_checked_out(here, git, repo, commit):
    sha = here.approved()
    git("switch", "-c", "mine", cwd=repo)
    mine = commit(repo, "mine.txt")
    here.go()
    assert main_of(git, repo) == sha
    assert git("rev-parse", "HEAD", cwd=repo) == mine and not (repo / "gate.txt").exists()


def test_main_that_moves_at_the_last_moment_loses_nothing_when_it_is_not_checked_out(here, git, repo, commit, programs):
    here.approved()
    git("switch", "-c", "mine", cwd=repo)
    new, started = [], here.store.start

    def start(*args):
        def moves():
            new.append(commit(repo, "new.txt"))
            git("update-ref", "refs/heads/main", new[0], cwd=repo)

        programs.before["fetch"] = moves
        return started(*args)

    here.store.start = start
    assert here.merging.merge(here.task) is False
    assert new and main_of(git, repo) == new[0]


@pytest.mark.parametrize("how", [checks.Stopped, Killed])
def test_what_cut_off_checks_had_there_is_not_in_the_reviews_way(here, ran, git, how):
    cut_off(here, ran, how, lambda folder: loose_file(folder, git))
    here.merging.look(here.task)
    seen = here.work.seen("checks", sha=here.work.sha)
    assert not seen["passed"] and seen["data"]["cut"] and "forgotten.txt" in seen["data"]["left"]
    assert workflow.next_step(here.work) == workflow.Step("start", "first review")


def test_a_push_never_replaces_a_commit_that_someone_else_put_there(there, github, git, repo, colleague, commit):
    sha = there.approved()
    git("switch", "-c", "14-the-gate", cwd=colleague)
    theirs = commit(colleague, "theirs.txt")
    git("push", "origin", "14-the-gate", cwd=colleague)
    with pytest.raises(AeError, match="couldn't be pushed"):
        merging._push(repo, there.work.task, sha)
    assert git("ls-remote", "origin", "refs/heads/14-the-gate", cwd=repo).split()[0] == theirs


def test_nothing_is_merged_before_its_turn(here, git, repo):
    here.go("start first review")
    before = main_of(git, repo)
    with pytest.raises(AeError, match="comes first"):
        here.merging.merge(here.task)
    assert main_of(git, repo) == before and not here.held


def test_work_never_begins_on_what_someone_put_in_its_worktree(here, git, repo):
    """Or that would be there before the work, where no reviewer looks for it."""
    here.go("place None")
    here.merging.place(here.task)
    here.store._db.execute("UPDATE task SET base = NULL, worktree = NULL, branch = NULL")
    here.commit(here.folder, "theirs.txt")
    with pytest.raises(AeError, match="Someone has worked in"):
        here.merging.place(here.task)
    assert not here.work.task["base"]


def test_another_commit_than_the_approved_one_is_asked_about_again(here, git, repo):
    here.approved()
    before = main_of(git, repo)
    new = here.commit(here.folder, "more.txt")
    assert here.merging.merge(here.task) is False
    assert main_of(git, repo) == before
    assert here.work.sha == new and workflow.next_step(here.work).do == "check"
    with pytest.raises(AeError):
        here.merging.merge(here.task)


def test_main_that_moves_at_the_last_moment_is_not_merged_into(here, git, repo, commit, programs):
    here.approved()
    started = here.store.start

    def start(*args):
        programs.before["--ff-only"] = lambda: commit(repo, "new.txt")
        here.store.start = started
        return started(*args)

    here.store.start = start
    assert here.merging.merge(here.task) is False
    assert not here.held and here.work.last["how"] == merging.MOVED
    assert git("log", "-1", "--format=%s", "main", cwd=repo) == "Change new.txt"
    here.go()
    assert here.work.task["state"] == "done"
    assert len([one for one in here.work.decisions if one["kind"] == "merge" and one["state"] == "answered"]) == 2


def test_main_that_lost_what_the_work_began_from_is_for_the_owner(here, git, repo, commit):
    """Moving it forward would bring back what they took out."""
    commit(repo, "secret.txt")
    here.approved()
    git("reset", "--hard", "HEAD~1", cwd=repo)
    before = main_of(git, repo)
    assert here.merging.merge(here.task) is False
    assert "no longer has" in here.held and main_of(git, repo) == before


def test_a_merge_with_something_added_is_not_only_main(here, git, repo, commit):
    here.go("ask done")
    commit(repo, "new.txt")
    git("merge", "--no-commit", "--no-ff", "main", cwd=here.folder)
    commit(here.folder, "more.txt")
    assert here.merging.catch_up(here.task)["kind"] == "look"
    assert workflow.about(here.work, "merge")["main"] == []


def test_the_setup_runs_again_on_the_new_main_and_not_on_what_an_agent_changed(engine, ran, commit, repo):
    engine.propose(setup="make ready")
    engine.go("ask done")
    commit(repo, "new.txt")
    ran.commands.clear()
    seen = []
    ran.does = lambda folder: seen.append(sorted(path.name for path in folder.iterdir()))
    engine.merging.catch_up(engine.task)
    ((command, folder),) = ran.commands
    assert (command, seen) == ("make ready", [[".git", "new.txt", "readme.txt"]])
    assert folder != engine.folder and not folder.exists()


def test_the_second_setup_gets_nothing_that_the_checks_could_change(engine, ran, commit, repo):
    """It has the network, so what an agent left in the cache could send the owner's files away."""
    engine.propose(setup="make ready")
    engine.go("ask done")
    assert ran.caches == [[], ["of 1"]]
    commit(repo, "new.txt")
    engine.merging.catch_up(engine.task)
    engine.merging.check(engine.task)
    assert ran.caches[2:] == [[], ["of 3"]]  # and the checks have what it fetched


def test_github_gets_one_pull_request_and_squashes_it(there, github, git, origin, repo):
    git("config", "user.email", "me@users.noreply.github.com", cwd=repo)
    git("tag", "-a", "mine", "-m", "Mine", cwd=repo)
    git("config", "push.followTags", "true", cwd=repo)
    github.rollup = [check()]
    before = github.tip("main")
    sha = there.approved()
    assert github.pulls == {} and "14-the-gate" not in refs(git, origin)  # not before the yes
    there.go()
    assert there.work.task["state"] == "done"
    ((number, pull),) = github.pulls.items()
    assert (pull["state"], pull["at"], pull["title"], github.merges) == ("MERGED", sha, "The gate", 1)
    assert git("rev-parse", "main^", cwd=origin) == before
    said = git("log", "-1", "--format=%B", "main", cwd=origin)
    assert said.startswith("The gate (#1)\n\nThe gate shuts by itself.") and "claude" not in said.lower()
    assert "mine" not in refs(git, origin)
    there.merging.tidy(there.task)
    assert not there.folder.exists() and "14-the-gate" not in refs(git, origin)
    assert main_of(git, repo) == github.tip("main")  # the laptop's own came along


def test_the_commit_has_the_address_of_this_repo(there, github, git, repo, monkeypatch):
    monkeypatch.delenv("GIT_AUTHOR_EMAIL")
    git("config", "user.email", "shop@users.noreply.github.com", cwd=repo)
    git("config", "user.email", "github@users.noreply.github.com", cwd=github.folder)
    there.approved()
    there.go()
    assert github.pulls[1]["address"] == "shop@users.noreply.github.com"


@pytest.mark.parametrize("looks", [1, 4])  # ten seconds each. After thirty it's steady, and it waits for sixty
def test_checks_that_show_up_late_are_waited_for(there, github, looks):
    there.approved()
    github.each_look = [*[lambda: None] * looks, lambda: github.rollup.append(check(conclusion="FAILURE"))]
    assert there.merging.merge(there.task) is False
    assert "Checks / Tests" in there.held and github.merges == 0


@pytest.mark.parametrize("first", [check(conclusion="FAILURE"), check(status="IN_PROGRESS", conclusion="")])
def test_of_two_runs_side_by_side_the_worst_counts(first, there, github):
    """Such as one for the push and one for the pull request, which are called the same."""
    there.approved()
    there.each = 300
    github.rollup = [first, check(began="10:01")]
    assert there.merging.merge(there.task) is False
    assert there.held and github.merges == 0


def test_a_job_that_waits_for_another_is_waited_for(there, github):
    """It only shows once that's over, and for a moment everything looks done."""
    there.approved()
    github.rollup = [check()]
    github.each_look = [lambda: None, lambda: None, lambda: github.rollup.append(check("Last", conclusion="FAILURE"))]
    assert there.merging.merge(there.task) is False
    assert "Checks / Last" in there.held and github.merges == 0


@pytest.mark.parametrize("on, merges", [
    ("on: pull_request", False), ("on:\n  pull_request:\n    paths: [src/**]", True), ("on:\n  schedule: []", True)])
def test_a_repo_with_checks_that_never_show_is_not_merged_unchecked(on, merges, there, github, repo, commit, git):
    (repo / ".github" / "workflows").mkdir(parents=True)
    commit(repo, ".github/workflows/checks.yml", on)
    git("push", cwd=repo)
    there.each = 100
    there.approved()
    assert there.merging.merge(there.task) is merges
    assert github.merges == merges and (merges or "machine" in there.held)


def test_an_older_merge_of_the_same_branch_is_not_this_one(there, github, repo, git):
    there.approved()
    github._pr_create([], {"--head": "14-the-gate", "--base": "main", "--title": "Before"}, "")
    github.pulls[1].update(state="MERGED", at=main_of(git, repo))
    assert there.merging.merge(there.task)
    assert (github.merges, github.pulls[2]["state"]) == (1, "MERGED")


@pytest.mark.parametrize("lands", ["laptop", "github"])
def test_what_the_owner_merged_by_hand_is_not_merged_once_more(lands, engine, github, git, repo):
    engine.propose(lands=lands)
    sha = engine.approved()
    if lands == "github":
        github.state = "BLOCKED"
        engine.each = 100
        assert engine.merging.merge(engine.task) is False
        github._pr_merge(["pr", "merge", "1", "--squash"], {
            "--match-head-commit": sha, "--subject": "By hand", "--author-email": ""}, "")
        engine.store.carry_on(engine.task)
    else:
        git("merge", "--no-ff", "--no-edit", "14-the-gate", cwd=repo)
    asked = len(engine.work.decisions)
    engine.go()
    assert engine.work.task["state"] == "done" and len(engine.work.decisions) == asked
    assert (len(github.pulls), github.merges) == ((1, 1) if lands == "github" else (0, 0))


def test_nothing_goes_to_a_second_place_that_origin_pushes_to(there, github, git, repo, home):
    git("init", "--bare", str(home / "elsewhere.git"), cwd=home)
    there.approved()
    git("remote", "set-url", "--add", "--push", "origin", (home / "elsewhere.git").as_posix(), cwd=repo)
    assert there.merging.merge(there.task) is False
    assert "elsewhere" in there.held and refs(git, home / "elsewhere.git") == ""


def test_nothing_goes_anywhere_if_one_of_two_places_is_not_origin(there, github, origin, git, repo, home):
    git("init", "--bare", str(home / "elsewhere.git"), cwd=home)
    there.approved()
    before = refs(git, origin)
    for place in (git("remote", "get-url", "origin", cwd=repo), (home / "elsewhere.git").as_posix()):
        git("remote", "set-url", "--add", "--push", "origin", place, cwd=repo)
    assert there.merging.merge(there.task) is False
    assert "elsewhere" in there.held and refs(git, origin) == before and refs(git, home / "elsewhere.git") == ""


def test_an_origin_on_another_server_than_gh_is_refused(there, github, git, repo):
    there.approved()
    name = "/".join(merging._place_of(git("remote", "get-url", "origin", cwd=repo))[1:])
    git("remote", "set-url", "origin", f"https://git.example/{name}.git", cwd=repo)
    with pytest.raises(AeError, match="origin is on git.example"):
        merging._repo_of(repo)


def test_tidying_up_runs_nothing_of_a_repo_that_was_planted(here, git, home):
    """Its own settings can name a program that git runs when it looks in there."""
    here.approved()
    here.go()
    inner, ran = here.folder / "inner", home / "it-ran"
    git("init", str(inner), cwd=here.folder)
    git("commit", "--allow-empty", "-m", "One", cwd=inner)
    script = home / "watch.sh"
    script.write_text(f'#!/bin/sh\ntouch "{ran.as_posix()}"\n', encoding="utf-8")
    script.chmod(0o755)
    git("update-index", "--add", "--cacheinfo", f"160000,{git('rev-parse', 'HEAD', cwd=inner)},inner", cwd=here.folder)
    git("config", "core.fsmonitor", script.as_posix(), cwd=inner)
    with pytest.raises(AeError, match="submodules"):
        here.merging.tidy(here.task)
    assert here.folder.exists() and not ran.exists()


@pytest.mark.parametrize("how, says", [
    (lambda github: github.rollup.append(check(conclusion="FAILURE")), "failed on GitHub"),
    (lambda github: github.rollup.append(
        {"__typename": "StatusContext", "context": "Preview", "state": "ERROR", "startedAt": "2026"}), "Preview"),
    (lambda github: github.pulls[1].update(state="CLOSED"), "closed"),
    (lambda github: github.pulls[1].update(baseRefName="other"), "goes into other"),
    (lambda github: github.pulls[1].update(isDraft=True), "draft"),
    (lambda github: github.pulls[1].update(reviewDecision="CHANGES_REQUESTED"), "asked for changes"),
    (lambda github: setattr(github, "state", "BLOCKED"), "doesn't let"),
    (lambda github: setattr(github, "down", "pr view"), "no network"),
])
def test_says_why_github_would_not_merge_it(how, says, there, github):
    there.approved()
    github.each_look = [lambda: how(github)]
    before = github.tip("main")
    assert there.merging.merge(there.task) is False
    assert says in there.held and github.tip("main") == before
    assert workflow.next_step(there.work).do == "owner"


def test_where_somebody_else_has_to_review_it_ae_waits_for_that_and_holds_nothing(there, github):
    """The project's own rules ask for it, so it's no failure and no question."""
    there.approved()
    github.each_look = [lambda: github.pulls[1].update(reviewDecision="REVIEW_REQUIRED")]
    before = github.tip("main")
    assert there.merging.merge(there.task) is False
    assert (there.held, github.merges, github.tip("main"), there.work.last["how"]) == ("", 0, before, merging.NEEDS_REVIEW)
    assert "review pull request 1" in there.work.last["why"] and not [one for one in there.work.decisions if one["state"] == "open"]
    github.pulls[1].update(reviewDecision="APPROVED")
    assert there.merging.merge(there.task)
    assert there.work.task["state"] == "done" and len(github.pulls) == 1


def test_main_that_moves_while_the_checks_run_is_asked_about_again(there, github, colleague, git, commit):
    there.approved()
    github.each_look = [lambda: push_new(colleague, commit, git)]
    assert there.merging.merge(there.task) is False
    assert (github.merges, there.held, there.work.last["how"]) == (0, "", merging.MOVED)
    there.go()
    assert there.work.task["state"] == "done" and len(github.pulls) == 1
    assert len([one for one in there.work.decisions if one["kind"] == "merge" and one["state"] == "answered"]) == 2


def test_says_so_if_something_else_came_onto_main_as_it_merged(there, github, programs, colleague, git, commit):
    """GitHub itself only makes sure of the commit that's merged, not of what main has by then."""
    there.approved()
    programs.before["--match-head-commit"] = lambda: push_new(colleague, commit, git)
    assert there.merging.merge(there.task)
    assert "isn't only this" in there.work.seen("merged")["data"]["also"]


def test_a_pull_request_from_someone_elses_copy_is_not_ours(there, github):
    sha = there.approved()
    github._pr_create([], {"--head": "14-the-gate", "--base": "main", "--title": "Not ours"}, "")
    github.pulls[1].update(isCrossRepository=True, state="MERGED", at=sha)
    assert there.merging.merge(there.task)
    assert github.pulls[2]["state"] == "MERGED"


def test_refuses_if_gh_works_on_another_repo_than_origin(there, github):
    there.approved()
    github.name = "someone-else/shop"
    assert there.merging.merge(there.task) is False
    assert "someone-else/shop" in there.held and github.pulls == {}


@pytest.mark.parametrize("when", ["before", "after"])
def test_killed_while_the_worktree_is_made_it_makes_one(when, here, git, repo, programs):
    here.go("place None")
    done = len(programs)
    here.merging.place(here.task)
    moments = [number for number, args in enumerate(programs[done:], 1) if "add" in args]
    git("worktree", "remove", "--force", str(here.folder), cwd=repo)
    git("branch", "-D", "14-the-gate", cwd=repo)
    here.store._db.execute("UPDATE task SET base = NULL, worktree = NULL, branch = NULL")
    programs.clear()
    programs.kill = (when, *moments)
    with pytest.raises(Killed):
        here.merging.place(here.task)
    programs.kill = None
    here.again()
    here.go("start build")
    # Only in the moment before ae could mark it as its own is another one made.
    assert here.work.task["branch"] == {"before": "14-the-gate", "after": "14-the-gate-2"}[when]


def test_a_worktree_with_something_left_in_it_stays(here):
    here.approved()
    here.go()
    (here.folder / "forgotten.txt").write_text("x", encoding="utf-8")
    with pytest.raises(AeError, match="forgotten.txt"):
        here.merging.tidy(here.task)
    assert (here.folder / "forgotten.txt").exists()


def test_a_worktree_stays_until_its_work_is_merged(here):
    here.go("ask done")
    with pytest.raises(AeError, match="isn't merged"):
        here.merging.tidy(here.task)
    assert here.folder.exists()


def test_what_is_switched_off_as_it_is_pushed_gets_no_pull_request(there, github, programs):
    there.approved()
    programs.before["push"] = lambda: switched_off(there)
    with pytest.raises(checks.Stopped, match="switched off"):
        there.merging.merge(there.task)
    assert not github.pulls and not github.merges


def test_what_is_switched_off_before_the_push_is_not_pushed(there, github, git, repo):
    there.approved()
    switched_off(there)
    with pytest.raises(AeError, match="switched off"):
        there.merging._land_on_github(there.work, repo, there.merging._base(there.work.task, repo), there.work.sha)
    assert there.work.task["branch"] not in git("ls-remote", "origin", cwd=repo) and not github.pulls
