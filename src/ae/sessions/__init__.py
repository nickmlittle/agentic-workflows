"""AI tools run by a program, without a terminal: start one, talk to it, and hear what it does.

A tool is one file here, as in `ae.tools`. Any thread may call a session. One reads `events`.
"""

from __future__ import annotations

import re
import threading
import uuid
import weakref
from abc import ABC, abstractmethod
from contextlib import contextmanager
from dataclasses import asdict, dataclass, field
from fnmatch import fnmatchcase
from pathlib import Path
from queue import SimpleQueue
from typing import Any, Callable, ClassVar, Iterable, Iterator, Mapping, Sequence

from ae import process
from ae.errors import AeError
from ae.modules import Found, Module, load
from ae.sessions import program
from ae.settings import ALLOWED, AUTO

NAMES = ("claude", "codex")

STARTS_WITHIN = 60  # seconds, as its own add-ons may be slow to start
ENDS_WITHIN = 20
MOST_OUTPUT = 20_000  # letters of what an action gave back
# What's passed on in a command. On Windows, others would mean something to a .cmd file.
PLAIN = re.compile(r"[\w.:/@\[\]-]+")

# What an action does
RUN, READ, EDIT, SEARCH, WEB, HELPER, OTHER = "run", "read", "edit", "search", "web", "helper", "other"
# What a question is about
PERMISSION, CHOICE = "permission", "choice"
# How a question was closed
YES, NO, ANSWERED, DROPPED = "yes", "no", "answered", "dropped"
# How a turn ended
FINISHED, INTERRUPTED, FAILED, LIMIT, SIGNED_OUT = (
    "finished", "interrupted", "failed", "limit", "signed out"
)


class NotTrusted(AeError):
    """Nobody has said yes to working in this folder."""


class SignedOut(AeError):
    """The tool isn't signed in. ae never does that for the owner."""


class NoSuchSession(AeError):
    """The tool doesn't have this conversation, such as one in which nothing was ever said."""


class Over(AeError):
    """The session has ended, and what it was given now didn't go in. It can be resumed."""


class Closed(AeError):
    """The question was answered already, or isn't asked any more."""


class Pictured(str):
    """What a tool tells the agent, with pictures that it gets to see along with the words. Each is a PNG."""

    pictures: tuple[bytes, ...]

    def __new__(cls, words: str, pictures: Iterable[bytes] = ()) -> Pictured:
        made = super().__new__(cls, words)
        made.pictures = tuple(pictures)
        return made


@dataclass(frozen=True)
class Tool:
    """Something that ae does for the agent, in this program. So the agent needs no key for it."""

    name: str
    about: str  # for the agent: when to use it
    takes: Mapping[str, Any]  # a JSON Schema of what it's given
    # What the agent is told. An `AeError` is told too, as a tool that failed. In a thread of its own.
    does: Callable[[Mapping[str, Any]], str]
    what: str = OTHER  # how `Doing` names it, and which of the things it's given says more
    names: str = ""


@dataclass(frozen=True)
class Sandbox:
    """What the tool's own sandbox holds its commands to, and ae its changes to files.

    Its commands don't ask, and nothing can be asked to get out of it. A tool that has no sandbox on
    this system says so in `no_sandbox`. Then all its commands but those in `Limits.unasked` are asked
    about, or refused if it only reads.
    """

    # Folders and files, and nowhere else. What's named here can't be moved or deleted itself.
    writes: Sequence[Path] = ()
    only_files: Sequence[Path] = ()  # which of those are a file, so it can't make a folder of that and write in there
    keeps: Sequence[Path] = ()  # what stays as it is in there, also if it isn't there yet
    hides: Sequence[Path] = ()  # what it can't read
    hides_named: Sequence[str] = ()  # and files called this, anywhere in `hides_in`. `*` stands for anything
    hides_in: Sequence[Path] = ()
    network: bool = False
    localhost: bool = False  # servers on this laptop, without any network. Not every tool can on every system

    def may_change(self, path: Path) -> bool:
        place = _real(path)
        return any(_is_in(place, _real(one)) for one in self.writes) and not any(
            _is_in(place, _real(one)) for one in self.keeps) and not any(
            _is_in(place.parent, _real(one)) for one in self.only_files)

    def may_read(self, path: Path) -> bool:
        place = _real(path)
        named = any(fnmatchcase(place.name.casefold(), name.casefold()) for name in self.hides_named)
        hides = (*self.hides, *(self.hides_in if named else ()))
        return not any(_is_in(place, _real(one)) for one in hides)


