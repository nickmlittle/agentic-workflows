"""TEMPORARY, for ticket 137: the ending under the debugger, until it crashes a few times."""
import re, subprocess, sys, tempfile, threading, time
from pathlib import Path
symbols = sys.argv[1]
text = Path(__file__).with_name("fast.py").read_text()
space = {}
exec(text[text.index('ONE_CORE = """'):text.index("root = Path(tempfile")], space)
script = Path(tempfile.mkdtemp(), "v_joined.py")
script.write_text("import os, sys, threading, time\n" + space["VARIANTS"]["joined-way"] + "\n")
CDB = r"C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\cdb.exe"
ask = 'sxe -c ".echo HERE; .exr -1; r; ln @rip; u @rip L1; kn 12; .echo THE MAIN THREAD; ~0kn 12; !address @$exr_param1; q" av; g'
until, lock, runs, found = time.monotonic() + 75, threading.Lock(), [0], []
def work():
    while time.monotonic() < until and len(found) < 3:
        try:
            said = subprocess.run([CDB, "-G", "-y", symbols, "-c", ask, sys._base_executable, str(script)],
                                  capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL).stdout
        except subprocess.TimeoutExpired:
            continue
        with lock:
            runs[0] += 1
            if "\nHERE" in said:
                found.append(said[said.index("\nHERE"):][:6000])
ts = [threading.Thread(target=work) for _ in range(6)]
[t.start() for t in ts]; [t.join() for t in ts]
print("RUNS", runs, "CRASHES", len(found))
for one in found[:2]: print("=====", one)
