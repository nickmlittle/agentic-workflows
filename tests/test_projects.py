"""The questions asked the first time a project is used."""

import json

import pytest

from ae import projects
from ae.errors import AeError
from ae.settings import ProjectSettings, load_project, project_path, save_project, settings_path

UP, DOWN, ENTER = "\x1b[A", "\x1b[B", "\r"
USUAL = ENTER * 5  # not only on this laptop, no check command, no .env, dependencies, no merging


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


@pytest.fixture(autouse=True)
def shared(repo, git):
    """A repo with an `origin`, unless a test takes it away."""
    git("remote", "add", "origin", "https://example.com/someone/shop.git", cwd=repo)


@pytest.fixture
def unshared(shared, repo, git):
    git("remote", "remove", "origin", cwd=repo)


def test_enter_all_the_way_gives_the_careful_answers(owner_types):
    owner_types(USUAL, ENTER)

    assert projects.settings_for("shop") == ProjectSettings()
    assert load_project("shop") == ProjectSettings()


def test_each_answer_is_kept(owner_types):
    owner_types("n", "make test", ENTER, "y", "n", "y", ENTER)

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
    git("remote", "set-url", "origin", "git@github.com:someone/shop.git", cwd=repo)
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
    owner_types(ENTER * 4)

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
    git("remote", "set-url", "origin", remote, cwd=repo)

    assert projects._origin(repo) == suggested


def test_no_repo_is_suggested_without_a_remote(unshared, repo):
    assert projects._origin(repo) == ""


# Keeping the work on this laptop


def test_staying_on_the_laptop_is_suggested_without_an_origin(unshared, owner_types, capsys):
    owner_types(ENTER * 5, ENTER)  # yes, main, no check command, no .env, dependencies

    assert projects.settings_for("shop") == ProjectSettings(local_main="main")
    assert load_project("shop").local_main == "main"
    assert "no remote called origin" in capsys.readouterr().out


def test_it_can_be_chosen_with_an_origin(owner_types):
    owner_types("y", ENTER * 4, ENTER)

    assert projects.settings_for("shop") == ProjectSettings(local_main="main")


def test_the_owner_can_say_no_without_an_origin(unshared, owner_types):
    owner_types("n", ENTER * 4, ENTER)

    assert projects.settings_for("shop") == ProjectSettings()


def test_the_main_branch_must_be_there(unshared, owner_types, repo, git):
    git("branch", "release", cwd=repo)
    owner_types(ENTER, "x", ENTER, "\x7f" * 5, "release", ENTER, ENTER * 3, ENTER)

    assert projects.settings_for("shop").local_main == "release"


@pytest.mark.parametrize(
    ("names", "remembered", "suggested"),
    [
        (["main", "mine"], "", "main"),
        (["master", "mine"], "", "master"),
        (["trunk"], "", "trunk"),
        (["main", "trunk", "mine"], "trunk", "trunk"),
        (["main", "mine"], "trunk", "main"),  # origin's, which isn't on this laptop
    ],
)
def test_the_main_branch_suggested(repo, git, names, remembered, suggested):
    """The last name is the one checked out."""
    git("branch", "-m", names[0], cwd=repo)
    for name in names[1:]:
        git("switch", "-c", name, cwd=repo)
    if remembered:
        git("symbolic-ref", "refs/remotes/origin/HEAD", f"refs/remotes/origin/{remembered}", cwd=repo)

    assert projects._likely_main(repo) == suggested


def test_a_repo_without_commits_can_be_set_up(home, git, owner_types):
    empty = home / "Projects" / "new"
    empty.mkdir()
    git("init", "-b", "main", cwd=empty)
    owner_types(ENTER * 5, ENTER)

    assert projects.settings_for("new").local_main == "main"


def test_without_gh_nothing_is_said_about_pull_requests(unshared, owner_types, gh, capsys):
    gh.when("--version", code=1)
    owner_types(ENTER * 5)

    projects.settings_for("shop")

    assert "PRs" not in capsys.readouterr().out


# `ae setup <project>`


def test_ae_setup_asks_about_a_project(ae, unshared, owner_types):
    owner_types(ENTER * 5, ENTER)

    result = ae("setup", "shop")

    assert result.exit_code == 0, result.stderr
    assert load_project("shop").local_main == "main"
    assert not settings_path().exists()


