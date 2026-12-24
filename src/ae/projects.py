"""The questions asked the first time a project is used.

The answers stay on the laptop and are never written to the repo.
"""

from __future__ import annotations

import re
from functools import partial

import questionary
import typer

from ae import checks, owner, process, tickets
from ae.errors import AeError
from ae.settings import ProjectSettings, load_project, load_settings, project_path

style = questionary.Style(owner.LOOK)
text = partial(questionary.text, style=style)
confirm = partial(questionary.confirm, style=style)
select = partial(questionary.select, style=style)

ON_GITHUB = re.compile(r"github\.com[:/]([\w-]+/[\w.-]+?)(?:\.git)?/?$", re.ASCII)


def settings_for(project: str) -> ProjectSettings:
    """The project's settings, asking the owner for them the first time."""
    return load_project(project) or ask(project)


def ask(project: str) -> ProjectSettings:
    """Ask everything and save it. Stopping part-way saves nothing."""
    owner.must_be_here(
        f"{project} hasn't been set up yet, and only the owner can answer its questions.",
        "The owner can open it with `ae` in a terminal of their own.",
    )
    typer.echo(f"\nA few questions about {project}, asked once. Nothing is written to the repo.\n")
    has_gh = checks.has_gh()
    check = text("Command that checks the work, such as its tests (or leave empty):")
    copy = confirm("Copy .env files into each new worktree?", default=False)
    install = confirm("Install dependencies in each new worktree?", default=True)
    merge = confirm("May the lead merge small fixes without asking you?", default=False)
    answers = ProjectSettings(
        check_command=check.unsafe_ask().strip(),
        copy_env_files=copy.unsafe_ask(),
        install_dependencies=install.unsafe_ask(),
        lead_may_merge_small_fixes=has_gh and merge.unsafe_ask(),
    )
    if not has_gh:
        typer.echo(f"\nWithout gh: {checks.WITHOUT_GH}.")
    # Last, because choosing where tickets live also saves the rest.
    settings = _choose_tickets(project, answers, has_gh)
    typer.echo(f"Saved. Tickets for {project} are in {settings.tickets_repo or 'files on this laptop'}.")
    typer.echo(f"To change an answer, edit {project_path(project)}")
    return settings


def _choose_tickets(project: str, answers: ProjectSettings, has_gh: bool) -> ProjectSettings:
    while has_gh and _wants_github():
        repo = text("Which repo, as owner/name?", default=_origin(project))
        settings = ProjectSettings(
            **{**vars(answers), "tickets": "github", "tickets_repo": repo.unsafe_ask().strip()}
        )
        try:
            if tickets.choose(project, settings, owner.agree):
                return settings
        except AeError as error:
            typer.echo(f"\n{error}")
        typer.echo("GitHub Issues weren't chosen. Nothing is saved yet.\n")
    tickets.choose(project, answers, owner.agree)
    return answers


def _wants_github() -> bool:
    choices = [
        questionary.Choice("Files on this laptop", False),
        questionary.Choice("GitHub Issues", True),
    ]
    return select("Where should its tickets live?", choices).unsafe_ask()


def _origin(project: str) -> str:
    folder = load_settings().projects_path / project
    if not folder.is_dir():
        return ""
    found = ON_GITHUB.search(process.run(["git", "remote", "get-url", "origin"], folder).stdout.strip())
    return found[1] if found else ""
