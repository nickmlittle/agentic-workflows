"""How long everything took: that it's kept, that it can't hurt the work, and that it answers what the owner asks."""

import csv
import datetime
import shutil
import sqlite3
import sys
import threading
import time

import patience
import pytest
from simulated_work import Bench
from outside import commit, github, programs, ran  # noqa: F401
from test_service_work import AGENTS, AGREED, World, propose

from ae import owner, service, sessions, settings
from ae.errors import AeError
from ae.rules import commands
from ae.service import checks, merging, schema, times, work
from ae.service import store as stores
from ae.service.store import Store

pytestmark = pytest.mark.usefixtures("asks_first")

DAY = datetime.datetime(2027, 3, 1)


@pytest.fixture
def path(home):
    return home / ".local" / "share" / "ae" / "service" / "ae.db"


class Clock:
    """The time of day, as `9:15` or `9:15:30`."""

    def __init__(self):
        self.now = DAY

    def __call__(self):
        return f"{self.now:%Y-%m-%dT%H:%M:%S}.000Z"

    def at(self, text):
        hours, minutes, seconds = [int(part) for part in f"{text}:0".split(":")[:3]]
        self.now = DAY + datetime.timedelta(hours=hours, minutes=minutes, seconds=seconds)


@pytest.fixture
def clock(monkeypatch):
    clock = Clock()
    monkeypatch.setattr(stores, "_now", clock)
    monkeypatch.setattr(work, "_now", clock)
    return clock


@pytest.fixture
def store(path, clock):
    store = Store(path)
    store._db.execute("PRAGMA synchronous = OFF")
    yield store
    store.close()


