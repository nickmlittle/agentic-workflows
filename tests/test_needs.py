"""What a pull request has to pass, by what it changes (`scripts/checks/needs.py`)."""

import ast
import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "checks" / "needs.py"
sys.path.insert(0, str(SCRIPT.parent))  # it imports what is beside it
needs = runpy.run_path(str(SCRIPT))
look, rule_for, is_a_test_file = needs["look"], needs["rule_for"], needs["is_a_test_file"]


def new(text):
    """A file as `look` wants it, with every line changed."""
    return text, range(1, text.count("\n") + 2)


def needed(name, text):
    return look(name, new(text))[0]


def needed_for(line):
    """By its words alone, in a file that needs nothing more by itself. As code, so a line that
    opens a block gets one."""
    return needed("src/ae/errors.py", f"x = 1\n{line}{' pass' if line.endswith(':') else ''}\n")


def test_every_file_has_a_rule(git):
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=REPO).split("\0")
    names = [name for name in names if name and (REPO / name).is_file()]
    assert len(names) > 100
    without = [name for name in names if not (rule_for(name) or is_a_test_file(name))]
    assert without == [], "Add these to RULES in scripts/checks/needs.py"


@pytest.mark.parametrize(
    ("name", "wanted"),
    [
        ("docs/drawings/1/v1.html", set()),
        ("README.md", set()),
        ("src/ae/skill/ae-lead/SKILL.md", set()),  # agents follow it, and tests go by it
        ("src/ae/errors.py", set()),
        ("src/ae/service/known.py", set()),
        ("src/ae/service/web.py", {"windows"}),
        ("src/ae/service/schema.py", {"windows"}),
        ("src/ae/service/__init__.py", {"windows"}),
        ("src/ae/service/something_new.py", {"windows"}),
        ("src/ae/service/store.py", set()),  # goes by its words
        ("src/ae/sessions/__init__.py", {"windows"}),
        ("src/ae/sessions/claude.py", {"windows"}),
        ("src/ae/sessions/codex.py", {"windows"}),
        ("src/ae/sessions/program.py", {"windows"}),
        ("src/ae/process.py", {"windows"}),
        ("tests/test_session_programs.py", {"windows"}),
        ("tests/session_contract.py", set()),
        ("install.sh", {"windows", "install"}),
        ("pyproject.toml", {"windows", "install"}),
        ("src/ae/worktrees.py", {"everything"}),
        ("src/ae/projects.py", {"everything"}),  # what the owner agreed to, tested in Setup
        ("src/ae/terminals/cmux.py", {"everything"}),
        (".github/workflows/checks.yml", {"everything"}),
        ("scripts/checks/needs.py", {"everything"}),
        ("src/ae/something_new.py", {"everything"}),
        ("something.new", {"everything"}),
        ("tests/something_new.py", {"everything"}),
    ],
)
def test_what_a_file_needs(name, wanted):
    assert needed(name, "x = 1") == wanted


# What may be in `src/ae/rules/`, where nothing needs more than the fast check.
PLAIN = {
    "__future__", "abc", "ae.errors", "ae.rules", "collections", "collections.abc", "dataclasses", "enum",
    "functools", "itertools", "json", "math", "operator", "re", "string", "types", "typing",
}
OUTSIDE = {"open", "input", "print", "exec", "eval", "compile", "__import__"}


def from_outside(text):
    """What a file of rules has that isn't plain code. The time and a place are handed to it."""
    found = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            found |= {one.name for one in node.names}
        elif isinstance(node, ast.ImportFrom) and not node.level:
            found |= {f"ae.{one.name}" for one in node.names} if node.module == "ae" else {node.module}
        elif isinstance(node, ast.ImportFrom) and node.level > 1:
            found.add("." * node.level + (node.module or ""))
        elif isinstance(node, ast.Name) and node.id in OUTSIDE:
            found.add(node.id)
    return {name for name in found if name not in PLAIN and not name.startswith("ae.rules.")}


