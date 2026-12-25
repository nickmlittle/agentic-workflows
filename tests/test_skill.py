"""The ae-lead skill: adding it to an AI tool, and what it may say."""

import re

import pytest
import typer.main
from standins import StandInTool

from ae import skill
from ae.cli import app
from ae.errors import AeError
from ae.settings import data_dir

ROLES = {"developer.md", "designer.md", "reviewer.md"}  # what `ae` tells an agent to read
FILES = {"SKILL.md", "shape.md", "right.html", *ROLES}
TEXTS = {name for name in FILES if name.endswith(".md")}
SHIPPED = {path.name: path.read_text(encoding="utf-8") for path in skill.SOURCE.iterdir()}


@pytest.fixture
def tool():
    """One that doesn't have the skill yet."""
    return StandInTool()


@pytest.fixture
def folder(tool):
    return tool.skill_folder / "ae-lead"


@pytest.fixture
def newer(monkeypatch, tmp_path):
    """What an upgrade of ae brings: a changed file, a new one, and one gone."""

    def upgrade():
        source = tmp_path / "newer"
        source.mkdir()
        for name, text in SHIPPED.items():
            if name != "designer.md":
                (source / name).write_text(text, encoding="utf-8")
        (source / "developer.md").write_text("Newer.", encoding="utf-8")
        (source / "tester.md").write_text("New.", encoding="utf-8")
        monkeypatch.setattr(skill, "SOURCE", source)

    return upgrade


def test_it_is_added_after_a_question_that_says_where(tool, folder):
    assert str(folder) in tool.setup_question()
    assert not folder.exists()

    tool.set_up()

    assert {name: (folder / name).read_text(encoding="utf-8") for name in SHIPPED} == SHIPPED
    assert set(SHIPPED) == FILES
    assert tool.setup_question() == ""


def test_nothing_else_in_the_tools_folder_changes(tool, folder):
    other = tool.skill_folder / "tech-lead" / "SKILL.md"
    other.parent.mkdir(parents=True)
    other.write_text("Mine.", encoding="utf-8")

    tool.set_up()

    assert other.read_text(encoding="utf-8") == "Mine."
    assert {path.name for path in tool.skill_folder.iterdir()} == {"tech-lead", "ae-lead"}


def test_an_agent_is_refused_until_it_is_added(tool, folder):
    with pytest.raises(AeError) as refusal:
        skill.path(tool, "developer")
    assert "ae setup" in refusal.value.next_step
    assert not folder.exists()

    tool.set_up()

    assert skill.path(tool, "developer") == folder / "developer.md"
    assert skill.path(tool, "lead") == folder / "SKILL.md"


def test_an_upgrade_reaches_the_next_agent_by_itself(tool, folder, newer):
    tool.set_up()
    newer()

    assert tool.setup_question() == ""
    assert skill.path(tool, "developer").read_text(encoding="utf-8") == "Newer."
    assert (folder / "tester.md").exists()
    assert not (folder / "designer.md").exists()


def test_an_upgrade_arrives_when_git_checked_ae_out_with_windows_line_endings(
    tool, monkeypatch, tmp_path
):
    source = tmp_path / "windows"
    source.mkdir()
    for name, text in SHIPPED.items():
        (source / name).write_bytes(text.replace("\n", "\r\n").encode())
    monkeypatch.setattr(skill, "SOURCE", source)
    tool.set_up()

    (source / "developer.md").write_bytes(b"Newer.\r\n")

    assert skill.path(tool, "developer").read_bytes() == b"Newer.\n"


@pytest.mark.parametrize("stops_after", range(4))
def test_one_that_stopped_half_way_is_completed(tool, folder, newer, monkeypatch, stops_after):
    tool.set_up()
    newer()
    really_write, left = skill.files.write, [stops_after]

    def write(path, text):
        if not left[0]:
            raise OSError("No space left")
        left[0] -= 1
        really_write(path, text)

    monkeypatch.setattr(skill.files, "write", write)
    with pytest.raises(AeError, match="No space left"):
        skill.path(tool, "developer")
    monkeypatch.setattr(skill.files, "write", really_write)

    assert skill.path(tool, "developer").read_text(encoding="utf-8") == "Newer."
    assert (folder / "tester.md").exists()


@pytest.mark.parametrize("stops_after", range(len(FILES) + 3))  # and three times its mark
def test_a_first_time_that_stopped_half_way_is_completed(tool, folder, monkeypatch, stops_after):
    really_write, left = skill.files.write, [stops_after]

    def write(path, text):
        if not left[0]:
            raise OSError("No space left")
        left[0] -= 1
        really_write(path, text)

    monkeypatch.setattr(skill.files, "write", write)
    with pytest.raises(AeError):
        tool.set_up()
    monkeypatch.setattr(skill.files, "write", really_write)

    if tool.setup_question():
        tool.set_up()
    skill.path(tool, "lead")
    assert {name: (folder / name).read_text(encoding="utf-8") for name in SHIPPED} == SHIPPED


