"""A flow's chat: the steps along the top, what's said of the step, and the presses (run in Node where that's installed)."""

import json
import subprocess

import pytest
from stand_in import BROWSER
from test_page_new import SETUP
from test_page_now import NEW, js as now_js, needs_node
from test_page_rules import NODE, NODE_MAY_TAKE

TITLES = [("investigate", "Investigate", "A developer makes it happen and finds why."), ("fix", "Fix", "A builder fixes it and adds a test."),
          ("review", "Review", "A second model reads the change. Tests must pass."), ("check", "Your check", "You try the fix before it merges.")]


def flow(at="fix", states=("done", "now", "todo", "todo"), skippable=True, paused=False, undo="", signs=()):
    return {"flow": "f", "conversation": "c", "project": "p", "kind": "bug", "mode": "prove", "at": at, "face": "",
            "paused": paused, "skippable": skippable, "undo": undo,
            "steps": [{"block": block, "title": title, "note": note, "state": state, "signs": block in signs,
                       "changed": "2026-12-31T12:00:00Z"} for (block, title, note), state in zip(TITLES, states)]}


def js(expression, **given):
    return now_js(expression, rules=NEW / "flow-rules.js", **given)


def said(notes):
    return [(one["text"], [each["words"] for each in one["acts"]]) for one in notes]


@needs_node
def test_the_steps_show_where_the_flow_is_and_only_what_it_has_been_through_opens():
    bar = js("r.bar(f, 1)", f=flow(at="review", states=("skipped", "done", "now", "todo")))
    assert [(one["label"], one["state"], one["words"], one["reachable"], one["shown"]) for one in bar] == [
        ("Investigate, skipped", "skip", "skipped", True, False), ("Fix", "done", "done", True, True),
        ("Review", "now", "where it is", True, False), ("Your check", "", "not yet", False, False)]


@needs_node
def test_the_step_its_at_says_what_it_is_and_can_be_skipped():
    assert said(js("r.notes(f, 1)", f=flow())) == [("A builder fixes it and adds a test.", ["Skip this step"])]


@needs_node
def test_no_skip_is_offered_where_it_isnt_allowed():
    signing = flow(skippable=False, signs=("fix",))
    assert said(js("r.notes(f, 1)", f=signing)) == [("A builder fixes it and adds a test. It can't be skipped.", [])]
    check = flow(at="check", states=("done", "done", "done", "now"), skippable=False)
    assert said(js("r.notes(f, 3)", f=check)) == [("You try the fix before it merges.", [])]


@needs_node
def test_an_earlier_step_can_be_gone_back_to_and_a_skipped_one_done_after_all():
    past = js("r.notes(f, 0)", f=flow())
    assert said(past) == [("Looking back at Investigate. Work goes on at Fix.", ["Go back to this step", "Back to Fix"])]
    assert [(one["does"], one["block"]) for one in past[0]["acts"]] == [("back", "investigate"), ("see", "fix")]
    skipped = js("r.notes(f, 0)", f=flow(states=("skipped", "now", "todo", "todo")))
    assert said(skipped) == [("You skipped Investigate on 31 Dec. It's noted.", ["Do it after all", "Back to Fix"])]
    assert skipped[0]["acts"][0]["does"] == "back"


@needs_node
def test_after_going_back_there_is_an_undo():
    notes = js("r.notes(f, 1)", f=flow(undo="fix"))
    assert said(notes)[0] == ("Back at Fix. The steps after it are done again. What's built stays until then.", ["Undo"])
    assert (notes[0]["acts"][0]["does"], notes[0]["acts"][0]["block"]) == ("undo", "fix")


@needs_node
def test_each_step_has_its_write_up_beside_the_talk():
    now = flow()
    assert [js("r.pane(f, i)", f=now, i=at)["title"] for at in range(4)] == ["What was wrong", "The change", "The change", "Try it"]
    assert js("r.pane(f, 0)", f=flow(states=("skipped", "now", "todo", "todo")))["tag"] == "Skipped"


@needs_node
def test_a_step_thats_written_up_shows_that_in_place_of_what_stands_there_until_then():
    written = flow()
    written["steps"][0]["write_up"] = "The hinge is dry."
    pane = js("r.pane(f, 0)", f=written)
    assert (pane["title"], pane["text"], pane["written"]) == ("What was wrong", "The hinge is dry.", True)
    assert not js("r.pane(f, 1)", f=written)["written"]


@needs_node
def test_the_write_up_stands_beside_the_talk():
    written = flow()
    written["steps"][1]["write_up"] = "The tile address is **missing**."
    seen, = page("out.push(text());", written)
    assert "The tile address is missing." in seen


def page(scenario, shown, phone=False, first=""):
    given = "".join(f"const {name} = {json.dumps(value)};\n" for name, value in
                    {"stored": {}, "at": "#chat/c", "phone": phone, "the_flow": shown}.items())
    code = f"""{BROWSER}{given}{SETUP}
answers.state = () => ({{ ...none(), rev, problem: '', projects: [{{ id: 'p', rev: 1, name: 'trail-notes', folders: [], settings: '' }}],
  conversations: [{{ id: 'c', rev: 1, project: 'p', made: '1', title: 'Map is grey', seen: 99 }}] }});
// The stand-in's elements can't say what classes they have, which the chat asks.
Object.defineProperty(El.prototype, 'classList', {{ get() {{ const el = this; return {{ toggle() {{}}, add() {{}}, remove() {{}}, contains: (one) => el.className.split(' ').includes(one) }}; }} }});
const before = answers.now;
answers.now = () => ({{ ...before(), flows: [the_flow] }});
answers.conversation = () => ({{ entries: [{{ id: 'e', conversation: 'c', place: 1, kind: 'note', by: 'owner', data: {{ how: 'flow' }}, state: 'done', made: '2026-12-31T12:00:00Z', text: 'You skipped Investigate, 31 Dec' }}], decisions: [], earlier: 0, more: false }});
{first}const out = [];
await import({(NEW / 'page.js').as_uri()!r}); await settle();
const chat = () => document.getElementById('chat');
const text = () => chat().textContent;
const button = (words) => chat().querySelectorAll('button').find((one) => one.textContent.startsWith(words));
const pressed = async (words) => {{ button(words).onclick(); await settle(); }};
{scenario}
process.stdout.write(JSON.stringify(out)); process.exit(0);"""
    done = subprocess.run([NODE, "--input-type=module", "-"], input=code, capture_output=True, text=True,
                          encoding="utf-8", timeout=NODE_MAY_TAKE)
    assert done.returncode == 0 and done.stdout, done.stderr
    return json.loads(done.stdout)


@needs_node
def test_a_flows_chat_has_its_header_steps_note_and_write_up_and_what_was_skipped_is_in_the_talk():
    seen, = page("out.push(text());", flow())
    for words in ("Map is grey", "Quick bug fix, trail-notes", "Investigate", "Your check", "Pause", "Skip this step",
                  "A builder fixes it and adds a test.", "The change", "You skipped Investigate, 31 Dec"):
        assert words in seen


