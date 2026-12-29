"""What each agent is doing, and when a message may be typed."""

import json
import os
import subprocess
import sys
import threading
import time

import pytest
from standins import LimitedTerminal, LimitedTool, MemoryStore

from ae import agents, hook, terminals, tickets, tools
from ae.clock import tick
from ae.errors import AeError
from ae.settings import ProjectSettings
from ae.status import DONE, NEEDS_YOU, READY, STARTING, STOPPED, UNKNOWN, WORKING

pytestmark = pytest.mark.old


@pytest.fixture(autouse=True)
def deliver_at_once(monkeypatch):
    """Held messages are typed by another process, which wouldn't have the stand-ins."""
    monkeypatch.setattr(hook, "deliver_later", agents.deliver)


@pytest.fixture
def launch(standin_tool, standin_terminal, tmp_path):
    def run(name="shop-login", message="", project="shop", **options):
        start = tools.Start(name, tmp_path / name, message)
        options.setdefault("tool", standin_tool)
        options.setdefault("terminal", standin_terminal)
        return agents.launch(start=start, project=tmp_path / project, **options)

    return run


@pytest.fixture
def hear(standin_terminal, monkeypatch):
    """The agent's AI tool reports an event, as its hook would."""

    def run(event, name="shop-login", began=None, run=None, **said):
        window = agents.find(name).window
        env = standin_terminal.opened[window].launch.env
        monkeypatch.setenv("AE_AGENT", env["AE_AGENT"])
        monkeypatch.setenv("AE_RUN", run or env["AE_RUN"])
        hook.record(event, said, tick() if began is None else began)
        monkeypatch.delenv("AE_AGENT")
        monkeypatch.delenv("AE_RUN")

    return run


@pytest.fixture
def typed(standin_terminal):
    return lambda name="shop-login": standin_terminal.typed[agents.find(name).window]


@pytest.fixture
def later(monkeypatch):
    """Let time pass without waiting for it."""
    really = time.time
    passed = []
    monkeypatch.setattr(agents, "clock", lambda: really() + sum(passed))
    return passed.append


def doing(name="shop-login"):
    return agents.find(name).doing


# Opening an agent


@pytest.mark.parametrize("resume", [False, True], ids=["start", "resume"])
def test_every_agent_is_told_who_it_is(launch, standin_terminal, resume):
    agent = launch(resume=resume)

    env = standin_terminal.opened[agent.window].launch.env
    assert env["AE_AGENT"] == "shop-login"


def test_settings_kept_somewhere_else_are_passed_on(launch, standin_terminal, tmp_path, monkeypatch):
    monkeypatch.setenv("AE_DATA_DIR", str(tmp_path / "data"))

    env = standin_terminal.opened[launch().window].launch.env

    assert env["AE_DATA_DIR"] == str(tmp_path / "data")


def test_resuming_goes_back_to_the_conversation_it_had(launch, hear, standin_terminal):
    launch()
    hear("started", session="abc-123")
    hear("ended")

    agent = launch(resume=True)

    assert "abc-123" in standin_terminal.opened[agent.window].launch.command


def test_an_agent_that_is_open_is_not_opened_twice(launch, hear, standin_terminal):
    launch()
    with pytest.raises(AeError, match="already open"):
        launch()

    hear("ended")
    launch()
    assert len(standin_terminal.opened) == 2


def test_a_failed_start_leaves_things_as_they_were(launch, hear, standin_terminal, monkeypatch):
    def fail(opening):
        raise AeError("No room.")

    launch("shop-old")
    hear("started", "shop-old", session="abc-123")
    hear("ended", "shop-old")
    monkeypatch.setattr(standin_terminal, "open", fail)

    for name in ("shop-new", "shop-old"):
        with pytest.raises(AeError, match="No room"):
            launch(name)

    assert [(agent.name, agent.session) for agent in agents.everyone()] == [("shop-old", "abc-123")]


def test_an_agent_being_opened_is_not_opened_again(launch, standin_terminal, monkeypatch):
    really_open = standin_terminal.open

    def open_slowly(opening):
        with pytest.raises(AeError, match="already being opened"):
            launch()
        return really_open(opening)

    monkeypatch.setattr(standin_terminal, "open", open_slowly)
    agent = launch()

    assert list(standin_terminal.opened) == [agent.window]
    env = standin_terminal.opened[agent.window].launch.env
    assert env["AE_RUN"] == agents.find("shop-login").run


@pytest.mark.parametrize("before", [False, True], ids=["new", "resumed"])
def test_an_agent_opened_a_moment_ago_by_someone_else_is_left_alone(
    launch, hear, standin_tool, standin_terminal, monkeypatch, before
):
    if before:
        launch()
        hear("ended")
    really_start = standin_tool.start

    def start_slowly(start):
        monkeypatch.setattr(standin_tool, "start", really_start)
        launch()
        return really_start(start)

    monkeypatch.setattr(standin_tool, "start", start_slowly)
    with pytest.raises(AeError, match="already"):
        launch()

    assert len(standin_terminal.opened) == 1 + before


