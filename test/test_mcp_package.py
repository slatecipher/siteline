"""The siteline-mcp package, its Claude Desktop bundle and registry entry."""

import json
import re
import runpy
import sys
import tomllib
import zipfile
from pathlib import Path
from typing import Any

import pytest
from click.testing import CliRunner

import siteline.mcp
from siteline._cli import cli

ROOT = Path(__file__).parent.parent
SOURCE = ROOT / "mcp-package"
BUILD: dict[str, Any] = runpy.run_path(str(ROOT / "scripts" / "mcp_package.py"))
LAUNCHER: dict[str, Any] = runpy.run_path(str(SOURCE / "src" / "siteline_mcp" / "__init__.py"))


@pytest.mark.parametrize(
    ("environ", "extra", "expected"),
    [
        pytest.param({}, [], ["mcp"], id="the saved console"),
        pytest.param({"UNIFI_HOST": "192.0.2.1"}, [], ["--env", "mcp"], id="the environment's"),
        pytest.param({"UNIFI_CLOUD_ID": "auto"}, [], ["--env", "mcp"], id="the cloud's"),
        pytest.param({"UNIFI_API_KEY": "k"}, [], ["--env", "mcp"], id="a key alone, which is refused"),
        pytest.param({"UNIFI_SITE_MANAGER_KEY": "k"}, [], ["mcp"], id="an account key beside the saved console"),
        pytest.param(
            {"UNIFI_SITE_MANAGER_KEY": "k", "SITELINE_APPS": "Site-Manager"},
            [],
            ["--env", "mcp", "--apps", "site-manager"],
            id="the account alone",
        ),
        pytest.param(
            {"UNIFI_SITE_MANAGER_KEY": "k"},
            ["--apps=site_manager"],
            ["--env", "mcp", "--apps=site_manager"],
            id="the account alone, by an argument",
        ),
        pytest.param({"SITELINE_ACCESS": " Write "}, [], ["mcp", "--access", "write"], id="one level"),
        pytest.param(
            {"SITELINE_ACCESS": "network=write, protect=read"},
            [],
            ["mcp", "--access", "network=write", "--access", "protect=read"],
            id="a level for each app",
        ),
        pytest.param(
            {"SITELINE_ACCESS": "network=destructive"},
            ["--access", "read"],
            ["mcp", "--access", "read"],
            id="an access argument replaces every level",
        ),
        pytest.param(
            {"SITELINE_ACCESS": "network=destructive"}, ["--access=read"], ["mcp", "--access=read"], id="with ="
        ),
        pytest.param(
            {"SITELINE_APPS": "network,protect"},
            ["--apps", "network"],
            ["mcp", "--apps", "network,protect", "--apps", "network"],
            id="an apps argument comes last, so it wins",
        ),
    ],
)
def test_the_environment_chooses_the_arguments(environ: dict[str, str], extra: list[str], expected: list[str]) -> None:
    assert LAUNCHER["arguments"](LAUNCHER["settings"](environ), extra) == expected


@pytest.mark.parametrize("empty", ["", " ", "${user_config.host}"])
def test_a_field_left_empty_is_not_set(empty: str) -> None:
    assert LAUNCHER["settings"](dict.fromkeys(LAUNCHER["_SETTINGS"], empty)) == {}


@pytest.mark.parametrize(
    ("typed", "host", "port"),
    [
        ("192.168.1.1", "192.168.1.1", None),
        ("https://192.168.1.1/network/default", "192.168.1.1", None),
        ("unifi.local/", "unifi.local", None),
        ("https://192.168.1.1:8443", "192.168.1.1", "8443"),
        ("192.168.1.1:8443", "192.168.1.1", "8443"),
        ("[fe80::1]:8443", "fe80::1", "8443"),
        ("fe80::1", "fe80::1", None),
    ],
)
def test_the_address_may_be_what_a_browser_shows(typed: str, host: str, port: str | None) -> None:
    given = LAUNCHER["settings"]({"UNIFI_HOST": typed})
    assert (given["UNIFI_HOST"], given.get("UNIFI_PORT")) == (host, port)
    assert LAUNCHER["settings"]({"UNIFI_HOST": typed, "UNIFI_PORT": "9443"})["UNIFI_PORT"] == "9443"


