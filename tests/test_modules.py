import pytest

from ae import terminals, tickets, tools
from ae.errors import AeError
from ae.settings import ProjectSettings


@pytest.mark.parametrize("kind", [tools, terminals])
def test_an_unknown_name_is_refused_with_the_choices(kind):
    with pytest.raises(AeError) as error:
        kind.get("../evil")

    assert all(name in error.value.next_step for name in kind.NAMES)


def test_a_module_not_built_yet_says_so(monkeypatch):
    monkeypatch.setattr(tools, "NAMES", ("someday",))

    with pytest.raises(AeError, match="isn't built yet"):
        tools.get("someday")


def test_a_module_broken_inside_is_not_called_unbuilt(monkeypatch, tmp_path):
    (tmp_path / "broken.py").write_text("import no_such_package\n", encoding="utf-8")
    monkeypatch.setattr(tools, "NAMES", ("broken",))
    monkeypatch.setattr(tools, "__path__", [str(tmp_path)])

    with pytest.raises(ModuleNotFoundError, match="no_such_package"):
        tools.get("broken")


def test_a_project_opens_the_store_it_chose(monkeypatch):
    chosen = ProjectSettings(tickets="github", tickets_repo="someone/shop")
    asked = []
    monkeypatch.setattr(tickets, "load", lambda *args: asked.append(args[2]) or FakeStore)

    store = tickets.open_store("shop", chosen)

    assert asked == ["github"]
    assert (store.project, store.settings) == ("shop", chosen)


class FakeStore:
    def __init__(self, project, settings):
        self.project, self.settings = project, settings


def test_an_agent_cannot_be_started_with_unknown_permissions(tmp_path):
    with pytest.raises(AeError):
        tools.Start("shop-login", tmp_path, permissions="skip")