@needs_node
def test_skipping_and_pausing_are_the_owners_presses():
    skipped, paused = page("""
        await pressed('Skip this step'); out.push(posted.filter(([name]) => name === 'flow_skip').map(([, body]) => body));
        await pressed('Pause'); out.push(posted.filter(([name]) => name === 'flow_pause').map(([, body]) => body));
    """, flow())
    assert [(one["flow"], one["block"], bool(one["once"])) for one in skipped] == [("f", "fix", True)]
    assert paused == [{"flow": "f"}]


@needs_node
def test_a_paused_flow_says_so_and_is_continued():
    seen, sent = page("""
        out.push(text()); await pressed('Continue'); out.push(posted.filter(([name]) => name === 'flow_resume').map(([, body]) => body));
    """, flow(paused=True))
    assert "Paused. Nothing new starts until you continue." in seen and sent == [{"flow": "f"}]


@needs_node
def test_looking_back_then_going_back_and_undo():
    looked, back, undone = page("""
        await pressed('Investigate'); out.push(text());
        await pressed('Go back to this step'); out.push(posted.filter(([name]) => name === 'flow_back').map(([, body]) => body));
        await pressed('Back to Fix'); await pressed('Undo'); out.push(posted.filter(([name]) => name === 'flow_back').at(-1)[1]);
    """, flow(undo="fix"))
    assert "Looking back at Investigate. Work goes on at Fix." in looked
    assert [(one["flow"], one["block"], "undo" in one) for one in back] == [("f", "investigate", False)]
    assert (undone["block"], undone["undo"]) == ("fix", True)


@needs_node
def test_going_back_on_a_phone_opens_that_steps_write_up():
    talking, gone_back = page("""
        const of = () => chat().querySelector('section.chat').className;
        await pressed('Investigate'); out.push(of()); await pressed('Go back to this step'); out.push(of());
    """, flow(), phone=True)
    assert "on-pane" not in talking and "on-pane" in gone_back


@needs_node
def test_a_step_not_reached_yet_cant_be_opened():
    seen, = page("await pressed('Your check'); out.push(text());", flow())
    assert "A builder fixes it and adds a test." in seen and "Looking back" not in seen


@needs_node
def test_a_phone_shows_the_talk_or_the_write_up_by_its_tabs():
    first, then = page("""
        const of = () => chat().querySelector('section.chat').className;
        out.push(of()); await pressed('The change'); out.push(of());
    """, flow(), phone=True)
    assert "on-pane" not in first and "on-pane" in then


def looked(state="stuck", at="investigate", write_up="", **reading):
    """A bug flow at its first step, with what a developer of ae's has read so far."""
    shown = flow(at=at, states=(state, "todo", "todo", "todo") if at == "investigate" else ("done", "now", "todo", "todo"))
    shown["steps"][0].update(write_up=write_up, reading={
        "id": "r1", "state": "done", "why": "", "found": False, "summary": "It didn't happen here.", "items": ["Opened the map ten times"],
        "question": {"ask": "When is it grey?", "choices": ["In the day", "At night"], "pick": "At night"},
        "sensitive": "no", "changes_screen": "no", **reading} if reading.get("state") != "none" else None)
    return shown


@needs_node
def test_while_its_read_the_first_step_says_that_its_being_looked_into():
    going = looked(state="now")
    going["steps"][0]["reading"] = {**going["steps"][0]["reading"], "state": "going", "found": None}
    pane = js("r.pane(f, 0)", f=going)
    assert (pane["title"], pane["tag"], pane["written"], pane["acts"]) == ("What was wrong", "Looking", False, [])
    going["steps"][0]["reading"].update(state="limit", why="No usage left.")
    pane = js("r.pane(f, 0)", f=going)
    assert pane["tag"] == "Waiting" and "No usage left." in pane["text"]


@needs_node
def test_what_wasnt_found_shows_what_was_tried_and_asks_with_the_likeliest_first_marked():
    pane = js("r.pane(f, 0)", f=looked())
    assert (pane["title"], pane["tag"], pane["text"]) == ("What's known", "Not found yet", "It didn't happen here.")
    assert pane["tried"] == ["Opened the map ten times"] and "ask" not in pane and "summary" not in pane
    assert [(one["does"], one["words"], one.get("go", False)) for one in pane["acts"]] == [
        ("say", "In the day", False), ("say", "At night", True), ("skip", "Fix from what you said", False)]


@needs_node
def test_a_reading_that_couldnt_be_done_is_tried_again_or_left():
    pane = js("r.pane(f, 0)", f=looked(found=None, why="It ended without a report that ae can read.", question=None, items=None, summary=None))
    assert pane["tag"] == "Stuck" and "without a report" in pane["text"]
    assert [(one["does"], one["words"]) for one in pane["acts"]] == [("retry", "Try again"), ("skip", "Fix from what you said")]


@needs_node
def test_what_was_found_stays_beside_the_talk_at_the_steps_after():
    found = looked(at="fix", write_up="The style was renamed.", found=True)
    for at in (1, 2, 3):
        assert js("r.pane(f, i)", f=found, i=at)["cause"] == "The style was renamed."
    assert js("r.pane(f, 0)", f=found)["text"] == "The style was renamed."


@needs_node
def test_its_choices_try_again_and_fix_from_what_you_said_are_the_owners_presses():
    seen, said, skipped = page("""
        out.push(text());
        await pressed('At night'); out.push(posted.filter(([name]) => name === 'say').map(([, body]) => body));
        await pressed('Fix from what you said'); out.push(posted.filter(([name]) => name === 'flow_skip').map(([, body]) => body));
    """, looked())
    assert "Tried" in seen and "Opened the map ten times" in seen
    assert [(one["conversation"], one["text"], bool(one["once"])) for one in said] == [("c", "At night", True)]
    assert [(one["flow"], one["block"]) for one in skipped] == [("f", "investigate")]
    sent, = page("""
        await pressed('Try again'); out.push(posted.filter(([name]) => name === 'flow_read_again').map(([, body]) => body));
    """, looked(found=None, why="It crashed.", question=None, items=None))
    assert sent == [{"flow": "f", "reading": "r1"}]


@needs_node
def test_while_the_developer_looks_the_talk_says_so_as_drawn_and_the_pick_is_the_main_button():
    going = looked(state="now")
    going["steps"][0]["reading"].update(state="going", found=None)
    busy, = page("out.push(text());", going)
    assert "The developer is making it happen" in busy
    quiet, main = page("out.push(text()); out.push(button('At night').className);", looked())
    assert "making it happen" not in quiet and main == "btn go"


SAID = {"id": "n", "conversation": "c", "place": 2, "kind": "note", "by": "ae", "state": "done", "made": "2026-12-31T12:01:00Z",
        "text": "The developer couldn't make it happen",
        "data": {"how": "flow", "move": "read", "press": "", "said": "It didn't happen here.\n\nWhen is it grey?"}}
HAD = {"id": "w", "conversation": "c", "place": 3, "kind": "message", "by": "owner", "state": "waiting", "made": "2026-12-31T12:02:00Z",
       "text": "Only at night", "data": {"developer": True}}


def with_entries(*entries):
    return f"answers.conversation = () => ({{ entries: {json.dumps(entries)}, decisions: [], earlier: 0, more: false }});\n"


