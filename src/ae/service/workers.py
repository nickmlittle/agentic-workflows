"""Runs a worker: an agent that does one stage, in a worktree of its own, and reports what it did.

What it may do and what it's told is in `ae.rules.worker`. Which stage comes when isn't decided here,
and nothing is saved here: whoever starts one is told all that happens, and keeps it.
"""

from __future__ import annotations

import os
import re
import shutil
import sys
import tempfile
import threading
import time
import traceback
from contextlib import suppress
from dataclasses import dataclass, field
from functools import partial
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from ae import process, sessions, settings
from ae.errors import AeError
from ae.rules import commands, going, secrets, worker
from ae.service import looking, pythons, shown, shut
from ae.service.known import aliases
from ae.sessions.program import WINDOWS
from ae.settings import AUTO

MAC = sys.platform == "darwin"
HOUR = 60 * 60
DESIGN = "design.html"  # in its temporary folder
DRIVE = re.compile(r"(?<![^\s\"'=;&|(<])/([A-Za-z])(?:/|(?![^\s\"';&|)]))")  # as Git Bash writes one at the beginning of a place: `/c/`
REMINDERS = 2  # for one that ends its turn without a report

# How it went. `sessions` has the ones for a limit and being signed out.
REPORTED, STOPPED, TIME, UNREADABLE, LOST, FAILED = (
    "reported", "stopped", "out of time", "unreadable", "lost", "failed"
)
LIMIT, SIGNED_OUT = sessions.LIMIT, sessions.SIGNED_OUT

# So that nothing it runs is signed in to GitHub. An empty one counts as not set, and `gh` takes the
# first over what it kept in the system's own store. A git without helpers doesn't ask those either.
NOT_SIGNED_IN = {
    "GH_TOKEN": "none", "GITHUB_TOKEN": "", "GH_ENTERPRISE_TOKEN": "none", "GITHUB_ENTERPRISE_TOKEN": "",
    "SSH_AUTH_SOCK": "", "GIT_ASKPASS": "", "SSH_ASKPASS": "", "GIT_TERMINAL_PROMPT": "0", "GIT_EDITOR": "true", "GCM_INTERACTIVE": "never",
    "GIT_SSH_COMMAND": "ssh -F none -o BatchMode=yes -o IdentityAgent=none -o IdentityFile=none",
}
GIT_SETTINGS = {
    "credential.helper": "",  # which forgets all that were named before
    "core.askPass": "",
    "gc.auto": "0", "maintenance.auto": "false",  # it can't tidy up the repository
    "rerere.enabled": "false",  # it's kept with the project, which is shut
    "commit.gpgSign": "false", "tag.gpgSign": "false",  # it doesn't get the owner's key
}

# Claude Code's sandbox on a Mac shuts one figure of the system, how many semaphores there can be, and has no setting for that.
# Python's `ProcessPoolExecutor` gives up on that, though they work in there. So this says that there's no limit known, as Python
# itself does where there's none, and then runs the one of these that Python would have found without it.
FOR_PYTHON = """\
import os
import sys

_really = os.sysconf


def sysconf(name):
    try:
        return _really(name)
    except PermissionError:
        if name in ("SC_SEM_NSEMS_MAX", os.sysconf_names.get("SC_SEM_NSEMS_MAX")):
            return -1
        raise


os.sysconf = sysconf
_this, _here = sys.modules.pop(__name__), os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [one for one in sys.path if os.path.abspath(one) != _here]
try:
    import sitecustomize
except ImportError:
    pass
sys.modules.setdefault(__name__, _this)
"""

# What git may run around a commit, for a project that keeps them at its top.
GIT_HOOKS = (
    "pre-commit", "prepare-commit-msg", "commit-msg", "post-commit", "pre-merge-commit", "post-merge", "pre-push",
    "pre-rebase", "post-rewrite", "post-checkout", "reference-transaction", "post-index-change",
)


