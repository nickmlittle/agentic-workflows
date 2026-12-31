"""Tickets as GitHub Issues, through `gh`.

Type, priority and status are plain labels, and a closed issue is done, or dropped if it
has that label and wasn't closed as completed. What a ticket touches is the last line of
its text. The rest is GitHub's own: sub-issues for the parent, and "blocked by".
"""

from __future__ import annotations

import json
import re
import time
from contextlib import contextmanager
from dataclasses import dataclass, replace
from typing import Any, Iterator

from ae import files, process, tickets
from ae.errors import AeError, MadeInPart
from ae.settings import ProjectSettings, data_dir

NO_SWITCH = "ae won't switch to files. Check `gh auth status`, then try again."
NOT_SIGNED_IN = 4  # gh's exit code for it
TOUCHES = "**Touches:** "
WHY_RISKY = "**Risky:** "
REASONS = {"done": "completed", "dropped": "not_planned"}  # GitHub's, for closing an issue
PATIENCE = 60.0  # seconds to wait for another ae to finish changing a ticket
A_LOOK = 4.0  # seconds to look for tickets that are there already
A_LONG_LOOK = 60  # seconds, to read every ticket, hundreds of them at times

ISSUE = """
    id number title body state stateReason repository { nameWithOwner }
    labels(first: 100) { nodes { name } }
    parent { id number repository { nameWithOwner } }
    blockedBy(first: 100) { nodes { id number repository { nameWithOwner } } }
"""
REPOSITORY = """query($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    visibility hasIssuesEnabled viewerPermission isArchived
    issues(first: 1) { nodes { number } pageInfo { hasNextPage endCursor } }
  }
}"""
ALREADY_THERE = """query($owner: String!, $name: String!, $beside: String!) {
  itself: repository(owner: $owner, name: $name) { ...found }
  beside: repository(owner: $owner, name: $beside) { ...found }
}
fragment found on Repository {
  nameWithOwner visibility hasIssuesEnabled viewerPermission isArchived
  ever: issues { totalCount } open: issues(states: OPEN) { totalCount }
}"""
OPEN_ISSUES = """query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    issues(first: 100, after: $after, states: OPEN,
           orderBy: { field: CREATED_AT, direction: ASC }) {
      nodes { %s } pageInfo { hasNextPage endCursor }
    }
  }
}""" % ISSUE
OPEN_WITH_COMMENTS = OPEN_ISSUES.replace(ISSUE, ISSUE + "    comments(last: 100) { totalCount nodes { body createdAt } }\n")
EVERY_ISSUE = OPEN_WITH_COMMENTS.replace("states: OPEN", "states: [OPEN, CLOSED]").replace(
    "stateReason ", "stateReason createdAt closedAt ")
BENEATH = """
    subIssues(first: 100) { nodes {
      number title state stateReason repository { nameWithOwner } labels(first: 50) { nodes { name } }
    } }
"""  # GitHub lets an issue have no more than 100
EPICS = """query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    open: issues(first: 20, after: $after, states: OPEN, labels: ["epic"],
                 orderBy: { field: CREATED_AT, direction: ASC }) {
      nodes { %s } pageInfo { hasNextPage endCursor }
    }
    closed: issues(first: 20, states: CLOSED, labels: ["epic"],
                   orderBy: { field: UPDATED_AT, direction: DESC }) { nodes { %s } }
  }
}""" % (ISSUE + BENEATH, ISSUE + BENEATH)
ONE_ISSUE = """query($owner: String!, $name: String!, $number: Int!) {
  repository(owner: $owner, name: $name) { issue(number: $number) { %s } }
}""" % ISSUE
COMMENTS = """query($owner: String!, $name: String!, $number: Int!, $after: String) {
  repository(owner: $owner, name: $name) { issue(number: $number) {
    comments(first: 100, after: $after) {
      nodes { body createdAt } pageInfo { hasNextPage endCursor }
    }
  } }
}"""
SET_PARENT = """mutation($issue: ID!, $other: ID!) {
  addSubIssue(input: { issueId: $other, subIssueId: $issue, replaceParent: true }) {
    clientMutationId
  }
}"""
WAIT_FOR = """mutation($issue: ID!, $other: ID!) {
  addBlockedBy(input: { issueId: $issue, blockingIssueId: $other }) { clientMutationId }
}"""
NO_PARENT = """mutation($issue: ID!, $other: ID!) {
  removeSubIssue(input: { issueId: $other, subIssueId: $issue }) { clientMutationId }
}"""
STOP_WAITING_FOR = """mutation($issue: ID!, $other: ID!) {
  removeBlockedBy(input: { issueId: $issue, blockingIssueId: $other }) { clientMutationId }
}"""


