"""Designs that the owner has changed by talking: each change is a version of its own, and none before it is lost."""

import pytest
from engine_tools import bench  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401
from simulated_work import a_moment_later
from test_service_designer import entries, git, news

from ae.errors import AeError
from ae.rules import going, rip, workflow
from ae.service import designs, prototypes

pytestmark = pytest.mark.git
MIX = "B, but with A's list"


@pytest.fixture
def three(bench):  # noqa: F811
    """There are A, B and C to try, and the owner said what they want."""
    bench.wants_designs(3, title="The gate", ticket="")
    bench.goes_on()
    for one in bench.store.news(bench.chat):
        bench.store.heard_news(one["id"])
    a_moment_later()
    return bench


def pages(bench, made):
    return [designs.read(bench.store, made["id"], one["key"]) for one in made["designs"]]


def notes(bench):
    return [one["data"] for one in entries(bench) if one["kind"] == "note" and one["data"]]


# It's right when


def test_b_but_with_as_list_gives_a_version_2_while_a_b_and_c_are_still_there(three):
    """Example 1 of the sign-off: you type "B, but with A's list" and get a version 2 with exactly that mix, while A, B
    and C are still there. That it's that mix is up to the designer, who isn't a real one here: what's tested is that they're
    asked for exactly it, and that nothing before it changes."""
    (first,), before = three.sets, pages(three, three.sets[0])
    three.wants_changed(three.owner_says(MIX), changes="The list is A's: by aisle.", stays="B's way to choose the meals.", unsure="Onions are in three meals.")
    three.goes_on()
    was, now = three.sets
    assert was == first and pages(three, was) == before and [one["key"] for one in was["designs"]] == ["A", "B", "C"]
    assert (now["name"], now["version"], [one["key"] for one in now["designs"]]) == ("The gate", 2, ["A"])
    folder = first["designs"][0]["file"].rpartition("/")[0]
    assert now["designs"][0]["file"] == f"{folder}/v2.html" and b"v2.html" in pages(three, now)[0]
    asked = three.asked[-1][1]  # and what the designer is told is exactly that mix, with where to find both parts of it
    for words in (f"“{MIX}”", "The list is A's: by aisle.", "B's way to choose the meals.", "Onions are in three meals.",
                  f"A, Way A: `{folder}/v1a.html`", f"B, Way B: `{folder}/v1b.html`", f"`{folder}/v2.html`"):
        assert words in asked, words
    kept = three.work.task["agreed"]["change"]
    assert (kept["words"], kept["changes"], kept["stays"], kept["unsure"]) == (
        MIX, "The list is A's: by aisle.", "B's way to choose the meals.", "Onions are in three meals.")
    assert not three.store.state()["decisions"]  # nobody was asked, and nothing is built


def test_all_versions_are_in_the_commit_of_the_newest_and_nothing_else_changed(three, repo):
    first = three.sets[0]
    three.wants_changed(three.owner_says(MIX))
    three.goes_on()
    second, task = three.sets[1], three.work.task
    assert git(repo, "diff", "--name-status", first["sha"], second["sha"]) == f"A\t{second['designs'][0]['file']}"
    assert task["base"] == first["sha"] and git(repo, "rev-parse", task["branch"]) == second["sha"] and task["branch"].endswith("-v2")
    assert task["tidied"] == "yes" and git(repo, "rev-parse", f"{first['sha']}^{{commit}}") == first["sha"]


# Only on the owner's words


@pytest.mark.parametrize("said", ["yes", "", "Make it blue please", "0" * 32])
def test_a_lead_can_not_change_one_on_words_that_the_owner_never_wrote(three, said):
    three.owner_says(MIX)
    with pytest.raises(AeError, match="didn't write that"):
        three.wants_changed(said)
    assert len(three.store.tasks()) == 1


def test_their_words_count_once_and_only_from_after_the_last_version_began(three):
    said = three.owner_says(MIX)
    task = three.wants_changed(said)
    assert three.wants_changed(said) == task  # asked again after a call that seemed to fail
    three.goes_on()
    assert three.wants_changed(said) == task and len(three.sets) == 2
    with pytest.raises(AeError, match="before version 2 was begun"):
        three.wants_changed(said, start=2, changes="And something more.")
    three.owner_says("The latch a bit bigger")
    assert three.wants_changed("the latch a bit BIGGER", start=2)  # word for word, where a message has no name


