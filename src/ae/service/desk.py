"""What a lead can do in ae itself: look things up, ask the owner, and propose ticket changes.

These run in the service. So a lead never has the page's key, or a way to answer for the owner.
"""

from __future__ import annotations

from contextlib import nullcontext, suppress
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any, Callable, Mapping

from ae import settings, tickets, worktrees
from ae.errors import AeError
from ae.rules import advice as advice_rules, backlog, decisions, designs, flows, going, lead, oneline, planning, rip, streams as stream_rules, switch, workflow
from ae.sessions import Tool
from ae.service import advice, designs as drawings, live, looking
from ae.service import planning as service_planning, shut, streams
from ae.service.known import tickets_of, with_folders
from ae.service.merging import branch_to_take, how_far_behind
from ae.service.notes import Notes
from ae.service.store import Store

Row = dict[str, Any]
Given = Mapping[str, Any]

LONGEST = 20_000  # letters told at once
MOST_FOUND = 20
STATUSES = tuple(one for one in tickets.STATUSES if one != "dropped")  # which has a kind of its own
ON_THE_PLAN = "On the owner's yes to the plan, this is approved, and they aren't asked:"

TEXT = {"type": "string"}
FIELDS = {
    "title": TEXT,
    "text": {"type": "string", "description": "The whole text, as it should be"},
    "type": {"type": "string", "enum": list(tickets.TYPES)},
    "priority": {"type": "string", "enum": list(tickets.PRIORITIES)},
    "status": {"type": "string", "enum": list(STATUSES),
               "description": "done is only for what has really been delivered. To drop one, use drop"},
    "touches": {"type": "string", "description": "The files or screens that it changes, as exactly as you know them, on one "
                "line. Never what it doesn't change, and no word that fits half the project, such as backend or tests: two tickets that "
                "name the same wait for each other"},
    "parent": {"type": "string", "description": "The epic it's part of. Empty for none"},
    "blocked_by": {"type": "array", "items": TEXT, "description": "All the tickets it waits for"},
}


YES = {"type": "string", "description": "Only where ae told you that a yes in the conversation counts: the name of the owner's own message "
       "that asks for this or agrees to it, from the line before their words. Then it's done at once. Without it they're asked"}


# Of a stream's plan.
POINT = {"what": {"type": "string", "description": "What's agreed, in one sentence"},
         "quote": {"type": "string", "description": "The owner's own words for it, exactly. Not a question of theirs"},
         "decision": {"type": "string", "description": "Or, in place of `quote`, the id of the question they answered"}}

SAID = {"type": "string", "description": "What the owner said for this, since the last version was begun: the name of their message, if it came with "
        "one, or of the question they answered. If it has no name, their own words exactly. ae looks whether they did"}


FOR_NONE = {"type": "string", "enum": [designs.NONE], "description": "Only while there are designs to try that aren't built yet: that this isn't "
            "built from any of those"}


def as_row(ticket: tickets.Ticket) -> Row:
    return {**asdict(ticket), "comments": tuple(one.text for one in ticket.comments)}


