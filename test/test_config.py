import dataclasses
import os
import shutil
import ssl
from pathlib import Path

import httpx2
import pytest

from siteline import AsyncUniFiNetwork, UniFiNetwork
from siteline._config import (
    CONFIG_FILE,
    CREDENTIALS_FILE,
    SavedConsole,
    console_names,
    default_dir,
    is_name,
    save_console,
)
from siteline.config import CloudConsole, ConsoleConfigs, LocalConsole, load_config

DATA = Path(__file__).resolve().parent / "data"
PIN = "F8JxcvZj+wRNxMOLik1rylrmELnrr7dOu68PFy7o5as="
HOME = SavedConsole(api_key="home-key", host="192.168.1.1", key_pin=PIN)
OFFICE = SavedConsole(api_key="office-key", console_id="942A6FF6:123")


def write(directory: Path, config: str, credentials: str = "") -> None:
    (directory / CONFIG_FILE).write_text(config)
    (directory / CREDENTIALS_FILE).write_text(credentials)


def test_a_saved_console_loads(tmp_path: Path) -> None:
    save_console("home", HOME, directory=tmp_path)
    configs = load_config(directory=tmp_path)
    home = configs.default
    assert isinstance(home, LocalConsole)
    assert (home.name, home.host, home.port, home.api_key) == ("home", "192.168.1.1", 443, "home-key")
    assert isinstance(home.verify, ssl.SSLContext)
    assert list(configs) == ["home"]
    assert len(configs) == 1


def test_a_site_manager_key_is_saved_with_a_console(tmp_path: Path) -> None:
    save_console("home", dataclasses.replace(HOME, site_manager_key="account-key"), directory=tmp_path)
    save_console("cabin", HOME, directory=tmp_path)
    configs = load_config(directory=tmp_path)
    home, cabin = configs["home"], configs["cabin"]
    assert isinstance(home, LocalConsole)
    assert isinstance(cabin, LocalConsole)
    assert (home.site_manager_key, cabin.site_manager_key) == ("account-key", None)
    assert "account-key" not in repr(home)
    assert "account-key" not in (tmp_path / "config.toml").read_text()


def test_the_first_console_saved_is_the_default(tmp_path: Path) -> None:
    save_console("home", HOME, directory=tmp_path)
    save_console("office", OFFICE, directory=tmp_path)
    configs = load_config(directory=tmp_path)
    assert configs.default.name == "home"
    office = configs["office"]
    assert isinstance(office, CloudConsole)
    assert (office.console_id, office.api_key) == ("942A6FF6:123", "office-key")
    assert repr(configs) == "ConsoleConfigs(['home', 'office'], default='home')"


def test_make_default(tmp_path: Path) -> None:
    save_console("home", HOME, directory=tmp_path)
    save_console("office", OFFICE, make_default=True, directory=tmp_path)
    assert load_config(directory=tmp_path).default.name == "office"


def test_saving_a_name_again_replaces_it_and_keeps_the_others(tmp_path: Path) -> None:
    save_console("home", HOME, directory=tmp_path)
    save_console("office", OFFICE, directory=tmp_path)
    save_console("home", SavedConsole(api_key="new-key", host="10.0.0.1", port=8443, key_pin=PIN), directory=tmp_path)
    configs = load_config(directory=tmp_path)
    home = configs["home"]
    assert isinstance(home, LocalConsole)
    assert (home.host, home.port, home.api_key) == ("10.0.0.1", 8443, "new-key")
    assert configs["office"].api_key == "office-key"
    assert console_names(tmp_path) == ["home", "office"]


def test_the_key_is_only_in_the_credentials_and_out_of_the_repr(tmp_path: Path) -> None:
    save_console("home", HOME, directory=tmp_path)
    assert "home-key" not in (tmp_path / CONFIG_FILE).read_text()
    assert "home-key" in (tmp_path / CREDENTIALS_FILE).read_text()
    assert "home-key" not in repr(load_config(directory=tmp_path).default)
    assert "home-key" not in repr(HOME)


