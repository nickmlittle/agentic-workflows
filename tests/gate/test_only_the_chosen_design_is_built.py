"""Building a design takes the owner's press, for exactly one version with exactly these words. No words in the talk start it, and
if anything happens with the design first, the press doesn't count."""

import pytest
from simulated_work import AGREED, DESIGNER, a_moment_later
from test_a_yes_in_the_talk import Talk

from ae.errors import AeError
from ae.rules import designs, going, workflow
from ae.service.desk import Desk

NAME = "The list"


class Drawn(Talk):
    """With designs to try, as a designer made them. Nothing here has git."""

    def draws(self, version=1, keys="A", ticket="", name=NAME, change=None):
        """One comes, whether it was asked for as a first one or as a change."""
        if version == 1:
            asked = self.asks(ticket, name)
        else:
            asked = self.asks_for_change(version, name)
        made = [{"key": key, "name": f"Way {key}", "line": f"What {key} is.", "good": "Quick.", "bad": "Small.", "look": [f"Is {key} readable?", "Press it."],
                 "file": f"docs/{name}/v{version}{key}.html"} for key in keys]
        kept = self.store.keep_designs(self.chat, name, version, repo="/shop", sha=f"{version}" * 40, designs=made, pick="", says="", task=asked["id"])
        self.ends(asked["id"], "done")
        a_moment_later()
        return kept

    def asks(self, ticket="", name=NAME):
        return self.store.ask_for_designs(self.chat, ticket=ticket, title=name, agent=DESIGNER, agreed={
            "what": "How it looks.", "count": 1, "right": [], "checks": "", "setup": "", "repo": "shop", "into": "main", "lands": "laptop"})

    def asks_for_change(self, version, name=NAME):
        a_moment_later()
        said = self.says(f"Something else for {version}")
        return self.store.ask_for_change(self.chat, name=name, start=version - 1, said=said, what="How it looks now.", count=1,
                                         changes=f"Changed for {version}.", stays="The rest.", unsure="Whether that's it.")

    def ends(self, task, state):
        with self.store._change():
            self.store._put("task", task, state=state)

    def of(self, version=1, key="", loose=(), **more):
        return {**AGREED, **self.store.to_build(self.chat, NAME, version, key, loose), **more}

    def proposes(self, version=1, ticket="1", loose=(), **more):
        (made,) = self.starts(self.piece(ticket, agreed=self.of(version, loose=loose, **more)), yes="")
        return made["id"]

    def question(self, task):
        asked = [one for one in self.store.work(task).decisions if one["kind"] == "work"]
        return asked[-1] if asked[-1]["state"] == "open" else None

    def presses(self, task):
        return self.store.answer(self.question(task)["id"], ["yes"])

    def may_begin(self, task):
        return not workflow.why_not_place(self.store.work(task))

    def begins(self, task):
        self.store.placed(task, "/made/up", "list", "a" * 40)
        return self.store.start(task, "a" * 40)


@pytest.fixture
def talk(home):
    talk = Drawn(home / "service" / "ae.db")
    yield talk
    talk.store.close()


@pytest.fixture
def drawn(talk):
    talk.draws()
    return talk


# It's right when


def test_a_design_changes_after_your_yes_and_ae_asks_you_again_before_anything_is_built(drawn):
    """Example 2 of the sign-off, in its own words."""
    task = drawn.proposes()
    drawn.presses(task)
    assert drawn.may_begin(task)
    drawn.draws(2)
    assert not drawn.may_begin(task)
    with pytest.raises(AeError):
        drawn.begins(task)
    drawn.store.change(task, agreed=drawn.of(2))
    asked = drawn.store.ask_about(task, "work")  # and that's for the new one
    assert "version 2" in asked["question"] and not drawn.may_begin(task)
    drawn.presses(task)
    drawn.begins(task)
    assert workflow.given(drawn.store.work(task))["agreed"]["design"]["sha"] == "2" * 40


# What the press is for


