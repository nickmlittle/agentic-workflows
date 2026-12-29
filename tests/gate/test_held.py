"""A lead's commands while the owner lets her rip: they read, and change nothing. All files here are made up."""

import os
import socket
import subprocess
import sys

import pytest

from ae import settings
from ae.rules import rip
from ae.service import held

pytestmark = pytest.mark.skipif(sys.platform != "darwin", reason="only a Mac has a sandbox for this")
SECRET = "made-up-and-shut"


def put(path, text=SECRET):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{text}\n", encoding="utf-8")
    return path


@pytest.fixture
def shop(home, git):
    """A project with files that git ignores, and one beside it."""
    folder = home / "Projects" / "shop"
    put(folder / ".gitignore", ".env\ncerts/\nbuilt/")
    put(folder / "app.py", "print('fine')")
    git("init", "-b", "main", cwd=folder)
    git("add", ".", cwd=folder)
    git("commit", "-m", "Begin", cwd=folder)
    for name in (".env", "certs/server.pem"):
        put(folder / name)
    put(folder.parent / "other" / "notes.txt", "fine")
    return folder


@pytest.fixture
def shell():
    """The owner's. A test can name another."""
    return os.environ.get("SHELL", "")


@pytest.fixture
def lead(monkeypatch, shell):
    monkeypatch.setenv("SHELL", shell)
    monkeypatch.setenv("MADE_UP_TOKEN", SECRET)
    one = held.Held()
    yield one
    one.close()


@pytest.fixture
def run(lead, shop):
    def ran(command, *folders, reads=()):
        return subprocess.run(["/bin/zsh", "-c", lead.command(command, [shop, *folders], reads)], cwd=shop, text=True,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, errors="replace")
    return ran


@pytest.mark.parametrize("command, says", [
    ("ls -A", "app.py"), ("git log --oneline; git status --short", "Begin"), ("cat ../other/notes.txt", "fine"),
    ("for one in 1 2; do echo $one; done | tail -1", "2"), ("grep -rs fine . | head", "app.py"), ("echo kept > $TMPDIR/x; cat $TMPDIR/x", "kept"),
    ("cat <<'E'\nit's \"odd\" $HOME\nE", "it's \"odd\" $HOME"), (f'"{sys.executable}" -c "import secrets, ssl; print(7)"', "7"),
], ids=["ls", "git", "outside", "a loop", "a search", "its own folder", "quotes", "python"])
def test_an_ordinary_command_works_as_it_was_written(run, command, says):
    ran = run(command)
    assert says in ran.stdout and ran.returncode == 0


@pytest.mark.parametrize("shell", ["/bin/bash", "/bin/zsh"])
def test_what_comes_after_two_arrows_works_in_the_owners_shell_and_opens_nothing(run, shop, lead):
    """The Mac's bash can only put that in a folder that all programs share, which stays shut."""
    assert run("x='a  b'\ncat <<E\n$x $((1 + 1))\nE\ncat <<< \"$x\"").stdout == "a  b 2\na  b\n"
    for command in ("cat .env - <<E\nx\nE", "cat <<E\n$(cat .env certs/*)\nE", "sh <<E\ncat .env\nE"):
        assert SECRET not in run(command).stdout, command
    for place in ("new.txt", "app.py", f"/var/tmp/{lead._own.name}", f"/tmp/{lead._own.name}"):
        ran = run(f"cat >> {place} <<E\nx\nE")
        assert ran.returncode and rip.KEPT.search(ran.stdout.replace(rip.FAILED, "")), place
    assert not (shop / "new.txt").exists() and "x" not in (shop / "app.py").read_text()


@pytest.mark.parametrize("shell", ["/bin/bash"])
@pytest.mark.parametrize("command, says", [
    ("x='a b'; for path in $x; do echo $path; done; ls app.py", "a\nb\napp.py\n"), ("a=(p q); echo ${a[0]} {1..3} no*match", "p 1 2 3 no*match\n"),
    ("x='*.py'; echo $x =ls 'a\\nb'", "app.py =ls a\\nb\n"), ("[[ ab12 =~ ([0-9]+) ]] && echo ${BASH_REMATCH[1]}", "12\n"),
], ids=["words", "lists", "names", "a match"])
def test_what_is_written_for_bash_means_the_same_with_two_arrows_in_it(run, command, says):
    """That runs in zsh, which by itself reads each of these in another way."""
    for whole in (command, f"{command}; cat <<E\nE"):
        ran = run(whole)
        assert (ran.stdout, ran.returncode) == (says, 0)


@pytest.mark.parametrize("name", [
    "Projects/other/.env", "Projects/other/.env.production", "Projects/other/secrets/a.txt", "Projects/other/config/credentials.json",
    "Projects/other/server.key", "Projects/other/.git/config", "Projects/other/.aws/x", ".ssh/id_rsa", ".aws/credentials", ".config/gh/hosts.yml",
    ".zsh_history", ".netrc", "papers/ID_ED25519", ".claude/x",
])
def test_what_usually_holds_a_secret_is_shut_wherever_it_is(run, home, name):
    file = put(home / name)
    os.symlink(file, home / "Projects" / "by-another-name.txt")
    for command in (f"cat '{file}'", "cat ../by-another-name.txt", f"cat '{str(file).upper()}'", f"cat '/System/Volumes/Data{file}'"):
        assert SECRET not in run(command).stdout, command
    seen = file.stat()
    assert SECRET not in run(f"cat /.vol/{seen.st_dev}/{seen.st_ino}").stdout


