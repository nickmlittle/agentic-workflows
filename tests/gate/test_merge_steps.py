"""The steps of a merge on the page, after ae was gone in the middle of one and for one that happens by itself."""

import pytest
from outside import on_main
from test_merges_by_itself import rips
from test_page_rules import NODE
from test_service_progress import steps

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


def test_ae_killed_while_github_checks_shows_what_was_cut_off_and_then_goes_on(world):
    world.at("merge", "github")
    world.answer("merge", "yes")
    world.ends("before", "pr", "merge")
    world.comes_back()
    was = steps(world)
    assert was["main"][0] == "done" and was["pull request"][0] == "done" and was["github"][0] == "done"
    assert was["merge"][0] == "halfway" and was["tidy"][0] == "waiting"
    world.goes_on()
    world.is_merged_once(world.work.stages[-1]["sha"])


def test_one_that_merges_by_itself_looks_at_main_first_and_never_says_that_it_asks(world, github):
    world.at("agreed", "github")
    rips(world)
    seen = []
    github.each_look = [lambda: seen.append(steps(world))]
    github.rollup = [on_main("SUCCESS")]
    world.answer("work", "yes")
    world.goes_on()
    assert seen and "yes" not in seen[0] and list(seen[0])[-4:] == ["pull request", "github", "merge", "tidy"]
    assert seen[0]["look at main"][0] == "done"
