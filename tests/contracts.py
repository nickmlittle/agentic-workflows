"""What every AI tool, terminal and ticket store must do.

To test a new module, subclass one of these in a test file as `Test...` and give it
the fixture it asks for. The rest runs by itself.
"""

import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path

import pytest

from ae import status, terminals, tickets, tools
from ae.errors import AeError, CannotDo
from ae.modules import Found
from ae.settings import AUTO

AWKWARD = "Fix \"it\", 'please' & don't\n  touch $HOME, 100% or `this` — ok?"
SKIPS_ALL_CHECKS = ("danger", "yolo", "bypass", "skip-permissions", "allow-all")


class ModuleContract:
    abilities = ()

    def test_describes_itself(self, module):
        assert module.name and module.label and module.how_to_install
        found = module.find()
        assert found is None or isinstance(found, Found)

    def test_says_what_to_do_by_hand_for_everything_it_cannot_do(self, module):
        assert set(module.cannot) <= set(self.abilities)
        assert all(module.cannot.values())


class ToolContract(ModuleContract):
    """Needs a `module` fixture: the AI tool. If it reports status, also `events`."""

    abilities = tools.ABILITIES
    events = {}  # status -> (event, what comes with it), as the tool really sends them

    def start(self, tmp_path, **changes):
        values = {"name": "shop-login", "folder": tmp_path, "message": AWKWARD, **changes}
        return tools.Start(**values)

    @pytest.fixture(params=["start", "resume"])
    def begin(self, request, module):
        """Both ways to begin, as both must respect the owner's choices."""
        if request.param == "start":
            return module.start
        return lambda start: module.resume(start, "abc-123")

    def test_the_message_is_passed_whole_in_the_right_folder(self, begin, tmp_path):
        launch = begin(self.start(tmp_path))

        assert launch.folder == tmp_path
        assert any(AWKWARD in part for part in launch.command)

    def test_auto_leaves_model_and_effort_to_the_tool(self, module, begin, tmp_path):
        assert module.models[0] == AUTO and module.efforts[0] == AUTO
        plain = begin(self.start(tmp_path))

        assert AUTO not in plain.command

    def test_every_model_and_effort_offered_changes_the_command(self, module, begin, tmp_path):
        plain = begin(self.start(tmp_path))
        for model in module.models[1:]:
            command = begin(self.start(tmp_path, model=model)).command
            assert command != plain.command and any(model in part for part in command)
        for effort in module.efforts[1:]:
            assert begin(self.start(tmp_path, effort=effort)) != plain

    def test_auto_permissions_work_or_are_refused(self, module, begin, tmp_path):
        auto = self.start(tmp_path, permissions="auto")
        if module.can(tools.AUTO_PERMISSIONS):
            assert begin(auto) != begin(self.start(tmp_path))
        else:
            with pytest.raises(CannotDo) as refusal:
                begin(auto)
            assert refusal.value.next_step

    def test_no_choice_skips_all_checks(self, module, begin, tmp_path):
        choices = ["ask"] + ["auto"] * module.can(tools.AUTO_PERMISSIONS)
        for permissions in choices:
            launch = begin(self.start(tmp_path, permissions=permissions))
            passed = " ".join((*launch.command, *launch.env, *launch.env.values()))
            passed = passed.lower().replace("_", "-")
            assert not [word for word in SKIPS_ALL_CHECKS if word in passed]

    def test_limits_change_what_is_started(self, module, begin, tmp_path):
        if not module.can(tools.LIMITS):
            assert not module.keeps_limits(tmp_path)
            pytest.skip(f"{module.label} says it can't {tools.LIMITS}")
        kinds = (None, tools.Limits(lead=True), tools.Limits(lead=True, merges=True), tools.Limits("main"), tools.Limits("main", stays=True))
        begun = [begin(self.start(tmp_path, limits=limits)) for limits in kinds]

        assert all(begun.count(one) == 1 for one in begun)

    def test_one_that_only_reads_is_held_to_it_or_refused(self, module, begin, tmp_path):
        reads = tools.Reads(tmp_path / "Projects", (".env*",), (".ssh",))
        start = self.start(tmp_path, reads=reads)
        if not module.can(tools.READ_ONLY):
            with pytest.raises(CannotDo) as refusal:
                begin(start)
            assert refusal.value.next_step
            return
        assert begin(start) != begin(self.start(tmp_path))
        # No other choice loosens it.
        assert not module.can(tools.AUTO_PERMISSIONS) or begin(
            self.start(tmp_path, reads=reads, permissions="auto")) == begin(start)

    def test_resume_goes_back_to_a_conversation(self, module, tmp_path):
        start = self.start(tmp_path, message="")
        known = module.resume(start, "abc-123")

        assert any("abc-123" in part for part in known.command)
        assert known.folder == tmp_path
        assert module.resume(start).command != module.start(start).command

    def test_its_events_mean_what_they_should(self, module, tmp_path):
        if not module.can(tools.STATUS):
            assert not module.reports_status(tmp_path)
            pytest.skip(f"{module.label} says it can't {tools.STATUS}")
        assert set(self.events) == {
            status.READY,
            status.WORKING,
            status.NEEDS_YOU,
            status.DONE,
            status.STOPPED,
        }
        for wanted, (event, said) in self.events.items():
            report = module.report(event, said)
            asks = report.question == tools.OPEN
            assert (status.NEEDS_YOU if asks else report.status) == wanted
            # Whether a lead's handover is up to date goes by it.
            assert report.prompted == (wanted == status.WORKING)
        assert module.report("NoSuchEvent", {}) is None

    def test_the_skill_goes_in_the_owners_home_folder(self, module):
        assert Path.home() in module.skill_folder.parents

    def test_the_skill_is_added_only_after_asking(self, module):
        question = module.setup_question()
        assert str(module.skill_folder) in question
        assert not module.skill_folder.exists()

        module.set_up()

        assert (module.skill_folder / "ae-lead" / "SKILL.md").is_file()
        assert module.setup_question() == ""

    def test_a_lead_is_started_with_the_skill(self, module):
        said = module.use_skill(AWKWARD)
        assert "ae-lead" in said and AWKWARD in said


