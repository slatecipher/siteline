import os

from siteline import ApiKey, UniFiProtect, console_key

protect = UniFiProtect.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with protect:
    print(protect.nvr.get().name)  # GET /nvrs: a console has one recorder
