"""Settings and project settings, kept on the laptop in the same place on every system.

Reading never writes. An old version's file is read for its projects folder, and is
backed up only when new settings are saved over it.
"""

from __future__ import annotations

import json
import os
import tempfile
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path
from typing import Any

from ae.errors import AeError

VERSION = 1
AUTO = "auto"  # leave the choice of model or effort to the AI tool

ALLOWED = {
    "permissions": ("ask", "auto"),
    # Who reviews, the first first, and what happens when that one is out of usage.
    "reviewers": ("codex,claude", "claude,codex"),
    "review_out": ("next", "wait"),
    "tickets": ("files", "github"),
}


@dataclass(frozen=True)
class Choice:
    """Which model does a kind of work, and how hard it thinks."""

    model: str = AUTO
    effort: str = AUTO


@dataclass(frozen=True)
class ToolSettings:
    everyday: Choice = Choice()
    risky: Choice = Choice(effort="high")
    reviews: Choice = Choice()  # left like this, a review goes by the level of the work
    permissions: str = "ask"


# What a level gets from a tool while its own choice is left alone. Other tools choose for themselves.
USUAL = {"claude": {"everyday": Choice("sonnet", "medium"), "risky": Choice("opus", "high")}}
# And for its review, where that's another.
USUAL_REVIEWS = {"codex": {"everyday": Choice("gpt-6.2-sol", "medium"), "risky": Choice("gpt-6.3-astra", "medium")}}
# How reviews were set before they went by the level. It's in saved settings that nobody touched.
OLD_REVIEWS = Choice(effort="high")


@dataclass(frozen=True)
class Settings:
    tool: str = ""
    terminal: str = ""
    projects_folder: str = "~/Projects"
    agents_at_once: int = 3
    tools: dict[str, ToolSettings] = field(default_factory=dict)
    reviewers: str = "codex,claude"
    review_out: str = "next"

    @property
    def is_set_up(self) -> bool:
        return bool(self.tool and self.terminal)

    @property
    def projects_path(self) -> Path:
        return Path(self.projects_folder).expanduser()

    def for_tool(self, name: str) -> ToolSettings:
        return self.tools.get(name, ToolSettings())

    def choice(self, tool: str, level: str, review: bool = False) -> Choice:
        """The model and effort for work of this level, or for its review."""
        kept = self.for_tool(tool)
        chosen: Choice = getattr(kept, level)
        usual = USUAL.get(tool, {}).get(level, Choice())
        if review and chosen == getattr(ToolSettings(), level):  # nothing was chosen for this level
            chosen, usual = Choice(), USUAL_REVIEWS.get(tool, {}).get(level, usual)
        model = usual.model if chosen.model == AUTO else chosen.model
        effort = usual.effort if chosen.effort == AUTO else chosen.effort
        if review and kept.reviews != OLD_REVIEWS:  # what's set for reviews counts over the level, part by part
            model = model if kept.reviews.model == AUTO else kept.reviews.model
            effort = effort if kept.reviews.effort == AUTO else kept.reviews.effort
        return Choice(model, effort)


@dataclass(frozen=True)
class ProjectSettings:
    tickets: str = "files"
    tickets_repo: str = ""  # owner/name, when tickets are GitHub Issues
    check_command: str = ""
    copy_env_files: bool = False
    install_dependencies: bool = True
    lead_may_merge_small_fixes: bool = False
    local_main: str = ""  # this laptop's own main branch, when work stays here and is never pushed
    page_command: str = ""  # starts its page with made-up data, for a picture of it
    page_address: str = ""  # where that answers, such as http://127.0.0.1:8000/
    page_files: str = ""  # what it needs to start, with a comma between: nothing else of the project goes to it
    page_setup: str = ""  # fetches what its page needs. Only the owner runs it, in `ae screens set-up`
    # For a walkthrough's pictures where there's no Docker: see `ae.service.pictures`.
    page_listen: str = ""  # how the command takes its address and port, such as --host {address} --port {port}
    page_data: str = ""  # which files are the owner's data, with a comma between: a practice copy of them is used


def config_dir() -> Path:
    return _folder("AE_CONFIG_DIR", "~/.config/ae")


def data_dir() -> Path:
    return _folder("AE_DATA_DIR", "~/.local/share/ae")


def settings_path() -> Path:
    return config_dir() / "config.json"


def project_path(project: str) -> Path:
    return config_dir() / "projects" / f"{_project_name(project)}.json"


def project_notes_path(project: str) -> Path:
    return project_path(project).with_name(f"{project}.md")


