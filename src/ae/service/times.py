"""How long everything took: keeping it while it goes on, and all of it in one form afterwards.

Most of it is on record anyway, such as when a stage began and ended, and is only read here. The rest is
in the table `span`: see `schema.py`. Reading it changes nothing, and can be done while ae runs. It gives
kinds and times, and never what a command was, what anyone said or what a ticket is called.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sqlite3
import tempfile
from contextlib import closing, suppress
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Iterable, Iterator

from ae.errors import AeError
from ae.rules import commands, decisions, workflow
from ae.service import checks, schema
from ae.service.store import Store
from ae.settings import AUTO

Row = dict[str, Any]
Since = Callable[[list[Row]], str]

FINISHED, FAILED, STOPPED = "finished", "failed", "stopped"
LIMIT, OTHER_WORK = "limit", "other work"  # what work waits for, besides the owner

IN_BACKGROUND = (  # as Claude Code says it
    "Command running in background with ID:", "Command was moved to the background (ID:",
    "Command was manually backgrounded by user with ID:", "Async agent launched",
)
MOVED = re.compile(r"\ACommand did not complete within .{0,40} timeout and was moved to the background\b")
IN_THE_MERGE = ("fetch", "push", "pull request", "github", "look at main", "merge")  # during ae's own try at the last stage
# `inside` is the id of what it's a part of. So what's inside of one another can't be added up.
COLUMNS = (
    "kind", "what", "project", "ticket", "stage", "try", "agent", "tool", "model", "effort", "began", "ended", "seconds",
    "how", "tokens_in", "tokens_cached", "tokens_out", "allowance", "note", "work", "id", "inside",
)
STILL = "It hasn't ended, as far as ae knows."
LOST = "ae was killed or couldn't save it, so nobody knows when it ended."
NOT_KEPT = "When it ended isn't known: ae was killed, or didn't keep that yet."
CLOCK = "The laptop's clock was changed meanwhile, so nobody knows how long it took."
BEFORE = "It began before ae kept turns, waits and the parts of a merge, so those may be missing."
BY_ITSELF = "It waited for the usage limit, and would go on by itself. So the owner held up nothing."
WAITED = "The time that it waited for the owner's answer is in it. The question has a row of its own."
WENT_ON = "It went on in the background, so nobody knows how long it took."
PICKED_UP = "It may have been closed and picked up again in between. Its turns say how long it worked."
ASKED_FOR = "The model is what ae asked for. The tool didn't say what it took."


class timed:
    """`with timed(store, "push", task=task):` keeps how long that took and how it ended."""

    def __init__(self, store: Store, kind: str, what: str = "", *, task: str | None = None, project: str | None = None) -> None:
        self._store, self._kind, self._what, self._task, self._project = store, kind, what, task, project
        self.how = FINISHED  # unless it's set, or something is raised

    def __enter__(self) -> timed:
        self._span = self._store.begins(self._kind, self._what, task=self._task, project=self._project)
        return self

    def __exit__(self, kind: Any, error: BaseException | None, _: Any) -> None:
        self._store.over(self._span, self.how if error is None else STOPPED if isinstance(error, checks.Stopped) else FAILED)


# Taking it out.


def take_out(database: Path, file: Path) -> int:
    """Write it all as a table. How many rows. A file that isn't such a table stays as it is."""
    found = read(database)
    if file.is_dir():
        raise AeError(f"{file} is a folder.", "Give the name of a file in it too, such as times.csv.")
    if os.path.lexists(file) and not _is_ours(file):
        raise AeError(f"{file} is there already, and isn't a table from ae.", "Choose another name.")
    try:
        # Whole or not at all. The mark at its start is for Excel, or it takes the names for something else.
        handle, half = tempfile.mkstemp(prefix=".ae-times-", dir=file.parent)
        try:
            with open(handle, "w", encoding="utf-8-sig", newline="") as out:
                table = csv.DictWriter(out, COLUMNS, extrasaction="ignore")
                table.writeheader()
                table.writerows(found)
            os.replace(half, file)
        except BaseException:
            with suppress(OSError):
                os.unlink(half)
            raise
    except OSError as error:
        raise AeError(f"Can't write {file}: {error.strerror or error}") from error
    return len(found)


def _is_ours(file: Path) -> bool:
    try:
        with open(file, encoding="utf-8-sig") as old:
            return old.readline().startswith(",".join(COLUMNS[:3]))
    except (OSError, UnicodeDecodeError):
        return False


