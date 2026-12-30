"""What has to be there before an agent begins."""

import patience
import pytest
from merging_tools import engine, here  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401
from simulated_leads import Simulated

from ae import settings
from ae.errors import AeError
from ae.service.leads import Leads
from ae.service.store import Store


@pytest.mark.git
def test_without_a_name_for_git_nothing_is_made(here, nameless, git, repo):  # noqa: F811
    """Or an agent would work, and couldn't commit any of it."""
    here.go("place None")
    before = git("branch", "--list", cwd=repo)
    with pytest.raises(AeError, match="name"):
        here.merging.place(here.task)
    assert not here.folder.exists() and git("branch", "--list", cwd=repo) == before


def test_a_lead_is_told_where_the_projects_notes_are_and_may_read_them(home):
    (home / "Projects" / "shop").mkdir(parents=True)
    settings.save_settings(settings.Settings(projects_folder=str(home / "Projects")))
    settings.save_project("shop", settings.ProjectSettings())
    store, tool = Store(home / "service" / "ae.db"), Simulated()
    leads = Leads(store, lambda name: tool)
    try:
        store.know(["shop"])
        chat = store.new_chat(store.state()["projects"][-1]["id"])["id"]
        store.say(chat, "Beans?", "")
        leads.said(chat)
        asked = patience.until(lambda: store.state()["decisions"], what="The question whether it trusts the folder")[-1]
        leads.answered(store.answer(asked["id"], ["yes"]))
        start = patience.until(lambda: tool.opened, what="The lead")[-1].start
        notes = settings.project_notes_path("shop")
        assert str(notes) in start.instructions and notes in start.limits.may_read
    finally:
        leads.close()
        store.close()
