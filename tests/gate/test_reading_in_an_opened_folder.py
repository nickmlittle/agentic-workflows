"""A project's lead reads in a folder outside it that the owner opened, and nowhere else. With real folders and links."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

from ae import sessions, settings
from ae.errors import AeError
from ae.rules import decisions, reading, secrets
from ae.service import opened
from ae.sessions import PERMISSION, READ, RUN, SEARCH, Asks

from test_service_leads import Bench

POSIX = pytest.mark.skipif(sys.platform == "win32", reason="a command always asks on Windows")


@pytest.fixture
def ours(tmp_path):
    """A folder of papers beside a project, with what must not be read around it."""
    place = tmp_path.resolve() / "ours"
    for folder in ("shop", "papers/letters", "papers/secrets", "papers/.git", "keys", "papers-old"):
        (place / folder).mkdir(parents=True)
    for file in ("papers/costs.md", "papers/letters/harbour.md", "papers/.env", "papers/letters/.env.local", "papers/secrets/a.md",
                 "papers/.git/config", "keys/a.md", "papers-old/a.md", "shop/till.py"):
        (place / file).write_text("30", encoding="utf-8")
    links = {"to-keys": "../keys", "to-key": "../keys/a.md", "to-env": ".env", "to-costs": "costs.md", ".envrc": "costs.md", "up": "..",
             "nowhere": "gone"}
    for name, to in links.items():
        (place / "papers" / name).symlink_to(to)
    (place / "into").symlink_to("papers")
    return place


def how(ours, what, text, where="", **more):
    asks = Asks("1", PERMISSION, what, text.replace("OURS", str(ours)), where=where.replace("OURS", str(ours)), **more)
    return opened.may_read(asks, [str(ours / "papers")])


@pytest.mark.parametrize("file, real", [
    ("OURS/papers/costs.md", "papers/costs.md"), ("OURS/papers/letters/harbour.md", "papers/letters/harbour.md"),
    ("OURS/papers/to-costs", "papers/costs.md"), ("OURS/into/costs.md", "papers/costs.md"),
])
def test_it_reads_what_is_in_there_and_gets_the_real_place(ours, file, real):
    """So a link that's changed after ae looked isn't followed any more."""
    assert how(ours, READ, file) == (reading.YES, str(ours / real), "")


@pytest.mark.parametrize("file", [
    "OURS/keys/a.md", "OURS/papers-old/a.md", "OURS/papers/to-key", "OURS/papers/to-keys/a.md", "OURS/papers/up/keys/a.md",
    "OURS/papers/../keys/a.md", "OURS/papers/nowhere", "OURS/papers/gone", "OURS/papers", "OURS/papers/letters", "costs.md",
    "../papers/costs.md", "~/papers/costs.md", "", "OURS/papers/costs.md\0", "OURS/papers/costs.md\n",
])
def test_all_else_is_for_the_owner(ours, file):
    assert how(ours, READ, file).how == reading.ASK
    if file:
        assert how(ours, RUN, f"cat {file}").how == reading.ASK


@pytest.mark.parametrize("file", ["papers/.env", "papers/letters/.env.local", "papers/secrets/a.md", "papers/to-env", "papers/.envrc", "into/.env", "papers/.git/config"])
def test_a_secret_stays_shut_by_either_name(ours, file):
    assert how(ours, READ, f"OURS/{file}").how == reading.SHUT
    if sys.platform != "win32":
        assert how(ours, RUN, f"cat OURS/papers/costs.md OURS/{file}").how == reading.SHUT


@pytest.mark.parametrize("name", ["server.pem", "shop.key", "credentials.json", "prod.env", "id_ed25519", ".npmrc", "Server.PEM", "secrets.py"])
def test_every_usual_kind_is_shut_as_a_file_and_as_a_folder(ours, name):
    """The one list of all of ae. Outside the project git can't tell which of them hold nothing."""
    (ours / "papers/letters" / name).write_text("30", encoding="utf-8")
    assert how(ours, READ, f"OURS/papers/letters/{name}") == (reading.SHUT, "", name)
    (ours / "papers" / name).mkdir()
    (ours / "papers" / name / "a.md").write_text("30", encoding="utf-8")
    assert how(ours, READ, f"OURS/papers/{name}/a.md") == (reading.SHUT, "", name)
    assert opened.has_secrets(str(ours / "papers/letters"))
    if sys.platform != "win32":
        assert how(ours, RUN, f"cat OURS/papers/letters/{name}").how == reading.SHUT


