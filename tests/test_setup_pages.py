"""The panel's first run, Setup, and one project's answers."""

import json
from dataclasses import replace

import pytest
from standins import StandInTerminal, StandInTool
from test_panel import (  # noqa: F401, fixtures too
    ENTER, LOCAL, Owner, at_the_keys, message, new_repo, opened, quick_hands, shop, terminal,
)
from test_projects import look as github_repo
from test_projects import on_github as on_github_now
from test_projects import there

from ae import checks, pages, panel, projects, setup_pages, terminals, tools
from ae.errors import AeError
from ae.overview import Overview
from ae.plain import width
from ae.settings import (
    Choice, ProjectSettings, Settings, ToolSettings, load_project, load_settings, save_project,
    save_settings, settings_path,
)

pytestmark = pytest.mark.old


@pytest.fixture(autouse=True)
def gh_answers(gh):
    gh.when("--version", stdout="gh version 2.90.0\n")
    gh.when("api", "graphql", stdout=github_repo())


@pytest.fixture
def first(only_standins):
    """The panel on a laptop where nothing is set up."""

    def begin():
        here = Owner(Overview())
        here.panel = pages.new(first_time=True)
        here.panel.leave = lambda: setattr(here, "closed", True)
        return here

    return begin


@pytest.fixture
def asks(standin_terminal):
    """A terminal that needs something added, and a list of when it was."""
    added = []
    standin_terminal.adds = "the thing"
    standin_terminal.setup_question = lambda: "" if added else "Add the thing to it?"
    standin_terminal.set_up = lambda: added.append("thing")
    return added


def value(here, label):
    (row,) = [row for row in here.rows() if row.startswith(label)]
    return row[len(label):].strip()


# The first run


def test_the_first_run_says_what_it_found_and_how_it_starts(first, asks):
    here = first()

    assert here.text == """\
 ae, for the first time

 Found on this laptop
   Stand-in tool      does the work
   Stand-in terminal  each agent opens in it
   git and gh         keep and share the work

 How it will start
 Agents ask before they change files or run commands. Three may work at once
 in each project. Projects are in ~/Projects. It isn't there yet.

 It adds the thing to Stand-in terminal, used only by ae.

 » Use these and start
   Change something first
   Close ae without saving

 Saves them, and takes you to the panel
 ↑↓ move   enter choose"""
    assert not settings_path().exists() and asks == []


def test_using_them_saves_adds_what_was_shown_and_opens_the_panel(first, asks):
    here = first().choose("Use these and start")

    assert load_settings() == Settings("standin", "standin", tools={"standin": ToolSettings()})
    assert asks == ["thing"]
    assert "What do you have?" in here.text and "Set up. You can change it" in here.text
    assert not setup_pages.is_first_run(here.panel)


def test_closing_it_saves_nothing_and_says_so(first):
    here = first().choose("Close ae without saving")

    assert here.closed and not settings_path().exists()
    assert pages.goodbye(here.panel) == "Nothing was saved. Type ae to start again."


def test_esc_does_not_leave_the_first_run(first):
    here = first()
    here.panel.escape()

    assert "for the first time" in here.text


def test_replacing_something_of_the_owners_is_asked_by_itself(first, standin_tool, home):
    folder = standin_tool.skill_folder / "ae-lead"
    (folder / ".ae.json").unlink()
    (folder / "SKILL.md").write_text("mine", encoding="utf-8")
    here = first()
    assert "It adds" not in here.text

    here.choose("Use these and start")

    assert "Replace" in here.text and "Yes, replace it" in here.text and here.here.startswith("No")
    assert not settings_path().exists()
    here.panel.enter()
    assert load_settings().is_set_up and "still needs the ae-lead skill" in here.text
    assert (folder / "SKILL.md").read_text(encoding="utf-8") == "mine"


def test_what_cannot_be_added_is_said_and_nothing_is_saved(first, asks, standin_terminal):
    def blocked():
        raise AeError("A policy blocks it.", "Choose another.")

    standin_terminal.set_up = blocked
    here = first().choose("Use these and start")

    assert "Not saved yet. A policy blocks it. Choose another." in here.text
    assert "Change something first" in here.text and not settings_path().exists()


