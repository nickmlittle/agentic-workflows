"""Puts the commands together. What each one does is in `ae.commands`."""

from __future__ import annotations

import os
import sys

try:
    import typer
except ModuleNotFoundError:
    repo = os.environ.get("AE_REPO", "the agentic-workflows repo")
    sys.stderr.write(f"ae needs Typer. Run {repo}/install.sh to finish setup.\n")
    raise SystemExit(1)

from ae.commands import Command, Group, agents, app as app_command, menu, setup, terminals, tickets, worktrees


def _group(help_text: str) -> typer.Typer:
    return typer.Typer(
        add_completion=False,
        no_args_is_help=True,
        context_settings={"help_option_names": ["-h", "--help"]},
        help=help_text,
    )


def show_help(ctx: typer.Context) -> None:
    """Show this help."""
    typer.echo(ctx.parent.get_help())


app = _group("One command for running coding agents. Without a command, it opens the control panel.")
app.callback(cls=Group, invoke_without_command=True, no_args_is_help=False)(menu.menu)
ticket = _group("Tickets, whichever store is in use.")

COMMANDS = {"send": agents.SendCommand, "hook": agents.HookCommand}

for name, function in {
    "setup": setup.setup,
    "doctor": setup.doctor,
    "app": app_command.app,
    "start": terminals.start,
    "break": terminals.take_a_break,
    "task": terminals.task,
    "review": terminals.review,
    "list": agents.list_agents,
    "open": terminals.open_agent,
    "send": agents.send,
    "wait": agents.wait,
    "focus": terminals.focus,
    "close": terminals.close,
    "finish": worktrees.finish,
    "hook": agents.hook,
    "help": show_help,
}.items():
    app.command(name, cls=COMMANDS.get(name, Command))(function)

for name, function in {
    "list": tickets.list_tickets,
    "show": tickets.show,
    "new": tickets.new,
    "edit": tickets.edit,
    "comment": tickets.comment,
    "status": tickets.status,
    "link": tickets.link,
}.items():
    ticket.command(name, cls=tickets.TextCommand)(function)

app.add_typer(ticket, name="ticket")
app.command("remove-vscode", cls=Command, hidden=True)(setup.remove_vscode)
screens = _group("The pictures that agents get of the screens they make.")
screens.command("set-up", cls=Command)(setup.screens_set_up)
app.add_typer(screens, name="screens")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    # Otherwise Typer fills in $NAMES, ~ and * on Windows, even inside a message.
    app(prog_name="ae", windows_expand_args=False)


if __name__ == "__main__":
    main()
