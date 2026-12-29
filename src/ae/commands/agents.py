"""What each agent is doing, and messages between them."""

from __future__ import annotations

import json
import time
from typing import List, Optional

import typer

from ae import agents, commands, hook as hooks
from ae.clock import tick
from ae.status import NEEDS_YOU


class SendCommand(commands.Command):
    """Takes a message that starts with a dash as a message."""

    def parse_args(self, ctx: typer.Context, args: list[str]) -> list[str]:
        known = {name for option in self.get_params(ctx) for name in option.opts}
        end = args.index("--") if "--" in args else len(args)
        options = [arg for arg in args[:end] if arg in known]
        words = [arg for arg in args[:end] if arg not in known]
        return super().parse_args(ctx, [*options, "--", *words, *args[end + 1 :]])


class HookCommand(commands.Command):
    """Takes anything: refusing would look like a failed hook to the AI tool."""

    def parse_args(self, ctx: typer.Context, args: list[str]) -> list[str]:
        if args in (["--help"], ["-h"]):
            return super().parse_args(ctx, args)
        return super().parse_args(ctx, ["--", *args[:1]])


def list_agents(as_json: bool = commands.JSON) -> None:
    """Show agents and their status."""
    everyone = [agents.refresh(agent) for agent in agents.everyone()]
    if as_json:
        _answer({"agents": [_describe(agent) for agent in everyone]})
        return
    if not everyone:
        typer.echo("No agents yet.")
    width = max((len(agent.name) for agent in everyone), default=0)
    for agent in everyone:
        count = len(agent.held)
        held = f"{count} message{'s' if count > 1 else ''} held" if count else ""
        if count and agent.why_not_type:
            held += f": it {agent.why_not_type}"
        line = f"{agent.name:{width}}  {agent.doing:{len(NEEDS_YOU)}}  {agent.tool:8}  {held}"
        typer.echo(line.rstrip())
    if cut_off := [agent.name for agent in everyone if agent.may_be_cut_off]:
        typer.echo(f"\n{agents.must_open_again(cut_off)}")


def send(name: str, message: str, as_json: bool = commands.JSON) -> None:
    """Message an agent."""
    sent = agents.send(name, message)
    agent = sent.agent
    if as_json:
        described = {"name": agent.name, "status": agent.doing}
        _answer({**described, "outcome": sent.outcome, "reason": sent.reason})
    elif sent.outcome == agents.SENT:
        typer.echo(f"Sent to {agent.name}.")
    elif sent.outcome == agents.HELD:
        typer.echo(f"Held for {agent.name}, which {sent.reason}.")
        typer.echo("It gets the message as soon as that's safe.")
        if agent.may_be_cut_off:
            typer.echo(agents.must_open_again([agent.name]))
    else:
        typer.echo(f"Put on ticket {agent.ticket}: {agent.name} {sent.reason}.")


def wait(
    names: List[str] = typer.Argument(..., metavar="NAME..."),
    timeout: Optional[int] = typer.Option(None, "--timeout", min=1, help="Seconds."),
    as_json: bool = commands.JSON,
) -> None:
    """Return when an agent is done, stopped or needs the owner."""
    cut_off = [agent.name for agent in map(agents.find, names) if agent.may_be_cut_off]
    if cut_off:  # said first, as it may wait for ever
        typer.echo(agents.must_open_again(cut_off), err=True)
    finished = agents.wait(names, timeout)
    if as_json:
        _answer({"agents": [_describe(agent) for agent in finished]})
        return
    for agent in finished:
        doing = "needs you" if agent.doing == NEEDS_YOU else f"is {agent.doing}"
        typer.echo(f"{agent.name} {doing}.")


def hook(event: str = typer.Argument("")) -> None:
    """Record what an agent is doing. AI tools call this themselves."""
    hooks.main([event], tick())


def _describe(agent: agents.Agent) -> dict[str, object]:
    return {
        "name": agent.name,
        "project": agent.project_name,
        "status": agent.doing,
        "since": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(agent.since)),
        "tool": agent.tool,
        "terminal": agent.terminal,
        "role": agent.role,
        "ticket": agent.ticket,
        "folder": agent.folder,
        "held": len(agent.held),
        "held_because": agent.why_not_type if agent.held else "",
    }


def _answer(answer: dict[str, object]) -> None:
    typer.echo(json.dumps(answer, ensure_ascii=False))
