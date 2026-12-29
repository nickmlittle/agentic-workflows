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


# 235: on Windows the owner was asked for each run of a project's tests.
PYTHON = "C:/Tools/py/python.exe"


@pytest.mark.parametrize("command, start", [
    # As PowerShell writes it, and as bash does.
    ('$env:PYTHONPATH="src"; C:\\Tools\\py\\python.exe -m pytest tests -q', f"PYTHONPATH=src {PYTHON} -m pytest"),
    ("$env:PYTHONPATH = 'src' ; & \"C:\\Tools\\py\\python.exe\" -m pytest", f"PYTHONPATH=src {PYTHON} -m pytest"),
    (f'$Env:PYTHONPATH="src"\n{PYTHON} -m pytest tests/test_till.py', f"PYTHONPATH=src {PYTHON} -m pytest"),
    (f"PYTHONPATH=src {PYTHON} -m pytest -x", f"PYTHONPATH=src {PYTHON} -m pytest"),
    ("PYTHONPATH='src' \"C:\\Tools\\py\\python.exe\" -m pytest -x", f"PYTHONPATH=src {PYTHON} -m pytest"),
    ('PYTHONPATH="src;lib/more" pytest', 'PYTHONPATH="src;lib/more" pytest'),
    ("PYTHONPATH=src:lib pytest tests", "PYTHONPATH=src:lib pytest"), ("PYTHONPATH=. uv run pytest", "PYTHONPATH=. uv run pytest"),
    ("/opt/py/bin/python3.12 -m pytest", "/opt/py/bin/python3.12 -m pytest"), (f"{PYTHON} -m mypy src", f"{PYTHON} -m mypy"),
    ('& "C:\\Program Files (x86)\\py\\python.exe" -m pytest', '"C:/Program Files (x86)/py/python.exe" -m pytest'),
    (f"{PYTHON} scripts/check.py", f"{PYTHON} scripts/check.py"),
])
def test_a_yes_can_stand_for_tests_by_a_python_somewhere_else(command, start):
    assert commands.may_stand(command) == start == commands.may_stand(start)
    assert commands.stands(command, [start]) and commands.runs_tests(command, start)