def _real(path: Path) -> Path:
    """Wherever a link in it leads."""
    return Path(path).resolve()


def _is_in(path: Path, folder: Path) -> bool:
    """Or it's that. Capitals don't count, as they don't in the files of a Mac and Windows."""
    parts, its = ([part.casefold() for part in one.parts] for one in (path, folder))
    return parts[: len(its)] == its


@dataclass(frozen=True)
class Judged:
    """For a tool without a sandbox on this system that judges by itself what may run. ae asks about nothing then, and only
    refuses what's in here. If the tool turns out not to do that here, it's as without this."""

    # Why ae refuses a command, whatever the tool thinks of it. Empty if it doesn't. As in `Limits.unasked`, and the last is
    # the folder that it begins in.
    refused: Callable[[str, bool, str], str]
    otherwise: str  # what the agent is told once if the tool doesn't judge here, in place of the first question
    network: bool = False  # whether it has that then too. While the tool judges, it does


@dataclass(frozen=True)
class Limits:
    """What an agent can't do, whatever it's told. Without a `sandbox`, this only catches slips.

    `never` are commands as Claude Code's rules write them: `*` stands for anything.
    """

    edits: bool = True  # without, it gets no tool that changes files. A command still could
    # Without, it gets no commands and no helpers, and only with a `sandbox`. Codex can't do without them: there the
    # sandbox holds them to what it says.
    runs: bool = True
    never: Sequence[str] = ()
    may_read: Sequence[Path] = ()  # files and folders besides its own, without asking
    writes_in: Path | None = None  # without `edits`, the one folder where it can, after a yes each time
    sandbox: Sandbox | None = None  # then this says where it writes, and it gets none of the owner's add-ons
    # Without a `sandbox`: folders in which files that usually hold secrets are shut to its own tools. A command that
    # names one is refused, and one that could show one is asked about. See `ae.service.shown`.
    secrets_in: Sequence[Path] = ()
    # What stays shut in some folders besides its own, also after a yes: the names of files, and of folders. Only for
    # a tool that takes such rules, and it goes by them from its start on.
    shut_in: Sequence[Path] = ()
    shut_files: Sequence[str] = ()
    shut_folders: Sequence[str] = ()
    # For a tool without one on this system: the commands that need no question. The second is whether it's for PowerShell.
    unasked: Callable[[str, bool], bool] = lambda command, powershell=False: False
    judged: Judged | None = None

    def may_change(self, folder: Path, *files: str) -> bool:
        """Whether it may change these, or ask to. They can be written from `folder` on."""
        if self.sandbox:
            return bool(files) and all(file and self.sandbox.may_change(folder / file) for file in files)
        if self.edits:
            return True
        if not self.writes_in or not files:
            return False
        inside = self.writes_in.resolve()  # wherever a link in it leads
        return all(file and inside in (folder / file).resolve().parents for file in files)


