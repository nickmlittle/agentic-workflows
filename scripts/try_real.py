"""Opens a second ae, apart from yours, that does real work on ae itself.

    uv run python scripts/try_real.py

On a Mac, in a terminal of your own. It has one project, agentic-workflows, as a fresh copy from GitHub,
and real AI tools. You ask its lead for something in the browser, and approve the work and the merge there.
That merge goes into the real main on GitHub.

Its settings, data, tickets and projects are all in one folder, `ae-real` in your home folder. The ae you
use, your own copy of the project and your other projects stay as they are.

Press Ctrl-C to stop. Run it again and it goes on where it was.

    --folder DIR     Another folder than ae-real. It has to be a new one, or one that this made
    --times FILE     Only write how long everything there took to this file, as a table. Also while it runs
"""

from __future__ import annotations

import argparse
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import textwrap
import threading
import webbrowser
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from ae import files, owner, process, projects, settings, worktrees  # noqa: E402
from ae.errors import AeError  # noqa: E402

PORT = 8247  # not ae's own, nor another script's, so the browser keeps nothing of them together
NAME = "agentic-workflows"
MADE = "made-by-try-real"  # so that it never uses a folder of someone else's
CHECKED = "checked"
NO_REPLY = "@users.noreply.github.com"

# Not `--isolated`, as for the tests by hand: a builder's uv may not install anything, so that
# finds nothing there. Both have the same Python, or the checks can't do without the network.
SETUP = "uv sync --python 3.10"
CHECKS = (
    "uv run --python 3.10 python scripts/privacy_check.py origin/main..HEAD"
    " && uv run --python 3.10 pytest -rs"
)
HELD_BACK = re.compile(r"^SKIPPED \[(\d+)\] .*a Mac's sandbox", re.MULTILINE)
PASSED = re.compile(r"(\d+) passed\b.* in [\d.]+s")

NOTES = f"""\
# Notes for {NAME}

- This is ae itself. `CONTRIBUTING.md` says how to work on it, and `PRODUCT.md` where it's going.
- The repo is public. Nothing about the owner goes into code, commits or pull requests.
- When you offer to switch work on, leave out `setup`, `checks` and `lands`: ae has the right ones. The command for
  the tests in `CONTRIBUTING.md` is for doing it by hand, and doesn't work for a builder here. As `leaves_out`, say
  that only the small set runs that decides a merge, that its tests marked `unheld` can't run in ae's sandbox, and that
  nothing is tried on Windows or Linux.
- All other tests run at night. A builder also runs those that go with what it changed.
- ae runs the tests in a sandbox. Those marked `unheld` can't run in there and are skipped, so their passing
  isn't known from ae's own checks. GitHub runs them at night, on a Mac.
- GitHub has to say `Ready to merge` before anything merges. ae waits for it.
"""


def main() -> int:
    asked = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    asked.add_argument("--folder", default=str(Path.home() / "ae-real"))
    asked.add_argument("--times", type=Path)
    given = asked.parse_args()
    try:
        # Whoever is at its page can have something merged into the real main.
        owner.must_be_here("Only the owner can start this.", "Run it in a terminal of your own.")
        if sys.platform != "darwin":
            raise AeError("This is only for a Mac, whose sandbox holds what the agents wrote.")
        yours = whats_yours()
        own = its_folder(Path(given.folder), yours)
        apart(own, yours)
        from ae.commands import app

        if given.times:
            app.take_out_times(given.times)
            return 0
        if app.open_another():
            print("It's running already, so this opened its page once more.")
            return 0
        print(what_it_is(own))
        input("\nPress Enter to go on, or Ctrl-C to leave it. ")
        make(own)
        with files.lock(own / "lock", 1) as only_one:
            if not only_one:
                raise AeError("It's being started already, in another window.", "Go on there.")
            set_up(own)
            try_the_checks(own)
            run()
    except AeError as error:
        print(f"\n{error} {error.next_step or ''}".rstrip())
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nStopped. Run it again to go on.")
        return 1
    return 0


