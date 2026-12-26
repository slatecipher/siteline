"""Traffic matching lists, under `/sites/{site_id}/traffic-matching-lists`."""

from collections.abc import AsyncIterator, Iterator
from typing import Annotated, Any
from uuid import UUID

from clientx import AsyncResource, Json, Resource, method
from clientx.paging import Offset as OffsetPaging
from clientx.tools import tool

from siteline._constants import ADDS, CHANGES
from siteline.network._edit import Edit
from siteline.network._resources._common import SEND_SET, Filter, Limit, Offset, PageSize
from siteline.network.models import (
    IpV4TrafficMatchingListCreateUpdate,
    IpV6TrafficMatchingListCreateUpdate,
    Page,
    PortTrafficMatchingListCreateUpdate,
    TrafficMatchingList,
)

# A plain union: see `NetworkBody` in networks.py.
type TrafficListBody = (
    PortTrafficMatchingListCreateUpdate | IpV4TrafficMatchingListCreateUpdate | IpV6TrafficMatchingListCreateUpdate
)


# How `edit` turns changes into a body: see `siteline.network._edit`.
EDIT_LIST = Edit(TrafficMatchingList, TrafficListBody)


class TrafficLists(Resource, prefix="/sites/{site_id}/traffic-matching-lists", tags=["traffic_lists"]):
    """Reusable lists of ports or IP addresses for firewall policies."""

    @method.get("/{list_id}")
    def get(self, site_id: UUID, list_id: UUID) -> TrafficMatchingList:
        """Fetch one traffic matching list: its ports or IP addresses.

        Use it to see what a firewall policy matches, with the policy's
        `traffic_matching_list_id`. To find a list by its name, use
        `traffic_lists_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, site_id: UUID, traffic_list: Annotated[TrafficListBody, Json()]) -> TrafficMatchingList:
        """Create a traffic matching list of ports, IPv4 or IPv6 addresses.

        Its `type` chooses which: `PORTS`, `IPV4_ADDRESSES` or
        `IPV6_ADDRESSES`. Firewall policies can then match it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            traffic_list: The list's name, type and items.
        """
        ...

    @method.put("/{list_id}", dump_options=SEND_SET, include_in_tools=False)
    def update(
        self, site_id: UUID, list_id: UUID, traffic_list: Annotated[TrafficListBody, Json()]
    ) -> TrafficMatchingList:
        """Replace a traffic matching list's name and items with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Firewall policies that use it apply
        the new items right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
            traffic_list: The list's name, type and items, all of them.
        """
        ...

    @method.get("/{list_id}")
    def _get_raw(self, site_id: UUID, list_id: UUID) -> dict[str, Any]: ...

    @method.put("/{list_id}")
    def _put_raw(
        self, site_id: UUID, list_id: UUID, body: Annotated[dict[str, Any], Json()]
    ) -> TrafficMatchingList: ...

    @tool(destructive=True, idempotent=True)
    def edit(self, site_id: UUID, list_id: UUID, changes: dict[str, Any]) -> TrafficMatchingList:
        """Change some of a traffic matching list's settings, keeping the rest.

        It fetches the traffic matching list's current settings, applies only
        `changes`, checks the result, and saves it, so the settings not named
        stay, including any siteline doesn't know. Firewall policies that use it
        apply the change right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
            changes: The settings to change, by the names its details have, such
                as `{"name": "Blocked ports"}`. A nested object is merged into
                the current one, unless its `type` (or other kind) changes; a
                list replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = self._get_raw(site_id, list_id)
        return self._put_raw(site_id, list_id, EDIT_LIST(raw, changes))

    @method.delete("/{list_id}", tool_options=CHANGES)
    def delete(self, site_id: UUID, list_id: UUID) -> None:
        """Delete a traffic matching list of ports or IP addresses.

        First check whether a firewall policy matches it, with
        `firewall_policies_list`, and change that policy: UniFi doesn't document
        what happens to one whose list is gone. To change what the list holds,
        use `traffic_lists_edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[TrafficMatchingList]:
        """Yield every traffic matching list of the site, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.like('Web*')`.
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
    ) -> Page[TrafficMatchingList]:
        """List the site's traffic matching lists, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id` or `name`, such as
                `name.like('Web*')`.
        """
        ...


class AsyncTrafficLists(AsyncResource, prefix="/sites/{site_id}/traffic-matching-lists", tags=["traffic_lists"]):
    """Reusable lists of ports or IP addresses for firewall policies."""

    @method.get("/{list_id}")
    async def get(self, site_id: UUID, list_id: UUID) -> TrafficMatchingList:
        """Fetch one traffic matching list: its ports or IP addresses.

        Use it to see what a firewall policy matches, with the policy's
        `traffic_matching_list_id`. To find a list by its name, use
        `traffic_lists_list`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, site_id: UUID, traffic_list: Annotated[TrafficListBody, Json()]) -> TrafficMatchingList:
        """Create a traffic matching list of ports, IPv4 or IPv6 addresses.

        Its `type` chooses which: `PORTS`, `IPV4_ADDRESSES` or
        `IPV6_ADDRESSES`. Firewall policies can then match it.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            traffic_list: The list's name, type and items.
        """
        ...

    @method.put("/{list_id}", dump_options=SEND_SET, include_in_tools=False)
    async def update(
        self, site_id: UUID, list_id: UUID, traffic_list: Annotated[TrafficListBody, Json()]
    ) -> TrafficMatchingList:
        """Replace a traffic matching list's name and items with these.

        A setting left out goes back to its default, and so does one siteline
        doesn't declare, which a model fetched with `get` doesn't hold: to
        change some settings, use `edit`. Firewall policies that use it apply
        the new items right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
            traffic_list: The list's name, type and items, all of them.
        """
        ...

    @method.get("/{list_id}")
    async def _get_raw(self, site_id: UUID, list_id: UUID) -> dict[str, Any]: ...

    @method.put("/{list_id}")
    async def _put_raw(
        self, site_id: UUID, list_id: UUID, body: Annotated[dict[str, Any], Json()]
    ) -> TrafficMatchingList: ...

    @tool(destructive=True, idempotent=True)
    async def edit(self, site_id: UUID, list_id: UUID, changes: dict[str, Any]) -> TrafficMatchingList:
        """Change some of a traffic matching list's settings, keeping the rest.

        It fetches the traffic matching list's current settings, applies only
        `changes`, checks the result, and saves it, so the settings not named
        stay, including any siteline doesn't know. Firewall policies that use it
        apply the change right away.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
            changes: The settings to change, by the names its details have, such
                as `{"name": "Blocked ports"}`. A nested object is merged into
                the current one, unless its `type` (or other kind) changes; a
                list replaces the current one.

        Raises:
            ValueError: A change names no setting, or the result isn't
                valid; nothing was sent.
        """
        raw = await self._get_raw(site_id, list_id)
        return await self._put_raw(site_id, list_id, EDIT_LIST(raw, changes))

    @method.delete("/{list_id}", tool_options=CHANGES)
    async def delete(self, site_id: UUID, list_id: UUID) -> None:
        """Delete a traffic matching list of ports or IP addresses.

        First check whether a firewall policy matches it, with
        `firewall_policies_list`, and change that policy: UniFi doesn't document
        what happens to one whose list is gone. To change what the list holds,
        use `traffic_lists_edit`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            list_id: The list's ID, from the traffic matching list list.
        """
        ...

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[TrafficMatchingList]:
        """Yield every traffic matching list of the site, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `name.like('Web*')`.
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
    ) -> Page[TrafficMatchingList]:
        """List the site's traffic matching lists, a page at a time.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id` or `name`, such as
                `name.like('Web*')`.
        """
        ...
