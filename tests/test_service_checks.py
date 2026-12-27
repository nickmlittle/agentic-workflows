"""Running a project's own commands: what comes back, and what they can't reach."""

import os
import subprocess
import sys
import threading
import time

import pytest

from ae import process, settings
from ae.errors import AeError
from ae.service import checks

WINDOWS = sys.platform == "win32"
only_on_a_mac = pytest.mark.skipif(sys.platform != "darwin", reason="only a Mac has a sandbox for this")


@pytest.fixture
def tree(tmp_path):
    """A worktree, as far as this goes: its `.git` is a file."""
    folder = tmp_path / "shop 14"
    folder.mkdir()
    (folder / ".git").write_text("gitdir: elsewhere\n", encoding="utf-8")
    return folder


@pytest.fixture
def run(tree, tmp_path):
    return lambda command, **more: checks.run(command, tree, tmp_path / "cache", **more)


@pytest.fixture
def python(run, tree):
    """Run this as a program of the project's. A path with a space in it takes quotes, also on Windows."""

    def ran(code, **more):
        (tree / "check.py").write_text(code, encoding="utf-8")
        return run(f'"{sys.executable}" check.py && echo and then', **more)

    return ran


# What comes back


@pytest.mark.unheld
def test_says_how_it_went_and_what_was_said(python):
    ran = python("import sys; print('one'); print('two', file=sys.stderr)")
    assert (ran.code, ran.why, ran.passed) == (0, "", True)
    assert sorted(ran.said.split("\n")) == ["and then", "one", "two"]

    ran = python("import sys; print('no good'); sys.exit(3)")
    assert (ran.code, ran.passed) == (3, False)
    assert ran.said == "no good" and "3" in ran.why


@pytest.mark.unheld
def test_keeps_the_end_of_what_was_said(python):
    said = python("for number in range(20_000): print('line', number)").said
    assert len(said) <= checks.KEPT and said.endswith("line 19999\nand then")
    said = python("print('x' * 100_000 + 'end')").said
    assert len(said) <= checks.KEPT and said.endswith("end\nand then")


@pytest.mark.unheld
def test_there_is_nobody_to_answer_a_question(python):
    assert python("print(repr(input() if __import__('sys').stdin.read(1) else 'nobody'))").said.startswith("'nobody'")


@pytest.mark.unheld
def test_a_command_that_takes_too_long_is_ended(python):
    ran = python("import time; print('begun', flush=True); time.sleep(60)", within=1)
    assert (ran.code, ran.passed, ran.said) == (None, False, "begun")
    assert "longer than" in ran.why


@pytest.mark.unheld
def test_what_it_leaves_running_is_ended(python):
    ran = python("import subprocess, sys\n"
                 "print(subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']).pid)")
    left = int(ran.said.split("\n")[0])
    until = time.monotonic() + 5
    while process.is_running(left) and time.monotonic() < until:
        time.sleep(0.05)
    assert not process.is_running(left)


@pytest.mark.unheld
def test_stopping_ae_ends_it_and_says_nothing_of_the_work(python):
    stop = threading.Event()
    threading.Timer(0.5, stop.set).start()
    began = time.monotonic()
    with pytest.raises(checks.Stopped):
        python("import time; time.sleep(60)", stop=stop)
    assert time.monotonic() - began < 30


def test_refuses_to_run_nothing(run):
    with pytest.raises(AeError, match="no command"):
        run("  ")


# What it gets


@pytest.mark.unheld
def test_gets_none_of_the_owners_sign_ins(python, monkeypatch, tmp_path):
    for name in ("GH_TOKEN", "GITHUB_TOKEN", "SHOP_API_KEY", "SHOP_PASSWORD", "SSH_AUTH_SOCK"):
        monkeypatch.setenv(name, "secret-one")
    monkeypatch.setenv("SHOP_DATABASE", "postgres://me:secret-two@db/shop")
    monkeypatch.setenv("AE_DATA_DIR", str(tmp_path / "secret-three"))
    monkeypatch.setenv("GIT_CONFIG_COUNT", "2")
    monkeypatch.setenv("GIT_CONFIG_KEY_0", "http.https://github.com/.extraheader")
    monkeypatch.setenv("GIT_CONFIG_VALUE_0", "Authorization: secret-four")
    monkeypatch.setenv("GIT_CONFIG_KEY_1", "user.name")
    monkeypatch.setenv("GIT_CONFIG_VALUE_1", "Someone")
    monkeypatch.setenv("SHOP_COLOUR", "green")

    said = python("import os\nfor name, value in os.environ.items(): print(name, value)").said

    assert "secret" not in said
    assert "SHOP_COLOUR green" in said and "Someone" in said


@pytest.mark.unheld
def test_git_in_there_asks_nobody_for_a_password(python, home):
    """An empty one has git forget those before it."""
    (home / "gitconfig").write_text("[credential]\n\thelper = store\n", encoding="utf-8")
    said = python("import os, subprocess\n"
                  "print(subprocess.run(['git', 'config', '--get-all', 'credential.helper'], cwd=os.environ['TMP'],"
                  " capture_output=True, text=True).stdout.split('\\n'))").said
    assert said.startswith("['store', '', '']")


