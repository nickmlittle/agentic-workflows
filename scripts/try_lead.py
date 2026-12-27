"""Tries the page where you talk to a project's lead, with data of its own and made-up projects.

It opens the page in your browser. A real Claude Code answers, so each message takes a little of
your allowance. Your own projects, settings and tickets aren't read or changed, and the ae that's
installed stays as it is.

On a Mac or Windows, in this folder:

    uv run --no-project python scripts/try_lead.py

If programs may only run from one folder, use the Python of the ae that's installed there:

    & "D:\\Approved\\ae\\tools\\agentic-workflows\\Scripts\\python.exe" scripts\\try_lead.py

Press Ctrl-C to stop. Run it again and everything you said is still there. It's all in one folder,
"ae-try-lead", which it names at the start and which you can delete.

    --new            Forgets what was said, and begins with new made-up projects
    --folder DIR     Where programs may run, if it isn't the folder ae was installed with
    --uv FILE        This uv, and --python FILE this Python, 3.10 or newer
    --model NAME     Instead of Claude Code's own choice, such as haiku, which takes the least
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from try_sessions import REPO, WINDOWS, find_uv, remembered

PORT = 8237  # not ae's own, so the browser keeps nothing of the two together

README = "# Tide tables\n\nShows when the tide is high and low, for the harbours you choose.\n"
CODE = '''def next_high(times, now):
    """The first high tide after now."""
    return times[0]
'''
TICKETS = (
    ("The next tide is wrong in the afternoon", "It always shows the first tide of the day.", "bug", "high"),
    ("Wind beside the tide", "Show the wind.", "feature", "medium"),
    ("A map of harbours", "Show all harbours on a map.", "feature", "low"),
)


def main() -> int:
    asked = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, usage=argparse.SUPPRESS
    )
    asked.add_argument("--new", action="store_true")
    asked.add_argument("--folder")
    asked.add_argument("--uv")
    asked.add_argument("--python")
    asked.add_argument("--model", default="")
    asked.add_argument("--here", help=argparse.SUPPRESS)
    options = asked.parse_args()
    return try_it(Path(options.here), options) if options.here else set_up(options)


def set_up(options) -> int:
    told = remembered()
    folder = options.folder or told.get("folder")
    uv = options.uv or told.get("uv") or find_uv(folder)
    if not uv:
        print("There's no uv here. Say where it is with --uv.")
        return 1
    own = Path(folder or tempfile.gettempdir(), "ae-try-lead")
    if options.new and own.exists():
        for name in ("data", "settings", "projects"):  # only what this made
            shutil.rmtree(own / name, ignore_errors=True)
    own.mkdir(parents=True, exist_ok=True)
    print(f"Everything is kept in {own}, which you can delete afterwards.")
    env = {name: value for name, value in os.environ.items() if name != "VIRTUAL_ENV"}
    if folder:
        env.update(UV_CACHE_DIR=str(Path(folder, "cache")), UV_PYTHON_INSTALL_DIR=str(Path(folder, "python")))
    python = options.python or told.get("python") or ">= 3.10"
    ours = own / "python" / ("Scripts/python.exe" if WINDOWS else "bin/python")
    steps = [["pip", "install", "--quiet", "--python", str(ours), "--no-binary", "claude-agent-sdk",
              "--reinstall-package", "agentic-workflows", str(REPO)]]
    if not ours.exists():
        steps.insert(0, ["venv", "--quiet", "--clear", "--python", python, str(own / "python")])
        print("Getting ready. This takes a minute the first time.", flush=True)
    for step in steps:
        if subprocess.run([str(uv), *step], env=env).returncode:
            print("uv couldn't get it ready. What it said is above.")
            return 1
    env.update(AE_CONFIG_DIR=str(own / "settings"), AE_DATA_DIR=str(own / "data"))
    inner = subprocess.Popen(
        [str(ours), str(Path(__file__).resolve()), "--here", str(own), "--model", options.model], env=env
    )
    while True:
        try:
            return inner.wait()
        except KeyboardInterrupt:  # it was told too, and first ends the agents it started
            continue


def try_it(own: Path, options) -> int:
    from ae.commands import app
    from ae.errors import AeError

    # Never the owner's own, whatever this was started with.
    os.environ.update(AE_CONFIG_DIR=str(own / "settings"), AE_DATA_DIR=str(own / "data"))
    try:
        make_projects(own, options.model)
        if app.open_another():
            print("It's running already, so this opened its page once more.")
        else:
            app.run(PORT)
    except AeError as error:
        print(f"{error} {error.next_step}".strip())
        return 1
    return 0


def make_projects(own: Path, model: str) -> None:
    from ae import tickets
    from ae.service.store import Store
    from ae.settings import Choice, ProjectSettings, Settings, ToolSettings, project_path, save_project, save_settings

    kept = ToolSettings(everyday=Choice(model=model)) if model else ToolSettings()
    save_settings(Settings(tool="claude", projects_folder=str(own / "projects"), tools={"claude": kept}))
    if project_path("tide-tables").exists():
        return
    folder = own / "projects" / "tide-tables"
    (folder / "src").mkdir(parents=True, exist_ok=True)
    (folder / "README.md").write_text(README, encoding="utf-8")
    (folder / "src" / "tides.py").write_text(CODE, encoding="utf-8")
    if shutil.which("git"):
        subprocess.run(["git", "init", "--quiet", str(folder)], stdout=subprocess.DEVNULL)
    save_project("tide-tables", ProjectSettings())
    store = tickets.open_store("tide-tables", ProjectSettings())
    for title, text, kind, priority in TICKETS:
        store.new(tickets.Draft(title, text=text, type=kind, priority=priority))
    (own / "data" / "service").mkdir(parents=True, exist_ok=True)
    kept_by_ae = Store(own / "data" / "service" / "ae.db")
    try:
        kept_by_ae.make_project("house-move", once="house-move")
    finally:
        kept_by_ae.close()


if __name__ == "__main__":
    raise SystemExit(main())
