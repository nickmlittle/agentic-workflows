"""The "Is it right?" page: the finished thing beside what was signed off.

An agent fills in the block at the top of the template. The page has to stay honest
whatever is in there, so this runs its real script.
"""

import json
import os
import re
import shutil
import subprocess

import pytest

from ae import skill

NODE = shutil.which("node")
PAGE = (skill.SOURCE / "right.html").read_text(encoding="utf-8")
# Just enough of a browser: the page puts its HTML in `main` in one go.
RUN = """
const { scripts, work } = JSON.parse(require("fs").readFileSync(0, "utf8"));
const main = { innerHTML: "", querySelectorAll: () => [] };
global.window = global;
global.addEventListener = () => {};
global.document = { title: "", querySelector: () => main };
const run = (text) => { try { (0, eval)(text); } catch (error) { console.error(String(error)); } };
if (work === null) run(scripts[0]); else global.work = work;
run(scripts[1]);
console.log(JSON.stringify({ html: main.innerHTML, title: document.title }));
"""

pytestmark = pytest.mark.skipif(
    NODE is None and not os.environ.get("CI"), reason="These need Node.js"
)


def shown(work=None, top=None):
    """The page's HTML with `work` filled in, or with the text of its top block."""
    scripts = re.findall(r"<script>(.*?)</script>", PAGE, re.S)
    assert len(scripts) == 2
    if top is not None:
        scripts[0] = top
    done = subprocess.run(
        [NODE, "-e", RUN],
        input=json.dumps({"scripts": scripts, "work": work}),
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    return json.loads(done.stdout)["html"]


def example(says, mark="", **more):
    return {"says": says, "mark": mark, **more}


def headline(html):
    return re.search(r'<p class="count">(.*?)</p>', html, re.S).group(1)


def test_it_counts_the_marks_itself_with_what_is_wrong_first():
    html = shown(
        {
            "examples": [
                example("The total is on top", "same"),
                example("A half refund shows both amounts", "different", note="Shows one"),
                example("Undo works for a minute", "missing"),
                example("It fits a phone", "same"),
            ]
        }
    )

    assert headline(html) == "Of 4 examples: 1 missing, 1 different, 2 same."
    assert "Shows one" in html


@pytest.mark.parametrize("mark", ["", None, "ok", "constructor", "Same, I think"])
def test_anything_but_the_three_marks_is_not_checked(mark):
    assert headline(shown({"examples": [example("The total is on top", mark)]})) == "Of 1 example: 1 not checked."


def test_a_mark_may_be_in_capitals():
    assert headline(shown({"examples": [example("The total is on top", " Missing")]})) == "Of 1 example: 1 missing."


def test_other_differences_are_in_the_headline_too():
    html = shown({"examples": [example("It fits", "same")], "others": ["The button is grey"]})

    assert headline(html) == "Of 1 example: 1 same. 1 other difference."
    assert "The button is grey" in html


def test_both_pictures_are_shown_with_their_state_and_size():
    html = shown(
        {
            "pictures": [
                {"state": "empty", "size": "390 wide", "signedOff": "a.png", "finished": "b.png"}
            ]
        }
    )

    assert 'src="a.png"' in html and 'src="b.png"' in html
    assert "empty" in html and "390 wide" in html


def test_a_picture_that_was_not_taken_says_so_and_the_rest_is_there():
    html = shown(
        {
            "examples": [example("The total is on top", "same")],
            "pictures": [{"state": "empty", "signedOff": "a.png"}],
            "noPictures": "There's no browser here.",
        }
    )

    assert "No picture" in html
    assert "There&#39;s no browser here." in html
    assert headline(html) == "Of 1 example: 1 same."


def test_it_never_claims_that_everything_was_checked():
    assert "Nobody has said" in shown({"examples": [example("It fits", "same")]})
    assert "On a real phone" in shown({"unchecked": ["On a real phone"]})


def test_text_from_an_agent_cannot_become_part_of_the_page():
    bad = '"><img src=x onerror=alert(1)>'
    html = shown(
        {
            "title": bad,
            "version": bad,
            "page": bad,
            "finished": bad,
            "open": [bad],
            "examples": [example(bad, "same", how=bad, note=bad)],
            "others": [bad],
            "pictures": [{"state": bad, "size": bad, "signedOff": bad, "finished": bad}],
            "noPictures": bad,
            "unchecked": [bad],
        }
    )

    assert "<img src=x" not in html


def test_the_links_open_the_version_and_the_running_app():
    html = shown({"page": "../14-refund/v3.html", "open": ["npm start", "http://localhost:3000/a"]})

    assert 'href="../14-refund/v3.html"' in html
    assert 'href="http://localhost:3000/a"' in html
    assert "npm start" in html


def test_a_slip_in_the_top_block_says_so_instead_of_an_empty_page():
    assert "can&#39;t be read" in shown(top='window.work = { title: "half a')


def test_the_template_as_it_ships_claims_nothing():
    html = shown()

    assert "not checked" in headline(html)
    assert not re.search(r"\d (same|different|missing)", headline(html))


def test_it_needs_no_server_or_internet():
    assert not re.search(r'(src|href)="?(https?:)?//|fetch\(|import |@import|type="module"', PAGE)


def test_one_line_where_a_list_belongs_is_shown_all_the_same():
    html = shown({"open": "npm start", "unchecked": "A real phone", "others": "The button is grey"})

    assert "npm start" in html and "A real phone" in html and "The button is grey" in html


def test_an_example_given_as_a_line_keeps_its_words():
    html = shown({"examples": ["It fits a phone"], "others": [{"says": "The button is grey"}]})

    assert headline(html) == "Of 1 example: 1 not checked. 1 other difference."
    assert "It fits a phone" in html and "The button is grey" in html


def test_what_it_cannot_make_a_page_of_says_so():
    assert "can&#39;t be read" in shown(top='window.work = { get title() { throw Error("half a") } }')


def test_the_version_is_a_link_only_to_a_page_beside_it():
    html = shown({"version": "v3", "page": "javascript:alert(1)"})

    assert "v3" in html and "href" not in html


def test_what_was_not_checked_comes_before_the_pictures():
    html = shown({"unchecked": ["A real phone"], "pictures": [{"state": "empty"}]})

    assert html.index("A real phone") < html.index("Side by side")
