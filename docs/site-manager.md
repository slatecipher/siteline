# Site Manager

UniFi Site Manager is Ubiquiti's cloud view of a UniFi account. It shows every console linked to it, their sites and devices, each site's internet connection, and SD-WAN. `UniFiSiteManager` reads it, at `api.ui.com`. The API has no writes, so siteline changes nothing there.

## Creating a Site Manager key

To read an account, create a key at [unifi.ui.com](https://unifi.ui.com), under **Settings › API Keys**. Its form has two sections, each **Read Only** or **Read & Write**:

- **Site Manager** is this API. Read Only is all it needs.
- **UniFi Applications** lets the same key reach your consoles' apps through the cloud connector. [`UniFiNetwork.cloud()`](connecting.md#connecting-through-the-cloud) uses it this way.

Choose Read Only for both, so Ubiquiti refuses any change, whatever the code asks. Read the key from the environment, such as `UNIFI_SITE_MANAGER_KEY`.

## Checking what a key can reach

To see what a key may do, and why, call `key_access()`:

<!-- docs_src/site_manager/key_access.py -->
```python
import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    access = site_manager.key_access()  # GET /whoami
    print("Expires:", access.key.expires_at)
    for surface in access.reach:
        print(f"{surface.surface}: {'yes' if surface.allowed else 'no'} ({surface.reason})")
```

It lists each part of Ubiquiti's cloud, with whether the key may use it, in Ubiquiti's words. Call it first, or when a call is refused. Keys expire, and `key.expires_at` says when.

## Reading an account

To list the account's consoles and sites, use `hosts.iter()` and `sites.iter()`:

<!-- docs_src/site_manager/overview.py -->
```python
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
```

- **A host's `id`** is the `console_id` that `UniFiNetwork.cloud()` takes.
- **A host's `reported_state.apps`** lists every UniFi OS app, with whether it's installed. Check it before using Protect or InnerSpace on a console. Through the connector, a missing app answers 404.
- **A site's `site_id`** is Site Manager's, 24 hexadecimal digits. It isn't the UUID UniFi Network uses for the same site.

`devices.list()` groups devices by console, as the API does. Each item has a `host_id` and its `devices`.

> [!NOTE]
> `list()` reads one page, and returns a `TokenPage` with `data` and `next_token`. Pass `next_token=` for the next page. It's `None` on the last one.

## Summing up a site's internet

To see how each site's internet has been, call `isp_metrics.summary()` with how far back to look, up to 30 days:

<!-- docs_src/site_manager/isp_summary.py -->
```python
import datetime as dt
import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    for site in site_manager.isp_metrics.summary(dt.timedelta(days=7)):
        print(f"{site.site_id}: {site.avg_latency} ms, offline for {site.downtime:.0f} seconds")
        for problem in site.problems:
            print(f"  {problem.metric_time}: {problem.packet_loss}% of packets lost")
```

It returns one `IspSummary` per site, with its latency, speeds and total downtime. Without a `duration`, it covers the last 24 hours.

- **`problems`** lists the periods with time offline or lost packets, up to the 20 worst. `problem_count` counts them all.
- **`missing_periods`** counts the gaps in the data. The console may have been offline then, so an outage could be missing from `downtime`.

## Reading internet metrics

To see each period of a site's internet connection, call `isp_metrics.get()` with an interval and a range:

<!-- docs_src/site_manager/isp_metrics.py -->
```python
import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    # Give a range: without one, the API sends days of 5-minute periods.
    for site in site_manager.isp_metrics.get("5m", duration="24h"):
        slow = [
            p for p in site.periods if p.data and p.data.wan and (p.data.wan.avg_latency or 0) > 50
        ]
        print(f"{site.site_id}: {len(site.periods)} periods, {len(slow)} over 50 ms")
```

It returns one `IspMetrics` per site. Each period has its WAN's latency, speed, packet loss and uptime.

- **`5m`** periods are kept 24 hours. Pass `duration="24h"`.
- **`1h`** periods are kept 30 days. Pass `duration="7d"` or `"30d"`.

Without a `duration`, or a `begin` and `end`, the API sends days of periods.

## Querying chosen sites

To read some sites' metrics, each over its own range, use `isp_metrics.query()`:

<!-- docs_src/site_manager/isp_query.py -->
```python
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
```

It's a POST, but it only reads. When the key can't reach a site, or one is repeated, `status` is `partialSuccess`, and `message` says why.

## Hiding a host's private fields

A host's personal and sensitive fields show as `**********` in a `repr`, in logs and in AI tools' results. To read one in Python, call `.get_secret_value()`:

<!-- docs_src/site_manager/redacted.py -->
```python
import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    for host in site_manager.hosts.iter():
        print(host)  # serial_number=Secret('**********'), and so on
        state = host.reported_state
        if state and state.hardware and state.hardware.serial_number:
            print(state.hardware.serial_number.get_secret_value())  # the serial number itself
```

A model never sees them. They're `Redacted`:

- **The owner's name, email and permissions**, in `host.user_data`.
- **The console's location**, in `host.reported_state.location`.
- **Its serial number**, in `host.reported_state.hardware.serial_number`.

> [!NOTE]
> Models keep what's useful and stable, and drop the rest, such as the parts of a host Ubiquiti says vary by UniFi OS version. An empty string, which the API sends for none, becomes `None`.

## Handling errors

A failed request raises `clientx.StatusError`, whose `body` is a `SiteManagerError`:

- **`code`** is the error's name, such as `DATA_NOT_FOUND`, or `None` for a 400.
- **`message`** says what went wrong.
- **`trace_id`** identifies the request to Ubiquiti.

siteline sends a request again after a 429 or a 502, up to three times, waiting as `Retry-After` says.

> [!NOTE]
> The connector's five raw operations aren't methods. `UniFiNetwork.cloud()` is the typed way through the connector.
