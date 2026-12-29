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
MOST_NAMES, MOST_LINES, MOST_FOLDERS = 4, 12, 8
MOST_GLOBS = 10  # words with `*` or `?` in one line, as ae looks for what each stands for
LONGEST_LINE = 4_000  # letters. A longer one isn't taken apart, as that takes time and nobody would read it

SHOWS, PART, COUNTS, LISTS, FINDS = (
    "Shows what's in", "Shows part of", "Counts what's in", "Lists what's in", "Looks for files in")
GOES, HERE, SEARCHES, FOR, IN, MORE = "Goes to", "this folder", "Searches", "for", "in", "and more"
SAYS, WHERE = "Writes some words on the screen", "Shows which folder it's in"
UNKNOWN = "Runs something that ae doesn't know:"
UNCLEAR = "ae can't take this line apart, so go by the command itself"
CUT = "And more, which isn't shown here"
GIT_ELSEWHERE = "git can also run what the settings in that other folder name"
SOMEWHERE = "ae can't tell where that is"
GIT = {
    "status": "Shows what isn't committed", "log": "Lists commits", "shortlog": "Counts commits",
    "show": "Shows as git has it:", "diff": "Shows what changed", "blame": "Shows who wrote each line of",
    "ls-files": "Lists the files that git has", "rev-parse": "Looks up in git:", "merge-base": "Looks up in git:",
    "rev-list": "Lists commits", "grep": SEARCHES, "branch": "Lists the branches", "worktree": "Lists the worktrees",
}
BY = {"log": "Lists commits, by", "diff": "Shows what changed, by", "rev-list": "Lists commits, by",
      "status": "Shows what isn't committed, by", "ls-files": "Lists the files that git has, by"}
WORDS = frozenset((SHOWS, PART, COUNTS, LISTS, FINDS, GOES, HERE, SEARCHES, FOR, IN, MORE, SAYS, WHERE, UNKNOWN, UNCLEAR,
                   CUT, GIT_ELSEWHERE, SOMEWHERE, *GIT.values(), *BY.values()))

