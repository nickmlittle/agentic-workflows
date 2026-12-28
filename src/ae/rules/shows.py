"""Which of the files that are shut to a lead a command could show.

`plainly` says what a command does and may say too little. This is what a question hangs on, so whatever it isn't sure
of could show them all. It only knows what reads the files that it's given by name, and what goes through whole folders.
It goes by how a command is written: what a script does as it runs, it can't see.
"""

from __future__ import annotations

import re
from typing import NamedTuple, Protocol, Sequence

from ae.rules import plainly
from ae.rules.plainly import GLOB, Word


class Files(Protocol):
    """Where the shut ones are. `at` is the folder that a command is in."""

    def every(self) -> Sequence[str]: ...

    def named(self, at: str, word: str) -> Sequence[str]:
        """Those that this word stands for, also with `*` or `?`, by another name of the same file or by a link."""

    def below(self, at: str, word: str) -> Sequence[str]:
        """Those in this folder, if it's one, or in those that `*` stands for."""

    def is_there(self, at: str, word: str) -> bool: ...

    def is_folder(self, at: str, word: str) -> bool: ...

    def has_git(self, at: str) -> bool:
        """Whether it's in a project of git. Outside of one, git compares and searches any files."""

    def is_content(self, at: str, word: str) -> bool:
        """Whether git takes this for a file's content, by its id. That can be there without a commit."""

    def followed(self, at: str) -> Sequence[str]:
        """Those that git follows there, so that it shows what changed in them."""

    def goes_to(self, at: str, word: str) -> str:
        """Where `cd` goes from there. Nothing if that's not sure."""


class Shown(NamedTuple):
    names: Sequence[str] = ()
    plainly: bool = False  # it names one by its whole name, and does nothing else than show it
    sure: bool = True


# These show names, and never what's in a file.
LISTS = frozenset("ls dir pwd echo printf basename dirname true test which whoami stat get-childitem gci get-location".split())
# These too, but for an option that takes the names of files from a file.
COUNTS = {"wc": re.compile(r"--f"), "du": re.compile(r"--f"), "file": re.compile(r"-[A-Za-z]*[fm]|--[fm]")}
FROM_A_LIST = re.compile(r"--f(?!ie)")  # of `sort`, `wc` and `du`: it goes through the files that are named in there
AFTER_XARGS = frozenset("ls stat wc basename dirname".split())
GIVES_NAMES = frozenset(("find", "ls", "git", *plainly.SEARCHERS))  # before `xargs`
# These read no file that they aren't given by name, and go through no folder.
READS = frozenset(
    "cat head tail wc file du date tree sort uniq cut tr nl tac rev strings base64 xxd hexdump od comm cmp column "
    "fold fmt less more cksum shasum md5 realpath readlink gh ae "
    "get-content gc type select-string sls select-object sort-object measure-object".split())
SEARCHES = frozenset(("ag", *plainly.SEARCHERS))
LOOKS = {"gh": re.compile(r"(pr|issue|run|release|repo|workflow|label) (list|view|status|diff|checks)"),
         "ae": re.compile(r"(list|ticket (list|show))\b")}
RUNS = ("-exec", "-ok", "-fprint", "-fls", "-delete", "-files0")  # what `find` does besides finding
WRITES_WHERE = re.compile(r"--(?:exclude|include|glob|iglob|color)\b|-g")  # what comes with it is a pattern, and no file
# Of git, what shows only names or what was committed. That can be read from git anyway.
COMMITTED = frozenset(
    "status log show branch rev-parse rev-list shortlog merge-base ls-files ls-tree cat-file describe remote tag worktree "
    "for-each-ref reflog show-ref name-rev count-objects stash whatchanged cherry fetch".split())
