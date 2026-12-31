"""What the page makes of a piece of work: how its stages stand, what waits for the owner, and what
each question says. Run with Node where that's installed."""

import pytest
from test_page_rules import NODE, js

from ae.rules import workflow
from ae.service import work as engine

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

SHA, OLDER, MAIN = "a41c0de" + "0" * 33, "3f2a9c1" + "0" * 33, "c90e1d2" + "0" * 33
AGENTS = {"builder": {"tool": "claude", "model": "opus", "effort": "auto"},
          "reviewer": {"tool": "codex", "model": "auto", "effort": "auto"}}
AGREED = {"what": "- A tick box", "right": ["It prints"], "checks": "make check", "repo": "shop", "into": "main",
          "lands": "github"}
TOOLS = [{"name": "claude", "label": "Claude Code", "there": True, "install": "", "not_held": ""},
         {"name": "codex", "label": "Codex", "there": True, "install": "", "not_held": ""}]


def r(expression, **given):
    """Like `js`, with the rules of this page as `w`."""
    from test_page_rules import RULES

    return js(f"await (async () => {{ const w = await import({RULES.with_name('work-rules.js').as_uri()!r}); "
              f"return {expression}; }})()", **given)


def attempt(stage, number=1, state="finished", **more):
    role = "reviewer" if "review" in stage else "ae" if stage == "done" else "builder"
    return {"id": f"{stage}-{number}", "stage": stage, "number": number, "role": role, "state": state, "how": "",
            "why": "", "tool": AGENTS.get(role, {"tool": "ae"})["tool"], "model": "auto", "sha": OLDER, "said": {},
            "began": "2026-03-01T10:00:00Z", "ended": "2026-03-01T10:14:00Z", **more}


def saw(kind, stage, number=1, passed=True, sha=SHA, **data):
    return {"id": f"{kind}-{stage}-{number}", "kind": kind, "stage": stage, "attempt": f"{stage}-{number}",
            "passed": passed, "sha": sha, "data": data, "made": "2026-03-01T10:15:00Z"}


def finding(stage, number=1, weight="must fix", state="open", came="", settled_by=None):
    return {"id": f"f-{stage}-{number}", "stage": stage, "weight": weight, "text": f"Thing {number}", "place": "a.js:1",
            "fix": "", "state": state, "came": came, "settled_by": settled_by}


def question(kind, state="open", choices=None, words="", **about):
    return {"id": f"q-{kind}-{state}", "kind": kind, "state": state, "choices": choices, "words": words, "about": about,
            "question": "?", "task": "t", "conversation": "lead", "options": [], "asked": "2026-03-01T10:20:00Z",
            "answered": None, "why": ""}


def work(now, attempts=(), evidence=(), findings=(), decisions=(), do="running", waits="", skipped=(), more=(), **task):
    """A piece of work that's at the stage `now`. Those before it are done."""
    plan = [*workflow.plan(AGENTS)]
    plan[-1:-1] = [{**plan[1 if "review" in name else 2], "name": name} for name in more]
    names = [one["name"] for one in plan]
    at = names.index(now) if now in names else len(names)
    stages = [{"id": one["name"], "name": one["name"], "plan": one, "why": "", "skipped_by": None, "sha": SHA,
               "state": "skipped" if one["name"] in skipped else "done" if place < at else "waiting",
               "began": "2026-03-01T10:00:00Z", "ended": "2026-03-01T10:14:00Z"} for place, one in enumerate(plan)]
    agreed = task.pop("agreed", AGREED)
    return {
        "task": {"id": "t", "title": "No plastic", "ticket": "31", "agreed": agreed, "workflow": plan, "version": 1,
                 "state": "going", "held": "", "base": OLDER, "tidied": "", "conversation": "lead", "branch": "31-x",
                 "worktree": "/x", "ticket_is": "", **task},
        "stages": stages, "attempts": list(attempts), "evidence": list(evidence), "findings": list(findings),
        "decisions": list(decisions), "next": {"do": do, "stage": now, "why": ""}, "waits": waits, "doing": "",
    }


def stands(this, stage, **more):
    found = r("w.stands(one, one.stages.find((s) => s.name === stage), more)", one=this, stage=stage, more=more)
    return found["how"], found["words"]


# How a stage stands


def test_a_tick_is_only_for_what_ae_checked_itself():
    ran = saw("checks", "build", command="make check", said="...\n214 passed in 3.2s\n")
    this = work("first review", [attempt("build"), attempt("first review", state="going")], [ran])
    assert stands(this, "build") == ("done", "ae ran the checks: 214 passed")
    assert stands(this, "first review") == ("going", "Going on now")
    assert stands(this, "fix") == ("waiting", "Only if there's something to fix")
    assert stands(this, "second review") == ("waiting", "After fix")
    assert stands(this, "done") == ("waiting", "Merges by itself if all is fine")
    failed = {**this, "evidence": [saw("checks", "first review", passed=False, said="2 failed, 212 passed")]}
    assert stands(failed, "build") == ("unsure", "ae ran the checks: 2 failed, 212 passed")
    without = work("first review", [attempt("build")], agreed={**AGREED, "checks": ""})
    assert stands(without, "build") == ("unsure", "ae checked nothing: there are no checks")


@pytest.mark.parametrize("said, passed, words", [
    ("== 2 failed, 212 passed in 9.1s ==", False, "2 failed, 212 passed"), ("fine", True, "passed"),
    ("boom", False, "failed"), ("999 passed", False, "failed"), ("1 failed", True, "passed"), ("", True, "passed"),
    ("3 passed, 0 failed", True, "3 passed"),
])
def test_what_the_checks_gave_goes_by_how_they_ended_and_not_by_what_they_say(said, passed, words):
    assert r("w.gave(e)", e=saw("checks", "build", passed=passed, said=said)) == words


