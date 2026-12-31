"""What the workflows on GitHub have to keep to, for `Ready to merge` to be right."""

import ast
import json
import re
import runpy
from pathlib import Path
from types import SimpleNamespace

import conftest
import pytest

REPO = Path(__file__).resolve().parents[2]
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
        assert re.search(r"^    name: (.+)$", CHECKS[name], re.M)[1] == called + (" / ${{ matrix.part }}" if name in ready["ALWAYS"] else "")


def test_linux_and_windows_always_run_and_installing_when_the_sorting_says_so():
    condition = "contains(fromJSON(needs.checks.outputs.needed), 'install')"
    assert f"\n    needs: checks\n    if: {condition}\n" in CHECKS["install"]
    for name in ready["ALWAYS"]:
        assert "\n    if:" not in CHECKS[name] and "\n    needs:" not in CHECKS[name]
    assert "continue-on-error" not in "".join(CHECKS.values())


@pytest.mark.parametrize("name", sorted(ready["ALWAYS"]))
def test_the_tests_are_left_out_only_at_a_clear_no(name):
    conditions = re.findall(r"^        if: (.+)$", CHECKS[name], re.M)
    assert set(conditions) == {"steps.needs.outputs.tests != 'no'", "${{ !cancelled() && steps.needs.outcome == 'success' }}"}


@pytest.mark.parametrize("name", sorted(ready["ALWAYS"]))
def test_what_decides_a_merge_is_all_of_the_set_and_nothing_picked_from_it(name):
    """The same as `pytest` by itself runs on a laptop. But some of it waits for the night on Windows."""
    (options,) = re.findall(r"uv run --no-sync pytest (.*?) *\|\|", CHECKS[name])
    if name == "windows":
        assert options.count('-m "not night_on_windows" ') == 1
        options = options.replace('-m "not night_on_windows" ', "")
    assert not re.search(r"-m\b|-k\b|ignore|deselect|tests", options)
    assert '\ntestpaths = ["tests/gate"]\n' in (REPO / "pyproject.toml").read_text(encoding="utf-8")


def test_only_these_wait_for_the_night_on_windows():
    """What they check is the same on every system. One more here means that Windows checks less before a merge."""
    marked = set()
    for path in set(Path(__file__).parent.glob("test_*.py")) - {Path(__file__)}:
        text = path.read_text(encoding="utf-8")
        single = re.findall(r"^@pytest\.mark\.night_on_windows.*\n(?:@.*\n)*def (\w+)", text, re.M)
        assert len(single) + len(re.findall(r"^pytestmark = .*night_on_windows", text, re.M)) == text.count("night_on_windows"), path.name
        marked |= {f"{path.name}::{name}" for name in single} or ({path.name} if "night_on_windows" in text else set())
    assert marked == {f"test_{name}.py" for name in (
        "engine_guards", "finish_loses_nothing", "never_asks", "merge_steps", "merges_by_itself", "merging_guards", "only_what_was_approved_is_merged",
        "page_permission", "page_to_agents", "tidying_loses_nothing", "trying_guards")
    } | {"test_update_loses_nothing.py::test_the_real_scripts_from_an_ae_that_was_installed_before_they_existed"}


def test_on_windows_the_tests_have_their_folders_on_the_quick_disk():
    assert '\n          export TEMP="$RUNNER_TEMP" TMP="$RUNNER_TEMP"' in dict(steps(CHECKS["windows"]))["Tests"]


def test_node_is_started_on_windows_before_the_tests_keep_the_disk_busy():
    names = [name for name, _ in steps(CHECKS["windows"])]
    assert names.index("Start Node once") == names.index("Tests") - 1
    (which,) = re.findall(r"pytest -n 0 (\S+::\w+)\n", dict(steps(CHECKS["windows"]))["Start Node once"])
    path, name = which.split("::")
    assert f"\ndef {name}(" in (REPO / path).read_text(encoding="utf-8")


def test_what_fails_makes_its_job_fail():
    for name in ready["ALWAYS"]:
        (tests,) = [step for title, step in steps(CHECKS[name]) if title == "Tests"]
        assert tests.count("|| result=$?") == 1 and tests.rstrip().endswith("\n          exit $result")
        assert '\n          echo "took=$SECONDS" >> "$GITHUB_OUTPUT"\n' in tests and "\n        id: tests\n" in tests
        (long,) = [step for title, step in steps(CHECKS[name]) if title == "How long it took"]
        assert "TESTS: ${{ steps.tests.outputs.took }}" in long  # or they'd count as 0 seconds
    for file in FOLDER.glob("*.yml"):
        text = file.read_text(encoding="utf-8")
        assert "continue-on-error" not in text and not re.search(r"\|\|\s*(true|:|exit 0)\b", text), file.name
    (check,) = [step for title, step in steps(CHECKS["checks"]) if title == "Nothing personal"]
    assert "||" not in check.partition("run:")[2] and "||" not in CHECKS["ready"].rpartition("run:")[2]
    (options,) = re.findall(r'^addopts = "(.*)"$', (REPO / "pyproject.toml").read_text(encoding="utf-8"), re.M)
    assert options == "-n auto --maxprocesses 12 --dist worksteal --strict-markers"


def test_the_privacy_check_is_in_front_of_every_merge():
    (check,) = [step for name, step in steps(CHECKS["checks"]) if name == "Nothing personal"]
    assert 'privacy_check.py "$FROM..$TO"' in check and "if:" not in check
    assert "FROM: ${{ github.event.pull_request.base.sha || github.event.before }}" in check
    assert "TO: ${{ github.event.pull_request.head.sha || github.sha }}" in check


