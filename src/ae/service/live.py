"""The live plan of a project, as the page shows and changes it. The tickets are the tracker's, and ae keeps where each
stands: see `ae.rules.live`. Only what hasn't started is on it. Every change goes in at once, and the latest can be
taken back for as long as ae runs. The lead's review of a build and "Start building" are in `ae.service.live_review`.
"""

from __future__ import annotations

import dataclasses
import secrets
import threading
import time
import weakref
from typing import Any, Callable

from ae import tickets
from ae.errors import AeError
from ae.rules import live as rules
from ae.service.live_feature import Features
from ae.service.live_review import Reviews
from ae.service.live_run import Running
from ae.service.known import tickets_of
from ae.service.store import Store

Row = dict[str, Any]
# What a change did elsewhere, undone: in the tracker at once, and what it gives once the plan is as it was.
Then = Callable[[], "Row"]
Back = Callable[[tickets.Store], "Then | None"]
Drop = Callable[[str], None]  # stops a piece of work for good

STALE = 30.0  # seconds that a list of tickets is used before it's read again
# GitHub may take a moment to show what was just written there. For this long, what was written here counts.
OWN = 120.0
UNDOS = 20
# The tracker's types that are labels here. A ticket that was given none is a feature there.
LABELS = {"bug": "bug", "improvement": "improvement", "feature": "new feature"}
NO_LABEL = "feature"
STARTED = ("in progress", "in review")


_of: weakref.WeakKeyDictionary[Store, "Live"] = weakref.WeakKeyDictionary()
_making = threading.Lock()


def of(store: Store) -> "Live":
    """The one for a store, which the page and the lead's tool share, so that neither undoes what the other wrote."""
    with _making:
        if store not in _of:
            _of[store] = Live(store)
        return _of[store]


