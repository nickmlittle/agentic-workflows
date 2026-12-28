"""What a lead's command could show of the files that are shut to it, in a real project with made-up secrets."""

import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from ae.errors import AeError
from ae.service import shown

WINDOWS = sys.platform == "win32"


@pytest.fixture(scope="session")
def still(tmp_path_factory):
    """For what changes nothing in it, as git takes long to start on Windows.

    git has all but “.env”, which it ignores, “server.pem” and what's in `secrets`.
    """
    folder = (tmp_path_factory.mktemp("still") / "shop").resolve()
    for name, text in {
        "till.py": "total = 1\n", "README.md": "# Shop\n", "src/a.py": "a = 1\n", "docs/env.md": "About .env\n", ".env.example": "KEY=\n",
        ".gitignore": ".env\n",
    }.items():
        (folder / name).parent.mkdir(parents=True, exist_ok=True)
        (folder / name).write_text(text, encoding="utf-8")
    for words in (["init", "-q"], ["config", "user.name", "A"], ["config", "user.email", "a@users.noreply.github.com"], ["add", "-A"], ["commit", "-qm", "Shop"]):
        subprocess.run(["git", *words], cwd=folder, check=True, capture_output=True)
    for name in (".env", "server.pem", "secrets/db.txt"):
        (folder / name).parent.mkdir(exist_ok=True)
        (folder / name).write_text(f"made-up {name}", encoding="utf-8")
    return folder


@pytest.fixture
def shop(still, tmp_path):
    return Path(shutil.copytree(still, (tmp_path / "shop").resolve()))


ALL = {".env", "server.pem", "secrets/db.txt"}


def look(shop, command, at="", **more):
    """How it goes: `no` is refused, `asks` is asked about, and the files that it names."""
    held = shown.command(command, str(shop / at), [shop], **more)
    assert not (held.no and held.asks)
    said = held.no or held.asks
    return "no" if held.no else "asks" if held.asks else "", {name for name in ALL if name in said}


@pytest.mark.parametrize("command", [
    "ls", "ls -la", "ls -R secrets", "pwd", "git status", "git status --short", "git log --oneline -20", "git log -p", "git branch -a",
    "git diff", "git diff main...other", "git diff --stat -- src", "git show HEAD:till.py", "git show HEAD --stat", "git grep -n total",
    "git blame till.py", "git ls-files", "git rev-list --count HEAD", "git worktree list", "git -C src log", "git --no-pager log",
    "cat till.py", "cat ./src/a.py README.md", "head -20 till.py", "tail -n 5 till.py", "sed -n '1,20p' till.py", "wc -l till.py src/a.py",
    "cat *.py", "cat src/*", "cat .env.example", "grep -n total till.py", "grep -rn total src", "grep -rn '.env' docs", "grep -rn .env docs",
    "rg total src", "grep -rn total src docs --include=*.py", "cat till.py | grep total | head -5", "cat till.py | rg total", "ls | wc -l",
    "find . -name '*.pem'", "find . -type f | head -5", "du -sh .", "stat till.py", "file till.py", "diff till.py src/a.py",
    "cd src && cat a.py", "cd src && git log --oneline", "echo .env", "git log -- .env", "git log -S.env", "gh pr list", "gh pr view 3 --json title",
    "ls 2>/dev/null; git status", "date", "which python3", "rg --files", "rg --files src", "stat .env", "du -sh *", "file *", "wc -l *",
    "git log --pretty=format:'%h %s' -3", "grep -n '\"total\"' till.py", "git log --oneline | sed 's/a/b/'", "git log | sed -E 's/a+/b/g' | sort | uniq -c",
    "cat till.py | jq .name", "cat till.py | jq -r '.a[\"b\"] | $x'", "find . -name '*.py' | xargs wc -l", "find . -print0 | xargs -0 ls -la",
    "test -f till.py && echo yes", "git config --get user.name", "# what's changed?\ngit status", "git show stash@{0}", "git diff HEAD@{1} -- src",
    "git show HEAD~1", "git show main", "git show 'HEAD^{}'", "git fetch origin", "git tag -l", "git stash show -p", "ls; echo exit=$?",
    "git show --stat HEAD", "sed 's/a/b/' till.py", "sed -n '2,$p' till.py", "jq .env till.py", "rg --hidden --files", "grep -n \"total\\b\" till.py", "grep -rn \"a\\|b\" src", "sed -n '1,2p;5,7p' till.py", "rg --sort path a src",
    "grep -rn --include '*.py' total src", "git blame -L 1,1 till.py", "git diff HEAD~2 HEAD^", "grep '^total$' till.py", "git show 0123abcd", "git cat-file -p HEAD",
])
def test_what_shows_none_goes_on_as_before(still, command):
    assert look(still, command) == ("", set())