def test_what_they_wrote_before_there_were_any_designs_changes_none(bench):  # noqa: F811
    said = bench.owner_says("Show me three gates")
    bench.wants_designs(3)
    bench.goes_on()
    with pytest.raises(AeError, match="before version 1 was begun"):
        bench.wants_changed(said)


def test_one_they_wrote_while_it_was_being_made_counts_for_the_next(three):
    three.wants_changed(three.owner_says(MIX))
    more = three.owner_says("And make the words bigger")
    with pytest.raises(AeError, match="Version 2 is being made"):
        three.wants_changed(more, changes="Bigger words.")
    three.goes_on()
    three.wants_changed(more, start=2, changes="Bigger words.")
    three.goes_on()
    assert [one["version"] for one in three.sets] == [1, 2, 3]


def test_an_answer_to_a_question_counts_as_what_they_said(three):
    """None of the three: the lead asks what's wrong, and three others are made that go by it."""
    three.owner_says("None of these")
    asked = three.store.ask(three.chat, "What's wrong in all three?", options=[{"id": "much", "label": "Too much on the screen", "detail": ""}])
    three.store.answer(asked["id"], ["much"], "")
    a_moment_later()
    with pytest.raises(AeError, match="didn't write that"):  # the lead hasn't got it yet
        three.wants_changed(asked["id"], count=3)
    three.store.told(asked["id"])
    with pytest.raises(AeError, match="didn't write that"):  # those are the lead's own words
        three.wants_changed("Too much on the screen", count=3)
    three.wants_changed(asked["id"], count=3)
    three.goes_on()
    assert [len(one["designs"]) for one in three.sets] == [3, 3]
    assert three.work.task["agreed"]["change"]["words"] == "Too much on the screen"
    assert [one["file"].rpartition("/")[2] for one in three.sets[1]["designs"]] == ["v2a.html", "v2b.html", "v2c.html"]


def test_the_limit_of_three_designers_holds_for_changes_too(three):
    three.store.let_rip(three.store.state()["projects"][0]["id"], True)
    said = three.owner_says(MIX)
    for title in "abc":
        three.wants_designs(title=title)
    with pytest.raises(AeError, match="three designers"):
        three.wants_changed(said)


@pytest.mark.parametrize("wrong", [{"start": 2}, {"start": 0}, {"name": "The shed"}, {"count": 2}, {"changes": " "}, {"stays": ""}, {"what": ""}, {"changes": "x" * 301}])
def test_what_can_not_be_asked_for(three, wrong):
    said = three.owner_says(MIX)
    with pytest.raises(AeError):
        three.wants_changed(said, **wrong)
    assert len(three.store.tasks()) == 1


def test_a_change_starts_no_building_for_a_ticket_of_designs(three):
    """What 200 has stays: “B, but with A's list” is no yes to building anything."""
    three.wants_changed(three.owner_says(MIX))
    task = three.work.task
    assert workflow.is_design(task) and [one["role"] for one in task["workflow"]] == ["designer"]
    assert "starts no building" in three.store._why_no_words(task["project"], "7", {"designs": "none"}, {"said": task["made"]})
    assert not workflow.may_use_network(three.work)


# Going back


def test_going_back_shows_the_older_one_and_the_later_ones_stay(three):
    three.wants_changed(three.owner_says(MIX))
    three.goes_on()
    before = three.sets
    shown = three.store.show_designs(three.chat, "The gate", 1, "A")
    assert shown["id"] == before[0]["id"] and three.sets == before
    last = entries(three)[-1]
    assert (last["design_set"], last["data"]) == (before[0]["id"], {"how": "shown", "key": "A"})
    for version, key in ((3, ""), (1, "D")):
        with pytest.raises(AeError):
            three.store.show_designs(three.chat, "The gate", version, key)