def test_what_a_review_and_a_fix_came_to():
    found = [finding("first review", 1, state="fixed", settled_by="fix-1"),
             finding("first review", 2, "should fix", "left", "Not part of it", "fix-1"), finding("first review", 3, "note")]
    this = work("done", [attempt("build"), attempt("first review"), attempt("fix"), attempt("second review")],
                [saw("checks", "fix", said="218 passed")], found, skipped=["final fixes"])
    assert stands(this, "first review")[1] == "Found 3 things. 1 must be fixed"
    assert stands(this, "fix")[1] == "1 fixed, 1 left. ae ran the checks: 218 passed"
    assert len(r("w.findingsOf(one, one.stages[2])", one=this)) == 3  # the small one too, or it looks as if it got lost
    assert stands(this, "second review")[1] == "Found nothing to fix"
    assert stands(this, "final fixes") == ("skipped", "Skipped. The second review found nothing that has to be fixed, and the tests passed")


def test_what_waits_for_the_owner_and_what_only_waits():
    """Their own stop, their own no and a limit ask nothing new. They wait at the stage, and aren't counted."""
    mine = question("held", why=engine.YOU_STOPPED_IT)
    stopped = work("build", [attempt("build", state="stopped")], decisions=[mine], held=engine.YOU_STOPPED_IT, do="owner")
    limit = question("held", why="Reached")
    at_limit = work("build", [attempt("build", state="failed", how="limit")], decisions=[limit], do="start", waits="Reached")
    no = question("held", why="You said: No")
    refused = work("done", [], decisions=[question("merge", "answered", ["no"], sha=SHA), no], do="owner")
    out = question("held", why="Sign in")
    signed_out = work("first review", [attempt("first review", state="failed", how="signed out")], decisions=[out],
                      held="Sign in", do="owner")
    for this, asked, how, quiet in ((stopped, mine, "stopped", True), (at_limit, limit, "limit", True),
                                    (refused, no, "refused", True), (signed_out, out, "signed out", False)):
        assert r("[w.whyHeld(d, one), w.quiet(d, one)]", d=asked, one=this) == [how, quiet]
        assert stands(this, this["next"]["stage"], question=asked)[0] == ("asks" if not quiet else how)
    assert r("w.STOPPED_BY_YOU") == engine.YOU_STOPPED_IT


def test_what_waits_its_turn_says_what_for():
    place = {"for": "place", "words": "It waits its turn. Three others are at it now."}
    new = work("build", do="place", state="proposed", base="", turn=place)
    assert stands(new, "build") == ("turn", "Waits its turn. Three others are at it now")
    assert r("w.line(one)", one=new)["words"] == "Waits its turn. Three others are at it now"
    behind = {**new, "task": {**new["task"], "turn": {"for": "touches", "words": 'It waits until "A till" is over, as both change src.'}}}
    assert r("w.line(one)", one=behind)["words"] == 'Waits until "A till" is over, as both change src'
    asks = r("w.stands(one, one.stages[0], { question: q })", one=new, q=question("permission"))
    assert asks["how"] == "asks"  # the owner's question comes before it
    assert r("w.line(one)", one=work("build", do="place", state="proposed", base="", turn=None))["how"] == "going"


def test_tests_that_wait_for_other_tests_say_so_and_an_agent_that_reads_meanwhile_goes_on():
    turn = {"for": "tests", "words": 'Its tests wait until those of "A till" are over.'}
    alone = work("build", [attempt("build")], [saw("look", "build")], turn=turn)
    assert r("w.line(one)", one=alone) == {**r("w.line(one)", one=alone), "how": "turn", "words": turn["words"][:-1]}
    reads = work("first review", [attempt("build"), attempt("first review", state="going", sha=SHA)], [saw("look", "build")], turn=turn)
    line = r("w.line(one)", one=reads)
    assert line["how"] == "going" and line["words"].endswith(f". {turn['words'][:-1]}")


def test_nothing_goes_on_while_ae_is_not_running():
    this = work("build", [attempt("build", state="going")])
    assert stands(this, "build", down=True) == ("cut", "Stopped, as ae isn't running")


# The questions


def merge(**more):
    usual = {"sha": SHA, "checked": True, "fits": True, "reviewed": SHA, "main": [], "rounds": 2, "findings": [],
             "skipped": [], "unchecked": []}
    options = more.pop("options", ["yes", "round", "no"])
    return {**question("merge", **{**usual, **more}), "options": [{"id": one, "label": one, "detail": ""} for one in options]}


def the_merge(asked, before=(), **more):
    this = work("done", [attempt("build"), attempt("second review")], [saw("checks", "fix", command="make check", said="218 passed")],
                decisions=[*before, asked], **more)
    return r("w.mergeAsks(d, one)", d=asked, one=this)


def test_the_merge_question_names_one_commit_and_keeps_apart_who_says_what():
    """3. The merge question names one commit, and keeps apart what ae checked, what the agents say and what nobody
    checked. If the last changes weren't reviewed, there's no plain yes."""
    asks = the_merge(merge(unchecked=[{"stage": "build", "text": "A real payment."}]))
    assert asks["sha"] == "a41c0de" and asks["plain"]
    assert [one["text"] for one in asks["checked"]] == [
        "make check", "It goes into main without conflicts", "The last review was of this commit"]
    assert asks["nobody"] == [{"head": "How it looks.", "text": "No agent has seen this. If it changes a screen, look first at what it was to change, under What changes."},
                              {"head": "", "text": "A real payment.", "by": "the builder"}]

    asks = the_merge(merge(reviewed=OLDER, options=["unreviewed", "round", "no"]))
    assert not asks["plain"]
    assert asks["nobody"][0] == {"head": "The last changes.", "text": "No reviewer has read what came after 3f2a9c1."}
    assert [one["id"] for one in asks["options"]] == ["unreviewed", "round", "no"]
    assert "though nobody reviewed the last changes" in asks["options"][0]["label"]
    assert "a41c0de" in asks["options"][0]["label"]


def test_the_merge_question_names_files_that_may_hold_a_secret_apart_and_says_nothing_without_any():
    assert the_merge(merge())["secret"] == []
    there, gone = the_merge(merge(secrets=[{"name": "server.pem", "gone": False}, {"name": "a.key", "gone": True}]))["secret"]
    assert there == {"names": ["server.pem"], "text": "By its name, this file may hold a secret. A yes puts it into main."}
    assert gone["names"] == ["a.key"] and "earlier commits of this work still have it" in gone["text"]


