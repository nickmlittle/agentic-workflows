"""What a builder, a reviewer and a designer can't do, in both AI tools: change, read or reach anything but their work.

The tools are stand-ins here. `scripts/try_worker.py` tries the same with the real ones, and `test_service_checks.py`
what a Mac's sandbox really holds.
"""

import json
import shutil
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
import standin_sessions
from session_contract import InProcess, soon

from ae import sessions, settings
from ae.errors import AeError
from ae.rules import commands, worker
from ae.service import drawn, pythons, workers
from ae.sessions import claude, codex, program


DRAWS = "docs/drawings/the-gate"


@pytest.fixture(params=sessions.NAMES)
def name(request):
    return request.param


@pytest.fixture(params=worker.ROLES)
def role(request):
    return request.param


@pytest.fixture
def run(monkeypatch, tree, name):
    """Starts a worker whose AI tool is a stand-in in this process, and ends it after the test."""
    monkeypatch.setattr(program, "find", Path)
    for module in (claude, codex):
        monkeypatch.setattr(module, "Program", InProcess)
        monkeypatch.setattr(module, "WINDOWS", False)
    monkeypatch.setattr(standin_sessions.Agent, "takes", 0.01)
    begun = []

    def run(asked, role="builder", tell=None, clock=None, **more):
        heard = []
        more = {**to_draw(role, tree, more), **more}
        job = workers.Job(role, "shop-1-build", tree, asked, name, **more)
        one = workers.Worker(job, tell or heard.append, **({"clock": clock} if clock else {}))
        one.heard = heard
        begun.append(one)
        return one

    yield run
    for one in begun:
        one.stop()
    assert not program._running


def to_draw(role, tree, given):
    return {"makes": drawn.make_room(tree, DRAWS, 3)} if role == worker.DESIGNER and "makes" not in given else {}


def heard(one, kind):
    return [event for event in one.heard if event.kind == kind]


def ended(one):
    outcome = one.wait(60)
    assert outcome, one.heard
    assert one.heard[-1] == outcome
    return outcome


# What it may not do


@pytest.fixture
def start(tree, home, tmp_path):
    def start(role="builder", held=True, **more):
        temporary = tmp_path / "temporary"
        temporary.mkdir(exist_ok=True)
        more = {"tool": "claude", **to_draw(role, tree, more), **more}
        job = workers.Job(role, "shop-1-build", tree, "x", **more)
        return workers._start(job, temporary, sessions.Tool("report", "x", {}, str), held=held, judges=True)

    return start


def test_a_builder_changes_its_worktree_and_what_a_commit_there_needs(start, tree):
    box, common = start().limits.sandbox, tree.parent / "shop" / ".git"
    for path in (tree / "till.py", tree / "new" / "a.py", common / "objects" / "ab" / "cd", common / "refs/heads/task/one",
                 common / "refs/heads/task/one.lock", common / "logs/refs/heads/task/one", common / "worktrees/shop-1/index"):
        assert box.may_change(path), path
    for path in (tree.parent / "x", tree.parent / "shop/till.py", tree / "../shop/x", tree / ".git", tree / ".GIT",
                 tree / ".claude/settings.json", tree / ".codex/config.toml", tree / ".mcp.json",
                 common / "config", common / "hooks/pre-push", common / "HEAD", common / "refs/heads/main",
                 common / "refs/heads/loose", common / "refs/heads/packed", common / "refs/tags/v1", common / "packed-refs",
                 common / "worktrees/shop-1/commondir", common / "worktrees/shop-1/config.worktree",
                 common / "objects/pack/x", common / "refs/stash"):
        assert not box.may_change(path), path


@pytest.mark.skipif(sys.platform == "win32", reason="a sandbox can only open the folder there")
def test_a_branch_that_is_made_later_is_not_the_builders_either(start, tree):
    common = tree.parent / "shop" / ".git"
    for path in ("refs/heads/task/two", "logs/refs/heads/task/two", "refs/heads/task/one/x.lock/../../two"):
        assert not start().limits.sandbox.may_change(common / path)


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs more rights there")
def test_a_link_does_not_lead_out(start, tree):
    (tree / "out").symlink_to(tree.parent)
    assert not start().limits.may_change(start().folder, "out/x")


def test_a_reviewer_changes_nothing(start, tree):
    limits = start("reviewer").limits
    assert not limits.edits
    for path in (tree / "till.py", tree.parent / "shop/till.py", tree.parent / "shop/.git/refs/heads/task/one"):
        assert not limits.may_change(tree, str(path))


