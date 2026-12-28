"""Starting, ending and killing the programs of AI tools, with stand-ins that are real programs."""

import _thread
import collections
import errno
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from types import SimpleNamespace

import patience
import pytest
from session_contract import Listener, ProgramContract, knows_late, soon  # noqa: F401, as it's a fixture
from test_service_leads import Bench, cant_start

from ae import process, sessions
from ae.errors import AeError
from ae.service import workers
from ae.sessions import codex, program  # noqa: F401, as some tests change `sessions.codex`

STANDIN = Path(__file__).with_name("standin_sessions.py")
WINDOWS = sys.platform == "win32"


@pytest.fixture
def standin(tmp_path, monkeypatch):
    """Puts a stand-in for a tool's program on the PATH. On Windows it's a .cmd, as from npm."""

    def put(name):
        folder = tmp_path / "programs here"
        folder.mkdir()
        if WINDOWS:
            text = f'@"{sys.executable}" "{STANDIN}" {name} %*\n'
            (folder / f"{name}.cmd").write_text(text, encoding="utf-8")
        else:
            path = folder / name
            path.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{STANDIN}" {name} "$@"\n', encoding="utf-8")
            path.chmod(0o755)
        monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ['PATH']}")
        return sessions.get(name)

    return put


class TestClaude(ProgramContract):
    @pytest.fixture
    def tool(self, standin):
        return standin("claude")

    def test_gets_the_model_and_effort(self, open):
        """On Windows through a .cmd file, which takes some letters for something else."""
        args = json.loads(open(model="opus[1m]", effort="low").hears("env"))["args"]
        assert args[args.index("--model") + 1] == "opus[1m]"
        assert args[args.index("--effort") + 1] == "low"

    def test_is_found_when_its_parts_cannot_be_loaded(self, tool, monkeypatch):
        monkeypatch.setitem(sys.modules, "claude_agent_sdk", None)
        assert tool.find()

    def test_ae_works_without_loading_them(self):
        code = "import sys, ae.cli, ae.sessions.claude; print('claude_agent_sdk' in sys.modules)"
        done = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        assert done.stdout.strip() == "False", done.stderr


class TestCodex(ProgramContract):
    @pytest.fixture
    def tool(self, standin):
        return standin("codex")


# A worker, which is one of these with a job


@pytest.mark.unheld
@pytest.mark.parametrize("name", sessions.NAMES)
def test_stopping_a_worker_ends_all_it_started_and_keeps_its_files(standin, tree, name, monkeypatch):
    monkeypatch.setattr(sessions.codex, "WINDOWS", False)
    standin(name)
    (tree / "half.py").write_text("x = 1\n", encoding="utf-8")
    heard = []
    one = workers.Worker(workers.Job("builder", "shop-1", tree, "leave", name), heard.append)
    assert soon(lambda: [event for event in heard if event.kind == "said"]), heard
    left = int(next(event.text for event in heard if event.kind == "said"))
    one.stop()
    assert one.outcome.how == "stopped"
    assert soon(lambda: not process.is_running(left))
    assert (tree / "half.py").read_text(encoding="utf-8") == "x = 1\n"


@pytest.mark.parametrize("name", sessions.NAMES)
def test_a_worker_whose_tool_breaks_says_why(standin, tree, name, monkeypatch):
    monkeypatch.setattr(sessions.codex, "WINDOWS", False)
    standin(name)
    outcome = workers.Worker(workers.Job("builder", "shop-1", tree, "crash", name), lambda event: None).wait(60)
    assert outcome.how == "failed" and "Something broke in here" in outcome.why and outcome.session


# A lead, whose program ends when ae can't know it yet


