"""The owner's settings, for the page: this laptop's and each project's. The files are those of `ae setup`.

They decide what agents may do, so only the page's server uses this, for a request with the page's key. Nothing that an
agent, a ticket or a file says may lead here. What's changed is named by a field that's in this file, and has a value
that ae offers or can check. A project is named by its id in the store, never by a name or a path. A command and a
folder are kept as text: nothing here runs or opens them.

What the page has read has a mark, and saving gives it back. If the file is another one by then, nothing is saved.
"""

from __future__ import annotations

import hashlib
import threading
from dataclasses import replace
from pathlib import Path
from typing import Any, Callable

from ae import checks, projects, sessions, setup, tickets, tools
from ae.errors import AeError, NotBuilt
from ae.projects import Answers, Repo
from ae.rules import decisions, going, workflow
from ae.service import looking
from ae.service.store import Store
from ae.settings import (
    ALLOWED,
    ProjectSettings,
    Settings,
    ToolSettings,
    load_project,
    load_settings,
    project_path,
    save_settings,
    settings_path,
)

Given = dict[str, str]
WORK = ("everyday", "risky", "reviews")
SWITCHES = ("copy_env_files", "install_dependencies", "lead_may_merge_small_fixes")
TEXTS = ("tickets", "tickets_repo", "check_command", "page_command", "page_address", "page_files", "page_setup",
         "page_listen", "page_data")
YES, NO = "yes", "no"
ELSEWHERE = "These settings were changed elsewhere since this page read them, so nothing was saved."

NOTHING_TO_SET = ("It has no folder, or that isn't a repo in your projects folder. So there's nothing to set here: its "
                  "tickets are files on this laptop, and the lead asks you about the rest.")


class Wrong(Exception):
    """What the owner filled in can't be so."""


class Preferences:
    def __init__(self, store: Store, offers: Callable[[], list[dict[str, Any]]]) -> None:
        """`offers` gives the AI tools, with the models and efforts to choose from."""
        self._store, self._offers = store, offers
        self._saving = threading.Lock()

    # This laptop's.

    def laptop(self) -> dict[str, Any]:
        from ae.service.leads import USUAL  # it needs what's in this package, and that needs this

        mark, now = _mark(settings_path()), load_settings()  # in this order, so a mark is never newer than what it's for
        offered = [{**{name: one[name] for name in ("name", "label", "there", "install", "models", "efforts")},
                    "terminal": _terminal(one["name"]) is not None} for one in self._offers()]
        values = {"tool": now.tool if now.tool in sessions.NAMES else USUAL, "projects_folder": now.projects_folder,
                  "agents_at_once": str(now.agents_at_once),
                  "reviewers": now.reviewers, "review_out": now.review_out}
        for one in offered:
            values.update(_values(one["name"], _of(now, one["name"]), one["terminal"]))
        return {"mark": mark, "values": values, "tools": offered, "most": going.MOST,
                "folder_note": setup.folder_note(now.projects_folder),
                # Only said where no picture can be taken at all, which no setting changes.
                "screens_note": why if (why := looking.why_not()) in (looking.NOT_HERE, looking.NO_DOCKER) else ""}

    def save_laptop(self, changed: Given, mark: str) -> dict[str, Any]:
        from ae.service.leads import USUAL

        with self._saving:
            offered = {one["name"]: one for one in self._offers()}
            now, wrong = load_settings(), {}
            if _mark(settings_path()) != mark:
                return {"elsewhere": ELSEWHERE}
            for field, value in changed.items():
                try:
                    now = _changed(now, field, value, offered)
                except Wrong as error:
                    wrong[field] = str(error)
            if wrong:
                return {"wrong": wrong}
            if not now.tool and USUAL in offered:  # the page shows it as chosen, and Setup writes it too
                now = _changed(now, "tool", USUAL, offered)
            if _mark(settings_path()) != mark:  # once more, as `ae setup` may have saved meanwhile
                return {"elsewhere": ELSEWHERE}
            save_settings(now)
        return {"saved": True, "now": self.laptop()}

    # A project's.

    def project(self, id: str) -> dict[str, Any]:
        name = self._store.project(id)["settings"]
        if not name:
            return {"why_not": NOTHING_TO_SET}
        try:
            repo = projects.look_at(name)
        except AeError as error:
            return {"why_not": f"{error} {error.next_step}".strip()}
        mark, before, has_gh = _mark(project_path(name)), load_project(name), checks.has_gh()
        now = projects.answers_for(repo, before, has_gh)
        return {
            "mark": mark, "answered": before is not None, "values": _answers(now), "branches": list(repo.branches),
            "may_leave": _may_leave(repo, before), "on_github": repo.on_github, "has_gh": has_gh,
            "origin": projects.origin(repo.folder),
            "gone": before.local_main if before and before.local_main and before.local_main != now.main else "",
        }

    def save_project(self, id: str, changed: Given, agreed: list[str], mark: str) -> dict[str, Any]:
        """Or what the owner has to agree to first, each in words. `agreed` has those they said yes to."""
        name = self._store.project(id)["settings"]
        if not name:
            return {"why_not": NOTHING_TO_SET}
        with self._saving:
            repo, has_gh, before = projects.look_at(name), checks.has_gh(), load_project(name)
            if _mark(project_path(name)) != mark:
                return {"elsewhere": ELSEWHERE}
            now, wrong = _answered(name, repo, before, has_gh, changed)
            moves = _place(now.others) != _place(before or ProjectSettings())
            if moves and self._needs_its_tickets(id):
                wrong.setdefault("tickets", self._needs_its_tickets(id))
            if wrong:
                return {"wrong": wrong}
            asks = []
            if not now.stays and (before is None or before.local_main):
                asks.append(projects.question_about_leaving(repo, has_gh))
            try:
                about_tickets = projects.question_about_tickets(name, now)
            except AeError as error:
                return {"wrong": {"tickets_repo" if now.others.tickets == "github" else "tickets": f"{error} {error.next_step}".strip()}}
            if about_tickets:
                asks.append(about_tickets)
            if not set(asks) <= set(agreed):
                return {"asks": asks}
            if moves and self._needs_its_tickets(id):  # once more, as asking GitHub takes a while
                return {"wrong": {"tickets": self._needs_its_tickets(id)}}
            try:
                projects.change(name, before, replace(now, agreed=about_tickets))
            except AeError:
                if _mark(project_path(name)) != mark:  # while GitHub was asked
                    return {"elsewhere": ELSEWHERE}
                raise
        return {"saved": True, "now": self.project(id)}

    def _needs_its_tickets(self, id: str) -> str:
        """Why its tickets can't be kept elsewhere now. Work and ticket changes know a ticket only by its number, and
        that number is another ticket in the new place: ae would then change or close that one."""
        from ae.service.making import is_finished  # as with `USUAL`

        works = [one["title"] for one in self._store.tasks(id) if one["state"] in (workflow.PROPOSED, workflow.GOING)
                 or (one["state"] == workflow.DONE and one["ticket_is"] != going.DONE)]
        if works:
            return f"There's work that goes by its tickets: {', '.join(works[:3])}. Change this once that's done or dropped."
        if any(one["kind"] == decisions.TICKETS and (one["state"] == "open" or (one["state"] == "answered" and not is_finished(one)))
               for one in self._store.decisions(id)):
            return "There are ticket changes that you were asked about or that ae is making. Change this once that's done."
        return ""


