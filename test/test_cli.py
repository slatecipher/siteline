import ssl
from collections.abc import Callable
from functools import partial
from pathlib import Path
from typing import Any

import httpx2
import pytest
from click.testing import CliRunner

import siteline._cli.cloud
import siteline._cli.setup
from siteline import ApiKey, UniFiNetwork, UniFiProtect, UniFiSiteManager, key_pin
from siteline._cli import cli
from siteline._cli.setup import _check, _check_site_manager  # pyright: ignore[reportPrivateUsage]
from siteline._cli.trust import common_name, fingerprint
from siteline.config import CloudConsole, LocalConsole, load_config

DATA = Path(__file__).resolve().parent / "data"
DER = __import__("ssl").PEM_cert_to_DER_cert((DATA / "console.pem").read_text())
type StartServer = Callable[[str, str], Any]


def test_help() -> None:
    result = CliRunner().invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "third-party client for UniFi's APIs" in result.output


def test_trust_prints_the_pin_and_sends_nothing(tls_server: StartServer) -> None:
    server = tls_server("console.pem", "console.key")
    result = CliRunner().invoke(cli, ["trust", "127.0.0.1", "--port", str(server.port)])
    assert result.exit_code == 0, result.output
    assert f"Key pin:      {key_pin(DER)}" in result.output
    assert "CN=unifi.local" in result.output
    assert "Expires:      2036-12-11" in result.output
    assert fingerprint(DER) in result.output
    assert server.connections() == [b""]


def test_trust_cant_reach_a_closed_port() -> None:
    import socket  # noqa: PLC0415

    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    result = CliRunner().invoke(cli, ["trust", "127.0.0.1", "--port", str(port)])
    assert result.exit_code == 1
    assert "Couldn't reach the console" in result.output


def test_common_name_of_a_bad_certificate() -> None:
    assert common_name(DER) == "unifi.local"
    assert common_name(b"\x30\x00") == "unknown"


def test_a_pin_mismatch_reads_well(monkeypatch: pytest.MonkeyPatch) -> None:
    import ssl  # noqa: PLC0415

    import siteline._cli.trust  # noqa: PLC0415

    def refuse(*args: object, **kwargs: object) -> bytes:
        raise ssl.SSLCertVerificationError(1, "bad key")

    monkeypatch.setattr(siteline._cli.trust, "fetch_certificate", refuse)
    result = CliRunner().invoke(cli, ["trust", "h"])
    assert "isn't trusted: bad key" in result.output


def test_python_m_siteline() -> None:
    import importlib.metadata  # noqa: PLC0415
    import subprocess  # noqa: PLC0415
    import sys  # noqa: PLC0415

    result = subprocess.run([sys.executable, "-m", "siteline", "--version"], capture_output=True, text=True, check=True)
    assert importlib.metadata.version("siteline") in result.stdout


# `siteline setup`


@pytest.fixture(autouse=True)
def account(monkeypatch: pytest.MonkeyPatch) -> Callable[..., None]:
    """Answer Site Manager's host list: a 403, until a test names hosts."""

    def answer(*hosts: dict[str, Any], status: int = 200) -> None:
        transport = httpx2.MockTransport(lambda request: httpx2.Response(status, json={"data": list(hosts)}))
        monkeypatch.setattr(siteline._cli.cloud, "UniFiSiteManager", partial(UniFiSiteManager, transport=transport))

    answer(status=403)
    return answer


def host(console_id: str, name: str | None, model: str | None = None, kind: str = "console") -> dict[str, Any]:
    state = None if name is None else {"name": name, "hardware": {"name": model} if model else None}
    return {"id": console_id, "type": kind, "owner": True, "reportedState": state}


