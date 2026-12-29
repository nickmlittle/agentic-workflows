"""What the page makes of what ae keeps: its rules, run with Node where that's installed."""

import json
import shutil
import subprocess
from pathlib import Path

import pytest

import ae.service

RULES = Path(ae.service.__file__).with_name("page") / "rules.js"
NODE = shutil.which("node")
NODE_MAY_TAKE = 120  # seconds, so that one that hangs ends. A first start on a busy Windows took over 30
pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")


def js(expression, **given):
    """The value of some JavaScript that uses the rules as `r` and what's given by name."""
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in given.items())
    code = f"import * as r from {json.dumps(RULES.as_uri())};\n{names}" \
           f"process.stdout.write(JSON.stringify({expression}) ?? 'null');"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def entry(place, kind="message", by="owner", text="", state="done", decision=None, session="s", **data):
    return {"id": f"e{place}", "place": place, "kind": kind, "by": by, "text": text, "state": state,
            "decision": decision, "session": session, "data": data, "made": f"2026-03-01T10:00:{place:02}Z"}


def test_a_conversation_in_the_order_it_is_drawn():
    entries = [
        entry(1, text="Hi"),
        entry(2, "activity", "lead", "a.py", what="read"), entry(3, "activity", "lead", "ls", what="run"),
        entry(9, by="lead", text="Hello"),
        entry(10, text="Gone", state="cut off", how="taken back"),
        entry(11, text="Later", state="waiting", session=None),
        entry(12, "note", "ae", how="interrupted"),
        entry(13, "note", "ae", "No", session=None, how="missing"),
        entry(14, "question", "lead", decision="d"), entry(15, "question", "lead", decision="t"),
    ]
    items = js("r.items(entries, new Map(decisions))", entries=entries,
               decisions=[["d", {"kind": "permission"}], ["t", {"kind": "tickets"}]])
    assert [(one["k"], one.get("text")) for one in items] == [
        ("me", "Hi"), ("act", None), ("lead", "Hello"), ("note", ""), ("ask", None), ("set", None)]
    assert (len(items[1]["steps"]), items[1]["secs"], items[1]["live"]) == (2, 7, False)
    assert js("r.sumUp(steps)", steps=items[1]["steps"]) == "Read 1 file, ran 1 command"


def test_a_limit_is_in_the_conversation_only_if_it_cut_something_off():
    entries = [entry(1, by="lead", text="Hello"), entry(2, "note", "ae", session=None, how="limit", cut=False)]
    assert [one["k"] for one in js("r.items(e, new Map())", e=entries)] == ["lead"]
    entries[1]["data"].update(cut=True, over=True)
    assert [one["k"] for one in js("r.items(e, new Map())", e=entries)] == ["lead", "note"]


def test_it_says_when_the_lead_is_at_work():
    got = js("[r.items([e], new Map(), true), r.items([e, a], new Map(), true), r.items([e, q], new Map([['d', d]]), true)]",
             e=entry(1, text="Hi"), a=entry(2, "activity", "lead", "ls", what="run"),
             q=entry(2, "question", "lead", decision="d"), d={"kind": "permission", "state": "open"})
    assert [one[-1]["k"] for one in got] == ["act", "act", "ask"]
    assert got[0][-1]["steps"] == [] and got[1][-1]["live"]


@pytest.mark.parametrize("notes, how", [
    ([], None), ([{"how": "limit", "until": 9}], "limit"), ([{"how": "limit", "over": True}], None),
    ([{"how": "missing"}, {"how": "signed out"}], "signed out"),
])
def test_what_is_in_the_way(notes, how):
    entries = [entry(number, "note", "ae", session=None, **one) for number, one in enumerate(notes, 1)]
    found = js("r.trouble(entries)", entries=[*entries, entry(8, "note", "ae", how="failed")])
    assert (found or {}).get("how") == how


def test_words_that_look_like_an_answer():
    answers = ["yes", "Yes.", "ok!", "no", " 1 ", "approve all", "go ahead"]
    others = ["yes, but leave out 12", "no idea", "leave out 12", "Which one?", "ok so what's next"]
    assert js("a.map(r.likeAnAnswer)", a=answers) == [True] * len(answers)
    assert js("a.map(r.likeAnAnswer)", a=others) == [False] * len(others)


