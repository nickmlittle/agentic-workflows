"""Decisions: which counts now, which was replaced, which is still open, and which can't both hold.

They're the rows of the service's `decision` table, as dictionaries. All of it follows from what the
owner answered, and never from what someone wrote about it.
"""

from __future__ import annotations

import re
from typing import Any, Iterable, Mapping, Sequence

Row = Mapping[str, Any]

PERMISSION, TRUST, TICKETS, QUESTION, SAID = "permission", "trust", "tickets", "question", "said"
# About a piece of work: to start it, to skip one of its stages, to merge it, and what to do when it
# can't go on. FOLDER is about its worktree, if that still has files in it after the merge. See `workflow`.
WORK, SKIP, MERGE, HELD, FOLDER = "work", "skip", "merge", "held", "folder"
ABOUT_WORK = (WORK, SKIP, MERGE, HELD, FOLDER)
# Whether work can be built in a project at all, and how it's got ready and checked there. See `switch`.
SWITCH = "switch"
# The owner takes back a folder that they opened for the lead to read in. ae writes it down, and nobody asks it.
READS = "reads"
# "Let her rip": the owner's own button too, on and off. Nobody can ask for it. See `rip`.
RIPS = "rips"
# A stream's plan, for the owner to agree to and start: see `planning`.
PLAN = "plan"
# ae asks these by itself, and not for a lead. So no lead waits for the answer.
AES_OWN = (SKIP, MERGE, HELD, FOLDER)
# What the owner is asked about one thing the lead wants to do. They say nothing about the project.
PASSING = (PERMISSION, TRUST, READS, RIPS)
# With these, words alone would leave ae to guess whether it was a yes.
ONLY_CHOICES = (PERMISSION, TRUST, TICKETS, SWITCH, PLAN, *ABOUT_WORK)

LONGEST_TITLE = 120  # of a question that a lead asks, in letters
LONGEST_MEANS = 200  # and of the one line on what it means

# A choice that says nothing without words: something else first, before it's merged.
FIRST = "first"

COUNTS, REPLACED, OPEN, CLOSED = "counts now", "replaced", "open", "withdrawn"
THEN = "answered, for the work as it was then"  # whether it still is, only the work's records say
KEEP = "keep"  # the choice that leaves what a question would replace as it is
YES, ALWAYS, NO, DELETE = "yes", "always", "no", "delete"
OPENS = "opens"  # yes to a permission, and to all other reading in the folder that it names, for good
OFF = "off"  # the owner's own button, and never a choice under a question

# How the one try of a project's checks went, before anything is built there. The owner can take them as they are.
TRYING, PASSED, FAILED, ANYWAY = "going", "passed", "failed", "anyway"


def why_not_asked(title: str, means: str, options: Sequence[Row]) -> str:
    """Why this isn't a question that the owner can take in at once. Empty if it is."""
    if not title or len(title) > LONGEST_TITLE:
        return (f"The question is a short title, of up to {LONGEST_TITLE} characters. The rest goes in `means`, "
                "the choices and `background`.")
    if not means or len(means) > LONGEST_MEANS:
        return f"Say in `means`, in one line of up to {LONGEST_MEANS} characters, what changes and what that means for them."
    labels = [one["label"] for one in options]
    return "" if all(labels) and len(set(labels)) == len(labels) else "Each option needs a label of its own."


def standing(decisions: Iterable[Row]) -> dict[str, str]:
    """How each one stands."""
    decisions = list(decisions)
    replaced = {one["replaces"] for one in decisions if replaces(one)}
    on = {one["id"] for one in switched(decisions).values()}
    said = [one["id"] for one in decisions if one["kind"] == SWITCH and one["state"] == "answered"][-1:]
    replaced |= {one["id"] for one in decisions if one["kind"] == SWITCH and one["id"] not in on
                 and (one["choices"] == [YES] or [one["id"]] != said)}
    rips = ripping(decisions)
    replaced |= {one["id"] for one in decisions if one["kind"] == RIPS and one["choices"] == [YES] and one != rips}
    agreed = {one["about"]["plan"]: one["id"] for one in sorted(
        (one for one in decisions if one["kind"] == PLAN and one["choices"] == [YES]), key=lambda one: one["answered"])}
    replaced |= {one["id"] for one in decisions
                 if one["kind"] == PLAN and one["choices"] == [YES] and agreed[one["about"]["plan"]] != one["id"]}
    states = {"open": OPEN, "withdrawn": CLOSED}
    return {
        one["id"]: states.get(one["state"]) or (
            THEN if one["kind"] in ABOUT_WORK else REPLACED if one["id"] in replaced else COUNTS
        )
        for one in decisions
    }


def switched(decisions: Iterable[Row]) -> dict[str, Row]:
    """Repo -> the owner's yes to building in it that counts now. Where there's none, nothing is built.

    Switching it off names each yes that it ends. So no clock has to say which came last.
    """
    answered = [one for one in decisions if one["kind"] == SWITCH and one["state"] == "answered"]
    over = {id for one in answered if one["choices"] == [OFF] for id in one["about"]["ends"]}
    return {one["about"]["repo"]: one for one in answered if one["choices"] == [YES] and one["id"] not in over}


