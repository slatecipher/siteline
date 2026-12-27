"""Networks (LANs and VLANs), under `/sites/{site_id}/networks`."""

from collections.abc import AsyncIterator, Iterator
from typing import Annotated, Any
from uuid import UUID

from clientx import AsyncResource, Json, Query, Resource, method
from clientx.paging import Offset as OffsetPaging
from clientx.tools import tool

from siteline._constants import ADDS, CHANGES
from siteline.network._edit import Edit
from siteline.network._resources._common import SEND_SET, Filter, Limit, Offset, PageSize
from siteline.network.models import (
    GatewayManagedNetworkCreateUpdate,
    NetworkDetails,
    NetworkOverview,
    NetworkReferences,
    Page,
    SwitchManagedNetworkCreateUpdate,
    UnmanagedNetworkCreateUpdate,
)

# A plain union, not the discriminated `CreateOrUpdateNetwork`: ClientX would
# wrap a discriminated union body under the parameter's name (ClientX #277).
type NetworkBody = GatewayManagedNetworkCreateUpdate | SwitchManagedNetworkCreateUpdate | UnmanagedNetworkCreateUpdate


# How `edit` turns changes into a body: see `siteline.network._edit`.
EDIT_NETWORK = Edit(NetworkDetails, NetworkBody)


class Networks(Resource, prefix="/sites/{site_id}/networks", tags=["networks"]):
    """The site's networks: its LANs and VLANs, addressing and DHCP."""

    @method.get("/{network_id}")
    def get(self, site_id: UUID, network_id: UUID) -> NetworkDetails:
        """Fetch one network's settings: VLAN, addressing, DHCP, zone.

        Use it for what `networks_list` leaves out, such as the subnet, DHCP and
        isolation. Which settings there are depends on its `management`. For
        what uses the network, use `networks_references`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
        """
        ...

    @method.get("/{network_id}/references")
    def references(self, site_id: UUID, network_id: UUID) -> NetworkReferences:
        """List what uses a network, such as WiFi networks and firewall zones.

        Check it before deleting a network. Network 11.1.61 has been seen to
        answer this with an error (500, `api.unexpected-error`) for the
        default network.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, site_id: UUID, network: Annotated[NetworkBody, Json()]) -> NetworkDetails:
        """Create a network: a LAN or VLAN.

        Its `management` chooses which: `GATEWAY` (the gateway routes it and
        serves DHCP), `SWITCH` (a layer 3 switch does), or `UNMANAGED` (a
        VLAN only, addressed elsewhere).

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network: The network's settings.
        """
        ...

    @method.put("/{network_id}", dump_options=SEND_SET, include_in_tools=False)
    def update(self, site_id: UUID, network_id: UUID, network: Annotated[NetworkBody, Json()]) -> NetworkDetails:
        """Replace a network's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Devices and clients on it may
        reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
            network: The network's settings, all of them.
        """
        ...

    @method.get("/{network_id}")
    def _get_raw(self, site_id: UUID, network_id: UUID) -> dict[str, Any]: ...

    @method.put("/{network_id}")
    def _put_raw(self, site_id: UUID, network_id: UUID, body: Annotated[dict[str, Any], Json()]) -> NetworkDetails: ...

    @tool(destructive=True, idempotent=True)
    def edit(self, site_id: UUID, network_id: UUID, changes: dict[str, Any]) -> NetworkDetails:
        """Change some of a network's settings, keeping the rest.

        It fetches the network's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. Devices and clients on it may
        reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
            changes: The settings to change, by the names its details have, such
                as `{"vlan_id": 20}`. A nested object is merged into the current
                one, unless its `type` (or other kind) changes; a list replaces
                the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = self._get_raw(site_id, network_id)
        return self._put_raw(site_id, network_id, EDIT_NETWORK(raw, changes))

    @method.delete("/{network_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, network_id: UUID, force: Annotated[bool | None, Query()] = None) -> None:
        """Delete a network: what's on it loses its connection.

        Check its references first: WiFi networks and other settings may
        use it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
            force: `true` to delete it even if other settings use it.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[NetworkOverview]:
        """Yield every network of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `vlanId.eq(10)`.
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
    ) -> Page[NetworkOverview]:
        """List the site's networks, a page at a time.

        Each has its ID, name, VLAN ID, whether it's enabled, and its
        `management`: `GATEWAY`, `SWITCH` or `UNMANAGED`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `management`, `id`, `name`,
                `enabled`, `vlanId`, `deviceId` or `metadata.origin`, such as
                `vlanId.eq(10)`.
        """
        ...


