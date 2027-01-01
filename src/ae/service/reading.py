"""A developer of ae's reads the project for a step of a flow, changes nothing, and reports what they found.

A reading is no piece of work: it takes no yes and has no stages. `workflow.next_reading` says when one begins and what
comes of it, from the records alone. This does it: each in a thread of its own, in a copy of the project's commit that's
thrown away, with `workers`. It's on record before it begins and once it's over, so if ae is killed it's read again.
"""

from __future__ import annotations

import threading
import traceback
from contextlib import AbstractContextManager, suppress
from pathlib import Path
from typing import Any, Callable

from ae import sessions, settings, tickets, worktrees
from ae.errors import AeError
from ae.rules import going, rip, worker, workflow
from ae.service import app_of, copies, looking, reviewed, workers
from ae.service.desk import _usual_tool, usual_choice
from ae.service.known import tickets_of, with_folders
from ae.service.leads import LIMIT_AGAIN
from ae.service.notes import Notes
from ae.service.store import Store

MOST = 30 * 60  # seconds, for one reading
KIND = "read"  # in the name of its copy


class Readings:
    def __init__(
        self, store: Store, tool: Callable[[str], sessions.SessionTool], clock: Callable[[], float],
        git_of: Callable[[Path], AbstractContextManager[None]], wake: Callable[[], None],
    ) -> None:
        """`git_of` keeps others from changing a repo meanwhile, and `wake` is told once there's more to do."""
        self._store, self._tool, self._clock, self._git_of, self._wake = store, tool, clock, git_of, wake
        self._lock = threading.RLock()
        self._going: dict[str, _Reading] = {}  # by their flow, or by the pin that they're about
        self._ready_at: dict[str, float] = {}  # when such a one's limit is over
        self._swept = self._closing = False

    def look(self) -> None:
        """Begin what's to be begun, and stop what a flow has left behind."""
        with self._lock:
            if self._closing:
                return
            self._sweep()
            for one in list(self._going.values()):
                if not self._store.reading_wanted(one.id):
                    one.stop()
            for flow in self._store.flows_to_read():
                if flow in self._going or self._clock() < self._ready_at.get(flow, 0):
                    continue
                if self._store.next_reading(flow) != workflow.BEGIN:
                    continue
                row = self._store.begin_reading(flow, _usual_tool())
                if row:
                    self._going[flow] = _Reading(self, row, flow)
            for pin in self._store.pins_to_read():
                if pin in self._going or self._clock() < self._ready_at.get(pin, 0):
                    continue
                row = self._store.begin_pin_reading(pin, _usual_tool())
                if row:
                    self._going[pin] = _Reading(self, row, pin)

    def going(self) -> list[threading.Thread]:
        with self._lock:
            return [one.thread for one in self._going.values()]

    def waits(self) -> list[float]:
        """When there's something to do again."""
        with self._lock:
            return list(self._ready_at.values())

    def due(self) -> bool:
        """Whether such a time has come. Each counts once."""
        with self._lock:
            over = [flow for flow, at in self._ready_at.items() if at <= self._clock()]
            for flow in over:
                del self._ready_at[flow]
            return bool(over)

    def stop_all(self) -> None:
        with self._lock:
            for one in self._going.values():
                one.stop()

    def closing(self) -> None:
        with self._lock:
            self._closing = True
        self.stop_all()

    def join(self) -> None:
        for thread in self.going():
            thread.join()

    def _sweep(self) -> None:
        """What was going as ae was killed, with its copy. Once, as nothing of this one is going yet."""
        if self._swept:
            return
        self._swept = True
        for reading, conversation in self._store.lose_readings():
            with suppress(AeError, OSError):
                copies.clear(_main(self._store.project_of(conversation)), reading, KIND)

    def _over(self, key: str, until: float) -> None:
        with self._lock:
            self._going.pop(key, None)
            if until:
                self._ready_at[key] = until
        self._wake()


