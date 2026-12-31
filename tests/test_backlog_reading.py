"""What the Backlog on the new screens reads: all of a project's tickets, and the last list if they can't be read."""

import pytest

from ae import tickets
from ae.errors import AeError
from ae.service import web
from ae.service.desk import tickets_of
from ae.service.store import Store


@pytest.fixture
def requests(home, tmp_path):
    store = Store(tmp_path / "ae.db")
    yield web.Requests(store, None)
    store.close()


def project(requests):
    return requests.store.make_project("Garden")["project"]


def test_every_ticket_of_the_project_is_given_with_what_the_owner_reads(requests):
    made = project(requests)
    kept = tickets_of(made)
    one = kept.new(tickets.Draft(title="Beans", text="Sow them.", status="ready", priority="high"))
    two = kept.new(tickets.Draft(title="Kale", blocked_by=(one.id,)))
    kept.comment(one.id, "Asked twice.")
    kept.drop(two.id, "No room.")

    answer = requests.backlog(made["id"])

    assert answer["problem"] == "" and answer["at"]
    beans, kale = answer["tickets"]
    assert (beans["id"], beans["title"], beans["text"], beans["status"], beans["priority"], beans["comments"]) == \
        (one.id, "Beans", "Sow them.", "ready", "high", ["Asked twice."])
    assert (kale["status"], kale["blocked_by"]) == ("dropped", [one.id]) and kale["closed"]


def test_when_they_cant_be_read_again_the_last_list_stays_with_when_it_was_read(requests, monkeypatch):
    """5. "If the tickets cannot be read again, the last list stays and says when it was read"."""
    made = project(requests)
    tickets_of(made).new(tickets.Draft(title="Beans"))
    first = requests.backlog(made["id"])
    monkeypatch.setattr(web, "tickets_of", lambda _: (_ for _ in ()).throw(AeError("GitHub didn't answer.")))

    again = requests.backlog(made["id"])

    assert again["tickets"] == first["tickets"] and again["at"] == first["at"]
    assert again["problem"] == "GitHub didn't answer."


def test_one_that_was_never_read_has_no_list(requests, monkeypatch):
    made = project(requests)
    monkeypatch.setattr(web, "tickets_of", lambda _: (_ for _ in ()).throw(AeError("GitHub didn't answer.")))
    assert requests.backlog(made["id"]) == {"project": made["id"], "at": "", "problem": "GitHub didn't answer.", "tickets": None}


def test_a_project_that_isnt_there_is_refused(requests):
    with pytest.raises(AeError):
        requests.backlog("nope")
