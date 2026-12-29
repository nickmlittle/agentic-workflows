"""Saying yes to one version of a design, on the page: only beside it, and with all that it's for. Then what the merge says
of it. How it looks is for a browser: `scripts/try_page.py sign`."""

import json

import pytest
from designs_tools import a_set, played_with
from test_page_change_designs import CHANGE, FIRST, SECOND, work
from test_page_rules import NODE, js
from test_page_work import AGENTS, AGREED, question, r

from ae.rules import designs, workflow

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


def test_the_page_to_say_yes_to_has_exactly_that_design_and_every_word():
    about, dock, state = signing("out.push(el('about').textContent, el('sdo').textContent, el('trystate').textContent);")
    for words in ("Build version 2?", "Exactly this design, with what's said here: 1a2b3c4d. If either changes, you're asked again.", "ticket 31 · asked by the lead",
                  "Still loose: 1", "How many people?The lead's pick: Four, as on the box", 'Which day first?You said: "Sunday, please"', "No agent has seen this", "Is it readable?",
                  "What A is.", "Quick.", "Small.", CHANGE["changes"], CHANGE["stays"], CHANGE["unsure"], WORDS["what"], "Onions are there once.", "Sharing the list.",
                  WORDS["know"], "Merging is asked separately."):
        assert words in about, words
    assert "Build version 2" in dock and "Not yet" in dock and "No agent has seen this. 2 things to look at" in dock and state == "Build version 2?"


def test_what_to_look_at_is_one_press_away_also_from_the_design_on_a_phone():
    tab, dock = signing("await click('The design', el('tools')); await click('2 things to look at', el('sdo')); out.push(el('trying').dataset.tab, el('sdo').textContent);", before=PHONE)
    assert tab == "read" and "Build version 2" in dock


def test_only_the_button_starts_it_and_it_is_for_that_question():
    posted = signing("await click('Build version 2', el('sdo')); out.push(went('/answer'), went('/say'));")
    assert posted == [[{"decision": "d1", "choices": ["yes"], "words": ""}], []]


@pytest.mark.parametrize("typed, told", [("yes", 'Then press "Build version 2".'), ("ok!", 'Then press "Build version 2".'), ("no", 'Then press "Not yet".')])
def test_a_typed_yes_starts_nothing_and_says_which_button_does(typed, told):
    posts, hint, line = signing("""
        el('tsay').value = typed; el('tsay').oninput(); el('tline').onsubmit({ preventDefault() {} }); await settle();
        out.push([...went('/answer'), ...went('/say')], el('thint').textContent, el('tsay').value);""", typed=typed)
    assert posts == [] and told in hint and line == typed


def test_a_typed_yes_in_the_talk_is_no_answer_either_also_while_they_let_her_rip():
    posts, hint = signing("""
        el('say').value = 'yes'; document.getElementById('line').onsubmit({ preventDefault() {} }); await settle();
        out.push([...went('/answer'), ...went('/say')], el('hint').textContent);""", at="#talk",
                          works=[work(), work("t2", change=CHANGE), build()], rips=True)
    assert posts == [] and "doesn't answer the question above" in hint


def test_a_press_for_what_was_there_a_moment_before_does_not_count():
    """They're at version 2 as the question comes, right where another button was."""
    first, then = signing("""
        await comesAsk({ ...asked, id: 'd2', rev: 50 }); await click('Build version 2', el('sdo')); out.push(went('/answer').length);
        later += 1000; await click('Build version 2', el('sdo')); out.push(went('/answer').map((one) => one.decision));""",
                          )
    assert first == 0 and then == ["d2"]


