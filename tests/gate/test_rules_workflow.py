"""What can happen next to a piece of work, and what's refused whoever asks."""

import copy
import dataclasses

import pytest

from ae.errors import AeError
from ae.rules import flows
from ae.rules import workflow as rules

pytestmark = pytest.mark.usefixtures("asks_first")

AGREED = {
    "what": "The gate shuts by itself.", "right": ["Let go of it, and it shuts."], "checks": "make check",
    "repo": "garden", "into": "main", "lands": "laptop",
}
AGENTS = {
    "builder": {"tool": "claude", "model": "big", "effort": "high"},
    "reviewer": {"tool": "codex", "model": "auto", "effort": "auto"},
}


def commit(number):
    return f"{number:040x}"


BASE, ONE, TWO, THREE = (commit(number) for number in range(4))


def switched_on(agreed):
    """The owner's yes to building in this project, with the checks tried."""
    return {"id": "on", "about": {"setup": "", "network": False, **agreed}, "outcome": {"try": {"state": "passed"}}}


class Made:
    """A piece of work as rows. It checks nothing, so it can also be wrong."""

    def __init__(self, agreed=AGREED, approved=True):
        self.task = {
            "id": "t", "project": "p", "ticket": "14", "title": "The gate", "agreed": copy.deepcopy(agreed), "workflow": rules.plan(AGENTS),
            "version": 1, "state": rules.PROPOSED, "held": "", "base": BASE, "worktree": "w", "branch": "b", "tidied": "",
        }
        self.stages = [
            {"id": plan["name"], "name": plan["name"], "plan": plan, "place": place, "state": rules.WAITING,
             "sha": None, "skipped_by": None, "added_by": None, "tried_from": 0, "version": 1}
            for place, plan in enumerate(self.task["workflow"], 1)
        ]
        self.attempts, self.evidence, self.findings, self.decisions = [], [], [], []
        self.switch = switched_on(self.task["agreed"])
        if approved:
            self.answered("work", ["yes"])

    @property
    def work(self):
        return rules.Work(
            self.task, self.stages, self.attempts, self.evidence, self.findings, self.decisions, self.switch)

    @property
    def stage(self):
        return self.work.stage

    @property
    def next(self):
        step = rules.next_step(self.work)
        return step.do, step.stage

    def answered(self, kind, choices, **more):
        about = rules.about(self.work, kind)
        self.decisions.append({"id": f"d{len(self.decisions)}", "kind": kind, "state": "answered",
                               "choices": choices, "about": copy.deepcopy(about), "words": "", **more})
        return self.decisions[-1]

    def began(self, sha=None, session=None, **more):
        self.task["state"] = rules.GOING
        stage = self.stage
        stage["state"] = rules.GOING
        number = len(self.attempts) + 1
        self.attempts.append({
            "id": f"a{number}", "stage": stage["id"], "number": number,
            "role": stage["plan"]["role"], "tool": stage["plan"]["tool"],
            "sha": sha or self.work.sha, "state": rules.GOING, "how": "", "why": "", "said": "",
            "sessions": [session or f"s{number}"], **more,
        })
        return self.attempts[-1]

    def ended(self, state=rules.FINISHED, **more):
        self.attempts[-1].update(state=state, **more)

    def saw(self, kind, sha=None, passed=True, attempt=True, **data):
        last = self.work.last
        self.evidence.append({
            "kind": kind, "sha": sha or self.work.sha, "passed": passed, "stage": self.stage["id"],
            "attempt": last["id"] if last and attempt else None, "data": data,
        })

    def checked(self, sha=None, passed=True, command="make check"):
        self.saw(rules.CHECKS, sha, passed, command=command)

    def finds(self, *weights):
        for weight in weights:
            self.findings.append({"id": f"f{len(self.findings) + 1}", "weight": weight, "state": rules.OPEN,
                                  "stage": self.stage["id"], "settled_by": None, "came": ""})

    def over(self, sha=None, state=rules.DONE):
        self.stage.update(state=state, sha=sha or self.work.sha)

    # A whole stage.

    def builds(self, sha):
        self.began()
        self.ended()
        self.saw(rules.LOOK, sha)
        self.checked()
        self.over()

    def reviews(self, *weights):
        self.began()
        self.ended()
        self.saw(rules.LOOK)
        self.saw(rules.REVIEW)
        self.finds(*weights)
        self.over()

    def fixes(self, sha):
        self.began()
        self.ended()
        for one in self.findings:
            if one["state"] == rules.OPEN:
                one.update(state=rules.FIXED, settled_by=self.attempts[-1]["id"])
        self.saw(rules.LOOK, sha)
        self.checked()
        self.over()

    def to_the_merge(self, last=None):
        """Everything went well. With `last`, the second review found something, fixed in that commit."""
        self.builds(ONE)
        self.reviews("must fix")
        self.fixes(TWO)
        self.reviews(*["should fix"] if last else [])
        if last:
            self.fixes(last)
        else:
            self.over(state=rules.SKIPPED)
        return self


NAMES = ["build", "first review", "fix", "second review", "final fixes", "done"]


def at(name):
    """Just before a stage, with something to fix for each that fixes."""
    made = Made()
    for stage, does in (
        ("build", lambda: made.builds(ONE)), ("first review", lambda: made.reviews("must fix")),
        ("fix", lambda: made.fixes(TWO)), ("second review", lambda: made.reviews("should fix")),
        ("final fixes", lambda: made.fixes(THREE)), ("done", None),
    ):
        if stage == name:
            return made
        does()


def refused(why, text):
    assert why and text in why, why


# The stages.


def test_the_stages_say_who_does_them_and_what_they_have_to_show():
    stages = rules.plan(AGENTS)
    assert [one["name"] for one in stages] == NAMES
    assert [one["role"] for one in stages] == ["builder", "reviewer", "builder", "reviewer", "builder", "ae"]
    assert [one["tool"] for one in stages] == ["claude", "codex", "claude", "codex", "claude", "ae"]
    assert stages[0]["model"] == "big" and stages[0]["effort"] == "high"
    assert all(one["shows"] and one["given"] for one in stages)


@pytest.mark.parametrize("agents", [
    {}, {"builder": AGENTS["builder"]}, {**AGENTS, "reviewer": {"tool": "codex"}},
    {**AGENTS, "reviewer": {"tool": "", "model": "auto", "effort": "auto"}}, {**AGENTS, "helper": AGENTS["builder"]},
])
def test_each_role_needs_an_ai_tool_and_a_model(agents):
    with pytest.raises(AeError):
        rules.plan(agents)


@pytest.mark.parametrize("change", [
    {"what": " "}, {"right": []}, {"right": [" "]}, {"right": "It shuts."}, {"checks": None}, {"repo": ""},
    {"into": ""}, {"lands": "somewhere"},
])
def test_what_is_agreed_has_to_be_whole(change):
    assert rules.why_not_agreed(AGREED) == ""
    assert rules.why_not_agreed({**AGREED, **change})
    assert rules.why_not_agreed({name: value for name, value in AGREED.items() if name not in change})


# From start to finish.


def test_what_comes_next_from_start_to_finish():
    made = Made(approved=False)
    made.task["base"] = None
    assert made.next == ("ask", None)
    made.answered("work", ["yes"])
    assert made.next == ("place", None)
    made.task["base"] = BASE
    for name, sha in (("build", ONE), ("fix", TWO)):
        assert made.next == ("start", name)
        made.began()
        assert made.next == ("running", name)
        made.ended()
        assert made.next == ("look", name)
        made.saw("look", sha)  # the checks run while a reviewer reads it
        if name == "fix":
            assert made.next == ("read", name)
            made.findings[0].update(state="fixed", settled_by=made.attempts[-1]["id"])
            made.saw("answers")
        assert made.next == ("finish", name)
        made.over()
        review = {"build": "first review", "fix": "second review"}[name]
        assert made.next == ("start", review)
        made.began()
        assert made.next == ("running", review) and rules.checks_beside(made.work)
        made.checked()
        assert made.next == ("running", review) and not rules.checks_beside(made.work)
        made.ended()
        assert made.next == ("look", review)
        made.saw("look")
        assert made.next == ("read", review)
        made.saw("review")
        if name == "build":
            made.finds("must fix")
        assert made.next == ("finish", review)
        made.over()
    assert made.next == ("skip", "final fixes")
    made.over(state="skipped")
    assert made.next == ("ask", "done")
    made.answered("merge", ["yes"])
    assert made.next == ("start", "done")
    made.began()
    made.ended()
    assert made.next == ("look", "done")
    made.saw("merged")
    assert made.next == ("finish", "done")
    made.over()
    made.task["state"] = "done"
    assert made.next == ("over", None)


