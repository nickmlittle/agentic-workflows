"""A small GitHub that answers the `gh api` calls the ticket store makes.

The shapes and errors are copied from real read-only calls and GitHub's documentation.
"""

import json
import re
import subprocess
import threading
import time
from types import SimpleNamespace

REPO = "someone/shop-tickets"


class FakeGitHub:
    def __init__(self):
        self.issues = {}  # number -> issue
        self.info = {
            "visibility": "PRIVATE",
            "hasIssuesEnabled": True,
            "viewerPermission": "WRITE",
            "isArchived": False,
        }
        self.calls = []  # (method, path, payload)
        self.page = 100  # no more than this many at a time
        self.drops_labels = False
        self.broken = {}  # method or mutation -> what gh says
        self.loses_replies = False  # what's broken still happens, but gh doesn't hear of it
        self.travel = 0  # seconds an answer to a question takes to arrive, already out of date
        self._lock = threading.Lock()

    @property
    def writes(self):
        return [call for call in self.calls if call[0] != "query"]

    def add(self, title, body="", labels=(), closed=False):
        number = len(self.issues) + 1
        self.issues[number] = SimpleNamespace(
            number=number,
            title=title,
            body=body,
            labels=list(labels),
            state="CLOSED" if closed else "OPEN",
            reason="COMPLETED" if closed else None,
            parent=None,
            blocked_by=[],
            comments=[],
        )
        return self.issues[number]

    def run(self, args, text):
        assert args[0] == "api" and list(args[-2:]) == ["--input", "-"], args
        payload = json.loads(text)
        with self._lock:
            if args[1] == "graphql":
                reply = self._graphql(payload["query"], payload["variables"])
            else:
                assert args[1] == "--method"
                return self._rest(args[2], args[3], payload)
        time.sleep(self.travel)
        return reply

    def _reply(self, answer, error=""):
        said = f"gh: {error}\n" if error else ""
        return subprocess.CompletedProcess("gh", bool(error), json.dumps(answer), said)

    def _graphql(self, query, variables):
        mutation = re.search(r"(add|remove)\w+(?=\()", query)
        kind = mutation.group() if mutation else "query"
        self.calls.append((kind, "", variables))
        if kind in self.broken:
            return subprocess.CompletedProcess("gh", 1, "", self.broken[kind])
        if kind.startswith("remove"):
            return self._unlink(kind, query, variables)
        if mutation:
            given = {  # which issue each of the mutation's own names stands for
                name: self.issues[int(variables[variable][2:])]
                for name, variable in re.findall(r"(\w+Id): \$(\w+)", query)
            }
            if kind == "addSubIssue":
                assert "replaceParent: true" in query
                given["subIssueId"].parent = given["issueId"].number
            else:
                waiting, other = given["issueId"].blocked_by, given["blockingIssueId"].number
                assert other not in waiting, "GitHub refuses a repeat"
                waiting.append(other)
            return self._reply({"data": {kind: {"clientMutationId": None}}})
        if f"{variables['owner']}/{variables['name']}" != REPO:
            return self._missing(["repository"], "Could not resolve to a Repository.")
        after = int(variables.get("after") or 0)
        if "issue(" in query:
            issue = self.issues.get(variables["number"])
            if issue is None:
                return self._missing(["repository", "issue"], "Could not resolve to an Issue.")
            found = self._issue(issue)
            if "comments(" in query:
                found["comments"] = self._some(issue.comments, after)
            return self._reply({"data": _only_asked({"repository": {"issue": found}}, query)})
        if "subIssues(" in query:
            epics = [self._epic(one) for one in self.issues.values() if "epic" in [name.lower() for name in one.labels]]
            both = {state: [one for one in epics if one["state"] == state.upper()] for state in ("open", "closed")}
            repository = {"open": self._some(both["open"], after), "closed": {"nodes": both["closed"][::-1][:20]}}
            return self._reply({"data": _only_asked({"repository": repository}, query)})
        states = ("OPEN",) if "states: OPEN" in query else ("OPEN", "CLOSED")
        issues = [self._issue(i) for i in self.issues.values() if i.state in states]
        if "comments(last: 100)" in query:
            for one in issues:
                all_ = self.issues[one["number"]].comments
                one["comments"] = {"totalCount": len(all_), "nodes": all_[-100:]}
        repository = {**self.info, "issues": self._some(issues, after)}
        return self._reply({"data": _only_asked({"repository": repository}, query)})

    def _unlink(self, kind, query, variables):
        given = {
            name: variables[variable] for name, variable in re.findall(r"(\w+Id): \$(\w+)", query)
        }
        if kind == "removeSubIssue":
            issue = self.issues[int(given["subIssueId"][2:])]
            assert self._other(issue.parent)["id"] == given["issueId"], "GitHub refuses"
            issue.parent = None
        else:
            issue = self.issues[int(given["issueId"][2:])]
            gone = given["blockingIssueId"]
            waiting = [linked for linked in issue.blocked_by if self._other(linked)["id"] != gone]
            assert waiting != issue.blocked_by, "GitHub refuses"
            issue.blocked_by = waiting
        return self._reply({"data": {kind: {"clientMutationId": None}}})

    def _missing(self, path, message):
        parent = {"repository": None if len(path) == 1 else {"issue": None}}
        errors = [{"type": "NOT_FOUND", "path": path, "message": message}]
        return self._reply({"data": parent, "errors": errors}, message)

    def _some(self, items, after):
        end = after + self.page
        info = {"hasNextPage": end < len(items), "endCursor": str(end)}
        return {"nodes": items[after:end], "pageInfo": info}

    def _other(self, linked):
        """An issue another one is linked to: a number, or all of it if it's in another repo."""
        if not isinstance(linked, int):
            return linked
        return {"id": f"I_{linked}", "number": linked, "repository": {"nameWithOwner": REPO}}

    def _issue(self, issue):
        return {
            "id": f"I_{issue.number}",
            "number": issue.number,
            "title": issue.title,
            "body": issue.body,
            "state": issue.state,
            "stateReason": issue.reason,
            "createdAt": "2030-01-01T09:00:00Z",
            "closedAt": "2030-01-02T09:00:00Z" if issue.state == "CLOSED" else None,
            "repository": {"nameWithOwner": REPO},
            "labels": {"nodes": [{"name": name} for name in issue.labels]},
            "parent": self._other(issue.parent),
            "blockedBy": {"nodes": [self._other(linked) for linked in issue.blocked_by]},
        }

    def _epic(self, issue):
        beneath = [self._issue(one) for one in self.issues.values() if one.parent == issue.number]
        return {**self._issue(issue), "subIssues": {"nodes": beneath}}

    def _rest(self, method, path, payload):
        self.calls.append((method, path, payload))
        if method in self.broken and not self.loses_replies:
            return subprocess.CompletedProcess("gh", 1, "", self.broken[method])
        reply = self._change(method, path, payload)
        if method in self.broken:
            return subprocess.CompletedProcess("gh", 1, "", self.broken[method])
        return reply

    def _change(self, method, path, payload):
        start = f"repos/{REPO}/issues"
        if (method, path) == ("POST", start):
            issue = self.add(payload["title"], payload["body"])
        else:
            issue = self.issues[int(path[len(start) + 1 :].split("/")[0])]
        if path.endswith("/comments"):
            at = "2030-01-31T09:30:00Z"
            issue.comments.append({"body": payload["body"], "createdAt": at})
            return self._reply({"id": 1})
        if "labels" in payload and not self.drops_labels:
            issue.labels = payload["labels"]
        issue.title = payload.get("title", issue.title)
        issue.body = payload.get("body", issue.body)
        state = payload.get("state", issue.state).upper()
        if state != issue.state:  # or GitHub ignores the reason
            why = payload.get("state_reason", "completed" if state == "CLOSED" else "reopened")
            issue.state, issue.reason = state, why.upper()
        labels = [{"name": name} for name in issue.labels]
        return self._reply(
            {"number": issue.number, "node_id": f"I_{issue.number}", "labels": labels}
        )


def _only_asked(answer, query):
    """Leave out every field the query doesn't name, as GitHub would."""
    if isinstance(answer, list):
        return [_only_asked(item, query) for item in answer]
    if not isinstance(answer, dict):
        return answer
    asked = set(re.findall(r"\w+", query))
    return {name: _only_asked(value, query) for name, value in answer.items() if name in asked}
