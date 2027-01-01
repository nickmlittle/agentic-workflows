"""The new chat screens: what goes where, and what may be sent (run with Node where that's installed)."""

from test_page_now import NEW, js as now_js, needs_node, wait
from test_page_work import OLDER, SHA, attempt, saw, work


def js(expression, **given):
    return now_js(expression, rules=NEW / "chat-rules.js", **given)


def conv(id, made="1", project="p1", stream=None, attempt=None, away=None, title=""):
    return {"id": id, "project": project, "made": made, "stream": stream, "attempt": attempt, "away": away, "title": title}


LEAD, QUICK = conv("c1"), conv("c2", made="2", title="A quick one")
TALK, SIDE = conv("c3", made="3", stream="s1"), conv("c4", made="4", stream="s1", title="Fees")
BUILDER = conv("c5", made="5", stream="s1", attempt="a1")
ALL = [QUICK, LEAD, SIDE, TALK, BUILDER]


@needs_node
def test_two_quick_chats_of_a_project_are_never_called_the_same():
    chats = [conv("c2", made="2"), conv("c1"), conv("c3", made="3", project="p2"),
             conv("c4", made="4", title="Fees"), conv("c5", made="5", title="Fees"), TALK, BUILDER]
    assert js("[...r.namesApart(chats, [{id: 's1', state: 'under way'}])]", chats=chats) == [
        ["c1", "New chat"], ["c2", "New chat 2"], ["c3", "New chat"], ["c4", "Fees"], ["c5", "Fees 2"]]


@needs_node
def test_a_dropped_streams_chats_are_named_apart_as_quick_ones():
    chats = [conv("c1"), conv("c2", made="2", stream="s2"), conv("c3", made="3", stream="s3"), TALK]
    streams = [{"id": "s1", "state": "under way"}, {"id": "s2", "state": "dropped"}, {"id": "s3", "state": "dropped"}]
    assert js("[...r.namesApart(chats, streams)]", chats=chats, streams=streams) == [
        ["c1", "New chat"], ["c2", "New chat 2"], ["c3", "New chat 3"]]


@needs_node
def test_the_address_says_which_screen():
    assert js("r.route(h)", h="#chat/c%201") == {"view": "chat", "id": "c 1"}
    assert js("r.route(h)", h="#chats") == {"view": "chats", "id": ""}
    assert js("r.route(h)", h="#new") == {"view": "new", "id": ""}
    assert js("r.route(h)", h="") == {"view": "now", "id": ""}
    assert js("r.route(h)", h="#chat/%E0%A4%A") == {"view": "now", "id": ""}
    assert js("r.talk('c 1')") == "#chat/c%201"
    assert js("r.talk('c 1', 'p 2')") == "#chat/c%201/p%202"
    assert js("r.route(h)", h="#chat/c%201/p%202") == {"view": "chat", "id": "c 1", "plan": "p 2"}


@needs_node
def test_a_streams_chats_are_its_tabs():
    assert [one["id"] for one in js("r.tabs(c, all)", c=SIDE, all=ALL)] == ["c3", "c4"]
    assert [one["id"] for one in js("r.tabs(c, all)", c=QUICK, all=ALL)] == ["c2"]
    assert [one["id"] for one in js("r.tabs(c, all)", c=TALK, all=[TALK, {**SIDE, "away": "x"}])] == ["c3"]


@needs_node
def test_only_a_quick_or_side_chat_can_be_put_away():
    # The project's first chat is a quick one like any other: none stands for the project.
    assert [js("r.canPutAway(c, all)", c=one, all=ALL) for one in (LEAD, QUICK, TALK, SIDE, BUILDER)] == [True, True, False, True, False]


def ids(chats):
    return [one["id"] for one in chats]


def listed(conversations, streams=(), plans=(), waits=()):
    found = js("r.loose(c, s, p, w)", c=list(conversations), s=list(streams), p=list(plans), w=list(waits))
    return ids(found["quick"]), [(one["chat"]["id"], one["name"]) for one in found["planning"]], ids(found["away"])