def table(path, tmp_path):
    """As someone would read it with another tool: from the file, and nothing else."""
    times.take_out(path, tmp_path / "times.csv")
    with open(tmp_path / "times.csv", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def of(rows, kind, **more):
    return [one for one in rows if one["kind"] == kind and all(one[name] == value for name, value in more.items())]


# What the owner will ask of it. Each answer comes from the table alone.


def span(one):
    began, ended = (datetime.datetime.strptime(one[name], "%Y-%m-%dT%H:%M:%S.%fZ") for name in ("began", "ended"))
    return began, ended


def minutes(rows):
    """Work done: two at once count twice."""
    return sum(float(one["seconds"]) for one in rows) / 60


def passed(rows, without=()):
    """Time passed: two at once count once. `without` is what else was going on then."""
    moments = sorted({moment for one in (*rows, *without) for moment in span(one)})
    def on(some, begin, end):
        return any(one[0] <= begin and end <= one[1] for one in map(span, some))
    return sum((end - begin).total_seconds() for begin, end in zip(moments, moments[1:])
               if on(rows, begin, end) and not on(without, begin, end)) / 60


def at_once(one, other):
    return max(0, (min(span(one)[1], span(other)[1]) - max(span(one)[0], span(other)[0])).total_seconds()) / 60


@pytest.fixture
def a_day(store, clock, path, tmp_path):
    """Two pieces of work. The times are made up, and as they'd be kept."""
    chat = store.make_project("Garden")["conversation"]["id"]
    ae = store.begins("ae")
    clock.at("9:00")
    one = store.ask_about(gate := propose(store, chat)["id"], "work")
    two = store.ask_about(shed := propose(store, chat, ticket="15", title="The shed")["id"], "work")
    clock.at("9:10")
    for asked in (one, two):
        store.answer(asked["id"], ["yes"])
    waits = store.begins("wait", "other work", task=shed)
    setup = store.begins("setup", task=gate)
    clock.at("9:12")
    store.over(setup, "finished")
    store.placed(gate, "/garden-14", "14-gate", World().sha)

    def begins(attempt):
        talk = store.begin_session(store.talk_of(attempt["id"])["id"], attempt["tool"])["id"]
        store.record(talk, {"kind": "began", "session": f"of {attempt['id']}"})
        store.record(talk, {"kind": "turn_began"})
        return talk

    def ends(talk, model, effort, tokens, steps, until):
        for number, (begin, end, command) in enumerate(steps):
            clock.at(begin)
            store.record(talk, {"kind": "doing", "id": str(number), "what": "run", "about": command})
            clock.at(end)
            store.record(talk, {"kind": "did", "id": str(number), "worked": True, "output": "secret words"})
        clock.at(until)
        store.record(talk, {"kind": "used", "tokens_in": tokens, "tokens_out": 10, "tokens_cached": 5, "model": model,
                            "effort": effort, "limits": [{"hours": 5, "used": 0.4, "until": 1.0}]})
        store.record(talk, {"kind": "turn_ended", "how": "finished"})
        store.record(talk, {"kind": "ended"})

    building = store.start(gate, World().sha)
    ends(begins(building), "big-5", "high", 1000,
          [("9:20", "9:26", "make check"), ("9:30", "9:31", "cat gate.py && make check")], "9:42")
    store.ended(building["id"], "finished", said="Done.")
    world = World(finds=())
    world.sha = f"{1:040x}"
    for _ in range(2):
        world.step(store, gate)  # it looks, and then the checks
    checked = store.begins("checks", task=gate)
    clock.at("9:47")
    store.over(checked, "passed")
    world.go(store, gate, until="first review")
    reading = store.start(gate, world.sha)
    reader, beside = begins(reading), store.begins("checks", task=gate)
    clock.at("9:52")
    store.over(beside, "passed")
    ends(reader, "wise-2", "medium", 300, [], "9:57")
    world.reviewed[reading["id"]] = []
    store.ended(reading["id"], "finished", said="Fine.")
    world.go(store, gate, until="done")
    world.step(store, gate)  # it asks for the merge
    clock.at("10:27")
    world.step(store, gate)
    push = store.begins("push", task=gate)
    clock.at("10:28")
    store.over(push, "finished")
    github = store.begins("github", task=gate)
    clock.at("10:36")
    store.over(github, "finished")
    world.go(store, gate)
    store.over(waits, "finished")
    clock.at("11:00")
    store.over(ae, "finished")
    return table(path, tmp_path)


def test_where_did_the_time_of_this_piece_of_work_go(a_day):
    (whole,) = of(a_day, "work", ticket="14")
    mine = [one for one in a_day if one["ticket"] == "14"]
    asked, agents, tests, setup, github = (
        of(mine, kind) for kind in ("question", "turn", "checks", "setup", "github"))
    push = of(mine, "push")
    parts = [passed(asked), passed(setup), passed(agents), passed(tests, agents), passed(push), passed(github)]
    assert parts == [40, 2, 40, 5, 1, 8]
    assert sum(parts) == float(whole["seconds"]) / 60 == 96


def test_how_much_was_tests_agents_waiting_for_me_and_waiting_for_github(a_day):
    own, theirs = of(a_day, "checks"), of(a_day, "step", what="tests")
    assert (minutes(own), minutes(theirs)) == (10, 6)
    assert minutes(of(a_day, "turn", agent="builder")) == 30 and minutes(of(a_day, "turn", agent="reviewer")) == 10
    assert minutes(of(a_day, "question", ticket="14", what="work")) == 10
    assert minutes(of(a_day, "question", what="merge")) == 30
    assert minutes(of(a_day, "github")) == 8


def test_what_ran_at_once_and_what_could_have(a_day):
    (reading,) = of(a_day, "turn", agent="reviewer")
    beside = [one for one in of(a_day, "checks") if at_once(one, reading)]
    assert [at_once(one, reading) for one in beside] == [5]
    together = [reading, *beside]
    assert (minutes(together), passed(together)) == (15, 10)  # so five minutes were saved
    # The other work did nothing but wait for this one.
    (waited,) = of(a_day, "wait")
    assert (waited["ticket"], waited["what"], minutes([waited])) == ("15", "other work", 86)
    agents = of(a_day, "turn", ticket="14")
    assert sum(at_once(waited, one) for one in agents) == 40


def test_which_model_and_effort_took_how_long_and_used_how_much(a_day):
    turns = {(one["model"], one["effort"]): one for one in of(a_day, "turn")}
    used = {name: (minutes([one]), int(one["tokens_in"]), int(one["tokens_cached"]), int(one["tokens_out"]))
            for name, one in turns.items()}
    assert used == {("big-5", "high"): (30, 1000, 5, 10), ("wise-2", "medium"): (10, 300, 5, 10)}
    # A try says it too, though ae had left the reviewer's to the tool.
    assert [(one["stage"], one["agent"], one["tool"], one["model"], one["effort"]) for one in of(a_day, "try")][:2] == [
        ("build", "builder", "claude", "big-5", "high"), ("first review", "reviewer", "codex", "wise-2", "medium")]
    assert {one["allowance"] for one in turns.values()} == {"5h 40%"}


def test_a_test_run_is_only_called_that_if_it_is_sure(a_day):
    assert [(one["what"], one["seconds"], one["how"]) for one in of(a_day, "step")] == [
        ("tests", "360.0", "done"), ("run", "60.0", "done")]


def test_nothing_anyone_wrote_is_in_it(a_day):
    everything = " ".join(value for one in a_day for value in one.values())
    for words in ("secret", "make check", "gate.py", "The gate", "shuts"):
        assert words not in everything


def test_everything_says_what_it_is_a_part_of(a_day):
    ids = {one["id"]: one for one in a_day}
    assert len(ids) == len(a_day)
    (step, *_) = of(a_day, "step")
    chain = [step["kind"]]
    while step["inside"]:
        step = ids[step["inside"]]
        chain.append(step["kind"])
    assert chain == ["step", "session", "try", "stage", "work"]


@pytest.mark.parametrize("command, agreed, sure", [
    ("make check", "make check", True), ("make check ", "make check", True),
    ("uv run pytest tests/test_gate.py -q", "make check", True), ("npm run test:unit", "", True), ("go test ./shop", "", True),
    ("a.sh && uv run pytest", "a.sh && uv run pytest", True), ("npm run lint", "npm run lint", True),
    ("npm run lint", "npm test", False), ("mypy src", "pytest", False), ("cat tests.txt", "pytest", False),
    ("pytest; rm -r x", "pytest", False), ("grep 'it", "pytest", False), ("", "", False), ("ls", "", False),
])
def test_which_commands_surely_run_the_tests(command, agreed, sure):
    assert commands.runs_tests(command, agreed) is sure


# With the engine.


@pytest.fixture
def bench(path, repo, commit, programs, ran):  # noqa: F811
    bench = Bench(path, repo, commit)
    yield bench
    bench.close()


@pytest.mark.git
def test_every_part_of_work_on_the_laptop_is_kept(bench, path, tmp_path):
    bench.propose(setup="make ready")
    bench.goes_all_the_way()
    rows = table(path, tmp_path)
    counted = {kind: len(of(rows, kind)) for kind in ("worktree", "setup", "copy", "turn", "merge", "tidy", "fetch")}
    assert counted == {"worktree": 1, "setup": 1, "copy": 2, "turn": 4, "merge": 1, "tidy": 1, "fetch": 0}
    ran = [one for one in bench.work.evidence if one["kind"] == "checks"]
    assert len(of(rows, "checks", how="passed")) == len(ran) > 1
    assert {one["how"] for one in rows} <= {"finished", "passed", "done", "skipped", "answered", "ended"}
    assert all(one["ended"] and one["seconds"] for one in rows)
    assert {one["stage"] for one in of(rows, "merge")} == {"done"}


@pytest.mark.git
def test_every_part_of_a_merge_on_github_is_kept(bench, github, path, tmp_path, monkeypatch):  # noqa: F811
    monkeypatch.setattr(merging, "ASKS_EVERY", 0)  # the clock here goes by itself
    bench.propose(lands="github")
    bench.goes_all_the_way()
    rows = table(path, tmp_path)
    landing = [one["kind"] for one in rows if one["kind"] in ("push", "pull request", "github", "merge", "tidy")]
    assert landing == ["push", "pull request", "github", "merge", "tidy"]
    assert of(rows, "fetch") and all(one["ended"] for one in rows)
    (own,) = of(rows, "try", agent="ae")
    assert {one["inside"] for kind in ("push", "pull request", "github", "merge") for one in of(rows, kind)} == {own["id"]}
    assert {one["inside"] for one in of(rows, "fetch")} > {own["id"], bench.task}  # not all were in it


@pytest.mark.git
def test_what_is_new_on_main_and_a_conflict_are_kept(bench, repo, commit, path, tmp_path):  # noqa: F811
    bench.propose(setup="make ready")
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    commit(repo, "new.txt")
    bench.answer("merge", "yes")
    bench.goes_on()
    rows = table(path, tmp_path)
    (main,) = of(rows, "main")
    assert main["how"] == "finished"
    assert [one["inside"] for one in of(rows, "setup")] == [bench.task, main["id"]]  # the second is in its time
    commit(repo, "gate.txt", "theirs\n")
    bench.answer("merge", "yes")
    bench.goes_on()
    assert [one["how"] for one in of(table(path, tmp_path), "main")][:2] == ["finished", "conflict"]


@pytest.mark.git
def test_checks_that_fail_and_a_setup_that_fails_say_so(bench, ran, path, tmp_path):  # noqa: F811
    ran.why = "It ended with 1."
    bench.propose(setup="make ready")
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    assert [one["how"] for one in of(table(path, tmp_path), "setup")] == ["failed"]
    ran.why = ""
    bench.works.carry_on(bench.task)
    ran.does = lambda folder: setattr(ran, "why", "It ended with 1." if (folder / "gate.txt").exists() else "")
    bench.goes_on()
    assert "failed" in [one["how"] for one in of(table(path, tmp_path), "checks")]


@pytest.mark.git
def test_checks_that_ae_stopped_are_kept_too(bench, monkeypatch, path, tmp_path):
    runs, stopped = checks.run, []

    def stops_once(*given, **more):
        if not stopped:
            stopped.append(1)
            raise checks.Stopped
        return runs(*given, **more)

    monkeypatch.setattr(checks, "run", stops_once)
    bench.propose()
    bench.goes_on()
    bench.answer("work", "yes")
    bench.goes_on()
    first, second, *_ = of(table(path, tmp_path), "checks")
    assert (first["how"], second["how"]) == ("stopped", "passed") and first["ended"]


@pytest.mark.git
def test_work_that_the_owner_stopped_at_a_limit_waits_for_them(bench, path, tmp_path):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "yes")
    bench.tools.does = lambda session, text: session.ends(sessions.LIMIT, "", 5000)
    bench.goes_on()
    bench.works.hold(bench.task)
    bench.goes_on()
    first, second = of(table(path, tmp_path), "question", what="held")
    assert times.BY_ITSELF in first["note"] and second["note"] == times.STILL
    (waits,) = of(table(path, tmp_path), "wait")
    assert waits["ended"]