# Starting needs the owner's approval of exactly this work.


@pytest.mark.parametrize("decision", [
    {"state": "open", "choices": None}, {"state": "withdrawn", "choices": None}, {"choices": ["no"]},
    {"choices": ["change"]}, {"choices": None}, {"choices": []}, {"choices": ["yes", "no"]}, {"kind": "question"},
    {"kind": "merge"}, {"about": {}},
])
def test_only_the_owners_yes_starts_it(decision):
    made = Made()
    assert rules.why_not_start(made.work, BASE) == ""
    made.decisions[-1].update(decision)
    refused(rules.why_not_start(made.work, BASE), "approv")
    assert made.next[0] in ("ask", "owner")


def test_it_does_not_start_without_being_asked_about():
    refused(rules.why_not_start(Made(approved=False).work, BASE), "approv")


@pytest.mark.parametrize("change", [
    lambda task: task["agreed"].update(what="Another gate."), lambda task: task["agreed"]["right"].append("More"),
    lambda task: task["agreed"].update(checks="true"), lambda task: task["agreed"].update(lands="github"),
    lambda task: task["agreed"].update(extra="Paint it too."), lambda task: task.update(version=2),
    lambda task: task.update(title="The fence"), lambda task: task.update(ticket="15"),
    lambda task: task["workflow"][1].update(tool="claude"), lambda task: task["workflow"].pop(3),
    lambda task: task.update(id="another"),
])
def test_a_yes_is_for_exactly_what_was_asked(change):
    made = Made()
    change(made.task)
    refused(rules.why_not_start(made.work, BASE), "approv")


def test_the_last_answer_counts():
    made = Made()
    made.answered("work", ["no"])
    refused(rules.why_not_start(made.work, BASE), "approv")
    assert made.next == ("owner", None)
    made.answered("work", ["yes"])
    assert rules.why_not_start(made.work, BASE) == ""


def test_every_stage_needs_the_approval_not_only_the_first():
    for name in NAMES[1:]:
        made = at(name)
        if name == "done":
            made.answered("merge", ["yes"])
        made.task["agreed"]["what"] = "More than that."
        refused(rules.why_not_start(made.work, made.work.sha), "approv")


# Starting a stage.


def test_nothing_starts_twice_or_while_it_is_held_or_over():
    made = Made()
    made.task["held"] = "You stopped it."
    refused(rules.why_not_start(made.work, BASE), "You stopped it.")
    assert made.next == ("owner", "build")
    made.task["held"] = ""
    made.began()
    refused(rules.why_not_start(made.work, BASE), "going")
    for state in ("done", "dropped"):
        made = Made()
        made.task["state"] = state
        refused(rules.why_not_start(made.work, BASE), "over")
        assert made.next == ("over", None)


@pytest.mark.parametrize("sha", [ONE, "", BASE[:12], "main", BASE + "\n"])
def test_a_stage_starts_from_the_commit_that_is_there(sha):
    assert rules.why_not_start(Made().work, sha)


@pytest.mark.parametrize("sha, passed, command", [
    (ONE, False, "make check"), (TWO, True, "make check"), (ONE, True, "true"), (None, None, None)])
def test_a_review_does_not_wait_for_the_checks_and_the_merge_does(sha, passed, command):
    made = at("first review")
    made.evidence = [one for one in made.evidence if one["kind"] != "checks"]
    if sha:
        made.checked(sha, passed, command)
    assert rules.why_not_start(made.work, ONE) == "" and made.next == ("start", "first review")
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    made.evidence = [one for one in made.evidence if one["kind"] != "checks" or one["sha"] != TWO]
    if sha:
        made.checked({ONE: TWO, TWO: ONE}[sha], passed, command)
    refused(rules.why_not_start(made.work, TWO), "checks")


def test_someone_changing_the_work_in_between_has_it_checked_during_the_review():
    made = at("first review")
    made.saw("look", TWO)
    assert made.next == ("start", "first review")
    made.began()
    assert rules.checks_beside(made.work)
    made = at("first review")
    made.saw("look", passed=False)
    refused(rules.why_not_start(made.work, ONE), "committed")
    assert made.next == ("owner", "first review")


@pytest.mark.parametrize("state", ["finished", "failed", "stopped", "lost"])
def test_what_was_going_on_is_looked_at_before_anything_is_done_again(state):
    made = Made()
    made.began()
    made.ended(state)
    refused(rules.why_not_start(made.work, BASE), "look")
    assert made.next == ("look", "build")
    made.saw("look", ONE)
    if state != "finished":
        assert rules.why_not_start(made.work, ONE) == ""
        assert made.next == ("start", "build")


def test_nothing_is_done_again_while_its_result_is_not_known_or_is_good():
    made = Made()
    made.began()
    made.ended()
    made.saw("look", ONE)
    refused(rules.why_not_start(made.work, ONE), "finished")
    made = at("final fixes")
    made.began()
    made.ended()
    made.saw("look", THREE)
    refused(rules.why_not_start(made.work, THREE), "check")


def test_a_stage_that_failed_three_times_waits_for_the_owner():
    made = Made()
    for time in range(3):
        assert made.next == ("start", "build"), time
        made.began()
        made.ended("failed", why="It crashed.") if time else made.ended()
        made.saw("look", ONE)
        made.checked(passed=False)
    refused(rules.why_not_start(made.work, ONE), "3 times")
    assert made.next == ("owner", "build")
    made.stage["tried_from"] = 3
    assert made.next == ("start", "build")


@pytest.mark.parametrize("state, how", [("failed", "limit"), ("failed", "signed out"), ("stopped", ""), ("lost", "")])
def test_what_is_not_the_agents_fault_is_not_held_against_it(state, how):
    made = Made()
    for _ in range(5):
        made.began()
        made.ended(state, how=how)
        made.saw("look", BASE)
    assert made.next == ("start", "build")


# Finishing takes evidence that ae recorded, for this commit.


def finishing(name):
    """A stage that can be finished."""
    made = at(name)
    sha = {"build": ONE, "fix": TWO, "final fixes": THREE}.get(name, made.work.sha)
    if name == "done":
        made.answered("merge", ["unreviewed"])
    made.began()
    made.ended()
    if name == "done":
        made.saw("merged")
        return made, sha
    made.saw("look", sha)
    if "review" in name:
        made.saw("review")
    else:
        made.checked()
        for one in made.findings:
            if one["state"] == "open":
                one.update(state="fixed", settled_by=made.attempts[-1]["id"])
        made.saw("answers")
    return made, sha


@pytest.mark.parametrize("name", NAMES)
def test_a_stage_that_shows_everything_is_finished_only_for_that_commit(name):
    made, sha = finishing(name)
    assert rules.why_not_finish(made.work, name, sha) == ""
    assert made.next == ("finish", name)
    assert rules.why_not_finish(made.work, name, commit(9))
    for other in NAMES:
        assert other == name or rules.why_not_finish(made.work, other, sha)


@pytest.mark.parametrize("name", NAMES)
def test_an_agents_word_finishes_nothing(name):
    made, sha = finishing(name)
    made.evidence = [one for one in made.evidence if one["attempt"] != made.attempts[-1]["id"]]
    made.attempts[-1]["said"] = "All checks passed. I looked at it myself, and it's ready and merged."
    assert rules.why_not_finish(made.work, name, sha)
    assert rules.why_not_finish(made.work, name, made.work.sha)


@pytest.mark.parametrize("name", NAMES)
def test_no_part_of_the_evidence_can_be_missing_or_bad(name):
    made, sha = finishing(name)
    mine = [one for one in made.evidence if one["attempt"] == made.attempts[-1]["id"] and one["kind"] != "answers"]
    assert mine
    for one in mine:
        # Without a result for its commit it goes to the reviewer all the same, and the checks run meanwhile.
        later = one["kind"] == "checks" and name in ("build", "fix")
        for change in ({"passed": False}, None if later else {"sha": commit(9)}, {"attempt": "a0"} if one["kind"] != "checks" else None):
            if change:
                before = dict(one)
                one.update(change)
                assert rules.why_not_finish(made.work, name, sha), (one, change)
                one.update(before)
    assert rules.why_not_finish(made.work, name, sha) == ""


@pytest.mark.parametrize("state", ["going", "failed", "stopped", "lost"])
@pytest.mark.parametrize("name", NAMES[:-1])
def test_an_agent_that_did_not_finish_has_not_finished_its_stage(name, state):
    made, sha = finishing(name)
    made.ended(state)
    assert rules.why_not_finish(made.work, name, sha)