class TerminalContract(ModuleContract):
    """Needs a `module` fixture: the terminal, and `launched`. If it can send, also `typed`."""

    abilities = terminals.ABILITIES

    def launched(self, module, window):
        """The `Launch` that reached the agent, after any quoting. Say how to find out."""
        raise NotImplementedError

    def typed(self, module, window):
        """The messages that reached an agent, in order. Say how to find out."""
        raise NotImplementedError

    @pytest.fixture
    def open_agent(self, module, tmp_path):
        def run(agent="shop-login"):
            launch = tools.Launch(("standin", AWKWARD), tmp_path, {"AE_AGENT": agent})
            return module.open(terminals.Opening(agent, tmp_path / "shop", launch))

        return run

    def need(self, module, ability):
        if not module.can(ability):
            pytest.skip(f"{module.label} says it can't {ability}")

    def test_names_real_systems(self, module):
        assert module.runs_on and set(module.runs_on) <= {"darwin", "win32", "linux"}

    def test_each_agent_opened_gets_its_own_id(self, open_agent):
        first, second = open_agent("shop-one"), open_agent("shop-two")

        assert first and second and first != second

    def test_the_command_arrives_whole_with_its_folder_and_environment(
        self, module, open_agent, tmp_path
    ):
        arrived = self.launched(module, open_agent("shop-login"))

        assert tuple(arrived.command) == ("standin", AWKWARD)
        assert arrived.folder == tmp_path
        assert arrived.env["AE_AGENT"] == "shop-login"

    def test_refuses_what_it_said_it_cannot_do(self, module, open_agent):
        window = open_agent()
        attempts = {
            terminals.SEND: lambda: module.send(window, "hello"),
            terminals.FOCUS: lambda: module.focus(window),
            terminals.CLOSE: lambda: module.close(window),
            terminals.SEE: lambda: module.is_open(window),
        }
        for ability in module.cannot:
            with pytest.raises(CannotDo) as refusal:
                attempts[ability]()
            assert refusal.value.next_step == module.cannot[ability]

    def test_a_message_arrives_whole_and_only_where_it_was_sent(self, module, open_agent):
        self.need(module, terminals.SEND)
        window, other = open_agent("shop-one"), open_agent("shop-two")

        begun = time.monotonic()
        module.send(window, AWKWARD)
        assert time.monotonic() - begun < terminals.TYPES_WITHIN
        module.send(window, "second")

        assert self.typed(module, window) == [AWKWARD, "second"]
        assert self.typed(module, other) == []

    def test_sees_what_is_open(self, module, open_agent):
        self.need(module, terminals.SEE)
        self.need(module, terminals.CLOSE)
        window, other = open_agent("shop-one"), open_agent("shop-two")

        module.close(window)

        assert not module.is_open(window)
        assert module.is_open(other)

    def test_closing_what_is_already_closed_is_fine(self, module, open_agent):
        self.need(module, terminals.CLOSE)
        window = open_agent()

        module.close(window)
        module.close(window)

    def test_an_agent_that_is_gone_is_reported(self, module, open_agent):
        self.need(module, terminals.CLOSE)
        window = open_agent()
        module.close(window)

        for ability, attempt in {
            terminals.SEND: lambda: module.send(window, "hello"),
            terminals.FOCUS: lambda: module.focus(window),
        }.items():
            if module.can(ability):
                with pytest.raises(AeError):
                    attempt()

    def test_goes_to_an_open_agent(self, module, open_agent):
        self.need(module, terminals.FOCUS)

        module.focus(open_agent())