def test_the_new_engines_rules_have_nothing_from_outside():
    rules = sorted((REPO / "src" / "ae" / "rules").rglob("*.py"))
    found = {str(file): from_outside(file.read_text(encoding="utf-8")) for file in rules}
    assert {name: some for name, some in found.items() if some} == {}


@pytest.mark.parametrize(
    ("text", "found"),
    [
        ("import re\nfrom ae import errors\nfrom ae.rules.stages import after\nfrom . import stages", set()),
        ("import os.path", {"os.path"}),
        ("def a():\n    from pathlib import Path", {"pathlib"}),
        ("from ae import process, rules", {"ae.process"}),
        ("from ae.service import store", {"ae.service"}),
        ("from .. import settings", {".."}),
        ("import datetime, time", {"datetime", "time"}),
        ("open(name)", {"open"}),
    ],
)
def test_knows_what_comes_from_outside(text, found):
    assert from_outside(text) == found


def test_a_rule_needs_only_the_fast_check():
    assert needed("src/ae/rules/stages.py", "after = {'build': 'review'}") == set()


def test_a_file_with_no_rule_says_so():
    assert look("something.new", new(""))[1] == "no rule names it"


TEST = "def test_a():\n    assert 1\n"


@pytest.mark.parametrize(
    ("text", "wanted"),
    [
        (TEST, set()),
        (f"@pytest.mark.slow\n{TEST}", {"windows"}),
        (f'pytestmark = [pytest.mark.slow, pytest.mark.skipif(OLD == "3")]\n{TEST}', {"everything"}),
        (f'pytestmark = pytest.mark.skipif(OLD == "3")\n{TEST}', {"windows"}),
        (f"pytestmark = pytest.mark.git\n{TEST}", {"everything"}),
        (f"@pytest.mark.skipif(True, reason='x')\n{TEST}", {"windows"}),
        (f"pytestmark = [pytest.mark.slow, pytest.mark.old]\n{TEST}", {"everything"}),
        (f"class TestIt:\n    pytestmark = pytest.mark.slow\n    {TEST}".replace("\n    assert", "\n        assert"),
         {"windows"}),
        (f"long = pytest.mark.slow\n@long\n{TEST}", {"windows"}),
        ("@pytest.mark.parametrize('a', [1, pytest.param(2, marks=pytest.mark.slow)])\n"
         "def test_a(a):\n    assert a\n", {"windows"}),
        ("@pytest.mark.slow\ndef test_a(:", {"windows"}),  # not Python that can be read
    ],
)
def test_a_test_file_goes_by_its_marks(text, wanted):
    assert needed("tests/test_new.py", text) == wanted


MARKED = """\
import pytest

@pytest.fixture
def shop():
    return 1

@pytest.mark.slow
def test_long(shop):
    assert shop

def test_short(shop):
    assert shop == 1
"""


@pytest.mark.parametrize(
    ("line", "wanted"),
    [
        ("    assert shop == 1", set()),
        ("import pytest", {"windows"}),  # `Checks` may never load what needs it
        ("", set()),
        ("    assert shop", {"windows"}),
        ("@pytest.mark.slow", {"windows"}),
        ("    return 1", {"windows"}),  # the marked one uses it too
    ],
)
def test_a_changed_test_goes_by_its_own_marks_and_what_they_share_by_all(line, wanted):
    number = MARKED.split("\n").index(line) + 1
    assert look("tests/test_new.py", (MARKED, [number]))[0] == wanted


