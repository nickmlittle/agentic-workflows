"""Worktrees: a folder of its own for each task.

git and GitHub are asked afresh each time, and nothing about a worktree is kept
anywhere else. Whatever happens along the way goes to `tell`, a line at a time.
"""

from __future__ import annotations

import fnmatch
import json
import os
import queue
import re
import shutil
import stat
import subprocess
import threading
import time
from contextlib import suppress
from dataclasses import dataclass, field, replace
from itertools import count
from pathlib import Path
from typing import Callable, Iterable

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


def add(main: Path, wanted: str, base: Base, tell: Tell) -> Worktree:
    """A new worktree beside this checkout, for a piece of work of ae's own. It isn't got ready.

    Its branch is new too, so it never goes on from someone else's. `base` says where it starts, and
    nothing else is asked: not the settings, and not origin.
    """
    if not can_be_named(wanted):
        raise AeError(f"{wanted!r} can't be the name of a branch and a folder.")
    name = _free_name(main, wanted, [*_branches(main), *base.branches, base.main])
    tree = Worktree(main.name, name, main, main.with_name(folder_for(main.name, name)), base.main)
    _add(tree, base, tell)
    return tree


def finish(
    tree: Worktree, tell: Tell, confirm: Confirm, close_agent: Callable[[], None], base: Base | None = None
) -> None:
    """Remove a worktree whose work is on main, and its branch. Refuse if anything could be lost.

    Without a `base`, the project's settings say where that is.
    """
    _must_be_ours(tree)
    branch, tip = _nothing_left_over(tree)
    base = base or _on_this_laptop(tree) or _fetch(tree.main)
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


def base_of(project: str) -> Base:
    main = main_checkout(project)
    return _on_this_laptop(Worktree(project, "", main, main)) or _fetch(main)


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


# Every worktree in the projects folder, for the owner to delete from in the panel.
# Only they get these looser rules: agents have `finish`.

MERGED, EMPTY, OPEN, UNSURE, UNMERGED = "merged", "empty", "open", "unsure", "unmerged"

ANSWERS_WITHIN = 15  # seconds, for origin and GitHub each
FETCHES_WITHIN = 30
LOOKS_WITHIN = 60  # for all of it. What's left then is named, but not listed.
AT_ONCE = threading.BoundedSemaphore(8)  # questions to GitHub
DEEP = 3  # how many ordinary folders a repo may be in, inside the projects folder

# Branches that others start from. Fully merged, they'd look finished with.
START_FROM_IT = "others start from it"
SHARED = re.compile(
    r"main|master|trunk|develop|development|dev|staging|production|prod|live|qa|uat|testing"
    r"|integration|next(-(major|minor|release))?|(support|maintenance|maint|lts)([/-].*)?|alpha|beta|canary|nightly|gh-pages|stable([/-].*)?|releases?([/-]v?\d.*|/.*)?"
    r"|v\d+(\.[\dx]+)*|\d+(\.[\dx]+)+(-(stable|dev|maint|lts))?",  # such as v2 and 1.x, but not 12, which may be a ticket
    re.IGNORECASE,
)
SETTING = re.compile(r"(?:export\s+)?([A-Z][A-Z0-9_]{0,60})\s*=(.*)")


@dataclass(frozen=True)
class Unsaved:
    """A file that goes with the folder. `mark` differs once it's written to again.

    So does `main_mark`, for the main checkout's own .env file of that name.
    """

    name: str
    how: str
    mark: tuple[int, ...] = (0, 0)
    main_mark: tuple[int, ...] = ()


@dataclass(frozen=True)
class State:
    """What's in a worktree, as this laptop can tell. The same twice: nothing has changed."""

    identity: str
    branch: str  # empty when none is checked out
    tip: str
    files: tuple[Unsaved, ...]  # not committed
    env: tuple[Unsaved, ...]  # .env files that the main checkout hasn't got like that
    loose: int  # commits that no branch keeps
    stays: str  # why it can't be removed safely, and what to do about it
    changed: float = field(compare=False)  # when, roughly


@dataclass(frozen=True)
class Pull:
    number: int
    tip: str
    into: str
    state: str
    draft: bool
    decision: str
    from_fork: bool


@dataclass(frozen=True)
class Around:
    """What a repo's worktrees are compared with."""

    base: Base | None  # None if ae can't tell which branch is the main one
    answered: bool = True  # whether origin could be asked, if there is one
    shared: bool = False  # it has a remote
    kept: bool = False  # the owner chose to keep its work on this laptop, so GitHub isn't asked
    why: str = ""  # why it couldn't be asked, or there's no base
    twice: frozenset[str] = frozenset()  # branches that more than one of its folders has

    @property
    def only_here(self) -> bool:
        """It's compared with this laptop's main, though it may have been merged elsewhere."""
        return bool(self.base) and self.base.local and self.shared


@dataclass(frozen=True)
class Found:
    """A worktree in the list, and what deleting it would do."""

    tree: Worktree
    state: State
    around: Around
    pulls: tuple[Pull, ...] | str  # of its branch. Or why GitHub can't say.
    kind: str
    pull: Pull | None = None  # the one that matters
    commits: int = 0  # that main hasn't got
    since: int = 0  # of those, how many came after `pull` was merged
    on_origin: str = ""  # the branch's last commit there, as far as is known
    only_here: int | None = 0  # commits that origin hasn't got either. None if that's not known.
    branch_goes: bool = False
    origin_goes: bool = False  # the branch on GitHub too
    origin_stays: str = ""  # why not, if it's for a pull request that GitHub might close
    keeps: str = ""  # why its branch is kept, if that isn't because of what's in it

    @property
    def loses(self) -> bool:
        """Whether deleting it loses something that no branch keeps."""
        return bool(self.state.files or self.state.env or self.state.loose)


class InUse(AeError):
    """A program is using its folder, so all of it is still there."""


class Changed(AeError):
    """It isn't as the owner saw it. `now` is how it is, for them to look at."""

    def __init__(self, now: Found) -> None:
        super().__init__("It has changed since you looked.", "Look at it again.")
        self.now = now


@dataclass(frozen=True)
class News:
    """How far looking is, and what has just been found."""

    looked: int
    total: int
    waiting: tuple[str, ...]  # the repos that aren't done
    found: Found | None = None
    problem: tuple[str, str] | None = None  # what couldn't be looked at, and why


