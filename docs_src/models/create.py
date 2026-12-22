import os

from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network.models import UnmanagedNetworkCreateUpdate

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    network = UnmanagedNetworkCreateUpdate(
        name="Cameras", enabled=True, vlan_id=30
    )  # sets `management`
    created = api.networks.create(site.id, network)
    print(created.id)