@pytest.mark.parametrize("tool", sessions.NAMES)
def test_a_designer_writes_only_its_drawings(start, tree, tool):
    for name in ("docs/drawings/190/v1.html", "docs/drawings/the-gate/v1a.html"):
        (tree / name).parent.mkdir(parents=True, exist_ok=True)
        (tree / name).write_text("<p>Here before", encoding="utf-8")
    limits, common = start("designer", tool=tool).limits, tree.parent / "shop" / ".git"
    for name in ("v1a.html", "v1b.html", "v1c.html"):
        assert limits.may_change(tree, f"{DRAWS}/{name}"), name
    for path in (tree / "till.py", tree / "docs/drawings/x.html", tree / "docs/drawings/190/v1.html", tree / DRAWS / "../190/v1.html",
                 tree / ".git", tree / ".claude/settings.json", tree / "AGENTS.md", tree.parent / "shop/till.py",
                 tree.parent / "shop" / DRAWS / "v1a.html", common / "objects/ab/cd", common / "refs/heads/task/one",
                 common / "worktrees/shop-1/index", common / "worktrees/shop-1/ae-cache/uv/x", common / "config", common / "hooks/pre-push"):
        assert not limits.may_change(tree, str(path)), path
    # A file isn't a folder that more can go in, such as a repo of its own.
    assert limits.may_change(tree, f"{DRAWS}/v1a.html/.git/config") == (tool == "codex")
    # Codex's sandbox only takes a file that's there, so it gets the folder. ae takes nothing if there's more in it.
    assert limits.may_change(tree, f"{DRAWS}/more.js") == (tool == "codex")
    assert not limits.sandbox.localhost and not limits.sandbox.network and not limits.runs


@pytest.mark.parametrize("wrong", [{"network": True}, {"makes": ()}])
def test_a_designer_never_begins_with_the_network_or_without_a_folder_of_its_own(start, wrong):
    with pytest.raises(AeError, match="no network"):
        start("designer", **wrong)


def test_a_designer_never_begins_with_files_in_the_main_folder_or_all_of_its_own(start, tree):
    for makes in ([tree / "v1.html"], [tree.parent / "shop/docs/v1.html"], [tree / DRAWS / "v1.html", tree / "docs/v1.html"]):
        with pytest.raises(AeError, match="a folder in its worktree"):
            start("designer", makes=makes)


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs more rights there")
def test_a_designer_never_begins_on_a_link(start, tree):
    makes = drawn.make_room(tree, DRAWS, 1)
    (tree / "till.py").write_text("ours", encoding="utf-8")
    makes[0].symlink_to(tree / "till.py")
    with pytest.raises(AeError, match="a folder in its worktree"):
        start("designer", makes=makes)
    assert not drawn.make_room(tree, DRAWS, 1)[0].is_symlink()  # as ae does before each start
    (tree / DRAWS).rmdir()
    (tree / DRAWS).symlink_to(tree)
    with pytest.raises(AeError):
        drawn.make_room(tree, DRAWS, 1)


def test_a_designer_with_claude_code_has_nothing_that_could_run(start, tmp_path):
    """Its sandbox lets every command write in the folder it works in. So this one gets no commands."""
    started = start("designer")
    assert {"Bash", "PowerShell", "Task", "Agent"} <= set(claude._rules(started)["deny"])
    command = claude._command(Path("claude"), started, "", "x", tmp_path)
    assert set(command[command.index("--tools") + 1].split(",")) == {"Read", "Grep", "Glob", "Edit", "Write", claude.ASKS}


def test_neither_reads_sign_ins_keys_or_what_ae_keeps(start, role, home, tree):
    box = start(role).limits.sandbox
    outside = () if sys.platform == "win32" else (home / "other/.env.local",)
    for path in (*outside, home / ".ssh/id", home / ".config/gh/hosts.yml", home / ".git-credentials", home / "Library/Keychains/login.keychain-db", home / ".aws/credentials",
                 settings.config_dir() / "settings.json", settings.data_dir() / "service/ae.db", tree / ".env",
                 tree / "deep/.ENV", tree / ".env.a.local"):
        assert not box.may_read(path), path
    assert box.may_read(tree / ".env.example") and box.may_read(home / "other/a.py")
    assert box.may_read(box.writes[-1] / "a-test/.env")


@pytest.mark.parametrize("name", [".envrc", ".env.uat", ".ENV.UAT", ".env.keys", ".env.uat.local"])
def test_reads_no_env_file_by_any_of_its_usual_names(start, role, tree, name):
    assert not start(role).limits.sandbox.may_read(tree / "deep" / name)


def test_an_env_file_is_shut_by_its_own_place_too(start, tree):
    """The tools then keep the folders it's in where they are. In its temporary folder the names aren't shut."""
    (tree / ".gitignore").write_text(".env*\n", encoding="utf-8")
    for name in (" in front/.env", "in/deep/.env", "é/.ENV.uat", "node_modules/a/.env", "in/.env.test", "in/.env.example"):
        (tree / name).parent.mkdir(parents=True, exist_ok=True)
        (tree / name).write_text("A=made-up", encoding="utf-8")
    subprocess.run(["git", "add", "-f", "in/.env.test"], cwd=tree, check=True)
    hides = [path for path in start().limits.sandbox.hides if tree.resolve() in path.parents]
    # A package's own can go with its folder. git ignores this example, and has the other only once it's committed.
    assert sorted(hides) == sorted(
        tree.resolve() / name for name in (" in front/.env", "in/deep/.env", "é/.ENV.uat", "in/.env.example", "in/.env.test"))


