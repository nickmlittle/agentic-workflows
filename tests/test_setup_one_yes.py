"""One yes sets a project up, and a picture of its app is what comes of it (ticket 349, from the signed-off drawing 303).

The sign-off's examples are in the names. The browser is a stand-in: what goes into it is in `test_looking.py`.
"""

import pytest
from outside import commit, ran  # noqa: F401
from team_tools import office  # noqa: F401
from test_service_team import chat  # noqa: F401
from trying_tools import OFFER, desk, tries  # noqa: F401

from ae import settings
from ae.rules import decisions, switch
from ae.service import app_of

APP = {"page_command": "python3 demo.py", "page_address": "http://127.0.0.1:8000/", "page_files": "demo.py, web",
       "page_setup": "npm ci"}


def yes(desk, about):
    asked = desk.store.offer(desk.chat, about)["id"]
    desk.store.answer(asked, ["yes"])
    return asked


def test_the_one_question_holds_how_the_app_starts_and_what_the_browser_gets(desk):  # noqa: F811
    asked = desk.store.offer(desk.chat, {**OFFER, **APP})
    assert asked["question"] == "Set up shop?"
    assert [one["label"] for one in asked["options"]] == ["Yes, set it up", "No, leave it off"]
    assert all(asked["about"][name] == APP[name] for name in APP)


def test_where_work_is_already_on_only_the_app_is_asked(desk):  # noqa: F811
    yes(desk, OFFER)
    assert desk.store.offer(desk.chat, {**OFFER, **APP})["question"] == "Let agents see shop's app?"


def test_a_project_with_no_screen_is_not_asked_about_one(desk):  # noqa: F811
    assert desk.store.offer(desk.chat, OFFER)["question"] == "Have work in shop built from this page?"


def test_a_changed_start_command_isnt_used_until_youve_said_yes_to_it(desk, repo):  # noqa: F811
    project = desk.store.project_of(desk.chat)
    yes(desk, {**OFFER, **APP})
    changed = desk.store.offer(desk.chat, {**OFFER, **APP, "page_command": "python3 preview.py"})
    assert changed["question"] == "Start shop's app the new way?"
    assert changed["about"]["was"] == {"page_command": APP["page_command"], "page_files": APP["page_files"]}
    assert app_of.app(desk.store, project)[0].page_command == APP["page_command"]
    desk.store.answer(changed["id"], ["no"])
    assert app_of.app(desk.store, project)[0].page_command == APP["page_command"]
    again = desk.store.offer(desk.chat, {**OFFER, **APP, "page_command": "python3 preview.py"})
    desk.store.answer(again["id"], ["yes"])
    assert app_of.app(desk.store, project)[0].page_command == "python3 preview.py"


def test_what_was_typed_in_settings_before_still_counts_until_a_yes_covers_the_app(desk, repo):  # noqa: F811
    project = {**desk.store.project_of(desk.chat), "settings": "shop"}
    settings.save_settings(settings.Settings(projects_folder=str(repo.parent)))
    settings.save_project("shop", settings.ProjectSettings(local_main="main", page_command="old", page_files="a"))
    yes(desk, OFFER)
    assert app_of.app(desk.store, project)[0].page_command == "old"
    yes(desk, {**OFFER, **APP})
    assert app_of.app(desk.store, project)[0].page_command == APP["page_command"]


@pytest.mark.parametrize("about, why", [
    ({"page_command": "run", "page_address": "", "page_files": "a"}, "address"),
    ({"page_command": "run", "page_address": "http://127.0.0.1:8000/", "page_files": ""}, "files"),
    ({"page_command": "a\nb", "page_address": "http://127.0.0.1:8000/", "page_files": "a"}, "one line"),
])
def test_half_an_app_is_not_asked(about, why):
    assert why in switch.why_not_offered({**OFFER, **about})


# The try: a new project is set up with one yes and you see its picture, without typing a command.


class Camera:
    """Stands in for the container images and the browser."""

    def __init__(self, **came):
        self.came, self.asked = {"state": "passed", "task": "setup-x", "picture": "p.png", **came}, []

    def __call__(self, decision, about, folder, step, stop):
        step("fetching")
        step("picture")
        self.asked.append((about["page_command"], about["page_files"], folder.name))
        return self.came


def test_a_new_project_is_set_up_with_one_yes_and_you_see_its_picture(desk, ran):  # noqa: F811
    camera = Camera()
    desk.trials.see = camera
    asked, how = tries(desk, **APP)
    assert how["state"] == "passed"
    assert desk.store.decision(asked)["outcome"]["see"] == camera.came
    assert camera.asked == [("python3 demo.py", "demo.py, web", "shop")]


def test_an_app_that_wont_start_is_said_and_can_be_tried_again(desk, ran):  # noqa: F811
    camera = Camera(state="failed", kind="nostart", why="Its page didn't start.", picture="")
    desk.trials.see = camera
    asked, how = tries(desk, **APP)
    assert how["state"] == "passed"  # the checks are a matter of their own
    assert desk.store.decision(asked)["outcome"]["see"]["why"] == "Its page didn't start."
    ran.commands.clear()
    camera.came = {"state": "passed", "task": "setup-x", "picture": "p.png"}
    desk.trials.again(asked)
    desk.trials.join()
    assert desk.store.decision(asked)["outcome"]["see"]["state"] == "passed"
    assert not ran.commands  # the checks had passed, so only the app is tried again


def test_a_project_with_nothing_to_run_but_an_app_is_still_pictured(desk, ran):  # noqa: F811
    camera = Camera()
    desk.trials.see = camera
    asked = yes(desk, {**OFFER, "checks": "", **APP})
    desk.trials.begin(asked)
    desk.trials.join()
    assert desk.store.decision(asked)["outcome"]["see"]["state"] == "passed"
    assert decisions.tried(desk.store.decision(asked)) == decisions.PASSED


# What the lead offers: the owner types none of it.


def test_the_lead_offers_how_the_app_starts_and_their_own_data_is_called_out(office, chat, repo):  # noqa: F811
    (repo / "demo.py").write_text("print()")
    (repo / "rooms.db").write_text("made up")
    lead = office.lead(chat)
    worked, said = lead.uses("offer_work", checks="make check", setup="", lands="laptop", run="python3 demo.py",
                             port=8000, files="demo.py, rooms.db")
    assert worked, said
    about = office.question("switch")["about"]
    assert about["page_address"] == "http://127.0.0.1:8000/" and about["page_command"] == "python3 demo.py"
    assert about["own"] == ["demo.py", "rooms.db"]
    worked, said = lead.uses("offer_work", checks="make check", setup="", lands="laptop", run="x", files="a")
    assert not worked and "address" in said


# What the review found.


def test_another_folder_never_borrows_the_apps_settings(desk, repo):  # noqa: F811
    project = {**desk.store.project_of(desk.chat), "settings": "shop"}
    settings.save_settings(settings.Settings(projects_folder=str(repo.parent)))
    settings.save_project("shop", settings.ProjectSettings(local_main="main", page_command="old", page_files="a"))
    assert app_of.app(desk.store, project, "api") == (settings.ProjectSettings(), None)


def test_an_open_look_goes_by_the_yes_that_counts_now(desk, repo):  # noqa: F811
    project = desk.store.project_of(desk.chat)
    yes(desk, {**OFFER, **APP})
    now = app_of.held(desk.store, project)
    assert now()[0] == APP["page_command"]
    yes(desk, {**OFFER, **APP, "page_files": "web"})
    assert now()[2] == ["web"]