@pytest.mark.git
def test_waiting_for_a_limit_is_kept(bench, clock, path, tmp_path):
    bench.propose()
    bench.goes_on()
    bench.answer("work", "yes")
    bench.tools.does = lambda session, text: session.ends(sessions.LIMIT, "The limit is over at 6.", 5000)
    clock.at("10:00")
    bench.goes_on()
    (waits,) = of(table(path, tmp_path), "wait")
    assert (waits["what"], waits["how"], waits["seconds"], waits["note"]) == ("limit", "going", "", times.STILL)
    (turn,) = of(table(path, tmp_path), "turn")
    assert turn["how"] == "limit" and turn["tokens_in"] == ""
    clock.at("11:15")
    bench.now, bench.tools.does = 5001, bench.does
    bench.goes_on()
    (waits,) = of(table(path, tmp_path), "wait")
    assert (waits["how"], waits["seconds"]) == ("finished", "4500.0")
    rows = table(path, tmp_path)
    # They could choose not to wait, but it didn't wait for them. And not all that they were asked is like that.
    (asked,), (start,) = of(rows, "question", what="held"), of(rows, "question", what="work")
    assert times.BY_ITSELF in asked["note"] and asked["ended"] == waits["ended"] and not start["note"]
    assert passed([asked], without=[waits]) == 0


