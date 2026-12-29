"""What the engine lets an agent do, whom it takes, and what it tells them of the owner's words."""

import pytest
from engine_tools import (  # noqa: F401
    approved, bench, checks_of, left_over, needs_the_network, reviewing, says, slow, talk, works_on,
)
from outside import commit, github, programs, ran  # noqa: F401
from simulated_work import BUILT

from ae import sessions
from ae.errors import AeError
from ae.rules import rip

pytestmark = pytest.mark.night_on_windows


def test_a_folder_can_be_kept_for_good(approved):
    left_over(approved)
    approved.answer("folder", "keep")
    approved.goes_on()
    approved.again()
    approved.goes_on()
    assert approved.work.task["tidied"] == "kept" and (approved.folder / "notes.txt").exists()
    assert not approved.open_questions()


def test_a_commit_made_after_the_merge_is_never_offered_for_deleting(approved, commit):  # noqa: F811
    left_over(approved)
    commit(approved.folder, "later.txt")
    (approved.folder / "notes.txt").write_text("again\n")
    approved.answer("folder", "delete")
    approved.goes_on()
    assert approved.folder.exists() and not approved.open_questions() and approved.work.task["tidied"] not in ("yes", "")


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


def test_a_change_of_what_was_agreed_shuts_the_network_again(approved):
    needs_the_network(approved)
    approved.answer("held", "network")
    approved.works.change(approved.task, agreed={**approved.work.task["agreed"], "what": "Another gate."})
    approved.tools.does = approved.does
    approved.answer("work", "yes")
    approved.goes_on()
    assert not any(one.start.limits.sandbox.network for one in approved.tools.opened)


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


def test_the_merge_question_has_what_no_agent_was_left_to_hear(approved):
    approved.finds = [[], []]
    reviews = approved.reviews
    approved.reviews = lambda session, stage: reviews(session, stage) if stage == "first review" else None

    def is_at_the_second():
        approved.works.go_on()
        now = approved.work
        return now.going and now.stage["name"] == "second review" and approved.tools.opened[-1].got

    approved.until(is_at_the_second)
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


@pytest.fixture
def python(tmp_path):
    """One outside the project, by its path."""
    file = tmp_path / "tools" / "python.exe"
    file.parent.mkdir()
    file.write_text("made up")
    return file.as_posix()


def test_a_yes_for_good_to_tests_names_the_python_the_folders_and_the_runner(approved, python):
    session = works_on(approved)
    session.asks(f'$env:PYTHONPATH="src"; & "{python}" -m pytest tests')
    approved.until(lambda: approved.open_questions())
    asked = approved.question("permission")
    assert asked["options"][1]["label"] == f"Yes, and stop asking about PYTHONPATH=src {python} -m pytest here"
    assert "note" not in asked["about"]
    approved.answer("permission", "always")
    session.asks(f"PYTHONPATH=src {python} -m pytest tests/test_till.py")
    approved.until(lambda: len(session.answered) == 2)
    assert session.answered[1][1] is True and not approved.open_questions()


def test_checks_that_are_agreed_with_a_python_by_its_path_stand_from_the_start(bench, python):
    checks = f"PYTHONPATH=src {python} -m pytest"
    bench.propose(checks=checks)
    bench.goes_on()
    bench.answer("work", "yes")
    unasked = works_on(bench).start.limits.unasked
    assert unasked(f"{checks} tests/test_till.py") and unasked(f'$env:PYTHONPATH="src"; & "{python}" -m pytest', True)
    assert not unasked(f"{python} -m pytest") and not unasked(f"PYTHONPATH=src {python} -c pass")


def test_agreed_checks_by_a_python_in_the_worktree_stand_too(bench, tmp_path):
    checks, tools = ".venv/Scripts/python.exe -m pytest", tmp_path / "Python312"
    tools.mkdir()
    bench.propose(checks=checks)
    bench.goes_on()
    bench.answer("work", "yes")
    session = works_on(bench)
    assert not session.start.limits.unasked(checks)  # it isn't there yet
    environment = bench.folder / ".venv"
    (environment / "Scripts").mkdir(parents=True)
    (environment / "Scripts" / "python.exe").write_text("made up")
    (environment / "pyvenv.cfg").write_text(f"home = {tools}\n", encoding="utf-8")
    assert bench.works._job(bench.work, {"sessions": []}, "x", None).standing == [f"{checks} (made from {tools})"]