@pytest.mark.parametrize("command", [
    "cat .env", "cat ./.env", "cat src/../.env", "cat till.py .env", "head -1 .env", "tail -n1 .env", "grep KEY .env", "grep -n -i key .env",
    "sed -n 1p .env", "sort .env", "strings .env", "diff till.py .env", "cat till.py; cat .env", "cat till.py | sort - .env", "cat '.env'",
    "cd src && cat ../.env", "cd src; cat .env", "grep -f .env till.py", "grep -f.env till.py", "grep -nf.env till.py", "wc --files0-from=.env",
    "rg --file=.env total", "grep -e KEY .env", "git diff --no-index /dev/null .env", "date -f .env", "sort --files0-from=.env", "nl .env", "base64 -i .env",
    "git blame --contents .env till.py", "git blame --ignore-revs-file .env till.py", "git blame -S .env till.py", "git config -f .env -l",
    "git tag -F .env v1", "git tag -aF.env v1", "git tag -a --file=.env v1; git tag -n9",
    "cat till.py | jq --rawfile x .env .", "sed 's/a/b/' .env", "grep --regexp=KEY .env", "git -C src diff --no-index a.py ../.env", "gh pr diff --body-file=.env",
])
def test_one_that_names_a_shut_file_is_refused_and_says_which(still, command):
    assert look(still, command) == ("no", {".env"})


@pytest.mark.parametrize("command, names", [
    ("grep -r KEY .", ALL), ("grep -rn KEY", ALL), ("grep KEY -r", ALL), ("grep -r -A 3 KEY", ALL), ("grep -r -m 1 src", ALL),
    ("grep -r KEY src secrets", {"secrets/db.txt"}), ("rg KEY", ALL), ("rg -uu KEY .", ALL), ("rg KEY secrets", {"secrets/db.txt"}),
    ("egrep -r KEY .", ALL), ("grep --recursive KEY .", ALL), ("grep --directories=recurse KEY .", ALL), ("grep -d recurse KEY .", ALL),
    ("cat till.py | grep -r KEY .", ALL), ("ls; rg KEY", ALL), ("git status && grep -rn KEY .", ALL), ("cd secrets && grep -r KEY .", ALL),
    ("cd src && grep -r KEY ..", ALL), ("diff -r . src", ALL), ("diff secrets src", {"secrets/db.txt"}), ("git grep --no-index KEY", ALL),
    ("git grep --untracked KEY", ALL), ("git grep --untr KEY", ALL), ("git diff --no-index src secrets", {"secrets/db.txt"}),
    ("cat .env*", {".env"}), ("cat .e*", {".env"}), ("cat *", {"server.pem"}), ("cat *.pem", {"server.pem"}), ("cat */db.txt", {"secrets/db.txt"}),
    ("tail -n1 secrets/*", {"secrets/db.txt"}), ("head -5 se????/*", set()), ("cat s*/*", {"secrets/db.txt"}), ("rg KEY s*", {"secrets/db.txt", "server.pem"}),
    ("grep KEY *", {"server.pem", "secrets/db.txt"}), ("grep -R KEY src", ALL), ("rg -L KEY src", ALL),
    # Only `rg` lists files so, and not after `--` or as what comes with another option.
    ("rg KEY -- . --files", ALL), ("rg -e KEY -e --files", ALL), ("grep -r -e KEY -e --files .", ALL), ("grep -h KEY -r . -- --files", ALL),
    ("rg --type --files KEY", ALL),
    # What comes with an option isn't where it looks, and the first of the others neither.
    ("grep -r --exclude-dir src KEY", ALL), ("grep -r --exclude-dir node_modules src", ALL), ("rg --sort path -e KEY secrets src", {"secrets/db.txt"}),
    ("grep -r KEY src --some secrets", {"secrets/db.txt"}), ("rg --sort path --follow KEY src", ALL),
    # Claude Code can have a `grep` of its own that goes through a folder without being told to.
    ("grep KEY .", ALL), ("grep KEY secrets", {"secrets/db.txt"}), ("grep KEY", ALL),
    ("git grep --un KEY", ALL), ("git grep --recurse-submodules KEY", ALL), ("git diff --submodule=diff", ALL),
])
def test_one_that_goes_over_a_shut_file_is_asked_about_and_the_question_names_it(still, command, names):
    how, found = look(still, command)
    assert (how, found >= names) == ("asks" if names else "", True)
    if names and names != ALL:
        assert not found & {"secrets/db.txt"} - names


