"""ae's own service: what was said and decided, and the server that a page talks to.

It keeps projects, conversations and decisions in a database, so they outlive any agent. It runs
no agents: whoever does gives it a `Runner`.
"""

from __future__ import annotations

from contextlib import AbstractContextManager, ExitStack, closing, nullcontext
from pathlib import Path
from typing import Any, Callable

from ae import files, installed, settings
from ae.errors import AeError
from ae.service.store import Store
from ae.service.web import Server

PORT = 8137  # the same each time if it's free, as a browser keeps things for each address
PATIENCE = 1.0  # seconds, for one that's just closing


class Runner:
    """What runs the agents. This one has none, so messages wait.

    Each is called once the change is saved, and should come back at once. The page may send the
    same thing twice after a lost connection, and then it's called twice.
    """

    def __init__(self, store: Store) -> None:
        self.store = store

    def said(self, conversation: str) -> None:
        """The owner said something. `store.waiting` has what no session was given yet."""

    def answered(self, decision: dict[str, Any]) -> None:
        """The owner answered. `store.answers` has all that a session asked at once.

        `store.untold` has every answer that no agent has yet, also from before a restart.
        """

    def stop(self, conversation: str) -> None:
        """Stop what the agent is doing. The conversation goes on."""
        raise AeError("No agent is working here.")

    def running(self) -> bool:
        """Whether anything is at work, anywhere."""
        return False

    def silent(self) -> dict[str, float]:
        """For each piece of work with an agent at it: the seconds since anything was heard from that agent."""
        return {}

    def opened(self, conversation: str) -> None:
        """The owner has it on the screen, so the agent can get ready."""

    def again(self, conversation: str) -> None:
        """Try once more, whatever was in the way: the owner says it's gone."""
        raise AeError("No agent works here.")

    def fresh(self, conversation: str) -> None:
        """Let a new agent take over, with what's on record and nothing else."""
        raise AeError("No agent works here.")

    def take_back(self, entry: str) -> dict[str, Any]:
        """The owner doesn't want to send that message any more. Refuse it if an agent has it."""
        return self.store.take_back(entry)

    def retry(self, decision: str, part: str) -> None:
        """Try a part of what the owner approved once more. It failed before."""
        raise AeError("No agent works here.")

    # Whether work can be built in a project. The yes to it is a decision: see `answered`.

    def building(self, project: str) -> dict[str, Any]:
        """What the owner should know of it before they say yes, as it is now."""
        return {}

    def tried_design(self, set: str) -> None:
        """The owner's page opened one, or tried to. What waits to be built can go by that."""

    def unopened(self, conversation: str) -> None:
        """A design in this talk doesn't open on the owner's page. That's on record, for its lead to hear."""

    def drop_designs(self, set: str) -> None:
        """Nothing comes of the idea behind this version. The designer that's at it is stopped, and all the designs stay."""
        self.store.drop_idea(self.store.designs(set)["conversation"], self.store.designs(set)["name"])

    def pick_up(self, entry: str) -> None:
        """Have back what this note in the talk says was dropped."""
        self.store.pick_up(entry)

    def take_up(self, set: str) -> None:
        """The same for the idea behind these designs."""
        self.store.take_up(set)

    def anyway(self, decision: str) -> None:
        """Build there with the project's checks as they are, though they didn't pass when ae tried them."""
        raise AeError("No agent works here.")

    def switch_off(self, project: str) -> None:
        """Nothing is built there any more, and what goes on is stopped. All that's there stays."""
        raise AeError("No agent works here.")

    def file_fix(self, flow: str, text: str) -> None:
        """The owner's press: make the ticket of a flow's fix, with exactly this text."""
        raise AeError("No agent works here.")

    def flow_moved(self) -> None:
        """The owner moved, paused or continued a flow, so that its work may go on now, or not any more."""

    def alone_in(self, main: Path) -> AbstractContextManager[None]:
        """Nobody else changes the branches and worktrees of the repo with this main checkout meanwhile."""
        return nullcontext()

    # Fixes that are held for a moment before they start: `ae.rules.oneline`.

    def dont_start(self, held: str) -> None:
        raise AeError("No agent works here.")

    def start_now(self, held: str) -> None:
        raise AeError("No agent works here.")

    def leave_out(self, held: str, part: int, out: bool) -> None:
        """Leave one of them out, or put it back."""
        raise AeError("No agent works here.")

    def typing(self, held: str) -> None:
        """The owner is writing, so it waits."""
        raise AeError("No agent works here.")

    # For one piece of work, by its id. What the owner does to its worker's conversation is above.

    def hold(self, task: str) -> None:
        """Stop what goes on in it. Nothing new begins until the owner lets it carry on."""
        raise AeError("No agent works here.")

    def carry_on(self, task: str) -> None:
        raise AeError("No agent works here.")

    def pause(self, task: str = "", stream: str = "", now: bool = False) -> None:
        """Nothing new begins in a piece of work, in a stream's, or with neither in any, until `resume`. What's at work
        finishes its step, or with `now` is cut off."""
        raise AeError("No agent works here.")

    def resume(self, task: str = "", stream: str = "") -> None:
        raise AeError("No agent works here.")

    def drop(self, task: str, why: str = "") -> None:
        """It won't be done. Its worktree and its branch stay."""
        raise AeError("No agent works here.")

    def use(self, task: str, role: str, tool: str, model: str = "", effort: str = "") -> None:
        """Another AI tool or model for the `builder`, the `reviewer`, or the `first review` or `second
        review` alone. The owner is asked to approve it again."""
        raise AeError("No agent works here.")

    def tools(self) -> list[dict[str, Any]]:
        """The AI tools, whether each is there, and what doesn't hold a worker of it on this laptop."""
        return []

    def files(self, task: str, stage: str = "", since: str = "") -> dict[str, Any]:
        """What changed at one of its stages, after a commit that was to be merged, or in all of it."""
        raise AeError("No agent works here.")

    def doing(self, task: str) -> str:
        """What ae itself does in it right now, such as running the checks. Empty if nothing."""
        return ""

    def on_github(self, task: str) -> tuple[int, int] | None:
        """How many of GitHub's checks passed and how many there are, while its merge waits for them."""
        return None

    def close(self) -> None:
        """End every agent. What they still say can be saved until this is done, and not after.

        It's called too if the service can't start. A last call to the others may still come.
        """