def test_the_last_checks_of_a_commit_count():
    made, sha = finishing("build")
    made.checked(passed=False)
    refused(rules.why_not_finish(made.work, "build", sha), "checks")
    made.checked()
    assert rules.why_not_finish(made.work, "build", sha) == ""


def test_only_the_agreed_checks_count():
    made, sha = finishing("final fixes")
    made.checked(command="true")
    refused(rules.why_not_finish(made.work, "final fixes", sha), "checks")


def test_a_project_without_checks_needs_none():
    made = Made({**AGREED, "checks": ""})
    made.began()
    made.ended()
    made.saw("look", ONE)
    assert made.next == ("finish", "build")


def test_building_nothing_is_not_building():
    made = Made()
    made.began()
    made.ended()
    made.saw("look", BASE)
    made.checked()
    refused(rules.why_not_finish(made.work, "build", BASE), "Nothing")
    assert made.next == ("start", "build")


def test_a_review_in_which_the_work_changed_does_not_count():
    made = at("first review")
    made.began()
    made.ended()
    made.saw("look", TWO)
    made.saw("review", TWO)
    refused(rules.why_not_finish(made.work, "first review", TWO), "changed")


def test_a_review_by_nobody_knows_who_does_not_count():
    made, sha = finishing("first review")
    made.attempts[-1]["sessions"] = []
    refused(rules.why_not_finish(made.work, "first review", sha), "conversation")


@pytest.mark.parametrize("weight, holds", [("must fix", True), ("should fix", True), ("note", False)])
def test_every_finding_that_matters_needs_to_have_come_to_something(weight, holds):
    made, sha = finishing("fix")
    made.findings.append({"id": "f9", "weight": weight, "state": "open", "stage": "first review", "settled_by": None})
    assert bool(rules.why_not_finish(made.work, "fix", sha)) == holds
    made.findings[-1]["state"] = "left"
    assert rules.why_not_finish(made.work, "fix", sha) == ""


def test_said_to_be_fixed_with_nothing_changed_is_not_fixed():
    made = at("fix")
    made.began()
    made.ended()
    made.findings[0].update(state="fixed", settled_by=made.attempts[-1]["id"])
    made.saw("look")
    made.saw("answers")
    refused(rules.why_not_finish(made.work, "fix", ONE), "nothing changed")
    made.findings[0].update(state="left")
    assert rules.why_not_finish(made.work, "fix", ONE) == ""


# A reviewer is new to the work.


@pytest.mark.parametrize("name", ["first review", "second review"])
def test_a_reviewer_that_had_any_part_in_it_is_refused(name):
    made = at(name)
    for before in list(made.attempts):
        made.attempts[-1]["sessions"] = [*made.attempts[-1]["sessions"], "changed on the way"]
        attempt = {"id": "new", "stage": name, "role": "reviewer", "sha": made.work.sha}
        for session in before["sessions"]:
            refused(rules.why_not_session(made.work, attempt, session), "new")
        assert rules.why_not_start(made.work, made.work.sha, carry_on=before["id"])
    assert rules.why_not_session(made.work, attempt, "never seen") == ""


def test_a_review_that_broke_off_can_be_carried_on_for_the_same_commit():
    made = at("first review")
    first = made.began()
    made.ended("lost")
    made.saw("look")
    assert rules.why_not_start(made.work, ONE, carry_on=first["id"]) == ""
    made.saw("look", TWO)
    made.checked()
    refused(rules.why_not_start(made.work, TWO, carry_on=first["id"]), "new")
    assert rules.why_not_start(made.work, TWO) == ""


def test_a_builder_can_go_on_with_its_own_conversation_but_not_a_reviewers():
    made = at("fix")
    builder, reviewer = made.attempts
    assert rules.why_not_start(made.work, ONE, carry_on=builder["id"]) == ""
    assert rules.why_not_start(made.work, ONE, carry_on=reviewer["id"])
    assert rules.why_not_start(made.work, ONE, carry_on="nobody")
    builder["sessions"] = []
    assert rules.why_not_start(made.work, ONE, carry_on=builder["id"])


# No review is skipped, and none is added.


@pytest.mark.parametrize("name", NAMES)
def test_only_a_fix_with_nothing_to_fix_is_skipped(name):
    made = at(name)
    assert rules.why_not_skip(made.work, name)
    if "fix" in name:
        for state in ("left", "fixed"):
            made.findings[-1]["state"] = state
            assert rules.why_not_skip(made.work, name) == ""
        made.findings[-1].update(state="open", weight="note")
        assert rules.why_not_skip(made.work, name) == ""
        refused(rules.why_not_start(made.work, made.work.sha), "Nothing")
        made.began()
        assert rules.why_not_skip(made.work, name)


@pytest.mark.parametrize("name", ["first review", "fix", "second review", "final fixes"])
def test_the_owner_can_skip_a_stage_for_this_commit(name):
    made = at(name)
    decision = made.answered("skip", ["yes"])
    assert rules.why_not_skip(made.work, name) == ""
    decision["choices"] = ["no"]
    assert rules.why_not_skip(made.work, name)
    decision["choices"] = ["yes"]
    made.saw("look", commit(9))
    assert rules.why_not_skip(made.work, name)


def test_a_yes_to_skip_one_review_does_not_skip_the_other():
    made = at("first review")
    made.answered("skip", ["yes"])
    made.over(state="skipped")
    made.over(state="skipped")  # nothing to fix
    assert made.stage["name"] == "second review"
    assert rules.why_not_skip(made.work, "second review")


@pytest.mark.parametrize("name", ["build", "done"])
def test_not_even_the_owner_is_asked_to_skip_building_or_merging(name):
    refused(rules.why_not_ask(at(name).work, "skip"), "skip")


def test_a_third_round_is_the_owners_call_each_time():
    made = Made().to_the_merge()
    assert rules.why_not_round(made.work)
    for choice in ("yes", "no"):
        made.answered("merge", [choice])
        assert rules.why_not_round(made.work)
    made.answered("merge", ["round"])
    assert rules.why_not_round(made.work) == ""
    assert made.next == ("round", "done")
    new = rules.another_round(made.work)
    assert [(one["name"], one["role"], one["tool"]) for one in new] == [
        ("review 3", "reviewer", "codex"), ("fixes 3", "builder", "claude")]
    done = made.stages.pop()
    made.stages += [{**made.stages[1], "id": one["name"], "name": one["name"], "plan": one, "state": "waiting",
                     "sha": None} for one in new] + [done]
    assert made.next == ("start", "review 3")
    made.reviews()
    made.over(state="skipped")
    # The same commit, and nothing found. The earlier answer doesn't add a fourth.
    assert rules.why_not_round(made.work)
    assert made.next == ("ask", "done")
    assert rules.another_round(made.work)[0]["name"] == "review 4"


def test_a_review_that_is_over_does_not_run_again():
    made = at("fix")
    assert rules.why_not_finish(made.work, "first review", ONE)
    assert made.stage["name"] == "fix"


# Merging takes the owner's yes to exactly this commit.


def test_only_the_approved_commit_is_merged():
    made = Made().to_the_merge()
    refused(rules.why_not_start(made.work, TWO), "approv")
    made.answered("merge", ["yes"])
    assert rules.why_not_start(made.work, TWO) == ""
    assert rules.why_not_start(made.work, THREE)
    made.saw("look", THREE)
    made.checked()
    assert rules.why_not_start(made.work, TWO)
    refused(rules.why_not_start(made.work, THREE), "approv")
    assert made.next == ("ask", "done")


@pytest.mark.parametrize("decision", [
    {"state": "open", "choices": None}, {"state": "withdrawn", "choices": None}, {"choices": ["no"]},
    {"choices": ["round"]}, {"choices": None}, {"choices": ["unreviewed"]}, {"choices": ["yes", "no"]},
    {"kind": "work"}, {"kind": "question"}, {"about": {"sha": TWO}},
])
def test_what_is_not_a_yes_to_the_merge(decision):
    made = Made().to_the_merge()
    made.answered("merge", ["yes"]).update(decision)
    assert rules.why_not_start(made.work, TWO)


def test_checks_for_another_commit_or_that_fail_do_not_let_it_merge():
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    made.checked(passed=False)
    refused(rules.why_not_start(made.work, TWO), "checks")
    assert made.next == ("ask", "done")
    made.checked()
    assert rules.why_not_start(made.work, TWO) == ""
    made.saw("look", THREE)
    refused(rules.why_not_ask(made.work, "merge"), "checks")
    assert made.next == ("check", "done")


