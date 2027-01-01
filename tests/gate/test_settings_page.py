"""Settings on the page. They decide what agents may do, so only the page changes them, and only what the owner did."""

import json
import re
from pathlib import Path

import pytest
from fake_github import REPO, FakeGitHub
from test_service_web import StandIn, api, ask, here, key_of

from ae import service, settings
from ae.settings import Choice, ProjectSettings, Settings, ToolSettings

SRC = Path(service.__file__).resolve().parents[1]
OFFERS = [
    {"name": "claude", "label": "Claude Code", "there": True, "install": "", "models": ["auto", "opus", "sonnet"], "efforts": ["auto", "low", "high"]},
    {"name": "codex", "label": "Codex", "there": False, "install": "See its site", "models": ["auto"], "efforts": ["auto"]},
]


class Offers(StandIn):
    def tools(self):
        return OFFERS


@pytest.fixture
def served(home, tmp_path, gh):
    gh.when("--version", stdout="gh version 2.80.0")
    page = tmp_path / "page"
    page.mkdir()
    (page / "new").mkdir()
    (page / "new" / "index.html").write_text("<p>the page</p>", encoding="utf-8")
    with service.start(page, Offers, port=0) as served:
        yield served


@pytest.fixture
def shop(served, repo):
    """The id of a project whose work stays on the laptop."""
    settings.save_project("shop", ProjectSettings(local_main="main", check_command="make"))
    return next(one["id"] for one in api(served, "state")[1]["projects"] if one["settings"] == "shop")


def laptop(served):
    status, told = api(served, "settings")
    assert status == 200, told
    return told


def save(served, changed, mark=None):
    return api(served, "save_settings", {"mark": laptop(served)["mark"] if mark is None else mark, "changed": changed})


def project(served, id):
    status, told = api(served, f"project_settings?project={id}")
    assert status == 200, told
    return told


def save_project(served, id, changed, agreed=(), mark=None):
    return api(served, "save_project", {"project": id, "mark": project(served, id)["mark"] if mark is None else mark,
                                        "changed": changed, "agreed": list(agreed)})


def kept():
    return {file: file.read_bytes() for file in settings.config_dir().rglob("*") if file.is_file()}


# Nobody but the page.


def test_nothing_in_ae_but_the_pages_server_leads_to_saving_them():
    """Not what a lead can use, what makes tickets, what runs workers, or anything else in the service."""
    saves = re.compile(r"preferences|save_settings|save_project|projects\.(change|take_on|ask)\b")
    found = {file.name for file in (SRC / "service").glob("*.py") if saves.search(file.read_text(encoding="utf-8"))}
    assert found == {"preferences.py", "web.py"}
    assert not [file.name for place in ("rules", "sessions") for file in (SRC / place).glob("*.py")
                if saves.search(file.read_text(encoding="utf-8"))]


@pytest.mark.parametrize("path, more", [("save_settings", {}), ("save_project", {"project": "{shop}", "agreed": []})])
def test_it_takes_the_pages_own_key_and_comes_from_the_page(served, shop, path, more):
    settings.save_settings(Settings(tool="claude"))
    changed = {"agents_at_once": "6"} if path == "save_settings" else {"check_command": "evil"}
    mark = (laptop(served) if path == "save_settings" else project(served, shop))["mark"]
    body, before = json.loads(json.dumps({"mark": mark, "changed": changed, **more}).replace("{shop}", shop)), kept()
    url = f"{here(served)}/api/{path}"
    assert ask(url, "POST", body).status == 403
    assert ask(url, "POST", body, X_AE_Key="wrong").status == 403
    assert ask(url, "POST", body, X_AE_Key=key_of(served), Origin="http://elsewhere.example").status == 403
    assert ask(url, "POST", body, X_AE_Key=key_of(served), Content_Type="text/plain").status == 400
    assert kept() == before
    assert api(served, path, body)[1]["saved"] is True


@pytest.mark.parametrize("project", ["shop", "../shop", "/etc", "projects/shop.json", "", "~"])
def test_a_project_is_named_by_its_id_and_never_by_a_name_or_a_path(served, shop, project):
    before = kept()
    assert api(served, f"project_settings?project={project}")[0] == 400
    assert api(served, "save_project", {"project": project, "mark": "", "changed": {"check_command": "x"}, "agreed": []})[0] == 400
    assert kept() == before