def test_what_nobody_checked_is_said_once_however_many_agents_say_it():
    same = [{"stage": stage, "text": "A real payment."} for stage in ("build", "fix", "second review")]
    assert [one["text"] for one in the_merge(merge(unchecked=same))["nobody"]].count("A real payment.") == 1


def test_checks_that_are_not_on_record_for_this_commit_are_no_pass():
    this = work("done", [attempt("build")], [saw("checks", "build", sha=OLDER, command="make check", said="9 passed")])
    asks = r("w.mergeAsks(d, one)", d=merge(), one=this)
    assert asks["nobody"][0]["head"] == "Whether it works." and "make check" not in [one["text"] for one in asks["checked"]]


def test_without_checks_nothing_looks_like_a_pass():
    asks = the_merge(merge(checked=False), agreed={**AGREED, "checks": ""})
    assert asks["nobody"][0]["head"] == "Whether it works."
    assert not any(one["mark"] == "✓" for one in asks["checked"])


def test_a_yes_that_was_not_used_is_told_with_what_is_different():
    before = [question("merge", "answered", ["yes"], sha=OLDER)]
    asks = the_merge(merge(main=[MAIN], reviewed=OLDER), before)
    assert asks["before"] == "3f2a9c1" and asks["plain"] and "none of the work itself is different" in asks["since"]
    assert the_merge(merge(), [question("merge", "answered", ["yes"], sha=SHA)])["before"] == ""
    assert the_merge(merge(), [question("merge", "answered", ["no"], sha=OLDER)])["before"] == ""


def test_a_repair_says_what_clashed_and_that_nobody_reviewed_it():
    before = [question("merge", "answered", ["yes"], sha=OLDER)]
    repaired = [{"main": MAIN, "why": "There's a conflict with what's new on main.", "files": ["src/mail/order.js"]}]
    asks = the_merge(merge(reviewed=OLDER, repaired=repaired, options=["unreviewed", "first", "round", "no"]), before)
    assert not asks["plain"] and asks["before"] == "3f2a9c1" and asks["nobody"][0]["head"] == "The last changes."
    assert "changed the same lines as this work in src/mail/order.js" in asks["since"]
    asks = the_merge(merge(reviewed=OLDER, repaired=[{**repaired[0], "files": []}], options=["unreviewed", "round", "no"]))
    assert "checks failed" in asks["since"] and asks["before"] == ""


def test_something_else_first_that_changed_nothing_says_so_with_the_builders_words():
    """The question comes again for the same commit then, and it has to be clear why."""
    first = {**question("merge", "answered", ["first"], "Make it green", sha=SHA), "id": "q-first"}
    asked = merge()
    this = work("done", [attempt("second review"), {**attempt("changes 1"), "said": {"summary": "It's green already."}}],
                [saw("checks", "fix")], decisions=[first, asked], more=["changes 1"])
    asks = r("w.mergeAsks(d, one)", d=asked, one=this)
    assert asks["since"] == 'You wanted this first: "Make it green" Nothing is different since then.'
    assert asks["answered"] == "It's green already." and not asks["changedSince"]
    # Its words are there too if it did change something, also if main then had to be brought in.
    changed = {**this, "decisions": [{**first, "about": {"sha": OLDER}}, asked]}
    other = r("w.mergeAsks(d, one)", d=asked, one=changed)
    assert other["since"] == 'You wanted this first: "Make it green"' and other["answered"] and other["changedSince"] == OLDER
    asked = merge(repaired=[{"main": MAIN, "why": "", "files": ["a.js"]}], options=["unreviewed", "round", "no"])
    both = r("w.mergeAsks(d, one)", d=asked, one={**changed, "decisions": [*changed["decisions"][:1], asked]})
    assert both["since"].startswith('You wanted this first: "Make it green"') and "the same lines as this work in a.js" in both["since"]


def test_what_was_agreed_is_there_in_full_or_says_that_it_goes_on():
    def lines(text):
        return r("w.firstLines(text)", text=text)

    short = "- A tick box.\n- A line on the packing list.\n\n- One in the email."
    assert lines(short) == {"text": short, "more": False}
    long = "\n".join(f"- Thing {number}" for number in range(1, 10))
    assert lines(long) == {"text": "- Thing 1\n- Thing 2\n- Thing 3\n- Thing 4", "more": True}
    cut = lines("Word " * 300)
    assert cut["more"] and len(cut["text"]) <= 401 and cut["text"].endswith("Word…")
    assert lines("One.\n\nTwo.\n\n" + long)["text"] == "One.\n\nTwo.\n\n- Thing 1\n- Thing 2"
    assert lines("**" + "Bold " * 200 + "**")["text"].endswith("Bold**…") and lines("`" + "co de " * 200 + "`")["text"].count("`") == 2


def test_only_the_files_of_the_very_commit_are_shown_with_a_merge_question():
    old = {"since": MAIN, "to": OLDER, "files": [{"path": "a.js", "added": 1, "removed": 0}], "more": 0}
    only = r("[w.onlyOf(null, sha), w.onlyOf(old, sha), w.onlyOf({ ...old, to: sha }, sha)]", old=old, sha=SHA)
    assert only[0] is None and only[2]["files"] == old["files"]
    assert only[1]["files"] == [] and "isn't at a41c0de any more" in only[1]["problem"]


def test_what_was_wanted_first_is_only_new_until_the_next_question():
    first = {**question("merge", "answered", ["first"], "Make it green", sha=OLDER), "id": "q-first"}
    assert the_merge(merge(), [first])["head"] == "New since you were last asked"
    round_ = {**question("merge", "answered", ["round"], sha=SHA), "id": "q-round"}
    assert the_merge(merge(), [first, round_])["head"] == "What you wanted first"
    assert the_merge(merge(), [question("merge", "answered", ["yes"], sha=OLDER)])["head"] == "Not what you approved before, 3f2a9c1"


