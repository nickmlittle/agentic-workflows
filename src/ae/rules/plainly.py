"""What a command does, in plain words, for the question whether an agent may run it.

It decides nothing: the owner does, and the command itself stands beside it. So it may say too little, and never
that something only looks when it isn't sure. ae's own words come from `WORDS` alone. What's from the command is
handed on apart from them, as a `name`, so that nothing an agent writes can pass for something that ae says.
"""

from __future__ import annotations

import re
from typing import Any, Iterator, NamedTuple, Protocol, Sequence

from ae.rules import worker

Row = dict[str, Any]
Line = list[dict[str, str]]  # `{"words": ...}` is ae's, and `{"name": ...}` is from the command

LONGEST = 100  # letters of one name
MOST_NAMES, MOST_LINES = 4, 12

SHOWS, PART, COUNTS, LISTS, FINDS = (
    "Shows what's in", "Shows part of", "Counts what's in", "Lists what's in", "Looks for files in")
GOES, HERE, SEARCHES, FOR, IN, MORE = "Goes to", "this folder", "Searches", "for", "in", "and more"
SAYS, WHERE = "Writes some words on the screen", "Shows which folder it's in"
UNKNOWN = "Runs something that ae doesn't know:"
UNCLEAR = "ae can't take this line apart, so go by the command itself"
CUT = "And more, which isn't shown here"
GIT = {
    "status": "Shows what isn't committed", "log": "Lists commits", "shortlog": "Counts commits",
    "show": "Shows as git has it:", "diff": "Shows what changed", "blame": "Shows who wrote each line of",
    "ls-files": "Lists the files that git has", "rev-parse": "Looks up in git:", "merge-base": "Looks up in git:",
    "rev-list": "Lists commits", "grep": SEARCHES, "branch": "Lists the branches", "worktree": "Lists the worktrees",
}
BY = {"log": "Lists commits, by", "diff": "Shows what changed, by", "rev-list": "Lists commits, by",
      "status": "Shows what isn't committed, by", "ls-files": "Lists the files that git has, by"}
WORDS = frozenset((SHOWS, PART, COUNTS, LISTS, FINDS, GOES, HERE, SEARCHES, FOR, IN, MORE, SAYS, WHERE, UNKNOWN, UNCLEAR,
                   CUT, *GIT.values(), *BY.values()))

# One piece of a command, as in `worker.PIECE`: only what bash and PowerShell read the same way. Here a word can
# also have `*` or `?` in it, and end in something quoted if it's an option, such as --format='%h %s'.
PIECE = re.compile(r"""
    (?P<space>[ \t]+)
    | (?P<ends>&&|\|\||[;|\n])
    | (?P<nothing>2>(?:&1|/dev/null))(?=[ \t\n;|]|$)
    | (?P<option>--[a-z-]+=)?(?P<quoted>"[^"']*(?:'[^"']*)*"|'[^"']*')(?=[ \t\n;|&]|$)
    | (?P<word>(?:[\w@%+=:./~*?^-]|\$\?)+)
""", re.VERBOSE)
# What `worker.ODD` has, but for a backslash that's in quotes and just a letter there.
ODD = re.compile(r"[`“”„‘’‚‛]|\$(?!\?)|\\(?=[\\\"'\s]|$)")
GLOB = re.compile(r"[*?]")
# What looks like a place, in what can't be taken apart.
PLACE = re.compile(r"(?<![\w.~/\\-])(?:~|\.\.(?![\w.])|/(?=[\w.*])|[A-Za-z]:[\\/])[\w@%+=:.~/\\*?-]*")

PAGES = ("head", "tail")
PLAIN = {"cat": SHOWS, "ls": LISTS, "wc": COUNTS}
SEARCHERS = ("grep", "egrep", "fgrep", "rg")
SHORT = re.compile(r"-[A-Za-z]+\d*|-\d+")
GREP_VALUED = {"rg": "ABCmefgtTdEjMr"}
GREP_LONG = frozenset(
    "--color --context --after-context --before-context --max-count --include --exclude --exclude-dir --glob --iglob --type "
    "--hidden --files --files-with-matches --count --ignore-case --line-number --recursive --no-heading --word-regexp "
    "--fixed-strings --extended-regexp --no-ignore --no-messages".split())
