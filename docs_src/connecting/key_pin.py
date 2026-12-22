import os

from siteline import ApiKey, UniFiNetwork, console_key

# The pin `siteline trust 192.168.1.1` printed: the SHA-256 of the console's public key.
pin = os.environ["UNIFI_KEY_PIN"]

with UniFiNetwork.local(
    "192.168.1.1", auth=ApiKey(os.environ["UNIFI_API_KEY"]), verify=console_key(pin)
) as api:
    print(api.info.get().application_version)