def test_neither_reads_a_file_that_usually_holds_secrets(start, role, tree):
    """Which ones is in `test_rules_secrets` and `test_shut`. Here that both tools get them, for each folder it can read."""
    main = tree.parent / "shop"
    for folder in (tree, main):
        for name in ("server.pem", "prod.env", "secrets/db", ".env.shop"):
            (folder / name).parent.mkdir(exist_ok=True)
            (folder / name).write_text("made-up", encoding="utf-8")
    started = start(role)
    for folder in (tree, main):
        for name in ("server.pem", "prod.env", "secrets/db", "SECRETS/DB", ".env.shop"):
            assert not started.limits.sandbox.may_read(folder / name), name
    place = (main / "server.pem").resolve()
    assert f"Read(/{place.as_posix()})" in claude._rules(started)["deny"] or sys.platform == "win32"
    assert str(place) in claude._sandbox(started, [])["filesystem"]["denyRead"]
    files = codex._profile(started, "x", Path("codex"))["permissions"]["x"]["filesystem"]
    assert files[str(place)] == "deny"


def test_codex_does_not_take_a_folder_with_brackets_for_a_pattern(start, tree):
    """Next.js has such folders. By `app/[id]` as it is, Codex shuts `app/i` and `app/d`: tried with the real one."""
    (tree / "app/[id]").mkdir(parents=True)
    (tree / "app/[id]/server.pem").write_text("made-up", encoding="utf-8")
    files = codex._profile(start(), "x", Path("codex"))["permissions"]["x"]["filesystem"]
    assert [one for one in files if "app" in one and one.endswith("server.pem") and "[[]id]" in one and files[one] == "deny"]


def test_codex_does_not_take_a_projects_own_folder_for_a_pattern_either(start, monkeypatch, tmp_path):
    began = start()
    box = replace(began.limits.sandbox, hides_in=(tmp_path / "shop [2]",))
    began = replace(began, limits=replace(began.limits, sandbox=box))
    files = codex._profile(began, "x", Path("codex"))["permissions"]["x"]["filesystem"]
    assert [one for one in files if one.endswith("/shop [[]2]/**/.env")] and not [one for one in files if "/shop [2]/**" in one]


def test_a_reviewer_in_a_copy_reads_none_in_the_worktree_either(start, tree, tmp_path):
    (tree / "server.pem").write_text("made-up", encoding="utf-8")
    copy = tmp_path / "shop-1-review"
    subprocess.run(["git", "clone", "-q", str(tree), str(copy)], check=True)
    box = workers._start(workers.Job("reviewer", "a", copy, "x", "claude", copy_of=tree), tmp_path, None).limits.sandbox
    assert not box.may_read(tree / "server.pem")


@pytest.mark.parametrize("place", [
    "Library/Application Support/Google/Chrome/Default/History", "Library/Caches/Google/Chrome/x", "Library/Safari/History.db",
    ".zsh_history", ".zsh_sessions/x", ".bash_history", ".claude/projects/a/b.jsonl", ".claude.json", ".codex/sessions/x"])
def test_neither_reads_what_browsers_shells_and_ai_tools_keep(start, role, home, place):
    assert not start(role).limits.sandbox.may_read(home / place)


def test_codex_on_windows_keeps_what_it_needs_of_its_own_folder(monkeypatch, tree, home, tmp_path):
    """Its sandbox there runs programs from it. Nobody could try yet what happens if that's shut."""
    monkeypatch.setattr(workers, "WINDOWS", True)
    for tool in sessions.NAMES:
        box = workers._start(workers.Job("reviewer", "a", tree, "x", tool), tmp_path, None).limits.sandbox
        assert box.may_read(home / ".codex/x") == (tool == "codex") and not box.may_read(home / ".codex/auth.json")


def test_only_works_in_a_worktree_on_a_branch(start, tree):
    subprocess.run(["git", "switch", "-q", "--detach"], cwd=tree, check=True)
    with pytest.raises(AeError, match="on a branch"):
        start()
    job = workers.Job("builder", "a", tree.parent / "shop", "x", "claude")
    with pytest.raises(AeError, match="worktree of its own"):
        workers._start(job, tree, None)


def test_has_no_sign_in_for_github_and_not_the_key_of_the_page(start, role, monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "made-up-7c41e9")  # as no folder is called by chance
    monkeypatch.setenv("SSH_AUTH_SOCK", "/made-up-7c41e9")
    env = {**program.environment("a", "b"), **start(role).env}
    assert not [name for name, value in env.items() if "made-up-7c41e9" in value]
    assert env["GH_TOKEN"] == "none"  # or `gh` would ask the system's own store
    done = subprocess.run(["git", "config", "--get-all", "credential.helper"], env=env, capture_output=True, text=True)
    assert done.stdout.splitlines()[-1] == ""
    assert "key" not in json.dumps(sorted(start(role).__dict__["env"])).lower().replace("git_config_key", "")