def test_after_a_failure_the_first_run_shows_what_is_there_now(first, standin_tool):
    folder = standin_tool.skill_folder / "ae-lead"
    mark = (folder / ".ae.json").read_bytes()
    for path in folder.iterdir():
        path.unlink()
    here = first()
    assert "It adds the ae-lead skill" in here.text
    (folder / "SKILL.md").write_text("mine", encoding="utf-8")

    here.choose("Use these and start")
    assert mark and "has changed" in here.text and "It adds" not in here.text
    here.choose("Use these and start")

    assert "Replace" in here.text


def test_after_a_failure_enter_waits_until_the_new_page_is_read(
    first, asks, standin_terminal, monkeypatch
):
    here = first()
    assert "It adds the thing" in here.text
    standin_terminal.setup_question = lambda: "" if asks else "Add another thing?"
    here.panel.move(1)  # so that this page counts as read
    here.panel.move(-1)
    here.choose("Use these and start")
    assert "has changed" in here.panel.message
    monkeypatch.setattr(panel, "STEADY", 60)

    here.text
    here.panel.enter()

    assert asks == [] and not settings_path().exists()


def test_setup_from_the_first_run_can_be_opened_again_after_a_change_elsewhere(first, standin_tool):
    standin_tool.found = None
    here = first().choose("Change something first")
    save_settings(Settings(agents_at_once=7))
    here.choose("Save")
    assert "changed elsewhere" in here.text
    here.panel.escape()

    here.choose("Change something first")
    assert value(here, "Agents at once") == "7"
    here.choose("Save")

    assert "Saved." in here.text and load_settings().agents_at_once == 7


def test_a_tool_that_has_gone_is_not_said_to_be_found(first, standin_tool):
    save_settings(Settings(tool="standin"))
    standin_tool.found = None

    text = first().text

    assert "does the work" not in text and "Stand-in tool: not installed." in text


def test_with_no_ai_tool_it_says_how_to_get_one(first, standin_tool):
    standin_tool.found = None
    here = first()

    assert "ae needs an AI tool. Install one, then type ae again." in here.text
    assert "Stand-in tool: not installed. It only exists in tests." in here.text
    assert here.rows() == ["Change something first", "Close ae without saving"]

    here.choose("Change something first", "Agents at once").write("5").choose("Save")

    assert load_settings().agents_at_once == 5 and not load_settings().is_set_up
    assert "for the first time" in here.text and "Saved." in here.text and "ae setup" not in here.text
    here.choose("Close ae")
    assert "Nothing was saved" not in pages.goodbye(here.panel)


def test_without_gh_the_first_run_says_what_changes(first, gh):
    gh.when("--version", code=1)

    text = first().text

    assert "git                keeps the work" in text and "Without gh: tickets in files" in text


def test_changing_something_first_then_saving_opens_the_panel(first):
    here = first().choose("Change something first", "Permissions")
    here.panel.escape()
    assert "Nothing was changed." in here.text and "for the first time" in here.text

    here.choose("Change something first", "Permissions", "Save")

    assert load_settings().for_tool("standin").permissions == "auto"
    assert "What do you have?" in here.text


def test_an_old_projects_folder_is_carried_over(first):
    settings_path().parent.mkdir(parents=True)
    settings_path().write_text(json.dumps({"repos_root": "~/Code"}), encoding="utf-8")

    here = first()
    assert "Projects are in ~/Code." in here.text
    here.choose("Use these and start")

    assert load_settings().projects_folder == "~/Code"
    assert settings_path().with_name("config.old.json").exists()


def test_a_look_that_fails_is_said(first, monkeypatch):
    monkeypatch.setattr(checks, "look", lambda: 1 / 0)

    here = first()

    assert "Something went wrong" in here.text and here.rows() == ["Close ae without saving"]


def test_the_first_run_in_a_terminal(ae, only_standins, at_the_keys):
    result = at_the_keys(ae, lambda: __import__("time").sleep(1.5), ENTER)

    assert result.exit_code == 0, result.exception
    assert load_settings().is_set_up
    assert "ae is closed. Nothing is running." in result.stdout


def test_leaving_the_first_run_in_a_terminal_saves_nothing(ae, only_standins, at_the_keys):
    result = at_the_keys(ae)

    assert "Nothing was saved. Type ae to start again." in result.stdout
    assert not settings_path().exists()


def test_a_laptop_that_is_set_up_never_sees_the_first_run(ae, shop, at_the_keys, monkeypatch):
    began = []
    monkeypatch.setattr(panel, "run", began.append)
    before = settings_path().read_bytes()

    at_the_keys(ae)

    assert not setup_pages.is_first_run(began[0]) and "shop" in Owner().text
    assert settings_path().read_bytes() == before


