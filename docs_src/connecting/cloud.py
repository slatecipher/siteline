import os

from siteline import ApiKey, UniFiNetwork

# A Site Manager API key, and the console's ID from Site Manager's hosts.
with UniFiNetwork.cloud(
    "942A6FF6E8A10000000000000000000000000000000000000000:1234567890",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
) as api:
    for site in api.sites.iter():
        print(site.name)
