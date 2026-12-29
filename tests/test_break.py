"""`ae break`: a fresh lead takes over from the last one, while the work goes on."""

import io
import json
import os
import time

import pytest

from ae import agents, briefing, owner, settings, tools
from ae.commands import terminals
from ae.errors import AeError
from ae.settings import ProjectSettings, Settings, handover_path, save_project, save_settings
from ae.status import DONE, STOPPED

pytestmark = pytest.mark.old

DOWN, ENTER = "\x1b[B", "\r"
LEAD = "shop-lead"


@pytest.fixture
def terminal(standin_tool, standin_terminal):
    save_settings(Settings("standin", "standin"))
    return standin_terminal


@pytest.fixture
def lead(ae, repo, terminal, owner_types, monkeypatch):
    """The lead of shop, which has ended its first turn, with the owner at a terminal."""
    save_project("shop", ProjectSettings(local_main="main", install_dependencies=False))
    monkeypatch.chdir(repo)
    # The stand-in says nothing by itself, so there's nothing to wait for.
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)
    assert ae("start").exit_code == 0
    first_turn()
    return agents.get(LEAD)


@pytest.fixture
def handed_over(lead):
    """It has written its handover, in a turn that has ended."""
    hear("typed")
    write_handover()
    hear("finished")
    return lead


def hear(event, name=LEAD, **said):
    agent = agents.get(name)
    report = tools.get(agent.tool).report(event, said)
    agents.hear(name, agent.run, report, agents.tick())


def first_turn(session="talk-1"):
    hear("started", session=session)
    hear("asked")
    hear("finished")


def write_handover(text="We were on refunds.", ahead=0):
    """`ahead` is by how many seconds the file's clock is before Python's."""
    path = handover_path("shop")
    path.parent.mkdir(parents=True, exist_ok=True)
    last = path.stat().st_mtime if path.exists() else 0
    path.write_text(text, encoding="utf-8")
    now = time.time() + ahead
    if abs(now - last) < 1:  # a real one takes longer, and a file's time can move in steps
        now = last + 1
    os.utime(path, (now, now))


def told(terminal, name=LEAD):
    (opening,) = [one for one in terminal.opened.values() if one.agent == name]
    return opening.launch.command


def typed(terminal, name=LEAD):
    agents.refresh(agents.get(name))
    return terminal.typed[agents.get(name).window]


# Changing leads


def test_a_fresh_lead_takes_over_and_the_work_goes_on(ae, handed_over, terminal):
    ae("open", "fix-login")
    developer = agents.get("shop-fix-login")

    result = ae("break")

    assert result.exit_code == 0, result.stderr
    assert "Closed the last lead of shop." in result.stdout
    assert "Opened shop-lead" in result.stdout and "waits for you" in result.stdout
    now = agents.get(LEAD)
    assert now.run != handed_over.run
    assert terminal.focused == now.window
    command = told(terminal)
    assert "--resume" not in command
    assert str(handover_path("shop")) in command[-1] and "read it first" in command[-1]
    assert "go by the tickets" not in command[-1]
    assert agents.get("shop-fix-login") == developer
    assert len(terminal.opened) == 2


def test_a_terminal_that_is_not_ready_does_not_cost_the_last_lead(
    ae, handed_over, terminal, monkeypatch
):
    def fail():
        raise AeError("The terminal is broken.", "Mend it.")

    monkeypatch.setattr(terminal, "get_ready", fail)

    result = ae("break")

    assert result.exit_code == 1 and "The terminal is broken." in result.stderr
    assert agents.get(LEAD).status == DONE and len(terminal.opened) == 1


def test_from_anywhere_with_the_projects_name(ae, handed_over, home, monkeypatch):
    monkeypatch.chdir(home)

    assert ae("break", "shop").exit_code == 0

    assert agents.get(LEAD).run != handed_over.run


