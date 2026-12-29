import json
import os
from pathlib import Path

import pytest

from ae import files
from ae.errors import AeError
from ae.settings import (
    Choice,
    ProjectSettings,
    Settings,
    ToolSettings,
    config_dir,
    data_dir,
    load_project,
    load_settings,
    project_notes_path,
    save_project,
    save_settings,
)

OLD = {"repos_root": "~/Code", "editor": "vim", "warp": {"enabled": False}}


@pytest.fixture
def config(home):
    folder = home / ".config" / "ae"
    folder.mkdir(parents=True)
    return folder / "config.json"


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def backups(config):
    return sorted(path.name for path in config.parent.glob("config.old*"))


def test_files_are_in_the_same_place_on_every_system(home):
    assert config_dir() == home / ".config" / "ae"
    assert data_dir() == home / ".local" / "share" / "ae"


def test_folders_can_be_moved_for_testing(monkeypatch, tmp_path):
    monkeypatch.setenv("AE_CONFIG_DIR", str(tmp_path / "c"))
    monkeypatch.setenv("AE_DATA_DIR", str(tmp_path / "d"))

    assert (config_dir(), data_dir()) == (tmp_path / "c", tmp_path / "d")


def test_defaults_before_setup(home):
    settings = load_settings()

    assert not settings.is_set_up
    assert settings.projects_path == home / "Projects"
    assert settings.agents_at_once == 3
    tool = settings.for_tool("claude")
    assert tool.everyday == Choice(model="auto", effort="auto")
    assert tool.risky == Choice(model="auto", effort="high")
    assert tool.reviews == Choice()  # by the level
    assert tool.permissions == "ask"


def test_settings_come_back_as_saved(home):
    settings = Settings(
        tool="copilot",
        terminal="vscode",
        projects_folder="~/Código",
        agents_at_once=2,
        tools={"copilot": ToolSettings(risky=Choice("big", "max"), permissions="auto")},
    )

    save_settings(settings)

    assert load_settings() == settings
    assert load_settings().is_set_up
    assert load_settings().projects_path == home / "Código"


def test_reading_an_old_file_carries_the_projects_folder_and_changes_nothing(home, config):
    write(config, OLD)
    before = config.read_bytes()

    settings = load_settings()

    assert settings.projects_path == home / "Code"
    assert not settings.is_set_up
    assert config.read_bytes() == before
    assert backups(config) == []


def test_saving_over_an_old_file_backs_it_up(config):
    write(config, OLD)
    before = config.read_bytes()

    save_settings(load_settings())

    assert load_settings().projects_folder == "~/Code"
    assert backups(config) == ["config.old.json"]
    assert (config.parent / "config.old.json").read_bytes() == before


def test_a_backup_is_never_overwritten(config):
    (config.parent / "config.old.json").write_text("earlier", encoding="utf-8")
    write(config, OLD)

    save_settings(load_settings())

    assert (config.parent / "config.old.json").read_text(encoding="utf-8") == "earlier"
    assert backups(config) == ["config.old.2.json", "config.old.json"]


def test_saving_again_makes_no_more_backups(config):
    write(config, OLD)
    save_settings(load_settings())
    save_settings(load_settings())

    assert backups(config) == ["config.old.json"]


def test_a_file_saved_by_a_windows_editor_can_be_read(config):
    config.write_bytes(b"\xef\xbb\xbf" + json.dumps(OLD).encode("utf-8"))

    assert load_settings().projects_folder == "~/Code"


@pytest.mark.parametrize(
    ("content", "said"),
    [
        ("{oops", "config.json"),
        ("[]", "config.json"),
        ('{"version": 99}', "newer"),
        ('{"version": 1, "agents_at_once": "three"}', "agents_at_once"),
        ('{"version": 1, "agents_at_once": true}', "agents_at_once"),
        ('{"version": 1, "agents_at_once": 0}', "agents_at_once"),
        ('{"version": 1, "projects_folder": ""}', "projects_folder"),
        ('{"version": 1, "tools": []}', "tools"),
        ('{"version": 1, "tools": {"claude": 1}}', "tools.claude"),
        ('{"version": 1, "tools": {"claude": {"permissions": "none"}}}', "permissions"),
        ('{"version": 1, "tools": {"claude": {"risky": {"effort": 3}}}}', "risky.effort"),
    ],
)
def test_a_broken_file_is_explained_and_left_alone(config, content, said):
    config.write_text(content, encoding="utf-8")

    with pytest.raises(AeError) as error:
        load_settings()

    assert said in str(error.value)
    assert str(config) in f"{error.value} {error.value.next_step}"
    assert config.read_text(encoding="utf-8") == content


