"""An MCP server for siteline's AI tools, built on FastMCP.

`siteline mcp` runs it, and `create_server` builds the same server from
clients of your own, one for each app it serves:

    import os

    from siteline import ApiKey, console_key
    from siteline import AsyncUniFiNetwork, AsyncUniFiProtect
    from siteline.mcp import create_server

    options = {
        "auth": ApiKey(os.environ["UNIFI_API_KEY"]),
        "verify": console_key(os.environ["UNIFI_KEY_PIN"]),
    }
    create_server(
        network=AsyncUniFiNetwork.local("192.168.1.1", **options),
        protect=AsyncUniFiProtect.local("192.168.1.1", **options),
        access={"network": "write", "protect": "read"},
    ).run()

Each tool's name starts with its app, as in `network_devices_list` and
`protect_cameras_list`. `site_manager=` serves UniFi Site Manager too, which
covers a whole Ubiquiti account and takes a key of its own.

The server registers the read-only tools by default. `Access.WRITE` adds the
tools that add something without deleting or overwriting anything, such as
creating a network, and `Access.DESTRUCTIVE` adds the rest: those that delete,
overwrite, restart, cut someone off or act on the world, such as sounding a
siren. It needs the `mcp` extra: `pip install "siteline[mcp]"`.
"""

import dataclasses
from collections.abc import AsyncGenerator, Collection, Mapping
from contextlib import AsyncExitStack, asynccontextmanager
from enum import StrEnum
from typing import Final, Literal

from clientx.fastmcp import fastmcp_tool
from clientx.tools import Tool, list_tools
from fastmcp import FastMCP

from siteline import AsyncUniFiNetwork, AsyncUniFiProtect, AsyncUniFiSiteManager, __version__

__all__ = ["Access", "App", "create_server"]

type App = Literal["network", "protect", "site_manager"]
"""An app the server can serve, as its tools' names start."""

type _Client = AsyncUniFiNetwork | AsyncUniFiProtect | AsyncUniFiSiteManager


class Access(StrEnum):
    """What the tools may do, from the least allowed to the most.

    Each level includes the ones before it. As a `StrEnum`, each is its
    value, as `siteline mcp --access` takes it: `Access("write")` is
    `Access.WRITE`.

    Attributes:
        READ: The read-only tools, which change nothing.
        WRITE: Also those that add something without deleting or
            overwriting anything, such as creating a network or vouchers.
        DESTRUCTIVE: Every tool, including those that delete, replace
            settings, restart devices, end a guest's access or act on the
            world, such as sounding a siren or switching a relay.
    """

    READ = "read"
    WRITE = "write"
    DESTRUCTIVE = "destructive"


_INTRODUCTION = """\
These tools work with Ubiquiti's UniFi apps through siteline, a third-party \
client. Each tool's name starts with its app: {prefixes}.

Which tools exist depends on how the server was started: read-only ones by \
default, and tools that change something only if the user allowed them, \
app by app.
"""

_APP_INSTRUCTIONS: Final[Mapping[App, str]] = {
    "network": """\
## UniFi Network (`network_`)

The sites, devices (gateways, switches, access points), connected clients, \
networks, WiFi, Hotspot guests and vouchers, firewall, ACL and DNS, through \
the Integration API.

- Most tools take a `site_id`, a UUID: get it from `network_sites_list`. The \
site whose `internal_reference` is `default` is the console's first site.
- List tools return one page: `data`, with `total_count` for how many match. \
For the next page, pass `offset` plus `count`. `limit` is at most 200 (1000 \
for vouchers); `limit=0` returns only `total_count`, a cheap count.
- `filter` takes UniFi's filter syntax: `property.function(values)`, such as \
`state.eq('ONLINE')`, `name.like('AP*')` or `state.in('ONLINE', 'OFFLINE')`, \
combined with `and(...)`, `or(...)` and `not(...)`. Strings are in single \
quotes (a quote inside is doubled); numbers, `true`, `false`, UUIDs and ISO \
dates are bare. Functions: eq, ne, gt, ge, lt, le, like (`*` any text, `.` \
one character), in, notIn, isNull, isNotNull, isEmpty, contains, \
containsAny, containsAll, containsExactly. Each list tool names the \
properties it filters on.
""",
    "protect": """\
## UniFi Protect (`protect_`)

The NVR, cameras, lights, sensors, sirens, speakers, relays, chimes, viewers, \
alarm hubs and other devices, live views, arm profiles (the alarm) and users, \
through the Integration API.

- IDs are strings: get them from the `list` tools, such as \
`protect_cameras_list`. Lists return every item at once, with no pages.
- To change a device's settings, use its `edit` tool, which changes only the \
fields given.
- Some tools act on the world: sounding a siren, switching a relay's output, \
arming or disarming, setting off the alarm manager or turning a camera. Use \
them only when the user asked for that action.
""",
    "site_manager": """\
## UniFi Site Manager (`site_manager_`)

The whole Ubiquiti account, from its cloud: every console (a host), their \
sites and devices, each site's internet connection over time, and SD-WAN. \
Every tool is read-only.

- It covers every console on the account, not only the one the other tools \
work with.
- A `host_id` comes from `site_manager_hosts_list`. A site's ID here is 24 \
hexadecimal digits: it isn't the UUID another app's tools take.
- The hosts, sites and devices lists return one page: `data`, with \
`next_token` for the next page, `null` on the last.
- For how the internet has been, or slow or lost internet, start with \
`site_manager_isp_metrics_summary`. `site_manager_isp_metrics_get` and \
`site_manager_isp_metrics_query` return every period: always give a range.
- If a call is refused, `site_manager_key_access` says what the key may do.
""",
}


