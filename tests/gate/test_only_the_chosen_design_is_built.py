"""Building a design takes the owner's press, for exactly one version with exactly these words. No words in the talk start it, and
if anything happens with the design first, the press doesn't count."""

import pytest
from simulated_work import AGREED, DESIGNER, a_moment_later
from test_a_yes_in_the_talk import Talk

from ae.errors import AeError, MadeInPart
from ae.rules import designs, going, workflow
from ae.service import making
from ae.service.desk import Desk
from ae.tickets import Ticket

NAME = "The list"


class Drawn(Talk):
    """With designs to try, as a designer made them. Nothing here has git."""

    def draws(self, version=1, keys="A", ticket="", name=NAME, asked=None):
        """One comes, whether it was asked for as a first one or as a change."""
        if asked:
            pass
        elif version == 1:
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


# The link between a ticket and its designs stays, whatever comes of either


NOT_FOR_THEM = {**AGREED, "designs": "none"}


def no_words_start(drawn, *given, match="is for the designs “The list”"):
    with pytest.raises(AeError, match=match):
        drawn.starts(drawn.piece(*given[:1], agreed=NOT_FOR_THEM), yes=drawn.says("Yes, build it"))


def test_saying_first_that_it_is_for_none_and_then_yes_starts_nothing(drawn):
    drawn.rips()
    task = drawn.proposes(ticket="3")
    drawn.store.change(task, agreed=NOT_FOR_THEM)
    with pytest.raises(AeError, match="is for the designs “The list”"):
        drawn.store.start_on(task, drawn.says("Yes, build it"))
    drawn.store.change(task, title="Another name")  # and that isn't lost at the next change either
    with pytest.raises(AeError, match="is for the designs “The list”"):
        drawn.store.start_on(task, drawn.says("Yes, build it"))
    drawn.store.answer(drawn.store.ask_about(task, "work")["id"], ["yes"])  # it's the owner's to have it built without them
    assert drawn.may_begin(task)


def test_nor_once_it_has_begun_from_a_design(drawn):
    drawn.rips()
    task = drawn.proposes(ticket="3")
    drawn.presses(task)
    tried = drawn.begins(task)["id"]
    drawn.store.ended(tried, "stopped", "", "It stopped.", {})
    drawn.store.saw(task, "look", "a" * 40, True, {}, tried)
    drawn.store.change(task, agreed=NOT_FOR_THEM)
    with pytest.raises(AeError, match="is for the designs “The list”"):
        drawn.store.start_on(task, drawn.says("Yes, go on without it"))


def changed_tickets(drawn, row, made=(), how=None, yes=True):
    """As the lead's own tool keeps it: `test_lead_designs.py` has that with real tickets."""
    one = drawn.store.ask(drawn.chat, "Changes", kind="tickets", many=True, pick=[], about={"name": "Changes", "changes": [{"id": "0", **row}]}, options=[{"id": "0", "label": "This"}])
    drawn.store.answer(one["id"], ["0"] if yes else [], "" if yes else "No")
    if yes:
        drawn.store.outcome(one["id"], "0", how or {"state": "made", "made": list(made)})


def test_a_part_that_is_split_off_and_what_it_is_joined_into_are_for_them_too(drawn):
    drawn.rips()
    tickets(drawn, designs=NAME, yes=drawn.says("Make a ticket for it"))
    changed_tickets(drawn, {"kind": "split", "of": "7", "steps": []}, made=["20"])
    changed_tickets(drawn, {"kind": "join", "of": "20", "into": "3", "steps": []})
    for ticket in ("7", "20", "3"):
        no_words_start(drawn, ticket)
    drawn.starts(drawn.piece("4", agreed=NOT_FOR_THEM), yes=drawn.says("And do 4"))  # and nothing else is


def test_a_second_ticket_can_be_for_the_same_designs_and_has_to_say_so(drawn):
    drawn.rips()
    tickets(drawn, designs=NAME, yes=drawn.says("Make a ticket for it"))
    with pytest.raises(AeError, match="in each new ticket"):
        tickets(drawn, title="The list, for real", yes=drawn.says("And one more"))
    tickets(drawn, title="The list, for real", designs=NAME, yes=drawn.says("And one more"))
    no_words_start(drawn, "8")