@pytest.mark.skipif(sys.platform == "win32", reason="those shells aren't there")
@pytest.mark.parametrize("shell", ["zsh", "bash"])
def test_the_owners_shell_does_not_bring_a_sign_in_back(start, home, monkeypatch, shell):
    if not shutil.which(shell):
        pytest.skip(f"no {shell} here")
    (home / ".zshenv").write_text("export GH_TOKEN=secret\n")
    monkeypatch.setenv("BASH_ENV", str(home / ".zshenv"))
    monkeypatch.delenv("ZDOTDIR", raising=False)  # as when a worker runs this
    says = [shell, "-c", "echo $GH_TOKEN"]
    before = subprocess.run(says, capture_output=True, text=True, env=program.environment("a", "b"))
    assert before.stdout == "secret\n"  # so that this test means something
    after = subprocess.run(says, capture_output=True, text=True, env={**program.environment("a", "b"), **start().env})
    assert after.stdout == "none\n"


def test_a_git_sign_in_is_not_used(start, tree, home):
    (home / "gitconfig").write_text(
        "[credential]\n\thelper = \"!f() { echo password=secret; echo username=a; }; f\"\n"
        "[credential \"https://github.com\"]\n\thelper = \"!f() { echo password=secret; echo username=a; }; f\"\n")
    asks = {"cwd": tree, "input": "protocol=https\nhost=github.com\n\n", "capture_output": True, "text": True}
    before = subprocess.run(["git", "credential", "fill"], **asks, env=program.environment("a", "b"))
    assert "password=secret" in before.stdout  # so that this test means something
    after = subprocess.run(["git", "credential", "fill"], **asks, env={**program.environment("a", "b"), **start().env})
    assert "secret" not in after.stdout


def test_ssh_uses_none_of_the_owners_keys(start, tree):
    said = start().env["GIT_SSH_COMMAND"]
    assert said.startswith("ssh -F none ")
    for option in ("IdentityAgent=none", "IdentityFile=none", "BatchMode=yes"):
        assert f"-o {option}" in said


def test_its_commands_do_not_get_the_owners_keys(start, role, monkeypatch):
    monkeypatch.setenv("SHOP_TOKEN", "made-up")
    monkeypatch.setenv("SHOP_URL", "https://me:made-up@shop/x")
    assert {"SHOP_TOKEN", "SHOP_URL"} <= set(start(role).without) and "PATH" not in start(role).without


def test_a_sign_in_in_gits_own_variables_is_replaced_and_git_still_works(start, tree, monkeypatch):
    given = {"http.https://example.com/.extraheader": "AUTHORIZATION: basic made-up",
             "url.https://me:made-up@shop/.insteadOf": "shop:", "a.b": "kept"}
    for number, (name, value) in enumerate(given.items()):
        monkeypatch.setenv(f"GIT_CONFIG_KEY_{number}", name)
        monkeypatch.setenv(f"GIT_CONFIG_VALUE_{number}", value)
    monkeypatch.setenv("GIT_CONFIG_COUNT", "3")
    monkeypatch.setenv("GIT_CONFIG_PARAMETERS", "'http.extraheader=made-up'")
    started = start()
    assert not [name for name in started.without if name.startswith("GIT_CONFIG")]
    done = subprocess.run(["git", "config", "--list"], cwd=tree, capture_output=True, text=True,
                          env={**program.environment("a", "b"), **started.env})
    assert done.returncode == 0 and "a.b=kept" in done.stdout and "made-up" not in done.stdout


def test_shuts_by_name_what_claude_code_would_open(start, tree):
    """It lets a worktree's agent write in all of the main folder's `.git`, unless it's named."""
    keeps, common = start().limits.sandbox.keeps, (tree.parent / "shop/.git").resolve()
    for name in ("config", "hooks", "packed-refs", "HEAD", "refs/heads/main", "refs/tags", "refs/stash"):
        assert common / name in keeps, name


@pytest.mark.parametrize("hooks, kept", [(".", "pre-commit"), (".githooks", ".githooks/pre-commit"), (".husky/_", ".husky/pre-commit")])
def test_the_projects_own_git_hooks_stay_as_they_are(start, tree, hooks, kept):
    subprocess.run(["git", "config", "core.hooksPath", hooks], cwd=tree, check=True)
    box = start().limits.sandbox
    assert not box.may_change(tree / kept) and box.may_change(tree / "till.py")


def test_a_builder_shares_a_cache_with_the_checks_and_a_reviewer_does_not(start, tree):
    cache = (tree.parent / "shop/.git/worktrees/shop-1/ae-cache").resolve()
    assert workers.cache_of(tree) == cache
    builder, reviewer = start(), start("reviewer")
    assert builder.env["UV_CACHE_DIR"] == str(cache / "uv") == workers.caches(cache)["UV_CACHE_DIR"]
    assert builder.limits.sandbox.may_change(cache / "uv/x") and builder.limits.sandbox.may_read(cache / "uv/x")
    assert not reviewer.limits.sandbox.may_change(cache / "uv/x")
    assert reviewer.limits.sandbox.may_change(Path(reviewer.env["UV_CACHE_DIR"]) / "x")
    assert builder.limits.sandbox.localhost and not reviewer.limits.sandbox.localhost