def test_an_opening_that_died_halfway_can_be_tried_again(launch, standin_terminal, later):
    launch()
    with agents.changing("shop-login") as agent:
        agent.window = ""
    later(60)

    assert launch().window


@pytest.mark.parametrize("before", [False, True], ids=["new", "resumed"])
def test_a_message_held_while_opening_survives_a_failed_start(
    launch, hear, standin_terminal, monkeypatch, typed, before
):
    if before:
        launch()
        hear("ended")
    really_open = standin_terminal.open

    def fail(opening):
        assert agents.send("shop-login", "hello").outcome == agents.HELD
        raise AeError("No room.")

    monkeypatch.setattr(standin_terminal, "open", fail)
    with pytest.raises(AeError, match="No room"):
        launch()
    assert doing() == STOPPED

    monkeypatch.setattr(standin_terminal, "open", really_open)
    launch()
    hear("started")
    assert len(typed()) == 1


@pytest.mark.parametrize("name", ["", "..", "a/b", "a\\b", "-x", "a]b", "a\nb", "a:b"])
def test_a_name_that_cannot_be_a_file_or_a_label_is_refused(launch, name):
    with pytest.raises(AeError, match="name"):
        launch(name)


# Status


def test_status_follows_what_the_tool_reports(launch, hear):
    launch()
    assert doing() == STARTING
    for event, wanted in [
        ("started", READY),
        ("asked", WORKING),
        ("step", WORKING),
        ("question", NEEDS_YOU),
        ("step over", WORKING),
        ("finished", DONE),
        ("asked", WORKING),
        ("interrupted", READY),
        ("ended", STOPPED),
    ]:
        hear(event)
        assert doing() == wanted, event


def test_a_start_over_eight_seconds_needs_the_owner(launch, hear, later):
    launch()
    later(7)
    assert doing() == STARTING
    later(2)
    assert doing() == NEEDS_YOU
    hear("started")
    assert doing() == READY


@pytest.mark.parametrize("message, wanted", [("Go", NEEDS_YOU), ("", UNKNOWN)])
def test_a_tool_that_is_silent_until_its_first_message(
    launch, hear, later, standin_tool, message, wanted
):
    standin_tool.silent_until_message = True
    launch(message=message)
    assert doing() == (STARTING if message else UNKNOWN)
    later(9)
    assert doing() == wanted
    hear("asked")
    assert doing() == WORKING


@pytest.mark.parametrize("silent", [False, True])
@pytest.mark.parametrize("message", ["Go", ""])
def test_with_reports_turned_off_the_status_is_always_unknown(
    launch, later, standin_tool, silent, message
):
    standin_tool.reports_allowed = False
    standin_tool.silent_until_message = silent
    launch(message=message)
    assert doing() == UNKNOWN
    later(9)
    assert doing() == UNKNOWN


def test_a_tool_that_never_reports_is_unknown(launch):
    launch(tool=LimitedTool())

    assert doing() == UNKNOWN


def test_a_late_event_does_not_replace_a_newer_one(launch, hear):
    launch()
    hear("started")
    early = tick()
    hear("asked")
    hear("finished")

    hear("asked", began=early)

    assert doing() == DONE


def test_every_program_puts_events_on_the_same_clock():
    before = tick()
    code = "from ae.clock import tick; print(tick())"
    done = subprocess.run([sys.executable, "-c", code], capture_output=True, check=True)

    assert before <= int(done.stdout) <= tick()


def test_events_a_millisecond_apart_can_be_told_apart():
    times = []
    for _ in range(5):
        times.append(tick())
        end = time.perf_counter() + 0.001
        while time.perf_counter() < end:
            pass

    assert len(set(times)) == 5


def test_a_session_start_that_comes_after_the_first_message_changes_nothing(launch, hear):
    launch()
    hear("asked")
    hear("started", session="abc-123")

    assert doing() == WORKING
    assert agents.find("shop-login").session == "abc-123"


def test_events_from_an_earlier_run_are_ignored(launch, hear):
    launch()
    hear("started")
    hear("ended", run="an earlier one")

    assert doing() == READY


def test_one_answer_does_not_hide_another_question(launch, hear):
    launch()
    hear("asked")
    hear("question", thread="a")
    hear("question", thread="b")
    hear("step over", thread="a")
    assert doing() == NEEDS_YOU
    hear("step over", thread="b")
    assert doing() == WORKING


def test_a_question_stays_open_while_another_step_begins_beside_it(launch, hear):
    launch()
    hear("asked")
    hear("question")
    hear("step")

    assert doing() == NEEDS_YOU


def test_an_event_from_one_part_is_not_late_because_another_part_moved_on(launch, hear):
    launch()
    hear("asked")
    early = tick()
    hear("finished", alone=False)

    hear("question", thread="a", began=early)

    assert doing() == NEEDS_YOU


