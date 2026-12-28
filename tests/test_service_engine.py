"""One piece of work, from the owner's yes to the merge: what ae does by itself, and what it asks.

git and the worktree are real, and so is the database. See `simulated_work` for the rest.
"""

import threading

import pytest
from simulated_work import BUILT, FINE, MUST, Bench
from test_service_merging import commit, github, programs, ran  # noqa: F401

from ae import sessions
from ae.errors import AeError
from ae.rules import workflow
from ae.service import checks
from ae.service.work import with_tool

pytestmark = pytest.mark.git


@pytest.fixture
def bench(home, repo, commit, programs, ran):  # noqa: F811
    bench = Bench(home / "service" / "ae.db", repo, commit)
    yield bench
    bench.close()


@pytest.fixture
def approved(bench):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "yes")
    return bench


# From start to finish


def test_approved_work_goes_all_the_way_by_itself(bench, git, repo):
    bench.propose()
    bench.goes_on()
    assert bench.question()["kind"] == "work" and not bench.tools.opened
    bench.answer("work", "yes")
    bench.goes_on()
    assert bench.question()["kind"] == "merge" and git("log", "--oneline", cwd=repo).count("\n") == 0
    assert bench.ticket.status == "in review"
    bench.answer("merge", "yes")
    bench.goes_on()
    assert bench.stages() == [("build", "done"), ("first review", "done"), ("fix", "done"), ("second review", "done"),
                              ("final fixes", "skipped"), ("done", "done")]
    assert git("rev-parse", "main", cwd=repo) == bench.work.stages[-1]["sha"]
    assert (repo / "gate.txt").exists() and bench.ticket.status == "done"
    assert bench.work.task["tidied"] == "yes" and not bench.folder.exists()
    assert not bench.open_questions()


def test_both_reviews_are_by_new_sessions_of_the_other_tool(approved):
    approved.goes_all_the_way()
    tries = {one["role"]: [] for one in approved.work.attempts}
    for one in approved.work.attempts:
        tries[one["role"]] += [(one["tool"], id) for id in one["sessions"]]
    assert [tool for tool, _ in tries["reviewer"]] == ["codex", "codex"]
    assert {tool for tool, _ in tries["builder"]} == {"claude"}
    ids = tries["reviewer"] + tries["builder"]
    assert len(set(ids)) == len(ids) == 4


def test_each_agent_is_told_what_it_needs(approved):
    approved.goes_all_the_way()
    build, first, fix, second = [text for _, text in approved.asked]
    for text in (build, first, fix, second):
        assert "The gate shuts by itself." in text and "- Let go of it, and it shuts." in text
    shas = [one["sha"] for one in approved.work.attempts]
    assert f"git diff {shas[0]}...{shas[1]}" in first and f"git diff {shas[0]}...{shas[3]}" in second
    assert "1. (must fix at gate.txt:1) It squeaks.\n   They'd do this: Oil it." in fix
    assert "squeaks" not in second  # or it would only look at that


def test_nothing_begins_before_a_yes_and_a_no_ends_it(bench, repo):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "no")
    bench.goes_on()
    assert bench.work.task["state"] == "dropped" and bench.ticket.status == "idea"
    assert not bench.tools.opened and not (repo.parent / "shop-1-the-gate").exists()


def test_wanting_something_changed_first_begins_nothing(bench):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "change", words="Make it green")
    bench.goes_on()
    assert bench.work.task["state"] == "proposed" and not bench.open_questions() and not bench.tools.opened
    bench.works.change(bench.task, title="The green gate")
    assert "The green gate" in bench.question("work")["question"]


@pytest.mark.parametrize("how", ["carry on", "the lead, with nothing changed"])
def test_after_wanting_a_change_it_can_be_asked_again_as_it_is(bench, how):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "change")
    bench.goes_on()
    bench.works.carry_on(bench.task) if how == "carry on" else bench.works.change(bench.task, title="The gate")
    bench.answer("work", "yes")
    bench.goes_all_the_way()


def test_ae_asks_for_the_approval_if_it_was_stopped_before_that(bench):
    bench.propose()
    bench.again()
    bench.goes_on()
    assert bench.question("work")


def test_what_changed_can_be_seen_for_a_stage_and_for_all_of_it(approved):
    approved.builds = lambda session, stage: (
        approved.commit(session.start.folder, "gate.txt", f"{stage}\n<b>é</b>\n") if stage != "build" else (
            approved.commit(session.start.folder, "gate.txt", "one\ntwo\n"),
            approved.commit(session.start.folder, "Größe 1.txt", "x\n"),
            (session.start.folder / "readme.txt").unlink(), approved.git_add(session.start.folder)),
        approved.reports(session, {**BUILT, "answers": [
            {"finding": "1", "state": "fixed", "came": ""}] if stage == "fix" else []}))
    approved.goes_on()
    whole = approved.works.files(approved.task)
    assert (whole["since"], whole["to"]) == (approved.work.task["base"], approved.question("merge")["about"]["sha"])
    assert [(one["path"], one["how"], one["added"], one["removed"]) for one in whole["files"]] == [
        ("Größe 1.txt", "added", 1, 0), ("gate.txt", "added", 2, 0), ("readme.txt", "deleted", 0, 1)]
    assert "+<b>é</b>" in whole["files"][1]["text"] and "+one" not in whole["files"][1]["text"]
    fix = approved.works.files(approved.task, "fix")["files"]
    assert [one["path"] for one in fix] == ["gate.txt"] and "-one" in fix[0]["text"]
    assert approved.works.files(approved.task, "first review")["files"] == []
    assert approved.works.files(approved.task, "done")["files"] == []
    with pytest.raises(AeError, match="no stage called"):
        approved.works.files(approved.task, "paint")
    approved.answer("merge", "yes")
    approved.goes_on()
    assert [one["path"] for one in approved.works.files(approved.task)["files"]] == [
        one["path"] for one in whole["files"]]  # also once its branch is gone


def test_nothing_has_changed_before_it_begins(bench):
    bench.propose()
    assert bench.works.files(bench.task) == {"since": "", "to": "", "files": [], "more": 0}


def test_what_came_in_from_main_is_not_shown_as_this_work(approved, repo, commit):  # noqa: F811
    approved.goes_on()
    commit(repo, "pond.txt")
    approved.answer("merge", "yes")
    approved.goes_on()
    assert [one["path"] for one in approved.works.files(approved.task)["files"]] == ["gate.txt"]


def test_what_a_builder_is_doing_shows_as_it_comes(approved, git):
    def builds(session, stage):
        folder = session.start.folder
        approved.commit(folder, "gate.txt", "one\n")
        (folder / "gate.txt").write_text("one\ntwo\n")
        (folder / "new one.txt").write_text("<b>\n")
        (folder / "readme.txt").unlink()

    approved.builds = builds
    session = approved.begins()
    approved.until(lambda: not (session.start.folder / "readme.txt").exists())
    told = approved.works.files(approved.task, "build")
    assert told["to"] == "" and [(one["path"], one["how"], one["added"]) for one in told["files"]] == [
        ("gate.txt", "added", 2), ("new one.txt", "added", 1), ("readme.txt", "deleted", 0)]
    assert not [one for one in approved.work.evidence if one["kind"] == "look"]  # it's only for showing


def test_what_changed_since_a_yes_that_was_not_used(approved, repo, commit):  # noqa: F811
    approved.goes_on()
    said_yes_to = approved.question("merge")["about"]["sha"]
    commit(repo, "pond.txt")
    approved.answer("merge", "yes")
    approved.goes_on()
    assert approved.works.files(approved.task, since=said_yes_to)["files"] == []
    approved.answer("merge", "first", words="Paint it.")
    approved.goes_on()
    (one,) = approved.works.files(approved.task, since=said_yes_to)["files"]
    assert one["path"] == "gate.txt" and "+shut 5 changes 1" in one["text"]
    with pytest.raises(AeError, match="weren't asked"):
        approved.works.files(approved.task, since=approved.work.task["base"])


def left_over(bench):
    """Merged, but someone left files in its folder just as that was going on."""
    merge = bench.works.merging.merge

    def leaves(task):
        done = merge(task)
        (bench.folder / "notes.txt").write_text("mine\n")
        return done

    bench.works.merging.merge = leaves
    bench.goes_on()
    bench.answer("merge", "yes")
    bench.goes_on()
    assert bench.work.task["state"] == "done"
    return bench.question("folder")


def test_files_left_after_the_merge_go_only_if_the_owner_says_so(approved):
    asked = left_over(approved)
    assert "still has notes.txt, which was never committed" in asked["question"]
    assert [(one["id"], one["label"]) for one in asked["options"]] == [
        ("keep", "Keep the folder"), ("delete", "Delete the folder, with the file")]
    approved.again()
    approved.goes_on()
    assert approved.question("folder")["id"] == asked["id"]  # asked once
    approved.answer("folder", "delete")
    approved.goes_on()
    assert approved.work.task["tidied"] == "yes" and not approved.folder.exists() and not approved.open_questions()


