"""Bad examples are put together from pieces, so this file passes the check itself."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

CHECK = Path(__file__).parents[2] / "scripts" / "privacy_check.py"
PERSON = "sam" + "@" + "shop.co.uk"


def check(repo, *args):
    return subprocess.run(
        [sys.executable, str(CHECK), *args], cwd=repo, capture_output=True, encoding="utf-8"
    )


@pytest.fixture
def commit(repo, git):
    def run(content="x\n", name="notes.txt", message="More", **identity):
        (repo / name).write_bytes(content.encode("utf-8"))
        git("add", "-A", cwd=repo)
        options = [part for item in identity.items() for part in ("-c", "=".join(item))]
        git(*options, "commit", "-m", message, cwd=repo)

    return run


@pytest.mark.parametrize(
    "content",
    [
        PERSON,
        f"mailto:{PERSON.upper()}",
        "sam+work" + "@" + "users.noreply.github.com.example.org",
        "noreply" + "@" + "shop.co.uk.example",
        "/Us" + "ers/sam/Projects",
        "file:///Us" + "ers/sam",
        "/ho" + "me/sam/code",
        "C:\\Us" + "ers\\Sam\\code",
        '"c:\\\\us' + 'ers\\\\sam"',
        "C:/Us" + "ers/Sam",
    ],
)
def test_finds_people_and_their_folders(repo, commit, content):
    commit(f"fine\n{content}\n")

    result = check(repo)

    assert result.returncode == 1
    assert "notes.txt:2" in result.stdout
    assert content not in result.stdout, "the log is public too"


@pytest.mark.parametrize(
    "content",
    [
        "12+sam@users.noreply.github.com",
        "Co-Authored-By: Claude <noreply@anthropic.com>",
        "git clone git@github.com:someone/shop.git",
        "uses: actions/checkout@v7",
        "~/Projects and $HOME/Projects and %USERPROFILE%",
        "https://example.com/home/page and GET api.github.com/users/sam",
    ],
)
def test_leaves_the_rest_alone(repo, commit, content):
    commit(content)

    result = check(repo)

    assert (result.returncode, result.stdout) == (0, ""), result.stdout


def test_looks_at_file_names_and_ignores_files_git_does_not_have(repo, commit):
    (repo / "scratch.txt").write_text(PERSON, encoding="utf-8")
    assert check(repo).returncode == 0

    commit(name=f"{PERSON}.txt")
    assert check(repo).returncode == 1


def test_looks_at_who_wrote_new_commits_and_what_they_said(repo, commit, git, monkeypatch):
    for variable in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
        monkeypatch.delenv(variable)
    fine = {"user.email": "test@users.noreply.github.com"}
    start = git("rev-parse", "HEAD", cwd=repo)
    commit("1", **fine)
    assert check(repo, f"{start}..HEAD").returncode == 0

    commit("2", **{"user.email": PERSON})
    assert check(repo).returncode == 0, "only the commits asked about"
    result = check(repo, f"{start}..HEAD")
    assert result.returncode == 1
    assert PERSON not in result.stdout

    after = git("rev-parse", "HEAD", cwd=repo)
    commit("3", message=f"Ask {PERSON}", **fine)
    assert check(repo, f"{after}..HEAD").returncode == 1


def test_looks_at_what_was_added_and_taken_out_again(repo, commit, git):
    start = git("rev-parse", "HEAD", cwd=repo)
    commit(f"fine\n{PERSON}\n")
    commit("fine\n")
    assert check(repo).returncode == 0

    result = check(repo, f"{start}..HEAD")

    assert result.returncode == 1
    assert PERSON not in result.stdout


def test_looks_at_the_whole_of_an_added_line(repo, commit, git):
    start = git("rev-parse", "HEAD", cwd=repo)
    commit("s" + PERSON[3:])
    commit("fine")

    assert check(repo, f"{start}..HEAD").returncode == 1


def test_added_code_is_not_mistaken_for_an_address(repo, commit, git):
    start = git("rev-parse", "HEAD", cwd=repo)
    commit("@pytest.fixture\ndef one(): ...\n")

    assert check(repo, f"{start}..HEAD").returncode == 0


@pytest.fixture
def merge(repo, commit, git):
    """Merge two branches that changed the same line, settling it with `content`."""

    def run(content):
        git("checkout", "-b", "other", cwd=repo)
        commit("theirs\n")
        git("checkout", "main", cwd=repo)
        commit("ours\n")
        git("merge", "--no-commit", "-s", "ours", "other", cwd=repo)
        commit(content, message="Merge")
        assert len(git("rev-parse", "HEAD^@", cwd=repo).split()) == 2

    return run


def test_code_added_in_a_merge_is_not_mistaken_for_an_address(repo, merge, git):
    start = git("rev-parse", "HEAD", cwd=repo)
    merge("@pytest.fixture\ndef one(): ...\n")

    result = check(repo, f"{start}..HEAD")

    assert (result.returncode, result.stdout) == (0, ""), result.stdout


def test_looks_at_what_was_added_in_a_merge(repo, commit, merge, git):
    start = git("rev-parse", "HEAD", cwd=repo)
    merge(f"{PERSON}\n")
    commit("fine\n")

    result = check(repo, f"{start}..HEAD")

    assert result.returncode == 1
    assert PERSON not in result.stdout


def test_taking_something_personal_out_is_allowed(repo, commit, git):
    commit(PERSON)
    start = git("rev-parse", "HEAD", cwd=repo)
    commit("fine")

    assert check(repo, f"{start}..HEAD").returncode == 0


def test_a_range_that_does_not_exist_is_a_failure(repo):
    assert check(repo, "nowhere..HEAD").returncode not in (0, 1)


@pytest.mark.skipif("GITHUB_ACTIONS" in os.environ, reason="it's a step of its own there")
def test_this_repo_passes():
    result = check(CHECK.parent)

    assert result.returncode == 0, result.stdout
