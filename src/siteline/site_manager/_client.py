"""The Site Manager clients."""

from typing import TYPE_CHECKING, Any, cast

from clientx import AsyncClientX, ClientX, Retry, method
from clientx.lazy import lazy_resource
from httpx2 import URL, AsyncBaseTransport, Auth, BaseTransport

from siteline._constants import CLOUD_TIMEOUT, CLOUD_URL, USER_AGENT
from siteline.site_manager._resources._common import data
from siteline.site_manager.models import KeyAccess, SiteManagerError

if TYPE_CHECKING:
    from siteline.site_manager._resources.devices import AsyncDevices, Devices
    from siteline.site_manager._resources.hosts import AsyncHosts, Hosts
    from siteline.site_manager._resources.isp_metrics import AsyncIspMetricsResource, IspMetricsResource
    from siteline.site_manager._resources.sd_wan import AsyncSdWan, SdWan
    from siteline.site_manager._resources.sites import AsyncSites, Sites

# A 429's request wasn't acted on, so even the ISP query's POST is safe to send
# again after its Retry-After; so is a 502 from Ubiquiti's gateway.
_RETRY = Retry(
    total=3,
    status=3,
    read=0,
    status_forcelist=frozenset({502}),
    allowed_methods=frozenset({"GET", "POST"}),
    retry_after_max=30.0,
)


class _BaseUniFiSiteManager[TransportT: BaseTransport | AsyncBaseTransport]:
    """The constructor `UniFiSiteManager` and `AsyncUniFiSiteManager` share."""

    def __init__(
        self,
        *,
        auth: Auth,
        base_url: URL | str = CLOUD_URL,
        timeout: float = CLOUD_TIMEOUT,
        retry: Retry | None = _RETRY,
        transport: TransportT | None = None,
    ) -> None:
        """Create a client for the Site Manager API, at `api.ui.com`.

        Its attributes group the endpoints by area, such as
        `site_manager.hosts`. A 4xx or 5xx response raises
        `clientx.StatusError`, whose `body` is a `SiteManagerError`.

        Args:
            auth: `ApiKey(key)`, with a key from unifi.ui.com (Settings, API
                Keys) that has Site Manager access, or an `httpx2.Auth` of
                your own.
            base_url: The API's URL, up to and including `/v1`.
            timeout: Seconds to wait for the API.
            retry: When to send a request again: by default after a 429 or a
                502, up to 3 times, waiting as `Retry-After` says.
            transport: Sends the requests in place of the network, such as an
                `httpx2.MockTransport` in tests.
        """
        options: dict[str, Any] = {"auth": auth, "timeout": timeout, "retry": retry}
        # `super()` is `ClientX` or `AsyncClientX`, next in the subclass's MRO.
        cast("Any", super()).__init__(base_url, transport=transport, **options)


class UniFiSiteManager(
    _BaseUniFiSiteManager[BaseTransport],
    ClientX,
    user_agent=USER_AGENT,
    error_model=SiteManagerError,
):
    """A client for UniFi Site Manager: a UniFi account's consoles and sites.

    Example:
        import os

        from siteline import ApiKey
        from siteline.site_manager import UniFiSiteManager

        key = os.environ["UNIFI_SITE_MANAGER_KEY"]
        with UniFiSiteManager(auth=ApiKey(key)) as site_manager:
            for site in site_manager.sites.iter():
                print(site.site_id, site.meta and site.meta.desc)
    """

    hosts: "Hosts" = lazy_resource("siteline.site_manager._resources.hosts:Hosts")
    sites: "Sites" = lazy_resource("siteline.site_manager._resources.sites:Sites")
    devices: "Devices" = lazy_resource("siteline.site_manager._resources.devices:Devices")
    isp_metrics: "IspMetricsResource" = lazy_resource("siteline.site_manager._resources.isp_metrics:IspMetricsResource")
    sd_wan: "SdWan" = lazy_resource("siteline.site_manager._resources.sd_wan:SdWan")

    @method.get("/whoami", decoder=data(KeyAccess))
    def key_access(self) -> KeyAccess:
        """Show what the API key is, and what it can reach.

        Use it first, or when a call is refused: `reach` lists every surface
        (`site-manager`, `connector`, `mobility`, `carrier`) with whether the
        key may use it and why, in Ubiquiti's words, such as that a read-only
        key admits only GET requests. `key.expires_at` is when it stops
        working.
        """
        ...


class AsyncUniFiSiteManager(
    _BaseUniFiSiteManager[AsyncBaseTransport],
    AsyncClientX,
    user_agent=USER_AGENT,
    error_model=SiteManagerError,
):
    """The async client for UniFi Site Manager: `UniFiSiteManager`, awaited.

    Example:
        import os

        from siteline import ApiKey
        from siteline.site_manager import AsyncUniFiSiteManager

        key = os.environ["UNIFI_SITE_MANAGER_KEY"]
        async with AsyncUniFiSiteManager(auth=ApiKey(key)) as site_manager:
            async for site in await site_manager.sites.iter():
                print(site.site_id)
    """

    hosts: "AsyncHosts" = lazy_resource("siteline.site_manager._resources.hosts:AsyncHosts")
    sites: "AsyncSites" = lazy_resource("siteline.site_manager._resources.sites:AsyncSites")
    devices: "AsyncDevices" = lazy_resource("siteline.site_manager._resources.devices:AsyncDevices")
    isp_metrics: "AsyncIspMetricsResource" = lazy_resource(
        "siteline.site_manager._resources.isp_metrics:AsyncIspMetricsResource"
    )
    sd_wan: "AsyncSdWan" = lazy_resource("siteline.site_manager._resources.sd_wan:AsyncSdWan")

    @method.get("/whoami", decoder=data(KeyAccess))
    async def key_access(self) -> KeyAccess:
        """Show what the API key is, and what it can reach.

        Use it first, or when a call is refused: `reach` lists every surface
        (`site-manager`, `connector`, `mobility`, `carrier`) with whether the
        key may use it and why, in Ubiquiti's words, such as that a read-only
        key admits only GET requests. `key.expires_at` is when it stops
        working.
        """
        ...
