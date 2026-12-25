"""The `siteline-mcp` command: `siteline mcp`, set up by the environment.

An MCP client's settings hold a command and environment variables, so this runs
the server from those alone, for a console on your network or in the cloud:

    UNIFI_HOST=192.168.1.1 UNIFI_KEY_PIN=... UNIFI_API_KEY=... siteline-mcp
    UNIFI_CLOUD_ID=auto UNIFI_API_KEY=... siteline-mcp

Without any, it serves the console that `siteline setup` saved. `SITELINE_APPS`
sets `--apps`, and `SITELINE_ACCESS` sets `--access`: a level for every app, or
one for each, such as `network=write,protect=read`. The command's arguments go
to `siteline mcp`, and win over the two.

The Claude Desktop bundle runs this same file, so it's one module that imports
only siteline.
"""

import os
import sys
from collections.abc import Mapping, Sequence
from urllib.parse import urlsplit

from siteline._cli import cli

_CONSOLE = ("UNIFI_HOST", "UNIFI_CLOUD_ID", "UNIFI_API_KEY")
_SETTINGS = (
    *_CONSOLE,
    "UNIFI_PORT",
    "UNIFI_KEY_PIN",
    "UNIFI_SITE_MANAGER_KEY",
    "SITELINE_APPS",
    "SITELINE_ACCESS",
)


def settings(environ: Mapping[str, str]) -> dict[str, str]:
    """Return the settings given, with the console's address tidied.

    A client's form can send a field left empty as an empty value, or as its
    own unfilled `${user_config.name}`, so both count as not set. The address
    may be what a browser shows, such as `https://192.168.1.1/network/`; a
    port in it is used unless `UNIFI_PORT` gives one.
    """
    given = {name: environ[name].strip() for name in _SETTINGS if name in environ}
    given = {name: value for name, value in given.items() if value and not value.startswith("${user_config.")}
    host = given.get("UNIFI_HOST", "")
    # A bare IPv6 address, such as fe80::1, has colons but no port.
    if "://" in host or "/" in host or host.startswith("[") or host.count(":") == 1:
        address = urlsplit(host if "://" in host else f"https://{host}")
        given["UNIFI_HOST"] = address.hostname or host
        _, _, port = address.netloc.rpartition("]")[2].partition(":")
        if port:
            given.setdefault("UNIFI_PORT", port)
    return given


def arguments(given: Mapping[str, str], extra: Sequence[str]) -> list[str]:
    """Return `siteline`'s arguments; `extra` wins over the environment.

    An `--access` in `extra` replaces `SITELINE_ACCESS` whole. Otherwise,
    `--access read` would leave `network=write` standing, as a level for one
    app wins over one for every app.
    """
    apps = given.get("SITELINE_APPS", "")
    access = "" if _option(extra, "--access") else given.get("SITELINE_ACCESS", "")
    levels = [level for level in access.lower().replace(" ", "").split(",") if level]
    return [
        *(["--env"] if _from_env(given, _option(extra, "--apps") or apps) else []),
        "mcp",
        *(["--apps", apps.lower()] if apps else []),
        *(argument for level in levels for argument in ("--access", level)),
        *extra,
    ]


def _from_env(given: Mapping[str, str], apps: str) -> bool:
    """Whether the environment names what to serve, not the saved files.

    A Site Manager key alone does so only for Site Manager alone, as other
    apps need a console, which may be a saved one.
    """
    if any(name in given for name in _CONSOLE):
        return True
    only_site_manager = apps.strip().lower().replace("-", "_") == "site_manager"
    return only_site_manager and "UNIFI_SITE_MANAGER_KEY" in given


def _option(extra: Sequence[str], name: str) -> str | None:
    """Return an option's last value in `extra`, or `None`."""
    found = None
    for argument, following in zip(extra, [*extra[1:], ""], strict=False):
        if argument == name:
            found = following
        elif argument.startswith(f"{name}="):
            found = argument.removeprefix(f"{name}=")
    return found


def main() -> None:
    """Run the MCP server."""
    given = settings(os.environ)
    for name in _SETTINGS:
        os.environ.pop(name, None)
    os.environ.update(given)
    cli.main(args=arguments(given, sys.argv[1:]), prog_name="siteline")


if __name__ == "__main__":
    main()
