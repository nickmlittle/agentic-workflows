"""Tickets, whichever store is in use."""

from __future__ import annotations

import json
import re
from dataclasses import asdict
from typing import Any, List, Optional

import typer

from ae import commands
from ae.errors import AeError
from ae.settings import ProjectSettings, load_project, load_settings
from ae.tickets import (
    PRIORITIES,
    STATUSES,
    TYPES,
    Changes,
    Draft,
    Store,
    Ticket,
    check_status,
    open_store,
)
from ae.worktrees import project_here

FROM_INPUT = "`-` reads it from standard input."
LEVEL_HELP = "everyday, or risky: a mistake could expose secrets, lose work or data, or merge or delete the wrong thing."
FOR_NEW = tuple(status for status in STATUSES if status != "dropped")
PARENT = typer.Option(
    None, "--parent", metavar="TICKET", help="The ticket this one is part of."
)
BLOCKED_BY = typer.Option(
    None, "--blocked-by", metavar="TICKET", help="A ticket this one waits for. Repeat for more."
)


class TextCommand(commands.Command):
    """Lets text start with a dash: `ae ticket comment 12 "- did it"`."""

    def parse_args(self, ctx: typer.Context, args: list[str]) -> list[str]:
        return super().parse_args(ctx, text_last(args, self._options_with_values(ctx)))

    def _options_with_values(self, ctx: typer.Context) -> set[str]:
        return {
            name
            for param in self.get_params(ctx)
            if param.param_type_name == "option" and not param.is_flag
            for name in param.opts
        }


def text_last(args: list[str], with_values: set[str]) -> list[str]:
    """Put what isn't an option after a `--`, where a dash means nothing.

    Something that starts with a dash is text when it has a space or a new line in it,
    unless it's like --name=value. Anything else is left for the usual error.
    """
    options: list[str] = []
    text: list[str] = []
    rest = iter(args)
    for arg in rest:
        if arg == "--":
            text += rest
        elif arg in with_values:
            value = next(rest, None)
            if value is None:
                return [*options, arg]  # so that the error is about the missing value
            options += [arg, value]
        elif not arg.startswith("-") or arg == "-":
            text.append(arg)
        elif re.search(r"\s", arg) and not re.match(r"--[\w-]+=", arg):
            text.append(arg)
        else:
            options.append(arg)
    return [*options, "--", *text]


def list_tickets(as_json: bool = commands.JSON) -> None:
    """Show the tickets that aren't done or dropped."""
    tickets = _store().open_tickets()
    if as_json:
        # No comments: a store may leave them out here, and none would look like an answer.
        rows = [asdict(ticket) for ticket in tickets]
        _answer({"tickets": [{k: v for k, v in r.items() if k != "comments"} for r in rows]})
        return
    if not tickets:
        typer.echo("No open tickets.")
        return
    still_open = {ticket.id for ticket in tickets}
    rows = [(t.id, t.status, t.priority, t.type, t.level) for t in tickets]
    widths = [max(map(len, column)) for column in zip(*rows)]
    for ticket, row in zip(tickets, rows):
        cells = [cell.ljust(width) for cell, width in zip(row, widths)]
        # One in another repo may be open too: it can't be told from here.
        waits = [t for t in ticket.blocked_by if t in still_open or not t.isdigit()]
        end = f"  (waits for {', '.join(waits)})" if waits else ""
        typer.echo("  ".join([*cells, ticket.title]) + end)


def show(ticket: str, as_json: bool = commands.JSON) -> None:
    """Show one ticket and its comments."""
    found = _store().show(_id(ticket))
    if as_json:
        _answer(asdict(found))
        return
    typer.echo(f"{found.id}  {found.title}")
    typer.echo(", ".join(filter(None, (found.type, found.priority, found.status))))
    typer.echo(f"Level: {found.level}" + (f", as {found.why}" if found.why else ""))
    for label, value in (
        ("Touches", found.touches),
        ("Part of", found.parent),
        ("Waits for", ", ".join(found.blocked_by)),
    ):
        if value:
            typer.echo(f"{label}: {value}")
    if found.text:
        typer.echo(f"\n{found.text}")
    for comment in found.comments:
        typer.echo(f"\n--- {comment.at}\n{comment.text}")


def new(
    title: str,
    text: str = typer.Option("", "--text", help=FROM_INPUT),
    type: str = typer.Option(Draft.type, "--type", help=", ".join(TYPES)),
    priority: str = typer.Option(Draft.priority, "--priority", help=", ".join(PRIORITIES)),
    status: str = typer.Option(Draft.status, "--status", help=", ".join(FOR_NEW)),
    touches: str = typer.Option("", "--touches", help="What the work will change."),
    level: str = typer.Option(Draft.level, "--level", help=LEVEL_HELP),
    why: str = typer.Option("", "--why", help="Why it's risky, in a line."),
    parent: Optional[str] = PARENT,
    blocked_by: Optional[List[str]] = BLOCKED_BY,
    as_json: bool = commands.JSON,
) -> None:
    """Write a ticket."""
    draft = Draft(
        title=title,
        text=_text(text),
        type=type,
        priority=priority,
        status=status,
        touches=touches,
        level=level,
        why=why,
        parent="" if parent is None else _id(parent),
        blocked_by=_ids(blocked_by),
    )
    made: Ticket = _store().new(draft)
    _done(as_json, f"Wrote ticket {made.id}.", asdict(made))


