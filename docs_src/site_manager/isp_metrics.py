import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    # Give a range: without one, the API sends days of 5-minute periods.
    for site in site_manager.isp_metrics.get("5m", duration="24h"):
        slow = [
            p for p in site.periods if p.data and p.data.wan and (p.data.wan.avg_latency or 0) > 50
        ]
        print(f"{site.site_id}: {len(site.periods)} periods, {len(slow)} over 50 ms")
