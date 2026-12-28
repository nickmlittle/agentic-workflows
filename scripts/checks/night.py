"""How the last night went: every test, on every system. It ends with 1 if that isn't known to be well.

    python3 scripts/checks/night.py        for whoever looks in the morning, and after each merge
    python3 scripts/checks/night.py due    for the night itself: whether this commit still needs one

GitHub starts a night when it has time, which may be hours late, or not at all. And it may have no Mac to
give. So a night that never came is as bad as one that failed, and one that only missed a machine is
tried again. One in which a test failed isn't: that's for someone to look at.
"""

import datetime
import json
import os
import subprocess
import sys

WORKFLOW = "repos/{owner}/{repo}/actions/workflows/nightly.yml/runs?branch=main&per_page=30"
WITHIN = datetime.timedelta(hours=36)  # a night, and as late as GitHub may be
WELL, FAILED, NO_MACHINE, NONE = "well", "failed", "no machine", "none"


def ask(path):
    """GitHub's answer. `gh` puts the repo in for {owner} and {repo}, from the folder it's in."""
    done = subprocess.run(["gh", "api", path], capture_output=True, encoding="utf-8", timeout=60)
    if done.returncode:
        raise OSError(done.stderr.strip())
    return json.loads(done.stdout)


def came_to(jobs):
    """How one night went, with the jobs that didn't pass. Nothing if it wasn't due, and so did nothing."""
    if all(job["conclusion"] == "skipped" for job in jobs if job["name"].startswith("Everything")):
        return "", []
    bad = [job for job in jobs if job["conclusion"] not in ("success", "skipped", "neutral")]
    # One that never got a machine has no steps. One stopped at its time limit is `cancelled` too, and has.
    failed = [job for job in bad if job["conclusion"] != "cancelled" or job.get("steps")]
    kind = FAILED if failed else NO_MACHINE if bad else WELL
    return kind, [job["name"] for job in failed or bad]


def last_night(runs, jobs_of, now):
    """How the last one that's over went: the kind, the names of jobs, and the run.

    If main didn't change since, it was longer ago, and those after it had nothing to do.
    """
    def is_new(run):
        return now - datetime.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")) <= WITHIN

    over = [run for run in runs if run["status"] == "completed"]  # the newest first
    fresh = {run["head_sha"] for run in over if is_new(run)}
    for run in over:
        if run["head_sha"] in fresh:
            kind, names = came_to(jobs_of(run))
            if kind:
                return kind, names, run
    return NONE, [], None


def is_due(commit, runs, jobs_of, own=""):
    """Whether this commit still needs a night."""
    for run in runs:
        if run["head_sha"] != commit or str(run["id"]) == own:
            continue
        if run["status"] != "completed" or came_to(jobs_of(run))[0] in (WELL, FAILED):
            return False
    return True


def in_words(kind, names, run):
    at = f"{run['head_sha'][:7]}: {run['html_url']}" if run else ""
    if kind == WELL:
        return f"The last night went well, on {at}"
    if kind == NONE:
        return (f"There was no night within {WITHIN.total_seconds() / 3600:.0f} hours. "
                "Start one: gh workflow run nightly.yml")
    listed = "".join(f"\n- {name}" for name in names)
    if kind == NO_MACHINE:
        return f"The last night wasn't whole, as GitHub had no machine for these. Start one again: gh workflow run nightly.yml\n{at}{listed}"
    return f"The last night FAILED, on {at}{listed}"


def jobs_of(run):
    return ask(f"repos/{{owner}}/{{repo}}/actions/runs/{run['id']}/jobs?per_page=100")["jobs"]


def tell(variable, text):
    if os.environ.get(variable):
        with open(os.environ[variable], "a", encoding="utf-8") as file:
            file.write(text + "\n")


def main(args):
    if args == ["due"]:
        by_hand = os.environ.get("GITHUB_EVENT_NAME") != "schedule"
        due = by_hand or is_due(os.environ["GITHUB_SHA"], ask(WORKFLOW)["workflow_runs"], jobs_of,
                                os.environ.get("GITHUB_RUN_ID", ""))
        tell("GITHUB_OUTPUT", f"due={'yes' if due else 'no'}")
        print("It's due." if due else "This commit had its night, or is having it.")
        return 0
    now = datetime.datetime.now(datetime.timezone.utc)
    kind, names, run = last_night(ask(WORKFLOW)["workflow_runs"], jobs_of, now)
    said = in_words(kind, names, run)
    print(said)
    tell("GITHUB_STEP_SUMMARY", f"### Last night\n\n{said}")
    return 0 if kind == WELL else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