@dataclass(frozen=True)
class Job:
    role: str
    name: str  # what the agent is called
    folder: Path  # its worktree, on a branch of its own
    asked: str  # the work, or with a `session` what to say now
    tool: str
    model: str = AUTO
    effort: str = AUTO
    network: bool = False  # whether it may go online. A designer may not
    merges: bool = False  # a builder may `git merge` into its own branch, to settle a conflict with main
    most: float = HOUR  # seconds, without those it waits for the owner
    session: str = ""  # the conversation to go on with
    copy_of: Path | None = None  # the worktree, for a reviewer whose folder is a copy: see `copies`
    python_path: Sequence[Path] = ()  # what has to be found in that copy, and not in the worktree
    hides: Sequence[Path] = ()  # what this one can't read, besides what no worker can
    ticks: Callable[[Mapping[str, Any]], str] | None = None  # hears of each finding that a builder is done with
    keeps: Callable[[Mapping[str, str]], Any] | None = None  # hears what a fix's reviewer says it touches and changes
    standing: Sequence[str] = ()  # commands the owner has a standing yes for, as `ae.rules.commands` knows them
    agreed: str = ""  # the checks that the owner approved with the work
    makes: Sequence[Path] = ()  # the files that a designer is asked for. Their folder is there, and it writes nothing else
    design: bytes = b""  # the page that the work is built from, exactly as the owner said yes to it. It gets a copy to read
    looks: looking.Looks | None = None  # its `look`, if the owner lets agents look at screens
    fix: bool = False  # a quick bug fix's builder, which says what the owner should try
    back_end: bool = False  # of a feature that's marked back end only, so it says whether it needs a screen
    must_ask: bool = False  # a reader that finds something asks the owner about it
    gives: str = ""  # what a reader of a build plan's step is asked for: see `worker.GIVES`
    shown: Sequence[tuple[str, bytes]] = ()  # pictures that ae took for this work, and what each shows. For a reviewer


@dataclass(frozen=True)
class Outcome(sessions.Event):
    """The last thing that's told. A report is the agent's word: ae has to check for itself."""

    kind = "outcome"
    how: str
    why: str = ""
    report: Mapping[str, Any] = field(default_factory=dict)  # as in `worker.REPORTS`, only if that's how it ended
    until: float = 0  # for a limit: when it's over, if the tool says so
    session: str = ""  # to go on with it, if there's a conversation


def is_judged(tool: sessions.SessionTool, role: str) -> bool:
    """Whether the tool judges by itself what this one runs, in place of a sandbox. Then it may go online too."""
    return role == worker.BUILDER and tool.judges and bool(tool.no_sandbox())


def not_held(tool: sessions.SessionTool) -> str:
    """What no sandbox keeps a worker of this tool from, on this system. For the owner to read."""
    why = tool.no_sandbox()
    if is_judged(tool, worker.BUILDER):
        return (
            f"{why} So nothing holds what a worker runs to its folder. {tool.label}'s own auto mode judges each command of a "
            "builder, as when you run it yourself, and the builder may go online. ae only refuses to push, merge or change "
            "main, and to show files that usually hold secrets. If auto mode isn't on, ae goes by how a command is written, and "
            "asks you about the rest. A command that runs can do what you can."
        )
    return why and (
        f"{why} So what a worker runs isn't held to its folder: ae only goes by how a command is written, and asks "
        "you about the rest. A command you say yes to can do what you can."
    )