def read(database: Path, since: Since = lambda found: "") -> list[Row]:
    """All of it, as it is at this moment. One from an older ae is brought up to date in a copy, and stays as it is.
    `since` gets all but the agents' actions, of which there are by far the most, and says from when those are needed."""
    if not database.is_file():
        raise AeError("ae has kept nothing yet.", "Run `ae app` first.")
    try:
        with closing(sqlite3.connect(f"{database.absolute().as_uri()}?mode=ro", uri=True, isolation_level=None)) as db:
            db.row_factory = sqlite3.Row
            version = schema._version(db, database)
            if version == len(schema.STEPS):
                db.execute("BEGIN")
                return rows(db, since)
            with closing(sqlite3.connect(":memory:", isolation_level=None)) as copy:
                db.backup(copy)
                copy.row_factory = sqlite3.Row
                schema._bring_up_to_date(copy, version)
                return rows(copy, since)
    except sqlite3.Error as error:
        raise AeError(f"Can't read {database}: {error}") from error


# One form for all.


def rows(db: sqlite3.Connection, since: Since = lambda found: "") -> list[Row]:
    """Everything that took time, in the order it began. Beside the columns, `of` is the project's id, as two can have one name."""
    records = _Records(db)
    found = _with_seconds(records.all_but_steps())
    steps = _whole(records.steps(since(found)))
    _say_what_waited(steps, found)
    found += _with_seconds(steps)
    _put_inside(found)
    return sorted(found, key=lambda one: one["began"])


def _whole(some: Iterable[Row]) -> list[Row]:
    return [{**dict.fromkeys((*COLUMNS, "of"), ""), **one} for one in some]


def _with_seconds(some: Iterable[Row]) -> list[Row]:
    found = _whole(some)
    for one in found:
        one["seconds"], note = _took(one)
        one["note"] = " ".join(filter(None, (note, one["note"])))
    return found


def _put_inside(found: list[Row]) -> None:
    """What went on in the middle of something else that ae did for the same work, and not beside it."""
    around: dict[tuple[str, str], list[Row]] = {}
    for one in found:
        if one["kind"] == "main" or (one["kind"], one["agent"]) == ("try", "ae"):
            around.setdefault((one["kind"], one["work"]), []).append(one)
    for one in found:
        kind = "main" if one["kind"] == "setup" else "try" if one["kind"] in IN_THE_MERGE else ""
        for other in around.get((kind, one["work"]), ()):
            if _during(one, other):
                one["inside"] = other["id"]


def _during(one: Row, other: Row) -> bool:
    return other["began"] <= one["began"] and (not other["ended"] or (one["ended"] or one["began"]) <= other["ended"])


def _say_what_waited(steps: list[Row], found: list[Row]) -> None:
    """The steps that have the time in them that the owner took to answer."""
    asked: dict[str, list[Row]] = {}
    for one in found:
        if (one["kind"], one["what"]) == ("question", "permission"):
            asked.setdefault(one["inside"], []).append(one)
    for one in steps:
        if any(
            one["began"] < _until(other) and other["began"] < _until(one) for other in asked.get(one["inside"], ())
        ):
            one["note"] = f"{one['note'] or ('' if one['ended'] else STILL)} {WAITED}".strip()


def _until(one: Row) -> str:
    """If nobody knows when it ended, only its beginning is sure."""
    return one["ended"] or ("~" if one["how"] in ("open", "going") else one["began"])


def _took(one: Row) -> tuple[Any, str]:
    if not one["ended"]:
        return "", "" if one["note"] else STILL
    try:
        seconds = (_time(one["ended"]) - _time(one["began"])).total_seconds()
    except ValueError:
        return "", "Its times can't be read."
    return (round(seconds, 3), "") if seconds >= 0 else ("", CLOCK)


def moment(text: str) -> float:
    """In seconds, to tell which came first and how far apart they are."""
    return (_time(text) - datetime(2000, 1, 1)).total_seconds()