def test_setup_lists_the_accounts_consoles(
    account: Callable[..., None], monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(siteline._cli.setup, "_check", lambda network, protect: None)
    account(
        host("A1:1", "Home", "UniFi Dream Machine SE"), host("B2:2", None), host("C3:3", "NAS", kind="network-server")
    )
    result = setup(tmp_path, "home", answers="cloud\nk\n3\n2\n")
    assert result.exit_code == 0, result.output
    assert "1. Home (UniFi Dream Machine SE)\n  2. B2:2\n  0. Another" in result.output
    assert "NAS" not in result.output
    home = load_config(directory=tmp_path).default
    assert isinstance(home, CloudConsole)
    assert home.console_id == "B2:2"
    account(host("A1:1", "Home"))
    for answers, console_id in [("y\ncloud\nk\n\n", "A1:1"), ("y\ncloud\nk\n0\nD4:4\n", "D4:4")]:
        result = setup(tmp_path, "home", answers=answers)
        assert result.exit_code == 0, result.output
        assert f'console_id = "{console_id}"' in (tmp_path / "config.toml").read_text()


def test_setup_asks_for_the_id_when_the_key_cant_list_consoles(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(siteline._cli.setup, "_check", lambda network, protect: None)
    result = setup(tmp_path, "home", answers="cloud\nk\nA1:1\n")
    assert result.exit_code == 0, result.output
    assert "Can't list your consoles: Site Manager answered 403." in result.output


def setup(directory: Path, *args: str, answers: str) -> Any:
    return CliRunner().invoke(cli, ["--config", str(directory), "setup", *args], input=answers)


def test_setup_saves_a_console_on_the_network(tls_server: StartServer, tmp_path: Path) -> None:
    server = tls_server("console.pem", "console.key")
    result = setup(tmp_path, "home", answers=f"local\n127.0.0.1\n{server.port}\ny\nthe-key\nn\n")
    assert result.exit_code == 0, result.output
    assert f"Key pin:      {key_pin(DER)}" in result.output
    assert "Connected to UniFi Network 10.0.0." in result.output
    assert "the-key" not in result.output
    home = load_config(directory=tmp_path).default
    assert isinstance(home, LocalConsole)
    assert (home.name, home.host, home.port, home.api_key) == ("home", "127.0.0.1", server.port, "the-key")
    assert f'key_pin = "{key_pin(DER)}"' in (tmp_path / "config.toml").read_text()
    # The certificate is fetched with nothing sent, then the key is checked.
    sent = server.connections(2)
    assert sent[0] == b""
    assert sent[1].startswith(b"GET /proxy/network/integration/v1/info")


def test_setup_asks_again_for_a_certificate_you_dont_recognize(tls_server: StartServer, tmp_path: Path) -> None:
    server = tls_server("console.pem", "console.key")
    port = server.port
    result = setup(tmp_path, "home", answers=f"local\n127.0.0.1\n{port}\nn\n127.0.0.1\n{port}\ny\nkey\nn\n")
    assert result.exit_code == 0, result.output
    assert result.output.count("Key pin:") == 2


def test_setup_adds_a_site_manager_key(
    tls_server: StartServer, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    problems = iter(["Site Manager refused the API key.", None])
    monkeypatch.setattr(siteline._cli.setup, "_check_site_manager", lambda connect: next(problems))
    port = tls_server("console.pem", "console.key").port
    result = setup(tmp_path, "home", answers=f"local\n127.0.0.1\n{port}\ny\nkey\ny\nwrong\nn\naccount-key\n")
    assert result.exit_code == 0, result.output
    assert "Site Manager refused the API key. Save it anyway?" in result.output
    assert "account-key" not in result.output
    home = load_config(directory=tmp_path).default
    assert isinstance(home, LocalConsole)
    assert (home.api_key, home.site_manager_key) == ("key", "account-key")


def test_setup_saves_a_cloud_console(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(siteline._cli.setup, "_check", lambda network, protect: None)
    result = setup(tmp_path, "office", answers="cloud\ncloud-key\n942A6FF6:123\n")
    assert result.exit_code == 0, result.output
    office = load_config(directory=tmp_path)["office"]
    assert isinstance(office, CloudConsole)
    assert (office.console_id, office.api_key) == ("942A6FF6:123", "cloud-key")


def test_setup_asks_for_a_name_and_whether_to_make_it_the_default(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(siteline._cli.setup, "_check", lambda network, protect: None)
    assert setup(tmp_path, answers="\ncloud\nk\nc1\n").exit_code == 0
    result = setup(tmp_path, answers="my office\noffice\ncloud\nk\nc2\ny\n")
    assert result.exit_code == 0, result.output
    assert "letters, digits" in result.output
    configs = load_config(directory=tmp_path)
    assert list(configs) == ["home", "office"]
    assert configs.default.name == "office"


def test_setup_asks_before_replacing_a_console(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(siteline._cli.setup, "_check", lambda network, protect: None)
    setup(tmp_path, "home", answers="cloud\nk\nc1\n")
    result = setup(tmp_path, "home", answers="n\n")
    assert result.exit_code == 1
    assert "Replace it?" in result.output


def test_setup_asks_again_for_a_bad_key_and_saves_one_that_fails_if_told(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(siteline._cli.setup, "_check", lambda network, protect: "The console refused the API key.")
    result = setup(tmp_path, "home", answers="cloud\nbad key\nk\nc1\nn\nk\nc1\ny\n")
    assert result.exit_code == 0, result.output
    assert "can't have" in result.output
    assert result.output.count("The console refused the API key. Save it anyway?") == 2
    assert load_config(directory=tmp_path).default.api_key == "k"


@pytest.mark.parametrize(
    ("args", "message"),
    [
        (["--env", "setup", "home"], "setup saves consoles: leave out --env"),
        (["--env", "--config", "x", "setup"], "leave out --config"),
        (["setup", "my home"], "letters, digits"),
    ],
)
def test_setup_usage_errors(args: list[str], message: str) -> None:
    result = CliRunner().invoke(cli, args)
    assert result.exit_code == 2
    assert message in result.output


def test_setup_with_a_broken_config(tmp_path: Path) -> None:
    (tmp_path / "config.toml").write_text("[home")
    result = setup(tmp_path, "home", answers="")
    assert result.exit_code == 1
    assert "isn't valid TOML" in result.output


def info(status: int = 200, body: object = None, error: Exception | None = None) -> Callable[[], UniFiNetwork]:
    def handler(request: httpx2.Request) -> httpx2.Response:
        if error is not None:
            raise error
        return httpx2.Response(status, json={"applicationVersion": "10.0.0"} if body is None else body)

    transport = httpx2.MockTransport(handler)
    return partial(UniFiNetwork.local, "192.0.2.1", auth=ApiKey("k"), transport=transport)


@pytest.mark.parametrize(
    ("connect", "problem"),
    [
        (info(), None),
        (info(401, {}), "The console refused the API key."),
        (info(500, {}), "The console answered 500."),
        (info(error=httpx2.ConnectError("refused")), "Couldn't reach the console: refused."),
        (info(error=httpx2.ReadTimeout("")), "Couldn't reach the console: ReadTimeout."),
        (info(error=ssl.SSLCertVerificationError(1, "bad key")), "isn't trusted"),
        (info(body={"other": 1}), "It doesn't answer as UniFi Network does."),
        (partial(UniFiNetwork.cloud, "a/b", auth=ApiKey("k")), "Not a console ID"),
    ],
    ids=["ok", "401", "500", "unreachable", "timeout", "certificate", "not-unifi", "console-id"],
)
def test_the_check_says_what_went_wrong(connect: Callable[[], UniFiNetwork], problem: str | None) -> None:
    result = _check(connect, protect(404))
    if problem is None:
        assert result is None
    else:
        assert result is not None
        assert problem in result


def protect(status: int = 200) -> Callable[[], UniFiProtect]:
    transport = httpx2.MockTransport(lambda request: httpx2.Response(status, json={"applicationVersion": "7.4.119"}))
    return partial(UniFiProtect.local, "192.0.2.1", auth=ApiKey("k"), transport=transport)


def web_page() -> UniFiNetwork:
    transport = httpx2.MockTransport(lambda request: httpx2.Response(200, html="<title>UniFi OS</title>"))
    return UniFiNetwork.local("192.0.2.1", auth=ApiKey("k"), transport=transport)


@pytest.mark.parametrize(
    "network", [info(404, {}), info(body={"other": 1}), web_page], ids=["404", "not-network", "web-page"]
)
def test_the_check_accepts_a_console_with_only_protect(
    network: Callable[[], UniFiNetwork], capsys: pytest.CaptureFixture[str]
) -> None:
    assert _check(network, protect()) is None
    assert "Connected to UniFi Protect 7.4.119." in capsys.readouterr().out


def test_the_check_doesnt_try_protect_on_a_console_it_cant_reach() -> None:
    def unused() -> UniFiProtect:
        raise AssertionError

    assert _check(info(error=httpx2.ConnectError("refused")), unused) == "Couldn't reach the console: refused."


def whoami(status: int = 200, *, allowed: bool = True, surface: str = "site-manager") -> Callable[[], UniFiSiteManager]:
    reach = [{"surface": surface, "allowed": allowed, "reason": "no grant"}]
    body = {"data": {"key": {"id": "k", "type": "SITE_MANAGER"}, "keyGrants": [], "reach": reach}}
    transport = httpx2.MockTransport(lambda request: httpx2.Response(status, json=body if status == 200 else {}))
    return partial(UniFiSiteManager, auth=ApiKey("k"), retry=None, transport=transport)


@pytest.mark.parametrize(
    ("connect", "problem"),
    [
        (whoami(), None),
        (whoami(401), "Site Manager refused the API key."),
        (whoami(500), "Site Manager answered 500."),
        (whoami(allowed=False), "The key can't read Site Manager: no grant."),
        (whoami(surface="mobility"), "The key can't read Site Manager: it has no such grant."),
    ],
    ids=["ok", "refused", "error", "not-allowed", "no-grant"],
)
def test_the_site_manager_check_says_what_went_wrong(
    connect: Callable[[], UniFiSiteManager], problem: str | None
) -> None:
    assert _check_site_manager(connect) == problem
