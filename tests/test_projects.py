"""The questions asked the first time a project is used."""

import json

import pytest

from ae import projects
from ae.errors import AeError
from ae.settings import ProjectSettings, load_project, project_path

DOWN, ENTER = "\x1b[B", "\r"
USUAL = ENTER * 4  # no check command, no .env, dependencies, no merging


def look(visibility="PRIVATE"):
    repository = {
        "visibility": visibility,
        "hasIssuesEnabled": True,
        "viewerPermission": "WRITE",
        "isArchived": False,
        "issues": {"nodes": [], "pageInfo": {"hasNextPage": False, "endCursor": None}},
    }
    return json.dumps({"data": {"repository": repository}})


@pytest.fixture(autouse=True)
def gh_answers(gh):
    gh.when("--version", stdout="gh version 2.90.0\n")
    gh.when("api", "graphql", stdout=look())


def test_enter_all_the_way_gives_the_careful_answers(owner_types):
    owner_types(USUAL, ENTER)

    assert projects.settings_for("shop") == ProjectSettings()
    assert load_project("shop") == ProjectSettings()


def test_each_answer_is_kept(owner_types):
    owner_types("make test", ENTER, "y", "n", "y", ENTER)

    projects.settings_for("shop")

    assert load_project("shop") == ProjectSettings(
        check_command="make test",
        copy_env_files=True,
        install_dependencies=False,
        lead_may_merge_small_fixes=True,
    )


def test_it_asks_only_once(owner_types):
    owner_types(USUAL, ENTER)
    first = projects.settings_for("shop")

    assert projects.settings_for("shop") == first


def test_stopping_part_way_saves_nothing(owner_types):
    owner_types(USUAL)

    with pytest.raises(KeyboardInterrupt):
        projects.settings_for("shop")

    assert not project_path("shop").exists()


def test_github_is_tested_and_agreed_to(owner_types, repo, git):
    git("remote", "add", "origin", "git@github.com:someone/shop.git", cwd=repo)
    owner_types(USUAL, DOWN, ENTER, "-tickets", ENTER, "y")

    projects.settings_for("shop")

    assert load_project("shop").tickets == "github"
    assert load_project("shop").tickets_repo == "someone/shop-tickets"


def test_saying_no_to_github_asks_again(owner_types, capsys):
    owner_types(USUAL, DOWN, ENTER, "someone/shop", ENTER, "n", ENTER)

    assert projects.settings_for("shop").tickets == "files"
    assert "weren't chosen" in capsys.readouterr().out


def test_github_that_does_not_work_says_why_and_asks_again(owner_types, gh, capsys):
    gh.when("api", "graphql", code=4, stderr="not signed in")
    owner_types(USUAL, DOWN, ENTER, "someone/shop", ENTER, ENTER)

    assert projects.settings_for("shop").tickets == "files"
    assert "sign" in capsys.readouterr().out


def test_without_gh_nothing_about_github_is_asked(owner_types, gh, capsys):
    gh.when("--version", code=1)
    owner_types(ENTER * 3)

    assert projects.settings_for("shop") == ProjectSettings()
    assert "you open PRs and confirm squash merges by hand" in capsys.readouterr().out


def test_an_agent_is_not_asked(gh):
    with pytest.raises(AeError) as refusal:
        projects.settings_for("shop")

    assert "owner" in refusal.value.next_step
    assert gh.calls == []


@pytest.mark.parametrize(
    ("remote", "suggested"),
    [
        ("git@github.com:someone/shop.git", "someone/shop"),
        ("https://github.com/someone/shop.site", "someone/shop.site"),
        ("https://github.com/someone/shop.git/", "someone/shop"),
        ("https://example.com/someone/shop.git", ""),
    ],
)
def test_the_repo_suggested_is_where_the_code_is(repo, git, remote, suggested):
    git("remote", "add", "origin", remote, cwd=repo)

    assert projects._origin("shop") == suggested


def test_no_repo_is_suggested_without_a_remote(repo):
    assert projects._origin("shop") == ""
