"""The setup screen: how it looks, and what each key does."""


import pytest
from standins import LimitedTerminal, LimitedTool, StandInTerminal, StandInTool

from ae import screen
from ae.checks import Laptop, Look, Program
from ae.settings import Choice, Settings, ToolSettings
from ae.setup import suggest

pytestmark = pytest.mark.old

UP, DOWN, ENTER = "\x1b[A", "\x1b[B", "\r"
GIT = Program("git", True, "2.50.0")
GH = Program("gh", True, "2.90.0")
NO_GH = Program("gh", False, "not installed")


def tool(name, usable=True, kind=StandInTool, label="", **about):
    module = kind()
    module.name, module.label = name, label or name.title()
    usual = {"says": "ready" if usable else "not installed"}
    return Look(module, usable, **{**usual, "help": "" if usable else "Get it.", **about})


def terminal(name="window", usable=True, kind=StandInTerminal, says="found", **about):
    module = kind()
    module.name, module.label = name, name.title()
    return Look(module, usable, says, **about)


def laptop(tools=None, terminals=None, git=GIT, gh=GH):
    tools = (tool("first", usable=False), tool("second"), tool("third")) if tools is None else tools
    terminals = (terminal(),) if terminals is None else terminals
    return Laptop("Windows", tools, terminals, git, gh)


def shown(here):
    return ["".join(text for _, text in line) for line in here.body()[0]]


def go_to(here, kind, name=""):
    while here.rows()[here.at] != screen.Row(kind, name):
        here.move(1)


@pytest.fixture
def here():
    return screen.Screen(laptop(), suggest(Settings(), laptop()))


def test_it_shows_what_is_there_and_what_is_chosen(here):
    text = "\n".join(shown(here))

    assert "Windows" in text
    assert "● Second           ready" in text
    assert "○ Third" in text
    assert "First            not installed" in text and "i: how to install" in text
    assert "○ First" not in text
    assert "Defaults (Second)" in text
    assert "Risky work       auto · high" in text
    assert "Permissions      ask me" in text
    assert "✓ git   ✓ gh" in text
    assert "without it" not in text


def test_it_starts_on_the_chosen_tool(here):
    assert here.rows()[here.at] == screen.Row("tool", "second")


def test_without_gh_it_says_what_changes():
    here = screen.Screen(laptop(gh=NO_GH), suggest(Settings(), laptop()))
    text = "\n".join(shown(here))

    assert "✗ gh (without it: tickets in files; you open PRs)" in text


def test_the_longest_lines_fit_in_80_columns_on_windows():
    long = "found · version unknown · not signed in"
    crowded = laptop(
        (tool("a", says=long, label="Claude Code"), tool("b", usable=False, label="Copilot CLI")),
        (
            terminal("windows terminal", says="found · some steps by hand"),
            terminal("another one", says="found · adds the ae extension"),
            terminal("cmux", False, says="not available on Windows", help="No."),
        ),
        Program("git", False, "found, but it doesn't run"),
        NO_GH,
    )
    here = screen.Screen(crowded, suggest(Settings(), crowded))

    assert max(map(len, shown(here))) <= 79
    assert len(here.keys()) <= 79


def test_all_of_the_design_fits_in_24_lines():
    here = screen.Screen(laptop(terminals=(terminal("a"), terminal("b"), terminal("c")), gh=NO_GH), Settings())
    here.enter()  # does nothing on one that isn't installed
    go_to(here, "tool", "second")
    here.enter()

    assert len(shown(here)) + 2 <= 24


def test_choosing_a_tool_shows_its_own_defaults(here):
    go_to(here, "tool", "third")
    here.enter()

    assert here.settings.tool == "third"
    assert here.rows()[here.at] == screen.Row("tool", "third")
    assert "Defaults (Third)" in "\n".join(shown(here))


def test_what_was_chosen_for_a_tool_comes_back_with_it(here):
    go_to(here, "permissions")
    here.enter()
    here.move(1)
    here.enter()
    for name in ("third", "second"):
        go_to(here, "tool", name)
        here.enter()

    assert here.settings.for_tool("second").permissions == "auto"
    assert here.settings.for_tool("third").permissions == "ask"


@pytest.mark.parametrize("key", ["enter", "how_to_install"])
def test_one_that_is_not_installed_explains_and_is_not_chosen(here, key):
    go_to(here, "tool", "first")
    getattr(here, key)()

    assert here.hint()[0][1].strip() == "Get it."
    assert here.settings.tool == "second"


def test_model_then_effort(here):
    go_to(here, "work", "everyday")
    here.enter()
    assert "which model?" in shown(here)[0]
    here.move(1)
    here.enter()
    assert "how much effort?" in shown(here)[0]
    here.move(1)
    here.enter()

    assert here.settings.for_tool("second").everyday == Choice("small", "high")
    assert "Everyday work    small · high" in "\n".join(shown(here))


def test_going_back_half_way_changes_nothing(here):
    before = here.settings
    go_to(here, "work", "risky")
    here.enter()
    here.move(1)
    here.enter()
    here.back()

    assert here.settings == before
    assert here.picker is None