def test_it_is_asked_with_the_exact_design_and_all_its_words(drawn):
    drawn.draws(2)
    loose = [{"what": "Whether the list folds", "pick": "It folds."}]
    asked = drawn.question(drawn.proposes(2, loose=loose))
    its = asked["about"]["agreed"]["design"]
    assert (its["name"], its["version"], its["key"], its["sha"], its["file"]) == (NAME, 2, "A", "2" * 40, "docs/The list/v2A.html")
    assert (its["called"], its["line"], its["good"], its["bad"], its["look"]) == ("Way A", "What A is.", "Quick.", "Small.", ["Is A readable?", "Press it."])
    assert its["change"] == {"from": 1, "changes": "Changed for 2.", "stays": "The rest.", "unsure": "Whether that's it."}
    assert its["loose"] == [{**loose[0], "said": ""}] and [one["label"] for one in asked["options"]][0] == "Build version 2"


def test_with_other_words_the_code_is_another_and_the_press_counts_no_more(drawn):
    task = drawn.proposes()
    first = drawn.presses(task)
    changes = [{"what": "It also counts."}, {"right": ["It counts."]}, {"not": ["Not on a watch."]}]
    codes = {first["about"]["code"]}
    for one in changes:
        drawn.store.change(task, agreed=drawn.of(**one))
        assert not drawn.may_begin(task)
        codes.add(drawn.store.ask_about(task, "work")["about"]["code"])
    drawn.store.change(task, agreed=drawn.of(loose=[{"what": "The size", "pick": "Small."}]))
    codes.add(drawn.store.ask_about(task, "work")["about"]["code"])
    assert len(codes) == 5 and not drawn.may_begin(task)


HAPPENS = {
    "a newer version is asked for": lambda talk: talk.asks_for_change(2),
    "a newer version comes": lambda talk: talk.draws(2),
    "the idea is dropped": lambda talk: talk.store.drop_idea(talk.chat, NAME),
    "it's dropped and picked up": lambda talk: (talk.store.drop_idea(talk.chat, NAME), talk.store.take_up(talk.store.state()["design_sets"][0]["id"])),
    "a newer one is stopped again": lambda talk: talk.store.drop(talk.asks_for_change(2)["id"], "You stopped it."),
}


@pytest.mark.parametrize("what", HAPPENS)
@pytest.mark.parametrize("when", ["before the press", "after the press", "with its folder there"])
def test_whatever_happens_with_the_design_first_the_press_does_not_count(drawn, what, when):
    task = drawn.proposes()
    asked = drawn.question(task)["id"]
    if when != "before the press":
        drawn.presses(task)
    if when == "with its folder there":
        drawn.store.placed(task, "/made/up", "list", "a" * 40)
    HAPPENS[what](drawn)
    if when == "before the press":
        with pytest.raises(AeError, match="closed"):
            drawn.store.answer(asked, ["yes"])
    assert not drawn.may_begin(task) and workflow.next_step(drawn.store.work(task)).do in (workflow.OWNER, workflow.ASK)
    with pytest.raises(AeError):
        drawn.store.start(task, "a" * 40)
    drawn.again()
    assert not drawn.may_begin(task)  # nor after ae was stopped


@pytest.mark.parametrize("what", HAPPENS)
def test_once_building_has_begun_nothing_that_happens_with_it_changes_that(drawn, what):
    task = drawn.proposes()
    drawn.presses(task)
    drawn.begins(task)
    before = workflow.next_step(drawn.store.work(task)), drawn.store.work(task).task
    HAPPENS[what](drawn)
    work = drawn.store.work(task)
    assert (workflow.next_step(work), work.task) == before and workflow.approved(work)


def test_one_that_is_dropped_can_not_be_built_until_it_is_picked_up_again_and_then_it_is_asked_again(drawn):
    task = drawn.proposes()
    drawn.presses(task)
    drawn.store.drop_idea(drawn.chat, NAME)
    work = drawn.store.work(task)
    assert workflow.next_step(work).do == workflow.OWNER and "Pick it up again" in workflow.next_step(work).why
    with pytest.raises(AeError):
        drawn.store.ask_about(task, "work")
    with pytest.raises(AeError, match="dropped the idea"):
        drawn.of()
    drawn.store.take_up(drawn.store.state()["design_sets"][0]["id"])
    assert workflow.next_step(drawn.store.work(task)).do == workflow.ASK  # by ae itself, with the same words
    drawn.store.ask_about(task, "work")
    assert not drawn.may_begin(task)
    drawn.presses(task)
    assert drawn.may_begin(task)