def test_so_does_a_new_one_when_the_designs_had_a_ticket_from_the_beginning(talk):
    talk.draws(ticket="5")
    talk.rips()
    with pytest.raises(AeError, match="“The list”"):
        tickets(talk, title="Build it", yes=talk.says("Yes, build it"))
    with pytest.raises(AeError, match="“The list”"):
        talk.starts(talk.piece("6"), yes=talk.says("Yes, build it"))


def test_the_owner_is_never_asked_a_plain_question_where_they_may_think_of_a_design(drawn):
    """They'd say yes to a design, and get something that nobody drew."""
    with pytest.raises(AeError) as why:
        drawn.starts(drawn.piece("3"), yes="")
    assert '`"designs": "none"` beside its `ticket`' in str(why.value) and "as `design`" in str(why.value) and "“The list”" in str(why.value)
    assert drawn.starts(drawn.piece("3", agreed=NOT_FOR_THEM), yes="")


def test_once_it_is_built_nobody_is_asked_about_it_any_more_until_something_happens_with_it(drawn):
    task = drawn.proposes(ticket="3")
    assert drawn.store.unbuilt_designs(drawn.chat) == [NAME]
    drawn.presses(task)
    drawn.begins(task)
    assert drawn.store.unbuilt_designs(drawn.chat) == []
    assert drawn.starts(drawn.piece("4"), yes="")
    drawn.ends(task, "done")
    assert drawn.starts(drawn.piece("3"), yes="")  # something else for the same ticket
    drawn.draws(2)
    assert drawn.store.unbuilt_designs(drawn.chat) == [NAME]


def test_nor_once_its_ticket_was_built_without_it(talk):
    talk.draws(ticket="5")
    (made,) = talk.starts(talk.piece("5", agreed=NOT_FOR_THEM), yes="")
    talk.presses(made["id"])
    talk.begins(made["id"])
    assert talk.store.unbuilt_designs(talk.chat) == [NAME]
    talk.ends(made["id"], "done")
    with talk.store._change():
        talk.store._put("task", made["id"], ended="2999-01-01T00:00:00Z")
    assert talk.store.unbuilt_designs(talk.chat) == []



# Every way in which a ticket gets a link with designs, against all that can come of it later, with the owner's words before and after


JOIN = {"kind": "join", "steps": []}
# Each: what there was before the words, if anything, and what makes the link. The ticket is 3, or the one named.
LINKS = {
    "designs are asked for it": (None, lambda talk: talk.asks("3")),
    "a designer made some for it": (None, lambda talk: talk.draws(ticket="3")),
    "one that has them is joined into it": (lambda talk: talk.asks("5"), lambda talk: changed_tickets(talk, {**JOIN, "of": "5", "into": "3"})),
    "it is joined into one that has them": (lambda talk: talk.asks("5"), lambda talk: changed_tickets(talk, {**JOIN, "of": "3", "into": "5"})),
    "what was joined into it gets them later": (lambda talk: changed_tickets(talk, {**JOIN, "of": "5", "into": "3"}), lambda talk: talk.asks("5")),
    "through two joins": (lambda talk: (talk.asks("5"), changed_tickets(talk, {**JOIN, "of": "4", "into": "3"})),
                          lambda talk: changed_tickets(talk, {**JOIN, "of": "5", "into": "4"})),
    "a join that stopped halfway": (lambda talk: talk.asks("5"), lambda talk: changed_tickets(
        talk, {**JOIN, "of": "5", "into": "3"}, how={"state": "failed", "step": 1, "made": [], "why": "It stopped."})),
    "what it was split from gets them later": (lambda talk: changed_tickets(talk, {"kind": "split", "of": "5", "steps": []}, made=["3"]), lambda talk: talk.asks("5")),
    "it was to be built from one": (lambda talk: talk.draws(), lambda talk: was_to_be_built(talk)),
}
# These make the ticket itself, so there are no words from before it.
NEW = {
    "it was made for them": lambda talk: (talk.draws(), tickets(talk, designs=NAME, yes=talk.says("Make a ticket")), "7")[-1],
    "it was split from one that has them": lambda talk: (talk.asks("5"), changed_tickets(talk, {"kind": "split", "of": "5", "steps": []}, made=["7"]), "7")[-1],
}


