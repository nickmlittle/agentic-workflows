"""What ae calls a piece of work's branch and folder, from words that anyone may have written."""

import pytest

from ae.rules import workflow
from ae.service.merging import LONGEST_NAME, _name
from ae.worktrees import can_be_named


@pytest.mark.parametrize("title, name", [
    ("Make the header blue", "14-make-the-header-blue"),
    ("Réparer l'écran", "14-réparer-l-écran"),
    ("修理", "14-修理"),
    ("../../main: a/b\\c", "14-main-a-b-c"),
    ("--force", "14-force"),
    ("Ends with a dot.lock", "14-ends-with-a-dot-lock"),
    ("CON", "14-con"),  # by itself Windows would take it for a device
    ("x" * 300, "14"),
    ("!?", "14"),
])
def test_whatever_a_ticket_is_called_its_work_can_have_a_branch_and_a_folder(title, name):
    assert _name({"ticket": "14", "title": title, "workflow": []}) == name
    assert len(name) <= LONGEST_NAME and can_be_named(name)


@pytest.mark.parametrize("ticket, title, name", [
    ("14", "The list", "14-the-list-design"), ("", "The list", "design-the-list"), ("", "修理", "design-修理"),
    ("", "../../main", "design-main"), ("", "!?", "design"), ("", "CON", "design-con"), ("14", "x" * 300, "14-design"),
])
def test_a_designers_has_another_one_than_what_is_built_for_that_ticket(ticket, title, name):
    assert _name({"ticket": ticket, "title": title, "workflow": [{"role": workflow.DESIGNER}], "agreed": {"count": 1}}) == name
    assert len(name) <= LONGEST_NAME and can_be_named(name)


def test_the_next_version_has_a_branch_of_its_own():
    made = {"ticket": "14", "title": "The list", "workflow": [{"role": workflow.DESIGNER}]}
    names = [_name({**made, "agreed": {"count": 1, **more}}) for more in ({}, {"change": {"version": 2}}, {"change": {"version": 12}})]
    assert names == ["14-the-list-design", "14-the-list-design-v2", "14-the-list-design-v12"]
    assert len(_name({**made, "title": "x" * 20 + " y" * 60, "agreed": {"count": 1, "change": {"version": 12}}})) <= LONGEST_NAME + len("-design-v12")
