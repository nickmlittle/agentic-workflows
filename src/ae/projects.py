"""The questions asked the first time a project is used, and again with `ae setup <project>`.

The answers stay on the laptop and are never written to the repo.
"""

from __future__ import annotations

import os
import re
import unicodedata
from dataclasses import dataclass, replace
from functools import partial
from pathlib import Path
from typing import Any, Sequence

import questionary
import typer

from ae import agents, checks, owner, process, tickets, worktrees
from ae.errors import AeError
from ae.settings import (
    ProjectSettings,
    handover_path,
    load_project,
    load_settings,
    project_notes_path,
    project_path,
    save_project,
    tickets_dir,
)
from ae.tickets import github

style = questionary.Style(owner.LOOK)
text = partial(questionary.text, style=style)
confirm = partial(questionary.confirm, style=style)
select = partial(questionary.select, style=style)
checkbox = partial(questionary.checkbox, style=style)

ON_GITHUB = re.compile(r"github\.com[:/]([\w-]+/[\w.-]+?)(?:\.git)?/?$", re.ASCII)

LONGEST_NAME = 40  # of a new project, as its worktrees' folders begin with it
# What Windows won't call a folder. Refused on a Mac too, as the project may move.
NOT_FOLDERS = re.compile(r"con|prn|aux|nul|(com|lpt)[0-9]")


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
    branches: tuple[str, ...] = ()


@dataclass(frozen=True)
class Answers:
    """The owner's answers about a project while they choose.

    Settings say that work may be pushed by naming no main branch. So whether it stays is
    kept apart from the branch here: not knowing the branch must never read as "may be pushed".
    """

    stays: bool
    main: str
    others: ProjectSettings = ProjectSettings()  # but for its `local_main`
    agreed: str = ""  # what the owner said yes to about where its tickets live
    # Tickets it already has on GitHub, until the owner says where they live. Apart from the
    # answers, as they're suggested only if its work may leave: see `settled`.
    found: github.Found | None = None

    @property
    def suggests_github(self) -> bool:
        return bool(self.found and not self.found.public)

    def settled(self, stays: bool) -> Answers:
        """Once the owner has said whether its work stays, which decides what was suggested."""
        others = self.others
        if self.suggests_github and not stays:
            others = replace(others, tickets="github", tickets_repo=self.found.repo)
        return replace(self, stays=stays, others=others, found=None)

    def as_settings(self, project: str) -> ProjectSettings:
        if self.stays and not self.main:
            raise AeError(
                f"ae can't tell which is the main branch of {project}, so nothing was saved.",
                "Choose it first.",
            )
        return replace(
            self.others,
            tickets_repo=self._tickets_repo,
            local_main=self.main if self.stays else "",
            # On the laptop the owner approves every merge.
            lead_may_merge_small_fixes=self.others.lead_may_merge_small_fixes and not self.stays,
        )

    def store(self, project: str) -> tickets.Store:
        return tickets.open_store(project, replace(self.others, tickets_repo=self._tickets_repo))

    @property
    def _tickets_repo(self) -> str:
        return self.others.tickets_repo if self.others.tickets == "github" else ""


def answers_for(repo: Repo, before: ProjectSettings | None, has_gh: bool = True) -> Answers:
    """What's answered now, or for a new project what to suggest."""
    now = before or ProjectSettings()
    if not has_gh:
        now = replace(now, lead_may_merge_small_fixes=False)
    there = now.local_main in repo.branches or not repo.branches
    main = now.local_main if there and now.local_main else _likely_main(repo.folder)
    return Answers(bool(now.local_main) if before else True, main, now)


def find_tickets(folder: Path) -> github.Found | None:
    """Those a repo already has on GitHub. It may take a few seconds, and changes nothing."""
    repo = origin(folder)
    return github.already_there(repo) if repo else None


