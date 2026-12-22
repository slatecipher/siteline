import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    for network in api.networks.iter(site.id, filter="name.eq('Cameras')"):
        # Fetch the network's settings, move it to VLAN 31, end its DHCP
        # range at .200, and save. Every other setting stays as it was, even
        # one siteline doesn't know.
        edited = api.networks.edit(
            site.id,
            network.id,
            {
                "vlan_id": 31,
                "ipv4_configuration": {
                    "dhcp_configuration": {"ip_address_range": {"stop": "10.31.0.200"}}
                },
            },
        )
        print(edited.vlan_id)
