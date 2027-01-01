"""What Now shows: all of it in one answer, so that the page only draws it.

A row for each stream that's under way or paused, or is still planned and has work under way, one for each project's small
fixes, each stream that's only planned, the
same as a row for each that's done, for its chat, what waits for the owner, what was done since they were last here, what
was decided without them, and the chat that each stream opens.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence

from ae.errors import AeError
from ae.rules import backlog, fixing, flows, planning, streams, switch, workflow
from ae.rules.decisions import CANT, FAILED, HELD, MERGE, PLAN, QUESTION, SWITCH, TICKETS, seeing, tried
from ae.rules.going import PAUSE, STOPPED_BY_OWNER, TESTS

Row = Mapping[str, Any]

SHOWN = (streams.UNDER_WAY, streams.PAUSED)
UNFINISHED = (workflow.PROPOSED, workflow.GOING)
# The fixed flow. A round that was added comes before the merge, so it counts as the step before that.
FLOW = {"build": "Build", "first review": "First review", "fix": "Fix", "second review": "Second review",
        "final fixes": "Final fixes", "done": "Merge"}
STEPS = len(FLOW)
MERGE_STAGE = "done"  # its time is mostly the owner's
ENOUGH = 2  # pieces of finished work, before the time left is told
BEGUN = ("in progress", "done")  # statuses of a ticket that somebody has worked on
WHO = {"builder": "Developer", "reviewer": "Reviewer", "designer": "Designer", "ae": "Merge"}
# Seconds with nothing heard from an agent before it counts as silent. A command of its own can run long without a word.
SILENT, SILENT_RUNNING = 5 * 60, 15 * 60
DOES = {"read": "Reads", "edit": "Changes", "run": "Runs", "search": "Searches for", "web": "Looks up",
        "helper": "Asks a helper:", "other": "Uses"}
MOST_SAID = 80  # letters of a step on a row


def answer(records: Mapping[str, Any]) -> dict[str, Any]:
    """`records` is what's on record, all from one moment: see `ae.service.now`."""
    since = records["since"]
    stages: dict[str, list[Row]] = {}
    for one in records["stages"]:
        stages.setdefault(one["task"], []).append(one)
    tasks = [one for one in records["tasks"] if not workflow.is_design(one)]
    going = [one for one in records["tasks"] if _in_flight(one, records)]
    flights = {one["id"]: _flight(one, stages.get(one["id"], []), records) for one in going}
    took = {one["id"]: seconds for one in tasks if one["state"] == workflow.DONE and (seconds := _took(stages.get(one["id"], [])))}

    listed = [one for one in records["streams"]
              if streams.shows(one, records["plans"], records["tasks"], records["conversations"])]

    # A piece of work can be approved before its stream's plan is, so such a stream is shown as any other.
    # So is one that a flow is going on in, also while it waits for the owner and nothing is being built or drawn.
    talks = {one["id"]: one["stream"] for one in records["conversations"]}
    begun = {one["stream"] for one in going} | {talks.get(one["conversation"]) for one in records["flows"] if one["at"]}
    projects, planned = [], []
    for project in records["projects"]:
        its = [one for one in records["tasks"] if one["project"] == project["id"]]
        rows = [_stream(one, its, records, flights, took) for one in records["streams"]
                if one["project"] == project["id"]
                and (one["state"] in SHOWN or one["state"] == streams.PLANNED and one["id"] in begun)]
        fixes = _fixes([one for one in its if not one["stream"] and not workflow.is_design(one)], flights, since)
        designs = [flights[one["id"]] for one in its
                   if workflow.is_design(one) and not one["stream"] and one["id"] in flights]
        if rows or fixes or designs:
            projects.append({"project": project["id"], "name": project["name"], "streams": rows, "fixes": fixes,
                             "designs": designs})
        mine = [{"id": one["id"], "title": one["title"]} for one in listed
                if one["project"] == project["id"] and one["state"] == streams.PLANNED and one["id"] not in begun]
        if mine:
            planned.append({"project": project["id"], "name": project["name"], "streams": mine})

    return {
        "since": since,
        "projects": projects,
        "planned": planned,  # apart from `projects`, as nothing of these has started
        # Streams that are done have no row, but their chats still say how their items went.
        "over": [_stream(one, records["tasks"], records, flights, took) for one in listed if one["state"] == streams.DONE],
        "opens": {one["id"]: _opens(one, records) for one in listed},
        "waits": sorted([*_waits(records, [one for one in records["decisions"] if not one["pressed"]]), *_unpassed(records)],
                        key=lambda one: one["asked"]),
        # Answers just pressed, that can still be taken back: nothing has acted on these yet. `press` says which press.
        "pressed": [{**one, "press": row["pressed"], "choices": row["pending"]["choices"]}
                    for row in records["pressed"] for one in _waits(records, [row])],
        # What became of those that can't be any more: answered, or the question was withdrawn and it wasn't taken.
        "settled": [{**one, "press": row["pressed"], "state": row["state"], "why": row["why"]}
                    for row in records["settled"] for one in _waits(records, [row])],
        "seeing": _seeing(records),  # where agents can't see a project's app, which planning goes by
        "done": _done(tasks, since, records["built"]),
        "decided": _decided(records),
        "stopped": records["stopped"],  # all work, by the owner
        "builds": records.get("builds", []),  # streams that are builds of Plan and backlog
        "flows": _flows(records),
    }