def look_everywhere(tell: Callable[[News], None]) -> None:
    """Every worktree in the projects folder, each as soon as it's known.

    Each repo and each worktree has a thread of its own, so a slow or broken one doesn't hold up
    the others.
    """
    answers: queue.Queue = queue.Queue()
    under_way: dict[object, str] = {}  # what's being looked at -> its repo
    looked = total = 0

    def begin(step: str, about: object, repo: str, work: Callable[[], object]) -> None:
        under_way[step, about] = repo

        def run() -> None:
            try:
                answer = work()
            except Exception as error:  # nobody would hear of it
                answer = error
            answers.put(((step, about), answer))

        threading.Thread(target=run, daemon=True).start()

    def say(found: Found | None = None, problem: tuple[str, str] | None = None) -> None:
        tell(News(looked, total, tuple(sorted(set(under_way.values()))), found, problem))

    mains, bare = _repos_here()
    for main in mains:
        begin("list", main, main.name, lambda main=main: _worktrees_of(main))
    trees: dict[Path, list[Worktree]] = {}
    for folder in bare:
        say(problem=(folder.name, "its repo has no main folder, so ae can't tidy up there"))
    say()
    until = time.monotonic() + LOOKS_WITHIN
    while under_way:
        try:
            key, answer = answers.get(timeout=max(0.0, until - time.monotonic()))
        except queue.Empty:
            break
        (step, about), repo = key, under_way.pop(key)
        if step == "tree":
            looked += 1
            name = about.folder.name
            if isinstance(answer, Exception):
                say(problem=(name, _in_short(answer, about.folder)))
            else:
                say(found=answer)
        elif isinstance(answer, Exception):
            say(problem=(repo, _in_short(answer, about)))
        elif step == "list":
            trees[about] = answer
            total += len(answer)
            if answer:
                begin("around", about, repo, lambda main=about: _around(main))
            say()
        else:
            for tree in trees[about]:
                begin("tree", tree, repo, lambda tree=tree, around=answer: _look_at(tree, around))
    slow, under_way = under_way, {}
    for (_, about), repo in slow.items():
        name = about.folder.name if isinstance(about, Worktree) else repo
        say(problem=(name, f"no answer within {LOOKS_WITHIN} seconds"))


def delete(
    found: Found, tell: Tell, close_agents: Callable[[], bool], at_work: bool = False
) -> bool:
    """Delete the folder, and its branch if that has nothing main hasn't. Whether the branch went.

    `tell` hears only what didn't go as it should.

    The owner has seen what would be lost. So if anything has changed since, nothing goes. Only
    if they know that an agent is `at_work` there may it have changed more files, or committed
    to a branch that's kept. `close_agents` says whether there were any.
    """
    _as_it_was(found, at_work)
    _still_merged(found)
    closed = close_agents()
    _wait_until_unused(found.tree.folder)
    if closed:  # which can take a while
        _still_merged(found)
    now = _as_it_was(found, at_work)  # an agent can still write or commit as it closes
    # git refuses if there are such files, so without --force it looks for new ones once more.
    said: list[str] = []
    _remove(found.tree, said.append, *(["--force"] if now.files else []))
    if found.branch_goes:
        try:
            theirs = found.on_origin if found.origin_goes else None
            _delete_branch(found.tree.main, now.branch, now.tip, theirs, said.append)
        except AeError as error:  # the folder is gone all the same
            said.append(str(error))
    went = f"Deleted the branch {now.branch}."
    for line in said:
        if line not in (went, f"Removed {found.tree.folder}."):
            tell(line)
    return went in said


# What stands in the way of deleting one, put right. Only for the owner, once they've said yes.

COMMIT, KEEP, LET_GO = "commit", "keep", "let go"

COMMITS_WITHIN = 60  # seconds, as the owner may have to approve a signature

BESIDE = ".from-"  # and the task, in the name of a .env file kept beside the main folder's own

# Files that usually hold secrets, by name, whatever the capitals, and folders of such a name. The
# lead dev can't open them, and ae never commits one.
SECRETS = (
    ".env*", "*.env", "*.env.*", "*.pem", "*.key", "*.p12", "*.pfx", "*.p8", "*.ppk", "*.jks", "*.keystore",
    "*.kdbx", "id_rsa*", "id_dsa*", "id_ecdsa*", "id_ed25519*", "*_rsa", "*_ed25519", ".netrc", "_netrc", ".npmrc",
    ".yarnrc.yml", ".pypirc", ".pgpass", ".htpasswd", ".git-credentials", ".dockercfg",
    "credentials", "credentials.*", "*credential*.json", "*credentials*.csv", "*credentials*.y*ml",
    "secret.*", "secrets.*", "*.secret", "*.secrets", "*secrets*.json", "*secrets*.y*ml",
    "*service-account*.json", "*service_account*.json", "*serviceaccount*.json",
    "*firebase-adminsdk*.json", "client_secret*.json", "client-secret*.json", "*accesskeys*.csv", "rootkey*.csv", "kubeconfig*", "*.tfvars",
    "*.tfvars.json", "*.tfstate*", "*.ovpn", ".vault*", ".my.cnf", ".s3cfg",
)
SECRET_FOLDERS = (".aws", ".ssh", ".gnupg", ".kube", ".docker", ".azure", "secrets", ".secrets")

SHOWN = 60_000  # characters of a diff, for the lead dev


@dataclass(frozen=True)
class Fix:
    """What ae does about what no branch keeps, so that the worktree can go."""

    files: str = ""  # COMMIT or LET_GO, for those that aren't committed
    env: str = ""  # KEEP or LET_GO, for the .env files
    copies: tuple[str, ...] = ()  # .env files that go to the main folder under the same name
    beside: tuple[tuple[str, str], ...] = ()  # and under another, as it has one that differs
    ignored: bool = True  # whether git ignores those other names. If not, they aren't copied.


class NotFixed(AeError):
    """It didn't work. Nothing is lost, and `now` is how it is."""

    def __init__(self, error: Exception, now: Found) -> None:
        super().__init__(str(error), getattr(error, "next_step", ""))
        self.now = now


def holds_secrets(name: str) -> bool:
    """As far as the names of a file and its folders say."""
    parts = name.replace("\\", "/").lower().split("/")
    if any(folder in SECRET_FOLDERS for folder in parts[:-1]):
        return True
    return any(fnmatch.fnmatchcase(part, one) for part in parts for one in SECRETS)


def fix_for(found: Found, files: str, env: str) -> Fix | None:
    """The fix that's meant, if ae can do it and nothing would then be in the way."""
    state, tree = found.state, found.tree
    if state.stays or state.loose or not found.loses:
        return None
    if state.files and not (files == LET_GO or files == COMMIT and not why_not_commit(found)):
        return None
    if state.env and not (env == LET_GO or env == KEEP and not why_not_keep(found)):
        return None
    if cannot_compare(found):  # so nobody can say that it isn't needed
        return None
    copies, beside = [], []
    for file in state.env if env == KEEP else ():
        if file.how.startswith("not in"):
            copies.append(file.name)
        else:
            beside.append((file.name, _name_beside(tree, file.name, state.branch)))
    return Fix(files if state.files else "", env if state.env else "", tuple(copies),
               tuple(beside), all(_is_ignored(tree.main, other) for _, other in beside))


