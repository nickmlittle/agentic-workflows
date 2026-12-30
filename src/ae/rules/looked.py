"""What the merge record says of the screens: what was clicked, what was seen, and what wasn't checked.

The pictures and steps are as ae kept them. What the agents made of them is their own word, and said as that. The record
of a merge can be public, and a page can show the owner's real data. So where files that the commit doesn't have went
into a picture, only counts leave the laptop.
"""

from __future__ import annotations

import re
from typing import Any, Mapping, Sequence

Row = Mapping[str, Any]

LONGEST = 300  # characters of anyone's words
MOST_LINES = 12  # of each kind
LINK = re.compile(r"https?://(?!127\.0\.0\.1|localhost)\S+")
HOME = re.compile(r"(/Users|/home)/[^/\s\"'”]+|[A-Za-z]:\\Users\\[^\\\s\"'”]+")


def current(one: Row, tree: str) -> bool:
    """Whether a picture is of the files as they are now, which `tree` stands for."""
    return bool(tree) and tree in (one.get("tree"), one.get("with_new"))


def lines(screens: Sequence[Row], tree: str, seen: Sequence[Row], unchecked: Sequence[Row], private: bool = False,
          public: bool = False) -> list[str]:
    """Nothing where ae never tried to look. `seen` and `unchecked` are the agents' words, each with its stage. `public` is
    for what can leave the laptop."""
    if not screens:
        return []
    taken = [one for one in screens if one.get("picture") and not one.get("why")]
    failed = [one for one in screens if one.get("why")]
    pictures = sum(len(one.get("frames") or ()) or 1 for one in taken)
    now = sum(len(one.get("frames") or ()) or 1 for one in taken if current(one, tree))
    sequences = _sequences(screens)
    steps = [step for one in sequences for step in one["did"]]
    counted = (f"{_many(sum('click' in one for one in steps), 'click')}, {_many(sum('fill' in one for one in steps), 'text')} "
               f"typed and {_many(sum('press' in one for one in steps), 'key')} pressed")
    of_now = f"{_many(pictures, 'picture')}, {now} of them of the files as they are now"
    if public and private:
        return [
            f"- Clicked: {counted}.",
            f"- Seen: {of_now}.",
            "- Not checked: " + (f"ae couldn't look {_times(len(failed))}. " if failed else "")
            + (f"The agents name {_many(len(unchecked), 'thing')} that they didn't check." if unchecked
               else "The agents name nothing."),
            "- Files that aren't in this commit were in the pictures, so the words for all this are kept only where ae runs.",
        ]
    word = (lambda text: _safe(text)) if public else _short
    found = [f"- Clicked, by the {one['by']} on {word(one['path'])}: {', then '.join(_step(step, word) for step in one['did'])}."
             for one in sequences[-MOST_LINES:]]
    if not found:
        found = ["- Clicked: nothing. The pictures are of pages as they opened." if taken else "- Clicked: nothing."]
    where = list(dict.fromkeys(f"{word(one['path'])} at {one['width']}×{one['height']}" for one in taken))
    found.append(f"- Seen: {of_now}" + (f": {', '.join(where[:MOST_LINES])}." if where else "."))
    found += [f"- Seen, in the {one['stage']}'s own words: {word(one['text'])}" for one in seen[-MOST_LINES:]]
    if not now:
        found.append("- Not checked: no picture is of the files as they are now.")
    # What a server or a browser said of a failure can have anything in it, so only its first sentence goes on.
    found += [f"- Not checked: {word(why)}" for why in list(dict.fromkeys(
        str(one["why"]).split(" It said: ")[0].split("\n")[0] for one in failed))[-MOST_LINES:]]
    found += [f"- Not checked, says the {one['stage']}: {word(one['text'])}" for one in unchecked[:MOST_LINES]]
    if len(unchecked) > MOST_LINES:
        found.append(f"- Not checked: {len(unchecked) - MOST_LINES} more things that the agents name.")
    return found


def in_short(screens: Sequence[Row], tree: str, unchecked: Sequence[Row]) -> str:
    """For news of a merge that went by itself, in one line."""
    if not screens:
        return ""
    clicked, seen, *_ = lines(screens, tree, (), unchecked, private=True, public=True)
    missed = f"the agents name {_many(len(unchecked), 'thing')} that they didn't check" if unchecked else "the agents name nothing unchecked"
    return f"{clicked[2:]} {seen[2:]} And {missed}."


def _sequences(screens: Sequence[Row]) -> list[dict[str, Any]]:
    """What was done, once: each look at an open screen has all the steps before it, so only the longest is told."""
    found: list[dict[str, Any]] = []
    for one in screens:
        did = list(one.get("did") or ())
        if not did:
            continue
        new = {"by": one.get("by", "agent"), "path": one.get("path", "/"), "did": did}
        if any(old["by"] == new["by"] and old["path"] == new["path"] and old["did"][:len(did)] == did for old in found):
            continue
        found = [old for old in found
                 if not (old["by"] == new["by"] and old["path"] == new["path"] and did[:len(old["did"])] == old["did"])]
        found.append(new)
    return found


def _step(step: Row, word: Any) -> str:
    if "click" in step:
        return f"clicked “{word(step['click'])}”"
    if "fill" in step:
        return f"typed “{word(step['text'])}” into “{word(step['fill'])}”"
    return f"pressed {word(step['press'])}"


def _short(text: str) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= LONGEST else f"{text[:LONGEST].rstrip()} (and more)"


def _safe(text: str) -> str:
    """Without links elsewhere or a home folder's name, and with nothing that GitHub acts on: a name or a ticket."""
    text = HOME.sub("~", LINK.sub("(a link)", _short(text)))
    return text.replace("@", "@\u200b").replace("#", "#\u200b")


def _many(count: int, what: str) -> str:
    return f"{count} {what}{'' if count == 1 else 's'}"


def _times(count: int) -> str:
    return "once" if count == 1 else f"{count} times"
