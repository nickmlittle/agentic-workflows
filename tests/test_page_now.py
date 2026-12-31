"""The new Now screen: what it says of ae's answer (run with Node where that's installed), and that its files hold to
the page's content policy."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

import ae.service

PAGE = Path(ae.service.__file__).with_name("page")
NEW = PAGE / "new"
NODE = shutil.which("node")
needs_node = pytest.mark.skipif(not NODE, reason="needs Node")


def js(expression, rules=NEW / "now-rules.js", **given):
    """The value of some JavaScript that uses the new page's rules as `r` and what's given by name."""
    names = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in given.items())
    code = f"import * as r from {json.dumps(rules.as_uri())};\n{names}" \
           f"process.stdout.write(JSON.stringify({expression}) ?? 'null');"
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=120)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def flight(task="t1", state="working", step=2, of=6, why="", paused=False):
    return {"task": task, "ticket": "12", "title": "Add a tide table", "step": step, "of": of, "name": "Build",
            "state": state, "why": why, "chat": "c1", "paused": paused}


def stream(id="s1", state="under way", total=14, done=8, done_since=2, flights=(), next=(), left=18000, phase="Build"):
    return {"id": id, "title": "Harbour", "state": state, "phase": phase, "total": total, "done": done,
            "done_since": done_since, "flight": list(flights), "next": list(next), "left": left, "chats": ["c9"]}


def now(streams=(), fixes=None, waits=(), done=()):
    projects = [{"project": "p1", "name": "tides", "streams": list(streams), "fixes": fixes}]
    return {"since": "", "projects": projects, "waits": list(waits), "done": list(done), "decided": []}


def wait(kind="question", options=("a", "b"), many=False, about=None, question="Round the times?"):
    return {"kind": kind, "project": "p1", "conversation": "c1", "question": question, "about": about or {},
            "options": [{"id": one, "label": one.upper(), "detail": ""} for one in options], "pick": [], "pick_why": "",
            "many": many, "decision": "d1", "stream": "s1", "task": None, "ticket": "", "title": "Harbour", "plan": False}


@needs_node
def test_talking_a_decision_over_names_it_in_the_chats_box_once_and_keeps_what_was_typed():
    assert js('[r.aboutDecided("Beans"), r.aboutDecided("Beans", "but why"), r.aboutDecided("Beans", "About “Beans”: why")]') == [
        "About “Beans”: ", "About “Beans”: but why", "About “Beans”: why"]


@needs_node
def test_a_decision_that_added_a_ticket_shows_it_among_what_is_lined_up():
    lined = [{"ticket": "4", "title": "The gate"}, {"ticket": "5", "title": "A banner"}]
    one = {"ticket": "5", "project": "p1", "stream": "s1"}
    others = [{**one, **other} for other in ({"ticket": None}, {"ticket": "9"}, {"stream": "s2"}, {"project": "p2"})]
    shown, *rest = js("[one, ...others].map((d) => r.preview(now, d))", now=now([stream(next=lined)]), one=one,
                      others=others)
    assert shown == {"title": "Harbour", "tickets": [{"title": "The gate", "added": False},
                                                     {"title": "A banner", "added": True}]}
    assert rest == [None] * 4


@needs_node
def test_a_question_with_choices_still_takes_words_of_their_own():
    assert js("r.takesWords(w)", w=wait()) is True
    assert js("r.takesWords(w)", w=wait(many=True)) is False
    assert js("r.takesWords(w)", w=wait("permission")) is False


@needs_node
def test_a_press_meant_for_what_was_there_before_is_not_taken():
    assert js("r.settled(1000, 1600)") is True
    assert js("r.settled(1000, 1100)") is False


@needs_node
def test_the_heading_says_what_waits():
    assert js("r.heading(a)", a=now([stream()], waits=[wait(), wait()])) == "2 wait for you"
    assert js("r.heading(a)", a=now([stream()], waits=[wait()])) == "1 waits for you"
    assert js("r.heading(a)", a=now([stream()])) == "Nothing waits for you"
    assert js("r.heading(a)", a=now([stream(done=14, left=None)])) == "All of it is done"
    assert js("r.heading(a)", a={**now(), "projects": []}) == "Nothing waits for you"
    fixes = {"flight": [], "next": [{"task": "t", "ticket": "1", "title": "x"}], "done_since": 0}
    assert js("r.heading(a)", a=now([stream(done=14)], fixes=fixes)) == "Nothing waits for you"


@needs_node
def test_a_streams_line():
    assert js("r.line(s)", s=stream()) == ["Build", "8 of 14", "5 h left"]
    assert js("r.line(s)", s=stream(left=1500)) == ["Build", "8 of 14", "25 min left"]
    assert js("r.line(s)", s=stream(left=None)) == ["Build", "8 of 14"]
    assert js("r.line(s)", s=stream(state="paused")) == ["Paused", "8 of 14"]
    assert js("r.line(s)", s={**stream(), "added": 2}) == ["Build", "8 of 14", "2 added", "5 h left"]
    assert js("r.line(s)", s={**stream(), "added": 0}) == ["Build", "8 of 14", "5 h left"]
    # The phase as ae stores it.
    assert [js("r.line(s)", s=stream(phase=one))[0] for one in ("design", "build", "qa")] == ["Design", "Build", "QA"]


@needs_node
def test_a_questions_line_has_the_cost_and_what_happens_otherwise():
    def said(details, pick=("b",), means="3 tickets, 3 h", **more):
        w = wait(about={"means": means}, **more)
        w["options"] = [{**one, "detail": detail} for one, detail in zip(w["options"], details)]
        w["pick"] = list(pick)
        its = js("r.consequences(w)", w=w)
        return its["words"], [one["id"] for one in its["rest"]]

    assert said(("", "If not, they must sign in.")) == ("3 tickets, 3 h. If not, they must sign in.", [])
    assert said(("Guests must sign in", "")) == ("3 tickets, 3 h. A: Guests must sign in.", [])
    # With both told, the line has the one that isn't recommended, and the other stays below.
    assert said(("They can buy.", "They sign in.")) == ("3 tickets, 3 h. A: They can buy.", ["b"])
    assert said(("One.", "Two."), pick=()) == ("3 tickets, 3 h.", ["a", "b"])
    assert said(("One.", "", ""), options=("a", "b", "c")) == ("3 tickets, 3 h.", ["a"])
    assert js("r.strips(s)", s=stream(total=4, done=3, done_since=2)) == ["done", "since", "since", "open"]


@needs_node
def test_a_recommendations_reason_is_under_why_when_nothing_else_is():
    held = lambda background, rest, why="It sells more.": js("r.reasonUnderWhy(w, rest)", w={"about": {"background": background}, "pick_why": why}, rest=rest)
    assert held("", []) == "It sells more."
    # With something else under "Why", the reason stands with what's recommended.
    assert held("A guest has no account.", []) == held("", [{"id": "b"}]) == ""
    assert held("", [], why=None) == ""


@needs_node
def test_what_a_flight_says():
    at = js("r.flight(f)", f=flight())
    assert (at["says"], at["kind"], at["along"]) == ("Build", "", 25)
    at = js("r.flight(f)", f=flight(state="stuck", why="The checks fail."))
    assert (at["says"], at["kind"]) == ("Build · The checks fail.", "stuck")
    assert js("r.flight(f)", f=flight(state="queued", why="Starts when a builder is free"))["says"] == "Build · Starts when a builder is free"
    at = js("r.flight(f)", f=flight(state="stopped", why="You stopped it."))
    assert (at["kind"], at["says"]) == ("stopped", "Build · You stopped it.")
    assert js("r.flight(f)", f=flight(why="Finishing Build, then it pauses.", paused=True))["says"].startswith("Finishing")
    assert js("r.flight(f)", f=flight(state="waits", why="Merge it?"))["says"] == "Build · Waits for you"


@needs_node
def test_what_now_can_answer_itself():
    # Only where all that a yes covers is in what /api/now says.
    ok = lambda one: js("r.answersHere(w)", w=one)
    assert ok(wait())
    assert ok(wait("permission", ("yes", "no")))
    assert ok(wait("trust", ("yes", "no"), about={"folders": ["/tmp/a"]}))
    assert ok(wait("held", ("again", "drop")))
    assert ok(wait("skip", ("yes", "no")))
    assert ok(wait("folder", ("keep", "delete"), about={"files": ["a.txt"]}))
    assert not ok(wait("folder", ("keep", "delete"), about={"files": [str(n) for n in range(9)]}))
    for kind in ("work", "merge", "plan", "tickets", "switch", "something new"):
        assert not ok(wait(kind, ("yes", "no"))), kind
    assert not ok(wait(many=True))
    assert not ok(wait(options=()))
    assert not ok(wait(options=("keep", "other")))  # it would replace something: why is in today's page
    assert not ok(wait(about={"designs": "s"}))
    # What a permission also covers, and only today's page shows: what's written, a folder opened, secrets, other folders.
    for about in ({"what": "edit", "detail": "+x"}, {"what": "read", "opens": "/tmp/b"}, {"what": "run", "may_show": "/tmp/b"},
                  {"what": "run", "plainly": {"does": [], "outside": ["/tmp/b"]}}):
        assert not ok(wait("permission", ("yes", "no"), about=about)), about
    assert ok(wait("permission", ("yes", "no"), about={"what": "run", "plainly": {"does": [], "outside": []}}))


TOOLS = [{"name": "claude", "label": "Claude Code", "there": True, "not_held": False},
         {"name": "codex", "label": "Codex", "there": False, "not_held": False}]


def work_about(tool="claude", **agreed):
    stages = [{"name": name, "tool": tool, "model": "auto"} for name in ("build", "first review", "second review")]
    return {"agreed": {"what": "A tide table.", "right": ["It shows."], "into": "main", "lands": "local", **agreed}, "workflow": stages}


@needs_node
def test_work_is_answered_on_now_only_where_all_of_it_is_shown():
    ok = lambda about: js("r.answersHere(w, t)", w=wait("work", ("yes", "change"), about=about), t=TOOLS)
    assert ok(work_about())
    assert ok(work_about(designs="none", level="everyday", checks="pytest", know="Slow."))
    assert not ok(work_about(design="s"))
    assert not ok(work_about(designs="s"))
    assert not ok(work_about(something_new="x"))  # a part of what's agreed that has no place on the card
    assert not ok(work_about(tool="codex"))  # it isn't on this laptop
    assert not ok({})
    assert not js("r.answersHere(w)", w=wait("work", ("yes", "change"), about=work_about()))  # the tools aren't known yet


@needs_node
def test_ticket_changes_are_answered_on_now_when_each_is_shown_with_its_own_tick():
    ok = lambda changes, ids: js("r.answersHere(w)", w=wait("tickets", ids, many=True, about={"changes": changes}))
    rows = [{"id": one, "what": "New ticket", "title": "A bench", "now": "Nothing", "then": "There"} for one in ("1", "2")]
    assert ok(rows, ("1", "2"))
    assert not ok(rows, ("1",))
    assert not ok(rows, ("1", "3"))
    assert not ok([{**rows[0], "then": None}], ("1",))
    assert not ok([], ("1",))


@needs_node
def test_a_plan_is_answered_on_now_when_all_of_it_came():
    about = {"outcome": "Beds all year.", "agreed": [], "tickets": [], "open": []}
    ok = lambda about: js("r.answersHere(w)", w=wait("plan", ("yes",), about=about))
    assert ok(about)
    assert not ok({name: value for name, value in about.items() if name != "open"})
    new = {"id": "t1", "title": "A bench", "text": "Oak, by the gate.", "waits": []}
    assert ok({**about, "tickets": [new]})
    # One from the backlog comes with its number and title only.
    assert not ok({**about, "tickets": [new, {"id": "t2", "ticket": "7", "title": "A path", "waits": []}]})


@needs_node
def test_the_files_that_a_yes_would_delete_go_by_their_names():
    about = {"files": [{"name": "a.txt", "size": 3}, {"name": "b/c.log", "size": 4}]}
    assert js("r.fileNames(a)", a=about) == ["a.txt", "b/c.log"]


@needs_node
def test_all_work_is_paused_stopped_or_continued():
    fixes = {"flight": [], "next": [{"task": "t3", "ticket": "3", "title": "x"}], "done_since": 0}
    assert js("r.allWork(a)", a=now([stream()])) == ["pause", "stop"]
    assert js("r.allWork(a)", a=now(fixes=fixes)) == ["pause", "stop"]
    assert js("r.allWork(a)", a=now()) == []
    assert js("r.allWork(a)", a={**now(), "running": True}) == ["pause", "stop"]  # such as a lead in a chat
    assert js("r.allWork(a)", a={**now(), "stopped": True}) == ["continue"]
    assert js("r.allWork(a)", a={**now(), "stopped": True, "running": True}) == ["continue", "stop"]


@needs_node
def test_while_all_work_is_held_the_page_says_when_ae_can_be_closed():
    assert js("r.held(a)", a={**now(), "running": True}) == ""
    assert "safe to close" not in js("r.held(a)", a={**now(), "stopped": True, "running": True})
    assert "safe to close" in js("r.held(a)", a={**now(), "stopped": True, "running": False})


@needs_node
def test_done_since_by_stream():
    done = [{"task": "a", "project": "p1", "stream": "s1", "ticket": "1", "title": "One", "ended": "2", "conversation": "c1"},
            {"task": "b", "project": "p1", "stream": "", "ticket": "2", "title": "Two", "ended": "1", "conversation": "c2"}]
    assert js("r.doneBy(a)", a=now([stream()], done=done)) == [
        {"name": "Harbour", "done": done[:1]}, {"name": "tides, small fixes", "done": done[1:]}]


@needs_node
def test_a_chat_has_a_screen_here_and_the_rest_is_in_todays_page():
    assert js("r.talk('c 1')") == "#chat/c%201"
    assert js("r.today()") == "../index.html"
    assert js("r.today('c 1')") == "../index.html#c%201"
    assert js("r.work('t 1')") == "../index.html#work/t%201"
    assert js("r.lookAt(w)", w=wait()) == "../index.html#c1"
    assert js("r.lookAt(w)", w={**wait(), "task": "t 1"}) == "../index.html#work/t%201"
    # Work that's only proposed has no screen of its own yet: it's answered in the lead's talk.
    assert js("r.lookAt(w)", w={**wait("work"), "task": "t 1"}) == "../index.html#c1"


@needs_node
def test_a_projects_menu_goes_to_todays_settings_and_backlog():
    assert js("r.settingsOf('p 1')") == "../index.html#settings/projects/p%201"
    # The backlog is asked for in the project's first chat, whatever order they come in, and never a worker's.
    chats = [{"id": "c3", "project": "p1", "made": "3", "attempt": None}, {"id": "a", "project": "p1", "made": "1", "attempt": "a1"},
             {"id": "c2", "project": "p1", "made": "2", "attempt": None}, {"id": "o", "project": "p2", "made": "0", "attempt": None}]
    assert js("r.backlogOf('p1', c)", c=chats) == "../index.html#c2"
    assert js("r.backlogOf('p9', c)", c=chats) == ""  # no chat yet, so pressing it makes one


@needs_node
def test_the_phones_backlog_is_the_current_projects_or_else_the_first():
    assert js("r.currentProject('p2', ['p1', 'p2'])") == "p2"
    assert js("r.currentProject('', ['p1', 'p2'])") == "p1"
    assert js("r.currentProject('gone', ['p1', 'p2'])") == "p1"
    assert js("r.currentProject('', [])") == ""


@needs_node
def test_a_chats_project_stays_current_under_chats_and_ends_at_now():
    assert js("r.projectAt('chat', 'p2', '')") == "p2"
    assert js("r.projectAt('chats', '', 'p2')") == "p2"
    assert js("r.projectAt('chat', undefined, 'p2')") == "p2"  # a chat that isn't known yet
    assert js("r.projectAt('now', '', 'p2')") == ""


@needs_node
def test_a_new_project_needs_a_name_that_isnt_taken():
    projects = [{"name": "Harbour"}]
    assert js("r.refusedName('  ', p)", p=projects) == "It needs a name."
    assert js("r.refusedName(' harbour ', p)", p=projects) == "There's already a harbour."
    assert js("r.refusedName('Tides', p)", p=projects) == ""


def test_the_files_hold_to_the_content_policy():
    """No script or style written into the page, no HTML from text, and nothing from outside the laptop."""
    html = (NEW / "index.html").read_text("utf-8")
    assert not re.search(r"<script(?![^>]*\bsrc=)|<style|\sstyle=|\son[a-z]+=", html)
    for one in (*NEW.glob("*.js"), *NEW.glob("*.css"), NEW / "index.html"):
        text = one.read_text("utf-8")
        assert not re.search(r"innerHTML|outerHTML|insertAdjacentHTML|document\.write|setAttribute\('style'", text), one.name
        if one.name != "inter.css":
            assert not re.search(r"https?://(?!www\.w3\.org/2000/svg)", text), one.name  # SVG's name, which loads nothing


def test_it_is_served_by_ae():
    from ae.service.web import KINDS, _files

    served = _files(PAGE)
    for name in ("index.html", "page.js", "now-rules.js", "stop.js", "ask.js", "covered.js", "chat.js", "chat-rules.js", "plan.js", "decided.js", "moves.js", "starter.js", "look.css","tokens.css", "inter.css"):
        assert f"/new/{name}" in served, name
    assert ".js" in KINDS


def exports(file):
    """The names a module of the page gives out."""
    text = file.read_text("utf-8")
    found = set(re.findall(r"^export (?:async )?(?:function\*?|class|const|let) +([\w$]+)", text, re.M))
    for line in re.findall(r"^export (?:const|let) .*$", text, re.M):  # several on one line
        found |= set(re.findall(r", ([\w$]+) = ", line))
    for names in re.findall(r"^export \{([^}]*)\}", text, re.M):
        found |= {one.split(" as ")[-1].strip() for one in names.split(",") if one.strip()}
    return found


def test_the_new_page_imports_only_what_is_there():
    """One name that isn't exported and the browser loads none of the page."""
    for one in NEW.glob("*.js"):
        text = one.read_text("utf-8")
        for names, source in re.findall(r"^import \{([^}]*)\} from '([^']+)';", text, re.M):
            there = exports((one.parent / source).resolve())
            for name in (each.split(" as ")[0].strip() for each in names.split(",") if each.strip()):
                assert name in there, f"{one.name} imports {name} from {source}"
        for space, source in re.findall(r"^import \* as ([\w$]+) from '([^']+)';", text, re.M):
            there = exports((one.parent / source).resolve())
            for name in re.findall(rf"(?<![\w$.'/-]){re.escape(space)}\.([A-Za-z_$][\w$]*)", text):
                if name != "js":  # a file's name in a comment
                    assert name in there, f"{one.name} uses {space}.{name}, not in {source}"