def _place(now: ProjectSettings) -> tuple[str, str]:
    """Where its tickets are."""
    return now.tickets, now.tickets_repo if now.tickets == "github" else ""


def _mark(path: Path) -> str:
    """Of what's in a file now. Empty if it isn't there."""
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()
    except FileNotFoundError:
        return ""
    except OSError as error:
        raise AeError(f"Can't read {path}: {error}") from error


def _terminal(name: str) -> tools.Tool | None:
    """The same AI tool for agents in a terminal, if ae has it there."""
    try:
        return tools.get(name)
    except NotBuilt:
        return None


def _of(now: Settings, name: str) -> ToolSettings:
    """What's chosen for a tool, or what Setup begins it with."""
    there = _terminal(name)
    return now.tools.get(name) or (setup.usual(there) if there else ToolSettings())


def _values(name: str, chosen: ToolSettings, terminal: bool) -> Given:
    values = {}
    for work in WORK:
        choice = getattr(chosen, work)
        values.update({f"{name}.{work}.model": choice.model, f"{name}.{work}.effort": choice.effort})
    # No agent that the app runs goes by the permissions: they're for one in a terminal.
    return {**values, **({f"{name}.permissions": chosen.permissions} if terminal else {})}


def _changed(now: Settings, field: str, value: str, offered: dict[str, dict[str, Any]]) -> Settings:
    if field == "tool":
        if value not in offered:
            raise Wrong("Choose one of these.")
        return replace(now, tool=value, tools={**now.tools, value: _of(now, value)})  # as `setup.with_tool` does
    if field == "projects_folder":
        folder = value.strip().strip("\"'")  # as Windows copies a path
        problem = setup.folder_problem(folder) if folder.isprintable() else "Give it on one line."
        if problem:
            raise Wrong(problem)
        return replace(now, projects_folder=folder)
    if field == "agents_at_once":
        if not (value.isascii() and value.isdigit() and len(value) < 4 and int(value)):
            raise Wrong("Give a whole number, 1 or more.")
        return replace(now, agents_at_once=int(value))
    if field in ("reviewers", "review_out"):
        if value not in ALLOWED[field]:
            raise Wrong("Choose one of these.")
        return replace(now, **{field: value})
    name, _, what = field.partition(".")
    if name not in offered or field not in _values(name, ToolSettings(), _terminal(name) is not None):
        raise AeError("There's no such setting.")
    chosen = _of(now, name)
    if what == "permissions":
        if value not in ALLOWED["permissions"]:
            raise Wrong("Choose one of these.")
        there = _terminal(name)
        if value == "auto" and there and not there.can(tools.AUTO_PERMISSIONS):
            raise Wrong(str(there.refuse(tools.AUTO_PERMISSIONS)))
        chosen = replace(chosen, permissions=value)
    else:
        work, part = what.split(".")
        choice = getattr(chosen, work)
        if value not in (*offered[name][f"{part}s"], getattr(choice, part)):  # one put in the file by hand is fine
            raise Wrong("Choose one of these.")
        chosen = replace(chosen, **{work: replace(choice, **{part: value})})
    return replace(now, tools={**now.tools, name: chosen})