class Live(Features, Reviews, Running):
    def __init__(self, store: Store) -> None:
        self.store = store
        self._lock = threading.RLock()
        self._read: dict[str, tuple[float, list[tickets.Ticket]]] = {}
        self._own: dict[str, dict[str, tuple[float, tickets.Ticket | None]]] = {}  # None: it's closed now
        self._undo: dict[str, list[tuple[str, str, rules.Plan, Back | None]]] = {}  # press, words, before
        self._to_tell: dict[str, list[str]] = {}  # project -> chats to pass on to their lead

    # Reading.

    def stale(self, project: str) -> None:
        """Read the tickets anew the next time."""
        with self._lock:
            if project in self._read:
                self._read[project] = (float("-inf"), self._read[project][1])

    def view(self, project: str) -> Row:
        with self._lock:
            problem = ""
            try:
                self._take_features(project)
                found = self._tickets(project)
            except AeError as error:
                if project not in self._read:
                    return {"project": project, "problem": f"{error} {error.next_step}".strip(), "builds": None,
                            "backlog": None, "dropped": [], "undo": None, "running": [], "finished": []}
                found, problem = self._with_own(project, self._read[project][1]), f"{error} {error.next_step}".strip()
            return self._told(project, found, problem)

    def _told(self, project: str, found: list[tickets.Ticket], problem: str = "") -> Row:
        if not problem and self._close_merged(project, found):
            found = self._tickets(project)
        plan = self._plan(project, found)
        by_id = {one.id: one for one in self._unstarted(project, found)}

        def rows(numbers: list[str], timed: bool = False) -> list[Row]:
            return [{"id": one, "title": by_id[one].title, "text": by_id[one].text,
                     "type": "" if one in plan["plain"] or by_id[one].type not in LABELS else by_id[one].type,
                     "level": by_id[one].level, **({"stopped": True} if one in plan["stopped"] else {}),
                     **({"minutes": plan["looked"].get(one, {}).get("minutes", 0)} if timed else {})}
                    for one in numbers if one in by_id]

        last = self._undo.get(project)
        builds = [{"id": one["id"], "name": one["name"], "outcome": one["outcome"], "tickets": rows(one["tickets"], True),
                   **self._look(plan, one["id"], [by_id[each] for each in one["tickets"] if each in by_id]),
                   **self._design_of(project, plan["design"].get(one["id"]))}
                  for one in plan["builds"]]
        return {"project": project, "problem": problem, "builds": [one for one in builds if one["tickets"]],
                "backlog": rows(plan["backlog"]), "running": self._running(project, plan, found),
                "finished": self._finished(plan),
                "dropped": [{"id": one["id"], "title": one["title"]} for one in plan["dropped"] if one["id"] not in by_id],
                "undo": {"press": last[-1][0], "words": last[-1][1]} if last else None}

    def _tickets(self, project: str) -> list[tickets.Ticket]:
        at, found = self._read.get(project, (float("-inf"), []))
        if time.monotonic() - at >= STALE:
            found = self._tracker(project).open_tickets()
            self._read[project] = (time.monotonic(), found)
        return self._with_own(project, found)

    def _with_own(self, project: str, found: list[tickets.Ticket]) -> list[tickets.Ticket]:
        """The open ones, with what was just written here."""
        now, by_id = time.monotonic(), {one.id: one for one in found}
        own = self._own.get(project, {})
        for number, (until, ticket) in list(own.items()):
            if now >= until:
                del own[number]
            elif ticket is None:
                by_id.pop(number, None)
            elif number in by_id:  # only its words: what's under way goes by what's read
                by_id[number] = dataclasses.replace(by_id[number], title=ticket.title, text=ticket.text, type=ticket.type)
            else:
                by_id[number] = ticket
        return list(by_id.values())

    def _unstarted(self, project: str, found: list[tickets.Ticket]) -> list[tickets.Ticket]:
        """Those that are shown. One that isn't keeps its place, as it may come back."""
        by_id = {one.id: one for one in found}
        epics = {one.id for one in by_id.values() if one.type == "epic"}
        worked = {one["ticket"] for one in self.store.worked_on() if one["project"] == project}
        # A build that was started is shown with the running ones, also before its tickets are under its epic.
        worked |= {each["id"] for one in (self.store.live(project) or rules.NEW).get("running", []) for each in one["tickets"]}
        # What's in an epic is a feature or a stream that's under way, and finishes there.
        return [one for one in by_id.values() if one.id not in epics and one.parent not in epics
                and one.status not in STARTED and one.id not in worked]

    def _plan(self, project: str, found: list[tickets.Ticket]) -> rules.Plan:
        kept = {**rules.NEW, **(self.store.live(project) or {})}
        return rules.seen(kept, [{"id": one.id, "title": one.title, "priority": one.priority} for one in found])

    def _tracker(self, project: str) -> tickets.Store:
        return tickets_of(self.store.project(project))

    def _still_free(self, project: str, tracker: tickets.Store, number: str, dropped: bool = False) -> tickets.Ticket:
        """The ticket as the tracker has it now, before it's closed or opened again: the list may be older than that."""
        now = tracker.show(number)
        if dropped:
            if now.status != "dropped":
                raise AeError(f"Ticket {number} was opened again since, so it stays as it is.")
        elif now.status in (*STARTED, *tickets.CLOSED) or {"project": project, "ticket": number} in self.store.worked_on():
            raise AeError(f"Work on ticket {number} has started, or it's closed, so it stays as it is.")
        return now

    def _wrote(self, project: str, number: str, ticket: tickets.Ticket | None) -> None:
        self._own.setdefault(project, {})[number] = (time.monotonic() + OWN, ticket)

    # Changing. Each reads the tickets first, so that nothing is done blind.

    def add(self, project: str, title: str, label: str = "") -> Row:
        if label and label not in LABELS:
            raise AeError("There's no such label.")
        with self._lock:
            found, tracker = self._tickets(project), self._tracker(project)
            plan = self._plan(project, found)
            before = self._keepable(plan)
            made = tracker.new(tickets.Draft(" ".join(title.split()), type=label or NO_LABEL, status="idea"))
            self._wrote(project, made.id, made)
            plan["backlog"].append(made.id)
            if not label:
                plan["plain"].append(made.id)

            def back(tracker: tickets.Store) -> None:
                self._still_free(project, tracker, made.id)
                tracker.drop(made.id, "Undone right after it was added on Plan and backlog.")
                self._wrote(project, made.id, None)

            return self._done(project, plan, before, f"Added “{made.title}” to the backlog.", back)

    def move(self, project: str, numbers: list[str], to: str, before: str = "", top: bool = False, after: str = "",
             drop: Drop | None = None) -> Row:
        with self._lock:
            had = {one["id"] for one in (self.store.live(project) or rules.NEW)["builds"]}
            plan = self._plan(project, self._tickets(project))
            tried = rules.copied(plan)  # refused before anything is stopped, as if what's in a stream had left it
            tried["backlog"] += [one for one in dict.fromkeys(numbers) if self._in_a_stream(plan, one)]
            rules.move(tried, numbers, to, before, top, after)
            left = self._leave_unstarted(project, [one for one in dict.fromkeys(numbers) if self._in_a_stream(plan, one)], drop)
            view = self._only_the_plan(project, lambda plan: rules.move(plan, numbers, to, before, top, after), left, drop)
            if to == rules.A_NEW_BUILD and after:
                plan = self._plan(project, self._tickets(project))
                new = next((one["id"] for one in plan["builds"] if one["id"] not in had), "")
                if chat := self._name_both(plan, project, after, new):
                    view["tell"] = chat
            return view

    def rename(self, project: str, build: str, name: str, outcome: str = "") -> Row:
        return self._only_the_plan(project, lambda plan: rules.rename(plan, build, name, outcome))

    def cancel(self, project: str, build: str, to: str) -> Row:
        if to not in (rules.BACKLOG, rules.FOLLOW_UP):
            raise AeError("They go to the backlog or into a follow-up.")
        return self._only_the_plan(project, lambda plan: rules.cancel(plan, build, to))

    def _only_the_plan(self, project: str, change: Callable[[rules.Plan], tuple[rules.Plan, str]],
                       left: list[tuple[str, str]] = [], drop: Drop | None = None) -> Row:
        """`left` are the tickets that this takes out of a running build's stream, each with that build."""
        with self._lock:
            plan = self._plan(project, self._tickets(project))
            before = self._keepable(plan)
            made, said = change(plan)
            self.store.set_live(project, self._keepable(made))
            joins = self._settle_all(project)
            back = self._rejoin(project, left, drop) if left or made["joining"] else None
            view = {**self._done(project, self._saved(project), before, said, back), **joins}
            if left:
                view["tell"] = self._build_chat(project, left[0][0])
            return view

    def edit(self, project: str, number: str, title: str | None = None, text: str | None = None, label: str | None = None) -> Row:
        if label is not None and label not in LABELS:
            raise AeError("There's no such label.")
        with self._lock:
            plan, old, tracker = self._one(project, number)
            before = self._keepable(plan)
            title = old.title if title is None else " ".join(title.split())
            text = old.text if text is None else text.strip()
            changes = tickets.Changes(title=title if title != old.title else None, text=text if text != old.text else None,
                                      type=label if label and label != old.type else None)
            if label:
                plan["plain"] = [one for one in plan["plain"] if one != number]
            new = dataclasses.replace(old, title=title, text=text, type=label or old.type)
            if label and not old.type:
                before["plain"].append(number)  # so that Undo shows it with no label again
            back = self._words_back(project, old, new) if label and not old.type else None
            if changes != tickets.Changes():
                tracker.edit(number, changes)
                self._wrote(project, number, new)
                back = self._words_back(project, old, new)
            said = f"“{title}” is now labelled {LABELS[label]}." if label else f"Changed “{title}”."
            plan["titles"][number] = title
            for one in (each for its in plan["running"] for each in its["tickets"] if each["id"] == number):
                one.update(title=title, text=text)
            chat = self._check_edit(project, plan, number, old, new)
            view = self._done(project, plan, before, said, back)
            return {**view, "tell": chat} if chat else view

    def _words_back(self, project: str, old: tickets.Ticket, new: tickets.Ticket) -> Back:
        def back(tracker: tickets.Store) -> None:
            now = tracker.show(old.id)
            if (now.title, now.text.strip(), now.type) == (old.title, old.text.strip(), old.type):
                return  # a try that failed further on did this already
            if (now.title, now.text.strip(), now.type) != (new.title, new.text.strip(), new.type):
                raise AeError(f"Ticket {old.id} was changed since, so it stays as it is.")
            changes = tickets.Changes(
                title=old.title if old.title != new.title else None, text=old.text if old.text != new.text else None,
                type=old.type if old.type and old.type != new.type else None)
            if changes != tickets.Changes():  # a type can't be taken off again
                tracker.edit(old.id, changes)
                self._wrote(project, old.id, old)

        return back

    def split(self, project: str, number: str, first: str, second: str) -> Row:
        first, second = " ".join(first.split()), " ".join(second.split())
        if not first or not second:
            raise AeError("Both parts need a title.")
        with self._lock:
            plan, old, tracker = self._one(project, number)
            before = self._keepable(plan)
            made = tracker.new(tickets.Draft(
                second, old.text, old.type or NO_LABEL, old.priority or "medium", old.status or "idea", old.touches,
                level=old.level or tickets.EVERYDAY, why=old.why))
            self._wrote(project, made.id, made)
            new = dataclasses.replace(old, title=first)
            if first != old.title:
                try:
                    tracker.edit(number, tickets.Changes(title=first))
                except AeError:  # or trying again would make a second one
                    tracker.drop(made.id, f"Ticket {number} couldn't be split.")
                    self._wrote(project, made.id, None)
                    raise
                self._wrote(project, number, new)
            if build := self._in_a_stream(plan, number):  # the second part joins it, as anything that's put in it
                plan["joining"].setdefault(build, []).append(made.id)
            else:
                lists = [plan["backlog"], *(one["tickets"] for one in plan["builds"]), *plan["joining"].values()]
                place = next(one for one in lists if number in one)
                place.insert(place.index(number) + 1, made.id)
            if number in plan["plain"]:
                plan["plain"].append(made.id)
            self._halved(plan, number, made.id)
            words_back = self._words_back(project, old, new) if first != old.title else None
            if looked := plan["looked"].get(number):  # each half has had half of the look
                half = max(1, looked["minutes"] // 2)
                plan["looked"][number] = {**looked, "minutes": half}
                plan["looked"][made.id] = {"minutes": max(1, looked["minutes"] - half)}

            def back(tracker: tickets.Store) -> None:
                if build and self._in_a_stream(self._saved(project), made.id):
                    self._leave_unstarted(project, [made.id])
                if words_back:
                    words_back(tracker)
                if tracker.show(made.id).status != "dropped":
                    self._still_free(project, tracker, made.id)
                tracker.drop(made.id, f"Undone right after ticket {number} was split on Plan and backlog.")
                self._wrote(project, made.id, None)

            self.store.set_live(project, self._keepable(plan))
            joins = self._settle_all(project)
            return {**self._done(project, self._saved(project), before, f"Split into “{first}” and “{second}”.", back), **joins}

    def drop(self, project: str, number: str, drop: Drop | None = None) -> Row:
        with self._lock:
            plan, old, tracker = self._one(project, number)
            left = []
            if self._in_a_stream(plan, number):
                left = self._leave_unstarted(project, [number], drop)
                plan, old, tracker = self._one(project, number)
            before = self._keepable(plan)
            old = self._still_free(project, tracker, number)
            tracker.drop(number, "Dropped on Plan and backlog.")
            self._wrote(project, number, None)
            rules.take_out(plan, number)
            plan["dropped"].insert(0, {"id": number, "title": old.title, "status": old.status})

            def back(tracker: tickets.Store) -> None:
                self._still_free(project, tracker, number, dropped=True)
                tracker.set_status(number, old.status or "idea")
                self._wrote(project, number, old)

            again = self._rejoin(project, left, drop) if left else None

            def both(tracker: tickets.Store) -> Then | None:
                back(tracker)
                return again(tracker) if again else None

            view = self._done(project, plan, before, f"Dropped “{old.title}”.", both)
            return {**view, "tell": self._build_chat(project, left[0][0])} if left else view

    def put_back(self, project: str, number: str) -> Row:
        """A dropped one, to the end of the backlog."""
        with self._lock:
            plan = self._plan(project, self._tickets(project))
            before, tracker = self._keepable(plan), self._tracker(project)
            its = next((one for one in plan["dropped"] if one["id"] == number), None)
            if its is None:
                raise AeError("That one isn't among the dropped.")
            self._still_free(project, tracker, number, dropped=True)
            tracker.set_status(number, its["status"] or "idea")
            back_again = dataclasses.replace(tracker.show(number), status=its["status"] or "idea")
            self._wrote(project, number, back_again)
            plan["dropped"].remove(its)
            plan["backlog"] = [one for one in plan["backlog"] if one != number] + [number]

            def back(tracker: tickets.Store) -> None:
                self._still_free(project, tracker, number)
                tracker.drop(number, "Dropped on Plan and backlog.")
                self._wrote(project, number, None)

            return self._done(project, plan, before, f"Put “{its['title']}” back.", back)

    def _one(self, project: str, number: str) -> tuple[rules.Plan, tickets.Ticket, tickets.Store]:
        found = self._tickets(project)
        plan = self._plan(project, found)
        old = next((one for one in self._unstarted(project, found) if one.id == number), None)
        if old is None and self._in_a_stream(plan, number):
            old = next((one for one in found if one.id == number), None)
        if old is None:
            raise AeError("That ticket isn't on the list any more.", "Look at the list as it is now.")
        return plan, old, self._tracker(project)

    @staticmethod
    def _keepable(plan: rules.Plan) -> rules.Plan:
        """A copy of what's saved of a plan."""
        return rules.copied({name: plan[name] for name in rules.NEW})

    def _saved(self, project: str) -> rules.Plan:
        return self._plan(project, self._tickets(project))

    def _done(self, project: str, plan: rules.Plan, before: rules.Plan, said: str, back: Back | None) -> Row:
        self.store.set_live(project, self._keepable(plan))
        undos = self._undo.setdefault(project, [])
        undos.append((secrets.token_hex(8), said, before, back))
        del undos[:-UNDOS]
        return {**self.view(project), "said": said}  # it went in, whether or not the tickets can be read again

    def undo(self, project: str, press: str) -> Row:
        with self._lock:
            undos = self._undo.get(project)
            if not undos or undos[-1][0] != press:
                raise AeError("Only the latest change can be taken back.")
            _, words, before, back = undos[-1]
            then = back(self._tracker(project)) if back else None
            undos.pop()
            now = {**rules.NEW, **(self.store.live(project) or {})}
            before["next"] = max(before["next"], now["next"])
            before.update({name: now[name] for name in rules.KEPT})
            self.store.set_live(project, before)
            decisions = (then() if then else {}).get("decisions", [])
            # Anything that's back in a running build joins it, or is held for their yes.
            decisions += self._settle_all(project).get("decisions", [])
            joins = {"decisions": decisions} if decisions else {}
            return {**self.view(project), **joins, "said": f"Taken back: {words}"}