def why_not_commit(found: Found) -> str:
    """Why ae won't commit what's there. Empty if it can."""
    state = found.state
    if not state.branch:
        return "no branch is checked out there"
    if found.keeps == START_FROM_IT:
        return f"others start from {state.branch}"
    if state.branch in found.around.twice:  # and would seem to have undone it
        return f"another worktree has {state.branch} too"
    own, _ = _git_folders(found.tree.folder) or (None, None)
    under_way = ("MERGE_HEAD", "CHERRY_PICK_HEAD", "REVERT_HEAD", "rebase-merge", "rebase-apply")
    if own is None or any((own / name).exists() for name in under_way):
        return "a merge or rebase isn't finished there"
    if any(file.how == "in conflict" for file in state.files):
        return "some are in conflict"
    secret = next(
        (one.name for one in state.files if one.how != "deleted" and holds_secrets(one.name)), "")
    return f"{secret} may hold secrets, and those don't belong in a commit" if secret else ""


def why_not_keep(found: Found) -> str:
    """Why ae can't keep its .env files in the main folder. Empty if it can."""
    for file in found.state.env:
        if not file.how.startswith(("not in", "differs")):
            return f"{file.name} is {file.how}"
    missing = folders_missing(found)
    return f"{found.tree.main.name} has no folder {missing[0]}" if missing else ""


def folders_missing(found: Found) -> list[str]:
    """Those that the main folder would need before its .env files can be copied there, without
    what's in them."""
    missing = set()
    for file in found.state.env:
        parts = file.name.split("/")[:-1] if file.how.startswith("not in") else []
        places = ("/".join(parts[:deep]) for deep in range(1, len(parts) + 1))
        missing.add(next((one for one in places if not (found.tree.main / one).is_dir()), ""))
    return sorted(missing - {""})


def cannot_compare(found: Found) -> bool:
    """Whether ae can't tell if one of its .env files is the same as the main folder's."""
    return any(file.how.startswith("can't") for file in found.state.env)


def put_right(found: Found, fix: Fix) -> Found:
    """Do what the owner accepted, and give how the worktree is now.

    Nothing is overwritten, deleted or pushed. What may go with the folder stays until then.
    """
    _as_it_was(found, at_work=False)
    try:
        for name, other in (*((name, name) for name in fix.copies), *fix.beside):
            _keep_env_file(found.tree, name, other)
        if fix.files == COMMIT:
            _commit_all(found)
    except (AeError, OSError) as error:
        raise NotFixed(error, look_again(found)) from error
    return look_again(found)


def is_put_right(found: Found, fix: Fix, now: Found) -> bool:
    """Whether nothing is in the way after a fix but what was let go: exactly that, as it was."""
    files = found.state.files if fix.files == LET_GO else ()
    env = found.state.env if fix.env == LET_GO else ()
    left = now.state
    return (left.files, left.env, left.loose, left.stays) == (files, env, 0, "")


def look_again(found: Found) -> Found:
    return _look_at(found.tree, found.around)


def _keep_env_file(tree: Worktree, name: str, other: str) -> None:
    """Copy it to the main folder, but never over anything, nor where git would commit it."""
    source, target, where = tree.folder / name, tree.main / other, tree.main.name
    if not target.parent.is_dir():
        raise AeError(f"{where} has no folder for it.")
    if not _is_ignored(tree.main, other):
        raise AeError(f"git doesn't ignore {other} in {where}, so it could end up in a commit.")
    what = source.read_bytes()
    try:
        # Only if nothing has that name, a link to nowhere included. And only for the owner to read.
        only_new = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0)
        handle = os.open(target, only_new, 0o600)
    except FileExistsError as error:
        raise AeError(f"{where} has a file called {other} now.") from error
    except PermissionError as error:
        raise AeError(f"{where}'s folder can't be written to.") from error
    try:
        with os.fdopen(handle, "wb") as file:
            file.write(what)
        shutil.copymode(source, target)
    except BaseException:
        with suppress(OSError):
            target.unlink()  # or half of it would look like all of it
        raise


def _is_ignored(folder: Path, name: str) -> bool:
    return not _ask(folder, "check-ignore", "--quiet", "--", name).returncode


def _name_beside(tree: Worktree, name: str, branch: str) -> str:
    task = re.sub(r"[^\w.-]", "-", _folder_name(branch) or tree.folder.name)
    names = (f"{name}{BESIDE}{task}{'' if number == 1 else f'-{number}'}" for number in count(1))
    return next(one for one in names if not os.path.lexists(tree.main / one))


def _is_kept_beside(tree: Worktree, name: str, known: dict[Path, list[str]]) -> bool:
    """Whether the main folder has the same file under the name that `_name_beside` gives.

    `known` has the names of that kind in each folder, so that it's listed only once.
    """
    folder, last = (tree.main / name).parent, name.split("/")[-1]
    if folder not in known:
        known[folder] = []
        with suppress(OSError):
            known[folder] = [one for one in os.listdir(folder) if BESIDE in one]
    start = os.path.normcase(f"{last}{BESIDE}")
    return any(not _why_not_same(tree.folder / name, folder / other, tree)
               for other in known[folder] if os.path.normcase(other).startswith(start))


def must_know_who(found: Found) -> None:
    """Raise `NoName` if git has no name to sign a commit with there."""
    _must_know_who(found.tree.folder)


def _commit_all(found: Found) -> None:
    """All that isn't committed, to its own branch. Nothing is pushed.

    Without the repo's hooks, as one could push, or refuse what isn't finished.
    """
    twice = _in_two_places(found.tree.main)  # another may have been made since
    why = why_not_commit(replace(found, around=replace(found.around, twice=twice)))
    if why:
        raise AeError(f"Not committed, as {why}.")
    folder, (own, _, _) = found.tree.folder, _where_it_is(found.tree)
    _must_know_who(folder)
    no_hooks = _without_hooks(folder)
    index, expected = own / "index", set(_names_changed(folder, no_hooks))
    before = index.read_bytes() if index.exists() else None
    tip = _ask(folder, "rev-parse", "HEAD").stdout
    try:
        added = _ask(folder, *no_hooks, "add", "--all")
        if added.returncode:
            raise AeError(_why(added))
        now = _names_changed(folder, no_hooks)
        if set(now) - expected:
            raise AeError("It changed meanwhile.", "Look at it again.")
        if any(code[0] != "D" and holds_secrets(name) for name, code in now.items()):
            raise AeError("One of them may hold secrets, and those don't belong in a commit.")
        if not now:  # only line endings were different
            return
        many = len(found.state.files)
        words = "Keep a file that wasn't committed"
        if many > 1:
            words = f"Keep {many} files that weren't committed"
        done = _ask(folder, *no_hooks, "commit", "--quiet", "--no-verify", "-m", words,
                    timeout=COMMITS_WITHIN)
        if done.returncode:
            raise AeError(_why(done))
    except BaseException:
        # What was staged, and what wasn't. Unless the commit was made all the same.
        if before is not None and _ask(folder, "rev-parse", "HEAD").stdout == tip:
            index.write_bytes(before)
        raise