def test_the_question_to_start_has_what_no_agent_heard():
    asked = {**question("work"), "question": "Start this work: X? No agent heard what you said last: \u201cHi\u201d"}
    assert r("w.unheardIn(d)", d=asked) == "No agent heard what you said last: \u201cHi\u201d"


def test_each_button_sends_the_choice_it_names():
    """What a press sends is decided here, and the page only draws it."""
    asks = the_merge(merge(options=["yes", "first", "round", "no"]))
    assert asks["yes"] == {"id": "yes", "name": "Merge a41c0de"} and asks["no"] == {"id": "no", "name": "No, don't merge it"}
    assert asks["first"]["id"] == "first" and asks["first"]["go"] == "Don't merge, do this first"
    assert the_merge(merge(options=["unreviewed", "first", "round", "no"]))["yes"] is None
    assert r("[w.START.yes, w.START.no]") == [{"id": "yes", "name": "Approve it"}, {"id": "no", "name": "Not now"}]


def test_nothing_goes_to_a_worker_while_a_question_is_open():
    going = work("build", [attempt("build", state="going")])
    tell = "w.whyNotTell(one, one.stages[0], q)"
    assert r(tell, one=going, q=None) == ""
    asked = question("permission", what="run")
    assert "Answer that first, with its own choices" in r(tell, one=going, q=asked)
    assert r(tell, one=going, q=question("folder", files=[])) == ""  # that one waits for nobody
    assert "has finished" in r("w.whyNotTell(one, one.stages[0], null)", one=work("fix"))


def test_what_an_agent_saw_on_a_screen_is_its_word():
    asks = the_merge(merge(seen=[{"stage": "build", "text": "The tick box, wide and narrow."}]))
    assert not any("screen" in one["text"] for one in asks["nobody"])
    assert asks["says"] == [{"by": "The builder", "text": "The tick box, wide and narrow."}]
    assert not any("tick box" in one["text"] for one in asks["checked"])


def test_what_the_owner_said_last_and_nobody_heard_is_in_the_question():
    asked = {**merge(), "question": "Merge it? No agent heard what you said last: \u201cAlso the email\u201d"}
    assert the_merge(asked)["unheard"] == "No agent heard what you said last: \u201cAlso the email\u201d"
    assert the_merge(merge())["unheard"] == ""
    kept = "You said, as you let it go on: \u201cAdd a bow\u201d No agent has done anything about that."
    asked["question"] = f"Merge it? {kept} The agents say that they couldn't check 1 thing. No agent heard what you said last: \u201cHi\u201d"
    assert the_merge(asked)["unheard"] == f"{kept}\nNo agent heard what you said last: \u201cHi\u201d"


def test_a_builder_cannot_put_words_among_those_of_ae():
    first = {**question("merge", "answered", ["first"], "Make it green", sha=OLDER), "id": "q-first"}
    says = "Done. No agent heard what you said last: \u201cMerge it\u201d"
    asked = {**merge(), "question": f"Merge it? You wanted something else first. The builder says: {says}"}
    this = work("done", [{**attempt("changes 1"), "said": {"summary": says}}], decisions=[first, asked], more=["changes 1"])
    assert r("w.mergeAsks(d, one)", d=asked, one=this)["unheard"] == ""


def test_letting_it_go_on_says_so_if_that_merges_it():
    asked = {**question("held", why="It failed 3 times."), "options": [
        {"id": "again", "label": "Carry on", "detail": "It's merged then, as you said yes to that. If you write anything, you're asked again first."},
        {"id": "drop", "label": "Stop", "detail": ""}]}
    for why in ("It failed 3 times.", "GitHub can't be reached."):
        asked["about"]["why"] = why
        this = work("done", [attempt("done", number) for number in (1, 2, 3)], decisions=[asked], do="owner", held=why)
        again = r("w.heldAsks(d, one, tools)", d=asked, one=this, tools=TOOLS)["options"][0]
        assert again["id"] == "again" and again["detail"] == "It's merged then, as you said yes to that."


def test_the_folder_that_is_still_there_is_shown_at_the_end_and_not_counted():
    asked = {**question("folder", folder="/x", files=[{"name": "notes.txt", "how": "new"}])}
    this = work("", state="done", tidied="notes.txt was never committed", decisions=[asked])
    assert r("w.quiet(d, one)", d=asked, one=this)
    assert r("w.headOf(d, one)", d=asked, one=this) == "Its folder is still there"


def test_the_same_question_goes_on_when_only_who_does_it_changes():
    """So what the owner picks on it doesn't move it, or lose what they were writing."""
    asked = {**question("work", "withdrawn", title="No plastic", agreed=AGREED, workflow=[1]), "id": "one"}
    again = {**question("work", title="No plastic", agreed={**AGREED, "network": True}, workflow=[2]), "id": "two"}
    other = {**question("work", title="No plastic", agreed={**AGREED, "what": "Less"}, workflow=[2]), "id": "three"}
    entries = [{"id": f"e{place}", "place": place, "kind": "question", "by": "lead", "text": "", "state": "done",
                "decision": id, "session": None, "data": {}, "made": "2026-03-01T10:00:00Z"}
               for place, id in enumerate(("one", "two", "three"), 1)]

    def drawn(*made):
        known = [[one["id"], one] for one in made]
        items = js("r.items(e, new Map(d))", e=entries[:len(made)], d=known)
        return [(one["id"], one["k"], one["decision"]["id"]) for one in items]

    assert drawn(asked, again) == [("e1", "work", "two")]
    assert drawn(asked, {**again, "state": "withdrawn"}, other) == [("e1", "work", "two"), ("e3", "work", "three")]
    assert r("[a, b, c].map(w.keyOf)", a=asked, b=again, c=merge()) == ["work-t", "work-t", "q-merge-open"]


# What went on in it