class Desk:
    def __init__(
        self, store: Store, project: Row, conversation: str, works: Any = None, notes: Notes | None = None,
        make: Callable[[str], Row] | None = None, look: Callable[[], None] = lambda: None,
        answered: Callable[[Row], None] = lambda _: None,
    ) -> None:
        """`works` is what keeps pieces of work moving, if the lead may propose one. `notes` are the project's, as this
        lead read them. `make` makes the ticket changes of a decision, and comes back once that's done. `look` has ae look at the
        project's streams, in the background."""
        self._store, self._project, self._conversation, self._works = store, project, conversation, works
        self._notes, self._make, self._look = notes, make, look
        self._answered = answered  # has a yes that was given elsewhere made, and its chat told
        self._seen_to = False  # whether the app was looked at since this session began to plan

    def tools(self) -> tuple[Tool, ...]:
        """In a flow's chat, those that make something go by the flow's step, and there's `step` too."""
        tools = self._tools()
        if not self._store.flow_of(self._conversation):
            return tools
        held = (replace(one, does=self._at_its_step(one.name, one.does)) if one.name in lead.FLOW_TOOLS else one for one in tools)
        return (*held, Tool(
            "step", "This chat's flow. With nothing given, where it is. Give `at`, the name of the step it's at, with "
            "`write_up` to write that step up for the owner to read beside the talk, and `done` once the step is finished. "
            "ae moves on by that only where no press of the owner's is needed, and only with the `write_up` in the same call. "
            "At a new feature's interview, `write_up` is one line on the outcome, and `agreed`, `still_open`, `face` and "
            "`face_why` say the rest. A back end only feature has a worked example too, in `goes_in`, `comes_out` and "
            "`failure`. Nothing here skips a step or signs anything off.",
            _object({"at": TEXT, "write_up": {"type": "string", "description": "All of it, in place of what's there"},
                     "done": {"type": "boolean"},
                     "agreed": {"type": "array", "items": TEXT, "description": "All that's agreed, in place of what's there"},
                     "still_open": {"type": "array", "items": TEXT, "description": "All that's still open. [] for nothing"},
                     "face": {"type": "string", "enum": list(flows.FACES), "description":
                              "front: anything the owner will see or use, also if part of it is back end. back: back end only"},
                     "face_why": {"type": "string", "description": "One sentence, to the owner, on why it's marked so"},
                     "goes_in": {"type": "string", "description": "Of the worked example: what goes in, to the owner"},
                     "comes_out": {"type": "string", "description": "What comes out of that"},
                     "failure": {"type": "string", "description": "One thing going wrong, and what happens then"}}),
            self._step, "writes", "at"))

    def _at_its_step(self, name: str, does: Callable[[Given], str]) -> Callable[[Given], str]:
        def held(given: Given) -> str:
            _refuse(lead.why_not_tool(flows.run_of(self._store.flow_of(self._conversation)), name))  # as it is now
            return does(given)

        return held

    def _step(self, given: Given) -> str:
        at, write_up = str(given.get("at") or ""), str(given.get("write_up") or "").strip()[:LONGEST]
        done = bool(given.get("done"))
        interview: dict[str, Any] = {name: [line for one in given[name] if (line := str(one).strip()[:LONGEST])]
                                     for name in ("agreed", "still_open") if isinstance(given.get(name), list)}
        interview |= {name: str(given[name]).strip()[:LONGEST] for name in ("face", "face_why") if given.get(name)}
        example = {name: text for name in flows.EXAMPLE_PARTS if (text := str(given.get(name) or "").strip()[:LONGEST])}
        if at or write_up or done or interview or example:
            found = self._store.flow_step_by_lead(self._conversation, at, write_up, done, interview, example)
            if done and self._works:
                self._works.wake()
        else:
            found = self._store.flow_of(self._conversation)
        return lead.flow_told(flows.run_of(found), bool(found["paused"]), going.cause(found), found["asked"], found["planned"])

    def _tools(self) -> tuple[Tool, ...]:
        return (
            Tool("look_up", "Search what ae has on record: decisions and messages with all of these words. Or give "
                 "the id of one decision to read it whole. With neither, every decision.",
                 _object({"words": TEXT, "decision": TEXT}), self._look_up, "records", "words"),
            Tool("tickets", "The open tickets, one line each. Or give one's id to read it whole, with its comments.",
                 _object({"ticket": TEXT}), self._tickets, "tickets", "ticket"),
            Tool("ask_owner", "Ask the owner something that only they can decide. An agent that's new to it recommends one of "
                 "the choices, so give none of your own. The answer comes later, as a message from ae.", _object({
                     "question": {"type": "string", "description": f"A short title, such as: Let guests buy without an account? "
                                  f"Up to {decisions.LONGEST_TITLE} characters"},
                     "means": {"type": "string", "description": f"One line on what changes and what that means for them, such as: "
                               f"3 more tickets, about 3 hours. Up to {decisions.LONGEST_MEANS} characters"},
                     "options": {"type": "array", "items": _object(
                         {"label": TEXT, "detail": {"type": "string", "description": "What happens if they take it, also for leaving things as they are"}}, "label")},
                     "many": {"type": "boolean", "description": "Whether they can take several"},
                     "background": {"type": "string", "description": "What someone who wasn't in this talk has to know to judge it, "
                                    "as facts and without your own view. The one who recommends gets it"},
                     "replaces": {"type": "string", "description": "The id of a decision that counts now, which this "
                                  "would replace. The owner can also keep that one"},
                     "replaces_why": {"type": "string", "description": "Why it should be replaced"},
                     "designs": {"type": "string", "description": "Only if it's about designs to try: what those are called, exactly. Then the owner can "
                                 "answer it in the line beside them"},
                 }, "question", "means"), self._ask, "asks", "question"),
            Tool("write_down", "Keep something that the owner agreed to in this conversation, without being asked. "
                 "It can't answer an open question or replace a decision: use ask_owner for that.", _object({
                     "what": {"type": "string", "description": "What was agreed, in one sentence"},
                     "quote": {"type": "string", "description": "The owner's own words for it, exactly"},
                 }, "what", "quote"), self._write_down, "writes", "what"),
            Tool("propose_tickets", "Propose changes to the tickets, as one named set. The owner ticks which to "
                 "make. A set of yours that's still open is withdrawn, so put everything in this one.", _object({
                     "name": {"type": "string", "description": "What the set is for, in a few words"},
                     "why": TEXT,
                     "changes": {"type": "array", "items": _object({
                         "kind": {"type": "string", "enum": list(backlog.KINDS), "description":
                                  "add: a new ticket. edit: change one, giving only what changes. drop: close one "
                                  "that won't be done. join: close `ticket` as part of `into`. split: make `ticket` "
                                  "smaller and add `parts`"},
                         "why": {"type": "string", "description": "For the owner, in one sentence"},
                         "ticket": TEXT, "into": TEXT, "comment": {"type": "string", "description": "For edit"},
                         "parts": {"type": "array", "items": _object(FIELDS, "title")},
                         "designs": {"type": "string", "description": "For add, while there are designs to try that aren't built yet: what the ones are called that this "
                                     f"ticket is for, exactly, or {designs.NONE} if it's for something else"},
                         **FIELDS,
                     }, "kind", "why")},
                     "yes": YES,
                 }, "name", "changes"), self._propose, "proposes", "name"),
            Tool("adjust_plan", "Change a new feature's build plan as the owner says, once it's written and until “Start building”: "
                 "how careful to be with tickets, what they say, their order, and what's left out of the build. Nothing is written "
                 "or reviewed again, and “Start building” goes by it. While it's being built, `drop` still takes a ticket that "
                 "isn't merged out of the build: its work ends, and it's back in the backlog. With only `quote`, nothing changes and it answers with the "
                 "plan. A ticket is named by its number in that list, its title, or # and its number in the tracker.",
                 _object({
                     "quote": {"type": "string", "description": "The owner's own words for the change, exactly"},
                     "level": {"type": "string", "enum": list(tickets.LEVELS), "description":
                               "risky if a mistake could expose secrets, lose work or data, or merge or delete the wrong thing"},
                     "tickets": {"type": "array", "items": TEXT, "description": "Those that `level` is for. Leave it out for all"},
                     "order": {"type": "array", "items": TEXT, "description": "Every ticket that stays, in the order they want"},
                     "drop": {"type": "array", "items": TEXT, "description": "Those to leave out of the build"},
                     "wording": {"type": "array", "description": "What tickets are to say instead. Their titles stay",
                                 "items": _object({"ticket": TEXT, "text": {"type": "string", "description":
                                                   "The whole new text, which the builder gets"}}, "ticket", "text")},
                 }, "quote"), self._adjust_plan, "proposes", "quote"),
            Tool("plan", "The plan of a stream, while you talk it through: the outcome, a rough time, what's agreed, its tickets and what's still open. "
                 "Give only what's new or changes, and ae keeps the rest. It answers with the whole plan. Once there's an outcome, a time and a ticket, "
                 "the owner sees it with “Agree and start”. With nothing given, it shows the plan.\n"
                 "After their yes the stream goes on without them: a ticket that you add is made and started, without asking, "
                 "unless the outcome changes, all of it takes over a quarter and at least an hour more than they agreed to, or "
                 "the ticket costs money or can't be undone. Say the new total of `hours` with every ticket that you add, and "
                 "mark those two kinds. What you decide for them that they'd want to know, put in `decided`.",
                 _object({
                     "outcome": {"type": "string", "description": "What they'll have, in one sentence"},
                     "hours": {"type": "number", "description": "Roughly how long all of it takes, in hours"},
                     "tickets": {"type": "array", "description": "Look in `tickets` first, and take in what fits. A ticket is in one stream at a time",
                                 "items": _object({
                                     "ticket": {"type": "string", "description": "The id of one that's there already"},
                                     "title": TEXT, "text": {"type": "string", "description": "For a new one: the whole text"},
                                     "type": {"type": "string", "enum": [one for one in tickets.TYPES if one != stream_rules.EPIC]},
                                     "waits": {"type": "array", "items": TEXT, "description": "The open points that it can't start without"},
                                     "files": {"type": "array", "items": TEXT, "description": "The paths that it changes, one each. Tickets that "
                                               "share one are built one after the other, in the plan's order"},
                                     "after": {"type": "array", "items": TEXT, "description": "The tickets earlier in the plan that it must follow, "
                                               "by id, number or title"},
                                     "why": {"type": "string", "description": "For one that you add after their yes: why, in a sentence"},
                                     "costs_money": {"type": "boolean", "description": "Doing it costs money"},
                                     "cant_be_undone": {"type": "boolean", "description": "What it does can't be taken back"},
                                 })},
                     "open": {"type": "array", "items": TEXT, "description": "What isn't decided yet, each in a line"},
                     "agreed": {"type": "array", "description": "Only what the owner decided", "items": _object(POINT, "what")},
                     "settled": {"type": "array", "description": "Open points that they decided since",
                                 "items": _object({"open": {"type": "string", "description": "Its id in the plan"}, **POINT}, "open", "what")},
                     "drop": {"type": "array", "items": TEXT, "description": "The ids of tickets and open points to take out"},
                     "decided": {"type": "array", "description": "What you decided without the owner, which goes on record",
                                 "items": _object({"what": TEXT, "why": {"type": "string", "description": "In a sentence"},
                                                   "changed": {"type": "string",
                                                               "description": "What's different now, for the owner, in a sentence"},
                                                   "back": {"type": "string", "description": "What it takes to undo it"}},
                                                  "what", "why", "changed", "back")},
                     "change": {"type": "array", "description": "What would go against something agreed. It isn't changed: the owner is asked",
                                "items": _object({"agreed": {"type": "string", "description": "Its id in the plan"},
                                                  "to": {"type": "string", "description": "What it'd be instead. Empty to take it out"},
                                                  "why": {"type": "string", "description": "For the owner, in one sentence"}}, "agreed", "why")},
                     "stream": {"type": "string", "description": "To plan an epic or a stream that's there already: the id of the epic"},
                     "plan": {"type": "string", "description": "Its id, if it isn't the one you changed last here"},
                     "another": {"type": "boolean", "description": "Begin a second plan in this talk, for another outcome"},
                     "again": {"type": "boolean", "description": "Only if ae told you that it couldn't make all of a plan they agreed to: try once more"},
                 }), self._plan, "proposes", "outcome"),
            self._for_builds(),
            *(self._for_work() if self._works else ()),
            *(self._for_notes() if self._notes and self._notes.path else ()),
        )

    def _for_builds(self) -> Tool:
        a_time = {"type": "number", "description": "Roughly how long it takes, in minutes"}
        return Tool(
            "review_build", "Your verdict on a build of Plan and backlog that the owner asked you about, by a message that names "
            "the build's id. `ready`: a time for each ticket, with a short `name` and one sentence of `outcome` on what they get. "
            "`plan`: it's more than one piece of work, and `why`. `question`: one thing that only they can say, without which "
            "nothing can start. In `ready`, give `without` on a ticket that the outcome isn't met without: one sentence on what "
            "they get if it's left out. Once they press “Plan it”, `ready` takes the missing tickets in `add`. `small` or `changed`: "
            "whether an edit of theirs changes the work or its time. `named`: the name and outcome of a build after a split. "
            "It starts nothing.",
            _object({
                "build": TEXT,
                "verdict": {"type": "string", "enum": ["ready", "plan", "question", "small", "changed", "named"]},
                "tickets": {"type": "array", "items": _object({"ticket": TEXT, "minutes": a_time, "without": TEXT}, "ticket", "minutes")},
                "add": {"type": "array", "items": _object({"title": TEXT, "text": TEXT, "minutes": a_time, "without": TEXT}, "title", "text", "minutes")},
                "name": TEXT, "outcome": TEXT, "question": TEXT, "why": TEXT,
                "design": _object({"name": TEXT, "version": {"type": "integer"}, "key": TEXT}, "name", "version"),
            }, "build", "verdict"),
            self._review_build, "writes", "build")

    def _review_build(self, given: Given) -> str:
        return live.of(self._store).reviewed(
            self._project["id"], self._conversation, str(given.get("build") or ""), str(given.get("verdict") or ""), given,
            self._answered)

    def _for_notes(self) -> tuple[Tool, ...]:
        return (
            Tool("read_notes", "The project's notes, whole and as they are now. You were given them when you were opened.",
                 _object({}), self._read_notes, "records"),
            Tool("change_notes", "Change the project's notes: this one file. Not if "
                 "someone changed it since you read it.", _object({
                     "old": {"type": "string", "description": "What's there now, exactly, and enough of it to be there only once. Empty "
                             "to add something at the end"},
                     "new": {"type": "string", "description": "What comes in its place"},
                     "why": {"type": "string", "description": "What changed, in a few words, for the owner"},
                 }, "new", "why"), self._change_notes, "notes", "why"),
        )

    def _for_work(self) -> tuple[Tool, ...]:
        agent = _object({"tool": {"type": "string", "enum": list(workflow.TOOLS)}, "model": TEXT, "effort": TEXT})
        piece = {
            "ticket": {"type": "string", "description": "Its id"},
            "title": {"type": "string", "description": "The ticket's own, if you leave it out"},
            "what": {"type": "string", "description": "What they'll have once it's done, one line each. The agents "
                     "get this and not the ticket, so put in all that they need"},
            "not": {"type": "array", "items": TEXT,
                    "description": "What someone could expect of it and that isn't part of it, if anything"},
            "know": {"type": "string", "description": "The one thing that the owner should know before they "
                     "say yes, if there is one. The agents don't get it"},
            "changed": {"type": "string", "description": "When you propose it again: what's different now, in "
                        "one sentence"},
            "right": {"type": "array", "items": TEXT,
                      "description": "How anyone can see that it's right, one thing each"},
            "repo": {"type": "string", "description": "Which of the project's folders, if it has several"},
            "into": {"type": "string", "description": "The branch it goes into, if it isn't the main one"},
            "lands": {"type": "string", "enum": list(workflow.LANDS), "description":
                      "Whether it stays on this laptop, or goes to GitHub as a pull request"},
            "builder": {**agent, "description": "The AI tool that builds, if the owner wants another"},
            "reviewer": {**agent, "description": "And the one that reviews"},
            "second_reviewer": {**agent, "description": "And the one for the second review, if it's another"},
            "design": {**_object({
                "name": {"type": "string", "description": "What the designs are called, exactly"},
                "version": {"type": "integer", "description": "The one that the owner wants"},
                "key": {"type": "string", "enum": list(designs.KEYS), "description": "Its letter, if that version has several"},
                "loose": {"type": "array", "description": f"What isn't settled yet in that version and someone who builds it has to know, up to {designs.MOST_LOOSE}. The owner sees "
                          "each with your pick, and it goes by that if they say nothing", "items": _object({
                              "what": {"type": "string", "description": f"In one line, up to {designs.LONGEST['loose']} letters"},
                              "pick": {"type": "string", "description": f"What you'd do, in one line, up to {designs.LONGEST['pick']} letters"},
                              "said": {"type": "string", "description": "Only if the owner answered it: the name of their message, or their own words exactly"}},
                              "what", "pick")},
            }, "name", "version"), "description": "To build a design that the owner tried: exactly that one. ae adds its page and all that was said of it. They're asked with "
                       "a button beside it, always. Give `what` and `right` as for any work"},
            "designs": FOR_NONE,
            "branch": {"type": "string", "description": "Only for work that's there already, committed on a branch of this project, such as from before ae: "
                       "that branch's name. Then nobody builds it first. ae begins at its last commit, on a branch of its own, and has it checked, reviewed and "
                       "merged as always, with its own commits. What isn't committed doesn't come along. Give `what` and `right` as for any work, by what's on it. "
                       "To take up newer commits before it began, give it again with `work`"},
        }
        return (
            Tool("work", "How work that's proposed, going or finished is doing, one line each. Or give the id of one "
                 "for all of it: its stages, what was found, what ae checked and what nobody did.",
                 _object({"work": TEXT}), self._work, "work", "work"),
            Tool("offer_work", "Ask the owner to switch work on in this project, with exactly how a fresh copy of it is got "
                 "ready and checked. Also to have that done another way from now on. After a yes ae tries it once, and tells "
                 "you what came of it. It runs held in a folder of its own: without `.env` files, sign-ins or the keychain.",
                 _object({
                     "checks": {"type": "string", "description": "The one command that checks the project: all that can run "
                                "without a screen, a sign-in or `.env` files. Empty if there really is none"},
                     "setup": {"type": "string", "description": "The one command that gets a fresh copy ready, such as "
                               "`npm ci`. It may use the network. Empty for none. ae goes by the files if you leave it out"},
                     "leaves_out": {"type": "string", "description": "What those checks don't cover though the project has "
                                    "tests for it, in a sentence, such as the tests in a browser. The owner sees it before "
                                    "each merge, as something nobody checked"},
                     "repo": {"type": "string", "description": "Which of the project's folders, if it has several"},
                     "into": {"type": "string", "description": "The branch that work goes into, if it isn't the main one"},
                     "lands": {"type": "string", "enum": list(workflow.LANDS), "description":
                               "Whether work stays on this laptop, or goes to GitHub as a pull request"},
                     "run": {"type": "string", "description": "The one command that starts the project's app, so that agents "
                             "can see it in a shut container with no internet. Leave it out where there's no screen yet"},
                     "port": {"type": "integer", "description": "The port that the app answers on, with `run`"},
                     "files": {"type": "string", "description": "The files and folders that the app needs to start, with a "
                               "comma between them, data too. Nothing else of the project goes to the browser. With `run`"},
                     "app_setup": {"type": "string", "description": "What fetches the app's packages in that container, which "
                                   "has Node and Python, if it isn't what `setup` does. It may use the network"},
                     "found_in": {"type": "string", "description": "Where you found how the app starts, as a few words, "
                                  "such as `README.md and package.json`. The owner sees it. With `run`"},
                 }), self._offer_work, "offers", "checks"),
            Tool("propose_work", "Propose to have one ticket built. The owner approves exactly this. Then ae has it "
                 "built, reviewed by agents that are new to it, checked, and merged once the owner says so. "
                 "Leave out what you don't know: ae fills in what the owner said yes to for this project, and tells you. For "
                 "several that can go side by side, give `pieces` and nothing of one by itself: they're one question to the owner.",
                 _object({
                     **piece,
                     "pieces": {"type": "array", "description": "Several at once, each as if it was given by itself. All of them "
                                "are proposed, or none if something is wrong with one", "items": _object(piece, "ticket", "what", "right")},
                     "yes": YES,
                     "work": {"type": "string", "description": "To change a piece of work: its id, and what changes. "
                              "An agent that's at it is stopped, and the owner is asked again"},
                 }), self._propose_work, "proposes", "title"),
            Tool("start_fixes", "Fixes and small changes that the owner asks for in their last message: start them. ae shows your `line` with "
                 "what starts, and starts it after a few seconds unless they stop it, so don't ask them first and have them press "
                 "nothing. A part that changes how a screen looks or works is `screen`: a designer draws it, and nothing of it is "
                 "built until they've seen it. What's started this way asks them before it merges.",
                 _object({"line": {"type": "string", "description": "One line on what you're starting, said to the owner"},
                          "parts": {"type": "array", "items": _object(
                              {"title": {"type": "string", "description": "What it's for, short. It's the ticket's title"},
                               "what": {"type": "string", "description": "What's wrong and what it should do"},
                               "right": {"type": "array", "items": TEXT, "description": "How they'd see that it's right. For a fix"},
                               "screen": {"type": "boolean", "description": "It changes how a screen looks or works"}},
                              "title", "what")},
                          "repo": TEXT}, "line", "parts"), self._start_fixes),
            Tool("stop_work", "Stop work that's going, when the owner says so in the talk. What's built is kept, and only their "
                 "Continue lets it go on.",
                 _object({"work": {"type": "array", "items": TEXT, "description": "Ids, as `work` has them"}}, "work"), self._stop_work),
            Tool("start_designs", "Have a designer make one design, or three to choose from, that the owner can try in this talk. "
                 "It begins at once and needs no yes, as nothing is built: a designer writes only its drawings.",
                 _object({
                     "name": {"type": "string", "description": "What the designs are called, in a few words, such as: The list of "
                              f"recipes. Up to {designs.LONGEST['name']} letters, and no other designs in this talk have it"},
                     "what": {"type": "string", "description": "All that the designer has to know, as it gets nothing else: what the "
                              "owner wants from it in their own words, what they answered, what you found and where in the project it "
                              "is, what you assumed, and which states it can be in. No real names or figures"},
                     "how_many": {"type": "integer", "enum": list(workflow.COUNTS), "description": "1, or 3 if there's a real choice "
                                  "in how it looks or works, or the owner asks for more than one"},
                     "ticket": {"type": "string", "description": "The id of the ticket it's for, if there is one"},
                     "repo": {"type": "string", "description": "Which of the project's folders, if it has several"},
                     "designer": {**agent, "description": "The AI tool that designs, if the owner wants another than usual"},
                 }, "name", "what", "how_many"), self._start_designs, "starts", "name"),
            Tool("change_designs", "Have a designer make the next version of designs that are there, on what the owner said just now. "
                 "It begins at once and needs no other yes, as nothing is built. All earlier versions stay.",
                 _object({
                     "name": {"type": "string", "description": "What the designs are called, exactly"},
                     "from_version": {"type": "integer", "description": "The version that it begins from: the newest, unless the owner means an older one"},
                     "said": SAID,
                     "what": {"type": "string", "description": "All that the designer has to know, as for `start_designs`: it's new to this and "
                              "gets nothing else but the designs of that version and what's below. Name the designs by their letters"},
                     "changes": {"type": "string", "description": "What's different then, in one line, for the owner to read beside it. Such as: "
                                 f"The list is A's: by aisle. Up to {designs.LONGEST['changes']} letters"},
                     "stays": {"type": "string", "description": "What stays as it is, in one line"},
                     "unsure": {"type": "string", "description": "What you aren't sure they meant, or what this makes worse, in one line. Leave it "
                                "out if there's nothing"},
                     "how_many": {"type": "integer", "enum": list(workflow.COUNTS), "description": "1 for a change or a mix. 3 if they want none "
                                  "of these, or others to choose from"},
                     "designer": {**agent, "description": "The AI tool that designs, if the owner wants another than the last time"},
                 }, "name", "from_version", "said", "what", "changes", "stays", "how_many"), self._change_designs, "starts", "name"),
            Tool("show_designs", "Put a version of designs that are there in this talk again, for the owner to look at, such as an older one that "
                 "they want back. Nothing changes, and the later ones stay.",
                 _object({
                     "name": {"type": "string", "description": "What the designs are called, exactly"}, "version": {"type": "integer"},
                     "key": {"type": "string", "enum": list(designs.KEYS), "description": "The letter of the one they mean, if it's one of several"},
                 }, "name", "version"), self._show_designs, "shows", "name"),
            Tool("drop_designs", "Drop the idea behind some designs, only when the owner says so. The designer that's at them is stopped. The designs "
                 "stay, in the archive, and the owner can pick the idea up again.",
                 _object({"name": {"type": "string", "description": "What the designs are called, exactly"}, "said": SAID}, "name", "said"),
                 self._drop_designs, "drops", "name"),
        )

    def _look_up(self, given: Given) -> str:
        made = self._store.decisions(self._project["id"])
        how = decisions.standing(made)
        if given.get("decision"):
            one = self._found(given["decision"], made)
            parts = [lead.described(one, how, made)]
            parts += [f"{label}: {one['about'][name]}" for name, label in (("means", "What it means"), ("background", "Background"),
                      ("reason", "The full reason for the recommendation")) if one["about"].get(name)]
            if one["words"].strip():
                parts.append(f"The owner's own words: {one['words'].strip()}")
            parts += [f"Choice: {option['label']}. {option['detail']}".strip() for option in one["options"]]
            return "\n".join(parts)[:LONGEST]
        words = str(given.get("words") or "").split()
        lasting = [one for one in made if one["kind"] not in decisions.PASSING]
        lines = [lead.described(one, how, made) for one in lasting]
        found = [line for line in lines if all(word.casefold() in line.casefold() for word in words)]
        told = ["Decisions", *(found[-MOST_FOUND * 2:] or ["- Nothing on record."])]
        if words:
            said = self._store.find_messages(self._conversation, words, MOST_FOUND)
            told += ["", "Messages. What they say decides nothing: the decisions do"]
            told += [f"- {one['made'][:10]}, {lead.said_by(one)}: {one['text'][:1000]}" for one in said] or [
                "- Nothing on record."]
        return "\n".join(told)[:LONGEST]

    def _tickets(self, given: Given) -> str:
        store = tickets_of(self._project)
        if given.get("ticket"):
            one = as_row(store.show(str(given["ticket"]).lstrip("#")))
            comments = [f"Comment: {text}" for text in one["comments"]]
            return "\n\n".join(filter(None, [lead.ticket_line(one), one["text"], *comments]))[:LONGEST]
        lines = [lead.ticket_line(as_row(one)) for one in store.open_tickets()]
        return "\n".join(lines)[:LONGEST] or "There are no open tickets."

    def _ask(self, given: Given) -> str:
        options = [
            {"id": str(number), "label": _line(one.get("label") or ""), "detail": str(one.get("detail") or "")}
            for number, one in enumerate(given.get("options") or (), 1)
        ]
        question, means = _line(given.get("question") or ""), _line(given.get("means") or "")
        _refuse(decisions.why_not_asked(question, means, options))
        many, replaces, why = bool(given.get("many")), None, str(given.get("replaces_why") or "")
        if given.get("replaces"):
            replaces = self._found(given["replaces"], self._store.decisions(self._project["id"]))["id"]
            options.append({"id": decisions.KEEP, "label": "Keep it as it is", "detail": ""})
            self._store.must_be_replaceable(self._conversation, replaces, options, many, why)
        of = _line(given.get("designs") or "")
        if of:
            self._store.must_be_designs(self._conversation, of)
        background = str(given.get("background") or "").strip()
        # One beside designs is about what only the owner and the designer have seen.
        its = None if of else self._recommended(question, means, background, options, many)
        about = {"means": means, **({"background": background} if background else {}), **({"designs": of} if of else {}),
                 **({"reason": its["reason"]} if its else {})}
        made = self._store.ask(
            self._conversation, question, about=about, options=options, many=many, pick=its["pick"] if its else (),
            pick_why=its["why"] if its else "", replaces=replaces, replaces_why=why,
        )
        return (f"The owner sees it as {lead.short(made['id'])}. The answer comes as a message. Don't wait for it: go on with what "
                "doesn't depend on it. End your turn once that's done.")

    def _recommended(
        self, question: str, means: str, background: str, options: list[Row], many: bool, plan: Row | None = None
    ) -> Row | None:
        """What an agent that's new to this recommends, with the project's direction and the outcome before it: see
        `ae.rules.advice`. None if there's nothing to choose from, or nobody to ask. Takes a while."""
        if not options or not self._works:
            return None
        stream = self._store.stream_talked_about(self._conversation)
        plan = plan or self._store.plan_in(self._conversation)
        content = plan["content"] if plan else {}
        if plan and plan["stream"]:
            stream = self._store.stream(plan["stream"])
        told = advice_rules.asked(
            direction=advice_rules.direction(self._direction_notes()), outcome=(stream or {}).get("outcome") or content.get("outcome", ""),
            agreed=[one["what"] for one in content.get("agreed", ())], question=question, means=means, background=background,
            options=options, many=many)
        usual = _usual_tool()
        agents = []
        for name in dict.fromkeys((_reviews_with(self._works.tool, usual), usual)):
            its = usual_choice(name, workflow.REVIEWER)
            agents.append({"tool": name, "model": its.model, "effort": its.effort})
        shut = [Path(one["path"]) for one in with_folders([self._project])[0][0]["folders"]]
        return advice.recommend(self._works.tool, agents, told, options, many, shut)

    def _direction_notes(self) -> str:
        """The project's notes as they are now. Not through `self._notes`, which would take it that the lead has read them."""
        try:
            return Notes(self._project).read() or ""
        except OSError:
            return ""

    def _write_down(self, given: Given) -> str:
        made = self._store.agreed(self._conversation, str(given.get("what") or ""), str(given.get("quote") or ""))
        return f"It's on record as {lead.short(made['id'])}, and the owner sees that."

    def _propose(self, given: Given) -> str:
        name = " ".join(str(given.get("name") or "").split())
        if not name:
            raise AeError("The set needs a name.")
        changes = [one for one in given.get("changes") or () if isinstance(one, Mapping)]
        known = known_tickets(tickets_of(self._project), _named(changes))
        allowed = {"type": tickets.TYPES, "priority": tickets.PRIORITIES, "status": STATUSES}
        rows = backlog.plan_all(changes, known, allowed)
        about = {"name": name, "why": str(given.get("why") or ""), "changes": rows}
        options = [{"id": row["id"], "label": row["what"], "detail": row["title"]} for row in rows]
        self._say_what_for(rows, changes)
        yes = _yes(given)
        if yes:
            made, replaced = self._store.make_on(self._conversation, name, about, options, yes)
            told, rest = lead.answer_told(self._make(made["id"])), backlog.left_open(rows, replaced)
            return told if not rest else (
                f"{told}\nThat took the place of a set that the owner was still asked about. So they aren't asked any more about "
                f"{rest}. Propose what still matters again, without `yes`.")
        made = self._store.ask(self._conversation, name, kind=decisions.TICKETS, many=True, pick=[row["id"] for row in rows],
                               about=about, options=options)
        for one in self._store.decisions(self._project["id"]):
            if one["kind"] == decisions.TICKETS and one["state"] == "open" and one["id"] != made["id"] and one["conversation"] == self._conversation:
                self._store.withdraw(one["id"], "A newer set took its place.")
        return (f"The owner sees the set as {lead.short(made['id'])}: {', '.join(row['what'] for row in rows)}. "
                "Nothing has changed yet. The answer comes as a message. End your turn now.")

    # A stream's plan: `ae.rules.planning`.

    def _plan(self, given: Given) -> str:
        given = {name: value for name, value in given.items() if value is not None}
        plan, epic = str(given.pop("plan", "")).strip(), str(given.pop("stream", "")).strip().lstrip("#")
        another, again = bool(given.pop("another", False)), bool(given.pop("again", False))
        its =None if another else self._store.plan_in(self._conversation, plan, epic)
        if again:
            return self._make_again(its)
        decided = [planning.decided(one) for one in given.pop("decided", None) or () if isinstance(one, Mapping)]
        if not given:
            noted = self._note(decided, its)
            if not its:
                return noted or "There's no plan in this talk yet."
            added = self._add_own(its)
            return "\n".join(filter(None, [noted, self._planned(self._store.plan(its["id"])), added]))
        if not self._seen_to and self._works:
            self._seen_to = True
            self._works.trials.planning(self._project["id"], self._conversation)
        if given.get("tickets"):
            of = its["content"]["epic"] if its else epic
            given["tickets"] = [self._of_the_backlog(one, of) for one in given["tickets"] if isinstance(one, Mapping)]
        agreed = its and its["content"]["agreed"]
        advice = self._on_the_change(its, given)
        new = epic and not self._store.stream_of(self._project["id"], epic)  # saving this plan makes it one
        with streams.reading(self._store, self._project["id"], tickets_of(self._project)) if new else nullcontext() as epics:
            changed = self._store.change_plan(self._conversation, given, plan=plan, epic=epic, another=another,
                                              advice=advice, epics=epics)
        noted, added = self._note(decided, changed), self._add_own(changed)
        told = "\n".join(filter(None, [noted, self._planned(self._store.plan(changed["id"])), added]))
        if changed["stream"] and changed["content"]["agreed"] != agreed:
            try:
                service_planning.write_agreed(self._store, tickets_of(self._project), changed["id"])
            except AeError as error:
                told += f"\nThe epic's text couldn't be brought up to date: {error}"
        return told

    def _adjust_plan(self, given: Given) -> str:
        builds = self._builds_to_leave(given)
        if builds:
            return self._leave_out(builds, given)
        level, which, drop, order, wording = (given.get(name) or empty for name, empty in
                                              (("level", ""), ("tickets", []), ("drop", []), ("order", []), ("wording", [])))
        words = str(given.get("quote") or "")
        linked = self._linked() if order else {}
        change = (self._conversation, words, level, which, drop, order, linked, wording)
        gone, said, epic, cut = self._store.adjust_plan(*change, save=False)
        if gone and epic:  # first, so that it can be tried again if the tracker fails
            self._take_out(gone, epic)
        for number, waited in cut:
            tickets_of(self._project).edit(number, tickets.Changes(not_blocked_by=(waited,)))
        self._store.adjust_plan(*change)
        flow = self._store.flow_of(self._conversation)
        told = [planning.listed(flow["plan"]["content"]), *said]
        if level or drop or order or wording:
            told.append("It's in the plan. The owner's press on “Start building” goes by this.")
            if self._works:
                self._works.wake()
        return "\n".join(told)

    def _builds_to_leave(self, given: Given) -> list[Row]:
        """The running builds that this call is about: this chat's own feature, or from a chat of no flow, any of the
        project's. None while a plan is what's changed."""
        own = self._store.flow_of(self._conversation)
        if not own and not given.get("drop"):
            return []
        found = [one for one in self._store.builds_of(self._project["id"]) if not own or one["flow"] == own["id"]]
        if not own or not found or found[0]["at"] == "build":
            return found
        names = given.get("drop") or []  # past Build, only to finish what the tracker failed at
        return found if names and all(_in_builds(found, name, own) for name in names) else []

    def _leave_out(self, builds: list[Row], given: Given) -> str:
        """The same once it's being built, where the only change is a ticket left out."""
        if any(given.get(name) for name in ("level", "tickets", "order", "wording")):
            raise AeError("While it's being built, the only change is to leave a ticket out, with `drop`.")
        own = self._store.flow_of(self._conversation)
        gone = []
        for name in given.get("drop") or ():
            hits = _in_builds(builds, name, own)
            if len(hits) != 1:
                raise AeError(f"There's no ticket “{name}” in a running build." if not hits else
                              f"More than one build has a ticket “{name}”. Name it by # and its number in the tracker.")
            gone += hits
        if not gone:
            return "\n".join(f"{at}. {one['title']}, ticket {one['ticket']}" for at, one in enumerate(builds[0]["listed"], 1))
        from ae.service import reviewed  # it reads the tickets by way of this
        for flow, one in gone:
            reviewed.leave_out(self._store, self._works, flow, one["ticket"], str(given.get("quote") or ""), self._conversation)
        return "\n".join(f"Ticket {one['ticket']}, {one['title']}, is out of the build and back in the backlog. Its work has ended."
                         for _, one in gone)

    def _linked(self) -> dict[str, tuple[str, ...]]:
        """What each ticket of this chat's build plan that's there already waits for."""
        flow = self._store.flow_of(self._conversation)
        tracker = tickets_of(self._project)
        return {one["ticket"]: tracker.show(one["ticket"]).blocked_by
                for one in ((flow or {}).get("plan") or {}).get("content", {}).get("tickets", ()) if one.get("ticket")}

    def _take_out(self, gone: list[str], epic: str) -> None:
        """Tickets of the feature's epic that are left out of the build: out of it, and none of its others waits for them.
        Work that was made for one is dropped."""
        tracker = tickets_of(self._project)
        for number in gone:
            if tracker.show(number).parent not in (epic, ""):
                continue  # it's somebody else's
            if tracker.show(number).parent == epic:
                tracker.edit(number, tickets.Changes(no_parent=True))
            for task in self._store.tasks(self._project["id"]):
                if task["ticket"] == number and task["state"] in (workflow.PROPOSED, workflow.GOING) and self._works:
                    self._works.drop(task["id"], "You left it out of the build.")
            for one in tracker.open_tickets():
                if one.parent == epic and number in one.blocked_by:
                    tracker.edit(one.id, tickets.Changes(not_blocked_by=(number,)))

    def _note(self, decided: list[Row], plan: Row | None) -> str:
        """What the lead decided by itself goes on record."""
        for one in decided:
            self._store.record_decided(self._conversation, **one, stream=plan and plan["stream"])
        return "On record, as decided without them." if decided else ""

    def _add_own(self, plan: Row) -> str:
        if not plan["stream"]:
            return ""
        try:
            added = service_planning.add(self._store, tickets_of(self._project), plan["id"])
        except AeError as error:
            return f"ae couldn't add all of the new tickets to the stream: {error} It tries again at your next `plan`."
        if not added:
            return ""
        return f"ae added {', '.join(one['ticket'] for one in added)} to the stream without asking, and it's on record."

    def _on_the_change(self, plan: Row | None, given: Given) -> Row | None:
        """What's recommended on a change to what's agreed, which the owner is about to be asked about."""
        if not plan or not given.get("change"):
            return None
        changes = self._store.would_ask_to_change(plan["id"], planning.against(plan["content"], given["change"]))
        question, means, options = planning.change_asked(changes)
        said = "; ".join(f"{one['label']}: {one['detail']}" for one in options[:1])
        its = self._recommended(question, means, said, options, False, plan)
        return {**its, "changes": changes} if its else None

    def _of_the_backlog(self, one: Given, epic: str) -> Row:
        """A ticket that's there already goes by the title that it has. It has to be free for this stream."""
        number = str(one.get("ticket") or "").strip().lstrip("#")
        if not number:
            kinds = [kind for kind in tickets.TYPES if kind != stream_rules.EPIC]
            if one.get("type") and one["type"] not in kinds:
                raise AeError(f"A ticket's type is one of: {', '.join(kinds)}.")
            return dict(one)
        store = tickets_of(self._project)
        ticket = store.show(number)
        if ticket.status in tickets.CLOSED:
            raise AeError(f"Ticket {ticket.id} is closed already.")
        if ticket.type == stream_rules.EPIC:
            raise AeError(f"{ticket.id} is a stream of its own.", "Plan it with `stream`.")
        if ticket.parent and ticket.parent != epic:
            other = store.glance(ticket.parent)
            if other.type == stream_rules.EPIC and other.status not in stream_rules.OVER:
                raise AeError(f"Ticket {ticket.id} is in the stream “{other.title}”.", "A ticket is in one stream at a time.")
        return {**one, "ticket": ticket.id, "title": ticket.title, "as_written": ticket.text}

    def _planned(self, plan: Row) -> str:
        content = plan["content"]
        told = [f"Plan {lead.short(plan['id'])}.", planning.described(content)]
        if app := switch.at_planning(self._store.switched(self._project["id"])):
            told.append(app)
        asked = [one for one in self._store.decisions(self._project["id"]) if one["state"] == "open" and one["about"].get("plan") == plan["id"]]
        for one in asked:
            if one["kind"] == decisions.PLAN:
                told.append(f"The owner sees it, with “{one['options'][0]['label']}”. It isn't a question to wait for: say in a line or two what's "
                            "new, and go on with the plan as you talk.")
            else:
                told.append(f"They're asked about what goes against what's agreed, as {lead.short(one['id'])}. The answer comes as a message.")
        if not asked:
            told.append(planning.why_not_ask(content) or "There's nothing new for the owner to agree to.")
            if no := self._store.declined(plan["id"]):
                named = ", ".join(f"“{one}”" for one in no)
                told.append(f"They said “Not now” to {named}, so ae doesn't add that. Take it out with `drop`, and give the `hours` without it.")
        if free := self._store.free_tickets(plan["id"]):
            told.append(f"Free to start, on their yes to the plan: {', '.join(free)}. Propose {'it' if len(free) == 1 else 'them'} with `propose_work`.")
        return "\n".join(told)

    def _make_again(self, plan: Row | None) -> str:
        made = [one for one in self._store.decisions(self._project["id"])
                if plan and one["kind"] == decisions.PLAN and one["about"]["plan"] == plan["id"] and one["choices"] == [decisions.YES]]
        how = made[-1]["outcome"].get("made", {}) if made else {}
        if how.get("state") != backlog.FAILED:
            raise AeError("There's nothing of a plan that failed.")
        self._store.make_again(made[-1]["id"])
        return lead.answer_told(self._make(made[-1]["id"]))

    def _say_what_for(self, rows: list[Row], changes: list[Given]) -> None:
        """Whether each new ticket is for designs that they tried. That's kept with it, so ae knows later that they belong
        together, and that no words in the talk start it. If it isn't said, the lead hears exactly what to add."""
        unbuilt, there = self._store.unbuilt_designs(self._conversation), self._store.names_of_designs(self._conversation)
        for row, one in zip(rows, changes):
            name = _line(one.get("designs") or "")
            if row["kind"] != backlog.ADD or not (unbuilt or name):
                continue
            if name.casefold() == designs.NONE:
                row.update(designs=designs.NONE, beside=unbuilt)
            elif name in there:
                row.update(designs=name, then=f"{row['then']}\nFor the designs “{name}”.")
            elif name:
                raise AeError(f"There are no designs called {name} that the owner could want.", f"There are: {', '.join(there)}." if there else "Leave `designs` out.")
            else:
                raise AeError(f"{rip.why_name_them(unbuilt, 'in each new ticket')}give what they're called there.")

    # The notes

    def _read_notes(self, given: Given) -> str:
        there = self._notes.read()
        return there or "There are no notes yet. `change_notes` begins them."

    def _change_notes(self, given: Given) -> str:
        self._notes.change(str(given.get("old") or ""), str(given.get("new") or ""))
        return "The notes are changed. The version before is kept."

    # Work

    def _work(self, given: Given) -> str:
        if given.get("work"):
            work = self._store.work(self._its_work(given["work"]))
            return going.described(work)[:LONGEST]
        told = in_lines(self._store, self._project["id"])
        return "\n".join([*told, *([] if len(told) > 1 else ["There's no work yet."])])[:LONGEST]

    def _offer_work(self, given: Given) -> str:
        given = {name: value for name, value in given.items() if value is not None}
        main = self._repo(str(given.get("repo") or ""))
        repo, chosen = self._called(main), settings.load_project(main.name)
        before = self._store.switched(self._project["id"]).get(repo)
        about = {name: before["about"].get(name, "") for name in switch.SAME} if before else {}
        about.update({name: given[name] for name in switch.SAME if name in given}, repo=repo)
        about["into"], about["lands"] = _where_it_lands(
            main, chosen, str(about.get("into") or ""), str(about.get("lands") or ""))
        if "checks" not in about:
            if not chosen or not chosen.check_command:
                raise AeError("Say which command checks this project.", "Look in its files. If it has none, give an empty one.")
            about["checks"] = chosen.check_command
        about.setdefault("setup", _setup_of(main))
        about.setdefault("leaves_out", "")
        self._app_of(given, about)
        for name in (*switch.COMMANDS, *switch.APP):
            if isinstance(about.get(name), str):
                about[name] = about[name].strip()
        if about["checks"] == "":  # nothing's left that could leave something out
            about["leaves_out"] = ""
        if before and all(before["about"].get(name, "") == about.get(name, "") for name in switch.SAME):
            return f"That's how it is already, so the owner isn't asked. {switch.told(before)}"
        if about.get("page_command"):
            about["own"] = looking.own(main, looking.declared(about["page_files"]))
        made = self._store.offer(self._conversation, about)
        ready = f"got ready with `{about['setup']}`" if about["setup"] else "with nothing to get it ready"
        checks = f"checked with `{about['checks']}`" if about["checks"] else "checked by nothing"
        where = "stays on this laptop" if about["lands"] == "laptop" else "goes to GitHub as a pull request"
        return (f"The owner is asked as {lead.short(made['id'])}: {ready} and {checks}. It goes into {about['into']} and "
                f"{where}. The answer comes as a message, once ae has tried that. End your turn now.")

    def _app_of(self, given: Given, about: dict) -> None:
        """How the app is started, as the lead gave it, into what the owner is asked. What isn't given stays."""
        if "run" in given:
            about["page_command"] = str(given["run"])
            if "app_setup" not in given:
                about.setdefault("page_setup", "")
        if "port" in given:
            about["page_address"] = f"http://127.0.0.1:{given['port']}/"
        if "files" in given:
            about["page_files"] = str(given["files"])
        if "app_setup" in given:
            about["page_setup"] = str(given["app_setup"])
        if "found_in" in given:
            about["found_in"] = " ".join(str(given["found_in"]).split())[:200]
        if not about.get("page_command", "").strip():
            for name in switch.APP:  # no screen, so nothing about one is asked
                about.pop(name, None)
            return
        about.setdefault("found_in", "")
        about.setdefault("page_setup", "")
        if not about["page_setup"].strip():  # the one command serves both, where it fetches what the app needs
            about["page_setup"] = about.get("setup", "")
        address = about.get("page_address", "")
        if address and (problem := looking.address_problem(address)) or (problem := looking.files_problem(about.get("page_files", ""))):
            raise AeError(problem)

    def _propose_work(self, given: Given) -> str:
        given = {name: value for name, value in given.items() if value is not None}
        yes = _yes(given)
        flow = self._store.flow_of(self._conversation)
        if flow and flow["kind"] == "bug" and not given.get("work"):
            raise AeError("ae makes a quick bug fix's work itself, from what was found.",
                          "To change what it was asked, give its id as `work`.")
        if given.get("work"):
            return self._change_work(self._its_work(given["work"]), given, yes)
        if flow and flow["kind"] == "feature" and flow["at"] == "build":
            raise AeError("ae makes a new feature's work itself, one piece for each ticket, once the owner presses Start building.",
                          "To change what one was asked, give its id as `work`.")
        several = [one for one in given.get("pieces") or () if isinstance(one, Mapping)]
        if several and given.get("ticket"):
            raise AeError("Give either one piece of work, or all of them in `pieces`.")
        made = self._store.propose_together(self._conversation, [self._piece(one) for one in several or [given]], yes)
        self._look()
        if yes:
            return self._started([one["id"] for one in made])
        started, stood = [], []
        for one in made:  # the owner's yes to a stream's plan is one to its tickets
            agreed, why = self._store.start_agreed(one["id"])
            started += [one["id"]] if agreed else []
            stood += [f"Their yes to the plan doesn't start {lead.short(one['id'])}: {why}"] if why else []
        self._works.wake()
        asked = [one for one in made if one["id"] not in started]
        told = [self._started(started, ON_THE_PLAN)] if started else []
        if len(asked) == 1:
            told.append(self._proposed(asked[0]))
        elif asked:
            told += [*(f"- {self._as_proposed(one)}" for one in asked),
                     "The owner sees them as one question. Nothing has begun. The answers come as messages. End your turn now."]
        return "\n".join([*stood, *told])

    def _piece(self, given: Given) -> Row:
        given = {name: value for name, value in given.items() if value is not None}
        id = str(given.get("ticket") or "").strip().lstrip("#")
        if not id:
            raise AeError("Say which ticket the work is for.")
        _refuse(switch.why_not_proposed(
            self._store.switched(self._project["id"]), self._called(self._repo(str(given.get("repo") or "")))))
        ticket = tickets_of(self._project).show(id)
        if ticket.parent and not self._store.stream_of(self._project["id"], ticket.parent):
            # or it could pass for a small fix
            streams.look(self._store, self._project["id"], tickets_of(self._project), wanted=ticket.parent)
        agreed = {**self._agreed(given, {}), workflow.LEVEL: ticket.level}
        if self._from_one_line(ticket.id):  # also what's built later, once a screen part's design is picked
            agreed[workflow.ASKS_MERGE] = True
        _refuse(self._store.why_not_apart(self._conversation, ticket.id, agreed))
        builder = self._agent(given.get("builder"), workflow.BUILDER, _usual_tool(), ticket.level)
        reviewer = self._agent(given.get("reviewer"), workflow.REVIEWER, _reviews_with(self._works.tool, builder["tool"]), ticket.level)
        second = given.get("second_reviewer")
        if reviewer["tool"] != _reviews_with(self._works.tool, builder["tool"]):
            reviewer["named"] = True  # asked for by name, so it goes before the owner's order
        first_review, second_review = workflow.REVIEWS
        return {"ticket": ticket.id, "epic": ticket.parent, "title": _line(given.get("title") or ticket.title), "agreed": agreed, "agents": {
            workflow.BUILDER: builder, first_review: reviewer,
            second_review: self._agent(second, workflow.REVIEWER, reviewer["tool"], ticket.level) if second else reviewer,
        }}

    def _from_one_line(self, ticket: str) -> bool:
        return any(part.get("ticket") == ticket for one in self._store.held_starts()
                   if one["project"] == self._project["id"] for part in one["parts"])

    def fix_piece(self, what: str, right: list[str], repo: str, level: str, design: Row | None = None,
                  without: bool = False) -> tuple[Row, dict[str, Row]]:
        """What's agreed for a quick bug fix that ae makes itself, and who does it: as `propose_work` has it, with the
        tools that the owner chose. `design` is what the owner signed off, and `without` that it had one and has none."""
        chosen = {"design": {name: design[name] for name in ("name", "version", "key")}} if design else (
            {"designs": designs.NONE} if without else {})
        agreed = {**self._agreed({"what": what, "right": right, "repo": repo, **chosen}, {}), workflow.LEVEL: level}
        builder = self._agent(None, workflow.BUILDER, _usual_tool(), level)
        reviewer = self._agent(None, workflow.REVIEWER, _reviews_with(self._works.tool, builder["tool"]), level)
        first_review, second_review = workflow.REVIEWS
        return agreed, {workflow.BUILDER: builder, first_review: reviewer, second_review: reviewer}

    def start_fix(self, ticket: str, part: Given, repo: str, held: Row) -> str:
        """The work of one fix that was held and not stopped, approved. It asks before it merges. Gives its id."""
        piece = self._piece({"ticket": ticket, "what": part["what"], "right": part["right"], "repo": repo, "designs": designs.NONE})
        piece["agreed"][workflow.ASKS_MERGE] = True  # its part isn't on record as this ticket's yet
        (made,) = self._store.propose_together(self._conversation, [piece], held=held)
        return made["id"]

    def _start_fixes(self, given: Given) -> str:
        flow = self._store.flow_of(self._conversation)
        if flow and flow["kind"] in ("bug", "feature"):
            raise AeError("ae makes a flow's work itself.", "Use this in a chat that isn't a flow's.")
        parts = oneline.parts(given.get("parts"))
        main = self._repo(str(given.get("repo") or ""))
        repo = self._called(main)
        _refuse(switch.why_not_proposed(self._store.switched(self._project["id"]), repo))
        self._store.hold_start(self._conversation, str(given.get("line") or ""), parts, repo, self._works.oneline.at())
        self._works.wake()
        return (f"ae shows the owner your line, with what starts and a button to stop it, and starts in {oneline.HOLD} seconds "
                "unless they do. Nothing is started yet, so don't say that it is, and don't repeat the list. Anything they write "
                "before then calls it off: then start again with what still stands. End your turn now.")

    def _stop_work(self, given: Given) -> str:
        found = [self._its_work(one) for one in given.get("work") or ()]
        if not found:
            raise AeError("Say which work, by its id.", "`work` has them.")
        for task in found:
            self._works.hold(task)
        return ("Stopped, and what's built is kept. Only the owner's Continue, on the work's page, lets it go on. Say so in a line.")

    def fix_design(self, name: str, what: str, repo: str, ticket: str = "", pressed: bool = False) -> None:
        """Has a designer draw a screen, on the owner's press: of a quick bug fix, a new feature, or a walkthrough's pick
        with its `ticket`. Like any designs, it takes no yes."""
        main = self._repo(repo)
        called = self._called(main)
        self._store.ask_for_designs(
            self._conversation, ticket=ticket, title=name, pressed=pressed,
            agent=self._agent(None, workflow.DESIGNER, _usual_tool(), tickets.EVERYDAY),
            agreed={"what": what, "count": 1, "repo": called, **self._begins_from(main, called), "right": [], "setup": "",
                    "checks": ""})

    def _start_designs(self, given: Given) -> str:
        given = {name: value for name, value in given.items() if value is not None}
        id = str(given.get("ticket") or "").strip().lstrip("#")
        found = tickets_of(self._project).show(id) if id else None
        ticket = found.id if found else ""
        main = self._repo(str(given.get("repo") or ""))
        repo = self._called(main)
        made = self._store.ask_for_designs(
            self._conversation, ticket=ticket, epic=found.parent if found else None, title=_line(given.get("name") or ""), agent=self._agent(
                given.get("designer"), workflow.DESIGNER, _usual_tool(), found.level if found else tickets.EVERYDAY),
            agreed={
                "what": str(given.get("what") or "").strip(), "count": given.get("how_many"), "repo": repo,
                **self._begins_from(main, repo), "right": [], "setup": "", "checks": "",
            },
        )
        self._works.wake()
        self._look()
        (stage,) = made["workflow"]
        many = _many(made)
        if made["state"] == workflow.DONE or made["held"]:  # asked for again, word for word
            return (f"You had these made before, as {lead.short(made['id'])}, so nothing began now. " + (
                "They're in the talk already." if made["state"] == workflow.DONE else
                "That's stopped, and only the owner lets it go on, at that work on the page. Tell them so."))
        return (f"A designer makes {many} as {lead.short(made['id'])}, with {workflow.TOOLS[stage['tool']]} ({stage['model']}, "
                f"{stage['effort']}). It counts as one of the pieces of work at once, so it can have to wait for its turn. The owner "
                "sees it above this talk, and can stop it. ae tells you once they can try it. Say that in a line, and end your turn.")

    def _change_designs(self, given: Given) -> str:
        given = {name: value for name, value in given.items() if value is not None}
        name, start = _line(given.get("name") or ""), given.get("from_version")
        made = self._store.ask_for_change(
            self._conversation, name=name, start=start if type(start) is int else 0, said=str(given.get("said") or ""),
            what=str(given.get("what") or "").strip(), count=given.get("how_many"),
            **{part: _line(given.get(part) or "") for part in ("changes", "stays", "unsure")},
            agent=self._agent(given["designer"], workflow.DESIGNER, _usual_tool(), self._designs_level(name)) if given.get("designer") else None)
        self._works.wake()
        version, (stage,) = designs.version_of(made["agreed"]), made["workflow"]
        if made["state"] == workflow.DONE or made["held"]:  # asked for again, word for word
            return f"That's version {version}, and it was asked for before, so nothing began now. " + (
                "It's in the talk already." if made["state"] == workflow.DONE else
                "It's stopped, and only the owner lets it go on, at that work on the page. Tell them so.")
        return (f"A designer makes version {version} of “{name}”, with {_many(made)}, as {lead.short(made['id'])}, with {workflow.TOOLS[stage['tool']]}. "
                f"The earlier ones stay, and can still be tried. ae tells you once it's there. Tell the owner now in short lines what changes, what "
                "stays and what you aren't sure of, just as you gave it here. Then end your turn.")

    def _show_designs(self, given: Given) -> str:
        name, version = _line(given.get("name") or ""), given.get("version")
        shown = self._store.show_designs(self._conversation, name, version if type(version) is int else 0, str(given.get("key") or ""))
        return (f"Version {shown['version']} of “{name}” is at the end of this talk now, for the owner to open. If they're trying these designs, it's on "
                "their screen. The later ones stay. Say so in a line.")

    def _drop_designs(self, given: Given) -> str:
        name = _line(given.get("name") or "")
        self._works.drop_named(self._conversation, name, str(given.get("said") or ""))
        return (f"“{name}” is dropped. The talk says so, with “Pick it up again” beside it, as you can have misread them. What was made stays. "
                "Say in one line that you dropped it, and that they can have it back there.")

    def _begins_from(self, main: Path, repo: str) -> Row:
        """The branch that a designer looks at: what work here goes into, or the one that's open in the main folder."""
        yes = self._store.switched(self._project["id"]).get(repo)
        if yes:
            return {name: yes["about"][name] for name in ("into", "lands")}
        chosen = settings.load_project(main.name)
        into = chosen.local_main if chosen and chosen.local_main else worktrees._branch(main)
        if not into:
            raise AeError(f"{main.name} isn't on a branch, so ae can't tell what a designer should look at.", "Ask the owner which one it is.")
        return {"into": into, "lands": workflow.LANDS[0]}

    def _started(self, tasks: list[str], why: str = "On the owner's message, this is approved:") -> str:
        """Each with whether it begins now or what it waits for, as the owner wants to know that too."""
        how, its = self._works.how_they_go(tasks), [self._store.work(task).task for task in tasks]
        return "\n".join([
            why, *(f"- {self._as_proposed(one)} {how[one['id']]}" for one in its),
            *(f"They weren't asked, so tell them this about {lead.short(one['id'])}: {one['agreed']['know']}"
              for one in its if one["agreed"].get("know")),
            "ae does the rest, and tells you what comes of it. Say in a line what you started, and what waits for what."])

    def _change_work(self, task: str, given: Given, yes: str = "") -> str:
        work = self._store.work(task)
        if workflow.is_design(work.task):
            raise AeError(workflow.DESIGNS_STAY, "For the next version of them, use `change_designs`.")
        before = work.task
        now, reviewer = workflow.agents_now(work), given.get("reviewer")
        first_review, second_review = workflow.REVIEWS
        wanted = {workflow.BUILDER: given.get("builder"), first_review: reviewer,
                  second_review: given.get("second_reviewer") or reviewer}
        level = tickets_of(self._project).show(before["ticket"]).level
        moved = before["agreed"].get(workflow.LEVEL, level) != level  # the ticket says another level now
        agents = {whose: self._instead(now[whose], one, whose, level) if isinstance(one, Mapping)
                  else self._instead(now[whose], {"tool": now[whose]["tool"]}, whose, level, anew=True) if moved else now[whose]
                  for whose, one in wanted.items()}
        if agents == now:
            agents = None
        since = workflow.why_not_this_design(work)
        if since and not (given.get("design") or given.get("designs")):
            raise AeError(f"Something happened with its design, so that isn't what the owner would get. What they see: {since}",
                          "Give `design` with the version that they want now, and all that's still loose in it. If they want it built without, give `\"designs\": \"none\"`.")
        asked, title = self._asked_to_start(task), _line(given.get("title") or before["title"])
        agreed = {**self._agreed(given, before["agreed"]), workflow.LEVEL: level}
        if "changed" not in given and (agents or (title, agreed) != (before["title"], before["agreed"])):
            agreed.pop("changed", None)  # that was about the time before
        if yes:
            # Before anyone is stopped for it, and anything changed.
            self._store.why_not_start_on(task, yes, agreed)
            if not agents and (title, agreed) == (before["title"], before["agreed"]):
                _refuse(rip.why_not_as_it_is(work))
        made = self._works.change(task, title=title, agreed=agreed, agents=agents)
        if yes:
            self._store.start_on(task, yes)
            return self._started([task])
        if not workflow.approved(self._store.work(task)) and self._store.start_agreed(task)[0]:
            self._works.wake()
            return self._started([task], ON_THE_PLAN)
        if made["version"] == before["version"] and self._asked_to_start(task) == asked:
            return "That's how it is already, so nothing changed."
        return self._proposed(made)

    def _instead(self, now: Mapping[str, str], wanted: Given, whose: str, level: str, anew: bool = False) -> dict[str, str]:
        """What isn't said stays, unless it's another AI tool, whose models are others, or `anew`."""
        same = not anew and wanted.get("tool", now["tool"]) == now["tool"]
        role = workflow.BUILDER if whose == workflow.BUILDER else workflow.REVIEWER
        return self._agent({**now, **wanted} if same else wanted, role, now["tool"], level)

    def _designs_level(self, name: str) -> str:
        """That of the ticket that these designs are for, if they're for one."""
        ticket = self._store.ticket_of_designs(self._conversation, name)
        return tickets_of(self._project).show(ticket).level if ticket else tickets.EVERYDAY

    def _asked_to_start(self, task: str) -> list[str]:
        return [one["id"] for one in self._store.work(task).decisions if one["kind"] == decisions.WORK]

    def _proposed(self, made: Row) -> str:
        return (f"The owner is asked to approve it as {self._as_proposed(made)} Nothing has begun. The answer comes as a message. "
                + ("They're asked beside the design, with a button for exactly that version and these words. A yes in the talk isn't one, so say that in a line. "
                   + self._built_twice(made) if made["agreed"].get("design") else "") + "End your turn now.")

    def _built_twice(self, made: Row) -> str:
        its = made["agreed"]["design"]
        others = self._store.built_from(its["set"], its["key"], but=made["id"])
        return "" if not others else (
            f"Mind that {designs.which(its)} is the design of other work too: " + ", ".join(f"{lead.short(one['id'])} for ticket {one['ticket']}" for one in others)
            + ". If this isn't meant to be another part of it, tell the owner so. ")

    def _as_proposed(self, made: Row) -> str:
        agreed = made["agreed"]
        by = {one["name"]: f"{workflow.TOOLS[one['tool']]} ({one['model']}, {one['effort']})"
              for one in made["workflow"] if one["role"] != workflow.AE}
        names = workflow.REVIEWS[:1] if workflow.LEVEL in agreed else workflow.REVIEWS
        reviewers = " and then ".join(dict.fromkeys(by[name] for name in names))
        where = "stays on this laptop" if agreed["lands"] == "laptop" else "goes to GitHub as a pull request"
        checks = f"checked with `{agreed['checks']}`" if agreed["checks"] else (
            "checked by nothing, as this project has no checks")
        design = f"built from {designs.which(agreed['design'])}, " if agreed.get("design") else ""
        who = f"{design}built by {by['build']}, reviewed by {reviewers}" if "build" in by else (
            f"taken up from {workflow.branch_told(agreed[workflow.BRANCH])}, so nobody builds it first. Reviewed by {reviewers}, what they find is "
            f"fixed by {by[workflow.FIX]}")
        behind = "" if "build" in by else self._behind(agreed)
        return (f"{lead.short(made['id'])}: {who}, {checks}. It goes into "
                f"{agreed['into']} and {where}. {going.how_many_reviews(agreed)}{behind}")

    def _behind(self, agreed: Row) -> str:
        count = how_far_behind(self._repo(agreed["repo"]), agreed[workflow.BRANCH], agreed["into"], agreed["lands"])
        return "" if not count else (
            f" That branch is {'one commit' if count == 1 else f'{count} commits'} behind {agreed['into']}, and what's new there only comes in at the end. If the "
            f"setup or the checks need something from it, {agreed['into']} has to be merged into that branch first, by whoever works on it. Then propose it again.")

    def _its_work(self, id: Any) -> str:
        found = [one["id"] for one in self._store.tasks(self._project["id"])
                 if len(str(id)) >= 8 and one["id"].startswith(str(id))]
        if len(found) != 1:
            raise AeError(f"There's no work {id}.", "Use the id that's in front of it.")
        return found[0]

    def _agreed(self, given: Given, before: Row) -> Row:
        """What the owner is asked to approve. What isn't given stays, or is as they said for this project. How
        it's got ready and checked is only ever theirs to say, with `offer_work`."""
        takes = ("what", "right", "not", "know", "changed", "into", "lands")
        main = self._repo(str(given.get("repo") or before.get("repo") or ""))
        repo = self._called(main)
        yes = self._store.switched(self._project["id"]).get(repo)
        if not yes:
            raise AeError(workflow.OFF_HERE, "Offer to switch it on with `offer_work` first.")
        about = yes["about"]
        usual = {name: about[name] for name in ("into", "lands")}
        if about["lands"] == "laptop" and before.get("lands") == "github":  # the owner has changed that since
            before = {name: value for name, value in before.items() if name not in ("into", "lands")}
        agreed = {**usual, **before, **{name: given[name] for name in takes if name in given}}
        if about["lands"] == "laptop" and agreed["lands"] != "laptop":
            raise AeError("The owner said that this project's work stays on this laptop.",
                          "If they want that to change, ask with `offer_work`.")
        into, lands = _where_it_lands(main, settings.load_project(main.name), str(agreed["into"]), str(agreed["lands"]))
        agreed.pop("leaves_out", None)
        if about["leaves_out"]:
            agreed["leaves_out"] = about["leaves_out"]
        agreed = self._of_design(given, agreed, main)
        agreed = _of_branch(given, agreed, main, into, lands)
        return {**agreed, "setup": about["setup"], "checks": about["checks"], "repo": repo, "into": into, "lands": lands}

    def _of_design(self, given: Given, agreed: Row, main: Path) -> Row:
        """With the design that it's built from, if one is given now. The lead only names it: all else comes from ae's records."""
        chosen, none = given.get("design"), given.get("designs")
        if chosen is None and none is None:
            if agreed.get("design"):
                self._must_be_in(main, agreed["design"])
            return agreed
        agreed = {name: value for name, value in agreed.items() if name not in ("design", "designs", workflow.AS_OF)}
        if chosen is None:
            if none != designs.NONE:
                raise AeError(f"`designs` is only ever `{designs.NONE}` here.", "To build one of them, give `design`.")
            return {**agreed, "designs": none}
        if none is not None or not isinstance(chosen, Mapping):
            raise AeError("Give either `design`, with a name and a version, or `designs`.")
        version = chosen.get("version")
        name = _line(chosen.get("name") or "")
        its = self._store.to_build(
            self._store.designed_in(self._conversation, name), name, version if type(version) is int else 0, str(chosen.get("key") or ""), chosen.get("loose") or ())
        self._must_be_in(main, its["design"])
        problem = drawings.problem(self._store, its["design"]["set"], its["design"]["key"])
        if problem:
            raise AeError(f"That design can't be shown any more, so it can't be built. {problem}")
        return {**agreed, **its}

    def _must_be_in(self, main: Path, design: Row) -> None:
        there = self._store.repo_of_designs(design["set"])
        if not drawings.same(Path(there), shut.main_of(main) or main):
            raise AeError(f"That design is in {Path(there).name}, and this work is in {main.name}.", "Give the `repo` that it's in.")

    def _called(self, main: Path) -> str:
        """Its name, or its whole path if the project has another of that name."""
        return main.name if [one.name for one in self._repos()].count(main.name) == 1 else str(main)

    def _repos(self) -> list[Path]:
        folders = with_folders([self._project])[0][0]["folders"]
        return [Path(one["path"]) for one in folders if one["repository"]]

    def _repo(self, wanted: str) -> Path:
        repos = self._repos()
        found = [one for one in repos if wanted in ("", str(one), one.name)]
        if len(found) == 1:
            return found[0]
        if not repos:
            raise AeError("This project has no folder with a git repository, so nothing can be built in it.")
        raise AeError(f"Say which repo: {', '.join(str(one) for one in repos)}.")

    def _agent(self, given: Any, role: str, usual: str, level: str) -> dict[str, str]:
        given = given if isinstance(given, Mapping) else {}
        name = str(given.get("tool") or usual)
        if name not in workflow.TOOLS:
            raise AeError(f"ae has no AI tool called {name}.")
        tool = self._works.tool(name)
        if tool.find() is None:
            raise AeError(f"{tool.label} isn't on this laptop, so it can't be the {role}.",
                          "Ask the owner which one they want, and don't choose for them.")
        its = usual_choice(name, role, level)
        return {"tool": name, "model": str(given.get("model") or its.model),
                "effort": str(given.get("effort") or its.effort)}

    def _found(self, id: Any, made: list[Row]) -> Row:
        found = [one for one in made if len(str(id)) >= 8 and one["id"].startswith(str(id))]
        if len(found) != 1:
            raise AeError(f"There's no decision {id}.", "Use the id that's in front of it.")
        return found[0]


