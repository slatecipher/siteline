"""`load_env()`: the console the environment names."""

import ssl
from pathlib import Path

import pytest

import siteline
from siteline import UniFiNetwork
from siteline.config import CloudConsole, LocalConsole, load_env

PEM = Path(__file__).parent / "data" / "console.pem"
PIN = siteline.key_pin(ssl.PEM_cert_to_DER_cert(PEM.read_text()))
LOCAL = {"UNIFI_HOST": "192.0.2.1", "UNIFI_API_KEY": "key", "UNIFI_KEY_PIN": PIN}
CLOUD = {"UNIFI_CLOUD_ID": "abc:1", "UNIFI_API_KEY": "key"}


def set_all(monkeypatch: pytest.MonkeyPatch, variables: dict[str, str]) -> None:
    for name, value in variables.items():
        monkeypatch.setenv(name, value)


def test_a_console_on_the_network(monkeypatch: pytest.MonkeyPatch) -> None:
    set_all(monkeypatch, {**LOCAL, "UNIFI_PORT": "8443", "UNIFI_SITE_MANAGER_KEY": "account-key"})
    console = load_env()
    assert isinstance(console, LocalConsole)
    assert (console.host, console.port, console.api_key) == ("192.0.2.1", 8443, "key")
    assert console.site_manager_key == "account-key"
    assert "key" not in repr(console).replace("api_key", "")
    with UniFiNetwork.from_config(console) as api:
        assert str(api.base_url) == "https://192.0.2.1:8443/proxy/network/integration/v1/"


def test_a_console_through_the_cloud(monkeypatch: pytest.MonkeyPatch) -> None:
    set_all(monkeypatch, CLOUD)
    assert load_env() == CloudConsole(name="env", console_id="abc:1", api_key="key")


@pytest.mark.parametrize("empty", ["", " "])
def test_an_empty_variable_is_not_set(empty: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    set_all(monkeypatch, {**CLOUD, "UNIFI_HOST": empty, "UNIFI_KEY_PIN": empty, "UNIFI_PORT": empty})
    assert isinstance(load_env(), CloudConsole)
    monkeypatch.setenv("UNIFI_API_KEY", empty)
    (tmp_path / ".env").write_text("UNIFI_API_KEY=file-key\n")
    assert load_env(env_file=tmp_path / ".env").api_key == "file-key"


def test_a_file_is_read_as_written_and_the_environment_wins(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    file = tmp_path / ".env"
    file.write_text("UNIFI_CLOUD_ID=fade:1\nUNIFI_API_KEY=a${HOME}b\n")
    monkeypatch.setenv("UNIFI_CLOUD_ID", "abc:1")
    assert load_env(env_file=str(file)) == CloudConsole(name="env", console_id="abc:1", api_key="a${HOME}b")
    with pytest.raises(FileNotFoundError):
        load_env(env_file=tmp_path / "missing")


@pytest.mark.parametrize(
    ("variables", "message"),
    [
        pytest.param({"UNIFI_API_KEY": "key"}, "Set one of UNIFI_HOST", id="no console"),
        pytest.param({**LOCAL, **CLOUD}, "Set one of UNIFI_HOST", id="two consoles"),
        pytest.param({"UNIFI_CLOUD_ID": "c"}, "Set UNIFI_API_KEY", id="no key"),
        pytest.param({**CLOUD, "UNIFI_CLOUD_ID": "Home"}, "Only the `siteline` command takes a name", id="a name"),
        pytest.param({**LOCAL, "UNIFI_KEY_PIN": ""}, "siteline trust 192.0.2.1", id="no pin"),
        pytest.param({**LOCAL, "UNIFI_KEY_PIN": "nope"}, "UNIFI_KEY_PIN: Not a SHA-256 key pin", id="a bad pin"),
        pytest.param({**LOCAL, "UNIFI_PORT": "70000"}, "UNIFI_PORT must be a number", id="a bad port"),
    ],
)
def test_a_wrong_variable_is_named(variables: dict[str, str], message: str, monkeypatch: pytest.MonkeyPatch) -> None:
    set_all(monkeypatch, variables)
    with pytest.raises(ValueError, match=message):
        load_env()