@dataclass(frozen=True)
class Found:
    """Tickets that were on GitHub before ae was."""

    repo: str
    open: int
    public: bool  # strangers can write there, and agents would read it

    @property
    def label(self) -> str:
        return f"GitHub Issues in {self.repo} ({self.open or 'none'} open)"


def already_there(repo: str) -> Found | None:
    """The tickets of the project whose code is in `repo`: in `<repo>-tickets`, or its own issues.

    It only looks, and not for long. None too if GitHub can't be asked. A private one goes first.
    """
    try:
        found = _look_for(repo, time.monotonic() + A_LOOK)
    except (AeError, OSError, ValueError, LookupError, TypeError, AttributeError):
        return None  # no gh, not signed in, no answer, or one that makes no sense
    return next((one for one in found if not one.public), found[0] if found else None)


def _look_for(repo: str, until: float) -> list[Found]:
    itself, beside = _both(repo, until)
    now = itself["nameWithOwner"] if itself else repo
    besides = [beside]
    if now.lower() != repo.lower():  # it was renamed or moved, and its tickets maybe too
        besides.insert(0, _both(now, until)[1])
    # GitHub also follows an old name to wherever that went, which may be someone else's.
    owner = now.split("/")[0]
    names = {f"{owner}/{one.split('/')[1]}-tickets".lower() for one in (now, repo)}
    there = [one for one in besides if one and one["nameWithOwner"].lower() in names]
    there.append(itself)
    return [
        Found(one["nameWithOwner"], one["open"]["totalCount"], one["visibility"] == "PUBLIC")
        for one in there
        if one and not _why_not(one, "")
        # Every repo can have issues. One made for tickets counts before it has any, if private.
        and (one["ever"]["totalCount"] or one is not itself and one["visibility"] != "PUBLIC")
    ]


def _both(repo: str, until: float) -> tuple[Any, Any]:
    """What GitHub says of a repo and the one for its tickets. None for one that can't be seen."""
    owner, name = repo.split("/")
    variables = {"owner": owner, "name": name, "beside": f"{name}-tickets"}
    done = process.run(
        ["gh", "api", "graphql", "--input", "-"],
        text=json.dumps({"query": ALREADY_THERE, "variables": variables}),
        timeout=max(0.1, until - time.monotonic()),
    )
    # gh fails if either isn't there, and still gives the other.
    data = json.loads(done.stdout)["data"]
    return data["itself"], data["beside"]


def _why_not(repository: dict[str, Any], repo: str) -> str:
    """Why tickets can't be kept there. Empty if they can."""
    if not repository["hasIssuesEnabled"]:
        return f"Issues are switched off in {repo}."
    if repository["isArchived"]:
        return f"{repo} is archived, so its issues can't change."
    if repository["viewerPermission"] in (None, "READ"):
        return f"You can read {repo} but not change its issues."
    return ""


class Unanswered(AeError):
    """GitHub gave no clear no, so it may have done what it was asked."""

    @property
    def reason(self) -> str:
        return str(self).partition(": ")[2]