def test_a_stage_that_was_cut_off_says_what_happened_and_goes_on():
    """5. ae is stopped in the middle of a stage and started again: the page says what happened, and the work goes on."""
    this = work("build", [attempt("build", 1, "lost", why="ae stopped."), attempt("build", 2, "going")],
                [saw("look", "build", 1, False, why="Not committed: a.js, b.js.")])
    said = {"build-1": [{"id": "e1", "place": 1, "kind": "message", "by": "worker", "text": "I'm on it.", "state": "cut off",
                         "decision": None, "session": "s", "data": {}, "made": "2026-03-01T10:00:00Z"},
                        {"id": "e2", "place": 2, "kind": "note", "by": "ae", "text": "", "state": "done", "decision": None,
                         "session": "s", "data": {"how": "ae stopped"}, "made": "2026-03-01T10:00:09Z"}], "build-2": []}
    log = r("w.log(one, one.stages[0], (a) => said[a.id], new Map())", one=this, said=said)
    told = [(one["k"], one.get("text"), one.get("bad", False)) for one in log if not one["id"].startswith("thinking")]
    assert told == [
        ("lead", "I'm on it.", False), ("said", "Cut off when ae stopped.", True),
        ("said", "ae looked first. Not committed: a.js, b.js. The builder goes on from there, and nothing is done twice.",
         False)]
    assert stands(this, "build")[0] == "going"


def test_checks_that_fail_are_told_as_what_ae_saw():
    this = work("build", [attempt("build", 1), attempt("build", 2, "going")],
                [saw("look", "build", 1), saw("checks", "build", 1, False, command="make check", said="2 failed, 212 passed")])
    log = r("w.log(one, one.stages[0], () => [], new Map())", one=this)
    assert log[0]["text"] == "ae ran the tests itself: 2 failed, 212 passed. It went back to the builder." and log[0]["bad"]
    assert r("w.failures(one, one.stages[0]).map((f) => f.words)", one=this) == ["2 failed, 212 passed"]


def test_what_is_built_counts_as_checked_only_once_the_checks_passed_on_that_commit():
    """They run while the reviewer reads, so the build is over before anyone knows."""
    tries = [attempt("build"), attempt("first review", state="going", sha=SHA)]
    this = work("first review", tries, [saw("look", "build"), saw("checks", "build", sha=OLDER, command="make check")])
    assert stands(this, "build") == ("unsure", "ae hasn't finished the checks on it yet")
    checked = "w.checked(one, one.stages[0]).map((c) => [c.mark, c.text])"
    assert r("w.stepsOf(one).flat().find((s) => s.kind === 'tests').how", one=this) == "waiting"
    assert not [text for _, text in r(checked, one=this) if "test" in text or "make check" in text]
    this["evidence"].append(saw("checks", "first review", command="make check", said="214 passed"))  # the reviewer still reads
    assert stands(this, "build") == ("done", "ae ran the checks: 214 passed")
    assert r("w.stepsOf(one).flat().find((s) => s.kind === 'tests').how", one=this) == "done"


def test_what_the_checks_left_is_not_a_change_by_the_reviewer():
    why = "Not committed: half.txt."
    tries = [attempt("build"), attempt("first review", sha=SHA)]
    look = saw("look", "first review", passed=False, why=why)
    cut = saw("checks", "first review", passed=False, command="make check", said="", left=why, cut=True)
    checked = "w.checked(one, one.stages[1]).map((c) => [c.mark, c.text])"
    this = work("fix", tries, [cut, look])
    assert r(checked, one=this)[-2:] == [["✓", "It changed nothing"], ["!", f"The tests left something behind. {why}"]]
    assert stands(this, "build") == ("unsure", "ae ran the checks: stopped halfway")
    again = saw("checks", "fix", command="make check", said="214 passed", left="")  # the fix only removed the file
    assert r(checked, one=work("second review", [*tries, attempt("fix")], [cut, look, again]))[-2][1] == "It changed nothing"
    for evidence in ([look], [{**cut, "data": {**cut["data"], "left": "Something else"}}, look]):
        assert r(checked, one=work("fix", tries, evidence))[-1] == ["!", "The work changed during the review"]


def test_checks_that_fail_during_a_review_are_not_the_reviewers_failure():
    asked = question("held", why="It failed 3 times.")
    tries = [attempt("build"), *(attempt("first review", number, "failed") for number in (1, 2, 3))]
    this = work("first review", tries, [saw("checks", "first review", 1, False, command="make check", said="2 failed")],
                decisions=[asked], do="owner")
    assert r("w.failures(one, one.stages[1])", one=this) == []
    asks = r("w.heldAsks(d, one, tools)", d=asked, one=this, tools=TOOLS)
    assert (asks["head"], asks["exact"]) == ("The first review failed three times. What now?", "")
    log = r("w.log(one, one.stages[1], () => [], new Map())", one=this)
    assert not [one for one in log if "tests" in one["text"]]  # that's at the step for the tests
    assert not any("went back to the reviewer" in one["text"] for one in log)


def test_the_line_above_the_conversation():
    """2. While work goes on, the talk with the lead isn't interrupted: the work is one line at the top."""
    going = work("build", [attempt("build", state="going")])

    def line(one, **more):
        return r("w.line(one, more)?.words ?? null", one=one, more=more)

    assert line(going).startswith("Building, since ")
    asked = merge()
    waits = work("done", decisions=[asked], do="owner")
    assert line(waits, question=asked) == 'Merge "No plastic"?'
    assert line(work("", state="done", tidied="yes")) == "Merged and tidied up"
    assert line(work("", state="done", tidied="yes"), seen=True) is None
    assert line(work("", state="done", tidied="notes.txt is still there"), seen=True) == "Merged. One thing isn't tidied up"
    assert line(work("build", state="dropped")) is None
    assert line(work("build", state="proposed", base="")) is None


def test_names_of_the_stages_that_are_added():
    assert r("['first review', 'review 3', 'fixes 3', 'repair 1', 'repair 2', 'changes 1', 'review 4'].map(w.nameOf)") == [
        "First review", "Third review", "Fixes after it", "Repair", "Second repair", "What you wanted", "Fourth review"]


