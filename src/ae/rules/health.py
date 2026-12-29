"""How a project's tests are doing, and what the time of its work goes to: when that's worth saying, and when it isn't.

One slow run says nothing, and nor do the first few of a project. All times are in seconds, and handed in.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Sequence

RUNS = 20  # that are shown, the last ones
LAST = 5  # runs that have to agree before anything is said, and as many before them to compare with
HALF_AGAIN = 1.5
PIECES = 10  # of work, the last ones. Fewer are shown, and nothing is said of them.
LONGEST = 24 * 60 * 60  # that a limit can be

BUILDING, REVIEWS, TESTS, OWNER, WAITING, REST = "building", "reviews", "tests", "owner", "waiting", "rest"
PARTS = (BUILDING, REVIEWS, TESTS, OWNER, WAITING, REST)
SLOWER, OVER_LIMIT, MORE_THAN_BUILDING = "slower", "limit", "share"

Span = tuple[float, float]  # when it began and ended


def middle(numbers: Sequence[float]) -> float:
    """Of two in the middle, what's between them."""
    ordered, half = sorted(numbers), len(numbers) // 2
    return ordered[half] if len(ordered) % 2 else (ordered[half - 1] + ordered[half]) / 2


def average(numbers: Sequence[float]) -> float:
    return sum(numbers) / len(numbers)


def got_slower(runs: Sequence[float]) -> tuple[float, float] | None:
    """What a run took before and what it takes now, if the last ones surely take longer. The oldest comes first."""
    before, last = runs[-RUNS:-LAST], runs[-LAST:]
    if len(before) < LAST:
        return None
    was, now = middle(before), middle(last)
    return (was, now) if min(last) > was and now >= was * HALF_AGAIN else None


def over_limit(runs: Sequence[float], limit: float | None) -> float | None:
    """What a run takes now, if that's more than the owner wants."""
    if not limit or len(runs) < LAST:
        return None
    now = middle(runs[-LAST:])
    return now if now > limit else None


def were_busy(beside: Sequence[bool]) -> bool:
    """Whether other tests went on at the same time as most of the last runs, and not as most of those before.
    `beside` says it for each run."""
    before, last = beside[-RUNS:-LAST], beside[-LAST:]
    return sum(last) * 2 > len(last) and sum(before) * 2 < len(before)


def more_than_building(pieces: Sequence[Mapping[str, float]]) -> bool:
    """Whether tests take more of the work than building does: in all of it, and in most of the pieces."""
    if len(pieces) < PIECES:
        return False
    more = [one[TESTS] > one[BUILDING] for one in pieces]
    return sum(one[TESTS] for one in pieces) > sum(one[BUILDING] for one in pieces) and sum(more) * 2 > len(more)


def share(whole: Span, layers: Iterable[tuple[str, Iterable[Span]]]) -> dict[str, float]:
    """What the time of a piece of work went to. Each moment counts once, for the first layer that has it, so all of
    it together is the whole."""
    found, free = dict.fromkeys(PARTS, 0.0), [whole]
    for name, spans in layers:
        left = without(free, spans)
        found[name] += _length(free) - _length(left)
        free = left
    found[REST] += _length(free)
    return found


def without(spans: Iterable[Span], others: Iterable[Span]) -> list[Span]:
    """What's left of these once the others are taken out."""
    left, others = [], sorted(others)
    for begin, end in sorted(spans):
        for from_, to in others:
            if to <= begin or from_ >= end:
                continue
            if from_ > begin:
                left.append((begin, from_))
            begin = max(begin, to)
        if begin < end:
            left.append((begin, end))
    return left


def meet(one: Span, other: Span) -> bool:
    return one[0] < other[1] and other[0] < one[1]


def _length(spans: Iterable[Span]) -> float:
    return sum(end - begin for begin, end in spans)
