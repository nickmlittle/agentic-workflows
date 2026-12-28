"""How the last night went: every test, on every system. It ends with 1 if that isn't known to be well.

    python3 scripts/checks/night.py             for whoever looks in the morning, and after each merge
    python3 scripts/checks/night.py of v1.2     before a release: whether exactly that commit passed all of it
    python3 scripts/checks/night.py due         for the night itself: whether this commit still needs one

GitHub starts a night when it has time, which may be hours late, or not at all. And it may have no machine
to give. So a night that never came is as bad as one that failed, and one that only missed a machine is
tried again. One in which a test failed isn't: that's for someone to look at.

Macs are often missing. So a night that only missed those is fine, and it says what didn't run. It isn't
once the same job had no Mac for three nights, or if it failed when it last had one. A release always needs them.

In the morning it also says if main itself is red, or the last release was, as nothing else shows that. And
if the checks on main have become too slow, which has to end up as a ticket.
"""

import datetime
import json
import os
import statistics
import subprocess
import sys

from times import BUDGETS

RUNS = "repos/{{owner}}/{{repo}}/actions/workflows/{}.yml/runs?per_page=50{}"
ON_MAIN = "&branch=main"
FIRST = datetime.time(22, 17)  # when the first of a night's times is, as in nightly.yml
GIVE_IT = datetime.timedelta(hours=6)  # after that. Until then it's the night before that counts
WELL, FAILED, NO_MACHINE, GOING, NONE = "well", "failed", "no machine", "going", "none"
NO_MAC = "no mac"  # and all else passed
NIGHTS = 3  # that a job may go without a Mac
FINE = ("success", "skipped", "neutral")

MAIN_WITHIN = 180  # seconds from a merge until it's known that main is fine, with the wait for machines
LATELY = 5  # so many runs. The middle one counts, as any one can have a slow machine
ENOUGH = 3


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
    kind = FAILED if failed else WELL if not bad else NO_MAC if all(map(on_a_mac, bad)) else NO_MACHINE
    return kind, [job["name"] for job in failed or bad]


def on_a_mac(job):
    return "macos" in job["name"].lower()


def when(run, what="created_at"):
    return at(run[what])


def at(text):
    return datetime.datetime.fromisoformat(text.replace("Z", "+00:00"))


def evening_of(time):
    """The start of the night that this is in."""
    evening = datetime.datetime.combine(time.date(), FIRST, tzinfo=datetime.timezone.utc)
    return evening if evening <= time else evening - datetime.timedelta(days=1)


def without_a_mac(names, runs, jobs_of):
    """What's wrong with these jobs that had no Mac: that one failed when it last had one, or had none for too
    many nights. A night in which nothing was due counts for neither."""
    nights, failed = {name: set() for name in names}, {}
    left = set(names)
    for run in runs:
        if not left:
            break
        jobs = {job["name"]: job for job in jobs_of(run)} if run["status"] == "completed" else {}
        for name in sorted(left & set(jobs)):
            how = jobs[name]["conclusion"]
            if how == "cancelled" and not jobs[name].get("steps"):
                nights[name].add(evening_of(when(run)))
            elif how != "skipped":  # it ran
                left.discard(name)
                if how not in FINE:
                    failed[name] = run
    return [f"{name} FAILED when it last had a Mac, on {failed[name]['head_sha'][:7]}: {failed[name]['html_url']}"
            for name in names if name in failed] + [
            f"No Mac for {len(nights[name])} nights: {name}" for name in names if len(nights[name]) >= NIGHTS]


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
    new = [run for run in runs if when(run) >= since]
    for run in new:
        if run["status"] == "completed":
            same = [one for one in runs if one["head_sha"] == run["head_sha"] and one["status"] == "completed"]
            for one in same[same.index(run):]:
                kind, names = came_to(jobs_of(one))
                if kind:
                    return kind, names, one
    return (GOING, [], new[0]) if new else (NONE, [], None)