GREP_LONG_VALUED = frozenset(
    "--context --after-context --before-context --max-count --include --exclude --exclude-dir --glob --iglob --type".split())
FIND_OPTIONS = frozenset(
    "-name -iname -path -ipath -not -type -maxdepth -mindepth -mtime -mmin -newer -size -o -a -prune -print -empty".split())
FIND_ALONE = frozenset("-not -o -a -prune -print -empty".split())
GIT_MORE = re.compile(r"--(?:format|pretty|date|since|until|after|before|author|grep|abbrev|stat)=.*", re.DOTALL)
GIT_OPTIONS = worker.GIT_OPTIONS | {"--left-right", "--count", "--no-walk", "--no-stat", "--no-patch", "--tags", "--branches"}
BRANCH_OPTIONS = frozenset("-a -v -vv -r -av -avv --all --list --show-current --merged --no-merged".split())
SOME_LINES = re.compile(r"\d+(?:,\d+)?p")


class Places(Protocol):
    """Where things really are, wherever a link leads. `at` is the folder that a command is in."""

    def goes_to(self, at: str, word: str) -> str:
        """That folder, or nothing if there's none."""

    def outside(self, at: str, word: str) -> str:
        """The folder that this is in, if that's outside the project. Nothing if it's the project's."""


class Word(NamedTuple):
    text: str
    quoted: bool = False


class Unclear(Exception):
    """It isn't surely one that only looks."""


def command(text: str, folder: str, places: Places) -> Row:
    """`looks` is whether it surely only looks, as it's written. `outside` are the folders that it names."""
    outside: list[str] = []

    def names(at: str, *words: str) -> None:
        for word in words:
            found = places.outside(at, _before_globs(word))
            if found and found not in outside:
                outside.append(found)

    parts = _parts(text)
    if parts is None:
        names(folder, *_look_like_places(text))
        return _told([[_ae(UNCLEAR)]], outside, False)
    lines: list[Line] = []
    at, looks, said = folder, bool(parts), False
    for number, (joined, words) in enumerate(parts):
        piped = joined == "|"
        try:
            if any(_climbs_after_glob(word) for word in words):
                raise Unclear
            if words[0].text == "cd":
                after = parts[number + 1][0] if number + 1 < len(parts) else ""
                there = places.goes_to(at, words[1].text) if len(words) == 2 and words[1].text[0] != "-" else ""
                if not there or piped or after in ("|", "||") or joined == "||" or GLOB.search(words[1].text):
                    raise Unclear
                names(at, words[1].text)
                at, line = there, [_ae(GOES), _its(words[1])]
            else:
                line, read = _look(words, piped)
                said = said or not line
                names(at, *read)
        except Unclear:
            whole = " ".join(word.text for word in words)
            names(at, *_look_like_places(whole))
            shown = whole if whole in text else words[0].text
            looks, line = False, [_ae(UNKNOWN), _its(Word(shown))]
        if line and line not in lines:
            lines.append(line)
    if said and not lines:
        lines.append([_ae(SAYS)])
    return _told(lines, outside, looks)


def reading(path: str, folder: str, places: Places) -> Row:
    """With the agent's own tool for that."""
    found = places.outside(folder, path)
    return _told([], [found] if found else [], True)


def searching(pattern: str, where: str, folder: str, places: Places) -> Row:
    found = places.outside(folder, _before_globs(where)) if where else ""
    line = [_ae(SEARCHES), _its(Word(where)) if where else _ae(HERE), _ae(FOR), _its(Word(pattern))]
    return _told([line] if (where + pattern).isprintable() else [], [found] if found else [], True)


def _told(lines: list[Line], outside: list[str], looks: bool) -> Row:
    if len(lines) > MOST_LINES:
        lines = [*lines[:MOST_LINES], [_ae(CUT)]]
    # One that's inside another here needs no name of its own.
    outside = [one for one in outside if not any(
        one != other and one.startswith((f"{other.rstrip('/')}/", f"{other}\\")) for other in outside)]
    return {"does": lines, "outside": outside, "looks": looks}