def _without_hooks(folder: Path) -> tuple[str, ...]:
    """What to give git so that it runs no hook: none from a folder, nor from its settings, which
    can have some since git 2.54.

    An agent that was there may have left some. So the folder is one where nobody can put any.
    """
    off = ["-c", "core.hooksPath=/dev/null"]  # git knows it on Windows too
    done = _ask(folder, "config", "-z", "--name-only", "--get-regexp", r"^hook\.")
    if done.returncode not in (0, 1):  # 1 is none
        raise AeError(f"Can't tell which hooks git has. {_why(done)}")
    keys = [key.split(".", 1)[1].rpartition(".") for key in done.stdout.split("\0") if key]
    for name in sorted({name for name, dot, _ in keys if dot}):  # a hook's own can be empty
        # git takes a setting's name to end at the =. The other is for what isn't UTF-8.
        if "=" in name or "\ufffd" in name:
            raise AeError(f"ae can't switch off git's hook {name}, and it might push.")
        off += ["-c", f"hook.{name}.enabled=false"]
    return tuple(off)


def _names_changed(folder: Path, no_hooks: tuple[str, ...]) -> dict[str, str]:
    """Each file that isn't as in the last commit, and git's two letters for how.

    This too can run a hook, as git saves what it finds out about the files.
    """
    done = _ask(folder, *no_hooks, "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames",
                "--ignore-submodules=none")
    if done.returncode:
        raise AeError(f"git status failed in {folder}. {_why(done)}")
    return {part[3:]: part[:2] for part in done.stdout.split("\0") if part}


def describe(found: Found) -> str:
    """What git says about a worktree, for an agent that can't ask git. Never from a file that
    usually holds secrets."""
    folder, base, tip = found.tree.folder, found.around.base, found.state.tip
    spared = [f":(exclude,glob,icase)**/{one}" for one in SECRETS]
    spared += [f":(exclude,glob,icase)**/{one}/**" for one in (*SECRETS, *SECRET_FOLDERS)]
    diff = ("diff", "--no-color", "--no-ext-diff", "--no-textconv", "--no-renames")
    log = ("log", "--no-color", "--no-show-signature", "--format=%h %cs %s")

    def said(*args: str) -> str:
        with suppress(AeError):
            done = _ask(folder, *args, timeout=ANSWERS_WITHIN)
            if not done.returncode:
                shown = done.stdout.strip("\n")
                more = "\n(There is more.)" if len(shown) > SHOWN else ""
                return f"{shown[:SHOWN]}{more}" or "(none)"
        return "(git couldn't say)"

    parts = []
    if base:
        parts += [
            ("Its commits that main hasn't got", said(*log, "-n", "50", f"{base.main_ref}..{tip}", "--")),
            ("The latest commits on main", said(*log, "-n", "80", base.main_ref, "--")),
            ("What its commits change", said(*diff, f"{base.main_ref}...{tip}", "--", ".", *spared)),
        ]
    if found.state.files:
        parts.append(("What isn't committed, but for new files",
                      said(*diff, "HEAD", "--", ".", *spared)))
    return "\n\n".join(f"## {title}\n{text}" for title, text in parts)


def settings_that_differ(tree: Worktree, name: str) -> list[str]:
    """The names of those in a .env file that the main checkout's has otherwise. Never a value.

    Only names in capitals, as part of a long key could look like any other. "" is for the rest.
    Nothing for a file of another name in a .env folder: a line of a key can look like a setting.
    """
    if not _is_called_env(name.split("/")[-1]):
        return []
    try:
        ours, theirs = (_env_settings(folder / name) for folder in (tree.folder, tree.main))
    except OSError:
        return []
    return sorted(one for one in {*ours, *theirs} if ours.get(one) != theirs.get(one))


def _env_settings(file: Path) -> dict[str, str]:
    found, name, quote = {"": ""}, "", ""
    for line in file.read_text(encoding="utf-8", errors="replace").splitlines():
        if quote:  # it goes on until the quote is closed
            found[name] += f"\n{line}"
            quote = "" if quote in line else quote
            continue
        setting = SETTING.fullmatch(line.strip())
        if setting:
            name, value = setting[1], setting[2].strip()
            found[name] = value
            if value[:1] in ("'", '"') and value[0] not in value[1:]:
                quote = value[0]
        elif line.strip() and not line.strip().startswith("#"):
            found[""] += f"{line.strip()}\n"
    return found


def _repos_here() -> tuple[list[Path], list[Path]]:
    """The main checkout of every repo that may have worktrees in the projects folder.

    And those worktrees whose repo has no main checkout.
    """
    top, mains, bare = load_settings().projects_path, {}, []
    for folder in _checkouts_in(top, os.listdir(top), DEEP) if top.is_dir() else ():
        with suppress(OSError, AeError):
            if (folder / ".git").is_dir():
                kept = folder / ".git" / "worktrees"
                if kept.is_dir() and any(kept.iterdir()):
                    mains.setdefault(folder.resolve(), folder)
                continue
            if _says_it_belongs_to(folder) in mains:
                continue  # git lists all of that repo's, so it needn't be asked about this one
            main = main_of(folder)  # which may be somewhere else
            if main and _is_main_checkout(main):
                mains.setdefault(main.resolve(), main)
            elif identity(folder):
                bare.append(folder)
    return list(mains.values()), bare


def _says_it_belongs_to(folder: Path) -> Path | None:
    """The main checkout in a worktree's own file: "gitdir: <main>/.git/worktrees/<name>"."""
    with suppress(OSError, ValueError, RuntimeError):  # it can hold anything
        says = (folder / ".git").read_text(encoding="utf-8", errors="replace").strip()
        places = Path(folder, says[len("gitdir: ") :]).parents
        if len(places) > 2 and (places[1].name, places[0].name) == (".git", "worktrees"):
            return places[2].resolve()
    return None


