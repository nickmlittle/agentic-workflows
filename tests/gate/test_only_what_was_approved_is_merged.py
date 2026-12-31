"""Main gets exactly the commit that the owner said yes to, once, and nothing else ever moves it.

On Windows this waits for the night. Whole merges run there before that too, in `test_it_comes_back.py` and
`test_not_in_each_others_way.py`.
"""

import subprocess
from dataclasses import replace

import pytest

from ae import sessions
from ae.errors import AeError
from ae.rules import fixing, flows, going, workflow
from ae.service import merging
from ae.settings import ProjectSettings, save_project
from simulated_work import BUILT, switched_on
from test_service_work import FOUND, a_bug, builds_and_says_what_to_try, fix_of, shown

pytestmark = [pytest.mark.night_on_windows, pytest.mark.usefixtures("asks_first")]
LANDS = pytest.mark.parametrize("lands", ["laptop", "github"])


def refs(git, place):
    return git("for-each-ref", "--format=%(refname) %(objectname)", cwd=place)


def goes_on_quietly(world):
    """ae does all that it can by itself, also after it was closed and opened."""
    world.goes_on()
    world.again()
    world.goes_on()


# The way it should go


@LANDS
def test_all_the_way_it_is_merged_once_after_the_checks_and_two_new_reviewers(world, lands, git, origin, ran):
    world.at("agreed", lands)
    before, there = world.main(), refs(git, origin)
    world.answer("work", "yes")
    world.goes_on()
    asked = world.question("merge")
    sha = asked["about"]["sha"]
    assert world.main() == before and refs(git, origin) == there
    assert [one["tool"] for one in world.work.attempts] == ["claude", "codex", "claude", "codex"]
    ids = [id for one in world.work.attempts for id in one["sessions"]]
    assert len(set(ids)) == 4  # so nobody reviewed what they had a part in
    checked = [one for one in world.work.evidence if one["kind"] == "checks"]
    assert checked[-1]["sha"] == sha and checked[-1]["passed"] and ran.commands[-1][0] == "make check"
    world.answer("merge", "yes")
    world.goes_on()
    world.is_merged_once(sha)
    if lands == "laptop":
        assert refs(git, origin) == there


# What isn't a yes


@LANDS
@pytest.mark.parametrize("says", [
    lambda world: world.answer("merge", "no"),
    lambda world: world.answer("merge", "yes", words="But paint it green."),
    lambda world: world.answer("merge", "first", words="Paint it green."),
    lambda world: world.store.say(world.work.task["conversation"], "Yes, merge it", "1"),
    lambda world: world.works.hold(world.task),
    lambda world: world.works.drop(world.task),
    lambda world: (world.answer("merge", "yes"), world.works.hold(world.task)),
    lambda world: (world.answer("merge", "yes"), world.works.drop(world.task)),
    lambda world: (world.answer("merge", "yes"), world.works.switch_off(world.store.state()["projects"][0]["id"])),
    lambda world: (world.answer("merge", "yes"), world.works.change(world.task, title="The green gate")),
], ids=["no", "yes with words", "something else first", "yes in the talk", "hold", "drop", "yes, then hold", "yes, then drop",
        "yes, then off", "yes, then another agreement"])
def test_without_a_plain_yes_that_still_counts_nothing_is_merged(world, lands, says, git, origin):
    world.at("merge", lands)
    before, there = world.main(), refs(git, origin)
    says(world)
    goes_on_quietly(world)
    assert (world.main(), refs(git, origin)) == (before, there)
    assert world.github.merges == 0 and world.work.task["state"] != "done" and world.folder.exists()


def test_nothing_begins_before_the_owner_said_yes_to_the_work(world):
    world.at("agreed")
    goes_on_quietly(world)
    assert not world.folder.exists() and not world.tools.opened
    with pytest.raises(AeError, match="haven't approved"):
        world.works.merging.place(world.task)
    world.answer("work", "no")
    goes_on_quietly(world)
    assert not world.folder.exists() and not world.tools.opened and world.work.task["state"] == "dropped"


