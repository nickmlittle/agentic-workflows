"""A stream's plan while the lead and the owner make it, and what the owner's yes to it covers.

A plan is a dictionary: the outcome, a rough time, what's agreed, the tickets and what's still open. Each thing in it has an
id, and says in which chat it was added and when. The owner is asked about a copy of it, so what they said yes to stays.

What's agreed is only ever the owner's: whoever adds to it has looked that they said it, and it isn't changed or taken out
here without their answer. An open point that a ticket waits for only goes by their decision too.

After their yes they're asked again only when much changes: another outcome, a quarter more time and at least an hour, or a
ticket that costs money or can't be undone. Any other new ticket ae adds to the stream by itself.

A ticket may name the files that it changes, and which tickets earlier in the plan it follows. See `follows`.
"""

from __future__ import annotations

import hashlib
import json
import re
from typing import AbstractSet as Set, Any, Mapping

from ae.errors import AeError
from ae.rules.decisions import FEATURE, KEEP, LONGEST_MEANS, NO, YES
from ae.rules.going import both_touch

Row = dict[str, Any]

PARTS = ("agreed", "tickets", "open")
MOST = 40  # of each part
LONGEST_OUTCOME, LONGEST_LINE, LONGEST_TEXT = 300, 300, 4_000  # letters
MOST_HOURS = 1_000
LONGEST_TITLE = 250  # of a new ticket: GitHub takes 256
LONGEST_FILE, MOST_FILES = 200, 40  # of a ticket
HEADING = "**Agreed**"  # over what ae writes into an epic's text
MARKS = {"costs_money": "costs money", "cant_be_undone": "can't be undone"}  # what makes a ticket one that they're asked about


def new(outcome: str = "", epic: str = "") -> Row:
    return {"outcome": outcome, "hours": 0, "epic": epic, "agreed": [], "tickets": [], "open": [], "settled": [], "out": {},
            "last": {part: 0 for part in PARTS}}


def _copied(value: Any) -> Any:
    """A copy of its own, as it'd be read back from the database."""
    return json.loads(json.dumps(value))


def change(before: Mapping[str, Any], given: Mapping[str, Any], chat: str, now: str) -> tuple[Row, list[Row]]:
    """The plan with what's given, and what of that goes against what's agreed: that's for the owner, and isn't in it.

    `given` has what the lead gives: `outcome`, `hours`, and what to add, settle, drop or change. What's agreed in it was
    said by the owner: whoever calls has looked."""
    content = _copied(before)
    if "outcome" in given:
        content["outcome"] = _line(given["outcome"], "The outcome", LONGEST_OUTCOME)
    if "hours" in given:
        content["hours"] = _hours(given["hours"])
    for text in given.get("open") or ():
        _add_open(content, _line(text, "An open point"), chat, now)
    for one in given.get("settled") or ():
        _settle(content, one, chat, now)
    for one in given.get("agreed") or ():
        _agree(content, one, chat, now)
    for id in given.get("drop") or ():
        _drop(content, str(id))
    for one in given.get("tickets") or ():
        _add_ticket(content, one, chat, now)
    against = [_against(content, one) for one in given.get("change") or ()]
    return content, against


def against(content: Mapping[str, Any], given: list[Mapping[str, Any]]) -> list[Row]:
    """What these would change of what's agreed, as `change` gives it."""
    return [_against(_copied(content), one) for one in given]


def apply(before: Mapping[str, Any], changes: list[Row], chat: str, now: str) -> Row:
    """With the changes to what's agreed that the owner said yes to."""
    content = _copied(before)
    for one in changes:
        for place, agreed in enumerate(content["agreed"]):
            if agreed["id"] == one["agreed"]:
                if one["to"]:
                    content["agreed"][place] = {**agreed, "what": one["to"], "chat": chat, "added": now}
                else:
                    del content["agreed"][place]
                break
    return content


def decided(one: Mapping[str, Any]) -> Row:
    """Something that was decided without the owner, as it goes on record."""
    return {"what": _line(one.get("what"), "What was decided"), "why": _line(one.get("why"), "Why"),
            "changed": _line(one.get("changed"), "What it changed"),
            "back": _line(one.get("back"), "How to undo it")}


def built(report: Mapping[str, Any], outcome: str, chat: str, now: str) -> Row:
    """A feature's build plan, as its developer reported it, in the shape of a stream's plan."""
    outcome = " ".join(outcome.split())[:LONGEST_OUTCOME]
    tickets = [{**one, "after": [f"t{number}" for number in one.get("after", ())]} for one in report["tickets"]]
    content, _ = change(new(), {**({"outcome": outcome} if outcome else {}), "hours": report["hours"], "tickets": tickets},
                        chat, now)
    for ticket, one in zip(content["tickets"], report["tickets"]):
        if ticket.get("ticket"):  # there already, so it says what the tracker does: its `says`
            says = one.get("says") or one
            _say(ticket, {**says, "files": one["files"]})
    return content