def test_ae_killed_while_it_deletes_the_folder_deletes_the_branch_later(approved, git, repo, monkeypatch):
    left_over(approved)
    with monkeypatch.context() as cut:
        cut.setattr("ae.worktrees._delete_branch", lambda *_: (_ for _ in ()).throw(KeyboardInterrupt))
        approved.answer("folder", "delete")
        with pytest.raises(KeyboardInterrupt):
            approved.goes_on()
    assert not approved.folder.exists() and git("branch", "--list", "1-the-gate", cwd=repo)
    approved.killed()
    approved.goes_on()
    assert approved.work.task["tidied"] == "yes" and not git("branch", "--list", "1-the-gate", cwd=repo)


def test_what_is_written_there_in_the_last_moment_is_kept(approved, monkeypatch):
    left_over(approved)
    monkeypatch.setattr("ae.worktrees._wait_until_unused", lambda folder: (folder / "late.txt").write_text("x"))
    approved.answer("folder", "delete")
    approved.goes_on()
    assert (approved.folder / "late.txt").exists() and (approved.folder / "notes.txt").exists()
    assert {one["name"] for one in approved.question("folder")["about"]["files"]} == {"late.txt", "notes.txt"}


def test_a_folder_can_be_kept_for_good(approved):
    left_over(approved)
    approved.answer("folder", "keep")
    approved.goes_on()
    approved.again()
    approved.goes_on()
    assert approved.work.task["tidied"] == "kept" and (approved.folder / "notes.txt").exists()
    assert not approved.open_questions()


@pytest.mark.parametrize("change", [
    lambda folder: (folder / "more.txt").write_text("x"),
    lambda folder: (folder / "notes.txt").write_text("mine, and more\n"),
])
def test_deleting_takes_exactly_the_files_that_were_named(approved, change):
    left_over(approved)
    change(approved.folder)
    approved.answer("folder", "delete")
    approved.goes_on()
    assert (approved.folder / "notes.txt").exists() and "nothing was deleted" in approved.work.task["tidied"]
    assert {one["name"] for one in approved.question("folder")["about"]["files"]} == {
        one.name for one in approved.folder.glob("*.txt") if one.name not in ("gate.txt", "readme.txt")}
    approved.answer("folder", "delete", words="But keep the notes")
    approved.goes_on()
    assert (approved.folder / "notes.txt").exists()  # that's no plain yes
    approved.answer("folder", "delete")
    approved.goes_on()
    assert not approved.folder.exists()


def test_a_commit_made_after_the_merge_is_never_offered_for_deleting(approved, commit):  # noqa: F811
    left_over(approved)
    commit(approved.folder, "later.txt")
    (approved.folder / "notes.txt").write_text("again\n")
    approved.answer("folder", "delete")
    approved.goes_on()
    assert approved.folder.exists() and not approved.open_questions() and approved.work.task["tidied"] not in ("yes", "")


def test_what_the_owner_is_told_changes_nothing_of_what_is_built(approved):
    works_on(approved)
    approved.works.hold(approved.task)
    approved.goes_on()
    agreed = approved.work.task["agreed"]
    done = approved.stages()
    approved.works.change(approved.task, agreed={**agreed, "know": "It's heavy.", "changed": "It says more."})
    assert approved.stages() == done
    approved.works.change(approved.task, agreed={**agreed, "not": ["The fence"]})
    assert approved.stages()[0] == ("build", "waiting") or approved.stages()[0][1] == "skipped"
    approved.tools.does = approved.does
    approved.goes_on()
    approved.answer("work", "yes")
    approved.goes_on()
    assert "This isn't part of it, so leave it alone:\n- The fence" in approved.asked[-1][1]


def test_what_an_agent_saw_on_a_screen_is_shown_as_its_own_word(approved):
    builds = approved.builds
    approved.builds = lambda session, stage: builds(session, stage, **({"seen": "The gate, open"} if stage == "fix" else {}))
    approved.goes_on()
    assert approved.question("merge")["about"]["seen"] == [{"stage": "fix", "text": "The gate, open"}]


def test_what_the_owner_adds_to_the_yes_reaches_every_agent(bench):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "yes", words="Use the green paint.")
    bench.goes_all_the_way()
    assert all("Use the green paint." in text for _, text in bench.asked)


def test_the_merge_question_has_what_nobody_checked_as_the_agents_own_word(approved):
    approved.goes_on()
    asked = approved.question("merge")
    assert asked["about"]["unchecked"] == [
        {"stage": "first review", "text": "Whether it shuts in the wind."},
        {"stage": "second review", "text": "Whether it shuts in the wind."}]
    assert "The agents say that they couldn't check 2 things." in asked["question"]


def test_the_agents_get_the_network_only_if_the_owner_approved_that(bench):
    bench.propose(network=True)
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    assert {one.start.limits.sandbox.network for one in bench.tools.opened} == {True}


def test_without_that_they_get_no_network_and_may_not_merge(approved):
    approved.goes_on()
    assert {one.start.limits.sandbox.network for one in approved.tools.opened} == {False}
    assert all("git merge *" in one.start.limits.never for one in approved.tools.opened)


def needs_the_network(bench):
    """A builder that says so."""
    bench.tools.does = lambda session, text: bench.builds(
        session, "build", finished=False, left=["It needs the network for the paint."])
    bench.goes_on()


def test_when_an_agent_needs_the_network_one_yes_opens_it_for_the_whole_work(approved, ran):  # noqa: F811
    needs_the_network(approved)
    asked = approved.question("held")
    assert "It needs the network for the paint." in asked["question"]
    (choice,) = [one for one in asked["options"] if one["id"] == "network"]
    assert choice == {"id": "network", "label": "Let this work use the network", "detail":
                      "The whole piece of work, from now on. The agent goes on where it was."}
    approved.tools.does = approved.does
    approved.answer("held", "network", words="Only for paint.")
    approved.goes_on()
    first, *others = approved.tools.opened
    assert not first.start.limits.sandbox.network and all(one.start.limits.sandbox.network for one in others)
    assert others[0].id == first.id and "may use the network from now on" in approved.asked[0][1]
    assert "Only for paint." in approved.asked[0][1]
    assert ran.networks == [True, True]  # the checks as well
    assert approved.question()["kind"] == "merge"  # and no other yes was needed


@pytest.mark.parametrize("change", [
    lambda one: {"agents": with_tool(one.work, "second review", "claude")}, lambda one: {"title": "The old gate"},
])
def test_a_new_approval_says_how_the_network_really_is(approved, change):
    approved.builds = lambda session, stage: approved.reports(session, {**BUILT, "finished": False, "left": ["The paint."]})
    approved.goes_on()
    approved.answer("held", "network")
    works_on(approved)
    approved.works.change(approved.task, **change(approved))
    asked = approved.question("work")
    assert asked["about"]["agreed"]["network"] is True and approved.stages()[0][1] != "skipped"
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "network": False})
    assert approved.question("work")["about"]["agreed"]["network"] is False
    approved.answer("work", "yes")
    works_on(approved)
    assert not approved.tools.opened[-1].start.limits.sandbox.network


def test_a_change_of_what_was_agreed_shuts_the_network_again(approved):
    needs_the_network(approved)
    approved.answer("held", "network")
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "Another gate."})
    approved.tools.does = approved.does
    approved.answer("work", "yes")
    approved.goes_on()
    assert not any(one.start.limits.sandbox.network for one in approved.tools.opened)


# One at a time


def test_stopping_the_first_for_good_lets_the_second_begin(approved):
    second = approved.propose("The pond")
    approved.goes_on()
    approved.answer("work", "yes")
    approved.works.drop(approved.task)
    assert approved.folder.exists() and approved.ticket.status == "in review"
    approved.goes_on()
    assert approved.question("merge")["task"] == second


# A worker and the owner


def works_on(bench):
    """An agent that doesn't end by itself."""
    bench.tools.does = lambda session, text: bench.asked.append((session, text))
    return bench.begins()


def test_a_workers_question_reaches_the_owner_and_not_the_talk_with_the_lead(approved):
    session = works_on(approved)
    session._ask(sessions.Asks("q1", sessions.CHOICE, text="Which colour?", questions=(
        {"question": "Which colour?", "options": [{"label": "Green"}, {"label": "Red"}]},)))
    approved.until(lambda: approved.open_questions())
    asked = approved.question("question")
    lead = approved.store.state()["conversations"][0]["id"]
    assert asked["conversation"] != lead
    assert {one["conversation"] for one in approved.store.changes(0)["entries"]} <= {lead}
    assert not [one for one in approved.store.conversation(lead)["decisions"] if one["id"] == asked["id"]]
    told = []
    session._answer = lambda asks, answer: told.append(answer.choices)
    approved.answer("question", "1")
    assert told == [{"Which colour?": ["Green"]}]
    approved.until(lambda: approved.store.decision(asked["id"])["told"])