class GitHubIssues(tickets.Store):
    def __init__(self, project: str, settings: ProjectSettings) -> None:
        self.repo = settings.tickets_repo
        if not re.fullmatch(r"[\w-]+/(?!\.\.?$)[\w.-]+", self.repo, re.ASCII):
            raise AeError(
                f"{self.repo!r} isn't a GitHub repo for tickets.",
                f"Set tickets_repo to owner/name in {project}'s settings.",
            )

    def check(self) -> None:
        self._look_at_repo()

    def setup_question(self) -> str:
        question = f"May AI tools read and write issues in {self.repo}?"
        if self._look_at_repo()["visibility"] != "PUBLIC":
            return question
        return (
            f"{self.repo} is public, so anyone can read its tickets, and usually "
            f"add their own and comment, which agents will read too. A private repo, or files, would keep them private.\n{question}"
        )

    def open_tickets(self) -> list[tickets.Ticket]:
        issues = self._every(OPEN_ISSUES, lambda repository: repository["issues"])
        return [_ticket(issue) for issue in issues]

    def open_with_comments(self) -> list[tickets.Ticket]:
        issues = self._every(OPEN_WITH_COMMENTS, lambda repository: repository["issues"])
        return [self._commented(issue) for issue in issues]

    def every_ticket(self) -> list[tickets.Kept]:
        issues = self._every(EVERY_ISSUE, lambda repository: repository["issues"], until=time.monotonic() + A_LONG_LOOK)
        return [tickets.Kept(self._commented(issue), issue["createdAt"] or "", issue["closedAt"] or "") for issue in issues]

    def _commented(self, issue: dict[str, Any]) -> tickets.Ticket:
        ticket, comments = _ticket(issue), issue["comments"]
        if comments["totalCount"] > len(comments["nodes"]):
            return self.show(ticket.id)
        return replace(ticket, comments=_comments(comments["nodes"]))

    def epics(self) -> list[tickets.Epic]:
        closed: list[dict[str, Any]] = []

        def part(repository: dict[str, Any]) -> dict[str, Any]:
            closed[:] = repository["closed"]["nodes"]
            return repository["open"]

        found = self._every(EPICS, part, until=time.monotonic() + A_LOOK)
        return [_epic(issue) for issue in (*found, *closed)]

    def show(self, ticket: str) -> tickets.Ticket:
        found = _ticket(self._find(ticket))
        comments = self._every(
            COMMENTS, lambda repository: repository["issue"]["comments"], number=int(ticket)
        )
        found.comments = _comments(comments)
        return found

    def glance(self, ticket: str) -> tickets.Ticket:
        return _ticket(self._find(ticket, within=A_LOOK))

    def new(self, draft: tickets.Draft) -> tickets.Ticket:
        draft.check()
        links = [(SET_PARENT, draft.parent)] if draft.parent else []
        links += [(WAIT_FOR, other) for other in dict.fromkeys(draft.blocked_by)]
        found = self._look_up(links)
        labels = [draft.type, draft.priority]
        if draft.status not in tickets.CLOSED:
            labels.append(draft.status)
        text, touches, why = _unix(draft.text), draft.touches.strip(), draft.why.strip()
        if draft.level == tickets.RISKY:
            labels.append(draft.level)
        made = self._write(
            "POST",
            "",
            {"title": draft.title.strip(), "body": _with_why(_join(text, touches), why), "labels": labels},
        )
        ticket = str(made["number"])
        # Not looked up again: GitHub may take a moment to show what it has just made.
        try:
            self._check_labels(made, labels)
            self._change_links(made["node_id"], found)
            if draft.status == "done":
                self._write("PATCH", f"/{ticket}", {"state": "closed"})
        except AeError as error:
            raise MadeInPart(
                f"Ticket {ticket} was made, but something after that failed: {error}",
                f"Don't make it again. See what's missing with `ae ticket show {ticket}`.",
                ticket,
            ) from error
        return tickets.Ticket(**{**vars(draft), "text": text, "touches": touches, "why": why}, id=ticket)

    def comment(self, ticket: str, text: str) -> None:
        self._find(ticket)  # GitHub would also accept a pull request's number
        self._write("POST", f"/{ticket}/comments", {"body": _unix(text)})

    def set_status(self, ticket: str, status: str) -> None:
        tickets.check_status(status)
        tickets.check_not_dropped(status)
        self._set_status(ticket, status)

    def drop(self, ticket: str, reason: str, replaced_by: tuple[str, ...] = ()) -> None:
        why = tickets.why_dropped(ticket, _unix(reason), replaced_by)
        for other in replaced_by:
            self._find(other)
        self.comment(ticket, why)  # first, so that none is ever dropped without a reason
        try:
            self._set_status(ticket, "dropped")
        except AeError as error:
            raise AeError(
                f"The reason is on ticket {ticket}, but something after that failed: {error}",
                f"See if it's dropped with `ae ticket show {ticket}`. If not, try again.",
            ) from error

    def _set_status(self, ticket: str, status: str) -> None:
        with self._one_at_a_time():
            issue = self._find(ticket)
            labels = _without(_labels(issue), tickets.STATUSES)
            if status != "done":
                labels.append(status)
            change: dict[str, Any] = {"labels": labels}
            is_closed = issue["state"] == "CLOSED"
            opens = False
            if status not in tickets.CLOSED:
                if is_closed:
                    change["state"] = "open"
            elif not is_closed or _ticket(issue).status != status:
                why = REASONS[status]
                change.update(state="closed", state_reason=why)
                # GitHub ignores a new reason for an issue that's closed already.
                opens = is_closed and issue["stateReason"] != why.upper()
            try:
                if opens:
                    self._write("PATCH", f"/{ticket}", {"state": "open"})
                made = self._write("PATCH", f"/{ticket}", change)
            except AeError as error:
                if not opens:
                    raise
                raise AeError(
                    f"Ticket {ticket} has to be opened again to change why it's closed, "
                    f"and may still be open: {error}",
                    f"Try again, and look with `ae ticket show {ticket}`.",
                ) from error
            self._check_labels(made, labels)

    def edit(self, ticket: str, changes: tickets.Changes) -> None:
        changes.check()
        with self._one_at_a_time():
            issue = self._find(ticket)
            changes.still_blocked_by(_ticket(issue))
            links = [(NO_PARENT, issue["parent"])] if changes.no_parent and issue["parent"] else []
            links += [
                (STOP_WAITING_FOR, other)
                for other in issue["blockedBy"]["nodes"]
                if other and _reference(issue, other) in changes.not_blocked_by
            ]
            change = _what_changes(issue, changes, changes.new_level(_ticket(issue)))
            written = False
            try:
                if change:
                    made = self._write("PATCH", f"/{ticket}", change)
                    written = True
                    self._check_labels(made, change.get("labels", []))
                for query, other in links:
                    self._change_links(issue["id"], [(query, other["id"])])
                    written = True
            except AeError as error:
                if not written:
                    raise
                raise AeError(
                    f"Part of the change to ticket {ticket} was made, but not all: {error}",
                    f"See what's missing with `ae ticket show {ticket}`.",
                ) from error

    def link(self, ticket: str, parent: str = "", blocked_by: tuple[str, ...] = ()) -> None:
        tickets.check_link(ticket, parent, blocked_by)
        issue = self._find(ticket)
        now = _ticket(issue)
        wanted = [(SET_PARENT, parent)] if parent and parent != now.parent else []
        for other in dict.fromkeys(blocked_by):
            if other not in now.blocked_by:
                wanted.append((WAIT_FOR, other))
        self._change_links(issue["id"], self._look_up(wanted))

    @contextmanager
    def _one_at_a_time(self) -> Iterator[None]:
        """GitHub takes an issue's labels and text only whole.

        So two agents on this laptop that read, change and write them back must take turns.
        """
        path = data_dir() / "locks" / f"{self.repo.lower().replace('/', '~')}.lock"
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with files.lock(path, PATIENCE) as held:
                if not held:
                    raise AeError(
                        f"Another ae is still changing a ticket in {self.repo}.",
                        "Nothing was changed. Try again in a moment.",
                    )
                yield
        except OSError as error:
            raise AeError(f"Can't use {path}: {error}") from error

    def _look_up(self, links: list[tuple[str, str]]) -> list[tuple[str, str]]:
        """Swap ticket numbers for GitHub's ids, before anything is written."""
        return [(change, self._find(other)["id"]) for change, other in links]

    def _change_links(self, issue: str, links: list[tuple[str, str]]) -> None:
        for change, other in links:
            self._call("graphql", query=change, variables={"issue": issue, "other": other})

    def _look_at_repo(self) -> dict[str, Any]:
        repository = self._ask(REPOSITORY, within=process.QUICK)
        problem = _why_not(repository, self.repo)
        if problem:
            raise AeError(problem)
        return repository

    def _find(self, ticket: str, within: float | None = None) -> dict[str, Any]:
        if not re.fullmatch(r"[1-9][0-9]{0,8}", ticket):
            raise self._no_ticket(ticket)
        return self._ask(ONE_ISSUE, within=within, number=int(ticket))["issue"]

    def _no_ticket(self, ticket: object) -> AeError:
        return AeError(
            f"There's no ticket {ticket} in {self.repo}.", "See them with `ae ticket list`."
        )

    def _every(self, query: str, part: Any, until: float | None = None, **variables: Any) -> list[dict[str, Any]]:
        """`until` is when to give up, however many pages there are."""
        items: list[dict[str, Any]] = []
        after = None
        while True:
            within = None if until is None else until - time.monotonic()
            if within is not None and within <= 0:
                raise AeError(f"{self.repo} has too much to read in that time.")
            page = part(self._ask(query, within=within, after=after, **variables))
            items += page["nodes"]
            if not page["pageInfo"]["hasNextPage"]:
                return items
            after = page["pageInfo"]["endCursor"]

    def _ask(self, query: str, within: float | None = None, **variables: Any) -> dict[str, Any]:
        owner, name = self.repo.split("/")
        variables = {"owner": owner, "name": name, **variables}
        answer = self._call("graphql", within=within, query=query, variables=variables)
        return answer["data"]["repository"]

    def _write(self, method: str, path: str, change: dict[str, Any]) -> dict[str, Any]:
        """Change an issue. Only a POST makes something new, so only it can make two."""
        try:
            return self._call("--method", method, f"repos/{self.repo}/issues{path}", **change)
        except Unanswered as error:
            if method != "POST":
                raise
            look = f"ae ticket show {path.split('/')[1]}" if path else "ae ticket list"
            raise AeError(
                f"It may have gone through, but GitHub's answer got lost: {error.reason}",
                f"Look with `{look}` before trying again. {NO_SWITCH}",
            ) from error

    def _call(self, *args: str, within: float | None = None, **payload: Any) -> dict[str, Any]:
        """Everything goes in as JSON, so no text can be taken for an option or a file.

        `within` is how many seconds to wait. Only for a look: a change may still go through.
        """
        try:
            done = process.run(["gh", "api", *args, "--input", "-"], text=json.dumps(payload), timeout=within)
        except AeError as error:
            raise AeError(str(error), NO_SWITCH) from error
        try:
            answer = json.loads(done.stdout)
        except ValueError:
            answer = None
        errors = answer.get("errors") if isinstance(answer, dict) else None
        if errors and errors[0].get("path") == ["repository", "issue"]:
            if errors[0].get("type") == "NOT_FOUND":
                raise self._no_ticket(payload["variables"]["number"])
        if done.returncode or errors or not isinstance(answer, dict):
            reason = done.stderr.strip() or "its answer made no sense."
            refused = done.returncode == NOT_SIGNED_IN or re.search(r"HTTP 4\d\d", reason)
            raise (AeError if refused else Unanswered)(
                f"GitHub didn't do that: {reason}", NO_SWITCH
            )
        return answer

    def _check_labels(self, issue: dict[str, Any], wanted: list[str]) -> None:
        """GitHub leaves labels out without a word when someone may not set them."""
        kept = {label["name"].lower() for label in issue["labels"]}
        missing = [name for name in wanted if name.lower() not in kept]
        if missing:
            raise AeError(
                f"GitHub left out these labels: {', '.join(missing)}.",
                f"Ask for write access to {self.repo}.",
            )


