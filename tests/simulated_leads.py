"""An AI tool that lives in the tests' own process, for what ae does with one.

Whether a real tool's program is started, heard and ended as it should be is in `test_sessions.py`.
"""

from ae import sessions
from ae.modules import Found


class Simulated(sessions.SessionTool):
    """It answers each message with `answer(session, text)`, which can use what a session has below."""

    name, label, command, how_to_install = "claude", "Claude Code", "claude", "Install it"

    def __init__(self):
        self.opened, self.fails, self.there, self.lost = [], [], True, False
        self.answer = lambda session, text: session.says(f"You said: {text}")

    def find(self):
        return Found("claude") if self.there else None

    def _open(self, start, session):
        sessions._check_trust(start)
        if self.fails:
            raise self.fails.pop(0)
        if session and self.lost:
            raise sessions.NoSuchSession("Gone")
        opened = SimulatedSession(self, start, session or f"tool-{len(self.opened) + 1}", bool(session))
        self.opened.append(opened)
        sessions._going.add(opened)
        return opened

    def _begin(self, path, start, session):
        raise NotImplementedError

    @property
    def last(self):
        return self.opened[-1]


class SimulatedSession(sessions.Session):
    label = "Claude Code"

    def __init__(self, tool, start, id, resumed):
        super().__init__()
        self.tool, self.start, self.resumed = tool, start, resumed
        self.got, self.answered, self.places, self.number, self.ids = [], [], [], 0, []
        self._begins(id)

    # What a test has it do

    def says(self, text):
        self.number += 1
        self._saying(f"{self.id}-m{self.number}", text)
        self._said(f"{self.id}-m{self.number}", text)
        self.ends()

    def hears(self):
        """It takes in what came while it was at work, as the real one does at its next step."""
        while self.ids:
            self._tell(sessions.Heard(self.ids.pop(0)))

    def ends(self, how=sessions.FINISHED, why="", until=0):
        self._turn_ends(how, why, until)

    def asks(self, command, what=sessions.RUN, **more):
        self.number += 1
        self._ask(sessions.Asks(f"{self.id}-q{self.number}", sessions.PERMISSION, what, command, **more))

    def does(self, about, output, what=sessions.RUN, worked=False):
        self.number += 1
        self._doing(f"{self.id}-d{self.number}", what, about)
        self._did(f"{self.id}-d{self.number}", worked, output)

    def uses(self, tool, /, **given):
        """One of ae's own tools, as the agent would. Gives whether it worked, and what it's told."""
        return sessions.use(self.start.tools, tool, given)

    def crashes(self, why="It crashed."):
        self._ends(why)

    # What ae does with it

    def _send(self, text, id):
        self.got.append(text)
        self.ids += [id] if id else []
        self.tool.answer(self, text)

    def _answer(self, asked, answer):
        self.places.append(answer.place)
        self.answered.append((asked.text, answer.yes, answer.note))

    def _interrupt(self):
        for id in list(self._aside):
            self._did(id, False)
        self.ends(sessions.INTERRUPTED)

    def helper(self, about):
        """One that goes on after the turn. Gives what ends it."""
        self.number += 1
        id = f"{self.id}-h{self.number}"
        self._doing(id, sessions.HELPER, about)
        self._aside.add(id)
        return lambda: self._did(id, True)

    def stop(self):
        self._stopping = True
        self._ends("")