def test_every_pull_request_is_checked_and_main_after_each_merge():
    text = (FOLDER / "checks.yml").read_text(encoding="utf-8")
    assert "\non:\n  pull_request:\n  push:\n    branches: [main]\n\n" in text  # with no branches or paths left out


def test_a_pull_request_goes_by_the_merge_and_not_by_what_was_pushed_before():
    """GitHub has a `before` for those too: what the branch was. A second push would then hide what the first changed."""
    for name in ready["ALWAYS"]:
        assert "BEFORE: ${{ github.event_name == 'push' && github.event.before || '' }}" in CHECKS[name]


def test_only_a_pull_request_into_main_gets_the_name_that_main_asks_for():
    """A check stays with its commit, so one for another branch would count for main later."""
    main, other, after = ready["OWN_NAMES"]
    name = f"${{{{ github.event_name == 'push' && '{after}' || github.base_ref == 'main' && '{main}' || '{other}' }}}}"
    assert main == "Ready to merge" and f"\n    name: {name}\n" in "\n" + CHECKS["ready"]


@pytest.mark.parametrize("job", EVERY_JOB)
def test_every_job_has_a_limit_and_names_its_steps(job):
    if "\n    uses: " not in job:
        assert "\n    timeout-minutes: " in job
        assert all(name for name, _ in steps(job))


@pytest.mark.parametrize("name", sorted(ready["ALWAYS"]))
def test_the_machines_that_share_the_set_leave_none_of_it_out(name, monkeypatch, request):
    parts = json.loads(re.search(r"^        part: (.+)$", CHECKS[name], re.M)[1])
    assert parts == [f"{number}/{len(parts)}" for number in range(1, len(parts) + 1)]
    assert dict(steps(CHECKS[name]))["Tests"].count("\n          AE_PART: ${{ matrix.part }}\n") == 1
    shares, ran = request.config.pluginmanager.getplugin(str(Path(__file__).with_name("conftest.py"))), []
    config = SimpleNamespace(hook=SimpleNamespace(pytest_deselected=lambda items: None))
    for part in parts:
        monkeypatch.setenv("AE_PART", part)
        items = list(range(100))
        shares.pytest_collection_modifyitems(config, items)
        ran += items
    assert sorted(ran) == list(range(100))


@pytest.mark.parametrize("name, system", [("checks", "linux"), ("windows", "windows")])
def test_the_limits_are_well_above_the_budgets(name, system):
    """Or a slow machine would be taken for a test that hangs."""
    minutes = int(re.search(r"timeout-minutes: (\d+)", CHECKS[name])[1])
    budget = runpy.run_path(str(REPO / "scripts" / "checks" / "times.py"))["BUDGETS"][system][2]
    assert 2.5 * budget <= minutes * 60 <= 4 * budget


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


def test_everything_leaves_out_no_test():
    """But the terminal ae's on Linux, where it never ran. tests/gate/test_parts.py has the parts on Windows."""
    options = {name: re.findall(r"pytest (.*)$", job, re.M) for name, job in EVERYTHING.items()}
    assert options["linux"] == ['tests --durations=15 -m "not old"'] and options["mac"] == ["tests --durations=15"]
    assert options["windows-tests"] == ["--durations=15 ${{ matrix.files }}"]
    assert options["timing"] == ['tests -m "$WHICH"; done']
    for name in ("linux", "windows-tests", "install", "vscode"):
        assert "\n    if:" not in EVERYTHING[name]


def test_no_merge_waits_for_everything():
    assert "everything.yml" not in "".join(CHECKS.values())
    text = (FOLDER / "everything.yml").read_text(encoding="utf-8")
    assert re.findall(r"^  (\w+):", text.split("\non:\n")[1].split("\n\n")[0], re.M) == ["workflow_dispatch", "workflow_call"]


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


def test_a_pull_request_asks_for_no_macs():
    assert "\n    uses: ./" in CHECKS["install"] and "with:" not in CHECKS["install"]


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


# The night


def test_a_night_can_come_late_or_be_started_by_hand_and_says_that_it_was_one():
    text = (FOLDER / "nightly.yml").read_text(encoding="utf-8")
    assert "\nrun-name: The night's run " in text and "\n  workflow_dispatch:\n" in text
    assert len(re.findall(r"^    - cron: ", text, re.M)) == 3
    assert "\n    if: ${{ !cancelled() && needs.due.outputs.due != 'no' }}\n" in jobs(FOLDER / "nightly.yml")["everything"]


def test_how_the_last_night_went_is_said_once_each_morning_and_not_after_each_merge():
    text = (FOLDER / "last-night.yml").read_text(encoding="utf-8")
    on = text.split("\non:\n")[1].split("\npermissions:")[0]
    assert re.findall(r"^  (\w+):", on, re.M) == ["schedule", "workflow_dispatch"]
    assert "run: python3 scripts/checks/night.py\n" in text
    # Once, and late enough for the night's last time also when GitHub starts that 7½ hours late, as it has.
    assert on.count("cron:") == 1
    ((minute, hour),) = re.findall(r'- cron: "(\d+) (\d+) \* \* \*"', on)
    nights = re.findall(r'- cron: "(\d+) (\d+) ', (FOLDER / "nightly.yml").read_text(encoding="utf-8"))
    last = max(int(h) * 60 + int(m) for m, h in nights if int(h) < 12)
    assert last + 8 * 60 <= int(hour) * 60 + int(minute) < 12 * 60


def test_a_release_has_everything_on_its_own_commit():
    text = (FOLDER / "release.yml").read_text(encoding="utf-8")
    job = jobs(FOLDER / "release.yml")["everything"]
    assert '\n    tags: ["v*"]\n' in text and "uses: ./.github/workflows/everything.yml" in job
    assert "\n    if:" not in job and "\n      thorough: true" in job
