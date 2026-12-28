"""Whether a pull request is ready to merge, and which kind of red it is (`scripts/checks`)."""

import json
import os
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parents[2] / "scripts" / "checks"
ready = runpy.run_path(str(SCRIPTS / "ready.py"))
times = runpy.run_path(str(SCRIPTS / "times.py"))
REGRESSION, TROUBLE = ready["REGRESSION"], ready["TROUBLE"]


def results(needed=("checks", "windows"), getting_ready="no", over="", **ended):
    """What the jobs came to. Those that aren't needed were skipped."""
    outputs = {"needed": json.dumps(needed), "getting_ready": getting_ready, "over": over}
    all_of_them = {name: {"result": "skipped", "outputs": {}} for name in ready["NAMES"]}
    all_of_them.update({name: {"result": "success", "outputs": {}} for name in needed})
    all_of_them["checks"]["outputs"] = outputs
    for name, result in ended.items():
        all_of_them[name]["result"] = result
    return all_of_them


def job(name, conclusion="failure", **steps):
    """What GitHub says of a job. `Get_uv="failure"` is a step called "Get uv"."""
    steps = [{"name": step.replace("_", " "), "conclusion": how} for step, how in steps.items()]
    return {"name": name, "conclusion": conclusion, "status": "completed", "steps": steps}


def add_up(results, *jobs, notes=()):
    return ready["add_up"](results, jobs, lambda job: list(notes))


def kinds(results, *jobs, notes=()):
    return [(kind, name) for kind, name, _ in add_up(results, *jobs, notes=notes)[0]]


@pytest.mark.parametrize(
    "needed", [("checks", "windows"), ("checks", "windows", "install")]
)
def test_ready_when_all_that_is_needed_passed(needed):
    assert add_up(results(needed)) == ([], [])


@pytest.mark.parametrize("how", ["failure", "cancelled", "skipped", "", "something new"])
@pytest.mark.parametrize("name", ["windows", "install"])
def test_not_ready_when_something_needed_did_not_pass(name, how):
    assert kinds(results(("checks", "windows", "install"), **{name: how})) == [(REGRESSION, ready["NAMES"][name])]


@pytest.mark.parametrize("how", ["failure", "cancelled", "skipped", ""])
def test_not_ready_when_checks_did_not_pass(how):
    assert kinds(results(checks=how)) == [(REGRESSION, "Checks")]


def test_something_that_ran_without_being_needed_has_to_pass_too():
    assert kinds(results(install="failure")) == [(REGRESSION, "Install")]
    assert kinds(results(install="success")) == []


@pytest.mark.parametrize("told", ["", None, "[]", "nonsense", '["windows"]', '["checks"]', '["checks", "windows", "moon"]', '"checks"'])
def test_not_ready_when_the_sorting_did_not_say_what_is_needed(told):
    came_to = results()
    came_to["checks"]["outputs"]["needed"] = told
    ((kind, name, what),) = add_up(came_to)[0]
    assert (kind, name) == (REGRESSION, "Checks") and "didn't say what this change needs" in what


def test_not_ready_when_checks_never_started():
    came_to = results(checks="cancelled")
    came_to["checks"]["outputs"] = {}
    assert kinds(came_to, job("Checks", "cancelled")) == [(TROUBLE, "Checks")]


def test_what_waited_for_checks_is_not_blamed():
    came_to = results(("checks", "windows", "install"), checks="failure", install="skipped")
    assert kinds(came_to, job("Checks", Tests="failure")) == [(REGRESSION, "Checks")]


# Which kind of red.


def test_a_failed_test_is_a_regression():
    failed = job("Windows", Set_up_job="success", Get_uv="success", Tests="failure")
    problems, _ = add_up(results(("checks", "windows"), windows="failure"), failed)
    assert problems == [(REGRESSION, "Windows", "it failed at 'Tests'")]


@pytest.mark.parametrize("step", ["Set up job", "Get the code", "Get uv", "Get what the tests need"])
def test_a_download_that_failed_is_githubs_trouble(step):
    failed = job("Windows", **{step: "failure"})
    assert kinds(results(("checks", "windows"), windows="failure"), failed) == [(TROUBLE, "Windows")]


