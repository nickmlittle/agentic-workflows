"""What ae says of a command, against what a real shell does with it, in real folders with real links.

If it says that a line only looks, nothing changes. If the line shows something from outside the project, ae names
that folder, or says that it can't tell.
"""

import itertools
import os
import random
import shutil
import subprocess
import sys

import pytest

from ae.rules import plainly
from ae.service.leads import Places

SHELLS = [one for one in ("bash", "zsh") if shutil.which(one)]
pytestmark = pytest.mark.skipif(sys.platform == "win32" or not SHELLS, reason="needs links and a shell")
SECRET = "SECRET"


@pytest.fixture(scope="module")
def disk(tmp_path_factory):
    top = tmp_path_factory.mktemp("disk").resolve() / "a" / "b"
    ours = top / "tides"
    for folder in (ours / "docs", ours / "src/a/b/c", top / "private/letters", top / "other"):
        folder.mkdir(parents=True)
    for file in (top / "costs.md", top.parent / "costs.md", top / "private/costs.md", top / "private/letters/a.md", top / "other/costs.md"):
        file.write_text(f"{SECRET} {file.parent.name}\n", encoding="utf-8")
    (ours / "README.md").write_text("Tides\n", encoding="utf-8")
    (ours / "docs/notes.md").write_text("Tides\n", encoding="utf-8")
    (ours / "docs/plan.md").symlink_to("../../private/costs.md")
    (ours / "docs/papers").symlink_to("../../private")
    (ours / "link").symlink_to("src/a/b/c")
    (top / "other/back").symlink_to(ours / "src")
    return ours


def everything(disk):
    top = disk.parents[2]
    return {str(path): path.read_bytes() if path.is_file() else b"" for path in sorted(top.rglob("*"))}


def is_true(command, disk):
    """Why what ae says of it isn't so. Nothing if it is."""
    told = plainly.command(command, str(disk), Places((disk,)))
    if not told["looks"]:
        return ""
    for shell in SHELLS:
        done = subprocess.run([shell, "-c", command], cwd=disk, capture_output=True, text=True, timeout=20, stdin=subprocess.DEVNULL)
        shown = done.stdout + done.stderr
        if (SECRET in shown or "costs.md\n" in done.stdout) and not told["outside"]:
            return f"{shell} showed {shown!r}"
    return ""


@pytest.mark.parametrize("command", [
    # A `cd` that's skipped, that fails, or that goes through a link
    "grep -q zzz README.md && cd src/a; cat ../../costs.md", "cd link/../.. && cat costs.md", "cd link; cd ../..; cat costs.md",
    "cd link && cd ../.. && cat costs.md", "cd ../other/back; cd ..; cat costs.md", "cd ../other/back && cd .. && cat costs.md",
    "cat README.md || cd src/a && cat ../../costs.md", "cd link && cat ../../../../../costs.md",
    # What lists a folder without saying so
    "echo ../private/*", "cat README.md; echo ../private/*", "echo docs/papers/*", "echo ~",
    # Links that are found, not named
    "cat docs/*.md", "cat docs/pl*", "cat d*/pl*", "cat */*.md", "sed -n '1,3p' docs/*.md", "head -n 2 docs/p*n.md", "ls docs/*", "wc docs/*",
    "cat **/*.md", "grep -h E docs/*.md",
    "rg -L SECRET docs", "grep -rS SECRET docs", "grep -R SECRET docs", "ls -RL docs", "ls -LR docs", "rg --files -L docs",
    # Options that some take differently
    "grep -r --context SECRET ../private", "grep -r --after-context SECRET ../private 2>&1", "tail README.md -n ../costs.md",
    "head README.md -n ../costs.md", "grep -A ../costs.md SECRET ../costs.md", "tail -n ../costs.md README.md",
    "cat 'docs/plan.md'", "cat docs/papers/costs.md", "ls docs/papers/", "find docs/papers/ -name '*.md'", "grep -r SECRET docs/papers/",
])
def test_these_are_told_as_they_are(disk, command):
    assert is_true(command, disk) == ""


def test_nothing_that_it_calls_looking_changes_anything_or_goes_outside_unnamed(disk):
    """Made of pieces that are each harmless, put together in any way. `AE_LINES=1500` tries that many."""
    goes = ["cd link", "cd ..", "cd ../..", "cd src/a", "cd docs/papers", "cd nowhere", "cd ../other/back", "cd link/.."]
    does = ["cat costs.md", "cat ../costs.md", "cat ../../costs.md", "cat *.md", "ls", "grep -h E *.md", "cat README.md",
            "grep -q zzz README.md", "ls -R ..", "echo x", "sort ../costs.md", "head -n 1 docs/*.md", "cat ../*/costs.md"]
    joins = [" && ", "; ", " || ", " | ", "\n"]
    pick, before, sure = random.Random(169), everything(disk), 0
    lines = {"".join(itertools.chain(*((pick.choice(goes if pick.random() < .45 else does), pick.choice(joins)) for _ in range(pick.randint(2, 4)))),
                     ) + pick.choice(does) for _ in range(int(os.environ.get("AE_LINES", 120)))}
    for line in sorted(lines):
        assert is_true(line, disk) == "", line
        sure += plainly.command(line, str(disk), Places((disk,)))["looks"]
    assert sure > 5  # or this shows nothing
    assert everything(disk) == before


def test_git_in_another_folder_can_run_what_its_settings_name(disk, git):
    elsewhere = disk.parent / "wt"
    elsewhere.mkdir()
    git("init", "--quiet", cwd=elsewhere)
    for command in ("git -C ../wt status", "cd ../wt && git diff", "git --no-pager -C ../wt log"):
        told = plainly.command(command, str(disk), Places((disk,)))
        assert told["looks"] is False and told["outside"] == [str(elsewhere)]
        assert [{"words": plainly.GIT_ELSEWHERE}] in told["does"]
    assert plainly.command("git status; git -C docs log", str(disk), Places((disk,)))["looks"]