def test_the_files_are_only_yours(tmp_path: Path) -> None:
    directory = tmp_path / "siteline"
    save_console("home", HOME, directory=directory)
    assert os.stat(directory).st_mode & 0o777 == 0o700
    for name in (CONFIG_FILE, CREDENTIALS_FILE):
        assert os.stat(directory / name).st_mode & 0o777 == 0o600


def test_a_failed_write_leaves_the_file_as_it_was(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    save_console("home", HOME, directory=tmp_path)
    before = (tmp_path / CREDENTIALS_FILE).read_text()

    def fail(source: object, target: object) -> None:
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError, match="disk full"):
        save_console("office", OFFICE, directory=tmp_path)
    assert (tmp_path / CREDENTIALS_FILE).read_text() == before
    assert sorted(path.name for path in tmp_path.iterdir()) == [CONFIG_FILE, CREDENTIALS_FILE]


def test_port_443_is_left_out(tmp_path: Path) -> None:
    save_console("home", HOME, directory=tmp_path)
    assert "port" not in (tmp_path / CONFIG_FILE).read_text()


def test_a_certificate_file_relative_to_the_folder(tmp_path: Path) -> None:
    shutil.copy(DATA / "console.pem", tmp_path / "console.pem")
    save_console("home", SavedConsole(api_key="key", host="h", certificate=Path("console.pem")), directory=tmp_path)
    home = load_config(directory=tmp_path).default
    assert isinstance(home, LocalConsole)
    assert isinstance(home.verify, ssl.SSLContext)


def test_one_console_without_a_default_is_the_default(tmp_path: Path) -> None:
    write(tmp_path, f'[home]\nhost = "h"\nkey_pin = "{PIN}"\n', '[home]\napi_key = "k"\n')
    assert load_config(directory=tmp_path).default.name == "home"


@pytest.mark.parametrize("name", ["", "default", "my home", "home/1"])
def test_a_bad_name_is_refused(name: str, tmp_path: Path) -> None:
    assert not is_name(name)
    with pytest.raises(ValueError, match="letters, digits"):
        save_console(name, HOME, directory=tmp_path)


KEY = '[home]\napi_key = "k"\n'


@pytest.mark.parametrize(
    ("config", "credentials", "message"),
    [
        ("[home", KEY, "isn't valid TOML"),
        ('default = "home"\n', KEY, "has no console"),
        (f'[home]\nhost = "h"\nkey_pin = "{PIN}"\n', "", r"api_key in \[home\]"),
        (f'[home]\nhost = "h"\nkey_pin = "{PIN}"\n', '[home]\napi_key = " "\n', r"api_key in \[home\]"),
        (
            f'[home]\nhost = "h"\nkey_pin = "{PIN}"\n',
            KEY + 'site_manager_key = ""\n',
            r"site_manager_key in \[home\]",
        ),
        (f'["my home"]\nhost = "h"\nkey_pin = "{PIN}"\n', '["my home"]\napi_key = "k"\n', "letters, digits"),
        ('[home]\nconsole_id = "a/b"\n', KEY, r"console_id in \[home\]"),
        ('[home]\nconsole_id = "c"\nhost = "h"\n', KEY, "leave out its host"),
        ("[home]\nport = 443\n", KEY, "needs a host"),
        (f'[home]\nhost = "h"\nport = 0\nkey_pin = "{PIN}"\n', KEY, r"port in \[home\]"),
        (f'[home]\nhost = "h"\nport = true\nkey_pin = "{PIN}"\n', KEY, r"port in \[home\]"),
        ('[home]\nhost = "h"\n', KEY, "needs one of key_pin"),
        (f'[home]\nhost = "h"\nkey_pin = "{PIN}"\ncertificate = "c.pem"\n', KEY, "needs one of key_pin"),
        ('[home]\nhost = "h"\nkey_pin = 1\n', KEY, r"key_pin in \[home\] of .* must be a string"),
        ('[home]\nhost = "h"\nkey_pin = "nope"\n', KEY, "Not a SHA-256 key pin"),
        ('[home]\nhost = "h"\ncertificate = 1\n', KEY, "certificate in"),
        ('[home]\nhost = "h"\ncertificate = "console.key"\n', KEY, "can't load"),
        (f'default = "away"\n[home]\nhost = "h"\nkey_pin = "{PIN}"\n', KEY, "default in .* must name one"),
        (
            f'[home]\nhost = "h"\nkey_pin = "{PIN}"\n[office]\nconsole_id = "c"\n',
            KEY + '[office]\napi_key = "k"\n',
            "default in .* must name one of its consoles: home, office",
        ),
    ],
    ids=[
        "toml",
        "no-console",
        "no-key",
        "blank-key",
        "blank-site-manager-key",
        "name",
        "console-id",
        "cloud-and-host",
        "no-host",
        "port",
        "port-bool",
        "no-check",
        "two-checks",
        "pin-type",
        "pin",
        "certificate-type",
        "certificate",
        "default",
        "no-default",
    ],
)
def test_a_wrong_file_says_what_to_fix(config: str, credentials: str, message: str, tmp_path: Path) -> None:
    shutil.copy(DATA / "console.key", tmp_path / "console.key")
    write(tmp_path, config, credentials)
    with pytest.raises(ValueError, match=message):
        load_config(directory=tmp_path)


