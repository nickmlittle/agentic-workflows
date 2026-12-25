"""Worktrees: a folder of its own for each task.

git and GitHub are asked afresh each time, and nothing about a worktree is kept
anywhere else. Whatever happens along the way goes to `tell`, a line at a time.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import time
from contextlib import suppress
from dataclasses import dataclass, field, replace
from itertools import count
from pathlib import Path
from typing import Callable

from ae import process
from ae.errors import AeError
from ae.settings import ProjectSettings, load_project, load_settings, project_path

Tell = Callable[[str], None]
Confirm = Callable[[str, str], None]  # as `ae.owner.confirm`

# How often to try a folder that's in use, and the seconds between.
TRIES = 10
PAUSE = 0.5

# Letters, digits and a little more: what a branch and a folder can be called everywhere.
NAME = re.compile(r"\w[\w.-]*(/\w[\w.-]*)*")

# For each kind of project, the lock file, where things are installed, and the command.
# The first lock file found counts, and no command may change it.
INSTALLS = (
    (
        ("package-lock.json", "node_modules", ("npm", "ci")),
        ("pnpm-lock.yaml", "node_modules", ("pnpm", "install", "--frozen-lockfile")),
        ("yarn.lock", "node_modules", ("yarn", "install", "--frozen-lockfile")),
    ),
    (("uv.lock", ".venv", ("uv", "sync", "--frozen")),),
)


@dataclass(frozen=True)
class Worktree:
    project: str
    name: str
    main: Path  # the main checkout
    folder: Path
    main_branch: str = field(default="", compare=False)  # its name, if `make` could tell


@dataclass(frozen=True)
class Base:
    """What work starts from and is merged into: `origin` as it is right now, or this laptop."""

    main: str  # the name of the main branch
    main_ref: str
    branches: dict[str, str]  # on origin: branch -> its last commit
    local: bool = False  # work stays on this laptop, so origin is neither asked nor changed


def make(project: str, name: str, tell: Tell) -> Worktree:
    """The worktree for a task: the one that's there, or a new one."""
    tree = _worktree(project, name)
    there = tree.folder.exists()
    if there:
        _must_be_ours(tree)
        branch = _branch(tree.folder)
        if branch and branch != name and _same_folder(branch, name):
            raise AeError(f"{tree.folder} is already used for {branch}.", "Choose another name.")
    base = _on_this_laptop(tree)
    try:
        base = base or _fetch(tree.main)
    except AeError as error:
        if not there:
            raise
        tell(f"Couldn't fetch, so this may be behind. {error}")
    else:
        if name == base.main:
            raise AeError(f"{name} is the main branch.", "Choose a name for the task.")
        _fast_forward(tree.main, base, tell)
        if not there:
            _add(tree, base, tell)
    _prepare(tree, tell)
    return replace(tree, main_branch=base.main) if base else tree


def find(name: str) -> Worktree:
    """The worktree called that in the project you're in, or else in any project.

    Also by its folder's name, which starts with the project and is what lists show.
    """
    projects = load_settings().projects_path
    here = project_here(projects)
    if here:
        names = [here]
    else:
        names = sorted(path.name for path in projects.glob("*") if _is_main_checkout(path))
    found = {}  # each that fits -> what to call it when another fits too
    for project in names:
        tree = _worktree(project, name)
        if _is_ours(tree):
            found[tree] = tree.folder.name
        short = name[len(project) + 1 :]
        if name.startswith(f"{project}-") and can_be_named(short):
            tree = _worktree(project, short)
            if _is_ours(tree):
                found[tree] = short
    if not found:
        raise AeError(f"{here or projects} has no worktree called {name}.")
    if len(found) > 1:
        # Never a guess, as finishing closes the agent there.
        folders = ", ".join(tree.folder.name for tree in found)
        raise AeError(
            f"{name} could be more than one worktree: {folders}.",
            f"In the project's folder, use {' or '.join(found.values())}.",
        )
    return next(iter(found))


