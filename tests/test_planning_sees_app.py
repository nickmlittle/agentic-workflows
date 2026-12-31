"""The check as planning starts, and the plan that waits for it (ticket 350, from the signed-off drawing 303).

The sign-off's examples are in the names. The browser is a stand-in: what goes into it is in `test_looking.py`.
"""

import pytest
from outside import commit, ran  # noqa: F401
from team_tools import office  # noqa: F401
from test_service_team import chat  # noqa: F401
from trying_tools import OFFER, desk, tries  # noqa: F401

from ae.errors import AeError
from ae.rules import decisions
from ae.service import looking
from test_setup_one_yes import APP, Camera, yes

FAILS = {"state": "failed", "kind": "nostart", "why": "The app didn't start: nothing answered on port 8000.", "task": "", "picture": ""}
PLAN = {"outcome": "Sale prices show.", "hours": 1, "tickets": [{"ticket": "1"}]}


@pytest.fixture(autouse=True)
def pictures_can_be_taken(monkeypatch):
    """As on a Mac with Docker, whatever these tests run on."""
    monkeypatch.setattr(looking, "never", lambda: False)


def planning(office, chat, camera, **about):
    """A project whose app a yes set up, and a lead that begins to plan in it."""
    office.team.works.trials.see = camera
    lead = office.lead(chat)
    worked, said = lead.uses("offer_work", checks="make check", setup="", lands="laptop", **about)
    assert worked, said
    asked = office.question("switch")
    office.answer(asked, ["yes"])
    office.team.works.trials.join()
    camera.asked.clear()
    return lead, asked["id"]


def plans(office, lead, **given):
    worked, said = lead.uses("plan", **{**PLAN, **given})
    assert worked, said
    office.team.works.trials.join()
    return said


def seen(office, decision):
    return office.store.decision(decision)["outcome"]["see"]


APP_GIVEN = {"run": "python3 demo.py", "port": 8000, "files": "demo.py"}


def test_the_app_is_pictured_again_when_planning_starts_once_each_session(office, chat, ran):  # noqa: F811
    camera = Camera()
    lead, asked = planning(office, chat, camera, **APP_GIVEN)
    plans(office, lead)
    plans(office, lead, hours=2)
    assert len(camera.asked) == 1
    assert seen(office, asked)["planning"] == chat and seen(office, asked)["state"] == "passed"


def test_if_the_app_wont_start_the_plan_cant_be_agreed_and_it_says_why_and_lets_you_try_again(office, chat, ran):  # noqa: F811
    camera = Camera()
    lead, asked = planning(office, chat, camera, **APP_GIVEN)
    camera.came = FAILS
    plans(office, lead)
    assert seen(office, asked)["why"] == FAILS["why"]
    question = office.question(decisions.PLAN)
    with pytest.raises(AeError, match="can't see"):
        office.store.answer(question["id"], ["yes"])
    worked, said = lead.uses("plan")
    assert FAILS["why"] in said
    camera.came = {"state": "passed", "task": "setup-x", "picture": "p.png"}
    office.team.works.trials.again(asked)
    office.team.works.trials.join()
    assert seen(office, asked)["planning"] == chat  # it stays the planning check's
    office.store.answer(question["id"], ["yes"])


def test_not_now_can_be_answered_while_the_app_cant_be_seen(office, chat, ran):  # noqa: F811
    camera = Camera()
    lead, _ = planning(office, chat, camera, **APP_GIVEN)
    camera.came = FAILS
    plans(office, lead)
    office.store.answer(office.question(decisions.PLAN)["id"], ["no"])


def test_on_your_work_laptop_it_warns_you_and_lets_planning_carry_on(office, chat, ran):  # noqa: F811
    camera = Camera()
    lead, asked = planning(office, chat, camera, **APP_GIVEN)
    camera.came = {"state": decisions.CANT, "why": looking.NOT_HERE}
    plans(office, lead)
    assert seen(office, asked)["state"] == decisions.CANT and seen(office, asked)["planning"]
    office.store.answer(office.question(decisions.PLAN)["id"], ["yes"])


