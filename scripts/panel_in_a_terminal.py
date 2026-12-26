"""Use the control panel in a real terminal, by pressing keys.

    python scripts/panel_in_a_terminal.py
    python scripts/panel_in_a_terminal.py upgrade powershell -File install.ps1 -Yes

The first has made-up projects in folders of its own, and stand-ins for the AI tool and the
terminal agents open in: once with agents at work, also at the size of a phone, and once with
nothing set up yet. The second opens the installed `ae`, and tries to upgrade it: before
the panel is closed, which must change nothing, and after. Both print what the screen showed.
See `a_terminal.py` for what they need.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import types
from contextlib import contextmanager, suppress
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
UP, DOWN, ENTER, ESC, BACKSPACE, CLOSE = "\x1b[A", "\x1b[B", "\r", "\x1b", "\x7f", "\x03"
CHANGES = "the-list-changes"  # a file, to ask for that and to hear what the press did


def inside(first_time):
    """The panel, with someone waiting in it, or on a laptop where nothing is set up."""
    sys.path[:0] = [str(REPO / "tests"), str(REPO / "src")]
    from standins import StandInTerminal, StandInTool

    from ae import agents, terminals, tools
    from ae.cli import app
    from ae.commands import terminals as opening
    from ae.settings import ProjectSettings, Settings, save_project, save_settings
    from ae.tickets import github

    for kind, module in ((tools, StandInTool()), (terminals, StandInTerminal())):
        built = types.ModuleType(f"{kind.__name__}.{module.name}")
        built.MODULE = lambda module=module: module
        sys.modules[built.__name__] = built
        kind.NAMES = (module.name,) if first_time else (*kind.NAMES, module.name)
    agents.ENDS_WITHIN = 0
    github.already_there = lambda repo: github.Found(f"{repo}-tickets", 41, False)  # GitHub isn't asked
    sys.argv = ["ae"]
    if first_time:
        app()
    tools.get("standin").set_up()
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
    answer_as_the_lead_dev(hear)
    take_breaks_as_the_lead(hear)
    change_the_list_as_a_number_is_pressed(hear)
    app()


def change_the_list_as_a_number_is_pressed(hear):
    """Once, when the script has asked for it. It can happen by itself, but not at a set moment."""
    from ae.panel import Panel

    really, asked = Panel.choose, Path.home() / CHANGES
    name = "harbor-shop-refund-emails"

    def choose(self, number):
        if not asked.exists():
            really(self, number)
            return
        page = self.stack[-1]
        if asked.read_text(encoding="utf-8") == "asked":
            hear(name, "answered")  # so it's no longer listed first
            self.look()
            really(self, number)
            asked.write_text("dropped" if self.stack[-1] is page else "opened", encoding="utf-8")
            return
        really(self, number)
        if self.stack[-1] is not page:  # as it was, for what comes next
            hear(name, "question", why="wants to run npm test")
            asked.rename(asked.with_name(f"{CHANGES}-{asked.read_text(encoding='utf-8')}"))

    Panel.choose = choose


def answer_as_the_lead_dev(hear):
    """Tidy up's, which says the same of every worktree, a moment after it's asked."""
    from ae.lead_dev import LeadDev

    really = LeadDev._say

    def say(self, question):
        really(self, question)
        number = re.search(r"Question (\w+):", question)[1]
        answer = {"question": number, "says": "fix", "env": "keep", "long": "Only a setting is new."}

        def later():
            hear("ae-lead-dev", "asked")
            time.sleep(1)
            hear("ae-lead-dev", "finished", said=json.dumps(answer))

        threading.Thread(target=later, daemon=True).start()

    LeadDev._say = say


def take_breaks_as_the_lead(hear):
    """Asked for a handover it writes one, and a fresh one sums up."""
    from ae import terminals
    from ae.settings import handover_path

    terminal, name = terminals.get("standin"), "tide-tables-lead"
    really_send, really_open = terminal.send, terminal.open

    def apart(*work):
        def run():
            for step in work:
                time.sleep(0.7)
                with suppress(Exception):
                    step()

        threading.Thread(target=run, daemon=True).start()

    def send(window, text):
        really_send(window, text)
        if text.startswith("break"):
            path = handover_path("tide-tables")
            apart(lambda: hear(name, "asked"),
                  lambda: path.parent.mkdir(parents=True, exist_ok=True),
                  lambda: path.write_text("We were on which harbour opens first.", encoding="utf-8"),
                  lambda: hear(name, "finished"))

    def open_(opening):
        window = really_open(opening)
        said = "We were on the harbours.\n\nShall the north one open first?"
        if opening.agent == name:
            apart(lambda: hear(name, "asked"), lambda: hear(name, "finished", said=said))
        return window

    terminal.send, terminal.open = send, open_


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
    # One that ae didn't make, with work that isn't merged.
    tree = str(folder.with_name("old-maps-lamp-room"))
    for args in (["worktree", "add", "-q", "-b", "lamp-room", tree],
                 ["-C", tree, "commit", "-q", "--allow-empty", "-m", "Lamp room"]):
        subprocess.run(["git", *args], cwd=folder, env=env, check=True)
    (folder / ".git" / "info" / "exclude").write_text(".env*\n", encoding="utf-8")
    Path(tree, ".env.local").write_text("LAMP=made-up\n", encoding="utf-8")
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

    def choose(self, *path):
        for words in path:
            self._move_until(lambda: f" » {words}" in self.terminal.text, words)
            self._press_and_look(ENTER)

    def press_number(self, words):
        """The one that a choice has, once the numbers have been there for a moment.

        ae drops a number if the numbers came to mean something else just then, as when an agent
        comes into the list. Only then it's pressed again, and never once another page is open.
        """
        self.sees(words)
        until = time.monotonic() + 15
        before = self._numbered_once_still(until)

        def was_dropped():
            now = self._numbered()
            return now[0] == before[0] and now != before and self._number_of(words)

        while True:
            number = self._number_of(words)
            if not number:
                raise SystemExit(f"{self.terminal.text}\n\nThere's no number for {words!r}.")
            self.press(number)
            self.terminal.watch(lambda: self._numbered() != before, 2)
            if not was_dropped():
                return
            now = self._numbered_once_still(until)
            if not was_dropped():  # the page came after all
                return
            before = now

    def _number_of(self, words):
        return next((line[3] for line in self.terminal.text.splitlines()
                     if words in line and line[3:4].isdigit()), None)

    def _numbered(self):
        """The page's title, and what each number on it is for, without how that's doing."""
        lines = self.terminal.text.splitlines() or [""]
        names = [re.split(r"\s{2,}", line[4:].strip())[0] for line in lines if line[3:4].isdigit()]
        return re.split(r"\s{2,}", lines[0].strip())[0], names

    def _numbered_once_still(self, until):
        while time.monotonic() < until:
            there = self._numbered()
            if not self.terminal.watch(lambda: self._numbered() != there, 0.6):
                return there
        raise SystemExit(f"{self.terminal.text}\n\nThe numbers keep changing.")

    def point_at(self, name):
        """The row that has it, whatever it starts with."""
        self._move_until(
            lambda: any(line.startswith(" »") and name in line
                        for line in self.terminal.text.splitlines()), name)

    def _move_until(self, is_there, words):
        for _ in range(20):
            if is_there():
                return
            self._press_and_look(DOWN)
        raise SystemExit(f"{self.terminal.text}\n\nThere's no {words!r}.")

    def _press_and_look(self, key):
        """Until the screen has changed and is still, or the next key would go by an old one."""
        before = self.terminal.text
        self.press(key)
        self.terminal.watch(lambda: self.terminal.text != before, 5)
        self.terminal.watch(lambda: False, 0.3)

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
        owner.sees("Quick task", "Close one of its other agents", "esc back")
        owner.show("A project")
        owner.press(ESC)
        owner.sees("Start on a repo I already have")
        owner.press(ENTER)
        owner.sees("Close one of its other agents")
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
        use_as_on_a_phone(owner, Path(folder))
        terminal.resize(120, 40)
        owner.sees("Needs you", "Something else")
        owner.show("120 by 40")
        terminal.resize(80, 24)
        owner.sees("Needs you", "Something else")

        owner.choose("Something else", "Tidy up")
        owner.sees("Nothing in it yet", "Not merged: its branch is kept", "d delete")
        owner.show("Tidy up")
        projects = Path(folder, "Projects")
        owner.point_at("lamp-room")
        owner.sees("d asks first, as .env.local would be lost.")
        owner.press("a")
        owner.sees("! the lead dev is reading...", "a lead dev is reading 1", "Stop the lead dev")
        owner.sees('Lead dev: "Only a setting is new."', "! fix: copy .env.local to old-maps")
        owner.show("What the lead dev says")
        owner.press("f")
        owner.sees("Copied .env.local to old-maps. It can go now: d deletes it.")
        if not (projects / "old-maps" / ".env.local").exists():
            raise SystemExit("It should have been copied.")
        owner.point_at("refund-emails")  # moving takes the message away
        owner.point_at("lamp-room")
        owner.sees("d deletes the folder and keeps the branch with its 1 commit.")
        owner.press("d")
        owner.sees("Deleted old-maps lamp-room. Its branch is kept, with 1 commit.")
        kept = subprocess.run(["git", "rev-parse", "--verify", "--quiet", "lamp-room"],
                              cwd=projects / "old-maps", stdout=subprocess.DEVNULL)
        if (projects / "old-maps-lamp-room").exists() or kept.returncode:
            raise SystemExit("The folder should be gone, and the branch still there.")
        owner.point_at("refund-emails")
        owner.sees("d asks first, as its agent is waiting for you.")
        owner.press("d")
        owner.sees("Delete harbor-shop refund-emails?", " » Keep it")
        owner.show("Before an agent is closed")
        owner.press(ENTER)
        owner.sees("Nothing was deleted.")
        if not (projects / "harbor-shop-refund-emails").exists():
            raise SystemExit("It should have been kept.")

        owner.press(CLOSE)
        owner.sees("ae is closed. 4 agents are still running")
        code = terminal.wait()
    if code:
        raise SystemExit(f"It ended with {code}.")


def use_as_on_a_phone(owner, folder):
    """With numbers only, at two sizes. The second time, the lead gets a break."""
    for columns in (45, 38):
        owner.terminal.resize(columns, 20)
        owner.sees("1 ! harbor-shop refund-emails", "1-9 choose")
        owner.show(f"{columns} by 20")
        owner.press_number("tide-tables")
        owner.sees("Take a break", "0 Back")
        owner.show(f"A project at {columns} by 20")
        owner.press_number("Close its lead")
        owner.sees("Close tide-tables's lead?", "0 Keep it open")
        owner.press_number("Keep it open")
        owner.sees("Start an agent on a ticket")
        owner.press_number("Back")
        owner.sees("Something else")
    (folder / CHANGES).write_text("asked", encoding="utf-8")
    owner.press_number("tide-tables")
    owner.sees("Take a break")
    if not (folder / f"{CHANGES}-dropped").exists():
        raise SystemExit("A number should do nothing just as the numbers change.")
    owner.press_number("Take a break")
    owner.sees("1 Take the break", "0 Not now")
    owner.press_number("Take the break")
    owner.sees("now   Write down what's only there")
    owner.show("A break")
    owner.sees("now   Open a fresh lead")
    owner.sees("tide-tables has a fresh lead", "We were on the harbours.", "Shall the north one open first?")
    owner.show("After the break")
    owner.press_number("Go to it, and answer")
    owner.sees("Something else", "1-9 choose")
    if "It says:" in owner.terminal.text:
        raise SystemExit("It should be back on the first page.")


def try_the_first_run():
    """Then Setup, and one project's answers."""
    from a_terminal import Terminal

    with a_folder() as folder:
        home = Path(folder)
        env = make_projects(home)
        os.environ.update(env)
        for who in ("AUTHOR", "COMMITTER"):  # git doesn't know the owner yet
            del os.environ[f"GIT_{who}_NAME"], os.environ[f"GIT_{who}_EMAIL"]
        os.environ.pop("EMAIL", None)
        maps = home / "Projects" / "old-maps"
        # Nothing contacts it: its work stays here.
        origin = "https://github.com/someone/old-maps.git"
        subprocess.run(["git", "remote", "add", "origin", origin], cwd=maps, env=env, check=True)

        def saved(name):
            return json.loads((home / "config" / name).read_text(encoding="utf-8"))

        terminal = Terminal([sys.executable, str(Path(__file__).resolve()), "inside", "first"])
        owner = Owner(terminal)
        owner.sees("ae, for the first time", "does the work", "It adds the ae-lead skill to")
        owner.sees(" » Use these and start", "Close ae without saving")
        owner.show("The first run")
        owner.choose("Change something first")
        owner.sees("Leave without saving", "Permissions", "ask me")
        owner.press(ESC)
        owner.sees("Nothing was changed.", "ae, for the first time")
        if (home / "config" / "config.json").exists():
            raise SystemExit("It saved before it was told to.")
        owner.choose("Use these and start")
        owner.sees("Set up. You can change it", "What do you have?")
        owner.show("Set up")

        owner.choose("Start something new")
        owner.sees("What do you want to call it?", "enter go on")
        owner.press("Old maps", ENTER)
        owner.sees("There's already something called old-maps")
        owner.show("A name that's taken")
        owner.press(*[BACKSPACE] * 8, "Bird log", ENTER)
        owner.sees("What's the idea, in a sentence?", "bird-log")
        owner.press("Which birds came to the feeder")
        owner.sees("Which birds came to the feeder")
        owner.show("Something new")
        owner.press(ENTER)
        owner.sees("What's your name?", "isn't a sign-in", "enter go on")
        owner.show("git has no name yet")
        owner.press("Robin Finch", ENTER)
        owner.sees("What's your email?", "enter save and go on")
        owner.press("robin", ENTER)
        owner.sees("An email needs an @")
        owner.show("Nor an email")
        owner.press("@example.com", ENTER)
        owner.sees("Opened bird-log-lead", "Projects")
        owner.show("Its lead is open")
        if saved("projects/bird-log.json")["local_main"] != "main":
            raise SystemExit("The work of something new should stay on this laptop.")

        owner.choose("Start on a repo I already have")
        owner.sees("Which one?")
        owner.choose("old-maps")
        owner.sees("May its work leave this laptop?", "Command that checks it", "old-maps-tickets (41 open)")
        owner.show("Taking on a repo")
        owner.choose("Change what's below first")
        owner.sees("old-maps: how its work is done")
        owner.choose("Command that checks it")
        owner.sees("Which command checks the work?")
        owner.press("npm test", ENTER)
        owner.sees("Command that checks it    npm test", "Leave without saving")
        owner.show("Its other answers")
        owner.choose("Save")
        owner.sees("Kept.", "May its work leave this laptop?")
        owner.show("Kept until its work may leave or not")
        owner.choose("No, keep everything here")
        owner.sees("Opened old-maps-lead", "Projects")

        owner.choose("Something else", "Setup")
        owner.sees("Change one project's answers")
        owner.choose("Permissions", "Everyday work")
        owner.sees("Everyday work: which model?")
        owner.show("A list")
        owner.choose("large")
        owner.sees("how much effort?")
        owner.choose("high")
        owner.sees("large, high effort", "Leave without saving")
        owner.choose("Agents at once")
        owner.sees("How many may be open at once in each project?")
        owner.press(BACKSPACE, "5", ENTER)
        owner.sees("Agents at once            5", "Leave without saving")
        owner.show("Setup")

        owner.choose("Change one project's answers")
        owner.sees("Which project?")
        owner.choose("old-maps")
        owner.sees("Its work                  stays on this laptop")
        owner.show("One project's answers")
        owner.choose("Its work")
        owner.sees("Let its work go to GitHub?", " » No, keep it here")
        owner.show("Before its work may leave")
        owner.choose("No, keep it here")
        owner.sees("Its work                  stays on this laptop")
        owner.choose("New worktrees get", "Save")
        owner.sees("Saved old-maps's answers.", "Agents at once            5")
        kept = saved("projects/old-maps.json")
        if kept["local_main"] != "main" or not kept["copy_env_files"]:
            raise SystemExit(f"Its answers were saved as {kept}.")
        owner.choose("Save")
        owner.sees("Something else", "Saved.")
        now = saved("config.json")
        if now["agents_at_once"] != 5 or now["tools"]["standin"]["permissions"] != "auto":
            raise SystemExit(f"The settings were saved as {now}.")

        owner.press(CLOSE)
        owner.sees("ae is closed. 2 agents are still running")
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
    owner.choose("Something else")
    owner.sees("Tidy up")  # it goes on
    owner.press(CLOSE)
    owner.sees("ae is closed.")
    owner.terminal.wait()
    if run().returncode:
        raise SystemExit("The upgrade failed, though ae was closed.")
    if subprocess.run(["ae", "--help"], stdout=subprocess.DEVNULL).returncode:
        raise SystemExit("ae doesn't start after the upgrade.")


if __name__ == "__main__":
    if sys.argv[1:2] == ["inside"]:
        inside(first_time=sys.argv[2:] == ["first"])
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        try:
            if sys.argv[1:2] == ["upgrade"]:
                try_upgrade(sys.argv[2:])
            else:
                try_keys()
                try_the_first_run()
            print("\nAll of it worked.")
            code = 0
        except SystemExit as problem:
            print(problem)
            code = 1
        sys.stdout.flush()
        os._exit(code)  # a thread may still be reading
