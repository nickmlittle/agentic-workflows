"""Runs try_on_windows.ps1 on GitHub's Windows as a person would. Out again with it.

    python scripts/try_on_windows_check.py [folder that ae is installed in]
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from a_terminal import Terminal

TEMP = Path(os.environ["TEMP"])
COPY = TEMP / "ae-try"
SCRIPT = COPY / "scripts" / "try_on_windows.ps1"
CLONE = ("git clone --depth 1 --branch 112-sessions "
         "https://github.com/nickmlittle/agentic-workflows.git $env:TEMP\\ae-try")
RUN = "powershell -ExecutionPolicy RemoteSigned -File $env:TEMP\\ae-try\\scripts\\try_on_windows.ps1"
NOT_TRIED = "Claude Code: not tried, as it isn't installed or isn't on the PATH"
STOPPED = "Claude Code: stopped before the end"


def powershell(line, **more):
    return subprocess.run(["powershell", "-NoProfile", "-Command", line], capture_output=True, text=True,
                          errors="replace", timeout=300, **more)


def person(*does):
    """Waits for words on the screen, and then types."""
    terminal = Terminal(["powershell", "-ExecutionPolicy", "RemoteSigned", "-File", str(SCRIPT)], 160, 50)
    for words, keys in does:
        assert terminal.shows(words, seconds=120), f"No {words!r} in:\n{terminal.text}"
        terminal.write(keys)
    terminal.watch(lambda: False, 180)
    return terminal.text


def check(name, said, last, copy_is_there=False, places=()):
    print(f"\n=== {name}\n{said.strip()}", flush=True)
    assert said.strip().splitlines()[-1].strip() == last, f"The last line isn't {last!r}"
    assert COPY.exists() == copy_is_there, f"The copy {'has gone' if copy_is_there else 'is still there'}"
    left = [str(path) for place in (TEMP, *places) for path in Path(place).glob("ae-try-*")]
    assert not left, f"Left behind: {left}"


def main(installed=""):
    spaced = Path(installed or tempfile.mkdtemp(prefix="some tools "))
    before = settings()

    done = powershell(f"{CLONE}; {RUN}", input="\n")
    check("The line itself, and Enter", done.stdout, NOT_TRIED, places=[spaced])

    powershell(CLONE)
    said = person(("Folder where", "Z:\\not there\r"), ("Try again", f'"{spaced}\\"\r'))
    check("A folder that isn't there, and one with a space", said, NOT_TRIED, places=[spaced])

    powershell(CLONE)
    check("Ctrl+C at the question", person(("Folder where", "\x03")), STOPPED)

    powershell(CLONE)
    said = person(("Folder where", f"{spaced}\r"), ("Getting ready", "\x03"))
    check("Ctrl+C while it's getting ready", said, STOPPED, places=[spaced])

    powershell(CLONE)
    mine = COPY / "docs" / "mine.log"  # which git ignores
    mine.write_text("mine")
    done = powershell(f"{CLONE}; {RUN}", input="\n")
    check("A copy with something else in it", done.stdout, NOT_TRIED, copy_is_there=True)
    assert "This copy stays" in done.stdout and mine.read_text() == "mine"
    mine.unlink()
    done = powershell(f"{CLONE}; {RUN}", input="\n")
    check("The line again, with that copy still there", done.stdout, NOT_TRIED)

    elsewhere = TEMP / "ae-other"
    powershell(CLONE.replace("ae-try", "ae-other"))
    done = powershell(RUN.replace("ae-try", "ae-other"), input="\n")
    print(f"\n=== A copy of another name\n{done.stdout.strip()}")
    assert elsewhere.exists() and "This copy stays" in done.stdout
    assert done.stdout.strip().splitlines()[-1] == NOT_TRIED

    assert settings() == before, "ae's settings aren't what they were"
    print("\nAll of it worked.")


def settings():
    folder = Path.home() / ".config" / "ae"
    return {path: path.read_bytes() for path in folder.rglob("*") if path.is_file()}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    code = 1
    try:
        main(*sys.argv[1:])
        code = 0
    except AssertionError as error:
        print(error)
    sys.stdout.flush()
    os._exit(code)  # a thread may still be reading
