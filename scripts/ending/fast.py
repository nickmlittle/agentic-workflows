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
ONE_CORE = """
import ctypes, random
k = ctypes.WinDLL('kernel32', use_last_error=True)
k.GetCurrentProcess.restype = k.GetCurrentThread.restype = ctypes.c_void_p
k.SetProcessAffinityMask.argtypes = (ctypes.c_void_p, ctypes.c_size_t)
k.SetThreadPriority.argtypes = (ctypes.c_void_p, ctypes.c_int)
def one_core(): assert k.SetProcessAffinityMask(k.GetCurrentProcess(), 1 << random.randrange(os.cpu_count()))
def low(*_): k.SetThreadPriority(k.GetCurrentThread(), -2)
"""
# After Python has freed its own memory, and before the program is gone: let another thread have a turn.
GIVES_WAY = """
turn = ctypes.cast(ctypes.WinDLL('kernel32').SwitchToThread, ctypes.c_void_p)
ctypes.pythonapi.Py_AtExit.argtypes = (ctypes.c_void_p,)
for _ in range(8): assert ctypes.pythonapi.Py_AtExit(turn) == 0
"""
STOP_LOW = """
stop = program.Program.stop
def slowly(self): low(); stop(self)
program.Program.stop = slowly
"""
VARIANTS = {
    # as it is, on one core
    "core": ONE_CORE + "begin()\none_core()",
    # `_wait` gives way to the main thread
    "waitlow": ONE_CORE + "begin(low)\none_core()",
    # the threads of `stop_all` do, which are joined before Python ends
    "stoplow": ONE_CORE + STOP_LOW + "begin()\none_core()",
    # nothing of ours: a thread that has ended and been joined
    "joined": ONE_CORE + "one_core()\nt = threading.Thread(target=low)\nt.start()\nt.join()",
    # nothing of ours: a thread that Python ends
    "naps": ONE_CORE + "def ended():\n    low()\n    while True: time.sleep(0)\none_core()\nthreading.Thread(target=ended, daemon=True).start()\ntime.sleep(0.01)",
    # the same without any thread
    "alone": ONE_CORE + "one_core()",
}
VARIANTS.update({f"{name}-way": text.replace(ONE_CORE, ONE_CORE + GIVES_WAY) for name, text in VARIANTS.items()})
VARIANTS["joined-way-dump"] = VARIANTS["joined-way"].replace("def one_core", "k.SetErrorMode(0)\ndef one_core", 1)
VARIANTS["broken"] = "import faulthandler; faulthandler._read_null()"
root = Path(tempfile.mkdtemp())
for name in variants:
    (root / f"v_{name}.py").write_text(START + VARIANTS[name] + "\n")
turns, lock = itertools.cycle(variants), threading.Lock()
came, odd = collections.Counter(), []
until = time.monotonic() + float(seconds)

def work():
    while time.monotonic() < until:
        with lock:
            name = next(turns)
        try:
            done = subprocess.run([python, str(root / f"v_{name}.py")], env={**os.environ, "PYTHONPATH": source},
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
