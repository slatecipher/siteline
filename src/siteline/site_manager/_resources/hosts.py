"""The consoles linked to the account, under `/hosts`."""

from collections.abc import AsyncIterator, Iterator

from clientx import AsyncResource, Resource, method

from siteline.site_manager._resources._common import TOKENS, NextToken, PageSize, data
from siteline.site_manager.models import Host, TokenPage


class Hosts(Resource, prefix="/hosts", tags=["hosts"]):
    """The consoles, and UniFi Network Servers, linked to the account."""

    @method.get("/{host_id}", decoder=data(Host))
    def get(self, host_id: str) -> Host:
        """Fetch one console: its state, UniFi OS version and apps.

        Its `reported_state.apps` lists every UniFi OS app with whether it's
        installed and its version: check it before using Network, Protect or
        InnerSpace on the console. An unknown ID is a 404.

        Args:
            host_id: The host's ID, from `hosts_list`: its hardware ID, a colon
                and a number.
        """
        ...

    @method.get(paginate=TOKENS)
    def iter(self, *, page_size: PageSize = None) -> Iterator[Host]:
        """Yield every console of the account, fetching pages as needed."""
        ...

    @method.get()
    def list(self, *, page_size: PageSize = None, next_token: NextToken = None) -> TokenPage[Host]:
        """List the consoles linked to the account, a page at a time.

        Each host's `id` is what other tools take as `host_id`, and what a
        cloud console's `console_id` is. Most accounts have one or a few.

        Args:
            page_size: Hosts per page; the API's default if left out.
            next_token: The previous page's `next_token`, for the next page.
        """
        ...


class AsyncHosts(AsyncResource, prefix="/hosts", tags=["hosts"]):
    """The consoles, and UniFi Network Servers, linked to the account."""

    @method.get("/{host_id}", decoder=data(Host))
    async def get(self, host_id: str) -> Host:
        """Fetch one console: its state, UniFi OS version and apps.

        Its `reported_state.apps` lists every UniFi OS app with whether it's
        installed and its version: check it before using Network, Protect or
        InnerSpace on the console. An unknown ID is a 404.

        Args:
            host_id: The host's ID, from `hosts_list`: its hardware ID, a colon
                and a number.
        """
        ...

    @method.get(paginate=TOKENS)
    async def iter(self, *, page_size: PageSize = None) -> AsyncIterator[Host]:
        """Yield every console of the account, fetching pages as needed."""
        ...

    @method.get()
    async def list(self, *, page_size: PageSize = None, next_token: NextToken = None) -> TokenPage[Host]:
        """List the consoles linked to the account, a page at a time.

        Each host's `id` is what other tools take as `host_id`, and what a
        cloud console's `console_id` is. Most accounts have one or a few.

        Args:
            page_size: Hosts per page; the API's default if left out.
            next_token: The previous page's `next_token`, for the next page.
        """
        ...
