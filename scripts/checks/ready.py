"""`Ready to merge`: whether everything this pull request needs has passed, and if not, why.

    python scripts/checks/ready.py

GitHub gives it the results of the other jobs in RESULTS. What was needed comes from
`needs.py`, never from what happens to have run. It asks GitHub how each job that didn't pass
ended, to tell a regression from trouble at GitHub. If it can't tell, it's a regression.
"""

import json
import os
import subprocess
import sys
import time

# As the jobs are called on GitHub. One that's a workflow of its own has " / " and more after it.
NAMES = {
    "checks": "Checks",
    "windows": "Windows",
    "install": "Install",
}
ALWAYS = {"checks", "windows"}
OWN_NAMES = ("Ready to merge", "Ready, but not for main", "Main is fine")  # into another branch, and after merging

# The steps that only fetch things. `tests/gate/test_workflows.py` checks that they do nothing else.
GETTING_READY = {"Get the code", "Get uv", "Get what the tests need", "Get VS Code"}
GITHUBS_OWN = {"Set up job", "Complete job"}
BEFORE_SORTING = {"Set up job", "Get the code"}

OUT_OF_TIME = "exceeded the maximum execution time"
# What GitHub writes beside a job that it lost.
LOST = (
    "lost communication with the server",
    "received a shutdown signal",
    "not acquired by runner",
    "no hosted parallelism",
    "internal error",
)

REGRESSION, TROUBLE = "A regression", "GitHub's trouble"
TIMES = "How long it took"  # the step that fails if the tests got far too slow


def ended(job, notes, may_be_ours):
    """Which kind of red a job is, and what happened, by what GitHub says of it.

    `notes` is None if GitHub couldn't be asked for them. `may_be_ours` is whether the change is
    to what the steps that get things ready do, or None if the sorting never got to say.
    """
    steps = job.get("steps") or []
    failed = [step["name"] for step in steps if step.get("conclusion") == "failure"]
    ready = GETTING_READY | GITHUBS_OWN
    ours = [name for name in failed if name not in ready and not name.startswith("Post ")]
    said = " ".join(notes or []).lower()
    cut_at = next((step["name"] for step in steps if step.get("conclusion") == "cancelled"), "")
    if ours == [TIMES]:
        return REGRESSION, ("its tests take far too long. Run it once more, as a machine can be slow. If it's the "
                            "same again, make them quicker")
    if ours:
        return REGRESSION, f"it failed at '{ours[0]}'"
    if OUT_OF_TIME in said:
        if cut_at in ready and may_be_ours is False:
            return TROUBLE, f"it ran out of time at '{cut_at}'"
        return REGRESSION, f"it was stopped at its time limit, at '{cut_at}'. A test may hang"
    if failed:
        if may_be_ours is None and failed[0] in BEFORE_SORTING:
            return TROUBLE, f"it failed at '{failed[0]}', unless this change is to the workflows"
        if may_be_ours is not False:
            return REGRESSION, f"it failed at '{failed[0]}', which this change may have caused"
        return TROUBLE, f"it failed at '{failed[0]}', before any test"
    if any(words in said for words in LOST):
        return TROUBLE, "GitHub lost the machine it ran on, or never had one"
    if job.get("conclusion") == "cancelled":
        if not any(step.get("conclusion") == "success" for step in steps):
            return TROUBLE, "it was cancelled before it got a machine"
        if notes is None and cut_at not in ready:
            return REGRESSION, f"it was stopped at '{cut_at}', and GitHub didn't say why"
        return TROUBLE, "it was cut off"
    return REGRESSION, "it failed, and GitHub doesn't say where"


