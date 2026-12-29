"""What the page says of a project's settings where work is on: see `page/settings.js`."""

from team_tools import GATE, chat, office, tried  # noqa: F401
from merging_tools import check  # noqa: F401
from outside import commit, github, programs, ran  # noqa: F401

from ae.settings import ProjectSettings, save_project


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