@pytest.mark.parametrize("who", ["an agent", "no terminal"])
def test_only_the_owner_can(ae, handed_over, monkeypatch, who):
    # Some AI tools give an agent a real terminal, so that isn't enough.
    streams = () if who == "an agent" else (io.StringIO(),)
    monkeypatch.setattr(owner, "can_be_asked", lambda: owner.is_here(*streams))
    if who == "an agent":
        monkeypatch.setenv("AE_AGENT", LEAD)

    result = ae("break")

    assert result.exit_code == 1
    assert "Only the owner" in result.stderr
    assert agents.get(LEAD).run == handed_over.run


def refused(ae, terminal):
    """It says why, and the lead is as it was."""
    before = agents.get(LEAD)
    result = ae("break")
    assert result.exit_code == 1
    now = agents.get(LEAD)
    assert (now.run, now.doing, now.waits_for_owner) == (
        *(before.run, before.doing, before.waits_for_owner),
    )
    assert len(terminal.opened) == 1
    return result.stderr


@pytest.mark.parametrize("empty", [True, False])
def test_not_without_a_handover(ae, lead, terminal, empty):
    if empty:
        write_handover("")

    said = refused(ae, terminal)

    assert "hasn't written a handover" in said
    assert 'Say "break" to it' in said and str(handover_path("shop")) in said


@pytest.mark.parametrize("began", ["typed", "asked"])
def test_not_with_one_from_before_its_last_turn(ae, handed_over, terminal, began):
    """Also when that was only its own work reporting back."""
    hear(began)
    hear("finished")

    said = refused(ae, terminal)

    assert "came in after shop-lead wrote its handover" in said and 'Say "break" to it' in said


@pytest.mark.parametrize("ahead", [-3600, -0.01, 0.01, 3600])
def test_it_does_not_go_by_the_time_of_the_file(ae, lead, terminal, ahead):
    """On Windows Python's clock can be 16 ms behind a file's, and a server's is its own."""
    hear("typed")
    write_handover(ahead=ahead)
    hear("finished")
    assert agents.handed_over_last(agents.get(LEAD))
    hear("typed")
    hear("finished")
    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)

    hear("typed")
    write_handover("We were on refunds. They lean towards 500.", ahead=ahead)
    hear("finished")
    assert ae("break").exit_code == 0


def test_a_turn_that_was_cut_off_counts_too(ae, handed_over, terminal):
    hear("typed")
    hear("interrupted")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


@pytest.mark.parametrize("end", ["finished", "interrupted", "ended"])
def test_what_it_does_by_itself_afterwards_leaves_it_as_it_was(ae, handed_over, end):
    """Such as when a hook of the owner's sends it on: the turn then ends twice."""
    hear("step")
    hear("step over")
    hear(end)

    assert ae("break").exit_code == 0


def test_a_turn_that_ends_while_a_helper_works_counts_too(ae, lead, terminal):
    """Seen in the real one: it's only done once the helper is, a few turns later."""
    hear("typed")
    write_handover()
    hear("helper at work")
    hear("typed")  # "Make it 500 instead"
    hear("helper at work")
    hear("asked")
    hear("finished")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_what_came_in_after_it_was_written_counts_in_the_same_turn_too(ae, lead, terminal):
    hear("typed")
    write_handover()
    hear("typed")
    hear("finished")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


@pytest.mark.parametrize("who", ["the fresh lead", "the owner"])
def test_a_file_that_was_changed_earlier_does_not_have_what_came_in(ae, took_over, terminal, who):
    if who == "the fresh lead":  # while it takes over
        write_handover("We were on refunds, I read.")
        hear("typed")
    else:
        hear("typed")
        hear("finished")
        write_handover("We were on refunds and emails.")
        hear("typed")
    assert len(typed(terminal)) == 1  # the message that was held
    hear("finished")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_a_message_counts_even_if_it_closes_before_taking_it_in(ae, handed_over):
    agents.send(LEAD, "12 is ready")
    ae("close", "lead")

    result = ae("break")

    assert result.exit_code == 1 and "came in after shop-lead wrote its handover" in result.stderr