def _may_leave(repo: Repo, before: ProjectSettings | None) -> bool:
    return repo.shared or bool(before and not before.local_main)


def _answers(now: Answers) -> Given:
    others = now.others
    return {"stays": YES if now.stays else NO, "main": now.main, **{name: getattr(others, name) for name in TEXTS},
            **{name: YES if getattr(others, name) else NO for name in SWITCHES}}


def _answered(
    name: str, repo: Repo, before: ProjectSettings | None, has_gh: bool, changed: Given
) -> tuple[Answers, dict[str, str]]:
    """The answers as they'd be, and what's wrong with them by field."""
    begin = projects.answers_for(repo, before, has_gh)
    was = _answers(begin)
    if not set(changed) <= set(was):
        raise AeError("There's no such setting.")
    given = {**was, **{field: value.strip() for field, value in changed.items()}}
    # The repo for tickets isn't typed: it's where the code came from.
    if "tickets_repo" not in changed and changed.get("tickets") == "github" and not given["tickets_repo"]:
        given["tickets_repo"] = projects.origin(repo.folder) or ""
    wrong = {field: "Say yes or no." for field in ("stays", *SWITCHES) if given[field] not in (YES, NO)}
    stays = given["stays"] == YES
    if not stays and not _may_leave(repo, before):
        wrong.setdefault("stays", "It has no copy anywhere else, so its work can only stay on this laptop.")
    if given["main"] not in (repo.branches or (begin.main,)) and (stays or "main" in changed):
        wrong["main"] = "There's no branch called that here."
    elif stays and not given["main"]:
        wrong["main"] = "Say which branch is the main one."
    if given["tickets"] not in ALLOWED["tickets"]:
        wrong["tickets"] = "Choose one of these."
    elif given["tickets"] != was["tickets"] and not has_gh:
        wrong["tickets"] = "That needs gh, which isn't on this laptop or doesn't run."
    if not given["check_command"].isprintable():
        wrong["check_command"] = "Give it on one line."
    if not given["page_command"].isprintable():
        wrong["page_command"] = "Give it on one line."
    if given["page_address"] and (problem := looking.address_problem(given["page_address"])):
        wrong["page_address"] = problem
    if problem := looking.files_problem(given["page_files"]):
        wrong["page_files"] = problem
    if not given["page_setup"].isprintable():
        wrong["page_setup"] = "Give it on one line."
    listen = given["page_listen"]
    if listen and not (listen.isprintable() and "{port}" in listen):
        wrong["page_listen"] = "Give it on one line, with {port} where the port goes."
    if problem := looking.files_problem(given["page_data"]):
        wrong["page_data"] = problem
    if given["lead_may_merge_small_fixes"] == YES and "lead_may_merge_small_fixes" in changed and (stays or not has_gh):
        wrong.setdefault("lead_may_merge_small_fixes",
                         "While its work stays here, you approve every merge." if stays else "The lead can't merge without gh.")
    others = replace(begin.others, **{field: given[field] for field in TEXTS},
                     **{field: given[field] == YES for field in SWITCHES})
    if others.tickets == "github" and "tickets" not in wrong:
        try:
            tickets.open_store(name, others)
        except AeError:
            wrong["tickets_repo"] = "Give it as owner/name, such as someone/shop."
    return Answers(stays, given["main"], others), wrong
