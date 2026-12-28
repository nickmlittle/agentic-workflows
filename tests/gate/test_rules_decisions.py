"""Which decision counts now, which was replaced, which is open, and which can't both hold."""

import pytest

from ae.rules import decisions as rules
from ae.rules import lead


def made(id, question="Beans or peas?", state="answered", choices=("1",), kind="question", **more):
    options = [{"id": "1", "label": "Beans"}, {"id": "2", "label": "Peas"}, {"id": "keep", "label": "Keep it"},
               {"id": "yes", "label": "Yes"}, {"id": "always", "label": "Always"}, {"id": "no", "label": "No"}]
    return {"id": id, "question": question, "state": state, "kind": kind, "options": options, "words": "",
            "choices": list(choices) if choices is not None else None, "about": {}, "replaces": None,
            "asked": f"2026-01-0{id}", "answered": f"2026-02-0{id}", **more}


def test_an_answer_counts_and_an_open_question_is_open():
    rows = [made("1"), made("2", state="open", choices=None), made("3", state="withdrawn", choices=None)]
    assert rules.standing(rows) == {"1": rules.COUNTS, "2": rules.OPEN, "3": rules.CLOSED}


def test_only_an_answer_replaces_an_earlier_one():
    first = made("1")
    assert rules.standing([first, made("2", choices=["2"], replaces="1")])["1"] == rules.REPLACED
    for one in (made("2", state="open", choices=None, replaces="1"), made("2", choices=["keep"], replaces="1"),
                made("2", state="withdrawn", choices=None, replaces="1")):
        assert rules.standing([first, one])["1"] == rules.COUNTS
        assert rules.replaced_by([first, one], "1") is None


def test_a_chain_of_replacements_leaves_the_last():
    rows = [made("1"), made("2", choices=["2"], replaces="1"), made("3", replaces="2")]
    assert rules.standing(rows) == {"1": rules.REPLACED, "2": rules.REPLACED, "3": rules.COUNTS}
    assert rules.replaced_by(rows, "1")["id"] == "2"


def test_two_answers_to_one_question_contradict_and_neither_is_picked():
    rows = [made("1"), made("2", " beans or PEAS ", choices=["2"])]
    assert [(one["id"], other["id"]) for one, other in rules.contradictions(rows)] == [("1", "2")]
    assert set(rules.standing(rows).values()) == {rules.COUNTS}


@pytest.mark.parametrize("other", [
    made("2"), made("2", "Beans or corn?", choices=["2"]), made("2", choices=["2"], replaces="1"),
    made("2", state="open", choices=None), made("2", kind="permission", choices=["no"]),
    made("2", kind="work", choices=["no"]), made("2", kind="merge", choices=["no"]), made("2", kind="skip", choices=["no"]),
])
def test_what_does_not_contradict(other):
    assert rules.contradictions([made("1"), other]) == []


@pytest.mark.parametrize("choices, words, said", [
    (["1"], "", "Beans"), (["1", "2"], " in rows ", "Beans, Peas: in rows"), ([], "", "None of them"),
    (None, "Corn", "Corn"),
])
def test_an_answer_in_words(choices, words, said):
    assert rules.answer_to(made("1", choices=choices, words=words)) == said


def test_what_words_alone_do_not_answer():
    assert not rules.needs_choice(made("1"))
    assert all(rules.needs_choice(made("1", kind=kind)) for kind in ("work", "skip", "merge"))
    assert rules.needs_choice(made("1", replaces="0"))
    assert all(rules.needs_choice(made("1", kind=kind)) for kind in ("permission", "trust", "tickets"))


def test_the_last_answer_about_a_folder_counts():
    def about(id, choice, **more):
        return made(id, kind="trust", choices=[choice], about={"folders": ["/shop"]}, **more)

    assert rules.trusted([]) == {}
    assert rules.trusted([about("2", "yes"), about("1", "no")]) == {"/shop": True}
    assert rules.trusted([about("1", "yes"), about("2", "no")]) == {"/shop": False}
    assert rules.trusted([about("1", "yes", state="open")]) == {}


def test_only_always_stands():
    def permission(choice, always="npm test"):
        return made("1", kind="permission", choices=[choice], about={"always": always})

    assert rules.standing_yeses([permission("always"), permission("yes", "make x"), permission("no", "ls")]) == [
        "npm test"]
    assert rules.standing_yeses([made("1", kind="permission", choices=["always"])]) == []


def test_words_must_be_the_owners_own():
    said = [{"id": "a", "text": "Yes, beans in the first bed."}, {"id": "b", "text": "Do “beans” first"}]
    assert rules.really_said("beans in the FIRST bed", said)["id"] == "a"
    assert rules.really_said('do "beans" first', said)["id"] == "b"
    yes = {"id": "c", "text": "Yes!"}
    assert rules.really_said("yes", [*said, yes])["id"] == "c"
    assert rules.really_said("yes", [yes, *said]) is None  # that was about something else
    for quote in ("", "...", "peas", "bean", "yes", "the first", "beans in the second bed"):
        assert rules.really_said(quote, said) is None


@pytest.mark.parametrize("kind", ["work", "skip", "merge"])
def test_a_yes_about_work_is_not_told_as_what_counts_now(kind):
    """It was for what was there when it was asked. Only the work's own records say if it still is."""
    rows = [made("1", kind=kind, choices=["yes"]), made("2", kind=kind, state="open", choices=None)]
    assert rules.standing(rows) == {"1": rules.THEN, "2": rules.OPEN}
    briefing = lead.briefing("Garden", [{**rows[0], "pick_why": "", "question": "Start the gate?"}], [], [])
    assert "Start the gate?" not in briefing