def finish(tree: Worktree, tell: Tell, confirm: Confirm, close_agent: Callable[[], None]) -> None:
    """Remove a worktree whose work is on main, and its branch. Refuse if anything could be lost."""
    _must_be_ours(tree)
    branch, tip = _nothing_left_over(tree)
    base = _on_this_laptop(tree) or _fetch(tree.main)
    _must_be_merged(tree, branch, tip, base, confirm)

    _fast_forward(tree.main, base, tell)
    close_agent()
    _wait_until_unused(tree.folder)
    # An agent can still write or commit as it closes, and the owner may have taken a while.
    try:
        unchanged = _nothing_left_over(tree) == (branch, tip)
    except AeError as error:
        raise AeError(f"{error} Nothing was removed.", error.next_step) from error
    if not unchanged:
        raise AeError(f"{tree.folder} changed while finishing. Nothing was removed.", "Try again.")
    _remove(tree, tell)
    _delete_branch(tree.main, branch, tip, base.branches.get(branch), tell)


def why_not_finished(tree: Worktree, base: Base, confirm: Confirm) -> str:
    """Why `finish` would refuse. Empty if it wouldn't. `confirm` hears what it would ask."""
    try:
        _must_be_ours(tree)
        branch, tip = _nothing_left_over(tree)
        _must_be_merged(tree, branch, tip, base, confirm)
    except AeError as error:
        return str(error)
    return ""


def base_of(project: str) -> Base:
    main = main_checkout(project)
    return _on_this_laptop(Worktree(project, "", main, main)) or _fetch(main)


def made_for(project: str) -> list[Worktree]:
    """The project's worktrees that are where `make` puts them, and no others."""
    main = main_checkout(project)
    start, found = f"{project}-", []
    for line in _git(main, "worktree", "list", "--porcelain").splitlines():
        folder = Path(line[len("worktree ") :])
        if not line.startswith("worktree ") or not folder.is_dir():
            continue
        if not os.path.samefile(folder.parent, main.parent) or not folder.name.startswith(start):
            continue
        tree = Worktree(project, folder.name[len(start) :], main, main.with_name(folder.name))
        if _is_ours(tree):
            found.append(tree)
    return found


def pull_request(project: str, number: int) -> tuple[str, str]:
    """A pull request's last commit, brought to this laptop, and the branch it's to be merged into."""
    main = main_checkout(project)
    try:
        done = process.run(
            ["gh", "pr", "view", str(number), "--json", "headRefOid,baseRefName"], cwd=main
        )
    except AeError as error:
        raise AeError(str(error), "ae finds pull requests with gh: https://cli.github.com") from error
    if done.returncode:
        raise AeError(f"gh can't find pull request {number} of {project}. {_why(done)}")
    try:
        pull = json.loads(done.stdout)
        commit, base = pull["headRefOid"], pull["baseRefName"]
    except (ValueError, TypeError, KeyError) as error:
        raise AeError("gh gave an answer ae doesn't understand.") from error
    into = f"+refs/heads/{base}:{_on_origin(base)}"
    _git(main, "fetch", "--quiet", "origin", f"refs/pull/{number}/head", into)
    if _ask(main, "cat-file", "-e", f"{commit}^{{commit}}").returncode:
        raise AeError(
            f"origin doesn't have the last commit of pull request {number}.",
            "If it has just changed, try again.",
        )
    return commit, base


def _nothing_left_over(tree: Worktree) -> tuple[str, str]:
    """The branch and its last commit, once nothing outside it could be lost."""
    own, _ = _git_folders(tree.folder) or (None, None)
    if own is None:
        raise AeError(f"{tree.folder} isn't a worktree any more.")
    here = Path.cwd()
    if any(os.path.samefile(tree.folder, place) for place in (here, *here.parents)):
        raise AeError(f"Can't remove {tree.folder} from in it.", f"Run this in {tree.main}.")
    lock = own / "locked"
    if lock.exists():
        reason = lock.read_text(encoding="utf-8", errors="replace").strip()
        raise AeError(f"{tree.folder} is locked. {reason}".strip(), "Unlock it with `git worktree unlock`.")
    # Said outright, because the owner's git settings may hide untracked files.
    changes = _git(
        tree.folder, "status", "--porcelain", "--untracked-files=normal", "--ignore-submodules=none"
    )
    if changes:
        files = changes.splitlines()
        more = [f"and {len(files) - 10} more"] if len(files) > 10 else []
        raise AeError(
            "\n".join([f"{tree.folder} has uncommitted or untracked files:", *files[:10], *more]),
            "Commit them, or delete what isn't needed.",
        )
    _nothing_git_overlooks(tree.folder)
    _no_env_file_only_here(tree)
    branch = _branch(tree.folder)
    if not branch:
        raise AeError(f"{tree.folder} isn't on a branch.", "Put its work on a branch first.")
    left = [other for other in _branches(tree.folder) if _same_folder(other, tree.name)]
    if left and branch not in left:
        # Not renamed but switched. Finishing would delete that branch, which others may share.
        raise AeError(
            f"{tree.folder} is on the branch {branch}, not {tree.name}.",
            f"Switch it back with `git switch {left[0]}`.",
        )
    return branch, _git(tree.folder, "rev-parse", "HEAD")


