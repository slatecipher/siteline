"""VPN servers and site-to-site tunnels, under `/sites/{site_id}/vpn`."""

from collections.abc import AsyncIterator, Iterator
from uuid import UUID

from clientx import AsyncResource, Resource, method
from clientx.paging import Offset as OffsetPaging

from siteline.network._resources._common import Filter, Limit, Offset, PageSize
from siteline.network.models import Page, SiteToSiteVpnTunnelOverview, VpnServerOverview


class VpnServers(Resource, prefix="/sites/{site_id}/vpn/servers", tags=["vpn"]):
    """The gateway's VPN servers, which remote clients connect to."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[VpnServerOverview]:
        """Yield every VPN server of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('WIREGUARD')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[VpnServerOverview]:
        """List the gateway's VPN servers, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `name`,
                `enabled` or `metadata.origin`, such as `enabled.eq(true)`.
        """
        ...


class VpnTunnels(Resource, prefix="/sites/{site_id}/vpn/site-to-site-tunnels", tags=["vpn"]):
    """Site-to-site VPN tunnels between the gateway and other networks."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[SiteToSiteVpnTunnelOverview]:
        """Yield every site-to-site VPN tunnel, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('IPSEC')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[SiteToSiteVpnTunnelOverview]:
        """List the gateway's site-to-site VPN tunnels, a page at a time.

        They connect this site's network to another's. Each has its name and
        `type`, such as `IPSEC` or `WIREGUARD`, but not whether it's up. For the
        VPNs that single devices connect to, use `vpn_servers_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `name`,
                `metadata.origin` or `metadata.source`.
        """
        ...


class AsyncVpnServers(AsyncResource, prefix="/sites/{site_id}/vpn/servers", tags=["vpn"]):
    """The gateway's VPN servers, which remote clients connect to."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[VpnServerOverview]:
        """Yield every VPN server of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('WIREGUARD')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[VpnServerOverview]:
        """List the gateway's VPN servers, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `name`,
                `enabled` or `metadata.origin`, such as `enabled.eq(true)`.
        """
        ...


class AsyncVpnTunnels(AsyncResource, prefix="/sites/{site_id}/vpn/site-to-site-tunnels", tags=["vpn"]):
    """Site-to-site VPN tunnels between the gateway and other networks."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[SiteToSiteVpnTunnelOverview]:
        """Yield every site-to-site VPN tunnel, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('IPSEC')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[SiteToSiteVpnTunnelOverview]:
        """List the gateway's site-to-site VPN tunnels, a page at a time.

        They connect this site's network to another's. Each has its name and
        `type`, such as `IPSEC` or `WIREGUARD`, but not whether it's up. For the
        VPNs that single devices connect to, use `vpn_servers_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `type`, `id`, `name`,
                `metadata.origin` or `metadata.source`.
        """
        ...