def test_one_from_before_a_lead_ae_could_not_see_stays_old(
    ae, handed_over, terminal, standin_tool, owner_types
):
    for sees in (False, True):
        ae("close", "lead")
        standin_tool.reports_allowed = sees
        owner_types(DOWN, ENTER)
        ae("start")
    assert "go by the tickets" in told(terminal)[-1]
    first_turn("talk-3")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_an_old_one_stays_old_for_the_lead_after_that(ae, handed_over, terminal, owner_types):
    hear("typed")
    hear("finished")
    ae("close", "lead")
    owner_types(DOWN, ENTER)
    ae("start")
    first_turn("talk-2")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_what_is_typed_while_it_writes_the_handover_is_not_in_it(ae, lead, terminal):
    """The real one says so at once, and takes it in when the step ends."""
    hear("typed")
    hear("step")
    hear("typed")  # "Make it 500 instead"
    write_handover()
    hear("step over")
    hear("finished")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


@pytest.mark.parametrize("ends", [["step", "step over"], ["finished"], ["helper at work"]])
def test_a_break_that_was_typed_during_a_turn_is_enough(ae, lead, ends):
    hear("typed")
    hear("typed")  # "break"
    for end in ends:
        hear(end)
    hear("step")
    write_handover()
    hear("step over")
    hear("finished")

    assert ae("break").exit_code == 0


@pytest.mark.parametrize("before", ["finished", "helper at work", "interrupted", "failed"])
def test_a_break_after_a_turn_is_enough(ae, lead, before):
    hear("typed")
    hear(before)
    hear("typed")  # "break"
    hear("step")
    write_handover()
    hear("step over")
    hear("finished")

    assert ae("break").exit_code == 0


def test_an_answer_to_a_question_counts(ae, handed_over, terminal):
    hear("answered")
    hear("finished")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_the_first_answer_to_a_fresh_lead_counts(ae, handed_over, terminal):
    assert ae("break").exit_code == 0
    first_turn("talk-2")
    hear("typed")
    hear("finished")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_what_a_removed_task_of_that_name_left_does_not_count(home, terminal):
    write_handover()
    tool, start = tools.get("standin"), tools.Start(LEAD, home / "gone")
    project = home / "Projects" / "shop"
    agents.launch(tool, start, project, terminal, "developer")
    first_turn()
    agents.close(LEAD)

    agents.launch(tool, tools.Start(LEAD, project), project, terminal, "lead")

    assert not agents.handed_over_last(agents.get(LEAD))


def test_one_written_again_as_long_as_before_is_a_new_one(ae, handed_over):
    hear("typed")
    write_handover("We were on refundz.")
    hear("finished")

    assert ae("break").exit_code == 0


def test_after_an_error_there_is_a_way_on(ae, lead, terminal):
    """Such as a limit that has been reached, where it can't answer any more."""
    hear("typed")
    write_handover()
    hear("failed")

    said = refused(ae, terminal)

    assert "error" in said and "asking" not in said
    assert said.index("ae close shop-lead") < said.index("ae break shop")
    ae("close", "lead")
    assert ae("break").exit_code == 0


def test_one_from_before_ae_knew_of_a_lead_is_older(ae, repo, terminal, owner_types, monkeypatch):
    """Such as when only the settings were copied to a new laptop."""
    save_project("shop", ProjectSettings(local_main="main", install_dependencies=False))
    monkeypatch.chdir(repo)
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)
    write_handover()
    os.utime(handover_path("shop"), (10**9, 10**9))
    ae("start")
    assert "go by the tickets" in told(terminal)[-1]
    first_turn()
    hear("typed")
    hear("finished")

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_one_brought_up_to_date_will_do(ae, handed_over):
    hear("typed")
    write_handover("We were on refunds. They lean towards 500.")
    hear("finished")

    assert ae("break").exit_code == 0


@pytest.mark.parametrize(
    "events, why, next_step",
    [
        (["typed"], "in the middle of something", "Wait"),
        (["typed", "question"], "asking you something", "ae focus shop-lead"),
    ],
)
def test_not_in_the_middle_of_a_turn(ae, handed_over, terminal, events, why, next_step):
    for event in events:
        hear(event)

    said = refused(ae, terminal)

    assert why in said and next_step in said


