"""What an agent is told when it's opened. The one place for it.

How each role works is in the ae-lead skill. This adds what only `ae` knows: the ticket,
and what the owner chose in the settings.
"""

from __future__ import annotations

from ae import skill
from ae.settings import (
    AUTO,
    ProjectSettings,
    load_project,
    load_settings,
    project_notes_path,
)
from ae.tools import OWN_REVIEWER, Tool


def first_message(tool: Tool, project: str, role: str, ticket: str = "") -> str:
    """One line, for a lead, developer, designer or reviewer.

    Raises `AeError` if the tool doesn't have the skill, so ask before making a worktree.
    """
    instructions = skill.path(tool, role)
    chosen = load_project(project) or ProjectSettings()
    lines = [" ".join(line.split()) for line in chosen.check_command.splitlines()]
    checks = ", then ".join(f"`{line}`" for line in lines if line)
    said = [
        f"The work is checked with {checks}."
        if checks
        else "The owner has set no command that checks the work, so look for the repo's own."
    ]
    if chosen.local_main:
        main = " ".join(chosen.local_main.split())
        said.append(f"The work stays on this laptop: its main branch is `{main}`. Push nothing.")
    notes = project_notes_path(project)
    if role == "lead":
        most = load_settings().agents_at_once
        who = "The owner approves every merge."
        if chosen.lead_may_merge_small_fixes and not chosen.local_main:
            who = "You may merge small fixes yourself, and the owner approves the rest."
        said += [
            f"At most {most} developers and designers may be open at once.",
            who,
            f"The project's notes are in {notes}, if there are any yet.",
        ]
        return tool.use_skill(" ".join([f"ae opened you as the lead of {project}.", *said]))

    if notes.exists():
        said.append(f"Read the project's notes too, in {notes}.")
    if role == "developer":
        said.append(_who_reviews(tool))
    task = f"the {role} for ticket {ticket} of {project}"
    if not ticket:
        task = f"the {role} for {project}, with no ticket: the lead will tell you what to do"
    begin = f"ae opened you as {task}. First read {instructions} and follow it."
    return " ".join([begin, *said])


def _who_reviews(tool: Tool) -> str:
    if not tool.can(OWN_REVIEWER):
        return "You can't start a reviewer of your own. Open one with `ae open`."
    reviews = load_settings().for_tool(tool.name).reviews
    wanted = [f"the model {reviews.model}"] if reviews.model != AUTO else []
    wanted += [f"{reviews.effort} effort"] if reviews.effort != AUTO else []
    return f"Start your own reviewer{' with ' if wanted else ''}{' and '.join(wanted)}."
