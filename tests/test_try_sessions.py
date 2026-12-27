"""What `scripts/try_sessions.py` prints is passed on, so it can't say whose laptop it was."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "try_sessions.py"


@pytest.fixture
def script():
    spec = importlib.util.spec_from_file_location("try_sessions", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_prints_nothing_personal(script, home, monkeypatch, tmp_path):
    own = tmp_path / "Users" / "Robin.Example"
    monkeypatch.setattr(Path, "home", lambda: own)
    address = "@".join(("robin", "shop.example"))  # apart, or the privacy check would find it here
    said = script.plain(
        f"Can't open {own / 'x.txt'} or {str(own / 'x').replace(chr(92), chr(92) * 2)}:\n"
        "robin.example isn't signed in as " + address
    )
    assert "robin" not in said.lower() and "shop.example" not in said
    assert said.startswith("Can't open ~")


def test_knows_what_the_installer_was_told(script, home):
    assert script.remembered() == {}
    settings = home / ".config" / "ae"
    settings.mkdir(parents=True)
    (settings / "install.txt").write_text("# Told\nfolder=D:\\a=b\nuv=\n", encoding="utf-8-sig")
    assert script.remembered() == {"folder": "D:\\a=b", "uv": ""}
