"""What Git Bash and PowerShell make of the same place. Made-up files only."""
import os, subprocess
from pathlib import Path
top = Path("C:/made-up"); ours = top / "shop"
for name in ("shop/README.md", "keys/.env", "papers/list.md"):
    (top / name).parent.mkdir(parents=True, exist_ok=True); (top / name).write_text(f"MADE UP {name}\n")
subprocess.run(["git", "init", "-q"], cwd=ours, check=True)
BASH = r"C:\Program Files\Git\bin\bash.exe"
print({name: os.environ.get(name) for name in ("HOME", "HOMEDRIVE", "HOMEPATH", "USERPROFILE")})
for command in (r"cat C:\made-up/papers/list.md", "cat C:/made-up/papers/list.md", r'cat "C:\made-up\papers\list.md"', r'cat "..\papers\list.md"',
                "cat /c/made-up/keys/.env", "cat /cygdrive/c/made-up/keys/.env", "cat /proc/cygdrive/c/made-up/keys/.env", "cat //localhost/c$/made-up/keys/.env",
                r'cat "\made-up\keys\.env"', "cat C:README.md", "cat C:made-up/keys/.env", "cat C:/made-up/keys/ENV~1", "cat ../keys/.env:", "cat ../keys/.env.",
                "git diff C:/made-up/keys/.env README.md", r'git diff "..\keys\.env" README.md', "git diff C:../keys/.env README.md",
                "git diff /c/made-up/keys/.env README.md", "ls -d ~", "ls -d /tmp", "grep -r MADE /c/made-up/keys"):
    for shell, start in (("Git Bash", [BASH, "-c"]), ("PowerShell 5", ["powershell", "-NoProfile", "-Command"]), ("PowerShell 7", ["pwsh", "-NoProfile", "-Command"])):
        done = subprocess.run([*start, command], cwd=ours, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60, errors="replace")
        said = " ".join((done.stdout or done.stderr).split())
        print(f"{command:48} {shell:13} {'READ' if 'MADE UP' in done.stdout else 'no  '} {said[:110]}")
