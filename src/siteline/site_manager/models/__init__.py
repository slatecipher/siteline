"""The Pydantic models of the Site Manager API's bodies.

A module per area, named as in `_resources/`, as `_hosts.py`; `_common.py`
holds the types they share, `_page.py` the page and `_errors.py` the error
body.

Written by hand: the spec names no schemas, its key-access answer lacks the
fields that matter, and much of a host "may vary by UniFi OS version". Each
model declares what's stable and useful; anything else the API sends is
dropped, so only declared fields reach AI tools. A host's personal and
sensitive fields, its owner's name, email and permissions, the console's
location and serial number, are `Redacted`: hidden in `repr`, logs and AI
tools' results, and read with `.get_secret_value()`.

An empty string, which the API sends for "none" (no backup yet, no update
available), becomes `None`.

Example:
    import os

    from siteline import ApiKey
    from siteline.site_manager import UniFiSiteManager

    key = os.environ["UNIFI_SITE_MANAGER_KEY"]
    with UniFiSiteManager(auth=ApiKey(key)) as site_manager:
        for host in site_manager.hosts.iter():
            apps = host.reported_state.apps if host.reported_state else []
            print(host.id, [app.name for app in apps if app.is_installed])
"""

from siteline._model_base import Redacted
from siteline.site_manager.models._common import RedactedText, Text, Time
from siteline.site_manager.models._devices import Device, HostDevices
from siteline.site_manager.models._errors import SiteManagerError
from siteline.site_manager.models._hosts import Host, HostApp, HostHardware, HostLocation, HostState, HostUser
from siteline.site_manager.models._isp_metrics import (
    Interval,
    IspMetrics,
    IspPeriod,
    IspPeriodData,
    IspProblem,
    IspQuery,
    IspQueryAnswer,
    IspQuerySite,
    IspSpeed,
    IspSummary,
    WanMetrics,
)
from siteline.site_manager.models._key_access import HostScope, KeyAccess, KeyGrant, KeyInfo, Surface, SurfaceReach
from siteline.site_manager.models._page import TokenPage
from siteline.site_manager.models._sd_wan import (
    SdWanConfig,
    SdWanConfigOverview,
    SdWanConnection,
    SdWanNetworkStatus,
    SdWanNode,
    SdWanNodeStatus,
    SdWanRouteStatus,
    SdWanStatus,
    SdWanTunnel,
    SdWanWanStatus,
)
from siteline.site_manager.models._sites import IspInfo, Site, SiteCounts, SiteMeta, SitePercentages, SiteStatistics

__all__ = [
    "Device",
    "Host",
    "HostApp",
    "HostDevices",
    "HostHardware",
    "HostLocation",
    "HostScope",
    "HostState",
    "HostUser",
    "Interval",
    "IspInfo",
    "IspMetrics",
    "IspPeriod",
    "IspPeriodData",
    "IspProblem",
    "IspQuery",
    "IspQueryAnswer",
    "IspQuerySite",
    "IspSpeed",
    "IspSummary",
    "KeyAccess",
    "KeyGrant",
    "Redacted",
    "RedactedText",
    "KeyInfo",
    "SdWanConfig",
    "SdWanConfigOverview",
    "SdWanConnection",
    "SdWanNetworkStatus",
    "SdWanNode",
    "SdWanNodeStatus",
    "SdWanRouteStatus",
    "SdWanStatus",
    "SdWanTunnel",
    "SdWanWanStatus",
    "Site",
    "SiteCounts",
    "SiteManagerError",
    "SiteMeta",
    "SitePercentages",
    "SiteStatistics",
    "Surface",
    "SurfaceReach",
    "Text",
    "Time",
    "TokenPage",
    "WanMetrics",
]
