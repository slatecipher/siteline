"""The MCP server, `siteline mcp`, and the tools' snapshot."""

import json
import os
import re
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Any

import httpx2
import pytest
from click.testing import CliRunner
from clientx.tools import list_tools
from fastmcp import Client, FastMCP

import siteline._cli.cloud
import siteline.mcp
from siteline import ApiKey, AsyncUniFiNetwork, AsyncUniFiProtect, AsyncUniFiSiteManager
from siteline._cli import cli
from siteline._config import SavedConsole, save_console
from siteline.mcp import Access, create_server

SNAPSHOT = Path(__file__).resolve().parent / "snapshots" / "tools.json"
SAMPLES = Path(__file__).resolve().parent / "fixtures" / "live"
PIN = "F8JxcvZj+wRNxMOLik1rylrmELnrr7dOu68PFy7o5as="
type Serve = Callable[..., httpx2.MockTransport]


def client(transport: httpx2.MockTransport | None = None) -> AsyncUniFiNetwork:
    return AsyncUniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=transport)


def snapshot() -> list[dict[str, Any]]:
    return [
        {
            "name": tool.name,
            "tags": list(tool.tags),
            "hints": {"read_only": tool.read_only, "destructive": tool.destructive, "idempotent": tool.idempotent},
            "description": tool.description,
            "input_schema": tool.input_schema,
        }
        for tool in list_tools(client())
    ]


def test_the_tools_match_the_snapshot() -> None:
    # Every tool's name, hints, description and arguments, as a model sees
    # them. To accept a change, after reading it as a model would:
    # SITELINE_UPDATE_SNAPSHOT=1 uv run pytest test/test_mcp.py
    current = json.dumps(snapshot(), indent=2, ensure_ascii=False) + "\n"
    if os.environ.get("SITELINE_UPDATE_SNAPSHOT"):
        SNAPSHOT.write_text(current)
    assert current == SNAPSHOT.read_text()


def test_every_tool_is_described() -> None:
    for tool in list_tools(client()):
        assert tool.description, tool.name
        for name, argument in tool.input_schema["properties"].items():
            assert argument.get("description"), f"{tool.name}({name})"


def protect(transport: httpx2.MockTransport | None = None) -> AsyncUniFiProtect:
    return AsyncUniFiProtect.local("192.0.2.1", auth=ApiKey("key"), transport=transport)


def site_manager(transport: httpx2.MockTransport | None = None) -> AsyncUniFiSiteManager:
    return AsyncUniFiSiteManager(auth=ApiKey("account-key"), transport=transport)


async def served(server: FastMCP) -> dict[str, tuple[bool | None, bool | None]]:
    async with Client(server) as mcp:
        tools = await mcp.list_tools()
    return {
        tool.name: (tool.annotations.read_only_hint, tool.annotations.destructive_hint)
        for tool in tools
        if tool.annotations is not None
    }


def names(api: AsyncUniFiNetwork | AsyncUniFiProtect | None = None, **hints: bool) -> set[str]:
    api = api or client()
    app = "protect" if isinstance(api, AsyncUniFiProtect) else "network"
    return {f"{app}_{tool.name}" for tool in list_tools(api) if all(getattr(tool, k) == v for k, v in hints.items())}


@pytest.mark.anyio
async def test_read_only_tools_by_default() -> None:
    tools = await served(create_server(network=client()))
    assert set(tools) == names(read_only=True)
    assert len(tools) == 43
    assert set(tools.values()) == {(True, False)}


@pytest.mark.anyio
async def test_write_then_destructive_access() -> None:
    writes = await served(create_server(network=client(), access=Access.WRITE))
    every = await served(create_server(network=client(), access="destructive"))
    assert set(writes) == names(destructive=False)
    assert {name.removeprefix("network_") for name in set(writes) - names(read_only=True)} == {
        "acl_rules_create", "devices_adopt", "dns_policies_create", "firewall_policies_create",
        "firewall_zones_create", "networks_create", "traffic_lists_create", "vouchers_create", "wifi_create",
    }  # fmt: skip
    assert len(every) == 80


@pytest.mark.anyio
async def test_both_apps_with_their_own_access() -> None:
    tools = await served(create_server(network=client(), protect=protect(), access={"protect": "destructive"}))
    assert set(tools) == names(read_only=True) | names(protect())
    assert len(tools) == 43 + 78
    assert "protect_sirens_play" in tools
    assert "network_devices_restart" not in tools


