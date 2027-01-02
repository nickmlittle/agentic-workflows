"""ae's sidebar, and on a phone its bar and +, on the design system's parts (ticket 418)."""

import pytest
from test_page_new_health import shows
from test_page_rules import NODE

pytestmark = pytest.mark.skipif(not NODE, reason="needs Node")

HERE = """
const bar = () => document.querySelector('nav.tabbar');
const links = (box) => box.querySelectorAll('a').map((one) => [one.textContent, one.getAttribute('href')]);
"""


def test_the_foot_of_the_sidebar_has_decided_and_health_above_settings():
    got, = shows(HERE + "out.push(links(side().querySelector('div.side-foot')));", at="#now")
    assert got == [["Decided without you", "#decided"], ["Health", "#health"], ["Settings", "#settings"]]


def test_a_phones_bar_has_now_chats_backlog_more_and_the_plus():
    places, more, plus = shows(HERE + """
        out.push(bar().querySelectorAll('a').slice(0, 3).map((one) => one.textContent), links(bar().querySelector('ul.menu')),
            document.querySelector('a.fab').getAttribute('href'));
    """, at="#now", phone=True)
    assert places == ["Now", "Chats", "Backlog"]
    assert [one for one in more if one[1] != "#plan/p"] == [["Decided without you", "#decided"], ["Health", "#health"], ["Settings", "#settings"]]
    assert plus == "#new"


@pytest.mark.parametrize("phone", [False, True])
def test_health_in_the_sidebar_or_more_shows_every_project_and_a_row_shuts_back_to_it(phone):
    got = shows(HERE + """
        await goes('#health'); out.push(main().textContent.includes('This project'), main().textContent.includes('harbor-shop'));
        await tap(main(), 'Where the time goes'); out.push(location.hash);
        main().querySelector('.pane .head .back').onclick({}); await settle(); out.push(location.hash);
    """, at="#now", phone=phone)
    assert got == [False, True, "#health/p/time", "#health"]
