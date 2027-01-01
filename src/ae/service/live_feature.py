"""A new feature on Plan and backlog. Once "Can it be built" is over, what was agreed is a build there with one ticket
for the whole feature, which the lead's plan swaps for its real ones. It's taken up when the screen is next read, so one
that the tracker couldn't take is tried again then.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any

from ae import tickets
from ae.errors import AeError
from ae.rules import live as rules

Row = dict[str, Any]


class Features:
    """What `Live` has of the flows. It uses `Live`'s store, lock and tickets."""

    def _take_features(self, project: str) -> None:
        for feature in self.store.features_built(project):
            sig = hashlib.sha256(json.dumps([feature["text"], feature["design"]], sort_keys=True).encode()).hexdigest()
            plan = self._plan(project, self._tickets(project))
            had = plan["from_flows"].get(feature["flow"])
            if had and had["sig"] == sig:
                continue
            if had:
                self._take_again(project, plan, had, feature)
            else:
                had = plan["from_flows"][feature["flow"]] = self._take(project, plan, feature)
            had["sig"] = sig
            self.store.set_live(project, self._keepable(plan))

    def _take(self, project: str, plan: rules.Plan, feature: Row) -> Row:
        found = next((one for one in self._tickets(project) if (one.title, one.text) == (feature["title"], feature["text"])), None)
        if not found:  # or else made by a try that failed further on
            found = self._tracker(project).new(tickets.Draft(feature["title"], feature["text"], "feature", status="ready"))
            self._wrote(project, found.id, found)
        if found.id not in plan["backlog"]:
            plan["backlog"].append(found.id)
        plan["titles"][found.id] = found.title
        made, _ = rules.move(plan, [found.id], rules.A_NEW_BUILD)
        plan.update(made)
        its = next(one for one in plan["builds"] if found.id in one["tickets"])
        its.update(name=feature["title"], outcome=feature["outcome"])
        if feature["design"]:
            plan["design"][its["id"]] = feature["design"]
        return {"build": its["id"], "ticket": found.id, "whole": True}

    def _take_again(self, project: str, plan: rules.Plan, had: Row, feature: Row) -> None:
        """They went back and signed something else off, before it started: the lead looks again."""
        build, number = had["build"], had["ticket"]
        if had["whole"] and number in plan["titles"]:
            self._tracker(project).edit(number, tickets.Changes(text=feature["text"]))
            old = next(one for one in self._tickets(project) if one.id == number)
            self._wrote(project, number, dataclasses.replace(old, text=feature["text"]))
        its = next((one for one in plan["builds"] if one["id"] == build), None)
        if its:
            for each in its["tickets"]:
                plan["looked"].pop(each, None)
            plan["review"].pop(build, None)
            plan["design"].pop(build, None)
            if feature["design"]:
                plan["design"][build] = feature["design"]

    def _whole_of(self, plan: rules.Plan, build: str) -> str:
        """The ticket that stands for the whole of a feature in this build, if one still does."""
        its = next((one for one in plan["builds"] if one["id"] == build), None)
        return next((had["ticket"] for had in plan["from_flows"].values()
                     if its and had["whole"] and had["ticket"] in its["tickets"]), "")

    def _give_way(self, project: str, plan: rules.Plan, number: str) -> None:
        """The lead's tickets take the place of the one for the whole feature."""
        self._tracker(project).drop(number, "Planned as tickets of its own.")
        self._wrote(project, number, None)
        rules.take_out(plan, number)
        plan["looked"].pop(number, None)
        for had in plan["from_flows"].values():
            if had["ticket"] == number:
                had["whole"] = False

    def _still_agreeing(self, plan: rules.Plan, build: str) -> None:
        for flow, had in plan["from_flows"].items():
            if had["build"] == build and self.store.flow_row(flow)["at"]:
                raise AeError("What it's built from is being changed.", "Sign it off in the feature's chat first.")