@pytest.mark.git
def test_waiting_for_other_work_is_kept_from_the_yes_until_its_turn(bench, clock, path, tmp_path):
    first = bench.propose()
    second = bench.propose("The shed")
    bench.goes_on()
    asked = {one["task"]: one["id"] for one in bench.open_questions()}
    clock.at("9:00")
    bench.works.answered(bench.store.answer(asked[first], ["yes"]))
    clock.at("9:05")
    bench.store.answer(asked[second], ["yes"])
    clock.at("9:20")  # ae was busy, and only looks now
    bench.tools.does = lambda session, text: None  # it's at it for a long time
    settings.save_settings(settings.Settings(agents_at_once=1))
    bench.works.go_on()
    (waits,) = of(table(path, tmp_path), "wait")
    assert (waits["ticket"], waits["began"][11:16], waits["how"]) == (
        bench.store.work(second).task["ticket"], "09:05", "going")
    clock.at("9:40")
    bench.again()  # ae itself ends, and starts once more
    clock.at("9:50")
    bench.works.go_on()
    clock.at("10:00")
    bench.works.hold(first)
    bench.works.go_on()
    waits = of(table(path, tmp_path), "wait")
    assert [(one["began"][11:16], one["ended"][11:16], one["how"]) for one in waits] == [
        ("09:05", "09:40", "ae stopped"), ("09:40", "10:00", "finished")]


@pytest.mark.git
def test_waiting_for_other_work_begins_with_the_yes_and_not_with_an_earlier_answer(bench, clock, path, tmp_path):
    first = bench.propose()
    second = bench.propose("The shed")
    bench.goes_on()
    asked = {one["task"]: one["id"] for one in bench.open_questions()}
    bench.works.answered(bench.store.answer(asked[first], ["yes"]))
    clock.at("8:00")
    bench.store.answer(asked[second], ["change"])
    clock.at("8:10")
    again = bench.store.ask_about(second, "work")
    clock.at("9:00")
    bench.works._looked = stores._now()
    clock.at("12:00")
    bench.store.answer(again["id"], ["yes"])
    clock.at("12:05")
    settings.save_settings(settings.Settings(agents_at_once=1))
    bench.goes_on()
    (waits,) = of(table(path, tmp_path), "wait")
    assert waits["began"][11:16] == "12:00"


@pytest.mark.git
def test_work_that_waits_for_the_owner_waits_for_nothing_else(bench, path, tmp_path):
    bench.propose()
    bench.propose("The shed")
    bench.goes_on()
    bench.works.answered(bench.store.answer(bench.open_questions()[0]["id"], ["yes"]))
    bench.goes_on()
    assert not of(table(path, tmp_path), "wait")


# It never gets in the way.


@pytest.mark.git
@pytest.mark.parametrize("breaks", ["insert", "update"])
def test_the_work_goes_on_if_it_cannot_be_kept_and_it_says_so_once(bench, capsys, breaks):
    when = {"insert": "INSERT", "update": "UPDATE"}[breaks]
    bench.store._db.execute(f"CREATE TRIGGER no BEFORE {when} ON span BEGIN SELECT RAISE(ABORT, 'no room'); END")
    bench.propose()
    bench.goes_all_the_way()
    said = capsys.readouterr().err
    assert said.count("ae can't keep how long things take. The work goes on without.") == 1 and "no room" in said