@needs_node
def test_a_paused_stream_can_be_stopped_at_once_while_steps_still_finish():
    def stream(state, *flights):
        return {"state": state, "flight": [{"state": one} for one in flights]}

    assert js("r.finishing(s)", s=stream("paused", "waits", "working")) is True
    assert js("r.finishing(s)", s=stream("paused", "waits", "paused")) is False
    assert js("r.finishing(s)", s=stream("under way", "working")) is False


@needs_node
def test_an_answer_that_comes_after_one_that_was_asked_for_later_is_dropped():
    assert js("""await (async () => {
        const waiting = [], ask = r.newest(() => new Promise((then) => { waiting.push(then); }));
        const [first, second, third] = [ask(), ask(), ask()];
        waiting[1]('second'); waiting[0]('first'); waiting[2]('third');
        return [await first, await second, await third];
    })()""") == [None, "second", "third"]


@needs_node
def test_only_what_was_just_added_is_new_and_only_once():
    assert js("""['first', 'more', 'later', 'gone', 'back'].map((when) => {
        const [items, now] = { first: [['a'], 0], more: [['a', 'b'], 5000], later: [['a', 'b'], 5400],
            gone: [[], 8000], back: [['b'], 9000] }[when];
        const since = r.arrivals('next:s1', items, 100000 + now);
        return items.map(since);
    })""", rules=NEW / "moves.js") == [[None], [None, 0], [None, 400], [], [None]]


