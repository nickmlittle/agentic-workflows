"""Who reviews: the owner's order of the AI tools, and what happens when one is out of usage.

Signed off with ticket 327: `docs/drawings/327-review-fallback/v2.html`.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Who:
    tool: str
    why: str = ""  # why not just the first: "limit", "asked", "risky", "chose" or "both"
    waits: bool = False


def who(order: Sequence[str], out: Mapping[str, float], *, risky: bool, wait: bool, asked: str = "",
        begun: str = "") -> Who:
    """Who reviews now. `order` has the tools that are on the laptop, the first first, and `out` when each that is
    out of usage is tried again. `asked` is the owner's own choice, and `begun` the one that began this review."""
    first = order[0]
    if asked:
        return Who(asked, "asked", asked in out)
    if begun and begun not in out:
        return Who(begun, "limit" if begun != first else "")
    if first not in out:
        return Who(first)
    if risky or wait:
        return Who(first, "risky" if risky else "chose", True)
    for tool in order[1:]:
        if tool not in out:
            return Who(tool, "limit")
    return Who(min(order, key=out.__getitem__), "both", True)


# What's said of it, in the drawing's words. Each tool: its name, its short name, and a new one of it.
NAMES = {"codex": ("Codex", "Codex", "Codex"), "claude": ("Claude Code", "Claude", "a new Claude Code")}


def _start(words: str) -> str:
    return words[:1].upper() + words[1:]


def look(by: Mapping[str, Any], tool: str, stage: str, builder: str = "") -> dict[str, Any] | None:
    """What Now, the chat and the ticket say of a review that isn't simply the first one's. `by` is why it's
    `tool` that reviews, `stage` its name. Nothing for the usual."""
    stage, full, short, fresh = _start(stage), *NAMES[tool]
    of, why = by.get("of") or tool, by.get("why", "")
    a, a_short, _ = NAMES[of]
    at = by.get("at", "")  # when that limit is over, as a time of day. Rules have no clock of their own
    until = f" until {at}" if at else ""
    back = f" It goes on by itself at {at}." if at else " No time was given, so ae tries again now and then, and goes on by itself."
    if by.get("waits") and why == "both":
        other = next(NAMES[name][0] for name in NAMES if name != of)
        first = (f"The first one back reviews it: {full}, at {at}. It goes on by itself." if at else
                 "The first one back reviews it. No time was given, so ae tries again now and then, and goes on by itself.")
        return {"waits": True, "step": f"waits until {at}" if at else "waits for usage",
                "line": f"{a} and {other} are both out of usage. {first}",
                "row": f"{stage} · {f'waits until {at}' if at else 'waits for usage'}", "other": "",
                "ticket": f"The review waits: {a} and {other} have both reached their usage limit."}
    if by.get("waits"):
        because = {"risky": f"This is risky work, so only {full} reviews it.", "chose": f"You chose to wait for {full}.",
                   "asked": f"You asked for {full}."}.get(why, "")
        other = "" if why == "asked" else next((name for name in NAMES if name != tool), "")
        return {"waits": True, "step": f"waits until {at}" if at else f"waits for {short}",
                "line": f"{because} Its usage limit is reached{f' until {at}' if at else ''}.{back}",
                "row": f"{stage} · waits for {short}{until}", "other": other,
                "ticket": f"The review waits for {full}: its usage limit is reached{until}. {because}"}
    if why == "limit" and by.get("back"):
        return {"waits": False, "step": f"{short} is reading it", "other": "",
                "line": f"{a} has usage again. This review was begun by {full}, which finishes it. The next one goes to {a}.",
                "row": f"{stage} · {short}, begun while {a_short} was out",
                "ticket": f"{stage} by {full}, not {a}: {a}'s usage limit was reached when it began."}
    if why in ("limit", "asked") and tool != of:
        out = f"{a} is out of usage{until}, so {fresh} is reading it. It didn't build this." if why == "limit" else (
            f"You asked for {full}, as {a} is out {f'until {at}' if at else 'until it' + chr(39) + 's back'}. "
            f"{_start(fresh)} is reading it. It didn't build this.")
        reason = f"{a}'s usage limit was reached" if why == "limit" else f"you asked for it while {a}'s usage limit was reached"
        if why == "limit" and at:
            reason += f", back at {at}"
        return {"waits": False, "step": f"{short} is reading it, not {a_short}", "line": out, "other": "",
                "row": f"{stage} · {short}, as {a_short} is out",
                "ticket": f"{stage} by {full}, not {a}: {reason}. A new session, which didn't build the work."}
    if tool == builder == "claude":
        return {"waits": False, "step": f"{short} is reading it", "other": "", "row": stage,
                "line": "A new Claude Code is reading it. It didn't build this.",
                "ticket": f"{stage} by {full}, in a new session, which didn't build the work."}
    return None


def done(by: Mapping[str, Any], tool: str, found_nothing: bool) -> str:
    """Who reviewed it, once it's done."""
    of = by.get("of") or tool
    full, a = NAMES[tool][0], NAMES[of][0]
    if tool != of and by.get("why") in ("limit", "asked"):
        limit = f"{a}'s usage limit was reached"
        said = f"Reviewed by {full}, not {a}: {limit if by['why'] == 'limit' else 'you asked for it while ' + limit}."
    elif by.get("waited"):
        said = f"Reviewed by {full}, after waiting for its usage."
    else:
        said = f"Reviewed by {full}."
    return f"{said} It found nothing to fix." if found_nothing else said