def edit(
    ticket: str,
    title: Optional[str] = typer.Option(None, "--title"),
    text: Optional[str] = typer.Option(None, "--text", help=f"All of the new text. {FROM_INPUT}"),
    type: Optional[str] = typer.Option(None, "--type", help=", ".join(TYPES)),
    priority: Optional[str] = typer.Option(None, "--priority", help=", ".join(PRIORITIES)),
    touches: Optional[str] = typer.Option(None, "--touches", help="What the work will change."),
    level: Optional[str] = typer.Option(None, "--level", help=LEVEL_HELP),
    why: Optional[str] = typer.Option(None, "--why", help="Why it's risky, in a line."),
    no_parent: bool = typer.Option(False, "--no-parent", help="It's no longer part of another."),
    not_blocked_by: Optional[List[str]] = typer.Option(
        None,
        "--not-blocked-by",
        metavar="TICKET",
        help="A ticket this one no longer waits for. Repeat for more.",
    ),
    as_json: bool = commands.JSON,
) -> None:
    """Change what a ticket says. What you don't name stays as it is."""
    ticket = _id(ticket)
    if text == "-":
        text = _text(text)
        if not text.strip():
            raise AeError(
                "Nothing was piped in, so the ticket wasn't changed.",
                "To empty its text, use `--text=`.",
            )
    changes = Changes(
        title=title,
        text=text,
        type=type,
        priority=priority,
        touches=touches,
        level=level,
        why=why,
        no_parent=no_parent,
        not_blocked_by=_ids(not_blocked_by),
    )
    _store().edit(ticket, changes)
    _done(as_json, f"Changed ticket {ticket}.", {"id": ticket})


def comment(
    ticket: str, text: str = typer.Argument(..., help=FROM_INPUT), as_json: bool = commands.JSON
) -> None:
    """Add a comment to a ticket."""
    ticket, text = _id(ticket), _text(text)
    if not text.strip():
        raise AeError("A comment needs some text.")
    _store().comment(ticket, text)
    _done(as_json, f"Commented on ticket {ticket}.", {"id": ticket})


def status(
    ticket: str,
    status: str = typer.Argument(..., help=", ".join(STATUSES)),
    reason: Optional[str] = typer.Option(
        None, "--reason", help=f"Why it's dropped, which must be given. {FROM_INPUT}"
    ),
    replaced_by: Optional[List[str]] = typer.Option(
        None,
        "--replaced-by",
        metavar="TICKET",
        help="A ticket that replaces a dropped one. Repeat for more.",
    ),
    as_json: bool = commands.JSON,
) -> None:
    """Change a ticket's status. Done is delivered. What won't be is dropped, with a reason."""
    ticket = _id(ticket)
    check_status(status)
    if status == "dropped":
        _drop(ticket, _text(reason or ""), _ids(replaced_by), as_json)
        return
    if reason is not None or replaced_by:
        raise AeError(
            "--reason and --replaced-by are only for a ticket that's dropped.",
            f"For anything else, use `ae ticket comment {ticket}`.",
        )
    _store().set_status(ticket, status)
    _done(as_json, f"Ticket {ticket} is now: {status}.", {"id": ticket, "status": status})


def _drop(ticket: str, reason: str, replaced_by: tuple[str, ...], as_json: bool) -> None:
    """And name what waited for it, as nothing else would say that it no longer does."""
    store = _store()
    # Looked up first, so that a failure here can't seem to be about the ticket.
    waited = [other for other in store.open_tickets() if ticket in other.blocked_by]
    store.drop(ticket, reason, replaced_by)
    lines = [f"Ticket {ticket} is now: dropped."]
    if waited:
        lines.append("It no longer holds up what waited for it:")
        lines += [f"  {other.id}  {other.title}" for other in waited]
        lines.append("Link each to what it waits for now, if anything, with `ae ticket link`.")
    answer = {"id": ticket, "status": "dropped", "waited": [other.id for other in waited]}
    _done(as_json, "\n".join(lines), answer)


def link(
    ticket: str,
    parent: Optional[str] = PARENT,
    blocked_by: Optional[List[str]] = BLOCKED_BY,
    as_json: bool = commands.JSON,
) -> None:
    """Say which ticket this one belongs to or waits for."""
    ticket = _id(ticket)
    if parent is None and not blocked_by:
        raise AeError("Link it to what?", "Add --parent or --blocked-by, with a ticket.")
    _store().link(ticket, "" if parent is None else _id(parent), _ids(blocked_by))
    _done(as_json, f"Linked ticket {ticket}.", {"id": ticket})


def _store() -> Store:
    projects = load_settings().projects_path
    project = project_here(projects)
    if not project:
        raise AeError(
            f"This folder isn't in a project in {projects}.", "Run this in the project's folder."
        )
    settings = load_project(project)
    if settings is None:
        typer.echo(f"{project} has no settings yet, so its tickets are in files.", err=True)
    return open_store(project, settings or ProjectSettings())


def _id(ticket: str) -> str:
    number = ticket.strip().lstrip("#")
    if not number:
        raise AeError("A ticket's number is missing.", "See them with `ae ticket list`.")
    return number


def _ids(tickets: list[str] | None) -> tuple[str, ...]:
    return tuple(dict.fromkeys(_id(ticket) for ticket in tickets or ()))


def _text(text: str) -> str:
    if text != "-":
        return text
    try:
        piped = typer.get_binary_stream("stdin").read().decode("utf-8-sig")
    except UnicodeDecodeError as error:
        raise AeError("What was piped in isn't UTF-8 text.") from error
    return piped.replace("\r\n", "\n").strip("\n")


def _done(as_json: bool, words: str, answer: dict[str, Any]) -> None:
    if as_json:
        _answer(answer)
    else:
        typer.echo(words)


def _answer(answer: dict[str, Any]) -> None:
    typer.echo(json.dumps(answer, ensure_ascii=False))
