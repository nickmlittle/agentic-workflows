"""What the workflows on GitHub have to keep to, for `Ready to merge` to be right."""

import ast
import re
import runpy
import sys
from itertools import combinations
from pathlib import Path

import conftest
import pytest

REPO = Path(__file__).resolve().parents[1]
FOLDER = REPO / ".github" / "workflows"
WORKFLOWS = sorted(FOLDER.glob("*.yml"))
ready = runpy.run_path(str(REPO / "scripts" / "checks" / "ready.py"))
sys.path.insert(0, str(REPO / "scripts" / "checks"))  # it imports what is beside it
needs = runpy.run_path(str(REPO / "scripts" / "checks" / "needs.py"))


def jobs(path):
    """The text of each job, by its id."""
    text = path.read_text(encoding="utf-8").split("\njobs:\n")[1]
    found = re.split(r"^  ([\w-]+):\n", text, flags=re.M)[1:]
    return dict(zip(found[::2], found[1::2]))


def steps(job):
    """Each step of a job: its name, and its text."""
    parts = re.split(r"^      - ", job.partition("\n    steps:\n")[2], flags=re.M)[1:]
    return [(re.match(r"name: (.+)", part)[1] if part.startswith("name: ") else "", part) for part in parts]


CHECKS = jobs(FOLDER / "checks.yml")
EVERY_JOB = [
    pytest.param(job, id=f"{path.stem}-{name}") for path in WORKFLOWS for name, job in jobs(path).items()
]
EVERY_STEP = [step for job in EVERY_JOB for step in steps(job.values[0])]


def test_ready_to_merge_waits_for_every_job_and_always_runs():
    others = [name for name in CHECKS if name != "ready"]
    assert f"\n    needs: [{', '.join(others)}]\n" in CHECKS["ready"]
    assert "\n    if: ${{ always() }}\n" in CHECKS["ready"]  # or GitHub would count it as passed
    assert set(others) == set(ready["NAMES"]) == set(needs["JOBS"])


def test_the_jobs_are_called_what_ready_to_merge_looks_for():
    for name, called in ready["NAMES"].items():
        assert re.search(r"^    name: (.+)$", CHECKS[name], re.M)[1] == called


@pytest.mark.parametrize("name", [name for name in CHECKS if name not in ("checks", "ready")])
def test_each_job_runs_when_the_sorting_says_so_and_only_then(name):
    condition = f"contains(fromJSON(needs.checks.outputs.needed), '{name}')"
    assert f"\n    needs: checks\n    if: {condition}\n" in CHECKS[name]


def test_checks_leaves_out_its_tests_only_at_a_clear_no():
    conditions = re.findall(r"^        if: (.+)$", CHECKS["checks"], re.M)
    assert set(conditions) == {"steps.needs.outputs.tests != 'no'", "${{ !cancelled() && steps.needs.outcome == 'success' }}"}
    assert "\n    if:" not in CHECKS["checks"] and "continue-on-error" not in "".join(CHECKS.values())


def test_every_pull_request_is_checked():
    text = (FOLDER / "checks.yml").read_text(encoding="utf-8")
    assert "\non:\n  pull_request:\n\n" in text  # with no branches or paths left out


def test_only_a_pull_request_into_main_gets_the_name_that_main_asks_for():
    """A check stays with its commit, so one for another branch would count for main later."""
    main, other = ready["OWN_NAMES"]
    name = f"${{{{ github.base_ref == 'main' && '{main}' || '{other}' }}}}"
    assert main == "Ready to merge" and f"\n    name: {name}\n" in "\n" + CHECKS["ready"]


@pytest.mark.parametrize("job", EVERY_JOB)
def test_every_job_has_a_limit_and_names_its_steps(job):
    if "\n    uses: " not in job:
        assert "\n    timeout-minutes: " in job
        assert all(name for name, _ in steps(job))


def test_the_limit_for_checks_is_far_above_its_budget():
    """Or a slow machine would be taken for a test that hangs."""
    minutes = int(re.search(r"timeout-minutes: (\d+)", CHECKS["checks"])[1])
    budget = runpy.run_path(str(REPO / "scripts" / "checks" / "times.py"))["JOB"]
    assert 2 <= minutes <= 3 and minutes * 60 >= 4 * budget


def test_getting_ready_only_fetches_things():
    """If one of these fails, it's put down to GitHub. So none may run anything of ours."""
    fetches = {
        "Get the code": "uses: actions/checkout@",
        "Get uv": "uses: astral-sh/setup-uv@",
        "Get what the tests need": "run: uv sync\n",
        "Get VS Code": "run: choco install vscode --yes --no-progress\n",
    }
    assert set(fetches) == ready["GETTING_READY"]
    seen = set()
    for name, step in EVERY_STEP:
        if name in fetches:
            seen.add(name)
            assert fetches[name] in step and step.count("run:") + step.count("uses:") == 1
        else:
            assert "uses:" not in step, name
    assert seen == set(fetches)


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda path: path.stem)
def test_what_others_wrote_is_pinned_and_gets_no_password(path):
    text = path.read_text(encoding="utf-8")
    for action in re.findall(r"uses: (\S+)", text):
        assert action.startswith("./.github/workflows/") or re.search(r"@[0-9a-f]{40}$", action)
    assert text.count("actions/checkout@") == text.count("persist-credentials: false")
    assert "pull_request_target" not in text and "secrets" not in text and ": write" not in text


EVERYTHING = jobs(FOLDER / "everything.yml")
A_PULL_REQUEST = "github.event_name == 'pull_request'"


