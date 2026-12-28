"""How long `Checks` or `Windows` took, against its budget, and which tests took longest.

    python scripts/checks/times.py linux report.xml

`report.xml` is what pytest wrote with `--junitxml`. BEGAN is when the job began and TESTS how
long the tests took, in seconds. Being over budget is a warning, which `ready.py` passes on, as the
same tests take up to a third longer on some of GitHub's machines. Tests that are FAR over it fail the
job. What creeps up is seen by `night.py`, which looks at the last few runs on main.
"""

import os
import sys
import time
from xml.etree import ElementTree

# The tests and the whole job, in seconds, on GitHub. The job's own work, not waiting for a machine.
BUDGETS = {"linux": ("Checks", 60, 90), "windows": ("Windows", 120, 180)}
FAR = 1.5  # times the budget for the tests. The slowest machine so far took 0.8 of it
SHOWN = 10


def slowest(report):
    """The tests that took longest, in seconds, each with its file."""
    tests = [
        (float(case.get("time") or 0), f"{case.get('classname', '')}::{case.get('name', '')}")
        for case in ElementTree.parse(report).iter("testcase")
    ]
    return len(tests), sorted(tests, reverse=True)[:SHOWN]


def over(system, tests, job):
    """What to warn about, or nothing."""
    name, for_tests, for_job = BUDGETS[system]
    said = []
    if tests > for_tests:
        said.append(f"The tests in {name} took {tests:.0f} seconds, over their budget of {for_tests}.")
    if job > for_job:
        said.append(f"{name} took {job:.0f} seconds, over its budget of {for_job}.")
    return " ".join(said)


def far_over(system, tests):
    name, for_tests, _ = BUDGETS[system]
    return tests > FAR * for_tests


def main(system, report):
    _, for_tests, for_job = BUDGETS[system]
    tests, job = float(os.environ.get("TESTS") or 0), time.time() - float(os.environ["BEGAN"])
    too_long = over(system, tests, job)
    said = ["### Time", "", f"The whole job: {job:.0f} of {for_job} seconds."]
    if os.path.exists(report):
        count, longest = slowest(report)
        said += [f"The {count} tests: {tests:.0f} of {for_tests} seconds.", ""]
        said += ["| Seconds | Slowest tests |", "| --- | --- |"]
        said += [f"| {took:.1f} | `{name.replace('|', '¦')}` |" for took, name in longest]
    if too_long:
        said += ["", f"**Over budget.** {too_long}"]
    print("\n".join(said))
    for variable, text in (("GITHUB_OUTPUT", f"over={too_long}"),
                           ("GITHUB_STEP_SUMMARY", "\n".join(said))):
        if os.environ.get(variable):
            with open(os.environ[variable], "a", encoding="utf-8") as file:
                file.write(text + "\n")
    if far_over(system, tests):
        print("::error::The tests take far too long. Run this job once more, as a machine can be slow. "
              "If it's the same again, make them quicker.")
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(*sys.argv[1:]))