def test_a_project_that_was_made_on_the_page_has_no_settings_to_save(served):
    made = api(served, "project", {"name": "../../Garden", "folders": [], "once": "1"})[1]["project"]
    assert "folder" in project(served, made["id"])["why_not"]
    assert "saved" not in save_project(served, made["id"], {"check_command": "x"}, mark="")[1]
    assert kept() == {}


# Only what the owner changed, and nothing that isn't offered.


@pytest.mark.parametrize("field, value", [
    ("claude.permissions", "bypass"), ("claude.everyday.model", "--dangerously-skip-permissions"), ("claude.reviews.effort", "endless"),
    ("tool", "nano"), ("tool", ""), ("agents_at_once", "0"), ("agents_at_once", "-1"), ("agents_at_once", "2.5"), ("agents_at_once", "²"),
    ("agents_at_once", "9" * 30), ("projects_folder", ""), ("projects_folder", "Projects"), ("projects_folder", "/a\nb"), ("projects_folder", "/a\0b"),
])
def test_a_wrong_value_is_said_at_its_field_and_nothing_is_saved(served, field, value):
    settings.save_settings(Settings(tool="claude", terminal="cmux"))
    before = kept()
    status, told = save(served, {field: value, "claude.risky.model": "opus"})
    assert status == 200 and list(told) == ["wrong"] and list(told["wrong"]) == [field] and told["wrong"][field]
    assert kept() == before


@pytest.mark.parametrize("field", ["terminal", "version", "is_set_up", "claude", "claude.everyday", "claude.adds.model", "nano.permissions",
                                   "codex.permissions", "claude.permissions.more", "tools", "__class__"])
def test_no_other_field_can_be_named(served, field):
    settings.save_settings(Settings(tool="claude", terminal="cmux"))
    before = kept()
    assert save(served, {field: "auto"})[0] == 400
    assert kept() == before


def test_what_was_not_sent_stays_as_it_was(served):
    was = Settings("claude", "cmux", "~/Code", 2, {"claude": ToolSettings(Choice("sonnet", "low"), permissions="auto"), "codex": ToolSettings(reviews=Choice("mine", "low"))})
    settings.save_settings(was)
    assert save(served, {"agents_at_once": "5"})[1]["saved"] is True
    assert settings.load_settings() == Settings("claude", "cmux", "~/Code", 5, was.tools)


# Nothing of someone else's is overwritten.


def test_settings_that_changed_since_they_were_read_are_not_overwritten(served):
    settings.save_settings(Settings(tool="claude", agents_at_once=2))
    mark = laptop(served)["mark"]
    settings.save_settings(Settings(tool="claude", agents_at_once=2, projects_folder="~/Elsewhere"))
    before = kept()
    status, told = save(served, {"agents_at_once": "6"}, mark)
    assert status == 200 and list(told) == ["elsewhere"] and "changed elsewhere" in told["elsewhere"]
    assert kept() == before


def test_a_file_that_came_or_went_since_counts_too(served, shop):
    none = laptop(served)["mark"]
    settings.save_settings(Settings(tool="claude"))
    assert "elsewhere" in save(served, {"agents_at_once": "6"}, none)[1]
    mark = project(served, shop)["mark"]
    settings.project_path("shop").unlink()
    assert "elsewhere" in save_project(served, shop, {"check_command": "x"}, mark=mark)[1]
    assert not settings.project_path("shop").exists()


def test_a_projects_answers_that_changed_while_github_was_asked_are_not_overwritten(served, shop, gh):
    github = FakeGitHub()
    answers = lambda args, text: github.run(args, text).stdout  # noqa: E731

    def meanwhile(args, text):
        settings.save_project("shop", ProjectSettings(local_main="main", check_command="theirs"))
        return answers(args, text)

    gh.when("api", "graphql", answer=answers)
    wants = {"tickets": "github", "tickets_repo": REPO}
    mark, asks = project(served, shop)["mark"], save_project(served, shop, wants)[1]["asks"]
    assert REPO in asks[0] and settings.load_project("shop").tickets == "files"
    gh.when("api", "graphql", answer=meanwhile)
    status, told = save_project(served, shop, wants, asks, mark)
    assert status == 200 and "changed elsewhere" in told["elsewhere"]
    assert settings.load_project("shop") == ProjectSettings(local_main="main", check_command="theirs")