@pytest.mark.anyio
async def test_one_level_for_every_app() -> None:
    tools = await served(create_server(network=client(), protect=protect(), access="write"))
    assert set(tools) == names(destructive=False) | names(protect(), destructive=False)


@pytest.mark.anyio
async def test_site_manager_is_read_only_at_every_level() -> None:
    tools = await served(create_server(site_manager=site_manager(), access="destructive"))
    assert set(tools) == {f"site_manager_{tool.name}" for tool in list_tools(site_manager())}
    assert len(tools) == 11
    assert set(tools.values()) == {(True, False)}


@pytest.mark.anyio
async def test_a_tool_outside_any_resource_is_an_area_alone() -> None:
    server = create_server(site_manager=site_manager(), areas=["site_manager.key_access", "site_manager.sites"])
    assert set(await served(server)) == {"site_manager_key_access", "site_manager_sites_list"}


@pytest.mark.anyio
async def test_a_site_manager_tool_calls_the_account(serve: Serve, sent: list[httpx2.Request]) -> None:
    answer = json.loads((SAMPLES / "site_manager" / "whoami.json").read_text())
    async with Client(create_server(network=client(), site_manager=site_manager(serve(answer)))) as mcp:
        result = await mcp.call_tool("site_manager_key_access", {})
    assert json.dumps(result.structured_content).count("site-manager") == 2
    assert str(sent[0].url) == "https://api.ui.com/v1/whoami"
    assert sent[0].headers["X-API-KEY"] == "account-key"


@pytest.mark.anyio
async def test_areas() -> None:
    server = create_server(
        network=client(), protect=protect(), areas=["network.devices", "network.sites", "protect.sirens"]
    )
    assert set(await served(server)) == {
        "network_sites_list", "network_devices_get", "network_devices_list", "network_devices_pending_list",
        "network_devices_statistics", "network_device_tags_list", "protect_sirens_get", "protect_sirens_list",
    }  # fmt: skip


@pytest.mark.parametrize(
    ("options", "message"),
    [
        ({"network": None}, "Give a client for at least one app"),
        ({"areas": ["devices"]}, "Unknown areas: devices. The areas are network.acl, network.clients"),
        ({"areas": ["protect.cameras"]}, "Unknown areas: protect.cameras"),
        ({"access": "all"}, "Unknown access level: all"),
        ({"access": {"network": "all"}}, "Unknown access level: all"),
        ({"access": {"protect": "read"}}, "Access for an app not served: protect. The server serves network."),
    ],
)
def test_bad_options(options: dict[str, Any], message: str) -> None:
    with pytest.raises(ValueError, match=re.escape(message)):
        create_server(**{"network": client(), **options})


@pytest.mark.anyio
async def test_a_tool_calls_the_console_and_hides_secrets(serve: Serve, sent: list[httpx2.Request]) -> None:
    wifi = json.loads((SAMPLES / "d_wifi.json").read_text())
    wifi["securityConfiguration"]["passphrase"] = "correct horse"
    api = client(serve(wifi))
    async with Client(create_server(network=api)) as mcp:
        result = await mcp.call_tool("network_wifi_get", {"site_id": wifi["id"], "wifi_id": wifi["id"]})
    text = json.dumps(result.structured_content)
    assert "correct horse" not in text
    assert "**********" in text
    assert sent[0].url.path.endswith(f"/wifi/broadcasts/{wifi['id']}")


@pytest.mark.anyio
async def test_a_protect_tool_calls_protect(serve: Serve, sent: list[httpx2.Request]) -> None:
    api = protect(serve({"applicationVersion": "7.4.119"}))
    async with Client(create_server(network=client(), protect=api)) as mcp:
        result = await mcp.call_tool("protect_info_get", {})
    assert result.structured_content == {"application_version": "7.4.119"}
    assert sent[0].url.path == "/proxy/protect/integration/v1/meta/info"