@needs_node
def test_the_developers_own_words_and_question_stand_in_the_talk():
    seen, = page("out.push(chat().querySelectorAll('.reply').map((one) => one.textContent).join('|'));", looked(), first=with_entries(SAID))
    assert seen.startswith("Developer") and "It didn't happen here." in seen and "When is it grey?" in seen


@needs_node
def test_at_investigate_the_box_says_developer_as_drawn():
    foot = "out.push(chat().querySelectorAll('.to span')[0].textContent, chat().querySelectorAll('textarea')[0].placeholder);"
    assert page(foot, looked()) == ["Developer", "Say what you saw"]
    assert page(foot, looked(state="now")) == ["Developer", "Say something"]
    assert page(foot, looked(at="fix", found=True, write_up="The style was renamed."))[0] == "Lead"


@needs_node
def test_a_message_that_the_developer_has_offers_no_take_back():
    seen, = page("out.push(text());", looked(), first=with_entries(HAD))
    assert "Only at night" in seen and "The developer has it." in seen and "Take back" not in seen


def fixed(at="check", **fix):
    """A bug flow with its fix, as `now` hands it over."""
    states = {"fix": ("done", "now", "todo", "todo"), "review": ("done", "done", "now", "todo"),
              "check": ("done", "done", "done", "now"), "": ("done", "done", "done", "done")}[at]
    shown = flow(at=at, states=states)
    shown["steps"][0].update(write_up="The hinge is dry.", reading={"id": "r1", "state": "done", "found": True})
    shown["fix"] = None if fix.pop("none", False) else {
        "task": "t", "done": False, "changed": ["The hinge is oiled."], "to_try": ["Open the gate and let go."],
        "unchecked": ["Whether it shuts in the wind."], "waits": "", "asks": "", "draft": None,
        "merge": {"decision": "d", "choice": "yes", "label": "It works, merge", "question": "Merge The gate, as it is?"}, **fix}
    return shown


@needs_node
def test_your_check_lists_what_was_wrong_what_changed_and_what_to_try():
    seen, = page("out.push(text());", fixed())
    for words in ("Try it", "Waits for you", "The hinge is dry.", "The hinge is oiled.", "What to try", "Open the gate and let go.",
                  "Whether it shuts in the wind.", "Merge The gate, as it is?", "It works, merge", "Still wrong"):
        assert words in seen


@needs_node
def test_your_check_lists_what_differs_from_the_design_by_the_button_that_merges():
    seen, = page("out.push(text());", fixed(differs=["The latch is grey."]))
    assert "Different from the design" in seen and "The latch is grey." in seen and "It works, merge" in seen
    assert "Different from the design" not in page("out.push(text());", fixed(differs=[]))[0]


@needs_node
def test_it_works_merge_answers_the_merge_question_and_still_wrong_goes_back_to_step_one():
    merged, wrong = page("""
        await pressed('It works, merge'); out.push(posted.filter(([name]) => name === 'answer').map(([, body]) => body));
        await pressed('Still wrong'); out.push(posted.filter(([name]) => name === 'flow_back').map(([, body]) => body));
    """, fixed())
    assert merged == [{"decision": "d", "choices": ["yes"]}]
    assert [(one["flow"], one["block"]) for one in wrong] == [("f", "investigate")]


@needs_node
def test_without_a_question_to_merge_there_is_no_merge_button():
    seen, = page("out.push(text());", fixed(merge=None, waits="It waits until you continue its flow."))
    assert "It works, merge" not in seen and "It waits until you continue" in seen and "Still wrong" in seen


@needs_node
def test_a_merged_fix_says_what_happened_and_offers_nothing():
    seen, = page("out.push(text());", fixed(at="", done=True, merge=None))
    assert "What happened" in seen and "Merged" in seen and "Still wrong" not in seen and "It works, merge" not in seen


@needs_node
def test_a_github_ticket_is_shown_word_for_word_and_made_on_the_press():
    draft = {"title": "The gate squeaks", "text": "What the owner saw:\n\n**The gate** squeaks.", "why": "It may touch money."}
    shown = fixed(at="fix", none=True)
    shown["fix"] = {"draft": draft}
    seen, sent = page("""
        out.push(text()); await pressed('Make the ticket'); out.push(posted.filter(([name]) => name === 'flow_file').map(([, body]) => body));
    """, shown)
    assert draft["text"] + "\n\n**Risky:** It may touch money." in seen and "on GitHub" in seen  # as it's added there
    assert sent == [{"flow": "f", "text": draft["text"]}]


@needs_node
def test_a_pull_request_is_shown_before_it_is_opened():
    seen, = page("out.push(text());", fixed(pull_request="The gate squeaks\n\nFix this bug."))
    assert "The pull request will say" in seen and "Fix this bug." in seen


# A fix that's designed first. The words are the signed drawing's.


def designed(at="fix", wanted=True, signed=None, making=False, keys="A", found=(), seen=(), **more):
    """A bug flow with what `now` says of its design."""
    shown = fixed(at=at, merge=None, **more)
    shown["skippable"] = not (wanted and not signed)
    drawn = {"id": "s1", "name": "The map", "version": 2,
             "keys": [{"key": key, "name": f"Way {key}", "line": f"What {key} is."} for key in keys]} if keys else None
    shown["design"] = {"wanted": wanted, "found": list(found), "seen": list(seen), "making": making, "set": drawn if wanted else None,
                       "signed": signed}
    return shown


@needs_node
def test_a_fix_that_puts_a_screen_back_offers_to_design_it_first_and_only_the_press_says_so():
    seen, sent = page("""
        out.push(text()); await pressed('It changes how it looks'); out.push(posted.filter(([name]) => name === 'flow_design').map(([, body]) => body));
    """, designed(wanted=False))
    assert "Front end, no design" in seen and "It puts the screen back how it was meant to be." in seen
    assert [(one["flow"], one["first"], bool(one["once"])) for one in sent] == [("f", True, True)]


@needs_node
def test_at_fix_the_design_waits_to_be_signed_off_and_the_step_cant_be_skipped():
    seen, signed, back = page("""
        out.push(text());
        await pressed('Sign off the design'); out.push(posted.filter(([name]) => name === 'flow_sign').map(([, body]) => body));
        await pressed('It only puts it back'); out.push(posted.filter(([name]) => name === 'flow_design').map(([, body]) => body));
    """, designed())
    for words in ("The design", "Waits for you", "With the change, version 2", "Way A: What A is.", "Open it to try",
                  "Front end, with a design", "You said it changes how the screen looks", "It can't be skipped."):
        assert words in seen
    assert "Skip this step" not in seen
    assert [(one["flow"], one["set"], one["key"]) for one in signed] == [("f", "s1", "A")]
    assert [one["first"] for one in back] == [False]


@needs_node
def test_what_a_review_found_is_said_beside_the_link_and_the_press_says_that_it_was_shown():
    seen, sent = page("""
        out.push(text()); await pressed('It only puts it back'); out.push(posted.filter(([name]) => name === 'flow_design').map(([, body]) => body));
    """, designed(found=["r1"], seen=["r1", "s1"]))
    assert "A review found that it changes how a screen looks or works." in seen and "You said it changes" not in seen
    assert [one["seen"] for one in sent] == [["r1", "s1"]]