def test_an_answer_that_a_worker_never_heard_goes_with_what_is_next(approved):
    session = works_on(approved)
    approved.says_a_bit(session)
    session._ask(sessions.Asks("q1", sessions.CHOICE, text="Which colour?"))
    approved.until(lambda: approved.open_questions())
    asked = approved.question("question")
    approved.store.answer(asked["id"], None, "Green")
    approved.again()
    works_on(approved)
    assert "The owner answered “Which colour?”: Green" in approved.asked[-1][1]
    approved.tools.opened[-1].says("Ah.")
    approved.until(lambda: approved.store.decision(asked["id"])["told"])


def talk(bench):
    return bench.store.talk_of(bench.work.last["id"])["id"]


def test_what_the_owner_says_reaches_a_worker_that_is_at_it(approved):
    session = works_on(approved)
    entry = approved.store.say(talk(approved), "Paint it green.", "1")
    approved.works.said(entry["conversation"])
    assert session.got[-1] == "Paint it green."
    with pytest.raises(AeError, match="has that message already"):
        approved.works.take_back(entry["id"])
    assert approved.store.waiting(entry["conversation"])  # until it's sure that it heard it
    approved.works.said(entry["conversation"])
    assert session.got.count("Paint it green.") == 1
    approved.says_a_bit(session)
    approved.until(lambda: not approved.store.waiting(entry["conversation"]))
    approved.works.hold(approved.task)


def test_words_that_come_as_it_ends_are_not_lost_and_its_report_does_not_count(approved):
    session = works_on(approved)
    approved.commit(session.start.folder, "gate.txt")
    approved.says_a_bit(session)
    approved.store.say(talk(approved), "Paint it green.", "1")  # it's saved, and nobody was told yet
    approved.tools.does = approved.does
    approved.reports(session, BUILT)
    approved.goes_on()
    first, second = approved.work.attempts[:2]
    assert (first["state"], first["how"]) == ("stopped", "told more")
    assert second["sessions"] == first["sessions"]
    assert "The owner says: Paint it green." in approved.asked[1][1]
    assert not approved.store.waiting(approved.store.talk_of(first["id"])["id"])


def test_words_for_an_agent_whose_stage_is_skipped_go_to_the_next_one(approved):
    approved.reviews = lambda session, stage: session.ends(sessions.FAILED, "It broke.")
    approved.goes_on()
    approved.store.say(talk(approved), "Look at the hinge.", "1")
    approved.answer("held", "skip")
    approved.goes_on()
    del approved.reviews
    approved.answer("skip", "yes")
    approved.goes_on()
    assert sum("The owner says: Look at the hinge." in text for _, text in approved.asked) == 1


def says(bench, session, words):
    """The owner says something to the agent that's at work, and it hears it."""
    talk = bench.store.talk_of(bench.work.going["id"])["id"]
    bench.store.say(talk, words, "")
    bench.works.said(talk)
    bench.until(lambda: words in session.got)
    session._said("more", "I will.")
    bench.until(lambda: not bench.store.waiting(talk))


def test_whoever_takes_over_knows_what_the_owner_told_the_one_before(approved):
    session = works_on(approved)
    says(approved, session, "Make it RED, not blue.")
    approved.works.hold(approved.task)
    approved.goes_on()
    approved.tools.does = approved.does
    approved.answer("held", "use codex")
    approved.goes_on()
    assert len(approved.asked) == 6  # the first builder twice, and four that are new
    for _, text in approved.asked[2:]:
        assert text.count("At the build: Make it RED, not blue.") == 1


def test_what_was_said_before_the_work_changed_is_not_told_as_if_it_still_counts(approved):
    session = works_on(approved)
    says(approved, session, "Make it RED.")
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "A blue gate."})
    approved.tools.does = approved.does
    approved.goes_on()
    approved.answer("work", "yes")
    approved.goes_on()
    assert not [text for _, text in approved.asked[1:] if "RED" in text and text != "Make it RED."]


def test_ae_killed_before_an_agent_did_anything_with_the_words_says_them_again(approved):
    session = works_on(approved)
    approved.says_a_bit(session)
    talk = approved.store.talk_of(approved.work.going["id"])["id"]
    approved.store.say(talk, "Make it RED.", "")
    approved.works.said(talk)
    approved.until(lambda: "Make it RED." in session.got)
    approved.killed()
    approved.tools.does = approved.does
    approved.goes_on()
    assert "The owner says: Make it RED." in approved.asked[2][1]


def test_the_merge_question_has_what_no_agent_was_left_to_hear(approved):
    approved.finds = [[], []]
    reviews = approved.reviews
    approved.reviews = lambda session, stage: reviews(session, stage) if stage == "first review" else None

    def is_at_the_second():
        approved.works.go_on()
        now = approved.work
        return now.going and now.stage["name"] == "second review" and approved.tools.opened[-1].got

    approved.until(is_at_the_second, 60)  # most of a piece of work, which takes 10 seconds on a slow Windows
    approved.works.hold(approved.task)
    talk = approved.store.talk_of(approved.work.last["id"])["id"]
    approved.store.say(talk, "Mind the paint.", "")
    approved.works.said(talk)
    approved.goes_on()
    approved.answer("held", "skip")
    approved.goes_on()
    approved.answer("skip", "yes")
    approved.goes_on()
    if approved.question()["kind"] == "held":
        approved.answer("held", "again")
        approved.goes_on()
    assert approved.question("merge")["question"].endswith("No agent heard what you said last: “Mind the paint.”")


def test_one_that_is_done_cannot_be_told_anything(approved):
    approved.goes_on()
    with pytest.raises(AeError, match="is done"):
        approved.store.say(approved.store.talk_of(approved.work.attempts[0]["id"])["id"], "And?", "")


def test_stopping_keeps_the_files_and_asks_what_should_happen(approved):
    session = works_on(approved)
    approved.says_a_bit(session)
    (session.start.folder / "half.txt").write_text("half")
    approved.works.hold(approved.task)
    assert session._over.is_set() and approved.work.last["state"] == "stopped"
    approved.goes_on()
    assert len(approved.tools.opened) == 1 and (approved.folder / "half.txt").read_text() == "half"
    asked = approved.question("held")
    assert asked["question"] == "The gate waits for you. You stopped it. What should happen?"
    assert [one["id"] for one in asked["options"]] == ["again", "use codex", "drop"]
    approved.tools.does = approved.does
    (approved.folder / "half.txt").unlink()
    approved.answer("held", "again", words="But paint it green.")
    approved.goes_on()
    assert approved.tools.opened[1].id == session.id and approved.tools.opened[1].resumed
    assert "You were stopped in the middle of this." in approved.asked[1][1]
    assert "But paint it green." in approved.asked[1][1] and "But paint it green." in approved.asked[2][1]


def test_what_they_wanted_first_is_in_the_question_if_they_then_change_the_work(approved):
    """Nobody has begun with it yet, and what was agreed before doesn't count any more. So it's not gone without a word."""
    approved.goes_on()
    approved.works.answered(approved.store.answer(approved.question("merge")["id"], ["first"], "Paint it green."))
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "The gate shuts slowly."})
    approved.goes_on()
    assert "Paint it green." in approved.question("work")["question"]


def test_nor_if_the_agent_for_it_could_not_even_sign_in(approved):
    approved.goes_on()
    for tool in approved.tools.each.values():
        tool.fails = [sessions.SignedOut("Sign in first")] * 3
    approved.works.answered(approved.store.answer(approved.question("merge")["id"], ["first"], "Paint it green."))
    approved.goes_on()
    assert approved.question("held")
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "The gate shuts slowly."})
    approved.goes_on()
    assert "Paint it green." in approved.question("work")["question"]


def test_an_agent_that_had_done_nothing_yet_is_told_all_of_it_again(approved):
    session = works_on(approved)
    approved.works.hold(approved.task)
    approved.works.carry_on(approved.task)
    approved.tools.does = approved.does
    approved.goes_on()
    assert not approved.tools.opened[1].resumed and approved.tools.opened[1].id != session.id
    assert "The gate shuts by itself." in approved.asked[1][1]