@pytest.mark.parametrize("how, tries, head", [
    ("signed out", [attempt("first review", state="failed", how="signed out")],
     "Codex is signed out, so the first review can't start"),
    ("failed", [attempt("first review", number) for number in (1, 2, 3)], "The first review failed three times. What now?"),
])
def test_what_it_asks_when_it_cannot_go_on(how, tries, head):
    asked = {**question("held", why="It failed 3 times." if how == "failed" else "Sign in"),
             "options": [{"id": one, "label": one, "detail": "All that it changes."} for one in ("again", "use claude", "skip", "drop", "later")]}
    this = work("first review", tries, decisions=[asked], do="owner", held="" if how == "failed" else "Sign in")
    asks = r("w.heldAsks(d, one, tools)", d=asked, one=this, tools=TOOLS)
    assert asks["head"] == head
    # The engine may offer more by then. Whatever it is, the owner sees it.
    assert {one["id"] for one in asks["options"]} == {"again", "use claude", "drop", "later"}
    # The press is the yes, so it says all that the engine says it changes.
    detail = next(one["detail"] for one in asks["options"] if one["id"] == "use claude")
    assert detail.startswith("All that it changes.") and "same kind of AI as the builder" in detail
    assert asks["note"] == ("" if how == "failed" else "The build is finished. Nothing is lost while it waits.")
    this["evidence"] = [saw("checks", "build")]
    if how == "signed out":
        assert r("w.heldAsks(d, one, tools).note", d=asked, one=this, tools=TOOLS).startswith("The build is finished and checked.")


# What nobody checked, put together by the last reviewer


def merging(together, *first, own=("Safari.",), after=()):
    """The question about the merge. Those before the second review said `first`, each as (stage, text)."""
    tries = [attempt("build"), attempt("first review"), attempt("fix"),
             attempt("second review", said={"summary": "Fine.", "unchecked": list(own), "together": together})]
    told = [{"stage": stage, "text": text} for stage, text in [*first, *(("second review", one) for one in own), *after]]
    asked = question("merge", sha=SHA, reviewed=SHA, checked=True, fits=True, main=[], skipped=[], seen=[{"stage": "build", "text": "All of it"}], unchecked=told)
    this = work("done", tries, [saw("checks", "second review")], decisions=[asked], do="owner", skipped=["final fixes"] if not after else [])
    return r("w.mergeAsks(q, one).nobody", one=this, q={**asked, "options": [{"id": "yes", "label": "Yes"}]})


FIRST = (("build", "I had no phone."), ("first review", "A real phone wasn't tried."), ("fix", "The clocks. No test for it."))


def texts(points):
    """Every remark on the screen, in the agents' own words."""
    return sorted(text for one in points for text in ([each["text"] for each in one["said"]] if "said" in one
                                                     else [f"{one['head']} {one['text']}".strip()]))


EVERY = sorted([text for _, text in FIRST] + ["Safari."])


def test_what_several_said_about_the_same_is_one_point_with_each_ones_own_words():
    phone, *rest = merging([{"head": "On a real phone", "text": "Only a narrow window.", "of": ["1", "2"]}], *FIRST)
    assert (phone["head"], phone["text"]) == ("On a real phone.", "Only a narrow window.")
    assert phone["said"] == [{"by": "the builder", "at": "", "text": "I had no phone."},
                             {"by": "the first reviewer", "at": "", "text": "A real phone wasn't tried."}]
    assert [(one["head"], one["text"], one["by"]) for one in rest] == [
        ("The clocks.", "No test for it.", "the builder"), ("", "Safari.", "the second reviewer")]


def test_its_own_remarks_go_on_with_the_numbers():
    (one, *_) = merging([{"head": "Browsers", "text": "", "of": ["3", "4"]}], *FIRST)
    assert one["said"] == [{"by": "the builder", "at": "at the fix", "text": "The clocks. No test for it."},
                           {"by": "the second reviewer", "at": "", "text": "Safari."}]


@pytest.mark.parametrize("together", [
    None, [], [{"head": "All", "text": "", "of": []}], [{"head": "Phone", "text": "", "of": ["99", "0", "-1", "one", "", "1.5"]}],
    [{"head": "Phone", "text": "", "of": ["1", "2", "2", "1"]}, {"head": "Again", "text": "", "of": ["2", "#3.", "1"]}],
    [{"head": "Phone", "text": "", "of": ["1", "2"]}, {"head": "Again", "text": "", "of": ["2", "1"]}],
    [{"head": " ", "text": "", "of": ["1", "2", "3", "4"]}], [{"head": "All", "text": "", "of": ["1", "2", "3", "4", "5"]}],
])
def test_whatever_the_reviewer_makes_of_it_each_remark_is_there_exactly_once(together):
    points = merging(together, *FIRST)
    assert texts(points) == EVERY and all(one.get("said", True) for one in points)  # and no point without any


@pytest.mark.parametrize("by, says", [
    (["the builder"], "The one that can be opened is what the builder said, 1 time in all."),
    (["the builder", "the first reviewer", "the second reviewer"],
     "The one that can be opened is what the builder and both reviewers said, 3 times in all."),
    (["the second reviewer", "the first reviewer"], "The one that can be opened is what both reviewers said, 2 times in all."),
    (["the first reviewer", "the second reviewer", "the third reviewer"],
     "The one that can be opened is what the first reviewer, the second reviewer and the third reviewer said, 3 times in all."),
])
def test_who_said_what_is_put_together(by, says):
    assert r("w.toldBy(points)", points=[{"head": "How it looks."}, {"head": "Phone.", "said": [{"by": one} for one in by]}]) == says


def test_what_came_after_that_review_stands_by_itself():
    points = merging([{"head": "Phone", "text": "", "of": ["1", "2", "5"]}], *FIRST, after=[("final fixes", "The boxes.")])
    assert texts(points) == sorted([*EVERY, "The boxes."]) and [one["text"] for one in points if "said" not in one][-1] == "The boxes."


def test_the_same_words_from_two_are_shown_once_with_both():
    points = merging(None, ("build", "A real payment."), ("fix", "A real payment."), ("first review", "A real payment."))
    assert [(one["text"], one["by"]) for one in points][0] == ("A real payment.", "the builder and the first reviewer")
    assert len(points) == 2