def in_lines(store: Store, project: str) -> list[str]:
    """Whether work is on in the project, and how each piece of it is doing."""
    rows = store.tasks(project)
    return [switch.in_a_line(store.switched(project)), *[going.in_a_line(store.work(one["id"])) for one in rows]]


def _of_branch(given: Given, agreed: Row, main: Path, into: str, lands: str) -> Row:
    """With the branch that the work is on already, if the lead names one. The commit and the count come from git."""
    name = _line(given.get(workflow.BRANCH, "")).removeprefix("refs/heads/").removeprefix("refs/remotes/")
    if workflow.BRANCH not in given:
        return agreed
    before, agreed = agreed.get(workflow.BRANCH), {one: value for one, value in agreed.items() if one != workflow.BRANCH}
    if not name:
        return agreed
    now = branch_to_take(main, name, into, lands)
    same = before and (before["name"], before["sha"]) == (now["name"], now["sha"])  # main can have moved, which changes the count
    return {**agreed, workflow.BRANCH: before if same else now}


def usual_choice(tool: str, role: str, level: str = tickets.EVERYDAY) -> settings.Choice:
    """The model and effort that the owner's settings have for this, at this level."""
    return settings.load_settings().choice(tool, level, review=role == workflow.REVIEWER)


def _usual_tool() -> str:
    chosen = settings.load_settings().tool
    return chosen if chosen in workflow.TOOLS else "claude"