def unsaid(content: Mapping[str, Any]) -> list[str]:
    """The tickets that are there already and that the plan says nothing of, by their numbers. A plan was once recorded
    like that."""
    return [one["ticket"] for one in content["tickets"] if one.get("ticket") and "text" not in one]


def said(content: Mapping[str, Any], found: Mapping[str, Row]) -> Row:
    """The plan with what each of those says, as the tracker has them."""
    whole = _copied(content)
    for ticket in whole["tickets"]:
        if "text" not in ticket and (says := found.get(ticket.get("ticket", ""))):
            _say(ticket, {**says, "files": ticket.get("files") or says["files"]})
    return whole


def _say(ticket: Row, says: Mapping[str, Any]) -> None:
    ticket.update(title=says["title"], text=says["text"], files=list(says["files"]))
    if says.get("level") == "risky":  # never less careful than either has it
        ticket["level"] = "risky"


def adjusted(
    content: Mapping[str, Any], level: str, which: list[Any], drop: list[Any], order: list[Any],
    linked: Mapping[str, Any] = {}, wording: list[Mapping[str, Any]] = [],
) -> tuple[Row, list[str], list[tuple[str, str]]]:
    """A build plan that's recorded, changed on the owner's word before "Start building": the `level` of the tickets in
    `which`, or of all if that's empty, those to `drop`, and all that's left in another `order`. A ticket is named by its
    number in the plan as it's listed, its title, or `#` and its number in the tracker.

    A new order replaces what follows only as two tickets share a file. Against any other follow it's refused. `linked`
    has what each numbered ticket waits for in the tracker, where the start won't unlink it. Also what to tell them, and
    the links to take out of the tracker, each as the ticket and what it waited for."""
    content, said, cut = _copied(content), [], []
    tickets = content["tickets"]
    chosen, gone, wanted = ([named(tickets, one) for one in part] for part in (which, drop, order))
    for id, text in [(named(tickets, one.get("ticket")), _text(one.get("text"))) for one in wording]:
        _found(content, "tickets", id).update(text=text, text_said=True)
    for id in dict.fromkeys(gone):
        title = _found(content, "tickets", id)["title"]
        said += [f"“{one['title']}” was to follow “{title}”, and no longer does. Check that it stands without it."
                 for one in content["tickets"] if id in one.get("after", ()) and one["id"] not in gone]
        _drop(content, id)
    tickets = content["tickets"]
    if not tickets:
        raise AeError("That would leave no ticket to build.")
    if level:
        for one in tickets:
            if not chosen or one["id"] in chosen:
                one.update(level=level, level_said=True)  # it stays so, also if the plan is made again
    if wanted:
        if sorted(wanted) != sorted(one["id"] for one in tickets):
            raise AeError("Give every ticket that stays once in `order`.")
        had = {one["id"]: follows(tickets, one) for one in tickets}
        tickets.sort(key=lambda one: wanted.index(one["id"]))
        for at, one in enumerate(tickets):
            later = {other["id"]: other for other in tickets[at + 1:]}
            waits = {other["id"] for other in later.values() if other.get("ticket") in linked.get(one.get("ticket", ""), ())}
            for id in dict.fromkeys([*(id for id in [*had[one["id"]], *one.get("after", ())] if id in later), *waits]):
                other = later[id]
                if not any(both_touch(mine, theirs) for mine in one.get("files", ()) for theirs in other.get("files", ())):
                    raise AeError(f"“{one['title']}” waits for “{other['title']}”, and they share no file, so it can't "
                                  "come before it.", "Nothing was changed. Tell them that.")
                said.append(f"“{other['title']}” went before “{one['title']}” as they share a file. Now it's the other "
                            "way round. Check that it still works so.")
                if id in one.get("after", ()):
                    one["after"] = [each for each in one["after"] if each != id]
                if id in waits:
                    cut.append((one["ticket"], other["ticket"]))
    return content, said, cut


def named(tickets: list[Row], given: Any) -> str:
    wanted = " ".join(str(given).split()).casefold()
    if wanted.isdigit():
        found = tickets[int(wanted) - 1]["id"] if 0 < int(wanted) <= len(tickets) else ""
    else:
        found = next((one["id"] for one in tickets if wanted == one["title"].casefold()
                      or wanted.startswith("#") and wanted[1:] == one.get("ticket")), "")
    if not found:
        raise AeError(f"There's no ticket “{given}” in the plan.")
    return found