def _checkouts_in(top: Path, names: list[str], deep: int) -> Iterable[Path]:
    """Every checkout in a folder and in the ordinary folders there, without asking git."""
    for name in sorted(names):
        folder, inside = top / name, []
        with suppress(OSError):  # one that this laptop won't open
            if (folder / ".git").exists():
                yield folder
            elif deep and folder.is_dir() and not folder.is_symlink():
                if not name.startswith(".") and name not in _installed():
                    inside = os.listdir(folder)
        if inside:
            yield from _checkouts_in(folder, inside, deep - 1)


def _worktrees_of(main: Path) -> list[Worktree]:
    """Those in the projects folder, however deep, whose folder is still there."""
    top, found = load_settings().projects_path, []
    for line in _git(main, "worktree", "list", "--porcelain").splitlines():
        folder = Path(line[len("worktree ") :])
        if not line.startswith("worktree ") or not folder.is_dir():
            continue
        if os.path.samefile(folder, main):
            continue
        if any(os.path.samefile(place, top) for place in folder.parents):
            found.append(Worktree(main.name, folder.name, main, folder))
    return found


def _around(main: Path) -> Around:
    return replace(_compared_with(main), twice=_in_two_places(main))


def _in_two_places(main: Path) -> frozenset[str]:
    """git won't delete a branch that another folder still has."""
    listed = _git(main, "worktree", "list", "--porcelain").splitlines()
    start = "branch refs/heads/"
    found = [line[len(start) :] for line in listed if line.startswith(start)]
    return frozenset(one for one in found if found.count(one) > 1)


def _compared_with(main: Path) -> Around:
    """Only reads, also from origin: of what's there, it brings in no more than the main branch."""
    remotes = bool(_git(main, "remote"))
    # Settings go by the name of a folder in the projects folder. If they can't be read, the
    # work may have to stay here, so then nobody is asked, and nothing is pushed.
    top = load_settings().projects_path
    if top.is_dir() and os.path.samefile(main.parent, top):
        try:
            base = _on_this_laptop(Worktree(main.name, "", main, main))
        except AeError as error:
            return Around(None, False, remotes, why=str(error))
        if base:
            return Around(replace(base, branches=_known_on_origin(main)), True, remotes, kept=True)
    if _ask(main, "remote", "get-url", "origin").returncode:
        name = _likely_main(_branches(main))
        if not name:
            why = "ae can't tell which branch is the main one."
            return Around(None, True, remotes, why=why)
        return Around(Base(name, f"refs/heads/{name}", {}, local=True), True, remotes)
    try:
        return Around(_origin_now(main), True, True)
    except AeError as error:
        known, head = _known_on_origin(main), _on_origin("HEAD")
        name = _ask(main, "symbolic-ref", "--quiet", head).stdout.strip()[len(_on_origin("")) :]
        name = name if name in known else _likely_main(known)
        base = Base(name, _on_origin(name), known) if name else None
        return Around(base, False, True, why=str(error))


def _likely_main(branches: Iterable[str]) -> str:
    return next((name for name in ("main", "master", "trunk") if name in branches), "")


def _origin_now(main: Path) -> Base:
    default, branches = _ask_origin(main, ANSWERS_WITHIN)
    ref = _on_origin(default)
    if _ask(main, "rev-parse", "--verify", "--quiet", ref).stdout.strip() != branches[default]:
        quietly = ("--quiet", "--no-tags", "--no-prune", "--no-recurse-submodules")
        into = f"+refs/heads/{default}:{ref}"
        _git(main, "fetch", *quietly, "origin", into, timeout=FETCHES_WITHIN)
    return Base(default, ref, branches)


def _known_on_origin(main: Path) -> dict[str, str]:
    """The branches on origin and their last commits, as git here last heard."""
    listed = _git(main, "for-each-ref", "--format=%(refname) %(objectname)", _on_origin(""))
    found = dict(line[len(_on_origin("")) :].rsplit(" ", 1) for line in listed.splitlines())
    found.pop("HEAD", None)
    return found


def _look_at(tree: Worktree, around: Around) -> Found:
    state = _state(tree, around)
    pulls: tuple[Pull, ...] | str = ()
    if around.base is None:
        pulls = around.why
    elif around.only_here:
        pulls = "GitHub isn't asked about it."
    elif state.branch and not around.base.local:
        with AT_ONCE:
            pulls = _pulls_of(tree.main, state.branch)
    found = _judge(tree, state, around, pulls)
    if not found.origin_goes:
        return found
    with AT_ONCE:
        stays = _is_gone_into(tree.main, state.branch)
    return replace(found, origin_goes=not stays, origin_stays=stays)


def _is_gone_into(main: Path, branch: str) -> str:
    """The open pull request that goes into a branch, if there is one, as a reason to keep it."""
    asked = ("--base", branch, "--state", "open", "--limit", "1", "--json", "number")
    with suppress(AeError, ValueError, TypeError, KeyError):
        done = process.run(["gh", "pr", "list", *asked], cwd=main, timeout=ANSWERS_WITHIN)
        if not done.returncode:
            return "".join(f"#{one['number']} goes into it" for one in json.loads(done.stdout)[:1])
    return "gh can't answer"


def _pulls_of(main: Path, branch: str) -> tuple[Pull, ...] | str:
    """Every pull request from a branch, the newest first. Or why GitHub can't say."""
    wanted = "number,headRefOid,baseRefName,state,isDraft,reviewDecision,isCrossRepository"
    asked = ("--head", branch, "--state", "all", "--limit", "100", "--json", wanted)
    try:
        done = process.run(["gh", "pr", "list", *asked], cwd=main, timeout=ANSWERS_WITHIN)
        if done.returncode:
            return _why(done) or "gh failed."
        return tuple(
            Pull(one["number"], one["headRefOid"], one["baseRefName"], one["state"],
                 one["isDraft"], one["reviewDecision"] or "", one["isCrossRepository"])
            for one in json.loads(done.stdout)
        )
    except AeError as error:
        return str(error)
    except (ValueError, TypeError, KeyError):
        return "gh gave an answer ae doesn't understand."