@dataclass(frozen=True)
class Start:
    name: str  # what other agents call it. It's how `ae` knows that an agent runs it
    folder: Path
    # The folders the owner said yes to. A tool that's run this way doesn't ask that itself, and
    # what's in a folder can make it run something. So a folder inside one of them doesn't count.
    trusted: Sequence[Path] = ()
    model: str = AUTO
    effort: str = AUTO
    permissions: str = "ask"
    instructions: str = ""  # kept for the whole conversation, also when the tool shortens that
    tools: Sequence[Tool] = ()
    limits: Limits = Limits()
    env: Mapping[str, str] = field(default_factory=dict)  # over what ae itself has
    # Variables with a sign-in, which the agent's commands don't get. The tool may still need one for itself.
    without: Sequence[str] = ()
    not_for_commands: Sequence[str] = ()  # nor these. The tool itself always gets them, such as a proxy to get out by

    def __post_init__(self) -> None:
        if self.permissions not in ALLOWED["permissions"]:
            raise AeError(f"ae has no permissions called {self.permissions!r}.")
        for value in (self.model, self.effort):
            if not PLAIN.fullmatch(value):
                raise AeError(f"{value!r} can't be a model or an effort.")
        if not self.name.strip():
            raise AeError("An agent needs a name.")


@dataclass(frozen=True)
class Answer:
    """To a permission, `yes` or not. To a choice, `choices`, or `yes=False` for none."""

    yes: bool | None = None
    note: str = ""  # with a no: why, or what to do instead
    from_ae: bool = False  # nobody asked the owner, so the note isn't their words
    place: str = ""  # with a yes to reading or searching: where that really is, so that no link is followed
    instead: str = ""  # with a yes to a command: what runs in its place. Only for a tool that `runs_instead`
    # Question -> the labels chosen, or the owner's own words.
    choices: Mapping[str, Sequence[str]] = field(default_factory=dict)


@dataclass(frozen=True)
class Event:
    """What an agent says in these is data, to be made safe where it's shown.

    An `id` never stands for something else later, also after the session is resumed.
    """

    kind: ClassVar[str]

    def as_data(self) -> dict[str, Any]:
        return {"kind": self.kind, **asdict(self)}


@dataclass(frozen=True)
class Began(Event):
    kind = "began"
    session: str  # to resume it by. A new one replaces it


@dataclass(frozen=True)
class TurnBegan(Event):
    """It's at work. It can begin by itself too, such as when something it left running ends."""

    kind = "turn_began"


@dataclass(frozen=True)
class Heard(Event):
    """It has what was sent with this id. One that came while it was at work can wait for its next step until then."""

    kind = "heard"
    id: str


@dataclass(frozen=True)
class Saying(Event):
    """Some more words of a message. `Said` has all of them."""

    kind = "saying"
    id: str
    text: str


@dataclass(frozen=True)
class Said(Event):
    kind = "said"
    id: str
    text: str


@dataclass(frozen=True)
class Doing(Event):
    kind = "doing"
    id: str
    what: str
    about: str  # the command, file or words


@dataclass(frozen=True)
class Did(Event):
    kind = "did"
    id: str
    worked: bool
    output: str = ""


@dataclass(frozen=True)
class Asks(Event):
    """It waits for `answer` with this id."""

    kind = "asks"
    id: str
    about: str
    what: str = OTHER  # for a permission: the action
    text: str = ""  # and exactly what: the command, file or address
    detail: str = ""  # the change to a file, or its reason
    # For a choice: {"question", "options": [{"label", "detail"}], "many"}. Own words will do too.
    questions: tuple[Mapping[str, Any], ...] = ()
    usual: bool = True  # for a command: it begins by itself, in the session's own folder
    where: str = ""  # the folder that a search looks in, or a command runs in, if it's not the session's own
    begins: str = ""  # for a command: the folder that it surely begins in, as a `cd` before it can last. Empty if the tool doesn't say
    note: str = ""  # what ae has to say about it. `detail` is the tool's or the agent's
    # From a helper of the agent's: what that one is for, in the agent's words, or empty if the tool doesn't say. A
    # helper can go on after the turn, and so does its question.
    helper: str | None = None


@dataclass(frozen=True)
class Settled(Event):
    kind = "settled"
    id: str
    how: str