def _nothing_git_overlooks(folder: Path) -> None:
    """Refuse for work in a folder that `git status` calls clean."""
    for line in _git(folder, "ls-files", "-v", "--stage", "-z").split("\0"):
        details, _, name = line.partition("\t")
        if not name:
            continue
        tag, mode = details.split()[:2]
        if mode == "160000":
            raise AeError(
                f"{folder} has submodules, and git removes those only by force.",
                "Remove it by hand.",
            )
        # Marked --assume-unchanged or --skip-worktree. A sparse checkout marks files it left out.
        if (tag.islower() or tag == "S") and (folder / name).exists():
            raise AeError(
                f"git was told to overlook changes to {name} in {folder}.",
                "Run `git update-index --no-skip-worktree --no-assume-unchanged` on it, and look.",
            )
    installed = _installed()
    for place, folders, files in os.walk(folder):
        if Path(place) != folder and ".git" in (*folders, *files):
            raise AeError(
                f"There's another repo or worktree in {place}.",
                "Move or finish it, or delete it if a build tool put it there.",
            )
        folders[:] = [name for name in folders if name != ".git" and name not in installed]


def _no_env_file_only_here(tree: Worktree) -> None:
    """Refuse for an ignored .env file that isn't the same in the main checkout.

    Never says what's in one. Other ignored files go with the folder.
    """
    ignored = ("ls-files", "-z", "--others", "--ignored", "--exclude-standard")
    lost = []
    for name in _git(tree.folder, *ignored, "--", ":(glob,icase)**/.env*").split("\0"):
        file = tree.folder / name
        if not name or _installed().intersection(name.split("/")):
            continue
        if os.path.islink(file) and not os.path.exists(file):  # a link to nothing
            continue
        why = _why_not_same(file, tree.main / name, tree)
        if why:
            lost.append(f"{name} ({why})")
    if lost:
        # On one line, as Tidy up shows only the first.
        more = [f"and {len(lost) - 10} more"] if len(lost) > 10 else []
        raise AeError(
            f"{tree.folder} has files that would be lost: {', '.join([*lost[:10], *more])}.",
            f"The owner decides: copy what's needed to {tree.main}, or delete it here. "
            "An agent asks them first, and gives only the file's name, not what's in it.",
        )


def _why_not_same(file: Path, kept: Path, tree: Worktree) -> str:
    where = tree.main.name
    try:
        if not kept.is_file():
            return f"not in {where}"
        if any(os.path.samefile(tree.folder, place) for place in kept.resolve().parents):
            return f"only a link to it in {where}"
        # Windows editors may change line endings and nothing else.
        ours, theirs = (path.read_bytes().replace(b"\r\n", b"\n") for path in (file, kept))
    except OSError:
        return f"can't be compared with the one in {where}"
    return "" if ours == theirs else f"differs from the one in {where}"


def _installed() -> set[str]:
    """The folders that dependencies are installed in."""
    return {place for kind in INSTALLS for _, place, _ in kind}