@pytest.mark.git
def test_the_work_goes_on_if_ae_cannot_tell_what_waits(bench, capsys, monkeypatch):
    def breaks(*_):
        raise KeyError("what")

    monkeypatch.setattr(bench.works, "_keep_waits", breaks)
    bench.propose()
    bench.goes_all_the_way()
    assert capsys.readouterr().err.count("ae can't keep how long") == 1


def test_what_belongs_to_the_work_is_saved_even_if_the_time_is_not(store, capsys):
    chat = store.make_project("Garden")["conversation"]["id"]
    session = store.begin_session(chat, "claude")["id"]
    store._db.execute("DROP TABLE span")
    store.record(session, {"kind": "turn_began"})
    assert store.last_session(chat)["state"] == "working"
    store.record(session, {"kind": "used", "tokens_in": 1, "tokens_out": 1})
    store.record(session, {"kind": "turn_ended", "how": "finished"})
    assert store.last_session(chat)["state"] == "ready"
    store.over(store.begins("push"), "finished")
    assert capsys.readouterr().err.count("ae can't keep") == 1


def test_nothing_is_said_once_ae_has_ended(store, capsys):
    store.close()
    store.over(store.begins("push"), "finished")
    assert capsys.readouterr().err == ""


def test_a_page_hears_nothing_of_it(store):
    before = store.state()["rev"]
    store.over(store.begins("push"), "finished")
    assert store.state()["rev"] == before
    assert "ended" not in stores.TOLD["entry"] and "span" not in stores.TOLD


def test_an_end_counts_once(store, path):
    span = store.begins("push")
    store.over(span, "finished")
    store.over(span, "failed")
    assert [one["how"] for one in times.read(path)] == ["finished"]


def test_a_turn_that_is_seen_to_be_over_has_its_time(store, talk, monkeypatch):
    """Whoever sees the end goes on with it, so nothing about the turn may still have to be saved."""
    saves = store._time

    def slowly(*what):
        time.sleep(0.2)
        saves(*what)

    monkeypatch.setattr(store, "_time", slowly)
    ends = threading.Thread(target=store.record, args=(talk, {"kind": "turn_ended", "how": "finished"}))
    ends.start()
    chat = store.state()["conversations"][0]["id"]
    patience.until(lambda: store.last_session(chat)["state"] == "ready")
    seen = [one["how"] for one in store._db.execute("SELECT how FROM span WHERE kind = 'turn'")]
    ends.join()
    assert seen == ["finished"]


def test_a_turn_whose_end_could_not_be_saved_does_not_get_the_next_ones(store, talk, clock, path, capsys):
    def used(tokens):
        store.record(talk, {"kind": "used", "tokens_in": tokens, "tokens_out": 1})

    used(100)
    clock.at("9:05")
    store._db.execute("CREATE TRIGGER no BEFORE UPDATE ON span BEGIN SELECT RAISE(ABORT, 'no room'); END")
    store.record(talk, {"kind": "turn_ended", "how": "finished"})
    store._db.execute("DROP TRIGGER no")
    clock.at("15:00")
    store.record(talk, {"kind": "turn_began"})
    used(7)
    clock.at("15:10")
    store.record(talk, {"kind": "turn_ended", "how": "finished"})
    first, second = of(times.read(path), "turn")
    assert (first["how"], first["seconds"], first["tokens_in"]) == ("lost", "", 100)
    assert first["note"].startswith(times.LOST)
    assert (second["how"], second["seconds"], second["tokens_in"]) == ("finished", 600, 7)


def test_whatever_goes_wrong_with_a_time_the_event_is_saved(store, talk, monkeypatch, capsys):
    monkeypatch.setattr(stores, "_used", lambda event: {"tokens_in": object()})
    store.record(talk, {"kind": "used", "tokens_in": 1, "tokens_out": 1})
    monkeypatch.setattr(store, "_time", lambda *_: 1 / 0)
    store.record(talk, {"kind": "turn_ended", "how": "finished"})
    assert store.last_session(store.state()["conversations"][0]["id"])["state"] == "ready"
    assert capsys.readouterr().err.count("ae can't keep how long") == 1


def test_a_full_disk_takes_the_time_and_leaves_the_work(store, talk, capsys):
    chat = store.state()["conversations"][0]["id"]
    store.record(talk, {"kind": "turn_ended", "how": "finished"})
    pages = store._db.execute("PRAGMA page_count").fetchone()[0]
    store._db.execute(f"PRAGMA max_page_count = {pages}")
    for _ in range(200):  # until there's no room for one more
        store.record(talk, {"kind": "turn_began"})
        assert store.last_session(chat)["state"] == "working"
        store.record(talk, {"kind": "turn_ended", "how": "finished"})
        assert store.last_session(chat)["state"] == "ready"
    assert "full" in capsys.readouterr().err
    store._db.execute(f"PRAGMA max_page_count = {pages + 100}")
    store.say(chat, "Beans?", "")
    store.record(talk, {"kind": "turn_began"})
    assert [one["how"] for one in store._db.execute("SELECT how FROM span ORDER BY rowid DESC LIMIT 1")] == ["going"]