@pytest.mark.parametrize(
    "line",
    [
        "home = os.environ['HOME']", 'path.read_text(encoding="utf-8")', "import socket",
        "signal.signal(signal.SIGBREAK, stop)", "file.chmod(0o600)", "import subprocess",
        "with files.lock(path):", "os.replace(new, old)", "datetime.now(timezone.utc)",
        "time.sleep(1)", "server.shutdown()", 'if sys.platform == "win32":', "print('✓')",
        "run(['git', 'status'])", "if path.exists():", "new.replace(old)", "sleep(5)",
        "HTTPServer(at, Handler)", "server.bind(at)", "import msvcrt", "import ctypes",
        "_git(folder, 'status')", "folder.touch()", "shlex.split(command)", "sys.stdout.isatty()",
        "date.today()", "Path(text).is_absolute()", "path.relative_to(home)", "import termios",
        "locale.getlocale()", "perf_counter()", "said = 'a\\r\\n'",
        "os.killpg(group, 9)", "Popen(args, start_new_session=True)", "os.setsid()",
        'if sys.platform == "darwin":', "program.kill()",
        'print("\\u2713")', "git('worktree', 'add')", "ThreadingHTTPServer(('127.0.0.1', 0))",
        # What `store.py` and others that go by their words do
        "asyncio.run(talk())", "except OSError:", "except FileNotFoundError:", "except PermissionError:",
        "except ConnectionResetError:", "return f'{now:%-H}'", "assert done.returncode == 0",
        "run(given, timeout=5)", "shells = ['powershell']", "name = 'tool.exe'", "name = 'tool.cmd'",
        "self._changed.wait(1)", "self._changed.notify_all()", "file.close()", "db.execute('COMMIT')",
        "db.execute('BEGIN IMMEDIATE')", "db.execute('PRAGMA journal_mode = WAL')", "import pwd",
        "name = Path(command).name", "told = str(start.folder)",
    ],
)
def test_words_that_differ_between_systems_need_windows(line):
    assert needed_for(line) == {"windows"}


# (what the word is still for, what it no longer takes for that)
@pytest.mark.parametrize(
    ("still", "no_more"),
    [
        (["open(path)", "io.open(name, 'rb')", "open(\n    path,\n)", "path.open()", "(folder / name).open()"],
         ["agent = open()"]),
        (["threading.Thread(target=run)", "patch('threading.Event')", "asyncio.to_thread(stop)",
          "thread.start()", "for one in threads:", "asyncio.run_coroutine_threadsafe(a, b)"],
         ["ask('thread/start')", "told = begun['thread']['id']", "dict(threadId=1)", "given.get('threadId')"]),
        (["HTTPServer(at, Handler)", "self.server.closed", "server_close()", "class Server:",
          "serve_forever()", "ThreadingTCPServer(at)"],
         ["method == 'mcpServer/elicitation/request'", "given['serverName']", "tell('serverRequest/resolved')"]),
        (["import http.client", "at = f'http://{host}/'", "at = 'http://localhost'",
          "at = 'http://127.0.0.1:1'", "said = 'GET / HTTP/1.1'", "at = 'http://devbox:8080/'",
          "at = 'http://shop.example:8080/'"],
         ["how = 'See https://shop.example/docs'"]),
        (["said = '\\N{BULLET}'", "said = '\\u2713'", "said = '\\U0001f331'", "said = '\\xe9'", "'\\ud800'"],
         ["said = '\\nEverything worked'", "said = f'\\n{name}'"]),
    ],
)
def test_a_narrowed_word_still_finds_what_it_is_for(still, no_more):
    assert [line for line in still if needed_for(line) != {"windows"}] == []
    assert [line for line in no_more if needed_for(line)] == []


@pytest.mark.parametrize("line", ["said.replace('a', 'b')", "# a significant block", "clock = signed"])
def test_words_that_only_look_alike_need_nothing_more(line):
    assert needed_for(line) == set()


@pytest.mark.parametrize(
    "text",
    [
        "\n\nx = 1  # Windows waits for the lock, as os.replace does — see socket",
        '"""A server for a signal, on Windows."""',
        'def a():\n    """Sets os.environ\n\n    with chmod, on macOS.\n    """',
        'raise AeError("There is no server on this port.", "Start a thread.")',
        'raise AeError(f"There is no worktree {name}.") from error',
        'one.set_exception(AeError("The program was killed: a signal"))',
        'assert x, "the server is there"',
        "def test_a_server_with_a_lock_on_windows():\n    assert x",
    ],
)
def test_words_that_do_nothing_need_nothing_more(text):
    assert needed("src/ae/errors.py", text) == set()


