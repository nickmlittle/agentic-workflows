"""The card of a held start, as the chat shows it (run with Node where that's installed)."""

from test_page_chats import js
from test_page_now import needs_node


def held(state="held", why="", at=100.0, **part):
    one = {"title": "One email", "screen": False, "out": False, **part}
    return {"id": "h1", "state": state, "why": why, "at": at, "parts": [one, {"title": "Totals", "screen": True, "out": False}]}


def card(given, now=93.5, writing=False):
    return js("r.heldCard(h, now, writing)", h=given, now=now, writing=writing)


@needs_node
def test_before_it_starts_it_names_each_part_and_counts_down():
    shown = card(held())
    assert [(one["title"], one["kind"]) for one in shown["parts"]] == [("One email", "fix"), ("Totals", "drawn first")]
    assert shown["count"] == "Starts in 7 s."
    assert card(held(), writing=True)["count"] == "Waits while you type."
    assert card(held(), now=200.0)["count"] == "Starts in 0 s."


@needs_node
def test_dont_start_leaves_a_way_to_start_it_after_all():
    shown = card(held("dropped", "you"))
    assert (shown["words"], shown["again"]) == ("Not started. Nothing was changed.", True)
    assert card(held("dropped", "late"))["again"]
    assert not card(held("dropped", "more"))["again"]
    assert card(held("dropped", "more"))["words"] == "Not started: you added something."


@needs_node
def test_once_started_it_lists_what_began_and_what_was_left_out():
    shown = card(held("started", task="t1", out=True))
    assert [one["title"] for one in shown["started"]] == ["Totals"]
    assert shown["words"] == "Left out: One email."


@needs_node
def test_the_card_stands_in_the_talk_where_the_line_is():
    entry = {"id": "e1", "made": "2027-01-01T10:00:00Z", "place": 3, "kind": "note", "by": "lead", "state": "done",
             "text": "Starting two fixes.", "data": {"how": "one line", "held": "h1"}, "session": None, "design_set": None}
    from test_page_now import NEW
    from test_page_now import js as now_js
    (item,) = now_js("r.items(e, new Map())", rules=NEW.parent / "rules.js", e=[entry])
    assert (item["k"], item["held"], item["text"]) == ("held", "h1", "Starting two fixes.")


@needs_node
def test_the_talk_never_says_that_they_pressed_yes_for_what_ran_out_unstopped():
    entry = {"id": "e2", "made": "2027-01-01T10:00:10Z", "place": 4, "kind": "question", "by": "lead", "state": "done", "text": "",
             "data": {}, "session": None, "design_set": None, "decision": "d1"}
    decision = {"id": "d1", "kind": "work", "state": "answered", "outcome": {"yes": {"held": "h1"}}}
    from test_page_now import NEW
    from test_page_now import js as now_js
    assert now_js("r.items(e, new Map([['d1', d]]))", rules=NEW.parent / "rules.js", e=[entry], d=decision) == []


@needs_node
def test_work_that_asks_before_it_merges_never_says_that_it_merges_by_itself():
    from test_page_now import NEW
    from test_page_now import js as now_js
    rules = NEW.parent / "work-rules.js"
    work = {"task": {"agreed": {"asks_merge": True}}}
    assert now_js("r.waitsFor(w, { plan: { role: 'ae' } })", rules=rules, w=work) == "Asks you before it merges"
    assert now_js("r.under(w, { how: 'waiting', kind: 'merge', stage: null })", rules=rules, w=work) == ["asks you"]
