"""Which files are shut for agents and for what the checks run, by their names. Which of them git has is in `test_shut.py`."""

from fnmatch import fnmatchcase

import pytest

from ae.rules import secrets


@pytest.mark.parametrize("name", [
    "server.pem", "conf/Server.KEY", "service_account.json", "prod.env", ".envs/production", ".envs/.local/.django", ".env/live",
    "secrets/db", "a/.secrets/b.txt", ".aws/config", ".npmrc", ".yarnrc.yml", "credentials", "credentials.json", "secrets.yaml",
    "x.tfvars", "id_ed25519", ".env", ".envrc", ".env.shop", ".env-prod", ".env.example.local", "in\\deep\\server.pem"])
def test_the_usual_names_are_shut(name):
    assert secrets.may_hold(name)


@pytest.mark.parametrize("name", [
    ".env.example", ".env.local.example", "conf/.env.sample", "prod.env.template", "credentials.json.example",
    "credentials.py", "src/secrets.ts", "src/secrets/store.py", "secrets.h", "secrets.tf", "docs/secrets.md"])
def test_an_example_and_source_code_are_only_shut_if_git_ignores_them(name):
    assert not secrets.may_hold(name)
    assert secrets.may_hold(name, ignored=True)


@pytest.mark.parametrize("name", [
    "till.py", "keys.md", "environment.txt", "monkey.txt", "pem/readme.txt",
    ".venv/lib/python3.12/site-packages/certifi/cacert.pem", "node_modules/a/credentials.json"])
def test_other_files_and_installed_packages_are_open(name):
    assert not secrets.may_hold(name, ignored=True)


@pytest.mark.parametrize("name", [".env", ".envrc", ".env.local", ".env.uat", ".env.uat.local", ".env.keys", ".env.example"])
def test_an_ai_tool_shuts_the_usual_env_files_by_name_too_and_no_example(name):
    assert any(fnmatchcase(name, one) for one in secrets.ENV_FILES) == (name != ".env.example")