def _ae(words: str) -> dict[str, str]:
    return {"words": words}


def _its(word: Word) -> dict[str, str]:
    return {"name": word.text if len(word.text) <= LONGEST else f"{word.text[:LONGEST]}…"}


def _them(words: Sequence[Word]) -> Line:
    return [*map(_its, words[:MOST_NAMES]), *([_ae(MORE)] if len(words) > MOST_NAMES else [])]


def _parts(text: str) -> list[tuple[str, list[Word]]] | None:
    """Each command in it, with what joins it to the one before. None if it's more than plain commands."""
    if ODD.search(text) or not all(letter.isprintable() or letter in "\n\t" for letter in text):
        return None
    parts: list[tuple[str, list[Word]]] = [("", [])]
    at, fresh = 0, True  # whether a new word can begin here
    while at < len(text):
        found = PIECE.match(text, at)
        if not found or not (fresh or found["space"] or found["ends"]):
            return None
        if found["nothing"] and not parts[-1][1]:
            return None
        if found["ends"]:
            if parts[-1][1] or found["ends"] != "\n" and parts[-1][0] != "\n":
                parts.append((found["ends"], []))
        elif found["quoted"]:
            parts[-1][1].append(Word((found["option"] or "") + found["quoted"][1:-1], True))
        elif found["word"] == "--%":
            return None
        elif found["word"]:
            parts[-1][1].append(Word(found["word"]))
        at, fresh = found.end(), bool(found["space"] or found["ends"])
    parts = [(joined, words) for joined, words in parts if words]
    # A quoted one could be a name with a space, and an empty one nothing at all.
    return None if any(not words[0].text or words[0].quoted for _, words in parts) else parts


def _look(words: list[Word], piped: bool) -> tuple[Line, list[str]]:
    """What it does and the places it names. Raises `Unclear` if it doesn't surely only look."""
    program, rest = words[0].text, words[1:]
    if program == "echo":
        return [], []
    if program == "pwd" and not rest:
        return [_ae(WHERE)], []
    if program in PLAIN or program in PAGES:
        others, _ = _options(rest, "nc" if program in PAGES else "")
        if others:
            return [_ae(PLAIN.get(program, PART)), *_them(others)], _texts(others)
        return ([_ae(LISTS), _ae(HERE)], ["."]) if program == "ls" else ([], [])
    if any(not word.quoted and word.text[:1] in "*?" for word in rest):
        raise Unclear  # it could become an option, by the name of a file
    if program in SEARCHERS:
        return _search(program, rest, piped)
    if program == "git":
        return _git(rest)
    if program == "find":
        return _find(rest)
    if program == "sed" and len(rest) >= 2 and rest[0].text == "-n" and SOME_LINES.fullmatch(rest[1].text):
        if any(word.text.startswith("-") for word in rest[2:]):
            raise Unclear
        return [_ae(PART), *_them(rest[2:])] if rest[2:] else [], _texts(rest[2:])
    if program in ("sort", "uniq") and all(re.fullmatch(r"-[bcdfghinruV]+", word.text) for word in rest):
        return [], []
    raise Unclear


def _options(words: Sequence[Word], valued: str, long: frozenset[str] = frozenset(), long_valued: frozenset[str] = frozenset()
             ) -> tuple[list[Word], dict[str, list[Word]]]:
    """What isn't an option, and what those that take something were given."""
    others: list[Word] = []
    given: dict[str, list[Word]] = {}
    left = list(words)
    while left:
        word = left.pop(0)
        text = word.text
        if text == "--":
            others += left
            break
        if text.startswith("--"):
            name, has, value = text.partition("=")
            if name not in long:
                raise Unclear
            if name in long_valued and not has and left:
                left.pop(0)
        elif text.startswith("-") and len(text) > 1:
            if not SHORT.fullmatch(text):
                raise Unclear
            takes = next((at for at, letter in enumerate(text) if letter in valued and at), 0)
            if takes and takes + 1 == len(text):
                given.setdefault(text[takes], []).extend(left[:1])
                del left[:1]
            elif takes:
                given.setdefault(text[takes], []).append(Word(text[takes + 1:]))
        else:
            others.append(word)
    return others, given