def _state(tree: Worktree, around: Around) -> State:
    # First, as it can take a while: a commit made meanwhile has to be seen below.
    overlooked = None
    if tree.folder.is_dir():
        try:
            _nothing_git_overlooks(tree.folder)
        except AeError as error:
            overlooked = error
    own, branch, tip = _where_it_is(tree)
    stays = ""
    try:
        _not_in_it_or_locked(tree, own)
        if overlooked:
            raise overlooked
        _nothing_set_aside(tree, own)
    except AeError as error:
        stays = f"{error} {error.next_step}".strip()
    files = _not_committed(tree.folder)
    beside: dict[Path, list[str]] = {}
    env = tuple(
        Unsaved(name, why, _env_mark(tree.folder / name), _env_mark(tree.main / name))
        for name, why in _env_files_only_here(tree)
        if not _is_kept_beside(tree, name, beside)
    )
    loose = 0
    if not branch:
        kept = ["--branches", *([around.base.main_ref] if around.base else [])]
        loose = int(_git(tree.folder, "rev-list", "--count", tip, "--not", *kept))
    times = [one.mark[1] / 1e9 for one in files]
    for name in ("HEAD", "logs/HEAD"):
        with suppress(OSError):
            times.append((own / name).stat().st_mtime)
    changed = max(times, default=0.0)
    return State(_made_at(own), branch, tip, files, env, loose, stays, changed)


def _where_it_is(tree: Worktree) -> tuple[Path, str, str]:
    """Where git keeps its things, its branch and its last commit. Refuse if it isn't the repo's.

    All in one question, as starting git is slow on Windows and this is asked for every worktree.
    """
    folder, wanted = tree.folder, ("--show-toplevel", "--git-dir", "--git-common-dir")
    if folder.is_dir():
        sure = ("-c", "core.warnAmbiguousRefs=false")  # also if a branch is called HEAD
        asked = _ask(folder, *sure, "rev-parse", *wanted, "HEAD", "--symbolic-full-name", "HEAD")
        lines = asked.stdout.strip("\r\n").split("\n")  # a name may have other line separators
        if asked.returncode and _is_ours(tree):  # nothing is committed there yet, or it's broken
            raise AeError(f"git rev-parse failed in {folder}. {_why(asked)}")
        if not asked.returncode and len(lines) == 5:
            top, own, shared = ((folder / line).resolve() for line in lines[:3])
            with suppress(OSError):
                ours = os.path.samefile(shared, tree.main / ".git")
                if ours and os.path.samefile(top, folder) and not os.path.samefile(own, shared):
                    ref, heads = lines[4], "refs/heads/"
                    return own, ref[len(heads) :] if ref.startswith(heads) else "", lines[3]
    raise AeError(f"{folder} isn't a worktree of {tree.project} any more.")


def _nothing_set_aside(tree: Worktree, own: Path) -> None:
    """Refuse if git keeps changes for the end of a rebase or merge. No status or stash has them."""
    names = ("rebase-merge/autostash", "rebase-apply/autostash", "MERGE_AUTOSTASH")
    kept = any((own / name).exists() for name in names)
    if not kept and (own / "reftable").exists():  # then only git can read it
        ref = _ask(tree.folder, "rev-parse", "--verify", "--quiet", "MERGE_AUTOSTASH")
        kept = not ref.returncode
    if kept:
        raise AeError(
            f"{tree.folder.name} has changes that git set aside for a rebase or merge.",
            "Finish that or abort it there first.",
        )


def _not_committed(folder: Path) -> tuple[Unsaved, ...]:
    # Without its lock, which an agent at work there may need. And said outright, because the
    # owner's git settings may hide some.
    done = _ask(
        folder, "--no-optional-locks", "status", "--porcelain", "-z", "--untracked-files=all",
        "--ignore-submodules=none",
    )
    if done.returncode:
        raise AeError(f"git status failed in {folder}. {_why(done)}")
    found, parts = [], iter(done.stdout.split("\0"))
    for part in parts:
        code, name = part[:2], part[3:]
        if not name:
            continue
        if "R" in code or "C" in code:
            next(parts, None)  # what it was called
        if "U" in code or code in ("AA", "DD"):
            how = "in conflict"
        elif "D" in code:
            how = "deleted"
        elif code == "??" or "A" in code:
            how = "new"
        else:
            how = "renamed" if "R" in code else "changed"
        found.append(Unsaved(name, how, _mark(folder / name)))
    return tuple(found)


def _mark(file: Path) -> tuple[int, int]:
    with suppress(OSError):
        seen = file.lstat()
        return seen.st_size, seen.st_mtime_ns
    return 0, 0


def _env_mark(file: Path) -> tuple[int, ...]:
    """Of the file itself if it's a link. And stricter, as another can be put there with its time."""
    with suppress(OSError):
        seen = file.stat()
        return seen.st_size, seen.st_mtime_ns, seen.st_ctime_ns
    return ()


def _judge(
    tree: Worktree, state: State, around: Around, pulls: tuple[Pull, ...] | str
) -> Found:
    """Whether it's merged, never on a guess, and so what deleting it would do."""
    base, branch, tip, main = around.base, state.branch, state.tip, tree.main
    known = () if isinstance(pulls, str) else pulls
    theirs = base.branches.get(branch, "") if base and branch else ""
    commits = int(_git(main, "rev-list", "--count", tip, f"^{base.main_ref}")) if base else 0
    only_here: int | None = commits
    if commits and tip in base.branches.values():
        only_here = 0
    elif commits and base.branches:
        # Under any name. Those that this laptop hasn't got are passed over.
        there = "\n".join([tip, f"^{base.main_ref}", *(f"^{one}" for one in base.branches.values())])
        asked = ["git", "rev-list", "--count", "--ignore-missing", "--stdin"]
        counted = process.run(asked, cwd=main, text=f"{there}\n")
        if counted.returncode:
            raise AeError(f"git rev-list failed in {main}. {_why(counted)}")
        only_here = int(counted.stdout)
    if only_here and theirs and _ask(main, "cat-file", "-e", f"{theirs}^{{commit}}").returncode:
        only_here = None  # someone went on from it, or did it over

    into_main = [one for one in known if base and one.state == "MERGED" and one.into == base.main]
    # A squash counts only if this very commit was merged. What came after it is on main nowhere.
    pull = next((one for one in into_main if one.tip == tip), None)
    since = 0
    if pull or base and not commits:
        done = pull or _was_worked_on(main, branch, tip, base.main_ref)
        kind = MERGED if done else EMPTY
    else:
        pull = next((one for one in known if one.state == "OPEN" and not one.from_fork), None)
        kind = OPEN if pull else UNSURE if isinstance(pulls, str) else UNMERGED
        if not pull and into_main:
            pull = into_main[0]
            if _contains(main, tip, pull.tip):
                since = int(_git(main, "rev-list", "--count", f"{pull.tip}..{tip}"))
    if kind == EMPTY and state.files:
        kind = UNMERGED  # something was begun

    keeps = _why_keep(tree, branch, base)
    if not keeps and branch in around.twice:
        keeps = "another folder has it too"
    branch_goes = bool(branch) and kind in (MERGED, EMPTY) and not keeps
    # Those from a fork too, as origin may be the owner's own.
    still_open = next((one.number for one in known if one.state == "OPEN"), 0)
    origin_stays = f"#{still_open} is open" if still_open else ""
    if isinstance(pulls, str) and around.answered and base and not base.local:
        origin_stays = "gh can't answer"
    origin_goes = bool(
        branch_goes and kind == MERGED and not origin_stays
        and theirs and around.answered and not base.local
        and (theirs in (tip, pull and pull.tip) or _contains(main, tip, theirs)
             or _contains(main, base.main_ref, theirs))
    )
    return Found(tree, state, around, pulls, kind, pull, commits, since, theirs, only_here,
                 branch_goes, origin_goes, origin_stays, keeps)