def what_it_is(own: Path) -> str:
    """For the owner to read before anything starts."""
    points = (
        "The agents are real, so all that they do uses your allowance.",
        "If you say yes to a merge there, it goes into the real main on GitHub, where everyone can see it. "
        "Nothing goes to GitHub before that yes.",
        "The ae you use, its settings and tickets, your own copy of the project and your other projects aren't changed.",
        "Claude Code builds and Codex reviews, unless you choose something else on the page.",
        f"Everything is in {own}. Press Ctrl-C to stop, and run this again to go on.",
    )
    wrapped = [textwrap.fill(one, 90, initial_indent="- ", subsequent_indent="  ", break_long_words=False,
                             break_on_hyphens=False) for one in points]
    return "\n".join([
        f"This is real. It opens a second ae, with one project in it: {NAME} itself.", "", *wrapped, "",
        "To throw it all away, also work that isn't merged, stop it and run:", "",
        f"    rm -rf {shlex.quote(str(own))}", "",
        "What's on GitHub by then stays there, and so do the records that Claude Code and Codex keep of their talks.",
    ])


# Keeping it apart.


def whats_yours() -> dict[str, list[Path]]:
    """The owner's own places, by what the settings say before this has its own."""
    usual = (Path.home() / ".config" / "ae", Path.home() / ".local" / "share" / "ae")
    common = Path(_git(REPO, "rev-parse", "--path-format=absolute", "--git-common-dir"))
    return {
        "ae": _each(settings.config_dir(), settings.data_dir(), *usual),
        "code": _each(REPO, common.parent, settings.load_settings().projects_path),
    }


def its_folder(wanted: Path, yours: dict[str, list[Path]]) -> Path:
    """The one it has everything in. Refused if anything else could be in there, or around it."""
    own = Path(os.path.abspath(wanted.expanduser())).resolve()
    for place in (Path.home().resolve(), *yours["ae"], *yours["code"]):
        if own == place or own in place.parents or (place in own.parents and place != Path.home().resolve()):
            raise AeError(f"{own} is in or around {place}, which is yours.", "Choose a new folder with --folder.")
    if own.exists() and not (own / MADE).is_file():
        raise AeError(f"{own} is there already, and this didn't make it. Nothing in it was touched.",
                      "Choose a new folder with --folder.")
    return own


def apart(own: Path, yours: dict[str, list[Path]]) -> None:
    """From here on, this program and all it starts use its own places. ae itself stays as it is."""
    os.environ.update(AE_CONFIG_DIR=str(own / "settings"), AE_DATA_DIR=str(own / "data"))
    # `uv run` puts the Python of the copy that this is in first, and the agents would use that.
    python = os.environ.pop("VIRTUAL_ENV", "")
    if python:
        ours = {str(Path(python, name)) for name in ("bin", "Scripts")}
        os.environ["PATH"] = os.pathsep.join(
            folder for folder in os.environ.get("PATH", "").split(os.pathsep) if folder not in ours)

    from ae.rules import worker
    from ae.service import desk

    # ae shuts the settings and data that it uses itself. Those of the owner's real ae have to be shut too.
    worker.REMEMBERS = (*worker.REMEMBERS, *(str(place) for place in yours["ae"]))
    usual = desk._setup_of
    desk._setup_of = lambda main: SETUP if main.name == NAME else usual(main)


# Getting it ready.


def make(own: Path) -> None:
    if not own.exists():
        own.mkdir(parents=True, mode=0o700)
        (own / MADE).write_text("scripts/try_real.py of agentic-workflows made this folder.\n", encoding="utf-8")


def set_up(own: Path) -> None:
    """What isn't there yet. What is there stays, also if it was stopped halfway."""
    from ae import sessions
    from ae.service import merging

    for name, needed in (("claude", True), ("codex", False)):
        tool = sessions.get(name)
        if tool.find() is None:
            if needed:
                raise AeError(f"{tool.label} isn't on this laptop.", tool.how_to_install)
            print(f"{tool.label} isn't on this laptop, so Claude Code reviews too.")
    clone = own / "projects" / NAME
    if not clone.exists():
        print("Getting a fresh copy from GitHub.", flush=True)
        _clone(own / "cloning", clone)
    _identity(clone)
    if not settings.settings_path().exists():
        settings.save_settings(settings.Settings(tool="claude", projects_folder=str(own / "projects")))
    if not settings.project_path(NAME).exists():
        settings.save_project(NAME, settings.ProjectSettings(check_command=CHECKS))
    notes = settings.project_notes_path(NAME)
    if not notes.exists():
        notes.write_text(NOTES, encoding="utf-8")
    merging._repo_of(clone)  # `gh` is there, signed in and means the same repo. Better known now than at the merge
    worktrees._fast_forward(clone, worktrees.base_of(NAME), print)