# Setup


@pytest.fixture
def in_setup(shop):
    return lambda: Owner().choose("Something else", "Setup")


def test_setup_is_a_page_with_every_setting(in_setup):
    here = in_setup()

    assert here.rows() == [
        "AI tool                   Stand-in tool",
        "Agents open in            Stand-in terminal",
        "Everyday work             auto",
        "Risky work                auto, high effort",
        "Reviews                   auto, high effort",
        "Permissions               ask me",
        "Projects folder           ~/Projects",
        "Agents at once            3",
        "Change one project's answers",
        "Save",
        "Leave without saving",
    ]


def test_everything_can_be_changed_and_is_saved_at_once(in_setup, home):
    here = in_setup()
    here.choose("Everyday work")
    assert "which model?" in here.text and here.here.startswith("auto")
    here.choose("large")
    assert "how much effort?" in here.text
    here.choose("high")
    here.choose("Permissions")
    here.choose("Projects folder").write(f'"{home}"')
    here.choose("Agents at once").write("5")
    assert load_settings() == Settings("standin", "standin")

    here.choose("Save")

    mine = ToolSettings(everyday=Choice("large", "high"), permissions="auto")
    assert load_settings() == Settings("standin", "standin", str(home), 5, {"standin": mine})
    assert "Something else" in here.text and "Saved." in here.text


@pytest.mark.parametrize("how", ["esc", "Leave without saving"])
def test_leaving_setup_saves_nothing(in_setup, how):
    here = in_setup().choose("Permissions")
    here.panel.escape() if how == "esc" else here.choose(how)

    assert "Something else" in here.text and "Nothing was changed." in here.text
    assert load_settings() == Settings("standin", "standin")


def test_a_list_opens_on_the_answer_there_is_and_esc_keeps_it(shop):
    mine = ToolSettings(risky=Choice("by-hand", "odd"))
    save_settings(Settings("standin", "standin", tools={"standin": mine}))
    here = Owner().choose("Something else", "Setup", "Risky work")
    assert here.here == "by-hand"
    here.panel.enter()
    assert here.here == "odd"
    here.to("high")
    here.panel.escape()
    assert "which model?" in here.text and here.here == "by-hand"
    here.panel.escape()
    assert value(here, "Risky work") == "by-hand, odd effort"

    here.choose("Save")

    assert load_settings().for_tool("standin") == mine


def test_agents_at_once_says_what_it_counts(in_setup):
    here = in_setup().choose("Agents at once")

    assert "for each project in a terminal, and over all projects on the page" in " ".join(here.text.split())
    assert "Leads, reviewers and quick tasks don't count." in here.text


@pytest.mark.parametrize("row, typed", [
    ("Projects folder", "projects"), ("Projects folder", ""), ("Projects folder", "~nobody-x/y"),
    ("Agents at once", "0"), ("Agents at once", "two"), ("Agents at once", "²"),
])
def test_what_would_not_work_is_refused(in_setup, row, typed):
    here = in_setup().choose(row).write(typed)

    assert here.panel.message and here.panel.draw().asks
    here.panel.escape()
    assert value(here, "Projects folder") == "~/Projects" and value(here, "Agents at once") == "3"


def test_the_spaces_in_a_path_are_kept(in_setup, home):
    folder = home / "My  Repos"
    folder.mkdir()
    here = in_setup().choose("Projects folder").write(f"{folder} ")

    here.choose("Save")

    assert load_settings().projects_folder == str(folder)


def test_a_folder_that_is_not_there_is_allowed_and_said(in_setup):
    here = in_setup().choose("Projects folder").write("~/Projcts")

    assert "Where your repos are. It isn't there yet." in here.text


def test_settings_saved_elsewhere_meanwhile_are_not_overwritten(in_setup):
    here = in_setup().choose("Permissions")
    other = Settings("standin", "standin", agents_at_once=7)
    save_settings(other)

    here.choose("Save")

    assert load_settings() == other and "changed elsewhere" in here.text


def test_esc_in_a_window_that_is_too_small_loses_nothing(in_setup):
    here = in_setup().choose("Permissions")
    here.panel.size = (56, 12)
    here.panel.escape()
    here.panel.size = (80, 24)

    assert value(here, "Permissions") == "auto"


