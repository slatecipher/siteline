"""A third-party, typed client for UniFi's APIs.

siteline isn't made, endorsed or supported by Ubiquiti. Each API has its
own package: `siteline.network` for the UniFi Network application,
`siteline.protect` for UniFi Protect, and `siteline.site_manager` for UniFi
Site Manager. Their clients are also
importable from here. What they share is here too: `ApiKey`,
and the checks that trust a console's self-signed certificate.

Example:
    import os

    from siteline import ApiKey, UniFiNetwork, console_key

    api = UniFiNetwork.local(
        "192.168.1.1",
        auth=ApiKey(os.environ["UNIFI_API_KEY"]),
        verify=console_key(os.environ["UNIFI_KEY_PIN"]),
    )
    with api:
        site = api.sites.default()
        for device in api.devices.iter(site.id):
            print(device.name, device.state)
"""

from siteline._auth import ApiKey
from siteline._tls import console_certificate, console_key, key_pin
from siteline._version import NETWORK_VERSIONS, __version__
from siteline.network import AsyncUniFiNetwork, UniFiNetwork
from siteline.protect import AsyncUniFiProtect, UniFiProtect
from siteline.site_manager import AsyncUniFiSiteManager, UniFiSiteManager

__all__ = [
    "NETWORK_VERSIONS",
    "ApiKey",
    "AsyncUniFiNetwork",
    "AsyncUniFiProtect",
    "AsyncUniFiSiteManager",
    "UniFiNetwork",
    "UniFiProtect",
    "UniFiSiteManager",
    "__version__",
    "console_certificate",
    "console_key",
    "key_pin",
]
