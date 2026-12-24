"""The commands from before the design, which stay until the menu replaces them."""

import json
from dataclasses import replace

import pytest

from ae.settings import load_settings, save_settings


def old_settings(home, **values):
    folder = home / ".config" / "ae"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "config.json").write_text(json.dumps(values), encoding="utf-8")


def test_ctx_describes_the_repo(ae, repo, monkeypatch):
    monkeypatch.chdir(repo)
    (repo / "new.txt").write_text("x", encoding="utf-8")

    result = ae("ctx")

    assert result.exit_code == 0
    assert "Repo:        shop" in result.output
    assert "Branch:      main" in result.output
    assert "?? new.txt" in result.output


def test_doctor_checks_the_chosen_editor(ae, home):
    old_settings(home, editor="no-such-editor")

    result = ae("doctor")

    assert result.exit_code == 0
    assert "no-such-editor CLI missing" in result.output


def test_clean_removes_a_worktree_the_old_version_made(ae, home, repo, git):
    old_settings(home, repos_root=str(repo.parent), worktree_dir_name=".claude")
    worktree = repo / ".claude" / "worktrees" / "fix"
    git("worktree", "add", str(worktree), "-b", "fix", cwd=repo)

    result = ae("clean", input="1\ny\n")

    assert result.exit_code == 0, result.output
    assert not worktree.exists()


@pytest.mark.parametrize("command", ["start", "task", "review", "work"])
def test_the_rest_are_still_there(ae, command):
    result = ae(command, "--help")

    assert result.exit_code == 0
    assert "not built" not in result.output


def test_old_commands_keep_their_settings_once_new_ones_are_saved(ae, home):
    old_settings(home, editor="no-such-editor", repos_root="~/Code")
    save_settings(replace(load_settings(), tool="claude"))

    assert "no-such-editor CLI missing" in ae("doctor").output


def test_old_commands_follow_the_new_projects_folder(ae, home):
    old_settings(home, repos_root="~/Code")
    save_settings(replace(load_settings(), projects_folder="~/Elsewhere"))

    result = ae("clean")

    assert str(home / "Elsewhere") in result.output
