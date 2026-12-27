"""Reading what's half-typed, from screens as cmux 2.0 gave them with Claude Code in it."""

import pytest

from ae.terminals.input_box import half_typed

pytestmark = pytest.mark.old

KEYS = "\x1b]4;0;rgb:28/2c/34\x1b\\\x1b[?1049h\x1b[?2004h\x1b[3g\x1b[9G\x1bH\r"
RULE = f"\x1b[0m\x1b[38;2;136;136;136m{'─' * 80}\x1b[0m"
NAMED = f"\x1b[0m\x1b[38;2;136;136;136m{'─' * 68} shop-lead ─\x1b[0m"
MARK = "❯\xa0"
FOOTER = "\x1b[2C\x1b[0m\x1b[38;2;168;168;168m⏸ manual mode on\x1b[0m\x1b[>4;2m\x1b[21;3H\x1b(B"


def screen(*inside, above=("⏺ Done.", ""), top=RULE, bottom=RULE, footer=FOOTER):
    return KEYS + "\r\n".join([*above, top, *inside, bottom, footer])


@pytest.mark.parametrize(
    "inside",
    [
        MARK,
        "❯",
        f"\x1b[0m\x1b[38;2;168;168;168m{MARK}\x1b[0m",  # while it's busy
        f'{MARK}\x1b[0m\x1b[2mTry "fix typecheck errors"\x1b[0m',
        f"{MARK}\x1b[0m\x1b[2mPress\x1b[1Cup\x1b[1Cto\x1b[1Cedit\x1b[1Cqueued\x1b[1Cmessages\x1b[0m",
        f"{MARK}\x1b[2;38;2;1;2;3mAdd a test\x1b[22m",
        "> ",
    ],
    ids=["nothing", "no space", "busy", "suggestion", "queued", "dim in a colour", "another mark"],
)
def test_nothing_is_typed(inside):
    assert half_typed(screen(inside)) == ""
    assert half_typed(screen(inside, top=NAMED)) == ""


@pytest.mark.parametrize(
    ("inside", "typed"),
    [
        (f"{MARK}half\x1b[1Cty", "half ty"),
        (f"{MARK}[Pasted\x1b[1Ctext\x1b[1C#2\x1b[1C+301\x1b[1Clines]", "[Pasted text #2 +301 lines]"),
        (f"{MARK}/mod\x1b[2mel\x1b[0m", "/mod"),
        (f"{MARK}❯", "❯"),
        (f"{MARK}>", ">"),
        # A colour with a 2 in it isn't dim.
        (f"{MARK}\x1b[38;2;2;2;2mred\x1b[0m", "red"),
        (f"{MARK}\x1b[38;5;2mgreen\x1b[0m", "green"),
        (f"{MARK}\x1b[48;2;2;2;2;1mback\x1b[0m", "back"),
        (f"{MARK}\x1b[2mgrey\x1b[22m not", "not"),
    ],
)
def test_what_is_typed_is_found(inside, typed):
    assert half_typed(screen(inside)) == typed


def test_more_than_one_line_is_found_also_when_the_first_is_empty():
    assert half_typed(screen(f"{MARK}one", "  two")) == "one two"
    assert half_typed(screen(MARK, "  two")) == "two"


def test_a_dim_row_above_does_not_hide_what_is_typed():
    above = ("\x1b[2mold", "", "still dim\x1b[0m")

    assert half_typed(screen(f"{MARK}mine", above=above)) == "mine"


@pytest.mark.parametrize(
    "shown",
    [
        # A question about a permission
        screen(" Bash command", "", " Do you want to proceed?", f" {MARK}1. Yes", "   2. No",
               top=RULE, bottom=NAMED),
        # Whether to trust a folder
        KEYS + "\r\n".join([RULE, " Trust this folder?", "", " ❯ No, exit", "   Yes, I trust this folder"]),
        # A command for the shell
        screen("\x1b[0m\x1b[38;2;253;93;177m!\xa0\x1b[0mls"),
        # Everything that was said, with ctrl+o
        KEYS + "\r\n".join(["⏺ Done.", "", RULE, "  Showing detailed transcript · ctrl+o to toggle"]),
        # A list of earlier prompts, with ctrl+r
        KEYS + "\r\n".join([f"  │ ❯ old {' ' * 60}│", f"  ╰{'─' * 74}╯", "  ⌕ Filter history…"]),
        KEYS + "$ ",
        KEYS,
        "",
    ],
    ids=["permission", "trust", "shell", "transcript", "history", "a shell", "blank", "no answer"],
)
def test_there_is_nothing_to_type_in(shown):
    assert half_typed(shown) is None


def test_an_empty_box_that_takes_no_paste_is_not_typed_in():
    """Each new line in a message would be an Enter."""
    assert half_typed(screen(MARK).replace("\x1b[?2004h", "")) is None


def test_two_rules_with_nothing_between_them():
    assert half_typed(screen()) is None


def test_a_box_that_was_said_earlier_does_not_count():
    """An agent may show one, such as in a file about terminals."""
    above = (RULE, MARK, RULE, "", "Which do you want?")

    assert half_typed(screen(f"{MARK}mine", above=above)) == "mine"
    assert half_typed(screen(" ❯ 1. Yes\r\n   2. No", above=above)) == "1. Yes 2. No"
