"""The panel's pages for tidying up: every worktree in the projects folder, and deleting them.

What the lead dev is asked and says, and its fixes, are in `tidy_lead`.
"""

from __future__ import annotations

import time
from functools import partial
from typing import Callable

from ae import agents, settings, worktrees
from ae.commands import worktrees as tidying
from ae.commands.worktrees import Listed
from ae.panel import Frame, Make, Page, Panel, Row, Text, back, in_words, say
from ae.plain import column, cut, plain, width, wrap
from ae.plain import count as _count
from ae.plain import joined as _and
from ae.status import NEEDS_YOU, STARTING, STOPPED, UNKNOWN
from ae.tidy_lead import DONE, READING, Reading
from ae.tidy_lead import STOPPED as STOPPED_EARLY
from ae.tidy_lead import as_a_part as _as_a_part
from ae.tidy_lead import in_words_for
from ae.tidy_lead import named as _named
from ae.worktrees import EMPTY, MERGED, OPEN, UNMERGED, UNSURE

PATIENCE = 3  # seconds before the list is shown while a slow repo is still being looked at
DAY = 86400

GROUPS = (
    (MERGED, "Merged into main: probably safe to delete"),
    (EMPTY, "Nothing in it yet: someone may have just begun"),
    (OPEN, "Pull request open: its branch is kept"),
    (UNSURE, "Can't tell if it's merged: its branch is kept"),
    (UNMERGED, "Not merged: its branch is kept"),
)
OUT_OF_REACH = "Can't tell, as GitHub can't be reached: its branch is kept"


class Listing:
    """What the page knows. Filled in by another thread, by way of `panel.post`."""

    def __init__(self) -> None:
        self.there: dict[str, Listed] = {}
        self.problems: list[tuple[str, str]] = []
        self.ticked: set[str] = set()
        self.looked = self.total = 0
        self.waiting: tuple[str, ...] = ()
        self.done = False
        self.was_shown = False
        self.began = time.monotonic()

    @property
    def in_order(self) -> list[Listed]:
        """As the groups are, those with an agent at work last, and then the oldest first."""
        kinds = [kind for kind, _ in GROUPS]
        return sorted(self.there.values(), key=lambda one: (
            kinds.index(one.found.kind), one.at_work is not None, one.found.state.changed, one.id))

    @property
    def chosen(self) -> list[Listed]:
        return [one for one in self.in_order if one.id in self.ticked]

    @property
    def is_shown(self) -> bool:
        return self.done or bool(self.there) and time.monotonic() - self.began > PATIENCE


# Words


