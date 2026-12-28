"""Running a worker: what it's held to, what it's told, and how it ends. The same for both AI tools.

What it can't do is tried with the simulated tools here, and with the real ones by
`scripts/try_worker.py`. Starting and ending real programs is in `test_session_programs.py`.
"""

import json
import shutil
import subprocess
import sys
import threading
from pathlib import Path

import patience
import pytest
import standin_sessions
from session_contract import InProcess, soon

from ae import sessions, settings
from ae.errors import AeError
from ae.rules import worker
from ae.service import workers
from ae.sessions import claude, codex, program

BUILT = {"summary": "Beans count once", "finished": True, "unchecked": []}
REVIEWED = {"summary": "Fine", "findings": [], "unchecked": []}
WHOLE = {"builder": {**BUILT, "seen": "", "left": [], "answers": []}, "reviewer": {**REVIEWED, "seen": "", "together": []}}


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
        job = workers.Job(role, "shop-1-build", tree, asked, name, **more)
        one = workers.Worker(job, tell or heard.append, **({"clock": clock} if clock else {}))
        one.heard = heard
        begun.append(one)
        return one

    yield run
    for one in begun:
        one.stop()
    assert not program._running


def report(given):
    return f"use report {json.dumps(given)}"


def heard(one, kind):
    return [event for event in one.heard if event.kind == kind]


def ended(one):
    outcome = one.wait(60)
    assert outcome, one.heard
    assert one.heard[-1] == outcome
    return outcome


# How it goes


def test_does_its_stage_and_reports(run, role):
    one = run(report(BUILT if role == "builder" else REVIEWED), role)
    outcome = ended(one)
    assert (outcome.how, outcome.report, outcome.why) == ("reported", WHOLE[role], "")
    assert one.heard[0] == sessions.Began(outcome.session)
    assert [event.kind for event in one.heard][-3:] == ["turn_ended", "ended", "outcome"]
    assert heard(one, "doing")[0].what == "report"
    assert json.loads(json.dumps(outcome.as_data()))["kind"] == "outcome"


def test_is_told_what_its_role_is(run, role):
    one = run("told", role)
    assert soon(lambda: heard(one, "said"))
    assert heard(one, "said")[0].text == worker.told(role, False)


def test_a_report_that_cannot_be_read_goes_back_to_it_and_counts_for_nothing(run):
    one = run(report({**BUILT, "summary": " "}))
    outcome = ended(one)
    assert "summary is empty" in heard(one, "said")[0].text
    assert not heard(one, "did")[0].worked
    assert (outcome.how, outcome.report) == ("unreadable", {})


def test_one_that_never_reports_comes_back_as_unreadable(run):
    one = run("say all done, trust me")
    outcome = ended(one)
    assert (outcome.how, outcome.report) == ("unreadable", {})
    assert len(heard(one, "turn_ended")) == 1 + workers.REMINDERS


@pytest.mark.parametrize("asked, how, until", [
    ("limit", "limit", 1798373400), ("signed out", "signed out", 0), ("fail", "failed", 0)])
def test_what_went_wrong_comes_back_as_what_it_is(run, asked, how, until):
    outcome = ended(run(asked))
    assert (outcome.how, outcome.until) == (how, until) and outcome.why and outcome.session


def test_one_that_is_not_signed_in_at_all(run, home):
    (home / "signed-out").touch()
    outcome = ended(run("say hello"))
    assert outcome.how == "signed out" and "sign in there" in outcome.why and not outcome.session


def test_takes_too_long(run):
    one = run("long", most=0.2)
    outcome = ended(one)
    assert outcome.how == "out of time" and outcome.session


def test_waiting_for_the_owner_takes_none_of_its_time(run, name):
    now = [0.0]
    one = run("choose", most=100, clock=lambda: now[0])
    assert soon(lambda: heard(one, "asks"))
    now[0] = 1000.0
    with one._new:  # so that it looks at the clock again
        one._new.notify_all()
    assert not one._over.wait(0.1)
    asks = heard(one, "asks")[0]
    one.answer(asks.id, sessions.Answer(choices={"Which colour?": ["Red"]}))
    assert soon(lambda: "chosen: Red" in [event.text for event in heard(one, "said")])
    assert one.outcome is None or one.outcome.how != "out of time"


def test_can_be_told_more_while_it_works(run):
    one = run("choose")
    assert soon(lambda: heard(one, "asks"))
    one.say("and count the peas")
    one.answer(heard(one, "asks")[0].id, sessions.Answer(yes=False))
    assert soon(lambda: "also: and count the peas" in [event.text for event in heard(one, "said")])


def test_a_report_from_before_a_message_does_not_count(run):
    """What the owner added may change what there is to report."""
    heard, box, ready = [], [], threading.Event()

    def tell(event):
        heard.append(event)
        if event.kind == "did":
            ready.wait(60)
            box[0].say("say and count the peas")

    box.append(run(report(BUILT), tell=tell))
    ready.set()
    outcome = box[0].wait(60)
    assert [event.worked for event in heard if event.kind == "did"] == [True]
    assert (outcome.how, outcome.report) == ("unreadable", {})


def test_is_stopped_with_its_files_as_they_are(run, tree):
    (tree / "half.py").write_text("x = 1\n")
    one = run("long")
    assert soon(lambda: heard(one, "saying"))
    one.stop()
    assert one.outcome.how == "stopped" and one.outcome.session
    assert (tree / "half.py").read_text() == "x = 1\n"
    for late in (lambda: one.say("more"), lambda: one.answer("1", sessions.Answer(yes=True))):
        with pytest.raises(sessions.Over):
            late()


