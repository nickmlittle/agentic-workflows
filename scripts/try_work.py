"""Has the real Claude Code build something small and Codex review it, in a made-up project.

    uv run python scripts/try_work.py [--new] [--yes] [--designs [--build]] [--model NAME] [--effort NAME]

You talk to the lead here in the terminal, and answer what ae asks. It only uses what the page can
ask the service for. It takes some of your allowance: `--model haiku` the least, for Claude Code.
Your own projects, settings and tickets aren't read or changed, nothing leaves this laptop but what
the AI tools send, and the ae that's installed stays as it is.

Press Ctrl-C to stop, or end it as hard as you like. Run it again and it goes on where it was. It's
all in one folder, which it names at the start and which you can delete.

What you type goes to the lead, but for these:

    2            the second choice of the question above. `1 but be quick` adds words to it
    @ hurry up   to the agent that's at work
    how          how the work goes
    stop         stops what goes on, and `go` lets it carry on

    --new        begins with a new made-up project
    --yes        takes the first choice of every question by itself
    --designs    tells the lead a thought instead, and has a real designer make designs to try. With --yes it
                 then has them changed, "B, but with how A shows the times", and drops the idea. At the end ae is closed and
                 opened again, to see that all of it is still there
    --build      with --designs and --yes: you take the changed one instead of dropping it, and it's built and merged
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from urllib.parse import urlsplit

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

PORT = 8241  # not ae's own
FIRST = "The next tide is wrong in the afternoon. Please have ticket 1 built."
THOUGHT = ("I'd like to see today's tides on my phone before I walk the dog. I can't picture it yet, and it could look quite "
           "different ways. Let me try three, please.")
MIX = "B, but with how A shows the times."
TAKE = "Take version 2"
ENOUGH = "Let's forget the whole idea. I don't need it any more."
MOST = 45 * 60  # seconds, with `--yes`
HELD_AT_MOST = 3  # times that `--yes` lets it carry on

FILES = {
    "README.md": "# Tide tables\n\nShows when the tide is high. `python3 check.py` checks it.\n",
    "tides.py": 'def next_high(times, now):\n    """The first high tide after now. Both are like "14:05"."""\n'
                "    return times[0]\n",
    "check.py": 'from tides import next_high\n\nassert next_high(["02:10", "14:35"], "01:00") == "02:10"\nprint("passed")\n',
}
TICKET = ("The next tide is wrong in the afternoon",
          "`next_high` in tides.py always gives the first tide of the day. It should give the first one after `now`, and "
          "None if there's none left today. check.py should check both.")


def main() -> int:
    asked = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("--new", "--yes", "--designs", "--build"):
        asked.add_argument(name, action="store_true")
    asked.add_argument("--model", default="auto")
    asked.add_argument("--effort", default="low")
    asked.add_argument("--folder", default=str(Path(tempfile.gettempdir(), "ae-try-work")))
    given = asked.parse_args()
    own = Path(given.folder).resolve()
    if given.new:
        for name in ("data", "settings", "projects"):  # only what this made
            shutil.rmtree(own / name, ignore_errors=True)
    # Never the owner's own, whatever this was started with.
    os.environ.update(AE_CONFIG_DIR=str(own / "settings"), AE_DATA_DIR=str(own / "data"))
    print(f"Everything is kept in {own}, which you can delete afterwards.")

    from ae import service
    from ae.service import work
    from ae.sessions import program

    make_project(own, given.model, given.effort)
    program.end_leftovers()
    page = own / "page"
    (page / "new").mkdir(parents=True, exist_ok=True)
    (page / "new" / "index.html").write_text("There's no page here.", encoding="utf-8")
    with service.start(page, work.Team, PORT) as running:
        talk = Talk(running.url, given.yes, given.designs, given.build)
        try:
            wrong = talk.goes_on(own / "projects" / "tide-tables")
        except (KeyboardInterrupt, EOFError):
            print("\nStopping. Run it again to go on.")
            return 1
        before = talk.kept()
    if not given.designs:
        return wrong
    with service.start(page, work.Team, PORT) as running:
        same = Talk(running.url, False).kept() == before
    print(f"{'ok   ' if same else 'FAIL '} closed and opened again, the designs and what was said are still there")
    return int(wrong or not same)


def make_project(own: Path, model: str, effort: str) -> None:
    from ae import tickets
    from ae.settings import Choice, ProjectSettings, Settings, ToolSettings, project_path, save_project, save_settings

    save_settings(Settings(tool="claude", projects_folder=str(own / "projects"), tools={
        "claude": ToolSettings(everyday=Choice(model, effort), reviews=Choice(model, effort)),
        "codex": ToolSettings(everyday=Choice(effort=effort), reviews=Choice(effort=effort))}))
    if project_path("tide-tables").exists():
        return
    folder = own / "projects" / "tide-tables"
    folder.mkdir(parents=True)
    for name, text in FILES.items():
        (folder / name).write_text(text, encoding="utf-8")
    for words in (("init", "-qb", "main"), ("config", "user.name", "Someone"),
                  ("config", "user.email", "someone@users.noreply.github.com"), ("add", "."), ("commit", "-qm", "Tides")):
        subprocess.run(["git", *words], cwd=folder, check=True)
    kept = ProjectSettings(check_command="python3 check.py", local_main="main")
    save_project("tide-tables", kept)
    tickets.open_store("tide-tables", kept).new(tickets.Draft(TICKET[0], text=TICKET[1]))


class Talk:
    """What a page would do, in words."""

    def __init__(self, url: str, yes: bool, designs: bool = False, build: bool = False) -> None:
        self.at, self.key, self.yes, self.designs = urlsplit(url).netloc, url.split("#key=")[1], yes, designs
        self.asked: list[dict] = []  # what's open, in the order it was shown
        self.workers: dict[str, dict] = {}  # their conversations
        self.shown: set[str] = set()
        self.doing, self.held, self.began = "", 0, time.monotonic()
        self.build = build
        self.looked, self.spoke, self.enough, self.wrong = [], 0.0, 0.0, 0  # with `--designs`

    def goes_on(self, repo: Path) -> int:
        state = self.get("state")
        if not state["projects"]:
            raise SystemExit("There's no project.")
        self.lead = self.lead_chat(state)
        for one in state["worker_conversations"]:
            self.workers[one["id"]] = one
        for one in state["decisions"]:
            self.show(one)
        if not state["tasks"] and not self.get(f"conversation?id={self.lead}")["entries"]:
            first = THOUGHT if self.designs else FIRST
            print(f"\nYou: {first}")
            self.post("say", conversation=self.lead, text=first, once="first")
        if not self.yes:
            threading.Thread(target=self.types, daemon=True).start()
        rev = state["rev"]
        while True:
            told = self.get(f"changes?after={rev}")
            rev = told["rev"]
            for one in told["worker_conversations"]:
                self.workers[one["id"]] = one
            for one in told["entries"] + told["worker_entries"]:
                self.say(one)
            for one in told["attempts"]:
                self.once(f"{one['id']} {one['state']}", f"  {one['role']}, {one['tool']}: {one['state']} "
                          f"{one['how']} {one['why']}".rstrip())
            for one in told["evidence"]:
                self.once(one["id"], f"  ae saw, {one['kind']}: {'fine' if one['passed'] else 'not right'} "
                          f"{one['data'].get('why') or ''}".rstrip())
            for one in told["decisions"]:
                self.show(one)
            tasks = self.get("state")["tasks"]
            if self.designs and self.enough:
                if self.get("state")["design_sets"][-1]["dropped"]:
                    print("ok    the lead dropped the idea on those words")
                    return self.wrong
                if time.monotonic() - self.enough > 180:
                    print("FAIL  the lead didn't drop the idea")
                    return 1
                continue
            chosen = next((one for one in tasks if one["agreed"].get("design")), None)
            if chosen:
                if chosen["state"] in ("done", "dropped") and (chosen["tidied"] or chosen["state"] != "done"):
                    return self.wrong | self.built(chosen, repo)
                if self.yes and time.monotonic() - self.began > MOST:
                    print("It took too long.")
                    return 1
                continue
            if tasks and tasks[-1]["state"] in ("done", "dropped") and (tasks[-1]["tidied"] or tasks[-1]["state"] != "done"):
                if not self.designs:
                    return self.ends(tasks[-1], repo)
                if not self.again(tasks, repo):
                    return 1
                continue
            if self.yes and time.monotonic() - self.began > MOST:
                print("It took too long.")
                return 1

    def again(self, tasks: list[dict], repo: Path) -> bool:
        """What you say of the designs, once: first to change them, then to drop them. Whether it goes on."""
        if len(tasks) in self.looked:
            return self.asks_within()
        self.looked.append(len(tasks))
        self.wrong |= self.drawn(tasks[-1], repo)
        sets = self.get("state")["design_sets"]
        if not sets or not self.yes:
            return False
        key = "B" if len(sets[-1]["designs"]) > 1 else "A"
        words = MIX if len(tasks) == 1 else TAKE if self.build else ENOUGH
        print(f"\nYou, with design {key} on the screen: {words}", flush=True)
        self.post("say", conversation=self.lead, text=words, once=words, set=sets[-1]["id"], key=key)
        self.spoke = time.monotonic()
        self.enough = self.spoke if words == ENOUGH else 0
        return True

    def asks_within(self) -> bool:
        if time.monotonic() - self.spoke < (600 if self.build else 180):  # it can propose a ticket first, and have work switched on
            return True
        print("FAIL  the lead did nothing with that")
        return False

    def once(self, id: str, text: str) -> None:
        if id not in self.shown:
            self.shown.add(id)
            print(text, flush=True)

    def say(self, entry: dict) -> None:
        who = self.workers[entry["conversation"]]["title"] if entry["conversation"] in self.workers else "Lead"
        if entry["kind"] == "message" and entry["state"] == "done" and entry["by"] != "owner":
            self.once(entry["id"], f"\n{who}: {entry['text']}")
        elif entry["kind"] == "note" and entry["data"].get("how") == "asked":
            self.once(entry["id"], f"\nae asks for the {who}:\n    " + entry["text"].replace("\n", "\n    "))
        elif entry["kind"] == "activity" and who != "Lead":
            self.once(entry["id"], f"  {who}: {entry['data'].get('what', '')} {entry['text'][:150]}".rstrip())

    def show(self, one: dict) -> None:
        """Each question, once. With `--yes` it's answered too."""
        self.asked = [each for each in self.asked if each["id"] != one["id"]]
        if one["state"] != "open":
            return
        self.asked.append(one)
        self.once(one["id"], "\n".join([
            f"\n== {one['question']}", *(f"   {name}: {value}" for name, value in one["about"].items()
                                         if name in ("agreed", "unchecked", "leaves_out", "setup", "checks", "checked", "findings", "folder") and value),
            *(f"   {number}. {each['label']} {each['detail']}".rstrip() for number, each in enumerate(one["options"], 1))]))
        if self.yes:
            if one["kind"] == "held":
                self.held += 1
                if self.held > HELD_AT_MOST:
                    raise SystemExit("It waits too often.")
            self.answer(one, "1")

    def answer(self, one: dict, line: str) -> None:
        number, _, words = line.partition(" ")
        choice = one["options"][int(number) - 1]
        print(f"\nYou: {choice['label']} {words}".rstrip(), flush=True)
        self.post("answer", decision=one["id"], choices=[choice["id"]], words=words)

    def types(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            try:
                self.typed(line)
            except (SystemExit, IndexError) as error:
                print(f"   That didn't work. {error}")

    def typed(self, line: str) -> None:
        tasks = self.get("state")["tasks"]
        if not line:
            return
        if line.split()[0].isdigit() and self.asked:
            self.answer(self.asked[-1], line)
        elif line in ("stop", "go") and tasks:
            self.post("hold" if line == "stop" else "carry_on", task=tasks[-1]["id"])
        elif line == "how" and tasks:
            told = self.get(f"work?id={tasks[-1]['id']}")
            print(*(f"   {one['name']}: {one['state']}" for one in told["work"]["stages"]), sep="\n")
            print(f"   Next: {told['next']} {told['waits']} {told['doing']}")
        elif line.startswith("@") and self.workers:
            self.post("say", conversation=list(self.workers)[-1], text=line[1:].strip(), once=str(time.time()))
        else:
            self.post("say", conversation=self.lead, text=line, once=str(time.time()))

    def ends(self, task: dict, repo: Path) -> int:
        """What came of it, and whether that's as it should be."""
        work = self.get(f"work?id={task['id']}")["work"]
        tries = [one for one in work["attempts"] if one["role"] != "ae"]
        reviews = [one for one in tries if one["role"] == "reviewer" and one["state"] == "finished"]
        built = {id for one in tries if one["role"] == "builder" for id in one["sessions"]}
        ids = [id for one in reviews for id in one["sessions"]]
        checked = subprocess.run([sys.executable, "check.py"], cwd=repo, capture_output=True, text=True)
        afternoon = subprocess.run(
            [sys.executable, "-c", "from tides import next_high as n; t = ['02:10', '14:35']; "
             "assert n(t, '12:00') == '14:35' and n(t, '01:00') == '02:10' and n(t, '20:00') is None"], cwd=repo)
        right = {
            "it's done": task["state"] == "done", "its worktree is gone": task["tidied"] == "yes",
            "the ticket is done": task["ticket_is"] == "done",
            "two reviews at least, each by a new session": len(reviews) >= 2 and len(set(ids)) == len(ids) >= 2,
            "no reviewer built anything": not built & set(ids),
            "main passes its checks": not checked.returncode, "and does what was asked": not afternoon.returncode,
        }
        minutes = (time.monotonic() - self.began) / 60
        print(f"\nAfter {minutes:.1f} minutes, with {len(tries)} agents:")
        print(*(f"{'ok   ' if fine else 'FAIL '} {what}" for what, fine in right.items()), sep="\n")
        return int(not all(right.values()))

    def built(self, task: dict, repo: Path) -> int:
        """Whether exactly the one that you said yes to was built."""
        told, state = self.get(f"work?id={task['id']}"), self.get("state")
        work, newest, its = told["work"], state["design_sets"][-1], task["agreed"]["design"]
        yes = [one for one in work["decisions"] if one["kind"] == "work" and one["state"] == "answered"]
        tries = [one for one in work["attempts"] if one["role"] != "ae"]
        entries = {talk["attempt"]: self.get(f"conversation?id={talk['id']}")["entries"] for talk in self.workers.values()}
        opened = [any("design.html" in one["text"] for one in entries.get(each["id"], ()) if one["kind"] == "activity") for each in tries]
        merge = [one for one in work["decisions"] if one["kind"] == "merge"]
        right = {
            "it's built and merged": task["state"] == "done" and task["tidied"] == "yes",
            "from version 2, as you wrote": (its["set"], its["version"]) == (newest["id"], 2),
            "on your press for that one": bool(yes) and yes[-1]["about"]["agreed"]["design"] == its and not yes[-1]["outcome"].get("yes"),
            "every agent opened the design": bool(opened) and all(opened),
            "each said what differs": all(isinstance((one["said"] or {}).get("differs"), list) for one in tries if one["state"] == "finished"),
            "you were told what to look at": bool(merge) and "No agent has seen how it looks." in merge[-1]["question"],
        }
        print("\nStill loose:", *(f"  {one['what']} {one['pick']}" for one in its["loose"]), "Differs:", *(f"  {one['text']}" for one in merge[-1]["about"]["differs"] if merge), sep="\n")
        print(f"\nAfter {(time.monotonic() - self.began) / 60:.1f} minutes, with {len(tries)} agents:")
        print(*(f"{'ok   ' if fine else 'FAIL '} {what}" for what, fine in right.items()), sep="\n")
        return int(not all(right.values()))

    def drawn(self, task: dict, repo: Path) -> int:
        """The same for designs."""
        from ae.rules import designs

        state = self.get("state")
        git = lambda *words: subprocess.run(["git", *words], cwd=repo, capture_output=True, text=True).stdout.split()  # noqa: E731
        sets = [one for one in state["design_sets"] if one["task"] == task["id"]]
        version, start = designs.version_of(task["agreed"]), "main"
        if version > 1:  # its branch goes on from the designs before
            start = state["tasks"][-2]["branch"]
            told = task["agreed"]["change"]
            print(f"\nVersion {version}, from {told['from']}, on: {told['words']}\n  Changes: {told['changes']}\n  Stays: {told['stays']}\n  Not sure: {told['unsure']}")
        changed = git("diff", "--name-only", start, task["branch"]) if task["branch"] else []
        right = {
            "it's done": task["state"] == "done", "its worktree is gone": task["tidied"] == "yes",
            "there are as many as were asked for": [len(one["designs"]) for one in sets] == [task["agreed"]["count"]],
            "nobody approved any building": not [one for one in state["decisions"] if one["kind"] in ("work", "switch", "merge")],
            "main is as it was": len(git("log", "--format=%h", "main")) == 1,
            "its branch has the drawings and nothing else": sorted(changed) == sorted(
                f"{task['agreed']['folder']}/{name}" for name in designs.files(task["agreed"]["count"], version)),
        }
        for one in sets:
            print(f"\n{one['name']}. The pick is {one['pick']}: {one['says']}", *(f"  {each['key']}. {each['name']}: {each['line']}" for each in one["designs"]), sep="\n")
        print(f"\nAfter {(time.monotonic() - self.began) / 60:.1f} minutes:")
        print(*(f"{'ok   ' if fine else 'FAIL '} {what}" for what, fine in right.items()), sep="\n")
        return int(not all(right.values()))

    def kept(self) -> tuple:
        """The designs, and what was said."""
        state = self.get("state")
        lead = self.lead_chat(state)
        return state["design_sets"], [one["text"] for one in self.get(f"conversation?id={lead}")["entries"] if one["kind"] == "message"]

    def lead_chat(self, state: dict) -> str:
        """The talk with the lead. A project that ae found has none till one's started."""
        if state["conversations"]:
            return state["conversations"][0]["id"]
        return self.post("new_chat", project=state["projects"][0]["id"], once="first")["id"]

    # The service.

    def get(self, path: str) -> dict:
        return self._send("GET", path)

    def post(self, path: str, **given) -> dict:
        return self._send("POST", path, given)

    def _send(self, method: str, path: str, given: dict | None = None) -> dict:
        link = http.client.HTTPConnection(self.at, timeout=120)
        body = None if given is None else json.dumps(given)
        link.request(method, f"/api/{path}", body, {"X-AE-Key": self.key, "Content-Type": "application/json"})
        answer = link.getresponse()
        told = json.loads(answer.read())
        link.close()
        if answer.status != 200:
            raise SystemExit(f"{path.split('?')[0]}: {told}")
        return told


if __name__ == "__main__":
    raise SystemExit(main())