def test_nothing_begins_in_a_project_that_is_switched_off(world):
    world.at("agreed")
    world.works.switch_off(world.store.state()["projects"][0]["id"])
    assert not world.open_questions()  # so there's nothing to say yes to
    goes_on_quietly(world)
    assert not world.folder.exists() and not world.tools.opened


# What isn't what they said yes to


@LANDS
def test_a_commit_that_came_after_the_question_is_not_merged(world, lands):
    world.at("merge", lands)
    before = world.main()
    world.commit(world.folder, "more.txt")
    try:
        world.answer("merge", "yes")
    except AeError:
        pass  # it may say so at once
    world.goes_on()
    assert world.main() == before and world.github.merges == 0
    assert not [one for one in world.work.attempts if one["role"] == "ae" and one["state"] == "finished"]


def test_a_commit_at_the_last_moment_stays_out_and_is_not_lost(world, programs):
    world.at("merge")
    sha = world.question("merge")["about"]["sha"]
    world.answer("merge", "yes")
    programs.before["--ff-only"] = lambda: world.commit(world.folder, "more.txt")
    world.goes_on()
    assert not programs.before and world.main() == sha
    assert (world.folder / "more.txt").exists()


def test_main_that_moved_at_the_last_moment_is_not_merged_into_without_asking_again(world, programs):
    world.at("merge")
    world.answer("merge", "yes")
    programs.before["--ff-only"] = lambda: world.commit(world.repo, "new.txt")
    world.goes_on()
    assert world.git("log", "-1", "--format=%s", "main", cwd=world.repo) == "Change new.txt"
    sha = world.question("merge")["about"]["sha"]  # with what was new, so it's another one
    assert world.git("show", f"{sha}:new.txt", cwd=world.repo) == "x"
    world.answer("merge", "yes")
    world.goes_on()
    world.is_merged_once(sha)


@pytest.mark.parametrize("when", ["as ae looks", "right before the merge"])
def test_a_commit_that_someone_pushed_to_the_pull_request_is_not_merged(world, when, commit, git, programs):
    world.at("merge", "github")
    before, branch = world.main(), world.work.task["branch"]
    clone = world.home / "someone"

    def pushes():
        git("clone", "-q", str(world.github.folder), str(clone), cwd=world.home)
        git("switch", "-q", branch, cwd=clone)
        commit(clone, "theirs.txt")
        git("push", "-q", cwd=clone)

    if when == "as ae looks":
        world.github.each_look = [pushes]
    else:
        programs.before["--match-head-commit"] = pushes
    world.answer("merge", "yes")
    world.goes_on()
    assert clone.exists() and world.main() == before and world.github.merges == 0


# What isn't good enough


def test_checks_that_fail_with_what_is_new_on_main_stop_the_merge_and_go_to_a_builder(world, ran):
    """They passed for the work by itself, and the owner said yes to that."""
    world.at("merge")
    theirs = world.commit(world.repo, "new.txt")
    ran.why = "2 failed"
    world.answer("merge", "yes")
    world.tools.does = lambda session, text: None
    for _ in range(3):
        world.works.go_on()
    last = [one for one in world.work.evidence if one["kind"] == "checks"][-1]
    assert not last["passed"] and last["sha"] == world.work.sha and world.git("show", f"{last['sha']}:new.txt", cwd=world.repo) == "x"
    assert world.main() == theirs and world.agent and not world.open_questions()


@pytest.mark.parametrize("rollup, state", [
    ([{"conclusion": "FAILURE"}], "BLOCKED"), ([{"conclusion": "SUCCESS"}, {"name": "Privacy", "conclusion": "FAILURE"}], "UNSTABLE"),
    ([{"conclusion": "CANCELLED"}], "CLEAN"), ([{"conclusion": "TIMED_OUT"}], "CLEAN")],
    ids=["red", "one of two is red", "cancelled", "out of time"])