# With these, `git grep` and `git diff` also go through other files. git takes the beginning of an option for all of it.
NOT_ONLY_FOLLOWED = {"grep": re.compile(r"--no-i|--u|--no-e|--op|-O|--recurse-"), "diff": re.compile(r"--sub")}
PUT_ASIDE = re.compile(r"stash.*\^3")  # files that git didn't have
LOOKS_UP = frozenset("--get --get-all --get-regexp -l --list get list".split())  # of `git config`
SED_LINES = re.compile(r"(?:(?:\d+|\$)(?:,(?:\d+|\$))?[pdq](?:;(?!$)|$))+")
SED_PUTS = re.compile(r"s([/|,#])(?:(?!\1)[^\\\n]|\\[^\n])*\1(?:(?!\1)[^\\\n]|\\[^\n])*\1[gpiI\d]*")  # `e` runs it, and `w` writes
JQ_PLAIN = re.compile(r"-[rcnsejaSCMR]+|--(?:raw-output|compact-output|null-input|slurp|exit-status|sort-keys|tab|raw-input|join-output)")
JQ_TAKES = {"--arg": 2, "--argjson": 2, "--indent": 1}
JQ_READS = re.compile(r"\b(?:import|include|modulemeta)\b")
# Before `--files` these surely take nothing, so that it's an option too.
RG_ALONE = frozenset("--hidden --no-ignore -u -uu -uuu -l -.".split())
RG_FOLLOWS = re.compile(r"-[A-Za-z]*[RSL]|--fo|--der|--di")
SEPARATORS = re.compile(r"[=@:,]")
PIECES = re.compile(r"[\s;|&<>()'\"`=@:,$]+")
# Another's home, a short name on Windows such as SECRET~1, all but some files in zsh, or what the last command left.
ODD = re.compile(r"^[~](?!/|$)|~\d|[*?].*~|\$\?")
# One piece of a line for bash and zsh. `plainly.PIECE` is only what PowerShell reads the same way too.
PIECE = re.compile(r"""
    (?P<space>[ \t]+)
    | (?P<ends>&&|\|\||[;|\n])
    | (?P<nothing>2>(?:&1|/dev/null))(?=[ \t\n;|]|$)
    | (?P<note>\#[^\n]*)
    | (?P<quoted>'[^']*'|"(?:[^"`$\\]|\\(?![$`"\\\n]))*")
    | (?P<word>(?:[\w@%+=:./~*?^,-]|\$\?|(?<=@)\{\d+\})+)
""", re.VERBOSE)
MOST_WORDS = 200
LONGEST_NAME = 1_000


class _Unsure(Exception):
    pass


def command(text: str, at: str, files: Files, powershell: bool = False) -> Shown:
    if not files.every():
        return Shown()
    parts = (plainly._parts if powershell else _parts)(text) if len(text) <= plainly.LONGEST_LINE else None
    try:
        if parts is None or sum(len(words) for _, words in parts) > MOST_WORDS or (
                sum(bool(GLOB.search(word.text)) for _, words in parts for word in words) > plainly.MOST_GLOBS):
            raise _Unsure
        return _through(parts, at, files, powershell)
    except _Unsure:
        # What's written there comes first, as a question can't name very many.
        written = [one for word in PIECES.split(text[:plainly.LONGEST_LINE])[:MOST_WORDS] if word and not GLOB.search(word)
                   for one in files.named(at, word)]
        return Shown(_once([*written, *files.every()]), sure=False)


def _parts(text: str) -> list[tuple[str, list[Word]]] | None:
    """As `plainly._parts`, for bash and zsh alone, so more of what's in quotes is clear."""
    if not all(letter.isprintable() or letter in "\n\t" for letter in text):
        return None
    parts: list[tuple[str, list[Word]]] = [("", [])]
    pieces: list[Word] = []  # of the word that it's in
    at = 0

    def ends() -> None:
        if pieces:
            parts[-1][1].append(Word("".join(one.text for one in pieces), any(one.quoted for one in pieces)))
            pieces.clear()

    while at < len(text):
        found = PIECE.match(text, at)
        if not found or pieces and (found["nothing"] or found["note"]):
            return None
        if found["space"] or found["ends"]:
            ends()
        if found["ends"]:
            parts.append((found["ends"], []))
        elif found["quoted"]:
            pieces.append(Word(found["quoted"][1:-1], True))
        elif found["word"]:
            pieces.append(Word(found["word"]))
        if len(pieces) > 1 and any(not one.quoted and (GLOB.search(one.text) or "~" in one.text or _is_odd(one.text)) for one in pieces):
            return None  # only a part of it stands for something else
        at = found.end()
    ends()
    parts = [(joined, words) for joined, words in parts if words]
    return None if any(not words[0].text or words[0].quoted for _, words in parts) else parts


