"""What ae calls a piece of work's branch and folder, from words that anyone may have written."""

import pytest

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
    assert _name({"ticket": "14", "title": title}) == name
    assert len(name) <= LONGEST_NAME and can_be_named(name)