def test_parts_that_vanished_are_forgotten_when_a_turn_ends_alone(launch, hear):
    launch()
    hear("question", thread="a")
    hear("finished", alone=False)
    assert doing() == NEEDS_YOU
    hear("finished")
    assert doing() == DONE


def test_an_agent_whose_window_has_gone_has_stopped(ae, launch, hear, standin_terminal):
    agent = launch()
    hear("asked")
    standin_terminal.close(agent.window)

    assert json.loads(ae("list", "--json").stdout)["agents"][0]["status"] == STOPPED


# Hooks


def test_a_hook_never_fails_or_speaks(ae, launch, monkeypatch):
    def quiet(*args, **kwargs):
        result = ae("hook", *args, **kwargs)
        assert (result.exit_code, result.output) == (0, "")

    quiet("started")
    launch()
    monkeypatch.setenv("AE_AGENT", "shop-login")
    quiet("started", input="not json")
    quiet("started", input="[]")
    quiet("--odd", "things", input="{}")
    quiet()
    monkeypatch.setenv("AE_AGENT", "../../nobody")
    quiet("started", input="{}")
    monkeypatch.setenv("AE_AGENT", "shop-login")
    agents.record_path("shop-login").write_text("{oops", encoding="utf-8")
    quiet("started", input="{}")


def test_the_hook_command_records_what_it_is_told(ae, launch, standin_terminal, monkeypatch):
    env = standin_terminal.opened[launch().window].launch.env
    for name in ("AE_AGENT", "AE_RUN"):
        monkeypatch.setenv(name, env[name])

    ae("hook", "started", input='{"session": "é-1"}')

    assert (doing(), agents.find("shop-login").session) == (READY, "é-1")


def test_a_hook_does_not_wait_long_for_someone_typing(launch, hear, monkeypatch):
    monkeypatch.setattr(agents, "HOOK_PATIENCE", 0.1)
    launch()
    with agents.typing("shop-login"):
        hear("question")

    assert doing() == NEEDS_YOU


def test_a_hook_waits_for_as_long_as_a_terminal_may_type():
    assert agents.HOOK_PATIENCE > terminals.TYPES_WITHIN


def test_a_hook_never_saves_while_someone_else_changes_the_record(launch, hear, monkeypatch):
    """Saving over them could bring back a message that was typed, or lose a new one."""
    monkeypatch.setattr(agents, "PATIENCE", 0.1)
    launch()
    with agents.changing("shop-login") as agent:
        with pytest.raises(AeError):
            hear("question")
        agent.ticket = "12"

    assert (doing(), agents.find("shop-login").ticket) == (STARTING, "12")


def test_a_hook_whose_files_have_gone_still_succeeds_quietly(tmp_path):
    """Python would end with 2, which tells Claude Code to refuse the agent's step."""
    command = hook.command("started")
    file = str(tmp_path / "gone.py")
    gone = [file if arg.endswith("hook.py") else arg for arg in command]
    assert file in gone

    done = subprocess.run(gone, input=b"{}", capture_output=True)

    assert (done.returncode, done.stdout, done.stderr) == (0, b"", b"")


def test_a_hook_that_ae_is_started_for_is_as_quiet(home, tmp_path):
    """Claude Code runs it at every step, so it goes without the commands, which take a while to load."""
    code = "import sys; from ae.entry import main; main(); print('typer' in sys.modules)"
    env = {**os.environ, "AE_AGENT": "nobody"}
    for args in (["hook", "started"], ["hook"], ["hook", "--odd", "things"]):
        done = subprocess.run([sys.executable, "-c", code, *args], input=b"{}", capture_output=True, env=env)
        assert (done.returncode, done.stdout.split(), done.stderr) == (0, [b"False"], b""), args


def test_what_a_project_sets_for_python_does_not_stop_a_hook(home, tmp_path):
    """Such as a file in the agent's folder that's called as one of Python's own."""
    (tmp_path / "json.py").write_text("raise SystemExit('Not that one')")
    code = "import sys; from ae.entry import main; main(); print('ae.hook' in sys.modules)"
    for theirs in (str(tmp_path), "."):
        done = subprocess.run([sys.executable, "-c", code, "hook", "started"], input=b"{}", capture_output=True,
                              env={**os.environ, "PYTHONPATH": theirs, "PYTHONSAFEPATH": "1"}, cwd=tmp_path)
        assert (done.stdout.split(), done.stderr) == ([b"True"], b""), theirs