@needs_node
def test_what_is_drawn_again_goes_on_from_where_it_was():
    assert js("""['', 'just'].map((_, n) => {
        const el = { classes: [], style: {}, classList: { add(c) { el.classes.push(c); } } };
        r.moving(el, 'just', n ? 400 : null);
        return [el.classes, el.style.animationDelay ?? null];
    })""", rules=NEW / "moves.js") == [[[], None], [["just"], "-400ms"]]


def test_nothing_moves_when_less_movement_is_asked_for():
    css = (NEW / "look.css").read_text("utf-8")
    held = re.search(r"^@media \(prefers-reduced-motion: no-preference\) \{\n.*?^\}\n", css, re.M | re.S)
    rest = re.sub(r"^@keyframes .*?(\}\n\}|\} \})\n", "", css.replace(held.group(0), ""), flags=re.M | re.S)
    assert not re.search(r"(animation(-name|-duration)?|transition(-[a-z]+)?) *:", rest)


@needs_node
def test_a_plan_made_after_the_data_came_is_all_new_and_each_plan_is_told_apart():
    assert js("""(() => {
        r.there('plan:p1', ['t1', 't2']);
        const of = (plan, items, now) => items.map(r.arrivals(`plan:${plan}`, items, now, true));
        return [of('p1', ['t1', 't2'], 100000), of('p2', ['t1'], 100000), of('p2', ['t1', 't2'], 100400)];
    })()""", rules=NEW / "moves.js") == [[None, None], [0], [400, 0]]