def _clone(half: Path, clone: Path) -> None:
    """In another place until it's whole, so that half a copy is never used."""
    address = _git(REPO, "config", "remote.origin.url")
    if not projects.ON_GITHUB.search(address):
        raise AeError(f"origin of {REPO} isn't on GitHub, so there's nothing to copy.")
    name, email = _identity(REPO)
    shutil.rmtree(half, ignore_errors=True)
    done = subprocess.run(["git", "clone", "--quiet", address, str(half)])
    if done.returncode:
        raise AeError("The copy from GitHub didn't work. What git said is above.")
    # A new copy would have the laptop's usual address, which may be a private one.
    _git(half, "config", "user.name", name)
    _git(half, "config", "user.email", email)
    clone.parent.mkdir(exist_ok=True)
    half.rename(clone)


def _identity(folder: Path) -> tuple[str, str]:
    """Who commits there, by all that git goes by. Everyone can see it, so only a no-reply address."""
    found = []
    for who in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
        name, _, rest = _git(folder, "var", who).rpartition(" <")
        email = rest.partition(">")[0]
        if not email.lower().endswith(NO_REPLY):
            raise AeError("Commits would have an address of yours that isn't a no-reply one, for everyone to see.",
                          f"In {folder}, run `git config user.email` with the one that GitHub gives you.")
        found.append((name, email))
    return found[0]


def try_the_checks(own: Path) -> None:
    """Once, on what's on main now: whether they pass in the sandbox that ae runs them in."""
    from ae.service import checks, workers
    from ae.sessions import program

    known = own / CHECKED
    if known.exists():
        print(known.read_text(encoding="utf-8").strip())
        return
    clone = own / "projects" / NAME
    tree = own / "trying-the-checks"
    print("The first time, it tries the tests as ae will run them. That takes a minute or two.", flush=True)
    program.end_leftovers()  # of a start that was killed, as those may still write in there
    _remove(clone, tree)
    _git(clone, "worktree", "add", "--quiet", "--detach", str(tree), "origin/main")
    try:
        cache = workers.cache_of(tree)
        for command, network in ((SETUP, True), (CHECKS, False)):
            ran = checks.run(command, tree, cache, network=network)
            if not ran.passed:
                raise AeError(f"{ran.said[-3000:]}\n\n`{command}` didn't pass, so nothing was started. {ran.why}",
                              "What it said is above. Run this again to try once more.")
    except KeyboardInterrupt:
        program.stop_all()  # or the tests go on writing in what's removed now
        raise
    finally:
        _remove(clone, tree)
    told = how_it_went(ran.said)
    known.write_text(told + "\n", encoding="utf-8")
    print(told)


def how_it_went(said: str) -> str:
    passed, held_back = PASSED.search(said), sum(map(int, HELD_BACK.findall(said)))
    return (
        f"The tests that decide a merge pass here, as ae runs them: {passed[1] if passed else 'an unknown number'} passed.\n"
        f"{held_back} more can't run in the sandbox, so ae skips them each time and doesn't know whether they pass.\n"
        "GitHub runs them at night, on a Mac."
    )


def _remove(clone: Path, tree: Path) -> None:
    if tree.exists():
        shutil.rmtree(tree)
    _git(clone, "worktree", "prune")


# Running it.


def run(show: Callable[[str], object] = webbrowser.open, port: int = PORT) -> None:
    """As `ae app` does, until Ctrl-C."""
    from ae import service
    from ae.commands import app
    from ae.service import work
    from ae.sessions import program

    page, end = Path(service.__file__).with_name("page"), threading.Event()
    before = {one: signal.signal(one, lambda *_: end.set()) for one in app._signals()}
    try:
        program.end_leftovers()
        with service.start(page, work.Team, port, show) as running:
            with files.noted(app._address_file(), running.server.name):
                print("\nIt's running, and your browser opens its page. Tell the lead there what you want.")
                print("Keep this window open. Press Ctrl-C here to stop, and run this again to go on.", flush=True)
                show(running.one_time_url())
                while not end.wait(0.5):
                    pass
                print("\nStopping. Everything is saved.")
    finally:
        for one, handler in before.items():
            signal.signal(one, handler)


def _each(*places: Path) -> list[Path]:
    return list(dict.fromkeys(place.expanduser().resolve() for place in places))


def _git(folder: Path, *what: str) -> str:
    done = process.run(["git", *what], folder)
    if done.returncode:
        raise AeError(f"git couldn't do `{what[0]}` in {folder}. {done.stderr.strip()}".strip())
    return done.stdout.strip()


if __name__ == "__main__":
    raise SystemExit(main())