def test_an_agent_that_ae_cannot_hear_any_more_has_to_be_opened_again(ae, launch, monkeypatch, tmp_path):
    there = tmp_path / "ae"
    there.touch()
    monkeypatch.setattr(agents.installed, "called", lambda: there)
    for name in ("shop-login", "shop-menu", "shop-old", "shop-closed"):
        launch(name)
    agents.close("shop-closed")
    assert "open it again" not in ae("list").stdout

    with agents.changing("shop-old") as agent:
        agent.hooks = ""  # as in the records from before ae noted it
    listed = ae("list").stdout
    assert "open it again" in listed and listed.count("shop-old") == 2 and listed.count("shop-login") == 1

    there.unlink()  # the ae that opened them was removed
    assert [agent.name for agent in agents.cut_off()] == ["shop-login", "shop-menu", "shop-old"]
    # What it can't hear, it can't wait for either.
    assert "open it again" in ae("send", "shop-login", "hello").stdout
    waited = ae("wait", "shop-login", "--timeout", "1", "--json")
    assert "open it again" in waited.stderr and "open it again" not in waited.stdout

    there.touch()
    agents.close("shop-old")
    launch("shop-old")
    assert "open it again" not in ae("list").stdout


def test_events_at_the_same_moment_are_all_kept(launch, standin_terminal, monkeypatch):
    env = standin_terminal.opened[launch().window].launch.env
    for name in ("AE_AGENT", "AE_RUN"):
        monkeypatch.setenv(name, env[name])
    began = tick()
    parts = [str(number) for number in range(8)]
    workers = [
        threading.Thread(target=hook.record, args=("question", {"thread": part}, began))
        for part in parts
    ]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join()

    assert sorted(agents.find("shop-login").threads) == parts


def test_a_question_is_kept_whatever_order_its_neighbours_are_heard_in(launch, hear):
    launch()
    hear("asked")
    question, step, over = tick(), tick() + 1, tick() + 2
    hear("step", began=step)
    hear("question", began=question)
    assert doing() == NEEDS_YOU
    hear("step over", began=over)
    hear("question", began=question)
    assert doing() == WORKING


# Messages


def test_a_message_says_who_sent_it_and_is_typed_whole(ae, launch, hear, typed, monkeypatch):
    launch()
    hear("started")
    monkeypatch.setenv("AE_AGENT", "shop-lead")

    result = ae("send", "shop-login", "Look at\n  line 3 — ok?")

    assert result.exit_code == 0
    assert result.stdout == "Sent to shop-login.\n"
    assert typed() == ["[message from shop-lead] Look at\n  line 3 — ok?"]


def test_a_message_from_outside_an_agent_does_not_claim_to_be_anyone(ae, launch, hear, typed):
    launch()
    hear("started")
    ae("send", "shop-login", "hello")

    assert typed() == ["[message from an unnamed sender] hello"]


def test_keys_hidden_in_a_message_are_not_pressed(ae, launch, hear, typed):
    """Escape stops an agent, and shift-tab changes what it may do without asking."""
    launch()
    hear("started")
    ae("send", "shop-login", "a\x1b[Zb\rc\x03\x9bZ\td\x7f\r\ne")

    assert typed()[0].endswith("] a[Zb\ncZ d\ne")


@pytest.mark.parametrize(
    "text", ["- did it", "-did it", "--did it", "-h is odd", "--json is odd", "-"]
)
@pytest.mark.parametrize("options", [[], ["--json"]], ids=["", "json"])
def test_a_message_may_start_with_a_dash(ae, launch, hear, typed, text, options):
    launch()
    hear("started")

    for args in (["shop-login", text, *options], [*options, "shop-login", text]):
        result = ae("send", *args)
        assert result.exit_code == 0, result.output

    assert typed() == [f"[message from an unnamed sender] {text}"] * 2


def test_send_still_has_help_and_wants_a_message(ae, launch):
    launch()
    assert "Message an agent" in ae("send", "--help").stdout
    assert ae("send", "shop-login").exit_code == 2
    assert ae("send", "shop-login", "  ").exit_code == 1


@pytest.mark.parametrize("before", [["started"], ["asked"], ["asked", "finished"]], ids=str)
def test_sending_marks_the_agent_working_at_once(ae, launch, hear, standin_terminal, before):
    launch()
    for event in before:
        hear(event)
    seen = []
    standin_terminal.while_typing = lambda: seen.append(doing())

    ae("send", "shop-login", "hello")

    assert seen == [WORKING]
    assert doing() == WORKING


def test_the_end_of_an_earlier_turn_does_not_undo_that(ae, launch, hear):
    launch()
    hear("asked")
    early = tick()
    ae("send", "shop-login", "hello")
    hear("finished", began=early)

    assert doing() == WORKING


UNSAFE = {
    "starting": [],
    "asking": ["asked", "question"],
    "about to ask": ["asked", "step"],
    "stopped": ["asked", "ended"],
}


@pytest.mark.parametrize("events", UNSAFE.values(), ids=UNSAFE)
def test_nothing_is_typed_when_it_could_answer_a_question(ae, launch, hear, typed, events):
    launch()
    for event in events:
        hear(event)
    before = doing()

    result = ae("send", "shop-login", "hello", "--json")

    assert result.exit_code == 0
    answer = json.loads(result.stdout)
    assert (answer["outcome"], answer["status"]) == ("held", before)
    assert answer["reason"]
    assert typed() == []
    assert doing() == before


