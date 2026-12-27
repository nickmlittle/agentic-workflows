"""Tidy up in a small window: a number for each choice, and a page for each worktree.

Real git, as in `test_tidy_up.py`, and the stand-in lead dev of `test_lead_dev.py`.
"""

from types import SimpleNamespace

import pytest
from test_lead_dev import CAN_GO, COPY, dev, imports, one_at_a_time, shop  # noqa: F401
from test_panel import hear, opened, quick_hands, terminal  # noqa: F401
from test_phone import SIZES, choose, fits, flat, number_of, numbers, press
from test_tidy_up import (  # noqa: F401
    branches,
    commit,
    github,
    new_repo,
    new_tree,
    several,
    squash,
    task,
    tidy_up,
)

from ae import agents, tidy_pages

pytestmark = pytest.mark.old

SMALL = pytest.mark.parametrize("size", SIZES, ids=str)


@SMALL
def test_the_merged_ones_go_with_one_choice_and_a_yes(new_repo, new_tree, squash, git, size):  # noqa: F811
    repo = new_repo("shop")
    trees = [new_tree(repo, name, pushed=True) for name in ("one", "two", "three")]
    for number, tree in enumerate(trees[:2], start=5):
        squash(tree, number)
    here = fits(tidy_up(size))

    here = fits(choose(here, "Delete the 2 merged ones"))
    assert "shop one" in here.text and "shop two" in here.text and "three" not in here.text
    assert "All of it is merged, so nothing is lost." in flat(here)
    assert all(tree.exists() for tree in trees)
    choose(here, "Delete these 2")

    assert [tree.exists() for tree in trees] == [False, False, True]
    assert branches(git, repo) == ["main", "three"]
    assert "Deleted 2 worktrees." in flat(fits(here))


@SMALL
@pytest.mark.parametrize("event, many, says", [
    ("finished", 1, "Its agent is done, and closes too."),
    ("finished", 2, "One has an agent that is done, and closes too."),
    ("lost", 1, "ae can't tell what its agent is doing, and closes it too."),
])
def test_an_agent_that_closes_with_a_merged_one_is_named_first(
    task, new_tree, squash, git, commit, size, event, many, says  # noqa: F811
):
    commit(task, "login.txt")
    git("push", "-q", "-u", "origin", "HEAD", cwd=task)
    squash(task, 5)
    if many == 2:
        squash(new_tree(task.with_name("shop"), "other", pushed=True), 6)
    hear("shop-fix-login", "finished")
    if event == "lost":
        with agents.changing("shop-fix-login") as agent:
            agent.status = "unknown"

    here = fits(choose(tidy_up(size), "Delete the "))

    assert says in flat(here)
    assert agents.get("shop-fix-login").status != "stopped"


@pytest.mark.parametrize("doing, says", [
    ([["done"], ["ready"], []], "2 agents there are done, and close too."),
    ([["done"], ["unknown"]], "ae can't tell what every agent there is doing, and closes them too."),
    ([["done"], ["stopped"]], "One has an agent that is done, and closes too."),
    ([["stopped"], []], ""),
])
def test_which_agents_close_with_several(doing, says):
    some = [SimpleNamespace(agents=[("shop-one", one, 0.0) for one in each]) for each in doing]

    assert tidy_pages._who_closes(some) == says


def test_going_back_deletes_nothing(new_repo, new_tree, squash):  # noqa: F811
    tree = new_tree(new_repo("shop"), "one", pushed=True)
    squash(tree, 5)

    here = choose(tidy_up((38, 20)), "Delete the merged one", "Back, and delete nothing")

    assert tree.exists() and "shop one" in here.text


@SMALL
def test_each_worktree_has_a_page_that_says_what_would_happen(several, git, size):  # noqa: F811
    here = tidy_up(size)
    for name, says in {
        "done": ("Merged as #7.", "Deleting it takes its folder and its branch"),
        "empty": ("Nothing in it yet.", "its empty branch"),
        "begun": ("Not merged.", "Its branch is kept, with 1 commit."),
        "risky": ("Not merged.", "1 file would be lost, as no commit has it:", "notes.txt, new",
                  "Delete it, and lose the 1 file"),
    }.items():
        choose(here, f"shop {name}")
        fits(here)
        assert all(one in flat(here) for one in says), here.text
        press(here, 0)
    assert all(tree.exists() for tree in several.values())

    choose(here, "shop begun")
    assert [one.split("/")[0] for _, one in sorted(numbers(here).items())] == ["back", "go", "ask"]
    choose(here, "Delete it")

    assert not several["begun"].exists() and "begun" in branches(git, several["done"])
    assert "Deleted shop begun. Its branch is kept, with 1 commit." in flat(here)