def test_closing_before_a_question_comes_says_that_nothing_was_saved(asks, in_setup):
    here, work = in_setup(), []
    here.panel.apart = lambda run, looks=False: work.append(run)
    here.choose("Save")
    here.panel.close()

    work.pop()()

    assert here.closed and asks == [] and "nothing was saved" in here.panel.message


def test_enter_goes_round_the_tools_that_can_be_used(shop, monkeypatch):
    looks = []
    for name, usable in (("one", True), ("gone", False), ("two", True)):
        module = StandInTool()
        module.name, module.label = name, name.title()
        looks.append(checks.Look(module, usable, "ready" if usable else "not installed", help="Get it."))
    window = checks.Look(StandInTerminal(), True, "found")
    git = checks.Program("git", True, "2")
    monkeypatch.setattr(checks, "look", lambda: checks.Laptop("macOS", tuple(looks), (window,), git, git))
    mine = {"one": ToolSettings(permissions="auto")}
    save_settings(Settings("one", "standin", tools=mine))
    here = Owner().choose("Something else", "Setup")

    here.choose("AI tool")
    assert (value(here, "AI tool"), value(here, "Permissions")) == ("Two", "ask me")
    here.choose("AI tool")
    assert (value(here, "AI tool"), value(here, "Permissions")) == ("One", "auto")

    here.choose("Agents open in")
    assert "The only one for now." in here.text


def test_the_only_tool_says_how_to_install_the_others(shop, standin_tool, monkeypatch):
    other = StandInTool()
    other.name, other.label, other.found = "other", "Other tool", None
    monkeypatch.setattr(checks, "_built", lambda kind: [standin_tool, other] if kind is tools else [])

    here = Owner().choose("Something else", "Setup", "AI tool")

    assert "Other tool: not installed. It only exists in tests." in here.text


def test_a_tool_without_auto_permissions_says_what_to_do(in_setup, standin_tool):
    standin_tool.cannot = {tools.AUTO_PERMISSIONS: "Choose 'ask me'."}
    here = in_setup().choose("Permissions")

    assert "Choose 'ask me'." in here.text and value(here, "Permissions") == "ask me"


def test_saving_asks_before_adding_anything(asks, in_setup):
    here = in_setup().choose("Save")
    assert "Add the thing to it?" in here.text and here.here == "No, save without it"

    here.panel.escape()
    assert "Leave without saving" in here.text and asks == []
    here.choose("Save", "No, save")
    assert asks == [] and "Save again in Setup to add it." in here.panel.message

    here.choose("Setup", "Permissions", "Save", "Yes, add it")
    assert asks == ["thing"] and load_settings().for_tool("standin").permissions == "auto"


def test_what_is_blocked_leaves_setup_open_with_the_choices(asks, in_setup, standin_terminal):
    def blocked():
        raise AeError("A policy blocks it.")

    standin_terminal.set_up = blocked
    here = in_setup().choose("Agents at once").write("5").choose("Save", "Yes, add it")

    assert "Not saved yet. A policy blocks it." in here.text
    assert value(here, "Agents at once") == "5" and load_settings().agents_at_once == 3


def test_a_question_that_changed_after_the_yes_adds_nothing(asks, in_setup, standin_terminal):
    here = in_setup().choose("Save")
    standin_terminal.setup_question = lambda: "Replace what's yours?"

    here.choose("Yes, add it")

    assert asks == [] and "has changed" in here.text


# One project's answers


@pytest.fixture
def of_shop(shop):
    def begin(settings=LOCAL):
        save_project("shop", settings)
        return Owner().choose("Something else", "Setup", "Change one project's", "shop")

    return begin


@pytest.fixture
def on_github(repo, git):
    git("remote", "add", "origin", "git@github.com:someone/shop.git", cwd=repo)


def test_a_projects_answers_are_shown_and_saved(on_github, of_shop):
    before = ProjectSettings("files", "", "make", True, False, True)
    here = of_shop(before)
    assert "shop: how its work is done" in here.text
    assert here.rows() == [
        "Its work                  goes to GitHub",
        "Its tickets               files on this laptop",
        "Command that checks it    make",
        "New worktrees get         .env files",
        "Merging                   the lead merges small fixes without asking",
        "Save", "Leave without saving",
    ]

    here.choose("Save")

    assert load_project("shop") == before
    assert "Saved shop's answers." in here.text and "Change one project's" in here.text