def handover_path(project: str) -> Path:
    """What a lead leaves for the next one. Not .md, as that could be another project's notes."""
    return project_path(project).with_name(f"{project}.handover.txt")


def tickets_dir(project: str) -> Path:
    return data_dir() / "tickets" / _project_name(project)


def load_settings() -> Settings:
    path = settings_path()
    data = _read(path)
    if data is None:
        return Settings()
    if _is_old(data):
        folder = data.get("repos_root")
        if isinstance(folder, str) and folder:
            return Settings(projects_folder=folder)
        return Settings()
    if data["version"] != VERSION:
        raise AeError(f"{path} was saved by a newer ae.", "Upgrade ae and try again.")
    return _build(Settings, data, path)


def save_settings(settings: Settings) -> None:
    data = asdict(settings)
    path = settings_path()
    _build(Settings, data, path)
    _back_up_old(path)
    _write(path, {"version": VERSION, **data})


def load_project(project: str) -> ProjectSettings | None:
    """The project's settings, or None if its questions haven't been answered yet."""
    path = project_path(project)
    data = _read(path)
    return None if data is None else _build(ProjectSettings, data, path)


def save_project(project: str, settings: ProjectSettings) -> None:
    path = project_path(project)
    data = asdict(settings)
    _build(ProjectSettings, data, path)
    _write(path, data)


def _folder(variable: str, default: str) -> Path:
    return Path(os.environ.get(variable) or default).expanduser()


def _project_name(name: str) -> str:
    if name in ("", ".", "..") or any(character in name for character in "/\\:"):
        raise AeError(f"{name!r} isn't a project name.", "Use the name of the repo's folder.")
    return name


def _is_old(data: dict[str, Any]) -> bool:
    return "version" not in data


def _read(path: Path) -> dict[str, Any] | None:
    try:
        # utf-8-sig, because some Windows editors start a file with a hidden mark.
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as error:
        raise AeError(f"Can't read {path}: {error}", "Fix the file, or move it away.") from error
    if not isinstance(data, dict):
        raise AeError(f"{path} should hold settings in {{ }}.", "Fix the file, or move it away.")
    return data


def _write(path: Path, data: dict[str, Any]) -> None:
    """Write beside the file, then swap it in, so a failure never leaves half a file."""
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
        with os.fdopen(handle, "w", encoding="utf-8", newline="\n") as file:
            file.write(text)
        os.replace(temporary, path)
    except OSError as error:
        if temporary:
            Path(temporary).unlink()
        raise AeError(f"Can't save {path}: {error}") from error


def _back_up_old(path: Path) -> None:
    try:
        data = _read(path)
        if data is None or not _is_old(data):
            return
        content = path.read_bytes()
        count = 1
        while True:
            name = "config.old.json" if count == 1 else f"config.old.{count}.json"
            try:
                with (path.parent / name).open("xb") as backup:
                    backup.write(content)
                return
            except FileExistsError:
                count += 1
    except OSError as error:
        raise AeError(f"Can't back up {path}: {error}", "Nothing was changed.") from error


def _build(kind: Any, data: Any, path: Path, prefix: str = "") -> Any:
    """Make a settings object from a file's contents, naming anything that's wrong."""

    def wrong(name: str, expected: str) -> AeError:
        where = f"{prefix}{name}".rstrip(".")
        return AeError(f"{where} should be {expected}.", f"Fix it in {path}.")

    if not isinstance(data, dict):
        raise wrong("", "settings in { }")
    default = kind()
    values = {}
    for item in fields(kind):
        name = item.name
        if name not in data:
            continue
        value, usual = data[name], getattr(default, name)
        if name == "tools":
            if not isinstance(value, dict):
                raise wrong(name, "settings in { }")
            value = {
                tool: _build(ToolSettings, chosen, path, f"tools.{tool}.")
                for tool, chosen in value.items()
            }
        elif isinstance(usual, Choice):
            value = _build(Choice, value, path, f"{prefix}{name}.")
        elif type(value) is not type(usual):
            expected = {str: "text", int: "a whole number", bool: "true or false"}
            raise wrong(name, expected[type(usual)])
        elif name in ALLOWED and value not in ALLOWED[name]:
            raise wrong(name, " or ".join(ALLOWED[name]))
        elif name == "agents_at_once" and value < 1:
            raise wrong(name, "1 or more")
        elif name == "projects_folder" and not value.strip():
            raise wrong(name, "a folder")
        values[name] = value
    return kind(**values)