@needs_node
def test_a_new_row_below_what_shows_is_brought_into_sight_once():
    assert js("""(() => {
        const went = [];
        const rect = (bottom) => () => ({ bottom });
        const row = (name, bottom, shows = true) => ({ dataset: { row: name }, closest: () => null,
            getClientRects: () => (shows ? [1] : []), getBoundingClientRect: rect(bottom) });
        const box = (one) => ({ scrollTop: 10, querySelectorAll: () => [one], getBoundingClientRect: rect(500),
            scrollTo(to) { went.push([one.dataset.row, to.top, to.behavior]); } });
        r.bring(box(row('hidden', 900, false)), false);
        r.bring(box(row('a', 600)), false); r.bring(box(row('a', 550)), false); // drawn again on its way
        r.bring(box(row('a', 480)), false); r.bring(box(row('a', 600)), false); // there, so it's left alone
        r.bring(box(row('calm', 600)), true); r.bring(box(row('calm', 600)), true);
        return went;
    })()""", rules=NEW / "moves.js") == [["a", 124, "smooth"], ["a", 74, "smooth"], ["calm", 124, "auto"]]


def asked(decision, stream="s1", task=None, title="Harbour", kind="question", **more):
    return {**wait(kind), "decision": decision, "stream": stream, "task": task, "title": title, **more}