def test_no_yes_goes_out_while_what_they_wrote_about_it_is_not_in_it():
    """They're told to write there how a loose one should be. A yes right after it would build the lead's pick."""
    typed, cleared, sent, over, posted = signing("""
        const dock = () => el('sdo').textContent, off = () => 'disabled' in el('sdo').querySelectorAll('button').find((one) => one.textContent === 'Build version 2').attrs;
        el('tsay').value = 'For six people'; el('tsay').oninput(); out.push([off(), dock().includes("isn't in it yet")]);
        el('tsay').value = ''; el('tsay').oninput(); out.push(off());
        await comes({ entries: [{ ...entries[0], id: 'mine', place: 99, kind: 'message', by: 'owner', state: 'waiting', text: 'For six people', made: '2026-03-01T12:05:00Z', design_set: null, decision: null, data: { looking: { set: 's2', key: 'A' } } }] });
        out.push([off(), dock().includes('has to read what you said')]);
        await comes({ entries: [{ ...entries[0], id: 'mine', place: 99, kind: 'message', by: 'owner', state: 'done', text: 'For six people', made: '2026-03-01T12:05:00Z', design_set: null, decision: null, data: { looking: { set: 's2', key: 'A' } } }] });
        out.push(off()); out.push(went('/answer'));""")
    assert (typed, cleared, sent, over, posted) == ([True, True], False, [True, True], False, [])


def test_each_of_two_questions_about_one_design_is_the_one_they_came_to_look_at():
    """One for each ticket. A yes for the other ticket would be for other words."""
    other = build(id="b2", ticket="30")
    scenario = """
        const second = { ...ask2, rev: 60 }; await comesAsk(second); later += 1000;
        const open = async (task) => { const one = root.querySelectorAll('button').find((each) => each.attrs['data-f'] === `${task}look`); one.onclick(); await settle(); later += 1000; };
        for (const task of ['b1', 'b2']) { await at(`#inbox/work-${task}`); later += 1000; await open(task); out.push([el('about').textContent.includes(task === 'b1' ? 'ticket 31 ·' : 'ticket 30 ·'), el('about').textContent.includes('asked about version 2 for ticket')]); }
        await click('Build version 2', el('sdo')); out.push(went('/answer').map((one) => one.decision));"""
    first, second, posted = signing(scenario, works=[work(), work("t2", change=CHANGE), build(), other], ask2=ask(other, id="d2"))
    assert first == second == [True, True] and posted == ["d2"]


def test_it_says_that_the_same_design_is_being_built_for_another_ticket():
    other = build(id="b2", state="going", base="f" * 40, ticket="30")
    about = signing("out.push(el('about').textContent);", works=[work(), work("t2", change=CHANGE), other, build()])[0]
    assert "This one is being built already, for ticket 30. A yes builds it for ticket 31 too." in about


def test_what_is_said_there_instead_goes_to_the_lead_with_that_version():
    said = signing("""
        el('tsay').value = 'For six people'; el('tsay').oninput(); el('tline').onsubmit({ preventDefault() {} }); await settle();
        out.push(went('/say').map((one) => [one.text, one.set, one.key]));""")[0]
    assert said == [["For six people", "s2", "A"]]


def test_another_version_has_no_button_to_build_and_leads_to_the_one_that_is_asked_about():
    about, dock, there = signing("""
        out.push(el('about').textContent, el('sdo').textContent);
        await click('See version 2', el('about')); out.push(el('sdo').textContent);""", at="#designs/s1/B")
    assert "You're asked about version 2. Nothing is built before you say so there." in about and "Build" not in dock and "Build version 2" in there


@pytest.mark.parametrize("how, words", [
    ("await word(frames()[0], 'failed', 'Oops');", "It doesn't open, so it can't be built"),
    ("ui_down = await stops();", "Build version 2")], ids=["it doesn't open", "ae is away"])
def test_no_yes_to_what_they_can_not_see_or_that_ae_would_not_hear(how, words):
    shut, posts = signing(f"""let ui_down; {how}
        const one = el('sdo').querySelectorAll('button').find((each) => each.attrs['data-f'] === 'build'); out.push([one.textContent, 'disabled' in one.attrs], went('/answer'));""")
    assert shut == [words, True] and posts == []


def test_it_can_not_start_while_the_reviewers_tool_is_not_there():
    name, about = signing("""const one = el('sdo').querySelectorAll('button').find((each) => each.attrs['data-f'] === 'build'); out.push([one.textContent, 'disabled' in one.attrs], el('about').textContent);""", codex=False)
    assert name == ["Choose who reviews first", True] and "Codex isn't on this laptop, so it can't review" in about


