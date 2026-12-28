"""How the last night went: every test, on every system. It ends with 1 if that isn't known to be well.

    python3 scripts/checks/night.py             for whoever looks in the morning, and after each merge
    python3 scripts/checks/night.py of v1.2     before a release: whether exactly that commit passed all of it
    python3 scripts/checks/night.py due         for the night itself: whether this commit still needs one

GitHub starts a night when it has time, which may be hours late, or not at all. And it may have no Mac to
give. So a night that never came is as bad as one that failed, and one that only missed a machine is
tried again. One in which a test failed isn't: that's for someone to look at.

In the morning it also says if main itself is red, or the last release was, as nothing else shows that.
"""

import datetime
import json
import os
import subprocess
import sys

RUNS = "repos/{{owner}}/{{repo}}/actions/workflows/{}.yml/runs?per_page=50{}"
ON_MAIN = "&branch=main"
FIRST = datetime.time(22, 17)  # when the first of a night's times is, as in nightly.yml
GIVE_IT = datetime.timedelta(hours=6)  # after that. Until then it's the night before that counts
WELL, FAILED, NO_MACHINE, GOING, NONE = "well", "failed", "no machine", "going", "none"
FINE = ("success", "skipped", "neutral")


def ask(path):
    """GitHub's answer. `gh` puts the repo in for {owner} and {repo}, from the folder it's in."""
    done = subprocess.run(["gh", "api", path], capture_output=True, encoding="utf-8", timeout=60)
    if done.returncode:
        raise OSError(done.stderr.strip())
    return json.loads(done.stdout)


def runs_of(workflow, where=ON_MAIN):
    """The newest first."""
    return ask(RUNS.format(workflow, where))["workflow_runs"]


def jobs_of(run):
    return ask(f"repos/{{owner}}/{{repo}}/actions/runs/{run['id']}/jobs?per_page=100")["jobs"]


def came_to(jobs):
    """How one night went, with the jobs that didn't pass. Nothing if it wasn't due, and so did nothing."""
    bad = [job for job in jobs if job["conclusion"] not in FINE]
    tests = [job for job in jobs if job["name"].startswith("Everything")]
    if tests and not bad and all(job["conclusion"] == "skipped" for job in tests):
        return "", []
    if not tests:  # such as if the workflow itself can't be read
        return FAILED, [job["name"] for job in bad] or ["no test ever began"]
    # One that never got a machine has no steps. One stopped at its time limit is `cancelled` too, and has.
    failed = [job for job in bad if job["conclusion"] != "cancelled" or job.get("steps")]
    kind = FAILED if failed else NO_MACHINE if bad else WELL
    return kind, [job["name"] for job in failed or bad]


def should_have_begun(now):
    """The start of the last night that there has been time for."""
    evening = datetime.datetime.combine(now.date(), FIRST, tzinfo=datetime.timezone.utc)
    while evening + GIVE_IT > now:
        evening -= datetime.timedelta(days=1)
    return evening


def last_night(runs, jobs_of, now):
    """How the last night went: the kind, the names of jobs, and the run.

    If main didn't change since, it was longer ago, and the one that came last night had nothing to do.
    """
    since = should_have_begun(now)
    new = [run for run in runs if datetime.datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")) >= since]
    for run in new:
        if run["status"] == "completed":
            same = [one for one in runs if one["head_sha"] == run["head_sha"] and one["status"] == "completed"]
            for one in same[same.index(run):]:
                kind, names = came_to(jobs_of(one))
                if kind:
                    return kind, names, one
    return (GOING, [], new[0]) if new else (NONE, [], None)


def is_due(commit, runs, jobs_of, own=""):
    """Whether this commit still needs a night. Of two that begin together, the first does it."""
    for run in runs:
        if run["head_sha"] != commit or own and run["id"] >= int(own):
            continue
        if run["status"] != "completed" or came_to(jobs_of(run))[0] in (WELL, FAILED):
            return False
    return True


def in_words(kind, names, run):
    at = f"{run['head_sha'][:7]}: {run['html_url']}" if run else ""
    listed = "".join(f"\n- {name}" for name in names)
    return {
        WELL: f"The last night went well, on {at}",
        FAILED: f"The last night FAILED, on {at}{listed}",
        GOING: f"The last night isn't over yet, so nothing is known of it, on {at}",
        NONE: "The last night NEVER CAME. Start it: gh workflow run nightly.yml",
        NO_MACHINE: "The last night WASN'T WHOLE, as GitHub had no machine for these. "
                    f"Start it again: gh workflow run nightly.yml\n{at}{listed}",
    }[kind]


def also_red(name, runs):
    """What to say of main or a release if its last run that's over didn't pass."""
    last = next((run for run in runs if run["status"] == "completed"), None)
    if not last or last["conclusion"] in FINE:
        return []
    return [f"{name} is RED, on {last['head_sha'][:7]}: {last['html_url']}"]


def of(commit, runs, jobs_of):
    """Whether exactly this commit passed all of it, on every system."""
    came = [came_to(jobs_of(run))[0] for run in runs if run["head_sha"] == commit and run["status"] == "completed"]
    if WELL in came and FAILED not in came[:came.index(WELL)]:
        return True, f"{commit[:7]} passed every test, on every system. It can be released."
    return False, (f"{commit[:7]} hasn't passed every test on every system, so it can't be released. "
                   "If it's the last commit of main: gh workflow run nightly.yml")


def tell(variable, text):
    if os.environ.get(variable):
        with open(os.environ[variable], "a", encoding="utf-8") as file:
            file.write(text + "\n")


def main(args):
    if args == ["due"]:
        by_hand = os.environ.get("GITHUB_EVENT_NAME") != "schedule"
        due = by_hand or is_due(os.environ["GITHUB_SHA"], runs_of("nightly"), jobs_of,
                                os.environ.get("GITHUB_RUN_ID", ""))
        tell("GITHUB_OUTPUT", f"due={'yes' if due else 'no'}")
        print("It's due." if due else "This commit had its night, or is having it.")
        return 0
    if args[:1] == ["of"]:
        found = subprocess.run(["git", "rev-parse", "--verify", f"{args[1]}^{{commit}}"], capture_output=True, text=True, check=True)
        well, said = of(found.stdout.strip(), runs_of("nightly", ""), jobs_of)
        print(said)
        return 0 if well else 1
    kind, names, run = last_night(runs_of("nightly"), jobs_of, datetime.datetime.now(datetime.timezone.utc))
    red = also_red("Main", runs_of("checks", ON_MAIN + "&event=push")) + also_red("The last release", runs_of("release", ""))
    said = "\n".join([in_words(kind, names, run), *red])
    print(said)
    tell("GITHUB_STEP_SUMMARY", f"### Last night\n\n{said}")
    return 0 if kind == WELL and not red else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