def test_dropping_it_ends_its_agent_and_keeps_its_worktree(approved):
    session = works_on(approved)
    approved.works.drop(approved.task, "Not needed.")
    assert session._over.is_set() and approved.work.task["state"] == "dropped"
    assert approved.folder.exists() and approved.ticket.status == "in progress"
    approved.goes_on()
    assert not approved.open_questions() and len(approved.tools.opened) == 1


def test_changing_it_while_an_agent_is_at_it_stops_that_and_asks_again(approved):
    session = works_on(approved)
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "It opens too."})
    assert session._over.is_set()
    approved.goes_on()
    assert len(approved.tools.opened) == 1 and approved.question()["kind"] == "work"
    approved.tools.does = approved.does
    approved.answer("work", "yes")
    approved.goes_on()
    assert "It opens too." in approved.asked[1][1]


def test_a_command_that_the_owner_said_yes_to_for_good_is_not_asked_again(approved):
    session = works_on(approved)
    session.asks("make test")
    approved.until(lambda: approved.open_questions())
    approved.answer("permission", "always")
    session.asks("make test")
    approved.until(lambda: len(session.answered) == 2)
    assert session.answered[1][:2] == ("make test", True) and not approved.open_questions()


# An AI tool that can't be used


def test_a_tool_that_is_not_there_is_said_and_never_swapped(approved):
    approved.tools.each["codex"].there = False
    approved.tools.each["codex"].fails = [AeError("Codex isn't installed, or isn't on the PATH.")] * 9
    approved.goes_on()
    asked = approved.question("held")
    assert "Codex isn't installed" in asked["question"]
    assert approved.work.stage["name"] == "first review" and len(approved.tools.each["claude"].opened) == 1
    agreed = approved.work.task
    (choice,) = [one for one in asked["options"] if one["id"] == "use claude"]
    assert choice["label"] == "Have Claude Code do this review"
    assert choice["detail"].startswith("Claude Code (auto, high) does the first review, and only that one.")
    approved.answer("held", "use claude")
    approved.goes_on()  # that was the yes
    assert approved.question("held")["about"]["stage"] == "second review"  # which is still Codex's
    assert [one["plan"]["tool"] for one in approved.work.stages[:4]] == ["claude", "claude", "claude", "codex"]
    now = approved.work.task
    assert (now["agreed"], now["workflow"], now["version"]) == (agreed["agreed"], agreed["workflow"], agreed["version"])
    approved.answer("held", "use claude")
    approved.goes_all_the_way()
    assert len({id for one in approved.work.attempts for id in one["sessions"]}) == 4


def test_another_tool_for_the_building_is_for_all_of_it_from_then_on(approved):
    approved.tools.does = lambda session, text: session.ends(sessions.SIGNED_OUT, "Claude Code isn't signed in.")
    approved.goes_on()
    (choice,) = [one for one in approved.question("held")["options"] if one["id"] == "use codex"]
    assert choice["label"] == "Have Codex build" and "all the building and fixing from now on" in choice["detail"]
    approved.tools.does = approved.does
    approved.answer("held", "use codex", words="Mind the paint.")
    approved.goes_on()
    assert {one["tool"] for one in approved.work.attempts[1:]} == {"codex"} and approved.question("merge")
    assert all("Mind the paint." in text for _, text in approved.asked)


def test_a_tool_that_is_not_there_is_not_offered_and_what_does_not_hold_it_is_said(approved, monkeypatch):
    monkeypatch.setattr("ae.service.workers.not_held", lambda tool: f"Nothing holds {tool.label} here.")
    works_on(approved)
    approved.works.hold(approved.task)
    approved.goes_on()
    (choice,) = [one for one in approved.question("held")["options"] if one["id"] == "use codex"]
    assert choice["detail"].endswith("Nothing holds Codex here.")
    approved.works.carry_on(approved.task)
    approved.tools.each["codex"].there = False
    approved.works.hold(approved.task)
    approved.goes_on()
    assert "use codex" not in [one["id"] for one in approved.question("held")["options"]]


def test_the_choice_of_a_tool_counts_only_for_how_it_was_then(approved):
    works_on(approved)
    approved.works.hold(approved.task)
    approved.goes_on()
    asked = approved.question("held")
    approved.store.answer(asked["id"], ["use codex"], "")
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "Another gate."})
    approved.goes_on()
    assert {one["plan"]["tool"] for one in approved.work.stages if one["plan"]["role"] == "builder"} == {"claude"}
    assert approved.question()["kind"] == "work" and len(approved.tools.opened) == 1
    with pytest.raises(AeError):
        approved.store.swap(approved.task, asked["id"])


def test_a_limit_is_not_waited_for_once_another_tool_does_it(approved):
    approved.tools.does = lambda session, text: session.ends(sessions.LIMIT, "The limit is over at 6.", 5000)
    approved.goes_on()
    approved.tools.does = approved.does
    approved.answer("held", "use codex")
    approved.goes_on()
    assert approved.now < 5000 and approved.question("merge")


# Who does what, and what the owner wants first


def test_each_review_can_have_a_tool_of_its_own(bench):
    bench.propose()
    bench.goes_on()
    bench.works.change(bench.task, agents=with_tool(bench.work, "second review", "claude", "small", "low"))
    plan = bench.question("work")["about"]["workflow"]
    assert [one["tool"] for one in plan] == ["claude", "codex", "claude", "claude", "claude", "ae"]
    assert plan[3]["model"] == "small" and plan[0]["model"] == "big"
    bench.works.change(bench.task, agents=with_tool(bench.work, "reviewer", "codex"))
    assert [one["tool"] for one in bench.question("work")["about"]["workflow"]][1:4:2] == ["codex", "codex"]
    with pytest.raises(AeError, match="no third review"):
        with_tool(bench.work, "third review", "codex")


def test_the_network_can_be_set_until_it_begins(bench):
    bench.propose()
    bench.goes_on()
    before = bench.question("work")["id"]
    bench.works.network(bench.task, True)
    asked = bench.question("work")
    assert asked["id"] != before and asked["about"]["agreed"]["network"] is True
    bench.answer("work", "yes")
    bench.goes_on()
    assert all(one.start.limits.sandbox.network for one in bench.tools.opened)
    with pytest.raises(AeError, match="has begun"):
        bench.works.network(bench.task, False)


def test_something_else_first_is_built_and_nothing_is_merged_before_another_yes(approved, git, repo):
    approved.goes_on()
    before, asked = git("rev-parse", "main", cwd=repo), approved.question("merge")
    assert [one["id"] for one in asked["options"]] == ["yes", "first", "round", "no"]
    with pytest.raises(AeError, match="Write what you want first"):
        approved.store.answer(asked["id"], ["first"], " ")
    approved.answer("merge", "first", words="Paint it green.")
    approved.goes_on()
    assert git("rev-parse", "main", cwd=repo) == before
    assert approved.stages()[-2:] == [("changes 1", "done"), ("done", "waiting")]
    told = approved.asked[-1][1]
    assert "The owner wants something else before it's merged:\n\nPaint it green." in told and told.count("green") == 1
    again = approved.question("merge")
    assert [one["id"] for one in again["options"]] == ["unreviewed", "first", "round", "no"]
    assert "Nobody reviewed the last changes." in again["question"]
    approved.answer("merge", "round")
    approved.goes_on()
    assert "- Paint it green." in approved.asked[-1][1]  # so that a reviewer knows it was wanted
    approved.goes_all_the_way()


def test_something_else_first_is_tried_once_for_each_time_it_is_wanted(approved):
    approved.goes_on()
    builds = approved.builds
    approved.builds = lambda session, stage: approved.reports(session, BUILT)  # it's green already
    approved.answer("merge", "first", words="Paint it green.")
    approved.goes_on()
    assert [name for name, _ in approved.stages()][5:] == ["changes 1", "done"]
    asked = approved.question("merge")
    assert asked["options"][0]["id"] == "yes"  # as nothing changed
    assert f"It changed nothing. The builder says: {BUILT['summary']}" in asked["question"]
    approved.builds = builds
    approved.answer("merge", "first", words="Greener.")
    approved.goes_on()
    assert [name for name, _ in approved.stages()][5:] == ["changes 1", "changes 2", "done"]


def in_the_middle_of_a_sentence(bench, session, words):
    """The owner says something while the agent is saying something else. What's left of that comes after."""
    session._saying("m", "I'm on ")
    bench.until(lambda: bench.store.has_worked(bench.work.going["id"]))
    talk = bench.store.talk_of(bench.work.going["id"])["id"]
    bench.store.say(talk, words, "")
    bench.works.said(talk)
    session._saying("m", "it.")
    bench.until(lambda: not bench.store.waiting(talk))