def _labelled(issue: dict[str, Any], choices: tuple[str, ...]) -> str:
    names = [name.lower() for name in _labels(issue)]
    return next((choice for choice in choices if choice in names), "")


def _status(issue: dict[str, Any]) -> str:
    # Neither the label nor the reason is enough: people close and open issues by hand too.
    if issue["state"] == "CLOSED":
        return "dropped" if _labelled(issue, ("dropped",)) and issue["stateReason"] != "COMPLETED" else "done"
    return _labelled(issue, tuple(one for one in tickets.STATUSES if one != "dropped"))


def _epic(issue: dict[str, Any]) -> tickets.Epic:
    epic = _ticket(issue)
    return tickets.Epic(**vars(epic), tickets=[
        tickets.Ticket(id=_reference(issue, one), title=one["title"], type=_labelled(one, tickets.TYPES), level=_level(one),
                       status=_status(one), parent=epic.id)
        for one in issue["subIssues"]["nodes"]])


def _level(issue: dict[str, Any]) -> str:
    return _labelled(issue, (tickets.RISKY,)) or tickets.EVERYDAY


def _without_why(issue: dict[str, Any]) -> tuple[str, str]:
    """A risky ticket's body without the line that says why, and what that line says."""
    body = _unix(issue["body"])
    if _level(issue) != tickets.RISKY:
        return body, ""
    lines = body.split("\n")
    written = [number for number, line in enumerate(lines) if line.startswith(WHY_RISKY)]
    if not written:
        return body, ""
    why = lines.pop(written[-1])[len(WHY_RISKY) :].strip()
    number = written[-1]
    if 0 < number < len(lines) and not lines[number - 1] and not lines[number]:
        del lines[number]
    return "\n".join(lines).strip("\n"), why