def test_a_project_with_no_screen_plans_normally_and_is_asked_when_its_first_screen_appears(office, chat, ran):  # noqa: F811
    camera = Camera()
    lead, _ = planning(office, chat, camera)
    said = plans(office, lead)
    assert not camera.asked and "offer it with `offer_work`" in said
    office.store.answer(office.question(decisions.PLAN)["id"], ["yes"])
    worked, told = lead.uses("offer_work", checks="make check", setup="", lands="laptop", **APP_GIVEN)
    assert worked, told
    assert office.question("switch")["question"] == "Let agents see Shop's app?".replace("Shop", office.question("switch")["about"]["repo"])


def test_a_plan_waits_while_the_apps_first_picture_is_taken_or_its_question_is_open(desk):  # noqa: F811
    project = desk.store.project_of(desk.chat)["id"]
    asked = desk.store.offer(desk.chat, {**OFFER, **APP})["id"]
    assert "Set up shop?" in desk.store.why_plan_waits(project)
    desk.store.answer(asked, ["yes"])
    assert "checking" in desk.store.why_plan_waits(project)  # nothing has tried it yet
    desk.store.outcome(asked, "see", {"state": "passed"})
    assert desk.store.why_plan_waits(project) == ""
    desk.store.offer(desk.chat, {**OFFER, **APP, "page_command": "python3 preview.py"})
    assert "new way" in desk.store.why_plan_waits(project)


def test_a_question_about_checks_alone_holds_no_plan(desk):  # noqa: F811
    project = desk.store.project_of(desk.chat)["id"]
    asked = yes(desk, {**OFFER, **APP})
    desk.store.outcome(asked, "see", {"state": "passed"})
    desk.store.offer(desk.chat, {**OFFER, **APP, "checks": "make all"})
    assert desk.store.why_plan_waits(project) == ""


def test_an_open_question_holds_nothing_on_a_laptop_that_cant_take_pictures(desk, monkeypatch):  # noqa: F811
    monkeypatch.setattr(looking, "never", lambda: True)
    desk.store.offer(desk.chat, {**OFFER, **APP})
    assert desk.store.why_plan_waits(desk.store.project_of(desk.chat)["id"]) == ""


def test_now_says_that_planning_waits_and_the_plans_card_says_why(office, chat, ran):  # noqa: F811
    from ae.service import now

    camera = Camera()
    lead, _ = planning(office, chat, camera, **APP_GIVEN)
    camera.came = FAILS
    plans(office, lead)
    got = now.answer(office.store)
    assert [one["state"] for one in got["seeing"]] == ["failed"]
    assert "can't see" in next(one for one in got["waits"] if one["kind"] == decisions.PLAN)["held"]


# What the review found.


def test_try_again_pressed_while_the_check_is_still_finishing_runs_once_more(office, chat, ran):  # noqa: F811
    camera = Camera()
    lead, asked = planning(office, chat, camera, **APP_GIVEN)
    trials = office.team.works.trials
    camera.came = FAILS

    def over(yes, ended=trials._over):  # not reached before the worker lets go
        ended(yes)

    def presses(decision, about, folder, step, stop, taken=camera.__call__):
        came = taken(decision, about, folder, step, stop)
        if len(camera.asked) == 1:  # the failure is on record and the worker still has its place
            office.store.outcome(decision, "see", {**came, "planning": chat})
            camera.came = {"state": "passed", "task": "setup-x", "picture": "p.png"}
            trials.again(decision)
            return {"state": decisions.TRYING}
        return came

    trials.see = presses
    plans(office, lead)
    office.until(lambda: seen(office, asked)["state"] == "passed", "the second picture")


def test_a_laptop_that_cant_take_pictures_holds_nothing_even_before_the_check_has_run(desk, monkeypatch):  # noqa: F811
    monkeypatch.setattr(looking, "never", lambda: True)
    yes(desk, {**OFFER, **APP})
    assert desk.store.why_plan_waits(desk.store.project_of(desk.chat)["id"]) == ""


def test_the_no_screen_line_is_for_a_project_that_has_no_app_also_in_its_settings(office, chat, ran):  # noqa: F811
    from ae.service import now

    camera = Camera()
    planning(office, chat, camera)
    assert now.answer(office.store)["noscreen"] == [office.store.state()["projects"][0]["id"]]
