"""A project's lead reads in a folder outside it that the owner opened, and nowhere else. With real folders and links."""

import os
import re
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


def test_a_lead_asks_about_a_command_in_a_worktree_that_ae_gave_out(bench, lead, ours, monkeypatch):
    opens(bench)
    command = f"cat {ours}/papers/costs.md"
    if sys.platform != "win32":
        assert goes_through(bench, command)
    monkeypatch.setattr(bench.store, "tasks", lambda project=None: [{"worktree": str(ours / "papers")}, {"worktree": ""}])
    assert not goes_through(bench, command) and goes_through(bench, str(ours / "papers/costs.md"), READ)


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


# With a lead


@pytest.fixture
def bench(tmp_path, home):
    one = Bench(tmp_path / "ae.db")
    yield one
    one.close()


@pytest.fixture
def lead(bench, ours):
    """Asked to look at one paper, and the owner is asked."""
    chat = bench.project("Shop", [ours / "shop"])
    bench.tool.answer = lambda session, text: session.asks(str(ours / "papers/costs.md"), READ)
    bench.say(chat, "What does it cost?")
    bench.answer(bench.question("trust"), ["yes"])
    return chat


def goes_through(bench, *asked, **more):
    """Whether ae answered by itself. If not, the owner's answer is still to come."""
    session, before = bench.tool.last, len(bench.tool.last.answered)
    session.asks(*asked, **more)
    bench.until(lambda: len(session.answered) > before or open_ones(bench), "an answer or a question")
    if len(session.answered) > before:
        return True
    bench.answer(open_ones(bench)[0], ["no"])
    return False


def open_ones(bench):
    return [one for one in bench.store.state()["decisions"] if one["state"] == "open"]


def opens(bench):
    bench.answer(bench.question("permission"), [decisions.OPENS])
    bench.until(lambda: bench.tool.last.answered, "the yes")


def test_the_lasting_yes_is_the_second_and_names_the_folder(bench, lead, ours):
    one = bench.question("permission")
    assert [option["id"] for option in one["options"]] == ["yes", "opens", "no"] and one["pick"] == []
    assert one["about"]["opens"] == str(ours / "papers") and str(ours) not in one["options"][1]["label"]
    with pytest.raises(AeError):
        bench.store.answer(one["id"], None, "Yes, and always from now on")  # words leave ae to guess


def test_yes_this_once_opens_nothing(bench, lead, ours):
    bench.answer(bench.question("permission"), ["yes"])
    assert not goes_through(bench, str(ours / "papers/costs.md"), READ)
    assert bench.store.state()["opened"] == []


def test_a_folder_that_was_opened_is_read_in_without_a_question_until_it_is_taken_back(bench, lead, ours):
    opens(bench)
    project = bench.store.project_of(lead)["id"]
    assert [one["about"]["opens"] for one in bench.store.state()["opened"]] == [str(ours / "papers")]
    assert goes_through(bench, str(ours / "papers/letters/harbour.md"), READ)
    assert bench.tool.last.places[-1] == str(ours / "papers/letters/harbour.md")
    assert not goes_through(bench, str(ours / "keys/a.md"), READ)
    assert not goes_through(bench, f"rm {ours}/papers/costs.md")
    bench.store.close_folder(project, str(ours / "papers"))  # in the middle of a turn
    assert not goes_through(bench, str(ours / "papers/costs.md"), READ)
    assert bench.store.state()["opened"] == []
    assert decisions.READS not in [one["kind"] for one in bench.store.untold(lead)]  # nobody asked for it
    bench.store.close_folder(project, str(ours / "papers"))  # pressed twice


def test_what_could_show_a_shut_file_of_the_project_is_only_for_the_owner(bench, lead, ours):
    """Such as when ae couldn't look whether it does. The one isn't open because the other is."""
    opens(bench)
    paper = str(ours / "papers/costs.md")
    assert goes_through(bench, paper, READ)
    assert not goes_through(bench, paper, READ, note="ae couldn't look whether this shows a file that may hold a secret.")


def test_both_the_project_and_the_opened_folder_keep_their_secrets(bench, lead, ours):
    (ours / "shop/.env").write_text("30", encoding="utf-8")
    opens(bench)
    bench.restart()
    bench.say(lead, "And now?")
    bench.until(lambda: bench.tool.last.start.limits.shut_in, "the next opening")
    start = bench.tool.last.start
    assert start.limits.secrets_in == (ours / "shop",) and start.limits.shut_in == (ours / "papers",)
    assert "\n- .env\n" in start.instructions and f"\n- {ours / 'papers'}\n" in start.instructions