class AsyncNetworks(AsyncResource, prefix="/sites/{site_id}/networks", tags=["networks"]):
    """The site's networks: its LANs and VLANs, addressing and DHCP."""

    @method.get("/{network_id}")
    async def get(self, site_id: UUID, network_id: UUID) -> NetworkDetails:
        """Fetch one network's settings: VLAN, addressing, DHCP, zone.

        Use it for what `networks_list` leaves out, such as the subnet, DHCP and
        isolation. Which settings there are depends on its `management`. For
        what uses the network, use `networks_references`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
        """
        ...

    @method.get("/{network_id}/references")
    async def references(self, site_id: UUID, network_id: UUID) -> NetworkReferences:
        """List what uses a network, such as WiFi networks and firewall zones.

        Check it before deleting a network. Network 11.1.61 has been seen to
        answer this with an error (500, `api.unexpected-error`) for the
        default network.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, site_id: UUID, network: Annotated[NetworkBody, Json()]) -> NetworkDetails:
        """Create a network: a LAN or VLAN.

        Its `management` chooses which: `GATEWAY` (the gateway routes it and
        serves DHCP), `SWITCH` (a layer 3 switch does), or `UNMANAGED` (a
        VLAN only, addressed elsewhere).

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network: The network's settings.
        """
        ...

    @method.put("/{network_id}", dump_options=SEND_SET, include_in_tools=False)
    async def update(self, site_id: UUID, network_id: UUID, network: Annotated[NetworkBody, Json()]) -> NetworkDetails:
        """Replace a network's settings with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Devices and clients on it may
        reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
            network: The network's settings, all of them.
        """
        ...

    @method.get("/{network_id}")
    async def _get_raw(self, site_id: UUID, network_id: UUID) -> dict[str, Any]: ...

    @method.put("/{network_id}")
    async def _put_raw(
        self, site_id: UUID, network_id: UUID, body: Annotated[dict[str, Any], Json()]
    ) -> NetworkDetails: ...

    @tool(destructive=True, idempotent=True)
    async def edit(self, site_id: UUID, network_id: UUID, changes: dict[str, Any]) -> NetworkDetails:
        """Change some of a network's settings, keeping the rest.

        It fetches the network's current settings, applies only `changes`,
        checks the result, and saves it, so the settings not named stay,
        including any siteline doesn't know. Devices and clients on it may
        reconnect.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
            changes: The settings to change, by the names its details have, such
                as `{"vlan_id": 20}`. A nested object is merged into the current
                one, unless its `type` (or other kind) changes; a list replaces
                the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = await self._get_raw(site_id, network_id)
        return await self._put_raw(site_id, network_id, EDIT_NETWORK(raw, changes))

    @method.delete("/{network_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, network_id: UUID, force: Annotated[bool | None, Query()] = None) -> None:
        """Delete a network: what's on it loses its connection.

        Check its references first: WiFi networks and other settings may
        use it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            network_id: The network's ID, from the network list.
            force: `true` to delete it even if other settings use it.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[NetworkOverview]:
        """Yield every network of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `vlanId.eq(10)`.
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
    ) -> Page[NetworkOverview]:
        """List the site's networks, a page at a time.

        Each has its ID, name, VLAN ID, whether it's enabled, and its
        `management`: `GATEWAY`, `SWITCH` or `UNMANAGED`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `management`, `id`, `name`,
                `enabled`, `vlanId`, `deviceId` or `metadata.origin`, such as
                `vlanId.eq(10)`.
        """
        ...
