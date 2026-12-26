"""Saved consoles: where they're kept, and loading and saving them."""

import os
import re
import ssl
import tomllib
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import tomli_w
from dotenv import dotenv_values

from siteline._tls import console_certificate, console_key

CONFIG_FILE = "config.toml"
CREDENTIALS_FILE = "credentials.toml"
# The variable that chooses the folder, before `$XDG_CONFIG_HOME`.
CONFIG_DIR_VARIABLE = "SITELINE_CONFIG_DIR"
# The top-level key of config.toml that names the default console.
DEFAULT_KEY = "default"
# The variables `load_env()` reads, as `--env` and `--env-file` do.
HOST_VARIABLE = "UNIFI_HOST"
PORT_VARIABLE = "UNIFI_PORT"
KEY_PIN_VARIABLE = "UNIFI_KEY_PIN"
CLOUD_VARIABLE = "UNIFI_CLOUD_ID"
API_KEY_VARIABLE = "UNIFI_API_KEY"
SITE_MANAGER_KEY_VARIABLE = "UNIFI_SITE_MANAGER_KEY"
# The name of the environment's console, in messages and its `name`.
ENV_NAME = "env"
# A console's ID in Site Manager: its hardware ID, a colon and a number.
_CONSOLE_ID = re.compile(r"[0-9A-Fa-f]+:[0-9]+")
_NAME = re.compile(r"[A-Za-z0-9_-]+")
_HEADER = "# The consoles siteline loads. Their API keys are in credentials.toml.\n"
_CREDENTIALS_HEADER = "# The API keys of the consoles in config.toml. Keep this file to yourself.\n"


@dataclass(frozen=True, kw_only=True)
class LocalConsole:
    """A saved console on your network, ready to connect to.

    Attributes:
        name: Its name in the saved files, such as `home`.
        host: Its address or name, such as `192.168.1.1`.
        port: Its HTTPS port, usually 443.
        api_key: Its API key, left out of the `repr`.
        verify: An `ssl.SSLContext` that trusts its certificate, by the key
            pin or the certificate file saved for it, for a client's
            `verify=`.
        site_manager_key: A Site Manager API key saved with it, for its
            account, or `None`. Left out of the `repr`.
    """

    name: str
    host: str
    port: int
    api_key: str = field(repr=False)
    verify: ssl.SSLContext = field(repr=False)
    site_manager_key: str | None = field(default=None, repr=False)


@dataclass(frozen=True, kw_only=True)
class CloudConsole:
    """A saved console reached through Ubiquiti's cloud connector.

    Attributes:
        name: Its name in the saved files, such as `office`.
        console_id: Its ID in Site Manager, such as `942A6FF6...:1234567890`.
        api_key: The Site Manager API key, left out of the `repr`.
    """

    name: str
    console_id: str
    api_key: str = field(repr=False)


type ConsoleConfig = LocalConsole | CloudConsole


@dataclass(frozen=True, kw_only=True)
class SavedConsole:
    """A console to save: on your network or through the cloud, and its key.

    Give `host` with `key_pin` or `certificate` for a console on your
    network, or `console_id` for one through the cloud. A relative
    `certificate` is read relative to the folder of the saved files. A
    console on your network can have a `site_manager_key` too: one through
    the cloud has a Site Manager key as its `api_key`.
    """

    api_key: str = field(repr=False)
    host: str | None = None
    port: int = 443
    key_pin: str | None = None
    certificate: Path | None = None
    console_id: str | None = None
    site_manager_key: str | None = field(default=None, repr=False)


class ConsoleConfigs(Mapping[str, ConsoleConfig]):
    """The saved consoles, by name, and which one is the default.

    It's a mapping, so `configs["office"]` is the console named `office`,
    and iterating over it yields the names.
    """

    def __init__(self, consoles: Mapping[str, ConsoleConfig], default: str) -> None:
        self._consoles = dict(consoles)
        self._default = default

    @property
    def default(self) -> ConsoleConfig:
        """The default console: the one `siteline mcp` serves."""
        return self._consoles[self._default]

    def __getitem__(self, name: str) -> ConsoleConfig:
        return self._consoles[name]

    def __iter__(self) -> Iterator[str]:
        return iter(self._consoles)

    def __len__(self) -> int:
        return len(self._consoles)

    def __repr__(self) -> str:
        return f"ConsoleConfigs({list(self._consoles)!r}, default={self._default!r})"


