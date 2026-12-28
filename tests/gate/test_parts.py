"""On GitHub, the Windows tests run in parts. Each file has to be in exactly one."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def test_every_file_is_in_exactly_one_part():
    checks = (REPO / ".github" / "workflows" / "everything.yml").read_text(encoding="utf-8")
    job = checks.split("\n  windows-tests:\n")[1].split("\n    steps:\n")[0]
    (names,) = re.findall(r"^ +part: \[(.+)\]$", job, re.M)
    parts = dict(re.findall(r"^ +- part: (.+)\n((?:(?! +- part:).*\n?)+)", job, re.M))
    assert list(parts) == names.split(", ")  # or a part would run every file, or none

    asked_for = re.findall(r"matrix\.part == '(.+?)'", checks)
    assert asked_for and set(asked_for) <= set(parts)  # or that step would never run

    # Nothing but files, as another option could leave out tests.
    words = {part: re.sub(r"^ +files:( >-)?", "", said).split() for part, said in parts.items()}
    last = words.pop("the rest")
    named = [file for files in words.values() for file in files]
    assert all(words.values()) and len(named) == len(set(named))
    assert all(re.fullmatch(r"tests/(gate|test_\w+\.py)", file) and (REPO / file).exists() for file in named)
    assert sorted(last) == sorted(["tests", *(f"--ignore={file}" for file in named)])