def built_again(report: Mapping[str, Any], given: Mapping[str, Row], outcome: str, chat: str, now: str) -> Row:
    """The same for a plan that's made again, from its tickets as `revised` gives them. One that the writer left out stays
    as the tracker has it, also where that's more than a plan's ticket may say."""
    fits = [{**one, "title": one["title"][:LONGEST_TITLE], "text": "Kept.", "files": []} if one.get("kept") else dict(one)
            for one in report["tickets"]]
    content = built({**report, "tickets": [{name: value for name, value in one.items() if name != "ticket"} for one in fits]},
                    outcome, chat, now)
    for ticket, one in zip(content["tickets"], report["tickets"]):
        if one["ticket"]:
            ticket["ticket"] = one["ticket"]
        if one.get("kept"):
            ticket.update(title=one["title"], text=one["text"], files=list(one["files"]))
    return content


def why_not_start_plain(about: Mapping[str, Any], under_way: bool) -> str:
    """Why a plan that was made in a plain chat starts nothing: two or more tickets are built as a new feature, with its
    design and its review. A stream that's under way goes on as it was."""
    if about.get("flow") or about.get("build") or under_way or len(about["tickets"]) < 2:
        return ""
    return "A plan with two or more tickets isn't built from a plain chat any more. Start it as a new feature."


def as_words(about: Mapping[str, Any]) -> str:
    """What the owner starts a new feature with, from a plain chat's plan."""
    listed = {name: "\n".join(f"- {one[key]}" for one in about[name]) for name, key in (("agreed", "what"), ("tickets", "title"))}
    return "\n\n".join(filter(None, [about["outcome"], about["agreed"] and f"Agreed so far:\n{listed['agreed']}",
                                      f"The tickets we talked about:\n{listed['tickets']}"]))


def started(content: Mapping[str, Any], title: str, chat: str, now: str) -> Row:
    """A build plan as the stream's plan that "Start building" keeps. Nothing said at the interview goes in, as the
    stream's plan is put in the project's tracker, which may be public."""
    outcome = {} if content["outcome"] else {"outcome": " ".join(title.split())[:LONGEST_OUTCOME] or "A new feature"}
    return change(content, outcome, chat, now)[0]


def approval(content: Mapping[str, Any], signed: Any, warned: str = "") -> str:
    """A mark of what "Start building" approves: what's to be built by the plan, and what the owner signed off. A new
    rough time changes nothing. With what a review `warned` of, it's the mark of what a page shows beside the press."""
    built = [[one.get(name) or None for name in ("title", "text", "files", "after", "level", "spike", *MARKS)]
             for one in content["tickets"]]
    return hashlib.sha256(json.dumps([content["outcome"], built, signed, warned], sort_keys=True).encode()).hexdigest()


def changes_approved(content: Mapping[str, Any], outcome_changed: str, approved: Mapping[str, Any] | None = None) -> list[str]:
    """What of a build plan changes what the owner approved, so that they're asked: another outcome, or a ticket that
    costs money or can't be undone. A plan that's made again is held against `approved`, the one that building goes by:
    a quarter more time and at least an hour asks too, and a ticket that they agreed to as such doesn't. None was
    approved before the first plan."""
    said = [f"The outcome would change: {outcome_changed}"] if outcome_changed else []
    agreed = []
    if approved:
        had, needs = approved["hours"], content["hours"]
        if needs > had * 1.25 and needs >= had + 1:
            said.append(f"The rough time would go up from {hours(had)} to {hours(needs)}.")
        # Only the ticket's number says which is which, as a plan that's made again numbers its own anew.
        agreed = [{**one, "id": None} for one in approved["tickets"] if one.get("ticket")]
    return said + [f"“{one['title']}” {words}." for one, words in _marked(content["tickets"], agreed)]


def as_reviewed(tickets: list[Row], made: Mapping[str, str]) -> dict[str, Row]:
    """A plan's tickets by their numbers, as who reviewed it read them. `made` has the number of each."""
    number = {one["id"]: made[one["id"]] for one in tickets if one["id"] in made}
    return {number[one["id"]]: as_ticket(one["title"], one.get("text", ""), one.get("files", ()), one.get("level"),
                                         [number[each] for each in follows(tickets, one) if each in number],
                                         spike=bool(one.get("spike")), **{name: True for name in MARKS if one.get(name)})
            for one in tickets if one["id"] in number}


def as_ticket(title: str, text: str, files: Any, level: str | None, after: Any, **more: Any) -> Row:
    """What's compared of a ticket, so that no way of writing the same reads as a change."""
    lines = str(text or "").replace("\r\n", "\n").replace("\r", "\n").strip().split("\n")
    return {"title": " ".join(title.split()), "text": "\n".join(line.rstrip() for line in lines),
            "files": sorted({one.strip() for one in files if one.strip()}), "level": level or "everyday",
            "after": sorted(after), **more}