def test_each_answer_can_be_changed(on_github, of_shop):
    here = of_shop(ProjectSettings())
    here.choose("Command that").write("make  'a  b'")
    seen = []
    for _ in range(4):
        here.choose("New worktrees")
        seen.append(value(here, "New worktrees get"))
    assert seen == ["dependencies and .env files", "nothing extra", ".env files", "dependencies"]
    here.choose("New worktrees", "Merging", "Save")

    assert load_project("shop") == ProjectSettings("files", "", "make  'a  b'", True, True, True)


def test_what_is_half_changed_in_setup_is_still_there_after(on_github, of_shop):
    here = Owner().choose("Something else", "Setup", "Permissions", "Change one", "shop", "Save")

    assert value(here, "Permissions") == "auto" and load_settings() == Settings("standin", "standin")


@pytest.mark.parametrize("how", ["esc", "Leave without saving"])
def test_leaving_a_projects_answers_saves_nothing(on_github, of_shop, how):
    here = of_shop().choose("New worktrees")
    here.panel.escape() if how == "esc" else here.choose(how)

    assert "Nothing was changed." in here.text and load_project("shop") == LOCAL


# Work that must stay on this laptop


def test_work_that_stays_may_leave_only_once_that_is_confirmed_and_saved(on_github, of_shop):
    here = of_shop().choose("Its work")
    assert "Let its work go to GitHub?" in here.text and "can't be taken back" in here.text
    assert here.here == "No, keep it here"

    here.panel.enter()
    assert value(here, "Its work") == "stays on this laptop"
    here.choose("Its work")
    here.panel.escape()
    assert value(here, "Its work") == "stays on this laptop"

    here.choose("Its work", "Yes, once I save")
    assert value(here, "Its work") == "goes to GitHub" and load_project("shop") == LOCAL
    here.choose("Save")
    assert load_project("shop").local_main == ""


@pytest.mark.parametrize("others", [
    ["New worktrees"], ["Command that"], ["Its main branch", "main"], ["Its main branch", "Back"],
])
def test_no_other_answer_lets_the_work_leave(on_github, of_shop, others):
    here = of_shop().choose(*others)
    if here.panel.draw().asks:
        here.write("")
    here.choose("Save")

    assert load_project("shop").local_main == "main"


def test_another_main_branch_can_be_chosen_and_esc_keeps_the_one_there_is(shop, of_shop, git):
    git("branch", "release", cwd=shop)
    here = of_shop().choose("Its main branch")
    assert here.here == "main"
    here.to("release")
    here.panel.escape()
    assert value(here, "Its main branch") == "main"

    here.choose("Its main branch", "release", "Save")

    assert load_project("shop").local_main == "release"


def test_without_a_known_main_branch_it_refuses_instead_of_letting_work_leave(shop, of_shop, git):
    git("switch", "--quiet", "--detach", cwd=shop)
    git("branch", "-m", "main", "trunk", cwd=shop)
    here = of_shop()
    assert value(here, "Its main branch") == "ae can't tell"

    here.choose("Save")

    assert "so nothing was saved. Choose it first." in here.text.replace("\n ", " ")
    assert load_project("shop") == LOCAL
    here.choose("Its main branch", "trunk", "Save")
    assert load_project("shop").local_main == "trunk"


def test_a_main_branch_that_is_gone_is_said(shop, of_shop, git):
    git("branch", "-m", "main", "trunk", cwd=shop)

    assert "Its main branch was main, which isn't there any more." in of_shop().text


def test_without_a_copy_elsewhere_its_work_can_only_stay(of_shop):
    here = of_shop().choose("Its work")

    assert "The only one, as it has no copy anywhere else" in here.text
    assert value(here, "Its work") == "stays on this laptop"


def test_work_that_may_leave_can_be_kept_here_and_then_the_owner_merges(on_github, of_shop):
    here = of_shop(ProjectSettings(lead_may_merge_small_fixes=True)).choose("Its work")
    assert value(here, "Merging") == "you approve every merge"

    here.choose("Merging", "Save")

    assert load_project("shop") == ProjectSettings(local_main="main")


def test_answers_changed_elsewhere_meanwhile_are_not_overwritten(on_github, of_shop):
    here = of_shop(ProjectSettings())
    save_project("shop", LOCAL)

    here.choose("New worktrees", "Save")

    assert load_project("shop") == LOCAL and "changed elsewhere" in here.text


