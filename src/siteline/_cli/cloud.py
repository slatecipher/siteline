"""Finding a console reached through the cloud, by its name.

A console's ID in Site Manager is long and hard to find, so `UNIFI_CLOUD_ID`
takes its name too, or `auto` for the account's only one, and `siteline setup`
lists the consoles to choose from. Each asks Site Manager with the key given.
"""

import ssl
from dataclasses import dataclass

from httpx2 import HTTPStatusError, RequestError

from siteline._auth import ApiKey
from siteline._cli.errors import request_problem
from siteline._config import CLOUD_VARIABLE
from siteline.site_manager._client import UniFiSiteManager

# The value that stands for the account's only console.
AUTO = "auto"


@dataclass(frozen=True)
class CloudHost:
    """A console on the account: its ID, name and model."""

    id: str
    name: str
    model: str | None

    def __str__(self) -> str:
        return f"{self.name} ({self.model})" if self.model else self.name


def cloud_consoles(api_key: str) -> list[CloudHost]:
    """List the account's consoles, less its self-hosted network servers.

    Raises:
        LookupError: If Site Manager can't be read with the key, saying why.
    """
    try:
        with UniFiSiteManager(auth=ApiKey(api_key)) as site_manager:
            hosts = [host for host in site_manager.hosts.iter() if host.type == "console"]
    except (HTTPStatusError, RequestError, ssl.SSLCertVerificationError, ValueError) as error:
        raise LookupError(
            f"Can't list your consoles: {request_problem(error, 'Site Manager', 'Site Manager')} The key needs to "
            "read Site Manager for that."
        ) from error
    consoles: list[CloudHost] = []
    for host in hosts:
        state = host.reported_state
        name = (state.name or state.hostname) if state else None
        consoles.append(CloudHost(host.id, name or host.id, state.hardware.name if state and state.hardware else None))
    return consoles


def find_console_id(wanted: str, api_key: str) -> str:
    """Return the ID of the console named `wanted`, or for `auto`, the only one.

    A console that's named `auto` needs its ID. Names match in any case.

    Raises:
        LookupError: If it isn't exactly one console, listing them, or Site
            Manager can't be read with the key.
    """
    try:
        consoles = cloud_consoles(api_key)
    except LookupError as error:
        raise LookupError(f"{error} Or set {CLOUD_VARIABLE} to the console's ID.") from error
    if not consoles:
        raise LookupError("The key's account has no console.")
    auto = wanted.lower() == AUTO
    found = consoles if auto else [host for host in consoles if host.name.casefold() == wanted.casefold()]
    if len(found) == 1:
        return found[0].id
    if auto:
        why = f"{CLOUD_VARIABLE} is {AUTO}, but the account has {len(consoles)} consoles: set a name or an ID"
    elif found:
        why = f"{len(found)} consoles are named {wanted}: set {CLOUD_VARIABLE} to an ID"
    else:
        why = f"No console on the account is named {wanted}: set {CLOUD_VARIABLE} to a name or an ID"
    listed = "\n".join(f"  {host}: {host.id}" for host in found or consoles)
    raise LookupError(f"{why}.\n{listed}")