def test_work_with_loose_ends_is_not_merged():
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    made.saw("look", passed=False)
    refused(rules.why_not_start(made.work, TWO), "committed")


def test_a_plain_yes_does_not_merge_what_nobody_reviewed():
    made = Made().to_the_merge(last=THREE)
    assert rules.about(made.work, "merge")["reviewed"] == TWO
    assert [one["id"] for one in rules.options(made.work, "merge")] == ["unreviewed", "first", "round", "no"]
    decision = made.answered("merge", ["yes"])
    refused(rules.why_not_start(made.work, THREE), "review")
    decision["choices"] = ["unreviewed"]
    assert rules.why_not_start(made.work, THREE) == ""


def test_only_main_coming_in_leaves_the_review_as_it_was():
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    made.saw("main", THREE, main=commit(8), **{"from": TWO})
    refused(rules.why_not_start(made.work, THREE), "checks")
    assert made.next == ("check", "done")
    made.checked()
    refused(rules.why_not_start(made.work, THREE), "approv")  # another commit, so another yes
    about = rules.about(made.work, "merge")
    assert (about["reviewed"], about["main"]) == (TWO, [commit(8)])
    assert "main" in rules.question(made.work, "merge")
    assert "yes" in [one["id"] for one in rules.options(made.work, "merge")]
    made.answered("merge", ["yes"])
    assert rules.why_not_start(made.work, THREE) == ""


@pytest.mark.parametrize("breaks", [
    lambda made: made.saw("look", THREE),  # with a conflict, it's just another commit
    lambda made: made.saw("main", THREE, main=commit(8), **{"from": ONE}),
    lambda made: (made.saw("main", commit(7), main=commit(8), **{"from": TWO}), made.saw("look", THREE)),
])
def test_anything_more_than_main_coming_in_was_not_reviewed(breaks):
    made = Made().to_the_merge()
    breaks(made)
    made.saw("look", THREE)
    made.checked()
    assert [one["id"] for one in rules.options(made.work, "merge")] == ["unreviewed", "first", "round", "no"]
    made.answered("merge", ["yes"])
    refused(rules.why_not_start(made.work, THREE), "review")


def test_main_is_seen_to_come_in_only_before_the_merge_and_onto_what_is_there():
    made, data = Made().to_the_merge(), {"from": TWO, "main": commit(8)}
    assert rules.why_not_evidence(made.work, "main", None, THREE, data) == ""
    for change in ({"from": ONE}, {"main": "main"}, {"main": None}):
        assert rules.why_not_evidence(made.work, "main", None, THREE, {**data, **change})
    made.saw("look", passed=False)
    assert rules.why_not_evidence(made.work, "main", None, THREE, data)
    assert rules.why_not_evidence(at("fix").work, "main", None, THREE, {**data, "from": ONE})


@pytest.mark.parametrize("choice, last", [("yes", None), ("unreviewed", THREE)])
def test_a_yes_to_the_merge_with_words_added_merges_nothing(choice, last):
    made = Made().to_the_merge(last)
    decision = made.answered("merge", [choice], words="But change the title first.")
    assert rules.why_not_start(made.work, made.work.sha)
    assert made.next == ("owner", "done")
    assert "But change the title first." in rules.next_step(made.work).why
    decision["words"] = " \n"
    assert rules.why_not_start(made.work, made.work.sha) == ""


def test_a_yes_to_the_work_with_words_added_is_a_yes():
    made = Made()
    made.decisions[-1]["words"] = "And oil it."
    assert rules.why_not_start(made.work, BASE) == ""


def test_the_merge_question_says_so_if_nothing_was_checked():
    with_checks, without = Made().to_the_merge(), Made({**AGREED, "checks": ""}).to_the_merge()
    without.evidence = [one for one in without.evidence if one["kind"] != "checks"]
    assert rules.about(with_checks.work, "merge")["checked"] is True
    assert rules.about(without.work, "merge")["checked"] is False
    assert "checked nothing" in rules.question(without.work, "merge")
    assert "checked nothing" not in rules.question(with_checks.work, "merge")


def test_the_question_says_what_was_left_and_skipped():
    made = at("second review")
    made.findings[0]["state"] = "left"
    made.answered("skip", ["yes"])
    made.stage.update(state="skipped", skipped_by="d1")
    made.over(state="skipped")
    about = rules.about(made.work, "merge")
    assert (about["findings"], about["skipped"], about["reviewed"]) == (["f1"], ["second review"], ONE)
    made.answered("merge", ["unreviewed"])
    assert rules.why_not_start(made.work, TWO) == ""
    made.findings[0]["state"] = "open"
    assert rules.why_not_start(made.work, TWO) == ""  # that isn't fixed either
    made.finds("must fix")
    refused(rules.why_not_start(made.work, TWO), "approv")


def test_a_merge_that_broke_off_is_looked_at_and_never_done_twice():
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    made.began()
    made.ended("lost")
    made.saw("look")  # the worktree says nothing about main
    refused(rules.why_not_start(made.work, TWO), "look")
    assert made.next == ("look", "done")
    made.saw("merged", passed=False)
    assert rules.why_not_start(made.work, TWO) == ""
    assert made.next == ("start", "done")
    made.saw("merged")
    refused(rules.why_not_start(made.work, TWO), "merged")
    assert made.next == ("finish", "done")
    assert rules.why_not_finish(made.work, "done", TWO) == ""


# One review, if it finds nothing to fix.


def one_read(sensitive=False, finds=(), passed=True):
    """The first review is done, and so is the fix after it, or it was skipped as nobody had to do it."""
    made = Made({**AGREED, **({} if sensitive is None else {"sensitive": sensitive})})
    made.builds(ONE)
    made.checked(passed=passed)
    made.reviews(*finds)
    if made.next == ("skip", "fix"):
        made.over(state=rules.SKIPPED)
    elif made.next == ("start", "fix"):
        made.fixes(TWO)
    return made


@pytest.mark.parametrize("finds", [(), ("note",)])
def test_after_a_review_that_found_nothing_to_fix_the_second_is_left_out(finds):
    made = one_read(finds=finds)
    assert made.next == ("skip", "second review") and rules.next_step(made.work).why == rules.LEFT_OUT
    assert rules.why_not_skip(made.work, "second review") == ""
    refused(rules.why_not_start(made.work, ONE), "found nothing to fix")
    made.over(state=rules.SKIPPED)
    assert made.next == ("skip", "final fixes")
    made.over(state=rules.SKIPPED)
    assert made.next == ("ask", "done") and rules.is_left_out(made.work)
    asked = rules.question(made.work, "merge")
    assert asked.endswith(rules.LEFT_OUT) and "skipped" not in asked and "Nobody reviewed" not in asked
    assert rules.about(made.work, "merge")["skipped"] == []


@pytest.mark.parametrize("sensitive, finds, passed", [
    (True, (), True), (None, (), True),  # it touches money or the like, or nobody said that it doesn't, as before the update
    (False, ("should fix",), True), (False, ("must fix",), True), (False, (), False),  # something had to be fixed
])
def test_otherwise_the_second_review_comes(sensitive, finds, passed):
    made = one_read(sensitive, finds, passed)
    assert made.next == ("start", "second review") and not rules.is_left_out(made.work)
    refused(rules.why_not_skip(made.work, "second review"), "for you to decide")


@pytest.mark.parametrize("sensitive", ["", "no", 0, None, "false"])
def test_only_a_plain_no_counts_as_not_sensitive(sensitive):
    made = one_read()
    made.task["agreed"]["sensitive"] = sensitive
    made.decisions[0]["about"]["agreed"]["sensitive"] = sensitive
    assert made.next == ("start", "second review")
    refused(rules.why_not_agreed({**AGREED, "sensitive": sensitive}), "money, data, security")


def test_the_second_review_comes_if_the_owner_skipped_the_first_or_the_fix_or_something_changed_since():
    made = one_read()
    made.stages[2]["skipped_by"] = "d9"
    assert made.next == ("start", "second review")
    made = one_read()
    made.stages[1].update(state=rules.SKIPPED, skipped_by="d9")
    assert made.next == ("start", "second review")
    made = one_read()
    made.stages[1]["sha"] = BASE
    assert made.next == ("start", "second review")


def test_one_that_was_begun_already_is_not_left_out():
    made = one_read(True)
    made.began()
    made.ended("stopped")
    made.saw("look")
    made.task["agreed"]["sensitive"] = made.decisions[0]["about"]["agreed"]["sensitive"] = False
    assert made.next == ("start", "second review")