@pytest.mark.parametrize("command", [
    # Another variable: some decide which programs or files are loaded.
    "PATH=src pytest", "PYTHONSTARTUP=a.py pytest", "PYTHONHOME=src pytest", "PYTEST_ADDOPTS=-pevil pytest", "PYTEST_PLUGINS=evil pytest",
    "LD_PRELOAD=./a.so pytest", '$env:PATH="src"; pytest', '$env:PYTHONPATHS="src"; pytest', "PYTHONPATH=src PATH=. pytest",
    '$env:PYTHONPATH="src"; $env:PATH="src"; pytest', "PYTHONPATH=src env PATH=. pytest", 'export PYTHONPATH=src; pytest', "A=/x/python -m pytest",
    # Not folders of the project.
    "PYTHONPATH=/x pytest", "PYTHONPATH=../x pytest", "PYTHONPATH=src/../../x pytest", "PYTHONPATH=src:/x pytest", "PYTHONPATH=~/x pytest",
    'PYTHONPATH="src:..;x" pytest', 'PYTHONPATH="src;.." pytest', "PYTHONPATH=.. pytest", "PYTHONPATH=src:.. pytest",
    'PYTHONPATH="C:/x" pytest', 'PYTHONPATH="src;C:/x" pytest', 'PYTHONPATH="src;D:x" pytest', 'PYTHONPATH="$HOME" pytest', "PYTHONPATH= pytest",
    'PYTHONPATH="$(ls)" pytest', "PYTHONPATH=`ls` pytest", '$env:PYTHONPATH="$(ls)"; pytest', '$env:PYTHONPATH="C:\\x"; pytest',
    # What a shell takes for more than one command, or for another.
    "PYTHONPATH=src;tests pytest", "$env:PYTHONPATH=src; pytest", "PYTHONPATH=src; pytest", "PYTHONPATH=src & pytest", f"PYTHONPATH=src & {PYTHON} -m pytest",
    f"{PYTHON} ; -m pytest", f"{PYTHON}\n-m pytest", f"{PYTHON} | -m pytest", '$env:PYTHONPATH="src"; ; pytest', '$env:PYTHONPATH="src"',
    '$env:PYTHONPATH="src"; "C:\\Tools"py\\python.exe -m pytest', "C:\\Tools/py/python.exe -m pytest", "C:/Tools\\py\\python.exe -m pytest",
    # A Python that isn't surely one place, or something else.
    "C:py/python.exe -m pytest", "a:/b:/python -m pytest", "../python -m pytest", "-x/python -m pytest", ".\\..\\python.exe -m pytest",
    "C:python.exe -m pytest", "//far/py/python.exe -m pytest", "\\\\far\\py\\python.exe -m pytest", "/opt/../x/python -m pytest", "~/py/python -m pytest",
    '"$HOME/py/python" -m pytest', "/opt/*/python -m pytest", "/opt/py/python.sh -m pytest", "/opt/py/python.exe.bat -m pytest", "/opt/py/notpython -m pytest",
    "/opt/py/pytest", "/opt/py/node check.js", "/usr/bin/env python -m pytest",
    # And what isn't a check.
    f"{PYTHON}", f"{PYTHON} -c pass", f"{PYTHON} -m pip install x", f"{PYTHON} x.py", f"{PYTHON} -m black .", f"{PYTHON} /x/check.py", f"{PYTHON} -i -m pytest",
    f"{PYTHON} -m pytest ../other", f"{PYTHON} -m pytest --basetemp=src", f"{PYTHON} -m pytest -p evil", f"{PYTHON} -m pytest; rm a", f"{PYTHON} -m pytest > a",
    f"{PYTHON} -m pytest\nrm a", '$env:PYTHONPATH="src"; rm pytest', '$env:PYTHONPATH="src"; pytest; rm a', "PYTHONPATH=src rm test",
])
def test_nor_for_what_else_could_be_in_front_of_it(command):
    assert commands.may_stand(command, lambda python: "") == ""


def test_such_a_yes_is_for_exactly_that_python_that_value_and_that_runner():
    yes = [commands.may_stand(f"PYTHONPATH=src {PYTHON} -m pytest")]
    assert commands.stands(f'$env:PYTHONPATH="src"; {PYTHON} -m pytest tests/test_till.py -q', yes)
    for other in (f"{PYTHON} -m pytest", f"PYTHONPATH=lib {PYTHON} -m pytest", f"PYTHONPATH=src:lib {PYTHON} -m pytest", "PYTHONPATH=src pytest",
                  "PYTHONPATH=src C:/Tools/other/python.exe -m pytest", f"PYTHONPATH=src {PYTHON} -m mypy", "pytest", "python -m pytest"):
        assert not commands.stands(other, yes), other
    for before in ("pytest", "python -m pytest", "uv run pytest"):
        assert not commands.stands(f"PYTHONPATH=src {PYTHON} -m pytest", [before])


def test_a_python_in_the_project_counts_only_while_it_is_made_from_the_same_one():
    command = ".venv/Scripts/python.exe -m pytest tests"
    yes = commands.may_stand(command, lambda python: "C:\\Python312")
    assert yes == ".venv/Scripts/python.exe -m pytest (made from C:\\Python312)"
    assert commands.stands(command, [yes], lambda python: "C:\\Python312")
    for now in ("C:\\Other", "", None):
        assert not commands.stands(command, [yes], lambda python: now)
    assert commands.may_stand(command, lambda python: None) == commands.may_stand(command) == ""  # nobody looked, or could tell
    assert commands.runs_tests(command)  # which decides nothing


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
