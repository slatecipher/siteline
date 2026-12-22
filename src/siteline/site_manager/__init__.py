"""UniFi Site Manager: every console, site and device of a UniFi account.

The API is Ubiquiti's cloud's, at `api.ui.com`, with an API key from
unifi.ui.com (Settings, API Keys). It reads: the account's consoles (hosts),
their sites and devices, each site's internet metrics, and SD-WAN. The
models of its bodies are in `siteline.site_manager.models`.

The same key, given access to UniFi Applications, also reaches a console's
Network app through the cloud connector: `UniFiNetwork.cloud()`.

Example:
    import os

    from siteline import ApiKey
    from siteline.site_manager import UniFiSiteManager

    key = os.environ["UNIFI_SITE_MANAGER_KEY"]
    with UniFiSiteManager(auth=ApiKey(key)) as site_manager:
        for host in site_manager.hosts.iter():
            print(host.id, host.reported_state and host.reported_state.name)
"""

from siteline.site_manager._client import AsyncUniFiSiteManager, UniFiSiteManager

__all__ = ["AsyncUniFiSiteManager", "UniFiSiteManager"]