def _with_why(body: str, why: str) -> str:
    """With that line before the one for what it touches, which stays last."""
    if not why:
        return body
    text, _, last = body.rpartition("\n")
    if last.startswith(TOUCHES):
        return "\n\n".join(part for part in (text.strip("\n"), WHY_RISKY + why, last) if part)
    return "\n\n".join(part for part in (body, WHY_RISKY + why) if part)


def _ticket(issue: dict[str, Any]) -> tickets.Ticket:
    body, why = _without_why(issue)
    text, touches = _split(body)
    return tickets.Ticket(
        id=str(issue["number"]),
        title=issue["title"],
        text=text,
        type=_labelled(issue, tickets.TYPES),
        priority=_labelled(issue, tickets.PRIORITIES),
        status=_status(issue),
        touches=touches,
        level=_level(issue),
        why=why,
        parent=_reference(issue, issue["parent"]) if issue["parent"] else "",
        blocked_by=tuple(
            _reference(issue, other) for other in issue["blockedBy"]["nodes"] if other
        ),
    )


def _comments(nodes: list[dict[str, Any]]) -> list[tickets.Comment]:
    return [tickets.Comment(_unix(one["body"]), one["createdAt"]) for one in nodes]


def _what_changes(
    issue: dict[str, Any], changes: tickets.Changes, level: tuple[str, str] | None
) -> dict[str, Any]:
    """The parts of an issue to send. GitHub leaves the others as they are."""
    change: dict[str, Any] = {}
    if changes.title is not None:
        change["title"] = changes.title.strip()
    if changes.text is not None or changes.touches is not None or level:
        body, why = _without_why(issue)
        if changes.text is not None or changes.touches is not None:
            body = _new_body(body, changes.text, changes.touches)
        change["body"] = _with_why(body, level[1] if level else why)
    labels = _labels(issue)
    for value, choices in (
        (changes.type, tickets.TYPES),
        (changes.priority, tickets.PRIORITIES),
    ):
        if value is not None:
            labels = change["labels"] = [*_without(labels, choices), value]
    if level:
        risky = [level[0]] if level[0] == tickets.RISKY else []
        change["labels"] = [*_without(labels, (tickets.RISKY,)), *risky]
    return change