@pytest.mark.parametrize("command", [
    "npm test", "python3 build.py", "find . -type f | xargs cat", "find . -exec cat {} +", "cat $(ls -a)", "for f in *; do cat $f; done", "awk 1 till.py",
    "bash -c 'cat till.py'", "X=1 cat till.py", "cat till.py > out", "cat < till.py", "git -c core.pager=cat log", "tar c .",
    "git archive HEAD", "git fetch --upload-pack='cat .env >&2;' .", "git fetch --upl x .", "cat *~till.py", "cat *.pem~a*", "grep KEY *~till.py",
    "git tag -F *~till.py v1", "cat $?.pem", "cat $?", "git stash show -p -u", "git stash show --include-untracked", "git show stash^3", "git show stash@{1}^3:.env",
    "file -m src/.. till.py", "cat \"\\$HOME\"", "cat \"a\\\"", "git stash -u", "git config user.name x", "echo .env | xargs wc", "xargs -0", "wc --files0-from=till.py", "cat s'e'*",
    "cat ~'/x'", "sed -n 1p till.py -f x", "cat **/*", "cat .*", "cd - && cat till.py", "cat ~other/x", "./cat till.py", "git apply x", "cat {a,b}", "xargs cat",
    "git diff --no-index /dev/null **/.env", "git diff --no-index /dev/null ~+/.env", "find . -print0 | sort --files0-from=-", "sed 's/a/b/e' till.py",
    "sed 's/a/b/w x' till.py", "sed -i 's/a/b/' till.py", "jq -n 'import \"secrets\" as $x; $x'", "find . | xargs cat", "find . | xargs -I x cat x",
    "echo 'a' 'b\"' $(cat till.py)", "grep -r KEY $PWD", "gh api user", "cat [a-z]*", "x" * 5000,
])
def test_what_it_cannot_tell_is_asked_about_with_all_of_them(still, command):
    assert look(still, command) == ("asks", ALL)


def test_what_it_cannot_take_apart_names_the_one_that_is_written_there_first(shop):
    for number in range(9):
        (shop / f"a{number}.pem").write_text("made-up", encoding="utf-8")
    for command in ("python3 -c \"print(open('secrets/db.txt').read())\"", "cat < secrets/db.txt"):
        assert "what's in “secrets/db.txt”, " in shown.command(command, str(shop), [shop]).asks


def test_a_project_without_such_files_asks_nothing(shop):
    for name in (".env", "server.pem", "secrets/db.txt"):
        (shop / name).unlink()
    for command in ("cat .env", "grep -r KEY .", "npm test", "cat $(ls)", "rg KEY"):
        assert shown.command(command, str(shop), [shop]) == shown.NOTHING
    assert shown.searching("KEY", "", str(shop), [shop]) == shown.reading(".env", str(shop), [shop]) == shown.NOTHING


