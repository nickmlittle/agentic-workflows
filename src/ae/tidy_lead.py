"""The lead dev on the panel's Tidy up page: what it's asked, what it said, and doing its fixes.

It outlives the page, so that the owner can leave while it reads. It reads one worktree at a time:
first those the owner asked about by themselves, in that order, and then the rest if they asked
about all of them. Everything here runs where the panel does, except what's in a `work`.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, replace
from functools import partial
from typing import Any, Callable, Sequence

from ae import agents, worktrees
from ae.commands import worktrees as tidying
from ae.commands.worktrees import Listed
from ae.errors import AeError
from ae.lead_dev import CAN_GO, CANNOT_TELL, YOUR_CALL, Advice, LeadDev, Stopped
from ae.panel import Frame, Panel, in_words
from ae.plain import joined, plain
from ae.worktrees import COMMIT, KEEP, LET_GO, Fix

NOBODY, READING, DONE, STOPPED = "", "reading", "done", "stopped"  # when asked about all

Then = Callable[[Sequence[Listed]], None]


def named(one: Listed) -> str:
    return plain(f"{one.project} {one.name}")


def as_a_part(why: str) -> str:
    """Of a sentence that has begun."""
    why = plain(why)
    return why[:1].lower() + why[1:] if why[1:2].islower() or why.startswith("A ") else why


# A fix in words


@dataclass(frozen=True)
class Words:
    row: str  # beside the worktree, after "fix:"
    f: tuple[str, ...]  # what f does, the longest first
    first: str  # on the page that d shows, before ", then delete the folder". It can be empty.
    page: str  # on the page with all of them
    doing: str
    did: str
    cannot: str  # with why after it
    now: str  # beside it once it's done
    let_go: str = ""  # what may go with the folder
    skips_checks: bool = False  # the repo's own, on what's committed


@dataclass(frozen=True)
class _Part:
    """The same about one thing that's in the way. The first three go on from "f"."""

    does: str
    shortly: str
    with_others: str  # when it's not the only thing
    row: str
    page: str
    doing: str
    did: str
    cannot: str
    now: str
    first: str = ""  # if it's not as in the row


def in_words_for(one: Listed, fix: Fix) -> Words:
    parts = _parts_of(one, fix)
    skips = fix.files == COMMIT
    if len(parts) == 1:
        f = (parts[0].does, parts[0].shortly)
        cannot = parts[0].cannot
    else:
        checks = ": no push, no commit checks" if skips else ""
        f = (f"{joined([part.with_others for part in parts])}{checks}.",
             f"does all of that{checks}.")
        cannot = "Couldn't do all of it"
    lets_go = [_files(one)] if fix.files == LET_GO else []
    lets_go += [_env_files(one)] if fix.env == LET_GO else []
    first = joined([part.first or part.row for part in parts])
    if len(lets_go) == len(parts):  # which is what "Delete it, and lose" does already
        first = ""
    return Words(
        row=joined([part.row for part in parts]), f=f, first=first[:1].upper() + first[1:],
        page=joined([part.page for part in parts]),
        doing=joined([parts[0].doing, *(as_a_part(part.doing) for part in parts[1:])]),
        did=" ".join(part.did for part in parts), cannot=cannot,
        now=joined([part.now for part in parts]), let_go=joined(lets_go), skips_checks=skips)


def _files(one: Listed) -> str:
    files = one.found.state.files
    if len(files) == 1:
        return "its new file" if files[0].how == "new" else "its file"
    return f"its {len(files)} files"


def _env_files(one: Listed) -> str:
    env = one.found.state.env
    return f"its {plain(env[0].name)}" if len(env) == 1 else f"its {len(env)} .env files"