class _Reading:
    """One developer's reading, from the copy to the record of what came of it."""

    def __init__(self, readings: Readings, row: dict[str, Any], key: str) -> None:
        self._readings, self._store, self._key = readings, readings._store, key
        self.id, self.flow, self.tool = row["id"], row["flow"], row["tool"]
        self._stop = threading.Event()
        self._there = threading.Event()  # its worker
        self._worker: workers.Worker | None = None
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self) -> None:
        self._stop.set()

    def _run(self) -> None:
        state, how, why, report, until = workflow.FAILED, "", "", None, 0.0
        main = None
        try:
            given = self._store.read_of(self.id)
            project = self._store.project_of(given["conversation"])
            main = _main(project, given["merged"] and given["merged"][0])
            if given["gives"] in ("review", "fix") and (unsaid := self._store.plan_unsaid(given["flow"])):
                self._store.plan_said(given["flow"], {number: _says(project, number) for number in unsaid})
                given = self._store.read_of(self.id)
            tool = self._readings._tool(self.tool)
            if tool.find() is None:
                raise AeError(f"{tool.label} isn't on this laptop.")
            names_screens = given["gives"] == "screens"
            if names_screens and tool.no_sandbox():
                raise AeError(f"{tool.no_sandbox()} So nothing would keep your data from the agent that names the "
                              "screens, and it wasn't started.", "ae takes a walkthrough's pictures on a Mac only.")
            with self._readings._git_of(main):
                sha = worktrees._git(main, "rev-parse", _ref(main, given["merged"]))
                # Who names a walkthrough's screens needs only the code, and must not come to the owner's data.
                copy = copies.make(main, main, sha, self.id, KIND, source_only=names_screens)
            outcome = self._read(main, copy, given)
            changed = copies.changed(copy.folder, sha) if outcome else ""
            if not outcome or self._stop.is_set():
                state, why = workflow.LOST, "It was stopped."
            elif changed:
                why = f"It changed files in its copy, so its report was thrown out: {changed}."
            elif outcome.how == workers.REPORTED:
                report = dict(outcome.report)
                if given["gives"] in ("plan", "fix"):
                    for one in report.get("tickets") or ():
                        if number := str(one.get("ticket") or "").strip().lstrip("#"):
                            one["says"] = _says(project, number)
                state = workflow.DONE
            else:
                how, why = outcome.how, outcome.why or "It didn't say why."
                if outcome.how == workers.LIMIT:
                    now = self._readings._clock()
                    state, until = workflow.LIMIT, outcome.until if outcome.until > now else now + LIMIT_AGAIN
                elif outcome.how == workers.STOPPED:
                    state = workflow.LOST
        except Exception as error:
            if not isinstance(error, AeError):
                traceback.print_exc()
                error = AeError(f"Something went wrong in ae: {error}")
            why = f"{error} {error.next_step or ''}".strip()
        finally:
            try:
                self._store.end_reading(self.id, state, how, why, report)
            except AeError:
                pass  # ae is stopping. It's read again when it's back
            except Exception:
                traceback.print_exc()
            if main:
                with suppress(AeError, OSError):
                    copies.clear(main, self.id, KIND)
            self._readings._over(self._key, until)

    def _read(self, main: Path, copy: copies.Copy, given: dict[str, Any]) -> workers.Outcome | None:
        """None if it was stopped before anyone began."""
        if self._stop.is_set():
            return None
        gives, copy_of, hides = given["gives"], main, ()
        if gives == "revise":
            given["signed"] += f"\n\n{reviewed.told(self._store, self.flow)}"
        if gives in ("plan", "review", "fix", "revise"):
            notes = Notes(self._store.project_of(given["conversation"])).read()
            if notes:
                given["signed"] += ("\n\nThe project's notes. Where they say how careful to be with its tickets, each ticket's "
                                    f"`level` goes by that. Don't copy them into a ticket:\n<<<\n{notes}\n>>>")
        if gives == "screens":
            here, its = app_of.app(self._store, self._store.project_of(given["conversation"]))
            copy_of, hides = None, _live_data(main, its, here.page_data)
            if here.page_address:
                given["signed"] = (f"ae starts the app with `{here.page_command}`, and its front page is "
                                   f"{looking.path_of(here.page_address)}.")
        choice = usual_choice(self.tool, workflow.REVIEWER if gives == "review" else workflow.BUILDER, tickets.EVERYDAY)
        asked = going.asked_to_read(
            given["kind"], gives if gives in ("fix", "revise") else given["block"], given["words"], given["before"], given["signed"],
            given["chosen"])
        job = workers.Job(
            role=worker.READER, name=f"read-{given['block']}-{self.id[:8]}", folder=copy.folder, asked=asked, tool=self.tool,
            model=choice.model, effort=choice.effort, most=MOST, copy_of=copy_of, python_path=copy.python_path, hides=hides,
            must_ask=(given["kind"], given["block"]) in workflow.ASKS, gives=gives, shown=_pictures(given.get("picture")))
        self._worker = workers.Worker(job, self._hear, self._readings._tool)
        self._there.set()
        while (outcome := self._worker.wait(0.1)) is None:
            if self._stop.is_set():
                self._worker.stop()
        return outcome

    def _hear(self, event: sessions.Event) -> None:
        """Nobody is asked: what doesn't go by itself is refused."""
        if not isinstance(event, sessions.Asks):
            return
        self._there.wait()
        with suppress(sessions.Closed, sessions.Over):
            self._worker.answer(event.id, sessions.Answer(yes=False, note=rip.NOT_BY_ITSELF, from_ae=True))


def _says(project: dict[str, Any], number: str) -> dict[str, Any]:
    """What a ticket that a build plan takes in says."""
    ticket = tickets_of(project).show(number)
    return {"title": ticket.title, "text": ticket.text, "level": ticket.level,
            "files": [one.strip() for one in ticket.touches.split(",") if one.strip()]}


def _live_data(main: Path, app: Path | None, data: str) -> tuple[Path, ...]:
    """Where the owner's live data can be: the project's main folder, the app's if that's another, and the data files
    that the project names, as one that's a link really is somewhere else."""
    folder = app or main
    return (main, folder, *(folder / one for one in looking.declared(data)))


def _pictures(named: tuple[str, str, str] | None) -> tuple[tuple[str, bytes], ...]:
    """The picture that a spot was pinned on, for whoever answers about it: what it shows, and its bytes."""
    if not named:
        return ()
    task, name, what = named
    content = looking.kept(settings.data_dir(), task, name)
    return ((what, content),) if content else ()


def _main(project: dict[str, Any], repo: str | None = None) -> Path:
    """The first of the project's folders that's the main checkout of a git repo, or the one that's named `repo`."""
    found = [Path(one["path"]) for one in with_folders([project])[0][0]["folders"] if worktrees._is_main_checkout(Path(one["path"]))]
    if not found:
        raise AeError("This project has no folder with a git repo in it to read.")
    return next((one for one in found if repo in (one.name, str(one))), found[0])


def _ref(main: Path, merged: tuple[str, str, str] | None) -> str:
    """What's read: what's checked out, or to try what was merged, the branch that it went into, wherever that is."""
    if not merged:
        return "HEAD"
    _, into, lands = merged
    if lands == "github":
        worktrees._fetch(main)
        return worktrees._on_origin(into)
    return f"refs/heads/{into}"