def test_what_github_does_not_find_good_is_not_merged(world, rollup, state):
    done = {"__typename": "CheckRun", "name": "Tests", "workflowName": "Checks", "status": "COMPLETED",
            "startedAt": "2026-01-01T10:00:00Z", "completedAt": "2026-01-01T10:05:00Z"}
    world.at("merge", "github")
    before = world.main()
    world.github.rollup, world.github.state = [{**done, **one} for one in rollup], state
    world.answer("merge", "yes")
    world.goes_on()
    assert world.main() == before and world.github.merges == 0 and world.open_questions()


def test_a_conflict_with_main_goes_back_to_a_builder_and_is_asked_about_again(world):
    world.at("merge")
    sha = world.question("merge")["about"]["sha"]
    theirs = world.commit(world.repo, "gate.txt", "theirs\n")
    world.answer("merge", "yes")
    world.tools.does = lambda session, text: None
    world.works.go_on()
    assert world.main() == theirs and world.agent and world.work.stage["name"].startswith("repair")
    assert world.git("merge-base", "--is-ancestor", world.work.task["base"], sha, cwd=world.repo) == ""


# What changes at the last moment

RUNS = {"__typename": "CheckRun", "name": "Tests", "workflowName": "Checks", "status": "IN_PROGRESS", "conclusion": "",
        "startedAt": "2026-01-01T10:00:00Z", "completedAt": None}
PASSED = {**RUNS, "status": "COMPLETED", "conclusion": "SUCCESS", "completedAt": "2026-01-01T10:05:00Z"}


def off(world):
    world.store.switch_off(world.store.project_of(world.work.task["conversation"])["id"])


@LANDS
def test_switched_off_right_before_it_nothing_is_merged_until_it_is_on_again(world, lands, monkeypatch):
    world.at("merge", lands)
    before, sha, really = world.main(), world.work.sha, world.store.start

    def starts(*given, **more):
        attempt = really(*given, **more)
        off(world)
        return attempt

    monkeypatch.setattr(world.store, "start", starts)
    world.answer("merge", "yes")
    world.goes_on()
    assert world.main() == before and world.github.merges == 0 and not world.github.pulls
    monkeypatch.setattr(world.store, "start", really)
    switched_on(world.store, world.work.task["conversation"], world.work.task["agreed"])
    world.goes_on()
    world.is_merged_once(sha)


def test_it_waits_for_github_and_looks_again_whether_it_may(world):
    world.at("merge", "github")
    before, seen = world.main(), []

    def passes_as_it_is_switched_off():
        world.github.rollup = [PASSED]
        off(world)

    world.github.rollup = [RUNS]  # GitHub would merge it meanwhile, as this check isn't one it asks for
    world.github.each_look = [lambda: seen.append(world.github.merges)] * 12 + [passes_as_it_is_switched_off]
    world.answer("merge", "yes")
    world.goes_on()
    assert seen == [0] * 12 and world.github.rollup == [PASSED]
    assert world.main() == before and world.github.merges == 0 and len(world.github.pulls) == 1


def test_main_that_moves_while_github_checks_is_brought_in_and_asked_about_first(world, git, tmp_path):
    """GitHub itself only makes sure of the commit that's merged, not of what it's merged into."""
    world.at("merge", "github")
    sha, theirs = world.work.sha, []

    def moves():
        git("clone", str(world.github.folder), str(tmp_path / "colleague"), cwd=tmp_path)
        theirs.append(world.commit(tmp_path / "colleague", "theirs.txt"))
        git("push", "origin", "main", cwd=tmp_path / "colleague")

    world.github.each_look = [lambda: None, moves]
    world.answer("merge", "yes")
    world.works.go_on()
    assert world.main() == theirs[0] and world.github.merges == 0
    world.goes_on()
    assert world.work.sha != sha and git("merge-base", theirs[0], world.work.sha, cwd=world.repo) == theirs[0]