def test_another_spelling_never_gets_a_secret_through(ours):
    """On a Mac and Windows it's the same file. ae then goes by what the disk calls it, or asks."""
    for file in ("papers/.ENV", "papers/Secrets/a.md", "PAPERS/.env", "papers/.\u017fecrets/a.md",
                 # On Windows these are `.env` and what's in `secrets` too.
                 "papers/.env.", "papers/.env ", "papers/.env::$DATA", "papers/secrets./a.md", "papers/secrets::$INDEX_ALLOCATION/a.md",
                 "papers/SECRET~1/a.md", "papers/ENV~1", "papers\\.env", "papers\\secrets\\a.md"):
        assert how(ours, READ, f"OURS/{file}").how != reading.YES, file


def test_another_spelling_of_what_is_no_secret_is_asked_about_or_read_by_its_real_name(ours):
    """Windows says what a file is really called, whatever it was asked by. A Mac doesn't."""
    real = (reading.YES, str(ours / "papers/costs.md"), "")
    assert how(ours, READ, "OURS/papers/COSTS.md") == (real if sys.platform == "win32" else (reading.ASK, "", ""))


@POSIX
def test_one_plain_command(ours):
    assert how(ours, RUN, "cat OURS/papers/costs.md OURS/papers/letters/harbour.md") == (reading.YES, "", "")
    assert how(ours, RUN, "ls -la OURS/papers/letters").how == reading.YES
    for command in ("cat OURS/papers/costs.md OURS/keys/a.md", "cat OURS/papers/letters", "ls OURS/papers/to-keys", "ls OURS/keys",
                    "cat OURS/papers/costs.md; cat OURS/papers/costs.md", "rm OURS/papers/costs.md", "grep -r 3 OURS/papers"):
        assert how(ours, RUN, command).how == reading.ASK, command
    for more in ({"usual": False}, {"where": "OURS/papers"}):  # typed into a program, or run in another folder
        assert how(ours, RUN, "cat OURS/papers/costs.md", **more).how == reading.ASK


@POSIX
def test_what_goes_through_shows_nothing_from_elsewhere_in_a_real_shell(ours):
    """With every link in there, and every option that ae knows."""
    (ours / "keys/only-here").write_text("ELSEWHERE", encoding="utf-8")
    places = [str(one) for one in (ours / "papers", *sorted((ours / "papers").rglob("*")))]
    tried = 0
    for program, options in {"ls": ("", "-R", "-laR", "-1AFRSadhlprt"), "cat": ("", "-bns"), "head": ("-n 3", "-c3", "-q"), "wc": ("-clmw",)}.items():
        for command in (f"{program} {option} {place}" for option in options for place in places):
            if how(ours, RUN, command).how == reading.YES:
                done = subprocess.run(["/bin/sh", "-c", command], capture_output=True, text=True, timeout=10, check=False)
                assert "ELSEWHERE" not in done.stdout and "only-here" not in done.stdout, command
                tried += 1
    assert tried > 20


@POSIX
def test_what_is_no_ordinary_file_is_never_waited_for(ours):
    os.mkfifo(ours / "papers/pipe")
    assert how(ours, READ, "OURS/papers/pipe").how == how(ours, RUN, "cat OURS/papers/pipe").how == reading.ASK