@needs_node
def test_a_chat_whose_design_waits_for_you_has_the_dot_in_the_list():
    waiting = "out.push(document.querySelector('nav.side').querySelectorAll('a').some((one) => one.className.split(' ').includes('waiting')));"
    assert page(waiting, designed()) == [True]
    assert page(waiting, designed(signed={"name": "The map", "version": 2, "key": "A"})) == [False]


def kept_set(**more):
    """The designs themselves, as `state` hands them over: the viewer draws from these."""
    one = {"id": "s1", "rev": 1, "conversation": "c", "name": "The map", "version": 2, "failed": {},
           "designs": [{"key": "A", "name": "Way A", "line": "What A is.", "file": "a.html"}], **more}
    return f"const was = answers.state; answers.state = () => ({{ ...was(), design_sets: [{json.dumps(one)}] }});\n"


@needs_node
def test_its_opened_to_try_on_the_new_screens():
    over, = page("""
        await pressed('Open it to try'); out.push(document.getElementById('tryview').textContent);
    """, designed(), first=kept_set())
    assert "The map, version 2" in over


@needs_node
def test_one_that_doesnt_open_is_offered_no_sign_off():
    seen, = page("out.push(text());", designed(), first=kept_set(failed={"A": "Nothing came up."}))
    assert "It doesn't open, so it can't be signed off" in seen and "Sign off the design" not in seen


@needs_node
def test_nothing_is_signed_off_while_a_version_is_being_made():
    pane = js("r.pane(f, 1)", f=designed(making=True))
    assert pane["tag"] == "Being made" and [one["does"] for one in pane["acts"]] == ["try"]
    pane = js("r.pane(f, 1)", f=designed(making=True, keys=""))
    assert pane["acts"] == [] and pane["parts"][0]["text"] == "The designer is drawing it."


@needs_node
def test_of_several_designs_each_is_signed_off_by_its_letter():
    pane = js("r.pane(f, 1)", f=designed(keys="AB"))
    assert [(one["words"], one["key"]) for one in pane["acts"] if one["does"] == "sign"] == [("Sign off design A", "A"), ("Sign off design B", "B")]


@needs_node
def test_once_signed_off_nothing_takes_it_back_and_theres_nothing_left_to_press():
    shown = designed(signed={"name": "The map", "version": 2, "key": "A"})
    seen, = page("out.push(text());", shown)
    assert "Front end, with a design" in seen and "It only puts it back" not in seen and "Sign off the design" not in seen


@needs_node
def test_while_a_design_waits_the_box_says_designer_as_drawn():
    assert js("r.box(f)", f=designed()) == {"to": "Designer", "hint": "Say what to change"}
    assert js("r.box(f)", f=designed(wanted=False)) is None


# "Merge it". The words are the signed drawing's.


def parts_of(shown, at):
    return js("r.pane(f, i)", f=shown, i=at)["parts"]


@needs_node
def test_the_choice_is_said_with_a_link_to_the_other_until_the_flow_is_finished():
    for at, step in (("fix", 1), ("review", 2), ("check", 3)):
        for mode, said, words, other in (("prove", "prove it to me", "Merge it instead", "merge"),
                                         ("merge", "merge it", "Prove it to me instead", "prove")):
            shown = {**fixed(at=at), "mode": mode}
            (part,) = [one for one in parts_of(shown, step) if one.get("link", {}).get("does") == "mode"]
            assert part["text"] == f'You chose "{said}".' and part["link"] == {"does": "mode", "words": words, "mode": other}
    landing = fixed(merging=True, merge=None)
    assert not [one for one in parts_of(landing, 3) if (one.get("link") or {}).get("does") == "mode"]
    done = fixed(at="", done=True, merge=None)
    assert not [one for one in parts_of(done, 3) if (one.get("link") or {}).get("does") == "mode"]


@needs_node
def test_the_link_is_the_owners_press():
    sent, = page("""
        await pressed('Merge it instead'); out.push(posted.filter(([name]) => name === 'flow_mode').map(([, body]) => body));
    """, fixed())
    assert [(one["flow"], one["mode"], bool(one["once"])) for one in sent] == [("f", "merge", True)]


@needs_node
def test_why_ae_asks_stands_by_the_button_that_merges():
    seen, = page("out.push(text());", fixed(asked_why='You chose "merge it", but ae asks first. Fix was skipped.'))
    assert "ae asks first. Fix was skipped." in seen and "It works, merge" in seen


def passed_by(**fix):
    shown = fixed(at="", done=True, merge=None, **fix)
    shown["mode"] = "merge"
    shown["steps"][3].update(state="skipped", changed="2026-12-31T12:00:00Z")
    return shown


@needs_node
def test_a_merge_it_fix_says_that_your_check_was_skipped_and_why():
    seen, = page("out.push(text());", passed_by())
    assert seen.count('Your check was skipped: you chose "merge it".') == 1 and "What happened" in seen and "Merged" in seen
    assert "Do it after all" not in seen and "You skipped Your check" not in seen


@needs_node
@pytest.mark.parametrize("shown", [passed_by(), fixed(at="", done=True, merge=None)], ids=["merge it", "proven"])
def test_its_still_wrong_on_a_merged_fix_goes_back_to_step_one(shown):
    sent, = page("""
        await pressed("It's still wrong"); out.push(posted.filter(([name]) => name === 'flow_back').map(([, body]) => body));
    """, shown)
    assert [(one["flow"], one["block"]) for one in sent] == [("f", "investigate")]



FEATURE = [("interview", "Interview", "The lead asks, you answer."), ("design", "Design", "Back and forth."),
           ("buildable", "Can it be built", "A developer looks."), ("plan", "Build plan", "Tickets.")]


def feature(at="interview", face="front", why="You'll see a gift card page.", agreed=("Sent by email",), still_open=("The rest",),
            write_up="People can buy a gift card."):
    shown = flow(at=at, states=("now", "todo", "todo", "todo") if at == "interview" else ("done", "now", "todo", "todo"))
    shown |= {"kind": "feature", "face": face, "face_why": why, "agreed": list(agreed),
              "still_open": None if still_open is None else list(still_open)}
    shown["steps"] = [{**one, "block": block, "title": title, "note": note, "write_up": write_up if block == "interview" else ""}
                      for one, (block, title, note) in zip(shown["steps"], FEATURE)]
    return shown


@needs_node
def test_the_interview_shows_so_far_with_what_is_agreed_still_open_and_the_mark():
    pane = js("r.pane(f, 0)", f=feature())
    assert (pane["title"], pane["tag"], pane["text"]) == ("So far", "The lead adds as you talk", "People can buy a gift card.")
    agreed, unsettled, mark = pane["parts"]
    assert (agreed["head"], agreed["list"], unsettled["head"], unsettled["list"]) == ("Agreed", ["Sent by email"], "Still open", ["The rest"])
    assert mark["head"] == "Front end"
    assert mark["text"] == "You'll see a gift card page. So you sign off a design before anything else happens."
    assert (mark["link"]["does"], mark["link"]["face"], mark["link"]["words"]) == ("face", "back", "Change to back end only")
    assert [(one["does"], one["words"], one["go"]) for one in pane["acts"]] == [("agree", "Start the design", False)]
    assert pane["left"] == "One thing is still open. You can go on anyway."


