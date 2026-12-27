"""What the workflows on GitHub have to keep to, for `Ready to merge` to be right."""

import ast
import re
import runpy
from pathlib import Path

import conftest
import pytest

REPO = Path(__file__).resolve().parents[1]
FOLDER = REPO / ".github" / "workflows"
WORKFLOWS = sorted(FOLDER.glob("*.yml"))
ready = runpy.run_path(str(REPO / "scripts" / "checks" / "ready.py"))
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


@pytest.mark.parametrize("job", ["windows", "mac"])
def test_what_checks_leaves_out_runs_on_the_other_systems(job):
    """So a change to a slow test can count on these: see `by_its_marks`."""
    assert re.findall(r'pytest .*-m "(.+?)"', CHECKS["checks"]) == ["not old and not slow"]
    assert re.findall(r'pytest .*-m "(.+?)"', CHECKS[job]) == ["not old and not git"]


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
    job = jobs(FOLDER / "everything.yml")["privacy"]
    assert "\n    if: github.event_name == 'push' && github.ref == 'refs/heads/main'" in job


def test_everything_leaves_out_no_test():
    """Linux leaves out the terminal ae's, which never ran there. The others take every test."""
    everything = jobs(FOLDER / "everything.yml")
    runs = {name: re.findall(r"pytest (.*)$", job, re.M) for name, job in everything.items()}
    assert all("not old" in run for run in runs["linux"]) and runs["linux"]
    assert runs["mac"] == ["--durations=15"]
    assert runs["windows-tests"] == ["--durations=15 ${{ matrix.files }}"]
    for name in ("linux", "mac", "windows-tests", "install", "vscode"):
        assert "\n    if:" not in everything[name]
        if name not in ("install", "vscode"):
            assert '        python: ["3.10", "3.13"]\n' in everything[name]