def _area(app: App, tool: Tool) -> str:
    """Return a tool's area; one outside any resource is an area alone."""
    return f"{app}.{tool.tags[0] if tool.tags else tool.name}"


def _allowed(tool: Tool, access: Access) -> bool:
    if tool.read_only:
        return True
    if tool.destructive:
        return access is Access.DESTRUCTIVE
    return access in (Access.WRITE, Access.DESTRUCTIVE)


def _level(value: Access | str) -> Access:
    """Return `value` as an `Access`; raise `ValueError` if it's none."""
    try:
        return Access(value)
    except ValueError:
        levels = ", ".join(level.value for level in Access)
        raise ValueError(f"Unknown access level: {value}. The levels are {levels}.") from None


def _levels(access: Access | str | Mapping[App, Access | str], apps: Collection[App]) -> dict[App, Access]:
    """Return each served app's level; raise `ValueError` for a bad one."""
    if isinstance(access, str):
        return dict.fromkeys(apps, _level(access))
    unknown = sorted(set(access) - set(apps))
    if unknown:
        served = ", ".join(apps)
        raise ValueError(f"Access for an app not served: {', '.join(unknown)}. The server serves {served}.")
    return {app: _level(access.get(app, Access.READ)) for app in apps}


def create_server(
    *,
    network: AsyncUniFiNetwork | None = None,
    protect: AsyncUniFiProtect | None = None,
    site_manager: AsyncUniFiSiteManager | None = None,
    areas: Collection[str] | None = None,
    access: Access | str | Mapping[App, Access | str] = Access.READ,
) -> FastMCP:
    """Build an MCP server with the AI tools of UniFi's apps.

    It serves the tools of each app given a client, named with the app
    first, as in `network_devices_list`. Of those, it registers the tools
    of the areas named, or of every area, that `access` allows. The server
    closes the clients when it stops.

    Args:
        network: The client UniFi Network's tools call the console through.
        protect: The client UniFi Protect's tools call the console through.
        site_manager: The client UniFi Site Manager's tools call the account
            through. They're all read-only, and cover every console on it.
        areas: Areas, each named with its app, such as `network.devices`
            and `protect.cameras`. Every area of the apps served by default.
        access: What the tools may do: one level for every app, or a level
            for each, such as `{"network": "write"}`, where an app left out
            is read-only. Read-only by default. Each level's value, such as
            `"write"`, works too.

    Raises:
        ValueError: If no client is given, an area isn't one of the apps
            served, or `access` names a level or an app that isn't one.
    """
    clients: dict[App, _Client] = {}
    if network is not None:
        clients["network"] = network
    if protect is not None:
        clients["protect"] = protect
    if site_manager is not None:
        clients["site_manager"] = site_manager
    if not clients:
        raise ValueError("Give a client for at least one app: network, protect or site_manager.")
    levels = _levels(access, clients)
    tools: dict[App, list[Tool]] = {app: list_tools(api) for app, api in clients.items()}
    known = {_area(app, tool) for app, listed in tools.items() for tool in listed}
    unknown = sorted(set(areas or ()) - known)
    if unknown:
        raise ValueError(f"Unknown areas: {', '.join(unknown)}. The areas are {', '.join(sorted(known))}.")
    kept = [
        dataclasses.replace(tool, name=f"{app}_{tool.name}")
        for app, listed in tools.items()
        for tool in listed
        if (areas is None or _area(app, tool) in areas) and _allowed(tool, levels[app])
    ]
    prefixes = ", ".join(f"`{app}_`" for app in clients)
    instructions = "\n".join([_INTRODUCTION.format(prefixes=prefixes), *(_APP_INSTRUCTIONS[app] for app in clients)])

    @asynccontextmanager
    async def close_clients(server: FastMCP) -> AsyncGenerator[None]:
        async with AsyncExitStack() as stack:
            for api in clients.values():
                stack.push_async_callback(api.aclose)
            yield

    return FastMCP(
        "siteline",
        instructions=instructions,
        version=__version__,
        tools=[fastmcp_tool(tool) for tool in kept],
        lifespan=close_clients,
    )