def ripping(decisions: Iterable[Row]) -> Row | None:
    """The owner's press that lets everything through in this project, if that counts now. All of ae goes by this.

    Turning it off names each press that it ends, as in `switched`.
    """
    pressed = [one for one in decisions if one["kind"] == RIPS and one["state"] == "answered"]
    over = {id for one in pressed if one["choices"] == [OFF] for id in one["about"]["ends"]}
    return next((one for one in reversed(pressed) if one["choices"] == [YES] and one["id"] not in over), None)


def tried(yes: Row) -> str:
    """How the try of its commands went. Until that's known, it's still to be done."""
    if not yes["about"]["setup"] and not yes["about"]["checks"]:
        return PASSED  # there's nothing to try
    how = yes["outcome"].get("try") or {}
    return ANYWAY if how.get("state") == FAILED and how.get("anyway") else how.get("state") or TRYING


def replaces(one: Row) -> bool:
    """Whether the owner's answer put this in the place of another."""
    return bool(one["replaces"]) and one["state"] == "answered" and KEEP not in (one["choices"] or ())


def replaced_by(decisions: Iterable[Row], id: str) -> Row | None:
    return next((one for one in decisions if one["replaces"] == id and replaces(one)), None)


def contradictions(decisions: Iterable[Row]) -> list[tuple[Row, Row]]:
    """Two that count now and give another answer to the same question.

    Only what's certain. Two can also say the opposite in other words, which only a reader sees.
    """
    decisions = list(decisions)
    how = standing(decisions)
    counting = [one for one in decisions if how[one["id"]] == COUNTS and one["kind"] not in (*PASSING, TICKETS, SWITCH, PLAN)]
    return [
        (one, other)
        for number, one in enumerate(counting)
        for other in counting[number + 1 :]
        if _same(one["question"], other["question"]) and answer_to(one) != answer_to(other)
    ]


def answer_to(one: Row) -> str:
    """The owner's answer: what they chose, and what they wrote. For `SAID`, only what they wrote."""
    labels = {option["id"]: option["label"] for option in one["options"]}
    chosen = ", ".join(labels[choice] for choice in one["choices"] or () if choice in labels)
    if one["choices"] == []:
        chosen = "None of them"
    return ": ".join(filter(None, [chosen, one["words"].strip()]))


def taken_for_yes(one: Row) -> Row | None:
    """The owner's message that a lead took for their yes to this, if it wasn't their press: see `rip`. `entry` is which
    one, `words` what they wrote, and `said` when."""
    return (one.get("outcome") or {}).get("yes")


def needs_choice(one: Row) -> bool:
    """Whether words alone can't answer it."""
    return one["kind"] in ONLY_CHOICES or bool(one["replaces"])


def trusted(decisions: Iterable[Row]) -> dict[str, bool]:
    """Folder -> what the owner said last about trusting it."""
    asked = [one for one in decisions if one["kind"] == TRUST and one["state"] == "answered"]
    asked.sort(key=lambda one: one["answered"])
    return {folder: one["choices"] == [YES] for one in asked for folder in one["about"]["folders"]}


def standing_yeses(decisions: Iterable[Row]) -> list[str]:
    """How the commands begin that the owner has said yes to for good."""
    return [
        one["about"]["always"]
        for one in decisions
        if one["kind"] == PERMISSION and one["choices"] == [ALWAYS] and one["about"].get("always")
    ]


def opened(decisions: Iterable[Row]) -> dict[str, Row]:
    """Folder -> the owner's yes to having this project's lead read in it, where that counts now."""
    answered = [one for one in decisions if one["state"] == "answered"]
    over = {id for one in answered if one["kind"] == READS for id in one["about"]["ends"]}
    return {
        one["about"]["opens"]: one for one in answered
        if one["kind"] == PERMISSION and one["choices"] == [OPENS] and one["about"].get("opens") and one["id"] not in over
    }


def really_said(quote: str, messages: Sequence[Row]) -> Row | None:
    """The owner's latest message with these words in it. Capitals, spaces and quotes don't matter.

    One or two words, such as "yes", could be about anything. So they have to be all of the last one.
    """
    wanted = _words(quote)
    if not wanted:
        return None
    if len(wanted.split()) < 3:
        return next((one for one in messages[-1:] if wanted == _words(one["text"])), None)
    return next((one for one in reversed(messages) if f" {wanted} " in f" {_words(one['text'])} "), None)


def is_a_question(quote: str, message: str) -> bool:
    """Whether those words in their message were asked, and so decide nothing."""
    wanted = f" {_words(quote)} "
    sentences = re.findall(r"[^.!?\n]+[.!?]*", message)
    having = [one for one in sentences if wanted in f" {_words(one)} "]
    if not having:  # it goes over more than one
        having = [one for one in sentences if f" {_words(one)} " in wanted]
    return quote.strip().endswith("?") or bool(having) and all(one.rstrip().endswith("?") for one in having)


def all_of_it(quote: str, message: str) -> bool:
    """Whether that's the whole message and not a part, as what's around a part can turn it around."""
    return _same(quote, message)


def _same(one: str, other: str) -> bool:
    return _words(one) == _words(other)


def _words(text: str) -> str:
    return " ".join(re.findall(r"\w+", text.casefold()))
