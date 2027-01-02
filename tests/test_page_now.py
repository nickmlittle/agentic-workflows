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


TOOLS = [{"name": "claude", "label": "Claude Code", "there": True, "not_held": False},
         {"name": "codex", "label": "Codex", "there": False, "not_held": False}]


def work_about(tool="claude", **agreed):
    stages = [{"name": name, "tool": tool, "model": "auto"} for name in ("build", "first review", "second review")]
    return {"agreed": {"what": "A tide table.", "right": ["It shows."], "into": "main", "lands": "local", **agreed}, "workflow": stages}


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
def test_a_chat_has_a_screen_here():
    assert js("r.talk('c 1')") == "#chat/c%201"


@needs_node
def test_a_projects_menu_goes_to_its_settings():
    assert js("r.settingsOf('p 1')") == "#settings/projects/p%201"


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
    for name in ("index.html", "page.js", "lead-chat.js", "now-rules.js", "stop.js", "ask.js", "covered.js", "chat.js", "chat-rules.js", "plan.js", "built/screens.js", "built/screens.css", "menus.js", "moves.js", "settings.js", "look.css","tokens.css", "inter.css"):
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
    """It says when it began, and the page tells one that's new how far along that is (`test_page_place`)."""
    assert js("""['', 'just'].map((_, n) => {
        const el = { classes: [], said: {}, classList: { add(c) { el.classes.push(c); } }, setAttribute(name, value) { el.said[name] = value; } };
        const before = Date.now();
        r.moving(el, 'just', n ? 400 : null);
        const ago = before - el.said['data-since'];
        return [el.classes, n ? ago > 300 && ago <= 400 : 'data-since' in el.said];
    })""", rules=NEW / "moves.js") == [[[], False], [["just"], True]]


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


def needed(given):
    """What's under "Waits for you": what each line is, whose it is and what it says."""
    return js("r.needs(n).map((one) => [one.type, one.project, one.wait?.decision ?? one.name, one.says ?? ''])", n=given)


def worker(task="t9", **more):
    return {**flight(task=task), "who": "Developer", "does": "Reads shop/mail.py", "stands": "running", "worked": 190,
            "silent": None, **more}


@needs_node
def test_every_wait_is_at_the_top_and_a_stream_keeps_its_row():
    given = now([stream()], waits=[asked("d1", task="t1", title="The gate"), asked("d2")])
    assert needed(given) == [["wait", "p1", "d1", ""], ["wait", "p1", "d2", ""]]
    assert grouped(given) == [["tides", [["stream", "", "Harbour", "", ""]]]]


@needs_node
def test_each_agent_has_a_row_under_its_stream_also_when_it_is_the_only_one():
    one = grouped(now([stream(flights=[worker()])]))
    assert one == [["tides", [["stream", "", "Harbour", "", ""],
                              ["agent", "under", "Add a tide table", "", "Developer · Reads shop/mail.py"]]]]
    # What waits for them is that wait's own line, so it has no row of an agent too.
    mine = now([stream(flights=[worker(task="t1", stands="asked", state="waits")])], waits=[asked("d1", task="t1", title="The gate")])
    assert grouped(mine) == [["tides", [["stream", "", "Harbour", "", ""]]]]


@needs_node
def test_a_row_says_who_what_and_how_long():
    row = lambda **more: js("r.agent(f)", f=worker(**more))
    assert (row()["says"], row()["time"], row()["stuck"]) == ("Developer · Reads shop/mail.py", "3 min", False)
    assert [row(worked=one)["time"] for one in (12, 59, 60, 3900)] == ["12 s", "59 s", "1 min", "1 h 5 min"]
    stopped = row(state="stopped", stands="stopped")
    assert (stopped["says"], stopped["time"]) == ("Developer · Stopped by you in Build", "")
    turn = row(state="queued", stands="turn")
    assert (turn["says"], turn["time"]) == ("Developer · Waits its turn", "")
    # With no agent at it just then, such as while ae checks it, the step is what's said.
    assert row(does="", who="Merge", name="Merge")["says"] == "Merge · Merge, at work"


@needs_node
def test_a_stuck_agent_is_counted_under_what_waits_for_them():
    silent = worker(task="t8", silent=540)
    failed = worker(task="t7", state="stuck", stands="stuck", why="It failed 3 times.")
    given = now([stream(flights=[silent, worker()])], fixes={"flight": [failed], "next": [], "done_since": 0}, waits=[asked("d1")])
    assert js("r.heading(n)", n=given) == "3 wait for you"
    assert js("r.waiting(n)", n=given) == 3
    assert needed(given) == [["wait", "p1", "d1", ""],
                             ["agent", "p1", "Add a tide table", "Developer · Stuck: no sign of it for 9 min"],
                             ["agent", "p1", "Add a tide table", "Developer · Stuck: It failed 3 times."]]
    # It has its line there, so not one under its stream too.
    assert grouped(given)[0][1] == [["stream", "", "Harbour", "", ""],
                                    ["agent", "under", "Add a tide table", "", "Developer · Reads shop/mail.py"],
                                    ["fixes", "", "Small fixes", "", ""]]
    # One that ae asks about is that question, and is counted once.
    held = now([stream(flights=[failed])], waits=[asked("d1", task="t7", kind="held")])
    assert js("r.heading(n)", n=held) == "1 waits for you"