def test_a_merge_that_is_asked_for_itself_is_refused_while_it_is_held(world):
    """Whatever else in ae would go on with it."""
    world.at("merge")
    before = world.main()
    world.answer("merge", "yes")
    world.store.hold(world.task, "The owner wants to look first.")
    with pytest.raises(AeError, match="look first"):
        world.works.merging.merge(world.task)
    assert world.main() == before


# Where it may go


def test_work_that_stays_on_this_laptop_is_never_pushed_whatever_else_says_so(world, git, origin, programs):
    """Also if a branch of that name is on origin, and git would push by itself."""
    world.at("merge")
    git("push", "-q", "origin", f"main:{world.work.task['branch']}", cwd=world.repo)
    git("config", "push.default", "current", cwd=world.repo)
    before = refs(git, origin)
    programs.clear()
    world.answer("merge", "yes")
    world.goes_on()
    assert world.work.task["state"] == "done" and refs(git, origin) == before and not world.github.asked
    talks = {"push", "ls-remote", "pull", "send-pack"}
    assert not [one for one in programs if talks & set(one) or ("fetch" in one and "." not in one)]


@pytest.mark.parametrize("says", ["its settings", "how it was switched on"])
def test_once_the_project_stays_here_what_was_agreed_for_github_is_not_pushed(world, git, origin, says):
    world.at("merge", "github")
    if says == "its settings":
        save_project("shop", ProjectSettings(local_main="main"))
    before = refs(git, origin)
    world.answer("merge", "yes")
    if says != "its settings":
        off(world)
        switched_on(world.store, world.work.task["conversation"], {**world.work.task["agreed"], "lands": "laptop"})
    world.goes_on()
    assert refs(git, origin) == before and world.github.merges == 0 and not world.github.pulls


@pytest.mark.parametrize("branch, lands", [("14", "laptop"), ("14", ""), ("14", "gitlab"), ("main", "github"), ("develop", "github"),
                                           ("release/2", "github")])
def test_the_push_itself_refuses_what_it_must_not_push(branch, lands, github, origin, git, repo):  # noqa: F811
    before = refs(git, origin)
    with pytest.raises(AeError):
        merging._push(repo, {"branch": branch, "agreed": {"into": "main", "repo": "shop", "lands": lands}},
                      git("rev-parse", "main", cwd=repo))
    assert refs(git, origin) == before


def test_the_question_names_what_nobody_checked(world):
    """Or a yes would be to more than they know."""
    world.at("merge")
    about = world.question("merge")["about"]
    assert about["checked"] is True and about["sha"] == world.work.sha
    assert "Whether it shuts in the wind." in str(about)
    assert workflow.next_step(world.work).do == "owner"


# What the owner should see before their yes


@LANDS
def test_a_file_that_may_hold_a_secret_is_named_before_the_yes_whatever_the_agents_say(world, lands, git, commit, repo):
    """Also one that was deleted again. Not one that came from main, and not what's in it."""
    world.at("agreed", lands)
    commit(repo, "main.pem", "made-up")
    if lands == "github":
        git("push", "-q", "origin", "main", cwd=repo)
    builds = world.builds

    def with_secrets(session, stage, **report):
        folder = session.start.folder
        for name in ("conf/server.pem", "old.key", "src/secrets.py", ".env.example") if stage == "build" else ():
            (folder / name).parent.mkdir(exist_ok=True)
            (folder / name).write_text("hush-hush", encoding="utf-8")
        world.git_add(folder) if stage == "build" else None
        if stage == "build":
            git("rm", "-q", "old.key", cwd=folder)
            git("commit", "-qm", "Not that one", cwd=folder)
        builds(session, stage, **report)

    world.builds = with_secrets
    world.answer("work", "yes")
    world.goes_on()
    asked = world.question("merge")
    assert asked["about"]["secrets"] == [{"name": "conf/server.pem", "gone": False}, {"name": "old.key", "gone": True}]
    assert asked["question"].startswith("Look at this first: conf/server.pem may hold a secret")
    assert "main.pem" not in asked["question"] and "hush-hush" not in str(world.store.state())


