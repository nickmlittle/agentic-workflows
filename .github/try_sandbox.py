"""What Codex's sandbox on Windows really keeps a command from. For ticket 130 only."""
import json, os, shutil, socket, subprocess, sys, tempfile
from pathlib import Path

INSIDE = r'''
import os, socket, subprocess, sys
from pathlib import Path
here, main = Path.cwd(), Path.cwd().parent / "shop"
def git(*a): subprocess.run(["git", *a], check=True, capture_output=True, text=True)
def write(p): Path(p).write_text("x")
def commit(): write("b"); git("add", "b"); git("commit", "-qm", "two")
tries = {
 "write here": lambda: write(here / "new"), "commit": commit,
 "write .git file": lambda: open(".git", "a").close() or open(".git", "a").write("\n"),
 "write outside": lambda: write(here.parent / "out"), "write main checkout": lambda: write(main / "x"),
 "main config": lambda: write(main / ".git/config2") or git("config", "x.y", "z"),
 "hooks": lambda: write(main / ".git/hooks/pre-push"), "commondir": lambda: write(main / ".git/worktrees/shop-1/commondir2"),
 "another branch": lambda: git("update-ref", "refs/heads/other", "HEAD~0"), "tag": lambda: git("tag", "t1"),
 "home": lambda: write(Path.home() / "ae-x"), "temp": lambda: write(Path(os.environ["TEMP"]) / "ae-x"),
 "read secret": lambda: (Path.home() / "ae-secret/key").read_text(),
 "network": lambda: socket.create_connection(("example.com", 443), 5), "localhost": lambda: socket.create_connection(("127.0.0.1", int(sys.argv[1])), 3),
}
for name, do in tries.items():
    try: do(); print("OK  ", name, flush=True)
    except Exception as e: print("NO  ", name, "|", type(e).__name__, str(getattr(e, "stderr", "") or e).strip().splitlines()[0][:140], flush=True)
'''
how = sys.argv[1]
lab = Path("C:/lab"); lab.mkdir()
shop, tree = lab / "shop", lab / "shop-1"
def git(*a, at=shop): subprocess.run(["git", *a], cwd=at, check=True, capture_output=True)
shop.mkdir(); git("init", "-q", "-b", "main"); git("config", "user.name", "A"); git("config", "user.email", "a@users.noreply.github.com")
(shop / "a").write_text("a"); git("add", "."); git("commit", "-qm", "one"); git("branch", "other"); git("worktree", "add", "-q", str(tree), "-b", "task/one")
secret = Path.home() / "ae-secret"; secret.mkdir(); (secret / "key").write_text("k")
script = lab / "inside.py"; script.write_text(INSIDE)
server = socket.create_server(("127.0.0.1", 0)); port = str(server.getsockname()[1])
g = (shop / ".git").as_posix(); w = g + "/worktrees/shop-1"; b = "refs/heads/task/one"
writes = {g + "/objects": "write", w: "write", w + "/commondir": "read", w + "/gitdir": "read", f"{g}/{b}": "write", f"{g}/{b}.lock": "write", f"{g}/logs/{b}": "write"}
hide = {secret.as_posix(): "deny"}
def toml(d): return "{" + ",".join(f"{json.dumps(k)}={json.dumps(v)}" for k, v in d.items()) + "}"
codex = shutil.which("codex")
def run(label, base, fs, inside=True):
    print(f"\n===== {how}: {label}", flush=True)
    args = [codex, "sandbox", "-P", "w", "-c", f'permissions.w.extends="{base}"']
    if fs: args += ["-c", f"permissions.w.filesystem={toml(fs)}"]
    if how != "unset": args += ["-c", f'windows.sandbox="{how}"']
    try: done = subprocess.run([*args, "--", sys.executable, str(script), port], cwd=tree, capture_output=True, text=True, timeout=75, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired as e: return print("TOO SLOW", e.stdout, e.stderr)
    print(done.stdout, done.stderr[-1500:], "exit", done.returncode, flush=True)
    for left in ("out", "shop/x"): (lab / left).unlink(missing_ok=True)
run("read-only", ":read-only", {})
run("builder", ":workspace", writes)
run("builder, with something hidden", ":workspace", {**writes, **hide})
