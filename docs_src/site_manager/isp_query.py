import datetime as dt
import os

from siteline import ApiKey, UniFiSiteManager
from siteline.site_manager.models import IspQuery, IspQuerySite

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    site = next(site_manager.sites.iter())
    since = dt.datetime.now(dt.UTC) - dt.timedelta(days=2)
    query = IspQuery(
        sites=[IspQuerySite(host_id=site.host_id, site_id=site.site_id, begin_timestamp=since)]
    )
    answer = site_manager.isp_metrics.query("1h", query)  # a POST that only reads
    if answer.status == "partialSuccess":
        print("Left out:", answer.message)
    for metrics in answer.metrics:
        print(f"{metrics.site_id}: {len(metrics.periods)} hours")
