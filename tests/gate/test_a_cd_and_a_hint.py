"""247: on Windows no sandbox holds what a builder runs, and the owner was asked about every few seconds. These are the commands that
it really asked about, with other names. All begin with a `cd` to the folder that it's in already."""

import subprocess
import sys

import pytest
from test_worker_limits import start  # noqa: F401

from ae.service import here

CD = "cd FOLDER; "
IGNORED = "git check-ignore -v review-local/x.png screenshots/x.png tmp/x; "
BROWSERS = ('which chrome google-chrome msedge 2>&1 | head; ls "/c/Program Files/Google/Chrome/Application" 2>/dev/null | head -3; '
            'ls "/c/Program Files (x86)/Microsoft/Edge/Application" 2>/dev/null | head -3')
WHOLE = f"{CD}{IGNORED}sed -n 20,32p app/import/views.py; {BROWSERS}"
FIXTURE = """cat > docs/design/review-local/serve_fixture.py <<'EOF'
import json
print(json.dumps({"a": 1, 'b': [2]}))
EOF"""
LOOP = ("""for e in tea milk; do mkdir -p docs/design/review-local/fx/parts/$e/tests; cp parts/$e/tests/cases.toml docs/design/review-local/fx/parts/$e/tests/; """
        """grep -o 'id = "[A-Z]*-TRY-0[01][0-9]"' parts/$e/tests/cases.toml | head -4; done; """
        r"""curl -s -X POST localhost:8791/api/things/session -o /dev/null -w "%{http_code}\n" """).strip()
GOES = (
    "cd FOLDER && sed -n 25,35p src/app.py", "cd FOLDER && git status --short", "cd FOLDER", 'cd "FOLDER"; ls',
    f"{CD}{IGNORED}sed -n 20,32p app/import/views.py; which chrome google-chrome msedge 2>&1 | head",
    f"{CD}git check-ignore -v docs/design/review-local/a.png docs/design/x.local.png; mkdir -p docs/design/review-local",
    f'{CD}grep -n "overview" app/serve/server.py | head -5; mkdir -p docs/design/review-local/fx',
)


@pytest.fixture
def its(start, tree):  # noqa: F811
    (tree / "src" / "deep").mkdir(parents=True)
    limits = start(standing=("npm test",)).limits

    class Its:
        def goes(self, command, begins=".", powershell=False):
            return limits.unasked(self.named(command), powershell, str(tree / begins) if begins else "")

        def told(self, command, begins="."):
            return limits.instead(self.named(command), False, str(tree / begins) if begins else "")

        def named(self, command):
            return command.replace("FOLDER", tree.as_posix())
    return Its()


@pytest.mark.parametrize("command", GOES)
def test_what_only_looks_or_makes_a_folder_goes_after_a_cd_to_its_own_folder(its, command):
    assert its.goes(command) and its.goes(command, "src/deep")
    assert not its.goes(command, "")  # nobody knows where that shell is


def test_it_goes_by_where_the_shell_is_by_then(its):
    assert its.goes("cd src && sed -n 25,35p app.py") and its.goes("cd deep && ls", "src") and its.goes("cd ../.. && ls", "src/deep")
    assert not its.goes("cd deep && ls") and not its.goes("cd ../.. && ls", "src")


def test_the_hint_names_what_is_in_the_way_and_only_the_second_time_is_the_owners(its):
    assert not its.goes(WHOLE)
    told = its.told(WHOLE)
    assert "In the way: `ls /c/Program Files/Google/Chrome/Application`, `ls /c/Program Files (x86)/Microsoft/Edge/Application`. What else" in told
    assert "check-ignore" not in told and "which" not in told
    assert its.told(WHOLE) == ""
    assert its.told(WHOLE.replace(CD, "").replace("; ", ";  ")) == ""  # the same without its `cd`


def test_a_file_written_by_a_command_is_for_its_own_tool(its):
    command = f'{CD}grep -n "overview" app/serve/server.py | head -5; mkdir -p docs/design/review-local/fx; {FIXTURE}'
    assert not its.goes(command)
    assert "Write files with your own tool for that, which asks nobody." in its.told(command)
    assert "Write files" not in its.told("ls /etc 2>/dev/null; git log 2>&1") and "Write files" not in its.told("grep -c 'a > b' src")


def test_a_loop_is_to_be_written_out_and_a_post_is_the_owners_when_it_comes_back(its):
    assert not its.goes(CD + LOOP)
    assert "one plain command at a time, written out: without a loop, a variable or a script" in its.told(CD + LOOP)
    post = LOOP[LOOP.index("curl"):]
    assert not its.goes(post)
    assert its.told(post) and its.told(post) == ""


def test_a_script_in_a_command_never_goes(its):
    for command in ("""python -c "print({'a': 1})\"""", "node -e '1'", "python - <<'EOF'\nprint(1)\nEOF", "powershell -Command ls", "bash -c ls"):
        assert not its.goes(command) and not its.goes(f"cd FOLDER && {command}")
        assert "belongs in a test" in its.told(command)