def test_a_secret_there_is_refused_and_it_says_why(bench, lead, ours):
    opens(bench)
    session = bench.tool.last
    assert goes_through(bench, str(ours / "papers/.env"), READ)
    assert session.answered[-1] == (str(ours / "papers/.env"), False, f"{reading.KEPT_SHUT}: .env")


@pytest.mark.parametrize("asked", [
    pytest.param(("grep -r 30 OURS/papers", RUN, ""), marks=POSIX),
    pytest.param(("cat OURS/papers/costs.md; grep -r 30 OURS/papers/letters", RUN, ""), marks=POSIX),
    ("30", SEARCH, "OURS/papers")])
@pytest.mark.parametrize("secrets", [True, False])
def test_the_lasting_yes_runs_what_was_asked_only_if_nothing_secret_is_in_there(bench, lead, ours, asked, secrets):
    """Found with the real Claude Code: it asked with `grep -r`, and that printed the key in `.env`."""
    if not secrets:
        for name in ("papers", "clean"):
            (ours / name).rename(ours / f"{name}-was") if (ours / name).exists() else None
        (ours / "papers/letters").mkdir(parents=True)
        (ours / "papers/costs.md").write_text("30", encoding="utf-8")
    bench.answer(bench.question("permission"), ["no"])
    text, what, where = (one.replace("OURS", str(ours)) for one in asked)
    bench.tool.last.asks(text, what, where=where)
    opens(bench)
    bench.until(lambda: len(bench.tool.last.answered) == 2, "the yes")
    _, yes, note = bench.tool.last.answered[-1]
    assert yes is not secrets and ("opened" in note and "file by file" in note) == secrets
    assert goes_through(bench, str(ours / "papers/costs.md"), READ)


@POSIX
@pytest.mark.parametrize("command, over", [
    ("grep -r 30 OURS/papers", True), ("grep -r 30 ../papers", True), ("cat ../papers/*", True), ("cat OURS/papers/.e*", True),
    ("cd ../papers && grep -r 30 .", True), ("cd ../papers/clean && grep -r 30 ..", True), ("cd ../papers/clean && cat ../.env", True),
    ("cat ../papers/clean/a.md ../papers/*", True), ("grep -r 30 '../papers'", True), ("find ../papers -name '*.md'", False), ("wc -l ../papers/*.md", False),
    ("ls -R ../papers; ls", False), ("cat ../papers/c*; ls", False), ("grep -r ../papers .", False), ("cat '../papers/.env'", True),
    ("cat ../papers/.git/config; ls", True), ("cat ../into/.env", True), ("cat ../papers/costs.md; ls", False), ("cat '../papers/costs.md'", False),
    ("ls ..", False), ("ls ../keys", False), ("python x.py ../papers", False), ("rm -r ../papers", False),
])
def test_a_command_that_only_looks_never_goes_over_secrets_there(bench, lead, ours, command, over):
    """The owner isn't asked, as after a yes nothing would hold it back. What does more than look is for the owner, and
    so is what shows names alone."""
    (ours / "papers/clean").mkdir()
    (ours / "papers/clean/a.md").write_text("30", encoding="utf-8")
    opens(bench)
    assert goes_through(bench, command.replace("OURS", str(ours))) is over
    if over:
        _, yes, note = bench.tool.last.answered[-1]
        assert not yes and (reading.KEPT_SHUT in note or "file by file" in note)


@POSIX
@pytest.mark.parametrize("command, shows", [
    ("python x.py ../papers", True), ("rm -r ../papers/letters", True), ("grep -r 30 ..", True), ("ls ..", False), ("git -C ../papers log", True),
    ("cat ../papers/costs.md; ls", False), ("python x.py ../keys", False),
])
def test_the_question_says_if_a_yes_could_show_what_is_shut(bench, lead, ours, command, shows):
    opens(bench)
    bench.tool.last.asks(command)
    assert bench.question("permission")["about"].get("may_show") == (str(ours / "papers") if shows else None)


@POSIX
def test_a_command_that_runs_in_the_opened_folder_goes_over_it_too(bench, lead, ours):
    """Codex says where it runs one. That names no place at all."""
    opens(bench)
    assert goes_through(bench, "grep -r 30", where=str(ours / "papers")) and bench.tool.last.answered[-1][1] is False
    assert not goes_through(bench, "grep -r 30", where=str(ours / "keys"))
    bench.tool.last.asks("grep -r 30", where=str(ours / "keys"))
    assert bench.question("permission")["about"]["plainly"]["outside"] == [str(ours / "keys")]