def load_config(*, directory: Path | None = None) -> ConsoleConfigs:
    """Load the saved consoles, by name, and which one is the default.

    It reads each console's address and certificate check from `config.toml`,
    and its API key from the section of the same name in `credentials.toml`,
    in `directory`, or else in `$SITELINE_CONFIG_DIR`,
    `$XDG_CONFIG_HOME/siteline` or `~/.config/siteline`, the first set. It
    reads only those files: `UNIFI_API_KEY` and the other variables in the
    environment don't count. Every console is checked: one with a wrong value
    raises, rather than being skipped.

    Args:
        directory: The folder of the saved files, in place of the default.

    Raises:
        FileNotFoundError: If `config.toml`, `credentials.toml` or a
            certificate file is missing.
        ValueError: If a file isn't valid TOML, `config.toml` has no console,
            a wrong value or a `default` that names no console, or a console
            has no API key.
    """
    directory = directory or default_dir()
    config_file = directory / CONFIG_FILE
    credentials_file = directory / CREDENTIALS_FILE
    config = _load_toml(config_file)
    credentials = _load_toml(credentials_file)

    names = [name for name, value in config.items() if isinstance(value, dict)]
    if not names:
        raise ValueError(f"{config_file} has no console: save one with `siteline setup`.")
    files = _Files(config_file, credentials_file, credentials)
    consoles = {name: _console(name, cast("dict[str, object]", config[name]), files) for name in names}
    default = config.get(DEFAULT_KEY, names[0] if len(names) == 1 else None)
    if not isinstance(default, str) or default not in consoles:
        raise ValueError(f"{DEFAULT_KEY} in {config_file} must name one of its consoles: {', '.join(names)}.")
    return ConsoleConfigs(consoles, default)


def load_env(*, env_file: Path | str | None = None) -> ConsoleConfig:
    """Load the console the environment names, as `siteline --env` does.

    `UNIFI_HOST` names a console on your network, with `UNIFI_KEY_PIN`, and
    `UNIFI_PORT` if it isn't 443. `UNIFI_CLOUD_ID` names one reached through
    the cloud, by its ID, not its name: only the `siteline` command looks a
    name up. Either needs `UNIFI_API_KEY`. A console on your
    network takes `UNIFI_SITE_MANAGER_KEY` too, as its `site_manager_key`.
    An empty variable counts as not set. It never reads the saved files, and
    sends nothing.

    Args:
        env_file: A `.env` file to read the variables from too. Those already
            set win over the file's, whose values are read as written, without
            `${...}` expansion. The environment stays as it was.

    Raises:
        FileNotFoundError: If `env_file` is missing.
        ValueError: If a variable is missing or wrong, naming it.
    """
    variable = env_variables(env_file)
    host, console_id = variable(HOST_VARIABLE), variable(CLOUD_VARIABLE)
    if (host is None) == (console_id is None):
        raise ValueError(
            f"Set one of {HOST_VARIABLE}, the address of a console on your network, and {CLOUD_VARIABLE}, a "
            "console's ID in Site Manager."
        )
    api_key = variable(API_KEY_VARIABLE)
    if api_key is None:
        raise ValueError(f"Set {API_KEY_VARIABLE} to the console's API key.")
    if console_id is not None:
        if not is_console_id(console_id):
            raise ValueError(
                f"{CLOUD_VARIABLE} must be the console's ID in Site Manager, such as 942A6FF6...:1234567890. Only the "
                "`siteline` command takes a name."
            )
        return CloudConsole(name=ENV_NAME, console_id=console_id, api_key=api_key)
    port = variable(PORT_VARIABLE) or "443"
    if not (port.isascii() and port.isdigit()) or not 1 <= int(port) <= 65535:
        raise ValueError(f"{PORT_VARIABLE} must be a number from 1 to 65535.")
    pin = variable(KEY_PIN_VARIABLE)
    if pin is None:
        raise ValueError(f"Set {KEY_PIN_VARIABLE} to the console's key pin, which `siteline trust {host}` prints.")
    try:
        verify = console_key(pin)
    except ValueError as error:
        raise ValueError(f"{KEY_PIN_VARIABLE}: {error}") from error
    return LocalConsole(
        name=ENV_NAME,
        host=(host or "").strip("[]"),
        port=int(port),
        api_key=api_key,
        verify=verify,
        site_manager_key=variable(SITE_MANAGER_KEY_VARIABLE),
    )