@pytest.mark.parametrize("ends", ["killed", "limit", "stopped"])
def test_words_that_an_agent_only_seemed_to_hear_are_said_again_as_it_goes_on(approved, ends):
    session = works_on(approved)
    in_the_middle_of_a_sentence(approved, session, "Make it RED.")
    told = len(approved.asked)
    if ends == "killed":
        approved.killed()
    elif ends == "limit":
        session.ends(sessions.LIMIT, "The limit is over at 6.", 5000)
        approved.goes_on()
        approved.now = 6000
    else:
        approved.works.hold(approved.task)
        approved.goes_on()
        approved.answer("held", "again")
    approved.tools.does = approved.does
    approved.goes_on()
    assert "At the build: Make it RED." in approved.asked[told][1]


def test_the_first_tool_hears_what_was_said_to_the_other_one_when_it_goes_on(approved):
    approved.says_a_bit(works_on(approved))
    approved.works.hold(approved.task)
    approved.goes_on()
    approved.answer("held", "use codex")
    says(approved, works_on(approved), "Make it RED.")
    approved.works.hold(approved.task)
    approved.goes_on()
    approved.answer("held", "use claude")
    told = len(approved.asked)
    approved.tools.does = approved.does
    approved.goes_on()
    assert approved.work.attempts[2]["tool"] == "claude" and "At the build: Make it RED." in approved.asked[told][1]


def test_what_nobody_heard_before_the_agreement_changed_is_in_the_question_and_goes_no_further(approved):
    approved.says_a_bit(works_on(approved))
    talk = approved.store.talk_of(approved.work.going["id"])["id"]
    approved.works.hold(approved.task)
    approved.store.say(talk, "Make it RED.", "")
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "A blue gate."})
    with pytest.raises(AeError, match="is done"):  # so nothing can come there later that would be lost
        approved.store.say(talk, "And quick.", "")
    approved.tools.does = approved.does
    approved.goes_on()
    assert approved.question("work")["question"].endswith("No agent heard what you said last: “Make it RED.”")
    approved.answer("work", "yes")
    approved.goes_on()
    assert not [text for _, text in approved.asked if "RED" in text] and "RED" not in approved.question("merge")["question"]
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "A pink gate."})
    approved.goes_on()
    assert "RED" not in approved.question("work")["question"]  # they knew when they said yes


def test_what_the_owner_gave_up_counts_for_nobody_after_it(approved):
    approved.goes_on()
    builds = approved.builds
    approved.builds = lambda session, stage: session.ends(sessions.FAILED, "It broke.")
    approved.answer("merge", "first", words="Paint it GREEN.")
    approved.goes_on()
    approved.answer("held", "again", words="GREEN, really.")
    approved.goes_on()
    approved.answer("held", "skip")
    approved.goes_on()
    approved.answer("skip", "yes")
    approved.goes_on()
    told, approved.builds = len(approved.asked), builds
    approved.answer("merge", "round")
    approved.goes_on()
    assert len(approved.asked) > told and not [text for _, text in approved.asked[told:] if "GREEN" in text]


def test_after_a_repair_too_it_says_what_came_of_what_they_wanted_first(approved, repo, commit, git):  # noqa: F811
    approved.goes_on()
    builds = approved.builds

    def and_main_moves_on(session, stage):
        if stage == "changes 1":
            commit(repo, "gate.txt", "theirs\n")
        elif stage.startswith("repair"):
            git("merge", "-X", "ours", "-m", "Bring in main", "main", cwd=session.start.folder)
        builds(session, stage)

    approved.builds = and_main_moves_on
    approved.answer("merge", "first", words="Paint it green.")
    approved.goes_on()
    assert [name for name, _ in approved.stages()][5:] == ["changes 1", "repair 1", "done"]
    asked = approved.question("merge")["question"]
    assert "An agent repaired that." in asked and f"You wanted something else first. The builder says: {BUILT['summary']}" in asked


@pytest.mark.parametrize("why", ["stopped", "in the way"])
def test_words_as_it_carries_on_take_back_the_yes_to_the_merge(approved, repo, why):
    approved.goes_on()
    if why == "stopped":
        approved.store.answer(approved.question("merge")["id"], ["yes"], "")
        approved.works.hold(approved.task)
    else:
        (repo / "gate.txt").write_text("mine, not committed\n")
        approved.answer("merge", "yes")
    approved.goes_on()
    held = approved.question("held")
    assert held["options"][0]["detail"].startswith("It's merged then, as you said yes to that.")
    (repo / "gate.txt").unlink(missing_ok=True)
    approved.answer("held", "again", words="But paint it GREEN first.")
    approved.goes_on()
    assert approved.work.task["state"] == "going"
    assert "“But paint it GREEN first.”" in approved.question("merge")["question"]
    approved.answer("merge", "yes")
    approved.goes_on()
    assert approved.work.task["state"] == "done"


@pytest.mark.parametrize("words", ["", "Paint it GREEN."])
def test_a_merge_that_happened_is_seen_also_if_the_owner_adds_words_after(approved, monkeypatch, words):
    """ae couldn't tell what came of it. What they say then can't take it back, and it isn't merged twice."""
    approved.goes_on()
    merge = approved.works.merging.merge

    def and_then_it_breaks(task):
        merge(task)
        raise AeError("The disk is full.")

    monkeypatch.setattr(approved.works.merging, "merge", and_then_it_breaks)
    approved.answer("merge", "yes")
    approved.goes_on()
    monkeypatch.setattr(approved.works.merging, "merge", merge)
    approved.goes_on()
    held = approved.question("held")
    assert "The disk is full." in held["question"] and not held["options"][0]["detail"]
    approved.answer("held", "again", words=words)
    approved.goes_on()
    assert approved.work.task["state"] == "done"


@pytest.mark.parametrize("change", [
    lambda one: {"title": "The old gate"}, lambda one: {"agreed": {**one.work.task["agreed"], "know": "It's loud."}},
    lambda one: {"agreed": {**one.work.task["agreed"], "what": "A blue gate."}},
], ids=["title", "know", "what"])
def test_a_new_approval_names_the_tools_that_will_work(approved, change):
    works_on(approved)
    approved.works.hold(approved.task)
    approved.goes_on()
    approved.answer("held", "use codex")
    works_on(approved)
    before = approved.work.task
    assert approved.works.change(approved.task) == before  # nothing changed
    approved.works.change(approved.task, **change(approved))
    asked = approved.question("work")
    assert [one["tool"] for one in asked["about"]["workflow"]] == [one["plan"]["tool"] for one in approved.work.stages]
    assert asked["about"]["workflow"][0]["tool"] == "codex"
    approved.answer("work", "yes")
    works_on(approved)
    assert approved.work.going["tool"] == "codex"


def limited(bench):
    """It waits for a limit, and the owner is asked whether to wait. Then the limit is over."""
    bench.tools.does = lambda session, text: session.ends(sessions.LIMIT, "The limit is over at 6.", 5000)
    bench.goes_on()
    asked = bench.question("held")
    bench.now = 6000
    session = works_on(bench)
    assert bench.work.going
    return asked, session


def pressed(bench, asked, choice):
    """The owner answered it just as it went on, before the question could close."""
    with bench.store._change():
        bench.store._put("decision", asked["id"], state="open")
    bench.works.answered(bench.store.answer(asked["id"], [choice], ""))


def test_stopping_the_work_counts_also_if_it_went_on_meanwhile(approved):
    asked, _ = limited(approved)
    pressed(approved, asked, "drop")
    approved.goes_on()
    assert approved.work.task["state"] == "dropped" and not approved.work.going


def test_another_tool_that_was_chosen_just_as_it_went_on_takes_over(approved):
    asked, _ = limited(approved)
    pressed(approved, asked, "use codex")
    approved.tools.does = approved.does
    approved.goes_on()
    assert [(one["tool"], one["state"]) for one in approved.work.attempts[:3]] == [
        ("claude", "failed"), ("claude", "stopped"), ("codex", "finished")]


def test_carrying_on_does_not_stop_an_agent_that_had_just_begun(approved):
    asked, session = limited(approved)
    going = approved.work.going["id"]
    pressed(approved, asked, "again")
    approved.works.go_on()
    assert approved.store.decision(asked["id"])["told"]
    assert approved.work.going["id"] == going and approved.agent


def test_a_choice_for_one_stage_changes_nothing_once_it_is_done(approved):
    asked, session = limited(approved)
    approved.commit(session.start.folder, "gate.txt", "shut\n")
    approved.tools.does = lambda session, text: approved.asked.append((session, text))
    approved.reports(session, BUILT)
    approved.agent._worker.wait(10)
    approved.works.go_on()
    assert approved.work.going["role"] == "reviewer"
    going, tools = approved.work.going["id"], [one["plan"]["tool"] for one in approved.work.stages]
    pressed(approved, asked, "use codex")
    approved.works.go_on()
    assert approved.store.decision(asked["id"])["told"]
    assert [one["plan"]["tool"] for one in approved.work.stages] == tools and approved.work.going["id"] == going