def _reviews_with(tool: Any, builder: str) -> str:
    """The first of the owner's reviewers that's on the laptop."""
    order = settings.load_settings().reviewers.split(",")
    return next((name for name in order if tool(name).find() is not None), builder)


def _in_builds(builds: list[Row], name: Any, own: Row | None) -> list[tuple[str, Row]]:
    """The tickets that `name` means, each with its flow. Only in the feature's own chat is a bare number a place in its
    list: elsewhere it's the tracker's."""
    wanted = str(name).strip()
    if not own and wanted.isdigit():
        wanted = f"#{wanted}"
    found = []
    for build in builds:
        every = [*build["listed"], *build["out"]]
        with suppress(AeError):
            id = planning.named(every, wanted)
            found.append((build["flow"], next(one for one in every if one["id"] == id)))
    return found


def _refuse(why: str) -> None:
    if why:
        raise AeError(why)


def _yes(given: Given) -> str:
    """The message that it names, or empty. A name that can't be one is no reason to ask the owner after all."""
    if given.get("yes") is None:
        return ""
    return str(given["yes"]).strip().strip("[]").removeprefix("message").strip() or "none"


def _many(made: Row) -> str:
    return "one design" if made["agreed"]["count"] == 1 else "three designs"


def _line(text: Any) -> str:
    return " ".join(str(text).split())