def test_a_search(ours):
    assert how(ours, SEARCH, "3", "OURS/papers") == (reading.YES, str(ours / "papers"), "")
    assert how(ours, SEARCH, "3", "OURS/into") == (reading.YES, str(ours / "papers"), "")
    assert how(ours, SEARCH, "*.md", "OURS/papers/letters/*.md") == (reading.YES, "", "")
    for where in ("", "OURS", "OURS/keys", "OURS/papers/to-keys", "OURS/papers/up", "OURS/papers/to-keys/*.md", "OURS/papers/*/../../keys",
                  "OURS/papers/{letters,../keys}/*", "OURS/papers-old", "OURS/pap*"):
        assert how(ours, SEARCH, "3", where).how == reading.ASK, where
    if sys.platform != "win32":
        (ours / "papers/a*").symlink_to("../keys")
        assert how(ours, SEARCH, "3", "OURS/papers/a*").how == reading.ASK


@POSIX
@pytest.mark.parametrize("known", [True, False])
def test_in_a_worktree_only_what_gets_the_real_place_goes_through(ours, known):
    """A builder can write there, and swap a link after ae looked. A command would then follow it."""
    built = ours / "shop-beds"
    (built / "src").mkdir(parents=True)
    (built / "src/till.py").write_text("30", encoding="utf-8")
    (built / "to-papers").symlink_to("../papers")
    if not known:
        (built / ".git").write_text("gitdir: ../shop/.git/worktrees/shop-beds", encoding="utf-8")
    worktrees = [str(built)] if known else []

    def may(what, text, where="", folder=built):
        return opened.may_read(Asks("1", PERMISSION, what, text, where=where), [str(folder)], worktrees)

    assert may(READ, f"{built}/src/till.py") == (reading.YES, f"{built}/src/till.py", "")
    assert may(SEARCH, "30", f"{built}/src") == (reading.YES, f"{built}/src", "")
    for command in (f"cat {built}/src/till.py", f"ls {built}", f"ls {built}/src"):
        assert may(RUN, command).how == reading.ASK, command
    assert may(SEARCH, "*.py", f"{built}/src/*.py").how == reading.ASK  # there it only gets the pattern
    # Through a link in a worktree to a folder that's open, and to one that holds the worktree.
    assert may(RUN, f"cat {built}/to-papers/costs.md", folder=ours / "papers").how == reading.ASK
    assert may(READ, f"{built}/to-papers/costs.md", folder=ours / "papers").place == f"{ours}/papers/costs.md"
    assert may(RUN, f"cat {built}/src/till.py", folder=ours).how == reading.ASK
    assert may(RUN, f"cat {ours}/papers/costs.md", folder=ours / "papers").how == reading.YES


def test_a_repository_that_is_no_worktree_is_like_any_other_folder(ours):
    """Such as private papers kept in git. No builder writes there."""
    assert (ours / "papers/.git").is_dir()
    if sys.platform != "win32":
        assert how(ours, RUN, "cat OURS/papers/costs.md").how == reading.YES


def test_nothing_else_an_agent_can_ask_goes_through(ours):
    for what in (sessions.EDIT, sessions.WEB, sessions.HELPER, sessions.OTHER):
        assert how(ours, what, "OURS/papers/costs.md", "OURS/papers").how == reading.ASK
    assert opened.may_read(Asks("1", sessions.CHOICE, READ, str(ours / "papers/costs.md")), [str(ours / "papers")]).how == reading.ASK
    assert opened.may_read(Asks("1", PERMISSION, READ, str(ours / "papers/costs.md")), []).how == reading.ASK


