"""A walkthrough's chat: the pins on its pictures, the picks, and the sign-offs (run in Node where that's installed)."""

from test_page_flow import js, page
from test_page_now import needs_node

STEPS = [("walk", "Walk through"), ("pick", "Your pick"), ("tickets", "Tickets")]
EXAMPLE = {"goes_in": "Three minutes are left.", "comes_out": "It still rings.", "failure": "The app is shut."}


def walk(at="walk", pins=(), picks=(), **more):
    now = [name for name, _ in STEPS].index(at)
    steps = [{"block": block, "title": title, "note": "n", "signs": block == "tickets", "write_up": "", "reading": None,
              "state": "done" if i < now else "now" if i == now else "todo", "changed": "2026-12-31T12:00:00Z"}
             for i, (block, title) in enumerate(STEPS)]
    taken = {"id": "s1", "state": "done", "why": "", "task": "walk-f", "screens": [{"name": "A step", "picture": "step.png", "why": ""}]}
    return {"flow": "f", "conversation": "c", "project": "p", "kind": "walk", "mode": "prove", "at": at, "face": "",
            "paused": False, "skippable": False, "undo": "", "steps": steps, "walk": taken if at == "walk" else None,
            "spots": {"pins": list(pins), "picks": list(picks), "tickets": "Keep it running\nOn the screen “A step”."}, **more}


def pin(id="a", x=700, y=660, state="done", why=""):
    return {"id": id, "screen": "A step", "x": x, "y": y, "state": state, "why": why}


def pick(id="k", face="back", picked=False, ticket="", signed=False, drawn=None, **more):
    return {"id": id, "pin": "a", "text": "Keep it running", "face": face, "screen": "A step", "ticket": ticket, "example": EXAMPLE,
            "picked": picked, "signed": signed, "drawn": drawn, "drawing": False, "design": "", "work": "", "building": False, **more}


def pane(flow, see=None):
    return js("r.pane(f, i)", f=flow, i=[name for name, _ in STEPS].index(see or flow["at"]))


def acts(flow, see=None):
    return [(one["does"], one["words"]) for one in pane(flow, see)["acts"]]


PICTURED = "answers.picture = () => ({ url: 'data:image/png;base64,AA==' });\n"  # before the page asks for it
OPEN = """await settle();
const tapper = () => chat().querySelectorAll('button').find((one) => one.className === 'tapper');
const marks = () => chat().querySelectorAll('button').filter((one) => one.className === 'pin');
const tap = async (width, height) => { tapper().onclick({ detail: 1, clientX: 20 + width * 0.7, clientY: 10 + height * 0.66,
  currentTarget: { getBoundingClientRect: () => ({ left: 20, top: 10, width, height }) } }); await settle(); };
"""


@needs_node
def test_a_pin_keeps_its_place_at_any_width():
    """Right when, in the ticket's words: it's kept as a share of the picture, and drawn as one."""
    sent, placed = page(OPEN + """
        await tap(280, 606); await tap(120, 260);
        out.push(posted.filter(([name]) => name === 'flow_pin').map(([, body]) => [body.shoot, body.screen, body.x, body.y]));
        out.push(marks().map((one) => [one.textContent, one.style.left, one.style.top]));
    """, walk(pins=[pin()]), first=PICTURED)
    assert sent == [["s1", 0, 700, 660], ["s1", 0, 700, 660]]
    assert placed == [["1", "70%", "66%"]]


@needs_node
def test_what_is_said_while_a_pin_is_open_is_about_that_spot_and_otherwise_to_the_lead():
    hints, sent = page(OPEN + """
        const box = () => chat().querySelector('textarea');
        const say = async (words) => { box().value = words; box().hears_input(); await settle();
          chat().querySelectorAll('button').find((one) => one.className === 'send').onclick(); await settle(); };
        const hints = [box().getAttribute('placeholder') ?? box().placeholder];
        marks()[0].onclick(); await settle(); hints.push(box().placeholder); await say('Too small.');
        marks()[0].onclick(); await settle(); await say('Show me the list too.');
        out.push(hints); out.push(posted.filter(([name]) => name === 'flow_pin_say' || name === 'say').map(([name, body]) => [name, body.pin, body.text]));
    """, walk(pins=[pin()]), first=PICTURED)
    assert hints[1] == "What's wrong with it?" and hints[0] != hints[1]
    assert sent == [["flow_pin_say", "a", "Too small."], ["say", None, "Show me the list too."]]


