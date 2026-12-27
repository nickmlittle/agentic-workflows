"""The panel's page for a break, from asking for it to what the fresh lead says.

What happens behind it is in `lead_break`. It goes on when the owner leaves this page.
"""

from __future__ import annotations

import sys
from functools import partial
from pathlib import Path
from typing import Callable

from ae import overview
from ae.agents import LEAD, Agent
from ae.commands import terminals as opening
from ae.lead_break import (
    CLOSING,
    EARLY,
    FAILED,
    NEEDS_OWNER,
    NOTHING,
    OPENING,
    OVER,
    WAITING,
    WRITING,
    Break,
    where_it_stands,
)
from ae.overview import Project
from ae.panel import BACK, Frame, Make, Page, Panel, Row, Text, back, fits_a_phone, say
from ae.plain import cut, plain, wrap
from ae.status import DONE, NEEDS_YOU, STARTING, UNKNOWN, WORKING

GoTo = Callable[[Panel, Agent], None]
FRESH = "A fresh lead carries on"
ONLY_TICKETS = "The fresh one only reads the tickets"
MOST_ASKS = 4  # lines, for the fresh lead's question
GOES_ON = "You can leave this page: it goes on by itself."
if sys.platform == "darwin":
    GOES_ON = "You can put your phone away: the Mac goes on with this."


def of(panel: Panel) -> dict[Path, Break]:
    """The breaks that are under way or need the owner, by the project's folder."""
    return panel.kept.setdefault("breaks", {})


def _of(panel: Panel, folder: Path, lead: Agent | None) -> Break | None:
    """The project's. Not one that waits for the owner, if they've changed its lead themselves."""
    job = of(panel).get(folder)
    if job is None or job.at not in NEEDS_OWNER:
        return job
    # One without a window is still being opened. It may be the break's own, seen just before that failed.
    is_over = lead.run != job.run and bool(lead.window) if lead else job.at == NOTHING
    if lead and job.at == NOTHING and not is_over:
        # It has gone on since, or has written something down after all.
        found = opening.handover_of(folder.name, lead)
        is_over = lead.doing != DONE or bool(found and found.is_latest)
    if is_over:
        del of(panel)[folder]
        return None
    return job


def status(panel: Panel, project: Project, room: int = 200) -> str:
    """How a project is doing, on one line."""
    job = _of(panel, project.folder, project.lead)
    if job and job.at != OVER:
        return "its break needs you" if job.at in NEEDS_OWNER else "taking a break"
    return overview.status(project, room)


def is_under_way(panel: Panel, project: Project) -> bool:
    """Or needs the owner. Until it's over, nothing else is done with the lead."""
    job = _of(panel, project.folder, project.lead)
    return job is not None and job.at != OVER


def row(panel: Panel, project: Project, go_to: GoTo) -> Row:
    go = partial(panel.push, take_a_break(panel, project.folder, go_to))
    if is_under_way(panel, project):
        return Row("see break", "See how its break is going", go)
    return Row("break", "Take a break", go, FRESH, sub=FRESH)


def goodbye(panel: Panel) -> str:
    """Where each break stands that wasn't over when ae was closed."""
    return " ".join(filter(None, map(where_it_stands, of(panel).values())))


def others_go_on(project: Project) -> str:
    """Empty if the lead is the only one there."""
    many = sum(agent.role != LEAD for agent in project.open)
    if not many:
        return ""
    return f"Your other {'agent keeps' if many == 1 else f'{many} agents keep'} working."


def is_busy_with_it(agent: Agent, who: str = "It's") -> str:
    since = overview.ago(agent.since)
    return f"{who} in the middle of something{'' if since == 'now' else f', for {since} now'}."


def _wants(lead: Agent) -> str:
    """What it asks the owner, as a sentence."""
    why = overview.why(lead)
    return f"  It {'asks ' if why.startswith(chr(34)) else ''}{why}"


