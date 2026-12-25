"""What Claude Code is told to ask about or refuse, whatever an agent makes of its instructions.

Its rules match the text of a command. `decide` works as its documentation says, and gave the
same answers as Claude Code 2.1.358 for the commands here.
"""

import json
import os
import plistlib
import re
import sys
from pathlib import PurePosixPath, PureWindowsPath

import pytest

from ae import settings, tools
from ae.settings import ProjectSettings, Settings, ToolSettings, save_project, save_settings
from ae.tools import Limits, Start, claude

ASK, REFUSE, NOTHING = "ask", "deny", ""
SHELLS = ("Bash", "PowerShell")


@pytest.fixture(autouse=True)
def no_policy(tmp_path, monkeypatch):
    monkeypatch.setattr(claude, "POLICY_FOLDER", tmp_path / "policy")
    monkeypatch.setattr(claude, "PREFERENCES_FOLDER", tmp_path / "preferences")
    monkeypatch.setattr(claude, "REGISTRY_KEY", r"SOFTWARE\ae-tests\none")
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)


@pytest.fixture
def module():
    return tools.get("claude")


def settings_file(launch):
    return launch.command[launch.command.index("--settings") + 1]


def rules(launch):
    with open(settings_file(launch), encoding="utf-8") as text:
        return json.load(text)["permissions"]


def decide(rules, command, shell="Bash"):
    parts = re.split(r"&&|\|\||[;|\n]", re.sub(r"'[^']*'|\"[^\"]*\"", _hide, command))
    parts = [part.replace("\0", ";").strip() for part in parts]
    for outcome in (REFUSE, ASK):
        for rule in rules.get(outcome, []):
            tool, _, pattern = rule[:-1].partition("(")
            # Seen in the real one, in Bash: it also looks at a command without its quotes.
            plain = [re.sub("['\"]", "", part).strip() for part in parts]
            if tool == shell and any(_matches(pattern, part) for part in (*parts, *plain)):
                return outcome
    return NOTHING


def _hide(quoted):
    return re.sub(r"[;|&\n]", "\0", quoted.group())


def _matches(pattern, command):
    if pattern.endswith(" *") and pattern.count("*") == 1 and command == pattern[:-2]:
        return True
    return bool(re.fullmatch(re.escape(pattern).replace(r"\*", ".*"), command, re.DOTALL))


LEAD = Limits(lead=True)
WORKER = Limits(main="trunk")
STAYS = Limits(main="main", stays=True)

MERGING = [
    "gh pr merge 31 --squash",
    "gh pr checks 31 && gh pr merge 31 --squash",
    "gh api -X PUT repos/o/r/pulls/31/merge",
    "gh api repos/o/r/merges -f base=main -f head=14-refund",
    "gh api graphql -f query='mutation { mergePullRequest(input: {}) { clientMutationId } }'",
    "gh api graphql -f query='mutation { enablePullRequestAutoMerge(input: {}) { x } }'",
]


@pytest.mark.parametrize("shell", SHELLS)
@pytest.mark.parametrize(
    ("command", "outcome"),
    [
        ("ae open 14-refund --ticket 14 --level everyday", ASK),
        ("ae open 14-refund", ASK),
        ('ae ticket status 14 "in progress"; ae open 14-refund --role designer', ASK),
        ("ae task tidy", ASK),
        ("ae review 31", ASK),
        *((command, ASK) for command in MERGING),
        ("gh pr -R o/r merge 31", ASK),
        ("git merge --ff-only --no-overwrite-ignore 3f2a9c1", ASK),
        ("git -C /work/shop merge --ff-only 3f2a9c1", ASK),
        ("git pull . 14-refund", ASK),
        ("git pull --ff-only origin 14-refund", ASK),
        ("git -C /work/shop pull origin 14-refund", ASK),
        ("git push", ASK),
        ("git push origin 14-refund:main", ASK),
        ("git -C /work/shop push", ASK),
        ("git push upstream 14-refund:main", ASK),
        ("git -C /work/shop push upstream 14-refund:main", ASK),
        ("git pull", NOTHING),
        ("git pull --ff-only", NOTHING),
        ("git clean -f -- stray.txt", NOTHING),
        ("ae list", NOTHING),
        ("ae wait 14-refund 15-search --timeout 60", NOTHING),
        ("ae ticket list", NOTHING),
        ('ae ticket comment 14 "ae open and git merge come next"', NOTHING),
        ('ae send 14-refund "bring main in with git merge"', NOTHING),
        ("ae close 14-refund", NOTHING),
        ("ae finish 14-refund", NOTHING),
        ("gh pr list --state all", NOTHING),
        ("gh pr view 31 --comments", NOTHING),
        ("git status --porcelain --untracked-files=all", NOTHING),
        ("git rev-parse 14-refund", NOTHING),
        ("git merge-base main 14-refund", NOTHING),
        ("git -C /work/shop merge-base main 14-refund", NOTHING),
    ],
)
def test_the_owner_is_asked_before_a_lead_opens_an_agent_or_merges(
    module, tmp_path, shell, command, outcome
):
    passed = rules(module.start(Start("shop-lead", tmp_path, limits=LEAD)))

    assert decide(passed, command, shell) == outcome


