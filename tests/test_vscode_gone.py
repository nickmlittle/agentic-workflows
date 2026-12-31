"""Updating a laptop that had ae's VS Code support, which is gone: the extension is taken out, and what was saved
about VS Code still reads."""

import os
import subprocess
import sys

import pytest

from ae import agents, process, settings, terminals
from ae import setup as laptop_setup
from ae.errors import AeError
from ae.settings import Settings
from ae.terminals import vscode_gone

OURS = "agentic-workflows.ae"


class Code:
    """VS Code's `code` command."""

    def __init__(self, monkeypatch, *extensions):
        self.extensions, self.calls, self.refuses, self.breaks = list(extensions), [], False, False
        monkeypatch.setattr(vscode_gone, "_program", lambda: "code")
        monkeypatch.setattr(process, "run", self.run)

    def run(self, args, **_):
        self.calls.append(args[1:])
        if self.breaks:
            raise process.NoAnswer("code didn't answer within 30 seconds.")
        if args[1] == "--uninstall-extension" and not self.refuses:
            self.extensions.remove(args[2])
        return subprocess.CompletedProcess(args, 0, "".join(f"{one}\n" for one in self.extensions), "")


@pytest.fixture(autouse=True)
def own(home):
    return home


def had_it():
    """As the extension leaves it, once it has run."""
    (settings.data_dir() / "vscode").mkdir(parents=True)


def opened(name="shop-1", status=agents.WORKING, window=None):
    window = window or f"w/t/{os.getpid()}/"  # one that still runs
    agents.folder().mkdir(parents=True, exist_ok=True)
    agents._save(agents.Agent(name, str(settings.data_dir()), str(settings.data_dir()), "claude", "vscode",
                              window=window, status=status, run="1"))


def ended():
    """The number of a process that has ended."""
    one = subprocess.Popen([sys.executable, "-c", ""])
    one.wait()
    return one.pid


def removed():
    said = []
    vscode_gone.remove(said.append)
    return "\n".join(said)


def test_updating_takes_the_extension_out_of_vs_code(monkeypatch):
    had_it()
    code = Code(monkeypatch, "ms-python.python", OURS)

    said = removed()

    assert code.extensions == ["ms-python.python"]
    assert "Took the ae extension out of VS Code." in said
    assert not (settings.data_dir() / "vscode").exists()


def test_a_laptop_where_vs_code_was_chosen_but_never_opened_loses_the_extension_too(monkeypatch):
    settings.save_settings(Settings(tool="claude", terminal="vscode"))
    code = Code(monkeypatch, OURS)

    said = removed()

    assert code.extensions == []
    assert "ae setup" in said


def test_a_laptop_that_never_used_it_is_left_alone_and_hears_nothing(monkeypatch):
    code = Code(monkeypatch, OURS)

    assert removed() == ""
    assert code.calls == []


def test_one_that_is_gone_already_is_not_an_error(monkeypatch):
    had_it()
    code = Code(monkeypatch)

    assert removed() == ""
    assert code.calls == [["--list-extensions"]]


@pytest.mark.parametrize("how", ["refuses", "breaks", "missing"])
def test_when_it_cannot_be_taken_out_the_update_goes_on_and_says_how(monkeypatch, how):
    had_it()
    code = Code(monkeypatch, OURS)
    setattr(code, how, True)
    if how == "missing":
        monkeypatch.setattr(vscode_gone, "_program", lambda: None)

    assert "Extensions" in removed()
    assert (settings.data_dir() / "vscode").is_dir()  # so the next update tries again


def test_saved_settings_that_cannot_be_read_do_not_stop_an_update(monkeypatch):
    settings.settings_path().parent.mkdir(parents=True)
    settings.settings_path().write_text("{", encoding="utf-8")
    Code(monkeypatch)

    assert "Extensions" in removed()


def test_it_names_the_agents_that_were_left_in_vs_code(monkeypatch):
    had_it()
    Code(monkeypatch, OURS)
    opened("shop-1")
    opened("shop-2", status=agents.STOPPED)

    said = removed()

    assert "ae close" in said and "shop-1" in said and "shop-2" not in said


def test_an_agent_that_may_still_run_in_vs_code_is_not_opened_over(own):
    opened()

    with pytest.raises(AeError, match="can't tell whether shop-1 is still open") as refused:
        agents._must_be_closed(agents.get("shop-1"))

    assert "ae close" in refused.value.next_step
    assert agents.refresh(agents.get("shop-1")).status == agents.WORKING


@pytest.mark.parametrize("began", ["", "another time"])
def test_an_agent_from_vs_code_that_has_ended_counts_as_stopped(own, began):
    """Also when another program has its number by now, as after the laptop restarts."""
    pid = os.getpid() if began else ended()
    opened(window=f"w/t/{pid}/{began}")

    assert agents.refresh(agents.get("shop-1")).status == agents.STOPPED


def test_an_agent_that_still_runs_in_vs_code_is_not_taken_for_closed(own):
    """Or its worktree could be tidied away under it."""
    opened()

    with pytest.raises(AeError, match="can't|no longer works with") as refused:
        agents.close("shop-1")

    assert str(os.getpid()) in refused.value.next_step
    assert agents.get("shop-1").status == agents.WORKING


def test_once_its_tab_is_closed_it_can_be_closed_and_opened_again(own):
    opened(window=f"w/t/{ended()}/")

    agents.close("shop-1")

    assert agents.get("shop-1").status == agents.STOPPED
    agents._must_be_closed(agents.get("shop-1"))


def test_with_vs_code_still_chosen_nothing_opens_and_it_says_what_to_do(own):
    with pytest.raises(AeError, match="no longer opens agents in VS Code") as refused:
        terminals.get("vscode").get_ready()

    assert "ae setup" in refused.value.next_step


def test_setup_no_longer_offers_it():
    assert "vscode" not in terminals.NAMES