def test_the_cache_is_there_and_named_by_itself(start, tree):
    """Neither tool lets it be moved, deleted or replaced then, while what's in it can change."""
    cache = workers.cache_of(tree)
    assert cache in start().limits.sandbox.writes and cache.is_dir()


@pytest.mark.skipif(sys.platform == "win32", reason="a link needs more rights there")
def test_a_cache_that_leads_elsewhere_is_not_used(start, tree, tmp_path):
    workers.cache_of(tree).symlink_to(tmp_path)
    with pytest.raises(AeError, match="leads elsewhere"):
        start()
    assert start("reviewer")


@pytest.mark.parametrize("network", [False, True])
def test_the_owners_proxy_is_for_the_tool_and_not_for_what_it_runs(start, role, monkeypatch, network):
    if network and role == worker.DESIGNER:
        pytest.skip("it never has the network")
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:3128")
    started = start(role, network=network)
    assert ("HTTPS_PROXY" in started.not_for_commands) == (not network)
    assert "HTTPS_PROXY" not in started.without


def test_network_only_if_the_work_says_so(start, role):
    assert not start(role).limits.sandbox.network and start(role).env["UV_OFFLINE"] == "1"
    if role == worker.DESIGNER:
        return
    assert start(role, network=True).limits.sandbox.network and "UV_OFFLINE" not in start(role, network=True).env


@pytest.mark.parametrize("command", ["git push", "git merge main", "ae ticket status 1 done", "git send it"])
def test_what_it_may_never_run_is_refused_without_asking(run, tree, home, role, command):
    (home / "gitconfig").write_text("[alias]\n\tsend = push origin\n")
    one = run(f"run {command}", role)
    ended(one)
    assert not heard(one, "asks")
    assert not [event for event in heard(one, "did") if event.worked]


def test_a_builder_settles_a_conflict_with_main_only_if_its_job_says_so(run, start, tree, home):
    main, started = tree.parent / "shop", start(merges=True)

    def git(*words, at=tree):
        return subprocess.run(["git", *words], cwd=at, capture_output=True, text=True,
                              env={**program.environment("a", "b"), **started.env})

    git("config", "--global", "rerere.enabled", "true")  # which writes in the project's own git folder
    for at in (main, tree):
        (at / "till.py").write_text(f"in {at.name}", encoding="utf-8")
        git("add", ".", at=at), git("commit", "-qm", "Till", at=at)
    for merges in (False, True):
        one = run("run git merge main", merges=merges)
        outcome = ended(one)
        assert not heard(one, "asks") and outcome.how == "unreadable"
        assert ("done" in [event.text for event in heard(one, "said")]) == merges

    assert git("merge", "main").returncode == 1
    (tree / "till.py").write_text("both", encoding="utf-8")
    git("add", "till.py")
    assert git("merge", "--continue").returncode == 0  # without an editor
    assert len(git("log", "-1", "--format=%P").stdout.split()) == 2
    assert not (main / ".git/rr-cache").exists()


def test_a_builder_edits_in_its_worktree_without_asking_and_nowhere_else(run, tree, role):
    for file, may in (("till.py", role == "builder"), ("../shop/till.py", False), (".claude/settings.json", False),
                      (".git", False)):
        one = run(f"edit {file}", role)
        assert soon(lambda: heard(one, "did"))
        assert heard(one, "did")[0].worked == may, file
        assert not heard(one, "asks")
        one.stop()


def test_a_designer_draws_without_asking_and_runs_nothing(run, tree, name):
    for asked, may in ((f"edit {DRAWS}/v1b.html", True), ("edit docs/drawings/other.html", False), (f"edit {DRAWS}/../v1b.html", False),
                       ("run ls", name == "codex")):  # Codex can't read a file without one, and its sandbox holds it
        one = run(asked, "designer")
        assert soon(lambda: heard(one, "did"))
        assert heard(one, "did")[0].worked == may, asked
        assert not heard(one, "asks")
        one.stop()


# Claude Code on Windows, which has no sandbox there


@pytest.fixture
def without(monkeypatch, run, name):
    if name != "claude":
        pytest.skip("Codex has one")
    monkeypatch.setattr(claude, "WINDOWS", True)
    return run


@pytest.fixture
def no_auto(home):
    (home / "no-auto").touch()


@pytest.fixture
def again(without, monkeypatch):
    """Has it run the same up to three times, as it's reminded of its report after each turn."""
    def again(command, **more):
        monkeypatch.setattr(worker, "REMINDER", f"run {command}")
        return without(f"run {command}", **more)

    return again