def was_to_be_built(talk):
    there = [one["id"] for one in talk.store.tasks() if one["ticket"] == "3"]
    task = there[0] if there else talk.proposes(ticket="3")
    talk.store.change(task, agreed=talk.of())
    talk.store.change(task, agreed=NOT_FOR_THEM)


def has_versions(talk, count=1):
    asked = next((one for one in talk.store.tasks() if workflow.is_design(one) and one["state"] not in ("done", "dropped")), None)
    if asked:
        talk.draws(asked=asked)
    if count == 2:
        talk.draws(2)


def is_built_elsewhere(talk, version):
    has_versions(talk, 2)
    task = talk.proposes(version, ticket="90")
    talk.presses(task)
    talk.begins(task)
    talk.ends(task, "done")


def designer_is_stopped(talk):
    for one in talk.store.tasks():
        if workflow.is_design(one) and one["state"] not in ("done", "dropped"):
            talk.store.drop(one["id"], "Not needed.")


LATER = {
    "nothing": lambda talk: None,
    "the designer is stopped for good": designer_is_stopped,
    "the idea is dropped": lambda talk: talk.store.drop_idea(talk.chat, NAME),
    "an older version is built": lambda talk: is_built_elsewhere(talk, 1),
    "the newest version is built": lambda talk: is_built_elsewhere(talk, 2),
    "ae is started again": lambda talk: talk.again(),
}


@pytest.mark.parametrize("later", LATER)
@pytest.mark.parametrize("link", [*LINKS, *NEW])
def test_no_words_after_it_start_a_ticket_that_ever_had_designs(talk, link, later):
    talk.rips()
    ticket = "3"
    if link in NEW:
        ticket = NEW[link](talk)
    else:
        before, makes = LINKS[link]
        if before:
            before(talk)
        makes(talk)
    a_moment_later()
    LATER[later](talk)
    a_moment_later()
    there = [one["id"] for one in talk.store.tasks() if one["ticket"] == ticket and not workflow.is_design(one)]
    with pytest.raises(AeError, match="is for the designs “The list”, or was once"):
        if there:
            talk.store.start_on(there[0], talk.says("Yes, build it"))
        else:
            talk.starts(talk.piece(ticket, agreed=NOT_FOR_THEM), yes=talk.says("Yes, build it"))
    task = there[0] if there else talk.starts(talk.piece(ticket, agreed=NOT_FOR_THEM), yes="")[0]["id"]
    talk.store.answer((talk.question(task) or talk.store.ask_about(task, "work"))["id"], ["yes"])  # and the button does
    assert talk.begins(task)


@pytest.mark.parametrize("placed", [False, True])
@pytest.mark.parametrize("later", LATER)
@pytest.mark.parametrize("link", LINKS)
def test_nor_do_words_from_before_it_once_it_has_them(talk, link, later, placed):
    """They were a yes, and nobody had begun."""
    talk.rips()
    before, makes = LINKS[link]
    if before:
        before(talk)
    a_moment_later()
    (made,) = talk.starts(talk.piece("3", agreed=NOT_FOR_THEM), yes=talk.says("Do 3"))
    task = made["id"]
    assert talk.may_begin(task)
    if placed:
        talk.store.placed(task, "/made/up", "list", "a" * 40)
    makes(talk)
    LATER[later](talk)
    assert not talk.may_begin(task)
    with pytest.raises(AeError):
        talk.store.start(task, "a" * 40)
    assert workflow.next_step(talk.store.work(task)).do == workflow.ASK  # ae asks by itself, with the button
    talk.store.answer((talk.question(task) or talk.store.ask_about(task, "work"))["id"], ["yes"])
    assert talk.store.start(task, "a" * 40) if placed else talk.begins(task)


NO_LINK = {
    "designs for another ticket": lambda talk: talk.asks("5"),
    "designs for no ticket": lambda talk: talk.draws(),
    "a join that was refused": lambda talk: (talk.asks("5"), changed_tickets(talk, {**JOIN, "of": "5", "into": "3"}, how={"state": "failed", "why": "3 has changed."})),
    "a join they said no to": lambda talk: (talk.asks("5"), changed_tickets(talk, {**JOIN, "of": "5", "into": "3"}, yes=False)),
    "a join of others": lambda talk: (talk.asks("5"), changed_tickets(talk, {**JOIN, "of": "5", "into": "4"})),
}