def _search(program: str, rest: Sequence[Word], piped: bool) -> tuple[Line, list[str]]:
    valued = GREP_VALUED.get(program, "ABCmefdD")
    others, given = _options(rest, valued, GREP_LONG, GREP_LONG_VALUED)
    lists = program == "rg" and any(word.text == "--files" for word in rest)
    patterns = [*given.get("e", ())]
    if not patterns and not given.get("f") and not lists:
        patterns, others = others[:1], others[1:]
    read = _texts([*others, *given.get("f", ())])
    if piped and not others:
        return [], read
    where = _them(others) if others else [_ae(HERE)]
    if lists:
        return [_ae(LISTS), *where], read
    return [_ae(SEARCHES), *where, *([_ae(FOR), *_them(patterns)] if patterns else [])], read


def _find(rest: Sequence[Word]) -> tuple[Line, list[str]]:
    if any(GLOB.search(word.text) and not word.quoted for word in rest):
        raise Unclear
    first = next((at for at, word in enumerate(rest) if word.text.startswith("-")), len(rest))
    folders, left, read = list(rest[:first]), list(rest[first:]), []
    while left:
        option = left.pop(0).text
        if option not in FIND_OPTIONS:
            raise Unclear
        if option not in FIND_ALONE:
            if not left:
                raise Unclear
            value = left.pop(0)
            read += [value.text] if option == "-newer" else []
    return [_ae(FINDS), *(_them(folders) or [_ae(HERE)])], [*_texts(folders), *read]


def _git(rest: Sequence[Word]) -> tuple[Line, list[str]]:
    left, elsewhere = list(rest), []
    while left and left[0].text in ("-C", "--no-pager"):
        if left.pop(0).text == "-C":
            if not left or elsewhere:  # a second one goes on from the first
                raise Unclear
            elsewhere = [left.pop(0)]
    does = left.pop(0).text if left else ""
    if does not in GIT or any(GLOB.search(word.text) and not word.quoted for word in left):
        raise Unclear
    options = [word for word in left if word.text.startswith("-")]
    others = [word for word in left if word not in options]
    if does == "worktree":
        if [word.text for word in left] != ["list"]:
            raise Unclear
        others = []
    elif does == "branch":
        if others or not all(word.text in BRANCH_OPTIONS for word in options):
            raise Unclear
    elif not all(word.text in GIT_OPTIONS or worker.NUMBERED.fullmatch(word.text) or GIT_MORE.fullmatch(word.text)
                 for word in options):
        raise Unclear
    after = [_ae(IN), *map(_its, elsewhere)] if elsewhere else []
    # What it's given is mostly the name of a commit or a branch.
    read = [word.text for word in others if word.text[:1] in ("/", "~") or ".." in word.text.split("/")]
    if elsewhere:  # from there on, and that's outside anyway if it is
        read = [f"{elsewhere[0].text}/{one}" if one.startswith("..") else one for one in read]
    if does == "grep":
        pattern, others = others[:1], others[1:]
        read = [one for one in read if one != (pattern[0].text if pattern else "")]
        return [_ae(SEARCHES), *(_them(others) or [_ae(HERE)]), *([_ae(FOR), *_them(pattern)] if pattern else []), *after], [
            *_texts(elsewhere), *read]
    return [_ae(BY.get(does, GIT[does]) if others else GIT[does]), *_them(others), *after], [*_texts(elsewhere), *read]


def _texts(words: Sequence[Word]) -> list[str]:
    return [word.text for word in words]


def _climbs_after_glob(word: Word) -> bool:
    found = GLOB.search(word.text)
    return bool(found and not word.quoted and ".." in word.text[found.start():].split("/"))


def _before_globs(word: str) -> str:
    """The folder in which `*` and `?` begin, or all of it."""
    found = GLOB.search(word)
    if not found:
        return word or "."
    before = word[:found.start()]
    return before[: max(before.rfind("/"), before.rfind("\\")) + 1] or "."


def _look_like_places(text: str) -> Iterator[str]:
    return (one for one in PLACE.findall(text) if not one.startswith("/dev/null"))
