import json
import os
import subprocess
import sys

import pytest

from ae.errors import AeError

NOT_BUILT = [
    ["setup"],
    ["setup", "--defaults"],
    ["list"],
    ["open", "fix-login", "--ticket", "12", "--role", "reviewer", "--level", "risky"],
    ["send", "fix-login", "hello"],
    ["wait", "fix-login", "other", "--timeout", "5"],
    ["focus", "fix-login"],
    ["close", "fix-login"],
    ["finish", "fix-login"],
    ["hook", "done"],
    ["ticket", "list"],
    ["ticket", "show", "12"],
    ["ticket", "new", "Fix the login"],
    ["ticket", "comment", "12", "Started"],
    ["ticket", "status", "12", "ready"],
    ["ticket", "link", "12"],
]
FOR_AGENTS = [args for args in NOT_BUILT if args[0] not in ("setup", "hook")]


@pytest.mark.parametrize("args", NOT_BUILT, ids=" ".join)
def test_a_command_not_built_yet_says_so_and_fails(ae, args):
    result = ae(*args)

    assert result.exit_code == 1
    assert "isn't built yet" in result.stderr
    assert result.stdout == ""


@pytest.mark.parametrize("args", FOR_AGENTS, ids=" ".join)
def test_agents_get_the_reason_as_json(ae, args):
    result = ae(*args, "--json")

    assert result.exit_code == 1
    assert "isn't built yet" in json.loads(result.stdout)["error"]


def test_help_lists_every_command_in_the_design(ae):
    result = ae("help")

    assert result.exit_code == 0
    for name in (
        "setup doctor start task review list open send wait focus close finish ticket hook"
    ).split():
        assert f" {name} " in result.output


def test_roles_and_levels_are_checked(ae):
    assert ae("open", "x", "--role", "boss").exit_code == 2
    assert ae("open", "x", "--level", "extreme").exit_code == 2


def test_a_refusal_says_what_to_do_next(ae, monkeypatch):
    def refuse(*_):
        raise AeError("The door is shut.", "Knock first.")

    monkeypatch.setattr("ae.commands.not_built", refuse)

    result = ae("list")
    assert result.stderr == "The door is shut.\nKnock first.\n"
    result = ae("list", "--json")
    assert json.loads(result.stdout) == {
        "error": "The door is shut.",
        "next_step": "Knock first.",
    }


def test_broken_settings_are_explained_without_a_traceback(ae, home):
    folder = home / ".config" / "ae"
    folder.mkdir(parents=True)
    (folder / "config.json").write_text("{oops", encoding="utf-8")

    result = ae("doctor")

    assert result.exit_code == 1
    assert "Can't read" in result.stderr


def test_symbols_can_be_printed_when_output_goes_to_a_file(home):
    """Windows would otherwise use an old alphabet that has no tick in it."""
    environment = {**os.environ, "PYTHONIOENCODING": "cp1252"}

    done = subprocess.run(
        [sys.executable, "-m", "ae.cli", "doctor"], capture_output=True, env=environment
    )

    assert done.returncode == 0, done.stderr
    assert "✅ git" in done.stdout.decode("utf-8")
