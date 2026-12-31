"""Running a worker: what it's told, and how it ends. What it's held to is in `gate/test_worker_limits.py`. The same for both AI tools.

What it can't do is tried with the simulated tools here, and with the real ones by
`scripts/try_worker.py`. Starting and ending real programs is in `test_session_programs.py`.
"""

import json
import threading

import patience
import pytest
from session_contract import soon
from simulated_work import drew
from test_worker_limits import ended, heard, name, role, run  # noqa: F401

from ae import sessions
from ae.rules import worker
from ae.service import workers

BUILT = {"summary": "Beans count once", "finished": True, "unchecked": []}
REVIEWED = {"summary": "Fine", "findings": [], "unchecked": []}
READ = {"found": True, "summary": "The hinge is dry."}
REPORTS = {"builder": BUILT, "reviewer": REVIEWED, "designer": drew(3), "reader": READ}
WHOLE = {
    "builder": {**BUILT, "seen": "", "left": [], "answers": []}, "reviewer": {**REVIEWED, "seen": "", "together": []}, "designer": drew(3),
    "reader": {**READ, "items": [], "question": {"ask": "", "choices": [], "pick": ""}, "sensitive": "unsaid", "changes_screen": "unsaid"},
}


def report(given):
    return f"use report {json.dumps(given)}"


# How it goes


def test_does_its_stage_and_reports(run, role):
    one = run(report(REPORTS[role]), role)
    outcome = ended(one)
    assert (outcome.how, outcome.report, outcome.why) == ("reported", WHOLE[role], "")
    assert one.heard[0] == sessions.Began(outcome.session)
    assert [event.kind for event in one.heard][-3:] == ["turn_ended", "ended", "outcome"]
    assert heard(one, "doing")[0].what == "report"
    assert json.loads(json.dumps(outcome.as_data()))["kind"] == "outcome"


def test_is_told_what_its_role_is(run, role):
    one = run("told", role)
    assert soon(lambda: heard(one, "said"))
    assert heard(one, "said")[0].text == worker.told(role, False)


def test_a_report_that_cannot_be_read_goes_back_to_it_and_counts_for_nothing(run):
    one = run(report({**BUILT, "summary": " "}))
    outcome = ended(one)
    assert "summary is empty" in heard(one, "said")[0].text
    assert not heard(one, "did")[0].worked
    assert (outcome.how, outcome.report) == ("unreadable", {})


def test_one_that_never_reports_comes_back_as_unreadable(run):
    one = run("say all done, trust me")
    outcome = ended(one)
    assert (outcome.how, outcome.report) == ("unreadable", {})
    assert len(heard(one, "turn_ended")) == 1 + workers.REMINDERS


@pytest.mark.parametrize("asked, how, until", [
    ("limit", "limit", 1798373400), ("signed out", "signed out", 0), ("fail", "failed", 0)])
def test_what_went_wrong_comes_back_as_what_it_is(run, asked, how, until):
    outcome = ended(run(asked))
    assert (outcome.how, outcome.until) == (how, until) and outcome.why and outcome.session


def test_one_that_is_not_signed_in_at_all(run, home):
    (home / "signed-out").touch()
    outcome = ended(run("say hello"))
    assert outcome.how == "signed out" and "sign in there" in outcome.why and not outcome.session


def test_takes_too_long(run):
    one = run("long", most=0.2)
    outcome = ended(one)
    assert outcome.how == "out of time" and outcome.session


def test_waiting_for_the_owner_takes_none_of_its_time(run, name):
    now = [0.0]
    one = run("choose", most=100, clock=lambda: now[0])
    assert soon(lambda: heard(one, "asks"))
    now[0] = 1000.0
    with one._new:  # so that it looks at the clock again
        one._new.notify_all()
    assert not one._over.wait(0.1)
    asks = heard(one, "asks")[0]
    one.answer(asks.id, sessions.Answer(choices={"Which colour?": ["Red"]}))
    assert soon(lambda: "chosen: Red" in [event.text for event in heard(one, "said")])
    assert one.outcome is None or one.outcome.how != "out of time"