@pytest.mark.parametrize("name", sessions.NAMES)
def test_a_message_to_a_lead_that_has_only_just_gone_goes_to_the_next_by_itself(standin, home, name, knows_late):  # noqa: F811
    bench = Bench(home / "service" / "ae.db")
    try:
        bench.tool = standin(name)
        chat = bench.project()
        bench.say(chat, "quit")
        bench.hears(chat, "bye")
        bench.idle()
        its = bench.leads._of(chat)._session._program
        assert soon(lambda: its._process.poll() is not None)
        bench.say(chat, "say peas")
        bench.hears(chat, "peas")
        bench.idle()
        bench.say(chat, "recall")
        bench.hears(chat, "quit / say peas / recall")  # once, and the owner did nothing for it
        assert bench.store.waiting(chat) == [] and cant_start(bench, chat) == []
    finally:
        bench.close()


@pytest.mark.parametrize("name", sessions.NAMES)
def test_an_answer_to_a_lead_that_has_only_just_gone_is_told_to_the_next_once(standin, home, name, knows_late):  # noqa: F811
    bench = Bench(home / "service" / "ae.db")
    try:
        bench.tool = standin(name)
        chat = bench.project()
        bench.say(chat, "vanish")
        one = bench.question("question")
        its = bench.leads._of(chat)._session._program
        assert soon(lambda: its._process.poll() is not None)
        bench.answer(one, None, "Green")
        bench.until(lambda: not bench.store.untold(chat), "the mark that it has it")
        bench.idle()
        bench.say(chat, "recall")
        (told,) = bench.hears(chat, "vanish / ")
        assert told["text"].count("The owner answered your question") == told["text"].count("Green") == 1
        assert cant_start(bench, chat) == []
    finally:
        bench.close()


# What went in


@pytest.fixture
def running(tmp_path):
    """Runs some Python as an AI tool's program, and stops it after the test."""
    begun = []

    def run(code):
        ended = threading.Event()
        begun.append(program.Program([sys.executable, "-c", code], tmp_path, "a", print, lambda code: ended.set()))
        begun[-1].has_ended = ended
        return begun[-1]

    yield run
    for one in begun:
        one.stop()


def test_a_line_of_which_only_a_part_was_read_did_not_go_in(running):
    """Neither tool does anything with one that has no end. Tried with the real ones."""
    one = running("import os; os.read(0, 10)")
    with pytest.raises(program.NotTaken):
        one.write("x" * 1_000_000)


def test_a_line_after_its_input_was_closed_did_not_go_in(running):
    one = running("pass")
    assert patience.comes(one.has_ended)
    with pytest.raises(program.NotTaken):
        one.write("x")


class Input:
    """In place of a program's own."""

    def __init__(self, flushes):
        self.closed, self.flushes = False, flushes

    def write(self, line):
        pass

    def flush(self):
        self.flushes(self)

    def close(self):
        self.closed = True


@pytest.mark.parametrize("windows, code, sure", [
    (False, errno.EPIPE, True), (True, errno.EPIPE, True), (True, errno.EINVAL, True),
    (False, errno.EINVAL, False), (False, errno.EIO, False), (True, errno.ENOMEM, False),
])
def test_only_a_pipe_that_nobody_reads_is_sure_to_have_taken_nothing(running, monkeypatch, windows, code, sure):
    def fails(_):
        raise OSError(code, "no")

    one = running("import time; time.sleep(60)")
    with monkeypatch.context() as here:
        here.setattr(one._process, "stdin", Input(fails))
        here.setattr(program, "WINDOWS", windows)
        with pytest.raises(AeError) as refusal:
            one.write("x")
    assert isinstance(refusal.value, program.NotTaken) is sure


def test_its_input_is_not_closed_in_the_middle_of_a_line(running, monkeypatch):
    """Closing it passes on what was written, so then it would have gone in after all."""
    one = running("import time; time.sleep(60)")
    closes = threading.Thread(target=lambda: one._close_input())

    def flushes(its):
        closes.start()
        closes.join(0.2)
        assert not its.closed

    with monkeypatch.context() as here:
        its = Input(flushes)
        here.setattr(one._process, "stdin", its)
        one.write("x")
        patience.ends(closes)
        assert its.closed