@needs_node
def test_the_chats_under_no_stream_are_the_quick_ones_the_planning_ones_and_those_put_away():
    under = [{"id": "s1", "state": "under way"}]
    assert listed(ALL, under) == (["c1", "c2"], [], [])
    plan = {"conversation": "c2", "stream": None, "content": {"outcome": "A second harbour."}}
    assert listed(ALL, under, [plan]) == (["c1"], [("c2", "A second harbour.")], [])
    assert listed(ALL, under, [{**plan, "content": {"outcome": ""}}])[1] == [("c2", "A quick one")]
    # Once there's a stream, its row is the way to the chat.
    assert listed([{**QUICK, "stream": "s1"}], under, [plan]) == ([], [], [])


@needs_node
def test_no_chat_is_lost_from_the_list():
    dropped = [{"id": "s1", "state": "dropped"}]
    assert listed(ALL, dropped)[0] == ["c1", "c2", "c3", "c4"]
    away = [{**LEAD, "away": "x"}, {**SIDE, "away": "x"}]
    under = [{"id": "s1", "state": "under way"}]
    assert listed(away, under) == ([], [], ["c1", "c4"])
    # A question that waits in one that was put away isn't hidden among the finished.
    assert listed(away, under, waits=[{"conversation": "c1"}]) == (["c1"], [], ["c4"])


@needs_node
def test_a_streams_questions_are_in_its_first_chat():
    from_builder = {**wait(), "conversation": "c5", "stream": "s1"}
    own = {**wait(), "conversation": "c4", "stream": "s1"}
    assert js("r.waitsHere(w, c, all)", w=[from_builder, own], c=TALK, all=ALL) == [from_builder]
    assert js("r.waitsHere(w, c, all)", w=[from_builder, own], c=SIDE, all=ALL) == [own]
    assert js("r.waitsHere(w, c, all)", w=[from_builder, own], c=BUILDER, all=ALL) == [from_builder]


@needs_node
def test_the_chat_that_planned_a_stream_is_its_main_one():
    plans = [{"id": "a", "stream": "s1", "conversation": "c4", "made": "5"}]
    assert js("r.mainChat('s1', all, p)", all=ALL, p=plans)["id"] == "c4"
    assert js("r.mainChat('s1', all)", all=ALL)["id"] == "c3"
    assert ids(js("r.tabs(c, all, p)", c=TALK, all=ALL, p=plans)) == ["c4", "c3"]
    assert [js("r.canPutAway(c, all, p)", c=one, all=ALL, p=plans) for one in (TALK, SIDE)] == [True, False]
    from_builder = {**wait(), "conversation": "c5", "stream": "s1"}
    assert js("r.waitsHere(w, c, all, p)", w=[from_builder], c=SIDE, all=ALL, p=plans) == [from_builder]
    assert js("r.waitsHere(w, c, all, p)", w=[from_builder], c=TALK, all=ALL, p=plans) == []


@needs_node
def test_a_phones_plan_tab_counts_the_plans_questions_and_no_work_to_start():
    plan, asked = {**wait("plan"), "decision": "a"}, {**wait("question"), "decision": "b"}
    start = {**wait("work"), "decision": "c"}
    assert js("r.planCount(a, p)", a=[plan], p=[plan, asked, start]) == 2
    assert js("r.planCount(a, p)", a=[], p=[start]) == 0


@needs_node
def test_a_typed_yes_is_never_taken_for_an_answer():
    assert js("r.refusesYes('yes', w)", w=[wait()]) is True
    assert js("r.refusesYes('yes, but first the harbour', w)", w=[wait()]) is False
    assert js("r.refusesYes('ok', w)", w=[wait("tickets")]) is False
    assert js("r.refusesYes('ok', w)", w=[]) is False


@needs_node
def test_the_plan_beside_a_chat_is_its_streams_or_its_own():
    plans = [{"id": "a", "stream": "s1", "conversation": "c3"}, {"id": "b", "stream": None, "conversation": "c2"}]
    assert js("r.planFor(c, p)", c=SIDE, p=plans)["id"] == "a"
    assert js("r.planFor(c, p)", c=QUICK, p=plans)["id"] == "b"
    assert js("r.planFor(c, p)", c=LEAD, p=plans) is None
    assert js("r.planFor(c, p)", c=BUILDER, p=plans) is None


