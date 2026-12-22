import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    page = api.clients.list(site.id, limit=50)
    print(f"{page.count} of {page.total_count} clients")
    following = api.clients.list(site.id, offset=page.offset + page.count, limit=50)