def test_nothing_is_typed_after_a_slow_start_or_when_the_status_is_unknown(
    ae, launch, later, typed, standin_tool
):
    launch("shop-slow")
    later(9)
    standin_tool.reports_allowed = False
    launch("shop-dark")

    for name in ("shop-slow", "shop-dark"):
        result = ae("send", name, "hello")
        assert result.stdout.startswith(f"Held for {name}")
        assert typed(name) == []


def test_a_question_from_a_helper_holds_messages_after_the_turn_has_ended(ae, launch, hear, typed):
    launch()
    hear("asked")
    hear("step", thread="a")
    hear("finished", alone=False)

    ae("send", "shop-login", "hello")

    assert typed() == []


@pytest.mark.timing
def test_a_question_that_appears_while_typing_waits_its_turn(launch, hear, standin_terminal):
    """The hook before a step waits for the typing, so the question can't come up under it."""
    launch()
    hear("asked")
    order = []

    def step():
        hear("step")
        order.append("step")

    worker = threading.Thread(target=step)

    def while_typing():
        worker.start()
        time.sleep(0.3)
        order.append("typed")

    standin_terminal.while_typing = while_typing
    agents.send("shop-login", "hello")
    worker.join()

    assert order == ["typed", "step"]


@pytest.mark.timing
def test_a_step_waits_for_one_message_at_most(launch, hear, typed, standin_terminal, monkeypatch):
    """A hook that waited for a whole queue would give up with typing still to come."""
    launch()
    for number in range(5):
        agents.send("shop-login", str(number))
    first = threading.Event()

    def while_typing():
        first.set()
        time.sleep(0.2)

    standin_terminal.while_typing = while_typing
    worker = threading.Thread(target=hear, args=["started"])
    worker.start()
    first.wait()
    env = standin_terminal.opened[agents.find("shop-login").window].launch.env

    agents.hear("shop-login", env["AE_RUN"], tools.Report(question=tools.MAY_COME), tick())

    assert len(typed()) == 1
    worker.join()
    assert len(typed()) == 1


def test_held_messages_are_typed_in_order_when_it_is_safe(ae, launch, hear, typed):
    launch()
    ae("send", "shop-login", "one")
    ae("send", "shop-login", "two")
    assert typed() == []

    hear("started")

    assert [text.split("] ")[1] for text in typed()] == ["one", "two"]
    assert doing() == WORKING
    hear("finished")
    assert len(typed()) == 2


def test_nothing_is_typed_until_the_first_message_is_in(ae, launch, hear, typed):
    """Claude Code clears what it finds typed when it takes that in, so it would be lost."""
    launch(message="Fix the login")
    ae("send", "shop-login", "one")
    hear("started")

    held = ae("send", "shop-login", "two")
    assert "first message" in held.stdout
    assert typed() == []

    hear("asked")

    assert [text.split("] ")[1] for text in typed()] == ["one", "two"]


def test_a_first_message_that_never_goes_in_needs_the_owner(ae, launch, hear, typed, later):
    """Such as when its hooks are blocked half-way. Nothing may wait without a word."""
    launch(message="Fix the login")
    hear("started")
    ae("send", "shop-login", "hello")
    assert doing() == READY

    later(9)

    assert doing() == NEEDS_YOU
    assert ae("wait", "shop-login").stdout == "shop-login needs you.\n"
    why = "hasn't taken in its first message yet"
    assert f"1 message held: it {why}" in ae("list").stdout
    (listed,) = json.loads(ae("list", "--json").stdout)["agents"]
    assert (listed["held"], listed["held_because"]) == (1, why)
    assert why in ae("send", "shop-login", "again").stdout
    assert typed() == []

    hear("asked")  # the owner sends it, or something else

    assert doing() == WORKING
    assert len(typed()) == 2


def test_a_question_before_the_first_message_does_not_let_others_in(ae, launch, hear, typed):
    launch(message="Fix the login")
    hear("started")
    ae("send", "shop-login", "hello")

    hear("question")
    hear("step over")
    assert typed() == []

    hear("asked")
    assert len(typed()) == 1


def test_a_first_message_heard_of_before_the_start_it_followed_is_in(ae, launch, hear, typed):
    """Their hooks run at almost the same time, and either may be the first to finish or begin."""
    launch(message="Fix the login")
    now = tick()
    hear("started", began=now + 1)
    hear("asked", began=now)

    ae("send", "shop-login", "hello")

    assert len(typed()) == 1


def test_a_slow_start_leaves_the_first_message_time_to_go_in(launch, hear, later):
    launch(message="Fix the login")
    later(7)
    hear("started")
    later(7)
    assert doing() == READY
    later(2)
    assert doing() == NEEDS_YOU


def test_an_agent_opened_again_waits_for_its_new_first_message(launch, hear, ae, typed):
    launch(message="Fix the login")
    hear("asked")
    hear("ended")
    launch(message="Go on", resume=True)
    ae("send", "shop-login", "hello")

    hear("started")
    assert typed() == []
    hear("asked")
    assert len(typed()) == 1


