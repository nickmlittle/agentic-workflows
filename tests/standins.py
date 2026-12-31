"""Stand-ins for the things tests must not really open or call.

Tests get them through the `standin_tool`, `standin_terminal` and `gh` fixtures.
"""

import subprocess
from itertools import count
from pathlib import Path

from ae import status, terminals, tickets, tools
from ae.errors import AeError
from ae.modules import Found
from ae.settings import AUTO


class StandInTool(tools.Tool):
    name = "standin"
    label = "Stand-in tool"
    how_to_install = "It only exists in tests."
    models = (AUTO, "small", "large")
    efforts = (AUTO, "high")

    def __init__(self):
        self.found = Found(Path("standin"), "1.0")
        self.skill_folder = Path.home() / ".standin" / "skills"
        self.reports_allowed = True
        self.limits_allowed = True

    def find(self):
        return self.found

    def reports_status(self, folder):
        return self.can(tools.STATUS) and self.reports_allowed

    def keeps_limits(self, folder):
        return self.can(tools.LIMITS) and self.limits_allowed

    def report(self, event, said):
        thread = said.get("thread", "")
        in_turn = None if thread else True
        return {
            "started": tools.Report(status.READY, session=said.get("session", ""), first=True),
            "asked": tools.Report(status.WORKING, prompted=True, in_turn=True),
            "typed": tools.Report(status.WORKING, prompted=True, heard=True, in_turn=True),
            "answered": tools.Report(
                status.WORKING, question=tools.NONE, heard=True, in_turn=True
            ),
            "helper at work": tools.Report(status.WORKING, question=tools.NONE, in_turn=False),
            "step": tools.Report(thread=thread, question=tools.MAY_COME, in_turn=in_turn),
            "question": tools.Report(thread=thread, question=tools.OPEN, why=said.get("why", "")),
            "step over": tools.Report(thread=thread, question=tools.NONE, in_turn=in_turn),
            "interrupted": tools.Report(status.READY, question=tools.NONE, in_turn=False),
            "finished": tools.Report(
                status.DONE,
                question=tools.NONE,
                alone=said.get("alone", True),
                said=said.get("said", ""),
                in_turn=False,
            ),
            "failed": tools.Report(
                status.NEEDS_YOU, question=tools.NONE, why="had an error", in_turn=False
            ),
            "ended": tools.Report(status.STOPPED),
        }.get(event)

    def start(self, start):
        return self._launch(start, [])

    def resume(self, start, session=""):
        return self._launch(start, ["--resume", session or "last"])

    def _launch(self, start, extra):
        command = ["standin", "--name", start.name, *extra]
        if start.model != AUTO:
            command += ["--model", start.model]
        if start.effort != AUTO:
            command += ["--effort", start.effort]
        if start.permissions == "auto" and not start.reads:
            if not self.can(tools.AUTO_PERMISSIONS):
                raise self.refuse(tools.AUTO_PERMISSIONS)
            command.append("--auto")
        limits = {"STANDIN_LIMITS": str(start.limits)} if self.can(tools.LIMITS) else {}
        if start.reads:
            if not self.can(tools.READ_ONLY):
                raise self.refuse(tools.READ_ONLY)
            command.append("--only-reads")
        return tools.Launch((*command, start.message), start.folder, limits)


class LimitedTool(StandInTool):
    """Can do only what every AI tool must."""

    cannot = {
        tools.AUTO_PERMISSIONS: "Choose 'ask me' in ae setup.",
        tools.STATUS: "Look at its window.",
        tools.OWN_REVIEWER: "Use ae open --role reviewer.",
        tools.LIMITS: "Watch what it merges.",
        tools.READ_ONLY: "Look at the worktree yourself.",
    }


class StandInTerminal(terminals.Terminal):
    name = "standin"
    label = "Stand-in terminal"
    how_to_install = "It only exists in tests."

    def __init__(self):
        self.opened = {}  # id -> Opening
        self.typed = {}  # id -> messages
        self.focused = ""
        self.while_typing = lambda: None
        self._ids = count(1)

    def find(self):
        return Found(Path("standin"), "1.0")

    def open(self, opening):
        window = str(next(self._ids))
        self.opened[window] = opening
        self.typed[window] = []
        return window

    def send(self, window, text):
        self._must_be_open(window)
        self.while_typing()
        self.typed[window].append(text)

    def focus(self, window):
        self._must_be_open(window)
        self.focused = window

    def close(self, window):
        self.opened.pop(window, None)

    def is_open(self, window):
        return window in self.opened

    def _must_be_open(self, window):
        if window not in self.opened:
            raise AeError("That agent isn't open.")


