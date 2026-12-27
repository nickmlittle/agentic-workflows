"""TEMPORARY, for ticket 137: end ae many times over, and say how often it crashed.

    python repeat.py <python> <seconds> <at once> <name=folder of the source>...
"""
import collections, itertools, os, subprocess, sys, tempfile, threading, time
from pathlib import Path

python, seconds, at_once, *sources = sys.argv[1:]
STANDIN = Path(__file__).resolve().parents[2] / "tests" / "standin_sessions.py"
SCRIPT = (
    "import sys; from pathlib import Path; from ae import sessions\n"
    "folder = Path(sys.argv[2])\n"
    "session = sessions.get(sys.argv[1]).start(sessions.Start('a', folder, (folder,)))\n"
    "session.send('leave')\n"
    "print(next(event.text for event in session.events() if event.kind == 'said'))\n"
)
root = Path(tempfile.mkdtemp())
programs = root / "programs"
programs.mkdir()
for tool in ("codex", "claude"):
    (programs / f"{tool}.cmd").write_text(f'@"{python}" "{STANDIN}" {tool} %*\n')
script = root / "service.py"
script.write_text(SCRIPT)
turns = itertools.cycle([(s, t) for s in sources for t in ("codex", "claude")])
lock, came, odd, left = threading.Lock(), collections.Counter(), [], []
until = time.monotonic() + float(seconds)

def there(pid):
    said = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    return str(pid) in said

def work(number):
    home = root / f"home{number}"
    home.mkdir()
    while time.monotonic() < until:
        with lock:
            source, tool = next(turns)
        name, _, folder = source.partition("=")
        env = {**os.environ, "PYTHONPATH": folder, "USERPROFILE": str(home), "HOME": str(home),
               "PATH": f"{programs}{os.pathsep}{os.environ['PATH']}"}
        try:
            done = subprocess.run([python, str(script), tool, str(home)], env=env, capture_output=True, text=True, timeout=60)
            code, said, wrong = done.returncode, done.stdout.strip(), done.stderr
        except subprocess.TimeoutExpired:
            code, said, wrong = "too late", "", ""
        with lock:
            came[name, tool, code if isinstance(code, str) else hex(code)] += 1
            if code or wrong:
                odd.append((name, tool, code, said, wrong[-1500:]))
        if code and said.isdigit():
            time.sleep(0.5)
            if there(said):
                left.append(said)

threads = [threading.Thread(target=work, args=(n,)) for n in range(int(at_once))]
[t.start() for t in threads]
[t.join() for t in threads]
for key, count in sorted(came.items(), key=str):
    print("COUNT", *key, count)
for one in odd[:8]:
    print("ODD", *one)
print("LEFT", left)