def why_not_suggested(found: github.Found) -> str:
    many = f"{found.open or 'no'} open issue{'' if found.open == 1 else 's'}"
    return f"{found.repo} has {many}, but it's public, so strangers can write there"


def question_about_tickets(project: str, answers: Answers) -> str:
    """What the owner must agree to first. Empty for nothing. Refuses if they can't be read."""
    store = answers.store(project)
    store.check()
    return store.setup_question()


def question_about_leaving(repo: Repo, has_gh: bool) -> str:
    """What the owner must agree to before a project's work may leave this laptop."""
    where = "go to GitHub" if repo.on_github else "be pushed"
    opens = "pull requests are opened" if has_gh else "you open the pull requests"
    does = (f"Its branches are then pushed, and {opens}." if repo.on_github
            else "It may then be pushed to where the repo came from.")
    return f"Let its work {where}?\n{does} What has been pushed can't be taken back."


def change(project: str, before: ProjectSettings | None, answers: Answers) -> None:
    """Save the answers, unless they're no longer the ones the owner was shown."""
    settings = answers.as_settings(project)
    question = question_about_tickets(project, answers)
    if question and question != answers.agreed:
        raise AeError(
            f"What there is to agree to about {settings.tickets_repo} has changed.",
            "Nothing was saved. Save the answers again to see it.",
        )
    # Last, as GitHub may take a while: an answer saved meanwhile may be that work stays here.
    if load_project(project) != before:
        raise AeError(
            f"The answers about {project} were changed elsewhere meanwhile, so nothing was saved.",
            "Leave this page and open it again to see them.",
        )
    save_project(project, settings)


def look_at(project: str) -> Repo:
    folder = worktrees.main_checkout(project)
    origin = _git(folder, "remote", "get-url", "origin")
    return Repo(
        folder,
        bool(origin),
        bool(ON_GITHUB.search(origin)),
        worktrees.needs_first_commit(folder),
        tuple(_branches(folder)),
    )


def suggest(repo: Repo, stays: bool) -> ProjectSettings:
    """What to go by until the owner says otherwise. Without an `origin`, its work can only stay."""
    if stays or not repo.shared:
        return ProjectSettings(local_main=_likely_main(repo.folder))
    return ProjectSettings()


def take_on(
    project: str, stays: bool, answers: Answers | None = None, shown: ProjectSettings | None = None
) -> ProjectSettings:
    """Save the owner's one answer about a new project, and what goes with it.

    If it was answered before, such as when its lead couldn't be opened then, this one counts.
    `answers` are the others, if the owner changed any, and `shown` what was saved until then.
    """
    repo = look_at(project)
    if answers:
        answers = answers.settled(stays or not repo.shared)
        settings = answers.as_settings(project)
        if repo.empty:
            worktrees.add_first_commit(repo.folder)
        change(project, shown, answers)
        return settings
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


def name_for(typed: str) -> str:
    """A tidy name for a new project's folder, from what the owner calls it."""
    if "/" in typed or "\\" in typed:
        raise AeError("That's a path.", "Give only a name: ae makes the folder in your projects folder.")
    letters = unicodedata.normalize("NFKD", typed).encode("ascii", "ignore").decode().lower()
    name = "-".join(re.findall(r"[a-z0-9]+", letters.replace("'", "")))
    if not name:
        raise AeError("A name needs a letter from a to z, or a digit.")
    if len(name) > LONGEST_NAME:
        raise AeError(f"That's too long for a folder: use at most {LONGEST_NAME} characters.")
    if NOT_FOLDERS.fullmatch(name):
        raise AeError(f"Windows doesn't allow a folder called {name}.", "Choose another name.")
    return name


def name_for_git(typed: str) -> str:
    # What git leaves out of a name, or takes off its ends.
    if not typed.strip(" .,:;<>\"\\'"):
        raise AeError("A name needs at least one letter or digit.")
    return typed


