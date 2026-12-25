"""What an agent is told when it's opened."""

import pytest
from standins import StandInTool

from ae import briefing, settings, tools
from ae.errors import AeError
from ae.settings import Choice, ProjectSettings, Settings, ToolSettings


@pytest.fixture
def tool(standin_tool):
    return standin_tool


def tell(tool, role, ticket="14"):
    return briefing.first_message(tool, "shop", role, ticket)


@pytest.mark.parametrize("role", ["developer", "designer", "reviewer"])
def test_each_role_is_told_its_ticket_and_where_its_instructions_are(tool, role):
    said = tell(tool, role)

    assert f"the {role} for ticket 14 of shop" in said
    assert str(tool.skill_folder / "ae-lead" / f"{role}.md") in said


def test_the_lead_starts_the_skill_itself(tool):
    said = tell(tool, "lead", "")

    assert said.startswith("/ae-lead ")
    assert "the lead of shop" in said


@pytest.mark.parametrize("role", ["developer", "designer", "reviewer"])
def test_without_a_ticket_an_agent_waits_for_the_lead(tool, role):
    said = tell(tool, role, "")

    assert f"the {role} for shop" in said
    assert "no ticket" in said


@pytest.mark.parametrize("role", ["lead", "developer", "designer", "reviewer"])
def test_it_is_one_line_whatever_the_settings_hold(tool, role):
    settings.save_project("shop", ProjectSettings(check_command="npm test\nnpm run lint"))

    assert len(tell(tool, role).splitlines()) == 1


def test_how_the_work_is_checked(tool):
    assert "no command that checks the work" in tell(tool, "developer")

    settings.save_project("shop", ProjectSettings(check_command="npm test"))

    assert "`npm test`" in tell(tool, "developer")
    assert "`npm test`" in tell(tool, "reviewer")
    assert "`npm test`" in tell(tool, "lead", "")


def test_checks_on_several_lines_stay_separate_commands(tool):
    settings.save_project("shop", ProjectSettings(check_command="npm test\n\n npm run lint\n"))

    assert "`npm test`, then `npm run lint`" in tell(tool, "developer")


def test_the_projects_notes(tool):
    path = settings.project_notes_path("shop")
    assert str(path) in tell(tool, "lead", "")  # which may write them
    assert str(path) not in tell(tool, "developer")

    path.parent.mkdir(parents=True)
    path.write_text("One database.", encoding="utf-8")

    assert str(path) in tell(tool, "developer")


def test_a_lead_knows_where_its_handover_goes(tool):
    where = str(settings.handover_path("shop"))

    assert where in tell(tool, "lead", "")
    assert where not in tell(tool, "developer")


@pytest.mark.parametrize("latest", [True, False])
def test_a_lead_that_takes_over_reads_it_and_waits(tool, latest):
    handover = briefing.Handover(written=0, is_latest=latest)

    said = briefing.first_message(tool, "shop", "lead", handover=handover)

    assert "read it first" in said and "wait for the owner's answer" in said
    assert "where things stand" not in said
    assert ("go by the tickets" in said) != latest
    assert len(said.splitlines()) == 1


def test_what_the_owner_wants_is_the_answer_it_would_wait_for(tool):
    handover = briefing.Handover(written=0, is_latest=True)

    said = briefing.first_message(tool, "shop", "lead", about="Mend it", handover=handover)

    assert "read it first" in said and "start with this: Mend it" in said
    assert "wait for" not in said


def test_who_approves_merges(tool):
    everything = "The owner approves every merge"
    assert everything in tell(tool, "lead", "")

    settings.save_project("shop", ProjectSettings(lead_may_merge_small_fixes=True))

    said = tell(tool, "lead", "")
    assert everything not in said and "small fixes" in said


@pytest.mark.parametrize("role", ["lead", "developer", "designer", "reviewer"])
def test_whether_the_work_stays_on_this_laptop(tool, role):
    assert "stays on this laptop" not in tell(tool, role)

    settings.save_project("shop", ProjectSettings(local_main="trunk"))

    said = tell(tool, role)
    assert "The work stays on this laptop" in said and "Push nothing" in said
    assert "`trunk`" in said


def test_the_owner_approves_every_merge_on_the_laptop(tool):
    settings.save_project(
        "shop", ProjectSettings(local_main="main", lead_may_merge_small_fixes=True)
    )

    said = tell(tool, "lead", "")
    assert "The owner approves every merge" in said and "small fixes" not in said


def test_how_many_agents_at_once(tool):
    settings.save_settings(Settings(agents_at_once=5))

    assert "5 developers and designers" in tell(tool, "lead", "")


def test_who_reviews(tool, monkeypatch):
    reviews = ToolSettings(reviews=Choice("large", "high"))
    settings.save_settings(Settings(tools={"standin": reviews}))

    said = tell(tool, "developer")
    assert "Start your own reviewer" in said
    assert "the model large" in said and "high effort" in said

    monkeypatch.setattr(tool, "cannot", {tools.OWN_REVIEWER: "Use ae open."}, raising=False)
    said = tell(tool, "developer")
    assert "Start your own reviewer" not in said
    assert "Open one with `ae open`" in said


def test_a_reviewers_usual_model_and_effort_are_not_named(tool):
    settings.save_settings(Settings(tools={"standin": ToolSettings(reviews=Choice())}))

    said = tell(tool, "developer")
    assert "Start your own reviewer." in said


def test_no_agent_starts_without_its_instructions():
    with pytest.raises(AeError) as refusal:
        tell(StandInTool(), "developer")
    assert "ae setup" in refusal.value.next_step