def changed_since(reviewed: Mapping[str, Row], now: Mapping[str, Row], epic: str, over: Set[str]) -> list[str]:
    """What of a feature's tickets isn't as it was reviewed, in words. `now` has the open tickets by their numbers, each
    with its `parent`, and `over` those that are merged or dropped. A status and comments count for nothing."""
    found = [f"Ticket {number} was added: {one['title']}." for number, one in now.items()
             if one["parent"] == epic and number not in reviewed and number not in over]
    open_ = set(reviewed) & set(now) - over
    for number in sorted(open_):
        was, is_ = reviewed[number], now[number]
        if is_["parent"] != epic:
            found.append(f"Ticket {number} was taken out of it: {was['title']}.")
        elif any(was[name] != is_[name] for name in ("title", "text", "files", "level")) or (
                set(was["after"]) & open_) != (set(is_["after"]) & open_):  # the order among its own, while open
            found.append(f"Ticket {number} changed: {is_['title']}.")
    return found


def revised(report: list[Row], given: Mapping[str, Row], done: Set[str]) -> list[Row]:
    """The tickets of a plan that's made again, as its writer reported them. `given` has those that were open, by their
    numbers: each stays, as it was if the writer left it out, as none is theirs to drop. One that's done isn't built
    again."""
    kept: list[Row] = []
    place: dict[str, int] = {}  # by its number in the report
    had: set[str] = set()
    for at, one in enumerate(report, 1):
        number = str(one.get("ticket") or "").strip().lstrip("#")
        if number in done:
            continue
        number = number if number in given and number not in had else ""
        had.add(number)
        kept.append({**one, "ticket": number,
                     "after": [str(place[each]) for each in one.get("after", ()) if each in place]})
        place[str(at)] = len(kept)
    for number in sorted(set(given) - had, key=lambda one: (len(one), one)):
        kept.append({**given[number], "ticket": number, "after": [], "kept": True})
    kept = _linked(kept, given)
    titles: set[str] = set()
    for one in kept:  # two of a name would be taken for one ticket
        title, again = " ".join(one["title"].split()), 2
        while title.casefold() in titles:
            title, again = f"{' '.join(one['title'].split())} ({again})", again + 1
        titles.add(title.casefold())
        one["title"] = title
    return kept


def _linked(tickets: list[Row], given: Mapping[str, Row]) -> list[Row]:
    """The same tickets, each after what it waits for. What the writer left out is waited for, and waits, as it did: the
    link isn't theirs to drop. `after` has places in the list, from 1."""
    at = {one["ticket"]: place for place, one in enumerate(tickets) if one["ticket"]}
    waits = [{int(each) - 1 for each in one["after"]} for one in tickets]

    def reaches(one: int, other: int) -> bool:
        return one == other or any(reaches(each, other) for each in waits[one])

    for place, one in enumerate(tickets):
        for number in given.get(one["ticket"], {}).get("after", ()):
            first = at.get(number)
            # Unless the writer turned the two round, as then neither would ever start.
            if first is not None and (one.get("kept") or tickets[first].get("kept")) and not reaches(first, place):
                waits[place].add(first)
    order: list[int] = []

    def put(place: int) -> None:
        if place not in order:
            for each in sorted(waits[place]):
                put(each)
            order.append(place)

    for place in range(len(tickets)):
        put(place)
    numbered = {place: str(number) for number, place in enumerate(order, 1)}
    return [{**tickets[place], "after": sorted((numbered[each] for each in waits[place]), key=int)} for place in order]


def resumed(before: Mapping[str, Any], done: list[Row], again: Mapping[str, Any]) -> Row:
    """The stream's plan once building goes on by a plan that was made again: the tickets that were `done` stay, each
    with its number, and then those of `again`."""
    content = _copied(before)
    tickets: list[Row] = []
    for part in (done, again["tickets"]):
        ids = {one["id"]: f"t{len(tickets) + at}" for at, one in enumerate(part, 1)}
        tickets += [{**one, "id": ids[one["id"]], "after": [ids[each] for each in one.get("after", ()) if each in ids]}
                    for one in _copied(part)]
    content.update(tickets=tickets, hours=again["hours"], outcome=again["outcome"] or content["outcome"], own=[])
    content["last"]["tickets"] = len(tickets)
    return content


def build_tickets(content: Mapping[str, Any]) -> list[Row]:
    """A build plan's tickets as they're listed, with what each follows as numbers."""
    number = {one["id"]: at for at, one in enumerate(content["tickets"], 1)}
    return [{"number": number[one["id"]], "ticket": one.get("ticket", ""), "title": one["title"], "text": one.get("text", ""),
             "files": one.get("files", []), "after": sorted(number[each] for each in follows(content["tickets"], one)), "level": one.get("level", "everyday"),
             "spike": bool(one.get("spike")), "marks": [words for name, words in MARKS.items() if one.get(name)]}
            for one in content["tickets"]]