def test_a_held_message_is_typed_when_the_step_or_question_is_over(ae, launch, hear, typed):
    launch()
    hear("asked")
    hear("question")
    ae("send", "shop-login", "hello")
    hear("step over")

    assert len(typed()) == 1


def test_held_messages_wait_for_an_agent_that_is_resumed(ae, launch, hear, typed):
    launch()
    hear("ended")
    ae("send", "shop-login", "hello")
    launch(resume=True)
    assert typed() == []

    hear("started")

    assert len(typed()) == 1


def test_a_message_the_terminal_could_not_type_is_kept(ae, launch, hear, typed, standin_terminal):
    launch()
    hear("asked")
    hear("finished")

    def fail():
        raise AeError("The terminal is busy.")

    standin_terminal.while_typing = fail
    result = ae("send", "shop-login", "hello")
    assert "Held" in result.stdout and "The terminal is busy." in result.stdout
    assert doing() == DONE

    standin_terminal.while_typing = lambda: None
    hear("asked")
    assert len(typed()) == 1


def held_after_a_failure(ae, launch, hear, standin_terminal):
    """A finished agent with a message its terminal couldn't type, though it could now."""
    launch()
    hear("asked")
    hear("finished")

    def fail():
        raise AeError("The terminal is busy.")

    standin_terminal.while_typing = fail
    ae("send", "shop-login", "hello")
    standin_terminal.while_typing = lambda: None


@pytest.mark.parametrize("command", [["list"], ["wait", "shop-login", "--timeout", "1"]], ids=str)
def test_looking_at_an_agent_types_what_was_left_behind(
    ae, launch, hear, typed, standin_terminal, command
):
    held_after_a_failure(ae, launch, hear, standin_terminal)
    assert typed() == []

    ae(*command)

    assert len(typed()) == 1
    assert doing() == WORKING


def test_a_delivery_that_died_halfway_is_done_again(ae, launch, hear, typed, standin_terminal):
    launch()
    hear("asked")
    hear("finished")

    def die():
        raise KeyboardInterrupt

    standin_terminal.while_typing = die
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(agents, "_undo", lambda agent: None)  # killed, it couldn't tidy up
        with pytest.raises(KeyboardInterrupt):
            agents.send("shop-login", "hello")
    assert doing() == WORKING
    standin_terminal.while_typing = lambda: None

    ae("list")

    assert len(typed()) == 1
    assert agents.find("shop-login").held == []


@pytest.mark.timing
def test_two_senders_at_once_are_both_typed_once(launch, hear, typed):
    launch()
    hear("started")
    senders = [
        threading.Thread(target=agents.send, args=("shop-login", str(number)))
        for number in range(6)
    ]
    for sender in senders:
        sender.start()
    for sender in senders:
        sender.join()

    assert sorted(text[-1] for text in typed()) == list("012345")


def test_a_terminal_that_cannot_type_puts_the_message_on_the_ticket(
    ae, launch, tmp_path, monkeypatch
):
    terminal = LimitedTerminal()
    monkeypatch.setattr(terminals, "get", lambda name: terminal)
    store = MemoryStore("shop", ProjectSettings())
    ticket = store.new(tickets.Draft(title="Login")).id
    asked = []
    monkeypatch.setattr(tickets, "open_store", lambda *args: asked.append(args) or store)
    launch(terminal=terminal, ticket=ticket)

    result = ae("send", "shop-login", "hello", "--json")

    assert json.loads(result.stdout)["outcome"] == "on the ticket"
    assert store.show(ticket).comments[0].text == "[message from an unnamed sender] hello"
    assert asked == [("shop", ProjectSettings())]


def test_without_a_ticket_the_sender_is_told_what_to_do_by_hand(ae, launch, monkeypatch):
    terminal = LimitedTerminal()
    monkeypatch.setattr(terminals, "get", lambda name: terminal)
    launch(terminal=terminal)

    result = ae("send", "shop-login", "hello")

    assert result.exit_code == 1
    assert "Type it yourself." in result.stderr


# Finding and listing


def test_a_short_name_finds_the_agent(launch, monkeypatch):
    launch("shop-login")
    launch("shop-lead")
    assert agents.find("login").name == "shop-login"

    launch("cafe-login", project="cafe")
    with pytest.raises(AeError) as refusal:
        agents.find("login")
    assert "cafe-login" in refusal.value.next_step and "shop-login" in refusal.value.next_step

    monkeypatch.setenv("AE_AGENT", "shop-lead")
    assert agents.find("login").name == "shop-login"


def test_an_agent_nobody_knows_is_reported(ae):
    result = ae("send", "nobody", "hello", "--json")

    assert result.exit_code == 1
    assert "nobody" in json.loads(result.stdout)["error"]


