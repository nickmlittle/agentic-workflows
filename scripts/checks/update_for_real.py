"""Update ae and go back with the real installer and the real uv, in a home of its own that's removed afterwards.

    python scripts/checks/update_for_real.py

It tries what's committed here. A folder stands in for GitHub, with a newer ae made up from this one: it changes the
form of the data. Nothing of the owner's is used but uv, and what uv downloaded before.
"""

import json
import os
import runpy
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

WINDOWS = sys.platform == "win32"
REPO = Path(__file__).resolve().parents[2]
APP = """
import sys
from pathlib import Path
from ae import service
with service.start(Path(service.__file__).with_name("page"), port=0) as running:
    chats = running.store.state()["conversations"]
    chat = chats[0]["id"] if chats else running.store.make_project("Garden")["conversation"]["id"]
    running.store.say(chat, sys.argv[1], sys.argv[1])
    print("open", flush=True)
    sys.stdin.read()
"""
# An agent of Claude Code, but for Claude Code itself: its settings and its record, as `ae open` makes them.
AGENT = """
import json
from pathlib import Path
from ae import agents, installed, tools
folder = Path.home()
agents.folder().mkdir(parents=True)
opened = tools.get("claude").start(tools.Start("garden-lead", folder)).command
agents._save(agents.Agent("garden-lead", str(folder), str(folder), "claude", "vscode", run="1", hooks=str(installed.called())))
settings = json.loads(Path(opened[opened.index("--settings") + 1]).read_text(encoding="utf-8"))
print(json.dumps({event: [one["hooks"][0]["command"], *one["hooks"][0]["args"]] for event, [one] in settings["hooks"].items()}))
"""


class Trip:
    def __init__(self, place):
        self.home, self.code, self.github = place / "home", place / "code", place / "github.git"
        self.home.mkdir()
        self.tools, self.bin = place / "tools", place / "bin"
        self.service = self.home / ".local" / "share" / "ae" / "service"
        cache = subprocess.run(["uv", "cache", "dir"], capture_output=True, text=True, check=True).stdout.strip()
        self.env = {name: value for name, value in os.environ.items() if not name.startswith("AE_") and name.upper() != "PATH"}
        self.env.update(
            HOME=str(self.home), USERPROFILE=str(self.home), UV_CACHE_DIR=cache, UV_TOOL_DIR=str(self.tools),
            UV_TOOL_BIN_DIR=str(self.bin), PATH=f"{self.bin}{os.pathsep}{os.environ['PATH']}",
            GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@users.noreply.github.com",
            GIT_COMMITTER_NAME="Test", GIT_COMMITTER_EMAIL="test@users.noreply.github.com",
        )
        # With the versions in uv.lock, so it doesn't depend on what others released today, nor on the network if
        # they're all here already.
        # GitHub has no uv.lock, as it isn't committed: then uv makes one here first.
        locked = place / "locked.txt"
        frozen = ["--frozen"] if (REPO / "uv.lock").exists() else []
        subprocess.run(["uv", "export", *frozen, "--no-dev", "--no-emit-project", "--no-hashes", "--quiet", "--output-file",
                        str(locked)], cwd=REPO, check=True, stdout=subprocess.DEVNULL)
        self.env["UV_CONSTRAINT"] = locked.as_posix()
        self.git("clone", "-q", "--bare", str(REPO), str(self.github), cwd=place)
        self.git("update-ref", "refs/heads/main", self.git("rev-parse", "HEAD", cwd=REPO), cwd=self.github)
        for folder in (self.code, place / "other"):
            self.git("clone", "-q", "-c", "core.autocrlf=false", "-b", "main", str(self.github), str(folder), cwd=place)
        self.other = place / "other"

    def git(self, *words, cwd=None):
        return subprocess.run(["git", *words], cwd=cwd or self.code, env=self.env, check=True,
                              stdout=subprocess.PIPE, text=True).stdout.strip()

    def merges(self, name, more):
        """GitHub's main gets one more commit."""
        with (self.other / name).open("a", encoding="utf-8", newline="\n") as file:
            file.write(more)
        self.git("commit", "-qam", "Newer", cwd=self.other)
        self.git("push", "-q", "origin", "main", cwd=self.other)

    def run(self, name, *args):
        command = ["/bin/bash", str(self.code / f"{name}.sh"), *(f"--{one}" for one in args)]
        if WINDOWS:
            command = ["powershell", "-NoProfile", "-ExecutionPolicy", "RemoteSigned", "-File",
                       str(self.code / f"{name}.ps1"), *(f"-{one}" for one in args)]
        done = subprocess.run(command, env=self.env, cwd=self.home, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, encoding="utf-8", errors="replace")
        print(f"\n> {name} {' '.join(args)}\n{done.stdout}(ended with {done.returncode})", flush=True)
        return done.returncode, done.stdout

    def opens(self, words):
        """The app that's installed, with something said in it. It runs until it's killed."""
        python = self.program() / ("Scripts/python.exe" if WINDOWS else "bin/python")
        app = subprocess.Popen([str(python), "-I", "-c", APP, words], env=self.env, stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, text=True)
        expect(app.stdout.readline().strip() == "open", f"the ae that's installed opens, to say {words!r}")
        return app

    def opens_an_agent(self):
        """It reads its hooks now, and never again."""
        self.opened_by = self.program()
        python = self.opened_by / ("Scripts/python.exe" if WINDOWS else "bin/python")
        done = subprocess.run([str(python), "-I", "-c", AGENT], env=self.env, stdout=subprocess.PIPE, text=True, check=True)
        self.hooks = json.loads(done.stdout)

    def hears_the_agent(self, when):
        for event, status in (("UserPromptSubmit", "working"), ("Stop", "done")):
            done = subprocess.run(self.hooks[event], env={**self.env, "AE_AGENT": "garden-lead", "AE_RUN": "1"},
                                  cwd=self.home, input="{}", capture_output=True, text=True)
            record = json.loads((self.service.parent / "agents" / "garden-lead.json").read_text(encoding="utf-8"))
            expect((done.returncode, done.stdout, done.stderr, record["status"]) == (0, "", "", status),
                   f"an agent that stayed open is heard {when}: {event}")

    def program(self):
        """The one that `ae` on the PATH starts."""
        done = subprocess.run([shutil.which("ae", path=str(self.bin)), "--help"], env=self.env, stdout=subprocess.DEVNULL)
        expect(done.returncode == 0, "`ae` runs")
        return runpy.run_path(str(self.code / "scripts" / "update.py"))["in_use"](self.tools, self.bin)

    def closes(self, app):
        app.stdin.close()
        expect(app.wait() == 0, "it closes")

    def data(self):
        with closing(sqlite3.connect(self.service / "ae.db")) as it:
            return (it.execute("PRAGMA user_version").fetchone()[0],
                    [text for (text,) in it.execute("SELECT text FROM entry WHERE by = 'owner' ORDER BY place")])

    def back(self):
        """With a yes, which takes a terminal otherwise."""
        os.environ.clear()
        os.environ.update(self.env)
        script = runpy.run_path(str(self.code / "scripts" / "update.py"))
        script["owner"].can_be_asked = lambda: True
        script["main"].__globals__["input"] = lambda _: "yes"
        return script["main"](["--uv", shutil.which("uv"), "--back"])