def _must_be_merged(tree: Worktree, branch: str, tip: str, base: Base, confirm: Confirm) -> None:
    if branch.casefold() == base.main.casefold():
        raise AeError(f"{tree.folder} is on {branch}, the main branch.", "Nothing was changed.")
    if not _contains(tree.main, base.main_ref, tip):
        if base.local:
            raise AeError(
                f"{branch} isn't merged into {base.main} on this laptop.",
                "Merge it there first, keeping its commits: not as a squash.",
            )
        merged = _merged_tips(tree.main, branch, base.main)
        if isinstance(merged, str):
            commits = _git(tree.main, "log", "--format=  %h %s", f"{base.main_ref}..{tip}")
            confirm(
                f"{branch} has commits that aren't on {base.main} as they are:\n{commits}\n"
                f"They may have been squashed into one, but GitHub can't say: {merged}\n"
                f"If they weren't merged, finishing would lose them.",
                branch,
            )
        elif tip not in merged:
            if merged:
                number = max(merged.values())
                raise AeError(
                    f"#{number} was merged from {branch}, but with a different last commit.",
                    f"If it's only behind, run `git pull origin pull/{number}/head` there. "
                    "If not, merge what was added since.",
                )
            raise AeError(f"{branch} isn't merged into {base.main}.", "Merge its pull request first.")
    theirs = base.branches.get(branch)
    if theirs and not (
        _contains(tree.main, tip, theirs) or _contains(tree.main, base.main_ref, theirs)
    ):
        raise AeError(
            f"{branch} on origin has commits that aren't in {tree.folder} or on {base.main}.",
            "Someone may still be working on it. Look at those first.",
        )


def _contains(main: Path, tip: str, commit: str) -> bool:
    """False too for a commit this laptop hasn't got."""
    return not _ask(main, "merge-base", "--is-ancestor", commit, tip).returncode


def _merged_tips(main: Path, branch: str, into: str) -> dict[str, int] | str:
    """The last commit of each pull request merged from a branch, and its number.

    Or, when GitHub can't be asked, why not.
    """
    asked = ("--head", branch, "--base", into, "--state", "merged", "--limit", "100")
    try:
        done = process.run(["gh", "pr", "list", *asked, "--json", "number,headRefOid"], cwd=main)
        if done.returncode:
            return _why(done)
        return {pull["headRefOid"]: pull["number"] for pull in json.loads(done.stdout)}
    except AeError as error:
        return str(error)
    except (ValueError, TypeError, KeyError):
        return "gh gave an answer ae doesn't understand."


def _remove(tree: Worktree, tell: Tell) -> None:
    own, _ = _git_folders(tree.folder) or (None, None)
    # git looks for changes once more itself, so it too must be told to see them all.
    show_all = ("-c", "status.showUntrackedFiles=normal")
    removed = _ask(tree.main, *show_all, "worktree", "remove", str(tree.folder))
    if own is not None and own.exists():
        raise AeError(f"git wouldn't remove {tree.folder}. {_why(removed)}")
    if tree.folder.exists():
        tell(f"Couldn't delete all of {tree.folder}. Its work is merged: delete what's left by hand.")
    else:
        tell(f"Removed {tree.folder}.")


def _wait_until_unused(folder: Path) -> None:
    """Windows won't delete what's in use, and git would stop half-way and forget the worktree.

    Moving the folder fails for the same reasons, but moves all of it or nothing.
    """
    aside = _aside(folder)
    try:
        _move(folder, aside)
    except OSError as error:
        raise AeError(
            f"Something is still using {folder}, so it and its branch are still there. {error}",
            "Close what's open in it, and run this again.",
        ) from error
    finally:
        if aside.exists():
            _put_back(aside, folder)


def _put_back(aside: Path, folder: Path) -> None:
    try:
        _move(aside, folder)
    except KeyboardInterrupt:
        _move(aside, folder)  # first things first
        raise
    except OSError as error:
        raise AeError(
            f"Nothing was removed, but {folder} is now called {aside.name}. {error}",
            "Rename it back, and run this again.",
        ) from error


def _move(source: Path, target: Path) -> None:
    for _ in range(TRIES - 1):
        try:
            return os.rename(source, target)
        except OSError:
            time.sleep(PAUSE)
    os.rename(source, target)


def _delete_branch(main: Path, branch: str, tip: str, theirs: str | None, tell: Tell) -> None:
    if _git(main, "rev-parse", f"refs/heads/{branch}") != tip:
        tell(f"Kept the branch {branch}: it got another commit at the last moment.")
        return
    deleted = _ask(main, "branch", "--quiet", "-D", branch)
    if deleted.returncode:
        tell(f"Couldn't delete the branch {branch}. {_why(deleted)}")
    else:
        tell(f"Deleted the branch {branch}.")
    if theirs:
        # Only if it's still at the commit that was checked.
        lease = f"--force-with-lease=refs/heads/{branch}:{theirs}"
        pushed = _ask(main, "push", "--quiet", lease, "origin", f":refs/heads/{branch}")
        if pushed.returncode:
            tell(f"Couldn't delete {branch} on origin. {_why(pushed)}")


