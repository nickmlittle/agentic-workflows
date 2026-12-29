"""What a set of designs has to have before ae keeps it. An agent wrote all of it, so all of it is checked."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from typing import Any, Mapping, Sequence

Row = dict[str, Any]

KEYS = ("A", "B", "C")
LONGEST = {"name": 80, "line": 200, "good": 300, "bad": 300, "look": 160, "says": 1_000, "file": 300,
           "changes": 300, "stays": 300, "unsure": 300, "loose": 200, "pick": 300}  # letters
MOST_TO_LOOK_AT = 5
MOST_LOOSE = 8
NEWEST = 9_999  # versions
FIELDS = ("key", "name", "line", "good", "bad", "look", "file")
BIGGEST = 5_000_000  # bytes of one design's file
WORDS = 300  # letters of what's kept about one that doesn't open
# What a note in the talk says of a set besides that it's there: that a version is shown again, that the idea was dropped, or
# that it was picked up again. They say nothing of what's in the way of the lead.
SHOWN, DROPPED, PICKED_UP = "shown", "dropped", "picked up"
NOTED = (SHOWN, DROPPED, PICKED_UP)
NONE = "none"  # what a lead says of a ticket or of work that isn't for the designs there are
COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
TAG = re.compile(r"<[a-zA-Z]")


def files(count: int, version: int = 1) -> tuple[str, ...]:
    """What a designer calls its files: one, or one for each of several. Each version has its own, and they never change."""
    return (f"v{version}.html",) if count == 1 else tuple(f"v{version}{key.lower()}.html" for key in KEYS[:count])


def version_of(agreed: Mapping[str, Any]) -> int:
    """Which version a designer was asked for. The first one changes nothing that there is."""
    return (agreed.get("change") or {}).get("version", 1)


def why_not_changed(changes: Any, stays: Any, unsure: Any) -> str:
    """What's missing in what the owner is told of a new version."""
    return (_why_not_a_line(changes, "What changes", LONGEST["changes"]) or _why_not_a_line(stays, "What stays", LONGEST["stays"])
            or (_why_not_a_line(unsure, "What you're not sure of", LONGEST["unsure"]) if unsure else ""))


def why_not_on(said: Row, version: int, begun: str, dropped: str = "", picked_up: str = "", unread: Sequence[str] = ()) -> str:
    """Why these words of the owner's can't be for what's asked now. They were heard already when that version was begun, or
    before they last decided something about it. So a lead can't go on with a design by itself, nor twice on one message.
    Those in `unread` had been written by then, but no lead had them yet."""
    if said["made"] <= begun and said["id"] not in unread:
        return f"The owner wrote that before version {version} was begun, so it can have been for that one. Ask them what they want now."
    if said["made"] <= dropped:
        return "The owner wrote that before this idea was dropped. Ask them whether they want it after all."
    return "The owner wrote that before they picked it up again, so it counts no more. Ask them." if said["made"] <= picked_up else ""


def of_report(made: Sequence[Mapping[str, Any]], folder: str, version: int = 1) -> list[Row]:
    """A designer's designs as `why_not` wants them. Their keys and files are up to ae."""
    return [{**{name: one[name] for name in FIELDS if name not in ("key", "file")}, "key": key, "file": f"{folder}/{file}",
             "name": _without_key(one["name"], key)} for key, file, one in zip(KEYS, files(len(made), version), made)]


def _without_key(name: Any, key: str) -> Any:
    """The page has the letter before the name already, and agents like to write it too: "A: By aisle"."""
    return re.sub(rf"^\s*{key}\s*[:.)]\s+(?=\S)", "", name) if isinstance(name, str) else name


def why_not(name: Any, version: Any, commit: Any, designs: Any, pick: Any, says: Any) -> str:
    """What's wrong with a set, or nothing."""
    if type(version) is not int or not 1 <= version <= NEWEST:
        return f"A set's version is a number from 1 to {NEWEST}."
    if not isinstance(commit, str) or not COMMIT.fullmatch(commit):
        return "Give the whole id of the commit that has the designs."
    if not isinstance(designs, (list, tuple)) or not 1 <= len(designs) <= len(KEYS):
        return f"A set has one to {len(KEYS)} designs."
    wrong = _why_not_a_line(name, "A set's name", LONGEST["name"])
    for key, one in zip(KEYS, designs):
        wrong = wrong or _why_not_a_design(one, key)
    if wrong:
        return wrong
    if len({one["file"] for one in designs}) < len(designs):
        return "Each design needs a file of its own."
    if not isinstance(pick, str) or pick and pick not in KEYS[:len(designs)]:
        return "The pick isn't one of these designs."
    if not isinstance(says, str) or len(says) > LONGEST["says"] or not says.replace("\n", "").isprintable():
        return f"What the lead says is text of up to {LONGEST['says']} letters."
    return ""