@pytest.mark.parametrize(
    "text",
    [
        "#!/usr/bin/env python3",  # which a system goes by
        "# -*- coding: latin-1 -*-",
        'raise AeError("Can\'t — sorry")',  # it's printed
        'raise AeError("Can\'t \\u2014 sorry")',
        'def new():\n    """Start — help shows this."""',
        'raise AeError(f"There is no {os.environ[name]}.")',
        'raise AeError("There is no " + sys.platform)',
        "raise AeError('\\uFFFD')",
        "raise SystemExit(call(['git', 'status']))",
        "raise AeError(line.split('\\r\\n')[0])",
        "raise AeError(f'{x:>{shutil.get_terminal_size().columns}}')",
        "raise AeError(f'{now:%-H}')",
        "x = 1\nprint('a server')",  # any other text may do something
        'code = "import signal, time"',
        "os.environ[",  # not Python that can be read, so by its lines
        "# os.environ [\n(",
    ],
)
def test_words_that_may_do_something_still_count(text):
    assert needed("src/ae/errors.py", text) == {"windows"}


CALL = """\
said = subprocess.run(
    [
        "tool",
        name,
    ],
)
path.write(
    text,
    encoding=(
        chosen
    ),
)
plain(
    name,
)
"""


@pytest.mark.parametrize(
    ("line", "wanted"),
    [("        name,", {"windows"}), ("        chosen", {"windows"}), ("    text,", set()), ("    name,", set())],
)
def test_a_line_counts_as_part_of_what_it_is_passed_to(line, wanted):
    number = CALL.split("\n").index(line) + 1
    assert look("src/ae/errors.py", (CALL, [number]))[0] == wanted


@pytest.mark.parametrize(
    "first", ["long = pytest.mark.slow\npytestmark = long\n", "if OLD:\n    pytestmark = pytest.mark.slow\n"]
)
def test_a_changed_test_goes_by_the_marks_of_its_file_too(first):
    text = first + TEST
    assert look("tests/test_new.py", (text, [text.count("\n")]))[0] == {"windows"}


def test_words_in_what_agents_read_need_nothing_more():
    assert needed("src/ae/skill/ae-lead/SKILL.md", "Each task has a worktree") == set()


def test_the_installers_own_tests_need_windows():
    """Linux skips all of them. Those of the Mac's script run on the owner's."""
    text = (REPO / "tests" / "test_install.py").read_text(encoding="utf-8")
    assert needed("tests/test_install.py", text) == {"windows"}


def test_words_in_a_document_need_nothing():
    assert needed("README.md", "Set os.environ, and chmod it on macOS") == set()


# With a repo of its own, as GitHub makes it: main, with the pull request merged into it.


@pytest.fixture
def pull_request(repo, git, tmp_path):
    """Changes files on a branch, merges it as GitHub does, and says what the script told."""

    def make(files, main_too=None):
        git("switch", "-c", "change", cwd=repo)
        for name, text in files.items():
            path = repo / name
            if text is None:
                path.unlink()
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        git("add", "-A", cwd=repo)
        git("commit", "--allow-empty", "-m", "Change", cwd=repo)
        git("switch", "main", cwd=repo)
        if main_too:
            (repo / main_too).write_text("Someone else's\n", encoding="utf-8")
            git("add", "-A", cwd=repo)
            git("commit", "-m", "Main moved on", cwd=repo)
        git("merge", "--no-ff", "-m", "Merge", "change", cwd=repo)
        return run(repo)

    def run(folder, *args):
        output = tmp_path / "output"
        output.write_text("", encoding="utf-8")
        env = {**os.environ, "GITHUB_OUTPUT": str(output)}
        env.pop("GITHUB_STEP_SUMMARY", None)
        done = subprocess.run(
            [sys.executable, str(SCRIPT), *args], cwd=folder, env=env, capture_output=True, encoding="utf-8"
        )
        told = dict(line.split("=", 1) for line in output.read_text(encoding="utf-8").splitlines())
        return done, told

    make.run = run
    return make