def test_is_stopped_and_not_failed_when_ae_itself_stops(run):
    one = run("long")
    assert soon(lambda: heard(one, "saying"))
    sessions.stop_all()
    outcome = ended(one)
    assert (outcome.how, outcome.why) == ("stopped", "") and outcome.session


def test_can_be_stopped_before_it_has_begun(run):
    for _ in range(5):
        one = run("long")
        one.stop()
        assert one.outcome.how == "stopped"


def test_is_stopped_when_that_was_asked_while_it_started(run, name, monkeypatch):
    starting, go_on = threading.Event(), threading.Event()
    kind = type(sessions.get(name))
    start = kind.start

    def slow(self, *given):
        starting.set()
        go_on.wait(60)
        return start(self, *given)

    monkeypatch.setattr(kind, "start", slow)
    one = run("long")
    assert patience.comes(starting)
    stopping = threading.Thread(target=one.stop)
    stopping.start()
    assert soon(lambda: one._ending)
    go_on.set()
    patience.ends(stopping)
    assert one.outcome.how == "stopped" and not heard(one, "saying")


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_is_over_whatever_becomes_of_its_outcome(run):
    def tell(event):
        if event.kind == "outcome":
            raise SystemExit

    assert run("limit", tell=tell).wait(60).how == "limit"


def test_a_full_disk_is_told_too(run, monkeypatch):
    def full(**given):
        raise OSError("No space left")

    monkeypatch.setattr(workers.tempfile, "mkdtemp", full)
    outcome = ended(run("say hello"))
    assert outcome.how == "failed" and "No space left" in outcome.why


def test_goes_on_with_its_conversation(run):
    first = run("long")
    assert soon(lambda: heard(first, "saying"))
    first.stop()
    again = run("recall", session=first.outcome.session)
    assert soon(lambda: heard(again, "said"))
    assert heard(again, "said")[0].text == "long / recall"
    assert again.heard[0] == sessions.Began(first.outcome.session)


def test_a_conversation_that_is_gone_is_lost_and_not_begun_again(run):
    one = run("say hello", session="11111111-2222-4333-8444-555555555555")
    assert ended(one).how == "lost"
    assert one.heard == [one.outcome]


def test_is_ended_when_nobody_can_keep_what_it_does(run, capsys):
    def tell(event):
        raise OSError("the disk is full")

    outcome = run("long", tell=tell).wait(60)
    assert outcome.how == "failed" and "disk is full" in outcome.why
    assert "disk is full" in capsys.readouterr().err


# What it may not do


@pytest.fixture
def start(tree, home, tmp_path):
    def start(role="builder", **more):
        temporary = tmp_path / "temporary"
        temporary.mkdir(exist_ok=True)
        job = workers.Job(role, "shop-1-build", tree, "x", "claude", **more)
        return workers._start(job, temporary, sessions.Tool("report", "x", {}, str))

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
    # A package's own can go with its folder, and what git has can be read there anyway.
    assert sorted(hides) == sorted(tree.resolve() / name for name in (" in front/.env", "in/deep/.env", "é/.ENV.uat"))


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
    monkeypatch.setenv("GITHUB_TOKEN", "secret-1")
    monkeypatch.setenv("SSH_AUTH_SOCK", "/secret-2")
    env = {**program.environment("a", "b"), **start(role).env}
    assert not [name for name, value in env.items() if "secret-" in value]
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
    monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:3128")
    started = start(role, network=network)
    assert ("HTTPS_PROXY" in started.not_for_commands) == (not network)
    assert "HTTPS_PROXY" not in started.without


def test_network_only_if_the_work_says_so(start, role):
    assert not start(role).limits.sandbox.network and start(role).env["UV_OFFLINE"] == "1"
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


# Claude Code on Windows, which has no sandbox there


@pytest.fixture
def without(monkeypatch, run, name):
    if name != "claude":
        pytest.skip("Codex has one")
    monkeypatch.setattr(claude, "WINDOWS", True)
    return run


@pytest.mark.parametrize("command, how", [
    ("git status", "runs"), ("git commit -m x", "runs"), ("npm test", "runs"), ("npm install", "asks"), ("cat .env", "asks"),
    ("git push", "refused")])
def test_without_a_sandbox_a_builder_asks_for_the_rest(without, command, how):
    one = without(f"run {command}", standing=("npm test",))
    assert soon(lambda: heard(one, "asks") or heard(one, "did"))
    assert bool(heard(one, "asks")) == (how == "asks")
    if how != "asks":
        assert heard(one, "did")[0].worked == (how == "runs")


@pytest.mark.parametrize("command, runs", [
    ("git diff", True), ("git commit -m x", False), ("npm test", False), ("cat .env", False), ("sh a.sh", False)])
def test_without_a_sandbox_a_reviewer_only_looks_and_never_asks(without, command, runs):
    one = without(f"run {command}", "reviewer", standing=("npm test",))
    assert soon(lambda: heard(one, "did"))
    assert heard(one, "did")[0].worked == runs and not heard(one, "asks")


def test_says_what_is_not_held(monkeypatch):
    for windows in (True, False):
        monkeypatch.setattr(claude, "WINDOWS", windows)
        assert bool(workers.not_held(sessions.get("claude"))) == windows
    assert not workers.not_held(sessions.get("codex"))