class Service:
    """It's running from the moment it's made. `url` has the key: never log it or pass it on.

    To open the page in a browser, use `one_time_url`: other programs can see what one is given.
    """

    def __init__(
        self, page: Path, make_runner: Callable[[Store], Runner], port: int, open_page: Callable[[str], Any]
    ) -> None:
        self.open_page = open_page
        with ExitStack() as opened:
            folder = settings.data_dir() / "service"
            folder.mkdir(parents=True, exist_ok=True, mode=0o700)
            # The system lets go of it if ae is killed.
            if not opened.enter_context(files.lock(folder / "lock", PATIENCE)):
                raise AeError("ae is running already.", "Use that one, or stop it first.")
            # Only now, as until it had the lock that could still change.
            if installed.was_left():
                raise AeError("You went back to the ae from before the update, and this is still the newer one.",
                              "Run `ae app` again.")
            self.store = Store(folder / "ae.db")
            opened.callback(self.store.close)
            opened.callback(self.store.over, self.store.begins("ae"), "finished")
            self.runner = make_runner(self.store)
            opened.callback(self.runner.close)
            self.server = Server(page, self.store, self.runner, port, self._show)
            opened.callback(self.server.close)
            self.server.start()
            self._opened = opened.pop_all()

    @property
    def url(self) -> str:
        return f"{self.server.address}/#key={self.server.key}"

    def one_time_url(self) -> str:
        return f"{self.server.address}/#code={self.server.codes.new()}"

    def close(self) -> None:
        self._opened.close()

    def _show(self) -> None:
        self.open_page(self.one_time_url())

    def __enter__(self) -> Service:
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()


def clear_old() -> dict[str, Any] | None:
    """`Store.clear_old`, only while ae isn't running. None if nothing was ever kept."""
    folder = settings.data_dir() / "service"
    if not (folder / "ae.db").is_file():
        return None
    with files.lock(folder / "lock", PATIENCE) as held:
        if not held:
            raise AeError("ae is running.", "Press Ctrl-C in its window, then run `ae app --clear-old` again.")
        # Or the newer database that was just put away would be changed.
        if installed.was_left():
            raise AeError("You went back to the ae from before the update, and this is still the newer one.",
                          "Run `ae app --clear-old` again.")
        # Not settled, or what was under way when ae was killed would be changed before it's copied.
        with closing(Store(folder / "ae.db", settle=False)) as store:
            return store.clear_old()


def start(
    page: Path,
    make_runner: Callable[[Store], Runner] = Runner,
    port: int = PORT,
    open_page: Callable[[str], Any] = lambda url: None,
) -> Service:
    """Serve the page in that folder. If the port is taken, a later one. 0 is any that's free.

    `open_page` shows an address to the owner, when they run `ae app` once more.
    """
    return Service(page, make_runner, port, open_page)