@pytest.mark.parametrize("step", ["Set up job", "Get the code"])
def test_nor_is_it_a_regression_if_checks_could_not_even_begin(step):
    came_to = results(checks="failure")
    came_to["checks"]["outputs"] = {}
    ((kind, _, what),) = add_up(came_to, job("Checks", **{step: "failure"}))[0]
    assert kind == TROUBLE and "unless this change is to the workflows" in what


@pytest.mark.parametrize("told", ["yes", "", None])
def test_unless_this_change_may_have_caused_it(told):
    failed = job("Windows", Get_what_the_tests_need="failure")
    came_to = results(("checks", "windows"), getting_ready=told, windows="failure")
    assert kinds(came_to, failed) == [(REGRESSION, "Windows")]


def test_no_machine_is_githubs_trouble():
    came_to = results(("checks", "windows"), windows="cancelled")
    assert kinds(came_to, job("Windows", "cancelled")) == [(TROUBLE, "Windows")]
    note = "The job was not acquired by Runner of type hosted even after multiple attempts"
    came_to = results(("checks", "windows"), windows="failure")
    assert kinds(came_to, job("Windows"), notes=[note]) == [(TROUBLE, "Windows")]


def test_a_job_that_was_cut_off_is_githubs_trouble():
    came_to = results(("checks", "windows"), windows="cancelled")
    cut = job("Windows", "cancelled", Set_up_job="success", Tests="cancelled")
    assert kinds(came_to, cut) == [(TROUBLE, "Windows")]
    note = "The hosted runner lost communication with the server."
    came_to = results(("checks", "windows"), windows="failure")
    assert kinds(came_to, job("Windows", Set_up_job="success"), notes=[note]) == [(TROUBLE, "Windows")]


NO_TIME = ["The job has exceeded the maximum execution time of 3m0s"]


def test_one_stopped_at_its_limit_may_hang_so_it_is_not_githubs_trouble():
    slow = job("Checks", "cancelled", Set_up_job="success", Tests="cancelled")
    ((kind, _, what),) = add_up(results(checks="cancelled"), slow, notes=NO_TIME)[0]
    assert kind == REGRESSION and "time limit" in what and "A test may hang" in what


def test_one_that_was_cut_off_may_hang_too_if_github_does_not_say_why():
    came_to = results(("checks", "windows"), windows="cancelled")
    cut = job("Windows", "cancelled", Set_up_job="success", Tests="cancelled")
    ((kind, _, what),) = ready["add_up"](came_to, [cut], lambda job: None)[0]
    assert kind == REGRESSION and "didn't say why" in what


def test_but_it_is_if_no_test_had_begun():
    slow = job("Checks", "cancelled", Set_up_job="success", Get_uv="cancelled")
    assert kinds(results(checks="cancelled"), slow, notes=NO_TIME) == [(TROUBLE, "Checks")]


def test_a_failed_test_counts_over_a_machine_that_was_lost():
    failed = job("Windows", Tests="failure")
    note = "The hosted runner lost communication with the server."
    assert kinds(results(("checks", "windows"), windows="failure"), failed, notes=[note]) == [(REGRESSION, "Windows")]


def test_if_it_cannot_tell_it_is_a_regression():
    came_to = results(("checks", "windows"), windows="failure")
    assert kinds(came_to, job("Windows", Set_up_job="success")) == [(REGRESSION, "Windows")]
    assert kinds(came_to) == [(REGRESSION, "Windows")]  # GitHub said nothing of it
    assert kinds(came_to, job("Checks", Get_uv="failure")) == [(REGRESSION, "Windows")]


def test_each_part_of_a_job_is_named():
    came_to = results(("checks", "windows", "install"), install="failure")
    jobs = (
        job("Install / windows-latest, a folder", "cancelled"),
        job("Install / windows-latest, usual places", Install_twice_on_Windows="failure"),
        *(job(name, None) for name in ready["OWN_NAMES"]),
    )
    assert kinds(came_to, *jobs) == [
        (TROUBLE, "Install / windows-latest, a folder"), (REGRESSION, "Install / windows-latest, usual places")]


