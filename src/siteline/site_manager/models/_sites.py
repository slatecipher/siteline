"""The sites on an account's consoles."""

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.site_manager.models._common import Text


class SiteMeta(ApiModel):
    """A site's name and settings."""

    name: Annotated[Text, Field(description="Its internal name, such as `default`.")] = None
    desc: Annotated[Text, Field(description="Its name as the UniFi interface shows it.")] = None
    timezone: Text = None
    gateway_mac: Annotated[Text, Field(alias="gatewayMac")] = None


class SiteCounts(ApiModel):
    """How many of each kind a site has."""

    total_device: Annotated[int, Field(alias="totalDevice")] = 0
    offline_device: Annotated[int, Field(alias="offlineDevice")] = 0
    gateway_device: Annotated[int, Field(alias="gatewayDevice")] = 0
    offline_gateway_device: Annotated[int, Field(alias="offlineGatewayDevice")] = 0
    wifi_device: Annotated[int, Field(alias="wifiDevice")] = 0
    offline_wifi_device: Annotated[int, Field(alias="offlineWifiDevice")] = 0
    wired_device: Annotated[int, Field(alias="wiredDevice")] = 0
    offline_wired_device: Annotated[int, Field(alias="offlineWiredDevice")] = 0
    pending_update_device: Annotated[int, Field(alias="pendingUpdateDevice")] = 0
    wifi_client: Annotated[int, Field(alias="wifiClient")] = 0
    wired_client: Annotated[int, Field(alias="wiredClient")] = 0
    guest_client: Annotated[int, Field(alias="guestClient")] = 0
    critical_notification: Annotated[int, Field(alias="criticalNotification")] = 0
    wan_configuration: Annotated[int, Field(alias="wanConfiguration")] = 0
    lan_configuration: Annotated[int, Field(alias="lanConfiguration")] = 0
    wifi_configuration: Annotated[int, Field(alias="wifiConfiguration")] = 0


class IspInfo(ApiModel):
    """The internet provider of a site's main WAN."""

    name: Text = None
    organization: Text = None
    asn: Annotated[int | None, Field(description="Its autonomous system number.")] = None


class SitePercentages(ApiModel):
    """A site's rates, in percent."""

    wan_uptime: Annotated[float | None, Field(alias="wanUptime", description="WAN uptime, 0 to 100.")] = None
    tx_retry: Annotated[float | None, Field(alias="txRetry", description="WiFi transmit retries, 0 to 100.")] = None


class SiteStatistics(ApiModel):
    """A site's counts and health."""

    counts: SiteCounts | None = None
    isp_info: Annotated[IspInfo | None, Field(alias="ispInfo")] = None
    percentages: SitePercentages | None = None
    wan_load_balancing_mode: Annotated[
        Text, Field(alias="wanLoadBalancingMode", description="Such as `FAILOVER_ONLY`.")
    ] = None


class Site(ApiModel):
    """A site on one of the account's consoles."""

    site_id: Annotated[str, Field(alias="siteId", description="The site's ID in Site Manager: 24 hexadecimal digits.")]
    host_id: Annotated[str, Field(alias="hostId", description="The console it's on.")]
    meta: SiteMeta | None = None
    statistics: SiteStatistics | None = None
    permission: Annotated[Text, Field(description="The account's role there, such as `admin`.")] = None
    is_owner: Annotated[bool, Field(alias="isOwner")] = False
