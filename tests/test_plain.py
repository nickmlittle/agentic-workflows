"""Text from an agent can't do anything to the panel but be read."""

import pytest

from ae.plain import column, cut, plain, width, wrap


@pytest.mark.parametrize(
    ("given", "shown"),
    [
        ("Merge\nit?\tNow\r", "Merge it? Now"),
        ("\x1b[2J\x1b[1;1Hae needs your password", "ae needs your password"),
        ("\x1b[31mred\x1b[0m", "red"),
        ("\x9b2Jgone", "gone"),
        ("\x1b]0;title\x07after", "after"),
        ("\x1b]8;;https://example.com\x1b\\link\x1b]8;;\x1b\\", "link"),
        ("\x1b]0;never ends", ""),
        ("\x1bPq data\x1b\\after", "after"),
        ("\x1bcreset", "reset"),
        ("a\x00b\x08c\x7fd\x85e", "abcd e"),
        ("safe\u202eexe.txt", "safeexe.txt"),
        ("zero\u200bwidth", "zerowidth"),
        ("half \ud800 of one", "half  of one"),
        ("é 修理 ok", "é 修理 ok"),
    ],
)
def test_plain(given, shown):
    assert plain(given) == shown


def test_cut_and_column_go_by_what_is_seen():
    assert cut("harbor-shop", 11) == "harbor-shop"
    assert cut("harbor-shop", 8) == "harbo..."
    assert cut("修理修理", 7) == "修理..."
    assert cut("abcd", 2) == "ab"
    assert column("修理", 6) == "修理  "
    assert column("harbor-shop", 6) == "ha... "


def test_wrap_keeps_every_word_and_fits():
    text = "What has been pushed can't be taken back " + "x" * 30
    lines = wrap(text, 12)
    assert all(width(line) <= 12 for line in lines)
    assert "".join("".join(lines).split()) == "".join(text.split())
    assert wrap("", 12) == [""]