@pytest.mark.parametrize("when", ["before the words", "after the words"])
@pytest.mark.parametrize("what", NO_LINK)
def test_and_what_has_nothing_to_do_with_designs_starts_without_a_press(talk, what, when):
    talk.rips()
    if when == "before the words":
        NO_LINK[what](talk)
        a_moment_later()
    (made,) = talk.starts(talk.piece("3", agreed=NOT_FOR_THEM), yes=talk.says("Do them all"))
    if when == "after the words":
        NO_LINK[what](talk)
    assert talk.begins(made["id"])


class Tracker:
    """It makes the ticket, and what comes after that can fail."""

    def __init__(self, fails=None):
        self.there, self.fails, self.calls = [Ticket("A ticket", id="1"), Ticket("Another", id="3"), Ticket("One more", id="5")], fails, []

    def open_tickets(self):
        if self.fails == "reading":
            raise AeError("GitHub doesn't answer.")
        return list(self.there)

    def epics(self):
        return []

    def show(self, id):
        return next(one for one in self.open_tickets() if one.id == id)

    def new(self, draft):
        self.calls.append(draft.title)
        self.there.append(Ticket(draft.title, text=draft.text, id="7"))
        if self.fails == "after it was made":
            raise MadeInPart("Ticket 7 was made, but something after that failed.", "", "7")
        if self.fails == "without a word":
            raise AeError("GitHub doesn't answer.")
        return self.there[-1]


def new_one(talk, tracker, **row):
    """A change that makes a ticket, as the owner approved it, by the code that really makes it."""
    draft = {"title": "It counts", "text": "", "type": "feature", "priority": "medium", "status": "ready", "parent": "", "blocked_by": [], "touches": ""}
    return changes_for_real(talk, tracker, {"steps": [{"do": "new", "draft": draft}], "saw": {}, **row})


def changes_for_real(talk, tracker, row):
    one = talk.store.ask(talk.chat, "Changes", kind="tickets", many=True, pick=[], about={"name": "Changes", "changes": [{"id": "0", **row}]}, options=[{"id": "0", "label": "This"}])
    talk.store.answer(one["id"], ["0"])
    making.make(talk.store, tracker, one["id"])
    return one["id"]


FOR_DESIGNS = {"named": {"kind": "add", "designs": NAME}, "split from one that has them": {"kind": "split", "of": "5"}}


@pytest.mark.parametrize("row", FOR_DESIGNS)
def test_a_new_ticket_for_designs_that_failed_right_after_it_was_made_is_known_to_be_for_them(talk, row):
    talk.draws(ticket="5")
    talk.rips()
    tracker = Tracker("after it was made")
    made = new_one(talk, tracker, **FOR_DESIGNS[row])
    no_words_start(talk, "7")
    talk.starts(talk.piece("3", agreed=NOT_FOR_THEM), yes=talk.says("And do 3"))
    tracker.fails = None
    making.again(talk.store, made, "0")
    making.make(talk.store, tracker, made)
    how = talk.store.decision(made)["outcome"]["0"]
    assert how["state"] == "made" and how["made"] == ["7"] and tracker.calls == ["It counts"]  # and it isn't made twice
    no_words_start(talk, "7")


@pytest.mark.parametrize("row", FOR_DESIGNS)
def test_while_its_number_is_not_known_no_words_start_any_ticket_that_can_be_it(talk, row):
    talk.draws(ticket="5")
    talk.rips()
    tracker = Tracker("without a word")
    made = new_one(talk, tracker, **FOR_DESIGNS[row])
    no_words_start(talk, "7", match="doesn't know its number")
    talk.starts(talk.piece("3", agreed=NOT_FOR_THEM), yes=talk.says("And do 3"))  # that was there before, so it can't be
    (one,) = talk.starts(talk.piece("7", agreed=NOT_FOR_THEM), yes="")  # and the button starts it
    talk.presses(one["id"])
    assert talk.may_begin(one["id"])
    tracker.fails = None
    making.again(talk.store, made, "0")
    making.make(talk.store, tracker, made)
    assert tracker.calls == ["It counts"]
    talk.starts(talk.piece("8", agreed=NOT_FOR_THEM), yes=talk.says("And do 8"))