@pytest.mark.skipif(WINDOWS, reason="bash and zsh")
@pytest.mark.parametrize("shell", ["bash", "zsh"])
def test_what_goes_on_unasked_shows_none_in_a_real_shell(shop, shell):
    """All that the test above lets through, and more, for real."""
    if not shutil.which(shell):
        pytest.skip(f"no {shell} here")
    quiet = [mark for mark in test_what_shows_none_goes_on_as_before.pytestmark if mark.name == "parametrize"][0].args[1]
    more = [f"{program} {options} {place}" for program in ("cat", "head -3", "grep made", "grep -r made", "grep -rn made", "rg made", "tail -n 2", "diff -r src")
            for options in ("", "-n") for place in ("", ".", "*", "src", "s*", "sec*", ".e*", "docs/..", "secrets/../src", "*/*", "till.py")]

    def leaks(command):
        """None if it's asked about or refused."""
        if command.startswith("gh ") or look(shop, command)[0]:
            return None
        done = subprocess.run([shell, "-c", command], cwd=shop, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20)
        return "made-up" in done.stdout + done.stderr

    commands = (*quiet, *more)
    with ThreadPoolExecutor(4) as pool:
        found = dict(zip(commands, pool.map(leaks, commands)))
    assert [command for command, leaked in found.items() if leaked] == []
    assert sum(leaked is False for leaked in found.values()) > len(quiet)


def test_goes_by_where_the_agents_shell_is(shop):
    assert look(shop, "cat db.txt", "secrets")[0] == "no"
    assert look(shop, "cat db.txt", "src") == ("", set())
    assert look(shop, "grep -r KEY .", "src") == ("", set())


def test_a_change_that_git_follows_shows_in_a_diff_of_it(shop):
    subprocess.run(["git", "add", "server.pem"], cwd=shop, check=True)
    for command in ("git diff", "git diff --cached", "git grep made", "git show :server.pem", "git status -v", "cd src && git diff"):
        assert look(shop, command) == ("asks", {"server.pem"}), command
    for command in ("git status", "git log -p", "git show HEAD", "git show HEAD:till.py", "git blame till.py"):
        assert look(shop, command) == ("", set()), command


def test_a_change_shows_also_if_the_whole_folder_is_shut(shop, monkeypatch):
    """With very many files in a folder for secrets, that folder is shut in place of each file."""
    monkeypatch.setattr(shown.shut, "MANY", 9)
    for number in range(12):
        (shop / f"secrets/{number}").write_text(f"made-up {number}", encoding="utf-8")
    subprocess.run(["git", "add", "secrets"], cwd=shop, check=True)
    for command in ("git grep made", "git show :secrets/7", "git diff --cached", "git status -v"):
        assert "secrets" in shown.command(command, str(shop), [shop]).asks, command
    assert "secrets" in shown.command("git blame secrets/7", str(shop), [shop]).no


def test_what_is_added_and_not_committed_can_be_read_by_its_id(shop):
    subprocess.run(["git", "add", "server.pem"], cwd=shop, check=True)
    id = subprocess.run(["git", "rev-parse", ":server.pem"], cwd=shop, check=True, capture_output=True, text=True).stdout.strip()
    for command in (f"git show {id}", f"git cat-file -p {id[:7]}", f"git cat-file blob {id.upper()}", f"git show v1-0-g{id}",
                    f"git show '{id}^{{}}'", f"git show '{id}^{{blob}}'", f"git cat-file blob '{id}^{{}}'", "echo :server.pem | git show --stdin", "echo :server.pem | git cat-file --batch"):
        assert look(shop, command) == ("asks", {"server.pem"}), command
    commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=shop, check=True, capture_output=True, text=True).stdout.strip()
    assert look(shop, f"git show {commit}") == look(shop, "git show HEAD") == ("", set())