def grouped(given):
    """Now's list as `rows` has it: for each project, what each row is and says."""
    said = """r.rows(n).map((g) => [g.name, g.rows.map((one) => [one.type, one.sub ? 'under' : '',
        one.name ?? '', one.wait?.decision ?? '', one.says ?? ''])])"""
    return js(said, n=given)


@needs_node
def test_a_streams_one_wait_is_on_its_row_and_more_are_under_it():
    one = grouped(now([stream()], waits=[asked("d1")]))
    assert one == [["tides", [["stream", "", "Harbour", "d1", ""]]]]
    two = grouped(now([stream()], waits=[asked("d1", task="t1", title="The gate"), asked("d2")]))
    assert two == [["tides", [["stream", "", "Harbour", "", ""], ["wait", "under", "The gate", "d1", ""],
                              ["wait", "under", "", "d2", ""]]]]


@needs_node
def test_a_thing_being_built_is_on_its_streams_row_and_under_it_once_something_waits_there():
    building = flight(task="t9", state="working")
    assert grouped(now([stream(flights=[building])])) == [["tides", [["stream", "", "Harbour", "", "Add a tide table: Build"]]]]
    with_wait = grouped(now([stream(flights=[building])], waits=[asked("d1")]))
    assert with_wait == [["tides", [["stream", "", "Harbour", "d1", ""], ["flight", "under", "Add a tide table", "", "Build"]]]]
    # What waits for them is that wait's own row, so it isn't listed as being built too.
    mine = grouped(now([stream(flights=[flight(task="t1", state="waits")])], waits=[asked("d1", task="t1", title="The gate")]))
    assert mine == [["tides", [["stream", "", "Harbour", "", ""], ["wait", "under", "The gate", "d1", ""]]]]