def listed(content: Mapping[str, Any]) -> str:
    """A build plan for whoever reads it, its tickets numbered."""
    lines = [f"Rough time: {hours(content['hours'])}"]
    for one in build_tickets(content):
        more = [f"files: {', '.join(one['files'])}", f"after {', '.join(map(str, one['after']))}" if one["after"] else "",
                one["level"], "spike" if one["spike"] else "", *one["marks"]]
        named = f", ticket {one['ticket']}" if one["ticket"] else ""
        lines.append(f"{one['number']}. {one['title']}{named} ({'; '.join(filter(None, more))})\n{one['text']}")
    return "\n".join(lines)


def waiting(content: Mapping[str, Any], ticket: Mapping[str, Any]) -> list[str]:
    """The open points that this ticket waits for, in words."""
    return [one["what"] for one in content["open"] if one["id"] in ticket["waits"]]


def why_not_ask(content: Mapping[str, Any]) -> str:
    """Why the owner can't be asked to agree to this yet."""
    missing = [name for name, there in (("an outcome", content["outcome"]), ("a rough time in hours", content["hours"]),
                                        ("a ticket", content["tickets"])) if not there]
    return f"The owner is asked once it has {' and '.join(missing)}." if missing else ""


def asked_about(content: Mapping[str, Any], before: Mapping[str, Any] | None) -> Row:
    """What the owner is asked about, as it is now. `before` is what they were asked about last, so what's new since shows."""
    seen = {one["id"] for part in PARTS for one in (before or {}).get(part, ())}
    about = {name: _copied(content[name]) for name in ("outcome", "hours", "epic", *PARTS)}
    about["new"] = [one["id"] for part in ("agreed", "tickets", "open") for one in content[part] if one["id"] not in seen]
    return about


def needs_yes(content: Mapping[str, Any], yes: Mapping[str, Any] | None, no: Mapping[str, Any] | None) -> bool:
    """Whether the owner is asked, or asked again. `yes` is what they last agreed to, and `no` what they last said not now to,
    if that was later. After a yes, it takes another outcome, much more time, or a ticket that costs money or can't be undone."""
    if no and not yes:
        return any(content[name] != no[name] for name in ("outcome", "hours", *PARTS))
    if no and all(content[name] == no[name] for name in ("outcome", "hours", "tickets")):
        return False
    if not yes:
        return True
    asked = [*yes["tickets"], *(no["tickets"] if no else ())]  # what they said not now to isn't asked about again
    return (content["outcome"] != yes["outcome"] or bool(_marked(content["tickets"], asked))
            or content["hours"] > yes["hours"] * 1.25 and content["hours"] >= yes["hours"] + 1)


def adds(content: Mapping[str, Any], yes: Mapping[str, Any] | None, no: Mapping[str, Any] | None) -> list[Row]:
    """The tickets that are ae's to add to the stream without asking: new since their yes, and not in what they said not now
    to. None while something takes another yes."""
    if not yes or why_not_ask(content) or needs_yes(content, yes, no):
        return []
    had = [*yes["tickets"], *declined(content, yes, no)]
    return [one for one in content["tickets"] if not _in(one, had) and not (one["id"] in content.get("own", ()) and one.get("ticket"))]


def declined(content: Mapping[str, Any], yes: Mapping[str, Any] | None, no: Mapping[str, Any] | None) -> list[Row]:
    """The tickets in the plan that they said not now to after their yes, also one that was taken out and put in again."""
    if not yes or not no:
        return []
    then = [one for one in no["tickets"] if not _in(one, yes["tickets"])]
    titles = {one["title"].casefold() for one in then if not one.get("ticket")}
    return [one for one in content["tickets"] if (_in(one, then) or one["title"].casefold() in titles)
            and not (one["id"] in content.get("own", ()) and one.get("ticket"))]


def _in(ticket: Mapping[str, Any], others: list[Row]) -> bool:
    return any(ticket["id"] == one["id"] or ticket.get("ticket") and ticket.get("ticket") == one.get("ticket") for one in others)


def _marked(tickets: list[Row], agreed: list[Row]) -> list[tuple[Row, str]]:
    """Each ticket that costs money or can't be undone, and they haven't agreed to it as that."""
    return [(one, said) for one in tickets for name, said in MARKS.items()
            if one.get(name) and not _in(one, [then for then in agreed if then.get(name)])]