@needs_node
def test_nothing_open_makes_start_the_main_button_and_back_end_only_starts_the_example():
    done = js("r.pane(f, 0)", f=feature(face="back", why="Nobody sees it.", still_open=()))
    assert done["parts"][1]["none"] == "Nothing." and done["parts"][1]["list"] == []
    assert done["parts"][2]["head"] == "Back end only" and done["parts"][2]["link"]["face"] == "front"
    assert [(one["words"], one["go"]) for one in done["acts"]] == [("Start the example", True)] and not done["left"]


@needs_node
def test_without_a_mark_there_is_no_way_to_start_and_later_the_mark_can_still_be_changed():
    unmarked = js("r.pane(f, 0)", f=feature(face="", why="", agreed=(), still_open=None, write_up=""))
    assert unmarked["acts"] == [] and unmarked["text"] == "Nothing yet. This fills in as you talk."
    later = js("r.pane(f, 0)", f=feature(at="design"))
    assert later["acts"] == [] and later["parts"][2]["link"]["face"] == "back"
    over = feature(at="design") | {"at": ""}
    assert not js("r.pane(f, 0)", f=over)["parts"][2]["link"]


@needs_node
def test_start_the_design_and_changing_the_mark_are_the_owners_presses():
    started, changed = page("""
        await pressed('Start the design'); out.push(posted.filter(([name]) => name === 'flow_agree').map(([, body]) => body));
        await pressed('Change to back end only'); out.push(posted.filter(([name]) => name === 'flow_face').map(([, body]) => body));
    """, feature())
    assert [(one["flow"], bool(one["once"])) for one in started] == [("f", True)]
    assert [(one["flow"], one["face"]) for one in changed] == [("f", "back")]


@needs_node
def test_after_the_interview_the_header_says_which_end_it_is_and_opens_the_interview():
    before, after = page("""
        out.push(Boolean(button('Front end')));
        await pressed('Front end'); out.push(text());
    """, feature(at="design"))
    assert before is True and "So far" in after and "Change to back end only" in after


@needs_node
def test_a_skipped_interview_still_shows_the_mark_and_lets_it_be_changed():
    skipped = feature(at="design")
    skipped["steps"][0]["state"] = "skipped"
    pane = js("r.pane(f, 0)", f=skipped)
    assert pane["tag"] == "Skipped" and pane["parts"][2]["link"]["face"] == "back" and pane["acts"] == []


@needs_node
def test_the_interview_has_the_narrow_column_that_is_drawn_for_it():
    interviewing, later = [page("out.push(chat().querySelector('section.chat').className);", one)[0] for one in (feature(), feature(at="design"))]
    assert "narrow-pane" in interviewing.split() and "narrow-pane" not in later.split()


@needs_node
def test_changing_the_mark_after_the_interview_shows_the_step_it_went_back_to():
    seen, = page("""
        await pressed('Front end'); await pressed('Change to back end only'); out.push(chat().querySelector('section.chat').className);
    """, feature(at="design"))
    assert "narrow-pane" not in seen.split()


STEPS = [("interview", "Interview", "The lead asks, you answer."), ("design", "Design", "You and the designer go back and forth."),
           ("buildable", "Can it be built", "A developer looks."), ("plan", "Build plan", "The developer writes the tickets."),
           ("review", "Plan review", "Someone new reads the plan."), ("build", "Build", "Builders do the tickets."),
           ("check", "Your check", "ae tries it first.")]
EXAMPLE = {"goes_in": "3 paid orders.", "comes_out": "A file at 02:00.", "failure": "It tries again each hour."}
DRAWN = {"id": "s1", "name": "The card page", "version": 1, "keys": [{"key": "A", "name": "Way A", "line": "One page."}]}


def signing(at="design", face="back", example=None, signed=False, turned=False, drawn=None, making=False):
    """A New feature's flow, as `now` hands it over."""
    now = [block for block, _, _ in STEPS].index(at)
    steps = [{"block": block, "title": "Example" if block == "design" and face == "back" else title, "note": note,
              "state": "done" if i < now else "now" if i == now else "todo", "signs": block == "design",
              "changed": "2026-12-31T12:00:00Z", "write_up": "", "reading": None} for i, (block, title, note) in enumerate(STEPS)]
    design = None if face != "front" else {
        "wanted": True, "making": making, "set": drawn, "found": [], "seen": [],
        "signed": {"name": "The card page", "version": 1, "key": "A"} if signed else None}
    return {"flow": "f", "conversation": "c", "project": "p", "kind": "feature", "mode": "prove", "at": at, "face": face,
            "face_why": "Nobody sees it.", "agreed": ["Overnight"], "still_open": [], "turned": turned, "example": example,
            "example_signed": signed and face == "back", "paused": False, "skippable": at != "design", "undo": "", "fix": None,
            "design": design, "steps": steps}


def buttons(pane):
    return [one["words"] for one in pane["acts"]]


@needs_node
def test_the_example_reads_as_drawn_and_waits_for_the_owner():
    pane = js("r.pane(f, 1)", f=signing(example=EXAMPLE))
    assert (pane["title"], pane["tag"], buttons(pane)) == ("Worked example", "Waits for you", ["Sign off the example"])
    assert pane["parts"][0]["terms"] == [["Goes in", "3 paid orders."], ["Comes out", "A file at 02:00."],
                                        ["A failure", "It tries again each hour."]]
    assert "Nothing goes on until you sign it off." in pane["parts"][1]["none"]
    assert page("out.push(Boolean(button('The example')));", signing(example=EXAMPLE), phone=True) == [True]


@needs_node
def test_an_example_missing_one_part_offers_no_sign_off():
    pane = js("r.pane(f, 1)", f=signing(example={"goes_in": "3 paid orders.", "comes_out": "A file."}))
    assert "Sign off the example" not in buttons(pane) and buttons(pane) == ["Write the example"]
    assert any("a failure" in one.get("none", "") for one in pane["parts"])
    none = js("r.pane(f, 1)", f=signing())
    assert buttons(none) == ["Write the example"] and none["tag"] == "Not written yet"


@needs_node
def test_the_press_signs_the_example_that_is_on_the_page():
    seen, sent = page("""
        out.push(text());
        await pressed('Sign off the example'); out.push(posted.filter(([name]) => name === 'flow_sign_example').map(([, body]) => body));
    """, signing(example=EXAMPLE))
    assert "Goes in" in seen and "3 paid orders." in seen and "It can't be skipped." in seen
    assert [{name: one[name] for name in ("flow", *EXAMPLE)} for one in sent] == [{"flow": "f", **EXAMPLE}] and sent[0]["once"]


@needs_node
def test_a_signed_example_is_read_and_not_signed_again():
    pane = js("r.pane(f, 1)", f=signing(at="buildable", example=EXAMPLE, signed=True))
    assert (pane["tag"], buttons(pane)) == ("You signed it off", [])
    again = js("r.pane(f, 1)", f=signing(example=EXAMPLE, signed=True))  # they went back to it
    assert buttons(again) == ["Sign off the example"]