def take_a_break(panel: Panel, folder: Path, go_to: GoTo) -> Make:
    jobs, name = of(panel), plain(folder.name)
    title = f"A break for {name}"

    def is_shown() -> bool:
        return panel.stack[-1].kept.get("break") == folder and not panel.is_small

    def over(job: Break) -> None:
        """The fresh lead is there. If the owner is elsewhere, the first page has it at the top."""
        if jobs.get(folder) is job and not is_shown():
            del jobs[folder]
            panel.news.append(f"{name} has a fresh lead. It waits for your answer.")

    def new_job(lead: Agent) -> Break:
        jobs[folder] = Break(panel, folder.name, lead.run, over)
        return jobs[folder]

    def without(lead: Agent) -> None:
        (jobs.get(folder) or new_job(lead)).go_on_without()

    def stop() -> None:
        job = jobs.get(folder)
        if job and not job.stop():
            panel.message = "It's too late to stop: its lead is being closed."
            return
        jobs.pop(folder, None)
        panel.pop()
        panel.message = "No break. The lead is still there."

    def give_up() -> None:
        jobs.pop(folder, None)
        panel.pop()

    def end(lead: Agent | None = None) -> None:
        jobs.pop(folder, None)
        panel.home()
        if lead:
            go_to(panel, lead)

    def visit(lead: Agent) -> Row:
        return Row("visit", "Go to it, and answer", partial(go_to, panel, lead))

    def look_at(lead: Agent) -> Row:
        return Row("look", "Go to it, and look", partial(go_to, panel, lead))

    def go_without(lead: Agent) -> Row:
        return Row("without", "Break without it", partial(without, lead), ONLY_TICKETS,
                   sub=ONLY_TICKETS)

    @fits_a_phone
    def make(frame: Frame, wide: int, high: int) -> Page:
        frame.kept["break"] = folder
        project = next((one for one in panel.seen.projects if one.folder == folder), None)
        lead = project.lead if project else None
        job = _of(panel, folder, lead)
        if job is None:
            return before(project, lead, wide)
        if job.at == OVER:
            return is_over(job, lead, wide, high)
        if job.at == NOTHING and lead:
            return Page(title, [
                Text("The lead wrote nothing down.", True), Text(),
                *say("It's still open, and nothing is lost.", wide), Text(),
                Row("again", "Ask it again", job.begin), look_at(lead), go_without(lead),
                Row(BACK, "Stop, and keep this lead", stop)])
        if job.at == FAILED:
            return failed(job, lead, wide)
        return under_way(project, lead, job, wide)

    def before(project: Project | None, lead: Agent | None, wide: int) -> Page:
        """What it is, or what's in the way of it."""
        not_now = back(panel, "Not now")
        if project is None or lead is None:
            return Page(title, [Text("Its lead isn't open.", True), Text(), back(panel)])
        if lead.status == NEEDS_YOU:
            return Page(title, [
                Text("Its lead stopped with an error.", True), Text(),
                *say("It can't hand over like this.", wide), Text(),
                look_at(lead), go_without(lead), not_now])
        if lead.doing == NEEDS_YOU:
            return Page(title, [
                Text("Its lead is asking you something.", True), Text(cut(_wants(lead), wide - 2)),
                Text(), *say("It can't hand over before you've answered. Then come back here.", wide),
                Text(), visit(lead), not_now])
        if lead.doing == UNKNOWN:
            return Page(title, [
                Text("ae can't tell what its lead is doing.", True), Text(),
                *say('So say "break" to it yourself. Once it has written its handover, close it '
                     "here, and start a fresh lead.", wide), Text(),
                look_at(lead), go_without(lead), not_now])
        busy, go_on = lead.doing in (WORKING, STARTING), others_go_on(project)
        words, hint = "Take the break", "It takes about a minute"
        if busy:
            words, hint = "Take the break when it's done", "You don't have to wait here"
        return Page(title, [
            *([*say(is_busy_with_it(lead, "Its lead is"), wide, bold=True), Text()] if busy else []),
            *say("The lead writes down what's only in your conversation. Then ae closes it, and "
                 "opens a fresh one that carries on from there.", wide), Text(),
            *([*say(go_on, wide), Text()] if go_on else []),
            Row("take later" if busy else "take", words, lambda: new_job(lead).begin(), hint, hint),
            not_now])

    def is_over(job: Break, lead: Agent | None, wide: int, high: int) -> Page:
        said, asked = overview.said_and_asked(job.said)
        if lead and lead.doing == NEEDS_YOU:
            said, asked = "", overview.why(lead)
        asks = [line for line in wrap(asked, wide - 4) if line]
        if len(asks) > MOST_ASKS:
            asks = [*asks[: MOST_ASKS - 1], "..."]
        after = say(f"It's called {name}-{LEAD}, as before.", wide)
        # What's left for what it says: not its title, the question, two choices, what comes after
        # them, and the empty lines.
        room = max(2, high - 2 - (len(asks) + 2 if asks else 0) - 3 - len(after))
        says = [line for line in wrap(said, wide - 4) if line]
        if len(says) > room:  # what it says matters more
            room, after = room + len(after) + 1, []
        if len(says) > room:
            says = [*says[: room - 1], "..."]
        out: list = []
        for words, lines in (("It says:", says), ("And asks you:" if says else "It asks you:", asks)):
            if lines:
                out += [Text(words, True), *(Text(f"  {line}") for line in lines), Text()]
        if not out:
            out = [*say("It's open, but ae can't tell what it says.", wide, bold=True), Text()]
        return Page(f"{name} has a fresh lead", [
            *out, Row("answer", "Go to it, and answer", partial(end, lead)),
            Row(BACK, "Later. It's first on the list", end), *([Text(), *after] if after else [])],
            leave=end)

    def failed(job: Break, lead: Agent | None, wide: int) -> Page:
        head, kept = "The break didn't work.", ""
        if job.closed:
            head = "The fresh lead didn't open."
            kept = "The last lead is closed, and what it wrote down is kept."
        elif lead:
            kept = "Its lead is still open, and nothing is lost."
        lines = [*say(head, wide, bold=True), Text(), *say(f"{job.problem} {kept}".strip(), wide), Text()]
        if not kept:  # there's nothing to try again with
            return Page(title, [*lines, Row(BACK, "Back", give_up)], leave=give_up)
        return Page(title, [*lines, Row("retry", "Try again", job.try_again),
                            back(panel, "Back, and do it later")])

    def under_way(project: Project | None, lead: Agent | None, job: Break, wide: int) -> Page:
        at, steps = job.at, [
            *([(WAITING, "Wait until it's done")] if job.waited else []),
            (WRITING, "Write down what just came in" if job.again else "Write down what's only there"),
            (CLOSING, "Close it"), (OPENING, "Open a fresh lead"),
        ]
        order, out = [WAITING, WRITING, CLOSING, OPENING], []
        for step, words in steps:
            when = "done" if order.index(step) < order.index(at) else "now" if step == at else "next"
            out.append(Text(f"{when:<6}{words}", step == at))
        out.append(Text())
        rows, early = [], at in EARLY
        if early and lead and lead.doing == NEEDS_YOU:
            had_error = lead.status == NEEDS_YOU
            out += [Text("It stopped with an error." if had_error else "It's asking you something.", True)]
            out += [] if had_error else [Text(cut(_wants(lead), wide - 2))]
            out += [*say("The break goes on once you've answered.", wide), Text()]
            rows.append(visit(lead))
        elif early and job.why_not:
            out += [*say(f"It can't be told yet: {job.why_not}. ae tries again.", wide), Text()]
        elif at == WRITING and job.again:
            out += [*say("A message came in after it had written. So it adds that first.", wide), Text()]
        else:
            go_on = others_go_on(project) if project else ""
            out += [*say(f"{go_on} {GOES_ON}", wide), Text()]
        if early:
            rows.append(Row("stop", "Stop, and keep this lead", stop))
        return Page(title, [*out, *rows, back(panel, "Back. The break goes on")])

    return make