def commit(git, repo, files):
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text, encoding="utf-8")
    git("add", "-A", cwd=repo)
    git("commit", "-m", "Before", cwd=repo)


def test_documents_only_need_no_tests(pull_request):
    _, told = pull_request({"README.md": "Hello\n", "docs/a.md": "os.environ\n"})
    assert json.loads(told["needed"]) == ["checks"]
    assert told["tests"] == "no"


def test_a_document_and_code_need_tests(pull_request):
    _, told = pull_request({"README.md": "Hello\n", "src/ae/errors.py": "x = 1\n"})
    assert json.loads(told["needed"]) == ["checks"]
    assert told["tests"] == "yes" and told["getting_ready"] == "no"


def test_what_main_changed_meanwhile_does_not_count(pull_request):
    _, told = pull_request({"src/ae/errors.py": "x = 1\n"}, main_too="something.new")
    assert json.loads(told["needed"]) == ["checks"]


def test_only_the_lines_that_changed_count(pull_request, repo, git):
    commit(git, repo, {"src/ae/errors.py": "import socket\nx = 1\n"})
    _, told = pull_request({"src/ae/errors.py": "import socket\nx = 2\n"})
    assert json.loads(told["needed"]) == ["checks"]


def test_a_line_taken_out_counts(pull_request, repo, git):
    commit(git, repo, {"src/ae/errors.py": "import socket\nx = 1\n"})
    _, told = pull_request({"src/ae/errors.py": "x = 1\n"})
    assert json.loads(told["needed"]) == ["checks", "windows"]


def test_a_file_that_moved_counts_where_it_was_too(pull_request, repo, git):
    text = "x = 1\n" * 50
    commit(git, repo, {"src/ae/process.py": text})
    _, told = pull_request({"src/ae/process.py": None, "src/ae/errors.py": text})
    assert json.loads(told["needed"]) == ["checks", "windows"]


def test_a_test_that_was_deleted_goes_by_the_marks_it_had(pull_request, repo, git):
    commit(git, repo, {"tests/test_a.py": "pytestmark = pytest.mark.old\n"})
    _, told = pull_request({"tests/test_a.py": None})
    assert json.loads(told["needed"]) == ["checks", "windows", "everything"]


def test_before_pushing_it_goes_by_what_was_committed_here(pull_request, repo, git):
    git("branch", "there", cwd=repo)
    pull_request({"src/ae/process.py": "x = 1\n"})
    git("switch", "there", cwd=repo)
    commit(git, repo, {"something.new": "x\n"})  # main moved on
    git("switch", "change", cwd=repo)
    _, told = pull_request.run(repo, "there")
    assert json.loads(told["needed"]) == ["checks", "windows"]


def test_an_awkward_name_is_still_seen(pull_request):
    done, told = pull_request({"src/ae/é [1].py": "x = 1\n"})
    assert json.loads(told["needed"]) == ["checks", "windows", "everything"]
    assert "é [1].py" in done.stdout


def test_everything_needs_windows_too_and_has_installing_in_it(pull_request):
    """On a pull request, `everything` leaves out what `windows` runs."""
    _, told = pull_request({"install.sh": "x\n", "something.new": "x\n"})
    assert json.loads(told["needed"]) == ["checks", "windows", "everything"]


def test_a_change_to_the_dependencies_may_be_why_getting_ready_fails(pull_request):
    _, told = pull_request({"pyproject.toml": "x\n"})
    assert told["getting_ready"] == "yes"


def test_it_fails_and_says_nothing_if_nothing_changed(pull_request):
    done, told = pull_request({})
    assert done.returncode and told == {}
    assert "Can't tell what changed" in done.stderr


def test_it_fails_and_says_nothing_without_the_merge_that_github_makes(pull_request, repo):
    done, told = pull_request.run(repo)
    assert done.returncode and told == {}
    assert "Can't tell what changed" in done.stderr