@pytest.mark.parametrize(
    ("before", "keys"),
    [
        (ProjectSettings("github", "someone/tickets", "make", True, False, True), ENTER * 7 + "y"),
        (ProjectSettings(check_command="make", copy_env_files=True, local_main="release"), ENTER * 6),
    ],
)
def test_asking_again_fills_in_the_answers(ae, owner_types, repo, git, before, keys):
    git("branch", "release", cwd=repo)
    save_project("shop", before)
    owner_types(keys)

    result = ae("setup", "shop")

    assert result.exit_code == 0, result.stderr
    assert load_project("shop") == before


def test_a_main_branch_that_was_renamed_is_not_suggested(ae, owner_types, repo, git):
    git("branch", "-m", "trunk", cwd=repo)
    save_project("shop", ProjectSettings(local_main="main"))
    owner_types(ENTER * 6)

    ae("setup", "shop")

    assert load_project("shop").local_main == "trunk"


def test_an_answer_can_be_changed(ae, owner_types):
    save_project("shop", ProjectSettings("github", "someone/tickets", "make", True))
    owner_types("y", ENTER * 4, UP, ENTER)

    ae("setup", "shop")

    assert load_project("shop") == ProjectSettings("files", "", "make", True, local_main="main")


def test_tickets_on_github_are_not_left_behind_when_gh_is_gone(ae, owner_types, gh):
    before = ProjectSettings("github", "someone/tickets")
    save_project("shop", before)
    gh.when("--version", code=1)
    gh.when("api", "graphql", code=1, stderr="no gh")
    owner_types(ENTER * 5)

    result = ae("setup", "shop")

    assert result.exit_code == 1
    assert load_project("shop") == before


@pytest.mark.parametrize("args", [["shop"], ["shop", "--defaults"]], ids=" ".join)
def test_ae_setup_leaves_a_project_to_its_owner(ae, args):
    result = ae("setup", *args)

    assert result.exit_code == 1
    assert "owner" in result.stderr
    assert load_project("shop") is None


def test_ae_setup_refuses_what_is_not_a_project(ae, owner_types):
    result = ae("setup", "nothing")

    assert result.exit_code == 1
    assert "isn't a repo" in result.stderr


# Taking on a repo from the panel, with one question


def test_one_with_an_origin_may_share_its_work_or_not():
    found = projects.look_at("shop")

    assert (found.shared, found.on_github, found.empty) == (True, False, False)
    assert projects.suggest(found, stays=True) == ProjectSettings(local_main="main")
    assert projects.suggest(found, stays=False) == ProjectSettings()


def test_one_on_github_says_so(repo, git):
    git("remote", "set-url", "origin", "git@github.com:someone/shop.git", cwd=repo)

    assert projects.look_at("shop").on_github


def test_without_an_origin_its_work_stays_whatever_is_asked(unshared):
    found = projects.look_at("shop")

    assert not found.shared
    assert projects.suggest(found, stays=False) == ProjectSettings(local_main="main")


def test_taking_one_on_saves_the_answer_and_contacts_nobody(gh):
    settings = projects.take_on("shop", stays=True)

    assert load_project("shop") == settings == ProjectSettings(local_main="main")
    assert gh.calls == []


def test_one_with_no_commits_gets_its_first_as_it_is_taken_on(home, git):
    folder = home / "Projects" / "new"
    folder.mkdir()
    git("init", "--quiet", "-b", "trunk", cwd=folder)
    assert projects.look_at("new").empty

    projects.take_on("new", stays=True)

    assert load_project("new").local_main == "trunk"
    assert git("rev-list", "--count", "trunk", cwd=folder) == "1"


def test_the_other_answers_given_meanwhile_are_kept():
    save_project("shop", ProjectSettings(check_command="make"))

    assert projects.take_on("shop", stays=False) == ProjectSettings(check_command="make")


@pytest.mark.parametrize("first", [True, False])
def test_the_last_answer_counts_when_the_first_got_no_further(first):
    """Such as when the lead couldn't be opened, and the owner thinks again."""
    projects.take_on("shop", stays=first)

    projects.take_on("shop", stays=not first)

    assert load_project("shop") == ProjectSettings(local_main="" if first else "main")


def test_work_that_must_stay_is_never_saved_as_work_that_may_be_pushed(repo, git):
    """Without a main branch it would be, and here nothing says which one is."""
    git("switch", "--quiet", "--detach", cwd=repo)
    git("branch", "-m", "main", "trunk", cwd=repo)

    with pytest.raises(AeError, match="main branch"):
        projects.take_on("shop", stays=True)

    assert load_project("shop") is None
