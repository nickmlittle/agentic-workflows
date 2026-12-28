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

    def followed(self, at: str) -> Sequence[str]:
        """Those that git follows there, so that it shows what changed in them."""

    def goes_to(self, at: str, word: str) -> str:
        """Where `cd` goes from there. Nothing if that's not sure."""


class Shown(NamedTuple):
    names: Sequence[str] = ()
    plainly: bool = False  # it names one by its whole name, and does nothing else than show it
    sure: bool = True


# These show names, and never what's in a file.
LISTS = frozenset("ls dir pwd echo printf basename dirname true which whoami get-childitem gci get-location".split())
# These read no file that they aren't given by name, and go through no folder.
READS = frozenset(
    "cat head tail wc file du stat date tree sort uniq cut tr nl tac rev strings base64 xxd hexdump od comm cmp column "
    "fold fmt less more cksum shasum md5 realpath readlink sed gh ae "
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
NOT_ONLY_FOLLOWED = re.compile(r"--no-i|--unt|--no-e|--ope|-O")  # `git grep` can also go through all files
SEPARATORS = re.compile(r"[=@:,]")
PIECES = re.compile(r"[\s;|&<>()'\"`=@:,$]+")
ODD = re.compile(r"^[~](?!/|$)|~\d")  # another's home, or a short name on Windows, such as SECRET~1
MOST_WORDS = 200
LONGEST_NAME = 1_000


class _Unsure(Exception):
    pass


def command(text: str, at: str, files: Files, powershell: bool = False) -> Shown:
    if not files.every():
        return Shown()
    parts = plainly._parts(text) if len(text) <= plainly.LONGEST_LINE else None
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


def _through(parts: Sequence[tuple[str, list[Word]]], at: str, files: Files, powershell: bool) -> Shown:
    could: list[str] = []
    named: list[str] = []
    ats = [at]  # a `cd` may have been done or not, so all of these count
    for number, (joined, words) in enumerate(parts):
        program, rest = words[0].text, words[1:]
        if powershell or program.lower() in ("get-content", "select-string", "get-childitem"):
            program = program.lower()
        if program != "git" and any(not word.quoted and _is_odd(word.text) for word in rest):
            raise _Unsure
        if program == "cd":
            there = [files.goes_to(one, rest[0].text) for one in ats] if len(rest) == 1 and not GLOB.search(rest[0].text) else []
            if not any(there):
                raise _Unsure
            ats = _once([*ats, *filter(None, there)])
            continue
        if powershell and joined == "|" and program in ("cat", "gc", "get-content", "type", "sls", "select-string"):
            raise _Unsure  # it reads the files whose names it's given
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
    if program == "diff":  # of two folders it compares what's in them
        return _named(rest, at, files, folders=True)
    if program not in READS:
        raise _Unsure
    line = " ".join(word.text for word in rest)
    if program in LOOKS and not LOOKS[program].match(line):
        raise _Unsure
    if program == "sed" and not (len(rest) > 1 and rest[0].text == "-n" and plainly.SOME_LINES.fullmatch(rest[1].text)):
        raise _Unsure
    return _named(rest, at, files)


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
    options = [word.text for word in rest if word.text.startswith("-") and len(word.text) > 1]
    try:
        others, given = plainly._options(program, rest, plainly.GREP_VALUED.get(program, "ABCmefdD"), plainly.GREP_LONG)
    except plainly.Unclear:
        # Any of them can be a file or a folder, and it may follow links.
        named, exactly = _named([word for word in rest if not WRITES_WHERE.match(word.text)], at, files)
        deep = any(_goes_deep(program, one) for one in options)
        return (named, True) if exactly else ([*named, *(files.every() if deep else ())], False)
    if not given.get("e") and not given.get("f") and "--files" not in options:
        others = others[1:]  # what it looks for
    named, exactly = _named([*others, *given.get("f", ())], at, files)
    if exactly:
        return named, True
    deep = any(_goes_deep(program, one) for one in options) or program in ("rg", "ag") or bool(given.get("d"))
    if not deep or "--files" in options:
        return named, False
    there = [word for word in others if GLOB.search(word.text) or files.is_there(at, word.text)]
    if not there:  # it goes through the folder that it's in, but for `rg` in a pipe
        return (named if piped and program in ("rg", "ag") else [*named, *files.below(at, ".")]), False
    return [*named, *(one for word in there for one in files.below(at, word.text))], False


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
    if does in COMMITTED:
        shows_more = does == "status" and any(re.fullmatch(r"-[a-z]*v[a-z]*|--v.*", one) for one in options)
        # `:server.pem` is what's been added and not committed yet.
        shows_more = shows_more or does in ("show", "cat-file") and any(word.text.startswith(":") for word in left)
        shows_more = shows_more or does == "cat-file" and any(one.startswith("--batch") for one in options)
        return (files.followed(at) if shows_more else ()), False
    if does == "grep":
        if any(NOT_ONLY_FOLLOWED.match(one) for one in options):
            return files.every(), False
        return files.followed(at), False
    if does == "blame":
        return _named([word for word in left if word.text.startswith("-")], at, files)[0] or files.followed(at), False
    if does == "diff":
        apart = "--no-index" in options or any(_leads_out(word.text) for word in left)  # git then compares any two files
        if apart:
            named, exactly = _named(left, at, files, folders=True)
            return (named, True) if exactly else ([*named, *files.followed(at)], False)
        return files.followed(at), False
    raise _Unsure


def _leads_out(word: str) -> bool:
    return word.startswith(("/", "~", "../")) or word == ".." or "/../" in word or bool(re.match(r"[A-Za-z]:", word))


def _once(names: Sequence[str]) -> list[str]:
    return list(dict.fromkeys(names))
