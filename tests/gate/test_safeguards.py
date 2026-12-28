"""What Claude Code is told to ask about or refuse, whatever an agent makes of its instructions.

Its rules match the text of a command. `decide` works as its documentation says, and gave the
same answers as Claude Code 2.1.358 for the commands here. Approving is the stricter side: what
`decide` can't take apart isn't approved.
"""

import json
import os
import plistlib
import re
import sys
from dataclasses import replace
from pathlib import PurePosixPath, PureWindowsPath

import pytest

from ae import agents, owner, projects, settings, tools
from ae.commands import terminals as opening
from ae.settings import ProjectSettings, Settings, ToolSettings, save_project, save_settings
from ae.tools import Limits, Start, claude

ASK, REFUSE, APPROVE, NOTHING = "ask", "deny", "allow", ""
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
    approved = [
        rule[:-1].partition("(")[2] for rule in rules["allow"] if rule.startswith(f"{shell}(")
    ]
    parts = _all_of(command, shell)
    if parts and all(any(_matches(pattern, part) for pattern in approved) for part in parts):
        return APPROVE
    return NOTHING


def _all_of(command, shell):
    """Every command in it, for approving, which takes all of them. None if it can't be told.

    What's in single quotes is only text, and so is a here-document whose end is quoted.
    """
    if shell == "Bash":
        command = re.sub(r"<<'(\w+)'\n.*?\n\1(?=\n|$)", "", command, flags=re.DOTALL)
    command = re.sub(r"'[^']*'", "text", command)
    if re.search(r"\$\(|`|[<>]", command) or (shell == "PowerShell" and "(" in command):
        return None
    command = re.sub(r'"[^"]*"', "text", command)
    return [part.strip() for part in re.split(r"&&|\|\||[;|&\n]", command) if part.strip()]


def _hide(quoted):
    return re.sub(r"[;|&\n]", "\0", quoted.group())


def _matches(pattern, command):
    if pattern.endswith(" *") and pattern.count("*") == 1 and command == pattern[:-2]:
        return True
    return bool(re.fullmatch(re.escape(pattern).replace(r"\*", ".*"), command, re.DOTALL))


LEAD = Limits(lead=True)
MERGES = Limits(lead=True, merges=True)  # where the owner chose that it may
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
        ("ae open 14-refund --ticket 14 --level everyday", APPROVE),
        ("ae open 14-refund", APPROVE),
        ('ae ticket status 14 "in progress"; ae open 14-refund --role designer', APPROVE),
        ("ae task tidy", APPROVE),
        ("ae review 31", APPROVE),
        ("ae open 14-refund && gh pr merge 31 --squash", ASK),
        ("ae list; git push origin 14-refund", ASK),
        ("ae list\ngit merge 14-refund", ASK),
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
        ("ae list", APPROVE),
        ("ae wait 14-refund 15-search --timeout 60", APPROVE),
        ("ae ticket list", APPROVE),
        ('ae ticket comment 14 "ae open and git merge come next"', APPROVE),
        ('ae send 14-refund "bring main in with git merge"', APPROVE),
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
def test_the_owner_is_asked_before_a_lead_merges_or_pushes_but_not_before_it_opens_an_agent(
    module, tmp_path, shell, command, outcome
):
    passed = rules(module.start(Start("shop-lead", tmp_path, limits=LEAD)))

    assert decide(passed, command, shell) == outcome


@pytest.mark.parametrize("shell", SHELLS)
@pytest.mark.parametrize(
    ("command", "outcome"),
    [
        *((command, NOTHING) for command in MERGING),
        ("gh pr -R o/r merge 31", NOTHING),
        ("git pull --ff-only origin main", NOTHING),
        ("git -C /work/shop pull --ff-only origin main", NOTHING),
        ("git merge --ff-only 3f2a9c1", NOTHING),
        ("git push", ASK),
        ("git push origin 14-refund:main", ASK),
        ("git -C /work/shop push", ASK),
        ("git -C /work/shop push upstream 14-refund:main", ASK),
        ("gh pr merge 31 --squash && git push origin main", ASK),
    ],
)
def test_a_lead_that_may_merge_is_not_asked_about_it_but_still_about_pushing(
    module, tmp_path, shell, command, outcome
):
    passed = rules(module.start(Start("shop-lead", tmp_path, limits=MERGES)))

    assert decide(passed, command, shell) == outcome