@pytest.mark.anyio
async def test_the_server_closes_every_client(monkeypatch: pytest.MonkeyPatch) -> None:
    closed: list[str] = []
    apis = client(), protect(), site_manager()
    for api in apis:

        async def aclose(api: object = api) -> None:
            closed.append(type(api).__name__)

        monkeypatch.setattr(api, "aclose", aclose)
    async with Client(create_server(network=apis[0], protect=apis[1], site_manager=apis[2])):
        pass
    assert sorted(closed) == ["AsyncUniFiNetwork", "AsyncUniFiProtect", "AsyncUniFiSiteManager"]


def test_the_instructions_cover_the_apps_served() -> None:
    instructions = create_server(network=client()).instructions or ""
    assert "state.in('ONLINE', 'OFFLINE')" in instructions
    assert "`network_sites_list`" in instructions
    assert "Protect" not in instructions
    both = create_server(network=client(), protect=protect()).instructions or ""
    assert "`network_`, `protect_`" in both
    assert "`protect_cameras_list`" in both
    account = create_server(site_manager=site_manager()).instructions or ""
    assert "`site_manager_hosts_list`" in account
    assert "network_sites_list" not in account


def test_the_instructions_name_only_real_tools() -> None:
    server = create_server(network=client(), protect=protect(), site_manager=site_manager())
    named = set(re.findall(r"`((?:network|protect|site_manager)_\w+)`", server.instructions or ""))
    real = names() | names(protect()) | {f"site_manager_{tool.name}" for tool in list_tools(site_manager())}
    assert named - {"network_", "protect_", "site_manager_"} <= real


# `siteline mcp`


@pytest.fixture
def started(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, Any]]:
    """Catch the servers `siteline mcp` would run, rather than run them.

    Each is its `create_server` and `run` arguments, in one dict.
    """
    runs: list[dict[str, Any]] = []
    real = siteline.mcp.create_server

    def create(**options: Any) -> FastMCP:
        server = real(**options)
        monkeypatch.setattr(server, "run", lambda **run: runs.append({**options, **run}))
        return server

    monkeypatch.setattr(siteline.mcp, "create_server", create)
    return runs


def run(*args: str, **env: str) -> Any:
    """Run `siteline --env mcp ARGS`, with the console in `env`."""
    return CliRunner().invoke(cli, ["--env", "mcp", *args], env=env, catch_exceptions=False)


LOCAL = {"UNIFI_HOST": "192.0.2.1", "UNIFI_API_KEY": "key", "UNIFI_KEY_PIN": PIN}
CLOUD = {"UNIFI_CLOUD_ID": "abc:1", "UNIFI_API_KEY": "key"}


def test_mcp_serves_the_console_the_environment_names(started: list[dict[str, Any]]) -> None:
    result = run(**LOCAL)
    assert result.exit_code == 0, result.output
    (options,) = started
    api = options["network"]
    assert str(api.base_url) == "https://192.0.2.1/proxy/network/integration/v1/"
    assert options["protect"] is None
    assert options["access"] == {"network": "read"}
    assert options["transport"] == "stdio"