@pytest.mark.parametrize("step", ["finish", "another_round", "skip"])
def test_if_ae_cannot_do_a_step_of_its_own_it_asks(approved, monkeypatch, step):
    real = getattr(approved.store, step)
    monkeypatch.setattr(approved.store, step, lambda *given, **more: (_ for _ in ()).throw(OSError("The disk is full.")))
    approved.goes_on()
    if step == "another_round":
        approved.answer("merge", "round")
        approved.goes_on()
    approved.goes_on()
    assert "The disk is full." in approved.question("held")["question"]
    monkeypatch.setattr(approved.store, step, real)
    approved.answer("held", "again")
    approved.goes_on()
    assert approved.question("merge")


def test_words_with_a_yes_to_skipping_are_shown_when_it_asks_again(approved):
    approved.reviews = lambda session, stage: session.ends(sessions.FAILED, "It broke.")
    approved.goes_on()
    approved.answer("held", "skip")
    approved.goes_on()
    approved.answer("skip", "yes", words="Mind the hinge.")
    approved.goes_on()
    assert "Mind the hinge." in approved.question("held")["question"] and "wasn't skipped" in approved.question("held")["question"]


def test_what_the_owner_wanted_first_can_be_given_up(approved):
    approved.goes_on()
    approved.builds = lambda session, stage: session.ends(sessions.FAILED, "It broke.")
    approved.answer("merge", "first", words="Paint it green.")
    approved.goes_on()
    approved.answer("held", "skip")
    approved.goes_on()
    approved.answer("skip", "yes")
    approved.goes_all_the_way()


def test_another_tool_for_one_review_stays_when_only_the_title_changes(approved):
    approved.tools.each["codex"].fails = [AeError("Codex is gone.")] * 9
    approved.goes_on()
    approved.answer("held", "use claude")
    approved.goes_on()
    version = approved.work.task["version"]
    approved.works.change(approved.task, title="The gate")  # as it is
    assert approved.work.task["version"] == version
    approved.goes_on()
    approved.answer("held", "use claude")
    approved.reviews = lambda session, stage: None
    approved.begins()
    approved.works.hold(approved.task)
    approved.works.change(approved.task, title="The old gate")
    assert approved.work.stage["name"] == "second review" and approved.work.stage["plan"]["tool"] == "claude"


def test_a_tool_that_is_there_again_goes_on(approved):
    approved.tools.each["codex"].fails = [AeError("Codex isn't installed, or isn't on the PATH.")]
    approved.goes_on()
    approved.answer("held", "again")
    approved.goes_all_the_way()


def test_one_that_is_signed_out_is_said_once_and_not_tried_over_and_over(approved):
    approved.tools.does = lambda session, text: session.ends(sessions.SIGNED_OUT, "Claude Code isn't signed in.")
    approved.goes_on()
    assert len(approved.tools.opened) == 1 and "isn't signed in" in approved.question("held")["question"]
    approved.tools.does = approved.does
    approved.answer("held", "again")
    approved.goes_all_the_way()


def test_a_limit_is_waited_for_with_the_same_tool_and_the_owner_can_choose_not_to(approved):
    approved.tools.does = lambda session, text: session.ends(sessions.LIMIT, "The limit is over at 6.", 5000)
    approved.goes_on()
    asked = approved.question("held")
    assert "The limit is over at 6." in asked["question"] and len(approved.tools.opened) == 1
    assert approved.works._patience() == 4000
    approved.goes_on()
    assert approved.question("held")["id"] == asked["id"] and len(approved.tools.opened) == 1
    approved.tools.does, approved.now = approved.does, 5001.0
    approved.goes_all_the_way()
    assert approved.store.decision(asked["id"])["state"] == "withdrawn"
    assert {one["tool"] for one in approved.work.attempts if one["role"] == "builder"} == {"claude"}


def test_a_stage_that_fails_three_times_waits_for_the_owner(approved):
    approved.tools.does = lambda session, text: session.ends(sessions.FAILED, "Out of paint.")
    approved.goes_on()
    assert len(approved.tools.opened) == 3
    assert "It failed 3 times. Out of paint." in approved.question("held")["question"]
    approved.goes_on()
    assert len(approved.tools.opened) == 3
    approved.tools.does = approved.does
    approved.answer("held", "again")
    approved.goes_all_the_way()


def test_carrying_on_after_checks_that_failed_runs_them_again_and_the_page_waits_for_none_of_it(approved, ran, monkeypatch):  # noqa: F811
    """Someone may have put it right since, such as what was missing on the laptop."""
    quick, stops = checks.run, []

    def run(*args, stop=None, **more):
        stops.append(stop.is_set())
        if stop.is_set():
            raise checks.Stopped
        return quick(*args, stop=stop, **more)

    monkeypatch.setattr(checks, "run", run)
    ran.why = "2 failed"
    approved.goes_on()
    assert "failed" in approved.question("held")["question"]
    ran.why, before = "", len(stops)
    approved.works.carry_on(approved.task)
    assert len(stops) == before
    approved.goes_on()
    assert not any(stops) and len(stops) == before + 1 and approved.question("merge")


def test_a_builder_that_says_it_is_not_finished_goes_to_the_owner(approved):
    approved.tools.does = lambda session, text: approved.builds(
        session, "build", finished=False, left=["The hinge is missing."])
    approved.goes_on()
    assert "The hinge is missing." in approved.question("held")["question"] and len(approved.tools.opened) == 1
    approved.tools.does = approved.does
    approved.answer("held", "again", words="The hinge is in the shed.")
    approved.goes_on()
    assert approved.tools.opened[1].resumed and "The hinge is in the shed." in approved.asked[0][1]
    assert "You were stopped" not in approved.asked[0][1]


def test_a_reviewer_that_is_not_new_is_ended_and_another_begins(approved, monkeypatch):
    really = approved.tools.each["codex"]._open
    old = []

    def _open(start, session):
        opened = really(start, session or (old.pop() if old else ""))
        return opened

    monkeypatch.setattr(approved.tools.each["codex"], "_open", _open)
    builds = approved.builds

    def then(session, stage, **report):
        old[:] = [session.id] if stage == "build" else []
        builds(session, stage, **report)

    approved.builds = then
    approved.goes_on()
    tries = [one for one in approved.work.attempts if one["role"] == "reviewer"]
    assert [(one["state"], one["how"]) for one in tries] == [("failed", "not new"), ("finished", ""), ("finished", "")]
    assert approved.tools.each["codex"].opened[0].got == []  # it was never asked anything
    assert approved.tools.each["codex"].opened[0]._over.is_set()


# What the agents did


@pytest.mark.parametrize("finds", [[[MUST], []], [[], []]], ids=["with a finding", "with nothing found"])
def test_checks_that_fail_during_a_review_go_to_the_next_fix_with_what_was_found(approved, ran, finds):  # noqa: F811
    ran.why, approved.finds = "It ended with 1.", finds
    builds = approved.builds

    def then(session, stage, **report):
        ran.why = "" if stage == "fix" else ran.why
        builds(session, stage, **report)

    approved.builds = then
    approved.goes_on()
    (_, build), (_, first), (_, fix), (_, second) = approved.asked
    assert "ae ran the checks, and they failed. It ended with 1.\nThe end of what they said:\n\nwhat it said" in fix
    assert ("It squeaks." in fix) == bool(finds[0]) and "running that now" in first
    assert approved.question("merge")["about"]["fits"] and approved.stages()[2] == ("fix", "done")


def test_checks_that_fail_with_no_review_left_go_back_to_the_one_that_built_it(approved, ran):  # noqa: F811
    approved.finds = [[], [MUST]]
    builds = approved.builds

    def then(session, stage, **report):
        ran.why = "It ended with 1." if stage == "final fixes" and not session.resumed else ""
        builds(session, stage, **report)

    approved.builds = then
    approved.goes_on()
    assert [one["state"] for one in approved.work.attempts if one["role"] == "builder"] == ["finished"] * 3
    first, again = approved.tools.each["claude"].opened[-2:]
    assert first.id == again.id
    assert "they failed" in approved.asked[-1][1] and approved.question("merge")["about"]["fits"]


# The checks run while a reviewer reads


class Slow:
    """Checks that go on until they're let go, or ended as ae ends them."""

    def __init__(self, ran, bench):  # noqa: F811
        self.bench, self.began, self.go, self.ended = bench, threading.Event(), threading.Event(), []
        self.why = ""

        def run(command, folder, cache, stop=None, **more):
            ran.commands.append((command, folder))
            self.began.set()
            while not self.go.wait(0.005):
                if stop.is_set():
                    self.ended.append(command)
                    raise checks.Stopped
            return checks.Ran(1 if self.why else 0, "what it said", 1.0, self.why)

        self.run = run