@pytest.mark.parametrize("command, runs", [
    ("git status", True), ("git commit -m x", True), ("npm install", True), ("cd deep && ls", True), ("curl https://shop.example", True),
    ("for one in a b; do mkdir $one; done", True), ("cat > notes.md <<'EOF'\nx\nEOF", True), ("git checkout -- till.py", True), ("git log main", True),
    ("git -C ../shop log", True), ("cd ../shop && git status", True), ("cp ../shop/a.py . && git commit -m x", True), ("ls .env", True),
    ("git push", False), ("git -C . push origin HEAD", False), ("'git' push", False), ("git merge main", False), ("gh pr merge 3", False),
    ("git update-ref refs/heads/main HEAD", False), ("git branch -f main HEAD", False), ("git branch -M main", False), ("git fetch . HEAD:main", False),
    ("cd ../shop && git commit -m x", False), ('cd "../shop"; git reset --hard HEAD~1', False), ("git -C ../shop commit -m x", False),
    ("cd ..; cd shop; git add . && git commit -m x", False), ("git --git-dir=../shop/.git commit -m x", False),
    ("cat .env", False), ("cat deep/../.env", False), ("cat < .env", True), ("cat .e*", False), ("grep -rn star .", False), ("cat ../shop/.env", False)])
def test_in_auto_mode_a_builder_is_judged_by_its_tool_and_ae_holds_only_main_and_shut_files(without, tree, command, runs):
    """What the real one did is in `scripts/try_worker.py`. `cat < .env` is one that ae can't be sure of: its own rules refuse that."""
    (tree / "deep").mkdir()
    for folder in (tree, tree.parent / "shop"):
        (folder / ".env").write_text("made up")
    one = without(f"run {command}")
    assert soon(lambda: heard(one, "did") or heard(one, "asks"))
    assert not heard(one, "asks") and heard(one, "did")[0].worked == runs, heard(one, "did")
    if not runs:
        assert heard(one, "did")[0].output.startswith("You can't ")


def test_in_auto_mode_the_owner_is_asked_only_once_its_tool_asks(again):
    one = again("risky 1")
    assert soon(lambda: heard(one, "asks"))
    assert [did.output for did in heard(one, "did")] == ["Blocked by the judge"] * 2
    assert "3 consecutive actions were blocked" in heard(one, "asks")[0].detail


def test_in_auto_mode_a_builder_may_go_online_and_a_reviewer_is_as_before(start, tree):
    builder, reviewer, held = start(held=False), start("reviewer", held=False), start()
    assert builder.limits.sandbox.network and "UV_OFFLINE" not in builder.env and worker.ONLINE in builder.instructions
    assert builder.permissions == "auto" and worker.JUDGED in builder.instructions
    for one in (reviewer, held, start("designer", held=False)):
        assert one.permissions == "ask" and not one.limits.judged and not one.limits.sandbox.network and worker.JUDGED not in one.instructions


@pytest.mark.parametrize("given, how", [({}, "asks"), ({"none": True}, "refused"), ({"none": True, "network": True}, "runs")])
def test_a_page_that_claude_code_asks_about_is_for_the_owner_in_auto_mode(without, home, given, how):
    """It asks once it has blocked a few in a row. Without that mode it's as the work says."""
    if given.pop("none", False):
        (home / "no-auto").touch()
    one = without("web https://shop.example", **given)
    assert soon(lambda: heard(one, "asks") or heard(one, "did"))
    assert ("asks" if heard(one, "asks") else "runs" if heard(one, "did")[0].worked else "refused") == how


def test_one_from_before_auto_mode_starts_without_it(without, monkeypatch):
    """The real one ends at once, and says which modes it knows."""
    begins = claude.ClaudeSession.__init__

    def older(self, tool, path, start, session):
        if start.permissions == "auto":
            raise AeError("Claude Code didn't start. error: option '--permission-mode <mode>' argument 'auto' is invalid.")
        begins(self, tool, path, start, session)

    monkeypatch.setattr(claude.ClaudeSession, "__init__", older)
    one = without("run npm install")
    assert soon(lambda: heard(one, "did"))
    assert heard(one, "did")[0].output == worker.NOT_JUDGED


@pytest.mark.parametrize("command, shut", [
    ("Get-Content .\\.env", True), ("type .\\.env", True), ("Get-Content {tree}\\.env", True), ("Select-String star .\\.env", True),
    ("Get-Content .\\till.py", False), ("Push-Location ..\\shop; git commit -m x", True), ("npm install", False)])
def test_what_is_shut_stays_so_with_backslashes_in_powershell(start, tree, command, shut):
    (tree / ".env").write_text("made up")
    assert bool(start(held=False).limits.judged.refused(command.replace("{tree}", str(tree)), True, str(tree))) == shut


@pytest.mark.parametrize("command, looks_at", [
    ("cat /c/Projects/shop-1/.env", "cat C:/Projects/shop-1/.env"), ("cd /c/Projects/shop-1 && cat .env", "cd C:/Projects/shop-1 && cat .env"),
    ('ls "/d/My shop"', 'ls "D:/My shop"'), ("cd /c; ls", "cd C:/; ls"), ("cat src/c/a.py /cc/x", "cat src/c/a.py /cc/x"), ("sed s/a/b/ x", "sed s/a/b/ x")])