@needs_node
def test_what_was_just_answered_is_neither_listed_nor_shown_as_being_built():
    given = {**now([stream(flights=[worker(task="t1", silent=600)])]), "pressed": [asked("d1", task="t1", title="The gate")]}
    assert grouped(given) == [["tides", [["stream", "", "Harbour", "", ""]]]]
    assert needed(given) == []


@needs_node
def test_a_design_for_no_stream_has_a_row_and_counts_as_work():
    given = now([stream(done=14)])
    given["projects"][0]["designs"] = [worker(who="Designer", does="Starting")]
    assert grouped(given)[0][1][-1] == ["agent", "", "Add a tide table", "", "Designer · Starting"]
    assert js("r.heading(n)", n=given) == "Nothing waits for you"


@needs_node
def test_what_is_in_no_stream_is_under_its_project_and_small_fixes_are_one_row():
    fixes = {"flight": [], "next": [{"task": "t", "ticket": "1", "title": "A typo"}], "done_since": 0}
    loose = asked("d1", stream=None, title="Project checks", kind="switch")
    assert grouped(now([stream()], fixes=fixes, waits=[loose])) == [["tides", [
        ["stream", "", "Harbour", "", ""], ["fixes", "", "Small fixes", "", ""]]]]
    assert needed(now([stream()], fixes=fixes, waits=[loose])) == [["wait", "p1", "d1", ""]]


@needs_node
def test_a_project_with_only_a_planned_stream_or_a_wait_is_listed_too():
    given = {**now(), "projects": [], "planned": [{"project": "p2", "name": "reefs", "streams": [{"id": "s9", "title": "Beacons"}]}],
             "waits": [asked("d1", stream=None, project="p3", title="Charts")]}
    said = js("r.rows(n, [{ id: 'p3', name: 'charts' }]).map((g) => [g.name, g.rows.map((one) => [one.name, one.says ?? ''])])", n=given)
    assert said == [["reefs", [["Beacons", "Not started"]]]]
    assert js("r.needs(n, [{ id: 'p3', name: 'charts' }]).map((one) => one.projectName)", n=given) == ["charts"]


@needs_node
def test_a_merge_that_waits_says_that_the_checks_passed_where_they_did():
    said = lambda about, needs="Merge it?": js("r.waitSays(w, n)", w=wait("merge", about=about), n=needs)
    assert said({"checked": True, "fits": True}) == "Merge · Checks passed. Merge it?"
    assert said({"checked": False, "fits": True}) == "Merge · Merge it?"  # the project has none
    assert said({"checked": True, "fits": False}, "It can't be merged as it is") == "Merge · It can't be merged as it is"
    assert js("r.waitSays(w, 'Round the times?')", w=wait()) == "Round the times?"


@needs_node
def test_each_kind_of_wait_says_in_a_few_words_what_it_needs():
    need = lambda one, **more: js("r.need(w, more)", w=one, more=more)
    run = wait("permission", about={"what": "run"})
    assert need(run) == "May the lead run a command?"
    assert need(run, builder=True) == "May the builder run a command?"
    assert need(wait("permission", about={"what": "edit"})) == "May the lead write a file?"
    assert need(wait("permission", about={"what": "read"})) == "May the lead read a folder?"
    fits = {"fits": True}
    assert need(wait("merge", ("yes", "no"), about=fits)) == "Merge it?"
    assert need(wait("merge", ("yes", "no"), about={**fits, "design": "s", "differs": [{}]})) == "Merge it? It differs from the design"
    assert need(wait("merge", ("unreviewed", "no"), about=fits)) == "Merge it? Not all was reviewed"
    assert need(wait("merge", ("round", "no"), about={"fits": False})) == "It can't be merged as it is"
    assert need({**wait("switch"), "failed": {"state": "failed"}}) == "The checks failed. Try again?"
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
def test_the_address_of_an_opened_line_and_of_a_question_in_a_chat():
    route = lambda hash: js("r.route(h)", rules=NEW / "chat-rules.js", h=hash)
    assert route("#now/d1") == {"view": "now", "id": "d1"}
    assert route("#now") == {"view": "now", "id": ""}
    assert route("#chat/c1//d1") == {"view": "chat", "id": "c1", "at": "d1"}
    assert route("#chat/c1/p1") == {"view": "chat", "id": "c1", "plan": "p1"}


@needs_node
def test_a_row_opens_whoever_is_at_the_work_and_a_merge_opens_its_own_screen():
    assert js("r.opens(f, '#x')", f={"task": "t1", "who": "Reviewer", "chat": "c 2"}) == "#chat/c%202"
    assert js("r.opens(f, '#x')", f={"task": "t 1", "who": "Merge", "chat": "c2"}) == "#work/t%201/merge"
    assert js("r.opens(f, '#x')", f={"task": "t1", "who": "Developer", "chat": None}) == "#x"
