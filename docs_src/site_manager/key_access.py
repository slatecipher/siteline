import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    access = site_manager.key_access()  # GET /whoami
    print("Expires:", access.key.expires_at)
    for surface in access.reach:
        print(f"{surface.surface}: {'yes' if surface.allowed else 'no'} ({surface.reason})")
