"""The stand-ins pass the same tests as the real modules, so tests can rely on them."""

import pytest
from contracts import StoreContract, TerminalContract, ToolContract
from standins import (
    LimitedTerminal,
    LimitedTool,
    MemoryStore,
    StandInTerminal,
    StandInTool,
)

from ae import process, status, terminals, tools
from ae.settings import ProjectSettings


class TestStandInTool(ToolContract):
    events = {
        status.READY: ("started", {}),
        status.WORKING: ("asked", {}),
        status.NEEDS_YOU: ("question", {}),
        status.DONE: ("finished", {}),
        status.STOPPED: ("ended", {}),
    }

    @pytest.fixture
    def module(self):
        return StandInTool()


class TestLimitedTool(ToolContract):
    @pytest.fixture
    def module(self):
        return LimitedTool()


class TestStandInTerminal(TerminalContract):
    @pytest.fixture
    def module(self):
        return StandInTerminal()

    def launched(self, module, window):
        return module.opened[window].launch

    def typed(self, module, window):
        return module.typed[window]


class TestLimitedTerminal(TerminalContract):
    @pytest.fixture
    def module(self):
        return LimitedTerminal()

    def launched(self, module, window):
        return module.opened[window].launch


class TestMemoryStore(StoreContract):
    @pytest.fixture
    def store(self):
        return MemoryStore("shop", ProjectSettings())


def test_code_that_asks_for_a_module_by_name_gets_the_stand_in(standin_tool, standin_terminal):
    assert tools.get("standin") is standin_tool
    assert terminals.get("standin") is standin_terminal


def test_gh_answers_as_told_and_git_stays_real(gh, repo):
    gh.when("issue", stdout="any")
    gh.when("issue", "view", code=1, stderr="not found")
    gh.when("issue", "create", answer=lambda args, text: f"made {text}")

    assert process.run(["gh", "issue", "list"]).stdout == "any"
    assert process.run(["gh", "issue", "view", "9"]).stderr == "not found"
    assert process.run(["gh", "issue", "create"], text="body").stdout == "made body"
    assert gh.calls[1] == (("issue", "view", "9"), None)
    assert process.run(["git", "branch", "--show-current"], cwd=repo).stdout == "main\n"


def test_gh_fails_the_test_when_nobody_said_how_to_answer(gh):
    with pytest.raises(AssertionError, match="gh pr merge"):
        process.run(["gh", "pr", "merge"])