def test_one_that_would_lose_something_says_so_in_the_choice(several):  # noqa: F811
    here = choose(tidy_up((45, 20)), "shop risky")
    ids = set(numbers(here).values())
    assert "Delete it, and lose the 1 file" in here.text

    choose(here, "Delete it, and lose")

    assert not several["risky"].exists() and "go/the 1 file/False" in ids


@SMALL
def test_the_lead_dev_reads_them_and_its_fix_is_a_choice(shop, dev, git, size):  # noqa: F811
    here = choose(tidy_up(size), "Ask a lead dev about all 4")
    assert "The lead dev is done. It thinks 1 can go, and suggests a fix for 3." in flat(here)
    assert "tick" not in here.text
    here.panel.move(0)
    fits(here)
    assert "Lead dev: can go" in here.text and "Ask the lead dev again" in here.text

    fits(choose(here, "shop cards"))
    assert 'Lead dev: "The start of using a card."' in flat(here)
    assert "To its branch. Nothing is pushed" in here.text
    assert "The repo's own commit checks don't run." in flat(here)
    choose(here, "Commit its 2 files")

    assert "Committed the 2 files to the branch cards. It can go now." in flat(here)
    assert git("status", "--porcelain", cwd=shop["cards"]) == "" and shop["cards"].exists()
    here.panel.move(0)
    assert "Its branch is kept, with 2 commits." in flat(fits(here))
    # Ticked unseen, they'd be a surprise once the window is large again.
    assert here.panel.kept["lead dev"].listing.ticked == set()


@SMALL
def test_an_env_file_that_differs_says_in_which_setting(shop, size):  # noqa: F811
    here = fits(choose(tidy_up(size), "shop units"))

    assert "UPLOADS" in here.text and "hush" not in here.text


def test_one_can_be_read_by_itself(imports, dev, one_at_a_time):  # noqa: F811
    dev.answers["18-import"] = COPY
    here = choose(tidy_up((38, 20)), "recipe-box 18-import")
    assert "KEY" not in here.text and ".env.local" in here.text
    go_on = one_at_a_time(here)
    choose(here, "Ask a lead dev how to keep it")
    assert "The lead dev is reading it..." in fits(here).text

    go_on()

    assert "Only its .env.local isn't in recipe-box yet." in flat(fits(here))
    choose(here, "Copy .env.local to recipe-box")
    assert (imports.with_name("recipe-box") / ".env.local").exists() and imports.exists()
    here.panel.move(0)
    choose(here, "Delete it")
    assert not imports.exists()


@pytest.mark.parametrize("size", [(45, 20), (38, 20), (38, 14)], ids=str)
@pytest.mark.parametrize("many", [1, 2, 6, 9, 30])
@pytest.mark.parametrize("env", [".env.local", "apps/web/.env.local"])
def test_an_env_file_is_named_however_many_other_files_would_be_lost(
    new_repo, new_tree, github, size, many, env  # noqa: F811
):
    tree = new_tree(new_repo("shop"), "cards")
    (tree / env).parent.mkdir(parents=True, exist_ok=True)
    (tree / env).write_text("KEY=hush\n", encoding="utf-8")
    for number in range(many):
        (tree / f"file-{number:02}.txt").write_text("x", encoding="utf-8")

    here = fits(choose(tidy_up(size), "shop cards"))

    lines = here.lines()
    page = flat(here)
    files = f"{many} uncommitted file{'s' if many > 1 else ''}"
    assert f"This would be lost: {files} and {env}." in page
    assert ("has no folder apps," in page) == ("apps" in env)
    # Things are counted, and not lines.
    named = sum(line.strip().startswith("file-") for line in lines)
    env_too = any(line.startswith(f"   {env}"[:12]) for line in lines)
    more = [line for line in lines if " more file" in line]
    if more:
        assert int(more[0].split()[1]) == many + 1 - named - env_too
    else:
        assert named in (0, many)


@SMALL
def test_an_env_file_is_named_with_an_agent_at_work_too(task, size):  # noqa: F811
    for number in range(9):
        (task / f"file-{number}.txt").write_text("x", encoding="utf-8")
    (task / ".env.local").write_text("KEY=hush\n", encoding="utf-8")
    hear("shop-fix-login", "asked")

    here = fits(choose(tidy_up(size), "shop fix-login"))

    assert "This would be lost: 9 uncommitted files and .env.local." in flat(here)
    assert "loses what it hasn't committed" in flat(here)