def selected(job):
    """What the job's tests are chosen by: on a pull request, and otherwise."""
    (options,) = re.findall(r"pytest (.*)$", job, re.M)
    chosen = re.search(r"\$\{\{ " + re.escape(A_PULL_REQUEST) + r" && '(.*?)' \|\| '(.*?)' \}\}", options)
    pull_request, otherwise = chosen.groups() if chosen else (options, options)
    return [re.search('-m "(.+?)"', one)[1] if one else "" for one in (pull_request, otherwise)]


def takes(expression, marks):
    """Whether pytest runs a test with these marks."""
    names = {name: name in marks for name in ("old", "git", "slow", "timing")}
    return not expression or eval(expression, {}, names)


EVERY_MIX = [set(mix) for size in range(5) for mix in combinations(("old", "git", "slow", "timing"), size)]


def test_a_pull_request_that_needs_everything_runs_each_test_once():
    """`Checks` and `Windows` run then too, so `everything` has only what they leave out."""
    on_linux = selected(CHECKS["checks"])[0], selected(EVERYTHING["linux"])[0]
    on_windows = selected(CHECKS["windows"])[0], selected(EVERYTHING["windows-tests"])[0]
    for marks in EVERY_MIX:
        assert sum(takes(one, marks) for one in on_windows) == 1, marks
        # The terminal ae never ran on Linux.
        assert sum(takes(one, marks) for one in on_linux) == ("old" not in marks), marks


def test_without_a_pull_request_everything_leaves_out_no_test():
    for marks in EVERY_MIX:
        assert takes(selected(EVERYTHING["linux"])[1], marks) == ("old" not in marks)
        assert takes(selected(EVERYTHING["windows-tests"])[1], marks)
    assert re.findall(r"pytest (.*)$", EVERYTHING["mac"], re.M) == ["--durations=15"]
    for name in ("linux", "windows-tests", "install", "vscode"):
        assert "\n    if:" not in EVERYTHING[name]


def test_the_slow_tests_run_on_windows_whenever_it_is_needed():
    """So a change to a slow test can count on it: see `by_its_marks`."""
    assert takes(selected(CHECKS["windows"])[0], {"slow"})


# Macs and the newest Python: each night and before a release only.


def test_a_mac_is_only_used_when_asked_for():
    """GitHub's can be a long wait. Before merging, the owner's own Mac stands in for them."""
    with_macs = {
        (path.stem, name) for path in WORKFLOWS for name, job in jobs(path).items() if "macos" in job
    }
    assert with_macs == {
        ("everything", "mac"), ("everything", "timing"), ("install", "install"), ("release", "upgrade")
    }
    for name in ("mac", "timing"):
        assert "\n    if: inputs.thorough\n" in EVERYTHING[name]
    install = jobs(FOLDER / "install.yml")["install"]
    systems = """${{ fromJSON(inputs.macs && '["macos-latest", "windows-latest"]' || '["windows-latest"]') }}"""
    assert f"\n        os: {systems}\n" in install and install.count("macos") == 1
    assert "\n      macs: ${{ inputs.thorough == true }}\n" in EVERYTHING["install"]


def test_a_pull_request_asks_for_no_macs_and_no_second_python():
    """Both are left out unless asked for, so it may hand nothing on."""
    for name in ("install", "everything"):
        assert "\n    uses: ./" in CHECKS[name] and "with:" not in CHECKS[name]


def test_there_is_one_python_unless_more_is_asked_for():
    both = """${{ fromJSON(inputs.thorough && '["3.10", "3.13"]' || '["3.10"]') }}"""
    for name in ("linux", "mac", "windows-tests"):
        assert f"\n        python: {both}\n" in EVERYTHING[name]
    for name, step in EVERY_STEP:
        if name == "Get uv":
            (version,) = re.findall(r"python-version: (.+?)(?: #.*)?$", step, re.M)
            assert version in ('"3.10"', "${{ matrix.python }}")


def test_only_a_night_a_release_or_someone_by_hand_asks_for_more():
    asks = {path.stem for path in WORKFLOWS if "thorough: true" in path.read_text(encoding="utf-8")}
    assert asks == {"nightly", "release"}
    text = (FOLDER / "everything.yml").read_text(encoding="utf-8")
    assert text.count("\n        default: false\n") == 2  # called by a workflow, and by hand
    assert "\n        default: false\n" in (FOLDER / "install.yml").read_text(encoding="utf-8")


def test_a_night_says_that_it_was_one():
    """GitHub puts no cross on a commit for it, so it has to stand out among main's runs."""
    assert "\nrun-name: The night's run " in (FOLDER / "nightly.yml").read_text(encoding="utf-8")


def test_only_a_real_mark_keeps_a_file_from_being_loaded():
    """`conftest.py` goes by the text, which is quick. Here it's compared with the code."""
    for path in (REPO / "tests").glob("test_*.py"):
        text = path.read_text(encoding="utf-8")
        marks = [
            ast.unparse(line.value) for line in ast.parse(text).body
            if isinstance(line, ast.Assign) and ast.unparse(line.targets[0]) == "pytestmark"
        ]
        assert bool(conftest.OLD.search(text)) == ("pytest.mark.old" in " ".join(marks)), path.name


def test_the_privacy_check_after_merging_is_not_for_a_tag():
    """A new tag has no commit before it to start from."""
    job = EVERYTHING["privacy"]
    assert "\n    if: github.event_name == 'push' && github.ref == 'refs/heads/main'" in job
