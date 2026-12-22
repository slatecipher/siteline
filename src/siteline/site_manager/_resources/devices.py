"""The devices on the account's consoles, under `/devices`."""

from collections.abc import AsyncIterator, Iterator
from datetime import datetime
from typing import Annotated

from clientx import AsyncResource, Query, Resource, method

from siteline.site_manager._resources._common import TOKENS, NextToken, PageSize
from siteline.site_manager.models import HostDevices, TokenPage

type HostIds = Annotated[list[str] | None, Query(alias="hostIds[]")]
type Since = Annotated[datetime | None, Query(alias="time")]


class Devices(Resource, prefix="/devices", tags=["devices"]):
    """The UniFi devices on the account's consoles, grouped by console."""

    @method.get(paginate=TOKENS)
    def iter(
        self, *, host_ids: HostIds = None, since: Since = None, page_size: PageSize = None
    ) -> Iterator[HostDevices]:
        """Yield each console's devices, fetching pages as needed.

        Args:
            host_ids: Only these consoles' devices, by host ID.
            since: Only devices changed after this time.
            page_size: Consoles per page.
        """
        ...

    @method.get()
    def list(
        self,
        *,
        host_ids: HostIds = None,
        since: Since = None,
        page_size: PageSize = None,
        next_token: NextToken = None,
    ) -> TokenPage[HostDevices]:
        """List the devices on the account's consoles, grouped by console.

        Each item is one console, by `host_id`, with its adopted devices:
        model, firmware, status (`online`, `offline`) and whether an update is
        available. Use it to see every device across consoles; for one
        console, pass its `host_ids`. Paging counts consoles, not devices.

        Args:
            host_ids: Only these consoles' devices, by ID from `hosts_list`.
            since: Only devices changed after this time, in UTC.
            page_size: Consoles per page; the API's default if left out.
            next_token: The previous page's `next_token`, for the next page.
        """
        ...


class AsyncDevices(AsyncResource, prefix="/devices", tags=["devices"]):
    """The UniFi devices on the account's consoles, grouped by console."""

    @method.get(paginate=TOKENS)
    async def iter(
        self, *, host_ids: HostIds = None, since: Since = None, page_size: PageSize = None
    ) -> AsyncIterator[HostDevices]:
        """Yield each console's devices, fetching pages as needed.

        Args:
            host_ids: Only these consoles' devices, by host ID.
            since: Only devices changed after this time.
            page_size: Consoles per page.
        """
        ...

    @method.get()
    async def list(
        self,
        *,
        host_ids: HostIds = None,
        since: Since = None,
        page_size: PageSize = None,
        next_token: NextToken = None,
    ) -> TokenPage[HostDevices]:
        """List the devices on the account's consoles, grouped by console.

        Each item is one console, by `host_id`, with its adopted devices:
        model, firmware, status (`online`, `offline`) and whether an update is
        available. Use it to see every device across consoles; for one
        console, pass its `host_ids`. Paging counts consoles, not devices.

        Args:
            host_ids: Only these consoles' devices, by ID from `hosts_list`.
            since: Only devices changed after this time, in UTC.
            page_size: Consoles per page; the API's default if left out.
            next_token: The previous page's `next_token`, for the next page.
        """
        ...