def test_a_change_can_begin_from_an_older_one_and_comes_after_the_newest(three, repo):
    three.wants_changed(three.owner_says(MIX))
    three.goes_on()
    three.wants_changed(three.owner_says("Take C after all, but smaller"), start=1)
    three.goes_on()
    assert [one["version"] for one in three.sets] == [1, 2, 3]
    assert three.work.task["base"] == three.sets[1]["sha"]  # so that version 2 is in there too
    asked = three.asked[-1][1]
    assert "v1c.html" in asked and "v2.html" not in asked and "v3.html" in asked


# When something goes wrong


@pytest.mark.parametrize("does", ["changed", "deleted"])
def test_a_designer_that_touches_an_earlier_version_is_refused_and_the_next_try_begins_clean(three, does):
    tries = []

    def draws(session, text):
        tries.append(text)
        if len(tries) == 1:
            file = session.start.folder / three.sets[0]["designs"][1]["file"]
            file.write_text("<p>Mine") if does == "changed" else file.unlink()
        three.draws(session)

    before = pages(three, three.sets[0])
    three.tools.does = draws
    three.wants_changed(three.owner_says(MIX))
    three.goes_on()
    if len(three.sets) == 1:  # one that's still the same agent has to put it right itself
        three.answer("held", "again")
        three.goes_on()
    assert len(tries) == 2 and "v1b.html" in tries[1]
    assert len(three.sets) == 2 and pages(three, three.sets[0]) == before


@pytest.mark.parametrize("how", ["again", "killed"])
def test_ae_closed_while_a_change_is_made_goes_on_and_makes_it_once(three, how):
    three.tools.does = lambda session, text: three.asked.append(text)
    three.wants_changed(three.owner_says(MIX))
    three.begins()
    getattr(three, how)()
    three.tools.does = three.does
    three.goes_on()
    if three.open_questions():
        three.answer("held", "again")
        three.goes_on()
    assert [one["version"] for one in three.sets] == [1, 2]


def test_if_the_commit_of_the_designs_is_gone_it_says_so_and_waits(three, repo, monkeypatch):
    three.wants_changed(three.owner_says(MIX))
    git(repo, "branch", "-D", three.store.tasks()[0]["branch"])
    git(repo, "reflog", "expire", "--expire=now", "--all")
    git(repo, "gc", "-q", "--prune=now")
    three.goes_on()
    assert "isn't there any more" in str(three.question("held")["about"])


def test_one_that_does_not_open_is_told_and_can_be_made_again_as_the_next_version(three):
    three.store.design_opened(three.sets[0]["id"], "B", False, "x is not defined")
    told = news(three)
    assert "Ask the owner whether they want it made anew" in told and "change_designs" in told and "another name" not in told


def test_what_no_lead_had_yet_as_it_was_begun_counts_for_the_next(three):
    """They send two messages, and the lead begins on the first before it has the second."""
    first = three.owner_says(MIX)
    second = three.store.say(three.chat, "And make the words bigger", "")["id"]
    a_moment_later()
    three.wants_changed(first)
    three.goes_on()
    three.store.given(second, three._session())
    three.wants_changed(second, start=2)
    three.goes_on()
    assert [one["version"] for one in three.sets] == [1, 2, 3]
    for said in (first, second):  # and each of them once
        with pytest.raises(AeError, match="before version 3 was begun"):
            three.wants_changed(said, start=3, changes="Something else.")


def test_a_change_before_there_is_anything_says_that_it_is_still_being_made(bench):  # noqa: F811
    bench.wants_designs()
    with pytest.raises(AeError, match="Version 1 is being made"):
        bench.wants_changed(bench.owner_says(MIX))


# About these, and all of what they said


@pytest.fixture
def two(three):
    """And others to try, called The shed."""
    three.wants_designs(1, title="The shed")
    three.goes_on()
    a_moment_later()
    return three


def said_beside(bench, words, name):
    made = next(one for one in bench.sets if one["name"] == name)
    a_moment_later()
    id = bench.store.say(bench.chat, words, "", {"set": made["id"], "key": "A"})["id"]
    bench.store.given(id, bench._session())
    return id