def can_be_named(name: str) -> bool:
    if not NAME.fullmatch(name):
        return False
    return not _ask(None, "check-ref-format", f"refs/heads/{name}").returncode


def free_name(
    project: str, wanted: str, is_taken: Callable[[str], bool] = lambda name: False
) -> str:
    """The name wanted, or with a number after it, so that nothing older is picked up under it."""
    main = main_checkout(project)
    listed = _git(main, "worktree", "list", "--porcelain").splitlines()
    folders = {Path(line[9:]).name.casefold() for line in listed if line[:9] == "worktree "}
    branches = [*_branches(main), *base_of(project).branches]

    def is_free(name: str) -> bool:
        folder = main.with_name(folder_for(project, name))
        if folder.name.casefold() in folders or folder.exists() or _aside(folder).exists():
            return False
        # git keeps branches as files, so one can't be called what others have before a slash.
        below = f"{name}/".casefold()
        if any(_same_folder(one, name) or one.casefold().startswith(below) for one in branches):
            return False
        return not is_taken(name)

    names = (wanted if number == 1 else f"{wanted}-{number}" for number in count(1))
    return next(filter(is_free, names))


def needs_first_commit(main: Path) -> bool:
    """Whether it's a new repo: no commits, and no history of another copy's either."""
    has_head = not _ask(main, "rev-parse", "--verify", "--quiet", "HEAD").returncode
    return not has_head and not _git(main, "for-each-ref", "--count=1")


class NoName(AeError):
    """git has no name or email to sign with. The panel asks the owner for what's `missing`."""

    def __init__(self, folder: Path, missing: tuple[str, ...], problem: str = "") -> None:
        what = " and ".join(missing)
        commands = " and ".join(f'`git config --global user.{one} "your {one}"`' for one in missing)
        super().__init__(
            problem or f"git doesn't know your {what} yet, and signs everything it saves with "
            f"your name and email.",
            f"In a terminal, run {commands}.",
        )
        self.folder = folder
        self.missing = missing


def _not_known(folder: Path) -> tuple[str, ...]:
    """Which of name and email git lacks there, for an author or a committer.

    Asked in the repo, as the owner may have another name for some folders. Never a guess of
    git's own, which would put the laptop's name on every commit.
    """

    # git commits with $EMAIL, but not when it's told not to guess, here or by the owner.
    already = ["email"] if os.environ.get("EMAIL", "").strip() else []
    if already and _ask(folder, "config", "--bool", "user.useConfigOnly").stdout.strip() == "true":
        already = []

    def signed(*given: str) -> str:
        """What git would sign with, given these. Empty if it can't."""
        told = [part for one in (*already, *given) for part in ("-c", f"user.{one}=x")]
        asked = [
            _ask(folder, "-c", "user.useConfigOnly=true", *told, "var", who)
            for who in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT")
        ]
        return "" if any(one.returncode for one in asked) else "".join(one.stdout for one in asked)

    both = signed("name", "email")
    if not both:  # something else is wrong, and git says what as it commits
        return ()
    named = signed("name")
    # git does with an empty email, such as when only the author has one.
    no_email = not named or named.count("<>") > both.count("<>")
    lacks = {"name": not signed("email"), "email": no_email}
    return tuple(one for one, lacking in lacks.items() if lacking)


def sign_as(folder: Path, who: dict[str, str]) -> None:
    """Save the owner's name and email in git's own settings, but only what it still lacks there."""
    for one in _not_known(folder):
        # Not known in this repo, there may still be one for all the others.
        if one not in who or _ask(folder, "config", "--global", f"user.{one}").stdout.strip():
            continue
        saved = _ask(folder, "config", "--global", f"user.{one}", who[one])
        if saved.returncode:
            # Without git's own words: they come again if the commands fail too.
            left = _not_known(folder)
            problem = f"Your {' and '.join(left)} couldn't be saved in git's settings."
            raise NoName(folder, left, problem)
    _must_know_who(folder)


