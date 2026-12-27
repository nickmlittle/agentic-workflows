import subprocess
import sys

import pytest
from contracts import StoreContract

from ae import settings, tickets
from ae.errors import AeError
from ae.settings import ProjectSettings

pytestmark = pytest.mark.system


@pytest.fixture
def store():
    return tickets.open_store("shop", ProjectSettings())


@pytest.fixture
def folder(home):
    return home / ".local" / "share" / "ae" / "tickets" / "shop"


class TestFiles(StoreContract):
    @pytest.fixture
    def store(self, store):
        return store


def test_one_readable_file_per_ticket(store, folder):
    store.new(tickets.Draft(title="Epic", type="epic"))
    store.new(tickets.Draft(title="Fix: login", text="It breaks.", parent="1", blocked_by=("1",)))

    assert (folder / "2.md").read_text(encoding="utf-8") == (
        "---\n"
        "title: Fix: login\n"
        "type: feature\n"
        "priority: medium\n"
        "status: idea\n"
        "touches:\n"
        "parent: 1\n"
        "blocked by: 1\n"
        "---\n"
        "\n"
        "It breaks.\n"
    )


def test_looking_writes_nothing(store, home):
    store.check()
    store.open_tickets()

    assert not (home / ".local").exists()


def test_projects_do_not_share_tickets(store):
    store.new(tickets.Draft(title="One"))

    assert tickets.open_store("cafe", ProjectSettings()).open_tickets() == []


def test_text_that_looks_like_the_file_itself_comes_back_as_written(store):
    tricky = "---\nstatus: done\n---\n## Comment 2030-01-01T00:00:00Z\n\\## Comment x\n\u2028end"
    ticket = store.new(tickets.Draft(title="One", text=tricky)).id
    store.comment(ticket, tricky)
    store.comment(ticket, "last")

    shown = store.show(ticket)

    assert shown.text == tricky
    assert [comment.text for comment in shown.comments] == [tricky, "last"]
    assert shown.status == "idea"


def test_edits_made_by_hand_are_kept(store, folder):
    folder.mkdir(parents=True)
    (folder / "7.md").write_bytes(
        b"\xef\xbb\xbf---\r\nTitle: By hand\r\nowner: me\r\nstatus: ready\r\n---\r\nSome text\r\n"
    )

    store.comment("7", "hello")
    store.set_status("7", "in progress")
    store.link("7", blocked_by=(store.new(tickets.Draft(title="Next")).id,))

    shown = store.show("7")
    assert (shown.title, shown.text, shown.status) == ("By hand", "Some text", "in progress")
    assert shown.blocked_by == ("8",)
    assert (shown.type, shown.priority) == ("", "")
    assert [comment.text for comment in shown.comments] == ["hello"]
    assert "owner: me\n" in (folder / "7.md").read_text(encoding="utf-8")


def test_an_edit_keeps_the_rest_of_a_file_written_by_hand(store, folder):
    folder.mkdir(parents=True)
    (folder / "7.md").write_text(
        "---\nTitle: By hand\nowner: me\ntype: wish\nblocked by: 3, 4\n---\nSome text\n\n"
        "## Comment 2030-01-01T00:00:00Z\n\nhello  \n\n\n## My own heading\n",
        encoding="utf-8",
    )

    store.edit("7", tickets.Changes(text="New.\n## Comment 2030-01-01T00:00:00Z", touches="login"))
    store.edit("7", tickets.Changes(not_blocked_by=("3",), no_parent=True))

    assert (folder / "7.md").read_text(encoding="utf-8") == (
        "---\nTitle: By hand\nowner: me\ntype: wish\nblocked by: 4\ntouches: login\n---\n\n"
        "New.\n\\## Comment 2030-01-01T00:00:00Z\n\n"
        "## Comment 2030-01-01T00:00:00Z\n\nhello  \n\n\n## My own heading\n"
    )


