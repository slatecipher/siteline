"""The sites on the account's consoles, under `/sites`."""

from collections.abc import AsyncIterator, Iterator

from clientx import AsyncResource, Resource, method

from siteline.site_manager._resources._common import TOKENS, NextToken, PageSize
from siteline.site_manager.models import Site, TokenPage


class Sites(Resource, prefix="/sites", tags=["sites"]):
    """The sites on the account's consoles, with their counts and health."""

    @method.get(paginate=TOKENS)
    def iter(self, *, page_size: PageSize = None) -> Iterator[Site]:
        """Yield every site of the account, fetching pages as needed."""
        ...

    @method.get()
    def list(self, *, page_size: PageSize = None, next_token: NextToken = None) -> TokenPage[Site]:
        """List the sites on the account's consoles, with counts and health.

        Each site has its console's `host_id`, its device and client counts,
        offline devices, WAN uptime and internet provider: an overview of
        every site at once. Its `site_id` is Site Manager's, 24 hexadecimal
        digits, not the UUID UniFi Network's own API uses.

        Args:
            page_size: Sites per page; the API's default if left out.
            next_token: The previous page's `next_token`, for the next page.
        """
        ...


class AsyncSites(AsyncResource, prefix="/sites", tags=["sites"]):
    """The sites on the account's consoles, with their counts and health."""

    @method.get(paginate=TOKENS)
    async def iter(self, *, page_size: PageSize = None) -> AsyncIterator[Site]:
        """Yield every site of the account, fetching pages as needed."""
        ...

    @method.get()
    async def list(self, *, page_size: PageSize = None, next_token: NextToken = None) -> TokenPage[Site]:
        """List the sites on the account's consoles, with counts and health.

        Each site has its console's `host_id`, its device and client counts,
        offline devices, WAN uptime and internet provider: an overview of
        every site at once. Its `site_id` is Site Manager's, 24 hexadecimal
        digits, not the UUID UniFi Network's own API uses.

        Args:
            page_size: Sites per page; the API's default if left out.
            next_token: The previous page's `next_token`, for the next page.
        """
        ...
