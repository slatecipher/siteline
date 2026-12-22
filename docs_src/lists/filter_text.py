import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    aps = api.devices.list(site.id, filter="features.contains('accessPoint')")
    online = api.devices.list(site.id, filter="and(state.eq('ONLINE'), name.like('AP-*'))")