@pytest.mark.parametrize("shell", SHELLS)
@pytest.mark.parametrize(
    ("command", "outcome"),
    [
        *((command, REFUSE) for command in MERGING),
        ("git push origin trunk", REFUSE),
        ("git push -u origin trunk", REFUSE),
        ("git push origin HEAD:trunk", REFUSE),
        ("git push origin HEAD:trunk 2>&1 | tail -3", REFUSE),
        ("git push origin +trunk", REFUSE),
        ("git push origin +trunk --force", REFUSE),
        ("git push origin HEAD:refs/heads/trunk", REFUSE),
        ("git push origin HEAD:heads/trunk 2>&1", REFUSE),
        ("git push origin trunk --force", REFUSE),
        ("git -C . push origin HEAD:trunk", REFUSE),
        ("git -C . push -u origin trunk", REFUSE),
        ("git -c push.default=current push origin trunk", REFUSE),
        ("git -C . push --all origin", REFUSE),
        ("cd /work/shop && git push origin trunk", REFUSE),
        ("git push --all origin", REFUSE),
        ("git push origin --mirror", REFUSE),
        # Even if the main branch couldn't be told, or is called something else.
        ("git push origin main", REFUSE),
        ("git push origin HEAD:master", REFUSE),
        ("git push", NOTHING),
        ("git push -u origin 14-refund", NOTHING),
        ("git push --force-with-lease origin 14-refund", NOTHING),
        ("git push origin 14-trunk-line", NOTHING),
        ("git push origin HEAD:refs/heads/trunk-line", NOTHING),
        ("git -C . push -u origin 14-refund", NOTHING),
        ("git -C . commit -m 'Explain the push to trunk here'", NOTHING),
        ("git -C . stash push -m 'before trunk merge'", NOTHING),
        ("git push origin 14-refund && gh pr create --base trunk --title 'Fix it'", NOTHING),
        ("git commit -m 'Say when a git push to trunk fails'", NOTHING),
        ("git fetch origin && git merge origin/trunk", NOTHING),
        ("git merge --continue", NOTHING),
        ("git stash push -m 'before trunk'", NOTHING),
        ("gh pr create --title 'Merge pull requests'", NOTHING),
        ("gh pr -R o/r create --title 'Fix merge conflict' --body x", NOTHING),
        ("gh pr -R o/r comment 31 --body 'Ready to merge now'", NOTHING),
        ("gh pr view 31", NOTHING),
        ("gh api repos/o/r/pulls/31/comments -f path=src/merge.py -f body=Done", NOTHING),
    ],
)
def test_who_works_for_a_lead_cannot_merge_or_push_to_main(
    module, tmp_path, shell, command, outcome
):
    passed = rules(module.start(Start("shop-14-refund", tmp_path, limits=WORKER)))

    assert decide(passed, command, shell) == outcome