def test_nor_in_the_moment_in_which_it_is_made(talk):
    talk.draws(ticket="5")
    talk.rips()
    tracker, really = Tracker(), Tracker.new

    def new(draft):
        made = really(tracker, draft)
        no_words_start(talk, "7", match="doesn't know its number")
        return made

    tracker.new = new
    new_one(talk, tracker, kind="add", designs=NAME)
    no_words_start(talk, "7")


@pytest.mark.parametrize("again", [False, True])
def test_a_join_that_failed_while_it_was_read_is_none(talk, again):
    talk.asks("5")
    talk.rips()
    tracker = Tracker("reading")
    made = changes_for_real(talk, tracker, {**JOIN, "of": "5", "into": "3", "saw": {"3": {"title": "Another"}}, "steps": [{"do": "comment", "ticket": "5", "text": "Joined."}]})
    assert talk.store.decision(made)["outcome"]["0"]["state"] == "failed"
    if again:
        making.again(talk.store, made, "0")
    talk.starts(talk.piece("3", agreed=NOT_FOR_THEM), yes=talk.says("Do 3"))


@pytest.mark.parametrize("name", ["none", "None", " NONE "])
def test_designs_can_not_be_called_what_says_that_there_are_none(talk, name):
    with pytest.raises(AeError, match="can't be called"):
        talk.asks("", name)


def test_with_some_that_were_called_that_before_no_words_start_what_can_be_for_them(talk, monkeypatch):
    with monkeypatch.context() as before:
        before.setattr(designs, "NONE", "")
        talk.draws(name="none")
    talk.rips()
    tickets(talk, designs="none", yes=talk.says("Make a ticket for it"))
    no_words_start(talk, "7", match="called “none” themselves")
    assert talk.starts(talk.piece("7", agreed=NOT_FOR_THEM), yes="")


@pytest.mark.parametrize("then", ["a design", "none"])
def test_the_lead_hears_what_to_say_when_work_that_was_agreed_gets_designs(talk, then):
    """ae can't ask that again by itself, as it doesn't know whether it's built from one."""
    talk.rips()
    (made,) = talk.starts(talk.piece("3"), yes=talk.says("Do 3"))
    task = made["id"]
    asked = talk.asks("3")
    talk.draws(asked=asked)
    assert [one["what"] for one in talk.store.news(talk.chat)].count(going.UNSAID) == 1  # once, whatever else happens with them
    told = going.news([(talk.store.work(task), going.UNSAID)], [])
    assert "`propose_work`" in told and '`"designs": "none"`' in told and "as `work`" in told
    talk.store.change(task, agreed=talk.of() if then == "a design" else NOT_FOR_THEM)
    assert going.UNSAID not in [one["what"] for one in talk.store.news(talk.chat)]
    assert workflow.next_step(talk.store.work(task)).do in (workflow.ASK, workflow.OWNER)
    talk.store.answer((talk.question(task) or talk.store.ask_about(task, "work"))["id"], ["yes"])
    assert talk.may_begin(task)


def test_while_an_older_one_is_built_the_newer_one_is_still_to_be_built(drawn):
    drawn.rips()
    drawn.draws(2)
    task = drawn.proposes(1)
    drawn.presses(task)
    drawn.begins(task)
    assert drawn.store.unbuilt_designs(drawn.chat) == [NAME]
    with pytest.raises(AeError, match="“The list”"):
        drawn.starts(drawn.piece("3"), yes=drawn.says("And build version 2 for ticket 3"))


def writes(drawn, words, heard=True):
    said = drawn.store.say(drawn.chat, words, "", looking={"set": drawn.store.state()["design_sets"][0]["id"], "key": "A"})
    if heard:
        drawn.store.given(said["id"], drawn.session)
    return said["id"]


def test_no_yes_is_taken_while_the_lead_has_not_read_what_they_wrote_about_it(drawn):
    """From another window, that doesn't show it yet."""
    task = drawn.proposes()
    asked = drawn.question(task)
    said = writes(drawn, "For six people", heard=False)
    with pytest.raises(AeError, match="isn't done yet"):
        drawn.presses(task)
    assert drawn.question(task)["id"] == asked["id"]  # it stays, and so does "Not yet"
    drawn.store.given(said, drawn.session)
    drawn.presses(task)
    assert drawn.may_begin(task)