def _parts_of(one: Listed, fix: Fix) -> list[_Part]:
    main, branch, parts = plain(one.project), plain(one.found.state.branch), []
    if fix.copies:
        what = plain(fix.copies[0]) if len(fix.copies) == 1 else f"{len(fix.copies)} .env files"
        is_ = "is" if len(fix.copies) == 1 else "are"
        parts.append(_Part(
            f"copies {what} to {main}. Then nothing is in the way.", f"copies {what} to {main}.",
            f"copies {what} to {main}", f"copy {what} to {main}", f"{what} {is_} copied to {main}",
            f"Copying {what} to {main}", f"Copied {what} to {main}.", f"Couldn't copy {what}",
            f"{what} {is_} in {main} now"))
    if fix.beside:
        names, others = ([plain(one) for one in some] for some in zip(*fix.beside))
        what = f"its {names[0]}" if len(names) == 1 else f"its {len(names)} .env files"
        them, is_ = ("it", "is") if len(names) == 1 else ("them", "are")
        as_ = f"as {joined(others)}"
        ignores = f" git ignores {them}." if fix.ignored else ""
        own = f"{main}'s own {names[0]} is as it was." if len(names) == 1 else f"{main}'s own are as they were."
        parts.append(_Part(
            f"keeps {them} in {main} {as_}.{ignores}", f"keeps {what} in {main}.",
            f"keeps {what} in {main}", f"keep {what} beside {main}'s",
            f"{what} {is_} kept in {main} {as_}",
            f"Keeping {what} in {main} {as_}", f"Kept {what} in {main} {as_}. {own}",
            f"Couldn't keep {what} in {main}", f"{what} {is_} kept in {main}"))
    many = len(one.found.state.files)
    them, are = ("it", "is") if many == 1 else ("them", "are")
    if fix.files == COMMIT:
        then = "then " if one.found.branch_goes else ""
        what, the = _files(one), "the file" if many == 1 else f"the {many} files"
        named_ = plain(one.found.state.files[0].name) if many == 1 else the
        parts.append(_Part(
            f"commits {them} to the branch {branch}, which is {then}kept. Nothing is pushed, and "
            "the repo's own commit checks don't run.",
            f"commits {them} to its branch, which is {then}kept: no push, no commit checks.",
            f"commits {what}", f"commit {what}",
            f"{what} {are} committed to its branch, which is {then}kept",
            f"Committing {named_} to {branch}", f"Committed {named_} to the branch {branch}.",
            f"Couldn't commit {the}",
            f"its branch has {what.replace('its', 'the', 1) if many == 1 else 'all of it'}",
            f"commit {the}"))
    for lets_go, what, number in (
        (fix.files == LET_GO, _files(one), many),
        (fix.env == LET_GO, _env_files(one) if one.found.state.env else "", len(one.found.state.env)),
    ):
        if lets_go:
            them, are, goes = ("it", "It's", "goes") if number == 1 else ("them", "They're", "go")
            parts.append(_Part(
                f"lets {them} go. {are} deleted with the folder, and not before.",
                f"lets {what} go with the folder.", f"lets {what} go", f"let go of {what}",
                f"{what} may go with the folder",
                f"Noting that {what} may go",
                f"{what[:1].upper()}{what[1:]} {goes} when you delete the folder.",
                f"Couldn't let {what} go", f"{what} {goes} along"))
    return parts


# What it was asked, and said


@dataclass(frozen=True)
class Said:
    advice: Advice
    about: Listed  # as it was then
    by_itself: bool  # rather than with all of them. Then it ticks nothing.