@pytest.mark.unheld
def test_what_it_fetches_goes_in_a_cache_of_its_own(python, tmp_path):
    said = python("import os\nfor name in ('UV_CACHE_DIR', 'npm_config_cache'): print(os.environ[name])\n"
                  "print(os.environ.get('UV_OFFLINE'))").said.split("\n")
    assert all(line.startswith(str(tmp_path / "cache")) for line in said[:2]) and said[2] == "1"
    assert "None" in python("import os; print(os.environ.get('UV_OFFLINE'))", network=True).said


def test_says_where_nothing_holds_it(monkeypatch):
    monkeypatch.setattr(checks, "MAC", False)
    assert "can do whatever you can" in checks.not_held()
    monkeypatch.setattr(checks, "MAC", True)
    assert checks.not_held() == ""


# What the sandbox holds it to


@pytest.fixture
def refused(run, tree):
    """The command fails, and for the reason that it isn't allowed."""

    def check(command, **more):
        ran = run(command, **more)
        assert ran.code and "not permitted" in ran.said, f"{command}: {ran}"

    return check


@only_on_a_mac
@pytest.mark.unheld
def test_writes_only_in_its_worktree(run, refused, tree, tmp_path):
    assert run("echo hi > made && mkdir -p a/b && echo hi > a/b/c && echo hi > $TMPDIR/x").passed
    assert (tree / "a" / "b" / "c").read_text() == "hi\n"
    refused("echo hi > ../beside")
    refused("echo hi > ~/beside")
    assert not (tmp_path / "beside").exists()


@only_on_a_mac
@pytest.mark.unheld
def test_cannot_send_ae_to_another_repo(refused, tree):
    """The git that ae runs there later would run what that one's settings say."""
    refused("echo gitdir: mine > .git")
    refused("rm .git")
    refused("mv .git away")
    refused('mv "$PWD" "$TMPDIR/away"')
    assert (tree / ".git").read_text() == "gitdir: elsewhere\n"


@only_on_a_mac
@pytest.mark.unheld
@pytest.mark.parametrize("network", [False, True])
def test_cannot_read_sign_ins_or_what_ae_keeps(network, refused, run, home, tree):
    for place in (home / ".ssh", home / ".config" / "gh", settings.config_dir(), settings.data_dir()):
        place.mkdir(parents=True, exist_ok=True)
        (place / "one").write_text("secret", encoding="utf-8")
        refused(f'cat "{place / "one"}"', network=network)
    refused("cat ~/.SSH/one", network=network)
    refused("ln ~/.ssh/one here", network=network)
    refused("ln -s ~/.ssh there; cat there/one", network=network)
    for name in (".env", ".env.local", ".env.production"):
        (tree / name).write_text("KEY=secret", encoding="utf-8")
        refused(f"cat {name}", network=network)
    (tree / ".env.example").write_text("KEY=\n", encoding="utf-8")
    assert run("cat .env.example && echo KEY=1 > $TMPDIR/.env && cat $TMPDIR/.env").said == "KEY=\nKEY=1"


@only_on_a_mac
@pytest.mark.unheld
def test_cannot_have_another_program_do_it(run, tmp_path):
    """launchd and other programs aren't in the sandbox."""
    label = f"ae-test-{os.getpid()}"
    run(f'launchctl submit -l {label} -- /usr/bin/touch "{tmp_path / "escaped"}"')
    run(f"""osascript -e 'do shell script "touch \\"{tmp_path / 'escaped'}\\""'""")
    listed = subprocess.run(["launchctl", "list"], capture_output=True, text=True).stdout
    if label in listed:
        subprocess.run(["launchctl", "remove", label])
    assert label not in listed and not (tmp_path / "escaped").exists()
    assert not run("osascript -e 'tell application \"Finder\" to count windows'").passed


TALKS = """
import os, socket
server = socket.create_server(("127.0.0.1", 0))
socket.create_connection(server.getsockname()).close()
own = socket.socket(socket.AF_UNIX)
own.bind(os.environ["TMPDIR"] + "/own")
own.listen()
socket.socket(socket.AF_UNIX).connect(os.environ["TMPDIR"] + "/own")
print("talked")
# An address that nobody has, so nothing is sent anywhere. Refused is another error than no answer.
far = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    far.connect(("192.0.2.1", 9))
    far.send(b"x")
    print("far")
except PermissionError:
    print("no further")
except OSError as error:
    print("far", error)
"""


@only_on_a_mac
@pytest.mark.unheld
def test_talks_on_this_laptop_and_no_further_unless_that_was_agreed(python):
    assert python(TALKS).said.split("\n")[:2] == ["talked", "no further"]
    said = python(TALKS, network=True).said
    assert said.startswith("talked\nfar"), said


@only_on_a_mac
@pytest.mark.unheld
def test_cannot_talk_to_another_program_through_its_socket(python, tmp_path_factory, monkeypatch):
    """Such as Docker's, or one that holds keys."""
    import socket

    place = tmp_path_factory.mktemp("s") / "s"
    with socket.socket(socket.AF_UNIX) as other:
        monkeypatch.chdir(place.parent)  # its whole path is too long for this
        other.bind("s")
        other.listen()
        code = f"import os, socket\nos.chdir({str(place.parent)!r})\nsocket.socket(socket.AF_UNIX).connect('s')"
        for network in (False, True):
            assert "PermissionError" in python(code, network=network).said
