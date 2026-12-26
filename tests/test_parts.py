"""On GitHub, the Windows tests run in parts. Each file has to be in exactly one."""

import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def test_every_file_is_in_exactly_one_part():
    checks = (REPO / ".github" / "workflows" / "checks.yml").read_text(encoding="utf-8")
    job = checks.split("\n  windows-tests:\n")[1].split("\n    steps:\n")[0]
    (names,) = re.findall(r"^ +part: \[(.+)\]$", job, re.M)
    parts = dict(re.findall(r"^ +- part: (.+)\n((?:(?! +- part:).*\n?)+)", job, re.M))
    assert list(parts) == names.split(", ")  # or a part would run every file, or none

    last = parts.pop("the rest")
    named = [file for files in parts.values() for file in re.findall(r"tests/\w+\.py", files)]
    left_out = re.findall(r"--ignore=(tests/\w+\.py)", last)

    assert all("--ignore" not in files for files in parts.values())
    assert len(named) == len(set(named)) and all((REPO / file).is_file() for file in named)
    assert sorted(left_out) == sorted(named) == sorted(re.findall(r"tests/\w+\.py", last))
