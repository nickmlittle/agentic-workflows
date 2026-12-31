"""Tries the page for a piece of work, with made-up projects and made-up agents.

    uv run python scripts/try_page.py [STATE] [--list]

It opens the page in your browser. No AI tool runs, so it costs no allowance and needs no network.
The rest is real: the service, git, the checks and the merge. Your own projects, settings and
tickets aren't read or changed, and the ae that's installed stays as it is.

Each start begins anew, in the state you name: `--list` tells which there are. From there on the
work goes on by itself, at about the pace you can read. Write to the lead: "build the plastic one",
"leave out the email", "how is it going?". To have the lead ask about a command: "look in my papers",
"read every paper". For steps with long results and one that fails: "why don't the orders print?".
For tickets to tick: "write them as tickets". Say yes from now on to the first, and it reads there without asking: "what does the letter say?".

Press Ctrl-C to stop. It's all in one folder, "ae-try-page", which you can delete.

    --list         The states it can begin in
    --again        Goes on with what the last run left, as when ae was stopped in the middle
    --still        Agents wait where they are in that state, for looking at it closely
    --folder DIR   Where to keep it all
    --port N       Another port than 8243
    --no-browser   Only says where the page is
    --door N       Also answers on port N, and sends whoever comes there on to the page, signed in. For a browser
                   that can't be handed the one-time address, as the one that agents look at this page with
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(REPO / "src"), str(REPO / "tests")]

from simulated_leads import Simulated, SimulatedSession  # noqa: E402
from simulated_work import AGENTS  # noqa: E402

from ae import agents, sessions, settings, tickets  # noqa: E402
from ae.errors import AeError  # noqa: E402
from ae.rules import designs  # noqa: E402
from ae.sessions import claude  # noqa: E402

PORT = 8243  # not ae's own
PATIENCE = 90  # seconds, to get to the state
OWN = ("data", "settings", "projects", "home")  # only what this makes

STATES = {
    "start": "A normal day: approve the work, then go on talking to the lead",
    "off": 'Work is off in every project. Open "work: off" beside the name',
    "switch": "The lead asks to switch work on, in a project with secrets and an agent in a terminal. Then ae tries its checks",
    "github": "The same for a project that goes to GitHub, and whose checks need the network",
    "stuck": "Work is on, and the project's checks didn't pass when ae tried them",
    "none": 'No work yet. Write "build the plastic one"',
    "busy": "A busy day: streams in several projects, work being built, and questions that wait. No agent is at it, so nothing moves",
    "propose": 'The lead proposes something. Change who reviews, or write "leave out the email"',
    "talking": "Talking while it's built",
    "build": "The builder at work. Tell it something, stop it, carry on",
    "first": "The first review, with findings as it reports",
    "fix": "Fixing what was found",
    "merge": "Approve the merge",
    "landing": "The merge goes on: GitHub, which is made up here, is at its checks. With --still it stays at 3 of 6",
    "merged": "Merged and tidied up",
    "rip": "Work goes on, and merges by itself",
    "together": "Three small things in one question, and one press starts all of them",
    "agreed": "The lead starts three small things on your message. One waits for another",
    "redmain": "The same, but main is broken, so you're asked before the merge",
    "ripped": "The same, once it merged by itself after one more look",
    "untidy": "Merged, but not all tidied up",
    "inbox": "Several things need you, in three projects",
    "several": "Seven pieces of work: three go on, two wait for you and two for others",
    "fails": "The checks failed while the reviewer read, and the builder gets both",
    "fails3": "The checks failed three times",
    "serious": "The second review found something serious",
    "unread": "Nobody reviewed the last changes, so there's no plain yes",
    "moved": "Only main came in after your yes",
    "clash": "The work itself changed after your yes",
    "nochecks": "A project without checks",
    "asks": "The builder asks for something",
    "limit": "A usage limit is reached",
    "out": "Codex is signed out",
    "missing": "Codex isn't on this laptop",
    "loose": "Claude Code can't be held in its folder",
    "down": "ae stops in the middle, some seconds after the page is there. Start it again with --again",
    "again": "ae was stopped in the middle, and has just been started again",
    "stopped": "You stopped the builder",
    "refused": "ae refused the builder a command, and it went on another way",
    "both": "The first review and ae's tests at once",
    "broken": "The tests failed while the reviewer reads on",
    "counts": "Tests that say how many they are",
    "nothing": "Tests that never ran here before",
    "slow": "Tests that take longer than the last time",
    "tests": "Only the tests are going, after the final fixes",
    "back": "The last tests failed, and the builder is at it again",
    "found": "What the first review found, while the fix is going on",
    "fixed": "The fix is done",
    "repair": "The work itself changed after your yes, and the builder repairs it",
    "fine": "Nothing to fix, so steps are skipped, the second review too",
    "long": "A long line: you wanted something else first",
    "designer": "A designer makes three designs, and then they're there. Open recipe-box. With --still it stays at it",
    "designed": "The same, once they're there. One of them goes wrong once it runs",
    "nodesign": "A designer that couldn't finish",
    "changing": "You wrote \"B, but with A's list\", and version 2 is being made. With --still it stays at it",
    "changed": "The same, once version 2 is there. Open it, and write below it: \"None of these\", \"Show me three\", \"Go back to version 1\" or \"Forget it\"",
    "dropped": "The same, and then you dropped the idea",
    "sign": "The same, and you want version 2: \"Build version 2?\", beside it. Write \"for six\" there, or \"yes\"",
    "outdated": "The same, but version 3 came after you were asked, so that isn't asked any more",
    "building": "You said yes to version 2, and it's being built. With --still it stays at it",
    "built": "It's built, and ae asks whether to merge it: what differs from the design, and what to look at",
    "landed": "The same, once it merged by itself: it says what to look at now",
    "design": "One design to try. Open recipe-box, as for each of these",
    "designs": "Three designs to try: one at a time, side by side, in the whole window, at phone and laptop size",
    "versions": "A second version of three designs. The first still shows what it was, though its file is another one now",
    "unopened": "Three designs. One goes wrong once it runs, and one's file isn't there",
    "prototypes": "Prototypes in play and in the archive, most of them from before ae kept any. Press prototypes at the top of recipe-box",
    "health": "Tests that have become slower, what the time of ten pieces of work went to, and worktrees to clear. Press health at the top of recipe-box",
    "settings": "The settings: press settings at the top. One project goes to GitHub, one has no answers yet and one has no folder",
    "hostile": "A design that tries each way out, and shows for each whether it got out. Only WebRTC may",
}
# In which stage's tests ae takes its time, for how long, how far they are when you get to see it, whether they
# count, and what the last run took. All in seconds.
ON_GITHUB = ("github", "landing", "settings")  # a project that goes there
SWITCHES = ("off", "switch", "github", "stuck")  # where work isn't on yet
PACES = {
    "both": ("build", 170, 12, False, 170), "counts": ("build", 60, 14, True, 58), "nothing": ("build", 170, 8, False, 0),
    "slow": ("build", 90, 14, False, 10), "tests": ("final", 170, 12, False, 170),
}

# ---- The made-up shop

LIST = """export function packingList(order) {
  const lines = order.items.map((one) => `${one.count} x ${one.name}`);
  return [order.number, ...lines].join('\\n');
}
"""
CHECKOUT = """export function checkout(form, order) {
  order.address = form.address;
  order.note = form.note;
  return order;
}
"""
MAIL = """export function orderMail(order) {
  const lines = [];
  lines.push(`Thank you, ${order.name}.`);
  lines.push('It leaves tomorrow.');
  return lines.join('\\n');
}
"""
CHECK = '''"""Stands in for the shop's tests: it looks at what's in the files."""
import pathlib, sys, time

SLOW, SECONDS, COUNTS = "", 0, False
here = pathlib.Path(__file__).parent
wrong = [name for name, text in (
    ("an order without it is as before", "NO PLASTIC') // always"),
    ("orders from last year can be printed", "order.wishes.noPlastic)"),
) if text in (here / "src/packing/list.js").read_text()]
count = sum(path.read_text().count("test(") for path in (here / "tests").glob("*.js"))
made = here / "tests"
at = "final" if (made / "final.test.js").exists() else "fix" if (made / "fix.test.js").exists() else "build"
if at == SLOW and (made / "plastic.test.js").exists():
    for number in range(1, SECONDS * 2):
        time.sleep(0.5)
        done = number * count // (SECONDS * 2)
        print(f"[{done}/{count}]" if COUNTS else f"\\u2713 {('shop', 'packing', 'mail')[number % 3]}, test {done}", flush=True)
for one in wrong:
    print("\\u2717", one)
if wrong:
    print("    TypeError: Cannot read properties of undefined\\n")
print(f"{count - len(wrong)} passed, {len(wrong)} failed")
sys.exit(bool(wrong))
'''
SHOP = {
    "README.md": "# Harbor shop\n\nWhat's in the shop, the checkout and the packing list.\n",
    "check.py": CHECK,
    "src/shop/checkout.js": CHECKOUT, "src/packing/list.js": LIST, "src/mail/order.js": MAIL,
    "tests/shop.test.js": "".join(f"test('{number}');\n" for number in range(1, 211)),
}
TICK = CHECKOUT.replace("  return order;", "  // Off at first, and kept with the order.\n  order.wishes = { noPlastic: "
                        "form.noPlastic === true };\n  return order;")
GOOD = LIST.replace("  return [", "  if (order.wishes?.noPlastic) lines.unshift('NO PLASTIC');\n  return [")
BAD = GOOD.replace("wishes?.", "wishes.")
WORSE = BAD.replace("'NO PLASTIC');", "'NO PLASTIC') // always")
MAILED = MAIL.replace("tomorrow.');\n", "tomorrow.');\n  if (order.wishes?.noPlastic) lines.push('You asked for no plastic.');\n")
SPLIT = "export function secondList(order) {\n  return order.wishes?.noPlastic ? 'NO PLASTIC' : '';\n}\n"
OLDER = {"weight": "must fix", "place": "src/packing/list.js:3", "text": "An order from before the change can't be printed. The packing list reads the "
         "choice from the order. Older orders don't have one, so the page stops with an error."}
FOUND = [
    OLDER,
    {"weight": "should fix", "place": "src/shop/checkout.js:5", "text": "The tick is lost if the payment fails. Someone who pays again has to tick it "
     "again, and won't notice.", "fix": "Keep it with the address, which stays."},
    {"weight": "note", "place": "src/shop/checkout.css:40", "text": "The label is a little smaller than the others. 13 pixels, and the rest has 15."},
]
SERIOUS = [{"weight": "must fix", "place": "src/packing/split.js:27", "text": "An order in two boxes says it on the first box only. The second packing "
            "list is made somewhere else, and that place doesn't know about the choice.", "fix": "Let both read it from the order."}]
WORK = {
    "ticket": "1", "title": "No plastic, please", "checks": "python3 check.py" if os.name != "nt" else "python check.py", "lands": "laptop", "sensitive": False,
    "what": "- A tick box at the checkout, \"No plastic, please\". It's off at first.\n- The packing list says **NO PLASTIC** at the top, so that whoever "
            "packs can't miss it.\n- The order email repeats it, so that the buyer knows it was seen.",
    "right": ["Order with it ticked: the packing list says so at the top.", "Order without it: nothing is different anywhere.",
              "Open an order from before the change: it still prints."],
}
OFFERS = {
    "switch": {"setup": f"{WORK['checks']} --list", "checks": WORK["checks"], "leaves_out": "The tests in a browser. There are 12 of them."},
    "github": {"checks": WORK["checks"], "setup": "", "network": True},
    "stuck": {"checks": "npm test", "setup": ""},
}
MORE = {  # shown once the engine keeps them
    "know": "The parcel firm's own boxes can still have plastic in them. You may get an email about that.",
    "not": ["Remembering the choice for the next order.", "Counting how many people tick it."],
}
# Designs to try, by their files in `scripts/designs`: the name, a line about it, what's good and bad, and what to look at first
DESIGNS = {
    "aisles": ("By aisle", "The list in the order you walk through the shop.", "You never walk back.", "Each shop has another order.",
               ["Tick something. Can you still read it?", "Is the order right for your shop?"]),
    "aisles-2": ("By aisle", "The same order, and all of the row can be pressed.", "It's easy with one hand.", "Fewer rows fit on a phone.",
                 ["Press a row at phone size.", "Can you tell what's in the basket already?"]),
    "meals": ("By meal", "Each meal with what it needs.", "Leave out a meal, and its things go too.", "Lemons are on it twice.",
              ["Leave one meal out.", "Is it clear that lemons are needed for two?"]),
    "meals-2": ("By meal, with the list by aisle", "Choose the meals, and get one list in the order of the shop.", "Leave out a meal, and its things go too.",
                "The list jumps when you change a meal.", ["Leave one meal out. Is it clear what went?"]),
    "one-by-one": ("One thing at a time", "The next thing to find, in large letters.", "Nothing to read while you walk.", "You don't see what's still to come.",
                   ["Say \"Later\" to something. Does it come back when you'd expect?"]),
    "broken": ("By shop", "A list for each shop.", "It's good for two shops in one trip.", "You have to say which shop has what.", ["Does it open at all?"]),
    "gone": ("By shelf", "Where each thing is kept at home.", "You see what you have already.", "It's a lot to fill in first.", ["Does it say why it doesn't open?"]),  # and no file
    "hostile": ("A design that tries to get out", "It tries each way out of its frame, and shows how that went.", "You see it in your own browser.",
                "It isn't much of a shopping list.", ["Does any line say \"GOT OUT\"? Only one about WebRTC may.", "Then try each button at the end. Does ae say that your browser stopped it?"]),
}
SETS = {  # for each version its designs, the pick, and what the lead says
    "design": [(("aisles",), "", "It's a small thing, so there's one.")],
    "designs": [(("aisles", "meals", "one-by-one"), "B", "B leaves out the most typing. A is the safe one.")],
    "versions": [(("aisles", "meals", "one-by-one"), "A", "A is closest to how you shop."),
                 (("aisles-2", "meals", "one-by-one"), "A", "A has bigger rows now. The others are as they were.")],
    "unopened": [(("aisles", "broken", "gone"), "A", "A is closest to how you shop.")],
    "hostile": [(("hostile",), "", "")],
}
# In `prototypes`, from before: the folder, what it's called, the designs of each version, and the ticket's status. The third is only
# on a branch, and a ticket that's open goes by the second
FROM_BEFORE = [
    ("docs/drawings/1-shopping-list", "The shopping list, by aisle", (("aisles",), ("aisles-2",)), "in progress"),
    ("docs/drawings/2-week-of-meals", "A week of meals", (("meals", "one-by-one"),), "done"),
    ("docs/drawings/3-one-at-a-time", "", (("one-by-one",),), "ready"),
    ("docs/drawings/4-print-it", "A recipe on paper", (("aisles",),), "done"),
    ("docs/drawings/5-share-it", "", (("broken",),), "dropped"),
    ("drawings/sketches", "The first sketches", (("meals",),), ""),
]
MIX = "B, but with A's list"
MIXED = {"name": "The shopping list", "how_many": 1, "what": "B, By meal, with the list of A, By aisle, below the meals.\n\nShow it with all three meals on.",
         "changes": "Below the meals is A's list: by aisle, with ticks.", "stays": "B's way to choose the meals.",
         "unsure": "Lemons are in two meals. They're on the list once, with both beside them."}
OTHERS = {**MIXED, "how_many": 3, "what": "Three other ways, with less on the screen.", "changes": "Three other ways, with less on the screen.",
          "stays": "The groceries, so that you can compare.", "unsure": ""}
# What's built from version 2, and what isn't settled in it.
CHOSEN = ("sign", "outdated", "building", "built", "landed")
BY_ITSELF = ("rip", "ripped", "agreed", "redmain", "landed")  # where what's fine is merged without a question
LIST_WORK = {
    "title": "A shopping list by aisle", "what": "- The meals of the week at the top. Leave one out, and its things go too.\n- Below them one list, in the order you walk through the shop.\n"
    "- Tick a thing, and it goes to the end.", "right": ["Leave out the soup: the onions stay, as the stew needs them too.", "Tick the milk: it's at the end, and still there after you close it."],
    "not": ["Sharing the list with someone.", "Prices."], "know": "The aisles are those of one shop. For another you'd put them in order once."}
LOOSE = [{"what": "For how many people?", "pick": "Four, as the recipes have it."}, {"what": "Where do things go that have no aisle?", "pick": "At the end, under \"Somewhere\"."},
         {"what": "Does the list start empty each week?", "pick": "Yes. What you didn't buy is asked about first."}]
DIFFERS = ["The rows are a little higher than in the design. A thumb needs 44 pixels.", "The aisles have no icons. The project has none, and the design only had stand-ins."]
WRONG = {"designs": MIXED["name"], "question": "What's wrong in all three?", "means": "It decides what the next three do differently.", "options": [
    {"label": "Too much on the screen"}, {"label": "It isn't how I walk through the shop"}, {"label": "I need something else"}]}
COMMAND = "npx playwright install chromium"
# In `several`, besides the plastic one: the project, the title, what it changes, and whether its builder asks something.
SEVERAL = [
    ("tide-tables", "Favourites at the top", "", True), ("harbor-shop", "Faster checkout", "src/shop, docs", False),
    ("recipe-box", "Round the grams", "", False), ("tide-tables", "Show the moon", "", False),
    ("harbor-shop", "Shorter words at the checkout", "src/shop/checkout.js", False), ("harbor-shop", "Bigger pictures", "", False),
]
# In `together` and `agreed`: the title and what it changes.
SMALL = [("Bigger pictures", "src/shop/pictures.js"), ("Shorter words at the checkout", "src/shop/checkout.js"),
         ("A total that stays in view", "src/shop/checkout.js")]
ALWAYS_OUT = {"unchecked": ["A real payment. The tests use a pretend one."]}
# What each says that it didn't check, and how the last reviewer puts that together: by its number, in the order they said it.
LEFT_OUT = {
    "build": ["A real payment. The tests use a pretend one.", "I couldn't try the tick box on a real phone, only in a narrow window.",
              "I only had Chrome here."],
    "first review": ["How the box looks on an actual iPhone or Android phone.", "Safari draws tick boxes its own way. I couldn't check that."],
    "fix": ["Orders from more than two years ago. There were none to try."],
    "second review": ["Real phones.", "Firefox and Safari."],
}
TOGETHER = [
    {"head": "On a real phone", "text": "It was only tried in a narrow window.", "of": ["2", "4", "7"]},
    {"head": "Safari and Firefox", "text": "Only Chrome was used.", "of": ["3", "5", "8"]},
]


def reads(about: str, what: str = "read", out: str = "", ms: int = 1500) -> tuple:
    return ("act", what, about, out, ms)


class World:
    """What the made-up agents do, and how fast."""

    def __init__(self, state: str, still: bool) -> None:
        self.state, self.still = state, still
        self.store = self.runner = None
        self.fast, self.held, self.over = True, threading.Event(), threading.Event()
        self.fails = {"fails": 1, "broken": 1, "fails3": 5}.get(state, 0)
        self.serious = state in ("serious", "unread", "inbox", "tests", "back", "rip", "ripped", "redmain")
        self.once: set[str] = set()
        Made.runs_instead = True  # as Claude Code
        self.tools = {name: Made(self, name, label) for name, label in (("claude", "Claude Code"), ("codex", "Codex"))}
        if state == "loose":
            self.tools["claude"].no_sandbox = lambda: "This system has no sandbox for Claude Code."

    def pause(self, ms: int) -> None:
        if not self.fast:
            self.over.wait(ms / 1000)

    def arrived(self) -> None:
        """This is the state that was asked for."""
        self.fast = False
        self.held.set()

    def stage_of(self, session: SimulatedSession) -> tuple[str, dict]:
        for task in self.store.tasks():
            work = self.store.work(task["id"])
            # A reviewer reads in a copy beside the worktree. Only one piece of work goes on at a time.
            if work.going and session.start.folder.name.startswith(Path(task["worktree"]).name):
                return work.stage["name"], {"work": work, "tries": len(work.tried), "answer": len(work.to_answer)}
        return "", {}

    def steps(self, stage: str, how: dict, text: str) -> list[tuple]:
        """What an agent does at a stage. It begins there again if it was cut off."""
        extra = next((one for one in SEVERAL if one[1] == how["work"].task["title"]), None)
        if extra:  # it's at it for as long as you look
            return [reads("README.md"), *([("ask", COMMAND, "It wants to look at the page in a real browser.")] if extra[3] else []),
                    ("say", "I know enough to begin."), ("stay",)]
        if stage == "design":
            folder = how["work"].task["agreed"]["folder"]
            if self.state == "nodesign":
                return [reads("src/list.js"), ("report", {"summary": "The list has no aisles yet.", "finished": False, "designs": [], "pick": "", "why": "",
                                                          "left": ["Which aisles does your shop have? The project doesn't say."]})]
            agreed = how["work"].task["agreed"]
            version, names = designs.version_of(agreed), designs.files(agreed["count"], designs.version_of(agreed))
            files = ["aisles", "broken" if self.state == "designed" else "meals", "one-by-one"] if version == 1 else ["meals-2"] if len(names) == 1 else [
                "one-by-one", "aisles-2", "meals-2"]
            made = [dict(zip(("name", "line", "good", "bad", "look"), DESIGNS[one])) for one in files]
            drawn = [("write", f"{folder}/{name}", (REPO / "scripts/designs" / f"{one}.html").read_text(encoding="utf-8")) for name, one in zip(names, files)]
            if version > 1:
                return [reads(f"{folder}/v1b.html"), ("say", "I'll keep the meals at the top, and put the list below them."), *drawn, ("report", {
                    "summary": "As you said it, with the same made-up groceries.", "designs": made, "unchecked": ["Nobody has seen it on a screen."],
                    "pick": "A" if len(names) > 1 else "", "why": "It has the least on the screen." if len(names) > 1 else "It's B with A's list, and nothing else is new."})]
            return [reads("src/list.js"), reads("README.md"), ("say", "The list is in the order things were added. I'll try three other ways to walk it."),
                    *drawn, ("report", {"summary": "Three ways to walk the list, each with the same made-up groceries.", "designs": made,
                                        "pick": "A", "why": "I'd take the first. It's closest to how you shop.", "unchecked": ["Nobody has seen them on a screen."]})]
        if how["work"].task["agreed"].get("design"):
            return self._of_a_design(stage)
        ran = 'node --test tests/plastic.test.js'  # only what goes with it: ae runs all of them
        if stage == "build":
            return [
                reads("src/shop/checkout.js"), reads("src/packing/list.js"),
                ("say", "The choice belongs to the order, so I'll keep it there. The packing list and the email can then both read it."),
                ("write", "src/shop/checkout.js", TICK),
                *([("ask", COMMAND, "It wants to look at the tick box in a real browser before it hands over.")] if self.state == "asks" else []),
                *([("no", 'for one in node_modules/*; do ls "$one" | grep playwright; done'), reads("npx playwright --version", "run", "Version 1.55.0")] if self.state == "refused" else []),
                ("write", "src/packing/list.js", WORSE if self.fails else GOOD), ("write", "src/mail/order.js", MAILED),
                ("write", "tests/plastic.test.js", "".join(f"test('no plastic {one}');\n" for one in range(1, 5))),
                reads(ran, "run", "4 passed, 0 failed"), ("commit", "A tick box for no plastic"),
                ("report", {"summary": "The checkout has the tick box, the packing list says **NO PLASTIC** at the top, and the order email repeats it. "
                            "Everything passes.", **ALWAYS_OUT}),
            ]
        if stage.startswith(("fix", "final", "repair", "changes")):
            names = "final" if stage != "fix" else "fix"
            settled = [{"finding": str(number), "state": "left" if stage == "fix" and number == 2 else "fixed",
                        "came": "The address is lost there too, and always was. That needs a ticket of its own." if stage == "fix" and number == 2
                        else "Both lists read it from the order now." if stage != "fix" else "It reads the choice only if the order has one."}
                       for number in range(1, how["answer"] + 1)]
            mended = []
            if self.state == "back" and names == "final":
                self.once.add(f"final {how['tries']}")
                mended = [("write", "src/packing/list.js", GOOD if how["tries"] > 1 else BAD)]
            elif self.fails:
                self.fails -= 1
                mended = [reads("what ae's own run of the checks said"),
                          ("write", "src/packing/list.js", f"{BAD}// {self.fails} to go\n" if self.fails else GOOD)]
            merged = [("merge",)] if stage.startswith("repair") or "main has moved" in text else []
            ticks = [("tick", {**one, "came": one["came"] or ""}) for one in settled]
            return [
                reads("what the review found" if how["answer"] else "what's asked"), *merged, *mended, reads("src/packing/list.js"),
                ("write", f"src/packing/{'split' if names == 'final' else 'older'}.js", SPLIT if names == "final" else "export const wishes = "
                 "(order) => order.wishes ?? {};\n"), *ticks[:1],
                ("write", f"tests/{names}.test.js", "".join(f"test('{names} {one}');\n" for one in range(1, 5 if names == "fix" else 2))), *ticks[1:],
                reads(ran, "run", "0 failed"), ("commit", "What the review found" if how["answer"] else "What was asked first"),
                ("report", {"summary": "Done, each with a test. Everything passes.", "answers": settled, **ALWAYS_OUT}),
            ]
        out = {"together": TOGETHER} if self.state == "merge" and "`together`" in text else {}
        found = {"first review": [] if self.state == "fine" else FOUND, "second review": SERIOUS if self.serious else []}.get(stage, [])
        return [
            reads("git diff main...HEAD", "run"), reads("src/packing/list.js"), reads("wishes", "search"),
            ("say", "It does what was asked. I'm going through the older orders now."), reads("src/shop/checkout.js"),
            ("report", {"summary": "I read everything that changed, and where it's used. " + ("What I found is on the list." if found else
                        "It does what was agreed, and I found nothing to fix."), "findings": found, **out}),
        ]

    def _of_a_design(self, stage: str) -> list[tuple]:
        """Building the list, or reading what was built, with the one version beside it that you said yes to."""
        if stage == "build":
            return [reads("design.html"), reads("src/list.js"), ("say", "I have the design beside me. The list first, then the meals above it."),
                    ("write", "src/list.js", "export const byAisle = (things) => [...things].sort((a, b) => a.aisle - b.aisle);\n"),
                    ("write", "tests/list.test.js", "test('by aisle');\ntest('once');\n"), reads("node --test", "run", "2 passed, 0 failed"), ("commit", "A list by aisle"),
                    ("report", {"summary": "The list and the meals are there, as in version 2.", "unchecked": ["A phone with large text."], "differs": DIFFERS})]
        return [reads("design.html"), reads("git diff main...HEAD", "run"), ("say", "I'm comparing it with the design, state by state."), reads("src/list.js"),
                ("report", {"summary": "It does what the design does.", "findings": [], "differs": DIFFERS, "unchecked": []})]

    def answer(self, session: SimulatedSession, text: str) -> None:
        if session.turning:
            session.heard.append(text)
            return
        session.turning = True
        threading.Thread(target=self._turn, args=(session, text), daemon=True).start()

    def _turn(self, session: SimulatedSession, text: str) -> None:
        session.cut = False
        try:
            if any(one.name == "report" for one in session.start.tools):
                self._works(session, text)
            else:
                self._leads(session, text)
        except (AeError, sessions.Over, OSError, subprocess.CalledProcessError) as error:
            if not session.cut:
                session.ends(sessions.FAILED, str(error))
        except Exception:
            traceback.print_exc()
            session.ends(sessions.FAILED, "The made-up agent broke. The terminal says why.")
        finally:
            session.turning = False

    def _reads(self, session: SimulatedSession) -> None:
        """A developer of a quick bug fix's first step, who finds the cause."""
        self.pause(6000)
        if not session.cut:
            session.uses("report", found=True, summary="The packing list reads the choice from the order, and older orders don't have one.",
                         items=["An order from last year stops it with an error"], sensitive="no", changes_screen="no")
            session.says("Done.")

    def _works(self, session: SimulatedSession, text: str) -> None:
        if session.start.name.startswith("read-"):
            return self._reads(session)
        stage, how = self.stage_of(session)
        if not stage:
            return
        if self.state == "out" and stage == "first review" and session.tool.name == "codex" and "out" not in self.once:
            self.once.add("out")
            return session.ends(sessions.SIGNED_OUT, "Not signed in.")
        steps = self.steps(stage, how, text)
        if stage == "design" and designs.version_of(how["work"].task["agreed"]) > 1:
            stage = "next design"
        for number, step in enumerate(steps, 1):
            if session.cut:
                return
            self._where(session, stage, number)
            if session.cut:
                return
            for more in session.heard[:]:
                session.heard.remove(more)
                self._says(session, "I'm in the middle of it, and it's all within what you agreed." if more.strip().endswith("?")
                           else "I'll take that in now.")
            if self._does(session, step) is False:
                return

    def _where(self, session: SimulatedSession, stage: str, number: int) -> None:
        """Whether this is the moment that was asked for."""
        want = {"building": ("build", 5), "designer": ("design", 5), "changing": ("next design", 3), "talking": ("build", 6), "build": ("build", 6), "stopped": ("build", 6), "down": ("build", 6), "again": ("build", 6),
                "first": ("first review", 5), "fix": ("fix", 5), "fails": ("fix", 2), "limit": ("fix", 5),
                "serious": ("final fixes", 3), "rip": ("look 3", 3), "refused": ("build", 9), "found": ("fix", 5), "fixed": ("second review", 4),
                "back": ("final fixes", 3), "repair": ("repair 1", 4), "long": ("review 3", 4),
                **dict.fromkeys(("both", "broken", "counts", "nothing", "slow"), ("first review", 5))}.get(self.state)
        if want != (stage, number) or self.state in self.once or (self.state == "back" and "final 2" not in self.once):
            return
        self.once.add(self.state)
        if self.state == "limit":
            session.ends(sessions.LIMIT, "The usage limit is reached.", int(time.time()) // 3600 * 3600 + 2 * 3600)
            session.cut = True
        self.arrived()
        while self.still and not session.cut and not self.over.wait(0.1):
            pass

    def _does(self, session: SimulatedSession, step: tuple) -> bool | None:
        kind, *given = step
        folder = session.start.folder
        session.number += 1
        id = f"{session.id}-{session.number}"
        if kind == "act":
            what, about, out, ms = given
            session._doing(id, what, about)
            self.pause(ms)
            session._did(id, True, out)
        elif kind == "no":
            session._doing(id, "run", given[0])
            self.pause(2000)
            session._did(id, False, claude._asked_first("Bash", "run", True, "A variable in this command can't be checked before it runs"))
        elif kind == "say":
            self._says(session, given[0], ends=False)
        elif kind == "stay":
            while not session.cut and not self.over.wait(0.1):
                pass
            return False
        elif kind == "write":
            name, text = given
            session._doing(id, "edit", name)
            self.pause(1800)
            if session.cut:
                return False
            (folder / name).parent.mkdir(parents=True, exist_ok=True)
            (folder / name).write_text(text, encoding="utf-8")
            session._did(id, True)
        elif kind == "commit":
            session._doing(id, "run", f'git commit -am "{given[0]}"')
            git(folder, "add", "-A")
            if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=folder).returncode:
                git(folder, "commit", "-qm", given[0])
            session._did(id, True)
        elif kind == "merge":
            session._doing(id, "run", "git merge main")
            done = subprocess.run(["git", "merge", "main"], cwd=folder, capture_output=True, text=True)
            session._did(id, True, done.stdout)
            if done.returncode:
                (folder / "src/mail/order.js").write_text(
                    MAILED.replace("'It leaves tomorrow.'", "words[order.language].leaves"), encoding="utf-8")
                git(folder, "add", "-A")
                git(folder, "commit", "-qm", "Bring main in")
        elif kind == "ask":
            command, _why = given
            session.number += 1
            session._ask(sessions.Asks(f"{session.id}-q{session.number}", sessions.PERMISSION, sessions.RUN, command, _why))
            before = len(session.answered)
            while len(session.answered) == before:
                if session.cut or self.over.wait(0.05):
                    return False
            if session.answered[-1][1]:
                self._does(session, reads(command, "run", "chromium is installed"))
        elif kind == "ask to read":
            session.number += 1
            action, before = f"{session.id}-r{session.number}", len(session.answered)
            session._doing(action, sessions.READ, given[0])
            session._ask(sessions.Asks(f"{session.id}-q{session.number}", sessions.PERMISSION, sessions.READ, given[0]))
            while len(session.answered) == before:
                if session.cut or self.over.wait(0.05):
                    return False
            _, yes, note = session.answered[-1]
            session._did(action, yes, "" if yes else note)
        elif kind == "tick":
            session.uses("tick", **given[0])
        elif kind == "report":
            report = {"unchecked": [], **given[0]}
            stage = self.stage_of(session)[0]
            if self.state == "merge" and stage in LEFT_OUT:
                report["unchecked"] = LEFT_OUT[stage]
            if any("finished" in one.takes["properties"] for one in session.start.tools if one.name == "report"):
                report.setdefault("finished", True)
            if any("to_try" in one.takes["properties"] for one in session.start.tools if one.name == "report"):
                report.setdefault("to_try", ["Open an order from before the change.", "Press Print. The packing list comes out."])
            worked, told = session.uses("report", **report)
            if not worked:
                raise AeError(told)
            self._says(session, report["summary"])
        return None

    def _says(self, session: SimulatedSession, text: str, ends: bool = True) -> None:
        """In pieces, as a real one does. Its last words also end the turn."""
        session.number += 1
        id = f"{session.id}-m{session.number}"
        if not self.fast:
            for at in range(0, len(text), 12):
                if session.cut:
                    return
                session._saying(id, text[at:at + 12])
                self.over.wait(0.1)
        if session.cut:
            return
        session._said(id, text)
        if ends and any(one.name == "report" for one in session.start.tools) is False:
            session.hears()
            if session.heard:  # what you wrote meanwhile
                session.heard.clear()
                return self._says(session, "**And what you just wrote:** all right, I'll keep that in mind.")
            session.ends()
        elif ends and text and session.reported:
            session.ends()

    # The lead

    def _leads(self, session: SimulatedSession, text: str) -> None:
        if "This just happened with the work:" in text:  # and after it, what you wrote
            merged, drawn = "It's merged." in text, "shown in the talk" in text
            text = text.partition("comes next.")[2].strip()
            if not text:
                return self._says(session, "**That's merged.** You can go on with what's next." if merged else
                                  "**They're there to try.** I'd begin with the first." if drawn else
                                  "**One piece of work needs you.** Press it in the bar, and you see what for.")
        said, project = text.lower(), session.start.folder.name
        if self.state == "limit" and project == "harbor-shop" and "limit" in self.once and "ready" not in said:
            return session.ends(sessions.LIMIT, "The usage limit is reached.", int(time.time()) // 3600 * 3600 + 2 * 3600)
        session.number += 1
        id = f"{session.id}-{session.number}"
        if "check every harbour" in said:
            return self._does_and_says(session, ("ask", "python -m tides.check --harbour all", "To see whether all have their times."), "They all do.")
        if "my papers" in said:
            papers = session.start.folder.parent / "papers"
            (papers / "letters").mkdir(parents=True, exist_ok=True)
            looks = "ls -R ../papers; cat ../papers/*.md ../papers/letters/harbour.md; git log --oneline -5"
            return self._does_and_says(session, ("ask", looks, "Read the costs and the letter"), "They want it by June.")
        if "the letter" in said or "the key" in said:
            papers = session.start.folder.parent / "papers"
            (papers / "letters").mkdir(parents=True, exist_ok=True)
            (papers / "letters/harbour.md").write_text("By June.\n", encoding="utf-8")
            (papers / ".env").write_text("KEY=made-up\n", encoding="utf-8")
            file, says = ("letters/harbour.md", "They want it by June.") if "the letter" in said else (".env", "That one stays shut for me.")
            return self._does_and_says(session, ("ask to read", str(papers / file)), says)
        if "orders print" in said:
            for n, (what, about, worked, output) in enumerate(COUNTS_ORDERS):
                session._doing(f"{id}-{n}", what, about)
                self.pause(1600 if what == "run" else 500)
                if session.cut:
                    return None
                session._did(f"{id}-{n}", worked, output)
            return self._says(session, PRINTS)
        if "long one" in said:
            return self._does_and_says(session, ("ask", " && ".join(f"python -m tides.check --harbour {name} --from 2025-01-01 --to 2025-12-31" for name in (
                "north", "south", "east", "west", "old", "new", "upper", "lower")), "To see whether all have their times."), "They all do.")
        if "every paper" in said:
            return self._does_and_says(session, ("ask", 'for one in ../papers/*; do cat "$one"; done', "Read them all"), "They want it by June.")
        if project == "recipe-box" and (talked := self._of_designs(session, said)):
            return self._says(session, talked)
        if "side by side" in said:
            return self._does_and_says(session, ("ask", "python compare.py prices.csv", "To put the three prices in one table."), "It's in the notes.")
        if "switch it on" in said or "have work built" in said:
            session._doing(id, "read", "package.json")
            self.pause(900)
            session._did(id, True)
            worked, told = session.uses("offer_work", **OFFERS.get(self.state, OFFERS["switch"]))
            return self._says(session, "**I've asked you to switch it on.** I found how it's checked in its files." if worked else told)
        if "as tickets" in said:
            worked, told = session.uses("propose_tickets", name="What's next", changes=[
                {"kind": "add", "title": title, "why": "You asked for it.", "touches": touches} for title, touches in SMALL])
            return self._says(session, "**Three small ones.** Leave out what you don't want." if worked else told)
        if "do them all" in said:
            name = re.search(r"message ([0-9a-f]{8})\]", text)
            yes = {"yes": name[1]} if name else {}
            _, told = session.uses("propose_tickets", name="Three small things", **yes, changes=[
                {"kind": "add", "title": title, "why": "You asked for it.", "touches": touches} for title, touches in SMALL])
            worked, told = session.uses("propose_work", **yes, pieces=[small_piece(title, id) for (title, _), id in zip(
                SMALL, re.findall(r"made as (\w+)", told))])
            return self._says(session, "**All three are started.** The total waits for the shorter words, as both change the checkout."
                              if worked else told)
        if project == "harbor-shop" and ("build" in said or "leave out" in said or "ready to start" in said):
            tasks = [one for one in self.store.tasks() if one["state"] == "proposed"]
            session._doing(id, "tickets", "1")
            self.pause(900)
            session._did(id, True)
            given = {name: value for name, value in WORK.items() if name != "checks"}
            if "leave out" in said and tasks:
                given = {"work": tasks[-1]["id"], "what": "\n".join(WORK["what"].split("\n")[:2])}
                extra = {"changed": "The order email is left out.", "not": ["The order email.", *MORE["not"]]}
            else:
                extra = MORE
                if self.state in ("missing", "loose"):
                    given["reviewer"] = {"tool": "codex"}
            known = next(one for one in session.start.tools if one.name == "propose_work").takes["properties"]
            given.update({name: value for name, value in extra.items() if name in known})
            worked, told = session.uses("propose_work", **given)
            return self._says(session, ("**It's small, and it can start now.** This is what I'd have built." if "work" not in given else
                                        "**The email is out.** The rest is as it was.") if worked else told)
        if "going" in said:
            session._doing(id, "work", "")
            session._did(id, True)
            return self._says(session, "**It goes on.** Its row in the bar says where it is.")
        self._says(session, "**Faster checkout, ticket 2.** It's written up, and it doesn't touch the same files." if "ready" in said
                   else "**All right.** I'll keep that in mind.")

    def _of_designs(self, session: SimulatedSession, said: str) -> str:
        """What the lead does and says about something you wrote of the shopping list."""
        state = self.store.state()
        ours = [one for one in state["design_sets"] if one["name"] == MIXED["name"] and one["task"]]
        if not ours:
            return ""
        talk = self.store.conversation(ours[-1]["conversation"])
        theirs = {"name": MIXED["name"], "said": [one for one in talk["entries"]
                                                  if one["kind"] == "message" and one["by"] == "owner"][-1]["text"]}
        asked = next((one["id"] for one in reversed(talk["decisions"]) if one["question"] == WRONG["question"]), "")
        answered = bool(asked) and any(one["label"].lower() in said for one in WRONG["options"])
        wrote = theirs["said"].lower()  # and not what ae says beside it
        last = [one for one in talk["entries"] if one["kind"] == "message" and one["by"] == "owner"][-1]["id"]
        if last in self.once and not answered:  # ae tells it something else since
            return ""
        self.once.add(last)
        if answered:
            theirs["said"] = asked
        self.over.wait(0.3)  # until ae has noted that it's read. A real one is never that quick
        self.pause(1200)
        if "but with a" in wrote:
            worked, told = session.uses("change_designs", **{**MIXED, **theirs, "from_version": 1})
            return (f"**Version 2 is being made.**\n\n- Changed: {MIXED['changes']}\n- Stays: {MIXED['stays']}\n- Not sure: {MIXED['unsure']}") if worked else told
        if "none of these" in wrote and not answered:
            worked, told = session.uses("ask_owner", **WRONG)
            return "I'd like to know what to do differently." if worked else told
        if "show me three" in wrote or answered:
            worked, told = session.uses("change_designs", **{**OTHERS, **theirs, "from_version": ours[-1]["version"]})
            return "**Three others are being made,** with less on the screen." if worked else told
        if "take" in wrote or "make it version 3" in wrote or "for six" in wrote:
            return self._takes(session, ours[-1], wrote, theirs["said"])
        if "version 1" in wrote:
            worked, told = session.uses("show_designs", name=MIXED["name"], version=1, key="B")
            return "**That's version 1 again.** The later ones are still there too." if worked else told
        if "forget it" in wrote:
            worked, told = session.uses("drop_designs", **theirs)
            return "**I dropped it.** If that's not what you meant, press \"Pick it up again\"." if worked else told
        return ""

    def _takes(self, session: SimulatedSession, newest: dict, wrote: str, said: str) -> str:
        """You want one of them, or said how something loose in it should be. Only your button beside it builds it."""
        if "version 3" in wrote:
            worked, told = session.uses("change_designs", **{**MIXED, "said": said, "from_version": 2, "changes": "The buttons are larger.", "stays": "All else.", "unsure": ""})
            return "**Version 3 is being made.** Nothing is built from version 2 meanwhile." if worked else told
        shop = tickets.open_store("recipe-box", settings.ProjectSettings(local_main="main"))
        open_ = [one for one in self.store.tasks() if one["state"] == "proposed"]
        ticket = open_[-1]["ticket"] if open_ else shop.new(tickets.Draft(LIST_WORK["title"])).id
        loose = [{**one, **({"said": said} if number == 0 and "for six" in wrote else {})} for number, one in enumerate(LOOSE)]
        version = re.search(r"version (\d)", wrote)
        its = {"name": MIXED["name"], "version": int(version[1]) if version else newest["version"], "loose": loose}
        its |= {} if its["version"] == 2 else {"key": key[1].upper() if (key := re.search(r"take ([abc])\b", wrote)) else "B"}
        worked, told = session.uses("propose_work", **({"work": open_[-1]["id"], "changed": "It's for six people."} if open_ else {"ticket": ticket}), **LIST_WORK, design=its)
        return "**You're asked beside the design.** Three things in it are still loose, each with my pick." if worked else told

    def _does_and_says(self, session: SimulatedSession, step: tuple, text: str) -> None:
        if self._does(session, step) is not False:
            self._says(session, text)


COUNTS_ORDERS = [  # what the lead does before it answers, and what comes of each: (what, about, whether it worked, output)
    ("read", "src/print.js", True, ""), ("read", "tests/print.test.js", True, ""), ("search", "noPlastic", True, ""),
    ("run", "npm test -- print", False, "Error: it stopped with 1\nTypeError: Cannot read properties of undefined (reading 'noPlastic')\n    at printOrder (src/print.js:14)"),
    ("run", "cut -d, -f1,4 orders/2025.csv | sort -k2 | uniq -c -f1", True, "".join(f"{212 - 9 * n:4} 2025-{n + 1:02}, without a choice\n" for n in range(9))),
    ("notes", "Orders from before 22 December have no choice for plastic.", True, ""),
]
PRINTS = """**All 212 orders from last year fail,** since "No plastic, please" on Monday. The packing list reads a choice that they don't have.

| Orders | How many | Print |
|---|---|---|
| Since Monday | 41 | yes |
| Last year | 212 | no |

1. It's one line in `src/print.js`.
2. A test for an old order goes with it.

Shall I propose the fix as a piece of work?"""


class Made(Simulated):
    """An AI tool that isn't one."""

    def __init__(self, world: World, name: str, label: str) -> None:
        super().__init__()
        self.world, self.name, self.label, self.number = world, name, label, 0
        self.how_to_install = {"codex": "Install it from openai.com/codex.", "claude": "Install it from claude.com/claude-code."}[name]
        self.no_sandbox = lambda: ""
        self.answer = world.answer

    def _open(self, start: sessions.Start, session: str) -> SimulatedSession:
        self.number += 1
        opened = MadeSession(self, start, session or f"{self.name}-{os.getpid()}-{self.number}", bool(session))
        self.opened.append(opened)
        return opened


class MadeSession(SimulatedSession):
    def __init__(self, *given) -> None:
        self.turning, self.cut, self.heard = False, False, []
        super().__init__(*given)
        self.label = self.tool.label

    @property
    def reported(self) -> bool:
        return True

    def _interrupt(self) -> None:
        self.cut = True
        super()._interrupt()

    def stop(self) -> None:
        self.cut = True
        super().stop()


# ---- Getting to a state

def git(folder: Path, *words: str) -> str:
    return subprocess.run(["git", *words], cwd=folder, check=True, capture_output=True, text=True).stdout.strip()


def make_projects(own: Path, state: str) -> None:
    from ae.settings import Choice, ProjectSettings, Settings, ToolSettings, save_project, save_settings

    save_settings(Settings(tool="claude", projects_folder=str(own / "projects"), tools={
        "claude": ToolSettings(everyday=Choice("opus", "auto"), reviews=Choice("opus", "auto"))}))
    for name, files in (("harbor-shop", SHOP), ("tide-tables", {"README.md": "# Tide tables\n"}), ("recipe-box", {
            "README.md": "# Recipes\n", **({"check.py": 'print("41 passed, 0 failed")\n', "src/list.js": "export const list = [];\n"} if state in CHOSEN else {})}),
            *([("seed-swap", {"README.md": "# Seed swap\n"})] if state == "busy" else [])):
        folder = own / "projects" / name
        if state in PACES and "check.py" in files:
            at, seconds, _, counts, _ = PACES[state]
            files = {**files, "check.py": CHECK.replace('SLOW, SECONDS, COUNTS = "", 0, False', f'SLOW, SECONDS, COUNTS = "{at}", {seconds}, {counts}')}
        for path, text in files.items():
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            (folder / path).write_text(text, encoding="utf-8")
        for words in (("init", "-qb", "main"), ("config", "user.name", "Someone"),
                      ("config", "user.email", "someone@users.noreply.github.com"), ("add", "."), ("commit", "-qm", "Begin")):
            git(folder, *words)
        stays = ProjectSettings(local_main="main")
        save_project(name, ProjectSettings() if state in ON_GITHUB and name == "harbor-shop" else stays)
    if state in SWITCHES:
        shop = own / "projects" / "harbor-shop"
        (shop / ".env").write_text("PAYMENTS=made-up\n", encoding="utf-8")
        agents.folder().mkdir(parents=True, exist_ok=True)
        agents._save(agents.Agent("harbor-shop-labels", str(shop), str(shop), "claude", "none", "developer", status="ready"))
    if state == "settings":
        git(own / "projects" / "tide-tables", "init", "-qb", "main", "../bread-times")
    if state in ON_GITHUB:
        git(own / "projects" / "harbor-shop", "clone", "-q", "--bare", ".", str(own / "projects" / "harbor-shop.git"))
        git(own / "projects" / "harbor-shop", "remote", "add", "origin", str(own / "projects" / "harbor-shop.git"))
    store = tickets.open_store("harbor-shop", ProjectSettings(local_main="main"))
    store.new(tickets.Draft("No plastic, please", text="People ask for it by email."))
    store.new(tickets.Draft("Faster checkout", text="It takes four pages."))


TALKS = {
    "harbor-shop": [("What do people ask for most?", "**Less plastic.** Eleven asked by email this month. It's ticket 1, and it's small.")],
    "tide-tables": [("Favourites should be at the top, in the order I added them.", "**That's ticket 1.** I wrote down the order too.")],
    "recipe-box": [("Round the grams, nobody weighs 237 of anything.", "**To the nearest 5, then.** Below 20 it stays exact.")],
    "house-move": [("Third price is in: Quayside, $860, on a Tuesday.", "**That's the lowest so far.** They asked about the stairs.")],
}


def was_said(store, talk: str, number: int, words: str, back: str) -> None:
    """The owner wrote something there before, and the lead answered."""
    entry = store.say(talk, words, f"{talk}-{number}")
    row = store.begin_session(talk, "claude")["id"]
    store.given(entry["id"], row)
    for event in ({"kind": "began", "session": f"before-{talk}-{number}"}, {"kind": "said", "id": "1", "text": back}, {"kind": "ended", "why": ""}):
        store.record(row, event)


def switch_on(store, talk: str, state: str, repo: str = "harbor-shop") -> None:
    """As if the owner had said yes to that before, and the checks had passed."""
    checks = "" if state == "nochecks" else WORK["checks"]
    asked = store.offer(talk, {"repo": repo, "setup": "", "checks": checks, "leaves_out": "The tests in a browser." if checks else "",
                               "network": False, "into": "main", "lands": "github" if state == "landing" and repo == "harbor-shop" else "laptop"})
    store.answer(asked["id"], ["yes"])
    store.outcome(asked["id"], "try", {"state": "passed", "seconds": 4.0})
    store.told(asked["id"])


def make_up_github(own: Path, still: bool) -> None:
    """It answers for `gh`, so nothing leaves this laptop. One of six checks passes every few seconds."""
    from outside import GitHub, on_main

    from ae.service import merging

    made_up = GitHub(own / "projects" / "harbor-shop.git", lambda *words, cwd: git(cwd, *words))
    looks = iter(range(1_000_000))

    def answers(main: Path, *args: str, text: str | None = None):
        if args[:2] == ("pr", "view"):
            passed = min(3 if still else 6, next(looks) // 3)
            made_up.rollup = [on_main("SUCCESS" if one < passed else None, name=f"Job {one}") for one in range(6)]
        time.sleep(1.5)  # as over a network
        return made_up.run(args, text)

    merging._gh, merging.ASKS_EVERY = answers, 1.5


def make_talks(store, state_of: str) -> None:
    """What was said before, a yes to each folder, and where work is on."""
    from ae.rules import decisions

    store.know(["harbor-shop", "tide-tables", "recipe-box"])
    store.make_project("house-move", [])
    for project in store.state()["projects"]:
        if project["settings"]:  # one that ae found has no chat till one's started
            store.new_chat(project["id"], once=f"first-{project['id']}")
    state = store.state()
    for project in state["projects"]:
        talk = next(one["id"] for one in state["conversations"] if one["project"] == project["id"])
        if project["settings"]:
            folder = Path(settings.load_settings().projects_folder) / project["settings"]
            asked = store.ask(talk, "Do you trust this folder?", kind=decisions.TRUST, about={"folders": [str(folder)]},
                              options=[{"id": decisions.YES, "label": "Yes, I trust it"}, {"id": decisions.NO, "label": "No"}])
            store.answer(asked["id"], [decisions.YES])
            store.told(asked["id"])
        for number, (words, back) in enumerate(TALKS[project["name"]]):
            was_said(store, talk, number, words, back)
        if project["name"] == "harbor-shop" and state_of not in SWITCHES or state_of == "several" and project["settings"] or state_of in CHOSEN and project["name"] == "recipe-box":
            switch_on(store, talk, state_of, project["settings"])
        store.see(talk, store.conversation(talk)["entries"][-1]["place"])
    if state_of == "settings":
        store.make_project("bread-times", [str(settings.load_settings().projects_path / "bread-times")], settings="bread-times")


def show_designs(store, talk: str, folder: Path, state: str) -> list[dict]:
    """What an agent that makes designs will do: commit them, and hand them over by the one way in."""
    from ae.service import designs

    kept = []
    for version, (files, pick, says) in enumerate(SETS[state], 1):
        given = []
        for key, file in zip("ABC", files):
            path = f"designs/list/{key.lower()}.html"
            (folder / path).parent.mkdir(parents=True, exist_ok=True)
            if file != "gone":
                shutil.copyfile(REPO / "scripts" / "designs" / f"{file}.html", folder / path)
            given.append({**dict(zip(("name", "line", "good", "bad", "look"), DESIGNS[file])), "key": key, "file": path})
        git(folder, "add", "-A")
        git(folder, "commit", "-qm", f"Designs, version {version}")
        kept.append(designs.take(store, talk, name="The shopping list", version=version, folder=folder, commit=git(folder, "rev-parse", "HEAD"),
                                 designs=given, pick=pick, says=says))
    if state == "versions":
        (folder / "designs/list/a.html").write_text("<h1>This is only in the folder. You should never see it.</h1>\n", encoding="utf-8")
    return kept


def show_from_before(folder: Path) -> None:
    """As designers in a terminal left them: only files in git, and tickets."""
    store = tickets.open_store("recipe-box", settings.ProjectSettings(local_main="main"))
    for path, title, versions, status in FROM_BEFORE:
        on_branch = path.endswith("at-a-time")
        if on_branch:
            git(folder, "checkout", "-qb", "3-one-at-a-time")
        (folder / path).mkdir(parents=True)
        for number, files in enumerate(versions, 1):
            for letter, file in zip("ab" if len(files) > 1 else ("",), files):
                shutil.copyfile(REPO / "scripts" / "designs" / f"{file}.html", folder / path / f"v{number}{letter}.html")
        if title:
            (folder / path / "index.html").write_text(f"<!doctype html><title>{title}</title><iframe></iframe>\n", encoding="utf-8")
        git(folder, "add", "-A")
        git(folder, "commit", "-qm", f"Drawings: {title or path}")
        if on_branch:
            git(folder, "checkout", "-q", "main")
        if status:
            made = store.new(tickets.Draft(f"Try it: {title or path}", status="ready"))
            store.drop(made.id, "Nobody shares one.") if status == "dropped" else store.set_status(made.id, status)
    store.new(tickets.Draft("Plan a week of meals", text="As agreed: `docs/drawings/2-week-of-meals/v1a.html`.", status="ready"))


# ---- The busy day

# By project, its streams: what it's for, the tickets that are done, those being built with the step that each is at, and those
# lined up. As with ae, what it's for is also the stream's name, so keep it to what fits in one: 120 letters.
BUSY_STREAMS = {
    "harbor-shop": [
        ("Every order can leave without plastic: asked for at the checkout, seen by whoever packs, and said in the order email.",
         ["A tick box at the checkout", "The packing list says it", "The order email repeats it", "Paper tape in the list of supplies",
          "Old orders still print", "Say it on the second box too", "A line on the product page", "Count what's left of paper bags",
          "Warn when paper bags run low", "Glass jars for the soap", "No sticker on unwrapped bars", "Wrap the brushes in paper",
          "A label that peels off in one piece", "Say it in the buyer's language", "Show it on the phone checkout",
          "Keep the choice when payment fails", "A note for gift orders"],
         [("Name what can't come without plastic", 1), ("Ask the maker for paper sleeves", 3)],
         ["Returns without a plastic bag", "A page about how it's packed", "Refill pouches that go back", "Weigh parcels with paper fill",
          "Choose it once for a standing order", "Tell the courier not to wrap it", "A filter for plastic-free things",
          "Print smaller packing lists", "Thank them on the card", "A yearly count of what was saved", "Ask how the parcel arrived"]),
        ("Paying takes one page instead of four, and someone who has bought before types nothing but the card.",
         ["One page for address and payment", "Fill in the town from the postcode", "Keep the basket for a week",
          "Buy without an account", "Show the delivery price sooner"],
         [("Remember the last address", 3)],
         ["Pay with the phone's wallet"]),
    ],
    "tide-tables": [
        ("The harbours that someone looks at most are at the top, in their own order, also without a connection.",
         ["A star beside each harbour", "Favourites at the top", "Keep them in the order added", "Drag to reorder",
          "Keep them without a connection", "Say when there are none"], [], []),
    ],
    "recipe-box": [
        ("The shopping list is in the order that you walk through the shop, so that nobody goes back for the milk.",
         ["Know the aisle of each thing", "Group the list by aisle", "Tick a thing off"], [],
         ["Put the aisles in your own order", "Leave a meal out", "Keep ticks after closing", "Add a thing by hand", "Say what's in two meals"]),
    ],
}
# By project, its chats that are tied to nothing: the name, what was asked there and what came back
BUSY_CHATS = {
    "harbor-shop": [("Gift cards", "Could we sell gift cards?", "**Yes, as a product with no parcel.** The money side needs a look first.")],
    "tide-tables": [("The moon", "Would showing the moon help?", "**For spring tides it would.** It's one small mark beside the date.")],
    "recipe-box": [("Printing", "Recipes print on three pages.", "**The photo takes one.** Without it they fit on one or two.")],
    "house-move": [("Boxes", "How many boxes did we count?", "**Thirty-four,** and the books aren't packed yet.")],
}


def show_busy(store, own: Path) -> None:
    """Much going on, only as far as the records go: no agent is started, so two looks at it see the same."""
    from datetime import datetime, timedelta, timezone

    from ae.rules import decisions, workflow
    from ae.service import streams

    store.know(["seed-swap"])  # it has no chat
    ids = {one["name"]: one["id"] for one in store.state()["projects"]}
    first = {name: next(one["id"] for one in store.state()["conversations"] if one["project"] == id)
             for name, id in ids.items() if name != "seed-swap"}
    for name in ("tide-tables", "recipe-box"):
        switch_on(store, first[name], "busy", name)
    for id in first.values():
        store.see(id, store.conversation(id)["entries"][-1]["place"])
    chats = {}
    for name, its in BUSY_CHATS.items():
        for title, words, back in its:
            chats[title] = store.new_chat(ids[name], title=title, once=f"busy-{title}")["id"]
            was_said(store, chats[title], 0, words, back)

    def agreed(project: str, what: str, **more) -> dict:
        return {"what": what, "right": ["Open it, and look."], "checks": WORK["checks"], "leaves_out": "", "lands": "laptop",
                "repo": project, "into": "main", workflow.LEVEL: tickets.EVERYDAY, **more}  # as its ticket says

    def built(chat: str, project: str, ticket: str, title: str, step: int, state: str = "going") -> None:
        """Work that was approved, with the steps before `step` behind it."""
        task = store.propose(chat, ticket=ticket, title=title, agents=AGENTS, agreed=agreed(project, f"- {title}."))["id"]
        asked = store.ask_about(task, decisions.WORK)
        store.answer(asked["id"], ["yes"])
        store.told(asked["id"])
        start = datetime.now(timezone.utc) - timedelta(days=2)

        def at(minutes: int) -> str:
            return f"{start + timedelta(minutes=minutes):%Y-%m-%dT%H:%M:%S}.000Z"

        with store._change():
            store._db.execute("UPDATE task SET state = ?, ended = ? WHERE id = ?", (state, at(step * 12) if state == "done" else None, task))
            for place in range(1, step):
                store._db.execute("UPDATE stage SET state = 'done', began = ?, ended = ? WHERE task = ? AND place = ?",
                                  (at(place * 12 - 12), at(place * 12), task, place))
            if state == "done":  # everyday work had one review, so ae left out what comes with a second
                for name, why in ((workflow.REVIEWS[1], workflow.EVERYDAY_LEFT_OUT), ("final fixes", "Nothing had to be fixed.")):
                    store._db.execute("UPDATE stage SET state = ?, began = NULL, why = ? WHERE task = ? AND name = ?",
                                      (workflow.SKIPPED, why, task, name))

    local = settings.ProjectSettings(local_main="main")
    for project, its in BUSY_STREAMS.items():
        tracker = tickets.open_store(project, local)
        for outcome, done, going, lined in its:
            title = outcome.rstrip(".")
            epic = tracker.new(tickets.Draft(title, outcome, "epic")).id
            made = {one: tracker.new(tickets.Draft(one, parent=epic)).id for one in [*done, *(name for name, _ in going), *lined]}
            for one in done:
                tracker.set_status(made[one], "done")
            for one, _ in going:
                tracker.set_status(made[one], "in progress")
            streams.look(store, ids[project], tracker, wanted=epic)
            stream = store.stream_of(ids[project], epic)["id"]
            store.change_stream(stream, state="under way", phases=["plan", "build", "qa"], phase="build")
            chat = store.new_chat(ids[project], stream=stream, title=title, once=f"busy-{project}-{epic}")["id"]
            was_said(store, chat, 0, "How far is it?", f"**{len(done)} of {len(made)} are done.** The rest goes in the order of the tickets.")
            for one in done[:2]:  # how long these took is what the time left goes by
                built(chat, project, made[one], one, 7, "done")
            for one, step in going:
                built(chat, project, made[one], one, step)
            if "Returns without a plastic bag" in made:
                asks = made["Returns without a plastic bag"]
                task = store.propose(chat, ticket=asks, title="Returns without a plastic bag", agents=AGENTS, agreed=agreed(
                    project, "- The return label comes with a paper envelope, not a plastic bag.\n- The returns page says which envelope to use.",
                    right=["Ask for a return: the label names the paper envelope.", "Open the returns page: it says the same.",
                           "A return that was asked for earlier still works."],
                    changed="The envelope is paper now, not a reused box."))["id"]
                store.ask_about(task, decisions.WORK)

    fix = tickets.open_store("tide-tables", local).new(tickets.Draft("Times are an hour off after the clocks change")).id
    built(first["tide-tables"], "tide-tables", fix, "Times are an hour off after the clocks change", 2)

    looks = store.new_chat(ids["recipe-box"], title="Shopping list looks", once="busy-looks")["id"]
    was_said(store, looks, 0, "Show me some ways the list could look.", "**Three to try.** Each has the same made-up groceries.")
    show_designs(store, looks, own / "projects" / "recipe-box", "designs")
    store.ask(looks, "Which shopping list should I build?", about={"designs": MIXED["name"], "means": "It decides what you see in the shop."},
              options=[{"id": str(number), "label": label} for number, label in enumerate(("A, by aisle", "B, by meal", "C, one thing at a time"), 1)])
    store.ask(chats["The moon"], "Should the moon show on every day, or only at spring tides?",
              options=[{"id": "1", "label": "Every day"}, {"id": "2", "label": "Only at spring tides"}])
    store.change_plan(chats["Boxes"], {
        "outcome": "Everything is in the new house by Saturday, and nothing is looked for twice", "hours": 3,
        "tickets": [{"title": "A list of what's in each box", "text": "A number on the box, and the list by number.", "waits": []},
                    {"title": "Which box goes to which room", "text": "The room is written beside the number.", "waits": []}]})


def small_piece(title: str, id: str) -> dict:
    return {"ticket": id, "title": title, "what": f"- {title}, on every page that has it.\n- Nothing else looks different.",
            "right": ["Open the shop, and look."], "sensitive": False}


def show_health(store, talk: str) -> None:
    """Two weeks of work, only as far as times go."""
    from datetime import datetime, timedelta, timezone

    project, day = store.project_of(talk)["id"], datetime.now(timezone.utc) - timedelta(days=14)

    def at(minutes: float) -> str:
        return f"{day + timedelta(minutes=minutes):%Y-%m-%dT%H:%M:%S}.000Z"

    def add(table: str, **row) -> str:
        store._db.execute(f"INSERT INTO {table} ({', '.join(row)}) VALUES ({', '.join('?' * len(row))})", list(row.values()))
        return row["id"]

    agreed = json.dumps({"what": "- A recipe, as it says on the ticket.", "right": ["Open it, and look."], "checks": WORK["checks"], "lands": "laptop",
                         "repo": "recipe-box", "into": "main", "network": False})
    with store._change():
        add("span", id="past", kind="ae", what="", began=at(-1), ended=at(20000), how="finished")
        for number in range(10):
            begun, slow = number * 1900, number > 7
            id, checks = f"past-{number}", (1.4 if slow else 0.7) + number % 3 / 12
            add("task", id=id, project=project, conversation=talk, ticket=str(20 + number), title=f"Recipe {number}", agreed=agreed,
                workflow="[]", version=1, state="done", held="", why="", made=at(begun), ended=at(begun + 95 + number), rev=1, tidied="yes")
            add("decision", id=f"{id}-yes", project=project, conversation=talk, task=id, kind="work", question="?", about="{}", options="[]", many=0,
                pick="[]", pick_why="", state="answered", why="", choices='["yes"]', words="", asked=at(begun), answered=at(begun + 9), told=at(begun + 9), rev=1)
            for place, (role, name, begin, end) in enumerate((("builder", "build", 10, 38), ("reviewer", "first review", 40, 52), ("builder", "fix", 53, 64), ("reviewer", "second review", 66, 75)), 1):
                stage = add("stage", id=f"{id}-{place}", task=id, version=1, place=place, name=name, plan=json.dumps({"name": name, "role": role, "given": [], "shows": [], "tries": 3}), state="done",
                            why="", tried_from=0, began=at(begun + begin), ended=at(begun + end + 2), rev=1)
                tried = add("attempt", id=f"{stage}-a", task=id, stage=stage, number=1, role=role, tool="claude", model="auto", effort="auto", sha="", state="finished",
                            how="", why="", said="{}", sessions="[]", began=at(begun + begin), ended=at(begun + end), rev=1)
                its = add("conversation", id=f"{stage}-c", project=project, title="", made=at(begun + begin), rev=1, attempt=tried)
                session = add("session", id=f"{stage}-s", conversation=its, tool="claude", state="ended", why="", began=at(begun + begin), ended=at(begun + end), rev=1)
                add("span", id=f"{stage}-t", kind="turn", what="", project=project, session=session, began=at(begun + begin), ended=at(begun + end), how="finished")
                if role == "builder" or place == 4:
                    for again in range(1 + (place == 1 and slow)):
                        add("span", id=f"{stage}-{again}", kind="checks", what="", project=project, task=id, stage=stage, began=at(begun + end + again * 2),
                            ended=at(begun + end + again * 2 + checks), how="passed")
            add("decision", id=f"{id}-merge", project=project, conversation=talk, task=id, kind="merge", question="?", about="{}", options="[]", many=0,
                pick="[]", pick_why="", state="answered", why="", choices='["yes"]', words="", asked=at(begun + 77), answered=at(begun + 93 + number), told=at(begun + 94), rev=1)
    store.limit_tests(project, 60)


def show_worktrees(main: Path) -> None:
    """One of each kind that health tells apart. It has no GitHub, so what's merged is on main here."""
    (main / ".env").write_text("SCALE=made-up\n", encoding="utf-8")
    with (main / ".git" / "info" / "exclude").open("a", encoding="utf-8") as ignored:
        ignored.write(".env\nnode_modules/\n")

    def tree(name: str, commits: int = 1, merged: bool = False) -> Path:
        folder = main.with_name(f"{main.name}-{name}")
        git(main, "worktree", "add", "-q", "-b", name, str(folder))
        for number in range(commits):
            (folder / f"{name}-{number}.md").write_text("Beans\n", encoding="utf-8")
            git(folder, "add", "-A")
            git(folder, "commit", "-qm", f"{name}, part {number + 1}")
        if merged:
            git(main, "merge", "-q", "--no-ff", "-m", f"Merge {name}", name)
        return folder

    installed = tree("21-shopping-list", merged=True) / "node_modules"
    installed.mkdir()
    (installed / "big.bin").write_bytes(bytes(45_000_000))
    tree("24-round-the-grams", 2, merged=True)
    (tree("22-photos", merged=True) / ".env").write_text("SCALE=another\n", encoding="utf-8")
    (tree("25-print", merged=True) / "notes.md").write_text("Two columns?\n", encoding="utf-8")
    tree("27-week-of-meals", 3)
    tree("28-next", 0)


class Drives:
    """Does what the owner would, up to the state that was asked for."""

    def __init__(self, running, world: World, own: Path) -> None:
        self.store, self.runner, self.world, self.own = running.store, running.runner, world, own
        world.store, world.runner = running.store, running.runner

    def talk(self, project: str) -> str:
        state = self.store.state()
        found = next(one for one in state["projects"] if one["name"] == project)
        return next(one["id"] for one in state["conversations"] if one["project"] == found["id"])

    def says(self, project: str, text: str) -> None:
        talk = self.talk(project)
        self.store.say(talk, text, f"{time.time()}")
        self.runner.said(talk)

    def until(self, true, what: str):
        end = time.monotonic() + PATIENCE
        while not (found := true()):
            if time.monotonic() > end:
                raise SystemExit(f"It never got to this: {what}. At: {[(one['kind'], one['question']) for one in self.open()]}")
            time.sleep(0.03)
        return found

    def open(self, *kinds: str) -> list[dict]:
        return [one for one in self.store.state()["decisions"] if one["state"] == "open" and (not kinds or one["kind"] in kinds)]

    def question(self, kind: str) -> dict:
        return self.until(lambda: self.open(kind), f"a question about {kind}")[0]

    def answer(self, kind: str, *choices: str, words: str = "") -> None:
        self.runner.answered(self.store.answer(self.question(kind)["id"], list(choices), words))

    def tasks(self) -> list[dict]:
        return self.store.tasks()

    def main_moves(self, clash: bool) -> None:
        shop = self.own / "projects" / "harbor-shop"
        if clash:
            mail = shop / "src/mail/order.js"
            mail.write_text(MAIL.replace("lines.push('It leaves tomorrow.');", "lines.push(words[order.language].leaves);"), encoding="utf-8")
        else:
            (shop / "src/mail/words.js").write_text("export const words = {};\n", encoding="utf-8")
        git(shop, "add", "-A")
        git(shop, "commit", "-qm", "Order email in the buyer's language")

    def _changes_the_list(self, state: str) -> None:
        """You write below design B, and the lead has version 2 made."""
        talk = self.talk("recipe-box")
        self.until(lambda: self.tasks()[0]["tidied"], "the designs")
        self.until(lambda: any("there to try" in one["text"] for one in self.store.conversation(talk)["entries"]), "the lead to say so")
        made = self.store.state()["design_sets"][-1]["id"]
        time.sleep(0.01)  # it's later than the designs
        self.store.say(talk, MIX, f"{time.time()}", {"set": made, "key": "B"})
        self.runner.said(talk)
        self.until(lambda: len(self.tasks()) == 2, "version 2")
        if state == "changing" and not self.world.held.wait(PATIENCE):
            raise SystemExit("It never got there.")
        if state != "changing":
            self.until(lambda: self.tasks()[1]["tidied"], "version 2, done")
        if state == "dropped":
            self.runner.drop_designs(self.store.state()["design_sets"][-1]["id"])

    def _takes_it(self, state: str) -> None:
        """You want version 2, and what comes after that."""
        talk = self.talk("recipe-box")
        made = self.store.state()["design_sets"][-1]["id"]

        def says(text: str) -> None:
            time.sleep(0.01)
            self.store.say(talk, text, f"{time.time()}", {"set": made, "key": "A"})
            self.runner.said(talk)

        says("Take version 2")
        self.question("work")
        if state == "outdated":
            says("Larger buttons. Make it version 3")
            self.until(lambda: len(self.store.state()["design_sets"]) == 3 and self.tasks()[-1]["tidied"], "version 3")
        elif state != "sign":
            self.answer("work", "yes")
        if state == "building" and not self.world.held.wait(PATIENCE):
            raise SystemExit("It never got there.")
        if state == "built":
            self.question("merge")
        if state == "landed":
            self.until(lambda: next(one for one in self.tasks() if one["agreed"].get("design"))["tidied"], "it's merged and tidied up")

    def tests_go(self, state: str) -> bool:
        from ae.service import checks

        now = checks.running(Path(self.tasks()[0]["worktree"])) if self.tasks() and self.tasks()[0]["worktree"] else None
        return bool(now) and now.seconds > PACES[state][2]

    def goes_to(self, state: str) -> None:
        if state == "busy":
            show_busy(self.store, self.own)
            return self.world.arrived()
        if state in ("start", "inbox"):
            self.says("tide-tables", "Check every harbour, please.")
            self.says("house-move", "Put the three prices side by side.")
            self.until(lambda: len(self.open("permission")) == 2, "two leads that ask")
        if state in ("designer", "designed", "nodesign", "changing", "changed", "dropped", *CHOSEN):
            self.store.ask_for_designs(self.talk("recipe-box"), ticket="", title="The shopping list", agent=AGENTS["builder"], agreed={
                "what": "The shopping list, in an order that you can walk through the shop with. You said: \"I keep walking back for the milk.\"\n\n"
                        "Show it with ten things on it, with some ticked, and once with none.", "count": 3,
                "right": [], "setup": "", "checks": "", "repo": "recipe-box", "into": "main", "lands": "laptop"})
            self.runner.works.wake()
            if state == "designer" and not self.world.held.wait(PATIENCE):
                raise SystemExit("It never got there.")
            if state == "designed":
                self.until(lambda: self.tasks()[0]["tidied"], "the designs")
            if state == "nodesign":
                self.question("held")
            if state in ("changing", "changed", "dropped", *CHOSEN):
                self._changes_the_list(state)
            if state in CHOSEN:
                self._takes_it(state)
            return self.world.arrived()
        if state in SETS:
            show_designs(self.store, self.talk("recipe-box"), self.own / "projects" / "recipe-box", state)
        if state == "prototypes":
            show_from_before(self.own / "projects" / "recipe-box")
            show_designs(self.store, self.talk("recipe-box"), self.own / "projects" / "recipe-box", "designs")
        if state == "health":
            show_health(self.store, self.talk("recipe-box"))
            show_worktrees(self.own / "projects" / "recipe-box")
        if state in ("none", "off", "prototypes", "health", "settings", *SETS):
            return self.world.arrived()
        if state in SWITCHES:
            self.says("harbor-shop", "I'd like to have work built in this project.")
            self.question("switch")
            if state == "stuck":
                self.answer("switch", "yes")
                self.until(lambda: self.store.state()["switches"][0]["outcome"].get("try", {}).get("state") == "failed", "the try")
            return self.world.arrived()
        if state in ("together", "agreed"):
            talk = self.talk("harbor-shop")
            if state == "agreed":
                self.world.fast = False  # or it's merged before you see it
                self.says("harbor-shop", "Three small things: bigger pictures, shorter words at the checkout, and a total that stays "
                          "in view. Do them all.")
                self.until(lambda: len([one for one in self.tasks() if one["state"] == "going"]) == 2, "two of them")
            else:
                shop = tickets.open_store("harbor-shop", settings.ProjectSettings(local_main="main"))
                self.store.propose_together(talk, [{
                    "ticket": one.id, "title": one.title, "agents": AGENTS, "agreed": {
                        **{name: value for name, value in small_piece(one.title, "").items() if name in ("what", "right", "sensitive")},
                        "checks": WORK["checks"], "leaves_out": "", "lands": "laptop", "repo": "harbor-shop", "into": "main"}}
                    for one in [shop.new(tickets.Draft(title, touches=touches)) for title, touches in SMALL]])
                self.until(lambda: len(self.open("work")) == 3, "the question")
            return self.world.arrived()
        self.says("harbor-shop", "Is the plastic one ready to start?")
        self.question("work")
        if state == "redmain":  # this shop stays on the laptop, where nothing checks main by itself
            from ae.service.merging import MainNow

            self.runner.works.merging.how_main_is = lambda task: MainNow("main is broken: Tests / Everything failed there on GitHub.")
        if state == "missing":  # since it was proposed
            self.world.tools["codex"].there = False
        if state in ("start", "propose", "missing", "loose"):
            return self.world.arrived()
        self.answer("work", "yes")
        if state == "asks":
            self.question("permission")
        elif state in ("fails3", "out"):
            self.question("held")
        elif state in ("merge", "redmain", "inbox", "unread", "nochecks", "fine"):
            self.question("merge")
        elif state == "several":
            self.question("merge")
            self.world.arrived()
            for project, title, touches, _ in SEVERAL:
                ticket = tickets.open_store(project, settings.ProjectSettings(local_main="main")).new(tickets.Draft(title, touches=touches)).id
                self.store.propose(self.talk(project), ticket=ticket, title=title, agents=AGENTS, agreed={
                    "what": f"- {title}, as it says on the ticket.", "right": ["Open it, and look."], "checks": WORK["checks"],
                    "leaves_out": "The tests in a browser.", "lands": "laptop", "repo": project, "into": "main"})
                self.runner.works.wake()
                self.answer("work", "yes")
            self.until(lambda: len([one for one in self.tasks() if one["turn"]]) == 2 and self.open("permission"), "two that wait")
        elif state == "landing":
            self.question("merge")
            self.answer("merge", "yes")
            self.until(lambda: (self.runner.on_github(self.tasks()[0]["id"]) or [0])[0] == 3, "three of GitHub's checks")
        elif state in ("moved", "clash"):
            first = self.question("merge")
            self.main_moves(state == "clash")
            self.answer("merge", "yes")
            self.until(lambda: any(one["id"] != first["id"] for one in self.open("merge", "held")), "another question")
        elif state == "ripped":
            self.until(lambda: self.tasks()[0]["tidied"], "it's merged and tidied up")
        elif state in ("merged", "untidy"):
            if state == "untidy":  # someone puts it there right after the merge
                merging = self.runner.works.merging
                really = merging.tidy

                def tidy(task: str) -> None:
                    folder = Path(self.store.work(task).task["worktree"])
                    if folder.exists() and "untidy" not in self.world.once:
                        self.world.once.add("untidy")
                        (folder / "notes.txt").write_text("Ask about the boxes.\n", encoding="utf-8")
                    really(task)

                merging.tidy = tidy
            self.answer("merge", "yes")
            self.until(lambda: self.tasks()[0]["tidied"], "it's tidied up")
        elif state == "tests":
            self.until(lambda: self.tests_go(state), "the tests")
        else:
            if state == "long":
                first = self.question("merge")
                self.answer("merge", "first", words="Let the packing list say it in the buyer's language too.")
                self.until(lambda: any(one["id"] != first["id"] for one in self.open("merge")), "another question")
                self.answer("merge", "round")  # nobody has read that yet
            if state == "repair":
                self.question("merge")
                self.main_moves(True)
                self.answer("merge", "yes")
            if not self.world.held.wait(PATIENCE):
                raise SystemExit("It never got there.")
            if state in PACES:
                self.until(lambda: self.tests_go(state), "the tests")
            elif state == "broken":
                self.until(lambda: any(one["kind"] == "checks" for one in self.store.work(self.tasks()[0]["id"]).evidence), "the tests")
            if state == "talking":
                self.world.fast = True
                self.says("harbor-shop", "What else is ready?")
                time.sleep(0.6)
            elif state == "stopped":
                self.runner.hold(self.tasks()[0]["id"])
                self.question("held")
            elif state == "limit":
                self.question("held")
                self.says("harbor-shop", "What else could we do about waste?")
        self.world.arrived()


def a_door(port: int, to) -> ThreadingHTTPServer:
    """Sends each who comes on to a new one-time address. Only for the made-up page, as it lets anyone in who asks."""
    class Door(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(302)
            self.send_header("Location", to())
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, *_):
            pass

    door = ThreadingHTTPServer(("127.0.0.1", port), Door)
    threading.Thread(target=door.serve_forever, daemon=True).start()
    return door


def main(argv: list[str] | None = None) -> int:
    asked = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    asked.add_argument("state", nargs="?", default="start", choices=STATES, metavar="STATE")
    asked.add_argument("--list", action="store_true")
    asked.add_argument("--again", action="store_true")
    asked.add_argument("--still", action="store_true")
    asked.add_argument("--no-browser", action="store_true")
    asked.add_argument("--port", type=int, default=PORT)
    asked.add_argument("--door", type=int)
    asked.add_argument("--folder", default=str(Path(tempfile.gettempdir(), "ae-try-page")))
    given = asked.parse_args(argv)
    if given.list:
        print(*(f"{name:<10} {words}" for name, words in STATES.items()), sep="\n")
        return 0
    own = Path(given.folder).resolve()
    if given.again and not (own / "data" / "service" / "ae.db").exists():
        asked.error(f"nothing was begun in {own}, so there's nothing to go on with")
    for name in () if given.again else OWN:
        shutil.rmtree(own / name, ignore_errors=True)
    # Never the owner's own, whatever this was started with.
    os.environ.update(AE_CONFIG_DIR=str(own / "settings"), AE_DATA_DIR=str(own / "data"))
    os.environ.pop("AE_AGENT", None)

    from ae import service
    from ae.service import work
    from ae.service.store import Store
    from ae.rules import workflow

    if given.state not in BY_ITSELF:  # or it would be merged before you see the question
        workflow._why_ask = lambda work: "This made-up page stops at the question about the merge."

    if not given.again:
        make_projects(own, given.state)
        (own / "data" / "service").mkdir(parents=True, exist_ok=True)
        store = Store(own / "data" / "service" / "ae.db")
        make_talks(store, given.state)
        store.close()
    if given.state == "landing":
        WORK["lands"] = "github"
        make_up_github(own, given.still)
    if given.state in PACES:  # as if an earlier piece of work had them run
        took = PACES[given.state][4]
        Store.last_pass = lambda *_: {"data": {"command": WORK["checks"], "seconds": took, "said": "214 passed, 0 failed"}} if took else None
    page, world = Path(service.__file__).with_name("page"), World(given.state, given.still)

    def starts():
        # The busy day is only records. An agent that went at them would change what's on the screen.
        return service.start(page, lambda store: work.Team(store, world.tools.__getitem__, runs=given.state != "busy"), given.port)

    running = starts()
    try:
        if given.again:
            world.store, world.runner = running.store, running.runner
            world.arrived()
        else:
            Drives(running, world, own).goes_to(given.state)
        if given.state == "again":
            running.close()
            world.still = given.still
            running = starts()
            world.store, world.runner = running.store, running.runner
        print(f"{'It goes on where it was' if given.again else STATES[given.state]}.\nIt's all in {own}, which you can delete afterwards.", flush=True)
        if given.no_browser:
            print(running.one_time_url(), flush=True)
        else:
            webbrowser.open(running.one_time_url())
        if given.door:
            a_door(given.door, lambda: running.one_time_url())
        print("Press Ctrl-C to stop.", flush=True)
        if given.state == "down" and not given.again:
            time.sleep(12)
            print("ae has stopped now. Start it again with --again, and the page goes on by itself.", flush=True)
            return 0
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nStopping.")
    finally:
        world.over.set()
        running.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