def email_for_git(typed: str) -> str:
    """Not whether it exists, only that it isn't something else."""
    if "@" not in typed:
        raise AeError("An email needs an @.")
    if not re.fullmatch(r"[^\s<>@]+@[^\s<>@]+", typed):
        raise AeError("Type the whole email and nothing else.")
    return typed


def must_be_new(name: str) -> None:
    """Refuse a name that's in use, or that ae still has something under: a new lead would go by it."""
    chosen = load_settings()
    if os.path.lexists(chosen.projects_path / name):
        raise _already_there(name)
    kept = (project_path(name), project_notes_path(name), handover_path(name), tickets_dir(name),
            agents.record_path(f"{name}-{agents.LEAD}"))
    if any(path.exists() for path in kept):
        raise AeError(
            f"ae still has settings, tickets or a lead from an earlier project called {name}.",
            "Choose another name.",
        )


def make_folder(name: str) -> None:
    """A new project's, which must not be there yet."""
    must_be_new(name)
    worktrees.must_have_git()  # or an empty folder would be left behind
    projects = load_settings().projects_path
    try:
        projects.mkdir(parents=True, exist_ok=True)
        (projects / name).mkdir()
    except FileExistsError as error:
        if projects.is_dir():  # it came just now
            raise _already_there(name) from error
        raise AeError(f"{projects} is a file, not a folder.", "Change it under Setup.") from error
    except OSError as error:
        raise AeError(f"Can't make {projects / name}: {error}") from error


def _already_there(name: str) -> AeError:
    """It may be one that ae made, before something after that failed and ae was closed."""
    chosen = load_settings()
    instead = ""
    if (chosen.projects_path / name / ".git" / "HEAD").is_file():
        instead = " To work on that one, choose Start on a repo I already have."
        if project_path(name).exists():
            instead = " To work on that one, pick it under Projects on the first page."
    return AeError(
        f"There's already something called {name} in {chosen.projects_folder}, which ae leaves alone.",
        f"Choose another name.{instead}",
    )


def begin(name: str) -> None:
    """git and settings for a folder that `make_folder` made. Its work stays on this laptop."""
    worktrees.start_repo(load_settings().projects_path / name)
    take_on(name, stays=True)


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
        "May the lead merge small fixes? It then merges without asking you:",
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
    # Tickets are looked for only the first time, and not if its work stays here.
    found = find_tickets(folder) if has_gh and not before and not local_main else None
    # Last, because choosing where tickets live also saves the rest.
    settings = _choose_tickets(project, folder, answers, has_gh, found)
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
    project: str, folder: Path, answers: ProjectSettings, has_gh: bool, found: github.Found | None
) -> ProjectSettings:
    likely = answers.tickets_repo or (found.repo if found else origin(folder))
    if found and found.public:
        typer.echo(f"{why_not_suggested(found)}.")
        found = None
    while has_gh:
        where = _where_tickets_live(answers.tickets, found)
        if where == "files":
            break
        repo = found.repo if where == "found" else text(
            "Which repo, as owner/name?", default=likely
        ).unsafe_ask().strip()
        settings = replace(answers, tickets="github", tickets_repo=repo)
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


def _where_tickets_live(now: str, found: github.Found | None) -> str:
    choices = [questionary.Choice("Files on this laptop", "files")]
    if found:
        choices.append(questionary.Choice(found.label, "found"))
    elsewhere = "GitHub Issues in another repo" if found else "GitHub Issues"
    choices.append(questionary.Choice(elsewhere, "github"))
    now = "found" if found else now
    return select("Where should its tickets live?", choices, default=now).unsafe_ask()


def origin(folder: Path) -> str:
    found = ON_GITHUB.search(_git(folder, "remote", "get-url", "origin"))
    return found[1] if found else ""


def _git(folder: Path, *args: str) -> str:
    """What git says. Empty when it can't, such as for a remote that isn't there."""
    return process.run(["git", *args], folder).stdout.strip()
