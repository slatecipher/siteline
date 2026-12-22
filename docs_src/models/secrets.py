import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    for overview in api.wifi.iter(site.id):
        wifi = api.wifi.get(site.id, overview.id)
        security = wifi.security_configuration
        passphrase = getattr(security, "passphrase", None)
        print(wifi.name, passphrase)  # **********, until you ask for it
        if passphrase is not None:
            print(passphrase.get_secret_value())