def test_a_window_that_is_gone_does_not_stop_the_work(store, talk, monkeypatch):
    class Gone:
        def write(self, _):
            raise OSError("gone")

    monkeypatch.setattr(sys, "stderr", Gone())
    store._db.execute("DROP TABLE span")
    store.record(talk, {"kind": "turn_ended", "how": "finished"})
    assert store.last_session(store.state()["conversations"][0]["id"])["state"] == "ready"


# What isn't known.


@pytest.fixture
def talk(store):
    chat = store.make_project("Garden")["conversation"]["id"]
    session = store.begin_session(chat, "claude")["id"]
    store.record(session, {"kind": "turn_began"})
    return session


def test_what_ae_was_killed_in_has_no_end_and_says_so(store, talk, clock, path, tmp_path):
    store.begins("ae")
    store.record(talk, {"kind": "doing", "id": "1", "what": "edit", "about": "gate.py"})
    store.record(talk, {"kind": "asks", "id": "2", "about": "permission", "what": "run", "text": "ls"})
    copy = tmp_path / "copy.db"
    shutil.copy(path, copy)
    shutil.copy(f"{path}-wal", f"{copy}-wal")
    clock.at("20:00")
    Store(copy).close()
    rows = table(copy, tmp_path)
    assert {one["kind"] for one in rows} == {"ae", "session", "turn", "step", "question"}
    assert not [one for one in rows if one["ended"] or one["seconds"] or not one["note"]]
    assert {one["how"] for one in of(rows, "ae") + of(rows, "turn") + of(rows, "session")} == {"lost"}


def test_a_try_that_ae_was_killed_in_has_no_end_either(store, clock, path, tmp_path):
    chat = store.make_project("Garden")["conversation"]["id"]
    task = propose(store, chat)["id"]
    World().go(store, task, until="build")
    store.start(task, World().sha)
    copy = tmp_path / "copy.db"
    shutil.copy(path, copy)
    shutil.copy(f"{path}-wal", f"{copy}-wal")
    clock.at("20:00")
    Store(copy).close()
    (one,) = of(table(copy, tmp_path), "try")
    assert (one["ended"], one["seconds"], one["how"]) == ("", "", "lost") and times.LOST in one["note"]
    assert (one["model"], one["effort"]) == ("big", "high") and times.ASKED_FOR in one["note"]


def test_what_the_tool_does_not_tell_is_not_nothing(store, talk, path, tmp_path):
    store.record(talk, {"kind": "used", "tokens_in": 0, "tokens_out": 0, "limits": []})
    store.record(talk, {"kind": "turn_ended", "how": "failed", "why": "No"})
    (one,) = of(table(path, tmp_path), "turn")
    assert [one[name] for name in ("tokens_in", "tokens_cached", "tokens_out", "model", "effort", "allowance")] == [""] * 6
    assert one["how"] == "failed" and one["agent"] == "lead" and one["project"] == "Garden"


def test_a_clock_that_was_put_back_gives_no_time(store, clock, path):
    clock.at("9:00")
    span = store.begins("push")
    clock.at("8:00")
    store.over(span, "finished")
    (one,) = times.read(path)
    assert (one["seconds"], one["note"]) == ("", times.CLOCK)


@pytest.mark.parametrize("said", [
    "Command running in background with ID: b1. Output is being written to: /tmp/b1.output",
    "Command did not complete within its 120s timeout and was moved to the background (ID: b1).",
    "Command was moved to the background (ID: b1).",
    "Command was manually backgrounded by user with ID: b1.",
    "Async agent launched successfully.",
])
def test_what_went_on_in_the_background_did_not_take_no_time(store, talk, path, said):
    for id, output in (("1", said), ("2", f"3 passed. {said}")):
        store.record(talk, {"kind": "doing", "id": id, "what": "run", "about": "npm test"})
        store.record(talk, {"kind": "did", "id": id, "worked": True, "output": output})
    first, second = of(times.read(path), "step")
    assert (first["what"], first["ended"], first["seconds"], first["note"]) == ("tests", "", "", times.WENT_ON)
    assert second["seconds"] == 0 and second["note"] == ""


