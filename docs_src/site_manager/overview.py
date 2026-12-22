import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    for host in site_manager.hosts.iter():  # every console of the account
        state = host.reported_state
        installed = [app.name for app in state.apps if app.is_installed] if state else []
        print(f"{host.id}: {state and state.name}, apps {installed}")

    for site in site_manager.sites.iter():  # every site, with counts and health
        counts = site.statistics and site.statistics.counts
        if counts:
            print(f"{site.site_id}: {counts.total_device} devices, {counts.offline_device} offline")
