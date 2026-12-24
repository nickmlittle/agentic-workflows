"""The questions asked the first time a project is used, and again with `ae setup <project>`.

The answers stay on the laptop and are never written to the repo.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path
from typing import Any, Sequence

import questionary
import typer

from ae import checks, owner, process, tickets, worktrees
from ae.errors import AeError
from ae.settings import ProjectSettings, load_project, save_project

style = questionary.Style(owner.LOOK)
text = partial(questionary.text, style=style)
confirm = partial(questionary.confirm, style=style)
select = partial(questionary.select, style=style)
checkbox = partial(questionary.checkbox, style=style)

ON_GITHUB = re.compile(r"github\.com[:/]([\w-]+/[\w.-]+?)(?:\.git)?/?$", re.ASCII)


def pick(question: str, choices: Sequence[tuple[str, Any]]) -> Any:
    """One of a few, each given as how it reads and what it stands for."""
    options = [questionary.Choice(title, value) for title, value in choices]
    look = {"qmark": "", "pointer": owner.POINTER, "instruction": "(ctrl-c to leave)"}
    return select(question, options, **look).unsafe_ask()


def settings_for(project: str) -> ProjectSettings:
    """The project's settings, asking the owner for them the first time."""
    return load_project(project) or ask(project)


@dataclass(frozen=True)
class Repo:
    """What the owner needs to know to say whether a repo's work may leave the laptop."""

    folder: Path
    shared: bool  # it has an `origin`
    on_github: bool
    empty: bool  # it needs a first commit


def look_at(project: str) -> Repo:
    folder = worktrees.main_checkout(project)
    origin = _git(folder, "remote", "get-url", "origin")
    return Repo(
        folder, bool(origin), bool(ON_GITHUB.search(origin)), worktrees.needs_first_commit(folder)
    )


def suggest(repo: Repo, stays: bool) -> ProjectSettings:
    """What to go by until the owner says otherwise. Without an `origin`, its work can only stay."""
    if stays or not repo.shared:
        return ProjectSettings(local_main=_likely_main(repo.folder))
    return ProjectSettings()


def take_on(project: str, stays: bool) -> ProjectSettings:
    """Save the owner's one answer about a new project, and what goes with it.

    If it was answered before, such as when its lead couldn't be opened then, this one counts.
    """
    repo = look_at(project)
    settings = suggest(repo, stays)
    if not settings.local_main and (stays or not repo.shared):
        # Saved like this, it would say that the work may be pushed.
        raise AeError(
            f"ae can't tell which is the main branch of {project}, so nothing was saved.",
            "Choose Change what's below first, and say which.",
        )
    before = load_project(project)
    if before and bool(before.local_main) == bool(settings.local_main):
        return before
    if before:
        settings = replace(before, local_main=settings.local_main, lead_may_merge_small_fixes=False)
        save_project(project, settings)
        return settings
    if repo.empty:
        worktrees.add_first_commit(repo.folder)
    tickets.choose(project, settings, owner.agree)  # which are files, so it asks nothing
    return settings