def test_installing_and_the_first_yes_to_tests_are_asked_at_once(its):
    for command in ("npm install", "cd FOLDER && npm install", "python -m pytest tests", "cd FOLDER; python -m pytest -q"):
        assert not its.goes(command) and its.told(command) == "", command


@pytest.mark.parametrize("command", [
    "cd .. && ls", "cd FOLDER/.. && ls", "cd FOLDER-2; ls", "cd /; ls", "cd none; ls", "cd src || ls", "cd src/app.py; ls", "cd FOLDER; rm a", "cd src; cat ../../x",
    "cd FOLDER; cd src; rm a", "ls; cd src; ls", "cd src; git commit -m x > a", "cd .git; ls ../..", "cd src & rm a"])
def test_nothing_else_goes_with_a_cd(its, tree, command):
    (tree / "src" / "app.py").write_text("made up")
    (tree.parent / "shop-1-2").mkdir()
    assert not its.goes(command)


def test_a_shut_file_stays_shut_from_wherever_it_is_named(its, tree):
    (tree / "src" / ".env").write_text("made up")
    (tree / "src" / "credentials.json").write_text("made up")
    for command, begins in (("cd src && cat .env", "."), ("cat .env", "src"), ("cd FOLDER; cat src/.env", "."), ("cd FOLDER; cat src/.env", "src")):
        assert not its.goes(command, begins), command


def test_a_file_that_is_shut_by_its_place_is_so_after_a_cd(start, tree):  # noqa: F811
    (tree / "src").mkdir()
    (tree / "src" / "credentials.json").write_text("made up")
    unasked = start().limits.unasked
    assert unasked("cat credentials.json", False, str(tree))  # there's none here
    assert not unasked("cat credentials.json", False, str(tree / "src")) and not unasked("cd src; cat credentials.json", False, str(tree))


def test_a_yes_to_the_tests_is_for_the_projects_own_folder(its):
    assert its.goes("npm test") and its.goes("cd FOLDER && npm test", "src") and its.goes("npm test", "")
    assert not its.goes("cd src && npm test") and not its.goes("npm test", "src")
    assert "go back first, with `cd " in its.told("npm test", "src")


@pytest.mark.parametrize("bare", [False, True])
def test_git_in_another_repo_in_there_is_not_the_projects(its, tree, bare):
    """An agent can have written its settings, and those can make git run something."""
    subprocess.run(["git", "init", "-q", *(["--bare"] if bare else []), str(tree / "src")], check=True)
    for command in ("git status", "git add a", "git commit -m x"):
        assert its.goes(f"cd FOLDER && {command}") and not its.goes(f"cd src && {command}") and not its.goes(command, "src/deep"), command
    assert its.goes("cd src && ls")


def test_no_folder_is_made_where_it_may_not_write(its, tree):
    assert its.goes("mkdir -p docs/a") and its.goes("cd src && mkdir a")
    for command in ("mkdir -p .git/hooks", "mkdir .claude", "mkdir -p src/.git/objects", "mkdir -p ../a", "cd src && mkdir ../../a", "mkdir /a"):
        assert not its.goes(command), command


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs a right of its own there")
def test_a_link_leads_nowhere_else(its, tree):
    (tree.parent / "far").mkdir()
    (tree / "out").symlink_to(tree.parent / "far")
    (tree / "in").symlink_to(tree / "src" / "deep")
    assert not its.goes("cd out && ls") and not its.goes("mkdir out/a") and not its.goes("mkdir -p out/a/b")
    assert its.goes("cd in && ls") and not its.goes("cd in/.. && ls")  # a shell goes to one place, and other programs to another


def test_whole_paths_on_windows_as_each_shell_takes_them(tree, monkeypatch):
    went = []
    monkeypatch.setattr(here, "WINDOWS", True)
    monkeypatch.setattr(here, "_inside", lambda path, root: went.append(str(path)) or None)
    for command, powershell, to in (("cd /c/shop; ls", False, "c:/shop"), ("cd /c/shop; ls", True, None), ("cd /tmp; ls", False, None),
                                    ("cd C:/shop; ls", False, "C:/shop"), ("cd 'C:\\shop'; ls", False, "C:\\shop"), ("cd C:\\shop; ls", True, "C:\\shop")):
        went.clear()
        here._goes(tree, here.commands.goes_into(command, powershell)[0], tree, powershell)
        assert (went[0].endswith(to) if to else not went), command


@pytest.mark.skipif(sys.platform != "win32", reason="it's about the paths there")
def test_the_folder_by_its_whole_path_on_windows(its, tree):
    drive, rest = tree.as_posix()[0], tree.as_posix()[2:]
    assert its.goes(f"cd /{drive.lower()}{rest}; ls") and its.goes(f'cd "{tree}" && ls') and its.goes(f"cd {tree}; ls", powershell=True)
    assert not its.goes(f"cd {tree}; ls") and not its.goes(f"cd /{drive.lower()}{rest}; ls", powershell=True)