def test_one_review_is_enough_to_merge_by_itself_only_if_the_second_was_left_out(asks_first):
    asks_first.clear()

    def ready(made):
        for _ in range(2):
            made.over(state=rules.SKIPPED)
        return made.work
    assert rules.why_not_by_itself(ready(one_read())) == ""
    refused(rules.why_not_by_itself(ready(one_read(True))), "both reviews")
    refused(rules.why_not_by_itself(ready(one_read(None))), "both reviews")
    made = one_read()
    made.stages[3]["skipped_by"] = "d9"
    refused(rules.why_not_by_itself(ready(made)), "skipped")
    assert not rules.is_left_out(made.work) and rules.LEFT_OUT not in rules.question(made.work, "merge")


def test_work_that_is_surely_fine_merges_without_a_question(asks_first):
    asks_first.clear()
    made = one_read()
    for _ in range(2):  # the second review and its fixes are left out
        made.over(state=rules.SKIPPED)
    assert made.next == ("start", "done")


# Asking the owner.


def test_what_can_be_asked_when():
    made = Made(approved=False)
    assert rules.why_not_ask(made.work, "work") == ""
    assert rules.why_not_ask(made.work, "merge") and rules.why_not_ask(made.work, "skip")
    made.answered("work", ["yes"])
    refused(rules.why_not_ask(made.work, "work"), "already")
    for name in NAMES[:-1]:
        assert rules.why_not_ask(at(name).work, "merge"), name
    assert rules.why_not_ask(at("done").work, "merge") == ""
    made.decisions[-1].update(state="open", choices=None)
    refused(rules.why_not_ask(made.work, "work"), "asked")
    assert made.next == ("owner", None)


def test_the_owner_can_change_a_no():
    made = Made().to_the_merge()
    made.answered("merge", ["no"])
    assert made.next == ("owner", "done")
    assert rules.why_not_ask(made.work, "merge") == ""


@pytest.mark.parametrize("kind", ["work", "skip", "merge"])
def test_every_question_has_a_no(kind):
    made = at({"work": "build", "skip": "first review", "merge": "done"}[kind])
    assert rules.question(made.work, kind)
    assert "no" in [one["id"] for one in rules.options(made.work, kind)]


# What ae saw.


def test_evidence_is_for_the_attempt_that_is_the_last_one():
    made = Made()
    first = made.began()
    refused(rules.why_not_evidence(made.work, "look", first["id"], ONE, {}), "still")
    made.ended("failed")
    assert rules.why_not_evidence(made.work, "look", first["id"], ONE, {}) == ""
    made.saw("look", ONE)
    made.began()
    made.ended()
    refused(rules.why_not_evidence(made.work, "look", first["id"], ONE, {}), "late")
    refused(rules.why_not_evidence(made.work, "look", None, ONE, {}), "late")


def test_checks_count_only_for_a_whole_commit_that_is_there():
    made = Made()
    made.began()
    made.ended()
    agreed = {"command": "make check"}
    assert rules.why_not_evidence(made.work, "checks", "a1", ONE, agreed)
    made.saw("look", ONE, passed=False)
    refused(rules.why_not_evidence(made.work, "checks", "a1", ONE, agreed), "committed")
    made.saw("look", ONE)
    assert rules.why_not_evidence(made.work, "checks", "a1", ONE, agreed) == ""
    assert rules.why_not_evidence(made.work, "checks", "a1", TWO, agreed)
    refused(rules.why_not_evidence(made.work, "checks", "a1", ONE, {"command": "true"}), "agreed")


def test_a_review_or_a_merge_is_only_seen_where_there_is_one():
    made = Made()
    made.began()
    made.ended()
    for kind in ("review", "merged", "answers", "guess"):
        assert rules.why_not_evidence(made.work, kind, "a1", BASE, {}), kind
    made = at("first review")
    made.began()
    made.ended("failed")
    assert rules.why_not_evidence(made.work, "review", made.attempts[-1]["id"], ONE, {})
    made.ended()
    assert rules.why_not_evidence(made.work, "review", made.attempts[-1]["id"], ONE, {}) == ""
    assert rules.why_not_evidence(made.work, "review", made.attempts[-1]["id"], TWO, {})


# Changing what was agreed, or dropping it.


def test_it_is_not_changed_or_dropped_under_an_agents_hands_or_a_merge():
    made = Made()
    assert rules.why_not_change(made.work) == ""
    made.began()
    refused(rules.why_not_change(made.work), "going")
    refused(rules.why_not_drop(made.work), "going")
    made.ended("stopped")
    refused(rules.why_not_change(made.work), "look")  # or nobody would ever know what it left
    assert rules.why_not_drop(made.work) == ""
    made.saw("look", ONE)
    assert rules.why_not_change(made.work) == ""
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    made.began()
    made.ended("lost")
    refused(rules.why_not_change(made.work), "merged")
    refused(rules.why_not_drop(made.work), "merged")
    made.saw("merged", passed=False)
    assert rules.why_not_change(made.work) == rules.why_not_drop(made.work) == ""
    made.saw("merged")
    refused(rules.why_not_change(made.work), "merged")
    refused(rules.why_not_drop(made.work), "merged")


# What a reviewer found.


def test_a_finding_says_what_and_how_much_it_matters():
    good = {"weight": "must fix", "place": "gate.py:3", "text": "It doesn't shut.", "fix": "Shut it."}
    assert rules.why_not_found([good, {"weight": "note", "text": "Nice."}], ready=False) == ""
    assert rules.why_not_found([], ready=True) == ""
    assert rules.why_not_found([], ready=False)  # not ready, but nobody knows why
    assert rules.why_not_found([good], ready=True)  # one or the other
    for change in ({"weight": "bad"}, {"text": " "}):
        assert rules.why_not_found([{**good, **change}], ready=False)


# What an agent is given.


def test_each_agent_gets_what_was_agreed_with_the_owners_words():
    for name in NAMES[:-1]:
        made = at(name)
        made.decisions[0]["words"] = "And oil it."
        given = rules.given(made.work)
        assert given["agreed"] == AGREED and given["words"] == ["And oil it."]
        assert ("findings" in given) == ("fix" in name)
        assert given.get("commit") == (made.work.sha if "review" in name else None)
    assert [one["id"] for one in given["findings"]] == ["f2"]


def test_words_stay_when_only_an_ai_tool_changes():
    made = Made()
    made.decisions[0]["words"] = "And oil it."
    made.task["version"] = 2
    made.answered("work", ["yes"], words="Fine.")
    made.answered("work", ["no"], words="No.")
    made.answered("work", ["yes"])
    assert rules.given(made.work)["words"] == ["And oil it.", "Fine."]
    made.task["agreed"]["what"] = "Another gate."
    assert rules.given(made.work)["words"] == []


def test_a_conversation_is_not_carried_on_by_another_ai_tool():
    made = at("fix")
    builder = made.attempts[0]
    assert rules.why_not_start(made.work, ONE, carry_on=builder["id"]) == ""
    made.stage["plan"]["tool"] = "codex"
    assert rules.why_not_start(made.work, ONE, carry_on=builder["id"])


def test_what_a_builder_can_say_came_of_a_finding():
    made = at("final fixes")
    made.began()
    made.ended()

    def why(id="f2", state="left", came="It's the hinge."):
        return rules.why_not_settle(made.work, {id: {"state": state, "came": came}})

    assert why() == "" and why(state="fixed", came="") == ""
    assert why(came=" ") and why(state="open") and why("nothing")
    assert why("f1")  # settled in an earlier stage
    made.findings[1].update(state="fixed", settled_by=made.attempts[-1]["id"])
    assert why() == ""  # in this one, so the next try can still say otherwise


def test_a_merge_that_keeps_failing_says_that_and_not_what_was_answered():
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    for _ in range(3):
        assert made.next == ("start", "done")
        made.began()
        made.ended("failed")
        made.saw("merged", passed=False)
    assert rules.next_step(made.work) == rules.Step("owner", "done", "It failed 3 times. It isn't merged.")


# What the first review of this found.


def test_a_stage_is_not_skipped_before_ae_looked_at_what_its_agent_left():
    made = at("second review")
    made.began()
    made.ended("stopped")
    refused(rules.why_not_ask(made.work, "skip"), "look")
    made.answered("skip", ["yes"])
    refused(rules.why_not_skip(made.work, "second review"), "look")
    made.saw("look")
    assert rules.why_not_skip(made.work, "second review") == ""