class Reading:
    def __init__(self, panel: Panel, in_short: Callable[[Listed], str]) -> None:
        self.panel = panel
        self.listing: Any = None  # `tidy_pages.Listing`, the one that's shown or was last
        self.frame: Frame | None = None  # and the page it's on
        self.state = NOBODY
        self.needs_owner = False
        self.news = ""  # for the page to say once it's shown and has nothing else to say
        self._in_short = in_short
        self._dev = LeadDev()
        self._said: dict[str, Said] = {}
        self._asked: list[str] = []  # by themselves, the first one first
        self._now = ""  # what it was given to read
        self._stop = threading.Event()

    # What the page shows

    def advice(self, one: Listed) -> Advice | None:
        said = self._said.get(one.id)
        return said.advice if said else None

    @property
    def has_said(self) -> bool:
        return any(one in self._said for one in self.listing.there)

    @property
    def now(self) -> str:
        """The worktree that's being read. Empty if none is."""
        return "" if self._stop.is_set() else self._now

    @property
    def is_busy(self) -> bool:
        return bool(self.now or self._asked) or self.state == READING

    @property
    def waiting(self) -> list[str]:
        """Those asked about by themselves that it hasn't answered yet."""
        return list(self._asked)

    @property
    def unread(self) -> list[Listed]:
        return [one for one in self.listing.in_order if one.id not in self._said]

    @property
    def to_fix(self) -> list[Listed]:
        return [one for one in self.listing.in_order if self.fix_of(one)]

    def fix_of(self, one: Listed) -> Fix | None:
        advice = self.advice(one)
        return advice.fix if advice else None

    def go_to(self) -> None:
        from ae import pages  # which has the pages that have this

        pages.go_to(self.panel, agents.get(self._dev.name), "the lead dev", stay=True)

    # Asking

    def ask_all(self) -> None:
        self.state, self.news = READING, ""
        self._go_on()

    def ask_again(self) -> None:
        """About all of them, as if it had said nothing yet."""
        for one in self.listing.in_order:
            self.forget(one)
            self.listing.there[one.id] = replace(one, let_go="")
        self.ask_all()

    def ask(self, one: Listed) -> None:
        """About this one only. Asked again, it reads it again, such as when an agent is done."""
        if one.id == self.now:
            return
        self.forget(one)
        self.listing.there[one.id] = replace(one, let_go="")
        if one.id not in self._asked:
            self._asked.append(one.id)
        self._go_on()

    def stop(self) -> None:
        if self.state == READING:
            self.state = STOPPED
        self._asked.clear()
        self.needs_owner = False
        if self._now:
            self._stop.set()
        self.panel.message = f"Stopped the lead dev.{'' if self._ticks_nothing else ' Nothing was ticked.'}"

    @property
    def _ticks_nothing(self) -> bool:
        """In a small window, where it couldn't be seen."""
        return self.panel.is_compact

    def forget(self, one: Listed) -> None:
        self._said.pop(one.id, None)

    def went(self, one: Listed) -> None:
        """It was deleted."""
        self.forget(one)
        if one.id in self._asked:
            self._asked.remove(one.id)

    def seen_again(self, one: Listed) -> Listed:
        """One that was looked at again: what was said of it only holds if it's still the same."""
        said = self._said.get(one.id)
        if said and not one.is_like(said.about):
            self.forget(one)
        elif said and said.about.let_go:
            return replace(one, let_go=said.about.let_go)
        return one

    def go_on(self) -> None:
        """After the list has changed."""
        if self.is_busy:
            self._go_on()

    def _go_on(self) -> None:
        if self._now or self.listing is None:
            return
        there = self.listing.there
        if self.listing.done:
            self._asked = [one for one in self._asked if one in there]
        one = next((there[one] for one in self._asked if one in there), None)
        by_itself = one is not None and self.state != READING
        if one is None and self.state == READING:
            one = next(iter(self.unread), None)
            if one is None and self.listing.done:
                self._end()
        if one is None:
            return
        self._now = one.id

        def needs(owner: bool) -> None:
            def change() -> None:
                self.needs_owner = owner and not self._stop.is_set()
                if self.needs_owner:
                    self.news = "The lead dev needs you first. Its window says what for."

            self.panel.post(change)

        def work() -> None:
            try:
                now = tidying.look_again(one)
            except Exception as error:  # such as when it was deleted by hand
                advice = Advice(YOUR_CALL, "ae can't look at it now", plain(in_words(error)))
                self.panel.post(partial(self._heard, one, advice, by_itself))
                return
            try:
                advice = self._dev.ask(now, self._in_short(now), self._stop, needs)
                if advice is None:
                    self._dev.close()
            except Exception as error:  # printed, it would be over the panel
                self.panel.post(partial(self._failed, error))
            else:
                self.panel.post(partial(self._heard, now, advice, by_itself))

        self.panel.apart(work, looks=True)

    def _heard(self, one: Listed, advice: Advice | None, by_itself: bool) -> None:
        stopped = self._ended()
        before = self.listing.there.get(one.id)
        if advice and before and not stopped:
            was_asked = one.id in self._asked
            if was_asked:
                self._asked.remove(one.id)
            self.listing.there[one.id] = one
            if not one.is_like(before):
                self.listing.ticked.discard(one.id)
                self.panel.settle()  # it may be somewhere else in the list now
            self._said[one.id] = Said(advice, one, by_itself)
            if was_asked and not self._is_on(one):
                self.news = f"The lead dev has read {named(one)}. {self._shortly(one, advice)}"
        self._go_on()

    def _is_on(self, one: Listed) -> bool:
        """Then the lines at the bottom say it all, or its own page does."""
        frame = self.panel.frame
        return frame is self.frame and frame.here == one.id and not self.panel.is_compact or (
            frame.kept.get("worktree") == one.id)

    def _shortly(self, one: Listed, advice: Advice) -> str:
        if advice.fix:
            return f"It suggests: {in_words_for(one, advice.fix).row}."
        return f"It says: {advice.says}{f', {advice.why}' if advice.why else ''}."

    def _ended(self) -> bool:
        """The question. Whether it was stopped."""
        stopped = self._stop.is_set()
        self._stop.clear()
        self._now, self.needs_owner = "", False
        return stopped

    def _failed(self, error: Exception) -> None:
        asked, was = list(self._asked), self.state
        if self._ended():
            self._go_on()
            return
        self._asked.clear()
        if isinstance(error, Stopped):
            self.state = STOPPED
            ticked = "" if self._ticks_nothing else ", and nothing was ticked"
            self.news = (f"The lead dev stopped before it was done: {error}. What it said so far "
                         f"is here{ticked}.")
            return
        self.state = STOPPED if self._said else NOBODY

        def again() -> None:
            self._asked, self.state = asked, was
            self._go_on()

        def otherwise() -> None:
            self.news = in_words(error)

        if not self.panel.offer(error, again, otherwise):
            otherwise()

    def _end(self) -> None:
        """Ticked only now, so that nothing changes while the owner chooses."""
        self.state = DONE
        can = [one for one in self.listing.in_order if self._may_tick(one)]
        ticked = "It found none that can go as they are"
        if can and self._ticks_nothing:
            ticked = f"It thinks {len(can)} can go"
        elif can:
            self.listing.ticked.update(one.id for one in can)
            ticked = f"It ticked the {'one' if len(can) == 1 else len(can)} it thinks can go"
        fixes = len(self.to_fix)
        suggests = f", and suggests a fix for {fixes}" if fixes else ""
        self.news = (f"The lead dev is done. {ticked}{suggests}. "
                     "Nothing is changed or deleted until you do it.")

    def _may_tick(self, one: Listed) -> bool:
        """Never one that would lose something, or that ae can't tell is merged."""
        advice, found = self.advice(one), one.found
        return (bool(advice) and advice.says == CAN_GO and not one.loses
                and not found.state.stays and found.kind != worktrees.UNSURE)

    # Its fixes, which ae does

    def fix(self, some: Sequence[Listed], then: Then | None = None) -> None:
        """`then` is only done if all of it worked."""
        todo = [(one, self._said[one.id], in_words_for(one, self.fix_of(one)))
                for one in some if self.fix_of(one)]
        if not todo:
            return
        done: list[tuple[Listed, Words, Said]] = []  # as they are now
        failed: list[tuple[Listed, str, bool]] = []  # why, and whether it can be tried again

        def add(now: Listed, words: Words, said: Said, why: str) -> None:
            advice = Advice(CAN_GO, why, said.advice.after)
            if now.is_out_of_reach:
                advice = CANNOT_TELL
            done.append((now, words, Said(advice, now, said.by_itself and len(todo) == 1)))

        def work(tell) -> str:
            for one, said, _ in todo:
                # Before anything is changed. What's wrong with one that's gone is said below.
                if said.advice.fix.files == COMMIT and one.found.tree.folder.exists():
                    worktrees.must_know_who(one.found)
            for number, (one, said, words) in enumerate(todo, start=1):
                if len(todo) > 1:
                    tell(f"{number} of {len(todo)}: {words.doing}...")
                try:
                    now = tidying.put_right(one, said.advice.fix)
                except tidying.NotPutRight as error:
                    if error.is_needless(one):
                        words = replace(words, did="Nothing is in the way any more.")
                        add(error.now, words, said, "nothing is in the way now")
                        continue
                    if error.was_done:
                        self.panel.post(partial(self._still, error.now, said, None))
                        failed.append((one, f"{words.did} But {named(one)} changed while ae was "
                                       "fixing it", False))
                        continue
                    fix, why = said.advice.fix, as_a_part(str(error))
                    by_main = fix.env == KEEP and error.main_has_another_now(one)
                    if by_main:  # such as by the fix for the one before
                        why = f"{plain(one.project)} has another one now"
                    if error.changed and not by_main:
                        fix = None
                    else:
                        fix = worktrees.fix_for(error.now.found, fix.files, fix.env)
                    self.panel.post(partial(self._still, error.now, said, fix))
                    failed.append((one, f"{words.cannot}: {why}", bool(fix)))
                except (AeError, OSError) as error:
                    failed.append((one, f"{words.cannot}: {as_a_part(in_words(error))}", True))
                else:
                    add(replace(now, let_go=words.let_go), words, said, words.now)
            return ""

        def finish(_: str) -> None:
            for now, _words, said in done:
                self.listing.there[now.id] = now
                self._said[now.id] = said
                if not said.by_itself and not self._ticks_nothing and self._may_tick(now):
                    self.listing.ticked.add(now.id)
            self.panel.settle()
            if then and not failed:
                then([now for now, _, _ in done])
            else:
                self.panel.message = _what_was_fixed(
                    done, failed, then is not None, self._ticks_nothing)

        def explain(error: Exception) -> None:
            from ae import pages  # which has this one's page

            pages.ask_who_signs(self.panel, {}, lambda: self.fix(some, then))(error)

        words = f"{todo[0][2].doing}." if len(todo) == 1 else f"Fixing {len(todo)} worktrees."
        self.panel.do(words, work, finish, explain)

    def _still(self, now: Listed, said: Said, fix: Fix | None) -> None:
        """How it is after a fix that failed, and what can still be tried."""
        if now.id not in self.listing.there:
            return
        self.listing.there[now.id] = now
        if fix:
            self._said[now.id] = replace(said, about=now, advice=replace(said.advice, fix=fix))
        else:
            self.forget(now)
            self.listing.ticked.discard(now.id)  # it was ticked as something else


