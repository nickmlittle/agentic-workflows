"""Saying yes to one version of a design, on the page: only beside it, and with all that it's for. Then what the merge says
of it. How it looks is for a browser: `scripts/try_page.py sign`."""

import json

import pytest
from designs_tools import a_set, played_with
from test_page_rules import NODE, js
from test_page_work import AGENTS, AGREED, question, r

from ae.rules import designs, workflow
from test_page_designer import drawing
from test_page_designer import draws

MIX = "B, but with A's list"
CHANGE = {"version": 2, "from": 1, "changes": "The list is A's: by aisle.", "stays": "B's way to choose the meals.", "unsure": "Onions are in three meals.",
          "words": MIX, "said": "m1", "begins": []}
def work(id="t1", state="done", change=None, **more):
    made = drawing(1 if change else 3, state=state, attempts=[draws("finished" if state == "done" else "going")], id=id, conversation="talk",
                   made=f"2026-03-0{id[-1]}T09:00:00Z", **more)
    made["task"]["agreed"] |= {"change": change} if change else {}
    return made
FIRST = a_set(task="t1", dropped=None)
SECOND = a_set("s2", 2, "A", task="t2", dropped=None)


pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

LOOSE = [{"what": "How many people?", "pick": "Four, as on the box", "said": ""}, {"what": "Which day first?", "pick": "Monday", "said": "Sunday, please"}]
WORDS = {**AGREED, "what": "A list in the order of the shop.", "right": ["Onions are there once."], "not": ["Sharing the list."], "know": "It needs the weeks."}


def chosen(found=SECOND, key="A", change=CHANGE, loose=LOOSE):
    return designs.to_build(found, key, change, loose)


def build(design=None, state="proposed", base="", id="b1", **more):
    made = work("t9")
    made["task"] |= {"id": id, "ticket": "31", "title": "The shopping list", "state": state, "base": base, "agreed": {**WORDS, "design": design or chosen(), "as_of": 4},
                     "workflow": workflow.plan(AGENTS), "tidied": "", "ended": None, **more}
    made["stages"] = [{"id": f"{id}{n}", "name": plan["name"], "plan": plan, "why": "", "skipped_by": None, "sha": None, "state": "waiting", "began": None, "ended": None,
                       "version": 1} for n, plan in enumerate(workflow.plan(AGENTS))]
    return {**made, "attempts": [], "evidence": [], "switch": "s", "next": {"do": "owner" if not base else "running", "stage": f"{id}0", "why": ""}}


def ask(its, id="d1", state="open", choices=None, why="", **more):
    task = its["task"]
    about = {"title": task["title"], "ticket": task["ticket"], "agreed": task["agreed"], "workflow": task["workflow"], "code": "1a2b3c4d"}
    return {**question("work", state, choices, **about), "id": id, "rev": 1, "task": task["id"], "project": "p", "conversation": "talk", "why": why, "outcome": {},
            "pick": [], "many": False, "replaces": None, "asked": "2026-03-01T12:00:00Z", **more}


# The page with version 2 of the list, and time that goes by: a press right after something came is meant for what was there before
SETUP = """
let later = 0; const real = Date.now; Date.now = () => real() + later;
answers.answer = (path) => ({ decision: { ...asked, state: 'answered', choices: ['yes'], rev: 99 } });
answers.tools = () => ({ tools: [{ name: 'claude', label: 'Claude Code', there: true }, { name: 'codex', label: 'Codex', there: codex }] });
const at = (hash) => { location.hash = hash; for (const run of heard.popstate) run(); return settle(); };
const went = (name) => posts.filter(([path]) => path.endsWith(name)).map(([, given]) => given);
const comesAsk = (one = asked) => comes({ decisions: [one], entries: [{ ...entries.at(-1), id: `a${one.id}`, place: 90 + rev, kind: 'question', by: 'lead', design_set: null, decision: one.id, data: {} }] });
"""


PHONE = "globalThis.matchMedia = () => ({ matches: true, addEventListener() {} });\n"


def signing(scenario, sets=(FIRST, SECOND), works=None, at="#designs/s2/A", asked=None, codex=True, before="", **more):
    its = build()
    start = f"await at('{at}'); await comesAsk(); later = 1000;\n"
    return played_with(start + scenario, list(sets), works if works is not None else [work(), work("t2", change=CHANGE), its], before=before + SETUP,
                       asked=asked or ask(its), codex=codex, **more)