@dataclass(frozen=True)
class Used(Event):
    """What one turn took, and how much of the owner's allowance is gone, if the tool says so."""

    kind = "used"
    tokens_in: int = 0  # all of them, also the cached ones
    tokens_out: int = 0
    # {"hours": how long the allowance is for, "used": 0 to 1, "until": when it starts again}
    limits: tuple[Mapping[str, float], ...] = ()
    tokens_cached: int = 0  # of those that went in, the ones that the tool had there already
    # What it really ran with, also if ae left that to the tool. Empty if the tool doesn't tell.
    model: str = ""
    effort: str = ""


@dataclass(frozen=True)
class TurnEnded(Event):
    kind = "turn_ended"
    how: str
    why: str = ""
    until: float = 0  # for a limit: when it's over, in seconds since 1970, if the tool says so


@dataclass(frozen=True)
class Ended(Event):
    """The last one. The tool's program has gone, with everything it started."""

    kind = "ended"
    why: str = ""  # empty if it was asked to stop


class Session(ABC):
    """One conversation, as long as the tool's program runs."""

    label: str  # the tool's
    id = ""

    def __init__(self) -> None:
        self._events: SimpleQueue[Event] = SimpleQueue()
        self._lock = threading.RLock()
        self._over = threading.Event()
        self._stopping = False
        self._in_turn = False
        self._parts: dict[str, list[str]] = {}  # of messages that aren't whole yet
        self._actions: set[str] = set()
        self._aside: set[str] = set()  # those of them that are helpers which go on after the turn
        self._questions: dict[str, Asks] = {}
        self._program: program.Program | None = None

    def events(self) -> Iterator[Event]:
        """Waits for each one, until the session has ended."""
        while True:
            event = self._events.get()
            if isinstance(event, Ended):
                self._events.put(event)  # for whoever asks again
                yield event
                return
            yield event

    def send(self, text: str, id: str = "") -> bool:
        """It may be at work. Then it takes this in when it can, in this turn or in one after it that begins by
        itself. With an `id`, one that wasn't sent before, `Heard` says when it has. Gives whether it was at rest,
        so that a turn began with this."""
        if not text.strip():
            raise AeError("There's nothing to send.")
        self._still_there()
        began = self._turn_begins()
        try:
            with self._over_if_not_taken():
                self._send(text, id)
        except Exception as error:
            if began:
                self._turn_ends(FAILED, str(error))
            raise
        return began

    def answer(self, question: str, answer: Answer) -> None:
        # The lock is so that nothing it does because of the answer comes before `Settled`.
        with self._over_if_not_taken(), self._lock:
            asked = self._questions.get(question)
            if asked is None:
                raise Closed("That question isn't open any more. Nothing was done with the answer.")
            how = _how(asked, answer)
            del self._questions[question]
            try:
                self._answer(asked, answer)
            except Exception:
                self._tell(Settled(question, DROPPED))
                raise
            self._tell(Settled(question, how))

    def interrupt(self) -> None:
        """End the turn, if there is one, and the helpers that go on after it. The conversation goes on."""
        if (self._in_turn or self.has_helpers()) and not self._over.is_set():
            self._interrupt()

    def has_helpers(self) -> bool:
        """Whether a helper goes on by itself, also after the turn. It ends with the session."""
        return bool(self._aside)

    def stop(self) -> None:
        """End the tool and everything it started. The conversation can be resumed."""
        self._stopping = True
        if self._program:
            self._program.stop()
        self._over.wait(ENDS_WITHIN)

    # For each tool

    @abstractmethod
    def _send(self, text: str, id: str) -> None: ...

    @abstractmethod
    def _answer(self, asked: Asks, answer: Answer) -> None:
        """Quickly, and without waiting for what the tool says next."""

    @abstractmethod
    def _interrupt(self) -> None: ...

    # What each tool reports with. They fill in what it leaves out, so that everything that
    # began also ends.

    def _tell(self, event: Event) -> None:
        with self._lock:
            if not self._over.is_set():
                self._events.put(event)

    def _still_there(self) -> None:
        if self._stopping or self._over.is_set():
            raise self._is_over()

    def _is_over(self) -> Over:
        return Over(f"{self.label} isn't running any more.", "Resume the conversation first.")

    @contextmanager
    def _over_if_not_taken(self) -> Iterator[None]:
        """A program can be gone a moment before its session is over. Not with the lock, which that needs."""
        try:
            yield
        except program.NotTaken as error:
            if self._over.wait(ENDS_WITHIN):
                raise self._is_over() from error
            raise  # it goes on without listening, so whoever waited for its end would wait for good

    def _begins(self, session: str) -> None:
        if session and session != self.id:
            self.id = session
            self._tell(Began(session))

    def _turn_begins(self) -> bool:
        """Whether it wasn't in one."""
        with self._lock:
            if self._in_turn:
                return False
            self._in_turn = True
            self._tell(TurnBegan())
            return True

    def _saying(self, id: str, text: str) -> None:
        with self._lock:
            self._parts.setdefault(id, []).append(text)
            self._tell(Saying(id, text))

    def _said(self, id: str, text: str) -> None:
        with self._lock:
            self._parts.pop(id, None)
            if text.strip():
                self._tell(Said(id, text))

    def _doing(self, id: str, what: str, about: str) -> None:
        with self._lock:
            self._actions.add(id)
            self._watch()
            self._tell(Doing(id, what, about))

    def _did(self, id: str, worked: bool, output: str = "") -> None:
        with self._lock:
            if id not in self._actions:
                return
            self._actions.remove(id)
            self._aside.discard(id)
            self._watch()
            if len(output) > MOST_OUTPUT:
                left_out = len(output) - MOST_OUTPUT
                output = f"{output[:MOST_OUTPUT]}\n(ae left out {left_out:,} more letters.)"
            self._tell(Did(id, worked, output))

    def _watch(self) -> None:
        if self._program:
            self._program.watch(bool(self._actions))

    def _ask(self, asks: Asks) -> None:
        with self._lock:
            self._questions[asks.id] = asks
            self._tell(asks)

    def _drop(self, question: str) -> None:
        """The tool doesn't wait for this one any more."""
        with self._lock:
            if self._questions.pop(question, None):
                self._tell(Settled(question, DROPPED))

    def _turn_ends(self, how: str, why: str = "", until: float = 0) -> None:
        with self._lock:
            if not self._in_turn:
                return
            for id, parts in list(self._parts.items()):  # cut off in the middle
                self._said(id, "".join(parts))
            for id in self._actions - self._aside:
                self._did(id, False)
            self._in_turn = False
            self._tell(TurnEnded(how, why, until))

    def _ends(self, why: str) -> None:
        with self._lock:
            for question in list(self._questions):
                self._drop(question)
            for id in list(self._aside):
                self._did(id, False)
            self._turn_ends(INTERRUPTED if self._stopping else FAILED, "" if self._stopping else why)
            self._tell(Ended("" if self._stopping else why))
            self._over.set()