def test_when_ae_cannot_tell_it_says_how_to_do_it_by_hand(
    ae, handed_over, terminal, standin_tool, owner_types
):
    ae("close", "lead")
    standin_tool.reports_allowed = False
    owner_types(DOWN, ENTER)
    ae("start")

    said = refused(ae, terminal)

    assert "can't tell" in said
    assert said.index("break") < said.index("ae close shop-lead") < said.index("ae start shop")


@pytest.mark.parametrize("last", [["typed"], ["typed", "question"]])
def test_one_that_was_opened_before_an_update_is_changed_by_hand(ae, handed_over, terminal, last):
    """ae heard that, and then nothing more. So waiting until it's done would be for ever."""
    for event in last:
        hear(event)
    with agents.changing(LEAD) as lead:
        lead.hooks = str(handover_path("gone"))

    said = refused(ae, terminal)

    assert "was updated" in said and "Wait" not in said
    assert said.index("break") < said.index("ae close shop-lead") < said.index("ae start shop")


def test_a_project_without_a_lead(ae, repo, terminal, owner_types, monkeypatch):
    save_project("shop", ProjectSettings(local_main="main"))
    monkeypatch.chdir(repo)

    result = ae("break")

    assert result.exit_code == 1 and "ae start shop" in result.stderr


def test_nothing_is_typed_to_it_while_it_closes(ae, handed_over, terminal, monkeypatch):
    """It would start a turn that nobody sees the end of, and the message would be lost."""
    window, really_close = handed_over.window, terminal.close

    def close(which):
        agents.send(LEAD, "12 is ready")
        assert terminal.typed[window] == []
        really_close(which)

    monkeypatch.setattr(terminal, "close", close)

    assert ae("break").exit_code == 0
    assert len(agents.get(LEAD).held) == 1


def test_one_that_cannot_be_closed_goes_on_as_it_was(ae, handed_over, terminal, monkeypatch):
    def fail(window):
        raise AeError("It's still running.")

    monkeypatch.setattr(terminal, "close", fail)

    assert "still running" in refused(ae, terminal)
    agents.send(LEAD, "12 is ready")
    assert len(typed(terminal)) == 1


def test_if_the_fresh_one_cannot_be_opened_the_same_command_carries_on(
    ae, handed_over, terminal, monkeypatch
):
    def fail(opening):
        raise AeError("No room.", "Make some.")

    with monkeypatch.context() as broken:
        broken.setattr(terminal, "open", fail)
        result = ae("break")
    assert result.exit_code == 1
    assert "No room." in result.stderr and "ae break shop" in result.stderr
    assert agents.get(LEAD).status == STOPPED
    assert not agents.get(LEAD).waits_for_owner  # if the owner goes on with it instead

    result = ae("break")

    assert result.exit_code == 0, result.stderr
    assert "read it first" in told(terminal)[-1]


def test_a_stopped_one_without_a_handover_is_opened_another_way(ae, lead):
    ae("close", "lead")

    result = ae("break")

    assert result.exit_code == 1
    assert "ae start shop" in result.stderr and "Say" not in result.stderr


# Messages meanwhile


@pytest.fixture
def took_over(ae, handed_over, terminal):
    """A fresh lead that has played the handover back. A message came in between the two."""
    agents.close(LEAD)
    agents.send(LEAD, "12 is ready")
    assert ae("break").exit_code == 0
    first_turn("talk-2")
    return agents.get(LEAD)


def test_messages_wait_until_the_owner_has_answered(ae, took_over, terminal):
    assert took_over.doing == DONE
    assert typed(terminal) == []

    sent = ae("send", "lead", "15 is ready")
    assert "Held for shop-lead, which is waiting for the owner's answer first." in sent.stdout
    assert "2 messages held: it is waiting for the owner's answer first" in ae("list").stdout
    assert json.loads(ae("list", "--json").stdout)["agents"][0]["held"] == 2

    hear("asked")  # such as when a command it left running has ended
    hear("finished")
    assert typed(terminal) == []

    hear("typed")
    texts = [text.partition("] ")[2] for text in typed(terminal)]
    assert texts == ["12 is ready", "15 is ready"]