def test_the_talk_and_the_inbox_only_lead_there():
    talk, inbox = signing("""
        const buttons = (where) => where.querySelectorAll('.ask').at(-1).querySelectorAll('button').map((one) => one.textContent); out.push([log.querySelectorAll('.ask').at(-1).textContent, buttons(log)]);
        await at('#inbox/work-b1'); out.push(buttons(el('view')));
        await click('Look at it', el('view')); out.push(el('tryname').textContent, el('sdo').textContent);""", at="#talk")[:2]
    assert 'Build version 2 of "The list"?' in talk[0] and talk[1] == inbox == ["1.Look at it", "2.Not yet"]


def test_it_is_never_one_of_several_in_a_question():
    one, two = ({**ask(build(id=f"b{n}"), id=f"d{n}"), "outcome": {"together": "g"}} for n in (1, 2))
    plain = [{**each, "about": {**each["about"], "agreed": WORDS}} for each in (one, two)]
    assert js("r.inOne(one, [one, two])", one=one, two=two) == [] and len(js("r.inOne(one, [one, two])", one=plain[0], two=plain[1])) == 2
    assert js("r.inOne(two, [one, two])", one=one, two=plain[1]) == []


# Which one they want


def test_take_tells_the_lead_and_builds_nothing():
    posted, dock = played_with("""await click('B. Way B', log); await word(frames()[0], 'opened');
        out.push(el('sdo').textContent); await click('Take B', el('sdo')); out.push(posts.filter(([path]) => /say|answer/.test(path)).map(([path, given]) => [path, given.text, given.set, given.key]));""",
                               [FIRST], [work()])[::-1]
    assert posted == [["/api/say", "Take B", "s1", "B"]] and "Taking one builds nothing yet. You see what it does first." in dock


def test_side_by_side_each_has_its_own():
    posted = played_with("""room = true; await click('A. Way A', log); await click('Side by side', el('tools'));
        await click('Take C', stage()); out.push(posts.filter(([path]) => path.endsWith('/say')).map(([, given]) => [given.text, given.key]));""", [FIRST], [work()])[0]
    assert posted == [["Take C", "C"]]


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


@pytest.mark.parametrize("state, choices, why", [("withdrawn", None, "Something came."), ("answered", ["yes"], "")])
def test_a_newer_version_after_the_question_or_after_the_yes_says_that_it_is_not_built(state, choices, why):
    """Example 2 of the sign-off: "A design changes after your yes: ae asks you again before anything is built." """
    old = build(chosen(FIRST, "B", None))
    its = ask(old, state=state, choices=choices, why=why)
    about, dock = signing("out.push(el('about').textContent, el('sdo').textContent);", works=[work(), work("t2", change=CHANGE), {**old, "decisions": [its]}],
                          asked=its, at="#designs/s1/B")
    assert "B of version 1 isn't built. Version 2 came after you were asked about it, so a yes to it doesn't count any more." in about
    assert "Take B of version 1 after all" in dock and "Build" not in dock


def test_while_it_is_built_the_design_says_so_and_nothing_can_be_taken():
    going = build(state="going", base="0" * 40)
    about, dock, state = signing("out.push(el('about').textContent, el('sdo').textContent, el('trystate').textContent);", works=[work(), work("t2", change=CHANGE), going],
                                 asked=ask(going, state="answered", choices=["yes"]))
    assert "Version 2 is being built" in about and "The builder has exactly that one beside it" in about and dock == "" and state == "Version 2 is being built"


def test_once_it_is_built_it_says_that_too():
    done = build(state="done", base="0" * 40, tidied="yes", ended="2026-03-02T10:00:00Z")
    about, dock = signing("out.push(el('about').textContent, el('sdo').textContent);", works=[work(), work("t2", change=CHANGE), done], asked=ask(done, state="answered", choices=["yes"]))
    assert "This one is built. The design stays as it was." in about and "Take" not in dock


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


def test_beside_the_design_it_says_that_this_yes_also_starts_the_build():
    says = [{"id": "yes", "label": "Build version 2", "detail": "This yes to the design also starts the build."},
            {"id": "no", "label": "Not yet", "detail": "Nothing is started, and the ticket stays as it is."}]
    dock, = signing("out.push(el('sdo').textContent);", asked=ask(build(), options=says))
    assert "This yes to the design also starts the build." in dock and "Not yet: Nothing is started, and the ticket stays as it is." in dock
