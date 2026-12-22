import os

from siteline import ApiKey, UniFiNetwork, console_certificate

# The console's own certificate, saved as PEM. Trusted until it's replaced.
verify = console_certificate("unifi-console.pem")

with UniFiNetwork.local(
    "192.168.1.1", auth=ApiKey(os.environ["UNIFI_API_KEY"]), verify=verify
) as api:
    print(api.info.get().application_version)