def test_a_missing_file(tmp_path: Path) -> None:
    (tmp_path / CONFIG_FILE).write_text(f'[home]\nhost = "h"\nkey_pin = "{PIN}"\n')
    with pytest.raises(FileNotFoundError):
        load_config(directory=tmp_path)
    assert console_names(tmp_path / "none") == []


def test_the_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("XDG_CONFIG_HOME")
    assert default_dir() == tmp_path / "home" / ".config" / "siteline"
    monkeypatch.setenv("XDG_CONFIG_HOME", "relative")
    assert default_dir() == tmp_path / "home" / ".config" / "siteline"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg"))
    assert default_dir() == tmp_path / "xdg" / "siteline"
    monkeypatch.setenv("SITELINE_CONFIG_DIR", str(tmp_path / "mine"))
    assert default_dir() == tmp_path / "mine"


def test_load_config_reads_the_default_folder(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("SITELINE_CONFIG_DIR", str(tmp_path))
    save_console("home", HOME)
    configs = load_config()
    assert isinstance(configs, ConsoleConfigs)
    assert configs.default.name == "home"


# `UniFiNetwork.from_config`


def saved(directory: Path) -> Path:
    save_console("home", HOME, directory=directory)
    save_console("office", OFFICE, directory=directory)
    return directory


def test_from_config_builds_the_default_console(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SITELINE_CONFIG_DIR", str(saved(tmp_path)))
    sent: list[httpx2.Request] = []
    transport = httpx2.MockTransport(lambda r: sent.append(r) or httpx2.Response(200, json={"applicationVersion": "1"}))
    with UniFiNetwork.from_config(transport=transport) as api:
        api.info.get()
    assert str(sent[0].url) == "https://192.168.1.1/proxy/network/integration/v1/info"
    assert sent[0].headers["X-API-KEY"] == "home-key"


def test_from_config_by_name_or_loaded(tmp_path: Path) -> None:
    saved(tmp_path)
    by_name = UniFiNetwork.from_config("office", directory=tmp_path)
    loaded = UniFiNetwork.from_config(load_config(directory=tmp_path)["office"])
    for api in (by_name, loaded):
        with api:
            assert str(api.base_url).startswith("https://api.ui.com/v1/connector/consoles/942A6FF6:123/")


def test_from_config_with_a_name_not_saved(tmp_path: Path) -> None:
    with pytest.raises(KeyError, match="No console named away is saved. The saved ones are home, office"):
        UniFiNetwork.from_config("away", directory=saved(tmp_path))


@pytest.mark.anyio
async def test_async_from_config(tmp_path: Path) -> None:
    async with AsyncUniFiNetwork.from_config(directory=saved(tmp_path)) as api:
        assert str(api.base_url) == "https://192.168.1.1/proxy/network/integration/v1/"