@needs_node
def test_the_plan_that_the_address_names_is_the_one_beside_the_chat():
    plans = [{"id": "a", "project": "p1", "stream": "s1", "conversation": "c2"},
             {"id": "b", "project": "p1", "stream": "s2", "conversation": "c2"},
             {"id": "x", "project": "p2", "stream": "s3", "conversation": "c9"}]
    assert js("r.planFor(c, p, 'b')", c=QUICK, p=plans)["id"] == "b"
    assert js("r.planFor(c, p, 'x')", c=QUICK, p=plans)["id"] == "a"  # another project's
    assert js("r.planFor(c, p, 'b')", c=BUILDER, p=plans) is None

    def question(plan, conversation):
        return {**wait("plan"), "decision": plan, "conversation": conversation, "about": {"plan": plan}}

    shed, garden = question("b", "c2"), question("a", "c3")
    ask = "r.planQuestions(w, here, c, wanted)"
    assert js(ask, w=[shed, garden], here=[shed], c=QUICK, wanted="") == [shed]
    assert js(ask, w=[shed, garden], here=[shed], c=QUICK, wanted="a") == [shed, garden]  # asked in another chat
    assert js(ask, w=[garden], here=[], c=BUILDER, wanted="a") == []
    # Another plan's question doesn't take the place of the one that was opened, until it's asked for.
    assert js("r.asked(a, '', 'a')", a=[shed]) is None
    assert js("r.asked(a, '', 'a')", a=[shed, garden]) == garden
    assert js("r.asked(a, 'b', 'a')", a=[shed, garden]) == shed


def test_a_chat_keeps_its_plan_to_open_once_nothing_in_it_waits():
    plan, building, done = {"id": "a"}, {"state": "under way"}, {"state": "done"}
    ask = "r.hasPane({ planAsks: [], ...it })"
    assert js(ask, it={"plan": plan, "stream": building, "shown": building})
    assert js(ask, it={"plan": plan})
    assert js(ask, it={"planAsks": [{}]})
    assert not js(ask, it={})
    assert js(ask, it={"plan": plan, "stream": done})  # a finished stream's plan can still be read
    assert not js(ask, it={"task": {"id": "t"}, "plan": plan})


@needs_node
def test_a_chat_that_two_streams_open_is_read_for_the_one_whose_plan_the_link_names():
    plan = {"id": "b", "stream": "s2"}
    assert js("r.selected(c, p, 'b')", c=TALK, p=plan) == "s2"
    assert js("r.selected(c, p)", c=TALK, p=plan) == "s1"  # no link names it
    assert js("r.selected(c, p, 'b')", c=TALK, p={"id": "b", "stream": None}) == "s1"


@needs_node
def test_a_dropped_streams_chat_is_read_as_the_quick_chat_it_is_listed_as():
    plans = [{"id": "a", "project": "p1", "stream": "s1", "conversation": "c3"},
             {"id": "b", "project": "p1", "stream": None, "conversation": "c3"}]
    given = {"c": TALK, "p": plans, "s": [{"id": "s1", "state": "dropped"}]}
    listed = js("r.asListed(c, s, p)", **given)
    assert listed["conv"]["stream"] is None and [one["id"] for one in listed["plans"]] == ["b"]
    assert [one["id"] for one in js("r.asListed(c, s, p, 'a')", **given)["plans"]] == ["a", "b"]  # asked for by name
    assert js("r.asListed(c, s, p).conv.stream", c=BUILDER, p=plans, s=given["s"]) == "s1"


@needs_node
def test_the_pane_shows_the_plan_that_was_asked_for():
    asks = [{"decision": "d1"}, {"decision": "d2"}]
    assert js("r.asked(a, 'd2')", a=asks) == {"decision": "d2"}
    assert js("r.asked(a, '')", a=asks) == {"decision": "d1"}
    assert js("r.asked(a, 'gone')", a=asks) == {"decision": "d1"}
    assert js("r.asked([], 'd1')") is None


@needs_node
def test_a_builders_continue_ends_only_a_pause_of_its_own():
    ask = "r.pauses({ paused: own }, { state }, stopped)"
    assert js(ask, own=None, state="under way", stopped=False) == {"press": "Pause", "note": ""}
    assert js(ask, own="x", state="under way", stopped=False) == {"press": "Continue", "note": ""}
    assert js(ask, own=None, state="paused", stopped=False) == {"press": "", "note": "Paused with its stream"}
    assert js(ask, own="x", state="under way", stopped=True) == {"press": "Continue", "note": "Paused with all work"}