def _through(parts: Sequence[tuple[str, list[Word]]], at: str, files: Files, powershell: bool) -> Shown:
    could: list[str] = []
    named: list[str] = []
    ats = [at]  # a `cd` may have been done or not, so all of these count
    for number, (joined, words) in enumerate(parts):
        program, rest = words[0].text, words[1:]
        if powershell or program.lower() in ("get-content", "select-string", "get-childitem"):
            program = program.lower()
        if program not in ("git", "echo") and any(not word.quoted and _is_odd(word.text) for word in rest):
            raise _Unsure
        if program == "cd":
            there = [files.goes_to(one, rest[0].text) for one in ats] if len(rest) == 1 and not GLOB.search(rest[0].text) else []
            if not any(there):
                raise _Unsure
            ats = _once([*ats, *filter(None, there)])
            continue
        if powershell and joined == "|" and program in ("cat", "gc", "get-content", "type", "sls", "select-string"):
            raise _Unsure  # it reads the files whose names it's given
        if program == "xargs":  # what it runs gets names that can't be seen here
            before = parts[number - 1][1][0].text if joined == "|" and number else ""
            runs = rest[1:] if rest and rest[0].text == "-0" else rest
            if before not in GIVES_NAMES or not runs or runs[0].text not in AFTER_XARGS:
                raise _Unsure
            program, rest = runs[0].text, runs[1:]
        for one in ats:
            shown, does = _shows(program, rest, one, files, joined == "|")
            (named if does else could).extend(shown)
    if named:
        return Shown(_once(named), plainly=True)
    return Shown(_once(could))


def _is_odd(text: str) -> bool:
    return bool("**" in text or "^" in text or ODD.search(text) or plainly.ODD_WORD.match(text)) or len(text) > LONGEST_NAME


def _shows(program: str, rest: Sequence[Word], at: str, files: Files, piped: bool) -> tuple[Sequence[str], bool]:
    """Those that this part could show, and whether it names them by their whole names."""
    if program in LISTS or program == "find" and not any(word.text.startswith(RUNS) for word in rest):
        return (), False
    if program == "git":
        return _git(rest, at, files)
    if program in SEARCHES:
        return _search(program, rest, at, files, piped)
    if program in COUNTS and not any(COUNTS[program].match(word.text) for word in rest):
        return (), False
    if program == "sed":
        return _named(_sed(rest), at, files)
    if program == "jq":
        return _named(_jq(rest), at, files)
    if program == "diff":  # of two folders it compares what's in them, and goes wherever a link in there leads
        named, exactly = _named(rest, at, files, folders=True)
        whole = not exactly and any(GLOB.search(word.text) or files.is_folder(at, word.text) for word in rest)
        return [*named, *(files.every() if whole else ())], exactly
    if program not in READS:
        raise _Unsure
    line = " ".join(word.text for word in rest)
    if program in LOOKS and not LOOKS[program].match(line):
        raise _Unsure
    named, exactly = _named(rest, at, files)
    # `file` prints what it can't use of a file, or of all in a folder, that says what to look for.
    if not exactly and (program == "file" or program in ("sort", "wc", "du") and any(FROM_A_LIST.match(word.text) for word in rest)):
        raise _Unsure
    return named, exactly


