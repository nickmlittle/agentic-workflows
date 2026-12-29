"""Building a design that the owner said yes to, with everything real but the agents: each of them gets exactly that one, and
nothing is built from any other. Who may say yes to what is in `gate/test_only_the_chosen_design_is_built.py`."""

import re
from pathlib import Path

import pytest
from engine_tools import bench  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401
from simulated_work import BUILT, a_moment_later
from test_service_designer import git, news

from ae.errors import AeError
from ae.rules import going, workflow
from ae.service import designs

pytestmark = pytest.mark.git
ITS_FILE = re.compile(r"The design that this is built from is in `(.+?)`\.")


@pytest.fixture
def three(bench):  # noqa: F811
    """There are A, B and C to try. What each agent then finds beside it is kept as it was at that moment."""
    bench.wants_designs(3, title="The gate", ticket="")
    bench.goes_on()
    heard(bench)
    a_moment_later()
    bench.beside_them, does = [], bench.tools.does

    def looks(session, text):
        found = ITS_FILE.search(text)
        if found:
            file = Path(found[1])
            assert any(Path(one).resolve() == file.resolve() for one in session.start.limits.may_read), "it may read it"
            bench.beside_them.append((bench.at_work.stage["name"], file.read_bytes(), text))
        does(session, text)

    bench.tools.does = looks
    return bench


def heard(bench):  # noqa: F811
    for one in bench.store.news(bench.chat):
        bench.store.heard_news(one["id"])


def changed(bench, version, **more):  # noqa: F811
    """The next version, as the owner wants something else."""
    work = bench.task
    bench.wants_changed(bench.owner_says(f"Once more, {version}"), start=version - 1, **more)
    bench.goes_on()
    bench.task = work


def presses(bench):  # noqa: F811
    bench.goes_on()
    bench.answer("work", "yes")


def test_every_agent_gets_exactly_that_design_and_its_words(three):
    """B of version 1, though there's a version 2 by then. The builder, both reviewers and whoever fixes something."""
    changed(three, 2)
    was = designs.read(three.store, three.sets[0]["id"], "B")
    three.takes("B", 1, loose=[{"what": "Which latch?", "pick": "The iron one."}])
    three.goes_all_the_way()
    assert [stage for stage, *_ in three.beside_them] == ["build", "first review", "fix", "second review"]
    assert {page for _, page, _ in three.beside_them} == {was} and b"v1b.html" in was
    for _, _, text in three.beside_them:
        for words in ("B of version 1 of “The gate”, called “Way B”", "What B is.", "Quick.", "Small.", "Which latch?", "The iron one.", "to look at first, as nobody else can: Press it"):
            assert words in text, words
    assert not Path(ITS_FILE.search(three.beside_them[0][2])[1]).exists()  # each copy goes with whoever had it


def test_it_is_not_part_of_what_is_built(three, repo):
    three.takes("B")
    three.goes_all_the_way()
    assert not [one for one in git(repo, "ls-tree", "-r", "--name-only", "main").split() if one.endswith(".html")]


def test_nobody_begins_without_the_press_and_no_words_help(three):
    three.takes("B")
    three.goes_on()
    three.owner_says("Yes, build it")
    three.goes_on()
    assert not three.beside_them and three.question("work")["state"] == "open" and three.work.task["state"] == "proposed"


def test_a_version_that_comes_while_its_folder_is_made_stops_it(three):
    """The yes was on record, and ae had already begun to make a place for it. Nobody has built anything yet."""
    three.takes("B")
    said, really = three.owner_says("And make the latch bigger"), three.works.merging._make

    def meanwhile(*given):
        work = three.task
        three.wants_changed(said)
        three.task = work
        return really(*given)

    three.works.merging._make = meanwhile
    presses(three)
    three.goes_on()
    assert not three.beside_them and three.work.task["state"] == "proposed" and not three.work.task["held"]
    now = workflow.next_step(three.work)
    assert now.do == workflow.OWNER and "There's a version 2 of “The gate” since this was asked" in now.why
    assert len(three.sets) == 2 and not three.open_questions()  # the designer's work went on, and nobody is asked about B


def test_what_an_agent_is_told_is_what_was_said_yes_to_last_however_quickly_that_changed(three):
    """Between reading what's agreed and beginning, the laptop slept. Meanwhile the owner said yes to C instead."""
    three.takes("B")
    task, really, slept = three.task, designs.read, []

    def sleeps(store, set, key):
        page = really(store, set, key)
        if not slept:
            slept.append(key)
            agreed = three.work.task["agreed"]
            store.change(task, agreed={**agreed, **store.to_build(three.chat, "The gate", 1, "C")})
            store.answer(store.ask_about(task, "work")["id"], ["yes"])
        return page

    designs.read = sleeps
    try:
        presses(three)
        three.goes_on()
    finally:
        designs.read = really
    assert slept == ["B"] and three.beside_them and {page for _, page, _ in three.beside_them} == {really(three.store, three.sets[0]["id"], "C")}
    assert all("C of version 1" in text for *_, text in three.beside_them) and not three.work.task["held"]


def test_after_that_the_new_one_is_built_and_only_on_a_new_press(three):
    three.takes("B")
    presses(three)
    three.wants_changed(three.owner_says("The latch a bit bigger"))
    three.task = next(one["id"] for one in three.store.tasks() if one["agreed"].get("design"))
    three.goes_on()
    assert not three.beside_them
    agreed = three.work.task["agreed"]
    three.store.change(three.task, agreed={**agreed, **three.store.to_build(three.chat, "The gate", 2)})
    three.goes_on()
    assert not three.beside_them and "version 2" in three.question("work")["question"]
    three.goes_all_the_way()
    assert {page for _, page, _ in three.beside_them} == {designs.read(three.store, three.sets[1]["id"], "A")}


