"""The UniFi Protect application's Integration API, on a console.

`UniFiProtect` and `AsyncUniFiProtect` reach a console's Protect
application, on your network or through Ubiquiti's cloud connector, with the
same address, key pin and API key as UniFi Network. The models of its
bodies are in `siteline.protect.models`.

Example:
    import os

    from siteline import ApiKey, console_key
    from siteline.protect import UniFiProtect

    api = UniFiProtect.local(
        "192.168.1.1",
        auth=ApiKey(os.environ["UNIFI_API_KEY"]),
        verify=console_key(os.environ["UNIFI_KEY_PIN"]),
    )
    with api:
        for camera in api.cameras.list():
            print(camera.name, camera.state)
"""

from siteline.protect._client import AsyncUniFiProtect, UniFiProtect
from siteline.protect._errors import protect_error

__all__ = ["AsyncUniFiProtect", "UniFiProtect", "protect_error"]