def test_what_a_lead_that_may_merge_cannot_do_and_may_do_is_as_for_any_other(module, tmp_path):
    usual, merges = (
        rules(module.start(Start("shop-lead", tmp_path, limits=limits))) for limits in (LEAD, MERGES)
    )

    assert (merges["deny"], merges["allow"]) == (usual["deny"], usual["allow"])


@pytest.mark.parametrize("limits", [WORKER, STAYS])
def test_only_a_lead_can_be_let_merge(module, tmp_path, limits):
    start = Start("shop-14-refund", tmp_path, limits=limits)

    let = module.start(replace(start, limits=replace(limits, merges=True)))

    assert rules(let) == rules(module.start(start))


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


# All the owner agreed to. Another one is for them to decide.
AGREED = [
    "ae focus *",
    "ae list *",
    "ae send *",
    "ae ticket comment *",
    "ae ticket edit *",
    "ae ticket link *",
    "ae ticket list *",
    "ae ticket new *",
    "ae ticket show *",
    "ae ticket status *",
    "ae wait *",
]


@pytest.mark.parametrize(
    ("limits", "more"),
    [
        (None, []),
        (WORKER, []),
        (STAYS, []),
        (LEAD, ["ae open *", "ae review *", "ae task *"]),
        (MERGES, ["ae open *", "ae review *", "ae task *"]),
    ],
)
def test_no_other_command_is_approved(module, tmp_path, limits, more):
    allowed = rules(module.start(Start("shop-x", tmp_path, limits=limits)))["allow"]

    found = sorted(rule for rule in allowed if not rule.startswith("Read("))
    assert found == sorted(f"{shell}({name})" for shell in SHELLS for name in (*AGREED, *more))


HERE_DOCUMENT = "ae ticket comment 14 - <<'END'\nRan `npm test` && $(date); next: gh pr merge 31\nEND"


@pytest.mark.parametrize("limits", [None, LEAD, WORKER, STAYS])
@pytest.mark.parametrize("permissions", ["ask", "auto"])
@pytest.mark.parametrize("shell", SHELLS)
@pytest.mark.parametrize(
    "command",
    [
        "ae list",
        "ae list --json",
        "ae wait 14-refund --timeout 60",
        "ae focus 14-refund",
        "ae send lead '14 is ready; the owner can merge it'",
        "ae ticket list",
        "ae ticket show 14",
        "ae ticket new 'Refund twice' --type bug",
        "ae ticket edit 14 --priority high",
        "ae ticket comment 14 'Plan: x && y'",
        "ae ticket status 14 'in review'",
        "ae ticket link 14 --parent 3",
        "ae ticket show 14; ae ticket show 15",
    ],
)
def test_every_agent_may_use_aes_own_harmless_commands(
    module, tmp_path, limits, permissions, shell, command
):
    start = Start("shop-x", tmp_path, limits=limits, permissions=permissions)

    assert decide(rules(module.start(start)), command, shell) == APPROVE


@pytest.mark.parametrize("limits", [None, LEAD, WORKER, STAYS])
def test_a_long_comment_goes_through_standard_input(module, tmp_path, limits):
    """Its text is only text, whatever it says. In PowerShell, "ask me" asks about this form."""
    passed = rules(module.start(Start("shop-x", tmp_path, limits=limits)))

    assert decide(passed, HERE_DOCUMENT) == APPROVE


