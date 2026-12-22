"""Connected clients, under `/sites/{site_id}/clients`."""

from collections.abc import AsyncIterator, Iterator
from typing import Annotated
from uuid import UUID

from clientx import AsyncResource, Json, Resource, method
from clientx.paging import Offset as OffsetPaging
from clientx.tools import tool

from siteline.network._resources._common import SEND_GIVEN, Filter, Limit, Offset, PageSize
from siteline.network.models import (
    ClientActionResponse,
    ClientDetails,
    ClientOverview,
    GuestAccessAuthorizationRequest,
    GuestAccessAuthorizationResponse,
    GuestAccessUnauthorizationRequest,
    GuestAccessUnauthorizationResponse,
    Page,
)

type _ClientAction = GuestAccessAuthorizationRequest | GuestAccessUnauthorizationRequest


class Clients(Resource, prefix="/sites/{site_id}/clients", tags=["clients"]):
    """What's connected to the site: wired, wireless, VPN, Teleport."""

    @method.get("/{client_id}")
    def get(self, site_id: UUID, client_id: UUID) -> ClientDetails:
        """Fetch one connected client: how it connects, where, and since when.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            client_id: The client's ID, from the client list.
        """
        ...

    # The raw request for the two guest actions below, which ClientX keeps
    # out of AI tools for its private name.
    @method.post("/{client_id}/actions", dump_options=SEND_GIVEN)
    def _act(
        self, site_id: UUID, client_id: UUID, request: Annotated[_ClientAction, Json()]
    ) -> ClientActionResponse: ...

    @tool(destructive=True, idempotent=False)
    def authorize_guest(
        self,
        site_id: UUID,
        client_id: UUID,
        time_limit_minutes: int | None = None,
        data_usage_limit_mbytes: int | None = None,
        rx_rate_limit_kbps: int | None = None,
        tx_rate_limit_kbps: int | None = None,
    ) -> GuestAccessAuthorizationResponse:
        """Let a guest client onto the network, as the guest portal would.

        The client must be a guest (`access.type` is `GUEST`). Any access it
        already has is cancelled and replaced with these limits, and its
        traffic counters start again from zero, so calling it again isn't
        harmless.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            client_id: The guest client's ID, from the client list.
            time_limit_minutes: How long the access lasts; the site's guest
                setting if left out.
            data_usage_limit_mbytes: The most data it may use, in megabytes.
            rx_rate_limit_kbps: Its download limit, in kilobits per second.
            tx_rate_limit_kbps: Its upload limit, in kilobits per second.
        """
        request = GuestAccessAuthorizationRequest(
            time_limit_minutes=time_limit_minutes,
            data_usage_limit_mbytes=data_usage_limit_mbytes,
            rx_rate_limit_kbps=rx_rate_limit_kbps,
            tx_rate_limit_kbps=tx_rate_limit_kbps,
        )
        response = self._act(site_id, client_id, request)
        if not isinstance(response, GuestAccessAuthorizationResponse):  # pragma: no cover - the API's contract
            raise TypeError(f"Unexpected answer to a guest authorization: {response!r}")
        return response

    @tool(destructive=True, idempotent=True)
    def unauthorize_guest(self, site_id: UUID, client_id: UUID) -> GuestAccessUnauthorizationResponse:
        """End a guest client's network access, as if its time had run out.

        It's disconnected and must pass the guest portal again. For Hotspot
        guests by room or voucher, see the guests' end-access tools.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            client_id: The guest client's ID, from the client list.
        """
        response = self._act(site_id, client_id, GuestAccessUnauthorizationRequest())
        if not isinstance(response, GuestAccessUnauthorizationResponse):  # pragma: no cover - the API's contract
            raise TypeError(f"Unexpected answer to a guest unauthorization: {response!r}")
        return response

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[ClientOverview]:
        """Yield every connected client of the site, fetching pages as needed.

        Clients come and go while the pages are fetched, so one may be
        missed or seen twice.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('WIRELESS')`.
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
    ) -> Page[ClientOverview]:
        """List the clients connected to the site now, a page at a time.

        Each has its ID, name, IP and MAC address, `type` (`WIRED`,
        `WIRELESS`, `VPN` or `TELEPORT`), when it connected, its uplink device
        and its access (`GUEST` for a guest). Disconnected clients aren't
        listed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `type`, `macAddress`,
                `ipAddress`, `connectedAt`, `access.type` or
                `access.authorized`, such as `access.type.eq('GUEST')`. A MAC
                address is lowercase with colons.
        """
        ...


class AsyncClients(AsyncResource, prefix="/sites/{site_id}/clients", tags=["clients"]):
    """What's connected to the site: wired, wireless, VPN, Teleport."""

    @method.get("/{client_id}")
    async def get(self, site_id: UUID, client_id: UUID) -> ClientDetails:
        """Fetch one connected client: how it connects, where, and since when.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            client_id: The client's ID, from the client list.
        """
        ...

    # The raw request for the two guest actions below, which ClientX keeps
    # out of AI tools for its private name.
    @method.post("/{client_id}/actions", dump_options=SEND_GIVEN)
    async def _act(
        self, site_id: UUID, client_id: UUID, request: Annotated[_ClientAction, Json()]
    ) -> ClientActionResponse: ...

    @tool(destructive=True, idempotent=False)
    async def authorize_guest(
        self,
        site_id: UUID,
        client_id: UUID,
        time_limit_minutes: int | None = None,
        data_usage_limit_mbytes: int | None = None,
        rx_rate_limit_kbps: int | None = None,
        tx_rate_limit_kbps: int | None = None,
    ) -> GuestAccessAuthorizationResponse:
        """Let a guest client onto the network, as the guest portal would.

        The client must be a guest (`access.type` is `GUEST`). Any access it
        already has is cancelled and replaced with these limits, and its
        traffic counters start again from zero, so calling it again isn't
        harmless.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            client_id: The guest client's ID, from the client list.
            time_limit_minutes: How long the access lasts; the site's guest
                setting if left out.
            data_usage_limit_mbytes: The most data it may use, in megabytes.
            rx_rate_limit_kbps: Its download limit, in kilobits per second.
            tx_rate_limit_kbps: Its upload limit, in kilobits per second.
        """
        request = GuestAccessAuthorizationRequest(
            time_limit_minutes=time_limit_minutes,
            data_usage_limit_mbytes=data_usage_limit_mbytes,
            rx_rate_limit_kbps=rx_rate_limit_kbps,
            tx_rate_limit_kbps=tx_rate_limit_kbps,
        )
        response = await self._act(site_id, client_id, request)
        if not isinstance(response, GuestAccessAuthorizationResponse):  # pragma: no cover - the API's contract
            raise TypeError(f"Unexpected answer to a guest authorization: {response!r}")
        return response

    @tool(destructive=True, idempotent=True)
    async def unauthorize_guest(self, site_id: UUID, client_id: UUID) -> GuestAccessUnauthorizationResponse:
        """End a guest client's network access, as if its time had run out.

        It's disconnected and must pass the guest portal again. For Hotspot
        guests by room or voucher, see the guests' end-access tools.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            client_id: The guest client's ID, from the client list.
        """
        response = await self._act(site_id, client_id, GuestAccessUnauthorizationRequest())
        if not isinstance(response, GuestAccessUnauthorizationResponse):  # pragma: no cover - the API's contract
            raise TypeError(f"Unexpected answer to a guest unauthorization: {response!r}")
        return response

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[ClientOverview]:
        """Yield every connected client of the site, fetching pages as needed.

        Clients come and go while the pages are fetched, so one may be
        missed or seen twice.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `type.eq('WIRELESS')`.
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
    ) -> Page[ClientOverview]:
        """List the clients connected to the site now, a page at a time.

        Each has its ID, name, IP and MAC address, `type` (`WIRED`,
        `WIRELESS`, `VPN` or `TELEPORT`), when it connected, its uplink device
        and its access (`GUEST` for a guest). Disconnected clients aren't
        listed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `type`, `macAddress`,
                `ipAddress`, `connectedAt`, `access.type` or
                `access.authorized`, such as `access.type.eq('GUEST')`. A MAC
                address is lowercase with colons.
        """
        ...