def _must_know_who(folder: Path) -> None:
    missing = _not_known(folder)
    if missing:
        raise NoName(folder, missing)


def add_first_commit(main: Path) -> None:
    """An empty one, for work to start from. The owner's files stay as they are, also staged ones."""
    if not needs_first_commit(main):
        return
    _must_know_who(main)
    # Not `git commit`, which would take in what's staged and run the repo's hooks.
    nothing = _git(main, "hash-object", "-w", "-t", "tree", "--stdin")
    commit = _git(main, "commit-tree", nothing, "-m", "Start")
    _git(main, "update-ref", "HEAD", commit, "")  # only if it still has none


def must_have_git() -> None:
    done = _ask(None, "--version")  # raises if it isn't there at all
    if done.returncode:  # such as on a Mac that has yet to install it
        raise AeError(f"git doesn't run on this laptop. {_why(done)}")


def start_repo(folder: Path) -> None:
    """git in a new folder, on `main`, with an empty first commit. Goes on from a try that failed."""
    _git(folder.parent, "init", "--quiet", str(folder))
    if not needs_first_commit(folder):
        return
    _git(folder, "symbolic-ref", "HEAD", "refs/heads/main")  # `init -b` needs a newer git
    add_first_commit(folder)


def _worktree(project: str, name: str) -> Worktree:
    if not can_be_named(name):
        raise AeError(
            f"{name!r} can't be the name of a branch and a folder.",
            "Use letters, digits and dashes, such as fix-login.",
        )
    main = main_checkout(project)
    folder = main.with_name(folder_for(project, name))
    if _aside(folder).exists() and not folder.exists():
        raise AeError(
            f"{_aside(folder)} was left behind when ae was stopped half-way.",
            f"Rename it to {folder.name}, and run this again.",
        )
    return Worktree(project, name, main, folder)


def main_checkouts() -> list[Path]:
    """Every repo in the projects folder, without asking git, as there may be many."""
    folder, found = load_settings().projects_path, []
    names = sorted(os.listdir(folder)) if folder.is_dir() else []
    for name in names:
        with suppress(OSError):  # one that this laptop won't open
            # In a worktree, .git is a file.
            if (folder / name / ".git" / "HEAD").is_file():
                found.append(folder / name)
    return found


def last_changed(main: Path) -> float:
    """When something was last committed or switched to there, roughly."""
    times = [0.0]
    for name in ("HEAD", "logs/HEAD"):
        with suppress(OSError):
            times.append((main / ".git" / name).stat().st_mtime)
    return max(times)


def main_checkout(project: str) -> Path:
    projects = load_settings().projects_path
    main = projects / project
    if Path(project).name != project or not _is_main_checkout(main):
        raise AeError(f"{project!r} isn't a repo in {projects}.", "Use the name of the repo's folder.")
    return main


def as_on_disk(project: str) -> str:
    """The project's name with its folder's own capitals, which most laptops don't insist on."""
    main = main_checkout(project)
    names = os.listdir(main.parent)
    if project in names:
        return project
    return next((name for name in names if name.casefold() == project.casefold()), project)


def folder_for(project: str, name: str) -> str:
    """What a task's folder is called, and its agent."""
    return f"{project}-{_folder_name(name)}"


def folder_of(project: str, name: str) -> Path:
    """Where a task's worktree is, or would be."""
    return main_checkout(project).with_name(folder_for(project, name))


def name_in(project: str, folder: Path) -> str:
    """The name that `make` takes for the worktree in a folder: its branch may have a slash."""
    name, branch = folder.name[len(project) + 1 :], _branch(folder)
    return branch if _same_folder(branch, name) else name


def _folder_name(name: str) -> str:
    return name.replace("/", "-")


def _same_folder(one: str, other: str) -> bool:
    """Most Macs and Windows don't tell capitals apart."""
    return _folder_name(one).casefold() == _folder_name(other).casefold()


def _only_capitals_differ(one: str, other: str) -> bool:
    """In the first part that differs: git keeps a branch's parts as folders."""
    for ours, theirs in zip(one.split("/"), other.split("/")):
        if ours != theirs:
            return ours.casefold() == theirs.casefold()
    return False


