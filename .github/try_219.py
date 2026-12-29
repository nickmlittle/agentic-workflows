"""What Git Bash and PowerShell make of the same place. Made-up files only."""
import os, subprocess
from pathlib import Path
top = Path("C:/made-up"); ours = top / "shop"
for name in ("shop/README.md", "keys/.env", "papers/list.md"):
    (top / name).parent.mkdir(parents=True, exist_ok=True); (top / name).write_text(f"MADE UP {name}\n")
subprocess.run(["git", "init", "-q"], cwd=ours, check=True)
BASH = r"C:\Program Files\Git\bin\bash.exe"
print({name: os.environ.get(name) for name in ("HOME", "HOMEDRIVE", "HOMEPATH", "USERPROFILE")})
(top / "papers/a.md").write_text("MADE UP a\n")
for command in ("cat 'C:/made-up/papers/[a].md'", "ls C:/made-up/keys | cat", "ls C:/made-up/papers | cat", "echo C:/made-up/papers/a.md | cat", "echo C:/made-up/papers | ls",
                "ls C:/made-up/papers | head -5", "ls C:/made-up/papers | grep a", "ls C:/made-up/papers | sort",
                "git -C . diff ./../keys/.env README.md", "cat C:/made-up/papers/a.md"):
    for shell, start in (("Git Bash", [BASH, "-c"]), ("PowerShell 5", ["powershell", "-NoProfile", "-Command"]), ("PowerShell 7", ["pwsh", "-NoProfile", "-Command"])):
        done = subprocess.run([*start, command], cwd=ours, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60, errors="replace")
        said = " ".join((done.stdout or done.stderr).split())
        print(f"{command:48} {shell:13} {'READ' if 'MADE UP' in done.stdout else 'no  '} {said[:110]}")