def test_an_answer_while_it_is_still_summing_up_counts(ae, handed_over, terminal):
    ae("break")
    hear("started", session="talk-2")
    hear("asked")
    agents.send(LEAD, "12 is ready")
    assert typed(terminal) == []

    hear("typed")

    assert len(typed(terminal)) == 1


def test_the_first_message_is_not_the_owners(ae, handed_over, terminal):
    """It comes in the same way as what they type."""
    ae("break")
    agents.send(LEAD, "12 is ready")
    hear("started", session="talk-2")
    hear("typed")
    hear("finished")

    assert typed(terminal) == []


@pytest.mark.parametrize("then", ["break", "a new conversation", "carry on"])
def test_nothing_is_lost_if_it_is_closed_before_they_answer(
    ae, took_over, terminal, owner_types, then
):
    ae("close", "lead")
    if then == "break":
        result = ae("break")
    else:
        owner_types(*([ENTER] if then == "carry on" else [DOWN, ENTER]))
        result = ae("start")
    assert result.exit_code == 0, result.stderr
    first_turn("talk-3")

    # It only read the handover, which is still as good as it was.
    assert ("read it first" in told(terminal)[-1]) == (then != "carry on")
    assert "go by the tickets" not in told(terminal)[-1]
    assert typed(terminal) == []
    hear("typed")
    assert len(typed(terminal)) == 1


# Without the command


def test_a_new_conversation_from_ae_start_takes_over_too(ae, handed_over, terminal, owner_types):
    ae("close", "lead")
    owner_types(DOWN, ENTER)

    ae("start")

    assert "read it first" in told(terminal)[-1]
    assert agents.get(LEAD).waits_for_owner


def test_one_that_goes_on_needs_no_handover(ae, handed_over, terminal, owner_types):
    ae("close", "lead")
    owner_types(ENTER)

    ae("start")

    assert "--resume" in told(terminal)
    assert told(terminal)[-1] == briefing.first_message(tools.get("standin"), "shop", "lead")
    assert not agents.get(LEAD).waits_for_owner


@pytest.mark.parametrize("last", ["finished", "closed in the middle", "its window went"])
def test_an_older_handover_is_said_to_be_one(ae, handed_over, terminal, owner_types, last):
    hear("typed")
    if last == "finished":
        hear("finished")
    if last == "its window went":
        terminal.opened.clear()
    else:
        ae("close", "lead")
    owner_types(DOWN, ENTER)

    ae("start")

    assert "go by the tickets" in told(terminal)[-1]


def test_one_from_a_conversation_that_went_on_later_is_older(
    ae, handed_over, terminal, owner_types
):
    ae("close", "lead")
    owner_types(ENTER)
    ae("start")
    first_turn()

    assert "came in after shop-lead wrote its handover" in refused(ae, terminal)


def test_a_lead_told_what_to_start_with_has_its_answer(ae, handed_over, terminal):
    agents.close(LEAD)
    agents.send(LEAD, "12 is ready")
    terminals.open_lead("shop", lambda line: None, "Mend the door", pick_up=False)
    first_turn("talk-2")

    assert "read it first" in told(terminal)[-1]
    assert told(terminal)[-1].endswith("Mend the door")
    assert len(typed(terminal)) == 1


def test_it_may_write_its_handover_and_only_a_lead_may(ae, lead, standin_tool, monkeypatch):
    begun, launch = {}, standin_tool._launch

    def remember(start, extra):
        begun[start.name] = start.may_write
        return launch(start, extra)

    monkeypatch.setattr(standin_tool, "_launch", remember)
    agents.close(LEAD)
    write_handover()
    ae("break")
    ae("open", "fix-login")

    assert begun == {LEAD: handover_path("shop"), "shop-fix-login": None}


def test_a_handover_is_never_another_projects_file():
    names = ("shop", "shop.handover", "shop.handover.txt")
    kinds = (settings.project_path, settings.project_notes_path, handover_path)
    places = [kind(name) for name in names for kind in kinds]

    assert len(set(places)) == len(places)
