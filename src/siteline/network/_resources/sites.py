"""The console's sites, under `/sites`."""

from collections.abc import AsyncIterator, Iterator

from clientx import AsyncResource, Resource, method
from clientx.paging import Offset as OffsetPaging

from siteline.network._resources._common import Filter, Limit, Offset, PageSize
from siteline.network.models import Page, SiteOverview


class Sites(Resource, prefix="/sites", tags=["sites"]):
    """The console's sites: almost everything else belongs to one."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> Iterator[SiteOverview]:  # noqa: A002
        """Yield every site, fetching pages as needed.

        Args:
            filter: A filter expression: `id`, `internalReference` or `name`.
            limit: Items per request, 1 to 200.
        """
        ...

    def default(self) -> SiteOverview:
        """Return the console's default site, the one every console has.

        It's the site whose `internal_reference` is `default`: its ID isn't
        `default`, which the API refuses.

        Raises:
            LookupError: If no site is the default one, such as when the key
                can't see it.
        """
        for site in self.iter(filter="internalReference.eq('default')"):
            return site
        raise LookupError("The console has no site with the internal reference `default`.")

    def find(self, name: str) -> SiteOverview:
        """Return the site with this name, as the UniFi interface shows it.

        Raises:
            LookupError: If no site has this name.
        """
        quoted = name.replace("'", "''")
        for site in self.iter(filter=f"name.eq('{quoted}')"):
            return site
        raise LookupError(f"The console has no site named {name!r}.")

    @method.get()
    def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[SiteOverview]:
        """List the console's sites, a page at a time.

        Most consoles have one, the default site. A site's `id` is what every
        other tool takes as `site_id`.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `internalReference` or
                `name`, such as `name.eq('Office')`.
        """
        ...


class AsyncSites(AsyncResource, prefix="/sites", tags=["sites"]):
    """The console's sites: almost everything else belongs to one."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> AsyncIterator[SiteOverview]:  # noqa: A002
        """Yield every site, fetching pages as needed.

        Args:
            filter: A filter expression: `id`, `internalReference` or `name`.
            limit: Items per request, 1 to 200.
        """
        ...

    async def default(self) -> SiteOverview:
        """Return the console's default site, the one every console has.

        It's the site whose `internal_reference` is `default`: its ID isn't
        `default`, which the API refuses.

        Raises:
            LookupError: If no site is the default one, such as when the key
                can't see it.
        """
        async for site in await self.iter(filter="internalReference.eq('default')"):
            return site
        raise LookupError("The console has no site with the internal reference `default`.")

    async def find(self, name: str) -> SiteOverview:
        """Return the site with this name, as the UniFi interface shows it.

        Raises:
            LookupError: If no site has this name.
        """
        quoted = name.replace("'", "''")
        async for site in await self.iter(filter=f"name.eq('{quoted}')"):
            return site
        raise LookupError(f"The console has no site named {name!r}.")

    @method.get()
    async def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[SiteOverview]:
        """List the console's sites, a page at a time.

        Most consoles have one, the default site. A site's `id` is what every
        other tool takes as `site_id`.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `internalReference` or
                `name`, such as `name.eq('Office')`.
        """
        ...