def expect(so, what):
    print(f"{'Yes' if so else 'NO'}: {what}", flush=True)
    if not so:
        raise SystemExit(1)


def main(place):
    trip = Trip(place)
    expect(trip.run("install", "Yes" if WINDOWS else "yes")[0] == 0, "it's installed")
    app = trip.opens("before")
    for command in (("update",), ("update", "Back" if WINDOWS else "back"), ("install", "Yes" if WINDOWS else "yes")):
        code, said = trip.run(*command)
        expect(code == 1 and "ae is running. Nothing was changed." in said, "it refuses while the app runs")
    app.kill()
    app.wait()
    old, _ = trip.data()

    trip.merges("src/ae/service/__init__.py", "\nraise SystemExit('Broken')\n")  # `ae --help` still works
    code, said = trip.run("update")
    expect(code == 1 and "as they were" in said, "one that doesn't start isn't kept")
    trip.closes(trip.opens("still"))

    trip.git("revert", "--no-edit", "HEAD", cwd=trip.other)
    trip.merges("src/ae/service/schema.py", "\nSTEPS = (*STEPS, ('CREATE TABLE more (id TEXT)',))\n")
    code, said = trip.run("update")
    expect(code == 0 and "Updated." in said, "it's updated")
    expect(trip.program() != trip.tools / "agentic-workflows", "in a folder of its own")
    expect(trip.data() == (old, ["before", "still"]), "the data is as it was")
    trip.opens_an_agent()
    trip.hears_the_agent("at first")
    trip.closes(trip.opens("after"))
    expect(trip.data() == (old + 1, ["before", "still", "after"]), "the new one changed the form of the data")

    code, said = trip.run("update", "Back" if WINDOWS else "back")
    expect(code == 1 and "won't be in there" in said, "it doesn't go back without a yes")
    expect(trip.data()[0] == old + 1, "and nothing was changed")
    expect(trip.back() == 0, "with a yes it does")
    expect(trip.data() == (old, ["before", "still"]), "the data is the old one")
    (kept,) = [one for one in (trip.service.parent / "updates").glob("*/data/ae.db")
               if "after" in sqlite3.connect(one).execute("SELECT group_concat(text) FROM entry").fetchone()[0]]
    expect(kept.exists(), "the newer data is kept")
    expect(not trip.opened_by.exists(), "the ae that opened the agent is gone")
    trip.hears_the_agent("after going back")
    trip.closes(trip.opens("again"))
    state = json.loads((trip.service.parent / "updates" / "state.json").read_text(encoding="utf-8"))
    expect((state["last"], state["doing"]) == (None, None), "and nothing is left to do")

    # The installer by itself still works once ae was updated, when `ae` isn't the one that uv has a record of.
    # Another one, opened before ae noted what its hooks call.
    records = trip.service.parent / "agents"
    older = {name: value for name, value in json.loads((records / "garden-lead.json").read_text(encoding="utf-8")).items()
             if name != "hooks"}
    (records / "garden-7.json").write_text(json.dumps({**older, "name": "garden-7"}), encoding="utf-8")
    code, said = trip.run("update")
    expect(code == 0, "it's updated once more")
    expect("then open it again: garden-7\n" in said, "it names the agent that has to be opened again, and no other")
    trip.hears_the_agent("after an update")
    expect(trip.run("install", "Yes" if WINDOWS else "yes")[0] == 0, "and installed by hand after that")
    expect(trip.program() == trip.tools / "agentic-workflows", "which is the one in use then")
    trip.hears_the_agent("after installing by hand")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    # git's own files are read-only, which Windows doesn't remove.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        main(Path(folder).resolve())
