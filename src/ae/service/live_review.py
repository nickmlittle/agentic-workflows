"""The lead's review of a build on Plan and backlog, and "Start building". A part of `ae.service.live.Live`.

Asking is a message of the owner's in the project's lead chat, and the lead answers with its `review_build` tool: see
`reviewed`. "Start building" is their yes to a stream's plan of the build's tickets, in a chat of its own, so the
stream's lead has them built as it does any other stream's.
"""

from __future__ import annotations

import secrets
from typing import Any, Callable, Mapping

from ae import tickets
from ae.errors import AeError
from ae.rules import live as rules, planning

Row = dict[str, Any]

LONGEST_LINE = 300  # letters, of what the lead says on a build
NOT_FINISHED = "The lead didn't finish reviewing it."
TOOL = "Answer with `review_build`, and change and start nothing else."


def quoted(build: Mapping[str, Any]) -> str:
    return f"the build “{build['name']}” (id {build['id']}) on Plan and backlog"


def listed(found: list[tickets.Ticket]) -> str:
    return "\n".join(f"- #{one.id} {one.title}{f': {one.text}' if one.text else ''}" for one in found)


def line(given: Any, what: str) -> str:
    said = " ".join(str(given or "").split())[:LONGEST_LINE]
    if not said:
        raise AeError(f"Give {what}.")
    return said


