"""Since 2.54 git also runs hooks that its settings name, whatever the folder for hooks is. An agent can't have ae
itself run one of those either. An older git runs none anyway, so these look at what ae tells git."""

import pytest

from ae import process
from ae.errors import AeError
from ae.worktrees import _without_hooks

# What writes something, and so can run a hook. ae does the rest too often to list, and that only looks.
WRITES = ("status", "merge", "add", "commit", "checkout", "remove")


def test_ae_switches_off_every_one_wherever_an_agent_has_been(world, git, commit, monkeypatch):
    world.at("merge")
    folder, asked, really = world.folder, [], process._execute
    for name in ("share.it", "Check"):
        git("config", f"hook.{name}.event", "post-merge", cwd=folder)
        git("config", f"hook.{name}.command", "true", cwd=folder)

    def execute(args, cwd, *rest):
        if args[0] == "git" and set(WRITES) & set(args) and (cwd == folder or str(folder) in args):
            asked.append(args)
        return really(args, cwd, *rest)

    monkeypatch.setattr(process, "_execute", execute)
    commit(world.repo, "new.txt")
    for _ in range(2):  # what's new on main comes in first, and then it's asked again
        world.answer("merge", "yes")
        world.goes_on()

    assert world.work.task["state"] == "done" and not folder.exists()
    assert {word for args in asked for word in args} >= {"status", "merge", "remove"}
    for args in asked:
        assert {"core.hooksPath=/dev/null", "hook.share.it.enabled=false", "hook.Check.enabled=false"} <= set(args), args


def test_one_without_a_name_is_switched_off_too(repo):
    with (repo / ".git" / "config").open("a", encoding="utf-8") as file:
        file.write('[hook ""]\n\tevent = post-commit\n\tcommand = true\n[hook]\n\tjobs = 2\n')
    off = _without_hooks(repo)
    assert "hook..enabled=false" in off and not any("jobs" in one for one in off)


@pytest.mark.parametrize("name", [b"a=b", b"caf\xe9"])
def test_with_one_that_cannot_be_switched_off_ae_runs_nothing_there(repo, name):
    """git takes what's before the first = for the setting's name, and ae can't write what isn't UTF-8."""
    with (repo / ".git" / "config").open("ab") as file:
        file.write(b'[hook "' + name + b'"]\n\tevent = post-commit\n\tcommand = true\n')
    with pytest.raises(AeError, match="switch off"):
        _without_hooks(repo)