def test_permissions_that_skip_all_checks_cannot_be_saved(config):
    with pytest.raises(AeError):
        save_settings(Settings(tools={"claude": ToolSettings(permissions="skip")}))

    assert not config.exists()


def test_a_failed_save_leaves_the_settings_as_they_were(config, monkeypatch):
    save_settings(Settings(tool="claude"))

    def broken(*_):
        raise OSError("disk full")

    monkeypatch.setattr("os.replace", broken)
    with pytest.raises(AeError, match="disk full"):
        save_settings(Settings(tool="codex"))

    monkeypatch.undo()
    assert json.loads(config.read_text(encoding="utf-8"))["tool"] == "claude"
    assert [path.name for path in config.parent.iterdir()] == ["config.json"]


def test_a_project_not_asked_about_yet_has_no_settings():
    assert load_project("shop") is None


def test_project_defaults_are_the_careful_ones():
    settings = ProjectSettings()

    assert settings.tickets == "files"
    assert settings.copy_env_files is False
    assert settings.install_dependencies is True
    assert settings.lead_may_merge_small_fixes is False


def test_project_settings_come_back_as_saved(home):
    settings = ProjectSettings(
        tickets="github", tickets_repo="someone/shop-tickets", check_command="make test"
    )

    save_project("shop", settings)

    assert load_project("shop") == settings
    assert (home / ".config" / "ae" / "projects" / "shop.json").is_file()
    assert project_notes_path("shop") == home / ".config" / "ae" / "projects" / "shop.md"


def test_project_settings_are_checked(home):
    path = home / ".config" / "ae" / "projects" / "shop.json"
    write(path, {"tickets": "jira"})

    with pytest.raises(AeError, match="tickets"):
        load_project("shop")


@pytest.mark.parametrize("name", ["", ".", "..", "../shop", "a/b", "a\\b", "C:shop"])
def test_a_project_name_cannot_reach_another_folder(name):
    with pytest.raises(AeError):
        save_project(name, ProjectSettings())
    with pytest.raises(AeError):
        load_project(name)


def test_a_file_is_swapped_for_the_new_one_and_never_written_over(tmp_path):
    """So whoever reads it, or is ended while writing it, always has all of the one or of the other."""
    file, same = tmp_path / "file", tmp_path / "same"
    file.write_text("before", encoding="utf-8")
    os.link(file, same)
    files.write(file, "after")
    assert (file.read_text(encoding="utf-8"), same.read_text(encoding="utf-8")) == ("after", "before")


def test_a_level_left_alone_gets_its_usual_model_and_its_reviews_go_by_it():
    plain = Settings()

    assert [plain.choice("claude", level) for level in ("everyday", "risky")] == [
        Choice("sonnet", "medium"), Choice("opus", "high")]
    assert plain.choice("claude", "everyday", review=True) == Choice("sonnet", "medium")
    assert plain.choice("claude", "risky", review=True) == Choice("opus", "high")
    assert plain.choice("codex", "everyday") == Choice()
    assert plain.choice("codex", "everyday", review=True) == Choice("gpt-6.2-sol", "medium")
    assert plain.choice("codex", "risky", review=True) == Choice("gpt-6.3-astra", "medium")


def test_what_was_saved_before_levels_and_not_touched_means_the_same_as_unset():
    kept = Settings(tools={"claude": ToolSettings(reviews=Choice(effort="high"))})

    assert kept.choice("claude", "everyday", review=True) == Choice("sonnet", "medium")


def test_what_the_owner_chose_for_reviews_or_a_level_counts():
    kept = Settings(tools={"claude": ToolSettings(everyday=Choice("haiku"), reviews=Choice("fable"))})

    assert kept.choice("claude", "everyday") == Choice("haiku", "medium")
    assert kept.choice("claude", "everyday", review=True) == Choice("fable", "medium")
