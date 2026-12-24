"""Use the control panel in a real terminal, by pressing keys.

    python scripts/panel_in_a_terminal.py
    python scripts/panel_in_a_terminal.py upgrade powershell -File install.ps1 -Yes

The first has made-up projects in a folder of its own, and stand-ins for the AI tool and the
terminal agents open in. The second opens the installed `ae`, and tries to upgrade it: before
the panel is closed, which must change nothing, and after. Both print what the screen showed.
See `a_terminal.py` for what they need.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import types
from contextlib import contextmanager
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
UP, DOWN, ENTER, ESC, BACKSPACE, CLOSE = "\x1b[A", "\x1b[B", "\r", "\x1b", "\x7f", "\x03"


def inside():
    """The panel, with someone waiting in it."""
    sys.path[:0] = [str(REPO / "tests"), str(REPO / "src")]
    from standins import StandInTerminal, StandInTool

    from ae import agents, terminals, tools
    from ae.cli import app
    from ae.commands import terminals as opening
    from ae.settings import ProjectSettings, Settings, save_project, save_settings

    for kind, module in ((tools, StandInTool()), (terminals, StandInTerminal())):
        built = types.ModuleType(f"{kind.__name__}.{module.name}")
        built.MODULE = lambda module=module: module
        sys.modules[built.__name__] = built
        kind.NAMES = (*kind.NAMES, module.name)
    tools.get("standin").set_up()
    agents.ENDS_WITHIN = 0
    save_settings(Settings("standin", "standin"))
    for name in ("harbor-shop", "tide-tables"):
        save_project(name, ProjectSettings(local_main="main", install_dependencies=False))

    def hear(name, event, **said):
        agent = agents.get(name)
        agents.hear(name, agent.run, tools.get("standin").report(event, said), agents.tick())

    opening.open_lead("tide-tables", print)
    hear("tide-tables-lead", "finished", said="Which harbour should open first?")
    opening.quick_task("harbor-shop", "Refund emails", print)
    hear("harbor-shop-refund-emails", "question", why="wants to run npm test")
    sys.argv = ["ae"]
    app()


@contextmanager
def a_folder():
    """One that's gone afterwards, if Windows lets it be removed."""
    folder = tempfile.mkdtemp()
    try:
        yield folder
    finally:
        shutil.rmtree(folder, ignore_errors=True)


def make_projects(home):
    env = {
        **os.environ, "HOME": str(home), "USERPROFILE": str(home), "PYTHONUTF8": "1",
        "GIT_CONFIG_GLOBAL": str(home / "gitconfig"), "GIT_CONFIG_NOSYSTEM": "1",
        "AE_CONFIG_DIR": str(home / "config"), "AE_DATA_DIR": str(home / "data"),
        "AE_AGENT": "", "AE_RUN": "",  # or it would be an agent's
    }
    for who in ("AUTHOR", "COMMITTER"):
        env[f"GIT_{who}_NAME"], env[f"GIT_{who}_EMAIL"] = "Test", "test@users.noreply.github.com"
    for name in ("harbor-shop", "tide-tables", "old-maps"):
        folder = home / "Projects" / name
        folder.mkdir(parents=True)
        for args in (["init", "-q", "-b", "main"], ["commit", "-q", "--allow-empty", "-m", "First"]):
            subprocess.run(["git", *args], cwd=folder, env=env, check=True)
    return env


class Owner:
    """Fails with the screen if it doesn't show what it should."""

    def __init__(self, terminal):
        self.terminal = terminal

    def sees(self, *wanted, seconds=30):
        if not self.terminal.shows(*wanted, seconds=seconds):
            raise SystemExit(f"{self.terminal.text}\n\nThe screen doesn't show {wanted}.")

    def press(self, *keys):
        for key in keys:
            if key == ENTER:
                time.sleep(0.5)  # ae ignores it on a page that has only just come
            self.terminal.write(key)
            time.sleep(0.2)  # as a person would. Esc and the next key would else be one key.

    def show(self, title):
        print(f"\n===== {title}\n{self.terminal.text}", flush=True)