@POSIX
@pytest.mark.parametrize("name", ["shop-beds", "my papers"])
def test_listing_names_is_never_refused(bench, lead, ours, name):
    """ae tells the lead to do that. In a worktree, or with a space in the name, it can't say yes itself, so it asks."""
    (ours / name).mkdir()
    (ours / name / ".git").write_text("gitdir: ../shop/.git/worktrees/shop-beds", encoding="utf-8")
    (ours / name / ".env").write_text("30", encoding="utf-8")
    bench.answer(bench.question("permission"), ["no"])
    bench.tool.last.asks(f"ls '{ours / name}'")
    opens(bench)
    bench.until(lambda: len(bench.tool.last.answered) == 2, "the yes")
    assert bench.tool.last.answered[-1][1] is True
    assert goes_through(bench, f"grep -r 30 '{ours / name}'")
    advice = re.search(r"`(ls -R [^`]+)`", bench.tool.last.answered[-1][2])[1]
    assert not goes_through(bench, advice) and not goes_through(bench, f"ls '{ours / name}'")


def test_words_said_just_after_a_folder_was_closed_wait_for_the_next_opening(bench, lead, ours, monkeypatch):
    """The lead looked at what's open, and the owner closed it before it got the words."""
    opens(bench)
    bench.tool.last.says("30")
    bench.until(lambda: len(bench.tool.opened) == 2, "the next opening")
    bench.idle()
    its, project = bench.leads._leads[lead], bench.store.project_of(lead)["id"]
    news = its._news

    def closes():
        bench.store.close_folder(project, str(ours / "papers"))
        return news()

    monkeypatch.setattr(its, "_news", closes)
    bench.say(lead, "Three")
    bench.until(lambda: any("Three" in one for session in bench.tool.opened for one in session.got), "Three")
    assert len(bench.tool.opened) == 3 and bench.tool.last.start.limits.shut_in == ()
    assert "Three" in bench.tool.last.got[-1] and "No folder outside the project is open" in bench.tool.last.got[-1]


def test_taking_it_back_ends_every_yes_to_it(bench, lead, ours):
    """Two questions that waited at once can give two."""
    (ours / "papers/into-it.md").write_text("30", encoding="utf-8")
    bench.answer(bench.question("permission"), ["no"])
    bench.tool.last.asks(str(ours / "papers/into-it.md"), READ)
    bench.tool.last.asks(str(ours / "papers/costs.md"), READ)
    bench.until(lambda: len(open_ones(bench)) == 2, "both questions")
    for one in open_ones(bench):
        bench.answer(one, [decisions.OPENS])
    project = bench.store.project_of(lead)["id"]
    bench.store.close_folder(project, str(ours / "papers"))
    assert bench.store.opened(project) == {}


def test_a_folder_that_ae_would_not_offer_any_more_is_not_open(bench, lead, ours, monkeypatch):
    """Such as one that ae's settings are in since."""
    opens(bench)
    assert goes_through(bench, str(ours / "papers/costs.md"), READ)
    (ours / "papers/ae").mkdir()
    monkeypatch.setenv("AE_CONFIG_DIR", str(ours / "papers/ae"))
    monkeypatch.setattr(settings, "config_dir", lambda: ours / "papers/ae")
    assert not goes_through(bench, str(ours / "papers/costs.md"), READ)


@pytest.mark.parametrize("more", [{"usual": False}, {"where": "OURS/keys"}])
def test_no_folder_is_offered_for_a_command_typed_or_run_elsewhere(bench, lead, ours, more):
    bench.answer(bench.question("permission"), ["no"])
    bench.tool.last.asks(f"cat {ours}/papers/costs.md", **{name: value.replace("OURS", str(ours)) if name == "where" else value for name, value in more.items()})
    assert "opens" not in bench.question("permission")["about"]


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


def test_the_lead_is_told_in_the_conversation_what_is_open_now(bench, lead, ours):
    opens(bench)
    bench.tool.last.says("30")
    bench.until(lambda: len(bench.tool.opened) == 2, "the next opening")
    bench.tool.answer = lambda session, text: session.says("Fine")
    for words, told in (("One", str(ours / "papers")), ("Two", None)):
        bench.idle()
        bench.say(lead, words)
        bench.until(lambda: any(words in one for one in bench.tool.last.got), words)
        assert (("[from ae]" in bench.tool.last.got[-1]) and told in bench.tool.last.got[-1]) if told else bench.tool.last.got[-1] == words
    bench.idle()
    bench.store.close_folder(bench.store.project_of(lead)["id"], str(ours / "papers"))
    bench.say(lead, "Three")
    bench.until(lambda: "Three" in bench.tool.last.got[-1:][0] if bench.tool.last.got else False, "Three")
    assert "No folder outside the project is open" in bench.tool.last.got[-1] and bench.tool.last.start.limits.shut_in == ()