def _what_was_fixed(
    done: list[tuple[Listed, Words, Said]], failed: list[tuple[Listed, str, bool]], to_delete: bool,
    ticks_nothing: bool,
) -> str:
    said = []
    if len(done) == 1 and not failed:
        said.append(done[0][1].did)
    elif done:
        said.append(f"Fixed {len(done)}.")
    unsure = [now for now, _, _ in done if now.found.kind == worktrees.UNSURE]
    sure = len(done) - len(unsure)
    if done and ticks_nothing:  # and there it's always one, which is on its own page
        said.append("ae can't tell if it's merged." if unsure else "It can go now.")
    elif done and done[0][2].by_itself:  # which ticks nothing
        said.append("ae can't tell if it's merged. d deletes its folder." if unsure
                    else "It can go now: d deletes it.")
    else:
        if sure:
            who = "It" if len(done) == 1 else str(sure) if unsure else "They"
            said.append(f"{who} can go now, and {'is' if sure == 1 else 'are'} ticked.")
        if unsure:
            one_ = len(unsure) == 1  # which the owner may have ticked
            they = "it's" if one_ else "they're"
            if sure:
                they = f"the other {'one is' if one_ else f'{len(unsure)} are'}"
            said.append(f"ae can't tell if {they} merged, and didn't tick {'it' if one_ else 'them'}.")
    for one, why, again in failed:
        said.append(f"{why.rstrip('.')}.")
        if one.found.tree.folder.exists():
            kept = ", which wasn't deleted" if to_delete else ""
            said.append(f"Nothing was lost: it's still in {named(one)}{kept}."
                        f"{' You can try again.' if again else ''}")
    return " ".join(said)