def test_list_shows_everyone(ae, launch, hear, tmp_path):
    assert "No agents" in ae("list").stdout
    assert json.loads(ae("list", "--json").stdout) == {"agents": []}

    launch("shop-login", ticket="12", role="developer")
    launch("cafe-menu", project="cafe")
    hear("question")
    ae("send", "shop-login", "hello")

    lines = ae("list").stdout.splitlines()
    assert lines[0].split()[:2] == ["cafe-menu", STARTING]
    assert "shop-login" in lines[1] and NEEDS_YOU in lines[1] and "1 message held" in lines[1]
    shown = json.loads(ae("list", "--json").stdout)["agents"][1]
    since = shown.pop("since")
    assert since.endswith("Z") and since.startswith("20")
    assert shown == {
        "name": "shop-login",
        "project": "shop",
        "status": NEEDS_YOU,
        "tool": "standin",
        "terminal": "standin",
        "role": "developer",
        "ticket": "12",
        "folder": str(tmp_path / "shop-login"),
        "held": 1,
        "held_because": "needs the owner",
    }


def test_a_forgotten_agent_is_gone(ae, launch):
    launch()
    agents.forget("shop-login")
    agents.forget("shop-login")

    assert json.loads(ae("list", "--json").stdout) == {"agents": []}


# What the panel shows of an agent


def test_the_last_thing_said_is_kept_until_the_agent_is_tidied_up(launch, hear):
    launch()
    hear("finished", said="It's reviewed.\nMerge it?")
    agents.close("shop-login")
    assert agents.get("shop-login").said == "It's reviewed.\nMerge it?"

    agents.forget("shop-login")
    assert not agents.record_path("shop-login").exists()


@pytest.mark.skipif(sys.platform == "win32", reason="Windows goes by the folder's own rules")
def test_only_the_owners_account_can_read_what_was_said(launch, hear):
    launch()
    hear("finished", said="Merge it?")
    path = agents.record_path("shop-login")

    assert path.stat().st_mode & 0o077 == 0
    assert path.parent.stat().st_mode & 0o077 == 0


def test_a_turn_that_says_nothing_does_not_leave_the_words_of_an_older_one(launch, hear):
    launch()
    hear("finished", said="Merge it?")
    hear("asked")
    assert agents.get("shop-login").said == "Merge it?"
    hear("finished")
    assert agents.get("shop-login").said == ""


def test_of_a_long_answer_the_start_and_the_end_are_kept(launch, hear):
    launch()
    hear("finished", said="Start. " + "x" * 100_000 + " Merge it?")

    said = agents.get("shop-login").said
    assert said.startswith("Start. ") and said.endswith(" Merge it?")
    assert len(said) < 5000


def test_a_very_long_reason_is_cut(launch, hear):
    """It's in the record, which is written again at each report."""
    launch()
    hear("question", why="wants to run " + "x" * 100_000)

    assert len(agents.get("shop-login").why) < 1000


def test_an_agent_that_picks_up_its_conversation_still_has_its_last_words(launch, hear):
    launch()
    hear("started", session="talk-1")
    hear("finished", said="Merge it?")
    agents.close("shop-login")

    assert launch(resume=True).said == "Merge it?"
    agents.close("shop-login")
    assert launch().said == ""


def test_the_reason_for_a_question_goes_with_the_question(launch, hear):
    launch()
    hear("question", why="wants to run npm test")
    assert agents.get("shop-login").why == "wants to run npm test"
    hear("question")  # said once more, by an event that doesn't know why
    assert agents.get("shop-login").why == "wants to run npm test"
    hear("step over")
    assert agents.get("shop-login").why == ""


def test_the_reason_stays_while_another_part_goes_on(launch, hear):
    launch()
    hear("question", thread="helper", why="wants to run npm test")
    hear("step")
    assert agents.get("shop-login").why == "wants to run npm test"


def test_the_reason_for_an_answered_question_is_not_kept_if_it_is_heard_late(launch, hear):
    launch()
    asked = tick()
    hear("step over")
    hear("question", began=asked, why="wants to run npm test")

    assert (doing(), agents.get("shop-login").why) == (STARTING, "")


def test_the_reason_for_an_error_goes_when_it_works_again(launch, hear):
    launch()
    hear("failed")
    assert agents.get("shop-login").why == "had an error"
    hear("asked")
    assert agents.get("shop-login").why == ""


def test_it_is_known_whether_the_owner_has_gone_to_it_since_its_turn_ended(launch, hear):
    launch()
    hear("finished")
    assert not agents.get("shop-login").visited
    agents.focus("shop-login")
    assert agents.get("shop-login").visited
    hear("asked")
    hear("finished")
    assert not agents.get("shop-login").visited


def test_a_turn_that_ends_right_after_another_counts_as_new(launch, hear):
    """Such as when something it left running in the background ends."""
    launch()
    hear("finished")
    agents.focus("shop-login")
    hear("finished", said="It's built. Shall I send it?")

    assert not agents.get("shop-login").visited


def test_an_agent_that_brings_up_another_is_not_the_owner(launch, hear, monkeypatch):
    launch()
    hear("finished")
    monkeypatch.setenv("AE_AGENT", "shop-lead")
    agents.focus("shop-login")

    assert not agents.get("shop-login").visited


