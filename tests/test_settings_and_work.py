"""What the page says of a project's settings where work is on: see `page/settings.js`."""

from fake_github import REPO, FakeGitHub
from team_tools import GATE, chat, office, switch_on, tried  # noqa: F401
from merging_tools import check  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401

from ae.service.preferences import Preferences
from ae.settings import ProjectSettings, load_project, save_project
from ae.tickets import Draft, open_store


def test_a_yes_goes_on_counting_until_work_is_switched_off_and_on_again(office, chat, ran, origin):  # noqa: F811
    save_project("shop", ProjectSettings(local_main="main", check_command="make old"))
    lead = office.lead(chat)
    assert lead.uses("offer_work", setup="npm ci")[0]
    asked = office.question("switch")
    office.answer(asked, ["yes"])
    office.until(lambda: tried(office, asked["id"]), "the try")
    save_project("shop", ProjectSettings(check_command="make new", install_dependencies=False))
    assert "how it is already" in str(lead.uses("offer_work"))
    assert lead.uses("propose_work", **GATE)[0]
    agreed = office.question("work")["about"]["agreed"]
    assert (agreed["checks"], agreed["setup"], agreed["lands"]) == ("make old", "npm ci", "laptop")

    office.team.switch_off(office.store.project_of(chat)["id"])
    assert lead.uses("offer_work")[0]
    about = office.question("switch")["about"]
    assert (about["checks"], about["setup"], about["lands"]) == ("make new", "", "github")


def test_the_ticket_of_work_that_is_going_cannot_become_someone_elses_issue(office, repo, ran, gh):  # noqa: F811
    gh.when("--version", stdout="gh version 2.80.0")
    github = FakeGitHub()  # noqa: F811
    github.add("Someone else's issue")
    gh.when("api", answer=lambda args, text: github.run(args, text).stdout)
    save_project("shop", ProjectSettings(local_main="main", check_command="make"))
    chat = office.store.make_project("shop", [str(repo)], settings="shop")["conversation"]["id"]  # noqa: F811
    open_store("shop", ProjectSettings()).new(Draft("The gate squeaks"))
    lead = office.lead(chat)
    switch_on(office, lead)
    assert lead.uses("propose_work", **GATE)[0]
    office.answer(office.question("work"), ["yes"])
    office.worker()

    page, shop = Preferences(office.store, list), office.store.project_of(chat)["id"]
    before = load_project("shop")
    told = page.save_project(shop, {"tickets": "github", "tickets_repo": REPO}, [], page.project(shop)["mark"])
    assert list(told["wrong"]) == ["tickets"] and load_project("shop") == before
    assert github.writes == [] and github.issues[1].state.lower() == "open"