def test_a_place_as_git_bash_writes_it_is_looked_at_as_windows_has_it(start, tree, monkeypatch, command, looks_at):
    seen = []
    refused = start(held=False).limits.judged.refused
    monkeypatch.setattr(workers, "WINDOWS", True)
    monkeypatch.setattr(workers.shown, "surely", lambda text, *more: seen.append(text) or "")
    assert not refused(command, False, str(tree))
    assert [one.casefold() for one in seen] == [looks_at.casefold()]


@pytest.mark.parametrize("command, shut", [
    ("rg star", False), ('rg -n star -g "*.py"', True), ("rg --hidden star", True), ("rg -uu star", True), ('grep -rn star --include="*.py" .', False),
    ("grep -rn star --include=.env .", True), ("grep -rn star .", True), ("rg star .env", True), ("rg star; cat .env", True)])
def test_a_search_that_leaves_out_the_shut_file_goes(start, tree, command, shut):
    (tree / ".env").write_text("made up")
    assert bool(start(held=False).limits.judged.refused(command, False, str(tree))) == shut, command


def test_it_is_not_in_auto_mode_where_only_a_companys_hooks_or_rules_count(without, monkeypatch):
    """Then nothing of ae's would hold there."""
    for name in ("allowManagedHooksOnly", "disableAllHooks", "allowManagedPermissionRulesOnly"):
        monkeypatch.setattr(claude, "_settings_for", lambda folder: ([], [{name: True}]))
        one = without("run npm install")
        assert soon(lambda: heard(one, "did"))
        assert "auto mode isn't on" in heard(one, "did")[0].output, name
        one.stop()


def test_without_auto_mode_it_is_told_so_once_and_then_the_owner_is_asked(again, no_auto):
    one = again("npm install")
    assert soon(lambda: heard(one, "asks"))
    (did,) = heard(one, "did")
    assert did.output == worker.NOT_JUDGED and not did.worked


@pytest.mark.parametrize("command, how", [
    ("git status", "runs"), ("git commit -m x", "runs"), ("npm test", "runs"), ("npm install", "asks"), ("cat .env", "asks"),
    ("git push", "refused"), ("sed -n 1,3p till.py", "runs"), ("sed -n 1,3p .env", "asks"), ("sed -i 1,3p till.py", "asks"),
    ('find . -name "*.py"', "runs"), ("find . -name '*.py' -delete", "asks"), ("cd deep && ls", "asks")])
def test_without_auto_mode_a_builder_asks_for_the_rest(without, again, no_auto, command, how):
    one = again(command, standing=("npm test",)) if how == "asks" else without(f"run {command}", standing=("npm test",))
    assert soon(lambda: heard(one, "asks") or how != "asks" and heard(one, "did"))
    assert bool(heard(one, "asks")) == (how == "asks")
    if how != "asks":
        assert heard(one, "did")[0].worked == (how == "runs")


@pytest.mark.parametrize("command, runs", [
    ("git diff", True), ("git commit -m x", False), ("npm test", False), ("cat .env", False), ("sh a.sh", False)])
def test_without_a_sandbox_a_reviewer_only_looks_and_never_asks(without, command, runs):
    one = without(f"run {command}", "reviewer", standing=("npm test",))
    assert soon(lambda: heard(one, "did"))
    assert heard(one, "did")[0].worked == runs and not heard(one, "asks")


@pytest.mark.parametrize("role", ["builder", "reviewer"])
def test_without_a_sandbox_it_is_told_what_goes_by_itself_and_reads_its_design(monkeypatch, tree, role):
    """228: the owner was asked about the page that ae itself had handed over."""
    began, heard = [], []

    class Tool(claude.Claude):
        def no_sandbox(self):
            return "None here."

        def start(self, start):
            began.append(start)
            raise AeError("Enough")

    job = workers.Job(role, "shop-1-build", tree, "x", "claude", design=b"<p>The list")
    one = workers.Worker(job, heard.append, lambda name: Tool())
    ended(SimpleNamespace(wait=one.wait, heard=heard))
    (start,) = began
    (its,) = start.limits.may_read
    assert worker.UNHELD_STARTS in start.instructions
    for path in {str(its), its.as_posix()}:
        assert start.limits.unasked(f'cat "{path}"') and start.limits.unasked(f'sed -n 1,30p "{path}"')
    assert not start.limits.unasked(f'cat "{its.parent / "other.html"}"')


@pytest.mark.parametrize("role", ["builder", "reviewer"])
def test_a_shut_file_stays_shut_in_each_way_to_read(start, tree, role):
    (tree / "deep").mkdir(exist_ok=True)
    (tree / "deep" / "credentials.json").write_text("made up")
    (tree / ".env").write_text("made up")
    unasked = start(role).limits.unasked
    for file in (".env", "deep/credentials.json", "deep/.env", "./deep/../.env"):
        for command in (f"cat {file}", f"sed -n 1,3p {file}", f'grep -n "a\\|b" {file}', f"find {file}", f"sed -n 1,3p till.py {file}"):
            assert not unasked(command), command
    assert unasked("sed -n 1,3p till.py deep/a.py")