def test_an_answer_saved_while_github_is_asked_is_not_overwritten(on_github, of_shop, gh):
    """The one that must never be lost: that its work stays here."""
    before = ProjectSettings("github", "a/b")
    here = of_shop(before).choose("New worktrees", "Save")
    stays = replace(before, local_main="main")

    def meanwhile(args, text):
        save_project("shop", stays)
        return github_repo()

    gh.when("api", "graphql", answer=meanwhile)
    here.choose("Yes, they may")

    assert load_project("shop") == stays and "changed elsewhere" in here.text


def test_after_a_project_was_saved_leaving_setup_does_not_say_nothing_was(on_github, of_shop):
    here = of_shop().choose("Its work", "Yes, once I save", "Save")
    here.panel.escape()

    assert "Nothing was changed" not in here.text
    assert "This laptop's settings weren't changed." in here.text


# Where its tickets live


def test_tickets_on_github_are_tried_and_agreed_to(on_github, of_shop, gh):
    here = of_shop(ProjectSettings()).choose("Its tickets")
    assert here.panel.frame.typed == "someone/shop"
    here.write("not a repo")
    assert "Give it as owner/name" in here.text
    here.write("someone/tickets")
    assert value(here, "Its tickets") == "GitHub Issues in someone/tickets"

    here.choose("Save")
    assert "May AI tools read and write issues in someone/tickets?" in here.text
    here.panel.enter()
    assert "Nothing is saved yet." in here.text and load_project("shop") == ProjectSettings()

    here.choose("Save", "Yes, they may")
    assert load_project("shop") == ProjectSettings("github", "someone/tickets")


def test_a_repo_that_became_public_since_the_yes_is_not_saved(on_github, of_shop, gh):
    here = of_shop(ProjectSettings()).choose("Its tickets").write("a/b").choose("Save")
    gh.when("api", "graphql", stdout=github_repo("PUBLIC"))

    here.choose("Yes, they may")

    assert load_project("shop") == ProjectSettings() and "has changed" in here.text


def test_github_that_does_not_work_says_why(on_github, of_shop, gh):
    gh.when("api", "graphql", code=4, stderr="not signed in")

    here = of_shop(ProjectSettings()).choose("Its tickets").write("a/b").choose("Save")

    assert "Not saved yet." in here.text and load_project("shop") == ProjectSettings()
    here.choose("Its tickets", "Save")
    assert "Saved shop's answers." in here.text


def test_tickets_on_github_are_not_left_behind_without_gh(on_github, of_shop, gh):
    gh.when("--version", code=1)
    gh.when("api", "graphql", code=1, stderr="no gh")
    before = ProjectSettings("github", "someone/tickets")

    here = of_shop(before).choose("Its tickets")
    assert "needs gh" in here.text
    here.choose("Merging", "Save")

    assert load_project("shop") == before and "Not saved yet." in here.text


# A new repo's other answers


def test_the_suggestions_can_be_changed_first_and_are_saved_with_the_answer(new_repo, terminal, git):
    git("remote", "add", "origin", "https://github.com/someone/old-maps.git", cwd=new_repo)
    here = Owner().choose("Start on a repo", "old-maps", "Change what's below")
    assert not [row for row in here.rows() if row.startswith("Its work")]
    here.choose("Command that").write("make").choose("Merging", "Save")

    assert load_project("old-maps") is None and terminal.opened == {}
    assert "saved once you say" in here.text and "Command that checks it    make" in here.text
    here.choose("Yes, through")

    assert load_project("old-maps") == ProjectSettings(
        check_command="make", lead_may_merge_small_fixes=True)
    assert opened(terminal) == ["old-maps-lead"]


def test_keeping_a_new_repo_here_keeps_its_branch_and_never_lets_the_lead_merge(new_repo, terminal, git):
    git("remote", "add", "origin", "https://github.com/someone/old-maps.git", cwd=new_repo)
    git("branch", "release", cwd=new_repo)
    here = Owner().choose("Start on a repo", "old-maps", "Change what's below", "Merging")

    here.choose("Its main branch", "release", "Save", "No, keep")

    assert load_project("old-maps") == ProjectSettings(local_main="release")


def test_a_new_repo_answered_elsewhere_meanwhile_is_not_overwritten(new_repo, terminal):
    here = Owner().choose("Start on a repo", "old-maps", "Change what's below", "New worktrees", "Save")
    save_project("old-maps", replace(LOCAL, check_command="make test"))

    here.choose("No, keep")

    assert load_project("old-maps") == replace(LOCAL, check_command="make test")
    assert "changed elsewhere" in here.text and terminal.opened == {}


