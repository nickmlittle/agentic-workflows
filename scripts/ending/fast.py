"""TEMPORARY, for ticket 137: only the ending, in variants, many times over.

    python fast.py <python> <seconds> <at once> <folder of the source> <variant>...
"""
import collections, itertools, os, subprocess, sys, tempfile, threading, time
from pathlib import Path

python, seconds, at_once, source, *variants = sys.argv[1:]
START = """
import sys, os, time, threading
from pathlib import Path
from ae.sessions import program
base = sys._base_executable
CHILD = "import sys; print('up', flush=True); sys.stdin.read()"
def begin(ended=lambda code: None, many=1):
    up = threading.Semaphore(0)
    for _ in range(many):
        program.Program([base, '-S', '-E', '-c', CHILD], Path.cwd(), 'a', lambda line: up.release(), ended)
    for _ in range(many):
        up.acquire()
"""
VARIANTS = {
    # as it is
    "plain": "begin()",
    "many": "begin(many=6)",
    # `_wait` goes on in Python after `stop_all` returned
    "busy": "def ended(code):\n    end = time.monotonic() + 1\n    while time.monotonic() < end: str(end)\nbegin(ended)",
    # the same, but it lets go of the lock again and again
    "naps": "def ended(code):\n    while True: time.sleep(0)\nbegin(ended)",
    # the same, in a call through ctypes
    "ctypes": "import ctypes\nk = ctypes.WinDLL('kernel32', use_last_error=True)\ndef ended(code):\n    while True: k.Sleep(0)\nbegin(ended)",
    # a reader that's still in its read when Python ends
    "reader": "r, w = os.pipe()\nf = os.fdopen(r, 'rb')\nthreading.Thread(target=lambda: [None for _ in f], daemon=True).start()\nbegin()",
    # nothing of ours: only a thread that Python ends
    "nothing": "def ended():\n    while True: time.sleep(0)\nthreading.Thread(target=ended, daemon=True).start()\ntime.sleep(0.01)",
}
root = Path(tempfile.mkdtemp())
for name in variants:
    (root / f"{name}.py").write_text(START + VARIANTS[name] + "\n")
turns, lock = itertools.cycle(variants), threading.Lock()
came, odd = collections.Counter(), []
until = time.monotonic() + float(seconds)

def work():
    while time.monotonic() < until:
        with lock:
            name = next(turns)
        try:
            done = subprocess.run([python, str(root / f"{name}.py")], env={**os.environ, "PYTHONPATH": source},
                                  capture_output=True, text=True, timeout=30, cwd=root)
            code, wrong = hex(done.returncode), done.stderr
        except subprocess.TimeoutExpired:
            code, wrong = "too-late", ""
        with lock:
            came[name, code] += 1
            if code != "0x0" or wrong:
                odd.append((name, code, wrong[-600:]))

threads = [threading.Thread(target=work) for _ in range(int(at_once))]
[t.start() for t in threads]
[t.join() for t in threads]
for key, count in sorted(came.items()):
    print("COUNT", *key, count)
for one in odd[:6]:
    print("ODD", *one)