class Worker:
    """It's at work from the moment it's made.

    `tell` gets each event as it happens, in one thread, and an `Outcome` as the last. It shouldn't
    take long. If it fails, the worker is stopped, as then nobody knows what it does.
    """

    def __init__(
        self,
        job: Job,
        tell: Callable[[sessions.Event], None],
        tool: Callable[[str], sessions.SessionTool] = sessions.get,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if job.role not in worker.ROLES:
            raise AeError(f"There's no worker called {job.role!r}.")
        if not job.asked.strip():
            raise AeError("There's nothing to do.")
        self.job, self._tell, self._tool, self._clock = job, tell, tool, clock
        self._lock = threading.RLock()
        self._new = threading.Condition(self._lock)
        self._session: sessions.Session | None = None
        self._id = job.session
        self._first = job.asked  # what it's told as it begins
        self._report: dict[str, Any] = {}
        self._reminded = 0
        self._listens = True  # to its session
        self._ending = ""  # how, once ae ends it
        self._why = ""
        self._until = 0.0
        self._asking: set[str] = set()
        self._took, self._since = 0.0, clock()  # time that counts, and since when it does
        self._over = threading.Event()
        self.outcome: Outcome | None = None
        self._thread = threading.Thread(target=self._work, daemon=True)
        self._thread.start()

    # What others ask of it, from any thread.

    def say(self, text: str) -> None:
        """Whatever it reported before this doesn't count any more, as it may do more now."""
        with self._lock:
            session = self._running()
            before, self._report, self._reminded = self._report, {}, 0
        try:
            session.send(text)
        except BaseException:
            with self._lock:
                self._report = self._report or before
            raise

    def answer(self, question: str, answer: sessions.Answer) -> None:
        with self._lock:
            session = self._running()
        session.answer(question, answer)

    def stop(self) -> None:
        """End it and all it started. Its files stay as they are.

        Returns once the outcome was told, so don't hold on to anything that `tell` waits for. If the
        tool is still starting, it's ended when that's done, which can take a minute.
        """
        self._end(STOPPED)
        if threading.current_thread() is not self._thread:
            self._thread.join()

    def wait(self, within: float | None = None) -> Outcome | None:
        """None if it isn't over by then."""
        self._over.wait(within)
        return self.outcome

    def _running(self) -> sessions.Session:
        if self._session is None or self._ending or self._over.is_set():
            raise sessions.Over("This worker isn't running.", "Start one that goes on with its conversation.")
        return self._session

    # Its own threads.

    def _work(self) -> None:
        temporary = None
        try:
            temporary = Path(tempfile.mkdtemp(prefix="ae-worker-"))
            outcome = self._run(temporary)
        except sessions.NoSuchSession as error:
            outcome = self._ended(LOST, error)
        except sessions.SignedOut as error:
            outcome = self._ended(SIGNED_OUT, error)
        except Exception as error:
            if not isinstance(error, AeError):
                traceback.print_exc()
            outcome = self._ended(FAILED, error)
        if temporary:
            shutil.rmtree(temporary, ignore_errors=True)
        try:
            self._tell(outcome)
        except Exception:
            traceback.print_exc()
        finally:
            with self._new:
                self.outcome = outcome
                self._over.set()

    def _ended(self, how: str, error: Exception) -> Outcome:
        with self._lock:
            if self._ending:
                return Outcome(self._ending, self._why, session=self._id)
        return Outcome(how, f"{error} {getattr(error, 'next_step', '')}".strip(), session=self._id)

    def _run(self, temporary: Path) -> Outcome:
        job, tool = self.job, self._tool(self.job.tool)
        gets = [sessions.Tool(
            "report", "Say what you did, once you're done. Then end your turn.", worker.form(job.role, bool(job.design), job.fix, job.back_end, job.gives),
            self._reports, "report", "summary")]
        if job.ticks:
            gets.append(sessions.Tool(
                "tick", "Say that you're done with one of the findings you were given, right after you are. Then go on.",
                worker.TICK, job.ticks, "ticks", "finding"))
        if job.looks:
            gets.append(sessions.Tool(
                "look", job.looks.about(), job.looks.takes(), partial(job.looks, temporary)))
        start = _start(job, temporary, *gets, held=not tool.no_sandbox(), judges=tool.judges)
        self._first = job.asked
        if job.design:
            its = start.limits.may_read[0]  # each try has a copy of its own, so no agent before it can have changed this one
            its.write_bytes(job.design)
            self._first += f"\n\n{going.where_design_is(str(its))}"
        if job.shown:
            pictures = [(what, str(looking.hand_over(temporary, picture))) for what, picture in job.shown]
            self._first += f"\n\n{going.where_pictures_are(pictures)}"
        with self._lock:
            if self._ending:
                return Outcome(self._ending, self._why, session=self._id)
        session = tool.resume(start, job.session) if job.session else tool.start(start)
        with self._lock:
            self._session, self._id = session, session.id
            ending = bool(self._ending)
        if ending:  # while it was starting, when there was nothing to stop yet
            session.stop()
        watch = threading.Thread(target=self._watch, daemon=True)
        watch.start()
        try:
            return self._listen(session)
        finally:
            with self._new:
                self._listens = False
                self._new.notify_all()
            session.stop()
            watch.join()
            if job.looks:
                job.looks.close()  # the screen it had open

    def _listen(self, session: sessions.Session) -> Outcome:
        sent = False
        why = ""
        for event in session.events():
            if isinstance(event, sessions.Began):
                self._id = event.session
            self._counts(event)
            self._tell(event)
            if isinstance(event, sessions.Began) and not sent:
                # Not before, so that whoever keeps this knows the conversation first.
                sent = True
                with suppress(sessions.Over):  # it was stopped just now
                    session.send(self._first)
            if isinstance(event, sessions.TurnEnded):
                self._turn_ended(session, event)
            elif isinstance(event, sessions.Ended):
                why = event.why
        with self._lock:
            # It only ends without saying why if ae had it end, such as when ae itself is stopped.
            how, why = (self._ending, self._why) if self._ending else (FAILED if why else STOPPED, why)
            report = self._report if how == REPORTED else {}
            return Outcome(how, why, report, self._until, self._id)

    def _turn_ended(self, session: sessions.Session, event: sessions.TurnEnded) -> None:
        with self._lock:
            if self._ending:
                return
            if event.how == sessions.FINISHED and not self._report and self._reminded < REMINDERS:
                self._reminded += 1
                remind = True
            else:
                remind = False
                self._until = event.until
        if remind:
            with suppress(sessions.Over):
                session.send(worker.REMINDER)
        elif event.how == sessions.FINISHED:
            if self._report:
                self._end(REPORTED)
            else:
                self._end(UNREADABLE, "It ended without a report that ae can read.")
        elif event.how in (LIMIT, SIGNED_OUT):
            self._end(event.how, event.why)
        elif event.how == sessions.INTERRUPTED:
            self._end(STOPPED)
        else:
            self._end(FAILED, event.why or "It didn't say why.")

    def _reports(self, given: Mapping[str, Any]) -> str:
        found, wrong = worker.read(
            self.job.role, given, len(self.job.makes), bool(self.job.design), self.job.fix, self.job.back_end, self.job.must_ask, self.job.gives)
        if wrong:
            raise AeError(f"ae can't read this report: {'; '.join(wrong)}.", "Put that right, and call it again.")
        # Kept at once: the report is dropped if the turn never ends well, and another review may say otherwise.
        answers = {name: found[name] for name in ("sensitive", "changes_screen") if name in found}
        if found.get("needs_screen"):
            answers |= {"needs_screen": True, "summary": found["summary"]}
        if answers and self.job.keeps:
            self.job.keeps(answers)
        with self._lock:
            self._report = found
        return "ae has it. End your turn now."

    def _end(self, how: str, why: str = "") -> None:
        """The first one that ends it says how it went."""
        with self._new:
            if self._ending or self._over.is_set():
                return
            self._ending, self._why = how, why
            session = self._session
            self._new.notify_all()
        if session:
            session.stop()

    # Time.

    def _counts(self, event: sessions.Event) -> None:
        """Not while it waits for the owner."""
        with self._new:
            waited = bool(self._asking)
            if isinstance(event, sessions.Asks):
                self._asking.add(event.id)
            elif isinstance(event, sessions.Settled):
                self._asking.discard(event.id)
            if waited != bool(self._asking):
                if waited:
                    self._since = self._clock()
                else:
                    self._took += self._clock() - self._since
                self._new.notify_all()

    def _watch(self) -> None:
        with self._new:
            while self._listens and not self._ending:
                left = None
                if not self._asking:
                    left = self.job.most - self._took - (self._clock() - self._since)
                    if left <= 0:
                        break
                self._new.wait(left)
            if not self._listens:
                return
        self._end(TIME, f"It took longer than {self.job.most / 60:.0f} minutes.")


# What it starts with.


def _start(job: Job, temporary: Path, *gets: sessions.Tool, held: bool = True, judges: bool = False) -> sessions.Start:
    """`held` is whether the tool has a sandbox on this system, and `judges` whether it can judge what runs without one."""
    folder = job.folder.resolve()
    judged = judges and not held and job.role == worker.BUILDER
    network = job.network or judged
    writes, keeps = _places(folder) if job.role == worker.BUILDER else ((), ())
    # Its folder, and for a reviewer in a copy also the worktree, where links in the copy lead.
    folders = (folder, *([job.copy_of.resolve()] if job.copy_of else []))
    shared = [_git(one, "--git-common-dir") for one in folders]
    # Codex's sandbox on Windows runs programs from Codex's own folder, and nobody could try it without those.
    remembers = () if WINDOWS and job.tool == "codex" else worker.REMEMBERS
    drawings = _drawn(job, folder) if job.role == worker.DESIGNER else []
    if drawings:
        writes, keeps = (*drawings, temporary), [folder / ".git", *shared]
    ahead = [_for_python(temporary)] if held and MAC and job.tool == "claude" and job.role != worker.DESIGNER else []
    box = sessions.Sandbox(
        writes=(*writes, _made(cache_of(folder)), temporary) if job.role == worker.BUILDER else writes or (temporary,),
        only_files=drawings if job.tool != "codex" else (),
        # What a tool lets everyone write in, such as the folder it's in, has to be shut by name. A designer that would
        # get more than its files that way has no commands at all.
        keeps=(*(keeps or (*folders, *shared)), *ahead),
        hides=(*(Path.home() / place for place in (*worker.SIGN_INS, *remembers)), settings.config_dir(), settings.data_dir(),
               *job.hides,
               # By its own place the tools also keep the folders it's in where they are. By its name alone it could
               # be read once one of those was moved to where the names aren't shut.
               *dict.fromkeys(file for one in folders for file in shut.around(one))),
        hides_named=secrets.ENV_FILES,
        # Not in its temporary folder, as tests make such files. On Windows that's in the home folder, and
        # Codex goes through all of these each time there.
        hides_in=(*folders, *(one.parent for one in shared), *(() if WINDOWS else (Path.home(),))),
        network=network,
        localhost=job.role == worker.BUILDER,  # as a project's tests can start a server and talk to it
    )

    handed = (temporary.resolve() / DESIGN,) if job.design else ()
    # It can write such a path with either slash. Both are the same to Windows, and there's one kind elsewhere.
    called = [name for one in handed for name in (str(one), one.as_posix())]
    # Where `look` puts its pictures, and a reviewer's.
    pictured = (temporary.resolve(),) if job.looks or job.shown else ()

    def made_from(python: str) -> str | None:
        return pythons.made_from(folder, python)

    # One can be for a Python that isn't there in this worktree, or is another by now.
    stand = [one for one in job.standing if commands.stands(commands.ways_to_write(one)[0], [one], made_from)]

    def unasked(command: str, powershell: bool = False) -> bool:
        return worker.needs_no_yes(
            job.role, command, job.standing, lambda place: box.may_read(folder / place), called,
            made_from, powershell, job.agreed)

    def refused(command: str, powershell: bool = False, begins: str = "") -> str:
        at = Path(begins or folder)
        # Its places as this system has them, only for this look.
        written = command.replace("\\", "/") if powershell else DRIVE.sub(r"\1:/", command) if WINDOWS else command
        if worker.changes_main(written, lambda *places: _is_in_main(at, places, folder, shared[0])):
            return worker.NOT_MAIN
        # Not those in the home folder: the tool's own rules have them.
        found = shown.surely(written, str(at), [*folders, *(one.parent for one in shared if one.name == ".git")], powershell)
        return worker.stays_shut(found) if found else ""

    never = worker.never(job.role, job.merges)
    back = [name for name, value in os.environ.items() if worker.is_kept_back(name, value, network)]
    return sessions.Start(
        name=job.name, folder=folder, trusted=(folder,), model=job.model, effort=job.effort,
        permissions="auto" if judged else "ask",  # whatever the owner's settings say
        instructions=worker.told(job.role, network, job.merges, held, stand, judged, job.agreed, bool(job.looks)), tools=gets,
        limits=sessions.Limits(
            edits=job.role not in (worker.REVIEWER, worker.READER), never=(*never, *aliases(folder, never)), sandbox=box, unasked=unasked,
            runs=job.role != worker.DESIGNER, may_read=(*handed, *pictured),
            judged=sessions.Judged(refused, worker.NOT_JUDGED, job.network) if judged else None),
        env={**_environment(temporary, network, cache_of(folder) if job.role == worker.BUILDER else temporary),
             **_found_first([*ahead, *job.python_path])},
        without=[name for name in back if not worker.is_a_proxy(name)],
        not_for_commands=[name for name in back if worker.is_a_proxy(name)],
    )


def _is_in_main(at: Path, places: Sequence[str], folder: Path, common: Path) -> bool:
    """Whether a shell in `at` that goes to these, one after another, is then in the project's main folder."""
    for place in places:
        at = at / place
    at = at.resolve()
    return common.name == ".git" and folder not in (at, *at.parents) and common.parent in (at, *at.parents)


def _drawn(job: Job, folder: Path) -> list[Path]:
    """What a designer writes: the files it was asked for. Codex reads and writes with commands, and its sandbox only takes
    a file that's there. So it gets the folder that's for these files, and ae refuses anything more in it afterwards."""
    files = [one.parent.resolve() / one.name for one in job.makes]
    places = {one.parent for one in files}
    # A link would open what it leads to.
    if job.network or len(places) != 1 or folder not in next(iter(places)).parents or any(one.is_symlink() for one in files):
        raise AeError("A designer gets a folder in its worktree for its drawings, and no network.")
    return list(places) if job.tool == "codex" else files


def _for_python(temporary: Path) -> Path:
    place = temporary.resolve() / "for-python"
    place.mkdir(exist_ok=True)
    (place / "sitecustomize.py").write_text(FOR_PYTHON, encoding="utf-8")
    return place


def _found_first(places: Sequence[Path]) -> dict[str, str]:
    already = os.environ.get("PYTHONPATH")
    return {"PYTHONPATH": os.pathsep.join([*map(str, places), *([already] if already else [])])} if places else {}


def cache_of(folder: Path) -> Path:
    """What a worktree's setup, its builder and its checks share, so that they work offline. Use it with `caches`."""
    return _git(folder, "--git-dir") / "ae-cache"


def _made(cache: Path) -> Path:
    """It has to be there before the start, or whoever makes it could make it a link."""
    if cache.is_symlink():
        raise AeError(f"{cache} leads elsewhere, so no agent gets it.", "Look at who made it, and delete it.")
    cache.mkdir(parents=True, exist_ok=True)
    return cache


def caches(place: Path) -> dict[str, str]:
    """The usual ones are outside of what an agent can write. uv doesn't even start without one."""
    return {"UV_CACHE_DIR": str(place / "uv"), "PIP_CACHE_DIR": str(place / "pip"),
            "npm_config_cache": str(place / "npm"), "XDG_CACHE_HOME": str(place / "cache")}


def _environment(temporary: Path, network: bool, cache: Path) -> dict[str, str]:
    place = str(temporary)
    # After what's there already, such as from whoever started ae.
    count = int(os.environ.get("GIT_CONFIG_COUNT") or 0)
    git = {"GIT_CONFIG_COUNT": str(count + len(GIT_SETTINGS)), "GIT_CONFIG_PARAMETERS": ""}
    for number in range(count):  # git counts them, so one with a sign-in is replaced
        name, value = (os.environ.get(f"GIT_CONFIG_{what}_{number}", "") for what in ("KEY", "VALUE"))
        if name.lower().endswith(".extraheader") or worker.is_a_key("", name) or worker.is_a_key("", value):
            git.update({f"GIT_CONFIG_KEY_{number}": "ae.nothing", f"GIT_CONFIG_VALUE_{number}": ""})
    for number, (name, value) in enumerate(GIT_SETTINGS.items(), count):
        git.update({f"GIT_CONFIG_KEY_{number}": name, f"GIT_CONFIG_VALUE_{number}": value})
    own = {
        # Where a shell looks for the owner's own settings, which could set a sign-in again.
        "ZDOTDIR": place, "BASH_ENV": "", "ENV": "",
        "TMPDIR": place, "TMP": place, "TEMP": place, "CLAUDE_CODE_TMPDIR": place,
        **caches(cache),
    }
    # The worktree was got ready before, and without network nothing can be added to it.
    offline = {} if network else {"UV_OFFLINE": "1", "UV_NO_SYNC": "1", "npm_config_offline": "true"}
    return {**NOT_SIGNED_IN, **git, **own, **offline}


def _places(folder: Path) -> tuple[list[Path], list[Path]]:
    """Where a commit in this worktree writes, and what has to stay as it is around that.

    git keeps a worktree's own things and the project's history in the main folder.
    """
    own, common = _git(folder, "--git-dir"), _git(folder, "--git-common-dir")
    if own == common:
        raise AeError(f"{folder} isn't a worktree of its own, so a worker can't have it.")
    branch = _ask(folder, "rev-parse", "--symbolic-full-name", "HEAD")
    if not branch.startswith("refs/heads/"):
        raise AeError(f"{folder} isn't on a branch.")
    names = _ask(folder, "for-each-ref", "--format=%(refname)").splitlines()
    ref, log = common / branch, common / "logs" / branch
    for place in (ref.parent, log.parent):  # git takes an empty one away, and a sandbox can't open what isn't there
        place.mkdir(parents=True, exist_ok=True)
    # Only this branch, so not one that's made later either. On Windows a sandbox can only open a folder.
    branches = (ref.parent, log.parent) if WINDOWS else (
        file.with_name(file.name + end) for file in (ref, log) for end in ("", ".lock"))
    writes = [folder, own, common / "objects", *branches]
    # The project can keep its hooks in the worktree. husky's own are in a folder of that.
    hooks = _git(folder, "--git-path", "hooks")
    hooks = hooks.parent if hooks.name == "_" else hooks
    keeps = [
        *((folder / name for name in GIT_HOOKS) if hooks == folder else () if hooks in folder.parents else (hooks,)),
        folder / ".git", *(folder / name for name in worker.SETS_UP_TOOLS),
        # What sends git to other settings, which can make it run something.
        *(own / name for name in ("commondir", "gitdir", "config.worktree")),
        *(common / name for name in ("config", "hooks", "info", "packed-refs", "objects/pack", "objects/info", "refs/tags",
                                     "refs/remotes", "refs/stash", "logs/refs/remotes", "logs/refs/stash")),
        # The other branches, also those that are only in `packed-refs`.
        *(common / name for name in names if name != branch),
        *_beside(common, [own, common / "objects", ref, log]),
    ]
    return writes, list(dict.fromkeys(keeps))


def _beside(folder: Path, open: Sequence[Path]) -> list[Path]:
    """All in there but these, and what they're in."""
    found = []
    for path in sorted(folder.iterdir()) if folder.is_dir() else ():
        if path in open:
            continue
        if any(path in one.parents for one in open):
            found += _beside(path, open)
        else:
            found.append(path)
    return found


def _git(folder: Path, *what: str) -> Path:
    return (folder / _ask(folder, "rev-parse", *what)).resolve()


def _ask(folder: Path, *what: str) -> str:
    return _told(folder, *what).strip()


def _told(folder: Path, *what: str) -> str:
    done = process.run(["git", *what], folder, timeout=process.QUICK)
    if done.returncode:
        raise AeError(f"git can't tell about {folder}: {done.stderr.strip() or 'it said nothing'}")
    return done.stdout
