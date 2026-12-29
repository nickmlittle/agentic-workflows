"""A lead's commands in the Mac's own sandbox, for while the owner lets her rip.

A lead has none: what holds its commands otherwise is the owner's yes to each. In here a command can read nearly
everything and use the network, but it changes nothing outside a folder of its own, not even in the project. What usually
holds a secret is shut to it by the system itself, wherever that is and however a command gets there. It also has none of the owner's
sign-ins, and can't talk to their other programs.

What can't be held this way isn't let through without a question: see `Lead._ripped`.
"""

from __future__ import annotations

import os
import shutil
import tempfile
from itertools import count
from pathlib import Path
from shlex import quote
from typing import Sequence

from ae import settings
from ae.rules import rip, secrets, worker
from ae.service import checks, shut

# The system's own, and what's installed for all: names like `cert.pem` are no secret there, and programs need them.
SYSTEM = ("/usr", "/bin", "/sbin", "/opt", "/System/Library", "/System/Cryptexes", "/System/Volumes/Preboot", "/Library", "/Applications", "/private/etc",
          "/private/var/db", "/private/var/select", "/dev")
KEYS = ("/Library/Keychains", "/private/var/db/dslocal", "/.vol", "/private/etc/ssh")
# In these too, wherever they are, as in `ae.rules.secrets`.
INSTALLED = r"/(node_modules|site-packages|dist-packages|lib/python[0-9.]+t?)/"
CODE = "|".join(sorted(secrets.CODE))
# The Mac's own bash puts what comes after `<<` in a folder that all programs share, whatever it's told, and that's shut. So
# a command with that in it runs in zsh, which can be told where, and reads it as bash would: but for what only bash has, such as `shopt`.
AS_BASH = "/bin/zsh --emulate sh -o ksharrays -o bashrematch -o noshglob -o noignorebraces"
# As a program calls what holds a sign-in. The shell says which there are, as the AI tool can have added some.
SIGNED_IN = r"(^|_)(TOKEN|KEY|KEY_ID|SECRET|PAT|AUTH|CREDENTIALS?)$|PASSWORD|PASSWD|PASSPHRASE|APIKEY"


def can() -> bool:
    return checks.MAC and os.access(checks.SANDBOX, os.X_OK)


class Held:
    """One lead's, for as long as ae runs. `folders` are the project's, and `reads` what else is always open to it."""

    def __init__(self) -> None:
        self._own = Path(tempfile.mkdtemp(prefix="ae-lead-")).resolve()
        self._numbers = count(1)
        # All that a command can write to is in here. What says how it's held is beside it.
        self._temporary = self._own / "tmp"
        self._temporary.mkdir()
        (self._own / "run.sh").write_text(self._script(), encoding="utf-8")

    def command(self, command: str, folders: Sequence[Path], reads: Sequence[Path] = ()) -> str:
        """What to run in its place. The files that are shut are those that are there now."""
        profile = self._own / f"{next(self._numbers)}.sb"
        profile.write_text(_profile(self._temporary, folders, reads), encoding="utf-8")
        return f"/bin/sh {quote(str(self._own / 'run.sh'))} {quote(str(profile))} {quote(command)}"

    def close(self) -> None:
        shutil.rmtree(self._own, ignore_errors=True)

    def _script(self) -> str:
        told = checks._environment(self._temporary / "cache", self._temporary, network=True)
        told["UV_PROJECT_ENVIRONMENT"] = str(self._temporary / "venv")  # the project's own can't be changed
        told["PYTHONDONTWRITEBYTECODE"] = "1"
        told["TMPPREFIX"] = str(self._temporary / "zsh")  # where zsh puts what comes after `<<`
        shell = os.environ.get("SHELL") or ""
        shell = shell if shell in ("/bin/zsh", "/bin/bash") else "/bin/zsh"
        held = f'{checks.SANDBOX} -f "$1"'
        runs = f'{held} {shell} -c "$2"'
        if shell == "/bin/bash":
            runs = f'case "$2" in *"<<"*) {held} {AS_BASH} -c "$2";; *) {runs};; esac'
        return "\n".join([
            f"for name in $(/usr/bin/env | /usr/bin/sed -n 's/^\\([A-Za-z_][A-Za-z_0-9]*\\)=.*/\\1/p' | /usr/bin/grep -iE {quote(SIGNED_IN)}); do",
            '  unset "$name"', "done",
            *(f"export {name}={quote(value)}" for name, value in told.items()),
            runs, "code=$?",
            f'if [ "$code" -ne 0 ]; then printf "\\n%s\\n" {quote(rip.FAILED)} >&2; fi', 'exit "$code"', ""])


def _profile(temporary: Path, folders: Sequence[Path], reads: Sequence[Path]) -> str:
    home, ours = Path.home(), list(dict.fromkeys(one.resolve() for one in folders))
    ours += [main for one in list(ours) if (main := shut.main_of(one)) and main not in ours]
    closed = dict.fromkeys(file for one in ours for file in shut.around(one))
    hides = [home / name for name in (*worker.SIGN_INS, *worker.REMEMBERS)]
    hides += [settings.config_dir(), settings.data_dir(), *map(Path, KEYS)]
    hides = list(dict.fromkeys([*hides, *(one.resolve() for one in hides)]))
    # A project without a folder has one among ae's own things.
    inside = [one for one in ours if any(hidden in one.parents for hidden in hides)]
    opens = [*inside, *(one.resolve() for one in reads if one.is_file())]
    elsewhere = " ".join(f"(require-not {checks._in(one)})" for one in (*ours, *map(Path, SYSTEM)))
    names = [name for name in (*secrets.NAMES, *secrets.FOLDERS) if name != ".env*"]
    return "\n".join([
        checks.SYSTEM, checks.NETWORK,
        # As in the project, but by their names alone: ae doesn't look at each file out there.
        f"(deny file-read* (require-all {elsewhere} (require-not (regex #\"{INSTALLED}\")) "
        f"(require-not (regex #\"\\.({CODE})$\")) (require-any {' '.join(_named(name) for name in names)})))",
        f"(deny file-read* (require-all {elsewhere} (regex #\"/[.][eE][nN][vV][^/]*$\") "
        f"{' '.join(f'(require-not {checks._named(chr(42) + end)})' for end in secrets.EXAMPLES)}))",
        # An address in there can have a password in it.
        f"(deny file-read* (require-all {elsewhere} (regex #\"/[.]git/config$\")))",
        # What listens on this laptop, such as a database or ae itself, could change something for it.
        '(deny network-outbound (remote ip "localhost:*"))',
        f"(deny file-read* {checks._in(*hides)})",
        *([f"(allow file-read* {checks._in(*opens)})"] if opens else []),
        *(f"(deny file-read* {checks._named(name)})" for name in secrets.ENV_FILES),
        *(f"(deny file-read* {checks._in(file)})" for file in closed),
        f"(allow file-read* file-write* {checks._in(temporary)})",
        f"(allow network-bind (local unix-socket {checks._in(temporary)}))",
        f"(allow network-outbound (remote unix-socket {checks._in(temporary)}))",
    ])


def _named(pattern: str) -> str:
    """A file with this name, or all that's in a folder with it."""
    return checks._named(pattern).replace('$")', '(/|$)")')