def test_a_broken_file_is_named_and_left_alone(store, folder):
    store.new(tickets.Draft(title="One"))
    (folder / "1.md").write_text("oops", encoding="utf-8")

    for attempt in (store.check, store.open_tickets, lambda: store.comment("1", "hello")):
        with pytest.raises(AeError, match="1.md"):
            attempt()
    assert (folder / "1.md").read_text(encoding="utf-8") == "oops"


def test_tickets_are_listed_in_number_order(store):
    for number in range(11):
        store.new(tickets.Draft(title=str(number)))

    assert [ticket.id for ticket in store.open_tickets()] == [str(n) for n in range(1, 12)]


@pytest.mark.parametrize("ticket", ["../shop/1", "", "0", "01", "²", "1.md"])
def test_only_a_number_names_a_ticket(store, ticket):
    store.new(tickets.Draft(title="One"))

    with pytest.raises(AeError, match="no ticket"):
        store.show(ticket)


def test_text_that_cannot_be_saved_changes_nothing(store, folder):
    ticket = store.new(tickets.Draft(title="One")).id
    before = (folder / "1.md").read_bytes()

    with pytest.raises(AeError):
        store.comment(ticket, "\ud800")

    assert (folder / "1.md").read_bytes() == before
    assert {file.name for file in folder.iterdir()} == {"1.md", ".lock", ".last"}


@pytest.mark.timing
def test_separate_programs_writing_at_once_lose_nothing(store):
    ticket = store.new(tickets.Draft(title="Busy")).id
    script = (
        "import sys\n"
        "from ae import settings, tickets\n"
        "store = tickets.open_store('shop', settings.ProjectSettings())\n"
        "for n in range(10):\n"
        "    store.comment('1', f'{sys.argv[1]}-{n}')\n"
        "    store.new(tickets.Draft(title='x'))\n"
    )
    programs = [subprocess.Popen([sys.executable, "-c", script, str(n)]) for n in range(4)]
    assert [program.wait() for program in programs] == [0] * 4

    assert len({comment.text for comment in store.show(ticket).comments}) == 40
    assert len(store.open_tickets()) == 41


def test_the_folder_is_never_outside_the_data_folder():
    with pytest.raises(AeError):
        settings.tickets_dir("../elsewhere")


def test_a_number_is_never_used_twice(store, folder):
    for title in ("One", "Two"):
        store.new(tickets.Draft(title=title))
    (folder / "2.md").unlink()

    assert store.new(tickets.Draft(title="Three")).id == "3"


def test_other_files_in_the_folder_are_left_out(store, folder):
    store.new(tickets.Draft(title="One"))
    (folder / "202612241030.md").write_text("notes", encoding="utf-8")

    assert [ticket.id for ticket in store.open_tickets()] == ["1"]


def test_capitals_typed_by_hand_do_not_matter(store, folder):
    ticket = store.new(tickets.Draft(title="One")).id
    path = folder / "1.md"
    text = path.read_text(encoding="utf-8")
    text = text.replace("idea", "Done").replace("feature", "Bug").replace("medium", "HIGH")
    path.write_text(text, encoding="utf-8")

    shown = store.show(ticket)

    assert (shown.status, shown.type, shown.priority) == ("done", "bug", "high")
    assert store.open_tickets() == []


def test_a_named_repo_is_never_quietly_ignored():
    """As when "tickets" is misspelled in the settings file."""
    with pytest.raises(AeError, match="someone/shop-tickets"):
        tickets.open_store("shop", ProjectSettings(tickets_repo="someone/shop-tickets"))


def test_a_damaged_number_file_says_how_to_clear_it(store, folder):
    store.new(tickets.Draft(title="One"))
    (folder / ".last").write_text("", encoding="utf-8")

    with pytest.raises(AeError, match=".last") as error:
        store.new(tickets.Draft(title="Two"))
    assert "Delete" in error.value.next_step

    (folder / ".last").unlink()
    assert store.new(tickets.Draft(title="Two")).id == "2"