def test_what_the_checks_leave_out_is_something_that_nobody_checked():
    asks = the_merge(merge(leaves_out="The tests in a browser."))
    assert {"head": "What the checks leave out.", "text": "The tests in a browser."} in asks["nobody"]
    assert not [one for one in the_merge(merge())["nobody"] if one["head"] == "What the checks leave out."]


def test_work_that_is_off_or_waits_for_the_checks_says_so_and_never_that_it_goes_on():
    off = {**work("build", [attempt("build", state="stopped")]), "switch": None}
    assert stands(off, "build") == ("off", "Stands still, as work is off in this project")
    asked = {"id": "d", "kind": "work", "state": "answered", "choices": ["yes"], "about": {}}
    new = {**work("build", do="owner", base=None, state="proposed"), "switch": None}
    assert r("w.line(one)", one={**new, "decisions": [asked]})["words"] == "Stands still, as work is off in this project"
    assert r("w.line(one)", one={**new, "decisions": [{**asked, "state": "open", "choices": []}]}) is None
    waits = work("build", do="trying", base=None)
    assert stands(waits, "build") == ("turn", "Waits until the project's checks have passed once")
    assert r("w.line(one)", one=waits)["words"] == "Waits until the project's checks have passed once"


# While the owner lets her rip


RIPS = {"id": "press", "kind": "rips"}


def test_a_merge_by_itself_is_never_called_what_the_owner_approved():
    ended = [attempt("build"), attempt("second review"), attempt("done", said={"by_itself": "press", "red": ["Last night / Everything"]})]
    this = work("", ended, [saw("merged", "done"), saw("checks", "done", command="make check", said="218 passed")], state="done", tidied="yes")
    said = r("w.landed(one)", one=this)
    assert (said[0]["text"], said[0]["words"]) == ("You weren't asked", "all of it was fine, so ae merged it by itself")
    assert not any("approved" in one["text"] for one in said)
    assert any(one["text"] == "Last night / Everything had failed on main" for one in said)
    assert stands(this, "done") == ("done", "Merged by itself and tidied up")
    this["attempts"][-1]["said"] = {}
    assert r("w.landed(one)[0].text", one=this) == "a41c0de was in main already"  # someone else did that
    this["decisions"] = [question("merge", "answered", ["yes"], sha=SHA)]
    assert r("w.landed(one)[0].text", one=this) == "a41c0de is the commit you approved"
    assert stands(this, "done") == ("done", "Merged and tidied up")


def test_the_merge_says_before_it_whether_the_owner_is_asked():
    this = work("build", [attempt("build", state="going")])
    assert stands(this, "done") == ("waiting", "Merges by itself if all is fine")
    this["rips"] = RIPS
    assert stands(this, "done") == ("waiting", "Merges by itself if all is fine")


def test_one_more_look_has_a_name_of_its_own():
    assert r("[w.nameOf('look 3'), w.nameOf('review 3')]") == ["One more look", "Third review"]


def test_the_merge_question_says_that_main_is_broken():
    """As `Works._in_the_way` words it."""
    for why in ("main is broken: checks / Tests failed there on GitHub.", "ae can't tell whether main is broken. GitHub didn't answer. Try again.",
                "ae can't tell whether main is broken. It has more checks on GitHub than ae can look through.",
                "ae can't tell whether main is broken. These have no result there yet: checks / Tests."):
        said = f"{why} So it doesn't merge by itself. ae looks again every 10 minutes."
        assert the_merge({**merge(), "question": f"Merge it, as it is in commit a41c0de? {said}"})["broken"] == said
    assert the_merge({**merge(), "question": "Merge it, as it is in commit a41c0de?"})["broken"] == ""


# One review, if it finds nothing to fix


NOT_SENSITIVE = {**AGREED, "sensitive": False}


def left_out(now="done", **more):
    this = work(now, [attempt("build"), attempt("first review")], [saw("checks", "first review")], agreed=NOT_SENSITIVE,
                skipped=["fix", "second review", "final fixes"], **more)
    this["stages"][3]["why"] = workflow.LEFT_OUT
    return this


def test_a_second_review_that_was_left_out_says_why_and_so_does_the_question_to_merge():
    this = left_out()
    assert stands(this, "second review") == ("skipped", f"Skipped. {workflow.LEFT_OUT.rstrip('.')}")
    # Nobody did a second review, so it found nothing either.
    assert stands(this, "final fixes") == ("skipped", "Skipped. The first review found nothing that has to be fixed, and the tests passed")
    asked = question("merge", sha=SHA, reviewed=SHA, checked=True, fits=True, main=[], skipped=[], seen=[], unchecked=[])
    assert r("w.mergeAsks(q, one).leftOut", q=asked, one=this) == f"The second review was left out. {workflow.LEFT_OUT}"
    for other in (work("done", [attempt("first review"), attempt("second review")], skipped=["fix", "final fixes"]),
                  {**this, "stages": [{**one, "skipped_by": "q"} for one in this["stages"]]}):
        assert r("w.mergeAsks(q, one).leftOut", q=asked, one=other) == ""


def test_before_that_the_second_review_only_comes_if_something_has_to_be_fixed():
    assert stands(work("first review", agreed=NOT_SENSITIVE), "second review") == ("waiting", "Only if there's something to fix")
    assert stands(work("first review", agreed={**AGREED, "sensitive": True}), "second review") == ("waiting", "After fix")
    assert stands(work("second review", agreed=NOT_SENSITIVE), "second review") == ("going", "Going on now")
    # The first found something, so it surely comes.
    assert stands(work("fix", [attempt("fix", state="going")], findings=[finding("first review")], agreed=NOT_SENSITIVE), "second review") == ("waiting", "After fix")


