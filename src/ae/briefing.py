"""What an agent is told when it's opened. The one place for it."""

from ae import tools


def first_message(tool: tools.Tool, project: str, role: str, ticket: str = "") -> str:
    """Empty when there's nothing to start on yet."""
    if not ticket:
        return ""
    task = "review the work in this folder, and change nothing" if role == "reviewer" else "do it"
    return f"You are the {role} for ticket {ticket}. Read it with `ae ticket show {ticket}`, then {task}."