def test_which_folders_are_offered(ours):
    shop, home = [ours / "shop"], Path.home()
    for made in (".ssh/old", "Library/Safari", "papers", ".config/gh"):
        (home / made).mkdir(parents=True, exist_ok=True)
    settings.config_dir().mkdir(parents=True, exist_ok=True)
    assert opened.may_open(str(ours / "papers"), shop) and opened.may_open(str(home.resolve() / "papers"), shop)
    for no in (ours, ours / "shop", ours / "into", ours / "papers/secrets", ours / "papers/.git", ours / "gone", ours / "papers/costs.md", home,
               home / ".ssh", home / ".ssh/old", home / "Library", home / ".config", settings.config_dir(), Path("/"), Path("papers")):
        assert not opened.may_open(str(no), shop), no


# With a lead. A folder that was opened when ae still asked for that stays open.


@pytest.fixture
def bench(tmp_path, home):
    one = Bench(tmp_path / "ae.db")
    yield one
    one.close()


@pytest.fixture
def lead(bench, ours):
    """One that's there, after the owner said something."""
    chat = bench.project("Shop", [ours / "shop"])
    bench.say(chat, "What does it cost?")
    bench.answer(bench.question("trust"), ["yes"])
    bench.hears(chat, "What does it cost?")
    bench.idle()
    return chat


def open_ones(bench):
    return [one for one in bench.store.state()["decisions"] if one["state"] == "open"]


def lets(bench, *asked, **more):
    """Whether ae lets it. The owner is never asked."""
    session, before = bench.tool.last, len(bench.tool.last.answered)
    session.asks(*asked, **more)
    bench.until(lambda: len(session.answered) > before, "the answer")
    assert not open_ones(bench)
    return session.answered[-1][1]


def asked_back_then(bench, chat, folder):
    """The question that ae asked when a lead wanted to read there. The lead asks nothing of the kind any more."""
    asks = Asks("old", PERMISSION, READ, str(folder / "costs.md"))
    bench.store.record(bench.leads._leads[chat]._row, {**asks.as_data(), "opens": str(folder)})
    return bench.question("permission")


def opens(bench, chat, folder):
    """The owner said yes to that folder for good. ae is started again, so the lead's next opening has it."""
    bench.store.answer(asked_back_then(bench, chat, folder)["id"], [decisions.OPENS])
    bench.restart()
    bench.say(chat, "Go on")
    bench.hears(chat, "Go on")
    bench.idle()
    assert str(folder) in bench.tool.last.start.instructions


def test_both_the_project_and_the_opened_folder_keep_their_secrets(bench, lead, ours):
    (ours / "shop/.env").write_text("30", encoding="utf-8")
    opens(bench, lead, ours / "papers")
    bench.restart()
    bench.say(lead, "And now?")
    bench.until(lambda: bench.tool.last.start.limits.shut_in and bench.tool.last.got, "the next opening")
    start = bench.tool.last.start
    assert start.limits.secrets_in == (ours / "shop",) and start.limits.shut_in == (ours / "papers",)
    assert "\n- .env\n" in start.instructions and f"\n- {ours / 'papers'}\n" in start.instructions


def test_a_secret_there_is_refused_and_it_says_why(bench, lead, ours):
    opens(bench, lead, ours / "papers")
    assert not lets(bench, str(ours / "papers/.env"), READ)
    assert bench.tool.last.answered[-1] == (str(ours / "papers/.env"), False, f"{reading.KEPT_SHUT}: .env")
    assert lets(bench, str(ours / "papers/costs.md"), READ)


