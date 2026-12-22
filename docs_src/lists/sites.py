import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    home = api.sites.default()  # the site every console has
    office = api.sites.find("Office")  # by the name the UniFi interface shows
    print(home.id, office.id)