@pytest.mark.parametrize("as_on_windows", [False, True])
def test_one_that_never_reads_is_stopped_in_time_in_the_middle_of_a_line(running, monkeypatch, as_on_windows):
    one, refusals = running("import time; time.sleep(60)"), []
    monkeypatch.setattr(program, "WINDOWS", as_on_windows or WINDOWS)
    monkeypatch.setattr(program, "THE_REST_WITHIN", 0.3)
    monkeypatch.setattr(program, "ENDS_WITHIN", 0.5)

    def writes():
        with pytest.raises(AeError) as refusal:
            one.write("x" * 1_000_000)  # more than a pipe holds
        refusals.append(refusal.value)

    writing = threading.Thread(target=writes)
    writing.start()
    assert soon(one._write_lock.locked)
    time.sleep(0.1)
    began = time.monotonic()
    one.stop()
    assert time.monotonic() - began < 3 and one.has_ended.wait(5)
    patience.ends(writing)
    assert [type(one) for one in refusals] == [program.NotTaken]


# Ending all that a program started


@pytest.mark.unheld
@pytest.mark.skipif(WINDOWS, reason="Windows keeps it together itself")
def test_ends_what_loses_its_parent_when_the_tool_ends(tmp_path):
    """It's in a group of its own, wasn't watched, and a Mac doesn't show the mark in `tail`."""
    code = (
        "import subprocess, sys, time\n"
        "print(subprocess.Popen(['tail', '-f', '/dev/null'], start_new_session=True).pid, flush=True)\n"
        "time.sleep(60)\n"
    )
    heard = []
    one = program.Program([sys.executable, "-c", code], tmp_path, "a", heard.append, lambda code: None)
    assert soon(lambda: heard)
    one.stop()
    assert soon(lambda: not process.is_running(int(heard[0])))


@pytest.mark.unheld
def test_ends_what_is_left_whatever_the_path_is(standin, tmp_path, monkeypatch):
    tool = standin("claude")
    monkeypatch.setenv("PATH", str(tool.find().path.parent))
    session = tool.start(sessions.Start("a", tmp_path, (tmp_path,)))
    left = int(Listener(session).hears("leave"))
    session.stop()
    assert soon(lambda: not process.is_running(left))


@pytest.mark.skipif(WINDOWS, reason="Windows keeps it together itself")
def test_more_groups_can_be_noted_while_it_goes_through_them(monkeypatch):
    family = program.Family(SimpleNamespace(pid=os.getpid()), "mark")
    family._watcher = True  # none of its own here

    def another_comes(group):
        family._groups[group + 1_000_000] = 0.0
        return True

    monkeypatch.setattr(program, "_has_members", another_comes)
    family.watch(True)
    assert len(family._groups) == 2


@pytest.mark.unheld
@pytest.mark.skipif(WINDOWS, reason="Windows keeps it together itself")
@pytest.mark.skipif(sys.platform != "darwin", reason="only a Mac tells what's cut loose without its mark")
def test_ends_a_program_of_macos_that_a_command_cut_loose(tmp_path):
    """macOS doesn't show what's in the environment of its own programs, so the mark isn't there."""
    note = tmp_path / "number"
    command = f"sleep 0.3; nohup tail -f /dev/null >/dev/null 2>&1 & echo $! > '{note}'; sleep 0.3"
    code = (
        "import subprocess, sys\n"
        "for line in sys.stdin:\n"
        "    subprocess.run(['/bin/sh', '-c', line], start_new_session=True); print('ran', flush=True)\n"
    )
    heard, ended = [], []
    one = program.Program([sys.executable, "-c", code], tmp_path, "a", heard.append, ended.append)
    one.watch(True)
    one.write(command)
    assert soon(lambda: heard)
    one.watch(False)
    number = int(note.read_text())
    assert soon(lambda: process.is_running(number))

    one.stop()

    assert ended and soon(lambda: not process.is_running(number))


