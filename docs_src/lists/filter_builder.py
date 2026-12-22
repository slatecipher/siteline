import datetime as dt
import os

from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network.filters import field

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    down = field("state").in_("OFFLINE", "PENDING_ADOPTION")  # `in` takes its values flat
    print(api.devices.list(site.id, filter=down, limit=0).total_count, "devices down")

    recent = field("connectedAt").ge(dt.datetime.now(dt.UTC) - dt.timedelta(hours=1))
    for client in api.clients.iter(site.id, filter=recent & ~field("type").eq("VPN")):
        print(client.name)
