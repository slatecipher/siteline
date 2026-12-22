"""`siteline setup`, which saves a console to use.

It saves a console by name, on your network or through the cloud, which
`siteline.config.load_config()` loads and `siteline mcp` serves.
"""

import ssl
from collections.abc import Callable
from functools import partial

import click
from httpx2 import HTTPStatusError, RequestError
from pydantic import ValidationError

from siteline._auth import ApiKey
from siteline._cli.consoles import Consoles, pass_consoles
from siteline._cli.trust import show_certificate
from siteline._config import (
    CONFIG_FILE,
    CREDENTIALS_FILE,
    DEFAULT_KEY,
    SavedConsole,
    console_names,
    is_name,
    save_console,
)
from siteline._tls import console_key, key_pin
from siteline.network._client import UniFiNetwork
from siteline.site_manager._client import UniFiSiteManager

_KEY_HELP = {
    "local": "a key from the console's UniFi Network application: Settings, Control Plane, Integrations",
    "cloud": "a Site Manager key: unifi.ui.com, Settings, API Keys",
}


@click.command(name="setup")
@click.argument("name", required=False)
@pass_consoles
def setup_command(consoles: Consoles, name: str | None) -> None:
    """Save a console, by NAME, such as home.

    It asks where the console is: on your network, by its address, or
    through Ubiquiti's cloud connector, by its ID in Site Manager. On your
    network, it shows the console's certificate for you to check before
    anything is sent, and saves its key pin. Then it asks for the API key,
    checks it with one request that changes nothing, and saves the console:
    its address in config.toml, and its key in credentials.toml, which only
    you can read. For a console on your network, it offers to save a Site
    Manager key too, for siteline mcp --apps site_manager. It saves them in
    the folder --config names, else $SITELINE_CONFIG_DIR, else
    $XDG_CONFIG_HOME/siteline, else ~/.config/siteline, where siteline mcp
    and siteline.config.load_config() read them. The first console saved is
    the default.
    """
    directory = consoles.directory
    try:
        saved = console_names(directory)
    except ValueError as error:
        raise click.ClickException(str(error)) from error
    if name is None:
        name = click.prompt("Name, such as home", default="home" if not saved else None, value_proc=_parse_name)
    elif not is_name(name):
        raise click.BadParameter(_BAD_NAME, param_hint="NAME")
    if name in saved:
        click.confirm(f"A console named {name} is saved in {directory} already. Replace it?", abort=True)
    where = click.prompt(
        "Where is it: on your network (local), or through Ubiquiti's cloud (cloud)?",
        type=click.Choice(["local", "cloud"]),
        default="local",
    )
    console = _ask_local() if where == "local" else _ask_cloud()
    make_default = bool(saved) and name not in saved and click.confirm(f"Make {name} the default?", default=False)
    save_console(name, console, make_default=make_default, directory=directory)
    click.echo(f"\nSaved {name} in {CONFIG_FILE} and {CREDENTIALS_FILE} in {directory}.")


_BAD_NAME = f"A name has only letters, digits, - and _, and isn't {DEFAULT_KEY}, such as home."


def _parse_name(value: str) -> str:
    name = value.strip()
    if not is_name(name):
        raise click.BadParameter(_BAD_NAME)
    return name


def _ask_local() -> SavedConsole:
    """Ask for a console on the network: its address, certificate and key."""
    while True:
        host = click.prompt("The console's address, such as 192.168.1.1").strip().strip("[]")
        port: int = click.prompt("Its HTTPS port", default=443, type=click.IntRange(1, 65535))
        der = show_certificate(host, port)
        if click.confirm(
            "\nIs this your console's certificate? Compare its fingerprint with the one UniFi OS shows in its "
            "settings, or trust the network you're on",
            default=False,
        ):
            break
    pin = key_pin(der)
    while True:
        api_key = _ask_key("local")
        problem = _check(partial(UniFiNetwork.local, host, port=port, auth=ApiKey(api_key), verify=console_key(pin)))
        if problem is None or click.confirm(f"{problem} Save it anyway?", default=False):
            break
    return SavedConsole(api_key=api_key, host=host, port=port, key_pin=pin, site_manager_key=_ask_site_manager_key())


def _ask_site_manager_key() -> str | None:
    """Ask whether to add a Site Manager key, and for it."""
    if not click.confirm(
        "\nAdd a Site Manager key too? It lets siteline mcp show your whole Ubiquiti account: every console, "
        "internet speed over time and SD-WAN",
        default=False,
    ):
        return None
    while True:
        api_key = _ask_key("cloud")
        problem = _check_site_manager(partial(UniFiSiteManager, auth=ApiKey(api_key), retry=None))
        if problem is None or click.confirm(f"{problem} Save it anyway?", default=False):
            return api_key


def _ask_cloud() -> SavedConsole:
    """Ask for a console through the cloud: its ID and a Site Manager key."""
    while True:
        console_id = click.prompt("The console's ID in Site Manager, such as 942A6FF6...:1234567890").strip()
        api_key = _ask_key("cloud")
        problem = _check(partial(UniFiNetwork.cloud, console_id, auth=ApiKey(api_key), retry=None))
        if problem is None or click.confirm(f"{problem} Save it anyway?", default=False):
            return SavedConsole(api_key=api_key, console_id=console_id)


def _ask_key(where: str) -> str:
    """Ask for an API key, hidden, until it's one `ApiKey` accepts."""
    while True:
        api_key: str = click.prompt(f"API key ({_KEY_HELP[where]})", hide_input=True).strip()
        try:
            ApiKey(api_key)
        except ValueError as error:
            click.echo(str(error), err=True)
            continue
        return api_key


def _check(connect: Callable[[], UniFiNetwork]) -> str | None:
    """Read the UniFi Network version, or say what went wrong."""
    try:
        with connect() as api:
            version = api.info.get().application_version
    except (HTTPStatusError, RequestError, ssl.SSLCertVerificationError, ValueError) as error:
        return _problem(error, "the console", "UniFi Network")
    click.echo(f"Connected to UniFi Network {version}.")
    return None


def _check_site_manager(connect: Callable[[], UniFiSiteManager]) -> str | None:
    """Read what the key can reach, or say what went wrong."""
    try:
        with connect() as site_manager:
            reach = {surface.surface: surface for surface in site_manager.key_access().reach}
    except (HTTPStatusError, RequestError, ssl.SSLCertVerificationError, ValueError) as error:
        return _problem(error, "Site Manager", "Site Manager")
    surface = reach.get("site-manager")
    if surface is None or not surface.allowed:
        return f"The key can't read Site Manager: {surface.reason if surface else 'it has no such grant'}."
    click.echo("Connected to Site Manager.")
    return None


def _problem(error: Exception, server: str, app: str) -> str:
    """Say what went wrong with a check's request."""
    name = server[0].upper() + server[1:]
    match error:
        case HTTPStatusError() if error.response.status_code == 401:
            return f"{name} refused the API key."
        case HTTPStatusError():
            return f"{name} answered {error.response.status_code}."
        case ssl.SSLCertVerificationError():
            return f"{name}'s certificate isn't trusted: {error}."
        case RequestError():
            # Some errors, such as timeouts, have no message.
            return f"Couldn't reach {server}: {str(error) or type(error).__name__}."
        case ValidationError():
            return f"It doesn't answer as {app} does."
        case _:  # Such as a console ID `cloud()` refuses.
            return str(error)