def agree_options(
    content: Mapping[str, Any], yes: Mapping[str, Any] | None, on: bool, paused: bool = False, under_way: bool = False,
) -> list[Row]:
    """What the owner can press under a plan. The first says what really starts with it. `yes` is what they agreed to before,
    `on` whether work can be built in the project, and `paused` whether its stream is, and `under_way` whether it's that
    or running."""
    if why_not_start_plain(content, under_way):
        return [{"id": FEATURE, "label": "Start it as a new feature",
                 "detail": "It goes on in a chat of its own, with a design or an example, a plan and its review. Nothing starts "
                           "from here."},
                {"id": NO, "label": "Not now", "detail": "Nothing starts. The talk goes on, and the plan stays."}]
    seen = {one["id"] for one in (yes or {}).get("tickets", ())} | set(content.get("own", ()))
    fresh = [one for one in content["tickets"] if one["id"] not in seen]
    held = sum(bool(waiting(content, one)) for one in fresh)
    starts = len(fresh) - held
    wait = f"{_tickets(held)} {'waits' if held == 1 else 'wait'} for what's still open." if held else ""
    moved = bool(yes) and content["outcome"] != yes["outcome"]  # their yes goes by the outcome, so it starts nothing now
    if paused:
        label, detail = "Agree", "The stream is paused, so nothing starts until you continue it."
    elif not on:
        label, detail = "Agree", "Work is switched off here, so nothing is built until you switch it on."
    elif yes:
        more = f"{_tickets(starts, 'new ')} {'starts' if starts == 1 else 'start'} too." if starts else ""
        again = "The agreed tickets go on, with the new outcome." if moved else ""
        why = [f"“{one['title']}” {said}." for one, said in _marked(content["tickets"], yes["tickets"])]
        label, detail = "Agree", " ".join(filter(None, [*why, again, more, wait]))
    else:
        label = "Agree and start" if not content["open"] else (
            f"Agree and start {_tickets(starts)}" if starts else "Agree, nothing starts yet")
        detail = wait
    no = "What you agreed goes on. This isn't added." if yes else "Nothing starts. The talk goes on, and the plan stays."
    if moved:
        no = "Work that has begun goes on. The rest no longer starts on your earlier yes, as the plan has a new outcome."
    if paused and yes and not moved:
        no = "What you agreed stays paused. This isn't added."
    return [{"id": YES, "label": label, "detail": detail}, {"id": NO, "label": "Not now", "detail": no}]


def change_asked(changes: list[Row]) -> tuple[str, str, list[Row]]:
    """The question that asks them to change what they agreed, what it means in a line, and the choices."""
    said = [f"“{one['was']}” becomes “{one['to']}”" if one["to"] else f"“{one['was']}” goes" for one in changes]
    question = (f"You agreed: {changes[0]['was']}. {'Change that?' if changes[0]['to'] else 'Take that out?'}"
                if len(changes) == 1 else f"This goes against {len(changes)} things that you agreed. Change them?")
    means = " ".join(dict.fromkeys(one["why"] for one in changes))
    if len(means) > LONGEST_MEANS:
        means = means[:LONGEST_MEANS - 1].rsplit(None, 1)[0] + "…"
    return question, means, [
        {"id": YES, "label": "Change it" if len(changes) == 1 else "Change them", "detail": "; ".join(said)},
        {"id": KEEP, "label": "Keep what was agreed", "detail": "What you agreed stays as it is."},
    ]


def merged(open_: list[Row], changes: list[Row]) -> list[Row]:
    """The changes that are still asked about, with the new ones. A new one takes the place of one for the same."""
    return [*(one for one in open_ if one["agreed"] not in {new["agreed"] for new in changes}), *changes]


def covers(yes: Mapping[str, Any], made: Mapping[str, str], content: Mapping[str, Any], ticket: str) -> bool:
    """Whether the owner's yes is one to starting this ticket. `yes` is what they agreed to, `made` the ticket of each thing
    in it, and `content` the plan as it is now. It's in both, or ae added it since, the outcome is still that one, and all that
    it ever waited for is decided by them since."""
    then = next((one for one in yes["tickets"] if made.get(one["id"]) == ticket), None)
    if then is None:  # one that ae added to the stream since
        then = next((one for one in content["tickets"] if one["id"] in content.get("own", ()) and one.get("ticket") == ticket), None)
    now = then and next((one for one in content["tickets"] if one["id"] == then["id"] or one.get("ticket") == ticket), None)
    if then is None or now is None or content["outcome"] != yes["outcome"]:
        return False
    return set(then["waits"]) | set(now["waits"]) | set(content["out"].get(ticket, ())) <= set(content["settled"])


def epic_text(old: str, content: Mapping[str, Any], wrote: Set[str] = frozenset()) -> str:
    """The epic's text: the outcome first, then what was there already, then what's agreed. `wrote` is what ae has written
    there for this plan before. Only that goes: what somebody else wrote there stays."""
    parts, agreed = [], [one["what"] for one in content["agreed"]]
    for part in old.strip().split("\n\n"):
        if part.startswith(HEADING):
            lines = [line.strip().removeprefix("- ") for line in part.split("\n")[1:] if line.strip()]
            agreed = [*(line for line in lines if line not in wrote and line not in agreed), *agreed]
        elif part:
            parts.append(part)
    first = " ".join(parts[0].split()) if parts else ""
    top = content["outcome"]
    if first == top:
        top = parts.pop(0)  # as it was written
    elif first in wrote:
        parts.pop(0)
    listed = "\n".join(f"- {one}" for one in agreed)
    return "\n\n".join(filter(None, [top, *parts, listed and f"{HEADING}\n{listed}"]))