def _why_keep(tree: Worktree, branch: str, base: Base | None) -> str:
    """Why a branch stays, whatever is merged. Empty if it needn't."""
    if not branch:
        return ""
    if SHARED.fullmatch(branch) or base and branch.casefold() == base.main.casefold():
        return START_FROM_IT
    task = tree.folder.name[len(tree.project) + 1 :]
    if tree.folder.name.startswith(f"{tree.project}-") and not _same_folder(branch, task):
        # Not renamed but switched, perhaps to one that others share.
        if any(_same_folder(other, task) for other in _branches(tree.main)):
            return "it isn't this task's"
    return ""


def _was_worked_on(main: Path, branch: str, tip: str, main_ref: str) -> bool:
    """For a commit that's on main: whether it got there from this branch, as far as git knows.

    If not, someone may have just begun.
    """
    if branch:
        log = _ask(main, "reflog", "show", "--format=%H %gs", f"refs/heads/{branch}").stdout
        made = re.findall(r"^(\w+) (?:commit|cherry-pick|revert|am)\b", log, re.MULTILINE)
        # Or remade, unless it was only brought up to date.
        remade = re.findall(r"^(\w+) .*\brebase\b.* onto (\w+)$", log, re.MULTILINE)
        made += [new for new, onto in remade if new != onto]
        # Not those that were taken back since, to start over.
        if tip in made or any(_contains(main, tip, one) for one in made[:50]):
            return True
    # One that main itself was at is where a branch starts. Any other was merged into it.
    line = _git(main, "rev-list", "--first-parent", main_ref, "--not", f"{tip}^@")
    return tip not in line.split()


def _as_it_was(found: Found, at_work: bool) -> State:
    now, then = _state(found.tree, found.around), found.state
    if now != then:
        same = replace(now, files=then.files) if at_work else now
        if at_work and then.branch and not found.branch_goes:
            same = replace(same, tip=then.tip)
        if same != then:
            raise Changed(_look_at(found.tree, found.around))
    if now.stays:
        raise AeError(now.stays)
    return now


def _still_merged(found: Found) -> None:
    """Refuse if its branch was to go, and main has lost its work since, or it may not be pushed.

    So the settings, git and GitHub are all asked again.
    """
    if not found.branch_goes:
        return
    now = _look_at(found.tree, _around(found.tree.main))
    if (now.kind, now.branch_goes, now.origin_goes) != (found.kind, True, found.origin_goes):
        raise Changed(now)
    if found.origin_goes and now.on_origin != found.on_origin:
        raise Changed(now)


def _in_short(error: Exception, folder: Path) -> str:
    """Without the folder at its start, as that's beside it."""
    said = str(error) if isinstance(error, (AeError, OSError)) else f"Something went wrong: {error}"
    return said.replace(f"{folder} ", "").replace(f" in {folder}", "")