def test_what_they_said_beside_other_designs_changes_and_drops_nothing_here(two):
    said = said_beside(two, "Forget it, I don't want this", "The shed")
    for does in (lambda: two.wants_changed(said), lambda: two.works.drop_named(two.chat, "The gate", said)):
        with pytest.raises(AeError, match="about “The shed”, and not about “The gate”"):
            does()
    two.works.drop_named(two.chat, "The shed", said)
    assert [(one["name"], bool(one["dropped"])) for one in two.sets] == [("The gate", False), ("The shed", True)]


def test_nor_does_an_answer_about_other_designs(two):
    asked = two.store.ask(two.chat, "What's wrong?", about={"designs": "The shed"}, options=[{"id": "much", "label": "Too much", "detail": ""}])
    two.store.answer(asked["id"], ["much"], "")
    two.store.told(asked["id"])
    with pytest.raises(AeError, match="not about “The gate”"):
        two.wants_changed(asked["id"])


def test_a_part_of_what_they_wrote_is_not_enough(three):
    """“Forget the whole gate” is in it, and they said the opposite."""
    three.owner_says("Don't forget the whole gate needs a latch")
    with pytest.raises(AeError, match="only a part"):
        three.works.drop_named(three.chat, "The gate", "forget the whole gate")
    assert not three.sets[0]["dropped"]


def test_a_yes_beside_a_design_starts_no_other_work(three):
    """Also while the owner lets her rip, when a yes in the talk itself does."""
    three.store.let_rip(three.store.state()["projects"][0]["id"], True)
    a_moment_later()
    beside, plain = said_beside(three, "yes", "The gate"), three.owner_says("yes")
    with pytest.raises(AeError, match="beside a design"):
        three.store._yes(three.chat, beside)
    assert three.store._yes(three.chat, plain)["entry"] == plain


# Dropping the idea


def test_the_idea_is_dropped_and_picked_up_again_just_as_it_was(three):
    three.wants_changed(three.owner_says(MIX))
    three.goes_on()
    before = [pages(three, one) for one in three.sets]
    three.works.drop_designs(three.sets[0]["id"])
    first, second = three.sets
    assert second["dropped"] and not first["dropped"] and [pages(three, one) for one in three.sets] == before
    note = entries(three)[-1]
    assert (note["design_set"], note["data"]) == (second["id"], {"how": "dropped", "on": ""})
    three.works.pick_up(note["id"])
    assert not three.sets[1]["dropped"] and [pages(three, one) for one in three.sets] == before
    assert entries(three)[-1]["data"] == {"how": "picked up"}
    three.works.pick_up(note["id"])  # pressed twice
    assert [one["how"] for one in notes(three)] == ["dropped", "picked up"]


def test_dropping_it_stops_the_designer_that_is_at_it(three):
    three.tools.does = lambda session, text: three.asked.append(text)
    three.wants_changed(three.owner_says(MIX))
    three.begins()
    three.works.drop_designs(three.sets[0]["id"])
    three.goes_on()
    assert three.work.task["state"] == "dropped" and not three.agent and three.sets[0]["dropped"]
    assert [one["how"] for one in notes(three)] == ["dropped"]  # it's told once


@pytest.mark.parametrize("by", ["the note in the talk", "beside the design", "the archive"])
def test_the_version_that_was_being_made_is_begun_again_with_the_idea(three, by):
    """The lead misread them, and dropped it while version 2 was being made. Having it back loses nothing."""
    three.tools.does = lambda session, text: three.asked.append(text)
    three.wants_changed(three.owner_says(MIX))
    three.begins()
    three.owner_says("Forget the bread, I never buy that")
    three.works.drop_named(three.chat, "The gate", "forget the bread, I never buy that")
    three.goes_on()
    note, was = entries(three)[-1], three.work.task
    assert (note["data"]["task"], note["data"]["version"], was["state"]) == (three.task, 2, "dropped")
    three.tools.does = three.does
    project = three.store.state()["projects"][0]["id"]
    for _ in range(2):  # pressed twice
        if by == "the note in the talk":
            three.works.pick_up(note["id"])
        elif by == "beside the design":
            three.works.take_up(three.sets[0]["id"])
        else:
            known = prototypes.Prototypes(three.store)
            known.move(project, known.of(project)["prototypes"][0]["id"], False, three.works.take_up)
    assert entries(three)[-1]["data"] == {"how": "picked up", "version": 2}
    assert "is begun again by itself" in news(three)
    three.goes_on()
    assert [(one["version"], one["dropped"]) for one in three.sets] == [(1, None), (2, None)] and len(three.store.tasks()) == 3
    made = three.store.tasks()[-1]
    assert made["agreed"]["change"] == was["agreed"]["change"] and made["state"] == "done"