def test_one_that_stopped_half_way_is_completed_by_an_even_newer_ae(
    tool, folder, monkeypatch, tmp_path
):
    tool.set_up()
    source = tmp_path / "newer"
    skill.shutil.copytree(skill.SOURCE, source)
    monkeypatch.setattr(skill, "SOURCE", source)
    really_write = skill.files.write
    for name in FILES:
        (source / name).write_text("Second.", encoding="utf-8")

    def write(path, text):
        if any((folder / name).read_text(encoding="utf-8") == "Second." for name in FILES):
            raise OSError("No space left")
        really_write(path, text)

    monkeypatch.setattr(skill.files, "write", write)
    with pytest.raises(AeError):
        skill.path(tool, "lead")
    monkeypatch.setattr(skill.files, "write", really_write)
    for name in FILES:
        (source / name).write_text("Third.", encoding="utf-8")
    skill.path(tool, "lead")

    assert {(folder / name).read_text(encoding="utf-8") for name in FILES} == {"Third."}


def test_what_a_stopped_ae_left_behind_is_not_a_change(tool, folder, newer):
    tool.set_up()
    (folder / "tmpab12.tmp").write_text("Half a fi", encoding="utf-8")
    newer()

    assert skill.path(tool, "developer").read_text(encoding="utf-8") == "Newer."


def test_what_the_owner_changed_is_left_alone(tool, folder, newer):
    tool.set_up()
    (folder / "developer.md").write_text("My way.", encoding="utf-8")
    (folder / "extra.md").write_text("Mine.", encoding="utf-8")
    newer()

    assert tool.setup_question() == ""
    assert skill.path(tool, "developer").read_text(encoding="utf-8") == "My way."
    assert (folder / "extra.md").read_text(encoding="utf-8") == "Mine."
    assert (folder / "designer.md").exists()


def test_a_file_that_is_gone_from_a_changed_one_is_reported(tool, folder):
    tool.set_up()
    (folder / "SKILL.md").write_text("My way.", encoding="utf-8")
    (folder / "developer.md").unlink()

    with pytest.raises(AeError, match="developer.md"):
        skill.path(tool, "developer")


def test_what_the_system_leaves_in_a_folder_is_not_a_change(tool, folder, newer):
    tool.set_up()
    (folder / ".DS_Store").write_bytes(b"\0\xff")
    newer()

    assert skill.path(tool, "developer").read_text(encoding="utf-8") == "Newer."


def test_a_folder_ae_did_not_make_is_kept_elsewhere(tool, folder):
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text("Someone else's.", encoding="utf-8")

    with pytest.raises(AeError):
        skill.path(tool, "lead")
    question = tool.setup_question()
    tool.set_up()

    kept = data_dir() / "replaced" / "ae-lead"
    assert str(kept) in question
    assert (kept / "SKILL.md").read_text(encoding="utf-8") == "Someone else's."
    assert (folder / "SKILL.md").read_text(encoding="utf-8") == SHIPPED["SKILL.md"]


def test_what_was_kept_before_is_not_overwritten(tool, folder):
    for text in ("One.", "Two."):
        if folder.exists():
            skill.shutil.rmtree(folder)
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(text, encoding="utf-8")
        tool.set_up()

    replaced = data_dir() / "replaced"
    kept = {path.name: (path / "SKILL.md").read_text(encoding="utf-8") for path in replaced.iterdir()}
    assert kept == {"ae-lead": "One.", "ae-lead-2": "Two."}


def test_a_folder_that_cannot_be_written_is_reported(tool):
    tool.skill_folder.parent.mkdir(parents=True)
    tool.skill_folder.write_text("A file.", encoding="utf-8")

    with pytest.raises(AeError):
        tool.set_up()


def test_an_ai_tool_cannot_start_it_by_itself():
    top = SHIPPED["SKILL.md"].split("---")[1]
    assert "\nname: ae-lead\n" in top
    assert "\ndisable-model-invocation: true\n" in top


@pytest.mark.parametrize("name", sorted(FILES))
def test_it_names_no_ai_tool_or_terminal(name):
    named = re.findall(r"claude|copilot|codex|cmux|vs ?code|opus|sonnet", SHIPPED[name], re.I)
    assert named == []


@pytest.mark.parametrize("name", sorted(TEXTS))
def test_every_ae_command_it_gives_exists(name):
    commands = typer.main.get_command(app).commands
    given = re.findall(r"(?:^|`|\| )ae ([a-z][^`\n]*)", SHIPPED[name], re.M)
    assert given or name == "reviewer.md"
    for line in given:
        # What's in quotes is text, and may hold anything.
        words = re.sub(r'"[^"]*"', "TEXT", line).split()
        command = commands[words.pop(0)]
        if words and hasattr(command, "commands"):
            command = command.commands[words.pop(0)]
        options = {option for param in command.params for option in param.opts}
        assert {word for word in words if word.startswith("--")} <= options, line


@pytest.mark.parametrize("name", sorted(FILES))
def test_the_files_it_points_to_are_there(name):
    assert set(re.findall(r"`([\w-]+\.md)`", SHIPPED[name])) <= FILES


def test_the_developer_is_told_where_the_page_to_fill_in_is():
    assert "`right.html`, beside this file" in SHIPPED["developer.md"]


def test_the_lead_is_told_about_every_file_that_is_not_a_roles():
    assert TEXTS - ROLES - {"SKILL.md"} <= set(re.findall(r"`([\w-]+\.md)`", SHIPPED["SKILL.md"]))