def _aside(folder: Path) -> Path:
    return folder.with_name(f"{folder.name}.ae-moving")


def _is_main_checkout(folder: Path) -> bool:
    found = _git_folders(folder)
    return found is not None and os.path.samefile(*found)


def project_here(projects: Path) -> str:
    """The project the current folder is in, the same from a worktree as from the main checkout."""
    asked = _ask(None, "rev-parse", "--git-common-dir")
    if asked.returncode:
        return ""
    main = Path(asked.stdout.strip()).resolve().parent
    if not _is_main_checkout(main) or not projects.is_dir():
        return ""
    return main.name if os.path.samefile(main.parent, projects) else ""


def _is_ours(tree: Worktree) -> bool:
    found, main = _git_folders(tree.folder), _git_folders(tree.main)
    if not found or not main or os.path.samefile(*found):
        return False
    return os.path.samefile(found[1], main[1])


def _must_be_ours(tree: Worktree) -> None:
    if not _is_ours(tree):
        raise AeError(f"{tree.folder} isn't a worktree of {tree.project}.", "Choose another name.")


def identity(folder: Path) -> str:
    """Another one when a worktree is removed and made again. Empty for anything else."""
    own, shared = _git_folders(folder) or (None, None)
    if own is None or own == shared:
        return ""
    # git writes this file as it makes the worktree, and never again.
    return str((own / "commondir").stat().st_mtime_ns)


def main_of(folder: Path) -> Path | None:
    """The main checkout of a worktree. None for anything else."""
    own, shared = _git_folders(folder) or (None, None)
    return shared.parent if shared and shared != own and shared.name == ".git" else None


def _git_folders(folder: Path) -> tuple[Path, Path] | None:
    """Where git keeps this checkout's things, and its repo's. The same for a main checkout.

    None unless `folder` is itself the top of a checkout.
    """
    if not folder.is_dir():
        return None
    asked = _ask(folder, "rev-parse", "--show-toplevel", "--git-dir", "--git-common-dir")
    if asked.returncode:
        return None
    top, own, shared = ((folder / line).resolve() for line in asked.stdout.splitlines())
    return (own, shared) if os.path.samefile(top, folder) else None


def _on_this_laptop(tree: Worktree) -> Base | None:
    """The laptop's own main, if this project's work stays here."""
    main = (load_project(tree.project) or ProjectSettings()).local_main
    if not main:
        return None
    if main not in _branches(tree.main):
        raise AeError(
            f"{tree.project}'s settings say its main branch is {main}, and there's no such branch.",
            f"Run `ae setup {tree.project}`, or correct local_main in {project_path(tree.project)}. "
            "A new repo needs a first commit.",
        )
    return Base(main, f"refs/heads/{main}", {}, local=True)


def _fetch(main: Path) -> Base:
    if _ask(main, "remote", "get-url", "origin").returncode:
        raise AeError(
            f"{main.name} has no remote called origin.",
            "Put it on GitHub, or wherever its code is shared. "
            f"Or choose to keep its work on this laptop, with `ae setup {main.name}`.",
        )
    _git(main, "fetch", "--quiet", "--prune", "origin")
    default, branches = "", {}
    for line in _git(main, "ls-remote", "--symref", "origin", "HEAD", "refs/heads/*").splitlines():
        value, _, ref = line.partition("\t")
        if value.startswith("ref: refs/heads/") and ref == "HEAD":
            default = value[len("ref: refs/heads/") :]
        elif ref.startswith("refs/heads/"):
            branches[ref[len("refs/heads/") :]] = value
    if default not in branches:
        raise AeError(f"Can't tell which branch of {main.name} is the main one.")
    return Base(default, _on_origin(default), branches)


def _fast_forward(main: Path, base: Base, tell: Tell) -> None:
    branch = base.main
    if base.local or _branch(main) != branch:
        return
    if _git(main, "status", "--porcelain", "--untracked-files=no"):
        tell(f"Left {branch} as it is in {main}: it has uncommitted changes.")
        return
    # Without the second option git replaces ignored files without a word.
    merged = _ask(main, "merge", "--ff-only", "--no-overwrite-ignore", "--quiet", base.main_ref)
    if merged.returncode:
        tell(f"Couldn't bring {branch} up to date in {main}. {_why(merged)}")