@needs_node
def test_a_builder_that_has_finished_is_told_nothing():
    assert js("r.finished(a)", a={"state": "finished"}) is True
    assert js("r.finished(a)", a={"state": "going"}) is False
    assert js("r.finished(undefined)") is False


@needs_node
def test_earlier_goes_back_from_the_first_place_on_screen():
    assert js("r.firstPlace(e)", e=[{"place": 512}, {"place": 500}, {"place": 530}]) == 500


@needs_node
def test_a_builders_steps_are_those_of_its_work():
    one = work("first review", [attempt("build"), attempt("first review", state="going")])
    shown = js("r.steps(one)", one=one)
    assert [step["name"] for step in shown["list"]] == ["Build", "First review", "Fix", "Second review", "Final fixes",
                                                        "Merge"]
    assert [step["how"] for step in shown["list"]] == ["done", "going", "waiting", "waiting", "waiting", "waiting"]
    assert [step["current"] for step in shown["list"]] == [False, True, False, False, False, False]
    assert shown["list"][-1]["words"] == "by itself"


@needs_node
def test_a_skipped_step_says_that_it_was_skipped():
    one = work("done", skipped=("second review", "final fixes"))
    skipped = [(step["name"], step["words"]) for step in js("r.steps(one)", one=one)["list"] if step["how"] == "skipped"]
    assert skipped == [("Second review", "not needed"), ("Final fixes", "not needed")]
    one["stages"][3]["skipped_by"] = "lead"
    assert js("r.steps(one)", one=one)["list"][3]["words"] == "skipped"


@needs_node
def test_tests_that_go_on_are_told_before_those_that_failed_earlier():
    failed = saw("checks", "build", passed=False, sha=OLDER, command="make check", seconds=96.0,
                 said="2 failed, 610 passed in 96s")
    one = work("second review", [attempt("build"), attempt("first review"), attempt("fix"),
                                 attempt("second review", state="going", sha=SHA)], [failed])
    one["stages"][0]["sha"] = OLDER  # what Build made, and the tests failed on
    one["checking"] = {"seconds": 42.0, "said": "", "count": None}
    told = js("r.steps(one)", one=one)["tests"]
    assert [run["name"] for run in told] == ["Tests, after the fix", "Tests, after the build"]
    assert [run["cls"] for run in told] == ["", "bad"]


@needs_node
def test_a_finished_stream_is_still_found_for_its_chat():
    now = {"projects": [{"streams": [{"id": "s1"}]}], "over": [{"id": "s2", "state": "done"}]}
    assert js("r.progress(now, 's2')", now=now) == {"id": "s2", "state": "done"}
    assert js("r.progress(now, 's1')", now=now) == {"id": "s1"}


def answered(kind="work", answer="yes", title="", question="Start this work?", id="d1", **more):
    return {"kind": "decision", "place": 1, "decision": {
        "id": id, "kind": kind, "state": "answered", "choices": [answer], "question": question, "words": "",
        "options": [{"id": "yes", "label": "Yes, start it"}, {"id": "no", "label": "No"}], "about": {"title": title}, **more}}


@needs_node
def test_an_answered_question_is_one_plain_line():
    assert js("r.answeredLine(d)", d=answered(title="Guest checkout")["decision"]) == "You chose “Yes, start it”: Guest checkout"
    plan = answered(kind="plan", about={"outcome": "A second harbour."})["decision"]
    assert js("r.answeredLine(d)", d=plan) == "You chose “Yes, start it”: A second harbour."
    words = answered(kind="said", question="Which card?", choices=[], words="the blue one ")["decision"]
    assert js("r.answeredLine(d)", d=words) == "You wrote “the blue one”: Which card?"
    fix = answered(title="The gate squeaks", outcome={"flow": {"words": "It squeaks."}})["decision"]
    assert js("r.answeredLine(d)", d=fix) == "ae started the fix, as you asked: The gate squeaks"


