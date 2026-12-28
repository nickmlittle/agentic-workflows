"""Whether work can be built in a project: what the owner is asked, and what the lead is told of it.

Nothing is built in a project before the owner said yes to that, for that one, with exactly the commands
that get a copy ready and check it. Which yes counts is in `decisions`, and what's refused without one in
`workflow`.
"""

from __future__ import annotations

from typing import Any, Mapping

from ae.rules import decisions, workflow

Row = Mapping[str, Any]

COMMANDS = ("setup", "checks", "leaves_out")
SAME = ("repo", *COMMANDS, "network", "into", "lands")  # the rest is what ae saw as it was asked
OFF_AGAIN = "You switched work off in this project."
LONGEST = 2_000  # letters of what a try said, for the lead


def why_not_offered(about: Row) -> str:
    """What's missing in what the owner would say yes to."""
    if not all(isinstance(about.get(name), str) for name in COMMANDS):
        return "Give the setup, the checks and what they leave out as text. If there are none, leave them empty."
    if any("\n" in about[name].strip() for name in ("setup", "checks")):
        return "The setup and the checks are each one line, so that the owner sees all that runs."
    if about["leaves_out"].strip() and not about["checks"].strip():
        return "There are no checks, so they leave nothing out."
    if type(about.get("network")) is not bool:
        return "Say whether the checks need the network with true or false."
    if about.get("lands") not in workflow.LANDS:
        return f"Say where it lands: {' or '.join(workflow.LANDS)}."
    return "" if about.get("repo") and about.get("into") else "Say which repo it's in, and which branch work goes into."


def question(about: Row, on: bool) -> str:
    return f"Have work in {about['repo']} {'got ready and checked this way from now on' if on else 'built from this page'}?"


def options(on: bool) -> list[dict[str, str]]:
    if on:
        return [{"id": decisions.YES, "label": "Yes, from now on"}, {"id": decisions.NO, "label": "No, leave it as it is"}]
    return [{"id": decisions.YES, "label": "Yes, switch it on"}, {"id": decisions.NO, "label": "No, leave it off"}]


def why_not_proposed(on: Mapping[str, Row], repo: str) -> str:
    """Why a lead can't propose work there now. While the checks are being tried it can: work waits for that."""
    yes = on.get(repo)
    if not yes:
        return f"{workflow.OFF_HERE} Offer to switch it on with `offer_work` first."
    return "" if decisions.tried(yes) != decisions.FAILED else f"{_how_it_went(yes)} Nothing new begins here until that's settled."


def told(one: Row) -> str:
    """The owner's answer, for the lead that asked. It comes once the try is over."""
    about = one["about"]
    if one["choices"] != [decisions.YES]:
        return f"The owner said no to having work in {about['repo']} built that way. What was so before still is."
    return f"The owner said yes: work can be built in {about['repo']}. {_commands(about)} {_how_it_went(one)}"


def in_a_line(on: Mapping[str, Row]) -> str:
    """How it is in a project, for its lead."""
    if not on:
        return "Work is switched off in this project, so none can be proposed. `offer_work` asks the owner to switch it on."
    return "\n".join(f"Work is switched on in {repo}. {_commands(yes['about'])} {_how_it_went(yes)}" for repo, yes in on.items())


def _commands(about: Row) -> str:
    said = [f"A fresh copy is got ready with `{about['setup']}`." if about["setup"] else "",
            f"It's checked with `{about['checks']}`." if about["checks"] else "It has no checks.",
            f"They leave out: {about['leaves_out']}" if about["leaves_out"] else ""]
    return " ".join(filter(None, said))


def _how_it_went(yes: Row) -> str:
    how, state = yes["outcome"].get("try") or {}, decisions.tried(yes)
    if state == decisions.TRYING:
        return "ae is trying that once now, and nothing new begins before it's over."
    if state == decisions.PASSED:
        return "ae tried that once, and it passed." if how else ""
    said = f"\nThe end of what it said:\n{how['said'][-LONGEST:]}\n" if how.get("said") else ""
    failed = f"ae tried that once, and it didn't pass, with nothing changed yet. {how.get('why') or ''}{said}".strip()
    return f"{failed} The owner said to go on with it all the same." if state == decisions.ANYWAY else (
        f"{failed} Find out why, and offer other commands with `offer_work`. The owner can also have it tried again, or go on "
        "with it as it is, on the page.")
