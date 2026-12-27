"""What a pull request has to pass, by what it changes (`scripts/checks/needs.py`)."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "checks" / "needs.py"
needs = runpy.run_path(str(SCRIPT))
look, rule_for, by_its_marks = needs["look"], needs["rule_for"], needs["by_its_marks"]


def test_every_file_has_a_rule(git):
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard", cwd=REPO).split("\0")
    names = [name for name in names if name and (REPO / name).is_file()]
    assert len(names) > 100
    without = [name for name in names if not (rule_for(name) or by_its_marks(name, ""))]
    assert without == [], "Add these to RULES in scripts/checks/needs.py"


@pytest.mark.parametrize(
    ("name", "needed"),
    [
        ("docs/drawings/1/v1.html", set()),
        ("README.md", set()),
        ("src/ae/skill/ae-lead/SKILL.md", set()),  # agents follow it, and tests go by it
        ("src/ae/errors.py", set()),
        ("src/ae/service/known.py", set()),
        ("src/ae/service/web.py", {"windows"}),
        ("src/ae/sessions/codex.py", {"windows"}),
        ("src/ae/sessions/program.py", {"windows", "mac"}),
        ("src/ae/process.py", {"windows", "mac"}),
        ("install.sh", {"windows", "mac", "install"}),
        ("pyproject.toml", {"windows", "mac", "install"}),
        ("src/ae/worktrees.py", {"everything"}),
        ("src/ae/projects.py", {"everything"}),  # what the owner agreed to, tested in Setup
        ("src/ae/terminals/cmux.py", {"everything"}),
        (".github/workflows/checks.yml", {"windows", "mac", "everything"}),
        ("scripts/checks/needs.py", {"windows", "mac", "everything"}),
        ("src/ae/something_new.py", {"everything"}),
        ("something.new", {"everything"}),
        ("tests/something_new.py", {"everything"}),
    ],
)
def test_what_a_file_needs(name, needed):
    assert look(name, "", ["x = 1"])[0] == needed


def test_a_file_with_no_rule_says_so():
    assert look("something.new", "", [])[1] == "no rule names it"


@pytest.mark.parametrize(
    ("text", "needed"),
    [
        ("def test_a(): pass", set()),
        ("@pytest.mark.slow", {"windows"}),
        ('[pytest.mark.slow, pytest.mark.skipif(sys.platform == "win32")]', {"windows", "mac"}),
        ('pytestmark = pytest.mark.skipif(sys.platform == "linux")', {"windows", "mac"}),
        ("pytestmark = pytest.mark.git", {"everything"}),
        ("@pytest.mark.skipif(True, reason='x')", {"windows"}),
        ("pytestmark = [pytest.mark.slow, pytest.mark.old]", {"everything"}),
    ],
)
def test_a_test_file_goes_by_its_marks(text, needed):
    assert look("tests/test_new.py", text, [])[0] == needed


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
        'print("\\u2713")', "git('worktree', 'add')", "ThreadingHTTPServer(('127.0.0.1', 0))",
    ],
)
def test_words_that_differ_between_systems_need_windows(line):
    assert "windows" in look("src/ae/errors.py", "", ["x = 1", line])[0]


@pytest.mark.parametrize(
    "line",
    ["os.killpg(group, 9)", "subprocess.Popen(args)", "Popen(args, start_new_session=True)",
     'if sys.platform == "darwin":', "program.kill()"],
)
def test_ending_programs_and_what_only_a_mac_does_need_a_mac(line):
    assert look("src/ae/errors.py", "", [line])[0] == {"windows", "mac"}


@pytest.mark.parametrize("line", ["said.replace('a', 'b')", "# a significant block", "clock = signed"])
def test_words_that_only_look_alike_need_nothing_more(line):
    assert look("src/ae/errors.py", "", [line])[0] == set()


def test_words_in_what_agents_read_need_nothing_more():
    assert look("src/ae/skill/ae-lead/SKILL.md", "", ["Each task has a worktree"])[0] == set()


def test_the_installers_own_tests_need_a_mac_and_windows():
    """Linux skips all of them, and Windows those of the Mac's script."""
    text = (REPO / "tests" / "test_install.py").read_text(encoding="utf-8")
    assert look("tests/test_install.py", text, [])[0] == {"windows", "mac"}


def test_words_in_a_document_need_nothing():
    assert look("README.md", "", ["Set os.environ, and chmod it on macOS"])[0] == set()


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
    assert json.loads(told["needed"]) == ["checks", "windows", "mac"]


def test_a_test_that_was_deleted_goes_by_the_marks_it_had(pull_request, repo, git):
    commit(git, repo, {"tests/test_a.py": "pytestmark = pytest.mark.old\n"})
    _, told = pull_request({"tests/test_a.py": None})
    assert json.loads(told["needed"]) == ["checks", "everything"]


def test_before_pushing_it_goes_by_what_was_committed_here(pull_request, repo, git):
    git("branch", "there", cwd=repo)
    pull_request({"src/ae/process.py": "x = 1\n"})
    git("switch", "there", cwd=repo)
    commit(git, repo, {"something.new": "x\n"})  # main moved on
    git("switch", "change", cwd=repo)
    _, told = pull_request.run(repo, "there")
    assert json.loads(told["needed"]) == ["checks", "windows", "mac"]


def test_an_awkward_name_is_still_seen(pull_request):
    done, told = pull_request({"src/ae/é [1].py": "x = 1\n"})
    assert json.loads(told["needed"]) == ["checks", "everything"]
    assert "é [1].py" in done.stdout


def test_installing_is_not_asked_for_twice(pull_request):
    _, told = pull_request({"install.sh": "x\n", "something.new": "x\n"})
    assert json.loads(told["needed"]) == ["checks", "windows", "mac", "everything"]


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