@needs_node
def test_what_was_just_answered_is_neither_listed_nor_shown_as_being_built():
    building = flight(task="t1", state="working")
    given = {**now([stream(flights=[building])]), "pressed": [asked("d1", task="t1", title="The gate")]}
    assert grouped(given) == [["tides", [["stream", "", "Harbour", "", ""]]]]


@needs_node
def test_what_is_in_no_stream_is_under_its_project_and_small_fixes_are_one_row():
    fixes = {"flight": [], "next": [{"task": "t", "ticket": "1", "title": "A typo"}], "done_since": 0}
    loose = asked("d1", stream=None, title="Project checks", kind="switch")
    assert grouped(now([stream()], fixes=fixes, waits=[loose])) == [["tides", [
        ["stream", "", "Harbour", "", ""], ["wait", "", "Project checks", "d1", ""], ["fixes", "", "Small fixes", "", ""]]]]


@needs_node
def test_a_project_with_only_a_planned_stream_or_a_wait_is_listed_too():
    given = {**now(), "projects": [], "planned": [{"project": "p2", "name": "reefs", "streams": [{"id": "s9", "title": "Beacons"}]}],
             "waits": [asked("d1", stream=None, project="p3", title="Charts")]}
    said = js("r.rows(n, [{ id: 'p3', name: 'charts' }]).map((g) => [g.name, g.rows.map((one) => [one.name, one.says ?? ''])])", n=given)
    assert said == [["reefs", [["Beacons", "Not started"]]], ["charts", [["Charts", ""]]]]