def test_over_budget_only_warns():
    came_to = results(over="the tests took 25 seconds")
    came_to["windows"]["outputs"] = {"over": "so did these"}
    assert add_up(came_to) == ([], ["the tests took 25 seconds", "so did these"])


# What it says.


def said(problems, warnings=()):
    return "\n".join(ready["in_words"](problems, warnings, ["checks", "windows"]))


def test_it_says_which_kind_first():
    install, windows = (TROUBLE, "Install", "it was cut off"), (REGRESSION, "Windows", "it failed at 'Tests'")
    trouble = said([install])
    assert "GitHub's trouble" in trouble.splitlines()[0]
    assert "Nothing is known to be wrong" in trouble and "again" in trouble and "**Install:**" in trouble
    both = said([install, windows])
    assert "a regression" in both.splitlines()[0] and "**Install:**" in both and "**Windows:**" in both
    ready_too = said([], ["the tests took 25 seconds"])
    assert "Checks, Windows" in ready_too and "Over budget" in ready_too


def run(tmp_path, came_to):
    """The script itself, where GitHub can't be asked."""
    summary = tmp_path / "summary"
    env = {**os.environ, "RESULTS": json.dumps(came_to), "GITHUB_STEP_SUMMARY": str(summary)}
    env["PATH"] = str(tmp_path)  # no `gh` there
    script = [sys.executable, str(SCRIPTS / "ready.py")]
    done = subprocess.run(script, env=env, capture_output=True, encoding="utf-8")
    return done, summary.read_text(encoding="utf-8")


def test_it_passes_and_fails_as_it_says(tmp_path):
    done, summary = run(tmp_path, results(over="the tests took 25 seconds"))
    assert done.returncode == 0 and "::warning" in done.stdout and "Over budget" in summary


def test_when_github_cannot_be_asked_it_is_a_regression(tmp_path):
    done, summary = run(tmp_path, results(checks="failure"))
    assert done.returncode == 1 and "::error title=A regression" in done.stdout
    assert "regression" in summary


# The time that it took.


@pytest.mark.parametrize("system", times["BUDGETS"])
def test_what_counts_as_over_budget(system):
    name, tests, job = times["BUDGETS"][system]
    assert not times["over"](system, tests, job)
    assert f"The tests in {name} took {tests + 1}" in times["over"](system, tests + 1, 1)
    assert f"{name} took {job + 1}" in times["over"](system, 1, job + 1)


@pytest.mark.parametrize("system", times["BUDGETS"])
def test_tests_that_take_far_too_long_fail_their_job_and_a_slow_machine_does_not(system, tmp_path):
    name, budget, _ = times["BUDGETS"][system]
    for took, code in ((0, 0), (budget * 1.5, 0), (budget * 1.5 + 1, 1)):
        env = {**os.environ, "TESTS": str(took), "BEGAN": "0", "GITHUB_OUTPUT": str(tmp_path / "told"), "GITHUB_STEP_SUMMARY": ""}
        done = subprocess.run([sys.executable, str(SCRIPTS / "times.py"), system, "none.xml"], env=env, capture_output=True, encoding="utf-8")
        assert done.returncode == code and ("::error::" in done.stdout) == bool(code)
    slow = job(name, Tests="success", How_long_it_took="failure")
    ((kind, _, what),) = add_up(results(**{system.replace("linux", "checks"): "failure"}), slow)[0]
    assert kind == REGRESSION and "far too long. Run it once more" in what


def test_the_slowest_tests_are_named(tmp_path):
    cases = "".join(f'<testcase classname="tests.test_a" name="test_{n}" time="{n}"/>' for n in range(15))
    report = tmp_path / "report.xml"
    report.write_text(f"<testsuites><testsuite>{cases}</testsuite></testsuites>", encoding="utf-8")
    count, longest = times["slowest"](report)
    assert count == 15 and longest[0] == (14.0, "tests.test_a::test_14") and len(longest) == 10