def test_how_a_set_of_ticket_changes_stands():
    changes = [{"id": str(number), "what": "Edit", "title": "x", "why": "y"} for number in (1, 2, 3)]

    def stands(state="answered", choices=None, **outcome):
        found = js("r.set(d)", d={"about": {"name": "Tidy", "changes": changes}, "state": state, "choices": choices,
                                  "outcome": {key[1:]: {"state": how} for key, how in outcome.items()}})
        return found["state"], found["made"], found["failed"], [row["res"] for row in found["rows"]]

    assert stands("open") == ("open", 0, 0, ["", "", ""])
    assert stands("withdrawn")[0] == "replaced"
    assert stands(choices=[])[0] == "none"
    assert stands(choices=["1", "2"], _1="made") == ("making", 1, 0, ["made", "going", ""])
    assert stands(choices=["1", "2"], _1="made", _2="failed") == ("done", 1, 1, ["made", "failed", ""])


def test_what_a_lead_wrote_is_taken_apart_and_never_html():
    text = "First **bold** and `a < b`.\nSame paragraph.\n\n- one\n  more\n- two\n\n1. three\n\n<b>no</b>"
    assert js("r.prose(t)", t=text) == [
        {"words": [{"text": "First "}, {"bold": "bold"}, {"text": " and "}, {"code": "a < b"}, {"text": "."},
                   {"text": " "}, {"text": "Same paragraph."}]},
        {"list": [[{"text": "one"}, {"text": " more"}], [{"text": "two"}]]},
        {"list": [[{"text": "three"}]]},
        {"words": [{"text": "<b>no</b>"}]},
    ]
    assert js("r.prose('**open and `not closed')") == [{"words": [{"text": "**open and `not closed"}]}]


def test_what_a_project_shows_first():
    def stands(**given):
        usual = {"entries": [], "list": [], "session": None, "seen": 0, "here": False, "folder": "~/shop"}
        return js("r.standing(g)", g={**usual, **given})

    said = [entry(3, by="lead", text="**Done**")]
    drawn = [{"k": "lead", "text": "**Done**", "at": 5}]
    ask = {"k": "ask", "decision": {"state": "open", "kind": "permission", "question": "npm test",
                                    "about": {"what": "run"}}}
    assert stands() == {"at": 0, "about": "~/shop"}
    assert stands(entries=said, list=drawn) == {"fresh": 1, "about": "Done"}
    assert stands(entries=said, list=drawn, seen=3) == {"at": 5, "about": "Done"}
    assert stands(entries=said, list=drawn, here=True)["at"] == 5
    assert stands(session={"state": "working"}, list=drawn)["work"] == "Working"
    assert stands(session={"state": "working"}, list=[*drawn, ask]) == {
        "you": True, "about": "Done"}  # what it asks is on the list of all that needs the owner
    assert stands(list=[ask]) == {"you": True, "about": "May the lead run this? npm test"}


def test_where_work_is_on_is_the_same_on_the_page_as_in_ae():
    from ae.rules import decisions

    def one(id, choice, asked, **about):
        return {"id": id, "kind": "switch", "project": "p", "state": "answered", "choices": [choice], "asked": asked,
                "about": {"repo": "shop", "setup": "", "checks": "make check", **about}, "outcome": {}}

    first, second, no = one("1", "yes", "1"), one("2", "yes", "2", checks="make all"), one("3", "no", "3")
    off = {**one("4", "off", "4"), "about": {"ends": ["2"]}}
    still = {**one("5", "yes", "5", repo="pond"), "state": "open", "choices": None}
    for made in ([], [first], [first, second], [second, no], [second, off], [off, second], [first, still],
                 [first, one("6", "yes", "6", repo="pond")]):
        there = js("r.switched(d, 'p').map((one) => one.id)", d=made)
        assert sorted(there) == sorted(each["id"] for each in decisions.switched(made).values())
    assert js("r.switched(d, 'other')", d=[first]) == []
    for outcome in ({}, {"try": {"state": "going"}}, {"try": {"state": "passed"}}, {"try": {"state": "failed"}},
                    {"try": {"state": "failed", "anyway": True}}):
        for each in ({**first, "outcome": outcome}, {**one("7", "yes", "7", checks=""), "outcome": outcome}):
            assert js("r.tried(d)", d=each) == decisions.tried(each)


def test_the_page_and_ae_agree_on_whether_she_rips():
    from ae.rules import decisions

    def press(id, choice, **about):
        return {"id": id, "project": "p", "kind": decisions.RIPS, "state": "answered", "choices": [choice], "about": about}

    on, off, again = press("1", "yes"), press("2", "off", ends=["1"]), press("3", "yes")
    for all_of_them in ([], [on], [on, off], [on, off, again], [{**on, "project": "q"}], [{**on, "kind": "switch"}]):
        mine = [one for one in all_of_them if one["project"] == "p"]
        assert js("r.ripping(all, 'p')?.id ?? null", all=all_of_them) == (decisions.ripping(mine) or {}).get("id")