def test_what_the_owner_reads_before_choosing_is_true_of_merging(new_repo, git):
    git("remote", "add", "origin", "https://github.com/someone/old-maps.git", cwd=new_repo)
    here = Owner().choose("Start on a repo", "old-maps").to("Yes, through")
    assert "You still approve every merge." in here.text

    here.choose("Change what's below", "Merging", "Save").to("Yes, through")

    assert "The lead merges small fixes without asking, and you approve the rest." in here.text
    assert "you still approve every merge" in here.to("No, keep").text


def test_leaving_the_suggestions_changes_none(new_repo):
    here = Owner().choose("Start on a repo", "old-maps", "Change what's below", "New worktrees")
    here.panel.escape()

    assert "Nothing was changed." in here.text
    assert "New worktrees get         dependencies\n" in here.text
    assert load_project("old-maps") is None


def test_after_a_lead_that_could_not_be_opened_changed_answers_count(new_repo, terminal, monkeypatch):
    monkeypatch.setattr(terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No.")))
    here = Owner().choose("Start on a repo", "old-maps", "No, keep")
    assert load_project("old-maps").check_command == ""

    here.choose("Change what's below", "Command that").write("make").choose("Save", "No, keep")

    assert load_project("old-maps") == ProjectSettings(check_command="make", local_main="main")


def test_no_page_is_wider_or_higher_than_the_window(on_github, of_shop, home):
    long = "~/" + "a-very-long-name/" * 20
    save_settings(Settings("standin", "standin", long))
    here = Owner(Overview(), (80, 20))
    looks = checks.look()
    here.panel.push(setup_pages.setup(here.panel, looks, load_settings(), lambda _: None))
    repo = projects.Repo(home, True, True, False, tuple(f"branch-{n}" for n in range(40)))
    answers = projects.Answers(True, "branch-1", ProjectSettings(check_command=long))
    here.panel.push(setup_pages.answers(here.panel, long, repo, answers, True, lambda _: None))
    here.choose("Its main branch")
    while len(here.panel.stack) > 1:
        for _ in here.rows():
            assert max(map(width, here.lines())) <= 79 and len(here.lines()) <= 20
            here.panel.move(1)
        here.panel.escape()


# Tickets a new repo already has on GitHub


CODE, BESIDE = "someone/old-maps", "someone/old-maps-tickets"
YES, NO = "Yes, through pull requests", "No, keep everything here"
MAY = f"May AI tools read and write issues in {BESIDE}?"


@pytest.fixture
def taking_on(new_repo, terminal, git, gh):
    """The page about a public repo whose tickets are in a private one beside it."""
    git("remote", "add", "origin", "https://github.com/someone/old-maps.git", cwd=new_repo)

    def begin(*repos, size=(80, 24)):
        on_github_now(gh, *(repos or (there(CODE, "PUBLIC"), there(BESIDE, open=41))))
        return Owner(size=size).choose("Start on a repo", "old-maps")

    return begin


def test_the_tickets_there_are_take_one_press_and_one_yes(taking_on, terminal):
    here = taking_on()
    assert """\
 Its tickets               GitHub Issues in someone/old-maps-tickets (41 open)
                           Files on this laptop, if its work stays here
""" in here.text

    here.choose(YES)
    assert MAY in here.text and here.here.startswith("No")  # as with any other permission
    assert load_project("old-maps") is None and terminal.opened == {}
    here.choose("Yes, they may")

    assert load_project("old-maps") == ProjectSettings("github", BESIDE)
    assert opened(terminal) == ["old-maps-lead"]


def test_no_to_that_question_keeps_them_in_files_and_goes_on(taking_on, terminal):
    taking_on().choose(YES, "No, keep its tickets in files")

    assert load_project("old-maps") == ProjectSettings() and opened(terminal) == ["old-maps-lead"]


def test_esc_from_that_question_saves_nothing(taking_on, terminal):
    here = taking_on().choose(YES)
    here.panel.escape()

    assert "May its work leave this laptop?" in here.text
    assert load_project("old-maps") is None and terminal.opened == {}


@pytest.mark.parametrize("first", [(), ("Change what's below", "New worktrees", "Save")])
def test_nothing_goes_to_github_if_the_work_stays(taking_on, first):
    here = taking_on().choose(*first)
    assert MAY not in here.text  # it's only asked once it's known that the work may leave

    here.choose(NO)

    kept = load_project("old-maps")
    assert (kept.tickets, kept.tickets_repo, kept.local_main) == ("files", "", "main")


def test_the_suggestion_goes_with_other_answers(taking_on):
    here = taking_on().choose("Change what's below", "Command that").write("make").choose("Save")
    assert "(41 open)" in here.text

    here.choose(YES, "Yes, they may")

    assert load_project("old-maps") == ProjectSettings("github", BESIDE, "make")


def test_files_can_be_chosen_instead_and_the_repo_found_is_offered_again(taking_on):
    here = taking_on().choose("Change what's below", "Its tickets")
    assert value(here, "Its tickets") == "files on this laptop"
    here.choose("Its tickets")
    assert here.panel.frame.typed == BESIDE
    here.panel.escape()

    here.choose("Save", YES)

    assert load_project("old-maps") == ProjectSettings()


def test_another_repo_can_be_chosen_and_is_agreed_to_once(taking_on, gh, terminal):
    here = taking_on().choose("Change what's below", "Its tickets", "Its tickets").write("someone/other")

    here.choose("Save", "Yes, they may", YES)

    assert load_project("old-maps") == ProjectSettings("github", "someone/other")
    assert opened(terminal) == ["old-maps-lead"]


def test_public_issues_are_mentioned_and_left_to_the_owner(taking_on):
    here = taking_on(there(CODE, "PUBLIC", open=12))
    said = " ".join(here.text.split())
    assert "Its tickets files on this laptop someone/old-maps has 12 open issues, but it's public" in said

    here.choose(YES)

    assert load_project("old-maps") == ProjectSettings()


def test_after_a_lead_that_did_not_open_the_yes_is_not_asked_again(taking_on, terminal, monkeypatch):
    with monkeypatch.context() as broken:
        broken.setattr(terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No room.")))
        here = taking_on().choose(YES, "Yes, they may")
    assert "No room." in here.text and load_project("old-maps").tickets == "github"

    here.choose(YES)

    assert opened(terminal) == ["old-maps-lead"]


def test_after_that_keeping_the_work_here_takes_its_tickets_back_too(taking_on, terminal, monkeypatch):
    with monkeypatch.context() as broken:
        broken.setattr(terminal, "open", lambda opening: (_ for _ in ()).throw(AeError("No room.")))
        here = taking_on().choose(YES, "Yes, they may")

    here.choose(NO)

    assert load_project("old-maps") == ProjectSettings(local_main="main")


def test_a_repo_that_became_public_meanwhile_is_not_agreed_to(taking_on, terminal, gh):
    here = taking_on().choose(YES)
    on_github_now(gh, there(BESIDE), visibility="PUBLIC")

    here.choose("Yes, they may")

    assert load_project("old-maps") is None and terminal.opened == {} and "has changed" in here.text
    here.choose(YES)
    assert "is public, so anyone can read its tickets" in here.text


def test_a_name_and_email_can_be_asked_for_after_that_yes(taking_on, terminal, nameless, new_repo, git):
    git("update-ref", "-d", "refs/heads/main", cwd=new_repo)
    here = taking_on().choose(YES, "Yes, they may")
    assert "What's your name?" in here.text

    here.write("Robin Finch").write("robin@users.noreply.github.com")

    assert load_project("old-maps") == ProjectSettings("github", BESIDE)
    assert opened(terminal) == ["old-maps-lead"]


def test_the_page_fits_with_what_was_found(taking_on):
    text = taking_on(size=(80, 20)).text

    assert "Merging" in text and "(more" not in text and "stays here\n" in text


def test_the_public_repo_that_was_mentioned_is_filled_in(taking_on):
    here = taking_on(there(CODE), there(BESIDE, "PUBLIC", open=5))
    here.choose("Change what's below", "Its tickets")
    assert here.panel.frame.typed == BESIDE

    here.write("someone/other")

    assert "public" not in here.text  # that was about the one it found


def test_github_that_stops_answering_after_the_suggestion_says_how_to_go_on(taking_on, terminal, gh):
    here = taking_on()
    gh.when("api", "graphql", code=1, stderr="error connecting")

    here.choose(YES)

    said = " ".join(here.text.split())
    assert "Nothing is saved yet. GitHub didn't do that: error connecting Try again, or" in said
    assert load_project("old-maps") is None and terminal.opened == {}
    here.choose("Change what's below", "Its tickets", "Save", YES)
    assert load_project("old-maps") == ProjectSettings() and opened(terminal) == ["old-maps-lead"]
