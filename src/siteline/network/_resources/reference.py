"""Supporting lists: countries, DPI, RADIUS profiles, WANs, device tags."""

from collections.abc import AsyncIterator, Iterator
from uuid import UUID

from clientx import AsyncResource, Resource, method
from clientx.paging import Offset as OffsetPaging

from siteline.network._resources._common import Filter, Limit, Offset, PageSize
from siteline.network.models import (
    Country,
    DeviceTag,
    DpiApplication,
    DpiCategory,
    Page,
    RadiusProfileOverview,
    WanOverview,
)


class Countries(Resource, prefix="/countries", tags=["reference"]):
    """The countries the console knows, for settings with a country."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> Iterator[Country]:  # noqa: A002
        """Yield every country, fetching pages as needed.

        Args:
            filter: A filter expression, such as `code.eq('NL')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[Country]:
        """List countries and their ISO 3166-1 codes, a page at a time.

        Use it to find the codes for a firewall policy that matches traffic by
        region. It's the same list for every site.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `code` or `name`, such as
                `name.like('Nether*')`.
        """
        ...


class DpiApplications(Resource, prefix="/dpi/applications", tags=["reference"]):
    """The applications deep packet inspection (DPI) recognizes."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> Iterator[DpiApplication]:  # noqa: A002
        """Yield every DPI application, fetching pages as needed.

        Args:
            filter: A filter expression, such as `name.like('Netflix*')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[DpiApplication]:
        """List the applications DPI recognizes, a page at a time.

        A firewall policy can match traffic by these IDs.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id` or `name`, such as
                `name.like('Netflix*')`.
        """
        ...


class DpiCategories(Resource, prefix="/dpi/categories", tags=["reference"]):
    """The categories of applications deep packet inspection recognizes."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> Iterator[DpiCategory]:  # noqa: A002
        """Yield every DPI category, fetching pages as needed.

        Args:
            filter: A filter expression, such as `name.like('Stream*')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[DpiCategory]:
        """List the categories of DPI applications, a page at a time.

        A firewall policy can match traffic by these IDs.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id` or `name`.
        """
        ...


class Dpi(Resource, tags=["reference"]):
    """Deep packet inspection's applications and categories."""

    applications = DpiApplications()
    categories = DpiCategories()


class RadiusProfiles(Resource, prefix="/sites/{site_id}/radius/profiles", tags=["reference"]):
    """The site's RADIUS profiles, for WPA Enterprise WiFi and 802.1X."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[RadiusProfileOverview]:
        """Yield every RADIUS profile of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Default')`.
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
    ) -> Page[RadiusProfileOverview]:
        """List the site's RADIUS profiles, a page at a time.

        A WPA Enterprise WiFi network refers to one by ID.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name` or
                `metadata.origin`.
        """
        ...


class Wans(Resource, prefix="/sites/{site_id}/wans", tags=["networks"]):
    """The gateway's WAN (internet) connections."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(self, site_id: UUID, *, limit: PageSize = 200) -> Iterator[WanOverview]:
        """Yield every WAN connection of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(self, site_id: UUID, *, offset: Offset = None, limit: Limit = None) -> Page[WanOverview]:
        """List the gateway's WAN (internet) connections, a page at a time.

        A network's or policy's settings refer to them by ID. This list takes
        no filter.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
        """
        ...


class DeviceTags(Resource, prefix="/sites/{site_id}/device-tags", tags=["devices"]):
    """The site's device tags: named groups of devices."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[DeviceTag]:
        """Yield every device tag of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Upstairs')`.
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
    ) -> Page[DeviceTag]:
        """List the site's device tags and their devices, a page at a time.

        A WiFi network can broadcast from the devices of some tags only.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name` or `deviceIds`.
        """
        ...


class AsyncCountries(AsyncResource, prefix="/countries", tags=["reference"]):
    """The countries the console knows, for settings with a country."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> AsyncIterator[Country]:  # noqa: A002
        """Yield every country, fetching pages as needed.

        Args:
            filter: A filter expression, such as `code.eq('NL')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[Country]:
        """List countries and their ISO 3166-1 codes, a page at a time.

        Use it to find the codes for a firewall policy that matches traffic by
        region. It's the same list for every site.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `code` or `name`, such as
                `name.like('Nether*')`.
        """
        ...


class AsyncDpiApplications(AsyncResource, prefix="/dpi/applications", tags=["reference"]):
    """The applications deep packet inspection (DPI) recognizes."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> AsyncIterator[DpiApplication]:  # noqa: A002
        """Yield every DPI application, fetching pages as needed.

        Args:
            filter: A filter expression, such as `name.like('Netflix*')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[DpiApplication]:
        """List the applications DPI recognizes, a page at a time.

        A firewall policy can match traffic by these IDs.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id` or `name`, such as
                `name.like('Netflix*')`.
        """
        ...


class AsyncDpiCategories(AsyncResource, prefix="/dpi/categories", tags=["reference"]):
    """The categories of applications deep packet inspection recognizes."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> AsyncIterator[DpiCategory]:  # noqa: A002
        """Yield every DPI category, fetching pages as needed.

        Args:
            filter: A filter expression, such as `name.like('Stream*')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[DpiCategory]:
        """List the categories of DPI applications, a page at a time.

        A firewall policy can match traffic by these IDs.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id` or `name`.
        """
        ...


class AsyncDpi(AsyncResource, tags=["reference"]):
    """Deep packet inspection's applications and categories."""

    applications = AsyncDpiApplications()
    categories = AsyncDpiCategories()


class AsyncRadiusProfiles(AsyncResource, prefix="/sites/{site_id}/radius/profiles", tags=["reference"]):
    """The site's RADIUS profiles, for WPA Enterprise WiFi and 802.1X."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[RadiusProfileOverview]:
        """Yield every RADIUS profile of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Default')`.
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
    ) -> Page[RadiusProfileOverview]:
        """List the site's RADIUS profiles, a page at a time.

        A WPA Enterprise WiFi network refers to one by ID.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name` or
                `metadata.origin`.
        """
        ...


class AsyncWans(AsyncResource, prefix="/sites/{site_id}/wans", tags=["networks"]):
    """The gateway's WAN (internet) connections."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(self, site_id: UUID, *, limit: PageSize = 200) -> AsyncIterator[WanOverview]:
        """Yield every WAN connection of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(self, site_id: UUID, *, offset: Offset = None, limit: Limit = None) -> Page[WanOverview]:
        """List the gateway's WAN (internet) connections, a page at a time.

        A network's or policy's settings refer to them by ID. This list takes
        no filter.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
        """
        ...


class AsyncDeviceTags(AsyncResource, prefix="/sites/{site_id}/device-tags", tags=["devices"]):
    """The site's device tags: named groups of devices."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[DeviceTag]:
        """Yield every device tag of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.eq('Upstairs')`.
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
    ) -> Page[DeviceTag]:
        """List the site's device tags and their devices, a page at a time.

        A WiFi network can broadcast from the devices of some tags only.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `name` or `deviceIds`.
        """
        ...