def add_up(results, jobs, notes_of):
    """Everything in the way, as (kind, job, what happened), and what to warn about.

    `results` is what each job in checks.yml came to, and `jobs` what GitHub says of each,
    with `notes_of` for what it wrote beside one.
    """
    told = results.get("checks", {}).get("outputs") or {}
    may_be_ours = {"yes": True, "no": False}.get(told.get("getting_ready"))
    red = [job for job in jobs if job.get("conclusion") not in ("success", "skipped", "neutral")]
    red = [job for job in red if job["name"] not in OWN_NAMES]

    def why(name):
        """How the jobs of this name ended, for those that went wrong."""
        return [
            (*ended(job, notes_of(job), may_be_ours), job["name"])
            for job in red
            if job["name"] == NAMES[name] or job["name"].startswith(NAMES[name] + " / ")
        ]

    problems = []

    def blame(name, otherwise):
        for kind, what, job in why(name) or [(REGRESSION, otherwise, NAMES[name])]:
            problems.append((kind, job, what))

    try:
        needed = json.loads(told.get("needed") or "")
    except ValueError:
        needed = None
    if not isinstance(needed, list) or not ALWAYS <= set(needed) or not set(needed) <= set(NAMES):
        blame("checks", "it didn't say what this change needs")
        return problems, []

    checks = results["checks"].get("result")
    for name in NAMES:
        result = results.get(name, {}).get("result")
        if name not in needed:
            if result not in ("success", "skipped"):
                blame(name, f"it wasn't needed, but it ended as '{result}'")
        elif result == "skipped" and name != "checks" and checks != "success":
            pass  # it waits for Checks, which is on the list already
        elif result != "success":
            blame(name, "it was needed, and never ran" if result == "skipped"
                  else f"it was needed, and ended as '{result}'")
    over = [(results.get(name, {}).get("outputs") or {}).get("over") for name in sorted(ALWAYS)]
    return problems, [one for one in over if one and not problems]


def in_words(problems, warnings, needed):
    """What it says on GitHub: the kind first, then each job."""
    if not problems:
        names = ", ".join(NAMES[name] for name in needed)
        said = ["### Ready to merge", "", f"Everything this change needs has passed: {names}."]
        return said + [f"\n**Over budget.** {one}" for one in warnings]
    kinds = {kind for kind, _, _ in problems}
    if REGRESSION in kinds:
        said = ["### Not ready: a regression", "", "Something is wrong, or it can't be told. Fix it."]
    else:
        said = [
            "### Not ready: GitHub's trouble", "",
            "Nothing is known to be wrong with this change. Run these jobs again:",
        ]
    return said + [""] + [f"- **{job}:** {what}. {kind}." for kind, job, what in problems]


def ask(path):
    done = subprocess.run(["gh", "api", path], capture_output=True, encoding="utf-8", timeout=30)
    if done.returncode:
        raise OSError(done.stderr.strip())
    return json.loads(done.stdout)


def ask_github():
    """The jobs of this run. One that has only just ended may not say yet how it did."""
    run = "repos/{GITHUB_REPOSITORY}/actions/runs/{GITHUB_RUN_ID}/attempts/{GITHUB_RUN_ATTEMPT}/jobs"
    for _ in range(5):
        jobs = ask(run.format(**os.environ) + "?per_page=100")["jobs"]
        others = [job for job in jobs if job["name"] not in OWN_NAMES]
        if all(job["status"] == "completed" for job in others):
            break
        time.sleep(2)
    return jobs


def notes_of(job):
    """What GitHub wrote beside a job, or None if it can't be asked."""
    try:
        url = f"repos/{os.environ['GITHUB_REPOSITORY']}/check-runs/{job['id']}/annotations"
        return [note.get("message") or "" for note in ask(url)]
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"GitHub didn't say what it wrote beside {job['name']}: {error}")
        return None


def main():
    results = json.loads(os.environ["RESULTS"])
    jobs = []
    if any(one["result"] not in ("success", "skipped") for one in results.values()):
        try:
            jobs = ask_github()
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
            print(f"GitHub didn't say how the jobs ended: {error}")
    problems, warnings = add_up(results, jobs, notes_of)
    needed = [] if problems else json.loads(results["checks"]["outputs"]["needed"])
    said = "\n".join(in_words(problems, warnings, needed))
    print(said)
    for kind, job, what in problems:
        print(f"::error title={kind}::{job}: {what}")
    for one in warnings:
        print(f"::warning title=Over budget::{one}")
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as file:
            file.write(said + "\n")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
