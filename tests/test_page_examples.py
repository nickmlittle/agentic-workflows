"""The owner's five examples for the page of a piece of work, each with its own words.

The engine, git and the records are real, and the page's rules get them just as the service tells of
them. The agents are the tests' own: see `simulated_work`.
"""

import json
from types import SimpleNamespace

import pytest
from simulated_work import BUILT, MUST
from test_page_rules import NODE, RULES, js
from test_page_work import r
from engine_tools import approved, bench  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401

from ae.errors import AeError
from ae.service.web import Requests

pytestmark = [pytest.mark.git, pytest.mark.skipif(not NODE, reason="needs Node"), pytest.mark.usefixtures("asks_first")]


def told(bench):  # noqa: F811
    """A piece of work as the page has it."""
    there = SimpleNamespace(doing=lambda task: "", on_github=lambda task: None, works=bench.works)
    answer = json.loads(json.dumps(Requests(bench.store, there).work(bench.task)))
    return {**answer.pop("work"), **answer}


def said_in(bench):  # noqa: F811
    """What each try's agent said and did, by the try."""
    return {one["attempt"]: bench.store.conversation(one["id"])["entries"] for one in told(bench)["worker_conversations"]}


def line(bench):  # noqa: F811
    asked = [one for one in bench.open_questions() if one["kind"] != "work"]
    return r("w.line(one, { question: asked[0] })", one=told(bench), asked=asked)


def main(git, repo):
    return git("rev-parse", "main", cwd=repo)


def test_writing_yes_approves_nothing_only_the_questions_own_choices_do(bench, git, repo):  # noqa: F811
    """1. Writing "yes" approves nothing. Only the question's own choices do."""
    assert js("['yes', 'Yes.', 'ok', 'go ahead', '1'].every(r.likeAnAnswer)")  # so the page doesn't even send it
    before = main(git, repo)
    bench.propose()
    bench.goes_on()
    lead = bench.work.task["conversation"]
    bench.store.say(lead, "yes", "1")  # and if it does
    bench.goes_on()
    assert bench.question("work")["state"] == "open" and not bench.tools.opened
    bench.answer("work", "yes")
    bench.goes_on()
    bench.store.say(lead, "Yes, merge it", "2")
    bench.goes_on()
    assert bench.question("merge")["state"] == "open" and main(git, repo) == before
    with pytest.raises(AeError):
        bench.answer("merge", words="yes")
    bench.answer("merge", "yes")
    bench.goes_on()
    assert main(git, repo) == bench.work.stages[-1]["sha"] != before


def test_the_talk_with_the_lead_is_not_interrupted_and_a_draft_is_never_lost(approved):  # noqa: F811
    """2. While work goes on, the talk with the lead isn't interrupted: the work is one line at the top, and a draft is never
    lost."""
    lead = approved.work.task["conversation"]
    before = approved.store.conversation(lead)["entries"]
    approved.tools.does = lambda session, text: None
    builder = approved.begins()
    at_first = line(approved)
    assert at_first["words"].startswith("Building, since ")
    approved.says_a_bit(builder)
    assert line(approved) == at_first  # it changes when a stage does, and not in between
    approved.builds(builder, "build")
    approved.tools.does = approved.does
    approved.goes_on()
    assert line(approved)["words"] == 'Merge "The gate"?'
    assert approved.store.conversation(lead)["entries"] == before

    page = ("globalThis.matchMedia = () => ({}); const kept = {}; globalThis.localStorage = { getItem: (one) => kept[one] ?? null, "
            "setItem: (one, text) => { kept[one] = text; } };")
    kit = RULES.with_name("kit.js").as_uri()
    assert js(f"await (async () => {{ {page} const one = await import('{kit}?1'); one.draft('lead', 'Half a sen'); one.draft('w-build', 'And'); "
              f"one.draft('ask-1', 'x'); one.draft('ask-1', ''); return (await import('{kit}?2')).drafts; }})()") == {
        "lead": "Half a sen", "w-build": "And"}  # as when the page is loaded again


