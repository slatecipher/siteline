import datetime as dt
import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    for site in site_manager.isp_metrics.summary(dt.timedelta(days=7)):
        print(f"{site.site_id}: {site.avg_latency} ms, offline for {site.downtime:.0f} seconds")
        for problem in site.problems:
            print(f"  {problem.metric_time}: {problem.packet_loss}% of packets lost")