def test_a_step_that_waited_for_a_yes_says_so(store, talk, clock, path):
    clock.at("22:00")
    store.record(talk, {"kind": "doing", "id": "1", "what": "run", "about": "npm test"})
    store.record(talk, {"kind": "asks", "id": "q", "about": "permission", "what": "run", "text": "npm test"})
    clock.at("23:55")
    store.answer(store.state()["decisions"][0]["id"], ["yes"])
    clock.at("23:56")
    store.record(talk, {"kind": "did", "id": "1", "worked": True})
    store.record(talk, {"kind": "doing", "id": "2", "what": "read", "about": "gate.py"})
    store.record(talk, {"kind": "did", "id": "2", "worked": True})
    waited, read = of(times.read(path), "step")
    assert waited["note"] == times.WAITED and read["note"] == ""
    asked = of(times.read(path), "question")
    assert passed([waited], without=asked) == 1
    # One that nobody knows the end of isn't taken to go on for good.
    store._db.execute("UPDATE decision SET state = 'withdrawn', answered = NULL")
    assert [one["note"] for one in of(times.read(path), "step")] == ["", ""]


def test_a_leads_session_says_that_it_may_have_been_picked_up_again(store, talk, path):
    (session,) = of(times.read(path), "session")
    assert session["note"].startswith(times.STILL) and session["note"].endswith(times.PICKED_UP)


def test_a_question_about_work_that_changed_says_when_it_was_withdrawn(store, clock, path):
    task = propose(store, store.make_project("Garden")["conversation"]["id"])["id"]
    clock.at("9:00")
    store.ask_about(task, "work")
    clock.at("9:20")
    store.change(task, title="The other gate")
    (asked,) = of(times.read(path), "question", what="work")
    assert (asked["how"], asked["seconds"]) == ("withdrawn", 1200)


def test_a_question_that_was_withdrawn_says_when(store, talk, clock, path):
    clock.at("9:00")
    store.record(talk, {"kind": "asks", "id": "2", "about": "permission", "what": "run", "text": "ls"})
    clock.at("9:03")
    store.record(talk, {"kind": "settled", "id": "2", "how": "dropped"})
    (one,) = of(times.read(path), "question")
    assert (one["what"], one["how"], one["seconds"]) == ("permission", "withdrawn", 180)


# Records from before.


@pytest.fixture
def before(path, monkeypatch):
    """A piece of work that an older ae did."""
    with monkeypatch.context() as patch:
        patch.setattr(schema, "STEPS", schema.STEPS[:4])
        db = schema.connect(path)
    at = [f"2026-02-01T09:{minute:02}:00.000Z" for minute in range(0, 60, 10)]
    plan = '{"name": "build", "role": "builder"}'
    agreed = '{"checks": "make check"}'
    for statement, values in (
        ("INSERT INTO project VALUES ('p', 'Garden', '[]', NULL, ?, NULL, 1)", (at[0],)),
        ("INSERT INTO conversation VALUES ('c', 'p', '', ?, 1, 0, NULL)", (at[0],)),
        ("INSERT INTO task VALUES ('t', 'p', 'c', '14', 'The gate', ?, '[]', 1, 'going', '', '', '/w', 'b', ?, ?, NULL, "
         "NULL, 1, '', '')", (agreed, "0" * 40, at[0])),
        ("INSERT INTO stage VALUES ('g', 't', 1, 1, 'build', ?, 'going', '', NULL, NULL, NULL, 0, ?, NULL, 1)", (plan, at[1])),
        ("INSERT INTO attempt VALUES ('a', 't', 'g', 1, 'builder', 'claude', 'auto', 'auto', ?, 'finished', '', '', '{}', "
         "'[]', ?, ?, 1)", ("0" * 40, at[1], at[3])),
        ("INSERT INTO conversation VALUES ('w', 'p', 'build', ?, 1, 0, 'a')", (at[1],)),
        ("INSERT INTO session VALUES ('s', 'w', 'claude', 'x', 'ended', '', ?, ?, 1, '')", (at[1], at[3])),
        ("INSERT INTO entry VALUES ('e', 'w', 1, 's', '1', 'activity', 'worker', 'make check', '{\"what\": \"run\"}', "
         "'done', NULL, ?, NULL, 1)", (at[2],)),
        ("INSERT INTO decision (id, project, conversation, kind, question, about, options, many, pick, pick_why, state, "
         "why, words, asked, task, rev) VALUES ('d', 'p', 'c', 'held', '?', '{}', '[]', 0, '[]', '', 'withdrawn', '', '', "
         "?, 't', 1)", (at[2],)),
        *(("INSERT INTO evidence VALUES (?, 't', 'g', 'a', 'checks', ?, ?, ?, ?, 1)", values) for values in (
            ("e1", "0" * 40, 1, '{"seconds": 90.5}', at[4]), ("e2", "0" * 40, 0, '{"seconds": 30.0}', at[5]),
            ("e3", "0" * 40, 0, '{"seconds": 0.0, "cut": true}', at[5]), ("e4", "0" * 40, 0, '{}', at[5]))),
    ):
        db.execute(statement, values)
    db.close()