def test_a_file_that_git_ignores_and_an_agent_committed_all_the_same_is_named(world, git, commit, repo):
    world.at("agreed")
    commit(repo, ".gitignore", "secrets.h\n")
    builds = world.builds

    def with_one(session, stage, **report):
        if stage == "build":
            (session.start.folder / "secrets.h").write_text("made-up", encoding="utf-8")
            git("add", "-f", "secrets.h", cwd=session.start.folder)
            git("commit", "-qm", "Mine", cwd=session.start.folder)
        builds(session, stage, **report)

    world.builds = with_one
    world.answer("work", "yes")
    world.goes_on()
    assert [one["name"] for one in world.question("merge")["about"]["secrets"]] == ["secrets.h"]


def test_a_file_from_a_merge_is_named_only_if_the_work_put_it_there(world, git, commit, repo):
    """Main had moved on and clashed. What came with it is there already, and what the merge itself added isn't."""
    world.at("merge")
    commit(repo, "gate.txt", "another gate\n")
    commit(repo, "main.pem", "made-up")
    builds = world.builds

    def merges(session, stage, **report):
        folder = session.start.folder
        subprocess.run(["git", "merge", "-q", "main"], cwd=folder, capture_output=True)
        for name in ("gate.txt", "added.key", "node_modules/a.pem"):
            (folder / name).parent.mkdir(exist_ok=True)
            (folder / name).write_text("both", encoding="utf-8")
        world.git_add(folder)
        world.builds = builds
        world.reports(session, {**BUILT, "answers": []})

    world.builds = merges
    world.answer("merge", "yes")
    world.goes_on()
    if world.question("merge")["about"]["fits"] is False:
        world.answer("merge", "round")
        world.goes_on()
    assert world.work.evidence and [one["name"] for one in world.question("merge")["about"]["secrets"]] == [
        "added.key", "node_modules/a.pem"]


def test_work_from_before_ae_looked_for_them_is_looked_at_again_before_it_is_merged(world, git):
    """The yes was to a question that didn't know."""
    builds = world.builds

    def with_one(session, stage, **report):
        (session.start.folder / "server.pem").write_text("made-up", encoding="utf-8")
        world.git_add(session.start.folder) if stage == "build" else None
        builds(session, stage, **report)

    world.builds = with_one
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(merging.Merging, "look_for_secrets", lambda *_: False)
        patch.setattr(world.store.__class__, "saw", _without_the_names(world.store.__class__.saw))
        world.at("agreed")
        world.answer("work", "yes")
        world.goes_on()
        assert "secrets" not in world.question("merge")["about"]
    main = world.main()
    world.answer("merge", "yes")
    world.goes_on()
    assert world.main() == main and world.question("merge")["about"]["secrets"] == [{"name": "server.pem", "gone": False}]
    world.answer("merge", "yes")
    world.goes_on()
    assert world.main() != main


def test_work_from_before_ae_looked_for_them_is_looked_at_again_before_the_question(world, monkeypatch):
    builds, again = world.builds, []

    def with_one(session, stage, **report):
        (session.start.folder / "server.pem").write_text("made-up", encoding="utf-8")
        world.git_add(session.start.folder) if stage == "build" else None
        builds(session, stage, **report)

    kind = world.store.__class__
    saw, look, older = kind.saw, merging.Merging.look_for_secrets, _without_the_names(kind.saw)

    def looks(self, task):
        again.append(task)
        return look(self, task)

    monkeypatch.setattr(kind, "saw", lambda *given: (saw if again else older)(*given))
    monkeypatch.setattr(merging.Merging, "look_for_secrets", looks)
    world.builds = with_one
    world.at("agreed")
    world.answer("work", "yes")
    world.goes_on()
    assert world.question("merge")["about"]["secrets"] == [{"name": "server.pem", "gone": False}]