@needs_node
def test_each_kind_of_wait_says_in_a_few_words_what_it_needs():
    need = lambda one, **more: js("r.need(w, more)", w=one, more=more)
    run = wait("permission", about={"what": "run"})
    assert need(run) == "May the lead run a command?"
    assert need(run, builder=True) == "May the builder run a command?"
    assert need(wait("permission", about={"what": "edit"})) == "May the lead write a file?"
    assert need(wait("permission", about={"what": "read"})) == "May the lead read a folder?"
    assert need(wait("merge")) == "Merge it?"
    assert need(wait("folder")) == "Merged. Keep its folder?"
    assert need(wait("plan", about={"tickets": [1, 2]})) == "A plan to agree, 2 tickets"
    assert need(wait("work", about=work_about()), tools=TOOLS) == "Start this work?"
    assert need(wait("work", about=work_about("codex")), tools=TOOLS) == "Start it? An AI tool is missing"
    assert need(wait("work", about={"designs": "s"})) == "Build this design?"
    assert need(wait("held", about={"why": "The checks fail."})) == "Stuck: The checks fail."
    assert need(wait()) == "Round the times?"


@needs_node
def test_after_an_answer_the_next_line_is_the_one_after_it_and_then_from_the_top():
    after = lambda at, *gone: js("r.nextLine(['a', 'b', 'c'], at, gone)", at=at, gone=list(gone))
    assert after("a", "a") == "b"
    assert after("c", "c") == "a"
    assert after("b", "b", "c") == "a"
    assert after("a", "a", "b", "c") == ""