def _age(changed: float) -> str:
    days = int(max(0, agents.clock() - changed) // DAY)
    if days < 2:
        return "yesterday" if days else "today"
    if days < 14:
        return f"{days} days"
    return f"{days // 7} weeks" if days < 60 else f"{days // 30} months"


def _changed(one: Listed) -> str:
    age = _age(one.found.state.changed)
    return f"Last changed {age}{'' if age in ('today', 'yesterday') else ' ago'}."


def _cannot_go(one: Listed) -> bool:
    return bool(one.found.state.stays)


def _is_easy(one: Listed) -> bool:
    return one.found.kind == MERGED and not one.loses and not _cannot_go(one)


def _goes_whole(one: Listed) -> bool:
    """Its branch too, so there's nothing to say before it's deleted."""
    return _is_easy(one) and (one.found.branch_goes or not one.found.state.branch)


def _env(one: Listed) -> str:
    env = one.found.state.env
    return plain(env[0].name) if len(env) == 1 else f"{len(env)} .env files"


def _lost(one: Listed) -> list[str]:
    """What no branch keeps."""
    state = one.found.state
    return [
        *([_count(len(state.files), "uncommitted file")] if state.files else []),
        *([_env(one)] if state.env else []),
        *([f"{_count(state.loose, 'commit')} on no branch"] if state.loose else []),
    ]


def _agent_is(one: Listed) -> str:
    assert one.at_work
    doing = one.at_work[1]
    return {STARTING: "starting", NEEDS_YOU: "waiting for you"}.get(doing, "working")


def _own(found: worktrees.Found) -> int:
    """How many commits main hasn't got: after a squash, only those that came later."""
    return found.since or found.commits


def _where(found: worktrees.Found) -> str:
    """Where those are besides here."""
    if found.only_here is None:
        return "and GitHub has others"
    if not found.only_here:
        return "on GitHub too"
    return "only here" if found.only_here >= _own(found) else f"{found.only_here} only here"


def _pull_words(pull: worktrees.Pull) -> str:
    if pull.draft:
        return "still a draft"
    return {"APPROVED": "approved", "CHANGES_REQUESTED": "changes asked for"}.get(
        pull.decision, "waiting for review")


def _fact(one: Listed) -> str:
    """What helps most to decide, in a few words."""
    found, state = one.found, one.found.state
    if _cannot_go(one):
        return "! ae can't delete it safely"
    if one.at_work:
        return f"! its agent is {_agent_is(one)}"
    if state.files:
        return f"! {_count(len(state.files), 'file')} not committed"
    if state.loose:
        return f"! {_count(state.loose, 'commit')} on no branch"
    if state.env:
        differs = len(state.env) == 1 and state.env[0].how.startswith("differs")
        if differs:
            return f"! its {_env(one)} is different"
        return f"! {_env(one)} {'is' if len(state.env) == 1 else 'are'} only here"
    base = found.around.base
    if found.kind in (MERGED, EMPTY):
        if found.pull:
            return f"merged as #{found.pull.number}"
        alone = "only on this laptop" if base and base.local and not found.around.shared else ""
        if found.kind == EMPTY:
            return alone or "no commits of its own"
        return ", ".join(filter(None, ["merged", alone]))
    if found.kind == OPEN:
        return f"#{found.pull.number}, {_pull_words(found.pull)}"
    if base is None:
        return "ae can't compare it"
    if found.since:
        return f"{_count(found.since, 'commit')} since #{found.pull.number} merged"
    if found.around.only_here:
        return f"{_count(found.commits, 'commit')}, not in {base.main} here"
    return f"{_count(found.commits, 'commit')}, {_where(found)}"


def _copies(found: worktrees.Found) -> str:
    """How many commits, and where."""
    where = _where(found)
    said = {"on GitHub too": " and GitHub has a copy", "only here": " and no copy anywhere else",
            "and GitHub has others": " and GitHub has others on that branch"}
    return f"{_count(found.commits, 'commit')},{said.get(where, f' {where}')}."


def _more(one: Listed) -> str:
    """The same in whole sentences, with what there's no room for beside it."""
    found, main = one.found, plain(one.project)
    base, shared = found.around.base, found.around.shared
    home = ""
    if base and base.local and not shared:
        home = f"{main} is only on this laptop."
    elif found.around.kept:
        home = f"The work of {main} stays on this laptop."
    commits = _count(found.commits, "commit")
    if found.kind == MERGED:
        if found.pull:
            return f"Merged as #{found.pull.number}."
        if base.local:
            return f"Merged into its own {plain(base.main)}. {home}".strip()
        return f"All of it is on {plain(base.main)}."
    if found.kind == EMPTY:
        return "No commits and no files of its own."
    if found.kind == OPEN:
        number = found.pull.number
        words = {"waiting for review": "waits for review", "approved": "is approved",
                 "still a draft": "is still a draft"}
        said = _pull_words(found.pull)
        return f"Pull request #{number} {words.get(said, 'has changes asked for')}."
    if base is None:
        return found.around.why
    if found.kind == UNSURE:
        if found.around.only_here:
            if not found.around.kept:
                return f"Only compared with {plain(base.main)} here, as it has no origin."
            why = f"Compared with this laptop's {plain(base.main)} only."
            # What git last heard. Without a copy that it knows of, there may still be one.
            return f"{why} {_copies(found)}" if found.on_origin else why
        if one.is_out_of_reach:
            return f"GitHub can't be asked whether it's merged. {_copies(found)}"
        return f"It isn't on GitHub, so ae can't tell. {commits}."
    if home:
        return f"{commits}, not in its own {plain(base.main)}. {home}"
    if found.pull and found.since:
        added = f"{_count(found.since, 'commit')} {'was' if found.since == 1 else 'were'} added"
        where = {"only here": " Only here."}.get(_where(found), "")
        return f"#{found.pull.number} merged, but {added} after it.{where}"
    if found.pull:
        return f"#{found.pull.number} merged, but with another last commit. {commits} here."
    return _copies(found)


def _about(one: Listed, wide: int, whole: bool) -> str:
    """As much as fits on the line. That ae can't tell who's there always does."""
    name, busy, state = f"{_named(one)}:" if whole else "", "", one.found.state
    if _cannot_go(one):
        return " ".join(filter(None, [name, _in_the_way(one)]))
    if one.at_work:
        minutes = int(max(0, agents.clock() - one.at_work[2]) // 60)
        busy = f"Its agent is {_agent_is(one)}."
        if minutes:
            busy = f"Its agent has been {_agent_is(one)} for {_count(minutes, 'minute')}."
    elif state.files:
        busy = f"{_count(len(state.files), 'file')} not committed."
    who = short = ""
    if not one.can_tell:
        who, short = "ae can't tell if someone is at work there.", "Someone may be at work."
        if any(doing == UNKNOWN for _, doing, _ in one.agents):
            who = "ae can't tell what its agent is doing."
    elif not one.at_work and any(doing != STOPPED for _, doing, _ in one.agents):
        who = short = "Its agent is done, and closes too."
    more = _more(one)
    tries = ([name, busy, more, who, _changed(one)], [name, busy, more, who],
             [name, busy, more, short], [name, busy, f"{more.split('. ')[0].rstrip('.')}.", short],
             [name, busy, who], [name, busy, short])
    lines = [" ".join(filter(None, parts)) for parts in tries]
    return next((line for line in lines if width(line) <= wide - 2), lines[-1])


def _in_the_way(one: Listed) -> str:
    """Why ae can't delete it, without the folder's name in front."""
    said = plain(one.found.state.stays).replace(f"{plain(one.id)} ", "", 1)
    return said[:1].upper() + said[1:]


def _what_d_does(one: Listed, wide: int, only: bool, can_ask: bool = False) -> str:
    """With the reason a branch stays, if there's room for it. Or with what else there is to do."""
    found, state = one.found, one.found.state
    if _cannot_go(one):
        return "d says why ae can't delete it, and what you can do."
    if one.at_work:
        says = [f"d asks first, as its agent is {_agent_is(one)}."]
    elif one.loses:
        says = [f"d asks first, as {_and(_lost(one))} would be lost."]
        if can_ask and not only:
            says.insert(0, f"{says[0]} a asks a lead dev.")
    elif one.let_go:
        branch = " and keeps the branch" if state.branch else ""
        if found.branch_goes:
            branch = f" and its branch{', here and on GitHub' if found.origin_goes else ''}"
        says = [f"d deletes the folder with {one.let_go},{branch}." if branch
                else f"d deletes the folder with {one.let_go}."]
    elif found.branch_goes:
        branch = f"its {'empty ' if found.kind == EMPTY else ''}branch"
        says = [f"d deletes the folder and {branch}."]
        if found.origin_goes:
            says = [f"d deletes the folder and {branch}, here and on GitHub."]
        elif found.on_origin and "known GitHub host" in str(found.pulls):
            says = [f"d deletes the folder and {branch} here. The one on origin stays.",
                    f"d deletes the folder and {branch} only here."]
        elif found.on_origin and found.origin_stays:
            says = [f"d deletes the folder and {branch} here. GitHub's stays, as "
                    f"{found.origin_stays}.", f"d deletes the folder and {branch} only here."]
        elif found.on_origin:
            says = [f"d deletes the folder and {branch} here. The one on GitHub stays.",
                    f"d deletes the folder and {branch} only here."]
    elif not state.branch:
        says = ["d deletes the folder. It has no branch of its own."]
    else:
        with_it = f" with its {_count(_own(found), 'commit')}" if found.commits else ""
        says = [f"d deletes the folder and keeps the branch{with_it}."]
        if found.keeps:
            says.insert(0, f"d deletes the folder and keeps the branch, as {found.keeps}.")
    this = " Only this one." if only else ""
    lines = [plain(f"{line}{this}") for line in says]
    return next((line for line in lines if width(line) <= wide - 2), lines[-1])


def _beside(one: Listed, reading: Reading) -> str:
    """What the lead dev says of it, or that it's about to. Empty if it wasn't asked."""
    advice, mark = reading.advice(one), "! " if one.loses or _cannot_go(one) else ""
    if advice:
        why = in_words_for(one, advice.fix).row if advice.fix else advice.why
        return f"{mark}{advice.says}{f': {why}' if why else ''}"
    if one.id == reading.now:
        return f"{mark}the lead dev is reading..."
    return f"{mark}the lead dev reads it next..." if one.id in reading.waiting else ""


def _below(
    one: Listed, reading: Reading, wide: int, whole: bool, only: bool
) -> tuple[str, ...]:
    """The lines at the bottom: what it says, then what f does or what it is, and what d does."""
    advice, about = reading.advice(one), _about(one, wide, whole)
    asked = advice or one.id in reading.waiting or one.id == reading.now
    what_d_does = _what_d_does(one, wide, only, can_ask=not asked)
    if not advice:
        return about, what_d_does
    said = [f'Lead dev: "{advice.long}"'] if advice.long else []
    if not advice.fix:
        return (*said, about, what_d_does)
    tries = [f"f {does}" for does in in_words_for(one, advice.fix).f]
    lines = [next((line for line in tries if width(line) <= wide - 2), tries[-1]), what_d_does]
    who = "" if one.can_tell else " Someone may be at work."
    for at in (1, 0):
        if who and width(lines[at] + who) <= wide - 2:
            lines[at] += who
            break
    return (*said, *lines)


# The list


def tidy_up(panel: Panel) -> Make:
    # What the lead dev has said outlives the page, and so do the ticks.
    reading: Reading = panel.kept.setdefault("lead dev", Reading(panel, lambda one: _more(one)))

    def look(frame: Frame) -> None:
        listing = frame.kept["listing"] = Listing()
        before = reading.listing
        listing.ticked = set(before.ticked) if before else set()
        was = dict(before.there) if before else {}
        reading.listing, reading.frame = listing, frame

        def hear(news: worktrees.News, one: Listed | None) -> None:
            def change() -> None:
                listing.looked, listing.total = news.looked, news.total
                listing.waiting = news.waiting
                if news.problem:
                    listing.problems.append(news.problem)
                if one:
                    there = reading.seen_again(one) if listing is reading.listing else one
                    listing.there[one.id] = there
                    # It was ticked as something else.
                    if one.id in was and not _is_the_same(there, was[one.id]):
                        listing.ticked.discard(one.id)

            panel.post(change)

        def finish(problem: str) -> None:
            listing.done, listing.waiting = True, ()
            listing.ticked &= set(listing.there)
            if problem:
                listing.problems.append(("ae", problem))
            if listing is reading.listing:
                reading.go_on()

        def work() -> None:
            problem = ""
            try:
                tidying.look_everywhere(hear)
            except Exception as error:  # printed, it would be over the panel
                problem = in_words(error)
            panel.post(lambda: finish(problem))

        panel.apart(work, looks=True)

    def make(frame: Frame, wide: int, high: int) -> Page:
        if "listing" not in frame.kept:
            look(frame)
        listing: Listing = frame.kept["listing"]
        if not listing.is_shown:
            folder = plain(settings.load_settings().projects_folder)
            text = (f"Looking through {folder}, and asking GitHub: {listing.looked} of "
                    f"{_count(listing.total, 'worktree')}...")
            return Page("Tidy up", [*say(text, wide), Text(), back(panel)])
        if not listing.was_shown:  # the pointer was on "Back" until now
            listing.was_shown, frame.here, frame.at = True, "", 0
        if reading.news and not panel.message and not panel.busy:
            panel.message, reading.news = reading.news, ""
        if not listing.there and listing.done:
            return _nothing_left(panel, listing, wide, lambda: look(frame))
        return _list(panel, frame, listing, reading, wide, high, lambda: look(frame))

    return make


def _is_the_same(one: Listed, other: Listed) -> bool:
    return (one.found.kind, one.found.state, one.loses) == (
        other.found.kind, other.found.state, other.loses)


def _nothing_left(
    panel: Panel, listing: Listing, wide: int, again: Callable[[], None]
) -> Page:
    out = [Text("There's nothing left to delete.", True), *say(
        "The projects folder has no worktrees now. Each project's own folder is still there.", wide)]
    if listing.problems:
        out = [Text("ae found no worktrees where it could look.", True)]
    folder = plain(settings.load_settings().projects_folder)
    return Page("Tidy up", [
        *out, *_not_looked_at(listing, wide), Text(),
        Row("look", "Look again", again, f"Looks through {folder} once more"), back(panel)])


def _not_looked_at(listing: Listing, wide: int) -> list[Text]:
    """Those that aren't in the list, so that nobody thinks they're not there."""
    out = []
    if listing.waiting:
        out += say(f"Still looking at {_and([plain(one) for one in listing.waiting])}...", wide)
    if listing.problems:
        out.append(Text("ae couldn't look at these", True))
        for name, why in listing.problems:
            out.append(Text(cut(f"{plain(name)}: {plain(why)}", wide - 2)))
    return out


def _list(
    panel: Panel, frame: Frame, listing: Listing, reading: Reading, wide: int, high: int,
    again: Callable[[], None],
) -> Page:
    everyone, chosen = listing.in_order, listing.chosen
    foot = 3 if reading.has_said else 2
    high -= foot - 1  # as it's given for one line at the bottom
    acts = _acts(panel, frame, listing, reading, again)
    beside = _not_looked_at(listing, wide)
    groups = [(words, [one for one in everyone if one.found.kind == kind]) for kind, words in GROUPS]
    groups = [(words, some) for words, some in groups if some]
    unsure = [one for one in everyone if one.found.kind == UNSURE]
    cut_off = [one for one in unsure if one.is_out_of_reach]

    # Air between the groups only if it all still fits.
    lines = len(groups) + len(everyone) + len(acts) + len(beside)
    roomy = lines + len(groups) + bool(beside) <= high
    # As wide as the names need, if there's room. One that's cut is whole in the lines below.
    spare = max(0, (wide - 79) // 2)
    for_project = min(15 + spare, max(width(plain(one.project)) for one in everyone) + 2)
    for_name = min(18 + spare, max(width(plain(one.name)) for one in everyone) + 2)

    def row(one: Listed) -> Row:
        project, name = plain(one.project), plain(one.name)
        whole = width(project) >= for_project or width(name) >= for_name
        start = (f"[{'x' if one.id in listing.ticked else ' '}] {column(project, for_project)}"
                 f"{column(name, for_name)}")
        beside = _beside(one, reading)
        if not reading.advice(one):
            start += column(_age(one.found.state.changed), 11)
        others = bool(chosen) and [one.id] != [other.id for other in chosen]
        return Row(one.id, start + cut(plain(beside or _fact(one)), wide - 3 - width(start)),
                   partial(_tick, panel, listing, one), _below(one, reading, wide, whole, others))

    out: list = []
    for words, some in groups:
        if some == unsure and len(cut_off) == len(unsure):
            words = OUT_OF_REACH
        out += [Text(words, True), *map(row, some)]
        if roomy:
            out.append(Text())
    if beside:
        out += [*beside, *([Text()] if roomy else [])]
    if not roomy and lines != high:  # one more, and what just fits would scroll
        out.append(Text())
    projects = len({one.project for one in everyone})
    right = f"{_count(len(everyone), 'worktree')} in {_count(projects, 'project')}"
    if reading.needs_owner:
        right = "the lead dev needs you"
    elif reading.is_busy and reading.state == READING:
        right = f"a lead dev has read {len(everyone) - len(reading.unread)} of {len(everyone)}"
    elif reading.is_busy:
        right = f"a lead dev is reading {len(reading.waiting) or 1}"
    elif cut_off:
        right = "GitHub can't be reached"
    keys = {
        "a": ("ask", partial(_press_a, panel, frame, listing, reading)),
        # Without a word it isn't among those at the bottom, but says what it would need.
        "f": ("fix" if reading.to_fix else "", partial(_press_f, panel, frame, listing, reading)),
        "d": ("delete", partial(_press_d, panel, frame, listing, reading)),
    }
    return Page("Tidy up", [*out, *acts], right, enter="tick or choose", foot=foot, keys=keys)


def _acts(
    panel: Panel, frame: Frame, listing: Listing, reading: Reading, again: Callable[[], None]
) -> list[Row]:
    acts, chosen = [], listing.chosen
    easy = [one for one in listing.in_order if _is_easy(one) and one.id not in listing.ticked]
    if chosen:
        words = f"Delete the {'one' if len(chosen) == 1 else len(chosen)} ticked"
        hint = "First shows which branches are kept, and what would be lost"
        if all(_goes_whole(one) for one in chosen):
            hint = "Folders and branches. All are merged, so nothing is lost"
        acts.append(Row("go", words, partial(_delete_ticked, panel, listing, reading), hint))
    elif easy:
        words = "Tick the merged one with nothing to lose"
        if len(easy) > 1:
            words = f"Tick the {len(easy)} merged ones with nothing to lose"
        tick = partial(listing.ticked.update, [one.id for one in easy])
        then = "Then enter again deletes them"
        if not all(_goes_whole(one) for one in easy):
            then = "Then enter shows which branches are kept"
        acts.append(Row("go", words, tick, then))
    fixes, unread = reading.to_fix, reading.unread
    if len(fixes) > 1 and not unread:
        acts.append(Row("fixes", f"Fix the {len(fixes)} with something in the way",
                        lambda: panel.push(fix_several(panel, reading, fixes)),
                        "First shows what will happen to each"))
    unsure = [one for one in listing.in_order if one.is_out_of_reach]
    if listing.done and (unsure or listing.problems):
        hint = "Looks once more"
        if unsure:
            hint = f"Asks GitHub once more. Now: {unsure[0].found.pulls}"
        acts.append(Row("look", "Look again", again, hint))
    if reading.needs_owner:
        acts.append(Row("visit", "Go to the lead dev", reading.go_to,
                        "Its AI tool may be asking whether to trust the empty folder it works from"))
    if reading.is_busy:
        acts.append(Row("lead", "Stop the lead dev", reading.stop, "What it has said so far stays"))
    elif unread:
        few = len(unread)
        words = f"Ask a lead dev about all {few}"
        if reading.state == STOPPED_EARLY or few < len(listing.there):
            words = f"Ask a lead dev about the other {'one' if few == 1 else few}"
        elif few == 1:
            words = "Ask a lead dev about it"
        hint = "It says which can go, and suggests fixes. It never sees what's in a .env file"
        acts.append(Row("lead", words, reading.ask_all, hint))
    return [*acts, back(panel)]


def _press_a(panel: Panel, frame: Frame, listing: Listing, reading: Reading) -> None:
    one = listing.there.get(frame.here)
    if one is None:
        panel.message = "Move to a worktree first. a asks about the one the pointer is on."
    else:
        reading.ask(one)


def _press_f(panel: Panel, frame: Frame, listing: Listing, reading: Reading) -> None:
    one = listing.there.get(frame.here)
    if one is None:
        panel.message = "Move to a worktree first. f fixes the one the pointer is on."
    elif reading.fix_of(one):
        reading.fix([one])
    elif _cannot_go(one):
        _say_why_not(panel, one)
    elif one.at_work:
        panel.message = "Its agent is at work there. Wait until it's done."
    elif one.loses and reading.advice(one):
        panel.message = "The lead dev suggests no fix for this one. d says what would be lost."
    elif one.loses:
        panel.message = "Press a first. A lead dev then says how this can be fixed."
    else:
        panel.message = "Nothing stands in the way here."


def _tick(panel: Panel, listing: Listing, one: Listed) -> None:
    if _cannot_go(one):
        _say_why_not(panel, one)
    else:
        listing.ticked.symmetric_difference_update({one.id})


def _say_why_not(panel: Panel, one: Listed) -> None:
    panel.message = f"ae can't delete {_named(one)} safely. {_in_the_way(one)}"


def _press_d(panel: Panel, frame: Frame, listing: Listing, reading: Reading) -> None:
    one = listing.there.get(frame.here)
    if one is None:
        panel.message = "Move to a worktree first. d deletes the one the pointer is on."
    elif _cannot_go(one):
        _say_why_not(panel, one)
    elif one.loses:
        panel.push(delete_one(panel, listing, reading, one))
    else:
        _delete(panel, listing, reading, [one])


def _delete_ticked(panel: Panel, listing: Listing, reading: Reading) -> None:
    chosen = listing.chosen
    if all(_goes_whole(one) for one in chosen):
        _delete(panel, listing, reading, chosen)
    else:
        panel.push(delete_several(panel, listing, reading, chosen))


def fix_several(panel: Panel, reading: Reading, some: list[Listed]) -> Make:
    """All that the lead dev suggested: what will happen to each."""

    def go() -> None:
        panel.pop()
        reading.fix(some)

    def make(frame: Frame, wide: int, high: int) -> Page:
        words = [(one, in_words_for(one, reading.fix_of(one))) for one in some if reading.fix_of(one)]
        pairs = [line for one, said in words
                 for line in (Text(_named(one), True), Text(cut(f"  {said.page}", wide - 2)))]
        note = "No worktree is deleted by this. Each can go afterwards."
        if any(said.skips_checks for _, said in words):
            note += " Nothing is pushed, and the repo's own commit checks don't run."
        after = [*say(note, wide), Text()]
        rows = [Row("go", f"Do all {len(some)}", go, "If one fails, the others still go on"),
                Row("back", "Back, and change nothing", panel.pop, "On the list, f does one by itself")]
        room = high - len(after) - len(rows)
        if len(pairs) + len(some) <= room:
            pairs = [line for at in range(0, len(pairs), 2) for line in (*pairs[at : at + 2], Text())]
        elif len(pairs) > room:
            fit = max(1, (room - 1) // 2)
            pairs = [*pairs[: 2 * fit], Text(f"and {len(some) - fit} more, which f shows one by one")]
        return Page(f"Fix {_count(len(some), 'worktree')}?", [*pairs, *after, *rows])

    return make


# Before something is lost


def delete_one(panel: Panel, listing: Listing, reading: Reading, one: Listed) -> Make:
    """For one that has something no branch keeps."""
    found, state = one.found, one.found.state
    # Read once, as a page is drawn again and again.
    differs = {file.name: worktrees.settings_that_differ(found.tree, file.name)
               for file in state.env if file.how.startswith("differs")}
    missing = worktrees.folders_missing(found)

    def keep() -> None:
        panel.pop()
        panel.message = "Nothing was deleted."

    def go() -> None:
        panel.pop()
        _delete(panel, listing, reading, [one])

    def ask() -> None:
        panel.pop()
        reading.ask(one)

    def fix() -> None:
        panel.pop()
        reading.fix([one], then=lambda now: _delete(panel, listing, reading, list(now)))

    def make(frame: Frame, wide: int, high: int) -> Page:
        out: list = []
        fixes = reading.fix_of(one)
        extra = []
        said = in_words_for(one, fixes) if fixes else None
        if said and said.first:
            hint = "What the lead dev suggests. If it fails, nothing is deleted"
            if said.skips_checks:
                hint = "The repo's own commit checks don't run. If it fails, nothing is deleted"
            extra = [Row("fix", f"{said.first}, then delete the folder", fix, hint)]
        elif not reading.advice(one) and not one.at_work and one.id != reading.now:
            extra = [Row("ask", "Ask a lead dev about this one", ask,
                         "It reads only this one, and says how to keep what would be lost")]
        lost = [f"{file.name}, {file.how}" for file in state.files]
        for file in state.env:
            lost += wrap(plain(_env_words(one, file, differs.get(file.name, []))), wide - 4)
        if state.loose:
            lost.append(f"{_count(state.loose, 'commit')} that no branch has")
        if one.at_work:
            doing = {STARTING: "is just starting", NEEDS_YOU: "is waiting for you"}
            out.append(Text(f"Its agent {doing.get(one.at_work[1], 'is still working')} there.", True))
            out += say("Deleting it closes the agent, and loses what it hasn't committed"
                       f"{':' if lost else '. So far, it has committed everything.'}", wide)
        else:
            out.append(Text("This would be lost:", True))
        after = [*say(_what_is_kept(one), wide), Text()]
        if missing:
            names = missing if len(missing) < 4 else [*missing[:2], f"{len(missing) - 2} more"]
            after = [*say(plain(f"{one.project} has no folder {_and(names)}, so ae can't copy that "
                                "there. To keep it, copy it by hand."), wide), *after]
        room = max(1, high - len(out) - len(after) - 3 - len(extra))
        out += [Text(cut(f"  {plain(line)}", wide - 2)) for line in _that_fit(lost, room)]
        out += [Text(), *after, Row("keep", "Keep it", keep, "Goes back to the list"), *extra]
        words = "Close its agent and delete the folder"
        if not one.at_work:
            what = _lost(one)
            if state.files and len(what) == 1:
                what = [f"the {_count(len(state.files), 'file')}"]
            words = f"Delete it, and lose {_and(what)}"
        hint = "The folder and its branch" if found.branch_goes else "The folder. The branch is kept"
        if not state.branch:
            hint = "The folder. It has no branch of its own"
        out.append(Row("go", words, go, hint))
        return Page(f"Delete {_named(one)}?", out)

    return make


def _env_words(one: Listed, file: worktrees.Unsaved, differs: list[str]) -> str:
    main = f"{one.project}'s own"
    if file.how.startswith("differs"):
        names = [name or "other lines" for name in sorted(differs, key=lambda name: (not name, name))]
        if len(names) > 4:
            names = [*names[:3], f"{len(names) - 3} more"]
        return f"{file.name}, which differs from {main}{f' in {_and(names)}' if names else ''}"
    if file.how.startswith("not in"):
        return f"{file.name}, which {main} folder doesn't have"
    return f"{file.name}, which {file.how}" if "compared" in file.how else f"{file.name}, {file.how}"


def _what_is_kept(one: Listed) -> str:
    found, state = one.found, one.found.state
    if not state.branch:
        return ("No branch is checked out there, so no branch keeps those commits."
                if state.loose else "No branch is checked out there.")
    if found.kind == MERGED:
        return "Its work is merged, but this was never part of it."
    if found.branch_goes:
        return "Its branch has no commits of its own, and goes too."
    if not found.commits:
        return f"The branch {plain(state.branch)} is kept, but it has none of this."
    many = len(state.files) + len(state.env) > 1 or one.at_work
    return (f"The branch {plain(state.branch)} is kept with its {_count(_own(found), 'commit')}, "
            f"but {'these are' if many else 'this is'}n't in it.")


def _that_fit(lines: list[str], room: int) -> list[str]:
    """There's nothing to scroll with above the choices."""
    if len(lines) <= room:
        return lines
    return [*lines[: room - 1], f"and {len(lines) - room + 1} more"]


def delete_several(
    panel: Panel, listing: Listing, reading: Reading, chosen: list[Listed]
) -> Make:
    """For some that keep their branch, or would lose something: what happens to each."""
    risky = [one for one in chosen if one.loses]
    fine = [one for one in chosen if not one.loses]

    def go(some: list[Listed]) -> None:
        panel.pop()
        listing.ticked -= {one.id for one in chosen} - {one.id for one in some}
        _delete(panel, listing, reading, some)

    parts = [
        ("Merged: the folder and its branch go",
         [one for one in fine if one.found.kind == MERGED and one.found.branch_goes]),
        ("Nothing in it yet: the folder and its empty branch go",
         [one for one in fine if one.found.kind == EMPTY and one.found.branch_goes]),
        ("Merged, but the folder goes and its branch is kept",
         [one for one in fine if one.found.kind in (MERGED, EMPTY) and not one.found.branch_goes]),
        ("Not merged: the folder goes, and its branch is kept",
         [one for one in fine if one.found.kind == UNMERGED]),
        ("Pull request open: the folder goes, and its branch is kept",
         [one for one in fine if one.found.kind == OPEN]),
        ("Can't tell if it's merged: the folder goes, and its branch is kept",
         [one for one in fine if one.found.kind == UNSURE]),
    ]

    def risk(one: Listed) -> str:
        agent = [f"its agent is {_agent_is(one)}"] if one.at_work else []
        return f"{column(_named(one), 32)}{', '.join([*agent, *_lost(one)])}"

    def make(frame: Frame, wide: int, high: int) -> Page:
        rows = _several_rows(panel, chosen, risky, fine, go)
        lose = []
        if risky:
            lose = [Text("These would lose something, even if the branch is kept", True)]
            # All of these are named, if there's any way to: the others lose nothing.
            most = max(1, high - len(rows) - 2 - 3 * sum(bool(some) for _, some in parts))
            lose += [Text(cut(f"  {line}", wide - 2)) for line in _that_fit([*map(risk, risky)], most)]
            lose.append(Text())
        room = high - len(rows) - len(lose)
        out = _parts(parts, wide, room, one_each=True)
        if len(out) > room:
            out = _parts(parts, wide, room, one_each=False)
        return Page(f"Delete {_count(len(chosen), 'worktree')}?", [*out, *lose, *rows])

    return make


def _parts(parts: list, wide: int, room: int, one_each: bool) -> list[Text]:
    """A line for each worktree, or all of a part on as few lines as there's room for."""
    out, parts = [], [part for part in parts if part[1]]
    for title, some in parts:
        out.append(Text(title, True))
        if one_each:
            for one in some:
                goes = "goes" if len(one.found.state.files) + len(one.found.state.env) == 1 else "go"
                too = f"{one.let_go} {goes} too" if one.let_go else ""
                out.append(Text(f"  {column(_named(one), 32)}{too}".rstrip()))
            out.append(Text())
            continue
        names = [f"{_named(one)} with {one.let_go}" if one.let_go else _named(one) for one in some]
        lines, most = wrap(", ".join(names), wide - 4), max(1, room // len(parts) - 1)
        if len(lines) > most:
            lines = [*lines[: most - 1], cut(lines[most - 1], wide - 9) + " ..."]
        out += [Text(f"  {line}") for line in lines]
    return out


def _several_rows(
    panel: Panel, chosen: list[Listed], risky: list[Listed], fine: list[Listed],
    go: Callable[[list[Listed]], None],
) -> list[Row]:
    stay = Row("back", "Back, and delete nothing", panel.pop)
    if not risky:
        words = "Delete it" if len(chosen) == 1 else f"Delete these {len(chosen)}"
        hint = "Every commit stays, on main or in a branch that's kept"
        return [Row("all", words, partial(go, chosen), hint), stay]
    at_work = any(one.at_work for one in risky)
    everyone = Row(
        "all", f"Delete all {len(chosen)}, and lose what's named above", partial(go, chosen),
        "Closes the agent at work too" if at_work else "What was never committed can't be got back")
    if len(chosen) == 1:
        everyone = Row("all", "Delete it, and lose what's named above", partial(go, chosen),
                       everyone.hint)
    if not fine:
        return [stay, everyone]
    words = f"Delete the {'one' if len(fine) == 1 else len(fine)} with nothing to lose"
    others = "one stays" if len(risky) == 1 else f"{len(risky)} stay"
    return [Row("fine", words, partial(go, fine), f"The other {others}"), everyone, stay]


# Deleting


def _delete(panel: Panel, listing: Listing, reading: Reading, some: list[Listed]) -> None:
    results: list[tidying.Deleted] = []

    def work(tell) -> str:
        if len(some) == 1:
            tell = lambda line: None  # it's named already
        results.append(tidying.delete(some, tell))
        return ""

    def done(_: str) -> None:
        result = results[0]
        for one, _went in result.gone:
            listing.there.pop(one.id, None)
            listing.ticked.discard(one.id)
            reading.went(one)
        for one, _why in result.stuck:
            listing.there[one.id] = reading.seen_again(one)  # as it is now
            listing.ticked.discard(one.id)
        panel.settle()
        panel.message = _what_came_of(result)
        reading.go_on()

    what = _named(some[0]) if len(some) == 1 else _count(len(some), "worktree")
    panel.do(f"Deleting {what}.", work, done)


def _what_came_of(result: tidying.Deleted) -> str:
    said, gone = [], result.gone
    kept = [one for one, went in gone if not went and one.found.state.branch]
    if len(gone) == 1:
        one, went = gone[0]
        commits = _own(one.found)
        if went:
            empty = "empty " if one.found.kind == EMPTY else ""
            said.append(f"Deleted {_named(one)} and its {empty}branch.")
        elif kept:
            with_it = f", with {_count(commits, 'commit')}" if commits else ""
            said.append(f"Deleted {_named(one)}. Its branch is kept{with_it}.")
        else:
            said.append(f"Deleted {_named(one)}.")
    elif gone:
        said.append(f"Deleted {len(gone)} worktrees.")
        if kept:
            names = _and([plain(one.name) for one in kept])
            said.append(f"Kept the {'branch' if len(kept) == 1 else 'branches'} {names}.")
        elif all(went for _, went in gone):
            why = "all were merged"
            if any(one.found.kind == EMPTY for one, _ in gone):
                why = "nothing in them was missing from main"
            said.append(f"Their branches went too, as {why}.")
    said += [f"{_named(one)} is still there: {_as_a_part(why)}" for one, why in result.stuck]
    return " ".join([*said, *map(plain, result.notes)])