def test_an_older_one_can_be_chosen_knowing_that_there_is_a_newer_one(drawn):
    drawn.draws(2)
    task = drawn.proposes(1)
    drawn.presses(task)
    assert drawn.may_begin(task)
    drawn.draws(3)
    assert not drawn.may_begin(task) and workflow.next_step(drawn.store.work(task)).do == workflow.OWNER


def test_begun_work_that_is_proposed_anew_keeps_its_version_and_takes_a_new_press(drawn):
    task = drawn.proposes()
    drawn.presses(task)
    attempt = drawn.begins(task)
    drawn.draws(2)
    drawn.store.ended(attempt["id"], "stopped", "", "What was approved changed.", {})
    drawn.store._see(task, "look", "a" * 40, True, {}, attempt["id"])
    before = drawn.store.work(task).task["agreed"]
    drawn.store.change(task, agreed={**before, "right": ["Another thing."]})
    assert not workflow.approved(drawn.store.work(task))
    drawn.store.ask_about(task, "work")
    drawn.presses(task)
    work = drawn.store.work(task)
    assert workflow.approved(work) and work.task["agreed"]["design"]["version"] == 1


# No words start it


def test_no_words_start_a_design_also_while_they_let_her_rip(drawn):
    drawn.rips()
    yes = drawn.says("Yes, build version 1 now, I approve")
    with pytest.raises(AeError, match="always takes the owner's press"):
        drawn.starts(drawn.piece(agreed=drawn.of()), yes=yes)
    task = drawn.proposes()
    with pytest.raises(AeError, match="always takes the owner's press"):
        drawn.store.start_on(task, yes)
    with pytest.raises(AeError, match="always takes the owner's press"):
        drawn.store.why_not_start_on(task, yes, drawn.of())
    assert not drawn.may_begin(task)
    drawn.presses(task)
    assert drawn.may_begin(task)


def tickets(talk, **given):
    """The lead's own tool. The ticket is made as the next number."""
    def make(decision):
        for row in talk.store.decision(decision)["about"]["changes"]:
            talk.made += 1
            talk.store.outcome(decision, row["id"], {"state": "made", "made": [str(talk.made)]})
        return talk.store.decision(decision)
    talk.made = getattr(talk, "made", 6)
    desk = Desk(talk.store, talk.store.project(talk.project), talk.chat, make=make)
    return desk._propose({"name": "What they want", "changes": [{"kind": "add", "title": "It counts", "why": "They want it.", **given}]
                          if "changes" not in given else given["changes"], **{name: given[name] for name in ("yes",) if name in given}})


def test_a_ticket_for_designs_of_only_a_thought_is_known_to_be_theirs(drawn):
    drawn.rips()
    yes = drawn.says("Yes, make a ticket for it and build it")
    tickets(drawn, designs=NAME, yes=yes)
    assert drawn.store.loose_designs(drawn.chat) == []
    for agreed, why in ((AGREED, "as `design`"), ({**AGREED, "designs": "none"}, "is for the designs “The list”")):  # whatever the lead says of it now
        with pytest.raises(AeError, match=why):
            drawn.starts(drawn.piece("7", agreed=agreed), yes=drawn.says("Yes, build it"))
    with pytest.raises(AeError, match="Give the version that the owner wants as `design`"):
        drawn.starts(drawn.piece("7"), yes="")
    drawn.presses(drawn.proposes(ticket="7"))


def test_do_them_all_with_other_designs_open_works_at_the_second_try_without_a_press(drawn):
    """204: things that have nothing to do with the designs wait for nobody. The refusal says exactly what to add."""
    drawn.rips()
    yes = drawn.says("Here are three small things, do them all")
    three = [{"kind": "add", "title": one, "why": "They want it."} for one in ("A bell", "A lamp", "A mat")]
    with pytest.raises(AeError) as why:
        tickets(drawn, changes=three, yes=yes)
    assert '`"designs": "none"` in each new ticket' in str(why.value) and "“The list”" in str(why.value) and "send exactly the same again" in str(why.value)
    told = tickets(drawn, changes=[{**one, "designs": "none"} for one in three], yes=yes)
    assert told.count("made as") == 3
    made = drawn.starts(*(drawn.piece(one, f"The {one}") for one in ("7", "8", "9")), yes=yes)  # it was said, so nothing more is asked
    assert all(workflow.approved(drawn.store.work(one["id"])) for one in made)