@pytest.mark.unheld
@pytest.mark.skipif(WINDOWS, reason="Windows ends it together with ae")
def test_the_next_start_ends_what_a_killed_ae_left_running(tmp_path, monkeypatch):
    """Nothing can tidy up when ae itself is killed outright. It only gets to see what was started here:
    the owner may have programs of an ae that was killed too."""
    code = (
        "import sys, time; from pathlib import Path; from ae.sessions import program\n"
        "waits = 'import os, time; print(os.getpid(), flush=True); time.sleep(60)'\n"
        "program.Program([sys.executable, '-c', waits], Path.cwd(), 'a', lambda line: print(line, flush=True), print)\n"
        "time.sleep(60)\n"
    )
    aes = [subprocess.Popen([sys.executable, "-c", code], cwd=tmp_path, stdout=subprocess.PIPE, text=True)
           for _ in range(2)]
    killed, alive = aes
    theirs, others = (int(one.stdout.readline()) for one in aes)
    everything = program._everything
    monkeypatch.setattr(program, "_everything", lambda: [row for row in everything() if row[0] in (theirs, others)])
    try:
        killed.kill()
        killed.wait()
        assert process.is_running(theirs)
        program.end_leftovers()
        assert soon(lambda: not process.is_running(theirs))
        assert process.is_running(others)  # its ae still runs
    finally:
        alive.kill()
        alive.wait()
        program.end_leftovers()
        assert soon(lambda: not process.is_running(others))