def _new_body(body: str, text: str | None, touches: str | None) -> str:
    if text is not None:
        # A new text may bring its own line for what it touches. Two could disagree.
        kept = _split(body)[1]
        body = _unix(text)
        if not _split(body)[1]:
            body = _join(body, kept)
    if touches is None:
        return body
    touches = touches.strip()
    lines = body.split("\n")
    written = [number for number, line in enumerate(lines) if line.startswith(TOUCHES)]
    if not written:
        return _join(body, touches)
    if touches:
        # The one that counts when it's read: see `_split`.
        lines[written[-1] if written[-1] == len(lines) - 1 else written[0]] = TOUCHES + touches
        return "\n".join(lines)
    for number in reversed(written):
        del lines[number]
        if 0 < number < len(lines) and not lines[number - 1] and not lines[number]:
            del lines[number]  # one empty line is enough between what's left
    return "\n".join(lines).strip("\n")


def _join(text: str, touches: str) -> str:
    return "\n\n".join(part for part in (text, touches and TOUCHES + touches) if part)


def _without(labels: list[str], choices: tuple[str, ...]) -> list[str]:
    return [name for name in labels if name.lower() not in choices]


def _labels(issue: dict[str, Any]) -> list[str]:
    return [label["name"] for label in issue["labels"]["nodes"]]


def _reference(issue: dict[str, Any], other: dict[str, Any]) -> str:
    """A number, with the repo in front when it's a different one."""
    repo = other["repository"]["nameWithOwner"]
    same = repo == issue["repository"]["nameWithOwner"]
    return str(other["number"]) if same else f"{repo}#{other['number']}"


def _split(body: str) -> tuple[str, str]:
    """The text, and what the ticket touches."""
    lines = body.split("\n")
    if lines[-1].startswith(TOUCHES):
        return "\n".join(lines[:-1]).strip("\n"), lines[-1][len(TOUCHES) :].strip()
    # People may write that line anywhere. Then it stays in the text too.
    found = next((line for line in lines if line.startswith(TOUCHES)), TOUCHES)
    return body, found[len(TOUCHES) :].strip()


def _unix(text: str | None) -> str:
    return (text or "").replace("\r\n", "\n").replace("\r", "\n").strip("\n")


MODULE = GitHubIssues