def _nothing_left_over(tree: Worktree) -> tuple[str, str]:
    """The branch and its last commit, once nothing outside it could be lost."""
    own, _ = _git_folders(tree.folder) or (None, None)
    if own is None:
        raise AeError(f"{tree.folder} isn't a worktree any more.")
    _not_in_it_or_locked(tree, own)
    # Said outright, because the owner's git settings may hide untracked files.
    changes = _git(
        tree.folder, *_without_hooks(tree.folder), "status", "--porcelain", "--untracked-files=normal",
        "--ignore-submodules=none",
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


def _not_in_it_or_locked(tree: Worktree, own: Path) -> None:
    here = Path.cwd()
    if any(os.path.samefile(tree.folder, place) for place in (here, *here.parents)):
        raise AeError(f"Can't remove {tree.folder} from in it.", f"Run this in {tree.main}.")
    lock = own / "locked"
    if lock.exists():
        reason = lock.read_text(encoding="utf-8", errors="replace").strip()
        raise AeError(f"{tree.folder} is locked. {reason}".strip(), "Unlock it with `git worktree unlock`.")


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
    """Refuse for an ignored .env file that isn't the same in the main checkout."""
    lost = [f"{name} ({why})" for name, why in _env_files_only_here(tree)]
    if lost:
        more = [f"and {len(lost) - 10} more"] if len(lost) > 10 else []
        raise AeError(
            f"{tree.folder} has files that would be lost: {', '.join([*lost[:10], *more])}.",
            f"The owner decides: copy what's needed to {tree.main}, or delete it here. "
            "An agent asks them first, and gives only the file's name, not what's in it.",
        )


def _env_files_only_here(tree: Worktree) -> list[tuple[str, str]]:
    """Each ignored .env file that isn't the same in the main checkout, and in what way.

    Also any file in a folder of such a name, such as .envs. Never says what's in one. Other
    ignored files go with the folder.
    """
    ignored = ("ls-files", "-z", "--others", "--ignored", "--exclude-standard")
    called_env = (":(glob,icase)**/.env*", ":(glob,icase)**/.env*/**")
    lost, environments = [], {}
    for name in _git(tree.folder, *ignored, "--", *called_env).split("\0"):
        file = tree.folder / name
        *folders, last = name.split("/")
        if not name or _installed().intersection((*folders, last)):
            continue
        if not _is_called_env(last) and _is_in_environment(tree.folder, folders, environments):
            continue
        if os.path.islink(file) and not os.path.exists(file):  # a link to nothing
            continue
        why = _why_not_same(file, tree.main / name, tree)
        if why:
            lost.append((name, why))
    return lost


def _is_called_env(name: str) -> bool:
    return name.lower().startswith(".env")


def _is_in_environment(top: Path, folders: list[str], known: dict[Path, bool]) -> bool:
    """Whether it came with a Python environment that is called .env itself, or is in such a folder.

    One has thousands of files, so what's `known` of a folder isn't looked up again.
    """
    place, in_env = top, False
    for folder in folders:
        place, in_env = place / folder, in_env or _is_called_env(folder)
        if not in_env:
            continue
        if place not in known:
            known[place] = any(os.path.exists(place / one) for one in ("pyvenv.cfg", "conda-meta"))
        if known[place]:
            return True
    return False


def _why_not_same(file: Path, kept: Path, tree: Worktree) -> str:
    where = tree.main.name
    try:
        if file.is_dir():  # git names a folder only if it's a link
            return "" if _is_same_link(file, kept, tree) else "a link to a folder"
        try:
            is_file = stat.S_ISREG(kept.stat().st_mode)
        except (FileNotFoundError, NotADirectoryError):
            is_file = False
        if not is_file:
            return f"not in {where}"
        if any(os.path.samefile(tree.folder, place) for place in kept.resolve().parents):
            return f"only a link to it in {where}"
        # Windows editors may change line endings and nothing else.
        ours, theirs = (path.read_bytes().replace(b"\r\n", b"\n") for path in (file, kept))
    except OSError:
        return f"can't be compared with the one in {where}"
    return "" if ours == theirs else f"differs from the one in {where}"


def _is_same_link(file: Path, kept: Path, tree: Worktree) -> bool:
    """Whether a link to a folder can go: the main checkout has it too, and what it leads to stays
    or is looked at by itself."""
    if _is_called_env(file.name) or not (file.is_symlink() and kept.is_symlink() and kept.is_dir()):
        return False
    if os.readlink(file) != os.readlink(kept):
        return False
    top, target = tree.folder.resolve(), file.resolve()
    if top not in (target, *target.parents):
        return True
    return any(_is_called_env(part) for part in target.relative_to(top).parts)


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


def _remove(tree: Worktree, tell: Tell, *how: str) -> None:
    own, _ = _git_folders(tree.folder) or (None, None)
    # git looks for changes once more itself, so it too must be told to see them all.
    show_all = (*_without_hooks(tree.folder), "-c", "status.showUntrackedFiles=normal")
    removed = _ask(tree.main, *show_all, "worktree", "remove", *how, str(tree.folder))
    if own is not None and own.exists():
        raise AeError(f"git wouldn't remove {tree.folder}. {_why(removed)}")
    if tree.folder.exists():
        tell(f"Couldn't delete all of {tree.folder}. Git is done with it: delete what's left by hand.")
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
        raise InUse(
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
        return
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
    return _free_name(main, wanted, [*_branches(main), *base_of(project).branches], is_taken)


def _free_name(
    main: Path, wanted: str, branches: list[str], is_taken: Callable[[str], bool] = lambda name: False
) -> str:
    listed = _git(main, "worktree", "list", "--porcelain").splitlines()
    folders = {Path(line[9:]).name.casefold() for line in listed if line[:9] == "worktree "}

    def is_free(name: str) -> bool:
        folder = main.with_name(folder_for(main.name, name))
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


COPY_FOR = "ae-task"  # in the git folder of a reviewer's own copy, see `ae.service.copies`: which work it's for


def main_checkouts() -> list[Path]:
    """Every repo in the projects folder, without asking git, as there may be many."""
    folder, found = load_settings().projects_path, []
    names = sorted(os.listdir(folder)) if folder.is_dir() else []
    for name in names:
        with suppress(OSError):  # one that this laptop won't open
            # In a worktree, .git is a file.
            git = folder / name / ".git"
            if (git / "HEAD").is_file() and not (git / COPY_FOR).exists():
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
    return "" if own is None or own == shared else _made_at(own)


def _made_at(own: Path) -> str:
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
    known = _read_git_folders(folder)
    if known:
        return known
    asked = _ask(folder, "rev-parse", "--show-toplevel", "--git-dir", "--git-common-dir")
    if asked.returncode:
        return None
    top, own, shared = ((folder / line).resolve() for line in asked.stdout.splitlines())
    return (own, shared) if os.path.samefile(top, folder) else None


def _read_git_folders(folder: Path) -> tuple[Path, Path] | None:
    """The same from git's own files, as starting git is slow on Windows. None if anything is unusual: then git says.

    A trial (#176). Not reviewed: git's own checks, such as whose folder it is, don't happen here.
    """
    if any(name in os.environ for name in ("GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE")):
        return None
    dot = folder / ".git"
    try:
        if dot.is_symlink():
            return None
        if dot.is_dir():
            own = shared = dot
        else:
            said = dot.read_text(encoding="utf-8")
            if not said.startswith("gitdir: "):
                return None
            own = folder / said[len("gitdir: "):].rstrip("\n")
            shared = own / (own / "commondir").read_text(encoding="utf-8").rstrip("\n")
        if not (own / "HEAD").exists() or not (shared / "objects").is_dir():
            return None
        if "worktree" in (shared / "config").read_text(encoding="utf-8").lower():  # it can say that it's elsewhere
            return None
        return own.resolve(), shared.resolve()
    except (OSError, ValueError):
        return None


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
    default, branches = _ask_origin(main)
    return Base(default, _on_origin(default), branches)


def _ask_origin(main: Path, timeout: float | None = None) -> tuple[str, dict[str, str]]:
    """Its main branch, and each branch with its last commit."""
    default, branches = "", {}
    asked = ("ls-remote", "--symref", "origin", "HEAD", "refs/heads/*")
    for line in _git(main, *asked, timeout=timeout).splitlines():
        value, _, ref = line.partition("\t")
        if value.startswith("ref: refs/heads/") and ref == "HEAD":
            default = value[len("ref: refs/heads/") :]
        elif ref.startswith("refs/heads/"):
            branches[ref[len("refs/heads/") :]] = value
    if default not in branches:
        raise AeError(f"Can't tell which branch of {main.name} is the main one.")
    return default, branches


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
        if BESIDE in source.name:  # kept from another worktree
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


def _git(folder: Path, *args: str, timeout: float | None = None) -> str:
    done = _ask(folder, *args, timeout=timeout)
    if done.returncode:
        words = [word for before, word in zip(("", *args), args) if "-c" not in (before, word)]
        raise AeError(f"git {words[0]} failed in {folder}. {_why(done)}")
    return done.stdout.strip("\r\n")  # a file's name may begin with a space


def _ask(
    folder: Path | None, *args: str, timeout: float | None = None
) -> subprocess.CompletedProcess[str]:
    return process.run(["git", *args], cwd=folder, timeout=timeout)


def _why(done: subprocess.CompletedProcess[str]) -> str:
    """The end of what a program said, which is where the reason is."""
    return "\n".join((done.stderr.strip() or done.stdout.strip()).splitlines()[-5:])