def test_a_folder_with_too_much_in_it_to_be_sure(ours, monkeypatch):
    assert opened.has_secrets(str(ours / "papers")) and not opened.has_secrets(str(ours / "keys"))
    monkeypatch.setattr(opened, "MOST", 0)
    assert opened.has_secrets(str(ours / "keys")) and opened.has_secrets(str(ours / "gone"))


def test_a_folder_swapped_for_a_link_after_the_yes_is_not_open(bench, lead, ours):
    opens(bench)
    (ours / "papers").rename(ours / "moved")
    (ours / "papers").symlink_to("keys")
    assert not goes_through(bench, str(ours / "papers/a.md"), READ)


def test_it_is_for_this_project_only_and_a_fresh_lead_has_it_too(bench, lead, ours):
    opens(bench)
    bench.tool.last.says("30")
    bench.idle()
    bench.leads.fresh(lead)
    bench.until(lambda: len(bench.tool.opened) > 1 and not bench.tool.last.resumed, "a fresh one")
    bench.say(lead, "And now?")
    bench.until(lambda: bench.tool.last.answered, "ae's yes")
    assert open_ones(bench) == [] and str(ours / "papers") in bench.tool.last.start.instructions
    (ours / "other").mkdir()
    other = bench.project("Orchard", [ours / "other"])
    bench.say(other, "What does it cost?")
    bench.answer(bench.question("trust"), ["yes"])
    assert bench.question("permission")["about"]["opens"] == str(ours / "papers")
    assert bench.tool.last.start.limits.shut_in == ()


def test_a_search_waits_until_the_tool_itself_keeps_secrets_shut(bench, lead, ours):
    """It's told that only when it's opened, which ae does once the turn is over."""
    opens(bench)
    session, asked = bench.tool.last, ("30", SEARCH)
    assert session.start.limits.shut_in == () and goes_through(bench, *asked, where=str(ours / "papers"))
    _, yes, note = session.answered[-1]  # nobody is asked, as a yes would show the secrets
    assert not yes and "From" not in note and "from your next turn on" in note
    assert not goes_through(bench, *asked, where=str(ours))  # the owner is, about the folder above it
    session.says("30")
    bench.until(lambda: len(bench.tool.opened) == 2, "the next opening")
    limits = bench.tool.last.start.limits
    assert bench.tool.last.resumed and limits.shut_in == (ours / "papers",)
    assert (limits.shut_files, limits.shut_folders) == (secrets.NAMES, (*secrets.NAMES, *secrets.FOLDERS, ".git"))
    bench.idle()
    bench.tool.answer = lambda session, text: session.asks("30", SEARCH, where=str(ours / "papers"))
    bench.say(lead, "Look for 30")
    bench.until(lambda: bench.tool.last.answered, "ae's yes")
    assert open_ones(bench) == []


def test_what_the_tool_itself_refused_there_says_why(bench, lead, ours):
    opens(bench)
    bench.tool.last.says("30")
    bench.until(lambda: len(bench.tool.opened) == 2, "the next opening")
    bench.idle()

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
    opens(bench)
    bench.tool.last.says("30")
    bench.until(lambda: len(bench.tool.opened) == 2, "the next opening")
    bench.idle()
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


@pytest.mark.parametrize("what, text", [
    (RUN, "cat OURS/papers/costs.md; cat OURS/keys/a.md"), (RUN, "for f in OURS/papers/*; do cat $f; done"), (RUN, "rm OURS/papers/costs.md"),
    (RUN, "git -C OURS/papers log"), (READ, "OURS/papers/.env"), (READ, "OURS/till.py"), (sessions.EDIT, "OURS/papers/costs.md"),
])
def test_no_folder_is_offered_if_it_is_not_one_that_it_only_looks_in(bench, lead, ours, what, text):
    bench.answer(bench.question("permission"), ["no"])
    bench.tool.last.asks(text.replace("OURS", str(ours)), what)
    one = bench.question("permission")
    assert "opens" not in one["about"] and "opens" not in [option["id"] for option in one["options"]]