@pytest.mark.parametrize("then", ["the lead has it", "they take it back", "the lead changes the work"])
def test_and_what_they_wrote_right_after_the_yes_is_read_before_anyone_begins(drawn, then):
    task = drawn.proposes()
    drawn.presses(task)
    drawn.store.placed(task, "/made/up", "list", "a" * 40)
    said = writes(drawn, "For six people", heard=False)
    with pytest.raises(AeError, match="isn't done yet"):
        drawn.store.start(task, "a" * 40)
    now = workflow.next_step(drawn.store.work(task))
    assert now.do == workflow.OWNER and "isn't done yet" in now.why
    if then == "they take it back":
        drawn.store.take_back(said)
    else:
        drawn.store.given(said, drawn.session)
    if then == "the lead changes the work":
        drawn.store.change(task, agreed=drawn.of(loose=[{"what": "For how many?", "pick": "Six.", "said": said}]))
        with pytest.raises(AeError, match="haven't approved"):
            drawn.store.start(task, "a" * 40)
    else:
        assert drawn.store.start(task, "a" * 40)


def test_nor_while_the_lead_is_still_at_what_they_wrote(drawn):
    """It has it, and can be about to change the work for it."""
    task = drawn.proposes()
    a_moment_later()
    drawn.store.record(drawn.session, {"kind": "turn_began"})
    writes(drawn, "For six people")
    with pytest.raises(AeError, match="isn't done yet"):
        drawn.presses(task)
    drawn.store.change(task, agreed=drawn.of(what="Six of them."))
    drawn.store.ask_about(task, "work")
    drawn.presses(task)  # what it asks after that is with those words in mind
    assert drawn.may_begin(task)
    writes(drawn, "And in green")
    assert not drawn.may_begin(task)
    drawn.store.record(drawn.session, {"kind": "turn_ended", "how": "finished"})
    assert drawn.may_begin(task)


def test_what_they_write_elsewhere_or_once_it_has_begun_holds_nobody_up(drawn):
    task = drawn.proposes()
    drawn.says("And the shed?", heard=False)
    drawn.presses(task)
    drawn.begins(task)
    writes(drawn, "For six people", heard=False)
    assert workflow.next_step(drawn.store.work(task)).do == workflow.RUNNING


def test_one_that_stops_opening_before_it_begins_is_not_built_until_it_opens(drawn):
    task, its = drawn.proposes(), drawn.store.state()["design_sets"][0]["id"]
    drawn.store.design_opened(its, "A", False, "x is not defined")
    with pytest.raises(AeError, match="didn't open on your page"):
        drawn.presses(task)
    drawn.store.design_opened(its, "A", True)
    drawn.presses(task)
    drawn.store.placed(task, "/made/up", "list", "a" * 40)
    drawn.store.design_opened(its, "A", False, "x is not defined")
    with pytest.raises(AeError):
        drawn.store.start(task, "a" * 40)
    assert "didn't open on your page" in workflow.next_step(drawn.store.work(task)).why
    drawn.store.design_opened(its, "A", True)
    assert drawn.store.start(task, "a" * 40)
    drawn.store.design_opened(its, "A", False, "x is not defined")
    assert workflow.next_step(drawn.store.work(task)).do == workflow.RUNNING


def test_a_question_that_was_asked_while_a_version_was_being_made_goes_as_that_comes(drawn):
    """Or they could press it, and ae would take that and then not go by it."""
    asked = drawn.asks_for_change(2)
    task = drawn.proposes(1)
    assert drawn.question(task)
    drawn.draws(2, asked=asked)
    assert not drawn.question(task) and not drawn.may_begin(task)


def test_one_that_does_not_open_is_not_proposed(drawn):
    drawn.store.design_opened(drawn.store.state()["design_sets"][0]["id"], "A", False, "x is not defined")
    with pytest.raises(AeError, match="doesn't open on the owner's page"):
        drawn.of()


def test_what_they_said_of_a_loose_one_is_there_whole_or_not_at_all(drawn):
    said = drawn.says("Red. " + "x" * 2_000 + " and NEVER in red")
    with pytest.raises(AeError, match="can't stand here whole"):
        drawn.of(loose=[{"what": "The colour", "pick": "Red.", "said": said}])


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