def test_a_model_put_in_by_hand_is_offered_and_kept():
    chosen = Settings(tool="second", tools={"second": ToolSettings(everyday=Choice("mine", "odd"))})
    here = screen.Screen(laptop(), chosen)
    go_to(here, "work", "everyday")
    here.enter()
    here.enter()
    here.enter()

    assert here.settings.for_tool("second").everyday == Choice("mine", "odd")


def test_a_tool_without_auto_permissions_says_what_to_do():
    here = screen.Screen(laptop((tool("plain", kind=LimitedTool),)), Settings(tool="plain"))
    go_to(here, "permissions")
    here.enter()

    assert here.picker is None
    assert "Choose 'ask me'" in here.hint()[0][1]


def test_what_there_is_no_room_for_is_in_the_hint():
    adds = "Adds status hooks and the ae skill, and asks first."
    here = screen.Screen(laptop((tool("a", notes=(adds,)),)), Settings(tool="a"))

    assert here.hint() == [("", f" {adds}")]


def test_it_can_start_on_the_terminal():
    here = screen.Screen(laptop(), suggest(Settings(), laptop()), "Blocked.", "terminal")

    assert here.rows()[here.at] == screen.Row("terminal", "window")
    assert "Blocked." in here.hint()[0][1]


def test_a_terminal_that_leaves_steps_by_hand_says_so_on_one_line():
    here = screen.Screen(laptop(terminals=(terminal(kind=LimitedTerminal),)), Settings())
    go_to(here, "terminal", "window")

    assert "by hand" in here.hint()[0][1] and len(here.hint()[0][1]) <= 80


def type_in(here, row, text):
    go_to(here, row)
    here.enter()
    here.typed.text = text
    here.enter()


@pytest.mark.parametrize("text", ["", "projects", "./here", "~nobody-by-that-name/x"])
def test_a_folder_that_would_not_work_is_refused(here, text):
    type_in(here, "projects_folder", text)

    assert here.message and here.editing
    assert here.settings.projects_folder == "~/Projects"


def test_a_file_is_not_a_folder(here, tmp_path):
    (tmp_path / "file").write_text("x", encoding="utf-8")
    type_in(here, "projects_folder", str(tmp_path / "file"))

    assert "file" in here.message


def test_a_folder_is_taken_as_windows_copies_it(here, tmp_path):
    type_in(here, "projects_folder", f'"{tmp_path}"')

    assert here.settings.projects_folder == str(tmp_path)
    assert here.editing is None
    assert "there yet" not in here.hint()[0][1]


def test_a_folder_that_is_not_there_is_allowed_and_said(here):
    type_in(here, "projects_folder", "~/Later")

    assert here.settings.projects_folder == "~/Later"
    assert "isn't there yet" in here.hint()[0][1]


def test_a_folder_the_laptop_keeps_ae_out_of_is_said(here, monkeypatch):
    def refuse(*_, **__):
        raise PermissionError("no")

    monkeypatch.setattr("pathlib.Path.exists", refuse)
    monkeypatch.setattr("pathlib.Path.is_dir", refuse)
    go_to(here, "projects_folder")
    assert "doesn't let ae open" in here.hint()[0][1]
    type_in(here, "projects_folder", "~/Locked")

    assert "doesn't let ae open" in here.message
    assert here.settings.projects_folder == "~/Projects"


@pytest.mark.parametrize("text", ["", "0", "-1", "two", "1.5", "²", "٣"])
def test_agents_at_once_is_a_whole_number(here, text):
    type_in(here, "agents_at_once", text)

    assert here.editing and here.settings.agents_at_once == 3


def test_with_nothing_supported_the_rest_can_still_be_set():
    here = screen.Screen(laptop((), ()), Settings())
    text = "\n".join(shown(here))

    assert text.count("none that this version of ae supports yet") == 2
    assert here.rows()[here.at] == screen.Row("projects_folder")
    type_in(here, "agents_at_once", "5")
    assert here.settings.agents_at_once == 5


def test_the_last_lines_come_into_view(here):
    here.move(-here.at)
    assert here.body()[1] == 0
    here.move(-1)
    assert here.body()[1] == len(shown(here)) - 1


# In a terminal


def press(owner_types, *keys):
    owner_types(*keys)
    return screen.ask(laptop(), suggest(Settings(), laptop()))


def test_keys_move_choose_and_save(owner_types):
    settings = press(owner_types, DOWN, ENTER, DOWN, UP, "s")

    assert settings.tool == "third"


@pytest.mark.parametrize("quit", ["q", "Q", "\x03"])
def test_quitting_gives_nothing_back(owner_types, quit):
    assert press(owner_types, DOWN, ENTER, quit) is None


def test_letters_are_text_while_typing(owner_types):
    clear = "\x15"
    # From the second tool: the third, the terminal, three kinds of work, permissions, folder.
    settings = press(owner_types, DOWN * 7, ENTER, clear, "~/squid", ENTER, "s")

    assert settings.projects_folder == "~/squid"


def test_a_list_takes_the_same_keys(owner_types):
    settings = press(owner_types, DOWN * 6, ENTER, DOWN, "sq", ENTER, "s")

    assert settings.for_tool("second").permissions == "auto"