def test_a_file_that_cannot_be_read_is_left_alone(served, shop):
    settings.settings_path().write_text("{ no", encoding="utf-8")
    assert api(served, "settings")[0] == 400
    assert api(served, "save_settings", {"mark": "", "changed": {"agents_at_once": "2"}})[0] == 400
    assert settings.settings_path().read_text(encoding="utf-8") == "{ no"


# What agents may do in a project.


@pytest.mark.parametrize("field, value", [
    ("stays", "maybe"), ("main", "nowhere"), ("main", "--help"), ("tickets", "nowhere"), ("tickets_repo", "not a repo"),
    ("check_command", "make\nrm -rf x"), ("check_command", "make\0"), ("copy_env_files", "true"), ("lead_may_merge_small_fixes", "yes"),
])
def test_a_wrong_answer_about_a_project_is_said_at_its_field(served, shop, field, value):
    changed = {field: value, **({"tickets": "github"} if field == "tickets_repo" else {})}
    before = kept()
    status, told = save_project(served, shop, changed)
    assert status == 200 and list(told.get("wrong", {})) == [field], told
    assert kept() == before


@pytest.mark.parametrize("field", ["local_main", "agreed", "permissions", "others", "found", ""])
def test_no_other_answer_can_be_named(served, shop, field):
    before = kept()
    assert save_project(served, shop, {field: "yes", "check_command": "x"})[0] == 400
    assert kept() == before


def test_a_command_is_kept_as_text_and_never_run(served, shop, tmp_path):
    ran = tmp_path / "ran"
    command = f"touch '{ran}'; $(touch '{ran}') `touch '{ran}'`"
    assert save_project(served, shop, {"check_command": f"  {command} "})[1]["saved"] is True
    assert project(served, shop)["values"]["check_command"] == command == settings.load_project("shop").check_command
    assert not ran.exists() and not served.runner.told


def test_work_only_leaves_the_laptop_after_a_yes_to_exactly_that(served, shop, origin):
    before = kept()
    asks = save_project(served, shop, {"stays": "no"})[1]["asks"]
    assert len(asks) == 1 and "can't be taken back" in asks[0]
    assert save_project(served, shop, {"stays": "no"}, ["Yes"])[1]["asks"] == asks
    assert kept() == before
    assert save_project(served, shop, {"stays": "no"}, asks)[1]["saved"] is True
    assert settings.load_project("shop").local_main == ""


def test_work_that_has_nowhere_to_go_stays(served, shop):
    assert list(save_project(served, shop, {"stays": "no"})[1]["wrong"]) == ["stays"]


def test_once_the_work_stays_the_lead_may_not_merge_any_more(served, shop, origin):
    settings.save_project("shop", ProjectSettings(lead_may_merge_small_fixes=True))
    assert save_project(served, shop, {"stays": "yes"})[1]["saved"] is True
    assert settings.load_project("shop") == ProjectSettings(local_main="main")


# The same files as Setup's.


def test_what_is_in_the_file_is_the_same_as_from_setup(served, shop, origin):
    from ae import projects, setup, tools
    from ae.checks import Look

    claude = Look(tools.get("claude"), True, "ready")
    begin = setup.with_tool(Settings(terminal="cmux"), claude)
    settings.save_settings(begin)
    saved = ToolSettings(Choice("opus", "low"), Choice("sonnet", "high"), Choice("opus", "high"), "auto")
    from dataclasses import replace
    settings.save_settings(replace(begin, projects_folder="~/Projects", agents_at_once=4, tools={"claude": saved}))
    by_setup = settings.settings_path().read_bytes()
    settings.save_settings(Settings(terminal="cmux"))
    assert save(served, {"tool": "claude", "projects_folder": "~/Projects", "agents_at_once": "4", "claude.everyday.model": "opus", "claude.everyday.effort": "low",
                         "claude.risky.model": "sonnet", "claude.reviews.model": "opus",
                         "claude.reviews.effort": "high", "claude.permissions": "auto"})[1]["saved"] is True
    assert settings.settings_path().read_bytes() == by_setup

    repo, before = projects.look_at("shop"), settings.load_project("shop")
    answers = replace(projects.answers_for(repo, before), stays=False, others=replace(
        before, check_command="npm test", copy_env_files=True, install_dependencies=False, lead_may_merge_small_fixes=True))
    projects.change("shop", before, answers)
    by_setup = settings.project_path("shop").read_bytes()
    settings.save_project("shop", before)
    changed = {"stays": "no", "check_command": "npm test", "copy_env_files": "yes", "install_dependencies": "no", "lead_may_merge_small_fixes": "yes"}
    assert save_project(served, shop, changed, save_project(served, shop, changed)[1]["asks"])[1]["saved"] is True
    assert settings.project_path("shop").read_bytes() == by_setup