@needs_node
def test_the_suggestions_stand_under_the_picture_and_choose_counts_the_picks():
    flow = walk(pins=[pin(), pin("b", state="reading")], picks=[pick(), pick("m", picked=True)])
    (screen,) = pane(flow)["pictures"]["screens"]
    assert [(one["n"], one["x"]) for one in screen["pins"]] == [(1, 700), (2, 700)] and screen["marked"] == 2
    assert [(one.get("text"), [each["words"] for each in one.get("acts", [])]) for one in screen["parts"] if one.get("text")] == [
        ("Keep it running", ["Pick"]), ("Keep it running", ["Picked"])]
    assert acts(flow) == [("retake", "Take again"), ("walked", "Choose, 1 picked")]
    assert js("r.atWork(f)", f=flow) == "The designer and developer are looking at that spot"


@needs_node
def test_your_pick_has_each_end_and_makes_the_tickets_that_it_shows():
    flow = walk("pick", picks=[pick(picked=True), pick("m", face="front")])
    seen = pane(flow)
    assert (seen["title"], seen["tag"]) == ("Your pick", "1 picked")
    assert [(one["link"]["words"], one["acts"][0]["words"]) for one in seen["parts"] if one.get("link")] == [
        ("Change to front end", "Picked"), ("Change to back end only", "Left out")]
    assert seen["parts"][-1]["pre"] == flow["spots"]["tickets"]
    (made,) = seen["acts"]
    assert (made["does"], made["words"], made["yes"], made["shown"]) == ("tickets", "Make 1 ticket", True, flow["spots"]["tickets"])
    assert acts(walk("pick", picks=[pick()])) == [("walk_back", "Back to the walkthrough")]


@needs_node
def test_tickets_offers_each_picks_own_sign_off_and_nothing_else_builds():
    drawn = {"id": "d1", "name": "Bigger button", "version": 1, "keys": [{"key": "A", "name": "Way A", "line": "Bigger."}]}
    flow = walk("tickets", picks=[pick(picked=True, ticket="1"), pick("m", face="front", picked=True, ticket="2")])
    back, front = pane(flow)["parts"][:2]
    assert [each["words"] for each in back["acts"]] == ["Sign off the example"] and back["terms"]
    assert not front.get("acts") and acts(flow) == [("draw", "Start on the design"), ("untickets", "Undo"), ("walk_back", "Keep walking through")]
    flow["spots"]["picks"][1].update(design="Bigger button", drawn=drawn)
    front = pane(flow)["parts"][1]
    assert [(each["does"], each["words"]) for each in front["acts"]] == [("pick_sign", "Sign off the design"), ("try", "Open it to try")]
    assert js("r.waitsToSign(f)", f=flow)
    for one in flow["spots"]["picks"]:
        one["signed"] = True
    assert not any(part.get("acts") for part in pane(flow)["parts"]) and not js("r.waitsToSign(f)", f=flow)


@needs_node
def test_a_sign_off_is_a_press_that_says_what_was_shown():
    sent, = page("""
        await pressed('Sign off the example');
        out.push(posted.filter(([name]) => name === 'flow_pick_sign_example').map(([, body]) => body));
    """, walk("tickets", picks=[pick(picked=True, ticket="1")]))
    assert [{name: one[name] for name in ("flow", "pick", *EXAMPLE)} for one in sent] == [{"flow": "f", "pick": "k", **EXAMPLE}]


@needs_node
def test_the_owner_is_told_that_a_tap_sends_the_picture_before_they_tap():
    seen, = page(OPEN + "out.push(text());", walk(), first=PICTURED)
    assert "A tap sends this picture, with what's on it, to the designer and developer" in seen
