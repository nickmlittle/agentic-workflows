"""Fail if anything personal is about to be public.

    python scripts/privacy_check.py [from..to]

Looks through every file git has, and the commits in the range if one is given, for
email addresses other than no-reply ones and for paths inside someone's home folder.
A commit counts even if a later one takes the text out again: it can still be read.
It says where it found something but not what, because its log is public too.
"""

import re
import subprocess
import sys

EMAIL = re.compile(r"[\w.+-]+@(?:[\w-]+\.)+[a-z]{2,}", re.IGNORECASE)
NOT_PERSONAL = re.compile(
    r"(?:.+@users\.noreply\.github\.com|noreply@(?:github|anthropic)\.com|git@github\.com)",
    re.IGNORECASE,
)
HOME_FOLDER = re.compile(
    r"/Users/\w"
    r"|(?<![\w.~}])/home/\w"
    r"|(?i:\b[a-z]:[\\/]+users[\\/]+\w)"
)


def git(*args):
    done = subprocess.run(["git", *args], capture_output=True)
    if done.returncode:
        sys.stderr.write(done.stderr.decode("utf-8", "replace"))
        raise SystemExit(2)
    return done.stdout.decode("utf-8", "replace")


def problems(text):
    if any(not NOT_PERSONAL.fullmatch(email) for email in EMAIL.findall(text)):
        yield "an email address that isn't a no-reply one"
    if HOME_FOLDER.search(text):
        yield "a path in someone's home folder"


def look(where, text):
    found = False
    for number, line in enumerate(text.splitlines(), start=1):
        for problem in problems(line):
            print(f"{where}:{number}: {problem}")
            found = True
    return found


def main(commits):
    found = False
    top = git("rev-parse", "--show-toplevel").strip()
    names = git("-C", top, "ls-files", "-z").split("\0")
    for position, name in enumerate(filter(None, names), start=1):
        if list(problems(name)):
            print(f"The name of file {position} in `git ls-files` holds something personal")
            found = True
            continue
        found |= look(name, git("-C", top, "show", f":{name}"))
    if commits:
        for line in git("rev-list", "--parents", commits).splitlines():
            commit, *parents = line.split()
            details = git("show", "-s", "--format=%an <%ae>%n%cn <%ce>%n%B", commit)
            found |= look(f"commit {commit[:10]}", details)
            changes = git("show", "--format=", "--no-ext-diff", "--text", "-U0", commit)
            # A merge has a mark for each parent before the line.
            marks = max(1, len(parents))
            added = [line[marks:] for line in changes.splitlines() if line.startswith("+")]
            found |= look(f"commit {commit[:10]}, added line", "\n".join(added))
    return 1 if found else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