def is_console_id(value: str) -> bool:
    """Whether `value` is a console's ID in Site Manager, not its name."""
    return bool(_CONSOLE_ID.fullmatch(value))


def env_variables(env_file: Path | str | None = None) -> Callable[[str], str | None]:
    """Return a lookup of variables: the environment's, then `env_file`'s.

    One that's empty, or only spaces, counts as not set, as an MCP client's
    settings or Docker Compose pass a variable left out.

    Raises:
        FileNotFoundError: If `env_file` is missing.
    """
    from_file: dict[str, str | None] = {}
    if env_file is not None:
        # Opened here, as python-dotenv takes a missing file for an empty one.
        with Path(env_file).open(encoding="utf-8") as file:
            from_file = dotenv_values(stream=file, interpolate=False)

    def variable(name: str) -> str | None:
        values = (os.environ.get(name), from_file.get(name))
        return next((value.strip() for value in values if value and value.strip()), None)

    return variable


@dataclass(frozen=True)
class _Files:
    """The saved files, for reading a console and naming them in errors."""

    config: Path
    credentials: Path
    keys: dict[str, Any]


def _console(name: str, settings: dict[str, object], files: _Files) -> ConsoleConfig:
    """Read one console's section, and its key from the credentials."""
    where = f"[{name}] of {files.config}"
    if not is_name(name):
        raise ValueError(f"{where}: a console's name has only letters, digits, - and _.")
    keys = _section(files.keys, name) or {}
    api_key = keys.get("api_key")
    if not isinstance(api_key, str) or not api_key.strip():
        raise ValueError(f'api_key in [{name}] of {files.credentials} must be set, such as api_key = "...".')
    console_id = settings.get("console_id")
    if console_id is not None:
        if not isinstance(console_id, str) or not console_id or "/" in console_id:
            raise ValueError(f"console_id in {where} must be the console's ID in Site Manager.")
        if settings.keys() & {"host", "key_pin", "certificate"}:
            raise ValueError(f"{where} has a console_id, so it's reached through the cloud: leave out its host.")
        return CloudConsole(name=name, console_id=console_id, api_key=api_key)
    site_manager_key = keys.get("site_manager_key")
    if site_manager_key is not None and (not isinstance(site_manager_key, str) or not site_manager_key.strip()):
        raise ValueError(f"site_manager_key in [{name}] of {files.credentials} must be a key, or left out.")
    host, port = settings.get("host"), settings.get("port", 443)
    if not isinstance(host, str) or not host:
        raise ValueError(f"{where} needs a host, for a console on your network, or a console_id.")
    if not isinstance(port, int) or isinstance(port, bool) or not 1 <= port <= 65535:
        raise ValueError(f"port in {where} must be a number from 1 to 65535.")
    return LocalConsole(
        name=name,
        host=host,
        port=port,
        api_key=api_key,
        verify=_verify(settings, where, files.config.parent),
        site_manager_key=site_manager_key,
    )


def _verify(settings: dict[str, object], where: str, directory: Path) -> ssl.SSLContext:
    """Return the check of a console's certificate: its key pin, or the file."""
    key_pin, certificate = settings.get("key_pin"), settings.get("certificate")
    if (key_pin is None) == (certificate is None):
        raise ValueError(
            f"{where} needs one of key_pin, which `siteline trust HOST` prints, and certificate, the console's "
            "certificate file."
        )
    if key_pin is not None:
        if not isinstance(key_pin, str):
            raise ValueError(f"key_pin in {where} must be a string.")
        try:
            return console_key(key_pin)
        except ValueError as error:
            raise ValueError(f"key_pin in {where}: {error}") from None
    if not isinstance(certificate, str) or not certificate:
        raise ValueError(f"certificate in {where} must be the path of the console's certificate file.")
    # A relative path is relative to the folder of the saved files.
    path = directory / Path(certificate).expanduser()
    try:
        return console_certificate(path)
    except ssl.SSLError as error:
        raise ValueError(f"certificate in {where}: can't load {path}: {error.reason}.") from None