def test_it_is_never_one_of_several_in_a_question():
    one, two = ({**ask(build(id=f"b{n}"), id=f"d{n}"), "outcome": {"together": "g"}} for n in (1, 2))
    plain = [{**each, "about": {**each["about"], "agreed": WORDS}} for each in (one, two)]
    assert js("r.inOne(one, [one, two])", one=one, two=two) == [] and len(js("r.inOne(one, [one, two])", one=plain[0], two=plain[1])) == 2
    assert js("r.inOne(two, [one, two])", one=one, two=plain[1]) == []


# Which one they want


@pytest.mark.parametrize("keys, version, last, words", [
    ("ABC", 1, True, "Take B"), ("ABC", 1, False, "Take B of version 1 after all"), ("A", 2, True, "Take version 2"), ("A", 1, False, "Take version 1 after all")])
def test_what_the_button_says(keys, version, last, words):
    assert json.loads(_rules(f"d.taking(set, '{keys[-2:][0]}', last ? set : {{}})", set=a_set(version=version, keys=keys), last=last)) == words


def _rules(what, **given):
    import subprocess

    from test_page_rules import RULES
    code = "".join(f"const {name} = {json.dumps(value)};" for name, value in given.items())
    return subprocess.run([NODE, "--input-type=module", "-e", f"import * as d from {json.dumps((RULES.parent / 'design-rules.js').as_uri())};{code}console.log(JSON.stringify({what}))"],
                          capture_output=True, text=True, check=True).stdout


# After it


def merged(design=True, by_itself=True, seen=""):
    its = build(state="done", base="0" * 40)
    if not design:
        its["task"]["agreed"].pop("design")
    its["stages"] = [{**one, "state": "done"} for one in its["stages"]]
    build_, last = its["stages"][0], its["stages"][-1]
    its["attempts"] = [{"id": "a1", "stage": build_["id"], "state": "finished", "role": "builder", "said": {"seen": seen}},
                       {"id": "a2", "stage": last["id"], "state": "finished", "role": "ae", "said": {"by_itself": by_itself}}]
    return its


@pytest.mark.parametrize("given, count", [({}, 2), ({"by_itself": False}, 0), ({"design": False}, 0), ({"seen": "The list, at both sizes."}, 2)])
def test_what_merged_by_itself_says_what_to_look_at_now(given, count):
    """They weren't asked before the merge. If they were, they had it there. Also if an agent claims that it looked."""
    its = merged(**given)
    assert len(r("w.toLookAt(this_)", this_=its)) == count
    line = r("w.line(this_, { clock: () => '' }).words", this_=its)
    assert ("Look at it yourself" in line) == bool(count)


def test_it_says_there_too_what_differs_and_apart_what_was_said_before_the_last_review():
    """The same as `workflow.differs`, which is for the question before a merge."""
    its = merged()
    review = [one for one in its["stages"] if "review" in one["plan"]["shows"]][-1]
    its["attempts"][0]["said"]["differs"] = ["The rows are blue."]
    its["attempts"].insert(1, {"id": "a9", "stage": review["id"], "state": "finished", "role": "reviewer", "said": {"differs": ["The rows are green. It has no blue."]}})
    assert r("w.differsIn(this_).map((one) => [one.head, one.text])", this_=its) == [["The rows are green.", "It has no blue."]]
    assert r("w.differsIn(this_, true).map((one) => [one.text, one.by])", this_=its) == [["The rows are blue.", "the builder"]]


def test_the_merge_says_what_differs_and_what_to_look_at_before_it():
    its = merged(by_itself=False)
    its["findings"] = []
    design = its["task"]["agreed"]["design"]
    about = {"sha": "a" * 40, "fits": True, "reviewed": "a" * 40, "checked": True, "seen": [], "unchecked": [], "skipped": [], "secrets": [], "main": [], "repaired": [],
             "design": {**{name: design[name] for name in ("set", "key", "name", "version", "one_of", "called", "look")}, "code": "1a2b3c4d"},
             "differs": [{"stage": "second review", "text": "The rows are higher. A thumb needs that."}]}
    asks = r("w.mergeAsks(ask_, this_)", this_=its, ask_=question("merge", **about))
    assert asks["look"] == design["look"] and [one["text"] for one in asks["differs"]] == ["A thumb needs that."] and asks["differs"][0]["head"] == "The rows are higher."
    assert "How it looks." not in [one["head"] for one in asks["nobody"]]