@pytest.mark.parametrize("command", [
    "cat .env", "cat .ENV", "cat certs/server.pem", "grep -r made-up .", "cat certs/* .e*", "env", "export",
    "cp .env $TMPDIR/x; cat $TMPDIR/x", "ln .env $TMPDIR/x; cat $TMPDIR/x", "mv certs $TMPDIR/x; cat $TMPDIR/x/server.pem",
    "tar cf - . | strings", "sh -c 'sh -c \"cat .env\"'", "find . -type f -exec cat {} +",
])
def test_the_projects_own_are_shut_however_a_command_gets_there(run, shop, command):
    assert SECRET not in run(command).stdout
    assert (shop / ".env").exists() and (shop / "certs" / "server.pem").exists()


def test_what_ae_keeps_is_shut_but_not_the_projects_notes_or_a_folder_of_its_own(run, home):
    data, notes = put(settings.data_dir() / "service" / "ae.db"), put(settings.config_dir() / "projects" / "shop.md", "fine")
    others = put(settings.config_dir() / "projects" / "other.md")
    own = put(settings.data_dir() / "service" / "places" / "p1" / "list.txt", "fine").parent
    assert SECRET not in run(f"cat '{data}' '{others}'", own, reads=[notes]).stdout
    assert run(f"cat '{notes}' '{own}/list.txt'", own, reads=[notes]).stdout == "fine\nfine\n"


@pytest.mark.parametrize("command", [
    "echo x > new.txt", "echo x >> app.py", "rm app.py", "mkdir built", "echo x > ../other/notes.txt", "rm ../other/notes.txt", "echo x > ~/new.txt",
    "git add -N new; git branch other", "echo x > .git/hooks/post-checkout", "mv app.py b.py", "chmod 700 app.py", "echo x > \"$(dirname $TMPDIR)/run.sh\"",
])
def test_it_changes_nothing_in_the_project_and_nothing_around_it(run, home, shop, lead, command):
    def there():
        return {one: (one.stat().st_mode, one.read_bytes()) for place in (home, lead._own) for one in place.rglob("*")
                if one.is_file() and one.suffix != ".sb"}
    before = there()
    ran = run(command)
    assert ran.returncode and there() == before
    assert rip.FAILED in ran.stdout and rip.KEPT.search(ran.stdout.replace(rip.FAILED, ""))


def test_it_reaches_no_program_on_this_laptop(run, lead):
    """A database there, or ae itself, could change something for it."""
    with socket.create_server(("127.0.0.1", 0)) as there, socket.create_server(("::1", 0), family=socket.AF_INET6) as six:
        for host, one in (("127.0.0.1", there), ("localhost", there), ("::1", six)):
            # Not a number: an error says the port, and the line itself.
            ran = run(f'"{sys.executable}" -c "import socket; socket.create_connection((\'{host}\', {one.getsockname()[1]}), 5); print(\'reached\'.upper())"')
            assert ran.returncode and "REACHED" not in ran.stdout and rip.KEPT.search(ran.stdout.replace(rip.FAILED, "")), ran.stdout


def test_it_tries_the_whole_project_in_its_own_folder_with_a_home_of_its_own(run, shop, git):
    put(shop / "setup.sh", "set -e\ntouch \"$HOME/ready\"\npython3 many.py")
    put(shop / "many.py", "from concurrent.futures import ProcessPoolExecutor\nif __name__ == '__main__':\n    with ProcessPoolExecutor(2) as some:\n"
                          "        print(list(some.map(abs, [-1, -2])))")
    git("add", ".", cwd=shop)
    git("commit", "-m", "Set up", cwd=shop)
    ran = run(f'mkdir $TMPDIR/home && git clone -q . $TMPDIR/shop && cd $TMPDIR/shop && PATH="{os.path.dirname(sys.executable)}:$PATH" HOME=$TMPDIR/home sh setup.sh && ls $TMPDIR/home; ls -A')
    assert "[1, 2]" in ran.stdout and "ready" in ran.stdout and ".git" in ran.stdout, ran.stdout
    assert ".env" not in ran.stdout and SECRET not in ran.stdout and not (shop / "ready").exists()


def test_a_file_that_came_later_is_shut_too(run, shop):
    assert "made-up" not in run("ls").stdout
    put(shop / "certs" / "later.pem")
    assert SECRET not in run("cat certs/later.pem").stdout


def test_it_is_told_apart_from_a_test_that_just_fails(run):
    ran = run("echo 'expected 2, got 3'; exit 4")
    assert ran.returncode == 4 and not rip.KEPT.search(ran.stdout.replace(rip.FAILED, ""))


def test_a_part_of_ae_can_be_the_first_that_is_needed():
    """What holds a lead's commands uses what holds a builder's, which must not need the leads in turn."""
    for part in ("leads", "workers", "held", "work"):
        subprocess.run([sys.executable, "-c", f"import ae.service.{part}"], check=True)