class LimitedTerminal(terminals.Terminal):
    """Can only open things, like a plain terminal."""

    name = "limited"
    label = "Limited terminal"
    how_to_install = "It only exists in tests."
    cannot = {
        terminals.SEND: "Type it yourself.",
        terminals.FOCUS: "Find its tab.",
        terminals.CLOSE: "Close its tab.",
        terminals.SEE: "Look for its tab.",
    }

    def __init__(self):
        self.opened = {}

    def find(self):
        return Found(Path("limited"))

    def open(self, opening):
        window = str(len(self.opened) + 1)
        self.opened[window] = opening
        return window


class MemoryStore(tickets.Store):
    """Only here to show that the shared ticket tests can be passed."""

    def __init__(self, project, settings):
        self.tickets = {}

    def check(self):
        pass

    def open_tickets(self):
        return [ticket for ticket in self.tickets.values() if ticket.status not in tickets.CLOSED]

    def every_ticket(self):
        return [tickets.Kept(one, closed="2030-01-02T00:00:00Z" if one.status in tickets.CLOSED else "") for one in self.tickets.values()]

    def epics(self):
        found = [tickets.Epic(**vars(one), tickets=[each for each in self.tickets.values() if each.parent == one.id])
                 for one in self.tickets.values() if one.type == "epic"]
        return sorted(found, key=lambda one: one.status in tickets.CLOSED)

    def show(self, ticket):
        if ticket not in self.tickets:
            raise AeError(f"There's no ticket {ticket}.")
        return self.tickets[ticket]

    def new(self, draft):
        draft.check()
        for other in (draft.parent, *draft.blocked_by):
            if other:
                self.show(other)
        ticket = tickets.Ticket(**vars(draft), id=str(len(self.tickets) + 1))
        self.tickets[ticket.id] = ticket
        return ticket

    def comment(self, ticket, text):
        comment = tickets.Comment(text, "2030-01-01T00:00:00Z")
        self.show(ticket).comments.append(comment)

    def set_status(self, ticket, status):
        tickets.check_status(status)
        tickets.check_not_dropped(status)
        self.show(ticket).status = status

    def drop(self, ticket, reason, replaced_by=()):
        why = tickets.why_dropped(ticket, reason, replaced_by)
        for other in replaced_by:
            self.show(other)
        self.comment(ticket, why)
        self.show(ticket).status = "dropped"

    def edit(self, ticket, changes):
        changes.check()
        found = self.show(ticket)
        level = changes.new_level(found)  # before anything changes, as it may refuse
        found.blocked_by = changes.still_blocked_by(found)
        found.parent = "" if changes.no_parent else found.parent
        for name in ("title", "text", "type", "priority", "touches"):
            if getattr(changes, name) is not None:
                setattr(found, name, getattr(changes, name))
        if level is not None:
            found.level, found.why = level

    def link(self, ticket, parent="", blocked_by=()):
        found = self.show(ticket)
        for other in (parent, *blocked_by):
            if other:
                self.show(other)
        found.parent = parent or found.parent
        found.blocked_by = tuple(dict.fromkeys((*found.blocked_by, *blocked_by)))


class StandInGh:
    """Answers `gh` as told, and fails the test on any call it wasn't told about.

    gh.when("auth", "status", code=1, stderr="not signed in")
    gh.when("issue", "create", answer=lambda args, text: "https://...")
    """

    def __init__(self):
        self.calls = []  # (arguments, what it was given to read)
        self._answers = []

    def when(self, *start, stdout="", stderr="", code=0, answer=None):
        """The latest answer whose words match the start of the call is used."""
        self._answers.insert(0, (start, stdout, stderr, code, answer))

    def run(self, args, text):
        args = tuple(args)
        self.calls.append((args, text))
        for start, stdout, stderr, code, answer in self._answers:
            if args[: len(start)] == start:
                out = answer(args, text) if answer else stdout
                return subprocess.CompletedProcess(("gh", *args), code, out, stderr)
        raise AssertionError(f"The test didn't say how to answer: gh {' '.join(args)}")