class SessionTool(Module):
    """An AI tool that can be run this way."""

    command: str
    judges = False  # whether it can judge by itself what may run: see `Judged`
    runs_instead = False  # whether a yes to a command can have another run in its place: see `Answer.instead`

    def no_sandbox(self) -> str:
        """Why it can't hold an agent to a `Sandbox` on this system. Empty if it can."""
        return ""

    def find(self) -> Found | None:
        path = program.find(self.command)
        if path is None:
            return None
        try:
            done = process.run([str(path), "--version"], timeout=process.QUICK)
        except (AeError, OSError):
            return Found(path)
        version = re.search(r"\d+\.\d+\S*", done.stdout) if done.returncode == 0 else None
        return Found(path, version[0] if version else "")

    def start(self, start: Start) -> Session:
        """A new conversation, once the tool is ready for its first message."""
        return self._open(start, "")

    def resume(self, start: Start, session: str) -> Session:
        """Go on with one, in a new process. `NoSuchSession` if the tool doesn't have it."""
        if not PLAIN.fullmatch(session):
            raise NoSuchSession(f"{session!r} isn't a conversation.")
        return self._open(start, session)

    def _open(self, start: Start, session: str) -> Session:
        _check_trust(start)
        path = program.find(self.command)
        if path is None:
            raise AeError(f"{self.label} isn't installed, or isn't on the PATH.", self.how_to_install)
        begun = self._begin(path, start, session)
        with _going_lock:
            _going.add(begun)
        return begun

    @abstractmethod
    def _begin(self, path: Path, start: Start, session: str) -> Session:
        """Leave nothing running if it fails."""

    def signed_out(self) -> SignedOut:
        return SignedOut(
            f"{self.label} isn't signed in.",
            f"Run `{self.command}` in a terminal of your own and sign in there. Then try again.",
        )