# One piece of a command, as in `worker.PIECE`: only what bash and PowerShell read the same way. Here a word can
# also have `*` or `?` in it, and end in something quoted if it's an option, such as --format='%h %s'.
PIECE = re.compile(r"""
    (?P<space>[ \t]+)
    | (?P<ends>&&|\|\||[;|\n])
    | (?P<nothing>2>(?:&1|/dev/null))(?=[ \t\n;|]|$)
    | (?P<option>--[a-z-]+=(?:t?format:)?)?(?P<quoted>"[^"']*(?:'[^"']*)*"|'[^"']*')(?=[ \t\n;|&]|$)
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
NAMES_ONLY = ("ls", "find")  # these show what files are called, and nothing of what's in them
SHORT = re.compile(r"-[A-Za-z]+\d*|-\d+")
NUMBER = re.compile(r"[+-]?\d+[A-Za-z]?")
ODD_WORD = re.compile(r"=|(?:.*/)?\.{1,2}[*?]")  # to zsh it's a program's own file, and to bash the folder above too
FOLLOWS = {"ls": "L", "rg": "L", "grep": "RS", "egrep": "RS", "fgrep": "RS"}  # these go wherever a link in a folder leads
ELSEWHERE = re.compile(r"[/\\~]|[A-Za-z]:")  # how a place begins that isn't from here on, also on Windows
DRIVE = re.compile(r"\w{2,}:")  # what PowerShell has besides folders, such as `env:`
GREP_VALUED = {"rg": "ABCmefgtTdEjMr"}
GREP_LONG = frozenset(
    "--color --context --after-context --before-context --max-count --include --exclude --exclude-dir --glob --iglob --type "
    "--hidden --files --files-with-matches --count --ignore-case --line-number --recursive --no-heading --word-regexp "
    "--fixed-strings --extended-regexp --no-ignore --no-messages".split())
# With `=`, or some take the next word for it and others don't.
GREP_LONG_VALUED = frozenset("--color --context --after-context --before-context --max-count --include --exclude --exclude-dir".split())
RG_VALUED = frozenset("--glob --iglob --type".split())
FIND_OPTIONS = frozenset(
    "-name -iname -path -ipath -not -type -maxdepth -mindepth -mtime -mmin -newer -size -o -a -prune -print -empty".split())
FIND_ALONE = frozenset("-not -o -a -prune -print -empty".split())
GIT_MORE = re.compile(r"--(?:format|pretty|date|since|until|after|before|author|grep|abbrev|stat)=.*", re.DOTALL)
GIT_OPTIONS = worker.GIT_OPTIONS | {"--left-right", "--count", "--no-walk", "--no-stat", "--no-patch", "--tags", "--branches"}
BRANCH_OPTIONS = frozenset("-a -v -vv -r -av -avv --all --list --show-current --merged --no-merged".split())
SOME_LINES = re.compile(r"\d+(?:,\d+)?p")


class Found(NamedTuple):
    folders: Sequence[str] = ()
    sure: bool = True  # that these are all


class Places(Protocol):
    """Where things really are, wherever a link leads. `at` is the folder that a command is in."""

    def goes_to(self, at: str, word: str) -> str:
        """Where `cd` goes from there. Nothing if there's no such folder, or if a link makes that doubtful."""

    def outside(self, at: str, word: str) -> Found:
        """The folders outside the project that this is in, with whatever `*` and `?` stand for in it."""


class Word(NamedTuple):
    text: str
    quoted: bool = False


class Read(NamedTuple):
    """One place that a command, or an agent's own tool, looks in."""

    program: str
    at: str  # the folder it's in by then
    word: str


class Unclear(Exception):
    """It isn't surely one that only looks."""


def command(text: str, folder: str, places: Places, reads: list[Read] | None = None) -> Row:
    """`looks` is whether it surely only looks, as it's written. `outside` are the folders that it names.

    `reads` gets each place that it looks in. Only if `looks`, that's surely all of them.
    """
    outside: list[str] = []
    reads = [] if reads is None else reads

    def names(at: str, *words: str) -> bool:
        """Notes what's outside of these. Whether that's surely all."""
        sure = True
        for word in words:
            found = places.outside(at, word)
            outside.extend(one for one in found.folders if one not in outside)
            sure = sure and found.sure
        return sure

    parts = _parts(text) if len(text) <= LONGEST_LINE and len([one for one in text.split() if GLOB.search(one)]) <= MOST_GLOBS else None
    if parts is None or not _surely_goes([(joined, words[0].text) for joined, words in parts]):
        names(folder, *map(before_globs, _look_like_places(text[:LONGEST_LINE])))
        reads += [Read("", folder, one) for one in _look_like_places(text[:LONGEST_LINE])]
        return _told([[_ae(UNCLEAR)]], outside, False)
    lines: list[Line] = []
    at, looks, said = folder, bool(parts), False
    for joined, words in parts:
        more: Line = []
        try:
            if words[0].text == "cd":
                there = places.goes_to(at, words[1].text) if len(words) == 2 and words[1].text[:1] not in ("-", "") else ""
                if not there or GLOB.search(words[1].text) or not names(there, "."):
                    # Whatever comes after it is somewhere that ae doesn't know.
                    names(folder, *map(before_globs, _look_like_places(text)))
                    return _told([[_ae(UNCLEAR)]], outside, False)
                at, line = there, [_ae(GOES), _its(words[1])]
            else:
                if any(ODD_WORD.match(word.text) and not word.quoted for word in words):
                    raise Unclear
                line, read = _look(words, joined == "|")
                said = said or not line
                reads += [Read(words[0].text, at, one) for one in read]
                if not names(at, *read):
                    raise Unclear
                if words[0].text == "git" and any(places.outside(at, one).folders for one in (".", *_git_folders(words))):
                    looks, more = False, [_ae(GIT_ELSEWHERE)]
        except Unclear:
            whole = " ".join(word.text for word in words)
            names(at, *map(before_globs, _look_like_places(whole)))
            reads += [Read("", at, one) for one in _look_like_places(whole)]
            shown = whole if whole in text else words[0].text
            looks, line = False, [_ae(UNKNOWN), _its(Word(shown))]
        lines += [one for one in (line, more) if one and one not in lines]
    if said and not lines:
        lines.append([_ae(SAYS)])
    return _told(lines, outside, looks)


def reads_what_it_is_handed(text: str) -> bool:
    """Whether PowerShell takes what comes through a pipe for files to look in: `ls keys | cat` shows what's in them."""
    listed = False
    for joined, words in _parts(text) or ():
        listed = listed and joined == "|"
        if joined == "|" and (words[0].text == "ls" or words[0].text == "cat" and listed):
            return True
        listed = listed or words[0].text == "ls"
    return False


def reading(path: str, folder: str, places: Places) -> Row:
    """With the agent's own tool for that."""
    return _told([], places.outside(folder, path).folders, True)


def searching(pattern: str, where: str, folder: str, places: Places) -> Row:
    lines: list[Line] = []
    if (where + pattern).isprintable():
        lines.append([_ae(SEARCHES), _its(Word(where)) if where else _ae(HERE), _ae(FOR), _its(Word(pattern))])
    if "{" in where or "[" in where or _climbs_after_glob(Word(where)):
        return _told([*lines, [_ae(SOMEWHERE)]], [], True)
    return _told(lines, places.outside(folder, before_globs(where)).folders if where else [], True)


def _surely_goes(parts: Sequence[tuple[str, str]]) -> bool:
    """Whether each `cd` in it surely was done before what comes after it runs. `parts` has what joins each, and its program.

    After a `;` the rest also runs if the `cd` failed or was skipped, and then it's somewhere else.
    """
    first = next((at for at, (_, program) in enumerate(parts) if program == "cd"), None)
    if first is None:
        return True
    if any(joined not in ("&&", "|") for joined, _ in parts[first + 1:]) or any(joined == "||" for joined, _ in parts):
        return False
    return not any(  # in a pipe it's only for itself
        program == "cd" and "|" in (joined, parts[at + 1][0] if at + 1 < len(parts) else "")
        for at, (joined, program) in enumerate(parts))


def _told(lines: list[Line], outside: Sequence[str], looks: bool) -> Row:
    if len(lines) > MOST_LINES:
        lines = [*lines[:MOST_LINES], [_ae(CUT)]]
    # One that's inside another here needs no name of its own.
    outside = [one for one in outside if not any(
        one != other and one.startswith((f"{other.rstrip('/')}/", f"{other}\\")) for other in outside)]
    return {"does": lines, "outside": outside[:MOST_FOLDERS], "more": len(outside) > MOST_FOLDERS, "looks": looks}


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
        if found["ends"] in ("|", "&&", "||") and parts[-1][0] == "\n" and not parts[-1][1]:
            return None  # PowerShell 7 goes on with the line before, and others don't take it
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
        if any(not word.quoted and (GLOB.search(word.text) or word.text.startswith("~")) for word in rest):
            raise Unclear  # it lists what's there
        return [], []
    if program == "pwd" and not rest:
        return [_ae(WHERE)], []
    if program in PLAIN or program in PAGES:
        others, _ = _options(program, rest, "nc" if program in PAGES else "")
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


def _options(program: str, words: Sequence[Word], valued: str, long: frozenset[str] = frozenset()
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
            if name in GREP_LONG_VALUED and not has:
                raise Unclear
            if name in RG_VALUED and not has and left:
                if program != "rg":
                    raise Unclear
                left.pop(0)
        elif text.startswith("-") and len(text) > 1:
            if not SHORT.fullmatch(text):
                raise Unclear
            takes = next((at for at, letter in enumerate(text) if letter in valued and at), 0)
            if set(text[: takes or len(text)]) & set(FOLLOWS.get(program, "")):
                raise Unclear
            if takes:
                value = left[:1] if takes + 1 == len(text) else [Word(text[takes + 1:])]
                if takes + 1 == len(text):
                    del left[:1]
                # Some don't take an option for one once a file was named, and then this is a file.
                counts = text[takes] in "ncmABC"
                if text[takes] not in "ef" and program != "rg" and not all(
                        NUMBER.fullmatch(one.text) if counts else one.text.isalpha() for one in value):
                    raise Unclear
                given.setdefault(text[takes], []).extend(value)
        else:
            others.append(word)
    return others, given


def _search(program: str, rest: Sequence[Word], piped: bool) -> tuple[Line, list[str]]:
    valued = GREP_VALUED.get(program, "ABCmefdD")
    others, given = _options(program, rest, valued, GREP_LONG)
    lists = program == "rg" and any(word.text == "--files" for word in rest)
    patterns = [*given.get("e", ())]
    if not patterns and not given.get("f") and not lists:
        patterns, others = others[:1], others[1:]
    if any(GLOB.search(word.text) and not word.quoted for word in patterns):
        raise Unclear  # it becomes the names of files, and only the first is what's looked for
    read = _texts([*others, *given.get("f", ())])
    if piped and not others:
        return [], read
    read += [] if others else ["."]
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
    return [_ae(FINDS), *(_them(folders) or [_ae(HERE)])], [*(_texts(folders) or ["."]), *read]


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
    # But `diff` compares two files as they are, if one of them is outside.
    read = [word.text for word in others if ELSEWHERE.match(word.text) or ".." in re.split(r"[/\\]", word.text)
            or does == "diff" and ":" not in word.text and not GLOB.search(word.text)]
    if elsewhere:  # from there on, and that's outside anyway if it is
        read = [one if ELSEWHERE.match(one) else f"{elsewhere[0].text}/{one}" for one in read]
    if does == "grep":
        pattern, others = others[:1], others[1:]
        read = [one for one in read if one != (pattern[0].text if pattern else "")]
        return [_ae(SEARCHES), *(_them(others) or [_ae(HERE)]), *([_ae(FOR), *_them(pattern)] if pattern else []), *after], [
            *_texts(elsewhere), *read]
    return [_ae(BY.get(does, GIT[does]) if others else GIT[does]), *_them(others), *after], [*_texts(elsewhere), *read]


def _git_folders(words: Sequence[Word]) -> list[str]:
    return [after.text for word, after in zip(words, words[1:]) if word.text == "-C"]


def _texts(words: Sequence[Word]) -> list[str]:
    """Places, as a shell takes them. Raises `Unclear` if shells differ on one."""
    for word in words:
        globs = GLOB.findall(word.text)
        if word.quoted and (globs or word.text[:1] == "~") or "**" in word.text or DRIVE.match(word.text) or _climbs_after_glob(word):
            raise Unclear
        if sum(bool(GLOB.search(part)) for part in word.text.split("/")) > 2:
            raise Unclear  # it takes too long to look for all of those
    return [word.text for word in words]


def _climbs_after_glob(word: Word) -> bool:
    found = GLOB.search(word.text)
    return bool(found and not word.quoted and ".." in word.text[found.start():].split("/"))


def before_globs(word: str) -> str:
    """For what isn't a shell's: the folder in which `*` and `?` begin, or all of it."""
    found = GLOB.search(word)
    if not found:
        return word or "."
    before = word[:found.start()]
    return before[: max(before.rfind("/"), before.rfind("\\")) + 1] or "."


def _look_like_places(text: str) -> Iterator[str]:
    """After a `cd`, nobody knows from where a `..` goes."""
    known = re.search(r"\bcd\s+\S*|$", text).end()
    for found in PLACE.finditer(text):
        if not found[0].startswith("/dev/null") and (found.start() < known or not found[0].startswith("..")):
            yield found[0]