def _where_it_lands(main: Path, chosen: settings.ProjectSettings | None, into: str, lands: str) -> tuple[str, str]:
    """Which branch, and whether it leaves the laptop. The project's settings say so, or the owner has to."""
    stays = chosen.local_main if chosen else ""
    has_origin = not worktrees._ask(main, "remote", "get-url", "origin").returncode
    if lands == "github" and (stays or not has_origin):
        raise AeError("This project's settings say that its work stays on this laptop." if stays else
                      f"{main.name} has no remote called origin, so its work can't go to GitHub.")
    if not lands and has_origin and not chosen:
        raise AeError("Nobody has said whether this project's work may leave the laptop.",
                      "Ask the owner, and give their answer as `lands`.")
    lands = lands or ("laptop" if stays or not has_origin else "github")
    if into:
        return into, lands
    return (stays or worktrees._branch(main) if lands == "laptop" else worktrees._ask_origin(main)[0]), lands


def _setup_of(main: Path) -> str:
    """The command that installs what the project needs, by the files that say so."""
    found = [next((" ".join(command) for file, _, command in kind if (main / file).is_file()), "")
             for kind in worktrees.INSTALLS]
    return " && ".join(filter(None, found))


def known_tickets(store: tickets.Store, named: set[str]) -> dict[str, Row]:
    """The open tickets, and any other that's named."""
    known = {one.id: as_row(one) for one in store.open_tickets()}
    for id in sorted(named - set(known)):
        try:
            known[id] = as_row(store.show(id))
        except AeError:
            continue  # whoever needs it says that it isn't there
    return known


def _named(changes: list[Given]) -> set[str]:
    named = []
    for one in changes:
        for each in (one, *(part for part in one.get("parts") or () if isinstance(part, Mapping))):
            named += [each.get("ticket"), each.get("into"), each.get("parent"), *(each.get("blocked_by") or ())]
    return {str(id).strip().lstrip("#") for id in named if id}


def _object(properties: Mapping[str, Any], *required: str) -> dict[str, Any]:
    return {"type": "object", "properties": dict(properties), "required": list(required)}