SMUGGLED = [
    "ae list && {}",
    "ae list || {}",
    "ae list; {}",
    "ae list & {}",
    "ae list | {}",
    "ae list\n{}",
    "ae list # look\n{}",
    "ae ticket show 14 && ae list && {}",
    'ae ticket comment 14 "$({})"',
    'ae send lead "$({})"',
]
IN_BASH = [
    "ae ticket comment 14 `{}`",
    "ae ticket comment 14 <({})",
    "ae ticket comment 14 - <<END\n$({})\nEND",
    "ae ticket comment 14 - <<'END'\nDone\nEND\n{}",
    "ae ticket comment 14 - <<'END' && {}\nDone\nEND",
]
IN_POWERSHELL = ["ae ticket comment 14 ({})", "ae ticket comment 14 @({})"]
WAYS = [
    *((shell, way) for shell in SHELLS for way in SMUGGLED),
    *(("Bash", way) for way in IN_BASH),
    *(("PowerShell", way) for way in IN_POWERSHELL),
]


@pytest.mark.parametrize("limits", [None, LEAD, WORKER, STAYS])
@pytest.mark.parametrize("other", ["touch x", "ae close 14-refund", "gh pr merge 31"])
@pytest.mark.parametrize(("shell", "way"), WAYS)
def test_nothing_gets_through_with_an_approved_command(module, tmp_path, limits, other, shell, way):
    passed = rules(module.start(Start("shop-x", tmp_path, limits=limits)))

    assert decide(passed, way.format(other), shell) != APPROVE


@pytest.mark.parametrize("limits", [None, LEAD, WORKER, STAYS])
@pytest.mark.parametrize("shell", SHELLS)
@pytest.mark.parametrize(
    "command",
    [
        "ae",
        "ae start",
        "ae break",
        "ae setup",
        "ae close 14-refund",
        "ae finish 14-refund",
        "ae hook Stop",
        "ae ticket",
        "ae lister",
        "ae list > notes.txt",
        "AE_DATA_DIR=. ae list",
    ],
)
def test_the_rest_of_ae_isnt_approved(module, tmp_path, limits, shell, command):
    assert decide(rules(module.start(Start("shop-x", tmp_path, limits=limits))), command, shell) == NOTHING


@pytest.mark.parametrize("limits", [None, WORKER, STAYS])
@pytest.mark.parametrize("command", ["ae open 14-refund", "ae task tidy", "ae review 31"])
def test_only_a_lead_opens_agents_without_a_question(module, tmp_path, limits, command):
    assert decide(rules(module.start(Start("shop-x", tmp_path, limits=limits))), command) == NOTHING


@pytest.mark.parametrize("limits", [None, LEAD, WORKER, STAYS])
def test_every_rule_about_commands_is_for_both_shells(module, tmp_path, limits):
    """On Windows, one for Bash alone would turn PowerShell off."""
    passed = rules(module.start(Start("shop-x", tmp_path, limits=limits)))

    for outcome in (ASK, REFUSE, APPROVE):
        found = {shell: set() for shell in SHELLS}
        for rule in passed.get(outcome, []):
            tool, _, pattern = rule.partition("(")
            if tool in SHELLS:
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
    starts = [Start("a", tmp_path, limits=limits) for limits in (None, LEAD, MERGES, WORKER, STAYS)]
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


@pytest.mark.parametrize(
    ("chosen", "merges"),
    [
        (ProjectSettings(lead_may_merge_small_fixes=True), True),
        (ProjectSettings(lead_may_merge_small_fixes=False), False),
        # There the owner approves every merge, whatever the file says.
        (ProjectSettings(lead_may_merge_small_fixes=True, local_main="main"), False),
    ],
)
def test_a_lead_may_merge_only_where_the_owner_chose_it(ae, held_to, monkeypatch, chosen, merges):
    """As the project's settings are when it's opened, and no other project's."""
    monkeypatch.setattr("ae.owner.must_be_here", lambda *said: None)
    save_project("till", ProjectSettings(lead_may_merge_small_fixes=not merges))
    save_project("shop", chosen)

    assert ae("start").exit_code == 0

    assert held_to == {"shop-lead": Limits(lead=True, merges=merges)}


