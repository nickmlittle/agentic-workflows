"""What every AI tool, terminal and ticket store must do.

To test a new module, subclass one of these in a test file as `Test...` and give it
the fixture it asks for. The rest runs by itself.
"""

import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, replace
from pathlib import Path

import pytest

from ae import process, sessions, status, terminals, tickets, tools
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
        kinds = (None, tools.Limits(lead=True), tools.Limits("main"), tools.Limits("main", stays=True))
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


class SessionContract:
    """Needs a `tool` fixture: a `SessionTool` that finds a stand-in for its program.

    What the stand-in is told to do is in `standin_sessions.py`.
    """

    @pytest.fixture
    def folder(self, tmp_path):
        folder = tmp_path / "a shop"
        folder.mkdir()
        return folder

    @pytest.fixture
    def start(self, folder):
        return sessions.Start("shop-lead", folder, (folder,))

    @pytest.fixture
    def open(self, tool, start):
        """Opens one, and stops it after the test."""
        opened = []

        def open(session="", **changes):
            wanted = replace(start, **changes)
            opened.append(tool.resume(wanted, session) if session else tool.start(wanted))
            return Listener(opened[-1])

        yield open
        for one in opened:
            one.stop()

    # Starting

    def test_finds_its_program_and_version(self, tool):
        assert tool.name in sessions.NAMES and tool.label and tool.how_to_install
        assert tool.find().version == "9.9.9"

    def test_says_when_it_is_not_installed(self, tool, start, monkeypatch):
        monkeypatch.setenv("PATH", "")
        assert tool.find() is None
        with pytest.raises(AeError, match="isn't installed"):
            tool.start(start)

    @pytest.mark.parametrize("trusted", ["none", "another", "the one it's in", "one inside it"])
    def test_refuses_a_folder_nobody_said_yes_to(self, tool, start, folder, tmp_path, trusted):
        inside, another = folder / "inside", tmp_path / "another"
        inside.mkdir(), another.mkdir()
        said = {"none": (), "another": (another, tmp_path / "gone"), "the one it's in": (tmp_path,),
                "one inside it": (inside,)}[trusted]
        for begin in (tool.start, lambda start: tool.resume(start, "abc-123")):
            with pytest.raises(sessions.NotTrusted) as refusal:
                begin(replace(start, trusted=said))
            assert refusal.value.next_step
        assert not sessions.program._running

    def test_knows_a_trusted_folder_however_it_was_written(self, open, folder):
        assert open(trusted=(folder / "..", folder / ".." / folder.name)).hears("say hello")

    def test_says_when_it_is_not_signed_in(self, tool, start, home):
        (home / "signed-out").touch()
        with pytest.raises(sessions.SignedOut, match="isn't signed in") as refusal:
            tool.start(start)
        assert "terminal of your own" in refusal.value.next_step
        assert not sessions.program._running

    def test_another_provider_has_a_sign_in_of_its_own(self, open, home):
        """Such as Amazon's. That isn't signed out."""
        (home / "signed-out").touch()
        (home / "another-provider").touch()
        assert open().hears("say hello") == "hello"

    def test_is_started_in_its_folder_as_an_agent_and_not_as_a_child_of_ours(self, open, folder, monkeypatch):
        parents = ("CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_MESSAGING_TOKEN", "CODEX_THREAD_ID",
                   "CMUX_SOCKET_PATH", "AE_RUN", "AE_TAB", "AE_PAGE_KEY")
        for name in parents:
            monkeypatch.setenv(name, "of-a-parent")
        monkeypatch.setenv("AE_AGENT", "another")
        monkeypatch.setenv("AE_CONFIG_DIR", str(folder))
        monkeypatch.setenv("CLAUDE_CODE_USE_BEDROCK", "0")

        told = json.loads(open().hears("env"))

        assert os.path.samefile(told["folder"], folder)
        env = told["env"]
        assert not [name for name in env if env[name] == "of-a-parent"]
        assert env["AE_AGENT"] == "shop-lead"  # or `ae` would take it for the owner
        assert env["AE_CONFIG_DIR"] == str(folder)  # or it would use other settings than ae here
        assert env["CLAUDE_CODE_USE_BEDROCK"] == "0"

    def test_looks_past_the_stand_ins_of_a_terminal(self, tool, tmp_path, monkeypatch):
        real = tool.find().path
        for place in ("cmux-tui/builds/abc/shims", "cmux-cli-shims", "cmux-cli-shims/1"):
            shim = tmp_path / place
            shim.mkdir(parents=True)
            shutil.copy(real, shim / real.name)
            monkeypatch.setenv("PATH", f"{shim}{os.pathsep}{os.environ['PATH']}")
        assert tool.find().path == real

    def test_never_runs_one_from_the_current_folder(self, tool, tmp_path, monkeypatch):
        shutil.copy(tool.find().path, tmp_path)
        monkeypatch.chdir(tmp_path)
        monkeypatch.setenv("PATH", os.pathsep.join(("", ".")))
        assert tool.find() is None

    @pytest.mark.parametrize("value", ["a b", "x&calc", "%PATH%", '"', "", "a\nb"])
    def test_refuses_what_a_command_could_take_for_something_else(self, tool, start, value):
        for name in ("model", "effort"):
            with pytest.raises(AeError):
                replace(start, **{name: value})
        with pytest.raises(sessions.NoSuchSession):
            tool.resume(start, value)

    # Talking

    def test_says_what_it_says_in_parts_and_then_whole(self, open):
        agent = open()
        agent.turn("say hello — “there” 你好")
        events = agent.turn("say it again")

        assert [event.kind for event in events] == [
            "turn_began", *["saying"] * 3, "said", "used", "turn_ended"]
        parts = [event for event in events if event.kind == "saying"]
        said = agent.only("said", events)
        assert "".join(part.text for part in parts) == said.text == "it again"
        assert {part.id for part in parts} == {said.id}
        assert events[-1] == sessions.TurnEnded("finished")
        assert [event.text for event in agent.heard if event.kind == "said"][0] == "hello — “there” 你好"

    def test_every_event_can_be_kept_as_json(self, open):
        agent = open()
        for text in ("run echo hi", "choose", "limit"):
            agent.turn(text)
        for event in agent.heard:
            data = event.as_data()
            assert data.pop("kind") == event.kind
            assert json.loads(json.dumps(data)) == json.loads(json.dumps(asdict(event)))

    # What ae gives it and what it can't do

    @pytest.fixture
    def beans(self):
        def grow(given):
            if given["kind"] == "stones":
                raise AeError("Stones don't grow.", "Try beans.")
            if given["kind"] == "none":
                raise KeyError("none")
            return f"{given['kind']} in {threading.current_thread() is threading.main_thread()}"

        takes = {"type": "object", "properties": {"kind": {"type": "string"}}, "required": ["kind"]}
        return sessions.Tool("grow", "Grows “things”", takes, grow, what="garden", names="kind")

    def test_gets_its_instructions_whole(self, open, start):
        long = 'Grow “beans” & "peas".\n%PATH% $HOME `ls`\n' * 1000
        agent = open(instructions=long)
        assert agent.hears("told") == long
        agent.session.stop()
        assert open(agent.session.id, instructions=long).hears("told") == long

    def test_knows_the_tools_of_ae(self, open, beans):
        assert json.loads(open(tools=(beans,)).hears("tools")) == [[beans.name, beans.about, beans.takes]]

    def test_uses_a_tool_of_ae(self, open, beans):
        agent = open(tools=(beans,))
        events = agent.turn('use grow {"kind": "beans"}')
        doing, did = agent.only("doing", events), agent.only("did", events)
        assert (doing.what, doing.about) == ("garden", "beans")
        assert (did.id, did.worked, did.output) == (doing.id, True, "beans in False")
        assert agent.only("said", events).text == "worked: beans in False"
        assert not [event for event in events if event.kind == "asks"]

    @pytest.mark.parametrize("kind, said", [("stones", "Stones don't grow. Try beans."), ("none", "KeyError")])
    def test_a_tool_of_ae_that_fails_tells_the_agent(self, open, beans, kind, said):
        agent = open(tools=(beans,))
        events = agent.turn(f'use grow {{"kind": "{kind}"}}')
        assert not agent.only("did", events).worked
        assert agent.only("said", events).text.startswith("failed: ") and said in agent.only("said", events).text
        assert agent.hears("say hello") == "hello"

    def test_one_that_may_not_run_a_command_is_refused_without_asking(self, open, folder):
        agent = open(limits=sessions.Limits(never=("git push *",)))
        agent.answer = sessions.Answer(yes=True)
        events = agent.turn("run echo hi && git push")
        assert not [event for event in events if event.kind == "asks" or event.kind == "did" and event.worked]
        assert [event.text for event in agent.turn("run echo hi") if event.kind == "asks"] == ["echo hi"]

    def test_one_that_may_write_in_one_folder_asks_there_and_is_refused_elsewhere(self, open, folder):
        (folder / "notes").mkdir()
        agent = open(limits=sessions.Limits(edits=False, writes_in=folder / "notes"))
        agent.answer = sessions.Answer(yes=True)
        for file in ("prices.txt", str(folder / "prices.txt"), "notes/../prices.txt", "notes"):
            events = agent.turn(f"edit {file}")
            assert not [event for event in events if event.kind == "asks"], file
            assert not agent.only("did", events).worked
        for file in ("notes/prices.txt", str(folder / "notes" / "new" / "prices.txt")):
            events = agent.turn(f"edit {file}")
            assert agent.only("asks", events).text == file
            assert agent.only("did", events).worked

    def test_nothing_is_not_sent(self, open):
        agent = open()
        with pytest.raises(AeError):
            agent.session.send(" \n")
        assert agent.hears("say hello") == "hello"

    def test_takes_in_what_is_sent_while_it_works(self, open):
        agent = open()
        agent.session.send("run echo hi")
        asks = agent.until("asks")
        agent.session.send("and this")
        agent.session.answer(asks.id, sessions.Answer(yes=True))
        agent.until("turn_ended")
        assert "also: and this" in [event.text for event in agent.heard if event.kind == "said"]
        assert [event.kind for event in agent.heard].count("turn_began") == 1

    def test_says_what_was_used(self, open):
        used = open().one("say hello", "used")
        assert (used.tokens_in, used.tokens_out) == (60, 4)
        assert [(one["hours"], one["used"]) for one in used.limits] == [(5, 0.25), (168, 0.5)]
        assert used.limits[0]["until"] == 1798373400

    # Actions and questions

    def test_asks_before_a_command_and_obeys_a_yes(self, open, folder):
        agent = open()
        agent.session.send("run mkdir made")
        doing, asks = agent.until("doing"), agent.until("asks")
        assert (doing.what, doing.about) == ("run", "mkdir made")
        assert (asks.about, asks.what, asks.text, asks.detail) == ("permission", "run", "mkdir made", "Try it")
        assert not (folder / "made").exists()

        agent.session.answer(asks.id, sessions.Answer(yes=True))

        settled, did = agent.until("settled"), agent.until("did")
        assert (settled.id, settled.how) == (asks.id, "yes")
        assert (did.id, did.worked) == (doing.id, True)
        assert (folder / "made").is_dir()
        agent.until("turn_ended")

    def test_obeys_a_no_and_hears_why(self, open, folder):
        agent = open()
        agent.answer = sessions.Answer(yes=False, note="Not here")
        events = agent.turn("run mkdir made")
        assert agent.only("settled", events).how == "no"
        assert not agent.only("did", events).worked
        assert not (folder / "made").exists()
        assert "told: Not here" in [event.text for event in events if event.kind == "said"]

    def test_says_exactly_what_would_change_in_a_file(self, open):
        asks = open().one("edit prices.txt", "asks")
        assert (asks.about, asks.what, asks.text) == ("permission", "edit", "prices.txt")
        assert asks.detail.endswith("-old\n+new")

    def test_a_command_that_fails_and_one_that_says_a_lot(self, open):
        agent = open()
        assert not agent.one("run exit 3", "did").worked
        output = agent.one("loud", "did").output
        assert len(output) < 21_000 and "left out 30,000" in output

    @pytest.mark.parametrize("words", [["Blue"], ["Something darker"]])
    def test_asks_which_and_takes_an_option_or_own_words(self, open, words):
        agent = open()
        agent.session.send("choose")
        asks = agent.until("asks")
        assert asks.about == "choice"
        assert asks.questions == ({"question": "Which colour?", "many": False, "options": [
            {"label": "Red", "detail": "Warm"}, {"label": "Blue", "detail": "Cool"}]},)
        # Not an answer to what was asked, so it's still open.
        for wrong in ({}, {"Which size?": ["Blue"]}, {"Which colour?": []}, {"Which colour?": [" "]},
                      {"Which colour?": ["Red", "Blue"]}, {"Which colour?": "Red"}):
            with pytest.raises(AeError):
                agent.session.answer(asks.id, sessions.Answer(choices=wrong))
        agent.session.answer(asks.id, sessions.Answer(choices={"Which colour?": words}))
        assert agent.until("settled").how == "answered"
        assert not [event for event in agent.heard if event.kind == "doing"]  # asking isn't doing
        assert agent.until("said").text == f"chosen: {words[0]}"
        agent.until("turn_ended")

    def test_a_choice_can_be_declined(self, open):
        agent = open()
        agent.answer = sessions.Answer(yes=False)
        assert agent.hears("choose").endswith("none chosen")

    def test_an_answer_is_only_for_the_question_it_names(self, open, folder):
        agent = open()
        agent.session.send("run mkdir made")
        asks = agent.until("asks")
        with pytest.raises(AeError):
            agent.session.answer(asks.id, sessions.Answer())  # neither yes nor no
        with pytest.raises(sessions.Closed):
            agent.session.answer("another", sessions.Answer(yes=True))
        assert not (folder / "made").exists()
        agent.session.answer(asks.id, sessions.Answer(yes=False))
        with pytest.raises(sessions.Closed):
            agent.session.answer(asks.id, sessions.Answer(yes=True))
        agent.until("turn_ended")
        assert not (folder / "made").exists()

    def test_ids_are_never_used_again(self, open):
        agent = open()
        for text in ("run echo one", "run echo two", "choose"):
            agent.turn(text)
        agent.session.stop()
        again = open(agent.session.id)
        again.turn("run echo three"), again.turn("choose")
        for begins, ends in (("said", ""), ("doing", "did"), ("asks", "settled")):
            ids = [event.id for event in agent.heard + again.heard if event.kind == begins]
            assert ids and len(ids) == len(set(ids))
            if ends:
                assert ids == [event.id for event in agent.heard + again.heard if event.kind == ends]

    def test_a_helper_is_one_action_and_its_own_words_are_not_the_agents(self, open):
        events = open().turn("helper")
        doing = agent_only(events, "doing")
        assert (doing.what, doing.about) == ("helper", "Look around")
        assert agent_only(events, "did").id == doing.id
        assert not [event for event in events if event.kind == "said"]

    def test_goes_on_after_a_message_it_does_not_know(self, open):
        assert open().hears("odd") == "still here"

    # Ending a turn

    def test_stops_in_the_middle_of_an_answer_and_goes_on(self, open):
        agent = open()
        agent.session.send("long")
        agent.until("saying")
        agent.session.interrupt()
        assert agent.until("said").text == "one two three"  # what it had said isn't lost
        assert agent.until("turn_ended") == sessions.TurnEnded("interrupted")
        assert agent.hears("say hello") == "hello"

    def test_can_be_stopped_as_soon_as_something_is_sent(self, open):
        agent = open()
        agent.session.send("long")
        agent.session.interrupt()
        assert agent.until("turn_ended").how == "interrupted"
        assert agent.hears("say hello") == "hello"

    def test_says_so_when_it_will_not_stop(self, open, tool, monkeypatch):
        agent = open()
        agent.session.send("deaf")
        agent.until("saying")
        monkeypatch.setattr(sys.modules[type(tool).__module__], "ANSWERS_WITHIN", 0.2)
        with pytest.raises(AeError, match="didn't"):
            agent.session.interrupt()
        agent.session.stop()
        assert agent.rest()[-1] == sessions.Ended()

    def test_a_question_goes_when_its_turn_is_stopped(self, open, folder):
        agent = open()
        agent.session.send("run mkdir made")
        asks = agent.until("asks")
        agent.session.interrupt()
        assert agent.until("settled") == sessions.Settled(asks.id, "dropped")
        assert agent.until("turn_ended").how == "interrupted"
        with pytest.raises(sessions.Closed):
            agent.session.answer(asks.id, sessions.Answer(yes=True))
        assert not (folder / "made").exists()

    def test_stopping_with_nothing_under_way_does_nothing(self, open):
        agent = open()
        agent.session.interrupt()
        agent.hears("say hello")
        agent.session.interrupt()
        assert agent.hears("say hello again") == "hello again"

    @pytest.mark.parametrize("text, how", [("fail", "failed"), ("limit", "limit"), ("signed out", "signed out")])
    def test_says_how_a_turn_ended_and_can_go_on(self, open, text, how):
        agent = open()
        ended = agent.turn(text)[-1]
        assert ended.how == how and ended.why
        assert ended.until == (1798373400 if how == "limit" else 0)
        assert agent.hears("say hello") == "hello"

    # Ending the session

    def test_resumes_in_a_new_process(self, open):
        agent = open()
        agent.hears("say hello")
        assert agent.heard[0] == sessions.Began(agent.session.id)
        agent.session.stop()

        again = open(agent.session.id)
        assert again.session.id == agent.session.id
        assert again.hears("recall") == "say hello / recall"

    def test_answers_after_what_it_left_running_was_ended(self, open):
        agent = open()
        agent.hears("leave")
        agent.session.stop()

        again = open(agent.session.id)
        events = again.turn("say hello")

        assert again.only("said", events).text == "hello"  # so its turn didn't end before that
        assert [event.kind for event in again.heard].count("turn_began") == 1
        assert again.hears("say more") == "more"

    def test_can_be_stopped_at_once_after_what_it_left_running_was_ended(self, open):
        agent = open()
        agent.hears("leave")
        agent.session.stop()

        again = open(agent.session.id)
        again.session.send("long")
        again.session.interrupt()

        assert again.until("turn_ended").how == "interrupted"
        assert again.hears("say hello") == "hello"

    def test_says_when_there_is_no_such_conversation(self, tool, start):
        with pytest.raises(sessions.NoSuchSession):
            tool.resume(start, "11111111-2222-4333-8444-555555555555")
        assert not sessions.program._running

    def test_what_is_under_way_ends_when_it_is_stopped(self, open):
        agent = open()
        agent.session.send("run echo hi")
        asks = agent.until("asks")
        agent.session.stop()
        assert [(event.kind, getattr(event, "how", "")) for event in agent.rest()] == [
            ("settled", "dropped"), ("did", ""), ("turn_ended", "interrupted"), ("ended", "")]
        assert agent.heard[-1].why == ""
        for late in (lambda: agent.session.send("hello"), lambda: agent.session.answer(
                asks.id, sessions.Answer(yes=True))):
            with pytest.raises(AeError):
                late()
        agent.session.stop(), agent.session.interrupt()  # again, which does nothing
        assert list(agent.session.events()) == [sessions.Ended()]

    def test_stopping_ends_all_it_started(self, open):
        agent = open()
        left = int(agent.hears("leave"))
        assert process.is_running(left)
        agent.session.stop()
        assert soon(lambda: not process.is_running(left))

    def test_all_of_them_can_be_stopped_at_once(self, open):
        agents = [open(), open()]
        left = [int(agent.hears("leave")) for agent in agents]
        sessions.stop_all()
        assert soon(lambda: not any(map(process.is_running, left)))
        assert [agent.rest()[-1] for agent in agents] == [sessions.Ended()] * 2  # as it was asked to

    def test_says_so_when_it_ends_by_itself_and_leaves_nothing_behind(self, open):
        agent = open()
        left = int(agent.hears("leave"))
        agent.session.send("crash")
        assert agent.until("said").text == "one two"
        ended = agent.until("turn_ended")
        assert ended.how == "failed" and "Something broke in here" in ended.why
        assert "Something broke in here" in agent.until("ended").why
        assert soon(lambda: not process.is_running(left))
        with pytest.raises(sessions.Over):
            agent.session.send("hello")

    def test_ends_with_ae(self, tool, start, tmp_path):
        """Whoever started it only has to end."""
        script = tmp_path / "service.py"
        script.write_text(
            "import sys; from pathlib import Path; from ae import sessions\n"
            "folder = Path(sys.argv[2])\n"
            "session = sessions.get(sys.argv[1]).start(sessions.Start('a', folder, (folder,)))\n"
            "session.send('leave')\n"
            "print(next(event.text for event in session.events() if event.kind == 'said'))\n",
            encoding="utf-8",
        )
        done = subprocess.run([sys.executable, str(script), tool.name, str(start.folder)],
                              capture_output=True, text=True, timeout=30)
        assert done.returncode == 0 and not done.stderr, done.stderr
        assert soon(lambda: not process.is_running(int(done.stdout)))


