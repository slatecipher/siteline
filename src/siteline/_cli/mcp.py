"""`siteline mcp`, which serves the AI tools over MCP.

It imports `siteline.mcp`, and so FastMCP, only when it runs, so the rest of
the command works without the `mcp` extra.
"""

import ipaddress
from typing import TYPE_CHECKING, Final

import click

from siteline._cli.consoles import Consoles, pass_consoles

if TYPE_CHECKING:
    from siteline.mcp import App

ACCESS_LEVELS = ("read", "write", "destructive")
APPS: Final[tuple["App", ...]] = ("network", "protect", "site_manager")
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8000
_BAD_ADDRESS = "Give [HOST][:PORT], such as 127.0.0.1:8000, 127.0.0.1, :8000, 8000 or [::1]:8000."
_NO_EXTRA = 'siteline mcp needs the mcp extra: pip install "siteline[mcp]".'
_HTTP_WARNING = (
    "siteline mcp: warning: the HTTP transport has no authentication. Anyone who can reach {host}:{port} can use "
    "the console with this server's tools."
)


def _areas(ctx: click.Context, param: click.Parameter, value: str | None) -> list[str] | None:
    return None if value is None else _names(value)


def _names(value: str) -> list[str]:
    """Split a comma-separated list; `site-manager` is `site_manager` too."""
    return [name.strip().replace("-", "_") for name in value.split(",") if name.strip()]


def _apps(ctx: click.Context, param: click.Parameter, value: str) -> list[str]:
    apps = list(dict.fromkeys(_names(value)))
    unknown = [app for app in apps if app not in APPS]
    if unknown or not apps:
        raise click.BadParameter(f"Give one or more of {', '.join(APPS)}, separated by commas: network,protect.")
    return apps


def _access(ctx: click.Context, param: click.Parameter, value: tuple[str, ...]) -> dict[str, str]:
    """Read each `--access`: `LEVEL` for every app, or `APP=LEVEL` for one.

    It returns each app's level, with `""` standing for every app: a level
    for one app wins over the one for every app, whatever their order.
    """
    levels: dict[str, str] = {}
    for given in value:
        app, equals, level = given.rpartition("=")
        app = app.replace("-", "_")
        if equals and app not in APPS:
            raise click.BadParameter(f"Unknown app: {app}. The apps are {', '.join(APPS)}.")
        if level not in ACCESS_LEVELS:
            raise click.BadParameter(
                f"Unknown access level: {level}. The levels are {', '.join(ACCESS_LEVELS)}, for every app, or for "
                "one, as in protect=read."
            )
        levels[app] = level
    return levels


def _address(ctx: click.Context, param: click.Parameter, value: str | None) -> tuple[str, int] | None:
    """Read `--http`'s address: `HOST:PORT`, or either part alone."""
    if value is None:
        return None
    if value.isdigit():
        host, port = "", value
    elif value.startswith("["):
        address, bracket, rest = value[1:].partition("]")
        if not bracket or not _is_ipv6(address) or rest == ":" or (rest and not rest.startswith(":")):
            raise click.BadParameter(_BAD_ADDRESS)
        host, port = address, rest.removeprefix(":")
    elif value.count(":") > 1:
        raise click.BadParameter("Put an IPv6 address in brackets, such as [::1] or [::1]:8000.")
    else:
        host, colon, port = value.partition(":")
        if not value or (colon and not port):
            raise click.BadParameter(_BAD_ADDRESS)
    if port and not (port.isdigit() and 1 <= int(port) <= 65535):
        raise click.BadParameter(_BAD_ADDRESS)
    return host or DEFAULT_HOST, int(port) if port else DEFAULT_PORT


def _is_ipv6(host: str) -> bool:
    try:
        ipaddress.IPv6Address(host)
    except ValueError:
        return False
    return True


def _is_loopback(host: str) -> bool:
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host == "localhost"


@click.command(name="mcp")
@click.option("--console", "name", metavar="NAME", help="Serve this saved console, rather than the default one.")
@click.option(
    "--apps",
    default="network",
    show_default=True,
    callback=_apps,
    help="Comma-separated apps to serve: network and protect, on the console, and site_manager, for its whole "
    "Ubiquiti account. Each tool's name starts with its app.",
)
@click.option(
    "--access",
    multiple=True,
    callback=_access,
    metavar="[APP=]LEVEL",
    help="What the tools may do: read (the default) changes nothing, write also adds, such as networks and "
    "vouchers, and destructive allows every tool, including those that delete, replace settings, restart devices, "
    "cut guests off or sound a siren. A level alone is for every app; give APP=LEVEL, as in protect=read, for one. "
    "Repeat it for each.",
)
@click.option(
    "--areas",
    callback=_areas,
    help="Comma-separated areas to serve, each with its app, such as network.devices,protect.cameras. All by default.",
)
@click.option(
    "--http",
    "address",
    is_flag=False,
    flag_value=f"{DEFAULT_HOST}:{DEFAULT_PORT}",
    callback=_address,
    metavar="[HOST][:PORT]",
    help=f"Serve over HTTP rather than stdio, at {DEFAULT_HOST}:{DEFAULT_PORT} or the part of it given. It has no "
    "authentication.",
)
@pass_consoles
def mcp_command(
    consoles: Consoles,
    name: str | None,
    apps: list[str],
    access: dict[str, str],
    areas: list[str] | None,
    address: tuple[str, int] | None,
) -> None:
    """Serve siteline's AI tools for a UniFi console over MCP.

    It serves the default saved console, or the one --console names, or with
    siteline --env, the one the environment names: the API key is never an
    option, to keep it out of process listings. A console on your network
    is checked against its saved key pin. It serves UniFi Network's tools,
    or the apps --apps names, and only read-only tools unless --access allows
    more. Site Manager takes a key of its own: the one siteline setup saved
    with the console, or UNIFI_SITE_MANAGER_KEY. It needs the mcp extra.
    """
    try:
        from siteline.mcp import Access, create_server  # noqa: PLC0415 - FastMCP only when the server runs.
    except ModuleNotFoundError as error:
        if (error.name or "").startswith("siteline"):
            raise
        raise click.ClickException(_NO_EXTRA) from error
    # With siteline.mcp, above.
    from siteline import AsyncUniFiNetwork, AsyncUniFiProtect, AsyncUniFiSiteManager  # noqa: PLC0415

    not_served = sorted(set(access) - {"", *apps})
    if not_served:
        raise click.BadParameter(
            f"{', '.join(not_served)} isn't served: add it to --apps, or leave out its level.", param_hint="--access"
        )
    levels: dict[App, Access] = {
        app: Access(access.get(app) or access.get("") or "read") for app in APPS if app in apps
    }
    network = AsyncUniFiNetwork.from_config(consoles.config(name)) if "network" in apps else None
    protect = AsyncUniFiProtect.from_config(consoles.config(name)) if "protect" in apps else None
    site_manager = AsyncUniFiSiteManager(auth=consoles.site_manager_key(name)) if "site_manager" in apps else None
    try:
        server = create_server(
            network=network,
            protect=protect,
            site_manager=site_manager,
            areas=areas,
            access=levels,
        )
    except ValueError as error:
        raise click.BadParameter(str(error), param_hint="--areas") from error

    if address is None:
        server.run(transport="stdio", show_banner=False)
        return
    http_host, http_port = address
    if not _is_loopback(http_host):
        click.echo(_HTTP_WARNING.format(host=http_host, port=http_port), err=True)
    server.run(transport="http", host=http_host, port=http_port, show_banner=False)