@pytest.mark.parametrize("shell", SHELLS)
@pytest.mark.parametrize(
    ("command", "outcome"),
    [
        *((command, REFUSE) for command in MERGING),
        ("git push", REFUSE),
        ("git push -u origin 14-refund", REFUSE),
        ("git -C . push", REFUSE),
        ("git -C . push --dry-run --all", REFUSE),
        ("git -C . push --mirror", REFUSE),
        ("git -c push.default=current push origin 14-refund", REFUSE),
        ("git commit -m x && git push", REFUSE),
        ("git merge main", NOTHING),
        ("git commit -m 'Explain git push'", NOTHING),
        ("git -C . commit -m 'Add push notifications'", NOTHING),
        ("git stash push -m x", NOTHING),
        ("git -C . stash push -m x", NOTHING),
    ],
)
def test_nothing_is_pushed_from_a_project_that_stays_on_the_laptop(
    module, tmp_path, shell, command, outcome
):
    passed = rules(module.start(Start("shop-14-refund", tmp_path, limits=STAYS)))

    assert decide(passed, command, shell) == outcome


@pytest.mark.parametrize("limits", [LEAD, WORKER, STAYS])
def test_every_rule_about_commands_is_for_both_shells(module, tmp_path, limits):
    """On Windows, one for Bash alone would turn PowerShell off."""
    passed = rules(module.start(Start("shop-x", tmp_path, limits=limits)))

    for outcome in (ASK, REFUSE):
        found = {shell: set() for shell in SHELLS}
        for rule in passed.get(outcome, []):
            tool, _, pattern = rule.partition("(")
            if tool != "Edit":
                found[tool].add(pattern)
        assert found["Bash"] == found["PowerShell"]


def test_a_lead_cannot_change_files_in_its_folder_with_its_editing_tools(module, home):
    folder = home / "Projects" / "shop"

    passed = rules(module.start(Start("shop-lead", folder, limits=LEAD)))

    # The rule for Edit covers every tool that writes files. The notes are somewhere else.
    assert passed["deny"] == ["Edit(~/Projects/shop/**)"]


@pytest.mark.parametrize("limits", [WORKER, STAYS])
def test_the_others_may_change_files(module, tmp_path, limits):
    passed = rules(module.start(Start("shop-14-refund", tmp_path, limits=limits)))

    assert not [rule for rule in passed["deny"] if rule.startswith("Edit")]


@pytest.mark.parametrize(
    ("folder", "inside"),
    [
        (PurePosixPath("/work/shop [old] (2)"), r"//work/shop \[old\] (2)/**"),
        (PureWindowsPath(r"D:\work\shop [old]"), r"//d/work/shop \[old\]/**"),
    ],
)
def test_signs_in_a_folders_name_are_taken_as_they_are(folder, inside):
    """Seen in the real one: without this the rule matches nothing, and says nothing."""
    assert claude._inside(folder) == inside


def test_without_limits_an_agent_works_as_before(module, tmp_path):
    launch = module.start(Start("shop-tidy", tmp_path))

    assert set(rules(launch)) == {"allow"}
    # Agents opened by an older ae go on reading this one.
    assert settings_file(launch) == str(settings.data_dir() / "claude-hooks.json")


def test_opening_one_agent_never_changes_the_rules_of_another(module, tmp_path):
    """Claude Code reads the file again when it changes, in the middle of an agent's work."""
    starts = [Start("a", tmp_path, limits=limits) for limits in (None, LEAD, WORKER, STAYS)]
    starts.append(Start("b", tmp_path / "other", limits=LEAD))
    launches = [module.start(start) for start in starts]
    before = [rules(launch) for launch in launches]

    for start in reversed(starts):
        module.start(start)

    assert len({settings_file(launch) for launch in launches}) == len(starts)
    assert [rules(launch) for launch in launches] == before
    assert settings_file(module.start(starts[1])) == settings_file(launches[1])


def test_the_same_limits_when_a_conversation_is_picked_up(module, tmp_path):
    start = Start("shop-lead", tmp_path, limits=LEAD)

    assert rules(module.resume(start, "abc-123")) == rules(module.start(start))


# Who gets which limits.


@pytest.fixture
def held_to(home, repo, git, monkeypatch, standin_tool, standin_terminal):
    """The limits each agent was started with, in a project with an `origin`."""
    git("init", "--bare", "-b", "main", str(home / "origin.git"), cwd=home)
    git("remote", "add", "origin", str(home / "origin.git"), cwd=repo)
    git("push", "origin", "main", cwd=repo)
    monkeypatch.chdir(repo)
    save_settings(Settings("standin", "standin", tools={"standin": ToolSettings()}))
    save_project("shop", ProjectSettings())
    found, launch = {}, standin_tool._launch

    def remember(start, extra):
        found[start.name] = start.limits
        return launch(start, extra)

    monkeypatch.setattr(standin_tool, "_launch", remember)
    return found


