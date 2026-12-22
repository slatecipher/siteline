"""The UniFi Network application's Integration API.

`UniFiNetwork` and `AsyncUniFiNetwork` reach a console's Network
application, on your network or through Ubiquiti's cloud connector. The
models of its bodies are in `siteline.network.models`, its filter syntax in
`siteline.network.filters`, and its Hotspot webhooks in
`siteline.network.webhooks`.

Example:
    import os

    from siteline import ApiKey, console_key
    from siteline.network import UniFiNetwork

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

from siteline.network._client import AsyncUniFiNetwork, UniFiNetwork
from siteline.network._errors import api_error

__all__ = ["AsyncUniFiNetwork", "UniFiNetwork", "api_error"]