def save_console(
    name: str, console: SavedConsole, *, make_default: bool = False, directory: Path | None = None
) -> None:
    """Save a console under `name`, in place of any saved with that name.

    It writes `config.toml` and `credentials.toml` in `directory`, or else
    `default_dir()`, as `load_config()` reads them, keeping the other
    consoles. The first console saved is the default, and `make_default`
    makes this one the default. It creates the folder if need be, readable
    only by you, and writes the files the same way, each replaced in one
    step, so none is ever half-written.

    Raises:
        ValueError: If `name` isn't a console's name, or a saved file isn't
            valid TOML.
    """
    if not is_name(name):
        raise ValueError(f"A console's name has only letters, digits, - and _, and isn't {DEFAULT_KEY}: {name!r}.")
    directory = directory or default_dir()
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    config_file, credentials_file = directory / CONFIG_FILE, directory / CREDENTIALS_FILE
    config = _load_toml(config_file) if config_file.exists() else {}
    credentials = _load_toml(credentials_file) if credentials_file.exists() else {}
    credentials[name] = {"api_key": console.api_key}
    if console.site_manager_key is not None:
        credentials[name]["site_manager_key"] = console.site_manager_key
    config[name] = _settings(console)
    if make_default or not isinstance(config.get(DEFAULT_KEY), str):
        config[DEFAULT_KEY] = name
    # The keys first, so config.toml never names a console without one.
    _write_private(credentials_file, text=f"{_CREDENTIALS_HEADER}\n{tomli_w.dumps(credentials)}")
    _write_private(config_file, text=f"{_HEADER}\n{tomli_w.dumps(config)}")


def is_name(name: str) -> bool:
    """Whether `name` can name a console: letters, digits, - and _."""
    return bool(_NAME.fullmatch(name)) and name != DEFAULT_KEY


def console_names(directory: Path) -> list[str]:
    """Return the names of the consoles saved in `directory`, if any.

    Raises:
        ValueError: If `config.toml` isn't valid TOML.
    """
    path = directory / CONFIG_FILE
    if not path.exists():
        return []
    return [name for name, value in _load_toml(path).items() if isinstance(value, dict)]


def _settings(console: SavedConsole) -> dict[str, object]:
    if console.console_id is not None:
        return {"console_id": console.console_id}
    settings: dict[str, object] = {"host": console.host}
    if console.port != 443:
        settings["port"] = console.port
    if console.key_pin is not None:
        settings["key_pin"] = console.key_pin
    if console.certificate is not None:
        # TOML has no path type.
        settings["certificate"] = str(console.certificate)
    return settings


def default_dir() -> Path:
    """Return the folder the saved consoles are in.

    It's `$SITELINE_CONFIG_DIR` when that's set, else
    `$XDG_CONFIG_HOME/siteline` when that's an absolute path, else
    `~/.config/siteline`.
    """
    chosen = os.environ.get(CONFIG_DIR_VARIABLE, "")
    if chosen:
        # As given: a relative path is relative to the working folder.
        return Path(chosen).expanduser()
    # The XDG Base Directory spec ignores an empty or relative path.
    base = os.environ.get("XDG_CONFIG_HOME", "")
    if not os.path.isabs(base):
        return Path.home() / ".config" / "siteline"
    return Path(base) / "siteline"


def _section(data: dict[str, Any], name: str) -> dict[str, object] | None:
    """Return the `[name]` section of parsed TOML, or `None` if it has none."""
    section: object = data.get(name)
    # A TOML section's keys are strings, which pyright can't know.
    return cast("dict[str, object]", section) if isinstance(section, dict) else None


def _load_toml(path: Path) -> dict[str, Any]:
    with path.open("rb") as file:
        try:
            return tomllib.load(file)
        except tomllib.TOMLDecodeError as error:
            raise ValueError(f"{path} isn't valid TOML: {error}") from error


def _write_private(path: Path, *, text: str) -> None:
    """Write a file only its owner can read, replacing `path` in one step.

    It writes a new file, created with those permissions, and renames it over
    `path`, so the file is never half-written, nor readable by others even for
    a moment. A failed write leaves `path` as it was.
    """
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.unlink(missing_ok=True)
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with open(descriptor, "w", encoding="utf-8") as file:
            file.write(text)
        os.replace(temporary, path)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
