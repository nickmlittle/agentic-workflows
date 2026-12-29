"""What a set of designs has to have before ae keeps it. An agent wrote all of it, so all of it is checked."""

from __future__ import annotations

import re
from typing import Any, Mapping, Sequence

Row = dict[str, Any]

KEYS = ("A", "B", "C")
LONGEST = {"name": 80, "line": 200, "good": 300, "bad": 300, "look": 160, "says": 1_000, "file": 300}  # letters
MOST_TO_LOOK_AT = 5
NEWEST = 9_999  # versions
FIELDS = ("key", "name", "line", "good", "bad", "look", "file")
BIGGEST = 5_000_000  # bytes of one design's file
WORDS = 300  # letters of what's kept about one that doesn't open
COMMIT = re.compile(r"[0-9a-f]{40}(?:[0-9a-f]{24})?")
TAG = re.compile(r"<[a-zA-Z]")


def files(count: int) -> tuple[str, ...]:
    """What a designer calls its files: one, or one for each of several. They're the first version, and never change."""
    return ("v1.html",) if count == 1 else tuple(f"v1{key.lower()}.html" for key in KEYS[:count])


def of_report(made: Sequence[Mapping[str, Any]], folder: str) -> list[Row]:
    """A designer's designs as `why_not` wants them. Their keys and files are up to ae."""
    return [{**{name: one[name] for name in FIELDS if name not in ("key", "file")}, "key": key, "file": f"{folder}/{file}",
             "name": _without_key(one["name"], key)} for key, file, one in zip(KEYS, files(len(made)), made)]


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
