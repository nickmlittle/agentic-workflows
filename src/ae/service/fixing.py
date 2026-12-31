"""ae makes a quick bug fix's work once its flow is at Fix, and briefs it again after the owner went back. It has a
designer begin where a flow is to be signed off: a fix's screen, and a new feature's.

`ae.rules.fixing` says what goes into it and what its stages mean for the flow. Where a project's tickets are on GitHub,
nothing is sent there before the owner has read the ticket and pressed for exactly that text.
"""

from __future__ import annotations

import threading
import traceback
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Callable

from ae import sessions, tickets, worktrees
from ae.errors import AeError, MadeInPart
from ae.rules import backlog, designs, fixing, flows, workflow
from ae.service import planning, reading, reviewed
from ae.service.desk import Desk, tickets_of
from ae.service.known import published
from ae.service.store import Store


class Fixes:
    def __init__(self, store: Store, tool: Callable[[str], sessions.SessionTool]) -> None:
        self._store, self._tool = store, tool
        self._lock = threading.RLock()  # so that two can't make the same

    def look(self) -> bool:
        """Follow and make what's to be. Whether anything moved, or was made."""
        return any([self.one(flow) for flow in self._store.flows_to_follow()])

    def one(self, flow: str) -> bool:
        with self._lock:
            try:
                # Before a feature leaves Build, what was built is still what was reviewed.
                if self._store.leaves_build(flow) and reviewed.look(self._store, flow):
                    return True
                moved = self._store.follow_flow(flow)
                return (self._go_on(flow) or self._make(flow) or self._draw_feature(flow) or self._build(flow)
                        or self._walk(flow) or moved)
            except AeError as error:  # a feature's tickets can't be read. It tries again when something happens
                return self._store.wait_step(flow, "build", f"ae can't read the tickets: {error} {error.next_step or ''}".strip())
            except Exception:  # such as a full disk. It tries again when something happens
                traceback.print_exc()
                return False

    def file(self, flow: str, text: str) -> None:
        """The owner's press: make the ticket whose text this is."""
        with self._lock:
            kept = self._store.flow_row(flow)
            if kept["ticket"]:
                return  # pressed twice
            made_of, draft = self._store.fix_of(flow), kept["draft"]
            if not made_of or made_of["flow"]["at"] != "fix" or not draft:
                raise AeError("No ticket waits to be made there any more.")
            if draft["text"] != text:
                raise AeError("The ticket has changed since this page showed it.", "Read it again.")
            try:
                ticket = tickets_of(made_of["project"]).new(tickets.Draft(**draft)).id
            except MadeInPart as error:  # it's there, so the next press mustn't make another
                self._store.filed_fix(flow, error.made)
                raise
            self._store.filed_fix(flow, ticket)

    def _make(self, flow: str) -> bool:
        made_of = self._store.fix_of(flow)
        if not made_of:
            return False
        task, back = made_of["task"], made_of["back"]
        briefed = task["agreed"].get(fixing.BRIEFED, 0) if task else None
        if made_of["flow"]["at"] != "fix":
            return False  # it's made, or the owner skipped the fix
        run = flows.run_of(made_of["flow"])
        if flows.designs_first(run) and not run.signed:
            if made_of["asked"]:
                return False  # it's drawn, or being drawn, and the sign-off is the owner's
            start, what = self._draw, "design"
        else:
            as_agreed = task and not fixing.why_not_built(run, made_of["flow"]["signed"], task["agreed"])
            if task and task["state"] in (workflow.PROPOSED, workflow.GOING):
                if briefed == back and as_agreed or workflow.why_not_change(self._store.work(task["id"])):
                    return False  # as it should be, or an agent is still at it
            elif task and briefed == back:
                return False  # they stopped it
            start, what = self._brief, "fix"
        before = self._store.flow_row(flow), made_of["flow"]["steps"][1]["write_up"]
        try:
            start(made_of)
        except AeError as error:
            self._store.wait_fix(flow, f"ae can't start the {what} yet: {error} {error.next_step or ''}".strip())
        after = self._store.flow_row(flow), self._store.fix_of(flow)
        return after[0] != before[0] or bool(after[1]) and (
            after[1]["flow"]["steps"][1]["write_up"] != before[1] or after[1]["asked"] != made_of["asked"])

    def _draw_feature(self, flow: str) -> bool:
        """A new feature's designer, from what its interview agreed. Whether anything changed."""
        made_of = self._store.design_of(flow)
        if not made_of:
            return False
        step = next(one for one in made_of["flow"]["steps"] if one["block"] == "design")
        why = ""
        try:
            self._desk(made_of).fix_design(
                made_of["title"][:designs.LONGEST["name"]], fixing.feature_design_brief(
                    made_of["outcome"], made_of["flow"]["agreed"] or [], made_of["flow"]["still_open"] or [],
                    made_of["words"], made_of["screen"]),
                self._designs_in(made_of["project"]))
        except AeError as error:
            why = f"ae can't start the design yet: {error} {error.next_step or ''}".strip()
        self._store.wait_design(flow, why)
        return not why or why != step["write_up"]

    def _walk(self, flow: str) -> bool:
        """A walkthrough at Tickets: designs for each front end pick that's to have them, and the work of each pick that
        the owner has signed off, in the order of its tickets. Whether anything changed."""
        made_of = self._store.walk_of(flow)
        if not made_of:
            return False
        made, why, project = False, "", made_of["project"]
        for pick in made_of["picks"]:
            try:
                its = [one for one in made_of["tasks"] if one["ticket"] == pick["ticket"]]
                if pick["face"] == "front" and pick["design"] and not any(workflow.is_design(one) for one in its):
                    pin = made_of["pins"][pick["pin"]]
                    self._desk(made_of).fix_design(pick["design"], fixing.feature_design_brief(
                        pick["text"], [f"It's on the screen “{pin['screen']}”, at `{pin['path']}`."], [], pin["notes"]
                        or [pick["text"]]), self._designs_in(project), ticket=pick["ticket"], pressed=True)
                    made = True
                built = [one for one in its if not workflow.is_design(one)]
                current = next((one for one in built if one["state"] in (workflow.PROPOSED, workflow.GOING)), None)
                if pick["signed"] and not any(one["state"] == workflow.DONE for one in built) and not (
                        current and current["agreed"].get(fixing.STARTED_BY, {}).get("of") == fixing.pick_key(pick, pick["signed"])
                ) and (current or not built):  # work that they stopped stays stopped
                    agreed, agents = self._brief_pick(made_of, pick)
                    self._store.start_pick(flow, pick["id"], agreed, agents)
                    made = True
            except AeError as error:  # such as three designers at work already. It tries again when something happens
                why = f"ae can't start it yet: {error} {error.next_step or ''}".strip()
        return self._store.wait_step(flow, "tickets", why) or made

    def _brief_pick(self, made_of: dict[str, Any], pick: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        flow, project, pin = made_of["flow"], made_of["project"], made_of["pins"][pick["pin"]]
        signed = pick["signed"]
        design = signed if pick["face"] == "front" else None
        # From the pick, which is what they signed off: the ticket can have been edited since.
        written = fixing.pick_ticket(pick)
        public = f"{written['title']}\n\n{written['text']}"
        level = tickets.RISKY if pick["risky"] else tickets_of(project).show(pick["ticket"]).level
        repo = self._repo(project)
        if design:  # it's built where it was drawn
            there = Path(self._store.repo_of_designs(design["design"]))
            repo = next((each for each in self._store.switched(project["id"]) if each in (there.name, str(there))), repo)
        what = fixing.pick_brief({"text": public}, pin["screen"], pin["path"], pin["notes"],
                                 made_of["said"].get(pick["id"], []), None if design else signed["example"])
        agreed, agents = self._desk(made_of).fix_piece(
            what=what, right=fixing.pick_right(written["title"], bool(design)), repo=repo, level=level, design=design)
        agreed[fixing.STARTED_BY] = {"flow": flow["id"], "what": agreed["what"], "public": public,
                                     "of": fixing.pick_key(pick, signed)}
        return agreed, agents

    def _go_on(self, flow: str) -> bool:
        """Building goes on by a plan that was made again, if nothing that the owner approved changed, and its tickets
        are made and written. Whether anything changed."""
        went = False
        if self._store.goes_on_by_itself(flow):
            if reviewed.look(self._store, flow):
                return True
            self._store.go_on_building(flow)
            went = True
        yes = self._store.unmade(flow)
        if not yes:
            return went
        decision = self._store.decision(yes)
        made = planning.start(self._store, tickets_of(self._store.project_of(decision["conversation"])), yes)
        made = made["outcome"].get("made", {})
        if made.get("state") == backlog.MADE:
            return True
        why = f"ae can't make the plan's tickets yet: {made.get('why', '')}".strip()
        return self._store.wait_step(flow, "build", why) or went

    def _build(self, flow: str) -> bool:
        """A feature's work, one piece for each ticket of the plan that the owner pressed "Start building" on. Whether
        anything changed. One that was made stays, so after a stop halfway the rest are made. Work whose ticket or
        sign-off changed is briefed again."""
        made_of = self._store.build_of(flow)
        if not made_of:
            return False
        made, why = False, ""
        signed, example = _signed_off(made_of["flow"])
        again = [(one, task) for one, task in made_of["open"]
                 if task["flow"] != flow or not fixing.is_briefed(task["agreed"], one, signed, example)]
        try:
            if (made_of["waiting"] or again) and reviewed.look(self._store, flow):
                return True
            for one in made_of["waiting"]:
                agreed, agents = self._brief_of(made_of, one)
                self._store.start_ticket(flow, one["ticket"], one["title"], agreed, agents)
                made = True
            for one, task in again:
                agreed, agents = self._brief_of(made_of, one)
                made = self._store.brief_ticket_again(flow, task["id"], agreed, agents) or made
        except AeError as error:
            why = f"ae can't start building yet: {error} {error.next_step or ''}".strip()
        return self._store.wait_step(flow, "build", why) or made

    def _brief_of(self, made_of: dict[str, Any], one: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        """What's agreed for a ticket's work, from the reviewed plan, and who builds it."""
        flow, project = made_of["flow"], made_of["project"]
        signed, example = _signed_off(flow)
        titles = [each["title"] for each in made_of["tickets"]]
        what = fixing.ticket_brief(one, made_of["tickets"].index(one) + 1, titles, made_of["outcome"], flow["agreed"] or [], example)
        repo = self._repo(project)
        if signed:  # it's built where it was drawn
            there = Path(self._store.repo_of_designs(signed["design"]))
            repo = next((each for each in self._store.switched(project["id"]) if each in (there.name, str(there))), repo)
        agreed, agents = self._desk(made_of).fix_piece(
            what=what, right=fixing.ticket_right(one["title"], bool(signed), bool(example)), repo=repo,
            level=one.get("level") or tickets.EVERYDAY, design=signed, without=made_of["drawn"] and not signed)
        agreed[fixing.STARTED_BY] = {"flow": flow["id"], "what": agreed["what"], "public": f"{one['title']}\n\n{one['text']}",
                                     "of": fixing.brief_key(one, signed, example)}
        return agreed, agents

    def _designs_in(self, project: dict[str, Any]) -> str:
        """The repo that a feature's screens are drawn for. Nothing is built by it, so work needn't be on."""
        on = list(self._store.switched(project["id"]))
        if len(on) == 1:
            return on[0]
        read = reading._main(project)
        return read.name

    def _desk(self, made_of: dict[str, Any]) -> Desk:
        return Desk(self._store, made_of["project"], made_of["conversation"], works=SimpleNamespace(tool=self._tool))

    def _draw(self, made_of: dict[str, Any]) -> None:
        self._desk(made_of).fix_design(
            made_of["title"][:designs.LONGEST["name"]], fixing.design_brief(made_of["words"], made_of["found"]),
            self._repo(made_of["project"]))

    def _brief(self, made_of: dict[str, Any]) -> None:
        flow, project, task, back = made_of["flow"], made_of["project"], made_of["task"], made_of["back"]
        words, found = made_of["words"], made_of["found"]
        draft = fixing.ticket(made_of["title"], words, found, made_of["sensitive"])
        # Once it's risky it stays so, and a later look can find that it is.
        level = draft["level"]
        if task and task["agreed"].get(workflow.LEVEL) == workflow.RISKY:
            level = workflow.RISKY
        desk = self._desk(made_of)
        signed = flow["signed"] if flow["face"] == "front" else None
        # Work that's off or set up wrong says so here, before any ticket is made.
        agreed, agents = desk.fix_piece(
            what=fixing.brief(words, found, bool(back), bool(signed)),
            right=[*([fixing.AS_SIGNED] if signed else []), *fixing.RIGHT], repo=self._repo(project), level=level,
            design=signed, without=made_of["asked"])  # it was to be drawn, so say that it's built without
        agreed[fixing.BRIEFED] = back
        ticket = task["ticket"] if task else flow["ticket"]
        if not ticket:
            if published(project):
                self._store.draft_fix(flow["id"], draft)
                return
            ticket = tickets_of(project).new(tickets.Draft(**draft)).id
            self._store.filed_fix(flow["id"], ticket)
        self._store.brief_fix(flow["id"], back, agreed, made_of["title"], ticket, agents)

    def _repo(self, project: dict[str, Any]) -> str:
        """The repo that the fix is in: the one that work is on in, or of several, the one that was read."""
        on = list(self._store.switched(project["id"]))
        if len(on) == 1:
            return on[0]
        if not on:
            raise AeError(workflow.OFF_HERE, "Ask the lead to switch it on.")
        read = reading._main(project)
        return next((one for one in on if one in (read.name, str(read))), "")


def _signed_off(flow: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, str] | None]:
    """What the owner signed off for a feature: a design, or a worked example."""
    return (flow["signed"] if flow["face"] == "front" else None), (flow["example"] if flow["face"] == "back" else None)
