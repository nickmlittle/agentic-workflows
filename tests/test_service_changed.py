"""What a piece of work changed, as the page shows it."""

import sys

import pytest
from test_service_merging import commit  # noqa: F401

from ae.errors import AeError
from ae.service import changed

pytestmark = pytest.mark.git
ODD = "two lines" if sys.platform == "win32" else "two\nlines*"  # Windows has no such names


@pytest.fixture
def since(repo, git):
    (repo / "long.txt").write_text("".join(f"{number}\n" for number in range(100)))
    (repo / "picture.png").write_bytes(b"\0\1\2")
    git("add", ".", cwd=repo)
    git("commit", "-m", "Begin", cwd=repo)
    return git("rev-parse", "HEAD", cwd=repo)


def test_each_kind_of_change(repo, git, since):
    git("mv", "long.txt", "longer name.txt", cwd=repo)
    (repo / "longer name.txt").write_text("".join(f"{number}\n" for number in range(101)))
    (repo / "picture.png").write_bytes(b"\0\1\3")
    (repo / "readme.txt").write_text("diff --git a/x b/x\nhello")
    (repo / f"{ODD}.txt").write_text("x\n")
    git("add", ".", cwd=repo)
    git("commit", "-m", "All", cwd=repo)
    files = {one["path"]: one for one in changed.between(repo, since, "HEAD")["files"]}
    assert set(files) == {"longer name.txt", "picture.png", "readme.txt", f"{ODD}.txt"}
    moved = files["longer name.txt"]
    assert (moved["how"], moved["before"], moved["added"], moved["removed"]) == ("renamed", "long.txt", 1, 0)
    assert "+100" in moved["text"] and moved["text"].startswith("@@")
    assert (files["picture.png"]["binary"], files["picture.png"]["text"], files["picture.png"]["added"]) == (True, "", None)
    assert "+diff --git a/x b/x" in files["readme.txt"]["text"] and "\\ No newline" in files["readme.txt"]["text"]
    assert files[f"{ODD}.txt"]["how"] == "added"


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs a right there")
def test_a_file_that_became_a_link_does_not_shift_the_others(repo, git, since):
    (repo / "readme.txt").unlink()
    (repo / "readme.txt").symlink_to("long.txt")
    (repo / "s.txt").write_text("this is s\n")
    (repo / "z.txt").write_text("this is z\n")
    now = {one["path"]: one["text"] for one in changed.so_far(repo, repo, since)["files"]}
    git("add", ".", cwd=repo)
    git("commit", "-m", "All", cwd=repo)
    files = {one["path"]: one["text"] for one in changed.between(repo, since, "HEAD")["files"]}
    assert files == now and "+long.txt" in files["readme.txt"] and "-" in files["readme.txt"]
    assert "+this is s" in files["s.txt"] and "+this is z" in files["z.txt"]


def test_a_lot_is_cut_and_says_so(repo, git, since, monkeypatch):
    monkeypatch.setattr(changed, "LONGEST", 50)
    monkeypatch.setattr(changed, "MOST", 2)
    for name in ("a", "b", "c"):
        (repo / name).write_text("line\n" * 50)
    git("add", ".", cwd=repo)
    git("commit", "-m", "All", cwd=repo)
    told = changed.between(repo, since, "HEAD")
    assert [one["path"] for one in told["files"]] == ["a", "b"] and told["more"] == 1
    assert all(one["cut"] and len(one["text"]) <= 50 and one["added"] == 50 for one in told["files"])


def test_nothing_from_the_project_or_the_settings_runs_for_it(repo, git, since, tmp_path):
    ran = tmp_path / "ran"
    git("config", "diff.external", f"touch {ran}", cwd=repo)
    git("config", "diff.own.textconv", f"touch {ran}; cat", cwd=repo)
    git("config", "diff.noprefix", "true", cwd=repo)
    git("config", "color.ui", "always", cwd=repo)
    (repo / ".gitattributes").write_text("*.txt diff=own\n")
    (repo / "readme.txt").write_text("changed\n")
    git("add", ".", cwd=repo)
    git("commit", "-m", "All", cwd=repo)
    told = changed.between(repo, since, "HEAD")["files"]
    assert not ran.exists() and "+changed" in told[1]["text"] and "\x1b" not in told[1]["text"]


def test_what_is_there_now_is_read_without_touching_anything(repo, git, since, tmp_path, monkeypatch):
    monkeypatch.setattr(changed, "BIGGEST", 1000)
    ran = tmp_path / "ran"
    hook = repo / ".git" / "hooks" / "post-index-change"
    hook.parent.mkdir(exist_ok=True)
    hook.write_text(f"#!/bin/sh\ntouch {ran}\n")
    hook.chmod(0o755)
    git("config", "core.fsmonitor", f"touch {ran}; true", cwd=repo)
    (repo / "readme.txt").write_text("staged\n")
    git("-c", "core.fsmonitor=false", "-c", "core.hooksPath=/dev/null", "add", "readme.txt", cwd=repo)
    (repo / "readme.txt").write_text("and more\n")
    (repo / f"{ODD}.txt").write_text("x\n")
    (repo / "big.txt").write_text("x\n" * 1000)
    other = repo / "other"
    git("init", "-q", str(other), cwd=repo)
    (other / "in it.txt").write_text("x")
    index, objects = (repo / ".git" / "index").read_bytes(), sorted((repo / ".git" / "objects").rglob("*"))
    told = changed.so_far(repo, repo, since)
    files = {one["path"]: one for one in told["files"]}
    assert set(files) == {"readme.txt", f"{ODD}.txt", "big.txt"} and "+and more" in files["readme.txt"]["text"]
    assert files["big.txt"]["binary"] and files["big.txt"]["text"] == ""
    assert not ran.exists() and (repo / ".git" / "index").read_bytes() == index
    assert sorted((repo / ".git" / "objects").rglob("*")) == objects


def test_what_came_from_main_is_left_out_also_where_it_clashed(repo, git, since):
    def commits(name, text):
        (repo / name).write_text(text)
        git("add", ".", cwd=repo)
        git("commit", "-m", name, cwd=repo)
        return git("rev-parse", "HEAD", cwd=repo)

    git("switch", "-qc", "work", cwd=repo)
    first = commits("gate.txt", "mine\n")
    git("switch", "-q", "main", cwd=repo)
    commits("pond.txt", "deep\n")
    main = commits("gate.txt", "theirs\n")
    git("switch", "-q", "work", cwd=repo)
    git("merge", "-X", "ours", "--no-edit", "main", cwd=repo)
    assert [one["path"] for one in changed.apart(repo, first, "HEAD", main)["files"]] == []
    last = commits("gate.txt", "both\n")
    (one,) = changed.apart(repo, first, last, main)["files"]
    assert one["path"] == "gate.txt" and "-mine" in one["text"] and "<<<" not in one["text"]


def test_a_commit_that_is_gone_says_so(repo, since):
    with pytest.raises(AeError, match="isn't in shop any more"):
        changed.between(repo, since, "f" * 40)