def described(content: Mapping[str, Any]) -> str:
    """The plan for the lead, with the ids that it names things by."""
    lines = [f"Outcome: {content['outcome'] or 'none yet'}", f"Rough time: {hours(content['hours'])}"]
    lines += ["Agreed", *([f"- {one['id']} {one['what']}" for one in content["agreed"]] or ["- Nothing."])]
    lines += ["Tickets", *([_ticket_line(content, one) for one in content["tickets"]] or ["- None."])]
    lines += ["Still open", *([f"- {one['id']} {one['what']}" for one in content["open"]] or ["- Nothing."])]
    return "\n".join(lines)


def hours(count: float) -> str:
    return "not said" if not count else f"about {count:g} {'hour' if count == 1 else 'hours'}"


def _tickets(count: int, new_: str = "") -> str:
    return f"{count} {new_}{'ticket' if count == 1 else 'tickets'}"


def _ticket_line(content: Mapping[str, Any], one: Mapping[str, Any]) -> str:
    waits = waiting(content, one)
    named = f"ticket {one['ticket']}" if one.get("ticket") else "new"
    more = [f"files: {touches(one)}" if one.get("files") else "", f"after {', '.join(one['after'])}" if one.get("after") else "",
            f"waits for: {chr(59).join(waits)}" if waits else ""]
    return f"- {one['id']} {one['title']} ({named}){''.join(f', {each}' for each in more if each)}"


def _new_id(content: Row, part: str) -> str:
    content["last"][part] += 1
    return f"{part[0]}{content['last'][part]}"


def _room(content: Row, part: str) -> None:
    if len(content[part]) >= MOST:
        raise AeError(f"A plan has up to {MOST} of those. Make this stream smaller, or plan a second one.")


def _add_open(content: Row, text: str, chat: str, now: str) -> None:
    if any(one["what"].casefold() == text.casefold() for one in content["open"]):
        return
    _room(content, "open")
    content["open"].append({"id": _new_id(content, "open"), "what": text, "chat": chat, "added": now})


def _agree(content: Row, one: Mapping[str, Any], chat: str, now: str) -> None:
    text = _line(one.get("what"), "What's agreed")
    if any(each["what"].casefold() == text.casefold() for each in content["agreed"]):
        return
    _room(content, "agreed")
    content["agreed"].append({"id": _new_id(content, "agreed"), "what": text, "chat": chat, "added": now,
                              **{name: one[name] for name in ("quote", "decision") if one.get(name)}})


def _settle(content: Row, one: Mapping[str, Any], chat: str, now: str) -> None:
    point = _found(content, "open", one.get("open"))
    content["open"].remove(point)
    content["settled"].append(point["id"])
    _agree(content, one, chat, now)


def _drop(content: Row, id: str) -> None:
    if id.startswith("a"):
        raise AeError("What's agreed only goes if the owner says so.", "Give it in `change`, with an empty `to`.")
    if id.startswith("o"):
        point = _found(content, "open", id)
        if any(point["id"] in one["waits"] for one in content["tickets"]):
            raise AeError(f"A ticket waits for it, so only the owner's decision takes {id} off.", "Give it in `settled`.")
        content["open"].remove(point)
        return
    ticket = _found(content, "tickets", id)
    content["tickets"].remove(ticket)
    for one in content["tickets"]:
        if id in one.get("after", ()):
            one["after"] = [other for other in one["after"] if other != id]
    if ticket.get("ticket") and ticket["waits"]:  # what it waited for stays with it, if it comes back
        content["out"][ticket["ticket"]] = sorted({*content["out"].get(ticket["ticket"], ()), *ticket["waits"]})


