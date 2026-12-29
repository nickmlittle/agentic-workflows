"""What a lead may read outside its project once the owner opened a folder, as far as names go."""

import pytest

from ae.rules import decisions, reading


@pytest.mark.parametrize("command, places", [
    ("cat /ours/papers/costs.md", ("/ours/papers/costs.md",)),
    ("cat -n /ours/papers/a.md /ours/papers/b.md", ("/ours/papers/a.md", "/ours/papers/b.md")),
    ("head -n 20 /ours/papers/a.md", ("/ours/papers/a.md",)), ("tail -5 /ours/papers/a.md", ("/ours/papers/a.md",)),
    ("wc -lw /ours/papers/a.md", ("/ours/papers/a.md",)), ("ls -la /ours/papers", ("/ours/papers",)), ("ls -R /ours/papers", ("/ours/papers",)),
])
def test_one_plain_command_that_shows_what_it_names(command, places):
    assert reading.places(command) == places


@pytest.mark.parametrize("command", [
    "", "cat", "ls", "ls -la", "cat papers/a.md", "cat ../papers/a.md", "cat ~/papers/a.md", "cat /ours/papers/../keys",
    "cat /ours/papers/a.md; rm x", "cat /ours/papers/a.md && rm x", "cat /ours/papers/a.md\nrm x", "cat /ours/papers/a.md | sh",
    "cat /ours/papers/a.md > /ours/x", "cat /ours/papers/a.md & rm x", "cat /ours/papers/$(rm x)", "cat /ours/papers/`rm x`",
    "cat $HOME/a", "cat /ours/papers/*", "cat /ours/papers/a?", "cat /ours/papers/{a,b}", "cat /ours/papers/[a]", "cat '/ours/papers/a'",
    'cat "/ours/papers/a"', "cat /ours/papers/a\\ b", "cat </ours/papers/a", "cat /ours/papers/a #x", "cat =ls", "cat //pc/papers/a",
    "ls -L /ours/papers", "ls -RL /ours/papers", "ls -RH /ours/papers", "tail -f /ours/papers/a", "head /ours/papers/a -n papers",
    "head -n /ours/papers/a", "cat -- /ours/papers/a", "cat - /ours/papers/a", "cat --help /ours/papers/a", "grep -r x /ours/papers",
    "grep x /ours/papers/a", "find /ours/papers", "sort -o /x /ours/papers/a", "git -C /ours/papers log", "/tmp/cat /ours/papers/a",
    "X=1 cat /ours/papers/a", "sudo cat /ours/papers/a", "cat\t/ours/papers/a", "cat /ours/papers/a\u00a0/x", "CAT /ours/papers/a",
    "cat C:/papers/a", "sed -n 1p /ours/papers/a", "less /ours/papers/a", "head -n ٣ /ours/papers/a",
])
def test_whatever_is_not_surely_that_asks(command):
    assert reading.places(command) == ()


@pytest.mark.parametrize("where, places", [
    ("/ours/papers", ("/ours/papers",)), ("/ours/papers/**/*.md", ("/ours/papers/",)), ("/ours/papers/*.{md,txt}", ("/ours/papers/",)),
    ("C:/papers/*.md", ("C:/papers/",)),
    ("", ()), ("papers", ()), ("../papers", ()), ("~/papers", ()), ("/ours/papers/../keys", ()), ("/ours/papers/*/../../keys/*", ()),
    ("/ours/papers/*{/x,/../../keys}", ()), ("//pc/papers", ()), ("\\\\pc\\papers", ()), ("/ours/papers\\..\\keys", ()), ("/ours/pap\ners", ()),
])
def test_where_a_search_has_to_be_allowed(where, places):
    assert reading.searched(where) == places


@pytest.mark.parametrize("name", [".env", ".ENV", ".env.local", ".envrc", ".ssh", "Secrets", ".aws", "server.pem", "KEY.P12", "prod.env", "credentials.json", ".env.example", "secrets.py", ".git", ".GIT"])
def test_a_secret_is_shut_wherever_it_is(name):
    assert reading.kind([name]) == reading.kind(["a", name]) == reading.kind([name, "a.md"]) == reading.SHUT


def test_other_names_are_not():
    assert reading.kind(["letters", "harbour.md"]) == reading.kind([]) == reading.kind(["keys.md", "environment"]) == reading.YES


HOLDS, APART = [("/", "disk", "ours"), ("/", "disk", "ours", "shop")], [("/", "disk", "ours", ".ssh"), ("/", "disk", "ours", "Library", "Safari")]


@pytest.mark.parametrize("folder, may", [
    ("/disk/ours/papers", True), ("/disk/ours/shop-beds", True), ("/disk/ours/Library/Notes", True),
    ("/", False), ("/disk", False), ("/disk/ours", False), ("/DISK/Ours", False), ("/disk/ours/shop", False), ("/disk/ours/.ssh", False),
    ("/disk/ours/.SSH/old", False), ("/disk/ours/Library", False), ("/disk/ours/library/safari/x", False), ("/disk/ours/papers/secrets", False),
    ("/disk/ours/work/.env", False), ("/disk/ours/shop-x/.git", False), ("/disk/ours/a\nb", False),
])
def test_which_folder_can_be_opened(folder, may):
    parts = ("/", *filter(None, folder.split("/")))
    assert reading.may_open(parts, HOLDS, APART) is may
    assert not reading.may_open(("\\\\pc\\share\\", "papers"), HOLDS, APART)


def test_only_the_owners_lasting_yes_opens_one_until_it_is_taken_back():
    def made(id, choice, kind=decisions.PERMISSION, state="answered", **about):
        return {"id": id, "kind": kind, "state": state, "choices": [choice], "about": about}

    yes = made("1", decisions.OPENS, opens="/ours/papers")
    others = [made("2", "yes", opens="/ours/a"), made("3", "no", opens="/ours/b"), made("4", "always", opens="/ours/c"),
              made("5", decisions.OPENS), made("6", decisions.OPENS, kind=decisions.QUESTION, opens="/ours/d"),
              made("7", decisions.OPENS, state="open", opens="/ours/e"), made("8", decisions.OPENS, state="withdrawn", opens="/ours/f")]
    assert decisions.opened([yes, *others]) == {"/ours/papers": yes}
    back = made("9", decisions.OFF, kind=decisions.READS, ends=["1"], folder="/ours/papers")
    assert decisions.opened([yes, *others, back]) == {}
    again = made("10", decisions.OPENS, opens="/ours/papers")
    assert decisions.opened([yes, back, again]) == {"/ours/papers": again}
    assert decisions.standing_yeses([yes, *others]) == []


@pytest.mark.parametrize("place, alike", [
    ("C:/papers/a", True), (r"C:\papers\a", True), ("c:/", True), ("C:/PROGRA~1/a", True), ("docs/a", True), (r"..\papers", True), (".", True),
    ("/c/papers", False), ("/cygdrive/c/papers", False), ("/tmp", False), ("//server/papers", False), (r"\papers", False), (r"\\server\papers", False),
    ("C:papers", False), ("C:", False), ("C://papers", False), ("~/papers", False), ("~", False), ("docs/a:b", False), ("C:/papers/a:b", False),
    ("C:/papers/[a].md", False),
])
def test_what_both_shells_on_windows_read_as_ae_does(place, alike):
    assert reading.is_alike_on_windows(place) is alike