def _add(tree: Worktree, base: Base, tell: Tell) -> None:
    folder, name = str(tree.folder), tree.name
    listed = _git(tree.main, "worktree", "list", "--porcelain").splitlines()
    known = {str(Path(line[9:]).resolve()).casefold() for line in listed if line[:9] == "worktree "}
    if str(tree.folder.resolve()).casefold() in known:
        raise AeError(
            f"git still has a worktree at {folder}, but the folder is gone.",
            f"If it was moved, put it back. If not, run `git worktree prune` in {tree.main}.",
        )
    ours = _branches(tree.main)
    for branch in (*ours, *base.branches):
        # Where capitals aren't told apart, git would open that branch under this name.
        if _only_capitals_differ(branch, name):
            raise AeError(f"There's already a branch called {branch}.", "Use that name, or another.")
    if name in ours:
        _git(tree.main, "worktree", "add", "--quiet", folder, name)
        tell(f"Picked up the branch {name}, which was already there.")
    elif name in base.branches:
        _git(tree.main, "worktree", "add", "--quiet", "--track", "-b", name, folder, _on_origin(name))
        tell(f"Picked up the branch {name}, which was already on origin.")
    else:
        # Tracking main would send a plain `git push` there.
        _git(tree.main, "worktree", "add", "--quiet", "--no-track", "-b", name, folder, base.main_ref)


def _prepare(tree: Worktree, tell: Tell) -> None:
    settings = load_project(tree.project) or ProjectSettings()
    if settings.copy_env_files:
        _copy_env_files(tree, tell)
    if settings.install_dependencies:
        _install(tree.folder, tell)


def _copy_env_files(tree: Worktree, tell: Tell) -> None:
    # --directory names an ignored folder without going into it.
    ignored = _git(
        tree.main, "ls-files", "-z", "--others", "--ignored", "--exclude-standard", "--directory"
    )
    for name in ignored.split("\0"):
        source, copy = tree.main / name, tree.folder / name
        if not source.name.startswith(".env") or not source.is_file():
            continue
        if copy.exists() or not copy.parent.is_dir():
            continue
        # The branch may not ignore what the main checkout does.
        if _ask(tree.folder, "check-ignore", "--quiet", "--", name).returncode:
            tell(f"Didn't copy {name}: git doesn't ignore it on this branch.")
            continue
        shutil.copy2(source, copy)
        tell(f"Copied {name}.")


def _install(folder: Path, tell: Tell) -> None:
    for kind in INSTALLS:
        found = next((choice for choice in kind if (folder / choice[0]).is_file()), None)
        if not found or (folder / found[1]).exists():
            continue
        _run_install(folder, found[1], found[2], tell)


def _run_install(folder: Path, place: str, command: tuple[str, ...], tell: Tell) -> None:
    said = " ".join(command)
    tell(f"Installing dependencies with {said}.")
    worked = False
    try:
        done = process.run(command, cwd=folder)
        worked = not done.returncode
        if not worked:
            tell(f"{said} failed. {_why(done)}")
    except AeError as error:
        tell(f"Couldn't install dependencies. {error}")
    finally:
        if not worked:
            # Half of it would look like all of it next time.
            shutil.rmtree(folder / place, ignore_errors=True)


def _on_origin(branch: str) -> str:
    return f"refs/remotes/origin/{branch}"


def _branch(folder: Path) -> str:
    """The branch checked out there. Empty when there is none."""
    return _git(folder, "branch", "--show-current")


def _branches(folder: Path) -> list[str]:
    return _git(folder, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads").splitlines()


def _git(folder: Path, *args: str) -> str:
    done = _ask(folder, *args)
    if done.returncode:
        raise AeError(f"git {args[0]} failed in {folder}. {_why(done)}")
    return done.stdout.strip("\r\n")  # a file's name may begin with a space


def _ask(folder: Path | None, *args: str) -> subprocess.CompletedProcess[str]:
    return process.run(["git", *args], cwd=folder)


def _why(done: subprocess.CompletedProcess[str]) -> str:
    """The end of what a program said, which is where the reason is."""
    return "\n".join((done.stderr.strip() or done.stdout.strip()).splitlines()[-5:])