def test_a_record_from_before_an_upgrade_goes_on_working(launch, hear):
    launch()
    path = agents.record_path("shop-login")
    record = json.loads(path.read_text(encoding="utf-8"))
    for name in ("why", "said", "visited"):
        del record[name]
    path.write_text(json.dumps(record), encoding="utf-8")

    assert (agents.get("shop-login").said, agents.get("shop-login").visited) == ("", False)
    hear("finished", said="Merge it?")
    assert (doing(), agents.get("shop-login").said) == (DONE, "Merge it?")


# Waiting


@pytest.fixture
def quick(monkeypatch):
    monkeypatch.setattr(agents, "LOOK_EVERY", 0.01)
    monkeypatch.setattr(agents, "SETTLES_IN", 0.3)


@pytest.fixture
def room_for_a_late_event(quick, monkeypatch):
    """For an event that must come before a "done" settles, even on a busy machine."""
    monkeypatch.setattr(agents, "SETTLES_IN", 0.9)


@pytest.mark.parametrize(
    "events, wanted",
    [(["finished"], DONE), (["ended"], STOPPED), (["asked", "question"], NEEDS_YOU)],
    ids=[DONE, STOPPED, NEEDS_YOU],
)
def test_wait_returns_when_one_is_done_stopped_or_needs_the_owner(
    ae, launch, hear, quick, events, wanted
):
    launch("shop-busy")
    hear("asked", "shop-busy")
    launch()
    for event in events:
        hear(event)

    result = ae("wait", "shop-busy", "login", "--timeout", "5", "--json")

    assert result.exit_code == 0
    [agent] = json.loads(result.stdout)["agents"]
    assert (agent["name"], agent["status"]) == ("shop-login", wanted)


@pytest.mark.timing
def test_wait_sees_a_change_while_it_waits(ae, launch, hear, quick):
    launch()
    hear("asked")
    worker = threading.Timer(0.2, hear, ["question"])
    worker.start()

    assert ae("wait", "login", "--timeout", "5").stdout == "shop-login needs you.\n"
    worker.join()


@pytest.mark.parametrize("event", ["started", "asked"])
def test_wait_gives_up_after_the_timeout(ae, launch, hear, quick, event):
    launch()
    hear(event)

    result = ae("wait", "shop-login", "--timeout", "1")

    assert result.exit_code == 1
    assert "shop-login" in result.stderr and "1 second" in result.stderr


def test_wait_after_a_message_does_not_return_the_previous_done(ae, launch, hear, quick):
    launch()
    hear("asked")
    hear("finished")
    ae("send", "shop-login", "one more thing")

    assert ae("wait", "shop-login", "--timeout", "1").exit_code == 1


def test_wait_ignores_a_done_that_lasts_a_moment(ae, launch, hear, room_for_a_late_event):
    """A message typed as a turn ends starts the next one straight after it."""
    launch()
    hear("asked")
    hear("finished")
    worker = threading.Timer(0.1, hear, ["asked"])
    worker.start()

    assert ae("wait", "shop-login", "--timeout", "1").exit_code == 1
    worker.join()


def test_wait_ignores_a_done_from_while_a_message_was_typed(
    ae, launch, hear, quick, standin_terminal, monkeypatch
):
    """The turn that ends then is the one before the message."""
    # Only this moves the time on far enough, so a slow machine can't.
    monkeypatch.setattr(agents, "SETTLES_IN", 60)
    typing_took = [0]
    monkeypatch.setattr(agents, "tick", lambda: tick() + typing_took[0])
    launch()
    hear("asked")
    window = agents.find("shop-login").window
    run = standin_terminal.opened[window].launch.env["AE_RUN"]
    ended = []

    def while_typing():
        report = tools.Report(DONE, question=tools.NONE)
        ended.append(threading.Thread(target=agents.hear, args=("shop-login", run, report, tick())))
        ended[0].start()
        typing_took[0] = 61 * 10**9  # Longer than a "done" takes to settle.

    standin_terminal.while_typing = while_typing
    agents.send("shop-login", "hello")
    ended[0].join()
    assert doing() == DONE
    worker = threading.Timer(0.15, lambda: hear("asked", began=agents.tick()))
    worker.start()

    assert ae("wait", "shop-login", "--timeout", "1").exit_code == 1
    worker.join()


def test_wait_is_not_held_up_when_the_laptops_time_is_set_back(ae, launch, hear, quick, later):
    launch()
    hear("asked")
    hear("finished")
    later(-3600)

    assert ae("wait", "shop-login", "--timeout", "5").stdout == "shop-login is done.\n"


def test_wait_refuses_when_the_status_can_never_be_told(ae, launch, standin_tool):
    standin_tool.reports_allowed = False
    launch()

    result = ae("wait", "shop-login")

    assert result.exit_code == 1
    assert "can't tell" in result.stderr