class Reviews:
    """What `Live` has of the lead. It uses `Live`'s store, lock and tickets."""

    def _lead_chat(self, project: str) -> str:
        """The chat that the page's "Talk to the lead" opens: the oldest that's no stream's, flow's or worker's."""
        found = [one for one in self.store.state()["conversations"]
                 if one["project"] == project and not one["stream"] and not one["away"] and not self.store.flow_of(one["id"])]
        if found:
            return min(found, key=lambda one: one["made"])["id"]
        return self.store.new_chat(project, once=f"first-{project}")["id"]

    def _say(self, chat: str, words: str) -> dict[str, Any]:
        return self.store.say(chat, words, secrets.token_hex(12))

    def _open(self, project: str, build: str) -> tuple[rules.Plan, Row, list[tickets.Ticket]]:
        """The saved plan, and a build of it with the tickets that the lead is to look at: all of one that hasn't started,
        and of a running one those that were put in it since."""
        self._take_features(project)  # what's signed off may have changed since the page was read
        found = self._tickets(project)
        plan = self._plan(project, found)
        if running := rules.running(plan, build):
            new = [one for one in plan["joining"].get(build, ()) if one not in plan["looked"]]
            its = {"id": build, "name": running["name"], "outcome": running["outcome"], "tickets": new}
            by_id = {one.id: one for one in found}
        else:
            its = rules._build(plan, build)
            by_id = {one.id: one for one in self._unstarted(project, found)}
        return plan, its, [by_id[one] for one in its["tickets"] if one in by_id]

    def _look(self, plan: rules.Plan, build: str, its: list[tickets.Ticket]) -> Row:
        """How the build stands with the lead, for the page."""
        rows = [{"id": one.id, "title": one.title, "text": one.text} for one in its]
        look, review = rules.look(plan, build, rows)
        why, tries = review.get("words", "") if look != rules.READY else "", 0
        if review.get("state") in (rules.LOOKING, rules.PLANNING, rules.CHECKING) and (stuck := self._stuck(review)):
            look, why, tries = rules.FAILED, *stuck
        design = plan["design"].get(build)
        return {"look": look, "why": why, "tries": tries, "design": design,
                "minutes": rules.minutes(plan, rows) if look == rules.READY else 0,
                "checking": review.get("state") == rules.CHECKING and look == rules.READY}

    def _stuck(self, review: Row) -> tuple[str, float] | None:
        """Why the lead can't look, and when it tries again by itself, if it does."""
        entry = self.store.entry(review["entry"])
        trouble = self.store.trouble_now(review["conversation"])
        # By its place in the chat, as both can be of the same instant. One that came again keeps its place.
        if trouble and (trouble["place"] > entry["place"] or trouble["data"].get("again", "") > entry["made"]):
            until = trouble["data"].get("until")
            tries = float(until) if trouble["data"]["how"] == "limit" and isinstance(until, (int, float)) else 0
            return trouble["text"] or NOT_FINISHED, tries
        if self.store.ended_without(entry["id"]):
            return NOT_FINISHED, 0
        return None

    def review(self, project: str, build: str) -> Row:
        """"Ask for review", "Plan it" and "Try now": whichever the build is at."""
        with self._lock:
            plan, its, found = self._open(project, build)
            look = self._look(plan, build, found)["look"]
            before = plan["review"].get(build, {})
            if look == rules.PLAN:
                state = rules.PLANNING
                whole = self._whole_of(plan, build)
                only = (f"\n#{whole} is the whole feature as it was agreed: the tickets you add take its place." if whole else "")
                words = (f"Plan {quoted(its)}. Its tickets, in order:\n{listed(found)}{only}\nLook at the code, then give "
                         "`review_build` with `ready`: a time in minutes for each ticket, and in `add` the tickets that are "
                         "still missing. Give `without` for each that the outcome isn't met without.")
            elif look in (rules.DRAFT, rules.FAILED):
                state = before.get("state") if look == rules.FAILED else rules.LOOKING
                new = [one for one in found if one.id not in plan["looked"]]
                only = (f"\nA time is needed only for {', '.join(f'#{one.id}' for one in new)}. The others you've looked at "
                        "already." if new and len(new) < len(found) else "")
                words = (f"Review {quoted(its)}. Its tickets, in order:\n{listed(found)}{only}\nLook at the code as far as you "
                         "need, then give `review_build`: `ready` with a rough time in minutes for each ticket (and `without` for one "
                         "that the outcome isn't met without), `plan` if it "
                         "needs planning first, or `question` if you need one answer from me. Say the question to me here too.")
            else:
                raise AeError("That build doesn't wait for a review.", "Look at the list as it is now.")
            return self._asked(project, plan, build, state, found, self._lead_chat(project), f"{words} {TOOL}",
                               checked=before.get("tickets", []))

    def answer(self, project: str, build: str, words: str) -> Row:
        """The owner's answer to the lead's question, typed on the build."""
        with self._lock:
            plan, its, found = self._open(project, build)
            shown = self._look(plan, build, found)
            if shown["look"] != rules.QUESTION:
                raise AeError("There's no question there any more.", "Look at the list as it is now.")
            if not words.strip():
                raise AeError("Write your answer first.")
            said = f"About {quoted(its)}, you asked: {shown['why']}\nMy answer: {words.strip()}\n{TOOL}"
            return self._asked(project, plan, build, rules.LOOKING, found, plan["review"][build]["conversation"], said)

    def _asked(self, project: str, plan: rules.Plan, build: str, state: str, found: list[tickets.Ticket], chat: str,
               words: str, checked: list[str] | None = None) -> Row:
        entry = self._say(chat, words)
        rows = [{"id": one.id, "title": one.title, "text": one.text} for one in found]
        plan["review"][build] = {"state": state, "sig": rules.signature(rows), "entry": entry["id"], "conversation": chat,
                                 "tickets": checked or []}
        self.store.set_live(project, self._keepable(plan))
        return {**self.view(project), "tell": chat}

    def _check_edit(self, project: str, plan: rules.Plan, number: str, old: tickets.Ticket, new: tickets.Ticket) -> str:
        """A changed title or text of a ticket that the lead looked at. In a build that's ready, the lead judges whether
        it changes the work, and the build stays ready meanwhile. Elsewhere it's looked at again. One that's in a running
        build's stream is said to that build's lead. Gives the chat to tell."""
        looked = plan["looked"].get(number)
        if (old.title, old.text) == (new.title, new.text):
            return ""
        if build := self._in_a_stream(plan, number):
            return self._tell_build(rules.running(plan, build), f"I changed the words of ticket #{number}: it's now “{new.title}”"
                                    f"{f': {new.text}' if new.text else ''}. If it has work, give its builder the new words.")
        if not looked:
            return ""
        its = next((one for one in plan["builds"] if number in one["tickets"]), None)
        if its:
            found = self._tickets(project)
            by_id = {one.id: one for one in found}
            # As it was before this edit.
            before = [old if one == number else by_id[one] for one in its["tickets"] if one in by_id]
            if self._look(plan, its["id"], before)["look"] == rules.READY:
                chat = self._lead_chat(project)
                entry = self._say(chat, f"I changed a ticket in {quoted(its)} that you had reviewed. #{number} was "
                                        f"“{old.title}”{f': {old.text}' if old.text else ''}, and is now “{new.title}”"
                                        f"{f': {new.text}' if new.text else ''}. If that doesn't change the work or its "
                                        f"time, give `review_build` with `small`, and if it does, `changed` with why. {TOOL}")
                had = plan["review"].get(its["id"], {})
                checked = had.get("tickets", []) if had.get("state") == rules.CHECKING else []
                plan["review"][its["id"]] = {"state": rules.CHECKING, "entry": entry["id"], "conversation": chat,
                                             "tickets": [*dict.fromkeys([*checked, number])]}
                return chat
        del plan["looked"][number]
        plan["held"] = [one for one in plan["held"] if one != number]  # its time isn't known any more
        return ""

    def _name_both(self, plan: rules.Plan, project: str, first: str, second: str) -> str:
        """After a split, the lead names both builds by what's in them. Gives the chat to tell."""
        builds = [one for one in plan["builds"] if one["id"] in (first, second)]
        if len(builds) != 2:
            return ""
        chat = self._lead_chat(project)
        each = "\n".join(f"{quoted(one)}: {', '.join(plan['titles'][id] for id in one['tickets'])}" for one in builds)
        self._say(chat, f"I split a build in two. Give `review_build` with `named` for each, with a short name by what's in "
                        f"it and one sentence on what I get:\n{each}\n{TOOL}")
        return chat

    def reviewed(self, project: str, conversation: str, build: str, verdict: str, given: Mapping[str, Any],
                 answered: Callable[[Row], None] = lambda _: None) -> str:
        """The lead's verdict on a build. Gives what the lead is told. `answered` has a yes made into its stream, where the
        verdict lets a ticket join a running build."""
        with self._lock:
            plan, its, found = self._open(project, build)
            review = plan["review"].get(build, {})
            name, outcome = " ".join(str(given.get("name") or "").split()), " ".join(str(given.get("outcome") or "").split())
            rows = [{"id": one.id, "title": one.title, "text": one.text} for one in found]
            if verdict in ("ready", rules.QUESTION, rules.PLAN) and review.get("sig") != rules.signature(rows):
                raise AeError("Nobody asked about the build as it is now: it changed since, or it doesn't wait for a review.",
                              "Leave it. The owner asks again when they're ready.")
            if (verdict in ("small", rules.CHANGED) and review.get("state") == rules.CHECKING
                    and self.store.entry(review["entry"])["state"] == "waiting"):
                raise AeError("There's a newer message about that build, which you haven't had yet.", "Answer once you have.")
            if verdict == "ready":
                needed = self._ready(project, plan, its, found, review, given)
                told = "The build shows “Start building”."
            elif verdict in (rules.QUESTION, rules.PLAN):
                words = line(given.get("question" if verdict == rules.QUESTION else "why"),
                             "the question" if verdict == rules.QUESTION else "why it needs a plan")
                plan["review"][build] = {**review, "state": verdict, "sig": rules.signature(rows), "words": words,
                                         "conversation": conversation}
                told = ("It's on the build, and the owner answers there or here. Say the question to them now, in a line."
                        if verdict == rules.QUESTION else "The build shows “Plan it”.")
            elif verdict in ("small", rules.CHANGED):
                if review.get("state") != rules.CHECKING:
                    return "Nothing of that build waits for this any more."
                del plan["review"][build]
                if verdict == rules.CHANGED:
                    for number in review["tickets"]:
                        plan["looked"].pop(number, None)
                    plan["review"][build] = {"state": rules.CHANGED, "sig": rules.signature(rows),
                                             "words": line(given.get("why"), "why it changes the work")}
                told = "The build is as it was." if verdict == "small" else "The build waits for a new review."
            elif verdict == "named":
                if not name:
                    raise AeError("Give the name.")
                told = "Done."
            else:
                raise AeError("A verdict is ready, question, plan, small, changed or named.")
            running = rules.running(plan, build)
            saved = {"outcome": "running"} if running else rules._build(plan, build)
            if running:
                name = outcome = ""
            if name:
                saved["name"] = name[:LONGEST_LINE]
            if outcome:
                saved["outcome"] = outcome[:LONGEST_LINE]
            elif verdict == "ready" and not saved["outcome"]:
                saved["outcome"] = f"You get: {', '.join(plan['titles'][one] for one in saved['tickets'])}."[:LONGEST_LINE]
            if verdict == "ready":
                for number in needed:  # what was said of doing without it holds for this outcome only
                    plan["looked"][number]["for"] = (running or saved)["outcome"]
            self.store.set_live(project, self._keepable(plan))
            if running and verdict == "ready":
                joins = self._settle_all(project)
                for decision in joins.get("decisions", ()):
                    answered(decision)
                held = self.store.live(project).get("held")
                told = ("It makes the build much longer, so the owner is asked on the build first." if held else
                        "It joins the build. Its chat is told to have it built.")
            return told

    def _ready(self, project: str, plan: rules.Plan, its: Row, found: list[tickets.Ticket], review: Row,
               given: Mapping[str, Any]) -> list[str]:
        """Gives the tickets that the lead says the outcome isn't met without."""
        without = {str(one.get("ticket") or "").strip().lstrip("#"): line(one["without"], "what it delivers without it")
                   for one in given.get("tickets") or () if str(one.get("without") or "").strip()}
        times = {str(one.get("ticket") or "").strip().lstrip("#"): one.get("minutes") for one in given.get("tickets") or ()}
        if unknown := [number for number in times if number not in its["tickets"]]:
            raise AeError(f"Ticket {', '.join(unknown)} isn't in that build.")
        times = {number: rules.a_time(minutes) for number, minutes in times.items()}
        whole = self._whole_of(plan, its["id"]) if given.get("add") else ""
        if missing := [one.id for one in found if one.id not in times and one.id not in plan["looked"] and one.id != whole]:
            raise AeError(f"Give a time in minutes for ticket {', '.join(missing)} too.")
        add = [(line(one.get("title"), "a title"), str(one.get("text") or "").strip(), rules.a_time(one.get("minutes")),
                " ".join(str(one.get("without") or "").split())[:LONGEST_LINE])
               for one in given.get("add") or ()]
        if add and review.get("state") != rules.PLANNING:
            raise AeError("Tickets are added only when the owner pressed “Plan it”.", "Give `plan` if it needs planning.")
        design = given.get("design")
        if design:
            # Refused unless it's a design of this project's that can be built from.
            version = design.get("version")
            chosen = self.store.to_build(review.get("conversation") or self._lead_chat(project),
                                         " ".join(str(design.get("name") or "").split()),
                                         version if type(version) is int else 0, str(design.get("key") or ""))["design"]
            plan["design"][its["id"]] = {"name": chosen["name"], "version": version, "key": chosen["key"], "set": chosen["set"],
                                         "conversation": review.get("conversation") or self._lead_chat(project)}
        tracker = self._tracker(project)
        added: list[str] = []
        for title, text, minutes, alone in add:
            made = next((one for one in self._tickets(project) if (one.title, one.text) == (title, text)
                         and one.id not in its["tickets"]), None)  # made by a try that failed further on
            if not made:
                made = tracker.new(tickets.Draft(title, text, "feature", status="ready"))
                self._wrote(project, made.id, made)
            plan["titles"][made.id] = made.title
            its["tickets"].append(made.id)
            if rules.running(plan, its["id"]) and made.id not in plan["joining"].get(its["id"], ()):
                plan["joining"].setdefault(its["id"], []).append(made.id)
            times[made.id] = minutes
            if alone:
                without[made.id] = alone
            added.append(made.id)
        self._planned(plan, its, added)
        if whole:
            times.pop(whole, None)
            self._give_way(project, plan, whole)
        for number, minutes in times.items():
            plan["looked"][number] = {"minutes": minutes, **({"without": without[number]} if number in without else {})}
        plan["review"].pop(its["id"], None)
        return [number for number in without if number in times]

    # "Start building".

    def start(self, project: str, build: str, once: str) -> Row:
        """The owner's press. The answer's `decision` is what the lead is told, and what ae makes the stream from."""
        with self._lock:
            kept = self.store.live(project) or rules.NEW
            had = next((one for one in kept.get("running", []) if one["id"] == build), None)
            if had:
                return self._start_again(project, had, once)
            plan, its, found = self._open(project, build)
            self._still_agreeing(project, plan, build)
            shown = self._look(plan, build, found)
            if shown["look"] != rules.READY:
                raise AeError("Nothing starts before the lead has reviewed all of it.", "Ask for a review first.")
            if not self.store.switched(project):
                raise AeError("Work is switched off in this project, so nothing would be built.",
                              "Ask the lead to switch it on, then press again.")
            chat = self.store.new_chat(project, title=its["name"][:80], once=f"start:{project}:{build}")["id"]
            design = shown["design"]
            decision = self.store.start_build(
                chat, build, (its["outcome"] or its["name"])[:planning.LONGEST_OUTCOME], shown["minutes"] / 60,
                [{"ticket": one.id, "title": one.title[:LONGEST_LINE], "level": one.level or tickets.EVERYDAY,
                  "files": [each.strip() for each in one.touches.split(",") if each.strip()]} for one in found],
                design)
            plan["builds"] = [one for one in plan["builds"] if one["id"] != build]
            plan["review"].pop(build, None)
            # The tickets that the outcome isn't met without, each with what the lead said of doing without it.
            core = {one.id: {"title": one.title, "without": looked["without"] if looked.get("for") == its["outcome"] else ""}
                    for one in found if "without" in (looked := plan["looked"].get(one.id, {}))}
            plan["running"].append({"id": build, "name": its["name"], "outcome": its["outcome"], "decision": decision["id"], "core": core,
                                    "agreed": shown["minutes"], "design": design,
                                    "tickets": [{"id": one.id, "title": one.title, "text": one.text} for one in found]})
            self.store.set_live(project, self._keepable(plan))
            return {**self.view(project), "decision": decision, "said": f"Started {its['name']}."}

    def _start_again(self, project: str, had: Row, once: str) -> Row:
        """Pressed twice, or "Try again" where ae couldn't make it."""
        failed = self._failed(had)
        decision = self.store.make_again(failed["id"]) if failed else self.store.decision(had["decision"])
        return {**self.view(project), "decision": decision}