@pytest.mark.parametrize("what", ["a newer version", "the idea is dropped"])
def test_what_comes_of_the_design_later_changes_nothing_for_work_that_has_begun(three, what):
    was, really, went_on = designs.read(three.store, three.sets[0]["id"], "B"), three.tools.does, []

    def meanwhile(session, text):
        if not went_on:  # the builder is at it
            went_on.append(what)
            if what == "the idea is dropped":
                three.store.drop_idea(three.chat, "The gate")
            else:
                its = three.store.ask_for_change(three.chat, name="The gate", start=1, said=said, count=1, what="It.", changes="Bigger.", stays="All else.", unsure="")
                three.store.hold(its["id"], going.STOPPED_BY_OWNER)  # it goes no further, as only one agent is at work on this bench
        really(session, text)

    three.tools.does = meanwhile
    said = three.owner_says("The latch a bit bigger")
    task = three.takes("B")
    presses(three)
    three.goes_on()
    asked = next(one for one in three.open_questions() if one["task"] == task)
    assert went_on and asked["kind"] == "merge" and "B of version 1" in asked["question"]
    three.works.answered(three.store.answer(asked["id"], ["yes"]))
    three.goes_on()
    assert three.work.task["state"] == "done" and {page for _, page, _ in three.beside_them} == {was} and len(three.beside_them) == 4


def test_an_idea_that_is_picked_up_again_is_asked_about_again_by_ae_itself(three):
    three.takes("B")
    presses(three)
    three.store.drop_idea(three.chat, "The gate")
    three.goes_on()
    assert not three.open_questions() and "You dropped the idea" in workflow.next_step(three.work).why
    three.store.take_up(three.sets[0]["id"])
    three.goes_on()
    assert not three.beside_them and "B of version 1" in three.question("work")["question"]
    three.goes_all_the_way()
    assert three.beside_them


def test_the_engine_goes_on_by_itself_once_the_lead_has_read_what_they_wrote_after_the_yes(three):
    three.takes("B")
    three.goes_on()
    three.answer("work", "yes")
    said = three.store.say(three.chat, "In green, please", "", looking={"set": three.sets[0]["id"], "key": "B"})["id"]
    three.goes_on()
    assert not three.beside_them and not three.work.task["held"]
    three.store.given(said, three._session())
    three.goes_on()
    assert three.beside_them


def test_a_design_that_can_not_be_read_any_more_is_built_by_nobody(three, monkeypatch):
    three.takes("B")
    presses(three)

    def gone(*_):
        raise AeError("Its commit, 1234567, isn't there any more.")

    monkeypatch.setattr(designs, "read", gone)
    three.goes_on()
    assert not three.beside_them and not three.work.attempts and "isn't there any more" in three.question("held")["about"]["why"]


# What the agents say of it


def test_an_agent_has_to_say_what_differs(three):
    three.takes("B")
    told = []

    def leaves_it_out(session, text):
        report = {name: value for name, value in BUILT.items()}
        told.append(session.uses("report", **report))
        three.builds(session, "build")

    really, three.does = three.does, None
    three.tools.does = lambda session, text: leaves_it_out(session, text) if not told else really(session, text)
    presses(three)
    three.goes_on()
    assert told[0][0] is False and "differs" in told[0][1]


def test_the_merge_says_what_differs_and_what_to_look_at(three):
    three.takes("B")
    presses(three)
    three.goes_on()
    asked = three.question("merge")
    assert "No agent has seen how it looks. Look at this first: Press it." in asked["question"] and "B of version 1 of “The gate”" in asked["question"]
    assert asked["about"]["differs"] == [{"stage": "second review", "text": "The latch is grey. The project has no blue."}]
    assert asked["about"]["design"]["look"] == ["Press it."] and asked["about"]["design"]["set"] == three.sets[0]["id"]


def test_what_the_builder_said_differs_stays_said_when_the_reviewers_name_nothing(three):
    """Or the owner reads that nothing differs, while the builder told ae that it left something out."""
    three.takes("B")
    really = three.reports
    three.reports = lambda session, report: really(session, {"differs": ["There's no latch at all."] if three.at_work.stage["name"] == "build" else [], **report})
    presses(three)
    three.goes_on()
    asked = three.question("merge")
    assert asked["about"]["differs"] == [{"stage": "build", "text": "There's no latch at all.", "earlier": True}]
    assert "1 thing did before the last review, which may have been put right since" in asked["question"] and "nothing differs" not in asked["question"]


def test_an_agent_that_claims_to_have_looked_takes_nothing_from_what_the_owner_should_look_at(three):
    three.store.let_rip(three.store.state()["projects"][0]["id"], True)
    three.takes("B")
    really = three.reports
    three.reports = lambda session, report: really(session, {**report, "seen": "I read the HTML and pictured it."})
    presses(three)
    three.goes_on()
    told = news(three)
    assert workflow.merged_by_itself(three.work) and "An agent says that it saw how it looks, and ae can't tell. Look at this first: Press it." in told


def test_while_they_let_her_rip_it_still_takes_the_press_and_then_they_hear_what_to_look_at(three):
    three.store.let_rip(three.store.state()["projects"][0]["id"], True)
    three.takes("B")
    three.goes_on()
    assert not three.beside_them and three.question("work")
    three.answer("work", "yes")
    three.goes_on()
    assert three.work.task["state"] == "done" and workflow.merged_by_itself(three.work) and not three.open_questions()
    told = news(three)
    assert "Tell the owner to look at it now" in told and "Look at this first: Press it." in told
