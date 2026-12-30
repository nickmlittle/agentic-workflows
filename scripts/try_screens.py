"""Proves on your Mac, with your Docker Desktop, that ae can look at a screen. See docs/agents-see-screens.md.

    uv run python scripts/try_screens.py
    uv run python scripts/try_screens.py --project FOLDER

With `--project` it only makes the made-up Node project in FOLDER, a new one, for the walkthrough with real agents in
docs/agents-see-screens.md. No Docker and no internet for that.

Without it, it makes a Node project and its data, all made up, in a temporary folder, makes that and ae's own page ready as
`ae screens set-up` would, and then does in the shut container what an agent's `look` does. It fetches from the internet
while it makes them ready, and no other time. No AI tool runs, and your settings and projects aren't read or changed.
Of ae's own page it takes what's committed, so commit first.

It says what passed and what didn't, keeps the pictures for you to see, and ends with 1 where something didn't pass.
The images it made stay: `docker image ls --filter label=ae.screens` lists them.
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from ae.errors import AeError  # noqa: E402
from ae.service import looking  # noqa: E402

NODE = "try-screens-node"
NODE_SETUP = "npm install --no-audit --no-fund"
NODE_COMMAND, ADDRESS = "node server.js", "http://127.0.0.1:8000/"
NODE_FILES = ["package.json", "server.js", "data"]
NODE_CHECK = 'git grep -q "Made-up shop" -- server.js'  # so that ae may merge by itself, with no Node on the Mac

OWN = "try-screens-ae"
# What the owner would set for ae's own project. `claude-agent-sdk` from source, as ae installs it. Set-up only sees
# what's committed, and uv.lock isn't: uv makes one there, from pyproject.toml.
OWN_SETUP = ("pip install --root-user-action ignore uv && uv export --no-emit-project -o /tmp/needs.txt "
             "&& pip install --root-user-action ignore --no-binary claude-agent-sdk -r /tmp/needs.txt")
OWN_COMMAND = "python3 scripts/try_page.py none --no-browser --door 8000"
OWN_FILES = ["src", "scripts", "tests", "pyproject.toml"]

PACKAGE = '{"name": "made-up-shop", "version": "1.0.0", "private": true, "dependencies": {"ms": "2.1.3"}}\n'
SERVER = r"""const http = require('http');
const fs = require('fs');
const ms = require('ms');  // fetched at set-up: without it, nothing starts

const read = (name) => { try { return fs.readFileSync(name, 'utf8'); } catch { return ''; } };
const items = read('data/shop.json') ? JSON.parse(read('data/shop.json')) : [];
const secret = read('data/.env');

const page = `<!doctype html><title>Made-up shop</title>
<style>
  body { font: 20px sans-serif; margin: 24px }
  button { font: inherit; padding: 8px 16px }
  #mover { width: 60px; height: 60px; background: teal; animation: go 2s linear infinite alternate }
  @keyframes go { from { margin-left: 0 } to { margin-left: 500px } }
</style>
<h1>Made-up shop</h1>
<p>A packing day is ${ms(86400000, { long: true })}.</p>
<ul>${items.map((one) => '<li class="item">' + one + '</li>').join('')}</ul>
<p>${secret ? '<b id="secret">A secret file came along.</b>' : 'No secret file here.'}</p>
<button id="first">Add a box</button> <button id="second">Add tape</button>
<p id="basket">The basket is empty.</p>
<div id="mover"></div>
<script>
  const had = [];
  for (const [id, what] of [['first', 'a box'], ['second', 'tape']])
    document.getElementById(id).onclick = () => {
      had.push(what);
      document.getElementById('basket').textContent = 'In the basket: ' + had.join(' and ') + '.';
      if (had.includes('a box') && had.includes('tape')) document.getElementById('basket').dataset.both = 'yes';
    };
</script>`;

http.createServer((request, response) => {
  response.writeHead(200, { 'content-type': 'text/html; charset=utf-8' });
  response.end(page);
}).listen(8000, '127.0.0.1');
"""


def node_project(folder: Path) -> None:
    """A made-up project: what's committed, a data file that git is told to ignore, and a secret file beside it."""
    for name, content in (("package.json", PACKAGE), ("server.js", SERVER), (".gitignore", "data/\n"),
                          ("data/shop.json", '["a made-up crate", "a made-up lantern"]\n'),
                          ("data/.env", "MADE_UP_KEY=not-a-real-one\n")):
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(content, encoding="utf-8")
    for words in (["init", "-q", "-b", "main"], ["add", "-A"],
                  ["-c", "user.name=ae", "-c", "user.email=ae@users.noreply.github.com", "-c", "commit.gpgsign=false",
                   "commit", "-qm", "A made-up shop"]):
        subprocess.run(["git", *words], cwd=folder, check=True, capture_output=True)