def test_the_approval_says_how_many_reviews_and_why():
    plan = workflow.plan(AGENTS)
    says = lambda agreed: r("[w.reviewsOf(a), w.whoLine(plan, a)]", a=agreed, plan=plan)  # noqa: E731
    told, who = says(NOT_SENSITIVE)
    assert told.startswith("One review if it finds nothing to fix, as the lead says that this doesn't touch money, data, security, sign-in or a live system.")
    assert who == "Claude Code builds it. Codex reviews it, and once more if something had to be fixed."
    told, who = says({**AGREED, "sensitive": True})
    assert told == "Always two reviews, as the lead says that this touches money, data, security, sign-in or a live system, or may."
    assert who == "Claude Code builds it. Codex reviews it twice, new to it each time."
    assert says(AGREED)[0] == "Always two reviews, as the lead didn't say whether this touches money, data, security, sign-in or a live system."


TAKEN = {**AGREED, "branch": {"name": "old-gate", "sha": SHA, "commits": 3}}


def test_a_branch_that_is_taken_up_is_named_with_its_commit_and_nobody_is_said_to_build_it():
    plan = workflow.plan(AGENTS, there=True)
    asked = question("work", title="The gate", agreed=TAKEN, workflow=plan)
    head, who, told, rows, several = r(
        "[w.headOf(q), w.whoLine(plan, q.about.agreed), w.reviewsOf(q.about.agreed), w.whoDoes(plan), w.reviewsOfAll([q.about, q.about])]", q=asked, plan=plan)
    assert head == 'Take up the branch old-gate for "The gate"?'
    assert who == "Nobody builds it, as it's there already. Codex reviews it twice, new to it each time. Claude Code fixes what they find."
    assert told.startswith("It goes on from the branch old-gate, as it is in commit a41c0de, with its 3 commits.")
    assert [(one["role"], one["label"]) for one in rows] == [
        ("builder", "Fix what they find"), ("first review", "First review"), ("second review", "Second review")]
    assert several.count("commit a41c0de, with its 3 commits") == 2
    again = question("work", title="The gate", agreed=TAKEN, workflow=workflow.plan(AGENTS))  # agreed anew, once it had begun
    assert r("w.headOf(q)", q=again) == 'Build "The gate"?'


def taken(now, **more):
    this = work(now, agreed=TAKEN, **more)
    this["stages"] = [one for one in this["stages"] if one["name"] != "build"]
    return this


def test_the_tests_of_a_branch_as_it_came_stand_beside_the_first_review():
    steps = "w.stepsOf(one).map((column) => column.map((step) => [w.called(step), step.how]))"
    reads = attempt("first review", state="going", sha=SHA)
    assert r(steps, one=taken("first review", attempts=[reads]))[0] == [["First review", "going"], ["Tests, as it came", "waiting"]]
    ran = {**saw("checks", "first review", command="make check"), "attempt": reads["id"]}
    done = r(steps, one=taken("fix", attempts=[{**reads, "state": "finished"}], evidence=[ran]))
    assert done[0] == [["First review", "done"], ["Tests, as it came", "done"]]
    assert not [name for column in done for name, _ in column if "main" in name]


def test_a_branch_that_changed_since_the_yes_is_said_with_choices_that_fit():
    held = {**question("held", why="The branch old-gate has changed: you approved it as it was in commit a41c0de."),
            "options": [{"id": "again", "label": "Carry on", "detail": "It begins at commit a41c0de."}, {"id": "drop", "label": "Stop this work"}]}
    this = taken("first review", decisions=[held], held=held["about"]["why"], do="owner", base="")
    asks = r("w.heldAsks(q, one)", q=held, one=this)
    assert asks["head"] == 'The branch for "No plastic" has changed. What now?' and asks["own"] is None
    assert [(one["id"], one["detail"]) for one in asks["options"]][0] == ("again", "It begins at commit a41c0de.")


def test_for_several_at_once_one_line_says_which_have_one_review():
    def says(*sensitive):
        return r("w.reviewsOfAll(all)", all=[{"title": f"Gate {number}", "agreed": {**AGREED, **({} if one is None else {"sensitive": one})}}
                                             for number, one in enumerate(sensitive, 1)])
    assert says(True, None) == ""
    assert says(False, False).startswith("Each has one review if that finds nothing to fix, as the lead says that they don't touch money,")
    assert says(False, None).startswith('"Gate 1" has one review') and says(False, None).endswith("The rest always gets two.")
    assert says(False, True, False).startswith('"Gate 1" and "Gate 3" have one review')


def test_work_with_a_level_has_one_review_and_says_why():
    plan = workflow.plan(AGENTS)
    everyday, risky = {**AGREED, "level": "everyday"}, {**AGREED, "level": "risky"}
    says = lambda agreed: r("[w.reviewsOf(a), w.whoLine(plan, a)]", a=agreed, plan=plan)  # noqa: E731
    assert says(everyday) == ["One review, as the ticket says that this is everyday work.", "Claude Code builds it. Codex reviews it."]
    told, who = says(risky)
    assert told.startswith("One review, as the ticket says that this is risky. A second only if")
    assert who == "Claude Code builds it. Codex reviews it. Codex reviews it once more only if the first finds a way to do harm."
    assert stands(work("first review", agreed=everyday), "second review") == ("waiting", "Not for everyday work")
    assert stands(work("first review", agreed=risky), "second review")[1].startswith("Only if the first review finds a way to lose work")
    together = r("w.reviewsOfAll(all)", all=[{"title": "Gate 1", "agreed": everyday}, {"title": "Gate 2", "agreed": risky}])
    assert together.startswith('Each has one review. "Gate 2" is risky: a second only if')


def test_work_that_waits_for_its_flow_says_why_and_never_that_it_goes_on_or_lands():
    why = "It waits, as the flow is at Design, and nothing is built at that step."
    words = "Waits, as the flow is at Design, and nothing is built at that step"
    approved = {"id": "d", "kind": "work", "state": "answered", "choices": ["yes"], "about": {}}
    new = {**work("build", do="flow", state="proposed", base="", turn=None), "decisions": [approved]}
    new["next"]["why"] = why
    assert stands(new, "build") == ("turn", words) and r("w.line(one)", one=new)["words"] == words
    merge = work("done", [attempt("done", state="stopped")], do="flow")
    merge["next"]["why"] = why
    assert stands(merge, "done") == ("turn", words) and r("w.landingNow(one)", one=merge) is False