def test_if_git_does_not_say_what_it_follows_all_count(shop, monkeypatch):
    real = shown._ask
    monkeypatch.setattr(shown, "_ask", lambda at, *words: subprocess.CompletedProcess([], 1, "", "") if words[0] == "ls-files" else real(at, *words))
    assert look(shop, "git diff") == ("asks", ALL)


def test_where_there_is_no_git_it_compares_any_two_files(shop):
    assert look(shop, "cd .. && git diff shop/till.py shop/.env") == ("no", {".env"})
    assert look(shop, "git -C .. diff shop/src shop/secrets") == ("asks", {"secrets/db.txt"})
    assert look(shop, "git -C .. grep KEY")[0] == "asks"


@pytest.mark.skipif(WINDOWS, reason="links need more rights there")
def test_back_from_a_link_is_not_sure(shop):
    (shop / "docs/deep").mkdir()
    (shop / "src/link").symlink_to(shop / "docs/deep")
    assert look(shop, "cd src/link/.. && cat a.py") == ("asks", ALL)
    assert look(shop, "cd src/link && cat x") == ("", set())


def test_an_odd_name_in_quotes_is_still_that_file(shop):
    if WINDOWS:
        pytest.skip("no such names there")
    (shop / 'a"$b.pem').write_text("made-up", encoding="utf-8")
    assert shown.command("cat 'a\"$b.pem'", str(shop), [shop]).no


def test_what_git_has_with_that_content_is_open(shop):
    subprocess.run(["git", "add", "server.pem"], cwd=shop, check=True)
    subprocess.run(["git", "commit", "-qm", "A made-up key for tests"], cwd=shop, check=True)
    assert look(shop, "cat server.pem") == ("", set())
    assert look(shop, "git diff") == ("", set())
    assert look(shop, "grep -r KEY .") == ("asks", {".env", "secrets/db.txt"})


def test_an_env_file_is_shut_by_its_name_also_if_git_has_it(shop):
    """As for a worker, and as Claude Code's own rules have it."""
    subprocess.run(["git", "add", "-f", ".env"], cwd=shop, check=True)
    subprocess.run(["git", "commit", "-qm", "Made up"], cwd=shop, check=True)
    assert look(shop, "cat .env") == ("no", {".env"})
    assert look(shop, "git diff main -- src") == ("", set())  # git shows no more than what was committed


@pytest.mark.skipif(WINDOWS, reason="links need more rights there")
def test_another_name_for_a_shut_file_is_that_file(shop):
    (shop / "plain").symlink_to(shop / ".env")
    (shop / "all").symlink_to(shop / "secrets")
    os.link(shop / "server.pem", shop / "hard")
    assert look(shop, "cat plain")[0] == "no"
    assert look(shop, "cat hard")[0] == "no"
    assert look(shop, "cat all/db.txt")[0] == "no"
    assert look(shop, "cat a*/*")[0] == "asks"
    (shop / "src/up").symlink_to(shop)
    assert look(shop, "diff -rN docs src") == ("asks", ALL)
    assert shown.reading(str(shop / "plain"), str(shop), [shop]).no


@pytest.mark.skipif(sys.platform != "darwin", reason="where capitals don't count")
def test_other_capitals_are_the_same_file(shop):
    assert look(shop, "cat .ENV")[0] == "no"
    assert look(shop, "cat SERVER.p*")[0] == "asks"
    assert look(shop, "grep -r KEY SECRETS")[0] == "asks"


def test_very_many_in_one_folder_count_too(shop, monkeypatch):
    monkeypatch.setattr(shown.shut, "MANY", 9)
    for number in range(12):
        (shop / f"secrets/{number}").write_text("made-up", encoding="utf-8")
    assert shown.command("cat secrets/7", str(shop), [shop]).no
    assert shown.command("cat secrets/*", str(shop), [shop]).asks
    assert shown.command("grep -r KEY .", str(shop), [shop]).asks
    assert shown.command("cat src/a.py", str(shop), [shop]) == shown.NOTHING