@pytest.fixture
def slow(approved, ran, monkeypatch):  # noqa: F811
    slow = Slow(ran, approved)
    monkeypatch.setattr(checks, "run", slow.run)
    yield slow
    slow.go.set()


def reviewing(bench, slow):
    """A reviewer that's in the middle of it, with the checks running beside it."""
    quick = bench.does

    def does(session, text):
        if bench.at_work.going["role"] == "builder":
            return quick(session, text)
        session._said("bit", "I'm on it.")

    bench.tools.does = does
    bench.works.go_on()
    bench.until(lambda: not bench.agent)  # the builder
    reviewer = bench.begins()
    bench.until(lambda: slow.began.is_set() and bench.store.has_worked(bench.work.last["id"]))
    bench.tools.does = quick
    return reviewer


def checks_of(bench):
    return [(one["sha"], one["passed"]) for one in bench.work.evidence if one["kind"] == "checks"]


def test_they_run_beside_the_reviewer_in_the_worktree_while_it_reads_in_a_copy(approved, slow, ran, git):  # noqa: F811
    reviewer = reviewing(approved, slow)
    copy = reviewer.start.folder
    assert ran.commands == [("make check", approved.folder)] and copy != approved.folder.resolve()
    assert git("rev-parse", "HEAD", cwd=copy) == approved.work.sha and git("status", "--porcelain", cwd=copy) == ""
    assert approved.works.does(approved.task) == "Running the checks: make check"
    slow.go.set()
    approved.until(lambda: not approved.beside)
    assert checks_of(approved) == [(approved.work.sha, True)] and approved.work.going  # kept before the review is over
    approved.works.go_on()
    assert not approved.beside and len(ran.commands) == 1
    approved.reviews(reviewer, "first review")
    approved.goes_on()
    assert not copy.exists() and approved.question("merge")
    shas = [sha for sha, _ in checks_of(approved)]
    assert len(shas) == len(set(shas)) == len(ran.commands) == 2  # once for each commit


def test_a_review_that_is_over_first_waits_for_them_and_nothing_else_begins(approved, slow):
    reviewer = reviewing(approved, slow)
    approved.reviews(reviewer, "first review")
    approved.until(lambda: not approved.agent)
    approved.works.go_on()
    assert workflow.next_step(approved.work).do == "look" and not approved.open_questions()
    assert approved.works.does(approved.task) == "Running the checks: make check"
    slow.go.set()
    approved.goes_all_the_way()


@pytest.mark.parametrize("how", ["hold", "close", "drop", "change", "killed"])
@pytest.mark.parametrize("review_is_over", [False, True])
def test_whatever_ends_the_work_ends_both(approved, slow, how, review_is_over):
    reviewer = reviewing(approved, slow)
    if review_is_over:
        approved.reviews(reviewer, "first review")
        approved.until(lambda: not approved.agent)
    {"hold": lambda: approved.works.hold(approved.task), "close": approved.works.close, "killed": approved.killed,
     "drop": lambda: approved.works.drop(approved.task),
     "change": lambda: approved.works.change(approved.task, title="The green gate")}[how]()
    assert slow.ended == ["make check"] and reviewer._over.is_set()
    assert not approved.agent and not approved.beside
    assert checks_of(approved) == [] and not approved.work.going


@pytest.mark.parametrize("review_is_over", [False, True])
@pytest.mark.parametrize("how", ["stopped", "ae ends", "ae is killed"])
def test_after_a_stop_only_what_was_not_done_is_done_again(approved, slow, ran, how, review_is_over):  # noqa: F811
    reviewer = reviewing(approved, slow)
    if review_is_over:
        approved.reviews(reviewer, "first review")
        approved.until(lambda: not approved.agent)
    else:
        slow.go.set()
        approved.until(lambda: checks_of(approved))
    {"stopped": lambda: approved.works.hold(approved.task), "ae ends": approved.again, "ae is killed": approved.killed}[how]()
    slow.go.set()
    if how == "stopped":
        approved.works.carry_on(approved.task)
    approved.goes_all_the_way()
    first = approved.work.stages[1]["id"]
    tries = [one["state"] for one in approved.work.attempts if one["stage"] == first]
    assert (len(tries), len(ran.commands)) == ((1, 3) if review_is_over else (2, 2)), tries
    if not review_is_over:  # it goes on in its own conversation, so in the same place
        again = approved.tools.each["codex"].opened[1]
        assert again.id == reviewer.id and again.start.folder == reviewer.start.folder
        assert "and it passed. Don't run it again." in again.got[0]


def test_an_edit_of_the_owners_while_ae_was_closed_is_asked_about_and_told_to_nobody(approved, slow):
    reviewing(approved, slow)
    approved.works.close()
    (approved.folder / "gate.txt").write_text("the owner's own edit")
    approved.again()
    slow.go.set()
    approved.goes_on()
    assert "gate.txt" in approved.question("held")["question"]
    assert not any("Not committed" in text for _, text in approved.asked)


@pytest.mark.parametrize("review_is_over", [False, True])
@pytest.mark.parametrize("how", ["stopped", "ae ends", "ae is killed"])
def test_what_checks_that_were_cut_off_left_goes_to_the_next_builder(approved, slow, how, review_is_over):
    """A test can have a file there for a moment. It's in nobody's way, and ae deletes nothing."""
    reviewer = reviewing(approved, slow)
    (approved.folder / "half.txt").write_text("a test was writing this")
    if review_is_over:
        approved.reviews(reviewer, "first review")
        approved.until(lambda: not approved.agent)
    {"stopped": lambda: approved.works.hold(approved.task), "ae ends": approved.again, "ae is killed": approved.killed}[how]()
    slow.go.set()
    builds, approved.finds = approved.builds, [[], []]

    def then(session, stage, **report):
        if stage == "fix":
            (session.start.folder / "half.txt").unlink()
        builds(session, stage, **report)

    approved.builds = then
    if how == "stopped":
        approved.works.carry_on(approved.task)
    approved.goes_all_the_way()
    (fix,) = [text for _, text in approved.asked if "half.txt" in text]
    assert "stopped in the middle" in fix and "they failed" not in fix and approved.stages()[2] == ("fix", "done")


def test_letting_it_go_on_while_both_are_going_stops_neither(approved, slow):
    reviewer = reviewing(approved, slow)
    approved.works.carry_on(approved.task)
    assert not slow.ended and approved.beside and not reviewer._over.is_set()
    slow.go.set()
    approved.reviews(reviewer, "first review")
    approved.goes_all_the_way()


def test_checks_that_ae_cannot_run_beside_it_run_once_the_review_is_over(approved, monkeypatch, capsys):
    check, tries = approved.works.merging.check, []

    def breaks_first(task, *args, beside=False, **more):
        tries.append(beside)
        if beside:
            raise OSError("No room")
        return check(task, *args, **more)

    monkeypatch.setattr(approved.works.merging, "check", breaks_first)
    approved.goes_all_the_way()
    assert tries == [True, False, True, False] and "No room" in capsys.readouterr().err


def test_what_the_checks_leave_goes_to_the_next_builder_and_the_reviewer_never_sees_it(approved, ran, git):  # noqa: F811
    seen = []

    def leaves(folder):
        if not (folder / ".gitignore").exists():
            (folder / "report.txt").write_text("x")
            (folder / "gate.txt").write_text("changed by a test\n")

    ran.does = leaves
    reviews, builds = approved.reviews, approved.builds

    def then(session, stage):
        approved.until(lambda: not approved.beside and checks_of(approved) or stage != "first review")
        seen.append(git("status", "--porcelain", cwd=session.start.folder))
        reviews(session, stage)

    def ignores(session, stage, **report):
        if stage == "fix":
            approved.commit(session.start.folder, ".gitignore", "report.txt\n")
        builds(session, stage, **report)

    approved.reviews, approved.builds, approved.finds = then, ignores, [[], []]
    approved.goes_all_the_way()
    assert seen == ["", ""]
    assert "report.txt" in approved.asked[2][1] and approved.stages()[2] == ("fix", "done")


def test_without_checks_the_reviewer_reads_in_the_worktree_as_before(bench, ran, repo):  # noqa: F811
    bench.propose(checks="")
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    assert ran.commands == [] and "ae checked nothing" in bench.question("merge")["question"]
    assert {one.start.folder for one in bench.tools.opened} == {bench.folder.resolve()}
    assert "The project has no command that checks it." in bench.asked[1][1]
    assert not list(repo.parent.glob("*-review*"))