def is_due(commit, runs, jobs_of, now, own=""):
    """Whether this commit still needs a night. Of two that begin together, the first does it. One that only
    missed a Mac is tried again the next night, or all of it would run three times each night."""
    for run in runs:
        if run["head_sha"] != commit or own and run["id"] >= int(own):
            continue
        if run["status"] != "completed":
            return False
        kind, _ = came_to(jobs_of(run))
        if kind in (WELL, FAILED) or kind == NO_MAC and evening_of(when(run)) == evening_of(now):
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
        NO_MAC: f"The last night went well, on {at}\nBut GitHub had no Mac, so these didn't run:{listed}",
        NO_MACHINE: "The last night WASN'T WHOLE, as GitHub had no machine for these. "
                    f"Start it again: gh workflow run nightly.yml\n{at}{listed}",
    }[kind]


def also_red(name, runs):
    """What to say of main or a release if its last run that's over didn't pass."""
    last = next((run for run in runs if run["status"] == "completed"), None)
    if not last or last["conclusion"] in FINE:
        return []
    return [f"{name} is RED, on {last['head_sha'][:7]}: {last['html_url']}"]


def how_long(run, jobs):
    """In seconds: from the start until all was known, and the longest that the tests took on each system.
    Nothing if no tests ran, as for documents."""
    tests = {system: 0 for system in BUDGETS}
    for job in jobs:
        for system, (name, *_) in BUDGETS.items():
            if job["name"].split(" / ")[0] == name:
                tests[system] = max([tests[system], *(
                    (at(step["completed_at"]) - at(step["started_at"])).total_seconds()
                    for step in job.get("steps") or [] if step["name"] == "Tests" and step["conclusion"] == "success")])
    if not all(tests.values()):
        return None
    ended = max(at(job["completed_at"]) for job in jobs if job.get("completed_at"))
    return (ended - when(run, "run_started_at")).total_seconds(), tests


def too_slow(runs, jobs_of):
    """What to say if the checks on main take longer than they may."""
    took = []
    for run in runs:
        # Also those that failed, if the tests passed: they may have, by taking far too long.
        if run["status"] == "completed" and (one := how_long(run, jobs_of(run))):
            took.append(one)
        if len(took) == LATELY:
            break
    if len(took) < ENOUGH:
        return []
    whole = statistics.median(one for one, _ in took)
    each = {system: statistics.median(tests[system] for _, tests in took) for system in BUDGETS}
    if whole <= MAIN_WITHIN and all(each[system] <= BUDGETS[system][1] for system in BUDGETS):
        return []
    tests = " and ".join(f"{each[system]:.0f} of {most} seconds in {name}" for system, (name, most, _) in BUDGETS.items())
    return [f"OVER BUDGET: the checks on main take {whole:.0f} seconds, and may take {MAIN_WITHIN}. Their tests take {tests}. "
            f"That's the middle one of the last {len(took)} runs. If the tests are within theirs, it's the wait for machines.\n"
            'If there is no ticket for it yet: ae ticket new "The checks on main take too long"']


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
    now = datetime.datetime.now(datetime.timezone.utc)
    if args == ["due"]:
        by_hand = os.environ.get("GITHUB_EVENT_NAME") != "schedule"
        due = by_hand or is_due(os.environ["GITHUB_SHA"], runs_of("nightly"), jobs_of, now,
                                os.environ.get("GITHUB_RUN_ID", ""))
        tell("GITHUB_OUTPUT", f"due={'yes' if due else 'no'}")
        print("It's due." if due else "This commit had its night, or is having it.")
        return 0
    if args[:1] == ["of"]:
        found = subprocess.run(["git", "rev-parse", "--verify", f"{args[1]}^{{commit}}"], capture_output=True, text=True, check=True)
        well, said = of(found.stdout.strip(), runs_of("nightly", ""), jobs_of)
        print(said)
        return 0 if well else 1
    nights, on_main = runs_of("nightly"), runs_of("checks", ON_MAIN + "&event=push")
    kind, names, run = last_night(nights, jobs_of, now)
    said = in_words(kind, names, run)
    print(said, flush=True)  # first, as GitHub may not answer all of what follows
    tell("GITHUB_STEP_SUMMARY", f"### Last night\n\n{said}")
    red = also_red("Main", on_main) + also_red("The last release", runs_of("release", ""))
    if kind == NO_MAC:
        red += without_a_mac(names, nights, jobs_of)
    red += too_slow(on_main, jobs_of)
    if red:
        print("\n".join(red))
        tell("GITHUB_STEP_SUMMARY", "\n" + "\n".join(red))
    return 0 if kind in (WELL, NO_MAC) and not red else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1:]))