@needs_node
def test_the_screens_of_a_feature_are_signed_off_as_drawn():
    pane = js("r.pane(f, 1)", f=signing(face="front", drawn=DRAWN))
    assert (pane["title"], pane["tag"]) == ("The screens", "Version 1, waits for you")
    assert buttons(pane) == ["Sign off the design", "Open it to try"]
    assert any("Each round is a new version" in one.get("none", "") for one in pane["parts"])
    making = js("r.pane(f, 1)", f=signing(face="front", drawn=DRAWN, making=True))
    assert making["tag"] == "The designer is changing it" and buttons(making) == ["Open it to try"]
    past = js("r.pane(f, 1)", f=signing(at="buildable", face="front", drawn=DRAWN, signed=True))
    assert past["tag"] == "You said it's right" and buttons(past) == ["Open it to try"]


@needs_node
def test_its_chat_waits_for_the_sign_off_and_says_designer():
    waiting = signing(face="front", drawn=DRAWN)
    assert js("r.waitsToSign(f)", f=waiting) and js("r.box(f)", f=waiting)["to"] == "Designer"
    assert js("r.waitsToSign(f)", f=signing(example=EXAMPLE)) is True
    assert not js("r.waitsToSign(f)", f=signing())  # nothing is there to sign
    assert not js("r.waitsToSign(f)", f=signing(at="buildable", example=EXAMPLE, signed=True))


@needs_node
def test_work_that_needed_a_screen_says_so_and_cant_be_made_back_end_again():
    turned = signing(face="front", turned=True, drawn=DRAWN, example=EXAMPLE)
    assert said(js("r.notes(f, 1)", f=turned))[0][0] == "Back at Design. It was marked back end only, and it needs a screen change."
    mark = js("r.pane(f, 0)", f=turned)["parts"][-1]
    assert mark["link"] is None and "can't be made back end only" in mark["text"]
    screen = js("r.pane(f, 1)", f=turned)
    assert screen["title"] == "The screen" and any(one.get("terms") for one in screen["parts"])  # what was signed before stays beside the screen


@needs_node
def test_a_features_plan_review_says_nothing_of_a_bug_fixs_design():
    pane = js("r.pane(f, 4)", f=signing(at="review", face="front", drawn=DRAWN, signed=True))
    assert not pane.get("parts")


QUESTION = {"ask": "Keep picking the day?", "choices": ["Keep picking the day", "Send when bought"], "pick": "Keep picking the day",
            "keeps": "Keep picking the day"}


def checking(state="now", reading=None, to_change="", at="buildable", face="front"):
    """A new feature at Can it be built, or with what was chosen there to change."""
    blocks = (("interview", "Interview"), ("design", "Example" if face == "back" else "Design"), ("buildable", "Can it be built"),
              ("plan", "Build plan"))
    states = ["done", "done", state, "todo"] if at == "buildable" else ["done", "now", "todo", "todo"]
    steps = [{"block": block, "title": title, "note": "A note.", "state": one, "signs": block == "design",
              "changed": "2026-12-31T12:00:00Z", "write_up": "", "reading": reading if block == "buildable" else None}
             for (block, title), one in zip(blocks, states)]
    return {"flow": "f", "conversation": "c", "project": "p", "kind": "feature", "mode": "prove", "at": at, "face": face,
            "face_why": "Why.", "paused": False, "skippable": at == "buildable", "undo": "", "turned": False, "steps": steps,
            "to_change": to_change, "example": {"goes_in": "An order.", "comes_out": "A file.", "failure": "It waits."},
            "example_signed": False, "design": {"wanted": True, "signed": None, "set": None, "making": False}}


def reading(state="done", found=True):
    return {"id": "r", "state": state, "why": "", "found": found, "summary": "It needs a nightly job.", "items": [],
            "question": QUESTION, "sensitive": "no", "changes_screen": "no"}


@needs_node
def test_while_it_is_checked_there_is_nothing_for_the_owner():
    going = checking(reading=reading("going", None))
    pane = js("r.pane(f, 2)", f=going)
    assert (pane["title"], pane["tag"], pane["acts"]) == ("Can it be built", "Being checked", [])
    assert "only hear what would change" in pane["text"]
    assert js("r.atWork(f)", f=going) == "A developer is checking it can be built" and js("r.box(f)", f=going)["to"] == "Developer"


@needs_node
def test_a_change_to_what_was_signed_is_a_question_with_its_pick():
    asked = checking("stuck", reading())
    pane = js("r.pane(f, 2)", f=asked)
    assert (pane["title"], pane["tag"]) == ("Can it be built", "Waits for you")
    assert pane["parts"][0]["head"] == "Keep picking the day?" and "nightly job" in pane["parts"][0]["text"]
    assert [(one["does"], one["words"], one["choice"], one["reading"], one["go"]) for one in pane["acts"]] == [
        ("choose", "Keep picking the day", "Keep picking the day", "r", True),
        ("choose", "Send when bought", "Send when bought", "r", False)]
    assert js("r.box(f)", f=asked) is None  # the words go to the lead, and answer nothing


@needs_node
def test_an_example_thats_to_be_written_again_cant_be_signed():
    held = checking(to_change="Send when bought", at="design", face="back")
    pane = js("r.pane(f, 1)", f=held)
    assert [one["does"] for one in pane["acts"]] == ["say"] and pane["tag"] == "Being written again"
    assert any("Send when bought" in one.get("none", "") for one in pane["parts"])
    assert not js("r.waitsToSign(f)", f=held)


def test_the_choice_is_the_owners_press():
    source = (NEW / "flow.js").read_text(encoding="utf-8")
    assert "act.does === 'choose'" in source and "'flow_choose'" in source


@needs_node
def test_a_phones_tab_is_the_look_until_there_is_a_question():
    assert js("r.pane(f, 2)", f=checking(reading=reading("going", None)))["tab"] == "The look"
    done = checking("done", at="plan")
    assert js("r.pane(f, 2)", f=done)["tab"] == "The look"
    assert js("r.pane(f, 2)", f=checking("stuck", reading()))["tab"] == "The question"


PLAN = {"seen": "m1", "hours": 6, "reviewed": True, "findings": ["Guessing of codes has no ticket."], "asks": [], "tickets": [
    {"number": 1, "title": "Keep gift cards", "text": "", "files": ["shop/store.py"], "after": [], "level": "risky",
     "spike": False, "marks": []},
    {"number": 2, "title": "Sell one", "text": "At checkout.", "files": ["shop/checkout.py"], "after": [1], "level": "everyday",
     "spike": True, "marks": ["costs money"]}]}


def planned(at="review", reading=None, **plan):
    shown = signing(at=at, example=EXAMPLE, signed=True) | {"plan": {**PLAN, **plan} if plan is not None else None}
    for step in shown["steps"]:
        if step["block"] == at:
            step["reading"] = reading
    return shown


@needs_node
def test_a_reviewed_plan_shows_its_tickets_and_what_the_review_changed():
    pane = js("r.pane(f, 4)", f=planned())
    assert (pane["title"], pane["tag"], pane["text"]) == ("Plan review", "Reviewed", "2 tickets, in this order. About 6 hours.")
    assert [one["head"] for one in pane["parts"]] == ["1. Keep gift cards", "2. Sell one", "Changed after the review"]
    assert pane["parts"][1]["text"] == "At checkout.\n\nshop/checkout.py · after 1 · spike · costs money"
    assert buttons(pane) == ["Start building"]


