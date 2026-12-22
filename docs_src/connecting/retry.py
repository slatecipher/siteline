import os

from clientx import Retry
from siteline import ApiKey, UniFiNetwork, console_key

with UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
    timeout=20.0,  # seconds, for each try
    retry=Retry(status_forcelist={502, 503, 504}),  # up to 3 retries of these answers
) as api:
    print(api.info.get().application_version)
