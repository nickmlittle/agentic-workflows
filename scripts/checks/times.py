"""How long `Checks` took, against its budget, and which tests took longest.

    python scripts/checks/times.py report.xml

`report.xml` is what pytest wrote with `--junitxml`. BEGAN is when the job began and TESTS how
long the tests took, in seconds. Being over budget is a warning, which `ready.py` passes on.
"""

import os
import sys
import time
from xml.etree import ElementTree

TESTS, JOB = 20, 30  # seconds, on GitHub. The job's own work, not waiting for a machine.
SHOWN = 10


def slowest(report):
    """The tests that took longest, in seconds, each with its file."""
    tests = [
        (float(case.get("time") or 0), f"{case.get('classname', '')}::{case.get('name', '')}")
        for case in ElementTree.parse(report).iter("testcase")
    ]
    return len(tests), sorted(tests, reverse=True)[:SHOWN]


def over(tests, job):
    """What to warn about, in a sentence, or nothing."""
    said = []
    if tests > TESTS:
        said.append(f"the tests took {tests:.0f} seconds, and {TESTS} is the budget")
    if job > JOB:
        said.append(f"Checks took {job:.0f} seconds, and {JOB} is the budget")
    return " and ".join(said)


def main(report):
    tests, job = float(os.environ.get("TESTS") or 0), time.time() - float(os.environ["BEGAN"])
    too_long = over(tests, job)
    said = ["### Time", "", f"The whole job: {job:.0f} of {JOB} seconds."]
    if os.path.exists(report):
        count, longest = slowest(report)
        said += [f"The {count} tests: {tests:.0f} of {TESTS} seconds.", ""]
        said += ["| Seconds | Slowest tests |", "| --- | --- |"]
        said += [f"| {took:.1f} | `{name.replace('|', '¦')}` |" for took, name in longest]
    if too_long:
        said += ["", f"**Over budget:** {too_long}."]
    print("\n".join(said))
    for variable, text in (("GITHUB_OUTPUT", f"over={too_long}"),
                           ("GITHUB_STEP_SUMMARY", "\n".join(said))):
        if os.environ.get(variable):
            with open(os.environ[variable], "a", encoding="utf-8") as file:
                file.write(text + "\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