def test_a_yes_for_a_python_in_the_worktree_says_what_that_means_and_ends_with_it(approved, tmp_path):
    session, tools = works_on(approved), tmp_path / "Python312"
    tools.mkdir()
    environment = approved.folder / ".venv"
    (environment / "Scripts").mkdir(parents=True)
    (environment / "Scripts" / "python.exe").write_text("made up")
    (environment / "pyvenv.cfg").write_text(f"home = {tools}\n", encoding="utf-8")
    command = "PYTHONPATH=src .venv/Scripts/python.exe -m pytest"
    session.asks(f"{command} tests")
    approved.until(lambda: approved.open_questions())
    asked = approved.question("permission")
    assert asked["options"][1]["label"] == f"Yes, and stop asking about {command} (made from {tools}) here"
    assert "can be changed by whoever works in it" in asked["about"]["note"]
    approved.answer("permission", "always")
    session.asks(f"{command} tests/test_till.py")
    approved.until(lambda: len(session.answered) == 2)
    assert session.answered[1][1] is True and not approved.open_questions()
    (tmp_path / "other").mkdir()
    (environment / "pyvenv.cfg").write_text(f"home = {tmp_path / 'other'}\n", encoding="utf-8")
    session.asks(command)
    approved.until(lambda: approved.open_questions() or len(session.answered) == 3)
    assert approved.open_questions() and len(session.answered) == 2


@pytest.mark.parametrize("more", [{"usual": False}, {"what": sessions.OTHER}], ids=["in another way", "something else"])
def test_a_yes_for_good_covers_only_that_command_run_as_usual(approved, more):
    """Such as in another folder, or outside of what holds the agent."""
    session = works_on(approved)
    session.asks("make test")
    approved.until(lambda: approved.open_questions())
    approved.answer("permission", "always")
    session.asks("make test", **more)
    approved.until(lambda: approved.open_questions() or len(session.answered) == 2)
    assert approved.open_questions() and len(session.answered) == 1


@pytest.fixture
def papers(approved, tmp_path):
    """A folder outside the project that the owner opened for its lead."""
    folder = tmp_path.resolve() / "papers"
    folder.mkdir()
    (folder / "costs.md").write_text("30", encoding="utf-8")
    asks = sessions.Asks("q", sessions.PERMISSION, sessions.READ, str(folder / "costs.md")).as_data()
    row = approved.store.begin_session(approved.work.task["conversation"], "claude")["id"]
    approved.store.record(row, {**asks, "opens": str(folder)})
    approved.answer("permission", "opens")
    assert len(approved.store.state()["opened"]) == 1
    return folder


def test_a_folder_that_the_lead_may_read_in_is_not_open_to_a_worker(approved, papers):
    session = works_on(approved)
    session.asks(str(papers / "costs.md"), sessions.READ)
    approved.until(lambda: approved.open_questions() or session.answered)
    (one,) = approved.open_questions()
    assert not session.answered and "opens" not in one["about"] and "opens" not in [option["id"] for option in one["options"]]


def test_neither_a_builder_nor_a_reviewer_starts_with_it(approved, papers):
    approved.goes_on()
    assert {one.start.limits.edits for one in approved.tools.opened} == {True, False}
    for one in approved.tools.opened:
        assert one.start.limits.shut_in == one.start.limits.may_read == () and str(papers) not in one.start.instructions