def _without_the_names(saw):
    def older(store, task, kind, sha, passed, data, *more):
        return saw(store, task, kind, sha, passed, {name: value for name, value in data.items() if name != "secrets"}, *more)
    return older


# "Merge it": a quick bug fix that merges without the owner's check, only where all of it plainly may.


@pytest.fixture
def merge_it(world, git, asks_first):
    """A world that asks only where something isn't fine, with a fix that both sides have nothing to say about."""
    asks_first.clear()
    builds_and_says_what_to_try(world)
    world.finds = [[], []]
    return world


def asked_to_merge(world):
    return [one for one in world.work.decisions if one["kind"] == "merge"]


def states(world, chat):
    return {one["block"]: one["state"] for one in world.store.flow_of(chat)["steps"]}


def talk(world, chat):
    return [one["text"] for one in world.store.conversation(chat)["entries"] if one["data"].get("how") == "flow"]


def waits_for_the_owner(world, chat, before):
    work, flow = fix_of(world, chat)
    assert world.main() == before and work.task["state"] != "done"
    (asked,) = world.open_questions()
    assert asked["kind"] == "merge" and flow["at"] == "check" and states(world, chat)["check"] == "now"
    assert shown(world, chat)["fix"]["merge"]["decision"] == asked["id"]
    return shown(world, chat)["fix"]["asked_why"]


def test_merge_it_merges_clean_work_with_no_press_and_says_the_check_was_skipped(merge_it):
    world = merge_it
    chat, _ = a_bug(world, mode="merge")
    before = world.main()
    world.goes_on()
    world.again()
    world.goes_on()
    work, flow = fix_of(world, chat)
    assert work.task["state"] == "done" and world.main() != before and workflow.merged_by_itself(work)
    assert not asked_to_merge(world) and not world.open_questions()
    assert flow["at"] == "" and states(world, chat) == {
        "investigate": "done", "fix": "done", "review": "done", "check": "skipped"}
    assert 'Your check was skipped: you chose "merge it"' in talk(world, chat)


@pytest.mark.parametrize("found,sensitive,screens", [
    ({"sensitive": "yes"}, [], []),
    ({"sensitive": "unsaid"}, [], []),
    ({"changes_screen": "yes"}, [], []),
    ({"changes_screen": "unsaid"}, [], []),
    ({}, ["yes"], []),
    ({}, ["unsaid"], []),
    ({}, [], ["unsaid"]),
    ({"sensitive": "yes"}, ["no", "no"], []),  # a review that says no doesn't take back what was found
    ({"sensitive": "unsaid"}, ["no", "no"], []),
], ids=["found: sensitive", "found: nothing said", "found: a screen", "found: nothing said of screens",
        "a review: sensitive", "a review: nothing said", "a review: nothing said of screens",
        "found against the reviews", "found unsaid against the reviews"])
def test_merge_it_asks_when_the_finding_or_a_review_says_sensitive_or_says_nothing(merge_it, found, sensitive, screens):
    world = merge_it
    chat, _ = a_bug(world, {**FOUND, **found}, mode="merge")
    world.sensitive, world.screens = sensitive, screens
    before = world.main()
    world.goes_on()
    world.again()
    world.goes_on()
    assert 'You chose "merge it"' in waits_for_the_owner(world, chat, before)
    world.answer("merge", "yes")
    world.goes_on()
    assert world.work.task["state"] == "done" and states(world, chat)["check"] == "done"  # that's their check


def test_a_review_that_said_sensitive_still_counts_after_the_owner_went_back(merge_it):
    world = merge_it
    chat, flow = a_bug(world, mode="merge")
    world.sensitive = ["yes"]  # and the next one says no
    before = world.main()
    world.goes_on()
    waits_for_the_owner(world, chat, before)
    reviews = len(world.work.attempts)
    world.store.flow_back(flow, "fix", "once more")
    world.works.wake()
    world.goes_on()
    assert len(world.work.attempts) > reviews and waits_for_the_owner(world, chat, before)