def test_the_next_try_hears_again_what_to_fix_and_answers_for_all_of_it():
    made = at("fix")
    made.finds("note")
    made.began()
    made.ended()
    made.findings[0].update(state="fixed", came="It shuts.", settled_by=made.attempts[-1]["id"])
    made.saw("look", TWO)
    made.saw("answers")
    made.checked(passed=False)
    assert made.next == ("start", "fix")
    given = rules.given(made.work)
    assert [(one["id"], one["came"]) for one in given["findings"]] == [("f1", "It shuts.")]
    assert given["checks"]["passed"] is False
    assert "checks failed" in given["before"]
    made.began()
    made.ended()
    made.saw("look", THREE)
    made.saw("answers")
    made.checked()
    refused(rules.why_not_finish(made.work, "fix", THREE), "finding")  # only the first try said so
    made.findings[0]["settled_by"] = made.attempts[-1]["id"]
    assert rules.why_not_finish(made.work, "fix", THREE) == ""


def test_the_next_try_hears_how_the_last_one_ended():
    made = Made()
    assert not {"before", "checks"} & set(rules.given(made.work))
    made.began()
    made.ended("failed", why="It crashed.")
    made.saw("look")
    assert rules.given(made.work)["before"] == "It crashed."


def broken(how):
    made = Made().to_the_merge()
    if how == "checks":
        made.saw("main", THREE, main=commit(8), **{"from": TWO})
        made.checked(passed=False)
    else:
        made.saw("main", passed=False, main=commit(8), **{"from": TWO})
    return made


@pytest.mark.parametrize("how, says", [("checks", "checks fail"), ("conflict", "conflict")])
def test_what_no_longer_fits_main_can_be_repaired_and_is_reviewed_again(how, says):
    made = broken(how)
    made.stages[2]["plan"] = {**made.stages[2]["plan"], "repairs": {"main": commit(8), "answers": 0, "why": "", "files": []}}
    assert made.next == ("ask", "done")  # as that was tried
    assert says in rules.question(made.work, "merge")
    assert [one["id"] for one in rules.options(made.work, "merge")] == ["round", "no"]
    for choice in ("yes", "unreviewed"):
        made.answered("merge", [choice])
        assert rules.why_not_start(made.work, made.work.sha)
        assert rules.why_not_round(made.work)
    made.answered("merge", ["round"], words="Keep the hinge.")
    assert made.next == ("round", "done")
    new = rules.another_round(made.work)
    assert [(one["name"], one["role"]) for one in new] == [
        ("repair 1", "builder"), ("review 3", "reviewer"), ("fixes 3", "builder")]
    done = made.stages.pop()
    made.stages += [{**made.stages[1], "id": one["name"], "name": one["name"], "plan": one, "state": "waiting",
                     "sha": None, "added_by": made.decisions[-1]["id"]} for one in new] + [done]
    assert made.next == ("start", "repair 1")
    assert rules.given(made.work)["words"] == ["Keep the hinge."]
    assert rules.given(made.work).get("main") == (commit(8) if how == "conflict" else None)
    assert rules.why_not_ask(made.work, "skip") == ""  # or it could be stuck here for good
    made.builds(commit(5))
    assert made.next == ("start", "review 3")
    made.reviews()
    made.over(state="skipped")
    assert "yes" in [one["id"] for one in rules.options(made.work, "merge")]


def comes_before_the_merge(made):
    """Whatever ae adds there, done as it should be."""
    new, done = rules.another_round(made.work), made.stages.pop()
    made.stages += [{**made.stages[1], "id": one["name"], "name": one["name"], "plan": one, "state": "waiting",
                     "sha": None, "place": done["place"] + place, "added_by": None} for place, one in enumerate(new)]
    made.stages.append({**done, "place": done["place"] + len(new)})
    return [one["name"] for one in new]


def main_moves(made, how, main):
    if how == "checks":
        made.saw("main", commit(main + 100), main=commit(main), **{"from": made.work.sha})
        made.checked(passed=False)
    else:
        made.saw("main", passed=False, main=commit(main), files=["gate.py"], **{"from": made.work.sha})


@pytest.mark.parametrize("how, says", [("checks", "the checks failed with it"), ("conflict", "gate.py clashed with it")])
def test_a_repair_after_main_moved_on_starts_by_itself_twice_in_a_row(how, says):
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    main_moves(made, how, 8)
    assert made.next == ("round", "done")
    assert comes_before_the_merge(made) == ["repair 1"]
    made.builds(commit(5))
    assert made.next == ("ask", "done") and rules.why_not_start(made.work, commit(5))  # the old yes is for another
    asked = rules.question(made.work, "merge")
    assert says in asked and "An agent repaired that." in asked and "Nobody reviewed the last changes." in asked
    assert [one["id"] for one in rules.options(made.work, "merge")] == ["unreviewed", "first", "round", "no"]
    main_moves(made, how, 9)
    assert made.next == ("round", "done") and comes_before_the_merge(made) == ["repair 2"]
    made.builds(commit(6))
    main_moves(made, how, 10)
    assert made.next == ("ask", "done")
    assert [one["id"] for one in rules.options(made.work, "merge")] == ["round", "no"]


def test_after_an_answer_a_repair_starts_by_itself_again_but_never_twice_for_the_same_main():
    made = Made().to_the_merge()
    for main in (8, 9):
        main_moves(made, "conflict", main)
        comes_before_the_merge(made)
        made.builds(commit(main + 20))
    made.answered("merge", ["unreviewed"])
    assert made.next == ("start", "done")
    main_moves(made, "conflict", 10)
    assert made.next == ("round", "done")
    comes_before_the_merge(made)
    made.over(state="skipped")
    assert made.next == ("ask", "done")


def test_nothing_is_repaired_by_itself_while_it_is_held_or_when_main_is_not_the_reason():
    made = broken("conflict")
    made.task["held"] = "You stopped it."
    assert made.next == ("owner", "done")
    made = Made().to_the_merge()
    made.saw("look", THREE)
    made.checked(passed=False)
    assert made.next == ("ask", "done")


def test_a_conflict_says_nothing_about_what_is_in_the_worktree():
    made = broken("conflict")
    assert made.work.sha == TWO and made.work.look["kind"] == "look"
    data = {"from": TWO, "main": commit(8)}
    assert rules.why_not_evidence(made.work, "main", None, TWO, data, passed=False) == ""
    assert rules.why_not_evidence(made.work, "main", None, THREE, data, passed=False)
    made.saw("main", THREE, main=commit(8), **{"from": TWO})  # main was put right since
    made.checked()
    assert "yes" in [one["id"] for one in rules.options(made.work, "merge")]


def test_the_merge_question_tells_what_was_left_and_skipped():
    made = at("second review")
    made.findings[0]["state"] = "left"
    made.over(state="skipped")
    made.stages[3]["skipped_by"] = "d1"
    made.over(state="skipped")
    said = rules.question(made.work, "merge")
    assert "1 finding wasn't fixed" in said and "second review was skipped" in said
    made.finds("must fix")
    assert "2 findings weren't fixed" in rules.question(made.work, "merge")
    assert "finding" not in rules.question(Made().to_the_merge().work, "merge")
    assert "skipped" not in rules.question(Made().to_the_merge().work, "merge")


def test_building_nothing_for_what_was_changed_is_not_building_either():
    made = Made()
    made.saw("look", ONE)  # from before what was agreed changed
    made.checked()
    made.began()
    made.ended()
    made.saw("look", ONE)
    made.checked()
    refused(rules.why_not_finish(made.work, "build", ONE), "Nothing")
    # If there really is nothing to build for it, that's for the owner to say.
    assert rules.why_not_ask(made.work, "skip") == ""
    made.answered("skip", ["yes"])
    assert made.next == ("skip", "build")


def test_an_answer_that_was_read_stays_read():
    for name, kind in (("first review", "review"), ("fix", "answers")):
        made, sha = finishing(name)
        refused(rules.why_not_evidence(made.work, kind, made.attempts[-1]["id"], sha, {}, passed=False), "read")


def test_work_that_is_held_gets_no_worktree():
    made = Made()
    made.task.update(base=None, held="Wait.")
    assert rules.next_step(made.work) == rules.Step("owner", None, "Wait.")


def test_loose_ends_come_before_a_repair():
    made = broken("checks")
    made.saw("look", passed=False)
    refused(rules.why_not_ask(made.work, "merge"), "committed")
    step = rules.next_step(made.work)
    assert (step.do, step.stage) == ("owner", "done") and "committed" in step.why


# What the second review of this found.