def try_keys():
    from a_terminal import Terminal

    with a_folder() as folder:
        os.environ.update(make_projects(Path(folder)))
        terminal = Terminal([sys.executable, str(Path(__file__).resolve()), "inside"])
        owner = Owner(terminal)
        owner.sees("2 need you", " » ! harbor-shop refund-emails", "wants to run npm test")
        owner.sees('"Which harbour should open first?"'[:20], "Something else", "enter choose")
        owner.show("80 by 24")

        owner.press(DOWN)
        owner.sees(" »   tide-tables lead", "Go to tide-tables lead")
        owner.press(UP, UP)  # round to the last one
        owner.sees(" » Something else")
        owner.press(DOWN, DOWN, ENTER)
        owner.sees("1 needs you", "open, nothing under way")
        owner.show("After going to the lead, it's no longer listed")

        owner.press(DOWN, ENTER)
        owner.sees("Quick task", "Close one of its agents", "esc back")
        owner.show("A project")
        owner.press(ESC)
        owner.sees("Start on a repo I already have")
        owner.press(ENTER)
        owner.sees("Close one of its agents")
        while " » Quick task" not in terminal.text:
            before = terminal.text
            owner.press(DOWN)
            terminal.watch(lambda: terminal.text != before, 5)
        owner.press(ENTER)
        owner.sees("What should be done?", "enter open its window")
        owner.press(ENTER)
        owner.sees("Write a few words first")
        owner.press("Make the header blue", *[BACKSPACE] * 4, "red")
        owner.sees("Make the header red")
        owner.show("A quick task")
        owner.press(ENTER)
        owner.sees("Opened ", "header-red", "Projects")

        terminal.resize(56, 12)
        owner.sees("This window is 56 by 12.", "1 agent needs you. First:")
        owner.show("56 by 12")
        terminal.resize(120, 40)
        owner.sees("Needs you", "Something else")
        owner.show("120 by 40")
        terminal.resize(80, 24)
        owner.sees("Needs you", "Something else")

        owner.press(CLOSE)
        owner.sees("ae is closed. 3 agents are still running")
        code = terminal.wait()
    if code:
        raise SystemExit(f"It ended with {code}.")


def try_upgrade(install):
    from a_terminal import Terminal

    def run():
        done = subprocess.run(install, capture_output=True, text=True, errors="replace")
        print(f"\n===== The installer, which ended with {done.returncode}\n{done.stdout}{done.stderr}")
        return done

    # Settings of its own, as GitHub's machine has no AI tool to choose in setup.
    with a_folder() as folder:
        chosen = {"version": 1, "tool": "claude", "terminal": "vscode", "projects_folder": folder}
        Path(folder, "config.json").write_text(json.dumps(chosen), encoding="utf-8")
        os.environ["AE_CONFIG_DIR"] = folder
        terminal = Terminal(["ae"])
        del os.environ["AE_CONFIG_DIR"]
        _upgrade(Owner(terminal), run)


def _upgrade(owner, run):
    owner.sees("What do you have?", "Something else")
    owner.show("The installed ae")
    if run().returncode != 1:
        raise SystemExit("It should have asked to close ae.")
    owner.press(DOWN, ENTER)
    owner.sees("Tidy up")  # it goes on
    owner.press(CLOSE)
    owner.sees("ae is closed.")
    owner.terminal.wait()
    if run().returncode:
        raise SystemExit("The upgrade failed, though ae was closed.")
    if subprocess.run(["ae", "--help"], stdout=subprocess.DEVNULL).returncode:
        raise SystemExit("ae doesn't start after the upgrade.")


if __name__ == "__main__":
    if sys.argv[1:] == ["inside"]:
        inside()
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        try:
            try_upgrade(sys.argv[2:]) if sys.argv[1:2] == ["upgrade"] else try_keys()
            print("\nAll of it worked.")
            code = 0
        except SystemExit as problem:
            print(problem)
            code = 1
        sys.stdout.flush()
        os._exit(code)  # a thread may still be reading