def ask(project: str) -> ProjectSettings:
    """Ask everything and save it. Stopping part-way saves nothing.

    What was answered before is filled in.
    """
    owner.must_be_here(
        f"Only the owner can answer the questions about {project}.",
        f"The owner can run `ae setup {project}` in a terminal of their own.",
    )
    folder = worktrees.main_checkout(project)
    before = load_project(project)
    now = before or ProjectSettings()
    how = "Press enter to keep an answer" if before else "Asked once"
    typer.echo(f"\nA few questions about {project}. {how}. Nothing is written to the repo.\n")
    has_gh = checks.has_gh()
    local_main = _choose_where_work_stays(folder, now)
    check = text(
        "Command that checks the work, such as its tests (or leave empty):",
        default=now.check_command,
    )
    copy = confirm("Copy .env files into each new worktree?", default=now.copy_env_files)
    install = confirm("Install dependencies in each new worktree?", default=now.install_dependencies)
    merge = confirm(
        "May the lead merge small fixes without asking you?",
        default=now.lead_may_merge_small_fixes,
    )
    answers = replace(
        now,
        local_main=local_main,
        check_command=check.unsafe_ask().strip(),
        copy_env_files=copy.unsafe_ask(),
        install_dependencies=install.unsafe_ask(),
        # On the laptop the owner approves every merge.
        lead_may_merge_small_fixes=has_gh and not local_main and merge.unsafe_ask(),
    )
    if not has_gh and not local_main:
        typer.echo(f"\nWithout gh: {checks.WITHOUT_GH}.")
    # Last, because choosing where tickets live also saves the rest.
    settings = _choose_tickets(project, folder, answers, has_gh)
    typer.echo(f"Saved. Tickets for {project} are in {settings.tickets_repo or 'files on this laptop'}.")
    typer.echo(f"To change an answer, run `ae setup {project}`.")
    return settings


def _choose_where_work_stays(folder: Path, now: ProjectSettings) -> str:
    """The laptop's own main branch, or nothing when work goes through `origin`."""
    shared = _git(folder, "remote", "get-url", "origin")
    if not shared:
        typer.echo("It has no remote called origin, so for now its work can only stay on this laptop.")
    stays = bool(now.local_main) or not shared
    if not confirm("Keep all work on this laptop, and push nothing?", default=stays).unsafe_ask():
        return ""
    branches = _branches(folder)

    def is_there(name: str) -> bool | str:
        # A new repo has none until its first commit.
        return name.strip() in branches or not branches or "There's no branch called that here."

    main = text(
        "Which branch is the main one here?",
        default=now.local_main if now.local_main in branches else _likely_main(folder),
        validate=is_there,
    )
    return main.unsafe_ask().strip() or _likely_main(folder)


def _likely_main(folder: Path) -> str:
    """A suggestion, from what git remembers of `origin` without contacting it."""
    remembered = _git(folder, "symbolic-ref", "refs/remotes/origin/HEAD")
    branches = _branches(folder)
    for name in (remembered[len("refs/remotes/origin/") :], "main", "master"):
        if name in branches:
            return name
    return _git(folder, "branch", "--show-current")


def _branches(folder: Path) -> list[str]:
    return _git(folder, "for-each-ref", "--format=%(refname:lstrip=2)", "refs/heads").splitlines()


def _choose_tickets(
    project: str, folder: Path, answers: ProjectSettings, has_gh: bool
) -> ProjectSettings:
    while has_gh and _wants_github(answers.tickets == "github"):
        repo = text("Which repo, as owner/name?", default=answers.tickets_repo or _origin(folder))
        settings = replace(answers, tickets="github", tickets_repo=repo.unsafe_ask().strip())
        try:
            if tickets.choose(project, settings, owner.agree):
                return settings
        except AeError as error:
            typer.echo(f"\n{error}")
        typer.echo("GitHub Issues weren't chosen. Nothing is saved yet.\n")
    if has_gh:
        answers = replace(answers, tickets="files", tickets_repo="")
    # Without gh, tickets that are on GitHub stay there: this then says why it can't go on.
    tickets.choose(project, answers, owner.agree)
    return answers


def _wants_github(now: bool) -> bool:
    choices = [
        questionary.Choice("Files on this laptop", False),
        questionary.Choice("GitHub Issues", True),
    ]
    return select("Where should its tickets live?", choices, default=now).unsafe_ask()


def _origin(folder: Path) -> str:
    found = ON_GITHUB.search(_git(folder, "remote", "get-url", "origin"))
    return found[1] if found else ""


def _git(folder: Path, *args: str) -> str:
    """What git says. Empty when it can't, such as for a remote that isn't there."""
    return process.run(["git", *args], folder).stdout.strip()
