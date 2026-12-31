"""Whether work can be built in a project: what the owner is asked, and what the lead is told of it.

Nothing is built in a project before the owner said yes to that, for that one, with exactly the commands
that get a copy ready and check it. Which yes counts is in `decisions`, and what's refused without one in
`workflow`.
"""

from __future__ import annotations

from typing import Any, Iterable, Mapping

from ae.rules import decisions, workflow

Row = Mapping[str, Any]

COMMANDS = ("setup", "checks", "leaves_out")
# How the project's app is started for agents to look at, on the same yes. Empty where it has no screen yet.
APP = ("page_command", "page_address", "page_files", "page_setup")
SAME = ("repo", *COMMANDS, *APP, "into", "lands")  # the rest is what ae saw as it was asked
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
    app = {name: about.get(name, "") for name in APP}
    if not all(isinstance(one, str) and "\n" not in one.strip() for one in app.values()):
        return "How the app starts is given as text, each on one line, so that the owner sees all that runs."
    if app["page_command"].strip():
        if not app["page_address"].strip():
            return "Give the address where the app answers, with its port."
        if not app["page_files"].strip():
            return "Name the files the app needs: nothing else of the project goes to the browser."
    if about.get("lands") not in workflow.LANDS:
        return f"Say where it lands: {' or '.join(workflow.LANDS)}."
    return "" if about.get("repo") and about.get("into") else "Say which repo it's in, and which branch work goes into."


def app_changed(about: Row, before: Row | None) -> bool:
    """Whether what starts the app, or what goes into the browser, is another than the owner said yes to."""
    was = (before or {}).get("about", {})
    return bool(was.get("page_command")) and any(was.get(name, "") != about.get(name, "") for name in APP)


def question(about: Row, on: bool, before: Row | None = None) -> str:
    repo = about["repo"]
    if about.get("page_command"):
        if not on:
            return f"Set up {repo}?"
        if app_changed(about, before):
            return f"Start {repo}'s app the new way?"
        if not (before or {}).get("about", {}).get("page_command"):
            return f"Let agents see {repo}'s app?"
    return f"Have work in {repo} {'got ready and checked this way from now on' if on else 'built from this page'}?"


def options(on: bool, about: Row | None = None, before: Row | None = None) -> list[dict[str, str]]:
    if about and about.get("page_command"):
        if app_changed(about, before):
            return [{"id": decisions.YES, "label": "Yes, use it from now"}, {"id": decisions.NO, "label": "No, keep the old one"}]
        if not on or not (before or {}).get("about", {}).get("page_command"):
            no = "No, leave it off" if not on else "No, not now"
            return [{"id": decisions.YES, "label": "Yes, set it up"}, {"id": decisions.NO, "label": no}]
    if on:
        return [{"id": decisions.YES, "label": "Yes, from now on"}, {"id": decisions.NO, "label": "No, leave it as it is"}]
    return [{"id": decisions.YES, "label": "Yes, switch it on"}, {"id": decisions.NO, "label": "No, leave it off"}]


def why_plan_waits(on: Mapping[str, Row], offers: Iterable[Row] = ()) -> str:
    """Why a plan can't be agreed yet: agents have to be able to see the app. Empty where it can. A laptop that can't
    take pictures holds nothing up. `offers` are the set-up questions that wait for the owner."""
    for repo, yes in on.items():
        state = decisions.seeing(yes)
        if state == decisions.FAILED:
            return f"Agents can't see {repo}'s app, so the plan can't be agreed yet. It can once a picture is taken."
        if state == decisions.TRYING:
            return f"ae is checking that agents can see {repo}'s app. The plan can be agreed once it has a picture."
    for one in offers:
        about, before = one["about"], (on.get(one["about"]["repo"]) or {}).get("about", {})
        if about.get("page_command") and any(before.get(name, "") != about.get(name, "") for name in APP):
            return f"Answer “{one['question']}” first: agents have to see the app before a plan is agreed."
    return ""


def at_planning(on: Mapping[str, Row]) -> str:
    """What the lead is told about the app as it plans."""
    for yes in on.values():
        state = decisions.seeing(yes)
        if state == decisions.TRYING:
            return ("ae is checking that agents can see the app. The owner can't agree to the plan until it has a "
                    "picture.")
        if state == decisions.FAILED:
            return f"{_app_went(yes)} The owner can't agree to the plan until a picture is taken."
    if on and not any(yes["about"].get("page_command") for yes in on.values()):
        return ("No app is set up for agents to see in this project. If it has a screen now, offer it with "
                "`offer_work` before you go on.")
    return ""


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
            f"They leave out: {about['leaves_out']}" if about["leaves_out"] else "",
            f"Agents see its app, started with `{about['page_command']}`." if about.get("page_command") else
            "Its app isn't set up for agents to see: if it has a screen, offer that with `offer_work`."]
    return " ".join(filter(None, said))


def _how_it_went(yes: Row) -> str:
    return " ".join(filter(None, [_checks_went(yes), _app_went(yes)]))


def _app_went(yes: Row) -> str:
    state = decisions.seeing(yes)
    if not state:
        return ""
    how = yes["outcome"].get("see") or {}
    if state == decisions.TRYING:
        return "ae is taking a first picture of the app now."
    if state == decisions.PASSED:
        return "ae took a picture of the app."
    said = f"\nThe end of what it said:\n{how['said'][-LONGEST:]}\n" if how.get("said") else ""
    return (f"ae couldn't take a picture of the app. {how.get('why') or ''}{said}".strip() + (
        " Find out why, and offer what's right with `offer_work`, or ask the owner to press Try again."
        if state == decisions.FAILED else ""))


def _checks_went(yes: Row) -> str:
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
