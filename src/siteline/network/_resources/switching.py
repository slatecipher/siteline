"""LAGs, MC-LAG domains and switch stacks, under `.../switching`."""

from collections.abc import AsyncIterator, Iterator
from uuid import UUID

from clientx import AsyncResource, Resource, method
from clientx.paging import Offset as OffsetPaging

from siteline.network._resources._common import Filter, Limit, Offset, PageSize
from siteline.network.models import LagDetails, McLagDomain, Page, SwitchStack


class Lags(Resource, prefix="/sites/{site_id}/switching/lags", tags=["switching"]):
    """Link aggregation groups (LAGs): switch ports bonded into one link."""

    @method.get("/{lag_id}")
    def get(self, site_id: UUID, lag_id: UUID) -> LagDetails:
        """Fetch one link aggregation group: its member switches and ports.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            lag_id: The LAG's ID, from the LAG list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[LagDetails]:
        """Yield every link aggregation group, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('LOCAL')`.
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
    ) -> Page[LagDetails]:
        """List the site's link aggregation groups (LAGs), a page at a time.

        A LAG is on one switch, a stack, or an MC-LAG pair, by `type`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `type`,
                `switchStackId`, `mcLagDomainId`, `members.deviceId`,
                `members.portIdxs` or `metadata.origin`.
        """
        ...


class McLagDomains(Resource, prefix="/sites/{site_id}/switching/mc-lag-domains", tags=["switching"]):
    """MC-LAG domains: pairs of switches that share link aggregation groups."""

    @method.get("/{domain_id}")
    def get(self, site_id: UUID, domain_id: UUID) -> McLagDomain:
        """Fetch one MC-LAG domain: its peer switches and their LAGs.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            domain_id: The domain's ID, from the MC-LAG domain list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[McLagDomain]:
        """Yield every MC-LAG domain of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Core')`.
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
    ) -> Page[McLagDomain]:
        """List the site's MC-LAG domains, a page at a time.

        An MC-LAG domain is a pair of switches that act as one for link
        aggregation, so a device can connect to both. Each has its name, peer
        switches and LAGs. For the LAGs of single switches and stacks too, use
        `lags_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`,
                `peers.deviceId` or `metadata.origin`.
        """
        ...


class SwitchStacks(Resource, prefix="/sites/{site_id}/switching/switch-stacks", tags=["switching"]):
    """Switch stacks: switches cabled together and managed as one."""

    @method.get("/{stack_id}")
    def get(self, site_id: UUID, stack_id: UUID) -> SwitchStack:
        """Fetch one switch stack: its member switches and LAGs.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            stack_id: The stack's ID, from the switch stack list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[SwitchStack]:
        """Yield every switch stack of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Rack 1')`.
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
    ) -> Page[SwitchStack]:
        """List the site's switch stacks, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`, `units.id`,
                `units.macAddress` or `metadata.origin`.
        """
        ...


class AsyncLags(AsyncResource, prefix="/sites/{site_id}/switching/lags", tags=["switching"]):
    """Link aggregation groups (LAGs): switch ports bonded into one link."""

    @method.get("/{lag_id}")
    async def get(self, site_id: UUID, lag_id: UUID) -> LagDetails:
        """Fetch one link aggregation group: its member switches and ports.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            lag_id: The LAG's ID, from the LAG list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[LagDetails]:
        """Yield every link aggregation group, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('LOCAL')`.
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
    ) -> Page[LagDetails]:
        """List the site's link aggregation groups (LAGs), a page at a time.

        A LAG is on one switch, a stack, or an MC-LAG pair, by `type`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `type`,
                `switchStackId`, `mcLagDomainId`, `members.deviceId`,
                `members.portIdxs` or `metadata.origin`.
        """
        ...


class AsyncMcLagDomains(AsyncResource, prefix="/sites/{site_id}/switching/mc-lag-domains", tags=["switching"]):
    """MC-LAG domains: pairs of switches that share link aggregation groups."""

    @method.get("/{domain_id}")
    async def get(self, site_id: UUID, domain_id: UUID) -> McLagDomain:
        """Fetch one MC-LAG domain: its peer switches and their LAGs.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            domain_id: The domain's ID, from the MC-LAG domain list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[McLagDomain]:
        """Yield every MC-LAG domain of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Core')`.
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
    ) -> Page[McLagDomain]:
        """List the site's MC-LAG domains, a page at a time.

        An MC-LAG domain is a pair of switches that act as one for link
        aggregation, so a device can connect to both. Each has its name, peer
        switches and LAGs. For the LAGs of single switches and stacks too, use
        `lags_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`,
                `peers.deviceId` or `metadata.origin`.
        """
        ...


class AsyncSwitchStacks(AsyncResource, prefix="/sites/{site_id}/switching/switch-stacks", tags=["switching"]):
    """Switch stacks: switches cabled together and managed as one."""

    @method.get("/{stack_id}")
    async def get(self, site_id: UUID, stack_id: UUID) -> SwitchStack:
        """Fetch one switch stack: its member switches and LAGs.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            stack_id: The stack's ID, from the switch stack list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[SwitchStack]:
        """Yield every switch stack of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Rack 1')`.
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
    ) -> Page[SwitchStack]:
        """List the site's switch stacks, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name`, `units.id`,
                `units.macAddress` or `metadata.origin`.
        """
        ...