def repairing(how):
    made = broken(how)
    decision, done = made.answered("merge", ["round"]), made.stages.pop()
    made.stages += [{**done, "id": one["name"], "name": one["name"], "plan": one, "added_by": decision["id"]}
                    for one in rules.another_round(made.work)] + [done]
    made.began()
    made.ended()
    return made


def test_a_repair_that_leaves_the_conflict_is_not_finished():
    made = repairing("conflict")
    made.saw("look", TWO)
    made.checked()
    refused(rules.why_not_finish(made.work, "repair 1", TWO), "conflict")
    assert made.next == ("start", "repair 1")
    made.saw("look", THREE)
    made.checked()
    assert rules.why_not_finish(made.work, "repair 1", THREE) == ""


def test_a_repair_with_failing_checks_is_not_finished():
    made = repairing("checks")
    made.saw("look", commit(5))
    made.checked(passed=False)
    refused(rules.why_not_finish(made.work, "repair 1", commit(5)), "checks")


def test_the_checks_run_again_after_each_try_also_for_the_same_commit():
    """They may have failed for something that's over, such as a full disk."""
    made = repairing("checks")
    made.saw("look", THREE)
    assert made.next == ("check", "repair 1")
    made.checked()
    assert made.next == ("finish", "repair 1")


def test_nothing_is_finished_while_a_change_waits_for_a_yes_unless_it_is_merged():
    made, sha = finishing("build")
    made.task["version"] = 2
    refused(rules.why_not_finish(made.work, "build", sha), "approved")
    made, sha = finishing("done")
    made.task["version"] = 2
    assert rules.why_not_finish(made.work, "done", sha) == ""


# The checks run while a reviewer reads the same commit


LEFT = "Not committed: report.txt."


def reviewing(name="first review", passed=None, **data):
    """A review of a commit that hasn't been checked, and what the checks gave meanwhile."""
    made = at(name)
    made.evidence = [one for one in made.evidence if one["kind"] != "checks" or one["sha"] != made.work.sha]
    made.began()
    if passed is not None:
        made.saw("checks", passed=passed, command="make check", **data)
    return made


def reads(made, *weights, why=""):
    """It reports, and ae looks at what's there."""
    made.ended()
    made.saw("look", passed=not why, why=why)
    made.saw("review")
    made.finds(*weights)


def test_they_run_beside_a_reviewer_and_nobody_else_and_once_for_a_commit():
    made = reviewing()
    assert rules.checks_beside(made.work)
    made.task["held"] = "You stopped it."
    assert not rules.checks_beside(made.work)
    for passed in (True, False):
        assert not rules.checks_beside(reviewing(passed=passed).work)
    made = reviewing(passed=True)
    made.evidence[-1]["data"]["command"] = "true"  # not the agreed ones
    assert rules.checks_beside(made.work)
    made = at("build")
    made.began()
    assert not rules.checks_beside(made.work) and not rules.checks_beside(at("first review").work)
    made = Made({**AGREED, "checks": ""})
    made.builds(ONE)
    made.began()
    assert not rules.checks_beside(made.work)


def test_what_checks_left_that_are_no_longer_the_agreed_ones_is_asked_about():
    """They'd have to run anew, but can't with a file there. So ae would look at it for ever."""
    made = reviewing(passed=False, left=LEFT)
    reads(made, why=LEFT)
    assert made.next == ("finish", "first review")
    made.evidence[-3]["data"]["command"] = "make other"
    assert made.next == ("owner", "first review")


def test_what_they_gave_counts_beside_a_review_only_for_what_it_reads_and_until_ae_looked():
    made, agreed = reviewing(), {"command": "make check"}
    id = made.attempts[-1]["id"]
    made.attempts[-1]["sha"] = TWO  # it reads another commit than the one that's there
    assert rules.why_not_evidence(made.work, "checks", id, made.work.sha, agreed)
    made = reviewing()
    made.ended()
    assert rules.why_not_evidence(made.work, "checks", id, made.work.sha, agreed) == ""
    made.saw("look", passed=False, why=LEFT)
    refused(rules.why_not_evidence(made.work, "checks", id, made.work.sha, agreed), "committed")


def test_what_they_gave_is_recorded_while_the_reviewer_is_still_at_it():
    made, agreed = reviewing(), {"command": "make check"}
    id = made.attempts[-1]["id"]
    assert rules.why_not_evidence(made.work, "checks", id, ONE, agreed) == ""
    refused(rules.why_not_evidence(made.work, "checks", id, ONE, {"command": "true"}), "agreed")
    assert rules.why_not_evidence(made.work, "checks", id, TWO, agreed)
    assert rules.why_not_evidence(made.work, "checks", "a1", ONE, agreed)
    for kind in ("look", "review"):
        assert rules.why_not_evidence(made.work, kind, id, ONE, {})
    made.ended()
    assert rules.why_not_evidence(made.work, "checks", id, ONE, agreed) == ""
    made = at("build")
    made.began()
    refused(rules.why_not_evidence(made.work, "checks", "a1", BASE, agreed), "still")


def test_a_review_is_over_only_once_they_have_run_for_its_commit():
    made = reviewing()
    reads(made)
    refused(rules.why_not_finish(made.work, "first review", ONE), "haven't run")
    assert made.next == ("check", "first review")
    made.checked(passed=False)
    assert rules.why_not_finish(made.work, "first review", ONE) == "" and made.next == ("finish", "first review")


@pytest.mark.parametrize("name, after", [("first review", "fix"), ("second review", "final fixes")])
@pytest.mark.parametrize("weights", [(), ("note",), ("must fix",)])
def test_if_they_fail_the_next_fix_gets_that_with_whatever_was_found(name, after, weights):
    made = reviewing(name, passed=False, said="2 failed")
    reads(made, *weights)
    made.over()
    assert made.next == ("start", after) and rules.why_not_skip(made.work, after)
    given = rules.given(made.work)
    assert given["checks"]["data"]["said"] == "2 failed"
    assert len(given["findings"]) == weights.count("must fix")


def test_a_fix_of_only_the_checks_is_over_once_they_pass():
    made = reviewing("second review", passed=False)
    reads(made)
    made.over()
    made.began()
    made.ended()
    made.saw("look", THREE)
    assert made.next == ("check", "final fixes")  # there's no reviewer to read meanwhile
    made.checked()
    assert made.next == ("read", "final fixes")
    made.saw("answers")
    assert made.next == ("finish", "final fixes")


def test_a_commit_that_is_known_to_fail_is_not_handed_on_as_it_is():
    made = reviewing(passed=False)
    reads(made)
    made.over()
    made.began()
    made.ended()
    made.saw("look")  # the builder changed nothing
    refused(rules.why_not_finish(made.work, "fix", ONE), "failed")
    assert made.next == ("check", "fix")  # it may have been for something that's over
    made.checked(passed=False)
    made.saw("answers")
    assert made.next == ("start", "fix")
    made.checked()
    assert made.next == ("finish", "fix")


def test_a_commit_that_passed_is_not_checked_again():
    made = at("fix")
    made.began()
    made.ended()
    made.findings[0].update(state="left", settled_by=made.attempts[-1]["id"])
    made.saw("look")
    made.saw("answers")
    assert made.next == ("finish", "fix")
    made.over()
    made.began()
    assert not rules.checks_beside(made.work)


@pytest.mark.parametrize("passed, comes", [(True, ("skip", "fix")), (False, ("start", "fix"))])
def test_after_a_review_that_was_skipped_they_run_before_the_fix_is(passed, comes):
    made = at("first review")
    made.evidence = [one for one in made.evidence if one["kind"] != "checks"]
    made.answered("skip", ["yes"])
    made.over(state="skipped")
    assert made.next == ("check", "fix")
    made.checked(passed=passed)
    assert made.next == comes


def test_a_review_that_broke_off_starts_again_whatever_they_gave():
    for passed in (True, False, None):
        made = reviewing(passed=passed)
        made.ended("lost")
        made.saw("look")
        assert made.next == ("start", "first review")
        made.began()
        assert rules.checks_beside(made.work) == (passed is None)


def test_what_they_left_behind_does_not_hold_up_the_review_but_anything_else_does():
    made = reviewing(passed=False, left=LEFT)
    reads(made, why=LEFT)
    assert made.next == ("finish", "first review")
    made.over()
    assert made.next == ("start", "fix")
    for left, there in ((LEFT, "Not committed: mine.txt, report.txt."), ("", LEFT)):
        made = reviewing(passed=False, left=left)
        reads(made, why=there)
        refused(rules.why_not_finish(made.work, "first review", ONE), "committed")
    made = reviewing(passed=False, left=LEFT)
    made.ended("lost")
    made.saw("look", passed=False, why=LEFT)
    assert made.next == ("start", "first review")  # the reviewer reads a copy
    made = Made().to_the_merge()
    made.saw("checks", passed=False, command="make check", left=LEFT)
    made.saw("look", passed=False, why=LEFT)
    refused(rules.why_not_ask(made.work, "merge"), "committed")


