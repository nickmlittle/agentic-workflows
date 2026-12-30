"""Streams: one outcome each, with its plan and its tickets.

A stream is an epic that comes from a plan, or that has work. An epic alone is only a ticket. A stream's title, outcome and
what's agreed are the epic's, and its tickets are those directly beneath it. So they're the same on every laptop. How far it
is, its order and its chats are only in ae's own records.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping, Sequence

Row = dict[str, Any]

EPIC = "epic"  # the type of its ticket

PLANNED, UNDER_WAY, PAUSED, DONE = "planned", "under way", "paused", "done"
DROPPED = "dropped"  # its epic was, so it was never reached
STATES = (PLANNED, UNDER_WAY, PAUSED, DONE, DROPPED)
OVER = (DONE, DROPPED)
NEXT = {
    PLANNED: (UNDER_WAY, DONE, DROPPED),
    UNDER_WAY: (PAUSED, DONE, DROPPED),
    PAUSED: (UNDER_WAY, DONE, DROPPED),
    DONE: (UNDER_WAY,),  # there's more to do after all
    DROPPED: (PLANNED, UNDER_WAY),
}

PLAN, DESIGN, BUILD, QA, UAT = PHASES = ("plan", "design", "build", "qa", "uat")  # always in this order


def shows(stream: Mapping[str, Any], plans: Iterable[Mapping[str, Any]], tasks: Iterable[Mapping[str, Any]],
          conversations: Iterable[Mapping[str, Any]]) -> bool:
    """Whether it's listed. ae once made a stream of every open epic, and those are kept. One is shown only if it has begun,
    or has a plan or work, or a chat, which couldn't be reached otherwise."""
    return (bool(stream["began"]) or bool(plans_of(stream, plans))
            or any(one["stream"] == stream["id"] for one in (*tasks, *conversations)))


def plans_of(stream: Mapping[str, Any], plans: Iterable[Mapping[str, Any]]) -> list[Mapping[str, Any]]:
    return [one for one in plans
            if one["stream"] == stream["id"] or (one["project"], one["content"]["epic"]) == (stream["project"], stream["epic"])]


def outcome(text: str) -> str:
    """What the stream is for, on one line: the first paragraph of its epic."""
    return " ".join(text.strip().split("\n\n")[0].split())


def after_a_look(stream: Mapping[str, Any], status: str) -> str:
    """The state that goes with its epic's status now. Only what changed on the epic counts, so that a stream that ae has
    ended isn't opened again because its epic is still open. And none begins by itself."""
    if status == stream["status"]:
        return stream["state"]
    if status in OVER:
        return status
    if stream["status"] in OVER and stream["state"] in OVER:  # somebody opened it again
        return PAUSED if stream["began"] else PLANNED
    return stream["state"]


def why_not_state(stream: Mapping[str, Any], state: str) -> str:
    if state not in STATES:
        return f"A stream is one of: {', '.join(STATES)}."
    if state != stream["state"] and state not in NEXT[stream["state"]]:
        return f"A stream that's {stream['state']} can't be {state} next."
    return ""


def why_not_phases(phases: Sequence[str], phase: str) -> str:
    """Those that it needs, and the one it's in."""
    if not phases or list(phases) != [one for one in PHASES if one in phases]:
        return f"The phases of a stream are those it needs of these, in this order: {', '.join(PHASES)}."
    if phase not in phases:
        return f"That stream has no phase {phase}. It has: {', '.join(phases)}."
    return ""


def why_not_after(streams: Iterable[Mapping[str, Any]], stream: str, after: Sequence[str]) -> str:
    """`streams` are all of the project. None may come after itself, also by way of others."""
    known = {one["id"]: one for one in streams}
    if any(id not in known for id in after):
        return "A stream can only come after others in the same project."
    behind, seen = list(after), set()
    while behind:
        id = behind.pop()
        if id == stream:
            return f"“{known[stream]['title']}” would come after itself."
        if id not in seen:
            seen.add(id)
            behind += known[id]["comes_after"]
    return ""


def in_order(streams: Sequence[Mapping[str, Any]], first: Sequence[str]) -> list[str]:
    """All of them, with those named first in front. The others stay as they are, behind them."""
    return [*first, *(one["id"] for one in streams if one["id"] not in first)]