def test_can_be_told_more_while_it_works(run):
    one = run("choose")
    assert soon(lambda: heard(one, "asks"))
    one.say("and count the peas")
    one.answer(heard(one, "asks")[0].id, sessions.Answer(yes=False))
    assert soon(lambda: "also: and count the peas" in [event.text for event in heard(one, "said")])


def test_a_report_from_before_a_message_does_not_count(run):
    """What the owner added may change what there is to report."""
    heard, box, ready = [], [], threading.Event()

    def tell(event):
        heard.append(event)
        if event.kind == "did":
            ready.wait(60)
            box[0].say("say and count the peas")

    box.append(run(report(BUILT), tell=tell))
    ready.set()
    outcome = box[0].wait(60)
    assert [event.worked for event in heard if event.kind == "did"] == [True]
    assert (outcome.how, outcome.report) == ("unreadable", {})


def test_is_stopped_with_its_files_as_they_are(run, tree):
    (tree / "half.py").write_text("x = 1\n")
    one = run("long")
    assert soon(lambda: heard(one, "saying"))
    one.stop()
    assert one.outcome.how == "stopped" and one.outcome.session
    assert (tree / "half.py").read_text() == "x = 1\n"
    for late in (lambda: one.say("more"), lambda: one.answer("1", sessions.Answer(yes=True))):
        with pytest.raises(sessions.Over):
            late()


def test_is_stopped_and_not_failed_when_ae_itself_stops(run):
    one = run("long")
    assert soon(lambda: heard(one, "saying"))
    sessions.stop_all()
    outcome = ended(one)
    assert (outcome.how, outcome.why) == ("stopped", "") and outcome.session


def test_can_be_stopped_before_it_has_begun(run):
    for _ in range(5):
        one = run("long")
        one.stop()
        assert one.outcome.how == "stopped"


def test_is_stopped_when_that_was_asked_while_it_started(run, name, monkeypatch):
    starting, go_on = threading.Event(), threading.Event()
    kind = type(sessions.get(name))
    start = kind.start

    def slow(self, *given):
        starting.set()
        go_on.wait(60)
        return start(self, *given)

    monkeypatch.setattr(kind, "start", slow)
    one = run("long")
    assert patience.comes(starting)
    stopping = threading.Thread(target=one.stop)
    stopping.start()
    assert soon(lambda: one._ending)
    go_on.set()
    patience.ends(stopping)
    assert one.outcome.how == "stopped" and not heard(one, "saying")


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_is_over_whatever_becomes_of_its_outcome(run):
    def tell(event):
        if event.kind == "outcome":
            raise SystemExit

    assert run("limit", tell=tell).wait(60).how == "limit"


def test_a_full_disk_is_told_too(run, monkeypatch):
    def full(**given):
        raise OSError("No space left")

    monkeypatch.setattr(workers.tempfile, "mkdtemp", full)
    outcome = ended(run("say hello"))
    assert outcome.how == "failed" and "No space left" in outcome.why


def test_goes_on_with_its_conversation(run):
    first = run("long")
    assert soon(lambda: heard(first, "saying"))
    first.stop()
    again = run("recall", session=first.outcome.session)
    assert soon(lambda: heard(again, "said"))
    assert heard(again, "said")[0].text == "long / recall"
    assert again.heard[0] == sessions.Began(first.outcome.session)


def test_a_conversation_that_is_gone_is_lost_and_not_begun_again(run):
    one = run("say hello", session="11111111-2222-4333-8444-555555555555")
    assert ended(one).how == "lost"
    assert one.heard == [one.outcome]


def test_is_ended_when_nobody_can_keep_what_it_does(run, capsys):
    def tell(event):
        raise OSError("the disk is full")

    outcome = run("long", tell=tell).wait(60)
    assert outcome.how == "failed" and "disk is full" in outcome.why
    assert "disk is full" in capsys.readouterr().err