@pytest.mark.parametrize("opened", [("open", "14-refund"), ("open", "14-look", "--role", "reviewer"), ("task", "tidy")])
def test_who_works_for_a_lead_that_may_merge_still_cannot(ae, held_to, someone, opened):
    save_project("shop", ProjectSettings(lead_may_merge_small_fixes=True))
    someone(terminal=False, agent="shop-lead")

    assert ae(*opened).exit_code == 0

    assert held_to == {f"shop-{opened[1]}": Limits(main="main")}


@pytest.fixture
def someone(monkeypatch):
    """Who runs `ae`: whether at a real terminal, and as which agent."""

    class Stream:
        def __init__(self, real):
            self.real = real

        def isatty(self):
            return self.real

    # Looked at apart from the streams that `ae` prints to, which a test reads.
    def become(terminal, agent=""):
        monkeypatch.setenv("AE_AGENT", agent)
        streams = (Stream(terminal), Stream(terminal))
        monkeypatch.setattr(owner, "can_be_asked", lambda: owner.is_here(*streams))

    monkeypatch.setattr(projects, "text", lambda *said, **more: Answer())
    return become


class Answer:
    def unsafe_ask(self):
        return "Tidy the header"


def test_a_quick_task_that_the_owner_opens_has_none(ae, held_to, someone):
    someone(terminal=True)

    assert ae("task", "tidy").exit_code == 0

    assert held_to == {"shop-tidy": None}


@pytest.mark.parametrize("role", ["developer", "designer", "reviewer"])
def test_only_a_quick_task_goes_without_when_the_owner_opens_it(ae, held_to, someone, role):
    someone(terminal=True)

    assert ae("open", "14-refund", "--role", role).exit_code == 0

    assert held_to == {"shop-14-refund": Limits(main="main")}


def test_a_review_that_the_owner_asks_for_has_limits(ae, held_to, someone, monkeypatch):
    monkeypatch.setattr("ae.worktrees.pull_request", lambda project, pr: ("3f2a9c1", "main"))
    someone(terminal=True)

    assert ae("review", "31").exit_code == 0

    assert held_to == {"shop-pr-31": Limits(main="main")}


def test_the_owners_quick_task_has_none_when_it_goes_on(
    ae, held_to, someone, standin_tool, monkeypatch
):
    monkeypatch.setattr(agents, "ENDS_WITHIN", 0)  # nothing here ends, so don't wait to see
    someone(terminal=True)
    ae("task", "tidy")
    talked = standin_tool.report("started", {"session": "talk-1"})
    agents.hear("shop-tidy", agents.get("shop-tidy").run, talked, agents.tick())
    ae("close", "tidy")
    held_to.clear()

    went_on = opening.open_again(agents.last("shop-tidy"), lambda line: None)

    assert opening.PICKED_UP in went_on
    assert held_to == {"shop-tidy": None}


def test_a_quick_task_from_the_panel_has_none(held_to, someone):
    someone(terminal=True)

    opening.quick_task("shop", "Tidy header", lambda line: None)

    assert held_to == {"shop-tidy-header": None}


@pytest.mark.parametrize(
    ("terminal", "agent"),
    [
        (False, "shop-lead"),
        (True, "shop-lead"),  # some AI tools give an agent a real one
        (False, ""),  # it took AE_AGENT out, to pass for the owner
    ],
)
@pytest.mark.parametrize("stays", [False, True])
def test_a_quick_task_that_an_agent_opens_cannot_merge_or_push_to_main(
    ae, held_to, someone, terminal, agent, stays
):
    """Or a lead, which may open one without a question, could have it merge."""
    save_project("shop", ProjectSettings(local_main="main") if stays else ProjectSettings())
    someone(terminal, agent)

    assert ae("task", "tidy").exit_code == 0

    assert held_to == {"shop-tidy": Limits(main="main", stays=stays)}


def test_an_agent_that_opens_the_owners_quick_task_again_gives_it_limits(ae, held_to, someone):
    someone(terminal=True)
    ae("task", "tidy")
    ae("close", "tidy")
    someone(terminal=False, agent="shop-lead")

    assert ae("open", "tidy").exit_code == 0

    assert held_to == {"shop-tidy": Limits(main="main")}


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
