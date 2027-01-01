"""A build on Plan and backlog that's running: what's put in it, stopped, finished and tried. A part of `ae.service.live.Live`.

It's built by a stream, whose plan has its tickets. What's put in it waits in `joining` until the lead has looked at it,
and then joins that plan on a yes of the owner's, which the press that put it there is. Only what makes the build much
longer is asked about first. A ticket that leaves takes its work with it: the branch stays, and building it again starts
afresh.
"""

from __future__ import annotations

from typing import Any, Callable, Mapping

from ae import tickets
from ae.errors import AeError
from ae.rules import backlog, live as rules, streams, workflow
from ae.service.live_review import LONGEST_LINE
from ae.service.reviewed import out_of_epic

Row = dict[str, Any]

CLOSED_BY_AE = "Cancelled on Plan and backlog."


class Running:
    """What `Live` has of running builds. It uses `Live`'s store, lock and tickets."""

    # Reading.

    def _in_a_stream(self, plan: rules.Plan, number: str) -> str:
        """The running build whose stream has this ticket, if one does."""
        return next((one["id"] for one in plan["running"] if any(each["id"] == number for each in one["tickets"])), "")

    def _made(self, build: Row) -> Row:
        return self.store.decision(build["decision"])["outcome"].get("made", {})

    def _failed(self, build: Row) -> Row | None:
        """The first of the build's yeses that ae couldn't make."""
        for id in [build["decision"], *build.get("adds", ())]:
            one = self.store.decision(id)
            if one["outcome"].get("made", {}).get("state") == backlog.FAILED:
                return one
        return None

    def _stream(self, project: str, build: Row) -> Row | None:
        epic = self._made(build).get("epic")
        return self.store.stream_of(project, epic) if epic else None

    def _work_on(self, project: str, number: str) -> list[Row]:
        return [one for one in self.store.tasks(project) if one["ticket"] == number and not workflow.is_design(one)]

    def _merged(self, project: str, build: Row) -> set[str]:
        stream = self._stream(project, build)
        over = {one["ticket"] for one in self.store.tickets_of(stream["id"]) if one["status"] == streams.DONE} if stream else set()
        return over | {one["ticket"] for one in self.store.tasks(project)
                       if one["state"] == workflow.DONE and not workflow.is_design(one)}

    def _running(self, project: str, plan: rules.Plan, found: list[tickets.Ticket]) -> list[Row]:
        """The builds that were started, with what has become of each ticket."""
        by_id = {one.id: one for one in found}
        shown = []
        for its in plan["running"]:
            failed, stream = self._failed(its), self._stream(project, its)
            merged = self._merged(project, its)
            rows = []
            for one in its["tickets"]:
                number = one["id"]
                going = next((task for task in self._work_on(project, number) if task["state"] == workflow.GOING), None)
                state = "merged" if number in merged else "building" if going else "waiting"
                more = {}
                if going and state == "building":
                    stage = self.store.work(going["id"]).stage
                    more = {"held": going["held"], "review": bool(stage) and stage["plan"].get("role") == workflow.REVIEWER}
                rows.append(self._row(plan, by_id.get(number), one, state,
                                      task=going["id"] if going else "", paused=bool(going and going["paused"]), **more))
            joining = [by_id[one] for one in plan["joining"].get(its["id"], ()) if one in by_id]
            for one in joining:
                state = "held" if one.id in plan["held"] else "new"
                rows.append(self._row(plan, one, {"id": one.id, "title": one.title}, state))
            new = [one for one in joining if one.id not in plan["looked"]]
            look = self._look(plan, its["id"], new) if new else {"look": "", "why": "", "tries": 0}
            shown.append({
                "id": its["id"], "name": its["name"], "outcome": its["outcome"], "tickets": rows,
                "why": failed["outcome"]["made"].get("why", "") if failed else "",
                "stream": stream["id"] if stream else "", "paused": bool(stream) and stream["state"] == streams.PAUSED,
                "follow": next((each["name"] for each in plan["builds"] if each["from"] == its["id"]), f"{its['name']}: follow-up"),
                "review": {"look": look["look"], "why": look["why"], "tries": look["tries"], "new": len(new)},
                "ask": self._asks(plan, its), "design": its.get("design"), "left": self._left(plan, rows),
                **self._design_of(project, its.get("design")),
                "gone": (gone := self._gone(plan, its, merged)),
                "without": its["core"][gone[0]["id"]]["without"] if len(gone) == 1 else ""})
        return shown

    @staticmethod
    def _row(plan: rules.Plan, ticket: tickets.Ticket | None, its: Mapping[str, Any], state: str, **more: Any) -> Row:
        number = its["id"]
        return {"id": number, "title": ticket.title if ticket else its["title"], "text": ticket.text if ticket else its.get("text", ""),
                "type": ticket.type if ticket and number not in plan["plain"] else "", "state": state,
                "minutes": plan["looked"].get(number, {}).get("minutes", 0), "tried": plan["tried"].get(number, ""), **more}

    @staticmethod
    def _left(plan: rules.Plan, rows: list[Row]) -> int:
        """About how many minutes are left, counting half of what's being built."""
        return sum(one["minutes"] // 2 if one["state"] == "building" else one["minutes"]
                   for one in rows if one["state"] in ("building", "waiting"))

    @staticmethod
    def _gone(plan: rules.Plan, build: Row, merged: set[str]) -> list[Row]:
        """The tickets that were taken out though the outcome isn't met without them, which the owner is asked about."""
        there = {one["id"] for one in build["tickets"]} | set(plan["joining"].get(build["id"], ()))
        return [{"id": number, "title": each["title"]} for number, each in build.get("core", {}).items()
                if number not in there and number not in merged]

    # The outcome.

    def outcome(self, project: str, build: str, words: str) -> Row:
        """"Change the outcome": what a running build delivers without what was taken out of it."""
        with self._lock:
            plan, its = self._a_running(project, build)
            gone = [one["id"] for one in self._gone(plan, its, self._merged(project, its))]
            if not gone:
                raise AeError("Nothing waits for that any more.", "Look at the list as it is now.")
            words = " ".join(words.split())[:LONGEST_LINE]
            if not words:
                raise AeError("Say what it delivers.")
            before = self._keepable(plan)
            had = {"outcome": its["outcome"], "core": dict(its["core"]), "agreed": its.get("agreed", self._total(plan, its))}
            its.update(outcome=words, core={key: each for key, each in its["core"].items() if key not in gone},
                       agreed=self._total(plan, its))
            self.store.rename_build(its["decision"], words)
            chat = self._tell_build(its, f"What this build on Plan and backlog delivers is now: {words}")

            def back(_: tickets.Store) -> Callable[[], Row]:
                def then() -> Row:
                    now = self._saved(project)
                    if again := rules.running(now, build):
                        again.update(had)
                        self.store.set_live(project, self._keepable(now))
                        self.store.rename_build(again["decision"], had["outcome"])
                        self._tell_build(again, f"I took that back. What this build delivers is again: {had['outcome']}")
                    return {}

                return then

            return {**self._done(project, plan, before, f"Changed what {its['name']} delivers.", back), "tell": chat}

    def put_into(self, project: str, build: str, drop: Callable[[str], None] | None = None) -> Row:
        """"Put it back": what was taken out, into the build again, from wherever it is now."""
        with self._lock:
            plan, its = self._a_running(project, build)
            gone = [one["id"] for one in self._gone(plan, its, self._merged(project, its))]
            if not gone:
                raise AeError("Nothing waits for that any more.", "Look at the list as it is now.")
            for number in [one["id"] for one in plan["dropped"] if one["id"] in gone]:
                self.put_back(project, number)
            return self.move(project, gone, build, drop=drop)

    def _asks(self, plan: rules.Plan, build: Row) -> Row | None:
        held = [one for one in plan["joining"].get(build["id"], ()) if one in plan["held"]]
        if not held:
            return None
        total = self._total(plan, build) + sum(plan["looked"].get(one, {}).get("minutes", 0) for one in held)
        return {"longer": total - build.get("agreed", self._total(plan, build)), "total": total, "count": len(held)}

    @staticmethod
    def _total(plan: rules.Plan, build: Row) -> int:
        return sum(plan["looked"].get(one["id"], {}).get("minutes", 0) for one in build["tickets"])

    def _finished(self, plan: rules.Plan) -> list[Row]:
        return [{**one, "tickets": [{**each, "tried": plan["tried"].get(each["id"], "")} for each in one["tickets"]]}
                for one in plan["finished"]]

    # Joining.

    def _settle_all(self, project: str) -> Row:
        """What the lead has looked at joins its running build, or is held if that makes it much longer. Gives the
        `decisions` that whoever calls has the streams made of."""
        plan = self._saved(project)
        decisions = []
        for its in plan["running"]:
            ready = [one for one in plan["joining"].get(its["id"], ()) if one in plan["looked"] and one not in plan["held"]]
            if not ready or self._made(its).get("state") != backlog.MADE:
                continue
            agreed = its.setdefault("agreed", self._total(plan, its))
            longer = sum(plan["looked"][one]["minutes"] for one in [*ready, *(
                one for one in plan["joining"][its["id"]] if one in plan["held"])])
            if rules.much_longer(agreed, self._total(plan, its) + longer):
                plan["held"] += ready
            else:
                decisions.append(self._join(project, plan, its, ready))
        self.store.set_live(project, self._keepable(plan))
        return {"decisions": decisions} if decisions else {}

    def _join(self, project: str, plan: rules.Plan, build: Row, numbers: list[str], hours: float | None = None) -> Row:
        found = {one.id: one for one in self._tickets(project)}
        items = [{"ticket": one, "title": found[one].title[:300], "level": found[one].level or tickets.EVERYDAY,
                  "files": [each.strip() for each in found[one].touches.split(",") if each.strip()]} for one in numbers]
        decision = self.store.join_build(build["decision"], items, hours)
        build.setdefault("adds", []).append(decision["id"])
        build["tickets"] += [{"id": one, "title": found[one].title, "text": found[one].text} for one in numbers]
        plan["joining"][build["id"]] = [one for one in plan["joining"].get(build["id"], ()) if one not in numbers]
        plan["held"] = [one for one in plan["held"] if one not in numbers]
        plan["stopped"] = [one for one in plan["stopped"] if one not in numbers]
        return decision

    def keep(self, project: str, build: str) -> Row:
        """The owner's yes to the longer time: what was held joins the build."""
        with self._lock:
            plan, its = self._a_running(project, build)
            held = [one for one in plan["joining"].get(build, ()) if one in plan["held"]]
            if not held:
                raise AeError("Nothing waits for that any more.", "Look at the list as it is now.")
            its["agreed"] = self._total(plan, its) + sum(plan["looked"][one]["minutes"] for one in held)
            decision = self._join(project, plan, its, held, its["agreed"] / 60)
            self.store.set_live(project, self._keepable(plan))
            self._no_undo(project)
            return {**self.view(project), "decisions": [decision], "said": f"{its['name']} keeps them all."}

    def _a_running(self, project: str, build: str) -> tuple[rules.Plan, Row]:
        plan = self._saved(project)
        its = rules.running(plan, build)
        if not its:
            raise AeError("That build isn't running any more.", "Look at the list as it is now.")
        return plan, its

    # Leaving.

    def _build_chat(self, project: str, build: str) -> str:
        its = rules.running(self._saved(project), build)
        return self.store.decision(its["decision"])["conversation"] if its else ""

    def _tell_build(self, build: Row, words: str) -> str:
        """Said to the lead that has the build built. Gives its chat."""
        chat = self.store.decision(build["decision"])["conversation"]
        self._say(chat, words)
        return chat

    def _why_not_stop(self, project: str, number: str) -> None:
        for task in self._work_on(project, number):
            if task["state"] in (workflow.PROPOSED, workflow.GOING):
                work = self.store.work(task["id"])
                if work.going:  # an agent at it is stopped with the drop. A merge isn't cut off.
                    if work.going["role"] == workflow.AE:
                        raise AeError(f"Ticket {number} is merging right now. Nothing changed.", "In a minute it shows as merged.")
                elif why := workflow.why_not_drop(work):
                    raise AeError(why)

    def _leave(self, project: str, build: str, number: str, drop: Callable[[str], None] | None = None) -> None:
        """A ticket leaves a running build's stream: out of its epic in the tracker, and its work stopped for good. Asked
        again after the tracker failed, it finishes."""
        plan, its = self._a_running(project, build)
        made = self._made(its)
        if made.get("state") == backlog.GOING:
            raise AeError(f"{its['name']} is still being set up.", "Try again in a moment.")
        if number in self._merged(project, its):
            raise AeError(f"Ticket {number} is merged, so it stays.")
        self._why_not_stop(project, number)
        for task in self._work_on(project, number):
            if task["state"] in (workflow.PROPOSED, workflow.GOING):
                (drop or (lambda id: self.store.drop(id, "You took it out of the build.")))(task["id"])
        if made.get("epic"):
            out_of_epic(self._tracker(project), made["epic"], number)
        self.store.leave_build(its["decision"], number)
        its["tickets"] = [one for one in its["tickets"] if one["id"] != number]
        self.store.set_live(project, self._keepable(plan))
        self.stale(project)

    def _leave_unstarted(self, project: str, numbers: list[str], drop: Callable[[str], None] | None = None) -> list[tuple[str, str]]:
        """For a press that moves or drops: only what no work has begun on. Gives each with the build that it left."""
        plan = self._saved(project)
        for number in numbers:
            if any(one["state"] == workflow.GOING for one in self._work_on(project, number)):
                raise AeError("Work on it has begun.", "“Stop and move to follow-up” is the way for started work.")
        left = []
        for number in numbers:
            build = self._in_a_stream(plan, number)
            self._leave(project, build, number, drop)
            self._tell_build(rules.running(plan, build), f"I took ticket #{number} out of this build. Don't propose work for it.")
            left.append((build, number))
        return left

    def _rejoin(self, project: str, left: list[tuple[str, str]], drop: Callable[[str], None] | None = None) -> Any:
        """The Undo of what put tickets into running builds, or took them out. What joined since leaves again, and what
        left is put back, to join once the plan is as it was."""
        before = {one["id"]: {each["id"] for each in one["tickets"]} for one in self._saved(project)["running"]}

        def back(_: tickets.Store) -> Callable[[], Row]:
            now = self._saved(project)
            joined = [(one["id"], each["id"]) for one in now["running"] for each in one["tickets"]
                      if each["id"] not in before.get(one["id"], ())]
            if joined:
                self._leave_unstarted(project, [number for _, number in joined], drop)

            def then() -> Row:
                plan = self._saved(project)
                for build, number in left:
                    if not rules.running(plan, build):
                        continue
                    for numbers in [plan["backlog"], *(one["tickets"] for one in plan["builds"])]:
                        if number in numbers:
                            numbers.remove(number)
                    plan["builds"] = [one for one in plan["builds"] if one["tickets"]]
                    plan["joining"].setdefault(build, []).append(number)
                self.store.set_live(project, self._keepable(plan))
                return self._settle_all(project)

            return then

        return back

    def stop(self, project: str, build: str, number: str, drop: Callable[[str], None] | None = None) -> Row:
        """"Stop and move to follow-up": of that build, never another that happens to come next."""
        with self._lock:
            plan, its = self._a_running(project, build)
            if self._in_a_stream(plan, number) != build:
                raise AeError("That ticket isn't being built there any more.", "Look at the list as it is now.")
            title = next(one["title"] for one in its["tickets"] if one["id"] == number)
            self._leave(project, build, number, drop)
            plan = self._saved(project)
            before = self._keepable(plan)
            follow = next((one for one in plan["builds"] if one["from"] == build), None)
            if not follow:
                follow = rules._new_build(plan, build, "")
                follow["outcome"] = f"You get: {title}."[:300]
            self._same_design(plan, its, follow["id"])
            if number in plan["backlog"]:
                plan["backlog"].remove(number)
            follow["tickets"].insert(0, number)
            plan["stopped"] = [*plan["stopped"], number]
            chat = self._tell_build(its, f"I stopped ticket #{number} and moved it out of this build. Don't propose work for it.")
            view = self._done(project, plan, before, f"Stopped “{title}” and moved it to {follow['name']}. The half-built "
                              "code is kept.", self._rejoin(project, [(build, number)], drop))
            self._close_if_empty(project, build)
            return {**self.view(project), "said": view["said"], "tell": chat}

    # Finishing.

    def finish(self, project: str, build: str, to: str, drop: Callable[[str], None] | None = None) -> Row:
        """"Finish here" or "Cancel build": what's merged stays, and the rest goes where they say."""
        if to not in (rules.BACKLOG, rules.FOLLOW_UP):
            raise AeError("They go to the backlog or into a follow-up.")
        with self._lock:
            plan, its = self._a_running(project, build)
            merged = self._merged(project, its)
            going = [one["id"] for one in its["tickets"] if one["id"] not in merged]
            for number in going:
                self._why_not_stop(project, number)
            # Kept before anything leaves, so that a try after a failure puts all of it in the same place.
            had = its.get("finishing", {"rest": [], "started": []})
            waiting = list(plan["joining"].get(build, ()))
            its["finishing"] = {
                "rest": list(dict.fromkeys([*had["rest"], *going, *waiting])),
                "started": list(dict.fromkeys([*had["started"], *(
                    one for one in going if any(task["state"] == workflow.GOING for task in self._work_on(project, one)))]))}
            self.store.set_live(project, self._keepable(plan))
            for number in going:
                self._leave(project, build, number, drop)
            plan, its = self._a_running(project, build)
            rest, started = its["finishing"]["rest"], its["finishing"]["started"]
            plan["joining"].pop(build, None)
            plan["held"] = [one for one in plan["held"] if one not in rest]
            plan["review"].pop(build, None)
            plan["backlog"] = [one for one in plan["backlog"] if one not in rest]
            plan["stopped"] = [*plan["stopped"], *started]
            if rest and to == rules.FOLLOW_UP:
                follow = next((one for one in plan["builds"] if one["from"] == build), None)
                if not follow:
                    follow = rules._new_build(plan, build, "")
                    follow["outcome"] = its["outcome"]
                self._same_design(plan, its, follow["id"])
                follow["tickets"] += rest
            else:
                plan["backlog"][:0] = rest
            went = "into a follow-up" if to == rules.FOLLOW_UP else "back to the top of the backlog"
            name, done = its["name"], len(its["tickets"])
            self._close(project, plan, its, f"{done} merged. {len(rest)} went {went}.")
            self.store.set_live(project, self._keepable(plan))
            self._no_undo(project)
            chat = self._tell_build(its, "I finished this build on Plan and backlog. Propose no more work for it.")
            words = "Finished" if done else "Cancelled"
            return {**self.view(project), "tell": chat, "said": f"{words} {name}. {rules.plural(len(rest))} went {went}."}

    @staticmethod
    def _same_design(plan: rules.Plan, build: Row, follow: str) -> None:
        if build.get("design"):
            plan["design"].setdefault(follow, build["design"])

    def _no_undo(self, project: str) -> None:
        """What was done before this can't be taken back without undoing it too."""
        self._undo.pop(project, None)

    def _close(self, project: str, plan: rules.Plan, build: Row, note: str) -> None:
        """A running build is over, with its stream: done if anything of it merged, and else dropped."""
        made, stream = self._made(build), self._stream(project, build)
        merged = self._merged(project, build)
        tickets_ = [{"id": one["id"], "title": one["title"], "text": one.get("text", "")}
                    for one in build["tickets"] if one["id"] in merged]
        if epic := made.get("epic"):
            tracker = self._tracker(project)
            if tracker.show(epic).status not in tickets.CLOSED:
                if tickets_:
                    tracker.set_status(epic, "done")
                else:
                    tracker.drop(epic, CLOSED_BY_AE)
        for each in tickets_:  # closed, though the list of open ones may be older than that
            self._wrote(project, each["id"], None)
        state = streams.DONE if tickets_ else streams.DROPPED
        if stream and stream["state"] not in streams.OVER:
            self.store.change_stream(stream["id"], state=state)
        plan["running"] = [one for one in plan["running"] if one["id"] != build["id"]]
        self._no_undo(project)  # an Undo can't open it again
        if tickets_:
            plan["finished"].insert(0, {"id": build["id"], "name": build["name"], "outcome": build["outcome"],
                                        "tickets": tickets_, "note": note})
            del plan["finished"][20:]

    def _close_if_empty(self, project: str, build: str) -> None:
        plan = self._saved(project)
        its = rules.running(plan, build)
        if its and not its["tickets"] and not plan["joining"].get(build):
            self._close(project, plan, its, "Nothing was left in it.")
            self.store.set_live(project, self._keepable(plan))

    def _close_merged(self, project: str, found: list[tickets.Ticket]) -> bool:
        """A running build with all of it merged finishes by itself, and one with nothing left in it goes. Whether one
        did. If the tracker can't be written, the next look tries again."""
        plan = self._plan(project, found)
        closed = False
        for its in list(plan["running"]):
            merged = self._merged(project, its)
            if (self._made(its).get("state") != backlog.MADE or plan["joining"].get(its["id"]) or "finishing" in its
                    or self._gone(plan, its, merged) and its["tickets"]  # the question waits on it
                    or any(one["id"] not in merged for one in its["tickets"])):
                continue
            count = len(its["tickets"])
            try:
                self._close(project, plan, its, f"All {count} merged." if count else "Nothing was left in it.")
            except AeError:
                continue
            closed = True
        if closed:
            self.store.set_live(project, self._keepable(plan))
        return closed

    def close_finished(self, project: str) -> None:
        """For when nobody has the screen open. The tickets are read only if a build is all merged, or has a design, as
        a new sign-off may have to reach it."""
        with self._lock:
            kept = self.store.live(project) or rules.NEW
            if any(one.get("design") for one in kept.get("running", ())):
                self._take_features(project)
                kept = self.store.live(project) or rules.NEW
            if any(all(one["id"] in self._merged(project, its) for one in its["tickets"]) for its in kept.get("running", ())):
                self._close_merged(project, self._tickets(project))

    # Trying.

    def tried(self, project: str, number: str, right: bool) -> Row:
        """What the owner says of a merged ticket. "Not right" makes a fix, which is next in its build if that still runs,
        and else at the top of the backlog."""
        with self._lock:
            plan = self._saved(project)
            running = self._in_a_stream(plan, number)
            every = [*(each for one in plan["running"] for each in one["tickets"]
                       if each["id"] in self._merged(project, one)), *(each for one in plan["finished"] for each in one["tickets"])]
            its = next((one for one in every if one["id"] == number), None)
            if not its:
                raise AeError("Only a merged ticket is tried.", "Look at the list as it is now.")
            if plan["tried"].get(number):
                raise AeError("You've said that already.", "Look at the list as it is now.")
            said = f"“{its['title']}” looks right."
            if not right:
                tracker = self._tracker(project)
                made = tracker.new(tickets.Draft(f"Fix: {its['title']}"[:120], f"From your try of ticket {number}. Say what's "
                                                 "wrong in the chat.", "bug", status="ready"))
                self._wrote(project, made.id, made)
                if running:
                    plan["joining"].setdefault(running, []).insert(0, made.id)
                else:
                    plan["backlog"].insert(0, made.id)
                where = rules.named(plan, running) if running else "the top of the backlog"
                said = f"A fix for “{its['title']}” is in {where}."
            plan["tried"][number] = "ok" if right else "no"
            self.store.set_live(project, self._keepable(plan))
            return {**self.view(project), "said": said}