def _flows(records: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Where each flow is, by its chat, with its steps in order and in the flow's own words."""
    projects = {one["id"]: one["project"] for one in records["conversations"]}
    found = []
    for flow in records["flows"]:
        run = flows.run_of(flow)
        found.append({
            "flow": flow["id"], "conversation": flow["conversation"], "project": projects[flow["conversation"]],
            "kind": run.kind, "mode": run.mode, "at": run.at, "face": run.face, "face_why": run.face_why,
            "agreed": flow["agreed"] or [], "still_open": flow["still_open"], "turned": flow["turned"], "to_change": flow["to_change"],
            "example": flow["example"], "example_signed": run.face == "back" and run.signed, "plan": _plan(flow, run),
            "paused": bool(flow["paused"]), "skippable": _skippable(run, bool(flow["started"])), "undo": flow["undo"],
            "fix": _fix(flow, records["fixes"].get(flow["id"])),
            "design": _design(flow, run),
            "started": flow["started"] and {"same": flow["started"]["same"]},
            "build": _build(flow, run, records), "check": _marked_to_try(flow, run), "walk": _walk(flow),
            "copy": _copy(flow, run),
            "spots": _spots(flow),
            "steps": [{"block": one.name, "title": one.title, "note": one.note, "state": run.states[one.name],
                       "signs": one.signs, "changed": step["changed"], "write_up": step["write_up"], "reading": _read(flow, step)}
                      for one, step in zip(flows.blocks(run), _in_order(flow, run))],
        })
    return found


def _plan(flow: Row, run: flows.Run) -> dict[str, Any] | None:
    """A feature's build plan as its page shows it, from Plan review on. `reviewed` is whether that was done for the plan
    as it is, and `asks` what of it changes what the owner approved."""
    kept = flow["plan"]
    if not kept or run.states.get("plan") != "done":
        return None
    content = kept["content"]
    # Gone back to, Plan review is to be done again.
    step = next(one for one in flow["steps"] if one["block"] == "review")
    reviewed = bool(kept["reviewed"]) and (run.at != "review" or kept["reviewed"] == step["changed"])
    return {"seen": flow["shown"], "outcome": content["outcome"], "hours": content["hours"], "tickets": planning.build_tickets(content), "reviewed": reviewed,
            "findings": kept["findings"],
            "fixing": not kept["reviewed"] and bool(kept["findings"]), "asks": planning.changes_approved(content, kept["outcome_changed"], flow["approved"])}


def _build(flow: Row, run: flows.Run, records: Mapping[str, Any]) -> dict[str, Any] | None:
    """A started feature's tickets, each in the column that it's at, as its Build step shows them."""
    if not flow["started"] or run.at not in ("build", "check", ""):
        return None
    made = flow["started"]["outcome"].get("made", {})
    project = flow["started"]["project"]
    over = {one["ticket"] for one in records["stream_tickets"] if one["project"] == project and one["status"] in streams.OVER}
    works = {one["ticket"]: one for one in records["tasks"] if one["flow"] == flow["id"] and not workflow.is_design(one)}
    dropped = {one["ticket"] for one in records["stream_tickets"] if one["project"] == project and one["status"] == streams.DROPPED}
    rows, gone = [], []
    for number, item in enumerate(flow["started"]["about"]["tickets"], 1):
        ticket = made.get("tickets", {}).get(item["id"])
        work, column, more = works.get(ticket), "lined", {}
        if ticket in dropped:
            gone.append(item["title"])
            continue
        if ticket in over or work and work["state"] == workflow.DONE:
            column = "merged"
        elif work and _in_flight(work, records):
            stages = [one for one in records["stages"] if one["task"] == work["id"]]
            more = _flight(work, stages, records)
            if any(one["task"] == work["id"] for one in records["attempts"]):  # one that's held back is still lined up
                column = "review" if more["name"] in (FLOW["first review"], FLOW["second review"], FLOW[MERGE_STAGE]) else "building"
        rows.append({"state": "", "why": "", "step": 0, "of": 0, "name": "", "chat": None, **more,
                     "number": number, "title": item["title"], "ticket": ticket, "column": column})
    write_up = next(one["write_up"] for one in flow["steps"] if one["block"] == "build")
    why = made.get("why", "") if made.get("state") == backlog.FAILED else write_up if run.at == "build" else ""
    why = " ".join(filter(None, [why, gone and f"Dropped, so not built: {', '.join(gone)}."]))
    return {"tickets": rows, "why": why, "failed": made.get("state") == backlog.FAILED}


def _marked_to_try(flow: Row, run: flows.Run) -> dict[str, Any] | None:
    """What the owner has said at Your check of the things of the try that shows there."""
    if run.kind != "feature" or run.at != "check":
        return None
    last = _read(flow, next(one for one in flow["steps"] if one["block"] == "check"))
    kept = flow["tried"] or {}
    return {"marks": kept["marks"] if last and kept.get("reading") == last["id"] else {}}


def _copy(flow: Row, run: flows.Run) -> dict[str, Any] | None:
    """The practice copy of a Your check, if what's on record is of this time at that step: see `ae.service.pictures`."""
    kept = flow["practice"]
    if run.at != "check" or not kept:
        return None
    if kept["of"][0] != next(one["changed"] for one in flow["steps"] if one["block"] == "check"):
        return None
    return {name: kept.get(name, "") for name in ("state", "url", "commit", "why", "how")}


def _design(flow: Row, run: flows.Run) -> dict[str, Any] | None:
    """What a flow's page says of its design: a bug's fix that's designed first, or a front end feature's. None for
    other flows."""
    if run.kind != "bug" and (run.kind, run.face) != ("feature", "front"):
        return None
    signed = flow["signed"]
    return {
        "wanted": run.face == "front", "making": flow["drawn"]["making"], "set": flow["drawn"]["set"],
        "found": flow["screens"], "seen": flow["seen"],  # the press that sets a design aside says what it went by
        "signed": {name: signed[name] for name in ("name", "version", "key")} if signed else None,
    }


def _fix(flow: Row, shown: Row | None) -> dict[str, Any] | None:
    """A bug flow's fix, or the ticket that waits for the owner's press before there is one."""
    draft = flow["draft"] if flow["at"] == "fix" else None  # or the owner skipped it
    if not shown and not draft:
        return None
    return {**(shown or {}), "draft": draft}


def _walk(flow: Row) -> dict[str, Any] | None:
    """A walkthrough's pictures, as they're now. `task` is what they're kept under: see `ae.service.pictures`."""
    taken = flow.get("shoot")
    return taken and {"id": taken["id"], "state": taken["state"], "why": taken["why"], "task": f"walk-{flow['id']}",
                      "screens": [{name: one[name] for name in ("name", "picture", "why")} for one in taken["shots"]]}


def _spots(flow: Row) -> dict[str, Any] | None:
    """A walkthrough's pins and picks, and what the tickets of what's picked would say."""
    kept = flow.get("spots")
    if not kept:
        return None
    pins = [{name: one[name] for name in ("id", "screen", "x", "y", "state", "why")} for one in kept["pins"]]
    picks = [{name: one[name] for name in (
        "id", "pin", "text", "face", "screen", "ticket", "example", "drawn", "drawing", "design", "work", "building",
        "begun", "files", "risky")}
        | {"picked": bool(one["picked"]), "signed": bool(one["signed"])} for one in kept["picks"]]
    return {"pins": pins, "picks": picks, "tickets": fixing.pick_tickets_text([one for one in picks if one["picked"]])}


def _read(flow: Row, step: Row) -> dict[str, Any] | None:
    """The last reading of this time at the step, or for a step that's done the one that finished it, as the page shows it.
    What it found is None until there's a report."""
    mine = [one for one in flow["readings"] if one["block"] == step["block"]
            and (one["state"] == workflow.DONE if step["state"] == "done" else one["since"] == step["changed"])]
    last = mine[-1] if mine else None
    if not last:
        return None
    report = last["report"] or {}
    return {"id": last["id"], "state": last["state"], "why": last["why"], "found": report.get("found"), **{
        name: report.get(name) for name in ("summary", "items", "question", "sensitive", "changes_screen")}}


def _in_order(flow: Row, run: flows.Run) -> list[Row]:
    steps = {one["block"]: one for one in flow["steps"]}
    return [steps[one.name] for one in flows.blocks(run)]


def _skippable(run: flows.Run, started: bool) -> bool:
    """Whether the step it's at may be skipped. Nothing says yet that the work isn't sensitive."""
    try:
        flows.skip(run, {"sensitive": True, "started": started})
    except AeError:
        return False
    return True


def _opens(stream: Row, records: Mapping[str, Any]) -> dict[str, str | None]:
    """The chat where the stream is read, and the plan to show beside it: a chat can have plans of several streams. It's
    the stream's own chat, or else the chat that its latest plan came from, which may be another stream's by now. `chat` is
    None if one has to be made."""
    plans = sorted(streams.plans_of(stream, records["plans"]), key=lambda one: one["made"], reverse=True)
    own = _chats(stream, records)
    if own:
        return {"chat": own[0], "plan": plans[0]["id"] if plans else None}
    there = {one["id"] for one in records["conversations"] if one["project"] == stream["project"]}
    plan = next((one for one in plans if one["conversation"] in there), None)
    if plan:
        return {"chat": plan["conversation"], "plan": plan["id"]}
    return {"chat": None, "plan": plans[0]["id"] if plans else None}


def _in_flight(task: Row, records: Mapping[str, Any]) -> bool:
    """It has begun, or it was approved and can't: ae keeps it as proposed until its first agent."""
    if task["state"] == workflow.GOING:
        return True
    work = records["works"].get(task["id"])
    return task["state"] == workflow.PROPOSED and bool(work) and workflow.approved(work)


def _stream(stream: Row, tasks: Sequence[Row], records: Mapping[str, Any], flights: Mapping[str, Row], took: Mapping[str, float]) -> dict[str, Any]:
    mine = [one for one in tasks if one["stream"] == stream["id"]]
    work = [one for one in mine if not workflow.is_design(one)]
    flight = [flights[one["id"]] for one in mine if one["id"] in flights]
    busy = {one["ticket"] for one in work if one["id"] in flights}
    finished = {one["ticket"] for one in work if one["state"] == workflow.DONE} - busy
    proposed = {one["ticket"] for one in work if one["state"] == workflow.PROPOSED and one["id"] not in flights}

    total, done, lined = 0, [], []
    for one in records["stream_tickets"]:
        if one["stream"] != stream["id"] or one["status"] == streams.DROPPED:
            continue
        total += 1
        # ae's record of a ticket can be out of date, so work that's done counts too, unless there's more to do
        if one["ticket"] in busy:
            continue
        if one["status"] == streams.DONE or (one["ticket"] in finished and one["ticket"] not in proposed):
            done.append(one)
        else:
            lined.append({"ticket": one["ticket"], "title": one["title"]})
    recent = {one["ticket"] for one in work if _new(one, records["since"])}
    # The work that finished each ticket, the latest if there were more. None if it was done by hand.
    by = {one["ticket"]: one["id"] for one in sorted(work, key=lambda one: one["ended"] or "") if one["state"] == workflow.DONE}
    finished_items = [{"ticket": one["ticket"], "title": one["title"], "task": by.get(one["ticket"]),
                       "chat": records["built"].get(by.get(one["ticket"]))} for one in done]

    return {
        "id": stream["id"], "epic": stream["epic"], "title": stream["title"], "outcome": stream["outcome"],
        "state": stream["state"], "phase": stream["phase"], "phases": stream["phases"],
        "total": total, "done": len(done), "done_since": len(recent & {one["ticket"] for one in done}),
        "added": _added(stream, records), "finished": finished_items,
        "chats": _chats(stream, records),
        "flight": flight, "next": lined, "held_off": [],  # nothing can be held off yet
        "left": None if records["stopped"] else _left(stream, work, total - len(done), flight, took),
    }


def _chats(stream: Row, records: Mapping[str, Any]) -> list[str]:
    """A stream's chats. The first is the one that its links go to: where it was planned, if that's one of them, as
    `mainChat` has it on the page."""
    mine = [one["id"] for one in records["conversations"] if one["stream"] == stream["id"]]
    plans = [one for one in records["plans"] if one["stream"] == stream["id"] and one["conversation"] in mine]
    first = [max(plans, key=lambda one: one["made"])["conversation"]] if plans else []
    return list(dict.fromkeys(first + mine))


def _fixes(tasks: Sequence[Row], flights: Mapping[str, Row], since: str) -> dict[str, Any] | None:
    flight = [flights[one["id"]] for one in tasks if one["id"] in flights]
    lined = [{"task": one["id"], "ticket": one["ticket"], "title": one["title"]}
             for one in tasks if one["state"] == workflow.PROPOSED and one["id"] not in flights]
    done = sum(_new(one, since) for one in tasks)
    return {"flight": flight, "next": lined, "done_since": done} if flight or lined or done else None


def _flight(task: Row, stages: Sequence[Row], records: Mapping[str, Any]) -> dict[str, Any]:
    now = sorted((one for one in stages if one["version"] == task["version"]), key=lambda one: one["place"])
    at = next((one for one in now if one["state"] not in (workflow.DONE, workflow.SKIPPED)), now[-1] if now else None)
    if workflow.is_design(task):
        step, of, name = 1, 1, "Design"
    else:
        of = STEPS
        stage = at["name"] if at else "done"
        step = list(FLOW).index(stage) + 1 if stage in FLOW else STEPS - 1
        name = FLOW.get(stage) or stage.rstrip("0123456789 ").capitalize()
    paused = _is_paused(task, records)
    state, why = _how(task, records, paused, name)
    tries = [one for one in records["attempts"] if one["task"] == task["id"]]
    chat = next((one["id"] for attempt in reversed(tries) for one in records["worker_conversations"]
                 if one["attempt"] == attempt["id"]), None)
    stands = _stands(task, records, state, paused)
    on = next((one for one in reversed(tries) if one["state"] == workflow.GOING), None)
    role = on["role"] if on else "designer" if workflow.is_design(task) else _role(at["name"] if at else "done")
    last = records.get("latest", {}).get(task["id"])
    return {"task": task["id"], "ticket": task["ticket"], "title": task["title"], "step": step, "of": of, "name": name,
            "who": WHO[role], "does": _does(last) if on and role != "ae" else "", "worked": records.get("worked", {}).get(task["id"], 0),
            "silent": _silent(task, records, last) if on and stands in ("running", "pausing") else None,
            "state": state, "why": why, "chat": chat, "paused": paused, "stands": stands,
            "until": records.get("limits", {}).get(task["id"]) if stands == "limit" else None,
            "tool": work.last["tool"] if (work := records["works"].get(task["id"])) and _quiet(work) == "limit" else ""}


def _role(stage: str) -> str:
    """Who's at a stage while no agent is."""
    return "reviewer" if "review" in stage or stage.startswith("look") else "ae" if stage == MERGE_STAGE else "builder"


def _does(last: Row | None) -> str:
    """An agent's latest step, or what it said last, as a few words."""
    if not last:
        return "Starting"
    about = (last["text"].strip().splitlines() or [""])[0]
    if last["kind"] == "activity" and last["what"] in ("read", "edit"):
        parts = about.replace("\\", "/").split("/")
        if parts[0] == "" or parts[0].endswith(":") or len(about) > MOST_SAID:  # the file's name is at the end
            about = "/".join(parts[-2:])
    about = f"{about[:MOST_SAID]}…" if len(about) > MOST_SAID else about
    if last["kind"] == "message":
        return about or "Starting"
    if last["tests"]:
        return "Runs the tests"
    return f"{DOES.get(last['what'], 'At work on')} {about}".strip()


def _silent(task: Row, records: Mapping[str, Any], last: Row | None) -> int | None:
    """For how many seconds nothing has been heard from its agent, once that's long enough to tell."""
    heard = records.get("silent", {}).get(task["id"])
    running = bool(last) and last["kind"] == "activity" and last["what"] == "run" and last["state"] == "going"
    return round(heard) if heard is not None and heard >= (SILENT_RUNNING if running else SILENT) else None


def _stands(task: Row, records: Mapping[str, Any], state: str, paused: bool) -> str:
    """How it stands in one word, which the new screens have a mark and words for: `off`, `stopped`, `refused`, `limit`,
    `stuck`, `asked`, `pausing` once its step is done, `paused`, `turn`, `ready` while it gets its copy, or `running`."""
    work = records["works"].get(task["id"])
    if work:
        if workflow.is_off(work):
            return "off"
        if quiet := _quiet(work):
            return quiet
    if state in ("stuck", "waits"):
        return "asked" if state == "waits" else state
    if work and (review := workflow.review_now(work)) and review["waits"]:
        return "limit"
    going = bool(work and work.going)
    if paused:
        return "pausing" if going else "paused"
    if state == "queued" and not going and task["turn"]["for"] != TESTS:
        return "turn"
    return "ready" if task["state"] == workflow.PROPOSED else "running"


def _quiet(work: workflow.Work) -> str:
    """Why it only waits, and asks nothing that the owner doesn't know already: they stopped it or said no to its merge,
    or its AI tool is out of usage. Empty if it's something else. As `whyHeld` on the page has it."""
    held = work.task["held"]
    if held == STOPPED_BY_OWNER:
        return "stopped"
    if not held and work.stage and workflow.at_limit(work) and work.stage["plan"]["role"] != workflow.REVIEWER:
        return "limit"
    merge = next((one for one in reversed(work.decisions) if one["kind"] == MERGE), None)
    if merge and merge["state"] == "answered" and merge["choices"][:1] == ["no"] \
            and workflow.why_it_waits(work).startswith("You said"):
        return "refused"
    return ""


def _is_paused(task: Row, records: Mapping[str, Any]) -> bool:
    """By itself, with its stream or with all work."""
    return records["stopped"] or bool(task["paused"]) or any(
        one["id"] == task["stream"] and one["state"] == streams.PAUSED for one in records["streams"])


def _how(task: Row, records: Mapping[str, Any], paused: bool, step: str) -> tuple[str, str]:
    """`stuck` with why, `stopped` by the owner, `waits` for their answer to what's asked, `paused`, `queued` behind other
    work, or `working`. What was stuck keeps its reason while it's paused."""
    if task["held"] == STOPPED_BY_OWNER:
        return "stopped", task["held"]
    work = records["works"].get(task["id"])
    why = workflow.why_it_waits(work) if work else task["held"]
    asked = [one for one in records["decisions"] if _task_of(one, records) == task["id"]]
    held = next((one for one in asked if one["kind"] == HELD), None)
    if work and (held or why) and workflow.second_failed(work):
        return "stuck", "stopped on an error"
    if held or why:
        return "stuck", why or held["question"]
    if asked:
        return "waits", asked[0]["question"]
    turn = task["turn"]
    if turn:
        return ("paused" if turn["for"] == PAUSE else "queued"), turn["words"]
    if work and (review := workflow.review_now(work)):
        return "working", review["row"]
    return "working", f"Finishing {step}, then it pauses." if paused else ""


def _task_of(decision: Row, records: Mapping[str, Any]) -> str | None:
    """A worker's question is in its own conversation, which goes by its attempt."""
    if decision["task"]:
        return decision["task"]
    talk = next((one for one in records["worker_conversations"] if one["id"] == decision["conversation"]), None)
    attempt = talk and next((one for one in records["attempts"] if one["id"] == talk["attempt"]), None)
    return attempt["task"] if attempt else None


def _waits(records: Mapping[str, Any], asked: Sequence[Row]) -> list[dict[str, Any]]:
    """Each of these open questions, the oldest first, with what it's about."""
    tasks = {one["id"]: one for one in records["tasks"]}
    talks = {one["id"]: one for one in (*records["conversations"], *records["worker_conversations"])}
    by_id = {one["id"]: one for one in records["streams"]}
    flowing = {one["conversation"] for one in records["flows"]}
    found = []
    for one in sorted(asked, key=lambda one: one["asked"]):
        task = tasks.get(_task_of(one, records) or "")
        stream = by_id.get((task or talks.get(one["conversation"]) or {}).get("stream") or "")
        # A plan to agree to, and any question in a chat of a stream that nobody has begun, which is about its plan. One
        # of a flow's chat is about that flow.
        plan = one["kind"] == PLAN or (not task and bool(stream) and stream["state"] == streams.PLANNED
                                       and one["conversation"] not in flowing and one["kind"] in (QUESTION, TICKETS))
        title = task["title"] if task else stream["title"] if stream else (talks.get(one["conversation"]) or {}).get("title", "")
        work = records["works"].get(task["id"]) if task and one["kind"] == HELD else None
        found.append({
            **({"quiet": quiet} if work and (quiet := _quiet(work)) else {}),
            **{name: one[name] for name in ("kind", "project", "conversation", "question", "about", "options", "pick", "pick_why",
                                            "many", "asked")},
            "decision": one["id"], "plan": plan, "stream": stream["id"] if stream else None,
            "task": task["id"] if task else None, "ticket": task["ticket"] if task else "", "title": title,
        })
        if one["kind"] == PLAN and (held := _held(records, one["project"])):
            found[-1]["held"] = held
        was = records.get("replaced", {}).get(one.get("replaces"))
        if was:
            found[-1].update(replaces={name: was[name] for name in ("question", "options", "choices", "words")},
                             replaces_why=one["replaces_why"])
    return found


def _held(records: Mapping[str, Any], project: str) -> str:
    """Why a plan there can't be agreed yet."""
    offers = [one for one in records["decisions"] if one["kind"] == SWITCH and one["project"] == project]
    on = {yes["about"]["repo"]: yes for yes in records["switches"] if yes["project"] == project}
    return "" if records.get("no_pictures") else switch.why_plan_waits(on, offers)


def _seeing(records: Mapping[str, Any]) -> list[dict[str, Any]]:
    planned = {one["project"] for one in records["decisions"] if one["kind"] == PLAN}
    found = []
    for yes in records["switches"]:
        state = seeing(yes)
        # A laptop that can't take pictures is only said of where a plan is being made.
        if state == FAILED or state == CANT and yes["project"] in planned:
            found.append({"project": yes["project"], "state": state,
                          "conversation": (yes["outcome"].get("see") or {}).get("planning") or yes["conversation"]})
    return found


def _unpassed(records: Mapping[str, Any]) -> list[dict[str, Any]]:
    """A yes to building whose commands didn't pass when ae tried them waits for the owner again, to have them tried once
    more or used as they are."""
    failed = {one["id"]: one for one in records["switches"] if tried(one) == FAILED}
    return [{**one, "failed": failed[one["decision"]]["outcome"]["try"]} for one in _waits(records, list(failed.values()))]


def _done(tasks: Sequence[Row], since: str, built: Mapping[str, str]) -> list[dict[str, Any]]:
    """The latest first."""
    return [{"task": one["id"], "project": one["project"], "stream": one["stream"], "ticket": one["ticket"],
             "title": one["title"], "ended": one["ended"], "conversation": one["conversation"], "chat": built.get(one["id"])}
            for one in sorted((one for one in tasks if _new(one, since)), key=lambda one: one["ended"], reverse=True)]


def _decided(records: Mapping[str, Any]) -> list[dict[str, Any]]:
    """What was added or decided without the owner, and they haven't kept or undone, the latest first."""
    return [{**{name: one[name] for name in ("id", "project", "stream", "what", "why", "changed", "back", "made", "ticket", "undoing")},
             "chat": _talk_about(one, records), "undo": can_undo(one, records["tasks"], records["stream_tickets"])}
            for one in sorted(records["decided"], key=lambda one: one["made"], reverse=True) if not one["how"]]


def _talk_about(decided: Row, records: Mapping[str, Any]) -> str | None:
    """The chat to talk a decision over in: where it was made. For one from before that was noted, the first chat of its
    stream, or else the project's latest chat of no stream. None if there's neither."""
    if decided["conversation"]:
        return decided["conversation"]
    its = sorted((one for one in records["conversations"] if one["project"] == decided["project"] and not one["away"]),
                 key=lambda one: one["made"])
    own = [one for one in its if decided["stream"] and one["stream"] == decided["stream"]]
    other = [one for one in its if not one["stream"]]
    return own[0]["id"] if own else other[-1]["id"] if other else None


def can_undo(decided: Row, tasks: Sequence[Row], tickets: Sequence[Row] = ()) -> bool:
    """Whether ae can undo it itself without the risk of losing anything. It can only take out a ticket that it added, and
    only while no work has begun on it. What a lead decided otherwise is to be talked about."""
    number, project = decided["ticket"], decided["project"]
    return bool(number) and not any(
        one["project"] == project and one["ticket"] == number
        and (one["state"] not in (workflow.PROPOSED, workflow.DROPPED) or one["worktree"]) for one in tasks
    ) and not any(one["project"] == project and one["ticket"] == number and one["status"] in BEGUN for one in tickets)


def _added(stream: Row, records: Mapping[str, Any]) -> int:
    """How many tickets of the stream were added after the owner's plan for it was put in place, however they came: by
    its plan, or straight under its epic."""
    if stream["had"] is None:  # no agreed plan of it was put in place yet
        return 0
    in_it = {one["ticket"] for one in records["stream_tickets"]
             if one["stream"] == stream["id"] and one["status"] != streams.DROPPED}
    return len(in_it - set(stream["had"]))


def _new(task: Row, since: str) -> bool:
    """Done after the owner was last here. Nothing is, if they never were."""
    return task["state"] == workflow.DONE and bool(since) and task["ended"] > since


def _took(stages: Sequence[Row]) -> float:
    return sum(one["seconds"] or 0 for one in stages if one["name"] != MERGE_STAGE)


def _left(stream: Row, work: Sequence[Row], open_: int, flight: Sequence[Row], took: Mapping[str, float]) -> int | None:
    """How long still, in seconds, roughly: as long as finished tickets of this stream took, or else any. None if there's
    nothing to go by, or nothing goes on."""
    if stream["state"] != streams.UNDER_WAY or not open_:
        return None
    mine = [took[one["id"]] for one in work if one["id"] in took]
    known = sorted(mine if len(mine) >= ENOUGH else took.values())
    if len(known) < ENOUGH:
        return None
    middle = (known[(len(known) - 1) // 2] + known[len(known) // 2]) / 2
    behind = sum((one["step"] - 1) / one["of"] for one in flight)  # what those in flight have behind them
    at_it = sum(one["state"] == "working" for one in flight)  # the others get nowhere meanwhile
    return round(middle * max(open_ - behind, 0) / max(at_it, 1))