def agent_only(events, kind):
    (only,) = [event for event in events if event.kind == kind]
    return only


def soon(true, within=5):
    end = time.monotonic() + within
    while not true():
        if time.monotonic() > end:
            return False
        time.sleep(0.02)
    return True


class Listener:
    """Hears a session out, in a thread as a program would, and answers what it asks."""

    def __init__(self, session):
        self.session, self.heard, self.at = session, [], 0
        self.answer = None
        self.new = threading.Condition()
        self.thread = threading.Thread(target=self.listen, daemon=True)
        self.thread.start()

    def listen(self):
        for event in self.session.events():
            with self.new:
                self.heard.append(event)
                self.new.notify_all()

    def next(self):
        with self.new:
            assert self.new.wait_for(lambda: len(self.heard) > self.at, 20), self.heard
            self.at += 1
            return self.heard[self.at - 1]

    def until(self, kind):
        while True:
            event = self.next()
            if event.kind == kind:
                return event
            assert event.kind != "ended", self.heard

    def turn(self, text):
        """What it does because of this. Its questions get `answer`, or a yes."""
        begun = self.at
        self.session.send(text)
        while (event := self.next()).kind != "turn_ended":
            if event.kind == "asks":
                yes = sessions.Answer(yes=True) if event.about == "permission" else sessions.Answer(
                    choices={one["question"]: ["Red"] for one in event.questions})
                self.session.answer(event.id, self.answer or yes)
        return [event for event in self.heard[begun : self.at] if event.kind != "began"]

    def rest(self):
        self.thread.join(20)
        begun, self.at = self.at, len(self.heard)
        return self.heard[begun:]

    def hears(self, text):
        return "\n".join(event.text for event in self.turn(text) if event.kind == "said")

    def one(self, text, kind):
        return self.only(kind, self.turn(text))

    def only(self, kind, events):
        return agent_only(events, kind)