@POSIX
@pytest.mark.parametrize("command, yes", [
    ("grep -r 30 OURS/papers", False), ("grep -r 30 ../papers", False), ("cat ../papers/*", False), ("cat OURS/papers/.e*", False),
    ("cd ../papers && grep -r 30 .", False), ("cd ../papers/clean && grep -r 30 ..", False), ("cd ../papers/clean && cat ../.env", False),
    ("cat ../papers/clean/a.md ../papers/*", False), ("grep -r 30 '../papers'", False), ("find ../papers -name '*.md'", True), ("wc -l ../papers/*.md", True),
    ("ls -R ../papers; ls", True), ("cat ../papers/c*; ls", True), ("cat '../papers/.env'", False), ("cat ../papers/.git/config; ls", False),
    ("cat ../into/.env", False), ("cat ../papers/costs.md; ls", True), ("ls ..", True), ("python x.py ../papers", False), ("rm -r ../papers", False),
])
def test_without_a_sandbox_a_command_never_goes_over_secrets_there(bench, lead, ours, command, yes):
    """As after a yes nothing would hold it back."""
    (ours / "papers/clean").mkdir()
    (ours / "papers/clean/a.md").write_text("30", encoding="utf-8")
    bench.leads._leads[lead]._holds = False  # as on Windows
    assert lets(bench, command.replace("OURS", str(ours))) is yes


def test_words_said_just_after_a_folder_was_closed_wait_for_the_next_opening(bench, lead, ours, monkeypatch):
    """The lead looked at what's open, and the owner closed it before it got the words."""
    opens(bench, lead, ours / "papers")
    its, project = bench.leads._leads[lead], bench.store.project_of(lead)["id"]
    news, many = its._news, len(bench.tool.opened)

    def closes():
        bench.store.close_folder(project, str(ours / "papers"))
        return news()

    monkeypatch.setattr(its, "_news", closes)
    bench.say(lead, "Three")
    bench.until(lambda: any("Three" in one for session in bench.tool.opened for one in session.got), "Three")
    assert len(bench.tool.opened) == many + 1 and bench.tool.last.start.limits.shut_in == ()
    assert "Three" in bench.tool.last.got[-1] and "No folder outside the project is open" in bench.tool.last.got[-1]


def test_the_lead_is_told_in_the_conversation_what_is_open_now(bench, lead, ours):
    opens(bench, lead, ours / "papers")  # with its first words since
    assert "[from ae]" in bench.tool.last.got[-1] and str(ours / "papers") in bench.tool.last.got[-1]
    bench.tool.answer = lambda session, text: session.says("Fine")
    bench.say(lead, "Two")
    bench.until(lambda: any("Two" in one for one in bench.tool.last.got[-1:]), "Two")
    assert bench.tool.last.got[-1] == "Two"
    bench.idle()
    bench.store.close_folder(bench.store.project_of(lead)["id"], str(ours / "papers"))
    bench.say(lead, "Three")
    bench.until(lambda: any("Three" in one for one in bench.tool.last.got[-1:]), "Three")
    assert "No folder outside the project is open" in bench.tool.last.got[-1] and bench.tool.last.start.limits.shut_in == ()


def test_what_the_tool_itself_refused_there_says_why(bench, lead, ours):
    opens(bench, lead, ours / "papers")

    def answer(session, text):
        session.does(f"cat {ours}/papers/.env", "Permission to use Bash with command cat x has been denied.")
        session.does("git push", "Permission to use Bash with command git push has been denied.")
        session.does("cat .env", "No such file")
        session.says("I can't")

    bench.tool.answer = answer
    bench.say(lead, "And the key?")
    bench.hears(lead, "I can't")
    said = [one["data"].get("output") for one in bench.entries(lead) if one["kind"] == "activity"]
    assert said == [f"{reading.KEPT_SHUT}: .env", "Permission to use Bash with command git push has been denied.", "No such file"]


def test_only_what_is_in_an_open_folder_counts_as_kept_shut_by_ae(bench, lead, ours):
    """The owner's own rules can shut the project's `.env`, and a command can print what ae says."""
    opens(bench, lead, ours / "papers")
    denied = "Permission to use Read has been denied."

    def answer(session, text):
        for command, said in ((f"cat {ours}/shop/.env", denied), ("cat .env", denied), ("cat ../papers/.env", denied),
                              ("cd ../papers/letters && cat ../.env", "cat from '../.env' was blocked by a deny rule."),
                              ("sh try.sh", f"{reading.KEPT_SHUT}: nothing at all")):
            session.does(command, said)
        session.says("I can't")

    bench.tool.answer = answer
    bench.say(lead, "And the key?")
    bench.hears(lead, "I can't")
    assert [one["data"].get("kept") for one in bench.entries(lead) if one["kind"] == "activity"] == [None, None, ".env", ".env", None]