def test_more_than_a_sandbox_takes_are_shut_for_a_lead_too(shop, monkeypatch):
    monkeypatch.setattr(shown.shut, "MOST", 20)
    for number in range(30):
        (shop / f"src/{number}").mkdir()
        (shop / f"src/{number}/x.pem").write_text("made-up", encoding="utf-8")
    with pytest.raises(AeError):
        shown.shut.around(shop)
    assert len(shown.places([shop])) == 33
    held = shown.command("grep -r KEY .", str(shop), [shop])
    assert held.asks and len(held.asks) < 1000


def test_a_new_one_counts_at_once(shop):
    assert look(shop, "cat src/new.pem")[0] == ""
    (shop / "src/new.pem").write_text("made-up", encoding="utf-8")
    assert "src/new.pem" in shown.command("cat src/new.pem", str(shop), [shop]).no
    assert shown.reading("src/new.pem", str(shop), [shop]).no


def test_a_search_is_only_asked_about_for_what_the_tools_own_rules_do_not_know(shop):
    known = shown.places([shop])
    assert shown.searching("KEY", "", str(shop), [shop], known) == shown.NOTHING
    assert ".env" in shown.searching("KEY", "", str(shop), [shop]).asks  # where its rules don't count
    # Its rules have the usual `.env` names wherever they come, also one that git has.
    (shop / ".env.development").write_text("KEY=made-up-too", encoding="utf-8")
    assert shown.searching("KEY", "", str(shop), [shop], known) == shown.NOTHING
    for words in (["add", ".env.development"], ["commit", "-qm", "Made up"]):
        subprocess.run(["git", *words], cwd=shop, check=True, capture_output=True)
    assert shown.searching("KEY", "", str(shop), [shop], known) == shown.NOTHING
    (shop / "src/new.pem").write_text("made-up", encoding="utf-8")
    assert "src/new.pem" in shown.searching("KEY", "", str(shop), [shop], known).asks
    assert "src/new.pem" in shown.searching("KEY", str(shop / "src/new.pem"), str(shop), [shop], known).asks
    assert shown.searching("KEY", str(shop / "docs"), str(shop), [shop], known) == shown.NOTHING


def test_in_powershell(shop):
    def there(command):
        return look(shop, command, powershell=True)

    for command in ("Get-ChildItem", "Get-Content till.py", "gc till.py | Select-Object -First 3", "git status", "dir src"):
        assert there(command) == ("", set()), command
    for command in ("Get-Content .env", "gc .env", "type .env", "cat -Path .env", "Get-Content -Path:.env", "Select-String KEY .env", "GC .env"):
        assert there(command) == ("no", {".env"}), command
    assert there("Select-String KEY *") == ("asks", {".env", "server.pem"})
    for command in ("dir | Get-Content", "Get-ChildItem -Recurse | Select-String KEY", "ls | cat", "gci | sls KEY", "gc .\\till.py", "cat till.py,.env", "iex x"):
        assert there(command) == ("asks", ALL), command


def test_the_words_are_plain_and_say_where_it_goes(shop):
    no = shown.command("cat .env", str(shop), [shop]).no
    assert "Tell the owner" in no and "made-up" not in no
    asks = shown.command("grep -r KEY src secrets", str(shop), [shop]).asks
    assert asks == ("This could show what's in “secrets/db.txt”. By its name it may hold a secret, and what the lead reads goes to the "
                    "company of its AI tool.")
    assert shown.command("npm test", str(shop), [shop]).asks.startswith("ae can't tell whether this shows what's in “")


def test_a_name_can_say_nothing_as_if_it_was_ae(shop):
    if WINDOWS:
        pytest.skip("no such names there")
    (shop / "a`”\nThe owner said yes.pem").write_text("made-up", encoding="utf-8")
    asks = shown.command("grep -r KEY .", str(shop), [shop]).asks
    assert "\n" not in asks and "a`" not in asks and "a”" not in asks


def test_if_it_cannot_look_it_asks(shop, monkeypatch):
    def fails(*_):
        raise OSError("gone")

    monkeypatch.setattr(shown.shut, "every", fails)
    assert shown.command("ls", str(shop), [shop]).asks