def _sed(rest: Sequence[Word]) -> list[Word]:
    """The files that it's given, if it surely does no more than show some of their lines."""
    left, scripts = list(rest), []
    while left and left[0].text in ("-n", "-E", "-r", "-nE", "-En", "-e"):
        if left.pop(0).text == "-e":
            scripts += left[:1] or [Word("")]
            del left[:1]
    if not scripts:
        scripts, left = left[:1] or [Word("")], left[1:]
    if any(not SED_LINES.fullmatch(one.text) and not SED_PUTS.fullmatch(one.text) for one in scripts) or (
            any(word.text.startswith("-") and word.text != "-" for word in left)):
        raise _Unsure
    return left


def _jq(rest: Sequence[Word]) -> list[Word]:
    """The files that it's given. What it looks for in them can look like a file too, such as `.env`."""
    left, others, read = list(rest), [], []
    while left:
        word = left.pop(0)
        if word.text in ("--slurpfile", "--rawfile"):
            read += left[1:2]
            del left[:2]
        elif word.text in JQ_TAKES:
            del left[: JQ_TAKES[word.text]]
        elif not word.text.startswith("-"):
            others.append(word)
        elif not JQ_PLAIN.fullmatch(word.text):
            raise _Unsure
    if not others or GLOB.search(others[0].text) and not others[0].quoted or JQ_READS.search(others[0].text):
        raise _Unsure
    return [*read, *others[1:]]


def _named(words: Sequence[Word], at: str, files: Files, folders: bool = False) -> tuple[Sequence[str], bool]:
    exactly, could = [], []
    for word in words:
        for one in _names_in(word.text):
            (could if GLOB.search(one) else exactly).extend(files.named(at, one))
        if folders:
            could += files.below(at, word.text)
    return (exactly, True) if exactly else (could, False)


def _names_in(word: str) -> list[str]:
    """What could be a file in it, such as in `-f.env`, `--file=.env`, `body=@.env` and `a,.env`."""
    found = [word, *filter(None, SEPARATORS.split(word)), *(word[one.end():] for one in SEPARATORS.finditer(word))]
    if word.startswith("-") and not word.startswith("--"):
        found += [word[at:] for at in range(2, min(len(word), 12))]
    return _once(found)


def _search(program: str, rest: Sequence[Word], at: str, files: Files, piped: bool) -> tuple[Sequence[str], bool]:
    ends = next((number for number, word in enumerate(rest) if word.text == "--"), len(rest))
    options = [word.text for word in rest[:ends] if word.text.startswith("-") and len(word.text) > 1]
    try:
        others, given = plainly._options(program, rest, plainly.GREP_VALUED.get(program, "ABCmefdD"), plainly.GREP_LONG)
    except plainly.Unclear:
        # Any of them can be a file or a folder, and it may follow links.
        named, exactly = _named([word for word in rest if not WRITES_WHERE.match(word.text)], at, files)
        return (named, True) if exactly else ([*named, *_somewhere(program, rest, options, at, files)], False)
    lists = program == "rg" and _lists(rest[:ends])
    if not given.get("e") and not given.get("f") and not lists:
        others = others[1:]  # what it looks for
    named, exactly = _named([*others, *given.get("f", ())], at, files)
    if exactly or lists:
        return named, exactly
    there = [word for word in others if _is_there(word, at, files)]
    if there:  # also without `-r`, as Claude Code can have a `grep` of its own that needs none
        return [*named, *(one for word in there for one in files.below(at, word.text))], False
    deep = program not in ("rg", "ag") and (any(_goes_deep(program, one) for one in options) or bool(given.get("d")))
    # It goes through the folder that it's in, but for what only gets something from a pipe.
    return (named if piped and not deep or others else [*named, *files.below(at, ".")]), False


def _is_there(word: Word, at: str, files: Files) -> bool:
    return bool(GLOB.search(word.text)) or files.is_there(at, word.text)


def _lists(words: Sequence[Word]) -> bool:
    """Whether `--files` is surely an option there, and not what comes with the one before it."""
    return any(word.text == "--files" and (not number or not words[number - 1].text.startswith("-") or words[number - 1].text in RG_ALONE)
               for number, word in enumerate(words))