def test_a_yes_for_good_in_another_project_does_not_count_here(approved, home):
    store = approved.store
    other = store.make_project("Pond", [str(home)])["conversation"]["id"]
    asks = store.begin_session(other, "claude")["id"]
    store.record(asks, sessions.Asks("q", sessions.PERMISSION, sessions.RUN, "npm test").as_data())
    (asked,) = approved.open_questions()
    store.answer(asked["id"], ["always"], "")
    session = works_on(approved)
    assert not session.start.limits.unasked("npm test")
    session.asks("npm test")
    approved.until(lambda: approved.open_questions() or session.answered)
    assert approved.open_questions() and not session.answered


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


def test_one_that_is_signed_out_is_said_once_and_not_tried_over_and_over(approved):
    approved.tools.does = lambda session, text: session.ends(sessions.SIGNED_OUT, "Claude Code isn't signed in.")
    approved.goes_on()
    assert len(approved.tools.opened) == 1 and "isn't signed in" in approved.question("held")["question"]
    approved.tools.does = approved.does
    approved.answer("held", "again")
    approved.goes_all_the_way()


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


# While the owner lets her rip, and no sandbox holds an agent.


def rips(bench, on=True):
    store = bench.store
    project = store.state()["projects"][0]["id"]
    store.let_rip(project, on, *[one["id"] for one in store.state()["rips"]])
    bench.works.let_rip(project)
    return project


def permissions(bench):
    return [one for one in bench.store.state()["decisions"] if one["kind"] == "permission"]


def test_what_a_builder_may_not_do_by_itself_is_refused_each_time_and_never_a_question(approved):
    session = works_on(approved)
    project = rips(approved)
    for number in (1, 2):
        session.asks("npm run ship")
        approved.until(lambda: len(session.answered) == number, "ae's own answer")
    assert session.answered == [("npm run ship", False, rip.NOT_BY_ITSELF)] * 2 and not permissions(approved)
    session.does("npm run ship", rip.NOT_BY_ITSELF)
    session.does("npm test", "1 failed")
    approved.until(lambda: approved.store.refused(project), "what was refused")
    (its,) = approved.store.refused(project)
    assert (its["id"], its["count"], its["commands"]) == (approved.task, 1, True) and its["ticket"]
    assert its["steps"][0]["about"] == "npm run ship"


def test_what_a_builder_asked_before_is_settled_once_she_rips(approved):
    session = works_on(approved)
    session.asks("npm run ship")
    approved.until(lambda: permissions(approved), "the question")
    rips(approved)
    assert session.answered == [("npm run ship", False, rip.NOT_BY_ITSELF)]
    assert not permissions(approved) and approved.agent.asks() == ""


def test_what_is_asked_just_as_she_is_let_rip_is_settled_too(approved, monkeypatch):
    session, really = works_on(approved), approved.store.record

    def record(row, told):
        given = really(row, told)
        if told["kind"] == "asks":
            store = approved.store
            store.let_rip(store.state()["projects"][0]["id"], True)
        return given

    monkeypatch.setattr(approved.store, "record", record)
    session.asks("npm run ship")
    approved.until(lambda: session.answered, "ae's own answer")
    assert session.answered == [("npm run ship", False, rip.NOT_BY_ITSELF)] and not permissions(approved)


def test_failing_tests_about_signing_in_are_not_listed_as_refused(approved):
    session, project = works_on(approved), rips(approved)
    session.does("npm test", "expected 'You are not logged in'")
    session.does("npm run ship", "You are not logged in")
    approved.until(lambda: approved.store.refused(project), "what was refused")
    assert [one["about"] for one in approved.store.refused(project)[0]["steps"]] == ["npm run ship"]


def test_a_builder_gets_the_checks_that_were_agreed(approved):
    assert works_on(approved).start and approved.agent._worker.job.agreed == approved.work.task["agreed"]["checks"] != ""


def test_with_it_off_a_builder_asks_as_before(approved):
    session = works_on(approved)
    rips(approved)
    rips(approved, False)
    session.asks("npm run ship")
    approved.until(lambda: permissions(approved), "the question")
    assert not session.answered


def test_an_agent_that_begins_while_she_rips_knows(approved):
    rips(approved)
    start = works_on(approved).start
    assert "No command is ever a question" in start.instructions and start.limits.goes()
    rips(approved, False)
    assert not start.limits.goes()