def test_if_ae_ends_before_it_is_dropped_the_designer_goes_on(three, monkeypatch):
    """Nothing stays behind that's stopped and that nobody is asked about."""
    three.tools.does = lambda session, text: three.asked.append(text)
    three.wants_changed(three.owner_says(MIX))
    three.begins()
    monkeypatch.setattr(three.store, "drop_idea", lambda *its: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        three.works.drop_designs(three.sets[0]["id"])
    assert not three.agent and not three.work.task["held"]
    three.tools.does = three.does
    three.goes_on()
    assert [(one["version"], one["dropped"]) for one in three.sets] == [(1, None), (2, None)]


def test_a_version_that_is_in_the_talk_already_is_not_made_once_more(three, monkeypatch):
    """The idea is dropped between the moment that version 2 is in the talk and the one that its work is done."""
    really = three.store.took_designs
    monkeypatch.setattr(three.store, "took_designs", lambda *its: three.store.drop_idea(three.chat, "The gate") or really(*its))
    three.wants_changed(three.owner_says(MIX))
    three.goes_on()
    assert three.sets[1]["dropped"] and three.work.task["state"] == "done" and "task" not in notes(three)[-1]
    three.works.take_up(three.sets[1]["id"])
    three.goes_on()
    assert [one["version"] for one in three.sets] == [1, 2] and len(three.store.tasks()) == 2


def test_what_they_told_the_designer_is_told_to_the_one_that_begins_again(three):
    three.tools.does = lambda session, text: three.asked.append(text)
    three.wants_changed(three.owner_says(MIX))
    agent = three.begins()
    talk = three.store.talk_of(three.work.last["id"])["id"]
    three.store.say(talk, "Keep the keyboard shortcuts", "1")
    for _ in range(2):  # and also the second time
        three.works.drop_designs(three.sets[0]["id"])
        three.works.take_up(three.sets[0]["id"])
        three.task = three.store.tasks()[-1]["id"]
        again = three.begins()
        assert again is not agent and str(again.got).count("Keep the keyboard shortcuts") == 1


def test_dropped_again_just_as_it_is_put_back_in_play_it_stays_in_the_archive(three):
    known, project = prototypes.Prototypes(three.store), three.store.state()["projects"][0]["id"]
    three.works.drop_designs(three.sets[0]["id"])
    id = known.of(project)["prototypes"][0]["id"]

    def and_dropped_again(set):
        three.works.take_up(set)
        three.works.drop_designs(set)

    known.move(project, id, False, and_dropped_again)
    assert known.of(project)["prototypes"][0]["archived"]


def test_the_idea_can_be_dropped_just_as_the_designer_is_done(three, monkeypatch):
    """It's over in the moment between looking who's at it and stopping them."""
    three.tools.does = lambda session, text: three.asked.append(text)
    three.wants_changed(three.owner_says(MIX))
    three.begins()
    three.works.drop(three.task)
    really = three.store.designer_at
    monkeypatch.setattr(three.store, "designer_at", lambda *its: monkeypatch.setattr(three.store, "designer_at", really) or three.task)
    three.works.drop_designs(three.sets[0]["id"])
    assert three.sets[0]["dropped"]


def test_whoever_looks_at_the_work_later_sees_that_the_idea_was_dropped(three):
    line = lambda: going.in_a_line(three.work)  # noqa: E731
    assert "dropped" not in line()
    three.works.drop_designs(three.sets[0]["id"])
    assert "The idea was dropped since" in line()
    three.works.take_up(three.sets[0]["id"])
    assert "dropped" not in line()


def test_the_lead_drops_it_only_on_the_owners_words_and_the_talk_says_on_which(three):
    with pytest.raises(AeError, match="didn't write that"):
        three.works.drop_named(three.chat, "The gate", "drop it all")
    three.owner_says("Forget it, too much")
    three.works.drop_named(three.chat, "The gate", "forget it, too much")
    note = entries(three)[-1]
    assert note["data"] == {"how": "dropped", "on": "Forget it, too much"}
    three.works.pick_up(note["id"])
    a_moment_later()
    with pytest.raises(AeError, match="picked it up"):  # those words were for before
        three.works.drop_named(three.chat, "The gate", "forget it, too much")


def test_one_that_was_dropped_before_there_was_anything_can_be_picked_up_too(bench):  # noqa: F811
    bench.tools.does = lambda session, text: bench.asked.append(text)
    bench.owner_says("Show me a gate")
    task = bench.wants_designs()
    bench.begins()
    bench.owner_says("Stop that, forget it")
    bench.works.drop_named(bench.chat, "The gate", "stop that, forget it")
    bench.goes_on()
    assert bench.store.work(task).task["state"] == "dropped" and not bench.sets
    note = entries(bench)[-1]
    assert (note["data"]["how"], note["data"]["task"], note["data"]["on"]) == ("dropped", task, "Stop that, forget it")
    bench.tools.does = bench.does
    bench.works.pick_up(note["id"])
    bench.works.pick_up(note["id"])
    bench.goes_on()
    assert len(bench.sets) == 1 and len(bench.store.tasks()) == 2


def test_only_the_change_is_stopped_at_that_work_and_the_designs_stay_in_play(three):
    three.tools.does = lambda session, text: three.asked.append(text)
    three.wants_changed(three.owner_says(MIX))
    three.begins()
    three.works.drop(three.task)
    three.goes_on()
    assert not three.sets[0]["dropped"]
    assert notes(three)[-1]["version"] == 2
    three.tools.does = three.does
    three.works.pick_up(entries(three)[-1]["id"])
    three.goes_on()
    assert [one["version"] for one in three.sets] == [1, 2]


def test_a_change_brings_a_dropped_idea_back(three):
    three.works.drop_designs(three.sets[0]["id"])
    a_moment_later()
    three.wants_changed(three.owner_says("The gate after all, but smaller"))
    three.goes_on()
    assert not any(one["dropped"] for one in three.sets) or not three.sets[-1]["dropped"]
    three.works.drop_designs(three.sets[0]["id"])
    assert three.sets[-1]["dropped"]  # it's the idea, whichever version was on the screen


def test_a_dropped_idea_is_in_the_archive_and_back_in_play_it_is_picked_up(three):
    known, project = prototypes.Prototypes(three.store), three.store.state()["projects"][0]["id"]
    three.works.drop_designs(three.sets[0]["id"])
    (one,) = known.of(project)["prototypes"]
    assert one["archived"] and one["why"] == "This idea was dropped"
    known.move(project, one["id"], False)
    (one,) = known.of(project)["prototypes"]
    assert not one["archived"] and not three.sets[0]["dropped"]


def test_the_lead_hears_of_the_owners_own_press(three):
    three.works.drop_designs(three.sets[0]["id"])
    assert "dropped this idea themselves" in news(three)
    three.works.pick_up(entries(three)[-1]["id"])
    assert "picked it up again" in news(three)


def test_a_dropped_note_hides_no_trouble(bench):  # noqa: F811
    """What's in the way of the lead is the last note about that, whatever was dropped since."""
    bench.wants_designs()
    bench.store.trouble(bench.chat, "limit", "It's over at 6.", until=5.0, cut=True)
    bench.works.drop(bench.task)
    assert bench.store.cut_off_until(bench.chat) == 5.0


# What the owner had before them


def test_the_message_says_which_design_was_on_the_screen(three):
    made = three.sets[0]
    said = three.store.say(three.chat, "Bigger, please", "1", {"set": made["id"], "key": "B"})
    assert said["data"] == {"looking": {"set": made["id"], "key": "B"}} and said["text"] == "Bigger, please"
    assert three.store.say(three.chat, "Bigger, please", "1", {"set": made["id"], "key": "B"})["id"] == said["id"]
    for wrong in ({"set": made["id"], "key": "D"}, {"set": "none", "key": "A"}):
        with pytest.raises(AeError):
            three.store.say(three.chat, "Hm", "2", wrong)