@pytest.mark.skipif(not WINDOWS, reason="elsewhere the next start does it, as above")
@pytest.mark.parametrize("name", sessions.NAMES)
def test_an_ae_that_crashes_leaves_nothing_running(standin, tmp_path, name):
    standin(name)
    code = (
        "import faulthandler, sys; from pathlib import Path; from ae import sessions\n"
        "session = sessions.get(sys.argv[1]).start(sessions.Start('a', Path.cwd(), (Path.cwd(),)))\n"
        "session.send('leave')\n"
        "print(next(event.text for event in session.events() if event.kind == 'said'), flush=True)\n"
        "sys.stdin.readline()\n"
        "faulthandler._read_null()\n"
    )
    with subprocess.Popen([sys.executable, "-c", code, name], cwd=tmp_path, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as ae:
        left = int(ae.stdout.readline())
        assert process.is_running(left)
        ae.stdin.close()
        assert ae.wait(60) == 0xC0000005
    assert soon(lambda: not process.is_running(left))


@pytest.mark.skipif(not program.READS_LATE, reason="only Python 3.10 on Windows can crash over this")
@pytest.mark.parametrize("first, theirs", [
    ("", ["of a session", "reads", "stops", "waits"]),
    ("sessions.stop_all()", ["of a session", "reads", "stops", "waits"]),  # as `ae app` does
    ("one.stop()", ["of a session", "reads", "waits"]),
    ("one._close_input(); one._gone.wait()", ["reads", "waits"]),  # it ended by itself
])
def test_python_ends_only_once_windows_has_ended_the_threads(tmp_path, first, theirs):
    """Windows calls `Sleep` here as each one leaves, which is after Python has joined it."""
    code = (
        "import atexit, ctypes, sys, threading; from ctypes import c_void_p; from pathlib import Path\n"
        "kernel, threads = ctypes.WinDLL('kernel32'), {}\n"
        "kernel.OpenThread.restype = c_void_p\n"
        "kernel.WaitForSingleObject.argtypes = (c_void_p, ctypes.c_uint32)\n"
        "kernel.FlsAlloc.argtypes, kernel.FlsSetValue.argtypes = (c_void_p,), (ctypes.c_uint32, c_void_p)\n"
        "slot = kernel.FlsAlloc(ctypes.cast(kernel.Sleep, c_void_p))\n"
        "def leaves_slowly(who):\n"
        "    if threading.current_thread() is threading.main_thread(): return\n"
        "    kernel.FlsSetValue(slot, 150)\n"
        "    threads[who] = kernel.OpenThread(0x100000, False, threading.get_native_id())\n"
        "def say(): print(sorted((who, kernel.WaitForSingleObject(one, 0)) for who, one in threads.items()))\n"
        "atexit.register(say)\n"  # before ae's own, so it's called after that
        "from ae import sessions; from ae.sessions import program\n"
        "class Slow(program.Program):\n"
        "    def stop(self): leaves_slowly('stops'); super().stop()\n"
        "up = threading.Event()\n"
        "def heard(line): leaves_slowly('reads'); up.set()\n"
        "waits = 'import sys; print(1, flush=True); sys.stdin.read()'\n"
        "one = Slow([sys.executable, '-c', waits], Path.cwd(), 'a', heard, lambda code: leaves_slowly('waits'))\n"
        "ready = threading.Event()\n"
        "def other(): leaves_slowly('of a session'); ready.set(); one._gone.wait()\n"
        "if 'of a session' in sys.argv: threading.Thread(target=other, daemon=True).start(); ready.wait()\n"
        f"up.wait()\n{first}\n"
    )
    done = subprocess.run([sys.executable, "-c", code, *theirs], cwd=tmp_path, capture_output=True, text=True,
                          timeout=60)
    assert done.returncode == 0 and not done.stderr, done.stderr
    assert done.stdout.strip() == str([(who, 0) for who in theirs])


def test_waits_first_for_the_threads_that_have_just_ended(monkeypatch):
    """There's one second for all of them, and the number of an old one can be another's by now."""
    waited, others, end = [], [], threading.Event()
    monkeypatch.setattr(program, "READS_LATE", True)
    monkeypatch.setattr(program, "_until_gone", waited.extend, raising=False)
    monkeypatch.setattr(program, "_running", set())
    monkeypatch.setattr(program, "_note_threads", lambda: None)
    old, new = threading.Thread(target=int), threading.Thread(target=int)
    goes_on = threading.Thread(target=end.wait)
    for thread in (old, new, goes_on):
        thread.start()
    old.join(), new.join()
    _thread.start_new_thread(lambda: (others.append(threading.current_thread()), end.wait()), ())
    try:
        assert soon(lambda: others)  # one that Python's `threading` didn't start
        monkeypatch.setattr(program, "_leaving", collections.deque([goes_on, new, old, *others, new]))
        program._ae_ends()
    finally:
        end.set()
        goes_on.join()
    assert waited == [new, old, *others, goes_on]


@pytest.mark.skipif(WINDOWS, reason="Windows has no such groups")
def test_leaves_a_group_that_someone_else_has_by_now(tmp_path):
    other = subprocess.Popen(["sleep", "30"], start_new_session=True)
    try:
        code = "import sys; sys.stdin.read()"
        one = program.Program([sys.executable, "-c", code], tmp_path, "a", print, lambda code: None)
        # As if a group of that number had been seen long before that program began.
        one._family._groups[other.pid] = time.monotonic() - 60
        one.stop()
        assert other.poll() is None
    finally:
        other.kill()
        other.wait()


def test_ends_one_that_will_not_end_by_itself(tmp_path, monkeypatch):
    monkeypatch.setattr(program, "ENDS_WITHIN", 0.5)
    code = (
        "import signal, time\n"
        "signal.signal(signal.SIGTERM, signal.SIG_IGN); print('ready', flush=True); time.sleep(60)\n"
    )
    heard, ended = [], []
    one = program.Program([sys.executable, "-c", code], tmp_path, "a", heard.append, ended.append)
    assert soon(lambda: heard)
    one.stop()
    assert len(ended) == 1 and ended[0] != 0


@pytest.mark.skipif(WINDOWS, reason="only `ps` needs this")
def test_reads_how_old_a_program_is():
    assert [program._seconds(age) for age in ("00:05", "02:03:04", "1-02:03:04")] == [5, 7384, 93784]
