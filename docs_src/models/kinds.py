import os

from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network.models import IotOptimizedWifiBroadcastDetail, StandardWifiBroadcastDetail

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    for overview in api.wifi.iter(site.id):
        match api.wifi.get(site.id, overview.id):
            case StandardWifiBroadcastDetail(name=name, band_steering_enabled=steering):
                print(f"{name}: band steering {'on' if steering else 'off'}")
            case IotOptimizedWifiBroadcastDetail(name=name):
                print(f"{name}: IoT")
            case other:  # a kind of WiFi network siteline doesn't know yet
                print(f"{other.type}: unknown kind")