_going: weakref.WeakSet[Session] = weakref.WeakSet()
_going_lock = threading.Lock()


def stop_all() -> None:
    """End every session, for a program that's told to end itself.

    A program that ends normally does this by itself, but one that's ended by a signal doesn't.
    So it has to catch SIGTERM and call this, though not in the handler, which may have
    interrupted a `stop` that this would wait for. Nothing can catch SIGKILL. On a Mac, what an
    agent left running then goes on.
    """
    with _going_lock:
        going = list(_going)
    for one in going:
        one._stopping = True
    program.stop_all()
    for one in going:
        one._over.wait(ENDS_WITHIN)


def get(name: str) -> SessionTool:
    return load(__name__, NAMES, name, "an AI tool")()


def use(tools: Iterable[Tool], name: str, given: Any) -> tuple[bool, str]:
    """Whether it worked, and what to tell the agent."""
    for tool in tools:
        if tool.name == name:
            try:
                return True, tool.does(given if isinstance(given, dict) else {})
            except AeError as error:
                return False, f"{error} {error.next_step}".strip()
            except Exception as error:  # the agent can go on without it
                return False, f"That didn't work: {type(error).__name__}: {error}"
    return False, f"There's no {name}."


def named(tools: Iterable[Tool], name: str, given: Any) -> tuple[str, str]:
    """How `Doing` tells of one."""
    for tool in tools:
        if tool.name == name:
            more = given.get(tool.names) if isinstance(given, dict) else None
            return tool.what, str(more or "")
    return OTHER, name


def new_id() -> str:
    return uuid.uuid4().hex


def reason(lines: Iterable[str], fallback: str) -> str:
    """The last thing a program said before it went, for the owner to read."""
    said = " ".join(line.strip() for line in list(lines)[-3:] if line.strip())
    return said[:500] or fallback


def _check_trust(start: Start) -> None:
    if not start.folder.is_dir():
        raise AeError(f"There's no folder {start.folder}.")
    for folder in start.trusted:
        try:
            if folder.samefile(start.folder):
                return
        except OSError:
            continue  # that one has gone
    raise NotTrusted(
        f"Nobody has said yet that agents may work in {start.folder}.",
        "What's in a folder can make an AI tool run things. Ask the owner whether they trust it.",
    )


def _how(asked: Asks, answer: Answer) -> str:
    """How an answer closes the question. Raises if it doesn't answer it."""
    if answer.yes is False:
        return NO
    if asked.about == PERMISSION:
        if answer.yes is None:
            raise AeError("This question needs a yes or a no.")
        return YES
    for one in asked.questions:
        chosen = answer.choices.get(one["question"])
        if isinstance(chosen, str) or not chosen or not all(str(words).strip() for words in chosen):
            raise AeError(f"There's no answer to {one['question']!r}.")
        if len(chosen) > 1 and not one["many"]:
            raise AeError(f"There can only be one answer to {one['question']!r}.")
    return ANSWERED