def is_right_from_before(rows):
    (step,), (asked,), (tried,) = of(rows, "step"), of(rows, "question"), of(rows, "try")
    assert (step["what"], step["ended"], step["seconds"], step["note"]) == ("tests", "", "", times.NOT_KEPT)
    assert (asked["ended"], asked["seconds"], asked["note"]) == ("", "", times.NOT_KEPT)
    assert (float(tried["seconds"]), tried["model"], tried["effort"], tried["tokens_in"]) == (1200, "", "", "")
    assert times.BEFORE in tried["note"]
    # What ae ran itself has its seconds. Those that it was stopped in are not said to have taken none.
    assert [(one["began"][11:], float(one["seconds"]), one["how"], one["stage"]) for one in of(rows, "checks")] == [
        ("09:38:29.500Z", 90.5, "passed", "build"), ("09:49:30.000Z", 30, "failed", "build")]
    assert not of(rows, "turn") and not of(rows, "wait")


def test_records_from_before_are_shown_with_what_is_not_known(before, path, tmp_path):
    store = Store(path)
    assert store.work("t").attempts[0]["id"] == "a"
    store.over(store.begins("ae"), "finished")
    store.close()
    is_right_from_before(table(path, tmp_path))
    assert len(list((path.parent / "older").glob("*.db"))) == 1


def test_taking_it_out_leaves_an_older_database_as_it_is(before, path, tmp_path):
    was = path.read_bytes()
    is_right_from_before(table(path, tmp_path))
    assert path.read_bytes() == was and not (path.parent / "older").exists()


def test_times_that_cannot_be_read_do_not_keep_ae_from_opening(path, monkeypatch, before):
    db = sqlite3.connect(path)
    db.execute("UPDATE evidence SET made = 'then'")
    db.execute("UPDATE attempt SET began = 'then'")
    db.commit()
    db.close()
    Store(path).close()
    (tried,) = of(times.read(path), "try")
    assert tried["seconds"] == "" and "can't be read" in tried["note"]


# Taking it out.


@pytest.fixture
def at_home(monkeypatch):
    """The owner's own terminal."""
    monkeypatch.setattr(owner, "can_be_asked", lambda: True)


def test_the_owner_takes_it_out_with_one_command_also_while_ae_runs(ae, at_home, home, path, tmp_path):
    page = tmp_path / "page"
    page.mkdir()
    (page / "new").mkdir()
    (page / "new" / "index.html").write_text("<p>")
    with service.start(page, port=0) as running:
        running.store.make_project("Gärten")
        running.store.over(running.store.begins("push"), "finished")
        done = ae("app", "--times", "~/times.csv")
        assert done.exit_code == 0, done.output
        assert "2 rows" in done.output and "times.csv" in done.output
        with open(home / "times.csv", encoding="utf-8-sig", newline="") as file:
            assert [(one["kind"], one["how"]) for one in csv.DictReader(file)] == [("ae", "going"), ("push", "finished")]
        running.store.over(running.store.begins("tidy"), "finished")  # and that one still can save
    assert [(one["kind"], one["how"]) for one in times.read(path)] == [
        ("ae", "finished"), ("push", "finished"), ("tidy", "finished")]
    assert ae("app", "--times", str(home / "times.csv")).exit_code == 0  # over its own


def test_an_agent_cannot_take_it_out(ae, home, monkeypatch):
    monkeypatch.setenv("AE_AGENT", "shop-lead")
    done = ae("app", "--times", str(home / "times.csv"))
    assert done.exit_code and "Only the owner" in done.output and not (home / "times.csv").exists()


def test_it_never_writes_over_something_else(ae, at_home, store, path, home):
    mine = home / "mine.csv"
    for text in ("name,price\nbeans,2\n", "", "\x00"):
        mine.write_text(text)
        done = ae("app", "--times", str(mine))
        assert done.exit_code and "isn't a table from ae" in done.output and mine.read_text() == text
    assert "is a folder" in ae("app", "--times", str(home)).output
    assert ae("app", "--times", str(home / "none" / "x.csv")).exit_code
    assert not [one for one in home.iterdir() if one.name.startswith(".ae-times")]


def test_without_any_records_it_says_so_and_makes_none(ae, at_home, home, path):
    done = ae("app", "--times", str(home / "times.csv"))
    assert done.exit_code and "kept nothing yet" in done.output
    assert not path.exists() and not (home / "times.csv").exists()


def test_a_newer_database_and_one_that_is_not_ours_are_refused(store, path, tmp_path, monkeypatch):
    store.close()
    monkeypatch.setattr(schema, "STEPS", schema.STEPS[:-1])
    with pytest.raises(AeError, match="newer"):
        times.read(path)
    other = tmp_path / "other.db"
    sqlite3.connect(other).execute("CREATE TABLE x (y)").connection.close()
    with pytest.raises(AeError, match="isn't ae's"):
        times.read(other)