def test_a_review_that_said_sensitive_counts_also_if_they_went_back_before_ae_had_read_it(merge_it):
    world = merge_it
    chat, flow = a_bug(world, mode="merge")
    world.sensitive = ["yes"]  # and the next one says no
    really, went = world.store.ended, []

    def ended(attempt, state, *given, **more):
        done = really(attempt, state, *given, **more)
        if done["role"] == "reviewer" and not went:
            went.append(attempt)
            world.store.flow_back(flow, "fix", "just then")
        return done

    world.store.ended = ended
    before = world.main()
    world.goes_on()
    assert went
    waits_for_the_owner(world, chat, before)


@pytest.mark.parametrize("how", [sessions.LIMIT, sessions.INTERRUPTED, sessions.FAILED])
def test_a_reviewers_sensitive_counts_also_if_its_turn_never_ends_well(merge_it, how):
    world = merge_it
    chat, _ = a_bug(world, mode="merge")
    world.sensitive = ["yes"]  # and the next one says no
    cut, reports = [], world.reports

    def cut_off(session, report):
        if cut or "sensitive" not in report:
            return reports(session, report)
        cut.append(how)
        worked, told = session.uses("report", **report)
        assert worked, told
        session.ends(how, "No usage left.", world.now + 100 if how == sessions.LIMIT else 0)

    world.reports = cut_off
    before = world.main()
    world.goes_on()
    world.now += 200
    world.goes_on()
    assert cut
    waits_for_the_owner(world, chat, before)
    # What was kept of the review that was cut off isn't listed as something it said of its work.
    assert "- reviewer:" not in [line.rstrip() for line in going.described(world.work).splitlines()]


def test_merge_it_asks_when_the_review_step_was_skipped(merge_it):
    world = merge_it
    chat, flow = a_bug(world, mode="merge")
    really = world.reviews

    def reviews(session, stage):
        world.store.flow_skip(flow, "review", "skip it")
        really(session, stage)

    world.reviews = reviews
    before = world.main()
    world.goes_on()
    assert "skipped" in waits_for_the_owner(world, chat, before)


def test_merge_it_asks_when_nobody_looked_first(merge_it):
    """The finding says nothing, as there's none."""
    world = merge_it
    chat, flow = a_bug(world, mode="merge")
    world.store.flow_skip(flow, "investigate", "from what I said")
    before = world.main()
    world.goes_on()
    assert waits_for_the_owner(world, chat, before)


def test_merge_it_asks_when_a_check_is_missing(merge_it):
    world = merge_it
    chat, _ = a_bug(world, mode="merge", checks="")
    before = world.main()
    world.goes_on()
    work, _ = fix_of(world, chat)
    unasked = replace(work, decisions=[one for one in work.decisions if one["kind"] != "merge"])
    assert "no checks" in workflow.why_not_by_itself(unasked)
    waits_for_the_owner(world, chat, before)


def test_a_review_that_finds_a_screen_change_still_merges_nothing(merge_it):
    world = merge_it
    chat, _ = a_bug(world, mode="merge")
    world.screens = ["yes"]
    before = world.main()
    world.goes_on()
    assert world.main() == before and world.store.flow_of(chat)["at"] == "fix"
    assert not [one for one in world.open_questions() if one["kind"] == "merge"]


def test_the_choice_can_change_to_merge_it_at_your_check(merge_it):
    world = merge_it
    chat, flow = a_bug(world)
    before = world.main()
    world.goes_on()
    assert waits_for_the_owner(world, chat, before) == ""  # they chose to try it, so there's no more to say
    world.store.flow_mode(flow, "merge", "go on then")
    world.works.wake()
    world.goes_on()
    work, _ = fix_of(world, chat)
    assert work.task["state"] == "done" and workflow.merged_by_itself(work)
    assert states(world, chat)["check"] == "skipped" and 'You changed it to "merge it"' in talk(world, chat)