def _add_ticket(content: Row, given: Mapping[str, Any], chat: str, now: str) -> None:
    number = str(given.get("ticket") or "").strip().lstrip("#")
    title = _line(given.get("title"), "A ticket's title")
    waits = [_point(content, one) for one in given.get("waits") or ()]
    same = next((one for one in content["tickets"] if (one.get("ticket") == number if number else one["title"].casefold() == title.casefold())), None)
    row = {"title": title, "waits": list(dict.fromkeys(waits))}
    row.update((name, True) for name in (*MARKS, "spike") if given.get(name))
    if given.get("level"):
        row["level"] = str(given["level"])
    if "files" in given:
        row["files"] = _files(given["files"])
    if "after" in given:
        earlier = content["tickets"][:content["tickets"].index(same)] if same else content["tickets"]
        row["after"] = list(dict.fromkeys(_earlier(earlier, one) for one in given["after"] or ()))
    if given.get("why"):
        row["why"] = _line(given["why"], "Why it's added")
    if not number and len(title) > LONGEST_TITLE:
        raise AeError(f"A new ticket's title is up to {LONGEST_TITLE} characters.")
    if same and same.get("ticket") and "text" in same and "text" in given and _text(given["text"]) != same["text"]:
        raise AeError(f"Ticket {same['ticket']} is made already, so the plan doesn't have its text any more.", "Change it with `propose_tickets`.")
    if number:
        row["ticket"] = number
        if given.get("as_written"):  # what the ticket says now, so the card can show all a yes covers
            row["as_written"] = str(given["as_written"])
    elif same is None or "text" in given:
        row.update(text=_text(given.get("text")), type=str(given.get("type") or "feature"))
    if same:
        same.update({name: value for name, value in row.items() if name != "waits" or "waits" in given})
        return
    _room(content, "tickets")
    if number:
        row["waits"] = sorted({*row["waits"], *content["out"].pop(number, ())} - set(content["settled"]))
    content["tickets"].append({"id": _new_id(content, "tickets"), "chat": chat, "added": now, **row})


def _files(given: Any) -> list[str]:
    """Each is one name, as they're written on one line of the ticket, with commas between them."""
    if not isinstance(given, (list, tuple)) or len(given) > MOST_FILES:
        raise AeError(f"A ticket's files are a list of up to {MOST_FILES} paths.")
    found = [str(one).strip() for one in given]
    if any(not one or len(one) > LONGEST_FILE or re.search(r"[,;\n\r]", one) for one in found):
        raise AeError(f"Each of a ticket's files is one path of up to {LONGEST_FILE} characters.")
    return list(dict.fromkeys(found))


def _earlier(tickets: list[Row], named: Any) -> str:
    """The id of the ticket before this one that's named, by its id, number or title. Only an earlier one, so that no
    two can wait for each other."""
    wanted = " ".join(str(named).split()).casefold().lstrip("#")
    found = next((one["id"] for one in tickets
                  if wanted in (one["id"], one.get("ticket"), one["title"].casefold())), None)
    if not found:
        raise AeError(f"“{named}” isn't a ticket that comes earlier in the plan.",
                      "A ticket follows only those that are above it. Give the one that goes first first.")
    return found


def follows(tickets: list[Row], ticket: Mapping[str, Any]) -> list[str]:
    """The ids of the tickets that this one waits for: those that it names in `after`, and each earlier one in the plan
    that changes one of its files. `tickets` are in the plan's order."""
    earlier = tickets[:[one["id"] for one in tickets].index(ticket["id"])]
    shared = [one["id"] for one in earlier
              if any(both_touch(mine, theirs) for mine in ticket.get("files", ()) for theirs in one.get("files", ()))]
    return list(dict.fromkeys([*ticket.get("after", ()), *shared]))


def touches(ticket: Mapping[str, Any]) -> str:
    """Its files, as the line on the ticket that says what it changes."""
    return ", ".join(ticket.get("files", ()))


def _point(content: Row, named: Any) -> str:
    """An open point, by its id or in its words."""
    wanted = " ".join(str(named).split()).casefold()
    found = next((one["id"] for one in content["open"] if wanted in (one["id"], one["what"].casefold())), None)
    if not found:
        raise AeError(f"There's no open point “{named}”.", "Give it in `open` too.")
    return found


def _against(content: Row, given: Mapping[str, Any]) -> Row:
    agreed = _found(content, "agreed", given.get("agreed"))
    to = _line(given["to"], "What it'd be") if str(given.get("to") or "").strip() else ""
    if to == agreed["what"]:
        raise AeError(f"That leaves {agreed['id']} as it is.")
    return {"agreed": agreed["id"], "was": agreed["what"], "to": to, "why": _line(given.get("why"), "Why it should change")}


def _found(content: Row, part: str, id: Any) -> Row:
    found = next((one for one in content[part] if one["id"] == id), None)
    if not found:
        raise AeError(f"There's no {id} in the plan.")
    return found


def _line(text: Any, what: str, longest: int = LONGEST_LINE) -> str:
    line = " ".join(str(text or "").split())
    if not line or len(line) > longest:
        raise AeError(f"{what} is one line of up to {longest} characters.")
    return line


def _text(text: Any) -> str:
    whole = str(text or "").strip()
    if not whole or len(whole) > LONGEST_TEXT:
        raise AeError(f"A new ticket needs a text, of up to {LONGEST_TEXT} characters.")
    return whole


def _hours(count: Any) -> float:
    if isinstance(count, bool) or not isinstance(count, (int, float)) or not 0 < count <= MOST_HOURS:
        raise AeError("The rough time is a number of hours.")
    return count