@needs_node
def test_the_same_answer_to_work_that_follows_is_one_line():
    a, b, c = (answered(title=title, id=title) for title in ("A", "B", "C"))
    no = answered(title="D", id="D", answer="no")
    short = js("r.inShort(list)", list=[a, b, c, no])
    assert [[one["decision"]["id"], [d["id"] for d in one.get("also", [])]] for one in short] == [["A", ["B", "C"]], ["D", []]]
    assert js("r.answeredLine(d, also)", d=a["decision"], also=short[0]["also"]) == "You chose “Yes, start it” for 3: A, B, C"
    # Only work that was proposed comes in runs: other questions keep a line each, and so does what's still asked.
    said = answered(kind="said", id="s")
    opened = answered(title="E", id="E", state="open")
    assert len(js("r.inShort(list)", list=[said, said, opened, opened])) == 4


@needs_node
def test_the_pane_pins_the_questions_of_the_stream_it_shows():
    def question(conversation, stream):
        return {**wait(), "conversation": conversation, "stream": stream}

    own, builder, none, other = question("c3", "s1"), question("c5", "s1"), question("c3", None), question("c9", "s2")
    every = [own, builder, none, other]
    ask = "r.pinned(w, here, c, shown)"
    assert js(ask, w=every, here=[own, builder, none], c=TALK, shown="s1") == [own, builder, none]
    # Read for another stream than the chat's: that one's, and none of the chat's own, which go under the box.
    assert js(ask, w=every, here=[own, builder, none], c=TALK, shown="s2") == [other]
    assert js(ask, w=every, here=[own, none], c=QUICK, shown=None) == [none]


# Opening any agent, review or merge (390).


@needs_node
def test_the_address_of_a_merge_says_which_screen():
    assert js("r.route(h)", h="#work/t%201/merge") == {"view": "work", "id": "t 1", "step": "merge"}
    assert js("r.route(h)", h="#work/t1") == {"view": "work", "id": "t1"}


@needs_node
def test_a_step_in_the_bar_says_which_stage_and_who_is_at_it():
    one = work("first review", [attempt("build"), attempt("first review", state="going")])
    first, review, *_, merge = js("r.steps(one)", one=one)["list"]
    assert (first["stage"], first["role"]) == (one["stages"][0]["id"], "builder")
    assert review["role"] == "reviewer"
    assert (merge["role"], merge["stage"]) == ("ae", one["stages"][-1]["id"])


@needs_node
def test_tapping_a_review_opens_the_chat_of_who_reviewed_it_and_of_its_latest_try():
    tries = [attempt("build"), attempt("first review"), attempt("first review", state="going")]
    tries[2]["id"], tries[2]["number"] = "again", tries[1]["number"] + 1
    one = work("first review", tries)
    one["worker_conversations"] = [{"id": f"c-{each['id']}", "attempt": each["id"]} for each in tries]
    assert js("r.agentOf(one, one.stages[1].id)", one=one) == "c-again"
    assert js("r.agentOf(one, one.stages[0].id)", one=one) == f"c-{tries[0]['id']}"
    assert js("r.agentOf(one, one.stages[2].id)", one=one) == ""  # not begun
    assert js("r.agentOf(one, one.stages.at(-1).id)", one=one) == ""  # a merge has no chat


@needs_node
def test_the_bar_as_drawn_says_how_long_a_step_took_and_took_last_time():
    one = work("first review", [attempt("build"), attempt("first review", state="going")])
    one["attempts"][0].update(began="2026-03-01T10:00:00Z", ended="2026-03-01T10:06:00Z")
    one["last_times"] = {"fix": 120, "done": 100}
    words = [step["words"] for step in js("r.steps(one)", one=one)["list"]]
    assert words[0] == "6 min"
    assert words[2] == "last time 2 min"
    assert words[-1] == "last time 2 min"


@needs_node
def test_a_step_that_has_not_begun_says_so_when_it_is_tapped():
    assert js("r.noAgent(s, l)", s={"how": "waiting", "words": "x"}, l=360) == "Not started. Last time 6 min here."
    assert js("r.noAgent(s, l)", s={"how": "waiting", "words": "x"}, l=None) == "Not started."
    assert js("r.noAgent(s, l)", s={"how": "skipped", "words": "not needed"}, l=None) == "Left out: not needed."


@needs_node
def test_what_is_typed_says_who_it_goes_to():
    assert js("['builder', 'reviewer', 'designer'].map(r.roleOf)") == ["developer", "reviewer", "designer"]