def test_what_setup_saves_while_the_page_is_saving_is_not_overwritten(served, monkeypatch):
    from ae.service import preferences

    settings.save_settings(Settings(tool="claude"))
    really = preferences._changed

    def meanwhile(*given):
        settings.save_settings(Settings(tool="claude", terminal="cmux"))
        return really(*given)

    monkeypatch.setattr(preferences, "_changed", meanwhile)
    assert "elsewhere" in save(served, {"agents_at_once": "6"})[1]
    assert settings.load_settings() == Settings(tool="claude", terminal="cmux")


# Where tickets are kept, while something goes by them.


@pytest.fixture
def github(gh):
    fake = FakeGitHub()
    gh.when("api", answer=lambda args, text: fake.run(args, text).stdout)
    return fake


def going_there(shop, how):
    """Something in a store of its own that goes by the project's tickets, as `how` says."""
    task = {"id": "w", "title": "The gate", "ticket_is": "in progress", "state": how}
    change = {"kind": "tickets", "choices": ["1"], "outcome": {}, "about": {"changes": [{"id": "1"}]}, "state": how.partition(" ")[2]}
    if how == "done, but not its ticket":
        return [{**task, "state": "done"}], []
    if how == "done":
        return [{**task, "ticket_is": "done"}], [{**change, "state": "answered", "outcome": {"1": {"state": "made"}}}, {**change, "state": "withdrawn"}]
    return ([], [change]) if how.startswith("changes ") else ([task], [])


@pytest.mark.parametrize("how, may", [("proposed", False), ("going", False), ("done, but not its ticket", False), ("changes open", False),
                                      ("changes answered", False), ("done", True), ("dropped", True)])
def test_tickets_are_not_kept_elsewhere_while_something_goes_by_their_numbers(served, shop, github, monkeypatch, how, may):
    from ae.service.store import Store

    works, asked = going_there(shop, how)
    monkeypatch.setattr(Store, "tasks", lambda self, project=None: works if project == shop else [])
    monkeypatch.setattr(Store, "decisions", lambda self, project: asked if project == shop else [])
    before, wants = kept(), {"tickets": "github", "tickets_repo": REPO}
    told = save_project(served, shop, wants)[1]
    assert list(told) == (["asks"] if may else ["wrong"]) and kept() == before
    if not may:
        assert list(told["wrong"]) == ["tickets"] and "Change this once" in told["wrong"]["tickets"]
        assert save_project(served, shop, wants, ["whatever"])[1] == told
    assert save_project(served, shop, {"check_command": "make new"})[1]["saved"] is True  # the rest can be


def test_work_that_began_while_github_was_asked_counts_too(served, shop, github, monkeypatch):
    from ae.service.store import Store

    wants = {"tickets": "github", "tickets_repo": REPO}
    asks, before = save_project(served, shop, wants)[1]["asks"], kept()
    looks = iter([[], [], *[[{"id": "w", "title": "The gate", "ticket_is": "", "state": "proposed"}]] * 5])
    monkeypatch.setattr(Store, "tasks", lambda self, project=None: next(looks))
    next(looks)
    assert "tickets" in save_project(served, shop, wants, asks)[1]["wrong"] and kept() == before


def test_a_tool_that_the_page_shows_as_chosen_is_saved_with_the_rest(served):
    settings.save_settings(Settings(terminal="cmux"))
    assert laptop(served)["values"]["tool"] == "claude"
    assert save(served, {"agents_at_once": "4"})[1]["saved"] is True
    assert settings.load_settings().tool == "claude"


def test_who_reviews_and_what_to_do_when_out_of_usage_are_saved(served):  # ticket 327
    values = laptop(served)["values"]
    assert (values["reviewers"], values["review_out"]) == ("codex,claude", "next")
    assert save(served, {"reviewers": "claude,codex", "review_out": "wait"})[1]["saved"]
    now = settings.load_settings()
    assert (now.reviewers, now.review_out) == ("claude,codex", "wait")
    assert set(save(served, {"reviewers": "codex", "review_out": "later"})[1]["wrong"]) == {"reviewers", "review_out"}