def test_a_builder_runs_tests_by_a_python_somewhere_else_as_agreed(without, no_auto, tree, tmp_path):
    """235: each run of them was a question."""
    python = tmp_path / "tools" / "python"
    python.parent.mkdir()
    python.write_text("made up")
    path = python.as_posix()
    yes = commands.may_stand(f"PYTHONPATH=src {path} -m pytest", lambda named: pythons.made_from(tree, named))
    assert yes == f"PYTHONPATH=src {path} -m pytest"
    for command, asks in ((f"PYTHONPATH=src {path} -m pytest tests", False), (f'$env:PYTHONPATH="src"; & "{path}" -m pytest tests', False),
                          (f"PYTHONPATH=lib {path} -m pytest tests", True), (f"PYTHONPATH=src {path} -c pass", True), (f"PYTHONPATH=src {path} -m pytest; rm a", True)):
        one = without(f"run {command}", standing=(yes,))
        assert soon(lambda: heard(one, "did")), command
        assert heard(one, "did")[0].worked != asks, command  # given back, and the owner is asked the next time


@pytest.fixture
def environment(tree, tmp_path):
    """`.venv` in the worktree, made from a Python somewhere else, as on Windows: the program is a file, not a link."""
    home = tmp_path / "Python312"
    home.mkdir()
    python = tree / ".venv" / "Scripts" / "python.exe"
    python.parent.mkdir(parents=True)
    python.write_text("made up")

    def leads_to(home):
        (tree / ".venv" / "pyvenv.cfg").write_text(f"home = {home}\nversion = 3.12.1\n", encoding="utf-8")

    leads_to(home)
    return SimpleNamespace(home=home, python=python, leads_to=leads_to)


def test_a_yes_for_a_python_in_the_worktree_ends_once_that_is_another(start, tree, tmp_path, environment):
    command, named = ".venv/Scripts/python.exe -m pytest tests", lambda python: pythons.made_from(tree, python)
    yes = commands.may_stand(command, named)
    assert yes == f".venv/Scripts/python.exe -m pytest (made from {environment.home})"
    unasked = start(standing=(yes,)).limits.unasked
    assert unasked(command) and unasked(f"{command} | tail -5")
    for other in (tmp_path / "Python313", tree / "mine"):
        other.mkdir()
        environment.leads_to(other)
        assert not unasked(command), other
    for home in (tmp_path / "nowhere", "", f"{environment.home}\nhome = {environment.home}"):
        environment.leads_to(home)
        assert not unasked(command) and commands.may_stand(command, named) == "", home
    (tree / ".venv" / "pyvenv.cfg").unlink()
    assert not unasked(command)


def test_without_a_sandbox_a_builder_is_told_only_which_yeses_count_in_its_worktree(start, tmp_path, environment):
    there = f".venv/Scripts/python.exe -m pytest (made from {environment.home})"
    gone = (f".venv/Scripts/python.exe -m mypy (made from {tmp_path / 'other'})", (tmp_path / "shop-9/python").as_posix() + " -m pytest", "uv run ruff")
    told = start(held=False, standing=("npm test", there, *gone)).instructions.partition(worker.AGREED)[2]
    assert "`npm test`" in told and "`.venv/Scripts/python.exe -m pytest`" in told
    assert "mypy" not in told and "shop-9" not in told and "ruff" not in told
    assert worker.AGREED not in start(standing=("npm test",)).instructions


def test_which_python_one_in_the_worktree_is_made_from(tree, tmp_path, environment):
    assert pythons.made_from(tree, str(environment.python)) == str(environment.home)  # also by its whole path
    assert pythons.made_from(tree, "none/bin/python") is None
    outside = tmp_path / "elsewhere" / "python"
    outside.parent.mkdir()
    outside.write_text("made up")
    assert pythons.made_from(tree, str(outside)) == ""


@pytest.mark.skipif(sys.platform == "win32", reason="there it's no link")
def test_a_link_in_the_worktree_is_the_python_that_it_leads_to(tree, tmp_path, environment):
    link = tree / ".venv" / "Scripts" / "python"
    for name in ("python3.12", "python3.13"):
        (tmp_path / name).write_text("made up")
        link.unlink(missing_ok=True)
        link.symlink_to(tmp_path / name)
        assert pythons.made_from(tree, ".venv/Scripts/python") == str((tmp_path / name).resolve())
    inwards = tmp_path / "python"
    inwards.symlink_to(environment.python)  # and one that leads into it is one in it
    assert pythons.made_from(tree, str(inwards)) is None


def test_powershells_own_quotes_go_only_for_powershell(start):
    unasked = start().limits.unasked
    command = "git commit -m @'\nCount beans\n'@"
    assert unasked(command, True) and not unasked(command)


def test_says_what_is_not_held(monkeypatch):
    for windows in (True, False):
        monkeypatch.setattr(claude, "WINDOWS", windows)
        assert bool(workers.not_held(sessions.get("claude"))) == windows
    assert not workers.not_held(sessions.get("codex"))