@pytest.mark.parametrize("role", ["developer", "designer", "reviewer"])
def test_who_works_for_a_lead_is_told_what_main_is_called(ae, held_to, role):
    assert ae("open", "14-refund", "--role", role).exit_code == 0

    assert held_to == {"shop-14-refund": Limits(main="main")}


def test_the_main_branch_can_have_any_name(ae, held_to, repo, git, home):
    git("push", "origin", "main:trunk", cwd=repo)
    git("symbolic-ref", "HEAD", "refs/heads/trunk", cwd=home / "origin.git")

    ae("open", "14-refund")

    assert held_to["shop-14-refund"] == Limits(main="trunk")


def test_work_that_stays_on_the_laptop(ae, held_to):
    save_project("shop", ProjectSettings(local_main="main"))

    ae("open", "14-refund")

    assert held_to["shop-14-refund"] == Limits(main="main", stays=True)


def test_an_agent_opened_while_origin_cannot_be_reached_has_limits_too(ae, held_to, repo, git, home):
    ae("open", "14-refund")
    ae("close", "14-refund")
    git("remote", "set-url", "origin", str(home / "gone.git"), cwd=repo)

    assert ae("open", "14-refund").exit_code == 0

    assert held_to["shop-14-refund"] == Limits()


def test_a_lead_has_a_leads_limits(ae, held_to, monkeypatch):
    monkeypatch.setattr("ae.owner.must_be_here", lambda *said: None)

    assert ae("start").exit_code == 0

    assert held_to == {"shop-lead": Limits(lead=True)}


def test_a_quick_task_has_none(ae, held_to):
    assert ae("task", "tidy").exit_code == 0

    assert held_to == {"shop-tidy": None}


# Whether a company policy ignores them.


def put(path, **values):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(values), encoding="utf-8")


@pytest.mark.parametrize(
    "where",
    [
        "policy/managed-settings.json",
        "policy/managed-settings.d/10-rules.json",
        "home/.claude/remote-settings.json",
    ],
)
def test_a_company_policy_can_ignore_the_rules(module, tmp_path, where):
    assert module.keeps_limits(tmp_path)

    put(tmp_path / where, allowManagedPermissionRulesOnly=True)

    assert not module.keeps_limits(tmp_path)


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has the registry for this")
@pytest.mark.parametrize("where", [".", "someone"])
def test_a_policy_can_come_from_what_manages_a_mac(module, tmp_path, where):
    file = tmp_path / "preferences" / where / "com.anthropic.claudecode.plist"
    file.parent.mkdir(parents=True)
    file.write_bytes(b"not a list of settings")
    assert module.keeps_limits(tmp_path)

    file.write_bytes(plistlib.dumps({"allowManagedPermissionRulesOnly": True}))

    assert not module.keeps_limits(tmp_path)


@pytest.mark.skipif(sys.platform != "win32", reason="only Windows has a registry")
def test_a_policy_can_come_from_the_windows_registry(module, tmp_path, monkeypatch):
    import winreg

    place = rf"SOFTWARE\ae-tests\{tmp_path.name}-{os.getpid()}"
    monkeypatch.setattr(claude, "REGISTRY_KEY", place)
    assert module.keeps_limits(tmp_path)
    try:
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, place) as key:
            winreg.SetValueEx(key, "Settings", 0, winreg.REG_SZ, "{oops")
            assert module.keeps_limits(tmp_path)
            policy = json.dumps({"allowManagedPermissionRulesOnly": True})
            winreg.SetValueEx(key, "Settings", 0, winreg.REG_SZ, policy)
        assert not module.keeps_limits(tmp_path)
    finally:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, place)


def test_only_a_company_can_say_so(module, tmp_path):
    put(tmp_path / "home/.claude/settings.json", allowManagedPermissionRulesOnly=True)
    put(tmp_path / "policy/managed-settings.json", allowManagedPermissionRulesOnly=False)

    assert module.keeps_limits(tmp_path)