class Proof:
    def __init__(self, kept: Path) -> None:
        self.kept, self.failed = kept, 0

    def says(self, passed: bool, what: str) -> None:
        self.failed += not passed
        print(f"{'passed' if passed else 'FAILED'}  {what}")

    def keep(self, name: str, picture: bytes) -> None:
        (self.kept / f"{name}.png").write_bytes(picture)

    def does(self, screen: looking.Screen, *selectors: str) -> str:
        """Clicks those on the open screen, one after another. Why one couldn't be, or nothing."""
        try:
            screen.do({"steps": [{"click": one} for one in selectors]}, within=looking.WITHIN)
        except looking.Stopped as error:
            return str(error)
        return ""


def the_node_project(proof: Proof, folder: Path) -> None:
    packed, marks = looking.pack(folder, named=NODE_FILES)
    proof.says("data/shop.json" in marks.get("untracked", []), "the data file that git doesn't track goes in")
    proof.says("data/.env" not in marks.get("untracked", []), "the secret file beside it stays out")
    screen = looking.Screen(packed, NODE_COMMAND, ADDRESS, 800, 600, live=True,
                            image=looking.project_image(NODE, NODE_SETUP))
    try:
        proof.says(True, "a Node project with a package starts in the shut container")
        proof.keep("node-1-loaded", screen.picture)
        proof.says(not proof.does(screen, ".item"), "the page shows the untracked data")
        first = proof.does(screen, "#first")
        proof.keep("node-2-one-click", screen.picture)
        second = proof.does(screen, "#second")
        proof.keep("node-3-two-clicks", screen.picture)
        proof.says(not first and not second and not proof.does(screen, "#basket[data-both=yes]"),
                   "two clicks, one after the other, and both took effect")
        screen.do({"steps": [], "frames": 5, "every": 300}, within=looking.WITHIN)
        for number, (_, picture) in enumerate(screen.frames, 1):
            proof.keep(f"node-4-frame-{number}", picture)
        proof.says(len({picture for _, picture in screen.frames}) > 1,
                   f"{len(screen.frames)} frames of a movement, and they differ")
        # Last, as a click that can't be done takes a while to say so.
        proof.says(bool(proof.does(screen, "#secret")), "the page can't read the secret file")
    finally:
        screen.close()


def ae_itself(proof: Proof) -> None:
    packed, _ = looking.pack(REPO, named=OWN_FILES)
    screen = looking.Screen(packed, OWN_COMMAND, ADDRESS, 1200, 800, live=True,
                            image=looking.project_image(OWN, OWN_SETUP))
    try:
        proof.keep("ae-1-loaded", screen.picture)
        proof.says(not proof.does(screen, '#tree [role="treeitem"]'), "ae's own page starts, signed in, with projects")
        proof.says(not proof.does(screen, "#prefs"), "and takes a click on its settings")
        proof.keep("ae-2-settings", screen.picture)
    finally:
        screen.close()


def a_project_to_keep(folder: Path) -> None:
    """For the owner to add to ae, with what to put in its settings."""
    if folder.exists():
        sys.exit(f"{folder} is there already. Name a new folder.")
    folder.mkdir(parents=True)
    node_project(folder)
    print(f"Made a made-up shop in {folder}. In its settings in ae:\n"
          f"  Command that starts its page:            {NODE_COMMAND}\n"
          f"  Where its page answers:                  {ADDRESS}\n"
          f"  Files its page needs:                    {', '.join(NODE_FILES)}\n"
          f"  Command that fetches what its page needs: {NODE_SETUP}\n"
          f"  Command that checks it:                  {NODE_CHECK}")


def main() -> None:
    if sys.argv[1:2] == ["--project"] and len(sys.argv) == 3:
        a_project_to_keep(Path(sys.argv[2]).expanduser().resolve())
        return
    if sys.argv[1:]:
        sys.exit("Either nothing, or --project FOLDER.")
    kept = Path(tempfile.mkdtemp(prefix="ae-try-screens-"))
    folder, proof = kept / "made-up-shop", Proof(kept)
    folder.mkdir()
    node_project(folder)
    try:
        failed = looking.set_up([(NODE, folder, NODE_SETUP), (OWN, REPO, OWN_SETUP)], print)
        for one in failed:
            proof.says(False, one)
        proof.says(not failed, "both projects are made ready")
        for name, one in (("the Node project", lambda: the_node_project(proof, folder)),
                          ("ae's own page", lambda: ae_itself(proof))):
            try:
                one()
            except (AeError, OSError) as error:
                proof.says(False, f"{name}: {error}")
    except AeError as error:
        proof.says(False, str(error))
    print(f"\nThe pictures are in {kept}. See them: open {kept}")
    print("All passed." if not proof.failed else f"{proof.failed} didn't pass.")
    sys.exit(1 if proof.failed else 0)


if __name__ == "__main__":
    main()
