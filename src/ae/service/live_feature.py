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
# Heads what a ticket is told when something else was signed off after it was written.
ANEW = "## Signed off anew: this counts over what's above"


class Features:
    """What `Live` has of the flows. It uses `Live`'s store, lock and tickets."""

    def _take_features(self, project: str) -> None:
        for feature in self.store.features_built(project):
            sig = hashlib.sha256(json.dumps([feature["text"], feature["design"]], sort_keys=True).encode()).hexdigest()
            plan = self._plan(project, self._tickets(project))
            had = plan["from_flows"].get(feature["flow"])
            if had and had["sig"] == sig:
                # Moved to another build, its tickets take the design with them.
                missing = [one["id"] for one in self._builds_of(plan, had) if one["id"] not in plan["design"]]
                if not (missing and feature["design"]):
                    continue
                plan["design"].update(dict.fromkeys(missing, feature["design"]))
            elif had:
                self._take_again(project, plan, had, feature)
                had["sig"] = sig
            else:
                plan["from_flows"][feature["flow"]] = {**self._take(project, plan, feature), "sig": sig}
            self.store.set_live(project, self._keepable(plan))

    @staticmethod
    def _builds_of(plan: rules.Plan, had: Row) -> list[Row]:
        """The builds that haven't started and hold tickets of this feature."""
        return [one for one in plan["builds"] if set(had["tickets"]) & set(one["tickets"])]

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
        return {"tickets": [found.id], "whole": found.id}

    def _take_again(self, project: str, plan: rules.Plan, had: Row, feature: Row) -> None:
        """They went back and signed something else off, before it started. Its tickets get the new words, and the lead
        looks again."""
        tracker = self._tracker(project)
        for old in [one for one in self._unstarted(project, self._tickets(project)) if one.id in had["tickets"]]:
            # The one for the whole of it is written anew. One that was planned from it keeps its own words.
            own = old.text.split(ANEW)[0].rstrip()
            text = feature["text"] if old.id == had["whole"] else f"{own}\n\n{ANEW}\n\n{feature['text']}"
            tracker.edit(old.id, tickets.Changes(text=text))
            self._wrote(project, old.id, dataclasses.replace(old, text=text))
        for its in self._builds_of(plan, had):
            for each in its["tickets"]:
                plan["looked"].pop(each, None)
            plan["review"].pop(its["id"], None)
            plan["design"].pop(its["id"], None)
            if feature["design"]:
                plan["design"][its["id"]] = feature["design"]

    def _whole_of(self, plan: rules.Plan, build: str) -> str:
        """The ticket that stands for the whole of a feature in this build, if one still does."""
        its = next((one for one in plan["builds"] if one["id"] == build), None)
        return next((had["whole"] for had in plan["from_flows"].values() if its and had["whole"] in its["tickets"]), "")

    def _planned(self, plan: rules.Plan, build: Row, added: list[str]) -> None:
        """What the lead added to a feature's build is the feature's too."""
        for had in plan["from_flows"].values():
            if set(had["tickets"]) & set(build["tickets"]):
                had["tickets"] += [one for one in added if one not in had["tickets"]]

    def _halved(self, plan: rules.Plan, number: str, other: str) -> None:
        """A feature's ticket was split: both halves are the feature's, and neither is the whole of it."""
        for had in plan["from_flows"].values():
            if number in had["tickets"]:
                had["tickets"].append(other)
                had["whole"] = "" if had["whole"] == number else had["whole"]

    def _give_way(self, project: str, plan: rules.Plan, number: str) -> None:
        """The lead's tickets take the place of the one for the whole feature."""
        self._tracker(project).drop(number, "Planned as tickets of its own.")
        self._wrote(project, number, None)
        rules.take_out(plan, number)
        plan["looked"].pop(number, None)
        for had in plan["from_flows"].values():
            if had["whole"] == number:
                had["whole"] = ""

    def _still_agreeing(self, plan: rules.Plan, build: str) -> None:
        its = next((one for one in plan["builds"] if one["id"] == build), None)
        for flow, had in plan["from_flows"].items():
            if its and set(had["tickets"]) & set(its["tickets"]) and self.store.flow_row(flow)["at"]:
                raise AeError("What it's built from is being changed.", "Sign it off in the feature's chat first.")