def test_a_search_is_refused_until_the_tool_itself_keeps_secrets_shut(bench, lead, ours):
    """It's told that only when it's opened, which ae does once the turn is over."""
    bench.tool.answer = lambda session, text: None  # it stays in its turn
    bench.say(lead, "Look for 30")
    bench.until(lambda: bench.tool.last.got and "Look for 30" in bench.tool.last.got[-1], "the words")
    session = bench.tool.last
    bench.answer(asked_back_then(bench, lead, ours / "papers"), [decisions.OPENS])
    assert session.start.limits.shut_in == () and not lets(bench, "30", SEARCH, where=str(ours / "papers"))
    assert "stay shut to you" in session.answered[-1][2]
    bench.tool.answer = lambda session, text: session.says("Fine")  # so that any turn after this one ends
    session.says("30")
    bench.until(lambda: not bench.leads._leads[lead]._busy, "the end of the turn")
    bench.say(lead, "And now?")  # by then at the latest it's opened again
    bench.until(lambda: bench.tool.last is not session and bench.tool.last.got, "the next opening")
    limits = bench.tool.last.start.limits
    assert limits.shut_in == (ours / "papers",)
    assert (limits.shut_files, limits.shut_folders) == (secrets.NAMES, (*secrets.NAMES, *secrets.FOLDERS, ".git"))


def test_it_is_for_this_project_only(bench, lead, ours):
    opens(bench, lead, ours / "papers")
    (ours / "other").mkdir()
    other = bench.project("Orchard", [ours / "other"])
    bench.say(other, "What does it cost?")
    bench.answer(bench.question("trust"), ["yes"])
    bench.hears(other, "What does it cost?")
    assert bench.tool.last.start.limits.shut_in == ()


def test_a_folder_by_another_name_of_the_disk_is_the_same_one(ours, monkeypatch):
    """A Mac has the home folder at `/System/Volumes/Data/Users` too, and that's no link."""
    home, shop = ours / "home", [ours / "shop"]
    for folder in ("home/.ssh/old", "home/notes", "other"):
        (ours / folder).mkdir(parents=True)
    monkeypatch.setattr(Path, "home", lambda: home)
    assert opened.may_open(str(home / "notes"), shop) and opened.may_open(str(ours / "other"), shop)
    really = opened._on_disk
    for same in (home, home / ".ssh", home / ".ssh/old", ours, ours / "shop"):
        monkeypatch.setattr(opened, "_on_disk", lambda path, same=same: really(same if path == ours / "other" else path))
        assert not opened.may_open(str(ours / "other"), shop), same


@pytest.mark.skipif(sys.platform != "darwin", reason="only a Mac has it")
def test_the_second_name_of_a_macs_disk_is_never_offered(ours):
    for folder in ("/System/Volumes/Data", f"/System/Volumes/Data{ours}/papers"):
        assert not opened.may_open(folder, [ours / "shop"])


@POSIX
def test_a_folder_with_a_backslash_is_not_offered(ours):
    """No rule of Claude Code can name it, so a search there would find the secrets too."""
    (ours / "a\\b/c").mkdir(parents=True)
    assert not opened.may_open(str(ours / "a\\b"), []) and not opened.may_open(str(ours / "a\\b/c"), [])


def test_a_folder_with_too_much_in_it_to_be_sure(ours, monkeypatch):
    assert opened.has_secrets(str(ours / "papers")) and not opened.has_secrets(str(ours / "keys"))
    monkeypatch.setattr(opened, "MOST", 0)
    assert opened.has_secrets(str(ours / "keys")) and opened.has_secrets(str(ours / "gone"))