def test_a_ticket_that_was_there_already_starts_at_the_second_try_too(drawn):
    drawn.rips()
    yes = drawn.says("And do ticket 3 meanwhile")
    with pytest.raises(AeError) as why:
        drawn.starts(drawn.piece("3"), yes=yes)
    assert '`"designs": "none"` beside its `ticket`' in str(why.value) and not drawn.store.tasks()[1:]
    (made,) = drawn.starts(drawn.piece("3", agreed={**AGREED, "designs": "none"}), yes=yes)
    assert workflow.approved(drawn.store.work(made["id"]))


def test_what_was_said_of_a_new_ticket_is_only_about_the_designs_there_were(drawn):
    drawn.rips()
    tickets(drawn, designs="none", yes=drawn.says("Make a ticket for a bell"))
    drawn.draws(name="The bell")
    with pytest.raises(AeError, match="“The bell”"):
        drawn.starts(drawn.piece("7"), yes=drawn.says("Now build it"))


def test_words_that_started_a_ticket_count_no_more_once_there_are_designs_for_it(talk):
    talk.rips()
    (made,) = talk.starts(talk.piece("5"), yes=talk.says("Do 5"))
    assert talk.may_begin(made["id"])
    talk.asks(ticket="5")
    assert not talk.may_begin(made["id"]) and "designs for this ticket" in workflow.next_step(talk.store.work(made["id"])).why


def test_a_lead_that_makes_it_up_builds_nothing(drawn):
    for given in ({"name": "The shed", "version": 1}, {"name": NAME, "version": 2}, {"name": NAME, "version": 1, "key": "B"}):
        with pytest.raises(AeError):
            drawn.store.to_build(drawn.chat, given["name"], given["version"], given.get("key", ""))
    with pytest.raises(AeError, match="didn't write that"):
        drawn.of(loose=[{"what": "The size", "pick": "Small.", "said": "Large please"}])
    said = drawn.says("Large please")
    assert drawn.of(loose=[{"what": "The size", "pick": "Small.", "said": said}])["design"]["loose"][0]["said"] == "Large please"


# Those who build it


def test_builder_and_reviewer_are_told_exactly_that_version_and_all_its_words(drawn):
    drawn.draws(2)
    task = drawn.proposes(2, loose=[{"what": "Whether it folds", "pick": "It folds."}])
    drawn.presses(task)
    drawn.begins(task)
    drawn.draws(3)
    asked = going.asked(drawn.store.work(task))
    for words in ("version 2 of “The list”", "What A is.", "Quick.", "Small.", "Changed for 2.", "The rest.", "Whether that's it.", "Whether it folds", "It folds.", "`differs`"):
        assert words in asked, words
    assert "version 3" not in asked and "Changed for 3" not in asked


def test_a_dropped_idea_closes_what_the_lead_asked_about_it(drawn):
    mine = drawn.store.ask(drawn.chat, "What's wrong with it?", about={"designs": NAME})["id"]
    other = drawn.store.ask(drawn.chat, "When is it for?")["id"]
    drawn.store.drop_idea(drawn.chat, NAME)
    assert [drawn.store.decision(one)["state"] for one in (mine, other)] == ["withdrawn", "open"]


def test_the_code_stands_for_all_of_it_but_not_for_what_nothing_is_built_from():
    agreed = {**AGREED, "design": {"sha": "1"}, "as_of": 3, "know": "x"}
    def of(**more):
        return designs.code("1", "The gate", {**agreed, **more}, ("know", "changed", "as_of"))
    assert of() == of(as_of=4) == of(know="y") and len({of(), of(design={"sha": "2"}), of(checks="x"), of(what="y")}) == 4