def test_the_command_serves_what_the_environment_names(monkeypatch: pytest.MonkeyPatch) -> None:
    served: list[dict[str, Any]] = []

    class Server:
        def run(self, **options: Any) -> None:
            served[-1].update(options)

    def create(**options: Any) -> Server:
        served.append(options)
        return Server()

    monkeypatch.setattr(siteline.mcp, "create_server", create)
    monkeypatch.setattr(sys, "argv", ["siteline-mcp"])
    for name, value in {
        "UNIFI_CLOUD_ID": "A1:1",
        "UNIFI_HOST": "${user_config.host}",
        "UNIFI_KEY_PIN": "",
        "UNIFI_API_KEY": "key",
        "SITELINE_APPS": "network,protect,site_manager",
        "SITELINE_ACCESS": "network=write",
    }.items():
        monkeypatch.setenv(name, value)
    with pytest.raises(SystemExit) as stopped:
        LAUNCHER["main"]()
    assert stopped.value.code == 0
    (options,) = served
    assert options["transport"] == "stdio"
    assert options["access"] == {"network": "write", "protect": "read", "site_manager": "read"}
    assert "/consoles/A1:1/" in str(options["network"].base_url)
    assert options["site_manager"].auth._key == "key"


def test_the_bundle_names_its_files_and_the_settings_the_launcher_reads(tmp_path: Path) -> None:
    path = tmp_path / "test.mcpb"
    BUILD["write_bundle"](path, "1.2.3")
    with zipfile.ZipFile(path) as bundle:
        manifest = json.loads(bundle.read("manifest.json"))
        project = tomllib.loads(bundle.read("pyproject.toml").decode())
        assert manifest["server"]["entry_point"] in bundle.namelist()
    assert manifest["version"] == "1.2.3"
    assert project["project"]["dependencies"] == ["siteline[mcp]==1.2.3"]
    env = manifest["server"]["mcp_config"]["env"]
    assert set(env) <= set(LAUNCHER["_SETTINGS"])
    assert set(env.values()) == {f"${{user_config.{name}}}" for name in manifest["user_config"]}
    secret = {name for name, value in env.items() if manifest["user_config"][value[14:-1]].get("sensitive")}
    assert secret == {"UNIFI_API_KEY", "UNIFI_SITE_MANAGER_KEY"}


def test_the_registry_entry_matches_the_package() -> None:
    entry = json.loads(BUILD["registry_entry"]("1.2.3", b"bundle"))
    package, bundle = entry["packages"]
    # The registry's limit.
    assert len(entry["description"]) <= 100
    assert entry["version"] == package["version"] == "1.2.3"
    assert "/v1.2.3/" in bundle["identifier"]
    assert bundle["fileSha256"] != "0" * 64
    variables = {variable["name"]: variable for variable in package["environmentVariables"]}
    assert set(variables) == set(LAUNCHER["_SETTINGS"])
    assert {name for name, variable in variables.items() if variable.get("isSecret")} == {
        "UNIFI_API_KEY",
        "UNIFI_SITE_MANAGER_KEY",
    }
    # How the registry checks who owns the PyPI package.
    marker = re.search(r"<!-- mcp-name: (\S+) -->", (SOURCE / "README.md").read_text())
    assert marker is not None
    assert marker[1] == entry["name"]


def test_the_defaults_are_the_commands() -> None:
    form = json.loads((SOURCE / "bundle" / "manifest.json").read_text())["user_config"]
    text = CliRunner().invoke(cli, ["mcp", "--help"]).output
    assert (form["apps"]["default"], form["access"]["default"]) == ("network", "read")
    assert "default: network" in text
    assert "read (the default)" in text