@needs_node
def test_only_a_tickets_own_text_gets_headings_in_a_plan():
    tickets = [PLAN["tickets"][0], PLAN["tickets"][1] | {"text": "## Why\nNow."}]
    heads, = page("out.push(chat().querySelectorAll('h4').map((one) => one.textContent));", planned(tickets=tickets, outcome="## Goal"))
    assert heads == ["Why"]


@needs_node
def test_what_changes_what_was_approved_waits_for_the_owner():
    pane = js("r.pane(f, 4)", f=planned(asks=["“Sell one” costs money."]))
    assert pane["tag"] == "Waits for you" and pane["parts"][0]["list"] == ["“Sell one” costs money."]


@needs_node
def test_while_the_plan_is_written_or_read_the_page_says_so_and_the_box_goes_to_the_lead():
    going = {"id": "r1", "state": "going", "why": "", "found": None}
    writing = signing(at="plan", example=EXAMPLE, signed=True) | {"plan": None}
    writing["steps"][3]["reading"] = going
    assert js("r.pane(f, 3)", f=writing)["tag"] == "Being written"
    assert js("r.atWork(f)", f=writing) == "The developer is writing the build plan"
    assert js("r.box(f)", f=writing) is None
    assert js("r.pane(f, 4)", f=planned(reading=going, reviewed=False, findings=[]))["tag"] == "Being reviewed"
    assert js("r.pane(f, 4)", f=planned(reading=going, reviewed=False, fixing=True))["tag"] == "Being fixed"


@needs_node
def test_a_plan_that_couldnt_be_reviewed_is_tried_again():
    shown = planned(reading={"id": "r2", "state": "failed", "why": "It didn't report.", "found": None}, reviewed=False)
    shown["steps"][4]["state"] = "stuck"
    pane = js("r.pane(f, 4)", f=shown)
    assert (pane["tag"], pane["text"], buttons(pane)) == ("Stuck", "It didn't report.", ["Try again"])


@needs_node
def test_start_building_is_offered_where_building_can_begin_and_again_for_a_plan_made_again():
    skipped = planned(at="build")
    skipped["steps"][4]["state"], skipped["started"] = "skipped", None
    assert buttons(js("r.pane(f, 5)", f=skipped)) == ["Start building"]
    other = planned() | {"started": {"same": False}}
    pane = js("r.pane(f, 4)", f=other)
    assert buttons(pane) == ["Start building"] and "Building has begun" in pane["parts"][-1]["none"]
    assert buttons(js("r.pane(f, 4)", f=planned(reviewed=False))) == []


TICKET = {"number": 1, "title": "Keep gift cards", "ticket": "2", "state": "working", "why": "", "step": 1, "of": 4,
          "name": "Build", "chat": "w", "column": "building"}
BUILT = {"tickets": [TICKET, {**TICKET, "number": 2, "title": "Sell one", "column": "lined", "state": "queued",
                              "why": "It waits until ticket 2 is done.", "chat": None}], "why": "", "failed": False}


@needs_node
def test_build_is_four_columns_with_each_ticket_in_its_own():
    shown = planned(at="build") | {"started": {"same": True}, "build": BUILT}
    pane = js("r.pane(f, 5)", f=shown)
    assert [(one["name"], [each["title"] for each in one["items"]]) for one in pane["columns"]] == [
        ("Lined up", ["Sell one"]), ("Building", ["Keep gift cards"]), ("In review", []), ("Merged", [])]
    lined, building = (pane["columns"][i]["items"][0] for i in (0, 1))
    assert (lined["status"], building["status"], building["along"]) == ("It waits until ticket 2 is done.", "Building", 25)
    assert pane["columns"][3]["none"] == "Nothing yet." and buttons(pane) == []


def tried(marks, at="check", state="done"):
    shown = planned(at="check") | {"started": {"same": True}, "build": None, "check": {"marks": marks} if at else None}
    shown["steps"][6]["reading"] = {"id": "t1", "state": state, "why": "", "found": False,
                                    "items": ["Buy one: a code comes.", "Spend it: the total drops."]}
    return shown


@needs_node
def test_your_check_takes_works_or_not_right_on_each_thing_and_then_its_right():
    pane = js("r.pane(f, 6)", f=tried({}))
    assert (pane["title"], pane["text"], buttons(pane)) == ("Try it", "2 things to try.", ["It's right, finish"])
    assert [(one["text"], one["mark"]) for one in pane["tries"]] == [
        ("Buy one: a code comes.", ""), ("Spend it: the total drops.", "")]
    wrong = js("r.pane(f, 6)", f=tried({"1": "not"}))
    assert buttons(wrong) == ["Make the ticket and build"] and wrong["tries"][1]["mark"] == "not"
    assert buttons(js("r.pane(f, 6)", f=tried({"0": "not", "1": "not"}))) == ["Make 2 tickets and build"]
    going = js("r.pane(f, 6)", f=tried({}, state="going"))
    assert going["tag"] == "Being tried" and buttons(going) == []
    assert js("r.atWork(f)", f=tried({}, state="going")) == "A developer is trying it" and js("r.box(f)", f=tried({})) is None


@needs_node
def test_the_presses_on_the_flow_page_are_sent_as_they_are():
    sent, = page("""
        await pressed('Works'); await pressed('Not right'); await pressed("It's right, finish");
        out.push(posted.filter(([name]) => name.startsWith('flow_')).map(([name, body]) => [name, body.flow, body.item ?? body.reading, body.how ?? '']));
    """, tried({}))
    assert sent == [["flow_tried", "f", "0", "works"], ["flow_tried", "f", "0", "not"], ["flow_right", "f", "t1", ""]]
    sent, = page("""
        await pressed('Make the ticket and build');
        out.push(posted.filter(([name]) => name === 'flow_wrong').map(([, body]) => [body.flow, body.reading]));
    """, tried({"1": "not"}))
    assert sent == [["f", "t1"]]
    sent, = page("""
        await pressed('Start building');
        out.push(posted.filter(([name]) => name.startsWith('flow_')).map(([name, body]) => [name, body.flow, Boolean(body.once), body.seen]));
    """, planned())
    assert sent == [["flow_start", "f", True, "m1"]]


@needs_node
def test_a_started_features_chat_has_no_side_chat_beside_its_steps():
    """Building gives the chat a stream, which would add a second row of tabs that the drawing doesn't have."""
    streamed = """const stated = answers.state;
answers.state = () => { const s = stated(); return { ...s, streams: [{ id: 's', rev: 1, project: 'p', title: 'Gift cards', state: 'going' }],
  conversations: s.conversations.map((one) => ({ ...one, stream: 's' })) }; };
const flowed = answers.now;
answers.now = () => ({ ...flowed(), over: [] });
"""
    shown = planned(at="build") | {"started": {"same": True}, "build": BUILT}
    for phone in (False, True):
        seen, = page("out.push(text());", shown, phone=phone, first=streamed)
        assert "Lined up" in seen or phone
        assert "Side chat" not in seen and "Another chat about this" not in seen