def test_mcp_reads_a_port_and_an_env_file(started: list[dict[str, Any]], tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text(f"UNIFI_HOST=192.0.2.1\nUNIFI_PORT=8443\nUNIFI_API_KEY=file-key\nUNIFI_KEY_PIN={PIN}\n")
    args = ["--env-file", str(env_file), "mcp", "--access", "write"]
    result = CliRunner().invoke(cli, args, env={"UNIFI_API_KEY": "env-key"})
    assert result.exit_code == 0, result.output
    (options,) = started
    api = options["network"]
    assert str(api.base_url) == "https://192.0.2.1:8443/proxy/network/integration/v1/"
    assert options["access"] == {"network": "write"}
    assert api.auth._key == "env-key"  # pyright: ignore[reportAttributeAccessIssue] - set variables win


def test_mcp_serves_a_cloud_console(started: list[dict[str, Any]]) -> None:
    result = run("--http", "9000", "--areas", "network.devices", **CLOUD)
    assert result.exit_code == 0, result.output
    (options,) = started
    api = options["network"]
    assert "api.ui.com" in str(api.base_url)
    assert (options["areas"], options["host"], options["port"]) == (["network.devices"], "127.0.0.1", 9000)


@pytest.fixture
def lookups(monkeypatch: pytest.MonkeyPatch) -> list[httpx2.Request]:
    """Answer the lookup of a cloud console's name; the requests it got."""
    sent: list[httpx2.Request] = []
    names = {"A1:1": "Home", "B2:2": "Office", "C3:3": "office", "D4:4": "Cabin"}
    hosts = [{"id": i, "type": "console", "owner": True, "reportedState": {"name": n}} for i, n in names.items()]

    def answer(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        key = request.headers["X-API-KEY"]
        found = {"one": hosts[:1], "none": []}.get(key, hosts)
        return httpx2.Response(403 if key == "refused" else 200, json={"data": found})

    client = partial(siteline.UniFiSiteManager, transport=httpx2.MockTransport(answer))
    monkeypatch.setattr(siteline._cli.cloud, "UniFiSiteManager", client)
    return sent


@pytest.mark.parametrize(("wanted", "key", "console_id"), [("cabin", "all", "D4:4"), ("Auto", "one", "A1:1")])
def test_mcp_finds_a_cloud_console_by_name_once(
    wanted: str, key: str, console_id: str, started: list[dict[str, Any]], lookups: list[httpx2.Request]
) -> None:
    result = run("--apps", "network,protect", UNIFI_CLOUD_ID=wanted, UNIFI_API_KEY=key)
    assert result.exit_code == 0, result.output
    for app in ("network", "protect"):
        assert f"/consoles/{console_id}/" in str(started[0][app].base_url)
    assert len(lookups) == 1


def test_mcp_looks_a_console_up_with_the_site_manager_key(
    started: list[dict[str, Any]], lookups: list[httpx2.Request]
) -> None:
    result = run(UNIFI_CLOUD_ID="auto", UNIFI_API_KEY="apps-only", UNIFI_SITE_MANAGER_KEY="one")
    assert result.exit_code == 0, result.output
    assert started[0]["network"].auth._key == "apps-only"
    assert lookups[0].headers["X-API-KEY"] == "one"


@pytest.mark.parametrize(
    ("wanted", "key", "message"),
    [
        ("auto", "all", "the account has 4 consoles: set a name or an ID.\n  Home: A1:1\n"),
        (
            "Office",
            "all",
            "2 consoles are named Office: set UNIFI_CLOUD_ID to an ID.\n  Office: B2:2\n  office: C3:3\n",
        ),
        ("Shed", "all", "No console on the account is named Shed"),
        ("auto", "none", "The key's account has no console."),
        ("Home", "refused", "Site Manager answered 403. The key needs to read Site Manager for that. Or set"),
    ],
)
def test_mcp_says_why_a_cloud_console_isnt_found(
    wanted: str, key: str, message: str, started: list[dict[str, Any]], lookups: list[httpx2.Request]
) -> None:
    result = run(UNIFI_CLOUD_ID=wanted, UNIFI_API_KEY=key)
    assert result.exit_code == 2
    assert message in result.output
    assert started == []


@pytest.mark.parametrize("variables", [{**LOCAL}, {"UNIFI_API_KEY": "key"}])
def test_mcp_never_sends_a_key_to_the_cloud_unasked(
    variables: dict[str, str], started: list[dict[str, Any]], lookups: list[httpx2.Request]
) -> None:
    run(**variables)
    assert lookups == []


def test_mcp_serves_both_apps_with_their_own_access(started: list[dict[str, Any]]) -> None:
    result = run("--apps", "network,protect", "--access", "protect=read", "--access", "write", **LOCAL)
    assert result.exit_code == 0, result.output
    (options,) = started
    assert str(options["network"].base_url) == "https://192.0.2.1/proxy/network/integration/v1/"
    assert str(options["protect"].base_url) == "https://192.0.2.1/proxy/protect/integration/v1/"
    assert options["access"] == {"network": "write", "protect": "read"}


def test_mcp_serves_protect_alone(started: list[dict[str, Any]]) -> None:
    result = run("--apps", "protect", "--access", "protect=destructive", **CLOUD)
    assert result.exit_code == 0, result.output
    (options,) = started
    assert options["network"] is None
    assert "/proxy/protect/" in str(options["protect"].base_url)
    assert options["access"] == {"protect": "destructive"}


def account_key(options: dict[str, Any]) -> str:
    return options["site_manager"].auth._key


@pytest.mark.parametrize("app", ["site_manager", "site-manager"])
def test_mcp_serves_site_manager_with_its_own_key(started: list[dict[str, Any]], app: str) -> None:
    args = ("--apps", f"network,{app}", "--access", f"{app}=read", "--areas", f"{app}.hosts,network.info")
    result = run(*args, **LOCAL, UNIFI_SITE_MANAGER_KEY="account-key")
    assert result.exit_code == 0, result.output
    (options,) = started
    assert options["network"].auth._key == "key"
    assert account_key(options) == "account-key"
    assert str(options["site_manager"].base_url) == "https://api.ui.com/v1/"
    assert options["access"] == {"network": "read", "site_manager": "read"}


def test_mcp_serves_site_manager_with_no_console(started: list[dict[str, Any]]) -> None:
    result = run("--apps", "site_manager", UNIFI_SITE_MANAGER_KEY="account-key")
    assert result.exit_code == 0, result.output
    assert started[0]["network"] is None
    assert account_key(started[0]) == "account-key"


@pytest.mark.parametrize(("own", "expected"), [({}, "key"), ({"UNIFI_SITE_MANAGER_KEY": "other"}, "other")])
def test_mcp_env_cloud_console_shares_its_key(
    started: list[dict[str, Any]], own: dict[str, str], expected: str
) -> None:
    result = run("--apps", "network,site_manager", **CLOUD, **own)
    assert result.exit_code == 0, result.output
    assert account_key(started[0]) == expected


@pytest.mark.parametrize(
    ("console", "env", "expected"),
    [
        (SavedConsole(api_key="k", host="192.0.2.1", key_pin=PIN, site_manager_key="saved"), "env-key", "saved"),
        (SavedConsole(api_key="k", host="192.0.2.1", key_pin=PIN), "env-key", "env-key"),
        (SavedConsole(api_key="cloud", console_id="abc:1"), "env-key", "cloud"),
    ],
    ids=["saved", "variable", "cloud"],
)
def test_mcp_finds_a_saved_consoles_site_manager_key(
    started: list[dict[str, Any]], tmp_path: Path, console: SavedConsole, env: str, expected: str
) -> None:
    save_console("home", console, directory=tmp_path)
    args = ["--config", str(tmp_path), "mcp", "--apps", "site_manager"]
    result = CliRunner().invoke(cli, args, env={"UNIFI_SITE_MANAGER_KEY": env}, catch_exceptions=False)
    assert result.exit_code == 0, result.output
    assert account_key(started[0]) == expected


def test_mcp_says_how_to_save_a_missing_site_manager_key(started: list[dict[str, Any]], tmp_path: Path) -> None:
    save_console("home", SavedConsole(api_key="k", host="192.0.2.1", key_pin=PIN), directory=tmp_path)
    result = CliRunner().invoke(cli, ["--config", str(tmp_path), "mcp", "--apps", "network,site_manager"])
    assert result.exit_code == 2
    assert "siteline setup home" in result.output
    assert started == []


def test_mcp_serves_the_saved_default_or_the_one_named(started: list[dict[str, Any]], tmp_path: Path) -> None:
    save_console("home", SavedConsole(api_key="home-key", host="192.0.2.1", key_pin=PIN), directory=tmp_path)
    save_console("office", SavedConsole(api_key="office-key", console_id="abc:1"), directory=tmp_path)
    for args, url in [([], "192.0.2.1"), (["--console", "office"], "api.ui.com")]:
        result = CliRunner().invoke(cli, ["--config", str(tmp_path), "mcp", *args], catch_exceptions=False)
        assert result.exit_code == 0, result.output
        assert url in str(started[-1]["network"].base_url)


def test_mcp_finds_the_saved_consoles_in_siteline_config_dir(started: list[dict[str, Any]], tmp_path: Path) -> None:
    save_console("home", SavedConsole(api_key="key", console_id="abc:1"), directory=tmp_path)
    result = CliRunner().invoke(cli, ["mcp"], env={"SITELINE_CONFIG_DIR": str(tmp_path)}, catch_exceptions=False)
    assert result.exit_code == 0, result.output


def test_mcp_warns_of_an_open_http_server(started: list[dict[str, Any]]) -> None:
    result = run("--http", "0.0.0.0:9000", **CLOUD)
    assert "no authentication" in result.output


@pytest.mark.parametrize(
    ("args", "env", "message"),
    [
        ([], {"UNIFI_API_KEY": "key"}, "Set one of UNIFI_HOST"),
        ([], {**LOCAL, **CLOUD}, "Set one of UNIFI_HOST"),
        ([], {"UNIFI_CLOUD_ID": "Home"}, "Set UNIFI_API_KEY"),
        ([], {**LOCAL, "UNIFI_KEY_PIN": ""}, "siteline trust 192.0.2.1"),
        ([], {**LOCAL, "UNIFI_KEY_PIN": "nope"}, "Not a SHA-256 key pin"),
        ([], {**LOCAL, "UNIFI_PORT": "x"}, "UNIFI_PORT must be a number"),
        (["--console", "home"], LOCAL, "--console chooses a saved console: leave out --env"),
        (["--areas", "x"], CLOUD, "Unknown areas: x"),
        (
            ["--areas", "cameras", "--apps", "protect"],
            CLOUD,
            "Unknown areas: cameras. The areas are protect.alarm_hubs",
        ),
        (["--apps", "access"], CLOUD, "Give one or more of network, protect"),
        (["--apps", ","], CLOUD, "Give one or more of network, protect"),
        (["--access", "all"], CLOUD, "Unknown access level: all"),
        (["--access", "protect=all"], CLOUD, "Unknown access level: all"),
        (["--access", "access=read"], CLOUD, "Unknown app: access"),
        (["--apps", "site_manager"], LOCAL, "Site Manager needs a key from unifi.ui.com"),
        (["--apps", "site_manager"], {"UNIFI_SITE_MANAGER_KEY": "bad key"}, "The Site Manager key:"),
        (["--apps", "site_manager", "--console", "home"], CLOUD, "leave out --env"),
        (["--access", "protect=write"], CLOUD, "protect isn't served: add it to --apps"),
        (["--http", "1.2.3.4:"], CLOUD, "Give [HOST][:PORT]"),
        (["--http", "::1"], CLOUD, "in brackets"),
        (["--http", "[::1]x"], CLOUD, "Give [HOST][:PORT]"),
        (["--http", "99999"], CLOUD, "Give [HOST][:PORT]"),
    ],
)
def test_mcp_usage_errors(args: list[str], env: dict[str, str], message: str, started: list[dict[str, Any]]) -> None:
    result = run(*args, **env)
    assert result.exit_code == 2
    assert message in result.output
    assert started == []


@pytest.mark.parametrize(
    ("config", "args", "code", "message"),
    [
        (None, [], 2, "No console is saved in"),
        ("saved", ["--console", "away"], 2, "No console named away is saved. The saved ones are home."),
        ("[home", [], 1, "isn't valid TOML"),
        ('[home]\nconsole_id = "c"\n', [], 1, "Can't read"),
    ],
    ids=["none", "unknown", "toml", "no-credentials"],
)
def test_mcp_saved_console_errors(
    config: str | None,
    args: list[str],
    code: int,
    message: str,
    tmp_path: Path,
    started: list[dict[str, Any]],
) -> None:
    if config == "saved":
        save_console("home", SavedConsole(api_key="key", console_id="c"), directory=tmp_path)
    elif config is not None:
        (tmp_path / "config.toml").write_text(config)
    result = CliRunner().invoke(cli, ["--config", str(tmp_path), "mcp", *args])
    assert result.exit_code == code, result.output
    assert message in result.output
    assert started == []


def test_mcp_http_ipv6(started: list[dict[str, Any]]) -> None:
    result = run("--http", "[::1]:9000", **CLOUD)
    assert result.exit_code == 0, result.output
    assert (started[0]["host"], started[0]["port"]) == ("::1", 9000)
    result = run("--http", "localhost", **CLOUD)
    assert "no authentication" not in result.output


def test_mcp_without_the_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    import builtins  # noqa: PLC0415

    real_import = builtins.__import__

    def without_fastmcp(name: str, *args: Any, **kwargs: Any) -> Any:
        if name == "siteline.mcp":
            raise ModuleNotFoundError("No module named 'fastmcp'", name="fastmcp")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", without_fastmcp)
    result = CliRunner().invoke(cli, ["--env", "mcp"], env=CLOUD)
    assert result.exit_code == 1
    assert 'pip install "siteline[mcp]"' in result.output