def test_a_copy_from_before_ae_was_killed_is_removed_as_it_starts(approved, slow):
    copy = reviewing(approved, slow).start.folder
    approved.killed()
    assert copy.exists()
    approved.works.hold(approved.task)
    approved.works.go_on()
    assert not copy.exists()


def test_a_copy_that_cannot_be_removed_stops_nothing(approved, monkeypatch):
    monkeypatch.setattr("ae.service.copies._remove", lambda place: (_ for _ in ()).throw(PermissionError("in use")))
    approved.goes_all_the_way()
    folders = [one.start.folder.name for one in approved.tools.each["codex"].opened]
    assert folders == ["shop-1-the-gate-review", "shop-1-the-gate-review-2"]
    assert approved.work.task["tidied"] == "yes" and not approved.folder.exists()


def test_a_review_that_cannot_be_read_is_done_again(approved):
    found = [[{**MUST, "text": " "}], [MUST], []]
    approved.reviews = lambda session, stage: approved.reports(session, {**FINE, "findings": found.pop(0)})
    approved.goes_on()
    tries = [one for one in approved.work.attempts if one["role"] == "reviewer"]
    assert len(tries) == 3 and approved.question("merge")


def test_a_finding_that_got_no_answer_goes_back(approved):
    said = [[], [{"finding": "1", "state": "left", "came": ""}], [{"finding": "#1", "state": "left", "came": "It's old."}]]
    builds = approved.builds
    approved.builds = lambda session, stage, **report: builds(
        session, stage, **({"answers": said.pop(0)} if stage == "fix" else {}))
    approved.goes_on()
    (finding,) = approved.work.findings
    assert (finding["state"], finding["came"], said) == ("left", "It's old.", [])
    assert "1 finding wasn't fixed." in approved.question("merge")["question"]


# When ae itself can't go on


def test_a_worktree_that_is_gone_is_asked_about_and_not_tried_over_and_over(approved):
    session = works_on(approved)
    folder = session.start.folder
    folder.rename(folder.with_name("elsewhere"))
    session.crashes()
    approved.until(lambda: not approved.agent)
    approved.goes_on()
    asked = approved.question("held")
    assert str(folder) in asked["question"]
    approved.goes_on()
    assert approved.question("held")["id"] == asked["id"]
    folder.with_name("elsewhere").rename(folder)
    approved.tools.does = approved.does
    approved.answer("held", "again")
    approved.goes_all_the_way()


def test_an_agent_that_ae_lost_track_of_is_not_waited_for(approved, monkeypatch):
    monkeypatch.setattr("ae.service.workers.Worker", lambda *_: (_ for _ in ()).throw(OSError("No room")))
    approved.goes_on()
    assert "No room" in approved.question("held")["question"] and not approved.work.going
    monkeypatch.undo()


def test_ae_that_ends_and_starts_again_goes_on_where_it_was(approved):
    session = works_on(approved)
    approved.says_a_bit(session)
    approved.again()
    assert (approved.work.last["state"], approved.work.last["why"]) == ("stopped", "ae stopped")
    approved.tools.does = approved.does
    approved.goes_all_the_way()
    assert approved.tools.opened[1].id == session.id
    assert [one["state"] for one in approved.work.attempts if one["role"] == "builder"] == [
        "stopped", "finished", "finished"]


# The merge


def test_a_no_to_the_merge_asks_what_should_happen_instead(approved):
    approved.goes_on()
    approved.answer("merge", "no")
    approved.goes_on()
    asked = approved.question("held")
    assert [(one["id"], one["label"]) for one in asked["options"]][0] == ("again", "Ask me again")
    assert "You said: No" in asked["question"]
    approved.answer("held", "again")
    approved.goes_on()
    assert approved.question()["kind"] == "merge"
    approved.goes_all_the_way()


def test_a_yes_with_words_merges_nothing_and_the_words_go_to_another_review(approved, git, repo):
    approved.goes_on()
    before = git("rev-parse", "main", cwd=repo)
    approved.answer("merge", "yes", words="But change the title first")
    approved.goes_on()
    assert git("rev-parse", "main", cwd=repo) == before
    assert "But change the title first" in approved.question("held")["question"]
    approved.answer("held", "again")
    approved.goes_on()
    approved.answer("merge", "round", words="Change the title")
    approved.goes_on()
    assert "Change the title" in approved.asked[-1][1]
    assert approved.question("merge")["about"]["rounds"] == 3


def test_work_that_was_not_merged_can_be_stopped(approved, git, repo):
    approved.goes_on()
    approved.answer("merge", "no")
    approved.goes_on()
    approved.answer("held", "drop")
    approved.goes_on()
    assert approved.work.task["state"] == "dropped" and approved.folder.exists() and not approved.open_questions()


def test_only_the_repair_of_a_conflict_may_merge_and_it_starts_by_itself(approved, git, repo, commit):  # noqa: F811
    approved.goes_on()
    commit(repo, "gate.txt", "another gate\n")
    old = approved.question("merge")
    builds = approved.builds

    def then(session, stage, **report):
        if stage == "repair 1":
            main = git("rev-parse", "main", cwd=repo)
            assert f"git merge {main}" in approved.asked[-1][1]
            assert "git merge *" not in session.start.limits.never and "gh pr merge *" in session.start.limits.never
            git("merge", "-X", "ours", "--no-edit", main, cwd=session.start.folder)
            return approved.reports(session, BUILT)
        builds(session, stage, **report)

    approved.builds = then
    approved.answer("merge", "yes")
    approved.goes_on()
    assert approved.stages()[-2:] == [("repair 1", "done"), ("done", "waiting")]
    asked = approved.question("merge")
    assert asked["about"]["sha"] != old["about"]["sha"] and asked["about"]["repaired"][0]["files"] == ["gate.txt"]
    assert "gate.txt clashed with it" in asked["question"] and "Nobody reviewed the last changes." in asked["question"]
    assert [one["id"] for one in asked["options"]] == ["unreviewed", "first", "round", "no"]
    assert git("show", "main:gate.txt", cwd=repo) == "another gate"
    approved.answer("merge", "round")
    approved.goes_on()
    assert ("review 3", "done") in approved.stages()
    assert f"git diff {git('rev-parse', 'main', cwd=repo)}..." in approved.asked[-1][1]
    approved.goes_all_the_way()


def test_when_main_moved_on_the_owner_is_asked_again(approved, repo, commit):  # noqa: F811
    approved.goes_on()
    commit(repo, "pond.txt")
    approved.answer("merge", "yes")
    approved.goes_on()
    assert "only what was new on main came in" in approved.question("merge")["question"]
    approved.goes_all_the_way()


def test_a_review_that_keeps_failing_can_be_skipped_by_the_owner_who_is_asked_once_more(approved):
    approved.reviews = lambda session, stage: session.ends(sessions.FAILED, "It broke.")
    approved.goes_on()
    approved.answer("held", "skip")
    approved.goes_on()
    assert approved.question()["question"] == "Skip the first review of The gate?"
    approved.answer("skip", "yes")
    del approved.reviews
    approved.goes_on()
    assert approved.stages()[1] == ("first review", "skipped")
    assert "The first review was skipped." in approved.question("merge")["question"]


# Around it


def test_a_ticket_that_cannot_be_changed_holds_nothing_up_and_is_tried_again(approved, monkeypatch):
    from ae.tickets.files import Files

    really, tried = Files.set_status, []

    def set_status(self, ticket, status):
        tried.append(status)
        if approved.now < 3000:
            raise AeError("GitHub can't be reached.")
        really(self, ticket, status)

    monkeypatch.setattr(Files, "set_status", set_status)
    approved.goes_all_the_way()
    assert tried == ["in progress"] and approved.ticket.status == "idea"
    assert approved.works._patience() == 900
    approved.now = 4000.0
    approved.goes_on()
    assert approved.ticket.status == "done" and approved.works._patience() is None


def test_the_ticket_is_done_only_once_main_has_it(approved, monkeypatch):
    from ae.tickets.files import Files

    really, seen = Files.set_status, []

    def set_status(self, ticket, status):
        seen.append((status, approved.work.task["state"]))
        really(self, ticket, status)

    monkeypatch.setattr(Files, "set_status", set_status)
    approved.goes_all_the_way()
    assert [status for status, _ in seen] == ["in progress", "in review", "done"]
    assert [status for status, how in seen if how == "done"] == ["done"]


def test_a_worktree_that_cannot_be_tidied_up_says_why_and_the_work_is_done(approved, monkeypatch):
    monkeypatch.setattr(approved.works.merging, "tidy", lambda task: (_ for _ in ()).throw(AeError("Someone is in it.")))
    approved.goes_all_the_way()
    assert approved.work.task["tidied"] == "Someone is in it."
    approved.again()
    approved.goes_on()
    assert approved.work.task["tidied"] == "yes" and not approved.folder.exists()
