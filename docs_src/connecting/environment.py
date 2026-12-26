from siteline import UniFiNetwork
from siteline.config import load_env

# The console UNIFI_HOST or UNIFI_CLOUD_ID names, or load_env(env_file=".env").
with UniFiNetwork.from_config(load_env()) as api:
    print(api.info.get().application_version)