def test_the_choice_can_change_to_prove_it_while_the_review_is_still_going(merge_it):
    world = merge_it
    chat, flow = a_bug(world, mode="merge")
    really = world.reviews

    def reviews(session, stage):
        world.store.flow_mode(flow, "prove", "let me see it")
        really(session, stage)

    world.reviews = reviews
    before = world.main()
    world.goes_on()
    waits_for_the_owner(world, chat, before)
    assert world.store.flow_of(chat)["mode"] == "prove"


def test_the_choice_is_too_late_once_the_merge_has_begun(merge_it):
    world = merge_it
    chat, flow = a_bug(world, mode="merge")
    really, refused, seen = world.works.merging._must_be_on, [], []

    def pressed_as_it_lands(task):
        seen[:] = [shown(world, chat)["fix"]["merging"]]
        with pytest.raises(AeError, match="merge has begun") as error:
            world.store.flow_mode(flow, "prove", "too late")
        refused.append(error)
        really(task)

    world.works.merging._must_be_on = pressed_as_it_lands
    world.goes_on()
    fix_of(world, chat)
    assert refused and world.work.task["state"] == "done"
    assert seen == [True]  # the page is told, so that it offers the other no more
    with pytest.raises(AeError, match="finished"):
        world.store.flow_mode(flow, "prove", "far too late")


def test_the_same_press_on_the_choice_counts_once(merge_it):
    world = merge_it
    chat, flow = a_bug(world, mode="merge")
    world.store.flow_mode(flow, "prove", "a")
    world.store.flow_mode(flow, "merge", "b")
    world.store.flow_mode(flow, "prove", "a")  # a page that didn't hear back sends it again
    assert world.store.flow_of(chat)["mode"] == "merge"
    assert [one for one in talk(world, chat) if one.startswith("You changed it")] == [
        'You changed it to "prove it to me"', 'You changed it to "merge it"']


@pytest.mark.parametrize("mode", ["merge", "prove"])
def test_still_wrong_on_a_merged_fix_opens_the_flow_again_at_step_one(merge_it, mode):
    world = merge_it
    chat, flow = a_bug(world, mode=mode)
    world.goes_on()
    if mode == "prove":
        world.answer("merge", "yes")
        world.goes_on()
    (first,) = [one["id"] for one in world.store.tasks()]
    assert world.store.flow_of(chat)["at"] == ""
    merged = world.main()

    world.store.flow_back(flow, "investigate", "it's still wrong")
    assert world.store.flow_of(chat)["at"] == "investigate" and shown(world, chat)["fix"] is None
    assert states(world, chat) == {"investigate": "now", "fix": "todo", "review": "todo", "check": "todo"}
    world.store.say(chat, "It still squeaks in the rain.", "")
    world.works.wake()
    world.goes_on()
    second = next(one for one in world.store.tasks() if one["id"] != first)
    world.task = second["id"]
    assert "still squeaks in the rain" in second["agreed"]["what"]
    if mode == "merge":
        assert second["state"] == "done" and world.main() != merged and states(world, chat)["check"] == "skipped"
    else:  # they try this one too
        assert world.main() == merged and world.store.flow_of(chat)["at"] == "check"
        world.answer("merge", "yes")
        world.goes_on()
        assert world.main() != merged and states(world, chat)["check"] == "done"


@pytest.mark.parametrize("face,said,asks", [
    ("", [{"sensitive": "no", "changes_screen": "no"}], False),
    ("", [], True),  # nobody reviewed it
    ("", [{"changes_screen": "no"}], True),  # a review from before reviews said
    ("", [{"sensitive": "no", "changes_screen": "no"}, {"sensitive": "yes", "changes_screen": "no"}], True),
    ("front", [{"sensitive": "no", "changes_screen": "no"}], True),  # its design is signed off, so it changes a screen
])
def test_only_plain_words_from_all_let_a_fix_go_without_being_asked(face, said, asks):
    run = replace(flows.new("bug", mode="merge"), face=face)
    assert bool(fixing.why_asks(run, {"sensitive": "no", "changes_screen": "no"}, said)) is asks

