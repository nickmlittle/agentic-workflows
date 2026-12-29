"""How far a run of a project's tests is, by what they print as they go on.

That's a stranger's text. So nothing but numbers comes out of it, and only from lines that a well-known tool writes. A
wrong number is worse than none: where two of them don't agree, there's none.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Sequence

LONGEST = 400  # letters of a line, without its colours. None that counts is longer
LONGEST_COLOURED = 8_000
COLOURS = re.compile(r"\x1b\[[\d;]*m")

# pytest. Each row of dots ends with how far it is, by its own count.
STARTS = re.compile(r"=+ test session starts =+")
COLLECTED = re.compile(r"(?:collecting .*)?collected (\d{1,7}) items?((?: / \d+ \w+)*)")
SELECTED = re.compile(r" / (\d{1,7}) selected")
WORKERS = re.compile(r"\d+ workers? \[(\d{1,7}) items?\]")
DOTS = re.compile(r"(?:\S+ )?([.FEsxXR]+) *\[ *(?:(\d{1,3})%|(\d{1,7})/(\d{1,7}))\]")
ROW = re.compile(r"(?:\S+ )?[.,FEsxXRu-]+ *\[ *\d{1,3}%\]")  # also with letters that a plugin or a newer one has
PERCENT = re.compile(r".*\[ *\d{1,3}%\]")
WORDS = "PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS|RERUN"
NAMED = re.compile(rf"\S+::.* ({WORDS})(?: \(.*\))? *\[ *(\d{{1,3}})%\]")
BY_WORKER = re.compile(rf"\[gw\d+\] \[ *(\d{{1,3}})%\] ({WORDS}) .*")
REPORTS = re.compile(r"=+ (?:FAILURES|ERRORS|warnings summary.*|short test summary info|PASSES) =+")
ENDS = re.compile(r"(?:=+ )?(?:no tests ran|\d+ (?:passed|failed|errors?|skipped|deselected|xfailed|xpassed)\b.*) in [\d.]+s.*")
ENDED = re.compile(r"\b(\d{1,7}) (?:passed|failed|errors?|skipped|xfailed|xpassed)\b")

PLAN = re.compile(r"1\.\.(\d{1,7})")  # TAP
OK = re.compile(r"(?:not )?ok (\d{1,7})(?: - .*)?\s*")
OK_OF_A_PLAN = re.compile(r"(?:not )?ok (\d{1,7})(?:\s.*)?")  # the dash is only a habit
FILE = re.compile(r"\s*[✓✔❯×✗↓] .+\((\d{1,6}) tests?(?: \|[^)]*)?\).*")  # vitest
OWN = re.compile(r"[\[(]\s*(\d{1,7})/(\d{1,7})\s*[\])]")

PASSED = re.compile(r"\b(\d{1,7}) (?:tests? )?passed\b")
FAILED = re.compile(r"\b(\d{1,7}) (?:tests? )?failed\b")
TESTS = re.compile(r"[#ℹ] tests (\d{1,7})\s*")

LARGEST = 10_000_000
APART = 2  # hundredths that pytest's own percentage may differ, as it's rounded
APART_FROM_LAST = 10  # the same where how many there are is from the last run


@dataclass(frozen=True)
class Far:
    n: int
    all: int
    about: bool  # how many there are is, at least partly, from the last run


class _Suite:
    """What one tool runs. A project's command can have more than one, one after the other."""

    def __init__(self, tool: str) -> None:
        self.tool, self.n, self.all = tool, 0, 0
        self.percent: int | None = None  # as it says itself
        self.reports = self.over = False
        self.lost = False  # it printed results that ae can't read, so nobody knows how many ran