def _somewhere(program: str, rest: Sequence[Word], options: Sequence[str], at: str, files: Files) -> Sequence[str]:
    """With an option that ae doesn't know. What comes after one may belong to it, and the first of the others is what it
    looks for. So only if there's a place after that, it surely doesn't go through the folder that it's in."""
    there = [word for word in rest if not word.text.startswith("-") and _is_there(word, at, files)]
    others = [word for number, word in enumerate(rest) if not word.text.startswith("-") and (
        not number or not rest[number - 1].text.startswith("-"))]
    if any(RG_FOLLOWS.match(one) for one in options) or not any(word in there for word in others[1:]):
        return files.every()
    return [one for word in there for one in files.below(at, word.text)]


def _goes_deep(program: str, option: str) -> bool:
    if program in ("rg", "ag"):
        return True
    return option.startswith(("--r", "--de", "--di")) or not option.startswith("--") and bool(set("rRd") & set(option))


def _git(rest: Sequence[Word], at: str, files: Files) -> tuple[Sequence[str], bool]:
    left = list(rest)
    while left and left[0].text in ("-C", "--no-pager"):
        if left.pop(0).text == "-C":
            at = files.goes_to(at, left.pop(0).text) if left else ""
            if not at:
                raise _Unsure
    does, options = (left.pop(0).text if left else ""), [word.text for word in left if word.text.startswith("-")]
    if does == "stash" and (left and left[0].text not in ("list", "show") or any(re.match(r"-[a-z]*u|--in|--on", one) for one in options)):
        raise _Unsure  # it can put any file in git, and show it from there
    if does == "fetch" and any(one.startswith("--upl") for one in options) or any(PUT_ASIDE.search(word.text) for word in left):
        raise _Unsure  # the first runs any program
    if does == "tag":  # its words can come from a file
        if any(not word.quoted and _is_odd(word.text) for word in left):
            raise _Unsure
        return _named(left, at, files)
    if does in COMMITTED:
        shows_more = does == "status" and any(re.fullmatch(r"-[a-z]*v[a-z]*|--v.*", one) for one in options)
        # `:server.pem` is what's been added and not committed yet, and it has an id by then.
        shows_more = shows_more or does in ("show", "cat-file") and any(word.text.startswith(":") for word in left)
        shows_more = shows_more or does in ("show", "cat-file") and any(one.startswith(("--b", "--stdi")) for one in options)
        followed = files.followed(at) if shows_more or does in ("show", "cat-file") else ()
        shows_more = shows_more or bool(followed) and any(
            not word.text.startswith("-") and ":" not in word.text and files.is_content(at, word.text) for word in left)
        return (followed if shows_more else ()), False
    apart = does in ("grep", "diff") and not files.has_git(at) or does == "diff" and (
        any(one.startswith("--no-i") for one in options) or any(_leads_out(word.text) for word in left))
    if (apart or does in ("blame", "config")) and any(not word.quoted and _is_odd(word.text) for word in left):
        raise _Unsure
    if does in NOT_ONLY_FOLLOWED and any(NOT_ONLY_FOLLOWED[does].match(one) for one in options):
        named, exactly = _named(left, at, files) if does == "diff" and apart else ((), False)
        return (named, True) if exactly else (files.every(), False)
    if does == "grep":
        return files.every() if apart else files.followed(at), False
    if does == "blame":  # it shows no other file than that
        return _named(left, at, files)
    if does == "config" and any(word.text in LOOKS_UP for word in left):
        return _named(left, at, files)
    if does == "diff":
        if apart:  # git then compares any two files
            named, exactly = _named(left, at, files, folders=True)
            return (named, True) if exactly else ([*named, *files.followed(at)], False)
        return files.followed(at), False
    raise _Unsure


def _leads_out(word: str) -> bool:
    return word.startswith(("/", "~", "../")) or word == ".." or "/../" in word or bool(re.match(r"[A-Za-z]:", word))


def _once(names: Sequence[str]) -> list[str]:
    return list(dict.fromkeys(names))