def test_the_merge_question_names_one_commit_and_keeps_apart_who_says_what(approved, git):  # noqa: F811
    """3. The merge question names one commit, and keeps apart what ae checked, what the agents say and what nobody checked. If
    the last changes weren't reviewed, there's no plain yes."""
    approved.goes_on()
    asked = approved.question("merge")
    asks = r("w.mergeAsks(d, one)", d=asked, one=told(approved))
    assert asks["plain"] and asked["about"]["sha"].startswith(asks["sha"]) and len(asks["sha"]) == 7
    assert asked["about"]["sha"] == git("rev-parse", "HEAD", cwd=approved.folder)
    checked, nobody = [[one["text"] for one in asks[name]] for name in ("checked", "nobody")]
    assert checked == ["make check", "It goes into main without conflicts", "The last review was of this commit"]
    assert nobody[0].startswith("No agent has seen this.") and "Whether it shuts in the wind." in nobody
    assert not set(checked) & set(nobody)


def test_without_a_review_of_the_last_changes_there_is_no_plain_yes(approved):  # noqa: F811
    """3, its second half."""
    approved.finds = [[MUST], [MUST]]
    approved.goes_on()
    asked = approved.question("merge")
    asks = r("w.mergeAsks(d, one)", d=asked, one=told(approved))
    assert not asks["plain"] and asks["nobody"][0]["head"] == "The last changes."
    assert [one["id"] for one in asks["options"]] == ["unreviewed", "round", "no"]
    assert "though nobody reviewed the last changes" in asks["options"][0]["label"]
    assert "The last review was of this commit" not in [one["text"] for one in asks["checked"]]
    with pytest.raises(AeError):
        approved.answer("merge", "yes")


def test_asking_for_something_else_at_the_merge_merges_nothing(approved, git, repo):  # noqa: F811
    """4. Asking for something else at the merge merges nothing."""
    before = main(git, repo)
    approved.goes_on()
    asked = approved.question("merge")
    first = r("w.mergeAsks(d, one)", d=asked, one=told(approved))["first"]
    assert first["go"] == "Don't merge, do this first"
    with pytest.raises(AeError):  # it needs words
        approved.answer("merge", first["id"])
    approved.answer("merge", first["id"], words="Paint it green")
    approved.goes_on()
    assert main(git, repo) == before and "Paint it green" in approved.asked[-1][1]
    again = approved.question("merge")
    asks = r("w.mergeAsks(d, one)", d=again, one=told(approved))
    assert again["about"]["sha"] != asked["about"]["sha"] and not asks["plain"]
    assert asks["since"] == 'You wanted this first: "Paint it green"'
    assert r("w.stands(one, one.stages.find((s) => s.name === 'changes 1')).how", one=told(approved)) == "done"


def test_what_changed_nothing_is_asked_again_with_what_the_builder_said(approved):  # noqa: F811
    """4, if there was nothing to do: the same commit, and no more agents by themselves."""
    approved.goes_on()
    asked, does = approved.question("merge"), approved.tools.does

    def nothing(session, text):
        if approved.at_work.stage["name"] == "changes 1":
            approved.reports(session, {**BUILT, "summary": "It's green already."})
        else:
            does(session, text)

    approved.tools.does = nothing
    approved.answer("merge", "first", words="Paint it green")
    approved.goes_on()
    again = approved.question("merge")
    assert again["id"] != asked["id"] and again["about"]["sha"] == asked["about"]["sha"]
    asks = r("w.mergeAsks(d, one)", d=again, one=told(approved))
    assert "Nothing is different since then." in asks["since"] and asks["answered"] == "It's green already."


@pytest.mark.parametrize("how", ["killed", "again"])
def test_ae_stopped_in_the_middle_of_a_stage_says_what_happened_and_goes_on(approved, how):  # noqa: F811
    """5. ae is stopped in the middle of a stage and started again: the page says what happened, and the work goes on."""
    approved.tools.does = lambda session, text: None
    approved.says_a_bit(approved.begins())
    (approved.folder / "half.txt").write_text("half\n")
    getattr(approved, how)()
    approved.begins()
    this = told(approved)
    log = r("w.log(one, one.stages[0], (a) => said[a.id] ?? [], new Map())", one=this, said=said_in(approved))
    told_by_ae = [one["text"] for one in log if one["k"] == "said"]
    assert len(told_by_ae) == 2 and told_by_ae[0] == "Cut off when ae stopped."
    assert told_by_ae[1].startswith("ae looked first.") and "half.txt" in told_by_ae[1]
    assert "The builder goes on from there" in told_by_ae[1]
    assert line(approved)["words"].startswith("Building, since ")
    approved.tools.does = approved.does
    approved.git_add(approved.folder)
    approved.builds(approved.tools.opened[-1], "build")
    approved.goes_on()
    assert approved.question("merge")["state"] == "open"