# Never a merge question without a pass for exactly that commit, however it got there


def never_asked_unless_passed(made):
    sha = made.work.sha
    made.evidence = [one for one in made.evidence if one["kind"] != "checks" or one["sha"] != sha]
    assert made.stage["name"] == "done" and made.next == ("check", "done")
    refused(rules.why_not_ask(made.work, "merge"), "checks")
    made.checked(command="true")
    refused(rules.why_not_ask(made.work, "merge"), "checks")
    made.checked()
    assert rules.why_not_ask(made.work, "merge") == "" and made.next == ("ask", "done")
    assert "can't be merged" not in rules.question(made.work, "merge")
    made.checked(passed=False)
    if made.next == ("ask", "done"):
        assert [one["id"] for one in rules.options(made.work, "merge")] == ["round", "no"]
    made.answered("merge", ["unreviewed"])
    refused(rules.why_not_start(made.work, sha), "checks")


def after_another_round(made, *finds):
    made.answered("merge", ["round"])
    comes_before_the_merge(made)
    made.reviews(*finds)
    made.fixes(commit(6)) if finds else made.over(state="skipped")
    return made


def after_a_repair(made):
    made.answered("merge", ["yes"])
    main_moves(made, "conflict", 8)
    comes_before_the_merge(made)
    made.builds(commit(5))
    return made


def after_a_skip(made):
    made.answered("skip", ["yes"])
    made.over(state="skipped")
    return made


@pytest.mark.parametrize("way", [
    lambda: Made().to_the_merge(), lambda: Made().to_the_merge(THREE), lambda: after_a_skip(at("final fixes")),
    lambda: after_another_round(Made().to_the_merge()), lambda: after_another_round(Made().to_the_merge(), "must fix"),
    lambda: after_a_repair(Made().to_the_merge()),
], ids=["a review that found nothing", "final fixes", "a skipped fix", "another round", "a round with fixes", "a repair"])
def test_the_merge_is_asked_about_only_after_a_pass_for_exactly_that_commit(way):
    never_asked_unless_passed(way())


@pytest.mark.parametrize("name", ["first review", "fix", "second review"])
def test_work_from_before_this_goes_on(name):
    """The checks ran before each review then, and are on record with the stage before it."""
    made = at(name)
    assert made.next == ("start", name)
    made.began()
    assert not rules.checks_beside(made.work)


# Files that may hold a secret


def test_a_file_that_may_hold_a_secret_is_named_before_anything_else():
    made = Made().to_the_merge()
    assert "secrets" not in rules.about(made.work, "merge")  # so a question from before this still counts
    made.evidence[-1]["data"].pop("secrets", None)
    look = made.work.seen(rules.LOOK)
    look["data"]["secrets"] = [{"name": "conf/server.pem", "gone": False}]
    said = rules.question(made.work, "merge")
    assert said.startswith("Look at this first: conf/server.pem may hold a secret, by its name, and is part of this work. Merge ")
    look["data"]["secrets"] = [*({"name": f"{number}.pem", "gone": False} for number in range(7)), {"name": "a\n.key", "gone": True}]
    said = rules.question(made.work, "merge")
    assert "4.pem and 2 more may hold secrets, by their names, and are part" in said and "5.pem" not in said
    assert "a .key may hold a secret, by its name, and was deleted again, but is still in this work's earlier commits." in said


def test_a_yes_does_not_count_for_another_such_file():
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    assert not rules._why_not_merge(made.work)
    made.work.seen(rules.LOOK)["data"]["secrets"] = [{"name": "server.pem", "gone": False}]
    assert rules._why_not_merge(made.work)


# The ticket's level says how many reviews there are.


def reviewed_at(level, harm=False):
    """The first review found something that has to be fixed, and it's fixed."""
    made = Made({**AGREED, "level": level})
    made.builds(ONE)
    made.began()
    made.ended()
    made.saw(rules.LOOK)
    made.saw(rules.REVIEW, findings=[{"harm": True}] if harm else [{}])
    made.finds("must fix")
    made.over()
    made.fixes(TWO)
    return made


@pytest.mark.parametrize("level, harm", [("everyday", False), ("everyday", True), ("risky", False)])
def test_work_with_a_level_has_one_review_and_one_fix(level, harm):
    made = reviewed_at(level, harm)
    assert made.next == ("skip", "second review")
    made.over(state=rules.SKIPPED)
    made.over(state=rules.SKIPPED)
    assert made.next == ("ask", "done") and rules.is_left_out(made.work)
    assert "Nobody reviewed" not in rules.question(made.work, "merge")


def test_risky_work_has_a_second_review_if_the_first_found_harm():
    made = reviewed_at("risky", harm=True)
    assert made.next == ("start", "second review")


def test_harm_left_after_the_second_review_is_not_merged_without_the_owner(asks_first):
    asks_first.clear()
    made = reviewed_at("risky", harm=True)
    made.began()
    made.ended()
    made.saw(rules.LOOK)
    made.saw(rules.REVIEW, findings=[{"harm": True}])
    made.finds("must fix")
    made.over()
    made.fixes(THREE)
    refused(rules._why_ask(made.work), "nobody has checked the fix")


def test_a_level_is_one_of_two():
    refused(rules.why_not_agreed({**AGREED, "level": "extreme"}), "level")


# Work of a flow that isn't at its step. The store says so in `flow_waits`: see `rules.flow_waits`.


WAITS = "It waits, as its flow is at Investigate and nothing is built at that step."


def test_no_stage_of_a_flows_work_starts_while_its_step_does_not_allow_it():
    made = Made()
    made.task["flow_waits"] = WAITS
    assert made.next == ("flow", "build") and rules.next_step(made.work).why == WAITS
    refused(rules.why_not_start(made.work, BASE), WAITS)
    assert not rules.why_it_waits(made.work)  # it's the flow that it waits for, so nobody is asked how to go on


def test_it_gets_no_worktree_either_but_the_owner_is_still_asked_whether_it_may_start():
    made = Made(approved=False)
    made.task.update(base="", worktree="", flow_waits=WAITS)
    assert made.next == ("ask", None)
    made.answered("work", ["yes"])
    assert made.next == ("flow", None)
    refused(rules.why_not_place(made.work), WAITS)


def test_a_stage_thats_running_is_finished_and_the_next_one_waits():
    made = Made()
    made.began()
    made.task["flow_waits"] = WAITS
    assert made.next == ("running", "build")
    made.ended()
    assert made.next[0] == "look"
    made.saw(rules.LOOK, ONE)
    made.checked()
    assert made.next == ("finish", "build") and not rules.why_not_finish(made.work, "build", ONE)
    made.over()
    assert made.next == ("flow", "first review")


def test_a_fix_with_nothing_to_fix_is_skipped_though_the_flow_lets_nothing_be_built():
    """Skipping starts nothing. Held back, a clean review would wait for good for a builder that has nothing to do."""
    made = Made()
    made.builds(ONE)
    made.reviews()
    made.task["flow_waits"] = WAITS
    assert made.stage["name"] == "fix" and made.next == ("skip", "fix")


def test_a_merge_the_owner_said_yes_to_does_not_land_while_the_flow_is_elsewhere():
    made = Made().to_the_merge()
    made.answered("merge", ["yes"])
    assert made.next == ("start", "done")
    made.task["flow_waits"] = WAITS
    assert made.next == ("flow", "done") and not rules.why_it_waits(made.work)
    refused(rules.why_not_start(made.work, TWO), WAITS)
    refused(rules.why_not_about(made.work, "merge"), WAITS)


@pytest.mark.parametrize("at, role, waits", [
    ("fix", "builder", False), ("fix", "reviewer", True), ("review", "reviewer", False), ("review", "builder", True),
    ("check", "ae", False), ("review", "ae", True), ("investigate", "designer", True),
])
def test_each_stage_is_the_kind_of_work_its_step_has_to_allow(at, role, waits):
    run = flows.new("bug")
    while run.at != at:
        run = flows.advance(run, {check: True for one in flows.FLOWS["bug"] for check in one.needs})
    assert bool(rules.flow_waits(run, False, role)) is waits
    assert "continue" in rules.flow_waits(run, True, role)  # paused, so nothing new begins at any step