def _time(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%S.%fZ")


def _went_on(output: str) -> bool:
    """Whether the tool only said that it began. What a shell itself leaves running can't be told."""
    return output.startswith(IN_BACKGROUND) or bool(MOVED.match(output))


class _Records:
    def __init__(self, db: sqlite3.Connection) -> None:
        self._db = db
        self._projects = self._by_id("SELECT id, name FROM project")
        self._tasks = self._by_id("SELECT id, project, ticket, state, made, ended, agreed FROM task")
        self._stages = self._by_id("SELECT id, task, name, state, began, ended FROM stage")
        self._attempts = self._by_id(
            "SELECT id, task, stage, number, role, tool, model, effort, state, how, why, began, ended FROM attempt")
        # With those of chats that were cleared away, whose times stay.
        self._talks = self._by_id(
            "SELECT id, project, attempt FROM conversation UNION ALL SELECT id, project, NULL FROM gone_chat")
        self._sessions = self._by_id(
            "SELECT id, conversation, tool, state, why, began, ended FROM session "
            "UNION ALL SELECT id, conversation, tool, state, why, began, ended FROM gone_session")
        self._spans = self._by_id("SELECT * FROM span ORDER BY rowid")
        for one in self._spans.values():
            one["session"] = one["session"] or one["was"]
        self._since = min((one["began"] for one in self._spans.values() if one["kind"] == "ae"), default="~")
        self._ran: dict[str, list[Row]] = {}  # attempt -> what each of its turns ran with
        for one in self._spans.values():
            attempt = one["session"] and self._talks[self._sessions[one["session"]]["conversation"]]["attempt"]
            if attempt and one["used"]:
                self._ran.setdefault(attempt, []).append(json.loads(one["used"]))

    def _by_id(self, query: str) -> dict[str, Row]:
        return {row["id"]: dict(row) for row in self._db.execute(query)}

    def all_but_steps(self) -> Iterator[Row]:
        for one in self._tasks.values():
            yield {**self._of_task(one["id"]), "kind": "work", "inside": "", **self._from_to(one, one["made"]), "how": one["state"]}
        for one in self._stages.values():
            if one["began"]:
                yield {**self._of_stage(one["id"]), "kind": "stage", "inside": one["task"], **self._from_to(one),
                       "how": one["state"]}
        for one in self._attempts.values():
            times = self._from_to(one, lost=one["state"] == "lost")
            yield {**self._of_attempt(one["id"]), "kind": "try", "inside": one["stage"], **times,
                   **self._ran_with(one, times["note"]), "how": one["how"] or one["state"]}
        for one in self._sessions.values():
            # Only a start after a kill writes this. One that ended as it should says something else, or nothing.
            lost = one["why"] == "ae stopped."
            whose, times = self._of_talk(one["conversation"]), self._from_to(one, lost=lost)
            if whose["agent"] == "lead":
                times["note"] = f"{times['note']} {PICKED_UP}".strip()
            yield {**whose, "kind": "session", "tool": one["tool"], "id": one["id"], **times,
                   "how": "lost" if lost else one["state"]}
        yield from self._questions()
        for one in self._spans.values():
            yield self._span(one)

    def _span(self, one: Row) -> Row:
        whose, inside = {}, ""
        if one["session"]:
            session = self._sessions[one["session"]]
            whose, inside = {**self._of_talk(session["conversation"]), "tool": session["tool"]}, one["session"]
        elif one["stage"]:
            whose, inside = self._of_stage(one["stage"]), one["stage"]
        elif one["task"]:
            whose, inside = self._of_task(one["task"]), one["task"]
        elif one["project"]:
            whose = self._of_project(one["project"])
        used = json.loads(one["used"] or "{}")
        return {
            **whose, "kind": one["kind"], "what": one["what"], "id": one["id"], "inside": inside, "began": one["began"],
            "ended": one["ended"] or "", "how": one["how"], "note": LOST if one["how"] == "lost" else "",
            **{name: used[name] for name in ("tokens_in", "tokens_cached", "tokens_out", "model", "effort")
               if used.get(name) is not None},
            "allowance": ", ".join(f"{each['hours']:g}h {each['used']:.0%}" for each in used.get("limits") or ()),
        }

    def _questions(self) -> Iterator[Row]:
        """What the owner was asked. Until it's answered or withdrawn, something may wait for them."""
        for one in self._db.execute(
            "SELECT id, conversation, session, task, kind, about, state, asked, answered, withdrawn FROM decision "
            "WHERE kind != 'said' AND COALESCE(choices, '') != '[\"off\"]'"  # that's a button, and no question
        ):
            by_itself = one["kind"] == decisions.HELD and self._is_for_a_limit(one)
            whose = self._of_task(one["task"]) if one["task"] else self._of_talk(one["conversation"])
            ended = one["answered"] or one["withdrawn"] or ""
            note = "" if ended else STILL if one["state"] == "open" else NOT_KEPT
            yield {**whose, "kind": "question", "what": one["kind"], "id": one["id"],
                   "inside": one["session"] or one["task"] or "", "began": one["asked"], "ended": ended, "how": one["state"],
                   "note": f"{note} {BY_ITSELF if by_itself else ''}".strip()}

    def _is_for_a_limit(self, asked: sqlite3.Row) -> bool:
        """Whether only a usage limit was in the way. They were asked in case they'd rather not wait."""
        before = [one for one in self._attempts.values() if one["task"] == asked["task"] and one["began"] <= asked["asked"]]
        why = str(json.loads(asked["about"]).get("why") or "")
        return bool(before) and before[-1]["how"] == LIMIT and why.startswith(before[-1]["why"] or workflow.LIMIT_REACHED)

    def steps(self, since: str = "") -> Iterator[Row]:
        """An agent's actions, but not those that were over by then. While one asks the owner first, that's in its time too."""
        for one in self._db.execute(
            "SELECT id, conversation, session, text, data, state, made, ended FROM entry WHERE kind = 'activity' "
            "AND (made >= ? OR ended > ?) UNION ALL "
            "SELECT id, conversation, session, '', json_object('what', what, 'output', CASE WHEN went_on THEN ? ELSE '' END), "
            "state, made, ended FROM gone_step WHERE made >= ? OR ended > ?",
            (since, since, IN_BACKGROUND[0], since, since)
        ):
            whose, data = self._of_talk(one["conversation"]), json.loads(one["data"])
            what, went_on = data.get("what") or "other", _went_on(str(data.get("output") or ""))
            task = self._tasks.get(whose.get("work") or "")
            agreed = str(json.loads(task["agreed"]).get("checks") or "") if task else ""
            if what == "run" and commands.runs_tests(one["text"], agreed):
                what = "tests"
            session = self._sessions.get(one["session"] or "")
            yield {**whose, "kind": "step", "what": what, "tool": session["tool"] if session else "", "id": one["id"],
                   "inside": one["session"] or "", "began": one["made"], "ended": "" if went_on else one["ended"] or "",
                   "how": one["state"],
                   "note": WENT_ON if went_on else "" if one["ended"] or one["state"] == "going" else NOT_KEPT}

    # What it belongs to.

    def _of_project(self, id: str) -> Row:
        return {"project": self._projects[id]["name"], "of": id}

    def _of_task(self, id: str) -> Row:
        task = self._tasks[id]
        return {**self._of_project(task["project"]), "ticket": task["ticket"], "work": id, "id": id}

    def _of_stage(self, id: str) -> Row:
        return {**self._of_task(self._stages[id]["task"]), "stage": self._stages[id]["name"], "id": id}

    def _of_attempt(self, id: str) -> Row:
        attempt = self._attempts[id]
        return {**self._of_stage(attempt["stage"]), "try": attempt["number"], "agent": attempt["role"], "id": id}

    def _of_talk(self, id: str) -> Row:
        talk = self._talks[id]
        if talk["attempt"]:
            return {**self._of_attempt(talk["attempt"]), "inside": talk["attempt"]}
        return {**self._of_project(talk["project"]), "agent": "lead"}

    def _from_to(self, one: Row, began: str = "", lost: bool = False) -> Row:
        began = began or one["began"]
        note = LOST if lost else "" if one["ended"] else STILL
        return {"began": began, "ended": "" if lost else one["ended"] or "",
                "note": " ".join(filter(None, (note, BEFORE if began < self._since else "")))}

    def _ran_with(self, attempt: Row, note: str) -> Row:
        """As the tool said, or else as ae asked for it. More than one if it changed."""
        if attempt["role"] == "ae":
            return {}
        found: Row = {"tool": attempt["tool"]}
        for name in ("model", "effort"):
            said = list(dict.fromkeys(one[name] for one in self._ran.get(attempt["id"], ()) if one.get(name)))
            asked = "" if attempt[name] == AUTO else attempt[name]
            found[name] = " + ".join(said) or asked
            if name == "model" and asked and not said:
                found["note"] = f"{note} {ASKED_FOR}".strip()
        return found