def as_kept(one: Mapping[str, Any]) -> Row:
    """A design that `why_not` had nothing against."""
    return {**{name: one[name].strip() for name in FIELDS if name != "look"}, "look": [each.strip() for each in one["look"]]}


def why_not_shown(size: int, content: bytes) -> str:
    """Why this file can't be a design, whoever made it. One that's too big needn't be read for that."""
    if size > BIGGEST:
        return f"Its file is larger than {BIGGEST // 1_000_000} MB, so ae doesn't open it."
    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        return "Its file isn't text in UTF-8, so ae can't show it."
    return "" if TAG.search(text) and "\0" not in text else "There's no page in its file."


def _why_not_a_design(one: Any, key: str) -> str:
    if not isinstance(one, Mapping) or set(one) != set(FIELDS):
        return f"A design has exactly these: {', '.join(FIELDS)}."
    if one["key"] != key:
        return f"The designs are {', '.join(KEYS)}, in that order and from A on."
    for name in ("name", "line", "good", "bad"):
        wrong = _why_not_a_line(one[name], f"What {key} has as `{name}`", LONGEST[name])
        if wrong:
            return wrong
    look = one["look"]
    if not isinstance(look, (list, tuple)) or not 1 <= len(look) <= MOST_TO_LOOK_AT:
        return f"Give one to {MOST_TO_LOOK_AT} things to look at first in {key}."
    for each in look:
        wrong = _why_not_a_line(each, f"What to look at first in {key}", LONGEST["look"])
        if wrong:
            return wrong
    return _why_not_a_file(one["file"], key)


def _why_not_a_line(text: Any, what: str, longest: int) -> str:
    good = isinstance(text, str) and text.strip() and len(text) <= longest and text.isprintable()
    return "" if good else f"{what} is one line of up to {longest} letters."


def _why_not_a_file(file: Any, key: str) -> str:
    wrong = _why_not_a_line(file, f"The file of {key}", LONGEST["file"])
    if wrong:
        return wrong
    if "\\" in file or file != file.strip() or any(part in ("", ".", "..") for part in file.split("/")):
        return f"Give the file of {key} by its path in the repo, such as designs/a.html."
    return "" if file.lower().endswith(".html") else f"The file of {key} isn't an HTML file."


# Building one of them.


@dataclass(frozen=True)
class Idea:
    """How it is now with the designs of one name. Each thing that happens with them is counted: a version that's asked
    for or that comes, and that they're dropped or picked up again. So it never goes back to what it was."""

    name: str
    newest: int  # version, also one that a designer is still at
    happened: int
    dropped: bool = False


def to_build(found: Row, key: str, change: Mapping[str, Any] | None, loose: Sequence[Row]) -> Row:
    """One design of this version with all its words, as the owner is asked about it and as it's built. `change` is what
    its designer was asked to change, if it's no first version."""
    its = next(one for one in found["designs"] if one["key"] == key)
    return {
        "set": found["id"], "name": found["name"], "version": found["version"], "key": key, "one_of": len(found["designs"]),
        "called": its["name"], **{part: its[part] for part in ("line", "good", "bad", "file")}, "look": list(its["look"]), "sha": found["sha"],
        "change": {part: change[part] for part in ("from", "changes", "stays", "unsure")} if change else None, "loose": list(loose)}


def why_not_loose(loose: Any) -> str:
    """What's wrong with what a lead says is still open in a design, each with what it goes by if the owner says nothing."""
    if not isinstance(loose, (list, tuple)) or len(loose) > MOST_LOOSE:
        return f"What's still loose is a list of up to {MOST_LOOSE}."
    for one in loose:
        if not isinstance(one, Mapping):
            return "Each thing that's still loose has a `what` and a `pick`."
        wrong = (_why_not_a_line(one.get("what"), "What's still loose", LONGEST["loose"])
                 or _why_not_a_line(one.get("pick"), "Your pick for what's still loose", LONGEST["pick"]))
        if wrong:
            return wrong
    return ""


def which(design: Mapping[str, Any]) -> str:
    """Such as: version 2 of “The list”. With its letter, if there are others beside it."""
    return f"{design['key'] + ' of ' if design['one_of'] > 1 else ''}version {design['version']} of “{design['name']}”"


def code(ticket: str, title: str, agreed: Mapping[str, Any], but: Sequence[str] = ()) -> str:
    """Stands for exactly this design and all that's agreed with it. With anything else in it, it's another one."""
    held = {"ticket": ticket, "title": title, "agreed": {name: value for name, value in agreed.items() if name not in but}}
    return hashlib.sha256(json.dumps(held, sort_keys=True).encode("utf-8")).hexdigest()[:8]