@needs_node
def test_a_plain_chats_plan_that_became_a_feature_leads_to_its_chat():
    answered = """const flowed = answers.now;
answers.now = () => ({ ...flowed(), flows: [] });
answers.conversation = () => ({ entries: [{ id: 'e', conversation: 'c', place: 1, kind: 'question', decision: 'd', by: 'lead', data: {}, state: 'done', made: '2026-12-31T12:00:00Z', text: '' }],
  decisions: [{ id: 'd', rev: 1, project: 'p', conversation: 'c', kind: 'plan', state: 'answered', choices: ['feature'], words: '', question: '',
    about: { outcome: 'Gift cards', tickets: [] }, options: [{ id: 'feature', label: 'Start it as a new feature' }], outcome: { feature: 'c2' } }], earlier: 0, more: false });
"""
    seen, = page("out.push([text(), chat().querySelectorAll('a').map((a) => [a.textContent, a.getAttribute('href')])]);",
                 None, first=answered)
    assert "You chose “Start it as a new feature”: Gift cards" in seen[0]
    assert ["Open it", "#chat/c2"] in seen[1]


@needs_node
def test_what_the_tracker_gets_as_the_outcome_is_shown_with_the_button():
    pane = js("r.pane(f, 4)", f=planned(outcome="The orders go out overnight."))
    assert pane["parts"][0] == {"head": "Outcome", "text": "The orders go out overnight."}


@needs_node
def test_where_building_can_start_what_changes_the_approval_is_shown_also_unreviewed():
    skipped = planned(at="build", reviewed=False, asks=["The outcome would change: it sends them out."])
    skipped["steps"][4]["state"], skipped["started"] = "skipped", None
    pane = js("r.pane(f, 5)", f=skipped)
    assert pane["parts"][0]["list"] == ["The outcome would change: it sends them out."]


@needs_node
def test_a_started_build_whose_plan_now_differs_says_so():
    shown = planned(at="build") | {"started": {"same": False}, "build": BUILT}
    assert "differs" in js("r.pane(f, 5)", f=shown)["parts"][0]["none"]


@needs_node
def test_a_try_that_didnt_report_offers_no_finish():
    shown = tried({}, state="failed")
    shown["steps"][6]["state"] = "stuck"
    assert buttons(js("r.pane(f, 6)", f=shown)) == ["Try again"]


# A walkthrough's screenshots.


def walking(taken=None, state="now", reading="done", why=""):
    steps = [{"block": "walk", "title": "Walk through", "note": "n", "state": state, "signs": False, "write_up": "Two screens.",
              "changed": "2026-12-31T12:00:00Z", "reading": reading and {
                  "id": "r1", "state": reading, "why": why, "found": bool(taken), "summary": "No app with screens."}}]
    return {"flow": "f", "conversation": "c", "project": "p", "kind": "walk", "mode": "prove", "at": "walk", "face": "",
            "paused": False, "skippable": True, "undo": "", "steps": steps, "walk": taken}


def take(state, why="", screens=(("Recipes", "a.png", ""), ("A step", "", "Nothing matches."))):
    return {"id": "s1", "state": state, "why": why, "task": "walk-f",
            "screens": [{"name": name, "picture": picture, "why": each} for name, picture, each in screens]}


def pane(flow):
    shown = js("r.pane(f, 0)", f=flow)
    return shown["title"], shown["text"], [(one["does"], one["words"]) for one in shown["acts"]], shown.get("pictures")


@needs_node
def test_a_walkthrough_says_that_its_screens_are_being_chosen_and_then_pictured():
    assert pane(walking(reading="going"))[1] == "The developer is choosing which screens to picture."
    assert pane(walking(take("going")))[1] == "Taking pictures of 2 screens."
    assert js("r.atWork(f)", f=walking(reading="going")) == "The developer is choosing the screens"


@needs_node
def test_the_pictures_show_with_take_again_and_a_failure_with_try_again():
    title, text, acts, pictures = pane(walking(take("done")))
    assert (title, text, acts) == ("Screenshots", "Two screens.", [("retake", "Take again"), ("walked", "Choose")])
    assert [one["name"] for one in pictures["screens"]] == ["Recipes", "A step"]
    nothing = take("done", screens=(("Recipes", "", "Nothing matches."),))
    assert pane(walking(nothing))[2] == [("retake", "Try again")]
    title, text, acts, pictures = pane(walking(take("failed", "The app didn't start.")))
    assert (text, acts, pictures) == ("No pictures. The app didn't start.", [("retake", "Try again")], None)


@needs_node
def test_a_walkthrough_whose_screens_couldnt_be_named_says_why_and_offers_to_try_again():
    title, text, acts, _ = pane(walking(state="stuck"))
    assert (text, acts) == ("No app with screens.", [("retry", "Try again")])


@needs_node
def test_the_box_is_to_the_lead_once_there_are_pictures():
    assert js("r.box(f)", f=walking(take("done"))) is None


# Your check's practice copy.

COPY = {"state": "up", "url": "http://127.0.0.1:5001/cart", "commit": "0123456789ab", "why": "", "how": ""}


@needs_node
def test_your_check_says_where_to_open_the_practice_copy_and_what_your_browser_doesnt_hold():
    pane = js("r.pane(f, 3)", f=fixed() | {"copy": COPY})
    assert pane["copy"]["open"] == {"url": COPY["url"], "words": "Open the practice copy"}
    for words in ("0123456789ab", "changes nothing real", "your own browser", "could send that data",
                  "cookies that other apps on 127.0.0.1"):
        assert words in pane["copy"]["text"]
    assert pane["title"] == "Try it" and buttons(pane) == ["It works, merge", "Still wrong"]  # as before
    assert "copy" not in js("r.pane(f, 2)", f=fixed() | {"copy": COPY})  # another step that's looked at
    assert "copy" not in js("r.pane(f, 3)", f=fixed(at="") | {"copy": COPY})
    assert "copy" not in js("r.pane(f, 3)", f=fixed() | {"copy": None})
    feature = js("r.pane(f, 6)", f=tried({}, state="going") | {"copy": COPY})  # while a developer still tries it
    assert feature["copy"]["open"]["url"] == COPY["url"]


@needs_node
def test_the_practice_copy_opens_apart_from_aes_page():
    link, = page("""
        const a = chat().querySelectorAll('a').find((one) => one.textContent === 'Open the practice copy');
        out.push([a.getAttribute('href'), a.getAttribute('target'), a.getAttribute('rel')]);
    """, fixed() | {"copy": COPY})
    assert link == [COPY["url"], "_blank", "noopener noreferrer"]


@needs_node
def test_where_no_practice_copy_could_start_your_check_says_why_and_how_and_tries_again_on_the_press():
    failed = {**COPY, "state": "failed", "url": "", "why": "The app didn't start.", "how": "To try it yourself, run it."}
    seen, sent = page("""
        out.push(text()); await pressed('Try again');
        out.push(posted.filter(([name]) => name === 'flow_copy_again').map(([, body]) => body));
    """, fixed() | {"copy": failed})
    assert "No practice copy" in seen and "The app didn't start." in seen and "To try it yourself, run it." in seen
    assert sent == [{"flow": "f"}]
    starting = js("r.pane(f, 3)", f=fixed() | {"copy": {**COPY, "state": "starting", "url": ""}})["copy"]
    assert "starting" in starting["text"] and not starting.get("open") and not starting.get("acts")
