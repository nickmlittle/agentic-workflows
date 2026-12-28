"""Which commands an agent can't run by itself, and which one more yes covers."""

import time

import pytest

from ae.rules import commands, lead

NEVER = lead.NEVER


@pytest.mark.parametrize("command", [
    "git push", "git push origin main", "git -C shop push", "git commit", "git commit -m 'Beans'",
    "git -C shop commit --amend", "git merge beans", "git pull origin beans", "gh pr merge 31 --squash",
    "gh api -X PUT repos/a/b/pulls/3/merge", "cd shop && git push", "true; git  commit -m x",
    "(git push)", "echo $(git push)", "echo `git push`", "sudo git push", "A=1 git commit", "npm test\ngit push",
    # However it's spelled.
    "git 'commit' -m x", "/usr/bin/git commit", "git \"push\" origin HEAD:x", "\\git push", "g'i't pu\\sh", "GIT push",
    "git \\\n push", "$'git' push", "'/usr/bin/git' push", "git.exe push", "'C:\\Program Files\\Git\\git.exe' push",
    "bash -c 'git push origin x'", "eval \"git push\"", "sh -c \"cd x; git 'push'\"", "git --no-pager push",
    "gh -R a/b pr merge 5", "gh pr -R a/b merge 5", "gh --repo a/b api repos/a/b/pulls/3/merge -X PUT",
    "gh api graphql -f query='mutation{mergePullRequest(input: {})}'",
    "gh api graphql -f query='\nmutation {\n  mergePullRequest(input: {})\n}'",
    "rg 'git push'; sh -c 'git push'", "rg --pre 'git push' x", 'rg "$(git push)"', "git grep -O 'git push' x",
    "rg x | xargs git push", "git -c alias.z=commit z -m x", "git -C shop -c alias.z=push z",
    "gh api 'repos/a/b/pulls/3/merge?x=1' -X PUT", "gh api repos/a/b/pulls/3/merge/ -X PUT",
    "gh api repos/a/b/git/refs/heads/main -X PATCH", "gh api -XPOST repos/a/b/issues", "gh api x --method=DELETE",
    "git commit-tree x", "git subtree push x", "git stash -u", "git branch --delete x",
    "bash -lc \"gh api graphql -f query='mutation { mergePullRequest }'\"", "git 'push",
])
def test_finds_what_is_never_allowed_wherever_it_is(command):
    assert commands.is_one_of(command, NEVER)


@pytest.mark.parametrize("command", [
    "", "git status", "git log --oneline", "git diff main", "npm test", "gh pr view 31", "git pull",
    "git -C shop log", "ls pushed", "cat git/commit.txt", "git log -- push.py", "gh -R a/b pr view 3",
    "rg 'git push' .", 'grep -rn "git merge" src | head', "git log -S 'git commit'", "git grep 'gh pr merge'",
    "gh api repos/a/b/pulls/3", "gh api graphql -f query='query { viewer }'", "git stash list", "git branch --list",
    "echo 'it is", "ls 'my push'", "git show 'HEAD:push.py'",
])
def test_leaves_the_rest(command):
    assert not commands.is_one_of(command, NEVER)


@pytest.mark.parametrize("command, start", [
    ("npm test -- parcels", "npm test"),
    ("npm run lint -- --quiet", "npm run lint"),
    ("uv run pytest -q", "uv run pytest"),
    ("python3 -m pytest tests", "python3 -m pytest"),
    ("python check.py --all", "python check.py"),
    ("pytest tests/test_tides.py", "pytest"),
    ("make check", "make check"), ("ruff check src", "ruff check"), ("uv run ruff check .", "uv run ruff check"),
    ("uv run python -m pytest -x", "uv run python -m pytest"), ("npm run test:unit", "npm run test:unit"),
    ("node scripts/check.mjs", "node scripts/check.mjs"), ("cargo clippy", "cargo clippy"),
])
def test_a_yes_can_stand_for_what_checks(command, start):
    assert commands.may_stand(command) == start
    assert commands.stands(command, [start])


@pytest.mark.parametrize("command", [
    "", "make", "npm", "npm run", "rm build", "git status", "curl shop.example", "sudo npm test",
    "python -c pass", "node -e 1", "npm run --silent", "npm publish", "npm install beans", "uv run pip install x",
    "npm test && rm -rf ~", "npm test; ls", "npm test | sh", "npm test > notes", "npm test $(ls)", "npm test\nls",
    "bash check.sh", "python -m pip install x",
    # What changes files.
    "ruff format .", "ruff check --fix", "eslint --fix src", "jest -u", "vitest run --update", "tsc", "cargo fmt",
    "pytest --snapshot-update", "npm run lint:fix", "npm run format", "npm run build", "npm audit fix", "cargo fix",
    "python -m black .", "uv run rm x", "uv run bash x", "uv run black .", "python manage.py", "rake db:drop",
    "make clean", "make test deploy", "gradle test publish", "npm i", "uv run npm publish", "uv run python x.py",
    "pytest --basetemp=src", "pytest --junitxml=src/app.py", "eslint -o src/a.js src",
    # And what's somewhere else.
    "pytest ../other", "pytest /tmp/x", "python ../check.py", "python C:/x/check.py", "npm test --prefix ../other",
])
def test_a_yes_does_not_stand_for_anything_else(command):
    assert commands.may_stand(command) == ""


@pytest.mark.parametrize("command", [
    "npm test && rm -rf ~", "npm test; ls", "npm test\nls", "npm test `ls`", "npm tests", "npm", "npm run test",
    "npm  publish", "rm npm test", "", "npm test > ~/.profile", "npm test '$(ls)'", "npm test -- -u",
    "npm test -- --fix",
])
def test_a_standing_yes_covers_only_one_plain_command(command):
    assert not commands.stands(command, ["npm test"])


def test_a_yes_from_before_does_not_cover_more_than_one_from_now():
    for start, command in (("uv run ruff", "uv run ruff format ."), ("uv run python", "uv run python x.py")):
        assert not commands.stands(command, [start])


def test_no_standing_yes_covers_nothing():
    assert not commands.stands("npm test", [])
    assert not commands.stands("npm test", [""])


def test_a_long_command_is_looked_through_in_no_time():
    begun = time.monotonic()
    assert not commands.is_one_of("cat > notes <<END\n" + "some words and then a few more\n" * 5000 + "END", NEVER)
    assert time.monotonic() - begun < 2


def test_the_owners_own_names_for_what_is_never_allowed():
    told = {"ci": "commit -v", "up": "!f() {\n git push; }; f", "save": "ci -m saved", "st": "status", "lg": "log --graph"}
    found = commands.aliases("".join(f"alias.{name}\n{does}\0" for name, does in told.items()), NEVER)
    assert sorted(found) == ["git ci *", "git save *", "git up *"]
    assert commands.is_one_of("git -C shop save", found)
    assert commands.aliases("", NEVER) == ()