@pytest.mark.parametrize("size", [*SIZES, (80, 24)], ids=str)
def test_a_merged_one_whose_file_may_go_is_not_said_to_lose_nothing(shop, dev, squash, size):  # noqa: F811
    (shop["done"] / "notes.txt").write_text("x", encoding="utf-8")
    dev.answers["done"] = {"says": "fix", "files": "let go", "long": "A leftover."}
    here = tidy_up(size)
    if size[0] < 80:
        choose(here, "Ask a lead dev about all 4", "shop done", "Let go of its new file")
        here.panel.move(0)
        assert "with its new file" in flat(here)
        press(here, 0)
        assert "merged one" not in here.text and shop["done"].exists()
        return
    here.to("shop  done").panel.press("a")
    here.panel.press("f")
    here.choose("shop  done").to("Delete the one ticked")
    assert "nothing is lost" not in here.text
    here.panel.enter()
    assert "its new file goes too" in flat(here) and shop["done"].exists()


def test_what_it_said_is_forgotten_when_it_is_asked_again(imports, dev):  # noqa: F811
    dev.answers["18-import"] = COPY
    here = choose(tidy_up((38, 20)), "Ask a lead dev about it")
    dev.answers["18-import"] = {**CAN_GO, "says": "your call", "long": "Ask who wrote it."}

    choose(here, "Ask the lead dev again", "recipe-box 18-import")

    assert dev.asked == ["18-import"] * 2 and "Ask who wrote it." in here.text


def test_it_can_be_stopped(shop, dev, one_at_a_time):  # noqa: F811
    here = tidy_up((38, 20))
    one_at_a_time(here)
    choose(here, "Ask a lead dev about all 4", "Stop the lead dev")

    assert "Stopped the lead dev." in here.text and "tick" not in here.text


@SMALL
def test_an_agent_at_work_can_be_gone_to_or_closed(task, terminal, commit, size):  # noqa: F811
    commit(task, "a.txt")
    hear("shop-fix-login", "asked")
    here = fits(choose(tidy_up(size), "shop fix-login"))
    assert "Its agent is still working there." in flat(here)
    assert "loses what it hasn't committed" in flat(here)

    choose(here, "Go to its agent")
    assert terminal.focused == agents.get("shop-fix-login").window and "Keep it" in here.text

    choose(here, "Close its agent, and delete it")
    assert not task.exists() and opened(terminal) == []


@SMALL
def test_one_that_cannot_go_safely_says_why_and_offers_no_way_to(new_repo, new_tree, github, git, size):  # noqa: F811
    tree = new_tree(new_repo("shop"), "one")
    git("worktree", "lock", str(tree), cwd=tree)

    here = fits(choose(tidy_up(size), "shop one"))

    assert "ae can't delete it safely." in flat(here) and "Delete it" not in here.text


@SMALL
def test_many_with_long_names_fit_and_all_can_be_reached(new_repo, new_tree, github, size):  # noqa: F811
    repo, found = new_repo("community-orchestra-planner"), set()
    for number in range(12):
        tree = new_tree(repo, f"claude/{number}-let-players-swap-parts", commits=0)
        for name in range(20 if number % 2 else 0):
            (tree / f"修理{name}-of-a-rather-long-name.txt").write_text("x", encoding="utf-8")
    here = tidy_up(size)
    while True:
        fits(here)
        rows = {number: one for number, one in numbers(here).items() if "orchestra" in one}
        found |= set(rows.values())
        press(here, next(iter(rows)))
        assert "Keep it" in fits(here).text
        press(here, 0)
        if "The first ones again" in here.text:
            break
        press(here, max(numbers(here)))
    assert len(found) == 12, found
    choose(here, "The first ones again")
    assert "The next 5, of 7 more" in here.text and "claude/" in here.text


def test_nothing_there_and_a_folder_it_cannot_look_at(home, terminal, new_repo, github):  # noqa: F811
    here = tidy_up((38, 20))
    assert "There's nothing left to delete." in fits(here).text
    assert number_of(here, "Look again") == "1"
    choose(here, "Look again")
    assert "There's nothing left to delete." in here.text


def test_the_page_of_one_that_is_gone_says_so(several):  # noqa: F811
    here = choose(tidy_up((38, 20)), "shop begun")
    here.panel.kept["lead dev"].listing.there.clear()

    assert "It isn't there any more." in fits(here).text


def test_on_the_mac_it_is_as_it_was(several):  # noqa: F811
    here = tidy_up()

    assert "[ ] shop  done" in here.text and "d delete" in here.text
    here.choose("shop  done")
    assert "[x] shop  done" in here.text