class Counting:
    """It hears each line once, as it comes."""

    def __init__(self) -> None:
        self._suites: list[_Suite] = []
        self._own: list[tuple[int, int]] = []  # counts of something: see `far`

    def hear(self, line: str) -> None:
        if len(line) > LONGEST_COLOURED:
            return
        line = COLOURS.sub("", line)
        if len(line) > LONGEST:
            return
        now = self._suites[-1] if self._suites else None
        if now and now.reports:  # what failed tests had printed, which can be anything
            if ENDS.fullmatch(line) and _ended(line) in (now.n, now.all):  # and not that of a pytest that a test ran
                self._ends(now, line)
            return
        if self._pytest(line) or now and now.tool == "pytest" and not now.over:  # all else is what its tests print
            return
        self._tap(line) or self._vitest(line) or self._counts_itself(line)

    def _suite(self, tool: str) -> _Suite:
        """The one that's going. If there's none of this tool, it begins."""
        if not self._suites or self._suites[-1].over or self._suites[-1].tool != tool:
            self._suites.append(_Suite(tool))
        return self._suites[-1]

    @staticmethod
    def _ends(now: _Suite, line: str) -> None:
        """It says how many ran, whatever ae made of the lines before."""
        now.reports, now.over, now.lost, now.percent = False, True, False, None
        now.n = min(_ended(line), now.all or LARGEST)

    def _pytest(self, line: str) -> bool:
        if STARTS.fullmatch(line):
            self._suites.append(_Suite("pytest"))
            return True
        now = self._suites[-1] if self._suites and self._suites[-1].tool == "pytest" else None
        if now and not now.over:
            if REPORTS.fullmatch(line):
                now.reports = True
                return True
            if ENDS.fullmatch(line):
                self._ends(now, line)
                return True
            there = COLLECTED.fullmatch(line)
            if there:
                chosen = SELECTED.search(there[2])
                now.all = int(chosen[1] if chosen else there[1])
                return True
            there = WORKERS.fullmatch(line)
            if there:
                now.all = int(there[1])
                return True
        row = DOTS.fullmatch(line)
        one = None if row else NAMED.fullmatch(line) or BY_WORKER.fullmatch(line)
        if not row and not one:
            if ROW.fullmatch(line) or now and not now.over and PERCENT.fullmatch(line):
                self._suite("pytest").lost = True
                return True
            return False
        now = self._suite("pytest")
        if row and row[3]:
            now.n, now.all = int(row[3]), int(row[4])
        else:
            if row:
                now.n, now.percent = now.n + len(row[1]) - row[1].count("R"), int(row[2])
            else:
                word, percent = one.groups() if one.re is NAMED else reversed(one.groups())
                now.n, now.percent = now.n + (word != "RERUN"), int(percent)  # one that runs again counts once
        return True

    def _tap(self, line: str) -> bool:
        here = self._suites[-1] if self._suites and self._suites[-1].tool == "tap" and not self._suites[-1].over else None
        plan, ok = PLAN.fullmatch(line), (OK_OF_A_PLAN if here and here.all else OK).fullmatch(line)
        if not plan and not ok:
            return False
        # Another one begins with a plan, though this one has one or didn't run as many, or counts from the start again.
        if here and (here.all or 0 < here.n != int(plan[1]) if plan else int(ok[1]) <= here.n):
            here.over = True
        now = self._suite("tap")
        if plan:
            now.all = int(plan[1])
        else:
            now.n = int(ok[1])
        return True

    def _vitest(self, line: str) -> bool:
        file = FILE.fullmatch(line)
        if file:
            self._suite("vitest").n += int(file[1])
        return bool(file)

    def _counts_itself(self, line: str) -> bool:
        for n, all in OWN.findall(line):
            if int(n) <= int(all):
                self._own = [*(one for one in self._own if one[1] != int(all)), (int(n), int(all))][-10:]
        return True

    def far(self, before: Sequence[int] = (), said: str = "") -> Far | None:
        """How many have run and how many there are, or None if that isn't sure. `before` is what the last run that
        passed had, as `had` gave it, and `said` what that one printed at its end."""
        before = tuple(before) or tuple(filter(None, (total(said),)))
        suites = list(self._suites)
        if not suites:
            return self._by_their_own(sum(before))
        found = []
        for number, one in enumerate(suites):
            all = one.all or (one.n if one.over else before[number] if number < len(before) else 0)
            apart = APART if one.all else APART_FROM_LAST
            if one.lost or not one.n and not one.over:  # until there's one, nobody knows whether ae can read them
                return None
            if not all or one.n > all or one.percent is not None and abs(one.percent - one.n * 100 / all) > apart:
                return None
            found.append((one.n, all, not (one.all or one.over)))
        rest = sum(before[len(suites):])
        return Far(sum(n for n, *_ in found), sum(all for _, all, _ in found) + rest,
                   bool(rest) or any(about for *_, about in found))

    def _by_their_own(self, before: int) -> Far | None:
        """Other things count too, such as the steps of an install. So it has to be about as many as there were."""
        for n, all in reversed(self._own):
            if before / 2 <= all <= before * 2:
                return Far(n, all, False)
        return None

    def had(self) -> tuple[int, ...]:
        """How many each had, for the next run to go by. Empty if it isn't known."""
        all_of_them = tuple(one.all or (0 if one.lost else one.n) for one in self._suites)
        return all_of_them if all(all_of_them) else ()


def _ended(line: str) -> int:
    return sum(int(n) for n in ENDED.findall(line))


def total(said: str) -> int:
    """How many tests there were, by the last line in which a tool says how many passed. 0 if none does."""
    for line in reversed(said.splitlines()):
        passed, failed = PASSED.search(line), FAILED.search(line)
        if passed or failed:
            return sum(int(one[1]) for one in (passed, failed) if one)
    for line in said.splitlines():
        tests = TESTS.fullmatch(line)
        if tests:
            return int(tests[1])
    return 0
