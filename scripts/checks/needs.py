"""What a pull request has to pass, by what it changes.

    python scripts/checks/needs.py [main]

With a main branch or a commit of it, such as `origin/main`, it looks at what was committed here since.
Without, at the merge that GitHub made to try the pull request: what that adds to main. It prints what's
needed. On GitHub it also tells the workflow, and `ready.py` goes by that. If it can't tell what changed
it fails, and then nothing can merge.

There's no more to it than this: documents need just the privacy check, everything else the tests in
`tests/gate` on Linux and Windows, and installing the real installer too. The rest runs at night.
"""

import json
import os
import subprocess
import sys
from fnmatch import fnmatchcase

INSTALL = "install"
JOBS = ("checks", "windows", INSTALL)  # as in checks.yml. The first two always run

# `*` also matches folders inside folders. What agents read in src/ae/skill isn't one: tests go by it.
DOCUMENTS = ("docs/*", "README.md", "CONTRIBUTING.md", "PRODUCT.md")
INSTALLING = ("install.sh", "install.ps1", "update.sh", "update.ps1", "scripts/update.py", "scripts/starts.py",
              "scripts/cut_off.py", "scripts/while_closed.py", "scripts/checks/update_for_real.py", "bin/ae", "pyproject.toml", ".gitignore",
              ".github/workflows/install.yml", "scripts/try_sessions.py", "scripts/try_lead.py")
GETS_READY = (".github/*", "pyproject.toml")


def is_one(name, patterns):
    return any(fnmatchcase(name, pattern) for pattern in patterns)


def needed(names):
    """What these changed files need, as the workflow is told it."""
    installs = any(is_one(name, INSTALLING) for name in names)
    return {
        "needed": json.dumps([job for job in JOBS if job != INSTALL or installs]),
        "tests": "no" if all(is_one(name, DOCUMENTS) for name in names) else "yes",
        # If getting ready fails, that may be this change and not GitHub.
        "getting_ready": "yes" if any(is_one(name, GETS_READY) for name in names) else "no",
    }


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True)
    if done.returncode:
        raise SystemExit("Can't tell what changed: " + done.stderr.decode("utf-8", "replace"))
    return done.stdout.decode("utf-8", "replace")


def merged():
    """Main as it was, and with the pull request in it."""
    parents = git("rev-list", "--parents", "-n", "1", "HEAD").split()[1:]
    if len(parents) != 2:
        raise SystemExit("Can't tell what changed: this isn't the merge that GitHub makes.")
    return parents[0]


def main(args):
    before = git("merge-base", args[0], "HEAD").strip() if args else merged()
    # A renamed file is two, or one that was moved into docs would count as a document.
    names = list(filter(None, git("diff", "--no-renames", "--name-only", "-z", before, "HEAD").split("\0")))
    if not names:
        raise SystemExit("Can't tell what changed: there's no difference with main.")
    told = needed(names)
    said = "Only documents, so just the privacy check." if told["tests"] == "no" else (
        "Needed: " + ", ".join(json.loads(told["needed"])) + ".")
    print(said)
    for variable, text in (
        ("GITHUB_OUTPUT", "\n".join(f"{name}={value}" for name, value in told.items())),
        ("GITHUB_STEP_SUMMARY", f"### What this change needs\n\n{said}"),
    ):
        if os.environ.get(variable):
            with open(os.environ[variable], "a", encoding="utf-8") as file:
                file.write(text + "\n")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1:])
