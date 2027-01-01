"""The Tailscale that every test has, so that none of them can run the real one: what ae asks of the command, and what it
says back."""

import json

import pytest

from ae.service import phone, tailscale

NAME = "mac.example.ts.net"
HOST = f"{NAME}:8437"


class Tailscale:
    def __init__(self):
        self.running, self.certificates, self.config, self.commands, self.refuses = True, True, {}, [], ""

    def run(self, args, timeout):
        self.commands.append(list(args))
        if args == ["status", "--json"]:
            return 0, json.dumps({"BackendState": "Running" if self.running else "Stopped",
                                  "Self": {"DNSName": f"{NAME}."}, "CertDomains": [NAME] if self.certificates else None})
        if args == ["serve", "status", "--json"]:
            return 0, json.dumps(self.config)
        if args[:2] == ["serve", "--bg"]:
            if self.refuses:
                return 1, self.refuses
            self.config = serving("http://127.0.0.1:8437")
            return 0, ""
        raise AssertionError(f"ae asked Tailscale for {args}")


def serving(target, funnel=False):
    config = {"TCP": {"8437": {"HTTPS": True}}, "Web": {HOST: {"Handlers": {"/": {"Proxy": target}}}}}
    return {**config, "AllowFunnel": {HOST: True}} if funnel else config


@pytest.fixture(autouse=True)
def stood_in(monkeypatch):
    stood_in = Tailscale()
    monkeypatch.setattr(tailscale, "run", stood_in.run)
    monkeypatch.setattr(phone, "LISTENS", 0)  # any free one, as another test or ae itself can have 8437
    return stood_in