@needs_node
def test_talk_about_it_goes_to_the_streams_own_chat_where_the_question_can_be_seen():
    chats = [{"id": "lead", "stream": None, "attempt": None}, {"id": "mine", "stream": "s1", "attempt": None},
             {"id": "worker", "stream": None, "attempt": "a1"}]
    opens = {"s1": {"chat": "mine", "plan": None}}
    at = lambda **more: js("r.talkAbout(w, o, c)", w={**asked("d1"), **more}, o=opens, c=chats)
    assert at(conversation="lead") == "#chat/mine//d1"  # the stream's chat has its questions, so that one
    assert at(conversation="mine") == "#chat/mine//d1"
    assert at(conversation="worker") == "#chat/worker//d1"  # a builder asked, so in its own chat
    assert at(conversation="lead", stream=None) == "#chat/lead//d1"
    assert at(conversation="lead", kind="plan", about={"plan": "p9"}) == "#chat/mine/p9/d1"


@needs_node
def test_talk_about_it_from_a_streams_second_chat_goes_to_that_chat():
    chats = [{"id": "first", "stream": "s1", "attempt": None, "made": "1"},
             {"id": "second", "stream": "s1", "attempt": None, "made": "2"}]
    got = js("r.talkAbout(w, o, c)", w={**asked("d1"), "conversation": "second"}, o={"s1": {"chat": "first"}}, c=chats)
    assert got == "#chat/second//d1"


@needs_node
def test_answering_one_of_two_leaves_the_other_where_it_was():
    one = {"task": "t9", "title": "The gate", "step": 1, "of": 6, "name": "Build", "state": "working", "why": "",
           "chat": None, "paused": False, "ticket": "9"}
    for flight, waits in (([], [asked("d1"), asked("d2")]), ([one], [asked("d1")])):
        given = now([stream(flights=flight)], waits=waits)
        after = {**given, "waits": waits[1:], "pressed": [waits[0]]}
        later = {**after, "pressed": []}  # and when Undo is past, nothing moves either
        shapes = js("""(() => { const apart = new Set();
            return [a, b, c].map((n) => r.rows(n, [], apart)[0].rows.map((row) => [row.type, row.name, row.wait?.decision ?? ''])); })()""",
                    a=given, b=after, c=later)
        first, then, last = shapes
        # The answered one's own line goes. A stream's row stays, without its words.
        left = [[kind, name, "" if wait == "d1" else wait] for kind, name, wait in first if (kind, wait) != ("wait", "d1")]
        assert then == left and last == left


@needs_node
def test_the_address_of_an_opened_line_and_of_a_question_in_a_chat():
    route = lambda hash: js("r.route(h)", rules=NEW / "chat-rules.js", h=hash)
    assert route("#now/d1") == {"view": "now", "id": "d1"}
    assert route("#now") == {"view": "now", "id": ""}
    assert route("#chat/c1//d1") == {"view": "chat", "id": "c1", "at": "d1"}
    assert route("#chat/c1/p1") == {"view": "chat", "id": "c1", "plan": "p1"}