class StoreContract:
    """Needs a `store` fixture: an empty ticket store."""

    def test_an_empty_store_is_ready(self, store):
        store.check()
        assert store.open_tickets() == []

    def test_a_ticket_comes_back_as_written(self, store):
        epic = store.new(tickets.Draft(title="The shop", type="epic"))
        first = store.new(tickets.Draft(title="First"))
        draft = tickets.Draft(
            title="Fix the login — überall",
            text=AWKWARD,
            type="bug",
            priority="high",
            status="ready",
            touches="login page, settings",
            parent=epic.id,
            blocked_by=(first.id,),
        )

        made = store.new(draft)

        assert made.id not in ("", epic.id, first.id)
        shown = store.show(made.id)
        assert {name: getattr(shown, name) for name in vars(draft)} == vars(draft)
        assert shown.id == made.id
        assert list(shown.comments) == []

    def test_every_ticket_comes_with_those_that_are_done_and_dropped(self, store):
        ready = store.new(tickets.Draft(title="Ready", status="ready")).id
        done = store.new(tickets.Draft(title="Done")).id
        gone = store.new(tickets.Draft(title="Gone")).id
        store.comment(ready, "One thought")
        store.set_status(done, "done")
        store.drop(gone, "Not wanted.")

        found = {one.ticket.id: one for one in store.every_ticket()}

        assert {one: found[one].ticket.status for one in (ready, done, gone)} == {ready: "ready", done: "done", gone: "dropped"}
        assert [one.text for one in found[ready].ticket.comments] == ["One thought"]
        assert "Not wanted." in found[gone].ticket.comments[-1].text
        assert not found[ready].closed and found[done].closed and found[gone].closed

    def test_comments_are_kept_in_order(self, store):
        ticket = store.new(tickets.Draft(title="One")).id

        store.comment(ticket, AWKWARD)
        store.comment(ticket, "second")

        comments = store.show(ticket).comments
        assert [comment.text for comment in comments] == [AWKWARD, "second"]
        assert all(comment.at for comment in comments)

    def test_comments_made_at_the_same_moment_are_all_kept(self, store):
        ticket = store.new(tickets.Draft(title="Busy")).id
        texts = [f"comment {number}" for number in range(8)]

        with ThreadPoolExecutor(8) as pool:
            list(pool.map(lambda text: store.comment(ticket, text), texts))

        assert sorted(c.text for c in store.show(ticket).comments) == texts

    def test_status_changes_and_done_tickets_leave_the_list(self, store):
        one = store.new(tickets.Draft(title="One")).id
        two = store.new(tickets.Draft(title="Two")).id

        for status in tickets.STATUSES:
            if status != "dropped":
                store.set_status(one, status)
                assert store.show(one).status == status

        store.set_status(one, "done")
        assert [ticket.id for ticket in store.open_tickets()] == [two]

    def test_a_dropped_ticket_says_why_and_leaves_the_list(self, store, written):
        before = asdict(store.show(written))
        new, other = (store.new(tickets.Draft(title=title)).id for title in ("New", "Other"))

        store.drop(written, f" {AWKWARD}\n", (new, other, new))

        shown = asdict(store.show(written))
        said = [comment["text"] for comment in shown["comments"]]
        assert {**shown, "comments": before["comments"]} == {**before, "status": "dropped"}
        assert said == [
            AWKWARD, f"Dropped: {AWKWARD.strip()}\n\nReplaced by: #{new}, #{other}"
        ]  # fmt: skip
        assert written not in [ticket.id for ticket in store.open_tickets()]

    def test_a_dropped_ticket_can_be_taken_up_again_or_called_done(self, store):
        ticket = store.new(tickets.Draft(title="One")).id

        for status in ("done", "ready"):
            store.drop(ticket, "Not needed.")
            assert store.show(ticket).status == "dropped"
            store.set_status(ticket, status)
            assert store.show(ticket).status == status

        assert [one.id for one in store.open_tickets()] == [ticket]
        assert store.show(ticket).comments[0].text == "Dropped: Not needed."

    def test_nothing_is_dropped_without_a_reason_or_for_a_ticket_that_is_not_there(self, store):
        ticket = store.new(tickets.Draft(title="One", status="ready")).id

        for attempt in (
            lambda: store.set_status(ticket, "dropped"),
            lambda: store.drop(ticket, " \n"),
            lambda: store.drop(ticket, "Split.", ("999",)),
            lambda: store.drop(ticket, "Split.", (ticket,)),
            lambda: store.drop("999", "Split."),
            lambda: store.new(tickets.Draft(title="Two", status="dropped")),
        ):
            with pytest.raises(AeError):
                attempt()

        [still] = store.open_tickets()
        assert still.status == "ready"
        assert list(store.show(ticket).comments) == []

    def test_links_are_added_to_those_already_there(self, store):
        epic, a, b, ticket = (
            store.new(tickets.Draft(title=title)).id for title in ("Epic", "A", "B", "C")
        )

        store.link(ticket, blocked_by=(a,))
        store.link(ticket, parent=epic)
        store.link(ticket, blocked_by=(b,))
        store.link(ticket, blocked_by=(b,))

        shown = store.show(ticket)
        assert shown.parent == epic
        assert sorted(shown.blocked_by) == sorted((a, b))

    def test_epics_come_with_the_tickets_beneath_them_also_those_that_are_done(self, store):
        assert store.epics() == []
        old, shop, garden = (store.new(tickets.Draft(title, "Why.", "epic")).id for title in ("Old", "Shop", "Garden"))
        first, second, third = (store.new(tickets.Draft(title, parent=shop)).id for title in ("One", "Two", "Three"))
        store.new(tickets.Draft("Alone"))
        store.new(tickets.Draft("Beneath the first", parent=first))
        store.set_status(first, "done")
        store.drop(second, "Not needed.")
        store.set_status(old, "done")

        found = store.epics()
        assert [(one.id, one.title, one.text, one.status) for one in found] == [
            (shop, "Shop", "Why.", "idea"), (garden, "Garden", "Why.", "idea"), (old, "Old", "Why.", "done")]
        assert [(one.id, one.title, one.type, one.status) for one in found[0].tickets] == [
            (first, "One", "feature", "done"), (second, "Two", "feature", "dropped"), (third, "Three", "feature", "idea")]
        assert found[1].tickets == []

        store.link(third, parent=garden)
        assert [[one.id for one in epic.tickets] for epic in store.epics()] == [[first, second], [third], []]

    @pytest.fixture
    def written(self, store):
        """A ticket with everything filled in."""
        epic, a, b = (store.new(tickets.Draft(title=title)).id for title in ("Epic", "A", "B"))
        draft = tickets.Draft(
            title="Fix the login",
            text="It breaks.\n\nOften.",
            type="bug",
            priority="high",
            status="ready",
            touches="login page",
            parent=epic,
            blocked_by=(a, b),
        )
        ticket = store.new(draft).id
        store.comment(ticket, AWKWARD)
        return ticket

    @pytest.mark.parametrize(
        "change",
        [
            {"title": "Fix the login — überall"},
            {"text": AWKWARD},
            {"text": ""},
            {"type": "epic"},
            {"priority": "low"},
            {"touches": "settings"},
            {"touches": ""},
            {"text": "New.", "touches": "settings", "title": "New", "type": "feature"},
        ],
        ids=str,
    )
    def test_an_edit_changes_what_it_names_and_nothing_else(self, store, written, change):
        before = asdict(store.show(written))

        store.edit(written, tickets.Changes(**change))

        assert asdict(store.show(written)) == {**before, **change}

    def test_an_edit_takes_links_away(self, store, written):
        before = asdict(store.show(written))
        first, second = before["blocked_by"]

        store.edit(written, tickets.Changes(not_blocked_by=(first,)))
        assert asdict(store.show(written)) == {**before, "blocked_by": (second,)}

        store.edit(written, tickets.Changes(no_parent=True, not_blocked_by=(second,)))
        assert asdict(store.show(written)) == {**before, "blocked_by": (), "parent": ""}

        store.edit(written, tickets.Changes(no_parent=True))
        store.link(written, parent=first, blocked_by=(second,))
        assert store.show(written).parent == first
        assert store.show(written).blocked_by == (second,)

    @pytest.mark.parametrize(
        "wrong",
        [
            {"title": " "},
            {"title": "two\nlines"},
            {"type": "wish"},
            {"priority": ""},
            {"touches": "two\nlines"},
            {"not_blocked_by": ("999",)},
        ],
        ids=str,
    )
    def test_an_edit_with_something_wrong_changes_nothing(self, store, written, wrong):
        before = asdict(store.show(written))

        with pytest.raises(AeError):
            store.edit(written, tickets.Changes(**{"text": "New.", **wrong}))

        assert asdict(store.show(written)) == before

    def test_an_edit_that_changes_nothing_is_refused(self, store, written):
        with pytest.raises(AeError):
            store.edit(written, tickets.Changes())

    def test_changes_made_at_the_same_moment_are_all_kept(self, store, written):
        edits = [
            {"title": "New"},
            {"text": "New."},
            {"type": "epic"},
            {"priority": "low"},
            {"touches": "settings"},
        ]
        attempts = [
            lambda change=change: store.edit(written, tickets.Changes(**change)) for change in edits
        ]
        attempts.append(lambda: store.set_status(written, "later"))

        with ThreadPoolExecutor(len(attempts)) as pool:
            for attempt in [pool.submit(attempt) for attempt in attempts]:
                attempt.result()

        shown = asdict(store.show(written))
        for change in (*edits, {"status": "later"}):
            assert {name: shown[name] for name in change} == change

    def test_a_ticket_that_is_not_there_is_reported(self, store):
        known = store.new(tickets.Draft(title="One")).id
        for attempt in (
            lambda: store.show("999"),
            lambda: store.comment("999", "hello"),
            lambda: store.set_status("999", "ready"),
            lambda: store.edit("999", tickets.Changes(title="New")),
            lambda: store.link("999", parent=known),
            lambda: store.link(known, parent="999"),
            lambda: store.link(known, blocked_by=("999",)),
        ):
            with pytest.raises(AeError):
                attempt()

    @pytest.mark.parametrize(
        "wrong",
        [{"title": " "}, {"type": "wish"}, {"priority": "urgent"}, {"status": "lost"}],
        ids=str,
    )
    def test_a_ticket_with_something_wrong_is_not_written(self, store, wrong):
        with pytest.raises(AeError):
            store.new(tickets.Draft(**{"title": "One", **wrong}))

        assert store.open_tickets() == []

    def test_a_status_nobody_knows_is_refused(self, store):
        ticket = store.new(tickets.Draft(title="One", status="ready")).id

        with pytest.raises(AeError):
            store.set_status(ticket, "lost")

        assert store.show(ticket).status == "ready"

    def test_the_level_and_why_are_kept_and_can_be_changed(self, store):
        plain = store.new(tickets.Draft(title="One")).id
        risky = store.new(tickets.Draft(title="Two", level="risky", why="It deletes files.", touches="storage")).id

        assert (store.show(plain).level, store.show(plain).why) == ("everyday", "")
        assert (store.show(risky).level, store.show(risky).why, store.show(risky).touches) == (
            "risky", "It deletes files.", "storage")

        store.edit(plain, tickets.Changes(level="risky", why="It loses work."))
        store.edit(risky, tickets.Changes(level="everyday"))
        store.edit(plain, tickets.Changes(title="One again"))

        assert (store.show(plain).level, store.show(plain).why) == ("risky", "It loses work.")
        assert (store.show(risky).level, store.show(risky).why) == ("everyday", "")
